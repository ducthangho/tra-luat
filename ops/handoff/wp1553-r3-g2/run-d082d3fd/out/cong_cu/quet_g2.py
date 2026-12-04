"""Resume the pinned scanner without changing its inventory or classification.

Run only after step 4. Recheck quet-moi immediately before choosing each checkpoint.
All commands, hashes and rejected checkpoints are recorded under out/.
"""
import collections
import datetime
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import shutil
import subprocess
import sys

S = Path(__file__).resolve().parents[2]
O = S / "out"
H = S / "handoff/ops/handoff/wp1553-r3-g1/9e1e3cb"
PY = S / "venv313/bin/python"
MODULE = "ops/gate_output_doi_chieu.py"
TEST = "ops/gate_output_doi_chieu_test.py"
SCANNER = "ops/reviews/wp1236-r10-soan/quet_dot_bien.py"
KHO = "ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def event(**kw):
    kw["time"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with (O / "gate/quet-g2-events.jsonl").open("a") as f:
        f.write(json.dumps(kw, ensure_ascii=False) + "\n")
    print(json.dumps(kw, ensure_ascii=False), flush=True)


def command(args, cwd, log, env=None):
    with log.open("w") as f:
        start = datetime.datetime.now(datetime.timezone.utc)
        p = subprocess.run(list(map(str, args)), cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env=env)
        f.write(f"\nrc={p.returncode} head={subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=cwd, text=True).strip()}\n")
    event(command=list(map(str, args)), cwd=str(cwd), log=str(log.relative_to(O)), rc=p.returncode,
          seconds=(datetime.datetime.now(datetime.timezone.utc) - start).total_seconds())
    if p.returncode:
        raise SystemExit(p.returncode)


def rows(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def scan(short, root):
    d = O / "quet" / short
    d.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("quet_goc", root / SCANNER)
    q = importlib.util.module_from_spec(spec)
    sys.modules["quet_goc"] = q
    spec.loader.exec_module(q)
    ms = q.sinh((root / MODULE).read_text())
    (d / "manifest.jsonl").write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in ms))
    q.hoi_quy(root / KHO, "-", root / MODULE, d / "hoi_quy.jsonl")
    (d / "tat_ca.jsonl").write_bytes((d / "manifest.jsonl").read_bytes() + (d / "hoi_quy.jsonl").read_bytes())
    inventory = rows(d / "tat_ca.jsonl")
    active = {m["id"]: m["sha256"] for m in inventory if "src" in m}
    assert len(active) == sum("src" in m for m in inventory)
    neo = {"cong_cu": sha((root / SCANNER).read_bytes()), "test": sha((root / TEST).read_bytes()),
           "goc": sha((root / MODULE).read_bytes()), "manifest": sha((d / "tat_ca.jsonl").read_bytes()),
           "python": ".".join(map(str, sys.version_info[:3])), "kho": sha((root / KHO).read_bytes())}
    assert neo["python"] == "3.13.18"
    # Snapshot the arriving directory at the moment of use, not at bootstrap time.
    event(stage="check_quet_moi", short=short,
          files=[str(p.relative_to(S)) for p in (S / "quet-moi").rglob("*") if p.is_file()])
    candidates = []
    for directory in [H / "quet" / short, S / "quet-moi" / short, d]:
        for name in ["diem-dung.jsonl", "kq.jsonl"]:
            p = directory / name
            if not p.is_file():
                continue
            try:
                rs = rows(p)
                assert rs and rs[0].get("neo") == neo, "anchor mismatch"
                assert len({x["id"] for x in rs[1:]}) == len(rs) - 1, "duplicate IDs"
                assert all(active.get(x["id"]) == x.get("sha256") for x in rs[1:]), "inventory mismatch"
                usable = [x for x in rs[1:] if x["phan_hang"] != "LOI_CHAY"]
                candidates.append((len(usable), str(p), usable))
                event(checkpoint=str(p.relative_to(S)), accepted=True, usable=len(usable), hash=sha(p.read_bytes()), neo=neo)
            except (ValueError, KeyError, AssertionError) as e:
                event(checkpoint=str(p.relative_to(S)), accepted=False, reason=str(e))
    if candidates:
        count, source, usable = max(candidates, key=lambda x: x[0])
        (d / "diem-dung.jsonl").write_text(json.dumps({"neo": neo}) + "\n" + "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in usable))
        event(stage="selected_checkpoint", source=source, count=count, required=len(active))
    env = dict(os.environ, PYTHONPATH=str(root / "ops"), PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    command([PY, "-B", O / "cong_cu/quet_tiep.py", root, d, "2"], root, O / f"gate/b7-{short}-resume.log", env)
    command([PY, "-B", SCANNER, "do", MODULE, TEST, KHO, "--thu-muc-ra", d, "--song-song", "2"],
            root, O / f"gate/b7-{short}-official.log", env)
    result = rows(d / "kq.jsonl")
    assert result[0]["neo"] == neo and result[0]["tap_con"] is False
    assert {x["id"]: x["sha256"] for x in result[1:]} == active
    assert len(result) - 1 == len(active)
    assert all(x["phan_hang"] != "LOI_CHAY" for x in result[1:])
    assert "\nHOAN_TAT neo=" in (O / f"gate/b7-{short}-official.log").read_text()
    event(stage="scan_complete", short=short, tested=len(active), required=len(active),
          counts=dict(collections.Counter(x["phan_hang"] for x in result[1:])))


def main():
    assert sys.version_info[:3] == (3, 13, 18)
    assert "MANH_DU_XONG" in (O / "gate/manh/manh.tong").read_text()
    head = subprocess.check_output(["git", "-C", S / "repo", "rev-parse", "HEAD"], text=True).strip()
    assert head == "9e1e3cba6550caf0f14eb783b553a36cca4ab2c0"
    scan(head[:7], S / "repo")
    root = S / "scan-7991e83"
    if not root.exists():
        command(["git", "clone", "--shared", "-q", S / "repo", root], S / "repo", O / "gate/clone-7991e83.log")
        command(["git", "checkout", "-q", "--detach", "7991e8301d847dd0c472f154c8ef1af3988244f4"], root, O / "gate/checkout-7991e83.log")
        subprocess.run(["git", "config", "core.abbrev", "7"], cwd=root, check=True)
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip() == "7991e8301d847dd0c472f154c8ef1af3988244f4"
    scan("7991e83", root)


if __name__ == "__main__":
    main()
