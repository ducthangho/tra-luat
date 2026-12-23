mod bridge;
mod http_server;
mod sha256;
mod supervisor;

use bridge::{find_desktop_commander_entry, DesktopCommanderBridge};
use http_server::{run_bridge_http_server, BridgeServerConfig};
use supervisor::{
    cmd_export_client_entry, cmd_refresh_token, cmd_start, cmd_stop, default_state_path,
    format_status_output, read_host_state, run_supervise_daemon,
};
use std::env;
use std::path::PathBuf;
use std::process;

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();

    // Immediately scrub DKMT_LOCAL_SECRET from process env so child processes never inherit it
    let env_secret = env::var("DKMT_LOCAL_SECRET").unwrap_or_default();
    env::remove_var("DKMT_LOCAL_SECRET");

    if args.first().is_some_and(|a| a == "--help" || a == "-h") {
        println!(
            "dkmt-hostd 4.1.0 (Rust MCP HTTP<->Stdio Bridge & DevTunnel Host Supervisor)\n\
             Usage:\n  \
               dkmt-hostd [bridge] [--port N] [--dc-entry PATH] [--secret STR] [--allow-no-secret] [--call-timeout-ms MS] [--max-body-bytes N]\n  \
               dkmt-hostd start [--port N] [--alias ALIAS] [--tunnel-id TID] [--state-path PATH]\n  \
               dkmt-hostd status [--port N] [--state-path PATH]\n  \
               dkmt-hostd stop [--port N] [--state-path PATH]\n  \
               dkmt-hostd refresh-token [--port N] [--alias ALIAS] [--state-path PATH] [--force-refresh]\n  \
               dkmt-hostd export-client-entry [--alias ALIAS] [--state-path PATH] [--include-secret]\n  \
               dkmt-hostd supervise [--port N] [--state-path PATH] [--dc-entry PATH]"
        );
        process::exit(0);
    }

    let first = args.first().map(|s| s.as_str()).unwrap_or("bridge");
    if matches!(
        first,
        "start" | "status" | "stop" | "refresh-token" | "export-client-entry" | "supervise"
    ) {
        let mut port: u16 = 18765;
        let mut alias = String::new();
        let mut tunnel_id = String::new();
        let mut state_path: Option<PathBuf> = None;
        let mut dc_entry = env::var("DKMT_DC_ENTRY").unwrap_or_default();
        let mut include_secret = false;
        let mut force_refresh = false;

        let mut i = 1;
        while i < args.len() {
            match args[i].as_str() {
                "--port" | "-Port" if i + 1 < args.len() => {
                    port = args[i + 1].parse().unwrap_or(18765);
                    i += 2;
                }
                "--alias" | "-Alias" if i + 1 < args.len() => {
                    alias = args[i + 1].clone();
                    i += 2;
                }
                "--tunnel-id" | "-TunnelId" if i + 1 < args.len() => {
                    tunnel_id = args[i + 1].clone();
                    i += 2;
                }
                "--state-path" | "-StatePath" if i + 1 < args.len() => {
                    state_path = Some(PathBuf::from(&args[i + 1]));
                    i += 2;
                }
                "--dc-entry" if i + 1 < args.len() => {
                    dc_entry = args[i + 1].clone();
                    i += 2;
                }
                "--include-secret" | "-IncludeSecret" => {
                    include_secret = true;
                    i += 1;
                }
                "--force-refresh" | "-ForceRefresh" => {
                    force_refresh = true;
                    i += 1;
                }
                other => {
                    eprintln!("[dkmt-hostd] Unknown option: {}", other);
                    process::exit(1);
                }
            }
        }

        let sp = state_path.unwrap_or_else(default_state_path);
        let result = match first {
            "status" => {
                let st = read_host_state(&sp);
                Ok(format_status_output(st.as_ref(), port))
            }
            "start" => cmd_start(port, &alias, &tunnel_id, &sp),
            "stop" => cmd_stop(&sp, port),
            "refresh-token" => cmd_refresh_token(port, &alias, &sp, force_refresh),
            "export-client-entry" => cmd_export_client_entry(&alias, &sp, include_secret),
            "supervise" => match run_supervise_daemon(port, &sp, &dc_entry) {
                Ok(()) => process::exit(0),
                Err(e) => Err(e),
            },
            _ => unreachable!(),
        };

        match result {
            Ok(out) => {
                println!("{}", out);
                process::exit(0);
            }
            Err(e) => {
                eprintln!("[dkmt-hostd] Error: {}", e);
                process::exit(1);
            }
        }
    }

    // Bridge mode (100% CLI compatible with mcp-devtunnel-server.mjs)
    let start_idx = if first == "bridge" { 1 } else { 0 };
    let mut port: i64 = env::var("DKMT_MCP_PORT")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(18765);
    let mut dc_entry = env::var("DKMT_DC_ENTRY").unwrap_or_default();
    let mut secret = env_secret;
    let mut call_timeout_ms: i64 = env::var("DKMT_CALL_TIMEOUT_MS")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(60_000);
    let mut max_body_bytes: i64 = env::var("DKMT_MAX_BODY_BYTES")
        .ok()
        .and_then(|s| s.parse().ok())
        .unwrap_or(16 * 1024 * 1024);
    let mut allow_no_secret = false;

    let mut i = start_idx;
    while i < args.len() {
        let a = args[i].as_str();
        if a == "--port" && i + 1 < args.len() {
            port = args[i + 1].parse().unwrap_or(-1);
            i += 2;
        } else if let Some(v) = a.strip_prefix("--port=") {
            port = v.parse().unwrap_or(-1);
            i += 1;
        } else if a == "--dc-entry" && i + 1 < args.len() {
            dc_entry = args[i + 1].clone();
            i += 2;
        } else if let Some(v) = a.strip_prefix("--dc-entry=") {
            dc_entry = v.to_string();
            i += 1;
        } else if a == "--secret" && i + 1 < args.len() {
            secret = args[i + 1].clone();
            i += 2;
        } else if let Some(v) = a.strip_prefix("--secret=") {
            secret = v.to_string();
            i += 1;
        } else if a == "--call-timeout-ms" && i + 1 < args.len() {
            call_timeout_ms = args[i + 1].parse().unwrap_or(-1);
            i += 2;
        } else if let Some(v) = a.strip_prefix("--call-timeout-ms=") {
            call_timeout_ms = v.parse().unwrap_or(-1);
            i += 1;
        } else if a == "--max-body-bytes" && i + 1 < args.len() {
            max_body_bytes = args[i + 1].parse().unwrap_or(-1);
            i += 2;
        } else if let Some(v) = a.strip_prefix("--max-body-bytes=") {
            max_body_bytes = v.parse().unwrap_or(-1);
            i += 1;
        } else if a == "--allow-no-secret" {
            allow_no_secret = true;
            i += 1;
        } else {
            i += 1;
        }
    }

    if !(0..=65535).contains(&port) {
        eprintln!("[dkmt-hostd] Fatal: Invalid port: {}", port);
        process::exit(1);
    }
    if call_timeout_ms <= 0 || max_body_bytes <= 0 {
        eprintln!("[dkmt-hostd] Fatal: Invalid timeout or max-body-bytes");
        process::exit(1);
    }

    let dc_path = match find_desktop_commander_entry(&dc_entry) {
        Ok(p) => p,
        Err(e) => {
            eprintln!("[dkmt-hostd] Fatal: {}", e);
            process::exit(1);
        }
    };
    let secrets_redact = if secret.is_empty() {
        Vec::new()
    } else {
        vec![secret.clone()]
    };
    let bridge = match DesktopCommanderBridge::new(dc_path, call_timeout_ms as u64, secrets_redact) {
        Ok(b) => b,
        Err(e) => {
            eprintln!("[dkmt-hostd] Fatal: {}", e);
            process::exit(1);
        }
    };
    let cfg = BridgeServerConfig {
        port: port as u16,
        secret,
        allow_no_secret,
        max_body_bytes: max_body_bytes as usize,
    };
    if let Err(e) = run_bridge_http_server(cfg, bridge) {
        eprintln!("[dkmt-hostd] Fatal: {}", e);
        process::exit(1);
    }
}
