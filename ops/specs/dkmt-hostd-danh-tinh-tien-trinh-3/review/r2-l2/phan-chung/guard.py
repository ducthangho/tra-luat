from more import *
root=n/'guard'
if not root.exists():
    shutil.copytree(base,root)
    shutil.copytree(n/'target',root/'target')
d=root/'dkmt-hostd'
tt=t.replace('    fn old(pid: u32) -> Proc {',(n/'guard.rs').read_text()+'    fn old(pid: u32) -> Proc {')
for key in ['base','no_recheck_B_start','no_recheck_B_stop','unknown_after_stop','alt_wait','partial_thread','letter_boot','late_health','initial_mode','no_force_self']:
    (d/'src/supervisor.rs').write_text((src if key=='base' else variant(key))+tt)
    r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::rv_','--nocapture','--test-threads=1'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(root/'target')},capture_output=True,text=True)
    (root/(key+'.log')).write_text(r.stdout+r.stderr)
    print(key,r.returncode,[l for l in (r.stdout+r.stderr).splitlines() if l.endswith('FAILED') or l.startswith(('    supervisor::','test result:','error'))],flush=True)
    assert (r.returncode==0 and '9 passed' in r.stdout) if key=='base' else (r.returncode==101 and '8 passed; 1 failed' in r.stdout)
