from diagnose import *
probes['posMb']=(3278,'if mb != 0:', 'if mb > 1:')
def check(which,name):
    mod=t._k2g_mod(script(name))
    def fixture(w,b,h):
        real=mod._git_do
        def git(root,*a,**kw):
            rc,out=real(root,*a,**kw)
            if a[0]!='merge-base':return rc,out
            assert rc==0 and a[1]=='--is-ancestor' and kw=={'sach':True}
            return which,b''
        with patch.object(mod,'_git_do',git),redirect_stderr(StringIO()) as err:
            rc=0
            try:mod._kiem_phien_ban_wf(w,h,wf,b,'master')
            except SystemExit as ex:rc=ex.code
        print(which,name,rc,err.getvalue().strip(),flush=True)
        if name=='head' and which not in (0,1):assert rc==12 and 'KHÔNG ĐO ĐƯỢC: K2 merge-base' in err.getvalue()
        if which<0 and name!='head': assert rc==0
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,err,_=t._k2b_goi(t.Ctx(prod,Path(tmp)),fixture)
        assert rc==0,err
if __name__=='__main__':
    for val in (0,1,128,-1,-15):
        for name in ('head','posMb'):check(val,name)
    probe('posMb')
