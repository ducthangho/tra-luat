import concurrent.futures as cf,subprocess as sp,sys,os,shutil,pathlib
from pathlib import Path
root=Path(sys.argv[1]); w=Path.cwd()
M=[
('same_platform','*start != now','start.split(\':\').next() != now.split(\':\').next()'),
('same_ticks','*start != now','start.rsplit(\':\').next() != now.rsplit(\':\').next()'),
('constant_boot','&read("/proc/sys/kernel/random/boot_id")', '"fixed\\n"'),
('host_empty_keeps_old','(st.mcp_pid, st.mcp_start_id) = (std::process::id(), process_start(std::process::id()));','st.mcp_pid = std::process::id(); let t = process_start(st.mcp_pid); if !t.is_empty() { st.mcp_start_id = t; }'),
('tunnel_empty_keeps_old','(st.tunnel_pid, st.tunnel_start_id) = (pid, process_start(pid));','st.tunnel_pid = pid; let t = process_start(pid); if !t.is_empty() { st.tunnel_start_id = t; }'),
('zero_forget','let now = process_start(*pid);','let now = process_start(*pid); if *pid == 0 { start.clear(); }'),
('one_role_only','let now = process_start(*pid);','let now = process_start(*pid); if *pid == 0 { break; }'),
('both_different','let now = process_start(*pid);','let now = process_start(*pid);'),
('time_while_unreadable','let now = process_start(*pid);','let now = process_start(*pid); if now.is_empty() { start.clear(); }'),
('read_tok','let now = process_start(*pid);','let now = process_start(*pid);'),
]
M[7]=('double_status','.ok().map(HostState::without_reused_pids)', '.ok().map(|s:HostState| { let mut f = s.clone().without_reused_pids(); if f.mcp_pid != s.mcp_pid { f.tunnel_pid=s.tunnel_pid; f.tunnel_start_id=s.tunnel_start_id; } f })')
M[9]=('retained_stale','if !start.is_empty() && !now.is_empty()', 'if !start.is_empty() && !now.is_empty() && start.len() != now.len()')
def job(i):
    target=w/f'extra-target-{i}'; env=dict(os.environ,CARGO_TARGET_DIR=str(target),CARGO_BUILD_JOBS="1")
    base=w/f'extra-{i}'; shutil.copytree(root/'rust',base,dirs_exist_ok=True)
    p=base/'dkmt-hostd/src/supervisor.rs'
    s=p.read_text()
    for ix in range(i,len(M),3):
        name,a,b=M[ix]
        assert s.count(a)==1,(name,s.count(a))
        p.write_text(s.replace(a,b))
        tests=['cargo','+1.83.0','test','--locked','--offline']
        cmds=[tests,['cargo','+1.83.0','build','--locked','--offline'],['python3',str(root/'scripts/test_dkmt.py'),'--hostd',str(target/'debug/dkmt-hostd'),'--only','hostd:']]
        for j,cmd in enumerate(cmds):
            r=sp.run(cmd,cwd=base/'dkmt-hostd',env=env,capture_output=True,text=True)
            out=r.stdout+r.stderr
            (w/f'{name}.{j}.log').write_text(out)
            print(name,j,r.returncode, [l for l in out.splitlines() if 'test result:' in l or 'test_dkmt:' in l or '... FAILED' in l or 'panicked at' in l or l.startswith('error[')],flush=True)
            if j==0 and r.returncode or j==1 and r.returncode: break
with cf.ThreadPoolExecutor(3) as pool: list(pool.map(job,range(3)))
