    #[test]
    fn rv_pid_ends_between_reads() {
        // A real unrelated process occupies an old PID and exits while open_tunnel/stop is in progress.
        for action in ["tunnel", "stop", "force", "start"] {
            for transient in [false,true] {
                let child = Arc::new(Mutex::new(Command::new("sleep").arg("60").spawn().unwrap()));
                let p = child.lock().unwrap().id();
                let end = || { let mut c=child.lock().unwrap(); c.kill().unwrap(); c.wait().unwrap(); };
                let c = child.clone();
                if !transient {end();}
                let f = stopped("rv").on(if action=="tunnel" {"open"} else {"sid"}, move |f| {
                    if transient && f.count("sid")<=1 {
                        let mut c=c.lock().unwrap(); c.kill().unwrap(); c.wait().unwrap();
                    }
                });
                let mut v:Value = serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                v["mcpPid"]=json!(if action=="tunnel" {0} else {p});
                v["tunnelPid"]=json!(if action=="tunnel" {p} else {0});
                let old = format!("linux:{}:1",fs::read_to_string("/proc/sys/kernel/random/boot_id").unwrap().trim());
                v[if action=="tunnel" {"tunnelStartId"} else {"mcpStartId"}]=json!(old);
                fs::write(&f.path,v.to_string()).unwrap();
                KILLED.with(|k| k.set(0));
                match action {
                    "tunnel"=> tunnel_round(&f,Path::new("x"),&setup(),&f.path),
                    "start"=> {start(&f,&HostOptions{port:18766,..opts()},&f.path,None).unwrap();},
                    _=>{stop(&f,&f.path,18765,action=="force").unwrap();},
                }
                let d:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                println!("RV action={action} transient={transient} pid={p} mcp={} tunnel={} killed_child={} opened={} writes={} spawn={}",
                    d["mcpPid"],d["tunnelPid"],KILLED.with(|k|k.get()),f.count("open"),f.count("acl"),f.count("spawn"));
            }
        }
    }
