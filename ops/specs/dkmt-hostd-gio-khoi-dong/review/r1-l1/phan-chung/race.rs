    #[test]
    fn rv_force_during_open() {
        for same in [false,true] {
            let mut child=Command::new("sleep").arg("40").spawn().unwrap();
            let pid=child.id();
            let f=running("rv_race").on("open",|f|{
                stop(f,&f.path,18765,true).unwrap();
                let st:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                assert_eq!((st["mcpPid"].as_u64(),st["tunnelPid"].as_u64()),(Some(0),Some(0)));
            });
            *f.alive.lock().unwrap()=vec![100];
            f.stuck.lock().unwrap().push(100); // still running when stop returns
            let mut v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
            v["tunnelPid"]=json!(pid);
            if !same {v["tunnelStartId"]=json!("linux:old:9");}
            fs::write(&f.path,v.to_string()).unwrap();
            KILLED.with(|k|k.set(0));
            tunnel_round(&f,Path::new("x"),&setup(),&f.path);
            let d:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
            println!("RACE missing={} old={} after_mcp={} after_tunnel={} childKills={} writes={}",same,pid,d["mcpPid"],d["tunnelPid"],KILLED.with(|k| k.get()),f.count("acl"));
            child.kill().unwrap();child.wait().unwrap();
        }
    }
