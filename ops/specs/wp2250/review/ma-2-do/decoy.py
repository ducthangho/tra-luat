from graphs import *
def run(name):
    def setup(x,w,h):
        if not h:
            decoy=w/'docs'/wf
            decoy.parent.mkdir(parents=True)
            decoy.write_text('name: decoy\n')
            g(w,'add','docs/'+wf)
            x['L2']=x['base']=cm(w,msg='added decoy')
            return
        b=x['L2']
        x['runs'][0]['pull_requests'][0]['base']['sha']=x['pr_pulls'][0]['base']['sha']=b
        def master():x.update(M=cm(w,'name: v\n',msg='V'))
        t._k2b_master(w,master)
        def subdir(sc,args,sd,env):
            args[args.index('--root')+1]=w/'docs'
            return t.run(sc,args,sd,env)
        x['chay']=subdir
        for opts in [[],['--full-tree']]:
            def tree(s):return t.subprocess.check_output(['git','ls-tree','-z',*opts,s,'--',wf],cwd=w/'docs')
            print(name,opts,'B==M?',tree(b)==tree(x['M']))
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        rc,o,e=t._c1106(t.Ctx(variant(name),Path(tmp)),doi=setup)
        print(name,'rc',rc,t._txt(e)[:280])
        assert rc=={'head':12,'fullTree':0}[name]
for name in ['head','fullTree']:run(name)
