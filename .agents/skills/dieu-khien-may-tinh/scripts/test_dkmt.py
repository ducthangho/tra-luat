#!/usr/bin/env python3
"""Offline checks for the routers (dc-router.py, dkmt-router, dc-mcp-server.mjs) and the `dkmt` launcher.

  python3 scripts/test_dkmt.py [--router PATH_TO_dkmt-router] [--only TEXT]

Every router case runs against both routers with identical input, so they cannot drift apart.
Without a built Rust router the run fails: pass `--python-only` to accept that explicitly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
PC = socket.gethostname()
OTHER = "SOMEONE-ELSE"
SECRET = "s" * 40
CREDENTIALS = (SECRET, "r" * 40, "relay-token", "third-token", "new-token")
PC_HEADER = "X-DKMT-Actual-Computer"
CALL = ["call", "start_process", '{"command":"x"}', "--device", "ME", "--json"]
LIST = ["list_devices", "--json"]

# Where an answer names the other computer: (header values, body, body is cut short).
# "ME" stands for the expected name; "names" and "code" are JSON bodies built by `Host`, and their
# messages repeat every credential that came with the request.
FORMS = {
    "header+json": ([OTHER], "plain", False),
    "header+text": ([OTHER], "text", False),
    "header+cut": ([OTHER], "plain", True),
    "header+bad-gzip": ([OTHER], "bad-gzip", False),
    "header-twice": (["ME", OTHER], "plain", False),
    "body": ([], "names", False),
    "body-code": ([], "code", False),
    "body-under-right-header": (["ME"], "names", False),
    "both": ([OTHER], "names", False),
}
STATUSES = (200, 302, 400, 401, 403, 404, 429, 500)


class Host:
    """Fake bridge that remembers what it was asked to run.

    Like the real one it names its computer on every reply and refuses requests without the secret.
    `asked` holds the requests that carried a secret or a token, `seen` all of them. With `wrong`,
    (step, status, form), it answers that step ("health" or a tool) as another computer; `late`
    counts the requests that still came after that.
    """

    def __init__(self, mode="ok", pc=PC, secret="", wrong=None, health=None):
        self.mode, self.pc, self.wrong, self.health = mode, pc, wrong, health
        self.seen, self.asked, self.ran, self.wrong_sent, self.late = [], [], [], 0, 0
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def answer(self, status, obj, names=None, cut=False):
                body = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                if obj == b"bad-gzip":
                    self.send_header("Content-Encoding", "gzip")
                self.send_header("Content-Length", str(len(body) + (50 if cut else 0)))
                for name in ([] if outer.mode == "foreign" else [outer.pc]) if names is None else names:
                    self.send_header(PC_HEADER, outer.pc if name == "ME" else name)
                self.end_headers()
                self.wfile.write(body)

            def body(self, kind, status, echo):
                if kind == "text":
                    return b"<html>no</html>"
                if kind == "bad-gzip":
                    return b"bad-gzip"
                if kind == "code":
                    return {"id": 1, "error": {"code": -32003, "message": f"Wrong PC {echo}"}}
                if kind == "names" and self.command == "GET":
                    return {"ok": True, "pc": OTHER, "mcpReady": True}
                if kind == "names" and status == 200:
                    return {"id": 1, "result": {"content": [], "_dkmt": {"pc": OTHER}}}
                if kind == "names":
                    return {"id": 1, "error": {"code": 1, "message": echo, "data": {"actualPc": OTHER}}}
                return {"id": 1, "result": {"content": []}, "ok": True, "mcpReady": True}

            def handled(self, step) -> bool:
                """Answers refusals and wrong names; False leaves the normal answer to the caller."""
                sent = {k.lower(): v for k, v in self.headers.items()}
                outer.seen.append(sent)
                known = {"x-dkmt-secret", "x-tunnel-authorization", "authorization"} & set(sent)
                if known:
                    outer.asked.append(sent)
                outer.late += outer.wrong_sent
                if outer.wrong and known and outer.wrong[0] == step:
                    outer.wrong_sent += 1
                    _, status, form = outer.wrong
                    names, kind, cut = FORMS[form]
                    self.answer(status, self.body(kind, status, ' '.join(sent[k] for k in known)), names, cut)
                    return True
                expired = outer.mode == "expired" and sent.get("x-tunnel-authorization") != "tunnel new-token"
                if expired or outer.mode == "no-token":
                    self.answer(401, {}, [])
                    return True
                if outer.mode == "refuse" or secret and sent.get("x-dkmt-secret") != secret:
                    self.answer(401, {})
                    return True
                return False

            def do_GET(self):
                if self.handled("health"):
                    return
                if outer.health:
                    return self.answer(*outer.health)
                self.answer(200, {"ok": True, "pc": outer.pc, "mcpReady": outer.mode != "starting",
                                  "toolsCount": 25})

            def do_POST(self):
                req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                tool = req["params"]["name"]
                if self.handled(tool):
                    return
                outer.ran.append(tool)
                if outer.mode == "drop":
                    self.connection.shutdown(socket.SHUT_RDWR)
                    self.close_connection = True
                    return
                self.answer(200, {"jsonrpc": "2.0", "id": req["id"],
                                  "result": {"content": [{"type": "text", "text": "hi"}]}})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class RawPort:
    """Local service that sends fixed bytes to whoever connects, `pause` seconds after each one."""

    def __init__(self, reply: bytes, pause: float = 0, hold: bool = False):
        self.got = b""
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]

        def serve(conn):
            with conn:
                try:
                    self.got += conn.recv(65536)
                    for part in [bytes([b]) for b in reply] if pause else [reply]:
                        conn.sendall(part)
                        time.sleep(pause)
                    while hold and conn.recv(65536):
                        pass
                except OSError:
                    pass

        def accept():
            while True:
                try:
                    conn, _ = self.sock.accept()
                except OSError:
                    return
                threading.Thread(target=serve, args=(conn,), daemon=True).start()

        threading.Thread(target=accept, daemon=True).start()

    def close(self):
        self.sock.close()


def clean_env(home: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("DKMT_") and k.upper() != "TL_MASTER_KEY"}
    env.update(HOME=str(home), USERPROFILE=str(home), DKMT_DISABLE_CLOUD_CREDS="1", PYTHONUTF8="1")
    return env


def run_case(router, tmp, *, rc=0, here=None, relay=None, third=None, dead=False, name=PC, state_pc=PC,
             secret=SECRET, env=None, command=CALL, stdin="", may_fall_back=False):
    """Run one router command against three fake hosts and check its exit code.

    `here` is this PC's bridge, `relay` the configured channel, `third` the fallbackMcpUrl service.
    """
    home = Path(tempfile.mkdtemp(dir=tmp))
    here = here or Host(secret=SECRET)
    relay, third = relay or Host(pc=name), third or Host("foreign")
    try:
        if dead:
            here.close()
        (home / ".dkmt").mkdir()
        (home / ".dkmt" / "dkmt-host-state.json").write_text(
            json.dumps({"pc": state_pc, "port": here.port, "localSecret": secret}), encoding="utf-8")
        minted = home / "minted"
        if os.name == "posix":
            cli = home / ".local" / "bin" / "devtunnel"
            cli.parent.mkdir(parents=True)
            cli.write_text(f"#!/bin/sh\necho x >> '{minted}'\necho '{{\"token\": \"new-token\"}}'\n", encoding="utf-8")
            cli.chmod(0o755)
        e = clean_env(home)
        e["DKMT_DEVICES_JSON"] = json.dumps([{"alias": "ME", "name": name, "deviceId": "device-id-1"}])
        e["DKMT_TUNNELS_JSON"] = json.dumps({
            "fallbackMcpUrl": f"http://127.0.0.1:{third.port}/mcp", "fallbackMcpToken": "third-token",
            "devices": {"ME": {"name": name, "url": f"http://127.0.0.1:{relay.port}", "token": "relay-token",
                               "localSecret": "r" * 40, "tunnelId": "abc.asse"}}})
        e.update(env or {})
        p = subprocess.run(router + command, env=e, input=stdin, capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
        out = p.stdout + p.stderr
        assert p.returncode == rc, f"exit code {p.returncode}, expected {rc}: {out}"
        assert not any(c in out for c in CREDENTIALS), f"a credential was printed: {out}"
        assert may_fall_back or not third.seen, "the fallback service was asked"
        mints = len(minted.read_text().splitlines()) if minted.exists() else 0
        return SimpleNamespace(out=out, here=here, relay=relay, third=third, mints=mints)
    finally:
        for host in (relay, third) if dead else (relay, third, here):
            host.close()


def mcp_line(tool: str) -> str:
    args = {"name": tool, "arguments": {"deviceId": "ME", "command": "x"}}
    return json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": args}) + "\n"


def wrong_pc_cases(router, tmp, kind):
    """Path x status x form. Whatever the answer looks like, it ends there and nothing else is asked."""
    bench = ["benchmark", "--device", "ME", "--iterations", "1", "--json"]
    to_fallback = CALL + ["--force-transport", "fallback"]
    # path: (host that answers wrongly, at which step, command, transport in the answer)
    paths = {
        "loopback": ("here", "start_process", CALL, "loopback"),
        "relay": ("relay", "start_process", CALL, "devtunnel"),
        "fallback": ("third", "start_process", to_fallback, "desktop-commander-fallback"),
        "bench-health": ("relay", "health", bench, ""),
        "bench-first": ("relay", "get_config", bench, ""),
        "bench-last": ("relay", "list_processes", bench, ""),
        "list-loopback": ("here", "health", LIST, ""),
        "list-relay": ("relay", "health", LIST, ""),
    }
    if kind != "cli":
        paths = {
            "relay": ("relay", "start_process", [], "call"),
            "list-relay": ("relay", "health", [], "list_devices"),
        }
    if kind == "mcp-rust":
        paths["loopback"] = ("here", "start_process", [], "call")

    def case(path, status, form):
        who, step, command, label = paths[path]
        name = PC if who == "here" else "OTHER-PC"
        bad = Host(pc=name, secret=SECRET if who == "here" else "", wrong=(step, status, form))
        listing = command == LIST
        tool = "list_devices" if label == "list_devices" else "start_process"
        r = run_case(router, tmp, name=name, command=command, may_fall_back=who == "third",
                     stdin=mcp_line(tool) if kind != "cli" else "",
                     rc=0 if listing or kind != "cli" else 3, **{who: bad})
        assert bad.wrong_sent == 1 and not bad.late, f"asked again: {bad.wrong_sent}, {bad.late}"
        assert "start_process" not in bad.ran or path == "bench-last", bad.ran
        assert who == "relay" or not r.relay.seen, "the relay was asked after a wrong PC"
        assert not r.mints, "a wrong PC led to a new relay token"
        if label == "list_devices":
            assert "Misconfigured (Wrong PC)" in r.out, r.out
        elif kind != "cli":
            err = json.loads(r.out)["error"]
            assert err["code"] == -32003 and err["data"]["code"] == "WRONG_PC", r.out
        elif listing:
            dev = json.loads(r.out)["devices"][0]
            assert dev["preferred_transport"] == "blocked-wrong-pc" and not dev["online"], r.out
        elif command != bench:
            obj = json.loads(r.out)
            assert set(obj) == {"ok", "transport", "pc", "elapsed_ms", "error", "code"}, r.out
            assert (obj["ok"], obj["transport"], obj["code"]) == (False, label, "WRONG_PC"), r.out
            assert obj["pc"] == (name if form == "body-code" else OTHER), r.out
    return {f"wrong_pc:{p}:{s}:{f}": partial(case, p, s, f) for p in paths for s in STATUSES for f in FORMS}


def router_cases(router, tmp):
    run = partial(run_case, router, tmp)

    def used_local():
        r = run()
        assert json.loads(r.out)["transport"] == "loopback", r.out
        assert r.here.ran == ["start_process"] and not r.relay.seen, (r.here.ran, r.relay.seen)
        assert len(r.here.asked) == 1 and "x-tunnel-authorization" not in r.here.asked[0], r.here.asked

    def list_devices_local():
        r = run(command=LIST)
        dev = json.loads(r.out)["devices"][0]
        assert dev["online"] and dev["preferred_transport"] == "loopback", r.out
        assert r.here.asked and not r.relay.seen

    def relay_only(make_here=None, **kw):
        r = run(here=make_here and make_here(), **kw)
        assert json.loads(r.out)["transport"] == "devtunnel", r.out
        assert r.relay.ran == ["start_process"], r.relay.ran
        if isinstance(r.here, RawPort):
            assert SECRET.encode() not in r.here.got, "the secret went to an unknown service"
        else:
            assert not r.here.asked, "the secret went to a port that is not this PC's bridge"

    def port_service(reply, pause=0.0, hold=False):
        t0 = time.monotonic()
        relay_only(lambda: RawPort(reply, pause, hold))
        assert time.monotonic() - t0 < 5, "the port check has no overall deadline"

    def list_devices_asks_relay_while_bridge_starts():
        r = run(here=Host("starting", secret=SECRET), command=LIST)
        dev = json.loads(r.out)["devices"][0]
        assert dev["online"] and dev["preferred_transport"] == "devtunnel", r.out
        assert r.here.asked and r.relay.seen

    def refused_then_relay_once():
        r = run(here=Host("refuse"))
        assert json.loads(r.out)["transport"] == "devtunnel", r.out
        assert r.here.asked and not r.here.ran and r.relay.ran == ["start_process"], (r.here.ran, r.relay.ran)

    def lost_reply_is_exit_4(who, text=False):
        """The tool may have run: exit 4 and no other channel, whichever channel lost the reply."""
        command = CALL + (["--force-transport", "fallback"] if who == "third" else [])
        r = run(rc=4, name=PC if who == "here" else "OTHER-PC", may_fall_back=who == "third",
                command=[a for a in command if a != "--json"] if text else command,
                **{who: Host("drop", pc=PC if who == "here" else "OTHER-PC", secret=SECRET if who == "here" else "")})
        assert getattr(r, who).ran == ["start_process"], getattr(r, who).ran
        assert who == "relay" or not r.relay.seen, "sent again over the relay"
        assert "OUTCOME_UNKNOWN" in r.out if text else json.loads(r.out)["outcome_unknown"] is True, r.out

    def nameless_fallback_is_allowed():
        r = run(name="OTHER-PC", may_fall_back=True, command=CALL + ["--force-transport", "fallback"])
        obj = json.loads(r.out)
        assert obj["ok"] and obj["pc_verified"] is False and r.third.ran == ["start_process"], r.out

    def relay_401_renews_the_token_once():
        r = run(name="OTHER-PC", relay=Host("expired", pc="OTHER-PC"))
        assert r.mints == 1 and r.relay.ran == ["start_process"], (r.mints, r.relay.ran)
        r = run(name="OTHER-PC", relay=Host("no-token"), may_fall_back=True)
        assert r.mints == 1 and len(r.relay.asked) == 2 and not r.relay.ran, (r.mints, r.relay.asked)
        assert json.loads(r.out)["transport"] == "desktop-commander-fallback", r.out
        r = run(name="OTHER-PC", relay=Host("expired", pc="OTHER-PC"), command=LIST)
        assert r.mints == 1 and json.loads(r.out)["devices"][0]["online"], r.out

    def health_answer(reply, status, transport="desktop-commander-mcp"):
        """Both routers must read the same /health answer the same way."""
        r = run(name="OTHER-PC", relay=Host(pc="OTHER-PC", health=reply), command=LIST)
        dev = json.loads(r.out)["devices"][0]
        assert dev["devtunnel_status"].startswith(status) and dev["preferred_transport"] == transport, r.out
        assert dev["online"] is (transport == "devtunnel") and dev["elapsed_ms"] is not None, r.out

    def help_and_version():
        for args in ([], ["--help"], ["-h"], ["help"], ["--no-daemon", "--help"], ["--config-file", "x", "-h"],
                     ["--devices-file=x", "help"], ["help", "call"]):
            p = subprocess.run(router[:-1] + args if router[-1] == "--no-daemon" else router + args,
                               capture_output=True, text=True, encoding="utf-8", timeout=60)
            assert p.returncode == 0 and "usage" in p.stdout.lower() and "list_devices" in p.stdout, (args, p)
        for args in (["--version"], ["-V"], ["--no-daemon", "--version"]):
            p = subprocess.run(router + args, capture_output=True, text=True, encoding="utf-8", timeout=60)
            name, version, build = p.stdout.split()
            assert p.returncode == 0 and name.endswith("-router") and version == "4.2.0" and build[0] == "(", (args, p)

    def doctor_checks_who_answers():
        """Rust only: exit 3 for a refusal in another name, and no secret for an unknown local port."""
        bad = Host(pc="OTHER-PC", wrong=("health", 401, "header+json"))
        r = run(rc=3, name="OTHER-PC", here=Host("foreign", secret=SECRET), relay=bad, command=["doctor", "--json"])
        assert not r.here.asked and r.here.seen, r.here.asked
        assert json.loads(r.out)["devices"][0]["checks"]["identity"]["status"] == "fail", r.out

    me, head = PC.encode(), PC_HEADER.encode()
    named = b"HTTP/1.1 401 Unauthorized\r\n" + head + b": " + me + b"\r\n"
    ok = {"ok": True, "pc": "OTHER-PC", "mcpReady": True}
    cases = {f.__name__: f for f in (
        used_local, list_devices_local, list_devices_asks_relay_while_bridge_starts, refused_then_relay_once,
        nameless_fallback_is_allowed, help_and_version)}
    if router[-1] == "--no-daemon":
        cases["doctor_checks_who_answers"] = doctor_checks_who_answers
    if os.name == "posix":
        cases["relay_401_renews_the_token_once"] = relay_401_renews_the_token_once
    for label, kw in {
        "other_pc": dict(name="OTHER-PC"),
        "state_of_other_pc": dict(state_pc="OTHER-PC"),
        "dead_port": dict(dead=True),
        "port_taken_by_other_service": dict(make_here=partial(Host, "foreign", secret=SECRET)),
        "port_taken_by_other_bridge": dict(make_here=partial(Host, pc=OTHER, secret=SECRET)),
        "short_secret": dict(secret="s" * 8),
        "secret_not_text": dict(secret=12345678901234567890123456789012345),
        "disabled": dict(env={"DKMT_DISABLE_LOOPBACK": "1"}),
        "forced_devtunnel": dict(command=CALL + ["--force-transport", "devtunnel"]),
    }.items():
        cases[label] = partial(relay_only, **kw)
    for label, args in {
        "two_names": (named + head + b": SOMEONE-ELSE\r\n\r\n",),
        "two_names_reversed": (b"HTTP/1.1 200 OK\r\n" + head + b": SOMEONE-ELSE\r\n" + named[27:] + b"\r\n",),
        "two_names_in_one_line": (named[:-2] + b", SOMEONE-ELSE\r\n\r\n",),
        "empty_second_name": (named + head + b":\r\n\r\n",),
        "not_http": (b"220 mail ready\r\n" + head + b": " + me + b"\r\n\r\n",),
        "bad_status": (b"HTTP/1.1 hello\r\n" + head + b": " + me + b"\r\n\r\n",),
        "line_without_colon": (named + b"garbage\r\n\r\n",),
        "headers_cut_short": (named,),
        "headers_never_end": (named, 0, True),
        "silent": (b"", 0, True),
        "trickle": (named + b"\r\n", 0.1, True),
    }.items():
        cases[f"port_owner:{label}"] = partial(port_service, *args)
    for who in ("here", "relay", "third"):
        cases[f"lost_reply_is_exit_4:{who}"] = partial(lost_reply_is_exit_4, who)
        cases[f"lost_reply_is_exit_4:{who}:text"] = partial(lost_reply_is_exit_4, who, True)
    for label, args in {
        "ready": ((200, ok), "Online", "devtunnel"),
        "ok_not_true": ((200, {**ok, "ok": 1}), "Offline"),
        "ready_not_true": ((200, {**ok, "mcpReady": "yes"}), "Degraded"),
        "odd_tools_count": ((200, {**ok, "toolsCount": "many", "dcVersion": 5}), "Online", "devtunnel"),
        "no_name": ((200, {"ok": True, "mcpReady": True}, []), "Offline"),
        "not_json": ((200, b"<html>"), "Offline"),
        "not_an_object": ((200, []), "Offline"),
        "not_found": ((404, {}), "Offline (HTTP 404)"),
        "redirect": ((302, {}), "Offline (Redirect HTTP 302 blocked)"),
    }.items():
        cases[f"health:{label}"] = partial(health_answer, *args)
    return cases


FAKE_BUILD = """#!/usr/bin/env bash
echo run >> "$HOME/builds"; env > "$HOME/build-env"
[ -e "$HOME/slow" ] && sleep 1
[ -e "$HOME/broken" ] && exit 1
[ -e "$HOME/edit" ] && rm "$HOME/edit" && echo 3 > "$HOME/../skill/rust/a.rs"
printf '#!/bin/sh\\necho RUST "$@"\\nexit "${RC:-0}"\\n' > "$HOME/.dkmt/bin/dkmt-router"
chmod +x "$HOME/.dkmt/bin/dkmt-router"
"""
FAKE_PYTHON = "import os, sys; print('PY', *sys.argv[1:]); sys.exit(int(os.environ.get('RC', 0)))"
HELP_FORMS = ([], ["--help"], ["-h"], ["help"], ["--no-daemon", "--help"], ["--config-file", "c", "-h"],
              ["--tunnels-file=t", "help"], ["--version"], ["-V"], ["--no-daemon", "--version"])


def launcher_cases(tmp: Path):
    def setup(*flags: str):
        root = Path(tempfile.mkdtemp(dir=tmp))
        home, skill = root / "home", root / "skill"
        (skill / "scripts").mkdir(parents=True)
        (skill / "rust").mkdir()
        (skill / "rust" / "a.rs").write_text("1", encoding="utf-8")
        home.mkdir()
        for f in flags:
            (home / f).touch()
        shutil.copy(HERE / "dkmt", skill / "scripts" / "dkmt")
        (skill / "scripts" / "build-rust.sh").write_text(FAKE_BUILD, encoding="utf-8")
        python = (HERE / "dc-router.py").read_text(encoding="utf-8") if "real-python" in flags else FAKE_PYTHON
        (skill / "scripts" / "dc-router.py").write_text(python, encoding="utf-8")
        cargo = root / "bin" / "cargo"
        cargo.parent.mkdir()
        cargo.write_text("#!/bin/sh\n", encoding="utf-8")
        cargo.chmod(0o755)
        env = clean_env(home)
        path = f"{cargo.parent}:{env['PATH']}"
        if "no-cargo" in flags:
            path = ":".join(d for d in env["PATH"].split(":") if not (Path(d) / "cargo").exists())
        env.update(PATH=path, DKMT_MASTER_KEY="k3y", GITHUB_PAT="k3y",
                   CARGO_REGISTRY_TOKEN="k3y", CARGO_registry_token="k3y", CARGO_REGISTRIES_X_CREDENTIAL="k3y")

        def go(*args: str, rc: int = 0, router_rc: int = 0):
            """(stdout, stderr) of `dkmt args`, which must exit with `rc`."""
            p = subprocess.run([str(skill / "scripts" / "dkmt"), *args], env={**env, "RC": str(router_rc)},
                               capture_output=True, text=True, timeout=30)
            assert p.returncode == rc, f"dkmt {args}: exit code {p.returncode}, expected {rc}: {p.stdout}{p.stderr}"
            return p.stdout.strip(), p.stderr
        return go, home, skill

    def builds(home: Path) -> int:
        f = home / "builds"
        return len(f.read_text().splitlines()) if f.exists() else 0

    def source_id(skill: Path) -> str:
        lines = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  ./{f.relative_to(skill / 'rust').as_posix()}\n"
                 for f in sorted((skill / "rust").rglob("*")) if f.is_file()]
        return hashlib.sha256("".join(lines).encode()).hexdigest()

    def wait_for(home: Path, skill: Path, mark: str = "src"):
        """Until the mark says it belongs to the current sources; an old mark does not count."""
        path, want, end = home / f".dkmt/bin/dkmt-router.{mark}", source_id(skill), time.time() + 15
        while not path.exists() or path.read_text().strip() != want:
            assert time.time() < end, f"{path.name} never matched the sources"
            time.sleep(0.05)

    def first_call_does_not_wait():
        go, home, skill = setup("slow")
        assert go("--no-daemon", "list_devices", "--json")[0] == "PY --no-daemon list_devices --json"
        assert not (home / ".dkmt/bin/dkmt-router.src").exists(), "call waited for the build"
        go("list_devices")
        wait_for(home, skill)
        assert builds(home) == 1, "two callers started two builds"
        assert go("call", "x")[0] == "RUST call x"

    def build_never_sees_keys():
        go, home, _ = setup()
        go("prepare")
        assert "k3y" not in (home / "build-env").read_text()

    def changed_source_is_not_served_by_old_binary():
        go, home, skill = setup()
        go("prepare")
        assert go("doctor")[0] == "RUST doctor"
        (skill / "rust" / "a.rs").write_text("2", encoding="utf-8")
        assert go("list_devices")[0] == "PY list_devices"
        wait_for(home, skill)
        assert builds(home) == 2 and go("list_devices")[0] == "RUST list_devices"

    def source_edited_during_build_is_built_again():
        go, home, skill = setup()
        go("prepare")
        old = (skill / "rust" / "a.rs").read_text()
        (skill / "rust" / "a.rs").write_text("2", encoding="utf-8")
        (home / "edit").touch()
        _, err = go("prepare", rc=1)
        assert "changed during the build" in err and "build failed" not in err, err
        assert not (home / ".dkmt/bin/dkmt-router.failed").exists(), "a good build was marked as failed"
        (skill / "rust" / "a.rs").write_text(old, encoding="utf-8")
        assert go("list_devices")[0] == "PY list_devices", "stale stamp vouched for another build"
        wait_for(home, skill)
        go, home, _ = setup("edit")
        go("doctor", rc=1)
        assert not (home / ".dkmt/bin/dkmt-router.src").exists()
        go("prepare")
        assert builds(home) == 2

    def options_before_the_command():
        go, _, _ = setup()
        assert go("--config-file=c", "--tunnels-file", "t", "list_devices")[0] == \
            "PY --config-file=c --tunnels-file t list_devices"
        go, home, _ = setup()
        assert go("--no-daemon", "prepare")[0] == str(home / ".dkmt/bin/dkmt-router")
        go, _, _ = setup()
        assert go("-d", "ASUS", "list_devices")[0] == "RUST -d ASUS list_devices"

    def help_and_version_never_build():
        for flags in ((), ("no-cargo",), ("slow",), ("broken",), ("real-python",)):
            go, home, _ = setup(*flags)
            for args in HELP_FORMS:
                out, _ = go(*args)
                assert "real-python" in flags or out == " ".join(["PY", *args]), (args, out)
            time.sleep(0.2)
            assert not builds(home) and not (home / ".dkmt").exists(), f"help started a build: {flags}"
        go, home, _ = setup()
        go("prepare")
        for args in HELP_FORMS:
            assert go(*args)[0] == " ".join(["RUST", *args]), args
        assert builds(home) == 1

    def exit_codes_pass_through():
        go, home, skill = setup()
        for code in (1, 2, 3, 4, 10, 20):
            assert go("call", "x", rc=code, router_rc=code)[0].endswith("call x")
        wait_for(home, skill)
        for code in (1, 2, 3, 4, 10, 20):
            assert go("call", "x", rc=code, router_rc=code)[0] == "RUST call x"

    def missing_cargo_is_not_a_failed_build():
        go, home, _ = setup("no-cargo")
        _, err = go("prepare", rc=1)
        assert "cargo was not found" in err and not (home / ".dkmt/bin/dkmt-router.failed").exists()
        assert go("list_devices")[0] == "PY list_devices"

    def failed_build_is_not_repeated():
        go, home, skill = setup("broken")
        go("list_devices")
        wait_for(home, skill, "failed")
        for _ in range(3):
            assert go("list_devices")[0] == "PY list_devices"
        time.sleep(0.5)
        assert builds(home) == 1, builds(home)

    def rust_only_command_waits_and_reports():
        go, _, _ = setup("slow")
        assert go("doctor")[0] == "RUST doctor"
        go, _, _ = setup("broken")
        assert "build failed" in go("doctor", rc=1)[1]

    return [first_call_does_not_wait, build_never_sees_keys, changed_source_is_not_served_by_old_binary,
            source_edited_during_build_is_built_again, options_before_the_command, help_and_version_never_build,
            exit_codes_pass_through, missing_cargo_is_not_a_failed_build, failed_build_is_not_repeated,
            rust_only_command_waits_and_reports]


def loopback_is_described_once_and_matches_the_code():
    skill = HERE.parent
    read = lambda f: (skill / f).read_text(encoding="utf-8")  # noqa: E731
    mentions = [line for line in read("SKILL.md").splitlines() if "loopback" in line.lower() or "127.0.0.1" in line]
    assert len(mentions) == 1 and "references/devtunnel.md" in mentions[0], mentions
    section = read("references/devtunnel.md").split("### Gọi chính máy này (loopback)")[1].split("\n### ")[0]
    assert "PORT_OWNER_TIMEOUT = 0.75\n" in read("scripts/dc-router.py")
    assert "PORT_OWNER_LIMIT: Duration = Duration::from_millis(750);" in read("rust/dkmt-router/src/config.rs")
    for text in ("0,75 giây", "DKMT_DISABLE_LOOPBACK=1", PC_HEADER, "blocked-wrong-pc", "-32003"):
        assert text in section, f"{text} is missing from the loopback section"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--router", default=str(Path.home() / ".dkmt" / "bin" / "dkmt-router"))
    ap.add_argument("--python-only", action="store_true")
    ap.add_argument("--only")
    a = ap.parse_args()
    cases = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) \
            else tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        routers = {"py": [sys.executable, str(HERE / "dc-router.py")]}
        mcp = {}
        if not a.python_only:
            routers["rust"] = [a.router, "--no-daemon"]
            mcp["rust-mcp"] = ([a.router, "mcp-stdio"], "mcp-rust")
        if shutil.which("node"):
            mcp["node-mcp"] = (["node", str(HERE / "dc-mcp-server.mjs")], "mcp-node")
        else:
            print("SKIP node-mcp: node was not found")
        for label, cmd in routers.items():
            found = {**router_cases(cmd, tmp), **wrong_pc_cases(cmd, tmp, "cli")}
            cases.update({f"{label}:{n}": f for n, f in found.items()})
        for label, (cmd, kind) in mcp.items():
            cases.update({f"{label}:{n}": f for n, f in wrong_pc_cases(cmd, tmp, kind).items()})
        cases["docs:loopback"] = loopback_is_described_once_and_matches_the_code
        if os.name == "posix":
            cases.update({f"launcher:{f.__name__}": f for f in launcher_cases(tmp)})
        todo = {n: f for n, f in cases.items() if not a.only or a.only in n}

        def attempt(item) -> bool:
            name, fn = item
            try:
                fn()
                return True
            except Exception as exc:  # noqa: BLE001 - every failure is reported by name
                print(f"FAIL {name}: {type(exc).__name__}: {str(exc)[:500]}")
                return False

        with ThreadPoolExecutor(min(8, 2 * (os.cpu_count() or 1))) as pool:
            passed = sum(pool.map(attempt, todo.items()))
    print(f"test_dkmt: {passed}/{len(todo)}")
    return 0 if passed == len(todo) and todo else 1


if __name__ == "__main__":
    sys.exit(main())
