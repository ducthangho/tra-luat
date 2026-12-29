import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVIEWED = Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho')
CANDIDATE = ROOT/'candidate'
checks = [
    (REVIEWED, ['git', '-c', 'core.fsmonitor=false', '--no-optional-locks', 'status', '--porcelain=v1', '-b']),
    (REVIEWED, ['git', 'rev-parse', 'HEAD', 'HEAD^{tree}']),
    (REVIEWED, ['git', 'merge-base', '--is-ancestor', '34fca4768309815e2b3aa69377334d342ab1bbc9', 'HEAD']),
    (CANDIDATE, ['git', 'diff', '--check']),
    (CANDIDATE, [sys.executable, '-B', '-m', 'ruff', 'check', '--no-cache', '--select', 'F', 'ops/don_rac.py', 'ops/don_rac_test.py']),
    (CANDIDATE, [sys.executable, '-B', '.claude/dev/packet_loop.py', 'doctrine-scan', '--root', '.']),
    (CANDIDATE, [sys.executable, '-B', '.claude/dev/packet_loop.py', 'adr-song', '--root', '.']),
]
for cwd, cmd in checks:
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    print(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                      'cwd':str(cwd), 'command':cmd, 'rc':r.returncode, 'stdout':r.stdout, 'stderr':r.stderr}, ensure_ascii=False), flush=True)
p = REVIEWED/'ops/specs/DON-RAC-NEO-TAG-TREE-r1.md'
print(json.dumps({'spec_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}), flush=True)
