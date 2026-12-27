#!/usr/bin/env python3
"""Offline checks for the routers (dc-router.py, dkmt-router, dc-mcp-server.mjs), dkmt-hostd and `dkmt`.

  python3 scripts/test_dkmt.py [--router PATH] [--hostd PATH] [--only TEXT]

Every router case runs against both routers with identical input, so they cannot drift apart. Needs node.
The programs of ../bin are tested; dkmt-hostd has none for Linux, so build it there with `cargo build`.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import importlib.util
import json
import os
import random
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
WINDOWS = os.name == "nt"
BIN = SKILL / "bin" / ("windows-x64" if WINDOWS else "linux-x64")
EXE = ".exe" if WINDOWS else ""
PC = socket.gethostname()
OTHER = f"NOT-{PC}"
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


K = "k" * 32
# What the state file may hold as localSecret, and whether that is a secret: judged as stored, before any trimming.
STORED = {"32": (K, True), "33": (K + "k", True), "65": ("k" * 65, True), "marks": ("!~" * 16, True), "31": (K[1:], False),
          "space_before": (" " + K, False), "space_after": (K + " ", False), "tab_after": (K + "\t", False),
          "line_after": (K + "\n", False), "space_inside": (K + " k", False), "delete": (K + "\x7f", False),
          "not_ascii": ("é" * 32, False), "number": (int("1" * 40), False), "false": (False, False), "null": (None, False),
          "list": ([K], False)}


def proof(secret, port, challenge, pc) -> str:
    """What a bridge that knows `secret` answers to the challenge of a caller on its own computer."""
    text = f"dkmt-port-proof-v1\n{port}\n{challenge}\n{pc.lower()}"
    return hmac.new(secret.encode(), text.encode(), hashlib.sha256).hexdigest()


def doctor_says(rc, stdout, up):
    """What `doctor --json` must say about the host of this PC: a host that is down is no failure of the others."""
    report = json.loads(stdout)
    assert (rc, report["exit_code"], [c["status"] for c in report["checks"] if c["id"] == "host"]) == (0, 0, ["ok" if up else "warn"]), stdout
    assert report["host"]["running"] is up and report["host"]["mcp_ready"] is up, stdout


HELD_PORTS = []


def closed_port() -> int:
    """A port nobody listens on, and that no other case or test run on this computer gets either.

    It lies below the range from which the system hands out ports, so a server on port 0 never lands on it.
    Test runs keep out of each other's way by the UDP port of the same number, held until the run ends.
    """
    for port in random.sample(range(20000, 32000), 500):
        mine = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            mine.bind(("127.0.0.1", port))
            with socket.socket() as s:
                s.bind(("127.0.0.1", port))
        except OSError:
            mine.close()
            continue
        HELD_PORTS.append(mine)
        return port
    raise AssertionError("no free port")


def wait_until(done, what, limit=60):
    """Waits for something that only a broken program never does, however slow the computer is."""
    end = time.monotonic() + limit
    while not done():
        assert time.monotonic() < end, f"not in {limit} s: {what}"
        time.sleep(0.02)


class Host:
    """Fake bridge that remembers what it was asked to run.

    Like the real one it names its computer on every reply and refuses requests without the secret.
    `asked` holds the requests that carried a secret or a token, `seen` all of them. With `wrong`,
    (step, status, form), it answers that step ("health" or a tool) as another computer; `late`
    counts the requests that still came after that.
    """

    def __init__(self, mode="ok", pc=PC, secret="", wrong=None, health=None, result=None):
        self.mode, self.pc, self.wrong, self.health = mode, pc, wrong, health
        self.seen, self.asked, self.ran, self.args, self.wrong_sent, self.late = [], [], [], [], 0, 0
        result = result or {"content": [{"type": "text", "text": "hi"}]}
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
                if secret and self.headers["X-DKMT-Challenge"]:
                    self.send_header("X-DKMT-Proof", proof(secret, outer.port, self.headers["X-DKMT-Challenge"], outer.pc))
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
                outer.args.append(req["params"]["arguments"])
                if outer.mode == "drop":
                    self.connection.shutdown(socket.SHUT_RDWR)
                    self.close_connection = True
                    return
                self.answer(200, {"jsonrpc": "2.0", "id": req["id"], "result": result})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class RawPort:
    """Local service that sends fixed bytes to whoever connects, `pause` seconds after each one.

    PROOF in the header X-DKMT-Proof becomes the right answer to the challenge, so that only the rest of the head is wrong."""

    def __init__(self, reply: bytes, pause: float = 0, hold: bool = False):
        self.got = b""
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]

        def serve(conn):
            with conn:
                try:
                    asked = conn.recv(65536)
                    self.got += asked
                    sent = re.search(rb"X-DKMT-Challenge: (\w+)", asked)
                    known = proof(SECRET, self.port, sent[1].decode() if sent else "", PC)
                    said = reply.replace(b"X-DKMT-Proof: PROOF\r", b"X-DKMT-Proof: " + known.encode() + b"\r")
                    for part in [bytes([b]) for b in said] if pause else [said]:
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


CONSOLE_OF = """import ctypes, sys
k, u = ctypes.WinDLL("kernel32", use_last_error=True), ctypes.WinDLL("user32")
k.GetConsoleWindow.restype, u.IsWindowVisible.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
k.FreeConsole()
if k.AttachConsole(int(sys.argv[1])):
    print("visible" if u.IsWindowVisible(k.GetConsoleWindow()) else "hidden")
else:
    print("none, error", ctypes.get_last_error())
"""


def has_a_hidden_console(pid):
    """Without a console of its own, a background program opens a window for each console program it runs."""
    p = subprocess.run([sys.executable, "-c", CONSOLE_OF, str(pid)], capture_output=True, encoding="utf-8", timeout=60)
    assert p.stdout.strip() == "hidden", f"the console of {pid}: {p.stdout}{p.stderr}"


def run_within(limit, args, **kw):
    """Like subprocess.run, which on Windows waits for ever when a program that stays behind keeps the pipe."""
    p, out = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, encoding="utf-8", **kw), []
    reader = threading.Thread(target=lambda: out.extend(p.stdout), daemon=True)
    reader.start()
    reader.join(limit)
    if reader.is_alive():
        p.kill()
        raise TimeoutError(f"{args[1:3]} or a program it started kept the pipe for {limit} s: {''.join(out)}")
    return subprocess.CompletedProcess(args, p.wait(limit), "".join(out))


def clean_env(home: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("DKMT_") and k.upper() != "TL_MASTER_KEY"}
    env.update(HOME=str(home), USERPROFILE=str(home), DKMT_DISABLE_CLOUD_CREDS="1", PYTHONUTF8="1")
    return env


def run_case(router, tmp, *, rc=0, here=None, relay=None, third=None, dead=False, name=PC, state_pc=PC,
             secret=SECRET, env=None, command=CALL, stdin="", may_fall_back=False, fallback=True, url=None):
    """Run one router command against three fake hosts and check its exit code.

    `here` is this PC's bridge, `relay` the configured channel, `third` the fallbackMcpUrl service.
    """
    home = Path(tempfile.mkdtemp(dir=tmp))
    here = here or Host(secret=SECRET)
    relay, third = relay or Host(pc=name), third or Host("foreign")
    try:
        (home / ".dkmt").mkdir()
        (home / ".dkmt" / "dkmt-host-state.json").write_text(
            json.dumps({"pc": state_pc, "port": closed_port() if dead else here.port, "localSecret": secret}), encoding="utf-8")
        minted = home / "minted"
        if os.name == "posix":
            cli = home / ".local" / "bin" / "devtunnel"
            cli.parent.mkdir(parents=True)
            cli.write_text(f"#!/bin/sh\necho x >> '{minted}'\necho '{{\"token\": \"new-token\"}}'\n", encoding="utf-8")
            cli.chmod(0o755)
        e = clean_env(home)
        e["DKMT_DEVICES_JSON"] = json.dumps([{"alias": "ME", "name": name, "deviceId": "device-id-1"}])
        e["DKMT_TUNNELS_JSON"] = json.dumps({
            "fallbackMcpUrl": f"http://127.0.0.1:{third.port}/mcp" if fallback else "", "fallbackMcpToken": "third-token",
            "devices": {"ME": {"name": name, "url": url or f"http://127.0.0.1:{relay.port}", "token": "relay-token",
                               "localSecret": "r" * 40, "tunnelId": "abc.asse"}}})
        e.update(env or {})
        p = subprocess.run(router + command, env=e, input=stdin, capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
        out = p.stdout + p.stderr
        assert rc is None or p.returncode == rc, f"exit code {p.returncode}, expected {rc}: {out}"
        assert not any(c in out for c in CREDENTIALS), f"a credential was printed: {out}"
        stray = [{k: v for k, v in q.items() if k not in ("authorization", "x-tunnel-authorization", "x-dkmt-secret")} for q in third.seen]
        assert may_fall_back or not third.seen, f"the fallback service was asked: {stray}, relay ran {relay.ran}: {out}"
        mints = len(minted.read_text().splitlines()) if minted.exists() else 0
        return SimpleNamespace(out=out, stdout=p.stdout, stderr=p.stderr, here=here, relay=relay, third=third, mints=mints)
    finally:
        for host in (relay, third, here):
            host.close()


def mcp_line(tool: str, **more) -> str:
    args = {"name": tool, "arguments": {"deviceId": "ME", "command": "x", **more}}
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
        "before-call": ("relay", "health", CALL, "devtunnel"),
        "bench-health": ("relay", "health", bench, ""),
        "bench-first": ("relay", "get_config", bench, ""),
        "bench-last": ("relay", "list_processes", bench, ""),
        "list-loopback": ("here", "health", LIST, ""),
        "list-relay": ("relay", "health", LIST, ""),
    }
    if kind != "cli":
        paths = {
            "relay": ("relay", "start_process", [], "call"),
            "before-call": ("relay", "health", [], "call"),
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
            assert not make_here or r.here.seen, "the port was not even asked"

    def stored_secret(value, usable):
        """The host knows the secret in any reading of it, so only the rule for the stored value decides."""
        knows = value if usable else str((value or [K])[0] if isinstance(value, list) or not value else value).strip()
        r = run(here=Host(secret=knows), secret=value)
        assert (r.here.ran, r.relay.ran) == ((["start_process"], []) if usable else ([], ["start_process"])), (r.here.ran, r.relay.ran)
        assert json.loads(r.out)["transport"] == ("loopback" if usable else "devtunnel") and usable == bool(r.here.asked), r.out

    def port_service(reply, pause=0.0, hold=False):
        t0 = time.monotonic()
        relay_only(lambda: RawPort(reply, pause, hold))
        assert time.monotonic() - t0 < 5, "the port check has no overall deadline"

    def list_devices_asks_relay_while_bridge_starts():
        r = run(here=Host("starting", secret=SECRET), command=LIST)
        dev = json.loads(r.out)["devices"][0]
        assert dev["online"] and dev["preferred_transport"] == "devtunnel", r.out
        assert r.here.asked and r.relay.seen

    def good_head():
        """The control of the port_owner cases: with nothing wrong in the head, the port does get the secret."""
        port = RawPort(named + b"Content-Length: 2\r\n\r\n{}")
        run(here=port, rc=None)
        assert SECRET.encode() in port.got, "the head of these cases is wrong by itself"

    def refused_then_relay_once():
        r = run(here=Host("refuse", secret=SECRET))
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
        r = run(name="OTHER-PC", here=Host(), command=["doctor", "--json"])
        assert r.here.seen and not r.here.asked, "the secret went to a port that proves nothing"
        doctor_says(0, r.stdout, False)
        doctor_says(0, run(name="OTHER-PC", command=["doctor", "--json"]).stdout, True)

    def answer(*names, status="HTTP/1.1 401 Unauthorized", more=()):
        """The head of an answer of our bridge, right in all but what a case changes, without the empty line."""
        return "".join(f"{line}\r\n" for line in (status, *(f"{PC_HEADER}: {n}" for n in names), "X-DKMT-Proof: PROOF", *more)).encode()

    named = answer(PC)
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
        "port_taken_under_our_name": dict(make_here=partial(Host, secret="x" * 40)),
        "host_that_proves_nothing": dict(make_here=Host),
        "short_secret": dict(secret="s" * 8),
        "secret_not_text": dict(secret=12345678901234567890123456789012345),
        "disabled": dict(env={"DKMT_DISABLE_LOOPBACK": "1"}),
        "forced_devtunnel": dict(command=CALL + ["--force-transport", "devtunnel"]),
    }.items():
        cases[label] = partial(relay_only, **kw)
    cases.update({f"stored_secret:{n}": partial(stored_secret, *form) for n, form in STORED.items()})
    for label, args in {
        "good_head": None,
        "two_names": (answer(PC, OTHER) + b"\r\n",),
        "two_names_reversed": (answer(OTHER, PC) + b"\r\n",),
        "two_names_in_one_line": (answer(f"{PC}, {OTHER}") + b"\r\n",),
        "empty_second_name": (answer(PC, "") + b"\r\n",),
        "not_http": (answer(PC, status="220 mail ready") + b"\r\n",),
        "bad_status": (answer(PC, status="HTTP/1.1 hello") + b"\r\n",),
        "line_without_colon": (answer(PC, more=["garbage"]) + b"\r\n",),
        "headers_cut_short": (named,),
        "headers_never_end": (named, 0, True),
        "silent": (b"", 0, True),
        "trickle": (named + b"\r\n", 0.1, True),
    }.items():
        cases[f"port_owner:{label}"] = partial(port_service, *args) if args else good_head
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


REFUSALS = ("HASH_MISMATCH", "BUSY", "STUCK_WRITE", "BACKUP_FAILED", "WRITE_TIMEOUT", "BAD_PATH", "DRAINING")
GUARD_ARGS = {"path": "t", "content": "x", "expected_sha256": "ab" * 32, "want_sha256": True}
NO_GUARD = "không có khóa"
SILENT, CUT = "silent", "cut"


def say(status=200, wait=0.0, named=True, body=None, last=False):
    """One answer of `Far`, naming it in a header or not. After a `last` one the connection is dead."""
    return SimpleNamespace(status=status, wait=wait, named=named, body=body or {}, last=last)


class Far:
    """A computer behind a relay. `health` and `tool` turn the number of a request of their kind into an answer."""

    def __init__(self, health, tool):
        self.seen, self.over, outer = [], threading.Event(), self  # seen: (kind, port of the caller)
        turn = {"health": iter(range(1, 99)), "tool": iter(range(1, 99))}

        class Handler(BaseHTTPRequestHandler):
            protocol_version, dead, log_message = "HTTP/1.1", False, lambda *_: None

            def do_GET(self, kind="health", plan=health):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                outer.seen.append((kind, self.client_address[1]))
                a = CUT if self.dead else plan(next(turn[kind]))
                if a in (SILENT, CUT):
                    self.close_connection = outer.over.wait(60 if a == SILENT else 1) or True
                    return
                time.sleep(a.wait)
                self.dead = a.last
                body = b"{" if a.body == CUT else json.dumps({"id": 1, "result": {"content": []}, **a.body}).encode()
                self.send_response(a.status)
                self.send_header("Content-Length", str(len(body)))
                if a.named:
                    self.send_header(PC_HEADER, "FAR-PC")
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                self.do_GET("tool", tool)

            def do_CONNECT(self):  # as a proxy, it leads to itself
                outer.seen.append(("connect", self.client_address[1]))
                self.send_response(200)
                self.end_headers()

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True).start()

    def kinds(self):
        return " ".join(kind for kind, _ in self.seen)

    def close(self):
        self.over.set()
        self.server.shutdown()
        self.server.server_close()


# Lets `dc-mcp-server.mjs` speak https to a server without a certificate, and stops its clock at the
# milliseconds in the file beside this one. Only what TLS and time decide is replaced.
PRELOAD = """
const fs = require('fs'), net = require('net'), tls = require('tls'), now = performance.now.bind(performance);
tls.connect = (o) => {
  const s = o.socket || net.connect(o.port, o.host);
  const ready = () => setImmediate(() => s.emit('secureConnect'));
  o.socket ? ready() : s.once('connect', ready);
  return s;
};
performance.now = () => fs.existsSync(__dirname + '/clock') ? Number(fs.readFileSync(__dirname + '/clock')) : now();
"""


def far_cases(router, tmp, kind):
    """Nothing may be sent before the computer gave its name. An MCP router's answers are read as exit codes."""
    ok, args = say(), {"command": "x", "timeout_ms": 120000}

    def as_code(answer):
        text = json.dumps(json.loads(answer), ensure_ascii=False)
        return 20 if "FALLBACK_REQUIRED" in text else 4 if "OUTCOME_UNKNOWN" in text else 0, text

    def one_call(rc, kinds, health=ok, tool=ok, says="", mints=0, then=None, more=(), fallback=False, cmd=None, https="", **env):
        """`then` is the answer to every `/health` but the first."""
        far, mcp, t0 = Far(lambda n: then if then and n > 1 else health, lambda n: tool), kind == "mcp", time.monotonic()
        if https:  # to the computer itself, or through a proxy
            env["HTTPS_PROXY"] = f"http://{https}127.0.0.1:{far.port}"
            https = f"https://{'127.0.0.1' if https == 'direct@' else 'far.example'}:{far.port}"
        r = run_case(preloaded()[0] if https else router, tmp, rc=0 if mcp else rc, name="FAR-PC", relay=far, fallback=fallback, url=https,
                     env={"DKMT_DAEMON_IDLE_SEC": "20", **env},
                     command=cmd or [] if mcp or cmd else ["call", "start_process", json.dumps(args), "--device", "ME", "--json", *more],
                     stdin=mcp_line("start_process", **args) if mcp else "", may_fall_back=fallback)
        code, text = as_code(r.stdout) if mcp else (rc, r.out)
        same = ("host_unreachable" in text) == (says == "host_unreachable") and (health != SILENT or "devtunnel_timeout" in text)
        assert code == rc and says in text and same, f"{code}, expected {rc} {says}: {text}"
        assert (far.kinds(), r.mints, len(r.third.ran)) == (kinds, mints, int(fallback)), (far.seen, r.mints)
        assert time.monotonic() - t0 < 12 + getattr(tool, "wait", 0), time.monotonic() - t0

    def preloaded():
        js = Path(tempfile.mkdtemp(dir=tmp)) / "preload.cjs"
        js.write_text(PRELOAD, encoding="utf-8")
        return [router[0], "--require", str(js), *router[1:]], js.parent / "clock"

    def heard_for_25_s():
        command, clock = preloaded()
        with session(command=command) as far:
            for at, want in ((0, "health tool"), (24000, "tool"), (50000, "health tool")):
                clock.write_text(str(at))
                before = len(far.seen)
                assert far.call() == 0 and " ".join(k for k, _ in far.seen[before:]) == want, (at, far.seen)

    @contextmanager
    def session(health=lambda n: ok, tool=lambda n: ok, timeout=65, command=router):
        """Several calls of one router process: `call`, or `ask` and later `answer`."""
        far, env = Far(health, tool), clean_env(Path(tempfile.mkdtemp(dir=tmp)))
        env["DKMT_CALL_TIMEOUT_MS"] = str(timeout * 1000)
        env["DKMT_DEVICES_JSON"] = json.dumps([{"alias": "ME", "name": "FAR-PC", "deviceId": "device-id-1"}])
        env["DKMT_TUNNELS_JSON"] = json.dumps(
            {"devices": {"ME": {"name": "FAR-PC", "url": f"http://127.0.0.1:{far.port}", "token": "relay-token"}}})
        if kind == "daemon":
            run = partial(run_within, 60, env=env)
            far.status = lambda: json.loads(run(router + ["daemon", "status"]).stdout)
        else:
            server = subprocess.Popen(command, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8")

        def ask(n=1):
            print(end=n * mcp_line("start_process"), file=server.stdin, flush=True)

        far.ask, far.answer = ask, lambda: as_code(server.stdout.readline())[0]
        far.call = lambda: run(router + CALL + ["--timeout", str(timeout)]).returncode if kind == "daemon" else ask() or far.answer()
        try:
            if kind == "daemon":
                p = run(router + ["daemon", "start"], stderr=subprocess.STDOUT)
                assert p.returncode == 0, p.stdout
            yield far
        finally:
            far.close()
            run(router + ["daemon", "stop"]) if kind == "daemon" else server.communicate(timeout=30)

    def hidden_console():
        with session() as far:
            seen = {}
            wait_until(lambda: seen.update(far.status()) or seen["running"], "the daemon has not started")
            has_a_hidden_console(seen["pid"])

    def asked_once():
        with session() as far:
            assert (far.call(), far.call(), far.kinds()) == (0, 0, "health tool tool"), far.seen
            assert len({port for _, port in far.seen}) == 1, far.seen

    def lost_answer(lost):
        with session(lambda n: ok if n == 1 else SILENT, lambda n: ok if n == 1 else lost, timeout=6) as far:
            assert [far.call(), far.call(), far.call()] == [0, 4, 20], far.seen
            assert far.kinds() == "health tool tool health" and far.seen[3][1] != far.seen[2][1], far.seen

    def late_answer_does_not_hide_a_loss():
        with session(tool=lambda n: {2: say(wait=10), 3: CUT}.get(n, ok)) as far:
            assert far.call() == 0 and not far.ask()
            wait_until(lambda: len(far.seen) == 3, far.seen)
            far.ask()
            assert [far.answer(), far.answer(), far.call()] == [4, 0, 0], far.seen
            assert far.kinds() == "health tool tool tool health tool", far.seen

    def the_limit_of_connections_comes_back():
        go = threading.Event()
        with session(tool=lambda n: go.wait(60) and ok) as far:
            far.ask(2)
            go.set()
            assert [far.answer(), far.answer()] == [0, 0], far.seen
            go.clear()
            far.ask(10)
            try:
                wait_until(lambda: far.kinds().count("tool") >= 2 + 8, far.seen)
                time.sleep(0.5)  # for one too many
                assert far.kinds().count("tool") == 2 + 8, f"more than 8 at a time: {far.seen}"
            finally:
                go.set()
            assert [far.answer() for _ in range(10)] == 10 * [0], far.seen

    no, keep, off = say(401, named=False), {"DKMT_DISABLE_TOKEN_AUTOREFRESH": "1"}, partial(one_call, says="host_unreachable")
    cases = {
        "silent": partial(off, 20, "health", SILENT),
        "silent:connect_10_s": partial(off, 20, "health", SILENT, DKMT_CONNECT_TIMEOUT_MS="10000",
                                       more=[] if kind == "mcp" else ["--connect-timeout", "10"]),
        **{f"nameless:{s}": partial(off, 20, "health", say(s, named=False)) for s in (200, 404, 502)},
        "slow_tool": partial(one_call, 0, "health tool", tool=say(wait=7)),
        "not_ready": partial(one_call, 0, "health tool", say(body={"mcpReady": False})),
        "named_401": partial(one_call, 0, "health tool", say(401, body=CUT)),
        "named_401_in_body": partial(one_call, 0, "health tool", say(401, named=False, body={"pc": "FAR-PC"}), **keep),
        "401_without_renewal": partial(one_call, 20, "health", no, says="http_401", **keep),
        **({"late_answer": late_answer_does_not_hide_a_loss} if kind == "mcp" else {}),
    }
    if router[-1].endswith(".mjs"):
        cases["limit"] = the_limit_of_connections_comes_back
        cases["heard_for_25_s"] = heard_for_25_s
        slow = {"DKMT_CONNECT_TIMEOUT_MS": "30000"}
        cases["https"] = partial(one_call, 0, "health tool", https="direct@")
        cases["https:silent"] = partial(off, 20, "health", SILENT, https="direct@", **slow)
        cases["proxy"] = partial(one_call, 0, "connect health tool", https="u:p@")
        cases["proxy:silent"] = partial(off, 20, "connect health", SILENT, https="u:p@", **slow)
        cases["proxy:bad_credentials"] = partial(one_call, 20, "", says="Invalid proxy credentials encoding", https="%ZZ:p@")
    if os.name == "posix":
        cases["401_then_new_token"] = partial(one_call, 0, "health health tool", no, then=ok, mints=1)
        cases["401_for_ever"] = partial(one_call, 20, "health health", no, says="http_401", mints=1)
        cases["named_401_for_the_tool"] = partial(one_call, 20, "health tool", tool=say(401, named=False, body={"pc": "FAR-PC"}))
        cases["401_again_for_the_tool"] = partial(one_call, 20, "health health tool", no, no, then=ok, mints=1)
    if kind != "mcp":
        cases["benchmark"] = partial(one_call, 0, "health" + 4 * " tool", say(named=False), cmd="benchmark --device ME --iterations 1".split())
        cases["silent:forced"] = partial(off, 10, "health", SILENT, more=["--force-transport", "devtunnel"])
        cases["other_channel"] = partial(off, 0, "health", say(502, named=False), fallback=True)
    if kind != "cli":
        cases["asked_once"] = asked_once
        cases["lost:silent"] = partial(lost_answer, SILENT)
        cases["lost:broken"] = partial(lost_answer, say(body=CUT))
        cases["lost:nameless"] = partial(lost_answer, say(502, named=False, last=True))
    if kind == "daemon" and WINDOWS:
        cases["hidden_console"] = hidden_console
    return {f"far:{n}": f for n, f in cases.items()}


def guard_cases(router, tmp, kind):
    """What the host's file guard says reaches the caller, and never becomes a write without it."""
    run = partial(run_case, router, tmp, name="OTHER-PC")
    write = ["call", "write_file", json.dumps(GUARD_ARGS), "--device", "ME"]
    line = mcp_line("write_file", **GUARD_ARGS)
    note = "copy kept at X"

    def host(text, **meta):
        result = {"content": [{"type": "text", "text": text}], "_dkmt": meta}
        return Host(pc="OTHER-PC", result={**result, "isError": True} if "refused" in meta else result)

    def refusal(code):
        text = f"DKMT_REFUSED {code}: x"
        if kind != "cli":
            r = run(relay=host(text, refused=code), stdin=line, command=[])
            assert json.loads(r.stdout)["result"]["isError"] is True and text in r.stdout, r.out
        else:
            r = run(relay=host(text, refused=code), command=write, rc=1)
            assert text in r.stdout and r.relay.ran == ["write_file"], r.out
            r = run(relay=host(text, refused=code), command=write + ["--json"])
            assert json.loads(r.stdout)["ok"] is False, r.out
        assert r.relay.ran == ["write_file"] and r.relay.args[0]["expected_sha256"] == "ab" * 32, r.relay.args

    def hash_and_warnings():
        if kind != "cli":
            r = run(relay=host("done", sha256="c" * 64, warnings=[note]), stdin=line, command=[])
            blocks = json.loads(r.stdout)["result"]["content"]
            assert blocks[0]["text"] == "done" and len(blocks) == 2, blocks
            assert "c" * 64 in blocks[1]["text"] and note in blocks[1]["text"], blocks
            return
        r = run(relay=host("done", sha256="c" * 64, warnings=[note]), command=write)
        assert r.stdout == "done\n" and "c" * 64 in r.stderr and note in r.stderr, r.out
        r = run(relay=host("done", sha256="c" * 64), command=write + ["--json"])
        assert json.loads(r.stdout)["result"]["_dkmt"]["sha256"] == "c" * 64, r.out

    def other_channel_gets_no_guard_arguments():
        alone = {"DKMT_TUNNELS_JSON": "{}"}
        if kind != "cli":
            r = run(stdin=line, command=[], env=alone)
            text = json.loads(r.stdout)["result"]["content"][0]["text"]
            assert "FALLBACK_REQUIRED" in text and "Leave out expected_sha256, want_sha256" in text, text
            assert NO_GUARD in text, text
            return
        r = run(command=write + ["--force-transport", "fallback"], may_fall_back=True)
        assert set(r.third.args[0]) == {"path", "content", "deviceId"} and NO_GUARD in r.stderr, (r.third.args, r.out)
        r = run(command=write + ["--force-transport", "fallback", "--json"], may_fall_back=True)
        assert NO_GUARD in json.loads(r.stdout)["warning"], r.out
        r = run(command=write, env=alone, rc=20)
        obj = json.loads(r.stdout)
        assert set(obj["clean_arguments"]) == {"path", "content"} and NO_GUARD in obj["warning"], r.out

    return {**{f"guard:refusal:{c}": partial(refusal, c) for c in REFUSALS},
            "guard:hash_and_warnings": hash_and_warnings,
            "guard:other_channel": other_channel_gets_no_guard_arguments}


PY_LOCK = """import runpy, pathlib
lock, target = pathlib.Path({lock!r}), {target!r}
g = runpy.run_path({script!r})['_acquire_lock'].__globals__
def take(wait=0.1):
    try:
        return g['_acquire_lock'](lock, wait)
    except OSError:
        return ''
"""
JS_LOCK = """const fs = require('fs'), path = require('path'), crypto = require('crypto');
const lock = {lock}, target = {target}, take = () => acquireLock(lock);
"""
# The old lock is released and taken by a third party just before the thief gets the guard.
LATE_THIEF = {"py": """real = g['_remove_lock']
def swapped(p, may_remove):
    g['_remove_lock'] = real
    p.unlink(); p.write_text('third')
    return real(p, may_remove)
g['_remove_lock'] = swapped
print(take())""", "mjs": """const real = removeLock;
removeLock = (f, may) => { removeLock = real; fs.rmSync(f); fs.writeFileSync(f, 'third'); return real(f, may); };
console.log(take());"""}
# Neither a refreshed token nor any file of a cloud bundle may be written; prints the bundle files that were.
# Runs the commands of devtunnel-host.ps1 as they are, on a state file each. Only the world around them is played: processes, devtunnel,
# and the bridge, which knows what it got in DKMT_LOCAL_SECRET and is ready for a caller with exactly that.
PS_WORLD = r"""
$ErrorActionPreference = 'Stop'; $HostdPath = "$PSScriptRoot/none.cmd"; $McpServerPath = $PSCommandPath; $StatePath = "$PSScriptRoot/state.json"
$TransportMode = ''; $Port = 18111; $TunnelId = ''; $Alias = ''
function Find-DevTunnelExe { 'devtunnel' }
function Assert-MicrosoftDevTunnelSignature {}
function Ensure-ConfigDir {}
function Invoke-CloudPush {}
function Start-Sleep {}
function Mask-TunnelHost { 'x' }
function Get-ClientConfigDir { "$PSScriptRoot/none" }
function Extract-TokenFromOutput { 'x' }
function Find-TunnelPortUrl { 'https://x.example' }
function Get-ProcessStartFileTimeUtc { 1 }
function Invoke-NativeCommand { [pscustomobject]@{ ExitCode = 0; Stdout = '{}'; Stderr = '' } }
function Start-Process {
    param($FilePath, $ArgumentList, $WindowStyle, $RedirectStandardOutput, $RedirectStandardError, [switch]$PassThru)
    if ($FilePath -eq 'devtunnel') { $id = 456 } else { $id = 321; $script:knows = $env:DKMT_LOCAL_SECRET }
    $script:alive += $id
    [pscustomobject]@{ Id = $id }
}
function Test-ProcessAlive { param($PidValue, $ExpectedNamePattern, $ExpectedStartFileTimeUtc) $script:alive -contains $PidValue }
function Stop-TrackedProcess { param($PidValue, $ExpectedNamePattern, $ExpectedStartFileTimeUtc) $script:stopped++ }
function Save-HostState { param($State) $script:saved += [string]$State.localSecret; [System.IO.File]::WriteAllText($StatePath, ($State | ConvertTo-Json)) }
function Test-McpHealth {
    param($CheckPort, $LocalSecret)
    if (++$script:asked -gt 9) { throw 'never ready' }
    if ($script:alive -contains 321 -and $LocalSecret -and $LocalSecret -ceq $script:knows) { [pscustomobject]@{ ok = $true; mcpReady = $true } }
}
$answers = foreach ($line in [System.IO.File]::ReadAllLines("$PSScriptRoot/ask")) {
    $ask = $line | ConvertFrom-Json
    $alive = @($ask.alive); $knows = $ask.knows; $saved = @(); $stopped = 0; $asked = 0
    [System.IO.File]::WriteAllText($StatePath, $ask.state)
    try { $said = [string](Invoke-HostAction -RunAction $ask.action | Out-String) } catch { $said = "error: $_" }
    [pscustomobject]@{ said = $said; saved = @($saved); knows = $knows; stopped = $stopped } | ConvertTo-Json -Compress
}; [System.IO.File]::WriteAllLines("$PSScriptRoot/answers", [string[]]$answers)  # as UTF-8: a console has its own code page
"""
LOST_LOCK = {"py": """g['_acquire_lock'] = lambda *a: 'mine'; g['_persist_refreshed_token_to_file'](target, 'ME', 'b')
cfg, SN = lock.parent / 'cfg', __import__('types').SimpleNamespace
g['_config_dir'] = lambda: cfg
try: g['materialize_cloud_bundle'](SN(raw_devices={}, raw_tunnels={}, rev=1, updated_at=''), True); raise SystemExit('no err')
except OSError: print([p.name for p in cfg.iterdir()])""",
             "mjs": """acquireLock = () => 'mine'; persistRefreshedTokenToFile(target, 'ME', 'b');
const CONFIG_DIR = path.join(path.dirname(target), 'cfg'), TUNNEL_FILES = [], DEVICE_FILES = [];
let ok = false; try { materializeCloudBundle({ rawDevices: {}, rawTunnels: {}, rev: 1, updatedAt: '' }); } catch { ok = true; }
if (!ok) throw new Error('no err'); console.log(JSON.stringify(fs.readdirSync(CONFIG_DIR)));"""}


def lock_cases(tmp: Path):
    """The lock of the configuration files, in dc-router.py and dc-mcp-server.mjs."""
    js = (HERE / "dc-mcp-server.mjs").read_text(encoding="utf-8")
    js = "".join(js[js.index(a):js.index(b)] for a, b in (
        ("function isStale(", "/** Fresh connect token"), ("/** Atomic replacement", "/** Fill an empty config")))

    def run(kind, body, text="old", age=20.0, guard=False):
        lock = Path(tempfile.mkdtemp(dir=tmp)) / "c.json.lock"
        target = lock.with_name("c.json")
        target.write_text('{"devices": {"ME": {"token": "a"}}}', encoding="utf-8")
        for f in [lock, Path(f"{lock}.gd")][:1 + guard]:
            f.write_text(text, encoding="ascii")
            os.utime(f, (time.time() - age,) * 2)
        if kind == "py":
            head = PY_LOCK.format(lock=str(lock), target=str(target), script=str(HERE / "dc-router.py"))
            cmd = [sys.executable, "-c", head + body]
        else:
            cmd = ["node", "-e", JS_LOCK.format(lock=json.dumps(str(lock)), target=json.dumps(str(target))) + js + body]
        p = subprocess.run(cmd, env=clean_env(tmp), capture_output=True, text=True, encoding="utf-8", timeout=30)
        assert p.returncode == 0, p.stderr
        return p.stdout.strip(), p.stderr, lock.exists() and lock.read_text(encoding="ascii"), target.read_text(encoding="utf-8")

    def late_thief(kind):
        code, _, now, _ = run(kind, LATE_THIEF[kind])
        assert (code, now) == ("", "third"), "the thief removed a lock that was in use"

    def guard_is_respected(kind):
        code, err, now, _ = run(kind, "print(take())" if kind == "py" else "console.log(take());", guard=True)
        assert (code, now) == ("", "old") and "c.json.lock.gd" in err, (code, now, err)

    def empty_lock_is_taken_again(kind):
        code, _, now, _ = run(kind, "print(take(3))" if kind == "py" else "console.log(take());", text="")
        assert len(code) == 32 and now == code, (code, now)

    def lost_lock_writes_nothing(kind):
        files, _, now, config = run(kind, LOST_LOCK[kind], text="third", age=0)
        assert '"token": "a"' in config and (now, files) == ("third", "[]"), (now, config, files)

    return {f"lock:{kind}:{f.__name__}": partial(f, kind) for kind in ("py", "mjs")
            for f in (late_thief, guard_is_respected, empty_lock_is_taken_again, lost_lock_writes_nothing)}


def proof_cases(hostd: str, tmp: Path):
    """Both hosts prove that they know the secret, and devtunnel-host.ps1 asks for that proof."""
    dc = "require('readline').createInterface({input: process.stdin}).on('line', l => { const m = JSON.parse(l); " \
         "m.id === undefined || console.log(JSON.stringify({jsonrpc: '2.0', id: m.id, result: {tools: []}})) })"

    def check(command, visit, secret=SECRET, usable=True, port=None):
        """With port 0 the system picks one, so only the port that is really open can be in the proof."""
        home, port = Path(tempfile.mkdtemp(dir=tmp)), closed_port() if port is None else port
        (home / "dc.js").write_text(dc, encoding="utf-8")
        p = subprocess.Popen([*command, "--port", str(port), "--dc-entry", str(home / "dc.js")], stdin=subprocess.DEVNULL,
                             env={**clean_env(home), "DKMT_LOCAL_SECRET": secret}, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        try:
            started = json.loads(p.stdout.readline())
            assert started["event"] == "listening" and port in (0, started["port"]), started
            visit(started["port"], secret, usable)
        finally:
            p.kill()
            p.wait()
            p.stdout.close()

    def proves(port, secret, usable):
        challenge = "0b" * 31 + "0B"
        for host, sent, want in ((f"127.0.0.1:{port}", challenge, proof(secret, port, challenge, PC) if usable else None),
                                 (f"localhost:{port}", challenge, None), (f"127.0.0.1:{port - 1}", challenge, None),
                                 *((f"127.0.0.1:{port}", c, None) for c in ("0b", challenge + "0b", "zz" * 32))):
            req = Request(f"http://127.0.0.1:{port}/health", headers={"Host": host, "X-DKMT-Challenge": sent})
            try:
                build_opener(ProxyHandler({})).open(req, timeout=30)
                raise AssertionError("answered without the secret")
            except HTTPError as e:
                assert (e.code, e.headers["X-DKMT-Proof"]) == (401, want), (host, sent, e.code)

    def powershell(port, *_):
        """`ask` lines of: port, state file. Answers: yes, no, or an error of the stored secret."""
        text = (HERE / "devtunnel-host.ps1").read_text(encoding="utf-8-sig")
        parts = [re.search(rf"^function {n} {{.*?^}}", text, re.S | re.M).group(0)
                 for n in ("Get-StoredSecret", "New-RandomSecret", "Test-PortKnowsSecret", "Test-McpHealth")]
        home, script = Path(tempfile.mkdtemp(dir=tmp)), """
            foreach ($line in [System.IO.File]::ReadAllLines("$PSScriptRoot/ask")) {
                $at, $json = $line.Split([char[]]' ', 2)
                try {
                    $s = Get-StoredSecret -State ($json | ConvertFrom-Json)
                    if ($s -eq '') { 'new' } elseif (Test-McpHealth -CheckPort $at -LocalSecret $s) { 'yes' } else { 'no' }
                } catch { if ("$_" -like '*localSecret*') { 'error' } else { "$_" } }
            }"""
        good = {n: Host(secret=v) for n, (v, usable) in STORED.items() if usable}
        other = Host(secret="x" * 40)
        asks = [(port, SECRET, "yes"), (other.port, SECRET, "no"), *((h.port, STORED[n][0], "yes") for n, h in good.items()),
                *((port, v, "error") for v, usable in STORED.values() if not usable), (port, "", "new"), (port, " \t", "new")]
        try:
            (home / "ask").write_text("".join(f"{at} {json.dumps({'localSecret': v})}\n" for at, v, _ in asks) + f"{port} {{}}\n")
            (home / "ask.ps1").write_text("\n".join([*parts, script]), encoding="utf-8-sig")
            p = subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(home / "ask.ps1")],
                               capture_output=True, text=True, timeout=240)
            assert p.stdout.splitlines() == [want for *_, want in asks] + ["new"], p.stdout + p.stderr
            assert other.seen and not other.asked, "the secret went to a port that proves nothing"
        finally:
            for h in (other, *good.values()):
                h.close()

    def powershell_commands():
        """start, refresh-token, status and stop: on no host, on one that knows the secret, and on one that does not."""
        text = (HERE / "devtunnel-host.ps1").read_text(encoding="utf-8-sig")
        parts = [re.search(rf"^function {n} {{.*?^}}", text, re.S | re.M).group(0)
                 for n in ("Get-StoredSecret", "New-RandomSecret", "Read-HostState", "Invoke-StatusOutput", "Invoke-HostAction")]
        base = {"port": 18111, "tunnelId": "t", "mcpPid": 321, "tunnelPid": 456, "url": "https://x.example",
                "connectToken": "x", "updatedAt": ""}
        kinds = {**{n: (v, "good" if usable else "bad") for n, (v, usable) in STORED.items()}, "hex": ("0a" * 32, "good"),
                 "empty": ("", "none"), "blank": (" \t", "none"), "absent": (..., "none")}
        plan = [(a, w, n) for n in kinds for a in ("start", "refresh-token", "status", "stop") for w in ("cold", "live", "other")]
        home = Path(tempfile.mkdtemp(dir=tmp))
        (home / "ask").write_text("".join(json.dumps({
            "action": a, "alive": [] if w == "cold" else [321, 456], "knows": str(kinds[n][0]) if w == "live" else "x" * 40,
            "state": json.dumps({**base, **({} if kinds[n][0] is ... else {"localSecret": kinds[n][0]})})}) + "\n" for a, w, n in plan))
        (home / "run.ps1").write_text(PS_WORLD.replace("\n$answers =", "\n" + "\n".join(parts) + "\n$answers =", 1), encoding="utf-8-sig")
        p = subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(home / "run.ps1")],
                           capture_output=True, encoding="utf-8", errors="replace", timeout=240)
        answers = [json.loads(line) for line in (home / "answers").read_text(encoding="utf-8").splitlines()] if p.returncode == 0 else p.stderr
        assert len(answers) == len(plan), answers
        for (action, world, name), r in zip(plan, answers):
            (value, kind), saved = kinds[name], r["saved"]
            if action == "status":
                good = json.loads(r["said"])["McpReady"] is (kind == "good" and world == "live") and not saved
            elif action == "stop":
                good = "error" not in r["said"] and r["stopped"] == 2 and len(saved) == 1
            elif kind == "bad" or world == "other" or world == "live" and kind == "none":
                good = r["said"].startswith("error: The localSecret" if kind == "bad" else "error: The bridge") and not saved
            else:
                # A refresh of a host that is fine stores the token once and does not go through start.
                good = (len(saved) == 1 if (action, world) == ("refresh-token", "live") else saved) and set(saved) == {r["knows"]} and (saved[0] == value if kind == "good" else re.fullmatch("[0-9a-f]{64}", saved[0]))
            assert good and (action == "stop" or not r["stopped"]), (action, world, name, r)

    node = ["node", str(HERE / "mcp-devtunnel-server.mjs")]
    cases = {f"proof:{name}:{n}": partial(check, command, proves, *STORED[n])
             for name, command in (("hostd", [hostd, "bridge"]), ("node", node)) for n, (s, _) in STORED.items()
             if isinstance(s, str) and s.isprintable()}  # neither host starts with a control character
    cases.update({f"proof:{name}:any_port": partial(check, command, proves, port=0) for name, command in (("hostd", [hostd, "bridge"]), ("node", node))})
    shell = "powershell" if WINDOWS else shutil.which("pwsh")
    if shell:
        cases["proof:powershell"] = partial(check, node, powershell)
        cases["proof:powershell_commands"] = powershell_commands
    return cases


def hostd_cases(hostd: str, router: str, tmp: Path):
    """Stopping or replacing the host never cuts off a command unless --force says so."""
    source = (SKILL / "rust/dkmt-hostd/src/bridge.rs").read_text(encoding="utf-8")
    fake_dc = re.search(r'const SCRIPT: &str = r#"(.*?)"#;', source, re.S).group(1)
    slow = "if (t === 'SLOW') return setTimeout(() => say(m.id, 'No active sessions'), 1500);"
    assert fake_dc.count(slow) == 1, "the fake Desktop Commander changed"
    fake_dc = fake_dc.replace(slow, """if (t === 'SLOW') return void function run() {
      fs.existsSync(__filename + '.hold') ? setTimeout(run, 20) : say(m.id, 'No active sessions');
    }();""")

    class Rig:
        def __init__(self, sessions="", tail=""):
            self.home = Path(tempfile.mkdtemp(dir=tmp))
            self.dc, self.state = self.home / "dc.js", self.home / "state.json"
            self.dc.write_text(fake_dc + f"\nfs.appendFileSync({json.dumps(str(self.home / 'pids'))}, process.pid + '\\n');{tail}",
                               encoding="utf-8")
            if sessions:
                (self.home / "dc.js.sessions").write_text(sessions, encoding="utf-8")

        def __enter__(self):
            self.start()
            self.old = json.loads(self.state.read_text(encoding="utf-8"))
            return self

        def __exit__(self, *_):
            self.state.write_text(json.dumps(self.old), encoding="utf-8")
            self.run("stop", "--force", rc=None)
            now = self.home / "second"
            if now.exists():
                self.state.write_text(now.read_text(encoding="utf-8"), encoding="utf-8")
                self.run("stop", "--force", rc=None)

        def run(self, *args, rc=0):
            p = run_within(100, [hostd, "host", *args, "--state-path", str(self.state)], env=clean_env(self.home),
                           stderr=subprocess.STDOUT)
            assert rc is None or p.returncode == rc, f"{args}: exit code {p.returncode}: {p.stdout}"
            return p.stdout

        def start(self, rc=0):
            return self.run("start", "--transport-mode", "direct", "--public-url", "https://x.example", "--alias", "ME",
                            "--port", str(closed_port()), "--dc-entry", str(self.dc), rc=rc)

        def post(self, route, body=None, secret=None):
            req = Request(f"http://127.0.0.1:{self.old['port']}{route}", json.dumps(body).encode() if body else b"", {
                "Content-Type": "application/json", "X-DKMT-Secret": self.old["localSecret"] if secret is None else secret})
            try:
                with build_opener(ProxyHandler({})).open(req, timeout=60) as r:
                    return r.status, json.load(r)
            except HTTPError as e:
                return e.code, json.loads(e.read() or b"{}")

        def call(self, tool, **args):
            _, v = self.post("/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                      "params": {"name": tool, "arguments": args}})
            return v["result"]["content"][0]["text"] if "result" in v else json.dumps(v)

        def running(self, **args):
            """Starts a command, and returns once Desktop Commander has it: the way to its answer."""
            answer = in_background(self.call, "echo", **args)
            log = self.home / "dc.js.log"
            wait_until(lambda: log.exists() and '"name":"echo"' in log.read_text(encoding="utf-8").replace(" ", ""),
                       "the command has not arrived")
            return answer

        def works(self):
            return self.call("echo", text="still here") == "still here"

        def children_gone(self):
            pids = [int(p) for p in (self.home / "pids").read_text().split()]
            wait_until(lambda: not any(alive(p) for p in pids), "Desktop Commander is still running")
            return bool(pids)

    def alive(pid):
        if WINDOWS:
            out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
            return str(pid) in out
        try:
            return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
        except OSError:
            return False

    def in_background(fn, *args, **kw):
        box = []

        def work():
            try:
                box.append(fn(*args, **kw))
            except OSError as e:
                box.append(repr(e))
        t = threading.Thread(target=work)
        t.start()
        return lambda: (t.join(60), box[0] if box else None)[1]

    def waits_for_the_command(replace):
        # This child outlives its stdin, so only the host can end it.
        with Rig(tail="" if replace else "rl.removeAllListeners('close'); setTimeout(() => {}, 30000);") as r:
            answer = r.running(text="done", late_ms=2500)
            r.start() if replace else r.run("stop")
            if replace:
                (r.home / "second").write_text(r.state.read_text(encoding="utf-8"), encoding="utf-8")
            text = answer()
            assert text == "done", f"the command was cut off: {text}"
            if not replace:
                assert r.children_gone(), "Desktop Commander is still running"

    def open_terminal_keeps_the_host(replace):
        with Rig("PID: 7, Blocked: false, Runtime: 1s") as r:
            out = r.start(rc=1) if replace else r.run("stop", rc=1)
            assert "Terminal sessions still open" in out and "--force" in out and r.works(), out

    def unsure_means_no(reply):
        """An older host without /shutdown, or one that does not answer: nothing is ended."""
        with Rig() as r:
            port = RawPort(reply)
            try:
                r.state.write_text(json.dumps({**r.old, "port": port.port}), encoding="utf-8")
                before = r.state.read_bytes()
                for command in (partial(r.run, "stop"), r.start, partial(r.run, "refresh-token", "--dc-entry", str(r.dc))):
                    port.got = b""
                    out = command(rc=1)
                    assert b"X-DKMT-Challenge" in port.got and r.old["localSecret"].encode() not in port.got
                    assert "older version" in out and "--force" in out, out
                    assert r.state.read_bytes() == before and r.works()
                assert json.loads(r.run("status"))["McpReady"] is False and r.state.read_bytes() == before
                r.dc = r.home / "missing.js"
                for command in (r.start, partial(r.run, "refresh-token", "--dc-entry", str(r.dc))):
                    out = command(rc=1)
                    assert "--force" not in out and r.state.read_bytes() == before and r.works(), out
            finally:
                port.close()

    def unusable_secret(secret):
        """Told before anything is stopped or stored, and without the advice to use --force."""
        with Rig() as r:
            r.state.write_text(json.dumps({**r.old, "localSecret": secret}), encoding="utf-8")
            before = r.state.read_bytes()
            for command in (r.start, partial(r.run, "refresh-token", "--dc-entry", str(r.dc))):
                out = command(rc=1)
                assert "localSecret" in out and "--force" not in out, out
                assert r.state.read_bytes() == before and r.works()
            out = r.run("stop", rc=1)
            assert "localSecret" in out and "older version" not in out and r.state.read_bytes() == before and r.works(), out

    def ask_doctor(r, state, up):
        env = {**clean_env(r.home), "DKMT_STATE_DIR": str(r.home), "DKMT_DEVICES_JSON": "[]", "DKMT_TUNNELS_JSON": "{}"}
        (r.home / "dkmt-host-state.json").write_text(json.dumps(state), encoding="utf-8")
        p = run_within(100, [router, "--no-daemon", "doctor", "--json"], env=env, stderr=subprocess.DEVNULL)
        doctor_says(p.returncode, p.stdout, up)

    def doctor_sees_the_host():
        with Rig() as r:
            for secret, up in (r.old["localSecret"], True), (r.old["localSecret"] + " ", False), ("x" * 40, False):
                ask_doctor(r, {**r.old, "localSecret": secret}, up)

    def one_life(command, value):
        """From a cold start to the stop: every command, the host and doctor use the secret as stored, or a new one if there is none."""
        with Rig() as r:
            r.run("stop")
            state = json.loads(r.state.read_text(encoding="utf-8"))
            r.state.write_text(json.dumps({**state, "localSecret": value}), encoding="utf-8")
            r.start() if command == "start" else r.run("refresh-token", "--dc-entry", str(r.dc))
            now = json.loads(r.state.read_text(encoding="utf-8"))
            (r.home / "second").write_text(json.dumps(now), encoding="utf-8")
            kept = now["localSecret"] == value if value.strip() else re.fullmatch("[0-9a-f]{64}", now["localSecret"])
            assert kept and json.loads(r.run("status"))["McpReady"] is True
            ask_doctor(r, now, True)
            r.run("stop")
            assert r.children_gone(), "the host did not take the secret of the stop"

    def tunnel_survives_a_refused_switch():
        with Rig("PID: 7, Blocked: false, Runtime: 1s") as r:
            exe = r.home / f"devtunnel{EXE}"
            shutil.copy(shutil.which("ping" if WINDOWS else "sh"), exe)  # not sleep: one coreutils binary goes by its name
            tunnel = subprocess.Popen([str(exe), *(["-n", "60", "127.0.0.1"] if WINDOWS else ["-c", "read x"])],
                                      stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
            try:
                r.state.write_text(json.dumps({**r.old, "transportMode": "devtunnel", "tunnelPid": tunnel.pid}), encoding="utf-8")
                r.start(rc=1)
                time.sleep(0.2)
                assert tunnel.poll() is None, "the tunnel was ended although the host stays"
            finally:
                tunnel.kill()
                tunnel.wait()

    def force_stops_at_once():
        with Rig("PID: 7, Blocked: false, Runtime: 1s") as r:
            r.running(text="x", hang=True)
            t0 = time.monotonic()
            r.run("stop", "--force")
            assert time.monotonic() - t0 < 25 and r.children_gone()  # waiting for the command takes 30 s

    def only_one_drain_and_reading_is_refused():
        with Rig("SLOW") as r:
            held, hold = r.home / "held", r.home / "dc.js.hold"
            held.write_text("")
            hold.write_text("")
            command = r.running(text="x", until_gone=str(held))

            def shut_down():
                """With `hold`, the host gives up asking for its sessions after 5 s, and opens again."""
                late = "Cannot tell whether terminal sessions are open", "Commands still running"
                while (answer := r.post("/shutdown"))[0] == 409 and answer[1]["error"] in late:
                    pass
                return answer
            done = in_background(shut_down)
            wait_until(lambda: "DKMT_REFUSED DRAINING" in r.call("echo", text="x"), "the host still takes commands")
            status, body = r.post("/shutdown")
            assert (status, body["error"]) == (409, "Already draining"), body
            assert "DKMT_REFUSED" not in r.call("read_process_output", pid=1), "output cannot be read while a command ends"
            held.unlink()
            assert command() == "x"
            wait_until(lambda: "DKMT_REFUSED DRAINING" in r.call("read_process_output", pid=1), "reading is not refused")
            hold.unlink()
            answer = done()
            assert answer and answer[0] == 200, answer

    def answers_outlive_the_host():
        # Windows drops what a client has not read yet when the process ends with the connection open.
        with Rig() as r:
            def ask(route, body=b""):
                s = socket.create_connection(("127.0.0.1", r.old["port"]), 30)
                s.sendall((f"POST {route} HTTP/1.1\r\nHost: localhost\r\nX-DKMT-Secret: {r.old['localSecret']}\r\n"
                           f"Content-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n").encode() + body)
                return s
            def rpc(method, **params):
                return ask("/mcp", json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode())
            big, held = "x" * 1000000, r.home / "held"
            held.write_text("")
            r.running(text="x", until_gone=str(held))  # the host cannot end before the last request came
            read_late = [(rpc("ping"), b'"result":{}'),
                         (rpc("tools/call", name="echo", arguments={"text": big}), big.encode())]
            wait_until(lambda: big in (r.home / "dc.js.log").read_text(encoding="utf-8"), "the command has not arrived")
            with socket.create_connection(("127.0.0.1", r.old["port"]), 30):  # delays the end of the host
                read_late.append((ask("/shutdown", bytes(200000)), b'"exiting":true'))
                wait_until(lambda: "DKMT_REFUSED DRAINING" in r.call("echo", text="x"), "the host still takes commands")
                read_late.append((rpc("tools/call", name="echo", arguments={}), b"DKMT_REFUSED DRAINING"))
                held.unlink()
                wait_until(lambda: not alive(r.old["mcpPid"]), "the host has not ended")
            for s, want in read_late:
                with s, s.makefile("rb") as f:
                    text = f.read()
                assert want in text, text[:600]

    def late_command_reopens_the_gate():
        with Rig() as r:
            held = r.home / "held"
            held.write_text("")
            answer = r.running(text="x", until_gone=str(held))
            status, body = r.post("/shutdown")
            assert status == 409 and body["running"] == ["echo"] and r.works(), body
            held.unlink()
            assert answer() == "x"

    def shutdown_needs_the_secret():
        with Rig() as r:
            for bad in ("", "w" * 40):
                assert r.post("/shutdown", secret=bad)[0] in (401, 403) and r.works()
        home = Path(tempfile.mkdtemp(dir=tmp))
        (home / "dc.js").write_text(fake_dc, encoding="utf-8")
        port = closed_port()
        p = subprocess.Popen([hostd, "bridge", "--allow-no-secret", "--port", str(port), "--dc-entry", str(home / "dc.js")],
                             env=clean_env(home), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            r = Rig()
            r.old = {"port": port, "localSecret": ""}
            got = []

            def answered():
                try:
                    got.append(r.post("/shutdown")[0])
                except OSError:
                    assert p.poll() is None, "the bridge has ended"
                return got
            wait_until(answered, "the bridge does not answer")
            assert got == [403] and p.poll() is None
        finally:
            p.kill()
            p.wait()

    cases = {f.__name__: f for f in (
        doctor_sees_the_host, tunnel_survives_a_refused_switch, force_stops_at_once, only_one_drain_and_reading_is_refused,
        answers_outlive_the_host, late_command_reopens_the_gate, shutdown_needs_the_secret)}
    for name, replace in (("stop", False), ("start", True)):
        cases[f"waits_for_the_command:{name}"] = partial(waits_for_the_command, replace)
        cases[f"open_terminal_keeps_the_host:{name}"] = partial(open_terminal_keeps_the_host, replace)
    if WINDOWS:
        def hidden_console():
            with Rig() as r:
                has_a_hidden_console(r.old["mcpPid"])
        cases["hidden_console"] = hidden_console
    named = PC_HEADER.encode() + b": " + PC.encode() + b"\r\n"
    cases["unsure_means_no:old_host"] = partial(
        unsure_means_no, b"HTTP/1.1 404 Not Found\r\n" + named + b"Content-Length: 2\r\n\r\n{}")
    cases["unsure_means_no:no_answer"] = partial(unsure_means_no, b"")
    cases.update({f"unusable_secret:{n}": partial(unusable_secret, s) for n, (s, usable) in STORED.items() if not usable})
    lives = {**{n: s for n, (s, usable) in STORED.items() if usable}, "empty": "", "blank": " \t"}
    cases.update({f"one_life:{c}:{n}": partial(one_life, c, s) for c in ("start", "refresh-token") for n, s in lives.items()})
    return {f"hostd:{n}": f for n, f in cases.items()}


def launcher_cases(tmp: Path):
    """`dkmt` and `dkmt.cmd` in a new home, with a cargo that must never run."""
    router = f"dkmt-router{EXE}"

    def setup(change=lambda skill: None):
        root = Path(tempfile.mkdtemp(dir=tmp)) / "có dấu & cách"
        home, skill, trap = root / "home", root / "skill", root / "trap"
        for d in (home, skill / "scripts", skill / "references", trap):
            d.mkdir(parents=True)
        shutil.copytree(SKILL / "bin", skill / "bin")
        for f in ("dkmt", "dkmt.cmd"):
            shutil.copy(HERE / f, skill / "scripts" / f)
        (skill / "scripts" / "dc-router.py").write_text(
            "import os, sys; print('PY', *sys.argv[1:], *({'STAGE', 'DIR', 'EXE', 'ID', 'HOMEBIN'} & set(os.environ)),"
            " *{os.environ['TMPDIR']} - {'keep'})", encoding="utf-8")
        (skill / "references" / "devices.json").write_text('[{"alias": "FROM-SKILL", "name": "X-PC", "deviceId": "d"}]', encoding="utf-8")
        cargo = trap / ("cargo.cmd" if WINDOWS else "cargo")
        cargo.write_text("@echo x>\"%~dp0ran\"\n" if WINDOWS else '#!/bin/sh\ntouch "$(dirname "$0")/ran"\n', encoding="utf-8")
        cargo.chmod(0o755)
        change(skill)
        env = clean_env(home)
        env.update(PATH=f"{trap}{os.pathsep}{env['PATH']}", TMPDIR="keep")

        def go(*args, rc=0, **more):
            cmd = ["cmd", "/d", "/c", "call", str(skill / "scripts" / "dkmt.cmd")] if WINDOWS else [str(skill / "scripts" / "dkmt")]
            p = subprocess.run([*cmd, *args], env={**env, **more}, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=60)
            assert p.returncode == rc, f"dkmt {args}: exit code {p.returncode}, expected {rc}: {p.stdout}{p.stderr}"
            assert not (trap / "ran").exists(), "dkmt started a build"
            return p.stdout.strip(), p.stderr
        return go, home / ".dkmt" / "bin", skill

    build = re.search(r"^# build (src-[0-9a-f]{12})$", (SKILL / "bin/SHA256SUMS").read_text(encoding="utf-8"), re.M).group(1)

    def first_command_runs_rust():
        go, installed, _ = setup()
        out, err = go("list_devices", "--json")
        assert '"FROM-SKILL"' in out and not err, (out, err)
        assert build in go("--version")[0] and [d.name for d in installed.iterdir()] == [build]

    def first_commands_at_the_same_time():
        go, installed, _ = setup()
        with ThreadPoolExecutor(4) as pool:
            for out, err in pool.map(lambda _: go("--version"), range(4)):
                assert build in out and not err, (out, err)
        assert [d.name for d in installed.iterdir()] == [build]

    def damaged(change, **env):
        go, installed, _ = setup(change)
        out, err = go("list_devices", "--json", **env)
        assert out == "PY list_devices --json" and err.startswith("dkmt: ") and err.count("\n") == 1, (out, err)
        assert not installed.exists() or not list(installed.iterdir()), "a rejected copy was left behind"

    def flip_a_byte(skill):
        f = skill / "bin" / BIN.name / router
        data = bytearray(f.read_bytes())
        data[-1] ^= 1
        f.write_bytes(data)

    def edit_sums(old, new):
        def change(skill):
            f = skill / "bin" / "SHA256SUMS"
            f.write_text(re.sub(old, new, f.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8", newline="\n")
        return change

    def cannot_run(skill):
        f = skill / "bin" / BIN.name / router
        f.write_bytes(b"not a program")
        edit_sums(rf"^\w+(?=  {BIN.name}/{re.escape(router)}$)", hashlib.sha256(f.read_bytes()).hexdigest())(skill)

    def other_machine(skill):
        if not WINDOWS:
            (skill.parent / "trap" / "uname").write_text("#!/bin/sh\necho Linux aarch64\n", encoding="utf-8")
            (skill.parent / "trap" / "uname").chmod(0o755)

    def failed_command_is_not_repeated():
        go, _, _ = setup()
        out, err = go("call", "x", "--device", "nobody", rc=2)
        assert "PY" not in out and "dc-router" not in err, (out, err)

    def host_command():
        go, _, _ = setup()
        if WINDOWS:
            assert go("host", "--version")[0].startswith("dkmt-hostd ")
        else:
            assert "no prebuilt dkmt-hostd" in go("host", "status", rc=1)[1]
        go, _, _ = setup(edit_sums("^# build.*$", ""))
        out, err = go("host", "status", rc=1)
        assert "PY" not in out and err.startswith("dkmt: "), (out, err)

    def own_build_on_request():
        go, installed, skill = setup()
        own = skill / "scripts" if WINDOWS else installed
        own.mkdir(parents=True, exist_ok=True)
        shutil.copy(BIN / router, own / router)
        flip_a_byte(skill)
        assert build in go("--version", DKMT_FROM_SOURCE="1")[0]
        if WINDOWS:
            shutil.copy(os.environ["COMSPEC"], own / router)
            lines = go("/d", "/c", "set", DKMT_FROM_SOURCE="1")[0].splitlines()
            names = {line.split("=")[0] for line in lines}
            assert "DKMT_SKILL_DIR" in names and "TMPDIR=keep" in lines and not names & {"STAGE", "DIR", "EXE", "ID", "HOMEBIN"}, names

    cases = {f.__name__: f for f in (first_command_runs_rust, first_commands_at_the_same_time,
                                     failed_command_is_not_repeated, host_command, own_build_on_request)}
    for name, change in {
        "byte": flip_a_byte, "cannot_run": cannot_run, "no_build_line": edit_sums("^# build.*$", ""),
        "wrong_hash": edit_sums(r"^\w{4}(?=\w+  )", "0000"), "no_hash": edit_sums(r"^\w+  .*$", ""),
        "no_sums": lambda skill: (skill / "bin" / "SHA256SUMS").unlink(),
    }.items():
        cases[f"damaged:{name}"] = partial(damaged, change)
    for bad in ("", "..", "bad-id", "-src" + build[4:], "src-0123-56789ab", "src-0123 56789ab", 'src-0123456789a"',
                'src-0123456789ab"&echo x&"', build + "0", build[:-1], build[:-1] + "g", "src-;" + build[5:], build + " x"):
        cases[f"damaged:build:{bad}"] = partial(damaged, edit_sums("^# build.*$", f"# build {bad}"))
    cases["other_machine"] = partial(damaged, other_machine, PROCESSOR_ARCHITECTURE="ARM64")
    return {f"launcher:{n}": f for n, f in cases.items()}


GOOD_KEYS = {"hex": "0f1e2d3c4b5a69788796a5b4c3d2e1f0", "words": "correct horse battery staple umbrella", "ten_letters": "abcdefghij" + "aabbccddeeffgghhiijjab"}
BAD_KEYS = {"31": GOOD_KEYS["hex"][1:], "one_letter": "a" * 64, "repeated": "0f1e2d3c4b5a6978" * 2, "three_times": "abcdefghijkl" * 3, "nine_letters": "abcdefghi" + "aabbccddeeffgghhiiabcab"}
SEEN = 5  # the revision this computer has used


def cloud_cases(routers, mcp, tmp: Path):
    """The encrypted bundle: an old copy is never taken for the current one, and a weak key publishes nothing."""
    load = importlib.util.spec_from_file_location("dkmt_creds_for_tests", HERE / "dkmt-cloud-creds.py")
    creds_module = importlib.util.module_from_spec(load); load.loader.exec_module(creds_module)
    dc, key, devs, creds, no_flt = creds_module.dc, GOOD_KEYS["hex"], {"version": 2, "devices": [{"alias": "ME", "name": "FAR-PC"}]}, [sys.executable, "-B", str(HERE / "dkmt-cloud-creds.py")], lambda s: (_ for _ in ()).throw(ValueError(s))
    strict_rev = lambda b: r if isinstance(d := json.loads(b.decode("utf-8"), parse_float=no_flt), dict) and type(r := d.get("rev")) is int and 1 <= r <= (1 << 64) - 1 else None
    class Pc:
        def __init__(self, relay, rev, seen, tunnels=True):
            self.home = Path(tempfile.mkdtemp(dir=tmp)); self.dir = self.home / ".dkmt"; self.dir.mkdir(); self.state, self.tunnels, self.enc = self.dir / "dkmt-cloud-state.json", self.dir / "dkmt-devtunnels.json", self.home / "b.enc"
            self.doc = lambda token, e={"name": "FAR-PC", "url": f"http://127.0.0.1:{relay.port}", "localSecret": "r" * 40}: {"devices": {"ME": {**e, "token": token}}}
            if tunnels: self.tunnels.write_text(json.dumps(self.doc("relay-token")), encoding="utf-8")
            if seen is not None: self.state.write_bytes(seen) if isinstance(seen, bytes) else self.state.write_text(seen if isinstance(seen, str) else json.dumps({"rev": seen}), encoding="utf-8")
            self.bundle = lambda r, k=key, tk="new-token": dc.gwsc1_encrypt(json.dumps({"schema": 1, "rev": r, "updatedAt": "x", "devices": devs, "tunnels": self.doc(tk)}).encode(), k); self.enc.write_bytes(self.bundle(rev))
            self.env = {k: v for k, v in {**clean_env(self.home), "DKMT_MASTER_KEY": key, "DKMT_CREDS_FILE": str(self.enc)}.items() if k != "DKMT_DISABLE_CLOUD_CREDS"}; self.before = self.files()
        def files(self): return {p.relative_to(self.dir).as_posix(): ("dir", b"") if p.is_dir() else ("file", p.read_bytes()) for p in sorted(self.dir.rglob("*"))} if self.dir.exists() else {}
        def run(self, cmd, stdin="", secret=key, **env):
            p = subprocess.run(cmd, env={**self.env, **env}, input=stdin, capture_output=True, text=True, encoding="utf-8", timeout=60)
            assert not any(c in p.stdout + p.stderr for c in (*CREDENTIALS, *([secret] if secret else []))), "a credential was printed"; return p.returncode, p.stdout, p.stderr
        def took(self, rev, want_dev=False, tok="new-token"):
            now, want = self.files(), {"dkmt-cloud-state.json", "dkmt-devtunnels.json"} | ({"devices.json"} if want_dev else set())
            if set(now) != want or strict_rev(now["dkmt-cloud-state.json"][1]) != rev: return False
            try: td = json.loads(now["dkmt-devtunnels.json"][1].decode("utf-8"))
            except ValueError: return False
            me = td.get("devices", {}).get("ME") if isinstance(td, dict) and isinstance(td.get("devices"), dict) else None
            return isinstance(me, dict) and me.get("name") == "FAR-PC" and me.get("token") == tok and (not want_dev or json.loads(now["devices.json"][1].decode("utf-8")) == devs)
    def check_proto(kind, rc, out, err, want_rc, *need, forbid=()):
        if kind == "cli": txt = out + err; assert rc == want_rc and txt.strip(), (rc, txt)
        else:
            hit = [m for ln in out.splitlines() if ln.strip() and isinstance(m := json.loads(ln), dict) and m.get("jsonrpc") == "2.0" and m.get("id") == 7]
            assert rc == 0 and len(hit) == 1 and (("error" in (m := hit[0])) ^ ("result" in m)), (rc, want_rc, out, err)
            if "error" in m: assert isinstance(m["error"], dict), m; is_err, txt = True, json.dumps(m["error"])
            else: assert isinstance(m["result"], dict), m; is_err = m["result"].get("isError") is True; txt = "\n".join(c.get("text", "") for c in m["result"].get("content", []) if isinstance(c, dict))
            assert is_err == (want_rc != 0) and txt.strip(), (want_rc, m)
        assert all(re.search(rf"{re.escape(s)}(?!\d)", txt) if s[:9] == "revision " else s in txt for s in need) and all(f not in txt for f in forbid), (txt, need, forbid)
    def call(cmd, kind, rev, seen, tunnels):
        with closing(Host("expired", pc="FAR-PC")) as relay:
            pc, old = Pc(relay, rev, seen, tunnels), rev < (seen or 0); rc, out, err = pc.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else "")
            sent = [q for q in relay.asked if q.get("x-tunnel-authorization") == "tunnel new-token"]
            assert (relay.ran, bool(sent)) == (([], False) if old else (["start_process"], True)) and (pc.files() == pc.before if old else pc.took(rev, want_dev=not tunnels)), (pc.files(), out, err)
            check_proto(kind, rc, out, err, 0 if not old else (20 if tunnels else 2), *((f"revision {rev}", f"revision {seen}", "--allow-older") if (old and not tunnels) else ()), forbid=("--allow-older",) if (old and tunnels) else ())
    def odd_state(cmd, kind, text, rev, old):
        with closing(Host("expired", pc="FAR-PC")) as relay:
            pc = Pc(relay, rev, text); check_proto(kind, *pc.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else ""), 20 if old else 0, forbid=("--allow-older",) if old else ())
            assert (relay.ran, any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked)) == (([], False) if old else (["start_process"], True)) and (pc.files() == pc.before if old else pc.took(rev))
    def from_variable(cmd, kind):
        with closing(Host("expired", pc="FAR-PC")) as relay:
            pc = Pc(relay, SEEN, None); config = pc.tunnels.read_text(encoding="utf-8"); shutil.rmtree(pc.dir)
            for rev, ran, want_rc in ((SEEN, 1, 0), (SEEN - 1, 1, 20), (SEEN, 2, 0)):
                pc.enc.write_bytes(pc.bundle(rev)); snap, a0 = pc.files(), len(relay.asked)
                check_proto(kind, *pc.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else "", DKMT_TUNNELS_JSON=config), want_rc, forbid=("--allow-older",) if want_rc else ())
                now, sent = pc.files(), any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked[a0:])
                assert len(relay.ran) == ran and sent == (want_rc == 0) and set(now) == {"dkmt-cloud-state.json"} and strict_rev(now["dkmt-cloud-state.json"][1]) == SEEN and (want_rc == 0 or now == snap)
    def pull(rev, seen, *more):
        with closing(Host()) as relay:
            pc, old = Pc(relay, rev, seen), rev < (seen or 0) and not more; rc, out, err = pc.run([*creds, "pull", "--enc-file", str(pc.enc), *more]); txt = out + err
            assert rc == (2 if old else 0) and ("--allow-older" in txt) == old and (not old or (bool(re.search(rf"revision {rev}(?!\d)", txt)) and bool(re.search(rf"revision {seen}(?!\d)", txt)))) and (pc.files() == pc.before if old else pc.took(rev, want_dev=True)), (rc, txt, pc.files())
            if more: assert (r2 := pc.run([*creds, "pull", "--enc-file", str(pc.enc)]))[0] == 0 and json.loads(r2[1])["rev"] == rev and pc.took(rev, want_dev=True)
    def push(value, good):
        with closing(Host()) as relay:
            pc = Pc(relay, 1, SEEN); rc, out, err = pc.run([*creds, "push", "--out-enc", str(pc.home / "new.enc")], secret=value, DKMT_MASTER_KEY=value); txt = out + err
            assert rc == (0 if good else 2) and (pc.home / "new.enc").exists() == good and pc.files() == pc.before and (good or ("DKMT_MASTER_KEY" in txt and "secrets.token_hex(32)" in txt)), (rc, txt)
    def second_host():
        with closing(Host()) as relay:
            first, second, caller, ahead, lim = Pc(relay, 1, 40), Pc(relay, 1, None), Pc(relay, 1, None), Pc(relay, 1, 2 ** 40), Pc(relay, 1, (1 << 64) - 1)
            for pc, clk, want_r, tk in ((first, 2_000_000_000, 2_000_000_000, "tok-h1"), (second, 2_000_000_000, 2_000_000_000, "tok-h2a"), (second, 2_000_000_005, 2_000_000_005, "tok-h2b")):
                pc.tunnels.write_text(json.dumps(pc.doc(tk)), encoding="utf-8")
                code = f"import importlib.util;from unittest import mock;s=importlib.util.spec_from_file_location('c',{str(HERE/'dkmt-cloud-creds.py')!r});m=importlib.util.module_from_spec(s);s.loader.exec_module(m)\nwith mock.patch.object(m.time,'time',lambda:{clk}.0):raise SystemExit(m.main(['push','--out-enc',{str(pc.home/'new.enc')!r}]))"
                assert pc.run([sys.executable, "-B", "-c", code])[0] == 0 and json.loads(dc.gwsc1_decrypt((pc.home / "new.enc").read_bytes(), key))["rev"] == want_r and caller.run([*creds, "pull", "--enc-file", str(pc.home / "new.enc")])[0] == 0 and caller.took(want_r, want_dev=False, tok=tk)
            assert ahead.run([*creds, "push", "--out-enc", str(ahead.home / "new.enc")])[0] == 0 and json.loads(dc.gwsc1_decrypt((ahead.home / "new.enc").read_bytes(), key))["rev"] == 2 ** 40 + 1 and lim.run([*creds, "push", "--out-enc", str(lim.home / "lim.enc")])[0] == 2 and not (lim.home / "lim.enc").exists()
    def push_beside(rev, taken):
        jwt = lambda exp: "h." + base64.urlsafe_b64encode(json.dumps({"exp": exp}).encode()).decode().rstrip("=") + ".s"
        with closing(Host()) as relay:
            pc = Pc(relay, rev, SEEN); cfg = json.loads(pc.tunnels.read_text(encoding="utf-8")); cfg["devices"]["ME"]["token"] = jwt(1); pc.tunnels.write_text(json.dumps(cfg), encoding="utf-8"); cfg["devices"]["ME"]["token"] = jwt(2)
            (pc.home / "there.enc").write_bytes(dc.gwsc1_encrypt(json.dumps({"schema": 1, "rev": rev, "tunnels": cfg}).encode(), key))
            probe = f"import argparse,importlib.util,json,pathlib;from unittest import mock\ns=importlib.util.spec_from_file_location('c',{str(HERE/'dkmt-cloud-creds.py')!r});m=importlib.util.module_from_spec(s);s.loader.exec_module(m);b=pathlib.Path({str(pc.home/'there.enc')!r}).read_bytes()\nwith mock.patch.object(m.dc,'fetch_cloud_bundle_bytes',lambda _:b),mock.patch.object(m.time,'time',lambda:1.0):doc=m.build_bundle(argparse.Namespace(host_state={str(pc.home/'none')!r}),{key!r},'x'*25)[0]\nprint(json.dumps([doc['tunnels']['devices']['ME']['token'],doc['rev']]))"
            rc, out, err = pc.run([sys.executable, "-B", "-c", probe]); assert rc == 0 and json.loads(out) == [jwt(2) if taken else jwt(1), max(1, max(SEEN, rev) + 1)], (out, err)
    def push_modes_and_compat():
        with closing(Host("expired", pc="FAR-PC")) as relay:
            pc = Pc(relay, SEEN + 1, SEEN)
            probe = (f"import argparse,importlib.util,json,os,pathlib;from unittest import mock\ns=importlib.util.spec_from_file_location('c',{str(HERE/'dkmt-cloud-creds.py')!r});m=importlib.util.module_from_spec(s);s.loader.exec_module(m);calls=[]\n"
                     f"for bad in {list(BAD_KEYS.values())!r}:\n for av in (['push','--init'],['push','--out-enc',{str(pc.home/'bad.enc')!r}]):\n  with mock.patch.object(m.dc,'master_key',lambda b=bad:b),mock.patch.object(m,'build_bundle',side_effect=lambda *a:calls.append('b')),mock.patch.object(m,'upload',side_effect=lambda *a:calls.append('u')):assert m.main(av)==2\n"
                     f"assert calls==[] and not pathlib.Path({str(pc.home/'bad.enc')!r}).exists();ups=[];clk=[50.0];dec=lambda b:json.loads(m.dc.gwsc1_decrypt(b,{key!r}))['rev'];s5=m.state_path().read_bytes()\n"
                     f"with mock.patch.object(m,'published_bundle',lambda *a:None),mock.patch.object(m.dc,'read_cloud_pointer',lambda:{{}}),mock.patch.object(m.time,'time',lambda:clk[0]),mock.patch.object(m,'upload',side_effect=lambda a,f,b:(ups.append((f or 'newid123456',dec(b))),f or 'newid123456')[1]):\n assert m.main(['push'])==2 and ups==[] and m.state_path().read_bytes()==s5 and not m.sync_path().exists()\n o1,o2,o3=(pathlib.Path(x) for x in ({str(pc.home/'o1.enc')!r},{str(pc.home/'o2.enc')!r},{str(pc.home/'o3.enc')!r}));assert m.main(['push','--out-enc',str(o1)])==0 and ups==[] and m.dc._used_cloud_rev()=={SEEN} and dec(o1.read_bytes())==50\n"
                     " for r,av,oe in ((51,['push','--init'],None),(52,['push'],None),(53,['push','--file-id','fid1234567890'],None),(54,['push','--init','--file-id','fid1234567890'],None),(55,['push','--out-enc',str(o2),'--init'],o2),(56,['push','--out-enc',str(o3),'--file-id','fid1234567890'],o3)):\n  clk[0]=float(r);n0=len(ups);assert m.main(av)==0 and len(ups)==n0+1 and ups[-1][1]==r and m.dc._used_cloud_rev()==r and (oe is None or dec(oe.read_bytes())==r)\n"
                     "for av in (['push','--file-id','fid1234567890'],['push','--init']):\n with mock.patch.object(m,'published_bundle',lambda *a:None),mock.patch.object(m,'upload',side_effect=m.UploadError('boom')):assert m.main(av)==10 and m.dc._used_cloud_rev()==56\n"
                     "m.dc.write_private_json(m.state_path(),{'rev':999});orig=m.dc._used_cloud_rev;n=[0];sent=[]\nwith mock.patch.object(m,'published_bundle',lambda *a:None),mock.patch.object(m.time,'time',lambda:60.0),mock.patch.object(m,'upload',lambda a,f,b:(sent.append(dec(b)),'fid1234567890')[1]),mock.patch.object(m.dc,'_used_cloud_rev',lambda d=None:59 if (n.__setitem__(0,n[0]+1) or n[0]==1) else orig(d)):assert m.main(['push','--file-id','fid1234567890'])==0 and sent==[60] and orig()==999\n"
                     f"for kind in ('busy','lost','isdir','sync_isdir','ptr_isdir','git','upload_git'):\n fh=pathlib.Path({str(pc.home)!r})/f'pf-{{kind}}';cd=fh/'.dkmt';sk=fh/'sk';(sk/'references').mkdir(parents=True);cd.mkdir(parents=True);(cd/'dkmt-devtunnels.json').write_bytes(pathlib.Path({str(pc.tunnels)!r}).read_bytes());sp=cd/'dkmt-cloud-state.json';sp.write_bytes(s5)\n if kind=='isdir':sp.unlink();(sp/'keep').mkdir(parents=True)\n if kind=='sync_isdir':(cd/'dkmt-cloud-sync.json'/'keep').mkdir(parents=True)\n if kind=='ptr_isdir':(sk/'references'/'cloud-bundle.json'/'keep').mkdir(parents=True)\n if kind in ('git','upload_git'):(fh/'.git').mkdir()\n snap={{p.relative_to(cd).as_posix():('d',b'') if p.is_dir() else ('f',p.read_bytes()) for p in sorted(cd.rglob('*'))}}\n"
                     " if kind=='busy':(cd/'dkmt-cloud-state.json.lock').write_text('held',encoding='ascii')\n u=[];gc=[];ol=m.dc._owns_lock;patch_ol=mock.patch.object(m.dc,'_owns_lock',lambda p,c:False if kind=='lost' and 'cloud-state' in str(p) else ol(p,c))\n with mock.patch.dict(os.environ,{'DKMT_CONFIG_DIR':str(cd)}),mock.patch.object(m.dc,'SKILL_DIR',sk),mock.patch.object(m,'published_bundle',lambda *a:None),mock.patch.object(m.time,'time',lambda:99.0),mock.patch.object(m,'gws',lambda r,a,**k:(gc.append((r,a)),{'id':'fid1234567890abcd'})[1]),mock.patch.object(m,'upload',m.upload if kind=='upload_git' else (lambda a,f,b:(u.append(1),'fid1234567890')[1])),patch_ol:rc=(0 if m.upload(argparse.Namespace(via='gws',folder_id='',init=True),'',b'x')=='fid1234567890abcd' else 9) if kind=='upload_git' else m.main(['push','--init','--write-pointer'])\n"
                     " (cd/'dkmt-cloud-state.json.lock').unlink(missing_ok=True);now={p.relative_to(cd).as_posix():('d',b'') if p.is_dir() else ('f',p.read_bytes()) for p in sorted(cd.rglob('*'))};assert (rc==0 and gc==[('files','create'),('permissions','create')] if kind=='upload_git' else (rc==2 and u==([] if kind=='git' else [1]))) and now==snap and not (sk/'references/cloud-bundle.json').is_file(),(kind,rc,u,gc,now)")
            rc, out, err = pc.run([sys.executable, "-B", "-c", probe]); assert rc == 0, (out, err)
            k31, p31 = BAD_KEYS["31"], Pc(relay, SEEN, None); p31.enc.write_bytes(p31.bundle(SEEN, k31)); assert p31.run([*creds, "pull", "--enc-file", str(p31.enc)], secret=k31, DKMT_MASTER_KEY=k31)[0] == 0 and p31.took(SEEN, want_dev=True)
            for cmd, kind in all_routers.values():
                pr = Pc(relay, SEEN + 1, SEEN); pr.enc.write_bytes(pr.bundle(SEEN + 1, k31)); n0, a0 = len(relay.ran), len(relay.asked)
                check_proto(kind, *pr.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else "", secret=k31, DKMT_MASTER_KEY=k31), 0)
                assert relay.ran[n0:] == ["start_process"] and any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked[a0:]) and pr.took(SEEN + 1)
    def pull_faults():
        with closing(Host()) as relay:
            for rev, more in ((SEEN + 1, ()), (SEEN - 1, ("--allow-older",))):
                pb = Pc(relay, rev, SEEN); pb.state.unlink(); (pb.state / "keep").mkdir(parents=True); sb = pb.files(); assert pb.run([*creds, "pull", "--enc-file", str(pb.enc), *more])[0] == 2 and pb.files() == sb
                pl = Pc(relay, rev, SEEN); tl = pl.tunnels.with_name(pl.tunnels.name + ".lock"); tl.write_text("held", encoding="ascii"); sl = pl.files()
                rc = pl.run([*creds, "pull", "--enc-file", str(pl.enc), *more])[0]; tl.unlink(missing_ok=True); assert rc == 2 and pl.files() == {k: v for k, v in sl.items() if not k.endswith(".lock")}
                pg = Pc(relay, rev, SEEN); (pg.home / ".git").mkdir(); sg = pg.files(); assert pg.run([*creds, "pull", "--enc-file", str(pg.enc), *more])[0] == 2 and pg.files() == sg
    def router_faults(cmd, kind):
        with closing(Host("expired", pc="FAR-PC")) as relay:
            for tunnels in (False, True):
                p1 = Pc(relay, SEEN + 1, SEEN if tunnels else None, tunnels); p1.state.unlink(missing_ok=True); (p1.state / "keep").mkdir(parents=True); s1, n0, a0 = p1.files(), len(relay.ran), len(relay.asked)
                check_proto(kind, *p1.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else ""), 20 if tunnels else 2); assert len(relay.ran) == n0 and not any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked[a0:]) and p1.files() == s1
                p2 = Pc(relay, SEEN + 1, SEEN if tunnels else None, tunnels); tl = p2.tunnels.with_name(p2.tunnels.name + ".lock"); tl.write_text("held", encoding="ascii"); n0, a0 = len(relay.ran), len(relay.asked)
                check_proto(kind, *p2.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else ""), 20 if tunnels else 2); tl.unlink(missing_ok=True); assert len(relay.ran) == n0 and not any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked[a0:]) and p2.files() == p2.before
                pg = Pc(relay, SEEN + 1, SEEN if tunnels else None, tunnels); (pg.home / ".git").mkdir(); sg, n0, a0 = pg.files(), len(relay.ran), len(relay.asked)
                check_proto(kind, *pg.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else ""), 20 if tunnels else 2); assert len(relay.ran) == n0 and not any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked[a0:]) and pg.files() == sg
    def lock_loss_and_uncommitted():
        with closing(Host()) as relay:
            pc = Pc(relay, SEEN + 1, SEEN); p5, p4 = pc.home / "b5.enc", pc.home / "b4.enc"; p5.write_bytes(pc.bundle(SEEN)); p4.write_bytes(pc.bundle(SEEN - 1))
            py = (f"import importlib.util,os,pathlib,shutil;from unittest import mock\ns=importlib.util.spec_from_file_location('c',{str(HERE/'dkmt-cloud-creds.py')!r});m=importlib.util.module_from_spec(s);s.loader.exec_module(m);dc=m.dc;ol=dc._owns_lock;sp=pathlib.Path({str(pc.state)!r});s0=sp.read_bytes();sp.write_bytes(b'{{\"rev\":true}}');assert dc._used_cloud_rev() is None;sp.write_bytes(s0)\n"
                  f"once=lambda:(n:=[0],lambda p,c:(n.__setitem__(0,n[0]+1) or False) if 'cloud-state' in str(p) and n[0]==0 else ol(p,c))[1]\nwith mock.patch.object(dc,'_owns_lock',once()):assert m.main(['pull','--enc-file',{str(pc.enc)!r}])==2\n"
                  f"tun={{'alias':'ME','url':'https://abc-def-18765.asse.devtunnels.ms','token':'relay-token','_sourceFile':{str(pc.tunnels)!r}}};b6=dc.CloudBundle({SEEN+1},'x',None,{{}},{{'me':{{'token':'new-token'}}}})\nwith mock.patch.object(dc,'_mint_connect_token',lambda t:''),mock.patch.object(dc,'_bundle_with_fresh_token',lambda t:b6),mock.patch.object(dc,'_owns_lock',once()):assert dc._try_auto_refresh_tunnel_token(tun) is False and tun['token']=='relay-token'\n"
                  f"rep=os.replace;hit=[]\ndef fail_rep(a,b):\n if str(b)=={str(pc.tunnels)!r}:hit.append(dc._used_cloud_rev());raise OSError('boom')\n return rep(a,b)\nwith mock.patch.object(dc,'_mint_connect_token',lambda t:''),mock.patch.object(dc,'_bundle_with_fresh_token',lambda t:b6),mock.patch('os.replace',fail_rep):assert dc._try_auto_refresh_tunnel_token(tun) is False and hit==[{SEEN}] and tun['token']=='relay-token'\n"
                  f"od=pathlib.Path({str(pc.home)!r})/'ord/.dkmt';od.mkdir(parents=True);(od/'dkmt-cloud-state.json').write_bytes(s0);(od/'dkmt-devtunnels.json').write_bytes(pathlib.Path({str(pc.tunnels)!r}).read_bytes());seq=[]\nwith mock.patch.dict(os.environ,{{'DKMT_CONFIG_DIR':str(od)}}),mock.patch('os.replace',lambda a,b:(seq.append((pathlib.Path(b).name,dc._used_cloud_rev())),rep(a,b))[1]):\n assert m.main(['pull','--enc-file',{str(pc.enc)!r}])==0 and seq==[('devices.json',5),('dkmt-devtunnels.json',5),('dkmt-cloud-state.json',5)] and dc._used_cloud_rev()==6;seq.clear()\n assert m.main(['pull','--allow-older','--enc-file',{str(p4)!r}])==0 and seq==[('devices.json',6),('dkmt-devtunnels.json',6),('dkmt-cloud-state.json',6)] and dc._used_cloud_rev()==4\n"
                  " for init_rev in (5,None):\n  shutil.rmtree(od);od.mkdir();seq.clear()\n  if init_rev:(od/'dkmt-cloud-state.json').write_bytes(s0)\n  dc.bootstrap_from_cloud(None);assert seq==[('devices.json',init_rev),('dkmt-devtunnels.json',init_rev),('dkmt-cloud-state.json',init_rev)] and dc._used_cloud_rev()==6")
            rc, out, err = pc.run([sys.executable, "-B", "-c", py]); assert rc == 0 and pc.files() == pc.before and pc.run([*creds, "pull", "--enc-file", str(p5)])[0] == 0 and pc.took(SEEN, want_dev=True), (rc, out, err, pc.files())
            pc2 = Pc(relay, SEEN + 1, SEEN); js = (HERE / "dc-mcp-server.mjs").read_text(encoding="utf-8"); body = "".join(js[js.index(a):js.index(b)] for a, b in (("function isStale(", "/** Fresh connect token"), ("function isInsideGitRepo(", "async function fetchCloudBundleBytes("), ("/** Atomic replacement", "/** Fill an empty config")))
            mjs = (f"const fs=require('fs'),path=require('path'),crypto=require('crypto');let CONFIG_DIR={json.dumps(str(pc2.dir))};const TUNNEL_FILES=[],DEVICE_FILES=[];\n{body}\nconst sp=path.join(CONFIG_DIR,'dkmt-cloud-state.json'),s0=fs.readFileSync(sp);fs.writeFileSync(sp,'{{\"rev\":true}}');if(usedCloudRev()!==null)throw new Error('bool');fs.writeFileSync(sp,Buffer.concat([Buffer.from('{{\"rev\":5,\"x\":\"'),Buffer.from([0xff]),Buffer.from('\"}}')]));if(usedCloudRev()!==null)throw new Error('badutf8');fs.writeFileSync(sp,s0);\n"
                   f"const origOwns=ownsLock,tf={json.dumps(str(pc2.tunnels))},t0=fs.readFileSync(tf),bun={{rev:6n,updatedAt:'x',rawDevices:{json.dumps(devs)},rawTunnels:{json.dumps(pc2.doc('new-token'))}}};const badT=Buffer.concat([Buffer.from('{{\"devices\":{{\"ME\":{{\"token\":\"x\"}},\"bad\":\"'),Buffer.from([0xff]),Buffer.from('\"}}}}')]);fs.writeFileSync(tf,badT);if(commitCloudRefresh(bun,tf,'ME','new-token')||!fs.readFileSync(tf).equals(badT)||!fs.readFileSync(sp).equals(s0))throw new Error('badsrc');fs.writeFileSync(tf,t0);let k=0;ownsLock=(f,c)=>String(f).includes('cloud-state')&&k++===0?false:origOwns(f,c);let threw=false;try{{materializeCloudBundle(bun);}}catch{{threw=true;}}k=0;if(!threw||commitCloudRefresh(bun,tf,'ME','new-token'))throw new Error('lock');\n"
                   "ownsLock=origOwns;const origRen=fs.renameSync;fs.renameSync=(a,b)=>{if(String(b)===tf){if(usedCloudRev()!==5n)throw new Error('uncommitted');throw new Error('boom');}return origRen(a,b);};if(commitCloudRefresh(bun,tf,'ME','new-token'))throw new Error('ren');\n"
                   f"CONFIG_DIR={json.dumps(str(pc2.home / 'ord-mjs'))};for(const init of [5n,null]){{fs.rmSync(CONFIG_DIR,{{recursive:true,force:true}});fs.mkdirSync(CONFIG_DIR,{{recursive:true}});if(init!==null)fs.writeFileSync(path.join(CONFIG_DIR,'dkmt-cloud-state.json'),s0);const seq=[];fs.renameSync=(a,b)=>{{seq.push([path.basename(String(b)),usedCloudRev()]);return origRen(a,b);}};materializeCloudBundle(bun);if(JSON.stringify(seq.map(([n,r])=>[n,r===null?null:String(r)]))!==JSON.stringify([['devices.json',init===null?null:'5'],['dkmt-devtunnels.json',init===null?null:'5'],['dkmt-cloud-state.json',init===null?null:'5']])||usedCloudRev()!==6n)throw new Error('ord:'+seq);}}")
            r2 = pc2.run(["node", "-e", mjs]); assert r2[0] == 0 and pc2.files() == pc2.before, (r2, pc2.files())
    def commit_race(name):
        with closing(Host("expired", pc="FAR-PC")) as relay:
            hook, blob6 = [lambda: None], Pc(relay, SEEN + 1, SEEN).enc.read_bytes()
            class H(BaseHTTPRequestHandler):
                def do_GET(self): self.send_response(200); self.send_header("Content-Length", str(len(blob6))); self.end_headers(); self.wfile.write(blob6); self.wfile.flush(); hook[0]()
                def log_message(self, *_): pass
            srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{srv.server_address[1]}/b.enc"
                if name != "pull":
                    cmd, kind = all_routers[name]; pe = Pc(relay, SEEN + 1, SEEN); pe.enc.unlink(); a0, n0 = len(relay.asked), len(relay.ran); hook[0] = lambda: pe.tunnels.write_text("{}", encoding="utf-8")
                    check_proto(kind, *pe.run([*cmd, *(CALL if kind == "cli" else [])], mcp_line("start_process") if kind != "cli" else "", DKMT_CREDS_FILE="", DKMT_CREDS_URL=url), 20)
                    assert len(relay.ran) == n0 and not any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked[a0:]) and set(pe.files()) == {"dkmt-cloud-state.json", "dkmt-devtunnels.json"} and strict_rev(pe.state.read_bytes()) == SEEN and pe.tunnels.read_text() == "{}"
                fetched = threading.Event(); pr = Pc(relay, SEEN + 1, SEEN); pr.enc.unlink(); sl = pr.state.with_name(pr.state.name + ".lock"); sl.write_text("holder", encoding="ascii"); hook[0] = fetched.set; a0, n0 = len(relay.asked), len(relay.ran)
                argv, stdin = ([*creds, "pull", "--url", url], "") if name == "pull" else ([*all_routers[name][0], *(CALL if all_routers[name][1] == "cli" else [])], mcp_line("start_process") if all_routers[name][1] != "cli" else "")
                proc = subprocess.Popen(argv, env={**pr.env, "DKMT_CREDS_FILE": "", **({} if name == "pull" else {"DKMT_CREDS_URL": url})}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
                if stdin: proc.stdin.write(stdin); proc.stdin.flush()
                assert fetched.wait(15); time.sleep(0.15); assert proc.poll() is None, "exited before waiting on state lock"
                pr.state.write_text(json.dumps({"rev": SEEN + 2}), encoding="utf-8"); pr.tunnels.write_text(json.dumps(pr.doc("newer-7-tok")), encoding="utf-8"); sl.unlink(missing_ok=True); out, err = proc.communicate(timeout=45)
                if name == "pull": assert proc.returncode == 2 and "--allow-older" in (out + err) and bool(re.search(rf"revision {SEEN + 1}(?!\d)", out + err)) and bool(re.search(rf"revision {SEEN + 2}(?!\d)", out + err))
                else: check_proto(all_routers[name][1], proc.returncode, out, err, 20, forbid=("--allow-older",)); assert len(relay.ran) == n0 and not any(q.get("x-tunnel-authorization") == "tunnel new-token" for q in relay.asked[a0:])
                assert pr.took(SEEN + 2, tok="newer-7-tok")
            finally: srv.shutdown(); srv.server_close()
    b53, all_routers = 2 ** 53 + 1, {**{n: (c, "cli") for n, c in routers.items()}, **mcp}
    revs, pull_revs = (r0 := {"older": (SEEN - 1, SEEN), "same": (SEEN, SEEN), "newer": (SEEN + 1, SEEN), "first": (1, None)}), {**r0, "big53_older": (b53 - 1, b53), "big53_same": (b53, b53), "big53_newer": (b53 + 1, b53)}
    states = {"bom": ("\ufeff" + json.dumps({"rev": SEEN}), SEEN - 1, True), "bom2": ("\ufeff\ufeff" + json.dumps({"rev": SEEN}), SEEN - 1, False), "bad_utf8": (b'{"rev": 5, "x": "\xff"}', SEEN - 1, False), "big_older": (json.dumps({"rev": 2 ** 40}), 2 ** 40 - 1, True), "big_newer": (json.dumps({"rev": 2 ** 40}), 2 ** 40 + 1, False), "big53_older": (json.dumps({"rev": b53}), b53 - 1, True), "big53_same": (json.dumps({"rev": b53}), b53, False), "big53_newer": (json.dumps({"rev": b53 - 1}), b53, False), "text": (json.dumps({"rev": str(SEEN)}), SEEN - 1, False), "bool": (json.dumps({"rev": True}), 1, False), "float": ('{"rev": 5.0}', SEEN - 1, False), "exp": ('{"rev": 5e0}', SEEN - 1, False), "broken": ('{"rev": 5,', SEEN - 1, False)}
    return {**{f"{n}:cloud:{'token' if t else 'empty'}:{k}": partial(call, cmd, kind, *v, t) for n, (cmd, kind) in all_routers.items() for t in (True, False) for k, v in revs.items()}, **{f"cloud:pull:{k}": partial(pull, *v) for k, v in pull_revs.items()}, "cloud:push:second_host": second_host,
            **{f"{n}:cloud:state:{k}": partial(odd_state, *c, *v) for n, c in all_routers.items() for k, v in states.items()}, **{f"{n}:cloud:token:variable": partial(from_variable, *c) for n, c in all_routers.items()},
            **{f"cloud:push:beside:{k}": partial(push_beside, *v) for k, v in {"older": (SEEN - 1, False), "same": (SEEN, True), "newer": (SEEN + 9, True)}.items()}, "cloud:pull:allowed": partial(pull, SEEN - 1, SEEN, "--allow-older"), "cloud:push:modes_and_compat": push_modes_and_compat,
            "cloud:commit:pull_faults": pull_faults, "cloud:commit:lock_loss_and_uncommitted": lock_loss_and_uncommitted, **{f"{n}:cloud:commit:faults": partial(router_faults, *c) for n, c in all_routers.items()},
            **{f"{n}:cloud:commit:race": partial(commit_race, n) for n in ("pull", *all_routers)}, **{f"cloud:push:{k}": partial(push, v, good) for keys, good in ((GOOD_KEYS, True), (BAD_KEYS, False)) for k, v in keys.items()}}


def bin_matches_its_sums():
    sums = (SKILL / "bin/SHA256SUMS").read_text(encoding="utf-8")
    files = dict(reversed(line.split("  ")) for line in sums.splitlines() if not line.startswith("#"))
    assert set(files) == {"linux-x64/dkmt-router", "windows-x64/dkmt-router.exe", "windows-x64/dkmt-hostd.exe"}, files
    for name, sha in files.items():
        assert hashlib.sha256((SKILL / "bin" / name).read_bytes()).hexdigest() == sha, name
    if not WINDOWS:
        p = subprocess.run([str(HERE / "build-rust.sh"), "--source-sha"], capture_output=True, text=True, check=True)
        assert f"# source {p.stdout.strip()}\n" in sums, "rust/ changed: run build-release.sh"
    flow = (SKILL.parents[2] / ".github/workflows/dkmt-bin.yml").read_text(encoding="utf-8")
    for path in (".agents/skills/dieu-khien-may-tinh/**", ".claude/skills/dieu-khien-may-tinh/**",
                 ".github/workflows/dkmt-bin.yml"):
        assert flow.count(f"- '{path}'") == 2, path


RULES = (
    "thư mục hoặc worktree riêng", "đọc lại rồi gửi kèm `expected_sha256`, hoặc dùng `edit_block`",
    "PID do chính phiên mở", "Không gọi `set_config_value`", "Gặp mã `4` thì kiểm tra trạng thái",
)


def sections(text: str):
    """(heading, joined paragraphs) of a Markdown file; a `#` inside a code block is no heading."""
    out, code = [["", ""]], False
    for line in text.splitlines():
        code ^= line.startswith("```")
        if line.startswith("#") and not code:
            out.append([line, ""])
        else:
            out[-1][1] += line.strip() + " " if line.strip() else "\n"
    return out


def docs_name_one_entry_point():
    main_file, claude = SKILL / "SKILL.md", SKILL.parents[2] / ".claude/skills/dieu-khien-may-tinh/SKILL.md"
    for f in (main_file, SKILL / "references/devtunnel.md", SKILL / "references/setup.md", claude):
        text = f.read_text(encoding="utf-8")
        assert "scripts/dkmt" in text and "dkmt.cmd" in text, f"{f}: the entry points are missing"
        for heading, body in sections(text):
            assert "dc-router.py" not in body or "dự phòng" in heading.lower(), f"{f}: dc-router.py under {heading}"
            for old in ("tự biên dịch", "biên dịch ở nền", "dkmt prepare", "dkmt-router.exe", "dkmt-hostd.exe", "build.log"):
                assert old not in body, f"{f}: '{old}' under {heading}"
    shared = [b for h, b in sections(main_file.read_text(encoding="utf-8")) if "dùng chung" in h.lower()]
    for rule in RULES:
        assert len(shared) == 1 and rule in shared[0], f"SKILL.md: missing rule '{rule}'"
    assert main_file.read_text(encoding="utf-8").count("Google Drive") == 1


def exit_20_says_the_computer_may_be_off():
    for name, only in (("SKILL.md", "chắc chắn chưa thực thi trên máy đích"), ("references/devtunnel.md", "")):
        text = (SKILL / name).read_text(encoding="utf-8")
        part = " ".join(re.search(r"`20`:? `fallback_required`.*?(?=\n\n|\Z)", text, re.S)[0].split())
        assert all(s in part for s in ("host_unreachable", "máy có thể đã tắt", "kiểm tra máy trước khi thử", only)), (name, part)


WRONG_SETTING = """import runpy, sys
g = runpy.run_path(sys.argv.pop(1))['main'].__globals__
def fail(*_):
    raise g['IdentityConfigError']('Invalid setting')
g['_request_health'] = fail
sys.exit(g['main']())
"""


def a_wrong_setting_is_not_an_absent_computer(tmp):
    r = run_case([sys.executable, "-c", WRONG_SETTING, str(HERE / "dc-router.py")], tmp, rc=20, name="FAR-PC", fallback=False)
    assert "Invalid setting" in r.out and "host_unreachable" not in r.out and not r.relay.seen, " ".join(r.out.split())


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


def watchdog_runs_every_30_minutes():
    code = (HERE / "devtunnel-host.ps1").read_text(encoding="utf-8")
    task = code.split("'ensure-watchdog' {")[1].split("'remove-watchdog' {")[0]
    for once in ("'/SC', 'MINUTE', '/MO', '30'", "IntervalMin = 30"):
        assert task.count(once) == 1, once
    assert "HOURLY" not in task and "IntervalH" not in task
    text = (SKILL / "references/devtunnel.md").read_text(encoding="utf-8")
    about = [p for p in (" ".join(p.replace("\n>", "\n").split()) for p in text.split("\n\n")) if "watchdog" in p.lower()]
    assert any("ensure-watchdog" in p and "mỗi 30 phút" in p for p in about), about
    assert not [p for p in about if re.search(r"(?<!\d)(6|sáu) giờ", p)], about


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--router", default=str(BIN / f"dkmt-router{EXE}"))
    ap.add_argument("--hostd", default=str(BIN / "dkmt-hostd.exe" if WINDOWS
                                           else SKILL / "rust/dkmt-hostd/target/debug/dkmt-hostd"))
    ap.add_argument("--only")
    a = ap.parse_args()
    sys.stdout.reconfigure(errors="backslashreplace")  # a console that cannot show a reason must not end the run
    cases = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) \
            else tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        routers = {"py": [sys.executable, str(HERE / "dc-router.py")], "rust": [a.router, "--no-daemon"]}
        mcp = {"rust-mcp": ([a.router, "mcp-stdio"], "mcp-rust"),
               "node-mcp": (["node", str(HERE / "dc-mcp-server.mjs")], "mcp-node")}
        for label, cmd in routers.items():
            found = {**router_cases(cmd, tmp), **guard_cases(cmd, tmp, "cli"), **wrong_pc_cases(cmd, tmp, "cli")}
            cases.update({f"{label}:{n}": f for n, f in found.items()})
        for label, (cmd, kind) in mcp.items():
            found = {**guard_cases(cmd, tmp, kind), **wrong_pc_cases(cmd, tmp, kind)}
            cases.update({f"{label}:{n}": f for n, f in found.items()})
        for label, cmd, kind in (("py", routers["py"], "cli"), ("rust", routers["rust"], "cli"),
                                 ("daemon", [a.router], "daemon"), *((n, c, "mcp") for n, (c, _) in mcp.items())):
            cases.update({f"{label}:{n}": f for n, f in far_cases(cmd, tmp, kind).items()})
        cases["py:wrong_setting"] = partial(a_wrong_setting_is_not_an_absent_computer, tmp)
        cases["docs:loopback"] = loopback_is_described_once_and_matches_the_code
        cases["docs:exit_20"] = exit_20_says_the_computer_may_be_off
        cases["docs:one_entry_point"] = docs_name_one_entry_point
        cases["docs:watchdog"] = watchdog_runs_every_30_minutes
        cases["bin:matches_its_sums"] = bin_matches_its_sums
        cases.update(cloud_cases(routers, mcp, tmp))
        cases.update({**lock_cases(tmp), **hostd_cases(a.hostd, a.router, tmp), **proof_cases(a.hostd, tmp), **launcher_cases(tmp)})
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
