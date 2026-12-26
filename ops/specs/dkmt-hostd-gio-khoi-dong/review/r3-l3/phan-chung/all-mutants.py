from pathlib import Path
import os,subprocess as sp,shutil
n=Path.cwd()
p=n/'coverage/dkmt-hostd/src/supervisor.rs'
src=Path(os.environ['S']).read_text()
b=Path(os.environ['B'])
r=Path(os.environ['V'])
extra=''.join((r/'r1-l1/phan-chung'/(name+'.rs')).read_text() for name in ['ab','follow','matrix','own','race'])+(r/'r2-l2/phan-chung/guard-extra.rs').read_text()+(b/'phan-chung-luot-2.rs').read_text()+(b/'phan-chung-luot-3.rs').read_text()
env=dict(os.environ,CARGO_TARGET_DIR=str(n/'target-coverage'),SLEEP_DEV=str(n/'devtunnel'))
def run(label,args):
    result=sp.run(['cargo','+1.83.0',*args],cwd=p.parents[1],env=env,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
    Path(label+'.txt').write_text(result.stdout)
    print(label,result.returncode,[l[:145] for l in result.stdout.splitlines() if 'test result:' in l or 'FAILED' in l or 'error[' in l or 'REPORT ' in l][:6],flush=True)
for label,a,x in [
 ('url','            latest = store_url(io, path, &setup, &url)?;', '            latest = store_url(io, path, &setup, &url)?;\n            latest.tunnel_start_id.clear();'),
 ('retry','        if !recorded {','        if !recorded {\n            let start = io.started(pid);'),
 ('prefix','|| start == now {','|| start.starts_with(&now) {')]:
    assert src.count(a)==1
    variant=src.replace(a,x)
    p.write_text(variant)
    k=sp.run(['python3','-B',str(b/'kiem-giu-nguyen.py'),os.environ['A'],str(p)],text=True,capture_output=True)
    print('T2',label,k.returncode,k.stdout.strip(),flush=True)
    if label=='url':
        run('test-url',['test','--locked','--offline'])
        probe=Path('coverage.py').read_text().split('extra=r"""')[1].split('"""')[0]
        p.write_text(variant.rstrip()[:-1]+probe+'}\n')
        run('extra-url',['test','--locked','--offline','--','rv_result_identity','--nocapture'])
    target=n/('all-'+label)
    z=sp.run(['python3','-B',str(b/'phan-chung.py'),os.environ['U'],str(target),str(b/'phan-chung-luot-3.rs')],stdout=sp.PIPE,stderr=sp.STDOUT,text=True,env=env)
    assert '5 passed' in z.stdout,z.stdout[:500]
    harness=(target/'dkmt-hostd/src/supervisor.rs').read_text().split('// Ca cua reviewer o luot 3 bi ngat')[0]
    assert harness.count(a)==1
    p.write_text(harness.replace(a,x)+extra+'}\n')
    run('all-pc-'+label,['test','--locked','--offline','--','rv_','--test-threads=1'])
    p.write_text(variant)
    run('build-'+label,['build','--offline','--locked'])
    tests=sp.run(['python3','-B',str(Path(os.environ['T'])/os.environ['K']/'scripts/test_dkmt.py'),'--hostd',str(n/'target-coverage/debug/dkmt-hostd'),'--only','hostd:'],env=env,text=True,capture_output=True)
    print('hostd',label,tests.returncode,tests.stdout[:250],flush=True)
