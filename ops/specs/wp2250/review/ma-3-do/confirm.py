from extra import *
from subprocess import CompletedProcess,TimeoutExpired
from contextlib import ExitStack
def runorder():
    for reversed_order in (True,False):
        for new_good in (True,False):
            def setup(x,w,h):
                if not h:return
                b=x['L2']
                t._k2b_master(w,lambda:x.update(v=cm(w,'name: v\n',msg='V')))
                v=x['v']
                x['pr_pulls'][0]['base']['sha']=v
                t._k2g_copy_run(x,created_at='2026-11-04T09:03:00Z')
                x['runs'][0]['pull_requests'][0]['base']['sha']=b if new_good else v
                x['runs'][1]['pull_requests'][0]['base']['sha']=v if new_good else b
                if reversed_order:x['runs'].reverse()
                print('B',b[:12],'H',h[:12],'M',v[:12],'runs',[(r['id'],r['pull_requests'][0]['base']['sha'][:12]) for r in x['runs']],end=' ')
            for n in ('head','lastRun','lastSelected','noPrB'):
                with tempfile.TemporaryDirectory(dir=D) as tmp:
                    rc,o,e=t._c1106(t.Ctx(script(n),Path(tmp)),doi=setup)
                    print(n,rc,t._txt(e).split('\n')[0],flush=True)
                    good=new_good
                    if (reversed_order and n in ('lastRun','lastSelected')) or (not reversed_order and n=='noPrB'):good=not good
                    assert rc==(0 if good else 12)
                    if rc:assert 'khác base.sha' in t._txt(e)
def faults(w,b,h):
    def check(name,action,selector,edit):
        m=t._k2g_mod(script(name))
        called=[]
        real=m._git_do
        def layer(root,*a,**kw):
            assert root==w and kw=={'sach':True}
            called.append(a[0])
            r=real(root,*a,**kw)
            assert r[0]==0
            return edit(r) if a[0]==selector else r
        with patch.object(m,'_git_do',layer),redirect_stderr(StringIO()) as err:
            try:
                m._kiem_phien_ban_wf(w,h,wf,b,'master')
                rc=0
            except SystemExit as ex:rc=ex.code
        print(action,name,rc,called,err.getvalue().strip(),flush=True)
        assert rc==(12 if name=='head' else 0)
        if rc:assert 'KHÔNG ĐO ĐƯỢC' in err.getvalue() and called[-1]==selector
    for action,selector,edit in (
        ('shallowRc','rev-parse',lambda r:(-15,r[1])),
        ('catNeg','cat-file',lambda r:(-15,r[1])),
        ('remotePos','ls-remote',lambda r:(128,r[1])),
        ('treeCount','ls-tree',lambda r:(0,r[1]+r[1])),
        ('hdrCount','ls-tree',lambda r:(0,r[1].split(b' blob ')[0]+b' blob\t'+wf.encode()+b'\0'))):
        for n in ('head',action):check(n,action,selector,edit)
def deadlines():
    for name in ['old','head','timeStart','timeEnd','capUnder','withoutLimit','fixedTimeout','afterDeadline','noSubErr','noOSError','noValueError','envSuffix','extraGit']:
        m=t._k2g_mod(variant(name) if name=='old' else script(name))
        for start,end,dl in [(100,100,100),(100,101,101),(100,100,101),(100,100,901),(100,100,None)]:
            with patch.object(m.time,'time',side_effect=[start,end]),patch.object(m.subprocess,'run',return_value=CompletedProcess([],0,b'ok',b'')) as sub:
                rc,out=m._git_do(Path('/r'),'status',deadline=dl)
                timeout=sub.call_args.kwargs.get('timeout') if sub.called else None
                if name in ('old','head'):
                    assert (rc,out)==((-1,b'') if dl and end>=dl else (0,b'ok'))
                    assert timeout==(None if dl==start else (300 if dl is None else min(dl-start,300)))
                if name in ('old','head','timeStart','timeEnd','capUnder','withoutLimit','fixedTimeout','afterDeadline'):
                    print('clock',name,start,end,dl,rc,out,timeout,flush=True)
        for exc in (TimeoutExpired('git',1),OSError(),ValueError()):
            with patch.object(m.subprocess,'run',side_effect=exc):
                try:val=m._git_do(Path('/r'),'status')
                except type(exc):val='raised'
                if name in ('old','head'):assert val==(-1,b'')
                if name in ('old','head','noSubErr','noOSError','noValueError'):print('except',name,type(exc).__name__,val)
        if name in ('head','envSuffix','extraGit'):
            with patch.dict(os.environ,{'GIT_CONFIG_KEY_':'x','GIT_CONFIG_VALUE_':'x','GIT_PREFIX':'x','GIT_CONFIG_KEY_1':'1','GIT_CONFIG_VALUE_1':'1','HOME':'/home'},clear=True):
                env=m._git_env_sach()
                print('env',name,env)
                if name=='head':assert set(env)=={'GIT_CONFIG_KEY_1','GIT_CONFIG_VALUE_1','HOME','GIT_NO_REPLACE_OBJECTS','GIT_GRAFT_FILE'}
if __name__=='__main__':
    with patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
        runorder()
        with tempfile.TemporaryDirectory(dir=D) as tmp:
            rc,e,_=t._k2b_goi(t.Ctx(prod,Path(tmp)),faults)
            assert rc==0,e
        deadlines()
