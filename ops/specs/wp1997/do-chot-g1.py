"""Đo lỗi nào chạm chốt G1. Mỗi bố trí: mục lỗi `a` đứng trước clone `b` đã chờ đủ hạn; chạy `may --ap-dung` với gh giả.
Dùng: python3 do-chot-g1.py <don_rac.py>. In mã thoát, mục trong biên nhận, `b` còn hay mất."""
import contextlib, importlib.util, io, json, os, subprocess as sp, sys, tempfile, time
from pathlib import Path

CU = time.time() - 3 * 86400
HAN = ".don-rac-cho-20200101T000000Z-0123abcd"


def g(*x, cwd=None):
    return sp.run(["git", "-c", "user.name=a", "-c", "user.email=a@b", "-c", "init.defaultBranch=master", "-c", "commit.gpgsign=false",
                   "-c", "tag.gpgsign=false", *map(str, x)], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def nap(tep):
    s = importlib.util.spec_from_file_location("dr", tep)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    m.gh = lambda d, p="GET", x=None: [] if "/pulls" in d else {"state": "closed"} if "/issues/" in d else {"default_branch": "master"}
    return m


def head(a, k): (a / ".git/HEAD").write_text("rac\n")
def index(a, k): (a / ".git/index").write_bytes(b"rac")
def tag_cay(a, k): g("tag", "-am", "x", "cay", "HEAD^{tree}", cwd=a)
def ref_thieu(a, k):
    s = g("commit-tree", "HEAD^{tree}", "-m", "rieng", cwd=a)
    g("branch", "rieng", s, cwd=a), (a / ".git/objects" / s[:2] / s[2:]).unlink()
def dau_hong(a, k): os.rename(a, a.parent.parent / "bo"), a.mkdir(), (a / ".don-rac.json").write_bytes(b"\xff{")
def cho_hong(a, k): os.rename(a, a.parent.parent / "bo"), (a.parent / f"a{HAN}").mkdir(), (a.parent / f"a{HAN}/x").write_text("x")
def khoa(a, k): os.rename(a, a.parent.parent / "bo"), g("worktree", "add", "-q", "--detach", a, cwd=k), g("worktree", "lock", a, cwd=k)


def chay(ten, pha, giu=False, tep_hong=False, them=()):
    with tempfile.TemporaryDirectory(prefix="g1-") as d:
        t = Path(d).resolve()
        mc, k, c, bn = t / "mc.git", t / "kho", t / "goc", t / "bn.json"
        g("init", "-q", "--bare", mc), g("clone", "-q", mc, k)
        (k / "a.txt").write_text("a"), g("add", ".", cwd=k), g("commit", "-qm", "x", cwd=k), g("push", "-q", "origin", "HEAD:master", cwd=k)
        c.mkdir()
        a, b = c / "a", c / f"b{HAN}"
        g("clone", "-q", mc, a), g("clone", "-q", mc, b)
        pha(a, k)
        for r, _, f in os.walk(c):
            for x in f:
                os.utime(os.path.join(r, x), (CU, CU))
        if tep_hong:
            bn.mkdir()
        if giu:
            (t / "giu.txt").write_text(f"{a}\n", encoding="utf-8")
            them = (*them, "--giu", str(t / "giu.txt"))
        ra, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(e):
            try:
                rc = nap(sys.argv[1]).main(["may", "--repo", "o/r", "--remote", str(mc), "--guong", str(t / "guong"), "--kho", str(k), "--goc-clone",
                                            str(c), "--sao-luu", str(t / "sl"), "--bien-nhan", str(bn), "--ap-dung", *them])
            except Exception as x:
                rc = f"ném {type(x).__name__}"
        j = json.loads(bn.read_text(encoding="utf-8")) if bn.is_file() else json.loads(ra.getvalue()) if ra.getvalue() else None
        muc = "không biên nhận" if j is None else [(Path(m["dich"]).name.split(".don")[0], m["trang_thai"], m["ma"]) for m in j["muc"]]
        print(f"{ten:26} rc={rc} b {'còn' if b.exists() else 'mất'} dung={(j or {}).get('dung', {}).get('ma')} {muc}")


for ten, pha in (("HEAD hỏng", head), ("index hỏng", index), ("tag chú thích trỏ tree", tag_cay)):
    chay(ten, pha), chay(ten + " + giu", pha, giu=True)
for ten, pha in (("nhánh thiếu đối tượng", ref_thieu), ("dấu Issue hỏng", dau_hong), ("mục chờ mất .git", cho_hong), ("worktree bị khoá", khoa)):
    chay(ten, pha)
chay("khoá + tệp biên nhận hỏng", khoa, tep_hong=True)
chay("HEAD + tệp biên nhận hỏng", head, tep_hong=True)
