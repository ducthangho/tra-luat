import sys, tempfile, shutil, json, time, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
D=Path(__file__).resolve().parent
dev=D/'head/.claude/dev'
sys.path.insert(0,str(dev))
import packet_loop_test as t
source=(dev/'packet_loop.py').read_text()
caseids={n for n,f in t.CASES if n.startswith(('k2g2156_','k2g2210_'))}
assert len(caseids)==34
probes={
'baseH':(3287,'ban(base_sha)','ban(h)'),
'qPrev':(3298,'{h}..','{h}^..'),
'fullTree':(3278,'"--full-tree", ',''),
'caller':(2683,'if scoped else None','if scoped else _git_env_sach()'),
'scope':(2682,'_1174_SCOPED.get() or ',''),
'deadline':(2682,' or deadline is not None',''),
'prefix':(2673,'startswith("GIT_")','startswith("GIT")'),
'heads':(3268,'"--heads", ',''),
'fixed':(3267,'{target_branch}','master'),
'oid':(3301,'{c[:12]}','{m_tip[:12]}'),
'order':(3299,'sorted(p_sau_b & q_ngoai_h)','sorted(p_sau_b & q_ngoai_h, reverse=True)'),
'blob755':(3285,', b"100755" ', ' '),
'Pdest':(3297,'{m_tip}', '{target_branch}'),
'Qdest':(3298,'{m_tip}', '{target_branch}'),
'noDash':(3278,'"--", ',''),
'noZ':(3278,'"-z", ',''),
'strictP':(3297,'{base_sha}', '{h}'),
'strictQ':(3298,'{h}', '{base_sha}'),
'noMode':(3300,'ban(c) != goc','ban(c)[7:] != goc[7:]'),
'allowCase':(2673,'fullmatch(k.upper())','fullmatch(k)'),
'noMissing':(3300,'if ban(c) != goc:', 'if ban(c) and ban(c) != goc:'),
'noRemote':(3271,' and tach[1] == ref_dich.encode()', ''),
'noStrict':(3270,'len(dong) == 1', 'dong'),
'tipBlob':(3285,' and toks[1] == b"blob"',''),
'prBase':(3335,'run["pull_requests"][0]["base"]["sha"]','a.base'),
'path':(3285,' and duong_b == wf.encode("utf-8")',''),
'stalePP':(3297,'{m_tip}','refs/remotes/origin/{target_branch}'),
'staleQQ':(3298,'{m_tip}','refs/remotes/origin/{target_branch}'),
'beforeDeadline':(2681,'if remaining<=0:', 'if False:'),
'afterDeadline':(2686,'if deadline is not None and time.time()>=deadline:', 'if False:'),
'basecheck':(3275,'!= 0:', '== 1:'),
'noTimeout':(2685,', timeout=remaining',''),
'noSort':(3299,'sorted(p_sau_b & q_ngoai_h)','p_sau_b & q_ngoai_h'),
'sep':(2673,'startswith("GIT_")','startswith("GIT_")'),
}
probes['blob755']=(3285,'(b"100644", b"100755")','(b"100644",)')
probes={n:(i+3 if i>=3278 else i,a,b) for n,(i,a,b) in probes.items()}
probes['noRemote']=(3271,' and t[1] == ref_dich.encode()', '')
probes['noStrict']=(3272,'len(dung) == 1', 'dung')
probes['basecheck']=(3278,'!= 0:', '== 1:')
for i in [3266,3268,3274,3276,3281,3294]: probes['unsanitized'+str(i)]=(i,'g("','_git_do(root, "')
def write(name):
    lines=source.splitlines(keepends=True)
    i,old,new=probes[name]
    assert lines[i-1].count(old)==1,(i,old,lines[i-1])
    lines[i-1]=lines[i-1].replace(old,new)
    script=D/'probes'/name/'packet_loop.py'
    script.parent.mkdir(parents=True,exist_ok=True)
    script.write_text(''.join(lines))
    shutil.copyfile(dev/'launcher.py',script.parent/'launcher.py')
    return script
def probe(name):
    script=write(name)
    start=time.time()
    ids=caseids if not name.startswith("unsanitized") else {'k2g2210_bien_git_thua_ke_khong_tac_dung'}
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        res=t.chay_suite(script,Path(tmp),ids)
    assert set(res)==ids
    red={k:str(v)[:500] for k,v in res.items() if v is not None}
    (script.parent/'result.json').write_text(json.dumps(res,ensure_ascii=False,indent=1,default=str))
    print(name,probes[name],len(ids)-len(red),'/',len(ids),list(red),round(time.time()-start,1),flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool: list(pool.map(probe,sys.argv[1:]))
