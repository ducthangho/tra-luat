from extra import *
root=n/'part'
if not root.exists(): shutil.copytree(base,root)
d=root/'dkmt-hostd'
# Compare identical local process samples in the presence of incomplete reads.
cases=r'''
    #[test]
    fn pr_partial(){
        let pid=std::process::id();
        let p=RealIo.identify(pid);
        let stat=fs::read_to_string(format!("/proc/{}/stat",pid)).unwrap();
        let boot=fs::read_to_string("/proc/sys/kernel/random/boot_id").unwrap();
        let short=stat.split(' ').take(21).collect::<Vec<_>>().join(" ");
        for (kind,s,b) in [("real",&stat,Ok(boot.clone())),("ioerror",&stat,Err(std::io::Error::from_raw_os_error(13))),("blank",&stat,Ok("".into())),("short",&short,Ok(boot.clone()))] {
            let v=judge(&p,seen_in(Ok(s.to_string()),b),&BRIDGE_IMAGES);
            println!("{kind} {:?}",v.map_err(|_| "unknown"));
        }
        for name in [None, Some(""), Some("dkmt-hostd.exe"),Some("dkmt-hostd-v2.exe"), Some("svchost.exe")] {
            let seen=unopened(5,name,&BRIDGE_IMAGES).map(|_|None);
            println!("denied {name:?} {:?}",judge(&old(100),seen,&BRIDGE_IMAGES).map_err(|_| "unknown"));
        }
    }
'''
(d/'src/supervisor.rs').write_text(src+t.replace('    fn host() -> HostState {',cases+'    fn host() -> HostState {'))
env={**os.environ,'CARGO_TARGET_DIR':str(root/'target'),'TMPDIR':str(n/'tmp')}
sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::pr_partial','--nocapture'],cwd=d,env=env,check=True)
for key,repl in [('blank','Ok(String::new())'),('short',None)]:
    # simulate only a partial successful read, independent of all decision logic
    x=src.replace('fs::read_to_string("/proc/sys/kernel/random/boot_id")',repl) if repl else src.replace('fs::read_to_string(format!("/proc/{}/stat", pid))','fs::read_to_string(format!("/proc/{}/stat", pid)).map(|s| s.split(\' \').take(21).collect::<Vec<_>>().join(" "))')
    (d/'src/supervisor.rs').write_text(x+t)
    sp.run(['cargo','+1.83.0','build','--offline','--locked'],cwd=d,env=env,check=True)
    out=n/(key+'-target')/'debug'
    out.mkdir(parents=True,exist_ok=True)
    shutil.copy2(root/'target/debug/dkmt-hostd',out/'dkmt-hostd')
import tempfile,json
test=base.parent/'scripts/test_dkmt.py'
scope={'__file__':str(test),'__name__':'fixture'}
exec(test.read_text().split('    def in_background(fn')[0]+'    return Rig,alive\n',scope)
with tempfile.TemporaryDirectory(dir=n) as d:
    Rig,alive=scope['hostd_cases'](str(n/'target/debug/dkmt-hostd'), Path(d))
    for key in ['blank','short']:
        with Rig() as r:
            pid=r.old['mcpPid']
            assert r.old.get('mcpStartId') and alive(pid)
            def run(*args):
                p=sp.run([n/(key+'-target')/'debug/dkmt-hostd','host',*args,'--state-path',r.state],env=scope['clean_env'](r.home),capture_output=True,text=True,timeout=20)
                new=json.loads(r.state.read_text())
                print(key,args[0],p.returncode,pid,'stored',new['mcpPid'],'hasTime',bool(new.get('mcpStartId')),'oldWorks',r.works(),'newAlive',new['mcpPid']!=0 and alive(new['mcpPid']),flush=True)
                if new['mcpPid'] not in [0,pid]:
                    proc=Path(f"/proc/{new['mcpPid']}/stat")
                    actual='linux:'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+':'+proc.read_text().rsplit(') ',1)[-1].split()[19]
                    (r.home/'second').write_text(json.dumps({**new,'mcpStartId':actual}))
            before=r.state.read_bytes()
            run('stop','--force')
            r.state.write_bytes(before)
            run('start','--port',str(scope['closed_port']()),'--dc-entry',str(r.dc),'--transport-mode','direct')
        print(key,'cleanup',alive(pid),alive(json.loads((r.home/'second').read_text())['mcpPid']))
