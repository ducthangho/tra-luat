from diagnose import *
def fixture(w,b,h):
    path='.github/workflows/a b.yml'
    g(w,'checkout','-qb','rel',b)
    (w/path).write_text('name: sub\n')
    g(w,'add',path)
    base=cm(w,msg='test-base')
    tip=cm(w,msg='test-tip')
    g(w,'push','-q','origin','rel')
    g(w,'checkout','-q','pr')
    expected=[('rev-parse','--is-shallow-repository'),('ls-remote','--heads','origin','refs/heads/rel'),('cat-file','-e',tip+'^{commit}'),('merge-base','--is-ancestor',base,tip)]
    def tree(oid):return ('ls-tree','-z','--full-tree',oid,'--',path)
    expected.extend([tree(tip),tree(base),('rev-list','--ancestry-path',base+'..'+tip),('rev-list',h+'..'+tip),tree(tip)])
    def one(name, fault):
        calls=[]
        m=t._k2g_mod(script(name))
        original=m._git_do
        def record(root,*args,**kw):
            calls.append(args)
            assert root==w and kw==dict(sach=True)
            rc,data=original(root,*args,**kw)
            if args[0]=='ls-tree':
                if fault=='tipBlob':data=data.replace(b' blob ',b' tree ')
                if fault=='path':data=data.replace(path.encode(),wf.encode())
            return rc,data
        with patch.object(m,'_git_do',record),redirect_stderr(StringIO()) as err:
            rc=0
            try:m._kiem_phien_ban_wf(w,h,path,base,'rel')
            except SystemExit as ex:rc=ex.code
        print(name,fault,'rc',rc,'argv_match',calls==expected,err.getvalue().strip(),flush=True)
        if name=='head' and not fault:assert rc==0 and calls==expected
        if name in ['noDash','noPeel','heads']:assert rc==0 and calls!=expected
        if name=='fixedWf':assert rc==12
        if fault:assert rc==(12 if name=='head' else 0)
    for name in ('head','noDash','noPeel','heads','fixedWf'):one(name,None)
    for fault in ('path','tipBlob'):
        for name in ('head',fault):one(name,fault)
with tempfile.TemporaryDirectory(dir=D) as td:
    rc,err,_=t._k2b_goi(t.Ctx(prod,Path(td)),fixture)
    assert rc==0,err
