from pathlib import Path
import sys, tempfile, json, itertools, shutil, re
from collections import Counter
D=Path(__file__).resolve().parent
dev=D/'head/.claude/dev'
sys.path.insert(0,str(dev))
import packet_loop_test as t
import packet_loop as pl
summary=Counter()
def one(tmp,state):
    c=t.Ctx(t.CANONICAL,tmp)
    ref={}
    def doi(x,w,h):
        if not h:return
        def master():
            if state=='side':
                t._g(w,'checkout','-qb','side',x['L2']+'^')
                t._k2b_cm(w,'name: s\n',msg='s')
                t._g(w,'checkout','-q','master')
                t._g(w,'merge','-q','-s','ours','--no-edit','side')
            else:
                ref['bad']=t._k2b_cm(w,'name: v\n',msg='v')
        t._k2b_master(w,master)
        ref.update(h=h,b=x['L2'],m=t._g(w,'rev-parse','origin/master'))
        def chay(script,args,sd,env):
            assert '--chu-kho-comment' not in args
            dirs={}
            for name,lines in {
                'win':f'windows: {h} mien', 'audit':f'full_mutant_audit: {h} mien', 'p3':f'mien_p3: {h} p3',
                'k2':f'mien_cong: {h} K2 — ci', 'k2b':f'mien_cong: {h} K2b — g5', 'both':f'mien_cong: {h} K2,K2b — all',
                'other':f'mien_cong: {h} K2 — another', 'k6':f'mien_cong: {h} K6 — windows', 'plain':'ok',
                'combined':f'windows: {h} mien\nfull_mutant_audit: {h} mien\nmien_p3: {h} p3',
                'stale':f'mien_cong: {ref["b"]} K2,K2b — stale',
            }.items():
                p=tmp/(name+'.json')
                p.write_text(json.dumps({'user':{'login':'ducthangho'},'body':lines}))
                dirs[name]=str(p)
            def check(label,order,missing=(),applied=(),extra=(),conflict=False,p3=False):
                cmd=[str(a) for a in args]
                if p3:cmd+=['--p3-offline','p3']
                for name in order:cmd+=['--chu-kho-comment',dirs[name]]
                parsed=pl.build_parser().parse_args(cmd)
                assert parsed.chu_kho_comment==([dirs[n] for n in order] or None)
                rc,out,err=t.run(script,cmd,c.sd(),{'PACKET_LOOP_CAM_DOC_CONG_TAC':'1'})
                miss,waive,unused,sai,txt=t._p2192_err(err)
                print(state,label,order,rc,sorted(miss),sorted(waive),sorted(unused),sai,flush=True)
                assert (rc,miss,waive,unused,sai)==(12 if missing or conflict else 0,set(missing),set(applied),set(extra),conflict),txt
                assert not t._co_banner(out) and not t._co_banner(err) and 'KHÔNG ĐO ĐƯỢC' not in txt,txt
                if state=='changed':
                    assert all(s in txt for s in ['K2 CI','khác base.sha',ref['bad'][:12],ref['b'][:12],h[:12]]),txt
                else:assert 'K2 CI' not in txt,txt
                summary[state,rc]+=1
                return rc,out,err
            bad=state=='changed'
            no=['K2'] if bad else []
            blocked=['K2','K2b'] if bad else []
            check('none',[],no)
            check('single',['plain'],no)
            check('single-with-p3',['combined'],no,p3=True)
            for o in itertools.permutations(['win','audit','p3']):check('triple',o,no,p3=True)
            for o in [['k6','plain'],['plain','k6']]:check('independent',o,blocked,[],['K6'])
            check('old-anchor',['plain','stale'],no)
            check('only-K2',['k2','plain'],['K2b'] if bad else [],['K2'] if bad else [],[] if bad else ['K2'])
            check('only-K2b',['plain','k2b'],no,['K2b'] if bad else [],[] if bad else ['K2b'])
            for o in [['k2','k2b'],['k2b','k2'],['both'],['both','both']]:check('explicit',o,[],blocked,[] if bad else ['K2','K2b'])
            for o in [['k2','other','k2b'],['other','k2b','k2']]:check('conflict',o,blocked,[],[],True)
            print('SAME INPUT',state,ref)
            return 0,b'',b''
        x['chay']=chay
    t._c1106(c,doi=doi)
with tempfile.TemporaryDirectory() as tmp:
    for state in ['side','changed']:
        p=Path(tmp)/state;p.mkdir();one(p,state)
print('CLI PASS',summary)
