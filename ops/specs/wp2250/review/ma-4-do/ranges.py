import sys,tempfile,json,os,subprocess
from pathlib import Path
from unittest.mock import patch
from io import StringIO
D=Path(__file__).resolve().parent
dev=D/'head/.claude/dev'
sys.path.insert(0,str(dev))
import packet_loop_test as t
g,cm,wf=t._g,t._k2b_cm,t._K2B_WF
prod=dev/'packet_loop.py'
source=prod.read_text()
def variant(name):
    return {'head':prod,'r3':D/'r3/.claude/dev/packet_loop.py','separated':D/'ranges/separated/packet_loop.py'}[name]

import hashlib
def run_cli(kind,changed,distinct,scname):
    payload={}
    data={}
    def setup(x,w,h):
        b=x['L2']
        if not h:
            blob=g(w,'rev-parse',b+'^{tree}')
            if changed:
                g(w,'checkout','-qb','changed',b)
                tip=cm(w,'name: v\n',msg='V')
                g(w,'checkout','-q','master')
            else:tip=g(w,'commit-tree',blob,'-p',b,'-m','M') if distinct else b
            name=b+'..'+tip
            if kind=='P':payload[name+'/report.md']='fixture\n'
            if kind=='control':payload[name+'.txt/report.md']='fixture\n'
            data.update(B=b,M=tip)
            return
        m=data['M']
        data['H']=h
        if b!=m:
            g(w,'push','-q','origin',m+':refs/heads/master')
            g(w,'fetch','-q','origin')
        x['pr_pulls'][0]['base']['sha']=m
        if kind=='Q':
            g(w,'checkout','-qb','scratch',h)
            (w/(h+'..'+m)).mkdir()
            (w/(h+'..'+m)/'report.md').write_text('fixture\n')
            g(w,'add','--',h+'..'+m)
            cm(w,msg='working')
        name=(h if kind=='Q' else b)+'..'+m+('.txt' if kind=='control' else '')
        data['path']=name
        assert g(w,'status','--porcelain')==''
        assert g(w,'ls-files','--',name)==name+'/report.md'
        assert g(w,'ls-remote','--heads','origin','refs/heads/master').split()[0]==m
        assert g(w,'ls-remote','origin','refs/pull/55/head').split()[0]==h
        assert g(w,'rev-parse','--is-shallow-repository')=='false'
        m0=t._k2g_mod(prod)
        clean=m0._git_env_sach()
        def git(*args):
            return subprocess.run(['git',*args],cwd=w,env=clean,capture_output=True)
        p,q=('rev-list','--ancestry-path',b+'..'+m),('rev-list',h+'..'+m)
        for label,args in [('P',p),('Q',q)]:
            orig=git(*args)
            end=git(*args,'--')
            assert end.returncode==0
            assert orig.returncode==(128 if kind==label else 0)
            assert set(end.stdout.decode().splitlines())==({m} if distinct else set())
            data[label]=dict(rc=orig.returncode,err=orig.stderr.decode().strip(),with_dash=end.stdout.decode().splitlines())
        def ls(oid):
            r=git('ls-tree','-z','--full-tree',oid,'--',wf)
            assert r.returncode==0
            return r.stdout
        assert (ls(m)!=ls(b))==changed
        data.update(root_head=g(w,'rev-parse','HEAD'),clean=True,tree_B=ls(b).decode(),tree_M=ls(m).decode())
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,o,e=t._c1106(t.Ctx(variant(scname),Path(tmp)),them=payload,doi=setup)
        print(kind,changed,distinct,scname,rc,t._txt(e).replace('\n',' | '),flush=True)
        (D/'ranges'/'results.jsonl').open('a').write(json.dumps(dict(kind=kind,changed=changed,distinct=distinct,candidate=scname,rc=rc,stderr=t._txt(e),stdout=t._txt(o),**data),ensure_ascii=False)+'\n')
        ambiguous=kind!='control' and scname=='r3'
        assert rc==(12 if ambiguous or changed else 0)
        if ambiguous:assert f'KHÔNG ĐO ĐƯỢC: K2 tập {kind} lỗi' in t._txt(e)
        elif changed:assert f"tại {data['M'][:12]} trên master ({data['M'][:12]}) khác base.sha {data['B'][:12]}, ngoài tổ tiên của {data['H'][:12]}" in t._txt(e) and 'KHÔNG ĐO ĐƯỢC' not in t._txt(e)
        else:assert not t._txt(e).strip() and data['H'] in t._txt(o)
if __name__=='__main__':
    (D/'ranges'/'results.jsonl').write_text('')
    with patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
        for dist,changed in ((False,False),(True,False),(True,True)):
            for k in ('control','P','Q'):
                for v in ('r3','head','separated'):run_cli(k,changed,dist,v)

    def rows(path):
        values=[json.loads(line) for line in path.read_text().splitlines()]
        table={(r['kind'],r['distinct'],r['changed'],r['candidate']):r for r in values}
        assert len(values)==len(table)
        return table
    current=rows(D/'ranges/results.jsonl')
    old=rows(Path('/tmp/wp2250-m3/ranges/results.jsonl'))
    assert len(current)==27 and len(old)==18
    for (kind,distinct,changed,v),record in current.items():
        ref=old[kind,distinct,changed,'head' if v=='r3' else 'separated']
        assert all(record[k]==ref[k] for k in ('B','H','M','path','root_head','tree_B','tree_M','rc','stderr','stdout')), (record,ref)
        for pos in 'PQ':
            assert record[pos]['rc']==ref[pos]['rc'] and record[pos]['with_dash']==ref[pos]['with_dash']
            if kind==pos:assert "both revision and filename" in record[pos]['err']
    print('27/27 CLI replays matched r3 fixtures and reference outcomes')
