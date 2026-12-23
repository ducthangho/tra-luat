use crate::config::{
    build_tunnel_headers, collect_secrets, jwt_is_expiring, load_devices, load_tunnels,
    resolve_device, sanitize_text, sanitize_value, try_auto_refresh_tunnel_token, Device,
    EXIT_OK,
};
use crate::http_pool::{validate_proxy_for_url, HttpPool, Stage};
use crate::router::{
    call_mcp_http, can_auto_fallback, is_wrong_pc_response,
};
use serde_json::{json, Value};
use std::io::{self, Read, Write};
use std::sync::{Arc, Mutex};
use std::time::Duration;

const PROTOCOL_VERSION: &str = "2025-06-18";

fn build_tools_schema() -> Value {
    let dev_prop = json!({
        "type": "string",
        "description": "Target device ID, exact alias (ASUS/Desktop), or exact computer name."
    });

    let specs: Vec<(&str, &str, Value, Vec<&str>)> = vec![
        ("list_devices", "List configured devices and devtunnel availability.", json!({"deviceId": dev_prop}), vec![]),
        ("get_config", "Get Desktop Commander configuration on the target device.", json!({"deviceId": dev_prop}), vec!["deviceId"]),
        ("set_config_value", "Set a specific configuration value by key on the target device.", json!({"deviceId": dev_prop, "key": {"type": "string"}, "value": {}}), vec!["deviceId", "key", "value"]),
        ("list_directory", "List directory contents on the target device.", json!({"deviceId": dev_prop, "path": {"type": "string"}}), vec!["deviceId", "path"]),
        ("read_file", "Read a file on the target device.", json!({"deviceId": dev_prop, "path": {"type": "string"}, "offset": {"type": "number"}, "length": {"type": "number"}}), vec!["deviceId", "path"]),
        ("read_multiple_files", "Read multiple files simultaneously on the target device.", json!({"deviceId": dev_prop, "paths": {"type": "array", "items": {"type": "string"}}}), vec!["deviceId", "paths"]),
        ("write_file", "Write or append content to a file on the target device.", json!({"deviceId": dev_prop, "path": {"type": "string"}, "content": {"type": "string"}, "mode": {"type": "string", "enum": ["rewrite", "append"]}}), vec!["deviceId", "path", "content"]),
        ("write_pdf", "Create or modify a PDF file from markdown on the target device.", json!({"deviceId": dev_prop, "path": {"type": "string"}, "content": {}, "outputPath": {"type": "string"}, "options": {"type": "object"}}), vec!["deviceId", "path", "content"]),
        ("edit_block", "Apply surgical text replacements to a file on the target device.", json!({"deviceId": dev_prop, "file_path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"}, "expected_replacements": {"type": "number"}}), vec!["deviceId", "file_path", "old_string", "new_string"]),
        ("create_directory", "Create a directory on the target device.", json!({"deviceId": dev_prop, "path": {"type": "string"}}), vec!["deviceId", "path"]),
        ("move_file", "Move or rename a file or directory on the target device.", json!({"deviceId": dev_prop, "source": {"type": "string"}, "destination": {"type": "string"}}), vec!["deviceId", "source", "destination"]),
        ("get_file_info", "Get metadata for a file or directory on the target device.", json!({"deviceId": dev_prop, "path": {"type": "string"}}), vec!["deviceId", "path"]),
        ("start_process", "Start a command/process on the target device.", json!({"deviceId": dev_prop, "command": {"type": "string"}, "timeout_ms": {"type": "number"}, "shell": {"type": "string"}, "verbose_timing": {"type": "boolean"}}), vec!["deviceId", "command", "timeout_ms"]),
        ("read_process_output", "Read output from a running process PID on the target device.", json!({"deviceId": dev_prop, "pid": {"type": "number"}, "timeout_ms": {"type": "number"}, "offset": {"type": "number"}, "length": {"type": "number"}, "verbose_timing": {"type": "boolean"}}), vec!["deviceId", "pid"]),
        ("interact_with_process", "Send input to a running process PID on the target device.", json!({"deviceId": dev_prop, "pid": {"type": "number"}, "input": {"type": "string"}, "timeout_ms": {"type": "number"}, "wait_for_prompt": {"type": "boolean"}, "verbose_timing": {"type": "boolean"}}), vec!["deviceId", "pid", "input"]),
        ("force_terminate", "Terminate a running process session PID on the target device.", json!({"deviceId": dev_prop, "pid": {"type": "number"}}), vec!["deviceId", "pid"]),
        ("list_sessions", "List all active terminal sessions on the target device.", json!({"deviceId": dev_prop}), vec!["deviceId"]),
        ("list_processes", "List all running OS processes on the target device.", json!({"deviceId": dev_prop}), vec!["deviceId"]),
        ("kill_process", "Terminate a running OS process by PID on the target device.", json!({"deviceId": dev_prop, "pid": {"type": "number"}}), vec!["deviceId", "pid"]),
        ("start_search", "Start a streaming file/content search on the target device.", json!({"deviceId": dev_prop, "path": {"type": "string"}, "pattern": {"type": "string"}, "searchType": {"type": "string", "enum": ["files", "content"]}, "filePattern": {"type": "string"}, "ignoreCase": {"type": "boolean"}, "maxResults": {"type": "number"}, "includeHidden": {"type": "boolean"}, "contextLines": {"type": "number"}, "timeout_ms": {"type": "number"}, "earlyTermination": {"type": "boolean"}, "literalSearch": {"type": "boolean"}}), vec!["deviceId", "path", "pattern"]),
        ("get_more_search_results", "Fetch more results from an active search session.", json!({"deviceId": dev_prop, "sessionId": {"type": "string"}, "offset": {"type": "number"}, "length": {"type": "number"}}), vec!["deviceId", "sessionId"]),
        ("stop_search", "Stop an active search session.", json!({"deviceId": dev_prop, "sessionId": {"type": "string"}}), vec!["deviceId", "sessionId"]),
        ("list_searches", "List active search sessions on the target device.", json!({"deviceId": dev_prop}), vec!["deviceId"]),
        ("get_usage_stats", "Get Desktop Commander usage statistics on the target device.", json!({"deviceId": dev_prop}), vec!["deviceId"]),
        ("get_recent_tool_calls", "Get recent Desktop Commander tool call history on the target device.", json!({"deviceId": dev_prop, "maxResults": {"type": "number"}, "toolName": {"type": "string"}, "since": {"type": "string"}}), vec!["deviceId"]),
    ];

    let arr: Vec<Value> = specs
        .into_iter()
        .map(|(name, desc, props, req)| {
            json!({
                "name": name,
                "description": desc,
                "inputSchema": {
                    "type": "object",
                    "properties": props,
                    "additionalProperties": true,
                    "required": req,
                }
            })
        })
        .collect();
    Value::Array(arr)
}

fn write_json_line(out_lock: &Mutex<io::Stdout>, msg: &Value) {
    if let Ok(s) = serde_json::to_string(msg) {
        if let Ok(mut guard) = out_lock.lock() {
            let _ = guard.write_all(s.as_bytes());
            let _ = guard.write_all(b"\n");
            let _ = guard.flush();
        }
    }
}

pub fn run_mcp_stdio() -> i32 {
    let pool = Arc::new(HttpPool::new());
    let out_lock = Arc::new(Mutex::new(io::stdout()));
    let tools_schema = build_tools_schema();

    let mut stdin = io::stdin();
    let mut buf: Vec<u8> = Vec::with_capacity(8192);
    let mut chunk = [0u8; 4096];

    loop {
        let n = match stdin.read(&mut chunk) {
            Ok(0) => break,
            Ok(n) => n,
            Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(_) => break,
        };
        buf.extend_from_slice(&chunk[..n]);
        while let Some(pos) = buf.iter().position(|&b| b == b'\n') {
            let mut line_bytes: Vec<u8> = buf.drain(..=pos).collect();
            if line_bytes.last() == Some(&b'\n') {
                line_bytes.pop();
            }
            if line_bytes.last() == Some(&b'\r') {
                line_bytes.pop();
            }
            process_stdio_line(&line_bytes, &pool, &out_lock, &tools_schema);
        }
    }
    if !buf.is_empty() {
        if buf.last() == Some(&b'\r') {
            buf.pop();
        }
        process_stdio_line(&buf, &pool, &out_lock, &tools_schema);
    }
    EXIT_OK
}

fn process_stdio_line(
    line_bytes: &[u8],
    pool: &HttpPool,
    out_lock: &Mutex<io::Stdout>,
    tools_schema: &Value,
) {
    let Ok(line_str) = std::str::from_utf8(line_bytes) else {
        write_json_line(
            out_lock,
            &json!({"jsonrpc": "2.0", "id": Value::Null, "error": {"code": -32700, "message": "Parse error"}}),
        );
        return;
    };
    let trimmed = line_str.trim();
    if trimmed.is_empty() {
        return;
    }
    let Ok(msg) = serde_json::from_str::<Value>(trimmed) else {
        write_json_line(
            out_lock,
            &json!({"jsonrpc": "2.0", "id": Value::Null, "error": {"code": -32700, "message": "Parse error"}}),
        );
        return;
    };
    let Some(obj) = msg.as_object() else {
        return;
    };
    let Some(id) = obj.get("id").cloned() else {
        return;
    };
    let method = obj.get("method").and_then(|v| v.as_str()).unwrap_or("");

    match method {
        "initialize" => {
            write_json_line(
                out_lock,
                &json!({
                    "jsonrpc": "2.0",
                    "id": id,
                    "result": {
                        "protocolVersion": PROTOCOL_VERSION,
                        "capabilities": { "tools": {} },
                        "serverInfo": { "name": "dkmt-devtunnel", "version": "4.1.0" }
                    }
                }),
            );
        }
        "ping" => {
            write_json_line(out_lock, &json!({"jsonrpc": "2.0", "id": id, "result": {}}));
        }
        "tools/list" => {
            write_json_line(
                out_lock,
                &json!({"jsonrpc": "2.0", "id": id, "result": { "tools": tools_schema }}),
            );
        }
        "tools/call" => {
            let resp = handle_stdio_tool_call(pool, &id, obj.get("params"));
            write_json_line(out_lock, &resp);
        }
        _ => {
            write_json_line(
                out_lock,
                &json!({
                    "jsonrpc": "2.0",
                    "id": id,
                    "error": { "code": -32601, "message": format!("Method not found: {}", method) }
                }),
            );
        }
    }
}

fn handle_stdio_tool_call(pool: &HttpPool, id: &Value, params_opt: Option<&Value>) -> Value {
    let params = params_opt.and_then(|v| v.as_object());
    let tool_name = params
        .and_then(|p| p.get("name"))
        .and_then(|v| v.as_str())
        .unwrap_or("");
    let raw_args = params
        .and_then(|p| p.get("arguments"))
        .and_then(|v| v.as_object())
        .cloned()
        .unwrap_or_default();

    let (devices, has_devices_source) = match load_devices(None) {
        Ok(r) => r,
        Err(e) => {
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": format!("Configuration error: {}", e.0)}]
                }
            });
        }
    };
    let mut tun_cfg = match load_tunnels(None, &devices) {
        Ok(t) => t,
        Err(e) => {
            let secs = collect_secrets(&devices, &Default::default());
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": format!("Configuration error: {}", sanitize_text(&e.0, &secs))}]
                }
            });
        }
    };
    let mut secrets = collect_secrets(&devices, &tun_cfg);

    if tool_name == "list_devices" {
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
        let mut lines = Vec::new();
        for (idx, d) in targets.iter().enumerate() {
            let alias_l = d.alias.to_ascii_lowercase();
            let mut status_text = "Unconfigured (use Remote Desktop Commander fallback)".to_string();
            if let Some(tun) = tun_cfg.tunnels.get_mut(&alias_l) {
                if !tun.url.is_empty() && !tun.token.is_empty() {
                    if jwt_is_expiring(&tun.token, 120) {
                        let _ = try_auto_refresh_tunnel_token(tun, &mut secrets);
                    }
                    let h_url = format!("{}/health", tun.url);
                    let mut hdrs = build_tunnel_headers(tun, None);
                    let tm = Duration::from_secs(3);
                    let mut res = pool.request("GET", &h_url, &hdrs, None, tm, tm, None, true);
                    if let Ok(ref r) = res {
                        if r.status == 401
                            && !r.headers.contains_key("x-dkmt-actual-computer")
                            && try_auto_refresh_tunnel_token(tun, &mut secrets)
                        {
                            hdrs = build_tunnel_headers(tun, None);
                            res = pool.request("GET", &h_url, &hdrs, None, tm, tm, None, true);
                        }
                    }
                    match res {
                        Ok(r) if (300..400).contains(&r.status) => {
                            status_text = format!("Offline (Redirect HTTP {} blocked)", r.status);
                        }
                        Ok(r) if r.status == 200 => {
                            if let Ok(pay) = serde_json::from_slice::<Value>(&r.body) {
                                let actual_pc = pay
                                    .get("pc")
                                    .and_then(|v| v.as_str())
                                    .or_else(|| r.headers.get("x-dkmt-actual-computer").map(|s| s.as_str()))
                                    .unwrap_or("")
                                    .trim();
                                if !actual_pc.is_empty() && !actual_pc.eq_ignore_ascii_case(&d.name) {
                                    status_text = "Misconfigured (Wrong PC)".to_string();
                                } else if pay.get("ok").and_then(|v| v.as_bool()) == Some(true)
                                    && !actual_pc.is_empty()
                                    && pay.get("mcpReady").and_then(|v| v.as_bool()) == Some(true)
                                {
                                    status_text = "Online (devtunnel)".to_string();
                                } else if pay.get("ok").and_then(|v| v.as_bool()) == Some(true)
                                    && !actual_pc.is_empty()
                                {
                                    status_text = "Degraded (MCP not ready)".to_string();
                                } else {
                                    status_text = "Offline".to_string();
                                }
                            } else {
                                status_text = "Offline".to_string();
                            }
                        }
                        Ok(r) => {
                            status_text = format!(
                                "Offline (HTTP {}, fallback to Remote Desktop Commander)",
                                r.status
                            );
                        }
                        Err(_) => {
                            status_text = "Offline (fallback to Remote Desktop Commander)".to_string();
                        }
                    }
                }
            }
            lines.push(format!("{}. {} ({})\n   Status: {}", idx + 1, d.alias, d.name, status_text));
        }
        let text = if lines.is_empty() {
            "No devices configured.".to_string()
        } else {
            lines.join("\n")
        };
        return json!({
            "jsonrpc": "2.0",
            "id": id,
            "result": { "content": [{"type": "text", "text": text}] }
        });
    }

    let dev_arg = raw_args
        .get("deviceId")
        .and_then(|v| v.as_str())
        .unwrap_or("");
    let device = match resolve_device(dev_arg, &devices, &tun_cfg.tunnels, has_devices_source) {
        Ok(d) => d,
        Err(e) => {
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": sanitize_text(&e.0, &secrets)}]
                }
            });
        }
    };

    if let Some(ce) = raw_args.get("_expectedComputer").and_then(|v| v.as_str()) {
        if !ce.trim().is_empty() && !ce.trim().eq_ignore_ascii_case(&device.name) {
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": "Conflicting _expectedComputer and resolved target device"}]
                }
            });
        }
    }

    let alias_l = device.alias.to_ascii_lowercase();
    let Some(tunnel) = tun_cfg.tunnels.get_mut(&alias_l) else {
        return json!({
            "jsonrpc": "2.0",
            "id": id,
            "result": {
                "isError": true,
                "content": [{"type": "text", "text": format!("FALLBACK_REQUIRED: devtunnel is not configured for {} ({}). Retry tool \"{}\" via Remote Desktop Commander MCP with the verified deviceId.", device.alias, device.name, tool_name)}]
            }
        });
    };
    if tunnel.url.is_empty() || tunnel.token.is_empty() {
        return json!({
            "jsonrpc": "2.0",
            "id": id,
            "result": {
                "isError": true,
                "content": [{"type": "text", "text": format!("FALLBACK_REQUIRED: devtunnel is not configured for {} ({}). Retry tool \"{}\" via Remote Desktop Commander MCP with the verified deviceId.", device.alias, device.name, tool_name)}]
            }
        });
    }

    if jwt_is_expiring(&tunnel.token, 120) {
        let _ = try_auto_refresh_tunnel_token(tunnel, &mut secrets);
    }

    let mcp_url = format!("{}/mcp", tunnel.url);
    if let Err(e) = validate_proxy_for_url(&mcp_url) {
        return json!({
            "jsonrpc": "2.0",
            "id": id,
            "result": {
                "isError": true,
                "content": [{"type": "text", "text": format!("Configuration error: {}", sanitize_text(&e.0, &secrets))}]
            }
        });
    }

    let mut clean_args = raw_args;
    clean_args.remove("deviceId");
    clean_args.insert("_expectedComputer".to_string(), Value::String(device.name.clone()));
    let mut read_ms = 65000u64;
    if let Some(tm) = clean_args.get("timeout_ms").and_then(|v| v.as_f64()) {
        if tm > 0.0 {
            read_ms = read_ms.max((tm as u64) + 15000);
        }
    }

    let mut hdrs = build_tunnel_headers(tunnel, Some(&device.name));
    let args_val = Value::Object(clean_args);
    let mut res = call_mcp_http(
        pool,
        &mcp_url,
        &hdrs,
        tool_name,
        &args_val,
        Duration::from_secs(5),
        Duration::from_millis(read_ms),
    );
    if !res.ok
        && res.http_status == 401
        && !res.resp_headers.contains_key("x-dkmt-actual-computer")
        && try_auto_refresh_tunnel_token(tunnel, &mut secrets)
    {
        hdrs = build_tunnel_headers(tunnel, Some(&device.name));
        res = call_mcp_http(
            pool,
            &mcp_url,
            &hdrs,
            tool_name,
            &args_val,
            Duration::from_secs(5),
            Duration::from_millis(read_ms),
        );
    }

    if !res.ok {
        let safe_err = sanitize_text(&res.err_reason, &secrets);
        if res.stage == Stage::ClientNotExecuted {
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": format!("REQUEST_NOT_EXECUTED (HTTP {}, executed: false): {}", res.http_status, safe_err)}]
                }
            });
        }
        if !can_auto_fallback(tool_name, res.stage) {
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": format!("OUTCOME_UNKNOWN: request was sent to {} ({}) for tool \"{}\" but response was lost ({}); check state before retrying to avoid duplicate execution.", device.alias, device.name, tool_name, safe_err)}]
                }
            });
        }
        return json!({
            "jsonrpc": "2.0",
            "id": id,
            "result": {
                "isError": true,
                "content": [{"type": "text", "text": format!("FALLBACK_REQUIRED: devtunnel for {} ({}) failed ({}). Retry tool \"{}\" via Remote Desktop Commander MCP with the verified deviceId.", device.alias, device.name, safe_err, tool_name)}]
            }
        });
    }

    let rpc = res.rpc_obj.unwrap();
    if let Some(wrong_msg) = is_wrong_pc_response(&device.name, &res.resp_headers, Some(&rpc)) {
        return json!({
            "jsonrpc": "2.0",
            "id": id,
            "error": {
                "code": -32003,
                "message": sanitize_text(&wrong_msg, &secrets),
                "data": { "code": "WRONG_PC", "executed": false }
            }
        });
    }
    if let Some(r_val) = rpc.get("result") {
        return json!({ "jsonrpc": "2.0", "id": id, "result": r_val });
    }
    if let Some(e_val) = rpc.get("error") {
        let exec_flag = e_val.get("data").and_then(|d| d.get("executed"));
        let msg = sanitize_text(
            e_val.get("message").and_then(|m| m.as_str()).unwrap_or("bridge error"),
            &secrets,
        );
        if exec_flag == Some(&Value::Bool(false)) {
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": format!("FALLBACK_REQUIRED: bridge did not execute tool \"{}\" on {} ({}): {}. Retry via Remote Desktop Commander MCP.", tool_name, device.alias, device.name, msg)}]
                }
            });
        }
        if exec_flag.and_then(|v| v.as_str()) == Some("unknown") {
            if !can_auto_fallback(tool_name, Stage::PostSend) {
                return json!({
                    "jsonrpc": "2.0",
                    "id": id,
                    "result": {
                        "isError": true,
                        "content": [{"type": "text", "text": format!("OUTCOME_UNKNOWN: request was sent to {} ({}) for tool \"{}\" but outcome is unknown ({}); check state before retrying to avoid duplicate execution.", device.alias, device.name, tool_name, msg)}]
                    }
                });
            }
            return json!({
                "jsonrpc": "2.0",
                "id": id,
                "result": {
                    "isError": true,
                    "content": [{"type": "text", "text": format!("FALLBACK_REQUIRED: bridge returned unknown outcome for read-only tool \"{}\" on {} ({}): {}. Retry via Remote Desktop Commander MCP.", tool_name, device.alias, device.name, msg)}]
                }
            });
        }
        return json!({ "jsonrpc": "2.0", "id": id, "error": sanitize_value(e_val, &secrets) });
    }

    json!({
        "jsonrpc": "2.0",
        "id": id,
        "result": {
            "isError": true,
            "content": [{"type": "text", "text": "OUTCOME_UNKNOWN: empty RPC response"}]
        }
    })
}
