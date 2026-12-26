from more import *
root=n/'guard'
d=root/'dkmt-hostd'
cases=r"""
    #[test]
    fn rv_final() {
      for reuse in [true,false] {
        let f=started("final",Fake::identify).on("health",|f| {
          if f.count("health")==2 { f.unknown_once.lock().unwrap().push(200); }
        });
        if !reuse { *f.health.lock().unwrap()=None; }
        let before=f.bytes();
        let result=start(&f,&opts(),&f.path,None).map(|st| status_json(&f,Some(&st),st.port));
        println!("reuse={reuse} result={result:?} same={} live200={} pending={} spawn={} sync={}",before==f.bytes(),f.runs(200),f.unknown_once.lock().unwrap().len(),f.count("spawn"),f.synced());
      }
      let f=started("last",Fake::identify).on("stopped",|f| {
          f.alive.lock().unwrap().extend([101,201]);
          f.edit(|s| {s.set_bridge(f.identify(101)); s.set_tunnel(f.identify(201));});
          f.unknown_once.lock().unwrap().push(201);
      });
      let result=stop(&f,&f.path,18765,true);
      println!("stop result={result:?} live201={} pending={}",f.runs(201),f.unknown_once.lock().unwrap().len());
    }
    #[test]
    fn rv_oldname() {
      for dated in [false,true] {
        let f=started("reuse",Fake::identify);
        f.edit(|s| s.set_bridge(if dated {old(100)} else {named(100)}));
        let status=status_json(&f,Some(&f.disk()),0);
        let result=stop(&f,&f.path,18765,true);
        println!("dated={dated} status={status} force100={} ok={}",f.count("force 100"),result.is_ok());
      }
    }
    #[test]
    fn rv_cut() {
      let boot="aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee";
      let stat=format!("7 (node) S {}1 0 9876 42\n","0 ".repeat(16));
      let p=Proc {pid:7,start:format!("linux:{boot}:9876")};
      for truncated in [stat.as_str(),stat.trim_end_matches(" 42\n"),stat.trim_end_matches("6 42\n"),stat.trim_end_matches("76 42\n"),stat.trim_end_matches("9876 42\n")] {
        let v=judge(&p,seen_in(Ok(truncated.into()),Ok(boot.into())),&BRIDGE_IMAGES);
        println!("last={:?}, judge={:?}",truncated.split(' ').nth(21),v.map_err(|_|"unknown"));
      }
      for listed in [None,Some(""),Some("node.exe"),Some("system")] {
        println!("unopened {listed:?} {:?}",unopened(5,listed,&BRIDGE_IMAGES));
      }
      println!("ending {:?}",image_unless_ended(258,Some(0),None));
    }
"""
(d/'src/supervisor.rs').write_text(src+t.replace('    fn old(pid: u32) -> Proc {',cases+'    fn old(pid: u32) -> Proc {'))
r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::rv_','--nocapture','--test-threads=1'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(root/'target')})
raise SystemExit(r.returncode)
