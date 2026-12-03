#!/usr/bin/env python3
"""Đo định danh, dòng khai ADR và con trỏ lịch sử bằng git cục bộ; không fetch."""
import ast
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

from prepare_base import BASE_OID, HASHES, git

OUT = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve()
SPEC = "ops/specs/wp1561-r1/SPEC.md"
R4 = "9ce341590c255e576f8563084d5675eea6471a83"
ROOT_HEAD = "df4120ab7fce5a3646a8e967a0553c4491bb3cea"

def blob(oid, path):
    return git(SRC, "show", oid + ":" + path).stdout

def sha(b):
    return hashlib.sha256(b).hexdigest()

head = git(SRC, "rev-parse", "HEAD").stdout.decode().strip()
assert head == ROOT_HEAD
raw = blob(R4, SPEC)
assert sha(raw) == "97f9d50fb674c9c7661b36f2c785d2161334a292d6553382d25f46bd9f60fd52"
data = {"measured_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "HEAD": head,
        "tree": git(SRC, "rev-parse", "HEAD^{tree}").stdout.decode().strip(), "r4_sha256": sha(raw),
        "HEAD_spec_matches_r4": blob(head, SPEC) == raw,
        "working_spec_matches_r4": (SRC / SPEC).read_bytes() == raw,
        "is_shallow": git(SRC, "rev-parse", "--is-shallow-repository").stdout.decode().strip(),
        "origin_master_local": git(SRC, "rev-parse", "origin/master").stdout.decode().strip(),
        "remote_freshness": "chua_do_duoc: khong fetch/GET trong luot soan", "ADR": {}, "sources": {}, "code": {}}
assert data["is_shallow"] == "false"
first_parent = git(SRC, "rev-list", "--first-parent", "origin/master").stdout.decode().splitlines()
for token, n, path in [("tran_kich_thuoc_sensitive", "0053", "docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md"),
                       ("tran_loi_goi_codex", "0055", "docs/adr/0055-tran-loi-goi-codex-len-muoi.md"),
                       ("dieu_kien_merge", "0060", "docs/adr/0060-dieu-kien-merge-va-moc-ready.md")]:
    matches = re.findall(r"^" + token + r": ADR-" + n + r"@([0-9a-f]{40})$", raw.decode(), re.M)
    assert len(matches) == 1
    oid = matches[0]
    result = {"oid": oid, "path": path, "present_rc": git(SRC, "cat-file", "-e", oid + ":" + path, check=False).returncode,
              "parent_rc": git(SRC, "cat-file", "-e", oid + "^:" + path, check=False).returncode, "first_parent_count": first_parent.count(oid)}
    assert (result["present_rc"], result["parent_rc"], result["first_parent_count"]) == (0, 128, 1)
    data["ADR"][n] = result
for oid, path in [("a819291bb08af5e72cdd833b86544ea48d97b1fd", "ops/specs/wp1494-r1/SPEC.md"),
                  ("29a9ce373e0e72b1270cea5f05e3e306542434f0", SPEC)]:
    b = blob(oid, path)
    data["sources"][oid + ":" + path] = {"sha256": sha(b), "bytes": len(b)}
for path, expected in HASHES.items():
    b = blob(BASE_OID, path)
    assert sha(b) == expected
    data["code"][path] = {"sha256": sha(b), "same_HEAD": blob(head, path) == b, "same_695916e": blob("695916e", path) == b}
test = blob(BASE_OID, "ops/canh_tuoi_audit_test.py").decode()
data["rv5_lossy_comparisons"] = [{"line": n, "text": s} for n, s in enumerate(test.splitlines(), 1) if '.get(v[0], "-")' in s]
old = blob("695916e", ".claude/dev/ci_dang_ky_test.py").decode()
now = blob(BASE_OID, ".claude/dev/ci_dang_ky_test.py").decode()
def moi_entry(s):
    tree = ast.parse(s)
    node = next(n.value for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(k, ast.Name) and k.id == "MOI" for k in n.targets))
    value = ast.literal_eval(node)
    return next((k, v) for k, v in value.items() if "canh_tuoi_audit_test.py" in str(k))
entry = moi_entry(now)
regex = re.compile(entry[1])
samples = [(481, 481, 293, 293), (507, 507, 344, 344), (480, 481, 293, 293), (481, 481, 292, 293)]
checks = []
for a, b, c, d in samples:
    sample = f"CA: {a}/{b} dat\nDOT BIEN: {c}/{d} bi giet dung ly do\nTU KIEM PHAN HANG: DAT (5 dot bien)\nTONG: DAT\n"
    matched = bool(regex.search(sample))
    assert matched == (a == b and c == d)
    checks.append({"sample": sample, "matched": matched})
data["MOI"] = {"base": entry, "same_695916e": entry == moi_entry(old), "synthetic_counter_controls": checks}
old_probe = (SRC / "ops/specs/wp1561-r1/do-nen-r4/do_r4.py").read_text()
calls = [n for n in ast.walk(ast.parse(old_probe)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "run_inject" and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == "O2b_viet_d16"]
assert len(calls) == 1 and isinstance(calls[0].args[2], ast.Lambda) and isinstance(calls[0].args[2].body, ast.Constant) and calls[0].args[2].body.value is False
data["O2b_r4_predicate"] = {"sha256": sha(old_probe.encode()), "line": calls[0].lineno, "always_false": True}
for rel in ["AGENTS.md", "CLAUDE.md", "CONTEXT.md", "docs/PROTOCOL_DA_PHIEN.md", ".claude/skills/soan-spec/SKILL.md", ".claude/skills/work-packet/SKILL.md", ".claude/skills/cross-review/SKILL.md",
            "docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md", "docs/adr/0055-tran-loi-goi-codex-len-muoi.md", "docs/adr/0060-dieu-kien-merge-va-moc-ready.md", "docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md"]:
    data["sources"][rel] = {"sha256": sha((SRC / rel).read_bytes())}
for n in (1, 2, 3, 4):
    p = SRC / f"ops/specs/wp1561-r1/reviews/luot-{n}/VERDICT.md"
    data["sources"][str(p.relative_to(SRC))] = {"sha256": sha(p.read_bytes())}
data["limits"] = ["Bam chung minh byte nguon, khong chung minh authority remote con tuoi", "Gio/chi ngan sach lich su va Mission cai r5: chua_do_duoc"]
(OUT / "nguon.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
summary = {k: data[k] for k in ("measured_at_utc", "HEAD", "r4_sha256", "HEAD_spec_matches_r4", "working_spec_matches_r4", "ADR", "rv5_lossy_comparisons", "MOI")}
text = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
(OUT / "do_nguon.out").write_text(text, encoding="utf-8")
print(text, end="")
