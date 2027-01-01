//! Device identities, tunnel entries, secrets redaction and connect-token refresh.

pub use crate::appconfig::{parse_transport_mode, AppConfig};
pub use crate::basics::*;
use crate::cloud;
use crate::netroute::{port_owner, usable_secret};
use crate::osutil::{atomic_write_private, find_executable, run_with_timeout, verify_microsoft_signature, FileLock};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::{Arc, Mutex, OnceLock};
use std::time::Duration;

pub const EXIT_OK: i32 = 0;
pub const EXIT_TOOL_ERROR: i32 = 1;
pub const EXIT_IDENTITY_ERROR: i32 = 2;
pub const EXIT_WRONG_PC: i32 = 3;
pub const EXIT_OUTCOME_UNKNOWN: i32 = 4;
pub const EXIT_TRANSPORT_ERROR: i32 = 10;
pub const EXIT_FALLBACK_REQUIRED: i32 = 20;

/// These would collide with the tool's own `DKMT_*` environment variables.
pub const RESERVED_ALIASES: [&str; 8] = [
    "local",
    "mcp",
    "devices",
    "tunnels",
    "fallback_mcp",
    "config",
    "state",
    "creds",
];
pub const MIN_DIRECT_SECRET: usize = 32;
pub const TOKEN_CMD_TIMEOUT: Duration = Duration::from_secs(8);

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Device {
    pub alias: String,
    pub name: String,
    #[serde(rename = "deviceId")]
    pub device_id: String,
    #[serde(rename = "preferredGui", default)]
    pub preferred_gui: String,
}

#[derive(Clone, Default)]
pub struct TunnelEntry {
    pub alias: String,
    pub name: String,
    pub url: String,
    pub token: String,
    pub local_secret: String,
    pub fallback_mcp_url: String,
    pub fallback_mcp_token: String,
    pub tunnel_id: String,
    pub direct: bool,
    /// Bridge on this same computer, reached without the relay (see `Loaded::same_pc_tunnel`).
    pub loopback: bool,
    pub source_file: String,
}

impl TunnelEntry {
    pub fn is_configured(&self) -> bool {
        !self.url.is_empty()
            && if self.direct {
                !self.local_secret.is_empty()
            } else {
                !self.token.is_empty()
            }
    }

    /// Label used in every `transport` field.
    pub fn transport(&self) -> &'static str {
        if self.loopback {
            "loopback"
        } else if self.direct {
            "direct"
        } else {
            "devtunnel"
        }
    }
}

#[derive(Clone, Default)]
pub struct TunnelsConfig {
    pub tunnels: HashMap<String, TunnelEntry>,
    pub global_fallback_url: String,
    pub global_fallback_token: String,
}

/// Explicit `--devices-file`, `--tunnels-file` and `--config-file` paths.
#[derive(Clone, Default)]
pub struct ConfigFiles {
    pub devices: Option<String>,
    pub tunnels: Option<String>,
    pub config: Option<String>,
}

impl ConfigFiles {
    pub fn any(&self) -> bool {
        self.devices.is_some() || self.tunnels.is_some() || self.config.is_some()
    }
}

/// Everything one request needs, loaded once.
pub struct Loaded {
    pub env: EnvCtx,
    pub app: Arc<AppConfig>,
    pub devices: Vec<Device>,
    pub has_devices_source: bool,
    pub tunnels: TunnelsConfig,
    pub secrets: Vec<String>,
}

impl Loaded {
    /// Error texts are already redacted.
    pub fn load(env: &EnvCtx, files: &ConfigFiles) -> Result<Self, IdentityError> {
        let env_secrets = collect_secrets(env, &AppConfig::default(), &[], &Default::default());
        let clean = |e: IdentityError, secs: &[String]| IdentityError(sanitize_text(&e.0, secs));
        let app = AppConfig::load(env, files.config.as_deref()).map_err(|e| clean(e, &env_secrets))?;
        cloud::bootstrap(env, &app, files).map_err(|e| clean(e, &env_secrets))?;
        let (devices, has_devices_source) =
            load_devices(env, files.devices.as_deref()).map_err(|e| clean(e, &env_secrets))?;
        let tunnels = load_tunnels(env, files.tunnels.as_deref(), &devices).map_err(|e| {
            clean(e, &collect_secrets(env, &app, &devices, &Default::default()))
        })?;
        let secrets = collect_secrets(env, &app, &devices, &tunnels);
        Ok(Self {
            env: env.clone(),
            app: Arc::new(app),
            devices,
            has_devices_source,
            tunnels,
            secrets,
        })
    }

    pub fn resolve(&self, target: &str) -> Result<Device, IdentityError> {
        resolve_device(target, &self.devices, &self.tunnels.tunnels, self.has_devices_source)
            .map_err(|e| IdentityError(sanitize_text(&e.0, &self.secrets)))
    }

    /// Configured devices, or the named tunnel entries when no devices source exists.
    pub fn targets(&self) -> Vec<Device> {
        if !self.devices.is_empty() {
            return self.devices.clone();
        }
        let mut out: Vec<Device> = self
            .tunnels
            .tunnels
            .values()
            .filter(|t| !t.name.is_empty())
            .map(|t| Device {
                alias: t.alias.clone(),
                name: t.name.clone(),
                device_id: String::new(),
                preferred_gui: String::new(),
            })
            .collect();
        out.sort_by(|a, b| a.alias.cmp(&b.alias));
        out
    }

    pub fn tunnel(&self, alias: &str) -> Option<&TunnelEntry> {
        self.tunnels.tunnels.get(&alias.to_ascii_lowercase())
    }

    /// Shortcut for a target that is this very computer: the bridge on loopback, as recorded in
    /// the host state file. `None` keeps the configured channel. The name must match exactly,
    /// without the NetBIOS truncation rule, because here the name alone selects the machine.
    pub fn same_pc_tunnel(&self, device: &Device) -> Option<TunnelEntry> {
        if self.env.is_on("DKMT_DISABLE_LOOPBACK") {
            return None;
        }
        let entry = same_pc_entry(
            self.tunnel(&device.alias)?,
            device,
            &local_hostname(),
            &read_host_state(&self.env.host_state_path())?,
        )?;
        let port = parse_basic_url(&entry.url).ok()?.port;
        let owner = port_owner(port, &entry.local_secret, PORT_OWNER_LIMIT)?;
        (owner == device.name.trim().to_lowercase()).then_some(entry)
    }
}

/// How long the loopback bridge may take to say who it is.
const PORT_OWNER_LIMIT: Duration = Duration::from_millis(750);

fn same_pc_entry(
    configured: &TunnelEntry,
    device: &Device,
    this_pc: &str,
    state: &Value,
) -> Option<TunnelEntry> {
    let text = |k: &str| state.get(k).and_then(|v| v.as_str()).unwrap_or("").trim();
    let same = |name: &str| name.trim().eq_ignore_ascii_case(this_pc.trim());
    // As stored: a host with this secret must read the very same text.
    let secret = state.get("localSecret")?.as_str()?;
    let port = u16::try_from(state.get("port")?.as_u64()?).ok().filter(|p| *p != 0)?;
    if this_pc.trim().is_empty()
        || !same(&device.name)
        || !same(text("pc"))
        || !usable_secret(secret)
    {
        return None;
    }
    Some(TunnelEntry {
        url: format!("http://127.0.0.1:{}", port),
        token: String::new(),
        local_secret: secret.to_string(),
        tunnel_id: String::new(),
        direct: true,
        loopback: true,
        ..configured.clone()
    })
}

pub fn read_host_state(path: &Path) -> Option<Value> {
    let raw = fs::read_to_string(path).ok()?;
    serde_json::from_str(raw.trim_start_matches('\u{feff}')).ok()
}

/// Tokens minted in this process, per alias. One only replaces the exact token it superseded,
/// so a token the user writes to the file later always wins.
struct Refreshed {
    url: String,
    old: String,
    new: String,
}

fn refreshed_cache() -> &'static Mutex<HashMap<String, Refreshed>> {
    static CACHE: OnceLock<Mutex<HashMap<String, Refreshed>>> = OnceLock::new();
    CACHE.get_or_init(|| Mutex::new(HashMap::new()))
}

/// Lookup order after `--devices-file` and `DKMT_DEVICES_JSON`.
pub fn device_file_candidates(env: &EnvCtx) -> [PathBuf; 3] {
    [
        env.config_dir().join("devices.json"),
        env.skill_dir().join("references").join("devices.json"),
        env.home_dir()
            .join(".gemini")
            .join("config")
            .join("dkmt-devices.json"),
    ]
}

/// Lookup order after `--tunnels-file` and `DKMT_TUNNELS_JSON`.
pub fn tunnel_file_candidates(env: &EnvCtx) -> [PathBuf; 2] {
    [
        env.config_dir().join("dkmt-devtunnels.json"),
        env.home_dir()
            .join(".gemini")
            .join("config")
            .join("dkmt-devtunnels.json"),
    ]
}

pub fn is_reserved_alias(alias: &str) -> bool {
    RESERVED_ALIASES.contains(&alias.trim().to_ascii_lowercase().as_str())
}

fn check_alias(alias: &str) -> Result<(), IdentityError> {
    if is_reserved_alias(alias) {
        return Err(IdentityError(format!(
            "Reserved device alias not allowed: {}",
            alias.to_ascii_lowercase()
        )));
    }
    Ok(())
}

pub fn parse_devices(raw: &Value) -> Result<Vec<Device>, IdentityError> {
    let format_err = || IdentityError("Invalid devices JSON format".to_string());
    let (arr, id_optional) = match raw {
        Value::Array(a) => (a, false),
        Value::Object(obj) => {
            let id_optional = match obj.get("version") {
                None => false,
                Some(v) if v.as_u64() == Some(1) => false,
                Some(v) if v.as_u64() == Some(2) => true,
                Some(_) => {
                    return Err(IdentityError("Unsupported devices JSON version".to_string()))
                }
            };
            let arr = obj.get("devices").and_then(|v| v.as_array()).ok_or_else(format_err)?;
            (arr, id_optional)
        }
        _ => return Err(format_err()),
    };

    let mut seen_alias = HashSet::new();
    let mut seen_name = HashSet::new();
    let mut seen_id = HashSet::new();
    let mut devices = Vec::with_capacity(arr.len());
    for item in arr {
        let obj = item
            .as_object()
            .ok_or_else(|| IdentityError("Invalid device entry".to_string()))?;
        let field = |k: &str| text_field(obj, k);
        let (alias, name, device_id) = (field("alias"), field("name"), field("deviceId"));
        let preferred_gui = field("preferredGui").to_ascii_lowercase();
        if alias.is_empty() || name.is_empty() || (device_id.is_empty() && !id_optional) {
            return Err(IdentityError(
                if id_optional {
                    "Device entry missing alias or name"
                } else {
                    "Device entry missing alias, name, or deviceId"
                }
                .to_string(),
            ));
        }
        assert_no_control_chars(&alias, "device alias")?;
        assert_no_control_chars(&name, "device name")?;
        assert_no_control_chars(&device_id, "deviceId")?;
        check_alias(&alias)?;
        if !matches!(preferred_gui.as_str(), "" | "anydesk" | "crd" | "ultraviewer") {
            return Err(IdentityError(
                "preferredGui must be anydesk, crd or ultraviewer".to_string(),
            ));
        }
        let new_id = device_id.is_empty() || seen_id.insert(device_id.to_ascii_lowercase());
        if !seen_alias.insert(alias.to_ascii_lowercase())
            || !seen_name.insert(name.to_ascii_lowercase())
            || !new_id
        {
            return Err(IdentityError(
                "Duplicate alias, name, or deviceId in devices config".to_string(),
            ));
        }
        devices.push(Device {
            alias,
            name,
            device_id,
            preferred_gui,
        });
    }
    Ok(devices)
}

pub fn load_devices(
    env: &EnvCtx,
    devices_file: Option<&str>,
) -> Result<(Vec<Device>, bool), IdentityError> {
    const LABEL: &str = "devices config";
    let raw = if let Some(df) = devices_file {
        load_json_file(Path::new(df), LABEL, false)?
    } else if let Some(v) = env.get("DKMT_DEVICES_JSON") {
        load_json_env_or_path(v, LABEL, false)?.0
    } else if let Some(p) = device_file_candidates(env).iter().find(|p| p.is_file()) {
        load_json_file(p, LABEL, false)?
    } else {
        return Ok((Vec::new(), false));
    };
    Ok((parse_devices(&raw)?, true))
}

fn text_field(obj: &serde_json::Map<String, Value>, key: &str) -> String {
    obj.get(key)
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string()
}

/// True when some `DKMT_<ALIAS>_URL` already configures a tunnel.
pub fn has_tunnel_url_variable(env: &EnvCtx) -> bool {
    env.names().any(|k| {
        let alias = k.strip_prefix("DKMT_").and_then(|r| r.strip_suffix("_URL"));
        alias.is_some_and(|a| !a.is_empty() && !is_reserved_alias(a)) && env.get(k).is_some()
    })
}

/// `DKMT_<ALIAS>_URL` / `_NAME` variables that introduce an alias of their own.
fn env_aliases(env: &EnvCtx) -> impl Iterator<Item = String> + '_ {
    env.names().filter_map(|k| {
        let rest = k.strip_prefix("DKMT_")?;
        let mid = rest.strip_suffix("_URL").or_else(|| rest.strip_suffix("_NAME"))?;
        (!mid.is_empty() && !is_reserved_alias(mid)).then(|| mid.to_ascii_lowercase())
    })
}

pub fn load_tunnels(
    env: &EnvCtx,
    tunnels_file: Option<&str>,
    known_devices: &[Device],
) -> Result<TunnelsConfig, IdentityError> {
    const LABEL: &str = "tunnels config";
    let (data, source) = if let Some(tf) = tunnels_file {
        (load_json_file(Path::new(tf), LABEL, true)?, Some(PathBuf::from(tf)))
    } else if let Some(v) = env.get("DKMT_TUNNELS_JSON") {
        load_json_env_or_path(v, LABEL, true)?
    } else if let Some(p) = tunnel_file_candidates(env).into_iter().find(|p| p.is_file()) {
        (load_json_file(&p, LABEL, true)?, Some(p))
    } else {
        (Value::Object(Default::default()), None)
    };
    let source_file = source
        .map(|p| fs::canonicalize(&p).unwrap_or(p).to_string_lossy().to_string())
        .unwrap_or_default();
    parse_tunnels(env, &data, &source_file, known_devices)
}

/// Validate a tunnels document and merge the `DKMT_<ALIAS>_*` variables into it.
pub fn parse_tunnels(
    env: &EnvCtx,
    data: &Value,
    source_file: &str,
    known_devices: &[Device],
) -> Result<TunnelsConfig, IdentityError> {
    let format_err = || IdentityError("Invalid tunnels JSON format".to_string());
    let root = data.as_object().ok_or_else(format_err)?;
    let global_fallback_url =
        validate_endpoint_url(&text_field(root, "fallbackMcpUrl"), "fallbackMcpUrl")?;
    let global_fallback_token = text_field(root, "fallbackMcpToken");
    assert_header_safe_ascii(&global_fallback_token, "fallbackMcpToken")?;

    let mut by_alias: HashMap<String, TunnelEntry> = HashMap::new();
    if let Some(dev_val) = root.get("devices").filter(|v| !v.is_null()) {
        for (k, v) in dev_val.as_object().ok_or_else(format_err)? {
            let alias = k.trim().to_string();
            if alias.is_empty() {
                return Err(IdentityError("Empty device alias in tunnels config".to_string()));
            }
            check_alias(&alias)?;
            let obj = v
                .as_object()
                .ok_or_else(|| IdentityError("Invalid tunnel entry in tunnels config".to_string()))?;
            let mut entry = TunnelEntry {
                name: text_field(obj, "name"),
                url: validate_endpoint_url(&text_field(obj, "url"), "tunnel url")?,
                token: text_field(obj, "token"),
                local_secret: text_field(obj, "localSecret"),
                fallback_mcp_url: validate_endpoint_url(
                    &text_field(obj, "fallbackMcpUrl"),
                    "device fallbackMcpUrl",
                )?,
                fallback_mcp_token: text_field(obj, "fallbackMcpToken"),
                tunnel_id: text_field(obj, "tunnelId"),
                direct: parse_transport_mode(&text_field(obj, "transportMode"))? == "direct",
                loopback: false,
                source_file: source_file.to_string(),
                alias,
            };
            assert_no_control_chars(&entry.name, "tunnel device name")?;
            assert_header_safe_ascii(&entry.token, "tunnel token")?;
            assert_header_safe_ascii(&entry.local_secret, "localSecret")?;
            assert_header_safe_ascii(&entry.fallback_mcp_token, "device fallbackMcpToken")?;
            assert_no_control_chars(&entry.tunnel_id, "tunnelId")?;

            let alias_l = entry.alias.to_ascii_lowercase();
            if let Ok(guard) = refreshed_cache().lock() {
                if let Some(r) = guard.get(&alias_l) {
                    if r.url == entry.url && r.old == entry.token {
                        entry.token = r.new.clone();
                    }
                }
            }
            if by_alias.insert(alias_l, entry).is_some() {
                return Err(IdentityError(
                    "Duplicate device alias (case-insensitive) in tunnels config".to_string(),
                ));
            }
        }
    }

    let mut aliases: HashSet<String> = by_alias.keys().cloned().collect();
    aliases.extend(known_devices.iter().map(|d| d.alias.to_ascii_lowercase()));
    aliases.extend(env_aliases(env));
    for alias_l in aliases {
        let up = alias_l.to_ascii_uppercase();
        let var = |suffix: &str| {
            env.get(&format!("DKMT_{}_{}", up, suffix))
                .unwrap_or("")
                .trim()
                .to_string()
        };
        let (url, token, secret, name) = (var("URL"), var("TOKEN"), var("SECRET"), var("NAME"));
        if url.is_empty() && token.is_empty() && secret.is_empty() && name.is_empty() {
            continue;
        }
        let cur = by_alias.entry(alias_l).or_insert_with(|| TunnelEntry {
            alias: up.clone(),
            ..Default::default()
        });
        if !url.is_empty() {
            cur.url = validate_endpoint_url(&url, "tunnel url")?;
        }
        if !token.is_empty() {
            assert_header_safe_ascii(&token, "tunnel token")?;
            cur.token = token;
        }
        if !secret.is_empty() {
            assert_header_safe_ascii(&secret, "localSecret")?;
            cur.local_secret = secret;
        }
        if !name.is_empty() {
            assert_no_control_chars(&name, "tunnel device name")?;
            cur.name = name;
        }
    }

    let mut seen_names = HashSet::new();
    for entry in by_alias.values() {
        let nl = entry.name.to_ascii_lowercase();
        if !nl.is_empty() && !seen_names.insert(nl) {
            return Err(IdentityError(
                "Duplicate device name (case-insensitive) in tunnels config".to_string(),
            ));
        }
        if entry.direct && (entry.url.is_empty() || entry.local_secret.len() < MIN_DIRECT_SECRET) {
            return Err(IdentityError(format!(
                "Direct transport for {} requires url and a localSecret of at least {} characters",
                entry.alias, MIN_DIRECT_SECRET
            )));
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
    let needle = target.trim();
    if needle.is_empty() {
        return Err(IdentityError("Missing target device".to_string()));
    }
    let mut matches = devices.iter().filter(|d| {
        d.alias.eq_ignore_ascii_case(needle)
            || d.name.eq_ignore_ascii_case(needle)
            || d.device_id.eq_ignore_ascii_case(needle)
    });
    if let Some(matched) = matches.next() {
        if matches.next().is_some() {
            return Err(IdentityError("Ambiguous device match".to_string()));
        }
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

    if !has_devices_source {
        let mut t_matches = tunnels.values().filter(|t| {
            t.alias.eq_ignore_ascii_case(needle) || t.name.eq_ignore_ascii_case(needle)
        });
        if let Some(t) = t_matches.next() {
            if t_matches.next().is_some() {
                return Err(IdentityError("Ambiguous device match".to_string()));
            }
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
                preferred_gui: String::new(),
            });
        }
    }

    Err(IdentityError(
        "Unknown device target (exact alias or configured name required)".to_string(),
    ))
}

/// Everything in a proxy URL that must not be shown. Works on malformed URLs too: those are the
/// ones quoted in error messages.
pub fn proxy_secrets(raw: &str) -> Vec<String> {
    let mut out = vec![raw.trim().to_string()];
    let rest = raw.split_once("://").map(|(_, r)| r).unwrap_or(raw);
    if let Some(at) = rest.rfind('@') {
        let userinfo = &rest[..at];
        out.push(userinfo.trim().to_string());
        if let Some((_, pw)) = userinfo.split_once(':') {
            out.push(pw.trim().to_string());
        }
    }
    out.retain(|s| s.len() >= 4);
    out
}

pub fn collect_secrets(
    env: &EnvCtx,
    app: &AppConfig,
    devices: &[Device],
    tun_cfg: &TunnelsConfig,
) -> Vec<String> {
    let mut out: Vec<String> = Vec::new();
    fn push(out: &mut Vec<String>, s: &str) {
        let t = s.trim();
        if t.len() >= 4 && !out.iter().any(|x| x == t) {
            out.push(t.to_string());
        }
    }
    fn push_url(out: &mut Vec<String>, url: &str) {
        match parse_basic_url(url) {
            // 127.0.0.1 identifies nothing, and hiding it would only blur diagnostics.
            Ok(u) if is_loopback_host(&u.host) => {}
            Ok(u) => {
                push(out, url);
                push(out, &u.host);
            }
            Err(_) => push(out, url),
        }
    }
    fn push_proxy(out: &mut Vec<String>, raw: &str) {
        for s in proxy_secrets(raw) {
            push(out, &s);
        }
    }
    for key in ["DKMT_MASTER_KEY", "TL_MASTER_KEY"] {
        push(&mut out, env.get(key).unwrap_or(""));
    }
    push_url(&mut out, env.get("DKMT_CREDS_URL").unwrap_or(""));
    push_url(&mut out, &app.cloud_bundle.url);
    for d in devices {
        push(&mut out, &d.device_id);
    }
    push_url(&mut out, &tun_cfg.global_fallback_url);
    push(&mut out, &tun_cfg.global_fallback_token);
    for t in tun_cfg.tunnels.values() {
        push_url(&mut out, &t.url);
        push_url(&mut out, &t.fallback_mcp_url);
        push(&mut out, &t.token);
        push(&mut out, &t.local_secret);
        push(&mut out, &t.fallback_mcp_token);
    }
    for key in ["HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"] {
        if let Some(pv) = env.get(key) {
            push_proxy(&mut out, pv);
        }
    }
    for url in app.proxy_urls() {
        push_proxy(&mut out, url);
    }
    if app.proxy.use_system_proxy {
        for part in crate::netroute::read_system_proxy().server.split(';') {
            let v = part.split_once('=').map(|(_, v)| v).unwrap_or(part);
            if v.contains('@') {
                push_proxy(&mut out, v);
            }
        }
    }
    out.sort_by_key(|s| std::cmp::Reverse(s.len()));
    out
}

pub fn sanitize_text(text: &str, secrets: &[String]) -> String {
    let mut res = text.to_string();
    for s in secrets {
        if s.len() >= 4 && res.contains(s.as_str()) {
            res = res.replace(s.as_str(), "[REDACTED]");
        }
    }
    res
}

pub fn sanitize_value(val: &Value, secrets: &[String]) -> Value {
    match val {
        Value::String(s) => Value::String(sanitize_text(s, secrets)),
        Value::Array(arr) => Value::Array(arr.iter().map(|v| sanitize_value(v, secrets)).collect()),
        Value::Object(map) => Value::Object(
            map.iter()
                .map(|(k, v)| (k.clone(), sanitize_value(v, secrets)))
                .collect(),
        ),
        _ => val.clone(),
    }
}

/// Headers of the primary channel. Gzip is offered here only, never to `fallbackMcpUrl`.
pub fn build_tunnel_headers(
    tun: &TunnelEntry,
    expected_pc: Option<&str>,
    gzip: bool,
) -> Vec<(String, String)> {
    let mut headers = vec![(
        "Accept".to_string(),
        "application/json, text/event-stream".to_string(),
    )];
    if !tun.direct {
        headers.push(("X-Tunnel-Authorization".to_string(), format!("tunnel {}", tun.token)));
        headers.push(("X-Tunnel-Skip-AntiPhishing-Page".to_string(), "true".to_string()));
    }
    if gzip {
        headers.push(("Accept-Encoding".to_string(), "gzip".to_string()));
    }
    if !tun.local_secret.is_empty() {
        headers.push(("X-DKMT-Secret".to_string(), tun.local_secret.clone()));
    }
    // A non-ASCII name cannot travel in a header; `_expectedComputer` in the body still carries it.
    if let Some(pc) = expected_pc {
        if !pc.is_empty() && assert_header_safe_ascii(pc, "name").is_ok() {
            headers.push(("X-DKMT-Expected-Computer".to_string(), pc.to_string()));
        }
    }
    headers
}

pub fn jwt_is_expiring(token: &str, margin_sec: u64) -> bool {
    jwt_exp(token).is_some_and(|exp| exp <= now_epoch_f64() + margin_sec as f64)
}

pub fn extract_tunnel_id_for_refresh(tun: &TunnelEntry) -> Option<String> {
    if tun.direct {
        return None;
    }
    let explicit = tun.tunnel_id.trim();
    let id_char = |c: char| c.is_ascii_alphanumeric() || c == '-' || c == '.';
    if explicit.contains('.') && !explicit.starts_with(['-', '.']) && explicit.chars().all(id_char) {
        return Some(explicit.to_ascii_lowercase());
    }
    let parsed = parse_basic_url(&tun.url).ok()?;
    if parsed.scheme != "https" {
        return None;
    }
    let host_l = parsed.host.to_ascii_lowercase();
    let (id_port, cluster) = host_l.strip_suffix(".devtunnels.ms")?.rsplit_once('.')?;
    let (tid, port) = id_port.rsplit_once('-')?;
    let valid = !tid.is_empty()
        && !tid.starts_with('-')
        && tid.chars().all(|c| c.is_ascii_alphanumeric() || c == '-')
        && !cluster.is_empty()
        && cluster.chars().all(|c| c.is_ascii_alphanumeric())
        && port.chars().all(|c| c.is_ascii_digit());
    valid.then(|| format!("{}.{}", tid, cluster))
}

fn persist_refreshed_token(source_file: &str, alias: &str, new_token: &str) -> Option<()> {
    let p = Path::new(source_file);
    if source_file.is_empty() || !p.is_file() {
        return None;
    }
    let _lock = FileLock::acquire(p, Duration::from_secs(3)).ok()?;
    let raw = fs::read_to_string(p).ok()?;
    let mut root: Value = serde_json::from_str(raw.trim_start_matches('\u{feff}')).ok()?;
    let entry = root
        .get_mut("devices")?
        .as_object_mut()?
        .iter_mut()
        .find(|(k, _)| k.trim().eq_ignore_ascii_case(alias))?
        .1
        .as_object_mut()?;
    entry.insert("token".to_string(), Value::String(new_token.to_string()));
    let text = serde_json::to_string_pretty(&root).ok()?;
    atomic_write_private(p, format!("{}\n", text).as_bytes()).ok()
}

pub fn can_refresh_token(cfg: &Loaded, tun: &TunnelEntry) -> bool {
    let env = &cfg.env;
    let by_cli = || {
        extract_tunnel_id_for_refresh(tun).is_some()
            && find_executable(&env.home_dir(), "devtunnel").is_some()
    };
    !env.is_on("DKMT_DISABLE_TOKEN_AUTOREFRESH")
        && !tun.direct
        && (by_cli() || cloud::is_available(env, &cfg.app))
}

/// New connect token from the local `devtunnel` CLI, when it is signed in to the owner's account.
fn mint_token(env: &EnvCtx, tun: &TunnelEntry) -> Option<String> {
    mint_token_with(tun, || find_executable(&env.home_dir(), "devtunnel"), |p| verify_microsoft_signature(p), |exe, args| { let mut c = Command::new(exe); c.args(args); run_with_timeout(&mut c, TOKEN_CMD_TIMEOUT).ok().map(|o| (o.success, o.stdout)) })
}

fn mint_token_with(tun: &TunnelEntry, find_exe: impl FnOnce() -> Option<PathBuf>, check_sig: impl FnOnce(&Path) -> Result<(), String>, run_cli: impl FnOnce(&Path, &[&str]) -> Option<(bool, String)>) -> Option<String> {
    let (tid, exe) = (extract_tunnel_id_for_refresh(tun)?, find_exe()?);
    if let Err(why) = check_sig(&exe) {
        let _ = std::io::Write::write_fmt(&mut std::io::stderr(), format_args!("[dkmt] {}; it is not asked for a new token\n", why));
        return None;
    }
    let (ok, stdout) = run_cli(&exe, &["token", &tid, "--scopes", "connect", "--json"])?;
    let brace = stdout.find('{').filter(|_| ok)?;
    let obj = serde_json::Deserializer::from_str(&stdout[brace..])
        .into_iter::<Value>()
        .next()?
        .ok()?;
    let token = obj
        .get("token")
        .or_else(|| obj.get("accessToken"))
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();
    let usable = !token.is_empty()
        && token != tun.token
        && assert_header_safe_ascii(&token, "token").is_ok();
    usable.then_some(token)
}

/// Replace a refused or expiring connect token: first with the local CLI, then from the cloud
/// bundle. Returns true when `tun` now holds a different token.
pub fn try_auto_refresh_tunnel_token(
    cfg: &Loaded,
    tun: &mut TunnelEntry,
    secrets: &mut Vec<String>,
) -> bool {
    try_auto_refresh_with(cfg, tun, secrets, |env, t| mint_token(env, t))
}

fn try_auto_refresh_with(cfg: &Loaded, tun: &mut TunnelEntry, secrets: &mut Vec<String>, mint: impl FnOnce(&EnvCtx, &TunnelEntry) -> Option<String>) -> bool {
    let env = &cfg.env;
    if tun.direct || env.is_on("DKMT_DISABLE_TOKEN_AUTOREFRESH") {
        return false;
    }
    if let Some(token) = mint(env, tun) {
        adopt_token(tun, &token, secrets);
        let _ = persist_refreshed_token(&tun.source_file, &tun.alias, &token);
        return true;
    }
    let Some(fresh) = cloud::fresh_token(env, &cfg.app, tun) else {
        return false;
    };
    adopt_token(tun, &fresh.token, secrets);
    if !tun.source_file.is_empty()
        && !cloud::is_inside_git_repo(Path::new(&tun.source_file))
        && persist_refreshed_token(&tun.source_file, &tun.alias, &fresh.token).is_some()
    {
        fresh.save_state(env);
    }
    true
}

fn adopt_token(tun: &mut TunnelEntry, new_tok: &str, secrets: &mut Vec<String>) {
    let old = std::mem::replace(&mut tun.token, new_tok.to_string());
    if let Ok(mut guard) = refreshed_cache().lock() {
        let key = tun.alias.to_ascii_lowercase();
        // Keep the token found in the config as the key across repeated refreshes.
        let old = match guard.remove(&key) {
            Some(prev) if prev.url == tun.url && prev.new == old => prev.old,
            _ => old,
        };
        let entry = Refreshed {
            url: tun.url.clone(),
            old,
            new: new_tok.to_string(),
        };
        guard.insert(key, entry);
    }
    if !secrets.iter().any(|s| s == new_tok) {
        secrets.push(new_tok.to_string());
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn devices_v1_requires_id_and_v2_does_not() {
        let entry = json!([{"alias": "A", "name": "PC-A"}]);
        assert!(parse_devices(&entry).is_err());
        assert!(parse_devices(&json!({"devices": entry})).is_err());
        let v2 = parse_devices(&json!({"version": 2, "devices": [
            {"alias": "A", "name": "PC-A"}, {"alias": "B", "name": "PC-B", "preferredGui": "crd"}
        ]}))
        .unwrap();
        assert_eq!(v2.len(), 2);
        for alias in RESERVED_ALIASES {
            let doc = json!({"version": 2, "devices": [{"alias": alias, "name": "X"}]});
            assert!(parse_devices(&doc).is_err(), "{alias}");
        }
    }

    #[test]
    fn proxy_secrets_cover_malformed_urls() {
        assert_eq!(proxy_secrets("http://u:hunter22@h:1"), ["http://u:hunter22@h:1", "u:hunter22", "hunter22"]);
        assert!(proxy_secrets("socks9://u:p@ss:word@h").contains(&"p@ss:word".to_string()));
        assert!(proxy_secrets("").is_empty());
    }

    #[test]
    fn tunnel_url_variables() {
        let env = |k: &str, v: &str| -> EnvCtx {
            serde_json::from_value(json!({ "vars": { k: v } })).unwrap()
        };
        assert!(has_tunnel_url_variable(&env("DKMT_ASUS_URL", "https://a.example")));
        assert!(!has_tunnel_url_variable(&env("DKMT_ASUS_URL", " ")));
        assert!(!has_tunnel_url_variable(&env("DKMT_CREDS_URL", "https://a.example")));
        assert!(!has_tunnel_url_variable(&env("DKMT_ASUS_NAME", "PC")));
    }

    #[test]
    fn tunnel_id_extraction() {
        let mut t = TunnelEntry {
            url: "https://abc-def-18765.asse.devtunnels.ms".into(),
            ..Default::default()
        };
        assert_eq!(extract_tunnel_id_for_refresh(&t).unwrap(), "abc-def.asse");
        t.direct = true;
        assert!(extract_tunnel_id_for_refresh(&t).is_none());
        t.direct = false;
        t.url = "https://nas.example.com".into();
        assert!(extract_tunnel_id_for_refresh(&t).is_none());
        let mk_cfg = |off: &str| Loaded { env: serde_json::from_value(json!({ "vars": { "HOME": "/nonexistent-dkmt-test", "USERPROFILE": "/nonexistent-dkmt-test", "DKMT_DISABLE_CLOUD_CREDS": "1", "DKMT_DISABLE_TOKEN_AUTOREFRESH": off } })).unwrap(), app: AppConfig::default().into(), devices: Vec::new(), has_devices_source: false, tunnels: TunnelsConfig::default(), secrets: Vec::new() };
        let mk_tun = || TunnelEntry { alias: "ME".into(), url: "https://abc-def-18765.asse.devtunnels.ms".into(), token: "old".into(), ..Default::default() };
        for p in [None, Some(PathBuf::from("/h/.local/bin/devtunnel.exe")), Some(PathBuf::from("/p/devtunnel.exe"))] {
            for ok_sig in [false, true] {
                let (mut tun, mut sec, log) = (mk_tun(), Vec::new(), std::cell::RefCell::new(Vec::new()));
                let ok = try_auto_refresh_with(&mk_cfg("0"), &mut tun, &mut sec, |_, t| mint_token_with(t, || p.clone(), |e| { log.borrow_mut().push(format!("sig:{}", e.display())); ok_sig.then_some(()).ok_or_else(|| "unsigned".into()) }, |e, a| { log.borrow_mut().push(format!("cli:{}:{}", e.display(), a.join(" "))); Some((true, "{\"token\":\"cli-tok\"}".into())) }));
                let lg = log.into_inner();
                match (&p, ok_sig) {
                    (None, _) => assert!(!ok && lg.is_empty() && tun.token == "old"),
                    (Some(ep), false) => assert!(!ok && lg == [format!("sig:{}", ep.display())] && tun.token == "old"),
                    (Some(ep), true) => assert!(ok && lg == [format!("sig:{}", ep.display()), format!("cli:{}:token abc-def.asse --scopes connect --json", ep.display())] && tun.token == "cli-tok" && sec == ["cli-tok"]),
                }
            }
        }
        let (mut tun_off, mut sec_off, mut called) = (mk_tun(), Vec::new(), false);
        assert!(!try_auto_refresh_with(&mk_cfg("1"), &mut tun_off, &mut sec_off, |_, _| { called = true; Some("x".into()) }) && !called && tun_off.token == "old");
    }
}
