    #[test]
    fn rv3_wait_retry() {
        for moving in [true,false] {
          for pid in [100,200] {
            let at=if pid==100 {"stopped"} else {"kill-tunnel"};
            let f=started("blink3",Fake::identify).on(at,move |f|f.unknown_once.lock().unwrap().push(pid));
            let before=f.bytes();
            let r=if moving { start(&f,&HostOptions{force:true,port:18766,..opts()},&f.path,None).map(|_|()) }
                   else {stop(&f,&f.path,18765,true).map(|_|())};
            println!("move={moving} blink {pid} r={r:?} same={} spawn={} kill200={} disk={}/{}",before==f.bytes(),f.count("spawn"),f.count("kill 200"),f.disk().mcp_pid,f.disk().tunnel_pid);
            assert!(r.is_err() && f.count("spawn")==0 && f.disk().tunnel()==f.identify(200));
            if pid==100 { assert!(before==f.bytes() && f.runs(200)); }
          }
        }
    }
    #[test]
    fn rv3_win_role() {
        for (name,unrelated) in [("devtunnel.exe",false),("svchost.exe",true),("node.exe",true),("",false)] {
            let ok=unopened(5,Some(name),&TUNNEL_IMAGES).is_ok();
            println!("Windows code5 name={name} tunnel unrelated={ok}");
            assert_eq!(ok,unrelated);
        }
    }
    #[test]
    fn rv3_unknown_child() {
        let f=stopped("nobirth3");
        f.unknown.lock().unwrap().push(777);
        KILLED.with(|k| k.set(0));
        tunnel_round(&f,Path::new("x"),&setup(),&f.path);
        println!("child: stored {:?} kills={}",f.disk().tunnel(),KILLED.with(|k|k.get()));
        assert_eq!((f.disk().tunnel(),KILLED.with(|k|k.get())),(named(777),0));
    }
    #[test]
    fn rv3_name() {
        let seen=Ok(Some(Seen{image:Some("node-helper".into()),start:"s7".into()}));
        assert!(!judge(&named(7),seen,&BRIDGE_IMAGES).unwrap());
    }
    #[test]
    fn rv3_late_host() {
        let f=stopped("nocheck3");
        f.unknown_once.lock().unwrap().push(100);
        let r=claim_host(&f,&opts(),&f.path);
        println!("supervise ok={} pending={:?} disk={}",r.is_ok(),f.unknown_once.lock().unwrap(),f.disk().mcp_pid);
        assert!(r.is_ok() && f.disk().bridge()==f.identify(std::process::id()) && f.unknown_once.lock().unwrap().len()==1);
    }
    #[test]
    fn rv3_late_refresh() {
        let f=started("norefresh3",Fake::identify);
        f.unknown_once.lock().unwrap().push(100);
        let r=refresh_token(&f,&opts(),&f.path,false);
        println!("refresh {r:?} health={} sync={}",f.count("health"),f.synced());
        assert!(r.is_err() && f.count("health")==0 && f.synced()==0);
    }
    #[test]
    fn rv3_late_status() {
        let f=started("last3",Fake::identify).on("kill-tunnel",|f| {
            f.alive.lock().unwrap().extend([101,201]);
            f.edit(|st| {st.set_bridge(f.identify(101));st.set_tunnel(f.identify(201));});
            f.unknown_once.lock().unwrap().push(201);
        });
        let r=stop(&f,&f.path,18765,true);
        println!("late stop {r:?}");
        assert!(r.unwrap().contains(r#""TunnelReady":null"#) && f.runs(201));
    }
    #[test]
    fn rv3_lose_reused() {
        let f=started("legacy3",|_,pid| named(pid)).on("lock",|f| {
            if f.count("lock")==2 {
                f.alive.lock().unwrap().extend([100,201]);
                f.edit(|st| {st.set_bridge(f.identify(100));st.set_tunnel(f.identify(201));});
            }
        });
        stop(&f,&f.path,18765,true).unwrap();
        println!("reused alive={} disk={:?}/{:?}",f.runs(201),f.disk().bridge(),f.disk().tunnel());
        assert!(f.runs(201) && f.disk().bridge()==f.identify(100));
    }
    #[test]
    fn rv3_legacy_keep() {
        let f=running("missing3");
        start(&f,&opts(),&f.path,None).unwrap();
        assert_eq!((f.disk().bridge(),f.disk().tunnel()),(named(100),named(200)));
    }
