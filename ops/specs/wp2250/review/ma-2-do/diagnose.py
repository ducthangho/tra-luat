from more_probes import *
from graphs import *
from contextlib import redirect_stdout
import subprocess
from pprint import pformat
def script(name):
    if name=='head':return prod
    n,a,b=probes[name]
    p=D/'ab_cases'/name/'packet_loop.py'
    p.parent.mkdir(exist_ok=True,parents=True)
    lines=source.splitlines(True)
    assert lines[n-1].count(a)==1
    lines[n-1]=lines[n-1].replace(a,b)
    p.write_text(''.join(lines))
    shutil.copyfile(dev/'launcher.py',p.parent/'launcher.py')
    return p

def check_cli(scenario,name):
    data={}
    def setup(x,w,h):
        if not h:return
        b=x['L2']
        # Only M or V differs from B; checkout and PR identities need not coincide.
        g(w,'checkout','-qb','temp_m',b)
        v=cm(w,'name: v\n',msg='V')
        m=v
        target='master'
        if scenario=='labels':
            m=cm(w,'name: ci\n',msg='R')
            target='rel'
            x['lease']['target_branch_neu_land']=x['runs'][0]['pull_requests'][0]['base']['ref']=x['pr_pulls'][0]['base']['ref']=target
        g(w,'push','-q','origin','HEAD:refs/heads/'+target)
        if scenario in ('firstLine','lastLine'):
            g(w,'push','-q','origin',b+':refs/heads/'+('a' if scenario=='firstLine' else 'team')+'/refs/heads/master')
        if scenario=='noPrB':
            # A different run has a different B and need not be first or last in the response.
            import copy
            other=copy.deepcopy(x['runs'][0])
            other.update(id=99,event='push')
            other['pull_requests'][0]['base']['sha']=m
            x['runs'].insert(0,other)
        g(w,'fetch','-q','origin')
        if scenario=='tracking':g(w,'update-ref','refs/remotes/origin/master',b)
        if scenario!='checkout':g(w,'checkout','-q','pr')
        rows=[r.split() for r in g(w,'ls-remote','--heads','origin','refs/heads/'+target).splitlines()]
        assert [o for o,r in rows if r=='refs/heads/'+target]==[m]
        p=set(g(w,'rev-list','--ancestry-path',b+'..'+m).split())
        q=set(g(w,'rev-list',h+'..'+m).split())
        def ls(oid):return subprocess.check_output(['git','ls-tree','-z','--full-tree',oid,'--',wf],cwd=w)
        bad=[o for o in sorted(p&q) if ls(o)!=ls(b)]
        assert bad==[v]
        data.update(B=b[:12],H=h[:12],M=m[:12],C=v[:12],branch=target,HEAD=g(w,'rev-parse','HEAD')[:12],tracking=g(w,'rev-parse','refs/remotes/origin/'+target)[:12],remote=[(o[:12],r) for o,r in rows],ds=len(p&q))
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,o,e=t._c1106(t.Ctx(script(name),Path(tmp)),doi=setup)
        expected=f"{wf}: tệp workflow tại {data['C']} trên {data['branch']} ({data['M']}) khác base.sha {data['B']}, ngoài tổ tiên của {data['H']}"
        print(scenario,name,rc,data,expected in t._txt(e),t._txt(e).split('\n')[0],flush=True)
        if name=='head':assert rc==12 and expected in t._txt(e)
        if scenario=='labels' and name!='head':assert rc==12 and expected not in t._txt(e)

def check_remote(which,name):
    mod=t._k2g_mod(script(name))
    def fixture(w,b,h):
        real=mod._git_do
        def git(root,*a,**kw):
            rc,out=real(root,*a,**kw)
            assert kw==dict(sach=True)
            if a[0]!='ls-remote':return rc,out
            assert rc==0 and out==f'{b}\trefs/heads/master\n'.encode()
            return {'noRc':(-15,out),'noAll':(0,out+b'truncated\n'),'noStrict':(0,out+out),'noSha':(0,b'master\trefs/heads/master\n')}[which]
        with patch.object(mod,'_git_do',git),redirect_stderr(StringIO()) as err:
            rc=0
            try:mod._kiem_phien_ban_wf(w,h,wf,b,'master')
            except SystemExit as ex:rc=ex.code
        print(which,name,rc,err.getvalue().strip(),flush=True)
        if name=='head':assert rc==12 and 'không đọc được tip remote' in err.getvalue()
        else: assert rc==0
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,err,_=t._k2b_goi(t.Ctx(prod,Path(tmp)),fixture)
        assert rc==0,err

if __name__=='__main__':
    fixed={'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}
    with patch.dict(os.environ,fixed):
        for scenario,names in [('tracking',['stalePP','staleQQ']),('checkout',['Qhead']),('firstLine',['firstLine']),('lastLine',['lastLine']),('noPrB',['noPrB']),('labels',['mislabel','noMsgH','noMsgTip','fixedBranchMsg','noMsgWf'])]:
            for name in ['head']+names:check_cli(scenario,name)
        for which in ['noRc','noAll','noStrict','noSha']:
            for name in ['head',which]:check_remote(which,name)
