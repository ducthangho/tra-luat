from pathlib import Path
import os,sys,subprocess as sp,shutil,hashlib
n=Path(__file__).parent
base=n/'copy/.agents/skills/dieu-khien-may-tinh/rust'
dest=n/'probes'
if not dest.exists(): shutil.copytree(base,dest)
host=dest/'dkmt-hostd'
orig=(base/'dkmt-hostd/src/supervisor.rs').read_text()
m,t=orig.split('#[cfg(test)]\nmod tests {',1)
t='#[cfg(test)]\nmod tests {'+t
M={
'wait_retry':('while p.pid != std::process::id() && io.running(p, names)? {','while p.pid != std::process::id() && io.running(p, names).or_else(|_| io.running(p, names))? {'),
'legacy_topup':('    refuse_running(io, &old, st)','    if st.mcp_pid != 0 && st.mcp_start_id.is_empty() { st.set_bridge(io.identify(st.mcp_pid)); }\n    refuse_running(io, &old, st)'),
'legacy_tunnel':('    refuse_running(io, &old, st)','    if st.tunnel_pid != 0 && st.tunnel_start_id.is_empty() { st.set_tunnel(io.identify(st.tunnel_pid)); }\n    refuse_running(io, &old, st)'),
'win_role':('Some(image) if !image.is_empty() && !is_called(image, names) => Ok(()),','Some(image) if !image.is_empty() && !is_called(image, &BRIDGE_IMAGES) => Ok(()),'),
'unknown_child':('st.set_tunnel(me.clone());','if !me.start.is_empty() { st.set_tunnel(me.clone()); }'),
'pid_name':('names.contains(&image.strip_suffix(".exe").unwrap_or(image))','names.contains(&image.strip_suffix(".exe").unwrap_or(image)) || image.starts_with("node-")'),
'late_host':('        prepare_state(io, opts, mode, &secret, st)?;\n        st.set_bridge','        let _ = bridge_runs(io, &st.bridge())?;\n        prepare_state(io, opts, mode, &secret, st)?;\n        st.set_bridge'),
'log_only':('    start(&RealIo, opts, state_path, None).map(|st| status_json(&RealIo, Some(&st), st.port))','    start(&RealIo, opts, state_path, None).and_then(|st| { let _ = both_run(&RealIo, &st)?; Ok(status_json(&RealIo, Some(&st), st.port)) })'),
'force_as_gentle':('io.stop_bridge(&bridge, old_port, &now.local_secret, opts.force)?;', 'io.stop_bridge(&bridge, old_port, &now.local_secret, false)?;'),
'stop_omit_force':('io.stop_bridge(&bridge, port, &st.local_secret, force)?;', 'io.stop_bridge(&bridge, port, &st.local_secret, false)?;'),
'late_refresh':('    let (_, tunnel_runs) = both_run(io, &st)?;', '    let (_, tunnel_runs) = if force { both_run(io, &st)? } else { (false, io.running(&st.tunnel(), &TUNNEL_IMAGES)?) };'),
'initial_timeout':('if looks == 50 {','if looks == 50 {'),
'PS_tunnel':('Proc { pid: self.tunnel_pid, start: self.tunnel_start_id.clone() }','Proc { pid: self.tunnel_pid, start: if self.tunnel_start_id.is_empty() && self.tunnel_start_file_time_utc > 0 {format!("windows:{}", self.tunnel_start_file_time_utc)} else { self.tunnel_start_id.clone() } }'),
'clear_tunnel_on_unknown':('    wait_for_end(io, &tunnel, &TUNNEL_IMAGES)?;\n    let st =', '    if let Err(e) = wait_for_end(io, &tunnel, &TUNNEL_IMAGES) { if e.contains("did not end") { return Err(e); } }\n    let st ='),
'late_status':('    Ok(status_json(io, Some(&st), fallback_port))','    let _ = both_run(io, &st)?;\n    Ok(status_json(io, Some(&st), fallback_port))'),
'wait_host_new':('    if !reusable && bridge_runs(io, &now.bridge())? {','    if !reusable && bridge_runs(io, &now.bridge()).or_else(|_| bridge_runs(io, &now.bridge()))? {'),
'lose_reused':('let same = st.bridge() == bridge;', 'let same = st.bridge() == bridge || bridge.start.is_empty() && st.mcp_pid == bridge.pid;'),
}
def variant(key):
    if key=='ref': return m
    a,b=M[key]
    assert m.count(a)==1,(key,m.count(a))
    return m.replace(a,b)
def run(key,probe=None):
    add=''
    test=[]
    if probe:
        add=(n/'guards.rs').read_text()
        test=['--','rv3_','--nocapture','--test-threads=1']
    code=variant(key)+t
    if probe:
        code=code.replace('    fn old(pid: u32) -> Proc {',add+'\n    fn old(pid: u32) -> Proc {').replace('let reborn = self.reborn.lock().unwrap().contains(&pid);','if pid == 777 && self.unknown.lock().unwrap().contains(&pid) {return named(pid);}\n            let reborn = self.reborn.lock().unwrap().contains(&pid);')
    (host/'src/supervisor.rs').write_text(code)
    log=dest/(key+('.probe' if probe else '')+'.log')
    with log.open('w') as f:
        r=sp.run(['cargo','+1.83.0','test','--locked','--offline']+test, cwd=host,env={**os.environ,'CARGO_TARGET_DIR':str(dest/'target')},stdout=f,stderr=sp.STDOUT,timeout=120)
    print(key,'probe' if probe else 'all',hashlib.sha256(code.encode()).hexdigest()[:9],r.returncode,[l for l in log.read_text().splitlines() if l.endswith('FAILED') or l.startswith(('test result:','error'))],flush=True)
if __name__=='__main__':
    for k in M: variant(k)
    for k in sys.argv[1:] or [k for k in M if k!='initial_timeout']: run(k,os.environ.get('PROBE'))
