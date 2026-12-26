from pathlib import Path
import subprocess as sp,os
for k,label in enumerate(('base','r1','r2')):
    w=Path('more-'+label)
    p=w/'dkmt-hostd/src/supervisor.rs'
    s=p.read_text()
    # Count failures relative to a minimum common requirement. No direct process operations.
    for old,new in [
    ('println!("CLAIM new=', '''if new_pid==100 && known { assert_eq!((pid,spawns,f.runs(new_pid)),(100,0,false),"same pid recorded by new supervisor"); }
              println!("CLAIM new='''),
    ('println!("CHECK taken=', '''if takeover && same && gap { assert!(!f.runs(777),"child still alive after stop"); }
                  println!("CHECK taken='''),
    ('println!("MORE act=', '''if act=="start-direct" && p==200 { assert_eq!(f.disk().tunnel_pid,200,"new tunnel registration lost"); }
            println!("MORE act=''')]:
        assert s.count(old)==1
        s=s.replace(old,new)
    import shutil
    d=Path('oracle-'+label)
    shutil.copytree(w,d,dirs_exist_ok=True)
    (d/'dkmt-hostd/src/supervisor.rs').write_text(s)
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','rv_new','--test-threads=1'],cwd=d/'dkmt-hostd',stdout=sp.PIPE,stderr=sp.STDOUT,text=True,env=dict(os.environ,CARGO_TARGET_DIR=str(Path.cwd()/f'target-m{k}')))
    (d/'out.log').write_text(r.stdout)
    print(label,r.returncode,[l for l in r.stdout.splitlines() if '... FAILED' in l or l.startswith(('test result:','error[','  left:',' right:'))],flush=True)
