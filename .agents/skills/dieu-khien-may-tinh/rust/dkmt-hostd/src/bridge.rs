//! Desktop Commander child process: MCP over stdio, restarted on demand.

use crate::basics::{local_hostname, EnvCtx, LineScanner, VERSION};
use serde_json::{json, Map, Value};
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
        // Not canonicalize: Node cannot load a script from the `\\?\` form it returns on Windows.
        return Ok(std::path::absolute(&p).unwrap_or(p));
    }

    let home = EnvCtx::current().home_dir();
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
                    "description": "Target device ID or exact configured alias (for example ASUS or Desktop)"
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
                        "description": "Target device ID or exact configured alias (for example ASUS or Desktop)"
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

/// Make Windows end Desktop Commander when this process ends for any reason. Its PowerShell helper
/// otherwise keeps it alive after the host was killed, and every restart leaves another copy.
/// Programs that Desktop Commander starts for the user are not part of the job and survive.
#[cfg(windows)]
fn end_with_this_process(child: &Child) {
    use core::ffi::c_void;
    use std::os::windows::io::AsRawHandle;
    use std::sync::OnceLock;

    #[repr(C)]
    #[derive(Default)]
    struct ExtendedLimits {
        process_time: i64,
        job_time: i64,
        flags: u32,
        min_working_set: usize,
        max_working_set: usize,
        active_processes: u32,
        affinity: usize,
        priority_class: u32,
        scheduling_class: u32,
        io_counters: [u64; 6],
        process_memory: usize,
        job_memory: usize,
        peak_process_memory: usize,
        peak_job_memory: usize,
    }
    extern "system" {
        fn CreateJobObjectW(attrs: *const c_void, name: *const u16) -> *mut c_void;
        fn SetInformationJobObject(job: *mut c_void, class: i32, info: *const c_void, len: u32) -> i32;
        fn AssignProcessToJobObject(job: *mut c_void, process: *mut c_void) -> i32;
    }
    const EXTENDED_LIMIT_INFORMATION: i32 = 9;
    const SILENT_BREAKAWAY_OK: u32 = 0x1000;
    const KILL_ON_JOB_CLOSE: u32 = 0x2000;

    static JOB: OnceLock<usize> = OnceLock::new();
    // SAFETY: documented kernel32 prototypes and struct layout. The job handle is kept open for the
    // life of the process on purpose: closing it is what ends the child.
    unsafe {
        let job = *JOB.get_or_init(|| {
            let job = CreateJobObjectW(std::ptr::null(), std::ptr::null());
            let limits = ExtendedLimits {
                flags: SILENT_BREAKAWAY_OK | KILL_ON_JOB_CLOSE,
                ..Default::default()
            };
            let len = std::mem::size_of::<ExtendedLimits>() as u32;
            let info = &limits as *const ExtendedLimits as *const c_void;
            if job.is_null() || SetInformationJobObject(job, EXTENDED_LIMIT_INFORMATION, info, len) == 0 {
                return 0;
            }
            job as usize
        });
        if job != 0 {
            AssignProcessToJobObject(job as *mut c_void, child.as_raw_handle() as *mut c_void);
        }
    }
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
    /// `devtunnel` or `direct`, reported in `/health` and `_dkmt`.
    pub transport: &'static str,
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
    pub fn new(
        dc_entry: PathBuf,
        call_timeout_ms: u64,
        secrets: Vec<String>,
        transport: &'static str,
    ) -> Result<Arc<Self>, String> {
        let node_exe = find_node_exe()?;
        Ok(Arc::new(Self {
            dc_entry,
            node_exe,
            call_timeout_ms,
            secrets,
            hostname: local_hostname(),
            transport,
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
            "transport": self.transport,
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
            "1. {}\n   Status: {}\n   Transport: {}\n   App version: {}",
            self.hostname,
            if ready { "Online" } else { "Degraded (MCP not ready)" },
            self.transport,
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

        // Filter out DKMT_* and the master key so the child never sees secrets
        cmd.env_clear();
        let mut has_uv = false;
        for (k, v) in env::vars() {
            let up = k.to_ascii_uppercase();
            if up.starts_with("DKMT_") || up == "TL_MASTER_KEY" {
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

        #[cfg(windows)]
        end_with_this_process(&child);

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

        // NDJSON reader: splits on '\n' only, never on U+2028/U+2029.
        let bridge_weak = Arc::downgrade(self);
        let stdin_for_reader = Arc::clone(&stdin_arc);
        thread::spawn(move || {
            let mut rdr = stdout_pipe;
            let mut lines = LineScanner::default();
            let mut chunk = vec![0u8; 64 * 1024];
            loop {
                match rdr.read(&mut chunk) {
                    Ok(0) => break,
                    Ok(n) => lines.push(&chunk[..n]),
                    Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
                    Err(_) => break,
                }
                while let Some(line) = lines.next_line() {
                    let Some(br) = bridge_weak.upgrade() else {
                        return;
                    };
                    br.handle_child_line(gen_id, &line, &stdin_for_reader);
                }
            }
            if let (Some(line), Some(br)) = (lines.take_rest(), bridge_weak.upgrade()) {
                br.handle_child_line(gen_id, &line, &stdin_for_reader);
            }
            if let Some(br) = bridge_weak.upgrade() {
                br.on_child_eof(gen_id);
            }
        });

        // Spawn stderr drain thread
        thread::spawn(move || {
            let mut rdr = stderr_pipe;
            let mut lines = LineScanner::default();
            let mut chunk = [0u8; 4096];
            loop {
                match rdr.read(&mut chunk) {
                    Ok(0) => break,
                    Ok(n) => lines.push(&chunk[..n]),
                    Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
                    Err(_) => break,
                }
                while let Some(line) = lines.next_line() {
                    let s = String::from_utf8_lossy(&line);
                    if !s.trim().is_empty() {
                        eprintln!("[dc-stderr] {}", s.trim());
                    }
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
                    "clientInfo": { "name": "dkmt-devtunnel-vscode", "version": VERSION }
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
        let Ok(msg) = serde_json::from_slice::<Value>(raw_line) else {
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
                    // Set before the write: if the child dies right after reading the line, the
                    // outcome is unknown. A failed write is reported as not executed below.
                    wrote: true,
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

    pub fn call_tool(
        self: &Arc<Self>,
        name: &str,
        mut args: Map<String, Value>,
    ) -> Result<Value, BridgeCallError> {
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

        args.remove("deviceId");
        args.remove("_expectedComputer");

        let mut effective_ms = self.call_timeout_ms;
        if let Some(tm) = args.get("timeout_ms").and_then(|v| v.as_f64()) {
            if tm > 0.0 {
                effective_ms = effective_ms.max((tm.ceil() as u64) + 10_000);
            }
        }

        self.send_raw_request(
            &stdin_arc,
            "tools/call",
            json!({ "name": name, "arguments": args }),
            effective_ms,
            "downstream_inflight",
        )
    }

    pub fn close(&self) {
        self.shutting_down.store(true, Ordering::SeqCst);
        self.terminate_current_child("Bridge shutting down");
    }
}
