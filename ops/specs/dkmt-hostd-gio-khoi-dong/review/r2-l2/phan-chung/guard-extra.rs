    #[test]
    fn rv_check_real_self(){
        let pid=std::process::id();
        let expect=process_start(pid);
        assert!(!expect.is_empty());
        assert_eq!(RealIo.started(pid),expect);
    }
    #[test]
    fn rv_check_two_records(){
        for (a,b) in [("windows:70","windows:65"), ("windows:65","windows:70"), ("windows:65","windows:65"), ("windows:70","windows:70"), ("","windows:65"), ("windows:70","")] {
            let f=running("two-records");
            f.edit(|st| (st.mcp_start_id,st.tunnel_start_id)=(a.into(),b.into()));
            f.starts.lock().unwrap().extend([(100,"windows:70".to_string()),(200,"windows:65".to_string())]);
            stop(&f,&f.path,18765,true).unwrap();
            assert_eq!((f.runs(100),f.runs(200)),(!a.is_empty() && a!="windows:70",!b.is_empty() && b!="windows:65"),"times {a} {b}");
        }
    }
    #[test]
    fn rv_check_real_tunnel(){
        let child=Node(Command::new(env::var("SLEEP_DEV").unwrap()).arg("30").spawn().unwrap());
        let pid=child.0.id();
        let real=process_start(pid);
        assert!(is_ours(pid,&TUNNEL_IMAGES) && !real.is_empty());
        assert_eq!(RealIo.started(pid),real);
    }
