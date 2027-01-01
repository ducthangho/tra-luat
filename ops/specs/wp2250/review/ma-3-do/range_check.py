from ranges import *
from contextlib import redirect_stderr
def check(k,delta):
    files={}
    info={}
    def setup(x,w,h):
        b=x['L2']
        if not h:
            if delta:
                tip=g(w,'commit-tree',b+'^{tree}','-p',b,'-m','M')
            else:tip=b
            info['tip']=tip
            if k=='P':files[b+'..'+tip+'/report.md']='fixture\n'
            return
        tip=info['tip']
        g(w,'push','-q','origin',tip+':refs/heads/master')
        g(w,'fetch','-q','origin')
        x['pr_pulls'][0]['base']['sha']=tip
        name=(h if k=='Q' else b)+'..'+tip
        if k=='Q':
            g(w,'checkout','-qb','scratch',h)
            (w/name).mkdir(); (w/name/'report.md').write_text('fixture\n')
            g(w,'add','--',name); cm(w,msg='working')
        print(k,delta,b,h,tip,g(w,'rev-parse','HEAD'),g(w,'ls-files','--',name),flush=True)
        assert g(w,'ls-files','--',name)==name+'/report.md'
        assert g(w,'status','--porcelain')==''
        for module in ['old','head']:
            m=t._k2g_mod(variant(module))
            for wd in (w,w/'docs'):
                with redirect_stderr(StringIO()) as err:
                    try:
                        m._kiem_phien_ban_wf(wd,h,wf,b,'master')
                        rc=0
                    except SystemExit as ex:rc=ex.code
                print('K2',module,wd.name,rc,err.getvalue().strip(),flush=True)
                if module=='head':
                    assert rc==(12 if wd==w else 0)
                elif wd==w:assert rc==0
        def cli(sc,args,sd,env):
            for f in (variant('old'),prod):
                rc,o,e=t.run(f,args,sd,env)
                print('CLI',f.parts[-4],rc,t._txt(e),flush=True)
                assert rc==(0 if f!=prod else 12)
            return rc,o,e
        x['chay']=cli
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,o,e=t._c1106(t.Ctx(prod,Path(tmp)),them=files,doi=setup)
        assert rc==12 and f'K2 tập {k} lỗi' in t._txt(e)
if __name__=='__main__':
    with patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
        for k in ['P','Q']:
            for delta in [False,True]:check(k,delta)
    script=D/'ranges'/'separated'/'packet_loop.py'
    with tempfile.TemporaryDirectory(dir=D) as td:
        res=t.chay_suite(script,Path(td),caseids)
        assert set(res)==caseids
        (D/'ranges'/'suite.json').write_text(json.dumps(res,ensure_ascii=False,indent=2,default=str))
        failed={n:x for n,x in res.items() if x is not None}
        print('SEPARATED',len(res)-len(failed),'/',len(res),failed,flush=True)
        assert list(failed)==['k2g2210_loi_git_va_argv']
