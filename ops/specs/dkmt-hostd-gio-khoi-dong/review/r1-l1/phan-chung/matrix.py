import pathlib,sys,subprocess,re,shutil
from pathlib import Path
for d,root in zip(('base','patch'),sys.argv[1:]):
    work=Path('matrix-'+d)
    shutil.copytree(Path(root)/'rust',work,dirs_exist_ok=True)
    p=work/'dkmt-hostd/src/supervisor.rs'
    src=p.read_text()
    # Same simulated PID mapping for original reads and calls to Fake.running; old master doesn't read times.
    if d=='patch':
        mark='fn process_start(pid: u32) -> String {\n    let read = |path:'
        assert src.count(mark)==1
        src=src.replace(mark,'''fn process_start(pid: u32) -> String {
    if pid==60001 || pid==60002 || pid==777 { return RV_CLOCK.with(|k|k.get()).into(); }
    let read = |path:''')
    pos=src.index('#[cfg(test)]\nmod tests')
    src=src[:pos]+'''thread_local!(static RV_CLOCK: std::cell::Cell<&'static str> = const { std::cell::Cell::new("") });\n'''+src[pos:]
    p.write_text(src.rstrip()[:-1]+Path('matrix.rs').read_text()+'}\n')
