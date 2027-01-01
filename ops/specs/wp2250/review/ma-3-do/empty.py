from diagnose import *
probes['ifEnv']=(2685,'if env is not None','if env')
def test():
    with patch.dict(os.environ,{'GIT_DIR':'/tmp/parent'},clear=True):
        for name in ['base','head','ifEnv']:
            m=t._k2g_mod(script(name) if name!='base' else variant('old'))
            for ctx,dl in [(False,None),(True,None),(False,160)]:
                with patch.object(m.time,'time',return_value=100),patch.object(m.subprocess,'run',return_value=subprocess.CompletedProcess([],0,b'ok',b'')) as sub:
                    tok=m._1174_SCOPED.set(ctx)
                    try:
                        kw={'sach':False} if name!='base' else {}
                        m._git_do(Path('/r'),'status',deadline=dl,**kw)
                        print(name,'ctx',ctx,'deadline',dl,'env',sub.call_args.kwargs.get('env','ABSENT'),flush=True)
                    finally:m._1174_SCOPED.reset(tok)
if __name__=='__main__':
    test()
    for n in ('ifEnv','noCap'):
        probe(n)
