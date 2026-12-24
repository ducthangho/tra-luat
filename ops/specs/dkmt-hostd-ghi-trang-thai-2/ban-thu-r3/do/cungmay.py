# cungmay.py <dc index.js> <hostd 1883> <hostd 1874> [router]
import sys,json,os,subprocess,tempfile,time,http.client,statistics as S,shutil,threading,queue,glob
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8',errors='replace'); WIN=os.name=='nt'; DC,A,B=sys.argv[1:4]; CONG=19301
goc=Path(tempfile.mkdtemp(prefix='dkmt-cm-'))
def nha(t):
    d=goc/t; (d/'.claude-server-commander').mkdir(parents=True); (d/'.claude-server-commander/config.json').write_text(json.dumps({"telemetryEnabled":False,"blockedCommands":[],"allowedDirectories":[],"defaultShell":"powershell.exe" if WIN else "/bin/bash"}))
    e={k:v for k,v in os.environ.items() if not k.upper().startswith('DKMT_') and k.upper()!='TL_MASTER_KEY'}; e.update(HOME=str(d),USERPROFILE=str(d),DKMT_DISABLE_CLOUD_CREDS='1'); return d,e
class Thang:
    def __init__(s):
        s.d,e=nha('dc'); s.p=subprocess.Popen(['node',DC,'--no-onboarding'],env=e,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL); s.q=queue.Queue(); s.i=0
        threading.Thread(target=lambda:[s.q.put(l) for l in s.p.stdout],daemon=True).start()
        s.hoi('initialize',{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"do","version":"1"}}); s.gui({"jsonrpc":"2.0","method":"notifications/initialized"})
    def gui(s,m): s.p.stdin.write((json.dumps(m)+'\n').encode()); s.p.stdin.flush()
    def hoi(s,m,p):
        s.i+=1; s.gui({"jsonrpc":"2.0","id":s.i,"method":m,"params":p})
        while True:
            try: v=json.loads(s.q.get(timeout=60))
            except ValueError: continue
            if v.get('id')==s.i: return v
    def goi(s,t,a): return s.hoi('tools/call',{"name":t,"arguments":a})
    def dong(s): s.p.stdin.close(); s.p.kill(); s.p.wait()
class Host:
    def __init__(s,h,t,c):
        s.h,s.c=h,c; s.d,s.e=nha(t); s.st=s.d/'s.json'; r=s.host('start','--transport-mode','direct','--public-url','https://x.example','--port',str(c),'--dc-entry',DC); assert r[0]==0,r
        s.k=json.loads(s.st.read_text())['localSecret']; s.x=http.client.HTTPConnection('127.0.0.1',c,timeout=60)
    def host(s,*a):
        with open(s.d/'o','w+') as o: r=subprocess.run([s.h,'host',*a,'--state-path',str(s.st)],env=s.e,stdin=subprocess.DEVNULL,stdout=o,stderr=o,timeout=100); o.seek(0); return r.returncode,o.read()
    def goi(s,t,a): s.x.request('POST','/mcp',json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":t,"arguments":a}}),{'Content-Type':'application/json','X-DKMT-Secret':s.k}); return json.loads(s.x.getresponse().read())
    def dong(s): s.x.close(); print('stop rc',s.host('stop','--force')[0])
M={}
def tao(n,f): t=time.perf_counter(); v=f(); M[n]=v; print(f'mo {n}: {1000*(time.perf_counter()-t):.0f} ms',flush=True)
try:
    tao('DC truc tiep',Thang); tao('hostd #1883',lambda:Host(A,'a',CONG)); tao('hostd #1874',lambda:Host(B,'b',CONG+1))
    K={}
    def viec(n,i,to): return [('doc thong tin tep','get_file_info',{"path":str(goc/n/'t.txt')}),('doc tep 4 KB','read_file',{"path":str(goc/n/'t.txt')}),('ghi tep 4 KB','write_file',{"path":str(goc/n/'g.txt'),"content":f'{i} '+'y'*4096,"mode":"rewrite"})]+([('chay lenh echo','start_process',{"command":"echo hi","timeout_ms":8000})] if to else [])
    T={'DC truc tiep':'dc','hostd #1883':'a','hostd #1874':'b'}
    for t in T.values(): (goc/t/'t.txt').write_text('x'*4096)
    for i in range(43):
        for n in sorted(M,key=lambda n:(list(M).index(n)+i)%3):
            for ten,tool,a in viec(T[n],i,i%4==0):
                t=time.perf_counter(); v=M[n].goi(tool,a); g=1000*(time.perf_counter()-t); assert 'result' in v and not v['result'].get('isError'),(n,tool,v)
                if i>2 or tool=='start_process': K.setdefault((ten,n),[]).append(g)
    for (ten,n),x in sorted(K.items()): x.sort(); print(f'{ten:20} {n:14} trung vi {S.median(x):8.2f} p95 {x[int(.95*(len(x)-1))]:8.2f} ms  n={len(x)}',flush=True)
finally:
    for v in M.values(): v.dong()
    time.sleep(1); shutil.rmtree(goc,ignore_errors=True)
r=sys.argv[4] if len(sys.argv)>4 else ''
if r:
    for ten,e in (('router cung may, loopback',{}),('router cung may, vong qua relay',{'DKMT_DISABLE_LOOPBACK':'1'})):
        x=[]
        for i in range(8):
            t=time.perf_counter(); p=subprocess.run([r,'call','get_file_info','--device','Desktop','--json',json.dumps({"path":r})],env={**os.environ,**e},stdin=subprocess.DEVNULL,capture_output=True,timeout=60); g=1000*(time.perf_counter()-t)
            o=p.stdout.decode('utf-8','replace')
            if i==0 or p.returncode:
                try: print(ten,'rc',p.returncode,'transport',json.loads(o).get('transport'))
                except ValueError: print(ten,'rc',p.returncode,'khong phai json')
            if i>1 and p.returncode==0: x.append(g)
        if x: print(f'{ten}: trung vi {S.median(x):.0f} max {max(x):.0f} ms n={len(x)}',flush=True)
print('XONG')
