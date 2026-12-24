#[allow(dead_code)]
#[path = "../../common/appconfig.rs"]
mod appconfig;
#[allow(dead_code)]
#[path = "../../common/basics.rs"]
mod basics;
mod bridge;
mod fileguard;
#[path = "../../common/gzip.rs"]
mod gzip;
mod http_server;
#[allow(dead_code)]
#[path = "../../common/netroute.rs"]
mod netroute;
#[path = "../../common/osutil.rs"]
mod osutil;
#[allow(dead_code)]
#[path = "../../common/sha256.rs"]
mod sha256;
mod supervisor;

use appconfig::{normalize_allowed_host, parse_transport_mode, AppConfig};
use basics::{version_with_build, EnvCtx};
use bridge::{find_desktop_commander_entry, DesktopCommanderBridge};
use http_server::{run_bridge_http_server, BridgeServerConfig};
use std::env;
use std::path::PathBuf;
use std::process::{self, Command};
use supervisor::{
    cmd_export_client_entry, cmd_refresh_token, cmd_start, cmd_stop, default_state_path,
    format_status_output, read_host_state, run_supervise_daemon, verify_microsoft_signature,
    HostOptions,
};

const USAGE: &str = "\
Usage:
  dkmt-hostd [bridge] [--port N] [--dc-entry PATH] [--secret STR] [--allow-no-secret]
             [--transport-mode devtunnel|direct] [--allowed-host HOST]...
             [--call-timeout-ms MS] [--max-body-bytes N]
  dkmt-hostd start [--port N] [--alias ALIAS] [--tunnel-id TID] [--state-path PATH]
             [--transport-mode devtunnel|direct] [--public-url HTTPS_URL] [--allowed-host HOST]...
  dkmt-hostd status|stop [--port N] [--state-path PATH] [--force]
             start and stop let running commands finish first; --force ends them
  dkmt-hostd refresh-token [--port N] [--alias ALIAS] [--state-path PATH] [--force-refresh]
  dkmt-hostd export-client-entry [--alias ALIAS] [--state-path PATH] [--include-secret]
  dkmt-hostd supervise [--port N] [--state-path PATH] [--dc-entry PATH] [--transport-mode MODE]
  dkmt-hostd verify-signature --path EXE
  dkmt-hostd ui [options of dkmt-router ui]";

fn fatal(msg: impl std::fmt::Display) -> ! {
    eprintln!("[dkmt-hostd] Error: {}", msg);
    process::exit(1);
}

#[derive(Default)]
struct Opts {
    host: HostOptions,
    port: Option<i64>,
    state_path: Option<PathBuf>,
    path: String,
    secret: Option<String>,
    include_secret: bool,
    force_refresh: bool,
    allow_no_secret: bool,
    call_timeout_ms: Option<i64>,
    max_body_bytes: Option<i64>,
}

fn parse_opts(args: &[String]) -> Opts {
    let mut o = Opts::default();
    let mut it = args.iter();
    while let Some(arg) = it.next() {
        let (name, inline) = match arg.split_once('=') {
            Some((n, v)) if n.starts_with("--") => (n, Some(v.to_string())),
            _ => (arg.as_str(), None),
        };
        let mut value = || {
            inline
                .clone()
                .or_else(|| it.next().cloned())
                .unwrap_or_else(|| fatal(format!("Missing value for {}", name)))
        };
        let number = |raw: String| -> i64 {
            raw.trim()
                .parse()
                .unwrap_or_else(|_| fatal(format!("Invalid number for {}", name)))
        };
        // The `-Name` forms are what devtunnel-host.ps1 users type.
        match name {
            "--port" | "-Port" => o.port = Some(number(value())),
            "--alias" | "-Alias" => o.host.alias = value(),
            "--tunnel-id" | "-TunnelId" => o.host.tunnel_id = value(),
            "--state-path" | "-StatePath" => o.state_path = Some(PathBuf::from(value())),
            "--dc-entry" => o.host.dc_entry = value(),
            "--transport-mode" => o.host.transport_mode = value(),
            "--public-url" => o.host.public_url = value(),
            "--allowed-host" => o.host.allowed_hosts.push(value()),
            "--path" => o.path = value(),
            "--secret" => o.secret = Some(value()),
            "--include-secret" | "-IncludeSecret" => o.include_secret = true,
            "--force" => o.host.force = true,
            "--force-refresh" | "-ForceRefresh" => o.force_refresh = true,
            "--allow-no-secret" => o.allow_no_secret = true,
            "--call-timeout-ms" => o.call_timeout_ms = Some(number(value())),
            "--max-body-bytes" => o.max_body_bytes = Some(number(value())),
            other => fatal(format!("Unknown option: {}", other)),
        }
    }
    o
}

fn env_number(key: &str) -> Option<i64> {
    env::var(key).ok().and_then(|s| s.trim().parse().ok())
}

fn main() {
    // `dkmt host ...` passes its own first word on.
    let args: Vec<String> = env::args().skip(1).enumerate().filter(|(i, a)| *i > 0 || a != "host").map(|x| x.1).collect();
    // Scrubbed first, so no child process can inherit the secret.
    let env_secret = env::var("DKMT_LOCAL_SECRET").unwrap_or_default();
    env::remove_var("DKMT_LOCAL_SECRET");

    let first = args.first().map(|s| s.as_str()).unwrap_or("bridge");
    match first {
        "--help" | "-h" | "help" => {
            println!("dkmt-hostd {}\n{}", version_with_build(), USAGE);
            return;
        }
        "--version" | "-V" => {
            println!("dkmt-hostd {}", version_with_build());
            return;
        }
        "ui" => delegate_ui(&args[1..]),
        _ => {}
    }
    let is_command = !first.starts_with('-');
    let mut o = parse_opts(if is_command { &args[args.len().min(1)..] } else { &args });
    if o.host.dc_entry.is_empty() {
        o.host.dc_entry = env::var("DKMT_DC_ENTRY").unwrap_or_default();
    }
    if first == "bridge" || !is_command {
        return run_bridge(o, env_secret);
    }

    let port = o.port.unwrap_or(18765);
    if !(1..=65535).contains(&port) {
        fatal(format!("Invalid port: {}", port));
    }
    o.host.port = port as u16;
    let state_path = o.state_path.clone().unwrap_or_else(default_state_path);
    let result = match first {
        "status" => Ok(format_status_output(
            read_host_state(&state_path).as_ref(),
            o.host.port,
        )),
        "start" => cmd_start(&o.host, &state_path),
        "stop" => cmd_stop(&state_path, o.host.port, o.host.force),
        "refresh-token" => cmd_refresh_token(&o.host, &state_path, o.force_refresh),
        "export-client-entry" => {
            cmd_export_client_entry(&o.host.alias, &state_path, o.include_secret)
        }
        "supervise" => run_supervise_daemon(&o.host, &state_path).map(|_| String::new()),
        "verify-signature" => {
            verify_microsoft_signature(&PathBuf::from(&o.path)).map(|_| "Valid".to_string())
        }
        other => Err(format!("Unknown command: {}", other)),
    };
    match result {
        Ok(out) if out.is_empty() => {}
        Ok(out) => println!("{}", out),
        Err(e) => fatal(e),
    }
}

/// The settings page lives in dkmt-router only, so there is a single surface to protect.
fn delegate_ui(args: &[String]) -> ! {
    let name = if cfg!(windows) { "dkmt-router.exe" } else { "dkmt-router" };
    let sibling = env::current_exe()
        .map(|p| p.with_file_name(name))
        .ok()
        .filter(|p| p.is_file());
    let router = sibling
        .or_else(|| osutil::find_executable(&EnvCtx::current().home_dir(), "dkmt-router"));
    let Some(router) = router else {
        fatal("dkmt-router not found next to dkmt-hostd or in PATH; build it with scripts/build-rust");
    };
    match Command::new(router).arg("ui").args(args).status() {
        Ok(st) => process::exit(st.code().unwrap_or(1)),
        Err(e) => fatal(format!("Failed starting dkmt-router ui: {}", e)),
    }
}

/// Foreground bridge, option-compatible with mcp-devtunnel-server.mjs.
fn run_bridge(o: Opts, env_secret: String) {
    let port = o.port.or_else(|| env_number("DKMT_MCP_PORT")).unwrap_or(18765);
    let call_timeout_ms = o
        .call_timeout_ms
        .or_else(|| env_number("DKMT_CALL_TIMEOUT_MS"))
        .unwrap_or(60_000);
    let max_body_bytes = o
        .max_body_bytes
        .or_else(|| env_number("DKMT_MAX_BODY_BYTES"))
        .unwrap_or(16 * 1024 * 1024);
    if !(0..=65535).contains(&port) {
        fatal(format!("Invalid port: {}", port));
    }
    if call_timeout_ms <= 0 || max_body_bytes <= 0 {
        fatal("Invalid timeout or max-body-bytes");
    }
    let cfg = AppConfig::load(&EnvCtx::current(), None).unwrap_or_else(|e| fatal(e));
    let mode = if o.host.transport_mode.is_empty() {
        cfg.host_transport_mode.as_str()
    } else {
        o.host.transport_mode.as_str()
    };
    let transport = parse_transport_mode(mode).unwrap_or_else(|e| fatal(e));
    let mut allowed_hosts = cfg.allowed_hosts.clone();
    for h in &o.host.allowed_hosts {
        allowed_hosts.push(normalize_allowed_host(h).unwrap_or_else(|e| fatal(e)));
    }
    let secret = o.secret.unwrap_or(env_secret);
    if transport == "direct" && !o.allow_no_secret && secret.len() < 32 {
        fatal("Direct mode requires a local secret of at least 32 characters");
    }

    let dc_entry = find_desktop_commander_entry(&o.host.dc_entry).unwrap_or_else(|e| fatal(e));
    let redact = if secret.is_empty() { Vec::new() } else { vec![secret.clone()] };
    let bridge = DesktopCommanderBridge::new(dc_entry, call_timeout_ms as u64, redact, transport)
        .unwrap_or_else(|e| fatal(e));
    let server = BridgeServerConfig {
        port: port as u16,
        secret,
        allow_no_secret: o.allow_no_secret,
        max_body_bytes: max_body_bytes as usize,
        allowed_hosts,
        compression: cfg.compression,
        min_bytes: cfg.min_bytes,
    };
    if let Err(e) = run_bridge_http_server(server, bridge) {
        fatal(e);
    }
}
