"""Run only the Windows cases missing or failing in gate run 48339793817."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Event, Thread

BASE = "e5d738647f8566453322a47c7dc56486a9bc96d9"
HEAD = "c2f8b18a9d98da434d84da36d441cb76b2394618"
TREE = "9d1db904769c9ded71a8bd24327ce60b0394a1d7"
DEV = Path.cwd() / ".claude" / "dev"
SOURCE = ".claude/dev/packet_loop_test.py"
ADMISSION = {
    "wp1174_admission_valid", "wp1174_admission_wrong_scope",
    "r1613_admission_tmp_khong_chinh_tac",
}


def git(*args):
    return subprocess.check_output(["git", *args])


def load(name, path, content=None):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    if content is None:
        spec.loader.exec_module(module)
    else:
        exec(compile(content, str(path), "exec"), module.__dict__)
    return module


def packet(plan_only):
    sharder = load("ci1657_sharder", DEV / "packet_loop_test_manh.py")
    old = load("ci1657_original_suite", DEV / "packet_loop_test.py", git("show", BASE + ":" + SOURCE))
    new = load("ci1657_successor_suite", DEV / "packet_loop_test.py")
    groups = sharder.chia(sharder.ca_dang_ky(old), 16)
    incomplete = set(groups[2]) | set(groups[4])
    applicable = set(sharder.ca_dang_ky(new))
    selected = sorted((incomplete & applicable) | ADMISSION)
    removed = set(new._WP1303_LINUX_CASES) - set(old._WP1303_LINUX_CASES)
    if len(removed) != 13 or incomplete - applicable != incomplete & removed or not ADMISSION <= applicable:
        raise RuntimeError("The registered Windows case inventory differs from the approved fix")
    manifest = json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf-8"))
    selected_digest = hashlib.sha256(("\n".join(selected) + "\n").encode("utf-8")).hexdigest()
    if (len(selected) != manifest["selected_count"] or selected_digest != manifest["selected_sha256"]
            or sorted(removed) != manifest["native_linux"]):
        raise RuntimeError("Selected case identities differ from the frozen manifest")
    print("SELECT", json.dumps({"head": HEAD, "original_shards": [2, 4], "fresh": selected,
                               "linux_native_only": sorted(removed)}, ensure_ascii=True), flush=True)
    if plan_only:
        return 0
    rc, executed, carrier, mutants = sharder.chay(new, selected)
    print("PACKET", json.dumps({"rc": rc, "executed": executed, "carrier": carrier, "mutants": mutants}), flush=True)
    return int(bool(rc or sorted(executed) != selected or mutants != 0))


def forward_events(path, stop):
    offset = 0
    while True:
        if path.exists():
            with path.open("rb") as file:
                file.seek(offset)
                for line in file:
                    if not line.endswith(b"\n"):
                        break
                    row = json.loads(line)
                    safe = {k: row[k] for k in ("utc", "event", "name", "group", "counts", "elapsed_s") if k in row}
                    if row.get("native_return"):
                        safe["result"] = row["native_return"][0]
                    print("CI1657_UNIT", json.dumps(safe, ensure_ascii=True), flush=True)
                    offset += len(line)
        if stop.is_set():
            return
        stop.wait(1)


def provenance():
    target = "ops/ci_provenance_test.py"
    registry = load("ci1657_registry", DEV / "ci_dang_ky_test.py")
    forbidden = ("CI_PROVENANCE_TIEN_TRINH", "WP1634_NATIVE", "WP1634_SESSION", "WP1634_ENDPOINT")
    if any(name in os.environ for name in forbidden) or os.environ.get("WP1634_REQUIRED") != "0":
        raise RuntimeError("Expected disabled journal and the platform's default inner worker count")
    with tempfile.TemporaryDirectory() as d:
        journal = Path(d) / "units.jsonl"
        stop = Event()
        observer = Path(__file__).with_name("observe-native.py")
        argv = [sys.executable, "-B", str(observer), str(Path(target).resolve()), str(journal)]
        thread = Thread(target=forward_events, args=(journal, stop), daemon=True)
        thread.start()
        try:
            rc, output, problem = registry._chay_co_lap(argv, goc_tam=d, env_doi=registry.env_theo_che_do(target, registry.DAY_DU))
        finally:
            stop.set()
            thread.join()
        events = [json.loads(line) for line in journal.read_bytes().splitlines()] if journal.exists() else []
        started = [(e["group"], e["name"]) for e in events if e["event"] == "START"]
        ended = [(e["group"], e["name"]) for e in events if e["event"] == "END"]
        counts = {"CA": 92, "DOT_BIEN": 474, "DOT_BIEN_TEST": 38, "DOT_BIEN_DK": 12, "TU_KIEM": 2}
        complete = (len(ended) == len(set(ended)) == sum(counts.values()) and sorted(started) == sorted(ended)
                    and all(sum(group == key for group, _ in ended) == value for key, value in counts.items()))
    print(output, end="", flush=True)
    result = {"rc": rc, "setup_error": problem, "worker_one": "TIEN TRINH: 1" in output.splitlines(),
              "complete_unit_evidence": complete, "suite_verdict": registry.bang_chung_xanh(output, registry.MOI[target]),
              "output_sha256": hashlib.sha256(output.encode("utf-8")).hexdigest()}
    print("PROVENANCE", json.dumps(result, ensure_ascii=True), flush=True)
    return int(bool(rc or problem or not complete or not result["worker_one"] or not result["suite_verdict"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("group", choices=("packet", "provenance"))
    parser.add_argument("--plan-only", action="store_true")
    args = parser.parse_args()
    if sys.platform != "win32":
        raise RuntimeError("The hosted measurement requires native Windows")
    if git("rev-parse", "HEAD").decode().strip() != HEAD or git("rev-parse", "HEAD^{tree}").decode().strip() != TREE or git("status","--porcelain"):
        raise RuntimeError("The measurement requires the exact clean product checkout")
    sys.path.insert(0, str(DEV))
    if args.group == "packet":
        return packet(args.plan_only)
    if args.plan_only:
        parser.error("--plan-only applies to the packet selector")
    return provenance()


if __name__ == "__main__":
    raise SystemExit(main())
