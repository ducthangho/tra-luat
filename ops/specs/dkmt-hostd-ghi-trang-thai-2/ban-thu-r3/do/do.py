import sys,json,os,re,signal,socket,statistics as S,subprocess,tempfile,threading,time,http.client
from pathlib import Path
B='/tmp/claude-0/s/652141465725/scratchpad'; BIN={'1883':B+'/tgtss-a/release/dkmt-hostd','1874':B+'/tgtss-b/release/dkmt-hostd'}
JS=re.search(r'const SCRIPT: &str = r#"(.*?)"#;',open(B+'/nen_v/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs').read(),re.S).group(1)
class Nha:
    def __init__(s,k):
        s.h=BIN[k]; s.d=Path(tempfile.mkdtemp(dir=B+'/ss')); (s.d/'dc.js').write_text(JS); s.st=s.d/'s.json'
        s.env={'HOME':str(s.d),'PATH':os.environ['PATH'],'DKMT_DISABLE_CLOUD_CREDS':'1'}
    def host(s,*a):
        o=open(s.d/f'o{threading.get_ident()}','w+'); t=time.monotonic(); r=subprocess.run([s.h,'host',*a,'--state-path',str(s.st)],env=s.env,stdin=subprocess.DEVNULL,stdout=o,stderr=o,timeout=100); g=time.monotonic()-t; o.seek(0); return r.returncode,g*1000,o.read()
    def start(s,p): return s.host('start','--transport-mode','direct','--public-url','https://x.example','--port',str(p),'--dc-entry',str(s.d/'dc.js'))
    def song(s):
        out=[]
        for p in Path('/proc').iterdir():
            if p.name.isdigit():
                try: c=(p/'cmdline').read_bytes().decode()
                except OSError: continue
                if 'supervise' in c and str(s.st) in c: out.append(int(p.name))
        return out
    def dep(s):
        for p in s.song(): os.kill(p,signal.SIGKILL)
def goi(c,sec,i): c.request('POST','/mcp',json.dumps({'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'echo','arguments':{'text':'x'*200}}}),{'Content-Type':'application/json','X-DKMT-Secret':sec}); r=c.getresponse(); b=r.read(); assert r.status==200,b
R={k:{} for k in BIN}
def th(k,n,v): R[k].setdefault(n,[]).append(v)
P=21000
for vong in range(6):
    for k in (list(BIN) if vong%2 else list(BIN)[::-1]):
        P+=1; n=Nha(k)
        a=n.start(P); assert a[0]==0,a; th(k,'start moi',a[1])
        a=n.start(P); assert a[0]==0,a; th(k,'start khi host dang chay',a[1])
        th(k,'status',n.host('status')[1])
        sec=json.loads(n.st.read_text())['localSecret']; c=http.client.HTTPConnection('127.0.0.1',P)
        for i in range(400):
            t=time.monotonic(); goi(c,sec,i); th(k,'lenh',1000*(time.monotonic()-t))
        c.close()
        def w():
            x=http.client.HTTPConnection('127.0.0.1',P)
            for i in range(150): goi(x,sec,i)
        T=[threading.Thread(target=w) for _ in range(8)]; t=time.monotonic(); [x.start() for x in T]; [x.join() for x in T]; th(k,'lenh/giay, 8 khach',1200/(time.monotonic()-t))
        rss=[int(re.search(r'VmRSS:\s+(\d+)',open(f'/proc/{p}/status').read())[1])/1024 for p in n.song()]; th(k,'RSS MB',sum(rss))
        a=n.host('stop'); assert a[0]==0,a; th(k,'stop',a[1]); n.dep()
for n in R['1883']:
    print(f'{n:28}',*[f"{k}: trung vi {S.median(R[k][n]):.2f} p95 {sorted(R[k][n])[int(.95*(len(R[k][n])-1))]:.2f} |" for k in BIN],flush=True)
for k in BIN:
    n=Nha(k); P+=1; n.start(P); s0=json.loads(n.st.read_text())['localSecret']; n.host('stop'); n.st.write_text('{"localSecret": "ab'); a=n.start(P)
    try: s1=json.loads(n.st.read_text())['localSecret']
    except Exception: s1=None
    print(k,'tep hong -> start rc',a[0],'; ma bi mat bi thay' if s1 not in (None,s0) else '; tep giu nguyen'); n.dep()
for k in BIN:
    mo=0; saiso=0
    for v in range(8):
        n=Nha(k); P+=2; kq=[]; T=[threading.Thread(target=lambda p=p:kq.append(n.start(p)[0])) for p in (P,P+1)]; [x.start() for x in T]; [x.join() for x in T]; time.sleep(.3)
        d=json.loads(n.st.read_text()); live=n.song(); mo+=any(p!=d['mcpPid'] for p in live); saiso+=d['mcpPid'] not in live; n.dep()
    print(k,f'2 lenh start cung luc, 8 vong: con host khong ai theo doi {mo}/8; tep ghi PID khong dung {saiso}/8',flush=True)
