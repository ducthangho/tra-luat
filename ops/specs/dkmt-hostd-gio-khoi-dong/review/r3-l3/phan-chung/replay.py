from pathlib import Path
import os,shutil,subprocess as sp,re
v,b=Path(os.environ['V']), Path(os.environ['B'])
src=Path('nen')/os.environ['K']/'rust'
t=Path('old')
shutil.copytree(src,t,dirs_exist_ok=True)
p=t/'dkmt-hostd/src/supervisor.rs'
example=(b/'phan-chung-luot-3.rs').read_text().split('    #[test]\n    fn rv_reread')[0]
example=example.replace('f.starts.lock().unwrap().insert(pid,now.into());','let _=(f,pid,now);')
extra=''.join((v/'r2-l2/phan-chung'/f).read_text() for f in ['new-cases.rs','cases-plus.rs'])
p.write_text(p.read_text().rstrip()[:-1]+example+extra+'}\n')
r=sp.run(['cargo','+1.83.0','test','--offline','--locked','--','rv_','--nocapture','--test-threads=1'],cwd=p.parents[1],text=True,stderr=sp.STDOUT,stdout=sp.PIPE,env=dict(os.environ,CARGO_TARGET_DIR=str(Path('target-old').resolve())))
Path('old.txt').write_text(r.stdout)
print(r.returncode,[l[:160] for l in r.stdout.splitlines() if 'test result:' in l or 'error[' in l or 'CHECK taken=true gap=true same=true' in l])
r.check_returncode()
def rows(s):
    return sorted(re.findall('(?:LATE|GAP|LOST) .*',s))
left,right=rows(r.stdout),rows(Path('pc3.txt').read_text())
print('n=',len(left),len(right),'equal',len(set(left)&set(right)),'baseline_matches',left==rows((b/'phan-chung-r3-nen.txt').read_text()))
print('delta from baseline',*sorted(set(right)-set(left)),sep='\n')
