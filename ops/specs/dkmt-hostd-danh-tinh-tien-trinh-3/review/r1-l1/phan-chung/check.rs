    #[test]
    fn rv_late() {
        let f=stopped("once").on("dc",|f|{
            f.edit(|s| s.set_bridge(f.identify(101)));
            f.alive.lock().unwrap().push(101);
            f.unknown.lock().unwrap().push(101);
        });
        let got=start(&f,&opts(),&f.path,None).map(|_|());
        eprintln!("late={got:?} alive={} spawn={}",f.runs(101),f.count("spawn"));
        assert!(got==Err("unknown dkmt-hostd 101".into()) && f.runs(101) && f.count("spawn")==0);
    }
    #[test]
    fn rv_kill() {
        for change in [false,true] {
            let f=started("once",Fake::identify).on("stopped",|f| {
                f.unknown.lock().unwrap().push(200);
            });
            let got=if change {start(&f,&HostOptions{ port:18766, ..opts() },&f.path,None).map(|_|())}
                    else {stop(&f,&f.path,18765,true).map(|_|())};
            eprintln!("kill {change}={got:?} stored={:?} spawn={}",f.disk().tunnel(),f.count("spawn"));
            assert!(got==Err("unknown devtunnel 200".into()) && f.disk().tunnel()==f.identify(200) && f.count("spawn")==0);
        }
    }
    #[test]
    fn rv_refresh() {
        let f=started("once",Fake::identify);
        f.unknown.lock().unwrap().push(200);
        let got=refresh_token(&f,&opts(),&f.path,false).map(|_|());
        eprintln!("refresh={got:?} port={} sync={}",f.count("port"),f.synced());
        assert!(got==Err("unknown devtunnel 200".into()) && f.count("port")==0 && f.synced()==0);
    }
    #[test]
    fn rv_adopt() {
        let f=started("adopt",Fake::identify);
        f.unknown.lock().unwrap().push(200);
        tunnel_round(&f,Path::new("x"),&setup(),&f.path);
        assert_eq!(*f.slept.lock().unwrap(),Duration::from_secs(5));
        f.unknown.lock().unwrap().clear();
        f.end(200);
        tunnel_round(&f,Path::new("x"),&setup(),&f.path);
        assert_eq!(f.count("open"),1);
    }
    #[test]
    fn rv_wait() {
        let f=started("wait",Fake::identify);
        assert!(wait_for_end(&f,&f.identify(100),&Proc::default()).is_err());
        assert_eq!((f.count("pause"),*f.slept.lock().unwrap()),(50, Duration::from_secs(5)));
    }
    #[test]
    fn rv_names() {
        for (img,names) in [("dkmt-hostd.exe",&BRIDGE_IMAGES[..]),("devtunnel.exe",&TUNNEL_IMAGES[..])] {
            assert!(is_called(img,names),"{img}");
            assert!(unopened(5, Some(img), names).is_err());
        }
    }
    #[test]
    fn rv_guidance() {
        let e=judge(&old(678),Err("read".into()),&TUNNEL_IMAGES).unwrap_err();
        assert!(e.contains("PID 678") && e.contains("devtunnel") && e.contains("set its PID") && e.contains("to 0"));
    }
    #[test]
    fn rv_empty() {
        let p=RealIo.identify(std::process::id());
        assert_eq!(p,named(std::process::id()));
    }
    #[test]
    fn rv_real_err() {
        let mut p=old(std::process::id());
        p.pid=0;
        assert!(RealIo.kill(&p,&TUNNEL_IMAGES).is_err());
    }
    #[test]
    fn rv_exit() {
        let p=named(0);
        RealIo.stop_bridge(&p,0,"",false).unwrap();
    }
    #[test]
    fn rv_http() {
        stop_bridge(&old(0),0,"",false,EXIT_WAIT).unwrap();
    }
    #[test]
    fn rv_short() {
        let f=started("short",Fake::identify);
        f.unknown.lock().unwrap().push(100);
        assert!(refuse_running(&f,&f.disk(),&f.disk()).is_err());
    }
