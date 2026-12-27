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
use std::sync::{mpsc, Arc, Condvar, Mutex, MutexGuard, PoisonError, Weak};
use std::thread;
use std::time::{Duration, Instant, SystemTime};

pub const PROTOCOL_VERSION: &str = "2025-06-18";
pub const INIT_TIMEOUT_MS: u64 = 60_000;
pub const HEALTH_RECOVERY_WAIT_MS: u64 = 1_500;
/// Let the reader thread hand over what an exited child had already printed. Tests also run on slow machines.
const LAST_OUTPUT_GRACE: Duration = Duration::from_millis(if cfg!(test) { 3000 } else { 500 });

/// How often a running child is asked whether it still answers.
const BEAT: Duration = Duration::from_secs(15);
/// Missed beats after which new commands are refused.
const SILENT_BEATS: u32 = 3;
/// Missed beats after which the child is replaced, about ten minutes.
const DEAD_BEATS: u32 = 40;

/// Lock that survives a panic in another thread: every critical section here leaves valid data.
pub fn lock<T>(m: &Mutex<T>) -> MutexGuard<'_, T> {
    m.lock().unwrap_or_else(PoisonError::into_inner)
}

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
        let head: String = out.chars().take(148).collect();
        let tail: String = out.chars().rev().take(149).collect::<Vec<_>>().into_iter().rev().collect();
        out = format!("{head}...{tail}");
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
            for (key, about) in crate::fileguard::extra_arguments(name) {
                let kind = if *key == "want_sha256" { "boolean" } else { "string" };
                props.insert(key.to_string(), json!({ "type": kind, "description": about }));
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
    gen_id: u64,
    stage: String,
    /// Set by the file guard, which must learn when a write that timed out can no longer happen.
    token: Option<u64>,
}

#[derive(Default)]
struct Pending {
    waiting: HashMap<u64, PendingEntry>,
    /// Request id -> (generation, token) of guarded calls whose caller stopped waiting.
    late: HashMap<u64, (u64, u64)>,
}

#[derive(Clone)]
struct ChildLink {
    gen_id: u64,
    stdin: Arc<Mutex<Option<ChildStdin>>>,
}

/// Whether the child still answers. Counts beats and never reads a clock: a PC that sleeps for
/// hours has no beats, so it wakes up with nothing missed.
#[derive(Default)]
struct Pulse {
    gen_id: u64,
    waiting: bool,
    missed: u32,
}

impl Pulse {
    /// One beat. True when a new `ping` is due.
    fn beat(&mut self) -> bool {
        let ask = !self.waiting;
        self.missed = if ask { 0 } else { self.missed + 1 };
        self.waiting = true;
        ask
    }
    /// Any output of the child proves that it is alive, even part of a long line.
    fn heard(&mut self, gen_id: u64) {
        if self.gen_id == gen_id {
            (self.waiting, self.missed) = (false, 0);
        }
    }
    fn silence(&self) -> Option<String> {
        let secs = u64::from(self.missed) * BEAT.as_secs();
        (self.missed >= SILENT_BEATS).then(|| format!("Desktop Commander has not answered for {} s", secs))
    }
}

struct ChildProcessState {
    link: ChildLink,
    child: Child,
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
    /// Set for the child, so both sides resolve a relative path the same way.
    pub cwd: PathBuf,
    /// `devtunnel` or `direct`, reported in `/health` and `_dkmt`.
    pub transport: &'static str,
    next_id: AtomicU64,
    gen_counter: AtomicU64,
    shutting_down: AtomicBool,
    pending: Mutex<Pending>,
    settled: Mutex<Option<mpsc::Sender<u64>>>,
    state: Mutex<Option<ChildProcessState>>,
    init_lock: Mutex<bool>,
    init_cv: Condvar,
    last_error: Mutex<String>,
    /// Taken last, under `state` where both are needed.
    pulse: Mutex<Pulse>,
    /// Tests call `beat` themselves unless they set this.
    #[cfg(test)]
    pub beat_every: Mutex<Duration>,
    #[cfg(test)]
    pub beating: Arc<()>,
    #[cfg(test)]
    pub panic_on_start: AtomicBool,
    #[cfg(test)]
    pub before_store: Mutex<Option<Box<dyn Fn() + Send>>>,
}

/// The single start slot. Handed back on every exit path, a panic included.
struct StartTurn<'a>(&'a DesktopCommanderBridge);

impl Drop for StartTurn<'_> {
    fn drop(&mut self) {
        *lock(&self.0.init_lock) = false;
        self.0.init_cv.notify_all();
    }
}

/// Reports the end of a generation when its reader thread stops for any reason.
struct ReaderEnd {
    bridge: Weak<DesktopCommanderBridge>,
    gen_id: u64,
}

impl Drop for ReaderEnd {
    fn drop(&mut self) {
        if let Some(br) = self.bridge.upgrade() {
            br.retire(Some(self.gen_id), "Desktop Commander exited unexpectedly", None);
        }
    }
}

/// Lock order of the whole program: drain gate, file locks, `init_lock`, `state`, `pending`.
/// Nothing here calls into the file guard; it only sends settled tokens to its channel.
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
            cwd: env::current_dir().unwrap_or_else(|_| EnvCtx::current().home_dir()),
            transport,
            next_id: AtomicU64::new(1),
            gen_counter: AtomicU64::new(1),
            shutting_down: AtomicBool::new(false),
            pending: Mutex::new(Pending::default()),
            settled: Mutex::new(None),
            state: Mutex::new(None),
            init_lock: Mutex::new(false),
            init_cv: Condvar::new(),
            last_error: Mutex::new(String::new()),
            pulse: Mutex::default(),
            #[cfg(test)]
            beat_every: Mutex::default(),
            #[cfg(test)]
            beating: Arc::default(),
            #[cfg(test)]
            panic_on_start: AtomicBool::new(false),
            #[cfg(test)]
            before_store: Mutex::new(None),
        }))
    }

    pub fn sanitize(&self, msg: &str) -> String {
        sanitize_text(msg, &self.secrets)
    }

    /// Receives the token of every guarded call once Desktop Commander is done with it.
    pub fn set_settled_sink(&self, tx: mpsc::Sender<u64>) {
        *lock(&self.settled) = Some(tx);
    }

    /// Ready to take a command: `status_snapshot` says whether the child runs, and a silent child
    /// must not be restarted by everyone who asks.
    pub fn health_snapshot(&self) -> (bool, String, usize, String) {
        let mut snap = self.status_snapshot();
        if let Some(why) = lock(&self.pulse).silence().filter(|_| snap.0) {
            (snap.0, snap.3) = (false, why);
        }
        snap
    }

    /// One beat of the watch over `link`. False when it is no longer the running child.
    fn beat(self: &Arc<Self>, link: &ChildLink) -> bool {
        let (ask, missed) = {
            let state = lock(&self.state);
            if state.as_ref().map(|st| st.link.gen_id) != Some(link.gen_id) {
                return false;
            }
            let mut pulse = lock(&self.pulse);
            (pulse.beat(), pulse.missed)
        };
        if ask {
            let id = self.next_id.fetch_add(1, Ordering::SeqCst);
            let line = format!("{}\n", json!({ "jsonrpc": "2.0", "id": id, "method": "ping" }));
            let stdin = Arc::clone(&link.stdin);
            // Not here: the pipe of a child that no longer reads may be full.
            thread::spawn(move || {
                if let Some(ref mut sin) = *lock(&stdin) {
                    let _ = sin.write_all(line.as_bytes()).and_then(|_| sin.flush());
                }
            });
        }
        if missed < DEAD_BEATS {
            return true;
        }
        self.retire(Some(link.gen_id), "Desktop Commander stopped answering and was replaced", None);
        let _ = self.ensure_ready();
        false
    }

    fn watch(self: &Arc<Self>, link: ChildLink) {
        #[cfg(not(test))]
        let every = BEAT;
        #[cfg(test)]
        let (every, _beating) = (*lock(&self.beat_every), Arc::clone(&self.beating));
        if every.is_zero() {
            return;
        }
        let bridge = Arc::downgrade(self);
        thread::spawn(move || {
            #[cfg(test)]
            let _beating = _beating;
            loop {
                thread::sleep(every);
                if !bridge.upgrade().is_some_and(|br| br.beat(&link)) {
                    return;
                }
            }
        });
    }

    pub fn status_snapshot(&self) -> (bool, String, usize, String) {
        let mut ready = false;
        let mut ver = "unknown".to_string();
        let mut tools_cnt = 1usize;
        let mut exited = None;
        if let Some(ref mut st) = *lock(&self.state) {
            if let Ok(None) = st.child.try_wait() {
                ready = st.ready;
                if let Some(v) = st.server_info.get("version").and_then(|v| v.as_str()) {
                    ver = v.to_string();
                }
                tools_cnt = st.tools.len();
            } else {
                st.ready = false;
                exited = Some(st.link.gen_id);
            }
        }
        if let Some(gen_id) = exited {
            // A program started by the child can keep its stdout open, so the reader may never end.
            let deadline = Instant::now() + LAST_OUTPUT_GRACE;
            while self.current_gen() == Some(gen_id) && Instant::now() < deadline {
                thread::sleep(Duration::from_millis(5));
            }
            self.retire(Some(gen_id), "Desktop Commander exited unexpectedly", None);
        }
        (ready, ver, tools_cnt, lock(&self.last_error).clone())
    }

    pub fn current_gen(&self) -> Option<u64> {
        lock(&self.state).as_ref().map(|st| st.link.gen_id)
    }

    pub fn build_meta(&self) -> Value {
        json!({
            "pc": self.hostname,
            "transport": self.transport,
        })
    }

    pub fn build_initialize_result(&self) -> Value {
        if let Some(ref st) = *lock(&self.state) {
            return json!({
                "protocolVersion": st.protocol_version,
                "capabilities": st.capabilities,
                "serverInfo": st.server_info,
                "_dkmt": self.build_meta(),
            });
        }
        json!({
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": { "tools": {} },
            "serverInfo": { "name": "desktop-commander", "version": "unknown" },
            "_dkmt": self.build_meta(),
        })
    }

    pub fn get_tools(&self) -> Vec<Value> {
        if let Some(ref st) = *lock(&self.state) {
            return st.tools.clone();
        }
        vec![list_devices_tool_schema()]
    }

    pub fn build_list_devices_result(&self) -> Value {
        let (ready, ver, _, _) = self.health_snapshot();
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
        if self.status_snapshot().0 && !self.shutting_down.load(Ordering::SeqCst) {
            return Ok(());
        }
        self.ensure_ready_in_turn()
    }

    /// Everything after the unlocked check. A caller that comes late must look again here:
    /// starting without looking would end the child another caller has just started.
    fn ensure_ready_in_turn(self: &Arc<Self>) -> Result<(), BridgeCallError> {
        let _turn = {
            let mut in_prog = lock(&self.init_lock);
            while *in_prog {
                in_prog = self.init_cv.wait(in_prog).unwrap_or_else(PoisonError::into_inner);
            }
            if self.shutting_down.load(Ordering::SeqCst) {
                return Err(BridgeCallError::not_executed("Bridge is shutting down", "bridge_init"));
            }
            if self.status_snapshot().0 {
                return Ok(());
            }
            *in_prog = true;
            StartTurn(self)
        };
        self.start_and_handshake()
    }

    /// End one generation (`None`: whichever runs now) and fail only its own requests.
    /// Does nothing when another generation runs already. `grace` lets the child exit by itself.
    fn retire(&self, gen_id: Option<u64>, reason: &str, grace: Option<Duration>) {
        let safe = self.sanitize(reason);
        let mut st = {
            let mut guard = lock(&self.state);
            match guard.take() {
                Some(st) if gen_id.is_none() || gen_id == Some(st.link.gen_id) => st,
                other => {
                    *guard = other;
                    return;
                }
            }
        };
        let gen_id = st.link.gen_id;
        if let Some(grace) = grace {
            let deadline = Instant::now() + grace;
            // try_lock: a writer blocked on a full pipe holds this until the child is gone.
            while Instant::now() < deadline {
                if let Ok(mut sin) = st.link.stdin.try_lock() {
                    let _ = sin.take();
                }
                if !matches!(st.child.try_wait(), Ok(None)) {
                    break;
                }
                thread::sleep(Duration::from_millis(20));
            }
        }
        let _ = st.child.kill();
        // Closed before the requests fail: a request added later then fails on its own write.
        let _ = lock(&st.link.stdin).take();
        *lock(&self.last_error) = safe.clone();
        let mut settled = Vec::new();
        {
            let mut p = lock(&self.pending);
            p.late.retain(|_, (g, token)| {
                if *g == gen_id {
                    settled.push(*token);
                }
                *g != gen_id
            });
            let ids: Vec<u64> = p.waiting.iter().filter(|(_, e)| e.gen_id == gen_id).map(|(id, _)| *id).collect();
            for entry in ids.iter().filter_map(|id| p.waiting.remove(id)) {
                settled.extend(entry.token);
                let err = if entry.stage == "bridge_init" {
                    BridgeCallError::not_executed(&safe, &entry.stage)
                } else {
                    BridgeCallError::unknown(&safe, &entry.stage)
                };
                let _ = entry.tx.send(Err(err));
            }
        }
        let _ = st.child.wait();
        // Only now can none of its writes happen any more.
        settled.into_iter().for_each(|t| self.report_settled(t));
    }

    fn report_settled(&self, token: u64) {
        if let Some(tx) = lock(&self.settled).as_ref() {
            let _ = tx.send(token);
        }
    }

    fn start_and_handshake(self: &Arc<Self>) -> Result<(), BridgeCallError> {
        self.retire(None, "Restarting Desktop Commander child", None);
        #[cfg(test)]
        if self.panic_on_start.swap(false, Ordering::SeqCst) {
            panic!("injected");
        }

        let mut cmd = Command::new(&self.node_exe);
        cmd.arg(&self.dc_entry)
            .arg("--no-onboarding")
            .current_dir(&self.cwd)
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
            *lock(&self.last_error) = safe.clone();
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
        let link = ChildLink {
            gen_id,
            stdin: Arc::new(Mutex::new(Some(stdin_pipe))),
        };

        #[cfg(test)]
        if let Some(hook) = lock(&self.before_store).take() {
            hook();
        }
        {
            let mut guard = lock(&self.state);
            // `close` sets the flag first and then empties `state`, so one of the two sees the child.
            if self.shutting_down.load(Ordering::SeqCst) {
                drop(guard);
                let _ = child.kill();
                let _ = child.wait();
                return Err(BridgeCallError::not_executed("Bridge is shutting down", "bridge_init"));
            }
            *guard = Some(ChildProcessState {
                link: link.clone(),
                child,
                ready: false,
                protocol_version: PROTOCOL_VERSION.to_string(),
                server_info: json!({ "name": "desktop-commander", "version": "unknown" }),
                capabilities: json!({ "tools": {} }),
                tools: vec![list_devices_tool_schema()],
            });
        }

        // NDJSON reader: splits on '\n' only, never on U+2028/U+2029.
        let end = ReaderEnd {
            bridge: Arc::downgrade(self),
            gen_id,
        };
        let reader_link = link.clone();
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
                if let Some(br) = end.bridge.upgrade() {
                    lock(&br.pulse).heard(gen_id);
                }
                while let Some(line) = lines.next_line() {
                    let Some(br) = end.bridge.upgrade() else {
                        return;
                    };
                    br.handle_child_line(&line, &reader_link);
                }
            }
            if let (Some(line), Some(br)) = (lines.take_rest(), end.bridge.upgrade()) {
                br.handle_child_line(&line, &reader_link);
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

        let ready = self.handshake(&link).map_err(|msg| {
            let safe = self.sanitize(&msg);
            self.retire(Some(gen_id), &safe, None);
            BridgeCallError::not_executed(safe, "bridge_init")
        });
        if ready.is_ok() {
            lock(&self.last_error).clear();
            self.watch(link);
        }
        ready
    }

    /// initialize -> notifications/initialized -> tools/list
    fn handshake(&self, link: &ChildLink) -> Result<(), String> {
        let ask = |method: &str, params: Value| -> Result<Value, String> {
            let mut resp = self
                .send_raw_request(link, method, params, INIT_TIMEOUT_MS, "bridge_init", None)
                .map_err(|e| e.message)?;
            match resp.get("error") {
                Some(err) => Err(format!("DC {} failed: {}", method, err)),
                None => Ok(resp.get_mut("result").map(Value::take).unwrap_or_else(|| json!({}))),
            }
        };
        let init = ask(
            "initialize",
            json!({
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": { "name": "dkmt-devtunnel-vscode", "version": VERSION }
            }),
        )?;
        self.send_notification(link, "notifications/initialized", json!({}));
        let tools = enrich_tools(ask("tools/list", json!({}))?.get("tools"));

        let mut guard = lock(&self.state);
        let Some(st) = guard.as_mut().filter(|st| st.link.gen_id == link.gen_id) else {
            return Err("Desktop Commander exited while starting".to_string());
        };
        if let Some(pv) = init.get("protocolVersion").and_then(|v| v.as_str()) {
            st.protocol_version = pv.to_string();
        }
        if let Some(si) = init.get("serverInfo").filter(|v| v.is_object()) {
            st.server_info = si.clone();
        }
        if let Some(cap) = init.get("capabilities").filter(|v| v.is_object()) {
            st.capabilities = cap.clone();
        }
        st.tools = tools;
        *lock(&self.pulse) = Pulse { gen_id: link.gen_id, ..Default::default() };
        st.ready = true;
        Ok(())
    }

    fn handle_child_line(&self, raw_line: &[u8], link: &ChildLink) {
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
                    if let Some(ref mut sin) = *lock(&link.stdin) {
                        let _ = sin.write_all(format!("{}\n", serialized).as_bytes());
                        let _ = sin.flush();
                    }
                }
            }
            return;
        }

        if let Some(resp_id) = id_opt.and_then(|v| v.as_u64()) {
            if obj.contains_key("result") || obj.contains_key("error") {
                let mut p = lock(&self.pending);
                let late = p.late.remove(&resp_id);
                let entry = p.waiting.remove(&resp_id);
                drop(p);
                if let Some(token) = late.map(|l| l.1).or(entry.as_ref().and_then(|e| e.token)) {
                    self.report_settled(token);
                }
                if let Some(entry) = entry {
                    let _ = entry.tx.send(Ok(msg));
                }
            }
        }
    }

    fn send_notification(&self, link: &ChildLink, method: &str, params: Value) {
        let payload = json!({ "jsonrpc": "2.0", "method": method, "params": params });
        if let Some(ref mut sin) = *lock(&link.stdin) {
            let _ = sin.write_all(format!("{}\n", payload).as_bytes());
            let _ = sin.flush();
        }
    }

    fn send_raw_request(
        &self,
        link: &ChildLink,
        method: &str,
        params: Value,
        timeout_ms: u64,
        stage: &str,
        token: Option<u64>,
    ) -> Result<Value, BridgeCallError> {
        let id = self.next_id.fetch_add(1, Ordering::SeqCst);
        let payload = json!({
            "jsonrpc": "2.0",
            "id": id,
            "method": method,
            "params": params,
        });
        let line = format!("{}\n", serde_json::to_string(&payload).unwrap_or_default());

        let (tx, rx) = mpsc::channel();
        // Added before the write: if the child dies right after reading the line, the outcome is
        // unknown. A failed write is reported as not executed below.
        lock(&self.pending).waiting.insert(
            id,
            PendingEntry {
                tx,
                gen_id: link.gen_id,
                stage: stage.to_string(),
                token,
            },
        );

        let write_res = match *lock(&link.stdin) {
            Some(ref mut sin) => sin.write_all(line.as_bytes()).and_then(|_| sin.flush()),
            None => Err(io::Error::new(
                io::ErrorKind::BrokenPipe,
                "Desktop Commander child is not running",
            )),
        };
        if let Err(e) = write_res {
            lock(&self.pending).waiting.remove(&id);
            token.into_iter().for_each(|t| self.report_settled(t));
            let st_name = if stage == "bridge_init" { stage } else { "bridge_write" };
            return Err(BridgeCallError::not_executed(
                self.sanitize(&format!("Failed writing to Desktop Commander stdin: {}", e)),
                st_name,
            ));
        }

        if let Ok(res) = rx.recv_timeout(Duration::from_millis(timeout_ms)) {
            return res;
        }
        {
            let mut p = lock(&self.pending);
            match p.waiting.remove(&id) {
                Some(PendingEntry { token: Some(t), .. }) => {
                    p.late.insert(id, (link.gen_id, t));
                }
                Some(_) => {}
                // The answer came in while this thread was giving up.
                None => {
                    if let Ok(res) = rx.recv_timeout(Duration::from_secs(1)) {
                        return res;
                    }
                }
            }
        }
        let msg = format!("Timeout waiting for {} after {}ms", method, timeout_ms);
        if stage == "bridge_init" {
            Err(BridgeCallError::not_executed(msg, stage))
        } else {
            Err(BridgeCallError::unknown(msg, stage))
        }
    }

    fn ready_link(&self) -> Result<ChildLink, BridgeCallError> {
        match *lock(&self.state) {
            Some(ref st) if st.ready => Ok(st.link.clone()),
            _ => Err(BridgeCallError::not_executed(
                "Desktop Commander child is not ready",
                "bridge_init",
            )),
        }
    }

    /// `token`: reported to the settled sink when this call is over, however late that is.
    pub fn call_tool(
        self: &Arc<Self>,
        name: &str,
        mut args: Map<String, Value>,
        token: Option<u64>,
    ) -> Result<Value, BridgeCallError> {
        self.ensure_ready()?;
        let link = self.ready_link()?;
        if let Some(why) = lock(&self.pulse).silence() {
            return Err(BridgeCallError::not_executed(why, "bridge_init"));
        }

        args.remove("deviceId");
        args.remove("_expectedComputer");

        let mut effective_ms = self.call_timeout_ms;
        if let Some(tm) = args.get("timeout_ms").and_then(|v| v.as_f64()) {
            if tm > 0.0 {
                effective_ms = effective_ms.max((tm.ceil() as u64) + 10_000);
            }
        }

        self.send_raw_request(
            &link,
            "tools/call",
            json!({ "name": name, "arguments": args }),
            effective_ms,
            "downstream_inflight",
            token,
        )
    }

    /// Programs still attached to a terminal session, one line each. Without a running child
    /// there are none, and none is started just to ask.
    pub fn list_sessions(&self, timeout: Duration) -> Result<Vec<String>, String> {
        if self.current_gen().is_none() {
            return Ok(Vec::new());
        }
        let link = self.ready_link().map_err(|e| e.message)?;
        let params = json!({ "name": "list_sessions", "arguments": {} });
        let ms = timeout.as_millis() as u64;
        let answer = self
            .send_raw_request(&link, "tools/call", params, ms, "downstream_inflight", None)
            .map_err(|e| e.message)?;
        let result = answer.get("result").filter(|r| r.get("isError") != Some(&Value::Bool(true)));
        let text = result
            .and_then(|r| r.pointer("/content/0/text"))
            .and_then(|t| t.as_str())
            .ok_or("list_sessions returned an error")?;
        let pids: Vec<String> =
            text.lines().map(str::trim).filter(|l| l.starts_with("PID:")).map(String::from).collect();
        if pids.is_empty() && !text.contains("No active sessions") {
            return Err("list_sessions returned an unknown format".to_string());
        }
        Ok(pids)
    }

    /// End the child although it runs; only for a caller that holds the sealed gate.
    pub fn stop_child(&self, reason: &str) {
        self.retire(None, reason, None);
    }

    pub fn close(&self) {
        self.shutting_down.store(true, Ordering::SeqCst);
        self.retire(None, "Bridge shutting down", Some(Duration::from_secs(5)));
    }
}

/// Start `dc_entry` once and end it again: shows that a host which must be replaced can be.
pub fn try_desktop_commander(dc_entry: PathBuf, secret: &str, limit: Duration) -> Result<(), String> {
    let bridge = DesktopCommanderBridge::new(dc_entry, 0, vec![secret.to_string()], "devtunnel")?;
    let (tx, rx) = mpsc::channel();
    let starting = {
        let bridge = Arc::clone(&bridge);
        thread::spawn(move || tx.send(bridge.ensure_ready().map_err(|e| e.message)))
    };
    let done = rx.recv_timeout(limit);
    bridge.close();
    let _ = starting.join();
    done.unwrap_or_else(|_| Err(format!("Desktop Commander did not start within {}s", limit.as_secs())))
}

/// A stand-in for Desktop Commander, driven by extra arguments and by files next to it.
#[cfg(test)]
pub mod fake {
    use super::*;

    const SCRIPT: &str = r#"
const fs = require('fs'), rl = require('readline').createInterface({ input: process.stdin });
// Holds stdout open for three minutes, or until the test has removed its folder.
const HOLD = "setInterval(() => require('fs').existsSync(process.argv[1]) || process.exit(), 500); setTimeout(() => process.exit(), 180000)";
const say = (id, text, isError) => console.log(JSON.stringify(
  { jsonrpc: '2.0', id, result: { content: [{ type: 'text', text }], ...(isError ? { isError } : {}) } }));
const work = {
  write_file: a => { a.mode === 'append' ? fs.appendFileSync(a.path, a.content) : fs.writeFileSync(a.path, a.content); return 'wrote ' + a.path; },
  write_pdf: a => { fs.writeFileSync(a.outputPath || a.path, a.content); return 'wrote ' + (a.outputPath || a.path); },
  edit_block: a => { fs.writeFileSync(a.file_path, fs.readFileSync(a.file_path, 'utf8').replace(a.old_string, a.new_string)); return 'edited'; },
  move_file: a => { fs.renameSync(a.source, a.destination); return 'moved'; },
  read_file: a => fs.readFileSync(a.path, 'utf8').slice(0, 100),
  get_file_info: a => 'size: ' + fs.statSync(a.path).size,
  echo: a => a.text,
};
// What a test asks of the whole program: files, so that they also work while it runs.
const has = f => fs.existsSync(__filename + f), mode = has('.mode') ? fs.readFileSync(__filename + '.mode', 'utf8') : '';
// Only the child that was running when it was muted stays mute.
try { fs.unlinkSync(__filename + '.mute'); } catch {}
fs.writeFileSync(__filename + '.pid', String(process.pid));
let dash;
if (mode) setInterval(() => {}, 1000);
rl.on('close', () => mode || process.exit(0));
rl.on('line', function hear(line) {
  if (has('.mute')) return setTimeout(hear, 20, line);
  const m = JSON.parse(line), p = m.params || {}, a = p.arguments || {};
  if (m.method === 'ping') return dash ||  console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, result: {} }));
  if (m.method === mode) return m.method === 'initialize' || console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, error: 'broken, key hush-hush' }));
  if (m.method === 'initialize') return console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, result: { serverInfo: { version: 'fake' } } }));
  if (m.method === 'tools/list') return console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, result: { tools: [{ name: 'write_file' }] } }));
  if (m.method !== 'tools/call') return;
  fs.appendFileSync(__filename + '.log', line + '\n');
  if (p.name === 'exit') return process.exit(1);
  if (p.name === 'dashes') return dash = setInterval(() => process.stdout.write('-'), 1);
  if (p.name === 'deaf') return process.stdin.pause(), setInterval(() => {}, 1e6);
  if (p.name === 'last_words') {
    const bye = JSON.stringify({ jsonrpc: '2.0', id: m.id, result: { content: [{ type: 'text', text: 'bye' }] } });
    return process.stdout.write('-\n'.repeat(30000) + bye + '\n', () => process.exit(1));
  }
  if (p.name === 'exit_keeping_stdout') {
    require('child_process').spawn(process.execPath, ['-e', HOLD, __filename], { stdio: ['ignore', 'inherit', 'ignore'], detached: true }).unref();
    return setTimeout(() => process.exit(1), 100);
  }
  if (p.name === 'list_sessions') {
    let t = 'No active sessions';
    try { t = fs.readFileSync(__filename + '.sessions', 'utf8'); } catch {}
    if (t === 'SLOW') return setTimeout(() => say(m.id, 'No active sessions'), 1500);
    return say(m.id, t, t === 'ERROR');
  }
  if (a.hang) return;
  if (p.name === 'get_file_info' && has('.info')) {
    const said = fs.readFileSync(__filename + '.info', 'utf8');
    return said && console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, ...JSON.parse(said) }));
  }
  setTimeout(function run() {
    if (a.until_gone && fs.existsSync(a.until_gone)) return setTimeout(run, 20);
    try {
      const out = a.outputPath || a.path;
      if (a.refuse && out.includes(a.refuse) || has('.deny') && a.path === fs.readFileSync(__filename + '.deny', 'utf8')) throw 'Path not allowed';
      if (a.tear) { fs.writeFileSync(out, 'n'); if (!a.raw_reply) throw 'disk full'; }
      if (a.drop_out) { try { fs.unlinkSync(out); } catch {} if (a.drop_out === 'dir') fs.mkdirSync(out); return say(m.id, 'wrote ' + out); }
      if (a.raw_reply) return console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, ...a.raw_reply }));
      const text = work[p.name](a);
      if (a.meddle) fs.writeFileSync(a.meddle, 'outside');
      say(m.id, text);
    } catch (e) { say(m.id, String(e), true); }
  }, a.late_ms || 0);
});
"#;

    /// A limit that only a broken program reaches, not a busy machine.
    pub const SLOW_MS: u64 = 60_000;

    pub struct Fake {
        pub bridge: Arc<DesktopCommanderBridge>,
        pub dir: PathBuf,
    }

    impl Fake {
        pub fn new(call_ms: u64) -> Self {
            static SEQ: AtomicU64 = AtomicU64::new(0);
            let n = SEQ.fetch_add(1, Ordering::SeqCst);
            let dir = env::temp_dir().join(format!("dkmt-fake-{}-{}", std::process::id(), n));
            fs::create_dir_all(&dir).unwrap();
            fs::write(dir.join("dc.js"), SCRIPT).unwrap();
            let bridge = DesktopCommanderBridge::new(dir.join("dc.js"), call_ms, vec![], "devtunnel");
            Self { bridge: bridge.unwrap(), dir }
        }

        pub fn sessions(&self, text: &str) {
            fs::write(self.dir.join("dc.js.sessions"), text).unwrap();
        }

        /// Another way to run, from the next start on: see `mode` in the script.
        pub fn mode(&self, mode: &str) {
            fs::write(self.dir.join("dc.js.mode"), mode).unwrap();
        }

        pub fn mute(&self, on: bool) {
            let flag = self.dir.join("dc.js.mute");
            if on { fs::write(flag, "").unwrap() } else { fs::remove_file(flag).unwrap() }
        }

        pub fn beats(&self, n: u32) {
            let link = self.bridge.ready_link().unwrap();
            for _ in 0..n {
                self.bridge.beat(&link);
            }
        }

        pub fn log(&self) -> String {
            fs::read_to_string(self.dir.join("dc.js.log")).unwrap_or_default()
        }
    }

    impl Drop for Fake {
        fn drop(&mut self) {
            self.bridge.close();
            let _ = fs::remove_dir_all(&self.dir);
        }
    }

    pub fn obj(v: Value) -> Map<String, Value> {
        v.as_object().cloned().unwrap_or_default()
    }

    pub fn wait_for(ok: impl Fn() -> bool) -> bool {
        let end = Instant::now() + Duration::from_millis(SLOW_MS);
        while !ok() {
            if Instant::now() > end {
                return false;
            }
            thread::sleep(Duration::from_millis(20));
        }
        true
    }
}

#[cfg(test)]
mod tests {
    use super::fake::{obj, wait_for, Fake, SLOW_MS};
    use super::*;

    fn text(r: Result<Value, BridgeCallError>) -> String {
        match r {
            Ok(v) => v.pointer("/result/content/0/text").and_then(|t| t.as_str()).unwrap_or("?").to_string(),
            Err(e) => format!("{} {}", e.executed.to_json(), e.message),
        }
    }

    fn echo(br: &Arc<DesktopCommanderBridge>) -> String {
        text(br.call_tool("echo", obj(json!({ "text": "hi" })), None))
    }

    /// Removes its file when dropped, so that a test that fails does not wait for `until_gone`.
    struct Held(PathBuf);

    impl Drop for Held {
        fn drop(&mut self) {
            let _ = fs::remove_file(&self.0);
        }
    }

    /// N1 and N2: neither a late starter nor the end of an old child disturbs the running one.
    #[test]
    fn a_running_child_is_left_alone() {
        let f = Fake::new(SLOW_MS);
        let br = &f.bridge;
        assert_eq!(echo(br), "hi");
        thread::scope(|s| {
            let held = Held(f.dir.join("hold"));
            fs::write(&held.0, "").unwrap();
            let args = obj(json!({ "text": "hi", "until_gone": held.0 }));
            let busy = s.spawn(|| text(br.call_tool("echo", args, None)));
            assert!(wait_for(|| lock(&br.pending).waiting.len() == 1));
            br.ensure_ready_in_turn().unwrap();
            br.retire(Some(0), "old generation", None);
            drop(held);
            assert_eq!(busy.join().unwrap(), "hi");
        });
        assert_eq!(br.current_gen(), Some(1));
        // A request that belongs to another generation keeps waiting when this one ends.
        let (tx, rx) = mpsc::channel();
        let other = PendingEntry { tx, gen_id: 9, stage: "x".into(), token: None };
        lock(&br.pending).waiting.insert(u64::MAX, other);
        br.retire(Some(1), "gone", None);
        assert!(rx.try_recv().is_err() && br.current_gen().is_none());
        assert_eq!(echo(br), "hi");
    }

    #[test]
    fn closing_during_a_start_leaves_no_child() {
        let f = Fake::new(SLOW_MS);
        let br = Arc::clone(&f.bridge);
        *lock(&f.bridge.before_store) = Some(Box::new(move || br.close()));
        assert!(echo(&f.bridge).contains("shutting down"));
        assert_eq!(f.bridge.current_gen(), None);
        *lock(&f.bridge.before_store) = None;
    }

    /// N3
    #[test]
    fn one_new_child_for_many_callers() {
        let f = Fake::new(SLOW_MS);
        let br = &f.bridge;
        for round in 1..=5 {
            assert_eq!(echo(br), "hi");
            assert_eq!(br.current_gen(), Some(round));
            assert!(text(br.call_tool("exit", Map::new(), None)).starts_with("\"unknown\""));
            thread::scope(|s| {
                let all: Vec<_> = (0..8).map(|_| s.spawn(|| echo(br))).collect();
                all.into_iter().for_each(|t| assert_eq!(t.join().unwrap(), "hi"));
            });
        }
    }

    /// N3: a status query that sees the exit first does not throw away the last answer.
    #[test]
    fn last_words_of_a_child_arrive() {
        let f = Fake::new(SLOW_MS);
        for round in 0..10 {
            thread::scope(|s| {
                let call = s.spawn(|| text(f.bridge.call_tool("last_words", Map::new(), None)));
                while !call.is_finished() {
                    f.bridge.status_snapshot();
                }
                assert_eq!(call.join().unwrap(), "bye", "round {round}");
            });
            // The next call must not reach a child that has answered and is about to exit.
            assert!(wait_for(|| !f.bridge.status_snapshot().0));
        }
    }

    #[test]
    fn a_dead_child_with_an_open_stdout_is_noticed() {
        let f = Fake::new(2 * SLOW_MS);
        thread::scope(|s| {
            f.bridge.ensure_ready().unwrap();
            let call = s.spawn(|| text(f.bridge.call_tool("exit_keeping_stdout", Map::new(), None)));
            assert!(wait_for(|| f.log().contains("exit_keeping")));
            let t0 = Instant::now();
            assert!(wait_for(|| !f.bridge.status_snapshot().0));
            assert!(call.join().unwrap().starts_with("\"unknown\""));
            // Neither the limit of the call nor the grandchild letting go of the pipe ended it.
            assert!(t0.elapsed() < Duration::from_millis(SLOW_MS + SLOW_MS / 2));
        });
    }

    fn gen_and_missed(br: &DesktopCommanderBridge) -> (Option<u64>, u32) {
        (br.current_gen(), lock(&br.pulse).missed)
    }

    /// T6 to T9: silent after three missed beats, and as before once the child answers.
    #[test]
    fn a_silent_child_is_reported_and_left_alone() {
        let f = Fake::new(SLOW_MS);
        let br = &f.bridge;
        assert_eq!(echo(br), "hi");
        f.mute(true);
        f.beats(3);
        assert!(br.health_snapshot().0);
        f.beats(1);
        let (ready, _, _, why) = br.health_snapshot();
        assert!(!ready && why.ends_with("for 45 s"), "{why}");
        let t0 = Instant::now();
        for _ in 0..10 {
            assert!(br.wait_for_ready_with_timeout(HEALTH_RECOVERY_WAIT_MS));
            assert!(br.build_list_devices_result().to_string().contains("Degraded"));
        }
        assert!(t0.elapsed() < Duration::from_secs(1));
        let e = br.call_tool("echo", obj(json!({ "text": "refused" })), None).unwrap_err();
        assert_eq!((e.executed.to_json(), e.stage.as_str()), (json!(false), "bridge_init"));
        f.mute(false);
        assert!(wait_for(|| br.health_snapshot().0));
        assert_eq!((br.health_snapshot().3.as_str(), br.current_gen()), ("", Some(1)));
        assert_eq!(echo(br), "hi");
        assert!(!f.log().contains("refused"));
        f.mute(true);
        f.beats(3);
        assert!(br.health_snapshot().0);
        assert_eq!(gen_and_missed(br), (Some(1), 2));
    }

    /// T10 and T16
    #[test]
    fn a_child_that_stays_silent_is_replaced() {
        let f = Fake::new(SLOW_MS);
        let br = &f.bridge;
        let (tx, settled) = mpsc::channel();
        br.set_settled_sink(tx);
        assert_eq!(echo(br), "hi");
        thread::scope(|s| {
            let call = s.spawn(|| text(br.call_tool("echo", obj(json!({ "hang": 1 })), Some(7))));
            assert!(wait_for(|| f.log().contains("hang")));
            f.mute(true);
            f.beats(40);
            assert_eq!(gen_and_missed(br), (Some(1), 39));
            f.beats(1);
            assert!(call.join().unwrap().starts_with("\"unknown\""));
        });
        assert_eq!((br.current_gen(), settled.try_iter().collect::<Vec<_>>()), (Some(2), vec![7]));
        assert_eq!(echo(br), "hi");
        f.mute(true);
        f.beats(3);
        lock(&br.pulse).heard(1);
        assert_eq!(gen_and_missed(br), (Some(2), 2));
    }

    /// T11: a very long answer on its way is not silence.
    #[test]
    fn bytes_without_a_line_end_count() {
        let f = Fake::new(200);
        let _ = f.bridge.call_tool("dashes", Map::new(), None);
        for _ in 0..50 {
            f.beats(1);
            assert!(wait_for(|| !lock(&f.bridge.pulse).waiting));
        }
        assert!(f.bridge.health_snapshot().0);
    }

    /// T12: a full pipe blocks whoever writes, but not the watch.
    #[test]
    fn a_child_that_stopped_reading_is_replaced() {
        let f = Fake::new(SLOW_MS);
        let br = &f.bridge;
        *lock(&br.beat_every) = Duration::from_millis(20);
        assert_eq!(echo(br), "hi");
        let stdin = Arc::clone(&lock(&br.state).as_ref().unwrap().link.stdin);
        // Written in one go: every later ping finds the pipe taken.
        let mut much = json!({ "id": 0, "method": "tools/call", "params": { "name": "deaf" } }).to_string() + "\n";
        much.push_str(&"x".repeat(4 << 20));
        thread::scope(|s| {
            s.spawn(|| lock(&stdin).as_mut().unwrap().write_all(much.as_bytes()));
            let replaced = wait_for(|| br.current_gen() > Some(1));
            br.stop_child("over");
            assert!(replaced);
        });
    }

    /// T13: the time a PC sleeps cannot be made here, but a count that reads no clock cannot see it.
    #[test]
    fn beats_are_counted_not_timed() {
        let code = include_str!("bridge.rs");
        let pulse = &code[code.find("struct Pulse {").unwrap()..code.find("struct ChildProcessState {").unwrap()];
        assert!(pulse.contains("fn beat(") && pulse.contains("fn heard(") && pulse.contains("fn silence("));
        for clock in ["Instant", "SystemTime", "elapsed"] {
            assert!(!pulse.contains(clock), "{clock}");
        }
    }

    /// T15
    #[test]
    fn one_watch_per_running_child() {
        let f = Fake::new(SLOW_MS);
        let br = &f.bridge;
        *lock(&br.beat_every) = Duration::from_millis(100);
        let watches = || Arc::strong_count(&br.beating) - 1;
        for _ in 0..3 {
            assert_eq!(echo(br), "hi");
            br.stop_child("again");
        }
        assert_eq!(echo(br), "hi");
        assert!(wait_for(|| watches() == 1));
        thread::sleep(Duration::from_millis(300));
        assert_eq!((watches(), br.current_gen()), (1, Some(4)));
        br.close();
        // At its next beat, and not after the 40 that would end it anyway.
        let t0 = Instant::now();
        assert!(wait_for(|| watches() == 0) && t0.elapsed() < Duration::from_secs(2));
    }

    #[test]
    fn a_panic_while_starting_frees_the_next_caller() {
        let f = Fake::new(SLOW_MS);
        f.bridge.panic_on_start.store(true, Ordering::SeqCst);
        let br = Arc::clone(&f.bridge);
        assert!(thread::spawn(move || br.ensure_ready()).join().is_err());
        let (tx, rx) = mpsc::channel();
        let br = Arc::clone(&f.bridge);
        thread::spawn(move || tx.send(echo(&br)));
        // Three requests of one limit each (`initialize`, `tools/list`, `echo`), and one more to spare.
        assert_eq!(rx.recv_timeout(Duration::from_millis(4 * SLOW_MS)).unwrap(), "hi");
    }
}
