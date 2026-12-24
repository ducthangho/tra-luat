//! Keep-alive HTTP/1.1 client: SChannel or dlopen'd OpenSSL, CONNECT proxies with automatic
//! direct fallback, negotiated gzip bodies, and errors that say whether the call may have run.

use crate::appconfig::AppConfig;
use crate::basics::{parse_basic_url, BasicUrl, EnvCtx, IdentityError, LineScanner};
use crate::gzip::{gunzip_limited, parse_content_encoding, ContentCoding, GunzipError};
use crate::netroute::{
    choose_route, connect_tcp, cooldown_clear, cooldown_mark, cooldown_remaining, ConnectTimings,
    ProxyRoute, Route,
};
use serde_json::Value;
use std::collections::HashMap;
use std::io::{self, BufRead, BufReader, Read, Write};
use std::net::TcpStream;
use std::sync::Mutex;
use std::time::{Duration, Instant};

pub const MAX_RESPONSE_BYTES: usize = 16 * 1024 * 1024;
pub const MAX_PROXY_HEADER_BYTES: usize = 64 * 1024;
const MAX_IDLE_AGE: Duration = Duration::from_secs(25);
const MAX_POOL_PER_HOST: usize = 6;

/// Routing context of one request.
#[derive(Clone, Copy)]
pub struct NetCtx<'a> {
    pub env: &'a EnvCtx,
    pub app: &'a AppConfig,
    pub alias: Option<&'a str>,
}

impl NetCtx<'_> {
    pub fn route(&self, url: &BasicUrl) -> Result<Route, IdentityError> {
        let settings = self.app.proxy_for(self.alias);
        choose_route(settings, self.env, &url.scheme, &url.host, url.port)
    }

    /// Fail early on a proxy configuration that could never work for `url`.
    pub fn check(&self, url: &str) -> Result<(), IdentityError> {
        self.route(&parse_basic_url(url)?).map(|_| ())
    }
}

pub struct HttpReq<'a> {
    pub method: &'a str,
    pub url: &'a str,
    pub headers: &'a [(String, String)],
    pub body: Option<&'a [u8]>,
    pub connect_timeout: Duration,
    pub read_timeout: Duration,
    pub expected_rpc_id: Option<&'a Value>,
    /// Repeat once on a fresh socket when a pooled one turned out dead. Read-only calls only.
    pub allow_stale_retry: bool,
    /// Largest accepted body, on the wire and after decoding.
    pub max_body: usize,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Stage {
    PreExec,
    PostSend,
    ClientNotExecuted,
}

#[derive(Debug)]
pub struct HttpError {
    pub reason: String,
    pub stage: Stage,
    pub is_identity: bool,
    pub reused_socket: bool,
    pub got_response: bool,
    /// Headers of an answer whose body could not be read.
    pub headers: HashMap<String, String>,
}

impl HttpError {
    pub fn pre(reason: impl Into<String>) -> Self {
        Self {
            reason: reason.into(),
            stage: Stage::PreExec,
            is_identity: false,
            reused_socket: false,
            got_response: false,
            headers: HashMap::new(),
        }
    }

    pub fn identity(reason: impl Into<String>) -> Self {
        Self {
            is_identity: true,
            ..Self::pre(reason)
        }
    }

    fn after_headers(reason: impl Into<String>, stage: Stage, reused: bool) -> Self {
        Self {
            stage,
            reused_socket: reused,
            got_response: true,
            ..Self::pre(reason)
        }
    }
}

#[derive(Clone)]
pub struct HttpResponse {
    pub status: u16,
    pub headers: HashMap<String, String>,
    pub body: Vec<u8>,
    /// Body size on the wire, before gzip decoding.
    pub wire_bytes: usize,
    pub gzipped: bool,
    /// Present only when this request opened the connection.
    pub timings: Option<ConnectTimings>,
    pub via: &'static str,
}

enum StreamInner {
    Plain(TcpStream),
    #[cfg(windows)]
    Tls(schannel::tls_stream::TlsStream<TcpStream>),
    #[cfg(unix)]
    UnixTls(UnixOpenSslStream),
}

impl StreamInner {
    fn tcp(&self) -> &TcpStream {
        match self {
            StreamInner::Plain(tcp) => tcp,
            #[cfg(windows)]
            StreamInner::Tls(tls) => tls.get_ref(),
            #[cfg(unix)]
            StreamInner::UnixTls(tls) => &tls.tcp,
        }
    }

    /// Non-blocking look at an idle socket. A closed peer would otherwise surface only after the
    /// request was written, which for a side-effect tool means a needless "outcome unknown".
    fn is_reusable(&self) -> bool {
        let tcp = self.tcp();
        if tcp.set_nonblocking(true).is_err() {
            return false;
        }
        let mut byte = [0u8; 1];
        let alive = match tcp.peek(&mut byte) {
            Ok(0) => false,
            // Unread TLS bytes may be a session ticket; a plaintext alert record means closing.
            Ok(_) => !matches!(self, StreamInner::Plain(_)) && byte[0] != 0x15,
            Err(e) => e.kind() == io::ErrorKind::WouldBlock,
        };
        tcp.set_nonblocking(false).is_ok() && alive
    }

    fn set_timeouts(&self, timeout: Option<Duration>) {
        let _ = self.tcp().set_read_timeout(timeout);
        let _ = self.tcp().set_write_timeout(timeout);
    }
}

impl Read for StreamInner {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        match self {
            StreamInner::Plain(s) => s.read(buf),
            #[cfg(windows)]
            StreamInner::Tls(s) => s.read(buf),
            #[cfg(unix)]
            StreamInner::UnixTls(s) => s.read(buf),
        }
    }
}

impl Write for StreamInner {
    fn write(&mut self, buf: &[u8]) -> io::Result<usize> {
        match self {
            StreamInner::Plain(s) => s.write(buf),
            #[cfg(windows)]
            StreamInner::Tls(s) => s.write(buf),
            #[cfg(unix)]
            StreamInner::UnixTls(s) => s.write(buf),
        }
    }

    fn flush(&mut self) -> io::Result<()> {
        match self {
            StreamInner::Plain(s) => s.flush(),
            #[cfg(windows)]
            StreamInner::Tls(s) => s.flush(),
            #[cfg(unix)]
            StreamInner::UnixTls(s) => s.flush(),
        }
    }
}

#[cfg(unix)]
struct OpenSslApi {
    tls_client_method: unsafe extern "C" fn() -> *const core::ffi::c_void,
    ssl_ctx_new: unsafe extern "C" fn(*const core::ffi::c_void) -> *mut core::ffi::c_void,
    ssl_ctx_free: unsafe extern "C" fn(*mut core::ffi::c_void),
    ssl_ctx_set_default_verify_paths: unsafe extern "C" fn(*mut core::ffi::c_void) -> i32,
    ssl_ctx_load_verify_locations: unsafe extern "C" fn(
        *mut core::ffi::c_void,
        *const core::ffi::c_char,
        *const core::ffi::c_char,
    ) -> i32,
    ssl_ctx_set_verify: unsafe extern "C" fn(*mut core::ffi::c_void, i32, *const core::ffi::c_void),
    ssl_new: unsafe extern "C" fn(*mut core::ffi::c_void) -> *mut core::ffi::c_void,
    ssl_free: unsafe extern "C" fn(*mut core::ffi::c_void),
    ssl_set_fd: unsafe extern "C" fn(*mut core::ffi::c_void, i32) -> i32,
    ssl_ctrl: unsafe extern "C" fn(*mut core::ffi::c_void, i32, isize, *mut core::ffi::c_void) -> isize,
    ssl_set1_host: unsafe extern "C" fn(*mut core::ffi::c_void, *const core::ffi::c_char) -> i32,
    ssl_connect: unsafe extern "C" fn(*mut core::ffi::c_void) -> i32,
    ssl_get_verify_result: unsafe extern "C" fn(*const core::ffi::c_void) -> isize,
    ssl_read: unsafe extern "C" fn(*mut core::ffi::c_void, *mut core::ffi::c_void, i32) -> i32,
    ssl_write: unsafe extern "C" fn(*mut core::ffi::c_void, *const core::ffi::c_void, i32) -> i32,
    ssl_shutdown: unsafe extern "C" fn(*mut core::ffi::c_void) -> i32,
}

#[cfg(unix)]
unsafe impl Send for OpenSslApi {}
#[cfg(unix)]
unsafe impl Sync for OpenSslApi {}

#[cfg(unix)]
fn load_openssl_api() -> Result<&'static OpenSslApi, HttpError> {
    use core::ffi::{c_char, c_void};
    use std::ffi::CString;
    use std::sync::OnceLock;

    #[link(name = "dl")]
    extern "C" {
        fn dlopen(filename: *const c_char, flags: i32) -> *mut c_void;
        fn dlsym(handle: *mut c_void, symbol: *const c_char) -> *mut c_void;
    }

    static API: OnceLock<Option<OpenSslApi>> = OnceLock::new();
    let opt = API.get_or_init(|| unsafe {
        let mut handle: *mut c_void = core::ptr::null_mut();
        for cand in ["libssl.so.3", "libssl.so.1.1", "libssl.so", "libssl.dylib"] {
            let cs = CString::new(cand).ok()?;
            handle = dlopen(cs.as_ptr(), 2); // RTLD_NOW = 2
            if !handle.is_null() {
                break;
            }
        }
        if handle.is_null() {
            return None;
        }
        macro_rules! sym {
            ($name:expr) => {{
                let cs = CString::new($name).ok()?;
                let p = dlsym(handle, cs.as_ptr());
                if p.is_null() {
                    return None;
                }
                core::mem::transmute(p)
            }};
        }
        Some(OpenSslApi {
            tls_client_method: sym!("TLS_client_method"),
            ssl_ctx_new: sym!("SSL_CTX_new"),
            ssl_ctx_free: sym!("SSL_CTX_free"),
            ssl_ctx_set_default_verify_paths: sym!("SSL_CTX_set_default_verify_paths"),
            ssl_ctx_load_verify_locations: sym!("SSL_CTX_load_verify_locations"),
            ssl_ctx_set_verify: sym!("SSL_CTX_set_verify"),
            ssl_new: sym!("SSL_new"),
            ssl_free: sym!("SSL_free"),
            ssl_set_fd: sym!("SSL_set_fd"),
            ssl_ctrl: sym!("SSL_ctrl"),
            ssl_set1_host: sym!("SSL_set1_host"),
            ssl_connect: sym!("SSL_connect"),
            ssl_get_verify_result: sym!("SSL_get_verify_result"),
            ssl_read: sym!("SSL_read"),
            ssl_write: sym!("SSL_write"),
            ssl_shutdown: sym!("SSL_shutdown"),
        })
    });
    opt.as_ref()
        .ok_or_else(|| HttpError::pre("connection_error: OpenSslLibraryNotFound"))
}

/// New verifying `SSL_CTX` with the default roots plus those in `extra_ca`, or 0.
#[cfg(unix)]
fn new_ssl_ctx(api: &OpenSslApi, extra_ca: Option<&std::ffi::CStr>) -> usize {
    // SAFETY: plain OpenSSL calls on a context this function has just created.
    unsafe {
        let method = (api.tls_client_method)();
        if method.is_null() {
            return 0;
        }
        let ctx = (api.ssl_ctx_new)(method);
        if ctx.is_null() {
            return 0;
        }
        let loaded = (api.ssl_ctx_set_default_verify_paths)(ctx) == 1
            && extra_ca.map_or(true, |path| {
                (api.ssl_ctx_load_verify_locations)(ctx, path.as_ptr(), core::ptr::null()) == 1
            });
        if !loaded {
            (api.ssl_ctx_free)(ctx);
            return 0;
        }
        (api.ssl_ctx_set_verify)(ctx, 0x01, core::ptr::null()); // SSL_VERIFY_PEER
        ctx as usize
    }
}

/// Default context of the process; it is never freed.
#[cfg(unix)]
fn shared_ssl_ctx(api: &'static OpenSslApi) -> Result<*mut core::ffi::c_void, HttpError> {
    static CTX: std::sync::OnceLock<usize> = std::sync::OnceLock::new();
    match *CTX.get_or_init(|| new_ssl_ctx(api, None)) {
        0 => Err(HttpError::pre("connection_error: TlsCtxFailed")),
        raw => Ok(raw as *mut core::ffi::c_void),
    }
}

/// Context for the caller's `SSL_CERT_FILE`. A daemon serves callers with different values, so
/// there is one context per file, replaced when the file changes. Contexts are never freed: other
/// threads may still be connecting with them.
#[cfg(unix)]
fn ssl_ctx_for(
    api: &'static OpenSslApi,
    cert_file: Option<&str>,
) -> Result<*mut core::ffi::c_void, HttpError> {
    static CTXS: std::sync::OnceLock<Mutex<HashMap<String, usize>>> = std::sync::OnceLock::new();
    let Some(path) = cert_file else {
        return shared_ssl_ctx(api);
    };
    // Like on Windows and in Python, an unreadable file adds no roots and is not an error.
    let Ok(meta) = std::fs::metadata(path) else {
        return shared_ssl_ctx(api);
    };
    let key = format!("{}|{}|{:?}", path, meta.len(), meta.modified().ok());
    let mut map = CTXS
        .get_or_init(|| Mutex::new(HashMap::new()))
        .lock()
        .unwrap_or_else(|e| e.into_inner());
    if let Some(raw) = map.get(&key) {
        return Ok(*raw as *mut core::ffi::c_void);
    }
    let raw = std::ffi::CString::new(path).map_or(0, |c| new_ssl_ctx(api, Some(&c)));
    if raw == 0 {
        return shared_ssl_ctx(api);
    }
    map.insert(key, raw);
    Ok(raw as *mut core::ffi::c_void)
}

#[cfg(unix)]
struct UnixOpenSslStream {
    tcp: TcpStream,
    ssl: *mut core::ffi::c_void,
    api: &'static OpenSslApi,
}

#[cfg(unix)]
unsafe impl Send for UnixOpenSslStream {}

#[cfg(unix)]
impl UnixOpenSslStream {
    fn connect(host: &str, tcp: TcpStream, cert_file: Option<&str>) -> Result<Self, HttpError> {
        use std::ffi::CString;
        use std::os::unix::io::AsRawFd;

        let api = load_openssl_api()?;
        let c_host = CString::new(host).map_err(|_| HttpError::identity("Invalid hostname"))?;
        unsafe {
            let ctx = ssl_ctx_for(api, cert_file)?;
            let ssl = (api.ssl_new)(ctx);
            if ssl.is_null() {
                return Err(HttpError::pre("connection_error: TlsSslNewFailed"));
            }
            if (api.ssl_set_fd)(ssl, tcp.as_raw_fd()) != 1 {
                (api.ssl_free)(ssl);
                return Err(HttpError::pre("connection_error: TlsSetFdFailed"));
            }
            // SSL_CTRL_SET_TLSEXT_HOSTNAME = 55, TLSEXT_NAMETYPE_host_name = 0
            let _ = (api.ssl_ctrl)(ssl, 55, 0, c_host.as_ptr() as *mut core::ffi::c_void);
            if (api.ssl_set1_host)(ssl, c_host.as_ptr()) != 1 {
                (api.ssl_free)(ssl);
                return Err(HttpError::pre("connection_error: TlsHostnameCheckUnavailable"));
            }

            if (api.ssl_connect)(ssl) != 1 || (api.ssl_get_verify_result)(ssl) != 0 {
                (api.ssl_free)(ssl);
                return Err(HttpError::pre("connection_error: TlsHandshakeFailed"));
            }
            Ok(Self { tcp, ssl, api })
        }
    }
}

#[cfg(unix)]
impl Read for UnixOpenSslStream {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        let len = buf.len().min(i32::MAX as usize) as i32;
        let ret = unsafe { (self.api.ssl_read)(self.ssl, buf.as_mut_ptr() as *mut _, len) };
        if ret > 0 {
            Ok(ret as usize)
        } else if ret == 0 {
            Ok(0)
        } else {
            let last = io::Error::last_os_error();
            if last.raw_os_error().unwrap_or(0) != 0 {
                Err(last)
            } else {
                Err(io::Error::new(io::ErrorKind::ConnectionReset, "SSL_read failed"))
            }
        }
    }
}

#[cfg(unix)]
impl Write for UnixOpenSslStream {
    fn write(&mut self, buf: &[u8]) -> io::Result<usize> {
        let len = buf.len().min(i32::MAX as usize) as i32;
        let ret = unsafe { (self.api.ssl_write)(self.ssl, buf.as_ptr() as *const _, len) };
        if ret > 0 {
            Ok(ret as usize)
        } else {
            let last = io::Error::last_os_error();
            if last.raw_os_error().unwrap_or(0) != 0 {
                Err(last)
            } else {
                Err(io::Error::new(io::ErrorKind::BrokenPipe, "SSL_write failed"))
            }
        }
    }

    fn flush(&mut self) -> io::Result<()> {
        self.tcp.flush()
    }
}

#[cfg(unix)]
impl Drop for UnixOpenSslStream {
    fn drop(&mut self) {
        unsafe {
            let _ = (self.api.ssl_shutdown)(self.ssl);
            (self.api.ssl_free)(self.ssl);
        }
    }
}

struct IdleConn {
    reader: BufReader<StreamInner>,
    last_used: Instant,
    via: &'static str,
}

/// Per computer on a channel: how many answers were lost, and when it last answered by name. A loss
/// forgets the time, and an answer to a request that began before the loss does not bring it back.
#[derive(Default)]
pub struct Heard(HashMap<String, (u64, Option<Instant>)>);

impl Heard {
    /// `url` is the base address, or `/health` or `/mcp` below it.
    pub fn entry(&mut self, url: &str, pc: &str) -> &mut (u64, Option<Instant>) {
        let base = url.trim_end_matches("/health").trim_end_matches("/mcp");
        self.0.entry(format!("{} {}", base, pc.to_ascii_lowercase())).or_default()
    }

    pub fn recently(&mut self, url: &str, pc: &str, now: Instant) -> bool {
        self.entry(url, pc).1.is_some_and(|at| now.saturating_duration_since(at) <= MAX_IDLE_AGE)
    }

    /// Outcome of a request that began after `began` losses.
    pub fn note(&mut self, url: &str, pc: &str, began: u64, named: bool, now: Instant) {
        let entry = self.entry(url, pc);
        if !named {
            *entry = (entry.0 + 1, None);
        } else if entry.0 == began {
            entry.1 = Some(now);
        }
    }
}

pub struct HttpPool {
    conns: Mutex<HashMap<String, Vec<IdleConn>>>,
    heard: Mutex<Heard>,
}

struct Opened {
    stream: StreamInner,
    timings: ConnectTimings,
    via: &'static str,
    key: String,
}

impl HttpPool {
    pub fn new() -> Self {
        Self {
            conns: Mutex::new(HashMap::new()),
            heard: Mutex::default(),
        }
    }

    pub fn heard(&self) -> std::sync::MutexGuard<'_, Heard> {
        self.heard.lock().unwrap_or_else(|e| e.into_inner())
    }

    fn take_idle(&self, key: &str) -> Option<IdleConn> {
        let mut guard = self.conns.lock().ok()?;
        let list = guard.get_mut(key)?;
        while let Some(conn) = list.pop() {
            if conn.last_used.elapsed() <= MAX_IDLE_AGE && conn.reader.get_ref().is_reusable() {
                return Some(conn);
            }
        }
        None
    }

    fn put_idle(&self, key: String, reader: BufReader<StreamInner>, via: &'static str) {
        if !reader.buffer().is_empty() {
            return;
        }
        if let Ok(mut guard) = self.conns.lock() {
            let list = guard.entry(key).or_default();
            list.retain(|c| c.last_used.elapsed() <= MAX_IDLE_AGE);
            if list.len() < MAX_POOL_PER_HOST {
                list.push(IdleConn {
                    reader,
                    last_used: Instant::now(),
                    via,
                });
            }
        }
    }

    pub fn request(&self, req: &HttpReq, net: &NetCtx) -> Result<HttpResponse, HttpError> {
        match self.request_once(req, net, false, true) {
            Err(err)
                if (req.method == "GET" || req.allow_stale_retry)
                    && err.reused_socket
                    && !err.got_response
                    && !err.is_identity =>
            {
                self.request_once(req, net, true, false)
            }
            other => other,
        }
    }

    /// On a new connection, which is kept for the next request.
    pub fn request_fresh(&self, req: &HttpReq, net: &NetCtx) -> Result<HttpResponse, HttpError> {
        self.request_once(req, net, true, true)
    }

    fn request_once(
        &self,
        req: &HttpReq,
        net: &NetCtx,
        fresh: bool,
        keep: bool,
    ) -> Result<HttpResponse, HttpError> {
        let parsed = parse_basic_url(req.url).map_err(|e| HttpError::identity(e.0))?;
        let route = net.route(&parsed).map_err(|e| HttpError::identity(e.0))?;
        let base_key = format!(
            "{}://{}:{}",
            parsed.scheme,
            parsed.host.to_ascii_lowercase(),
            parsed.port
        );
        let idle = if fresh {
            None
        } else {
            self.take_idle(&pool_key(&base_key, &route))
        };
        let (mut reader, reused, timings, via, key) = match idle {
            Some(c) => (c.reader, true, None, c.via, pool_key(&base_key, &route)),
            None => {
                let o = open_route(&parsed, &route, &base_key, req.connect_timeout, net)?;
                let reader = BufReader::with_capacity(64 * 1024, o.stream);
                (reader, false, Some(o.timings), o.via, o.key)
            }
        };

        // Connecting had its own budget; this one covers sending and the whole answer.
        let deadline = Instant::now() + req.read_timeout;
        reader.get_ref().set_timeouts(Some(req.read_timeout));

        let host = if parsed.host.contains(':') {
            format!("[{}]", parsed.host)
        } else {
            parsed.host.clone()
        };
        let default_port = if parsed.scheme == "https" { 443 } else { 80 };
        let host_hdr = if parsed.port == default_port {
            host
        } else {
            format!("{}:{}", host, parsed.port)
        };

        let mut req_buf = Vec::with_capacity(1024 + req.body.map(|b| b.len()).unwrap_or(0));
        let _ = write!(
            req_buf,
            "{} {} HTTP/1.1\r\nHost: {}\r\nConnection: {}\r\n",
            req.method,
            parsed.path_and_query,
            host_hdr,
            if keep { "keep-alive" } else { "close" }
        );
        for (k, v) in req.headers {
            let _ = write!(req_buf, "{}: {}\r\n", k, v);
        }
        if let Some(b) = req.body {
            let _ = write!(req_buf, "Content-Length: {}\r\n", b.len());
        }
        req_buf.extend_from_slice(b"\r\n");
        if let Some(b) = req.body {
            req_buf.extend_from_slice(b);
        }

        let send_stage = stage_after_send(req.method);
        let sent = {
            let w = reader.get_mut();
            w.write_all(&req_buf).and_then(|_| w.flush())
        };
        if let Err(e) = sent {
            return Err(map_io_err(e, send_stage, reused, false));
        }

        let mut status_line = String::new();
        while status_line.trim().is_empty() {
            let rem = remaining(deadline, send_stage, reused, false)?;
            reader.get_ref().set_timeouts(Some(rem));
            status_line.clear();
            let n = reader
                .read_line(&mut status_line)
                .map_err(|e| map_io_err(e, send_stage, reused, false))?;
            if n == 0 {
                return Err(HttpError {
                    got_response: false,
                    ..HttpError::after_headers("connection_error: UnexpectedEof", send_stage, reused)
                });
            }
        }
        let status: u16 = status_line
            .split_whitespace()
            .nth(1)
            .and_then(|s| s.parse().ok())
            .ok_or_else(|| {
                HttpError::after_headers("invalid_http_status_line", send_stage, reused)
            })?;

        let mut headers: HashMap<String, String> = HashMap::new();
        let mut header_bytes = status_line.len();
        loop {
            let mut line = String::new();
            let rem = remaining(deadline, send_stage, reused, true)?;
            reader.get_ref().set_timeouts(Some(rem));
            let n = reader
                .read_line(&mut line)
                .map_err(|e| map_io_err(e, send_stage, reused, true))?;
            if n == 0 {
                return Err(HttpError::after_headers(
                    "connection_error: HeaderEof",
                    send_stage,
                    reused,
                ));
            }
            header_bytes += n;
            if header_bytes > MAX_PROXY_HEADER_BYTES {
                return Err(HttpError::after_headers(
                    "response_headers_too_large",
                    send_stage,
                    reused,
                ));
            }
            let t = line.trim_end_matches(&['\r', '\n'][..]);
            if t.is_empty() {
                break;
            }
            if let Some((k, v)) = t.split_once(':') {
                let vv = v.trim();
                headers
                    .entry(k.trim().to_ascii_lowercase())
                    .and_modify(|existing| {
                        existing.push_str(", ");
                        existing.push_str(vv);
                    })
                    .or_insert_with(|| vv.to_string());
            }
        }

        if status_line.starts_with("HTTP/1.0") {
            headers.entry("connection".to_string()).or_insert_with(|| "close".to_string());
        }

        // Redirects are reported, never followed, so auth headers cannot leak to another host.
        let resp = HttpResponse {
            status,
            headers,
            body: Vec::new(),
            wire_bytes: 0,
            gzipped: false,
            timings,
            via,
        };
        let headers = resp.headers.clone();
        self.read_body(req, resp, reader, deadline, reused, keep, key)
            .map_err(|e| HttpError { headers, ..e })
    }

    #[allow(clippy::too_many_arguments)]
    fn read_body(
        &self,
        req: &HttpReq,
        mut resp: HttpResponse,
        mut reader: BufReader<StreamInner>,
        deadline: Instant,
        reused: bool,
        keep: bool,
        key: String,
    ) -> Result<HttpResponse, HttpError> {
        let status = resp.status;
        let send_stage = stage_after_send(req.method);
        let has = |name: &str, needle: &str| {
            resp.headers
                .get(name)
                .is_some_and(|v| v.to_ascii_lowercase().contains(needle))
        };
        let is_sse = resp
            .headers
            .get("content-type")
            .and_then(|s| s.split(';').next())
            .is_some_and(|m| m.trim().eq_ignore_ascii_case("text/event-stream"));
        let is_chunked = has("transfer-encoding", "chunked");
        let conn_close = !keep || has("connection", "close");
        let content_len = resp
            .headers
            .get("content-length")
            .and_then(|v| v.trim().parse::<usize>().ok());
        let coding = parse_content_encoding(resp.headers.get("content-encoding").map(|s| s.as_str()));

        // Return as soon as the matching SSE event arrives; the server may keep the stream open.
        if let Some(target_id) = req.expected_rpc_id {
            if is_sse && (200..300).contains(&status) && coding == ContentCoding::Identity {
                resp.body = read_sse_early(&mut reader, is_chunked, deadline, target_id, reused)?;
                resp.wire_bytes = resp.body.len();
                resp.headers.insert(
                    "content-type".to_string(),
                    "application/json; charset=utf-8".to_string(),
                );
                return Ok(resp);
            }
        }

        let (body, reusable) = if status == 204 || status == 304 {
            (Vec::new(), !conn_close)
        } else if is_chunked {
            (
                read_chunked_body(&mut reader, req.max_body, deadline, send_stage, reused)?,
                !conn_close,
            )
        } else if let Some(cl) = content_len {
            if cl > req.max_body {
                return Err(HttpError::after_headers(
                    "response_body_too_large",
                    send_stage,
                    reused,
                ));
            }
            let mut buf = vec![0u8; cl];
            read_exact_deadline(&mut reader, &mut buf, deadline, send_stage, reused)?;
            (buf, !conn_close)
        } else {
            (read_to_eof(&mut reader, req.max_body, deadline, send_stage, reused)?, false)
        };
        if reusable {
            self.put_idle(key, reader, resp.via);
        }

        resp.wire_bytes = body.len();
        resp.body = match coding {
            ContentCoding::Identity => body,
            ContentCoding::Gzip => {
                resp.gzipped = true;
                gunzip_limited(&body, req.max_body).map_err(|e| {
                    let reason = match e {
                        GunzipError::TooLarge => "response_body_too_large",
                        GunzipError::Corrupt => "invalid_gzip_response",
                    };
                    HttpError::after_headers(reason, send_stage, reused)
                })?
            }
            ContentCoding::Unsupported => {
                return Err(HttpError::after_headers(
                    "unsupported_content_encoding",
                    send_stage,
                    reused,
                ))
            }
        };
        Ok(resp)
    }
}

fn stage_after_send(method: &str) -> Stage {
    if method == "POST" {
        Stage::PostSend
    } else {
        Stage::PreExec
    }
}

fn direct_key(base: &str) -> String {
    format!("{}|direct", base)
}

fn proxy_key(base: &str, p: &ProxyRoute) -> String {
    format!("{}|{}", base, p.cache_key)
}

fn in_cooldown(p: &ProxyRoute) -> bool {
    p.may_go_direct && cooldown_remaining(&p.cache_key).is_some()
}

fn pool_key(base: &str, route: &Route) -> String {
    match route {
        Route::Proxy(p) if !in_cooldown(p) => proxy_key(base, p),
        _ => direct_key(base),
    }
}

enum ProxyFail {
    /// Network failure before the tunnel existed: `auto` mode may go direct.
    Unreachable(String),
    /// The proxy answered (for example 403/407) or TLS failed: never bypassed.
    Final(HttpError),
}

fn open_route(
    parsed: &BasicUrl,
    route: &Route,
    base: &str,
    connect_timeout: Duration,
    net: &NetCtx,
) -> Result<Opened, HttpError> {
    let direct = |via: &'static str| {
        let mut timings = ConnectTimings::default();
        let start = Instant::now();
        let tcp = connect_tcp(&parsed.host, parsed.port, connect_timeout, &mut timings)
            .map_err(HttpError::pre)?;
        let stream = finish_stream(parsed, tcp, start + connect_timeout, &mut timings, net)?;
        Ok(Opened {
            stream,
            timings,
            via,
            key: direct_key(base),
        })
    };
    let proxied = |p: &ProxyRoute| {
        let mut timings = ConnectTimings::default();
        let start = Instant::now();
        let tcp = connect_via_proxy(parsed, p, connect_timeout, &mut timings)?;
        cooldown_clear(&p.cache_key);
        let stream = finish_stream(parsed, tcp, start + connect_timeout, &mut timings, net)
            .map_err(ProxyFail::Final)?;
        Ok(Opened {
            stream,
            timings,
            via: "proxy",
            key: proxy_key(base, p),
        })
    };

    let p = match route {
        Route::Direct(_) => return direct("direct"),
        Route::Proxy(_) if parsed.scheme != "https" => {
            return Err(HttpError::identity("Remote endpoint must use https://"))
        }
        Route::Proxy(p) => p,
    };
    if in_cooldown(p) {
        let first = match direct("direct_proxy_cooldown") {
            Ok(o) => return Ok(o),
            Err(e) => e,
        };
        // Direct does not work either: give the proxy one more chance before giving up.
        return match proxied(p) {
            Ok(o) => Ok(o),
            Err(ProxyFail::Final(e)) => Err(e),
            Err(ProxyFail::Unreachable(_)) => {
                cooldown_mark(&p.cache_key, p.cooldown);
                Err(first)
            }
        };
    }
    match proxied(p) {
        Ok(o) => Ok(o),
        Err(ProxyFail::Final(e)) => Err(e),
        Err(ProxyFail::Unreachable(why)) if !p.may_go_direct => {
            Err(HttpError::pre(format!("proxy_unreachable: {}", why)))
        }
        Err(ProxyFail::Unreachable(_)) => {
            cooldown_mark(&p.cache_key, p.cooldown);
            direct("direct_after_proxy_failure").map_err(|mut e: HttpError| {
                e.reason = format!("{} (direct, after proxy_unreachable)", e.reason);
                e
            })
        }
    }
}

/// TCP to the proxy within its own short budget, then CONNECT within the remaining connect budget.
fn connect_via_proxy(
    parsed: &BasicUrl,
    p: &ProxyRoute,
    connect_timeout: Duration,
    timings: &mut ConnectTimings,
) -> Result<TcpStream, ProxyFail> {
    let budget = p.connect_timeout.min(connect_timeout);
    let deadline = Instant::now() + connect_timeout;
    let mut s =
        connect_tcp(&p.host, p.port, budget, timings).map_err(ProxyFail::Unreachable)?;
    let t0 = Instant::now();
    let host = if parsed.host.contains(':') {
        format!("[{}]:{}", parsed.host, parsed.port)
    } else {
        format!("{}:{}", parsed.host, parsed.port)
    };
    let mut req = format!("CONNECT {} HTTP/1.1\r\nHost: {}\r\n", host, host);
    if let Some(auth) = p.auth_header.as_ref() {
        req.push_str(&format!("Proxy-Authorization: {}\r\n", auth));
    }
    req.push_str("\r\n");
    let net_err = |e: io::Error| {
        ProxyFail::Unreachable(map_io_err(e, Stage::PreExec, false, false).reason)
    };
    let rem = || {
        remaining(deadline, Stage::PreExec, false, false)
            .map_err(|e| ProxyFail::Unreachable(e.reason))
    };
    let _ = s.set_write_timeout(Some(rem()?));
    s.write_all(req.as_bytes()).map_err(net_err)?;

    // One byte at a time: anything after the blank line already belongs to TLS.
    let mut hdr = Vec::with_capacity(512);
    let mut byte = [0u8; 1];
    while !hdr.ends_with(b"\r\n\r\n") {
        if hdr.len() > MAX_PROXY_HEADER_BYTES {
            return Err(ProxyFail::Final(HttpError::pre(
                "Proxy CONNECT response header too large",
            )));
        }
        let _ = s.set_read_timeout(Some(rem()?));
        match s.read(&mut byte).map_err(net_err)? {
            0 => {
                // A partial answer still counts as an answer from the proxy.
                let why = "Proxy closed connection during CONNECT";
                return Err(if hdr.is_empty() {
                    ProxyFail::Unreachable(why.to_string())
                } else {
                    ProxyFail::Final(HttpError::pre(why))
                });
            }
            _ => hdr.push(byte[0]),
        }
    }
    let text = String::from_utf8_lossy(&hdr);
    let code = text
        .lines()
        .next()
        .and_then(|l| l.split_whitespace().nth(1))
        .filter(|c| c.len() == 3 && c.bytes().all(|b| b.is_ascii_digit()))
        .unwrap_or("unknown");
    if code != "200" {
        return Err(ProxyFail::Final(HttpError::pre(format!(
            "proxy_connect_http_{}",
            code
        ))));
    }
    timings.proxy_ms = t0.elapsed().as_secs_f64() * 1000.0;
    Ok(s)
}

/// Outcome of probing a proxy for the UI: `Ok(ms)` or a short reason.
pub fn probe_proxy(target: &BasicUrl, p: &ProxyRoute, timeout: Duration) -> Result<f64, String> {
    let mut timings = ConnectTimings::default();
    match connect_via_proxy(target, p, timeout, &mut timings) {
        Ok(_) => Ok(timings.dns_ms + timings.tcp_ms + timings.proxy_ms),
        Err(ProxyFail::Unreachable(why)) => Err(format!("proxy_unreachable: {}", why)),
        Err(ProxyFail::Final(e)) => Err(e.reason),
    }
}

fn finish_stream(
    parsed: &BasicUrl,
    tcp: TcpStream,
    deadline: Instant,
    timings: &mut ConnectTimings,
    net: &NetCtx,
) -> Result<StreamInner, HttpError> {
    if parsed.scheme == "http" {
        return Ok(StreamInner::Plain(tcp));
    }
    let rem = remaining(deadline, Stage::PreExec, false, false)?;
    let _ = tcp.set_read_timeout(Some(rem));
    let _ = tcp.set_write_timeout(Some(rem));
    let t0 = Instant::now();
    let stream = tls_connect(&parsed.host, tcp, net)?;
    timings.tls_ms = t0.elapsed().as_secs_f64() * 1000.0;
    Ok(stream)
}

#[cfg(windows)]
fn tls_connect(host: &str, tcp: TcpStream, net: &NetCtx) -> Result<StreamInner, HttpError> {
    use schannel::schannel_cred::{Direction, SchannelCred};
    use schannel::tls_stream::Builder;
    use std::sync::OnceLock;

    // One shared credential handle lets SChannel resume TLS sessions between connections.
    static CRED: OnceLock<Option<SchannelCred>> = OnceLock::new();
    let cred = CRED
        .get_or_init(|| SchannelCred::builder().acquire(Direction::Outbound).ok())
        .clone();
    let cred = cred.ok_or_else(|| HttpError::pre("connection_error: TlsCredFailed"))?;
    let mut builder = Builder::new();
    builder.domain(host);
    if let Some(path) = net.env.get("SSL_CERT_FILE") {
        if let Some(store) = extra_roots(path) {
            builder.cert_store(store);
        }
    }
    builder
        .connect(cred, tcp)
        .map(StreamInner::Tls)
        .map_err(|_| HttpError::pre("connection_error: TlsHandshakeFailed"))
}

/// Extra trusted roots from `SSL_CERT_FILE`, matching what Python and OpenSSL do with it.
#[cfg(windows)]
fn extra_roots(path: &str) -> Option<schannel::cert_store::CertStore> {
    use base64::engine::general_purpose::STANDARD;
    use base64::Engine as _;
    let pem = std::fs::read_to_string(path).ok()?;
    let mut store = schannel::cert_store::Memory::new().ok()?;
    let mut added = 0;
    for block in pem.split("-----BEGIN CERTIFICATE-----").skip(1) {
        let body = block.split("-----END").next().unwrap_or("");
        let b64: String = body.chars().filter(|c| !c.is_whitespace()).collect();
        if let Ok(der) = STANDARD.decode(b64) {
            if store.add_encoded_certificate(&der).is_ok() {
                added += 1;
            }
        }
    }
    (added > 0).then(|| store.into_store())
}

#[cfg(unix)]
fn tls_connect(host: &str, tcp: TcpStream, net: &NetCtx) -> Result<StreamInner, HttpError> {
    UnixOpenSslStream::connect(host, tcp, net.env.get("SSL_CERT_FILE")).map(StreamInner::UnixTls)
}

#[cfg(not(any(windows, unix)))]
fn tls_connect(_host: &str, _tcp: TcpStream, _net: &NetCtx) -> Result<StreamInner, HttpError> {
    Err(HttpError::pre("TLS unsupported on target platform"))
}

fn remaining(
    deadline: Instant,
    stage: Stage,
    reused: bool,
    got_response: bool,
) -> Result<Duration, HttpError> {
    let now = Instant::now();
    if now >= deadline {
        return Err(HttpError {
            got_response,
            ..HttpError::after_headers("devtunnel_timeout", stage, reused)
        });
    }
    Ok(deadline - now)
}

fn map_io_err(e: io::Error, stage: Stage, reused: bool, got_response: bool) -> HttpError {
    let is_to = matches!(
        e.kind(),
        io::ErrorKind::TimedOut | io::ErrorKind::WouldBlock
    );
    let reason = if is_to {
        "devtunnel_timeout".to_string()
    } else {
        format!("connection_error: {:?}", e.kind())
    };
    HttpError {
        got_response,
        ..HttpError::after_headers(reason, stage, reused)
    }
}

fn read_exact_deadline(
    reader: &mut BufReader<StreamInner>,
    mut buf: &mut [u8],
    deadline: Instant,
    stage: Stage,
    reused: bool,
) -> Result<(), HttpError> {
    while !buf.is_empty() {
        let rem = remaining(deadline, stage, reused, true)?;
        reader.get_ref().set_timeouts(Some(rem));
        match reader.read(buf) {
            Ok(0) => {
                return Err(HttpError::after_headers("connection_error: UnexpectedEof", stage, reused));
            }
            Ok(n) => buf = &mut buf[n..],
            Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(e) => return Err(map_io_err(e, stage, reused, true)),
        }
    }
    Ok(())
}

fn read_chunked_body(
    reader: &mut BufReader<StreamInner>,
    limit: usize,
    deadline: Instant,
    stage: Stage,
    reused: bool,
) -> Result<Vec<u8>, HttpError> {
    let mut out = Vec::new();
    let mut line = String::new();
    loop {
        line.clear();
        let rem = remaining(deadline, stage, reused, true)?;
        reader.get_ref().set_timeouts(Some(rem));
        let n = reader
            .read_line(&mut line)
            .map_err(|e| map_io_err(e, stage, reused, true))?;
        if n == 0 {
            return Err(HttpError::after_headers("connection_error: ChunkEof", stage, reused));
        }
        let size_hex = line.trim().split(';').next().unwrap_or("").trim();
        let chunk_len = usize::from_str_radix(size_hex, 16)
            .map_err(|_| HttpError::after_headers("invalid_chunk_size", stage, reused))?;
        if chunk_len == 0 {
            // Drain trailer lines up to empty line
            loop {
                line.clear();
                let rem = remaining(deadline, stage, reused, true)?;
                reader.get_ref().set_timeouts(Some(rem));
                let tn = reader
                    .read_line(&mut line)
                    .map_err(|e| map_io_err(e, stage, reused, true))?;
                if tn == 0 || line.trim_end_matches(&['\r', '\n'][..]).is_empty() {
                    break;
                }
            }
            break;
        }
        if chunk_len > limit - out.len() {
            return Err(HttpError::after_headers("response_body_too_large", stage, reused));
        }
        let prev = out.len();
        out.resize(prev + chunk_len, 0);
        read_exact_deadline(reader, &mut out[prev..], deadline, stage, reused)?;
        let mut crlf = [0u8; 2];
        read_exact_deadline(reader, &mut crlf, deadline, stage, reused)?;
    }
    Ok(out)
}

fn read_to_eof(
    reader: &mut BufReader<StreamInner>,
    limit: usize,
    deadline: Instant,
    stage: Stage,
    reused: bool,
) -> Result<Vec<u8>, HttpError> {
    let mut out = Vec::new();
    let mut tmp = vec![0u8; 64 * 1024];
    loop {
        let rem = remaining(deadline, stage, reused, true)?;
        reader.get_ref().set_timeouts(Some(rem));
        match reader.read(&mut tmp) {
            Ok(0) => break,
            Ok(n) => {
                if out.len() + n > limit {
                    return Err(HttpError::after_headers("response_body_too_large", stage, reused));
                }
                out.extend_from_slice(&tmp[..n]);
            }
            Err(ref e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(e) => return Err(map_io_err(e, stage, reused, true)),
        }
    }
    Ok(out)
}

pub fn matches_rpc_response(obj: &Value, expected_id: &Value) -> bool {
    let Some(map) = obj.as_object() else {
        return false;
    };
    !map.contains_key("method")
        && (map.contains_key("result") || map.contains_key("error"))
        && map.get("id") == Some(expected_id)
}

/// Collects `data:` lines and yields the JSON-RPC response whose id matches.
struct SseMatcher<'a> {
    data: Vec<String>,
    expected_id: &'a Value,
}

impl SseMatcher<'_> {
    fn flush(&mut self) -> Option<Vec<u8>> {
        let joined = std::mem::take(&mut self.data).join("\n");
        let val = serde_json::from_str::<Value>(joined.trim()).ok()?;
        if matches_rpc_response(&val, self.expected_id) {
            return serde_json::to_vec(&val).ok();
        }
        None
    }

    fn line(&mut self, raw: &[u8]) -> Option<Vec<u8>> {
        let text = String::from_utf8_lossy(raw);
        let line = text.trim_end_matches(&['\r', '\n'][..]);
        if line.is_empty() {
            return self.flush();
        }
        if let Some(rest) = line.strip_prefix("data:") {
            self.data.push(rest.strip_prefix(' ').unwrap_or(rest).to_string());
        }
        None
    }
}

fn read_sse_early(
    reader: &mut BufReader<StreamInner>,
    is_chunked: bool,
    deadline: Instant,
    expected_id: &Value,
    reused: bool,
) -> Result<Vec<u8>, HttpError> {
    let fail = |why: &str| HttpError::after_headers(why, Stage::PostSend, reused);
    let mut matcher = SseMatcher {
        data: Vec::new(),
        expected_id,
    };
    let mut lines = LineScanner::default();
    let mut total = 0usize;
    let mut chunk_hdr = String::new();
    loop {
        let rem = remaining(deadline, Stage::PostSend, reused, true)?;
        reader.get_ref().set_timeouts(Some(rem));
        let mut want = usize::MAX;
        if is_chunked {
            chunk_hdr.clear();
            reader
                .read_line(&mut chunk_hdr)
                .map_err(|e| map_io_err(e, Stage::PostSend, reused, true))?;
            if chunk_hdr.is_empty() {
                break;
            }
            let hex = chunk_hdr.split(';').next().unwrap_or("").trim();
            want = usize::from_str_radix(hex, 16).map_err(|_| fail("invalid_json_or_sse_response"))?;
            if want == 0 {
                break;
            }
        }
        let mut eof = false;
        while want > 0 {
            let rem = remaining(deadline, Stage::PostSend, reused, true)?;
            reader.get_ref().set_timeouts(Some(rem));
            let n = {
                let avail = reader
                    .fill_buf()
                    .map_err(|e| map_io_err(e, Stage::PostSend, reused, true))?;
                let n = avail.len().min(want);
                lines.push(&avail[..n]);
                n
            };
            if n == 0 {
                eof = true;
                break;
            }
            reader.consume(n);
            want -= n;
            total += n;
            if total > MAX_RESPONSE_BYTES {
                return Err(fail("response_body_too_large"));
            }
            while let Some(line) = lines.next_line() {
                if let Some(found) = matcher.line(&line) {
                    return Ok(found);
                }
            }
        }
        if eof {
            break;
        }
        if is_chunked {
            let mut crlf = [0u8; 2];
            read_exact_deadline(reader, &mut crlf, deadline, Stage::PostSend, reused)?;
        }
    }
    let last = lines.take_rest().and_then(|l| matcher.line(&l));
    last.or_else(|| matcher.flush())
        .ok_or_else(|| fail("invalid_json_or_sse_response"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn who_was_heard_recently() {
        let (mcp, now, mut heard) = ("https://a.example/mcp", Instant::now(), Heard::default());
        heard.note(mcp, "PC-1", 0, true, now);
        assert!(heard.recently("https://a.example/health", "pc-1", now + Duration::from_secs(24)));
        assert!(!heard.recently(mcp, "PC-1", now + Duration::from_secs(26)));
        assert!(!heard.recently("https://b.example/mcp", "PC-1", now));
        assert!(!heard.recently(mcp, "PC-2", now));
        heard.note(mcp, "PC-1", 0, false, now);
        heard.note(mcp, "PC-1", 0, true, now);
        assert!(!heard.recently(mcp, "PC-1", now), "that request began before the loss");
        heard.note(mcp, "PC-1", 1, true, now);
        assert!(heard.recently(mcp, "PC-1", now));
    }
}
