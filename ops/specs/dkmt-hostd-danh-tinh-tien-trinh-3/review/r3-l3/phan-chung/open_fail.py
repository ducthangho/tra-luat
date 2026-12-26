from extra import n,base,variant,t
from pathlib import Path
import json, tempfile, os,subprocess as sp,shutil
test=base.parent/'scripts/test_dkmt.py'
scope={'__file__':str(test),'__name__':'fixture'}
exec(test.read_text().split('    def in_background(fn')[0]+'    return Rig,alive\n',scope)
d=n/'data/dkmt-hostd'
exe=n/'data/target/debug/dkmt-hostd'
src=variant('ref')
a='#[cfg(any(windows, test))]\nfn unopened('
b='fn look(pid: u32, _: &[&str]) -> Result<Option<Seen>, String> {'
assert src.count(a)==src.count(b)==1
hook='''
    if pid!=0 && std::env::var("OBSERVED_PID").ok()==Some(pid.to_string()) {
        let image=std::env::var("LISTED_NAME").unwrap();
        return unopened(5,Some(&image),names).map(|_| None);
    }
'''
(d/'src/supervisor.rs').write_text(src.replace(a,'fn unopened(').replace(b,b.replace(' _:',' names:')+hook)+t)
sp.run(['cargo','+1.83.0','build','--offline','--locked'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(n/'data/target')},check=True)
with tempfile.TemporaryDirectory(dir=n) as tmp:
    tmp=Path(tmp)
    for name in ['dkmt-hostd.exe','dkmt-hostd-test.exe']:
        hostd=tmp/name
        shutil.copy2(n/'test-target/debug/dkmt-hostd',hostd)
        Rig,alive=scope['hostd_cases'](str(hostd), tmp)
        with Rig() as r:
            pid=r.old['mcpPid']
            listed=Path(os.readlink(f'/proc/{pid}/exe')).name
            assert name==listed and r.works() and r.old['mcpStartId']
            before=r.state.read_bytes()
            ids=[pid]
            for args in [('stop','--force'),('start','--port',str(scope['closed_port']()),'--transport-mode','direct','--dc-entry',str(r.dc))]:
                r.state.write_bytes(before)
                env={**scope['clean_env'](r.home),'OBSERVED_PID':str(pid),'LISTED_NAME':listed}
                p=sp.run([exe,'host',*args,'--state-path',r.state],env=env,capture_output=True,text=True,timeout=45)
                after=json.loads(r.state.read_text())
                current=after['mcpPid']
                if current not in (0,pid):
                    ids.append(current)
                    (r.home/'second').write_bytes(r.state.read_bytes())
                old=r.old
                active1=r.works()
                r.old=after
                try:active2=r.works() if current not in (0,pid) else None
                finally:r.old=old
                print(name,args[0],p.returncode,'same',before==r.state.read_bytes(),'old',pid,old['port'],active1,'stored',current,after['port'],active2,flush=True)
        print('cleanup',[(p,alive(p)) for p in ids],flush=True)
        assert all(not alive(p) for p in ids)
