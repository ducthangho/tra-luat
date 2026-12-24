//! Tool-call routing: primary channel (devtunnel or direct), then the Desktop Commander fallback,
//! with exit codes that never invite repeating a side-effect tool blindly.

use crate::config::*;
use crate::gzip::{accepts_gzip, compress_if_worth};
use crate::http_pool::{
    matches_rpc_response, HttpError, HttpPool, HttpReq, HttpResponse, NetCtx, Stage,
    MAX_RESPONSE_BYTES,
};
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::collections::HashMap;
use std::sync::{Mutex, OnceLock};
use std::thread;
use std::time::{Duration, Instant};

const REFRESH_MARGIN_SEC: u64 = 120;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExecOutput {
    pub exit_code: i32,
    pub stdout: String,
    pub stderr: String,
}

impl ExecOutput {
    pub fn ok_out(s: impl Into<String>) -> Self {
        Self::out(EXIT_OK, s)
    }

    pub fn out(code: i32, stdout: impl Into<String>) -> Self {
        Self {
            exit_code: code,
            stdout: stdout.into(),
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

    pub fn config_error(e: &IdentityError) -> Self {
        Self::err_out(EXIT_IDENTITY_ERROR, format!("Configuration error: {}\n", e.0))
    }

    fn json(code: i32, v: &Value) -> Self {
        Self::out(
            code,
            format!("{}\n", serde_json::to_string_pretty(v).unwrap_or_default()),
        )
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

/// CLI seconds to `Duration`, safe for NaN, negative and absurdly large input.
pub fn secs(v: f64) -> Duration {
    Duration::from_secs_f64(v.clamp(0.1, 604_800.0).max(0.1))
}

/// Read timeout of one tool call. The CLI and the daemon both use this function.
pub fn effective_timeout(timeout_sec: f64, args: Option<&Value>) -> f64 {
    let base = if timeout_sec.is_finite() { timeout_sec.max(0.1) } else { 65.0 };
    let tool_ms = args
        .and_then(|a| a.get("timeout_ms"))
        .and_then(|v| v.as_f64())
        .filter(|ms| *ms > 0.0);
    match tool_ms {
        Some(ms) => base.max(ms / 1000.0 + 15.0),
        None => base,
    }
}

pub fn parse_executed_false(body: Option<&Value>) -> (bool, String) {
    let is_false = |path: &str| body.and_then(|b| b.pointer(path)) == Some(&Value::Bool(false));
    if !is_false("/executed") && !is_false("/error/data/executed") {
        return (false, String::new());
    }
    let msg = body
        .and_then(|b| b.pointer("/error/message").or(b.get("error")))
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();
    (true, msg)
}

/// JSON object of a response body, or the matching JSON-RPC message of an event stream.
fn parse_body_object(raw: &[u8], content_type: &str, expected_id: &Value) -> Option<Value> {
    if let Ok(v) = serde_json::from_slice::<Value>(raw) {
        return Some(v).filter(|v| v.is_object());
    }
    let media = content_type.split(';').next().unwrap_or("").trim();
    if !media.eq_ignore_ascii_case("text/event-stream") {
        return None;
    }
    let text = std::str::from_utf8(raw).ok()?;
    let mut data: Vec<&str> = Vec::new();
    for line in text.split('\n').chain(std::iter::once("")) {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if let Some(rest) = line.strip_prefix("data:") {
            data.push(rest.strip_prefix(' ').unwrap_or(rest));
        } else if line.is_empty() {
            let joined = std::mem::take(&mut data).join("\n");
            match serde_json::from_str::<Value>(joined.trim()) {
                Ok(v) if matches_rpc_response(&v, expected_id) => return Some(v),
                _ => {}
            }
        }
    }
    None
}

/// Another computer answered: exit 3, and nothing more is sent anywhere.
#[derive(Debug)]
pub struct WrongPc {
    pub msg: String,
    pub actual: String,
    pub elapsed_ms: f64,
}

/// An answer from the expected computer, or from one that did not say its name.
pub struct Answer {
    pub resp: HttpResponse,
    /// JSON object in the body, if there is one.
    pub body: Option<Value>,
    /// Computer name the answer carries, or empty.
    pub pc: String,
}

/// `HttpPool::request` to a computer. The only place that checks who answered: it looks at every
/// status and body, and at the headers of an answer whose body never arrived. `WrongPc` is the
/// outer error, so no caller can reach the answer without dealing with it.
fn ask(
    pool: &HttpPool,
    req: &HttpReq,
    net: &NetCtx,
    expected_pc: &str,
    fresh: bool,
) -> Result<Result<Answer, HttpError>, WrongPc> {
    let began = pool.heard().entry(req.url, expected_pc).0;
    let asked = ask_once(pool, req, net, expected_pc, fresh);
    let named = matches!(&asked, Ok(Ok(a)) if !a.pc.is_empty());
    pool.heard().note(req.url, expected_pc, began, named, Instant::now());
    asked
}

fn ask_once(
    pool: &HttpPool,
    req: &HttpReq,
    net: &NetCtx,
    expected_pc: &str,
    fresh: bool,
) -> Result<Result<Answer, HttpError>, WrongPc> {
    let t0 = Instant::now();
    let check = |headers: &HashMap<String, String>, body: Option<&Value>| {
        check_identity(expected_pc, headers, body).map_err(|(msg, actual)| WrongPc {
            msg,
            actual,
            elapsed_ms: ms_since(t0),
        })
    };
    let sent = if fresh { pool.request_fresh(req, net) } else { pool.request(req, net) };
    let resp = match sent {
        Ok(r) => r,
        Err(e) => {
            check(&e.headers, None)?;
            return Ok(Err(e));
        }
    };
    let content_type = resp.headers.get("content-type").map(|s| s.as_str()).unwrap_or("");
    let id = req.expected_rpc_id.unwrap_or(&Value::Null);
    let body = parse_body_object(&resp.body, content_type, id);
    let pc = check(&resp.headers, body.as_ref())?;
    Ok(Ok(Answer { resp, body, pc }))
}

/// The name an answer carries (may be empty), or `(message, actual name)` when any part of it
/// names another computer or reports WRONG_PC.
fn check_identity(
    expected_pc: &str,
    headers: &HashMap<String, String>,
    body: Option<&Value>,
) -> Result<String, (String, String)> {
    let places: Vec<&Value> = ["", "/error", "/error/data", "/result/_dkmt"]
        .iter()
        .filter_map(|path| body?.pointer(path))
        .collect();
    let header = headers.get("x-dkmt-actual-computer").map(|s| s.as_str()).unwrap_or("");
    let in_body = places
        .iter()
        .flat_map(|p| [p.get("pc"), p.get("actualPc")])
        .filter_map(|v| v?.as_str());
    let names: Vec<&str> = header
        .split(',')
        .chain(in_body)
        .map(|n| n.trim())
        .filter(|n| !n.is_empty())
        .collect();
    if let Some(other) = names.iter().find(|n| !computer_names_match(n, expected_pc)) {
        let msg = format!("Wrong PC: expected {}, actual {}", expected_pc, other);
        return Err((msg, other.to_string()));
    }
    let named = names.first().copied().unwrap_or("");
    let refused = places.iter().filter_map(|p| p.get("code")).any(|c| {
        c.as_i64() == Some(-32003)
            || c.as_str().is_some_and(|s| s == "-32003" || s.eq_ignore_ascii_case("WRONG_PC"))
    });
    if refused {
        let msg = body
            .and_then(|b| b.pointer("/error/message"))
            .and_then(|m| m.as_str())
            .unwrap_or("Wrong PC");
        let actual = if named.is_empty() { expected_pc } else { named };
        return Err((msg.to_string(), actual.to_string()));
    }
    Ok(named.to_string())
}

fn ms_since(t0: Instant) -> f64 {
    round1(t0.elapsed().as_secs_f64() * 1000.0)
}

/// 401 from the relay itself, not from the host behind it: the connect token was refused.
fn relay_refused_token(status: u16, pc: &str) -> bool {
    status == 401 && pc.is_empty()
}

pub fn extract_content_text(result: &Value) -> String {
    if let Some(s) = result.as_str() {
        return s.to_string();
    }
    if let Some(arr) = result.get("content").and_then(|c| c.as_array()) {
        let parts: Vec<String> = arr
            .iter()
            .map(|item| {
                if item.get("type").and_then(|t| t.as_str()) == Some("text") {
                    item.get("text").and_then(|t| t.as_str()).unwrap_or("").to_string()
                } else {
                    item.to_string()
                }
            })
            .collect();
        return parts.join("\n");
    }
    serde_json::to_string_pretty(result).unwrap_or_default()
}

/// Request-compression ability per endpoint, learned from `Accept-Encoding: gzip` in responses
/// (RFC 7694). `Some(t)` means a compressed request was refused: do not try again before `t`.
fn gzip_hosts() -> &'static Mutex<HashMap<String, Option<Instant>>> {
    static MAP: OnceLock<Mutex<HashMap<String, Option<Instant>>>> = OnceLock::new();
    MAP.get_or_init(|| Mutex::new(HashMap::new()))
}

const GZIP_REFUSED_FOR: Duration = Duration::from_secs(600);

fn host_inflates(url: &str) -> bool {
    gzip_hosts().lock().is_ok_and(|m| m.get(url) == Some(&None))
}

fn learn_gzip(url: &str, capable: bool) {
    if let Ok(mut map) = gzip_hosts().lock() {
        if matches!(map.get(url), Some(Some(until)) if Instant::now() < *until) {
            return;
        }
        if capable {
            map.insert(url.to_string(), None);
        } else {
            map.remove(url);
        }
    }
}

fn gzip_refused(url: &str) {
    if let Ok(mut map) = gzip_hosts().lock() {
        map.insert(url.to_string(), Some(Instant::now() + GZIP_REFUSED_FOR));
    }
}

#[derive(Default)]
pub struct McpHttpResult {
    pub ok: bool,
    pub http_status: u16,
    /// Computer name the answer carries, or empty.
    pub pc: String,
    pub relay_refused_token: bool,
    pub rpc: Value,
    pub err_reason: String,
    pub stage: Option<Stage>,
    pub elapsed_ms: f64,
    pub is_identity_err: bool,
    pub wire_bytes: usize,
    pub body_bytes: usize,
    pub gzipped: bool,
}

impl McpHttpResult {
    pub fn stage(&self) -> Stage {
        self.stage.unwrap_or(Stage::PostSend)
    }

    pub fn result(&self) -> Option<&Value> {
        self.rpc.get("result")
    }

    /// A successful, non-`isError` tool result.
    fn good_result(&self) -> Option<&Value> {
        self.result()
            .filter(|r| self.ok && r.get("isError").and_then(|v| v.as_bool()) != Some(true))
    }
}

/// Target endpoint plus the limits of one logical call.
#[derive(Clone, Copy)]
pub struct Endpoint<'a> {
    pub url: &'a str,
    pub headers: &'a [(String, String)],
    /// True for our own bridge: request bodies may be compressed once it advertised gzip.
    pub primary: bool,
    pub expected_pc: &'a str,
    pub connect: Duration,
    pub read: Duration,
}

pub fn call_mcp_http(
    pool: &HttpPool,
    net: &NetCtx,
    ep: &Endpoint,
    tool_name: &str,
    arguments: &Value,
) -> Result<McpHttpResult, WrongPc> {
    let expected_id = json!(1);
    let payload = json!({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": { "name": tool_name, "arguments": arguments }
    });
    let body = serde_json::to_vec(&payload).unwrap_or_default();
    drop(payload);
    let mut headers = ep.headers.to_vec();
    headers.push(("Content-Type".to_string(), "application/json".to_string()));

    let t0 = Instant::now();
    let send = |headers: &[(String, String)], body: &[u8]| {
        ask(
            pool,
            &HttpReq {
                method: "POST",
                url: ep.url,
                headers,
                body: Some(body),
                connect_timeout: ep.connect,
                read_timeout: ep.read,
                expected_rpc_id: Some(&expected_id),
                allow_stale_retry: is_read_only_tool(tool_name),
                max_body: MAX_RESPONSE_BYTES,
            },
            net,
            ep.expected_pc,
            false,
        )
    };
    let packed = (ep.primary && net.app.compression && host_inflates(ep.url))
        .then(|| compress_if_worth(&body, net.app.min_bytes))
        .flatten();
    let sent = match packed {
        None => send(&headers, &body)?,
        Some(gz) => {
            let mut gz_headers = headers.clone();
            gz_headers.push(("Content-Encoding".to_string(), "gzip".to_string()));
            match send(&gz_headers, &gz)? {
                // The host refused the coding and did not run anything: resend plain, once.
                Ok(a)
                    if matches!(a.resp.status, 400 | 415)
                        && parse_executed_false(a.body.as_ref()).0 =>
                {
                    gzip_refused(ep.url);
                    send(&headers, &body)?
                }
                other => other,
            }
        }
    };
    if let (true, Ok(a)) = (ep.primary, &sent) {
        if (200..300).contains(&a.resp.status) {
            let capable = accepts_gzip(a.resp.headers.get("accept-encoding").map(|s| s.as_str()));
            learn_gzip(ep.url, capable);
        }
    }
    Ok(finish_mcp(sent, ms_since(t0)))
}

fn finish_mcp(sent: Result<Answer, HttpError>, elapsed_ms: f64) -> McpHttpResult {
    let Answer { resp, body, pc } = match sent {
        Ok(a) => a,
        Err(e) => {
            return McpHttpResult {
                err_reason: e.reason,
                stage: Some(e.stage),
                elapsed_ms,
                is_identity_err: e.is_identity,
                ..Default::default()
            }
        }
    };
    let mut out = McpHttpResult {
        http_status: resp.status,
        relay_refused_token: relay_refused_token(resp.status, &pc),
        pc,
        elapsed_ms,
        wire_bytes: resp.wire_bytes,
        body_bytes: resp.body.len(),
        gzipped: resp.gzipped,
        ..Default::default()
    };
    let status = resp.status;
    if (300..400).contains(&status) {
        out.err_reason = format!("redirect_rejected_http_{}", status);
        out.stage = Some(Stage::PreExec);
    } else if !(200..300).contains(&status) {
        let (not_executed, msg) = parse_executed_false(body.as_ref());
        let suffix = if msg.is_empty() { String::new() } else { format!(": {}", msg) };
        if not_executed && matches!(status, 400 | 413 | 415) {
            out.err_reason = format!("http_{}_not_executed{}", status, suffix);
            out.stage = Some(Stage::ClientNotExecuted);
        } else if not_executed || matches!(status, 401 | 403 | 404 | 405 | 407 | 429) {
            out.err_reason = format!("http_{}{}", status, suffix);
            out.stage = Some(Stage::PreExec);
        } else {
            out.err_reason = format!("http_{}", status);
        }
    } else if let Some(rpc) = body {
        out.ok = true;
        out.rpc = rpc;
    } else {
        out.err_reason = "invalid_json_or_sse_response".to_string();
    }
    out
}

pub fn round1(v: f64) -> f64 {
    (v * 10.0).round() / 10.0
}

fn round2(v: f64) -> f64 {
    (v * 100.0).round() / 100.0
}

impl Loaded {
    pub fn net<'a>(&'a self, alias: &'a str) -> NetCtx<'a> {
        NetCtx {
            env: &self.env,
            app: &self.app,
            alias: Some(alias),
        }
    }
}

/// `GET /health` with proactive and reactive connect-token refresh, and its time in ms.
pub fn request_health(
    pool: &HttpPool,
    cfg: &Loaded,
    device: &Device,
    tunnel: &mut TunnelEntry,
    secrets: &mut Vec<String>,
    timeout: Duration,
) -> Result<(Result<Answer, HttpError>, f64), WrongPc> {
    if !tunnel.direct && jwt_is_expiring(&tunnel.token, REFRESH_MARGIN_SEC) {
        try_auto_refresh_tunnel_token(cfg, tunnel, secrets);
    }
    ask_health(pool, cfg, device, tunnel, secrets, (timeout, timeout), false).map(|(r, ms, _)| (r, ms))
}

/// `request_health` without the proactive refresh, `limits` being for connecting and for reading.
/// The last part of the answer tells whether a 401 renewed the token.
fn ask_health(
    pool: &HttpPool,
    cfg: &Loaded,
    device: &Device,
    tunnel: &mut TunnelEntry,
    secrets: &mut Vec<String>,
    limits: (Duration, Duration),
    fresh: bool,
) -> Result<(Result<Answer, HttpError>, f64, bool), WrongPc> {
    let url = format!("{}/health", tunnel.url);
    let alias = tunnel.alias.clone();
    let net = cfg.net(&alias);
    let get = |tunnel: &TunnelEntry| {
        let t0 = Instant::now();
        let headers = build_tunnel_headers(tunnel, None, cfg.app.compression);
        let res = ask(
            pool,
            &HttpReq {
                method: "GET",
                url: &url,
                headers: &headers,
                body: None,
                connect_timeout: limits.0,
                read_timeout: limits.1,
                expected_rpc_id: None,
                allow_stale_retry: true,
                max_body: MAX_RESPONSE_BYTES,
            },
            &net,
            &device.name,
            fresh,
        )?;
        let elapsed_ms = ms_since(t0);
        // The host advertises request compression here too, so the first large call can use it.
        if let (true, Ok(a)) = (cfg.app.compression, &res) {
            if (200..300).contains(&a.resp.status) {
                let capable = accepts_gzip(a.resp.headers.get("accept-encoding").map(|s| s.as_str()));
                learn_gzip(&format!("{}/mcp", tunnel.url), capable);
            }
        }
        Ok((res, elapsed_ms))
    };
    let (mut res, mut elapsed_ms) = get(tunnel)?;
    let refused = matches!(&res, Ok(a) if relay_refused_token(a.resp.status, &a.pc));
    let renewed = refused && try_auto_refresh_tunnel_token(cfg, tunnel, secrets);
    if renewed {
        (res, elapsed_ms) = get(tunnel)?;
    }
    Ok((res, elapsed_ms, renewed))
}

/// How long a computer may take to say its name, once connected.
const HELLO_LIMIT: Duration = Duration::from_secs(5);

/// Why a tool must not be sent after this answer to `/health`; `None` when the computer is there.
/// The relay takes connections, and answers, for a computer that is off.
fn not_there(res: Result<Answer, HttpError>) -> Option<HttpError> {
    let why = match res {
        Ok(a) if !a.pc.is_empty() => return None,
        Ok(a) if a.resp.status == 401 => return Some(HttpError::pre("http_401")),
        Ok(a) => format!("http_{} without a computer name", a.resp.status),
        Err(e) if e.is_identity => return Some(e),
        Err(e) => e.reason,
    };
    Some(HttpError::pre(format!("host_unreachable: máy có thể đã tắt, ngủ hoặc mất mạng; {}", why)))
}

/// One device's health in the shape `list_devices --json` prints.
pub fn probe_device(pool: &HttpPool, cfg: &Loaded, device: &Device, timeout: Duration) -> Value {
    let out = json!({
        "alias": device.alias,
        "name": device.name,
        "devtunnel_status": "Unconfigured",
        "online": false,
        "elapsed_ms": Value::Null,
        "preferred_transport": "desktop-commander-mcp",
    });
    let Some(tunnel) = cfg.tunnel(&device.alias).filter(|t| t.is_configured()) else {
        return out;
    };
    if let Some(local) = cfg.same_pc_tunnel(device) {
        let found = probe_channel(pool, cfg, device, local, timeout, out.clone());
        if found["online"] == true || found["preferred_transport"] == "blocked-wrong-pc" {
            return found;
        }
    }
    probe_channel(pool, cfg, device, tunnel.clone(), timeout, out)
}

fn probe_channel(
    pool: &HttpPool,
    cfg: &Loaded,
    device: &Device,
    mut tunnel: TunnelEntry,
    timeout: Duration,
    mut out: Value,
) -> Value {
    out["transport_mode"] = json!(tunnel.transport());
    let health = request_health(pool, cfg, device, &mut tunnel, &mut Vec::new(), timeout);
    let (res, elapsed_ms) = match health {
        Ok(h) => h,
        Err(wrong) => {
            out["elapsed_ms"] = json!(wrong.elapsed_ms);
            out["devtunnel_status"] = json!("Misconfigured (Wrong PC)");
            out["preferred_transport"] = json!("blocked-wrong-pc");
            return out;
        }
    };
    let Answer { resp, body, pc } = match res {
        Ok(a) => a,
        Err(e) => {
            out["devtunnel_status"] = json!("Offline");
            let reason = sanitize_text(&e.reason, &cfg.secrets);
            out["reason"] = json!(sanitize_text(&reason, &[tunnel.local_secret]));
            return out;
        }
    };
    out["elapsed_ms"] = json!(elapsed_ms);
    let payload = body.unwrap_or(Value::Null);
    if resp.status != 200 {
        out["devtunnel_status"] = json!(if (300..400).contains(&resp.status) {
            format!("Offline (Redirect HTTP {} blocked)", resp.status)
        } else {
            format!("Offline (HTTP {})", resp.status)
        });
        return out;
    }
    if payload.get("ok") != Some(&Value::Bool(true)) || pc.is_empty() {
        out["devtunnel_status"] = json!("Offline");
        return out;
    }
    let ready = payload.get("mcpReady") == Some(&Value::Bool(true));
    out["dc_version"] = json!(payload.get("dcVersion").and_then(|v| v.as_str()).unwrap_or(""));
    out["mcp_ready"] = json!(ready);
    out["tools_count"] = json!(payload.get("toolsCount").and_then(|v| v.as_i64()).unwrap_or(0));
    if ready {
        out["online"] = json!(true);
        out["devtunnel_status"] = json!(format!("Online ({:.1} ms)", elapsed_ms));
        out["preferred_transport"] = json!(tunnel.transport());
    } else {
        out["devtunnel_status"] = json!("Degraded (MCP not ready)");
    }
    out
}

/// Run `f` for every item on its own thread, a bounded batch at a time, keeping the order.
pub fn parallel_map<T: Sync, R: Send>(items: &[T], f: impl Fn(&T) -> R + Sync) -> Vec<R> {
    let mut out = Vec::with_capacity(items.len());
    for batch in items.chunks(16) {
        thread::scope(|s| {
            let handles: Vec<_> = batch.iter().map(|it| s.spawn(|| f(it))).collect();
            out.extend(handles.into_iter().filter_map(|h| h.join().ok()));
        });
    }
    out
}

pub fn probe_all(pool: &HttpPool, cfg: &Loaded, timeout: Duration) -> Vec<Value> {
    parallel_map(&cfg.targets(), |d| probe_device(pool, cfg, d, timeout))
}

pub fn execute_list_devices(
    pool: &HttpPool,
    env: &EnvCtx,
    files: &ConfigFiles,
    connect_timeout_sec: f64,
    as_json: bool,
) -> ExecOutput {
    let cfg = match Loaded::load(env, files) {
        Ok(c) => c,
        Err(e) => return ExecOutput::config_error(&e),
    };
    let results = probe_all(pool, &cfg, secs(connect_timeout_sec));
    if as_json {
        return ExecOutput::json(EXIT_OK, &json!({ "devices": results }));
    }
    if results.is_empty() {
        return ExecOutput::ok_out("No devices configured.\n");
    }
    let mut lines = String::new();
    for (idx, item) in results.iter().enumerate() {
        let s = |k: &str| item.get(k).and_then(|v| v.as_str()).unwrap_or("");
        lines.push_str(&format!(
            "{}. {} ({})\n   DevTunnel: {}\n   Preferred transport: {}\n",
            idx + 1,
            s("alias"),
            s("name"),
            s("devtunnel_status"),
            s("preferred_transport")
        ));
    }
    ExecOutput::ok_out(lines)
}

/// Everything needed to phrase the outcome of one call.
struct Outcome<'a> {
    tool: &'a str,
    device: &'a Device,
    transport: &'a str,
    as_json: bool,
    secrets: &'a [String],
}

impl Outcome<'_> {
    fn pc<'a>(&'a self, res: &'a McpHttpResult) -> &'a str {
        if res.pc.is_empty() { &self.device.name } else { &res.pc }
    }

    fn unknown(&self, reason: &str) -> ExecOutput {
        let reason = sanitize_text(reason, self.secrets);
        let msg = format!(
            "OUTCOME_UNKNOWN: request was sent to {} ({}) for tool '{}' but outcome is unknown ({}); check state before retrying to avoid duplicate execution",
            self.device.alias, self.device.name, self.tool, reason
        );
        if !self.as_json {
            return ExecOutput::err_out(EXIT_OUTCOME_UNKNOWN, format!("{}\n", msg));
        }
        ExecOutput::json(
            EXIT_OUTCOME_UNKNOWN,
            &json!({
                "ok": false,
                "outcome_unknown": true,
                "fallback_required": false,
                "transport": self.transport,
                "tool": self.tool,
                "alias": self.device.alias,
                "pc": self.device.name,
                "reason": reason,
                "error": msg,
            }),
        )
    }

    fn not_executed(&self, res: &McpHttpResult) -> ExecOutput {
        let reason = sanitize_text(&res.err_reason, self.secrets);
        if !self.as_json {
            return ExecOutput::err_out(
                EXIT_TRANSPORT_ERROR,
                format!("Request not executed (HTTP {}): {}\n", res.http_status, reason),
            );
        }
        ExecOutput::json(
            EXIT_TRANSPORT_ERROR,
            &json!({
                "ok": false,
                "transport": self.transport,
                "pc": self.device.name,
                "executed": false,
                "outcome_unknown": false,
                "fallback_required": false,
                "http_status": res.http_status,
                "error": reason,
            }),
        )
    }

    fn wrong_pc(&self, wrong: &WrongPc) -> ExecOutput {
        let safe = sanitize_text(&wrong.msg, self.secrets);
        if !self.as_json {
            return ExecOutput::err_out(EXIT_WRONG_PC, format!("{}\n", safe));
        }
        ExecOutput::json(
            EXIT_WRONG_PC,
            &json!({
                "ok": false,
                "transport": self.transport,
                "pc": sanitize_text(&wrong.actual, self.secrets),
                "elapsed_ms": wrong.elapsed_ms,
                "error": safe,
                "code": "WRONG_PC",
            }),
        )
    }

    fn success(&self, res: &mut McpHttpResult, fallback_reason: Option<&str>) -> ExecOutput {
        let verified = computer_names_match(&res.pc, &self.device.name);
        let result = res.rpc.get_mut("result").map(Value::take).unwrap_or(Value::Null);
        let is_err = result.get("isError").and_then(|v| v.as_bool()).unwrap_or(false);
        let unguarded = fallback_reason.is_some() && is_guarded_tool(self.tool);
        if self.as_json {
            let mut out = json!({
                "ok": !is_err,
                "transport": self.transport,
                "pc": self.pc(res),
                "pc_verified": verified,
                "alias": self.device.alias,
                "tool": self.tool,
                "elapsed_ms": res.elapsed_ms,
            });
            if let Some(why) = fallback_reason {
                out["fallback_reason"] = json!(sanitize_text(why, self.secrets));
            }
            if unguarded {
                out["warning"] = json!(NO_GUARD);
            }
            out["result"] = result;
            return ExecOutput::json(EXIT_OK, &out);
        }
        let text = format!("{}\n", extract_content_text(&result));
        let mut stderr = guard_notes(&result);
        if unguarded {
            stderr.push_str(&format!("[dkmt] {}\n", NO_GUARD));
        }
        if is_err {
            return ExecOutput {
                exit_code: EXIT_TOOL_ERROR,
                stdout: text,
                stderr: format!("{}[MCP isError]\n", stderr),
            };
        }
        ExecOutput { stderr, ..ExecOutput::ok_out(text) }
    }
}

/// Arguments of the host's file guard; Remote Desktop Commander does not know them.
pub const GUARD_ARGS: [&str; 2] = ["expected_sha256", "want_sha256"];
pub const NO_GUARD: &str = "Remote Desktop Commander không có khóa: không so băm, không lưu bản cũ";

pub fn is_guarded_tool(tool: &str) -> bool {
    matches!(tool, "write_file" | "edit_block" | "write_pdf" | "move_file")
}

/// Hash and warnings of the host's file guard, one line each. Never part of the tool's own text.
pub fn guard_notes(result: &Value) -> String {
    let meta = result.get("_dkmt");
    let sha = meta.and_then(|m| m.get("sha256")).and_then(|s| s.as_str());
    let warnings = meta.and_then(|m| m.get("warnings")).and_then(|w| w.as_array());
    let mut out = sha.map(|s| format!("[dkmt] sha256: {}\n", s)).unwrap_or_default();
    for w in warnings.into_iter().flatten().filter_map(|w| w.as_str()) {
        out.push_str(&format!("[dkmt] {}\n", w));
    }
    out
}

/// `executed` flag of a JSON-RPC error object.
pub enum Executed {
    No,
    Unknown,
    Unstated,
}

pub fn executed_flag(err: &Value) -> Executed {
    match err.get("data").and_then(|d| d.get("executed")) {
        Some(Value::Bool(false)) => Executed::No,
        Some(Value::String(s)) if s == "unknown" => Executed::Unknown,
        _ => Executed::Unstated,
    }
}

fn rpc_message(err: &Value) -> String {
    err.get("message")
        .and_then(|m| m.as_str())
        .map(|s| s.to_string())
        .unwrap_or_else(|| err.to_string())
}

pub struct CallSpec<'a> {
    pub tool: &'a str,
    pub args: &'a Value,
    pub target: Option<&'a str>,
    pub force_transport: &'a str,
    pub timeout_sec: f64,
    pub connect_timeout_sec: f64,
    pub as_json: bool,
    pub emit_mcp_fallback: bool,
}

/// Target device from `--device` and/or `arguments.deviceId`, rejecting contradictions.
fn pick_device(cfg: &Loaded, spec: &CallSpec) -> Result<Device, IdentityError> {
    let args = spec
        .args
        .as_object()
        .ok_or_else(|| IdentityError("Tool arguments must be a JSON object".to_string()))?;
    let text = |k: &str| args.get(k).and_then(|v| v.as_str()).unwrap_or("").trim();
    let opt = spec.target.unwrap_or("").trim();
    let arg = text("deviceId");
    let device = match (opt.is_empty(), arg.is_empty()) {
        (true, true) => {
            return Err(IdentityError(
                "Target device required via --device or arguments.deviceId".to_string(),
            ))
        }
        (false, true) => cfg.resolve(opt)?,
        (true, false) => cfg.resolve(arg)?,
        (false, false) => {
            let (a, b) = (cfg.resolve(opt)?, cfg.resolve(arg)?);
            if !a.name.eq_ignore_ascii_case(&b.name) {
                return Err(IdentityError(
                    "Conflicting --device and arguments.deviceId".to_string(),
                ));
            }
            a
        }
    };
    let expected = text("_expectedComputer");
    if !expected.is_empty() && !computer_names_match(expected, &device.name) {
        return Err(IdentityError(
            "Conflicting _expectedComputer and resolved target device".to_string(),
        ));
    }
    Ok(device)
}

/// Exit 4 for a side-effect call whose daemon connection broke after the request was handed over.
pub fn lost_in_daemon(env: &EnvCtx, spec: &CallSpec, reason: &str) -> ExecOutput {
    let cfg = Loaded::load(env, &ConfigFiles::default());
    let known = cfg.as_ref().ok().and_then(|c| pick_device(c, spec).ok());
    let device = known.unwrap_or_else(|| Device {
        alias: spec.target.unwrap_or("?").to_string(),
        name: spec.target.unwrap_or("?").to_string(),
        device_id: String::new(),
        preferred_gui: String::new(),
    });
    let transport = cfg
        .as_ref()
        .ok()
        .and_then(|c| c.tunnel(&device.alias))
        .map(|t| t.transport())
        .unwrap_or("devtunnel");
    Outcome {
        tool: spec.tool,
        device: &device,
        transport,
        as_json: spec.as_json,
        secrets: cfg.as_ref().map(|c| c.secrets.as_slice()).unwrap_or(&[]),
    }
    .unknown(&format!("daemon_connection_lost: {}", reason))
}

/// Call over the primary channel, refreshing the connect token before expiry or after a relay 401.
/// A computer that has not answered lately is asked for its name first: while the tool is not sent,
/// it certainly did not run.
#[allow(clippy::too_many_arguments)]
pub fn call_primary(
    pool: &HttpPool,
    cfg: &Loaded,
    tunnel: &mut TunnelEntry,
    secrets: &mut Vec<String>,
    device: &Device,
    tool: &str,
    clean_args: &Map<String, Value>,
    connect: Duration,
    read: Duration,
) -> Result<McpHttpResult, WrongPc> {
    if !tunnel.direct && jwt_is_expiring(&tunnel.token, REFRESH_MARGIN_SEC) {
        try_auto_refresh_tunnel_token(cfg, tunnel, secrets);
    }
    let url = format!("{}/mcp", tunnel.url);
    let net = cfg.net(&device.alias);
    if let Err(e) = net.check(&url) {
        return Ok(McpHttpResult {
            err_reason: e.0,
            stage: Some(Stage::PreExec),
            is_identity_err: true,
            ..Default::default()
        });
    }
    let mut args = clean_args.clone();
    args.insert("_expectedComputer".to_string(), json!(device.name));
    let args = Value::Object(args);
    let send = |tunnel: &TunnelEntry| {
        let headers = build_tunnel_headers(tunnel, Some(&device.name), cfg.app.compression);
        let ep = Endpoint {
            url: &url,
            headers: &headers,
            primary: true,
            expected_pc: &device.name,
            connect,
            read,
        };
        call_mcp_http(pool, &net, &ep, tool, &args)
    };
    let mut renewed = false;
    if !tunnel.loopback && !pool.heard().recently(&url, &device.name, Instant::now()) {
        let limits = (connect, read.min(HELLO_LIMIT));
        let hello = ask_health(pool, cfg, device, tunnel, secrets, limits, true)?;
        if let Some(e) = not_there(hello.0) {
            return Ok(finish_mcp(Err(e), hello.1));
        }
        renewed = hello.2;
    }
    let first = send(tunnel)?;
    if first.relay_refused_token && !renewed && try_auto_refresh_tunnel_token(cfg, tunnel, secrets) {
        return send(tunnel);
    }
    Ok(first)
}

/// `call_primary`, but over loopback when the target is this very computer. On return `tunnel`
/// is the entry that was used. The relay is tried after loopback only when the host certainly
/// did not run the tool.
#[allow(clippy::too_many_arguments)]
pub fn call_nearest(
    pool: &HttpPool,
    cfg: &Loaded,
    tunnel: &mut TunnelEntry,
    secrets: &mut Vec<String>,
    device: &Device,
    tool: &str,
    clean_args: &Map<String, Value>,
    connect: Duration,
    read: Duration,
) -> Result<McpHttpResult, WrongPc> {
    if let Some(mut local) = cfg.same_pc_tunnel(device) {
        if !secrets.contains(&local.local_secret) {
            secrets.push(local.local_secret.clone());
        }
        match call_primary(
            pool, cfg, &mut local, secrets, device, tool, clean_args, connect, read,
        ) {
            Ok(res) if !res.ok && res.stage() == Stage::PreExec => {}
            done => {
                *tunnel = local;
                return done;
            }
        }
    }
    call_primary(pool, cfg, tunnel, secrets, device, tool, clean_args, connect, read)
}

pub fn execute_call(
    pool: &HttpPool,
    env: &EnvCtx,
    files: &ConfigFiles,
    spec: &CallSpec,
) -> ExecOutput {
    if spec.tool == "list_devices" {
        return execute_list_devices(pool, env, files, spec.connect_timeout_sec, spec.as_json);
    }
    let cfg = match Loaded::load(env, files) {
        Ok(c) => c,
        Err(e) => return ExecOutput::config_error(&e),
    };
    let device = match pick_device(&cfg, spec) {
        Ok(d) => d,
        Err(e) => return ExecOutput::config_error(&e),
    };
    let mut secrets = cfg.secrets.clone();
    let mut clean_args = spec.args.as_object().cloned().unwrap_or_default();
    clean_args.remove("deviceId");
    clean_args.remove("_expectedComputer");
    let connect = secs(spec.connect_timeout_sec);
    let read = secs(effective_timeout(spec.timeout_sec, Some(spec.args)));
    let tunnel_cfg = cfg.tunnel(&device.alias);
    let mut transport = tunnel_cfg.map(|t| t.transport()).unwrap_or("devtunnel");

    let fallback_reason = if spec.force_transport == "fallback" {
        "forced_fallback".to_string()
    } else {
        let outcome = match tunnel_cfg.filter(|t| t.is_configured()).cloned() {
            None => Err("devtunnel_unconfigured".to_string()),
            Some(mut tunnel) => {
                // `--force-transport devtunnel` keeps testing the configured channel itself.
                let call = if spec.force_transport == "devtunnel" { call_primary } else { call_nearest };
                let res = call(
                    pool,
                    &cfg,
                    &mut tunnel,
                    &mut secrets,
                    &device,
                    spec.tool,
                    &clean_args,
                    connect,
                    read,
                );
                transport = tunnel.transport();
                let say = Outcome {
                    tool: spec.tool,
                    device: &device,
                    transport,
                    as_json: spec.as_json,
                    secrets: &secrets,
                };
                judge_primary(res, &say)
            }
        };
        let reason = match outcome {
            Ok(done) => return done,
            Err(reason) => sanitize_text(&reason, &secrets),
        };
        if spec.force_transport == "devtunnel" {
            if !spec.as_json {
                return ExecOutput::err_out(
                    EXIT_TRANSPORT_ERROR,
                    format!("devtunnel unavailable: {}\n", reason),
                );
            }
            return ExecOutput::json(
                EXIT_TRANSPORT_ERROR,
                &json!({
                    "ok": false,
                    "transport": transport,
                    "pc": device.name,
                    "error": reason,
                }),
            );
        }
        reason
    };

    let own = |f: fn(&TunnelEntry) -> &str| {
        tunnel_cfg.map(f).filter(|s| !s.is_empty()).map(|s| s.to_string())
    };
    let fb_url = own(|t| &t.fallback_mcp_url)
        .unwrap_or_else(|| cfg.tunnels.global_fallback_url.clone());
    let fb_token = own(|t| &t.fallback_mcp_token)
        .unwrap_or_else(|| cfg.tunnels.global_fallback_token.clone());

    for name in GUARD_ARGS {
        clean_args.remove(name);
    }
    let mut reason = fallback_reason;
    if !fb_url.is_empty() {
        if device.device_id.is_empty() {
            return ExecOutput::config_error(&IdentityError(format!(
                "Cannot route {} to fallbackMcpUrl without verified deviceId in devices config",
                device.alias
            )));
        }
        let net = cfg.net(&device.alias);
        if let Err(e) = net.check(&fb_url) {
            return ExecOutput::config_error(&IdentityError(sanitize_text(&e.0, &secrets)));
        }
        // No Accept-Encoding here: a compressed event stream could not be matched early.
        let mut headers = vec![(
            "Accept".to_string(),
            "application/json, text/event-stream".to_string(),
        )];
        if !fb_token.is_empty() {
            headers.push(("Authorization".to_string(), format!("Bearer {}", fb_token)));
        }
        let mut args = clean_args.clone();
        args.insert("deviceId".to_string(), json!(device.device_id));
        let ep = Endpoint {
            url: &fb_url,
            headers: &headers,
            primary: false,
            expected_pc: &device.name,
            connect,
            read,
        };
        let res = call_mcp_http(pool, &net, &ep, spec.tool, &Value::Object(args));
        let say = Outcome {
            tool: spec.tool,
            device: &device,
            transport: "desktop-commander-fallback",
            as_json: spec.as_json,
            secrets: &secrets,
        };
        match judge_fallback(res, &say, &reason) {
            Ok(done) => return done,
            Err(why) => reason = format!("{}; fallback_failed: {}", reason, why),
        }
    }

    if spec.emit_mcp_fallback && device.device_id.is_empty() {
        return ExecOutput::config_error(&IdentityError(format!(
            "Cannot emit MCP fallback for {} without verified deviceId in devices config",
            device.alias
        )));
    }
    if spec.emit_mcp_fallback {
        clean_args.insert("deviceId".to_string(), json!(device.device_id));
    }
    let mut out = json!({
        "fallback_required": true,
        "transport": "desktop-commander-mcp",
        "tool": spec.tool,
        "alias": device.alias,
        "computer": device.name,
        "reason": sanitize_text(&reason, &secrets),
        "clean_arguments": clean_args,
    });
    if is_guarded_tool(spec.tool) {
        out["warning"] = json!(NO_GUARD);
    }
    ExecOutput::json(EXIT_FALLBACK_REQUIRED, &out)
}

/// `Ok` is the final answer; `Err` is the reason why the fallback may be tried.
fn judge_primary(
    res: Result<McpHttpResult, WrongPc>,
    say: &Outcome,
) -> Result<ExecOutput, String> {
    let mut res = match res {
        Ok(r) => r,
        Err(wrong) => return Ok(say.wrong_pc(&wrong)),
    };
    if res.is_identity_err {
        let safe = sanitize_text(&res.err_reason, say.secrets);
        return Ok(ExecOutput::config_error(&IdentityError(safe)));
    }
    if !res.ok {
        return match res.stage() {
            Stage::ClientNotExecuted => Ok(say.not_executed(&res)),
            st if !can_auto_fallback(say.tool, st) => Ok(say.unknown(&res.err_reason)),
            _ => Err(res.err_reason),
        };
    }
    if res.result().is_some() {
        return Ok(say.success(&mut res, None));
    }
    let may_repeat = can_auto_fallback(say.tool, Stage::PostSend);
    let Some(err) = res.rpc.get("error") else {
        return if may_repeat {
            Err("invalid_rpc_payload".to_string())
        } else {
            Ok(say.unknown("invalid_rpc_payload"))
        };
    };
    match executed_flag(err) {
        Executed::No => {
            let stage = err.pointer("/data/stage").and_then(|s| s.as_str());
            Err(format!(
                "bridge_not_executed ({}): {}",
                stage.unwrap_or("bridge_init"),
                rpc_message(err)
            ))
        }
        Executed::Unknown if may_repeat => Err(format!("downstream_unknown: {}", rpc_message(err))),
        Executed::Unknown => Ok(say.unknown(&rpc_message(err))),
        Executed::Unstated => {
            let safe = sanitize_value(err, say.secrets);
            if !say.as_json {
                return Ok(ExecOutput::err_out(EXIT_TRANSPORT_ERROR, format!("{}\n", safe)));
            }
            Ok(ExecOutput::json(
                EXIT_TRANSPORT_ERROR,
                &json!({
                    "ok": false,
                    "transport": say.transport,
                    "pc": say.pc(&res),
                    "elapsed_ms": res.elapsed_ms,
                    "error": safe,
                }),
            ))
        }
    }
}

/// Same contract as `judge_primary`. `Err` leads to exit 20, so it is only returned when the
/// fallback certainly did not run the tool or the tool is read-only.
fn judge_fallback(
    res: Result<McpHttpResult, WrongPc>,
    say: &Outcome,
    why_fallback: &str,
) -> Result<ExecOutput, String> {
    let mut res = match res {
        Ok(r) => r,
        Err(wrong) => return Ok(say.wrong_pc(&wrong)),
    };
    if res.is_identity_err {
        let safe = sanitize_text(&res.err_reason, say.secrets);
        return Ok(ExecOutput::config_error(&IdentityError(safe)));
    }
    if !res.ok {
        return match res.stage() {
            Stage::ClientNotExecuted => Ok(say.not_executed(&res)),
            st if !can_auto_fallback(say.tool, st) => {
                Ok(say.unknown(&format!("fallback_failed: {}", res.err_reason)))
            }
            _ => Err(res.err_reason),
        };
    }
    if res.result().is_some() {
        return Ok(say.success(&mut res, Some(why_fallback)));
    }
    let may_repeat = can_auto_fallback(say.tool, Stage::PostSend);
    match res.rpc.get("error") {
        Some(err) if may_repeat || matches!(executed_flag(err), Executed::No) => {
            Err(format!("rpc_error: {}", rpc_message(err)))
        }
        Some(err) => Ok(say.unknown(&format!("fallback_rpc_error: {}", rpc_message(err)))),
        None if may_repeat => Err("fallback_invalid_rpc_payload".to_string()),
        None => Ok(say.unknown("fallback_invalid_rpc_payload")),
    }
}

pub struct BenchSpec<'a> {
    pub target: &'a str,
    pub iterations: usize,
    pub sample_path: Option<&'a str>,
    pub timeout_sec: f64,
    pub connect_timeout_sec: f64,
    pub as_json: bool,
}

/// Bytes before and after compression, summed over every response of a benchmark run.
#[derive(Default)]
struct PayloadStats {
    wire: usize,
    raw: usize,
    gzipped: usize,
    responses: usize,
}

impl PayloadStats {
    fn add(&mut self, r: &McpHttpResult) {
        if r.body_bytes > 0 {
            self.wire += r.wire_bytes;
            self.raw += r.body_bytes;
            self.gzipped += usize::from(r.gzipped);
            self.responses += 1;
        }
    }
}

fn ratio(raw: usize, wire: usize) -> Value {
    if wire == 0 {
        return Value::Null;
    }
    json!(round2(raw as f64 / wire as f64))
}

pub fn execute_benchmark(
    pool: &HttpPool,
    env: &EnvCtx,
    files: &ConfigFiles,
    spec: &BenchSpec,
) -> ExecOutput {
    let cfg = match Loaded::load(env, files) {
        Ok(c) => c,
        Err(e) => return ExecOutput::config_error(&e),
    };
    let mut secrets = cfg.secrets.clone();
    benchmark(pool, &cfg, spec, &mut secrets).unwrap_or_else(|wrong| {
        ExecOutput::err_out(EXIT_WRONG_PC, format!("{}\n", sanitize_text(&wrong.msg, &secrets)))
    })
}

fn benchmark(
    pool: &HttpPool,
    cfg: &Loaded,
    spec: &BenchSpec,
    secrets: &mut Vec<String>,
) -> Result<ExecOutput, WrongPc> {
    let device = match cfg.resolve(spec.target) {
        Ok(d) => d,
        Err(e) => return Ok(ExecOutput::config_error(&e)),
    };
    let Some(mut tunnel) = cfg.tunnel(&device.alias).filter(|t| t.is_configured()).cloned() else {
        return Ok(ExecOutput::err_out(
            EXIT_TRANSPORT_ERROR,
            "devtunnel is not configured for target device\n",
        ));
    };
    let connect = secs(spec.connect_timeout_sec);
    let read = secs(spec.timeout_sec);
    if let Err(e) = cfg.net(&device.alias).check(&tunnel.url) {
        return Ok(ExecOutput::config_error(&IdentityError(sanitize_text(&e.0, secrets))));
    }

    let names = ["health", "get_config", "list_directory", "read_file", "start_process"];
    let mut samples: [Vec<f64>; 5] = Default::default();
    let mut stats = PayloadStats::default();
    let mut dir_path = spec.sample_path.unwrap_or("").to_string();
    let mut file_path = String::new();

    let iterations = spec.iterations.max(1);
    for _ in 0..iterations {
        let (health, ms) =
            request_health(pool, cfg, &device, &mut tunnel, secrets, connect.max(read))?;
        if let Ok(Answer { resp, body: Some(pay), .. }) = health {
            let yes = |k: &str| pay.get(k) == Some(&Value::Bool(true));
            if resp.status == 200 && yes("ok") && yes("mcpReady") {
                samples[0].push(ms);
            }
        }

        let steps = ["get_config", "list_directory", "start_process", "read_file"];
        for tool in steps {
            let dir = if dir_path.is_empty() { "." } else { dir_path.as_str() };
            let args = match tool {
                "list_directory" => json!({ "path": dir }),
                "start_process" => json!({ "command": "python --version", "timeout_ms": 10000 }),
                "read_file" if file_path.is_empty() => continue,
                "read_file" => json!({ "path": file_path, "length": 10 }),
                _ => json!({}),
            };
            let args = args.as_object().cloned().unwrap_or_default();
            let res = call_primary(
                pool, cfg, &mut tunnel, secrets, &device, tool, &args, connect, read,
            )?;
            stats.add(&res);
            let Some(result) = res.good_result() else {
                continue;
            };
            if tool == "list_directory" && file_path.is_empty() {
                file_path = extract_first_file_from_listing(dir, &extract_content_text(result));
            }
            if tool == "get_config" && dir_path.is_empty() {
                dir_path = extract_allowed_dir_from_config(result);
            }
            if let Some(i) = names.iter().position(|n| *n == tool) {
                samples[i].push(res.elapsed_ms);
            }
        }
    }

    if samples.iter().all(|s| s.is_empty()) {
        return Ok(ExecOutput::err_out(
            EXIT_TRANSPORT_ERROR,
            "Benchmark failed: no successful samples collected\n",
        ));
    }

    // `list_processes` is read-only and returns tens of kilobytes of text on any real machine.
    let probe = call_primary(
        pool,
        cfg,
        &mut tunnel,
        secrets,
        &device,
        "list_processes",
        &Map::new(),
        connect,
        read,
    )?;
    stats.add(&probe);
    let compression_probe = json!({
        "tool": "list_processes",
        "ok": probe.good_result().is_some(),
        "encoding": if probe.gzipped { "gzip" } else { "identity" },
        "wire_bytes": probe.wire_bytes,
        "uncompressed_bytes": probe.body_bytes,
        "compression_ratio": ratio(probe.body_bytes, probe.wire_bytes),
        "elapsed_ms": probe.elapsed_ms,
    });

    let mut metrics = Map::new();
    let mut skipped = Vec::new();
    for (name, s) in names.iter().zip(&samples) {
        if s.is_empty() {
            skipped.push(json!(name));
        } else {
            metrics.insert(name.to_string(), summarize_samples(s));
        }
    }
    let dir = if dir_path.is_empty() { "." } else { dir_path.as_str() };
    let report = json!({
        "alias": device.alias,
        "computer": device.name,
        "transport": tunnel.transport(),
        "tunnel_masked": mask_url(&tunnel.url),
        "engine": "rust-dkmt-router",
        "iterations": iterations,
        "sample_dir": dir,
        "metrics": metrics,
        "skipped_metrics": skipped,
        "payload": {
            "responses": stats.responses,
            "gzip_responses": stats.gzipped,
            "wire_bytes": stats.wire,
            "uncompressed_bytes": stats.raw,
            "compression_ratio": ratio(stats.raw, stats.wire),
        },
        "compression_probe": compression_probe,
    });
    if spec.as_json {
        return Ok(ExecOutput::json(EXIT_OK, &report));
    }

    let mut out = format!(
        "DevTunnel Benchmark (Rust) - {} ({}) [{} iterations, {}]\n",
        device.alias,
        device.name,
        iterations,
        tunnel.transport()
    );
    for (name, s) in &metrics {
        let v = |k: &str| s[k].as_f64().unwrap_or(0.0);
        out.push_str(&format!(
            "  {:<16} median={:>7.2} ms | min={:>7.2} ms | max={:>7.2} ms\n",
            name,
            v("median_ms"),
            v("min_ms"),
            v("max_ms"),
        ));
    }
    out.push_str(&format!(
        "  compression      {} bytes -> {} bytes on the wire ({}x)\n",
        probe.body_bytes,
        probe.wire_bytes,
        round2(probe.body_bytes as f64 / probe.wire_bytes.max(1) as f64)
    ));
    Ok(ExecOutput::ok_out(out))
}

fn extract_allowed_dir_from_config(result: &Value) -> String {
    let text = extract_content_text(result);
    let Some(idx) = text.find('{') else {
        return String::new();
    };
    let mut docs = serde_json::Deserializer::from_str(&text[idx..]).into_iter::<Value>();
    let Some(Ok(parsed)) = docs.next() else {
        return String::new();
    };
    parsed
        .get("allowedDirectories")
        .and_then(|v| v.as_array())
        .and_then(|dirs| {
            dirs.iter()
                .filter_map(|d| d.as_str())
                .map(|s| s.trim())
                .find(|s| !s.is_empty())
        })
        .unwrap_or("")
        .to_string()
}

fn extract_first_file_from_listing(dir_path: &str, listing: &str) -> String {
    let Some(rel) = listing
        .lines()
        .filter_map(|l| l.trim().strip_prefix("[FILE]"))
        .map(|r| r.trim())
        .find(|r| !r.is_empty())
    else {
        return String::new();
    };
    if dir_path.contains('\\') || dir_path.as_bytes().get(1) == Some(&b':') {
        return format!(
            "{}\\{}",
            dir_path.trim_end_matches(&['\\', '/'][..]),
            rel.trim_start_matches(&['\\', '/'][..]).replace('/', "\\")
        );
    }
    format!("{}/{}", dir_path.trim_end_matches('/'), rel.trim_start_matches('/'))
}

fn summarize_samples(samples: &[f64]) -> Value {
    let mut sorted = samples.to_vec();
    sorted.sort_by(f64::total_cmp);
    let mid = sorted.len() / 2;
    let median = if sorted.len() % 2 == 1 {
        sorted[mid]
    } else {
        (sorted[mid - 1] + sorted[mid]) / 2.0
    };
    json!({
        "min_ms": round2(sorted[0]),
        "median_ms": round2(median),
        "mean_ms": round2(sorted.iter().sum::<f64>() / sorted.len() as f64),
        "max_ms": round2(sorted[sorted.len() - 1]),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn timeout_formula() {
        assert_eq!(effective_timeout(10.0, Some(&json!({"timeout_ms": 40000}))), 55.0);
        assert_eq!(effective_timeout(65.0, Some(&json!({"timeout_ms": 1000}))), 65.0);
        assert_eq!(effective_timeout(1.0, None), 1.0);
        assert!(secs(f64::NAN) >= Duration::from_millis(100));
        assert!(secs(f64::INFINITY) <= Duration::from_secs(604_800));
    }

    #[test]
    fn executed_false_forms() {
        let f = |v: Value| parse_executed_false(Some(&v));
        assert_eq!(f(json!({"executed": false, "error": "x"})), (true, "x".into()));
        let nested = json!({"error": {"message": "m", "data": {"executed": false}}});
        assert_eq!(f(nested), (true, "m".into()));
        assert!(!f(json!({"executed": true})).0);
        assert!(!parse_executed_false(None).0);
    }
}
