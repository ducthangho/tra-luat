"""Chạy MỘT lệnh, ghi biên nhận JSON: argv, cwd, rc, UTC đầu/cuối, băm stdout/stderr, băm đầu vào khai."""
import sys,json,hashlib,subprocess as sp,datetime,os
out,cwd,inputs=sys.argv[1],sys.argv[2],[x for x in sys.argv[3].split(',') if x];argv=sys.argv[sys.argv.index('--')+1:]
h=lambda b:hashlib.sha256(b).hexdigest();now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
vao={p:h(open(p,'rb').read()) for p in inputs};t0=now()
p=sp.run(argv,cwd=cwd,capture_output=True);t1=now()
base=out[:-5];open(base+'.stdout','wb').write(p.stdout);open(base+'.stderr','wb').write(p.stderr)
r=dict(argv=argv,cwd=os.path.abspath(cwd),rc=p.returncode,utc_dau=t0,utc_cuoi=t1,dau_vao=vao,stdout_sha256=h(p.stdout),stdout_byte=len(p.stdout),stderr_sha256=h(p.stderr))
b=json.dumps(r,ensure_ascii=False,indent=1).encode();open(out,'wb').write(b);print(out,p.returncode,h(b))
sys.exit(p.returncode)
