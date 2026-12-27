//! Proxy selection (config, environment, WinINET), dead-proxy cooldown, and TCP connects whose
//! DNS lookup and per-address attempts all respect one deadline.

use crate::appconfig::{ProxyMode, ProxySettings};
use crate::basics::{is_loopback_host, parse_basic_url, EnvCtx, IdentityError};
use crate::sha256::{generate_random_secret_hex, hmac_sha256, timing_safe_equal_secret};
use base64::engine::general_purpose::STANDARD;
use base64::Engine as _;
use std::collections::HashMap;
use std::io::{self, Read, Write};
use std::net::{IpAddr, SocketAddr, TcpStream, ToSocketAddrs, UdpSocket};
use std::sync::{mpsc, Mutex, OnceLock};
use std::thread;
use std::time::{Duration, Instant};

const MAX_COOLDOWN: Duration = Duration::from_secs(300);

pub struct ProxyRoute {
    pub host: String,
    pub port: u16,
    pub auth_header: Option<String>,
    pub cache_key: String,
    pub raw_url: String,
    pub source: &'static str,
    /// Only `auto` mode may fall back to a direct connection.
    pub may_go_direct: bool,
    pub connect_timeout: Duration,
    pub cooldown: Duration,
}

pub enum Route {
    Direct(&'static str),
    Proxy(ProxyRoute),
}

fn percent_decode(input: &str) -> Result<String, IdentityError> {
    let err = || IdentityError("Invalid proxy percent-encoding".to_string());
    let bytes = input.as_bytes();
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'%' {
            let hex = bytes.get(i + 1..i + 3).ok_or_else(err)?;
            let hex = std::str::from_utf8(hex).map_err(|_| err())?;
            out.push(u8::from_str_radix(hex, 16).map_err(|_| err())?);
            i += 3;
        } else {
            out.push(bytes[i]);
            i += 1;
        }
    }
    String::from_utf8(out)
        .map_err(|_| IdentityError("Invalid UTF-8 in proxy credentials".to_string()))
}

/// Validate a proxy URL. Error texts never contain any part of the URL.
pub fn parse_proxy_url(raw: &str) -> Result<ProxyRoute, IdentityError> {
    let trimmed = raw.trim();
    if trimmed.bytes().any(|b| !(0x20..=0x7e).contains(&b)) {
        return Err(IdentityError("Invalid character in proxy URL".to_string()));
    }
    let normalized = if trimmed.contains("://") {
        trimmed.to_string()
    } else {
        format!("http://{}", trimmed)
    };
    let px = parse_basic_url(&normalized)
        .map_err(|_| IdentityError("Invalid proxy URL or unsupported scheme".to_string()))?;
    if px.scheme != "http" || px.has_fragment || px.has_query || px.path_and_query != "/" {
        return Err(IdentityError(
            "Invalid proxy URL (only plain http://host:port proxy supported)".to_string(),
        ));
    }
    let auth_header = match px.userinfo {
        Some((u, p)) => {
            let pair = format!("{}:{}", percent_decode(&u)?, percent_decode(&p)?);
            Some(format!("Basic {}", STANDARD.encode(pair.as_bytes())))
        }
        None => None,
    };
    Ok(ProxyRoute {
        cache_key: format!("{}:{}", px.host.to_ascii_lowercase(), px.port),
        host: px.host,
        port: px.port,
        auth_header,
        raw_url: normalized,
        source: "config",
        may_go_direct: false,
        connect_timeout: Duration::from_millis(800),
        cooldown: Duration::from_secs(45),
    })
}

fn bypass_entry_matches(entry_raw: &str, host_l: &str, port: u16) -> bool {
    let entry = entry_raw.trim().to_ascii_lowercase();
    if entry.is_empty() {
        return false;
    }
    if entry == "*" {
        return true;
    }
    let mut entry_host = entry.as_str();
    let mut entry_port: Option<u16> = None;
    if entry.starts_with('[') {
        if let Some(end) = entry.find(']') {
            entry_host = &entry[1..end];
            entry_port = entry[end + 1..].strip_prefix(':').and_then(|p| p.parse().ok());
        }
    } else if entry.matches(':').count() == 1 {
        if let Some((h, ps)) = entry.rsplit_once(':') {
            if let Ok(p) = ps.parse::<u16>() {
                entry_host = h;
                entry_port = Some(p);
            }
        }
    }
    if entry_port.is_some_and(|p| p != port) {
        return false;
    }
    if entry_host.contains('*') {
        return glob_match(entry_host, host_l);
    }
    let bare = entry_host.strip_prefix('.').unwrap_or(entry_host);
    host_l == bare || host_l.ends_with(&format!(".{}", bare))
}

fn glob_match(pattern: &str, text: &str) -> bool {
    let parts: Vec<&str> = pattern.split('*').collect();
    let mut rest = text;
    for (i, part) in parts.iter().enumerate() {
        if i == 0 {
            match rest.strip_prefix(part) {
                Some(r) => rest = r,
                None => return false,
            }
        } else if i == parts.len() - 1 {
            return rest.ends_with(part);
        } else {
            match rest.find(part) {
                Some(p) => rest = &rest[p + part.len()..],
                None => return false,
            }
        }
    }
    rest.is_empty()
}

/// Raw WinINET values of the current user.
#[derive(Default, Clone)]
pub struct SystemProxy {
    pub enabled: bool,
    pub server: String,
    pub bypass: String,
    pub pac: bool,
}

impl SystemProxy {
    /// `host:port` for everything, or the `https=` / `http=` entry of a per-scheme list.
    pub fn server_for(&self, scheme: &str) -> Option<&str> {
        if !self.enabled {
            return None;
        }
        let s = self.server.trim();
        if !s.contains('=') {
            return (!s.is_empty()).then_some(s);
        }
        s.split(';').find_map(|part| {
            let (k, v) = part.split_once('=')?;
            (k.trim().eq_ignore_ascii_case(scheme) && !v.trim().is_empty()).then_some(v.trim())
        })
    }

    pub fn bypasses(&self, host: &str, port: u16) -> bool {
        let host_l = host.to_ascii_lowercase();
        self.bypass.split(';').any(|raw| {
            let e = raw.trim();
            if e.eq_ignore_ascii_case("<local>") {
                return !host_l.contains('.') && !host_l.contains(':');
            }
            let e = e.split_once("://").map(|(_, r)| r).unwrap_or(e);
            // WinINET entries without a wildcard are exact names.
            if e.contains('*') {
                bypass_entry_matches(e, &host_l, port)
            } else {
                !e.is_empty() && e.eq_ignore_ascii_case(&host_l)
            }
        })
    }
}

#[cfg(not(windows))]
pub fn read_system_proxy() -> SystemProxy {
    SystemProxy::default()
}

#[cfg(windows)]
pub fn read_system_proxy() -> SystemProxy {
    use crate::basics::load_symbol;
    use core::ffi::c_void;
    type OpenFn = unsafe extern "system" fn(*mut c_void, *const u16, u32, u32, *mut *mut c_void) -> i32;
    type QueryFn = unsafe extern "system" fn(
        *mut c_void,
        *const u16,
        *mut u32,
        *mut u32,
        *mut u8,
        *mut u32,
    ) -> i32;
    type CloseFn = unsafe extern "system" fn(*mut c_void) -> i32;
    const DLL: &[u8] = b"advapi32.dll\0";
    const HKCU: *mut c_void = 0x8000_0001u32 as i32 as isize as *mut c_void;
    const KEY_QUERY_VALUE: u32 = 1;

    let (Some(open), Some(query), Some(close)) = (
        load_symbol(DLL, b"RegOpenKeyExW\0"),
        load_symbol(DLL, b"RegQueryValueExW\0"),
        load_symbol(DLL, b"RegCloseKey\0"),
    ) else {
        return SystemProxy::default();
    };
    let wide = |s: &str| -> Vec<u16> { s.encode_utf16().chain(Some(0)).collect() };
    let mut out = SystemProxy::default();
    // SAFETY: function types match the Win32 prototypes, every string is NUL-terminated, and
    // each query passes the exact byte size of its buffer.
    unsafe {
        let open: OpenFn = core::mem::transmute(open);
        let query: QueryFn = core::mem::transmute(query);
        let close: CloseFn = core::mem::transmute(close);
        let path = wide("Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings");
        let mut key: *mut c_void = core::ptr::null_mut();
        if open(HKCU, path.as_ptr(), 0, KEY_QUERY_VALUE, &mut key) != 0 {
            return out;
        }
        let read = |name: &str| -> Option<(u32, Vec<u8>)> {
            let n = wide(name);
            let mut kind = 0u32;
            let mut size = 0u32;
            let null = core::ptr::null_mut();
            if query(key, n.as_ptr(), null, &mut kind, core::ptr::null_mut(), &mut size) != 0
                || size == 0
                || size > 65_536
            {
                return None;
            }
            let mut buf = vec![0u8; size as usize];
            if query(key, n.as_ptr(), null, &mut kind, buf.as_mut_ptr(), &mut size) != 0 {
                return None;
            }
            buf.truncate(size as usize);
            Some((kind, buf))
        };
        let text = |name: &str| -> String {
            match read(name) {
                Some((1 | 2, b)) => {
                    let u: Vec<u16> = b
                        .chunks_exact(2)
                        .map(|c| u16::from_le_bytes([c[0], c[1]]))
                        .take_while(|&c| c != 0)
                        .collect();
                    String::from_utf16_lossy(&u)
                }
                _ => String::new(),
            }
        };
        out.enabled = matches!(read("ProxyEnable"), Some((4, b)) if b.first() == Some(&1));
        out.server = text("ProxyServer");
        out.bypass = text("ProxyOverride");
        out.pac = !text("AutoConfigURL").trim().is_empty();
        close(key);
    }
    out
}

/// Decide how to reach `scheme://host:port`. Loopback never uses a proxy, whatever is configured.
/// An invalid proxy URL that would apply to this target is an error, not a silent bypass.
pub fn choose_route(
    cfg: &ProxySettings,
    env: &EnvCtx,
    scheme: &str,
    host: &str,
    port: u16,
) -> Result<Route, IdentityError> {
    if is_loopback_host(host) {
        return Ok(Route::Direct("loopback"));
    }
    if cfg.mode == ProxyMode::Direct {
        return Ok(Route::Direct("mode_direct"));
    }
    let host_l = host.trim_matches(|c| c == '[' || c == ']').to_ascii_lowercase();
    if cfg.no_proxy.iter().any(|e| bypass_entry_matches(e, &host_l, port)) {
        return Ok(Route::Direct("no_proxy"));
    }
    let finish = |raw: &str, source: &'static str, may_go_direct: bool| {
        parse_proxy_url(raw).map(|mut p| {
            p.source = source;
            p.may_go_direct = may_go_direct;
            p.connect_timeout = Duration::from_millis(cfg.connect_timeout_ms);
            p.cooldown = Duration::from_secs(cfg.cooldown_sec);
            Route::Proxy(p)
        })
    };
    if cfg.mode == ProxyMode::Manual {
        if cfg.url.is_empty() {
            return Err(IdentityError(
                "proxy.mode is manual but proxy.url is empty".to_string(),
            ));
        }
        return finish(&cfg.url, if cfg.from_device { "device" } else { "config" }, false);
    }

    let env_bypass = env
        .get("NO_PROXY")
        .or_else(|| env.get("no_proxy"))
        .is_some_and(|l| l.split(',').any(|e| bypass_entry_matches(e, &host_l, port)));
    if env_bypass {
        return Ok(Route::Direct("no_proxy"));
    }
    if !cfg.url.is_empty() {
        return finish(&cfg.url, if cfg.from_device { "device" } else { "config" }, true);
    }
    let env_keys: &[&str] = if scheme == "https" {
        &["HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"]
    } else {
        &["HTTP_PROXY", "http_proxy"]
    };
    if let Some(raw) = env_keys.iter().find_map(|k| env.get(k)) {
        return finish(raw, "env", true);
    }
    if cfg.use_system_proxy {
        let sys = read_system_proxy();
        if let Some(server) = sys.server_for(scheme) {
            if sys.bypasses(&host_l, port) {
                return Ok(Route::Direct("system_bypass"));
            }
            // A malformed system value is outside this tool's control, so it is ignored.
            if let Ok(route) = finish(server, "system", true) {
                return Ok(route);
            }
        }
    }
    Ok(Route::Direct("no_proxy_configured"))
}

struct Cooldown {
    until: Instant,
    period: Duration,
    network: Option<IpAddr>,
}

fn cooldowns() -> &'static Mutex<HashMap<String, Cooldown>> {
    static MAP: OnceLock<Mutex<HashMap<String, Cooldown>>> = OnceLock::new();
    MAP.get_or_init(|| Mutex::new(HashMap::new()))
}

/// Address of the interface used for the default route. Connecting a UDP socket sends nothing.
fn local_network() -> Option<IpAddr> {
    let s = UdpSocket::bind("0.0.0.0:0").ok()?;
    s.connect("192.0.2.1:9").ok()?;
    s.local_addr().ok().map(|a| a.ip())
}

/// Remaining cooldown of a dead proxy. Moving to another network clears it.
pub fn cooldown_remaining(key: &str) -> Option<Duration> {
    let mut map = cooldowns().lock().ok()?;
    let entry = map.get(key)?;
    let left = entry.until.checked_duration_since(Instant::now())?;
    if entry.network != local_network() {
        map.remove(key);
        return None;
    }
    Some(left)
}

/// Start a cooldown, doubling the previous one up to five minutes.
pub fn cooldown_mark(key: &str, base: Duration) {
    if base.is_zero() {
        return;
    }
    if let Ok(mut map) = cooldowns().lock() {
        let period = match map.get(key) {
            Some(prev) => (prev.period * 2).min(MAX_COOLDOWN),
            None => base.min(MAX_COOLDOWN),
        };
        let entry = Cooldown {
            until: Instant::now() + period,
            period,
            network: local_network(),
        };
        map.insert(key.to_string(), entry);
    }
}

pub fn cooldown_clear(key: &str) {
    if let Ok(mut map) = cooldowns().lock() {
        map.remove(key);
    }
}

#[derive(Default, Clone, Copy)]
pub struct ConnectTimings {
    pub dns_ms: f64,
    pub tcp_ms: f64,
    pub proxy_ms: f64,
    pub tls_ms: f64,
}

fn resolve(host: &str, port: u16, timeout: Duration) -> Result<Vec<SocketAddr>, String> {
    if let Ok(ip) = host.parse::<IpAddr>() {
        return Ok(vec![SocketAddr::new(ip, port)]);
    }
    let (tx, rx) = mpsc::channel();
    let name = host.to_string();
    // getaddrinfo has no timeout of its own; an abandoned lookup ends by itself.
    thread::spawn(move || {
        let _ = tx.send((name.as_str(), port).to_socket_addrs().map(|it| it.collect::<Vec<_>>()));
    });
    match rx.recv_timeout(timeout) {
        Ok(Ok(addrs)) if !addrs.is_empty() => Ok(addrs),
        Ok(Ok(_)) => Err("connection_error: NoResolvedAddresses".to_string()),
        Ok(Err(_)) => Err("connection_error: DnsResolutionFailed".to_string()),
        Err(_) => Err("devtunnel_timeout".to_string()),
    }
}

/// Connect within `timeout` in total. The budget is split between the remaining addresses, so an
/// unreachable first address (often IPv6) cannot consume all of it.
pub fn connect_tcp(
    host: &str,
    port: u16,
    timeout: Duration,
    timings: &mut ConnectTimings,
) -> Result<TcpStream, String> {
    let start = Instant::now();
    let addrs = resolve(host, port, timeout)?;
    timings.dns_ms = start.elapsed().as_secs_f64() * 1000.0;
    let tcp_start = Instant::now();
    let mut last: Option<io::Error> = None;
    let total = addrs.len();
    for (i, addr) in addrs.iter().enumerate() {
        let left = timeout.saturating_sub(start.elapsed());
        if left.is_zero() {
            break;
        }
        let share = (left / (total - i) as u32).max(Duration::from_millis(1));
        match TcpStream::connect_timeout(addr, share) {
            Ok(sock) => {
                let _ = sock.set_nodelay(true);
                timings.tcp_ms = tcp_start.elapsed().as_secs_f64() * 1000.0;
                return Ok(sock);
            }
            Err(e) => last = Some(e),
        }
    }
    match last {
        Some(e) if e.kind() != io::ErrorKind::TimedOut => {
            Err(format!("connection_error: {:?}", e.kind()))
        }
        _ => Err("devtunnel_timeout".to_string()),
    }
}

/// Lower-case computer name the bridge on this loopback port puts on every reply, its refusal of
/// a request without the secret included. Ask this before sending the secret: a dead host leaves
/// its state file behind, and something else may own the port by now.
///
/// Same rules as `_port_owner` in dc-router.py: a well-formed HTTP answer that carries one name,
/// complete within `limit` however slowly it trickles in.
///
/// The name alone proves nothing, so the port must also prove that it knows `secret`, by `port_proof`
/// over a fresh challenge. The secret itself is not sent here. Without a usable secret nobody can prove anything.
pub fn port_owner(port: u16, secret: &str, limit: Duration) -> Option<String> {
    const CONNECT: Duration = Duration::from_millis(250);
    const MAX_HEAD: usize = 16 * 1024;
    if !usable_secret(secret) {
        return None;
    }
    let deadline = Instant::now() + limit;
    let mut stream = TcpStream::connect_timeout(&([127, 0, 0, 1], port).into(), CONNECT).ok()?;
    stream.set_write_timeout(Some(CONNECT)).ok()?;
    let challenge = generate_random_secret_hex();
    let ask = format!(
        "GET /health HTTP/1.1\r\nHost: 127.0.0.1:{}\r\n{}: {}\r\nConnection: close\r\n\r\n",
        port, CHALLENGE_HEADER, challenge
    );
    stream.write_all(ask.as_bytes()).ok()?;

    let mut head = Vec::new();
    let mut chunk = [0u8; 4096];
    let end = loop {
        if let Some(end) = head.windows(4).position(|w| w == b"\r\n\r\n") {
            break end;
        }
        let left = deadline.checked_duration_since(Instant::now()).filter(|d| !d.is_zero())?;
        stream.set_read_timeout(Some(left)).ok()?;
        let n = stream.read(&mut chunk).ok()?;
        if n == 0 || head.len() > MAX_HEAD {
            return None;
        }
        head.extend_from_slice(&chunk[..n]);
    };
    let (owner, proof) = owner_in_head(&String::from_utf8_lossy(&head[..end]))?;
    timing_safe_equal_secret(&proof, &port_proof(secret, port, &challenge, &owner)).then_some(owner)
}

pub const CHALLENGE_HEADER: &str = "X-DKMT-Challenge";
pub const PROOF_HEADER: &str = "X-DKMT-Proof";

/// At least 32 characters, all visible ASCII: long enough not to be found by trying, and the same text in
/// every header and file, however a reader trims it. Same in the Python, Node and PowerShell parts.
pub fn usable_secret(secret: &str) -> bool {
    secret.len() >= 32 && secret.bytes().all(|b| b.is_ascii_graphic())
}

/// What only a bridge that knows `secret` can answer. The port is part of it, so that a program on
/// another port cannot pass on the answer of the real bridge. Same in the Python, Node and PowerShell parts.
pub fn port_proof(secret: &str, port: u16, challenge: &str, pc: &str) -> String {
    let text = format!("dkmt-port-proof-v1\n{}\n{}\n{}", port, challenge, pc.trim().to_lowercase());
    hmac_sha256(secret.as_bytes(), text.as_bytes()).iter().map(|b| format!("{:02x}", b)).collect()
}

/// The one name in the head, in lower case, and the proof, which may be empty.
fn owner_in_head(head: &str) -> Option<(String, String)> {
    let mut lines = head.split("\r\n");
    let status = lines.next()?.strip_prefix("HTTP/1.")?.as_bytes();
    let is_http = matches!(status, [b'0' | b'1', b' ', b'2'..=b'5', b'0'..=b'9', b'0'..=b'9', rest @ ..]
        if rest.first().map_or(true, |b| *b == b' '));
    if !is_http {
        return None;
    }
    let (mut owner, mut proof): (Option<String>, String) = (None, String::new());
    for line in lines {
        let (key, value) = line.split_once(':')?;
        if key.is_empty() || key != key.trim() {
            return None;
        }
        if key.eq_ignore_ascii_case(PROOF_HEADER) {
            proof = value.trim().to_string();
        }
        if key.eq_ignore_ascii_case("x-dkmt-actual-computer") {
            for name in value.split(',').map(|v| v.trim().to_lowercase()) {
                if owner.get_or_insert_with(|| name.clone()) != &name {
                    return None;
                }
            }
        }
    }
    owner.filter(|name| !name.is_empty()).map(|name| (name, proof))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sys(server: &str, bypass: &str) -> SystemProxy {
        SystemProxy {
            enabled: true,
            server: server.into(),
            bypass: bypass.into(),
            pac: false,
        }
    }

    #[test]
    fn wininet_server_formats() {
        assert_eq!(sys("proxy:8080", "").server_for("https"), Some("proxy:8080"));
        let split = sys("http=a:1;https=b:2;socks=c:3", "");
        assert_eq!(split.server_for("https"), Some("b:2"));
        assert_eq!(split.server_for("http"), Some("a:1"));
        assert_eq!(sys("socks=c:3", "").server_for("https"), None);
        let mut off = sys("proxy:8080", "");
        off.enabled = false;
        assert_eq!(off.server_for("https"), None);
    }

    #[test]
    fn wininet_bypass_list() {
        let s = sys("p:1", "<local>;*.corp.example;10.*;exact.example");
        assert!(s.bypasses("intranet", 443));
        assert!(s.bypasses("a.corp.example", 443));
        assert!(!s.bypasses("corp.example", 443));
        assert!(s.bypasses("10.1.2.3", 443));
        assert!(s.bypasses("EXACT.example", 443));
        assert!(!s.bypasses("sub.exact.example", 443));
        assert!(!s.bypasses("x.devtunnels.ms", 443));
    }

    #[test]
    fn proxy_url_validation_never_echoes_the_url() {
        for bad in [
            "http://u:s3cret#x@h:1",
            "http://h:1/#frag",
            "socks5://h:1",
            "http://h:1/path",
            "http://u:%ZZ@h:1",
            "http://h:0",
            "http://h\n:1",
        ] {
            let err = parse_proxy_url(bad).err().expect(bad).0;
            assert!(!err.contains("s3cret"), "{err}");
        }
        let ok = parse_proxy_url("user:p%40ss@Proxy.Example:8080").unwrap();
        assert_eq!((ok.host.as_str(), ok.port), ("Proxy.Example", 8080));
        assert_eq!(ok.cache_key, "proxy.example:8080");
        assert_eq!(ok.auth_header.unwrap(), format!("Basic {}", STANDARD.encode("user:p@ss")));
    }

    #[test]
    fn route_rules() {
        let env = EnvCtx::default();
        let mut cfg = ProxySettings {
            use_system_proxy: false,
            ..Default::default()
        };
        let pick = |c: &ProxySettings, h: &str| choose_route(c, &env, "https", h, 443);
        assert!(matches!(pick(&cfg, "a.example"), Ok(Route::Direct("no_proxy_configured"))));
        cfg.mode = ProxyMode::Manual;
        assert!(pick(&cfg, "a.example").is_err());
        assert!(matches!(pick(&cfg, "127.0.0.1"), Ok(Route::Direct("loopback"))));
        cfg.url = "http://p:1".into();
        cfg.no_proxy = vec![".skip.example".into()];
        assert!(matches!(pick(&cfg, "x.skip.example"), Ok(Route::Direct("no_proxy"))));
        assert!(matches!(pick(&cfg, "a.example"), Ok(Route::Proxy(p)) if !p.may_go_direct));
        cfg.mode = ProxyMode::Auto;
        assert!(matches!(pick(&cfg, "a.example"), Ok(Route::Proxy(p)) if p.may_go_direct));
    }

    #[test]
    fn cooldown_doubles_and_clears() {
        let key = "unit-test:1";
        cooldown_mark(key, Duration::from_secs(45));
        assert!(cooldown_remaining(key).unwrap() <= Duration::from_secs(45));
        cooldown_mark(key, Duration::from_secs(45));
        assert!(cooldown_remaining(key).unwrap() > Duration::from_secs(80));
        for _ in 0..5 {
            cooldown_mark(key, Duration::from_secs(45));
        }
        assert!(cooldown_remaining(key).unwrap() <= MAX_COOLDOWN);
        cooldown_clear(key);
        assert!(cooldown_remaining(key).is_none());
    }
}
