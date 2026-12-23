//! `config.json`: proxy policy, compression, host allow-list and UI defaults.
//! A missing file means safe defaults; a present but invalid file is a configuration error.

use crate::basics::{
    assert_no_control_chars, load_json_env_or_path, load_json_file, EnvCtx, IdentityError,
};
use crate::gzip::DEFAULT_MIN_BYTES;
use serde_json::{Map, Value};
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

const LABEL: &str = "config.json";

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ProxyMode {
    Auto,
    Direct,
    Manual,
}

impl ProxyMode {
    pub fn as_str(self) -> &'static str {
        match self {
            ProxyMode::Auto => "auto",
            ProxyMode::Direct => "direct",
            ProxyMode::Manual => "manual",
        }
    }

    pub fn parse(s: &str) -> Option<Self> {
        match s.trim().to_ascii_lowercase().as_str() {
            "auto" => Some(ProxyMode::Auto),
            "direct" => Some(ProxyMode::Direct),
            "manual" => Some(ProxyMode::Manual),
            _ => None,
        }
    }
}

#[derive(Debug, Clone)]
pub struct ProxySettings {
    pub mode: ProxyMode,
    pub url: String,
    pub no_proxy: Vec<String>,
    pub use_system_proxy: bool,
    pub connect_timeout_ms: u64,
    pub cooldown_sec: u64,
    /// True when `url` came from `devices.<ALIAS>.proxy` rather than the global section.
    pub from_device: bool,
}

impl Default for ProxySettings {
    fn default() -> Self {
        Self {
            mode: ProxyMode::Auto,
            url: String::new(),
            no_proxy: Vec::new(),
            use_system_proxy: true,
            connect_timeout_ms: 800,
            cooldown_sec: 45,
            from_device: false,
        }
    }
}

/// Optional `cloudBundle` section: where the encrypted credential bundle can be downloaded.
#[derive(Debug, Clone, Default)]
pub struct CloudBundle {
    pub url: String,
    pub gdrive_file_id: String,
    pub file: String,
}

#[derive(Debug, Clone)]
pub struct AppConfig {
    pub proxy: ProxySettings,
    device_proxy: BTreeMap<String, ProxySettings>,
    pub compression: bool,
    pub min_bytes: usize,
    pub allowed_hosts: Vec<String>,
    pub host_transport_mode: String,
    pub check_aliases: Vec<String>,
    pub ui_idle_timeout_sec: u64,
    pub cloud_bundle: CloudBundle,
    /// File the settings were read from; `None` for defaults or inline `DKMT_CONFIG_JSON`.
    pub source: Option<PathBuf>,
    pub inline: bool,
    pub unknown_keys: Vec<String>,
}

impl Default for AppConfig {
    fn default() -> Self {
        Self {
            proxy: ProxySettings::default(),
            device_proxy: BTreeMap::new(),
            compression: true,
            min_bytes: DEFAULT_MIN_BYTES,
            allowed_hosts: Vec::new(),
            host_transport_mode: String::new(),
            check_aliases: Vec::new(),
            ui_idle_timeout_sec: 300,
            cloud_bundle: CloudBundle::default(),
            source: None,
            inline: false,
            unknown_keys: Vec::new(),
        }
    }
}

impl AppConfig {
    pub fn proxy_for(&self, alias: Option<&str>) -> &ProxySettings {
        alias
            .and_then(|a| self.device_proxy.get(&a.to_ascii_lowercase()))
            .unwrap_or(&self.proxy)
    }

    /// Every proxy URL in the file, for redaction.
    pub fn proxy_urls(&self) -> impl Iterator<Item = &str> {
        std::iter::once(&self.proxy)
            .chain(self.device_proxy.values())
            .map(|p| p.url.as_str())
            .filter(|u| !u.is_empty())
    }

    pub fn load(env: &EnvCtx, explicit: Option<&str>) -> Result<Self, IdentityError> {
        let (value, source) = if let Some(path) = explicit {
            (load_json_file(Path::new(path), LABEL, false)?, Some(PathBuf::from(path)))
        } else if let Some(raw) = env.get("DKMT_CONFIG_JSON") {
            load_json_env_or_path(raw, LABEL, false)?
        } else {
            let path = Self::default_path(env);
            if !path.is_file() {
                return Ok(Self::default());
            }
            (load_json_file(&path, LABEL, false)?, Some(path))
        };
        let mut cfg = Self::parse(&value)?;
        cfg.inline = source.is_none();
        cfg.source = source;
        Ok(cfg)
    }

    pub fn default_path(env: &EnvCtx) -> PathBuf {
        env.config_dir().join("config.json")
    }

    pub fn parse(value: &Value) -> Result<Self, IdentityError> {
        let root = value.as_object().ok_or_else(|| bad("top level must be an object"))?;
        let mut cfg = Self::default();
        cfg.note_unknown(
            root,
            "",
            &["version", "proxy", "devices", "compression", "host", "defaults", "ui", "cloudBundle"],
        );
        if let Some(v) = present(root, "version") {
            if v.as_u64() != Some(1) {
                return Err(bad("unsupported version"));
            }
        }
        if let Some(p) = section(root, "proxy")? {
            cfg.note_unknown(p, "proxy.", &PROXY_KEYS);
            cfg.proxy = parse_proxy(p, &ProxySettings::default(), false)?;
        }
        if let Some(devs) = section(root, "devices")? {
            for (alias, entry) in devs {
                let obj = entry
                    .as_object()
                    .ok_or_else(|| bad("devices entries must be objects"))?;
                cfg.note_unknown(obj, "devices.*.", &["proxy"]);
                if let Some(p) = section(obj, "proxy")? {
                    cfg.note_unknown(p, "devices.*.proxy.", &PROXY_KEYS);
                    let merged = parse_proxy(p, &cfg.proxy, true)?;
                    let key = alias.trim().to_ascii_lowercase();
                    if cfg.device_proxy.insert(key, merged).is_some() {
                        return Err(bad("duplicate device alias"));
                    }
                }
            }
        }
        if let Some(c) = section(root, "compression")? {
            cfg.note_unknown(c, "compression.", &["mode", "minBytes"]);
            match string(c, "mode")?.as_deref() {
                None | Some("auto") => {}
                Some("off") => cfg.compression = false,
                Some(_) => return Err(bad("compression.mode must be auto or off")),
            }
            if let Some(n) = number(c, "minBytes", 1, 16 * 1024 * 1024)? {
                cfg.min_bytes = n as usize;
            }
        }
        if let Some(h) = section(root, "host")? {
            cfg.note_unknown(h, "host.", &["allowedHosts", "transportMode"]);
            for host in strings(h, "allowedHosts")? {
                cfg.allowed_hosts.push(normalize_allowed_host(&host)?);
            }
            if let Some(m) = string(h, "transportMode")? {
                cfg.host_transport_mode = parse_transport_mode(&m)?.to_string();
            }
        }
        if let Some(d) = section(root, "defaults")? {
            cfg.note_unknown(d, "defaults.", &["checkAliases"]);
            cfg.check_aliases = strings(d, "checkAliases")?;
        }
        if let Some(u) = section(root, "ui")? {
            cfg.note_unknown(u, "ui.", &["idleTimeoutSec"]);
            if let Some(n) = number(u, "idleTimeoutSec", 1, 86_400)? {
                cfg.ui_idle_timeout_sec = n;
            }
        }
        if let Some(c) = section(root, "cloudBundle")? {
            cfg.note_unknown(c, "cloudBundle.", &["url", "gdriveFileId", "file"]);
            cfg.cloud_bundle = CloudBundle {
                url: string(c, "url")?.unwrap_or_default(),
                gdrive_file_id: string(c, "gdriveFileId")?.unwrap_or_default(),
                file: string(c, "file")?.unwrap_or_default(),
            };
        }
        Ok(cfg)
    }

    fn note_unknown(&mut self, obj: &Map<String, Value>, prefix: &str, known: &[&str]) {
        for k in obj.keys() {
            if !known.contains(&k.as_str()) && !k.starts_with('_') && !k.starts_with('$') {
                self.unknown_keys.push(format!("{}{}", prefix, k));
            }
        }
    }
}

const PROXY_KEYS: [&str; 6] = [
    "mode",
    "url",
    "noProxy",
    "useSystemProxy",
    "connectTimeoutMs",
    "cooldownSec",
];

fn bad(why: &str) -> IdentityError {
    IdentityError(format!("Invalid {}: {}", LABEL, why))
}

fn present<'a>(obj: &'a Map<String, Value>, key: &str) -> Option<&'a Value> {
    obj.get(key).filter(|v| !v.is_null())
}

fn section<'a>(
    obj: &'a Map<String, Value>,
    key: &str,
) -> Result<Option<&'a Map<String, Value>>, IdentityError> {
    present(obj, key)
        .map(|v| v.as_object().ok_or_else(|| bad(&format!("{} must be an object", key))))
        .transpose()
}

fn string(obj: &Map<String, Value>, key: &str) -> Result<Option<String>, IdentityError> {
    present(obj, key)
        .map(|v| {
            v.as_str()
                .map(|s| s.trim().to_string())
                .ok_or_else(|| bad(&format!("{} must be a string", key)))
        })
        .transpose()
}

fn strings(obj: &Map<String, Value>, key: &str) -> Result<Vec<String>, IdentityError> {
    let Some(v) = present(obj, key) else {
        return Ok(Vec::new());
    };
    let err = || bad(&format!("{} must be an array of strings", key));
    v.as_array()
        .ok_or_else(err)?
        .iter()
        .map(|x| x.as_str().map(|s| s.trim().to_string()).ok_or_else(err))
        .filter(|r| !matches!(r, Ok(s) if s.is_empty()))
        .collect()
}

fn number(
    obj: &Map<String, Value>,
    key: &str,
    min: u64,
    max: u64,
) -> Result<Option<u64>, IdentityError> {
    present(obj, key)
        .map(|v| {
            v.as_u64()
                .filter(|n| (min..=max).contains(n))
                .ok_or_else(|| bad(&format!("{} must be an integer from {} to {}", key, min, max)))
        })
        .transpose()
}

fn parse_proxy(
    obj: &Map<String, Value>,
    base: &ProxySettings,
    from_device: bool,
) -> Result<ProxySettings, IdentityError> {
    let mut out = base.clone();
    out.from_device = false;
    if let Some(m) = string(obj, "mode")? {
        out.mode = ProxyMode::parse(&m)
            .ok_or_else(|| bad("proxy.mode must be auto, direct or manual"))?;
    }
    if let Some(u) = string(obj, "url")? {
        assert_no_control_chars(&u, "proxy URL")?;
        out.from_device = from_device && !u.is_empty();
        out.url = u;
    }
    if obj.contains_key("noProxy") {
        out.no_proxy = strings(obj, "noProxy")?;
    }
    if let Some(v) = present(obj, "useSystemProxy") {
        out.use_system_proxy = v
            .as_bool()
            .ok_or_else(|| bad("proxy.useSystemProxy must be true or false"))?;
    }
    if let Some(n) = number(obj, "connectTimeoutMs", 50, 60_000)? {
        out.connect_timeout_ms = n;
    }
    if let Some(n) = number(obj, "cooldownSec", 0, 3600)? {
        out.cooldown_sec = n;
    }
    Ok(out)
}

pub fn parse_transport_mode(raw: &str) -> Result<&'static str, IdentityError> {
    match raw.trim().to_ascii_lowercase().as_str() {
        "" | "devtunnel" => Ok("devtunnel"),
        "direct" => Ok("direct"),
        _ => Err(IdentityError(
            "transportMode must be devtunnel or direct".to_string(),
        )),
    }
}

/// Exact hostnames only: no wildcard, scheme, port or path.
pub fn normalize_allowed_host(raw: &str) -> Result<String, IdentityError> {
    let h = raw.trim().trim_end_matches('.').to_ascii_lowercase();
    let ok = !h.is_empty()
        && h.len() <= 253
        && h.split('.').all(|label| {
            !label.is_empty()
                && label.len() <= 63
                && label.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_')
        });
    if !ok {
        return Err(IdentityError(
            "allowedHosts entries must be exact hostnames (no wildcard, scheme, port or path)"
                .to_string(),
        ));
    }
    Ok(h)
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn device_override_inherits_global_values() {
        let cfg = AppConfig::parse(&json!({
            "version": 1,
            "proxy": {"mode": "manual", "url": "http://p:1", "connectTimeoutMs": 500},
            "devices": {"NAS": {"proxy": {"mode": "direct"}}},
            "cloudBundle": {"gdriveFileId": "abc"},
            "extra": 1
        }))
        .unwrap();
        assert_eq!(cfg.proxy_for(Some("nas")).mode, ProxyMode::Direct);
        assert_eq!(cfg.proxy_for(Some("nas")).connect_timeout_ms, 500);
        assert_eq!(cfg.proxy_for(Some("other")).mode, ProxyMode::Manual);
        assert_eq!(cfg.unknown_keys, vec!["extra"]);
    }

    #[test]
    fn rejects_bad_schema_and_wildcard_hosts() {
        for bad in [
            json!([]),
            json!({"version": 2}),
            json!({"proxy": {"mode": "maybe"}}),
            json!({"proxy": {"useSystemProxy": "yes"}}),
            json!({"compression": {"minBytes": -1}}),
            json!({"cloudBundle": {"url": 1}}),
            json!({"host": {"allowedHosts": ["*.example.com"]}}),
            json!({"host": {"allowedHosts": ["https://a.example"]}}),
        ] {
            assert!(AppConfig::parse(&bad).is_err(), "{bad}");
        }
        assert_eq!(normalize_allowed_host("NAS.Example.COM.").unwrap(), "nas.example.com");
    }
}
