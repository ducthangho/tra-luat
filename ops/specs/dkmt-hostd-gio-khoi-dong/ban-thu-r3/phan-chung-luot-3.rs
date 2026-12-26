// Ca cua reviewer o luot 3 bi ngat; rv_reread_after_exit: 8 lan cho cung la so cua luot khong co chuong trinh la
    fn rv_set(f:&Fake, role:&str, pid:u32, disk:&str, now:&str){
        let mut v: Value =serde_json::from_slice(&f.bytes().unwrap()).unwrap();
        v[format!("{role}Pid")]=json!(pid);
        v[format!("{role}StartId")]=json!(disk);
        fs::write(&f.path,v.to_string()).unwrap();
        rv_now(f,pid,now);
    }
    fn rv_now(f:&Fake,pid:u32,now:&str) {
        f.starts.lock().unwrap().insert(pid,now.into());
    }
    #[test]
    fn rv_after_wait(){
        for role in ["mcp","tunnel"] {
            for (old,live) in [("","windows:300"),("windows:100",""),("windows:100","windows:300"),("","")] {
                for force in [false,true] {
                    let p=if role=="mcp" {100} else {200};
                    let f=stopped("after-wait").on("sid",move |f| {
                        if f.count("sid") != 1 {return;}
                        // Between end of wait and re-reading state. No other writer.
                        f.alive.lock().unwrap().push(p);
                        rv_now(f,p,live);
                    });
                    if role=="tunnel" {f.edit(|st|st.transport_mode="direct".into());}
                    rv_set(&f,role,p,old,"");
                    let saved=f.bytes();
                    let r=start(&f,&HostOptions{force,..opts()},&f.path,None);
                    let st=f.disk();
                    let pid=if role=="mcp" {st.mcp_pid} else {st.tunnel_pid};
                    let same=f.bytes()==saved;
                    assert!(f.runs(p));
                    stop(&f,&f.path,18765,true).unwrap();
                    println!("LATE {role} force={force} disk={old:?} live={live:?} start={} pauses={} pid={pid} same={same} spawn={} after_stop={} err={:?}",r.is_ok(),f.count("pause"),f.count("spawn"),f.runs(p),r.err());
                }
            }
        }
    }
    #[test]
    fn rv_loss_window() {
        for old in ["windows:100",""] {
            for a in ["force","stop","adopt","direct"] {
                for same in [false,true] {
                    // A new devtunnel has opened. Supervisor cannot publish before it exits.
                    let p=if same {777} else {776};
                    let f=running("lost").on("open",move |f| {
                        if f.count("open") == 1 {
                            f.alive.lock().unwrap().push(777);
                            rv_now(f,777,"windows:300");
                        }
                    }).on("sid",|f|{
                        if f.count("sid")==1 { panic!("simulated end before write"); }
                    });
                    f.end(200);
                    rv_set(&f,"tunnel",p,old,"");
                    let saved=f.bytes();
                    let failed=std::panic::catch_unwind(std::panic::AssertUnwindSafe(||tunnel_round(&f,Path::new("x"),&setup(),&f.path)));
                    assert!(failed.is_err()&&f.bytes()==saved&&f.runs(777));
                    // Reproduce the moment just after old supervisor exit.
                    f.end(100);
                    *f.health.lock().unwrap()=None;
                    if a=="adopt" {
                        f.fails.lock().unwrap().push("open"); // stop BEFORE opening the second tunnel
                        tunnel_round(&f,Path::new("x"),&setup(),&f.path);
                    } else if a=="direct" {
                        start(&f,&HostOptions{transport_mode:"direct".into(),..opts()},&f.path,None).unwrap();
                    } else {
                        stop(&f,&f.path,18765,a=="force").unwrap();
                    }
                    println!("LOST {a} same={same} old={old:?} live={} pid={} second={} kills={}",f.runs(777),f.disk().tunnel_pid,f.count("open")-1,f.count("kill 777"));
                }
            }
        }
    }
    #[test]
    fn rv_gap_refusal(){
        for old in ["windows:100",""] {
            for now in ["","windows:300"] {
                for changed in [false,true]{
                    let f=stopped("refused").on("open",move |f|{
                        f.alive.lock().unwrap().push(777);
                        rv_now(f,777,now);
                        if changed {f.edit(|s| s.port=9);}
                    });
                    rv_set(&f,"tunnel",777,old,"");
                    KILLED.with(|k|k.set(0));
                    tunnel_round(&f,Path::new("x"),&setup(),&f.path);
                    println!("GAP changed={changed} old={old:?} now={now:?} child_kill={} writes={} pauses={}",KILLED.with(|k|k.get()),f.count("acl"),f.count("pause"));
                }
            }
        }
    }
    #[test]
    fn rv_reread_after_exit() {
        for (p,at) in [(100,"stopped"),(200,"kill-tunnel")] {
            for force in [false,true] {
                let f=running("fresh").on(at,move |f| {
                    if f.count(at)!=1 {return;}
                    f.alive.lock().unwrap().push(p);
                    f.starts.lock().unwrap().insert(p,"linux:b-1:300".into());
                });
                *f.health.lock().unwrap()=None;
                f.edit(|s| (s.mcp_start_id,s.tunnel_start_id)=(OURS[0].into(),OURS[1].into()));
                f.starts.lock().unwrap().extend(PIDS.into_iter().zip(OURS.map(String::from)));
                let r=start(&f,&HostOptions{force,port:18766,..opts()},&f.path,None);
                let m=(r.is_ok(),f.count("pause"),f.runs(p),f.count("spawn"));
                println!("FRESH p={p} force={force} got={m:?} error={:?}",r.err());
                assert_eq!(m,(true,8,true,1));
            }
        }
    }
    #[test]
    fn rv_unchanged_pair(){
        let f=running("keep-pair");
        f.edit(|s| (s.mcp_start_id,s.tunnel_start_id)=(OURS[0].into(),OURS[1].into()));
        f.starts.lock().unwrap().extend(PIDS.into_iter().zip(OURS.map(String::from)));
        let after=start(&f,&opts(),&f.path,None).unwrap();
        assert_eq!(after.mcp_start_id,OURS[0]);assert_eq!(after.tunnel_start_id,OURS[1]);
        assert_eq!(raw(&f)["mcpStartId"],OURS[0]);assert_eq!(raw(&f)["tunnelStartId"],OURS[1]);
    }
