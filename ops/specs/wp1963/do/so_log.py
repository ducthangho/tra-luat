"""wp1963: chấm một cặp lượt đo của do.sh. Mã 0 khi mọi dòng là DAT.
Dùng: python3 -B so_log.py [--tu-kiem] <thư mục lượt B> <thư mục lượt T> <log job gate-registry thật trên B> <SHA B> <SHA T>
`--tu-kiem`: làm hỏng bản sao trong bộ nhớ của chính cặp ấy theo từng cách ở HONG, đòi đúng dòng đích TRUOT."""
import json
import re
import sys

NHE = ["ops/nhanh_don_duoc_test.py", ".claude/hooks/pretooluse_guard_test.py", ".claude/hooks/subagent_ghi_detect_test.py", "ops/ci_provenance_test.py"]
CHE_DO = dict(zip(NHE, ["nhe", "nhe", "nhe", "day_du"]))
WP1460 = "wp1460-hop-dong-lenh-kiem-dot-bien"


def doc_tep(tep, ci=False):
    with open(tep, encoding="utf-8", errors="replace") as f:
        return "\n".join(x[29:] if ci else x for x in f.read().splitlines())


def doc(chu):
    d = chu.split("\n")
    kh = [i for i, x in enumerate(d) if x.startswith("CI_DANG_KY_KE_HOACH ")]
    bo, dem = {}, []
    for x in d[kh[-1] + 1:]:
        m = re.match(r"CI_DANG_KY (\S+): (.*)", x)
        if m:
            bo[m[1]], dem = [m[2], *dem], []   # kết luận của bộ, rồi MỌI cặp số n/m và `Ran N tests` bộ ấy in ra, đúng thứ tự
        else:
            dem += re.findall(r"\b\d+/\d+\b|\bRan \d+ tests?\b", x)
    js = json.loads([x for x in d if x.startswith("CI_DANG_KY_THOI_GIAN ")][-1].split(" ", 1)[1])
    return dict(kh=[d[i] for i in kh], bo=bo, N=js["N"], cd={x["duong_dan"]: x["che_do"] for x in js["bo"]}, rc=[x["rc"] for x in js["bo"]],
                ca=[m[1] for m in (re.fullmatch(r"ĐỘT BIẾN (.*): ĐỎ đúng", x) for x in d) if m], lot=sum(x.startswith("ĐỘT BIẾN ") and x.endswith(": LỌT") for x in d),
                bo_qua=[x.split(":")[0] for x in d if x.startswith("BỎ QUA wp1460-")], tong=[x for x in d if x.startswith("TỔNG")][-1:])


def doc_dau(chu):
    m = re.search(r"^sha (\w+) tree (\w+) tep_la (\d+)$", chu, re.M)
    t = re.search(r"^thoi_gian real ([\d.]+) user ([\d.]+) sys ([\d.]+)$", chu, re.M)
    may = chu[m.end():chu.index("\nbat_dau ")]
    return dict(sha=m[1], la=m[3], may=may, giay=float(t[1]), cpu=float(t[2]) + float(t[3]), rc=re.findall(r"^rc (\d+)$", chu, re.M))


def cham(v, sha_b, sha_t):
    db, dt = doc_dau(v["dau_b"]), doc_dau(v["dau_t"])
    B, T, C = doc(v["b"]), doc(v["t"]), doc(v["ci"])
    mong = {**{k: "day_du" for k in B["cd"]}, **CHE_DO}
    chung = [k for k in B["bo"] if B["cd"][k] == C["cd"].get(k)]
    them = sorted(set(T["ca"]) - set(B["ca"]))
    moi = [x for x in them if x.startswith("p1963-")]
    return [
        ("cay", "đúng SHA B và T, cây sạch, cùng công cụ, mã thoát 0", (db["sha"], dt["sha"], db["la"], dt["la"]) == (sha_b, sha_t, "0", "0")
         and db["may"] == dt["may"] and db["rc"] == dt["rc"] == ["0"]),
        ("dat", "hai lượt đều TỔNG: ĐẠT, mọi bộ mã 0, không ca LỌT", all(x["tong"] == ["TỔNG: ĐẠT"] and set(x["rc"]) == {0} and not x["lot"] for x in (B, T))),
        ("luong", "N = 2 ở cả ba log", [B["N"], T["N"], C["N"]] == [2, 2, 2]),
        ("che_do", "dòng kế hoạch trùng, chế độ từng bộ đúng nhóm PR của packet này", B["kh"] == T["kh"] and len(B["kh"]) == 4 and B["cd"] == T["cd"] == mong),
        ("khoi_luong", f"{len(B['bo'])} bộ: cùng thứ tự, kết luận và mọi số đếm ở B và T", list(B["bo"].items()) == list(T["bo"].items())),
        ("khoi_luong_ci", f"{len(chung)} bộ cùng chế độ với CI: mọi số đếm ở B trùng log CI", list(B["bo"]) == list(C["bo"]) and set(B["bo"]) - set(chung) <= set(NHE)
         and all(B["bo"][k] == C["bo"][k] and len(B["bo"][k]) > 1 for k in chung)),
        ("giu_ca", f"không trùng tên ca; T giữ đủ {len(B['ca'])} ca của B", len(set(B["ca"])) == len(B["ca"]) > 0 and len(set(T["ca"])) == len(T["ca"]) and set(B["ca"]) <= set(T["ca"])),
        ("them_ca", f"ca thêm ở T: {len(moi)} ca p1963-* và ca WP1460 mà B bỏ qua có dòng khai", moi and sorted(set(them) - set(moi)) == [WP1460]
         and B["bo_qua"] == ["BỎ QUA " + WP1460] and not T["bo_qua"]),
        ("thoi_gian", f"T bằng {dt['giay'] / db['giay']:.3f} thời gian của B (tối đa 0,90)", dt["giay"] <= 0.90 * db["giay"]),
        ("cpu", f"T bằng {dt['cpu'] / db['cpu']:.3f} CPU giây của B (tối đa 1,10)", dt["cpu"] <= 1.10 * db["cpu"]),
    ], moi


def _nhe(x):   # đúng hình dạng log khi doc_receipt_thu_hoi_test.py chạy ở chế độ con nhẹ: 2/2 thay vì mọi đột biến
    i = x.index("CI_DANG_KY .claude/dev/doc_receipt_thu_hoi_test.py:")
    a = [m for m in re.finditer(r"\b(\d+)/\1\b", x[:i])][-1]
    return x[:a.start()] + "2/2" + x[a.end():]


HONG = [  # (tên, khoá bị làm hỏng, cách làm hỏng, dòng phải TRUOT)
    ("chế độ con nhẹ ở cả B và T", ("b", "t"), _nhe, "khoi_luong_ci"),
    ("chế độ con nhẹ chỉ ở T", ("t",), _nhe, "khoi_luong"),
    ("checkout khác SHA", ("dau_b",), lambda x: re.sub(r"^sha \w{4}", "sha 0000", x, flags=re.M), "cay"),
    ("cây có tệp lạ", ("dau_t",), lambda x: x.replace(" tep_la 0", " tep_la 1"), "cay"),
    ("khác công cụ", ("dau_t",), lambda x: x.replace("ruff 0.17.8", "ruff 0.16.9"), "cay"),
    ("bốn luồng", ("b", "t"), lambda x: re.sub(r'"N": ?2\b', '"N": 4', x), "luong"),
    ("một bộ nhẹ thành đủ", ("b", "t"), lambda x: re.sub(r'("bo": \[.*?"che_do": )"nhe"', r'\1"day_du"', x, count=1), "che_do"),
    ("B cũng chạy ca WP1460", ("b",), lambda x: x.replace("BỎ QUA wp1460-", "bo qua wp1460-"), "them_ca"),
    ("T mất một ca cũ", ("t",), lambda x: re.sub(r"^ĐỘT BIẾN (?!p1963-).*: ĐỎ đúng\n", "", x, count=1, flags=re.M), "giu_ca"),
    ("T có ca LỌT", ("t",), lambda x: x.replace(": ĐỎ đúng\n", ": LỌT\n", 1), "dat"),
]


def main(a):
    tu_kiem = a[:1] == ["--tu-kiem"]
    d_b, d_t, ci, sha_b, sha_t = a[tu_kiem:]
    v = dict(b=doc_tep(d_b + "/chay.txt"), t=doc_tep(d_t + "/chay.txt"), dau_b=doc_tep(d_b + "/dau.txt"), dau_t=doc_tep(d_t + "/dau.txt"), ci=doc_tep(ci, ci=True))
    kq, moi = cham(v, sha_b, sha_t)
    ok = all(x for _, _, x in kq)
    if not tu_kiem:
        for _, chu, x in kq:
            print("DAT" if x else "TRUOT", chu)
        print("p1963:", " ".join(moi))
        return 0 if ok else 1
    print("DAT" if ok else "TRUOT", "nền: cặp chưa làm hỏng")
    for ten, khoa, sua, dich in HONG:
        w = {k: sua(x) if k in khoa else x for k, x in v.items()}
        do = [k for k, _, x in cham(w, sha_b, sha_t)[0] if not x]
        dung = all(w[k] != v[k] for k in khoa) and dich in do
        ok = ok and dung
        print("DAT" if dung else "TRUOT", ten, "->", " ".join(do) or "không dòng nào")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
