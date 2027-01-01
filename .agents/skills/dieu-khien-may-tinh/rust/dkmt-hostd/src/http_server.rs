//! Loopback HTTP front of the bridge: Host/Origin/secret guards, negotiated gzip in both
//! directions, bounded connections and header deadlines.

use crate::basics::{computer_names_match, has_control_chars, is_loopback_host, EnvCtx, VERSION};
use crate::bridge::{DesktopCommanderBridge, HEALTH_RECOVERY_WAIT_MS};
use crate::fileguard::{refusal, Backup, Drain, FileGuard, Ticket, Timing};
use crate::gzip::{
    accepts_gzip, compress_if_worth, gunzip_limited, parse_content_encoding, ContentCoding,
    GunzipError,
};
use crate::netroute::{port_proof, usable_secret, CHALLENGE_HEADER, PROOF_HEADER};
use crate::sha256::timing_safe_equal_secret;
use serde_json::{json, Value};
use std::collections::HashMap;
use std::io::{self, BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex, MutexGuard, PoisonError};
use std::thread;
use std::time::{Duration, Instant};

const MAX_HEADER_BYTES: usize = 64 * 1024;
const MAX_CONNECTIONS: usize = 64;
/// Extra connections that are read just far enough to be told "busy"; beyond them, just closed.
const MAX_BUSY_REPLIES: usize = 16;
pub const DRAIN_LIMIT: Duration = Duration::from_secs(30);
const HEADER_TIMEOUT: Duration = Duration::from_secs(10);
const BODY_TIMEOUT: Duration = Duration::from_secs(120);
const KEEP_ALIVE_IDLE: Duration = Duration::from_secs(65);
/// How long a refused request may still send its body. Below `LEAVE_LIMIT`, which the end of this process allows.
const REFUSED_BODY_LIMIT: Duration = Duration::from_secs(1);
/// How long the end of this process waits for open connections to get their last answer.
pub const LEAVE_LIMIT: Duration = Duration::from_secs(2);

#[derive(Clone, Default)]
pub struct BridgeServerConfig {
    pub port: u16,
    pub secret: String,
    pub allow_no_secret: bool,
    pub max_body_bytes: usize,
    /// Extra exact hostnames of a TLS reverse proxy in front of this server, lower case.
    pub allowed_hosts: Vec<String>,
    pub compression: bool,
    pub min_bytes: usize,
}

fn is_allowed_host_header(host_hdr: Option<&str>, extra: &[String]) -> bool {
    let Some(raw) = host_hdr else {
        return true;
    };
    let host = raw.trim().to_ascii_lowercase();
    let is_port = |p: &str| !p.is_empty() && p.bytes().all(|b| b.is_ascii_digit());
    let name = if let Some(rest) = host.strip_prefix('[') {
        let Some((inner, after)) = rest.split_once(']') else {
            return false;
        };
        if !after.is_empty() && !after.strip_prefix(':').is_some_and(is_port) {
            return false;
        }
        inner
    } else {
        match host.rsplit_once(':') {
            Some((h, p)) if !h.contains(':') && is_port(p) => h,
            Some(_) => return false,
            None => host.as_str(),
        }
    };
    if is_loopback_host(name) || extra.iter().any(|h| h == name) {
        return !name.is_empty();
    }
    name.strip_suffix(".devtunnels.ms").is_some_and(|prefix| {
        prefix.split('.').all(|seg| {
            !seg.is_empty() && seg.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-')
        })
    })
}

fn is_json_content_type(ct: Option<&str>) -> bool {
    ct.and_then(|c| c.split(';').next())
        .is_some_and(|m| m.trim().eq_ignore_ascii_case("application/json"))
}

fn reason(status: u16) -> &'static str {
    match status {
        200 => "OK",
        202 => "Accepted",
        400 => "Bad Request",
        401 => "Unauthorized",
        403 => "Forbidden",
        404 => "Not Found",
        409 => "Conflict",
        413 => "Payload Too Large",
        415 => "Unsupported Media Type",
        503 => "Service Unavailable",
        _ => "Error",
    }
}

/// How to answer the current request.
struct Reply<'a> {
    hostname: &'a str,
    /// `Some(min_bytes)` when the client accepts gzip and compression is on.
    gzip_from: Option<usize>,
    advertise_gzip: bool,
    close: bool,
    /// Answer to the challenge of a caller on this machine, see `prove`.
    proof: Option<String>,
}

impl Reply<'_> {
    fn write(&self, stream: &mut TcpStream, status: u16, body: Option<&Value>) -> io::Result<()> {
        let payload = body.map(|v| serde_json::to_vec(v).unwrap_or_default());
        let packed = payload
            .as_deref()
            .zip(self.gzip_from)
            .and_then(|(p, min)| compress_if_worth(p, min));
        let encoded = packed.is_some();
        let bytes = packed.or(payload).unwrap_or_default();

        let mut out = format!("HTTP/1.1 {} {}\r\n", status, reason(status));
        if body.is_some() {
            out.push_str("Content-Type: application/json; charset=utf-8\r\nCache-Control: no-store\r\n");
        }
        if encoded {
            out.push_str("Content-Encoding: gzip\r\n");
        }
        if self.advertise_gzip {
            // RFC 7694: tells the client that compressed request bodies are welcome.
            out.push_str("Accept-Encoding: gzip\r\nVary: Accept-Encoding\r\n");
        }
        if let Some(proof) = &self.proof {
            out.push_str(&format!("{}: {}\r\n", PROOF_HEADER, proof));
        }
        out.push_str(&format!(
            "Content-Length: {}\r\nX-DKMT-Actual-Computer: {}\r\nConnection: {}\r\n\r\n",
            bytes.len(),
            self.hostname,
            if self.close { "close" } else { "keep-alive" }
        ));
        let mut out = out.into_bytes();
        if bytes.len() <= 256 * 1024 {
            out.extend_from_slice(&bytes);
            stream.write_all(&out)?;
        } else {
            stream.write_all(&out)?;
            stream.write_all(&bytes)?;
        }
        stream.flush()
    }

    /// Refuse a request that certainly did not run anything.
    fn refuse(&self, stream: &mut TcpStream, status: u16, code: i64, message: &str) {
        let body = json!({
            "jsonrpc": "2.0",
            "id": Value::Null,
            "ok": false,
            "executed": false,
            "error": { "code": code, "message": message, "data": { "executed": false } }
        });
        let _ = self.write(stream, status, Some(&body));
    }

    fn refuse_plain(&self, stream: &mut TcpStream, status: u16, message: &str) {
        let body = json!({ "ok": false, "executed": false, "error": message });
        let _ = self.write(stream, status, Some(&body));
    }
}

fn arm(reader: &BufReader<TcpStream>, deadline: Instant) -> io::Result<()> {
    let left = deadline.saturating_duration_since(Instant::now());
    if left.is_zero() {
        return Err(io::ErrorKind::TimedOut.into());
    }
    reader.get_ref().set_read_timeout(Some(left))
}

/// One CRLF line, re-arming the timeout before every read so a trickle cannot extend it.
fn read_line(
    reader: &mut BufReader<TcpStream>,
    deadline: Instant,
    max: usize,
) -> io::Result<String> {
    let mut line = Vec::new();
    loop {
        if reader.buffer().is_empty() {
            arm(reader, deadline)?;
        }
        let avail = reader.fill_buf()?;
        if avail.is_empty() {
            return Err(io::ErrorKind::UnexpectedEof.into());
        }
        let nl = avail.iter().position(|&b| b == b'\n');
        let take = nl.map_or(avail.len(), |i| i + 1);
        line.extend_from_slice(&avail[..take]);
        reader.consume(take);
        if line.len() > max {
            return Err(io::ErrorKind::InvalidData.into());
        }
        if nl.is_some() {
            let text = String::from_utf8_lossy(&line);
            return Ok(text.trim_end_matches(['\r', '\n']).to_string());
        }
    }
}

fn read_full(reader: &mut BufReader<TcpStream>, mut buf: &mut [u8], deadline: Instant) -> io::Result<()> {
    while !buf.is_empty() {
        if reader.buffer().is_empty() {
            arm(reader, deadline)?;
        }
        match reader.read(buf)? {
            0 => return Err(io::ErrorKind::UnexpectedEof.into()),
            n => buf = &mut buf[n..],
        }
    }
    Ok(())
}

enum BodyError {
    TooLarge,
    Io,
    BadGzip,
    Unsupported,
}

impl From<io::Error> for BodyError {
    fn from(_: io::Error) -> Self {
        BodyError::Io
    }
}

/// Request body after decoding. `max` limits both the bytes on the wire and the inflated size.
fn read_request_body(
    reader: &mut BufReader<TcpStream>,
    headers: &HashMap<String, String>,
    max: usize,
) -> Result<Vec<u8>, BodyError> {
    let coding = parse_content_encoding(headers.get("content-encoding").map(|s| s.as_str()));
    if coding == ContentCoding::Unsupported {
        return Err(BodyError::Unsupported);
    }
    let deadline = Instant::now() + BODY_TIMEOUT;
    let is_chunked = headers
        .get("transfer-encoding")
        .is_some_and(|v| v.to_ascii_lowercase().contains("chunked"));
    let raw = if is_chunked {
        let mut out = Vec::new();
        loop {
            let line = read_line(reader, deadline, 1024)?;
            let hex = line.split(';').next().unwrap_or("").trim();
            let size = usize::from_str_radix(hex, 16).map_err(|_| BodyError::Io)?;
            if size == 0 {
                while !read_line(reader, deadline, MAX_HEADER_BYTES)?.is_empty() {}
                break out;
            }
            if size > max - out.len() {
                return Err(BodyError::TooLarge);
            }
            let start = out.len();
            out.resize(start + size, 0);
            read_full(reader, &mut out[start..], deadline)?;
            read_full(reader, &mut [0u8; 2], deadline)?;
        }
    } else {
        let len = match headers.get("content-length") {
            Some(v) => v.trim().parse::<usize>().map_err(|_| BodyError::Io)?,
            None => 0,
        };
        if len > max {
            return Err(BodyError::TooLarge);
        }
        let mut buf = vec![0u8; len];
        read_full(reader, &mut buf, deadline)?;
        buf
    };
    if coding == ContentCoding::Identity {
        return Ok(raw);
    }
    gunzip_limited(&raw, max).map_err(|e| match e {
        GunzipError::TooLarge => BodyError::TooLarge,
        GunzipError::Corrupt => BodyError::BadGzip,
    })
}

/// Swallow a little of an oversized upload, so the client can read the 413 before the reset.
fn drain_briefly(reader: &mut BufReader<TcpStream>) {
    let mut sink = vec![0u8; 64 * 1024];
    let deadline = Instant::now() + Duration::from_millis(400);
    while arm(reader, deadline).is_ok() {
        match reader.read(&mut sink) {
            Ok(0) | Err(_) => break,
            Ok(_) => continue,
        }
    }
}

/// Why a request is refused before its body is read: status and message.
fn early_refusal(head: &RequestHead, cfg: &BridgeServerConfig) -> Option<(u16, &'static str)> {
    let header = |k: &str| head.headers.get(k).map(|s| s.as_str());
    if !is_allowed_host_header(header("host"), &cfg.allowed_hosts) {
        return Some((403, "Forbidden host header"));
    }
    if head.headers.contains_key("origin") {
        return Some((403, "Cross-origin requests are forbidden"));
    }
    if !cfg.secret.is_empty() && !timing_safe_equal_secret(header("x-dkmt-secret").unwrap_or(""), &cfg.secret) {
        return Some((401, "Unauthorized"));
    }
    match (head.method.as_str(), head.path.as_str()) {
        ("POST", "/mcp") if !is_json_content_type(header("content-type")) => {
            Some((415, "Unsupported Media Type: Content-Type must be application/json"))
        }
        ("GET", "/health") | ("POST", "/mcp" | "/shutdown") => None,
        _ => Some((404, "Not found")),
    }
}

/// How many bytes of a refused body to wait for. Without a usable length the client ends it.
fn refused_body_len(transfer_encoding: Option<&String>, content_length: Option<&String>, max: usize) -> usize {
    match (transfer_encoding, content_length) {
        (Some(_), _) => max,
        (None, Some(n)) => n.parse().map_or(max, |n: usize| n.min(max)),
        (None, None) => 0,
    }
}

/// Drop `left` bytes that follow an answer: a client that still sends after the close gets an error, and may lose
/// the answer with it. Ends early with the client, or after `REFUSED_BODY_LIMIT`.
fn drain_refused(reader: &mut BufReader<TcpStream>, left: usize) {
    let deadline = Instant::now() + REFUSED_BODY_LIMIT;
    let mut rest = reader.take(left as u64);
    let mut sink = [0u8; 16 * 1024];
    while rest.limit() > 0 && arm(rest.get_ref(), deadline).is_ok() && matches!(rest.read(&mut sink), Ok(1..)) {}
}

fn rpc_error(id: Value, code: i64, message: String, data: Value) -> Value {
    let mut err = json!({ "code": code, "message": message });
    if !data.is_null() {
        err["data"] = data;
    }
    json!({ "jsonrpc": "2.0", "id": id, "error": err })
}

fn handle_rpc_message(
    mut msg: Value,
    headers: &HashMap<String, String>,
    bridge: &Arc<DesktopCommanderBridge>,
    guard: &FileGuard,
    tickets: &mut Vec<Ticket>,
) -> Option<Value> {
    let invalid = |id| Some(rpc_error(id, -32600, "Invalid Request".to_string(), Value::Null));
    let Some(obj) = msg.as_object_mut() else {
        return invalid(Value::Null);
    };
    // A message without id is a notification and gets no answer.
    let id = obj.remove("id")?;
    let version_ok = obj.get("jsonrpc").and_then(|v| v.as_str()) == Some("2.0");
    let method = match obj.get("method").and_then(|v| v.as_str()) {
        Some(m) if version_ok => m.to_string(),
        _ => return invalid(id),
    };
    let reply = |id: Value, result: Value| Some(json!({ "jsonrpc": "2.0", "id": id, "result": result }));

    match method.as_str() {
        "ping" => reply(id, json!({})),
        "initialize" | "tools/list" => match bridge.ensure_ready() {
            Ok(()) if method == "initialize" => reply(id, bridge.build_initialize_result()),
            Ok(()) => reply(id, json!({ "tools": bridge.get_tools() })),
            Err(e) => Some(rpc_error(
                id,
                -32603,
                format!("Bridge not ready: {}", bridge.sanitize(&e.message)),
                json!({ "executed": false, "stage": "bridge_init" }),
            )),
        },
        "tools/call" => {
            let mut params = obj.remove("params").unwrap_or(Value::Null);
            let tool = params.get("name").and_then(|v| v.as_str()).unwrap_or("").to_string();
            if tool.is_empty() {
                let msg = "Invalid params: missing tool name".to_string();
                return Some(rpc_error(id, -32602, msg, Value::Null));
            }
            let args = match params.get_mut("arguments").map(Value::take) {
                Some(Value::Object(m)) => m,
                _ => Default::default(),
            };

            let actual = &bridge.hostname;
            let from_header = headers.get("x-dkmt-expected-computer").map(|s| s.as_str());
            let from_args = args.get("_expectedComputer").and_then(|v| v.as_str());
            for expected in [from_header, from_args].into_iter().flatten() {
                let expected = expected.trim();
                if !expected.is_empty() && !computer_names_match(expected, actual) {
                    return Some(rpc_error(
                        id,
                        -32003,
                        format!("Wrong PC: expected {}, actual {}", expected, actual),
                        json!({
                            "code": "WRONG_PC",
                            "actualPc": actual,
                            "expectedPc": expected,
                            "executed": false
                        }),
                    ));
                }
            }

            let Some(ticket) = guard.gate.enter(&tool) else {
                let why = "máy đích đang dừng hoặc khởi động lại Desktop Commander; thử lại sau vài giây";
                return reply(id, refusal("DRAINING", why)["result"].take());
            };
            tickets.push(ticket);
            if tool == "list_devices" {
                let _ = bridge.wait_for_ready_with_timeout(HEALTH_RECOVERY_WAIT_MS);
                return reply(id, bridge.build_list_devices_result());
            }
            match guard.call(&tool, args) {
                Ok((mut downstream, found)) => {
                    if let Some(err) = downstream.get_mut("error") {
                        return Some(json!({ "jsonrpc": "2.0", "id": id, "error": err.take() }));
                    }
                    // Moved, not cloned: results can be many megabytes.
                    let mut result = downstream
                        .get_mut("result")
                        .map(Value::take)
                        .unwrap_or_else(|| json!({}));
                    if let Some(map) = result.as_object_mut() {
                        let mut meta = map.remove("_dkmt").filter(Value::is_object).unwrap_or_else(|| json!({}));
                        if let (Some(m), Value::Object(own)) = (meta.as_object_mut(), bridge.build_meta()) {
                            m.extend(own);
                            m.extend(found);
                        }
                        map.insert("_dkmt".to_string(), meta);
                    }
                    let mut out = json!({ "jsonrpc": "2.0", "id": id });
                    out["result"] = result;
                    Some(out)
                }
                Err(e) => Some(rpc_error(
                    id,
                    -32603,
                    format!("Tool bridge error: {}", bridge.sanitize(&e.message)),
                    json!({ "executed": e.executed.to_json(), "stage": e.stage }),
                )),
            }
        }
        other => Some(rpc_error(
            id,
            -32601,
            format!("Method not found: {}", other),
            Value::Null,
        )),
    }
}

fn health_payload(bridge: &Arc<DesktopCommanderBridge>, started_at: Instant) -> Value {
    // Returns at once while the child runs, even a silent one.
    let _ = bridge.wait_for_ready_with_timeout(HEALTH_RECOVERY_WAIT_MS);
    let (ready, dc_version, tools, last_error) = bridge.health_snapshot();
    let mut payload = json!({
        "ok": true,
        "pc": bridge.hostname,
        "transport": bridge.transport,
        "mcpReady": ready,
        "dcVersion": dc_version,
        "toolsCount": tools,
        "uptimeSec": started_at.elapsed().as_secs(),
        "engine": "rust-dkmt-hostd",
        "hostVersion": VERSION,
    });
    if !ready && !last_error.is_empty() {
        payload["lastError"] = Value::String(last_error);
    }
    payload
}

struct RequestHead {
    method: String,
    path: String,
    headers: HashMap<String, String>,
}

/// Wait for the next request without taking any of it. `false` once this process is leaving.
fn another_request(reader: &BufReader<TcpStream>, leaving: &AtomicBool) -> bool {
    let until = Instant::now() + KEEP_ALIVE_IDLE;
    let _ = reader.get_ref().set_read_timeout(Some(Duration::from_millis(250)));
    while reader.buffer().is_empty() {
        if leaving.load(Ordering::SeqCst) || Instant::now() >= until {
            return false;
        }
        match reader.get_ref().peek(&mut [0]) {
            Ok(n) => return n > 0,
            Err(e) if matches!(e.kind(), io::ErrorKind::WouldBlock | io::ErrorKind::TimedOut) => {}
            Err(_) => return false,
        }
    }
    true
}

/// `None` closes the connection: slow or malformed header.
fn read_head(reader: &mut BufReader<TcpStream>) -> Option<RequestHead> {
    let _ = reader.get_ref().set_read_timeout(Some(HEADER_TIMEOUT));
    if reader.fill_buf().ok()?.is_empty() {
        return None;
    }
    let deadline = Instant::now() + HEADER_TIMEOUT;
    let mut line = read_line(reader, deadline, MAX_HEADER_BYTES).ok()?;
    if line.is_empty() {
        line = read_line(reader, deadline, MAX_HEADER_BYTES).ok()?;
    }
    let mut parts = line.split_whitespace();
    let method = parts.next()?.to_ascii_uppercase();
    let path = parts.next()?.split('?').next().unwrap_or("/").to_string();
    let mut headers = HashMap::new();
    let mut total = line.len();
    loop {
        let line = read_line(reader, deadline, MAX_HEADER_BYTES).ok()?;
        if line.is_empty() {
            break;
        }
        total += line.len();
        if total > MAX_HEADER_BYTES {
            return None;
        }
        if let Some((k, v)) = line.split_once(':') {
            headers.insert(k.trim().to_ascii_lowercase(), v.trim().to_string());
        }
    }
    Some(RequestHead {
        method,
        path,
        headers,
    })
}

/// Shows a caller on this machine that this program knows the secret, before the caller sends it. Not for
/// other callers, and not with an unusable secret.
fn prove(head: &RequestHead, cfg: &BridgeServerConfig, pc: &str) -> Option<String> {
    let challenge = head.headers.get(&CHALLENGE_HEADER.to_ascii_lowercase())?;
    let ok = challenge.len() == 64
        && challenge.bytes().all(|b| b.is_ascii_hexdigit())
        && usable_secret(&cfg.secret)
        && head.headers.get("host") == Some(&format!("127.0.0.1:{}", cfg.port));
    ok.then(|| port_proof(&cfg.secret, cfg.port, challenge, pc))
}

/// Finish what runs, then end this process. Any reason not to reopens the gate before the answer.
fn shut_down(guard: &FileGuard, bridge: &DesktopCommanderBridge, cfg: &BridgeServerConfig) -> Result<Drain, (u16, Value)> {
    let no = |status: u16, reason: &str, more: Value| {
        Err((status, json!({ "ok": false, "error": reason, "running": more })))
    };
    if cfg.secret.is_empty() {
        return no(403, "Shutdown needs a server secret", Value::Null);
    }
    let Some(drain) = guard.gate.begin_drain() else {
        return no(409, "Already draining", Value::Null);
    };
    if let Err(tools) = drain.seal(DRAIN_LIMIT) {
        return no(409, "Commands still running", json!(tools));
    }
    match bridge.list_sessions(Duration::from_secs(5)) {
        Ok(open) if open.is_empty() => Ok(drain),
        Ok(open) => no(409, "Terminal sessions still open", json!(open)),
        Err(e) => no(409, "Cannot tell whether terminal sessions are open", json!([e])),
    }
}

fn handle_http_connection(
    stream: TcpStream,
    cfg: &BridgeServerConfig,
    bridge: &Arc<DesktopCommanderBridge>,
    guard: &FileGuard,
    slot: &Slot,
    started_at: Instant,
) {
    let _ = stream.set_nodelay(true);
    let _ = stream.set_write_timeout(Some(Duration::from_secs(30)));
    let mut reader = BufReader::with_capacity(64 * 1024, stream);

    while let Some(head) = read_head(&mut reader) {
        let header = |k: &str| head.headers.get(k).map(|s| s.as_str());
        let wants_close = header("connection").is_some_and(|v| v.to_ascii_lowercase().contains("close"));
        let wants_gzip = cfg.compression && accepts_gzip(header("accept-encoding"));
        let mut reply = Reply {
            hostname: &bridge.hostname,
            gzip_from: wants_gzip.then_some(cfg.min_bytes),
            advertise_gzip: cfg.compression,
            // A refusal may leave some of the body unread, so it always closes.
            close: true,
            proof: prove(&head, cfg, &bridge.hostname),
        };

        if let Some((status, why)) = early_refusal(&head, cfg) {
            match status {
                415 => reply.refuse(reader.get_mut(), status, -32600, why),
                _ => reply.refuse_plain(reader.get_mut(), status, why),
            }
            let (coding, length) = (head.headers.get("transfer-encoding"), head.headers.get("content-length"));
            return drain_refused(&mut reader, refused_body_len(coding, length, cfg.max_body_bytes));
        }

        let route = (head.method.as_str(), head.path.as_str());
        let sent = match route {
            ("GET", "/health") => {
                reply.close = wants_close;
                let payload = health_payload(bridge, started_at);
                reply.write(reader.get_mut(), 200, Some(&payload))
            }
            ("POST", "/mcp") => {
                let raw = match read_request_body(&mut reader, &head.headers, cfg.max_body_bytes) {
                    Ok(b) => b,
                    Err(e) => {
                        let (status, why) = match e {
                            BodyError::TooLarge => (413, "Request body too large"),
                            BodyError::Io => (400, "Failed to read request body"),
                            BodyError::BadGzip => (400, "Invalid gzip request body"),
                            BodyError::Unsupported => (415, "Unsupported Content-Encoding"),
                        };
                        reply.refuse(reader.get_mut(), status, -32600, why);
                        return drain_briefly(&mut reader);
                    }
                };
                reply.close = wants_close;
                answer_rpc(raw, &head.headers, bridge, guard, &reply, reader.get_mut())
            }
            // Before the gate closes: closing with unread input would lose the answer.
            ("POST", "/shutdown") if read_request_body(&mut reader, &head.headers, cfg.max_body_bytes).is_err() => {
                reply.refuse_plain(reader.get_mut(), 400, "Bad request body");
                return drain_briefly(&mut reader);
            }
            ("POST", "/shutdown") => match shut_down(guard, bridge, cfg) {
                Ok(_sealed) => {
                    let _ = reply.write(reader.get_mut(), 200, Some(&json!({ "ok": true, "exiting": true })));
                    drop(reader);
                    bridge.close();
                    slot.0.leave();
                }
                Err((status, body)) => {
                    let _ = reply.write(reader.get_mut(), status, Some(&body));
                    return;
                }
            },
            _ => return, // Refused above.
        };
        if sent.is_err() || wants_close || !another_request(&reader, &slot.0.leaving) {
            return;
        }
    }
}

fn answer_rpc(
    raw: Vec<u8>,
    headers: &HashMap<String, String>,
    bridge: &Arc<DesktopCommanderBridge>,
    guard: &FileGuard,
    reply: &Reply,
    stream: &mut TcpStream,
) -> io::Result<()> {
    // Dropped after the answer is written: a drain also waits for that.
    let mut tickets = Vec::new();
    let parsed = serde_json::from_slice::<Value>(&raw);
    drop(raw);
    match parsed {
        Err(_) => {
            reply.refuse(stream, 400, -32700, "Parse error");
            Ok(())
        }
        Ok(Value::Array(items)) if items.is_empty() => {
            reply.refuse(stream, 400, -32600, "Invalid Request");
            Ok(())
        }
        Ok(Value::Array(items)) => {
            let answers: Vec<Value> = items
                .into_iter()
                .filter_map(|m| handle_rpc_message(m, headers, bridge, guard, &mut tickets))
                .collect();
            if answers.is_empty() {
                return reply.write(stream, 202, None);
            }
            reply.write(stream, 200, Some(&Value::Array(answers)))
        }
        Ok(msg) => match handle_rpc_message(msg, headers, bridge, guard, &mut tickets) {
            Some(answer) => reply.write(stream, 200, Some(&answer)),
            None => reply.write(stream, 202, None),
        },
    }
}

/// Closing with unread input makes the OS discard our answer, and a client that never sees
/// `executed: false` must assume its tool may have run. So read the request first.
fn refuse_busy(stream: TcpStream, hostname: &str) {
    let _ = stream.set_write_timeout(Some(Duration::from_secs(1)));
    let mut reader = BufReader::new(stream);
    let _ = read_line(&mut reader, Instant::now() + Duration::from_secs(1), MAX_HEADER_BYTES);
    let busy = Reply {
        hostname,
        gzip_from: None,
        advertise_gzip: false,
        close: true,
        proof: None,
    };
    busy.refuse_plain(reader.get_mut(), 503, "Too many connections");
    drain_briefly(&mut reader);
}

/// A process that ends with an open socket resets it, and Windows then throws away whatever the
/// client has not read yet. So every thread closes its own connection before the process ends.
#[derive(Default)]
struct Connections {
    open: Mutex<usize>,
    leaving: AtomicBool,
}

impl Connections {
    fn count(&self) -> MutexGuard<'_, usize> {
        self.open.lock().unwrap_or_else(PoisonError::into_inner)
    }

    /// End this process once only the caller's connection is left, which it has closed already.
    fn leave(&self) -> ! {
        self.leaving.store(true, Ordering::SeqCst);
        let deadline = Instant::now() + LEAVE_LIMIT;
        loop {
            // Held until the end, so that no new connection gets an answer that would be lost.
            let open = self.count();
            if *open <= 1 || Instant::now() >= deadline {
                std::process::exit(0);
            }
            drop(open);
            thread::sleep(Duration::from_millis(10));
        }
    }
}

/// Releases its connection when the handler thread ends, even by panic.
struct Slot(Arc<Connections>);

impl Drop for Slot {
    fn drop(&mut self) {
        *self.0.count() -= 1;
    }
}

pub fn run_bridge_http_server(
    cfg: BridgeServerConfig,
    bridge: Arc<DesktopCommanderBridge>,
) -> Result<(), String> {
    let listener = TcpListener::bind(("127.0.0.1", cfg.port))
        .map_err(|e| format!("Failed binding 127.0.0.1:{}: {}", cfg.port, e))?;
    serve_bridge(listener, cfg, bridge)
}

/// Same server on a port the caller already holds.
pub fn serve_bridge(
    listener: TcpListener,
    cfg: BridgeServerConfig,
    bridge: Arc<DesktopCommanderBridge>,
) -> Result<(), String> {
    if has_control_chars(&cfg.secret) {
        return Err("Control character forbidden in secret".to_string());
    }
    if cfg.secret.is_empty() && !cfg.allow_no_secret {
        return Err(
            "Missing local secret: provide --secret / DKMT_LOCAL_SECRET (or pass --allow-no-secret explicitly)"
                .to_string(),
        );
    }

    let actual_port = listener.local_addr().map(|a| a.port()).unwrap_or(cfg.port);
    let started_at = Instant::now();

    let guard = FileGuard::new(Arc::clone(&bridge), Backup::new(&EnvCtx::current()), Timing::default());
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
        json!({
            "ok": true,
            "event": "listening",
            "host": "127.0.0.1",
            "port": actual_port,
            "pc": bridge.hostname,
            "transport": bridge.transport,
            "engine": "rust-dkmt-hostd"
        })
    );

    let cfg = Arc::new(BridgeServerConfig { port: actual_port, ..cfg });
    let open = Arc::new(Connections::default());
    for stream in listener.incoming().flatten() {
        let others = {
            let mut n = open.count();
            *n += 1;
            *n - 1
        };
        let slot = Slot(Arc::clone(&open));
        if others >= MAX_CONNECTIONS + MAX_BUSY_REPLIES {
            continue;
        }
        let (cfg, bridge, guard) = (Arc::clone(&cfg), Arc::clone(&bridge), Arc::clone(&guard));
        thread::spawn(move || {
            let slot = slot;
            if others >= MAX_CONNECTIONS {
                refuse_busy(stream, &bridge.hostname);
            } else {
                handle_http_connection(stream, &cfg, &bridge, &guard, &slot, started_at);
            }
        });
    }
    bridge.close();
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    /// T6, T7 and T14 as other programs see them.
    #[test]
    fn a_silent_desktop_commander_shows_in_health_and_blocks_shutdown() {
        let f = crate::bridge::fake::Fake::new(crate::bridge::fake::SLOW_MS);
        f.bridge.ensure_ready().unwrap();
        let guard = FileGuard::new(Arc::clone(&f.bridge), Backup::new(&EnvCtx::current()), Timing::default());
        let health = || health_payload(&f.bridge, Instant::now());
        f.mute(true);
        f.beats(3);
        assert_eq!((health()["mcpReady"].clone(), health()["lastError"].clone()), (json!(true), Value::Null));
        f.beats(1);
        let (t0, now) = (Instant::now(), health());
        assert_eq!((now["mcpReady"].clone(), now["ok"].clone()), (json!(false), json!(true)));
        assert!(now["lastError"].as_str().unwrap().contains("45 s") && t0.elapsed() < Duration::from_secs(1));
        let cfg = BridgeServerConfig { secret: "s".into(), ..Default::default() };
        assert_eq!(shut_down(&guard, &f.bridge, &cfg).err().unwrap().0, 409);
        assert!(guard.gate.enter("echo").is_some() && f.bridge.current_gen() == Some(1));
    }

    #[test]
    fn proof_only_for_a_caller_on_this_port() {
        let cfg = BridgeServerConfig { port: 18765, secret: "k".repeat(32), ..Default::default() };
        let (host, good) = ("127.0.0.1:18765", "0a".repeat(32));
        let ask = |cfg: &BridgeServerConfig, host: &str, challenge: &str| {
            let headers = [("host", host), ("x-dkmt-challenge", challenge)].map(|(k, v)| (k.to_string(), v.to_string()));
            prove(&RequestHead { method: "GET".into(), path: "/health".into(), headers: headers.into() }, cfg, "PC-A")
        };
        // Computed with Python.
        let known = "7348b70cd86de61bb7ebf6dc6f7042a07af93e21b04a17c5aecc486725a46b37";
        assert_eq!(ask(&cfg, host, &good).as_deref(), Some(known));
        for (h, c) in [("127.0.0.1:1", good.as_str()), ("x.devtunnels.ms", &good), (host, ""), (host, "zz"), (host, &good[2..])] {
            assert!(ask(&cfg, h, c).is_none(), "{h} {c}");
        }
        for secret in ["k".repeat(31), "é".repeat(32), format!("{} k", "k".repeat(32)), format!("{}\t", "k".repeat(32))] {
            assert!(ask(&BridgeServerConfig { secret, ..cfg.clone() }, host, &good).is_none());
        }
    }

    /// How the client behaves once the host may read a body of `len` bytes.
    #[derive(Clone, Copy, Debug, PartialEq)]
    enum Client {
        /// All of it with the head.
        Together,
        /// Four bytes with the head, then all but one, then the last.
        InParts,
        /// A few bytes, and then it ends its side.
        EndsEarly,
        Silent,
        /// One byte every 50 ms.
        Trickle,
    }
    use Client::*;

    /// What the head says about the body, `max_body_bytes`, and how many bytes the host takes before it closes.
    const BODIES: [(&str, usize, usize); 10] = [
        ("", 100_000, 0),
        ("Content-Length: 0\r\n", 100_000, 0),
        ("Content-Length: 9\r\n", 100_000, 9),
        ("Content-Length: 70000\r\n", 100_000, 70_000),
        ("Content-Length: 100001\r\n", 100_000, 100_000),
        ("Content-Length: 16777217\r\n", 16 << 20, 16 << 20),
        ("Content-Length: ?\r\n", 100_000, 100_000),
        ("Transfer-Encoding: chunked\r\n", 2 << 20, 2 << 20),
        ("Transfer-Encoding: chunked\r\nContent-Length: 0\r\n", 100_000, 100_000),
        ("Transfer-Encoding: gzip\r\nContent-Length: 9\r\n", 100_000, 100_000),
    ];

    /// Each refusal that comes before the body is read: request line, headers, status line, answer. A request that
    /// more than one of them fits gets the first.
    const EARLY: [(&str, &str, &str, &str); 5] = [
        ("POST /mcp", "Host: evil.example\r\nOrigin: https://evil.example\r\nX-DKMT-Secret: wrong", "403 Forbidden", r#"{"ok":false,"executed":false,"error":"Forbidden host header"}"#),
        ("POST /mcp", "Host: @\r\nOrigin: https://evil.example\r\nX-DKMT-Secret: wrong", "403 Forbidden", r#"{"ok":false,"executed":false,"error":"Cross-origin requests are forbidden"}"#),
        ("POST /mcp", "Host: @\r\nX-DKMT-Secret: wrong\r\nContent-Type: text/plain", "401 Unauthorized", r#"{"ok":false,"executed":false,"error":"Unauthorized"}"#),
        (
            "POST /mcp",
            "Host: @\r\nX-DKMT-Secret: 0123456789abcdef0123456789abcdef\r\nContent-Type: text/plain",
            "415 Unsupported Media Type",
            r#"{"jsonrpc":"2.0","id":null,"ok":false,"executed":false,"error":{"code":-32600,"message":"Unsupported Media Type: Content-Type must be application/json","data":{"executed":false}}}"#,
        ),
        ("POST /nowhere", "Host: @\r\nX-DKMT-Secret: 0123456789abcdef0123456789abcdef", "404 Not Found", r#"{"ok":false,"executed":false,"error":"Not found"}"#),
    ];

    /// One refused request, from the connection to the close. `Err` says what was not as it must be.
    fn refused(listener: &TcpListener, host: &(Arc<DesktopCommanderBridge>, Arc<FileGuard>), early: usize, body: usize, close: bool, how: Client) -> Result<(), String> {
        let ((line, header, status, answer), (framing, max, len)) = (EARLY[early], BODIES[body]);
        let (secret, challenge) = ("0123456789abcdef0123456789abcdef", "5".repeat(64));
        // Half of the requests also ask for what may be added to the answer.
        let options = (body % 2 == 1) != close;
        let port = listener.local_addr().unwrap().port();
        let mut client = TcpStream::connect(("127.0.0.1", port)).unwrap();
        let (stream, (bridge, guard)) = (listener.accept().unwrap().0, host.clone());
        thread::spawn(move || {
            let cfg = BridgeServerConfig { secret: secret.into(), max_body_bytes: max, compression: options, port, ..Default::default() };
            let slot = Slot(Arc::new(Connections { open: Mutex::new(1), ..Default::default() }));
            handle_http_connection(stream, &cfg, &bridge, &guard, &slot, Instant::now());
        });
        let mut extra = if options { format!("X-DKMT-Challenge: {challenge}\r\n") } else { String::new() };
        extra += if close { "Connection: close\r\n" } else { "" };
        let request = format!("{line} HTTP/1.1\r\n{header}\r\n{extra}{framing}").replace('@', &format!("127.0.0.1:{port}"));
        let with_head = match how {
            Together => len,
            Silent => 0,
            _ => len.min(4),
        };
        client.set_nodelay(true).unwrap();
        client.set_read_timeout(Some(Duration::from_secs(3))).unwrap();
        client.write_all(request.as_bytes()).unwrap();
        if matches!(how, Silent | Trickle) {
            // A slow head must not use up the time of the body.
            thread::sleep(Duration::from_millis(300));
        }
        let sent = Instant::now();
        client.write_all(&[b"\r\n", &*vec![b'x'; with_head]].concat()).map_err(|e| format!("send: {e}"))?;

        let (mut head, mut byte) = (Vec::new(), [0]);
        while !head.ends_with(b"\r\n\r\n") {
            client.read_exact(&mut byte).map_err(|e| format!("head: {e}"))?;
            head.push(byte[0]);
        }
        let got = serde_json::Deserializer::from_reader(&client).into_iter::<Value>().next();
        let answered = Instant::now();
        let want: Value = serde_json::from_str(answer).unwrap();
        let pc = &host.0.hostname;
        let gzip = if options { "Accept-Encoding: gzip\r\nVary: Accept-Encoding\r\n" } else { "" };
        let proof = if options && early != 0 { format!("X-DKMT-Proof: {}\r\n", port_proof(secret, port, &challenge, pc)) } else { String::new() };
        let want_head = format!(
            "HTTP/1.1 {status}\r\nContent-Type: application/json; charset=utf-8\r\nCache-Control: no-store\r\n{gzip}{proof}\
             Content-Length: {}\r\nX-DKMT-Actual-Computer: {pc}\r\nConnection: close\r\n\r\n",
            want.to_string().len()
        );
        if head != want_head.as_bytes() || !matches!(&got, Some(Ok(v)) if *v == want) {
            return Err(format!("answer: {} {got:?}", String::from_utf8_lossy(&head)));
        }

        // Without the timeout of the socket, which Windows rounds up.
        let still_open = |client: &TcpStream| {
            thread::sleep(Duration::from_millis(100));
            client.set_nonblocking(true).unwrap();
            let got = client.peek(&mut [0]);
            client.set_nonblocking(false).unwrap();
            if matches!(&got, Err(e) if e.kind() == io::ErrorKind::WouldBlock) { Ok(()) } else { Err(format!("not open: {got:?}")) }
        };
        let send = |mut client: &TcpStream, n: usize| client.write_all(&vec![b'x'; n]).map_err(|e| format!("send: {e}"));
        match how {
            InParts if len > 0 => {
                if len > with_head + 1 {
                    still_open(&client)?;
                    send(&client, len - with_head - 1)?;
                }
                still_open(&client)?;
                send(&client, 1)?;
            }
            EndsEarly if len > 0 => {
                still_open(&client)?;
                send(&client, 1)?;
                still_open(&client)?;
                client.shutdown(std::net::Shutdown::Write).map_err(|e| format!("end: {e}"))?;
            }
            Trickle if len > 0 => {
                let client = client.try_clone().unwrap();
                thread::spawn(move || while (&client).write_all(b"x").is_ok() { thread::sleep(Duration::from_millis(50)) });
            }
            _ => {}
        }
        let last = Instant::now();
        let end = client.read(&mut byte);
        let (kept, late, soon) = (sent.elapsed(), answered.elapsed(), last.elapsed());
        let ms = Duration::from_millis;
        let in_time = if len > 0 && matches!(how, Silent | Trickle) { kept >= ms(1000) && late < ms(1200) } else { soon < ms(200) };
        let clean = match &end {
            Ok(n) => *n == 0 && (how == Trickle || matches!(client.take_error(), Ok(None))),
            // A byte after the limit meets a closed socket.
            Err(e) => how == Trickle && matches!(e.kind(), io::ErrorKind::ConnectionReset | io::ErrorKind::ConnectionAborted),
        };
        if in_time && clean { Ok(()) } else { Err(format!("close: {end:?} {kept:?} {late:?} {soon:?}")) }
    }

    /// Every refusal with every body; a busy machine gets three tries.
    fn every_refusal(clients: &[Client]) {
        let f = crate::bridge::fake::Fake::new(1000);
        let guard = FileGuard::new(Arc::clone(&f.bridge), Backup::new(&EnvCtx::current()), Timing::default());
        let host = (Arc::clone(&f.bridge), guard);
        let bad = Mutex::new(Vec::new());
        thread::scope(|s| {
            for n in 0..EARLY.len() * BODIES.len() * 2 {
                let (early, body, close) = (n / 2 / BODIES.len(), n / 2 % BODIES.len(), n % 2 == 1);
                let (host, bad) = (&host, &bad);
                s.spawn(move || {
                    let listener = &TcpListener::bind("127.0.0.1:0").unwrap();
                    // A trickle ends a short body before the limit.
                    for &how in clients.iter().filter(|how| **how != Trickle || BODIES[body].2 != 9) {
                        let once = |_| refused(listener, host, early, body, close, how);
                        if let Err(why) = once(()).or_else(|_| once(())).or_else(|_| once(())) {
                            bad.lock().unwrap().push(format!("C{} {:?} close={close} {how:?}: {why}", early + 1, BODIES[body].0));
                        }
                    }
                });
            }
        });
        let bad = bad.into_inner().unwrap();
        assert!(bad.is_empty(), "{}", bad.join("\n"));
    }

    #[test]
    fn a_refusal_takes_the_late_body_before_closing() {
        every_refusal(&[Together, InParts, EndsEarly]);
    }

    #[test]
    fn a_refusal_waits_no_longer_than_it_must() {
        every_refusal(&[Silent, Trickle]);
    }

    #[test]
    fn a_refusal_reads_what_the_head_allows_and_no_more() {
        for max in [100, 16 << 20] {
            let len = |coding: Option<&str>, length: Option<&str>| {
                refused_body_len(coding.map(String::from).as_ref(), length.map(String::from).as_ref(), max)
            };
            let (at, over) = (max.to_string(), (max + 1).to_string());
            for (length, want) in [("0", 0), ("9", 9), (&*at, max), (&*over, max), ("99999999999999999999999", max), ("?", max), ("-1", max), ("", max)] {
                assert_eq!(len(None, Some(length)), want, "{length}");
                for coding in ["chunked", "gzip", ""] {
                    assert_eq!(len(Some(coding), Some(length)), max, "{coding} {length}");
                }
            }
            assert_eq!((len(None, None), len(Some("chunked"), None), len(Some(""), None)), (0, max, max));
        }

        for left in [0, 9, 16 * 1024, 70_000] {
            let listener = TcpListener::bind("127.0.0.1:0").unwrap();
            let mut client = TcpStream::connect(listener.local_addr().unwrap()).unwrap();
            let mut reader = BufReader::with_capacity(64 * 1024, listener.accept().unwrap().0);
            client.write_all(&[vec![b'x'; left], b"next".to_vec()].concat()).unwrap();
            client.shutdown(std::net::Shutdown::Write).unwrap();
            drain_refused(&mut reader, left);
            let mut rest = String::new();
            reader.read_to_string(&mut rest).unwrap();
            assert_eq!(rest, "next", "{left}");
        }
    }

    #[test]
    fn host_header_rules() {
        let extra = vec!["nas.example.com".to_string()];
        let ok = |h: &str| is_allowed_host_header(Some(h), &extra);
        for good in [
            "127.0.0.1:18765",
            "localhost",
            "[::1]:80",
            "a-1.asse.devtunnels.ms:443",
            "NAS.example.com:443",
        ] {
            assert!(ok(good), "{good}");
        }
        for bad in [
            "",
            "evil.example",
            "x.nas.example.com",
            "nas.example.com.evil.com",
            "fake.devtunnels.ms.evil.com",
            "evil-devtunnels.ms",
            ".devtunnels.ms",
            "nas.example.com:x",
            "[::1",
        ] {
            assert!(!ok(bad), "{bad}");
        }
        assert!(is_allowed_host_header(None, &extra));
    }
}
