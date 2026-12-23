#!/usr/bin/env python3
"""Offline checks for the same-PC shortcut (dc-router.py and dkmt-router) and the `dkmt` launcher.

  python3 scripts/test_dkmt.py [--router PATH_TO_dkmt-router]

Every shortcut case runs against both routers with identical input, so they cannot drift apart.
Without a built Rust router the run fails: pass `--python-only` to accept that explicitly.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
PC = socket.gethostname()
SECRET = "s" * 40


class Host:
    """Fake bridge that remembers what it was asked to run.

    Like the real one it names its computer on every reply and refuses requests without the secret.
    `asked` holds the requests that carried a secret or a token, `seen` all of them.
    """

    def __init__(self, mode: str = "ok", pc: str = PC, secret: str = ""):
        self.mode, self.pc, self.seen, self.asked, self.ran = mode, pc, [], [], []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def answer(self, status: int, obj: dict):
                body = json.dumps(obj).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                if outer.mode != "foreign":
                    late = outer.mode.startswith("renamed") and self.command == "POST"
                    self.send_header("X-DKMT-Actual-Computer", "SOMEONE-ELSE" if late else outer.pc)
                self.end_headers()
                self.wfile.write(body)

            def refused(self) -> bool:
                sent = {k.lower(): v for k, v in self.headers.items()}
                outer.seen.append(sent)
                if "x-dkmt-secret" in sent or "x-tunnel-authorization" in sent:
                    outer.asked.append(sent)
                return outer.mode == "refuse" or outer.mode == "renamed-401" and self.command == "POST" or bool(secret) and sent.get("x-dkmt-secret") != secret

            def do_GET(self):
                if self.refused():
                    return self.answer(401, {})
                self.answer(200, {"ok": True, "pc": outer.pc, "mcpReady": outer.mode != "starting",
                                  "toolsCount": 25})

            def do_POST(self):
                req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.refused():
                    return self.answer(401, {})
                outer.ran.append(req["params"]["name"])
                if outer.mode == "drop":
                    self.connection.shutdown(socket.SHUT_RDWR)
                    self.close_connection = True
                    return
                self.answer(200, {"jsonrpc": "2.0", "id": req["id"],
                                  "result": {"content": [{"type": "text", "text": "hi"}]}})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def clean_env(home: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("DKMT_") and k.upper() != "TL_MASTER_KEY"}
    env.update(HOME=str(home), USERPROFILE=str(home), DKMT_DISABLE_CLOUD_CREDS="1", PYTHONUTF8="1")
    return env


def run_case(router: list[str], tmp: Path, *, local="ok", name=PC, state_pc=PC, actual=PC, dead=False,
             secret=SECRET, relay_mode="ok", relay_pc=None, env=None, command=None):
    """Return (exit code, stdout, local host, relay host)."""
    home = Path(tempfile.mkdtemp(dir=tmp))
    here, relay = Host(local, actual, SECRET), Host(relay_mode, relay_pc or name)
    try:
        port = here.port
        if dead:
            here.close()
        (home / ".dkmt").mkdir()
        (home / ".dkmt" / "dkmt-host-state.json").write_text(
            json.dumps({"pc": state_pc, "port": port, "localSecret": secret}), encoding="utf-8")
        e = clean_env(home)
        e["DKMT_TUNNELS_JSON"] = json.dumps({"devices": {"ME": {
            "name": name, "url": f"http://127.0.0.1:{relay.port}", "token": "relay-token"}}})
        e.update(env or {})
        cmd = command or ["call", "start_process", '{"command":"x"}', "--device", "ME", "--json"]
        p = subprocess.run(router + cmd, env=e, capture_output=True, text=True, encoding="utf-8", timeout=60)
        return p.returncode, p.stdout + p.stderr, here, relay
    finally:
        relay.close()
        if not dead:
            here.close()


def shortcut_cases(router: list[str], tmp: Path):
    def used_local():
        rc, out, here, relay = run_case(router, tmp)
        assert rc == 0 and json.loads(out)["transport"] == "loopback", (rc, out)
        assert here.ran == ["start_process"] and not relay.seen, (here.ran, relay.seen)
        assert len(here.asked) == 1 and "x-tunnel-authorization" not in here.asked[0], here.asked
        assert SECRET not in out

    def list_devices_local():
        rc, out, here, relay = run_case(router, tmp, command=["list_devices", "--json"])
        dev = json.loads(out)["devices"][0]
        assert rc == 0 and dev["online"] and dev["preferred_transport"] == "loopback", out
        assert here.asked and not relay.seen

    def relay_only(**kw):
        def case():
            rc, out, here, relay = run_case(router, tmp, **kw)
            assert rc == 0 and json.loads(out)["transport"] == "devtunnel", (rc, out)
            assert not here.ran and relay.ran == ["start_process"], (here.ran, relay.ran)
            assert not here.asked, "the secret went to a port that is not this PC's bridge"
        return case

    def list_devices_asks_relay_while_bridge_starts():
        rc, out, here, relay = run_case(router, tmp, local="starting", command=["list_devices", "--json"])
        dev = json.loads(out)["devices"][0]
        assert rc == 0 and dev["online"] and dev["preferred_transport"] == "devtunnel", out
        assert here.asked and relay.seen

    def refused_then_relay_once():
        rc, out, here, relay = run_case(router, tmp, local="refuse")
        assert rc == 0 and json.loads(out)["transport"] == "devtunnel", (rc, out)
        assert here.asked and not here.ran and relay.ran == ["start_process"], (here.ran, relay.ran)

    def lost_reply_is_never_repeated():
        rc, out, here, relay = run_case(router, tmp, local="drop")
        assert rc == 4 and here.ran == ["start_process"] and not relay.seen, (rc, out, relay.seen)

    def wrong_pc_stops():
        rc, out, here, relay = run_case(router, tmp, local="renamed")
        assert rc == 3 and here.ran == ["start_process"] and not relay.seen, (rc, out, relay.seen)

    def wrong_pc_refusal_stops():
        rc, out, here, relay = run_case(router, tmp, local="renamed-401")
        assert rc == 3 and here.asked and not here.ran and not relay.seen, (rc, out, relay.seen)

    def wrong_pc_refusal_on_relay_stops():
        kw = dict(name="OTHER-PC", relay_mode="refuse", relay_pc="SOMEONE-ELSE")
        rc, out, _, relay = run_case(router, tmp, **kw)
        assert rc == 3 and relay.asked and not relay.ran, (rc, out)
        _, out, _, _ = run_case(router, tmp, command=["list_devices", "--json"], **kw)
        assert json.loads(out)["devices"][0]["preferred_transport"] == "blocked-wrong-pc", out

    forced = ["call", "start_process", '{"command":"x"}', "--device", "ME", "--json",
              "--force-transport", "devtunnel"]
    return {
        "used_local": used_local,
        "list_devices_local": list_devices_local,
        "other_pc": relay_only(name="OTHER-PC"),
        "state_of_other_pc": relay_only(state_pc="OTHER-PC"),
        "dead_port": relay_only(dead=True),
        "port_taken_by_other_service": relay_only(local="foreign"),
        "port_taken_by_other_bridge": relay_only(actual="SOMEONE-ELSE"),
        "short_secret": relay_only(secret="s" * 8),
        "secret_not_text": relay_only(secret=12345678901234567890123456789012345),
        "list_devices_asks_relay_while_bridge_starts": list_devices_asks_relay_while_bridge_starts,
        "disabled": relay_only(env={"DKMT_DISABLE_LOOPBACK": "1"}),
        "forced_devtunnel": relay_only(command=forced),
        "refused_then_relay_once": refused_then_relay_once,
        "lost_reply_is_never_repeated": lost_reply_is_never_repeated,
        "wrong_pc_stops": wrong_pc_stops,
        "wrong_pc_refusal_stops": wrong_pc_refusal_stops,
        "wrong_pc_refusal_on_relay_stops": wrong_pc_refusal_on_relay_stops,
    }


FAKE_BUILD = """#!/usr/bin/env bash
echo run >> "$HOME/builds"; env > "$HOME/build-env"
[ -e "$HOME/slow" ] && sleep 1
[ -e "$HOME/broken" ] && exit 1
[ -e "$HOME/edit" ] && rm "$HOME/edit" && echo 3 > "$HOME/../skill/rust/a.rs"
printf '#!/bin/sh\\necho RUST "$@"\\n' > "$HOME/.dkmt/bin/dkmt-router"; chmod +x "$HOME/.dkmt/bin/dkmt-router"
"""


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
        (skill / "scripts" / "dc-router.py").write_text("import sys; print('PY', *sys.argv[1:])", encoding="utf-8")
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

        def go(*args: str):
            p = subprocess.run([str(skill / "scripts" / "dkmt"), *args], env=env,
                               capture_output=True, text=True, timeout=30)
            return p.returncode, p.stdout.strip(), p.stderr
        return go, home, skill

    def builds(home: Path) -> int:
        f = home / "builds"
        return len(f.read_text().splitlines()) if f.exists() else 0

    def wait_for(path: Path, lines: int = 0):
        end = time.time() + 15
        while not path.exists() or len(path.read_text().splitlines()) < lines:
            assert time.time() < end, f"{path.name} never appeared"
            time.sleep(0.05)

    def first_call_does_not_wait():
        go, home, _ = setup("slow")
        assert go("--no-daemon", "list_devices", "--json")[1] == "PY list_devices --json"
        assert not (home / ".dkmt/bin/dkmt-router.src").exists(), "call waited for the build"
        go("list_devices")
        wait_for(home / ".dkmt/bin/dkmt-router.src")
        assert builds(home) == 1, "two callers started two builds"
        assert go("call", "x")[1] == "RUST call x"

    def build_never_sees_keys():
        go, home, _ = setup()
        assert go("prepare")[0] == 0
        assert "k3y" not in (home / "build-env").read_text()

    def changed_source_is_not_served_by_old_binary():
        go, home, skill = setup()
        go("prepare")
        assert go("doctor")[1] == "RUST doctor"
        (skill / "rust" / "a.rs").write_text("2", encoding="utf-8")
        assert go("list_devices")[1] == "PY list_devices"
        wait_for(home / ".dkmt/bin/dkmt-router.src")

    def source_edited_during_build_is_built_again():
        go, home, skill = setup()
        assert go("prepare")[0] == 0
        old = (skill / "rust" / "a.rs").read_text()
        (skill / "rust" / "a.rs").write_text("2", encoding="utf-8")
        (home / "edit").touch()
        go("prepare")
        (skill / "rust" / "a.rs").write_text(old, encoding="utf-8")
        assert go("list_devices")[1] == "PY list_devices", "stale stamp vouched for another build"
        wait_for(home / ".dkmt/bin/dkmt-router.src")
        go, home, _ = setup("edit")
        assert go("prepare")[0] == 1 and not (home / ".dkmt/bin/dkmt-router.src").exists()
        assert go("prepare")[0] == 0 and builds(home) == 2

    def options_before_the_command():
        go, _, _ = setup()
        assert go("--config-file=c", "--tunnels-file", "t", "list_devices")[1] == \
            "PY --config-file=c --tunnels-file t list_devices"
        go, home, _ = setup()
        rc, out, _ = go("--no-daemon", "prepare")
        assert rc == 0 and out == str(home / ".dkmt/bin/dkmt-router"), (rc, out)
        go, _, _ = setup()
        assert go("-d", "ASUS", "list_devices")[1] == "RUST -d ASUS list_devices"

    def missing_cargo_is_not_a_failed_build():
        go, home, _ = setup("no-cargo")
        rc, _, err = go("prepare")
        assert rc == 1 and "cargo was not found" in err and not (home / ".dkmt/bin/dkmt-router.failed").exists()

    def failed_build_is_not_repeated():
        go, home, _ = setup("broken")
        go("list_devices")
        wait_for(home / ".dkmt/bin/dkmt-router.failed")
        for _ in range(3):
            assert go("list_devices")[1] == "PY list_devices"
        time.sleep(0.5)
        assert builds(home) == 1, builds(home)

    def rust_only_command_waits_and_reports():
        go, _, _ = setup("slow")
        assert go("doctor")[1] == "RUST doctor"
        go, _, _ = setup("broken")
        rc, _, err = go("doctor")
        assert rc == 1 and "build failed" in err, (rc, err)

    return [first_call_does_not_wait, build_never_sees_keys, changed_source_is_not_served_by_old_binary,
            source_edited_during_build_is_built_again, options_before_the_command,
            missing_cargo_is_not_a_failed_build,
            failed_build_is_not_repeated, rust_only_command_waits_and_reports]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--router", default=str(Path.home() / ".dkmt" / "bin" / "dkmt-router"))
    ap.add_argument("--python-only", action="store_true")
    ap.add_argument("--only")
    a = ap.parse_args()
    cases = {}
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        routers = {"py": [sys.executable, str(HERE / "dc-router.py")]}
        if not a.python_only:
            routers["rust"] = [a.router, "--no-daemon"]
        for label, cmd in routers.items():
            cases.update({f"{label}:{n}": f for n, f in shortcut_cases(cmd, tmp).items()})
        if os.name == "posix":
            cases.update({f"launcher:{f.__name__}": f for f in launcher_cases(tmp)})
        passed = 0
        todo = {n: f for n, f in cases.items() if not a.only or a.only in n}
        for name, fn in todo.items():
            try:
                fn()
                passed += 1
            except Exception as exc:  # noqa: BLE001 - every failure is reported by name
                print(f"FAIL {name}: {type(exc).__name__}: {exc}")
    print(f"test_dkmt: {passed}/{len(todo)}")
    return 0 if passed == len(todo) and todo else 1


if __name__ == "__main__":
    sys.exit(main())
