#!/usr/bin/env python3
"""Phép thử CHẠY ĐƯỢC cho các mục TUONG_DUONG của dot-a-rang r2 (bảng 27 ID tương đương; 3 ID được giết).

Dựng một bản module có ĐO tại đúng vị trí của từng đột biến SONG: tại vị trí ấy tính CẢ biểu thức gốc lẫn biểu thức đột biến, ghi số lần
được tính và số lần HAI VẾ KHÁC NHAU, rồi trả vế gốc (hành vi module không đổi). Chạy mọi ca `CA` của tệp test với
GATE_OUTPUT_DOI_CHIEU_MA trỏ bản có đo (cả tiến trình con CLI cũng nạp bản ấy). Một vị trí 0 lượt tính ⇒ phép đo KHÔNG ĐO ĐƯỢC ⇒ rc 1.
Đột biến `e:error:393:25` (SystemExit(2)→3) không có biểu thức so được: đo bằng main() và CLI trên bản gốc vs bản đột biến.

Dùng: python3 -B do_tuong_duong.py <thu_muc_kho> <ra.json>
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

KHO, RA = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
MOD = (KHO / "ops/gate_output_doi_chieu.py").read_text(encoding="utf-8")
TEST = KHO / "ops/gate_output_doi_chieu_test.py"

DAU = '''
import atexit as _ax, os as _os, json as _js
_DEM = {}
def _so(k, a, b):
    _n = lambda x: (x.span(), x.groups()) if hasattr(x, 'groups') else x
    d = _DEM.setdefault(k, [0, 0]); d[0] += 1; d[1] += _n(a) != _n(b)
    return a
@_ax.register
def _ghi_dem():
    p = _os.environ.get("DO_TUONG_DUONG_RA")
    if p:
        with open(p, "a", encoding="utf-8") as f:
            f.write(_js.dumps(_DEM) + "\\n")
'''
# (id trong tồn kho, neo gốc, bản có đo) — neo phải xuất hiện ĐÚNG MỘT lần
SUA = [
    ("i7:doc_danh_gia:77:16", "        if j := RE_JOB.fullmatch(d):\n",
     "        if j := _so('i7_66', RE_JOB.fullmatch(d), RE_JOB.match(d)):\n"),
    ("j1:_la_so:96:11 + kho:identity_85_11", "    return type(x) is int\n", "    return _so('j1_85', type(x) is int, type(x) == int)\n"),
    ("j1:doc_danh_gia:83:43", '{"v3": s.re is RE_SKIP_V3}', '{"v3": _so("j1_72", s.re is RE_SKIP_V3, s.re == RE_SKIP_V3)}'),
    ("j1:_kiem_tep:185:7 + kho:identity_126_7", "    if d is None:\n        return \"not_measured\", ly\n",
     "    if _so('j1_126', d is None, d == None):\n        return \"not_measured\", ly\n"),
    ("k3:_kiem_tep:187:7 + h2:BO_SINH", '    if d["bo_sinh"] not in BO_SINH:\n',
     '    if _so("h2_BO_SINH", _so("k3_128", d["bo_sinh"] not in BO_SINH, not any(_p_ in (d["bo_sinh"]) for _p_ in BO_SINH)),'
     ' d["bo_sinh"] not in {**BO_SINH, "~them~": "v1"}):\n'),
    ("j1:_kiem_tep:190:7 + kho:identity_131_7", "    if y is None:\n", "    if _so('j1_131', y is None, y == None):\n"),
    ("j1:_kiem_tep:221:11 + kho:identity_154_11", "        if (q := P.get(k)) is None:\n",
     "        if _so('j1_154', (q := P.get(k)) is None, q == None):\n"),
    ("r11_consumer_ascii_conclusion", 'q.get("conclusion") != j["conclusion"]',
     '_so("r11", q.get("conclusion") != j["conclusion"], (q.get("conclusion") != j["conclusion"] or not j["conclusion"].isascii()))'),
    ("h2:PHI_LOI_KHAI", "c not in PHI_LOI_KHAI", "_so('h2_PHI', c not in PHI_LOI_KHAI, c not in PHI_LOI_KHAI | {'~them~'})"),
    ("h2:TOKEN + i4:RE_TOKEN", "    return m[1] if m and m[1] in TOKEN else None\n",
     "    m4 = _RE_TOKEN_I4.match(gia_tri.casefold()) if isinstance(gia_tri, str) else None\n"
     "    r0 = m[1] if m and m[1] in TOKEN else None\n"
     "    _so('i4', r0, m4[1] if m4 and m4[1] in TOKEN else None)\n"
     "    _so('h2_TOKEN', r0, m[1] if m and m[1] in TOKEN | {'~them~'} else None)\n    return r0\n"),
    ("j1:kiem_mien:340:25 + kho:identity_262_25", "if head is not None else", "if _so('j1_264', head is not None, head != None) else"),
    ("j1:kiem_ho_so:349:11 + kho:identity_271_11", "        if (tk := token(v)) is None:\n",
     "        if _so('j1_273', (tk := token(v)) is None, tk == None):\n"),
    ("j1:kiem_ho_so:363:19 + kho:identity_285_19", "                if (p := _tep_trong(thu_muc, t)) is None:\n",
     "                if _so('j1_287', (p := _tep_trong(thu_muc, t)) is None, p == None):\n"),
]
SUA += [
    ("j1:chon_provenance:160:77", "lambda n: _tep_trong(thu_muc, n) is not None", "lambda n: _path_so('j1_160', _tep_trong(thu_muc, n))"),
    ("j1:kiem_v4:384:51", "if p is not None else (None, [])", "if _path_so('j1_384', p) else (None, [])"),
    ("j1:kiem_v4:385:15", 'if d is None or BO_SINH.get(d["bo_sinh"]) != "v4":', 'if _so("j1_385", d is None, d == None) or BO_SINH.get(d["bo_sinh"]) != "v4":'),
]
DAU += "\ndef _path_so(k, p):\n    return _so(k, p is not None, p != None)\n"

RE_TOKEN_GOC = 'RE_TOKEN = re.compile(r"[ \\t]*([a-z_]+)(?=$|[ \\t—\\-:(,.;])")\n'


DOI_CHUNG = len(sys.argv) > 3 and sys.argv[3] == '--doi-chung'
if DOI_CHUNG:
    SUA.append(("doi-chung-RE_DAU", "    if not (m := RE_DAU.fullmatch(dong[0])):\n",
                "    if not (m := _so('doi_chung', RE_DAU.fullmatch(dong[0]), RE_DAU.match(dong[0]))):\n"))


def dung():
    s = MOD
    assert s.count(RE_TOKEN_GOC) == 1, "neo RE_TOKEN"
    s = s.replace(RE_TOKEN_GOC, RE_TOKEN_GOC + RE_TOKEN_GOC.replace("RE_TOKEN =", "_RE_TOKEN_I4 =").replace("[a-z_]+", "[a-z_]*"))
    for ten, cu, moi in SUA:
        assert s.count(cu) == 1, f"neo {ten}: {s.count(cu)}"
        s = s.replace(cu, moi)
    dong = s.split("\n")
    vi_tri = next(i for i, d in enumerate(dong) if d.startswith("from pathlib import"))
    return "\n".join(dong[:vi_tri + 1] + DAU.split("\n") + dong[vi_tri + 1:])


CHAY = r'''
import sys, importlib.util
spec = importlib.util.spec_from_file_location("godc_test", sys.argv[1])
m = importlib.util.module_from_spec(spec); sys.modules["godc_test"] = m; spec.loader.exec_module(m)
xau = [(t, m.chay_ca(t)) for t in m.CA if not __import__('os').environ.get('DOI_CHUNG') or t.startswith('a103_')]
print("CA_XAU", [(t, r) for t, r in xau if r[0]])
print("CA_TONG", len(xau))
'''


def do_exit():
    """e:error:393:25: rc của main() và của CLI trên bản gốc vs bản SystemExit(3) — mọi đường lỗi tham số."""
    db = MOD.replace("        raise SystemExit(2)\n", "        raise SystemExit(3)\n")
    assert db != MOD
    kq = []
    with tempfile.TemporaryDirectory() as t:
        for ten, src in (("goc", MOD), ("db", db)):
            (Path(t) / ten).mkdir()
            (Path(t) / ten / "module.py").write_text(src, encoding="utf-8")
        for argv in ([], ["--x"], ["kiem-tep"], ["kiem-tep", "a"], ["kiem-tep", "a", "--provenance"], ["kiem-ho-so"], ["la"],
                     ["kiem-tep", "a", "--provenance", "b", "--x"], ["-h"], ["kiem-tep", "-h"]):
            r = [subprocess.run([sys.executable, "-B", str(Path(t) / ten / "module.py"), *argv], capture_output=True, text=True)
                 for ten in ("goc", "db")]
            kq.append({"argv": argv, "rc": [x.returncode for x in r], "out_khop": r[0].stdout == r[1].stdout,
                       "err_khop": r[0].stderr == r[1].stderr})
    return kq


def main():
    with tempfile.TemporaryDirectory() as t:
        ma, ra = Path(t) / "gate_output_doi_chieu.py", Path(t) / "dem.jsonl"
        ma.write_text(dung(), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", "-c", CHAY, str(TEST)], capture_output=True, text=True, cwd=KHO,
                           env=dict(os.environ, GATE_OUTPUT_DOI_CHIEU_MA=str(ma), DO_TUONG_DUONG_RA=str(ra), PYTHONDONTWRITEBYTECODE="1", DOI_CHUNG="1" if DOI_CHUNG else ""))
        tong = {}
        for dong in (ra.read_text().splitlines() if ra.exists() else []):
            for k, (n, lech) in json.loads(dong).items():
                tong.setdefault(k, [0, 0]); tong[k][0] += n; tong[k][1] += lech
    can = ["i7_66", "j1_85", "j1_72", "j1_126", "k3_128", "h2_BO_SINH", "j1_131", "j1_154", "r11", "h2_PHI", "i4", "h2_TOKEN", "j1_264", "j1_273", "j1_287", "j1_160", "j1_384", "j1_385"]
    ex = do_exit()
    ket = {"stdout_cuoi": r.stdout[-2000:], "rc_con": r.returncode, "dem": tong,
           "vang": [k for k in can if tong.get(k, [0])[0] == 0], "lech": {k: v for k, v in tong.items() if v[1]},
           "exit": ex, "exit_lech": [x for x in ex if x["rc"][0] != x["rc"][1] or not x["out_khop"] or not x["err_khop"]]}
    ok = r.returncode == 0 and "CA_XAU []" in r.stdout and not ket["vang"] and not ket["lech"] and not ket["exit_lech"]
    if DOI_CHUNG:
        ok = r.returncode == 0 and "CA_XAU []" in r.stdout and tong.get("doi_chung", [0, 0])[1] > 0
    ket["ok"] = ok
    RA.write_text(json.dumps(ket, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: ket[k] for k in ("rc_con", "dem", "vang", "lech", "exit_lech", "ok")}, ensure_ascii=False))
    print(r.stdout[-600:])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
