exec((__import__('pathlib').Path(__file__).parent/'more.py').read_text().split('with cf.ThreadPoolExecutor')[0])
import re
folder=top/'ab'
if not folder.exists(): shutil.copytree(base,folder)
root=folder/'dkmt-hostd'
t=tests.replace('fn pause(&self, _: Duration) {','fn pause(&self, d: Duration) {\n            if self.dir.ends_with(self.dir.file_name().unwrap()) && self.dir.to_string_lossy().ends_with("abtime") { assert_eq!(d, Duration::from_millis(100)); }')
ab=r"""
    #[test]
    fn ab_time() {
        for who in [100,200] {
            let f=started("abtime", Fake::identify);
            f.stuck.lock().unwrap().push(who);
            stop(&f,&f.path,18765,true).unwrap_err();
            assert_eq!(f.count("pause"),50);
        }
    }
    #[test]
    fn ab_legacy() {
        let f=started("ab",Fake::identify);
        f.edit(|s| { s.mcp_start_file_time_utc=123; s.tunnel_start_file_time_utc=456; });
        stop(&f,&f.path,18765,false).unwrap();
        let s=f.disk();
        assert_eq!((s.mcp_start_file_time_utc,s.tunnel_start_file_time_utc),(123,456));
        assert!(!f.runs(100) && !f.runs(200));
    }
    #[test]
    fn ab_force() {
        for change in [false,true] {
            let f=started("ab",Fake::identify);
            f.edit(|s|s.set_bridge(old(100)));
            if change {
                start(&f,&HostOptions {force:true,port:18766,..opts()},&f.path,None).unwrap();
            } else {stop(&f,&f.path,18765,true).unwrap();}
            assert!(f.runs(100) && !f.runs(200),"change={change}, calls={:?}",f.calls());
        }
    }
    #[test]
    fn ab_retry() {
        let f=started("ab",Fake::identify);
        f.stuck.lock().unwrap().push(200);
        stop(&f,&f.path,18765,true).unwrap_err();
        f.stuck.lock().unwrap().clear();
        f.end(200);
        assert!(!f.runs(200));
        stop(&f,&f.path,18765,true).unwrap();
        assert_eq!(f.disk().tunnel(),Proc::default());
        assert_eq!(f.count("kill 200"),1);
    }
    #[test]
    fn ab_reread() {
        for n in [200,777] {
            let f=stopped("ab").on("open",move |f| f.edit(|st| st.set_tunnel(old(n))));
            KILLED.with(|k| k.set(0));
            tunnel_round(&f,Path::new("x"),&setup(),&f.path);
            assert_eq!((f.disk().tunnel(),KILLED.with(|k| k.get())),(old(n),1));
        }
    }
    #[test]
    fn ab_boot() {
        let p=Proc {pid:200,start:"linux:aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee:77".into()};
        assert!(!same_process(&p,&("node".into(),"linux:11111111-bbbb-cccc-dddd-eeeeeeeeeeee:77".into()), &BRIDGE_IMAGES));
    }
    #[test]
    fn ab_zero() { assert!(!is_ours(&named(0), &BRIDGE_IMAGES)); }
    #[test]
    fn ab_self() {
        let me=RealIo.identify(std::process::id());
        assert!(!me.start.is_empty());
        RealIo.kill(&me,&TUNNEL_IMAGES);
    }
"""
g21=t.split('fn g21_waits_for_the_end_of_the_host() {')[1].split('let (pid, port, mut child) = host(200, 900);')[0]
g21=g21.replace("r.setHeader(", "if(q.url==='/shutdown') process.title='renamed'; r.setHeader(")
ab+='    #[test]\n    fn ab_late() {'+g21+"""
        let (pid,port,_child)=host(200,1500);
        let p=RealIo.identify(pid);
        let result=stop_bridge(&p,port,"s",false,Duration::from_millis(150));
        assert!(result.unwrap_err().contains("agreed to stop"));
    }
"""
t=t.replace('    fn old(pid: u32) -> Proc {',ab+'    fn old(pid: u32) -> Proc {')
for n,(a,b) in [('original',('',''))]+list(cases.items())[:13]:
    m=src.replace(a,b) if n!='original' else src
    # Use a recording sentinel for a would-be signal targeting this test process.
    m=m.replace('    let _ = run_with_timeout(Command::new("kill")','    assert_ne!(p.pid, std::process::id(), "would signal caller");\n    let _ = run_with_timeout(Command::new("kill")')
    (root/'src/supervisor.rs').write_text(m+t)
    r=subprocess.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::ab_'],cwd=root,env={**os.environ,'CARGO_TARGET_DIR':str(folder/'target')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (top/('ab_'+n+'.log')).write_text(r.stdout)
    print(n,r.returncode,[l for l in r.stdout.splitlines() if l.startswith('test result:') or l.endswith('FAILED') or l.startswith('error[')],flush=True)
    if n=='original' and r.returncode: sys.exit(1)
