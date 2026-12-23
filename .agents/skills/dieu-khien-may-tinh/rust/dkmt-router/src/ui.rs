//! Short-lived local settings page. Loopback only, one-time nonce, header token instead of
//! cookies, write-only secrets, no command execution, and it exits by itself when unused.

use crate::config::*;
use crate::doctor;
use crate::http_pool::{probe_proxy, HttpPool};
use crate::netroute::{parse_proxy_url, read_system_proxy, Route};
use crate::osutil::{atomic_write_private, find_executable, run_with_timeout, FileLock};
use crate::router::probe_all;
use crate::sha256::{generate_random_secret_hex, sha256, timing_safe_equal_secret};
use serde_json::{json, Map, Value};
use std::collections::HashMap;
use std::fs;
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex, MutexGuard};
use std::thread;
use std::time::{Duration, Instant};

const HTML: &str = include_str!("ui.html");
const NONCE_TTL: Duration = Duration::from_secs(60);
const NO_SESSION_EXIT: Duration = Duration::from_secs(90);
const HEARTBEAT_LOST: Duration = Duration::from_secs(150);
const CLOSE_GRACE: Duration = Duration::from_secs(5);
const MAX_BODY: usize = 256 * 1024;
const MAX_CONNS: usize = 32;
/// CONNECT target of the proxy test when no remote device is configured yet.
const DEFAULT_TEST_TARGET: &str = "https://global.rel.tunnels.api.visualstudio.com";

pub struct UiOptions {
    pub port: u16,
    pub no_open: bool,
    pub print_url_json: bool,
    pub idle_timeout: Option<u64>,
}

struct Session {
    nonce: Option<String>,
    token: Option<String>,
    tabs: HashMap<String, Instant>,
    last_seen: Instant,
    last_action: Instant,
    closing_since: Option<Instant>,
}

struct Ui {
    env: EnvCtx,
    files: ConfigFiles,
    origin: String,
    host: String,
    started: Instant,
    idle_timeout: Duration,
    session: Mutex<Session>,
    in_flight: AtomicUsize,
}

struct ApiError(u16, String);

impl From<IdentityError> for ApiError {
    fn from(e: IdentityError) -> Self {
        ApiError(400, e.0)
    }
}

type ApiResult = Result<Value, ApiError>;

fn bad(msg: &str) -> ApiError {
    ApiError(400, msg.to_string())
}

pub fn run(env: EnvCtx, files: ConfigFiles, opts: UiOptions) -> i32 {
    let has_display = env.get("DISPLAY").is_some() || env.get("WAYLAND_DISPLAY").is_some();
    if cfg!(target_os = "linux") && !opts.no_open && !has_display {
        eprintln!(
            "Máy này không có màn hình (thiếu DISPLAY/WAYLAND_DISPLAY). Hãy dùng: dkmt-router doctor"
        );
        return EXIT_IDENTITY_ERROR;
    }
    let listener = match TcpListener::bind(("127.0.0.1", opts.port)) {
        Ok(l) => l,
        Err(e) => {
            eprintln!("Không mở được 127.0.0.1:{}: {}", opts.port, e);
            return EXIT_TRANSPORT_ERROR;
        }
    };
    let Ok(port) = listener.local_addr().map(|a| a.port()) else {
        return EXIT_TRANSPORT_ERROR;
    };
    let configured_idle = AppConfig::load(&env, files.config.as_deref())
        .map(|c| c.ui_idle_timeout_sec)
        .unwrap_or(300);
    let nonce = generate_random_secret_hex();
    let host = format!("127.0.0.1:{}", port);
    let url = format!("http://{}/#t={}", host, nonce);
    let now = Instant::now();
    let ui = Arc::new(Ui {
        env,
        files,
        origin: format!("http://{}", host),
        host,
        started: now,
        idle_timeout: Duration::from_secs(opts.idle_timeout.unwrap_or(configured_idle).max(1)),
        session: Mutex::new(Session {
            nonce: Some(nonce),
            token: None,
            tabs: HashMap::new(),
            last_seen: now,
            last_action: now,
            closing_since: None,
        }),
        in_flight: AtomicUsize::new(0),
    });

    let server = Arc::clone(&ui);
    thread::spawn(move || {
        for stream in listener.incoming().flatten() {
            if server.in_flight.fetch_add(1, Ordering::SeqCst) >= MAX_CONNS {
                server.in_flight.fetch_sub(1, Ordering::SeqCst);
                continue;
            }
            let srv = Arc::clone(&server);
            thread::spawn(move || {
                serve_connection(stream, &srv);
                srv.in_flight.fetch_sub(1, Ordering::SeqCst);
            });
        }
    });

    if opts.print_url_json {
        println!("{}", json!({ "url": url, "port": port }));
    } else if opts.no_open {
        println!("{}", url);
    } else if open_browser(&url) {
        // The URL carries the nonce, so it is not echoed into terminals or agent transcripts.
        println!("Đã mở trang cài đặt trong trình duyệt. Trang tự tắt khi không dùng.");
    } else {
        eprintln!("Không mở được trình duyệt. Chạy lại với --no-open để lấy địa chỉ.");
        return EXIT_TRANSPORT_ERROR;
    }

    loop {
        thread::sleep(Duration::from_millis(200));
        if ui.should_exit() && ui.in_flight.load(Ordering::SeqCst) == 0 {
            return EXIT_OK;
        }
    }
}

impl Ui {
    fn session(&self) -> MutexGuard<'_, Session> {
        self.session.lock().unwrap_or_else(|e| e.into_inner())
    }

    fn should_exit(&self) -> bool {
        let mut s = self.session();
        if s.token.is_none() {
            return self.started.elapsed() > NO_SESSION_EXIT;
        }
        s.tabs.retain(|_, seen| seen.elapsed() <= HEARTBEAT_LOST);
        let closed = s.closing_since.is_some_and(|t| t.elapsed() > CLOSE_GRACE);
        s.last_action.elapsed() > self.idle_timeout
            || s.last_seen.elapsed() > HEARTBEAT_LOST
            || (closed && s.tabs.is_empty())
    }

    /// Exchange the one-time nonce for the session token.
    fn open_session(&self, body: &Value) -> ApiResult {
        let given = text(body, "nonce");
        let mut s = self.session();
        let valid = s.nonce.as_deref().is_some_and(|n| timing_safe_equal_secret(&given, n))
            && self.started.elapsed() <= NONCE_TTL;
        if !valid {
            return Err(ApiError(403, "Mã mở phiên không hợp lệ hoặc đã dùng".to_string()));
        }
        let token = generate_random_secret_hex();
        s.nonce = None;
        s.token = Some(token.clone());
        s.last_seen = Instant::now();
        s.last_action = Instant::now();
        Ok(json!({ "sessionToken": token }))
    }

    fn authorized(&self, token: &str) -> bool {
        let s = self.session();
        s.token.as_deref().is_some_and(|t| timing_safe_equal_secret(token, t))
    }

    fn heartbeat(&self, body: &Value) -> ApiResult {
        let mut s = self.session();
        let tab: String = text(body, "tab").chars().take(64).collect();
        if s.tabs.len() < 64 || s.tabs.contains_key(&tab) {
            s.tabs.insert(tab, Instant::now());
        }
        s.closing_since = None;
        if body.get("active") == Some(&json!(true)) {
            s.last_action = Instant::now();
        }
        Ok(json!({ "ok": true }))
    }

    fn close(&self, body: &Value) -> ApiResult {
        let mut s = self.session();
        match body.get("tab").and_then(|t| t.as_str()) {
            Some(tab) => {
                s.tabs.remove(tab);
            }
            None => s.tabs.clear(),
        }
        s.closing_since = Some(Instant::now());
        Ok(json!({ "ok": true }))
    }

    fn dispatch(&self, method: &str, path: &str, body: &Value) -> ApiResult {
        match (method, path) {
            ("GET", "/api/state") => self.state(),
            ("POST", "/api/heartbeat") => self.heartbeat(body),
            ("POST", "/api/close") => self.close(body),
            ("POST", "/api/probe") => {
                let cfg = self.load()?;
                let list = probe_all(&HttpPool::new(), &cfg, Duration::from_secs(4));
                Ok(json!({ "devices": list }))
            }
            ("POST", "/api/doctor") => {
                let wait = Duration::from_secs(4);
                Ok(doctor::diagnose(&self.env, &self.files, None, wait).0)
            }
            ("POST", "/api/device/save") => self.save_device(body),
            ("POST", "/api/device/delete") => self.delete_device(body),
            ("POST", "/api/proxy/save") => self.save_proxy(body),
            ("POST", "/api/proxy/test") => self.test_proxy(body),
            ("POST", "/api/export-template") => self.export_template(),
            ("POST", "/api/host/export") => self.export_host(body),
            ("POST", "/api/host/refresh-token") => self.host_command("refresh-token", 150),
            ("POST", "/api/host/stop") => {
                require_confirm(body)?;
                self.host_command("stop", 30)
            }
            _ => Err(ApiError(404, "Không có API này".to_string())),
        }
    }

    fn load(&self) -> Result<Loaded, ApiError> {
        Ok(Loaded::load(&self.env, &self.files)?)
    }

    /// File that edits go to, or an error when the source is an inline environment value.
    fn target(
        &self,
        flag: &Option<String>,
        var: &str,
        candidates: &[PathBuf],
    ) -> Result<PathBuf, ApiError> {
        if let Some(f) = flag {
            return Ok(PathBuf::from(f));
        }
        if let Some(raw) = self.env.get(var) {
            let p = PathBuf::from(raw);
            if !looks_like_non_path_config(raw) && p.is_file() {
                return Ok(p);
            }
            return Err(ApiError(
                400,
                format!("Cấu hình lấy từ biến {}, không sửa được ở đây", var),
            ));
        }
        let existing = candidates.iter().find(|p| p.is_file());
        Ok(existing.unwrap_or(&candidates[0]).clone())
    }

    fn config_target(&self) -> Result<PathBuf, ApiError> {
        let default = [AppConfig::default_path(&self.env)];
        self.target(&self.files.config, "DKMT_CONFIG_JSON", &default)
    }

    fn devices_target(&self) -> Result<PathBuf, ApiError> {
        let list = device_file_candidates(&self.env);
        self.target(&self.files.devices, "DKMT_DEVICES_JSON", &list)
    }

    fn tunnels_target(&self) -> Result<PathBuf, ApiError> {
        let list = tunnel_file_candidates(&self.env);
        self.target(&self.files.tunnels, "DKMT_TUNNELS_JSON", &list)
    }

    fn state(&self) -> ApiResult {
        let hash = |t: Result<PathBuf, ApiError>| t.map(|p| json!(file_hash(&p))).unwrap_or(Value::Null);
        let mut out = json!({
            "version": VERSION,
            "computer": local_hostname(),
            "idleTimeoutSec": self.idle_timeout.as_secs(),
            // A null hash marks a source this page cannot edit.
            "hashes": {
                "config": hash(self.config_target()),
                "devices": hash(self.devices_target()),
                "tunnels": hash(self.tunnels_target()),
            },
            "host": doctor::local_host(&self.env).0,
            "hostdFound": self.hostd().is_some(),
            "devices": [],
        });
        let cfg = match Loaded::load(&self.env, &self.files) {
            Ok(c) => c,
            Err(e) => {
                out["error"] = json!(e.0);
                return Ok(out);
            }
        };
        let sys = read_system_proxy();
        let p = &cfg.app.proxy;
        out["proxy"] = json!({
            "mode": p.mode.as_str(),
            "urlMasked": mask_url(&p.url),
            "hasUrl": !p.url.is_empty(),
            "noProxy": p.no_proxy,
            "useSystemProxy": p.use_system_proxy,
            "connectTimeoutMs": p.connect_timeout_ms,
            "cooldownSec": p.cooldown_sec,
            "systemProxyEnabled": sys.enabled,
            "pacConfigured": sys.pac,
        });
        let mut devices: Vec<Value> = cfg.targets().iter().map(|d| device_view(&cfg, d)).collect();
        // Tunnel entries that no device refers to would otherwise be invisible.
        let mut stray: Vec<&TunnelEntry> = cfg
            .tunnels
            .tunnels
            .values()
            .filter(|t| !devices.iter().any(|d| d["alias"].as_str().is_some_and(|a| a.eq_ignore_ascii_case(&t.alias))))
            .collect();
        stray.sort_by(|a, b| a.alias.cmp(&b.alias));
        for t in stray {
            let d = Device {
                alias: t.alias.clone(),
                name: t.name.clone(),
                device_id: String::new(),
                preferred_gui: String::new(),
            };
            devices.push(device_view(&cfg, &d));
        }
        out["devices"] = json!(devices);
        Ok(sanitize_value(&out, &cfg.secrets))
    }

    fn save_proxy(&self, body: &Value) -> ApiResult {
        let path = self.config_target()?;
        let _lock = lock(&path)?;
        let mut root = read_checked(&path, &text(body, "configHash"))?.unwrap_or_else(|| json!({ "version": 1 }));
        let obj = root.as_object_mut().ok_or_else(|| bad("config.json không phải đối tượng JSON"))?;
        let proxy = child(obj, "proxy")?;
        for key in ["mode", "noProxy", "useSystemProxy", "connectTimeoutMs", "cooldownSec"] {
            if let Some(v) = body.get(key).filter(|v| !v.is_null()) {
                proxy.insert(key.to_string(), v.clone());
            }
        }
        let url = text(body, "url");
        if body.get("clearUrl") == Some(&json!(true)) {
            proxy.insert("url".to_string(), json!(""));
        } else if !url.is_empty() {
            parse_proxy_url(&url)?;
            proxy.insert("url".to_string(), json!(url));
        }
        let cfg = AppConfig::parse(&root)?;
        if cfg.proxy.mode.as_str() == "manual" && cfg.proxy.url.is_empty() {
            return Err(bad("Chế độ manual cần địa chỉ proxy"));
        }
        write_json(&path, &root)?;
        Ok(json!({ "ok": true, "configHash": file_hash(&path) }))
    }

    /// The typed URL may hold a password that is not stored anywhere yet, so it is redacted too.
    fn test_proxy(&self, body: &Value) -> ApiResult {
        let typed = text(body, "url");
        let mut secrets = proxy_secrets(&typed);
        let result = self.load().and_then(|cfg| {
            secrets.extend(cfg.secrets.iter().cloned());
            probe_typed_proxy(&cfg, &typed)
        });
        redact(result, &secrets)
    }

    fn save_device(&self, body: &Value) -> ApiResult {
        let alias = text(body, "alias");
        let name = text(body, "name");
        check_new_alias(&alias)?;
        if name.is_empty() || name.len() > 253 {
            return Err(bad("Thiếu tên máy (đúng tên Windows/hostname của máy đích)"));
        }
        assert_no_control_chars(&name, "device name")?;
        let device_id = text(body, "deviceId");
        let gui = text(body, "preferredGui");
        let mode = parse_transport_mode(&text(body, "transportMode"))?;

        let (dev_path, tun_path) = (self.devices_target()?, self.tunnels_target()?);
        let _dev_lock = lock(&dev_path)?;
        let _tun_lock = lock(&tun_path)?;
        let dev_root = read_checked(&dev_path, &text(body, "devicesHash"))?;
        let mut tun_root = read_checked(&tun_path, &text(body, "tunnelsHash"))?.unwrap_or_else(|| json!({}));

        let is_new = body.get("isNew") == Some(&json!(true));
        let tun_obj = tun_root.as_object_mut().ok_or_else(|| bad("dkmt-devtunnels.json không hợp lệ"))?;
        let entries = child(tun_obj, "devices")?;
        let key = entries.keys().find(|k| k.trim().eq_ignore_ascii_case(&alias)).cloned();
        let known = key.is_some() || device_index(dev_root.as_ref(), &alias).is_some();
        if is_new && known {
            return Err(ApiError(409, format!("Bí danh {} đã tồn tại", alias)));
        }
        let key = key.unwrap_or_else(|| alias.clone());
        let entry = child(entries, &key)?;
        entry.insert("name".to_string(), json!(name));
        if mode == "direct" {
            entry.insert("transportMode".to_string(), json!("direct"));
        } else {
            entry.remove("transportMode");
        }
        // Blank means "keep what is stored": this page never receives stored secrets.
        for field in ["url", "token", "localSecret"] {
            let v = text(body, field);
            if !v.is_empty() {
                entry.insert(field.to_string(), json!(v));
            }
        }

        let dev_new = update_devices(dev_root, &tun_root, &alias, |d| {
            d.insert("alias".to_string(), json!(alias));
            d.insert("name".to_string(), json!(name));
            for (k, v) in [("deviceId", &device_id), ("preferredGui", &gui)] {
                if !v.is_empty() {
                    d.insert(k.to_string(), json!(v));
                }
            }
        }, !device_id.is_empty() || !gui.is_empty());
        self.commit(&dev_path, dev_new, &tun_path, &tun_root)
    }

    fn delete_device(&self, body: &Value) -> ApiResult {
        require_confirm(body)?;
        let alias = text(body, "alias");
        let (dev_path, tun_path) = (self.devices_target()?, self.tunnels_target()?);
        let _dev_lock = lock(&dev_path)?;
        let _tun_lock = lock(&tun_path)?;
        let mut dev_root = read_checked(&dev_path, &text(body, "devicesHash"))?;
        let mut tun_root = read_checked(&tun_path, &text(body, "tunnelsHash"))?.unwrap_or_else(|| json!({}));
        let mut found = false;
        if let Some(map) = tun_root.get_mut("devices").and_then(|d| d.as_object_mut()) {
            let before = map.len();
            map.retain(|k, _| !k.trim().eq_ignore_ascii_case(&alias));
            found |= map.len() != before;
        }
        if let Some(i) = device_index(dev_root.as_ref(), &alias) {
            if let Some(list) = dev_root.as_mut().and_then(device_list) {
                list.remove(i);
                found = true;
            }
        }
        if !found {
            return Err(ApiError(404, "Không tìm thấy bí danh này".to_string()));
        }
        self.commit(&dev_path, dev_root, &tun_path, &tun_root)
    }

    /// Validate both documents exactly as the router will read them, then write them.
    fn commit(
        &self,
        dev_path: &Path,
        dev_root: Option<Value>,
        tun_path: &Path,
        tun_root: &Value,
    ) -> ApiResult {
        let devices = match &dev_root {
            Some(v) => parse_devices(v)?,
            None => Vec::new(),
        };
        let tunnels = parse_tunnels(&self.env, tun_root, "", &devices)?;
        for d in &devices {
            resolve_device(&d.alias, &devices, &tunnels.tunnels, true)?;
        }
        if let Some(v) = &dev_root {
            write_json(dev_path, v)?;
        }
        write_json(tun_path, tun_root)?;
        Ok(json!({
            "ok": true,
            "devicesHash": file_hash(dev_path),
            "tunnelsHash": file_hash(tun_path),
        }))
    }

    /// Environment-variable skeleton for a Remote Agent. Placeholders only, never stored values.
    fn export_template(&self) -> ApiResult {
        let cfg = self.load()?;
        let mut tunnels = Map::new();
        let mut devices = Vec::new();
        for d in cfg.targets() {
            let direct = cfg.tunnel(&d.alias).is_some_and(|t| t.direct);
            let mut t = json!({ "name": d.name, "localSecret": "<local-secret>" });
            if direct {
                t["transportMode"] = json!("direct");
                t["url"] = json!("<https-url>");
            } else {
                t["url"] = json!("<https-tunnel-url>");
                t["token"] = json!("<devtunnel-connect-token>");
            }
            tunnels.insert(d.alias.clone(), t);
            let mut entry = json!({ "alias": d.alias, "name": d.name });
            if !d.device_id.is_empty() {
                entry["deviceId"] = json!("<desktop-commander-device-uuid>");
            }
            devices.push(entry);
        }
        Ok(json!({
            "DKMT_TUNNELS_JSON": { "devices": tunnels },
            "DKMT_DEVICES_JSON": { "version": 2, "devices": devices },
        }))
    }

    /// Pairing entry of this computer's own host. The only call that returns live secrets, and
    /// only after an explicit confirmation.
    fn export_host(&self, body: &Value) -> ApiResult {
        require_confirm(body)?;
        let st = doctor::read_host_state(&self.env.host_state_path())
            .ok_or_else(|| ApiError(404, "Máy này không chạy host".to_string()))?;
        let alias = text(&st, "alias");
        let mut entry = json!({
            "alias": if alias.is_empty() { local_hostname() } else { alias },
            "name": local_hostname(),
            "url": text(&st, "url"),
            "localSecret": text(&st, "localSecret"),
        });
        if text(&st, "transportMode").eq_ignore_ascii_case("direct") {
            entry["transportMode"] = json!("direct");
        } else {
            entry["token"] = json!(text(&st, "connectToken"));
        }
        Ok(json!({ "entry": entry }))
    }

    fn hostd(&self) -> Option<PathBuf> {
        let name = if cfg!(windows) { "dkmt-hostd.exe" } else { "dkmt-hostd" };
        let sibling = std::env::current_exe().ok()?.with_file_name(name);
        if sibling.is_file() {
            return Some(sibling);
        }
        find_executable(&self.env.home_dir(), "dkmt-hostd")
    }

    /// Its messages may quote tokens of the host, old or just minted, so both are redacted.
    fn host_command(&self, action: &str, limit_sec: u64) -> ApiResult {
        let path = self.env.host_state_path();
        let stored = || doctor::read_host_state(&path).map(|s| host_secrets(&s)).unwrap_or_default();
        let mut secrets = stored();
        let result = self.run_host_command(action, limit_sec);
        secrets.extend(stored());
        secrets.extend(match self.load() {
            Ok(cfg) => cfg.secrets,
            Err(_) => collect_secrets(&self.env, &AppConfig::default(), &[], &Default::default()),
        });
        redact(result, &secrets)
    }

    /// Runs one of two fixed `dkmt-hostd` actions. No part of the command comes from the request.
    fn run_host_command(&self, action: &str, limit_sec: u64) -> ApiResult {
        let state = self.env.host_state_path();
        if !state.is_file() {
            return Err(ApiError(404, "Máy này không chạy host".to_string()));
        }
        let exe = self
            .hostd()
            .ok_or_else(|| ApiError(404, "Không tìm thấy dkmt-hostd".to_string()))?;
        let mut cmd = Command::new(exe);
        cmd.arg(action).arg("--state-path").arg(&state);
        let out = run_with_timeout(&mut cmd, Duration::from_secs(limit_sec))
            .map_err(|_| ApiError(502, "dkmt-hostd không phản hồi kịp".to_string()))?;
        if !out.success {
            return Err(ApiError(502, format!("dkmt-hostd báo lỗi: {}", out.stderr.trim())));
        }
        let detail: Value = serde_json::from_str(out.stdout.trim()).unwrap_or(Value::Null);
        Ok(json!({ "ok": true, "detail": detail }))
    }
}

fn probe_typed_proxy(cfg: &Loaded, typed: &str) -> ApiResult {
    let remote = cfg
        .targets()
        .iter()
        .filter_map(|d| cfg.tunnel(&d.alias))
        .find(|t| t.is_configured() && t.url.starts_with("https://"))
        .map(|t| t.url.clone())
        .unwrap_or_else(|| DEFAULT_TEST_TARGET.to_string());
    let target = parse_basic_url(&remote)?;
    let proxy = if typed.is_empty() {
        match cfg.net("").route(&target)? {
            Route::Proxy(p) => p,
            Route::Direct(why) => {
                return Ok(json!({ "ok": true, "via": "direct", "detail": why }))
            }
        }
    } else {
        parse_proxy_url(typed)?
    };
    let source = if typed.is_empty() { proxy.source } else { "form" };
    Ok(match probe_proxy(&target, &proxy, Duration::from_secs(5)) {
        Ok(ms) => json!({
            "ok": true,
            "via": "proxy",
            "source": source,
            "detail": format!("CONNECT thành công sau {:.0} ms", ms),
        }),
        Err(why) => json!({ "ok": false, "via": "proxy", "source": source, "detail": why }),
    })
}

fn redact(result: ApiResult, secrets: &[String]) -> ApiResult {
    // Longest first, so a password inside a longer secret does not leave the rest behind.
    let mut secrets = secrets.to_vec();
    secrets.sort_by_key(|s| std::cmp::Reverse(s.len()));
    match result {
        Ok(v) => Ok(sanitize_value(&v, &secrets)),
        Err(ApiError(status, msg)) => Err(ApiError(status, sanitize_text(&msg, &secrets))),
    }
}

/// Secrets of this computer's own host, which are not part of the client configuration.
fn host_secrets(state: &Value) -> Vec<String> {
    let url = text(state, "url");
    let host = parse_basic_url(&url).map(|u| u.host).unwrap_or_default();
    let mut out = vec![text(state, "connectToken"), text(state, "localSecret"), url, host];
    out.retain(|s| s.len() >= 4);
    out
}

fn device_view(cfg: &Loaded, d: &Device) -> Value {
    let t = cfg.tunnel(&d.alias);
    let set = |f: fn(&TunnelEntry) -> &str| t.is_some_and(|t| !f(t).is_empty());
    json!({
        "alias": d.alias,
        "name": d.name,
        "transportMode": t.map(|t| t.transport()).unwrap_or("devtunnel"),
        "configured": t.is_some_and(|t| t.is_configured()),
        "urlMasked": t.map(|t| mask_url(&t.url)).unwrap_or_default(),
        "tokenSet": set(|t| &t.token),
        "secretSet": set(|t| &t.local_secret),
        "tokenExpiresInHours": t.filter(|t| !t.direct).and_then(|t| doctor::jwt_hours(&t.token)),
        "hasDeviceId": !d.device_id.is_empty(),
        "preferredGui": d.preferred_gui,
    })
}

fn text(v: &Value, key: &str) -> String {
    v.get(key).and_then(|x| x.as_str()).unwrap_or("").trim().to_string()
}

fn require_confirm(body: &Value) -> Result<(), ApiError> {
    if body.get("confirm") == Some(&json!(true)) {
        return Ok(());
    }
    Err(bad("Cần xác nhận trước khi thực hiện"))
}

fn check_new_alias(alias: &str) -> Result<(), ApiError> {
    let ok = (1..=32).contains(&alias.len())
        && alias.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-');
    if !ok {
        return Err(bad("Bí danh gồm 1-32 ký tự A-Z, 0-9, _ hoặc -"));
    }
    if is_reserved_alias(alias) {
        return Err(bad("Bí danh này trùng tên biến hệ thống, hãy chọn tên khác"));
    }
    Ok(())
}

fn file_hash(path: &Path) -> String {
    match fs::read(path) {
        Ok(b) => sha256(&b).iter().map(|x| format!("{:02x}", x)).collect(),
        Err(_) => "absent".to_string(),
    }
}

fn lock(path: &Path) -> Result<FileLock, ApiError> {
    if let Some(dir) = path.parent() {
        let _ = fs::create_dir_all(dir);
    }
    FileLock::acquire(path, Duration::from_secs(3))
        .map_err(|_| ApiError(409, "Tệp cấu hình đang bị chương trình khác khóa".to_string()))
}

/// Current document, provided the file is still the one the page was rendered from.
fn read_checked(path: &Path, expected_hash: &str) -> Result<Option<Value>, ApiError> {
    let conflict = || {
        let name = path.file_name().unwrap_or_default().to_string_lossy().to_string();
        ApiError(409, format!("{} đã thay đổi ngoài trang này", name))
    };
    let raw = match fs::read(path) {
        Ok(b) => b,
        Err(_) if expected_hash == "absent" => return Ok(None),
        Err(_) => return Err(conflict()),
    };
    let actual: String = sha256(&raw).iter().map(|x| format!("{:02x}", x)).collect();
    if actual != expected_hash {
        return Err(conflict());
    }
    let label = path.file_name().unwrap_or_default().to_string_lossy();
    Ok(Some(load_json_text(&String::from_utf8_lossy(&raw), &label, false)?))
}

fn write_json(path: &Path, v: &Value) -> Result<(), ApiError> {
    let mut s = serde_json::to_string_pretty(v).unwrap_or_default();
    s.push('\n');
    atomic_write_private(path, s.as_bytes())
        .map_err(|e| ApiError(500, format!("Không ghi được tệp cấu hình: {:?}", e.kind())))
}

fn child<'a>(
    obj: &'a mut Map<String, Value>,
    key: &str,
) -> Result<&'a mut Map<String, Value>, ApiError> {
    let slot = obj.entry(key.to_string()).or_insert(Value::Null);
    if slot.is_null() {
        *slot = json!({});
    }
    slot.as_object_mut().ok_or_else(|| bad("Cấu trúc tệp cấu hình không hợp lệ"))
}

fn device_list(root: &mut Value) -> Option<&mut Vec<Value>> {
    match root {
        Value::Array(a) => Some(a),
        Value::Object(o) => o.get_mut("devices")?.as_array_mut(),
        _ => None,
    }
}

fn device_index(root: Option<&Value>, alias: &str) -> Option<usize> {
    let root = root?;
    let list = root.as_array().or_else(|| root.get("devices")?.as_array())?;
    list.iter().position(|d| text(d, "alias").eq_ignore_ascii_case(alias))
}

/// Upsert into devices.json. Returns `None` when there is no such file and none is needed: with
/// tunnel entries alone, names from dkmt-devtunnels.json are already sufficient.
fn update_devices(
    root: Option<Value>,
    tunnels: &Value,
    alias: &str,
    edit: impl Fn(&mut Map<String, Value>),
    wanted: bool,
) -> Option<Value> {
    let mut root = match root {
        Some(r) => r,
        None if !wanted => return None,
        None => {
            // A new file becomes authoritative, so it must list every device already known.
            let known: Vec<Value> = tunnels["devices"]
                .as_object()
                .into_iter()
                .flatten()
                .filter(|(_, t)| !text(t, "name").is_empty())
                .map(|(k, t)| json!({ "alias": k, "name": text(t, "name") }))
                .collect();
            json!({ "version": 2, "devices": known })
        }
    };
    let index = device_index(Some(&root), alias);
    if let Some(list) = device_list(&mut root) {
        let mut entry = match index {
            Some(i) => list[i].as_object().cloned().unwrap_or_default(),
            None => Map::new(),
        };
        edit(&mut entry);
        match index {
            Some(i) => list[i] = Value::Object(entry),
            None => list.push(Value::Object(entry)),
        }
    }
    // Version 1 requires deviceId everywhere; move to version 2 once an entry has none.
    let missing_id = device_list(&mut root)
        .is_some_and(|l| l.iter().any(|d| text(d, "deviceId").is_empty()));
    if missing_id {
        let list = device_list(&mut root).map(std::mem::take).unwrap_or_default();
        root = json!({ "version": 2, "devices": list });
    }
    Some(root)
}

struct Request {
    method: String,
    path: String,
    headers: HashMap<String, String>,
    body: Vec<u8>,
}

fn read_request(reader: &mut BufReader<TcpStream>) -> Option<Request> {
    let mut head = reader.take(32 * 1024);
    let mut line = String::new();
    head.read_line(&mut line).ok()?;
    let mut parts = line.split_whitespace();
    let method = parts.next()?.to_string();
    let path = parts.next()?.split('?').next()?.to_string();
    let mut headers = HashMap::new();
    loop {
        line.clear();
        if head.read_line(&mut line).ok()? == 0 {
            return None;
        }
        let t = line.trim_end();
        if t.is_empty() {
            break;
        }
        let (k, v) = t.split_once(':')?;
        // A repeated security-relevant header is ambiguous, so the request is dropped.
        if headers.insert(k.to_ascii_lowercase(), v.trim().to_string()).is_some() {
            return None;
        }
    }
    if headers.contains_key("transfer-encoding") {
        return None;
    }
    let len: usize = match headers.get("content-length") {
        Some(v) => v.parse().ok()?,
        None => 0,
    };
    if len > MAX_BODY {
        return None;
    }
    let mut body = vec![0u8; len];
    reader.read_exact(&mut body).ok()?;
    Some(Request {
        method,
        path,
        headers,
        body,
    })
}

fn serve_connection(stream: TcpStream, ui: &Ui) {
    let _ = stream.set_nodelay(true);
    let _ = stream.set_read_timeout(Some(Duration::from_secs(10)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(10)));
    let mut reader = BufReader::new(stream);
    let Some(req) = read_request(&mut reader) else {
        let refused = ApiError(400, "Yêu cầu không hợp lệ".to_string());
        send_json(reader.get_mut(), &Err(refused));
        return;
    };
    if req.path == "/" {
        serve_page(reader.get_mut(), ui, &req);
        return;
    }
    let result = handle_api(ui, &req);
    send_json(reader.get_mut(), &result);
}

/// Checks shared by every request: exact Host (DNS rebinding) and same-origin fetch metadata.
fn check_origin(ui: &Ui, req: &Request, page: bool) -> Result<(), ApiError> {
    let header = |k: &str| req.headers.get(k).map(|s| s.as_str());
    if header("host") != Some(ui.host.as_str()) {
        return Err(ApiError(403, "Host không hợp lệ".to_string()));
    }
    let site_ok = match header("sec-fetch-site") {
        None | Some("same-origin") => true,
        Some("none") => page,
        Some(_) => false,
    };
    if !site_ok {
        return Err(ApiError(403, "Yêu cầu từ trang khác bị từ chối".to_string()));
    }
    let origin_ok = match header("origin") {
        Some(o) => o == ui.origin,
        None => req.method == "GET",
    };
    if !origin_ok {
        return Err(ApiError(403, "Origin không hợp lệ".to_string()));
    }
    Ok(())
}

fn handle_api(ui: &Ui, req: &Request) -> ApiResult {
    check_origin(ui, req, false)?;
    if !req.path.starts_with("/api/") {
        return Err(ApiError(404, "Không có trang này".to_string()));
    }
    if req.method != "GET" && req.method != "POST" {
        return Err(ApiError(405, "Phương thức không hỗ trợ".to_string()));
    }
    let closing = req.path == "/api/close";
    let mut body = Value::Null;
    if req.method == "POST" {
        let json_type = req.headers.get("content-type").is_some_and(|c| {
            c.split(';').next().unwrap_or("").trim().eq_ignore_ascii_case("application/json")
        });
        if !json_type && !closing {
            return Err(ApiError(415, "Cần Content-Type application/json".to_string()));
        }
        if !req.body.is_empty() {
            body = serde_json::from_slice(&req.body).map_err(|_| bad("JSON không hợp lệ"))?;
        }
    }
    if req.path == "/api/session" && req.method == "POST" {
        return ui.open_session(&body);
    }
    let mut token = req.headers.get("x-dkmt-ui-token").cloned().unwrap_or_default();
    if token.is_empty() && closing {
        // navigator.sendBeacon cannot set headers, so the token travels in its body.
        token = text(&body, "token");
    }
    if !ui.authorized(&token) {
        return Err(ApiError(401, "Phiên không hợp lệ".to_string()));
    }
    {
        let mut s = ui.session();
        s.last_seen = Instant::now();
        if !matches!(req.path.as_str(), "/api/heartbeat" | "/api/close" | "/api/state") {
            s.last_action = Instant::now();
        }
        if !closing {
            s.closing_since = None;
        }
    }
    ui.dispatch(&req.method, &req.path, &body)
}

fn reason(status: u16) -> &'static str {
    match status {
        200 => "OK",
        400 => "Bad Request",
        401 => "Unauthorized",
        403 => "Forbidden",
        404 => "Not Found",
        405 => "Method Not Allowed",
        409 => "Conflict",
        415 => "Unsupported Media Type",
        502 => "Bad Gateway",
        _ => "Error",
    }
}

fn send(stream: &mut TcpStream, status: u16, ctype: &str, csp: &str, body: &[u8]) {
    let mut out = format!(
        "HTTP/1.1 {} {}\r\nContent-Type: {}\r\nContent-Length: {}\r\nCache-Control: no-store\r\nContent-Security-Policy: {}\r\nX-Content-Type-Options: nosniff\r\nX-Frame-Options: DENY\r\nReferrer-Policy: no-referrer\r\nCross-Origin-Opener-Policy: same-origin\r\nCross-Origin-Resource-Policy: same-origin\r\nConnection: close\r\n\r\n",
        status,
        reason(status),
        ctype,
        body.len(),
        csp
    )
    .into_bytes();
    out.extend_from_slice(body);
    let _ = stream.write_all(&out);
    let _ = stream.flush();
}

fn send_json(stream: &mut TcpStream, result: &ApiResult) {
    let (status, body) = match result {
        Ok(v) => (200, v.to_string()),
        Err(ApiError(status, msg)) => (*status, json!({ "error": msg }).to_string()),
    };
    let csp = "default-src 'none'; frame-ancestors 'none'";
    send(stream, status, "application/json; charset=utf-8", csp, body.as_bytes());
}

fn serve_page(stream: &mut TcpStream, ui: &Ui, req: &Request) {
    let checked = if req.method == "GET" {
        check_origin(ui, req, true)
    } else {
        Err(ApiError(405, "Phương thức không hỗ trợ".to_string()))
    };
    if let Err(e) = checked {
        return send_json(stream, &Err(e));
    }
    let nonce = generate_random_secret_hex();
    let csp = format!(
        "default-src 'none'; script-src 'nonce-{0}'; style-src 'nonce-{0}'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
        nonce
    );
    let page = HTML.replace("__CSP_NONCE__", &nonce);
    send(stream, 200, "text/html; charset=utf-8", &csp, page.as_bytes());
}

#[cfg(windows)]
fn open_browser(url: &str) -> bool {
    use core::ffi::c_void;
    type ShellExecuteWFn = unsafe extern "system" fn(
        *mut c_void,
        *const u16,
        *const u16,
        *const u16,
        *const u16,
        i32,
    ) -> isize;
    let Some(p) = load_symbol(b"shell32.dll\0", b"ShellExecuteW\0") else {
        return false;
    };
    let wide = |s: &str| -> Vec<u16> { s.encode_utf16().chain(Some(0)).collect() };
    let (verb, target) = (wide("open"), wide(url));
    let null = core::ptr::null();
    // SAFETY: prototype as documented for ShellExecuteW; strings are NUL-terminated UTF-16.
    let code = unsafe {
        let f: ShellExecuteWFn = core::mem::transmute(p);
        f(core::ptr::null_mut(), verb.as_ptr(), target.as_ptr(), null, null, 1)
    };
    code > 32
}

#[cfg(not(windows))]
fn open_browser(url: &str) -> bool {
    use std::process::Stdio;
    let opener = if cfg!(target_os = "macos") { "open" } else { "xdg-open" };
    Command::new(opener)
        .arg(url)
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .is_ok()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn host_errors_are_redacted() {
        let state = json!({
            "connectToken": "tok-12345", "localSecret": "sec-12345", "url": "https://abc-1.example.net/",
        });
        let said = "failed: tok-12345 sec-12345 at https://abc-1.example.net/health (abc-1.example.net)";
        let result = redact(Err(ApiError(502, said.to_string())), &host_secrets(&state));
        let Err(ApiError(502, msg)) = result else {
            panic!("status must be kept");
        };
        assert!(!msg.contains("12345") && !msg.contains("abc-1"), "{msg}");
        assert!(host_secrets(&json!({})).is_empty());
    }
}
