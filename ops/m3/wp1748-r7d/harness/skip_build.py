#!/usr/bin/env python3
"""skip_build.py - gop danh sach niem phong r7 cho mot SHA: AST (skip_gen.py) + do r6 (skip_c.py) + ba ID cu (quyet dinh r7 muc 3).

dung: skip_build.py --repo R --key B|T --r6 r6_table.tsv --out skip/<key>.json   (chay trong container, khong tren may dich)"""
import json, os, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
BA_ID_CU = [
    dict(kind="pl", id="r812_nguoi_giu_dau_cheo_nguoc", platform="windows", cause="OSError",
         reason="BoQua: đột biến bỏ thay dấu chéo ngược tương đương trên Windows"),
    dict(kind="pl", id="r812_r6_receipt_native", platform="windows", cause="OSError",
         reason="BoQua: tên tệp byte native (surrogateescape) chỉ có trên POSIX"),
    # Ly do chua duong dan thu muc tam cua don vi: so khop bang khuon `reason_prefix + repr(<thu muc don vi> + reason_suffix)`.
    dict(kind="pl", id="bien_nhan_sha256_root_xuong_dong_dem_MOT", platform="windows", cause="OSError",
         reason_prefix="BoQua: nền từ chối tên thư mục có xuống dòng: [WinError 123] The filename, directory name, or volume label syntax is incorrect: ",
         reason_suffix="\\bien_nha-a56a778c14b519f8\\bnsha256\nroot", reason=None),
]


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or set(d) != {"--repo", "--key", "--r6", "--out"}:
        raise SystemExit(2)
    py, env = sys.executable, dict(os.environ)
    with tempfile.TemporaryDirectory() as td:
        a, c = os.path.join(td, "a.json"), os.path.join(td, "c.json")
        subprocess.run([py, "-I", "-B", "-W", "ignore", os.path.join(H, "skip_gen.py"), "--repo", d["--repo"], "--out", a], check=True, env=env)
        subprocess.run([py, "-I", "-B", os.path.join(H, "skip_c.py"), "--repo", d["--repo"], "--r6", d["--r6"], "--key", d["--key"],
                        "--out", c, "--ast", a], check=True, env=env)
        A, C = json.load(open(a)), json.load(open(c))
    if A["sha"] != C["sha"] or C["khong_truy_duoc"]:
        raise SystemExit("skip_build: lech SHA hoac co ID khong truy duoc")
    rows = [dict(r, nguon="ast") for r in A["rows"]] + C["rows"]
    src = open(os.path.join(d["--repo"], ".claude", "dev", "packet_loop_test.py"), encoding="utf-8").read()
    for r in BA_ID_CU:
        mau = r["reason"][len("BoQua: "):] if r["reason"] else "nền từ chối tên thư mục có xuống dòng: {ex}"
        if mau not in src:
            raise SystemExit(f"skip_build: khong thay ly do cua {r['id']} trong ma SHA")
        rows.append(dict(r, file=".claude/dev/packet_loop_test.py", line=src[:src.index(mau)].count("\n") + 1,
                         cond='os.name == "nt"' if r["reason"] else "mkdir ten co LF nem OSError", nguon="ba_id_cu"))
    keys = [(r["kind"], r["id"], r["platform"]) for r in rows]
    if len(keys) != len(set(keys)):
        raise SystemExit("skip_build: trung ID")
    doc = dict(schema="wp1748_m3_skiplist.v2", sha=A["sha"], rows=sorted(rows, key=lambda r: (r["platform"], r["kind"], r["id"])))
    with open(d["--out"], "wb") as f:
        f.write((json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8"))
    print(d["--key"], len(rows), "dong:", {n: sum(r["nguon"] == n for r in rows) for n in ("ast", "do_r6", "ba_id_cu")})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
