    #[test]
    fn rv_two_stops() {
        // Old PID p represented a bridge, then e.g. a short-lived 'sleep' takes it.
        // It is gone by the time stop writes. No other writer.
        for later in ["unreadable","different"] {
            for force in [false,true] {
                let f=stopped("two-stops").on("sid", |f| {
                    if f.count("sid")==1 {RV_CLOCK.with(|k|k.set("")); }
                });
                let mut v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                v["mcpPid"]=json!(60001); v["tunnelPid"]=json!(0);
                v["mcpStartId"]=json!("linux:boot:100");
                fs::write(&f.path,v.to_string()).unwrap();
                RV_CLOCK.with(|k|k.set("linux:boot:200"));
                stop(&f,&f.path,18765,force).unwrap();
                let d:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                // A later, unrelated process has an allowed image, but no readable start or a different start.
                f.alive.lock().unwrap().push(60001);
                RV_CLOCK.with(|k|k.set(if later=="unreadable" {""} else {"linux:boot:300"}));
                stop(&f,&f.path,18765,true).unwrap();
                println!("AFTER later={later} force1={force} pidAfter1={} stillAlive={} killCount={}",d["mcpPid"],f.runs(60001),f.count("force 60001"));
            }
        }
    }
