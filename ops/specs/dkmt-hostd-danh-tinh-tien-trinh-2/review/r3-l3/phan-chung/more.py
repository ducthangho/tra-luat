from pathlib import Path
import shutil, os, subprocess, concurrent.futures as cf, sys
base=Path(sys.argv[1]); top=Path(__file__).parent
s=(base/'dkmt-hostd/src/supervisor.rs').read_text()
i=s.index('#[cfg(test)]\nmod tests {')
src=s[:i]; tests=s[i:]
cases={
 'short_delay':('looks == 50','looks == 10'),
 'no_delay':('looks += 1;\n        io.pause(Duration::from_millis(100));','looks += 1;\n        io.pause(Duration::ZERO);'),
 'erase_legacy':('if edit(&mut st)? {','if edit(&mut st)? {\n            st.mcp_start_file_time_utc = 0; st.tunnel_start_file_time_utc = 0;'),
 'use_legacy':('Proc { pid: self.mcp_pid, start: self.mcp_start_id.clone() }','Proc { pid: self.mcp_pid, start: if self.mcp_start_file_time_utc > 0 { format!("windows:{}", self.mcp_start_file_time_utc) } else { self.mcp_start_id.clone() } }'),
 'stop_force':('io.stop_bridge(&bridge, port, &st.local_secret, force)?;', 'let mut target = bridge.clone(); if force { target.start.clear(); } io.stop_bridge(&target, port, &st.local_secret, force)?;'),
 'start_force':('io.stop_bridge(&bridge, old_port, &now.local_secret, opts.force)?;', 'let mut target = bridge.clone(); if opts.force { target.start.clear(); } io.stop_bridge(&target, old_port, &now.local_secret, opts.force)?;'),
 'late_name':('while is_ours(p, &BRIDGE_IMAGES) {','while is_ours(&Proc { pid, ..Default::default() }, &BRIDGE_IMAGES) {'),
 'retry_gone':('let tunnel = forgotten.tunnel();','let tunnel = forgotten.tunnel();\n    if !tunnel.start.is_empty() && tunnel.pid != 0 && !io.running(&tunnel, &TUNNEL_IMAGES) && bridge.pid == 0 { return Err("already gone".into()); }'),
 'keep_tunnel':('st.tunnel() == seen;', 'st.tunnel_pid == seen.pid;'),
 'same_child':('Ok(st) if st.tunnel() != me =>','Ok(st) if st.tunnel_pid != me.pid =>'),
 'boot_ignored':('return p.start == *start;', 'return p.start.rsplit(\':\').next() == start.rsplit(\':\').next();'),
 'self_guard':('if p.pid == std::process::id() || !is_ours(p, names) {','if !is_ours(p, names) {'),
 'ignore_pid0':('    if pid == 0 {\n        return None;\n    }\n    let (name, ticks)', '    if pid == 0 { return Some(("node".into(), String::new())); }\n    let (name, ticks)'),
 'tunnel_before_bridge_saved':('    let forgotten = update_host_state(io, path, false, |st| {','    io.kill(&st.tunnel(), &TUNNEL_IMAGES);\n    let forgotten = update_host_state(io, path, false, |st| {'),
 'status_control':('json!(io.running(&st.tunnel(), ','json!(io.running(&Proc { pid: st.tunnel_pid, ..Default::default() }, '),
}
def group(k):
    folder=top/('extra'+str(k))
    if not folder.exists(): shutil.copytree(base,folder)
    root=folder/'dkmt-hostd'
    for n,(a,b) in list(cases.items())[k::3]:
        assert src.count(a)==1,(n,src.count(a))
        srcnew=src.replace(a,b)
        if n=='self_guard':
            srcnew=srcnew.replace('    let _ = run_with_timeout(Command::new("kill")','    assert_ne!(p.pid, std::process::id(), "would signal caller");\n    let _ = run_with_timeout(Command::new("kill")')
        (root/'src/supervisor.rs').write_text(srcnew+tests)
        r=subprocess.run(['cargo','+1.83.0','test','--offline','--locked'],cwd=root,env={**os.environ, 'CARGO_TARGET_DIR':str(folder/'target')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (top/(n+'.log')).write_text(r.stdout)
        print(n,r.returncode,[l for l in r.stdout.splitlines() if l.startswith('test result:') or l.endswith('FAILED') or l.startswith('error[')],flush=True)
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(group,range(3)))
