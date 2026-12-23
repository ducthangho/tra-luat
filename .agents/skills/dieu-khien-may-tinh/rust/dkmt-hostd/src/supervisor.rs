use crate::bridge::{find_desktop_commander_entry, home_dir, local_hostname, DesktopCommanderBridge};
use crate::http_server::{run_bridge_http_server, BridgeServerConfig};
use crate::sha256::generate_random_secret_hex;
use base64::engine::general_purpose::URL_SAFE_NO_PAD;
use base64::Engine as _;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::env;
use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::TcpStream;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicBool, AtomicU32, Ordering};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct HostState {
    pub pc: String,
    pub alias: String,
    #[serde(rename = "tunnelId")]
    pub tunnel_id: String,
    pub port: u16,
    pub url: String,
    #[serde(rename = "connectToken")]
    pub connect_token: String,
    #[serde(rename = "localSecret")]
    pub local_secret: String,
    #[serde(rename = "mcpPid")]
    pub mcp_pid: u32,
    #[serde(rename = "mcpStartFileTimeUtc", default)]
    pub mcp_start_file_time_utc: i64,
    #[serde(rename = "tunnelPid")]
    pub tunnel_pid: u32,
    #[serde(rename = "tunnelStartFileTimeUtc", default)]
    pub tunnel_start_file_time_utc: i64,
    #[serde(rename = "updatedAt", default)]
    pub updated_at: String,
}

pub fn default_state_path() -> PathBuf {
    let alt = home_dir().join(".dkmt").join("dkmt-host-state.json");
    if alt.is_file() {
        return alt;
    }
    home_dir().join(".gemini").join("config").join("dkmt-host-state.json")
}

pub fn read_host_state(path: &Path) -> Option<HostState> {
    let raw = fs::read_to_string(path).ok()?;
    let clean = raw.strip_prefix('\u{feff}').unwrap_or(&raw);
    serde_json::from_str::<HostState>(clean).ok()
}

pub fn save_host_state(path: &Path, state: &HostState) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|e| format!("Failed creating state dir: {}", e))?;
    }
    let existed = path.exists();
    if !existed {
        fs::write(path, b"").map_err(|e| format!("Failed creating state file: {}", e))?;
    }
    if let Err(e) = lock_private_acl(path) {
        if !existed {
            let _ = fs::remove_file(path);
        }
        return Err(e);
    }
    let json_text = serde_json::to_string_pretty(state)
        .map_err(|e| format!("Failed serializing host state: {}", e))?;
    fs::write(path, json_text).map_err(|e| format!("Failed writing host state: {}", e))
}

#[cfg(windows)]
fn lock_private_acl(path: &Path) -> Result<(), String> {
    // Use whoami /user or icacls for current user + SYSTEM + Administrators
    let who = Command::new("whoami")
        .args(["/user", "/fo", "csv", "/nh"])
        .stdin(Stdio::null())
        .output()
        .map_err(|e| format!("whoami failed: {}", e))?;
    let who_out = String::from_utf8_lossy(&who.stdout);
    let sid = who_out
        .trim()
        .split(',')
        .nth(1)
        .map(|s| s.trim().trim_matches('"'))
        .filter(|s| s.starts_with("S-1-"))
        .ok_or_else(|| "Could not determine current user SID".to_string())?;
    let user_grant = format!("*{}:F", sid);
    let status = Command::new("icacls.exe")
        .args([
            &path.to_string_lossy().to_string(),
            "/inheritance:r",
            "/grant:r",
            &user_grant,
            "*S-1-5-18:F",
            "*S-1-5-32-544:F",
        ])
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status()
        .map_err(|e| format!("icacls failed: {}", e))?;
    if !status.success() {
        return Err("icacls returned non-zero locking state file".to_string());
    }
    Ok(())
}

#[cfg(not(windows))]
fn lock_private_acl(path: &Path) -> Result<(), String> {
    use std::os::unix::fs::PermissionsExt;
    let perms = fs::Permissions::from_mode(0o600);
    fs::set_permissions(path, perms).map_err(|e| format!("chmod 600 failed: {}", e))
}

pub fn find_devtunnel_exe() -> Result<PathBuf, String> {
    let name = if cfg!(windows) { "devtunnel.exe" } else { "devtunnel" };
    let local = home_dir().join(".local").join("bin").join(name);
    if local.is_file() {
        return Ok(local);
    }
    if let Ok(pv) = env::var("PATH") {
        let sep = if cfg!(windows) { ';' } else { ':' };
        for d in pv.split(sep) {
            if d.trim().is_empty() {
                continue;
            }
            let cand = Path::new(d).join(name);
            if cand.is_file() {
                return Ok(cand);
            }
        }
    }
    Err("devtunnel executable not found in ~/.local/bin or PATH".to_string())
}

#[cfg(windows)]
pub fn verify_microsoft_signature(exe_path: &Path) -> Result<(), String> {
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

    extern "system" {
        fn LoadLibraryA(name: *const u8) -> *mut c_void;
        fn GetProcAddress(h: *mut c_void, name: *const u8) -> *mut c_void;
    }
    type WinVerifyTrustFn =
        unsafe extern "system" fn(*mut c_void, *mut Guid, *mut WinTrustData) -> i32;

    let win_verify_trust: WinVerifyTrustFn = unsafe {
        let h = LoadLibraryA(b"wintrust.dll\0".as_ptr());
        if h.is_null() {
            return Err("Could not load wintrust.dll".to_string());
        }
        let p = GetProcAddress(h, b"WinVerifyTrust\0".as_ptr());
        if p.is_null() {
            return Err("Could not resolve WinVerifyTrust".to_string());
        }
        core::mem::transmute(p)
    };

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

#[cfg(not(windows))]
pub fn verify_microsoft_signature(exe_path: &Path) -> Result<(), String> {
    if !exe_path.is_file() {
        return Err(format!("devtunnel executable missing: {}", exe_path.display()));
    }
    Ok(())
}

pub fn mask_tunnel_host(url: &str) -> String {
    let s = url.trim();
    let Some((_, rest)) = s.split_once("://") else {
        return String::new();
    };
    let host = rest.split('/').next().unwrap_or("");
    if host.len() <= 12 {
        return "***".to_string();
    }
    format!("{}***{}", &host[..4], &host[host.len() - 16..])
}

pub fn probe_local_health(port: u16, secret: &str) -> Option<Value> {
    let addr = format!("127.0.0.1:{}", port).parse().ok()?;
    let mut stream = TcpStream::connect_timeout(&addr, Duration::from_millis(1200)).ok()?;
    let _ = stream.set_read_timeout(Some(Duration::from_millis(2000)));
    let _ = stream.set_write_timeout(Some(Duration::from_millis(1000)));
    let mut req = format!(
        "GET /health HTTP/1.1\r\nHost: 127.0.0.1:{}\r\nConnection: close\r\n",
        port
    );
    if !secret.is_empty() {
        req.push_str(&format!("X-DKMT-Secret: {}\r\n", secret));
    }
    req.push_str("\r\n");
    stream.write_all(req.as_bytes()).ok()?;
    stream.flush().ok()?;

    let mut rdr = BufReader::new(stream);
    let mut status_line = String::new();
    if rdr.read_line(&mut status_line).ok()? == 0 || !status_line.contains(" 200 ") {
        return None;
    }
    loop {
        let mut line = String::new();
        if rdr.read_line(&mut line).ok()? == 0 || line.trim().is_empty() {
            break;
        }
    }
    let mut body = Vec::new();
    rdr.read_to_end(&mut body).ok()?;
    let v = serde_json::from_slice::<Value>(&body).ok()?;
    if v.get("ok").and_then(|b| b.as_bool()) == Some(true) {
        Some(v)
    } else {
        None
    }
}

pub fn is_pid_alive(pid: u32) -> bool {
    if pid == 0 {
        return false;
    }
    #[cfg(windows)]
    {
        extern "system" {
            fn OpenProcess(access: u32, inherit: i32, pid: u32) -> *mut core::ffi::c_void;
            fn GetExitCodeProcess(h: *mut core::ffi::c_void, code: *mut u32) -> i32;
            fn CloseHandle(h: *mut core::ffi::c_void) -> i32;
        }
        const PROCESS_QUERY_LIMITED_INFORMATION: u32 = 0x1000;
        const STILL_ACTIVE: u32 = 259;
        unsafe {
            let h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);
            if h.is_null() {
                return false;
            }
            let mut code = 0u32;
            let ok = GetExitCodeProcess(h, &mut code);
            let _ = CloseHandle(h);
            ok != 0 && code == STILL_ACTIVE
        }
    }
    #[cfg(not(windows))]
    {
        Path::new(&format!("/proc/{}", pid)).exists()
    }
}

fn kill_pid(pid: u32) {
    if !is_pid_alive(pid) {
        return;
    }
    #[cfg(windows)]
    {
        let _ = Command::new("taskkill.exe")
            .args(["/F", "/PID", &pid.to_string()])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status();
    }
    #[cfg(not(windows))]
    {
        let _ = Command::new("kill")
            .args(["-9", &pid.to_string()])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status();
    }
}

fn jwt_remaining_secs(token: &str) -> i64 {
    let mut parts = token.split('.');
    let _ = parts.next();
    let Some(pay) = parts.next() else {
        return 0;
    };
    let Ok(bytes) = URL_SAFE_NO_PAD.decode(pay.trim_end_matches('=')) else {
        return 0;
    };
    let Ok(v) = serde_json::from_slice::<Value>(&bytes) else {
        return 0;
    };
    let Some(exp) = v.get("exp").and_then(|x| x.as_i64()) else {
        return 0;
    };
    let now = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs() as i64)
        .unwrap_or(0);
    exp - now
}

fn run_devtunnel_json(exe: &Path, args: &[&str]) -> Result<Value, String> {
    let mut cmd = Command::new(exe);
    cmd.args(args)
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x0800_0000);
    }
    let out = cmd
        .output()
        .map_err(|e| format!("Failed invoking devtunnel: {}", e))?;
    if !out.status.success() {
        return Err(format!(
            "devtunnel {:?} failed: {}",
            args,
            String::from_utf8_lossy(&out.stderr).trim()
        ));
    }
    let s = String::from_utf8_lossy(&out.stdout);
    let idx = s
        .find('{')
        .ok_or_else(|| "No JSON object in devtunnel output".to_string())?;
    let mut iter = serde_json::Deserializer::from_str(&s[idx..]).into_iter::<Value>();
    iter.next()
        .and_then(|r| r.ok())
        .ok_or_else(|| "Invalid JSON in devtunnel output".to_string())
}

fn mint_connect_token(devtunnel_exe: &Path, tid: &str) -> Result<String, String> {
    let obj = run_devtunnel_json(devtunnel_exe, &["token", tid, "--scopes", "connect", "--json"])?;
    let tok = obj
        .get("token")
        .or_else(|| obj.get("accessToken"))
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();
    if tok.is_empty() {
        return Err("Empty connect token from devtunnel token".to_string());
    }
    Ok(tok)
}

fn resolve_port_url(devtunnel_exe: &Path, tid: &str, port: u16) -> String {
    let Ok(obj) = run_devtunnel_json(devtunnel_exe, &["show", tid, "--json"]) else {
        return String::new();
    };
    let tun = obj.get("tunnel").unwrap_or(&obj);
    if let Some(ports) = tun.get("ports").and_then(|p| p.as_array()) {
        for p in ports {
            if p.get("portNumber").and_then(|n| n.as_u64()) == Some(port as u64) {
                if let Some(uri) = p.get("portUri").and_then(|u| u.as_str()) {
                    let t = uri.trim().trim_end_matches('/');
                    if !t.is_empty() {
                        return t.to_string();
                    }
                }
            }
        }
    }
    String::new()
}

fn sync_token_to_local_client_config(alias: &str, url: &str, token: &str) -> usize {
    let p = home_dir().join(".dkmt").join("dkmt-devtunnels.json");
    if !p.is_file() {
        return 0;
    }
    let Ok(raw) = fs::read_to_string(&p) else {
        return 0;
    };
    let clean = raw.strip_prefix('\u{feff}').unwrap_or(&raw);
    let Ok(mut root) = serde_json::from_str::<Value>(clean) else {
        return 0;
    };
    let mut changed = false;
    if let Some(devs) = root.get_mut("devices").and_then(|v| v.as_object_mut()) {
        for (k, v) in devs.iter_mut() {
            if let Some(obj) = v.as_object_mut() {
                let u_match = obj
                    .get("url")
                    .and_then(|x| x.as_str())
                    .is_some_and(|u| !url.is_empty() && u.trim_end_matches('/') == url.trim_end_matches('/'));
                let a_match = !alias.is_empty() && k.trim().eq_ignore_ascii_case(alias);
                if (u_match || a_match)
                    && obj.get("token").and_then(|x| x.as_str()) != Some(token)
                {
                    obj.insert("token".to_string(), Value::String(token.to_string()));
                    changed = true;
                }
            }
        }
    }
    if changed {
        if let Ok(s) = serde_json::to_string_pretty(&root) {
            let tmp = p.with_extension("tmp-hostd");
            if fs::write(&tmp, format!("{}\n", s)).is_ok() {
                let _ = fs::rename(&tmp, &p);
                return 1;
            }
            let _ = fs::remove_file(&tmp);
        }
    }
    0
}

pub fn format_status_output(state_opt: Option<&HostState>, fallback_port: u16) -> String {
    let pc = local_hostname();
    let (port, secret, mcp_pid, tun_pid, url) = match state_opt {
        Some(st) => (
            if st.port > 0 { st.port } else { fallback_port },
            st.local_secret.as_str(),
            st.mcp_pid,
            st.tunnel_pid,
            st.url.as_str(),
        ),
        None => (fallback_port, "", 0, 0, ""),
    };
    let health = probe_local_health(port, secret);
    let mcp_ready = health
        .as_ref()
        .and_then(|h| h.get("mcpReady"))
        .and_then(|v| v.as_bool())
        .unwrap_or(false);
    let engine = health
        .as_ref()
        .and_then(|h| h.get("engine"))
        .and_then(|v| v.as_str())
        .unwrap_or("node-or-offline");
    let tun_ready = is_pid_alive(tun_pid);

    serde_json::to_string(&json!({
        "PC": pc,
        "TunnelReady": tun_ready,
        "McpReady": mcp_ready,
        "Port": port,
        "TunnelHostMasked": mask_tunnel_host(url),
        "McpPid": mcp_pid,
        "TunnelPid": tun_pid,
        "Engine": engine,
    }))
    .unwrap_or_default()
}

#[cfg(windows)]
fn spawn_supervise_detached(exe: &Path, port: u16, state_path: &Path) -> Result<u32, String> {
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

    let mut app_wide: Vec<u16> = exe.as_os_str().encode_wide().collect();
    app_wide.push(0);
    let cmd_str = format!(
        "\"{}\" supervise --port {} --state-path \"{}\"",
        exe.to_string_lossy(),
        port,
        state_path.to_string_lossy()
    );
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

    // b_inherit_handles = 0 guarantees zero pipe leak to calling agent/shell!
    let ok = unsafe {
        CreateProcessW(
            app_wide.as_ptr(),
            cmd_wide.as_mut_ptr(),
            ptr::null(),
            ptr::null(),
            0,
            0x0800_0000 | 0x0000_0008 | 0x0000_0200,
            ptr::null(),
            ptr::null(),
            &si,
            &mut pi,
        )
    };
    if ok == 0 {
        return Err("CreateProcessW failed spawning dkmt-hostd supervise".to_string());
    }
    let pid = pi.dw_process_id;
    unsafe {
        if !pi.h_thread.is_null() {
            let _ = CloseHandle(pi.h_thread);
        }
        if !pi.h_process.is_null() {
            let _ = CloseHandle(pi.h_process);
        }
    }
    Ok(pid)
}

#[cfg(not(windows))]
fn spawn_supervise_detached(exe: &Path, port: u16, state_path: &Path) -> Result<u32, String> {
    let child = Command::new(exe)
        .args([
            "supervise",
            "--port",
            &port.to_string(),
            "--state-path",
            &state_path.to_string_lossy(),
        ])
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .map_err(|e| format!("spawn failed: {}", e))?;
    Ok(child.id())
}

pub fn cmd_start(
    port: u16,
    alias_arg: &str,
    tunnel_id_arg: &str,
    state_path: &Path,
) -> Result<String, String> {
    let devtunnel_exe = find_devtunnel_exe()?;
    verify_microsoft_signature(&devtunnel_exe)?;

    let mut state = read_host_state(state_path).unwrap_or_else(|| HostState {
        pc: local_hostname(),
        port,
        ..Default::default()
    });
    state.pc = local_hostname();
    if !alias_arg.trim().is_empty() {
        state.alias = alias_arg.trim().to_string();
    }
    if !tunnel_id_arg.trim().is_empty() {
        state.tunnel_id = tunnel_id_arg.trim().to_string();
    }
    if state.local_secret.trim().is_empty() {
        state.local_secret = generate_random_secret_hex();
    }
    let prev_port = state.port;
    state.port = port;

    if state.tunnel_id.trim().is_empty() {
        let created = run_devtunnel_json(&devtunnel_exe, &["create", "--json"])?;
        let tid = created
            .get("tunnel")
            .unwrap_or(&created)
            .get("tunnelId")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        if tid.is_empty() {
            return Err("Could not parse tunnelId from devtunnel create".to_string());
        }
        state.tunnel_id = tid;
        save_host_state(state_path, &state)?;
    }

    // Ensure HTTP port exists (never anonymous!)
    if run_devtunnel_json(
        &devtunnel_exe,
        &["port", "show", &state.tunnel_id, "-p", &port.to_string(), "--json"],
    )
    .is_err()
    {
        let _ = Command::new(&devtunnel_exe)
            .args([
                "port",
                "create",
                &state.tunnel_id,
                "-p",
                &port.to_string(),
                "--protocol",
                "http",
            ])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status();
    }

    // Reuse valid connectToken (>12h left) or mint fresh 24h token
    if jwt_remaining_secs(&state.connect_token) <= 43_200 {
        state.connect_token = mint_connect_token(&devtunnel_exe, &state.tunnel_id)?;
    }

    // Check if Rust dkmt-hostd supervise is already running on this port
    let health = probe_local_health(port, &state.local_secret);
    let rust_mcp_ready = health
        .as_ref()
        .is_some_and(|h| {
            h.get("mcpReady").and_then(|v| v.as_bool()) == Some(true)
                && h.get("engine").and_then(|v| v.as_str()) == Some("rust-dkmt-hostd")
        });

    if !rust_mcp_ready || prev_port != port {
        // Stop old tracked bridge (e.g. Node mcp-devtunnel-server.mjs) so Rust dkmt-hostd takes over port cleanly!
        if state.mcp_pid > 0 {
            kill_pid(state.mcp_pid);
            state.mcp_pid = 0;
            thread::sleep(Duration::from_millis(250));
        }
        save_host_state(state_path, &state)?;

        let self_exe = env::current_exe().map_err(|e| format!("current_exe failed: {}", e))?;
        let sup_pid = spawn_supervise_detached(&self_exe, port, state_path)?;
        state.mcp_pid = sup_pid;
    }

    // Wait up to 65s for MCP ready + devtunnel host alive
    let deadline = Instant::now() + Duration::from_secs(65);
    let mut ready_ok = false;
    while Instant::now() < deadline {
        if let Some(h) = probe_local_health(port, &state.local_secret) {
            if h.get("mcpReady").and_then(|v| v.as_bool()) == Some(true) {
                ready_ok = true;
                break;
            }
        }
        thread::sleep(Duration::from_millis(200));
    }
    if !ready_ok {
        return Err(format!("dkmt-hostd MCP bridge did not become ready on port {} within 65s", port));
    }

    // Reload state written by supervise (which populated tunnelPid) & ensure URL
    let mut latest = read_host_state(state_path).unwrap_or(state);
    if latest.url.is_empty() {
        for _ in 0..8 {
            let u = resolve_port_url(&devtunnel_exe, &latest.tunnel_id, port);
            if !u.is_empty() {
                latest.url = u;
                break;
            }
            thread::sleep(Duration::from_millis(500));
        }
        let _ = save_host_state(state_path, &latest);
    }
    let _ = sync_token_to_local_client_config(&latest.alias, &latest.url, &latest.connect_token);
    Ok(format_status_output(Some(&latest), port))
}

pub fn cmd_stop(state_path: &Path, fallback_port: u16) -> Result<String, String> {
    if let Some(mut st) = read_host_state(state_path) {
        if st.mcp_pid > 0 {
            kill_pid(st.mcp_pid);
        }
        if st.tunnel_pid > 0 {
            kill_pid(st.tunnel_pid);
        }
        st.mcp_pid = 0;
        st.tunnel_pid = 0;
        save_host_state(state_path, &st)?;
        return Ok(format_status_output(Some(&st), fallback_port));
    }
    Ok(format_status_output(None, fallback_port))
}

pub fn cmd_refresh_token(
    port: u16,
    alias_arg: &str,
    state_path: &Path,
    force: bool,
) -> Result<String, String> {
    let devtunnel_exe = find_devtunnel_exe()?;
    verify_microsoft_signature(&devtunnel_exe)?;
    let Some(mut st) = read_host_state(state_path) else {
        return cmd_start(port, alias_arg, "", state_path);
    };
    let use_port = if st.port > 0 { st.port } else { port };
    let health = probe_local_health(use_port, &st.local_secret);
    let mcp_ok = health
        .as_ref()
        .and_then(|h| h.get("mcpReady"))
        .and_then(|v| v.as_bool())
        .unwrap_or(false);
    let tun_ok = is_pid_alive(st.tunnel_pid);
    if !mcp_ok || !tun_ok {
        let _ = cmd_start(use_port, alias_arg, "", state_path)?;
        st = read_host_state(state_path).ok_or_else(|| "State missing after restart".to_string())?;
    }

    let mut refreshed = false;
    if force || jwt_remaining_secs(&st.connect_token) <= 43_200 {
        st.connect_token = mint_connect_token(&devtunnel_exe, &st.tunnel_id)?;
        save_host_state(state_path, &st)?;
        refreshed = true;
    }
    let synced = sync_token_to_local_client_config(&st.alias, &st.url, &st.connect_token);
    Ok(serde_json::to_string(&json!({
        "PC": local_hostname(),
        "Refreshed": refreshed,
        "SyncedClientFile": synced,
        "Port": use_port,
        "TunnelHostMasked": mask_tunnel_host(&st.url),
    }))
    .unwrap_or_default())
}

pub fn cmd_export_client_entry(
    alias_arg: &str,
    state_path: &Path,
    include_secret: bool,
) -> Result<String, String> {
    let st = read_host_state(state_path)
        .ok_or_else(|| format!("Host state not found at {}", state_path.display()))?;
    let alias = if !alias_arg.trim().is_empty() {
        alias_arg.trim().to_string()
    } else if !st.alias.is_empty() {
        st.alias.clone()
    } else {
        local_hostname()
    };
    let mut map = serde_json::Map::new();
    map.insert("alias".to_string(), Value::String(alias));
    map.insert("name".to_string(), Value::String(local_hostname()));
    map.insert("url".to_string(), Value::String(st.url));
    if include_secret {
        map.insert("token".to_string(), Value::String(st.connect_token));
        if !st.local_secret.is_empty() {
            map.insert("localSecret".to_string(), Value::String(st.local_secret));
        }
    }
    serde_json::to_string_pretty(&Value::Object(map)).map_err(|e| e.to_string())
}

/// All-in-one persistent daemon: runs HTTP<->Stdio MCP bridge in-process + supervises devtunnel.exe + auto-rotates 24h token!
pub fn run_supervise_daemon(port: u16, state_path: &Path, dc_entry_override: &str) -> Result<(), String> {
    let devtunnel_exe = find_devtunnel_exe()?;
    verify_microsoft_signature(&devtunnel_exe)?;

    let st_init = read_host_state(state_path)
        .ok_or_else(|| format!("Host state missing at {}", state_path.display()))?;
    let use_port = if port > 0 { port } else { st_init.port };
    let secret = st_init.local_secret.clone();
    let tid = st_init.tunnel_id.clone();
    let state_mutex = Arc::new(Mutex::new(st_init));

    // Update mcpPid to our own PID immediately
    {
        let mut guard = state_mutex.lock().unwrap();
        guard.mcp_pid = std::process::id();
        guard.port = use_port;
        let _ = save_host_state(state_path, &guard);
    }

    let stopping = Arc::new(AtomicBool::new(false));
    let active_tun_pid = Arc::new(AtomicU32::new(0));

    // Thread 1: Supervise `devtunnel host <tid>` (reuses existing process if alive, auto-restarts within 3s if it exits!)
    if !tid.is_empty() {
        let state_cl = Arc::clone(&state_mutex);
        let state_path_cl = state_path.to_path_buf();
        let dt_exe = devtunnel_exe.clone();
        let tid_cl = tid.clone();
        let stop_cl = Arc::clone(&stopping);
        let pid_cl = Arc::clone(&active_tun_pid);

        thread::spawn(move || {
            let mut owned_child: Option<Child> = None;
            loop {
                if stop_cl.load(Ordering::Relaxed) {
                    if let Some(mut c) = owned_child.take() {
                        let _ = c.kill();
                    }
                    break;
                }
                let tracked_pid = state_cl.lock().map(|g| g.tunnel_pid).unwrap_or(0);
                if tracked_pid > 0 && is_pid_alive(tracked_pid) {
                    pid_cl.store(tracked_pid, Ordering::Relaxed);
                    thread::sleep(Duration::from_secs(5));
                    continue;
                }

                // Spawn fresh `devtunnel host <tid>`
                let mut cmd = Command::new(&dt_exe);
                cmd.args(["host", &tid_cl])
                    .stdin(Stdio::null())
                    .stdout(Stdio::null())
                    .stderr(Stdio::null());
                #[cfg(windows)]
                {
                    use std::os::windows::process::CommandExt;
                    cmd.creation_flags(0x0800_0000);
                }
                match cmd.spawn() {
                    Ok(mut child) => {
                        let cpid = child.id();
                        pid_cl.store(cpid, Ordering::Relaxed);
                        if let Ok(mut guard) = state_cl.lock() {
                            guard.tunnel_pid = cpid;
                            if guard.url.is_empty() {
                                let u = resolve_port_url(&dt_exe, &tid_cl, use_port);
                                if !u.is_empty() {
                                    guard.url = u;
                                }
                            }
                            let _ = save_host_state(&state_path_cl, &guard);
                        }
                        let _ = child.wait();
                        pid_cl.store(0, Ordering::Relaxed);
                    }
                    Err(e) => {
                        eprintln!("[dkmt-hostd] Failed spawning devtunnel host: {}", e);
                    }
                }
                thread::sleep(Duration::from_secs(3));
            }
        });
    }

    // Thread 2: Auto-refresh 24h connectToken every 30 minutes when <12h remain
    if !tid.is_empty() {
        let state_cl = Arc::clone(&state_mutex);
        let state_path_cl = state_path.to_path_buf();
        let dt_exe = devtunnel_exe;
        let tid_cl = tid;
        let stop_cl = Arc::clone(&stopping);

        thread::spawn(move || loop {
            thread::sleep(Duration::from_secs(1800));
            if stop_cl.load(Ordering::Relaxed) {
                break;
            }
            let cur_tok = state_cl
                .lock()
                .map(|g| g.connect_token.clone())
                .unwrap_or_default();
            if jwt_remaining_secs(&cur_tok) <= 43_200 {
                if let Ok(new_tok) = mint_connect_token(&dt_exe, &tid_cl) {
                    if let Ok(mut guard) = state_cl.lock() {
                        guard.connect_token = new_tok.clone();
                        let _ = save_host_state(&state_path_cl, &guard);
                        let _ = sync_token_to_local_client_config(
                            &guard.alias,
                            &guard.url,
                            &new_tok,
                        );
                    }
                }
            }
        });
    }

    // Main thread: run the HTTP <-> Stdio Desktop Commander Bridge!
    let dc_entry = find_desktop_commander_entry(dc_entry_override)?;
    let secrets = if secret.is_empty() {
        Vec::new()
    } else {
        vec![secret.clone()]
    };
    let bridge = DesktopCommanderBridge::new(dc_entry, 60_000, secrets)?;
    let cfg = BridgeServerConfig {
        port: use_port,
        secret,
        allow_no_secret: false,
        max_body_bytes: 16 * 1024 * 1024,
    };
    let res = run_bridge_http_server(cfg, bridge);
    stopping.store(true, Ordering::Relaxed);
    res
}
