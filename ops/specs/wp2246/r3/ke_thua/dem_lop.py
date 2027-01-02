"""Dựng lại bảng lớp kế thừa của wp2246 theo ADR-0069 Q3, Q4 từ verdict_lop.v1 đặt cạnh tệp này. Một lần = một cặp (loai, luot) có ket_luan khác approve mà lớp có finding.
Gốc là bảng vào wp2065 (đặc tả wp2065 r3, mục hinh_dang_ke_thua, commit 23f1ef85 của nhánh ops/wp2195-spec-r1; PR #2223). Lớp đủ hai lần ở packet trước thì vào packet sau là đúng hai."""
import glob, json, os
D = os.path.dirname(os.path.abspath(__file__))
VAO_2065 = ("acceptance-observation", "review-scope-invariant", "spec-ref-acceptance-coverage", "baseline-population-evidence", "windows-m3-evidence", "spec-ref-source-semantics")


def lan(tep_ds, packet):
    dem = {}
    for t in sorted(tep_ds):
        v = json.load(open(t, encoding="utf-8"))
        assert v["schema"] == "verdict_lop.v1" and v["packet_id"] == packet, t
        if v["ket_luan"] == "approve":   # Q4 mục 1: lượt approve không tính là lần xuất hiện
            continue
        for f in v["findings"]:
            dem.setdefault(f["class_slug"], {}).setdefault((v["loai"], v["luot"]), []).append(f["id"])
    return dem


vao = dict.fromkeys(VAO_2065, 2)
for packet, ds in (("wp2065", glob.glob(f"{D}/wp2065-*.json")), ("wp2195", glob.glob(f"{D}/wp2195-*.json")), ("wp2246", glob.glob(f"{D}/../../review/verdict_lop/*.json"))):
    dem = lan(ds, packet)
    print(f"== {packet}: {len(ds)} verdict")
    tong = {c: vao.get(c, 0) + len(dem.get(c, {})) for c in {**vao, **dem}}
    for c, n in tong.items():
        ct = "; ".join(f"{k[0]}-{k[1]}: {','.join(v)}" for k, v in dem.get(c, {}).items())
        print(f"{c:34} vào {vao.get(c, 0)} + {len(dem.get(c, {}))} = {n}  {ct}{'  CẦN SỔ' if n >= 3 and c in dem else ''}{'  DỪNG CỨNG' if n >= 5 else ''}")
    vao = {c: 2 for c, n in tong.items() if n >= 2}
