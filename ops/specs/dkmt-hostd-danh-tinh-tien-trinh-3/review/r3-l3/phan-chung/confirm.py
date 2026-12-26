from extra import n,base,variant,t
import subprocess as sp,os,shutil,concurrent.futures as cf
dest=n/'data'
d=dest/'dkmt-hostd'
test=base.parent/'scripts/test_dkmt.py'
def check(key,exe):
    p=sp.run(['python','-B',test,'--hostd',exe,'--only','hostd:'],capture_output=True,text=True)
    print(key,p.returncode,p.stdout,p.stderr[-150:],flush=True)
    return p.returncode
keys=[s.split()[0] for s in (n/'more.log').read_text().splitlines() if s.split()[3]=='0']
with cf.ThreadPoolExecutor(2) as pool:
    futures=[pool.submit(check,'base-r3',n/'test-target/debug/dkmt-hostd')]
    for k in keys:
        (d/'src/supervisor.rs').write_text(variant(k)+t)
        sp.run(['cargo','+1.83.0','build','--offline','--locked'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(dest/'target')},capture_output=True,check=True)
        out=dest/k/'dkmt-hostd'
        out.parent.mkdir(exist_ok=True)
        shutil.copy2(dest/'target/debug/dkmt-hostd',out)
        futures.append(pool.submit(check,k,out))
    assert not any(f.result() for f in futures)
