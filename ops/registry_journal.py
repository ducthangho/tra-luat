"""Opt-in checkpoint client for gate-registry. Stores typed outcomes and digests of the output and sidecar.
The verified ASCII native sidecar, bounded to 65,536 bytes, accompanies its digest when present."""

import functools
import hashlib
import http.client
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import threading
import time
import uuid


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True, separators=(",", ":")
    ).encode()


def identity():
    env = os.environ
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    repo = event["repository"]
    pr = event.get("pull_request", {}).get("head", {})
    source_repo = pr.get("repo") if "pull_request" in event else repo
    source_id = str((source_repo or {}).get("id") or "")

    def command(*argv):
        return (
            subprocess.check_output(argv, timeout=15, stderr=subprocess.STDOUT)
            .decode("utf8", "replace")
            .strip()
        )

    def git_option(key):
        try:
            return command("git", "config", "--get", key)
        except subprocess.CalledProcessError as error:
            if error.returncode != 1 or error.output != b"":
                raise
            return None

    inputs = {
        k: env.get(k)
        for k in (
            "RUNNER_ARCH",
            "RUNNER_OS",
            "WP1634_RUNNER_ENVIRONMENT",
            "ImageOS",
            "ImageVersion",
            "GITHUB_WORKFLOW_REF",
            "GITHUB_WORKFLOW_SHA",
            "PYTHONIOENCODING",
            "PYTHONUTF8",
            "PYTHONDONTWRITEBYTECODE",
        )
    }
    inputs.update(
        python=sys.version,
        system=platform.platform(),
        executable_sha256=sha(Path(sys.executable).read_bytes()),
        yaml=importlib.metadata.version("PyYAML"),
        jsonschema=importlib.metadata.version("jsonschema"),
    )
    for tool, option in (
        ("git", "--version"),
        ("actionlint", "-version"),
        ("shellcheck", "--version"),
        ("ruff", "--version"),
        ("rg", "--version"),
    ):
        inputs[tool] = command(tool, option)
    inputs["git_options"] = [
        git_option(k) for k in ("core.autocrlf", "core.eol", "core.abbrev")
    ]
    inputs["command"] = ["python", ".claude/dev/ci_dang_ky_test.py", "--chay"]
    checkout = command("git", "rev-parse", "HEAD")
    if checkout != env["GITHUB_SHA"] or command(
        "git", "status", "--porcelain", "--untracked-files=normal"
    ):
        raise RuntimeError("registry journal needs the clean tested checkout")
    return {
        "repository": repo["full_name"],
        "repository_id": str(repo["id"]),
        "head_repository_id": source_id,
        "fork": source_id != str(repo["id"]),
        "head": pr.get("sha", checkout),
        "source_ref": pr.get("ref", env["GITHUB_REF"]),
        "base": event.get("pull_request", {}).get("base", {}).get("sha")
        or event.get("before"),
        "ref": env["GITHUB_REF"],
        "event": env["GITHUB_EVENT_NAME"],
        "run": env["GITHUB_RUN_ID"],
        "job": env["GITHUB_JOB"],
        "matrix": env["WP1634_MATRIX"],
        "tested": checkout,
        "tree": command("git", "rev-parse", "HEAD^{tree}"),
        "workflow_blob": command("git", "rev-parse", "HEAD:.github/workflows/ci.yml"),
        "inputs": inputs,
        "reusable": all(inputs.values())
        and all(inputs["git_options"])
        and inputs["WP1634_RUNNER_ENVIRONMENT"] == "github-hosted",
    }


# Registry suites emit explicit counts. A line quoting the word "skipped" is not a skip report.
_SUITE_SKIP = re.compile(
    r"^(?:OK \(.*?skipped=[1-9]\d*.*?\)|(?:ℹ |# )?(?:skipped|skip) [1-9]\d*|"
    r"(?:CA|LUOT|DOT BIEN|TU KIEM|TỔNG|TONG|SUMMARY|\[[^\n]+\])[^\n]*?"
    r"(?:\b[1-9]\d* (?:bỏ qua|bo qua|skipped)\b|\b(?:bỏ[_ ]qua|bo[_ ]qua|skipped)[ :=]+[1-9]\d*\b).*)$",
    re.I | re.M,
)


# Both suites join free-form display names. Require a nonblank payload on the marker line.
_MUTATION_LIST = r"[^\S\r\n]*\S[^\r\n]*"
_DEFERRED_BY_SUITE = {
    "ops/canh_tuoi_audit_test.py": re.compile(
        r"^HOP_DONG_B1A: hinh \d+/\d+ · ngu nghia \d+/\d+ · ghim \d+/\d+ · khoi_ma khong_co_trong_cay$",
        re.M,
    ),
    "ops/cloud_agent_creds_test.py": re.compile(
        rf"^(?:\[BO QUA [a-z][a-z0-9]*\d+_\w+: \S[^\r\n]*\]|BO QUA DOT BIEN: {_MUTATION_LIST})$",
        re.M,
    ),
    "ops/gate_output_doi_chieu_test.py": re.compile(
        rf"^BO QUA chi-POSIX: {_MUTATION_LIST}$", re.M
    ),
    ".claude/hooks/pretooluse_guard_test.py": re.compile(
        r"^TONG: CA \d+/\d+ dat · DOT BIEN [1-9]\d* muc KHONG DO TREN WINDOWS\b", re.M
    ),
    "ops/danh_gia_gate_test.py": re.compile(
        r"^A\.c17: CHƯA ĐO ĐƯỢC \(hoãn sang C\.c15\)$", re.M
    ),
}


def observed_skip(text, case=None, *, suite=None):
    text = text.replace("\r\n", "\n")
    if case is None:
        marker = _DEFERRED_BY_SUITE.get(suite)
        return bool(_SUITE_SKIP.search(text) or (marker and marker.search(text)))
    # Native --mot-ca writes its own case prefix in a standalone platform-skip diagnostic.
    prefix = re.escape(case.split("_", 1)[0])
    return bool(
        re.search(rf"^(?:BO QUA|BỎ QUA|SKIP(?:PED)?)[: ]+{prefix}\b", text, re.I | re.M)
    )


class _UnmeasuredOutput:
    """A positive from an earlier attempt carries a digest, never a fabricated stdout."""

    def unavailable(self, *_args, **_kwargs):
        raise RuntimeError("reused baseline has no fresh stdout")

    __getitem__ = __getattr__ = __str__ = __repr__ = __len__ = unavailable
    __bool__ = __iter__ = __contains__ = __eq__ = __format__ = unavailable


class Client:
    def __init__(self, port, secret):
        self.port = int(port)
        self.secret = secret

    @classmethod
    def from_env(cls):
        return cls(os.environ["WP1634_ENDPOINT"], os.environ["WP1634_SESSION"])

    def request(self, data):
        body = encoded(dict(data, request_id=uuid.uuid4().hex))
        for attempt in range(2):
            conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=150)
            try:
                conn.request(
                    "POST",
                    "/",
                    body,
                    {
                        "Authorization": "Bearer " + self.secret,
                        "Content-Type": "application/json",
                    },
                )
                response = conn.getresponse()
                raw = response.read(16385)
                if response.status != 200 or len(raw) > 16384:
                    raise RuntimeError("no remote journal acknowledgement")
                return json.loads(raw)
            except (OSError, http.client.HTTPException):
                if attempt:
                    raise
            finally:
                conn.close()

    @staticmethod
    def unit(kind, name, inputs, expected="passed"):
        return {
            "kind": kind,
            "name": name,
            "key": sha(encoded([kind, name, inputs, expected])),
            "expected": expected,
            "inputs": sha(encoded(inputs)),
            "variant": inputs[-1] if kind != "suite" else None,
            "target": (name if kind == "CA" else inputs[-4])
            if kind != "suite"
            else None,
        }

    def plan(self, kind, units):
        if self.request({"op": "plan", "kind": kind, "units": units}) != {
            "acked": True
        }:
            raise RuntimeError("unconfirmed remote inventory")

    def finish_suite(self, unit, rc, output, error, grade, started):
        state = "hoan_tat"
        if error is not None:
            state = (
                "timed_out" if error.startswith("hết giờ ") else "infrastructure_error"
            )
        skip = observed_skip(output, suite=unit["name"])
        self.finish(unit, rc, state, grade, skip, started, output)

    def begin(self, kind, name, inputs, expected="passed"):
        unit = self.unit(kind, name, inputs, expected)
        reply = self.request({"op": "begin", "unit": unit})
        prior = reply["reuse"]
        if prior is None:
            return unit, None
        source = reply["source_attempt"]
        print("WP1634_REUSE", kind, name, "attempt", source, flush=True)
        return unit, dict(prior, source_attempt=source)

    def finish(self, unit, rc, state, grade, skip, started, output, sidecar=None):
        safe = {
            "rc": rc,
            "state": state,
            "grade": grade,
            "skip": bool(skip),
            "ms": round((time.monotonic() - started) * 1000),
            "stdout_sha256": sha(
                output
                if isinstance(output, bytes)
                else output.encode("utf8", "replace")
            ),
            "sidecar_sha256": sha(sidecar) if sidecar else None,
            "native": sidecar.decode("ascii") if sidecar else None,
        }
        if self.request({"op": "end", "unit": unit, "result": safe}) != {"acked": True}:
            raise RuntimeError("unconfirmed terminal receipt")


def native_results(m, mode, workers, journal):
    """Use the native child, sidecar verifier, three registered mutation engines and both native controls."""
    context = [mode, workers, [sys.executable.split(os.sep)[-1], "-B", "--mot-ca"], 300]
    subject = m.HERE / "ci_provenance.py"
    sources = {
        "DOT_BIEN": subject.read_text(encoding="utf8"),
        "DOT_BIEN_TEST": (m.HERE / "ci_provenance_test.py").read_text(encoding="utf8"),
        "DOT_BIEN_DK": m.DANG_KY_THAT.read_text(encoding="utf8"),
    }
    sources["TU_KIEM"] = sources["DOT_BIEN"]
    subject_digest = sha(sources["DOT_BIEN"].encode())
    original_inputs = [*context, sha(subject.read_bytes())]
    original_child, test_child = m.chay_con, m.chay_con_ban_test
    seen = threading.local()

    def trace(argv, env):
        if argv[-1] != seen.target:
            return m._khoi_chay_con(argv, env)
        try:
            result = m._khoi_chay_con(argv, env)
        except subprocess.TimeoutExpired:
            seen.call = (124, None, None)
            raise
        except OSError:
            seen.call = (125, None, None)
            raise
        seen.call = (result.returncode, None, None)
        filename = Path(env[m.BIEN_KQ_CA])
        if filename.is_file() and filename.stat().st_size <= 65536:
            raw = filename.read_bytes()
            state = m.kiem_ket_qua_con(
                filename, argv[-1], result.returncode, env[m.BIEN_KQ_PHIEN]
            )
            if state == "hoan_tat":
                side = json.loads(raw)
                seen.call = (result.returncode, side["quan_sat_ca"], raw)
        seen.output = result.stdout + result.stderr
        return result

    m.chay_con = lambda case, path, **kw: original_child(
        case, path, khoi_chay=trace, **kw
    )
    m.chay_con_ban_test = lambda case, path: test_child(case, path, khoi_chay=trace)
    skipped_originals = set()
    changed_baselines = {}

    @functools.cache
    def mutation_source(kind, row):
        name, old, new, prefix = row[:4]
        (case,) = [n for n in m.CA if n.split("_")[0] == prefix]
        source = sources[kind]
        variant = (
            sha(source.replace(old, new, 1).replace("\n", os.linesep).encode())
            if source.count(old) == 1 and old != new
            else None
        )
        return [*context, case, sha(old.encode()), sha(new.encode()), variant]

    def mutation_inputs(kind, row):
        base = mutation_source(kind, row)
        case = base[-4]
        return (
            [*context, changed_baselines[case], *base[-4:]]
            if case in changed_baselines
            else base
        )

    def original(name):
        unit, prior = journal.begin("CA", name, original_inputs)
        if prior is not None:
            rc, output, state, grade = (
                prior["rc"],
                _UnmeasuredOutput(),
                prior["state"],
                prior["grade"],
            )
        else:
            start = time.monotonic()
            seen.target = name
            seen.call = (None, None, None)
            seen.output = b""
            rc, output, state = m.chay_con(name, subject)
            _, grade, side = seen.call
            skip = observed_skip(seen.output.decode("utf8", "replace"), name)
            if skip:
                skipped_originals.add(name)
            journal.finish(
                unit, rc, state, grade or "failed", skip, start, seen.output, side
            )
        if (
            rc != 0
            or state != "hoan_tat"
            or grade != "passed"
            or name in skipped_originals
        ):
            changed_baselines[name] = [rc, state, grade, name in skipped_originals]
        m._NEN[(name, subject_digest)] = (rc, output, state)
        return name, rc, output, state, grade

    def mutate(item):
        kind, fn, row = item
        name, old, new, prefix = row[:4]
        (case,) = [n for n in m.CA if n.split("_")[0] == prefix]
        expected = row[4] if kind == "TU_KIEM" else "GIET"
        unit, prior = journal.begin(kind, name, mutation_inputs(kind, row), expected)
        if prior is not None:
            return name, prior["grade"], "", prior["state"]
        seen.target = case
        seen.call = (None, None, None)
        seen.output = b""
        start = time.monotonic()
        grade, detail, state = fn(*row[:4])
        rc, _, side = seen.call
        skipped = case in skipped_originals or observed_skip(
            seen.output.decode("utf8", "replace"), case
        )
        journal.finish(unit, rc, state, grade, skipped, start, seen.output, side)
        return name, grade, detail, state

    try:
        table = [
            (kind, fn, row)
            for kind, fn, rows in (
                ("DOT_BIEN", m.chay_dot_bien, m.DOT_BIEN),
                ("DOT_BIEN_TEST", m.chay_dot_bien_test, m.DOT_BIEN_TEST),
                ("DOT_BIEN_DK", m.chay_dot_bien_dk, m.DOT_BIEN_DK),
            )
            for row in rows
        ]
        if mode == "nhe":
            table = []
        controls_table = [("TU_KIEM", m.chay_dot_bien, row) for row in m.TU_KIEM]
        inventory = [journal.unit("CA", name, original_inputs) for name in m.CA]
        inventory.extend(
            journal.unit(
                kind,
                row[0],
                mutation_inputs(kind, row),
                row[4] if kind == "TU_KIEM" else "GIET",
            )
            for kind, _, row in table + controls_table
        )
        journal.plan("native", inventory)
        ca = [original(name) for name in m.CA]
        if changed_baselines:
            affected = [
                journal.unit(
                    kind,
                    row[0],
                    mutation_inputs(kind, row),
                    row[4] if kind == "TU_KIEM" else "GIET",
                )
                for kind, _, row in table + controls_table
                if mutation_source(kind, row)[-4] in changed_baselines
            ]
            if affected:
                journal.plan("adjustments", affected)
        mutations = m.chay_theo_thu_tu(mutate, table, workers)
        controls = [mutate(item) for item in controls_table]
        return (
            ca,
            mutations,
            [(name, grade, state) for name, grade, _, state in controls],
        )
    finally:
        m.chay_con, m.chay_con_ban_test = original_child, test_child


if __name__ == "__main__" and sys.argv[1:] == ["identity"]:
    print(encoded(identity()).decode())
