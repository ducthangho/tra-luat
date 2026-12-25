//! MCP stdio server exposing the Desktop Commander tool set over the primary channel.

use crate::basics::{LineScanner, VERSION};
use crate::config::*;
use crate::http_pool::{HttpPool, Stage};
use crate::router::{
    call_nearest, can_auto_fallback, effective_timeout, executed_flag, guard_notes, is_guarded_tool,
    probe_all, secs, Executed, GUARD_ARGS, NO_GUARD,
};
use serde_json::{json, Value};
use std::io::{self, Read, Write};
use std::sync::{mpsc, Arc, Mutex};
use std::thread;
use std::time::Duration;

const PROTOCOL_VERSION: &str = "2025-06-18";
const DEFAULT_TIMEOUT_SEC: f64 = 65.0;
const CONNECT_TIMEOUT: Duration = Duration::from_secs(4);
/// Tool calls running at once; more wait in a queue while `ping` stays responsive.
const WORKERS: usize = 8;

fn build_tools_schema() -> Value {
    let dev_prop = json!({
        "type": "string",
        "description": "Target device ID, exact configured alias (for example ASUS or Desktop), or exact computer name."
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
        .map(|(name, desc, mut props, req)| {
            if is_guarded_tool(name) {
                props["expected_sha256"] = json!({"type": "string", "description": "SHA-256 the target file must have now; when it differs nothing is written"});
            }
            if is_guarded_tool(name) || name == "read_file" {
                props["want_sha256"] = json!({"type": "boolean", "description": "Also report the SHA-256 of a file above 10 MB"});
            }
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

fn write_line(out: &Mutex<io::Stdout>, msg: &Value) {
    let mut line = msg.to_string();
    line.push('\n');
    if let Ok(mut guard) = out.lock() {
        let _ = guard.write_all(line.as_bytes());
        let _ = guard.flush();
    }
}

fn reply(id: &Value, result: Value) -> Value {
    json!({ "jsonrpc": "2.0", "id": id, "result": result })
}

fn error_reply(id: &Value, code: i64, message: &str) -> Value {
    json!({ "jsonrpc": "2.0", "id": id, "error": { "code": code, "message": message } })
}

fn text_result(text: String, is_error: bool) -> Value {
    let mut out = json!({ "content": [{ "type": "text", "text": text }] });
    if is_error {
        out["isError"] = json!(true);
    }
    out
}

struct Job {
    id: Value,
    params: Value,
}

pub fn run_mcp_stdio(env: EnvCtx) -> i32 {
    let env = Arc::new(env);
    let pool = Arc::new(HttpPool::new());
    let out = Arc::new(Mutex::new(io::stdout()));
    let schema = build_tools_schema();
    let (tx, rx) = mpsc::channel::<Job>();
    let rx = Arc::new(Mutex::new(rx));
    let workers: Vec<_> = (0..WORKERS)
        .map(|_| {
            let (rx, env) = (Arc::clone(&rx), Arc::clone(&env));
            let (pool, out) = (Arc::clone(&pool), Arc::clone(&out));
            thread::spawn(move || loop {
                let job = match rx.lock().map(|r| r.recv()) {
                    Ok(Ok(job)) => job,
                    _ => return,
                };
                write_line(&out, &handle_tool_call(&env, &pool, &job));
            })
        })
        .collect();

    let mut stdin = io::stdin().lock();
    let mut lines = LineScanner::default();
    let mut chunk = vec![0u8; 64 * 1024];
    loop {
        match stdin.read(&mut chunk) {
            Ok(0) => break,
            Ok(n) => lines.push(&chunk[..n]),
            Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(_) => break,
        }
        while let Some(line) = lines.next_line() {
            handle_line(&line, &out, &schema, &tx);
        }
    }
    if let Some(line) = lines.take_rest() {
        handle_line(&line, &out, &schema, &tx);
    }
    // Finish everything that was accepted before the client closed stdin.
    drop(tx);
    for w in workers {
        let _ = w.join();
    }
    EXIT_OK
}

fn handle_line(line: &[u8], out: &Mutex<io::Stdout>, schema: &Value, tx: &mpsc::Sender<Job>) {
    if line.iter().all(|b| b.is_ascii_whitespace()) {
        return;
    }
    let Ok(mut msg) = serde_json::from_slice::<Value>(line) else {
        write_line(out, &error_reply(&Value::Null, -32700, "Parse error"));
        return;
    };
    let Some(id) = msg.get("id").cloned() else {
        return;
    };
    let method = msg.get("method").and_then(|v| v.as_str()).unwrap_or("").to_string();
    let resp = match method.as_str() {
        "initialize" => reply(
            &id,
            json!({
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": { "tools": {} },
                "serverInfo": { "name": "dkmt-devtunnel", "version": VERSION }
            }),
        ),
        "ping" => reply(&id, json!({})),
        "tools/list" => reply(&id, json!({ "tools": schema })),
        "tools/call" => {
            let params = msg.get_mut("params").map(Value::take).unwrap_or(Value::Null);
            let _ = tx.send(Job { id, params });
            return;
        }
        other => error_reply(&id, -32601, &format!("Method not found: {}", other)),
    };
    write_line(out, &resp);
}

/// Long status text of `list_devices`, from the compact probe result.
fn status_text(probe: &Value) -> String {
    let status = probe["devtunnel_status"].as_str().unwrap_or("Offline");
    if probe["online"] == json!(true) {
        let via = probe["preferred_transport"].as_str().unwrap_or("devtunnel");
        return format!("Online ({})", via);
    }
    match status {
        "Unconfigured" => "Unconfigured (use Remote Desktop Commander fallback)".to_string(),
        "Offline" => "Offline (fallback to Remote Desktop Commander)".to_string(),
        s if s.starts_with("Offline (HTTP") => {
            let head = s.trim_end_matches(')');
            format!("{}, fallback to Remote Desktop Commander)", head)
        }
        s => s.to_string(),
    }
}

fn list_devices_text(pool: &HttpPool, cfg: &Loaded) -> String {
    let lines: Vec<String> = probe_all(pool, cfg, Duration::from_secs(3))
        .iter()
        .enumerate()
        .map(|(i, p)| {
            format!(
                "{}. {} ({})\n   Status: {}",
                i + 1,
                p["alias"].as_str().unwrap_or(""),
                p["name"].as_str().unwrap_or(""),
                status_text(p)
            )
        })
        .collect();
    if lines.is_empty() {
        return "No devices configured.".to_string();
    }
    lines.join("\n")
}

fn handle_tool_call(env: &EnvCtx, pool: &HttpPool, job: &Job) -> Value {
    let id = &job.id;
    let fail = |text: String| reply(id, text_result(text, true));
    let tool = job.params.get("name").and_then(|v| v.as_str()).unwrap_or("");
    let raw_args = job.params.get("arguments").filter(|v| v.is_object());
    let mut args = raw_args.and_then(|v| v.as_object()).cloned().unwrap_or_default();

    // Loaded per call, so config edits apply without restarting the MCP client.
    let cfg = match Loaded::load(env, &ConfigFiles::default()) {
        Ok(c) => c,
        Err(e) => return fail(format!("Configuration error: {}", e.0)),
    };
    if tool == "list_devices" {
        return reply(id, text_result(list_devices_text(pool, &cfg), false));
    }

    let text = |k: &str| {
        let v = args.get(k).and_then(|v| v.as_str()).unwrap_or("");
        v.trim().to_string()
    };
    let device = match cfg.resolve(&text("deviceId")) {
        Ok(d) => d,
        Err(e) => return fail(e.0),
    };
    let expected = text("_expectedComputer");
    if !expected.is_empty() && !computer_names_match(&expected, &device.name) {
        return fail("Conflicting _expectedComputer and resolved target device".to_string());
    }
    let at = format!("{} ({})", device.alias, device.name);
    let mut retry = format!(
        "Retry tool \"{}\" via Remote Desktop Commander MCP with the verified deviceId.",
        tool
    );
    if is_guarded_tool(tool) {
        retry.push_str(&format!(" Leave out {}. {}.", GUARD_ARGS.join(", "), NO_GUARD));
    }
    let check = "check state before retrying to avoid duplicate execution.";
    let Some(mut tunnel) = cfg.tunnel(&device.alias).filter(|t| t.is_configured()).cloned() else {
        return fail(format!(
            "FALLBACK_REQUIRED: devtunnel is not configured for {}. {}",
            at, retry
        ));
    };

    args.remove("deviceId");
    let mut secrets = cfg.secrets.clone();
    let base_sec = env
        .get("DKMT_CALL_TIMEOUT_MS")
        .and_then(|s| s.trim().parse::<f64>().ok())
        .filter(|ms| *ms > 0.0)
        .map(|ms| ms / 1000.0)
        .unwrap_or(DEFAULT_TIMEOUT_SEC);
    let called = call_nearest(
        pool,
        &cfg,
        &mut tunnel,
        &mut secrets,
        &device,
        tool,
        &args,
        CONNECT_TIMEOUT,
        secs(effective_timeout(base_sec, raw_args)),
    );
    let channel = tunnel.transport();

    let mut res = match called {
        Ok(r) => r,
        Err(wrong) => {
            let mut out = error_reply(id, -32003, &sanitize_text(&wrong.msg, &secrets));
            out["error"]["data"] = json!({ "code": "WRONG_PC", "executed": false });
            return out;
        }
    };
    if !res.ok {
        let why = sanitize_text(&res.err_reason, &secrets);
        if res.is_identity_err {
            return fail(format!("Configuration error: {}", why));
        }
        if res.stage() == Stage::ClientNotExecuted {
            return fail(format!(
                "REQUEST_NOT_EXECUTED (HTTP {}, executed: false): {}",
                res.http_status, why
            ));
        }
        if !can_auto_fallback(tool, res.stage()) {
            return fail(format!(
                "OUTCOME_UNKNOWN: request was sent to {} for tool \"{}\" but response was lost ({}); {}",
                at, tool, why, check
            ));
        }
        return fail(format!(
            "FALLBACK_REQUIRED: {} for {} failed ({}). {}",
            channel, at, why, retry
        ));
    }

    if let Some(result) = res.rpc.get_mut("result") {
        let mut result = result.take();
        let notes = guard_notes(&result);
        if let (false, Some(blocks)) = (notes.is_empty(), result.get_mut("content").and_then(|c| c.as_array_mut())) {
            blocks.push(json!({ "type": "text", "text": notes.trim_end() }));
        }
        return reply(id, result);
    }
    let may_repeat = can_auto_fallback(tool, Stage::PostSend);
    let Some(err) = res.rpc.get("error") else {
        return fail(if may_repeat {
            format!("FALLBACK_REQUIRED: invalid response from {} for {}. {}", channel, at, retry)
        } else {
            format!(
                "OUTCOME_UNKNOWN: request was sent to {} but the response had no result; {}",
                at, check
            )
        });
    };
    let msg = sanitize_text(
        err.get("message").and_then(|m| m.as_str()).unwrap_or("bridge error"),
        &secrets,
    );
    match executed_flag(err) {
        Executed::No => fail(format!(
            "FALLBACK_REQUIRED: bridge did not execute tool \"{}\" on {}: {}. {}",
            tool, at, msg, retry
        )),
        Executed::Unknown if may_repeat => fail(format!(
            "FALLBACK_REQUIRED: bridge returned unknown outcome for read-only tool \"{}\" on {}: {}. {}",
            tool, at, msg, retry
        )),
        Executed::Unknown => fail(format!(
            "OUTCOME_UNKNOWN: request was sent to {} for tool \"{}\" but outcome is unknown ({}); {}",
            at, tool, msg, check
        )),
        Executed::Unstated => {
            json!({ "jsonrpc": "2.0", "id": id, "error": sanitize_value(err, &secrets) })
        }
    }
}
