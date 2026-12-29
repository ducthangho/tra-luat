import sys, json, hashlib, subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
sys.path.insert(0, str(Path(sys.argv[1]) / "ops"))
import don_rac as M
import don_rac_test as T
out=[]
def record(name, value):
    assert value, name
    out.append(name)
    print("PASS", name, flush=True)
def stops(td,p,wt):
    try: M.chot_them(td,p,wt)
    except M.Dung as e: return e.ma==3 and "chỉ có ở máy" in e.ly_do
    return False
with T.kho() as k:
    k.nhanh("x")
    goc,c=T.dung_may(k,"có dấu và khoảng trắng","x")
    rc,d,e=T.chay_may(k,goc,rc_mong=None)
    record("unicode path CLI control",rc==0)
    gu=k.t/"guong"; td=SimpleNamespace(g=gu)
    record("unicode gitdir",M.dung_kho(c,M.gitdir_cua(c)))
    alias=k.t/"alias"; alias.symlink_to(c,target_is_directory=True)
    record("POSIX symlink samefile",M.dung_kho(alias,M.gitdir_cua(alias)))
    sub=c/"sub"; sub.mkdir()
    record("subdirectory rejected",not M.dung_kho(sub,M.gitdir_cua(sub)))
    w=k.t/"worktree có dấu"
    T.g(goc,"worktree","add","-q","--detach",w,"origin/x")
    record("linked worktree gitfile",M.dung_kho(w,M.gitdir_cua(w)))
    T.g(c,"tag","-am","x","local-name","origin/x")
    tag=T.g(c,"rev-parse","local-name")
    record("local annotated object stops",stops(td,c,False))
    T.g(gu,"fetch","-q",c,"refs/tags/local-name:refs/tags/different-name")
    M.chot_them(td,c,False); record("same tag object different name passes",True)
    tree=T.g(w,"rev-parse","HEAD^{tree}")
    blob=T.g(w,"rev-parse","HEAD:a")
    ancestor=T.g(w,"rev-list","--max-parents=0","HEAD")
    private=T.g(w,"commit-tree","-p","HEAD","-m","private","HEAD^{tree}")
    for ns in ("worktree","bisect","rewritten"):
        ref=f"refs/{ns}/private"
        for kind,sha in (("tree",tree),("blob",blob),("commit",private)):
            T.g(w,"update-ref",ref,sha)
            record(f"{ns} private {kind} stops",stops(td,w,True))
        T.g(w,"update-ref",ref,ancestor)
        M.chot_them(td,w,True); record(f"{ns} ancestor commit passes",True)
        T.g(w,"update-ref","-d",ref)
    T.g(gu,"update-ref","refs/tags/tree",tree)
    T.g(gu,"update-ref","refs/tags/blob",blob)
    for kind,sha in (("tree",tree),("blob",blob)):
        T.g(w,"update-ref","refs/worktree/shared",sha)
        M.chot_them(td,w,True); record(f"direct mirror {kind} passes",True)
    T.g(w,"update-ref","-d","refs/worktree/shared")
    def snap(p):
        return {str(f.relative_to(p)):(hashlib.sha256(f.read_bytes()).hexdigest(),f.stat().st_mtime_ns) for f in p.rglob("*") if f.is_file() and not f.is_symlink()}
    before=snap(c/".git"),snap(gu)
    M.gitdir_cua(c); M.dung_kho(c,c/".git"); M.kiem_guong(gu); M.chot_them(td,c,False)
    record("new reads preserve gitdir and mirror bytes/mtime",before==(snap(c/".git"),snap(gu)))
    with mock.patch.object(Path,"samefile",side_effect=OSError("injected stat failure")):
        try: M.chot_them(td,c,False)
        except OSError: record("samefile OSError propagates",True)
        else: raise AssertionError("samefile fault did not stop")
    with mock.patch.object(Path,"read_bytes",side_effect=OSError("injected HEAD read failure")):
        try: M.kiem_guong(gu)
        except OSError: record("HEAD read OSError propagates",True)
        else: raise AssertionError("HEAD read fault did not stop")
Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,indent=2))
print("TOTAL",len(out),flush=True)
