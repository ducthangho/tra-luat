use crate::config::{home_dir, EXIT_OK};
use crate::http_pool::HttpPool;
use crate::router::{execute_benchmark, execute_call, execute_list_devices, ExecOutput};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::env;
use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::thread;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const DAEMON_VERSION: &str = "4.1.0";

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DaemonState {
    pub port: u16,
    pub pid: u32,
    pub token: String,
    pub version: String,
    pub exe_mtime: u64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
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
    pub iterations: Option<usize>,
    pub sample_path: Option<String>,
}

pub fn daemon_state_path() -> PathBuf {
    home_dir().join(".dkmt").join("dkmt-router-daemon.json")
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

fn generate_ipc_token() -> String {
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let pid = std::process::id();
    // Mix OS CSPRNG via std HashMap RandomState seeds (uses OS getrandom/BCryptGenRandom!)
    use std::collections::hash_map::RandomState;
    use std::hash::{BuildHasher, Hasher};
    let mut out = String::with_capacity(64);
    for i in 0..4u64 {
        let rs = RandomState::new();
        let mut h = rs.build_hasher();
        h.write_u128(nanos);
        h.write_u32(pid);
        h.write_u64(i);
        out.push_str(&format!("{:016x}", h.finish()));
    }
    out
}

pub fn can_use_daemon(devices_file: Option<&str>, tunnels_file: Option<&str>, no_daemon: bool) -> bool {
    if no_daemon {
        return false;
    }
    if env::var("DKMT_NO_DAEMON").ok().as_deref() == Some("1") {
        return false;
    }
    if devices_file.is_some() || tunnels_file.is_some() {
        return false;
    }
    if env::var("DKMT_DEVICES_JSON").is_ok() || env::var("DKMT_TUNNELS_JSON").is_ok() {
        return false;
    }
    if env::var("DKMT_DISABLE_TOKEN_AUTOREFRESH").ok().as_deref() == Some("1") {
        return false;
    }
    for (k, _) in env::vars() {
        if k.starts_with("DKMT_")
            && (k.ends_with("_URL")
                || k.ends_with("_TOKEN")
                || k.ends_with("_SECRET")
                || k.ends_with("_NAME"))
        {
            return false;
        }
    }
    true
}

fn read_daemon_state() -> Option<DaemonState> {
    let p = daemon_state_path();
    let txt = fs::read_to_string(p).ok()?;
    serde_json::from_str::<DaemonState>(&txt).ok()
}

fn send_ipc(state: &DaemonState, req: &IpcRequest, timeout: Duration) -> Option<ExecOutput> {
    let addr = format!("127.0.0.1:{}", state.port);
    let sock_addr = addr.parse().ok()?;
    let mut stream = TcpStream::connect_timeout(&sock_addr, Duration::from_millis(250)).ok()?;
    let _ = stream.set_nodelay(true);
    let _ = stream.set_read_timeout(Some(timeout));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(3)));

    let body = serde_json::to_vec(req).ok()?;
    let hdr = format!(
        "POST /ipc HTTP/1.1\r\nHost: 127.0.0.1:{}\r\nX-DKMT-IPC-Token: {}\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        state.port,
        state.token,
        body.len()
    );
    stream.write_all(hdr.as_bytes()).ok()?;
    stream.write_all(&body).ok()?;
    stream.flush().ok()?;

    let mut reader = BufReader::new(stream);
    let mut status_line = String::new();
    if reader.read_line(&mut status_line).ok()? == 0 {
        return None;
    }
    if !status_line.contains(" 200 ") {
        return None;
    }
    let mut cl = 0usize;
    loop {
        let mut line = String::new();
        if reader.read_line(&mut line).ok()? == 0 {
            return None;
        }
        let t = line.trim();
        if t.is_empty() {
            break;
        }
        if let Some((k, v)) = t.split_once(':') {
            if k.trim().eq_ignore_ascii_case("content-length") {
                cl = v.trim().parse::<usize>().unwrap_or(0);
            }
        }
    }
    let mut resp_body = vec![0u8; cl];
    reader.read_exact(&mut resp_body).ok()?;
    serde_json::from_slice::<ExecOutput>(&resp_body).ok()
}

#[cfg(windows)]
fn spawn_detached_no_inherit(exe: &std::path::Path) -> bool {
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

    const DETACHED_PROCESS: u32 = 0x0000_0008;
    const CREATE_NEW_PROCESS_GROUP: u32 = 0x0000_0200;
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
            CREATE_NO_WINDOW | DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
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

pub fn spawn_daemon_background() -> bool {
    let Ok(exe) = env::current_exe() else {
        return false;
    };

    #[cfg(windows)]
    {
        if !spawn_detached_no_inherit(&exe) {
            return false;
        }
    }

    #[cfg(not(windows))]
    {
        let mut cmd = Command::new(&exe);
        cmd.args(["daemon", "serve"])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null());
        if cmd.spawn().is_err() {
            return false;
        }
    }

    let deadline = std::time::Instant::now() + Duration::from_millis(1200);
    let expected_mtime = current_exe_mtime();
    while std::time::Instant::now() < deadline {
        if let Some(st) = read_daemon_state() {
            if st.version == DAEMON_VERSION && st.exe_mtime == expected_mtime {
                let ping = IpcRequest {
                    action: "ping".to_string(),
                    tool_name: None,
                    raw_args: None,
                    target_opt: None,
                    force_transport: None,
                    timeout_sec: 1.0,
                    connect_timeout_sec: 1.0,
                    as_json: true,
                    emit_mcp_fallback: false,
                    iterations: None,
                    sample_path: None,
                };
                if send_ipc(&st, &ping, Duration::from_millis(400)).is_some() {
                    return true;
                }
            }
        }
        thread::sleep(Duration::from_millis(20));
    }
    false
}

pub fn try_execute_via_daemon(req: &IpcRequest) -> Option<ExecOutput> {
    let total_wait = Duration::from_secs_f64((req.timeout_sec + 20.0).max(15.0));
    let expected_mtime = current_exe_mtime();

    if let Some(st) = read_daemon_state() {
        if st.version == DAEMON_VERSION && st.exe_mtime == expected_mtime {
            if let Some(out) = send_ipc(&st, req, total_wait) {
                return Some(out);
            }
        } else {
            // Stop outdated daemon before spawning upgraded binary
            let stop_req = IpcRequest {
                action: "stop".to_string(),
                tool_name: None,
                raw_args: None,
                target_opt: None,
                force_transport: None,
                timeout_sec: 1.0,
                connect_timeout_sec: 1.0,
                as_json: true,
                emit_mcp_fallback: false,
                iterations: None,
                sample_path: None,
            };
            let _ = send_ipc(&st, &stop_req, Duration::from_millis(300));
        }
    }

    if spawn_daemon_background() {
        if let Some(st) = read_daemon_state() {
            return send_ipc(&st, req, total_wait);
        }
    }
    None
}

pub fn daemon_status_json() -> String {
    if let Some(st) = read_daemon_state() {
        let ping = IpcRequest {
            action: "ping".to_string(),
            tool_name: None,
            raw_args: None,
            target_opt: None,
            force_transport: None,
            timeout_sec: 1.0,
            connect_timeout_sec: 1.0,
            as_json: true,
            emit_mcp_fallback: false,
            iterations: None,
            sample_path: None,
        };
        let alive = send_ipc(&st, &ping, Duration::from_millis(400)).is_some();
        return serde_json::to_string_pretty(&json!({
            "running": alive,
            "pid": st.pid,
            "port": st.port,
            "version": st.version,
        }))
        .unwrap_or_default();
    }
    serde_json::to_string_pretty(&json!({ "running": false })).unwrap_or_default()
}

pub fn daemon_stop() -> String {
    if let Some(st) = read_daemon_state() {
        let stop_req = IpcRequest {
            action: "stop".to_string(),
            tool_name: None,
            raw_args: None,
            target_opt: None,
            force_transport: None,
            timeout_sec: 1.0,
            connect_timeout_sec: 1.0,
            as_json: true,
            emit_mcp_fallback: false,
            iterations: None,
            sample_path: None,
        };
        let _ = send_ipc(&st, &stop_req, Duration::from_millis(400));
    }
    let _ = fs::remove_file(daemon_state_path());
    serde_json::to_string_pretty(&json!({ "stopped": true })).unwrap_or_default()
}

pub fn run_daemon_server() -> i32 {
    let Ok(listener) = TcpListener::bind("127.0.0.1:0") else {
        return 1;
    };
    let Ok(local_addr) = listener.local_addr() else {
        return 1;
    };
    let state_path = daemon_state_path();
    if let Some(parent) = state_path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    let token = generate_ipc_token();
    let state = DaemonState {
        port: local_addr.port(),
        pid: std::process::id(),
        token: token.clone(),
        version: DAEMON_VERSION.to_string(),
        exe_mtime: current_exe_mtime(),
    };
    let Ok(state_json) = serde_json::to_string_pretty(&state) else {
        return 1;
    };
    if fs::write(&state_path, state_json).is_err() {
        return 1;
    }

    let idle_limit_sec = env::var("DKMT_DAEMON_IDLE_SEC")
        .ok()
        .and_then(|s| s.parse::<u64>().ok())
        .unwrap_or(900);
    let last_active = Arc::new(AtomicU64::new(now_epoch()));
    let last_active_reaper = Arc::clone(&last_active);
    let state_path_reaper = state_path.clone();

    thread::spawn(move || loop {
        thread::sleep(Duration::from_secs(15));
        let last = last_active_reaper.load(Ordering::Relaxed);
        if now_epoch().saturating_sub(last) > idle_limit_sec {
            let _ = fs::remove_file(&state_path_reaper);
            std::process::exit(0);
        }
    });

    let pool = Arc::new(HttpPool::new());
    let token_arc = Arc::new(token);

    for incoming in listener.incoming() {
        let Ok(stream) = incoming else {
            continue;
        };
        last_active.store(now_epoch(), Ordering::Relaxed);
        let pool_cl = Arc::clone(&pool);
        let tok_cl = Arc::clone(&token_arc);
        let state_path_cl = state_path.clone();
        let last_cl = Arc::clone(&last_active);

        thread::spawn(move || {
            handle_ipc_client(stream, &pool_cl, &tok_cl, &state_path_cl, &last_cl);
        });
    }
    EXIT_OK
}

fn handle_ipc_client(
    stream: TcpStream,
    pool: &HttpPool,
    expected_token: &str,
    state_path: &PathBuf,
    last_active: &AtomicU64,
) {
    let _ = stream.set_nodelay(true);
    let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(10)));

    let mut reader = BufReader::new(stream);
    let mut req_line = String::new();
    if reader.read_line(&mut req_line).unwrap_or(0) == 0 {
        return;
    }
    let mut got_token = String::new();
    let mut content_len = 0usize;
    loop {
        let mut line = String::new();
        if reader.read_line(&mut line).unwrap_or(0) == 0 {
            return;
        }
        let t = line.trim();
        if t.is_empty() {
            break;
        }
        if let Some((k, v)) = t.split_once(':') {
            if k.trim().eq_ignore_ascii_case("x-dkmt-ipc-token") {
                got_token = v.trim().to_string();
            } else if k.trim().eq_ignore_ascii_case("content-length") {
                content_len = v.trim().parse::<usize>().unwrap_or(0);
            }
        }
    }

    if got_token != expected_token || content_len > 16 * 1024 * 1024 {
        let mut s = reader.into_inner();
        let _ = s.write_all(b"HTTP/1.1 401 Unauthorized\r\nContent-Length: 0\r\nConnection: close\r\n\r\n");
        return;
    }

    let mut body = vec![0u8; content_len];
    if reader.read_exact(&mut body).is_err() {
        return;
    }
    let Ok(ipc_req) = serde_json::from_slice::<IpcRequest>(&body) else {
        return;
    };

    last_active.store(now_epoch(), Ordering::Relaxed);

    let mut should_exit = false;
    let out = match ipc_req.action.as_str() {
        "ping" => ExecOutput::ok_out("pong"),
        "stop" => {
            should_exit = true;
            let _ = fs::remove_file(state_path);
            ExecOutput::ok_out("stopped")
        }
        "list_devices" => execute_list_devices(
            pool,
            None,
            None,
            ipc_req.connect_timeout_sec,
            ipc_req.as_json,
        ),
        "call" => execute_call(
            pool,
            ipc_req.tool_name.as_deref().unwrap_or(""),
            ipc_req.raw_args.as_ref().unwrap_or(&json!({})),
            ipc_req.target_opt.as_deref(),
            ipc_req.force_transport.as_deref().unwrap_or("auto"),
            ipc_req.timeout_sec,
            ipc_req.connect_timeout_sec,
            ipc_req.as_json,
            ipc_req.emit_mcp_fallback,
            None,
            None,
        ),
        "benchmark" => execute_benchmark(
            pool,
            ipc_req.target_opt.as_deref().unwrap_or(""),
            ipc_req.iterations.unwrap_or(5),
            ipc_req.sample_path.as_deref(),
            ipc_req.timeout_sec,
            ipc_req.connect_timeout_sec,
            ipc_req.as_json,
            None,
            None,
        ),
        _ => ExecOutput::err_out(2, "Unknown IPC action\n"),
    };

    let resp_bytes = serde_json::to_vec(&out).unwrap_or_default();
    let mut s = reader.into_inner();
    let hdr = format!(
        "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        resp_bytes.len()
    );
    let _ = s.write_all(hdr.as_bytes());
    let _ = s.write_all(&resp_bytes);
    let _ = s.flush();

    if should_exit {
        thread::sleep(Duration::from_millis(20));
        std::process::exit(0);
    }
}
