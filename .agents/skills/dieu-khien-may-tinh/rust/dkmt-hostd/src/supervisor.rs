//! Host lifecycle: state file, `devtunnel` process supervision, token rotation, and the `direct`
//! mode that runs only the loopback bridge behind the user's own TLS proxy.

use crate::appconfig::{normalize_allowed_host, parse_transport_mode, AppConfig, ProxyMode};
use crate::basics::{
    computer_names_match, jwt_exp, local_hostname, mask_host, now_epoch_f64, parse_basic_url,
    validate_endpoint_url, EnvCtx,
};
use crate::bridge::{find_desktop_commander_entry, DesktopCommanderBridge};
use crate::http_server::{run_bridge_http_server, BridgeServerConfig};
use crate::netroute::{choose_route, connect_tcp, port_owner, ConnectTimings, Route};
use crate::osutil::{atomic_write_private, find_executable, run_with_timeout, FileLock};
use crate::sha256::generate_random_secret_hex;
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::env;
use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::TcpStream;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::{Duration, Instant};

const TOKEN_TIMEOUT: Duration = Duration::from_secs(8);
const DEVTUNNEL_TIMEOUT: Duration = Duration::from_secs(30);
const CLOUD_PUSH_TIMEOUT: Duration = Duration::from_secs(45);
/// Rotate the 24-hour connect token once less than half of it is left.
const REFRESH_BELOW_SEC: f64 = 43_200.0;
const MIN_DIRECT_SECRET: usize = 32;
/// Host whose proxy route decides how `devtunnel host` should connect.
const RELAY_HOST: &str = "global.rel.tunnels.api.visualstudio.com";

#[derive(Clone, Serialize, Deserialize, Default)]
#[serde(default)]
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
    #[serde(rename = "mcpStartFileTimeUtc")]
    pub mcp_start_file_time_utc: i64,
    #[serde(rename = "tunnelPid")]
    pub tunnel_pid: u32,
    #[serde(rename = "tunnelStartFileTimeUtc")]
    pub tunnel_start_file_time_utc: i64,
    #[serde(rename = "transportMode", skip_serializing_if = "String::is_empty")]
    pub transport_mode: String,
    #[serde(rename = "allowedHosts", skip_serializing_if = "Vec::is_empty")]
    pub allowed_hosts: Vec<String>,
    #[serde(rename = "updatedAt")]
    pub updated_at: String,
}

impl HostState {
    fn is_direct(&self) -> bool {
        self.transport_mode.eq_ignore_ascii_case("direct")
    }
}

/// Options shared by the host subcommands. Empty means "keep the stored or configured value".
#[derive(Default)]
pub struct HostOptions {
    pub port: u16,
    pub alias: String,
    pub tunnel_id: String,
    pub transport_mode: String,
    pub public_url: String,
    pub allowed_hosts: Vec<String>,
    pub dc_entry: String,
    pub force: bool,
}

pub fn default_state_path() -> PathBuf {
    EnvCtx::current().host_state_path()
}

pub fn read_host_state(path: &Path) -> Option<HostState> {
    let raw = fs::read_to_string(path).ok()?;
    serde_json::from_str(raw.trim_start_matches('\u{feff}')).ok()
}

pub fn save_host_state(path: &Path, state: &HostState) -> Result<(), String> {
    let fail = |what: &str, e: std::io::Error| format!("Failed {} host state: {}", what, e);
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|e| fail("creating directory for", e))?;
    }
    let existed = path.exists();
    if !existed {
        // Lock the ACL while the file is still empty; the atomic write below keeps it.
        fs::write(path, b"").map_err(|e| fail("creating", e))?;
    }
    if let Err(e) = lock_private_acl(path) {
        if !existed {
            let _ = fs::remove_file(path);
        }
        return Err(e);
    }
    let text = serde_json::to_string_pretty(state).map_err(|e| e.to_string())?;
    atomic_write_private(path, text.as_bytes()).map_err(|e| fail("writing", e))
}

/// Transport mode from the command line, else the state file, else config.json.
fn pick_mode(flag: &str, state: Option<&HostState>, cfg: &AppConfig) -> Result<&'static str, String> {
    let raw = [
        flag,
        state.map(|s| s.transport_mode.as_str()).unwrap_or(""),
        cfg.host_transport_mode.as_str(),
    ]
    .into_iter()
    .find(|s| !s.trim().is_empty())
    .unwrap_or("devtunnel");
    parse_transport_mode(raw).map_err(|e| e.0)
}

fn load_config() -> Result<AppConfig, String> {
    AppConfig::load(&EnvCtx::current(), None).map_err(|e| e.0)
}

#[cfg(windows)]
fn lock_private_acl(path: &Path) -> Result<(), String> {
    grant_only_us(path, "")
}

/// Everything created below the folder inherits the same three entries.
#[cfg(windows)]
pub fn lock_private_dir(path: &Path) -> Result<(), String> {
    grant_only_us(path, "(OI)(CI)")
}

#[cfg(not(windows))]
pub fn lock_private_dir(path: &Path) -> Result<(), String> {
    use std::os::unix::fs::PermissionsExt;
    fs::set_permissions(path, fs::Permissions::from_mode(0o700)).map_err(|e| format!("chmod 700 failed: {}", e))
}

#[cfg(windows)]
fn grant_only_us(path: &Path, inherit: &str) -> Result<(), String> {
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
    let grant = |who: &str| format!("*{}:{}F", who, inherit);
    let status = Command::new("icacls.exe")
        .args([
            &path.to_string_lossy().to_string(),
            "/inheritance:r",
            "/grant:r",
            &grant(sid),
            &grant("S-1-5-18"),
            &grant("S-1-5-32-544"),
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

fn devtunnel_exe() -> Result<PathBuf, String> {
    let exe = find_executable(&EnvCtx::current().home_dir(), "devtunnel")
        .ok_or_else(|| "devtunnel executable not found in ~/.local/bin or PATH".to_string())?;
    verify_microsoft_signature(&exe)?;
    Ok(exe)
}

fn mask_tunnel_host(url: &str) -> String {
    parse_basic_url(url).map(|u| mask_host(&u.host)).unwrap_or_default()
}

pub fn probe_local_health(port: u16, secret: &str) -> Option<Value> {
    let (status, v) = ask_bridge(port, secret, "GET /health", Duration::from_millis(2500))?;
    (status == 200 && v.get("ok") == Some(&Value::Bool(true))).then_some(v)
}

/// One request to the bridge on this machine; the secret goes only to a server with our name.
fn ask_bridge(port: u16, secret: &str, route: &str, limit: Duration) -> Option<(u16, Value)> {
    port_owner(port, Duration::from_millis(2500))
        .filter(|pc| computer_names_match(pc, &local_hostname()))?;
    let addr = format!("127.0.0.1:{}", port).parse().ok()?;
    let mut stream = TcpStream::connect_timeout(&addr, Duration::from_millis(1200)).ok()?;
    let _ = stream.set_read_timeout(Some(limit));
    let _ = stream.set_write_timeout(Some(Duration::from_millis(1000)));
    let mut req = format!(
        "{} HTTP/1.1\r\nHost: 127.0.0.1:{}\r\nContent-Length: 0\r\nConnection: close\r\n",
        route, port
    );
    if !secret.is_empty() {
        req.push_str(&format!("X-DKMT-Secret: {}\r\n", secret));
    }
    req.push_str("\r\n");
    stream.write_all(req.as_bytes()).ok()?;

    let mut rdr = BufReader::new(stream);
    let mut line = String::new();
    rdr.read_line(&mut line).ok()?;
    let status = line.split_whitespace().nth(1)?.parse().ok()?;
    while !line.trim().is_empty() {
        line.clear();
        rdr.read_line(&mut line).ok()?;
    }
    let mut body = Vec::new();
    // A Windows host that exits right after its answer resets the connection.
    let _ = rdr.take(1024 * 1024).read_to_end(&mut body);
    Some((status, serde_json::from_slice(&body).unwrap_or(Value::Null)))
}

fn mcp_ready(health: Option<&Value>) -> bool {
    health.is_some_and(|h| h.get("mcpReady") == Some(&Value::Bool(true)))
}

/// Lower-case file name of a live process image, or `None` when the PID is not running.
#[cfg(windows)]
fn process_image(pid: u32) -> Option<String> {
    use core::ffi::c_void;
    extern "system" {
        fn OpenProcess(access: u32, inherit: i32, pid: u32) -> *mut c_void;
        fn GetExitCodeProcess(h: *mut c_void, code: *mut u32) -> i32;
        fn QueryFullProcessImageNameW(h: *mut c_void, flags: u32, buf: *mut u16, len: *mut u32) -> i32;
        fn CloseHandle(h: *mut c_void) -> i32;
    }
    const PROCESS_QUERY_LIMITED_INFORMATION: u32 = 0x1000;
    const STILL_ACTIVE: u32 = 259;
    if pid == 0 {
        return None;
    }
    let mut buf = [0u16; 1024];
    let mut len = buf.len() as u32;
    // SAFETY: documented kernel32 prototypes; the handle is checked and closed exactly once.
    let alive = unsafe {
        let h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);
        if h.is_null() {
            return None;
        }
        let mut code = 0u32;
        let running = GetExitCodeProcess(h, &mut code) != 0 && code == STILL_ACTIVE;
        if QueryFullProcessImageNameW(h, 0, buf.as_mut_ptr(), &mut len) == 0 {
            len = 0;
        }
        CloseHandle(h);
        running
    };
    let path = String::from_utf16_lossy(&buf[..len as usize]);
    alive.then(|| path.rsplit('\\').next().unwrap_or("").to_ascii_lowercase())
}

#[cfg(not(windows))]
fn process_image(pid: u32) -> Option<String> {
    if pid == 0 {
        return None;
    }
    let name = fs::read_to_string(format!("/proc/{}/comm", pid)).ok()?;
    Some(name.trim().to_ascii_lowercase())
}

/// A stored PID counts only while it still belongs to the expected program: Windows reuses PIDs.
fn is_ours(pid: u32, names: &[&str]) -> bool {
    process_image(pid).is_some_and(|img| {
        let stem = img.strip_suffix(".exe").unwrap_or(&img);
        names.contains(&stem)
    })
}

const BRIDGE_IMAGES: [&str; 2] = ["dkmt-hostd", "node"];
const TUNNEL_IMAGES: [&str; 1] = ["devtunnel"];

fn stop_tracked(pid: u32, names: &[&str]) {
    if pid == std::process::id() || !is_ours(pid, names) {
        return;
    }
    let mut cmd = if cfg!(windows) {
        let mut c = Command::new("taskkill.exe");
        c.args(["/F", "/PID", &pid.to_string()]);
        c
    } else {
        let mut c = Command::new("kill");
        c.args(["-9", &pid.to_string()]);
        c
    };
    let _ = run_with_timeout(&mut cmd, Duration::from_secs(10));
}

/// Let the running host finish its commands and exit by itself. Never ends it without `force`:
/// other sessions may be using this PC.
fn stop_bridge(pid: u32, port: u16, secret: &str, force: bool) -> Result<(), String> {
    if force {
        stop_tracked(pid, &BRIDGE_IMAGES);
        return Ok(());
    }
    if pid == std::process::id() || !is_ours(pid, &BRIDGE_IMAGES) {
        return Ok(());
    }
    let kept = |why: String| Err(format!("{}; the host (PID {}) keeps running, use --force to end it anyway", why, pid));
    match ask_bridge(port, secret, "POST /shutdown", Duration::from_secs(45)) {
        Some((200, _)) => {}
        Some((404, _)) => return kept("This host version cannot finish its commands first".to_string()),
        Some((status, v)) => {
            let why = v.get("error").and_then(|e| e.as_str()).unwrap_or("Refused");
            return kept(format!("{} (HTTP {}) {}", why, status, v.get("running").unwrap_or(&Value::Null)));
        }
        None => return kept(format!("No answer on port {}", port)),
    }
    let deadline = Instant::now() + Duration::from_secs(10);
    while is_ours(pid, &BRIDGE_IMAGES) {
        if Instant::now() >= deadline {
            return kept("It did not exit within 10s".to_string());
        }
        thread::sleep(Duration::from_millis(50));
    }
    Ok(())
}

fn jwt_remaining_secs(token: &str) -> f64 {
    jwt_exp(token).map(|exp| exp - now_epoch_f64()).unwrap_or(0.0)
}

fn run_devtunnel_json(exe: &Path, args: &[&str], timeout: Duration) -> Result<Value, String> {
    let action = args.first().copied().unwrap_or("");
    let out = run_with_timeout(Command::new(exe).args(args), timeout)
        .map_err(|e| format!("devtunnel {} failed: {}", action, e))?;
    if !out.success {
        return Err(format!("devtunnel {} failed: {}", action, out.stderr.trim()));
    }
    let start = out
        .stdout
        .find('{')
        .ok_or_else(|| format!("No JSON object in devtunnel {} output", action))?;
    serde_json::Deserializer::from_str(&out.stdout[start..])
        .into_iter::<Value>()
        .next()
        .and_then(|r| r.ok())
        .ok_or_else(|| format!("Invalid JSON in devtunnel {} output", action))
}

fn mint_connect_token(exe: &Path, tid: &str) -> Result<String, String> {
    let args = ["token", tid, "--scopes", "connect", "--json"];
    let obj = run_devtunnel_json(exe, &args, TOKEN_TIMEOUT)?;
    let tok = obj.get("token").or_else(|| obj.get("accessToken"));
    let tok = tok.and_then(|v| v.as_str()).unwrap_or("").trim();
    if tok.is_empty() {
        return Err("Empty connect token from devtunnel token".to_string());
    }
    Ok(tok.to_string())
}

fn resolve_port_url(exe: &Path, tid: &str, port: u16) -> String {
    let Ok(obj) = run_devtunnel_json(exe, &["show", tid, "--json"], DEVTUNNEL_TIMEOUT) else {
        return String::new();
    };
    let ports = obj.get("tunnel").unwrap_or(&obj).get("ports").and_then(|p| p.as_array());
    ports
        .into_iter()
        .flatten()
        .filter(|p| p.get("portNumber").and_then(|n| n.as_u64()) == Some(port as u64))
        .find_map(|p| p.get("portUri").and_then(|u| u.as_str()))
        .map(|u| u.trim().trim_end_matches('/').to_string())
        .unwrap_or_default()
}

/// Copy a rotated token into this machine's own client config. Returns the number of files changed.
fn sync_token_to_local_client_config(url: &str, token: &str) -> usize {
    let path = EnvCtx::current().config_dir().join("dkmt-devtunnels.json");
    let sync = || -> Option<()> {
        if url.is_empty() || !path.is_file() {
            return None;
        }
        let _lock = FileLock::acquire(&path, Duration::from_secs(3)).ok()?;
        let raw = fs::read_to_string(&path).ok()?;
        let mut root: Value = serde_json::from_str(raw.trim_start_matches('\u{feff}')).ok()?;
        let mut changed = false;
        for (_, entry) in root.get_mut("devices")?.as_object_mut()?.iter_mut() {
            // Matched by URL only: a token is useless, and misleading, on any other tunnel.
            let same = entry
                .get("url")
                .and_then(|u| u.as_str())
                .is_some_and(|u| u.trim_end_matches('/') == url.trim_end_matches('/'));
            if same && entry.get("token").and_then(|t| t.as_str()) != Some(token) {
                entry.as_object_mut()?.insert("token".to_string(), json!(token));
                changed = true;
            }
        }
        if !changed {
            return None;
        }
        let text = serde_json::to_string_pretty(&root).ok()?;
        atomic_write_private(&path, format!("{}\n", text).as_bytes()).ok()
    };
    usize::from(sync().is_some())
}

/// Best effort: publish a rotated token to the encrypted cloud bundle when this machine opted in
/// with `dkmt-cloud-creds.py push`. A failure never affects the host.
fn push_cloud_bundle(state_path: &Path) {
    let env_ctx = EnvCtx::current();
    let config_dir = env_ctx.config_dir();
    let enabled = fs::read_to_string(config_dir.join("dkmt-cloud-sync.json"))
        .ok()
        .and_then(|raw| serde_json::from_str::<Value>(raw.trim_start_matches('\u{feff}')).ok())
        .is_some_and(|v| v.get("enabled") == Some(&Value::Bool(true)));
    let script = env_ctx.skill_dir().join("scripts").join("dkmt-cloud-creds.py");
    if !enabled || !script.is_file() {
        return;
    }
    let names = if cfg!(windows) { ["python", "python3"] } else { ["python3", "python"] };
    let Some(python) = names.iter().find_map(|n| find_executable(&env_ctx.home_dir(), n)) else {
        return;
    };
    let mut cmd = Command::new(python);
    cmd.arg(script)
        .args(["push", "--quiet", "--config-dir"])
        .arg(&config_dir)
        .arg("--host-state")
        .arg(state_path);
    if !run_with_timeout(&mut cmd, CLOUD_PUSH_TIMEOUT).is_ok_and(|out| out.success) {
        eprintln!("[dkmt-hostd] Cloud credential push failed; the host keeps running");
    }
}

pub fn format_status_output(state: Option<&HostState>, fallback_port: u16) -> String {
    let empty = HostState::default();
    let st = state.unwrap_or(&empty);
    let port = if st.port > 0 { st.port } else { fallback_port };
    let health = probe_local_health(port, &st.local_secret);
    let engine = health
        .as_ref()
        .and_then(|h| h.get("engine"))
        .and_then(|v| v.as_str())
        .unwrap_or("node-or-offline");
    let direct = st.is_direct();
    json!({
        "PC": local_hostname(),
        "TransportMode": if direct { "direct" } else { "devtunnel" },
        // Direct mode has no tunnel process of its own.
        "TunnelReady": if direct { Value::Null } else { json!(is_ours(st.tunnel_pid, &TUNNEL_IMAGES)) },
        "McpReady": mcp_ready(health.as_ref()),
        "Port": port,
        "TunnelHostMasked": mask_tunnel_host(&st.url),
        "McpPid": st.mcp_pid,
        "TunnelPid": st.tunnel_pid,
        "Engine": engine,
    })
    .to_string()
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
            // CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP. Never add DETACHED_PROCESS: Windows then ignores
            // CREATE_NO_WINDOW, and every console program the host runs opens a window of its own.
            0x0800_0000 | 0x0000_0200,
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

/// Merge command line, state file and config.json, and check what the mode requires.
fn prepare_state(opts: &HostOptions, stored: Option<HostState>) -> Result<HostState, String> {
    let cfg = load_config()?;
    let mode = pick_mode(&opts.transport_mode, stored.as_ref(), &cfg)?;
    let mut st = stored.unwrap_or_default();
    if st.is_direct() != (mode == "direct") {
        // The stored address belongs to the other mode.
        st.url.clear();
    }
    st.pc = local_hostname();
    st.transport_mode = if mode == "direct" { "direct".to_string() } else { String::new() };
    if !opts.alias.trim().is_empty() {
        st.alias = opts.alias.trim().to_string();
    }
    if !opts.tunnel_id.trim().is_empty() {
        st.tunnel_id = opts.tunnel_id.trim().to_string();
    }
    if st.local_secret.trim().is_empty() {
        st.local_secret = generate_random_secret_hex();
    }
    for h in &opts.allowed_hosts {
        let h = normalize_allowed_host(h).map_err(|e| e.0)?;
        if !st.allowed_hosts.contains(&h) {
            st.allowed_hosts.push(h);
        }
    }
    if mode == "direct" {
        if st.local_secret.len() < MIN_DIRECT_SECRET {
            return Err(format!(
                "Direct mode requires a localSecret of at least {} characters",
                MIN_DIRECT_SECRET
            ));
        }
        if !opts.public_url.trim().is_empty() {
            let url = validate_endpoint_url(&opts.public_url, "public url").map_err(|e| e.0)?;
            // The proxy forwards this name in the Host header, so accept exactly it.
            if let Some(h) = parse_basic_url(&url).ok().and_then(|u| normalize_allowed_host(&u.host).ok()) {
                if !st.allowed_hosts.contains(&h) {
                    st.allowed_hosts.push(h);
                }
            }
            st.url = url;
        }
    } else if !opts.public_url.trim().is_empty() {
        return Err("--public-url is only valid with --transport-mode direct".to_string());
    }
    Ok(st)
}

pub fn cmd_start(opts: &HostOptions, state_path: &Path) -> Result<String, String> {
    let stored = read_host_state(state_path);
    let prev_token = stored.as_ref().map(|s| s.connect_token.clone()).unwrap_or_default();
    let prev_port = stored.as_ref().map(|s| s.port).unwrap_or(opts.port);
    let mut state = prepare_state(opts, stored)?;
    let port = opts.port;
    state.port = port;
    let direct = state.is_direct();

    let exe = if direct {
        None
    } else {
        let exe = devtunnel_exe()?;
        ensure_tunnel(&exe, &mut state, state_path)?;
        Some(exe)
    };

    let health = probe_local_health(port, &state.local_secret);
    let field = |k: &str| health.as_ref().and_then(|h| h.get(k)).and_then(|v| v.as_str());
    let mode = if direct { "direct" } else { "devtunnel" };
    let reusable = mcp_ready(health.as_ref())
        && field("engine") == Some("rust-dkmt-hostd")
        && field("transport") == Some(mode)
        && prev_port == port;
    if !reusable {
        // Replace the tracked bridge (Node or older Rust) so the new one can bind the port.
        stop_bridge(state.mcp_pid, prev_port, &state.local_secret, opts.force)?;
        state.mcp_pid = 0;
    }
    if direct {
        // Leaving devtunnel mode: its process must not keep this port published.
        stop_tracked(state.tunnel_pid, &TUNNEL_IMAGES);
        state.tunnel_pid = 0;
    }
    if !reusable {
        thread::sleep(Duration::from_millis(250));
        save_host_state(state_path, &state)?;
        if !opts.dc_entry.is_empty() {
            env::set_var("DKMT_DC_ENTRY", &opts.dc_entry);
        }
        let self_exe = env::current_exe().map_err(|e| format!("current_exe failed: {}", e))?;
        state.mcp_pid = spawn_supervise_detached(&self_exe, port, state_path)?;
    }

    let deadline = Instant::now() + Duration::from_secs(65);
    while !mcp_ready(probe_local_health(port, &state.local_secret).as_ref()) {
        if Instant::now() >= deadline {
            return Err(format!(
                "dkmt-hostd MCP bridge did not become ready on port {} within 65s",
                port
            ));
        }
        thread::sleep(Duration::from_millis(200));
    }

    // The supervisor may have stored the tunnel PID and URL meanwhile.
    let mut latest = read_host_state(state_path).unwrap_or(state);
    if let Some(exe) = exe {
        if latest.url.is_empty() {
            for _ in 0..8 {
                latest.url = resolve_port_url(&exe, &latest.tunnel_id, port);
                if !latest.url.is_empty() {
                    break;
                }
                thread::sleep(Duration::from_millis(500));
            }
            save_host_state(state_path, &latest)?;
        }
        sync_token_to_local_client_config(&latest.url, &latest.connect_token);
        // A start also mints a token when the stored one is running out.
        if latest.connect_token != prev_token {
            push_cloud_bundle(state_path);
        }
    }
    Ok(format_status_output(Some(&latest), port))
}

/// Create the tunnel and its HTTP port when missing, and keep a fresh connect token.
fn ensure_tunnel(exe: &Path, state: &mut HostState, state_path: &Path) -> Result<(), String> {
    if state.tunnel_id.trim().is_empty() {
        let created = run_devtunnel_json(exe, &["create", "--json"], DEVTUNNEL_TIMEOUT)?;
        let tid = created.get("tunnel").unwrap_or(&created).get("tunnelId");
        let tid = tid.and_then(|v| v.as_str()).unwrap_or("").trim();
        if tid.is_empty() {
            return Err("Could not parse tunnelId from devtunnel create".to_string());
        }
        state.tunnel_id = tid.to_string();
        save_host_state(state_path, state)?;
    }
    // Never anonymous: clients always need the connect token.
    let port = state.port.to_string();
    let tid = state.tunnel_id.clone();
    let show = ["port", "show", &tid, "-p", &port, "--json"];
    if run_devtunnel_json(exe, &show, DEVTUNNEL_TIMEOUT).is_err() {
        let mut cmd = Command::new(exe);
        cmd.args(["port", "create", &tid, "-p", &port, "--protocol", "http"]);
        let _ = run_with_timeout(&mut cmd, DEVTUNNEL_TIMEOUT);
    }
    if jwt_remaining_secs(&state.connect_token) <= REFRESH_BELOW_SEC {
        state.connect_token = mint_connect_token(exe, &tid)?;
    }
    Ok(())
}

pub fn cmd_stop(state_path: &Path, fallback_port: u16, force: bool) -> Result<String, String> {
    let Some(mut st) = read_host_state(state_path) else {
        return Ok(format_status_output(None, fallback_port));
    };
    let port = if st.port > 0 { st.port } else { fallback_port };
    stop_bridge(st.mcp_pid, port, &st.local_secret, force)?;
    stop_tracked(st.tunnel_pid, &TUNNEL_IMAGES);
    st.mcp_pid = 0;
    st.tunnel_pid = 0;
    save_host_state(state_path, &st)?;
    Ok(format_status_output(Some(&st), fallback_port))
}

pub fn cmd_refresh_token(
    opts: &HostOptions,
    state_path: &Path,
    force: bool,
) -> Result<String, String> {
    let Some(mut st) = read_host_state(state_path) else {
        return cmd_start(opts, state_path);
    };
    let port = if st.port > 0 { st.port } else { opts.port };
    let direct = pick_mode(&opts.transport_mode, Some(&st), &load_config()?)? == "direct";
    let healthy = mcp_ready(probe_local_health(port, &st.local_secret).as_ref())
        && (direct || is_ours(st.tunnel_pid, &TUNNEL_IMAGES));
    if !healthy {
        let restart = HostOptions {
            port,
            alias: opts.alias.clone(),
            transport_mode: opts.transport_mode.clone(),
            ..Default::default()
        };
        cmd_start(&restart, state_path)?;
        st = read_host_state(state_path).ok_or_else(|| "State missing after restart".to_string())?;
    }

    let mut refreshed = false;
    let mut synced = 0;
    if !direct {
        if force || jwt_remaining_secs(&st.connect_token) <= REFRESH_BELOW_SEC {
            st.connect_token = mint_connect_token(&devtunnel_exe()?, &st.tunnel_id)?;
            save_host_state(state_path, &st)?;
            refreshed = true;
        }
        synced = sync_token_to_local_client_config(&st.url, &st.connect_token);
        if refreshed {
            push_cloud_bundle(state_path);
        }
    }
    Ok(json!({
        "PC": local_hostname(),
        "TransportMode": if direct { "direct" } else { "devtunnel" },
        "Refreshed": refreshed,
        "SyncedClientFile": synced,
        "Port": port,
        "TunnelHostMasked": mask_tunnel_host(&st.url),
    })
    .to_string())
}

pub fn cmd_export_client_entry(
    alias_arg: &str,
    state_path: &Path,
    include_secret: bool,
) -> Result<String, String> {
    let st = read_host_state(state_path)
        .ok_or_else(|| format!("Host state not found at {}", state_path.display()))?;
    let alias = [alias_arg.trim(), st.alias.as_str()]
        .into_iter()
        .find(|s| !s.is_empty())
        .map(|s| s.to_string())
        .unwrap_or_else(local_hostname);
    let mut map = Map::new();
    map.insert("alias".to_string(), json!(alias));
    map.insert("name".to_string(), json!(local_hostname()));
    map.insert("url".to_string(), json!(st.url));
    if st.is_direct() {
        map.insert("transportMode".to_string(), json!("direct"));
    }
    if include_secret {
        if !st.is_direct() {
            map.insert("token".to_string(), json!(st.connect_token));
        }
        if !st.local_secret.is_empty() {
            map.insert("localSecret".to_string(), json!(st.local_secret));
        }
    }
    serde_json::to_string_pretty(&Value::Object(map)).map_err(|e| e.to_string())
}

/// Proxy decision handed to `devtunnel host`, re-evaluated because a laptop changes networks.
#[derive(Clone, PartialEq)]
enum ChildRoute {
    /// No proxy applies: leave the environment as it is.
    Inherit,
    Proxy(String),
    /// A configured proxy is dead or switched off.
    Direct,
}

fn relay_route() -> ChildRoute {
    let env_ctx = EnvCtx::current();
    let Ok(cfg) = AppConfig::load(&env_ctx, None) else {
        return ChildRoute::Inherit;
    };
    if cfg.proxy.mode == ProxyMode::Direct {
        return ChildRoute::Direct;
    }
    match choose_route(&cfg.proxy, &env_ctx, "https", RELAY_HOST, 443) {
        Ok(Route::Proxy(p)) => {
            let mut timings = ConnectTimings::default();
            // Manual mode never bypasses the proxy, so its health does not matter here.
            if p.may_go_direct
                && connect_tcp(&p.host, p.port, p.connect_timeout, &mut timings).is_err()
            {
                return ChildRoute::Direct;
            }
            ChildRoute::Proxy(p.raw_url)
        }
        _ => ChildRoute::Inherit,
    }
}

fn apply_route(cmd: &mut Command, route: &ChildRoute) {
    let keys = ["HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"];
    match route {
        ChildRoute::Inherit => {}
        ChildRoute::Proxy(url) => {
            for k in keys {
                cmd.env(k, url);
            }
        }
        ChildRoute::Direct => {
            for k in keys {
                cmd.env_remove(k);
            }
            cmd.env("NO_PROXY", "*");
        }
    }
}

/// Keep `devtunnel host` running, and restart it when its proxy route has changed for good.
fn supervise_tunnel(exe: PathBuf, tid: String, port: u16, state: Arc<Mutex<HostState>>, path: PathBuf) {
    loop {
        // Adopt a tunnel process left by an earlier supervisor instead of starting a second one.
        let tracked = state.lock().map(|g| g.tunnel_pid).unwrap_or(0);
        if is_ours(tracked, &TUNNEL_IMAGES) {
            thread::sleep(Duration::from_secs(5));
            continue;
        }

        let route = relay_route();
        let mut cmd = Command::new(&exe);
        cmd.args(["host", &tid])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null());
        apply_route(&mut cmd, &route);
        #[cfg(windows)]
        {
            use std::os::windows::process::CommandExt;
            cmd.creation_flags(0x0800_0000);
        }
        let mut child = match cmd.spawn() {
            Ok(c) => c,
            Err(e) => {
                eprintln!("[dkmt-hostd] Failed spawning devtunnel host: {}", e);
                thread::sleep(Duration::from_secs(3));
                continue;
            }
        };
        let needs_url = state.lock().map(|g| g.url.is_empty()).unwrap_or(false);
        let url = if needs_url {
            resolve_port_url(&exe, &tid, port)
        } else {
            String::new()
        };
        if let Ok(mut guard) = state.lock() {
            guard.tunnel_pid = child.id();
            if !url.is_empty() {
                guard.url = url;
            }
            let _ = save_host_state(&path, &guard);
        }

        let mut ticks = 0u32;
        let mut changed = 0u32;
        while let Ok(None) = child.try_wait() {
            thread::sleep(Duration::from_secs(1));
            ticks += 1;
            if ticks % 30 == 0 {
                changed = if relay_route() == route { 0 } else { changed + 1 };
                // Two checks in a row, so one dropped packet does not cut live sessions.
                if changed >= 2 {
                    eprintln!("[dkmt-hostd] Proxy route changed, restarting devtunnel host");
                    let _ = child.kill();
                }
            }
        }
        thread::sleep(Duration::from_secs(3));
    }
}

fn rotate_token(exe: PathBuf, tid: String, state: Arc<Mutex<HostState>>, path: PathBuf) {
    loop {
        thread::sleep(Duration::from_secs(1800));
        let token = state.lock().map(|g| g.connect_token.clone()).unwrap_or_default();
        if jwt_remaining_secs(&token) > REFRESH_BELOW_SEC {
            continue;
        }
        let Ok(fresh) = mint_connect_token(&exe, &tid) else {
            continue;
        };
        if let Ok(mut guard) = state.lock() {
            guard.connect_token = fresh;
            let _ = save_host_state(&path, &guard);
            sync_token_to_local_client_config(&guard.url, &guard.connect_token);
        }
        // Outside the lock: the upload may take a while.
        push_cloud_bundle(&path);
    }
}

/// Persistent process: the HTTP bridge, plus the tunnel and token threads in devtunnel mode.
pub fn run_supervise_daemon(opts: &HostOptions, state_path: &Path) -> Result<(), String> {
    let cfg = load_config()?;
    let stored = read_host_state(state_path);
    let direct = pick_mode(&opts.transport_mode, stored.as_ref(), &cfg)? == "direct";
    if stored.is_none() && !direct {
        return Err(format!("Host state missing at {}", state_path.display()));
    }
    let exe = if direct { None } else { Some(devtunnel_exe()?) };
    let mut st = prepare_state(opts, stored)?;
    st.port = if opts.port > 0 { opts.port } else { st.port };
    st.mcp_pid = std::process::id();
    save_host_state(state_path, &st)?;

    let port = st.port;
    let secret = st.local_secret.clone();
    let mut allowed_hosts = cfg.allowed_hosts.clone();
    allowed_hosts.extend(st.allowed_hosts.iter().cloned());
    let tid = st.tunnel_id.clone();
    if let Some(exe) = exe.filter(|_| !tid.is_empty()) {
        let state = Arc::new(Mutex::new(st));
        let (e, t, s, p) = (exe.clone(), tid.clone(), Arc::clone(&state), state_path.to_path_buf());
        thread::spawn(move || supervise_tunnel(e, t, port, s, p));
        let p = state_path.to_path_buf();
        thread::spawn(move || rotate_token(exe, tid, state, p));
    }

    let dc_entry = find_desktop_commander_entry(&opts.dc_entry)?;
    let transport = if direct { "direct" } else { "devtunnel" };
    let bridge = DesktopCommanderBridge::new(dc_entry, 60_000, vec![secret.clone()], transport)?;
    run_bridge_http_server(
        BridgeServerConfig {
            port,
            secret,
            allow_no_secret: false,
            max_body_bytes: 16 * 1024 * 1024,
            allowed_hosts,
            compression: cfg.compression,
            min_bytes: cfg.min_bytes,
        },
        bridge,
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn health_probe_sends_the_secret_only_to_a_bridge() {
        let probe = |reply: String| {
            let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
            let port = listener.local_addr().unwrap().port();
            let got = Arc::new(Mutex::new(String::new()));
            let log = Arc::clone(&got);
            thread::spawn(move || {
                for mut conn in listener.incoming().flatten() {
                    let mut buf = [0u8; 2048];
                    let n = conn.read(&mut buf).unwrap_or(0);
                    log.lock().unwrap().push_str(&String::from_utf8_lossy(&buf[..n]));
                    let _ = conn.write_all(reply.as_bytes());
                }
            });
            let health = probe_local_health(port, "the-secret");
            let sent = got.lock().unwrap().contains("the-secret");
            (health.is_some(), sent)
        };
        let answer = |name: &str| {
            let head = "HTTP/1.1 200 OK\r\nX-DKMT-Actual-Computer: ";
            format!("{}{}\r\nContent-Length: 11\r\n\r\n{{\"ok\":true}}", head, name)
        };
        assert_eq!(probe(answer(&local_hostname())), (true, true));
        assert_eq!(probe(answer("SOMEONE-ELSE")), (false, false));
        assert_eq!(probe("HTTP/1.1 200 OK\r\n\r\n{\"ok\":true}".to_string()), (false, false));
    }

    #[test]
    fn cloud_push_runs_only_when_enabled() {
        let dir = env::temp_dir().join(format!("dkmt-push-{}", std::process::id()));
        fs::create_dir_all(dir.join("scripts")).unwrap();
        let stub = "import pathlib, sys\npathlib.Path(__file__).with_name('ran').write_text(' '.join(sys.argv[1:]))\n";
        fs::write(dir.join("scripts").join("dkmt-cloud-creds.py"), stub).unwrap();
        env::set_var("DKMT_CONFIG_DIR", &dir);
        env::set_var("DKMT_SKILL_DIR", &dir);
        let state = dir.join("host state.json");
        let ran = || fs::read_to_string(dir.join("scripts").join("ran")).ok();

        push_cloud_bundle(&state);
        assert!(ran().is_none());
        fs::write(dir.join("dkmt-cloud-sync.json"), r#"{"version":1,"enabled":false}"#).unwrap();
        push_cloud_bundle(&state);
        assert!(ran().is_none());
        fs::write(dir.join("dkmt-cloud-sync.json"), r#"{"version":1,"enabled":true}"#).unwrap();
        push_cloud_bundle(&state);
        let want = format!("push --quiet --config-dir {} --host-state {}", dir.display(), state.display());
        assert_eq!(ran().as_deref(), Some(want.as_str()));

        env::remove_var("DKMT_CONFIG_DIR");
        env::remove_var("DKMT_SKILL_DIR");
        fs::remove_dir_all(&dir).unwrap();
    }
}
