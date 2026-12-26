from pathlib import Path
import os, shutil, subprocess as sp, concurrent.futures as cf
n=Path(os.environ['N'])
base=Path(os.environ['D'])/'rust'
s=(base/'dkmt-hostd/src/supervisor.rs').read_text()
i=s.index('#[cfg(test)]\nmod tests {')
src,t=s[:i],s[i:]
cases={
'late_host':[('if !tried && bridge_runs(io, &now.bridge())? {','if !tried && bridge_runs(io, &now.bridge()).unwrap_or(false) {')],
'start_tun':[('        io.kill(&tunnel, &TUNNEL_IMAGES)?;', '        let _ = io.kill(&tunnel, &TUNNEL_IMAGES);')],
'stop_tun':[('    io.kill(&tunnel, &TUNNEL_IMAGES)?;\n    wait_for_end(io, &Proc::default(), &tunnel)?;', '    let _ = io.kill(&tunnel, &TUNNEL_IMAGES);\n    wait_for_end(io, &Proc::default(), &tunnel)?;')],
'refresh':[('(direct || io.running(&st.tunnel(), &TUNNEL_IMAGES)?);','(direct || io.running(&st.tunnel(), &TUNNEL_IMAGES).unwrap_or(false));')],
'delay_tun':[('true\n    }) {\n        return io.pause(Duration::from_secs(5));','true\n    }) {\n        return io.pause(Duration::from_secs(1));')],
'wait_shape':[('looks == 50','looks == 25'),('looks += 1;\n        io.pause(Duration::from_millis(100));','looks += 1;\n        io.pause(Duration::from_millis(200));')],
'exit15':[('stop_bridge(p, port, secret, force, EXIT_WAIT)','stop_bridge(p, port, secret, force, Duration::from_secs(15))')],
'legacy_host':[('names.contains(&image.strip_suffix','!image.starts_with("dkmt-hostd") && names.contains(&image.strip_suffix')],
'legacy_tun':[('names.contains(&image.strip_suffix','!image.starts_with("devtunnel") && names.contains(&image.strip_suffix')],
'legacy_guidance':[('Run this command again; if that does not help, look at that process and, unless it is ours, set its PID in the state file to 0','Try again')],
'empty_stamp':[('Proc { pid, start: look(pid, &[]).ok().flatten().map(|seen| seen.start).unwrap_or_default() }','Proc { pid, start: look(pid, &[]).ok().flatten().map(|seen| seen.start).filter(|s| !s.is_empty()).unwrap_or_else(|| "unknown".into()) }')],
'real_stop_err':[('if p.pid != std::process::id() && is_ours(p, names)? {','if p.pid != std::process::id() && is_ours(p, names).unwrap_or(false) {')],
'ping45':[('ask_bridge(port, secret, "POST /shutdown", SHUTDOWN_ANSWER)','ask_bridge(port, secret, "POST /shutdown", Duration::from_secs(10))')],
'legacy_q':[('let runs = io.running(&old.tunnel(), &TUNNEL_IMAGES)? | bridge_runs(io, &old.bridge())?;', 'let runs = io.running(&old.tunnel(), &TUNNEL_IMAGES)? || bridge_runs(io, &old.bridge())?;')],
}
def variant(key):
    m=src
    for a,b in cases[key]:
        assert m.count(a)==1,(key,m.count(a))
        m=m.replace(a,b)
    return m
def work(k):
    root=n/'own'/str(k)
    if not root.exists(): shutil.copytree(base,root)
    d=root/'dkmt-hostd'
    for name in list(cases)[k::2]:
        (d/'src/supervisor.rs').write_text(variant(name)+t)
        with (n/'own'/(name+'.log')).open('w') as f:
            r=sp.run(['cargo','+1.83.0','test','--offline','--locked'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(root/'target'),'CARGO_BUILD_JOBS':'1','TMPDIR':str(n/'tmp')},stdout=f,stderr=sp.STDOUT)
        print(name,r.returncode,[l for l in (n/'own'/(name+'.log')).read_text().splitlines() if l.endswith('FAILED') or l.startswith(('test result:','error'))],flush=True)
if __name__=='__main__':
    for key in cases: variant(key)
    with cf.ThreadPoolExecutor(2) as ex: list(ex.map(work,range(2)))
