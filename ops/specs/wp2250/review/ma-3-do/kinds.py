from diagnose import *
from collections import Counter
from itertools import product

def run(w,b,h):
    m=t._k2g_mod(prod)
    def put(args,content):
        return subprocess.check_output(['git',*args],cwd=w,input=content).decode().strip()
    def tree(name,mode,kind,oid):
        return put(['mktree','-z'],f'{mode} {kind} {oid}\t{name}\0'.encode())
    def commit(tr,parents,msg):
        return g(w,'commit-tree',tr,*[v for p in parents for v in ('-p',p)],'-m',msg)
    def entry(oid):
        return subprocess.check_output(['git','ls-tree','-z','--full-tree',oid,'--',wf],cwd=w)
    blob=g(w,'rev-parse',b+':'+wf)
    other=put(['hash-object','-w','--stdin'],b'name: v\n')
    directory=tree('file','100644','blob',blob)
    versions={}
    for k,mode,kind,oid in [
        ('base','100644','blob',blob),('content','100644','blob',other),
        ('mode','100755','blob',blob),('link','120000','blob',blob),
        ('directory','040000','tree',directory),('submodule','160000','commit',b),
        ('absent',None,None,None)]:
        inner=tree('ci.yml',mode,kind,oid) if mode else tree('else.yml','100644','blob',blob)
        versions[k]=tree('.github','040000','tree',tree('workflows','040000','tree',inner))
    assert entry(b)==entry(h)
    def call(tip,head,expected,bad):
        calls=[]
        real=m._git_do
        def git(root,*a,**kw):
            assert kw=={'sach':True}
            if a[0]=='ls-tree':calls.append(a[3])
            return real(root,*a,**kw)
        with patch.object(m,'_git_do',git),redirect_stderr(StringIO()) as err:
            try:m._kiem_phien_ban_wf(w,head,wf,b,'rel/nested');rc=0
            except SystemExit as ex:rc=ex.code
        msg=err.getvalue()
        assert rc==(12 if bad else 0),(rc,msg,bad,expected)
        if bad:assert f'tại {bad[:12]} trên rel/nested ({tip[:12]}) khác base.sha {b[:12]}, ngoài tổ tiên của {head[:12]}' in msg
        else:assert not msg
        assert calls==[tip,b]+(expected if not bad else expected[:expected.index(bad)+1])
        return rc
    counts=Counter()
    for k1,k2 in product(versions,repeat=2):
        x=commit(versions[k1],[b],'X'+k1)
        y=commit(versions[k2],[b],'Y'+k2)
        z=commit(versions['base'],[x,y],'Z')
        tip=commit(versions['base'],[z],'M')
        g(w,'push','-q','-f','origin',tip+':refs/heads/rel/nested')
        assert (entry(x)==entry(b))==(k1=='base')
        assert (entry(y)==entry(b))==(k2=='base')
        assert entry(z)==entry(tip)==entry(b)
        for head,ds in [(h,[x,y,z,tip]),(x,[y,z,tip]),(y,[x,z,tip]),(z,[tip])]:
            expected=sorted(ds)
            first=next((o for o in expected if (o==x and k1!='base') or (o==y and k2!='base')),None)
            rc=call(tip,head,expected,first)
            counts[rc]+=1
            print(k1,k2,head[:12],tip[:12],len(ds),first and first[:12],rc,flush=True)
    print('kinds',len(versions),'pairs',len(versions)**2,'count',counts)
    assert counts=={0:64,12:132}
with tempfile.TemporaryDirectory(dir=D) as td,patch.dict(os.environ,{'GIT_AUTHOR_DATE':'2025-07-07T02:03:04Z','GIT_COMMITTER_DATE':'2025-07-07T02:03:04Z'}):
    rc,e,_=t._k2b_goi(t.Ctx(prod,Path(td)),run)
    assert rc==0,e
