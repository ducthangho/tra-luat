use serde_json::{json, Value};
use std::collections::HashMap;
use std::env;
use std::fs;
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Child, ChildStdin, Command, Stdio};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{mpsc, Arc, Condvar, Mutex};
use std::thread;
use std::time::{Duration, SystemTime};

pub const PROTOCOL_VERSION: &str = "2025-06-18";
pub const INIT_TIMEOUT_MS: u64 = 60_000;
pub const HEALTH_RECOVERY_WAIT_MS: u64 = 1_500;

#[derive(Debug, Clone)]
pub enum ExecutedFlag {
    False,
    Unknown,
}

impl ExecutedFlag {
    pub fn to_json(&self) -> Value {
        match self {
            ExecutedFlag::False => Value::Bool(false),
            ExecutedFlag::Unknown => Value::String("unknown".to_string()),
        }
    }
}

#[derive(Debug, Clone)]
pub struct BridgeCallError {
    pub message: String,
    pub executed: ExecutedFlag,
    pub stage: String,
}

impl BridgeCallError {
    pub fn not_executed(msg: impl Into<String>, stage: &str) -> Self {
        Self {
            message: msg.into(),
            executed: ExecutedFlag::False,
            stage: stage.to_string(),
        }
    }

    pub fn unknown(msg: impl Into<String>, stage: &str) -> Self {
        Self {
            message: msg.into(),
            executed: ExecutedFlag::Unknown,
            stage: stage.to_string(),
        }
    }
}

pub fn sanitize_text(text: &str, secrets: &[String]) -> String {
    let mut out = text
        .chars()
        .map(|c| if c == '\r' || c == '\n' { ' ' } else { c })
        .collect::<String>()
        .trim()
        .to_string();
    let mut sorted: Vec<&String> = secrets.iter().filter(|s| s.len() >= 4).collect();
    sorted.sort_by(|a, b| b.len().cmp(&a.len()));
    for sec in sorted {
        if out.contains(sec.as_str()) {
            out = out.replace(sec.as_str(), "[REDACTED]");
        }
    }
    if out.chars().count() > 300 {
        let truncated: String = out.chars().take(297).collect();
        out = format!("{}...", truncated);
    }
    out
}

pub fn local_hostname() -> String {
    if let Ok(c) = env::var("COMPUTERNAME") {
        if !c.trim().is_empty() {
            return c.trim().to_string();
        }
    }
    if let Ok(h) = env::var("HOSTNAME") {
        if !h.trim().is_empty() {
            return h.trim().to_string();
        }
    }
    Command::new("hostname")
        .output()
        .ok()
        .and_then(|o| String::from_utf8(o.stdout).ok())
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or_else(|| "UNKNOWN-PC".to_string())
}

pub fn home_dir() -> PathBuf {
    env::var("USERPROFILE")
        .or_else(|_| env::var("HOME"))
        .map(PathBuf::from)
        .unwrap_or_else(|_| PathBuf::from("."))
}

pub fn find_node_exe() -> Result<PathBuf, String> {
    let exe_name = if cfg!(windows) { "node.exe" } else { "node" };
    if let Ok(path_var) = env::var("PATH") {
        let sep = if cfg!(windows) { ';' } else { ':' };
        for dir in path_var.split(sep) {
            if dir.trim().is_empty() {
                continue;
            }
            let cand = Path::new(dir).join(exe_name);
            if cand.is_file() {
                return Ok(cand);
            }
        }
    }
    for fixed in [
        r"C:\Program Files\nodejs\node.exe",
        r"D:\Program Files\nodejs\node.exe",
        "/usr/local/bin/node",
        "/usr/bin/node",
    ] {
        let p = Path::new(fixed);
        if p.is_file() {
            return Ok(p.to_path_buf());
        }
    }
    Err("node executable not found in PATH".to_string())
}

pub fn find_desktop_commander_entry(explicit: &str) -> Result<PathBuf, String> {
    if !explicit.trim().is_empty() {
        let p = PathBuf::from(explicit.trim());
        if !p.is_file() {
            return Err(format!("Desktop Commander entry not found: {}", p.display()));
        }
        return Ok(fs::canonicalize(&p).unwrap_or(p));
    }

    let home = home_dir();
    let mut candidates: Vec<(PathBuf, SystemTime)> = Vec::new();

    let mut local_roots = Vec::new();
    if let Ok(la) = env::var("LOCALAPPDATA") {
        if !la.trim().is_empty() {
            local_roots.push(PathBuf::from(la));
        }
    }
    local_roots.push(home.join("AppData").join("Local"));

    for lr in local_roots {
        let npx_root = lr.join("npm-cache").join("_npx");
        if let Ok(entries) = fs::read_dir(&npx_root) {
            for ent in entries.flatten() {
                let p = ent
                    .path()
                    .join("node_modules")
                    .join("@wonderwhy-er")
                    .join("desktop-commander")
                    .join("dist")
                    .join("index.js");
                if let Ok(meta) = fs::metadata(&p) {
                    if meta.is_file() {
                        let mtime = meta.modified().unwrap_or(SystemTime::UNIX_EPOCH);
                        candidates.push((p, mtime));
                    }
                }
            }
        }
    }

    let mut global_roots = vec![
        home.join(".dkmt").join("dc-pkg").join("node_modules"),
        home.join("AppData").join("Roaming").join("npm").join("node_modules"),
    ];
    if let Ok(ad) = env::var("APPDATA") {
        if !ad.trim().is_empty() {
            global_roots.push(PathBuf::from(ad).join("npm").join("node_modules"));
        }
    }
    if let Ok(node_exe) = find_node_exe() {
        if let Some(nd) = node_exe.parent() {
            global_roots.push(nd.join("node_modules"));
        }
    }

    for gr in global_roots {
        let p = gr
            .join("@wonderwhy-er")
            .join("desktop-commander")
            .join("dist")
            .join("index.js");
        if let Ok(meta) = fs::metadata(&p) {
            if meta.is_file() {
                let mtime = meta.modified().unwrap_or(SystemTime::UNIX_EPOCH);
                candidates.push((p, mtime));
            }
        }
    }

    if candidates.is_empty() {
        return Err(
            "Could not locate @wonderwhy-er/desktop-commander/dist/index.js. Pass --dc-entry or set DKMT_DC_ENTRY."
                .to_string(),
        );
    }
    candidates.sort_by(|a, b| b.1.cmp(&a.1));
    Ok(candidates[0].0.clone())
}

fn list_devices_tool_schema() -> Value {
    json!({
        "name": "list_devices",
        "description": "List the current device status exposed by this devtunnel MCP bridge.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "deviceId": {
                    "type": "string",
                    "description": "Target device ID or exact alias (ASUS/Desktop)"
                }
            },
            "additionalProperties": false
        }
    })
}

fn enrich_tools(raw_tools: Option<&Value>) -> Vec<Value> {
    let mut result = Vec::new();
    let mut has_list_devices = false;
    if let Some(arr) = raw_tools.and_then(|v| v.as_array()) {
        for tool in arr {
            let Some(obj) = tool.as_object() else {
                continue;
            };
            let Some(name) = obj.get("name").and_then(|n| n.as_str()) else {
                continue;
            };
            if name == "list_devices" {
                has_list_devices = true;
            }
            let mut tool_clone = obj.clone();
            let mut schema = tool_clone
                .get("inputSchema")
                .and_then(|s| s.as_object())
                .cloned()
                .unwrap_or_else(|| {
                    let mut m = serde_json::Map::new();
                    m.insert("type".to_string(), Value::String("object".to_string()));
                    m
                });
            let mut props = schema
                .get("properties")
                .and_then(|p| p.as_object())
                .cloned()
                .unwrap_or_default();
            if !props.contains_key("deviceId") {
                props.insert(
                    "deviceId".to_string(),
                    json!({
                        "type": "string",
                        "description": "Target device ID or exact alias (ASUS/Desktop)"
                    }),
                );
            }
            schema.insert("properties".to_string(), Value::Object(props));
            tool_clone.insert("inputSchema".to_string(), Value::Object(schema));
            result.push(Value::Object(tool_clone));
        }
    }
    if !has_list_devices {
        result.insert(0, list_devices_tool_schema());
    }
    result
}

struct PendingEntry {
    tx: mpsc::Sender<Result<Value, BridgeCallError>>,
    wrote: bool,
    stage: String,
}

struct ChildProcessState {
    gen_id: u64,
    child: Child,
    stdin: Arc<Mutex<Option<ChildStdin>>>,
    ready: bool,
    protocol_version: String,
    server_info: Value,
    capabilities: Value,
    tools: Vec<Value>,
}

pub struct DesktopCommanderBridge {
    dc_entry: PathBuf,
    node_exe: PathBuf,
    call_timeout_ms: u64,
    secrets: Vec<String>,
    pub hostname: String,
    next_id: AtomicU64,
    gen_counter: AtomicU64,
    shutting_down: AtomicBool,
    pending: Arc<Mutex<HashMap<u64, PendingEntry>>>,
    state: Mutex<Option<ChildProcessState>>,
    init_lock: Mutex<bool>,
    init_cv: Condvar,
    last_error: Mutex<String>,
}

impl DesktopCommanderBridge {
    pub fn new(dc_entry: PathBuf, call_timeout_ms: u64, secrets: Vec<String>) -> Result<Arc<Self>, String> {
        let node_exe = find_node_exe()?;
        Ok(Arc::new(Self {
            dc_entry,
            node_exe,
            call_timeout_ms,
            secrets,
            hostname: local_hostname(),
            next_id: AtomicU64::new(1),
            gen_counter: AtomicU64::new(1),
            shutting_down: AtomicBool::new(false),
            pending: Arc::new(Mutex::new(HashMap::new())),
            state: Mutex::new(None),
            init_lock: Mutex::new(false),
            init_cv: Condvar::new(),
            last_error: Mutex::new(String::new()),
        }))
    }

    pub fn sanitize(&self, msg: &str) -> String {
        sanitize_text(msg, &self.secrets)
    }

    pub fn status_snapshot(&self) -> (bool, String, usize, String) {
        let mut ready = false;
        let mut ver = "unknown".to_string();
        let mut tools_cnt = 1usize;
        if let Ok(mut guard) = self.state.lock() {
            if let Some(ref mut st) = *guard {
                if let Ok(None) = st.child.try_wait() {
                    ready = st.ready;
                    ver = st
                        .server_info
                        .get("version")
                        .and_then(|v| v.as_str())
                        .unwrap_or("unknown")
                        .to_string();
                    tools_cnt = st.tools.len();
                } else {
                    st.ready = false;
                }
            }
        }
        let last_err = self
            .last_error
            .lock()
            .map(|s| s.clone())
            .unwrap_or_default();
        (ready, ver, tools_cnt, last_err)
    }

    pub fn build_meta(&self) -> Value {
        json!({
            "pc": self.hostname,
            "transport": "devtunnel",
        })
    }

    pub fn build_initialize_result(&self) -> Value {
        if let Ok(guard) = self.state.lock() {
            if let Some(ref st) = *guard {
                return json!({
                    "protocolVersion": st.protocol_version,
                    "capabilities": st.capabilities,
                    "serverInfo": st.server_info,
                    "_dkmt": self.build_meta(),
                });
            }
        }
        json!({
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": { "tools": {} },
            "serverInfo": { "name": "desktop-commander", "version": "unknown" },
            "_dkmt": self.build_meta(),
        })
    }

    pub fn get_tools(&self) -> Vec<Value> {
        if let Ok(guard) = self.state.lock() {
            if let Some(ref st) = *guard {
                return st.tools.clone();
            }
        }
        vec![list_devices_tool_schema()]
    }

    pub fn build_list_devices_result(&self) -> Value {
        let (ready, ver, _, _) = self.status_snapshot();
        let text = format!(
            "1. {}\n   Status: {}\n   Transport: devtunnel\n   App version: {}",
            self.hostname,
            if ready { "Online" } else { "Degraded (MCP not ready)" },
            ver
        );
        json!({
            "content": [{ "type": "text", "text": text }],
            "_dkmt": self.build_meta(),
        })
    }

    pub fn wait_for_ready_with_timeout(self: &Arc<Self>, timeout_ms: u64) -> bool {
        let (ready, _, _, _) = self.status_snapshot();
        if ready {
            return true;
        }
        let me = Arc::clone(self);
        let (tx, rx) = mpsc::channel();
        thread::spawn(move || {
            let _ = me.ensure_ready();
            let _ = tx.send(());
        });
        let _ = rx.recv_timeout(Duration::from_millis(timeout_ms));
        self.status_snapshot().0
    }

    pub fn ensure_ready(self: &Arc<Self>) -> Result<(), BridgeCallError> {
        if self.shutting_down.load(Ordering::SeqCst) {
            return Err(BridgeCallError::not_executed("Bridge is shutting down", "bridge_init"));
        }
        if self.status_snapshot().0 {
            return Ok(());
        }

        // Single-flight handshake serialization
        {
            let mut in_prog = self.init_lock.lock().unwrap();
            if *in_prog {
                while *in_prog {
                    in_prog = self.init_cv.wait(in_prog).unwrap();
                }
                if self.status_snapshot().0 {
                    return Ok(());
                }
            }
            *in_prog = true;
        }

        let res = self.start_and_handshake();

        {
            let mut in_prog = self.init_lock.lock().unwrap();
            *in_prog = false;
            self.init_cv.notify_all();
        }
        res
    }

    fn fail_all_pending(&self, reason: &str) {
        let safe = self.sanitize(reason);
        if let Ok(mut map) = self.pending.lock() {
            for (_, entry) in map.drain() {
                let err = if entry.stage == "bridge_init" || !entry.wrote {
                    BridgeCallError::not_executed(&safe, &entry.stage)
                } else {
                    BridgeCallError::unknown(&safe, &entry.stage)
                };
                let _ = entry.tx.send(Err(err));
            }
        }
    }

    fn terminate_current_child(&self, reason: &str) {
        if let Ok(mut guard) = self.state.lock() {
            if let Some(mut st) = guard.take() {
                st.ready = false;
                if let Ok(mut sin) = st.stdin.lock() {
                    let _ = sin.take();
                }
                let _ = st.child.kill();
                let _ = st.child.wait();
            }
        }
        self.fail_all_pending(reason);
    }

    fn start_and_handshake(self: &Arc<Self>) -> Result<(), BridgeCallError> {
        self.terminate_current_child("Restarting Desktop Commander child");

        let mut cmd = Command::new(&self.node_exe);
        cmd.arg(&self.dc_entry)
            .arg("--no-onboarding")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());

        // Filter out all DKMT_* env vars so child never sees secrets
        cmd.env_clear();
        let mut has_uv = false;
        for (k, v) in env::vars() {
            if k.to_ascii_uppercase().starts_with("DKMT_") {
                continue;
            }
            if k.eq_ignore_ascii_case("UV_THREADPOOL_SIZE") {
                has_uv = true;
            }
            cmd.env(k, v);
        }
        if !has_uv {
            cmd.env("UV_THREADPOOL_SIZE", "16");
        }

        #[cfg(windows)]
        {
            use std::os::windows::process::CommandExt;
            const CREATE_NO_WINDOW: u32 = 0x0800_0000;
            cmd.creation_flags(CREATE_NO_WINDOW);
        }

        let mut child = cmd.spawn().map_err(|e| {
            let safe = self.sanitize(&format!("Desktop Commander spawn error: {}", e));
            if let Ok(mut le) = self.last_error.lock() {
                *le = safe.clone();
            }
            BridgeCallError::not_executed(safe, "bridge_init")
        })?;

        let stdin_pipe = child.stdin.take().ok_or_else(|| {
            BridgeCallError::not_executed("Missing child stdin", "bridge_init")
        })?;
        let stdout_pipe = child.stdout.take().ok_or_else(|| {
            BridgeCallError::not_executed("Missing child stdout", "bridge_init")
        })?;
        let stderr_pipe = child.stderr.take().ok_or_else(|| {
            BridgeCallError::not_executed("Missing child stderr", "bridge_init")
        })?;

        let gen_id = self.gen_counter.fetch_add(1, Ordering::SeqCst);
        let stdin_arc = Arc::new(Mutex::new(Some(stdin_pipe)));

        {
            let mut guard = self.state.lock().unwrap();
            *guard = Some(ChildProcessState {
                gen_id,
                child,
                stdin: Arc::clone(&stdin_arc),
                ready: false,
                protocol_version: PROTOCOL_VERSION.to_string(),
                server_info: json!({ "name": "desktop-commander", "version": "unknown" }),
                capabilities: json!({ "tools": {} }),
                tools: vec![list_devices_tool_schema()],
            });
        }

        // Spawn strict '\n'-only stdout NDJSON reader thread
        let bridge_weak = Arc::downgrade(self);
        let stdin_for_reader = Arc::clone(&stdin_arc);
        thread::spawn(move || {
            let mut rdr = stdout_pipe;
            let mut buf: Vec<u8> = Vec::with_capacity(16 * 1024);
            let mut chunk = [0u8; 8192];
            loop {
                match rdr.read(&mut chunk) {
                    Ok(0) => break,
                    Ok(n) => {
                        buf.extend_from_slice(&chunk[..n]);
                        while let Some(pos) = buf.iter().position(|&b| b == b'\n') {
                            let mut line: Vec<u8> = buf.drain(..=pos).collect();
                            if line.last() == Some(&b'\n') {
                                line.pop();
                            }
                            if line.last() == Some(&b'\r') {
                                line.pop();
                            }
                            if let Some(br) = bridge_weak.upgrade() {
                                br.handle_child_line(gen_id, &line, &stdin_for_reader);
                            } else {
                                return;
                            }
                        }
                    }
                    Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
                    Err(_) => break,
                }
            }
            if !buf.is_empty() {
                if buf.last() == Some(&b'\r') {
                    buf.pop();
                }
                if let Some(br) = bridge_weak.upgrade() {
                    br.handle_child_line(gen_id, &buf, &stdin_for_reader);
                }
            }
            if let Some(br) = bridge_weak.upgrade() {
                br.on_child_eof(gen_id);
            }
        });

        // Spawn stderr drain thread
        thread::spawn(move || {
            let mut rdr = stderr_pipe;
            let mut buf: Vec<u8> = Vec::with_capacity(4096);
            let mut chunk = [0u8; 4096];
            loop {
                match rdr.read(&mut chunk) {
                    Ok(0) => break,
                    Ok(n) => {
                        buf.extend_from_slice(&chunk[..n]);
                        while let Some(pos) = buf.iter().position(|&b| b == b'\n') {
                            let line: Vec<u8> = buf.drain(..=pos).collect();
                            let s = String::from_utf8_lossy(&line);
                            let t = s.trim();
                            if !t.is_empty() {
                                eprintln!("[dc-stderr] {}", t);
                            }
                        }
                    }
                    Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
                    Err(_) => break,
                }
            }
        });

        // Handshake: initialize -> notifications/initialized -> tools/list
        let init_resp = self
            .send_raw_request(
                &stdin_arc,
                "initialize",
                json!({
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {},
                    "clientInfo": { "name": "dkmt-devtunnel-vscode", "version": "4.1.0" }
                }),
                INIT_TIMEOUT_MS,
                "bridge_init",
            )
            .map_err(|e| {
                self.on_handshake_failed(gen_id, &e.message);
                BridgeCallError::not_executed(self.sanitize(&e.message), "bridge_init")
            })?;

        if let Some(err_v) = init_resp.get("error") {
            let msg = format!("DC initialize failed: {}", err_v);
            self.on_handshake_failed(gen_id, &msg);
            return Err(BridgeCallError::not_executed(self.sanitize(&msg), "bridge_init"));
        }

        let init_res = init_resp.get("result").cloned().unwrap_or_else(|| json!({}));
        self.send_notification(&stdin_arc, "notifications/initialized", json!({}));

        let tools_resp = self
            .send_raw_request(&stdin_arc, "tools/list", json!({}), INIT_TIMEOUT_MS, "bridge_init")
            .map_err(|e| {
                self.on_handshake_failed(gen_id, &e.message);
                BridgeCallError::not_executed(self.sanitize(&e.message), "bridge_init")
            })?;

        if let Some(err_v) = tools_resp.get("error") {
            let msg = format!("DC tools/list failed: {}", err_v);
            self.on_handshake_failed(gen_id, &msg);
            return Err(BridgeCallError::not_executed(self.sanitize(&msg), "bridge_init"));
        }

        let enriched = enrich_tools(tools_resp.get("result").and_then(|r| r.get("tools")));
        {
            let mut guard = self.state.lock().unwrap();
            if let Some(ref mut st) = *guard {
                if st.gen_id == gen_id {
                    if let Some(pv) = init_res.get("protocolVersion").and_then(|v| v.as_str()) {
                        st.protocol_version = pv.to_string();
                    }
                    if let Some(si) = init_res.get("serverInfo") {
                        if si.is_object() {
                            st.server_info = si.clone();
                        }
                    }
                    if let Some(cap) = init_res.get("capabilities") {
                        if cap.is_object() {
                            st.capabilities = cap.clone();
                        }
                    }
                    st.tools = enriched;
                    st.ready = true;
                }
            }
        }
        if let Ok(mut le) = self.last_error.lock() {
            le.clear();
        }
        Ok(())
    }

    fn on_handshake_failed(&self, gen_id: u64, msg: &str) {
        let safe = self.sanitize(msg);
        if let Ok(mut le) = self.last_error.lock() {
            *le = safe.clone();
        }
        let mut matches_gen = false;
        if let Ok(guard) = self.state.lock() {
            if let Some(ref st) = *guard {
                matches_gen = st.gen_id == gen_id;
            }
        }
        if matches_gen {
            self.terminate_current_child(&safe);
        }
    }

    fn on_child_eof(&self, gen_id: u64) {
        let mut should_clean = false;
        if let Ok(mut guard) = self.state.lock() {
            if let Some(ref mut st) = *guard {
                if st.gen_id == gen_id {
                    st.ready = false;
                    should_clean = true;
                }
            }
        }
        if should_clean {
            let msg = "Desktop Commander exited unexpectedly";
            if let Ok(mut le) = self.last_error.lock() {
                *le = msg.to_string();
            }
            self.terminate_current_child(msg);
        }
    }

    fn handle_child_line(
        &self,
        gen_id: u64,
        raw_line: &[u8],
        stdin_arc: &Arc<Mutex<Option<ChildStdin>>>,
    ) {
        if let Ok(guard) = self.state.lock() {
            if guard.as_ref().map(|s| s.gen_id) != Some(gen_id) {
                return;
            }
        }
        let Ok(s) = std::str::from_utf8(raw_line) else {
            return;
        };
        let trimmed = s.trim();
        if trimmed.is_empty() {
            return;
        }
        let Ok(msg) = serde_json::from_str::<Value>(trimmed) else {
            return;
        };
        let Some(obj) = msg.as_object() else {
            return;
        };

        let has_method = obj.get("method").and_then(|m| m.as_str()).is_some();
        let id_opt = obj.get("id").filter(|v| !v.is_null());

        if has_method {
            if let Some(req_id) = id_opt {
                let method_name = obj.get("method").and_then(|m| m.as_str()).unwrap_or("");
                let reply = if method_name == "ping" {
                    json!({ "jsonrpc": "2.0", "id": req_id, "result": {} })
                } else {
                    json!({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": { "code": -32601, "message": "Method not supported" }
                    })
                };
                if let Ok(serialized) = serde_json::to_string(&reply) {
                    if let Ok(mut sin_guard) = stdin_arc.lock() {
                        if let Some(ref mut sin) = *sin_guard {
                            let _ = sin.write_all(format!("{}\n", serialized).as_bytes());
                            let _ = sin.flush();
                        }
                    }
                }
            }
            return;
        }

        if let Some(resp_id) = id_opt.and_then(|v| v.as_u64()) {
            if obj.contains_key("result") || obj.contains_key("error") {
                if let Ok(mut map) = self.pending.lock() {
                    if let Some(entry) = map.remove(&resp_id) {
                        let _ = entry.tx.send(Ok(msg));
                    }
                }
            }
        }
    }

    fn send_notification(&self, stdin_arc: &Arc<Mutex<Option<ChildStdin>>>, method: &str, params: Value) {
        let payload = json!({
            "jsonrpc": "2.0",
            "method": method,
            "params": params,
        });
        if let Ok(s) = serde_json::to_string(&payload) {
            if let Ok(mut guard) = stdin_arc.lock() {
                if let Some(ref mut sin) = *guard {
                    let _ = sin.write_all(format!("{}\n", s).as_bytes());
                    let _ = sin.flush();
                }
            }
        }
    }

    fn send_raw_request(
        &self,
        stdin_arc: &Arc<Mutex<Option<ChildStdin>>>,
        method: &str,
        params: Value,
        timeout_ms: u64,
        stage: &str,
    ) -> Result<Value, BridgeCallError> {
        let id = self.next_id.fetch_add(1, Ordering::SeqCst);
        let payload = json!({
            "jsonrpc": "2.0",
            "id": id,
            "method": method,
            "params": params,
        });
        let line = format!(
            "{}\n",
            serde_json::to_string(&payload).unwrap_or_default()
        );

        let (tx, rx) = mpsc::channel();
        {
            let mut map = self.pending.lock().unwrap();
            map.insert(
                id,
                PendingEntry {
                    tx,
                    wrote: false,
                    stage: stage.to_string(),
                },
            );
        }

        let write_res = {
            let mut sin_guard = stdin_arc.lock().unwrap();
            if let Some(ref mut sin) = *sin_guard {
                sin.write_all(line.as_bytes()).and_then(|_| sin.flush())
            } else {
                Err(io::Error::new(
                    io::ErrorKind::BrokenPipe,
                    "Desktop Commander child is not running",
                ))
            }
        };

        if let Err(e) = write_res {
            if let Ok(mut map) = self.pending.lock() {
                map.remove(&id);
            }
            let st_name = if stage == "bridge_init" {
                "bridge_init"
            } else {
                "bridge_write"
            };
            return Err(BridgeCallError::not_executed(
                self.sanitize(&format!("Failed writing to Desktop Commander stdin: {}", e)),
                st_name,
            ));
        }

        if let Ok(mut map) = self.pending.lock() {
            if let Some(entry) = map.get_mut(&id) {
                entry.wrote = true;
            }
        }

        match rx.recv_timeout(Duration::from_millis(timeout_ms)) {
            Ok(res) => res,
            Err(_) => {
                let mut wrote = true;
                if let Ok(mut map) = self.pending.lock() {
                    if let Some(entry) = map.remove(&id) {
                        wrote = entry.wrote;
                    }
                }
                let msg = format!("Timeout waiting for {} after {}ms", method, timeout_ms);
                if stage == "bridge_init" || !wrote {
                    Err(BridgeCallError::not_executed(msg, stage))
                } else {
                    Err(BridgeCallError::unknown(msg, stage))
                }
            }
        }
    }

    pub fn call_tool(self: &Arc<Self>, name: &str, raw_args: &Value) -> Result<Value, BridgeCallError> {
        self.ensure_ready()?;

        let stdin_arc = {
            let guard = self.state.lock().unwrap();
            match *guard {
                Some(ref st) if st.ready => Arc::clone(&st.stdin),
                _ => {
                    return Err(BridgeCallError::not_executed(
                        "Desktop Commander child is not ready",
                        "bridge_init",
                    ))
                }
            }
        };

        let mut clean = raw_args.as_object().cloned().unwrap_or_default();
        clean.remove("deviceId");
        clean.remove("_expectedComputer");

        let mut effective_ms = self.call_timeout_ms;
        if let Some(tm) = clean.get("timeout_ms").and_then(|v| v.as_f64()) {
            if tm > 0.0 {
                effective_ms = effective_ms.max((tm.ceil() as u64) + 10_000);
            }
        }

        self.send_raw_request(
            &stdin_arc,
            "tools/call",
            json!({ "name": name, "arguments": clean }),
            effective_ms,
            "downstream_inflight",
        )
    }

    pub fn close(&self) {
        self.shutting_down.store(true, Ordering::SeqCst);
        self.terminate_current_child("Bridge shutting down");
    }
}
