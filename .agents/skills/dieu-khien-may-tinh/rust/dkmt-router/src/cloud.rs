//! Optional cloud credential bundle: an encrypted `GWSC1` file that fills an empty `~/.dkmt` and
//! supplies rotated connect tokens on machines without the `devtunnel` CLI. Inactive, without any
//! network traffic, unless both a master key and a bundle location are configured.

use crate::config::*;
use crate::credstore::{decrypt, MAGIC, MAX_BLOB};
use crate::http_pool::{HttpPool, HttpReq, NetCtx};
use crate::osutil::{atomic_write_private, locks_intact, FileLock};
use crate::sha256::sha256;
use serde_json::{json, Value};
use std::fs;
use std::io::Read;
use std::path::{Component, Path, PathBuf};
use std::sync::{Arc, Mutex, MutexGuard, OnceLock};
use std::time::{Duration, Instant};

const REQUEST_TIMEOUT: Duration = Duration::from_secs(5);
/// Limit for the whole download, redirects included.
const TOTAL_TIMEOUT: Duration = Duration::from_secs(10);
const MAX_REDIRECTS: usize = 3;
/// A bundle fetched less than this long ago is reused instead of being downloaded again.
const REUSE_FOR: Duration = Duration::from_secs(15);
const GIT_REFUSAL: &str = "Refusing to materialize cloud credentials inside a Git repository; set DKMT_CONFIG_DIR outside Git";

#[derive(Debug, Clone, PartialEq)]
enum CloudSource {
    File(PathBuf),
    Url(String),
}

#[derive(Debug)]
struct Located {
    source: CloudSource,
    label: &'static str,
}

struct Bundle {
    rev: u64,
    updated_at: String,
    devices: Option<Value>,
    tunnels: Value,
    parsed: TunnelsConfig,
}

enum PullError {
    /// Nothing usable was downloaded: carry on without the bundle.
    Unavailable,
    /// A real bundle that cannot be trusted or used: stop.
    Invalid(IdentityError),
}

fn master_key(env: &EnvCtx) -> Option<&str> {
    if env.is_on("DKMT_DISABLE_CLOUD_CREDS") {
        return None;
    }
    if let Some(k) = env.get("DKMT_MASTER_KEY") {
        return Some(k.trim());
    }
    if env.is_on("DKMT_ALLOW_TL_MASTER_KEY") {
        return env.get("TL_MASTER_KEY").map(|k| k.trim());
    }
    None
}

/// HTTPS, or plain HTTP on loopback. Error texts never contain the URL.
fn check_url(raw: &str) -> Result<String, IdentityError> {
    let bad = |why: &str| IdentityError(format!("Invalid cloud bundle URL: {}", why));
    let url = raw.trim();
    assert_header_safe_ascii(url, "cloud bundle URL")?;
    let parsed = parse_basic_url(url).map_err(|_| bad("https:// address required"))?;
    if url.contains(' ') || parsed.userinfo.is_some() || parsed.has_fragment {
        return Err(bad("credentials, fragments and spaces are not allowed"));
    }
    if parsed.scheme != "https" && !is_loopback_host(&parsed.host) {
        return Err(bad("remote address must use https://"));
    }
    Ok(url.to_string())
}

fn drive_url(raw: &str) -> Result<String, IdentityError> {
    let id = raw.trim();
    let ok = (10..=128).contains(&id.len())
        && id.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-');
    if !ok {
        return Err(IdentityError("Invalid Google Drive file id for the cloud bundle".to_string()));
    }
    Ok(format!(
        "https://drive.usercontent.google.com/download?id={}&export=download&confirm=t",
        id
    ))
}

fn local_file(env: &EnvCtx, raw: &str) -> CloudSource {
    let raw = raw.trim();
    CloudSource::File(match raw.strip_prefix("~/").or_else(|| raw.strip_prefix("~\\")) {
        Some(rest) => env.home_dir().join(rest),
        None => PathBuf::from(raw),
    })
}

/// First configured bundle location, in the documented order.
fn locate(env: &EnvCtx, app: &AppConfig) -> Result<Option<Located>, IdentityError> {
    let found = |source, label| Ok(Some(Located { source, label }));
    if let Some(f) = env.get("DKMT_CREDS_FILE") {
        return found(local_file(env, f), "env:DKMT_CREDS_FILE");
    }
    if let Some(u) = env.get("DKMT_CREDS_URL") {
        return found(CloudSource::Url(check_url(u)?), "env:DKMT_CREDS_URL");
    }
    if let Some(id) = env.get("DKMT_CREDS_FILEID") {
        return found(CloudSource::Url(drive_url(id)?), "env:DKMT_CREDS_FILEID");
    }
    let c = &app.cloud_bundle;
    if !c.url.is_empty() {
        return found(CloudSource::Url(check_url(&c.url)?), "config.json");
    }
    if !c.gdrive_file_id.is_empty() {
        return found(CloudSource::Url(drive_url(&c.gdrive_file_id)?), "config.json");
    }
    if !c.file.is_empty() {
        return found(local_file(env, &c.file), "config.json");
    }

    const POINTER: &str = "references/cloud-bundle.json";
    let path = env.skill_dir().join("references").join("cloud-bundle.json");
    if !path.is_file() {
        return Ok(None);
    }
    let doc = load_json_file(&path, POINTER, false)?;
    if doc.get("version").and_then(|v| v.as_u64()) != Some(1) {
        return Err(IdentityError(format!("Unsupported version in {}", POINTER)));
    }
    let text = |k: &str| doc.get(k).and_then(|v| v.as_str()).unwrap_or("").trim().to_string();
    let (url, id) = (text("url"), text("gdriveFileId"));
    if !url.is_empty() {
        return found(CloudSource::Url(check_url(&url)?), POINTER);
    }
    if !id.is_empty() {
        return found(CloudSource::Url(drive_url(&id)?), POINTER);
    }
    Ok(None)
}

pub fn is_available(env: &EnvCtx, app: &AppConfig) -> bool {
    master_key(env).is_some() && matches!(locate(env, app), Ok(Some(_)))
}

/// True when `path` or any directory above it holds a `.git` entry, also after resolving links.
/// The path itself need not exist.
pub fn is_inside_git_repo(path: &Path) -> bool {
    let absolute = std::path::absolute(path).unwrap_or_else(|_| path.to_path_buf());
    // `missing/../repo` cannot be resolved by the file system, so `..` is also removed by hand.
    let mut plain = PathBuf::new();
    for part in absolute.components() {
        match part {
            Component::ParentDir => {
                plain.pop();
            }
            other => plain.push(other),
        }
    }
    let has_git = |p: &Path| p.ancestors().any(|d| d.join(".git").exists());
    let real = |p: &Path| p.ancestors().find_map(|d| fs::canonicalize(d).ok());
    has_git(&plain) || [&absolute, &plain].iter().any(|p| real(p).is_some_and(|r| has_git(&r)))
}

/// Target of a redirect. HTTPS only; loopback HTTP is accepted when the download started there.
fn redirect_target(from: &str, location: &str) -> Option<String> {
    let base = parse_basic_url(from).ok()?;
    let loc = location.trim().split('#').next().unwrap_or("");
    let authority = from.split("://").nth(1)?.split(['/', '?']).next()?;
    let next = if loc.contains("://") {
        loc.to_string()
    } else if let Some(rest) = loc.strip_prefix("//") {
        format!("{}://{}", base.scheme, rest)
    } else if loc.starts_with('/') {
        format!("{}://{}{}", base.scheme, authority, loc)
    } else {
        return None;
    };
    let checked = check_url(&next).ok()?;
    let plain = parse_basic_url(&checked).ok()?.scheme == "http";
    (!plain || base.scheme == "http").then_some(checked)
}

/// The only place that follows redirects: this request never carries any credential.
fn fetch_cloud_bundle_bytes(net: &NetCtx, url: &str) -> Result<Vec<u8>, String> {
    let deadline = Instant::now() + TOTAL_TIMEOUT;
    let headers = [
        ("Accept".to_string(), "application/octet-stream, */*".to_string()),
        ("User-Agent".to_string(), format!("dkmt-router/{}", VERSION)),
    ];
    let mut url = url.to_string();
    for _ in 0..=MAX_REDIRECTS {
        let left = deadline.saturating_duration_since(Instant::now()).min(REQUEST_TIMEOUT);
        if left.is_zero() {
            return Err("timeout".to_string());
        }
        let resp = HttpPool::new()
            .request(
                &HttpReq {
                    method: "GET",
                    url: &url,
                    headers: &headers,
                    body: None,
                    connect_timeout: left,
                    read_timeout: left,
                    expected_rpc_id: None,
                    allow_stale_retry: false,
                    max_body: MAX_BLOB,
                },
                net,
            )
            .map_err(|e| e.reason)?;
        match resp.status {
            200 => return Ok(resp.body),
            301 | 302 | 303 | 307 | 308 => {
                url = resp
                    .headers
                    .get("location")
                    .and_then(|l| redirect_target(&url, l))
                    .ok_or_else(|| format!("redirect_rejected_http_{}", resp.status))?;
            }
            code => return Err(format!("http_{}", code)),
        }
    }
    Err("too_many_redirects".to_string())
}

fn read_bundle_file(path: &Path) -> Result<Vec<u8>, String> {
    let mut out = Vec::new();
    fs::File::open(path)
        .and_then(|f| f.take(MAX_BLOB as u64 + 1).read_to_end(&mut out))
        .map_err(|e| format!("bundle file unreadable: {:?}", e.kind()))?;
    Ok(out)
}

fn parse_bundle(plain: &[u8]) -> Result<Bundle, IdentityError> {
    const LABEL: &str = "cloud bundle";
    let bad = |why: &str| IdentityError(format!("Invalid {}: {}", LABEL, why));
    let text = std::str::from_utf8(plain).map_err(|_| bad("not UTF-8"))?;
    let doc = load_json_text(text, LABEL, false)?;
    if doc.get("schema").and_then(|v| v.as_u64()) != Some(1) {
        return Err(bad("unsupported schema"));
    }
    let rev = doc
        .get("rev")
        .and_then(|v| v.as_u64())
        .filter(|r| *r >= 1)
        .ok_or_else(|| bad("rev must be a positive integer"))?;
    let devices = doc.get("devices").filter(|v| !v.is_null()).cloned();
    let known = devices.as_ref().map(parse_devices).transpose()?.unwrap_or_default();
    let tunnels = doc.get("tunnels").cloned().ok_or_else(|| bad("missing tunnels"))?;
    // An empty environment: the bundle must be valid by itself.
    let parsed = parse_tunnels(&EnvCtx::default(), &tunnels, "", &known)?;
    Ok(Bundle {
        rev,
        updated_at: doc.get("updatedAt").and_then(|v| v.as_str()).unwrap_or("").to_string(),
        devices,
        tunnels,
        parsed,
    })
}

struct LastPull {
    id: [u8; 32],
    at: Instant,
    outcome: Result<Arc<Bundle>, String>,
}

fn last_pull() -> MutexGuard<'static, Option<LastPull>> {
    static LAST: OnceLock<Mutex<Option<LastPull>>> = OnceLock::new();
    LAST.get_or_init(|| Mutex::new(None)).lock().unwrap_or_else(|e| e.into_inner())
}

/// Download, decrypt and validate. Parallel callers share one download, and so do calls that
/// follow within `REUSE_FOR`.
fn pull(env: &EnvCtx, app: &AppConfig, key: &str, at: &Located) -> Result<Arc<Bundle>, PullError> {
    let id = sha256(format!("{:?}\0{}", at.source, key).as_bytes());
    let mut last = last_pull();
    if let Some(p) = last.as_ref().filter(|p| p.id == id && p.at.elapsed() < REUSE_FOR) {
        return p.outcome.clone().map_err(|_| PullError::Unavailable);
    }
    let bytes = match &at.source {
        CloudSource::File(path) => read_bundle_file(path),
        CloudSource::Url(url) => {
            let net = NetCtx {
                env,
                app,
                alias: None,
            };
            fetch_cloud_bundle_bytes(&net, url)
        }
    };
    // A sign-in or error page is an outage, not a damaged bundle.
    let bytes = bytes.and_then(|b| match b.starts_with(MAGIC) {
        true => Ok(b),
        false => Err("the download is not a GWSC1 bundle".to_string()),
    });
    let outcome = match bytes {
        Err(why) => Err(why),
        Ok(blob) => {
            let plain = decrypt(&blob, key).map_err(|why| {
                PullError::Invalid(IdentityError(format!("Cannot decrypt cloud bundle: {}", why)))
            })?;
            Ok(Arc::new(parse_bundle(&plain).map_err(PullError::Invalid)?))
        }
    };
    *last = Some(LastPull {
        id,
        at: Instant::now(),
        outcome: outcome.clone(),
    });
    outcome.map_err(|_| PullError::Unavailable)
}

fn pretty(v: &Value) -> Vec<u8> {
    format!("{}\n", serde_json::to_string_pretty(v).unwrap_or_default()).into_bytes()
}

fn used_rev_in(dir: &Path) -> Option<u64> {
    let text = fs::read_to_string(dir.join("dkmt-cloud-state.json")).ok()?;
    serde_json::from_str::<Value>(text.strip_prefix('\u{feff}').unwrap_or(&text)).ok()?.get("rev")?.as_u64().filter(|&n| n >= 1)
}
fn used_rev(env: &EnvCtx) -> Option<u64> { used_rev_in(&env.config_dir()) }
fn older_err(bundle_rev: u64, used: u64) -> IdentityError {
    IdentityError(format!("The cloud bundle has revision {bundle_rev}, older than revision {used} that this computer has used, and is not used. To go back on purpose: dkmt-cloud-creds.py pull --allow-older"))
}

fn state_bytes(bundle: &Bundle) -> Vec<u8> {
    pretty(&json!({ "rev": bundle.rev, "updatedAt": bundle.updated_at, "fetchedAtEpoch": now_epoch_f64() as u64 }))
}
fn write_state(dir: &Path, bundle: &Bundle) -> std::io::Result<()> { atomic_write_private(&dir.join("dkmt-cloud-state.json"), &state_bytes(bundle)) }

fn path_present(p: &Path) -> std::io::Result<bool> {
    match fs::symlink_metadata(p) { Ok(_) => Ok(true), Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(false), Err(e) => Err(e) }
}
fn snap_existing(p: &Path) -> std::io::Result<Option<Vec<u8>>> {
    match fs::read(p) { Ok(b) => Ok(Some(b)), Err(e) if e.kind() == std::io::ErrorKind::NotFound && !path_present(p)? => Ok(None), Err(e) => Err(e) }
}
fn restore_bytes(path: &Path, old: Option<&[u8]>) {
    if !locks_intact(path) { return; }
    match old { Some(b) => { let _ = atomic_write_private(path, b); } None => { let _ = fs::remove_file(path); } }
}

/// State goes last under both locks so an uncommitted revision is never visible on disk.
fn materialize_with(env: &EnvCtx, bundle: &Bundle, mut write: impl FnMut(&Path, &[u8]) -> std::io::Result<()>) -> Result<(), Result<std::io::Error, IdentityError>> {
    let dir = env.config_dir();
    let (sf, df, target) = (dir.join("dkmt-cloud-state.json"), dir.join("devices.json"), dir.join("dkmt-devtunnels.json"));
    fs::create_dir_all(&dir).map_err(Ok)?;
    let (_sl, _lock) = (FileLock::acquire(&sf, Duration::from_secs(5)).map_err(Ok)?, FileLock::acquire(&target, Duration::from_secs(5)).map_err(Ok)?);
    if let Some(u) = used_rev_in(&dir).filter(|&u| bundle.rev < u) { return Err(Err(older_err(bundle.rev, u))); }
    for p in tunnel_file_candidates(env) { if path_present(&p).map_err(Ok)? { return Ok(()); } }
    let mut has_devs = false;
    if bundle.devices.is_some() { for p in device_file_candidates(env) { if path_present(&p).map_err(Ok)? { has_devs = true; break; } } }
    let write_devs = bundle.devices.as_ref().filter(|_| !has_devs);
    let (od, ot, os) = (if write_devs.is_some() { snap_existing(&df).map_err(Ok)? } else { None }, snap_existing(&target).map_err(Ok)?, snap_existing(&sf).map_err(Ok)?);
    let (mut w_df, mut w_target, mut w_sf) = (false, false, false);
    let res = (|| -> std::io::Result<()> {
        if let Some(devices) = write_devs { w_df = true; write(&df, &pretty(devices))?; }
        w_target = true; write(&target, &pretty(&bundle.tunnels))?;
        w_sf = true; write(&sf, &state_bytes(bundle))
    })();
    res.map_err(|e| { if w_sf { restore_bytes(&sf, os.as_deref()); } if w_target { restore_bytes(&target, ot.as_deref()); } if w_df { restore_bytes(&df, od.as_deref()); } Ok(e) })
}
fn materialize(env: &EnvCtx, bundle: &Bundle) -> Result<(), Result<std::io::Error, IdentityError>> { materialize_with(env, bundle, atomic_write_private) }

/// Fill an empty config directory from the bundle. Does nothing when tunnels are configured in
/// any other way, and only a bundle that is present but unusable is an error.
pub fn bootstrap(env: &EnvCtx, app: &AppConfig, files: &ConfigFiles) -> Result<(), IdentityError> {
    let Some(key) = master_key(env) else {
        return Ok(());
    };
    if files.tunnels.is_some()
        || env.get("DKMT_TUNNELS_JSON").is_some()
        || has_tunnel_url_variable(env)
        || tunnel_file_candidates(env).iter().any(|p| p.exists())
    {
        return Ok(());
    }
    let Some(at) = locate(env, app)? else {
        return Ok(());
    };
    if is_inside_git_repo(&env.config_dir()) {
        return Err(IdentityError(GIT_REFUSAL.to_string()));
    }
    match pull(env, app, key, &at) {
        Ok(bundle) => {
            if let Err(err) = materialize(env, &bundle) {
                let e = err.map_err(|older| older)?;
                if let Some(p) = last_pull().as_mut() {
                    p.outcome = Err(format!("cannot write to the config directory: {:?}", e.kind()));
                }
            }
            Ok(())
        }
        Err(PullError::Unavailable) => Ok(()),
        Err(PullError::Invalid(e)) => Err(e),
    }
}

/// A usable token for `tun` that differs from the current one, with the bundle it came from.
pub struct FreshToken {
    pub token: String,
    bundle: Arc<Bundle>,
}

pub fn fresh_token(env: &EnvCtx, app: &AppConfig, tun: &TunnelEntry) -> Option<FreshToken> {
    let key = master_key(env)?;
    if tun.direct || is_inside_git_repo(&env.config_dir()) {
        return None;
    }
    let at = locate(env, app).ok()??;
    let bundle = pull(env, app, key, &at).ok()?;
    let entry = bundle.parsed.tunnels.get(&tun.alias.to_ascii_lowercase())?;
    let usable = entry.url == tun.url
        && !entry.direct
        && !entry.token.is_empty()
        && entry.token != tun.token
        && !jwt_is_expiring(&entry.token, 0);
    let token = entry.token.clone();
    usable.then(|| FreshToken { token, bundle })
}

impl FreshToken {
    pub fn commit(&self, env: &EnvCtx, src: &str, alias: &str) -> bool {
        let dir = env.config_dir();
        if is_inside_git_repo(&dir) || fs::create_dir_all(&dir).is_err() { return false; }
        let Ok(_sl) = FileLock::acquire(&dir.join("dkmt-cloud-state.json"), Duration::from_secs(5)) else { return false; };
        if snap_existing(&dir.join("dkmt-cloud-state.json")).is_err() || used_rev_in(&dir).is_some_and(|u| self.bundle.rev < u) { return false; }
        if src.is_empty() { return write_state(&dir, &self.bundle).is_ok(); }
        let p = Path::new(src);
        if !p.is_file() || is_inside_git_repo(p) { return false; }
        let (Ok(_pl), Ok(old_src)) = (FileLock::acquire(p, Duration::from_secs(5)), fs::read(p)) else { return false; };
        let Some(mut root) = std::str::from_utf8(&old_src).ok().and_then(|s| serde_json::from_str::<Value>(s.strip_prefix('\u{feff}').unwrap_or(s)).ok()) else { return false; };
        let Some(entry) = root.get_mut("devices").and_then(|v| v.as_object_mut()).and_then(|m| m.iter_mut().find(|(k, _)| k.trim().eq_ignore_ascii_case(alias))).and_then(|(_, v)| v.as_object_mut()) else { return false; };
        entry.insert("token".to_string(), Value::String(self.token.clone()));
        atomic_write_private(p, &pretty(&root)).is_ok() && (write_state(&dir, &self.bundle).is_ok() || { restore_bytes(p, Some(&old_src)); false })
    }
}

/// `cloud_bundle` section of the doctor report, and a warning when the last download failed.
pub fn report(env: &EnvCtx, app: &AppConfig) -> (Value, Option<String>) {
    let located = locate(env, app);
    let warning = match &located {
        Err(e) => Some(e.0.clone()),
        Ok(_) => last_pull().as_ref().and_then(|p| p.outcome.as_ref().err().cloned()),
    };
    let label = located.as_ref().ok().and_then(|l| l.as_ref()).map(|l| l.label);
    let value = json!({
        "configured": label.is_some(),
        "has_master_key": master_key(env).is_some(),
        "source": label,
        "rev": used_rev(env),
    });
    (value, warning)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bundle_addresses() {
        for ok in ["https://a.example/x.enc?sig=1", "http://127.0.0.1:81/x", "http://[::1]:81/x"] {
            assert_eq!(check_url(ok).unwrap(), ok);
        }
        for bad in [
            "http://a.example/s3cret",
            "ftp://a.example/s3cret",
            "https://u:s3cret@a.example/",
            "https://a.example/#s3cret",
            "s3cret",
        ] {
            assert!(!check_url(bad).expect_err(bad).0.contains("s3cret"));
        }
        assert!(drive_url("abc_DEF-0123456789").unwrap().contains("id=abc_DEF-0123456789&"));
        for bad in ["short", "has space 0123", "a&b=0123456789", &"x".repeat(129)] {
            assert!(drive_url(bad).is_err());
        }
    }

    #[test]
    fn redirects_stay_on_https() {
        let https = "https://a.example:8443/d/x?id=1";
        let go = |to: &str| redirect_target(https, to);
        assert_eq!(go("https://b.example/y#f").unwrap(), "https://b.example/y");
        assert_eq!(go("/y").unwrap(), "https://a.example:8443/y");
        assert_eq!(go("//b.example/y").unwrap(), "https://b.example/y");
        assert!(go("http://b.example/y").is_none());
        assert!(go("http://127.0.0.1/y").is_none(), "a remote server must not reach loopback");
        assert!(go("file:///etc/passwd").is_none());
        assert!(redirect_target("http://127.0.0.1:1/x", "http://127.0.0.1:2/y").is_some());
        assert!(redirect_target("http://127.0.0.1:1/x", "http://b.example/y").is_none());
    }

    #[test]
    fn bundle_schema() {
        let ok = r#"{"schema":1,"rev":2,"updatedAt":"x","tunnels":{"devices":{}}}"#;
        assert_eq!(parse_bundle(ok.as_bytes()).ok().unwrap().rev, 2);
        for bad in [
            "[]",
            r#"{"schema":2,"rev":1,"tunnels":{}}"#,
            r#"{"schema":1,"rev":0,"tunnels":{}}"#,
            r#"{"schema":1,"rev":"1","tunnels":{}}"#,
            r#"{"schema":1,"rev":1}"#,
            r#"{"schema":1,"rev":1,"tunnels":[]}"#,
            r#"{"schema":1,"rev":1,"rev":2,"tunnels":{}}"#,
            r#"{"schema":1,"rev":1,"tunnels":{},"devices":[{"alias":"A"}]}"#,
        ] {
            assert!(parse_bundle(bad.as_bytes()).is_err(), "{bad}");
        }
    }

    #[test]
    fn git_guard_checks_every_ancestor() {
        let root = std::env::temp_dir().join(format!("dkmt-git-{}", std::process::id()));
        let deep = root.join("repo").join("a").join("b");
        fs::create_dir_all(&deep).unwrap();
        assert!(!is_inside_git_repo(&deep));
        fs::write(root.join("repo").join(".git"), "gitdir: elsewhere").unwrap();
        assert!(is_inside_git_repo(&deep));
        assert!(is_inside_git_repo(&deep.join("not").join("there")));
        assert!(is_inside_git_repo(&root.join("other").join("..").join("repo")));
        assert!(!is_inside_git_repo(&root.join("other")));
        fs::remove_dir_all(&root).unwrap();
    }

    #[test]
    fn state_rev_bom_and_order() {
        let dir = std::env::temp_dir().join(format!("dkmt-cld-{}", std::process::id()));
        let (sf, src) = (dir.join("dkmt-cloud-state.json"), dir.join("ext.json"));
        let _ = fs::remove_dir_all(&dir); fs::create_dir_all(&dir).unwrap();
        for s in [r#"{"rev":true}"#, "\u{feff}\u{feff}{\"rev\":5}"] { fs::write(&sf, s).unwrap(); assert_eq!(used_rev_in(&dir), None, "{s}"); }
        fs::write(&sf, "\u{feff}{\"rev\":5}").unwrap(); assert_eq!(used_rev_in(&dir), Some(5));
        let env: EnvCtx = serde_json::from_value(json!({ "vars": { "DKMT_CONFIG_DIR": &dir, "HOME": &dir, "USERPROFILE": &dir } })).unwrap();
        let b6 = Arc::new(parse_bundle(br#"{"schema":1,"rev":6,"updatedAt":"x","devices":{"version":2,"devices":[{"alias":"ME","name":"PC"}]},"tunnels":{"devices":{"ME":{"name":"PC","url":"https://abc-def-18765.asse.devtunnels.ms","token":"tok6"}}}}"#).unwrap());
        let ft = FreshToken { token: "tok6".into(), bundle: b6.clone() };
        fs::write(&src, "\u{feff}\u{feff}{\"devices\":{\"ME\":{\"token\":\"old\"}}}").unwrap(); assert!(!ft.commit(&env, src.to_str().unwrap(), "ME") && used_rev_in(&dir) == Some(5));
        fs::write(&src, "\u{feff}{\"devices\":{\"ME\":{\"token\":\"old\"}}}").unwrap(); assert!(ft.commit(&env, src.to_str().unwrap(), "ME") && used_rev_in(&dir) == Some(6));
        for init in [Some(5u64), None] {
            let _ = fs::remove_dir_all(&dir); fs::create_dir_all(&dir).unwrap();
            if let Some(v) = init { fs::write(&sf, format!(r#"{{"rev":{v}}}"#)).unwrap(); }
            let mut seq = Vec::new();
            materialize_with(&env, &b6, |p, b| { seq.push((p.file_name().unwrap().to_str().unwrap().to_string(), used_rev_in(&dir))); atomic_write_private(p, b) }).unwrap();
            assert_eq!(seq, [("devices.json".into(), init), ("dkmt-devtunnels.json".into(), init), ("dkmt-cloud-state.json".into(), init)]);
            assert_eq!(used_rev_in(&dir), Some(6));
        }
        let _ = fs::remove_dir_all(&dir); fs::create_dir_all(&dir).unwrap();
        let df = dir.join("devices.json"); fs::write(&df, b"keep-devs").unwrap();
        #[cfg(unix)] { use std::os::unix::fs::PermissionsExt; fs::set_permissions(&df, fs::Permissions::from_mode(0o000)).unwrap(); }
        assert!(materialize_with(&env, &b6, |p, b| if p == sf { Err(std::io::Error::new(std::io::ErrorKind::Other, "boom")) } else { atomic_write_private(p, b) }).is_err());
        assert!(!dir.join("dkmt-devtunnels.json").exists() && df.symlink_metadata().is_ok());
        fs::create_dir_all(sf.join("keep")).unwrap(); assert!(materialize(&env, &b6).is_err() && !dir.join("dkmt-devtunnels.json").exists() && df.symlink_metadata().is_ok());
        #[cfg(unix)] { use std::os::unix::fs::PermissionsExt; fs::set_permissions(&df, fs::Permissions::from_mode(0o600)).unwrap(); }
        assert_eq!(fs::read(&df).unwrap(), b"keep-devs");
        fs::remove_dir_all(&dir).unwrap();
    }
}
