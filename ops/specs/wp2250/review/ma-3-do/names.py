from diagnose import *
def test(w,b,h):
    m=t._k2g_mod(prod)
    g(w,'checkout','-q','master')
    v=cm(w,'name: v\n',msg='V')
    tip=cm(w,'name: ci\n',msg='M')
    g(w,'push','-q','origin','master')
    g(w,'checkout','-q','pr')
    for name in [b+'..'+tip,h+'..'+tip,tip,b,h]:
        f=w/name
        f.write_text('a\n')
        with redirect_stderr(StringIO()) as err:
            try:
                m._kiem_phien_ban_wf(w,h,wf,b,'master')
                rc=0
            except SystemExit as ex:rc=ex.code
        print(name,'rc',rc,err.getvalue().strip(),flush=True)
        f.unlink()
    for path in ('.github/workflows/Chữ viết.yml','.github/workflows/a\tb.yml','.github/workflows/a\nb.yml','.github/workflows/html[2].yml','.github/workflows/sub file.yaml','.github/workflows/a*b.yml'):
        f=w/path
        f.write_text('name: test\n')
        g(w,'add','--',path)
        start=cm(w,msg='first')
        end=cm(w,msg='last')
        g(w,'push','-q','origin','HEAD:refs/heads/release-2.3')
        with redirect_stderr(StringIO()) as err:
            try:
                m._kiem_phien_ban_wf(w,h,path,start,'release-2.3')
                rc=0
            except SystemExit as ex:rc=ex.code
        print(repr(path),rc,err.getvalue().strip(),flush=True)
with tempfile.TemporaryDirectory(dir=D) as tmp:
    rc,e,_=t._k2b_goi(t.Ctx(prod,Path(tmp)),test)
    assert rc==12 and 'khác base.sha' in e
