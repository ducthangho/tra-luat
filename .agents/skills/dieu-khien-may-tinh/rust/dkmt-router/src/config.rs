use base64::engine::general_purpose::URL_SAFE_NO_PAD;
use base64::Engine as _;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::env;
use std::fs;
use std::net::Ipv4Addr;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::{Mutex, OnceLock};
use std::time::{SystemTime, UNIX_EPOCH};

pub const EXIT_OK: i32 = 0;
pub const EXIT_TOOL_ERROR: i32 = 1;
pub const EXIT_IDENTITY_ERROR: i32 = 2;
pub const EXIT_WRONG_PC: i32 = 3;
pub const EXIT_OUTCOME_UNKNOWN: i32 = 4;
pub const EXIT_TRANSPORT_ERROR: i32 = 10;
pub const EXIT_FALLBACK_REQUIRED: i32 = 20;

#[derive(Debug, Clone)]
pub struct IdentityError(pub String);

impl std::fmt::Display for IdentityError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.0)
    }
}

impl std::error::Error for IdentityError {}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Device {
    pub alias: String,
    pub name: String,
    #[serde(rename = "deviceId")]
    pub device_id: String,
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
pub struct TunnelEntry {
    pub alias: String,
    pub name: String,
    pub url: String,
    pub token: String,
    #[serde(rename = "localSecret")]
    pub local_secret: String,
    #[serde(rename = "fallbackMcpUrl")]
    pub fallback_mcp_url: String,
    #[serde(rename = "fallbackMcpToken")]
    pub fallback_mcp_token: String,
    #[serde(rename = "tunnelId")]
    pub tunnel_id: String,
    #[serde(skip)]
    pub source_file: String,
}

#[derive(Debug, Clone, Default)]
pub struct TunnelsConfig {
    pub tunnels: HashMap<String, TunnelEntry>,
    pub global_fallback_url: String,
    pub global_fallback_token: String,
}

static REFRESHED_TOKENS: OnceLock<Mutex<HashMap<String, (String, String)>>> = OnceLock::new();

fn refreshed_cache() -> &'static Mutex<HashMap<String, (String, String)>> {
    REFRESHED_TOKENS.get_or_init(|| Mutex::new(HashMap::new()))
}

pub fn home_dir() -> PathBuf {
    if let Ok(h) = env::var("USERPROFILE") {
        if !h.trim().is_empty() {
            return PathBuf::from(h);
        }
    }
    if let Ok(h) = env::var("HOME") {
        if !h.trim().is_empty() {
            return PathBuf::from(h);
        }
    }
    PathBuf::from(".")
}

pub fn skill_dir() -> PathBuf {
    if let Ok(d) = env::var("DKMT_SKILL_DIR") {
        let p = PathBuf::from(d);
        if p.is_dir() {
            return p;
        }
    }
    if let Ok(exe) = env::current_exe() {
        if let Some(parent) = exe.parent() {
            // Check <skill>/scripts/dkmt-router.exe or <skill>/bin/dkmt-router.exe
            if let Some(grand) = parent.parent() {
                if grand.join("SKILL.md").is_file() {
                    return grand.to_path_buf();
                }
            }
            if parent.join("SKILL.md").is_file() {
                return parent.to_path_buf();
            }
        }
    }
    home_dir().join(".agents").join("skills").join("dieu-khien-may-tinh")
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

fn load_json_text(raw_text: &str, label: &str, check_devices_case_dups: bool) -> Result<Value, IdentityError> {
    let clean = raw_text.strip_prefix('\u{feff}').unwrap_or(raw_text);
    assert_no_duplicate_json_keys(clean, label, check_devices_case_dups)?;
    serde_json::from_str::<Value>(clean)
        .map_err(|_| IdentityError(format!("Invalid JSON in {}", label)))
}

fn load_json_file(path: &Path, label: &str, check_devices_case_dups: bool) -> Result<Value, IdentityError> {
    let text = fs::read_to_string(path)
        .map_err(|_| IdentityError(format!("{} file not found or unreadable", label)))?;
    load_json_text(&text, label, check_devices_case_dups)
}

fn load_json_env_or_path(
    raw_val: &str,
    label: &str,
    check_devices_case_dups: bool,
) -> Result<(Value, Option<PathBuf>), IdentityError> {
    let trimmed = raw_val.trim_start_matches('\u{feff}').trim();
    if trimmed.starts_with('{') || trimmed.starts_with('[') {
        let v = load_json_text(raw_val, label, check_devices_case_dups)?;
        return Ok((v, None));
    }
    if looks_like_non_path_config(raw_val) {
        let v = load_json_text(raw_val, label, check_devices_case_dups)?;
        return Ok((v, None));
    }
    let p = PathBuf::from(raw_val);
    if p.is_file() {
        let v = load_json_file(&p, label, check_devices_case_dups)?;
        let abs = fs::canonicalize(&p).unwrap_or(p);
        return Ok((v, Some(abs)));
    }
    let v = load_json_text(raw_val, label, check_devices_case_dups)?;
    Ok((v, None))
}

pub fn load_devices(devices_file: Option<&str>) -> Result<(Vec<Device>, bool), IdentityError> {
    let default_ref = skill_dir().join("references").join("devices.json");
    let default_home = home_dir().join(".gemini").join("config").join("dkmt-devices.json");

    let raw_val = if let Some(df) = devices_file {
        load_json_file(Path::new(df), "devices config", false)?
    } else if let Ok(env_dev) = env::var("DKMT_DEVICES_JSON") {
        if !env_dev.is_empty() {
            load_json_env_or_path(&env_dev, "devices config", false)?.0
        } else {
            return Ok((Vec::new(), false));
        }
    } else if default_ref.is_file() {
        load_json_file(&default_ref, "devices config", false)?
    } else if default_home.is_file() {
        load_json_file(&default_home, "devices config", false)?
    } else {
        return Ok((Vec::new(), false));
    };

    let arr = if let Some(a) = raw_val.as_array() {
        a
    } else if let Some(obj) = raw_val.as_object() {
        obj.get("devices")
            .and_then(|v| v.as_array())
            .ok_or_else(|| IdentityError("Invalid devices.json structure".to_string()))?
    } else {
        return Err(IdentityError("Invalid devices.json structure".to_string()));
    };

    if arr.is_empty() {
        return Err(IdentityError("No devices defined in devices config".to_string()));
    }

    let mut seen_alias = HashSet::new();
    let mut seen_name = HashSet::new();
    let mut seen_id = HashSet::new();
    let mut devices = Vec::with_capacity(arr.len());

    for item in arr {
        let obj = item
            .as_object()
            .ok_or_else(|| IdentityError("Invalid device entry in devices config".to_string()))?;
        let alias = obj
            .get("alias")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        let name = obj
            .get("name")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        let device_id = obj
            .get("deviceId")
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        if alias.is_empty() || name.is_empty() || device_id.is_empty() {
            return Err(IdentityError(
                "Device entry missing alias, name, or deviceId".to_string(),
            ));
        }
        assert_no_control_chars(&alias, "device alias")?;
        assert_no_control_chars(&name, "device name")?;
        assert_no_control_chars(&device_id, "deviceId")?;

        let ak = alias.to_ascii_lowercase();
        let nk = name.to_ascii_lowercase();
        let ik = device_id.to_ascii_lowercase();
        if !seen_alias.insert(ak) || !seen_name.insert(nk) || !seen_id.insert(ik) {
            return Err(IdentityError(
                "Duplicate alias, name, or deviceId in devices config".to_string(),
            ));
        }
        devices.push(Device {
            alias,
            name,
            device_id,
        });
    }

    Ok((devices, true))
}

pub fn load_tunnels(
    tunnels_file: Option<&str>,
    known_devices: &[Device],
) -> Result<TunnelsConfig, IdentityError> {
    let alt_home = home_dir().join(".dkmt").join("dkmt-devtunnels.json");
    let def_home = home_dir().join(".gemini").join("config").join("dkmt-devtunnels.json");

    let mut source_file = String::new();
    let data = if let Some(tf) = tunnels_file {
        let p = PathBuf::from(tf);
        let v = load_json_file(&p, "tunnels config", true)?;
        source_file = fs::canonicalize(&p).unwrap_or(p).to_string_lossy().to_string();
        v
    } else if let Ok(env_tun) = env::var("DKMT_TUNNELS_JSON") {
        if !env_tun.is_empty() {
            let (v, sf) = load_json_env_or_path(&env_tun, "tunnels config", true)?;
            if let Some(p) = sf {
                source_file = p.to_string_lossy().to_string();
            }
            v
        } else {
            Value::Object(serde_json::Map::new())
        }
    } else if alt_home.is_file() {
        let v = load_json_file(&alt_home, "tunnels config", true)?;
        source_file = fs::canonicalize(&alt_home)
            .unwrap_or(alt_home)
            .to_string_lossy()
            .to_string();
        v
    } else if def_home.is_file() {
        let v = load_json_file(&def_home, "tunnels config", true)?;
        source_file = fs::canonicalize(&def_home)
            .unwrap_or(def_home)
            .to_string_lossy()
            .to_string();
        v
    } else {
        Value::Object(serde_json::Map::new())
    };

    let obj = data
        .as_object()
        .ok_or_else(|| IdentityError("Invalid tunnels JSON format".to_string()))?;

    let global_fallback_url = validate_endpoint_url(
        obj.get("fallbackMcpUrl").and_then(|v| v.as_str()).unwrap_or(""),
        "fallbackMcpUrl",
    )?;
    let global_fallback_token = obj
        .get("fallbackMcpToken")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();
    assert_header_safe_ascii(&global_fallback_token, "fallbackMcpToken")?;

    let mut by_alias: HashMap<String, TunnelEntry> = HashMap::new();
    if let Some(dev_val) = obj.get("devices") {
        if !dev_val.is_null() {
            let dev_map = dev_val
                .as_object()
                .ok_or_else(|| IdentityError("Invalid tunnels JSON format".to_string()))?;
            for (k, v) in dev_map {
                let alias = k.trim().to_string();
                if alias.is_empty() {
                    return Err(IdentityError("Empty device alias in tunnels config".to_string()));
                }
                let entry_obj = v
                    .as_object()
                    .ok_or_else(|| IdentityError("Invalid tunnel entry in tunnels config".to_string()))?;
                let alias_l = alias.to_ascii_lowercase();
                if by_alias.contains_key(&alias_l) {
                    return Err(IdentityError(
                        "Duplicate device alias (case-insensitive) in tunnels config".to_string(),
                    ));
                }
                let name = entry_obj
                    .get("name")
                    .and_then(|x| x.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let url = validate_endpoint_url(
                    entry_obj.get("url").and_then(|x| x.as_str()).unwrap_or(""),
                    "tunnel url",
                )?;
                let mut token = entry_obj
                    .get("token")
                    .and_then(|x| x.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let local_secret = entry_obj
                    .get("localSecret")
                    .and_then(|x| x.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let fallback_mcp_url = validate_endpoint_url(
                    entry_obj
                        .get("fallbackMcpUrl")
                        .and_then(|x| x.as_str())
                        .unwrap_or(""),
                    "device fallbackMcpUrl",
                )?;
                let fallback_mcp_token = entry_obj
                    .get("fallbackMcpToken")
                    .and_then(|x| x.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let tunnel_id = entry_obj
                    .get("tunnelId")
                    .and_then(|x| x.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();

                assert_no_control_chars(&name, "tunnel device name")?;
                assert_header_safe_ascii(&token, "tunnel token")?;
                assert_header_safe_ascii(&local_secret, "localSecret")?;
                assert_header_safe_ascii(&fallback_mcp_token, "device fallbackMcpToken")?;
                assert_no_control_chars(&tunnel_id, "tunnelId")?;

                if let Ok(guard) = refreshed_cache().lock() {
                    if let Some((cached_url, cached_tok)) = guard.get(&alias_l) {
                        if cached_url == &url {
                            token = cached_tok.clone();
                        }
                    }
                }

                by_alias.insert(
                    alias_l,
                    TunnelEntry {
                        alias,
                        name,
                        url,
                        token,
                        local_secret,
                        fallback_mcp_url,
                        fallback_mcp_token,
                        tunnel_id,
                        source_file: source_file.clone(),
                    },
                );
            }
        }
    }

    let mut aliases_to_check: HashSet<String> = by_alias.keys().cloned().collect();
    for d in known_devices {
        aliases_to_check.insert(d.alias.to_ascii_lowercase());
    }
    for (ek, _) in env::vars() {
        for suffix in ["_URL", "_NAME"] {
            if ek.starts_with("DKMT_") && ek.ends_with(suffix) {
                let mid = &ek["DKMT_".len()..ek.len() - suffix.len()];
                let mid_l = mid.to_ascii_lowercase();
                if !mid.is_empty()
                    && mid_l != "fallback_mcp"
                    && mid_l != "tunnels"
                    && mid_l != "devices"
                {
                    aliases_to_check.insert(mid_l);
                }
            }
        }
    }

    for alias_l in aliases_to_check {
        let prefix = format!("DKMT_{}_", alias_l.to_ascii_uppercase());
        let env_url = env::var(format!("{}URL", prefix)).unwrap_or_default().trim().to_string();
        let env_tok = env::var(format!("{}TOKEN", prefix)).unwrap_or_default().trim().to_string();
        let env_sec = env::var(format!("{}SECRET", prefix)).unwrap_or_default().trim().to_string();
        let env_name = env::var(format!("{}NAME", prefix)).unwrap_or_default().trim().to_string();

        if !env_url.is_empty() || !env_tok.is_empty() || !env_sec.is_empty() || !env_name.is_empty() {
            let mut cur = by_alias.remove(&alias_l).unwrap_or_else(|| TunnelEntry {
                alias: alias_l.to_ascii_uppercase(),
                ..Default::default()
            });
            if !env_url.is_empty() {
                cur.url = validate_endpoint_url(&env_url, "tunnel url")?;
            }
            if !env_tok.is_empty() {
                assert_header_safe_ascii(&env_tok, "tunnel token")?;
                cur.token = env_tok;
            }
            if !env_sec.is_empty() {
                assert_header_safe_ascii(&env_sec, "localSecret")?;
                cur.local_secret = env_sec;
            }
            if !env_name.is_empty() {
                assert_no_control_chars(&env_name, "tunnel device name")?;
                cur.name = env_name;
            }
            by_alias.insert(alias_l, cur);
        }
    }

    let mut seen_tunnel_names = HashSet::new();
    for entry in by_alias.values() {
        let nl = entry.name.trim().to_ascii_lowercase();
        if !nl.is_empty() && !seen_tunnel_names.insert(nl) {
            return Err(IdentityError(
                "Duplicate device name (case-insensitive) in tunnels config".to_string(),
            ));
        }
    }

    Ok(TunnelsConfig {
        tunnels: by_alias,
        global_fallback_url,
        global_fallback_token,
    })
}

pub fn resolve_device(
    target: &str,
    devices: &[Device],
    tunnels: &HashMap<String, TunnelEntry>,
    has_devices_source: bool,
) -> Result<Device, IdentityError> {
    let needle = target.trim().to_ascii_lowercase();
    if needle.is_empty() {
        return Err(IdentityError("Missing target device".to_string()));
    }

    let matches: Vec<&Device> = devices
        .iter()
        .filter(|d| {
            d.alias.to_ascii_lowercase() == needle
                || d.name.to_ascii_lowercase() == needle
                || d.device_id.to_ascii_lowercase() == needle
        })
        .collect();

    if matches.len() == 1 {
        let matched = matches[0];
        if let Some(tun) = tunnels.get(&matched.alias.to_ascii_lowercase()) {
            if !tun.name.is_empty() && !tun.name.eq_ignore_ascii_case(&matched.name) {
                return Err(IdentityError(format!(
                    "Device name mismatch between devices config and tunnels config for {}",
                    matched.alias
                )));
            }
        }
        return Ok(matched.clone());
    }
    if matches.len() > 1 {
        return Err(IdentityError("Ambiguous device match".to_string()));
    }

    if !has_devices_source {
        let t_matches: Vec<&TunnelEntry> = tunnels
            .values()
            .filter(|t| {
                t.alias.to_ascii_lowercase() == needle
                    || (!t.name.is_empty() && t.name.to_ascii_lowercase() == needle)
            })
            .collect();
        if t_matches.len() == 1 {
            let t = t_matches[0];
            if t.name.is_empty() {
                return Err(IdentityError(format!(
                    "Tunnel entry for {} missing computer name",
                    t.alias
                )));
            }
            return Ok(Device {
                alias: t.alias.clone(),
                name: t.name.clone(),
                device_id: String::new(),
            });
        }
        if t_matches.len() > 1 {
            return Err(IdentityError("Ambiguous device match".to_string()));
        }
    }

    Err(IdentityError(
        "Unknown device target (exact alias or configured name required)".to_string(),
    ))
}

pub fn collect_secrets(devices: &[Device], tun_cfg: &TunnelsConfig) -> Vec<String> {
    let mut out = Vec::new();
    let mut push_sec = |s: &str| {
        let t = s.trim();
        if t.len() >= 6 && !out.iter().any(|x| x == t) {
            out.push(t.to_string());
        }
    };
    for d in devices {
        push_sec(&d.device_id);
    }
    push_sec(&tun_cfg.global_fallback_url);
    push_sec(&tun_cfg.global_fallback_token);
    for t in tun_cfg.tunnels.values() {
        push_sec(&t.url);
        push_sec(&t.token);
        push_sec(&t.local_secret);
        push_sec(&t.fallback_mcp_url);
        push_sec(&t.fallback_mcp_token);
    }
    for key in ["HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"] {
        if let Ok(pv) = env::var(key) {
            if !pv.trim().is_empty() {
                push_sec(&pv);
                if let Some((_, rest)) = pv.split_once("://") {
                    if let Some((userinfo, _)) = rest.rfind('@').map(|idx| (&rest[..idx], &rest[idx + 1..])) {
                        push_sec(userinfo);
                        if let Some((_, pw)) = userinfo.split_once(':') {
                            push_sec(pw);
                        }
                    }
                }
            }
        }
    }
    out.sort_by(|a, b| b.len().cmp(&a.len()));
    out
}

pub fn sanitize_text(text: &str, secrets: &[String]) -> String {
    let mut res = text.to_string();
    for s in secrets {
        if !s.is_empty() && res.contains(s) {
            res = res.replace(s, "[REDACTED]");
        }
    }
    res
}

pub fn sanitize_value(val: &Value, secrets: &[String]) -> Value {
    match val {
        Value::String(s) => Value::String(sanitize_text(s, secrets)),
        Value::Array(arr) => Value::Array(arr.iter().map(|v| sanitize_value(v, secrets)).collect()),
        Value::Object(map) => {
            let mut out = serde_json::Map::new();
            for (k, v) in map {
                out.insert(k.clone(), sanitize_value(v, secrets));
            }
            Value::Object(out)
        }
        _ => val.clone(),
    }
}

pub fn build_tunnel_headers(tun: &TunnelEntry, expected_pc: Option<&str>) -> Vec<(String, String)> {
    let mut headers = vec![
        ("Accept".to_string(), "application/json, text/event-stream".to_string()),
        ("X-Tunnel-Authorization".to_string(), format!("tunnel {}", tun.token)),
        ("X-Tunnel-Skip-AntiPhishing-Page".to_string(), "true".to_string()),
    ];
    if !tun.local_secret.is_empty() {
        headers.push(("X-DKMT-Secret".to_string(), tun.local_secret.clone()));
    }
    if let Some(pc) = expected_pc {
        if !pc.is_empty() {
            headers.push(("X-DKMT-Expected-Computer".to_string(), pc.to_string()));
        }
    }
    headers
}

pub fn jwt_is_expiring(token: &str, margin_sec: u64) -> bool {
    let mut parts = token.split('.');
    let _hdr = parts.next();
    let Some(pay_b64) = parts.next() else {
        return false;
    };
    let Ok(bytes) = URL_SAFE_NO_PAD.decode(pay_b64.trim_end_matches('=')) else {
        return false;
    };
    let Ok(val) = serde_json::from_slice::<Value>(&bytes) else {
        return false;
    };
    let Some(exp) = val.get("exp").and_then(|v| v.as_f64()) else {
        return false;
    };
    let now = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_secs_f64())
        .unwrap_or(0.0);
    exp <= now + (margin_sec as f64)
}

pub fn extract_tunnel_id_for_refresh(tun: &TunnelEntry) -> Option<String> {
    let exp_tid = tun.tunnel_id.trim();
    if !exp_tid.is_empty() && exp_tid.contains('.') && exp_tid.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '.') {
        return Some(exp_tid.to_ascii_lowercase());
    }
    let parsed = parse_basic_url(&tun.url).ok()?;
    if parsed.scheme != "https" {
        return None;
    }
    let host_l = parsed.host.to_ascii_lowercase();
    let suffix = ".devtunnels.ms";
    if !host_l.ends_with(suffix) {
        return None;
    }
    let without_dom = &host_l[..host_l.len() - suffix.len()];
    let (id_port, cluster) = without_dom.rsplit_once('.')?;
    let (tid_base, port_str) = id_port.rsplit_once('-')?;
    if tid_base.is_empty() || cluster.is_empty() || !port_str.chars().all(|c| c.is_ascii_digit()) {
        return None;
    }
    Some(format!("{}.{}", tid_base, cluster))
}

fn find_devtunnel_cli() -> Option<PathBuf> {
    let exe_name = if cfg!(windows) { "devtunnel.exe" } else { "devtunnel" };
    let local = home_dir().join(".local").join("bin").join(exe_name);
    if local.is_file() {
        return Some(local);
    }
    if let Ok(path_var) = env::var("PATH") {
        let sep = if cfg!(windows) { ';' } else { ':' };
        for dir in path_var.split(sep) {
            if dir.trim().is_empty() {
                continue;
            }
            let cand = Path::new(dir).join(exe_name);
            if cand.is_file() {
                return Some(cand);
            }
        }
    }
    None
}

fn persist_refreshed_token_to_file(source_file: &str, alias: &str, new_token: &str) {
    if source_file.is_empty() {
        return;
    }
    let p = Path::new(source_file);
    if !p.is_file() {
        return;
    }
    let Ok(raw_text) = fs::read_to_string(p) else {
        return;
    };
    let clean = raw_text.strip_prefix('\u{feff}').unwrap_or(&raw_text);
    let Ok(mut root) = serde_json::from_str::<Value>(clean) else {
        return;
    };
    let mut updated = false;
    if let Some(devs) = root.get_mut("devices").and_then(|v| v.as_object_mut()) {
        for (k, v) in devs.iter_mut() {
            if k.trim().eq_ignore_ascii_case(alias) {
                if let Some(obj) = v.as_object_mut() {
                    obj.insert("token".to_string(), Value::String(new_token.to_string()));
                    updated = true;
                    break;
                }
            }
        }
    }
    if !updated {
        return;
    }
    if let Ok(serialized) = serde_json::to_string_pretty(&root) {
        let tmp = p.with_extension(format!("tmp-{}", std::process::id()));
        if fs::write(&tmp, format!("{}\n", serialized)).is_ok() {
            let _ = fs::rename(&tmp, p);
        }
        let _ = fs::remove_file(&tmp);
    }
}

pub fn try_auto_refresh_tunnel_token(tun: &mut TunnelEntry, secrets: &mut Vec<String>) -> bool {
    if env::var("DKMT_DISABLE_TOKEN_AUTOREFRESH").ok().as_deref() == Some("1") {
        return false;
    }
    let Some(tid) = extract_tunnel_id_for_refresh(tun) else {
        return false;
    };
    let Some(exe) = find_devtunnel_cli() else {
        return false;
    };

    let mut cmd = Command::new(exe);
    cmd.args(["token", &tid, "--scopes", "connect", "--json"])
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());

    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }

    let Ok(output) = cmd.output() else {
        return false;
    };
    if !output.status.success() {
        return false;
    }
    let stdout = String::from_utf8_lossy(&output.stdout);
    let Some(brace_idx) = stdout.find('{') else {
        return false;
    };
    let mut deserializer = serde_json::Deserializer::from_str(&stdout[brace_idx..]).into_iter::<Value>();
    let Some(Ok(obj)) = deserializer.next() else {
        return false;
    };
    let new_tok = obj
        .get("token")
        .or_else(|| obj.get("accessToken"))
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();

    if new_tok.is_empty() || new_tok == tun.token || assert_header_safe_ascii(&new_tok, "token").is_err() {
        return false;
    }

    tun.token = new_tok.clone();
    if !tun.alias.is_empty() {
        if let Ok(mut guard) = refreshed_cache().lock() {
            guard.insert(
                tun.alias.to_ascii_lowercase(),
                (tun.url.clone(), new_tok.clone()),
            );
        }
    }
    if !secrets.iter().any(|x| x == &new_tok) {
        secrets.push(new_tok.clone());
    }
    persist_refreshed_token_to_file(&tun.source_file, &tun.alias, &new_tok);
    true
}
