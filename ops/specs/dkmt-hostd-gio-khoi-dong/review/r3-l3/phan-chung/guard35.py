import subprocess as sp,os,shutil
from pathlib import Path
t=Path('guard35')
shutil.copytree(os.environ['U'],t,dirs_exist_ok=True)
p=t/'dkmt-hostd/src/supervisor.rs'
s=p.read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
edit('fn stop_tracked(pid: u32, names: &[&str]) {','''thread_local!{static OWN_PID: std::cell::Cell<u32> = const { std::cell::Cell::new(0) };}
fn stop_tracked(pid: u32, names: &[&str]) {
    let owned=OWN_PID.with(|v| v.get());
    println!("RV_GUARD pid={pid} owned={owned}");
    assert!(pid==0 || pid==owned, "not owned");''')
edit('                (*record.0, *record.1) = (pid, start);','                (*record.0, *record.1) = (pid, start);\n                OWN_PID.with(|v|v.set(pid));')
edit('    let read = |path: &str| fs::read_to_string(path).unwrap_or_default();','    assert_ne!(pid,777,"unexpected real read");\n    let read = |path: &str| fs::read_to_string(path).unwrap_or_default();')
for name,code in [('ok',s),('guard',s.replace('OWN_PID.with(|v|v.set(pid));','OWN_PID.with(|v|v.set(pid)); if !tunnel { st.tunnel_pid=200; }')),('read',s.replace('let start = io.started(pid);','let start = process_start(pid);'))]:
    p.write_text(code)
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::g24','supervisor::tests::g8','--test-threads=1','--nocapture'],cwd=p.parents[1],text=True,capture_output=True,env=dict(os.environ,CARGO_TARGET_DIR=str(Path('target-guard').resolve())))
    Path('guard-'+name+'.txt').write_text(r.stdout+r.stderr)
    print(name,r.returncode,[l[:112] for l in (r.stdout+r.stderr).splitlines() if 'RV_GUARD' in l or 'unexpected real' in l or 'not owned' in l or 'test result:' in l or 'error[' in l],flush=True)
