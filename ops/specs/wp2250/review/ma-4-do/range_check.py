"""Replay the four range_check.log cases, then also change the workflow at M."""
from ranges import *
from contextlib import redirect_stderr

def check(k,kind):
    files={}
    info={}
    def setup(x,w,h):
        b=x['L2']
        if not h:
            if kind=='keep':
                tip=g(w,'commit-tree',b+'^{tree}','-p',b,'-m','M')
            elif kind=='change':
                g(w,'checkout','-qb','changed',b)
                tip=cm(w,'name: v\n',msg='V')
                g(w,'checkout','-q','master')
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
            (w/name).mkdir()
            (w/name/'report.md').write_text('fixture\n')
            g(w,'add','--',name)
            cm(w,msg='working')
        root_head=g(w,'rev-parse','HEAD')
        row=' '.join([k,str(kind!='equal'),b,h,tip,root_head,g(w,'ls-files','--',name)])
        print(row,flush=True)
        if kind!='change':
            assert row in Path('/tmp/wp2250-m3/range_check.log').read_text().splitlines()
        assert g(w,'ls-files','--',name)==name+'/report.md'
        assert g(w,'status','--porcelain')==''
        assert g(w,'ls-remote','--heads','origin','refs/heads/master').split()[0]==tip
        assert g(w,'ls-remote','origin','refs/pull/55/head').split()[0]==h
        assert (root_head==h)==(k=='P')
        assert x['runs'][0]['pull_requests'][0]['base']['sha']==b
        def tree(oid): return ('ls-tree','-z','--full-tree',oid,'--',wf)
        def validate(rc,err,ambiguous):
            assert rc==(12 if ambiguous or kind=='change' else 0)
            if ambiguous:
                assert f'KHÔNG ĐO ĐƯỢC: K2 tập {k} lỗi' in err
            elif kind=='change':
                assert 'KHÔNG ĐO' not in err and f'tại {tip[:12]} trên master ({tip[:12]}) khác base.sha {b[:12]}, ngoài tổ tiên của {h[:12]}' in err
            else:assert not err.strip()
        for module in ['r3','head']:
            m=t._k2g_mod(variant(module))
            for wd in (w,w/'docs'):
                calls=[]
                orig=m._git_do
                def record(cwd,*cmd,**kw):
                    assert cwd==wd and kw=={'sach':True}
                    result=orig(cwd,*cmd,**kw)
                    calls.append((cmd,result))
                    return result
                with patch.object(m,'_git_do',record),redirect_stderr(StringIO()) as err:
                    try:
                        m._kiem_phien_ban_wf(wd,h,wf,b,'master')
                        rc=0
                    except SystemExit as ex:rc=ex.code
                expected=[('rev-parse','--is-shallow-repository'),('ls-remote','--heads','origin','refs/heads/master'),
                          ('cat-file','-e',tip+'^{commit}'),('merge-base','--is-ancestor',b,tip),tree(tip),tree(b)]
                suffix=('--',) if module=='head' else ()
                ambiguous=(module=='r3' and wd==w)
                expected.append(('rev-list','--ancestry-path',b+'..'+tip,*suffix))
                if not (ambiguous and k=='P'):expected.append(('rev-list',h+'..'+tip,*suffix))
                if not ambiguous and kind!='equal':expected.append(tree(tip))
                assert [c[0] for c in calls]==expected
                assert [c[1][0] for c in calls]==[0]*(len(calls)-int(ambiguous))+[128]*int(ambiguous)
                for cmd,(code,out) in calls:
                    if cmd[0]=='rev-list' and not code:
                        assert out.splitlines()==([] if kind=='equal' else [tip.encode()])
                print('K2',k,kind,module,wd.name,'rc',rc,'argv',len(calls),'OK',err.getvalue().strip(),flush=True)
                validate(rc,err.getvalue(),ambiguous)
                with (D/'argv.jsonl').open('a') as log:
                    log.write(json.dumps(dict(k=k,kind=kind,module=module,wd=wd.name,rc=rc,calls=[(cmd,code,out.decode()) for cmd,(code,out) in calls]))+'\n')
        def cli(sc,args,sd,env):
            for module in ('r3','head'):
                rc,o,e=t.run(variant(module),args,sd,env)
                print('CLI',k,kind,module,rc,t._txt(e),flush=True)
                validate(rc,t._txt(e),module=='r3')
            return rc,o,e
        x['chay']=cli
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,o,e=t._c1106(t.Ctx(prod,Path(tmp)),them=files,doi=setup)
        assert rc==(12 if kind=='change' else 0)

if __name__=='__main__':
    (D/'argv.jsonl').write_text('')
    with patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
        for k in ['P','Q']:
            for kind in ['equal','keep','change']:check(k,kind)
    print('24 K2 calls and 12 CLI calls checked')
