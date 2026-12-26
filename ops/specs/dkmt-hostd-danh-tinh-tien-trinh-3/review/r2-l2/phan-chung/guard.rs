    #[test]
    fn rv_new_host_unreadable() {
        for starting in [false,true] {
            let f=started("blink",Fake::identify).on("stopped",|f| {
                f.alive.lock().unwrap().extend([101,201]);
                f.edit(|s| {s.set_bridge(f.identify(101)); s.set_tunnel(f.identify(201));});
                f.unknown_once.lock().unwrap().push(101);
            });
            let r=if starting { start(&f,&HostOptions{port:18766,..opts()},&f.path,None).map(|_|()) }
                else { stop(&f,&f.path,18765,true).map(|_|()) };
            println!("start={starting} r={r:?} live201={} kills={} stored={} spawn={}",f.runs(201),f.count("kill 201"),f.disk().tunnel_pid,f.count("spawn"));
            assert!(r==Err("unknown dkmt-hostd 101".into()) && f.runs(201) && f.disk().tunnel()==f.identify(201) && f.count("spawn")==0);
        }
    }
    #[test]
    fn rv_boot() {
        let boot="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee";
        let stat=format!("7 (node) S {}1 0 99 3 4\n","0 ".repeat(16));
        for size in 0..36 {
            let seen=seen_in(Ok(stat.clone()),Ok(boot[..size].into()));
            assert!(judge(&old(7),seen,&BRIDGE_IMAGES).is_err(),"boot {size}");
        }
    }
    #[test]
    fn rv_threads() {
        let boot="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee";
        for threads in ["", "x"] {
            let stat=format!("7 (node) S {}{threads} 0 99 3 4\n","0 ".repeat(16));
            assert!(seen_in(Ok(stat),Ok(boot.into())).is_err());
        }
    }
    #[test]
    fn rv_refresh_direct() {
        for direct in [false,true] {
            for pid in [100,200] {
                for healthy in [false,true] {
                    let f=started("early", Fake::identify);
                    if direct { f.edit(|s| s.transport_mode="direct".into()); }
                    *f.health.lock().unwrap()=if healthy {Some(if direct {"direct"} else {"devtunnel"})} else {None};
                    f.unknown_once.lock().unwrap().push(pid);
                    let before=f.bytes();
                    let r=refresh_token(&f,&opts(),&f.path,true);
                    println!("refresh direct={direct} pid={pid} healthy={healthy} err={:?} health={} sync={} push={} same={}",r.as_ref().err(),f.count("health"),f.synced(),f.count("push"),before==f.bytes());
                    assert!(r.is_err() && before==f.bytes() && f.count("health")==0 && f.calls().is_empty());
                }
            }
        }
    }
    #[test]
    fn rv_start_direct() {
        for pid in [100,200] {
            let f=started("direct",Fake::identify);
            f.edit(|s| s.transport_mode="direct".into());
            *f.health.lock().unwrap()=Some("direct");
            f.unknown_once.lock().unwrap().push(pid);
            let before=f.bytes();
            let r=start(&f,&HostOptions{transport_mode:"direct".into(),..opts()},&f.path,None).map(|_|());
            println!("start direct unknown pid={pid} {r:?} live200={} health={} same={}",f.runs(200),f.count("health"),before==f.bytes());
            assert!(r.is_err() && f.runs(200) && f.count("health")==0 && before==f.bytes());
        }
    }
    #[test]
    fn rv_spacing() {
        let f=started("spacing",Fake::identify).on("pause",|f| {
            assert_eq!(*f.slept.lock().unwrap(),Duration::from_millis(100*f.count("pause") as u64));
        });
        f.stuck.lock().unwrap().push(100);
        assert!(stop(&f,&f.path,18765,true).is_err());
        assert_eq!(f.count("pause"),50);
    }
    #[test]
    fn rv_self() {
        let p=RealIo.identify(std::process::id());
        let port=TcpListener::bind(("127.0.0.1",0)).unwrap().local_addr().unwrap().port();
        assert!(RealIo.stop_bridge(&p,port,"s",false).is_ok());
    }
    #[test]
    fn rv_status() {
        for direct in [true,false] {
            for pid in [100,200] {
                let f=started("status",Fake::identify);
                if direct {f.edit(|s|s.transport_mode="direct".into());}
                f.unknown.lock().unwrap().push(pid);
                let status: Value=serde_json::from_str(&status_json(&f,Some(&f.disk()),0)).unwrap();
                println!("direct={direct} unknown={pid} TunnelReady={}",status["TunnelReady"]);
                assert_eq!(status["TunnelReady"],if !direct && pid==100 {json!(true)} else {json!(null)});
            }
        }
    }
    #[test]
    fn rv_host_ends_late() {
        for mode in 0..3 {
            let f=started("late", Fake::identify).on("pause",move |f| {
                if f.count("pause")==10 {
                    assert!(f.runs(200));
                    if mode==1 { f.unknown_once.lock().unwrap().push(100); }
                    if mode==2 { f.stuck.lock().unwrap().clear(); f.end(100); }
                }
            });
            f.stuck.lock().unwrap().push(100);
            let before=f.bytes();
            let r=start(&f,&HostOptions{port:18766,force:true,..opts()},&f.path,None).map(|_|());
            println!("late mode={mode} {r:?} live200={} same={} pauses={} spawn={}",f.runs(200),before==f.bytes(),f.count("pause"),f.count("spawn"));
            if mode!=2 {assert!(r.is_err() && f.runs(200) && before==f.bytes() && f.count("spawn")==0);}
            else {assert!(r.is_ok() && !f.runs(200) && f.count("spawn")==1);}
        }
    }
