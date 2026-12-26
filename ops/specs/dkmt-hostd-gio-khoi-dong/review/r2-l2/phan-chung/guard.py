from pathlib import Path
import sys,shutil,subprocess as sp,os
w=Path.cwd()
for name in ['original','no_real_tunnel','no_self','mix_bridge','mix_tunnel']:
    d=w/'guard'/name
    src=Path(sys.argv[1])/'rust' if name=='original' else w/'extras'/name
    shutil.copytree(src,d,dirs_exist_ok=True)
    p=d/'dkmt-hostd/src/supervisor.rs'
    p.write_text(p.read_text().rstrip()[:-1]+Path('guard-extra.rs').read_text()+'}\n')
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','rv_check'],cwd=p.parents[1],stdout=sp.PIPE,stderr=sp.STDOUT,env=dict(os.environ,SLEEP_DEV=str(w/'devtunnel')),text=True)
    (d/'check.log').write_text(r.stdout)
    print(name,r.returncode,[l for l in r.stdout.splitlines() if '... FAILED' in l or l.startswith(('test result:','error','  left:',' right:'))],flush=True)
