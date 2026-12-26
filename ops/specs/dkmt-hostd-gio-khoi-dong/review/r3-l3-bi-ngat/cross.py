from pathlib import Path as P
import os,shutil,subprocess as sp,sys
root=P.cwd()
for label in ['base','r3']:
    d=root/('extra-'+label)
    shutil.copytree(root/label/'.agents/skills/dieu-khien-may-tinh/rust',d,dirs_exist_ok=True)
    p=d/'dkmt-hostd/src/supervisor.rs'
    src=p.read_text()
    v=P('cross.rs').read_text()
    if label=='r3': v=v.replace('// TIME','f.starts.lock().unwrap().insert(pid,now.into());')
    prev=P(sys.argv[1])
    v+=(prev/'new-cases.rs').read_text()+(prev/'cases-plus.rs').read_text() if label=='base' else P(sys.argv[2]).read_text()
    p.write_text(src.rstrip()[:-1]+v+'}\n')
    a=sp.run(['cargo','+1.83.0','test','--locked','--offline','--','rv_','--test-threads=1','--nocapture'],cwd=p.parents[1],capture_output=True,text=True)
    (root/f'cross-{label}.log').write_text(a.stdout+a.stderr)
    print(label,a.returncode, '\n'.join([l for l in a.stdout.splitlines() if 'LATE mcp force=false' in l or 'LOST ' in l and 'same=true' in l and '100' in l or 'GAP changed=true old="windows:100"' in l or 'test result:' in l]),flush=True)
    if a.returncode:print(a.stderr[-700:])
