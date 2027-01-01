from diagnose import *
from types import SimpleNamespace
from subprocess import CompletedProcess
def run(name,ids):
    with tempfile.TemporaryDirectory(dir=D) as td:
        res=t.chay_suite(script(name),Path(td),set(ids))
        assert set(res)==set(ids)
        print(name,[(k,str(v)[:180]) for k,v in res.items()],flush=True)
def legacy_timeout():
    for n in ('head','beforeDeadline','afterDeadline','fixedTimeout','noCap'):
        m=t._k2g_mod(script(n))
        for start,end,dl in [(100,100,99),(100,101,101),(100,100,101),(100,100,901)]:
            calls=[]
            def fake(*args,**kwargs):
                calls.append(kwargs.get('timeout'));return CompletedProcess([],0,b'ok',b'')
            with patch.object(m.time,'time',side_effect=[start,end]),patch.object(m.subprocess,'run',fake):
                z=m._git_do(Path('/r'),'status',deadline=dl)
            print(n,(start,end,dl),z,calls,flush=True)
def check_mode():
    for n in ('head','noMode'):
        for label,v,r in [('blob',dict(wf='name: v\n'),dict(wf='name: ci\n')),('mode',dict(mode='+x'),dict(mode='-x')),('delete',dict(xoa=True),dict(wf='name: ci\n'))]:
            def doi(x,w,h):
                if h:t._k2b_master(w,lambda:(cm(w,msg='V',**v),cm(w,msg='R',**r),cm(w,msg='M')))
            with tempfile.TemporaryDirectory(dir=D) as td:
                rc,o,e=t._c1106(t.Ctx(script(n),Path(td)),doi=doi)
                print(n,label,rc,t._txt(e).split('\n')[0],flush=True)
                assert rc==(0 if n=='noMode' and label=='mode' else 12)
                if rc:assert 'khác base.sha' in t._txt(e)
def check_mock():
    fn='cong_c_k1_git_loi'
    for name in ('head','r1signature','no_forward','no_k2_fault'):
        orig=t._rev_list_loi
        import inspect
        line=inspect.getsource(orig)
        if name=='r1signature':line=line.replace(', **kw','')
        if name=='no_forward':line=line.replace('that(root, *x, **kw)','that(root, *x)')
        if name=='no_k2_fault':line=line.replace('if lenh in x[:3]','if not kw and lenh in x[:3]')
        env=t.__dict__.copy()
        exec(line,env)
        def wrapped(*a,**kw):
            rc,o,e=env['_rev_list_loi'](*a,**kw)
            print(name,'rc',rc,'K2',t._txt(e).splitlines()[1:2],flush=True)
            return rc,o,e
        with patch.object(t,'_rev_list_loi',wrapped):run('head',[fn])
def nt():
    # Only emulate the platform branch in the fixture, never change system os.name.
    ids=['k2g2210_moi_truong_sach_dung_hop_dong']
    for platform in ('posix','nt'):
        print('os.name fixture-only',platform)
        with patch.object(t,'os',SimpleNamespace(name=platform,environ=os.environ,devnull=os.devnull)):
            for n in ('head','noCaseWin','badPrefix'):run(n,ids)
if __name__=='__main__':
    nt()
    legacy_timeout()
    check_mode()
    check_mock()
    for n in ('head','beforeDeadline','afterDeadline','fixedTimeout','noCap'):
        run(n,['wp1174_lifecycle_first_publication'])
