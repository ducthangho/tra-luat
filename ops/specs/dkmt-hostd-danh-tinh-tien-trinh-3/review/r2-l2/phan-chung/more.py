from pathlib import Path
import os, shutil, subprocess as sp, concurrent.futures as cf
n=Path(os.environ['N']);base=Path(os.environ['D'])/'rust'
s=(base/'dkmt-hostd/src/supervisor.rs').read_text()
i=s.index('#[cfg(test)]\nmod tests {')
src,t=s[:i],s[i:]
cases={
'stale_start':[('        tunnel = now.tunnel();','        tunnel = before.tunnel();')],
'no_recheck_B_start':[('now.bridge() != bridge && bridge_runs(io, &now.bridge())?', 'now.bridge() != bridge && bridge_runs(io, &now.bridge()).unwrap_or(false)')],
'no_recheck_B_stop':[('if bridge_runs(io, &forgotten.bridge())? {','if bridge_runs(io, &forgotten.bridge()).unwrap_or(false) {')],
'exit_early_B_stop':[('if bridge_runs(io, &forgotten.bridge())? {','if forgotten.mcp_pid != 0 {')],
'exit_early_B_start':[('now.bridge() != bridge && bridge_runs(io, &now.bridge())?', 'now.bridge() != bridge && now.mcp_pid != 0')],
'partial_thread':[('fields.next()?.parse().ok()?','fields.next()?.parse().unwrap_or(1)')],
'letter_boot':[('b.trim().len() == 36','b.trim().len() >= 9')],
'late_health':[('    let (_, tunnel_runs) = both_run(io, &st)?;', '    let _ = io.health(port, &st.local_secret);\n    let (_, tunnel_runs) = both_run(io, &st)?;')],
'alt_wait':[('looks += 1;\n        io.pause(Duration::from_millis(100));','looks += 1;\n        io.pause(Duration::from_millis(if looks % 2 == 0 { 150 } else { 50 }));')],
'initial_mode':[('    let (tried, _) = both_run(io, &before)?;', '    let (tried, _) = if before.is_direct() { (false,false) } else { both_run(io, &before)? };')],
'old_shape':[('looks == 50','looks == 25'),('looks += 1;\n        io.pause(Duration::from_millis(100));','looks += 1;\n        io.pause(Duration::from_millis(200));')],
'ignore_stop_wait_once':[('    wait_for_end(io, &tunnel, &TUNNEL_IMAGES)?;\n    let st','    wait_for_end(io, &tunnel, &TUNNEL_IMAGES).or_else(|_| wait_for_end(io, &tunnel, &TUNNEL_IMAGES))?;\n    let st')],
'old_http':[('ask_bridge(port, secret, "POST /shutdown", SHUTDOWN_ANSWER)','ask_bridge(port, secret, "POST /shutdown", Duration::from_secs(10))')],
'old_exit':[('stop_bridge(p, port, secret, force, EXIT_WAIT)','stop_bridge(p, port, secret, force, Duration::from_secs(15))')],
'no_force_self':[('    if pid == std::process::id() || !is_ours(p, &BRIDGE_IMAGES)? {','    if !is_ours(p, &BRIDGE_IMAGES)? {')],
'fail_silently':[('    if !tried && bridge_runs(io, &now.bridge())? {','    if !tried && bridge_runs(io, &now.bridge()).unwrap_or(false) {')],
'start_omit_tunnel_when_direct':[('if direct || first != Setup::of(&plan) {','if first != Setup::of(&plan) {')],
'unknown_after_stop':[('    if bridge_runs(io, &forgotten.bridge())? {','    if bridge_runs(io, &forgotten.bridge()).unwrap_or(true) {')],
}
def variant(key):
    m=src
    for a,b in cases[key]:
        assert m.count(a)==1,(key,m.count(a))
        m=m.replace(a,b)
    return m
def work(k):
    root=n/'extra'/str(k)
    if not root.exists():
        shutil.copytree(base,root)
        shutil.copytree(n/'target',root/'target')
    d=root/'dkmt-hostd'
    for name in list(cases)[k::2]:
        (d/'src/supervisor.rs').write_text(variant(name)+t)
        log=n/'extra'/(name+'.log')
        with log.open('w') as f:
            r=sp.run(['cargo','+1.83.0','test','--offline','--locked'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(root/'target'),'CARGO_BUILD_JOBS':'1'},stdout=f,stderr=sp.STDOUT)
        print(name,r.returncode,[l for l in log.read_text().splitlines() if l.endswith('FAILED') or l.startswith(('test result:','error'))],flush=True)
if __name__=='__main__':
    for key in cases:variant(key)
    with cf.ThreadPoolExecutor(2) as ex: list(ex.map(work,range(2)))
