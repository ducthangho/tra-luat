from ranges import *
import importlib.util, shutil
oldspec=importlib.util.spec_from_file_location('r3tests',D/'r3/.claude/dev/packet_loop_test.py')
r3=importlib.util.module_from_spec(oldspec)
sys.modules[oldspec.name]=r3
oldspec.loader.exec_module(r3)
a='k2g2210_'
new={a+'bo_gach_'+k for k in 'pq'}
changed={a+'q_'+x for x in ('first_parent','cha_thu_nhat','gioi_han','max_parents','doc_nhanh_cuc_bo','cha_cua_h','ref_theo_doi','tu_head')}
assert set(t.MUTANTS)-set(r3.MUTANTS)==new
assert not set(r3.MUTANTS)-set(t.MUTANTS)
assert {k for k in r3.MUTANTS if k.startswith(a) and r3.MUTANTS[k]!=t.MUTANTS[k]}==changed
assert {k for k,_ in t.CASES}-{k for k,_ in r3.CASES}=={a+'ten_trung_khoang_commit'}
test=(dev/'packet_loop_test.py').read_text()
r3prod=variant('r3').read_text()
def call_lines(src):return [line for line in src.splitlines() if ' = tap(' in line and ('p_sau_b' in line or 'q_ngoai_h' in line)]
assert call_lines(source)==[line[:-1]+', "--")' for line in call_lines(r3prod)]
touch={}
for k,(needle,repl,targets) in t.MUTANTS.items():
    if k in t.MUTANTS_NHAM_TEST:continue
    pairs=t._cap_thay_the(needle,repl)
    if not any(u in v for v in call_lines(source) for u,_ in pairs):continue
    assert len(pairs)==1 and source.count(needle)==1,k
    body,istest,missing=t._phan_loai_dot_bien(k,pairs,source,test)
    assert not (istest or missing) and body==source
    candidate=source.replace(needle,repl,1)
    diff=[(i,l,r) for i,(l,r) in enumerate(zip(source.splitlines(),candidate.splitlines()),1) if l!=r]
    assert len(diff)==1 and diff[0][0] in (3301,3302)
    pos='PQ'[diff[0][0]-3301]
    if k in new:
        assert k==a+'bo_gach_'+pos.lower()
        assert diff[0][2]==diff[0][1].replace(', "--")',')')
        assert targets==[a+'ten_trung_khoang_commit']
    else:
        u,v,prior=r3.MUTANTS[k]
        assert prior==targets and r3prod.count(u)==1
        assert call_lines(candidate)==[line[:-1]+', "--")' for line in call_lines(r3prod.replace(u,v,1))]
    print('UNIQUE',k,pos,diff[0][0],diff[0][2].strip(),targets,flush=True)
    touch[k]=candidate
assert new|changed<=set(touch)
print('TOTAL',len(touch),'Q updated',len(changed),'new',len(new),flush=True)
def exercise(label,path,ids):
    with tempfile.TemporaryDirectory(dir=D) as td:
        results=t.chay_suite(path,Path(td),set(ids))
        assert set(results)==set(ids)
        for n in sorted(results):
            value=results[n]
            print('CASE',label,n,'green' if value is None else str(value)[:230],flush=True)
        return results
ids={a+'ten_trung_khoang_commit',a+'loi_git_va_argv'}
assert all(not v for v in exercise('r4',prod,ids).values())
for m in ('r3','separated'):
    got=exercise(m,variant(m),ids)
    if m=='r3':
        assert 'k2b trung_p' in got[a+'ten_trung_khoang_commit'] and 'K2 tập P lỗi' in got[a+'ten_trung_khoang_commit']
        assert 'k2b argv: rc=0' in got[a+'loi_git_va_argv']
    else:assert all(v is None for v in got.values())
for k in sorted(new|changed):
    p=D/'mutants'/k/'packet_loop.py'
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(touch[k])
    shutil.copyfile(dev/'launcher.py',p.parent/'launcher.py')
    target=t.MUTANTS[k][2][0]
    pos=k[-1]
    got=exercise(k,p,ids if k in new else [target,a+'ten_trung_khoang_commit'])
    assert type(got[target]) is str and got[target].startswith('AssertionError:'),(k,got)
    if k in new:
        assert 'k2b trung_'+pos in got[target] and 'K2 tập '+pos.upper()+' lỗi' in got[target]
        assert 'k2b argv: rc=0' in got[a+'loi_git_va_argv']
    else:
        assert 'KHÔNG ĐO ĐƯỢC' not in got[target],got
        assert got[a+'ten_trung_khoang_commit'] is None,got
print('All 10 targeted checks matched')
