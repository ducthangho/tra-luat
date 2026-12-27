//! Keeps sessions that share this PC from losing each other's file changes: one writer per file,
//! compare-and-write by SHA-256, a copy of what a write replaces, and an orderly drain.

use crate::basics::EnvCtx;
use crate::bridge::{lock, BridgeCallError, DesktopCommanderBridge, ExecutedFlag};
use crate::sha256::{compress, generate_random_secret_hex, sha256, sha256_from, INIT};
use serde_json::{json, Map, Value};
use std::collections::{BTreeSet, HashMap};
use std::fs::{self, File, OpenOptions};
use std::io::{self, Read, Write};
use std::path::{Component, Path, PathBuf};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{mpsc, Arc, Condvar, Mutex, PoisonError};
use std::thread;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

const MB: u64 = 1024 * 1024;
/// Larger files are hashed only on request.
const HASH_UP_TO: u64 = 10 * MB;
const MAX_LATE_WRITES: usize = 4;
const EXPECTED: (&str, &str) = (
    "expected_sha256",
    "SHA-256 the target file must have now; when it differs nothing is written",
);
const WANT: (&str, &str) = ("want_sha256", "Also report the SHA-256 of a file above 10 MB");

/// Arguments handled here and never sent to Desktop Commander.
pub fn extra_arguments(tool: &str) -> &'static [(&'static str, &'static str)] {
    match tool {
        "write_file" | "edit_block" | "write_pdf" | "move_file" => &[EXPECTED, WANT],
        "read_file" => &[WANT],
        _ => &[],
    }
}

// ---------------------------------------------------------------- drain gate

#[derive(Clone, Copy, PartialEq)]
enum GateMode {
    Open,
    /// Waiting for running commands; only the tools that let them finish are taken.
    Draining,
    Sealed,
}

/// Counts running commands and can stop new ones. Never held while waiting for anything else.
pub struct Gate {
    state: Mutex<(GateMode, HashMap<u64, String>, u64)>,
    changed: Condvar,
}

pub struct Ticket {
    gate: Arc<Gate>,
    id: u64,
}

impl Drop for Ticket {
    fn drop(&mut self) {
        lock(&self.gate.state).1.remove(&self.id);
        self.gate.changed.notify_all();
    }
}

/// Reopens the gate when dropped.
pub struct Drain(Arc<Gate>);

impl Drop for Drain {
    fn drop(&mut self) {
        lock(&self.0.state).0 = GateMode::Open;
    }
}

const FINISHING_TOOLS: [&str; 4] =
    ["read_process_output", "interact_with_process", "force_terminate", "list_sessions"];

impl Gate {
    pub fn new() -> Arc<Self> {
        Arc::new(Self {
            state: Mutex::new((GateMode::Open, HashMap::new(), 0)),
            changed: Condvar::new(),
        })
    }

    pub fn enter(self: &Arc<Self>, tool: &str) -> Option<Ticket> {
        let mut st = lock(&self.state);
        match st.0 {
            GateMode::Open => {}
            GateMode::Draining if FINISHING_TOOLS.contains(&tool) => {}
            _ => return None,
        }
        st.2 += 1;
        let id = st.2;
        st.1.insert(id, tool.to_string());
        Some(Ticket { gate: Arc::clone(self), id })
    }

    /// `None` while another drain runs.
    pub fn begin_drain(self: &Arc<Self>) -> Option<Drain> {
        self.close(GateMode::Draining)
    }

    /// Close the gate completely if nothing runs at this moment.
    pub fn try_seal(self: &Arc<Self>) -> Option<Drain> {
        self.close(GateMode::Sealed)
    }

    fn close(self: &Arc<Self>, mode: GateMode) -> Option<Drain> {
        let mut st = lock(&self.state);
        let may = st.0 == GateMode::Open && (mode == GateMode::Draining || st.1.is_empty());
        may.then(|| {
            st.0 = mode;
            Drain(Arc::clone(self))
        })
    }
}

impl Drain {
    /// Wait for the running commands, then refuse everything from that same moment on.
    /// Returns the names of the commands that did not finish in time.
    pub fn seal(&self, limit: Duration) -> Result<(), Vec<String>> {
        let deadline = Instant::now() + limit;
        let mut st = lock(&self.0.state);
        while !st.1.is_empty() {
            let left = deadline.saturating_duration_since(Instant::now());
            if left.is_zero() {
                return Err(st.1.values().cloned().collect());
            }
            let woken = self.0.changed.wait_timeout(st, left);
            st = woken.unwrap_or_else(PoisonError::into_inner).0;
        }
        st.0 = GateMode::Sealed;
        Ok(())
    }
}

// ---------------------------------------------------------------- refusals

/// An ordinary tool result: a JSON-RPC error with `executed: false` would make every router
/// repeat the write over the fallback channel, past the check that refused it.
pub fn refusal(code: &str, why: &str) -> Value {
    let text = format!("DKMT_REFUSED {}: chưa ghi gì\n{}", code, why);
    json!({ "result": {
        "content": [{ "type": "text", "text": text }],
        "isError": true,
        "_dkmt": { "refused": code },
    } })
}

enum Stop {
    Refused(&'static str, String),
    Bridge(BridgeCallError),
    /// Desktop Commander refused; this is its answer.
    Answered(Value),
}
use Stop::Refused;

impl From<BridgeCallError> for Stop {
    fn from(e: BridgeCallError) -> Self {
        Stop::Bridge(e)
    }
}

// ---------------------------------------------------------------- files

#[derive(Clone, PartialEq, Eq, Hash, PartialOrd, Ord, Debug)]
enum Key {
    Name(PathBuf),
    /// Volume and file number: the same for every hard link of a file.
    Id(u64, u64),
}

#[derive(Clone, PartialEq, Debug)]
struct Stat {
    id: (u64, u64),
    links: u64,
    len: u64,
    modified: Option<SystemTime>,
}

#[cfg(unix)]
fn file_id(_: &Path, meta: &fs::Metadata) -> io::Result<((u64, u64), u64)> {
    use std::os::unix::fs::MetadataExt;
    Ok(((meta.dev(), meta.ino()), meta.nlink()))
}

#[cfg(windows)]
fn file_id(path: &Path, _: &fs::Metadata) -> io::Result<((u64, u64), u64)> {
    use std::os::windows::fs::OpenOptionsExt;
    use std::os::windows::io::AsRawHandle;
    extern "system" {
        // BY_HANDLE_FILE_INFORMATION is thirteen DWORDs.
        fn GetFileInformationByHandle(h: *mut core::ffi::c_void, info: *mut [u32; 13]) -> i32;
    }
    const BACKUP_SEMANTICS_NO_FOLLOW: u32 = 0x0200_0000 | 0x0020_0000;
    // No access rights asked for, so another program's share mode cannot refuse this.
    let f = OpenOptions::new()
        .access_mode(0)
        .custom_flags(BACKUP_SEMANTICS_NO_FOLLOW)
        .open(path)?;
    let mut info = [0u32; 13];
    // SAFETY: valid handle, buffer of the documented size.
    if unsafe { GetFileInformationByHandle(f.as_raw_handle() as _, &mut info) } == 0 {
        return Err(io::Error::last_os_error());
    }
    let index = (u64::from(info[11]) << 32) | u64::from(info[12]);
    Ok(((u64::from(info[7]), index), u64::from(info[10])))
}

fn stat(path: &Path, meta: &fs::Metadata) -> io::Result<Stat> {
    let (id, links) = file_id(path, meta)?;
    Ok(Stat { id, links, len: meta.len(), modified: meta.modified().ok() })
}

/// `canonicalize` without the `\\?\` prefix, which Node does not accept everywhere.
fn real_path(path: &Path) -> io::Result<PathBuf> {
    let real = fs::canonicalize(path)?;
    let Some(text) = real.to_str().filter(|_| cfg!(windows)) else {
        return Ok(real);
    };
    Ok(match (text.strip_prefix(r"\\?\UNC\"), text.strip_prefix(r"\\?\")) {
        (Some(rest), _) => PathBuf::from(format!(r"\\{}", rest)),
        (_, Some(rest)) => PathBuf::from(rest),
        _ => real,
    })
}

/// SHA-256 of everything in `src`, optionally copied to `dst` in the same pass.
fn digest(mut src: impl Read, mut dst: Option<&mut File>) -> io::Result<String> {
    let mut state = INIT;
    let mut done = 0u64;
    let mut buf = Vec::with_capacity(MB as usize);
    loop {
        buf.clear();
        src.by_ref().take(MB).read_to_end(&mut buf)?;
        if let Some(out) = dst.as_deref_mut() {
            out.write_all(&buf)?;
        }
        if buf.len() < MB as usize {
            return Ok(hex(&sha256_from(state, done, &buf)));
        }
        buf.chunks_exact(64).for_each(|block| compress(&mut state, block));
        done += MB;
    }
}

fn hash_file(path: &Path) -> io::Result<String> {
    digest(File::open(path)?, None)
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{:02x}", b)).collect()
}

#[cfg(windows)]
fn wide(p: &Path) -> Vec<u16> {
    std::os::windows::ffi::OsStrExt::encode_wide(p.as_os_str()).chain(Some(0)).collect()
}

/// Can a file be swapped by rename here? Not on virtual or network drives.
#[cfg(windows)]
fn can_swap(path: &Path) -> bool {
    extern "system" {
        fn GetVolumePathNameW(path: *const u16, root: *mut u16, len: u32) -> i32;
        fn GetDriveTypeW(root: *const u16) -> u32;
        fn GetVolumeInformationW(
            root: *const u16, name: *mut u16, name_len: u32, serial: *mut u32, max: *mut u32,
            flags: *mut u32, fs: *mut u16, fs_len: u32,
        ) -> i32;
    }
    const DRIVE_REMOTE: u32 = 4;
    // A colon in the name is an alternate data stream.
    if path.file_name().is_some_and(|n| n.to_string_lossy().contains(':')) {
        return false;
    }
    let wide = wide(path);
    let (mut root, mut fs) = ([0u16; 1024], [0u16; 64]);
    let nul = std::ptr::null_mut;
    // SAFETY: documented prototypes, NUL-terminated input, output buffers with their real sizes.
    let known = unsafe {
        GetVolumePathNameW(wide.as_ptr(), root.as_mut_ptr(), root.len() as u32) != 0
            && GetDriveTypeW(root.as_ptr()) != DRIVE_REMOTE
            && GetVolumeInformationW(
                root.as_ptr(), std::ptr::null_mut(), 0, nul(), nul(), nul(), fs.as_mut_ptr(), fs.len() as u32,
            ) != 0
    };
    let name = String::from_utf16_lossy(&fs);
    known && matches!(name.trim_end_matches('\0'), "NTFS" | "ReFS")
}

#[cfg(not(windows))]
fn can_swap(_: &Path) -> bool {
    true
}

/// Put `tmp` in the place of an existing file and keep that file's access rights.
#[cfg(unix)]
fn swap_in(tmp: &Path, target: &Path) -> io::Result<()> {
    use std::os::unix::fs::{chown, MetadataExt};
    let (old, new) = (fs::metadata(target)?, fs::metadata(tmp)?);
    if (old.uid(), old.gid()) != (new.uid(), new.gid()) {
        chown(tmp, Some(old.uid()), Some(old.gid()))?;
    }
    fs::set_permissions(tmp, old.permissions())?;
    fs::rename(tmp, target)
}

#[cfg(windows)]
fn swap_in(tmp: &Path, target: &Path) -> io::Result<()> {
    let swapped = crate::osutil::replace_keeping_acl(tmp, target);
    // ERROR_UNABLE_TO_MOVE_REPLACEMENT can leave only the new file behind.
    if swapped.is_err() && !target.exists() && tmp.exists() {
        return place_new(tmp, target);
    }
    swapped
}

/// Give `tmp` its final name; fails with `AlreadyExists` instead of replacing a file.
#[cfg(unix)]
fn place_new(tmp: &Path, target: &Path) -> io::Result<()> {
    match fs::hard_link(tmp, target) {
        Ok(()) => {}
        Err(e) if e.kind() == io::ErrorKind::AlreadyExists => return Err(e),
        // No hard links on this file system.
        Err(_) => {
            let mut out = OpenOptions::new().write(true).create_new(true).open(target)?;
            if let Err(e) = File::open(tmp).and_then(|mut f| io::copy(&mut f, &mut out)) {
                let _ = fs::remove_file(target);
                return Err(e);
            }
        }
    }
    fs::remove_file(tmp)
}

#[cfg(windows)]
fn place_new(tmp: &Path, target: &Path) -> io::Result<()> {
    extern "system" {
        fn MoveFileExW(from: *const u16, to: *const u16, flags: u32) -> i32;
    }
    let (from, to) = (wide(tmp), wide(target));
    // SAFETY: both paths are NUL-terminated and outlive the call.
    if unsafe { MoveFileExW(from.as_ptr(), to.as_ptr(), 0) } == 0 {
        return Err(io::Error::last_os_error());
    }
    Ok(())
}

// ---------------------------------------------------------------- copies of replaced files

pub struct Backup {
    root: PathBuf,
    /// Their `*.json` files hold tunnel tokens.
    config_dirs: Vec<PathBuf>,
    max_file: u64,
    max_total: u64,
    keep_free: u64,
    free_bytes: fn(&Path) -> Option<u64>,
    prepared: AtomicBool,
    pruning: Mutex<()>,
}

const KEEP: Duration = Duration::from_secs(7 * 24 * 3600);
const KEEP_SECRET: Duration = Duration::from_secs(24 * 3600);

#[cfg(all(target_os = "linux", target_pointer_width = "64"))]
fn free_bytes(dir: &Path) -> Option<u64> {
    use std::os::unix::ffi::OsStrExt;
    extern "C" {
        fn statvfs(path: *const u8, buf: *mut [u64; 32]) -> i32;
    }
    let path: Vec<u8> = dir.as_os_str().as_bytes().iter().copied().chain(Some(0)).collect();
    let mut buf = [0u64; 32];
    // SAFETY: NUL-terminated path; the buffer is larger than `struct statvfs`.
    // Fields: 0 block size, 1 fragment size, 2 blocks, 3 free, 4 available.
    (unsafe { statvfs(path.as_ptr(), &mut buf) } == 0).then(|| buf[1].saturating_mul(buf[4]))
}

#[cfg(windows)]
fn free_bytes(dir: &Path) -> Option<u64> {
    extern "system" {
        fn GetDiskFreeSpaceExW(dir: *const u16, avail: *mut u64, total: *mut u64, free: *mut u64) -> i32;
    }
    let wide = wide(dir);
    let (mut avail, nul) = (0u64, std::ptr::null_mut());
    // SAFETY: NUL-terminated path; unused outputs may be null.
    (unsafe { GetDiskFreeSpaceExW(wide.as_ptr(), &mut avail, nul, nul) } != 0).then_some(avail)
}

#[cfg(not(any(windows, all(target_os = "linux", target_pointer_width = "64"))))]
fn free_bytes(_: &Path) -> Option<u64> {
    None
}

/// `YYYY-MM-DD` and `HHMMSSmmm` in UTC.
fn utc(t: SystemTime) -> (String, String) {
    let d = t.duration_since(UNIX_EPOCH).unwrap_or_default();
    let (days, s) = ((d.as_secs() / 86_400) as i64, d.as_secs() % 86_400);
    // Days to a civil date, with years that start in March.
    let z = days + 719_468;
    let era = z / 146_097;
    let doe = z % 146_097;
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = yoe + era * 400 + i64::from(month <= 2);
    (
        format!("{:04}-{:02}-{:02}", year, month, doy - (153 * mp + 2) / 5 + 1),
        format!("{:02}{:02}{:02}{:03}", s / 3600, s / 60 % 60, s % 60, d.subsec_millis()),
    )
}

impl Backup {
    pub fn new(ctx: &EnvCtx) -> Self {
        let home = ctx.home_dir().join(".dkmt");
        Self {
            root: home.join("backup"),
            config_dirs: vec![home, ctx.config_dir(), ctx.state_dir()],
            max_file: 200 * MB,
            max_total: 500 * MB,
            keep_free: 100 * MB,
            free_bytes,
            prepared: AtomicBool::new(false),
            pruning: Mutex::new(()),
        }
    }

    fn is_secret(&self, path: &Path) -> bool {
        let name = path.file_name().unwrap_or_default().to_string_lossy().to_lowercase();
        let ext = name.rsplit_once('.').map(|(_, e)| e).unwrap_or("");
        let same = |a: &Path, b: &Path| {
            a.to_string_lossy().to_lowercase() == b.to_string_lossy().to_lowercase()
                || real_path(a).ok().zip(real_path(b).ok()).is_some_and(|(a, b)| a == b)
        };
        name.starts_with(".env")
            || name.starts_with("id_")
            || matches!(name.as_str(), ".npmrc" | ".netrc" | ".pypirc")
            || matches!(ext, "pem" | "key" | "pfx" | "p12" | "ppk" | "jks" | "keystore" | "kdbx")
            || ["credential", "secret", "token", "cookie"].iter().any(|w| name.contains(w))
            || (ext == "json"
                && path.parent().is_some_and(|p| self.config_dirs.iter().any(|d| same(p, d))))
    }

    fn make_dir(&self, dir: &Path) -> Result<(), String> {
        let mut b = fs::DirBuilder::new();
        b.recursive(true);
        #[cfg(unix)]
        std::os::unix::fs::DirBuilderExt::mode(&mut b, 0o700);
        let fail = |e: io::Error| format!("không tạo được {}: {}", dir.display(), e);
        b.create(&self.root).map_err(fail)?;
        if !self.prepared.load(Ordering::SeqCst) {
            crate::supervisor::lock_private_dir(&self.root)?;
            self.prepared.store(true, Ordering::SeqCst);
        }
        b.create(dir).map_err(fail)
    }

    /// Copy `src`. `names` are all paths the caller knows it by. Returns the copy and its hash.
    fn save(&self, src: &Path, names: &[&Path], now: SystemTime) -> Result<(PathBuf, String), String> {
        let mut from = File::open(src).map_err(|e| format!("không đọc được tệp cũ: {}", e))?;
        let len = from.metadata().map_err(|e| e.to_string())?.len();
        if len > self.max_file {
            return Err(format!("tệp cũ quá lớn để lưu lại ({} MB)", len / MB));
        }
        let (day, time) = utc(now);
        let real = real_path(src).ok();
        let secret = names.iter().copied().chain(real.as_deref()).any(|n| self.is_secret(n));
        let dir = self.root.join(if secret { "secret" } else { &day });
        self.make_dir(&dir)?;
        if (self.free_bytes)(&dir).is_some_and(|free| free < len + self.keep_free) {
            return Err("ổ đĩa chứa bản cũ không còn đủ chỗ".to_string());
        }
        let clean: String = src
            .file_name()
            .unwrap_or_default()
            .to_string_lossy()
            .chars()
            .map(|c| if c.is_control() || r#"<>:"/\|?*"#.contains(c) { '_' } else { c })
            .take(40)
            .collect();
        let id = &hex(&sha256(src.to_string_lossy().as_bytes()))[..8];
        let mut opts = OpenOptions::new();
        opts.write(true).create_new(true);
        #[cfg(unix)]
        std::os::unix::fs::OpenOptionsExt::mode(&mut opts, 0o600);
        for _ in 0..20 {
            let rand = &generate_random_secret_hex()[..4];
            let name = format!("{}-{}-{}-{}", time, rand, id, clean.trim_end_matches(['.', ' ']));
            let path = dir.join(name);
            let mut to = match opts.open(&path) {
                Ok(f) => f,
                // Taken, or the day's folder was just pruned as empty.
                Err(e) if e.kind() == io::ErrorKind::AlreadyExists => continue,
                Err(e) if e.kind() == io::ErrorKind::NotFound => {
                    self.make_dir(&dir)?;
                    continue;
                }
                Err(e) => return Err(format!("không tạo được bản cũ: {}", e)),
            };
            return match digest(&mut from, Some(&mut to)) {
                Ok(sha) => {
                    self.prune(now);
                    Ok((path, sha))
                }
                Err(e) => {
                    drop(to);
                    let _ = fs::remove_file(&path);
                    Err(format!("không chép được bản cũ: {}", e))
                }
            };
        }
        Err("không đặt được tên cho bản cũ".to_string())
    }

    pub fn prune(&self, now: SystemTime) {
        let _one = lock(&self.pruning);
        let mut kept = Vec::new();
        for dir in fs::read_dir(&self.root).into_iter().flatten().flatten() {
            let keep = if dir.file_name() == "secret" { KEEP_SECRET } else { KEEP };
            for f in fs::read_dir(dir.path()).into_iter().flatten().flatten() {
                let Some(meta) = f.metadata().ok().filter(|m| m.is_file()) else {
                    continue;
                };
                let saved = meta.modified().unwrap_or(UNIX_EPOCH);
                if now.duration_since(saved).is_ok_and(|age| age > keep) {
                    let _ = fs::remove_file(f.path());
                } else {
                    kept.push((saved, meta.len(), f.path()));
                }
            }
        }
        kept.sort();
        let mut total: u64 = kept.iter().map(|k| k.1).sum();
        for (_, len, path) in kept {
            if total <= self.max_total {
                break;
            }
            if fs::remove_file(path).is_ok() {
                total -= len;
            }
        }
        for dir in fs::read_dir(&self.root).into_iter().flatten().flatten() {
            // Fails, as wanted, unless the folder is empty.
            let _ = fs::remove_dir(dir.path());
        }
    }
}

// ---------------------------------------------------------------- the guard

pub struct Timing {
    lock_wait: Duration,
    ask_sessions: Duration,
    restart_gap: Duration,
    tick: Duration,
}

impl Default for Timing {
    fn default() -> Self {
        let s = Duration::from_secs;
        Self { lock_wait: s(10), ask_sessions: s(5), restart_gap: s(60), tick: s(1) }
    }
}

/// One request to Desktop Commander, kept after its caller gave up until it is settled.
#[derive(Default)]
struct Call {
    settled: bool,
    late: bool,
    keys: Vec<Key>,
    temp: Option<PathBuf>,
}

#[derive(Default)]
struct Table {
    /// `true`: held by a write that timed out.
    held: HashMap<Key, bool>,
    calls: HashMap<u64, Call>,
}

pub struct FileGuard {
    bridge: Arc<DesktopCommanderBridge>,
    pub gate: Arc<Gate>,
    backup: Backup,
    timing: Timing,
    home: PathBuf,
    cwd: PathBuf,
    table: Mutex<Table>,
    released: Condvar,
    next_token: AtomicU64,
    #[cfg(test)]
    swap_blocked: Mutex<Option<&'static str>>,
}

/// For `swap_blocked`: the swap itself answers with an error.
#[cfg(test)]
const SWAP_FAILS: &str = "<swap fails>";

struct Held<'a> {
    guard: &'a FileGuard,
    keys: Vec<Key>,
}

impl Drop for Held<'_> {
    fn drop(&mut self) {
        self.guard.release(&mut lock(&self.guard.table), &self.keys);
    }
}

struct Target {
    path: PathBuf,
    /// Empty when the parent folder is missing: Desktop Commander then reports the error.
    keys: Vec<Key>,
    old: Option<Stat>,
}

/// What the write found and did, for `_dkmt` of the answer.
type Meta = Map<String, Value>;

impl FileGuard {
    pub fn new(bridge: Arc<DesktopCommanderBridge>, backup: Backup, timing: Timing) -> Arc<Self> {
        let (tx, settled) = mpsc::channel();
        bridge.set_settled_sink(tx);
        let guard = Arc::new(Self {
            cwd: bridge.cwd.clone(),
            bridge,
            gate: Gate::new(),
            backup,
            timing,
            home: EnvCtx::current().home_dir(),
            table: Mutex::default(),
            released: Condvar::new(),
            next_token: AtomicU64::new(1),
            #[cfg(test)]
            swap_blocked: Mutex::new(None),
        });
        let weak = Arc::downgrade(&guard);
        let tick = guard.timing.tick;
        // Takes no lock while it waits, so the bridge may report from under its own locks.
        thread::spawn(move || {
            let (mut restarted, mut pruned) = (None, None::<Instant>);
            loop {
                let got = settled.recv_timeout(tick);
                let Some(me) = weak.upgrade() else { return };
                if let Ok(token) = got {
                    me.settle(token);
                }
                if pruned.is_none_or(|t| t.elapsed() > Duration::from_secs(3600)) {
                    me.backup.prune(SystemTime::now());
                    pruned = Some(Instant::now());
                }
                me.free_stuck_files(&mut restarted, &settled);
            }
        });
        guard
    }

    fn release(&self, table: &mut Table, keys: &[Key]) {
        table.held.retain(|k, _| !keys.contains(k));
        self.released.notify_all();
    }

    /// Desktop Commander can no longer touch the files of this call.
    fn settle(&self, token: u64) {
        let mut t = lock(&self.table);
        match t.calls.get_mut(&token) {
            Some(call) if call.late => {
                let call = t.calls.remove(&token).unwrap_or_default();
                if let Some(tmp) = call.temp {
                    let _ = fs::remove_file(tmp);
                }
                self.release(&mut t, &call.keys);
            }
            Some(call) => call.settled = true,
            None => {}
        }
    }

    fn late_writes(&self) -> usize {
        lock(&self.table).calls.values().filter(|c| c.late).count()
    }

    /// A write that never answers is ended by restarting Desktop Commander, but only while no
    /// command runs and no terminal session is open.
    fn free_stuck_files(&self, last: &mut Option<Instant>, settled: &mpsc::Receiver<u64>) {
        if self.late_writes() == 0 || last.is_some_and(|t| t.elapsed() < self.timing.restart_gap) {
            return;
        }
        let Some(sealed) = self.gate.try_seal() else { return };
        *last = Some(Instant::now());
        if !self.bridge.list_sessions(self.timing.ask_sessions).is_ok_and(|s| s.is_empty()) {
            return;
        }
        self.bridge.stop_child("Restarting Desktop Commander to end a write that never answered");
        // Before the gate opens again, or the next write would still find its file held.
        while let Ok(token) = settled.try_recv() {
            self.settle(token);
        }
        drop(sealed);
        let _ = self.bridge.ensure_ready();
    }

    /// The absolute path Desktop Commander would use for `raw`.
    fn absolute(&self, raw: &str) -> PathBuf {
        let home = raw.strip_prefix('~').filter(|r| r.is_empty() || r.starts_with(['/', '\\']));
        let joined = match home {
            Some(rest) => self.home.join(rest.trim_start_matches(['/', '\\'])),
            None => self.cwd.join(raw),
        };
        if cfg!(windows) {
            return std::path::absolute(&joined).unwrap_or(joined);
        }
        let mut out = PathBuf::new();
        for part in joined.components() {
            match part {
                Component::ParentDir => {
                    out.pop();
                }
                Component::CurDir => {}
                other => out.push(other),
            }
        }
        out
    }

    /// `follow`: write through a symlink to the real file. `any`: accept folders and links as is.
    fn locate(&self, raw: &str, follow: bool, any: bool) -> Result<Target, Stop> {
        let mut path = self.absolute(raw);
        let bad = |why: String| Refused("BAD_PATH", format!("{}: {}", raw, why));
        let link = fs::symlink_metadata(&path).ok().filter(|m| m.file_type().is_symlink());
        if link.is_some() && follow {
            path = real_path(&path).map_err(|e| bad(format!("liên kết hỏng ({})", e)))?;
        }
        let meta = match (any, link.is_some()) {
            (true, true) => fs::symlink_metadata(&path),
            _ => fs::metadata(&path),
        };
        let old = match meta {
            Ok(m) if !any && !m.is_file() => return Err(bad("đích không phải là tệp thường".into())),
            Ok(m) => Some(stat(&path, &m).map_err(|e| bad(e.to_string()))?),
            Err(e) if e.kind() == io::ErrorKind::NotFound && (any || link.is_none()) => None,
            Err(e) => return Err(bad(e.to_string())),
        };
        let mut keys = Vec::new();
        if let (Some(dir), Some(name)) = (path.parent().and_then(|p| real_path(p).ok()), path.file_name()) {
            let full = dir.join(name);
            keys.push(Key::Name(if cfg!(windows) {
                full.to_string_lossy().to_lowercase().into()
            } else {
                full
            }));
            keys.extend(old.as_ref().map(|s| Key::Id(s.id.0, s.id.1)));
        }
        Ok(Target { path, keys, old })
    }

    /// Take every key of the files that `find` returns. All or none, so two commands cannot wait
    /// for each other; and `find` runs again under the locks, because a file may have appeared.
    fn acquire<T>(
        &self,
        find: impl Fn() -> Result<(T, Vec<Key>), Stop>,
    ) -> Result<(T, Held<'_>), Stop> {
        let deadline = Instant::now() + self.timing.lock_wait;
        let sorted = |keys: Vec<Key>| -> Vec<Key> { BTreeSet::from_iter(keys).into_iter().collect() };
        loop {
            let keys = sorted(find()?.1);
            let mut t = lock(&self.table);
            loop {
                let states: Vec<bool> = keys.iter().filter_map(|k| t.held.get(k).copied()).collect();
                if states.contains(&true) {
                    let why = "một lệnh ghi trước lên tệp này chưa có trả lời; tệp tự mở lại khi lệnh ấy kết thúc";
                    return Err(Refused("STUCK_WRITE", why.to_string()));
                }
                if states.is_empty() {
                    break;
                }
                let left = deadline.saturating_duration_since(Instant::now());
                if left.is_zero() {
                    return Err(Refused("BUSY", "phiên khác đang ghi tệp này; thử lại sau".to_string()));
                }
                t = self.released.wait_timeout(t, left).unwrap_or_else(PoisonError::into_inner).0;
            }
            t.held.extend(keys.iter().map(|k| (k.clone(), false)));
            drop(t);
            let held = Held { guard: self, keys };
            let (found, now) = find()?;
            if sorted(now) == held.keys {
                return Ok((found, held));
            }
        }
    }

    /// Run one Desktop Commander call. If its outcome stays unknown, either the temporary file or
    /// the locks are handed over to the settle thread.
    fn run(&self, tool: &str, args: Map<String, Value>, held: &mut Held, temp: Option<&Path>)
        -> Result<Value, BridgeCallError> {
        let token = self.next_token.fetch_add(1, Ordering::SeqCst);
        lock(&self.table).calls.insert(token, Call::default());
        let answer = self.bridge.call_tool(tool, args, Some(token));
        let mut t = lock(&self.table);
        let unknown = matches!(&answer, Err(e) if matches!(e.executed, ExecutedFlag::Unknown));
        let mut call = t.calls.remove(&token).unwrap_or_default();
        if unknown && !call.settled {
            call.late = true;
            call.temp = temp.map(Path::to_path_buf);
            if temp.is_none() {
                call.keys = std::mem::take(&mut held.keys);
                t.held.extend(call.keys.iter().map(|k| (k.clone(), true)));
            }
            t.calls.insert(token, call);
            self.released.notify_all();
        } else if let (true, Some(tmp)) = (answer.is_err(), temp) {
            let _ = fs::remove_file(tmp);
        }
        answer
    }

    /// Run a tool with the protection it needs. The answer is a JSON-RPC response of Desktop
    /// Commander (or a refusal in the same form); `Meta` belongs into `_dkmt`.
    pub fn call(&self, tool: &str, mut args: Map<String, Value>) -> Result<(Value, Meta), BridgeCallError> {
        let expected = args.remove(EXPECTED.0).filter(|v| !v.is_null());
        let expected = expected.map(|v| v.as_str().unwrap_or("").trim().to_ascii_lowercase());
        let want = args.remove(WANT.0) == Some(Value::Bool(true));
        let mut meta = Meta::new();
        let done = match tool {
            "read_file" => self.read(args, want, &mut meta),
            "write_file" | "edit_block" | "write_pdf" | "move_file" => {
                self.write(tool, args, expected.as_deref(), want, &mut meta)
            }
            _ => self.bridge.call_tool(tool, args, None).map_err(Stop::from),
        };
        match done {
            Ok(answer) => Ok((answer, meta)),
            Err(Refused(code, why)) => Ok((refusal(code, &why), Meta::new())),
            Err(Stop::Bridge(e)) => Err(e),
            Err(Stop::Answered(answer)) => Ok((answer, Meta::new())),
        }
    }

    fn read(&self, mut args: Map<String, Value>, want: bool, meta: &mut Meta) -> Result<Value, Stop> {
        let raw = args.get("path").and_then(|p| p.as_str()).filter(|p| !p.is_empty());
        if let (Some(raw), false) = (raw, args.get("isUrl") == Some(&Value::Bool(true))) {
            let path = self.absolute(raw);
            args.insert("path".to_string(), json!(path));
            // Before the read: a hash taken later could describe a newer text than the caller saw.
            self.report_hash(&path, want, meta);
        }
        let answer = self.bridge.call_tool("read_file", args, None)?;
        if failed(&answer) {
            meta.clear();
        }
        Ok(answer)
    }

    fn report_hash(&self, path: &Path, want: bool, meta: &mut Meta) {
        let len = fs::metadata(path).ok().filter(|m| m.is_file()).map(|m| m.len());
        if len.is_some_and(|n| want || n <= HASH_UP_TO) {
            if let Ok(sha) = hash_file(path) {
                meta.insert("sha256".to_string(), json!(sha));
            }
        }
    }

    fn write(&self, tool: &str, mut args: Map<String, Value>, expected: Option<&str>, want: bool, meta: &mut Meta)
        -> Result<Value, Stop> {
        let moving = tool == "move_file";
        let source = if moving { text_of(&args, "source") } else { None };
        let slot = match tool {
            "edit_block" => "file_path",
            "write_pdf" if text_of(&args, "outputPath").is_some() => "outputPath",
            "move_file" => "destination",
            _ => "path",
        };
        let Some(raw) = text_of(&args, slot).filter(|_| !moving || source.is_some()) else {
            // Desktop Commander names the argument that is missing.
            return Ok(self.bridge.call_tool(tool, args, None)?);
        };
        if self.late_writes() >= MAX_LATE_WRITES {
            let open = self.bridge.list_sessions(Duration::from_secs(2)).unwrap_or_default();
            let why = "nhiều lệnh ghi trước chưa có trả lời; hostd tự mở lại khi không còn cửa sổ lệnh nào";
            return Err(Refused("STUCK_WRITE", format!("{}\n{}", why, open.join("\n"))));
        }
        let ((target, source), mut held) = self.acquire(|| {
            let mut target = self.locate(&raw, !moving, false)?;
            let source = source.as_deref().map(|s| self.locate(s, false, true)).transpose()?;
            let mut keys = std::mem::take(&mut target.keys);
            if keys.is_empty() {
                return Ok(((target, source), keys));
            }
            keys.extend(source.iter().flat_map(|s| s.keys.clone()));
            Ok(((target, source), keys))
        })?;
        args.insert(slot.to_string(), json!(target.path));
        if let Some(s) = &source {
            args.insert("source".to_string(), json!(s.path));
        } else if slot == "outputPath" {
            if let Some(p) = text_of(&args, "path") {
                args.insert("path".to_string(), json!(self.absolute(&p)));
            }
        }
        let appending = args.get("mode").and_then(|m| m.as_str()) == Some("append");
        if tool == "write_file" && args.get("mode").is_none_or(Value::is_null) {
            args.insert("mode".to_string(), json!("rewrite"));
        }

        let path = target.path.as_path();
        let replaces = tool != "edit_block" && !appending;
        let raw_path = PathBuf::from(&raw);
        let names = [path, raw_path.as_path()];
        let mut saved = None;
        match (expected, &target.old) {
            (Some(_), None) => return Err(changed("tệp đích không tồn tại")),
            (Some(want), Some(_)) => {
                let now = hash_file(path)
                    .map_err(|e| Refused("BUSY", format!("không đọc được tệp để so băm: {}", e)))?;
                if now != want {
                    return Err(changed("tệp đã khác bản bạn đọc; đọc lại rồi hãy ghi"));
                }
            }
            (None, Some(_)) if replaces => {
                saved = Some(self.save(path, &names)?);
                let (copy, sha) = saved.as_ref().expect("just set");
                warn(meta, format!("Lệnh không kèm expected_sha256; bản cũ lưu tại {} (sha256 {})", copy.display(), sha));
            }
            _ => {}
        }

        let single = target.old.as_ref().map_or(true, |s| s.links <= 1);
        if replaces && !moving && !held.keys.is_empty() && single && can_swap(path) {
            match self.write_beside(tool, slot, &args, &target, &mut held)? {
                Some(answer) => {
                    if !failed(&answer) {
                        self.report_hash(path, want, meta);
                    }
                    return Ok(answer);
                }
                // Another program keeps the file open, so it cannot be swapped.
                None if target.old.is_some() => {
                    if saved.is_none() {
                        let (copy, sha) = self.save(path, &names)?;
                        if expected.is_some_and(|want| want != sha) {
                            return Err(changed("tệp vừa bị chương trình khác sửa"));
                        }
                        saved = Some((copy, sha));
                    }
                    let (copy, sha) = saved.as_ref().expect("saved above");
                    warn(meta, format!(
                        "Tệp đang được chương trình khác mở nên đã ghi thẳng; bản cũ lưu tại {} (sha256 {})",
                        copy.display(), sha
                    ));
                }
                None => {}
            }
        }
        let answer = self.run(tool, args, &mut held, None)?;
        if !failed(&answer) {
            self.report_hash(path, want, meta);
        }
        Ok(answer)
    }

    /// A copy would show a file that Desktop Commander keeps from the caller, so it is asked first.
    fn save(&self, path: &Path, names: &[&Path]) -> Result<(PathBuf, String), Stop> {
        let ask = Map::from_iter([("path".to_string(), json!(path))]);
        // A lost answer to this question is no lost answer to the write, which has not been sent.
        let asked = self.bridge.call_tool("get_file_info", ask, None).map_err(|e| match e.executed {
            ExecutedFlag::False => Stop::Bridge(e),
            _ => {
                let why = self.bridge.sanitize(&e.message);
                Refused("BACKUP_FAILED", format!("không hỏi được Desktop Commander về tệp cũ: {}", why))
            }
        })?;
        let result = &asked["result"];
        if !asked["error"].is_null() || result["isError"] == true {
            return Err(Stop::Answered(asked));
        }
        // Allowed is only what looks like the answer of this tool: a list with a text in it.
        let told = result["content"].as_array().is_some_and(|c| c.iter().any(|part| part["text"].is_string()));
        if !told || !matches!(result.get("isError"), None | Some(Value::Bool(false))) {
            return Err(Refused("BACKUP_FAILED", "Desktop Commander trả lời không rõ về tệp cũ".to_string()));
        }
        self.backup.save(path, names, SystemTime::now()).map_err(|e| Refused("BACKUP_FAILED", e))
    }

    /// Let Desktop Commander write a new file next to the target, then swap it in. `None`: the swap
    /// is not possible here and nothing has changed.
    fn write_beside(&self, tool: &str, slot: &str, args: &Map<String, Value>, target: &Target, held: &mut Held)
        -> Result<Option<Value>, Stop> {
        let path = target.path.as_path();
        let ext = path.extension().map(|e| format!(".{}", e.to_string_lossy())).unwrap_or_default();
        let tmp_name = format!(".dkmt-tmp-{}{}", &generate_random_secret_hex()[..16], ext);
        let tmp = path.with_file_name(&tmp_name);
        // Created here so that on Unix it never has wider access rights than the file it replaces.
        // On Windows it has the rights of the folder until the swap; setting them would cost a process.
        let mut opts = OpenOptions::new();
        opts.write(true).create_new(true);
        #[cfg(unix)]
        if target.old.is_some() {
            std::os::unix::fs::OpenOptionsExt::mode(&mut opts, 0o600);
        }
        let made = opts.open(&tmp);
        #[cfg(unix)]
        let made = made.and_then(|f| match fs::metadata(path) {
            Ok(old) => f.set_permissions(old.permissions()),
            Err(_) => Ok(()),
        });
        if made.map(drop).is_err() {
            let _ = fs::remove_file(&tmp);
            return Ok(None);
        }
        let mut args = args.clone();
        // An edited PDF is still read from `path`, so only the output moves.
        let out = if tool == "write_pdf" { "outputPath" } else { slot };
        args.insert(out.to_string(), json!(tmp));
        let mut answer = match self.run(tool, args, held, Some(&tmp)) {
            Err(e) if matches!(e.executed, ExecutedFlag::Unknown) => {
                let why = format!("{}; tệp gốc còn nguyên", self.bridge.sanitize(&e.message));
                return Err(Refused("WRITE_TIMEOUT", why));
            }
            other => other?,
        };
        let name = path.file_name().unwrap_or_default().to_string_lossy();
        rename_in(&mut answer, &tmp_name, &name);
        let drop_tmp = || drop(fs::remove_file(&tmp));
        if failed(&answer) {
            drop_tmp();
            return Ok(Some(answer));
        }
        let unchanged = match (fs::metadata(path), &target.old) {
            (Ok(now), Some(old)) => stat(path, &now).is_ok_and(|now| now == *old),
            (Err(e), None) => e.kind() == io::ErrorKind::NotFound,
            _ => false,
        };
        if !unchanged {
            drop_tmp();
            return Err(changed("tệp vừa bị chương trình khác sửa hoặc tạo ra"));
        }
        #[cfg(test)]
        if let Some(text) = lock(&self.swap_blocked).filter(|t| *t != SWAP_FAILS) {
            drop_tmp();
            if !text.is_empty() {
                fs::write(path, text).unwrap();
            }
            return Ok(None);
        }
        let placed = match target.old {
            #[cfg(test)]
            _ if *lock(&self.swap_blocked) == Some(SWAP_FAILS) => Err(io::ErrorKind::PermissionDenied.into()),
            Some(_) => swap_in(&tmp, path),
            None => place_new(&tmp, path),
        };
        match placed {
            Ok(()) => Ok(Some(answer)),
            Err(e) => {
                drop_tmp();
                if target.old.is_none() && e.kind() == io::ErrorKind::AlreadyExists {
                    return Err(changed("tệp vừa được tạo ra"));
                }
                Ok(None)
            }
        }
    }
}

fn text_of(args: &Map<String, Value>, key: &str) -> Option<String> {
    args.get(key).and_then(|v| v.as_str()).filter(|s| !s.is_empty()).map(String::from)
}

fn changed(why: &str) -> Stop {
    Refused("HASH_MISMATCH", why.to_string())
}

fn warn(meta: &mut Meta, text: String) {
    if let Some(list) = meta.entry("warnings").or_insert_with(|| json!([])).as_array_mut() {
        list.push(json!(text));
    }
}

fn failed(answer: &Value) -> bool {
    answer.get("error").is_some() || answer.pointer("/result/isError") == Some(&Value::Bool(true))
}

fn rename_in(v: &mut Value, from: &str, to: &str) {
    match v {
        Value::String(s) if s.contains(from) => *s = s.replace(from, to),
        Value::Array(items) => items.iter_mut().for_each(|i| rename_in(i, from, to)),
        Value::Object(map) => map.values_mut().for_each(|i| rename_in(i, from, to)),
        _ => {}
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::bridge::fake::{obj, wait_for, Fake, SLOW_MS};
    use std::sync::atomic::AtomicU32;

    /// Longer than any test runs.
    const NEVER: Duration = Duration::from_secs(24 * 3600);

    struct Rig {
        fake: Fake,
        guard: Arc<FileGuard>,
        dir: PathBuf,
    }

    impl Rig {
        fn new(call_ms: u64) -> Self {
            Self::with(call_ms, |_| {})
        }

        fn with(call_ms: u64, tune: impl Fn(&mut Backup)) -> Self {
            Self::build(call_ms, Duration::from_millis(1500), tune, FileGuard::new)
        }

        /// Without the thread of the guard: the test calls `free_stuck_files` itself.
        fn by_hand(call_ms: u64) -> (Self, mpsc::Receiver<u64>) {
            let (tx, settled) = mpsc::channel();
            let rig = Self::build(call_ms, NEVER, |_| {}, |bridge, backup, timing| {
                bridge.set_settled_sink(tx);
                Arc::new(FileGuard {
                    cwd: bridge.cwd.clone(),
                    bridge,
                    gate: Gate::new(),
                    backup,
                    timing,
                    home: EnvCtx::current().home_dir(),
                    table: Mutex::default(),
                    released: Condvar::new(),
                    next_token: AtomicU64::new(1),
                    swap_blocked: Mutex::new(None),
                })
            });
            (rig, settled)
        }

        fn build(
            call_ms: u64,
            restart_gap: Duration,
            tune: impl Fn(&mut Backup),
            start: impl FnOnce(Arc<DesktopCommanderBridge>, Backup, Timing) -> Arc<FileGuard>,
        ) -> Self {
            let fake = Fake::new(call_ms);
            let dir = fake.dir.clone();
            let mut backup = Backup::new(&EnvCtx::current());
            backup.root = dir.join("home").join(".dkmt").join("backup");
            backup.config_dirs = vec![dir.join("home").join(".dkmt")];
            tune(&mut backup);
            let timing = Timing {
                lock_wait: Duration::from_millis(SLOW_MS),
                ask_sessions: Duration::from_millis(SLOW_MS),
                restart_gap,
                tick: Duration::from_millis(30),
            };
            let guard = start(Arc::clone(&fake.bridge), backup, timing);
            Self { fake, guard, dir }
        }

        fn file(&self, name: &str, text: &str) -> PathBuf {
            let p = self.dir.join(name);
            fs::write(&p, text).unwrap();
            p
        }

        /// The text of the answer, or the refusal code. Only a call that must time out runs with the
        /// short limit of the rig; the gate is shut for a moment while the sessions are asked for.
        fn call(&self, tool: &str, args: Value) -> (String, Meta) {
            let mut args = obj(args);
            if !args.contains_key("hang") && !args.contains_key("too_late") {
                args.insert("timeout_ms".to_string(), json!(SLOW_MS));
            }
            let ticket = std::cell::RefCell::new(None);
            let open = || {
                *ticket.borrow_mut() = self.guard.gate.enter(tool);
                ticket.borrow().is_some()
            };
            // Shut while Desktop Commander is asked for its sessions and ended: well under three limits.
            assert!((0..3).any(|_| wait_for(open)), "gate");
            match self.guard.call(tool, args) {
                Ok((v, meta)) => {
                    let text = v.pointer("/result/content/0/text").and_then(|t| t.as_str()).unwrap_or("");
                    let code = text.strip_prefix("DKMT_REFUSED ").and_then(|t| t.split(':').next());
                    assert!(code.is_none() || (failed(&v) && v.get("error").is_none()), "{v}");
                    (code.unwrap_or(text).to_string(), meta)
                }
                Err(e) => (format!("ERR {}", e.executed.to_json()), Meta::new()),
            }
        }

        fn copies(&self) -> Vec<PathBuf> {
            let sub = |d: PathBuf| fs::read_dir(d).into_iter().flatten().flatten().map(|e| e.path());
            sub(self.guard.backup.root.clone()).flat_map(sub).collect()
        }

        fn no_temp_left(&self) -> bool {
            fs::read_dir(&self.dir).unwrap().flatten().all(|e| !e.file_name().to_string_lossy().contains("dkmt-tmp"))
        }
    }

    fn read(p: &Path) -> String {
        fs::read_to_string(p).unwrap()
    }

    fn sha(text: &str) -> String {
        hex(&sha256(text.as_bytes()))
    }

    /// N4: what each tool does with a matching, missing and wrong hash.
    #[test]
    fn replaces_refuses_and_keeps_copies() {
        let r = Rig::new(SLOW_MS);
        let writers: [(&str, &str, Value); 5] = [
            ("write_file", "path", json!({ "mode": "rewrite", "content": "new" })),
            ("write_file", "path", json!({ "content": "new" })),
            ("write_pdf", "path", json!({ "content": "new" })),
            ("write_pdf", "outputPath", json!({ "content": "new", "path": r.dir.join("in.pdf") })),
            ("move_file", "destination", json!({})),
        ];
        for (tool, slot, base) in writers {
            let label = format!("{tool} {slot}");
            let input = r.file("in.pdf", "input");
            for (hash, wrote, copies) in [(Some(sha("old")), true, 0), (Some(sha("other")), false, 0), (None, true, 1)] {
                let target = r.file("t.txt", "old");
                let mut args = obj(base.clone());
                args.insert(slot.to_string(), json!(target));
                if tool == "move_file" {
                    args.insert("source".to_string(), json!(r.file("src.txt", "new")));
                }
                if let Some(h) = &hash {
                    args.insert("expected_sha256".to_string(), json!(h));
                }
                let before = r.copies();
                let (text, meta) = r.call(tool, Value::Object(args));
                assert_eq!(text == "HASH_MISMATCH", !wrote, "{label} {hash:?}: {text}");
                assert_eq!(read(&target), if wrote { "new" } else { "old" }, "{label} {hash:?}");
                let added: Vec<_> = r.copies().into_iter().filter(|c| !before.contains(c)).collect();
                assert_eq!(added.len(), copies, "{label} {hash:?}");
                assert_eq!(meta.contains_key("warnings"), copies == 1, "{label} {hash:?}");
                assert!(added.iter().all(|c| read(c) == "old"));
                if wrote {
                    assert_eq!(meta["sha256"], json!(sha("new")), "{label}");
                    assert!(!text.contains("dkmt-tmp"), "{text}");
                }
            }
            assert_eq!(read(&input), "input", "{label}: the input file changed");
        }
        // Edits and appends are compared when asked, and never copied.
        let n = r.copies().len();
        for (tool, slot, extra) in [
            ("write_file", "path", json!({ "mode": "append", "content": "+" })),
            ("edit_block", "file_path", json!({ "old_string": "old", "new_string": "old+" })),
        ] {
            let t = r.file("e.txt", "old");
            for (hash, want) in [(sha("x"), "old"), (sha("old"), "old+")] {
                let mut args = obj(extra.clone());
                args.insert(slot.to_string(), json!(t));
                args.insert("expected_sha256".to_string(), json!(hash));
                r.call(tool, Value::Object(args));
                assert_eq!(read(&t), want, "{tool}");
            }
        }
        assert_eq!(r.copies().len(), n);
        let gone = r.dir.join("gone.txt");
        let (code, _) = r.call("write_file", json!({ "path": gone, "content": "x", "expected_sha256": sha("") }));
        assert_eq!((code.as_str(), gone.exists()), ("HASH_MISMATCH", false));
        assert_eq!(r.call("write_file", json!({ "path": r.dir, "content": "x" })).0, "BAD_PATH");
        let same = r.file("same.txt", "s");
        assert!(r.call("move_file", json!({ "source": same, "destination": same })).0.contains("moved"));
        assert!(!r.fake.log().contains("_sha256"), "the new arguments reached Desktop Commander");
        assert!(r.no_temp_left());
    }

    /// Every way a write can go: what Desktop Commander is told, in this order, and how many copies stay.
    /// `ask` is the question about the old file, `beside` a write next to it, `target` one to the file itself.
    /// Without `ask` nothing is copied.
    #[test]
    fn asks_about_the_old_file_exactly_when_it_is_copied() {
        const PLAIN: &str = "t.txt";
        const TWIN: &str = "twin.txt";
        let long = format!("a.{}", "e".repeat(235)); // no room for the name of a temporary file
        let ways: [(&str, &str, bool, bool, &[&str], usize); 17] = [
            // tool, file, with a hash, the swap fails, what is sent, copies
            ("write_file", PLAIN, false, false, &["ask", "beside"], 1),
            ("write_file", PLAIN, true, false, &["beside"], 0),
            ("write_pdf", PLAIN, false, false, &["ask", "beside"], 1),
            ("write_pdf", PLAIN, true, false, &["beside"], 0),
            ("write_file", TWIN, false, false, &["ask", "target"], 1),
            ("write_file", TWIN, true, false, &["target"], 0),
            ("write_file", &long, false, false, &["ask", "target"], 1),
            ("write_file", &long, true, false, &["ask", "target"], 1),
            ("write_file", PLAIN, false, true, &["ask", "beside", "target"], 1),
            ("write_file", PLAIN, true, true, &["beside", "ask", "target"], 1),
            ("move_file", PLAIN, false, false, &["ask", "target"], 1),
            ("move_file", PLAIN, true, false, &["target"], 0),
            ("write_file", "fresh.txt", false, false, &["beside"], 0),
            ("append", PLAIN, false, false, &["target"], 0),
            ("append", PLAIN, true, false, &["target"], 0),
            ("edit_block", PLAIN, false, false, &["target"], 0),
            ("edit_block", PLAIN, true, false, &["target"], 0),
        ];
        // What it answers to the question; every form of an answer is in the next test.
        #[derive(Clone, Copy, PartialEq)]
        enum Then { Goes, Refused, Unclear, Closed }
        use Then::*;
        // On Windows so long a path does not get as far as a temporary file.
        let ways = ways.into_iter().filter(|w| !cfg!(windows) || w.1 != long).collect::<Vec<_>>();
        for (reply, then) in [
            (Value::Null, Goes), // by the working stand-in
            (json!({ "result": { "content": [{ "type": "text", "text": "size: 3" }] } }), Goes),
            (json!({ "result": { "content": [{ "type": "text", "text": "no" }, { "type": "x" }], "isError": true, "extra": 7 } }), Refused),
            (json!({ "result": { "content": [], "isError": true } }), Refused),
            (json!({ "error": { "code": -32012, "message": "no", "data": { "a": 1 } } }), Refused),
            (json!(""), Unclear), // no answer at all
            (json!({ "result": { "content": [] } }), Unclear),
            (Value::Null, Closed),
        ] {
            for (tool, name, with_hash, swap_fails, sent, copies) in ways.iter().copied() {
                let at = format!("{reply} {}: {tool} {name} hash={with_hash} swap_fails={swap_fails}", then as u8);
                let asked = sent.iter().position(|s| *s == "ask");
                if !reply.is_null() && asked.is_none() || then == Closed && asked != Some(0) {
                    continue;
                }
                let r = Rig::new(if reply == "" { 250 } else { SLOW_MS });
                let root = real_path(&r.dir).unwrap();
                fs::create_dir(root.join("up")).unwrap();
                let (t, raw) = (root.join(name), root.join("up").join("..").join(name)); // two names of one file
                if name != "fresh.txt" {
                    r.file(name, "old");
                }
                if name == TWIN {
                    fs::hard_link(&t, r.dir.join("twin2.txt")).unwrap();
                }
                if swap_fails {
                    *lock(&r.guard.swap_blocked) = Some(SWAP_FAILS);
                }
                if then == Closed {
                    r.fake.bridge.close();
                } else if !reply.is_null() {
                    let text = if reply == "" { String::new() } else { reply.to_string() };
                    fs::write(r.dir.join("dc.js.info"), text).unwrap();
                }
                let mut args = obj(match tool {
                    "move_file" => json!({ "source": r.file("src.txt", "new"), "destination": raw }),
                    "edit_block" => json!({ "file_path": raw, "old_string": "old", "new_string": "new" }),
                    "append" => json!({ "path": raw, "content": "new", "mode": "append" }),
                    _ => json!({ "path": raw, "content": "new" }),
                });
                args.insert("timeout_ms".to_string(), json!(SLOW_MS));
                if with_hash {
                    args.insert("expected_sha256".to_string(), json!(sha("old")));
                }
                let answer = r.guard.call(if tool == "append" { "write_file" } else { tool }, args);

                let log: Vec<Value> = r.fake.log().lines().map(|l| serde_json::from_str(l).unwrap()).collect();
                let told: Vec<&str> = log.iter().map(|m| {
                    let (what, a) = (m["params"]["name"].as_str().unwrap(), &m["params"]["arguments"]);
                    let to = ["outputPath", "destination", "file_path", "path"].iter().find_map(|k| a[k].as_str()).unwrap();
                    match (what, Path::new(to) == t) { // `..` counts here
                        ("get_file_info", true) => "ask",
                        ("get_file_info", false) => "ask about something else",
                        (_, true) => "target",
                        _ if to.contains("dkmt-tmp") => "beside",
                        _ => "something else",
                    }
                }).collect();
                let kept: Vec<String> = r.copies().iter().map(|c| read(c)).collect();
                assert!(r.no_temp_left(), "{at}");
                let table = lock(&r.guard.table);
                assert!(table.held.is_empty() && table.calls.is_empty(), "{at}: still held");
                if then == Goes {
                    let (answer, meta) = answer.unwrap_or_else(|e| panic!("{at}: {}", e.message));
                    assert!(!failed(&answer) && told == sent, "{at}: {told:?} {answer}");
                    assert_eq!((read(&t).as_str(), kept), (if tool == "append" { "oldnew" } else { "new" }, vec!["old".to_string(); copies]), "{at}");
                    assert_eq!(meta.contains_key("warnings"), copies == 1, "{at}: {meta:?}");
                    continue;
                }
                // Not copied, not written, and the caller hears why, in full.
                let until = asked.unwrap() + usize::from(then != Closed);
                assert_eq!((told.as_slice(), read(&t).as_str(), kept.len()), (&sent[..until], "old", 0), "{at}");
                match answer {
                    Ok((answer, meta)) if then == Refused => {
                        let mut want = reply.clone();
                        want["jsonrpc"] = json!("2.0");
                        want["id"] = log.last().unwrap()["id"].clone();
                        assert_eq!((answer, meta.len()), (want, 0), "{at}");
                    }
                    Ok((answer, meta)) => {
                        let code = &answer["result"]["_dkmt"]["refused"];
                        assert!(then == Unclear && failed(&answer) && code == "BACKUP_FAILED" && meta.is_empty(), "{at}: {answer}");
                    }
                    Err(e) => assert!(then == Closed && e.executed.to_json() == json!(false), "{at}: {}", e.message),
                }
            }
        }
    }

    /// Every combination of the parts of an answer. An error refuses, whatever else is there;
    /// without one, only a proper result allows.
    #[test]
    fn copies_only_after_a_proper_answer() {
        #[derive(Clone, Copy, PartialEq, Debug)]
        enum Part { Good, Refuses, Bad }
        use Part::*;
        let text = || json!({ "type": "text", "text": "size: 3" });
        let errors = [
            (None, Good),
            (Some(Value::Null), Good),
            (Some(json!({ "code": -32012, "message": "no", "data": { "a": 1 } })), Refuses),
            (Some(json!("no")), Refuses),
            (Some(json!(false)), Refuses),
        ];
        let flags = [
            (None, Good),
            (Some(json!(false)), Good),
            (Some(json!(true)), Refuses),
            (Some(Value::Null), Bad),
            (Some(json!("false")), Bad),
            (Some(json!("true")), Bad),
            (Some(json!(0)), Bad),
            (Some(json!(1)), Bad),
        ];
        // One text is enough, wherever it stands and whatever stands beside it.
        let items = [
            (text(), Good),
            (json!({ "text": "" }), Good),
            (json!({ "type": "image" }), Bad),
            (json!({ "type": "text", "text": null }), Bad),
            (json!({ "type": "text", "text": 3 }), Bad),
            (Value::Null, Bad),
            (json!("size: 3"), Bad),
            (json!([text()]), Bad),
        ];
        let mut contents = vec![
            (None, Bad),
            (Some(Value::Null), Bad),
            (Some(json!("size: 3")), Bad),
            (Some(json!({ "0": text() })), Bad),
            (Some(text()), Bad),
            (Some(json!([])), Bad),
            (Some(json!([items[3].0, items[4].0, text()])), Good),
        ];
        for (a, x) in &items {
            contents.push((Some(json!([a])), *x));
            for (b, y) in &items {
                contents.push((Some(json!([a, b])), if *x == Good { Good } else { *y }));
            }
        }
        let mut results = vec![
            (None, vec![Bad]),
            (Some(Value::Null), vec![Bad]),
            (Some(json!("size: 3")), vec![Bad]),
            (Some(json!([text()])), vec![Bad]),
        ];
        for (flag, a) in &flags {
            for (content, b) in &contents {
                let parts = [("isError", flag), ("content", content)];
                let parts = parts.into_iter().filter_map(|(k, v)| Some((k.to_string(), v.clone()?)));
                results.push((Some(parts.collect()), vec![*a, *b]));
            }
        }

        let r = Rig::new(SLOW_MS);
        let t = r.file("t.txt", "old");
        let (mut copies, mut asked) = (0, 0);
        for (error, e) in &errors {
            for (result, parts) in &results {
                let sent = [("result", result), ("error", error)];
                let mut sent: Map<String, Value> =
                    sent.into_iter().filter_map(|(k, v)| Some((k.to_string(), v.clone()?))).collect();
                if sent.is_empty() {
                    continue; // no answer
                }
                fs::write(r.dir.join("dc.js.info"), json!(sent).to_string()).unwrap();
                let got = r.guard.save(&t, &[&t]);
                asked += 1;
                let last: Value = serde_json::from_str(r.fake.log().lines().last().unwrap()).unwrap();
                sent.insert("jsonrpc".to_string(), json!("2.0"));
                sent.insert("id".to_string(), last["id"].clone());
                let sent = json!(sent);
                let refuses = *e == Refuses || parts.contains(&Refuses);
                match got {
                    Ok((copy, _)) => {
                        assert!(!refuses && !parts.contains(&Bad), "copied after {sent}");
                        assert_eq!(read(&copy), "old");
                        copies += 1;
                    }
                    Err(Stop::Answered(answer)) => assert!(refuses && answer == sent, "{sent} became {answer}"),
                    Err(Refused(code, _)) => {
                        assert!(!refuses && parts.contains(&Bad) && code == "BACKUP_FAILED", "{code} after {sent}");
                    }
                    Err(Stop::Bridge(e)) => panic!("{sent}: {}", e.message),
                }
                assert_eq!(r.copies().len(), copies, "{sent}");
            }
        }
        assert_eq!((asked, copies), (5 * (4 + 8 * 79) - 1, 2 * 2 * 31));
    }

    #[test]
    fn a_change_from_outside_during_the_write_wins() {
        let r = Rig::new(SLOW_MS);
        for (old, name) in [(Some("old"), "a.txt"), (None, "b.txt")] {
            let t = r.dir.join(name);
            if let Some(text) = old {
                fs::write(&t, text).unwrap();
            }
            let (code, _) = r.call("write_file", json!({ "path": t, "content": "mine", "meddle": t }));
            assert_eq!((code.as_str(), read(&t).as_str()), ("HASH_MISMATCH", "outside"));
        }
        assert!(r.no_temp_left());
    }

    /// B8b: always a copy, even when the hash matches; a new comparison; then a direct write.
    #[test]
    fn writes_directly_when_the_file_cannot_be_swapped() {
        let r = Rig::new(SLOW_MS);
        *lock(&r.guard.swap_blocked) = Some("");
        for hash in [Some(sha("old")), None] {
            let t = r.file("open.txt", "old");
            let n = r.copies().len();
            let (text, meta) = r.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": hash }));
            assert_eq!((read(&t).as_str(), r.copies().len()), ("new", n + 1), "{text}");
            assert!(meta["warnings"].to_string().contains("ghi thẳng"));
        }
        *lock(&r.guard.swap_blocked) = Some("outside");
        let t = r.file("open.txt", "old");
        let (code, _) = r.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": sha("old") }));
        assert_eq!((code.as_str(), read(&t).as_str()), ("HASH_MISMATCH", "outside"));
        assert!(r.no_temp_left());
        let full = Rig::with(SLOW_MS, |b| b.max_file = 2);
        *lock(&full.guard.swap_blocked) = Some("");
        let t = full.file("open.txt", "old");
        for hash in [Some(sha("old")), None] {
            let (code, _) = full.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": hash }));
            assert_eq!((code.as_str(), read(&t).as_str()), ("BACKUP_FAILED", "old"));
        }
    }

    /// N5: same hash from two sessions, also through two names of one file and for a new file.
    #[test]
    fn two_sessions_never_lose_a_version() {
        let r = Rig::new(SLOW_MS);
        for round in 0..20 {
            for twin in [false, true] {
                let a = r.file(&format!("s{round}{twin}.txt"), "old");
                let b = if twin { a.with_extension("lnk") } else { a.clone() };
                if twin {
                    fs::hard_link(&a, &b).unwrap();
                }
                let won = AtomicU32::new(0);
                thread::scope(|s| {
                    for (p, text) in [(&a, "one"), (&b, "two")] {
                        let (r, won) = (&r, &won);
                        s.spawn(move || {
                            let args = json!({ "path": p, "content": text, "expected_sha256": sha("old"), "late_ms": 10 });
                            won.fetch_add(u32::from(r.call("write_file", args).0 != "HASH_MISMATCH"), Ordering::SeqCst);
                        });
                    }
                });
                assert_eq!(won.into_inner(), 1, "round {round}, twin {twin}");
            }
            let fresh = r.dir.join(format!("n{round}.txt"));
            let before = r.copies();
            thread::scope(|s| {
                for text in ["one", "two"] {
                    let (r, fresh) = (&r, &fresh);
                    s.spawn(move || r.call("write_file", json!({ "path": fresh, "content": text, "late_ms": 10 })));
                }
            });
            let copy: Vec<_> = r.copies().into_iter().filter(|c| !before.contains(c)).map(|c| read(&c)).collect();
            assert_eq!(copy.len(), 1, "round {round}");
            assert_ne!(copy[0], read(&fresh), "round {round}");
        }
    }

    /// N6: limits, secret files, names, rights.
    #[test]
    fn copies_expire_and_stay_private() {
        let r = Rig::with(SLOW_MS, |b| {
            b.max_total = 10;
            b.max_file = 6;
        });
        let b = &r.guard.backup;
        let day = Duration::from_secs(24 * 3600);
        let now = SystemTime::now();
        let save = |name: &str, text: &str| {
            let f = r.file(name, text);
            b.save(&f, &[f.as_path()], now).map(|x| x.0)
        };
        let long = format!("{}.pem", "x".repeat(60));
        fs::create_dir_all(r.dir.join("home/.dkmt")).unwrap();
        for name in [".env.local", "Id_rsa", "My-Token.txt", "home/.dkmt/dkmt-devtunnels.json", long.as_str()] {
            assert!(save(name, "s").unwrap().to_string_lossy().contains("secret"), "{name}");
        }
        let (a, c) = (save("plain.txt", "p").unwrap(), save("plain.txt", "p").unwrap());
        assert!(a != c && !a.to_string_lossy().contains("secret"));
        b.prune(now + day + day / 24);
        assert_eq!(r.copies().len(), 2, "secret copies live one day");
        b.prune(now + day * 8);
        assert_eq!(r.copies().len(), 0);
        for i in 0..4 {
            let kept = save(&format!("{i}.txt"), "1234").unwrap();
            File::options().write(true).open(&kept).unwrap().set_modified(now - Duration::from_secs(60 - i)).unwrap();
        }
        b.prune(now);
        let names: Vec<_> = r.copies().iter().map(|c| c.to_string_lossy().into_owned()).collect();
        assert!(names.len() == 2 && names.iter().all(|n| n.ends_with("2.txt") || n.ends_with("3.txt")), "{names:?}");
        assert!(save("big.txt", "1234567").is_err());
        let full = Rig::with(SLOW_MS, |b| b.free_bytes = |_| Some(100 * MB));
        let t = full.file("t.txt", "old");
        let (code, _) = full.call("write_file", json!({ "path": t, "content": "new" }));
        assert_eq!((code.as_str(), read(&t).as_str()), ("BACKUP_FAILED", "old"));
        assert_eq!(utc(UNIX_EPOCH + Duration::from_millis(1_709_164_801_005)), ("2024-02-29".into(), "000001005".into()));
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mode = |p: &Path| fs::metadata(p).unwrap().permissions().mode() & 0o777;
            assert_eq!((mode(&r.copies()[0]), mode(&b.root)), (0o600, 0o700));
            let link = r.dir.join("harmless.txt");
            std::os::unix::fs::symlink(r.file("k.pem", "s"), &link).unwrap();
            assert!(b.save(&link, &[link.as_path()], now).unwrap().0.to_string_lossy().contains("secret"));
        }
        #[cfg(windows)]
        {
            let out = std::process::Command::new("icacls.exe").arg(&r.copies()[0]).output().unwrap();
            let acl = String::from_utf8_lossy(&out.stdout).into_owned();
            assert_eq!(acl.matches("(I)(F)").count(), 3, "{acl}");
        }
    }

    #[test]
    fn keeps_mode_and_links() {
        let r = Rig::new(SLOW_MS);
        let t = r.file("t.txt", "old");
        let hard = r.dir.join("hard.txt");
        fs::hard_link(&t, &hard).unwrap();
        r.call("write_file", json!({ "path": t, "content": "both" }));
        assert_eq!(read(&hard), "both");
        #[cfg(unix)]
        {
            use std::os::unix::fs::{symlink, PermissionsExt};
            let p = r.file("m.sh", "old");
            fs::set_permissions(&p, fs::Permissions::from_mode(0o750)).unwrap();
            let link = r.dir.join("link");
            symlink(&p, &link).unwrap();
            r.call("write_file", json!({ "path": link, "content": "new" }));
            assert_eq!((read(&p).as_str(), fs::metadata(&p).unwrap().permissions().mode() & 0o777), ("new", 0o750));
            assert!(fs::symlink_metadata(&link).unwrap().file_type().is_symlink());
            symlink(r.dir.join("nowhere"), r.dir.join("broken")).unwrap();
            assert_eq!(r.call("write_file", json!({ "path": r.dir.join("broken"), "content": "x" })).0, "BAD_PATH");
        }
        #[cfg(windows)]
        {
            let p = r.file("m.txt", "old");
            let icacls = |args: &[&str]| std::process::Command::new("icacls.exe").arg(&p).args(args).output().unwrap().stdout;
            icacls(&["/inheritance:r", "/grant:r", &format!("{}:F", std::env::var("USERNAME").unwrap())]);
            let before = icacls(&[]);
            assert!(!String::from_utf8_lossy(&before).contains("(I)"));
            r.call("write_file", json!({ "path": p, "content": "new" }));
            assert_eq!((read(&p).as_str(), icacls(&[])), ("new", before));
        }
    }

    /// N8: a write beside the target that wakes up late touches nothing.
    #[test]
    fn a_late_temporary_write_is_harmless() {
        let r = Rig::build(150, NEVER, |_| {}, FileGuard::new);
        r.fake.sessions("PID: 7, Blocked: false, Runtime: 1s");
        let t = r.file("t.txt", "old");
        let args = json!({ "path": t, "content": "late", "late_ms": 2000, "too_late": true, "expected_sha256": sha("old") });
        assert_eq!(r.call("write_file", args).0, "WRITE_TIMEOUT");
        assert!(r.call("write_file", json!({ "path": t, "content": "second" })).0.contains("wrote"));
        assert!(wait_for(|| r.guard.late_writes() == 0 && r.no_temp_left()));
        assert_eq!((read(&t).as_str(), r.fake.bridge.current_gen()), ("second", Some(1)));
        // The thread of the guard remembers when it last asked.
        assert!(r.fake.log().matches("list_sessions").count() <= 1);
    }

    #[test]
    fn a_stuck_direct_write_blocks_only_its_file() {
        let (mut r, settled) = Rig::by_hand(150);
        r.fake.sessions("ERROR");
        let (t, u) = (r.file("t.txt", "old"), r.file("u.txt", "old"));
        assert_eq!(r.call("write_file", json!({ "path": t, "mode": "append", "content": "x", "hang": true })).0, "ERR \"unknown\"");
        assert_eq!(r.call("write_file", json!({ "path": t, "content": "x" })).0, "STUCK_WRITE");
        assert!(r.call("write_file", json!({ "path": u, "content": "x" })).0.contains("wrote"));
        // An error answer is not "no session", and a running command must not be cut off: no restart.
        for answer in ["ERROR", "PID: 7, Blocked: false, Runtime: 1s"] {
            r.fake.sessions(answer);
            r.guard.free_stuck_files(&mut None, &settled);
            assert_eq!(r.fake.bridge.current_gen(), Some(1), "{answer}");
        }
        r.fake.sessions("No active sessions");
        let mut last = None;
        r.guard.free_stuck_files(&mut last, &settled);
        assert_eq!((r.guard.late_writes(), r.fake.bridge.current_gen()), (0, Some(2)));
        assert!(r.call("write_file", json!({ "path": t, "content": "free" })).0.contains("wrote"));
        assert_eq!(read(&t), "free");
        // The next restart keeps its distance.
        r.call("write_file", json!({ "path": t, "mode": "append", "content": "x", "hang": true }));
        r.guard.free_stuck_files(&mut last, &settled);
        assert_eq!((r.guard.late_writes(), r.fake.bridge.current_gen()), (1, Some(2)), "too early");
        Arc::get_mut(&mut r.guard).unwrap().timing.restart_gap = Duration::ZERO;
        r.guard.free_stuck_files(&mut last, &settled);
        assert_eq!((r.guard.late_writes(), r.fake.bridge.current_gen()), (0, Some(3)), "after the gap");
    }

    #[test]
    fn four_late_writes_stop_all_writes() {
        let r = Rig::new(150);
        r.fake.sessions("PID: 7, Blocked: false, Runtime: 1s");
        for i in 0..4 {
            assert_eq!(r.call("write_file", json!({ "path": r.dir.join(format!("{i}")), "content": "x", "hang": true })).0, "WRITE_TIMEOUT");
        }
        assert_eq!(r.call("write_file", json!({ "path": r.dir.join("z"), "content": "x" })).0, "STUCK_WRITE");
        r.fake.sessions("No active sessions");
        assert!(wait_for(|| r.guard.late_writes() == 0 && r.no_temp_left()));
    }

    /// The hash belongs to the text the caller saw, and big files are hashed on request only.
    #[test]
    fn read_reports_the_hash() {
        let r = Rig::new(SLOW_MS);
        let t = r.file("t.txt", "old");
        assert_eq!(r.call("read_file", json!({ "path": t })).1["sha256"], json!(sha("old")));
        let big = r.file("big.txt", &"b".repeat(HASH_UP_TO as usize + 1));
        assert!(r.call("read_file", json!({ "path": big })).1.is_empty());
        let (_, meta) = r.call("read_file", json!({ "path": big, "want_sha256": true }));
        assert_eq!(meta["sha256"], json!(sha(&read(&big))));
    }
}
