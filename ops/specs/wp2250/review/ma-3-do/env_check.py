from extra import *
from types import SimpleNamespace
from collections import Counter
def run():
    allowed='ASKPASS SSL_CAINFO TERMINAL_PROMPT SSH SSH_COMMAND CONFIG_COUNT CONFIG_KEY_0 CONFIG_KEY_09 CONFIG_VALUE_0 CONFIG_VALUE_87 CONFIG_GLOBAL CONFIG_SYSTEM CONFIG_NOSYSTEM CONFIG_PARAMETERS'.split()
    denied='DIR INDEX_FILE CONFIG WORK_TREE IMPLICIT_WORK_TREE PREFIX GRAFT_FILE NO_REPLACE_OBJECTS NAMESPACE SHALLOW_FILE OBJECT_DIRECTORY ALTERNATE_OBJECT_DIRECTORIES REPLACE_REF_BASE COMMON_DIR SSH_VARIANT CONFIG_KEY_ CONFIG_VALUE_ CONFIG_KEY_X CONFIG_VALUE_x CONFIG_KEY_1x CONFIG_VALUE_1x CONFIG_KEY_１２ CONFIG_KEY_-1'.split()
    good=['GIT_'+k for k in allowed]+['GITHUB_ACTIONS','GITLAB_CI','PATH','HOME','GIT','GITX','GIT-X']
    bad=['GIT_'+k for k in denied]+['GIT_','GIT_XXX']
    inp={k:k for k in good+bad+[x.lower() for x in good+bad]}
    answer={k:v for k,v in inp.items() if k.upper() in good}
    answer.update(GIT_NO_REPLACE_OBJECTS='1',GIT_GRAFT_FILE=os.devnull)
    for n in ('head','envSuffix','extraGit','prefix','allowCase'):
        m=t._k2g_mod(script(n))
        with patch.dict(os.environ,inp,clear=True):
            val=m._git_env_sach()
            assert os.environ==inp
        print('env',n,len(inp),len(answer),'extra',sorted(set(val)-set(answer)),'missing',sorted(set(answer)-set(val)),flush=True)
        assert (val==answer)==(n=='head')
    m=t._k2g_mod(prod)
    with patch.object(t,'_k2g_mod',lambda sc:m):
        for tok in ('ASKPASS','SSL_CAINFO','TERMINAL_PROMPT','SSH','SSH_COMMAND','CONFIG_COUNT','CONFIG_(KEY|VALUE)_[0-9]+','CONFIG_GLOBAL','CONFIG_SYSTEM','CONFIG_NOSYSTEM','CONFIG_PARAMETERS'):
            import re
            assert tok in m._GIT_GIU_SACH.pattern
            mod=m._GIT_GIU_SACH.pattern.replace(tok,'WAS_REMOVED',1)
            if tok=='SSH':mod=m._GIT_GIU_SACH.pattern.replace('|SSH|','|WAS_REMOVED|')
            with patch.object(m,'_GIT_GIU_SACH',re.compile(mod)),tempfile.TemporaryDirectory(dir=D) as tmp:
                try:t._k2b_moi_truong(SimpleNamespace(tmp=Path(tmp),script=prod))
                except AssertionError as e:print('deny',tok,str(e),flush=True)
                else:raise AssertionError(tok)
def lifecycle():
    for n in ('head','timeStart','timeEnd','capUnder','withoutLimit','noSubErr','noOSError','noValueError'):
        with tempfile.TemporaryDirectory(dir=D) as td:
            case='wp1174_lifecycle_first_publication'
            v=t.chay_suite(script(n),Path(td),{case})[case]
            print('1174',n,repr(v)[:140],flush=True)
if __name__=='__main__':
    run()
    lifecycle()
