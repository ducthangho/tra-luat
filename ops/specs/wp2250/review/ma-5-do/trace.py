from pathlib import Path
import sys,json,tempfile
D=Path(__file__).resolve().parent
dev=D/'head/.claude/dev'
sys.path.insert(0,str(dev))
import packet_loop_test_manh as M
t=M.nap(dev)
t.ROOT=Path.cwd()  # read-only git snapshot and protocol constants of the candidate
case='k2g2210_nhanh_phu_truoc_b_cho_qua'
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    for folder in ('base','head'):
        sc=D/folder/'.claude/dev/packet_loop.py'
        try:dict(t.CASES)[case](t.Ctx(sc,tmp))
        except AssertionError as e:
            print('N2',folder,type(e).__name__,str(e))
            assert folder=='base' and '12' in str(e) and 'tệp workflow đã đổi trên master' in str(e)
        else:
            assert folder=='head'
            print('N2',folder,'green')
    selected={k for k,_ in t.CASES if k.startswith('cham2181_')}|{'cong_c_k1_git_loi','k2g2156_a3_duong_hop_le'}
    res=t.chay_suite(t.CANONICAL,tmp/'extra',selected)
    print('SUPPLEMENT',res)
    assert len(selected)==7 and set(res)==selected and all(v is None for v in res.values())
muts={k for k in t.MUTANTS if k.startswith('m2192_')}|{'k2g2210_chi_q','k2g2156_bo_base_sha_to_tien'}
seen=[]
original=t.cham_dot_bien
def observe(k,targets,controls,results,suite):
    lines,errors=original(k,targets,controls,results,suite)
    print('TRACE',k,'targets',[(n,str(results[n])[:120]) for n in targets],'controls',[(n,results[n]) for n in controls])
    assert set(results)==set(targets)|set(controls)
    assert errors==0 and all(type(results[n]) is str and results[n].startswith('AssertionError:') for n in targets)
    assert all(results[n] is None for n in controls)
    assert len(controls)==len(set(controls))==(4 if k.startswith('m2192_') else 3)
    assert tuple(n for n in controls if n.startswith('wp2192_'))==t._controls2192(k,targets)
    if k.startswith('m2192_'):
        n=controls[-1];short=results.copy();del short[n]
        fail,nerr=original(k,targets,controls,short,suite)
        assert nerr==1 and 'KHÔNG CÓ' in fail[0] and n in fail[0]
        print('OMIT',k,n,'rejected')
    seen.append(k)
    return lines,errors
t.cham_dot_bien=observe
rc,ran,carrier,count=M.chay(t,[],lambda _:muts)
print('TRACE COMPLETE',rc,len(ran),carrier,count,len(seen))
assert rc==0 and count==len(muts)==len(seen)==10 and set(seen)==muts
