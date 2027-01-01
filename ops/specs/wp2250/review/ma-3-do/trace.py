from graphs import *
def setup(x,w,h):
    if not h:return
    b=x['L2']
    t._k2b_master(w,lambda:x.update(V=cm(w,'name: v\n',msg='V'),R=cm(w,'name: ci\n',msg='R')))
    labels={b:'B',x['V']:'V',x['R']:'M',h:'H'}
    m=t._k2g_mod(prod)
    actual=m._git_do
    for fault in ('none','P-rc','Q-rc','P-oid','Q-oid','tree-B','tree-M','tree-V'):
        hits=[]
        def observe(root,*args,**kw):
            assert root==w and kw=={'sach':True}
            key={'rev-list':'P' if '--ancestry-path' in args else 'Q','ls-tree':'tree-'+labels.get(args[3] if len(args)>3 else '','?')}.get(args[0],args[0])
            hits.append(key)
            if fault=='none':
                text=' '.join(args)
                for oid,label in labels.items():text=text.replace(oid,label)
                print('sach=True',text)
            rc,out=actual(root,*args,**kw)
            assert rc==0
            if fault==key+'-rc' or fault==key:return 1,out
            if fault==key+'-oid':return 0,b'x\n'
            return rc,out
        with patch.object(m,'_git_do',observe),redirect_stderr(StringIO()) as err:
            try:m._kiem_phien_ban_wf(w,h,wf,b,'master')
            except SystemExit as ex:rc=ex.code
            else:rc=0
        print(fault,rc,hits,err.getvalue().strip())
        assert rc==12 and ('khác base.sha' if fault=='none' else 'KHÔNG ĐO ĐƯỢC') in err.getvalue()
with tempfile.TemporaryDirectory(dir=D) as tmp:
    rc,o,e=t._c1106(t.Ctx(prod,Path(tmp)),doi=setup)
    assert rc==12 and b'K2 CI' in e
