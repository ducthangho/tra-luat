from extra import *
dir=n/'ab'
d=dir/'dkmt-hostd'
append=(n/'check.rs').read_text()
i=append.index('    fn rv_real_err()')
j=append.index('    fn rv_short()')
append=append[:i]+'''    fn rv_real_err() {
        let mut child=Command::new("sleep").arg("20").spawn().unwrap();
        let pid=child.id();
        let p=old(pid);
        let res=RealIo.kill(&p,&TUNNEL_IMAGES);
        let _=child.kill();
        let _=child.wait();
        assert!(res.is_err(),"{res:?}");
    }
    #[test]
    fn rv_exit() {
        RealIo.stop_bridge(&named(0),0,"",false).unwrap();
    }
    #[test]
    fn rv_http() {
        let mut child=Command::new(crate::bridge::find_node_exe().unwrap()).args(["-e","setInterval(()=>{},1000)"]).spawn().unwrap();
        let p=named(child.id());
        let got=stop_bridge(&p,0,"",false,EXIT_WAIT);
        let _=child.kill();
        let _=child.wait();
        assert!(got.unwrap_err().contains("409"));
        assert_eq!(ANSWER.with(|v|v.get()),45);
    }
    thread_local!(static ANSWER: std::cell::Cell<u64> = const { std::cell::Cell::new(0) });
    #[test]
'''+append[j:]
tt=t.replace('    fn old(pid: u32) -> Proc {',append+'    fn old(pid: u32) -> Proc {')
tt=tt.replace('if self.unknown.lock().unwrap().contains(&p.pid) {','''if self.unknown.lock().unwrap().contains(&p.pid) {
                if self.dir.to_string_lossy().ends_with("-once") {
                    self.unknown.lock().unwrap().clear();
                    if p.pid==200 && !self.runs(100) {self.end(200);}
                }''').replace('static ANSWER:','pub(super) static ANSWER:')
def instr(m):
    return m.replace('    let pid = p.pid;\n    if force {','    assert_eq!(exit_wait,Duration::from_secs(21));\n    let pid = p.pid;\n    if force {').replace('    port_owner(port, Duration::from_millis(2500))','    if port==0 {tests::ANSWER.with(|v|v.set(limit.as_secs()));return Some((409,Value::Null));}\n    port_owner(port, Duration::from_millis(2500))').replace('"/proc/sys/kernel/random/boot_id"','"/absent-rv-boot"')
for name in ['base']+list(cases):
    (d/'src/supervisor.rs').write_text(instr(src if name=='base' else variant(name))+tt)
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::rv_','--nocapture','--test-threads=1'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(dir/'target'),'TMPDIR':str(n/'tmp')},capture_output=True,text=True)
    (n/'own'/('ret-'+name+'.log')).write_text(r.stdout+r.stderr)
    print(name,r.returncode,[l for l in (r.stdout+r.stderr).splitlines() if l.startswith(('    supervisor::','test result:','error'))],flush=True)
    assert (r.returncode==0 and '12 passed' in r.stdout) if name=='base' else (r.returncode==101 and '11 passed; 1 failed' in r.stdout)
