"""wp2191: cột quyết định là `luat_b` (tập commit = giao của `rev-list --ancestry-path B..M` và `rev-list H..M`); hai ca d1, d2 là phản chứng của review wp2182 lượt 3, B ghi tường minh. Bản gốc (r3 của wp2182):
r3: cột quyết định là `luat_b` (luật B của đặc tả r3); các cột nen, r1, r2, r2b, r3 (r2b ∧ luật B), r3a giữ để so. rc 0 khi luat_b đúng mọi ca và mỗi đột biến đổi màu ít nhất một ca.
Thử thiết kế K2 r2 trên kho git nhỏ dựng tại chỗ: so `<wf>` theo từng cạnh cha thứ nhất của nhánh đích.
Dùng: python3 k2_canh.py <thư mục tạm rỗng>. In một dòng mỗi ca: tên, kết quả mã nền, kết quả r1 (--first-parent kèm đường dẫn),
kết quả r2, kỳ vọng; dòng cuối `K2_CANH: <đạt>/<tổng>`. Không đụng kho thật."""
import os
import subprocess
import sys
from pathlib import Path

WF = "ci.yml"
GOC = Path(sys.argv[1]).resolve()
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
       "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


def g(w, *a, ok=True):
    r = subprocess.run(["git", "-C", str(w), *a], capture_output=True, env=ENV)
    if ok and r.returncode:
        raise SystemExit(f"git {a}: {r.stderr.decode()}")
    return r


def out(w, *a):
    return g(w, *a).stdout.decode().strip()


def cm(w, ten, noi_dung=None, tep=WF):
    (w / tep).write_text(noi_dung if noi_dung is not None else ten + "\n")
    g(w, "add", tep), g(w, "commit", "-qm", ten)
    return out(w, "rev-parse", "HEAD")


def nen(w, h, m):  # mã nền 60404e6
    return "chan" if out(w, "rev-list", "-n", "1", "--full-history", f"{h}..{m}", "--", WF) else "dat"


def r1(w, h, m):
    return "chan" if out(w, "rev-list", "-n", "1", "--first-parent", f"{h}..{m}", "--", WF) else "dat"


def r2(w, h, m):
    mb = out(w, "merge-base", "--all", h, m).split()
    if len(mb) != 1:
        return "khong_do_duoc"
    chuoi = out(w, "rev-list", "--first-parent", f"{h}..{m}").split()
    if not chuoi:
        return "dat"
    if out(w, "rev-parse", f"{chuoi[-1]}^1") != mb[0]:
        return "khong_do_duoc"  # nguồn gốc: chuỗi cha thứ nhất không đi qua tổ tiên chung
    for c in chuoi:
        rc = g(w, "diff", "--quiet", "--no-ext-diff", f"{c}^1", c, "--", WF, ok=False).returncode
        if rc == 1:
            return "chan"
        if rc != 0:
            return "khong_do_duoc"
    return "dat"


def blob(w, c):
    return out(w, "ls-tree", c, "--", WF)  # rỗng khi vắng; so cả mode lẫn blob


def r2b(w, h, m):
    """Mọi commit C trong h..m (không lọc đường dẫn). C trên chuỗi cha thứ nhất: khác C^1 ở WF thì chặn. C ngoài chuỗi: khác C^1 thì
    chỉ tha khi C là commit gộp và WF của C bằng WF của một cha khác (gộp chỉ lấy lại phiên bản đã có)."""
    chuoi = set(out(w, "rev-list", "--first-parent", f"{h}..{m}").split())
    for dong in out(w, "rev-list", "--parents", f"{h}..{m}").splitlines():
        c, *cha = dong.split()
        if not cha:
            return "khong_do_duoc"
        b = blob(w, c)
        if b == blob(w, cha[0]):
            continue
        if c in chuoi or not any(b == blob(w, p) for p in cha[1:]):
            return "chan"
    return "dat"


def r3(w, h, m, b=None):
    """r2b ∧ (mọi C trong h..m có B là tổ tiên: ban(C) == ban(B)). B mặc định = cha thứ nhất của H."""
    b = b or out(w, "rev-parse", f"{h}^1")
    k = r2b(w, h, m)
    if k != "dat":
        return k
    bb = blob(w, b)
    for c in out(w, "rev-list", f"{h}..{m}").split():
        if g(w, "merge-base", "--is-ancestor", b, c, ok=False).returncode == 0 and blob(w, c) != bb:
            return "chan"
    return "dat"


def r3a(w, h, m, b=None):  # chi dieu kien B, khong r2b
    b = b or out(w, "rev-parse", f"{h}^1")
    bb = blob(w, b)
    for c in out(w, "rev-list", f"{h}..{m}").split():
        if g(w, "merge-base", "--is-ancestor", b, c, ok=False).returncode == 0 and blob(w, c) != bb:
            return "chan"
    return "dat"


def luat_b(w, h, m, b=None, bien=None):
    """r3 M1: mọi C trong `rev-list --ancestry-path B..m ^h` phải có ban(C) == ban(B). bien = tên đột biến."""
    b = b or out(w, "rev-parse", f"{h}^1")
    bb = blob(w, b)
    if bien == "chi_hai_dau":
        return "chan" if blob(w, m) != bb else "dat"
    if bien == "bo_ancestry":
        ds = out(w, "rev-list", f"{h}..{m}").split()
    elif bien == "quay_lai_lenh_gop":
        ds = out(w, "rev-list", "--ancestry-path", f"{b}..{m}", f"^{h}").split()
    else:
        tap_h = set(out(w, "rev-list", f"{h}..{m}").split())
        ds = [c for c in out(w, "rev-list", "--ancestry-path", f"{b}..{m}").split() if c in tap_h]
    for c in ds:
        if bien == "bo_commit_gop" and len(out(w, "rev-list", "--parents", "-n", "1", c).split()) > 2:
            continue
        x = blob(w, c)
        if bien == "chi_blob":
            x, y = x.split()[2:3], bb.split()[2:3]
        else:
            y = bb
        if bien == "tha_vang" and not x:
            continue
        if x != y:
            return "chan"
    return "dat"


BIEN = ["chi_hai_dau", "bo_ancestry", "bo_commit_gop", "chi_blob", "tha_vang", "quay_lai_lenh_gop"]


def kho(ten):
    w = GOC / ten
    w.mkdir()
    g(w, "init", "-q", "-b", "master")
    return w


CA = []


def ca(ky_vong):
    def d(f):
        CA.append((f.__name__, f, ky_vong))
        return f
    return d


@ca("dat")
def a1_gop_master_vao_nhanh_phu():  # hình dạng #2182
    w = kho("a1"); cm(w, "v1"); s0 = out(w, "rev-parse", "HEAD"); cm(w, "v2")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "side", s0); cm(w, "s", tep="s.txt"); g(w, "merge", "-q", "--no-edit", "master")
    g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--no-ff", "--no-edit", "side")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def a2_ours():
    w = kho("a2"); cm(w, "v1"); l2 = out(w, "rev-parse", "HEAD"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "side", l2); cm(w, "s"); g(w, "checkout", "-q", "master"); cm(w, "o", tep="o.txt")
    g(w, "merge", "-q", "-s", "ours", "--no-edit", "side")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def a3_doi_roi_doi_lai():
    w = kho("a3"); cm(w, "v1"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "v2"); cm(w, "lai", "v1\n")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def a4_gop_thuong_tai_bien():  # phản chứng F02 của Codex lượt 1
    w = kho("a4"); cm(w, "v1"); b = out(w, "rev-parse", "HEAD"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "side", b); cm(w, "v2"); g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--no-ff", "--no-edit", "side")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def a4b_gop_thuong_co_commit_khac():
    w = kho("a4b"); cm(w, "v1"); b = out(w, "rev-parse", "HEAD"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "side", b); cm(w, "v2"); g(w, "checkout", "-q", "master"); cm(w, "o", tep="o.txt")
    g(w, "merge", "-q", "--no-ff", "--no-edit", "side")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def a4c_fast_forward():
    w = kho("a4c"); cm(w, "v1"); b = out(w, "rev-parse", "HEAD"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "side", b); cm(w, "v2"); g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--ff-only", "side")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def a5_ff_toi_gop_dao_cha():  # phản chứng F03 của Codex lượt 1
    w = kho("a5"); cm(w, "v1"); s0 = out(w, "rev-parse", "HEAD"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "v2"); cm(w, "lai", "v1\n")
    g(w, "checkout", "-qb", "side", s0); cm(w, "s", tep="s.txt"); g(w, "merge", "-q", "--no-edit", "master")
    g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--ff-only", "side")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def a5b_ours_dao_cha():
    w = kho("a5b"); cm(w, "v1"); s0 = out(w, "rev-parse", "HEAD"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "v2")
    g(w, "checkout", "-qb", "side", s0); cm(w, "s", tep="s.txt"); g(w, "merge", "-q", "-s", "ours", "--no-edit", "master")
    g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--ff-only", "side")
    return w, h, out(w, "rev-parse", "master")


@ca("dat")
def a6_pr_da_gop_master():  # H đã gộp master mới nhất: chuỗi rỗng
    w = kho("a6"); cm(w, "v1"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); g(w, "checkout", "-q", "master"); cm(w, "v2")
    g(w, "checkout", "-q", "pr"); g(w, "merge", "-q", "--no-edit", "master"); h = out(w, "rev-parse", "HEAD")
    return w, h, out(w, "rev-parse", "master")


@ca("dat")
def a7_dong_chinh_doi_tep_khac():
    w = kho("a7"); cm(w, "v1"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "o", tep="o.txt"); cm(w, "o2", tep="o.txt")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def c1_codex_ff_toi_ours():  # phan chung 1 luot 2
    w = kho("c1"); cm(w, "ci"); a = out(w, "rev-parse", "HEAD"); cm(w, "v2"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "s", a); cm(w, "s", tep="s.txt"); g(w, "merge", "-q", "--no-edit", b)
    q = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "t", a); cm(w, "t", tep="t.txt"); g(w, "merge", "-q", "-s", "ours", "--no-edit", q)
    g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--ff-only", "t")
    return w, h, out(w, "rev-parse", "master")


@ca("dat")
def c4_codex_ff_toi_q_sach():  # phan chung 4: bao nham
    w = kho("c4"); cm(w, "ci"); a = out(w, "rev-parse", "HEAD"); cm(w, "v2"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "s", a); cm(w, "s", tep="s.txt"); g(w, "merge", "-q", "--no-edit", b)
    g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--ff-only", "s")
    return w, h, out(w, "rev-parse", "master")


@ca("dat")
def c5_pr_cu_gop_vao_master():  # nhanh PR khac re tu A (wf cu), gop vao master sau B — gop thuong lay ban B
    w = kho("c5"); cm(w, "ci"); a = out(w, "rev-parse", "HEAD"); cm(w, "v2")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "k", a); cm(w, "k", tep="k.txt"); cm(w, "k2", tep="k.txt")
    g(w, "checkout", "-q", "master"); g(w, "merge", "-q", "--no-ff", "--no-edit", "k")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def c2_doi_roi_khoi_phuc_qua_ff():
    w = kho("c2"); cm(w, "v1"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "v2"); cm(w, "o", tep="o.txt"); cm(w, "lai", "v1\n")
    return w, h, out(w, "rev-parse", "master")


@ca("dat")
def c6_ours_nhanh_re_truoc_b():
    w = kho("c6"); cm(w, "v0"); a = out(w, "rev-parse", "HEAD"); cm(w, "v1")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "s", a); cm(w, "s3"); g(w, "checkout", "-q", "master"); cm(w, "o", tep="o.txt")
    g(w, "merge", "-q", "-s", "ours", "--no-edit", "s")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def c7_doi_mode():
    w = kho("c7"); cm(w, "v1"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); g(w, "update-index", "--chmod=+x", WF); g(w, "commit", "-qm", "mode")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def c8_xoa_roi_them_lai():
    w = kho("c8"); cm(w, "v1"); g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); g(w, "rm", "-q", WF); g(w, "commit", "-qm", "xoa"); cm(w, "lai", "v1\n")
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def d1_bo_sot_qua_v():  # phan chung moi 1 cua luot 3: B -- V -- H, V -- M doi wf
    w = kho("d1"); cm(w, "ci"); b = out(w, "rev-parse", "HEAD"); cm(w, "v", tep="v.md"); v = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "ci2")
    B_CA["d1_bo_sot_qua_v"] = b
    return w, h, out(w, "rev-parse", "master")


@ca("dat")
def d2_lay_thua_z():  # phan chung moi 2: A chung; H, B re tu A; Z con H; M = gop(B, Z) giu wf cua B
    w = kho("d2"); cm(w, "ci"); a = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "h", tep="h.txt"); h = out(w, "rev-parse", "HEAD"); cm(w, "z", tep="z.txt"); z = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "ci2"); b = out(w, "rev-parse", "HEAD")
    g(w, "merge", "-q", "--no-ff", "--no-edit", z)
    B_CA["d2_lay_thua_z"] = b
    return w, h, out(w, "rev-parse", "master")


B_CA = {}
dat = 0
for ten, f, ky in CA:
    w, h, m = f()
    k = (nen(w, h, m), r1(w, h, m), r2(w, h, m), r2b(w, h, m), r3(w, h, m), r3a(w, h, m))
    dat += k[4] == ky
    print(f"{ten}\tnen={k[0]}\tr1={k[1]}\tr2={k[2]}\tr2b={k[3]}\tr3={k[4]}\tr3a={k[5]}\tky_vong={ky}\t{'DAT' if k[4] == ky else 'SAI'}")
    bb = B_CA.get(ten)
    bd = {bn: luat_b(w, h, m, b=bb, bien=bn) for bn in BIEN}
    lb = luat_b(w, h, m, b=bb)
    print(f"  luat_b={lb}\t{'DAT' if lb == ky else 'SAI'}\t" + " ".join(f"{bn}={'DOI' if v != lb else '-'}" for bn, v in bd.items()))
    dat_b = globals().setdefault("DAT_B", [0]); dat_b[0] += lb == ky
    for bn, v in bd.items():
        if v != lb: globals().setdefault("GIET", {}).setdefault(bn, []).append(ten)
print(f"K2_CANH: {dat}/{len(CA)} (r3)  LUAT_B: {DAT_B[0]}/{len(CA)}")
for bn in BIEN:
    print(f"DOT_BIEN {bn}: doi mau o {GIET.get(bn, [])}")
sys.exit(0 if DAT_B[0] == len(CA) and all(GIET.get(bn) for bn in BIEN) else 1)
