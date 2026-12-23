use crate::config::{is_loopback_host, parse_basic_url, BasicUrl, IdentityError};
use base64::engine::general_purpose::STANDARD;
use base64::Engine as _;
use serde_json::Value;
use std::collections::HashMap;
use std::env;
use std::io::{self, BufRead, BufReader, Read, Write};
use std::net::{SocketAddr, TcpStream, ToSocketAddrs};
use std::sync::Mutex;
use std::time::{Duration, Instant};

pub const MAX_RESPONSE_BYTES: usize = 16 * 1024 * 1024;
pub const MAX_PROXY_HEADER_BYTES: usize = 64 * 1024;
const MAX_IDLE_AGE: Duration = Duration::from_secs(25);
const MAX_POOL_PER_HOST: usize = 6;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Stage {
    PreExec,
    PostSend,
    ClientNotExecuted,
}

impl Stage {
    pub fn as_str(self) -> &'static str {
        match self {
            Stage::PreExec => "pre_exec",
            Stage::PostSend => "post_send",
            Stage::ClientNotExecuted => "client_not_executed",
        }
    }
}

#[derive(Debug)]
pub struct HttpError {
    pub reason: String,
    pub stage: Stage,
    pub is_identity: bool,
    pub reused_socket: bool,
    pub got_response: bool,
}

impl HttpError {
    pub fn pre(reason: impl Into<String>) -> Self {
        Self {
            reason: reason.into(),
            stage: Stage::PreExec,
            is_identity: false,
            reused_socket: false,
            got_response: false,
        }
    }

    pub fn identity(reason: impl Into<String>) -> Self {
        Self {
            reason: reason.into(),
            stage: Stage::PreExec,
            is_identity: true,
            reused_socket: false,
            got_response: false,
        }
    }
}

#[derive(Debug, Clone)]
pub struct HttpResponse {
    pub status: u16,
    pub headers: HashMap<String, String>,
    pub body: Vec<u8>,
    pub reused_socket: bool,
}

enum StreamInner {
    Plain(TcpStream),
    #[cfg(windows)]
    Tls(schannel::tls_stream::TlsStream<TcpStream>),
    #[cfg(unix)]
    UnixTls(UnixOpenSslStream),
}

impl StreamInner {
    fn set_timeouts(&self, timeout: Option<Duration>) {
        match self {
            StreamInner::Plain(tcp) => {
                let _ = tcp.set_read_timeout(timeout);
                let _ = tcp.set_write_timeout(timeout);
            }
            #[cfg(windows)]
            StreamInner::Tls(tls) => {
                let _ = tls.get_ref().set_read_timeout(timeout);
                let _ = tls.get_ref().set_write_timeout(timeout);
            }
            #[cfg(unix)]
            StreamInner::UnixTls(tls) => {
                let _ = tls.tcp.set_read_timeout(timeout);
                let _ = tls.tcp.set_write_timeout(timeout);
            }
        }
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

#[cfg(unix)]
struct UnixOpenSslStream {
    tcp: TcpStream,
    ctx: *mut core::ffi::c_void,
    ssl: *mut core::ffi::c_void,
    api: &'static OpenSslApi,
}

#[cfg(unix)]
unsafe impl Send for UnixOpenSslStream {}

#[cfg(unix)]
impl UnixOpenSslStream {
    fn connect(host: &str, tcp: TcpStream) -> Result<Self, HttpError> {
        use std::ffi::CString;
        use std::os::unix::io::AsRawFd;

        let api = load_openssl_api()?;
        let c_host = CString::new(host).map_err(|_| HttpError::identity("Invalid hostname"))?;
        unsafe {
            let method = (api.tls_client_method)();
            if method.is_null() {
                return Err(HttpError::pre("connection_error: TlsMethodFailed"));
            }
            let ctx = (api.ssl_ctx_new)(method);
            if ctx.is_null() {
                return Err(HttpError::pre("connection_error: TlsCtxFailed"));
            }
            let _ = (api.ssl_ctx_set_default_verify_paths)(ctx);
            (api.ssl_ctx_set_verify)(ctx, 0x01, core::ptr::null()); // SSL_VERIFY_PEER

            let ssl = (api.ssl_new)(ctx);
            if ssl.is_null() {
                (api.ssl_ctx_free)(ctx);
                return Err(HttpError::pre("connection_error: TlsSslNewFailed"));
            }
            if (api.ssl_set_fd)(ssl, tcp.as_raw_fd()) != 1 {
                (api.ssl_free)(ssl);
                (api.ssl_ctx_free)(ctx);
                return Err(HttpError::pre("connection_error: TlsSetFdFailed"));
            }
            // SSL_CTRL_SET_TLSEXT_HOSTNAME = 55, TLSEXT_NAMETYPE_host_name = 0
            let _ = (api.ssl_ctrl)(ssl, 55, 0, c_host.as_ptr() as *mut core::ffi::c_void);
            let _ = (api.ssl_set1_host)(ssl, c_host.as_ptr());

            if (api.ssl_connect)(ssl) != 1 || (api.ssl_get_verify_result)(ssl) != 0 {
                (api.ssl_free)(ssl);
                (api.ssl_ctx_free)(ctx);
                return Err(HttpError::pre("connection_error: TlsHandshakeFailed"));
            }
            Ok(Self { tcp, ctx, ssl, api })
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
            (self.api.ssl_ctx_free)(self.ctx);
        }
    }
}

struct IdleConn {
    reader: BufReader<StreamInner>,
    last_used: Instant,
}

pub struct HttpPool {
    conns: Mutex<HashMap<String, Vec<IdleConn>>>,
}

impl Default for HttpPool {
    fn default() -> Self {
        Self::new()
    }
}

impl HttpPool {
    pub fn new() -> Self {
        Self {
            conns: Mutex::new(HashMap::new()),
        }
    }

    fn take_idle(&self, key: &str) -> Option<BufReader<StreamInner>> {
        let mut guard = self.conns.lock().ok()?;
        let list = guard.get_mut(key)?;
        while let Some(conn) = list.pop() {
            if conn.last_used.elapsed() <= MAX_IDLE_AGE {
                return Some(conn.reader);
            }
        }
        None
    }

    fn put_idle(&self, key: String, reader: BufReader<StreamInner>) {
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
                });
            }
        }
    }

    pub fn request(
        &self,
        method: &str,
        url: &str,
        headers: &[(String, String)],
        body: Option<&[u8]>,
        connect_timeout: Duration,
        read_timeout: Duration,
        expected_rpc_id: Option<&Value>,
        allow_stale_retry: bool,
    ) -> Result<HttpResponse, HttpError> {
        match self.request_once(
            method,
            url,
            headers,
            body,
            connect_timeout,
            read_timeout,
            expected_rpc_id,
            false,
        ) {
            Ok(resp) => Ok(resp),
            Err(err) => {
                let can_retry = (method.eq_ignore_ascii_case("GET") || allow_stale_retry)
                    && err.reused_socket
                    && !err.got_response
                    && !err.is_identity;
                if !can_retry {
                    return Err(err);
                }
                self.request_once(
                    method,
                    url,
                    headers,
                    body,
                    connect_timeout,
                    read_timeout,
                    expected_rpc_id,
                    true,
                )
            }
        }
    }

    #[allow(clippy::too_many_arguments)]
    fn request_once(
        &self,
        method: &str,
        url: &str,
        headers: &[(String, String)],
        body: Option<&[u8]>,
        connect_timeout: Duration,
        read_timeout: Duration,
        expected_rpc_id: Option<&Value>,
        force_fresh: bool,
    ) -> Result<HttpResponse, HttpError> {
        let parsed = parse_basic_url(url).map_err(|e| HttpError::identity(e.0))?;
        let proxy_opt = get_proxy_for_url(&parsed)?;
        let pool_key = format!(
            "{}://{}:{}|{}",
            parsed.scheme,
            parsed.host.to_ascii_lowercase(),
            parsed.port,
            proxy_opt.as_ref().map(|p| p.cache_key.as_str()).unwrap_or("direct")
        );

        let total_budget = read_timeout.max(connect_timeout);
        let deadline = Instant::now() + total_budget;

        let (mut reader, reused) = if !force_fresh {
            if let Some(idle) = self.take_idle(&pool_key) {
                (idle, true)
            } else {
                let fresh = open_stream(&parsed, proxy_opt.as_ref(), connect_timeout)?;
                (BufReader::with_capacity(32 * 1024, fresh), false)
            }
        } else {
            let fresh = open_stream(&parsed, proxy_opt.as_ref(), connect_timeout)?;
            (BufReader::with_capacity(32 * 1024, fresh), false)
        };

        let rem = remaining(deadline, Stage::PreExec, reused, false)?;
        reader.get_ref().set_timeouts(Some(rem));

        // Build HTTP/1.1 request bytes
        let request_target = if parsed.scheme == "http" && proxy_opt.is_some() {
            url.to_string()
        } else {
            parsed.path_and_query.clone()
        };
        let host_hdr = if (parsed.scheme == "https" && parsed.port == 443)
            || (parsed.scheme == "http" && parsed.port == 80)
        {
            if parsed.host.contains(':') {
                format!("[{}]", parsed.host)
            } else {
                parsed.host.clone()
            }
        } else if parsed.host.contains(':') {
            format!("[{}]:{}", parsed.host, parsed.port)
        } else {
            format!("{}:{}", parsed.host, parsed.port)
        };

        let mut req_buf = Vec::with_capacity(512 + body.map(|b| b.len()).unwrap_or(0));
        let _ = write!(
            req_buf,
            "{} {} HTTP/1.1\r\nHost: {}\r\nConnection: {}\r\n",
            method,
            request_target,
            host_hdr,
            if force_fresh { "close" } else { "keep-alive" }
        );
        if parsed.scheme == "http" {
            if let Some(px) = proxy_opt.as_ref() {
                if let Some(auth) = px.auth_header.as_ref() {
                    let _ = write!(req_buf, "Proxy-Authorization: {}\r\n", auth);
                }
            }
        }
        let mut has_cl = false;
        for (k, v) in headers {
            if k.eq_ignore_ascii_case("host") || k.eq_ignore_ascii_case("connection") {
                continue;
            }
            if k.eq_ignore_ascii_case("content-length") {
                has_cl = true;
            }
            let _ = write!(req_buf, "{}: {}\r\n", k, v);
        }
        if let Some(b) = body {
            if !has_cl {
                let _ = write!(req_buf, "Content-Length: {}\r\n", b.len());
            }
        }
        req_buf.extend_from_slice(b"\r\n");
        if let Some(b) = body {
            req_buf.extend_from_slice(b);
        }

        let is_post = method.eq_ignore_ascii_case("POST");
        let send_stage = if is_post { Stage::PostSend } else { Stage::PreExec };

        if let Err(e) = reader.get_mut().write_all(&req_buf).and_then(|_| reader.get_mut().flush()) {
            return Err(map_io_err(e, send_stage, reused, false));
        }

        // Read HTTP status line & headers
        let mut status_line = String::new();
        loop {
            let rem = remaining(deadline, send_stage, reused, false)?;
            reader.get_ref().set_timeouts(Some(rem));
            status_line.clear();
            let n = reader
                .read_line(&mut status_line)
                .map_err(|e| map_io_err(e, send_stage, reused, false))?;
            if n == 0 {
                return Err(HttpError {
                    reason: "connection_error: UnexpectedEof".to_string(),
                    stage: send_stage,
                    is_identity: false,
                    reused_socket: reused,
                    got_response: false,
                });
            }
            let trimmed = status_line.trim();
            if trimmed.is_empty() {
                continue;
            }
            break;
        }

        let mut parts = status_line.trim().splitn(3, ' ');
        let _http_ver = parts.next().unwrap_or("");
        let status: u16 = parts
            .next()
            .and_then(|s| s.parse::<u16>().ok())
            .ok_or_else(|| HttpError {
                reason: "invalid_http_status_line".to_string(),
                stage: send_stage,
                is_identity: false,
                reused_socket: reused,
                got_response: true,
            })?;

        let mut resp_headers: HashMap<String, String> = HashMap::new();
        let mut header_bytes = status_line.len();
        loop {
            let mut line = String::new();
            let rem = remaining(deadline, send_stage, reused, true)?;
            reader.get_ref().set_timeouts(Some(rem));
            let n = reader
                .read_line(&mut line)
                .map_err(|e| map_io_err(e, send_stage, reused, true))?;
            if n == 0 {
                return Err(HttpError {
                    reason: "connection_error: HeaderEof".to_string(),
                    stage: send_stage,
                    is_identity: false,
                    reused_socket: reused,
                    got_response: true,
                });
            }
            header_bytes += n;
            if header_bytes > MAX_PROXY_HEADER_BYTES {
                return Err(HttpError {
                    reason: "response_headers_too_large".to_string(),
                    stage: send_stage,
                    is_identity: false,
                    reused_socket: reused,
                    got_response: true,
                });
            }
            let t = line.trim_end_matches(&['\r', '\n'][..]);
            if t.is_empty() {
                break;
            }
            if let Some((k, v)) = t.split_once(':') {
                let kl = k.trim().to_ascii_lowercase();
                let vv = v.trim().to_string();
                resp_headers
                    .entry(kl)
                    .and_modify(|existing| {
                        existing.push_str(", ");
                        existing.push_str(&vv);
                    })
                    .or_insert(vv);
            }
        }

        // Refuse HTTP 3xx redirects at PreExec without following
        if (300..400).contains(&status) {
            return Ok(HttpResponse {
                status,
                headers: resp_headers,
                body: Vec::new(),
                reused_socket: reused,
            });
        }

        let content_type = resp_headers
            .get("content-type")
            .map(|s| s.split(';').next().unwrap_or("").trim().to_ascii_lowercase())
            .unwrap_or_default();
        let is_chunked = resp_headers
            .get("transfer-encoding")
            .is_some_and(|v| v.to_ascii_lowercase().contains("chunked"));
        let content_len = resp_headers
            .get("content-length")
            .and_then(|v| v.trim().parse::<usize>().ok());
        let conn_close = force_fresh
            || resp_headers
                .get("connection")
                .is_some_and(|v| v.to_ascii_lowercase().contains("close"));

        // Incremental SSE early return when expected_rpc_id is provided on 2xx text/event-stream
        if content_type == "text/event-stream"
            && (200..300).contains(&status)
            && expected_rpc_id.is_some()
        {
            let target_id = expected_rpc_id.unwrap();
            let matched_bytes = read_sse_early(&mut reader, is_chunked, deadline, target_id, reused)?;
            resp_headers.insert(
                "content-type".to_string(),
                "application/json; charset=utf-8".to_string(),
            );
            // Drop SSE stream after early match instead of returning half-drained stream to pool
            return Ok(HttpResponse {
                status,
                headers: resp_headers,
                body: matched_bytes,
                reused_socket: reused,
            });
        }

        let (body_bytes, clean_eof_for_keepalive) = if is_chunked {
            let b = read_chunked_body(&mut reader, deadline, send_stage, reused)?;
            (b, !conn_close)
        } else if let Some(cl) = content_len {
            if cl > MAX_RESPONSE_BYTES {
                return Err(HttpError {
                    reason: "response_body_too_large".to_string(),
                    stage: send_stage,
                    is_identity: false,
                    reused_socket: reused,
                    got_response: true,
                });
            }
            let mut buf = vec![0u8; cl];
            read_exact_deadline(&mut reader, &mut buf, deadline, send_stage, reused)?;
            (buf, !conn_close)
        } else if status == 204 || status == 304 {
            (Vec::new(), !conn_close)
        } else {
            let b = read_to_eof(&mut reader, deadline, send_stage, reused)?;
            (b, false)
        };

        if clean_eof_for_keepalive {
            self.put_idle(pool_key, reader);
        }

        Ok(HttpResponse {
            status,
            headers: resp_headers,
            body: body_bytes,
            reused_socket: reused,
        })
    }
}

struct ProxyConfig {
    host: String,
    port: u16,
    auth_header: Option<String>,
    cache_key: String,
}

fn percent_decode(input: &str) -> Result<String, IdentityError> {
    let bytes = input.as_bytes();
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'%' {
            if i + 2 >= bytes.len() {
                return Err(IdentityError("Invalid proxy percent-encoding".to_string()));
            }
            let hex = std::str::from_utf8(&bytes[i + 1..i + 3])
                .map_err(|_| IdentityError("Invalid proxy percent-encoding".to_string()))?;
            let val = u8::from_str_radix(hex, 16)
                .map_err(|_| IdentityError("Invalid proxy percent-encoding".to_string()))?;
            out.push(val);
            i += 3;
        } else {
            out.push(bytes[i]);
            i += 1;
        }
    }
    String::from_utf8(out).map_err(|_| IdentityError("Invalid UTF-8 in proxy credentials".to_string()))
}

pub fn validate_proxy_for_url(url: &str) -> Result<(), IdentityError> {
    let parsed = parse_basic_url(url)?;
    let _ = get_proxy_for_url(&parsed).map_err(|e| IdentityError(e.reason))?;
    Ok(())
}

fn should_bypass_proxy(host: &str, port: u16) -> bool {
    if is_loopback_host(host) {
        return true;
    }
    let no_proxy = env::var("NO_PROXY")
        .or_else(|_| env::var("no_proxy"))
        .unwrap_or_default();
    if no_proxy.trim().is_empty() {
        return false;
    }
    let host_l = host.trim().trim_start_matches('[').trim_end_matches(']').to_ascii_lowercase();
    for raw in no_proxy.split(',') {
        let entry = raw.trim().to_ascii_lowercase();
        if entry.is_empty() {
            continue;
        }
        if entry == "*" {
            return true;
        }
        let mut entry_host = entry.as_str();
        let mut entry_port: Option<u16> = None;
        if entry.starts_with('[') {
            if let Some(end) = entry.find(']') {
                entry_host = &entry[1..end];
                let rest = &entry[end + 1..];
                if let Some(ps) = rest.strip_prefix(':') {
                    if let Ok(p) = ps.parse::<u16>() {
                        entry_port = Some(p);
                    }
                }
            }
        } else if entry.matches(':').count() == 1 {
            if let Some((h, ps)) = entry.rsplit_once(':') {
                if let Ok(p) = ps.parse::<u16>() {
                    entry_host = h;
                    entry_port = Some(p);
                }
            }
        }
        if let Some(ep) = entry_port {
            if ep != port {
                continue;
            }
        }
        if let Some(suffix) = entry_host.strip_prefix('.') {
            if host_l == suffix || host_l.ends_with(entry_host) {
                return true;
            }
        } else if host_l == entry_host || host_l.ends_with(&format!(".{}", entry_host)) {
            return true;
        }
    }
    false
}

fn get_proxy_for_url(parsed: &BasicUrl) -> Result<Option<ProxyConfig>, HttpError> {
    if should_bypass_proxy(&parsed.host, parsed.port) {
        return Ok(None);
    }
    let raw_px = if parsed.scheme == "https" {
        env::var("HTTPS_PROXY")
            .ok()
            .filter(|s| !s.trim().is_empty())
            .or_else(|| env::var("https_proxy").ok().filter(|s| !s.trim().is_empty()))
            .or_else(|| env::var("HTTP_PROXY").ok().filter(|s| !s.trim().is_empty()))
            .or_else(|| env::var("http_proxy").ok().filter(|s| !s.trim().is_empty()))
    } else {
        env::var("HTTP_PROXY")
            .ok()
            .filter(|s| !s.trim().is_empty())
            .or_else(|| env::var("http_proxy").ok().filter(|s| !s.trim().is_empty()))
    };

    let Some(px_str) = raw_px else {
        return Ok(None);
    };
    let trimmed = px_str.trim();
    if trimmed.bytes().any(|b| b < 0x20 || b == 0x7f) {
        return Err(HttpError::identity("Invalid control character in proxy URL"));
    }
    let normalized = if trimmed.contains("://") {
        trimmed.to_string()
    } else {
        format!("http://{}", trimmed)
    };
    let px = parse_basic_url(&normalized).map_err(|_| HttpError::identity("Invalid proxy URL"))?;
    if px.scheme != "http" || px.has_fragment || px.has_query || px.path_and_query != "/" {
        return Err(HttpError::identity(
            "Invalid proxy URL (only plain http://host:port proxy supported)",
        ));
    }
    let auth_header = if let Some((u_raw, p_raw)) = px.userinfo {
        let u = percent_decode(&u_raw).map_err(|e| HttpError::identity(e.0))?;
        let p = percent_decode(&p_raw).map_err(|e| HttpError::identity(e.0))?;
        let b64 = STANDARD.encode(format!("{}:{}", u, p).as_bytes());
        Some(format!("Basic {}", b64))
    } else {
        None
    };
    let cache_key = format!("{}:{}", px.host.to_ascii_lowercase(), px.port);
    Ok(Some(ProxyConfig {
        host: px.host,
        port: px.port,
        auth_header,
        cache_key,
    }))
}

fn connect_tcp_timeout(host: &str, port: u16, timeout: Duration) -> Result<TcpStream, HttpError> {
    let addr_str = if host.contains(':') {
        format!("[{}]:{}", host, port)
    } else {
        format!("{}:{}", host, port)
    };
    let addrs: Vec<SocketAddr> = addr_str
        .to_socket_addrs()
        .map_err(|_| HttpError::pre("connection_error: DnsResolutionFailed"))?
        .collect();
    if addrs.is_empty() {
        return Err(HttpError::pre("connection_error: NoResolvedAddresses"));
    }
    let start = Instant::now();
    let mut last_err = None;
    for addr in addrs {
        let elapsed = start.elapsed();
        if elapsed >= timeout {
            return Err(HttpError::pre("devtunnel_timeout"));
        }
        let per_attempt = timeout.saturating_sub(elapsed);
        match TcpStream::connect_timeout(&addr, per_attempt) {
            Ok(sock) => {
                let _ = sock.set_nodelay(true);
                return Ok(sock);
            }
            Err(e) => last_err = Some(e),
        }
    }
    let e = last_err.unwrap();
    if e.kind() == io::ErrorKind::TimedOut {
        Err(HttpError::pre("devtunnel_timeout"))
    } else {
        Err(HttpError::pre(format!("connection_error: {:?}", e.kind())))
    }
}

fn open_stream(
    parsed: &BasicUrl,
    proxy: Option<&ProxyConfig>,
    connect_timeout: Duration,
) -> Result<StreamInner, HttpError> {
    let deadline = Instant::now() + connect_timeout;

    if parsed.scheme == "http" {
        let (h, p) = match proxy {
            Some(px) => (px.host.as_str(), px.port),
            None => (parsed.host.as_str(), parsed.port),
        };
        let tcp = connect_tcp_timeout(h, p, connect_timeout)?;
        return Ok(StreamInner::Plain(tcp));
    }

    // HTTPS (direct or via HTTP CONNECT proxy)
    let mut tcp = if let Some(px) = proxy {
        let mut s = connect_tcp_timeout(&px.host, px.port, connect_timeout)?;
        let rem = remaining(deadline, Stage::PreExec, false, false)?;
        let _ = s.set_read_timeout(Some(rem));
        let _ = s.set_write_timeout(Some(rem));

        let connect_target = if parsed.host.contains(':') {
            format!("[{}]:{}", parsed.host, parsed.port)
        } else {
            format!("{}:{}", parsed.host, parsed.port)
        };
        let mut req = format!(
            "CONNECT {} HTTP/1.1\r\nHost: {}\r\n",
            connect_target, connect_target
        );
        if let Some(auth) = px.auth_header.as_ref() {
            req.push_str(&format!("Proxy-Authorization: {}\r\n", auth));
        }
        req.push_str("\r\n");
        s.write_all(req.as_bytes())
            .and_then(|_| s.flush())
            .map_err(|e| map_io_err(e, Stage::PreExec, false, false))?;

        let mut hdr_buf = Vec::with_capacity(512);
        let mut byte = [0u8; 1];
        while !hdr_buf.ends_with(b"\r\n\r\n") {
            if hdr_buf.len() > MAX_PROXY_HEADER_BYTES {
                return Err(HttpError::pre("Proxy CONNECT response header too large"));
            }
            let rem = remaining(deadline, Stage::PreExec, false, false)?;
            let _ = s.set_read_timeout(Some(rem));
            let n = s
                .read(&mut byte)
                .map_err(|e| map_io_err(e, Stage::PreExec, false, false))?;
            if n == 0 {
                return Err(HttpError::pre("Proxy closed connection during CONNECT"));
            }
            hdr_buf.push(byte[0]);
        }
        let first_line = String::from_utf8_lossy(&hdr_buf);
        let status_line = first_line.lines().next().unwrap_or("");
        let code = status_line.split_whitespace().nth(1).unwrap_or("unknown");
        if code != "200" {
            return Err(HttpError::pre(format!("proxy_connect_http_{}", code)));
        }
        s
    } else {
        connect_tcp_timeout(&parsed.host, parsed.port, connect_timeout)?
    };

    let rem = remaining(deadline, Stage::PreExec, false, false)?;
    let _ = tcp.set_read_timeout(Some(rem));
    let _ = tcp.set_write_timeout(Some(rem));

    #[cfg(windows)]
    {
        use schannel::schannel_cred::{Direction, SchannelCred};
        use schannel::tls_stream::Builder;
        let cred = SchannelCred::builder()
            .acquire(Direction::Outbound)
            .map_err(|_| HttpError::pre("connection_error: TlsCredFailed"))?;
        let mut builder = Builder::new();
        builder.domain(&parsed.host);
        let tls = builder
            .connect(cred, tcp)
            .map_err(|_| HttpError::pre("connection_error: TlsHandshakeFailed"))?;
        Ok(StreamInner::Tls(tls))
    }

    #[cfg(unix)]
    {
        let tls = UnixOpenSslStream::connect(&parsed.host, tcp)?;
        Ok(StreamInner::UnixTls(tls))
    }

    #[cfg(not(any(windows, unix)))]
    {
        let _ = &tcp;
        Err(HttpError::pre("TLS unsupported on target platform"))
    }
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
            reason: "devtunnel_timeout".to_string(),
            stage,
            is_identity: false,
            reused_socket: reused,
            got_response,
        });
    }
    Ok(deadline - now)
}

fn map_io_err(e: io::Error, stage: Stage, reused: bool, got_response: bool) -> HttpError {
    let is_to = matches!(
        e.kind(),
        io::ErrorKind::TimedOut | io::ErrorKind::WouldBlock
    );
    HttpError {
        reason: if is_to {
            "devtunnel_timeout".to_string()
        } else {
            format!("connection_error: {:?}", e.kind())
        },
        stage,
        is_identity: false,
        reused_socket: reused,
        got_response,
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
                return Err(HttpError {
                    reason: "connection_error: UnexpectedEof".to_string(),
                    stage,
                    is_identity: false,
                    reused_socket: reused,
                    got_response: true,
                });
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
            return Err(HttpError {
                reason: "connection_error: ChunkEof".to_string(),
                stage,
                is_identity: false,
                reused_socket: reused,
                got_response: true,
            });
        }
        let size_hex = line.trim().split(';').next().unwrap_or("").trim();
        let chunk_len = usize::from_str_radix(size_hex, 16).map_err(|_| HttpError {
            reason: "invalid_chunk_size".to_string(),
            stage,
            is_identity: false,
            reused_socket: reused,
            got_response: true,
        })?;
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
        if out.len() + chunk_len > MAX_RESPONSE_BYTES {
            return Err(HttpError {
                reason: "response_body_too_large".to_string(),
                stage,
                is_identity: false,
                reused_socket: reused,
                got_response: true,
            });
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
    deadline: Instant,
    stage: Stage,
    reused: bool,
) -> Result<Vec<u8>, HttpError> {
    let mut out = Vec::new();
    let mut tmp = [0u8; 16 * 1024];
    loop {
        let rem = remaining(deadline, stage, reused, true)?;
        reader.get_ref().set_timeouts(Some(rem));
        match reader.read(&mut tmp) {
            Ok(0) => break,
            Ok(n) => {
                if out.len() + n > MAX_RESPONSE_BYTES {
                    return Err(HttpError {
                        reason: "response_body_too_large".to_string(),
                        stage,
                        is_identity: false,
                        reused_socket: reused,
                        got_response: true,
                    });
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
    if map.contains_key("method") {
        return false;
    }
    if !map.contains_key("result") && !map.contains_key("error") {
        return false;
    }
    map.get("id") == Some(expected_id)
}

fn read_sse_early(
    reader: &mut BufReader<StreamInner>,
    is_chunked: bool,
    deadline: Instant,
    expected_id: &Value,
    reused: bool,
) -> Result<Vec<u8>, HttpError> {
    let mut data_lines: Vec<String> = Vec::new();
    let mut total_bytes = 0usize;

    let try_flush = |lines: &mut Vec<String>| -> Option<Vec<u8>> {
        if lines.is_empty() {
            return None;
        }
        let joined = lines.join("\n");
        lines.clear();
        let trimmed = joined.trim();
        if trimmed.is_empty() || trimmed == "[DONE]" {
            return None;
        }
        let Ok(val) = serde_json::from_str::<Value>(trimmed) else {
            return None;
        };
        if matches_rpc_response(&val, expected_id) {
            return serde_json::to_vec(&val).ok();
        }
        None
    };

    if !is_chunked {
        let mut raw_line = Vec::new();
        loop {
            raw_line.clear();
            let rem = remaining(deadline, Stage::PostSend, reused, true)?;
            reader.get_ref().set_timeouts(Some(rem));
            let n = reader
                .read_until(b'\n', &mut raw_line)
                .map_err(|e| map_io_err(e, Stage::PostSend, reused, true))?;
            if n == 0 {
                break;
            }
            total_bytes += n;
            if total_bytes > MAX_RESPONSE_BYTES {
                return Err(HttpError {
                    reason: "response_body_too_large".to_string(),
                    stage: Stage::PostSend,
                    is_identity: false,
                    reused_socket: reused,
                    got_response: true,
                });
            }
            let s = String::from_utf8_lossy(&raw_line);
            let line = s.trim_end_matches(&['\r', '\n'][..]);
            if line.is_empty() {
                if let Some(found) = try_flush(&mut data_lines) {
                    return Ok(found);
                }
            } else if let Some(rest) = line.strip_prefix("data:") {
                let v = rest.strip_prefix(' ').unwrap_or(rest);
                data_lines.push(v.to_string());
            }
        }
    } else {
        // Incremental chunk-by-chunk SSE reader
        let mut line_buf: Vec<u8> = Vec::new();
        let mut chunk_hdr = String::new();
        loop {
            chunk_hdr.clear();
            let rem = remaining(deadline, Stage::PostSend, reused, true)?;
            reader.get_ref().set_timeouts(Some(rem));
            let n = reader
                .read_line(&mut chunk_hdr)
                .map_err(|e| map_io_err(e, Stage::PostSend, reused, true))?;
            if n == 0 {
                break;
            }
            let hex_part = chunk_hdr.trim().split(';').next().unwrap_or("").trim();
            let chunk_len = usize::from_str_radix(hex_part, 16).map_err(|_| HttpError {
                reason: "invalid_json_or_sse_response".to_string(),
                stage: Stage::PostSend,
                is_identity: false,
                reused_socket: reused,
                got_response: true,
            })?;
            if chunk_len == 0 {
                break;
            }
            total_bytes += chunk_len;
            if total_bytes > MAX_RESPONSE_BYTES {
                return Err(HttpError {
                    reason: "response_body_too_large".to_string(),
                    stage: Stage::PostSend,
                    is_identity: false,
                    reused_socket: reused,
                    got_response: true,
                });
            }
            let mut chunk_data = vec![0u8; chunk_len];
            read_exact_deadline(reader, &mut chunk_data, deadline, Stage::PostSend, reused)?;
            let mut crlf = [0u8; 2];
            read_exact_deadline(reader, &mut crlf, deadline, Stage::PostSend, reused)?;
            line_buf.extend_from_slice(&chunk_data);

            while let Some(pos) = line_buf.iter().position(|&b| b == b'\n') {
                let raw: Vec<u8> = line_buf.drain(..=pos).collect();
                let s = String::from_utf8_lossy(&raw);
                let line = s.trim_end_matches(&['\r', '\n'][..]);
                if line.is_empty() {
                    if let Some(found) = try_flush(&mut data_lines) {
                        return Ok(found);
                    }
                } else if let Some(rest) = line.strip_prefix("data:") {
                    let v = rest.strip_prefix(' ').unwrap_or(rest);
                    data_lines.push(v.to_string());
                }
            }
        }
    }

    if let Some(found) = try_flush(&mut data_lines) {
        return Ok(found);
    }
    Err(HttpError {
        reason: "invalid_json_or_sse_response".to_string(),
        stage: Stage::PostSend,
        is_identity: false,
        reused_socket: reused,
        got_response: true,
    })
}
