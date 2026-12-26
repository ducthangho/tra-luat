from pathlib import Path as P
import shutil,sys,subprocess as sp,os,time
s=P.cwd(); d=s/'r3/.agents/skills/dieu-khien-may-tinh/rust'; w=s/'mine'
shutil.copytree(d,w,dirs_exist_ok=True)
b=s/'base/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs'
p=w/'dkmt-hostd/src/supervisor.rs'
orig=(d/'dkmt-hostd/src/supervisor.rs').read_text()
def change(x,a,b):
    assert x.count(a)==1,(a,x.count(a))
    return x.replace(a,b)
variants={'ok':orig}
for key in ('mcp','tunnel'):
    a=f'    pub {key}_start_id: String,'
    y=change(orig,a,a+'\n    #[serde(skip)]\n    pub first_seen: std::sync::OnceLock<u32>,')
    a=f'live(io, self.{key}_pid, &self.{key}_start_id)'
    variants[key+'_cache']=change(y,a,f'*self.first_seen.get_or_init(|| {a})')
    a='        // Keep a process that somebody else recorded meanwhile.'
    variants[key+'_clear']=change(orig,a,f'        st.{key}_start_id.clear();\n'+a)
def run(cmd,wd,log):
    r=sp.run(cmd,cwd=wd,text=True,capture_output=True)
    o=r.stdout+r.stderr;(s/log).write_text(o)
    print(log,r.returncode,*[l[:160] for l in o.splitlines() if l.startswith(('test result:','cho doi','error','FRESH','test_dkmt:')) or 'FAILED' in l][:7],flush=True)
    return r.returncode
for key,v in variants.items():
    p.write_text(v)
    run(['python','-B',sys.argv[1],str(b),str(p)],s,key+'.t2')
    cargo=['cargo','+1.83.0','test','--offline','--locked']
    rc=run(cargo+(['--','supervisor::tests::g2'] if key=='ok' or 'clear' in key else []),p.parents[1],key+'.orig')
    if key.endswith('cache') and not rc:
        run(['cargo','+1.83.0','build','--offline','--locked'],p.parents[1],key+'.built')
        run(['python','-B','scripts/test_dkmt.py','--hostd',str(s/'target/debug/dkmt-hostd'),'--only','hostd:'],d.parent,key+'.host')
    p.write_text(v.rstrip()[:-1]+P('guards3.rs').read_text()+'}\n')
    run(cargo+['--','rv_','--nocapture','--test-threads=1'],p.parents[1],key+'.guard')
