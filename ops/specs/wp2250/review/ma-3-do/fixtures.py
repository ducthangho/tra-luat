from graphs import *
def check(case,name='head',env={}):
    with tempfile.TemporaryDirectory(dir=D) as td,patch.dict(os.environ,env):
        if name=='head':script=prod
        else:
            script=Path(td)/'packet_loop.py'
            a,b,_=t.MUTANTS[name]
            assert source.count(a)==1
            script.write_text(source.replace(a,b))
            shutil.copyfile(dev/'launcher.py',script.parent/'launcher.py')
        result=t.chay_suite(script, Path(td), {case})
        print(case,name,env,repr(result[case])[:540],flush=True)
if __name__=='__main__':
    case='k2g2210_graft_va_replace_khong_tac_dung'
    for env in [{},{'GIT_GRAFT_FILE':os.devnull},{'GIT_NO_REPLACE_OBJECTS':'1'},{'GIT_NAMESPACE':'test'},{'GIT_SHALLOW_FILE':'/dev/null'}]:check(case,env=env)
    for k,(_,_,ids) in t.MUTANTS.items():
        if k.startswith('k2g2210_'):
            check(ids[0],name=k)
