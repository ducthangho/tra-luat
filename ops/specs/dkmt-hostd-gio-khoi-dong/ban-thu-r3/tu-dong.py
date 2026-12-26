# tu-dong.py <clone git da ap ban thu, chua commit> <thu muc nhap rong>
import resource; resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))  # dot bien lap vo tan khong duoc an het bo nho
# Dot bien tu dong tren moi dong san xuat moi cua supervisor.rs, tru khoi rieng Windows.
# GIET: co ca do. DICH: khong dich duoc. TREO: ca treo qua 90 giay. SONG: moi ca deu xanh.
import subprocess,re,os,sys,shutil,queue,concurrent.futures as cf
R=sys.argv[1]+'/.agents/skills/dieu-khien-may-tinh/rust'; F=R+'/dkmt-hostd/src/supervisor.rs'
s=open(F).read(); i=s.index('#[cfg(test)]\nmod tests {'); L=s[:i].split('\n'); T=s[i:]
new=set(); n=0
for l in subprocess.run(['git','-C',sys.argv[1],'diff','-U0','--','*supervisor.rs'],capture_output=True,text=True).stdout.splitlines():
    m=re.match(r'@@ .*\+(\d+)',l)
    if m: n=int(m[1]); continue
    if l.startswith('+') and not l.startswith('+++'): new.add(n-1); n+=1
win=False; skip=set()
for k,l in enumerate(L):
    if l.strip()=='#[cfg(windows)]': win=True
    if win: skip.add(k)
    if win and l=='}': win=False
C=[]
def add(k,b):
    if b!=L[k]: C.append((k,b))
for k in sorted(new-skip):
    if k>=len(L): continue
    l=L[k]
    if k>=len(L) or not l.strip() or l.strip().startswith(('//','#[','fn ','struct','const','pub ','}')) : continue
    for a,b in (('==','!='),('!=','=='),(' && ',' || '),(' || ',' && '),('if !','if '),('Ok(true)','Ok(false)'),('Ok(false)','Ok(true)'),('+= 1','+= 2'),('looks == 50','looks == 49'),('looks == 50','looks == 51'),('= 0;','= 1;'),('from_millis(100)','from_millis(99)'),('unwrap_or_default()','unwrap()'),('BRIDGE_IMAGES','TUNNEL_IMAGES'),('TUNNEL_IMAGES','BRIDGE_IMAGES'),('.bridge()','.tunnel()'),('.tunnel()','.bridge()'),('threads > 1','threads > 0'),('threads > 1','threads > 2'),('skip(17)','skip(16)')):
        for m in re.finditer(re.escape(a),l): add(k,l[:m.start()]+b+l[m.end():])
    for m in re.finditer(r'(running|_run|_runs|is_ours|kill|stop_bridge|stop_tracked|wait_for_end|judge)\(',l):
        q=l.rfind(')?')
        if q>0:
            for v in ('.unwrap_or(false)','.unwrap_or(true)','.unwrap_or(())'): add(k,l[:q+1]+v+l[q+2:])
        break
    if l.rstrip().endswith(';'): add(k,'')
C=list(dict.fromkeys(C))
N=4; Q=queue.Queue()
for w in range(N):
    d=f'{sys.argv[2]}/m{w}'; shutil.copytree(R,d,dirs_exist_ok=True); Q.put(d)
def one(c):
    k,b=c; d=Q.get()
    try:
        X=L[:]; X[k]=b
        open(d+'/dkmt-hostd/src/supervisor.rs','w').write('\n'.join(X)+T)
        try: r=subprocess.run(['cargo','+1.83.0','test','--offline','--','supervisor'],cwd=d+'/dkmt-hostd',capture_output=True,text=True,timeout=90)
        except subprocess.TimeoutExpired: return c,'TREO'
        o=r.stdout+r.stderr
        return c,'DICH' if 'could not compile' in o else ('SONG' if r.returncode==0 else 'GIET')
    finally: Q.put(d)
print(len(C),flush=True); D={}
with cf.ThreadPoolExecutor(N) as e:
    for c,k in e.map(one,C):
        D[k]=D.get(k,0)+1
        if k in('SONG','TREO'): print(k,c[0]+1,'|',L[c[0]].strip(),'=>',c[1].strip(),flush=True)
print('XONG',D,flush=True)
