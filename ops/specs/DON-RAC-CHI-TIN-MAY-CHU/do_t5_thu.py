"""Thử thước chấm T5 trên Linux: do_t5_thu.py OPS [MA_NEN]. Dựng mỗi kết cục một thư mục, rồi đòi: công cụ đúng ⇒ rc 0; công cụ hỏng ⇒ rc 3."""
import json, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1])); import don_rac_test as T
g, THUOC = T.g, Path(__file__).with_name("do_t5.py")
NEO = "    if not neo_may_chu(td, p, loai == \"worktree\", wt.get(p)):"


def dung(k, it=False):
    k.nhanh("x"); g(k.mc, "tag", "-am", "x", "chu", "master")
    goc, sach = T.dung_may(k, "sach", "x"); g(goc, "config", "user.name", "t")
    if it:
        return goc, k.t / "giu"
    c = {t: T.dung_may(k, t, "x")[1] for t in ("commit", "the", "giu", "co_wt", "hong", "hong_khop", "moi", "moi_rieng")}
    for t in ("commit", "giu", "co_wt", "hong", "moi_rieng"):
        g(c[t], "commit", "-q", "--allow-empty", "-m", "rieng " + t)
    g(c["the"], "tag", "-am", "x", "rieng", "HEAD"); g(c["co_wt"], "worktree", "add", "-q", "--detach", k.t / "phu")
    for t in ("wt_sach", "wt_rieng"):
        c[t] = k.t / t; g(goc, "worktree", "add", "-q", "--detach", c[t], "origin/x")
    g(c["wt_rieng"], "update-ref", "refs/worktree/a", g(c["wt_rieng"], "commit-tree", "-m", "r", "HEAD^{tree}"))
    for t in ("hong", "hong_khop"):
        (c[t] / ".git" / "HEAD").unlink()
    g(goc, "config", "core.worktree", c["hong_khop"])
    (goc / "work" / "thuong").mkdir(); (goc / "work" / "ln").symlink_to(sach)
    for t, p in c.items():
        if t not in ("moi", "moi_rieng"):
            T.lam_cu(p)
    for t in ("moi", "moi_rieng"):
        (c[t] / "a").touch()
    (k.t / "giu").write_text(str(c["giu"]) + "\n", encoding="utf-8")
    return goc, k.t / "giu"


def chay(ten, ma, mong, thuoc=None, it=False):
    T.MA["don_rac"] = ma
    with T.kho() as k:
        goc, giu = dung(k, it)
        rc, d, e = T.chay_may(k, goc, giu=giu if giu.exists() else None, rc_mong=None)
        if d is None:
            raise RuntimeError(f"{ten}: công cụ dừng rc={rc} {e[-300:]}")
        bn = k.t / "bn_t5.json"; bn.write_text(json.dumps(d), encoding="utf-8")
        g(k.t, "clone", "-q", "--mirror", k.mc, k.t / "moi.git")
        r = subprocess.run([sys.executable, "-B", thuoc or THUOC, bn, k.t / "moi.git"], capture_output=True, text=True)
        print("ok " if r.returncode == mong else "SAI", ten, "rc", r.returncode, r.stdout.strip().splitlines()[-1:], r.stderr[-300:])
        if ten == "cong_cu_dung":
            print(r.stdout.replace(str(k.t), "<t>"))


def sua(goc, a, b, t):
    s = goc.read_text(encoding="utf-8"); assert s.count(a) == 1, (a, s.count(a))
    p = Path(tam, t); p.write_text(s.replace(a, b), encoding="utf-8"); return p


import tempfile, shutil
with tempfile.TemporaryDirectory() as tam:
    M = T.MA["don_rac"]; shutil.copy(M.with_name("lease_publish.py"), tam)
    chay("cong_cu_dung", M, 0)
    chay("bo_neo", sua(M, NEO, "    if False:", "a.py"), 3)
    chay("neo_giu_het", sua(M, NEO, "    if True:", "b.py"), 3)
    chay("khong_du_hai_cot", M, 4, it=True)
    chay("hong_bi_ghi_giu", sua(M, 'bn.them("thu_muc", p, "khong_do_duoc", ma="D8.neo", ghi_chu="không đọc được HEAD")', 'bn.them("thu_muc", p, "giu", ma="D8.neo")', "c.py"), 3)
    chay("thuoc_bo_ghim", M, 3, thuoc=sua(THUOC, '["git", f"--git-dir={d}", *a]', '["git", *(["-C", Path(d).parent] if Path(d).name == ".git" else [f"--git-dir={d}"]), *a]', "t.py"))
    if len(sys.argv) > 2:
        p = Path(tam, "nen.py"); shutil.copy(sys.argv[2], p); chay("ma_nen", p, 3)
