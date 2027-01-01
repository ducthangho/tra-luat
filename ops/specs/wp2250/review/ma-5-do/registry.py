import ast,sys,importlib.util,hashlib,json,collections,re
from pathlib import Path
D=Path(__file__).resolve().parent
def load(folder):
    path=D/folder/'.claude/dev'
    sys.path.insert(0,str(path))
    sys.modules.pop('launcher',None)
    spec=importlib.util.spec_from_file_location('t_'+folder,path/'packet_loop_test.py')
    t=importlib.util.module_from_spec(spec);sys.modules[spec.name]=t;spec.loader.exec_module(t)
    sys.path.pop(0)
    return t
a,o,b,h=[load(f) for f in ('oldbase','r4','base','head')]
def sets(t):
    names=[k for k,_ in t.CASES]
    t.doi_ten_rieng(t.CASES)
    assert len(set(names))==len(names)
    print(t.__name__,len(names),len(t.MUTANTS),len(t.MUTANTS_NHAM_TEST))
    return set(names),set(t.MUTANTS)
(A,O,B,H)=map(sets,(a,o,b,h))
for i in (0,1):
    removed = {'k2g2156_bo_rev_list_wf','k2g2156_bo_full_history'} if i==1 else set()
    assert A[i]-O[i]==removed==B[i]-H[i]
    assert A[i]<=B[i] and H[i]==(B[i]|O[i])-removed and A[i]-removed==B[i]&O[i]
    print('removed at r4 and HEAD',sorted(removed))
    print(('cases','mutants')[i],'new K2',len(O[i]-A[i]),'new wp2192',len(B[i]-A[i]),'intersection 0')
    assert all(k.startswith('k2g2210_') for k in O[i]-A[i])
    assert all(k.startswith(('wp2192_','m2192_')) for k in B[i]-A[i])
assert h.MUTANTS_NHAM_TEST==o.MUTANTS_NHAM_TEST==b.MUTANTS_NHAM_TEST==a.MUTANTS_NHAM_TEST
diffs=lambda t:{k for k in a.MUTANTS if k in t.MUTANTS and t.MUTANTS[k]!=a.MUTANTS[k]}
od,bd=diffs(o),diffs(b)
print('changes to old keys',sorted(od),sorted(bd))
assert not od&bd
assert h.MUTANTS=={**{k:v for k,v in b.MUTANTS.items() if k not in removed},**{k:o.MUTANTS[k] for k in od|O[1]-A[1]}}
C={k for k in H[0] if k.startswith(('wp2192_','k2g2156_','k2g2210_'))}
M={k for k,(_,_,ts) in h.MUTANTS.items() if ts and set(ts)<=C}
assert len(C)==47 and len(M)==105 and {k for k in H[1] if k.startswith(('k2g2156_','k2g2210_','m2192_'))}==M
assert not any(set(ts)&C and k not in M for k,(_,_,ts) in h.MUTANTS.items())
print('CASES',collections.Counter(k.split('_')[0] for k in C),'MUTANTS',collections.Counter(k.split('_')[0] for k in M))
prod=h.CANONICAL.read_text()
test=Path(h.__file__).read_text()
class Watch(dict):
    touched=collections.Counter()
    def __setitem__(self,k,v):
        Watch.touched[k]+=1
        super().__setitem__(k,v)
    def update(self,arg):
        for k,v in arg.items():self[k]=v
sys.path.insert(0,str(h.HERE))
tree=ast.parse(test)
m0=next(n for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='MUTANTS')
tree.body.insert(tree.body.index(m0)+1,ast.parse('MUTANTS=Watch(MUTANTS)').body[0])
ns={'__name__':'watch_registry','__file__':h.__file__,'Watch':Watch}
import types
module=types.ModuleType('watch_registry');module.__dict__.update(ns)
sys.modules[module.__name__]=module
exec(compile(tree,h.__file__,'exec'),module.__dict__)
assert module.MUTANTS==h.MUTANTS
specific=M | od | bd
print('registration counts',collections.Counter(Watch.touched[k] for k in specific))
assert all(Watch.touched[k]==1 for k in specific)
def anchors(t):
    raw=t.CANONICAL.read_text();tst=Path(t.__file__).read_text()
    counts={}
    for k,(x,y,ts) in t.MUTANTS.items():
        pairs=t._cap_thay_the(x,y)
        src=tst if k in t.MUTANTS_NHAM_TEST else raw
        count=[]
        for u,v in pairs:
            count.append(src.count(u))
            if k in specific:assert u!=v and src.count(u)==1,(k,count)
            if len(pairs)>1:src=src.replace(u,v,1)
        counts[k]=count
    return counts
head=anchors(h)
for old in [b,o]:
    prior=anchors(old)
    delta={k:(v,head[k]) for k,v in prior.items() if k in head and head[k]!=v}
    print('anchor count differences from',old.__name__,delta)
    assert not delta
print('focus + adjusted',len(specific),'anchors',sum(len(head[k]) for k in specific),'all unique')
print('missing anchors all',sum(0 in v for v in head.values()))
def funmap(src):
    lines=[line+chr(10) for line in src.split(chr(10))]
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)}
def check(t,base,path,functions):
    left,right=(funmap((v.HERE/path).read_text()) for v in (t,base))
    for k in functions:assert left[k]==right[k],k
    print('same',base.__name__,path,len(functions),'functions',','.join(functions[:6]))
fns=[n for n in funmap(test) if n.startswith(('_k2b_','_k2g_'))]+['_c1106','_rev_list_loi']
check(h,o,'packet_loop_test.py',fns)
check(h,o,'packet_loop.py',['_kiem_ci','_kiem_phien_ban_wf','_ngu_canh_pr_merge','_git_do','_git_env_sach','cmd_kiem_merge'])
check(h,b,'packet_loop.py',['_dong_chu_kho','_doc_mien_cong','build_parser','_ap_mien'])
check(h,b,'packet_loop_test.py',['_legacy_main','case_cham2181_khoa','_controls2192','cham_dot_bien','chay_suite','_phan_loai_giet'])
check(h,o,'launcher.py',['ky_ban_ghi_luot'])
bang=next(ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='BAM')
actual={n.name:hashlib.sha256(ast.get_source_segment(test,n).encode()).hexdigest() for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in bang}
assert actual=={k:hashlib.sha256(s.rstrip(chr(10)).encode()).hexdigest() for k,s in funmap(test).items() if k in bang}
assert actual==bang and len(bang)==4
print('BAM 4/4',actual)
h.case_cham2181_khoa(None)
print('case_cham2181_khoa OK')
ledger={}
for k in M:
    ts=h.MUTANTS[k][2]
    std=h._doi_chung_khac_ho(ts)+h._controls1187(k,ts)+h._controls1174(k,ts)
    extra=h._controls2192(k,ts)
    assert len(extra)==int(k.startswith('m2192_')) and len(std)==3
    assert set(ts+list(std)+list(extra))<=H[0] and not set(ts)&set(std+extra)
    ledger[k]={'targets':ts,'standard':std,'extra':extra}
(D/'controls.json').write_text(json.dumps(ledger,indent=1,sort_keys=True))
print('REGISTRY OK')
