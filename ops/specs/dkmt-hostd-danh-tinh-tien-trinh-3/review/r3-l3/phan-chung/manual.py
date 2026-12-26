from extra import n,base,variant,t
from pathlib import Path
import json, tempfile, os,subprocess as sp,time
test=base.parent/'scripts/test_dkmt.py'
scope={'__file__':str(test),'__name__':'fixture'}
exec(test.read_text().split('    def in_background(fn')[0]+'    return Rig,alive\n',scope)
hostd=n/'test-target/debug/dkmt-hostd'
d=n/'data/dkmt-hostd'
exe=n/'data/target/debug/dkmt-hostd'
def build(k,mal):
    code=variant(k)
    anchor='    judge(p, look(p.pid, names), names)'
    assert code.count(anchor)==1
    (d/'src/supervisor.rs').write_text(code.replace(anchor,mal+anchor)+t)
    sp.run(['cargo','+1.83.0','build','--offline','--locked'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(n/'data/target')},check=True)
with tempfile.TemporaryDirectory(dir=n) as tmp:
    Rig,alive=scope['hostd_cases'](str(hostd), Path(tmp))
    with Rig() as r:
        pid=r.old['mcpPid']
        assert r.old['mcpStartId'] and r.works()
        print('manual step 1',pid,r.old['mcpStartId'].startswith('linux:'),r.post('/health')[0])
        before=r.state.read_bytes()
        r.state.write_text(json.dumps({**r.old,'mcpStartId':r.old['mcpStartId']+'0'}))
        r.run('stop','--force')
        print('manual step 2',json.loads(r.state.read_text())['mcpPid'],alive(pid),r.post('/health')[0])
        r.state.write_bytes(before)
        r.run('stop')
        try: print('unexpected health',r.post('/health')[0])
        except OSError: print('manual step 3',alive(pid),'no health')
        assert not alive(pid)
    for key in ['ref','log_only']:
        build(key,'''    static VISITS:AtomicU64=AtomicU64::new(0);
    if p.pid!=0 && VISITS.fetch_add(1,Ordering::SeqCst)==2 {return judge(p,Err("blink3".into()),names);}
''')
        with Rig() as r:
            pid=r.old['mcpPid']
            p=sp.run([exe,'host','start','--port',str(r.old['port']),'--state-path',r.state,'--transport-mode','direct','--dc-entry',r.dc,'--alias','newalias'],env=scope['clean_env'](r.home),capture_output=True,text=True,timeout=30)
            print(key,'reuse rc',p.returncode,'blink3' in (p.stdout+p.stderr),'stored alias',json.loads(r.state.read_text())['alias'],'still serving',r.works())
        assert not alive(pid)
    build('ref','')
    code=(d/'src/supervisor.rs').read_text()
    (d/'src/supervisor.rs').write_text(code.replace('fs::read_to_string("/proc/sys/kernel/random/boot_id")','Ok(String::new())',1))
    sp.run(['cargo','+1.83.0','build','--offline','--locked'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(n/'data/target')},check=True)
    for dated in [True,False]:
        with sp.Popen(['node','-e','setInterval(()=>{},1000)']) as child:
            try:
                st={'port':0,'mcpPid':child.pid}
                path=Path(tmp)/'legacy.json'
                if dated: st['mcpStartId']='linux:'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+':'+Path(f'/proc/{child.pid}/stat').read_text().rsplit(') ',1)[-1].split()[19]
                path.write_text(json.dumps(st))
                p=sp.run([exe,'host','stop','--force','--state-path',path],env=scope['clean_env'](Path(tmp)),capture_output=True,text=True,timeout=15)
                print('no boot',dated,'rc',p.returncode,'poll',child.poll(),'stored pid',json.loads(path.read_text())['mcpPid'])
            finally:
                if child.poll() is None:child.terminate()
