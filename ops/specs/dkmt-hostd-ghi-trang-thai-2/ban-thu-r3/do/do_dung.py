import json,os,subprocess,sys,time,tempfile,socket,re
from pathlib import Path
S='/tmp/claude-0/s/652141465725/scratchpad'
H=sys.argv[1]
src=open(S+'/master-r3/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs').read()
home=Path(tempfile.mkdtemp(dir=S+'/dcreal')); dc=home/'dc.js'; dc.write_text(re.search(r'const SCRIPT: &str = r#"(.*?)"#;',src,re.S).group(1))
env={'HOME':str(home),'PATH':os.environ['PATH'],'DKMT_DISABLE_CLOUD_CREDS':'1'}; st=home/'s.json'
def host(*a):
    t=time.monotonic(); r=subprocess.run([H,'host',*a,'--state-path',str(st)],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE if 0 else open(home/'o','w'),stderr=subprocess.STDOUT,timeout=100); return r.returncode,time.monotonic()-t
def start(p): return host('start','--transport-mode','direct','--public-url','https://x.example','--port',str(p),'--dc-entry',str(dc))
def conns(kind,p):
    s=[socket.create_connection(('127.0.0.1',p),5) for _ in range(3)]
    for c in s:
        if kind=='ranh': c.sendall(b'GET /health HTTP/1.1\r\nHost: localhost\r\n\r\n'); c.recv(65536)
        if kind=='do': c.sendall(b'POST /mcp HTTP/1.1\r\nHost: loc')
    return s
for kind in ('khong','ranh','do','im'):
    T=[]
    for i in range(3):
        a=start(19201); s=[] if kind=='khong' else conns(kind,19201); time.sleep(.3); b=host('stop'); T.append((a[0],round(a[1],2),b[0],round(b[1],2))); [c.close() for c in s]
    print(kind,T,flush=True)
