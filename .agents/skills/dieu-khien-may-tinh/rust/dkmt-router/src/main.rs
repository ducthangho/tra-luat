mod config;
mod daemon;
mod http_pool;
mod mcp_stdio;
mod router;

use config::{EXIT_IDENTITY_ERROR, EXIT_OK};
use daemon::{
    can_use_daemon, daemon_status_json, daemon_stop, run_daemon_server, spawn_daemon_background,
    try_execute_via_daemon, IpcRequest,
};
use http_pool::HttpPool;
use router::{execute_benchmark, execute_call, execute_list_devices, ExecOutput};
use serde_json::{json, Value};
use std::env;
use std::fs;
use std::io::{self, Write};
use std::process;

fn print_and_exit(out: ExecOutput) -> ! {
    if !out.stdout.is_empty() {
        let _ = io::stdout().write_all(out.stdout.as_bytes());
        let _ = io::stdout().flush();
    }
    if !out.stderr.is_empty() {
        let _ = io::stderr().write_all(out.stderr.as_bytes());
        let _ = io::stderr().flush();
    }
    process::exit(out.exit_code);
}

fn load_tool_args(args_json: Option<&str>, args_file: Option<&str>) -> Result<Value, String> {
    if let Some(af) = args_file {
        let raw = fs::read_to_string(af)
            .map_err(|_| "Cannot read --args-file".to_string())?;
        let clean = raw.strip_prefix('\u{feff}').unwrap_or(&raw);
        let v = serde_json::from_str::<Value>(clean)
            .map_err(|_| "Invalid JSON in --args-file".to_string())?;
        if !v.is_object() {
            return Err("Tool arguments must be a JSON object".to_string());
        }
        return Ok(v);
    }
    if let Some(aj) = args_json {
        let clean = aj.strip_prefix('\u{feff}').unwrap_or(aj);
        let v = serde_json::from_str::<Value>(clean)
            .map_err(|_| "Invalid JSON in arguments".to_string())?;
        if !v.is_object() {
            return Err("Tool arguments must be a JSON object".to_string());
        }
        return Ok(v);
    }
    Ok(json!({}))
}

fn main() {
    let raw_args: Vec<String> = env::args().skip(1).collect();
    if raw_args.is_empty() || raw_args[0] == "--help" || raw_args[0] == "-h" {
        println!(
            "dkmt-router 4.1.0 (Rust CLI + Keep-Alive Multiplexer Daemon + 25-tool MCP Stdio)\n\
             Usage:\n  \
               dkmt-router [--devices-file F] [--tunnels-file F] [--no-daemon] list_devices [--json] [--connect-timeout SEC]\n  \
               dkmt-router [--devices-file F] [--tunnels-file F] [--no-daemon] call <tool> [args_json] [--args-file F] [--device TARGET] [--force-transport auto|devtunnel|fallback] [--timeout SEC] [--connect-timeout SEC] [--json] [--emit-mcp-fallback]\n  \
               dkmt-router [--devices-file F] [--tunnels-file F] [--no-daemon] benchmark --device TARGET [--iterations N] [--sample-path DIR] [--json]\n  \
               dkmt-router daemon <start|status|stop|serve>\n  \
               dkmt-router mcp-stdio"
        );
        process::exit(EXIT_OK);
    }

    let mut devices_file: Option<String> = None;
    let mut tunnels_file: Option<String> = None;
    let mut no_daemon = false;

    let mut i = 0usize;
    while i < raw_args.len() {
        match raw_args[i].as_str() {
            "--devices-file" => {
                if i + 1 >= raw_args.len() {
                    eprintln!("Missing value for --devices-file");
                    process::exit(EXIT_IDENTITY_ERROR);
                }
                devices_file = Some(raw_args[i + 1].clone());
                i += 2;
            }
            "--tunnels-file" => {
                if i + 1 >= raw_args.len() {
                    eprintln!("Missing value for --tunnels-file");
                    process::exit(EXIT_IDENTITY_ERROR);
                }
                tunnels_file = Some(raw_args[i + 1].clone());
                i += 2;
            }
            "--no-daemon" => {
                no_daemon = true;
                i += 1;
            }
            _ => break,
        }
    }

    if i >= raw_args.len() {
        eprintln!("Missing subcommand");
        process::exit(EXIT_IDENTITY_ERROR);
    }

    let sub = raw_args[i].as_str();
    let rest = &raw_args[i + 1..];

    match sub {
        "mcp-stdio" => {
            process::exit(mcp_stdio::run_mcp_stdio());
        }
        "daemon" => {
            let act = rest.first().map(|s| s.as_str()).unwrap_or("status");
            match act {
                "serve" => process::exit(run_daemon_server()),
                "start" => {
                    let ok = spawn_daemon_background();
                    println!("{}", daemon_status_json());
                    process::exit(if ok { EXIT_OK } else { 1 });
                }
                "stop" => {
                    println!("{}", daemon_stop());
                    process::exit(EXIT_OK);
                }
                _ => {
                    println!("{}", daemon_status_json());
                    process::exit(EXIT_OK);
                }
            }
        }
        "list_devices" => {
            let mut as_json = false;
            let mut connect_timeout = 3.0f64;
            let mut j = 0;
            while j < rest.len() {
                match rest[j].as_str() {
                    "--json" => {
                        as_json = true;
                        j += 1;
                    }
                    "--connect-timeout" if j + 1 < rest.len() => {
                        connect_timeout = rest[j + 1].parse().unwrap_or(3.0);
                        j += 2;
                    }
                    "--devices-file" if j + 1 < rest.len() => {
                        devices_file = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--tunnels-file" if j + 1 < rest.len() => {
                        tunnels_file = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--no-daemon" => {
                        no_daemon = true;
                        j += 1;
                    }
                    other => {
                        eprintln!("Unknown argument for list_devices: {}", other);
                        process::exit(EXIT_IDENTITY_ERROR);
                    }
                }
            }

            if can_use_daemon(devices_file.as_deref(), tunnels_file.as_deref(), no_daemon) {
                let req = IpcRequest {
                    action: "list_devices".to_string(),
                    tool_name: None,
                    raw_args: None,
                    target_opt: None,
                    force_transport: None,
                    timeout_sec: connect_timeout,
                    connect_timeout_sec: connect_timeout,
                    as_json,
                    emit_mcp_fallback: false,
                    iterations: None,
                    sample_path: None,
                };
                if let Some(out) = try_execute_via_daemon(&req) {
                    print_and_exit(out);
                }
            }

            let pool = HttpPool::new();
            let out = execute_list_devices(
                &pool,
                devices_file.as_deref(),
                tunnels_file.as_deref(),
                connect_timeout,
                as_json,
            );
            print_and_exit(out);
        }
        "call" => {
            if rest.is_empty() {
                eprintln!("Missing tool name for 'call'");
                process::exit(EXIT_IDENTITY_ERROR);
            }
            let tool_name = rest[0].clone();
            let mut positional_args_json: Option<String> = None;
            let mut args_file: Option<String> = None;
            let mut device_opt: Option<String> = None;
            let mut force_transport = "auto".to_string();
            let mut timeout_sec = 65.0f64;
            let mut connect_timeout = 5.0f64;
            let mut as_json = false;
            let mut emit_mcp_fallback = false;

            let mut j = 1;
            while j < rest.len() {
                match rest[j].as_str() {
                    "--args-file" if j + 1 < rest.len() => {
                        args_file = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--device" | "-d" if j + 1 < rest.len() => {
                        device_opt = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--force-transport" if j + 1 < rest.len() => {
                        let ft = rest[j + 1].as_str();
                        if !matches!(ft, "auto" | "devtunnel" | "fallback") {
                            eprintln!("Invalid --force-transport: {}", ft);
                            process::exit(EXIT_IDENTITY_ERROR);
                        }
                        force_transport = ft.to_string();
                        j += 2;
                    }
                    "--timeout" if j + 1 < rest.len() => {
                        timeout_sec = rest[j + 1].parse().unwrap_or(65.0);
                        j += 2;
                    }
                    "--connect-timeout" if j + 1 < rest.len() => {
                        connect_timeout = rest[j + 1].parse().unwrap_or(5.0);
                        j += 2;
                    }
                    "--json" => {
                        as_json = true;
                        j += 1;
                    }
                    "--emit-mcp-fallback" => {
                        emit_mcp_fallback = true;
                        j += 1;
                    }
                    "--devices-file" if j + 1 < rest.len() => {
                        devices_file = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--tunnels-file" if j + 1 < rest.len() => {
                        tunnels_file = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--no-daemon" => {
                        no_daemon = true;
                        j += 1;
                    }
                    s if !s.starts_with('-') && positional_args_json.is_none() => {
                        positional_args_json = Some(s.to_string());
                        j += 1;
                    }
                    other => {
                        eprintln!("Unknown argument for call: {}", other);
                        process::exit(EXIT_IDENTITY_ERROR);
                    }
                }
            }

            let parsed_args = match load_tool_args(positional_args_json.as_deref(), args_file.as_deref()) {
                Ok(v) => v,
                Err(msg) => {
                    eprintln!("Configuration error: {}", msg);
                    process::exit(EXIT_IDENTITY_ERROR);
                }
            };

            if can_use_daemon(devices_file.as_deref(), tunnels_file.as_deref(), no_daemon) {
                let req = IpcRequest {
                    action: "call".to_string(),
                    tool_name: Some(tool_name.clone()),
                    raw_args: Some(parsed_args.clone()),
                    target_opt: device_opt.clone(),
                    force_transport: Some(force_transport.clone()),
                    timeout_sec,
                    connect_timeout_sec: connect_timeout,
                    as_json,
                    emit_mcp_fallback,
                    iterations: None,
                    sample_path: None,
                };
                if let Some(out) = try_execute_via_daemon(&req) {
                    print_and_exit(out);
                }
            }

            let pool = HttpPool::new();
            let out = execute_call(
                &pool,
                &tool_name,
                &parsed_args,
                device_opt.as_deref(),
                &force_transport,
                timeout_sec,
                connect_timeout,
                as_json,
                emit_mcp_fallback,
                devices_file.as_deref(),
                tunnels_file.as_deref(),
            );
            print_and_exit(out);
        }
        "benchmark" => {
            let mut device_opt: Option<String> = None;
            let mut iterations = 5usize;
            let mut sample_path: Option<String> = None;
            let mut timeout_sec = 20.0f64;
            let mut connect_timeout = 5.0f64;
            let mut as_json = false;

            let mut j = 0;
            while j < rest.len() {
                match rest[j].as_str() {
                    "--device" | "-d" if j + 1 < rest.len() => {
                        device_opt = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--iterations" | "-n" if j + 1 < rest.len() => {
                        iterations = rest[j + 1].parse().unwrap_or(5);
                        j += 2;
                    }
                    "--sample-path" if j + 1 < rest.len() => {
                        sample_path = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--timeout" if j + 1 < rest.len() => {
                        timeout_sec = rest[j + 1].parse().unwrap_or(20.0);
                        j += 2;
                    }
                    "--connect-timeout" if j + 1 < rest.len() => {
                        connect_timeout = rest[j + 1].parse().unwrap_or(5.0);
                        j += 2;
                    }
                    "--json" => {
                        as_json = true;
                        j += 1;
                    }
                    "--devices-file" if j + 1 < rest.len() => {
                        devices_file = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--tunnels-file" if j + 1 < rest.len() => {
                        tunnels_file = Some(rest[j + 1].clone());
                        j += 2;
                    }
                    "--no-daemon" => {
                        no_daemon = true;
                        j += 1;
                    }
                    other => {
                        eprintln!("Unknown argument for benchmark: {}", other);
                        process::exit(EXIT_IDENTITY_ERROR);
                    }
                }
            }

            let Some(target) = device_opt else {
                eprintln!("Configuration error: --device is required for benchmark");
                process::exit(EXIT_IDENTITY_ERROR);
            };

            if can_use_daemon(devices_file.as_deref(), tunnels_file.as_deref(), no_daemon) {
                let req = IpcRequest {
                    action: "benchmark".to_string(),
                    tool_name: None,
                    raw_args: None,
                    target_opt: Some(target.clone()),
                    force_transport: None,
                    timeout_sec,
                    connect_timeout_sec: connect_timeout,
                    as_json,
                    emit_mcp_fallback: false,
                    iterations: Some(iterations),
                    sample_path: sample_path.clone(),
                };
                if let Some(out) = try_execute_via_daemon(&req) {
                    print_and_exit(out);
                }
            }

            let pool = HttpPool::new();
            let out = execute_benchmark(
                &pool,
                &target,
                iterations,
                sample_path.as_deref(),
                timeout_sec,
                connect_timeout,
                as_json,
                devices_file.as_deref(),
                tunnels_file.as_deref(),
            );
            print_and_exit(out);
        }
        other => {
            eprintln!("Unknown subcommand: {}", other);
            process::exit(EXIT_IDENTITY_ERROR);
        }
    }
}
