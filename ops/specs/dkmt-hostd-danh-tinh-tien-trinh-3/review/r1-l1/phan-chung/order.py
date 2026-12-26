from extra import *
root=n/'order'
if not root.exists():shutil.copytree(base,root)
d=root/'dkmt-hostd'
test=t.replace('    fn old(pid: u32) -> Proc {',(n/'order.rs').read_text()+'    fn old(pid: u32) -> Proc {')
(d/'src/supervisor.rs').write_text(src+test)
r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','supervisor::tests::pr_','--nocapture','--test-threads=1'],cwd=d,env={**os.environ,'CARGO_TARGET_DIR':str(root/'target'),'TMPDIR':str(n/'tmp')})
raise SystemExit(r.returncode)
