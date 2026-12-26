import subprocess as sp,sys,os,concurrent.futures as cf,shutil
from pathlib import Path
root=Path.cwd(); src=Path(sys.argv[1]); original=Path(sys.argv[2]); B=Path(sys.argv[3]); H='dkmt-hostd'; U='src/supervisor.rs'
s=(src/'rust'/H/U).read_text()
start='    fn started(&self, pid: u32) -> String {\n        process_start(pid)'
M=[('no_real_tunnel',start,start.replace('process_start(pid)','if is_ours(pid, &BRIDGE_IMAGES) { process_start(pid) } else { String::new() }')),
   ('no_self',start,start.replace('process_start(pid)','if pid == std::process::id() { String::new() } else { process_start(pid) }')),
   ('mix_bridge','live(io, self.mcp_pid, &self.mcp_start_id)','live(io, self.mcp_pid, if self.tunnel_start_id.is_empty() { &self.mcp_start_id } else { &self.tunnel_start_id })'),
   ('mix_tunnel','live(io, self.tunnel_pid, &self.tunnel_start_id)','live(io, self.tunnel_pid, if self.mcp_start_id.is_empty() { &self.tunnel_start_id } else { &self.mcp_start_id })')]
def job(k):
    n,a,b=M[k]
    assert s.count(a)==1
    d=root/'extras'/n; target=root/f'target-m{k}'
    shutil.copytree(src/'rust',d,dirs_exist_ok=True); p=d/H/U; p.write_text(s.replace(a,b))
    env=dict(os.environ,CARGO_PROFILE_DEV_DEBUG='0',CARGO_TARGET_DIR=str(target),CARGO_BUILD_JOBS='1')
    for t,command in enumerate((['python','-B',str(B/'kiem-giu-nguyen.py'),str(original/'rust'/H/U),str(p)],['cargo','+1.83.0','test','--offline','--locked'],['cargo','+1.83.0','build','--offline','--locked'])):
        r=sp.run(command,cwd=d/H,env=env,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
        (d/f'{t}.log').write_text(r.stdout)
        print(n,t,r.returncode,[l for l in r.stdout.splitlines() if l.startswith(('cho doi','error','test result:')) or '... FAILED' in l],flush=True)
        if t==2 and not r.returncode: shutil.copy2(target/'debug/dkmt-hostd',d/'program')
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(job,range(len(M))))
for n,a,b in M:
    d=root/'extras'/n
    r=sp.run(['python','-B',str(src/'scripts/test_dkmt.py'),'--only','hostd:','--hostd',str(d/'program')],cwd=d,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
    (d/'hostd.log').write_text(r.stdout)
    print(n,'hostd',r.returncode,r.stdout,flush=True)
