# phan-chung.py <rust/ da ap ban thu> <thu muc nhap moi> <tep .rs phan chung...>: chay ca rv_ cua reviewer, bo gio cho Fake
# Tep guard-extra.rs can bien SLEEP_DEV: duong dan mot ban sao cua /bin/sleep mang ten devtunnel
import shutil,sys,subprocess
from pathlib import Path
w=Path(sys.argv[2]); shutil.copytree(sys.argv[1],w,dirs_exist_ok=True,ignore=shutil.ignore_patterns('target')); p=w/'dkmt-hostd/src/supervisor.rs'; s=p.read_text()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
r('fn process_start(pid: u32) -> String {\n    let read = |path:','fn process_start(pid: u32) -> String {\n    if [60001, 60002, 777].contains(&pid) { return RV_CLOCK.with(|k| k.get()).into(); }\n    let read = |path:')
r('#[cfg(test)]\nmod tests {','thread_local!(static RV_CLOCK: std::cell::Cell<&\'static str> = const { std::cell::Cell::new("") });\n#[cfg(test)]\nmod tests {')
r('.get(&pid).cloned().unwrap_or_default();','.get(&pid).cloned().unwrap_or_else(|| process_start(pid));')
p.write_text(s.rstrip()[:-1]+''.join(Path(x).read_text() for x in sys.argv[3:])+'}\n')
o=subprocess.run(['cargo','+1.83.0','test','--offline','--','rv_','--nocapture','--test-threads=1'],cwd=w/'dkmt-hostd',capture_output=True,text=True)
print('\n'.join(l for l in (o.stdout+o.stderr).splitlines() if l.startswith(('RV','RACE','OWN','CLAIM','LATE','GAP','LOST','FRESH','CHILD','CHECK','MORE','FOLLOW','test ','error','assert',' left',' right','thread')) or 'pid=' in l))
