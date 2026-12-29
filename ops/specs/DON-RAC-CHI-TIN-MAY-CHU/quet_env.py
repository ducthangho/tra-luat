# quet_env.py OPS: moi bien/cau hinh git co the doi kho hay lich su x commit/blob rieng; clone c1 phai bi giu dung D8.neo, luot chay rc 0.
import sys,os,shutil; from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.abspath(sys.argv[1])); import don_rac_test as T
g=T.g
def cfg(*kv): return {"GIT_CONFIG_COUNT":str(len(kv)),**{f"GIT_CONFIG_KEY_{i}":k for i,(k,v) in enumerate(kv)},**{f"GIT_CONFIG_VALUE_{i}":v for i,(k,v) in enumerate(kv)}}
def kieu(S,c,gu):
    d=str(S/'.git')
    return {"sach":{}, "DIR":{"GIT_DIR":d}, "DIR+WT":{"GIT_DIR":d,"GIT_WORK_TREE":str(S)}, "DIR+WTc":{"GIT_DIR":d,"GIT_WORK_TREE":str(c)}, "WT":{"GIT_WORK_TREE":str(S)}, "COMMON":{"GIT_COMMON_DIR":d}, "COMMON+DIR":{"GIT_COMMON_DIR":d,"GIT_DIR":str(c/'.git')},
     "OBJ":{"GIT_OBJECT_DIRECTORY":d+"/objects"}, "ALT":{"GIT_ALTERNATE_OBJECT_DIRECTORIES":str(c/'.git/objects')}, "ALT+GRAFT":{"GIT_ALTERNATE_OBJECT_DIRECTORIES":str(c/'.git/objects'),"GIT_GRAFT_FILE":str(S/'gr')},
     "NS":{"GIT_NAMESPACE":"x"}, "SHALLOW":{"GIT_SHALLOW_FILE":str(S/'sh')}, "INDEX":{"GIT_INDEX_FILE":d+"/index"}, "REPLBASE":{"GIT_REPLACE_REF_BASE":"refs/heads/"}, "PREFIX":{"GIT_PREFIX":"a/"}, "CEIL":{"GIT_CEILING_DIRECTORIES":str(c.parent)},
     "cfg-worktree":cfg(("core.worktree",str(S))), "cfg-worktree-c":cfg(("core.worktree",str(c))), "cfg-bare":cfg(("core.bare","true")), "cfg-replace":cfg(("core.useReplaceRefs","true")), "cfg-hide":cfg(("transfer.hideRefs","refs/heads")), "cfg-excl":cfg(("log.excludeDecoration","*")),
     "PARAM":{"GIT_CONFIG_PARAMETERS":"'core.worktree'='%s'"%S}, "lower":{"git_dir":d}}
TEN=list(kieu(T.Path('/a'),T.Path('/b'),T.Path('/c')))
def mot(x):
    ten,loai=x
    with T.kho() as k:
        k.nhanh("x"); g(k.mc,"tag","cay","master^{tree}"); goc,c=T.dung_may(k,"c1","x"); T.chay_may(k,goc,rc_mong=None)
        if loai=="commit":
            g(c,"commit","-q","--allow-empty","-m","rieng"); s=g(c,"rev-parse","HEAD")
        else:
            s=g(c,"hash-object","-w","--stdin",nhap=b"rieng\n"); g(c,"tag","rieng",s)
        S=k.t/"sach"; g(k.t,"clone","-q",k.mc,S); g(S,"checkout","-q","--detach"); (S/"sh").write_text("")
        (S/"gr").write_text(f"{g(k.mc,'rev-parse','master')} {g(c,'rev-parse','HEAD')}\n")
        k.env_them=kieu(S,c,k.t/'guong')[ten]; T.lam_cu(c)
        rc,d,e=T.chay_may(k,goc,ap=True,rc_mong=None,cho_sap=True)
        kq=T.tt(d,"thu_muc",c) if d else None
        return ten,loai,rc,kq,c.exists(),e.strip()[-90:].replace("\n"," ")
with ThreadPoolExecutor(5) as ex:
    r=list(ex.map(mot,[(t,l) for t in TEN for l in("commit","blob")]))
dat=[x[2]==0 and x[3]==("giu","D8.neo") and x[4] for x in r]
for x,o in zip(r,dat): print("dat" if o else "SAI",*x)
print("tong",len(r),"dat",sum(dat),"go nham",sum(not x[4] for x in r))
