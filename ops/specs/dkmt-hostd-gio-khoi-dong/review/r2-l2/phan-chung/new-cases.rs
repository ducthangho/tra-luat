    fn set_times(f: &Fake, role: &str, pid: u32, disk: &str, live: &str) {
        let mut state: Value = serde_json::from_slice(&f.bytes().unwrap()).unwrap();
        state[format!("{role}Pid")] = json!(pid);
        state[format!("{role}StartId")] = json!(disk);
        fs::write(&f.path, state.to_string()).unwrap();
        // CLOCK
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
                  // OPEN_CLOCK
              }).on("pause",move |f|{
                  if f.count("pause")!=1 {return;}
                  // RETURN_CLOCK
                  let v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
                  let writes=f.count("acl");
                  let ready:Value=serde_json::from_str(&status_json(f,Some(&f.disk()),18765)).unwrap();
                  stop(f,&f.path,18765,true).unwrap();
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
