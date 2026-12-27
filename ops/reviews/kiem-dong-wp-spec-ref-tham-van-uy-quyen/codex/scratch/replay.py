"""From workspace root: python scratch/replay.py A B Y C M J ..."""
import os,subprocess,sys,json
from pathlib import Path
p=Path("scratch").resolve()
(p/"tmp").mkdir(exist_ok=True)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",TMPDIR=str(p/"tmp"),GIT_OPTIONAL_LOCKS="0",RUFF_CACHE_DIR=str(p/"tmp"/"ruff"))
commands=json.loads((p/"commands.json").read_text())
for k in sys.argv[1:] or commands:
    cmd=commands[k]
    print(k,cmd,flush=True)
    r=subprocess.run(["bash","-o","pipefail","-c",cmd],env=env)
    print(k,"rc",r.returncode,flush=True)
    if r.returncode!=(1 if k=="B" else 0):sys.exit(1)
