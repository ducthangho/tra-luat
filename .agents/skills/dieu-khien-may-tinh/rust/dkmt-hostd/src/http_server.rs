use crate::bridge::{DesktopCommanderBridge, HEALTH_RECOVERY_WAIT_MS};
use crate::sha256::timing_safe_equal_secret;
use serde_json::{json, Value};
use std::collections::HashMap;
use std::io::{self, BufRead, BufReader, Read, Write};
use std::net::{Ipv4Addr, TcpListener, TcpStream};
use std::sync::Arc;
use std::thread;
use std::time::{Duration, Instant};

const MAX_HEADER_BYTES: usize = 64 * 1024;

#[derive(Debug, Clone)]
pub struct BridgeServerConfig {
    pub port: u16,
    pub secret: String,
    pub allow_no_secret: bool,
    pub max_body_bytes: usize,
}

fn is_allowed_host_header(host_hdr: Option<&String>) -> bool {
    let Some(raw) = host_hdr else {
        return true;
    };
    let trimmed = raw.trim().to_ascii_lowercase();
    if trimmed.is_empty() {
        return false;
    }
    // Check *.devtunnels.ms[:port]
    let host_part = if let Some( rest) = trimmed.strip_prefix('[') {
        let Some(end) = rest.find(']') else {
            return false;
        };
        let h = &rest[..end];
        let after = &rest[end + 1..];
        if !after.is_empty() {
            let Some(ps) = after.strip_prefix(':') else {
                return false;
            };
            if ps.is_empty() || !ps.chars().all(|c| c.is_ascii_digit()) {
                return false;
            }
        }
        h
    } else if let Some((h, ps)) = trimmed.rsplit_once(':') {
        if h.contains(':') || ps.is_empty() || !ps.chars().all(|c| c.is_ascii_digit()) {
            return false;
        }
        h
    } else {
        trimmed.as_str()
    };

    if matches!(host_part, "127.0.0.1" | "localhost" | "::1") {
        return true;
    }
    if let Ok(ip) = host_part.parse::<Ipv4Addr>() {
        if ip.octets()[0] == 127 {
            return true;
        }
    }
    if let Some(prefix) = host_part.strip_suffix(".devtunnels.ms") {
        if !prefix.is_empty()
            && prefix
                .split('.')
                .all(|seg| !seg.is_empty() && seg.chars().all(|c| c.is_ascii_alphanumeric() || c == '-'))
        {
            return true;
        }
    }
    false
}

fn is_json_content_type(ct_opt: Option<&String>) -> bool {
    let Some(ct) = ct_opt else {
        return false;
    };
    let media = ct.split(';').next().unwrap_or("").trim();
    media.eq_ignore_ascii_case("application/json")
}

fn write_json_response(
    stream: &mut TcpStream,
    status: u16,
    reason: &str,
    hostname: &str,
    body_val: &Value,
    close_conn: bool,
) -> io::Result<()> {
    let payload = serde_json::to_vec(body_val).unwrap_or_else(|_| b"{}".to_vec());
    let conn_hdr = if close_conn { "close" } else { "keep-alive" };
    let hdr = format!(
        "HTTP/1.1 {} {}\r\nContent-Type: application/json; charset=utf-8\r\nContent-Length: {}\r\nCache-Control: no-store\r\nX-DKMT-Actual-Computer: {}\r\nConnection: {}\r\n\r\n",
        status,
        reason,
        payload.len(),
        hostname,
        conn_hdr
    );
    stream.write_all(hdr.as_bytes())?;
    stream.write_all(&payload)?;
    stream.flush()
}

fn write_empty_202(stream: &mut TcpStream, hostname: &str, close_conn: bool) -> io::Result<()> {
    let conn_hdr = if close_conn { "close" } else { "keep-alive" };
    let hdr = format!(
        "HTTP/1.1 202 Accepted\r\nContent-Length: 0\r\nX-DKMT-Actual-Computer: {}\r\nConnection: {}\r\n\r\n",
        hostname, conn_hdr
    );
    stream.write_all(hdr.as_bytes())?;
    stream.flush()
}

enum BodyReadError {
    TooLarge,
    Io,
}

fn read_request_body(
    reader: &mut BufReader<TcpStream>,
    headers: &HashMap<String, String>,
    max_bytes: usize,
) -> Result<Vec<u8>, BodyReadError> {
    let is_chunked = headers
        .get("transfer-encoding")
        .is_some_and(|v| v.to_ascii_lowercase().contains("chunked"));

    if is_chunked {
        let mut out = Vec::new();
        let mut line = String::new();
        loop {
            line.clear();
            let n = reader.read_line(&mut line).map_err(|_| BodyReadError::Io)?;
            if n == 0 {
                return Err(BodyReadError::Io);
            }
            let hex = line.trim().split(';').next().unwrap_or("").trim();
            let sz = usize::from_str_radix(hex, 16).map_err(|_| BodyReadError::Io)?;
            if sz == 0 {
                loop {
                    line.clear();
                    let tn = reader.read_line(&mut line).map_err(|_| BodyReadError::Io)?;
                    if tn == 0 || line.trim_end_matches(&['\r', '\n'][..]).is_empty() {
                        break;
                    }
                }
                break;
            }
            if out.len() + sz > max_bytes {
                return Err(BodyReadError::TooLarge);
            }
            let prev = out.len();
            out.resize(prev + sz, 0);
            reader.read_exact(&mut out[prev..]).map_err(|_| BodyReadError::Io)?;
            let mut crlf = [0u8; 2];
            reader.read_exact(&mut crlf).map_err(|_| BodyReadError::Io)?;
        }
        return Ok(out);
    }

    let cl = headers
        .get("content-length")
        .and_then(|v| v.trim().parse::<usize>().ok())
        .unwrap_or(0);
    if cl > max_bytes {
        return Err(BodyReadError::TooLarge);
    }
    let mut buf = vec![0u8; cl];
    if cl > 0 {
        reader.read_exact(&mut buf).map_err(|_| BodyReadError::Io)?;
    }
    Ok(buf)
}

fn drain_briefly(reader: &mut BufReader<TcpStream>) {
    let _ = reader
        .get_ref()
        .set_read_timeout(Some(Duration::from_millis(150)));
    let mut sink = [0u8; 8192];
    let deadline = Instant::now() + Duration::from_millis(180);
    while Instant::now() < deadline {
        match reader.read(&mut sink) {
            Ok(0) | Err(_) => break,
            Ok(_) => continue,
        }
    }
}

fn handle_rpc_message(
    msg: &Value,
    headers: &HashMap<String, String>,
    bridge: &Arc<DesktopCommanderBridge>,
) -> Option<Value> {
    let Some(obj) = msg.as_object() else {
        return Some(json!({
            "jsonrpc": "2.0",
            "id": Value::Null,
            "error": { "code": -32600, "message": "Invalid Request" }
        }));
    };

    let has_id = obj.contains_key("id");
    if !has_id {
        return None;
    }
    let id = obj.get("id").cloned().unwrap_or(Value::Null);

    let jsonrpc_ok = obj.get("jsonrpc").and_then(|v| v.as_str()) == Some("2.0");
    let Some(method) = obj.get("method").and_then(|v| v.as_str()) else {
        return Some(json!({
            "jsonrpc": "2.0",
            "id": id,
            "error": { "code": -32600, "message": "Invalid Request" }
        }));
    };
    if !jsonrpc_ok {
        return Some(json!({
            "jsonrpc": "2.0",
            "id": id,
            "error": { "code": -32600, "message": "Invalid Request" }
        }));
    }

    match method {
        "ping" => Some(json!({ "jsonrpc": "2.0", "id": id, "result": {} })),
        "initialize" => match bridge.ensure_ready() {
            Ok(()) => Some(json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": bridge.build_initialize_result()
            })),
            Err(e) => Some(json!({
                "jsonrpc": "2.0",
                "id": id,
                "error": {
                    "code": -32603,
                    "message": format!("Bridge not ready: {}", bridge.sanitize(&e.message)),
                    "data": { "executed": false, "stage": "bridge_init" }
                }
            })),
        },
        "tools/list" => match bridge.ensure_ready() {
            Ok(()) => Some(json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": { "tools": bridge.get_tools() }
            })),
            Err(e) => Some(json!({
                "jsonrpc": "2.0",
                "id": id,
                "error": {
                    "code": -32603,
                    "message": format!("Bridge not ready: {}", bridge.sanitize(&e.message)),
                    "data": { "executed": false, "stage": "bridge_init" }
                }
            })),
        },
        "tools/call" => {
            let params = obj.get("params").and_then(|v| v.as_object());
            let tool_name = params
                .and_then(|p| p.get("name"))
                .and_then(|v| v.as_str())
                .unwrap_or("");
            if tool_name.is_empty() {
                return Some(json!({
                    "jsonrpc": "2.0",
                    "id": id,
                    "error": { "code": -32602, "message": "Invalid params: missing tool name" }
                }));
            }
            let raw_args = params
                .and_then(|p| p.get("arguments"))
                .filter(|v| v.is_object())
                .cloned()
                .unwrap_or_else(|| json!({}));

            let hdr_expected = headers
                .get("x-dkmt-expected-computer")
                .map(|s| s.trim())
                .unwrap_or("");
            let arg_expected = raw_args
                .get("_expectedComputer")
                .and_then(|v| v.as_str())
                .map(|s| s.trim())
                .unwrap_or("");
            let actual_pc = &bridge.hostname;

            for exp in [hdr_expected, arg_expected] {
                if !exp.is_empty() && !exp.eq_ignore_ascii_case(actual_pc) {
                    return Some(json!({
                        "jsonrpc": "2.0",
                        "id": id,
                        "error": {
                            "code": -32003,
                            "message": format!("Wrong PC: expected {}, actual {}", exp, actual_pc),
                            "data": {
                                "code": "WRONG_PC",
                                "actualPc": actual_pc,
                                "expectedPc": exp,
                                "executed": false
                            }
                        }
                    }));
                }
            }

            if tool_name == "list_devices" {
                let _ = bridge.wait_for_ready_with_timeout(HEALTH_RECOVERY_WAIT_MS);
                return Some(json!({
                    "jsonrpc": "2.0",
                    "id": id,
                    "result": bridge.build_list_devices_result()
                }));
            }

            match bridge.call_tool(tool_name, &raw_args) {
                Ok(downstream) => {
                    if let Some(err_v) = downstream.get("error") {
                        return Some(json!({ "jsonrpc": "2.0", "id": id, "error": err_v }));
                    }
                    let res_val = match downstream.get("result") {
                        Some(Value::Object(map)) => {
                            let mut m = map.clone();
                            m.insert("_dkmt".to_string(), bridge.build_meta());
                            Value::Object(m)
                        }
                        Some(other) => other.clone(),
                        None => json!({ "_dkmt": bridge.build_meta() }),
                    };
                    Some(json!({ "jsonrpc": "2.0", "id": id, "result": res_val }))
                }
                Err(e) => Some(json!({
                    "jsonrpc": "2.0",
                    "id": id,
                    "error": {
                        "code": -32603,
                        "message": format!("Tool bridge error: {}", bridge.sanitize(&e.message)),
                        "data": {
                            "executed": e.executed.to_json(),
                            "stage": e.stage
                        }
                    }
                })),
            }
        }
        _ => Some(json!({
            "jsonrpc": "2.0",
            "id": id,
            "error": { "code": -32601, "message": format!("Method not found: {}", method) }
        })),
    }
}

fn handle_http_connection(
    stream: TcpStream,
    cfg: &BridgeServerConfig,
    bridge: &Arc<DesktopCommanderBridge>,
    started_at: Instant,
) {
    let _ = stream.set_nodelay(true);
    let _ = stream.set_write_timeout(Some(Duration::from_secs(30)));
    let mut reader = BufReader::with_capacity(16 * 1024, stream);

    // HTTP/1.1 Keep-Alive request loop
    loop {
        let _ = reader
            .get_ref()
            .set_read_timeout(Some(Duration::from_secs(65)));
        let mut req_line = String::new();
        match reader.read_line(&mut req_line) {
            Ok(0) | Err(_) => break,
            Ok(_) => {}
        }
        let trimmed_req = req_line.trim_end_matches(&['\r', '\n'][..]);
        if trimmed_req.is_empty() {
            continue;
        }
        let mut parts = trimmed_req.split_whitespace();
        let method = parts.next().unwrap_or("").to_ascii_uppercase();
        let raw_target = parts.next().unwrap_or("/");
        let pathname = raw_target.split('?').next().unwrap_or("/");

        let mut headers: HashMap<String, String> = HashMap::new();
        let mut hdr_bytes = req_line.len();
        let mut header_err = false;
        loop {
            let mut line = String::new();
            match reader.read_line(&mut line) {
                Ok(0) | Err(_) => {
                    header_err = true;
                    break;
                }
                Ok(n) => {
                    hdr_bytes += n;
                    if hdr_bytes > MAX_HEADER_BYTES {
                        header_err = true;
                        break;
                    }
                    let t = line.trim_end_matches(&['\r', '\n'][..]);
                    if t.is_empty() {
                        break;
                    }
                    if let Some((k, v)) = t.split_once(':') {
                        headers.insert(k.trim().to_ascii_lowercase(), v.trim().to_string());
                    }
                }
            }
        }
        if header_err {
            break;
        }

        let client_wants_close = headers
            .get("connection")
            .is_some_and(|v| v.to_ascii_lowercase().contains("close"));

        // 1. Host header & Origin CSRF guards
        if !is_allowed_host_header(headers.get("host")) {
            let _ = write_json_response(
                reader.get_mut(),
                403,
                "Forbidden",
                &bridge.hostname,
                &json!({ "ok": false, "executed": false, "error": "Forbidden host header" }),
                true,
            );
            break;
        }
        if headers.contains_key("origin") {
            let _ = write_json_response(
                reader.get_mut(),
                403,
                "Forbidden",
                &bridge.hostname,
                &json!({ "ok": false, "executed": false, "error": "Cross-origin requests are forbidden" }),
                true,
            );
            break;
        }

        // 2. X-DKMT-Secret constant-time SHA-256 check
        if !cfg.secret.is_empty() {
            let provided = headers
                .get("x-dkmt-secret")
                .map(|s| s.as_str())
                .unwrap_or("");
            if !timing_safe_equal_secret(provided, &cfg.secret) {
                let _ = write_json_response(
                    reader.get_mut(),
                    401,
                    "Unauthorized",
                    &bridge.hostname,
                    &json!({ "ok": false, "executed": false, "error": "Unauthorized" }),
                    true,
                );
                break;
            }
        }

        // 3. GET /health
        if method == "GET" && pathname == "/health" {
            let (mut ready, mut ver, mut tools_cnt, mut last_err) = bridge.status_snapshot();
            if !ready {
                let _ = bridge.wait_for_ready_with_timeout(HEALTH_RECOVERY_WAIT_MS);
                let snap = bridge.status_snapshot();
                ready = snap.0;
                ver = snap.1;
                tools_cnt = snap.2;
                last_err = snap.3;
            }
            let mut payload = json!({
                "ok": true,
                "pc": bridge.hostname,
                "transport": "devtunnel",
                "mcpReady": ready,
                "dcVersion": ver,
                "toolsCount": tools_cnt,
                "uptimeSec": started_at.elapsed().as_secs(),
                "engine": "rust-dkmt-hostd",
            });
            if !ready && !last_err.is_empty() {
                if let Some(m) = payload.as_object_mut() {
                    m.insert("lastError".to_string(), Value::String(last_err));
                }
            }
            if write_json_response(
                reader.get_mut(),
                200,
                "OK",
                &bridge.hostname,
                &payload,
                client_wants_close,
            )
            .is_err()
                || client_wants_close
            {
                break;
            }
            continue;
        }

        // 4. POST /mcp
        if method == "POST" && pathname == "/mcp" {
            if !is_json_content_type(headers.get("content-type")) {
                let _ = write_json_response(
                    reader.get_mut(),
                    415,
                    "Unsupported Media Type",
                    &bridge.hostname,
                    &json!({
                        "jsonrpc": "2.0",
                        "id": Value::Null,
                        "executed": false,
                        "error": {
                            "code": -32600,
                            "message": "Unsupported Media Type: Content-Type must be application/json",
                            "data": { "executed": false }
                        }
                    }),
                    true,
                );
                break;
            }

            let raw_body = match read_request_body(&mut reader, &headers, cfg.max_body_bytes) {
                Ok(b) => b,
                Err(BodyReadError::TooLarge) => {
                    let _ = write_json_response(
                        reader.get_mut(),
                        413,
                        "Payload Too Large",
                        &bridge.hostname,
                        &json!({
                            "jsonrpc": "2.0",
                            "id": Value::Null,
                            "executed": false,
                            "error": {
                                "code": -32600,
                                "message": "Request body too large",
                                "data": { "executed": false }
                            }
                        }),
                        true,
                    );
                    drain_briefly(&mut reader);
                    break;
                }
                Err(BodyReadError::Io) => {
                    let _ = write_json_response(
                        reader.get_mut(),
                        400,
                        "Bad Request",
                        &bridge.hostname,
                        &json!({
                            "jsonrpc": "2.0",
                            "id": Value::Null,
                            "executed": false,
                            "error": {
                                "code": -32600,
                                "message": "Failed to read request body",
                                "data": { "executed": false }
                            }
                        }),
                        true,
                    );
                    break;
                }
            };

            let parsed: Value = match serde_json::from_slice(&raw_body) {
                Ok(v) => v,
                Err(_) => {
                    let _ = write_json_response(
                        reader.get_mut(),
                        400,
                        "Bad Request",
                        &bridge.hostname,
                        &json!({
                            "jsonrpc": "2.0",
                            "id": Value::Null,
                            "executed": false,
                            "error": {
                                "code": -32700,
                                "message": "Parse error",
                                "data": { "executed": false }
                            }
                        }),
                        client_wants_close,
                    );
                    if client_wants_close {
                        break;
                    }
                    continue;
                }
            };

            if let Some(arr) = parsed.as_array() {
                if arr.is_empty() {
                    let _ = write_json_response(
                        reader.get_mut(),
                        400,
                        "Bad Request",
                        &bridge.hostname,
                        &json!({
                            "jsonrpc": "2.0",
                            "id": Value::Null,
                            "executed": false,
                            "error": {
                                "code": -32600,
                                "message": "Invalid Request",
                                "data": { "executed": false }
                            }
                        }),
                        client_wants_close,
                    );
                    if client_wants_close {
                        break;
                    }
                    continue;
                }
                let mut responses = Vec::new();
                for item in arr {
                    if let Some(r) = handle_rpc_message(item, &headers, bridge) {
                        responses.push(r);
                    }
                }
                let io_res = if responses.is_empty() {
                    write_empty_202(reader.get_mut(), &bridge.hostname, client_wants_close)
                } else {
                    write_json_response(
                        reader.get_mut(),
                        200,
                        "OK",
                        &bridge.hostname,
                        &Value::Array(responses),
                        client_wants_close,
                    )
                };
                if io_res.is_err() || client_wants_close {
                    break;
                }
                continue;
            }

            let io_res = match handle_rpc_message(&parsed, &headers, bridge) {
                Some(resp) => write_json_response(
                    reader.get_mut(),
                    200,
                    "OK",
                    &bridge.hostname,
                    &resp,
                    client_wants_close,
                ),
                None => write_empty_202(reader.get_mut(), &bridge.hostname, client_wants_close),
            };
            if io_res.is_err() || client_wants_close {
                break;
            }
            continue;
        }

        let _ = write_json_response(
            reader.get_mut(),
            404,
            "Not Found",
            &bridge.hostname,
            &json!({ "ok": false, "executed": false, "error": "Not found" }),
            true,
        );
        break;
    }
}

pub fn run_bridge_http_server(
    cfg: BridgeServerConfig,
    bridge: Arc<DesktopCommanderBridge>,
) -> Result<(), String> {
    if !cfg.secret.is_empty() && cfg.secret.bytes().any(|b| b < 0x20 || b == 0x7f) {
        return Err("Control character forbidden in secret".to_string());
    }
    if cfg.secret.is_empty() && !cfg.allow_no_secret {
        return Err(
            "Missing local secret: provide --secret / DKMT_LOCAL_SECRET (or pass --allow-no-secret explicitly)"
                .to_string(),
        );
    }

    let listener = TcpListener::bind(("127.0.0.1", cfg.port))
        .map_err(|e| format!("Failed binding 127.0.0.1:{}: {}", cfg.port, e))?;
    let actual_port = listener.local_addr().map(|a| a.port()).unwrap_or(cfg.port);
    let started_at = Instant::now();

    // Kick off initial DC handshake in background immediately
    let bridge_warm = Arc::clone(&bridge);
    thread::spawn(move || {
        if let Err(e) = bridge_warm.ensure_ready() {
            eprintln!(
                "[dkmt-hostd] Initial DC handshake warning: {}",
                bridge_warm.sanitize(&e.message)
            );
        }
    });

    println!(
        "{}",
        serde_json::to_string(&json!({
            "ok": true,
            "event": "listening",
            "host": "127.0.0.1",
            "port": actual_port,
            "pc": bridge.hostname,
            "transport": "devtunnel",
            "engine": "rust-dkmt-hostd"
        }))
        .unwrap_or_default()
    );

    let cfg_arc = Arc::new(cfg);
    for incoming in listener.incoming() {
        let Ok(stream) = incoming else {
            continue;
        };
        let cfg_cl = Arc::clone(&cfg_arc);
        let br_cl = Arc::clone(&bridge);
        thread::spawn(move || {
            handle_http_connection(stream, &cfg_cl, &br_cl, started_at);
        });
    }
    bridge.close();
    Ok(())
}
