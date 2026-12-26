    #[test]
    fn rv_typed() {
        let pid=std::process::id();
        let real=fs::read_to_string(format!("/proc/{pid}/stat")).unwrap();
        let tick=real.rsplit_once(") ").unwrap().1.split_whitespace().nth(19).unwrap().parse::<u64>().unwrap();
        let boot=fs::read_to_string("/proc/sys/kernel/random/boot_id").unwrap(); let boot=boot.trim();
        let okay=format!("linux:{boot}:{tick}");
        assert_eq!(process_start(pid),okay, "BOOT");
        let late=format!("linux:{boot}:{}",tick+1);
        let diff=format!("linux:00000000-0000-0000-0000-000000000001:{tick}");
        let f=stopped("typed");
        for (id,start,stay) in [(pid,late.as_str(),false),(pid,diff.as_str(),false),(pid,okay.as_str(),true),(pid,"",true),(0,"old",true),(u32::MAX-7,"old",true)] {
            for (other,tag) in [(pid,okay.as_str()),(0,""),(pid,late.as_str())] {
                for flip in [false,true] {
                    let mut st=host();
                    let pair=|a,b| if flip {(b,a)} else {(a,b)};
                    ((st.mcp_pid,st.mcp_start_id),(st.tunnel_pid,st.tunnel_start_id))=pair((id,start.to_string()),(other,tag.to_string()));
                    f.put(&st);
                    let wanted=pair(if stay {(id,start.to_string())} else {(0,String::new())},if tag==late {(0,String::new())} else {(other,tag.to_string())});
                    for r in [read_host_state(&f.path).unwrap(),read_state(&f,&f.path).unwrap().unwrap()] {
                        assert_eq!(((r.mcp_pid,r.mcp_start_id),(r.tunnel_pid,r.tunnel_start_id)),wanted, "VALUE {start} {tag} {flip}");
                    }
                }
            }
        }
    }
    #[test]
    fn rv_no_time() {
        for host in [true,false] {
            let f=stopped("rv_no_time");
            f.edit(|s|{
                s.mcp_pid=0; s.tunnel_pid=0;
                s.mcp_start_id="old".into(); s.tunnel_start_id="old".into();
            });
            NO_TIME.with(|c| c.set(true));
            if host { claim_host(&f,&opts(),&f.path).unwrap(); }
            else { tunnel_round(&f,Path::new("x"),&setup(),&f.path); }
            NO_TIME.with(|c| c.set(false));
            let d:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
            let (key,p,id)=if host {("mcpStartId","mcpPid",std::process::id())} else {("tunnelStartId","tunnelPid",777)};
            assert_eq!(d[p],json!(id));
            assert!(d.get(key).is_none(),"STALE {key}={}",d[key]);
        }
    }
