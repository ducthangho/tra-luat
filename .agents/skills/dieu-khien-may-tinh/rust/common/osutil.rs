//! File locking, atomic private writes and child processes with a deadline.

use std::fs::{self, OpenOptions};
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::mpsc;
use std::thread;
use std::time::{Duration, Instant};

/// Cross-process lock based on exclusively creating `<file>.lock`. The Python and Node routers
/// use the same convention, so all writers of a config file exclude each other.
pub struct FileLock {
    path: PathBuf,
}

const LOCK_STALE_AFTER: Duration = Duration::from_secs(15);

fn sibling(path: &Path, suffix: &str) -> PathBuf {
    let mut name = path.file_name().unwrap_or_default().to_os_string();
    name.push(suffix);
    path.with_file_name(name)
}

impl FileLock {
    pub fn acquire(target: &Path, wait: Duration) -> io::Result<Self> {
        let path = sibling(target, ".lock");
        let deadline = Instant::now() + wait;
        loop {
            match OpenOptions::new().write(true).create_new(true).open(&path) {
                Ok(mut f) => {
                    let _ = write!(f, "{}", std::process::id());
                    return Ok(Self { path });
                }
                Err(e) => {
                    // A crashed owner leaves the file behind; steal it once it is clearly stale.
                    let stale = fs::metadata(&path)
                        .and_then(|m| m.modified())
                        .ok()
                        .and_then(|t| t.elapsed().ok())
                        .is_some_and(|age| age > LOCK_STALE_AFTER);
                    if stale {
                        let _ = fs::remove_file(&path);
                    }
                    let retryable = matches!(
                        e.kind(),
                        io::ErrorKind::AlreadyExists | io::ErrorKind::PermissionDenied
                    );
                    if !retryable || Instant::now() >= deadline {
                        return Err(e);
                    }
                    thread::sleep(Duration::from_millis(20));
                }
            }
        }
    }
}

impl Drop for FileLock {
    fn drop(&mut self) {
        let _ = fs::remove_file(&self.path);
    }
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
    let result = written.and_then(|_| replace_file(&tmp, &target));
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
fn replace_keeping_acl(tmp: &Path, target: &Path) -> io::Result<()> {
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
        fs::remove_dir_all(&dir).unwrap();
    }
}
