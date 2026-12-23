//! `doctor`: seven read-only checks over configuration, proxy route, local host and every device.

use crate::cloud;
use crate::config::*;
use crate::daemon::daemon_cooldown;
use crate::gzip::accepts_gzip;
use crate::http_pool::{HttpPool, MAX_RESPONSE_BYTES};
use crate::netroute::{cooldown_remaining, read_system_proxy, Route};
use crate::router::{health_pc, parallel_map, request_health, round1, secs, ExecOutput};
use serde_json::{json, Map, Value};
use std::fs;
use std::path::Path;
use std::sync::Arc;
use std::time::Duration;

const TITLES: [(&str, &str); 7] = [
    ("config", "Tệp cấu hình"),
    ("proxy", "Tuyến proxy"),
    ("host", "Host cục bộ"),
    ("connectivity", "Kết nối từng máy"),
    ("token", "Hạn connect token"),
    ("identity", "Danh tính máy"),
    ("compression", "Nén gzip"),
];

pub fn run(
    env: &EnvCtx,
    files: &ConfigFiles,
    device: Option<&str>,
    timeout_sec: f64,
    as_json: bool,
) -> ExecOutput {
    let (report, code) = diagnose(env, files, device, secs(timeout_sec));
    if as_json {
        let text = serde_json::to_string_pretty(&report).unwrap_or_default();
        return ExecOutput::out(code, format!("{}\n", text));
    }
    ExecOutput::out(code, render_text(&report))
}

struct Checks(Vec<Value>);

impl Checks {
    fn add(&mut self, id: &str, status: &str, detail: impl Into<String>) {
        let title = TITLES.iter().find(|(k, _)| *k == id).map(|(_, t)| *t);
        self.0.push(json!({
            "id": id,
            "title": title.unwrap_or(id),
            "status": status,
            "detail": detail.into(),
        }));
    }
}

/// Returns the redacted report and the exit code: 0, 2 (configuration), 3 (wrong PC) or
/// 10 (a configured device is unreachable).
pub fn diagnose(
    env: &EnvCtx,
    files: &ConfigFiles,
    device: Option<&str>,
    timeout: Duration,
) -> (Value, i32) {
    let mut checks = Checks(Vec::new());
    let (host, host_status, host_detail) = local_host(env);

    let loaded = Loaded::load(env, files).and_then(|cfg| {
        let targets = match device {
            Some(d) => vec![cfg.resolve(d)?],
            None => cfg.targets(),
        };
        Ok((cfg, targets))
    });
    // After loading, because that may have created the files from the cloud bundle.
    let mut sources = config_sources(env, files);
    let app = match &loaded {
        Ok((cfg, _)) => Arc::clone(&cfg.app),
        Err(_) => Arc::new(AppConfig::load(env, files.config.as_deref()).unwrap_or_default()),
    };
    let (cloud_bundle, cloud_warning) = cloud::report(env, &app);
    sources["cloud_bundle"] = cloud_bundle;
    let (cfg, targets) = match loaded {
        Ok(v) => v,
        Err(e) => {
            checks.add("config", "fail", e.0);
            for id in ["proxy", "connectivity", "token", "identity", "compression"] {
                checks.add(id, "skip", "Bỏ qua vì cấu hình lỗi");
            }
            checks.0.insert(2, json!({
                "id": "host", "title": "Host cục bộ", "status": host_status, "detail": host_detail,
            }));
            let report = report_json(EXIT_IDENTITY_ERROR, checks, sources, Value::Null, host, vec![]);
            return (report, EXIT_IDENTITY_ERROR);
        }
    };

    let mut warnings = config_warnings(env, &cfg);
    if cfg.targets().is_empty() {
        warnings.push("chưa cấu hình máy nào".to_string());
    }
    if let Some(why) = cloud_warning {
        warnings.push(format!("không dùng được gói cấu hình đám mây: {}", why));
    }
    if warnings.is_empty() {
        checks.add("config", "ok", format!("{} máy đã khai báo", cfg.targets().len()));
    } else {
        checks.add("config", "warn", warnings.join("; "));
    }

    // Devices first: a proxy that turns out dead here then shows up as resting.
    let pool = HttpPool::new();
    let devices = parallel_map(&targets, |d| check_device(&pool, &cfg, d, timeout));
    let (proxy, proxy_status, proxy_detail) = proxy_report(env, &cfg, &targets);
    checks.add("proxy", proxy_status, proxy_detail);
    checks.add("host", host_status, host_detail);

    let configured: Vec<&Value> = devices.iter().filter(|d| d["configured"] == json!(true)).collect();
    let summary = |id: &str, checks: &mut Checks| {
        if configured.is_empty() {
            checks.add(id, "skip", "Chưa có máy nào cấu hình kênh chính");
            return;
        }
        let rank = |s: &str| ["skip", "ok", "warn", "fail"].iter().position(|x| *x == s).unwrap_or(0);
        let mut worst = "skip";
        let mut parts = Vec::new();
        for d in &configured {
            let c = &d["checks"][id];
            let status = c["status"].as_str().unwrap_or("skip");
            if rank(status) > rank(worst) {
                worst = status;
            }
            parts.push(format!(
                "{}: {}",
                d["alias"].as_str().unwrap_or(""),
                c["detail"].as_str().unwrap_or("")
            ));
        }
        checks.add(id, worst, parts.join("; "));
    };
    for id in ["connectivity", "token", "identity", "compression"] {
        summary(id, &mut checks);
    }

    let any = |id: &str| configured.iter().any(|d| d["checks"][id]["status"] == json!("fail"));
    let config_failed = proxy_status == "fail"
        || configured.iter().any(|d| d["config_error"] == json!(true));
    let code = if config_failed {
        EXIT_IDENTITY_ERROR
    } else if any("identity") {
        EXIT_WRONG_PC
    } else if any("connectivity") {
        EXIT_TRANSPORT_ERROR
    } else {
        EXIT_OK
    };
    let report = report_json(code, checks, sources, proxy, host, devices);
    (sanitize_value(&report, &cfg.secrets), code)
}

fn report_json(
    code: i32,
    checks: Checks,
    sources: Value,
    proxy: Value,
    host: Value,
    devices: Vec<Value>,
) -> Value {
    json!({
        "ok": code == EXIT_OK,
        "exit_code": code,
        "version": VERSION,
        "build": BUILD_ID,
        "engine": "rust-dkmt-router",
        "computer": local_hostname(),
        "checks": checks.0,
        "config": sources,
        "proxy": proxy,
        "host": host,
        "devices": devices,
    })
}

/// Which source is used for each file, and which existing files it hides.
fn config_sources(env: &EnvCtx, files: &ConfigFiles) -> Value {
    let entry = |flag: &Option<String>, var: &str, candidates: Vec<std::path::PathBuf>| {
        let existing: Vec<String> = candidates
            .iter()
            .filter(|p| p.is_file())
            .map(|p| p.display().to_string())
            .collect();
        let (source, shadowed) = if let Some(f) = flag {
            (json!(f), existing)
        } else if env.get(var).is_some() {
            (json!(format!("env:{}", var)), existing)
        } else {
            match existing.split_first() {
                Some((first, rest)) => (json!(first), rest.to_vec()),
                None => (Value::Null, Vec::new()),
            }
        };
        json!({ "source": source, "shadowed": shadowed })
    };
    json!({
        "config.json": entry(&files.config, "DKMT_CONFIG_JSON", vec![AppConfig::default_path(env)]),
        "devices.json": entry(
            &files.devices,
            "DKMT_DEVICES_JSON",
            device_file_candidates(env).to_vec(),
        ),
        "dkmt-devtunnels.json": entry(
            &files.tunnels,
            "DKMT_TUNNELS_JSON",
            tunnel_file_candidates(env).to_vec(),
        ),
    })
}

fn config_warnings(env: &EnvCtx, cfg: &Loaded) -> Vec<String> {
    let mut out = Vec::new();
    if !cfg.app.unknown_keys.is_empty() {
        out.push(format!("config.json có khóa lạ: {}", cfg.app.unknown_keys.join(", ")));
    }
    let existing = |list: &[std::path::PathBuf]| list.iter().filter(|p| p.is_file()).count();
    if env.get("DKMT_DEVICES_JSON").is_none() && existing(&device_file_candidates(env)) > 1 {
        out.push("nhiều tệp devices.json, chỉ dùng tệp đầu tiên".to_string());
    }
    if env.get("DKMT_TUNNELS_JSON").is_none() && existing(&tunnel_file_candidates(env)) > 1 {
        out.push("nhiều tệp dkmt-devtunnels.json, chỉ dùng tệp đầu tiên".to_string());
    }
    if cfg.has_devices_source {
        let known: Vec<String> =
            cfg.devices.iter().map(|d| d.alias.to_ascii_lowercase()).collect();
        let mut stray: Vec<&str> = cfg
            .tunnels
            .tunnels
            .iter()
            .filter(|(k, _)| !known.contains(k))
            .map(|(_, t)| t.alias.as_str())
            .collect();
        stray.sort_unstable();
        if !stray.is_empty() {
            out.push(format!("có tunnel nhưng thiếu trong devices.json: {}", stray.join(", ")));
        }
    }
    if let Some(t) = cfg.tunnels.tunnels.values().find(|t| !t.source_file.is_empty()) {
        if readable_by_others(Path::new(&t.source_file)) {
            out.push("dkmt-devtunnels.json đọc được bởi người dùng khác (nên chmod 600)".to_string());
        }
    }
    out
}

#[cfg(unix)]
fn readable_by_others(path: &Path) -> bool {
    use std::os::unix::fs::PermissionsExt;
    fs::metadata(path).is_ok_and(|m| m.permissions().mode() & 0o077 != 0)
}

#[cfg(not(unix))]
fn readable_by_others(_path: &Path) -> bool {
    false
}

/// Route to one device without exposing the proxy address.
fn route_json(env: &EnvCtx, cfg: &Loaded, alias: &str, url: &str) -> Result<Value, IdentityError> {
    let route = cfg.net(alias).route(&parse_basic_url(url)?)?;
    Ok(match route {
        Route::Direct(why) => json!({ "via": "direct", "reason": why }),
        Route::Proxy(p) => {
            let left = cooldown_remaining(&p.cache_key)
                .map(|d| d.as_secs_f64())
                .or_else(|| daemon_cooldown(env, &p.cache_key))
                .unwrap_or(0.0);
            json!({
                "via": "proxy",
                "source": p.source,
                "proxy": mask_url(&p.raw_url),
                "fallback_direct": p.may_go_direct,
                "cooldown_remaining_sec": round1(left),
            })
        }
    })
}

fn proxy_report(env: &EnvCtx, cfg: &Loaded, targets: &[Device]) -> (Value, &'static str, String) {
    let sys = read_system_proxy();
    let mode = cfg.app.proxy.mode.as_str();
    let mut routes = Map::new();
    let mut via_proxy = 0;
    let mut cooling = false;
    for d in targets {
        let Some(t) = cfg.tunnel(&d.alias).filter(|t| t.is_configured()) else {
            continue;
        };
        match route_json(env, cfg, &d.alias, &t.url) {
            Ok(r) => {
                via_proxy += usize::from(r["via"] == json!("proxy"));
                cooling |= r["cooldown_remaining_sec"].as_f64().unwrap_or(0.0) > 0.0;
                routes.insert(d.alias.clone(), r);
            }
            Err(e) => return (Value::Null, "fail", e.0),
        }
    }
    let pac_unused = sys.pac && cfg.app.proxy.use_system_proxy && via_proxy == 0;
    let report = json!({
        "mode": mode,
        "use_system_proxy": cfg.app.proxy.use_system_proxy,
        "system_proxy_enabled": sys.enabled,
        "pac_configured": sys.pac,
        "routes": routes,
    });
    let mut detail = format!("chế độ {}, {} máy đi qua proxy", mode, via_proxy);
    if cooling {
        detail.push_str(", proxy đang tạm nghỉ nên đi thẳng");
    }
    if pac_unused {
        detail.push_str("; Windows dùng PAC nhưng công cụ chưa hỗ trợ PAC, hãy đặt proxy.url");
    }
    let status = if cooling || pac_unused { "warn" } else { "ok" };
    (report, status, detail)
}

/// State of the host supervisor on this computer, without its secrets.
pub fn local_host(env: &EnvCtx) -> (Value, &'static str, String) {
    let path = env.host_state_path();
    let Some(st) = read_host_state(&path) else {
        return (Value::Null, "skip", "Máy này không chạy host".to_string());
    };
    let s = |k: &str| st.get(k).and_then(|v| v.as_str()).unwrap_or("");
    let port = st.get("port").and_then(|v| v.as_u64()).unwrap_or(0) as u16;
    let direct = s("transportMode").eq_ignore_ascii_case("direct");
    let health = probe_loopback(port, s("localSecret"));
    let ready = health.get("mcpReady") == Some(&json!(true));
    let hours = jwt_hours(s("connectToken"));
    let out = json!({
        "state_file": path.display().to_string(),
        "alias": s("alias"),
        "port": port,
        "transport_mode": if direct { "direct" } else { "devtunnel" },
        "url_masked": mask_url(s("url")),
        "running": health.is_object(),
        "mcp_ready": ready,
        "engine": health.get("engine").cloned().unwrap_or(Value::Null),
        "token_expires_in_hours": hours,
        "has_secret": !s("localSecret").is_empty(),
    });
    let expired = !direct && hours.is_some_and(|h| h <= 0.0);
    if !ready {
        return (out, "warn", format!("Cổng {} chưa sẵn sàng", port));
    }
    if expired {
        return (out, "warn", "Host chạy nhưng connect token đã hết hạn".to_string());
    }
    (out, "ok", format!("Đang chạy trên cổng {}", port))
}

pub fn read_host_state(path: &Path) -> Option<Value> {
    let raw = fs::read_to_string(path).ok()?;
    serde_json::from_str(raw.trim_start_matches('\u{feff}')).ok()
}

/// Health of a bridge on loopback, or `Null`.
fn probe_loopback(port: u16, secret: &str) -> Value {
    if port == 0 || assert_header_safe_ascii(secret, "secret").is_err() {
        return Value::Null;
    }
    let env = EnvCtx::default();
    let app = AppConfig::default();
    let url = format!("http://127.0.0.1:{}/health", port);
    let headers = [("X-DKMT-Secret".to_string(), secret.to_string())];
    let timeout = Duration::from_secs(2);
    let res = HttpPool::new().request(
        &crate::http_pool::HttpReq {
            method: "GET",
            url: &url,
            headers: &headers,
            body: None,
            connect_timeout: timeout,
            read_timeout: timeout,
            expected_rpc_id: None,
            allow_stale_retry: false,
            max_body: MAX_RESPONSE_BYTES,
        },
        &crate::http_pool::NetCtx {
            env: &env,
            app: &app,
            alias: None,
        },
    );
    match res {
        Ok(r) if r.status == 200 => serde_json::from_slice(&r.body).unwrap_or(Value::Null),
        _ => Value::Null,
    }
}

pub fn jwt_hours(token: &str) -> Option<f64> {
    jwt_exp(token).map(|exp| round1((exp - now_epoch_f64()) / 3600.0))
}

pub fn check_device(pool: &HttpPool, cfg: &Loaded, device: &Device, timeout: Duration) -> Value {
    let mut out = json!({
        "alias": device.alias,
        "name": device.name,
        "configured": false,
        "has_device_id": !device.device_id.is_empty(),
        "preferred_gui": device.preferred_gui,
    });
    let Some(mut tunnel) = cfg.tunnel(&device.alias).filter(|t| t.is_configured()).cloned() else {
        out["status"] = json!("unconfigured");
        return out;
    };
    let check = |status: &str, detail: String| json!({ "status": status, "detail": detail });
    out["configured"] = json!(true);
    out["transport"] = json!(tunnel.transport());
    out["url_masked"] = json!(mask_url(&tunnel.url));
    match route_json(&cfg.env, cfg, &device.alias, &tunnel.url) {
        Ok(r) => out["route"] = r,
        Err(e) => {
            out["config_error"] = json!(true);
            out["status"] = json!("fail");
            out["checks"] = json!({ "connectivity": check("fail", e.0) });
            return out;
        }
    }

    let mut secrets = cfg.secrets.clone();
    let before = tunnel.token.clone();
    let (res, latency) = request_health(pool, cfg, &mut tunnel, &mut secrets, timeout);
    let token = if tunnel.direct {
        check("skip", "chế độ direct không dùng connect token".to_string())
    } else {
        let refreshable = can_refresh_token(cfg, &tunnel);
        let renewed = tunnel.token != before;
        let hours = jwt_hours(&tunnel.token);
        out["token"] = json!({
            "expires_in_hours": hours,
            "auto_refresh": refreshable,
            "refreshed_now": renewed,
        });
        let how = if refreshable { "tự gia hạn được" } else { "không tự gia hạn được" };
        match hours {
            None => check("ok", "token không ghi hạn dùng".to_string()),
            Some(h) if h <= 0.0 => check("warn", format!("đã hết hạn, {}", how)),
            Some(h) if h < 2.0 && !refreshable => check("warn", format!("còn {} giờ, {}", h, how)),
            Some(h) => check("ok", format!("còn {} giờ, {}", h, how)),
        }
    };

    let mut identity = check("skip", "chưa kết nối được".to_string());
    let mut gzip = identity.clone();
    let connectivity = match &res {
        Err(e) => check("fail", sanitize_text(&e.reason, &secrets)),
        Ok(r) => {
            let t = r.timings.unwrap_or_default();
            out["latency_ms"] = json!(latency);
            out["connect"] = json!({
                "via": r.via,
                "dns_ms": round1(t.dns_ms),
                "tcp_ms": round1(t.tcp_ms),
                "proxy_ms": round1(t.proxy_ms),
                "tls_ms": round1(t.tls_ms),
            });
            let pay: Value = serde_json::from_slice(&r.body).unwrap_or(Value::Null);
            let actual = health_pc(&pay, &r.headers);
            if r.status == 200 && !actual.is_empty() {
                identity = if computer_names_match(&actual, &device.name) {
                    check("ok", format!("đúng máy {}", actual))
                } else {
                    check("fail", format!("Wrong PC: expected {}, actual {}", device.name, actual))
                };
                let yes = accepts_gzip(r.headers.get("accept-encoding").map(|s| s.as_str()));
                out["gzip"] = json!(yes);
                gzip = if yes {
                    check("ok", "hai chiều".to_string())
                } else {
                    check("warn", "máy đích chưa hỗ trợ (host cũ hơn 4.2)".to_string())
                };
            }
            let ready = pay.get("mcpReady") == Some(&json!(true));
            out["mcp_ready"] = json!(ready);
            out["dc_version"] = pay.get("dcVersion").cloned().unwrap_or(Value::Null);
            out["host_engine"] = pay.get("engine").cloned().unwrap_or(Value::Null);
            if r.status != 200 || actual.is_empty() {
                check("fail", format!("HTTP {}", r.status))
            } else if !ready {
                check("warn", format!("{} ms, Desktop Commander chưa sẵn sàng", latency))
            } else {
                check("ok", format!("{} ms", latency))
            }
        }
    };
    let all = [&connectivity, &token, &identity, &gzip];
    let has = |s: &str| all.iter().any(|c| c["status"] == json!(s));
    out["status"] = json!(if has("fail") {
        "fail"
    } else if has("warn") {
        "warn"
    } else {
        "ok"
    });
    out["checks"] = json!({
        "connectivity": connectivity,
        "token": token,
        "identity": identity,
        "compression": gzip,
    });
    out
}

fn render_text(report: &Value) -> String {
    let mut out = format!(
        "dkmt-router doctor {} trên {}\n",
        VERSION,
        report["computer"].as_str().unwrap_or("")
    );
    for (i, c) in report["checks"].as_array().into_iter().flatten().enumerate() {
        let mark = match c["status"].as_str().unwrap_or("") {
            "ok" => "ĐẠT",
            "warn" => "CẢNH BÁO",
            "fail" => "LỖI",
            _ => "BỎ QUA",
        };
        out.push_str(&format!(
            "{}. [{}] {}: {}\n",
            i + 1,
            mark,
            c["title"].as_str().unwrap_or(""),
            c["detail"].as_str().unwrap_or("")
        ));
    }
    out.push_str(&format!("Mã thoát: {}\n", report["exit_code"]));
    out
}
