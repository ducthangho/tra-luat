//! Shared primitives for dkmt-router and dkmt-hostd: error type, environment snapshot,
//! config/state directories, strict JSON loading, URL parsing and masking helpers.

use base64::engine::general_purpose::URL_SAFE_NO_PAD;
use base64::Engine as _;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::{BTreeMap, HashSet};
use std::env;
use std::fs;
use std::net::Ipv4Addr;
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

pub const VERSION: &str = "4.2.0";
pub const BUILD_ID: &str = match option_env!("DKMT_BUILD_ID") {
    Some(s) => s,
    None => "source",
};

pub fn version_with_build() -> String {
    format!("{} ({})", VERSION, BUILD_ID)
}

#[derive(Debug, Clone)]
pub struct IdentityError(pub String);

impl std::fmt::Display for IdentityError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.0)
    }
}

impl std::error::Error for IdentityError {}

/// Snapshot of every environment variable that influences routing. The CLI sends it to the
/// daemon with each request, so a long-lived daemon never answers with a stale proxy or config.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct EnvCtx {
    vars: BTreeMap<String, String>,
}

const CTX_KEYS: [&str; 9] = [
    "HTTPS_PROXY",
    "HTTP_PROXY",
    "NO_PROXY",
    "SSL_CERT_FILE",
    "USERPROFILE",
    "HOME",
    "DISPLAY",
    "WAYLAND_DISPLAY",
    "TL_MASTER_KEY",
];

impl EnvCtx {
    pub fn current() -> Self {
        let mut vars = BTreeMap::new();
        for (k_os, v_os) in env::vars_os() {
            let (Ok(k), Ok(v)) = (k_os.into_string(), v_os.into_string()) else {
                continue;
            };
            let up = k.to_ascii_uppercase();
            if up == "DKMT_LOCAL_SECRET" {
                continue;
            }
            if up.starts_with("DKMT_") || CTX_KEYS.contains(&up.as_str()) {
                vars.insert(k, v);
            }
        }
        Self { vars }
    }

    /// Raw lookup (case-insensitive on Windows, like the OS itself).
    pub fn raw(&self, key: &str) -> Option<&str> {
        if let Some(v) = self.vars.get(key) {
            return Some(v.as_str());
        }
        if cfg!(windows) {
            return self
                .vars
                .iter()
                .find(|(k, _)| k.eq_ignore_ascii_case(key))
                .map(|(_, v)| v.as_str());
        }
        None
    }

    /// Lookup that treats blank values as unset.
    pub fn get(&self, key: &str) -> Option<&str> {
        self.raw(key).filter(|v| !v.trim().is_empty())
    }

    pub fn names(&self) -> impl Iterator<Item = &str> {
        self.vars.keys().map(|k| k.as_str())
    }

    pub fn is_on(&self, key: &str) -> bool {
        self.raw(key) == Some("1")
    }

    pub fn home_dir(&self) -> PathBuf {
        self.get("USERPROFILE")
            .or_else(|| self.get("HOME"))
            .map(PathBuf::from)
            .unwrap_or_else(|| PathBuf::from("."))
    }

    /// `DKMT_CONFIG_DIR` or `~/.dkmt`.
    pub fn config_dir(&self) -> PathBuf {
        self.get("DKMT_CONFIG_DIR")
            .map(PathBuf::from)
            .unwrap_or_else(|| self.home_dir().join(".dkmt"))
    }

    /// `DKMT_STATE_DIR` or `~/.dkmt`.
    pub fn state_dir(&self) -> PathBuf {
        self.get("DKMT_STATE_DIR")
            .map(PathBuf::from)
            .unwrap_or_else(|| self.home_dir().join(".dkmt"))
    }

    /// Directory of the installed skill (the one with `SKILL.md`).
    pub fn skill_dir(&self) -> PathBuf {
        if let Some(d) = self.get("DKMT_SKILL_DIR") {
            let p = PathBuf::from(d);
            if p.is_dir() {
                return p;
            }
        }
        let mut found: Vec<PathBuf> = Vec::new();
        if let Ok(exe) = env::current_exe() {
            // <skill>/scripts/dkmt-router.exe or <skill>/dkmt-router.exe
            found.extend(exe.ancestors().skip(1).take(2).map(|d| d.to_path_buf()));
        }
        // build-rust.sh installs into ~/.dkmt/bin, away from the skill it was compiled from.
        #[cfg(unix)]
        found.extend(Path::new(env!("CARGO_MANIFEST_DIR")).ancestors().nth(2).map(|d| d.to_path_buf()));
        found
            .into_iter()
            .find(|d| d.join("SKILL.md").is_file())
            .unwrap_or_else(|| {
                self.home_dir()
                    .join(".agents")
                    .join("skills")
                    .join("dieu-khien-may-tinh")
            })
    }

    /// Where the host supervisor keeps its state on this machine.
    pub fn host_state_path(&self) -> PathBuf {
        let primary = self.state_dir().join("dkmt-host-state.json");
        if self.get("DKMT_STATE_DIR").is_some() || primary.is_file() {
            return primary;
        }
        self.home_dir()
            .join(".gemini")
            .join("config")
            .join("dkmt-host-state.json")
    }
}

pub fn has_control_chars(s: &str) -> bool {
    s.bytes().any(|b| b < 0x20 || b == 0x7f)
}

pub fn assert_no_control_chars(s: &str, label: &str) -> Result<(), IdentityError> {
    if !s.is_empty() && has_control_chars(s) {
        return Err(IdentityError(format!("Control character forbidden in {}", label)));
    }
    Ok(())
}

pub fn assert_header_safe_ascii(s: &str, label: &str) -> Result<(), IdentityError> {
    for b in s.bytes() {
        if !(0x20..=0x7e).contains(&b) {
            return Err(IdentityError(format!(
                "Invalid non-ASCII or control character in {}",
                label
            )));
        }
    }
    Ok(())
}

pub fn is_loopback_host(host: &str) -> bool {
    let h = host.trim().trim_start_matches('[').trim_end_matches(']').to_ascii_lowercase();
    if h == "localhost" || h == "::1" {
        return true;
    }
    if let Ok(ip) = h.parse::<Ipv4Addr>() {
        return ip.octets()[0] == 127;
    }
    false
}

pub struct BasicUrl {
    pub scheme: String,
    pub host: String,
    pub port: u16,
    pub path_and_query: String,
    pub userinfo: Option<(String, String)>,
    pub has_fragment: bool,
    pub has_query: bool,
}

pub fn parse_basic_url(raw: &str) -> Result<BasicUrl, IdentityError> {
    let s = raw.trim();
    let (scheme_raw, rest0) = s
        .split_once("://")
        .ok_or_else(|| IdentityError("Missing URL scheme".to_string()))?;
    let scheme = scheme_raw.to_ascii_lowercase();
    if scheme != "http" && scheme != "https" {
        return Err(IdentityError("Unsupported URL scheme".to_string()));
    }
    let has_fragment = rest0.contains('#');
    let without_frag = rest0.split('#').next().unwrap_or("");
    let (authority, path_part) = match without_frag.find('/') {
        Some(idx) => (&without_frag[..idx], &without_frag[idx..]),
        None => (without_frag, ""),
    };
    if authority.is_empty() {
        return Err(IdentityError("Empty URL host".to_string()));
    }
    if authority.contains('?') {
        return Err(IdentityError("Invalid query in URL authority".to_string()));
    }
    let has_query = path_part.contains('?');
    let (userinfo, hostport) = match authority.rfind('@') {
        Some(at_idx) => {
            let ui = &authority[..at_idx];
            let hp = &authority[at_idx + 1..];
            let (u, p) = match ui.split_once(':') {
                Some((u, p)) => (u.to_string(), p.to_string()),
                None => (ui.to_string(), String::new()),
            };
            (Some((u, p)), hp)
        }
        None => (None, authority),
    };

    let (host, port_opt) = if hostport.starts_with('[') {
        let end = hostport
            .find(']')
            .ok_or_else(|| IdentityError("Unclosed IPv6 bracket in URL".to_string()))?;
        let h = &hostport[1..end];
        let after = &hostport[end + 1..];
        let p = if after.is_empty() {
            None
        } else if let Some(p_str) = after.strip_prefix(':') {
            let parsed = p_str
                .parse::<u16>()
                .map_err(|_| IdentityError("Invalid URL port".to_string()))?;
            if parsed == 0 {
                return Err(IdentityError("Invalid URL port 0".to_string()));
            }
            Some(parsed)
        } else {
            return Err(IdentityError("Invalid characters after IPv6 host".to_string()));
        };
        (h.to_string(), p)
    } else if let Some((h, p_str)) = hostport.rsplit_once(':') {
        if h.contains(':') {
            return Err(IdentityError("Unbracketed IPv6 host in URL".to_string()));
        }
        let parsed = p_str
            .parse::<u16>()
            .map_err(|_| IdentityError("Invalid URL port".to_string()))?;
        if parsed == 0 {
            return Err(IdentityError("Invalid URL port 0".to_string()));
        }
        (h.to_string(), Some(parsed))
    } else {
        (hostport.to_string(), None)
    };

    if host.is_empty() || host.chars().any(|c| c.is_whitespace()) {
        return Err(IdentityError("Invalid URL host".to_string()));
    }
    let default_port = if scheme == "https" { 443 } else { 80 };
    let port = port_opt.unwrap_or(default_port);
    let path_and_query = if path_part.is_empty() {
        "/".to_string()
    } else {
        path_part.to_string()
    };

    Ok(BasicUrl {
        scheme,
        host,
        port,
        path_and_query,
        userinfo,
        has_fragment,
        has_query,
    })
}

pub fn validate_endpoint_url(raw: &str, label: &str) -> Result<String, IdentityError> {
    let trimmed = raw.trim();
    if trimmed.is_empty() {
        return Ok(String::new());
    }
    assert_header_safe_ascii(trimmed, label)?;
    let parsed = parse_basic_url(trimmed)
        .map_err(|_| IdentityError(format!("Invalid {} URL", label)))?;
    if parsed.userinfo.is_some() || parsed.has_fragment {
        return Err(IdentityError(format!(
            "Credentials or fragment forbidden in {} URL",
            label
        )));
    }
    if parsed.scheme == "http" && !is_loopback_host(&parsed.host) {
        return Err(IdentityError(format!("Remote {} must use https://", label)));
    }
    Ok(trimmed.trim_end_matches('/').to_string())
}

pub fn looks_like_non_path_config(val: &str) -> bool {
    if val.starts_with('\u{feff}') {
        return true;
    }
    if val
        .chars()
        .any(|c| matches!(c, '\r' | '\n' | '\0' | '{' | '}' | '[' | ']' | '"' | '\''))
    {
        return true;
    }
    let t = val.trim();
    if t.is_empty() || t.contains("://") {
        return true;
    }
    let bytes = t.as_bytes();
    for (idx, &b) in bytes.iter().enumerate() {
        if b == b':' {
            let is_win_drive = idx == 1
                && bytes[0].is_ascii_alphabetic()
                && bytes.get(2).is_some_and(|&c| c == b'\\' || c == b'/');
            if !is_win_drive {
                return true;
            }
        }
    }
    false
}

/// Strict JSON duplicate-key validator (including case-insensitive inside top-level `devices` map).
pub fn assert_no_duplicate_json_keys(
    text: &str,
    label: &str,
    check_devices_case_dups: bool,
) -> Result<(), IdentityError> {
    let chars: Vec<char> = text.chars().collect();
    let n = chars.len();
    let mut i = 0usize;

    fn skip_ws(chars: &[char], i: &mut usize) {
        while *i < chars.len() && matches!(chars[*i], ' ' | '\t' | '\r' | '\n') {
            *i += 1;
        }
    }

    fn parse_str(chars: &[char], i: &mut usize, label: &str) -> Result<String, IdentityError> {
        if *i >= chars.len() || chars[*i] != '"' {
            return Err(IdentityError(format!("Invalid JSON in {}", label)));
        }
        *i += 1;
        let mut out = String::new();
        while *i < chars.len() {
            let ch = chars[*i];
            if ch == '"' {
                *i += 1;
                return Ok(out);
            }
            if ch == '\\' {
                *i += 1;
                if *i >= chars.len() {
                    return Err(IdentityError(format!("Invalid JSON escape in {}", label)));
                }
                let esc = chars[*i];
                match esc {
                    '"' => out.push('"'),
                    '\\' => out.push('\\'),
                    '/' => out.push('/'),
                    'b' => out.push('\u{0008}'),
                    'f' => out.push('\u{000c}'),
                    'n' => out.push('\n'),
                    'r' => out.push('\r'),
                    't' => out.push('\t'),
                    'u' => {
                        if *i + 4 >= chars.len() {
                            return Err(IdentityError(format!("Invalid unicode escape in {}", label)));
                        }
                        let hex: String = chars[*i + 1..=*i + 4].iter().collect();
                        let code = u16::from_str_radix(&hex, 16)
                            .map_err(|_| IdentityError(format!("Invalid unicode escape in {}", label)))?;
                        if let Some(c) = char::from_u32(code as u32) {
                            out.push(c);
                        }
                        *i += 4;
                    }
                    _ => return Err(IdentityError(format!("Invalid escape in {}", label))),
                }
            } else {
                out.push(ch);
            }
            *i += 1;
        }
        Err(IdentityError(format!("Unterminated JSON string in {}", label)))
    }

    fn parse_val(
        chars: &[char],
        i: &mut usize,
        depth: usize,
        in_devices_map: bool,
        label: &str,
        check_devices_case_dups: bool,
    ) -> Result<(), IdentityError> {
        skip_ws(chars, i);
        if *i >= chars.len() {
            return Err(IdentityError(format!("Unexpected EOF in {}", label)));
        }
        match chars[*i] {
            '{' => {
                *i += 1;
                skip_ws(chars, i);
                if *i < chars.len() && chars[*i] == '}' {
                    *i += 1;
                    return Ok(());
                }
                let mut seen = HashSet::new();
                let mut seen_lower = HashSet::new();
                loop {
                    skip_ws(chars, i);
                    let key = parse_str(chars, i, label)?;
                    if !seen.insert(key.clone()) {
                        return Err(IdentityError(format!("Duplicate key in {}", label)));
                    }
                    if in_devices_map && check_devices_case_dups {
                        let kl = key.trim().to_ascii_lowercase();
                        if !seen_lower.insert(kl) {
                            return Err(IdentityError(
                                "Duplicate device alias (case-insensitive) in tunnels config".to_string(),
                            ));
                        }
                    }
                    skip_ws(chars, i);
                    if *i >= chars.len() || chars[*i] != ':' {
                        return Err(IdentityError(format!("Expected ':' in {}", label)));
                    }
                    *i += 1;
                    let child_in_dev = depth == 0 && key == "devices";
                    parse_val(chars, i, depth + 1, child_in_dev, label, check_devices_case_dups)?;
                    skip_ws(chars, i);
                    if *i < chars.len() && chars[*i] == ',' {
                        *i += 1;
                        continue;
                    }
                    if *i < chars.len() && chars[*i] == '}' {
                        *i += 1;
                        break;
                    }
                    return Err(IdentityError(format!("Expected ',' or '}}' in {}", label)));
                }
                Ok(())
            }
            '[' => {
                *i += 1;
                skip_ws(chars, i);
                if *i < chars.len() && chars[*i] == ']' {
                    *i += 1;
                    return Ok(());
                }
                loop {
                    parse_val(chars, i, depth + 1, false, label, check_devices_case_dups)?;
                    skip_ws(chars, i);
                    if *i < chars.len() && chars[*i] == ',' {
                        *i += 1;
                        continue;
                    }
                    if *i < chars.len() && chars[*i] == ']' {
                        *i += 1;
                        break;
                    }
                    return Err(IdentityError(format!("Expected ',' or ']' in {}", label)));
                }
                Ok(())
            }
            '"' => {
                let _ = parse_str(chars, i, label)?;
                Ok(())
            }
            _ => {
                let start = *i;
                while *i < chars.len()
                    && !matches!(chars[*i], ' ' | '\t' | '\r' | '\n' | ',' | ']' | '}')
                {
                    *i += 1;
                }
                if *i == start {
                    return Err(IdentityError(format!("Unexpected token in {}", label)));
                }
                Ok(())
            }
        }
    }

    parse_val(&chars, &mut i, 0, false, label, check_devices_case_dups)?;
    skip_ws(&chars, &mut i);
    if i != n {
        return Err(IdentityError(format!("Trailing characters in {}", label)));
    }
    Ok(())
}

pub fn load_json_text(raw_text: &str, label: &str, check_devices_case_dups: bool) -> Result<Value, IdentityError> {
    let clean = raw_text.strip_prefix('\u{feff}').unwrap_or(raw_text);
    assert_no_duplicate_json_keys(clean, label, check_devices_case_dups)?;
    serde_json::from_str::<Value>(clean)
        .map_err(|_| IdentityError(format!("Invalid JSON in {}", label)))
}

pub fn load_json_file(path: &Path, label: &str, check_devices_case_dups: bool) -> Result<Value, IdentityError> {
    let text = fs::read_to_string(path)
        .map_err(|_| IdentityError(format!("{} file not found or unreadable", label)))?;
    load_json_text(&text, label, check_devices_case_dups)
}

pub fn load_json_env_or_path(
    raw_val: &str,
    label: &str,
    check_devices_case_dups: bool,
) -> Result<(Value, Option<PathBuf>), IdentityError> {
    // A BOM is normal in a file but means a mangled value in an environment variable.
    if raw_val.starts_with('\u{feff}') {
        return Err(IdentityError(format!("Invalid JSON in {}", label)));
    }
    if looks_like_non_path_config(raw_val) {
        return Ok((load_json_text(raw_val, label, check_devices_case_dups)?, None));
    }
    let path = PathBuf::from(raw_val.trim());
    let value = load_json_file(&path, label, check_devices_case_dups)?;
    Ok((value, Some(path)))
}

/// `abcd1234-18765.asse.devtunnels.ms` -> `abcd***.devtunnels.ms`. Loopback stays readable.
pub fn mask_host(host: &str) -> String {
    let h = host.trim();
    if h.is_empty() {
        return String::new();
    }
    if is_loopback_host(h) {
        return h.to_string();
    }
    let labels: Vec<&str> = h.split('.').collect();
    // A short first label would be readable in full, so show just its first letter.
    let shown = if labels[0].len() > 6 { 4 } else { 1 };
    let head: String = labels[0].chars().take(shown).collect();
    if labels.len() >= 3 && h.len() > 12 {
        return format!("{}***.{}", head, labels[labels.len() - 2..].join("."));
    }
    "***".to_string()
}

pub fn mask_url(url: &str) -> String {
    match parse_basic_url(url) {
        Ok(u) => {
            let default = if u.scheme == "https" { 443 } else { 80 };
            let port = if u.port == default {
                String::new()
            } else {
                format!(":{}", u.port)
            };
            let cred = if u.userinfo.is_some() { "***@" } else { "" };
            format!("{}://{}{}{}", u.scheme, cred, mask_host(&u.host), port)
        }
        Err(_) if url.trim().is_empty() => String::new(),
        Err(_) => "***".to_string(),
    }
}

/// `exp` claim of a JWT in epoch seconds, when the token is a readable JWT.
pub fn jwt_exp(token: &str) -> Option<f64> {
    let pay_b64 = token.split('.').nth(1)?;
    let bytes = URL_SAFE_NO_PAD.decode(pay_b64.trim_end_matches('=')).ok()?;
    serde_json::from_slice::<Value>(&bytes).ok()?.get("exp")?.as_f64()
}

pub fn now_epoch_f64() -> f64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs_f64())
        .unwrap_or(0.0)
}

/// Computer names match when equal ignoring case, or when one side is the 15-character NetBIOS
/// truncation of the other's longer DNS hostname (4.1 hosts reported the NetBIOS form).
pub fn computer_names_match(a: &str, b: &str) -> bool {
    let (a, b) = (a.trim(), b.trim());
    if a.is_empty() || b.is_empty() {
        return false;
    }
    if a.eq_ignore_ascii_case(b) {
        return true;
    }
    let (short, long) = if a.len() < b.len() { (a, b) } else { (b, a) };
    short.len() == 15
        && long.len() > 15
        && long.is_char_boundary(15)
        && long[..15].eq_ignore_ascii_case(short)
}

/// Resolve an exported symbol at runtime, so no MinGW import library is needed.
#[cfg(windows)]
pub fn load_symbol(dll: &'static [u8], name: &'static [u8]) -> Option<*mut core::ffi::c_void> {
    extern "system" {
        fn LoadLibraryA(name: *const u8) -> *mut core::ffi::c_void;
        fn GetProcAddress(h: *mut core::ffi::c_void, name: *const u8) -> *mut core::ffi::c_void;
    }
    assert!(dll.ends_with(b"\0") && name.ends_with(b"\0"));
    // SAFETY: both arguments are NUL-terminated static byte strings (asserted above).
    let p = unsafe {
        let h = LoadLibraryA(dll.as_ptr());
        if h.is_null() {
            return None;
        }
        GetProcAddress(h, name.as_ptr())
    };
    (!p.is_null()).then_some(p)
}

#[cfg(windows)]
fn dns_hostname() -> Option<String> {
    type GetComputerNameExWFn = unsafe extern "system" fn(i32, *mut u16, *mut u32) -> i32;
    const COMPUTER_NAME_DNS_HOSTNAME: i32 = 1;
    let p = load_symbol(b"kernel32.dll\0", b"GetComputerNameExW\0")?;
    let mut buf = [0u16; 512];
    let mut len = buf.len() as u32;
    // SAFETY: the type matches the documented Win32 prototype and `len` holds the buffer size.
    let ok = unsafe {
        let f: GetComputerNameExWFn = core::mem::transmute(p);
        f(COMPUTER_NAME_DNS_HOSTNAME, buf.as_mut_ptr(), &mut len)
    };
    if ok == 0 || len == 0 {
        return None;
    }
    Some(String::from_utf16_lossy(&buf[..len as usize]).trim().to_string())
}

#[cfg(not(windows))]
fn dns_hostname() -> Option<String> {
    fs::read_to_string("/proc/sys/kernel/hostname")
        .ok()
        .map(|s| s.trim().to_string())
}

/// Full DNS hostname (the same value as Node's `os.hostname()`), else `COMPUTERNAME`.
pub fn local_hostname() -> String {
    if let Some(h) = dns_hostname().filter(|s| !s.is_empty()) {
        return h;
    }
    for key in ["COMPUTERNAME", "HOSTNAME"] {
        if let Ok(v) = env::var(key) {
            if !v.trim().is_empty() {
                return v.trim().to_string();
            }
        }
    }
    std::process::Command::new("hostname")
        .output()
        .ok()
        .and_then(|o| String::from_utf8(o.stdout).ok())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or_else(|| "UNKNOWN-PC".to_string())
}

/// Newline scanner that never looks at the same byte twice, so a 10 MB line costs O(n).
#[derive(Default)]
pub struct LineScanner {
    buf: Vec<u8>,
    start: usize,
    scanned: usize,
}

impl LineScanner {
    pub fn push(&mut self, chunk: &[u8]) {
        if self.start > 0 {
            self.buf.drain(..self.start);
            self.scanned -= self.start;
            self.start = 0;
        }
        self.buf.extend_from_slice(chunk);
    }

    /// Next complete line without its `\n` (and without one trailing `\r`).
    pub fn next_line(&mut self) -> Option<Vec<u8>> {
        match self.buf[self.scanned..].iter().position(|&b| b == b'\n') {
            Some(off) => {
                let end = self.scanned + off;
                let line = strip_cr(&self.buf[self.start..end]).to_vec();
                self.start = end + 1;
                self.scanned = self.start;
                Some(line)
            }
            None => {
                self.scanned = self.buf.len();
                None
            }
        }
    }

    /// Unterminated final line at end of stream.
    pub fn take_rest(&mut self) -> Option<Vec<u8>> {
        let rest = strip_cr(&self.buf[self.start..]).to_vec();
        *self = Self::default();
        (!rest.is_empty()).then_some(rest)
    }
}

fn strip_cr(line: &[u8]) -> &[u8] {
    line.strip_suffix(b"\r").unwrap_or(line)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn netbios_truncation_matches_only_an_exact_15_char_prefix() {
        assert!(computer_names_match("asus-laptop", "ASUS-LAPTOP"));
        assert!(computer_names_match("WORKSTATION-OFF", "workstation-office-01"));
        assert!(!computer_names_match("WORKSTATION", "WORKSTATION-OFFICE-01"));
        assert!(!computer_names_match("DESKTOP-A", "DESKTOP-B"));
        assert!(!computer_names_match("", ""));
    }

    #[test]
    fn masks_hosts_and_credentials() {
        assert_eq!(mask_host("abcd1234-18765.asse.devtunnels.ms"), "abcd***.devtunnels.ms");
        assert_eq!(
            mask_url("http://u:p@proxy.corp.example:8080"),
            "http://***@p***.corp.example:8080"
        );
        assert_eq!(mask_host("nas.example.com"), "n***.example.com");
        assert_eq!(mask_host("10.0.0.5"), "***");
        assert_eq!(mask_url("http://127.0.0.1:18765"), "http://127.0.0.1:18765");
    }

    #[test]
    fn line_scanner_splits_across_chunks() {
        let mut s = LineScanner::default();
        s.push(b"ab");
        assert!(s.next_line().is_none());
        s.push(b"c\r\nde\n\nrest");
        assert_eq!(s.next_line().unwrap(), b"abc");
        assert_eq!(s.next_line().unwrap(), b"de");
        assert_eq!(s.next_line().unwrap(), b"");
        assert!(s.next_line().is_none());
        s.push(b"!\r");
        assert_eq!(s.take_rest().unwrap(), b"rest!");
        assert!(s.take_rest().is_none());
    }
}
