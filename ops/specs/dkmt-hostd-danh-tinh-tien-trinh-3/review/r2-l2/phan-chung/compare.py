from more import *
test=r"""
    #[test]
    fn rv_swap() {
      for when in ["second_lock","try","first_lock"] {
       for force in [true,false] {
        let f=running("swap").on("spawn",|f| {
            f.alive.lock().unwrap().extend([101,201]);
            f.edit(|s|{WRITE_B});
        }).on("lock", move |f| {
            if (when=="second_lock" && f.count("lock")==4) || (when=="first_lock" && f.count("lock")==3) {
                assert!(!f.runs(100));
                start(f,&opts(),&f.path,None).map(|_|()).unwrap();
            }
        }).on("try",move |f| {
            if when=="try" && f.count("try")==1 {
                stop(f,&f.path,18765,true).unwrap();
                start(f,&opts(),&f.path,None).map(|_|()).unwrap();
            }
        });
        f.end(200);
        f.edit(|s|{WRITE_A});
        let r=start(&f,&HostOptions{port:18766,force,..opts()},&f.path,None).map(|_|());
        println!("when={when} force={force} result={r:?} ended201={} B={}/{} alive={}/{} spawn={} stopB={}",f.count("kill 201"),f.disk().mcp_pid,f.disk().tunnel_pid,f.runs(101),f.runs(201),f.count("spawn"),f.count("stop 101")+f.count("force 101"));
       }
      }
    }
"""
for key,directory in [('base',n/'base'/'.agents/skills/dieu-khien-may-tinh/rust'),('trial',base)]:
    root=n/'race'/key
    if not root.exists():shutil.copytree(directory,root)
    d=root/'dkmt-hostd'
    txt=(directory/'dkmt-hostd/src/supervisor.rs').read_text()
    a='s.tunnel_pid=0;' if key=='base' else 's.set_bridge(f.identify(100));s.set_tunnel(Proc::default());'
    b='s.mcp_pid=101;s.tunnel_pid=201;' if key=='base' else 's.set_bridge(f.identify(101));s.set_tunnel(f.identify(201));'
    (d/'src/supervisor.rs').write_text(txt.replace('    fn host() -> HostState {',test.replace('WRITE_A',a).replace('WRITE_B',b)+'    fn host() -> HostState {'))
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::rv_swap','--nocapture'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(n/'race'/'target')},capture_output=True,text=True)
    print(key,r.returncode,r.stdout,r.stderr[-600:],flush=True)
    assert r.returncode==0
