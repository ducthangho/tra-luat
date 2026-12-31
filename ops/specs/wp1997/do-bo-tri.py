"""Đo công cụ gốc chạy KHÔNG có bộ bọc: mỗi tình huống một lượt may khô, gh giả."""
import importlib.util,json,os,subprocess as sp,sys,tempfile,time,contextlib,io
from pathlib import Path
def nap():
    s=importlib.util.spec_from_file_location("dr",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def g(*x,cwd=None): return sp.run(["git","-c","user.name=a","-c","user.email=a@b","-c","init.defaultBranch=master",*map(str,x)],cwd=cwd,check=True,capture_output=True,text=True).stdout.strip()
BOC=None
if len(sys.argv)>2:
    _s=importlib.util.spec_from_file_location("boc",sys.argv[2]);BOC=importlib.util.module_from_spec(_s);_s.loader.exec_module(BOC)
OLD=time.time()-3*86400
def cu(p):
    for r,d,f in os.walk(p):
        for x in f: os.utime(os.path.join(r,x),(OLD,OLD),follow_symlinks=False)
def chay(ten,pha,them=()):
    t=Path(tempfile.mkdtemp(prefix="w97-")); mc=t/"mc.git"; g("init","-q","--bare",mc); k=t/"kho"; g("clone","-q",mc,k)
    (k/"a.txt").write_text("a"); g("add",".",cwd=k); g("commit","-qm","x",cwd=k); g("push","-q","origin","HEAD:master",cwd=k)
    c=t/"goc"; c.mkdir()
    for n in ("a","m","z"): g("clone","-q",mc,c/n)
    pha(t,c,mc); cu(c)
    m=BOC.nap(sys.argv[1]) if BOC else nap(); m.gh=lambda d,p="GET",x=None: [] if "/pulls" in d else ({"state":"closed"} if "/issues/" in d else {"default_branch":"master"})
    bn=t/"bn.json"; e=io.StringIO(); t0=time.time()
    try:
        with contextlib.redirect_stderr(e): rc=m.main(["may","--repo","o/r","--remote",str(mc),"--guong",str(t/"guong"),"--kho",str(k),"--goc-clone",str(c),"--sao-luu",str(t/"sl"),"--bien-nhan",str(bn),*them])
    except BaseException as x: rc=f"NÉM {type(x).__name__}"
    muc=[(Path(x["dich"]).name[:12],x["trang_thai"],x["ma"]) for x in json.loads(bn.read_text())["muc"]] if bn.exists() else "KHÔNG CÓ BIÊN NHẬN"
    r=sp.run(["git","-C",str(c/"m"),"rev-parse","HEAD"],capture_output=True); con=sorted(x.name[:18] for x in c.iterdir())
    print(f"{ten:28} rc={rc} {time.time()-t0:.1f}s | {muc} | {e.getvalue().strip()[:150]} | còn {con} m đọc rc={r.returncode}")
def khong(t,c,mc):pass
def head_hong(t,c,mc): (c/"m/.git/HEAD").write_text("rac\n")
def gitfile(t,c,mc):
    import shutil; os.rename(c/"m/.git",t/"bo"); (c/"m/.git").write_text("gitdir: /khong/co\n")
def rong(t,c,mc): os.rename(c/"m",t/"bo"); g("init","-q",c/"m")
def ref_hong(t,c,mc): (c/"m/.git/refs/heads/x").write_text("0"*39+"1\n")
def dung_chung(t,c,mc): os.rename(c/"m",t/"bo"); g("clone","-q","--shared",c/"a",c/"m")
def dau_hong(t,c,mc): os.rename(c/"m",t/"bo"); (c/"m").mkdir(); (c/"m/.don-rac.json").write_bytes(b"\xff{")
def tagcay(t,c,mc): g("tag","cay","HEAD^{tree}",cwd=c/"m")
def lk(t,c,mc): os.rename(c/"m",t/"ngoai"); os.symlink(t/"ngoai",c/"m")
def goc_file(t,c,mc): os.rename(c/"m",t/"bo"); (c/"m").mkdir(); os.symlink("/khong/co",c/"m/.git")

import shutil
import errno

SUFFIX = ".don-rac-cho-20200101T000000Z-0123abcd"
ROOT = Path(sys.argv[1]).absolute().parent.parent

def probe(script, kind):
    with tempfile.TemporaryDirectory(prefix="w97-review-") as d:
        t = Path(d)
        mc = t/"mc.git"
        g("init", "-q", "--bare", mc)
        k = t/"kho"
        g("clone", "-q", mc, k)
        (k/"a.txt").write_text("a")
        g("add", ".", cwd=k)
        g("commit", "-qm", "base", cwd=k)
        g("push", "-q", "origin", "HEAD:master", cwd=k)
        c = t/"goc"
        c.mkdir()
        a, b, z = c/("a"+SUFFIX), c/("b"+SUFFIX), c/"z"
        g("clone", "-q", mc, b)
        g("clone", "-q", mc, z)
        unique = ""
        if kind in ("thu-tu", "thu-tu-doi-chung"):
            g("tag", "-am", "local", "local", cwd=z)
            g("clone", "-q", "--shared", z, a)
            g("checkout", "-q", "--detach", cwd=b)
            (b/"a.txt").write_text("commit chi con qua reflog")
            g("commit", "-qam", "local-only", cwd=b)
            unique = g("rev-parse", "HEAD", cwd=b)
            g("checkout", "-q", "master", cwd=b)
            assert g("cat-file", "-t", unique, cwd=b) == "commit"
        elif kind == "ref-thieu":
            a = c/"a"
            g("clone", "-q", mc, a)
            g("checkout", "-q", "--detach", cwd=a)
            (a/"a.txt").write_text("chi co o may")
            g("commit", "-qam", "local-only", cwd=a)
            local = g("rev-parse", "HEAD", cwd=a)
            g("branch", "dang-do", local, cwd=a)
            g("checkout", "-q", "master", cwd=a)
            (a/".git/objects"/local[:2]/local[2:]).unlink()
            miss = sp.run(["git", "-C", a, "cat-file", "-t", local], capture_output=True).returncode
            assert miss != 0
        elif kind in ("dung-stderr", "dung-stderr-doi-chung", "b-truoc-loi", "b-sau-loi"):
            a = c/"a"
            g("clone", "-q", mc, a)
            z.rename(c/"z-hong")
            z = c/"z-hong"
            (z/".git/HEAD").write_text("rac\n")
            if kind.startswith("dung-stderr"):
                shutil.rmtree(b)
            elif kind == "b-sau-loi":
                b = b.rename(c/("zz"+SUFFIX))
        elif kind in ("stdout-full", "tep-loi-stderr", "tep-loi-doi-chung"):
            shutil.rmtree(z)
        elif kind == "guong-loi":
            a = c/"a"
            g("clone", "-q", mc, a)
            old = t/"sl"/"20200101T000000Z-0123abcd"/"clone"
            old.mkdir(parents=True)
            (old/"manifest.json").write_text("{}")
        else:
            raise AssertionError(kind)
        cu(c)
        if kind == "thu-tu-doi-chung":
            os.utime(z/"a.txt", None)
        m = nap()
        m.gh = lambda p,*args: [] if "/pulls" in p else {"default_branch": "master"}
        result = [sys.executable, "-B", "-c",
                  "import importlib.util,sys; s=importlib.util.spec_from_file_location('dr',sys.argv[1]); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m.gh=lambda p,*a: [] if '/pulls' in p else {'default_branch':'master'}; raise SystemExit(m.main(sys.argv[2:]))", script]
        if kind == "guong-loi":
            def tien_do(*a, **kw):
                td = td_goc(*a, **kw)
                td.g.rename(t/"guong-mat")
                return td
            td_goc = m.TienDo
            m.TienDo = tien_do
        bn = t/"bn.json"
        if kind.startswith("tep-loi"):
            bn.mkdir()
        e = io.StringIO()
        argv = ["may", "--repo", "o/r", "--remote", str(mc), "--guong", str(t/"guong"),
                "--kho", str(k), "--goc-clone", str(c), "--sao-luu", str(t/"sl"), "--ap-dung"]
        if kind != "stdout-full":
            argv += ["--bien-nhan", str(bn)]
        stdout = ""
        if kind in ("dung-stderr", "tep-loi-stderr", "stdout-full", "tep-loi-doi-chung"):
            with open("/dev/full", "wb") as dev:
                r = sp.run(result + argv, stdout=dev if kind == "stdout-full" else sp.PIPE,
                           stderr=dev if kind.endswith("stderr") else sp.PIPE, text=True)
            rc, stdout = r.returncode, r.stdout or ""
            e.write(r.stderr or "")
        else:
            with contextlib.redirect_stderr(e):
                rc = m.main(argv)
        rec = json.loads(bn.read_text()) if bn.is_file() else json.loads(stdout) if stdout else None
        muc = [(Path(it["dich"]).name.split(".don-rac-cho-")[0], it["trang_thai"], it["ma"]) for it in (rec or {}).get("muc", [])]
        b_object = (sp.run(["git", "-C", b, "cat-file", "-t", unique], capture_output=True).returncode == 0) if unique else None
        print(kind, "rc", rc, "biên nhận", rec is not None, "dung", (rec or {}).get("dung", {}).get("ma"), "mục", muc,
              "a-còn", a.exists(), "b-còn", b.exists(), "z-còn", z.exists(),
              "commit riêng b đọc được", b_object, "sao lưu cũ còn", old.exists() if kind == "guong-loi" else None,
              "stdout bytes", len(stdout.encode()), "stderr", e.getvalue().strip().splitlines()[-1:] )

for kind in ("thu-tu", "thu-tu-doi-chung", "ref-thieu", "guong-loi", "b-truoc-loi", "b-sau-loi", "dung-stderr", "dung-stderr-doi-chung", "stdout-full", "tep-loi-stderr", "tep-loi-doi-chung"):
    probe(sys.argv[1], kind)
