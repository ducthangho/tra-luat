"""wp2196 r3: bo_no_replace chỉ bỏ --no-replace-objects (F06 lượt 2); phép kiểm tip (blob tệp thường, --full-tree) và đột biến
bo_full_tree_tip; in DAC_TRUNG của từng ca (F05 lượt 2), đo bằng git trần với GIT_GRAFT_FILE trỏ tệp vắng và --no-replace-objects.
wp2196 r2: `--full-tree` cho mọi ls-tree (F03 lượt 1), ca f1 thư mục con có tệp trùng tên, f2a/f2b B khác H, f3 wf vắng tại B, f4 worktree
chạy từ thư mục con; chốt biến đọc cả os.environ; đột biến bo_full_tree, so_voi_h, bo_cau_chan, bo_kiem_goc, git_la_thu_muc.
wp2196 r1: tập CHON đúng 13 tên của M1 (review wp2191 lượt 3 F03).
wp2191 r3: thêm chốt biến môi trường ở đầu luật (đúng tập biến của M1 r3 bước 0), ca e4 GIT_SHALLOW_FILE, e5 GIT_GRAFT_FILE, đột biến bo_kiem_bien; mọi lời gọi của luật dùng cùng môi trường của ca.
wp2191 r2: thêm nguồn đồ thị (từ chối info/grafts, đọc với --no-replace-objects), ca d3 (loại tổ tiên H), e1 graft, e2 replace, e3 worktree; đột biến chi_P, bo_kiem_graft, bo_no_replace. Vòng chính chỉ đo luat_b (bỏ các cột r1..r3 cũ). Dòng cuối của log là giờ UTC.
wp2191 r1: cột quyết định là `luat_b` (tập commit = giao của `rev-list --ancestry-path B..M` và `rev-list H..M`); hai ca d1, d2 là phản chứng của review wp2182 lượt 3, B ghi tường minh. Bản gốc (r3 của wp2182):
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


THEM = {}
CHON = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_REPLACE_REF_BASE",
        "GIT_INDEX_FILE", "GIT_GRAFT_FILE", "GIT_SHALLOW_FILE", "GIT_NAMESPACE", "GIT_CONFIG", "GIT_IMPLICIT_WORK_TREE", "GIT_PREFIX")


def g(w, *a, ok=True, nr=False):
    r = subprocess.run(["git", *(["--no-replace-objects"] if nr else []), "-C", str(w), *a], capture_output=True, env={**ENV, **THEM})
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
    """wp2191 r2 M1: nguồn đồ thị trước (bước 0), rồi mọi C trong giao P ∩ Q phải có ban(C) == ban(B). bien = tên đột biến."""
    global out, blob
    if bien != "bo_kiem_bien" and any(k in THEM or k in os.environ for k in CHON):
        return "khong_do_duoc"
    if bien == "git_la_thu_muc" and not (Path(out(w, "rev-parse", "--show-toplevel")) / ".git").is_dir():
        return "khong_do_duoc"
    if bien != "bo_kiem_graft":
        chung = Path(out(w, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        if os.path.lexists(chung / "info" / "grafts"):
            return "khong_do_duoc"
    out0, blob0 = out, blob
    nr = bien != "bo_no_replace"
    out = lambda w2, *a: g(w2, *a, nr=nr).stdout.decode().strip()
    blob = lambda w2, c: g(w2, "ls-tree", "-z", *([] if bien == "bo_full_tree" else ["--full-tree"]), c, "--", WF, nr=nr).stdout
    try:
        return _luat_b(w, h, m, b, bien)
    finally:
        out, blob = out0, blob0


def _luat_b(w, h, m, b, bien):
    b = b or out(w, "rev-parse", f"{h}^1")
    tip = g(w, "ls-tree", "-z", *([] if bien == "bo_full_tree_tip" else ["--full-tree"]), m, "--", WF, nr=True).stdout
    if not (tip.split(b" ")[0] in (b"100644", b"100755") and tip.count(b"\x00") == 1):
        return "khong_do_duoc"
    bb = blob(w, h if bien == "so_voi_h" else b)
    if not bb and bien != "bo_kiem_goc":
        return "khong_do_duoc"
    if bien == "chi_hai_dau":
        return "chan" if blob(w, m) != bb else "dat"
    if bien == "bo_ancestry":
        ds = out(w, "rev-list", f"{h}..{m}").split()
    elif bien == "quay_lai_lenh_gop":
        ds = out(w, "rev-list", "--ancestry-path", f"{b}..{m}", f"^{h}").split()
    elif bien == "chi_P":
        ds = out(w, "rev-list", "--ancestry-path", f"{b}..{m}").split()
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
        if x != y and bien != "bo_cau_chan":
            return "chan"
    return "dat"


BIEN = ["chi_hai_dau", "bo_ancestry", "bo_commit_gop", "chi_blob", "tha_vang", "quay_lai_lenh_gop", "chi_P", "bo_kiem_graft", "bo_no_replace", "bo_kiem_bien",
        "bo_full_tree", "so_voi_h", "bo_cau_chan", "bo_kiem_goc", "git_la_thu_muc", "bo_full_tree_tip"]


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


@ca("dat")
def d3_bo_q_to_tien_h():  # review wp2191 lượt 1 F06: B -- V(đổi) -- R(khôi phục) -- H; R -- M (M không đổi wf)
    w = kho("d3"); cm(w, "ci"); b = out(w, "rev-parse", "HEAD"); cm(w, "v"); cm(w, "ci", "ci\n"); r = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "m", tep="m.txt")
    B_CA["d3_bo_q_to_tien_h"] = b
    return w, h, out(w, "rev-parse", "master")


@ca("khong_do_duoc")
def e1_graft():  # review wp2191 lượt 1 F03: B -- U(đổi) -- M(khôi phục); info/grafts khai cha của M là B
    w = kho("e1"); cm(w, "ci"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "u"); cm(w, "ci", "ci\n"); m = out(w, "rev-parse", "HEAD")
    (w / ".git" / "info").mkdir(exist_ok=True); (w / ".git" / "info" / "grafts").write_text(f"{m} {b}\n")
    B_CA["e1_graft"] = b
    return w, h, m


@ca("chan")
def e2_replace():  # F03: replace ref làm U đọc thành bản có wf của B
    w = kho("e2"); cm(w, "ci"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "u"); u = out(w, "rev-parse", "HEAD"); cm(w, "ci", "ci\n"); m = out(w, "rev-parse", "HEAD")
    gia = out(w, "commit-tree", out(w, "rev-parse", f"{b}^{{tree}}"), "-p", b, "-m", "u")
    g(w, "replace", u, gia)
    B_CA["e2_replace"] = b
    return w, h, m


@ca("dat")
def e3_worktree():  # đối chứng F03: .git là TỆP (worktree) vẫn đo được; đồ thị như a1
    w0 = kho("e3"); cm(w0, "v1"); s0 = out(w0, "rev-parse", "HEAD"); cm(w0, "v2")
    g(w0, "checkout", "-qb", "pr"); cm(w0, "x", tep="x.txt"); h = out(w0, "rev-parse", "HEAD")
    g(w0, "checkout", "-qb", "side", s0); cm(w0, "s", tep="s.txt"); g(w0, "merge", "-q", "--no-edit", "master")
    g(w0, "checkout", "-q", "master"); g(w0, "merge", "-q", "--no-ff", "--no-edit", "side"); g(w0, "checkout", "-q", "--detach")
    w = GOC / "e3-wt"; g(w0, "worktree", "add", "-q", str(w), "master")
    assert (w / ".git").is_file()
    return w, h, out(w, "rev-parse", "master")


B_CA = {}
@ca("khong_do_duoc")
def e4_bien_shallow():  # review wp2191 lượt 2 F03: GIT_SHALLOW_FILE cắt cha của U (hình a2) nên P mất U
    w = kho("e4"); cm(w, "ci"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "side", b); cm(w, "u"); u = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "m", tep="m.txt"); g(w, "merge", "-q", "-s", "ours", "--no-edit", "side")
    (GOC / "e4-shallow").write_text(u + "\n")
    B_CA["e4_bien_shallow"] = b; ENV_CA["e4_bien_shallow"] = {"GIT_SHALLOW_FILE": str(GOC / "e4-shallow")}
    return w, h, out(w, "rev-parse", "master")


@ca("khong_do_duoc")
def e5_bien_graft():  # F03 lượt 2, cùng họ: GIT_GRAFT_FILE ngoài .git nên chốt info/grafts không thấy
    w = kho("e5"); cm(w, "ci"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "u"); cm(w, "ci", "ci\n"); m = out(w, "rev-parse", "HEAD")
    (GOC / "e5-graft").write_text(f"{m} {b}\n")
    B_CA["e5_bien_graft"] = b; ENV_CA["e5_bien_graft"] = {"GIT_GRAFT_FILE": str(GOC / "e5-graft")}
    return w, h, m


@ca("chan")
def f1_thu_muc_con():  # review wp2196 lượt 1 F03: B -- U(đổi) -- M(khôi phục); docs/twin/ci.yml không đổi; luật chạy với -C docs/twin
    w = kho("f1"); (w / "docs" / "twin").mkdir(parents=True); cm(w, "tw", tep="docs/twin/" + WF); cm(w, "ci"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "u"); cm(w, "ci", "ci\n"); m = out(w, "rev-parse", "HEAD")
    B_CA["f1_thu_muc_con"] = b
    return w / "docs" / "twin", h, m


@ca("dat")
def f2a_b_khac_h_m_giu_b():  # F06 lượt 1: A (wf v1); H rẽ từ A, không đổi wf; B = A + đổi wf (v2); M = B + commit khác. B không là tổ tiên H
    w = kho("f2a"); cm(w, "v1")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "v2"); b = out(w, "rev-parse", "HEAD"); cm(w, "mx", tep="m.txt")
    B_CA["f2a_b_khac_h_m_giu_b"] = b
    return w, h, out(w, "rev-parse", "master")


@ca("chan")
def f2b_b_khac_h_m_ve_h():  # F06 lượt 1: như f2a nhưng sau B có commit đưa wf về bản của H (v1)
    w = kho("f2b"); cm(w, "v1")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "v2"); b = out(w, "rev-parse", "HEAD"); cm(w, "lai", "v1\n")
    B_CA["f2b_b_khac_h_m_ve_h"] = b
    return w, h, out(w, "rev-parse", "master")


@ca("khong_do_duoc")
def f3_wf_vang_tai_b():  # A13: B không có wf, M thêm wf
    w = kho("f3"); cm(w, "z", tep="z.txt"); b = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-qb", "pr"); cm(w, "x", tep="x.txt"); h = out(w, "rev-parse", "HEAD")
    g(w, "checkout", "-q", "master"); cm(w, "ci")
    B_CA["f3_wf_vang_tai_b"] = b
    return w, h, out(w, "rev-parse", "master")


@ca("dat")
def f4_worktree_thu_muc_con():  # đối chứng của f1: worktree, chạy từ thư mục con KHÔNG có tệp trùng tên; đồ thị như a1
    w0 = kho("f4"); (w0 / "sub").mkdir(); cm(w0, "s", tep="sub/s.txt"); cm(w0, "v1"); s0 = out(w0, "rev-parse", "HEAD"); cm(w0, "v2")
    g(w0, "checkout", "-qb", "pr"); cm(w0, "x", tep="x.txt"); h = out(w0, "rev-parse", "HEAD")
    g(w0, "checkout", "-qb", "side", s0); cm(w0, "s2", tep="s2.txt"); g(w0, "merge", "-q", "--no-edit", "master")
    g(w0, "checkout", "-q", "master"); g(w0, "merge", "-q", "--no-ff", "--no-edit", "side"); g(w0, "checkout", "-q", "--detach")
    w = GOC / "f4-wt"; g(w0, "worktree", "add", "-q", str(w), "master")
    assert (w / ".git").is_file()
    return w / "sub", h, out(w, "rev-parse", "master")


def dac_trung(w, h, m, b):
    """F05 lượt 2: đặc trưng đồ thị đo độc lập với luật (git trần, không replace, graft vô hiệu, không biến của ca)."""
    e = {**ENV, "GIT_GRAFT_FILE": str(GOC / "khong-co-graft")}
    q = lambda *a: subprocess.run(["git", "--no-replace-objects", "-C", str(w), *a], capture_output=True, env=e)  # noqa: E731
    o = lambda *a: q(*a).stdout.decode().strip()  # noqa: E731
    b = b or o("rev-parse", f"{h}^1")
    ban = lambda c: q("ls-tree", "-z", "--full-tree", c, "--", WF).stdout  # noqa: E731
    P, Q = o("rev-list", "--ancestry-path", f"{b}..{m}").split(), set(o("rev-list", f"{h}..{m}").split())
    ds = [c for c in P if c in Q]
    lech = set()
    for c in ds:
        x, y = ban(c), ban(b)
        if x != y:
            lech.add("vang" if not x else "them" if not y else "mode" if x.split()[0] != y.split()[0] else "blob")
    gop = sum(len(o("rev-list", "--parents", "-n", "1", c).split()) > 2 for c in ds)
    return (f"b_tt_h={int(q('merge-base', '--is-ancestor', b, h).returncode == 0)} b_eq_h={int(ban(b) == ban(h))} b_eq_m={int(ban(b) == ban(m))} "
            f"p={len(P)} q={len(Q)} ds={len(ds)} gop={gop} lech={','.join(sorted(lech)) or '-'}")


ENV_CA = {}
dat = 0
for ten, f, ky in CA:
    THEM.clear()
    w, h, m = f()
    THEM.update(ENV_CA.get(ten, {}))
    print(f"{ten}\tnen={nen(w, h, m)}\tky_vong={ky}")
    print(f"  DAC_TRUNG {ten} {dac_trung(w, h, m, B_CA.get(ten))}")
    bb = B_CA.get(ten)
    bd = {bn: luat_b(w, h, m, b=bb, bien=bn) for bn in BIEN}
    lb = luat_b(w, h, m, b=bb)
    print(f"  luat_b={lb}\t{'DAT' if lb == ky else 'SAI'}\t" + " ".join(f"{bn}={'DOI' if v != lb else '-'}" for bn, v in bd.items()))
    dat_b = globals().setdefault("DAT_B", [0]); dat_b[0] += lb == ky
    for bn, v in bd.items():
        if v != lb: globals().setdefault("GIET", {}).setdefault(bn, []).append(ten)
print(f"LUAT_B: {DAT_B[0]}/{len(CA)}")
for bn in BIEN:
    print(f"DOT_BIEN {bn}: doi mau o {GIET.get(bn, [])}")
sys.exit(0 if DAT_B[0] == len(CA) and all(GIET.get(bn) for bn in BIEN) else 1)
