from pathlib import Path
import sys,shutil,subprocess as sp,re
root=Path(sys.argv[1])
work=Path('observed')
shutil.copytree(root/'rust', work,dirs_exist_ok=True)
p=work/'dkmt-hostd/src/supervisor.rs'
s=p.read_text()
def repl(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
repl('let real = process_start(pid);','''let real = process_start(pid);
        let tick = |pid| fs::read_to_string(format!("/proc/{}/stat",pid)).unwrap().rsplit_once(") ").unwrap().1.split(' ').nth(19).unwrap().to_owned();
        eprintln!("TICKS {} {} {} {} SAME={}",me,tick(me),pid,tick(pid),real==process_start(me));''')
repl('fn stop_tracked(pid: u32, names: &[&str]) {','''fn stop_tracked(pid: u32, names: &[&str]) {
    eprintln!("TRACKED pid={pid} names={names:?}");
    if pid==200 { eprintln!("WOULD_CALL_KILL_200"); return; }''')
repl('let f = running("g22c");','''let f = running("g22c");
        eprintln!("G22C port={} tunnel={} child={}",f.disk().port,f.disk().tunnel_pid,pid);''')
def run(n):
    p.write_text(s)
    sp.run(['cargo','+1.83.0','test','--locked','--offline','--no-run'],cwd=work/'dkmt-hostd',check=True)
    for i in range(n):
        r=sp.run(['cargo','+1.83.0','test','--locked','--offline','--','g22','--nocapture'],cwd=work/'dkmt-hostd',capture_output=True,text=True)
        print(r.returncode,*[l for l in r.stderr.splitlines() if l.startswith(('TICKS','G22C','TRACKED','WOULD'))])
run(10)
repl('let child = Node(Command::new(node).args(["-e", "setInterval(() => {}, 1000)"])','''thread::sleep(Duration::from_millis(40));
        let child = Node(Command::new(node).args(["-e", "setInterval(() => {}, 1000)"])''')
run(4)
