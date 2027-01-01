from graphs import *
from subprocess import CompletedProcess
from contextlib import ExitStack
def sample(name, scoped, deadline, clean=None):
    m=t._k2g_mod(variant(name))
    kw={} if clean is None else {'sach':clean}
    def execute():
        return m._git_do(Path('/r'),'status',deadline=deadline,**kw)
    if scoped: execute=m._1174_scoped(execute)
    calls=[]
    def capture(argv,**k):
        calls.append((argv,k))
        return CompletedProcess(argv,0,b'ok\n',b'')
    data={'PATH':'/bin','GIT_INDEX_FILE':'foo','GITHUB_ACTIONS':'true','GITLAB_CI':'1','GIT_ASKPASS':'bar','git_ssh':'val'}
    with patch.dict(os.environ,data,clear=True),patch.object(m.time,'time',return_value=100),patch.object(m.subprocess,'run',capture):
        rc=execute()
    return rc,calls
for name in ['head','caller','scope','deadline']:
    tests=[(s,d) for s in [False,True] for d in [None,99,160,901]]
    mismatches=[]
    for s,d in tests:
        old=sample('old',s,d)
        for clean in [None,False]:
            now=sample(name,s,d,clean)
            if old!=now:mismatches.append((s,d,clean))
    print(name, 'legacy',len(tests)*2,'diffs',len(mismatches),mismatches)
for name in ['head','prefix','allowCase']:
    print(name,'new',sample(name,False,None,True))
