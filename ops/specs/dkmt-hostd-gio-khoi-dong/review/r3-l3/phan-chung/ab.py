from pathlib import Path
import os, shutil, subprocess as sp
n=Path.cwd()
for v,src in [('base',n/'nen'/os.environ['K']/'rust'),('r3',Path(os.environ['U']))]:
    t=n/('ab-'+v)
    shutil.copytree(src,t,dirs_exist_ok=True)
    p=t/'dkmt-hostd/src/supervisor.rs'
    s=p.read_text()
    # Marker of a scheduling boundary in both copies, no change to any conditional or local value.
    for line,key in [('let (bridge, port) = (st.mcp_pid, if st.port > 0 { st.port } else { fallback_port });','host'),('let tunnel = forgotten.tunnel_pid;','tunnel'),('let seen = st.tunnel_pid;','adopt')]:
        assert s.count(line)==1
        s=s.replace(line,line+f'\n    io.rv_mark("{key}");')
    s=s.replace('trait HostIo: Sync {','trait HostIo: Sync {\n    fn rv_mark(&self,_tag:&str) {}').replace('impl HostIo for Fake {','impl HostIo for Fake {\n        fn rv_mark(&self,tag: &\'static str) { let _ = self.hit(tag); }').replace('fn rv_mark(&self,_tag:&str)','fn rv_mark(&self,_tag: &\'static str)')
    extra=r"""
    fn pair_ab(f: &Fake, p:u32, hour:&str, live:&str) {
        let role=if p==100 {"mcp"} else {"tunnel"};
        let mut v:Value=serde_json::from_slice(&f.bytes().unwrap()).unwrap();
        v[format!("{role}Pid")]=json!(p);
        v[format!("{role}StartId")]=json!(hour);
        fs::write(&f.path,v.to_string()).unwrap();
        //LIVE
    }
    #[test]
    fn rv_between() {
        for mark in ["host","tunnel","adopt"] {
          for (label,written,actual) in [("updated","windows:300","windows:300"),("foreign","windows:100","windows:300"),("no_time","","windows:300"),("equal","windows:100","windows:100")] {
            for force in [false,true] {
              if mark=="adopt" && force {continue}
              let p=if mark=="host" {100} else {200};
              let f=stopped("between").on(mark,move|f|{
                if f.count(mark)!=1 {return}
                f.alive.lock().unwrap().push(p);
                pair_ab(f,p,written,actual);
              });
              pair_ab(&f,p,if label=="no_time" {""} else {"windows:100"},"");
              if mark=="adopt" {tunnel_round(&f,Path::new("x"),&setup(),&f.path);}
              else {stop(&f,&f.path,18765,force).unwrap();}
              let after=f.disk();
              let pid=if p==100 {after.mcp_pid} else {after.tunnel_pid};
              let lives=f.runs(p);
              let opens=f.count("open");
              stop(&f,&f.path,18765,true).unwrap();
              println!("BETWEEN {mark} {label} force={force} file={pid} live={lives} open={opens} after2={}",f.runs(p));
            }
          }
        }
    }
    #[test]
    fn rv_registration() {
        for mark in ["stopped","sid"] {
          for (old,new) in [("windows:100","windows:300"),("windows:100",""),("","windows:300"),("","")] {
            for force in [false,true] {
              let f=running("registered").on(mark,move|f|{
                if f.count(mark)!=1 {return}
                f.alive.lock().unwrap().push(100);
                pair_ab(f,100,new,"windows:300");
              });
              pair_ab(&f,100,old,"windows:100");
              *f.health.lock().unwrap()=None;
              let r=start(&f,&HostOptions{force,..opts()},&f.path,None);
              let pid=f.disk().mcp_pid;
              stop(&f,&f.path,18765,true).unwrap();
              println!("RECORD {mark} {old:?} {new:?} force={force} ok={} file={pid} pauses={} spawn={} after2={}",r.is_ok(),f.count("pause"),f.count("spawn"),f.runs(100));
            }
          }
        }
    }
    """
    if v=='r3': extra=extra.replace('//LIVE','f.starts.lock().unwrap().insert(p,live.to_string());')
    p.write_text(s.rstrip()[:-1]+extra+'}\n')
    r=sp.run(['cargo','+1.83.0','test','--locked','--offline','--','rv_','--nocapture','--test-threads=1'],cwd=p.parents[1],env=dict(os.environ,CARGO_TARGET_DIR=str(n/('target-ab-'+v))),text=True,stderr=sp.STDOUT,stdout=sp.PIPE)
    Path('ab-'+v+'.txt').write_text(r.stdout)
    print(v,r.returncode,flush=True)
    print(*[x for x in r.stdout.splitlines() if ' updated ' in x or ('RECORD sid' in x and 'force=false' in x) or 'test result' in x or 'error[' in x],sep='\n',flush=True)
    r.check_returncode()
