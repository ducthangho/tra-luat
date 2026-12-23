use crate::config::{
    build_tunnel_headers, collect_secrets, jwt_is_expiring, load_devices, load_tunnels,
    resolve_device, sanitize_text, sanitize_value, try_auto_refresh_tunnel_token, Device,
    TunnelEntry, EXIT_FALLBACK_REQUIRED, EXIT_IDENTITY_ERROR, EXIT_OK,
    EXIT_OUTCOME_UNKNOWN, EXIT_TOOL_ERROR, EXIT_TRANSPORT_ERROR, EXIT_WRONG_PC,
};
use crate::http_pool::{matches_rpc_response, validate_proxy_for_url, HttpPool, Stage};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::collections::HashMap;
use std::thread;
use std::time::{Duration, Instant};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExecOutput {
    pub exit_code: i32,
    pub stdout: String,
    pub stderr: String,
}

impl ExecOutput {
    pub fn ok_out(s: impl Into<String>) -> Self {
        Self {
            exit_code: EXIT_OK,
            stdout: s.into(),
            stderr: String::new(),
        }
    }

    pub fn err_out(code: i32, stderr: impl Into<String>) -> Self {
        Self {
            exit_code: code,
            stdout: String::new(),
            stderr: stderr.into(),
        }
    }
}

pub fn is_read_only_tool(name: &str) -> bool {
    matches!(
        name,
        "list_devices"
            | "get_config"
            | "list_directory"
            | "read_file"
            | "read_multiple_files"
            | "get_file_info"
            | "list_sessions"
            | "list_processes"
            | "list_searches"
            | "get_usage_stats"
            | "get_recent_tool_calls"
    )
}

pub fn can_auto_fallback(tool_name: &str, stage: Stage) -> bool {
    stage == Stage::PreExec || is_read_only_tool(tool_name)
}

pub fn is_pre_exec_status(code: u16) -> bool {
    matches!(code, 401 | 403 | 404 | 405 | 407 | 429)
}

pub fn is_client_req_status(code: u16) -> bool {
    matches!(code, 400 | 413 | 415)
}

pub fn parse_executed_false(raw: &[u8]) -> (bool, String) {
    if raw.is_empty() {
        return (false, String::new());
    }
    let Ok(val) = serde_json::from_slice::<Value>(raw) else {
        return (false, String::new());
    };
    let Some(obj) = val.as_object() else {
        return (false, String::new());
    };
    if obj.get("executed") == Some(&Value::Bool(false)) {
        let msg = obj
            .get("error")
            .or_else(|| obj.get("message"))
            .and_then(|v| v.as_str())
            .unwrap_or("")
            .trim()
            .to_string();
        return (true, msg);
    }
    if let Some(err_obj) = obj.get("error").and_then(|v| v.as_object()) {
        if let Some(data_obj) = err_obj.get("data").and_then(|v| v.as_object()) {
            if data_obj.get("executed") == Some(&Value::Bool(false)) {
                let msg = err_obj
                    .get("message")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                return (true, msg);
            }
        }
    }
    (false, String::new())
}

pub fn parse_rpc_response_body(raw: &[u8], content_type: &str, expected_id: &Value) -> Result<Value, String> {
    let media = content_type.split(';').next().unwrap_or("").trim().to_ascii_lowercase();
    let text = std::str::from_utf8(raw).map_err(|_| "Invalid UTF-8 RPC response".to_string())?;
    if media == "text/event-stream" {
        let mut data_lines: Vec<&str> = Vec::new();
        let flush = |lines: &mut Vec<&str>| -> Option<Value> {
            if lines.is_empty() {
                return None;
            }
            let joined = lines.join("\n");
            lines.clear();
            let t = joined.trim();
            if t.is_empty() || t == "[DONE]" {
                return None;
            }
            let val = serde_json::from_str::<Value>(t).ok()?;
            if matches_rpc_response(&val, expected_id) {
                return Some(val);
            }
            None
        };
        for raw_line in text.split('\n') {
            let line = raw_line.strip_suffix('\r').unwrap_or(raw_line);
            if line.is_empty() {
                if let Some(found) = flush(&mut data_lines) {
                    return Ok(found);
                }
                continue;
            }
            if line.starts_with(':') {
                continue;
            }
            if let Some(rest) = line.strip_prefix("data:") {
                data_lines.push(rest.strip_prefix(' ').unwrap_or(rest));
            }
        }
        if let Some(found) = flush(&mut data_lines) {
            return Ok(found);
        }
        return Err("Empty or invalid SSE payload".to_string());
    }

    let val = serde_json::from_str::<Value>(text).map_err(|_| "Invalid RPC JSON".to_string())?;
    if !val.is_object() {
        return Err("Invalid RPC object".to_string());
    }
    Ok(val)
}

pub fn detect_actual_pc(headers: &HashMap<String, String>, rpc_obj: Option<&Value>) -> String {
    if let Some(h) = headers.get("x-dkmt-actual-computer") {
        let t = h.trim();
        if !t.is_empty() {
            return t.to_string();
        }
    }
    if let Some(obj) = rpc_obj.and_then(|v| v.as_object()) {
        if let Some(meta_pc) = obj
            .get("result")
            .and_then(|r| r.get("_dkmt"))
            .and_then(|m| m.get("pc"))
            .and_then(|p| p.as_str())
        {
            let t = meta_pc.trim();
            if !t.is_empty() {
                return t.to_string();
            }
        }
    }
    String::new()
}

pub fn is_wrong_pc_response(
    expected_pc: &str,
    headers: &HashMap<String, String>,
    rpc_obj: Option<&Value>,
) -> Option<String> {
    let actual = detect_actual_pc(headers, rpc_obj);
    if !actual.is_empty() && !expected_pc.is_empty() && !actual.eq_ignore_ascii_case(expected_pc) {
        return Some(format!(
            "Wrong PC: expected {}, actual {}",
            expected_pc, actual
        ));
    }
    if let Some(err_obj) = rpc_obj
        .and_then(|v| v.get("error"))
        .and_then(|e| e.as_object())
    {
        if err_obj.get("code").and_then(|c| c.as_i64()) == Some(-32003) {
            return Some(
                err_obj
                    .get("message")
                    .and_then(|m| m.as_str())
                    .unwrap_or("Wrong PC")
                    .to_string(),
            );
        }
        if err_obj
            .get("data")
            .and_then(|d| d.get("code"))
            .and_then(|c| c.as_str())
            .is_some_and(|c| c.eq_ignore_ascii_case("WRONG_PC"))
        {
            return Some(
                err_obj
                    .get("message")
                    .and_then(|m| m.as_str())
                    .unwrap_or("Wrong PC")
                    .to_string(),
            );
        }
    }
    None
}

pub fn extract_content_text(result: &Value) -> String {
    if let Some(s) = result.as_str() {
        return s.to_string();
    }
    if let Some(arr) = result.get("content").and_then(|c| c.as_array()) {
        let mut parts = Vec::new();
        for item in arr {
            if let Some(obj) = item.as_object() {
                if obj.get("type").and_then(|t| t.as_str()) == Some("text") {
                    if let Some(txt) = obj.get("text").and_then(|t| t.as_str()) {
                        parts.push(txt.to_string());
                    }
                } else if let Ok(s) = serde_json::to_string(item) {
                    parts.push(s);
                }
            }
        }
        if !parts.is_empty() {
            return parts.join("\n");
        }
    }
    serde_json::to_string_pretty(result).unwrap_or_default()
}

pub struct McpHttpResult {
    pub ok: bool,
    pub http_status: u16,
    pub resp_headers: HashMap<String, String>,
    pub rpc_obj: Option<Value>,
    pub err_reason: String,
    pub stage: Stage,
    pub elapsed_ms: f64,
    pub is_identity_err: bool,
}

pub fn call_mcp_http(
    pool: &HttpPool,
    url: &str,
    headers: &[(String, String)],
    tool_name: &str,
    arguments: &Value,
    connect_timeout: Duration,
    read_timeout: Duration,
) -> McpHttpResult {
    let expected_id = json!(1);
    let payload = json!({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments,
        }
    });
    let body = serde_json::to_vec(&payload).unwrap_or_default();
    let mut req_headers = headers.to_vec();
    req_headers.push(("Content-Type".to_string(), "application/json".to_string()));

    let t0 = Instant::now();
    let resp = match pool.request(
        "POST",
        url,
        &req_headers,
        Some(&body),
        connect_timeout,
        read_timeout,
        Some(&expected_id),
        is_read_only_tool(tool_name),
    ) {
        Ok(r) => r,
        Err(e) => {
            return McpHttpResult {
                ok: false,
                http_status: 0,
                resp_headers: HashMap::new(),
                rpc_obj: None,
                err_reason: e.reason,
                stage: e.stage,
                elapsed_ms: round1(t0.elapsed().as_secs_f64() * 1000.0),
                is_identity_err: e.is_identity,
            };
        }
    };
    let elapsed_ms = round1(t0.elapsed().as_secs_f64() * 1000.0);

    if (300..400).contains(&resp.status) {
        return McpHttpResult {
            ok: false,
            http_status: resp.status,
            resp_headers: resp.headers,
            rpc_obj: None,
            err_reason: format!("redirect_rejected_http_{}", resp.status),
            stage: Stage::PreExec,
            elapsed_ms,
            is_identity_err: false,
        };
    }

    if !(200..300).contains(&resp.status) {
        let (exec_false, err_msg) = parse_executed_false(&resp.body);
        if is_client_req_status(resp.status) && exec_false {
            let detail = if err_msg.is_empty() {
                format!("http_{}_not_executed", resp.status)
            } else {
                format!("http_{}_not_executed: {}", resp.status, err_msg)
            };
            return McpHttpResult {
                ok: false,
                http_status: resp.status,
                resp_headers: resp.headers,
                rpc_obj: None,
                err_reason: detail,
                stage: Stage::ClientNotExecuted,
                elapsed_ms,
                is_identity_err: false,
            };
        }
        if exec_false || is_pre_exec_status(resp.status) {
            let detail = if exec_false && !err_msg.is_empty() {
                format!("http_{}: {}", resp.status, err_msg)
            } else {
                format!("http_{}", resp.status)
            };
            return McpHttpResult {
                ok: false,
                http_status: resp.status,
                resp_headers: resp.headers,
                rpc_obj: None,
                err_reason: detail,
                stage: Stage::PreExec,
                elapsed_ms,
                is_identity_err: false,
            };
        }
        return McpHttpResult {
            ok: false,
            http_status: resp.status,
            resp_headers: resp.headers,
            rpc_obj: None,
            err_reason: format!("http_{}", resp.status),
            stage: Stage::PostSend,
            elapsed_ms,
            is_identity_err: false,
        };
    }

    let ct = resp.headers.get("content-type").cloned().unwrap_or_default();
    match parse_rpc_response_body(&resp.body, &ct, &expected_id) {
        Ok(rpc_obj) => McpHttpResult {
            ok: true,
            http_status: resp.status,
            resp_headers: resp.headers,
            rpc_obj: Some(rpc_obj),
            err_reason: String::new(),
            stage: Stage::PostSend,
            elapsed_ms,
            is_identity_err: false,
        },
        Err(_) => McpHttpResult {
            ok: false,
            http_status: resp.status,
            resp_headers: resp.headers,
            rpc_obj: None,
            err_reason: "invalid_json_or_sse_response".to_string(),
            stage: Stage::PostSend,
            elapsed_ms,
            is_identity_err: false,
        },
    }
}

fn round1(v: f64) -> f64 {
    (v * 10.0).round() / 10.0
}

fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

fn probe_single_device(
    pool: &HttpPool,
    device: &Device,
    tunnel_opt: Option<TunnelEntry>,
    timeout: Duration,
) -> Value {
    let alias = &device.alias;
    let name = &device.name;
    let Some(mut tunnel) = tunnel_opt else {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": "Unconfigured",
            "online": false,
            "elapsed_ms": Value::Null,
            "preferred_transport": "desktop-commander-mcp",
        });
    };
    if tunnel.url.is_empty() || tunnel.token.is_empty() {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": "Unconfigured",
            "online": false,
            "elapsed_ms": Value::Null,
            "preferred_transport": "desktop-commander-mcp",
        });
    }

    let mut dummy_secrets = Vec::new();
    if jwt_is_expiring(&tunnel.token, 120) {
        let _ = try_auto_refresh_tunnel_token(&mut tunnel, &mut dummy_secrets);
    }

    let health_url = format!("{}/health", tunnel.url);
    let mut headers = build_tunnel_headers(&tunnel, None);
    let mut t0 = Instant::now();
    let mut res = pool.request("GET", &health_url, &headers, None, timeout, timeout, None, true);
    if let Ok(ref r) = res {
        if r.status == 401 && !r.headers.contains_key("x-dkmt-actual-computer") {
            if try_auto_refresh_tunnel_token(&mut tunnel, &mut dummy_secrets) {
                headers = build_tunnel_headers(&tunnel, None);
                t0 = Instant::now();
                res = pool.request("GET", &health_url, &headers, None, timeout, timeout, None, true);
            }
        }
    }

    let Ok(resp) = res else {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": "Offline",
            "online": false,
            "elapsed_ms": Value::Null,
            "preferred_transport": "desktop-commander-mcp",
        });
    };
    let elapsed_ms = round1(t0.elapsed().as_secs_f64() * 1000.0);

    if (300..400).contains(&resp.status) {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": format!("Offline (Redirect HTTP {} blocked)", resp.status),
            "online": false,
            "elapsed_ms": elapsed_ms,
            "preferred_transport": "desktop-commander-mcp",
        });
    }
    if resp.status != 200 {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": format!("Offline (HTTP {})", resp.status),
            "online": false,
            "elapsed_ms": elapsed_ms,
            "preferred_transport": "desktop-commander-mcp",
        });
    }
    let Ok(payload) = serde_json::from_slice::<Value>(&resp.body) else {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": "Offline",
            "online": false,
            "elapsed_ms": elapsed_ms,
            "preferred_transport": "desktop-commander-mcp",
        });
    };
    let actual_pc = payload
        .get("pc")
        .and_then(|v| v.as_str())
        .or_else(|| resp.headers.get("x-dkmt-actual-computer").map(|s| s.as_str()))
        .unwrap_or("")
        .trim()
        .to_string();
    if !actual_pc.is_empty() && !actual_pc.eq_ignore_ascii_case(name) {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": "Misconfigured (Wrong PC)",
            "online": false,
            "elapsed_ms": elapsed_ms,
            "preferred_transport": "blocked-wrong-pc",
        });
    }
    let ok_flag = payload.get("ok").and_then(|v| v.as_bool()).unwrap_or(false);
    if !ok_flag || actual_pc.is_empty() {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": "Offline",
            "online": false,
            "elapsed_ms": elapsed_ms,
            "preferred_transport": "desktop-commander-mcp",
        });
    }
    let mcp_ready = payload
        .get("mcpReady")
        .and_then(|v| v.as_bool())
        .unwrap_or(false);
    let dc_ver = payload
        .get("dcVersion")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .to_string();
    let tools_cnt = payload
        .get("toolsCount")
        .and_then(|v| v.as_i64())
        .unwrap_or(0);
    if !mcp_ready {
        return json!({
            "alias": alias,
            "name": name,
            "devtunnel_status": "Degraded (MCP not ready)",
            "online": false,
            "elapsed_ms": elapsed_ms,
            "dc_version": dc_ver,
            "mcp_ready": false,
            "tools_count": tools_cnt,
            "preferred_transport": "desktop-commander-mcp",
        });
    }
    json!({
        "alias": alias,
        "name": name,
        "devtunnel_status": format!("Online ({:.1} ms)", elapsed_ms),
        "online": true,
        "elapsed_ms": elapsed_ms,
        "dc_version": dc_ver,
        "mcp_ready": true,
        "tools_count": tools_cnt,
        "preferred_transport": "devtunnel",
    })
}

pub fn execute_list_devices(
    pool: &HttpPool,
    devices_file: Option<&str>,
    tunnels_file: Option<&str>,
    connect_timeout_sec: f64,
    as_json: bool,
) -> ExecOutput {
    let (devices, _) = match load_devices(devices_file) {
        Ok(r) => r,
        Err(e) => return ExecOutput::err_out(EXIT_IDENTITY_ERROR, format!("Configuration error: {}\n", e.0)),
    };
    let tun_cfg = match load_tunnels(tunnels_file, &devices) {
        Ok(t) => t,
        Err(e) => {
            let secs = collect_secrets(&devices, &Default::default());
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                format!("Configuration error: {}\n", sanitize_text(&e.0, &secs)),
            );
        }
    };

    let mut targets: Vec<Device> = devices;
    if targets.is_empty() {
        for t in tun_cfg.tunnels.values() {
            if !t.name.is_empty() {
                targets.push(Device {
                    alias: t.alias.clone(),
                    name: t.name.clone(),
                    device_id: String::new(),
                });
            }
        }
        targets.sort_by(|a, b| a.alias.cmp(&b.alias));
    }

    let timeout = Duration::from_secs_f64(connect_timeout_sec.max(0.1));
    let results: Vec<Value> = thread::scope(|s| {
        let mut handles = Vec::with_capacity(targets.len());
        for d in &targets {
            let tun = tun_cfg.tunnels.get(&d.alias.to_ascii_lowercase()).cloned();
            handles.push(s.spawn(move || probe_single_device(pool, d, tun, timeout)));
        }
        handles
            .into_iter()
            .map(|h| h.join().unwrap_or_else(|_| json!({})))
            .collect()
    });

    if as_json {
        let body = serde_json::to_string_pretty(&json!({ "devices": results })).unwrap_or_default();
        return ExecOutput::ok_out(format!("{}\n", body));
    }
    if results.is_empty() {
        return ExecOutput::ok_out("No devices configured.\n");
    }
    let mut lines = String::new();
    for (idx, item) in results.iter().enumerate() {
        let alias = item.get("alias").and_then(|v| v.as_str()).unwrap_or("");
        let name = item.get("name").and_then(|v| v.as_str()).unwrap_or("");
        let st = item
            .get("devtunnel_status")
            .and_then(|v| v.as_str())
            .unwrap_or("Offline");
        let pref = item
            .get("preferred_transport")
            .and_then(|v| v.as_str())
            .unwrap_or("desktop-commander-mcp");
        lines.push_str(&format!(
            "{}. {} ({})\n   DevTunnel: {}\n   Preferred transport: {}\n",
            idx + 1,
            alias,
            name,
            st,
            pref
        ));
    }
    ExecOutput::ok_out(lines)
}

fn emit_fallback_signal(
    tool_name: &str,
    device: &Device,
    clean_args: &serde_json::Map<String, Value>,
    reason: &str,
    emit_mcp_fallback: bool,
    secrets: &[String],
) -> ExecOutput {
    let mut out_args = clean_args.clone();
    out_args.remove("_expectedComputer");
    if emit_mcp_fallback && !device.device_id.is_empty() {
        out_args.insert("deviceId".to_string(), Value::String(device.device_id.clone()));
    } else {
        out_args.remove("deviceId");
    }
    let payload = json!({
        "fallback_required": true,
        "transport": "desktop-commander-mcp",
        "tool": tool_name,
        "alias": device.alias,
        "computer": device.name,
        "reason": sanitize_text(reason, secrets),
        "clean_arguments": out_args,
    });
    ExecOutput {
        exit_code: EXIT_FALLBACK_REQUIRED,
        stdout: format!("{}\n", serde_json::to_string_pretty(&payload).unwrap_or_default()),
        stderr: String::new(),
    }
}

fn emit_outcome_unknown(
    tool_name: &str,
    device: &Device,
    reason: &str,
    as_json: bool,
    secrets: &[String],
) -> ExecOutput {
    let safe_reason = sanitize_text(reason, secrets);
    let msg = format!(
        "OUTCOME_UNKNOWN: request was sent to {} ({}) for tool '{}' but outcome is unknown ({}); check state before retrying to avoid duplicate execution",
        device.alias, device.name, tool_name, safe_reason
    );
    if as_json {
        let payload = json!({
            "ok": false,
            "outcome_unknown": true,
            "fallback_required": false,
            "transport": "devtunnel",
            "tool": tool_name,
            "alias": device.alias,
            "pc": device.name,
            "reason": safe_reason,
            "error": msg,
        });
        ExecOutput {
            exit_code: EXIT_OUTCOME_UNKNOWN,
            stdout: format!("{}\n", serde_json::to_string_pretty(&payload).unwrap_or_default()),
            stderr: String::new(),
        }
    } else {
        ExecOutput::err_out(EXIT_OUTCOME_UNKNOWN, format!("{}\n", msg))
    }
}

#[allow(clippy::too_many_arguments)]
pub fn execute_call(
    pool: &HttpPool,
    tool_name: &str,
    raw_args: &Value,
    target_opt: Option<&str>,
    force_transport: &str,
    timeout_sec: f64,
    connect_timeout_sec: f64,
    as_json: bool,
    emit_mcp_fallback: bool,
    devices_file: Option<&str>,
    tunnels_file: Option<&str>,
) -> ExecOutput {
    if tool_name == "list_devices" {
        return execute_list_devices(pool, devices_file, tunnels_file, connect_timeout_sec, as_json);
    }

    let (devices, has_devices_source) = match load_devices(devices_file) {
        Ok(r) => r,
        Err(e) => return ExecOutput::err_out(EXIT_IDENTITY_ERROR, format!("Configuration error: {}\n", e.0)),
    };
    let mut tun_cfg = match load_tunnels(tunnels_file, &devices) {
        Ok(t) => t,
        Err(e) => {
            let secs = collect_secrets(&devices, &Default::default());
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                format!("Configuration error: {}\n", sanitize_text(&e.0, &secs)),
            );
        }
    };
    let mut secrets = collect_secrets(&devices, &tun_cfg);

    let Some(args_obj) = raw_args.as_object() else {
        return ExecOutput::err_out(
            EXIT_IDENTITY_ERROR,
            "Configuration error: Tool arguments must be a JSON object\n",
        );
    };

    let arg_device = args_obj
        .get("deviceId")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim();
    let device = match (target_opt.map(|s| s.trim()).filter(|s| !s.is_empty()), !arg_device.is_empty()) {
        (Some(t_opt), true) => {
            let d1 = match resolve_device(t_opt, &devices, &tun_cfg.tunnels, has_devices_source) {
                Ok(d) => d,
                Err(e) => {
                    return ExecOutput::err_out(
                        EXIT_IDENTITY_ERROR,
                        format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
                    )
                }
            };
            let d2 = match resolve_device(arg_device, &devices, &tun_cfg.tunnels, has_devices_source) {
                Ok(d) => d,
                Err(e) => {
                    return ExecOutput::err_out(
                        EXIT_IDENTITY_ERROR,
                        format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
                    )
                }
            };
            if !d1.name.eq_ignore_ascii_case(&d2.name) {
                return ExecOutput::err_out(
                    EXIT_IDENTITY_ERROR,
                    "Configuration error: Conflicting --device and arguments.deviceId\n",
                );
            }
            d1
        }
        (Some(t_opt), false) => match resolve_device(t_opt, &devices, &tun_cfg.tunnels, has_devices_source) {
            Ok(d) => d,
            Err(e) => {
                return ExecOutput::err_out(
                    EXIT_IDENTITY_ERROR,
                    format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
                )
            }
        },
        (None, true) => match resolve_device(arg_device, &devices, &tun_cfg.tunnels, has_devices_source) {
            Ok(d) => d,
            Err(e) => {
                return ExecOutput::err_out(
                    EXIT_IDENTITY_ERROR,
                    format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
                )
            }
        },
        (None, false) => {
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                "Configuration error: Target device required via --device or arguments.deviceId\n",
            )
        }
    };

    if let Some(caller_exp) = args_obj.get("_expectedComputer").and_then(|v| v.as_str()) {
        let ce = caller_exp.trim();
        if !ce.is_empty() && !ce.eq_ignore_ascii_case(&device.name) {
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                "Configuration error: Conflicting _expectedComputer and resolved target device\n",
            );
        }
    }

    let mut clean_args = args_obj.clone();
    clean_args.remove("deviceId");
    clean_args.remove("_expectedComputer");

    let mut effective_timeout = timeout_sec.max(0.1);
    if let Some(tm_ms) = clean_args.get("timeout_ms").and_then(|v| v.as_f64()) {
        if tm_ms > 0.0 {
            effective_timeout = effective_timeout.max(tm_ms / 1000.0 + 15.0);
        }
    }
    let connect_dur = Duration::from_secs_f64(connect_timeout_sec.max(0.1));
    let read_dur = Duration::from_secs_f64(effective_timeout);

    let mut fallback_reason = "devtunnel_unconfigured".to_string();
    let alias_l = device.alias.to_ascii_lowercase();

    // Priority 1: Microsoft devtunnel
    if force_transport != "fallback" {
        if let Some(tunnel) = tun_cfg.tunnels.get_mut(&alias_l) {
            if !tunnel.url.is_empty() && !tunnel.token.is_empty() {
                if jwt_is_expiring(&tunnel.token, 120) {
                    let _ = try_auto_refresh_tunnel_token(tunnel, &mut secrets);
                }
                let mcp_url = format!("{}/mcp", tunnel.url);
                if let Err(e) = validate_proxy_for_url(&mcp_url) {
                    return ExecOutput::err_out(
                        EXIT_IDENTITY_ERROR,
                        format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
                    );
                }

                let mut call_args = clean_args.clone();
                call_args.insert(
                    "_expectedComputer".to_string(),
                    Value::String(device.name.clone()),
                );
                let call_args_val = Value::Object(call_args);
                let mut headers = build_tunnel_headers(tunnel, Some(&device.name));

                let mut res = call_mcp_http(
                    pool,
                    &mcp_url,
                    &headers,
                    tool_name,
                    &call_args_val,
                    connect_dur,
                    read_dur,
                );
                if res.is_identity_err {
                    return ExecOutput::err_out(
                        EXIT_IDENTITY_ERROR,
                        format!("Configuration error: {}\n", sanitize_text(&res.err_reason, &secrets)),
                    );
                }
                if !res.ok
                    && res.http_status == 401
                    && !res.resp_headers.contains_key("x-dkmt-actual-computer")
                    && try_auto_refresh_tunnel_token(tunnel, &mut secrets)
                {
                    headers = build_tunnel_headers(tunnel, Some(&device.name));
                    res = call_mcp_http(
                        pool,
                        &mcp_url,
                        &headers,
                        tool_name,
                        &call_args_val,
                        connect_dur,
                        read_dur,
                    );
                }

                if res.ok {
                    if let Some(ref rpc_obj) = res.rpc_obj {
                        if let Some(wrong_msg) =
                            is_wrong_pc_response(&device.name, &res.resp_headers, Some(rpc_obj))
                        {
                            let safe_wrong = sanitize_text(&wrong_msg, &secrets);
                            let actual_pc = detect_actual_pc(&res.resp_headers, Some(rpc_obj));
                            if as_json {
                                let out = json!({
                                    "ok": false,
                                    "transport": "devtunnel",
                                    "pc": if actual_pc.is_empty() { device.name.clone() } else { actual_pc },
                                    "elapsed_ms": res.elapsed_ms,
                                    "error": safe_wrong,
                                    "code": "WRONG_PC",
                                });
                                return ExecOutput {
                                    exit_code: EXIT_WRONG_PC,
                                    stdout: format!("{}\n", serde_json::to_string(&out).unwrap_or_default()),
                                    stderr: String::new(),
                                };
                            }
                            return ExecOutput::err_out(EXIT_WRONG_PC, format!("{}\n", safe_wrong));
                        }

                        if let Some(result_val) = rpc_obj.get("result") {
                            let detected = detect_actual_pc(&res.resp_headers, Some(rpc_obj));
                            let pc_verified = !detected.is_empty() && detected.eq_ignore_ascii_case(&device.name);
                            let actual_pc = if detected.is_empty() {
                                device.name.clone()
                            } else {
                                detected
                            };
                            let is_err = result_val
                                .get("isError")
                                .and_then(|v| v.as_bool())
                                .unwrap_or(false);
                            if as_json {
                                let out = json!({
                                    "ok": !is_err,
                                    "transport": "devtunnel",
                                    "pc": actual_pc,
                                    "pc_verified": pc_verified,
                                    "alias": device.alias,
                                    "tool": tool_name,
                                    "elapsed_ms": res.elapsed_ms,
                                    "result": result_val,
                                });
                                return ExecOutput::ok_out(format!(
                                    "{}\n",
                                    serde_json::to_string_pretty(&out).unwrap_or_default()
                                ));
                            }
                            let txt = extract_content_text(result_val);
                            if is_err {
                                return ExecOutput {
                                    exit_code: EXIT_TOOL_ERROR,
                                    stdout: format!("{}\n", txt),
                                    stderr: "[MCP isError]\n".to_string(),
                                };
                            }
                            return ExecOutput::ok_out(format!("{}\n", txt));
                        }

                        if let Some(err_val) = rpc_obj.get("error") {
                            let exec_flag = err_val.get("data").and_then(|d| d.get("executed"));
                            if exec_flag == Some(&Value::Bool(false)) {
                                let st = err_val
                                    .get("data")
                                    .and_then(|d| d.get("stage"))
                                    .and_then(|s| s.as_str())
                                    .unwrap_or("bridge_init");
                                let msg = err_val.get("message").and_then(|m| m.as_str()).unwrap_or("");
                                fallback_reason = sanitize_text(
                                    &format!("bridge_not_executed ({}): {}", st, msg),
                                    &secrets,
                                );
                            } else if exec_flag.and_then(|v| v.as_str()) == Some("unknown") {
                                let msg = err_val
                                    .get("message")
                                    .and_then(|m| m.as_str())
                                    .unwrap_or("downstream_inflight");
                                if !can_auto_fallback(tool_name, Stage::PostSend) {
                                    return emit_outcome_unknown(
                                        tool_name,
                                        &device,
                                        msg,
                                        as_json,
                                        &secrets,
                                    );
                                }
                                fallback_reason = format!(
                                    "downstream_unknown: {}",
                                    sanitize_text(msg, &secrets)
                                );
                            } else {
                                let safe_err = sanitize_value(err_val, &secrets);
                                if as_json {
                                    let out = json!({
                                        "ok": false,
                                        "transport": "devtunnel",
                                        "pc": detect_actual_pc(&res.resp_headers, Some(rpc_obj)),
                                        "elapsed_ms": res.elapsed_ms,
                                        "error": safe_err,
                                    });
                                    return ExecOutput {
                                        exit_code: EXIT_TRANSPORT_ERROR,
                                        stdout: format!(
                                            "{}\n",
                                            serde_json::to_string_pretty(&out).unwrap_or_default()
                                        ),
                                        stderr: String::new(),
                                    };
                                }
                                return ExecOutput::err_out(
                                    EXIT_TRANSPORT_ERROR,
                                    format!("{}\n", serde_json::to_string(&safe_err).unwrap_or_default()),
                                );
                            }
                        } else {
                            if !can_auto_fallback(tool_name, Stage::PostSend) {
                                return emit_outcome_unknown(
                                    tool_name,
                                    &device,
                                    "invalid_rpc_payload",
                                    as_json,
                                    &secrets,
                                );
                            }
                            fallback_reason = "invalid_rpc_payload".to_string();
                        }
                    }
                } else {
                    let safe_reason = sanitize_text(&res.err_reason, &secrets);
                    if res.stage == Stage::ClientNotExecuted {
                        if as_json {
                            let out = json!({
                                "ok": false,
                                "transport": "devtunnel",
                                "pc": device.name,
                                "executed": false,
                                "outcome_unknown": false,
                                "fallback_required": false,
                                "http_status": res.http_status,
                                "error": safe_reason,
                            });
                            return ExecOutput {
                                exit_code: EXIT_TRANSPORT_ERROR,
                                stdout: format!("{}\n", serde_json::to_string(&out).unwrap_or_default()),
                                stderr: String::new(),
                            };
                        }
                        return ExecOutput::err_out(
                            EXIT_TRANSPORT_ERROR,
                            format!("Request not executed (HTTP {}): {}\n", res.http_status, safe_reason),
                        );
                    }
                    if !can_auto_fallback(tool_name, res.stage) {
                        return emit_outcome_unknown(
                            tool_name,
                            &device,
                            &safe_reason,
                            as_json,
                            &secrets,
                        );
                    }
                    fallback_reason = safe_reason;
                }
            }
        }

        if force_transport == "devtunnel" {
            let safe_fb = sanitize_text(&fallback_reason, &secrets);
            if as_json {
                let out = json!({
                    "ok": false,
                    "transport": "devtunnel",
                    "pc": device.name,
                    "error": safe_fb,
                });
                return ExecOutput {
                    exit_code: EXIT_TRANSPORT_ERROR,
                    stdout: format!("{}\n", serde_json::to_string(&out).unwrap_or_default()),
                    stderr: String::new(),
                };
            }
            return ExecOutput::err_out(
                EXIT_TRANSPORT_ERROR,
                format!("devtunnel unavailable: {}\n", safe_fb),
            );
        }
    } else {
        fallback_reason = "forced_fallback".to_string();
    }

    // Priority 2: Fallback to Desktop Commander HTTP endpoint (if configured) or exit 20
    let fb_url = tun_cfg
        .tunnels
        .get(&alias_l)
        .map(|t| t.fallback_mcp_url.as_str())
        .filter(|s| !s.is_empty())
        .unwrap_or(tun_cfg.global_fallback_url.as_str())
        .to_string();
    let fb_tok = tun_cfg
        .tunnels
        .get(&alias_l)
        .map(|t| t.fallback_mcp_token.as_str())
        .filter(|s| !s.is_empty())
        .unwrap_or(tun_cfg.global_fallback_token.as_str())
        .to_string();

    if !fb_url.is_empty() {
        if device.device_id.is_empty() {
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                format!(
                    "Configuration error: Cannot route {} to fallbackMcpUrl without verified deviceId in devices.json\n",
                    device.alias
                ),
            );
        }
        if let Err(e) = validate_proxy_for_url(&fb_url) {
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
            );
        }
        let mut fb_headers = vec![(
            "Accept".to_string(),
            "application/json, text/event-stream".to_string(),
        )];
        if !fb_tok.is_empty() {
            fb_headers.push(("Authorization".to_string(), format!("Bearer {}", fb_tok)));
        }
        let mut fb_args = clean_args.clone();
        fb_args.insert("deviceId".to_string(), Value::String(device.device_id.clone()));
        let fb_res = call_mcp_http(
            pool,
            &fb_url,
            &fb_headers,
            tool_name,
            &Value::Object(fb_args),
            connect_dur,
            read_dur,
        );
        if fb_res.ok {
            if let Some(ref rpc_obj) = fb_res.rpc_obj {
                if let Some(wrong_msg) =
                    is_wrong_pc_response(&device.name, &fb_res.resp_headers, Some(rpc_obj))
                {
                    let safe_wrong = sanitize_text(&wrong_msg, &secrets);
                    return ExecOutput::err_out(EXIT_WRONG_PC, format!("{}\n", safe_wrong));
                }
                if let Some(result_val) = rpc_obj.get("result") {
                    let is_err = result_val
                        .get("isError")
                        .and_then(|v| v.as_bool())
                        .unwrap_or(false);
                    if as_json {
                        let out = json!({
                            "ok": !is_err,
                            "transport": "desktop-commander-http",
                            "pc": device.name,
                            "pc_verified": false,
                            "alias": device.alias,
                            "tool": tool_name,
                            "fallback_reason": sanitize_text(&fallback_reason, &secrets),
                            "elapsed_ms": fb_res.elapsed_ms,
                            "result": result_val,
                        });
                        return ExecOutput::ok_out(format!(
                            "{}\n",
                            serde_json::to_string_pretty(&out).unwrap_or_default()
                        ));
                    }
                    let txt = extract_content_text(result_val);
                    if is_err {
                        return ExecOutput {
                            exit_code: EXIT_TOOL_ERROR,
                            stdout: format!("{}\n", txt),
                            stderr: "[MCP isError]\n".to_string(),
                        };
                    }
                    return ExecOutput::ok_out(format!("{}\n", txt));
                }
            }
        } else if !can_auto_fallback(tool_name, fb_res.stage) {
            return emit_outcome_unknown(
                tool_name,
                &device,
                &format!("fallback_http: {}", fb_res.err_reason),
                as_json,
                &secrets,
            );
        }
        fallback_reason = format!("{}; fallback_http_failed: {}", fallback_reason, fb_res.err_reason);
    }

    if emit_mcp_fallback && device.device_id.is_empty() {
        return ExecOutput::err_out(
            EXIT_IDENTITY_ERROR,
            format!(
                "Configuration error: Cannot emit MCP fallback for {} without verified deviceId in devices.json\n",
                device.alias
            ),
        );
    }

    emit_fallback_signal(
        tool_name,
        &device,
        &clean_args,
        &fallback_reason,
        emit_mcp_fallback,
        &secrets,
    )
}

fn extract_allowed_dir_from_config(result: &Value) -> String {
    let text = extract_content_text(result);
    let mut candidates = vec![text.as_str()];
    if let Some(idx) = text.find('{') {
        if idx > 0 {
            candidates.push(&text[idx..]);
        }
    }
    for cand in candidates {
        let s = cand.trim();
        if !s.starts_with('{') {
            continue;
        }
        let mut iter = serde_json::Deserializer::from_str(s).into_iter::<Value>();
        if let Some(Ok(parsed)) = iter.next() {
            if let Some(dirs) = parsed.get("allowedDirectories").and_then(|v| v.as_array()) {
                for item in dirs {
                    let v = item.as_str().unwrap_or("").trim();
                    if !v.is_empty() {
                        return v.to_string();
                    }
                }
            }
        }
    }
    String::new()
}

fn extract_first_file_from_listing(dir_path: &str, listing: &str) -> String {
    for line in listing.lines() {
        let s = line.trim();
        if let Some(rel_raw) = s.strip_prefix("[FILE]") {
            let rel = rel_raw.trim();
            if !rel.is_empty() {
                if dir_path.contains('\\') || dir_path.as_bytes().get(1) == Some(&b':') {
                    return format!(
                        "{}\\{}",
                        dir_path.trim_end_matches(&['\\', '/'][..]),
                        rel.trim_start_matches(&['\\', '/'][..]).replace('/', "\\")
                    );
                }
                return format!(
                    "{}/{}",
                    dir_path.trim_end_matches('/'),
                    rel.trim_start_matches('/')
                );
            }
        }
    }
    String::new()
}

fn summarize_samples(samples: &[f64]) -> Value {
    if samples.is_empty() {
        return json!({});
    }
    let mut sorted = samples.to_vec();
    sorted.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
    let min_v = sorted[0];
    let max_v = *sorted.last().unwrap();
    let mean_v = sorted.iter().sum::<f64>() / (sorted.len() as f64);
    let mid = sorted.len() / 2;
    let median_v = if sorted.len() % 2 == 1 {
        sorted[mid]
    } else {
        (sorted[mid - 1] + sorted[mid]) / 2.0
    };
    json!({
        "min_ms": round2(min_v),
        "median_ms": round2(median_v),
        "mean_ms": round2(mean_v),
        "max_ms": round2(max_v),
    })
}

#[allow(clippy::too_many_arguments)]
pub fn execute_benchmark(
    pool: &HttpPool,
    target: &str,
    iterations: usize,
    sample_path: Option<&str>,
    timeout_sec: f64,
    connect_timeout_sec: f64,
    as_json: bool,
    devices_file: Option<&str>,
    tunnels_file: Option<&str>,
) -> ExecOutput {
    let (devices, has_devices_source) = match load_devices(devices_file) {
        Ok(r) => r,
        Err(e) => return ExecOutput::err_out(EXIT_IDENTITY_ERROR, format!("Configuration error: {}\n", e.0)),
    };
    let mut tun_cfg = match load_tunnels(tunnels_file, &devices) {
        Ok(t) => t,
        Err(e) => {
            let secs = collect_secrets(&devices, &Default::default());
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                format!("Configuration error: {}\n", sanitize_text(&e.0, &secs)),
            );
        }
    };
    let mut secrets = collect_secrets(&devices, &tun_cfg);
    let device = match resolve_device(target, &devices, &tun_cfg.tunnels, has_devices_source) {
        Ok(d) => d,
        Err(e) => {
            return ExecOutput::err_out(
                EXIT_IDENTITY_ERROR,
                format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
            )
        }
    };
    let alias_l = device.alias.to_ascii_lowercase();
    let Some(tunnel) = tun_cfg.tunnels.get_mut(&alias_l) else {
        return ExecOutput::err_out(
            EXIT_TRANSPORT_ERROR,
            "devtunnel is not configured for target device\n",
        );
    };
    if tunnel.url.is_empty() || tunnel.token.is_empty() {
        return ExecOutput::err_out(
            EXIT_TRANSPORT_ERROR,
            "devtunnel is not configured for target device\n",
        );
    }
    if jwt_is_expiring(&tunnel.token, 120) {
        let _ = try_auto_refresh_tunnel_token(tunnel, &mut secrets);
    }

    let health_url = format!("{}/health", tunnel.url);
    let mcp_url = format!("{}/mcp", tunnel.url);
    if let Err(e) = validate_proxy_for_url(&mcp_url) {
        return ExecOutput::err_out(
            EXIT_IDENTITY_ERROR,
            format!("Configuration error: {}\n", sanitize_text(&e.0, &secrets)),
        );
    }
    let headers = build_tunnel_headers(tunnel, Some(&device.name));
    let connect_dur = Duration::from_secs_f64(connect_timeout_sec.max(0.1));
    let read_dur = Duration::from_secs_f64(timeout_sec.max(0.1));

    let mut dir_path = sample_path.unwrap_or("").to_string();
    let mut file_path = String::new();
    let mut m_health = Vec::new();
    let mut m_cfg = Vec::new();
    let mut m_ls = Vec::new();
    let mut m_read = Vec::new();
    let mut m_proc = Vec::new();

    for _ in 0..iterations.max(1) {
        let t0 = Instant::now();
        if let Ok(resp) = pool.request("GET", &health_url, &headers, None, connect_dur, read_dur, None, true) {
            let ms = t0.elapsed().as_secs_f64() * 1000.0;
            if resp.status == 200 {
                if let Ok(pay) = serde_json::from_slice::<Value>(&resp.body) {
                    let actual_pc = pay
                        .get("pc")
                        .and_then(|v| v.as_str())
                        .or_else(|| resp.headers.get("x-dkmt-actual-computer").map(|s| s.as_str()))
                        .unwrap_or("")
                        .trim();
                    if !actual_pc.is_empty() && !actual_pc.eq_ignore_ascii_case(&device.name) {
                        return ExecOutput::err_out(
                            EXIT_WRONG_PC,
                            format!(
                                "{}\n",
                                sanitize_text(
                                    &format!("Wrong PC: expected {}, actual {}", device.name, actual_pc),
                                    &secrets
                                )
                            ),
                        );
                    }
                    if pay.get("ok").and_then(|v| v.as_bool()) == Some(true)
                        && pay.get("mcpReady").and_then(|v| v.as_bool()) == Some(true)
                    {
                        m_health.push(ms);
                    }
                }
            }
        }

        let r_cfg = call_mcp_http(
            pool,
            &mcp_url,
            &headers,
            "get_config",
            &json!({ "_expectedComputer": device.name }),
            connect_dur,
            read_dur,
        );
        if r_cfg.ok {
            if let Some(ref rpc) = r_cfg.rpc_obj {
                if let Some(w) = is_wrong_pc_response(&device.name, &r_cfg.resp_headers, Some(rpc)) {
                    return ExecOutput::err_out(EXIT_WRONG_PC, format!("{}\n", sanitize_text(&w, &secrets)));
                }
                if let Some(res_val) = rpc.get("result") {
                    if res_val.get("isError").and_then(|v| v.as_bool()) != Some(true) {
                        m_cfg.push(r_cfg.elapsed_ms);
                        if dir_path.is_empty() {
                            dir_path = extract_allowed_dir_from_config(res_val);
                        }
                    }
                }
            }
        }

        let effective_dir = if dir_path.is_empty() { "." } else { dir_path.as_str() };
        let r_ls = call_mcp_http(
            pool,
            &mcp_url,
            &headers,
            "list_directory",
            &json!({ "path": effective_dir, "_expectedComputer": device.name }),
            connect_dur,
            read_dur,
        );
        if r_ls.ok {
            if let Some(ref rpc) = r_ls.rpc_obj {
                if let Some(res_val) = rpc.get("result") {
                    if res_val.get("isError").and_then(|v| v.as_bool()) != Some(true) {
                        m_ls.push(r_ls.elapsed_ms);
                        if file_path.is_empty() {
                            file_path = extract_first_file_from_listing(
                                effective_dir,
                                &extract_content_text(res_val),
                            );
                        }
                    }
                }
            }
        }

        let r_pr = call_mcp_http(
            pool,
            &mcp_url,
            &headers,
            "start_process",
            &json!({ "command": "python --version", "timeout_ms": 10000, "_expectedComputer": device.name }),
            connect_dur,
            read_dur,
        );
        if r_pr.ok {
            if let Some(ref rpc) = r_pr.rpc_obj {
                if let Some(res_val) = rpc.get("result") {
                    if res_val.get("isError").and_then(|v| v.as_bool()) != Some(true) {
                        m_proc.push(r_pr.elapsed_ms);
                    }
                }
            }
        }

        if !file_path.is_empty() {
            let r_rd = call_mcp_http(
                pool,
                &mcp_url,
                &headers,
                "read_file",
                &json!({ "path": file_path, "length": 10, "_expectedComputer": device.name }),
                connect_dur,
                read_dur,
            );
            if r_rd.ok {
                if let Some(ref rpc) = r_rd.rpc_obj {
                    if let Some(res_val) = rpc.get("result") {
                        if res_val.get("isError").and_then(|v| v.as_bool()) != Some(true) {
                            m_read.push(r_rd.elapsed_ms);
                        }
                    }
                }
            }
        }
    }

    if m_health.is_empty() && m_cfg.is_empty() && m_ls.is_empty() && m_read.is_empty() && m_proc.is_empty() {
        return ExecOutput::err_out(
            EXIT_TRANSPORT_ERROR,
            "Benchmark failed: no successful samples collected\n",
        );
    }

    let ordered = [
        ("health", &m_health),
        ("get_config", &m_cfg),
        ("list_directory", &m_ls),
        ("read_file", &m_read),
        ("start_process", &m_proc),
    ];
    let mut metrics_map = serde_json::Map::new();
    let mut skipped = Vec::new();
    for (k, v) in ordered {
        if v.is_empty() {
            skipped.push(Value::String(k.to_string()));
        } else {
            metrics_map.insert(k.to_string(), summarize_samples(v));
        }
    }

    let effective_dir = if dir_path.is_empty() { "." } else { dir_path.as_str() };
    let report = json!({
        "alias": device.alias,
        "computer": device.name,
        "transport": "devtunnel",
        "engine": "rust-dkmt-router",
        "iterations": iterations.max(1),
        "sample_dir": effective_dir,
        "metrics": metrics_map,
        "skipped_metrics": skipped,
    });

    if as_json {
        return ExecOutput::ok_out(format!(
            "{}\n",
            serde_json::to_string_pretty(&report).unwrap_or_default()
        ));
    }

    let mut out = format!(
        "DevTunnel Benchmark (Rust) — {} ({}) [{} iterations]\n",
        device.alias,
        device.name,
        iterations.max(1)
    );
    for (k, v) in ordered {
        if v.is_empty() {
            continue;
        }
        let s = summarize_samples(v);
        out.push_str(&format!(
            "  {:<16} median={:>7.2} ms | min={:>7.2} ms | max={:>7.2} ms\n",
            k,
            s["median_ms"].as_f64().unwrap_or(0.0),
            s["min_ms"].as_f64().unwrap_or(0.0),
            s["max_ms"].as_f64().unwrap_or(0.0),
        ));
    }
    ExecOutput::ok_out(out)
}
