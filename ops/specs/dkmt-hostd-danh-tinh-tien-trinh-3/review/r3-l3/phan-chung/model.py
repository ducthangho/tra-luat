from pathlib import Path
import subprocess as sp,os
n=Path(__file__).parent
d=n/'guard/dkmt-hostd'
txt=(n/'copy/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs').read_text()
anchor='            let mut once = self.unknown_once.lock().unwrap();'
assert txt.count(anchor)==1
# Model the Err/None branch of Process::open (lines 818-820, 731-732) when the synthetic host PID is not queryable.
model='''
            if p.pid==100 && self.runs(p.pid) {
                let listed = if self.cfg_mode=="normal" {"dkmt-hostd.exe"} else {"dkmt-hostd-test.exe"};
                let open = unopened(5,Some(listed),names).map(|_|None);
                return judge(p,open,names)
            }
'''
case=r'''
    #[test]
    fn rv_unopened() {
        for name in ["normal","renamed"] {
          for move_port in [true,false] {
            let mut f=started("winname",Fake::identify);
            f.cfg_mode=name.into();
            f.edit(|s| {s.transport_mode="direct".into(); s.set_tunnel(Proc::default());});
            f.end(200);
            *f.health.lock().unwrap()=Some("direct");
            let before=f.bytes();
            assert!(f.runs(100) && f.identify(100)==f.disk().bridge());
            let r=if move_port {start(&f,&HostOptions{port:18766,transport_mode:"direct".into(),force:true,..opts()},&f.path,None).map(|_|())}
                else {stop(&f,&f.path,18765,true).map(|_|())};
            println!("{name} move={move_port} result={r:?} unchanged={} live100={} asked_spawn={} disk={:?} port={}",before==f.bytes(),f.runs(100),f.count("spawn"),f.disk().bridge(),f.disk().port);
          }
        }
    }
    #[test]
    fn rv_summary() {
      for direct in [false,true] {
        for p in [100,200] {
          let f=started("summary3",Fake::identify);
          f.edit(|s| {
            if p==100 {s.set_bridge(old(p));} else {s.set_tunnel(old(p));}
            if direct {s.transport_mode="direct".into();}
          });
          let status:Value=serde_json::from_str(&status_json(&f,Some(&f.disk()),0)).unwrap();
          println!("direct={direct} mismatch={p} result={}",status["TunnelReady"]);
        }
      }
      let seen=|| Ok(Some(Seen{image:Some("node".into()), start:String::new()}));
      for timed in [true,false] {
        let p=if timed {old(7)} else {named(7)};
        println!("name=node no live time dated={timed} judge={:?}",judge(&p,seen(),&BRIDGE_IMAGES));
      }
    }
'''
(d/'src/supervisor.rs').write_text(txt.replace(anchor,model+anchor).replace('    fn old(pid: u32) -> Proc {',case+'    fn old(pid: u32) -> Proc {'))
r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::rv_','--nocapture','--test-threads=1'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(n/'guard/target')})
raise SystemExit(r.returncode)
