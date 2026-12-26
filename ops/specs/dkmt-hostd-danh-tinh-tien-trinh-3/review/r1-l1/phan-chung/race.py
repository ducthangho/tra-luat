from extra import *
case=r'''
    #[test]
    fn compare_tick() {
        fn tick(f:&Fake) {
            f.stuck.lock().unwrap().clear();
            f.end(100);
            start(f,&opts(),&f.path,None).map(|_|()).unwrap();
        }
        let f=running("tick")
            .on("spawn", |f|{
                f.alive.lock().unwrap().extend([101,201]);
                f.edit(|s|{WRITE_B});
            })
            .on("pause", |f|{if f.count("pause")==1 {tick(f);}});
        f.end(200);
        f.edit(|s| {WRITE_A});
        f.stuck.lock().unwrap().push(100);
        let r=stop(&f,&f.path,18765,true).map(|_|());
        let pauses=f.count("pause");
        if pauses==0 {tick(&f);}
        println!("r={r:?} waited={pauses} spawn={} ended_201={} B={}/{} alive={}/{}",f.count("spawn"),f.count("kill 201"),f.disk().mcp_pid,f.disk().tunnel_pid,f.runs(101),f.runs(201));
        assert!(r.is_ok() && f.runs(101) && f.count("spawn")==1);
    }
'''
for key,directory in [('base',Path(os.environ['ROOT'])/os.environ['A']/'rust'),('trial',base)]:
    root=n/'race'/key
    if not root.exists():shutil.copytree(directory,root)
    d=root/'dkmt-hostd'
    txt=(directory/'dkmt-hostd/src/supervisor.rs').read_text()
    a='s.tunnel_pid=0;' if key=='base' else 's.set_bridge(f.identify(100));s.set_tunnel(Proc::default());'
    b='s.mcp_pid=101;s.tunnel_pid=201;' if key=='base' else 's.set_bridge(f.identify(101));s.set_tunnel(f.identify(201));'
    (d/'src/supervisor.rs').write_text(txt.replace('    fn host() -> HostState {',case.replace('WRITE_A',a).replace('WRITE_B',b)+'    fn host() -> HostState {'))
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::compare_tick','--nocapture'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(n/'race'/'target'),'TMPDIR':str(n/'tmp')},capture_output=True,text=True)
    print(key,r.returncode,r.stdout,r.stderr[-700:],flush=True)
    assert r.returncode==0
