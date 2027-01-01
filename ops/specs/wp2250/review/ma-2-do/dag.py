from diagnose import *
import random
from collections import Counter
def run(w,b,h):
    rng=random.Random(2250)
    m=t._k2g_mod(prod)
    a=g(w,'rev-parse',b+'^')
    ancestors={a:{a},b:{a,b},h:{a,b,h}}
    trees=[g(w,'rev-parse',b+'^{tree}')]
    for kw in [dict(mode='+x'),dict(mode='-x',wf='name: other\n'),dict(xoa=True)]:
        cm(w,**kw)
        trees.append(g(w,'rev-parse','HEAD^{tree}'))
    # Remaining commits are constructed from the adjacency list, with no Git traversal for the expected set.
    nodes=[a,b,h]
    versions={a:3,b:0,h:0}
    def add(ps,kind):
        oid=g(w,'commit-tree',trees[kind],*[v for p in ps for v in ('-p',p)],'-m','node'+str(len(nodes)))
        ancestors[oid]={oid}.union(*(ancestors[p] for p in ps))
        nodes.append(oid)
        versions[oid]=kind
        return oid
    before=add([a],2)
    v=add([b],1)
    r=add([v],0)
    mix=add([h,before,r],0)
    for i in range(17):
        add(rng.sample(nodes,rng.randint(1,3)),rng.randint(0,3))
    tips=[b,h,v,r,mix]
    for i in range(13):
        tips.append(add([b,*rng.sample([o for o in nodes if o!=b],rng.randint(1,3))],rng.choice([0,0,1,2])))
    counts=Counter()
    for j,tip in enumerate(tips):
        target='rel/k2'
        g(w,'push','-q','-f','origin',tip+':refs/heads/'+target)
        for head in (h,mix,rng.choice(nodes),tip):
            p={o for o in ancestors[tip] if b in ancestors[o] and o!=b}
            q=ancestors[tip]-ancestors[head]
            assert p==set(g(w,'rev-list','--ancestry-path',f'{b}..{tip}').split())
            assert q==set(g(w,'rev-list',f'{head}..{tip}').split())
            bad=sorted(o for o in p&q if versions[o]!=0)
            rc=0
            with redirect_stderr(StringIO()) as err:
                try:m._kiem_phien_ban_wf(w,head,wf,b,target)
                except SystemExit as ex:rc=ex.code
            msg=err.getvalue().strip()
            assert rc==(12 if bad else 0),(rc,bad,msg)
            if bad:
                assert f'{wf}: tệp workflow tại {bad[0][:12]} trên {target} ({tip[:12]}) khác base.sha {b[:12]}, ngoài tổ tiên của {head[:12]}' in msg
            else:assert not msg
            counts[rc]+=1
            print(j,head[:12],tip[:12],len(p),len(q),len(p&q),len(bad),rc,msg)
    print('DAG',len(nodes),'nodes',len(tips),'tips',counts,flush=True)
with tempfile.TemporaryDirectory(dir=D) as td,patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
    rc,err,_=t._k2b_goi(t.Ctx(prod,Path(td)),run)
    assert rc==0,err
