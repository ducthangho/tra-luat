//! File locking, atomic private writes and child processes with a deadline.

use std::fs::{self, OpenOptions};
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{mpsc, Mutex};
use std::thread;
use std::time::{Duration, Instant};

/// Cross-process lock based on exclusively creating `<file>.lock` with a random owner code. Every
/// removal happens while holding `<file>.lock.gd`: as long as the lock file exists nobody can create
/// another one, so the file checked under the guard is the file removed. The Python and Node routers
/// use the same convention, so all writers of a config file exclude each other.
pub struct FileLock {
    path: PathBuf,
    code: String,
}

const LOCK_STALE_AFTER: Duration = Duration::from_secs(15);

/// Locks of this process, so that a write under a lost lock can be refused.
static HELD: Mutex<Vec<(PathBuf, String)>> = Mutex::new(Vec::new());

fn held() -> std::sync::MutexGuard<'static, Vec<(PathBuf, String)>> {
    HELD.lock().unwrap_or_else(std::sync::PoisonError::into_inner)
}

fn sibling(path: &Path, suffix: &str) -> PathBuf {
    let mut name = path.file_name().unwrap_or_default().to_os_string();
    name.push(suffix);
    path.with_file_name(name)
}

fn older_than_stale(path: &Path) -> bool {
    let modified = fs::metadata(path).and_then(|m| m.modified()).ok();
    modified.and_then(|t| t.elapsed().ok()).is_some_and(|age| age > LOCK_STALE_AFTER)
}

/// Remove the lock file if `ours_to_remove` still says so under the guard. `false`: guard taken.
fn remove_guarded(lock: &Path, ours_to_remove: impl Fn() -> bool) -> bool {
    let guard = sibling(lock, ".gd");
    if OpenOptions::new().write(true).create_new(true).open(&guard).is_err() {
        return false;
    }
    if ours_to_remove() {
        let _ = fs::remove_file(lock);
    }
    let _ = fs::remove_file(&guard);
    true
}

fn steal(lock: &Path) -> bool {
    remove_guarded(lock, || older_than_stale(lock))
}

impl FileLock {
    pub fn acquire(target: &Path, wait: Duration) -> io::Result<Self> {
        let path = sibling(target, ".lock");
        let code = crate::sha256::generate_random_secret_hex();
        let deadline = Instant::now() + wait;
        loop {
            match OpenOptions::new().write(true).create_new(true).open(&path) {
                Ok(mut f) => {
                    let _ = f.write_all(code.as_bytes());
                    held().push((path.clone(), code.clone()));
                    return Ok(Self { path, code });
                }
                Err(e) => {
                    // A crashed owner leaves the file behind.
                    if older_than_stale(&path) {
                        steal(&path);
                    }
                    let retryable = matches!(
                        e.kind(),
                        io::ErrorKind::AlreadyExists | io::ErrorKind::PermissionDenied
                    );
                    if retryable && Instant::now() < deadline {
                        thread::sleep(Duration::from_millis(20));
                        continue;
                    }
                    let guard = sibling(&path, ".gd");
                    if older_than_stale(&guard) {
                        let text = format!("leftover lock guard, delete it by hand: {}", guard.display());
                        eprintln!("[dkmt] {}", text);
                        return Err(io::Error::new(e.kind(), text));
                    }
                    return Err(e);
                }
            }
        }
    }
}

fn owns(lock: &Path, code: &str) -> bool {
    fs::read_to_string(lock).is_ok_and(|text| text == code)
}

impl Drop for FileLock {
    fn drop(&mut self) {
        held().retain(|(_, code)| *code != self.code);
        for _ in 0..50 {
            if remove_guarded(&self.path, || owns(&self.path, &self.code)) {
                return;
            }
            thread::sleep(Duration::from_millis(20));
        }
    }
}

/// `false` when a lock this process took next to `path` belongs to somebody else by now.
pub fn locks_intact(path: &Path) -> bool {
    let near: Vec<_> = held().iter().filter(|(l, _)| l.parent() == path.parent()).cloned().collect();
    near.iter().all(|(lock, code)| owns(lock, code))
}

/// Replace `path` atomically. An existing file keeps its ACL (Windows) or mode (Unix);
/// a new file is created with mode 0600 on Unix and inherits the profile ACL on Windows.
pub fn atomic_write_private(path: &Path, bytes: &[u8]) -> io::Result<()> {
    let target = if path.exists() {
        fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf())
    } else {
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent)?;
        }
        path.to_path_buf()
    };
    static SEQ: AtomicU64 = AtomicU64::new(0);
    let seq = SEQ.fetch_add(1, Ordering::Relaxed);
    let tmp = sibling(&target, &format!(".tmp-{}-{}", std::process::id(), seq));
    let _ = fs::remove_file(&tmp);

    let mut opts = OpenOptions::new();
    opts.write(true).create_new(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        opts.mode(0o600);
    }
    let written = opts.open(&tmp).and_then(|mut f| {
        f.write_all(bytes)?;
        f.sync_all()
    });
    let result = written.and_then(|_| {
        if !locks_intact(path) {
            return Err(io::Error::new(io::ErrorKind::Other, "config lock lost, nothing written"));
        }
        replace_file(&tmp, &target)
    });
    if result.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    result
}

#[cfg(unix)]
fn replace_file(tmp: &Path, target: &Path) -> io::Result<()> {
    if let Ok(meta) = fs::metadata(target) {
        fs::set_permissions(tmp, meta.permissions())?;
    }
    fs::rename(tmp, target)
}

#[cfg(not(unix))]
fn replace_file(tmp: &Path, target: &Path) -> io::Result<()> {
    let mut last = Ok(());
    // Another process may hold the file open for reading for a moment.
    for _ in 0..15 {
        last = if target.exists() {
            replace_keeping_acl(tmp, target)
        } else {
            fs::rename(tmp, target)
        };
        if last.is_ok() {
            return last;
        }
        thread::sleep(Duration::from_millis(30));
    }
    last
}

#[cfg(windows)]
pub fn replace_keeping_acl(tmp: &Path, target: &Path) -> io::Result<()> {
    use std::ffi::c_void;
    use std::os::windows::ffi::OsStrExt;
    extern "system" {
        fn ReplaceFileW(
            replaced: *const u16,
            replacement: *const u16,
            backup: *const u16,
            flags: u32,
            exclude: *mut c_void,
            reserved: *mut c_void,
        ) -> i32;
    }
    let wide = |p: &Path| -> Vec<u16> { p.as_os_str().encode_wide().chain(Some(0)).collect() };
    let (dst, src) = (wide(target), wide(tmp));
    // SAFETY: both paths are NUL-terminated UTF-16 buffers that outlive the call.
    let ok = unsafe {
        ReplaceFileW(
            dst.as_ptr(),
            src.as_ptr(),
            std::ptr::null(),
            0,
            std::ptr::null_mut(),
            std::ptr::null_mut(),
        )
    };
    if ok == 0 {
        return Err(io::Error::last_os_error());
    }
    Ok(())
}

#[cfg(not(any(unix, windows)))]
fn replace_keeping_acl(tmp: &Path, target: &Path) -> io::Result<()> {
    fs::rename(tmp, target)
}

pub struct TimedOutput {
    pub success: bool,
    pub stdout: String,
    pub stderr: String,
}

/// Run a console child hidden, with captured output, and kill it when `timeout` expires.
pub fn run_with_timeout(cmd: &mut Command, timeout: Duration) -> io::Result<TimedOutput> {
    cmd.stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }
    let mut child = cmd.spawn()?;
    let out_rx = drain_in_thread(child.stdout.take());
    let err_rx = drain_in_thread(child.stderr.take());
    let deadline = Instant::now() + timeout;
    let status = loop {
        if let Some(st) = child.try_wait()? {
            break st;
        }
        if Instant::now() >= deadline {
            let _ = child.kill();
            let _ = child.wait();
            return Err(io::Error::new(io::ErrorKind::TimedOut, "child process timed out"));
        }
        thread::sleep(Duration::from_millis(15));
    };
    // A grandchild could keep the pipes open, so never wait for EOF without a limit.
    let grace = Duration::from_secs(2);
    let text = |rx: mpsc::Receiver<Vec<u8>>| {
        String::from_utf8_lossy(&rx.recv_timeout(grace).unwrap_or_default()).into_owned()
    };
    Ok(TimedOutput {
        success: status.success(),
        stdout: text(out_rx),
        stderr: text(err_rx),
    })
}

fn drain_in_thread<R: Read + Send + 'static>(pipe: Option<R>) -> mpsc::Receiver<Vec<u8>> {
    let (tx, rx) = mpsc::channel();
    thread::spawn(move || {
        let mut buf = Vec::new();
        if let Some(mut p) = pipe {
            let _ = p.read_to_end(&mut buf);
        }
        let _ = tx.send(buf);
    });
    rx
}

/// First match of `name` in `~/.local/bin`, then `PATH`.
pub fn find_executable(home: &Path, name: &str) -> Option<PathBuf> {
    let file = if cfg!(windows) {
        format!("{}.exe", name)
    } else {
        name.to_string()
    };
    let local = home.join(".local").join("bin").join(&file);
    if local.is_file() {
        return Some(local);
    }
    let path_var = std::env::var_os("PATH")?;
    std::env::split_paths(&path_var)
        .filter(|d| !d.as_os_str().is_empty())
        .map(|d| d.join(&file))
        .find(|p| p.is_file())
}

#[cfg(windows)]
fn verify_authenticode(exe_path: &Path) -> Result<(), String> {
    use std::ffi::c_void;
    use std::os::windows::ffi::OsStrExt;
    use std::ptr;

    #[repr(C)]
    struct Guid {
        d1: u32,
        d2: u16,
        d3: u16,
        d4: [u8; 8],
    }

    #[repr(C)]
    struct WinTrustFileInfo {
        cb_struct: u32,
        pcwsz_file_path: *const u16,
        h_file: *mut c_void,
        pg_known_subject: *mut c_void,
    }

    #[repr(C)]
    struct WinTrustData {
        cb_struct: u32,
        p_policy_callback_data: *mut c_void,
        p_sip_client_data: *mut c_void,
        dw_ui_choice: u32,
        fdw_revocation_checks: u32,
        dw_union_choice: u32,
        p_file: *mut WinTrustFileInfo,
        dw_state_action: u32,
        h_wvt_state_data: *mut c_void,
        pwsz_url_reference: *mut u16,
        dw_prov_flags: u32,
        dw_ui_context: u32,
        p_signature_settings: *mut c_void,
    }

    type WinVerifyTrustFn =
        unsafe extern "system" fn(*mut c_void, *mut Guid, *mut WinTrustData) -> i32;
    let sym = crate::basics::load_symbol(b"wintrust.dll\0", b"WinVerifyTrust\0")
        .ok_or_else(|| "Could not resolve WinVerifyTrust".to_string())?;
    // SAFETY: the type above is the documented prototype of WinVerifyTrust.
    let win_verify_trust: WinVerifyTrustFn = unsafe { core::mem::transmute(sym) };

    let mut action = Guid {
        d1: 0x00AAC56B,
        d2: 0xCD44,
        d3: 0x11d0,
        d4: [0x8C, 0xC2, 0x00, 0xC0, 0x4F, 0xC2, 0x95, 0xEE],
    };
    let mut wide: Vec<u16> = exe_path.as_os_str().encode_wide().collect();
    wide.push(0);

    let mut fi = WinTrustFileInfo {
        cb_struct: std::mem::size_of::<WinTrustFileInfo>() as u32,
        pcwsz_file_path: wide.as_ptr(),
        h_file: ptr::null_mut(),
        pg_known_subject: ptr::null_mut(),
    };
    let mut wtd = WinTrustData {
        cb_struct: std::mem::size_of::<WinTrustData>() as u32,
        p_policy_callback_data: ptr::null_mut(),
        p_sip_client_data: ptr::null_mut(),
        dw_ui_choice: 2,          // WTD_UI_NONE
        fdw_revocation_checks: 0, // WTD_REVOKE_NONE
        dw_union_choice: 1,       // WTD_CHOICE_FILE
        p_file: &mut fi,
        dw_state_action: 1,       // WTD_STATEACTION_VERIFY
        h_wvt_state_data: ptr::null_mut(),
        pwsz_url_reference: ptr::null_mut(),
        dw_prov_flags: 0x0000_1000, // WTD_CACHE_ONLY_URL_RETRIEVAL
        dw_ui_context: 0,
        p_signature_settings: ptr::null_mut(),
    };

    let hr = unsafe { win_verify_trust(ptr::null_mut(), &mut action, &mut wtd) };
    wtd.dw_state_action = 2; // WTD_STATEACTION_CLOSE
    unsafe {
        let _ = win_verify_trust(ptr::null_mut(), &mut action, &mut wtd);
    }
    if hr != 0 {
        return Err(format!(
            "devtunnel.exe Authenticode verification failed (0x{:08X})",
            hr as u32
        ));
    }
    Ok(())
}

/// Simple display name of the embedded Authenticode signer (crypt32, resolved at runtime).
#[cfg(windows)]
fn signer_name(exe_path: &Path) -> Option<String> {
    use crate::basics::load_symbol;
    use core::ffi::c_void;
    use std::os::windows::ffi::OsStrExt;
    use std::ptr::{null, null_mut};

    type QueryObjectFn = unsafe extern "system" fn(
        u32,
        *const c_void,
        u32,
        u32,
        u32,
        *mut u32,
        *mut u32,
        *mut u32,
        *mut *mut c_void,
        *mut *mut c_void,
        *mut *const c_void,
    ) -> i32;
    type MsgGetParamFn = unsafe extern "system" fn(*mut c_void, u32, u32, *mut c_void, *mut u32) -> i32;
    type FindCertFn = unsafe extern "system" fn(
        *mut c_void,
        u32,
        u32,
        u32,
        *const c_void,
        *const c_void,
    ) -> *const c_void;
    type GetNameFn =
        unsafe extern "system" fn(*const c_void, u32, u32, *mut c_void, *mut u16, u32) -> u32;
    type FreeCertFn = unsafe extern "system" fn(*const c_void) -> i32;
    type CloseStoreFn = unsafe extern "system" fn(*mut c_void, u32) -> i32;
    type CloseMsgFn = unsafe extern "system" fn(*mut c_void) -> i32;

    const DLL: &[u8] = b"crypt32.dll\0";
    const ENCODING: u32 = 0x0001_0001; // X509_ASN_ENCODING | PKCS_7_ASN_ENCODING
    const QUERY_OBJECT_FILE: u32 = 1;
    const CONTENT_FLAG_PKCS7_SIGNED_EMBED: u32 = 1 << 10;
    const FORMAT_FLAG_BINARY: u32 = 1 << 1;
    const CMSG_SIGNER_CERT_INFO_PARAM: u32 = 7;
    const CERT_FIND_SUBJECT_CERT: u32 = 11 << 16;
    const CERT_NAME_SIMPLE_DISPLAY_TYPE: u32 = 4;

    let wide: Vec<u16> = exe_path.as_os_str().encode_wide().chain(Some(0)).collect();
    // SAFETY: every type above matches its documented prototype; handles are checked for null and
    // released once; the CERT_INFO buffer is 8-byte aligned and sized by the API itself.
    unsafe {
        let query: QueryObjectFn = core::mem::transmute(load_symbol(DLL, b"CryptQueryObject\0")?);
        let get_param: MsgGetParamFn = core::mem::transmute(load_symbol(DLL, b"CryptMsgGetParam\0")?);
        let find: FindCertFn =
            core::mem::transmute(load_symbol(DLL, b"CertFindCertificateInStore\0")?);
        let get_name: GetNameFn = core::mem::transmute(load_symbol(DLL, b"CertGetNameStringW\0")?);
        let free_cert: FreeCertFn =
            core::mem::transmute(load_symbol(DLL, b"CertFreeCertificateContext\0")?);
        let close_store: CloseStoreFn = core::mem::transmute(load_symbol(DLL, b"CertCloseStore\0")?);
        let close_msg: CloseMsgFn = core::mem::transmute(load_symbol(DLL, b"CryptMsgClose\0")?);

        let (mut store, mut msg) = (null_mut(), null_mut());
        let ok = query(
            QUERY_OBJECT_FILE,
            wide.as_ptr() as *const c_void,
            CONTENT_FLAG_PKCS7_SIGNED_EMBED,
            FORMAT_FLAG_BINARY,
            0,
            null_mut(),
            null_mut(),
            null_mut(),
            &mut store,
            &mut msg,
            null_mut(),
        );
        if ok == 0 {
            return None;
        }
        let read = || -> Option<String> {
            let mut size = 0u32;
            if get_param(msg, CMSG_SIGNER_CERT_INFO_PARAM, 0, null_mut(), &mut size) == 0 || size == 0 {
                return None;
            }
            let mut info = vec![0u64; (size as usize).div_ceil(8)];
            let p = info.as_mut_ptr() as *mut c_void;
            if get_param(msg, CMSG_SIGNER_CERT_INFO_PARAM, 0, p, &mut size) == 0 {
                return None;
            }
            let cert = find(store, ENCODING, 0, CERT_FIND_SUBJECT_CERT, p, null());
            if cert.is_null() {
                return None;
            }
            let mut name = [0u16; 256];
            let n = get_name(
                cert,
                CERT_NAME_SIMPLE_DISPLAY_TYPE,
                0,
                null_mut(),
                name.as_mut_ptr(),
                name.len() as u32,
            );
            free_cert(cert);
            (n > 1).then(|| String::from_utf16_lossy(&name[..n as usize - 1]))
        };
        let name = read();
        if !msg.is_null() {
            close_msg(msg);
        }
        if !store.is_null() {
            close_store(store, 0);
        }
        name
    }
}

/// Valid Authenticode signature whose signer is Microsoft Corporation, like the PowerShell host.
#[cfg(windows)]
pub fn verify_microsoft_signature(exe_path: &Path) -> Result<(), String> {
    verify_authenticode(exe_path)?;
    match signer_name(exe_path) {
        Some(name) if name == "Microsoft Corporation" => Ok(()),
        Some(name) => Err(format!(
            "devtunnel.exe signer is not Microsoft Corporation (signer: {})",
            name
        )),
        None => Err("devtunnel.exe has no readable Authenticode certificate".to_string()),
    }
}

#[cfg(not(windows))]
pub fn verify_microsoft_signature(exe_path: &Path) -> Result<(), String> {
    if !exe_path.is_file() {
        return Err(format!("devtunnel executable missing: {}", exe_path.display()));
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn atomic_write_and_lock_exclusion() {
        let dir = std::env::temp_dir().join(format!("dkmt-osutil-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let f = dir.join("a.json");
        atomic_write_private(&f, b"one").unwrap();
        atomic_write_private(&f, b"two").unwrap();
        assert_eq!(fs::read(&f).unwrap(), b"two");
        let lock = FileLock::acquire(&f, Duration::from_millis(100)).unwrap();
        assert!(FileLock::acquire(&f, Duration::from_millis(60)).is_err());
        drop(lock);
        assert!(FileLock::acquire(&f, Duration::from_millis(100)).is_ok());
        assert_eq!(fs::read_dir(&dir).unwrap().count(), 1);

        let path = sibling(&f, ".lock");
        let age = |p: &Path| {
            let old = std::time::SystemTime::now() - Duration::from_secs(60);
            OpenOptions::new().write(true).open(p).unwrap().set_modified(old).unwrap();
        };
        // A thief that saw a stale lock comes back after somebody else took it freshly.
        let lock = FileLock::acquire(&f, Duration::ZERO).unwrap();
        assert!(steal(&path));
        assert!(owns(&path, &lock.code));
        // Stolen from us: neither our write nor our release touches the new owner's work.
        fs::write(&path, b"").unwrap();
        assert!(atomic_write_private(&f, b"three").is_err());
        drop(lock);
        assert_eq!((fs::read(&f).unwrap(), path.exists()), (b"two".to_vec(), true));
        age(&path);
        drop(FileLock::acquire(&f, Duration::from_millis(100)).unwrap());
        // A leftover guard is named, not removed.
        let guard = sibling(&path, ".gd");
        for p in [&path, &guard] {
            fs::write(p, b"").unwrap();
            age(p);
        }
        let err = FileLock::acquire(&f, Duration::from_millis(60)).err().unwrap();
        assert!(err.to_string().contains(".lock.gd") && guard.exists() && path.exists());
        fs::remove_dir_all(&dir).unwrap();
    }
}
