#[allow(dead_code)]
#[path = "../../common/appconfig.rs"]
mod appconfig;
#[allow(dead_code)]
#[path = "../../common/basics.rs"]
mod basics;
mod cloud;
mod config;
// `encrypt` exists for the format's own tests; the CLI only reads bundles.
#[allow(dead_code)]
#[path = "../../common/credstore.rs"]
mod credstore;
mod daemon;
mod doctor;
#[path = "../../common/gzip.rs"]
mod gzip;
mod http_pool;
mod mcp_stdio;
#[allow(dead_code)]
#[path = "../../common/netroute.rs"]
mod netroute;
#[path = "../../common/osutil.rs"]
mod osutil;
mod router;
#[path = "../../common/sha256.rs"]
mod sha256;
mod ui;

use basics::{version_with_build, EnvCtx};
use config::{ConfigFiles, EXIT_IDENTITY_ERROR, EXIT_OK, EXIT_TRANSPORT_ERROR};
use daemon::{can_use_daemon, try_execute_via_daemon, IpcOutcome, IpcRequest};
use http_pool::HttpPool;
use router::{
    execute_benchmark, execute_call, execute_list_devices, is_read_only_tool, lost_in_daemon,
    BenchSpec, CallSpec, ExecOutput,
};
use serde_json::{json, Value};
use std::env;
use std::fs;
use std::io::{self, Write};
use std::process;

const USAGE: &str = "\
Usage (global options: [--devices-file F] [--tunnels-file F] [--config-file F] [--no-daemon]):
  dkmt-router list_devices [--json] [--connect-timeout SEC]
  dkmt-router call <tool> [args_json] [--args-file F] [--device TARGET]
              [--force-transport auto|devtunnel|fallback] [--timeout SEC]
              [--connect-timeout SEC] [--json] [--emit-mcp-fallback]
  dkmt-router benchmark --device TARGET [--iterations N] [--sample-path DIR] [--json]
  dkmt-router doctor [--device ALIAS] [--connect-timeout SEC] [--json]
  dkmt-router ui [--port 0] [--no-open] [--print-url-json] [--idle-timeout SEC]
  dkmt-router daemon <start|status|stop|serve>
  dkmt-router mcp-stdio";

fn print_and_exit(out: ExecOutput) -> ! {
    let _ = io::stdout().write_all(out.stdout.as_bytes());
    let _ = io::stdout().flush();
    let _ = io::stderr().write_all(out.stderr.as_bytes());
    let _ = io::stderr().flush();
    process::exit(out.exit_code);
}

fn die(msg: impl std::fmt::Display) -> ! {
    eprintln!("Configuration error: {}", msg);
    process::exit(EXIT_IDENTITY_ERROR);
}

/// Options shared by every subcommand; each one reads only what it needs.
struct Opts {
    files: ConfigFiles,
    no_daemon: bool,
    json: bool,
    device: Option<String>,
    timeout: Option<f64>,
    connect_timeout: Option<f64>,
    args_file: Option<String>,
    force_transport: String,
    emit_mcp_fallback: bool,
    iterations: usize,
    sample_path: Option<String>,
    port: u16,
    no_open: bool,
    print_url_json: bool,
    idle_timeout: Option<u64>,
    positional: Vec<String>,
}

fn show_and_exit(usage: bool) -> ! {
    println!("dkmt-router {}", version_with_build());
    if usage {
        println!("{}", USAGE);
    }
    process::exit(EXIT_OK);
}

fn parse_opts(args: &[String]) -> Opts {
    let mut o = Opts {
        files: ConfigFiles::default(),
        no_daemon: false,
        json: false,
        device: None,
        timeout: None,
        connect_timeout: None,
        args_file: None,
        force_transport: "auto".to_string(),
        emit_mcp_fallback: false,
        iterations: 5,
        sample_path: None,
        port: 0,
        no_open: false,
        print_url_json: false,
        idle_timeout: None,
        positional: Vec::new(),
    };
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
                .unwrap_or_else(|| die(format!("Missing value for {}", name)))
        };
        fn number<T: std::str::FromStr>(name: &str, raw: String) -> T {
            raw.trim()
                .parse()
                .unwrap_or_else(|_| die(format!("Invalid number for {}", name)))
        }
        match name {
            "--devices-file" => o.files.devices = Some(value()),
            "--tunnels-file" => o.files.tunnels = Some(value()),
            "--config-file" => o.files.config = Some(value()),
            "--no-daemon" => o.no_daemon = true,
            "--json" => o.json = true,
            "--device" | "-d" => o.device = Some(value()),
            "--timeout" => o.timeout = Some(number(name, value())),
            "--connect-timeout" => o.connect_timeout = Some(number(name, value())),
            "--args-file" => o.args_file = Some(value()),
            "--force-transport" => {
                o.force_transport = value();
                if !matches!(o.force_transport.as_str(), "auto" | "devtunnel" | "fallback") {
                    die("--force-transport must be auto, devtunnel or fallback");
                }
            }
            "--emit-mcp-fallback" => o.emit_mcp_fallback = true,
            "--iterations" | "-n" => o.iterations = number::<usize>(name, value()).clamp(1, 1000),
            "--sample-path" => o.sample_path = Some(value()),
            "--port" => o.port = number(name, value()),
            "--no-open" => o.no_open = true,
            "--print-url-json" => o.print_url_json = true,
            "--idle-timeout" => o.idle_timeout = Some(number::<u64>(name, value()).max(1)),
            "--help" | "-h" => show_and_exit(true),
            "--version" | "-V" => show_and_exit(false),
            n if n.starts_with("--") => die(format!("Unknown option {}", n)),
            _ => o.positional.push(arg.clone()),
        }
    }
    o
}

fn load_tool_args(inline: Option<&str>, file: Option<&str>) -> Result<Value, String> {
    let (raw, label) = match (file, inline) {
        (Some(f), _) => (
            fs::read_to_string(f).map_err(|_| "Cannot read --args-file".to_string())?,
            "--args-file",
        ),
        (None, Some(s)) => (s.to_string(), "arguments"),
        (None, None) => return Ok(json!({})),
    };
    let v: Value = serde_json::from_str(raw.trim_start_matches('\u{feff}'))
        .map_err(|_| format!("Invalid JSON in {}", label))?;
    if !v.is_object() {
        return Err("Tool arguments must be a JSON object".to_string());
    }
    Ok(v)
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    let mut o = parse_opts(&args);
    if args.is_empty() || o.positional.first().is_some_and(|c| c == "help") {
        show_and_exit(true);
    }
    if o.positional.is_empty() {
        die("Missing subcommand");
    }
    let sub = o.positional.remove(0);
    let max_positional = match sub.as_str() {
        "call" => 2,
        "daemon" => 1,
        _ => 0,
    };
    if o.positional.len() > max_positional {
        die(format!("Unexpected extra argument for {}", sub));
    }
    let env_ctx = EnvCtx::current();
    let use_daemon = can_use_daemon(&env_ctx, &o.files, o.no_daemon);

    match sub.as_str() {
        "mcp-stdio" => process::exit(mcp_stdio::run_mcp_stdio(env_ctx)),
        "daemon" => run_daemon_command(&env_ctx, o.positional.first().map(|s| s.as_str())),
        "doctor" => print_and_exit(doctor::run(
            &env_ctx,
            &o.files,
            o.device.as_deref(),
            o.connect_timeout.or(o.timeout).unwrap_or(4.0),
            o.json,
        )),
        "ui" => process::exit(ui::run(
            env_ctx,
            o.files,
            ui::UiOptions {
                port: o.port,
                no_open: o.no_open,
                print_url_json: o.print_url_json,
                idle_timeout: o.idle_timeout,
            },
        )),
        "list_devices" => {
            let connect = o.connect_timeout.or(o.timeout).unwrap_or(3.0);
            if use_daemon {
                let req = IpcRequest {
                    action: "list_devices".to_string(),
                    timeout_sec: connect,
                    connect_timeout_sec: connect,
                    as_json: o.json,
                    env: env_ctx.clone(),
                    ..Default::default()
                };
                if let IpcOutcome::Done(out) = try_execute_via_daemon(&req) {
                    print_and_exit(out);
                }
            }
            print_and_exit(execute_list_devices(
                &HttpPool::new(),
                &env_ctx,
                &o.files,
                connect,
                o.json,
            ));
        }
        "call" => run_call(&env_ctx, &o, use_daemon),
        "benchmark" => run_benchmark(&env_ctx, &o, use_daemon),
        other => die(format!("Unknown subcommand: {}", other)),
    }
}

fn run_daemon_command(env_ctx: &EnvCtx, action: Option<&str>) -> ! {
    let show = |v: Value| println!("{}", serde_json::to_string_pretty(&v).unwrap_or_default());
    match action.unwrap_or("status") {
        "serve" => process::exit(daemon::run_daemon_server(env_ctx)),
        "start" => {
            let ok = daemon::spawn_daemon_background(env_ctx);
            show(daemon::daemon_status(env_ctx));
            process::exit(if ok { EXIT_OK } else { 1 });
        }
        "stop" => show(daemon::daemon_stop(env_ctx)),
        "status" => show(daemon::daemon_status(env_ctx)),
        other => die(format!("Unknown daemon action: {}", other)),
    }
    process::exit(EXIT_OK);
}

fn run_call(env_ctx: &EnvCtx, o: &Opts, use_daemon: bool) -> ! {
    let Some(tool) = o.positional.first() else {
        die("Missing tool name for 'call'");
    };
    let inline = o.positional.get(1).map(|s| s.as_str());
    let args = load_tool_args(inline, o.args_file.as_deref()).unwrap_or_else(|e| die(e));
    let spec = CallSpec {
        tool,
        args: &args,
        target: o.device.as_deref(),
        force_transport: &o.force_transport,
        timeout_sec: o.timeout.unwrap_or(65.0),
        connect_timeout_sec: o.connect_timeout.unwrap_or(4.0),
        as_json: o.json,
        emit_mcp_fallback: o.emit_mcp_fallback,
    };
    if use_daemon {
        let req = IpcRequest {
            action: "call".to_string(),
            tool_name: Some(tool.clone()),
            raw_args: Some(args.clone()),
            target_opt: o.device.clone(),
            force_transport: Some(o.force_transport.clone()),
            timeout_sec: spec.timeout_sec,
            connect_timeout_sec: spec.connect_timeout_sec,
            as_json: o.json,
            emit_mcp_fallback: o.emit_mcp_fallback,
            env: env_ctx.clone(),
            ..Default::default()
        };
        match try_execute_via_daemon(&req) {
            IpcOutcome::Done(out) => print_and_exit(out),
            // The tool may have run on the target. Never send a side-effect call again.
            IpcOutcome::Lost(why) if !is_read_only_tool(tool) => {
                print_and_exit(lost_in_daemon(env_ctx, &spec, &why))
            }
            IpcOutcome::Lost(_) | IpcOutcome::NotSent => {}
        }
    }
    print_and_exit(execute_call(&HttpPool::new(), env_ctx, &o.files, &spec))
}

fn run_benchmark(env_ctx: &EnvCtx, o: &Opts, use_daemon: bool) -> ! {
    let Some(target) = o.device.as_deref() else {
        die("--device is required for benchmark");
    };
    let spec = BenchSpec {
        target,
        iterations: o.iterations,
        sample_path: o.sample_path.as_deref(),
        timeout_sec: o.timeout.unwrap_or(20.0),
        connect_timeout_sec: o.connect_timeout.unwrap_or(4.0),
        as_json: o.json,
    };
    if use_daemon {
        let req = IpcRequest {
            action: "benchmark".to_string(),
            target_opt: Some(target.to_string()),
            timeout_sec: spec.timeout_sec,
            connect_timeout_sec: spec.connect_timeout_sec,
            as_json: o.json,
            iterations: o.iterations,
            sample_path: o.sample_path.clone(),
            env: env_ctx.clone(),
            ..Default::default()
        };
        match try_execute_via_daemon(&req) {
            IpcOutcome::Done(out) => print_and_exit(out),
            IpcOutcome::Lost(why) => print_and_exit(ExecOutput::err_out(
                EXIT_TRANSPORT_ERROR,
                format!("Benchmark interrupted: {}\n", why),
            )),
            IpcOutcome::NotSent => {}
        }
    }
    print_and_exit(execute_benchmark(&HttpPool::new(), env_ctx, &o.files, &spec))
}
