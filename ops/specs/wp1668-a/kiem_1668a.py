#!/usr/bin/env python3
"""Phép nghiệm thu độc lập của wp1668-a (đặc tả mục 5, N2 tới N5). Dùng: kiem_1668a.py --kho KHO --nen SHA --ung-vien SHA [--song-song N]
Dựng hai worktree tạm (nền, ứng viên) từ KHO; không ghi vào cây làm việc. Bảng BT chép riêng ở đây, không đọc từ ứng viên.
Ra: mỗi phép một dòng DAT hoặc DO; mỗi dòng nền bị bớt hay đổi một dòng BOT cho reviewer đọc, không tính đạt hay đỏ; dòng cuối
`TONG: DAT` và mã thoát 0 chỉ khi mọi phép đạt."""
import argparse, ast, collections, concurrent.futures, importlib.util, os, pathlib, subprocess, sys, tempfile

sys.dont_write_bytecode = True
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")
P, T = "ops/canh_do_lien_tiep.py", "ops/canh_do_lien_tiep_test.py"
BT = [
    ("K02_run_number_0", "hai_do", 'type(r.get("run_number")) is int and', 'type(r.get("run_number")) is int and r["run_number"] != 0 and'),
    ("K03_hai_null", "null_la_do", '    if _xanh(L2):\n', '    if _xanh(L2) or (L1["conclusion"] is None and L2["conclusion"] is None):\n'),
    ("K04_state_reason_issue_dau", "hoi_phuc_hai_issue", '{"state": "closed", "state_reason": "completed"}', '{"state": "closed", **({"state_reason": "completed"} if n == M[0] else {})}'),
    ("K05_rc_ghi_o_w_cuoi", "tu_canh", '            rc = 2\n', '            rc = 2 if w != DANH_SACH_CANH[-1] else max(rc, 1)\n'),
    ("K06_pull_request_null", "pr_va_user", '"pull_request" in x or ', 'x.get("pull_request") is not None or '),
    ("K11_status_rong_o_L2", "dang_chay_o_giua", '    if L2["status"] != "completed":', '    if L2["status"] not in ("completed", ""):'),
]
DUOC_SUA = {"DOT_BIEN"} | {"ca_" + ca for _, ca, _, _ in BT}  # khối mức tệp được đổi; mọi khối khác giữ nguyên từng byte

def nap(cay, ten):
    sp = importlib.util.spec_from_file_location(ten, pathlib.Path(cay) / T)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

def khoi(cay):
    """[(tên, nguyên văn kể cả decorator)] của mọi khối mức tệp, đúng thứ tự. Chỉ def, class và phép gán đúng một tên là có tên; còn lại tên rỗng."""
    d, ra = (pathlib.Path(cay) / T).read_text(encoding="utf-8").split("\n"), []
    for n in ast.parse("\n".join(d)).body:
        ten = ""
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            ten = n.name
        elif isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            ten = n.targets[0].id
        dau = min([n.lineno] + [x.lineno for x in getattr(n, "decorator_list", ())])
        ra.append((ten, "\n".join(d[dau - 1:n.end_lineno])))
    return ra

def main():
    a = argparse.ArgumentParser()
    for x in ("--kho", "--nen", "--ung-vien"):
        a.add_argument(x, required=True)
    a.add_argument("--song-song", type=int, default=min(4, os.cpu_count() or 1))
    a = a.parse_args()
    git = lambda *x: subprocess.run(["git", "-C", a.kho, *x], check=True, capture_output=True, text=True, encoding="utf-8").stdout
    kq = []
    def phep(ten, dat, them=""):
        kq.append(dat)
        print(("DAT " if dat else "DO  ") + ten, them)
    with tempfile.TemporaryDirectory() as td:
        n, u = td + "/nen", td + "/uv"
        try:
            git("worktree", "add", "-q", "--detach", n, a.nen), git("worktree", "add", "-q", "--detach", u, a.ung_vien)
            tep = git("diff", "--name-only", a.nen, a.ung_vien).split()
            phep("N3 chi doi mot tep", tep == [T], tep)
            kn, ku = khoi(n), khoi(u)
            ngoai = lambda k: [x for x in k if x[0] not in DUOC_SUA]
            la = sorted((t or doan)[:60] for t, doan in set(ngoai(kn)) ^ set(ngoai(ku)))
            phep("N3 khoi ngoai danh muc giu nguyen, dung thu tu", ngoai(kn) == ngoai(ku), la)
            so = collections.Counter(t for t, _ in ku if t)
            la = sorted(t for t in DUOC_SUA if so[t] != 1 or dict(ku)[t].startswith("@"))
            phep("N3 moi khoi duoc sua co dung mot ban, khong decorator", not la, la)
            mn, mu = nap(n, "nen_1668a"), nap(u, "uv_1668a")
            phep("N4 tap ca giu nguyen", list(mn.CA) == list(mu.CA) and len(mu.CA) == 55, len(mu.CA))
            moi = [(t, ca, [(P, cu, m)]) for t, ca, cu, m in BT]
            cho = [t for t, *_ in mn.DOT_BIEN].index("xoa_moi")
            phep("N4 bang dot bien = bang cu + 6 dong dung cho", repr(mu.DOT_BIEN) == repr(mn.DOT_BIEN[:cho] + moi + mn.DOT_BIEN[cho:]), len(mu.DOT_BIEN))
            viec = [("nen", t, ca, s) for t, _, s in moi for ca in mn.CA if ca != "dang_ky"] + [("uv", t, ca, s) for t, ca, s in moi]
            with concurrent.futures.ThreadPoolExecutor(max(1, a.song_song)) as ex:
                ra = list(ex.map(lambda v: (v[0], v[1], v[2], (mn if v[0] == "nen" else mu).chay_dot_bien(v[2], v[3])), viec))
            for t, ca, _ in moi:
                hong = [(r[2], r[3]) for r in ra if r[:2] == ("nen", t) and r[3] != "SONG"]
                phep(f"N5 {t}: moi ca nen SONG", not hong, hong or "")
                phep(f"N2 {t}: ung vien GIET o {ca}", [r[3] for r in ra if r[:2] == ("uv", t)] == ["GIET"])
            for d in git("diff", "-U0", a.nen, a.ung_vien, "--", T).split("\n"):
                if d.startswith("-") and not d.startswith("---"):
                    print("BOT", d[1:])
        finally:
            for x in (n, u):
                subprocess.run(["git", "-C", a.kho, "worktree", "remove", "--force", x], capture_output=True)
    print("TONG:", "DAT" if all(kq) else "DO")
    return 0 if all(kq) else 1

if __name__ == "__main__":
    sys.exit(main())
