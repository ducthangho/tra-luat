import os,shutil,subprocess as sp
from pathlib import Path
d=Path('metrics')
shutil.copytree(os.environ['U'],d,dirs_exist_ok=True)
p=d/'dkmt-hostd/src/supervisor.rs'
s=Path(os.environ['S']).read_text()
def insert(anchor,x):
    global s
    assert s.count(anchor)==1,anchor
    s=s.replace(anchor,anchor+'\n'+x)
insert('    impl HostIo for Fake {','')
insert('    type Edit = fn(&mut HostState);','    thread_local!(static READS: std::cell::Cell<u32> = const { std::cell::Cell::new(0) });')
insert('        fn started(&self, pid: u32) -> String {','            READS.with(|n|n.set(n.get()+1));')
insert('        let mut f = running("g22");','        READS.with(|n|n.set(0));')
insert('        let answer = flow(&f);','        println!("READS {}",READS.with(|n|n.get()));')
extra="""
    #[test]
    fn rv_port(){
        for port in [18765,18766] {
            let f=running("message").on("stopped",|f|{
                f.alive.lock().unwrap().push(100);
                f.edit(|s|s.mcp_start_id="windows:300".into());
                f.starts.lock().unwrap().insert(100,"windows:300".into());
            });
            f.edit(|s|s.mcp_start_id="windows:100".into());
            f.starts.lock().unwrap().insert(100,"windows:100".into());
            *f.health.lock().unwrap()=None;
            let err=start(&f,&HostOptions{port, ..opts()},&f.path,None).err().unwrap();
            println!("PORT {port} pid={} spawn={} err={err}",f.disk().mcp_pid,f.count("spawn"));
        }
    }
"""
p.write_text(s.rstrip()[:-1]+extra+'}\n')
r=sp.run(['cargo','+1.83.0','test','--locked','--offline','--','rv_port','supervisor::tests::g22','--test-threads=1','--nocapture'],cwd=p.parents[1],stdout=sp.PIPE,stderr=sp.STDOUT,text=True,env=dict(os.environ,CARGO_TARGET_DIR=str(Path('target-guard').resolve())))
Path('metrics.txt').write_text(r.stdout)
print(r.returncode,[x for x in r.stdout.splitlines() if 'PORT ' in x or 'test result:' in x or 'error[' in x][:6])
import re,collections
print(collections.Counter(re.findall('READS ([0-9]+)',r.stdout)))
