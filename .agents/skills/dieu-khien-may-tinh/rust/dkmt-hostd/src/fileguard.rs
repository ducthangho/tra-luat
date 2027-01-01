//! Keeps sessions that share this PC from losing each other's file changes: one writer per file,
//! compare-and-write by SHA-256, a copy of what a write replaces, and an orderly drain.

use crate::basics::EnvCtx;
use crate::bridge::{lock, BridgeCallError, DesktopCommanderBridge, ExecutedFlag};
use crate::sha256::{compress, generate_random_secret_hex, sha256, sha256_from, INIT};
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs::{self, File, OpenOptions};
use std::io::{self, Read, Seek, Write};
use std::path::{Component, Path, PathBuf};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{mpsc, Arc, Condvar, Mutex, OnceLock, PoisonError};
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
    refusal_answer(code, false, why)
}

fn refusal_answer(code: &str, restored: bool, why: &str) -> Value {
    let head = if restored {
        "ghi lỗi, đã khôi phục nội dung cũ"
    } else {
        "chưa ghi gì"
    };
    let text = format!("DKMT_REFUSED {}: {}\n{}", code, head, why);
    let mut meta = Map::from_iter([("refused".to_string(), json!(code))]);
    if restored {
        meta.insert("restored".to_string(), json!(true));
    }
    json!({ "result": {
        "content": [{ "type": "text", "text": text }],
        "isError": true,
        "_dkmt": meta,
    } })
}

enum Stop {
    Refused(&'static str, String),
    /// Writing in place failed after touching the target, and the old bytes were written back.
    Restored(&'static str, String),
    Bridge(BridgeCallError),
    /// Desktop Commander refused; this is its answer.
    Answered(Value),
    /// The target is damaged; this answer says where its content is. `true`: also in the temporary file.
    Torn(Value, bool),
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
fn file_id_handle(f: &File) -> io::Result<((u64, u64), u64)> {
    use std::os::windows::io::AsRawHandle;
    extern "system" {
        // BY_HANDLE_FILE_INFORMATION is thirteen DWORDs.
        fn GetFileInformationByHandle(h: *mut core::ffi::c_void, info: *mut [u32; 13]) -> i32;
    }
    let mut info = [0u32; 13];
    // SAFETY: valid handle, buffer of the documented size.
    if unsafe { GetFileInformationByHandle(f.as_raw_handle() as _, &mut info) } == 0 {
        return Err(io::Error::last_os_error());
    }
    let index = (u64::from(info[11]) << 32) | u64::from(info[12]);
    Ok(((u64::from(info[7]), index), u64::from(info[10])))
}

#[cfg(windows)]
fn file_id(path: &Path, _: &fs::Metadata) -> io::Result<((u64, u64), u64)> {
    use std::os::windows::fs::OpenOptionsExt;
    const BACKUP_SEMANTICS_NO_FOLLOW: u32 = 0x0200_0000 | 0x0020_0000;
    // No access rights asked for, so another program's share mode cannot refuse this.
    let f = OpenOptions::new()
        .access_mode(0)
        .custom_flags(BACKUP_SEMANTICS_NO_FOLLOW)
        .open(path)?;
    file_id_handle(&f)
}

fn stat(path: &Path, meta: &fs::Metadata) -> io::Result<Stat> {
    let (id, links) = file_id(path, meta)?;
    Ok(Stat { id, links, len: meta.len(), modified: meta.modified().ok() })
}

fn stat_of_file(file: &File) -> io::Result<Stat> {
    let meta = file.metadata()?;
    #[cfg(unix)]
    let (id, links) = {
        use std::os::unix::fs::MetadataExt;
        ((meta.dev(), meta.ino()), meta.nlink())
    };
    #[cfg(windows)]
    let (id, links) = file_id_handle(file)?;
    Ok(Stat { id, links, len: meta.len(), modified: meta.modified().ok() })
}

fn path_absent(p: &Path) -> bool {
    matches!(fs::symlink_metadata(p), Err(e) if e.kind() == io::ErrorKind::NotFound)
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
/// On error, the boolean tells whether the old target name was already removed.
#[cfg(unix)]
fn swap_in(tmp: &Path, target: &Path) -> Result<(), (io::Error, bool)> {
    use std::os::unix::fs::{chown, MetadataExt};
    let run = || {
        let (old, new) = (fs::metadata(target)?, fs::metadata(tmp)?);
        if (old.uid(), old.gid()) != (new.uid(), new.gid()) {
            chown(tmp, Some(old.uid()), Some(old.gid()))?;
        }
        fs::set_permissions(tmp, old.permissions())?;
        fs::rename(tmp, target)
    };
    run().map_err(|e| (e, false))
}

#[cfg(windows)]
fn swap_in(tmp: &Path, target: &Path) -> Result<(), (io::Error, bool)> {
    crate::osutil::replace_keeping_acl(tmp, target).map_err(|e| {
        // ERROR_UNABLE_TO_MOVE_REPLACEMENT (1176) means the old target was already removed/renamed.
        let lost = e.raw_os_error() == Some(1176) || path_absent(target);
        (e, lost)
    })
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

/// Open an existing file to write over it. On Windows no other program can write to it meanwhile,
/// unless one already has it open for writing.
fn open_to_replace(path: &Path) -> io::Result<File> {
    let mut opts = OpenOptions::new();
    opts.read(true).write(true);
    #[cfg(windows)]
    {
        const SHARE_READ: u32 = 1;
        let alone = std::os::windows::fs::OpenOptionsExt::share_mode(&mut opts.clone(), SHARE_READ).open(path);
        if alone.is_ok() {
            return alone;
        }
    }
    opts.open(path)
}

/// Down to the disk. Some drives cannot be asked for that.
fn flush(file: &File) -> io::Result<()> {
    let cannot = Some(if cfg!(windows) { 1 } else { 22 });
    file.sync_data().or_else(|e| if e.raw_os_error() == cannot { Ok(()) } else { Err(e) })
}

fn pour(mut from: impl Read, mut to: &File) -> io::Result<()> {
    to.rewind()?;
    let len = io::copy(&mut from, &mut to)?;
    to.set_len(len)?;
    flush(to)
}

fn pour_new(mut from: impl Read, mut to: &File, old_len: u64, fail_at: Option<u64>) -> Result<(), (io::Error, bool)> {
    to.rewind().map_err(|e| (e, false))?;
    let (mut touched, mut len, mut buf) = (false, 0u64, [0u8; 65536]);
    loop {
        match from.read(&mut buf) {
            Ok(0) => break,
            Ok(n) => {
                let mut off = 0;
                while off < n {
                    let end = fail_at.map_or(n, |at| n.min(off + (at.saturating_sub(len) as usize)));
                    if end == off {
                        return Err((io::Error::new(io::ErrorKind::PermissionDenied, "locked"), touched));
                    }
                    match to.write(&buf[off..end]) {
                        Ok(0) => return Err((io::Error::new(io::ErrorKind::WriteZero, "write zero"), touched)),
                        Ok(w) => {
                            touched = true;
                            off += w;
                            len += w as u64;
                        }
                        Err(e) if e.kind() == io::ErrorKind::Interrupted => {}
                        Err(e) => return Err((e, touched)),
                    }
                }
            }
            Err(e) if e.kind() == io::ErrorKind::Interrupted => {}
            Err(e) => return Err((e, touched)),
        }
    }
    if len != old_len {
        to.set_len(len).map_err(|e| (e, touched))?;
        touched = true;
    }
    #[cfg(test)]
    if fail_at == Some(u64::MAX) { return Err((io::Error::other("flush failed"), touched)); }
    flush(to).map_err(|e| (e, touched))
}

enum NotReplaced {
    /// The file does not hold what was copied or its metadata changed: nothing was written.
    Changed,
    /// Failed before touching any byte of the target file.
    Untouched(io::Error),
    /// Failed mid-write, and the old bytes were restored in full.
    Restored(io::Error),
    /// Neither the new text nor the old one could be written in full.
    Torn(io::Error),
}

/// Put new content into an existing file that keeps all its names. Both `old_stat` and `copy_sha`
/// are verified directly on the open handle before any byte is written, and `old` is put back on error.
fn write_in_place(
    new: impl Read, old: impl Read, path: &Path, old_stat: &Stat, copy_sha: &str, fail_at: Option<u64>,
) -> Result<(), NotReplaced> {
    use NotReplaced::*;
    let check_path = || -> Result<fs::Metadata, NotReplaced> {
        let m = fs::symlink_metadata(path)
            .map_err(|e| if e.kind() == io::ErrorKind::NotFound { Changed } else { Untouched(e) })?;
        (!m.file_type().is_symlink()).then_some(m).ok_or(Changed)
    };
    check_path()?;
    let file = open_to_replace(path)
        .map_err(|e| if e.kind() == io::ErrorKind::NotFound { Changed } else { Untouched(e) })?;
    if stat_of_file(&file).map_err(Untouched)? != *old_stat {
        return Err(Changed);
    }
    let after = check_path()?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        if (after.dev(), after.ino()) != old_stat.id {
            return Err(Changed);
        }
    }
    let _ = after;
    if digest(&file, None).map_err(Untouched)? != copy_sha {
        return Err(Changed);
    }
    pour_new(new, &file, old_stat.len, fail_at).map_err(|(e, touched)| {
        if !touched {
            return Untouched(e);
        }
        match pour(old, &file) {
            Ok(()) => Restored(e),
            Err(_) => Torn(e),
        }
    })
}

// ---------------------------------------------------------------- copies of replaced files

type SaveError = (String, Option<String>);
fn plain_err(why: impl Into<String>) -> SaveError { (why.into(), None) }

pub struct Backup {
    root: PathBuf,
    /// Their `*.json` files hold tunnel tokens.
    config_dirs: Vec<PathBuf>,
    max_file: u64,
    max_total: u64,
    keep_free: u64,
    free_bytes: fn(&Path) -> Option<u64>,
    prepared: AtomicBool,
    #[cfg(test)] fail_remove: Mutex<Option<PathBuf>>,
    #[cfg(test)] grow_on_copy: std::sync::atomic::AtomicU8,
    #[cfg(test)] lock_wait: Duration,
    #[cfg(test)] steal_lock_on_ledger_write: AtomicBool,
}

const KEEP: Duration = Duration::from_secs(7 * 24 * 3600);
const KEEP_SECRET: Duration = Duration::from_secs(24 * 3600);

type LocalPending = BTreeMap<PathBuf, u64>;
type StoreSlot = (LocalPending, BTreeSet<PathBuf>, BTreeMap<PathBuf, PathBuf>);
static STORES: OnceLock<Mutex<BTreeMap<PathBuf, Arc<Mutex<StoreSlot>>>>> = OnceLock::new();
static PROC_NONCE: OnceLock<String> = OnceLock::new();

fn canon_key(p: &Path) -> PathBuf {
    let raw = real_path(p).unwrap_or_else(|_| match fs::read_link(p) { Ok(t) => canon_key(&p.parent().filter(|_| t.is_relative()).map_or(t.clone(), |d| d.join(&t))), Err(_) => p.parent().zip(p.file_name()).map_or_else(|| p.to_path_buf(), |(d, n)| canon_key(d).join(n)) });
    if cfg!(windows) { PathBuf::from(raw.to_string_lossy().to_lowercase()) } else { raw }
}
fn store_slot(root: &Path) -> Arc<Mutex<StoreSlot>> { lock(STORES.get_or_init(Mutex::default)).entry(canon_key(root)).or_insert_with(|| Arc::new(Mutex::new((BTreeMap::new(), BTreeSet::new(), BTreeMap::new())))).clone() }

#[cfg(target_os = "linux")]
fn proc_token(pid: u32) -> Option<u64> {
    let s = (pid > 0).then(|| fs::read_to_string(format!("/proc/{pid}/stat")).ok())??;
    let mut it = s.rsplit_once(") ")?.1.split_whitespace();
    (!matches!(it.next()?, "Z" | "X")).then(|| it.nth(18)?.parse::<u64>().ok().map(|v| v.max(1)))?
}
#[cfg(all(unix, not(target_os = "linux")))]
fn proc_token(pid: u32) -> Option<u64> { extern "C" { fn kill(pid: i32, sig: i32) -> i32; } (pid > 0 && (unsafe { kill(pid as i32, 0) } == 0 || io::Error::last_os_error().raw_os_error() == Some(1))).then_some(1) }
#[cfg(windows)]
fn proc_token(pid: u32) -> Option<u64> {
    extern "system" { fn OpenProcess(a: u32, i: i32, p: u32) -> *mut core::ffi::c_void; fn GetExitCodeProcess(h: *mut core::ffi::c_void, c: *mut u32) -> i32; fn GetProcessTimes(h: *mut core::ffi::c_void, cr: *mut u64, ex: *mut u64, kr: *mut u64, us: *mut u64) -> i32; fn CloseHandle(h: *mut core::ffi::c_void) -> i32; }
    (pid > 0).then(|| unsafe { let (h, mut c, mut cr, mut u) = (OpenProcess(0x1000, 0, pid), 0u32, 0u64, 0u64); (!h.is_null()).then(|| { let t = (GetExitCodeProcess(h, &mut c) != 0 && c == 259 && GetProcessTimes(h, &mut cr, &mut u, &mut u, &mut u) != 0).then(|| cr.max(1)); CloseHandle(h); t })? })?
}

fn copy_bounded(mut src: impl Read, dst: &mut File, limit: u64) -> io::Result<String> {
    let (sha, mut extra) = (digest(src.by_ref().take(limit), Some(dst))?, [0u8; 1]);
    loop {
        match src.read(&mut extra) {
            Ok(0) => return flush(dst).map(|_| sha),
            Ok(_) => return Err(io::Error::other("tệp đang dài thêm")),
            Err(e) if e.kind() == io::ErrorKind::Interrupted => {}
            Err(e) => return Err(e),
        }
    }
}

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

/// Does this text give a secret of this tool a value?
fn holds_a_secret(text: &[u8]) -> bool {
    let value = |rest: &[u8]| {
        let rest = rest.trim_ascii_start().strip_prefix(b":")?.trim_ascii_start().strip_prefix(b"\"")?;
        rest.iter().position(|b| !b.is_ascii_graphic() || *b == b'"').filter(|n| *n >= 32 && rest[*n] == b'"')
    };
    ["\"localSecret\"", "\"connectToken\"", "\"token\""].iter().any(|name| {
        text.windows(name.len()).enumerate().any(|(i, w)| w == name.as_bytes() && value(&text[i + name.len()..]).is_some())
    })
}

fn strip_copy_affixes(mut s: &str) -> (&str, bool, bool) {
    let (mut host_copy, mut secret_copy) = (false, false);
    loop {
        if let Some(r) = s.strip_prefix("copy of ") { s = r; continue; }
        let b = s.as_bytes();
        if b.len() > 24 && b[9] == b'-' && b[14] == b'-' && b[23] == b'-'
            && b[..9].iter().all(u8::is_ascii_digit)
            && (b[10] == b's' || b[10].is_ascii_hexdigit())
            && b[11..14].iter().chain(&b[15..23]).all(u8::is_ascii_hexdigit)
        {
            if b[10] == b's' { secret_copy = true; }
            s = &s[24..];
            host_copy = true;
            continue;
        }
        break;
    }
    for suf in [".bak", ".old", ".orig", ".copy"] {
        if let Some(r) = s.strip_suffix(suf) { s = r; }
    }
    (s, host_copy, secret_copy)
}

impl Backup {
    pub fn new(ctx: &EnvCtx) -> Self {
        let home = ctx.home_dir().join(".dkmt");
        Self {
            root: home.join("backup"),
            // `devtunnel-host.ps1` keeps its state in the last one.
            config_dirs: vec![home, ctx.config_dir(), ctx.state_dir(), ctx.home_dir().join(".gemini").join("config")],
            max_file: 200 * MB,
            max_total: 500 * MB,
            keep_free: 100 * MB,
            free_bytes,
            prepared: AtomicBool::new(false),
            #[cfg(test)] fail_remove: Mutex::default(),
            #[cfg(test)] grow_on_copy: std::sync::atomic::AtomicU8::new(0),
            #[cfg(test)] lock_wait: Duration::from_secs(10),
            #[cfg(test)] steal_lock_on_ledger_write: AtomicBool::new(false),
        }
    }

    fn in_store(&self, path: &Path) -> bool { path.starts_with(&self.root) || canon_key(path).starts_with(canon_key(&self.root)) }
    fn rel_key(&self, path: &Path) -> PathBuf {
        let rel = path.strip_prefix(&self.root).ok().map(Path::to_path_buf)
            .or_else(|| canon_key(path).strip_prefix(canon_key(&self.root)).ok().map(Path::to_path_buf))
            .unwrap_or_else(|| path.parent().and_then(Path::file_name).into_iter().chain(path.file_name()).collect());
        if cfg!(windows) { PathBuf::from(rel.to_string_lossy().to_lowercase()) } else { rel }
    }
    fn drop_temp_alias(local: &mut LocalPending, path: &Path) { if let Some(n) = path.file_name().filter(|n| n.to_string_lossy().starts_with(".dkmt-tmp-")) { local.retain(|k, _| k.file_name() != Some(n)); } }
    fn unlink(&self, path: &Path) -> io::Result<()> {
        #[cfg(test)] if lock(&self.fail_remove).as_deref().is_some_and(|p| p.as_os_str().is_empty() || p == path) { return Err(io::Error::new(io::ErrorKind::PermissionDenied, "locked by test")); }
        fs::remove_file(path).or_else(|_| fs::remove_dir(path))
    }

    fn defer_release(&self, key: &Path, path: &Path) {
        let slot = store_slot(&self.root);
        let mut st = lock(&slot);
        let (local, deferred, deferred_w) = &mut *st;
        deferred.insert(key.to_path_buf());
        deferred_w.remove(key);
        if let Some(n) = path.file_name().filter(|n| n.to_string_lossy().starts_with(".dkmt-tmp-")) {
            for k in local.keys().filter(|k| k.file_name() == Some(n)) { deferred.insert(k.clone()); deferred_w.remove(k); }
        }
    }
    fn defer_withdraw(&self, key: &Path, path: &Path) {
        let slot = store_slot(&self.root);
        let mut st = lock(&slot);
        let (_, deferred, deferred_w) = &mut *st;
        if !deferred.contains(key) { deferred_w.insert(key.to_path_buf(), path.to_path_buf()); }
    }

    fn with_store<R>(&self, create: bool, f: impl FnOnce(&mut LocalPending, &LocalPending) -> R) -> Result<R, String> {
        if create { self.make_dir(&self.root)?; }
        let slot = store_slot(&self.root);
        let mut st = lock(&slot);
        let (local, deferred, deferred_w) = &mut *st;
        if !create && !self.root.exists() {
            for k in deferred.iter().chain(deferred_w.keys()) { local.remove(k); }
            deferred.clear();
            deferred_w.clear();
            let all = local.clone();
            return Ok(f(local, &all));
        }
        let wait = { #[cfg(test)] { self.lock_wait } #[cfg(not(test))] { Duration::from_secs(10) } };
        let _os_lock = crate::osutil::FileLock::acquire(&self.root.join(".store"), wait)
            .map_err(|e| format!("kho bản lưu đang bận: {}", e))?;
        let (my_pid, my_tok, my_nonce) = (std::process::id(), proc_token(std::process::id()).unwrap_or(1), PROC_NONCE.get_or_init(|| generate_random_secret_hex()[..16].to_string()).as_str());
        let ledger = self.root.join(".pending.json");
        let (saved, ledger_existed): (Vec<(u32, u64, String, PathBuf, u64)>, bool) = match fs::read_to_string(&ledger) {
            Ok(s) => (serde_json::from_str(&s).map_err(|e| format!("sổ chờ bản lưu bị hỏng: {}", e))?, true),
            Err(e) if e.kind() == io::ErrorKind::NotFound => (Vec::new(), false),
            Err(e) => return Err(format!("không đọc được sổ chờ bản lưu: {}", e)),
        };
        let (mut ext, mut all) = (Vec::new(), BTreeMap::new());
        for it in saved.iter().filter(|it| it.0 != my_pid && it.1 != 0 && proc_token(it.0) == Some(it.1)) { all.insert(it.3.clone(), it.4); ext.push(it.clone()); }
        let mut next = local.clone();
        for k in deferred.iter() { next.remove(k); }
        let mut done_w = Vec::new();
        for (k, p) in deferred_w.iter() {
            if match self.unlink(p) { Ok(()) => true, Err(e) if e.kind() == io::ErrorKind::NotFound => true, Err(_) => false } {
                Self::drop_temp_alias(&mut next, p);
                next.remove(k);
                done_w.push(k.clone());
            }
        }
        all.extend(next.iter().map(|(k, &n)| (k.clone(), n)));
        let out = f(&mut next, &all);
        #[cfg(test)]
        if self.steal_lock_on_ledger_write.swap(false, Ordering::SeqCst) {
            let _ = fs::write(self.root.join(".store.lock"), "stolen-by-other-process");
        }
        let mut desired = ext;
        desired.extend(next.iter().map(|(k, &n)| (my_pid, my_tok, my_nonce.to_string(), k.clone(), n)));
        if desired.is_empty() {
            if ledger_existed {
                if !crate::osutil::locks_intact(&ledger) { return Err("mất khoá sổ chờ bản lưu".into()); }
                match fs::remove_file(&ledger) {
                    Ok(()) => {}
                    Err(e) if e.kind() == io::ErrorKind::NotFound => {}
                    Err(e) => return Err(format!("không xoá được sổ chờ bản lưu: {}", e)),
                }
            }
        } else if !ledger_existed || desired != saved {
            let bytes = serde_json::to_vec(&desired).map_err(|e| format!("không mã hoá được sổ chờ bản lưu: {}", e))?;
            crate::osutil::atomic_write_private(&ledger, &bytes)
                .map_err(|e| format!("không ghi được sổ chờ bản lưu: {}", e))?;
        }
        *local = next;
        deferred.clear();
        for k in done_w { deferred_w.remove(&k); }
        Ok(out)
    }

    #[cfg(test)]
    fn pending_stats(&self) -> (usize, u64) { self.with_store(false, |_, all| (all.len(), all.values().sum())).unwrap_or((0, 0)) }
    fn withdraw(&self, path: &Path) -> io::Result<()> {
        if !self.in_store(path) {
            return match self.unlink(path) { Ok(()) => Ok(()), Err(e) if e.kind() == io::ErrorKind::NotFound => Ok(()), Err(e) => Err(e) };
        }
        let key = self.rel_key(path);
        let mut unlinked = false;
        match self.with_store(false, |local, _| { Self::drop_temp_alias(local, path); let gone = self.unlink(path); if gone.is_ok() || gone.as_ref().is_err_and(|e| e.kind() == io::ErrorKind::NotFound) { unlinked = true; } local.remove(&key); gone }) {
            Ok(Ok(())) => Ok(()),
            Ok(Err(e)) if e.kind() == io::ErrorKind::NotFound => Ok(()),
            Ok(Err(e)) => Err(e),
            Err(e) => { if unlinked { self.defer_release(&key, path); } else { self.defer_withdraw(&key, path); } Err(io::Error::other(e)) }
        }
    }
    fn release_temp(&self, path: &Path) { let k = self.rel_key(path); if self.with_store(false, |local, _| { Self::drop_temp_alias(local, path); local.remove(&k); }).is_err() { self.defer_release(&k, path); } }
    fn keep(&self, copy: &Path, now: SystemTime) -> Option<u64> {
        let k = self.rel_key(copy);
        match self.with_store(false, |local, all| { local.remove(&k); let mut pend = all.clone(); pend.remove(&k); self.clean_locked(now, &pend, Some(&k)) }) {
            Ok(v) => v,
            Err(_) => { self.defer_release(&k, copy); None }
        }
    }

    fn is_secret(&self, path: &Path) -> bool {
        let name = path.file_name().unwrap_or_default().to_string_lossy().to_lowercase();
        let ext = name.rsplit_once('.').map(|(_, e)| e).unwrap_or("");
        let (base, from_host_copy, secret_copy) = strip_copy_affixes(&name);
        let same = |a: &Path, b: &Path| {
            a.to_string_lossy().to_lowercase() == b.to_string_lossy().to_lowercase()
                || real_path(a).ok().zip(real_path(b).ok()).is_some_and(|(a, b)| a == b)
        };
        let sdir = self.root.join("secret");
        let in_secret_dir = path.parent().is_some_and(|p| same(p, &sdir));
        let in_references = path.parent().and_then(Path::file_name).is_some_and(|d| d.to_string_lossy().eq_ignore_ascii_case("references"))
            && matches!(base, "devices.json" | "cloud-bundle.json");
        let dkmt_json_copy = base.starts_with("dkmt-") && (base.contains(".json") || (from_host_copy && base.len() >= 16));
        let host_cfg = ["config.json", "devices.json", "mcp_config.json", "cloud-bundle.json"]
            .iter()
            .any(|k| base == *k || (base.len() >= 16 && k.starts_with(base)));
        name.starts_with(".env")
            || name.starts_with("id_")
            || matches!(name.as_str(), ".npmrc" | ".netrc" | ".pypirc")
            || matches!(ext, "pem" | "key" | "pfx" | "p12" | "ppk" | "jks" | "keystore" | "kdbx")
            || ["credential", "secret", "token", "cookie"].iter().any(|w| name.contains(w))
            || (matches!(ext, "json" | "jsonl")
                && path.parent().is_some_and(|p| self.config_dirs.iter().any(|d| same(p, d))))
            || in_secret_dir
            || in_references
            || dkmt_json_copy
            || secret_copy
            || (from_host_copy && host_cfg)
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

    /// Copy `src`. `names` are all paths the caller knows it by. Returns the copy and its hash, reserved as pending.
    fn save(&self, src: &Path, names: &[&Path], now: SystemTime) -> Result<(PathBuf, String), SaveError> {
        let mut from = File::open(src).map_err(|e| plain_err(format!("không đọc được tệp cũ: {}", e)))?;
        let len = from.metadata().map_err(|e| plain_err(e.to_string()))?.len();
        if len > self.max_file {
            return Err(plain_err(format!("tệp cũ quá lớn để lưu lại ({} MB)", len / MB)));
        }
        let mut text = Vec::new();
        if len <= MB {
            (&mut from).take(MB).read_to_end(&mut text).and_then(|_| from.rewind()).map_err(|e| plain_err(format!("không đọc được tệp cũ: {}", e)))?;
        }
        let secret_inside = holds_a_secret(&text);
        let (day, time) = utc(now);
        let real = real_path(src).ok();
        let secret = names.iter().copied().chain(real.as_deref()).any(|n| self.is_secret(n)) || secret_inside;
        let dir = self.root.join(if secret { "secret" } else { &day });
        self.make_dir(&dir).map_err(plain_err)?;
        if (self.free_bytes)(&dir).is_some_and(|free| free < len + self.keep_free) {
            return Err(plain_err("ổ đĩa chứa bản cũ không còn đủ chỗ"));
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
            let rhex = generate_random_secret_hex();
            let tag = if secret { format!("s{}", &rhex[..3]) } else { rhex[..4].to_string() };
            let name = format!("{}-{}-{}-{}", time, tag, id, clean.trim_end_matches(['.', ' ']));
            let path = dir.join(name);
            let mut created = false;
            let opened = match self.with_store(true, |local, all| {
                if all.values().sum::<u64>().saturating_add(len) > self.max_total { return Ok(None); }
                let _ = fs::create_dir_all(&dir);
                opts.open(&path).map(|f| { created = true; local.insert(self.rel_key(&path), len); Some(f) })
            }) {
                Ok(v) => v,
                Err(e) => {
                    if created { let _ = self.unlink(&path); }
                    return Err(plain_err(e));
                }
            };
            let mut to = match opened {
                Ok(Some(f)) => f,
                Ok(None) => return Err(plain_err("quá nhiều lệnh ghi đang chạy cùng giữ bản cũ; thử lại sau")),
                // Taken, or the day's folder was just pruned as empty.
                Err(e) if e.kind() == io::ErrorKind::AlreadyExists => continue,
                Err(e) if e.kind() == io::ErrorKind::NotFound => { self.make_dir(&dir).map_err(plain_err)?; continue; }
                Err(e) => return Err(plain_err(format!("không tạo được bản cũ: {}", e))),
            };
            let extra_byte: &[u8] = { #[cfg(test)] { match self.grow_on_copy.swap(0, Ordering::SeqCst) { 1 => { let _ = OpenOptions::new().append(true).open(src).and_then(|mut f| f.write_all(b"!")); b"" } 2 => b"!", _ => b"" } } #[cfg(not(test))] { b"" } };
            return match copy_bounded((&mut from).chain(extra_byte), &mut to, len) {
                Ok(sha) => Ok((path, sha)),
                Err(e) => {
                    drop(to);
                    let leftover = self.withdraw(&path).err().map(|re| format!("bản sao thừa còn ở {} ({})", path.display(), re));
                    Err((format!("không chép được bản cũ: {}", e), leftover))
                }
            };
        }
        Err(plain_err("không đặt được tên cho bản cũ"))
    }

    pub fn prune(&self, now: SystemTime) { let _ = self.with_store(false, |_, all| { self.clean_locked(now, all, None); }); }

    fn clean_locked(&self, now: SystemTime, pending: &LocalPending, protect: Option<&Path>) -> Option<u64> {
        let (mut kept, mut protected_len) = (Vec::new(), 0u64);
        for dir in fs::read_dir(&self.root).into_iter().flatten().flatten() {
            let dname = dir.file_name();
            if dname.to_string_lossy().starts_with('.') { continue; }
            let keep = if dname == "secret" { KEEP_SECRET } else { KEEP };
            for f in fs::read_dir(dir.path()).into_iter().flatten().flatten() {
                let path = f.path();
                let key = self.rel_key(&path);
                if pending.contains_key(&key) { continue; }
                let Some(meta) = f.metadata().ok().filter(|m| m.is_file()) else { continue; };
                if protect == Some(key.as_path()) { protected_len = protected_len.saturating_add(meta.len()); continue; }
                let is_temp = f.file_name().to_string_lossy().starts_with(".dkmt-tmp-");
                let saved = meta.modified().unwrap_or(UNIX_EPOCH);
                if now.duration_since(saved).is_ok_and(|age| age > keep) {
                    let _ = self.unlink(&path);
                } else if !is_temp {
                    kept.push((saved, meta.len(), path));
                }
            }
        }
        kept.sort();
        let mut total: u64 = protected_len.saturating_add(kept.iter().map(|k| k.1).sum::<u64>());
        for (_, len, path) in kept {
            if total <= self.max_total { break; }
            if self.unlink(&path).is_ok() { total = total.saturating_sub(len); }
        }
        for dir in fs::read_dir(&self.root).into_iter().flatten().flatten() {
            if !dir.file_name().to_string_lossy().starts_with('.') { let _ = fs::remove_dir(dir.path()); }
        }
        (total > self.max_total).then(|| total - self.max_total)
    }
}

// ---------------------------------------------------------------- the guard

const fn platform_retry_attempts(is_windows: bool) -> u32 {
    if is_windows { 40 } else { 1 }
}

fn is_cross_device(e: &io::Error, is_windows: bool) -> bool {
    e.raw_os_error() == Some(if is_windows { 17 } else { 18 })
}

pub struct Timing {
    lock_wait: Duration,
    ask_sessions: Duration,
    restart_gap: Duration,
    tick: Duration,
    retry_attempts: u32,
    retry_sleep: Duration,
    retry_limit: Duration,
}

impl Default for Timing {
    fn default() -> Self {
        let s = Duration::from_secs;
        Self {
            lock_wait: s(10),
            ask_sessions: s(5),
            restart_gap: s(60),
            tick: s(1),
            retry_attempts: platform_retry_attempts(cfg!(windows)),
            retry_sleep: Duration::from_millis(50),
            retry_limit: s(2),
        }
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
    trouble: Mutex<Trouble>,
}

/// What a test lets go wrong.
#[cfg(test)]
#[derive(Default)]
struct Trouble {
    swap: &'static str,
    names_held: u32,
    torn_back: Option<u64>,
    no_room_beside: bool,
    torn: Option<u64>,
    outside: Option<u32>,
    how: &'static str,
    outside_at_copy: bool,
    outside_after_copy: bool,
    sleeps: u32,
    sleep_reqs: Vec<(Duration, Duration)>,
    fake_now: Option<Instant>,
    cur_deadline: Option<Instant>,
    wakeup_lag_ms: u64,
    slow_check_ms: u64,
    write_fail_at: Option<u64>,
    drop_copy_before_put: bool,
    drop_tmp_on_torn: bool,
    logs: Vec<String>,
}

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

/// What is known of the content that a write replaces.
struct Before<'a> {
    names: [&'a Path; 2],
    expected: Option<&'a str>,
    copy: Option<(PathBuf, String)>,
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
            trouble: Mutex::default(),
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
                    let _ = self.backup.withdraw(&tmp);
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
        // A folder without a real path, as on some virtual drives, still has files to protect.
        let real = |p: &Path| real_path(p).ok().or(old.is_some().then(|| p.to_path_buf()));
        if let (Some(dir), Some(name)) = (path.parent().and_then(real), path.file_name()) {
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
            if Instant::now() > deadline {
                return Err(Refused("BUSY", "tệp hay thư mục này đổi liên tục; thử lại sau".to_string()));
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
            let _ = self.backup.withdraw(tmp);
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
            Err(Stop::Restored(code, why)) => Ok((refusal_answer(code, true, &why), Meta::new())),
            Err(Stop::Bridge(e)) => Err(e),
            Err(Stop::Answered(answer) | Stop::Torn(answer, _)) => Ok((answer, Meta::new())),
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
        if tool == "write_pdf" {
            if args.get("outputPath").is_some_and(|v| v.is_null() || v == "") {
                args.remove("outputPath");
            } else if args.get("outputPath").is_some_and(|v| !v.is_string()) {
                return Err(Refused("BAD_PATH", "outputPath phải là chuỗi".to_string()));
            }
        }
        if tool == "write_file" && args.get("mode").is_some_and(|v| !v.is_null() && !matches!(v.as_str(), Some("rewrite" | "append"))) {
            return Err(Refused("BAD_PATH", "mode của write_file phải là rewrite hoặc append".to_string()));
        }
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
        let appending = tool == "write_file" && args.get("mode").and_then(|m| m.as_str()) == Some("append");
        if tool == "write_file" && args.get("mode").is_none_or(Value::is_null) {
            args.insert("mode".to_string(), json!("rewrite"));
        }

        let path = target.path.as_path();
        let replaces = tool != "edit_block" && !appending;
        // Before a copy is made: a move that cannot happen replaces nothing.
        if let (Some(from), Some(_)) = (&source, &target.old) {
            self.may_move(from, path)?;
        }
        let same_move = moving && source.as_ref().zip(target.old.as_ref()).is_some_and(|(from, old)| {
            !fs::symlink_metadata(&from.path).is_ok_and(|m| m.file_type().is_symlink()) && from.old.as_ref().is_some_and(|f| f.id == old.id)
        });
        let raw_path = PathBuf::from(&raw);
        let mut before = Before { names: [path, raw_path.as_path()], expected, copy: None };
        match (expected, &target.old) {
            (Some(_), None) => return Err(changed("tệp đích không tồn tại")),
            (Some(want), Some(_)) => {
                let now = hash_file(path)
                    .map_err(|e| Refused("BUSY", format!("không đọc được tệp để so băm: {}", e)))?;
                if now != want {
                    return Err(changed("tệp đã khác bản bạn đọc; đọc lại rồi hãy ghi"));
                }
            }
            (None, Some(_)) if replaces && !same_move => {
                let (copy, sha) = self.save(&target, &before.names, None)?;
                warn(meta, format!("Lệnh không kèm expected_sha256; bản cũ lưu tại {} (sha256 {})", copy.display(), sha));
                before.copy = Some((copy, sha));
            }
            _ => {}
        }

        // Desktop Commander never writes over an existing file itself: it could do so long after the
        // comparison, or stop halfway.
        if replaces && (target.old.is_some() || !moving && !held.keys.is_empty() && can_swap(path)) {
            let want_sha = before.expected.or_else(|| before.copy.as_ref().map(|c| c.1.as_str()));
            let (done, replaced) = match &source {
                Some(from) => match self.move_onto(&from.path, &target, want_sha) {
                    Ok((v, rep)) => (Ok(Some(v)), rep),
                    Err(e) => (Err(e), false),
                },
                None => (self.write_beside(tool, slot, &args, &target, &mut before, &mut held, meta), true),
            };
            if let Some(answer) = self.end_copy(done, replaced, before, meta)? {
                if !failed(&answer) {
                    self.report_hash(path, want, meta);
                }
                return Ok(answer);
            }
        }
        let answer = self.run(tool, args, &mut held, None)?;
        if !failed(&answer) {
            self.report_hash(path, want, meta);
        }
        Ok(answer)
    }

    fn host_log(&self, msg: &str) {
        let clean = self.bridge.sanitize(msg);
        #[cfg(test)]
        lock(&self.trouble).logs.push(clean.clone());
        eprintln!("[fileguard] {}", clean);
    }

    /// The one end of a copy: kept when the target was replaced or torn, otherwise withdrawn.
    fn end_copy(&self, done: Result<Option<Value>, Stop>, replaced: bool, before: Before, meta: &mut Meta) -> Result<Option<Value>, Stop> {
        let Some((copy, _)) = before.copy else { return done };
        if matches!(&done, Err(Stop::Torn(..))) || (replaced && matches!(&done, Ok(Some(a)) if !failed(a))) {
            if let Some(excess) = self.backup.keep(&copy, SystemTime::now()) {
                let msg = format!("Kho bản lưu đang vượt hạn mức {} byte do có bản cũ không xoá được", excess);
                self.host_log(&msg);
                if matches!(&done, Ok(Some(_))) { warn(meta, msg); }
            }
            return done;
        }
        if let Err(e) = self.backup.withdraw(&copy) {
            let left = format!("bản sao thừa còn ở {} ({})", copy.display(), e);
            return match done {
                Err(Refused(code, why)) => Err(Refused(code, format!("{}; {}", why, left))),
                Err(Stop::Restored(code, why)) => Err(Stop::Restored(code, format!("{}; {}", why, left))),
                other => { self.host_log(&left); other }
            };
        }
        meta.remove("warnings");
        done
    }

    /// May the caller see this file or folder? Answered by Desktop Commander.
    fn ask(&self, path: &Path) -> Result<(), Stop> {
        let ask = Map::from_iter([("path".to_string(), json!(path))]);
        // A lost answer to this question is no lost answer to the write, which has not been sent.
        let asked = self.bridge.call_tool("get_file_info", ask, None).map_err(|e| match e.executed {
            ExecutedFlag::False => Stop::Bridge(e),
            _ => {
                let why = self.bridge.sanitize(&e.message);
                Refused("BACKUP_FAILED", format!("không hỏi được Desktop Commander về {}: {}", path.display(), why))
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
        Ok(())
    }

    /// A copy would show a file that Desktop Commander keeps from the caller, so it is asked first.
    fn save(&self, target: &Target, names: &[&Path], want_sha: Option<&str>) -> Result<(PathBuf, String), Stop> {
        self.copy(target.path.as_path(), names).map_err(|(stop, leftover)| {
            let primary = match self.same_stat(target) {
                Err(conflict) => conflict,
                Ok(()) => match want_sha.map(|w| (w, hash_file(&target.path))) {
                    Some((want, Ok(now))) if now != want => changed("tệp vừa bị chương trình khác sửa"),
                    Some((_, Err(e))) if e.kind() == io::ErrorKind::NotFound => changed("tệp vừa bị chương trình khác xoá"),
                    _ => stop,
                },
            };
            match (primary, leftover) {
                (Refused(code, why), Some(left)) => Refused(code, format!("{}; {}", why, left)),
                (other, _) => other,
            }
        })
    }

    fn copy(&self, path: &Path, names: &[&Path]) -> Result<(PathBuf, String), (Stop, Option<String>)> {
        self.ask(path).map_err(|e| (e, None))?;
        #[cfg(test)]
        {
            let t = lock(&self.trouble);
            if t.outside_at_copy { tests::meddle(path, t.how); }
        }
        let out = self.backup.save(path, names, SystemTime::now()).map_err(|(why, left)| (Refused("BACKUP_FAILED", why), left))?;
        #[cfg(test)]
        {
            let t = lock(&self.trouble);
            if t.outside_after_copy { tests::meddle(path, t.how); }
        }
        Ok(out)
    }

    /// A file or link that is not the target itself, and two folders that Desktop Commander allows, which
    /// is what it asks of a move.
    fn may_move(&self, from: &Target, to: &Path) -> Result<(), Stop> {
        let kind = fs::symlink_metadata(&from.path).map(|m| m.file_type());
        let why = match kind {
            Err(e) => format!("tệp nguồn: {}", e),
            Ok(kind) if kind.is_dir() => "nguồn là thư mục, đích là một tệp".to_string(),
            Ok(kind) if kind.is_symlink() && real_path(&from.path).ok() == real_path(to).ok() => "nguồn là liên kết tới chính tệp đích".to_string(),
            Ok(_) => {
                let dirs = BTreeSet::from_iter([&from.path, to].into_iter().filter_map(|p| p.parent()));
                return dirs.into_iter().try_for_each(|dir| self.ask(dir));
            }
        };
        Err(Refused("BAD_PATH", why))
    }

    fn now(&self) -> Instant {
        #[cfg(test)]
        if let Some(at) = lock(&self.trouble).fake_now { return at; }
        Instant::now()
    }

    fn advance_or_sleep(&self, d: Duration, count_retry: bool) {
        #[cfg(test)]
        {
            let mut t = lock(&self.trouble);
            if count_retry {
                t.sleeps += 1;
                let rem = t.cur_deadline.map_or(d, |dl| dl.saturating_duration_since(t.fake_now.unwrap_or_else(Instant::now)));
                t.sleep_reqs.push((rem, d));
            }
            let lag = if count_retry { Duration::from_millis(t.wakeup_lag_ms) } else { Duration::ZERO };
            if let Some(at) = &mut t.fake_now {
                *at += d + lag;
                return;
            }
        }
        let _ = count_retry;
        thread::sleep(d);
    }

    fn pause_retry(&self, deadline: Instant) -> bool {
        let rem = deadline.saturating_duration_since(self.now());
        if rem.is_zero() {
            return false;
        }
        let nap = self.timing.retry_sleep.min(rem);
        #[cfg(test)]
        { lock(&self.trouble).cur_deadline = Some(deadline); }
        self.advance_or_sleep(nap, true);
        self.now() < deadline
    }

    /// Move onto an existing file, without Desktop Commander: a rename that happens now or not at all.
    /// On Windows virus scanners keep files open briefly, so we retry within both the attempt count and
    /// the monotonic deadline, comparing metadata and content hash before every attempt.
    fn move_onto(&self, from: &Path, target: &Target, want_sha: Option<&str>) -> Result<(Value, bool), Stop> {
        let path = target.path.as_path();
        let tries = self.timing.retry_attempts.max(1);
        let deadline = self.now() + self.timing.retry_limit;
        let mut replaced = true;
        for left in (0..tries).rev() {
            self.still_the_same(target, want_sha)?;
            if self.now() >= deadline {
                return Err(Refused("WRITE_FAILED", "quá hạn thử chuyển tệp; tệp đích còn nguyên".to_string()));
            }
            let same_now = !fs::symlink_metadata(from).is_ok_and(|m| m.file_type().is_symlink())
                && fs::metadata(from).ok().and_then(|m| stat(from, &m).ok()).zip(target.old.as_ref()).is_some_and(|(a, b)| a.id == b.id);
            let tried = if self.held_by_a_test() {
                Err(io::ErrorKind::PermissionDenied.into())
            } else {
                fs::rename(from, path)
            };
            match tried {
                Ok(()) => { replaced = !same_now; break; }
                Err(e) if is_cross_device(&e, cfg!(windows)) => {
                    let why = "nguồn và đích ở hai ổ khác nhau; hãy chuyển tới một tên mới cạnh tệp đích, rồi chuyển tên ấy đè lên tệp đích";
                    return Err(Refused("WRITE_FAILED", why.to_string()));
                }
                Err(e) if left == 0 || !self.pause_retry(deadline) => {
                    return Err(Refused("WRITE_FAILED", format!("không chuyển được tệp: {}", e)));
                }
                Err(_) => {}
            }
        }
        let text = format!("Successfully moved {} to {}", from.display(), path.display());
        Ok((json!({ "result": { "content": [{ "type": "text", "text": text }] } }), replaced))
    }

    /// Does a test make this try to give a file its name fail?
    fn held_by_a_test(&self) -> bool {
        #[cfg(test)]
        {
            let mut t = lock(&self.trouble);
            let held = t.names_held > 0;
            t.names_held -= u32::from(held);
            return held;
        }
        #[cfg(not(test))]
        false
    }

    /// Checks whether the target's four metadata attributes match the initial lookup.
    fn same_stat(&self, target: &Target) -> Result<(), Stop> {
        let path = target.path.as_path();
        #[cfg(test)]
        {
            let mut t = lock(&self.trouble);
            if t.outside == Some(0) { tests::meddle(path, t.how) }
            t.outside = t.outside.and_then(|n| n.checked_sub(1));
        }
        let same = match (fs::symlink_metadata(path), &target.old) {
            (Ok(sym), Some(old)) if !sym.file_type().is_symlink() => {
                fs::metadata(path).ok().is_some_and(|now| stat(path, &now).is_ok_and(|now| now == *old))
            }
            (Err(e), None) => e.kind() == io::ErrorKind::NotFound,
            _ => false,
        };
        same.then_some(()).ok_or_else(|| changed("tệp vừa bị chương trình khác sửa hoặc tạo ra"))
    }

    /// Refuses when another program changed, made or removed the target since it was looked up.
    fn still_the_same(&self, target: &Target, want_sha: Option<&str>) -> Result<(), Stop> {
        self.same_stat(target)?;
        if let Some(want) = want_sha {
            match hash_file(&target.path) {
                Ok(now) if now == want => {}
                Ok(_) => return Err(changed("tệp vừa bị chương trình khác sửa")),
                Err(e) if e.kind() == io::ErrorKind::NotFound => return Err(changed("tệp vừa bị chương trình khác xoá")),
                Err(e) => return Err(Refused("BUSY", format!("không đọc được tệp để so băm: {}", e))),
            }
        }
        #[cfg(test)]
        {
            let ms = lock(&self.trouble).slow_check_ms;
            if ms > 0 { self.advance_or_sleep(Duration::from_millis(ms), false); }
        }
        Ok(())
    }

    /// An empty file for Desktop Commander to write to: next to the target, or in the folder of the
    /// copies when that folder takes no new file. `None`: neither, and there is nothing to replace.
    fn make_temp(&self, target: &Target) -> Result<Option<PathBuf>, Stop> {
        let path = target.path.as_path();
        let name = temp_name(path);
        let tmp = path.with_file_name(&name);
        // Created here so that on Unix it never has wider access rights than the file it replaces.
        // On Windows it has the rights of the folder until the swap; setting them would cost a process.
        let mut opts = OpenOptions::new();
        opts.write(true).create_new(true);
        #[cfg(unix)]
        if target.old.is_some() {
            std::os::unix::fs::OpenOptionsExt::mode(&mut opts, 0o600);
        }
        #[cfg(test)]
        let no_room = lock(&self.trouble).no_room_beside;
        #[cfg(not(test))]
        let no_room = false;
        let made = if no_room { Err(io::ErrorKind::PermissionDenied.into()) } else { opts.open(&tmp) };
        #[cfg(unix)]
        let made = made.and_then(|f| match fs::metadata(path) {
            Ok(old) => f.set_permissions(old.permissions()),
            Err(_) => Ok(()),
        });
        if made.is_ok() {
            if real_path(&tmp).ok().zip(real_path(&self.backup.root).ok()).is_some_and(|(p, r)| p.starts_with(r)) {
                let k = self.backup.rel_key(&tmp);
                if let Err(e) = self.backup.with_store(true, |local, _| { local.insert(k, 0); }) {
                    let _ = fs::remove_file(&tmp);
                    return Err(Refused("WRITE_FAILED", e));
                }
            }
            return Ok(Some(tmp));
        }
        let _ = fs::remove_file(&tmp);
        if target.old.is_none() {
            return Ok(None);
        }
        let dir = self.backup.root.join("secret");
        let tmp = dir.join(&name);
        // A cleaning would remove the empty folder again, or count this temp file against backup quota.
        self.backup.make_dir(&dir).map_err(|e| Refused("WRITE_FAILED", e))?;
        let mut created = false;
        let opened = match self.backup.with_store(true, |local, _| {
            let _ = fs::create_dir_all(&dir);
            opts.open(&tmp).map(|_| { created = true; local.insert(self.backup.rel_key(&tmp), 0); Some(tmp.clone()) })
        }) {
            Ok(v) => v,
            Err(e) => {
                if created { let _ = self.backup.unlink(&tmp); }
                return Err(Refused("WRITE_FAILED", e));
            }
        };
        opened.map_err(|e| Refused("WRITE_FAILED", format!("không tạo được tệp tạm: {}", e)))
    }

    /// Let Desktop Commander write a new file, then put it in the place of the target, or its content
    /// into the target when that file has other names or cannot be swapped. `None`: a new file that
    /// cannot be made this way; nothing has changed.
    #[allow(clippy::too_many_arguments)]
    fn write_beside(
        &self, tool: &str, slot: &str, args: &Map<String, Value>, target: &Target, before: &mut Before,
        held: &mut Held, meta: &mut Meta,
    ) -> Result<Option<Value>, Stop> {
        let path = target.path.as_path();
        let Some(tmp) = self.make_temp(target)? else { return Ok(None) };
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
        let explicit_err = !answer["error"].is_null() || answer.pointer("/result/isError") == Some(&Value::Bool(true));
        if explicit_err && tmp.parent() != path.parent() {
            let _ = self.backup.withdraw(&tmp);
            let said = self.bridge.sanitize(&dc_error_text(&answer));
            let why = format!("thư mục của tệp không nhận tệp mới, và Desktop Commander không ghi được tệp tạm ở {}: {}", tmp.display(), said);
            return Err(Refused("WRITE_FAILED", why));
        }
        if !explicit_err && (!proper_write_answer(&answer) || !fs::symlink_metadata(&tmp).is_ok_and(|m| m.is_file())) {
            let _ = self.backup.withdraw(&tmp);
            return Err(Refused("WRITE_FAILED", "Desktop Commander trả lời không rõ sau khi ghi tệp tạm; tệp gốc còn nguyên".to_string()));
        }
        let name = |p: &Path| p.file_name().unwrap_or_default().to_string_lossy().into_owned();
        rename_in(&mut answer, &tmp.to_string_lossy(), &path.to_string_lossy());
        rename_in(&mut answer, &name(&tmp), &name(path));
        let done = match explicit_err {
            true => Ok(true),
            false => self.put(&tmp, target, before, meta),
        };
        if matches!(&done, Err(Stop::Torn(_, true))) {
            self.backup.release_temp(&tmp);
        } else {
            let _ = self.backup.withdraw(&tmp);
        }
        Ok(done?.then_some(answer))
    }

    /// `false`: the new file could not get its name; nothing has changed.
    fn put(&self, tmp: &Path, target: &Target, before: &mut Before, meta: &mut Meta) -> Result<bool, Stop> {
        let path = target.path.as_path();
        let live_file = |p: &Path| fs::metadata(p).is_ok_and(|m| m.is_file());
        let untouched = |e: io::Error| Refused("WRITE_FAILED", format!("không ghi được tệp: {}; nội dung cũ còn nguyên", e));
        let beside = tmp.parent() == path.parent();
        let can_rename_existing = target.old.as_ref().is_some_and(|old| beside && old.links <= 1 && can_swap(path));
        let want_sha = can_rename_existing
            .then(|| before.expected.or_else(|| before.copy.as_ref().map(|c| c.1.as_str())))
            .flatten();
        self.still_the_same(target, want_sha)?;
        let Some(old) = &target.old else {
            return match place_new(tmp, path) {
                Err(e) if e.kind() == io::ErrorKind::AlreadyExists => Err(changed("tệp vừa được tạo ra")),
                placed => Ok(placed.is_ok()),
            };
        };
        if can_rename_existing {
            #[cfg(test)]
            let swapped = tests::swap(tmp, path, lock(&self.trouble).swap);
            #[cfg(not(test))]
            let swapped = swap_in(tmp, path);
            let mut lost = match swapped {
                Ok(()) => return Ok(true),
                Err((_, lost)) => lost || path_absent(path),
            };
            // Windows can take the old file away and then fail to rename the new one, now the only copy.
            // Once `lost` has been observed, never fall through to writing in place over a file that appeared later.
            if lost {
                let tries = self.timing.retry_attempts.max(1);
                let deadline = self.now() + self.timing.retry_limit;
                for left in (0..tries).rev() {
                    #[cfg(test)]
                    {
                        let ms = lock(&self.trouble).slow_check_ms;
                        if ms > 0 { self.advance_or_sleep(Duration::from_millis(ms), false); }
                    }
                    if !path_absent(path) || path_absent(tmp) || self.now() >= deadline {
                        break;
                    }
                    if !self.held_by_a_test() {
                        match place_new(tmp, path) {
                            Ok(()) => return Ok(true),
                            Err(e) if e.kind() == io::ErrorKind::AlreadyExists => break,
                            Err(_) => {}
                        }
                    }
                    lost = true;
                    if left == 0 || !self.pause_retry(deadline) {
                        break;
                    }
                }
                let _ = lost;
                #[cfg(test)]
                if lock(&self.trouble).drop_copy_before_put {
                    if let Some((p, _)) = &before.copy { let _ = fs::remove_file(p); }
                }
                let has_new = live_file(tmp);
                let new = has_new.then(|| format!("; nội dung mới ở {}", tmp.display()));
                let old_note = before.copy.as_ref().filter(|c| live_file(&c.0)).map(|c| format!("; bản cũ ở {} (sha256 {})", c.0.display(), c.1));
                let none = (!has_new && old_note.is_none())
                    .then_some("; không còn tệp tạm hay bản lưu nào, hãy dừng lại và khôi phục từ nguồn gốc hoặc bản sao độc lập");
                let why = format!(
                    "tệp cũ đã mất khỏi chỗ của nó và chưa đặt được tệp mới vào đó{}{}{}",
                    new.as_deref().unwrap_or(""),
                    old_note.as_deref().unwrap_or(""),
                    none.unwrap_or("")
                );
                return Err(torn(why, has_new));
            }
        }
        if before.copy.is_none() {
            before.copy = Some(self.save(target, &before.names, before.expected)?);
        }
        let copy = before.copy.as_ref().expect("just saved");
        if before.expected.is_some_and(|want| want != copy.1) {
            return Err(changed("tệp vừa bị chương trình khác sửa"));
        }
        let new = File::open(tmp).map_err(untouched)?;
        let old_file = File::open(&copy.0).map_err(untouched)?;
        #[cfg(test)]
        let (new, old_file, fail_at) = {
            let t = lock(&self.trouble);
            if t.drop_copy_before_put { let _ = fs::remove_file(&copy.0); }
            if t.drop_tmp_on_torn { let _ = fs::remove_file(tmp); }
            (tests::torn(new, t.torn), tests::torn(old_file, t.torn_back), t.write_fail_at)
        };
        #[cfg(not(test))]
        let fail_at = None;
        match write_in_place(new, old_file, path, old, &copy.1, fail_at) {
            Ok(()) => {
                warn(meta, format!(
                    "Tệp có nhiều tên, đang mở, hoặc nằm ở chỗ không thay được trong một bước, nên đã ghi thẳng vào nó; bản cũ lưu tại {} (sha256 {})",
                    copy.0.display(), copy.1
                ));
                Ok(true)
            }
            Err(NotReplaced::Changed) => Err(changed("tệp vừa bị chương trình khác sửa")),
            Err(NotReplaced::Untouched(e)) => Err(untouched(e)),
            Err(NotReplaced::Restored(e)) => Err(Stop::Restored(
                "WRITE_FAILED",
                format!("không ghi trọn được tệp ({}); đã khôi phục nội dung cũ, giờ sửa của tệp có thể đã đổi", e),
            )),
            Err(NotReplaced::Torn(e)) => {
                let has_old = live_file(&copy.0);
                let has_new = !has_old && live_file(tmp);
                let tail = if has_old {
                    format!("; bản cũ ở {} (sha256 {})", copy.0.display(), copy.1)
                } else if has_new {
                    format!("; nội dung mới ở {}", tmp.display())
                } else {
                    "; không còn tệp tạm hay bản lưu nào, hãy dừng lại và khôi phục từ nguồn gốc hoặc bản sao độc lập".to_string()
                };
                Err(torn(format!("ghi dở thì lỗi ({e}) và không trả lại được nội dung cũ{tail}"), has_new))
            }
        }
    }
}

/// Not a refusal, which says that nothing was written.
fn torn(why: String, keep_temp: bool) -> Stop {
    let text = format!("DKMT_TORN: {}", why);
    Stop::Torn(json!({ "result": { "content": [{ "type": "text", "text": text }], "isError": true } }), keep_temp)
}

/// The extension tells Desktop Commander what kind of file to write. A colon would name a stream.
fn temp_name(path: &Path) -> String {
    let ext = path.extension().map(|e| format!(".{}", e.to_string_lossy())).filter(|e| e.len() <= 32 && !e.contains(':'));
    format!(".dkmt-tmp-{}{}", &generate_random_secret_hex()[..16], ext.unwrap_or_default())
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

fn dc_error_text(answer: &Value) -> String {
    if let Some(items) = answer.pointer("/result/content").and_then(Value::as_array) {
        let parts: Vec<&str> = items.iter().filter_map(|p| p.get("text").and_then(Value::as_str)).filter(|s| !s.is_empty()).collect();
        if !parts.is_empty() { return parts.join("\n"); }
    }
    answer.pointer("/error/message").and_then(Value::as_str).filter(|s| !s.is_empty()).map_or_else(|| answer.to_string(), String::from)
}

fn proper_write_answer(answer: &Value) -> bool {
    let Some(res) = answer.get("result").and_then(Value::as_object).filter(|_| answer["error"].is_null()) else {
        return false;
    };
    if !matches!(res.get("isError"), None | Some(Value::Bool(false))) {
        return false;
    }
    res.get("content").and_then(Value::as_array).is_some_and(|items| {
        items.iter().any(|part| {
            part.get("type").is_none_or(|t| t == "text")
                && part.get("text").and_then(Value::as_str).is_some_and(|s| !s.trim().is_empty())
        })
    })
}

fn failed(answer: &Value) -> bool {
    !answer["error"].is_null()
        || !answer.get("result").is_some_and(Value::is_object)
        || !matches!(answer["result"].get("isError"), None | Some(Value::Bool(false)))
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
        /// The last answer in full.
        said: Mutex<String>,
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
                    trouble: Mutex::default(),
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
                retry_attempts: platform_retry_attempts(true),
                retry_sleep: Duration::from_millis(50),
                retry_limit: Duration::from_secs(15),
            };
            let guard = start(Arc::clone(&fake.bridge), backup, timing);
            Self { fake, guard, dir, said: Mutex::default() }
        }

        fn file(&self, name: &str, text: &str) -> PathBuf {
            let p = self.dir.join(name);
            fs::write(&p, text).unwrap();
            p
        }

        fn tr<R>(&self, f: impl FnOnce(&mut Trouble) -> R) -> R {
            f(&mut lock(&self.guard.trouble))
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
                    *lock(&self.said) = text.to_string();
                    let code = text.strip_prefix("DKMT_REFUSED ").and_then(|t| t.split(':').next());
                    let is_err = code.is_some() || text.starts_with("DKMT_TORN:");
                    assert!(!is_err || (v.pointer("/result/isError") == Some(&Value::Bool(true)) && v.get("error").is_none()), "{v}");
                    if let Some(c) = code {
                        assert_eq!(v["result"]["_dkmt"]["refused"], json!(c), "{v}");
                        let head = text.lines().next().unwrap_or("");
                        let want_restored = (head == format!("DKMT_REFUSED {c}: ghi lỗi, đã khôi phục nội dung cũ")).then_some(&Value::Bool(true));
                        assert!(want_restored.is_some() || head == format!("DKMT_REFUSED {c}: chưa ghi gì"), "{v}");
                        assert_eq!(v["result"]["_dkmt"].get("restored"), want_restored, "{v}");
                    }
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
            let clean = |d: &Path| fs::read_dir(d).into_iter().flatten().flatten().all(|e| !e.file_name().to_string_lossy().contains("dkmt-tmp"));
            clean(&self.dir) && clean(&self.guard.backup.root.join("secret"))
        }
    }

    fn read(p: &Path) -> String {
        fs::read_to_string(p).unwrap()
    }

    fn sha(text: &str) -> String {
        hex(&sha256(text.as_bytes()))
    }

    /// `src` as it is, or ending with an error after some bytes.
    pub(super) fn torn(src: File, tear: Option<u64>) -> Box<dyn Read> {
        struct Broken;
        impl Read for Broken { fn read(&mut self, _: &mut [u8]) -> io::Result<usize> { Err(io::Error::other("no more")) } }
        match tear { Some(n) => Box::new(src.take(n).chain(Broken)), None => Box::new(src) }
    }

    /// Another program at work on a file that holds "old".
    pub(super) fn meddle(path: &Path, how: &str) {
        let (was, other) = (fs::metadata(path).unwrap().modified().unwrap(), path.with_file_name("other"));
        let keep_time = |p: &Path, t: SystemTime| File::options().write(true).open(p).unwrap().set_modified(t).unwrap();
        match how {
            "only content" => { fs::write(path, "OLD").unwrap(); keep_time(path, was); }
            "only time" => keep_time(path, was + Duration::from_secs(1)),
            "another file" => { fs::write(&other, "old").unwrap(); keep_time(&other, was); fs::rename(&other, path).unwrap(); }
            "one more name" => { let _ = fs::remove_file(&other); fs::hard_link(path, &other).unwrap(); keep_time(path, was); }
            "only length" => { fs::write(path, "outside").unwrap(); keep_time(path, was); }
            _ => fs::write(path, "outside").unwrap(),
        }
    }

    pub(super) fn swap(tmp: &Path, path: &Path, how: &str) -> Result<(), (io::Error, bool)> {
        let lost = match how {
            "" => return swap_in(tmp, path),
            "fails" => false,
            "loses" => { fs::remove_file(path).unwrap(); true }
            "loses then outside" => { fs::remove_file(path).unwrap(); fs::write(path, "outside").unwrap(); true }
            "loses then same" => { fs::remove_file(path).unwrap(); fs::write(path, "old").unwrap(); true }
            _ => { [path, tmp].iter().for_each(|p| fs::remove_file(p).unwrap()); true }
        };
        Err((io::ErrorKind::PermissionDenied.into(), lost))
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
        assert_eq!(r.call("write_file", json!({ "path": gone, "content": "x", "mode": "overwrite" })).0, "BAD_PATH");
        assert_eq!(r.call("write_pdf", json!({ "path": gone, "content": "x", "outputPath": 7 })).0, "BAD_PATH");
        let same = r.file("same.txt", "s");
        assert!(r.call("move_file", json!({ "source": same, "destination": same })).0.contains("moved"));
        // `mode: "append"` only means appending for `write_file`; `write_pdf` and `move_file` still replace via the guard.
        for tool in ["write_pdf", "move_file"] {
            let [t, twin] = in_place(&r, "links");
            let before = r.copies().len();
            let args = if tool == "write_pdf" {
                json!({ "path": t, "content": "new", "mode": "append" })
            } else {
                json!({ "source": r.file("m_src.txt", "new"), "destination": t, "mode": "append" })
            };
            let n = r.fake.log().len();
            let (text, _) = r.call(tool, args);
            assert_eq!(r.copies().len(), before + 1, "{tool} with mode=append skipped backup: {text}");
            if tool == "move_file" {
                assert!(!r.fake.log()[n..].contains("\"move_file\""), "DC ran move_file directly");
                assert_eq!((read(&t).as_str(), read(&twin).as_str()), ("new", "old"));
            } else {
                assert_eq!((read(&t).as_str(), read(&twin).as_str()), ("new", "new"));
            }
        }
        assert!(!r.fake.log().contains("_sha256"), "the new arguments reached Desktop Commander");
        assert!(r.no_temp_left());
    }

    /// Every way a write can go: what Desktop Commander is told, in this order, and how many copies stay.
    /// `ask` is the question about the old file, `folder` the one about its folder, `beside` a write next to
    /// it, `target` one to the file itself. Without `ask` nothing is copied.
    #[test]
    fn asks_about_the_old_file_exactly_when_it_is_copied() {
        const PLAIN: &str = "t.txt";
        const TWIN: &str = "twin.txt";
        let long = format!("a.{}", "e".repeat(235));
        let ways: [(&str, &str, bool, bool, &[&str], usize); 23] = [
            // tool, file, with a hash, the swap fails, what is sent, copies
            ("write_file", PLAIN, false, false, &["ask", "beside"], 1),
            ("write_file", PLAIN, true, false, &["beside"], 0),
            ("write_pdf", PLAIN, false, false, &["ask", "beside"], 1),
            ("write_pdf", PLAIN, true, false, &["beside"], 0),
            ("write_pdf_out", PLAIN, false, false, &["ask", "beside"], 1),
            ("write_pdf_out", PLAIN, true, false, &["beside"], 0),
            ("write_file", TWIN, false, false, &["ask", "beside"], 1),
            ("write_file", TWIN, true, false, &["beside", "ask"], 1),
            ("write_pdf", TWIN, false, false, &["ask", "beside"], 1),
            ("write_pdf", TWIN, true, false, &["beside", "ask"], 1),
            ("write_pdf_out", TWIN, false, false, &["ask", "beside"], 1),
            ("write_pdf_out", TWIN, true, false, &["beside", "ask"], 1),
            ("write_file", &long, false, false, &["ask", "beside"], 1),
            ("write_file", &long, true, false, &["beside"], 0),
            ("write_file", PLAIN, false, true, &["ask", "beside"], 1),
            ("write_file", PLAIN, true, true, &["beside", "ask"], 1),
            ("move_file", PLAIN, false, false, &["folder", "ask"], 1),
            ("move_file", PLAIN, true, false, &["folder"], 0),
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
                let asked = sent.iter().position(|s| *s == "ask" || *s == "folder");
                if !reply.is_null() && asked.is_none() || then == Closed && asked != Some(0) {
                    continue;
                }
                let r = Rig::new(if reply == "" { 250 } else { SLOW_MS });
                let root = real_path(&r.dir).unwrap();
                fs::create_dir(root.join("up")).unwrap();
                let (t, raw) = (root.join(name), root.join("up").join("..").join(name)); // two names of one file
                let in_pdf = r.file("in.pdf", "input");
                if name != "fresh.txt" {
                    r.file(name, "old");
                }
                let twin2 = r.dir.join("twin2.txt");
                if name == TWIN {
                    fs::hard_link(&t, &twin2).unwrap();
                }
                if swap_fails {
                    lock(&r.guard.trouble).swap = "fails";
                }
                if then == Closed {
                    r.fake.bridge.close();
                } else if !reply.is_null() {
                    let text = if reply == "" { String::new() } else { reply.to_string() };
                    fs::write(r.dir.join("dc.js.info"), text).unwrap();
                }
                let mut args = obj(match tool {
                    "move_file" => json!({ "source": real_path(&r.file("src.txt", "new")).unwrap(), "destination": raw }),
                    "edit_block" => json!({ "file_path": raw, "old_string": "old", "new_string": "new" }),
                    "append" => json!({ "path": raw, "content": "new", "mode": "append" }),
                    "write_pdf_out" => json!({ "path": in_pdf, "outputPath": raw, "content": "new" }),
                    _ => json!({ "path": raw, "content": "new" }),
                });
                args.insert("timeout_ms".to_string(), json!(SLOW_MS));
                if with_hash {
                    args.insert("expected_sha256".to_string(), json!(sha("old")));
                }
                let real_tool = match tool {
                    "append" => "write_file",
                    "write_pdf_out" => "write_pdf",
                    other => other,
                };
                let answer = r.guard.call(real_tool, args);

                let log: Vec<Value> = r.fake.log().lines().map(|l| serde_json::from_str(l).unwrap()).collect();
                let told: Vec<&str> = log.iter().map(|m| {
                    let (what, a) = (m["params"]["name"].as_str().unwrap(), &m["params"]["arguments"]);
                    let to = ["outputPath", "destination", "file_path", "path"].iter().find_map(|k| a[k].as_str()).unwrap();
                    match (what, Path::new(to) == t) { // `..` counts here
                        ("get_file_info", true) => "ask",
                        ("get_file_info", false) if Path::new(to) == root => "folder",
                        ("get_file_info", false) => "ask about something else",
                        (_, true) => "target",
                        _ if to.contains("dkmt-tmp") => "beside",
                        _ => "something else",
                    }
                }).collect();
                let kept: Vec<String> = r.copies().iter().map(|c| read(c)).collect();
                assert!(r.no_temp_left() && read(&in_pdf) == "input", "{at}");
                let table = lock(&r.guard.table);
                assert!(table.held.is_empty() && table.calls.is_empty(), "{at}: still held");
                if then == Goes {
                    let (answer, meta) = answer.unwrap_or_else(|e| panic!("{at}: {}", e.message));
                    assert!(!failed(&answer) && told == sent, "{at}: {told:?} {answer}");
                    let want_text = if tool == "append" { "oldnew" } else { "new" };
                    assert_eq!((read(&t).as_str(), kept), (want_text, vec!["old".to_string(); copies]), "{at}");
                    assert!(name != TWIN || read(&twin2) == want_text, "{at}");
                    assert_eq!(meta.contains_key("warnings"), copies == 1, "{at}: {meta:?}");
                    continue;
                }
                // Not copied, not written, and the caller hears why, in full.
                let until = asked.unwrap() + usize::from(then != Closed);
                assert_eq!((told.as_slice(), read(&t).as_str(), kept.len()), (&sent[..until], "old", 0), "{at}");
                assert!(name != TWIN || read(&twin2) == "old", "{at}");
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
                let target = r.guard.locate(t.to_str().unwrap(), true, false).ok().unwrap();
                let got = r.guard.save(&target, &[&t], None);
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
                        r.guard.backup.keep(&copy, SystemTime::now());
                        copies += 1;
                    }
                    Err(Stop::Answered(answer)) => assert!(refuses && answer == sent, "{sent} became {answer}"),
                    Err(Refused(code, _)) => {
                        assert!(!refuses && parts.contains(&Bad) && code == "BACKUP_FAILED", "{code} after {sent}");
                    }
                    Err(Stop::Restored(code, why)) => panic!("{sent}: {code} {why}"),
                    Err(Stop::Torn(answer, _)) => panic!("{sent}: {answer}"),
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
        for (how, left) in [("only content", "OLD"), ("only time", "old"), ("another file", "old"), ("one more name", "old"), ("only length", "outside")] {
            let t = r.file("t.txt", "old");
            let located = r.guard.locate(t.to_str().unwrap(), true, false).ok().unwrap();
            let b = located.old.as_ref().unwrap();
            meddle(&t, how);
            let a = stat(&t, &fs::metadata(&t).unwrap()).unwrap();
            match how {
                "only content" => assert!(a == *b && r.guard.same_stat(&located).is_ok() && r.guard.still_the_same(&located, Some(&sha("old"))).is_err()),
                "only time" => assert!((a.id, a.links, a.len) == (b.id, b.links, b.len) && a.modified != b.modified && r.guard.same_stat(&located).is_err()),
                "another file" => assert!((a.links, a.len, a.modified) == (b.links, b.len, b.modified) && a.id != b.id && r.guard.same_stat(&located).is_err()),
                "one more name" => assert!((a.id, a.len, a.modified) == (b.id, b.len, b.modified) && a.links != b.links && r.guard.same_stat(&located).is_err()),
                "only length" => assert!((a.id, a.links, a.modified) == (b.id, b.links, b.modified) && a.len != b.len && r.guard.same_stat(&located).is_err()),
                _ => unreachable!(),
            }
            let _ = fs::remove_file(r.dir.join("other"));
            for hash in [Some(sha("old")), None] {
                let t = r.file("t.txt", "old");
                (lock(&r.guard.trouble).outside, lock(&r.guard.trouble).how) = (Some(0), how);
                let (code, _) = r.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": hash }));
                assert_eq!((code.as_str(), read(&t).as_str()), ("HASH_MISMATCH", left), "{how} {hash:?}");
                let _ = fs::remove_file(r.dir.join("other"));
            }
        }
        // End-to-end proof that `same_stat` rejects a length-only change before `save` runs on multi-link files.
        let [t_link, _] = in_place(&r, "links");
        let n_copies = r.copies().len();
        (lock(&r.guard.trouble).outside, lock(&r.guard.trouble).how) = (Some(0), "only length");
        let (code, _) = r.call("write_file", json!({ "path": t_link, "content": "new", "expected_sha256": sha("old") }));
        assert_eq!((code.as_str(), read(&t_link).as_str(), r.copies().len()), ("HASH_MISMATCH", "outside", n_copies));
        lock(&r.guard.trouble).how = "";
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

    /// The three ways a file is written over in place, each with both names it has then.
    fn in_place(r: &Rig, how: &str) -> [PathBuf; 2] {
        let t = r.file("open.txt", "old");
        let twin = r.dir.join("twin.txt");
        let _ = fs::remove_file(&twin);
        let mut trouble = lock(&r.guard.trouble);
        trouble.swap = if how == "swap fails" { "fails" } else { "" };
        trouble.no_room_beside = how == "no room";
        if how == "links" {
            fs::hard_link(&t, &twin).unwrap();
            return [t, twin];
        }
        [t.clone(), t]
    }

    /// B8b: always a copy, even when the hash matches; a new comparison; and never half a text.
    #[test]
    fn writes_in_place_when_the_file_cannot_be_swapped() {
        let r = Rig::new(SLOW_MS);
        for how in ["links", "swap fails", "no room"] {
            for hash in [Some(sha("old")), None] {
                let at = format!("{how} {hash:?}");
                let args = |t: &Path| json!({ "path": t, "content": "newer text", "expected_sha256": hash });
                let (names, before) = (in_place(&r, how), r.copies());
                let (text, meta) = r.call("write_file", args(&names[0]));
                assert!(names.iter().all(|t| read(t) == "newer text") && text.contains("open.txt") && !text.contains("dkmt-tmp") && !text.contains("secret"), "{at}: {text}");
                let added: Vec<_> = r.copies().into_iter().filter(|c| !before.contains(c)).collect();
                assert_eq!(added.len(), 1, "{at}");
                let in_place_warn = meta["warnings"].as_array().unwrap().iter().filter_map(|w| w.as_str()).find(|w| w.contains("ghi thẳng")).unwrap();
                assert!(in_place_warn.contains(added[0].to_str().unwrap()) && in_place_warn.contains(&sha("old")), "{at}: {in_place_warn}");
                assert!(r.call("write_file", json!({ "path": names[0], "content": "x", "expected_sha256": sha("newer text") })).0.contains("wrote") && names.iter().all(|t| read(t) == "x"), "{at}");
                for (tear_r, tear_w) in [(Some(0), None), (None, Some(0))] {
                    for back in [None, Some(0)] {
                        let (names, m0) = (in_place(&r, how), fs::metadata(&r.dir.join("open.txt")).unwrap().modified().unwrap());
                        r.tr(|t| (t.torn, t.write_fail_at, t.torn_back) = (tear_r, tear_w, back));
                        assert_eq!(r.call("write_file", args(&names[0])).0, "WRITE_FAILED", "{at}");
                        r.tr(|t| (t.torn, t.write_fail_at, t.torn_back) = (None, None, None));
                        let said = lock(&r.said).clone();
                        assert!(said.lines().next() == Some("DKMT_REFUSED WRITE_FAILED: chưa ghi gì") && !said.contains("đã khôi phục") && names.iter().all(|t| read(t) == "old") && fs::metadata(&names[0]).unwrap().modified().unwrap() == m0, "{at}: {said}");
                    }
                }
                for (tear_r, tear_w) in [(Some(5), None), (None, Some(1))] {
                    let names = in_place(&r, how);
                    r.tr(|t| (t.torn, t.write_fail_at) = (tear_r, tear_w));
                    assert_eq!(r.call("write_file", args(&names[0])).0, "WRITE_FAILED", "{at}");
                    r.tr(|t| (t.torn, t.write_fail_at) = (None, None));
                    assert!(lock(&r.said).lines().next() == Some("DKMT_REFUSED WRITE_FAILED: ghi lỗi, đã khôi phục nội dung cũ") && names.iter().all(|t| read(t) == "old"), "{at}");
                }
                let (names, n) = (in_place(&r, how), r.copies());
                r.tr(|t| (t.torn, t.torn_back) = (Some(5), Some(1)));
                let (text, _) = r.call("write_file", args(&names[0]));
                r.tr(|t| (t.torn, t.torn_back) = (None, None));
                let copy = r.copies().into_iter().find(|c| !n.contains(c)).unwrap();
                assert!(text.starts_with("DKMT_TORN:") && text.contains(copy.to_str().unwrap()) && text.contains(&sha("old")) && names.iter().all(|t| read(t) == "oewer") && read(&copy) == "old", "{at}: {text}");
                for drop_tmp in [false, true] {
                    let names = in_place(&r, how);
                    r.tr(|t| (t.torn, t.torn_back, t.drop_copy_before_put, t.drop_tmp_on_torn) = (Some(5), Some(1), true, drop_tmp));
                    let (text, _) = r.call("write_file", args(&names[0]));
                    r.tr(|t| (t.torn, t.torn_back, t.drop_copy_before_put, t.drop_tmp_on_torn) = (None, None, false, false));
                    assert!(text.starts_with("DKMT_TORN:") && !text.contains("bản cũ ở"), "{at} {drop_tmp}: {text}");
                    if drop_tmp { assert!(!text.contains("nội dung mới ở") && text.contains("nguồn gốc hoặc bản sao độc lập"), "{at}: {text}"); }
                    else { let tp = text.split("; nội dung mới ở ").nth(1).unwrap(); assert!(Path::new(tp).is_file() && read(Path::new(tp)) == "newer text", "{at}: {text}"); fs::remove_file(tp).unwrap(); }
                }
                for (stage, med) in [(0, ""), (0, "only content"), (1, ""), (1, "only content"), (1, "another file"), (1, "one more name"), (1, "only time"), (2, "only content")] {
                    let (names, before_c) = (in_place(&r, how), r.copies());
                    let st0 = stat(&names[0], &fs::metadata(&names[0]).unwrap()).unwrap();
                    r.tr(|t| (t.outside, t.outside_at_copy, t.outside_after_copy, t.how) = ((stage == 0).then_some(0), stage == 1, stage == 2, med));
                    let (out, _) = r.call("write_file", args(&names[0]));
                    r.tr(|t| (t.outside, t.outside_at_copy, t.outside_after_copy, t.how) = (None, false, false, ""));
                    let _ = fs::remove_file(r.dir.join("other"));
                    if stage == 1 && med == "only content" && hash.is_none() {
                        let saved = r.copies().into_iter().find(|c| !before_c.contains(c)).unwrap();
                        assert!(out.contains("wrote") && names.iter().all(|t| read(t) == "newer text") && read(&saved) == "OLD", "{at}: {out}");
                        continue;
                    }
                    assert_eq!(out, "HASH_MISMATCH", "{at} stage={stage} med={med}");
                    if med == "only content" {
                        assert_eq!(stat(&names[0], &fs::metadata(&names[0]).unwrap()).unwrap(), st0, "{at}");
                        assert_eq!(r.copies(), before_c, "{at} stage={stage}");
                    }
                    assert!(names.iter().all(|t| read(t) == match med { "" => "outside", "only content" => "OLD", _ => "old" }), "{at} stage={stage} med={med}");
                }
            }
            assert!(r.no_temp_left() && !r.copies().iter().any(|c| c.to_string_lossy().contains("dkmt-tmp")), "{how}");
        }
        let full = Rig::with(SLOW_MS, |b| b.max_file = 2);
        for hash in [Some(sha("old")), None] {
            let [t, twin] = in_place(&full, "links");
            assert_eq!((full.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": hash })).0.as_str(), read(&twin).as_str()), ("BACKUP_FAILED", "old"));
        }
    }

    #[test]
    fn writing_in_place_compares_the_content() {
        let r = Rig::new(SLOW_MS);
        let (t, copy, new, short, empty) = (r.file("t.txt", "old"), r.file("copy.txt", "old"), r.file("new.txt", "newer"), r.file("s.txt", "x"), r.file("e.txt", ""));
        let st = |p: &Path| stat(p, &fs::metadata(p).unwrap()).unwrap();
        let write = |t: &Path, old_st: &Stat, tear_new, tear_old| write_in_place(torn(File::open(&new).unwrap(), tear_new), torn(File::open(&copy).unwrap(), tear_old), t, old_st, &sha("old"), None);
        let (old_st, was) = (st(&t), fs::metadata(&t).unwrap().modified().unwrap());
        fs::write(&t, "OLD").unwrap();
        File::options().write(true).open(&t).unwrap().set_modified(was).unwrap();
        assert!(matches!(write(&t, &old_st, None, None), Err(NotReplaced::Changed)) && read(&t) == "OLD");
        fs::write(&t, "old").unwrap();
        let (old_st, m0) = (st(&t), fs::metadata(&t).unwrap().modified().unwrap());
        assert!(matches!(pour_new(File::open(&new).unwrap(), &File::open(&t).unwrap(), 3, None), Err((_, false))));
        assert!(matches!(write(&r.dir, &old_st, None, None), Err(NotReplaced::Untouched(_))) && matches!(write(&t, &old_st, Some(0), None), Err(NotReplaced::Untouched(_))));
        assert!(matches!(write(&t, &old_st, Some(0), Some(0)), Err(NotReplaced::Untouched(_))) && (read(&t).as_str(), fs::metadata(&t).unwrap().modified().unwrap()) == ("old", m0));
        assert!(matches!(write_in_place(File::open(&empty).unwrap(), File::open(&copy).unwrap(), &t, &old_st, &sha("old"), Some(u64::MAX)), Err(NotReplaced::Restored(_))) && read(&t) == "old");
        let z = r.file("z.txt", "");
        let (z_st, zm0) = (st(&z), fs::metadata(&z).unwrap().modified().unwrap());
        assert!(matches!(write_in_place(File::open(&empty).unwrap(), File::open(&empty).unwrap(), &z, &z_st, &sha(""), Some(u64::MAX)), Err(NotReplaced::Untouched(_))) && (read(&z).as_str(), fs::metadata(&z).unwrap().modified().unwrap()) == ("", zm0));
        for k in [1, 2] { assert!(matches!(write(&t, &st(&t), Some(k), None), Err(NotReplaced::Restored(_))) && read(&t) == "old"); }
        #[cfg(windows)]
        {
            use std::os::windows::fs::OpenOptionsExt;
            let open = |share| OpenOptions::new().read(true).write(true).share_mode(share).open(&t).unwrap();
            let alone = open(0);
            assert!(matches!(write(&t, &st(&t), None, None), Err(NotReplaced::Untouched(_))));
            drop(alone);
            assert_eq!(read(&t), "old");
            let shared = open(7);
            assert!(write(&t, &st(&t), None, None).is_ok());
            drop(shared);
            fs::write(&t, "old").unwrap();
            let ours = open_to_replace(&t).unwrap();
            assert!(fs::write(&t, "x").is_err(), "another program could write meanwhile");
            drop(ours);
        }
        assert!(write(&t, &st(&t), None, None).is_ok() && read(&t) == "newer");
        let newer_st = st(&t);
        assert!(write_in_place(File::open(&short).unwrap(), File::open(&new).unwrap(), &t, &newer_st, &sha("newer"), None).is_ok() && (read(&t).as_str(), fs::metadata(&t).unwrap().len()) == ("x", 1));
        fs::write(&t, "old").unwrap();
        assert!(matches!(write(&t, &st(&t), Some(4), Some(1)), Err(NotReplaced::Torn(_))) && read(&t) == "oewe");
    }

    #[test]
    fn a_change_while_desktop_commander_works_is_kept() {
        let r = Rig::new(SLOW_MS);
        for hash in [Some(sha("old")), None] {
            for tool in ["write_file", "move_file"] {
                let (at, [t, twin]) = (format!("{tool} {hash:?}"), in_place(&r, "links"));
                let (src, hold, n) = (r.file("src.txt", "new"), r.file("hold", ""), r.fake.log().len());
                let args = if tool == "write_file" { json!({ "path": t, "content": "new", "expected_sha256": hash, "until_gone": hold }) } else { json!({ "source": src, "destination": t, "expected_sha256": hash, "until_gone": hold }) };
                let code = thread::scope(|s| {
                    let call = s.spawn(|| r.call(tool, args).0);
                    if wait_for(|| call.is_finished() || r.fake.log()[n..].contains("until_gone")) && !call.is_finished() { fs::write(&t, "outside").unwrap(); }
                    fs::remove_file(&hold).unwrap();
                    call.join().unwrap()
                });
                if tool == "write_file" { assert_eq!((code.as_str(), read(&t), read(&twin)), ("HASH_MISMATCH", "outside".into(), "outside".into()), "{at}"); }
                else { assert!(!r.fake.log()[n..].contains("\"move_file\"") && (read(&t).as_str(), read(&twin).as_str(), src.exists()) == ("new", "old", false), "{at}: {code}"); }
            }
        }
    }

    #[test]
    fn half_a_text_never_reaches_the_file() {
        let r = Rig::new(SLOW_MS);
        let input = r.file("in.pdf", "input");
        let msgs = ["disk full".into(), "write \"out\" failed:\ndisk full".into(), format!("err-{}: disk full", "x".repeat(276)), format!("head-{}: disk full", "y".repeat(335))];
        assert_eq!((msgs[2].chars().count(), msgs[3].chars().count()), (291, 351));
        for (tool, is_pdf) in [("write_file", false), ("write_pdf", true)] {
            let mk = |target: &Path, extra: Value| { let mut m = obj(if is_pdf { json!({ "path": input, "outputPath": target }) } else { json!({ "path": target }) }); m.extend(obj(extra)); Value::Object(m) };
            for how in ["links", "plain", "swap fails", "no room"] {
                for hash in [Some(sha("old")), None] {
                    for is_rpc in [false, true] {
                        for msg in &msgs {
                            let names = in_place(&r, how);
                            let raw = if is_rpc { json!({ "error": { "code": -32000, "message": msg } }) } else { json!({ "result": { "isError": true, "content": [{ "type": "text", "text": msg }] } }) };
                            let (ans, _) = r.guard.call(tool, obj(mk(&names[0], json!({ "content": "new", "expected_sha256": hash, "tear": true, "raw_reply": raw, "timeout_ms": SLOW_MS })))).unwrap();
                            if how == "no room" {
                                let (text, want) = (ans["result"]["content"][0]["text"].as_str().unwrap_or(""), r.guard.bridge.sanitize(msg));
                                assert!(ans.get("error").is_none() && ans.pointer("/result/isError") == Some(&Value::Bool(true)) && ans["result"]["_dkmt"]["refused"] == "WRITE_FAILED", "{ans}");
                                assert!(text.contains("thư mục của tệp không nhận tệp mới") && text.ends_with(&want) && !text.contains("\\\"") && !text.contains("\\n") && text.ends_with("disk full"), "{text}");
                                if msg.len() > 300 { assert!(want.chars().count() == 300 && want.starts_with("head-yyy") && want.contains("..."), "{want}"); }
                            } else if is_rpc {
                                assert!(ans.get("result").is_none() && ans["error"]["code"] == -32000 && ans["error"]["message"].as_str() == Some(msg.as_str()), "{ans}");
                            } else {
                                assert!(ans.get("error").is_none() && ans.pointer("/result/isError") == Some(&Value::Bool(true)) && ans["result"].get("_dkmt").is_none() && ans["result"]["content"][0]["text"].as_str() == Some(msg.as_str()), "{ans}");
                            }
                            assert!(names.iter().all(|t| read(t) == "old") && read(&input) == "input" && r.no_temp_left(), "{tool} {how} {hash:?}");
                        }
                    }
                    for extra in [
                        json!({ "tear": false, "raw_reply": { "result": {} } }), json!({ "tear": true, "raw_reply": { "result": {} } }), json!({ "tear": true, "raw_reply": { "result": { "content": [] } } }),
                        json!({ "tear": false, "raw_reply": { "result": { "content": [{ "type": "text", "text": "" }] } } }), json!({ "tear": false, "raw_reply": { "result": { "content": [{ "type": "text", "text": " \t\r\n " }] } } }),
                        json!({ "tear": false, "raw_reply": { "result": { "content": [{ "type": "image", "text": "ok" }] } } }), json!({ "tear": false, "raw_reply": { "result": { "isError": "true", "content": [{ "type": "text", "text": "x" }] } } }),
                        json!({ "tear": true, "raw_reply": { "result": { "isError": "true", "content": [{ "type": "text", "text": "x" }] } } }), json!({ "drop_out": "gone" }), json!({ "drop_out": "dir" }),
                    ] {
                        let (names, mut a) = (in_place(&r, how), obj(extra.clone()));
                        a.extend([("content".into(), json!("new")), ("expected_sha256".into(), json!(hash.clone()))]);
                        let (code, _) = r.call(tool, mk(&names[0], Value::Object(a)));
                        assert!(code == "WRITE_FAILED" && lock(&r.said).contains("Desktop Commander trả lời không rõ sau khi ghi tệp tạm") && names.iter().all(|t| read(t) == "old") && read(&input) == "input" && r.no_temp_left(), "{tool} {how} {extra}");
                    }
                    let names = in_place(&r, how);
                    let (text, _) = r.call(tool, mk(&names[0], json!({ "content": "", "expected_sha256": hash })));
                    assert!(text.contains("wrote") && names.iter().all(|t| read(t).is_empty()) && read(&input) == "input" && r.no_temp_left(), "{tool} {how} {hash:?}: {text}");
                }
            }
            r.tr(|t| (t.swap, t.no_room_beside) = ("", false));
            for kind in ["gone", "dir"] {
                let fresh = r.dir.join("fresh_drop.txt");
                assert!((r.call(tool, mk(&fresh, json!({ "content": "new", "drop_out": kind }))).0.as_str(), fresh.exists()) == ("WRITE_FAILED", false) && lock(&r.said).contains("Desktop Commander trả lời không rõ sau khi ghi tệp tạm") && r.no_temp_left(), "{tool} {kind}");
            }
        }
        let sec_rig = Rig::build(SLOW_MS, NEVER, |_| {}, |_, bk, tm| FileGuard::new(DesktopCommanderBridge::new(bk.root.parent().unwrap().parent().unwrap().parent().unwrap().join("dc.js"), SLOW_MS, vec!["s3cr".into(), "s3cr3t-tok".into()], "devtunnel").unwrap(), bk, tm));
        for (leak, want) in [
            (format!("head-s3cr3t-tok-{}: disk full", "a".repeat(330)), format!("head-[REDACTED]-{}...{}: disk full", "a".repeat(132), "a".repeat(138))),
            (format!("head-{}-s3cr3t-tok-{}: disk full", "a".repeat(138), "b".repeat(190)), format!("head-{}-[RED...{}: disk full", "a".repeat(138), "b".repeat(138))),
            (format!("head-{}-s3cr3t-tok-{}: disk full", "a".repeat(190), "b".repeat(131)), format!("head-{}...ACTED]-{}: disk full", "a".repeat(143), "b".repeat(131))),
        ] {
            let (code, _) = sec_rig.call("write_file", json!({ "path": in_place(&sec_rig, "no room")[0], "content": "new", "tear": true, "raw_reply": { "error": { "code": -32000, "message": leak } } }));
            assert!(code == "WRITE_FAILED" && lock(&sec_rig.said).ends_with(&format!(": {want}")) && !lock(&sec_rig.said).contains("s3c") && !lock(&sec_rig.said).contains("tok") && sec_rig.no_temp_left());
        }
        assert!(r.no_temp_left());
    }

    #[test]
    fn a_swap_that_loses_the_file_keeps_the_new_text() {
        let (r, ms50, ms60) = (Rig::new(SLOW_MS), Duration::from_millis(50), Duration::from_millis(60));
        let all_50 = |v: &[(Duration, Duration)], n| v.len() == n && v.iter().all(|&(rem, nap)| nap == ms50 && nap == ms50.min(rem));
        let temps_in = |d: &Path| fs::read_dir(d).unwrap().flatten().map(|e| e.path()).filter(|p| p.to_string_lossy().contains("dkmt-tmp")).collect::<Vec<_>>();
        let temps = || temps_in(&r.dir);
        let check_copy = |rig: &Rig, before: &[PathBuf], text: &str, no_hash: bool| if no_hash {
            let copy = rig.copies().into_iter().find(|c| !before.contains(c)).unwrap();
            assert!(copy.is_file() && text.contains(copy.to_str().unwrap()) && text.contains(&sha("old")) && read(&copy) == "old", "{text}");
        } else { assert!(!text.contains("bản cũ ở"), "{text}"); };
        for hash in [Some(sha("old")), None] {
            let args = |t: &Path| json!({ "path": t, "content": "new", "expected_sha256": hash });
            r.tr(|tr| (tr.swap, tr.names_held, tr.sleeps, tr.sleep_reqs) = ("loses", 3, 0, Vec::new()));
            let (t, t0) = (r.file("t.txt", "old"), Instant::now());
            assert!(r.call("write_file", args(&t)).0.contains("wrote") && read(&t) == "new" && r.no_temp_left() && t0.elapsed() >= Duration::from_millis(120) && r.tr(|tr| tr.sleeps == 3 && all_50(&tr.sleep_reqs, 3)));
            r.tr(|tr| (tr.names_held, tr.sleeps, tr.sleep_reqs, tr.fake_now) = (1000, 0, Vec::new(), Some(Instant::now())));
            let (before, t) = (r.copies(), r.file("t.txt", "old"));
            let (text, _) = r.call("write_file", args(&t));
            r.tr(|tr| tr.fake_now = None);
            let [temp] = &temps()[..] else { panic!("{text}") };
            assert!(r.tr(|tr| !t.exists() && (tr.names_held, tr.sleeps) == (960, 39) && all_50(&tr.sleep_reqs, 39)) && text.starts_with("DKMT_TORN:") && text.contains(temp.to_str().unwrap()) && read(temp) == "new", "{text}");
            let _ = (check_copy(&r, &before, &text, hash.is_none()), fs::remove_file(temp).unwrap(), r.tr(|tr| tr.names_held = 0));
            for (early, want) in [("loses then outside", "outside"), ("loses then same", "old")] {
                let (_, before, t) = (r.tr(|tr| tr.swap = early), r.copies(), r.file("t.txt", "old"));
                let (text, _) = r.call("write_file", args(&t));
                let [temp] = &temps()[..] else { panic!("{early} {hash:?}: {text}") };
                assert!(text.starts_with("DKMT_TORN:") && text.contains(temp.to_str().unwrap()) && (read(&t).as_str(), read(temp).as_str()) == (want, "new"), "{early}: {text}");
                let _ = (check_copy(&r, &before, &text, hash.is_none()), fs::remove_file(temp).unwrap());
            }
            let (_, before, t) = (r.tr(|tr| (tr.swap, tr.names_held) = ("loses", 1000)), r.copies(), r.file("t.txt", "old"));
            let text = thread::scope(|s| { s.spawn(|| wait_for(|| !t.exists()).then(|| fs::write(&t, "outside").unwrap())); r.call("write_file", args(&t)).0 });
            r.tr(|tr| tr.names_held = 0);
            let [temp] = &temps()[..] else { panic!("{text}") };
            assert!(text.starts_with("DKMT_TORN:") && text.contains(temp.to_str().unwrap()) && read(&t) == "outside" && read(temp) == "new", "{text}");
            let _ = (check_copy(&r, &before, &text, hash.is_none()), fs::remove_file(temp).unwrap(), r.tr(|tr| tr.swap = "loses both"));
            let (before, t) = (r.copies(), r.file("t.txt", "old"));
            let (text, _) = r.call("write_file", args(&t));
            assert!(text.starts_with("DKMT_TORN:") && !text.contains("nội dung mới ở") && temps().is_empty() && (hash.is_none() || text.contains("nguồn gốc hoặc bản sao độc lập")), "{text}");
            check_copy(&r, &before, &text, hash.is_none());
        }
        for ahead in [false, true] {
            for mode in ["loses", "loses both"] {
                let (q, now) = (Rig::with(SLOW_MS, |b| { b.max_file = 6; b.max_total = 10; }), SystemTime::now());
                let mt = if ahead { now + Duration::from_secs(90) } else { now - Duration::from_secs(90) };
                for n in ["p1.txt", "p2.txt"] { let c = q.guard.backup.save(&q.file(n, "12345"), &[Path::new(n)], now).unwrap().0; q.guard.backup.keep(&c, now); File::options().write(true).open(&c).unwrap().set_modified(mt).unwrap(); }
                q.tr(|tr| (tr.swap, tr.names_held, tr.fake_now) = (mode, 1000, Some(Instant::now())));
                let (text, _) = q.call("write_file", json!({ "path": q.file("t.txt", "old"), "content": "new" }));
                let cp = text.split("; bản cũ ở ").nth(1).and_then(|s| s.split(" (sha256 ").next()).unwrap();
                assert!(Path::new(cp).is_file() && read(Path::new(cp)) == "old" && !text.contains("nguồn gốc hoặc bản sao độc lập"), "{ahead} {mode}: {text}");
                for tp in temps_in(&q.dir) { let _ = fs::remove_file(tp); }
            }
        }
        for mode in ["loses", "loses both"] {
            r.tr(|tr| (tr.swap, tr.names_held, tr.drop_copy_before_put, tr.fake_now) = (mode, 1000, true, Some(Instant::now())));
            let (text, _) = r.call("write_file", json!({ "path": r.file("tv.txt", "old"), "content": "new" }));
            r.tr(|tr| (tr.swap, tr.names_held, tr.drop_copy_before_put, tr.fake_now) = ("", 0, false, None));
            assert!(text.starts_with("DKMT_TORN:") && !text.contains("bản cũ ở"), "{mode}: {text}");
            if mode == "loses" { let [temp] = &temps()[..] else { panic!("{text}") }; assert!(text.contains(temp.to_str().unwrap()) && read(temp) == "new" && !text.contains("nguồn gốc hoặc bản sao độc lập"), "{text}"); fs::remove_file(temp).unwrap(); }
            else { assert!(!text.contains("nội dung mới ở") && temps().is_empty() && text.contains("nguồn gốc hoặc bản sao độc lập"), "{text}"); }
        }
        for (limit_ms, slow_ms, lag_ms, held_n, end_ms, want_reqs) in [(40, 80, 0, 0, 160, vec![]), (78, 0, 0, 100, 78, vec![(Duration::from_millis(78), ms60), (Duration::from_millis(18), Duration::from_millis(18))]), (250, 10, 220, 100, 300, vec![(Duration::from_millis(240), ms60)])] {
            let cap = Rig::build(SLOW_MS, NEVER, |_| {}, |b, bk, mut tm| { (tm.retry_attempts, tm.retry_sleep, tm.retry_limit) = (40, ms60, Duration::from_millis(limit_ms)); FileGuard::new(b, bk, tm) });
            for hash in [Some(sha("old")), None] {
                let (before, tc, t0) = (cap.copies(), cap.file("tc.txt", "old"), Instant::now());
                cap.tr(|t| (t.swap, t.names_held, t.slow_check_ms, t.wakeup_lag_ms, t.sleeps, t.sleep_reqs, t.fake_now) = ("loses", held_n, slow_ms, lag_ms, 0, Vec::new(), Some(t0)));
                let (text, _) = cap.call("write_file", json!({ "path": tc, "content": "new", "expected_sha256": hash }));
                let [temp] = &temps_in(&cap.dir)[..] else { panic!("{limit_ms} {hash:?}: {text}") };
                assert!(text.starts_with("DKMT_TORN:") && !tc.exists() && cap.tr(|t| t.sleep_reqs == want_reqs && t.fake_now == Some(t0 + Duration::from_millis(end_ms))) && text.contains(temp.to_str().unwrap()) && read(temp) == "new", "{limit_ms}: {text}");
                let _ = (check_copy(&cap, &before, &text, hash.is_none()), fs::remove_file(temp).unwrap());
            }
        }
    }

    #[cfg(unix)]
    #[test]
    fn a_folder_without_a_real_path_has_its_lock() {
        let mut r = Rig::build(SLOW_MS, NEVER, |_| {}, |b, bk, mut tm| { tm.lock_wait = Duration::from_millis(80); FileGuard::new(b, bk, tm) });
        let mut near = r.dir.clone();
        for n in 0..3 { let deep = (0..9).fold(near.clone(), |at, _| at.join(format!("{n}").repeat(200))); fs::create_dir_all(&deep).unwrap(); near = r.dir.join(format!("l{n}")); std::os::unix::fs::symlink(&deep, &near).unwrap(); }
        let (t, other) = (near.join("t.txt"), near.join("other.txt"));
        let _ = (fs::write(&t, "old").unwrap(), assert!(real_path(&t).is_err()));
        let located = r.guard.locate(t.to_str().unwrap(), true, false).ok().unwrap();
        let st = located.old.unwrap();
        assert_eq!(BTreeSet::from_iter(located.keys.clone()), BTreeSet::from([Key::Name(t.clone()), Key::Id(st.id.0, st.id.1)]));
        let (_, held) = r.guard.acquire(|| Ok(((), located.keys.clone()))).ok().unwrap();
        let _ = (fs::write(&other, "v2").unwrap(), fs::rename(&other, &t).unwrap());
        assert!(r.guard.locate(t.to_str().unwrap(), true, false).ok().unwrap().old.unwrap().id != st.id && r.call("write_file", json!({ "path": t, "content": "blocked" })).0 == "BUSY" && read(&t) == "v2");
        drop(held); let _ = &mut r; r.call("write_file", json!({ "path": t, "content": "new" }));
        assert_eq!((read(&t).as_str(), r.copies().len()), ("new", 1));
    }

    #[test]
    fn a_move_replaces_what_was_compared() {
        let (def, ms50, ms60) = (Timing::default(), Duration::from_millis(50), Duration::from_millis(60));
        let all_50 = |v: &[(Duration, Duration)], n| v.len() == n && v.iter().all(|&(rem, nap)| nap == ms50 && nap == ms50.min(rem));
        assert_eq!((platform_retry_attempts(true), platform_retry_attempts(false)), (40, 1));
        assert_eq!((def.retry_attempts, def.retry_sleep, def.retry_limit), (if cfg!(windows) { 40 } else { 1 }, ms50, Duration::from_secs(2)));
        assert!(is_cross_device(&io::Error::from_raw_os_error(17), true) && !is_cross_device(&io::Error::from_raw_os_error(18), true) && is_cross_device(&io::Error::from_raw_os_error(18), false) && !is_cross_device(&io::Error::from_raw_os_error(17), false));
        let one = Rig::build(SLOW_MS, NEVER, |_| {}, |b, bk, _| FileGuard::new(b, bk, Timing::default()));
        let two_s = Rig::build(SLOW_MS, NEVER, |_| {}, |b, bk, mut tm| { (tm.retry_attempts, tm.retry_sleep, tm.retry_limit) = (40, ms50, Duration::from_secs(2)); FileGuard::new(b, bk, tm) });
        for hash in [Some(sha("old")), None] {
            let (s1, t1, t0) = (one.file("s1.txt", "new"), one.file("t1.txt", "old"), Instant::now());
            one.tr(|t| (t.names_held, t.slow_check_ms, t.sleeps, t.sleep_reqs, t.fake_now) = (10, 0, 0, Vec::new(), Some(t0)));
            let ans1 = one.call("move_file", json!({ "source": s1, "destination": t1, "expected_sha256": hash })).0;
            if cfg!(windows) { assert!(ans1.contains("moved") && read(&t1) == "new" && !s1.exists() && one.tr(|t| (t.names_held, t.sleeps, t.fake_now) == (0, 10, Some(t0 + Duration::from_millis(500))) && all_50(&t.sleep_reqs, 10)), "{ans1}"); }
            else { assert_eq!((ans1.as_str(), read(&t1).as_str(), read(&s1).as_str(), one.tr(|t| (t.names_held, t.sleeps))), ("WRITE_FAILED", "old", "new", (9, 0))); }
            for rig in if cfg!(windows) { vec![&one, &two_s] } else { vec![&two_s] } {
                let (s2, t2, st2) = (rig.file("s2.txt", "new"), rig.file("t2.txt", "old"), Instant::now());
                rig.tr(|t| (t.names_held, t.slow_check_ms, t.sleeps, t.sleep_reqs, t.fake_now) = (10, 160, 0, Vec::new(), Some(st2)));
                assert!(rig.call("move_file", json!({ "source": s2, "destination": t2, "expected_sha256": hash })).0 == "WRITE_FAILED" && (read(&s2).as_str(), read(&t2).as_str()) == ("new", "old") && rig.tr(|t| (t.names_held, t.sleeps, t.fake_now) == (1, 9, Some(st2 + Duration::from_millis(2050))) && all_50(&t.sleep_reqs, 9)));
            }
        }
        let capped = Rig::build(SLOW_MS, NEVER, |_| {}, |b, bk, mut tm| { (tm.retry_attempts, tm.retry_sleep, tm.retry_limit) = (40, ms60, Duration::from_millis(138)); FileGuard::new(b, bk, tm) });
        for (rem_ms, lag_ms, want_cont, want_req) in [(0, 0, false, vec![]), (18, 0, false, vec![(Duration::from_millis(18), Duration::from_millis(18))]), (60, 0, false, vec![(ms60, ms60)]), (250, 0, true, vec![(Duration::from_millis(250), ms60)]), (250, 220, false, vec![(Duration::from_millis(250), ms60)])] {
            let t0 = Instant::now();
            capped.tr(|t| (t.fake_now, t.wakeup_lag_ms, t.sleep_reqs) = (Some(t0), lag_ms, Vec::new()));
            assert_eq!((capped.guard.pause_retry(t0 + Duration::from_millis(rem_ms)), capped.tr(|t| t.sleep_reqs.clone())), (want_cont, want_req), "{rem_ms} {lag_ms}");
        }
        for hash in [Some(sha("old")), None] {
            let (sc, tc) = (capped.file("sc.txt", "new"), capped.file("tc.txt", "old"));
            capped.tr(|t| (t.names_held, t.slow_check_ms, t.wakeup_lag_ms, t.sleeps, t.sleep_reqs, t.fake_now) = (1000, 0, 0, 0, Vec::new(), Some(Instant::now())));
            assert!(capped.call("move_file", json!({ "source": sc, "destination": tc, "expected_sha256": hash })).0 == "WRITE_FAILED" && capped.tr(|t| t.sleep_reqs == vec![(Duration::from_millis(138), ms60), (Duration::from_millis(78), ms60), (Duration::from_millis(18), Duration::from_millis(18))]));
            capped.tr(|t| (t.names_held, t.slow_check_ms, t.wakeup_lag_ms, t.sleeps, t.sleep_reqs, t.fake_now) = (1000, 0, 100, 0, Vec::new(), Some(Instant::now())));
            assert!(capped.call("move_file", json!({ "source": sc, "destination": tc, "expected_sha256": hash })).0 == "WRITE_FAILED" && capped.tr(|t| t.sleep_reqs == vec![(Duration::from_millis(138), ms60)]));
            capped.tr(|t| (t.names_held, t.slow_check_ms, t.wakeup_lag_ms, t.sleeps, t.fake_now) = (0, 160, 0, 0, Some(Instant::now())));
            assert!(capped.call("move_file", json!({ "source": sc, "destination": tc, "expected_sha256": hash })).0 == "WRITE_FAILED" && (read(&sc).as_str(), read(&tc).as_str(), capped.tr(|t| t.sleeps)) == ("new", "old", 0));
        }
        let r = Rig::new(SLOW_MS);
        let from = r.dir.join("from");
        fs::create_dir(&from).unwrap();
        let (src, t) = (from.join("src.txt"), r.file("t.txt", "old"));
        fs::write(&src, "new").unwrap();
        let refused = |args: &Value, code: &str| { let n = r.copies().len(); assert_eq!(r.call("move_file", args.clone()).0, code, "{args}"); assert_eq!(r.copies().len(), n, "{args}"); };
        for hash in [Some(sha("old")), None] {
            let args = |src: &Path| json!({ "source": src, "destination": t, "expected_sha256": hash });
            for n in [0, 1, 2, 3, 39] {
                for (how, want) in [("", "outside"), ("only content", "OLD")] {
                    r.tr(|tr| (tr.outside, tr.names_held, tr.how, tr.fake_now) = (Some(n), n, how, Some(Instant::now())));
                    refused(&args(&src), "HASH_MISMATCH");
                    r.tr(|tr| (tr.outside, tr.names_held, tr.how, tr.fake_now) = (None, 0, "", None));
                    assert_eq!((read(&t).as_str(), read(&src).as_str()), (want, "new"), "{n} {how}");
                    fs::write(&t, "old").unwrap();
                }
            }
            r.tr(|tr| (tr.names_held, tr.sleeps, tr.sleep_reqs, tr.fake_now) = (1000, 0, Vec::new(), Some(Instant::now())));
            refused(&args(&src), "WRITE_FAILED");
            r.tr(|tr| tr.fake_now = None);
            assert!(r.tr(|tr| (tr.names_held, tr.sleeps) == (960, 39) && all_50(&tr.sleep_reqs, 39)));
            r.tr(|tr| (tr.names_held, tr.sleeps, tr.sleep_reqs) = (10, 0, Vec::new()));
            let (t0, (text, meta)) = (Instant::now(), r.call("move_file", args(&src)));
            assert!(t0.elapsed() >= Duration::from_millis(400) && r.tr(|tr| tr.sleeps == 10 && all_50(&tr.sleep_reqs, 10)) && (read(&t).as_str(), src.exists(), &meta["sha256"]) == ("new", false, &json!(sha("new"))) && text == format!("Successfully moved {} to {}", src.display(), t.display()), "{text}");
            fs::write(&t, "old").unwrap();
            for bad in [&src, &from] { refused(&args(bad), "BAD_PATH"); }
            #[cfg(unix)]
            { let link = r.dir.join("link"); std::os::unix::fs::symlink(&t, &link).unwrap(); refused(&args(&link), "BAD_PATH"); fs::remove_file(link).unwrap(); }
            let shm = Path::new("/dev/shm");
            if cfg!(target_os = "linux") && shm.is_dir() {
                let far = shm.join(r.dir.file_name().unwrap());
                let _ = (fs::write(&far, "new").unwrap(), r.tr(|tr| tr.sleeps = 0), refused(&args(&far), "WRITE_FAILED"));
                assert!(r.tr(|tr| tr.sleeps == 0) && lock(&r.said).contains("chuyển tới một tên mới cạnh tệp đích") && fs::read_to_string(&far).and_then(|tx| fs::remove_file(&far).map(|_| tx)).unwrap() == "new");
            }
            assert_eq!((read(&t).as_str(), from.is_dir()), ("old", true));
            fs::write(&src, "new").unwrap();
            for dir in [&r.dir, &from] { fs::write(r.dir.join("dc.js.deny"), dir.to_str().unwrap()).unwrap(); let n = r.copies().len(); assert_eq!((r.call("move_file", args(&src)).0.as_str(), read(&t).as_str(), r.copies().len()), ("Path not allowed", "old", n)); }
            fs::remove_file(r.dir.join("dc.js.deny")).unwrap();
        }
        assert!(!r.fake.log().contains("\"move_file\"") && r.no_temp_left() && r.call("move_file", json!({ "source": from, "destination": r.dir.join("other") })).0.contains("moved"));
    }

    #[test]
    fn a_locked_folder_and_no_way_around() {
        let r = Rig::new(SLOW_MS);
        let [t, _] = in_place(&r, "no room");
        assert_eq!((r.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": sha("old"), "refuse": "secret" })).0.as_str(), read(&t).as_str(), r.copies().len()), ("WRITE_FAILED", "old", 0));
        assert!(lock(&r.said).contains("Path not allowed") && lock(&r.said).contains("thư mục của tệp không nhận tệp mới"));
    }

    #[test]
    fn temporary_names_stay_short_and_name_no_stream() {
        let name = |p: &str| temp_name(Path::new(p));
        assert!(name("a/b.pdf").ends_with(".pdf") && name("a/b.pdf").len() == 30);
        let (ext31, ext32, ext33) = (format!(".{}", "e".repeat(30)), format!(".{}", "e".repeat(31)), format!(".{}", "e".repeat(32)));
        assert!(name(&format!("a/b{ext31}")).ends_with(&ext31) && name(&format!("a/b{ext32}")).ends_with(&ext32) && name(&format!("a/b{ext33}")).len() == 26);
        let (utf31, utf32, utf33) = (format!(".{}", "đ".repeat(15)), format!(".{}a", "đ".repeat(15)), format!(".{}", "đ".repeat(16)));
        assert!((utf31.len(), utf32.len(), utf33.len()) == (31, 32, 33) && name(&format!("a/b{utf31}")).ends_with(&utf31) && name(&format!("a/b{utf32}")).ends_with(&utf32) && name(&format!("a/b{utf33}")).len() == 26);
        for odd in ["a/b", "a/b.txt:stream", &format!("a/b.{}", "e".repeat(40))] { assert_eq!(name(odd).len(), 26, "{odd}"); }
    }

    #[test]
    fn two_sessions_never_lose_a_version() {
        let r = Rig::new(SLOW_MS);
        for round in 0..20 {
            for twin in [false, true] {
                let a = r.file(&format!("s{round}{twin}.txt"), "old");
                let b = if twin { let l = a.with_extension("lnk"); fs::hard_link(&a, &l).unwrap(); l } else { a.clone() };
                let won = AtomicU32::new(0);
                thread::scope(|s| {
                    for (p, text) in [(&a, "one"), (&b, "two")] {
                        let (r, won) = (&r, &won);
                        s.spawn(move || won.fetch_add(u32::from(r.call("write_file", json!({ "path": p, "content": text, "expected_sha256": sha("old"), "late_ms": 10 })).0 != "HASH_MISMATCH"), Ordering::SeqCst));
                    }
                });
                assert_eq!(won.into_inner(), 1, "round {round}, twin {twin}");
            }
            let (fresh, before) = (r.dir.join(format!("n{round}.txt")), r.copies());
            thread::scope(|s| { for text in ["one", "two"] { let (r, fresh) = (&r, &fresh); s.spawn(move || r.call("write_file", json!({ "path": fresh, "content": text, "late_ms": 10 }))); } });
            let copy: Vec<_> = r.copies().into_iter().filter(|c| !before.contains(c)).map(|c| read(&c)).collect();
            assert!(copy.len() == 1 && copy[0] != read(&fresh), "round {round}");
        }
    }

    /// A file holding a tool secret or coming from a secret/config location lives one day, even on second backup.
    #[test]
    fn a_copy_that_holds_a_secret_is_secret() {
        let r = Rig::new(SLOW_MS);
        let now = SystemTime::now();
        let b = &r.guard.backup;
        let folder = |name: &str, text: &str| {
            let f = r.file(name, text);
            let (copy, sha256) = b.save(&f, &[&f], now).unwrap();
            b.keep(&copy, now);
            assert_eq!((read(&copy).as_str(), sha256), (text, sha(text)));
            copy.parent().unwrap().file_name().unwrap().to_string_lossy().into_owned()
        };
        let (day, key) = (utc(now).0, "k".repeat(32));
        let state = serde_json::to_string_pretty(&json!({ "port": 1, "localSecret": key })).unwrap();
        let tunnels = json!({ "devices": { "ME": { "url": "", "token": key } } }).to_string();
        let padded = |n: usize| format!("{state}{}", " ".repeat(n - state.len()));
        for (text, secret) in [
            (state.clone(), true), (format!("\u{feff}{state}"), true), (tunnels, true),
            (json!({ "connectToken": key }).to_string(), true), (format!("\"token\" :\r\n \"{key}\""), true),
            (json!({ "token": "", "x": { "token": key } }).to_string(), true), (padded(MB as usize), true),
            (padded(MB as usize + 1), false), (json!({ "localSecret": &key[1..] }).to_string(), false),
            (json!({ "token": format!("{key} k") }).to_string(), false), (json!({ "other": key }).to_string(), false),
            (json!({ "token": 7, "a": key }).to_string(), false), (format!("\"token\": \"{key}"), false),
        ] {
            assert_eq!(folder("notes.txt", &text), if secret { "secret" } else { &day }, "{}", &text[..text.len().min(90)]);
        }
        let sub = r.dir.join("prov");
        let vars = json!({ "HOME": sub, "USERPROFILE": sub, "XDG_CONFIG_HOME": sub.join("xdg_cfg"), "XDG_STATE_HOME": sub.join("xdg_st"), "APPDATA": sub.join("app"), "LOCALAPPDATA": sub.join("lapp") });
        let mut bp = Backup::new(&serde_json::from_value(json!({ "vars": vars })).unwrap());
        bp.root = sub.join("ext_backup");
        for d in [".dkmt", ".gemini/config", "references", "work"] {
            fs::create_dir_all(sub.join(d)).unwrap();
        }
        let save_keep = |p: &Path| {
            let (c, _) = bp.save(p, &[p], now).unwrap();
            bp.keep(&c, now);
            c
        };
        let mut first_secret = Vec::new();
        for rel in [
            ".dkmt/config.json", ".dkmt/devices.json", ".gemini/config/any.json",
            "references/devices.json", "references/cloud-bundle.json",
            "work/Copy of dkmt-devtunnels.json", "work/dkmt-host-state.json.bak",
            "work/120000000-abcd-12345678-config.json",
        ] {
            let p = sub.join(rel);
            fs::write(&p, "{}").unwrap();
            let c1 = save_keep(&p);
            assert!(c1.parent().unwrap().ends_with("secret"), "1st {rel} -> {c1:?}");
            first_secret.push(c1);
        }
        // Directly inside backup/secret (`in_secret_dir`) with an ordinary name.
        let in_s = bp.root.join("secret").join("plain_inside.json");
        fs::write(&in_s, "{}").unwrap();
        let c_ins = save_keep(&in_s);
        fs::remove_file(&in_s).unwrap();
        assert!(c_ins.parent().unwrap().ends_with("secret"), "{c_ins:?}");
        // Second backup: copy each 1st backup out to `work/` and back it up again -> still `secret/`!
        for c1 in &first_secret {
            let moved_out = sub.join("work").join(c1.file_name().unwrap());
            fs::copy(c1, &moved_out).unwrap();
            let c2 = save_keep(&moved_out);
            assert!(c2.parent().unwrap().ends_with("secret"), "2nd {moved_out:?} -> {c2:?}");
        }
        // Contrasts in `work/`: ordinary files (and a re-saved regular backup copy) live 7 days.
        let mut regular = Vec::new();
        for rel in ["work/notes.txt", "work/plain.json", "work/config.json"] {
            let p = sub.join(rel);
            fs::write(&p, "{}").unwrap();
            let c = save_keep(&p);
            assert_eq!(c.parent().unwrap().file_name().unwrap().to_string_lossy(), day, "regular {rel} -> {c:?}");
            regular.push(c);
        }
        let reg_moved = sub.join("work").join(regular[0].file_name().unwrap());
        fs::copy(&regular[0], &reg_moved).unwrap();
        let reg_c2 = save_keep(&reg_moved);
        assert_eq!(reg_c2.parent().unwrap().file_name().unwrap().to_string_lossy(), day);
        regular.push(reg_c2);
        let all_copies = || -> Vec<PathBuf> {
            fs::read_dir(&bp.root).into_iter().flatten().flatten()
                .filter(|e| !e.file_name().to_string_lossy().starts_with('.'))
                .flat_map(|e| fs::read_dir(e.path()).into_iter().flatten().flatten().map(|f| f.path()))
                .collect()
        };
        bp.prune(now + Duration::from_secs(25 * 3600));
        let mut left = all_copies();
        left.sort();
        regular.sort();
        assert_eq!(left, regular, "all 1-day secret backups and 2nd backups must expire at +25h while 7-day files remain");
        bp.prune(now + Duration::from_secs(8 * 24 * 3600));
        assert!(all_copies().is_empty(), "7-day files expire at +8d");
    }

    /// N6: limits, secret files, names, rights.
    #[test]
    fn copies_expire_and_stay_private() {
        let r = Rig::with(SLOW_MS, |b| { b.max_total = 10; b.max_file = 6; });
        let (b, day, now) = (&r.guard.backup, Duration::from_secs(24 * 3600), SystemTime::now());
        let save = |name: &str, text: &str| { let f = r.file(name, text); b.save(&f, &[f.as_path()], now).map(|x| x.0).inspect(|copy| { b.keep(copy, now); }) };
        let long = format!("{}.pem", "x".repeat(60));
        fs::create_dir_all(r.dir.join("home/.dkmt")).unwrap();
        for name in [".env.local", "Id_rsa", "My-Token.txt", "home/.dkmt/dkmt-devtunnels.json", long.as_str()] { assert!(save(name, "s").unwrap().to_string_lossy().contains("secret"), "{name}"); }
        let (a, c) = (save("plain.txt", "p").unwrap(), save("plain.txt", "p").unwrap());
        assert!(a != c && !a.to_string_lossy().contains("secret"));
        b.prune(now + day + day / 24);
        assert_eq!(r.copies().len(), 2);
        b.prune(now + day * 8);
        assert_eq!(r.copies().len(), 0);
        for i in 0..4 { let kept = save(&format!("{i}.txt"), "1234").unwrap(); File::options().write(true).open(&kept).unwrap().set_modified(now - Duration::from_secs(60 - i)).unwrap(); }
        b.prune(now);
        let names: Vec<_> = r.copies().iter().map(|c| c.to_string_lossy().into_owned()).collect();
        assert!(names.len() == 2 && names.iter().all(|n| n.ends_with("2.txt") || n.ends_with("3.txt")) && save("big.txt", "1234567").is_err(), "{names:?}");
        let full = Rig::with(SLOW_MS, |b| b.free_bytes = |_| Some(100 * MB));
        let tf = full.file("t.txt", "old");
        assert_eq!((full.call("write_file", json!({ "path": tf, "content": "new" })).0.as_str(), read(&tf).as_str()), ("BACKUP_FAILED", "old"));
        for (no_room, with_hash) in [(true, true), (true, false), (false, true)] {
            let q = Rig::with(SLOW_MS, |b| { b.max_file = 200; b.max_total = 500; });
            for (nm, ch, ln, age) in [("old1.txt", "a", 145, 20), ("old2.txt", "b", 150, 10)] {
                let c = q.guard.backup.save(&q.file(nm, &ch.repeat(ln)), &[Path::new(nm)], now - Duration::from_secs(age)).unwrap().0;
                q.guard.backup.keep(&c, now - Duration::from_secs(age));
                File::options().write(true).open(&c).unwrap().set_modified(now - Duration::from_secs(age)).unwrap();
            }
            q.tr(|t| (t.no_room_beside, t.swap) = (no_room, if no_room { "" } else { "fails" }));
            let (target_text, t) = ("c".repeat(200), q.file("target.txt", &"c".repeat(200)));
            assert!(q.call("write_file", json!({ "path": t, "content": "d".repeat(16), "expected_sha256": with_hash.then(|| sha(&target_text)) })).0.contains("wrote"));
            let mut sizes: Vec<u64> = q.copies().iter().map(|p| fs::metadata(p).unwrap().len()).collect();
            sizes.sort();
            assert_eq!(sizes, vec![145, 150, 200]);
        }
        let (sdir, alias_s) = (b.root.join("secret"), r.dir.join("alias_s"));
        b.make_dir(&sdir).unwrap();
        #[cfg(unix)] std::os::unix::fs::symlink(&sdir, &alias_s).unwrap();
        #[cfg(windows)] assert!(std::process::Command::new("cmd").args(["/c", "mklink", "/J"]).arg(&alias_s).arg(&sdir).output().unwrap().status.success());
        let mk_live = |p: &Path| r.guard.make_temp(&r.guard.locate(p.to_str().unwrap(), true, false).ok().unwrap()).ok().unwrap().unwrap();
        r.tr(|t| t.no_room_beside = true);
        let live_fb = mk_live(&r.file("live_out.txt", "old"));
        r.tr(|t| t.no_room_beside = false);
        let (in_t, al_t, stale_tmp) = (sdir.join("inside.txt"), alias_s.join("via_s.txt"), sdir.join(".dkmt-tmp-stale"));
        let _ = (fs::write(&in_t, "old").unwrap(), fs::write(&al_t, "old").unwrap());
        let (live_adj, live_alias) = (mk_live(&in_t), mk_live(&al_t));
        assert_ne!(live_alias.parent(), Some(sdir.as_path()));
        let _ = (fs::remove_file(&in_t), fs::remove_file(&al_t));
        for p in [&live_fb, &live_adj, &live_alias, &stale_tmp] { fs::write(p, "1234567890").unwrap(); }
        b.prune(now);
        assert!(live_fb.exists() && live_adj.exists() && live_alias.exists() && stale_tmp.exists() && r.copies().len() == 6);
        let expired = now + day + Duration::from_secs(60);
        b.prune(expired);
        assert!(live_fb.exists() && live_adj.exists() && live_alias.exists() && !stale_tmp.exists() && r.copies().len() == 5);
        let _ = (b.release_temp(&live_adj), b.prune(expired));
        assert!(!live_adj.exists() && live_fb.exists() && live_alias.exists() && r.copies().len() == 4);
        let _ = (b.withdraw(&live_alias).unwrap(), b.withdraw(&live_fb).unwrap());
        assert!(!live_alias.exists() && !live_fb.exists() && r.copies().len() == 2 && b.pending_stats() == (0, 0));
        for (real_d, alias_d) in [(r.dir.join("real_d"), r.dir.join("alias_d")), (b.root.join("secret"), r.dir.join("alias_s2"))] {
            let _ = fs::create_dir_all(&real_d);
            #[cfg(unix)] std::os::unix::fs::symlink(&real_d, &alias_d).unwrap();
            #[cfg(windows)] assert!(std::process::Command::new("cmd").args(["/c", "mklink", "/J"]).arg(&alias_d).arg(&real_d).output().unwrap().status.success());
            let via = alias_d.join("via.txt");
            if real_d.starts_with(&b.root) { assert_eq!(b.rel_key(&alias_d.join(".dkmt-tmp-x")), b.rel_key(&real_d.join(".dkmt-tmp-x"))); }
            fs::write(&via, "v0").unwrap();
            for v in ["v1", "v2"] { assert!(r.call("write_file", json!({ "path": via, "content": v })).0.contains("wrote") && read(&via) == v && b.pending_stats() == (0, 0), "{v}"); }
            let _ = fs::remove_file(&via);
        }
        assert_eq!(utc(UNIX_EPOCH + Duration::from_millis(1_709_164_801_005)), ("2024-02-29".into(), "000001005".into()));
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mode = |p: &Path| fs::metadata(p).unwrap().permissions().mode() & 0o777;
            assert_eq!((mode(&r.copies()[0]), mode(&b.root)), (0o600, 0o700));
            let link = r.dir.join("harmless.txt");
            std::os::unix::fs::symlink(r.file("k.pem", "s"), &link).unwrap();
            let secret_copy = b.save(&link, &[link.as_path()], now).unwrap().0;
            b.keep(&secret_copy, now);
            assert!(secret_copy.to_string_lossy().contains("secret"));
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

    #[test]
    fn only_a_write_that_happened_makes_room() {
        let r = Rig::with(SLOW_MS, |b| b.max_total = 8);
        let texts = || { let mut v: Vec<String> = r.copies().iter().map(|c| read(c)).collect(); v.sort(); v };
        let (prior, folder, far) = (r.file("prior.txt", "keep"), r.dir.join("folder"), r.file("far.txt", "new"));
        r.call("write_file", json!({ "path": prior, "content": "x" }));
        fs::create_dir(&folder).unwrap();
        let bad = [("write_file", json!({ "content": "new", "tear": true }), "disk full"), ("write_file", json!({ "content": "new", "meddle": r.dir.join("open.txt") }), "HASH_MISMATCH"), ("move_file", json!({ "source": folder }), "BAD_PATH"), ("move_file", json!({ "source": far }), "WRITE_FAILED"), ("move_file", json!({ "source": r.dir.join("gone") }), "BAD_PATH")];
        for how in ["plain", "links", "swap fails", "no room"] {
            for (tool, args, says) in &bad {
                let [t, _] = in_place(&r, how); fs::write(&t, "bbbb").unwrap();
                let mut args = obj(args.clone()); args.insert(if *tool == "move_file" { "destination" } else { "path" }.into(), json!(t));
                lock(&r.guard.trouble).names_held = 1000; let (text, meta) = r.call(tool, Value::Object(args)); lock(&r.guard.trouble).names_held = 0;
                assert!((text.contains(says) || how == "no room" && *says == "disk full" && text == "WRITE_FAILED") && !meta.contains_key("warnings") && texts() == ["keep"] && r.guard.backup.pending_stats() == (0, 0));
            }
        }
        let [t, _] = in_place(&r, "links"); lock(&r.guard.trouble).torn = Some(2);
        let (code, meta) = r.call("write_file", json!({ "path": t, "content": "newer", "expected_sha256": sha("old") })); lock(&r.guard.trouble).torn = None;
        assert_eq!((code.as_str(), read(&t).as_str(), meta.is_empty(), texts(), r.guard.backup.pending_stats()), ("WRITE_FAILED", "old", true, vec!["keep".into()], (0, 0)));
        for med in ["", "only content"] {
            let [t, _] = in_place(&r, "links");
            { let mut tr = lock(&r.guard.trouble); tr.outside_at_copy = true; tr.how = med; }
            let (code, meta) = r.call("write_file", json!({ "path": t, "content": "newer", "expected_sha256": sha("old") }));
            { let mut tr = lock(&r.guard.trouble); tr.outside_at_copy = false; tr.how = ""; }
            assert_eq!((code.as_str(), meta.is_empty(), texts(), r.guard.backup.pending_stats()), ("HASH_MISMATCH", true, vec!["keep".into()], (0, 0)));
        }
        let alias = Rig::with(SLOW_MS, |b| { b.max_total = 4; b.max_file = 4; });
        let ap = alias.file("p.txt", "keep"); alias.call("write_file", json!({ "path": ap, "content": "x" }));
        let [l1, l2] = in_place(&alias, "links"); fs::write(&l1, "bbbbbb").unwrap();
        for (s, d) in [(&l1, &l1), (&l1, &l2)] {
            let (ans, meta) = alias.call("move_file", json!({ "source": s, "destination": d }));
            assert!(ans.contains("moved") && !meta.contains_key("warnings") && alias.copies().iter().map(|c| read(c)).collect::<Vec<_>>() == ["keep"] && alias.guard.backup.pending_stats() == (0, 0));
        }
        fs::write(&l2, "bbbb").unwrap();
        let (ans, meta) = alias.call("move_file", json!({ "source": alias.file("distinct.txt", "bbbb"), "destination": l2 }));
        assert!(ans.contains("moved") && meta.contains_key("warnings") && alias.copies().iter().map(|c| read(c)).collect::<Vec<_>>() == ["bbbb"]);
        in_place(&r, "plain"); let hold = r.file("hold", "");
        thread::scope(|s| {
            let calls = ["one", "two"].map(|name| { let (r_ref, t, hold) = (&r, r.file(name, "bbbb"), &hold); s.spawn(move || r_ref.call("write_file", json!({ "path": t, "content": "new", "until_gone": hold })).0) });
            let running = wait_for(|| r.fake.log().matches("until_gone").count() == 2); r.guard.backup.prune(SystemTime::now());
            let (now_texts, third) = (texts(), r.file("three", "bbbb"));
            let (code, _) = r.call("write_file", json!({ "path": third, "content": "new" })); fs::remove_file(&hold).unwrap();
            assert!(running && calls.into_iter().all(|c| c.join().unwrap().contains("wrote")));
            assert_eq!((now_texts, code.as_str(), read(&third).as_str()), (vec!["bbbb".into(), "bbbb".into(), "keep".into()], "BACKUP_FAILED", "bbbb"));
        });
        assert_eq!((texts(), r.guard.backup.pending_stats(), r.no_temp_left()), (vec!["bbbb".into(), "bbbb".into()], (0, 0), true));
        let mk = |sub, lim| { let mut bk = Backup::new(&EnvCtx::current()); bk.root = r.dir.join(sub); bk.max_total = lim; bk };
        let (b_rm1, b_rm2, f4, f5) = (mk("rm", 8), mk("rm", 8), r.file("f4.txt", "1234"), r.file("f5.txt", "12345"));
        let c_rm = b_rm1.save(&f4, &[&f4], SystemTime::now()).unwrap().0; fs::remove_dir_all(&b_rm1.root).unwrap(); b_rm2.withdraw(&c_rm).unwrap();
        fs::create_dir_all(&b_rm1.root).unwrap(); let c5 = b_rm1.save(&f5, &[&f5], SystemTime::now()).unwrap().0; b_rm1.withdraw(&c5).unwrap(); assert_eq!(b_rm1.pending_stats(), (0, 0));
        let (b1, b2, b_other) = (mk("sh", 4), mk("sh", 4), mk("ot", 4));
        let c_first = b1.save(&f4, &[&f4], SystemTime::now()).unwrap().0;
        #[cfg(unix)]
        { std::os::unix::fs::symlink(r.dir.join("sh"), r.dir.join("sh_link")).unwrap(); let bl = mk("sh_link", 4); assert!(bl.save(&f4, &[&f4], SystemTime::now()).is_err()); bl.prune(SystemTime::now() + KEEP * 2); assert!(c_first.exists()); }
        assert!(b2.save(&f4, &[&f4], SystemTime::now()).is_err() && b_other.save(&f4, &[&f4], SystemTime::now()).is_ok());
        b2.prune(SystemTime::now() + KEEP * 2); assert!(c_first.exists() && b2.pending_stats() == (1, 4)); b1.withdraw(&c_first).unwrap();
        let kept4 = b1.save(&r.file("k4.txt", "keep"), &[Path::new("k4.txt")], SystemTime::now()).unwrap().0; b1.keep(&kept4, SystemTime::now());
        thread::scope(|s| for _ in 0..12 {
            let p = b1.save(&f4, &[&f4], SystemTime::now()).unwrap().0;
            let (a, c) = (s.spawn({ let (b1, p) = (&b1, p); move || b1.withdraw(&p).unwrap() }), s.spawn({ let b2 = &b2; move || b2.prune(SystemTime::now()) }));
            a.join().unwrap(); c.join().unwrap();
        });
        assert!(kept4.exists() && read(&kept4) == "keep");
        let (ext_file, mut child) = (kept4.with_file_name("ext-live"), std::process::Command::new("node").args(["-e", "setTimeout(()=>{},30000)"]).spawn().unwrap());
        fs::write(&ext_file, "1234").unwrap(); let (cpid, ctok, mtok) = (child.id(), proc_token(child.id()).unwrap(), proc_token(std::process::id()).unwrap_or(1));
        fs::write(b1.root.join(".pending.json"), serde_json::to_vec(&vec![(cpid, ctok, "live".to_string(), b1.rel_key(&ext_file), 4u64), (std::process::id(), mtok, "crashed-earlier".to_string(), PathBuf::from("d/self"), 8u64), (cpid, ctok ^ 1, "reused".to_string(), PathBuf::from("d/reused"), 8u64), (u32::MAX - 1, 99u64, "dead".to_string(), PathBuf::from("d/dead"), 8u64)]).unwrap()).unwrap();
        assert!(b2.pending_stats() == (1, 4) && b2.save(&f4, &[&f4], SystemTime::now()).is_err()); b2.prune(SystemTime::now() + KEEP * 2); assert!(ext_file.exists());
        let _ = child.kill(); let _ = child.wait(); assert_eq!(b2.pending_stats(), (0, 0));
        let c_after = b2.save(&f4, &[&f4], SystemTime::now()).unwrap().0; b2.withdraw(&c_after).unwrap(); fs::remove_file(&ext_file).unwrap();
    }

    #[test]
    fn a_late_answer_leaves_no_copy() {
        let r = Rig::with(150, |b| b.max_total = 4);
        for how in ["plain", "links", "no room"] {
            fs::remove_dir_all(&r.guard.backup.root).ok();
            let prior = r.file("prior.txt", "keep"); r.call("write_file", json!({ "path": prior, "content": "x" }));
            let ([t, _], hold) = (in_place(&r, how), r.file("hold_late", ""));
            assert_eq!(r.call("write_file", json!({ "path": t, "content": "late", "until_gone": hold, "too_late": true })).0, "WRITE_TIMEOUT");
            let tmp = (how == "no room").then(|| r.copies().into_iter().find(|c| c.to_string_lossy().contains("dkmt-tmp")).unwrap());
            if let Some(p) = &tmp { fs::write(p, "partial-temp").unwrap(); }
            r.guard.backup.prune(SystemTime::now() + Duration::from_secs(25 * 3600));
            if let Some(p) = &tmp { assert_eq!(read(p), "partial-temp"); }
            fs::remove_file(&hold).unwrap();
            assert!(wait_for(|| r.guard.late_writes() == 0 && r.guard.backup.pending_stats() == (0, 0)), "{how}");
            assert_eq!((r.copies().iter().map(|c| read(c)).collect::<Vec<_>>(), read(&t).as_str(), r.no_temp_left()), (vec!["keep".into()], "old", true));
        }
    }

    #[test]
    fn a_copy_ends_once() {
        let r = Rig::new(SLOW_MS);
        let (b, ok) = (&r.guard.backup, || Ok(Some(json!({ "result": { "content": [] } }))));
        let end = |done, rep| {
            let t = r.file("t.txt", "old"); let (copy, mut meta) = (b.save(&t, &[&t], SystemTime::now()).unwrap(), obj(json!({ "warnings": [1] })));
            let _ = r.guard.end_copy(done, rep, Before { names: [&t, &t], expected: None, copy: Some(copy.clone()) }, &mut meta);
            assert_eq!(b.pending_stats(), (0, 0)); (copy.0.exists(), meta.contains_key("warnings"))
        };
        for (d, rep, w) in [(ok(), true, (true, true)), (ok(), false, (false, false)), (Ok(Some(json!({ "error": 1 }))), true, (false, false)), (Err(changed("why")), false, (false, false)), (Err(super::torn("why".into(), false)), true, (true, true))] { assert_eq!(end(d, rep), w); }
        let t = r.file("stuck.txt", "old");
        let c1 = b.save(&t, &[&t], SystemTime::now()).unwrap(); *lock(&b.fail_remove) = Some(c1.0.clone());
        let Err(Refused(code, why)) = r.guard.end_copy(Err(changed("why")), false, Before { names: [&t, &t], expected: None, copy: Some(c1.clone()) }, &mut Meta::new()) else { panic!() };
        assert!(code == "HASH_MISMATCH" && why.contains(c1.0.to_str().unwrap()) && b.pending_stats() == (0, 0));
        let c2 = b.save(&t, &[&t], SystemTime::now()).unwrap(); *lock(&b.fail_remove) = Some(c2.0.clone());
        let Err(Stop::Restored(rc, rwhy)) = r.guard.end_copy(Err(Stop::Restored("WRITE_FAILED", "rw".into())), false, Before { names: [&t, &t], expected: None, copy: Some(c2.clone()) }, &mut Meta::new()) else { panic!() };
        assert!(rc == "WRITE_FAILED" && rwhy.contains(c2.0.to_str().unwrap()) && b.pending_stats() == (0, 0));
        let c3 = b.save(&t, &[&t], SystemTime::now()).unwrap(); *lock(&b.fail_remove) = Some(c3.0.clone()); lock(&r.guard.trouble).logs.clear();
        let (mut meta, dc_err, c3_str) = (obj(json!({ "warnings": [1] })), json!({ "error": 1 }), c3.0.to_string_lossy().into_owned());
        assert_eq!(r.guard.end_copy(Ok(Some(dc_err.clone())), true, Before { names: [&t, &t], expected: None, copy: Some(c3) }, &mut meta).ok(), Some(Some(dc_err)));
        assert!(meta.contains_key("warnings") && b.pending_stats() == (0, 0) && lock(&r.guard.trouble).logs.iter().any(|l| l.contains(&c3_str))); *lock(&b.fail_remove) = None;
        for tear_both in [false, true] {
            let small = Rig::with(SLOW_MS, |bk| bk.max_total = 4);
            let old_p = small.file("p.txt", "keep"); small.call("write_file", json!({ "path": old_p, "content": "z" }));
            let (locked_old, [lt, _]) = (small.copies()[0].clone(), in_place(&small, "links")); *lock(&small.guard.backup.fail_remove) = Some(locked_old.clone());
            if tear_both { small.tr(|tr| (tr.torn, tr.torn_back) = (Some(2), Some(1))); }
            let (out, meta) = small.call("write_file", json!({ "path": lt, "content": "newer" }));
            small.tr(|tr| (tr.torn, tr.torn_back) = (None, None)); *lock(&small.guard.backup.fail_remove) = None;
            let newest = small.copies().into_iter().find(|p| p != &locked_old).expect("newest recovery copy kept"); assert_eq!(read(&newest), "old");
            assert!(lock(&small.guard.trouble).logs.iter().any(|l| l.contains("vượt hạn mức")) && if tear_both { out.starts_with("DKMT_TORN:") && out.contains(newest.to_str().unwrap()) } else { meta["warnings"].as_array().unwrap().iter().any(|w| w.as_str().unwrap().contains("vượt hạn mức")) });
        }
    }

    #[test]
    fn a_conflict_is_told_before_a_full_store() {
        let r = Rig::with(SLOW_MS, |b| b.max_file = 4);
        for how in ["plain", "links", "swap fails"] {
            for hash in [Some(sha("old")), None] {
                for tool in ["write_file", "move_file"] {
                    if hash.is_some() && (how == "plain" || tool == "move_file") { continue; }
                    let [t, _] = in_place(&r, how); lock(&r.guard.trouble).outside_at_copy = true;
                    let code = r.call(tool, json!({ "path": t, "destination": t, "source": r.file("src", "new"), "content": "new", "expected_sha256": hash })).0;
                    lock(&r.guard.trouble).outside_at_copy = false; assert_eq!((code.as_str(), read(&t).as_str()), ("HASH_MISMATCH", "outside"));
                    fs::write(&t, "large").unwrap();
                    let code = r.call(tool, json!({ "path": t, "destination": t, "source": r.file("src", "new"), "content": "new", "expected_sha256": hash.as_ref().map(|_| sha("large")) })).0;
                    assert_eq!((code.as_str(), read(&t).as_str()), ("BACKUP_FAILED", "large"));
                }
            }
        }
        let tiny = Rig::with(SLOW_MS, |b| b.max_file = 2); let [t, _] = in_place(&tiny, "links");
        assert_eq!(tiny.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": sha("old") })).0, "BACKUP_FAILED");
        { let mut tr = lock(&tiny.guard.trouble); tr.outside_at_copy = true; tr.how = "only content"; }
        let code = tiny.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": sha("old") })).0;
        { let mut tr = lock(&tiny.guard.trouble); tr.outside_at_copy = false; tr.how = ""; }
        assert_eq!((code.as_str(), read(&t).as_str(), tiny.copies().len()), ("HASH_MISMATCH", "OLD", 0));
        for (said, same) in [(r#"{"result":{"content":[]}}"#, "BACKUP_FAILED"), (r#"{"result":{"content":[{"type":"text","text":"not for you"}],"isError":true}}"#, "not for you")] {
            fs::write(r.dir.join("dc.js.info"), said).unwrap();
            for (left, code) in [(Some(0), "HASH_MISMATCH"), (None, same)] {
                let t = r.file("t.txt", "old"); lock(&r.guard.trouble).outside = left;
                assert_eq!(r.call("write_file", json!({ "path": t, "content": "new" })).0, code);
            }
        }
        assert!(r.copies().is_empty() && r.no_temp_left());
    }

    #[test]
    fn a_failure_halfway_reserves_nothing() {
        let r = Rig::new(SLOW_MS);
        let (b, clean) = (&r.guard.backup, |at: &str| assert!(r.guard.backup.pending_stats() == (0, 0) && r.copies().is_empty() && r.no_temp_left(), "{at}"));
        for (lim, input) in [(0u64, "a"), (4u64, "abcde")] {
            let p = r.dir.join(format!("cb-{lim}")); let mut dst = File::create(&p).unwrap();
            assert!(copy_bounded(io::Cursor::new(input.as_bytes()), &mut dst, lim).is_err() && fs::metadata(&p).unwrap().len() == lim); fs::remove_file(&p).unwrap();
        }
        let q = Rig::with(SLOW_MS, |bk| bk.max_total = 4); let f4 = q.file("q4.txt", "1234");
        let held_copy = q.guard.backup.save(&f4, &[&f4], SystemTime::now()).unwrap().0; *lock(&q.guard.backup.fail_remove) = Some(PathBuf::new());
        assert!(q.guard.backup.save(&f4, &[&f4], SystemTime::now()).is_err() && q.copies() == vec![held_copy.clone()]);
        *lock(&q.guard.backup.fail_remove) = None; q.guard.backup.withdraw(&held_copy).unwrap();
        #[cfg(unix)] assert!(b.save(&r.dir, &[&r.dir], SystemTime::now()).is_err());
        clean("unreadable folder");
        #[cfg(target_os = "linux")] { assert!(b.save(Path::new("/proc/self/status"), &[], SystemTime::now()).is_err()); clean("growing proc file"); }
        for (mode, want_code) in [(2u8, "BACKUP_FAILED"), (1u8, "HASH_MISMATCH")] {
            let gf = q.file("grow.txt", "ab"); let target = q.guard.locate(gf.to_str().unwrap(), false, true).ok().unwrap();
            q.guard.backup.grow_on_copy.store(mode, Ordering::SeqCst); *lock(&q.guard.backup.fail_remove) = Some(PathBuf::new());
            let Err(Refused(code, why)) = q.guard.save(&target, &[&gf], None) else { panic!() };
            *lock(&q.guard.backup.fail_remove) = None; let left_copy = q.copies().pop().unwrap();
            assert!(code == want_code && why.contains(left_copy.to_str().unwrap()) && fs::metadata(&left_copy).unwrap().len() == 2 && q.guard.backup.pending_stats() == (0, 0));
            fs::remove_file(&left_copy).unwrap();
        }
        for how in ["plain", "no room"] {
            let ([t, _], hold) = (in_place(&r, how), r.file("hold", ""));
            let args = json!({ "path": t, "content": "new", "expected_sha256": sha("old"), "until_gone": hold });
            thread::scope(|s| {
                let call = s.spawn(|| r.call("write_file", args).0);
                assert!(wait_for(|| r.fake.log().contains("until_gone"))); r.fake.bridge.stop_child("over"); assert_eq!(call.join().unwrap(), "WRITE_TIMEOUT");
            });
            assert!(wait_for(|| r.guard.late_writes() == 0)); clean(how); fs::write(r.dir.join("dc.js.log"), "").unwrap();
        }
        r.fake.bridge.close();
        for how in ["plain", "no room"] {
            let [t, _] = in_place(&r, how);
            assert_eq!(r.call("write_file", json!({ "path": t, "content": "new", "expected_sha256": sha("old") })).0, "ERR false"); clean(how);
        }
    }

    struct KillOnDrop(std::process::Child);
    impl Drop for KillOnDrop { fn drop(&mut self) { let _ = self.0.kill(); let _ = self.0.wait(); } }

    #[test]
    fn ledger_failure_and_malformed_json_protect_reservations() {
        let r = Rig::new(SLOW_MS);
        let mut b = Backup::new(&EnvCtx::current());
        b.root = r.dir.join("ledger_p2");
        b.max_total = 100;
        let f = r.file("src.txt", "1234");
        let seed = b.save(&f, &[&f], SystemTime::now()).unwrap().0;
        b.withdraw(&seed).unwrap();
        let ext_copy = seed.with_file_name("ext-active-copy");
        fs::write(&ext_copy, "1234").unwrap();
        let child = KillOnDrop(std::process::Command::new("node").args(["-e", "setTimeout(()=>{},15000)"]).spawn().unwrap());
        let (cpid, ctok) = (child.0.id(), proc_token(child.0.id()).unwrap());
        let ledger = b.root.join(".pending.json");
        let valid_bytes = serde_json::to_vec(&vec![(cpid, ctok, "live".to_string(), b.rel_key(&ext_copy), 4u64)]).unwrap();

        // 1. Interrupted ledger persistence while another process has a pending copy must fail save,
        // leave zero orphan files (checked BEFORE prune), keep prior ledger intact, and keep ext_copy protected.
        fs::write(&ledger, &valid_bytes).unwrap();
        b.steal_lock_on_ledger_write.store(true, Ordering::SeqCst);
        assert!(b.save(&f, &[&f], SystemTime::now()).is_err(), "save must propagate ledger write failure");
        let _ = fs::remove_file(b.root.join(".store.lock"));
        let files_in_day: Vec<_> = fs::read_dir(ext_copy.parent().unwrap()).unwrap().flatten().map(|e| e.path()).collect();
        assert_eq!(files_in_day, vec![ext_copy.clone()], "failed save must leave no orphan backup file");
        assert_eq!(fs::read(&ledger).unwrap(), valid_bytes, "interrupted update must keep previous ledger intact");
        b.prune(SystemTime::now() + KEEP * 2);
        assert!(ext_copy.exists(), "other process reservation must stay protected after interrupted update");

        // 2. Withdraw/keep whose ledger write fails twice in a row must keep deferred release until persistence succeeds (k2-ma-03 / k2-ma-07).
        let w_copy = b.save(&f, &[&f], SystemTime::now()).unwrap().0;
        b.steal_lock_on_ledger_write.store(true, Ordering::SeqCst);
        assert!(b.withdraw(&w_copy).is_err() && !w_copy.exists(), "withdraw must unlink and propagate ledger error");
        let _ = fs::remove_file(b.root.join(".store.lock"));
        b.steal_lock_on_ledger_write.store(true, Ordering::SeqCst);
        b.prune(SystemTime::now());
        let _ = fs::remove_file(b.root.join(".store.lock"));
        assert_eq!(b.pending_stats(), (1, 4), "recovered store must drop already-unlinked reservation after repeated ledger failure");

        // 3. Malformed or truncated ledger must fail-closed (never treated as empty).
        for bad in [&b""[..], &b"[{\"broken"[..]] {
            fs::write(&ledger, bad).unwrap();
            assert!(b.save(&f, &[&f], SystemTime::now()).is_err(), "malformed ledger must block save");
            b.prune(SystemTime::now() + KEEP * 2);
            assert!(ext_copy.exists(), "malformed ledger must not let prune delete active copies");
            assert_eq!(fs::read(&ledger).unwrap(), bad, "malformed ledger must not be overwritten or deleted");
        }
        drop(child);
    }

    #[test]
    fn store_lock_contention_defers_all_unlocked_updates() {
        let r = Rig::new(SLOW_MS);
        let mut b = Backup::new(&EnvCtx::current());
        b.root = r.dir.join("lock_p2");
        b.max_total = 100;
        b.lock_wait = Duration::from_millis(80);
        let f = r.file("f.txt", "1234");
        let kept_copy = b.save(&f, &[&f], SystemTime::now()).unwrap().0;
        b.keep(&kept_copy, SystemTime::now());
        let active_copy = b.save(&f, &[&f], SystemTime::now()).unwrap().0;
        let withdraw_copy = b.save(&f, &[&f], SystemTime::now()).unwrap().0;
        let outside_tmp = r.file(".dkmt-tmp-outside", "out");
        let tmp_copy = active_copy.with_file_name(".dkmt-tmp-held");
        fs::write(&tmp_copy, "tmp").unwrap();
        b.with_store(true, |local, _| { local.insert(b.rel_key(&tmp_copy), 0); }).unwrap();
        let ledger = b.root.join(".pending.json");
        let before_ledger = fs::read(&ledger).unwrap();
        let lock_path = b.root.join(".store.lock");

        // Second OS process acquires and holds .store.lock beyond b.lock_wait.
        let mut holder = KillOnDrop(
            std::process::Command::new("node")
                .args([
                    "-e",
                    "const fs=require('fs');const p=process.argv[1];fs.writeFileSync(p,'foreign-holder',{flag:'wx'});console.log('HELD');setTimeout(()=>{},15000);",
                    lock_path.to_str().unwrap(),
                ])
                .stdout(std::process::Stdio::piped())
                .spawn()
                .unwrap(),
        );
        let mut line = String::new();
        io::BufRead::read_line(&mut io::BufReader::new(holder.0.stdout.take().unwrap()), &mut line).unwrap();
        assert_eq!(line.trim(), "HELD");

        b.prune(SystemTime::now() + KEEP * 2);
        assert!(kept_copy.exists() && active_copy.exists() && withdraw_copy.exists(), "prune must not delete files while lock is held");
        assert_eq!(fs::read(&ledger).unwrap(), before_ledger, "prune must not modify ledger while lock is held");
        assert!(b.keep(&active_copy, SystemTime::now() + KEEP * 2).is_none(), "keep must defer while lock is held");
        assert!(kept_copy.exists() && fs::read(&ledger).unwrap() == before_ledger, "keep must not mutate files/ledger while lock is held");
        assert!(b.withdraw(&withdraw_copy).is_err(), "withdraw must fail while lock is held");
        assert!(withdraw_copy.exists() && fs::read(&ledger).unwrap() == before_ledger, "withdraw must not delete file or rewrite ledger while lock is held");
        assert!(b.withdraw(&outside_tmp).is_ok() && !outside_tmp.exists() && fs::read(&ledger).unwrap() == before_ledger, "outside-store temp unlink must not block on store lock");
        b.release_temp(&tmp_copy);
        assert_eq!(fs::read(&ledger).unwrap(), before_ledger, "release_temp must not rewrite ledger while lock is held");

        // Release lock, run maintenance, and verify deferred keep, release_temp, and withdraw all finish cleanly under lock (5109992037).
        drop(holder);
        let _ = fs::remove_file(&lock_path);
        b.prune(SystemTime::now());
        assert!(!withdraw_copy.exists() && active_copy.exists() && b.pending_stats() == (0, 0), "maintenance must unlink deferred withdraw and release all deferred pending quota");
    }
}
