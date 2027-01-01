from probe import *
from contextlib import redirect_stderr
from io import StringIO
from unittest.mock import patch

g,cm,wf=t._g,t._k2b_cm,t._K2B_WF
prod=dev/'packet_loop.py'
def variant(name):
    if name=='head':return prod
    if name=='old':return D/'ab/.claude/dev/packet_loop.py'
    p=D/'probes'/name/'packet_loop.py'
    if not p.exists():return write(name)
    return p

def cli(what,name='head'):
    info={}
    def doi(x,w,h):
        if not h:
            if what=='mode':
                x['L2']=x['base']=cm(w,mode='+x',msg='B755')
            return
        b=x['L2']
        rr=x['runs'][0]['pull_requests'][0]['base']
        pp=x['pr_pulls'][0]['base']
        if what in ('same','different','ancestor','mode'):
            x.update(cmt={'id':9,'user':{'login':'ducthangho','type':'User'},'author_association':'OWNER','body':f'windows: {h} mien\nfull_mutant_audit: {h} mien\n'})
        if what=='ancestor':
            g(w,'push','-q','origin','HEAD:master')
            g(w,'fetch','-q','origin')
        if what=='tag':g(w,'push','-q','origin','HEAD:refs/tags/team/refs/heads/master')
        if what=='collision':
            g(w,'push','-q','origin','HEAD:refs/heads/team/refs/heads/master')
            info['ls-remote']=g(w,'ls-remote','--heads','origin','refs/heads/master').splitlines()
        if what=='missing':
            rr['sha']='8'*40
            info['merge-base_rc']=t.subprocess.run(['git','merge-base','--is-ancestor',rr['sha'],b],cwd=w,capture_output=True).returncode
        if what=='unrelated':
            rr['sha']=g(w,'commit-tree',h+'^{tree}','-m','unrelated')
            info['merge-base_rc']=t.subprocess.run(['git','merge-base','--is-ancestor',rr['sha'],b],cwd=w,capture_output=True).returncode
        if what=='mode':
            rr['sha']=pp['sha']=b
        if what in ('same','different','stale','release','Bnew','two','change','subdir','modeChange'):
            g(w,'checkout','-qb','remote_changes',b)
            if what=='two':
                v=cm(w,'name: v\n',msg='V')
                v2=cm(w,'name: v2\n',msg='V2')
                tip=cm(w,'name: ci\n',msg='R')
                info.update(first=min(v,v2)[:12],last=max(v,v2)[:12],tip=tip[:12])
            elif what=='modeChange':
                v=cm(w,mode='+x',msg='V755')
                tip=cm(w,mode='-x',msg='M')
                info.update(v=v[:12])
            else:
                tip=cm(w,None if what in ('same','subdir') else 'name: pr\n',msg='M')
            branch='release' if what=='release' else 'master'
            if what=='Bnew':rr['sha']=pp['sha']=tip
            if what=='release':
                x['lease']['target_branch_neu_land']=rr['ref']=pp['ref']=branch
            g(w,'push','-q','origin','HEAD:refs/heads/'+branch)
            g(w,'fetch','-q','origin')
            if what=='stale':g(w,'update-ref','refs/remotes/origin/master',b)
            g(w,'checkout','-q','pr')
            if what=='subdir':
                def runsub(sc,args,sd,env):
                    args[args.index('--root')+1]=w/'docs'
                    return t.run(sc,args,sd,env)
                x['chay']=runsub
        m=g(w,'rev-parse','refs/heads/master') if what=='collision' else g(w,'ls-remote','--heads','origin','refs/heads/'+rr['ref']).split()[0]
        if what not in ('missing','unrelated'):
            p=set(g(w,'rev-list','--ancestry-path',rr['sha']+'..'+m).split())
            q=set(g(w,'rev-list',h+'..'+m).split())
            def ls(c):return t.subprocess.check_output(['git','ls-tree','-z','--full-tree',c,'--',wf],cwd=w)
            ds=sorted(p&q)
            info.update(P=len(p),Q=len(q),d=len(ds),diff=[c[:12] for c in ds if ls(c)!=ls(rr['sha'])])
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        c=t.Ctx(variant(name),Path(tmp))
        them={wf:'name: pr\n'} if what in ('same','different','ancestor','mode') else None
        rc,o,e=t._c1106(c,them=them,doi=doi,git_loi=what=='mock')
        print(what,name,'rc',rc,info,'|',t._txt(e).split('CHƯA ĐỦ')[0].strip().replace('\n',' | ')[:480],flush=True)
        return rc,t._txt(e)
if __name__=='__main__':
    for label,extra in [
        ('collision',['old']),('normal',[]),('missing',[]),('unrelated',[]),('different',['baseH']),('same',['baseH']),
        ('ancestor',['qPrev']),('stale',['Pdest','Qdest']),('release',['fixed']),('Bnew',['prBase']),
        ('mode',['blob755']),('two',['order','oid']),('subdir',['fullTree']),('mock',['old']),
        ('modeChange',['noMode'])]:
        for k in ['head']+extra:cli(label,k)
