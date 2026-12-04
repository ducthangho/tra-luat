"""Preserve complete content-key comparisons and every non-killed candidate row."""
import collections
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys

S = Path(__file__).resolve().parents[2]
O = S / "out"
Q = O / "quet"
D = Q / "doi-chieu-bon-moc"
D.mkdir(exist_ok=True)
head = "9e1e3cb"
summary = []
matches = collections.defaultdict(list)
candidate = None
for base in ["f40e2f4", "4ff8491", "7991e83", "b866b42", "432b8cb"]:
    sys.argv = [str(O / "cong_cu/so_quet.py"), str(Q / base), str(Q / "ma" / (base + ".py")),
                str(Q / head), str(Q / "ma" / (head + ".py"))]
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        values = runpy.run_path(sys.argv[0])
    text = stream.getvalue()
    (D / ("so-" + base + ".txt")).write_text(text)
    a, b, ka, kb = (values[k] for k in ["a", "b", "ka", "kb"])
    candidate = (b, kb)
    regressions = [x for x in text.splitlines() if x.startswith("DOI_HANG\tGIET -> ")]
    count_changes = [x for x in text.splitlines() if x.startswith("SO_LUONG_LECH\t")]
    unique_nonkill = [{"key": k, "mutations": v} for k, v in b.items() if k not in a and any(x[1] != "GIET" for x in v)]
    summary.append({"base": base, "head": head, "common_keys": len(a.keys() & b.keys()),
                    "base_rows": len(ka), "head_rows": len(kb), "regressions": regressions,
                    "multiplicity_changes": count_changes, "unique_nonkill": unique_nonkill,
                    "base_only_rows": sum(len(v) for k, v in a.items() if k not in b),
                    "unmatched_op_function_keys": values["mo_coi"], "log": str((D / ("so-" + base + ".txt")).relative_to(O))})
    for key in a.keys() & b.keys():
        for mid, rank, _ in b[key]:
            matches[mid].append({"milestone": base, "matching_mutations": a[key]})

b, kb = candidate
nonkill = []
for key, variants in b.items():
    for mid, rank, _ in variants:
        if rank == "GIET":
            continue
        refs = matches[mid]
        if any(x["milestone"] == "f40e2f4" for x in refs):
            reason = "Có đối ứng theo nội dung từ immutable baseline f40e2f4; nợ có sẵn, giữ nguyên hạng."
        elif mid.startswith("g:_thu_muc_dung_ten:"):
            reason = "Tương đương đã khai từ lượt 1: chuỗi NUL thêm ~; đường dẫn có NUL vẫn không thể là tên tệp hợp lệ."
        elif mid.startswith("j1:chon_provenance:"):
            reason = "Tương đương đã khai từ lượt 1: is not None → != None trên kết quả nội bộ ở nhánh này."
        else:
            reason = "CẦN XÉT: không có đối ứng từ base và không nằm trong hai tương đương đã khai."
        nonkill.append({"id": mid, "classification": rank, "content_key": key, "reason": reason,
                        "matching_milestones": refs, "result": kb[mid]})

(D / "tong.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
(D / "khong-GIET.json").write_text(json.dumps(nonkill, ensure_ascii=False, indent=2) + "\n")
for x in summary:
    print(x["base"], "common", x["common_keys"], "GIET->khac", len(x["regressions"]),
          "multiplicity changes", len(x["multiplicity_changes"]), "unique nonkill", len(x["unique_nonkill"]))
print("NON_GIET", len(nonkill), dict(collections.Counter(x["classification"] for x in nonkill)))
print("NEEDS_EXAMINATION", [x["id"] for x in nonkill if x["reason"].startswith("CẦN")])
if any(x["regressions"] or x["multiplicity_changes"] for x in summary):
    sys.exit(1)
if any(x["reason"].startswith("CẦN") for x in nonkill):
    sys.exit(2)
