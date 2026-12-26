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
                assert_eq!(m,(true,0,true,1));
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
