from empty import *
def test_env(w,b,h):
    for n in ('base','head','ifEnv'):
        m=t._k2g_mod(variant('old') if n=='base' else script(n))
        for active in (True,False):
            tok=m._1174_SCOPED.set(active)
            try:
                with patch.dict(os.environ,{'GIT_DIR':str(w.parent/'nonrepo')},clear=True):
                    rc,val=m._git_do(w,'rev-parse','HEAD')
                print('scoped',active,n,rc,val.strip()==h.encode(),flush=True)
                assert (rc==0 and val.strip()==h.encode())==(active and n!='ifEnv')
            finally:m._1174_SCOPED.reset(tok)
def two_runs(name,order):
    def setup(x,w,h):
        if not h:return
        b=x['L2']
        t._k2b_master(w,lambda:x.update(v=cm(w,'name: v\n',msg='V')))
        m=x['v']
        x['pr_pulls'][0]['base']['sha']=m
        t._k2g_copy_run(x,created_at='2026-11-04T09:03:00Z')
        x['runs'][1]['pull_requests'][0]['base']['sha']=m
        if order:x['runs'].reverse()
        print('B',b[:12],'M',m[:12],'runs',[(r['id'],r['pull_requests'][0]['base']['sha'][:12]) for r in x['runs']],end=' ')
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,o,e=t._c1106(t.Ctx(script(name),Path(tmp)),doi=setup)
        print(name,rc,t._txt(e).split('\n')[0],flush=True)
        assert rc==(12 if name=='noPrB' and not order else 0)
if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,err,_=t._k2b_goi(t.Ctx(prod,Path(tmp)),test_env)
        assert rc==0,err
    with patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
        for o in (False,True):
            for n in ('head','noPrB'):two_runs(n,o)
