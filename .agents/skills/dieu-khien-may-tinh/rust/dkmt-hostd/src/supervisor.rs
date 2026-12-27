//! Host lifecycle: state file, `devtunnel` process supervision, token rotation, and the `direct`
//! mode that runs only the loopback bridge behind the user's own TLS proxy.

use crate::appconfig::{normalize_allowed_host, parse_transport_mode, AppConfig, ProxyMode};
use crate::basics::{
    computer_names_match, jwt_exp, local_hostname, mask_host, now_epoch_f64, parse_basic_url,
    validate_endpoint_url, EnvCtx,
};
use crate::bridge::{find_desktop_commander_entry, try_desktop_commander, DesktopCommanderBridge};
use crate::http_server::{serve_bridge, BridgeServerConfig, LEAVE_LIMIT};
use crate::netroute::{choose_route, connect_tcp, port_owner, usable_secret, ConnectTimings, Route};
use crate::osutil::{atomic_write_private, find_executable, locks_intact, run_with_timeout, FileLock, TimedOutput};
use crate::sha256::generate_random_secret_hex;
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::env;
use std::fs::{self, OpenOptions};
use std::io::{BufRead, BufReader, ErrorKind, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::OnceLock;
use std::thread;
use std::time::{Duration, Instant};

const TOKEN_TIMEOUT: Duration = Duration::from_secs(8);
const DEVTUNNEL_TIMEOUT: Duration = Duration::from_secs(30);
const CLOUD_PUSH_TIMEOUT: Duration = Duration::from_secs(45);
/// Rotate the 24-hour connect token once less than half of it is left.
const REFRESH_BELOW_SEC: f64 = 43_200.0;
/// Longer than the age at which FileLock steals a lock left by a killed process.
const LOCK_WAIT: Duration = Duration::from_secs(20);
#[cfg(windows)]
const ACL_TIMEOUT: Duration = Duration::from_secs(5);
/// The answer to `/shutdown` comes after up to 30s for running commands and 6s for the session list.
const SHUTDOWN_ANSWER: Duration = Duration::from_secs(45);
/// How long `bridge.close` lets Desktop Commander exit by itself.
const CLOSE_GRACE: Duration = Duration::from_secs(5);
/// From that answer to the end of the host: the two known waits, three times over, because ending
/// two processes on a busy PC has no limit of its own.
const EXIT_WAIT: Duration = Duration::from_secs(3 * (CLOSE_GRACE.as_secs() + LEAVE_LIMIT.as_secs()));
/// How long a new Desktop Commander may take before the running host is left alone.
const TRY_LIMIT: Duration = Duration::from_secs(60);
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
    /// Read from, or written to, a file. "No file" is not the same host as an empty file.
    #[serde(skip)]
    pub on_disk: bool,
}

impl HostState {
    fn is_direct(&self) -> bool {
        self.transport_mode.eq_ignore_ascii_case("direct")
    }
}

/// Options shared by the host subcommands. Empty means "keep the stored or configured value".
#[derive(Clone, Default)]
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

/// What a command that may write finds on disk. An error is neither "absent" nor a default state.
fn load_host_state(path: &Path) -> Result<Option<HostState>, String> {
    let shown = path.display();
    let raw = match fs::read_to_string(path) {
        Ok(raw) => raw,
        Err(e) if e.kind() == ErrorKind::NotFound && fs::symlink_metadata(path).is_err() => {
            return Ok(None);
        }
        Err(e) => return Err(format!("Cannot read host state {}: {}", shown, e.kind())),
    };
    // serde_json quotes the offending value, which may be a secret: report the position only.
    let raw = raw.trim_start_matches('\u{feff}');
    let read = serde_json::from_str::<HostState>(raw);
    read.map(|st| Some(HostState { on_disk: true, ..st })).map_err(|e| {
        let secret = serde_json::from_str::<Value>(raw).ok().and_then(|v| v.get("localSecret").cloned());
        if secret.is_some_and(|s| !s.is_string()) {
            return format!("The localSecret in host state {} is not a text", shown);
        }
        format!("Host state {} is damaged at line {} column {}", shown, e.line(), e.column())
    })
}

fn lock_state(path: &Path, wait: Duration) -> Result<FileLock, String> {
    FileLock::acquire(path, wait)
        .map_err(|e| format!("Cannot lock host state {}: {}", path.display(), e))
}

/// A bare file name is in the current directory, but its `parent` is empty, which is no directory.
fn state_dir(path: &Path) -> Option<&Path> {
    path.parent().map(|p| if p.as_os_str().is_empty() { Path::new(".") } else { p })
}

/// Read under the lock, so a writer replacing the file is never mistaken for a missing file.
fn read_state(io: &dyn HostIo, path: &Path) -> Result<Option<HostState>, String> {
    if !state_dir(path).is_some_and(|p| p.is_dir()) {
        return Ok(None);
    }
    let _lock = lock_state(path, io.lock_wait())?;
    load_host_state(path)
}

/// The only way to change the state file: lock, read again, edit, write, unlock.
fn update_host_state(
    io: &dyn HostIo,
    path: &Path,
    create: bool,
    edit: impl FnOnce(&mut HostState) -> Result<bool, String>,
) -> Result<HostState, String> {
    if create {
        if let Some(parent) = state_dir(path) {
            fs::create_dir_all(parent)
                .map_err(|e| format!("Cannot create {}: {}", parent.display(), e.kind()))?;
        }
    } else if !state_dir(path).is_some_and(|p| p.is_dir()) {
        return Err(format!("Host state missing at {}", path.display()));
    }
    io.prepare_acl()?;
    let _lock = lock_state(path, io.lock_wait())?;
    let mut st = match load_host_state(path)? {
        Some(st) => st,
        None if create => HostState::default(),
        None => return Err(format!("Host state missing at {}", path.display())),
    };
    if edit(&mut st)? {
        write_state(io, path, &st)?;
        st.on_disk = true;
    }
    Ok(st)
}

/// Lock the permissions of an empty sibling, fill it, then move it over the real path.
fn write_state(io: &dyn HostIo, path: &Path, st: &HostState) -> Result<(), String> {
    static SEQ: AtomicU64 = AtomicU64::new(0);
    let target = fs::canonicalize(path).unwrap_or_else(|_| path.to_path_buf());
    let mut name = target.file_name().unwrap_or_default().to_os_string();
    name.push(format!(".tmp-{}-{}", std::process::id(), SEQ.fetch_add(1, Ordering::Relaxed)));
    let tmp = target.with_file_name(name);
    let fail = |e: std::io::Error| format!("Cannot write host state {}: {}", path.display(), e.kind());
    let text = serde_json::to_string_pretty(st).map_err(|_| "Cannot encode host state".to_string())?;
    let write = || -> Result<(), String> {
        let mut opts = OpenOptions::new();
        opts.write(true).create_new(true);
        #[cfg(unix)]
        {
            use std::os::unix::fs::OpenOptionsExt;
            opts.mode(0o600);
        }
        let mut f = opts.open(&tmp).map_err(fail)?;
        io.lock_acl(&tmp)?;
        f.write_all(text.as_bytes()).and_then(|_| f.sync_all()).map_err(fail)?;
        drop(f);
        let swap = || match locks_intact(path) {
            true => fs::rename(&tmp, &target).map_err(fail),
            false => Err(format!("Lost the lock of host state {}, nothing written", path.display())),
        };
        let mut last = swap();
        for _ in 0..14 {
            if last.is_ok() || cfg!(unix) {
                break;
            }
            // Another program may hold the file open for a moment.
            thread::sleep(Duration::from_millis(30));
            last = swap();
        }
        last
    };
    let done = write();
    if done.is_err() {
        let _ = fs::remove_file(&tmp);
    }
    done
}

/// Everything that leaves this module, so tests never touch the real machine.
trait HostIo: Sync {
    fn lock_wait(&self) -> Duration {
        LOCK_WAIT
    }
    fn port_wait(&self) -> Duration {
        Duration::from_secs(5)
    }
    fn bind(&self, port: u16) -> std::io::Result<TcpListener> {
        TcpListener::bind(("127.0.0.1", port))
    }
    fn ready_wait(&self) -> Duration {
        Duration::from_secs(65)
    }
    fn pause(&self, d: Duration) {
        thread::sleep(d)
    }
    fn warn(&self, text: &str) {
        eprintln!("[dkmt-hostd] {}", text)
    }
    fn hostname(&self) -> String {
        local_hostname()
    }
    fn config(&self) -> Result<AppConfig, String> {
        load_config()
    }
    fn prepare_acl(&self) -> Result<(), String> {
        user_sid().map(|_| ())
    }
    fn lock_acl(&self, path: &Path) -> Result<(), String> {
        lock_private_acl(path)
    }
    fn devtunnel_exe(&self) -> Result<PathBuf, String> {
        devtunnel_exe()
    }
    fn devtunnel(&self, exe: &Path, args: &[&str], timeout: Duration) -> Result<TimedOutput, String> {
        run_with_timeout(Command::new(exe).args(args), timeout).map_err(|e| e.to_string())
    }
    fn dc_entry(&self, given: &str) -> Result<PathBuf, String> {
        find_desktop_commander_entry(given)
    }
    fn try_dc(&self, dc_entry: &str, secret: &str, limit: Duration) -> Result<(), String> {
        try_desktop_commander(dc_entry.into(), secret, limit)
    }
    fn route(&self) -> ChildRoute {
        relay_route()
    }
    fn open_tunnel(&self, exe: &Path, tid: &str, route: &ChildRoute) -> Result<Box<dyn TunnelChild>, String> {
        spawn_tunnel(exe, tid, route)
    }
    fn running(&self, pid: u32, names: &[&str]) -> bool {
        is_ours(pid, names)
    }
    fn kill(&self, pid: u32, names: &[&str]) {
        stop_tracked(pid, names)
    }
    fn stop_bridge(&self, pid: u32, port: u16, secret: &str, force: bool) -> Result<(), String> {
        stop_bridge(pid, port, secret, force, EXIT_WAIT)
    }
    fn health(&self, port: u16, secret: &str) -> Option<Value> {
        probe_local_health(port, secret)
    }
    fn spawn_bridge(&self, port: u16, path: &Path, dc_entry: &str) -> Result<u32, String> {
        if !dc_entry.is_empty() {
            env::set_var("DKMT_DC_ENTRY", dc_entry);
        }
        let exe = env::current_exe().map_err(|e| format!("current_exe failed: {}", e))?;
        spawn_supervise_detached(&exe, port, path)
    }
    fn sync_client(&self, url: &str, token: &str) -> usize {
        sync_token_to_local_client_config(url, token)
    }
    fn push(&self, path: &Path) {
        push_cloud_bundle(path)
    }
}

struct RealIo;
impl HostIo for RealIo {}

trait TunnelChild {
    fn id(&self) -> u32;
    fn alive(&mut self) -> bool;
    fn kill(&mut self);
}

impl TunnelChild for std::process::Child {
    fn id(&self) -> u32 {
        std::process::Child::id(self)
    }
    fn alive(&mut self) -> bool {
        matches!(self.try_wait(), Ok(None))
    }
    fn kill(&mut self) {
        let _ = std::process::Child::kill(self);
        let _ = self.wait();
    }
}

/// Which host the file describes. A command remembers the setup it last read or wrote, and compares
/// all of it before each write, kill and start: a difference means another command took over.
#[derive(Clone, PartialEq)]
struct Setup {
    on_disk: bool,
    direct: bool,
    tunnel_id: String,
    port: u16,
}

impl Setup {
    fn of(st: &HostState) -> Self {
        Setup { on_disk: st.on_disk, direct: st.is_direct(), tunnel_id: st.tunnel_id.clone(), port: st.port }
    }
    fn check(&self, st: &HostState) -> Result<(), String> {
        if *self == Setup::of(st) {
            return Ok(());
        }
        Err("Another command changed the tunnel, port or transport mode; run this command again".to_string())
    }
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

/// SID of the current user, asked once per process and never while holding the lock.
#[cfg(windows)]
fn user_sid() -> Result<&'static str, String> {
    static SID: OnceLock<String> = OnceLock::new();
    if let Some(sid) = SID.get() {
        return Ok(sid);
    }
    let mut cmd = Command::new("whoami");
    cmd.args(["/user", "/fo", "csv", "/nh"]);
    let who = run_with_timeout(&mut cmd, ACL_TIMEOUT).map_err(|e| format!("whoami failed: {}", e))?;
    let sid = who.stdout.trim().split(',').nth(1).map(|s| s.trim().trim_matches('"'));
    let sid = sid
        .filter(|s| s.starts_with("S-1-"))
        .ok_or_else(|| "Could not determine current user SID".to_string())?;
    Ok(SID.get_or_init(|| sid.to_string()))
}

#[cfg(not(windows))]
fn user_sid() -> Result<&'static str, String> {
    static NONE: OnceLock<String> = OnceLock::new();
    Ok(NONE.get_or_init(String::new))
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

/// Current user, SYSTEM and Administrators.
#[cfg(windows)]
fn grant_only_us(path: &Path, inherit: &str) -> Result<(), String> {
    let grant = |who: &str| format!("*{}:{}F", who, inherit);
    let mut cmd = Command::new("icacls.exe");
    cmd.arg(path).args(["/inheritance:r", "/grant:r", &grant(user_sid()?), &grant("S-1-5-18"), &grant("S-1-5-32-544")]);
    let out = run_with_timeout(&mut cmd, ACL_TIMEOUT).map_err(|e| format!("icacls failed: {}", e))?;
    if !out.success {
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

/// One request to the bridge on this machine; the secret goes only to a server that proves it knows it.
fn ask_bridge(port: u16, secret: &str, route: &str, limit: Duration) -> Option<(u16, Value)> {
    port_owner(port, secret, Duration::from_millis(2500))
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
        fn WaitForSingleObject(h: *mut c_void, ms: u32) -> u32;
        fn QueryFullProcessImageNameW(h: *mut c_void, flags: u32, buf: *mut u16, len: *mut u32) -> i32;
        fn CloseHandle(h: *mut c_void) -> i32;
    }
    const PROCESS_QUERY_LIMITED_INFORMATION: u32 = 0x1000;
    const SYNCHRONIZE: u32 = 0x10_0000;
    if pid == 0 {
        return None;
    }
    let mut buf = [0u16; 1024];
    let mut len = buf.len() as u32;
    // SAFETY: documented kernel32 prototypes; the handle is checked and closed exactly once.
    // The name comes first: a process that has lost it already has its exit code.
    let (named, code, wait) = unsafe {
        let mut h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, 0, pid);
        if h.is_null() {
            h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);
        }
        if h.is_null() {
            return None;
        }
        let named = QueryFullProcessImageNameW(h, 0, buf.as_mut_ptr(), &mut len) != 0;
        let mut code = 0u32;
        let code = (GetExitCodeProcess(h, &mut code) != 0).then_some(code);
        let wait = WaitForSingleObject(h, 0);
        CloseHandle(h);
        (named, code, wait)
    };
    let path = named.then(|| String::from_utf16_lossy(&buf[..len as usize]));
    image_unless_ended(wait, code, path.map(|p| p.rsplit('\\').next().unwrap_or("").to_ascii_lowercase()))
}

/// A process that is ending has an exit code, then no readable name, for some 10 ms each while its
/// files and ports are still open. It counts as running, without a name an empty one, until Windows
/// signals its end. The exit code alone decides only where waiting is not allowed.
#[cfg(any(windows, test))]
fn image_unless_ended(wait: u32, code: Option<u32>, name: Option<String>) -> Option<String> {
    const WAIT_OBJECT_0: u32 = 0;
    const WAIT_TIMEOUT: u32 = 258;
    const STILL_ACTIVE: u32 = 259;
    let runs = match wait {
        WAIT_OBJECT_0 => false,
        WAIT_TIMEOUT => true,
        _ => code == Some(STILL_ACTIVE),
    };
    let ending = code.is_some_and(|c| c != STILL_ACTIVE);
    name.or(ending.then(String::new)).filter(|_| runs)
}

#[cfg(not(windows))]
fn process_image(pid: u32) -> Option<String> {
    if pid == 0 {
        return None;
    }
    image_from_stat(&fs::read_to_string(format!("/proc/{}/stat", pid)).ok()?)
}

/// A zombie has ended: it stays listed while its parent, often another `start`, is busy.
/// `Z` alone says that of the main thread only; the last thread is gone when at most one is counted.
#[cfg(not(windows))]
fn image_from_stat(stat: &str) -> Option<String> {
    let (name, rest) = stat.split_once('(')?.1.rsplit_once(") ")?;
    let threads: u32 = rest.split(' ').nth(17)?.parse().ok()?;
    (!rest.starts_with('Z') || threads > 1).then(|| name.to_ascii_lowercase())
}

/// A stored PID counts only while it still belongs to the expected program: Windows reuses PIDs.
fn is_ours(pid: u32, names: &[&str]) -> bool {
    process_image(pid).is_some_and(|img| {
        let stem = img.strip_suffix(".exe").unwrap_or(&img);
        (cfg!(windows) && stem.is_empty()) || names.contains(&stem)
    })
}

const BAD_SECRET: &str = "The localSecret in the state file must have at least 32 characters, only visible ASCII ones";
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

fn host_stays(why: &str, pid: u32) -> String {
    format!(
        "{}; this command did not stop the host (PID {}). A shell opened through this host counts as open: from there, run this as a detached process and close the shell. --force ends the commands of every session",
        why, pid
    )
}

/// Let the running host finish its commands and exit by itself. Never ends it without `force`:
/// other sessions may be using this PC.
fn stop_bridge(pid: u32, port: u16, secret: &str, force: bool, exit_wait: Duration) -> Result<(), String> {
    if force {
        stop_tracked(pid, &BRIDGE_IMAGES);
        return Ok(());
    }
    if pid == std::process::id() || !is_ours(pid, &BRIDGE_IMAGES) {
        return Ok(());
    }
    let kept = |why: String| Err(host_stays(&why, pid));
    match ask_bridge(port, secret, "POST /shutdown", SHUTDOWN_ANSWER) {
        Some((200, _)) => {}
        Some((404, _)) => return kept("This host version cannot finish its commands first".to_string()),
        Some((status, v)) => {
            let why = v.get("error").and_then(|e| e.as_str()).unwrap_or("Refused");
            return kept(format!("{} (HTTP {}) {}", why, status, v.get("running").unwrap_or(&Value::Null)));
        }
        None if !usable_secret(secret) => return kept(BAD_SECRET.to_string()),
        None => return kept(format!("No answer on port {} from a host that knows the secret; a host of an older version cannot show that", port)),
    }
    let deadline = Instant::now() + exit_wait;
    while is_ours(pid, &BRIDGE_IMAGES) {
        if Instant::now() >= deadline {
            return Err(format!(
                "The host (PID {}) agreed to stop but is still ending after {}s. It runs no command any more: run this command again, or with --force",
                pid,
                exit_wait.as_secs()
            ));
        }
        thread::sleep(Duration::from_millis(50));
    }
    Ok(())
}

fn jwt_remaining_secs(token: &str) -> f64 {
    jwt_exp(token).map(|exp| exp - now_epoch_f64()).unwrap_or(0.0)
}

fn run_devtunnel_json(io: &dyn HostIo, exe: &Path, args: &[&str], timeout: Duration) -> Result<Value, String> {
    let action = args.first().copied().unwrap_or("");
    let out = io
        .devtunnel(exe, args, timeout)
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

fn mint_connect_token(io: &dyn HostIo, exe: &Path, tid: &str) -> Result<String, String> {
    let args = ["token", tid, "--scopes", "connect", "--json"];
    let obj = run_devtunnel_json(io, exe, &args, TOKEN_TIMEOUT)?;
    let tok = obj.get("token").or_else(|| obj.get("accessToken"));
    let tok = tok.and_then(|v| v.as_str()).unwrap_or("").trim();
    if tok.is_empty() {
        return Err("Empty connect token from devtunnel token".to_string());
    }
    Ok(tok.to_string())
}

fn resolve_port_url(io: &dyn HostIo, exe: &Path, tid: &str, port: u16) -> String {
    let Ok(obj) = run_devtunnel_json(io, exe, &["show", tid, "--json"], DEVTUNNEL_TIMEOUT) else {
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
    status_json(&RealIo, state, fallback_port)
}

fn status_json(io: &dyn HostIo, state: Option<&HostState>, fallback_port: u16) -> String {
    let empty = HostState::default();
    let st = state.unwrap_or(&empty);
    let port = if st.port > 0 { st.port } else { fallback_port };
    let health = io.health(port, &st.local_secret);
    let engine = health
        .as_ref()
        .and_then(|h| h.get("engine"))
        .and_then(|v| v.as_str())
        .unwrap_or("node-or-offline");
    let direct = st.is_direct();
    json!({
        "PC": io.hostname(),
        "TransportMode": if direct { "direct" } else { "devtunnel" },
        // Direct mode has no tunnel process of its own.
        "TunnelReady": if direct { Value::Null } else { json!(io.running(st.tunnel_pid, &TUNNEL_IMAGES)) },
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

/// Merge the command line into the state read from disk, and check what the mode requires.
/// Changing the tunnel, port or mode drops the token and address that belonged to the old ones.
fn prepare_state(
    io: &dyn HostIo,
    opts: &HostOptions,
    mode: &str,
    fresh_secret: &str,
    st: &mut HostState,
) -> Result<(), String> {
    let old = st.clone();
    let direct = mode == "direct";
    st.pc = io.hostname();
    st.transport_mode = if direct { "direct".to_string() } else { String::new() };
    st.port = opts.port;
    if !opts.alias.trim().is_empty() {
        st.alias = opts.alias.trim().to_string();
    }
    if !opts.tunnel_id.trim().is_empty() {
        st.tunnel_id = opts.tunnel_id.trim().to_string();
    }
    if st.local_secret.trim().is_empty() {
        st.local_secret = fresh_secret.to_string();
    }
    if old.tunnel_id != st.tunnel_id {
        st.connect_token.clear();
    }
    // In direct mode the address is the user's own, whatever the tunnel and port are.
    if Setup::of(&old) != Setup::of(st) && !(direct && old.is_direct()) {
        st.url.clear();
    }
    for h in &opts.allowed_hosts {
        let h = normalize_allowed_host(h).map_err(|e| e.0)?;
        if !st.allowed_hosts.contains(&h) {
            st.allowed_hosts.push(h);
        }
    }
    if !usable_secret(&st.local_secret) {
        return Err(BAD_SECRET.to_string());
    }
    if direct {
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
    Ok(())
}

fn bridge_runs(io: &dyn HostIo, pid: u32) -> bool {
    pid != std::process::id() && io.running(pid, &BRIDGE_IMAGES)
}

/// The processes in the file still serve the old setup, so no other one may be written over it.
fn refuse_running(io: &dyn HostIo, old: &HostState, new: &HostState) -> Result<(), String> {
    let changed = Setup::of(old) != Setup::of(new);
    let needs_tunnel = !new.is_direct() && new.tunnel_id.is_empty();
    let runs = io.running(old.tunnel_pid, &TUNNEL_IMAGES) || bridge_runs(io, old.mcp_pid);
    if runs && (changed || needs_tunnel) {
        return Err(format!(
            "The host still runs (port {}, bridge PID {}, tunnel PID {}), so its tunnel, port and transport mode stay; run `dkmt host stop` first",
            old.port, old.mcp_pid, old.tunnel_pid
        ));
    }
    Ok(())
}

/// What `start` does under the lock before it writes a setup.
fn prepare_write(
    io: &dyn HostIo,
    opts: &HostOptions,
    mode: &str,
    fresh_secret: &str,
    st: &mut HostState,
) -> Result<(), String> {
    let old = st.clone();
    prepare_state(io, opts, mode, fresh_secret, st)?;
    refuse_running(io, &old, st)
}

pub fn cmd_start(opts: &HostOptions, state_path: &Path) -> Result<String, String> {
    start(&RealIo, opts, state_path, None).map(|st| status_json(&RealIo, Some(&st), st.port))
}

/// `known` is the setup a caller already relied on. Returns the state that is on disk at the end.
fn start(io: &dyn HostIo, opts: &HostOptions, path: &Path, known: Option<&Setup>) -> Result<HostState, String> {
    let stored = read_state(io, path)?;
    let before = stored.clone().unwrap_or_default();
    known.map_or(Ok(()), |k| k.check(&before))?;
    let mode = pick_mode(&opts.transport_mode, stored.as_ref(), &io.config()?)?;
    let first = Setup::of(&before);
    let mut setup = first.clone();
    let secret = generate_random_secret_hex();
    let mut plan = before.clone();
    prepare_state(io, opts, mode, &secret, &mut plan)?;

    let (mut exe, mut fresh, mut opts) = (None, None, opts.clone());
    let direct = mode == "direct";
    if !direct {
        let e = io.devtunnel_exe()?;
        if plan.tunnel_id.is_empty() {
            refuse_running(io, &before, &plan)?;
            opts.tunnel_id = create_tunnel(io, &e)?;
            let made = update_host_state(io, path, true, |st| {
                setup.check(st)?;
                prepare_write(io, &opts, mode, &secret, st)?;
                Ok(true)
            });
            if made.is_err() {
                io.warn(&format!("The new tunnel {} was not stored and is left unused", opts.tunnel_id));
            }
            plan = made?;
            setup = Setup::of(&plan);
        }
        ensure_port(io, &e, &plan.tunnel_id, plan.port);
        if jwt_remaining_secs(&plan.connect_token) <= REFRESH_BELOW_SEC {
            fresh = Some(mint_connect_token(io, &e, &plan.tunnel_id)?);
        }
        exe = Some(e);
    }

    let port = plan.port;
    let health = io.health(port, &plan.local_secret);
    let field = |k: &str| health.as_ref().and_then(|h| h.get(k)).and_then(|v| v.as_str());
    let reusable = mcp_ready(health.as_ref())
        && field("engine") == Some("rust-dkmt-hostd")
        && field("transport") == Some(mode)
        && first == Setup::of(&plan);
    // Stop first, write later: a host that keeps running keeps its file and its tunnel.
    let (mut bridge, mut tunnel) = (0, 0);
    if !reusable {
        // A new bridge must run before the old one ends, `force` or not. It takes up to a minute: read the file after it.
        let tried = bridge_runs(io, before.mcp_pid);
        let stays = |why: String| format!("{}; the host (PID {}) keeps running", why, before.mcp_pid);
        match io.dc_entry(&opts.dc_entry) {
            // The new bridge gets the very package that was tried.
            Ok(p) => opts.dc_entry = p.to_string_lossy().into_owned(),
            Err(e) if tried => return Err(stays(e)),
            Err(_) => {}
        }
        if tried {
            io.try_dc(&opts.dc_entry, &before.local_secret, TRY_LIMIT).map_err(stays)?;
        }
        let now = read_state(io, path)?.unwrap_or_default();
        setup.check(&now)?;
        if !tried && bridge_runs(io, now.mcp_pid) {
            return Err(format!("Another command has just started a host (PID {}); run this command again", now.mcp_pid));
        }
        let old_port = if now.port > 0 { now.port } else { port };
        io.stop_bridge(now.mcp_pid, old_port, &now.local_secret, opts.force)?;
        bridge = now.mcp_pid;
    }
    if direct || first != Setup::of(&plan) {
        // The old tunnel process would publish the old port, or be adopted for the new tunnel.
        let now = read_state(io, path)?.unwrap_or_default();
        setup.check(&now)?;
        io.kill(now.tunnel_pid, &TUNNEL_IMAGES);
        tunnel = now.tunnel_pid;
    }
    let mut looks = 0;
    while bridge_runs(io, bridge) || io.running(tunnel, &TUNNEL_IMAGES) {
        if looks == 50 {
            return Err(format!("The old host did not end (bridge PID {}, tunnel PID {})", bridge, tunnel));
        }
        looks += 1;
        io.pause(Duration::from_millis(100));
    }
    let mut stored_token = false;
    let state = update_host_state(io, path, true, |st| {
        setup.check(st)?;
        prepare_write(io, &opts, mode, &secret, st)?;
        stored_token = fresh.is_some_and(|t| put_token(st, &plan, &t));
        // Keep a process that somebody else recorded meanwhile.
        if st.mcp_pid == bridge {
            st.mcp_pid = 0;
        }
        if st.tunnel_pid == tunnel {
            st.tunnel_pid = 0;
        }
        Ok(true)
    })?;
    setup = Setup::of(&state);
    if !reusable {
        io.spawn_bridge(port, path, &opts.dc_entry)?;
    }

    let deadline = Instant::now() + io.ready_wait();
    while !mcp_ready(io.health(port, &state.local_secret).as_ref()) {
        if Instant::now() >= deadline {
            return Err(format!(
                "dkmt-hostd MCP bridge did not become ready on port {} within {}s",
                port,
                io.ready_wait().as_secs()
            ));
        }
        io.pause(Duration::from_millis(200));
    }

    let mut latest = read_state(io, path)?.unwrap_or_default();
    setup.check(&latest)?;
    if let Some(exe) = exe {
        for _ in 0..8 {
            if !latest.url.is_empty() {
                break;
            }
            let url = resolve_port_url(io, &exe, &setup.tunnel_id, port);
            latest = store_url(io, path, &setup, &url)?;
            if url.is_empty() {
                io.pause(Duration::from_millis(500));
            }
        }
        sync_client(io, &latest);
        if stored_token {
            io.push(path);
        }
    }
    Ok(latest)
}

fn store_url(io: &dyn HostIo, path: &Path, setup: &Setup, url: &str) -> Result<HostState, String> {
    update_host_state(io, path, false, |st| {
        setup.check(st)?;
        let write = !url.is_empty() && st.url.is_empty();
        if write {
            st.url = url.to_string();
        }
        Ok(write)
    })
}

/// The one rule for a token minted after `seen`: keep a token stored meanwhile for the same tunnel.
/// `start` compares after `prepare_state`, which empties both sides when the tunnel changes.
fn put_token(st: &mut HostState, seen: &HostState, fresh: &str) -> bool {
    let write = st.connect_token == seen.connect_token;
    if write {
        st.connect_token = fresh.to_string();
    }
    write
}

fn store_token(io: &dyn HostIo, path: &Path, seen: &HostState, fresh: &str) -> Result<(HostState, bool), String> {
    let mut written = false;
    let st = update_host_state(io, path, false, |st| {
        Setup::of(seen).check(st)?;
        written = put_token(st, seen, fresh);
        Ok(written)
    })?;
    Ok((st, written))
}

/// Never hand a devtunnel token to a direct entry, and never hand out an empty one.
fn sync_client(io: &dyn HostIo, st: &HostState) -> usize {
    if st.is_direct() || st.url.is_empty() || st.connect_token.is_empty() {
        return 0;
    }
    io.sync_client(&st.url, &st.connect_token)
}

fn create_tunnel(io: &dyn HostIo, exe: &Path) -> Result<String, String> {
    let created = run_devtunnel_json(io, exe, &["create", "--json"], DEVTUNNEL_TIMEOUT)?;
    let tid = created.get("tunnel").unwrap_or(&created).get("tunnelId");
    let tid = tid.and_then(|v| v.as_str()).unwrap_or("").trim();
    if tid.is_empty() {
        return Err("Could not parse tunnelId from devtunnel create".to_string());
    }
    Ok(tid.to_string())
}

/// Never anonymous: clients always need the connect token.
fn ensure_port(io: &dyn HostIo, exe: &Path, tid: &str, port: u16) {
    let port = port.to_string();
    let show = ["port", "show", tid, "-p", &port, "--json"];
    if run_devtunnel_json(io, exe, &show, DEVTUNNEL_TIMEOUT).is_err() {
        let create = ["port", "create", tid, "-p", &port, "--protocol", "http"];
        let _ = io.devtunnel(exe, &create, DEVTUNNEL_TIMEOUT);
    }
}

pub fn cmd_stop(state_path: &Path, fallback_port: u16, force: bool) -> Result<String, String> {
    stop(&RealIo, state_path, fallback_port, force)
}

fn stop(io: &dyn HostIo, path: &Path, fallback_port: u16, force: bool) -> Result<String, String> {
    let Some(st) = read_state(io, path)? else {
        return Ok(status_json(io, None, fallback_port));
    };
    // The bridge reopens its tunnel, so it goes first; the tunnel PID is then read again.
    let (bridge, port) = (st.mcp_pid, if st.port > 0 { st.port } else { fallback_port });
    io.stop_bridge(bridge, port, &st.local_secret, force)?;
    let forgotten = update_host_state(io, path, false, |st| {
        let same = st.mcp_pid == bridge;
        if same {
            st.mcp_pid = 0;
        }
        Ok(same)
    })?;
    let tunnel = forgotten.tunnel_pid;
    io.kill(tunnel, &TUNNEL_IMAGES);
    let st = update_host_state(io, path, false, |st| {
        let same = st.tunnel_pid == tunnel;
        if same {
            st.tunnel_pid = 0;
        }
        Ok(same)
    })?;
    Ok(status_json(io, Some(&st), fallback_port))
}

pub fn cmd_refresh_token(opts: &HostOptions, state_path: &Path, force: bool) -> Result<String, String> {
    refresh_token(&RealIo, opts, state_path, force)
}

const ONLY_START: &str = "Only `dkmt-hostd start` may change the tunnel, port or transport mode";

/// Mode of an existing host, whatever config.json says. Another mode on the command line is an error.
fn kept_mode(flag: &str, st: &HostState) -> Result<&'static str, String> {
    let stored = if st.is_direct() { "direct" } else { "devtunnel" };
    if !flag.trim().is_empty() && parse_transport_mode(flag).map_err(|e| e.0)? != stored {
        return Err(ONLY_START.to_string());
    }
    Ok(stored)
}

fn refresh_token(io: &dyn HostIo, opts: &HostOptions, path: &Path, force: bool) -> Result<String, String> {
    let Some(mut st) = read_state(io, path)? else {
        let no_file = Setup::of(&HostState::default());
        return start(io, opts, path, Some(&no_file)).map(|st| status_json(io, Some(&st), st.port));
    };
    let port = if st.port > 0 { st.port } else { opts.port };
    let mode = kept_mode(&opts.transport_mode, &st)?;
    let direct = mode == "direct";
    let healthy = mcp_ready(io.health(port, &st.local_secret).as_ref())
        && (direct || io.running(st.tunnel_pid, &TUNNEL_IMAGES));
    if !healthy {
        let restart = HostOptions {
            port,
            alias: opts.alias.clone(),
            transport_mode: mode.to_string(),
            dc_entry: opts.dc_entry.clone(),
            // Never `force`: this runs on a schedule.
            ..Default::default()
        };
        // What `start` returns, not a new read: a change made after it must still be noticed.
        st = start(io, &restart, path, Some(&Setup::of(&st)))?;
    }

    let mut refreshed = false;
    let mut synced = 0;
    if !direct {
        if force || jwt_remaining_secs(&st.connect_token) <= REFRESH_BELOW_SEC {
            let fresh = mint_connect_token(io, &io.devtunnel_exe()?, &st.tunnel_id)?;
            (st, refreshed) = store_token(io, path, &st, &fresh)?;
        } else {
            let latest = read_state(io, path)?.unwrap_or_default();
            Setup::of(&st).check(&latest)?;
            st = latest;
        }
        synced = sync_client(io, &st);
        if refreshed {
            io.push(path);
        }
    }
    Ok(json!({
        "PC": io.hostname(),
        "TransportMode": mode,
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

fn spawn_tunnel(exe: &Path, tid: &str, route: &ChildRoute) -> Result<Box<dyn TunnelChild>, String> {
    let mut cmd = Command::new(exe);
    cmd.args(["host", tid]).stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null());
    apply_route(&mut cmd, route);
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x0800_0000);
    }
    Ok(Box::new(cmd.spawn().map_err(|e| e.to_string())?))
}

/// State on disk while it still belongs to this background process, else `None`. Read without the
/// lock: this runs every few seconds, and a host that exits must not leave a lock behind.
fn current(io: &dyn HostIo, path: &Path, setup: &Setup) -> Option<HostState> {
    let read = load_host_state(path).and_then(|st| {
        let st = st.unwrap_or_default();
        setup.check(&st).map(|_| st)
    });
    read.map_err(|e| io.warn(&e)).ok()
}

/// One round of keeping `devtunnel host` running. Returns when its process ended or none was needed.
fn tunnel_round(io: &dyn HostIo, exe: &Path, setup: &Setup, path: &Path) {
    let Some(st) = current(io, path, setup) else {
        return io.pause(Duration::from_secs(5));
    };
    // Adopt a tunnel process left by an earlier supervisor instead of starting a second one.
    let seen = st.tunnel_pid;
    if io.running(seen, &TUNNEL_IMAGES) {
        return io.pause(Duration::from_secs(5));
    }
    let route = io.route();
    let mut child = match io.open_tunnel(exe, &setup.tunnel_id, &route) {
        Ok(c) => c,
        Err(e) => {
            io.warn(&format!("Failed spawning devtunnel host: {}", e));
            return io.pause(Duration::from_secs(3));
        }
    };
    let pid = child.id();
    let (mut recorded, mut ticks, mut changed) = (false, 0u32, 0u32);
    while child.alive() {
        if !recorded {
            let stored = update_host_state(io, path, false, |st| {
                let ok = setup.check(st).is_ok() && st.tunnel_pid == seen;
                if ok {
                    st.tunnel_pid = pid;
                }
                Ok(ok)
            });
            match stored {
                Ok(st) if st.tunnel_pid != pid => return child.kill(),
                Ok(st) => {
                    recorded = true;
                    if st.url.is_empty() {
                        let url = resolve_port_url(io, exe, &setup.tunnel_id, setup.port);
                        if let Err(e) = store_url(io, path, setup, &url) {
                            io.warn(&e);
                        }
                    }
                }
                Err(e) => io.warn(&format!("Tunnel PID not stored yet: {}", e)),
            }
        }
        io.pause(Duration::from_secs(1));
        ticks += 1;
        if ticks % 30 == 0 {
            changed = if io.route() == route { 0 } else { changed + 1 };
            // Two checks in a row, so one dropped packet does not cut live sessions.
            if changed >= 2 {
                io.warn("Proxy route changed, restarting devtunnel host");
                child.kill();
            }
        }
    }
    io.pause(Duration::from_secs(3));
}

fn token_round(io: &dyn HostIo, exe: &Path, setup: &Setup, path: &Path) {
    let Some(st) = current(io, path, setup) else {
        return;
    };
    if jwt_remaining_secs(&st.connect_token) > REFRESH_BELOW_SEC {
        return;
    }
    let stored = mint_connect_token(io, exe, &setup.tunnel_id).and_then(|t| store_token(io, path, &st, &t));
    match stored {
        Ok((st, true)) => {
            sync_client(io, &st);
            io.push(path);
        }
        Ok((_, false)) => {}
        Err(e) => io.warn(&format!("Token not rotated: {}", e)),
    }
}

fn hold_port(io: &dyn HostIo, port: u16) -> Result<TcpListener, String> {
    let deadline = Instant::now() + io.port_wait();
    loop {
        match io.bind(port) {
            Ok(l) => return Ok(l),
            Err(e) if Instant::now() >= deadline => {
                return Err(format!("Failed binding 127.0.0.1:{}: {}", port, e));
            }
            Err(_) => io.pause(Duration::from_millis(100)),
        }
    }
}

/// Take the port, then record this process. Nothing is written while another bridge has the port.
fn claim_host(
    io: &dyn HostIo,
    opts: &HostOptions,
    path: &Path,
) -> Result<(TcpListener, HostState, Option<PathBuf>, PathBuf), String> {
    let stored = read_state(io, path)?;
    let mode = match &stored {
        Some(st) => kept_mode(&opts.transport_mode, st)?,
        None => pick_mode(&opts.transport_mode, None, &io.config()?)?,
    };
    let exe = if mode == "direct" { None } else { Some(io.devtunnel_exe()?) };
    let dc_entry = io.dc_entry(&opts.dc_entry)?;
    let secret = generate_random_secret_hex();
    let mut plan = stored.clone().unwrap_or_default();
    let setup = Setup::of(&plan);
    prepare_state(io, opts, mode, &secret, &mut plan)?;
    if stored.is_some() && Setup::of(&plan) != setup {
        return Err(ONLY_START.to_string());
    }
    let listener = hold_port(io, opts.port)?;
    let st = update_host_state(io, path, mode == "direct", |st| {
        setup.check(st)?;
        prepare_state(io, opts, mode, &secret, st)?;
        st.mcp_pid = std::process::id();
        Ok(true)
    })?;
    Ok((listener, st, exe, dc_entry))
}

/// Persistent process: the HTTP bridge, plus the tunnel and token threads in devtunnel mode.
pub fn run_supervise_daemon(opts: &HostOptions, state_path: &Path) -> Result<(), String> {
    let cfg = load_config()?;
    let (listener, st, exe, dc_entry) = claim_host(&RealIo, opts, state_path)?;
    let transport = if st.is_direct() { "direct" } else { "devtunnel" };
    let secret = st.local_secret.clone();
    let bridge = DesktopCommanderBridge::new(dc_entry, 60_000, vec![secret.clone()], transport)?;
    let mut allowed_hosts = cfg.allowed_hosts.clone();
    allowed_hosts.extend(st.allowed_hosts.iter().cloned());
    if let Some(exe) = exe.filter(|_| !st.tunnel_id.is_empty()) {
        let (e, setup, p) = (exe.clone(), Setup::of(&st), state_path.to_path_buf());
        thread::spawn(move || loop {
            tunnel_round(&RealIo, &e, &setup, &p);
        });
        let (setup, p) = (Setup::of(&st), state_path.to_path_buf());
        thread::spawn(move || loop {
            thread::sleep(Duration::from_secs(1800));
            token_round(&RealIo, &exe, &setup, &p);
        });
    }
    serve_bridge(
        listener,
        BridgeServerConfig {
            port: st.port,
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
    use std::sync::{Arc, Mutex};

    type Hook = Box<dyn Fn(&Fake) + Send + Sync>;
    const KEY: &str = "a-secret-that-only-the-tests-know";

    /// Stand-in for the whole outside world. Calls are logged; hooks edit the disk mid-call.
    struct Fake {
        dir: PathBuf,
        path: PathBuf,
        cfg_mode: String,
        alive: Mutex<Vec<u32>>,
        log: Mutex<Vec<String>>,
        health: Mutex<Option<&'static str>>,
        /// What the disk held after another command took over in the middle of a call.
        taken: Mutex<Option<Vec<u8>>>,
        hooks: Vec<(&'static str, Hook)>,
        fails: Mutex<Vec<&'static str>>,
        /// Ports taken by someone else. Free ones are served by a port the system picks.
        busy: Mutex<Vec<u16>>,
        /// Port and secret of the running bridge: another pair gets no answer.
        serves: Mutex<(u16, String)>,
        /// A session has a command or a shell open, so the bridge refuses to stop.
        in_use: Mutex<bool>,
        /// PIDs that survive being ended.
        stuck: Mutex<Vec<u32>>,
        /// Packages that were tried and that a bridge was started with.
        used: Mutex<Vec<String>>,
        minted: String,
        child_ticks: u32,
        /// The real limit, shortened only where a test blocks the lock on purpose.
        wait: Mutex<Duration>,
    }

    impl Fake {
        fn new(name: &str) -> Self {
            // Never a name used before: Windows may still be deleting the last one.
            static SEQ: AtomicU64 = AtomicU64::new(0);
            let n = SEQ.fetch_add(1, Ordering::Relaxed);
            let dir = env::temp_dir().join(format!("dkmt-state-{}-{}-{}", std::process::id(), n, name));
            fs::create_dir_all(&dir).unwrap();
            Fake {
                path: dir.join("state.json"),
                dir,
                cfg_mode: String::new(),
                alive: Default::default(),
                log: Default::default(),
                health: Default::default(),
                taken: Default::default(),
                hooks: Vec::new(),
                fails: Default::default(),
                busy: Default::default(),
                serves: (18765, "s".repeat(40)).into(),
                in_use: Default::default(),
                stuck: Default::default(),
                used: Default::default(),
                minted: jwt(80_000),
                child_ticks: 2,
                wait: LOCK_WAIT.into(),
            }
        }
        fn on(mut self, call: &'static str, f: impl Fn(&Fake) + Send + Sync + 'static) -> Self {
            self.hooks.push((call, Box::new(f)));
            self
        }
        fn hit(&self, call: &'static str) -> Result<(), String> {
            self.log.lock().unwrap().push(call.to_string());
            for (name, hook) in &self.hooks {
                if *name == call {
                    hook(self);
                }
            }
            if self.fails.lock().unwrap().contains(&call) {
                return Err(format!("{} failed", call));
            }
            Ok(())
        }
        fn end(&self, pid: u32) {
            let stuck = self.stuck.lock().unwrap();
            self.alive.lock().unwrap().retain(|p| *p != pid || stuck.contains(p));
        }
        fn runs(&self, pid: u32) -> bool {
            self.alive.lock().unwrap().contains(&pid)
        }
        fn count(&self, call: &str) -> usize {
            self.log.lock().unwrap().iter().filter(|l| *l == call).count()
        }
        fn calls(&self) -> Vec<String> {
            let quiet = ["lock", "config", "pause", "acl", "sid", "exe", "dc", "health", "stopped", "kill-tunnel", "try"];
            let log = self.log.lock().unwrap();
            log.iter().filter(|l| !quiet.contains(&l.as_str()) && !l.starts_with("warn") && !l.starts_with("bind")).cloned().collect()
        }
        fn put(&self, st: &HostState) {
            fs::write(&self.path, serde_json::to_string(st).unwrap()).unwrap();
        }
        fn edit(&self, f: impl FnOnce(&mut HostState)) {
            let mut st = self.disk();
            f(&mut st);
            self.put(&st);
        }
        fn take_over(&self, f: impl FnOnce(&mut HostState)) {
            let mut taken = self.taken.lock().unwrap();
            if taken.is_none() {
                self.edit(f);
                *taken = self.bytes();
            }
        }
        fn synced(&self) -> usize {
            self.calls().iter().filter(|c| c.starts_with("sync")).count()
        }
        fn warned(&self, text: &str) -> usize {
            self.log.lock().unwrap().iter().filter(|l| l.starts_with("warn") && l.contains(text)).count()
        }
        fn disk(&self) -> HostState {
            load_host_state(&self.path).unwrap().unwrap()
        }
        fn bytes(&self) -> Option<Vec<u8>> {
            fs::read(&self.path).ok()
        }
        fn files(&self) -> usize {
            self.left("")
        }
        /// Files whose name has `part`. Windows may list a deleted name for a moment, so wait for zero.
        fn left(&self, part: &str) -> usize {
            let count = || fs::read_dir(&self.dir).unwrap().filter(|e| e.as_ref().unwrap().file_name().to_string_lossy().contains(part)).count();
            for _ in 0..100 {
                if count() == 0 {
                    return 0;
                }
                thread::sleep(Duration::from_millis(20));
            }
            count()
        }
    }

    impl Drop for Fake {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.dir);
        }
    }

    struct FakeChild(Arc<std::sync::atomic::AtomicU32>);
    impl TunnelChild for FakeChild {
        fn id(&self) -> u32 {
            777
        }
        fn alive(&mut self) -> bool {
            let left = self.0.load(Ordering::SeqCst);
            self.0.store(left.saturating_sub(1), Ordering::SeqCst);
            left > 0
        }
        fn kill(&mut self) {
            KILLED.with(|k| k.set(k.get() + 1));
            self.0.store(0, Ordering::SeqCst);
        }
    }
    thread_local!(static KILLED: std::cell::Cell<u32> = const { std::cell::Cell::new(0) });

    impl HostIo for Fake {
        fn lock_wait(&self) -> Duration {
            let _ = self.hit("lock");
            *self.wait.lock().unwrap()
        }
        fn port_wait(&self) -> Duration {
            Duration::from_millis(50)
        }
        fn bind(&self, port: u16) -> std::io::Result<TcpListener> {
            let _ = self.hit("bind");
            if self.busy.lock().unwrap().contains(&port) {
                return Err(ErrorKind::AddrInUse.into());
            }
            let l = TcpListener::bind(("127.0.0.1", 0))?;
            self.log.lock().unwrap().push(format!("bind {} as {}", port, l.local_addr()?.port()));
            Ok(l)
        }
        fn ready_wait(&self) -> Duration {
            Duration::from_millis(50)
        }
        fn pause(&self, _: Duration) {
            let _ = self.hit("pause");
        }
        fn warn(&self, text: &str) {
            self.log.lock().unwrap().push(format!("warn {}", text));
        }
        fn hostname(&self) -> String {
            "PC".into()
        }
        fn config(&self) -> Result<AppConfig, String> {
            let _ = self.hit("config");
            let mut cfg = AppConfig::default();
            cfg.host_transport_mode = self.cfg_mode.clone();
            Ok(cfg)
        }
        fn prepare_acl(&self) -> Result<(), String> {
            self.hit("sid")
        }
        fn lock_acl(&self, path: &Path) -> Result<(), String> {
            assert_eq!(fs::read(path).unwrap(), b"", "secret written before the permissions");
            assert_ne!(path, self.path);
            self.hit("acl")
        }
        fn devtunnel_exe(&self) -> Result<PathBuf, String> {
            self.hit("exe").map(|_| "devtunnel".into())
        }
        fn dc_entry(&self, given: &str) -> Result<PathBuf, String> {
            self.hit("dc").map(|_| if given.is_empty() { "dc" } else { given }.into())
        }
        fn try_dc(&self, dc_entry: &str, _: &str, limit: Duration) -> Result<(), String> {
            self.used.lock().unwrap().push(format!("try {} {}", dc_entry, limit.as_secs()));
            self.hit("try")
        }
        fn devtunnel(&self, _: &Path, args: &[&str], _: Duration) -> Result<TimedOutput, String> {
            let (call, out) = match args[0] {
                "create" => ("create", r#"{"tunnelId":"new"}"#.to_string()),
                "token" => ("token", json!({ "token": self.minted }).to_string()),
                "show" => ("show", r#"{"ports":[{"portNumber":18765,"portUri":"https://u.devtunnels.ms/"}]}"#.into()),
                _ => ("port", "{}".to_string()),
            };
            self.hit(call)?;
            Ok(TimedOutput { success: true, stdout: out, stderr: String::new() })
        }
        fn route(&self) -> ChildRoute {
            ChildRoute::Inherit
        }
        fn open_tunnel(&self, _: &Path, tid: &str, _: &ChildRoute) -> Result<Box<dyn TunnelChild>, String> {
            assert_eq!(tid, "t1");
            self.hit("open")?;
            Ok(Box::new(FakeChild(Arc::new(self.child_ticks.into()))))
        }
        fn running(&self, pid: u32, _: &[&str]) -> bool {
            pid != 0 && self.alive.lock().unwrap().contains(&pid)
        }
        fn kill(&self, pid: u32, names: &[&str]) {
            assert_eq!(names, TUNNEL_IMAGES);
            if !self.runs(pid) {
                return;
            }
            self.log.lock().unwrap().push(format!("kill {}", pid));
            self.end(pid);
            let _ = self.hit("kill-tunnel");
        }
        fn stop_bridge(&self, pid: u32, port: u16, secret: &str, force: bool) -> Result<(), String> {
            if pid == std::process::id() || !self.alive.lock().unwrap().contains(&pid) {
                return Ok(());
            }
            self.log.lock().unwrap().push(format!("{} {}", if force { "force" } else { "stop" }, pid));
            if !force && (*self.in_use.lock().unwrap() || *self.serves.lock().unwrap() != (port, secret.to_string())) {
                return Err(host_stays("Refused", pid));
            }
            self.end(pid);
            *self.health.lock().unwrap() = None;
            self.hit("stopped")
        }
        fn health(&self, _: u16, _: &str) -> Option<Value> {
            let _ = self.hit("health");
            let mode = (*self.health.lock().unwrap())?;
            let engine = if mode == "node" { "node" } else { "rust-dkmt-hostd" };
            Some(json!({"ok": true, "mcpReady": true, "engine": engine, "transport": mode.replace("node", "devtunnel")}))
        }
        fn spawn_bridge(&self, _: u16, _: &Path, dc_entry: &str) -> Result<u32, String> {
            self.used.lock().unwrap().push(format!("run {}", dc_entry));
            self.hit("spawn")?;
            let direct = self.bytes().is_some() && self.disk().is_direct();
            *self.health.lock().unwrap() = Some(if direct { "direct" } else { "devtunnel" });
            Ok(1)
        }
        fn sync_client(&self, url: &str, token: &str) -> usize {
            self.log.lock().unwrap().push(format!("sync {} {}", url, token));
            1
        }
        fn push(&self, _: &Path) {
            let _ = self.hit("push");
        }
    }

    fn jwt(left: i64) -> String {
        use base64::Engine;
        let body = json!({ "exp": now_epoch_f64() as i64 + left }).to_string();
        format!("e30.{}.s", base64::engine::general_purpose::URL_SAFE_NO_PAD.encode(body))
    }

    /// A running devtunnel host: bridge 100, tunnel 200.
    fn host() -> HostState {
        HostState {
            tunnel_id: "t1".into(),
            port: 18765,
            url: "https://u1.devtunnels.ms".into(),
            connect_token: jwt(70_000),
            local_secret: "s".repeat(40),
            mcp_pid: 100,
            tunnel_pid: 200,
            alias: "A".into(),
            on_disk: true,
            ..Default::default()
        }
    }

    fn running(name: &str) -> Fake {
        let f = Fake::new(name);
        f.put(&host());
        *f.alive.lock().unwrap() = vec![100, 200];
        *f.health.lock().unwrap() = Some("devtunnel");
        f
    }

    fn opts() -> HostOptions {
        HostOptions { port: 18765, ..Default::default() }
    }
    fn setup() -> Setup {
        Setup::of(&host())
    }
    /// The same host after a reboot: nothing runs.
    fn stopped(name: &str) -> Fake {
        let f = running(name);
        f.alive.lock().unwrap().clear();
        *f.health.lock().unwrap() = None;
        f
    }
    type Edit = fn(&mut HostState);
    const OTHER_SETUPS: [Edit; 3] = [
        |st| {
            st.transport_mode = "direct".into();
            (st.alias, st.mcp_pid) = ("NAS".into(), 300);
        },
        |st| st.tunnel_id = "t2".into(),
        |st| st.port = 9,
    ];

    #[test]
    fn g1_updates_are_serialized_and_read_again() {
        let f = running("g1");
        let (tx, rx) = std::sync::mpsc::channel();
        thread::scope(|s| {
            let f = &f;
            s.spawn(move || {
                update_host_state(f, &f.path, false, |st| {
                    tx.send(()).unwrap();
                    thread::sleep(Duration::from_millis(300));
                    assert!(f.dir.join("state.json.lock").is_file());
                    st.alias = "B".into();
                    Ok(true)
                })
                .unwrap();
            });
            rx.recv().unwrap();
            update_host_state(f, &f.path, false, |st| {
                assert_eq!(st.alias, "B");
                st.port = 9;
                Ok(true)
            })
            .unwrap();
        });
        assert_eq!((f.disk().alias.as_str(), f.disk().port), ("B", 9));
    }

    #[test]
    fn g2_lock_limits_and_failed_edits() {
        // A red run names the step, the error and every file next to the state file.
        let left = |f: &Fake| -> Vec<String> {
            let files = fs::read_dir(&f.dir).unwrap().flatten();
            files
                .map(|e| {
                    let age = e.metadata().and_then(|m| m.modified()).ok().and_then(|t| t.elapsed().ok());
                    format!("{} {:?} {:?}", e.file_name().to_string_lossy(), age, fs::read(e.path()).map(|b| b.len()))
                })
                .collect()
        };
        let f = running("g2");
        let before = f.bytes();
        let held = FileLock::acquire(&f.path, LOCK_WAIT).unwrap_or_else(|e| panic!("G2 take: {e} {:?}", left(&f)));
        *f.wait.lock().unwrap() = Duration::from_millis(100);
        for e in [update_host_state(&f, &f.path, false, |_| Ok(true)).err(), read_state(&f, &f.path).err()] {
            assert!(e.as_ref().is_some_and(|e| e.starts_with("Cannot lock")), "G2 held: {e:?} {:?}", left(&f));
        }
        assert_eq!(f.bytes(), before);
        drop(held);
        *f.wait.lock().unwrap() = LOCK_WAIT;
        let edit = |st: &mut HostState| {
            st.port = 1;
            Err("no".to_string())
        };
        let e = update_host_state(&f, &f.path, false, edit).err();
        assert_eq!(e.as_deref(), Some("no"), "G2 failed edit: {:?}", left(&f));
        assert_eq!(f.bytes(), before);
        // A lock left by a killed process, in a folder where no lock was deleted a moment ago.
        let old = |path: PathBuf| {
            let file = fs::File::create(path).unwrap();
            file.set_modified(std::time::SystemTime::now() - Duration::from_secs(16)).unwrap();
        };
        let f = running("g2b");
        old(f.dir.join("state.json.lock"));
        let set_port = |f: &Fake| {
            update_host_state(f, &f.path, false, |st| {
                st.port = 2;
                Ok(true)
            })
        };
        let done = set_port(&f).map(|st| st.port);
        assert_eq!(done, Ok(2), "G2 left lock: {:?}", left(&f));
        assert_eq!(f.disk().port, 2);
        assert!(RealIo.lock_wait() > Duration::from_secs(15));
        // A process killed while it released its lock: the user learns which file to delete.
        let f = running("g2c");
        old(f.dir.join("state.json.lock"));
        old(f.dir.join("state.json.lock.gd"));
        *f.wait.lock().unwrap() = Duration::from_millis(100);
        let before = f.bytes();
        let e = set_port(&f).map(|_| ()).unwrap_err();
        assert!(e.contains("state.json.lock.gd") && f.bytes() == before, "{e}");
        // Somebody took the lock over while this write was being prepared.
        let f = running("g2d").on("acl", |f| fs::write(f.dir.join("state.json.lock"), "theirs").unwrap());
        let before = f.bytes();
        let e = set_port(&f).map(|_| ()).unwrap_err();
        assert!(e.contains("Lost the lock"), "{e}");
        assert_eq!((f.bytes(), f.left(".tmp-")), (before, 0));
        assert_eq!(fs::read(f.dir.join("state.json.lock")).unwrap(), b"theirs");
    }

    #[test]
    fn g3_file_is_private_and_never_empty() {
        let f = Fake::new("g3")
            .on("sid", |f| assert!(!f.dir.join("state.json.lock").exists()))
            .on("acl", |f| assert!(f.bytes().map_or(true, |b| !b.is_empty())));
        f.fails.lock().unwrap().push("acl");
        assert!(update_host_state(&f, &f.path, true, |_| Ok(true)).is_err());
        assert_eq!(f.files(), 0);
        f.fails.lock().unwrap().clear();
        update_host_state(&f, &f.path, true, |_| Ok(true)).unwrap();
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            fs::set_permissions(&f.path, fs::Permissions::from_mode(0o644)).unwrap();
            update_host_state(&f, &f.path, false, |_| Ok(true)).unwrap();
            assert_eq!(fs::metadata(&f.path).unwrap().permissions().mode() & 0o777, 0o600);
            let link = f.dir.join("link.json");
            std::os::unix::fs::symlink(&f.path, &link).unwrap();
            update_host_state(&f, &link, false, |st| {
                st.port = 5;
                Ok(true)
            })
            .unwrap();
            assert!(fs::symlink_metadata(&link).unwrap().is_symlink());
            assert_eq!(f.disk().port, 5);
        }
        assert_eq!(f.count("acl"), if cfg!(unix) { 4 } else { 2 });
    }

    #[test]
    fn g4_who_may_create_the_file() {
        // The working directory is shared by all tests, so a bare name is checked without a file.
        let dirs = ["state.json", "sub/state.json"].map(|p| state_dir(Path::new(p)));
        assert_eq!(dirs, [Some(Path::new(".")), Some(Path::new("sub"))]);
        for parent in ["sub", "."] {
            let f = Fake::new("g4");
            let path = f.dir.join(parent).join("state.json");
            let out: Value = serde_json::from_str(&stop(&f, &path, 4321, false).unwrap()).unwrap();
            assert_eq!((out["Port"].as_u64(), out["McpPid"].as_u64()), (Some(4321), Some(0)));
            assert!(claim_host(&f, &opts(), &path).is_err());
            tunnel_round(&f, Path::new("x"), &setup(), &path);
            token_round(&f, Path::new("x"), &setup(), &path);
            assert_eq!((f.files(), f.calls().len()), (0, 0), "{:?}", f.calls());
            start(&f, &opts(), &path, None).unwrap();
            assert_eq!(load_host_state(&path).unwrap().unwrap().tunnel_id, "new");
        }
        let f = Fake::new("g4b");
        refresh_token(&f, &opts(), &f.path, false).unwrap();
        assert_eq!((f.disk().tunnel_id.as_str(), f.count("create"), f.count("spawn")), ("new", 1, 1));
        let f = Fake::new("g4c");
        claim_host(&f, &HostOptions { transport_mode: "direct".into(), ..opts() }, &f.path).unwrap();
        assert_eq!((f.disk().is_direct(), f.disk().mcp_pid), (true, std::process::id()));
        assert!(f.calls().is_empty());
    }

    #[test]
    fn g5_damaged_file_stops_every_writer() {
        let marks = ["TOKENMARK", "SECRETMARK", "https://urlmark"];
        let half = format!("{{\"url\":\"{}\",\"localSecret\":\"{}\",\n\"connectToken\":\"{}", marks[2], marks[1], marks[0]);
        let wrong = format!("{{\"url\":\"{}\",\n\"port\":\"{}\"}}", marks[2], marks[0]);
        for (bad, at) in [("", "line 1 column 0"), ("{", "line 1 column 1"), (&half, "line 2 column 25"), (&wrong, "line 2 column 18")] {
            let f = Fake::new("g5");
            fs::write(&f.path, bad).unwrap();
            let direct = HostOptions { transport_mode: "direct".into(), ..opts() };
            let errs = [
                start(&f, &opts(), &f.path, None).map(|_| ()).unwrap_err(),
                start(&f, &direct, &f.path, None).map(|_| ()).unwrap_err(),
                stop(&f, &f.path, 18765, true).unwrap_err(),
                refresh_token(&f, &opts(), &f.path, true).unwrap_err(),
                claim_host(&f, &direct, &f.path).map(|_| ()).unwrap_err(),
            ];
            tunnel_round(&f, Path::new("x"), &setup(), &f.path);
            token_round(&f, Path::new("x"), &setup(), &f.path);
            for e in &errs {
                assert!(e.contains(&f.path.display().to_string()) && e.contains(at), "{e}");
                assert!(marks.iter().all(|m| !e.contains(m)), "{e}");
            }
            assert_eq!(f.bytes().unwrap(), bad.as_bytes());
            assert_eq!(f.warned(at), 2);
            assert!(f.calls().is_empty(), "{:?}", f.calls());
        }
        let f = Fake::new("g5b");
        fs::create_dir(&f.path).unwrap();
        assert!(start(&f, &opts(), &f.path, None).is_err());
        #[cfg(unix)]
        {
            fs::remove_dir(&f.path).unwrap();
            std::os::unix::fs::symlink(f.dir.join("none"), &f.path).unwrap();
            assert!(start(&f, &opts(), &f.path, None).is_err());
        }
        assert!(f.calls().is_empty());
    }

    #[test]
    fn g6_a_running_host_stops_before_anything_changes() {
        let change = [
            HostOptions { tunnel_id: "t2".into(), ..opts() },
            HostOptions { port: 18766, ..opts() },
            HostOptions { transport_mode: "direct".into(), ..opts() },
            // The same setup, but the bridge is not usable.
            opts(),
        ];
        for (n, o) in change.iter().enumerate() {
            for alive in [vec![100], vec![200], vec![100, 200]] {
                for (in_use, force) in [(false, false), (true, false), (true, true)] {
                    let f = running("g6").on("spawn", |f| *f.taken.lock().unwrap() = f.bytes());
                    f.edit(|st| st.connect_token = jwt(10));
                    *f.alive.lock().unwrap() = alive.clone();
                    *f.health.lock().unwrap() = None;
                    *f.in_use.lock().unwrap() = in_use;
                    let before = f.bytes();
                    let done = start(&f, &HostOptions { force, ..o.clone() }, &f.path, None).map(|_| ());
                    let calls = f.calls();
                    let at = |c: &str| calls.iter().position(|x| x == c);
                    let ended = if force { "force 100" } else { "stop 100" };
                    if in_use && !force && alive.contains(&100) {
                        assert!(done.unwrap_err().contains("--force"));
                        assert_eq!((f.bytes(), f.alive.lock().unwrap().clone()), (before, alive.clone()), "{n}");
                        assert_eq!(calls.last().map(String::as_str), Some("stop 100"));
                        continue;
                    }
                    done.unwrap();
                    assert_eq!(at(ended).is_some(), alive.contains(&100), "{n} {calls:?}");
                    // The tunnel process ends after the bridge, and only when it would serve the wrong thing.
                    assert_eq!(at("kill 200").is_some(), alive.contains(&200) && n < 3, "{n} {calls:?}");
                    assert!(at("kill 200").is_none() || at(ended) < at("kill 200"));
                    assert!(at("spawn").is_some() && at("kill 200") < at("spawn") && at(ended) < at("spawn"));
                    let st: HostState = serde_json::from_slice(&f.taken.lock().unwrap().clone().unwrap()).unwrap();
                    assert_eq!((st.mcp_pid, st.tunnel_pid), (0, if n < 3 { 0 } else { 200 }), "{n}");
                    let want = (n == 2, if n == 0 { "t2" } else { "t1" }, if n == 1 { 18766 } else { 18765 });
                    assert_eq!((st.is_direct(), st.tunnel_id.as_str(), st.port), want);
                }
            }
        }
        // The bridge is asked on the port and with the secret from the file, never the new ones.
        for port in [0, 19000] {
            let f = running("g6b");
            f.edit(|st| (st.port, st.local_secret) = (port, "z".repeat(40)));
            *f.serves.lock().unwrap() = (if port == 0 { 18765 } else { port }, "z".repeat(40));
            start(&f, &opts(), &f.path, None).unwrap();
            assert_eq!((f.count("stop 100"), f.disk().port), (1, 18765));
        }
        // What is stopped is read again just before: another start of the same setup replaced both.
        let f = running("g6j")
            .on("health", |f| {
                if f.count("health") == 1 {
                    f.edit(|st| (st.mcp_pid, st.local_secret) = (101, "y".repeat(40)));
                    *f.serves.lock().unwrap() = (18765, "y".repeat(40));
                    f.alive.lock().unwrap().push(101);
                }
            })
            .on("stopped", |f| {
                f.edit(|st| st.tunnel_pid = 201);
                f.alive.lock().unwrap().push(201);
            });
        f.edit(|st| st.local_secret.clear());
        start(&f, &change[1], &f.path, None).unwrap();
        assert_eq!(f.calls()[1..4], ["stop 101", "kill 201", "spawn"]);
        assert_eq!((f.disk().mcp_pid, f.disk().tunnel_pid, f.disk().local_secret), (0, 0, "y".repeat(40)));
        // config.json may ask for the other mode; the rules are the same.
        let mut f = running("g6c");
        f.cfg_mode = "direct".into();
        f.edit(|st| st.transport_mode.clear());
        start(&f, &opts(), &f.path, None).unwrap();
        assert_eq!((f.disk().is_direct(), f.runs(100), f.runs(200)), (true, false, false));
        // In direct mode a tunnel process would still publish the port, even next to a good bridge.
        let f = running("g6d");
        f.edit(|st| st.transport_mode = "direct".into());
        *f.health.lock().unwrap() = Some("direct");
        start(&f, &HostOptions { transport_mode: "direct".into(), ..opts() }, &f.path, None).unwrap();
        assert_eq!((f.calls(), f.disk().mcp_pid, f.disk().tunnel_pid), (vec!["kill 200".to_string()], 100, 0));
        // No tunnel is named yet and something runs: creating one could cut the host off for nothing.
        for (mode, alive) in [("", 100), ("", 200), ("direct", 100), ("direct", 200)] {
            let f = running("g6e");
            f.edit(|st| (st.transport_mode, st.tunnel_id) = (mode.into(), String::new()));
            *f.alive.lock().unwrap() = vec![alive];
            let before = f.bytes();
            let o = HostOptions { transport_mode: "devtunnel".into(), force: true, ..opts() };
            let e = start(&f, &o, &f.path, None).map(|_| ()).unwrap_err();
            assert!(["host stop", "port 18765", "bridge PID 100", "tunnel PID 200"].iter().all(|w| e.contains(w)), "{e}");
            assert!(!e.contains("devtunnels.ms"));
            assert_eq!((f.bytes(), f.calls().len()), (before, 0));
        }
        // Another command starts the old host again just before one of the two writes.
        let race = [
            ("create", "", 18765, &change[1]),
            ("kill-tunnel", "t1", 18765, &change[0]),
            ("kill-tunnel", "t1", 18765, &change[1]),
            ("kill-tunnel", "t1", 18765, &change[2]),
            ("kill-tunnel", "t1", 0, &change[3]),
        ];
        for (n, (call, tunnel, port, o)) in race.into_iter().enumerate() {
            let f = stopped("g6f").on(call, |f| {
                f.alive.lock().unwrap().push(101);
                f.edit(|st| st.mcp_pid = 101);
                *f.taken.lock().unwrap() = f.bytes();
            });
            f.edit(|st| (st.tunnel_id, st.port) = (tunnel.into(), port));
            if call == "kill-tunnel" {
                f.alive.lock().unwrap().push(200);
            }
            let e = start(&f, o, &f.path, None).map(|_| ()).err();
            let says = format!("port {port}, bridge PID 101");
            assert!(e.as_ref().is_some_and(|e| e.contains(&says)), "race {n}: {e:?}");
            assert_eq!((f.bytes(), f.count("spawn"), f.runs(101)), (f.taken.lock().unwrap().clone(), 0, true));
        }
        // Ended is not dead: a process that survives keeps its setup in the file.
        for (stuck, o) in [(100, &change[3]), (100, &change[1]), (200, &change[1])] {
            let f = running("g6g");
            *f.health.lock().unwrap() = None;
            f.stuck.lock().unwrap().push(stuck);
            let before = f.bytes();
            let e = start(&f, &HostOptions { force: true, ..o.clone() }, &f.path, None).map(|_| ()).unwrap_err();
            assert!(e.contains("did not end") && e.contains(&stuck.to_string()), "{e}");
            assert_eq!((f.bytes(), f.count("spawn")), (before, 0));
        }
        // It is given a moment to disappear.
        let f = running("g6h").on("pause", |f| {
            if f.count("pause") == 10 {
                f.alive.lock().unwrap().clear();
            }
        });
        f.stuck.lock().unwrap().push(200);
        start(&f, &change[1], &f.path, None).unwrap();
        // A PID the system gave to this very command is not a running bridge.
        let f = stopped("g6i");
        f.edit(|st| st.mcp_pid = std::process::id());
        f.alive.lock().unwrap().push(std::process::id());
        start(&f, &change[0], &f.path, None).unwrap();
        assert_eq!((f.disk().tunnel_id.as_str(), f.count("pause")), ("t2", 0));
        let e = host_stays("Terminal sessions still open", 7);
        for part in ["did not stop the host (PID 7)", "detached", "--force ends the commands of every session"] {
            assert!(e.contains(part), "{}", e);
        }
    }

    /// T1 to T3, T5 and T5b: no host is ended before another Desktop Commander has run on this PC.
    #[test]
    fn a_new_bridge_is_tried_before_the_old_one_ends() {
        let sick = |name| {
            let f = running(name);
            *f.health.lock().unwrap() = None;
            f
        };
        for (fails, force) in [("dc", false), ("try", false), ("dc", true), ("try", true)] {
            let f = sick("t1");
            f.edit(|st| st.connect_token = jwt(10));
            f.fails.lock().unwrap().push(fails);
            let before = f.bytes();
            let e = start(&f, &HostOptions { force, port: 18766, ..opts() }, &f.path, None).map(|_| ()).unwrap_err();
            assert!(e.starts_with(&format!("{fails} failed")) && e.ends_with("host (PID 100) keeps running"), "{e}");
            let ended = f.calls().iter().any(|c| ["stop", "forc", "kill", "spaw"].iter().any(|w| c.starts_with(w)));
            assert_eq!((f.bytes(), f.runs(100), f.runs(200), ended), (before, true, true, false));
        }
        // The scheduled task names a package: that one is tried, and that one runs.
        let f = sick("t1b");
        refresh_token(&f, &HostOptions { dc_entry: "mine".into(), ..opts() }, &f.path, false).unwrap();
        assert_eq!(*f.used.lock().unwrap(), ["try mine 60", "run mine"]);
        // A package that was looked for is not looked for again.
        let f = sick("t1c");
        start(&f, &opts(), &f.path, None).unwrap();
        assert_eq!(*f.used.lock().unwrap(), ["try dc 60", "run dc"]);
        // Nothing to lose, nothing to try; the bridge itself reports a missing package.
        let f = stopped("t5");
        f.fails.lock().unwrap().push("dc");
        start(&f, &opts(), &f.path, None).unwrap();
        assert_eq!(*f.used.lock().unwrap(), ["run "]);
        // The setup changed during the minute that a try may take.
        let f = sick("t5b").on("try", |f| f.edit(|st| st.tunnel_id = "t2".into()));
        assert!(start(&f, &opts(), &f.path, None).map(|_| ()).unwrap_err().contains("Another command changed"));
        assert!(f.runs(100) && f.count("spawn") == 0);
        // Somebody started a host after this command had looked: it was not tried, so it stays.
        let f = stopped("t5c").on("dc", |f| {
            f.alive.lock().unwrap().push(101);
            f.edit(|st| st.mcp_pid = 101);
        });
        assert!(start(&f, &opts(), &f.path, None).map(|_| ()).unwrap_err().contains("started a host (PID 101)"));
        assert!(f.runs(101) && f.count("spawn") == 0);
    }

    /// T2b and T4: what the try says, and that nothing of it stays behind.
    #[test]
    fn a_try_leaves_no_process() {
        let long = Duration::from_millis(crate::bridge::fake::SLOW_MS);
        let short = Duration::from_secs(1);
        for (mode, limit, want) in
            [("stay", long, Ok(())), ("tools/list", long, Err("DC tools/list failed: \"broken, key [REDACTED]\"")), ("initialize", short, Err("Desktop Commander did not start within 1s"))]
        {
            let f = crate::bridge::fake::Fake::new(1);
            f.mode(mode);
            let done = try_desktop_commander(f.dir.join("dc.js"), "hush-hush", limit);
            assert_eq!(done, want.map_err(String::from));
            // On a slow PC the limit may end before the program has written its number.
            if let Ok(pid) = fs::read_to_string(f.dir.join("dc.js.pid")) {
                assert!(!is_ours(pid.parse().unwrap(), &["node"]), "{mode}");
            }
        }
    }

    /// Another command changes the tunnel, port or mode at every point where a write, kill or start follows.
    #[test]
    fn g7_setup_is_compared_everywhere() {
        type Run = fn(&Fake) -> Result<(), String>;
        let start_it: Run = |f| start(f, &opts(), &f.path, None).map(|_| ());
        let move_it: Run = |f| start(f, &HostOptions { port: 18766, ..opts() }, &f.path, None).map(|_| ());
        let refresh: Run = |f| refresh_token(f, &opts(), &f.path, true).map(|_| ());
        let supervise: Run = |f| claim_host(f, &opts(), &f.path).map(|_| ());
        let tunnel: Run = |f| Ok(tunnel_round(f, Path::new("x"), &setup(), &f.path));
        let token: Run = |f| Ok(token_round(f, Path::new("x"), &setup(), &f.path));
        let all = ["port", "stop 100", "spawn", "show"];
        // Who, the state before, the call during which the disk changes, every call allowed.
        let table: [(Run, Edit, &'static str, &[&str]); 15] = [
            (start_it, |st| st.tunnel_id.clear(), "create", &["create"]),
            (start_it, |st| st.connect_token.clear(), "token", &["port", "token"]),
            (start_it, |_| (), "health", &all[..1]),
            (start_it, |_| (), "stopped", &all[..2]),
            (move_it, |_| (), "stopped", &all[..2]),
            (move_it, |_| (), "kill-tunnel", &["port", "stop 100", "kill 200"]),
            (start_it, |_| (), "spawn", &all[..3]),
            (start_it, |st| st.url.clear(), "show", &all),
            (refresh, |_| (), "health", &[]),
            (supervise, |_| (), "bind", &[]),
            (tunnel, |_| (), "", &[]),
            (tunnel, |_| (), "open", &["open"]),
            (tunnel, |st| st.url.clear(), "show", &["open", "show"]),
            (token, |st| st.connect_token.clear(), "", &[]),
            (token, |st| st.connect_token.clear(), "token", &["token"]),
        ];
        for (row, (run, before, call, allowed)) in table.into_iter().enumerate() {
            for edit in OTHER_SETUPS {
                for live in [false, true] {
                    let take = move |f: &Fake| {
                        f.take_over(edit);
                        if live {
                            f.alive.lock().unwrap().push(300);
                        }
                    };
                    let f = stopped("g7").on(call, take);
                    f.edit(before);
                    if (2..8).contains(&row) {
                        f.alive.lock().unwrap().push(100);
                    }
                    if (4..6).contains(&row) {
                        f.alive.lock().unwrap().push(200);
                    }
                    if call.is_empty() {
                        take(&f);
                    }
                    KILLED.with(|k| k.set(0));
                    let done = run(&f);
                    assert_eq!(f.calls(), allowed, "row {row}");
                    assert_eq!(f.bytes(), *f.taken.lock().unwrap(), "row {row}");
                    assert!(done.is_err() || (row >= 10 && f.warned("Another command") + (row == 11) as usize == 1), "row {row}");
                    assert_eq!(KILLED.with(|k| k.get()), (row == 11) as u32);
                    assert_eq!(f.warned("The new tunnel new was not stored"), (row == 0) as usize);
                }
            }
        }
        for edit in OTHER_SETUPS {
            // The bridge stays, so nothing is stopped: the main write compares by itself.
            let f = running("g7a").on("token", move |f| f.take_over(edit));
            f.edit(|st| st.connect_token = jwt(10));
            assert!(start_it(&f).unwrap_err().contains("Another command"));
            assert_eq!((f.calls(), f.bytes()), (vec!["port".to_string(), "token".into()], f.taken.lock().unwrap().clone()));
            let f = running("g7b").on("token", move |f| f.take_over(edit));
            assert!(refresh(&f).is_err());
            assert_eq!(f.calls(), ["token"]);
            assert_eq!(f.bytes(), *f.taken.lock().unwrap());
            // No new token is needed: the change is still noticed before the client is updated.
            let f = running("g7e").on("health", move |f| f.take_over(edit));
            assert!(refresh_token(&f, &opts(), &f.path, false).is_err());
            assert!(f.calls().is_empty(), "{:?}", f.calls());
        }
        // There was no file, and another command creates one of the other mode.
        let direct = || HostOptions { transport_mode: "direct".into(), ..opts() };
        let theirs = HostState { transport_mode: "direct".into(), tunnel_id: String::new(), alias: "NAS".into(), ..host() };
        for (call, st, o) in [
            ("create", theirs.clone(), opts()),
            ("token", theirs, HostOptions { tunnel_id: "t1".into(), ..opts() }),
            ("bind", host(), direct()),
        ] {
            let want = serde_json::to_string(&st).unwrap().into_bytes();
            let f = Fake::new("g7c").on(call, move |f| f.put(&st));
            let done = if call == "bind" { claim_host(&f, &o, &f.path).map(|_| ()) } else { start(&f, &o, &f.path, None).map(|_| ()) };
            assert!(done.is_err());
            assert_eq!(f.bytes(), Some(want));
            assert_eq!((f.count("spawn"), f.count("stopped")), (0, 0));
        }
        // No file is not the same host as an empty file, even though both name nothing.
        let named = || HostOptions { tunnel_id: "t1".into(), ..opts() };
        let appear = |f: &Fake| fs::write(&f.path, "{}").unwrap();
        for (call, allowed) in [("create", &["create"][..]), ("token", &["port", "token"]), ("lock", &[]), ("bind", &[])] {
            let f = Fake::new("g7f").on(call, move |f| {
                if call != "lock" || f.count("lock") == 2 {
                    appear(f)
                }
            });
            let done = match call {
                "create" => start(&f, &opts(), &f.path, None).map(|_| ()),
                "token" => start(&f, &named(), &f.path, None).map(|_| ()),
                "lock" => refresh_token(&f, &direct(), &f.path, false).map(|_| ()),
                _ => claim_host(&f, &direct(), &f.path).map(|_| ()),
            };
            assert!(done.unwrap_err().contains("Another command"), "{call}");
            assert_eq!((f.bytes().unwrap(), f.calls()), (b"{}".to_vec(), allowed.iter().map(|c| c.to_string()).collect()), "{call}");
        }
        // That file may name running processes: they belong to somebody else.
        for (call, nth, text) in [("health", 1, r#"{"mcpPid":300}"#), ("lock", 3, r#"{"tunnelPid":300}"#), ("lock", 4, "{}")] {
            let f = Fake::new("g7j").on(call, move |f| {
                if f.count(call) == nth {
                    fs::write(&f.path, text).unwrap();
                    f.alive.lock().unwrap().push(300);
                }
            });
            assert!(start(&f, &direct(), &f.path, None).map(|_| ()).unwrap_err().contains("Another command"), "{text}");
            assert_eq!((f.bytes().unwrap(), f.calls()), (text.as_bytes().to_vec(), vec![]), "{text}");
        }
        // The file is deleted meanwhile, both when the host is fine and when it has to be started.
        for live in [true, false] {
            let f = if live { running("g7g") } else { stopped("g7g") }.on("health", |f| drop(fs::remove_file(&f.path)));
            f.edit(|st| (st.tunnel_id, st.port) = (String::new(), 0));
            assert!(refresh_token(&f, &opts(), &f.path, false).unwrap_err().contains("Another command"));
            assert_eq!((f.files(), f.calls().len()), (0, 0));
        }
        // After its own `start`, `refresh-token` compares with what that `start` left behind.
        for (tunnel, port) in [("", 18765), ("t1", 0), ("", 0)] {
            for (force, taken) in [(false, false), (true, false), (false, true), (true, true)] {
                let mut f = stopped("g7h");
                if taken {
                    f = f.on("push", |f| f.take_over(|st| st.tunnel_id = "t9".into()));
                }
                f.edit(|st| (st.tunnel_id, st.port, st.connect_token) = (tunnel.into(), port, String::new()));
                let done = refresh_token(&f, &opts(), &f.path, force).map(|_| ());
                assert_eq!(done.map_or_else(|e| e.contains("Another command"), |_| false), taken, "{tunnel} {port} {force}");
                let st = f.disk();
                let want = if taken { "t9" } else if tunnel.is_empty() { "new" } else { "t1" };
                assert_eq!((st.tunnel_id.as_str(), st.port, f.count("spawn"), f.synced()), (want, 18765, 1, 2 - taken as usize));
            }
        }
        // Only `start` changes the setup of an existing host.
        for (stored, asked) in [("", "direct"), ("direct", "devtunnel")] {
            for live in [false, true] {
                let mut f = if live { running("g7i") } else { stopped("g7i") };
                f.cfg_mode = asked.into();
                f.edit(|st| st.transport_mode = stored.into());
                let before = f.bytes();
                let o = HostOptions { transport_mode: asked.into(), ..opts() };
                f.log.lock().unwrap().clear();
                assert!(refresh_token(&f, &o, &f.path, true).unwrap_err().contains("Only `dkmt-hostd start`"));
                assert_eq!((f.bytes(), f.log.lock().unwrap().as_slice()), (before, ["lock".to_string()].as_slice()));
            }
        }
        for o in [direct(), HostOptions { tunnel_id: "t2".into(), ..opts() }, HostOptions { port: 9, ..opts() }] {
            let f = stopped("g7d");
            let before = f.bytes();
            assert!(claim_host(&f, &o, &f.path).is_err());
            assert_eq!((f.bytes(), f.count("bind")), (before, 0));
        }
    }

    #[test]
    fn g8_what_start_keeps_and_drops() {
        let o = |mode: &str, tunnel: &str, port: u16| HostOptions {
            transport_mode: mode.into(),
            tunnel_id: tunnel.into(),
            port,
            ..Default::default()
        };
        // (stored mode, tunnel, port), options, tunnel after, token kept, address after
        let old_url = "https://u1.devtunnels.ms";
        let with_url = |o: HostOptions| HostOptions { public_url: "https://nas.example.com".into(), ..o };
        for (n, ((mode, tunnel, port), o, after, token, url)) in [
            (("", "t1", 18765), o("", "", 18765), "t1", true, old_url),
            (("", "t1", 18765), o("", "t2", 18765), "t2", false, ""),
            (("", "", 18765), o("", "t2", 18765), "t2", false, ""),
            (("", "", 18765), o("", "", 18765), "new", false, ""),
            (("", "t1", 18765), o("", "", 18766), "t1", true, ""),
            (("", "t1", 0), o("", "", 18765), "t1", true, ""),
            (("", "t1", 18765), o("direct", "", 18765), "t1", true, ""),
            (("direct", "t1", 18765), o("devtunnel", "", 18765), "t1", true, ""),
            (("direct", "t1", 18765), o("direct", "t2", 9), "t2", false, old_url),
            (("", "t1", 18765), with_url(o("direct", "", 18765)), "t1", true, "https://nas.example.com"),
            (("direct", "t1", 18765), with_url(o("direct", "", 18765)), "t1", true, "https://nas.example.com"),
        ]
        .into_iter()
        .enumerate()
        {
            // Another command renews the token of the old tunnel while this one is busy: in `create`, or
            // in the first call after which the old token could still be kept.
            let direct = o.transport_mode == "direct";
            let busy = if after == "new" { "create" } else if direct { "health" } else { "port" };
            for renewed in [false, true] {
                let f = stopped("g8").on("spawn", |f| *f.taken.lock().unwrap() = f.bytes());
                let new = jwt(85_000);
                let f = f.on(busy, {
                    let new = new.clone();
                    move |f| if renewed && f.count(busy) == 1 { f.edit(|st| st.connect_token = new.clone()) }
                });
                f.edit(|st| (st.transport_mode, st.tunnel_id, st.port) = (mode.into(), tunnel.into(), port));
                let old = f.disk();
                start(&f, &o, &f.path, None).unwrap();
                // The whole file just before the new bridge starts.
                let raw = f.taken.lock().unwrap().clone().unwrap();
                let st: HostState = serde_json::from_slice(&raw).unwrap();
                let kept = if renewed { &new } else { &old.connect_token };
                let same = n == 0 || (direct && old.is_direct() && after == tunnel);
                let want = HostState {
                    pc: "PC".into(),
                    transport_mode: if direct { "direct".into() } else { String::new() },
                    tunnel_id: after.into(),
                    port: o.port,
                    connect_token: if token { kept.clone() } else if direct { String::new() } else { f.minted.clone() },
                    url: url.into(),
                    allowed_hosts: if url.contains("nas") { vec!["nas.example.com".into()] } else { vec![] },
                    mcp_pid: 0,
                    tunnel_pid: if same && !direct { 200 } else { 0 },
                    ..old.clone()
                };
                assert_eq!(serde_json::to_value(&st).unwrap(), serde_json::to_value(&want).unwrap(), "row {n} {renewed}");
                assert_eq!((f.count("token"), f.count("push")), ((!token && !direct) as usize, (!token && !direct) as usize), "row {n}");
            }
        }
        // A failed network call leaves the old setup in place.
        let f = stopped("g8c");
        f.fails.lock().unwrap().push("token");
        let before = f.bytes();
        assert!(start(&f, &HostOptions { tunnel_id: "t2".into(), ..opts() }, &f.path, None).is_err());
        assert_eq!(f.bytes(), before);
        // A bridge that never gets ready: no address, no client, no cloud.
        let f = stopped("g8h").on("health", |f| *f.health.lock().unwrap() = None);
        f.edit(|st| (st.connect_token, st.url) = (jwt(10), String::new()));
        assert!(start(&f, &opts(), &f.path, None).map(|_| ()).unwrap_err().contains("did not become ready"));
        assert_eq!((f.count("spawn"), f.count("push"), f.count("show"), f.synced()), (1, 0, 0, 0));
        // `direct` has no address to ask for.
        let f = stopped("g8d");
        f.edit(|st| (st.transport_mode, st.url) = ("direct".into(), String::new()));
        start(&f, &opts(), &f.path, None).unwrap();
        assert_eq!((f.count("show"), f.disk().url.as_str()), (0, ""));
        // Options that are not given keep the stored value; hosts are added to it.
        let f = running("g8g");
        f.edit(|st| st.allowed_hosts = vec!["a.example".into()]);
        start(&f, &HostOptions { allowed_hosts: vec!["b.example".into()], ..opts() }, &f.path, None).unwrap();
        let st = f.disk();
        assert_eq!((st.alias.as_str(), st.tunnel_id.as_str(), st.allowed_hosts), ("A", "t1", vec!["a.example".into(), "b.example".into()]));
        // Only a ready Rust bridge of the same mode and the same setup is kept.
        for (health, tunnel, spawned) in [
            (Some("devtunnel"), "t1", 0),
            // Something healthy answers on the port, but the saved processes do not run.
            (Some("devtunnel"), "", 1),
            (Some("direct"), "t1", 1),
            (Some("node"), "t1", 1),
            (None, "t1", 1),
        ] {
            let f = running("g8f");
            *f.health.lock().unwrap() = health;
            f.edit(|st| st.tunnel_id = tunnel.into());
            if tunnel.is_empty() {
                f.alive.lock().unwrap().clear();
            }
            start(&f, &opts(), &f.path, None).unwrap();
            assert_eq!(f.count("spawn"), spawned);
            assert!(tunnel.is_empty() || f.count("stopped") == spawned);
            assert_eq!((f.count("kill-tunnel"), f.disk().tunnel_pid), (0, if tunnel.is_empty() { 0 } else { 200 }));
        }
    }

    /// Each command changes its own fields of the file and nothing else.
    #[test]
    fn g8_other_commands_keep_the_rest() {
        for call in ["stop", "supervise", "tunnel", "tunnel asks", "token", "refresh", "no file"] {
            let f = if call.starts_with("tunnel") { stopped("g8o") } else { running("g8o") };
            f.edit(|st| {
                st.pc = "PC".into();
                st.allowed_hosts = vec!["a.example".into()];
                if call == "tunnel asks" {
                    st.url.clear();
                }
                if call == "token" {
                    st.connect_token = jwt(10);
                }
            });
            let mut want = f.disk();
            let x = Path::new("x");
            match call {
                "stop" => {
                    stop(&f, &f.path, 18765, false).unwrap();
                    (want.mcp_pid, want.tunnel_pid) = (0, 0);
                }
                "supervise" => {
                    claim_host(&f, &opts(), &f.path).unwrap();
                    want.mcp_pid = std::process::id();
                }
                "tunnel" | "tunnel asks" => {
                    tunnel_round(&f, x, &setup(), &f.path);
                    want.tunnel_pid = 777;
                    if call == "tunnel asks" {
                        want.url = "https://u.devtunnels.ms".into();
                    }
                }
                "token" | "refresh" => {
                    if call == "token" {
                        token_round(&f, x, &setup(), &f.path);
                    } else {
                        refresh_token(&f, &opts(), &f.path, true).unwrap();
                    }
                    want.connect_token = f.minted.clone();
                }
                _ => {
                    fs::remove_file(&f.path).unwrap();
                    start(&f, &opts(), &f.path, None).unwrap();
                    let secret = f.disk().local_secret;
                    assert!(secret.len() >= 32 && secret != want.local_secret);
                    want = HostState {
                        pc: "PC".into(),
                        tunnel_id: "new".into(),
                        port: 18765,
                        connect_token: f.minted.clone(),
                        url: "https://u.devtunnels.ms".into(),
                        local_secret: secret,
                        ..Default::default()
                    };
                }
            }
            assert_eq!(serde_json::to_value(f.disk()).unwrap(), serde_json::to_value(&want).unwrap(), "{call}");
        }
    }

    #[test]
    fn g9_only_start_follows_config_mode() {
        for direct in [false, true] {
            let mut f = stopped("g9");
            f.cfg_mode = if direct { "devtunnel" } else { "direct" }.into();
            f.edit(|st| (st.transport_mode, st.port) = (if direct { "direct" } else { "" }.into(), 19000));
            // The six-hour schedule: the bridge died and the tunnel still runs.
            *f.alive.lock().unwrap() = if direct { vec![] } else { vec![200] };
            refresh_token(&f, &opts(), &f.path, false).unwrap();
            assert_eq!((f.disk().is_direct(), f.disk().port, f.count("spawn")), (direct, 19000, 1));
            assert_eq!((f.count("kill-tunnel"), f.disk().tunnel_pid), (0, if direct { 0 } else { 200 }));
            let (_, st, ..) = claim_host(&f, &HostOptions { port: 19000, ..opts() }, &f.path).unwrap();
            assert_eq!((st.is_direct(), f.disk().is_direct()), (direct, direct));
            f.edit(|st| (st.mcp_pid, st.tunnel_pid) = (0, 0));
            *f.health.lock().unwrap() = None;
            start(&f, &HostOptions { transport_mode: f.cfg_mode.clone(), ..opts() }, &f.path, None).unwrap();
            assert_eq!(f.disk().is_direct(), !direct);
        }
        // The schedule asks, and never forces, whatever options it was given.
        let f = running("g9c");
        *f.health.lock().unwrap() = None;
        *f.in_use.lock().unwrap() = true;
        let before = f.bytes();
        let e = refresh_token(&f, &HostOptions { force: true, ..opts() }, &f.path, true).unwrap_err();
        assert!(e.contains("--force"), "{e}");
        assert_eq!((f.bytes(), f.runs(100), f.runs(200)), (before, true, true));
        assert_eq!(f.calls(), ["port", "stop 100"]);
        let mut f = Fake::new("g9b");
        f.cfg_mode = "direct".into();
        start(&f, &opts(), &f.path, None).unwrap();
        assert!(f.disk().is_direct());
    }

    #[test]
    fn g10_supervise_holds_the_port_before_it_writes() {
        let f = stopped("g10").on("bind", |f| assert_ne!(f.disk().mcp_pid, std::process::id()));
        let (l, ..) = claim_host(&f, &opts(), &f.path).unwrap();
        assert_eq!(f.disk().mcp_pid, std::process::id());
        // The listener that comes back is the one taken for the requested port, still open.
        let port = l.local_addr().unwrap().port();
        assert_eq!(f.count(&format!("bind 18765 as {}", port)), 1);
        assert!(TcpListener::bind(("127.0.0.1", port)).is_err());
        assert!(RealIo.bind(port).is_err());
        assert_eq!((RealIo.port_wait(), RealIo.ready_wait()), (Duration::from_secs(5), Duration::from_secs(65)));
        assert!(RealIo.bind(0).unwrap().local_addr().unwrap().ip().is_loopback());
        // The port decides who the bridge is: a PID recorded while waiting for it is out of date.
        let g = stopped("g10c").on("bind", |f| f.edit(|st| st.mcp_pid = 101));
        claim_host(&g, &opts(), &g.path).unwrap();
        assert_eq!(g.disk().mcp_pid, std::process::id());
        f.edit(|st| st.mcp_pid = 5);
        f.busy.lock().unwrap().push(18765);
        assert!(claim_host(&f, &opts(), &f.path).is_err());
        assert_eq!(f.disk().mcp_pid, 5);
        f.busy.lock().unwrap().clear();
        for missing in ["exe", "dc"] {
            *f.fails.lock().unwrap() = vec![missing];
            assert!(claim_host(&f, &opts(), &f.path).is_err());
            assert_eq!(f.disk().mcp_pid, 5);
        }
        let f = Fake::new("g10b");
        f.busy.lock().unwrap().push(18765);
        assert!(claim_host(&f, &HostOptions { transport_mode: "direct".into(), ..opts() }, &f.path).is_err());
        assert_eq!(f.files(), 0);
    }

    #[test]
    fn g11_stop_order_and_pids() {
        let f = running("g11").on("stopped", |f| {
            f.edit(|st| st.tunnel_pid = 201);
            f.alive.lock().unwrap().push(201);
        });
        stop(&f, &f.path, 18765, false).unwrap();
        assert_eq!(f.calls(), ["stop 100", "kill 201"]);
        assert_eq!((f.disk().mcp_pid, f.disk().tunnel_pid), (0, 0));
        let f = running("g11b")
            .on("stopped", |f| f.edit(|st| st.mcp_pid = 101))
            .on("kill-tunnel", |f| f.edit(|st| st.tunnel_pid = 202));
        stop(&f, &f.path, 18765, false).unwrap();
        assert_eq!((f.disk().mcp_pid, f.disk().tunnel_pid), (101, 202));
        // `stop` works whatever the host has become meanwhile.
        for edit in OTHER_SETUPS {
            let f = running("g11e").on("stopped", move |f| f.edit(edit));
            stop(&f, &f.path, 18765, false).unwrap();
            assert_eq!((f.disk().tunnel_pid, f.count("kill 200")), (0, 1));
        }
        // Refused: nothing is written and the tunnel lives. Only --force goes on.
        let f = running("g11f");
        *f.in_use.lock().unwrap() = true;
        let before = f.bytes();
        assert!(stop(&f, &f.path, 18765, false).unwrap_err().contains("--force"));
        assert_eq!((f.bytes(), f.runs(100), f.runs(200)), (before, true, true));
        assert_eq!(f.calls(), ["stop 100"]);
        stop(&f, &f.path, 18765, true).unwrap();
        assert_eq!((f.calls()[1..].join(" "), f.disk().mcp_pid, f.disk().tunnel_pid), ("force 100 kill 200".into(), 0, 0));
        // The bridge is asked on its own port, with its own secret. An old file without a port: the one given.
        for (port, given) in [(19000, 18765), (0, 19000)] {
            let f = running("g11g");
            f.edit(|st| (st.port, st.local_secret) = (port, "z".repeat(40)));
            *f.serves.lock().unwrap() = (19000, "z".repeat(40));
            stop(&f, &f.path, given, false).unwrap();
        }
        // `start` forgets the bridge it stopped, and keeps one recorded meanwhile.
        let hung = |n: &str| {
            let f = running(n);
            *f.health.lock().unwrap() = None;
            f
        };
        let f = hung("g11c");
        start(&f, &opts(), &f.path, None).unwrap();
        assert_eq!(f.disk().mcp_pid, 0);
        let f = hung("g11d").on("stopped", |f| f.edit(|st| st.mcp_pid = 101));
        start(&f, &opts(), &f.path, None).unwrap();
        assert_eq!(f.disk().mcp_pid, 101);
        let f = running("g11h").on("kill-tunnel", |f| f.edit(|st| st.tunnel_pid = 202));
        start(&f, &HostOptions { port: 18766, ..opts() }, &f.path, None).unwrap();
        assert_eq!(f.disk().tunnel_pid, 202);
    }

    #[test]
    fn g12_one_tunnel_process() {
        let f = stopped("g12").on("open", |f| f.edit(|st| st.tunnel_pid = 201));
        KILLED.with(|k| k.set(0));
        tunnel_round(&f, Path::new("x"), &setup(), &f.path);
        assert_eq!((KILLED.with(|k| k.get()), f.disk().tunnel_pid), (1, 201));
        let f = running("g12b");
        tunnel_round(&f, Path::new("x"), &setup(), &f.path);
        assert_eq!((f.count("open"), f.disk().tunnel_pid), (0, 200));
        // It looks every five seconds, so it takes no lock that an exit could leave behind.
        assert_eq!(f.count("lock"), 0);
    }

    #[test]
    fn g13_tunnel_pid_first_then_the_url() {
        let f = stopped("g13").on("show", |f| assert_eq!(f.disk().tunnel_pid, 777));
        let t2 = jwt(75_000);
        f.edit(|st| {
            st.url.clear();
            st.connect_token = t2.clone();
        });
        tunnel_round(&f, Path::new("x"), &setup(), &f.path);
        let st = f.disk();
        assert_eq!((st.tunnel_pid, st.url.as_str(), st.connect_token), (777, "https://u.devtunnels.ms", t2));
        // Both places that ask for the address keep one stored meanwhile, and other fields too.
        for by_start in [true, false] {
            for (edit, want) in [
                ((|st| st.url = "https://other".into()) as Edit, "https://other"),
                (|st| st.alias = "B".into(), "https://u.devtunnels.ms"),
            ] {
                let f = stopped("g13b").on("show", move |f| f.edit(edit));
                f.edit(|st| st.url.clear());
                if by_start {
                    assert_eq!(start(&f, &opts(), &f.path, None).unwrap().url, want);
                } else {
                    tunnel_round(&f, Path::new("x"), &setup(), &f.path);
                }
                assert_eq!((f.count("show"), f.disk().url.as_str()), (1, want));
                assert_eq!(f.disk().alias, if want == "https://other" { "A" } else { "B" });
            }
        }
    }

    #[test]
    fn g14_tunnel_pid_is_retried() {
        let held = Arc::new(Mutex::new(None));
        let (a, b) = (held.clone(), held.clone());
        let f = stopped("g14")
            .on("open", move |f| {
                *a.lock().unwrap() = Some(FileLock::acquire(&f.path, LOCK_WAIT).unwrap());
                *f.wait.lock().unwrap() = Duration::from_millis(100);
            })
            .on("pause", move |f| {
                *b.lock().unwrap() = None;
                *f.wait.lock().unwrap() = LOCK_WAIT;
            });
        tunnel_round(&f, Path::new("x"), &setup(), &f.path);
        assert_eq!(f.warned("Tunnel PID not stored yet"), 1);
        assert_eq!(f.disk().tunnel_pid, 777);
    }

    #[test]
    fn g15_token_rules() {
        for minted in [jwt(60_000), "unreadable".to_string()] {
            for step in ["start", "refresh", "rotate"] {
                let run = |f: &Fake| match step {
                    "start" => start(f, &opts(), &f.path, None).map(|_| String::new()),
                    "refresh" => refresh_token(f, &opts(), &f.path, true),
                    _ => Ok(token_round(f, Path::new("x"), &setup(), &f.path)).map(|_| String::new()),
                };
                let old = |f: &Fake| f.edit(|st| st.connect_token = if step == "refresh" { jwt(90_000) } else { jwt(10) });
                let mut f = running("g15");
                f.minted = minted.clone();
                old(&f);
                let out = run(&f).unwrap();
                assert_eq!(f.disk().connect_token, minted);
                assert_eq!((f.count("push"), f.count("spawn")), (1, 0));
                assert!(f.calls().contains(&format!("sync https://u1.devtunnels.ms {}", minted)));
                assert!(step != "refresh" || out.contains("\"Refreshed\":true"));

                // Another writer stored a token first: it wins, and clients get that one.
                let mut f = running("g15b").on("token", |f| f.edit(|st| st.connect_token = "T3".into()));
                f.minted = minted.clone();
                old(&f);
                let out = run(&f).unwrap();
                assert_eq!((f.disk().connect_token.as_str(), f.count("push")), ("T3", 0));
                assert_eq!(f.calls().contains(&"sync https://u1.devtunnels.ms T3".to_string()), step != "rotate");
                assert!(step != "refresh" || out.contains("\"Refreshed\":false"));

                let f = running("g15c");
                old(&f);
                f.fails.lock().unwrap().push("acl");
                assert_eq!(run(&f).is_err(), step != "rotate");
                assert_eq!((f.count("push") + f.synced(), f.warned("Token not rotated")), (0, (step == "rotate") as usize));
            }
        }
        // The same for the tunnel that this very command has just created.
        let f = stopped("g15e").on("token", |f| f.edit(|st| st.connect_token = "T3".into()));
        f.edit(|st| st.tunnel_id.clear());
        start(&f, &opts(), &f.path, None).unwrap();
        assert_eq!((f.disk().connect_token.as_str(), f.count("push")), ("T3", 0));
        // A token that is still good is only handed to the client again.
        for step in ["start", "refresh", "rotate"] {
            let f = running("g15d");
            match step {
                "start" => drop(start(&f, &opts(), &f.path, None).unwrap()),
                "refresh" => drop(refresh_token(&f, &opts(), &f.path, false).unwrap()),
                _ => {
                    token_round(&f, Path::new("x"), &setup(), &f.path);
                    assert_eq!(f.count("lock"), 0);
                }
            }
            assert_eq!((f.count("token"), f.count("push"), f.synced()), (0, 0, (step != "rotate") as usize), "{step}");
        }
    }

    #[test]
    fn g17_client_sync_rules() {
        for st in [
            HostState { transport_mode: "direct".into(), ..host() },
            HostState { url: String::new(), ..host() },
            HostState { connect_token: String::new(), ..host() },
        ] {
            let f = running("g17");
            assert_eq!((sync_client(&f, &st), f.synced()), (0, 0));
        }
        // Another command stores a token or address while `refresh-token` looks at the host.
        let f = running("g17c").on("health", |f| f.edit(|st| st.connect_token = jwt(60_001)));
        refresh_token(&f, &opts(), &f.path, false).unwrap();
        assert!(f.calls().contains(&format!("sync https://u1.devtunnels.ms {}", f.disk().connect_token)));
        // The address may be stored by the tunnel thread after the token: sync uses the last read.
        let f = stopped("g17b").on("spawn", |f| f.edit(|st| st.url = "https://late".into()));
        f.edit(|st| {
            st.url.clear();
            st.connect_token = jwt(10);
        });
        start(&f, &opts(), &f.path, None).unwrap();
        assert!(f.calls().contains(&format!("sync https://late {}", f.minted)));
    }

    /// Real permissions and a real sharing conflict, on files in the test's own directory only.
    #[cfg(windows)]
    #[test]
    fn g16_windows_permissions_and_busy_file() {
        use std::os::windows::fs::OpenOptionsExt;
        let f = Fake::new("g16");
        let write = |port: u16| {
            update_host_state(&RealIo, &f.path, true, |st| {
                st.port = port;
                Ok(true)
            })
        };
        assert_eq!(ACL_TIMEOUT, Duration::from_secs(5));
        for port in [1, 2] {
            write(port).unwrap();
            let saved = f.dir.join(format!("acl{port}.txt"));
            let out = Command::new("icacls.exe").arg(&f.path).arg("/save").arg(&saved).output().unwrap();
            assert!(out.status.success());
            // UTF-16 text with one SDDL line, the same in every display language.
            let raw: Vec<u8> = fs::read(&saved).unwrap().into_iter().filter(|b| *b != 0).collect();
            let sddl = String::from_utf8_lossy(&raw).into_owned();
            assert!(sddl.contains("D:P"), "{sddl}");
            assert_eq!(sddl.matches("(A;;FA;;;").count(), 3, "{sddl}");
            assert_eq!(sddl.matches("(").count(), 3, "{sddl}");
            assert!(sddl.contains(";;;SY)") && sddl.contains(";;;BA)"), "{sddl}");
            // Windows writes the built-in administrator account, which ends in -500, as LA.
            let me = user_sid().unwrap();
            let me = if me.ends_with("-500") { "LA" } else { me };
            assert!(sddl.contains(&format!(";;;{me})")), "{sddl}");
        }
        // Readable by others but not replaceable while this handle is open.
        let hold = || OpenOptions::new().read(true).share_mode(1 | 2).open(&f.path).unwrap();
        let held = hold();
        let other = f.dir.join("other");
        fs::write(&other, "x").unwrap();
        assert!(fs::rename(&other, &f.path).is_err());
        assert!(write(3).is_err());
        assert_eq!((f.disk().port, f.left(".tmp-")), (2, 0));
        // Another writer's handle that closes while the write is being retried.
        let path = f.path.clone();
        let release = thread::spawn(move || {
            while !fs::read_dir(path.parent().unwrap()).unwrap().any(|e| {
                let e = e.unwrap();
                e.file_name().to_string_lossy().contains(".tmp-") && e.metadata().unwrap().len() > 0
            }) {
                thread::sleep(Duration::from_millis(1));
            }
            thread::sleep(Duration::from_millis(150));
            drop(held);
        });
        write(4).unwrap();
        release.join().unwrap();
        assert_eq!((f.disk().port, f.left(".tmp-")), (4, 0));
    }

    #[test]
    fn g21_waits_for_the_end_of_the_host() {
        // A failed check leaves no process behind.
        struct Node(std::process::Child);
        impl Drop for Node {
            fn drop(&mut self) {
                let _ = self.0.kill();
                let _ = self.0.wait();
            }
        }
        // A process with an allowed image name that answers like a host and ends `linger` ms later.
        let host = |status: u16, linger: u32| {
            let js = format!(
                "process.title = 'node'; const s = require('http').createServer((q, r) => {{
                   r.setHeader('X-DKMT-Actual-Computer', {:?});
                   const text = ['dkmt-port-proof-v1', s.address().port, q.headers['x-dkmt-challenge'], {:?}.toLowerCase()].join('\\n');
                   r.setHeader('X-DKMT-Proof', require('crypto').createHmac('sha256', {KEY:?}).update(text).digest('hex'));
                   r.statusCode = q.url === '/shutdown' ? {status} : 200;
                   r.end('{{\"error\":\"Busy\"}}');
                   if (q.url === '/shutdown') setTimeout(() => process.exit(0), {linger});
                 }}).listen(0, '127.0.0.1', () => console.log(s.address().port));",
                local_hostname(), local_hostname()
            );
            let node = crate::bridge::find_node_exe().unwrap();
            let mut child = Node(Command::new(node).args(["-e", &js]).stdout(Stdio::piped()).spawn().unwrap());
            let mut line = String::new();
            BufReader::new(child.0.stdout.take().unwrap()).read_line(&mut line).unwrap();
            (child.0.id(), line.trim().parse::<u16>().unwrap(), child)
        };
        let (pid, port, mut child) = host(200, 900);
        // Its parent does not look after it meanwhile, so on Linux it ends as a zombie.
        RealIo.stop_bridge(pid, port, KEY, false).unwrap();
        assert!(!is_ours(pid, &BRIDGE_IMAGES) && child.0.try_wait().unwrap().is_some());
        for (wait, code, named, want) in [
            (258, Some(259), true, Some("node")),
            (258, Some(0), true, Some("node")),
            (258, Some(0), false, Some("")),
            (258, Some(259), false, None),
            (258, None, false, None),
            (0, Some(0), true, None),
            (u32::MAX, Some(259), true, Some("node")),
            (u32::MAX, Some(0), true, None),
            (u32::MAX, None, true, None),
        ] {
            let image = image_unless_ended(wait, code, named.then(|| "node".to_string()));
            assert_eq!(image.as_deref(), want, "{wait} {code:?} {named}");
        }
        #[cfg(windows)]
        for _ in 0..5 {
            let (pid, port, mut child) = host(200, 0);
            assert!(ask_bridge(port, KEY, "POST /shutdown", SHUTDOWN_ANSWER).is_some());
            while is_ours(pid, &BRIDGE_IMAGES) {}
            assert!(child.0.try_wait().unwrap().is_some(), "counted as ended while it still was ending");
        }
        #[cfg(not(windows))]
        for (state, threads, runs) in [("S", 1, true), ("Z", 2, true), ("Z", 1, false), ("Z", 0, false)] {
            let stat = format!("7 (Node) {state} {}{threads} 0 99", "0 ".repeat(16));
            assert_eq!(image_from_stat(&stat).as_deref(), runs.then_some("node"), "{stat}");
        }
        for (status, says, never) in [(200, "agreed to stop", "did not stop"), (409, "did not stop", "agreed to stop")] {
            let (pid, port, mut child) = host(status, 60_000);
            let t0 = Instant::now();
            let why = stop_bridge(pid, port, KEY, false, Duration::from_millis(200)).unwrap_err();
            assert!(t0.elapsed() < Duration::from_secs(8));
            assert!(is_ours(pid, &BRIDGE_IMAGES));
            assert!(why.contains(says) && !why.contains(never) && why.contains("--force"), "{why}");
            assert!(why.contains(&format!("PID {pid}")), "{why}");
            stop_bridge(pid, port, KEY, true, Duration::ZERO).unwrap();
            child.0.wait().unwrap();
        }

        // The longest close there is: a Desktop Commander that ignores the end of its input.
        let dc = crate::bridge::fake::Fake::new(5_000);
        let deaf = "setInterval(() => {}, 1000); require('readline').createInterface({ input: process.stdin }).on('line', l => {
            const m = JSON.parse(l); if (m.id) console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, result: { tools: [] } })); });";
        fs::write(dc.dir.join("dc.js"), deaf).unwrap();
        assert!(dc.bridge.ensure_ready().is_ok());
        let t0 = Instant::now();
        dc.bridge.close();
        let close = t0.elapsed();
        assert!(close >= CLOSE_GRACE);
        // The spare time is for a slow PC, so what one PC took may use it up.
        assert!(EXIT_WAIT >= 2 * (CLOSE_GRACE + LEAVE_LIMIT) && EXIT_WAIT >= close + LEAVE_LIMIT, "{close:?}");
        assert!(SHUTDOWN_ANSWER >= crate::http_server::DRAIN_LIMIT + Duration::from_secs(10));
    }

    #[test]
    fn a_secret_that_cannot_be_proven_stops_every_start() {
        let opts = HostOptions { port: 1, ..Default::default() };
        for mode in ["devtunnel", "direct"] {
            let k = "k".repeat(32);
            for (secret, ok) in [
                (k.clone(), true),
                ("k".repeat(33), true),
                ("k".repeat(65), true),
                ("!~".repeat(16), true),
                ("k".repeat(31), false),
                ("é".repeat(32), false),
                (format!("{k} k"), false),
                (format!(" {k}"), false),
                (format!("{k}\t"), false),
                (format!("{k}\u{7f}"), false),
            ] {
                let mut st = HostState { local_secret: secret.clone(), ..Default::default() };
                assert_eq!(prepare_state(&RealIo, &opts, mode, KEY, &mut st).is_ok(), ok, "{mode} {secret:?}");
                assert_eq!(st.local_secret, secret, "a stored secret is never changed");
            }
            for none in ["", " "] {
                let mut st = HostState { local_secret: none.to_string(), ..Default::default() };
                assert!(prepare_state(&RealIo, &opts, mode, KEY, &mut st).is_ok() && st.local_secret == KEY);
            }
        }
    }

    #[test]
    fn health_probe_sends_the_secret_only_to_a_bridge() {
        let probe = |reply: String, key: &'static str| {
            let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
            let port = listener.local_addr().unwrap().port();
            let got = Arc::new(Mutex::new(String::new()));
            let log = Arc::clone(&got);
            thread::spawn(move || {
                for mut conn in listener.incoming().flatten() {
                    let mut buf = [0u8; 2048];
                    let n = conn.read(&mut buf).unwrap_or(0);
                    let asked = String::from_utf8_lossy(&buf[..n]).into_owned();
                    let challenge = asked.split("X-DKMT-Challenge: ").nth(1).and_then(|s| s.split('\r').next());
                    let proof = crate::netroute::port_proof(key, port, challenge.unwrap_or(""), &local_hostname());
                    log.lock().unwrap().push_str(&asked);
                    let _ = conn.write_all(reply.replace("X-DKMT-Proof: PROOF\r", &format!("X-DKMT-Proof: {proof}\r")).as_bytes());
                }
            });
            let health = probe_local_health(port, KEY);
            assert!(probe_local_health(port, "").is_none(), "nobody can prove an empty secret");
            let sent = got.lock().unwrap().contains(KEY);
            (health.is_some(), sent)
        };
        let answer = |name: &str| {
            let head = "HTTP/1.1 200 OK\r\nX-DKMT-Actual-Computer: ";
            format!("{}{}\r\nX-DKMT-Proof: PROOF\r\nContent-Length: 11\r\n\r\n{{\"ok\":true}}", head, name)
        };
        assert_eq!(probe(answer(&local_hostname()), KEY), (true, true));
        assert_eq!(probe(answer(&format!("not-{}", local_hostname())), KEY), (false, false));
        assert_eq!(probe("HTTP/1.1 200 OK\r\n\r\n{\"ok\":true}".to_string(), KEY), (false, false));
        // The right name, from a program that does not know the secret or shows nothing.
        assert_eq!(probe(answer(&local_hostname()), "another-key"), (false, false));
        assert_eq!(probe(answer(&local_hostname()).replace("X-DKMT-Proof: PROOF\r\n", ""), KEY), (false, false));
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
