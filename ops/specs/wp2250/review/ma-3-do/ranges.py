from diagnose import *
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
        rc,o,e=t._c1106(t.Ctx(prod if scname=='head' else D/'ranges'/scname/'packet_loop.py',Path(tmp)),them=payload,doi=setup)
        print(kind,changed,distinct,scname,rc,t._txt(e).replace('\n',' | '),flush=True)
        (D/'ranges'/'results.jsonl').open('a').write(json.dumps(dict(kind=kind,changed=changed,distinct=distinct,candidate=scname,rc=rc,stderr=t._txt(e),stdout=t._txt(o),**data),ensure_ascii=False)+'\n')
        ambiguous=kind!='control' and scname=='head'
        assert rc==(12 if ambiguous or changed else 0)
        if ambiguous:assert f'KHÔNG ĐO ĐƯỢC: K2 tập {kind} lỗi' in t._txt(e)
        elif changed:assert 'khác base.sha' in t._txt(e) and 'KHÔNG ĐO ĐƯỢC' not in t._txt(e)
        else:assert not t._txt(e).strip()
if __name__=='__main__':
    directory=D/'ranges'/'separated'
    directory.mkdir(parents=True,exist_ok=True)
    (D/'ranges'/'results.jsonl').write_text('')
    needle='rv = g("rev-list", *dai)'
    assert source.count(needle)==1
    (directory/'packet_loop.py').write_text(source.replace(needle,needle[:-1]+', "--")'))
    shutil.copyfile(dev/'launcher.py',directory/'launcher.py')
    with patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
        for dist,changed in ((False,False),(True,False),(True,True)):
            for k in ('control','P','Q'):
                for v in ('head','separated'):run_cli(k,changed,dist,v)
