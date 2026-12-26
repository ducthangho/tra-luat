from pathlib import Path
import concurrent.futures as cf,sys,os,subprocess as sp,shutil
root=Path.cwd(); P=Path(sys.argv[1])
def run(name):
    d=root/'extras'/name
    prog=d/'run/dkmt-hostd'
    prog.parent.mkdir(exist_ok=True)
    shutil.copy2(d/'program',prog)
    r=sp.run(['python','-B',str(P/'scripts/test_dkmt.py'),'--only','hostd:','--hostd',str(prog)],cwd=d,text=True,stdout=sp.PIPE,stderr=sp.STDOUT)
    (d/'named.log').write_text(r.stdout)
    print(name,r.returncode,r.stdout,flush=True)
    return r.returncode
with cf.ThreadPoolExecutor(2) as ex: rc=list(ex.map(run,['no_real_tunnel','no_self','mix_bridge','mix_tunnel']))
sys.exit(max(rc))
