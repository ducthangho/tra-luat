"""Đo #2028 trên một clone SẠCH: đặt mode cho nguồn helper B1 rồi chạy `.claude/dev/agy_route_test.py`.

Dùng (gọi qua trình thông dịch, không cần bit thực thi):
  python do_nen.py chay    --clone DIR --mode 0444|0644 --che-do capsh|thuong [--expected-head SHA] [--dot-bien-copy2] [--json OUT]
  python do_nen.py so-sanh --nen NEN.json --ung-vien UV.json

`chay`:
  - kiểm clone (gốc git đúng DIR, HEAD đọc được, khớp --expected-head nếu có, cây sạch kể cả tệp lạ);
  - --dot-bien-copy2: đổi ĐÚNG lời gọi `shutil.copyfile` của câu M1 bên trong `Ban.tao_ban` thành `shutil.copy2`,
    định vị bằng AST, rồi kiểm lại AST và `git diff --numstat` (đúng 1 dòng thêm, 1 dòng bớt, đúng tệp test);
  - đặt mode nguồn `ops/cloud_agent_creds.py`, đọc lại;
  - dò `vuot_dac` NGAY TRONG môi trường chạy test (cùng vỏ capsh hoặc không): tệp 0444 có mở "a" được không;
  - không có --json: chạy trọn tệp test, in nguyên output, in `rc=<n>`, thoát bằng đúng mã ấy (124 khi quá hạn);
  - có --json: chạy TỪNG ID bằng chính `main()` của tệp test (mỗi lần CA hoặc DB chỉ còn một phần tử), ghi JSON
    {sha, os, may, tests:[{id, ket_qua, chi_tiet}]}; ket_qua là passed / failed / skipped.
`so-sanh`: áp M3(a)(b) của ADR-0060 cho hai JSON (nền, ứng viên) và in tập ID bắt buộc dạng K6.
Mã thoát 3 = KHONG_DO_DUOC (dựng sai, không chạy được, output không đọc được). Không bao giờ trả 0 khi chưa đo.
"""
import argparse
import ast
import json
import os
import platform
import re
import shlex
import socket
import stat
import subprocess
import sys
from pathlib import Path

TEP = ".claude/dev/agy_route_test.py"
NGUON = "ops/cloud_agent_creds.py"
M1 = 'shutil.copyfile(nguon_b1, goc / "ops" / "cloud_agent_creds.py")'
M1_DB = 'shutil.copy2(nguon_b1, goc / "ops" / "cloud_agent_creds.py")'
CAPSH = ["capsh", "--drop=cap_dac_override,cap_dac_read_search,cap_fowner", "--"]
RE_TONG = re.compile(r"^agy_route tests: (\d+)/(\d+) ca QUA · (\d+)/(\d+) dot bien GIET$")
HAN = 900


class KhongDo(Exception):
    pass


def chay_lenh(lenh, cwd=None):
    try:
        p = subprocess.run(lenh, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise KhongDo(f"lenh {lenh[0]} hong: {type(e).__name__}: {e}")
    if p.returncode != 0:
        raise KhongDo(f"lenh {' '.join(lenh)} rc={p.returncode}: {p.stderr.strip()[:300]}")
    return p.stdout


def kiem_clone(goc, expected_head):
    top = chay_lenh(["git", "-C", str(goc), "rev-parse", "--show-toplevel"]).strip()
    if Path(top).resolve() != goc.resolve():
        raise KhongDo(f"{goc} khong phai goc git (goc la {top})")
    head = chay_lenh(["git", "-C", str(goc), "rev-parse", "--verify", "HEAD^{commit}"]).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", head):
        raise KhongDo(f"HEAD doc ra khong phai SHA: {head!r}")
    if expected_head and head != expected_head:
        raise KhongDo(f"HEAD {head} khac --expected-head {expected_head}")
    if chay_lenh(["git", "-C", str(goc), "status", "--porcelain=v1", "--untracked-files=all"]).strip():
        raise KhongDo("clone khong sach truoc khi dung")
    for t in (TEP, NGUON):
        if not (goc / t).is_file():
            raise KhongDo(f"thieu {t}")
    return head


def cac_loi_goi(ham, ten_attr):
    return [n for n in ast.walk(ham) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == ten_attr and isinstance(n.func.value, ast.Name) and n.func.value.id == "shutil"]


def tim_tao_ban(cay):
    lop = [n for n in cay.body if isinstance(n, ast.ClassDef) and n.name == "Ban"]
    if len(lop) != 1:
        raise KhongDo(f"lop Ban xuat hien {len(lop)} lan o muc module")
    ham = [n for n in lop[0].body if isinstance(n, ast.FunctionDef) and n.name == "tao_ban"]
    if len(ham) != 1:
        raise KhongDo(f"Ban.tao_ban xuat hien {len(ham)} lan")
    return ham[0]


def dot_bien_copy2(goc):
    p = goc / TEP
    s = p.read_text(encoding="utf-8")
    tb = tim_tao_ban(ast.parse(s))
    goi = cac_loi_goi(tb, "copyfile")
    if len(goi) != 1 or cac_loi_goi(tb, "copy2"):
        raise KhongDo(f"Ban.tao_ban co {len(goi)} loi goi shutil.copyfile va {len(cac_loi_goi(tb, 'copy2'))} shutil.copy2 (can 1 va 0)")
    g = goi[0]
    if g.lineno != g.end_lineno or ast.get_source_segment(s, g) != M1:
        raise KhongDo(f"loi goi copyfile trong tao_ban khong dung nguyen van M1: {ast.get_source_segment(s, g)!r}")
    if s.count(M1) != 1:
        raise KhongDo(f"chuoi M1 xuat hien {s.count(M1)} lan trong tep (can dung 1)")
    dong = s.splitlines(keepends=True)
    i = g.lineno - 1
    if dong[i][g.col_offset:g.end_col_offset] != M1:
        raise KhongDo("vi tri AST khong tro dung chuoi M1")
    dong[i] = dong[i][:g.col_offset] + M1_DB + dong[i][g.end_col_offset:]
    moi = "".join(dong)
    tb2 = tim_tao_ban(ast.parse(moi))
    g2 = cac_loi_goi(tb2, "copy2")
    if cac_loi_goi(tb2, "copyfile") or len(g2) != 1 or ast.get_source_segment(moi, g2[0]) != M1_DB:
        raise KhongDo("sau dot bien Ban.tao_ban khong co dung mot loi goi copy2 nguyen van va khong copyfile")
    p.write_text(moi, encoding="utf-8")
    ns = chay_lenh(["git", "-C", str(goc), "diff", "--numstat"]).strip()
    if ns != f"1\t1\t{TEP}":
        raise KhongDo(f"dot bien doi khac mot dong: {ns!r}")
    them = [ln[1:] for ln in chay_lenh(["git", "-C", str(goc), "diff", "-U0", "--", TEP]).splitlines()
            if ln.startswith("+") and not ln.startswith("+++")]
    if them != [dong[i].rstrip("\r\n")]:
        raise KhongDo(f"dong them khong dung: {them!r}")
    return g.lineno


def dat_mode(goc, mode):
    t = goc / NGUON
    try:
        os.chmod(t, mode)
        st = os.stat(t).st_mode
    except OSError as e:
        raise KhongDo(f"chmod/stat {NGUON} hong: {e}")
    if os.name == "nt":   # Windows chỉ giữ bit ghi (thuộc tính chỉ đọc)
        if bool(st & stat.S_IWRITE) != bool(mode & stat.S_IWUSR):
            raise KhongDo(f"bit ghi doc lai {oct(st)} khac mode xin {oct(mode)}")
    elif stat.S_IMODE(st) != mode:
        raise KhongDo(f"mode doc lai {oct(stat.S_IMODE(st))} khac {oct(mode)}")
    return oct(stat.S_IMODE(st))


def vo(che_do, lenh):
    if che_do == "thuong":
        return lenh
    return CAPSH + ["-c", " ".join(shlex.quote(x) for x in lenh)]


DO_DAC = r"""
import os, sys, tempfile
d = tempfile.mkdtemp(prefix="wp2028-dac-")
t = os.path.join(d, "t")
open(t, "w").close()
os.chmod(t, 0o444)
try:
    open(t, "a").close()
    print("VUOT_DAC=co")
except PermissionError:
    print("VUOT_DAC=khong")
finally:
    os.chmod(t, 0o644)
    os.remove(t)
    os.rmdir(d)
"""


def do_vuot_dac(che_do, py):
    if che_do == "capsh" and os.name == "nt":
        raise KhongDo("che do capsh chi co tren Linux")
    try:
        p = subprocess.run(vo(che_do, [py, "-B", "-c", DO_DAC]), capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise KhongDo(f"khong dung duoc vo {che_do}: {type(e).__name__}: {e}")
    m = re.fullmatch(r"VUOT_DAC=(co|khong)\n", p.stdout)
    if p.returncode != 0 or not m:
        raise KhongDo(f"khong dung duoc vo {che_do}: rc={p.returncode} {p.stderr.strip()[:300]!r}")
    return m.group(1)


THEO_ID = r"""
import contextlib, importlib.util, io, json, sys
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("agy_route_test", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
CA, DB = list(m.CA), list(m.DB)
kq = []
ten_ca = {c.__name__: c for c in CA}
# main() tra ca dich cua dot bien trong CA hien hanh, nen luot dot bien giu dung ca dich (khong co thi CA rong)
for id_, ca, db in [("ca:" + c.__name__, [c], []) for c in CA] + [("dot_bien:" + d[0], [ten_ca[d[3]]] if d[3] in ten_ca else [], [d]) for d in DB]:
    m.CA, m.DB = ca, db
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = m.main()
    kq.append({"id": id_, "rc": rc, "out": buf.getvalue()})
print(json.dumps(kq, ensure_ascii=False))
"""


def phan_loai(muc):
    dong = muc["out"].splitlines()
    tong = [RE_TONG.match(x) for x in dong if RE_TONG.match(x)]
    if len(tong) != 1 or RE_TONG.match(dong[-1]) is None:
        raise KhongDo(f"{muc['id']}: khong co dung mot dong tong o cuoi")
    q, n, g, nd = map(int, tong[0].groups())
    khac = [x for x in dong[:-1]]
    if muc["id"].startswith("ca:"):
        if (n, nd) != (1, 0):
            raise KhongDo(f"{muc['id']}: mau so {n}/{nd} (can 1 ca, 0 dot bien)")
        kq = "passed" if q == 1 and muc["rc"] == 0 and not khac else "failed" if q == 0 and muc["rc"] == 1 and len(khac) == 1 else None
    else:   # luot dot bien chay kem ca dich (xem THEO_ID); ket qua cua ID chi doc tu phan dot bien
        if n > 1:
            raise KhongDo(f"{muc['id']}: mau so ca {n} (can 0 hoac 1)")
        ten = muc["id"].split(":", 1)[1]
        db = [x for x in khac if x.startswith("DOT BIEN ")]
        if nd == 1:
            kq = "passed" if g == 1 and not db else "failed" if g == 0 and len(db) == 1 and db[0].startswith(f"DOT BIEN SONG {ten}: ") else None
        elif nd == 0:
            kq = "skipped" if g == 0 and db == [f"DOT BIEN BO QUA (chi POSIX) {ten}"] else None
        else:
            kq = None
        khac = db
    if kq is None:
        raise KhongDo(f"{muc['id']}: output khong doc duoc: {muc['out']!r}")
    return {"id": muc["id"], "ket_qua": kq, "chi_tiet": khac}


def lenh_chay(a):
    goc = Path(a.clone)
    head = kiem_clone(goc, a.expected_head)
    dong_db = dot_bien_copy2(goc) if a.dot_bien_copy2 else None
    mode = dat_mode(goc, int(a.mode, 8))
    py = sys.executable
    dac = do_vuot_dac(a.che_do, py)
    print(f"head={head} os={platform.system()} mode={mode} che_do={a.che_do} vuot_dac={dac} "
          f"dot_bien_copy2={'dong ' + str(dong_db) if dong_db else 'khong'}", flush=True)
    lenh = [py, "-B", TEP] if not a.json else [py, "-B", "-c", THEO_ID, TEP]
    try:
        p = subprocess.run(vo(a.che_do, lenh), cwd=goc, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=HAN)
    except subprocess.TimeoutExpired as e:
        sys.stdout.write((e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""))
        print("rc=124")
        return 124
    except OSError as e:
        raise KhongDo(f"khong chay duoc tep test: {e}")
    if not a.json:
        sys.stdout.write(p.stdout)
        sys.stdout.write(p.stderr)
        dong = p.stdout.splitlines()
        if p.returncode in (0, 1) and (not dong or not RE_TONG.match(dong[-1])):
            raise KhongDo(f"tep test rc={p.returncode} ma dong cuoi khong phai dong tong")
        print(f"rc={p.returncode}")
        return p.returncode
    if p.returncode != 0:
        raise KhongDo(f"bo chay theo ID rc={p.returncode}: {p.stderr.strip()[-500:]!r}")
    try:
        tho = json.loads(p.stdout)
    except ValueError as e:
        raise KhongDo(f"output bo chay theo ID khong phai JSON: {e}")
    tests = [phan_loai(m) for m in tho]
    if len({t["id"] for t in tests}) != len(tests) or not tests:
        raise KhongDo("tap ID rong hoac trung")
    bao_cao = {"sha": head, "os": platform.system(), "may": socket.gethostname(), "python": platform.python_version(),
               "mode": mode, "che_do": a.che_do, "vuot_dac": dac, "dot_bien_copy2": bool(dong_db), "tests": tests}
    Path(a.json).write_text(json.dumps(bao_cao, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    dem = {k: sum(t["ket_qua"] == k for t in tests) for k in ("passed", "failed", "skipped")}
    print(f"theo ID: {len(tests)} ID · passed {dem['passed']} · failed {dem['failed']} · skipped {dem['skipped']}")
    for t in tests:
        if t["ket_qua"] != "passed":
            print(t["ket_qua"].upper(), t["id"], *t["chi_tiet"])
    rc = 0 if dem["failed"] == 0 else 1
    print(f"rc={rc}")
    return rc


CHI_POSIX = {"dot_bien:R2_loc_phan_biet_hoa_thuong", "dot_bien:R8_bo_kill_truc_tiep"}
CA_MOI = "ca:ragy_tao_ban_nguon_chi_doc"


def lenh_so_sanh(a):
    def doc(p):
        try:
            d = json.loads(Path(p).read_text(encoding="utf-8"))
            ids = [t["id"] for t in d["tests"]]
            kq = {t["id"]: t["ket_qua"] for t in d["tests"]}
        except (OSError, ValueError, KeyError, TypeError) as e:
            raise KhongDo(f"{p}: {e}")
        if not ids or len(set(ids)) != len(ids) or not all(v in ("passed", "failed", "skipped") for v in kq.values()):
            raise KhongDo(f"{p}: tap ID rong, trung ID, hoac ket_qua la")
        return d, kq
    nen, kn = doc(a.nen)
    uv, ku = doc(a.ung_vien)
    loi = []
    for k in ("os", "may", "python", "mode", "che_do", "vuot_dac"):
        if nen.get(k) != uv.get(k):
            loi.append(f"{k} khac nhau: {nen.get(k)!r} / {uv.get(k)!r}")
    if nen.get("dot_bien_copy2") or uv.get("dot_bien_copy2"):
        loi.append("mot luot co dot bien copy2")
    if nen.get("sha") == uv.get("sha"):
        loi.append("nen va ung vien cung SHA")
    if set(ku) != set(kn) | {CA_MOI} or CA_MOI in kn:
        loi.append(f"tap ID ung vien khac nen + {CA_MOI}: thua {sorted(set(ku) - set(kn) - {CA_MOI})} thieu {sorted(set(kn) - set(ku))}")
    bo_qua_mong = CHI_POSIX if uv.get("os") == "Windows" else set()
    for ten, k in (("nen", kn), ("ung vien", ku)):
        bq = {i for i, v in k.items() if v == "skipped"}
        if bq != bo_qua_mong:
            loi.append(f"{ten}: tap skipped {sorted(bq)} khac {sorted(bo_qua_mong)}")
    do_nen = {i for i, v in kn.items() if v == "failed"}
    do_uv = {i for i, v in ku.items() if v == "failed"}
    if not do_uv <= do_nen:
        loi.append(f"M3(b): ID do tren ung vien khong do tren nen: {sorted(do_uv - do_nen)}")
    print(f"nen {nen.get('sha')}: {len(kn)} ID, do {sorted(do_nen)}")
    print(f"ung vien {uv.get('sha')}: {len(ku)} ID, do {sorted(do_uv)}")
    if a.k6:
        bat_buoc = [{"id": i, "ket_qua": v} for i, v in sorted(ku.items()) if i not in bo_qua_mong]
        Path(a.k6).write_text(json.dumps({"sha": uv.get("sha"), "os": uv.get("os"), "tests": bat_buoc}, ensure_ascii=False,
                                         indent=1) + "\n", encoding="utf-8")
        print(f"K6: {len(bat_buoc)} ID bat buoc ghi vao {a.k6}")
    for x in loi:
        print("LECH", x)
    if loi:
        print("rc=1")
        return 1
    print("M3(a)(b): DAT" + ("" if not do_uv else " (co ID do: M3(c) chu kho quyet)"))
    print("rc=0")
    return 0


def main(argv=None):
    for kenh in (sys.stdout, sys.stderr):
        try:
            kenh.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="lenh", required=True)
    c = sub.add_parser("chay")
    c.add_argument("--clone", required=True)
    c.add_argument("--mode", required=True, choices=["0444", "0644"])
    c.add_argument("--che-do", required=True, choices=["capsh", "thuong"])
    c.add_argument("--expected-head")
    c.add_argument("--dot-bien-copy2", action="store_true")
    c.add_argument("--json")
    s = sub.add_parser("so-sanh")
    s.add_argument("--nen", required=True)
    s.add_argument("--ung-vien", required=True)
    s.add_argument("--k6")
    a = ap.parse_args(argv)
    try:
        return lenh_chay(a) if a.lenh == "chay" else lenh_so_sanh(a)
    except KhongDo as e:
        print(f"KHONG_DO_DUOC: {e}")
        print("rc=3")
        return 3


if __name__ == "__main__":
    sys.exit(main())
