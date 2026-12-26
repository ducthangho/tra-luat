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
            println!("MORE act={act} same={} ok={ok} mcp={} tunnel={} alive={:?} spawn={} pauses={}",p==200,f.disk().mcp_pid,f.disk().tunnel_pid,*f.alive.lock().unwrap(),f.count("spawn"),f.count("pause"));
          }
        }
    }
