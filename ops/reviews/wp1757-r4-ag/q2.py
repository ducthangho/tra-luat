"""Q2 wp1757 từ run.json thật + sổ Q5. Không dùng lời thuật."""
import json,glob,hashlib,sys
roots=sys.argv[1:]
runs=[]
for r in roots:
 for f in sorted(glob.glob(r+'/**/run.json',recursive=True)):
  d=json.load(open(f));runs.append(dict(tep=f,sha256=hashlib.sha256(open(f,'rb').read()).hexdigest(),run_id=d['run_id'],ten=d.get('ten'),provider=d.get('provider'),agent=d.get('agent_da_khai'),trang_thai=d['trang_thai'],ma_thoat=d.get('ma_thoat'),bat_dau=d['bat_dau_utc']))
for x in runs:print(json.dumps(x,ensure_ascii=False))
