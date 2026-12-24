import sys,json,os,re,signal,socket,statistics as S,subprocess,tempfile,threading,time,http.client
from pathlib import Path
B='/tmp/claude-0/s/652141465725/scratchpad'; BIN={'nen':B+'/rel/a/dkmt-hostd','truoc':B+'/rel/b/dkmt-hostd','moi':B+'/rel/c/dkmt-hostd'}
JS=re.search(r'const SCRIPT: &str = r#"(.*?)"#;',open(B+'/master-r3/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs').read(),re.S).group(1)
class Nha:
    def __init__(s,k):
        s.h=BIN[k]; s.d=Path(tempfile.mkdtemp(dir=B+'/dua')); (s.d/'dc.js').write_text(JS); s.st=s.d/'s.json'
        s.env={'HOME':str(s.d),'PATH':os.environ['PATH'],'DKMT_DISABLE_CLOUD_CREDS':'1'}
    def host(s,*a):
        o=open(s.d/f'o{threading.get_ident()}','w+'); t=time.monotonic(); r=subprocess.run([s.h,'host',*a,'--state-path',str(s.st)],env=s.env,stdin=subprocess.DEVNULL,stdout=o,stderr=o,timeout=140); g=time.monotonic()-t; o.seek(0); return r.returncode,g*1000,o.read()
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
P=24000
from concurrent.futures import ThreadPoolExecutor as X
def mot(a):
    k,P=a; n=Nha(k); kq=[]; T=[threading.Thread(target=lambda p=p:kq.append((p,)+n.start(p))) for p in (P,P+1)]; [x.start() for x in T]; [x.join() for x in T]; time.sleep(.3)
    d=json.loads(n.st.read_text()); live=n.song(); r=(k,sorted(x[1] for x in kq),any(p!=d['mcpPid'] for p in live),d['mcpPid'] not in live,len(live),round(max(x[2] for x in kq)/1000,1)); e=[x[3].strip()[-200:] for x in kq if x[1]]; n.dep(); return r,e
V=int(sys.argv[1]); KS=list(BIN)
with X(8) as ex: K=list(ex.map(mot,[(k,P+10*i+2*j) for i in range(V) for j,k in enumerate(KS)]))
from collections import Counter
for k in KS:
    q=[(r,e) for r,e in K if r[0]==k]
    print(k,'| mo coi',sum(r[2] for r,e in q),f'/{V} | PID tren dia sai',sum(r[3] for r,e in q),'| 0 host',sum(r[4]==0 for r,e in q),'| rc',Counter(tuple(r[1]) for r,e in q),'| giay',sorted(r[5] for r,e in q))
    print('   loi',Counter(re.sub(r'\d{3,}','N',x)[-150:] for r,e in q for x in e))
