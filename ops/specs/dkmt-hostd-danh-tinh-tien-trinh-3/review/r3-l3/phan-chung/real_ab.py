from extra import n,base
from pathlib import Path
import os,json,subprocess as sp,shutil,tempfile,time
test=base.parent/'scripts/test_dkmt.py'
scope={'__file__':str(test),'__name__':'fixture'}
exec(test.read_text().split('    def in_background(fn')[0]+'    return Rig,alive\n',scope)
dest=n/'ab'
if not dest.exists(): shutil.copytree(base,dest)
exe=dest/'target/debug/dkmt-hostd'
d=dest/'dkmt-hostd'
pause=r'''
    if let Some(dir)=env::var_os("RV_HOLD") {
        let path=PathBuf::from(dir);
        fs::write(path.join("STEP"),b"ready").unwrap();
        let end=Instant::now()+Duration::from_secs(20);
        while !path.join("STEP.go").exists() && Instant::now()<end {thread::sleep(Duration::from_millis(10));}
        assert!(path.join("STEP.go").exists());
    }
'''
for version,where in [('base',n/'base/.agents/skills/dieu-khien-may-tinh/rust'),('r3',base)]:
    src=(where/'dkmt-hostd/src/supervisor.rs').read_text()
    for anchor,step in [('    let health = io.health(port, &plan.local_secret);','health'),('        match io.dc_entry(&opts.dc_entry) {','dc')]:
        assert src.count(anchor)==1
        src=src.replace(anchor,pause.replace('STEP',step)+anchor)
    (d/'src/supervisor.rs').write_text(src)
    sp.run(['cargo','+1.83.0','build','--offline','--locked'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(dest/'target')},check=True)
    for force in (False,True):
        with tempfile.TemporaryDirectory(dir=n) as tmp:
            Rig,alive=scope['hostd_cases'](str(exe),Path(tmp))
            with Rig() as r:
                a=r.old['mcpPid']
                ids=[a]
                new=scope['closed_port']()
                assert r.works() and new!=r.old['port']
                def wait_for(step):
                    end=time.monotonic()+15
                    while not (r.home/step).exists() and time.monotonic()<end:
                        assert p.poll() is None
                        time.sleep(.02)
                    assert (r.home/step).exists()
                def resume(step): (r.home/(step+'.go')).touch()
                args=['host','start','--state-path',str(r.state),'--transport-mode','direct','--dc-entry',str(r.dc),'--port',str(new)]
                with sp.Popen([exe,*args,*(['--force'] if force else [])],env={**scope['clean_env'](r.home),'RV_HOLD':str(r.home)},stdout=sp.PIPE,stderr=sp.PIPE,text=True) as p:
                    try:
                        wait_for('health')
                        r.run('stop','--force')
                        assert not alive(a)
                        resume('health')
                        wait_for('dc')
                        r.run('start','--transport-mode','direct','--alias','ME','--port',str(r.old['port']),'--dc-entry',str(r.dc))
                        r.old=json.loads(r.state.read_text())
                        b=r.old['mcpPid']
                        ids.append(b)
                        assert r.works() and alive(b)
                        resume('dc')
                        o,e=p.communicate(timeout=35)
                        current=json.loads(r.state.read_text())
                        c=current['mcpPid']
                        if c!=b:
                            (r.home/'second').write_bytes(r.state.read_bytes())
                            ids.append(c)
                        print(version,'force',force,'rc',p.returncode,'A',a,'B',b,'B_alive',alive(b),'final',c,alive(c),'newport',current['port']==new,'refused', 'Another command' in e+o,flush=True)
                    finally:
                        resume('dc')
                        resume('health')
            print('cleanup',[(i,alive(i)) for i in ids],flush=True)
            assert all(not alive(i) for i in ids)
