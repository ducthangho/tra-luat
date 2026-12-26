    #[test]
    fn rv_reused_for_own_child() {
        for mode in ["gap","none","known"] {
            let f=stopped("own").on("open",move |f|{
                *f.alive.lock().unwrap()=vec![777];
                RV_CLOCK.with(|k|k.set(if mode=="known" {"linux:boot:300"} else {""}));
            }).on("pause",move |f|{
                if f.count("pause")!=1 {return;}
                RV_CLOCK.with(|k|k.set("linux:boot:300"));
                let v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                let pid=f.disk().tunnel_pid;
                let writes=f.count("acl");
                let alive_before=f.runs(777);
                stop(f,&f.path,18765,true).unwrap();
                println!("OWN mode={mode} writes={writes} rawPid={} rawId={} seen={pid} alive_before={alive_before} alive_after={} calls={}",v["tunnelPid"],v["tunnelStartId"],f.runs(777),f.count("kill 777"));
            });
            let mut v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
            v["mcpPid"]=json!(0); v["tunnelPid"]=json!(777);
            v["tunnelStartId"]=json!("linux:boot:100");
            fs::write(&f.path,v.to_string()).unwrap();
            RV_CLOCK.with(|k|k.set(if mode=="none" {""} else {"linux:boot:200"}));
            KILLED.with(|k|k.set(0));
            tunnel_round(&f,Path::new("x"),&setup(),&f.path);
            println!("OWN mode={mode} childKills={}",KILLED.with(|k|k.get()));
        }
    }
