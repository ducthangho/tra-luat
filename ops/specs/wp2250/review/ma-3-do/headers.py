from extra import *
def setup(w,b,h):
    for n,opts,paths in [('treeCount',[],[wf,t._K2B_WF2]),('hdrCount',['-l'],[wf])]:
        raw=subprocess.check_output(['git','ls-tree','-z','--full-tree',*opts,b,'--',*paths],cwd=w)
        if n=='treeCount':
            assert raw.count(b'\0')==2
            rows=raw.rstrip(b'\0').split(b'\0')
            raw=b'\0'.join(reversed(rows))+b'\0'
            assert raw.split(b'\0')[0].endswith(wf.encode())
        else:assert len(raw.partition(b'\t')[0].split())==4
        print(n,raw)
        for name in ('head',n):
            m=t._k2g_mod(script(name))
            real=m._git_do
            def git(root,*args,**kw):
                rc,data=real(root,*args,**kw)
                return (rc,raw) if args[0]=='ls-tree' else (rc,data)
            with patch.object(m,'_git_do',git),redirect_stderr(StringIO()) as err:
                try:m._kiem_phien_ban_wf(w,h,wf,b,'master');rc=0
                except SystemExit as ex:rc=ex.code
            print(n,name,rc,err.getvalue().strip())
            assert rc==(12 if name=='head' else 0)
with tempfile.TemporaryDirectory(dir=D) as tmp:
    rc,e,_=t._k2b_goi(t.Ctx(prod,Path(tmp)),setup)
    assert rc==0,e
