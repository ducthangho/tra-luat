import os,subprocess as sp, shutil
from pathlib import Path
n=Path(__file__).parent
root=n/'race'
rel=Path('.agents/skills/dieu-khien-may-tinh/rust')
txt=r"""
    #[test]
    fn rv_early() {
        for when in ["health", "after", "same"] {
         for force in [true,false] {
           let f=running("early3").on("health",move |f| {
             if when=="health" && f.count("health")==1 {
                f.end(100);
                *f.health.lock().unwrap()=None;
             }
           }).on("dc", move |f| {
             if f.count("dc")==1 && when!="same" {
                 if when=="after" { f.end(100); *f.health.lock().unwrap()=None; }
                 assert!(!f.runs(100));
                 start(f,&opts(),&f.path,None).map(|_|()).unwrap();
                 assert!(f.runs(101) && f.runs(201));
             }
           }).on("spawn",move |f| {
             if f.count("spawn")==1 && when!="same" {
                f.alive.lock().unwrap().extend([101,201]);
                f.edit(|s|{WRITE_B});
             }
           });
           f.end(200);
           f.edit(|s|{WRITE_A});
           let r=start(&f,&HostOptions{port:18766,force,..opts()},&f.path,None).map(|_|());
           println!("when={when} force={force} result={r:?} kill201={} disk={}/{} port={} alive={}/{} spawn={} stopB={} trace={:?}",f.count("kill 201"),f.disk().mcp_pid,f.disk().tunnel_pid,f.disk().port,f.runs(101),f.runs(201),f.count("spawn"),f.count("stop 101")+f.count("force 101"),f.calls());
         }
        }
    }
"""
r2=n/'r2'
if not r2.exists():
    shutil.copytree(n/'base',r2)
    patch=Path('ops/specs/dkmt-hostd-danh-tinh-tien-trinh-3/ban-thu-r2/ban-thu.patch').resolve()
    sp.run(['git','apply',str(patch)],cwd=r2,check=True)
for name,repo in [('base',n/'base'),('r2',r2),('r3',n/'copy')]:
    d=root/'early'/ 'dkmt-hostd'
    if not d.exists():shutil.copytree(repo/rel,d.parent)
    src=(repo/rel/'dkmt-hostd/src/supervisor.rs').read_text()
    a='s.tunnel_pid=0;' if name=='base' else 's.set_bridge(f.identify(100));s.set_tunnel(Proc::default());'
    b='s.mcp_pid=101;s.tunnel_pid=201;' if name=='base' else 's.set_bridge(f.identify(101));s.set_tunnel(f.identify(201));'
    (d/'src/supervisor.rs').write_text(src.replace('    fn host() -> HostState {',txt.replace('WRITE_A',a).replace('WRITE_B',b)+'    fn host() -> HostState {'))
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::rv_early','--nocapture'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(root/'target')},capture_output=True,text=True)
    print(name,r.returncode,r.stdout,r.stderr[-600:],flush=True)
    assert r.returncode==0
