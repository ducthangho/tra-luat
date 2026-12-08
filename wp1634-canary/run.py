"""Hosted probe of the native child, its two mutants and their remote receipts."""

import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ops"))
import ci_provenance_test as m
from registry_journal import Client, native_results

ORIGINAL = "c01_cli_du_co"
FIRST = "A1_xoa_co_attempt"
INTERRUPTED = "F05_sai_doi_so_mat_dong_dem"
FULL_ACK_COUNT = 1280


def verify_decisions(decisions, matrix, attempt):
    if matrix not in {"ubuntu-latest", "windows-latest"} or attempt not in (1, 2):
        raise ValueError("unexpected matrix or attempt")
    source = 1 if attempt == 2 else None
    expected = {
        ORIGINAL: source,
        FIRST: source,
        INTERRUPTED: source if matrix == "ubuntu-latest" else None,
    }
    if len(decisions) != 3 or dict(decisions) != expected:
        raise RuntimeError(
            f"unexpected recovery decisions: {decisions!r}, expected {expected!r}"
        )
    print("VERIFIED_DECISIONS", matrix, attempt, json.dumps(decisions), flush=True)


def percentiles(samples):
    ordered = sorted(samples)
    return {
        "n": len(ordered),
        "p50_ms": ordered[math.ceil(0.50 * len(ordered)) - 1],
        "p95_ms": ordered[math.ceil(0.95 * len(ordered)) - 1],
    }


def provider_timings(ack_ms):
    path = Path(os.environ["RUNNER_TEMP"]) / "wp1634-canary-latency.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    events = [(r["event"], r["key_sha256"], r["bytes_sha256"]) for r in rows if "event" in r]
    if (len(events) != 2 or [r[0] for r in events] != ["lost_finalize_ack", "readback_confirmed"]
            or events[0][1:] != events[1][1:]):
        raise RuntimeError("lost-Finalize-ACK digest readback unconfirmed")
    print("VERIFIED_LOST_ACK", json.dumps(events), flush=True)
    summary = {}
    for op in sorted({r["operation"] for r in rows if "operation" in r}):
        samples = [r["ms"] for r in rows if r.get("operation") == op]
        summary[op] = percentiles(samples)
    end_to_end = percentiles(ack_ms)
    projected = {
        q: round(end_to_end[q + "_ms"] * FULL_ACK_COUNT / 60000, 3)
        for q in ("p50", "p95")
    }
    print(
        "PROVIDER_TIMING",
        json.dumps(
            {
                "provider": summary,
                "durable_begin_end": end_to_end,
                "nominal_projected_minutes": projected,
                "projection_sample_n": len(ack_ms),
                "rejected_requests": sum("error" in r for r in rows),
                "ack_count_assumption": FULL_ACK_COUNT,
                "status_429": sum(r.get("status") == 429 for r in rows),
                "status_503": sum(r.get("status") == 503 for r in rows),
            }
        ),
        flush=True,
    )


def verify_work(decisions, launches, ends, cut=False):
    fresh = [name for name, source in decisions if source is None]
    subjects = {ORIGINAL: "ci_provenance.py", FIRST: f"db_{FIRST}.py", INTERRUPTED: f"db_{INTERRUPTED}.py"}
    expected_launches = [(ORIGINAL, subjects[name]) for name in fresh]
    expected_ends = [name for name in fresh if not (cut and name == INTERRUPTED)]
    if launches != expected_launches or ends != expected_ends:
        raise RuntimeError(f"native launches/remote END differ: {launches!r} / {ends!r}")
    print("VERIFIED_WORK", json.dumps({"launches": launches, "acknowledged_ends": ends}), flush=True)


def main():
    matrix = os.environ["WP1634_MATRIX"]
    attempt = int(os.environ["GITHUB_RUN_ATTEMPT"])
    m.CA = {ORIGINAL: m.CA[ORIGINAL]}
    m.DOT_BIEN = [
        row for name in (FIRST, INTERRUPTED) for row in m.DOT_BIEN if row[0] == name
    ]
    m.DOT_BIEN_TEST = m.DOT_BIEN_DK = m.TU_KIEM = []
    assert [r[0] for r in m.DOT_BIEN] == [FIRST, INTERRUPTED]
    client = Client.from_env()
    for name in ("WP1634_ENDPOINT", "WP1634_SESSION"):
        os.environ.pop(name)
    request = client.request
    decisions, launches, ends = [], [], []
    ack_ms = []

    def observe(data):
        started = time.monotonic()
        result = request(data)
        ms = round(1000 * (time.monotonic() - started), 1)
        op, name = data["op"], data.get("unit", {}).get("name")
        if op in {"begin", "end"}:
            ack_ms.append(ms)
        if op == "end":
            ends.append(name)
        if op == "begin":
            prior = result["reuse"]
            if prior is not None and (
                type(result.get("source_attempt")) is not int
                or prior.get("skip") is not False
            ):
                raise RuntimeError(
                    "reuse lacks an exact source or includes skipped coverage"
                )
            decisions.append(
                (name, None if prior is None else result["source_attempt"])
            )
        print("REMOTE_ACK", op, name, ms, flush=True)
        return result

    client.request = observe
    native = m._khoi_chay_con

    def launch(argv, env):
        subject = Path(env["CI_PROVENANCE_MA"]).name
        identity = (argv[-1], subject)
        if matrix == "windows-latest" and attempt == 1 and subject == f"db_{INTERRUPTED}.py":
            child = subprocess.Popen(argv, env=env)
            launches.append(identity)
            verify_decisions(decisions, matrix, attempt)
            verify_work(decisions, launches, ends, cut=True)
            print("INTENTIONAL_WORKER_EXIT after native launch", child.pid, flush=True)
            provider_timings(ack_ms)
            os._exit(86)
        result = native(argv, env)
        launches.append(identity)
        return result

    m._khoi_chay_con = launch
    ca, mutants, _ = native_results(m, "day_du", 1, client)
    assert ca[0][1] == 0 and [r[1] for r in mutants] == ["GIET", "GIET"]
    verify_decisions(decisions, matrix, attempt)
    verify_work(decisions, launches, ends)
    provider_timings(ack_ms)
    print("CANARY_OK", matrix, attempt, flush=True)


if __name__ == "__main__":
    main()
