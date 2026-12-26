    fn set_times(f: &Fake, role: &str, pid: u32, disk: &str, live: &str) {
        let mut state: Value = serde_json::from_slice(&f.bytes().unwrap()).unwrap();
        state[format!("{role}Pid")] = json!(pid);
        state[format!("{role}StartId")] = json!(disk);
        fs::write(&f.path, state.to_string()).unwrap();
        f.starts.lock().unwrap().insert(pid, live.to_string());
    }

    #[test]
    fn rv_new_claim_during_start() {
        for new_pid in [100u32, 300] {
          for force in [true, false] {
            for known in [true, false] {
              let f=running("new-claim").on("stopped", move |f| {
                  if f.count("stopped") != 1 { return; }
                  // Old process has exited. A second supervisor acquires the free port,
                  // successfully claims the same setup and writes the new process.
                  f.alive.lock().unwrap().push(new_pid);
                  set_times(f,"mcp",new_pid,"windows:300", "windows:300");
                  *f.health.lock().unwrap()=Some("devtunnel");
              });
              *f.health.lock().unwrap()=None;
              set_times(&f,"mcp",100, if known {"windows:100"} else {""}, "windows:100");
              let result=start(&f,&HostOptions{force,..opts()},&f.path,None);
              let pid=f.disk().mcp_pid;
              let msg=if result.is_ok() {"ok"} else {"error"};
              let pauses=f.count("pause");
              let spawns=f.count("spawn");
              let alive=f.runs(new_pid);
              stop(&f,&f.path,18765,true).unwrap();
              if new_pid==100 && known { assert_eq!((pid,spawns,f.runs(new_pid)),(100,0,false),"same pid recorded by new supervisor"); }
 println!("CLAIM new={new_pid} force={force} known={known} start={msg} pauses={pauses} new_alive={alive} file={pid} spawn={spawns} after_stop={}",f.runs(new_pid));
            }
          }
        }
    }

    #[test]
    fn rv_new_unreadable_child() {
        for takeover in [true,false] {
          for gap in [true,false] {
            for same in [true,false] {
              let p=if same {777u32} else {776};
              let f=stopped("child-gap").on("open", move |f| {
                  // exactly the setup change of g23b, with the new time briefly unavailable
                  f.alive.lock().unwrap().push(777);
                  if takeover { f.edit(|st| st.port=9); }
                  f.starts.lock().unwrap().insert(777, if gap { String::new() } else { "linux:b-1:300".into() });
              }).on("pause",move |f|{
                  if f.count("pause")!=1 {return;}
                  f.starts.lock().unwrap().insert(777, "linux:b-1:300".into());
                  let v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                  let writes=f.count("acl");
                  let ready:Value=serde_json::from_str(&status_json(f,Some(&f.disk()),18765)).unwrap();
                  stop(f,&f.path,18765,true).unwrap();
                  if takeover && same && gap { assert!(!f.runs(777),"child still alive after stop"); }
 println!("CHECK taken={takeover} gap={gap} same={same} writes={writes} pid={} start={} ready={} after_stop={} kills={}",v["tunnelPid"],v["tunnelStartId"],ready["TunnelReady"],f.runs(777),f.count("kill 777"));
              });
              set_times(&f,"tunnel",p,"linux:b-1:100","");
              KILLED.with(|k|k.set(0));
              tunnel_round(&f,Path::new("x"),&setup(),&f.path);
              println!("CHILD taken={takeover} gap={gap} same={same} killed_on_refusal={} writes={}",KILLED.with(|k|k.get()),f.count("acl"));
            }
          }
        }
    }
    #[test]
    fn rv_new_other_places(){
        for act in ["stop-mcp","stop-tunnel","start-change","start-direct","round"] {
          for p in [200u32,300] {
            let mcp=act=="stop-mcp";
            let hook=if mcp {"stopped"} else if act=="round" {"open"} else {"kill-tunnel"};
            let f=running("more").on(hook,move |f|{
                if f.count(hook)!=1 {return;}
                let pid=if mcp && p==200 {100} else {p};
                f.alive.lock().unwrap().push(pid);
                set_times(f,if mcp {"mcp"} else {"tunnel"},pid,"windows:300","windows:300");
            });
            if act=="start-direct" { f.edit(|st|st.transport_mode="direct".into()); *f.health.lock().unwrap()=Some("direct"); }
            if act=="round" {f.end(200);}
            set_times(&f,"mcp",100,"windows:100","windows:100");
            set_times(&f,"tunnel",200,"windows:200","windows:200");
            let ok=match act {
                "round"=>{tunnel_round(&f,Path::new("x"),&setup(),&f.path);true}
                "start-change"=>start(&f,&HostOptions{port:18766,force:true,..opts()},&f.path,None).is_ok(),
                "start-direct"=>start(&f,&HostOptions{force:true,..opts()},&f.path,None).is_ok(),
                _=>stop(&f,&f.path,18765,true).is_ok()
            };
            if act=="start-direct" && p==200 { assert_eq!(f.disk().tunnel_pid,200,"new tunnel registration lost"); }
 println!("MORE act={act} same={} ok={ok} mcp={} tunnel={} alive={:?} spawn={} pauses={}",p==200,f.disk().mcp_pid,f.disk().tunnel_pid,*f.alive.lock().unwrap(),f.count("spawn"),f.count("pause"));
          }
        }
    }
