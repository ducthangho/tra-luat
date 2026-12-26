    #[test]
    fn rv_matrix() {
        let old="windows:100";
        let other="windows:200";
        let none="";
        for role in ["tunnel","stop","force","start-mcp","start-tunnel","refresh"] {
          for (scenario,a,b) in [("gone",none,none),("stays",other,other),("ends",other,none),("appears",none,other),("replace",other,other),("samepid",none,other)] {
            if scenario=="samepid" && role!="tunnel" {continue;}
            let p=if scenario=="samepid" {777} else {60001};
            let tun=matches!(role,"tunnel"|"start-tunnel");
            RV_CLOCK.with(|k|k.set(a));
            let f=stopped("matrix").on(if role=="tunnel" {"open"} else {"sid"},move |f|{
                if f.count("sid")>1 {return;}
                RV_CLOCK.with(|k|k.set(b));
                if scenario=="replace" {
                    let mut v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                    v[if tun {"tunnelPid"} else {"mcpPid"}]=json!(60002);
                    v[if tun {"tunnelStartId"} else {"mcpStartId"}]=json!(other);
                    fs::write(&f.path,v.to_string()).unwrap();
                }
            });
            let mut v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
            v["mcpPid"]=json!(if tun {0} else {p}); v["tunnelPid"]=json!(if tun {p} else {0});
            v[if tun {"tunnelStartId"} else {"mcpStartId"}]=json!(old);
            fs::write(&f.path,v.to_string()).unwrap();
            KILLED.with(|k|k.set(0));
            match role {
              "tunnel"=>tunnel_round(&f,Path::new("x"),&setup(),&f.path),
              "stop"|"force"=>{stop(&f,&f.path,18765,role=="force").unwrap();},
              "refresh"=>{refresh_token(&f,&opts(),&f.path,false).unwrap();},
              _=>{start(&f,&HostOptions{port:18766,..opts()},&f.path,None).unwrap();},
            }
            let d:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
            println!("RV {role} {scenario} pid={} childKills={} spawn={} writes={}",
                d[if tun {"tunnelPid"} else {"mcpPid"}],KILLED.with(|k| k.get()), f.count("spawn"), f.count("acl"));
          }
        }
    }
