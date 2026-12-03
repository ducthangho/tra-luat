#!/usr/bin/env python3
"""Đối chiếu tập cặp oracle với phép đo, số hạng và phạm vi; không approve spec.

Khớp trên bảng oracle của blob đang đọc, đủ toàn bộ token trong backtick.
Không quét toàn kho; ngữ nghĩa ngoài bảng là việc reviewer. Output không băm
phần Bằng chứng r5 để SPEC có thể ghi băm chính output mà không vòng tự tham chiếu.
"""
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

from prepare_base import git

OUT = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve()
SPEC = SRC / "ops/specs/wp1561-r1/SPEC.md"
s = SPEC.read_text()
data = json.loads((OUT / "r5.json").read_text())
old = git(SRC, "show", "9ce341590c255e576f8563084d5675eea6471a83:ops/specs/wp1561-r1/SPEC.md").stdout.decode()

def oracle_pairs(text):
    table = text.split("| ca | fixture", 1)[1].split("**Đếm", 1)[0]
    result = set()
    row_ids = []
    for line in table.splitlines():
        if not line.startswith("| O"):
            continue
        cells = line.split("|")[1:-1]
        assert len(cells) == 5, line
        ids = re.findall(r"\bO\d+(?:-[A-Za-z0-9]+|[a-z])?\b", cells[0])
        row_ids.extend(ids)
        mutants = [n for n in re.findall(r"`([a-z][a-z0-9_]+)`", cells[4]) if n == "t4_khong_danh_gia" or n.startswith(("l1_", "l2_", "l3_", "l4_", "l9_", "q3_", "c1_", "moi_", "nhip_", "rv5_"))]
        result.update((row, m) for row in ids for m in mutants)
    return result, row_ids

expected, row_ids = oracle_pairs(s)
old_pairs, old_ids = oracle_pairs(old)
measured = {(p["row"], p["mutant"]) for p in data["pairs"]}
rv5 = ("O14", "rv5_khong_danh_gia_thanh_khong_dat")
assert expected == measured | {rv5}, {"missing": sorted(expected - measured - {rv5}), "extra": sorted(measured - expected)}
assert len(data["pairs"]) == len(measured) == 69
assert old_pairs <= expected
assert len(old_pairs - {rv5}) == 49
assert len(expected - old_pairs) == 20
assert len({m for _, m in measured}) == 50
assert len({m for _, m in expected} - {m for _, m in old_pairs}) == 16
assert len(row_ids) == len(set(row_ids)) == 28
assert len(set(row_ids) - set(old_ids)) == 5
assert set(data["case_names"]) == set(row_ids) - {"O12a", "O14"}
assert len(set(data["case_names"].values())) == 26
for p in data["pairs"]:
    observation = p["base_point"]
    assert observation["fired"] == (p["row"] not in ("O12b", "O13")), (p["row"], p["mutant"])
    assert p["before"] != p["after"]
    assert [w["rc"] for w in p["contract_witness"]] == [0, 3]
    assert all(w["case"] == data["case_names"][p["row"]] for w in p["contract_witness"])
    if observation["fired"]:
        assert observation["snapshot"], (p["row"], p["mutant"])
    if p["row"] in ("O7", "O8a"):
        assert "chua_do_duoc" in observation["second_injection"]
assert data["counts"]["old_C2_functions"] == 6 and data["counts"]["O14_is_in_C2"]
assert data["counts"]["C2_mutant_case_pairs"] == 11
assert all(o["anchor_reached"] for m in data["controls"]["C2_mutants"].values() for o in m["base_observations"].values())
# Kiểm bản thân phép trích: bỏ một mutant, thêm một mutant, và đổi hậu tố đều
# đổi tập; thêm khoảng trắng quanh token không đổi. Không dựa vào tổng.
sample = "`l3_giu_sha_muon`"
assert sample in s
assert oracle_pairs(s.replace(sample, "mutant-da-bo", 1))[0] != expected
assert oracle_pairs(s.replace(sample, sample + " `l3_moi_sai`", 1))[0] != expected
assert oracle_pairs(s.replace(sample, "`l3_giu_sha_sai`", 1))[0] != expected
assert oracle_pairs(s.replace(sample, "  " + sample + "  ", 1))[0] == expected

for line in old.splitlines()[3:6]:
    assert s.splitlines().count(line) == 1
assert "revision: 5" in s.splitlines()
assert all(f"SP4-F0{i}" in s for i in (1, 2, 3))
# Chỉ sửa SPEC và tệp đo được cấp; không stage/commit.
changed = git(SRC, "diff", "--name-only").stdout.decode().splitlines()
untracked = git(SRC, "ls-files", "--others", "--exclude-standard").stdout.decode().splitlines()
assert all(p == "ops/specs/wp1561-r1/SPEC.md" or p.startswith("ops/specs/wp1561-r1/do-nen-r5/") for p in changed + untracked)
assert not git(SRC, "diff", "--cached", "--name-only").stdout
git(SRC, "diff", "--check")
table_width = None
for line in s.splitlines():
    if line.startswith("|"):
        width = len(line.split("|")) - 2
        if table_width is None:
            table_width = width
        assert width == table_width, line
    else:
        table_width = None

result = {
    "measured_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "contract_sha256_before_evidence_section": hashlib.sha256(s.split("## Bằng chứng r5", 1)[0].encode()).hexdigest(),
    "counts": data["counts"], "oracle_units": len(row_ids), "all_pairs_including_C2_RV5": 81,
    "new_vs_r4": {"case_functions": 5, "mutant_names": 16, "mutant_case_pairs": 20},
    "pairs_match_exactly": True, "base_injections_have_snapshots": True, "parser_controls": "4/4",
    "ADR_lines_unchanged": True, "write_scope_ok": True, "git_diff_check_rc": 0,
    "limits": "khong approve, khong chung minh mutant H; khong kiem day du ngu nghia ngoai bang", "rc": 0}
text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
(OUT / "kiem_spec.json").write_text(text, encoding="utf-8")
(OUT / "kiem_spec.out").write_text(text, encoding="utf-8")
print(text, end="")
