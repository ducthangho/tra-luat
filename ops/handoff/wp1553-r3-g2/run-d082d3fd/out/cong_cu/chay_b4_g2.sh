#!/usr/bin/env bash
set -eu
S="$(cd "$(dirname "$0")/../.." && pwd)"
while ! grep -q '^XONG ' "$S/chap-chon/ket-qua.txt"; do sleep 5; done
mkdir -p "$S/out/gate/chap-chon"
cp "$S/chap-chon/"*.log "$S/chap-chon/"*.rc "$S/chap-chon/ket-qua.txt" "$S/out/gate/chap-chon/"
"$S/venv313/bin/python" -B - "$S" <<'PY'
from pathlib import Path
import sys, json
s=Path(sys.argv[1]); r=s/'chap-chon'
rows=[]
for i in range(1,4):
 for side in ['uv','dc']:
  log=(r/f'{side}-{i}.log').read_text(); rc=(r/f'{side}-{i}.rc').read_text().strip()
  summary=[l for l in log.splitlines() if l.startswith('CA TAP:')]
  rows.append({'side':side,'iteration':i,'rc':rc,'summary':summary})
  if side=='uv': assert rc=='rc=0' and summary==['CA TAP: 96/96'],(side,i,rc,summary)
(s/'out/gate/chap-chon/tong.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print('CHAP_CHON_UNG_VIEN: 3/3 luot, moi luot 96/96',flush=True)
PY
# The two ordinary clones were created solely by this run; logs are retained above.
"$S/venv313/bin/python" -B - "$S" <<'PY'
import shutil,sys
from pathlib import Path
s=Path(sys.argv[1])
for side in ['uv','dc']:
 p=s/'chap-chon'/side
 assert (p/'.git').is_dir()
 shutil.rmtree(p)
PY
bash "$S/out/cong_cu/manh_du.sh" "$S" "$S/out/gate/manh" 2
