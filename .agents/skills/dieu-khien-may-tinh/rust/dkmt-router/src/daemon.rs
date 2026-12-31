//! Keep-alive multiplexer daemon and its loopback IPC. The client always knows whether a request
//! was handed over, so a lost reply is reported instead of being sent a second time.

use crate::basics::{EnvCtx, VERSION};
use crate::config::{ConfigFiles, EXIT_OK};
use crate::http_pool::HttpPool;
use crate::netroute::cooldown_remaining;
use crate::osutil::{atomic_write_private, FileLock};
use crate::router::{
    effective_timeout, execute_benchmark, execute_call, execute_list_devices, BenchSpec, CallSpec,
    ExecOutput,
};
use crate::sha256::{generate_random_secret_hex, timing_safe_equal_secret};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::env;
use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{Ipv4Addr, SocketAddr, TcpListener, TcpStream};
use std::path::{Path, PathBuf};
#[cfg(not(windows))]
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering};
use std::sync::Arc;
use std::thread;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

const MAX_IPC_BODY: usize = 48 * 1024 * 1024;

#[derive(Clone, Serialize, Deserialize)]
pub struct DaemonState {
    pub port: u16,
    pub pid: u32,
    pub token: String,
    pub version: String,
    pub exe_mtime: u64,
}

#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct IpcRequest {
    pub action: String,
    pub tool_name: Option<String>,
    pub raw_args: Option<Value>,
    pub target_opt: Option<String>,
    pub force_transport: Option<String>,
    pub timeout_sec: f64,
    pub connect_timeout_sec: f64,
    pub as_json: bool,
    pub emit_mcp_fallback: bool,
    pub iterations: usize,
    pub sample_path: Option<String>,
    /// Routing environment of the calling CLI; the daemon never uses its own.
    pub env: EnvCtx,
}

impl IpcRequest {
    fn control(action: &str) -> Self {
        Self {
            action: action.to_string(),
            timeout_sec: 1.0,
            connect_timeout_sec: 1.0,
            as_json: true,
            ..Default::default()
        }
    }

    /// Upper bound for the daemon to answer: every step it may take for this request, plus a
    /// margin. It must exceed the daemon's own limits, or a slow success would look lost.
    fn reply_timeout(&self) -> Duration {
        // CLI token (8 s) twice, one bundle download (15 s) and a dead proxy.
        const REFRESH_AND_PROXY: f64 = 45.0;
        const MARGIN: f64 = 15.0;
        let connect = self.connect_timeout_sec.clamp(0.1, 3600.0);
        let total = match self.action.as_str() {
            "call" => {
                // Primary, one repeat (token refresh or stale socket), then the fallback endpoint.
                let one = effective_timeout(self.timeout_sec, self.raw_args.as_ref()) + connect;
                3.0 * one + REFRESH_AND_PROXY + MARGIN
            }
            "benchmark" => {
                let one = 2.0 * (self.timeout_sec.clamp(0.1, 3600.0) + connect);
                one * (5 * self.iterations.max(1) + 1) as f64 + REFRESH_AND_PROXY + MARGIN
            }
            _ => 2.0 * connect + REFRESH_AND_PROXY + MARGIN,
        };
        Duration::from_secs_f64(total.min(2_000_000.0))
    }
}

/// What the client knows after talking to the daemon.
pub enum IpcOutcome {
    /// The daemon cannot have acted on the request: running it elsewhere is safe.
    NotSent,
    Done(ExecOutput),
    /// The request was delivered but no complete reply came back.
    Lost(String),
}

fn state_path(env: &EnvCtx) -> PathBuf {
    env.state_dir().join("dkmt-router-daemon.json")
}

fn current_exe_mtime() -> u64 {
    env::current_exe()
        .ok()
        .and_then(|p| fs::metadata(p).ok())
        .and_then(|m| m.modified().ok())
        .and_then(|t| t.duration_since(UNIX_EPOCH).ok())
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

fn now_epoch() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
}

pub fn can_use_daemon(env: &EnvCtx, files: &ConfigFiles, no_daemon: bool) -> bool {
    !no_daemon && !env.is_on("DKMT_NO_DAEMON") && !files.any()
}

fn read_state(path: &Path) -> Option<DaemonState> {
    serde_json::from_str(&fs::read_to_string(path).ok()?).ok()
}

fn send_ipc(state: &DaemonState, req: &IpcRequest, timeout: Duration) -> IpcOutcome {
    let Ok(body) = serde_json::to_vec(req) else {
        return IpcOutcome::NotSent;
    };
    let addr = SocketAddr::from((Ipv4Addr::LOCALHOST, state.port));
    let Ok(mut stream) = TcpStream::connect_timeout(&addr, Duration::from_millis(250)) else {
        return IpcOutcome::NotSent;
    };
    let _ = stream.set_nodelay(true);
    let _ = stream.set_write_timeout(Some(Duration::from_secs(10)));
    let hdr = format!(
        "POST /ipc HTTP/1.1\r\nHost: 127.0.0.1:{}\r\nX-DKMT-IPC-Token: {}\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        state.port,
        state.token,
        body.len()
    );
    // The daemon acts only on a complete body, so a failed write means it did nothing.
    if stream.write_all(hdr.as_bytes()).is_err() || stream.write_all(&body).is_err() {
        return IpcOutcome::NotSent;
    }

    match read_ipc_reply(stream, Instant::now() + timeout) {
        Ok((200, body)) => match serde_json::from_slice::<ExecOutput>(&body) {
            Ok(out) => IpcOutcome::Done(out),
            Err(_) => IpcOutcome::Lost("unreadable daemon reply".to_string()),
        },
        // Refused before dispatch (wrong token, malformed or oversized request).
        Ok((400..=499, _)) => IpcOutcome::NotSent,
        Ok((code, _)) => IpcOutcome::Lost(format!("daemon replied HTTP {}", code)),
        Err(e) => IpcOutcome::Lost(match e.kind() {
            std::io::ErrorKind::TimedOut | std::io::ErrorKind::WouldBlock => {
                "daemon reply timed out".to_string()
            }
            kind => format!("daemon closed the connection ({:?})", kind),
        }),
    }
}

fn read_ipc_reply(stream: TcpStream, deadline: Instant) -> std::io::Result<(u16, Vec<u8>)> {
    use std::io::{Error, ErrorKind};
    let arm = |s: &TcpStream| -> std::io::Result<()> {
        let left = deadline.saturating_duration_since(Instant::now());
        if left.is_zero() {
            return Err(Error::from(ErrorKind::TimedOut));
        }
        s.set_read_timeout(Some(left))
    };
    let mut reader = BufReader::new(stream);
    let mut line = String::new();
    arm(reader.get_ref())?;
    if reader.read_line(&mut line)? == 0 {
        return Err(Error::from(ErrorKind::UnexpectedEof));
    }
    let code = line
        .split_whitespace()
        .nth(1)
        .and_then(|c| c.parse().ok())
        .unwrap_or(0);
    let mut len = 0usize;
    loop {
        line.clear();
        arm(reader.get_ref())?;
        if reader.read_line(&mut line)? == 0 {
            return Err(Error::from(ErrorKind::UnexpectedEof));
        }
        let t = line.trim();
        if t.is_empty() {
            break;
        }
        if let Some((k, v)) = t.split_once(':') {
            if k.eq_ignore_ascii_case("content-length") {
                len = v.trim().parse().unwrap_or(0);
            }
        }
    }
    let mut body = vec![0u8; len];
    arm(reader.get_ref())?;
    reader.read_exact(&mut body)?;
    Ok((code, body))
}

#[cfg(windows)]
fn spawn_detached(exe: &Path) -> bool {
    use std::ffi::c_void;
    use std::os::windows::ffi::OsStrExt;
    use std::ptr;

    #[repr(C)]
    struct StartupInfoW {
        cb: u32,
        lp_reserved: *mut u16,
        lp_desktop: *mut u16,
        lp_title: *mut u16,
        dw_x: u32,
        dw_y: u32,
        dw_x_size: u32,
        dw_y_size: u32,
        dw_x_count_chars: u32,
        dw_y_count_chars: u32,
        dw_fill_attribute: u32,
        dw_flags: u32,
        w_show_window: u16,
        cb_reserved2: u16,
        lp_reserved2: *mut u8,
        h_std_input: *mut c_void,
        h_std_output: *mut c_void,
        h_std_error: *mut c_void,
    }

    #[repr(C)]
    struct ProcessInformation {
        h_process: *mut c_void,
        h_thread: *mut c_void,
        dw_process_id: u32,
        dw_thread_id: u32,
    }

    extern "system" {
        fn CreateProcessW(
            lp_application_name: *const u16,
            lp_command_line: *mut u16,
            lp_process_attributes: *const c_void,
            lp_thread_attributes: *const c_void,
            b_inherit_handles: i32,
            dw_creation_flags: u32,
            lp_environment: *const c_void,
            lp_current_directory: *const u16,
            lp_startup_info: *const StartupInfoW,
            lp_process_information: *mut ProcessInformation,
        ) -> i32;
        fn CloseHandle(h_object: *mut c_void) -> i32;
    }

    const CREATE_NEW_PROCESS_GROUP: u32 = 0x0000_0200;
    // Never add DETACHED_PROCESS: Windows then ignores CREATE_NO_WINDOW, and every console program
    // the daemon runs opens a window of its own.
    const CREATE_NO_WINDOW: u32 = 0x0800_0000;

    let mut app_wide: Vec<u16> = exe.as_os_str().encode_wide().collect();
    app_wide.push(0);

    let cmd_str = format!("\"{}\" daemon serve", exe.to_string_lossy());
    let mut cmd_wide: Vec<u16> = std::ffi::OsStr::new(&cmd_str).encode_wide().collect();
    cmd_wide.push(0);

    let si = StartupInfoW {
        cb: std::mem::size_of::<StartupInfoW>() as u32,
        lp_reserved: ptr::null_mut(),
        lp_desktop: ptr::null_mut(),
        lp_title: ptr::null_mut(),
        dw_x: 0,
        dw_y: 0,
        dw_x_size: 0,
        dw_y_size: 0,
        dw_x_count_chars: 0,
        dw_y_count_chars: 0,
        dw_fill_attribute: 0,
        dw_flags: 0,
        w_show_window: 0,
        cb_reserved2: 0,
        lp_reserved2: ptr::null_mut(),
        h_std_input: ptr::null_mut(),
        h_std_output: ptr::null_mut(),
        h_std_error: ptr::null_mut(),
    };
    let mut pi = ProcessInformation {
        h_process: ptr::null_mut(),
        h_thread: ptr::null_mut(),
        dw_process_id: 0,
        dw_thread_id: 0,
    };

    // CRITICAL: b_inherit_handles = 0 (FALSE) prevents inheriting parent stdout/stderr pipes!
    let ok = unsafe {
        CreateProcessW(
            app_wide.as_ptr(),
            cmd_wide.as_mut_ptr(),
            ptr::null(),
            ptr::null(),
            0,
            CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP,
            ptr::null(),
            ptr::null(),
            &si,
            &mut pi,
        )
    };
    if ok == 0 {
        return false;
    }
    unsafe {
        if !pi.h_thread.is_null() {
            let _ = CloseHandle(pi.h_thread);
        }
        if !pi.h_process.is_null() {
            let _ = CloseHandle(pi.h_process);
        }
    }
    true
}

#[cfg(not(windows))]
fn spawn_detached(exe: &Path) -> bool {
    Command::new(exe)
        .args(["daemon", "serve"])
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .is_ok()
}

fn is_current(st: &DaemonState) -> bool {
    st.version == VERSION && st.exe_mtime == current_exe_mtime()
}

fn is_alive(st: &DaemonState) -> bool {
    matches!(
        send_ipc(st, &IpcRequest::control("ping"), Duration::from_millis(400)),
        IpcOutcome::Done(_)
    )
}

/// Start a daemon unless a current one already answers.
pub fn spawn_daemon_background(env: &EnvCtx) -> bool {
    let path = state_path(env);
    if fs::create_dir_all(env.state_dir()).is_err() {
        return false;
    }
    // Two CLIs starting together must not leave two daemons behind.
    let Ok(_lock) = FileLock::acquire(&path, Duration::from_secs(3)) else {
        return false;
    };
    let ready = || read_state(&path).is_some_and(|st| is_current(&st) && is_alive(&st));
    if ready() {
        return true;
    }
    let Ok(exe) = env::current_exe() else {
        return false;
    };
    if !spawn_detached(&exe) {
        return false;
    }
    let deadline = Instant::now() + Duration::from_millis(2000);
    while Instant::now() < deadline {
        if ready() {
            return true;
        }
        thread::sleep(Duration::from_millis(20));
    }
    false
}

pub fn try_execute_via_daemon(req: &IpcRequest) -> IpcOutcome {
    let path = state_path(&req.env);
    let timeout = req.reply_timeout();
    if let Some(st) = read_state(&path) {
        if is_current(&st) {
            match send_ipc(&st, req, timeout) {
                IpcOutcome::NotSent => {}
                answered => return answered,
            }
        } else {
            let _ = send_ipc(&st, &IpcRequest::control("stop"), Duration::from_millis(400));
        }
    }
    if spawn_daemon_background(&req.env) {
        if let Some(st) = read_state(&path) {
            return send_ipc(&st, req, timeout);
        }
    }
    IpcOutcome::NotSent
}

pub fn daemon_status(env: &EnvCtx) -> Value {
    match read_state(&state_path(env)) {
        Some(st) => json!({
            "running": is_alive(&st),
            "pid": st.pid,
            "port": st.port,
            "version": st.version,
        }),
        None => json!({ "running": false }),
    }
}

/// Seconds left in the running daemon's cooldown for a proxy, for `doctor`.
pub fn daemon_cooldown(env: &EnvCtx, proxy_key: &str) -> Option<f64> {
    let st = read_state(&state_path(env)).filter(is_current)?;
    let mut req = IpcRequest::control("cooldown");
    req.target_opt = Some(proxy_key.to_string());
    match send_ipc(&st, &req, Duration::from_millis(400)) {
        IpcOutcome::Done(out) => out.stdout.trim().parse().ok(),
        _ => None,
    }
}

pub fn daemon_stop(env: &EnvCtx) -> Value {
    let path = state_path(env);
    if let Some(st) = read_state(&path) {
        let _ = send_ipc(&st, &IpcRequest::control("stop"), Duration::from_millis(1000));
        remove_state_of(&path, st.pid);
    }
    json!({ "stopped": true })
}

/// Remove the state file only while it still belongs to `pid`.
fn remove_state_of(path: &Path, pid: u32) {
    if read_state(path).is_some_and(|st| st.pid == pid) {
        let _ = fs::remove_file(path);
    }
}

struct Server {
    pool: HttpPool,
    token: String,
    state_path: PathBuf,
    last_active: AtomicU64,
    in_flight: AtomicUsize,
}

impl Server {
    fn drain_and_exit(&self, wait: Duration) -> ! {
        let deadline = Instant::now() + wait;
        while self.in_flight.load(Ordering::SeqCst) > 0 && Instant::now() < deadline {
            thread::sleep(Duration::from_millis(20));
        }
        std::process::exit(0);
    }
}

/// Counts a request as running until it is dropped.
struct InFlight<'a>(&'a Server);

impl<'a> InFlight<'a> {
    fn new(s: &'a Server) -> Self {
        s.in_flight.fetch_add(1, Ordering::SeqCst);
        Self(s)
    }
}

impl Drop for InFlight<'_> {
    fn drop(&mut self) {
        self.0.last_active.store(now_epoch(), Ordering::Relaxed);
        self.0.in_flight.fetch_sub(1, Ordering::SeqCst);
    }
}

pub fn run_daemon_server(env: &EnvCtx) -> i32 {
    let Ok(listener) = TcpListener::bind("127.0.0.1:0") else {
        return 1;
    };
    let Ok(local_addr) = listener.local_addr() else {
        return 1;
    };
    let pid = std::process::id();
    let server = Arc::new(Server {
        pool: HttpPool::new(),
        token: generate_random_secret_hex(),
        state_path: state_path(env),
        last_active: AtomicU64::new(now_epoch()),
        in_flight: AtomicUsize::new(0),
    });
    let state = DaemonState {
        port: local_addr.port(),
        pid,
        token: server.token.clone(),
        version: VERSION.to_string(),
        exe_mtime: current_exe_mtime(),
    };
    let text = serde_json::to_string_pretty(&state).unwrap_or_default();
    if atomic_write_private(&server.state_path, text.as_bytes()).is_err() {
        return 1;
    }

    let idle_limit_sec = env
        .get("DKMT_DAEMON_IDLE_SEC")
        .and_then(|s| s.trim().parse::<u64>().ok())
        .unwrap_or(900);
    let watch = Arc::clone(&server);
    thread::spawn(move || loop {
        thread::sleep(Duration::from_secs(idle_limit_sec.clamp(1, 15)));
        if watch.in_flight.load(Ordering::SeqCst) > 0 {
            continue;
        }
        let idle = now_epoch().saturating_sub(watch.last_active.load(Ordering::Relaxed));
        // A daemon whose state file is gone or taken over can no longer be reached.
        let orphaned = !read_state(&watch.state_path).is_some_and(|st| st.pid == pid);
        if idle > idle_limit_sec || orphaned {
            remove_state_of(&watch.state_path, pid);
            watch.drain_and_exit(Duration::from_secs(5));
        }
    });

    for stream in listener.incoming().flatten() {
        let srv = Arc::clone(&server);
        thread::spawn(move || handle_ipc_client(stream, &srv));
    }
    EXIT_OK
}

fn handle_ipc_client(stream: TcpStream, server: &Server) {
    // Counted from the start, so an idle exit cannot race with a request still being read.
    let guard = InFlight::new(server);
    let _ = stream.set_nodelay(true);
    let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(30)));
    let mut reader = BufReader::new(stream);
    let mut token = String::new();
    let mut content_len = 0usize;
    let mut line = String::new();
    let mut header_bytes = 0usize;
    let mut first = true;
    loop {
        line.clear();
        match (&mut reader).take(8192).read_line(&mut line) {
            Ok(n) if n > 0 => header_bytes += n,
            _ => return,
        }
        let t = line.trim();
        if t.is_empty() && !first {
            break;
        }
        first = false;
        if header_bytes > 16 * 1024 {
            return;
        }
        if let Some((k, v)) = t.split_once(':') {
            if k.trim().eq_ignore_ascii_case("x-dkmt-ipc-token") {
                token = v.trim().to_string();
            } else if k.trim().eq_ignore_ascii_case("content-length") {
                content_len = v.trim().parse().unwrap_or(0);
            }
        }
    }

    let refuse = |reader: BufReader<TcpStream>, status: &str| {
        let msg = format!("HTTP/1.1 {}\r\nContent-Length: 0\r\nConnection: close\r\n\r\n", status);
        let _ = reader.into_inner().write_all(msg.as_bytes());
    };
    if !timing_safe_equal_secret(&token, &server.token) {
        return refuse(reader, "401 Unauthorized");
    }
    if content_len > MAX_IPC_BODY {
        return refuse(reader, "413 Payload Too Large");
    }
    let mut body = vec![0u8; content_len];
    if reader.read_exact(&mut body).is_err() {
        return;
    }
    let Ok(req) = serde_json::from_slice::<IpcRequest>(&body) else {
        return refuse(reader, "400 Bad Request");
    };
    drop(body);
    if req.action == "stop" {
        remove_state_of(&server.state_path, std::process::id());
        write_reply(reader, &ExecOutput::ok_out("stopped"));
        drop(guard);
        // Let running calls finish: killing them would turn their outcome into "unknown".
        server.drain_and_exit(Duration::from_secs(120));
    }
    let out = dispatch(server, &req);
    write_reply(reader, &out);
}

fn write_reply(reader: BufReader<TcpStream>, out: &ExecOutput) {
    let payload = serde_json::to_vec(out).unwrap_or_default();
    let mut buf = format!(
        "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        payload.len()
    )
    .into_bytes();
    buf.extend_from_slice(&payload);
    let mut s = reader.into_inner();
    let _ = s.write_all(&buf);
    let _ = s.flush();
}

fn dispatch(server: &Server, req: &IpcRequest) -> ExecOutput {
    let files = ConfigFiles::default();
    match req.action.as_str() {
        "ping" => ExecOutput::ok_out("pong"),
        "cooldown" => {
            let key = req.target_opt.as_deref().unwrap_or("");
            let left = cooldown_remaining(key).map(|d| d.as_secs_f64()).unwrap_or(0.0);
            ExecOutput::ok_out(format!("{:.1}", left))
        }
        "list_devices" => execute_list_devices(
            &server.pool,
            &req.env,
            &files,
            req.connect_timeout_sec,
            req.as_json,
        ),
        "call" => {
            let empty = json!({});
            execute_call(
                &server.pool,
                &req.env,
                &files,
                &CallSpec {
                    tool: req.tool_name.as_deref().unwrap_or(""),
                    args: req.raw_args.as_ref().unwrap_or(&empty),
                    target: req.target_opt.as_deref(),
                    force_transport: req.force_transport.as_deref().unwrap_or("auto"),
                    timeout_sec: req.timeout_sec,
                    connect_timeout_sec: req.connect_timeout_sec,
                    as_json: req.as_json,
                    emit_mcp_fallback: req.emit_mcp_fallback,
                },
            )
        }
        "benchmark" => execute_benchmark(
            &server.pool,
            &req.env,
            &files,
            &BenchSpec {
                target: req.target_opt.as_deref().unwrap_or(""),
                iterations: req.iterations,
                sample_path: req.sample_path.as_deref(),
                timeout_sec: req.timeout_sec,
                connect_timeout_sec: req.connect_timeout_sec,
                as_json: req.as_json,
            },
        ),
        _ => ExecOutput::err_out(2, "Unknown IPC action\n"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reply_timeout_exceeds_the_daemon_side_limits() {
        for (timeout, tool_ms) in [(10.0, 40_000), (65.0, 120_000), (1.0, 1000), (65.0, 0)] {
            let req = IpcRequest {
                action: "call".into(),
                raw_args: Some(json!({ "timeout_ms": tool_ms })),
                timeout_sec: timeout,
                connect_timeout_sec: 5.0,
                ..Default::default()
            };
            let one = effective_timeout(timeout, req.raw_args.as_ref());
            assert!(req.reply_timeout().as_secs_f64() > 3.0 * one + 16.0);
        }
    }
}
