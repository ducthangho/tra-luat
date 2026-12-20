import os, sys, subprocess as sp, datetime as dt, time, json, hashlib, base64, threading, csv, traceback, shutil, socket, re
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent
os.chdir(P)
sid=P.name
K=P.parent/'KHOA.txt'
H=P.parent/'session_015GtxrYExCsKSeTKZXdryuH'/'wp1748-m3-r7e'
V=H/'venv/Scripts/python.exe'
F=Path(r'C:\Program Files\Python312\python.exe')
B='deda408bd3a2056063ca2eacb62d7a9d11852971'
T='b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32'
O=P/'out'
O.mkdir(exist_ok=True)
os.environ.update(PYTHONUTF8='1',PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1',GIT_TERMINAL_PROMPT='0')
def now(n=0):return dt.datetime.fromtimestamp(time.time()+n,dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def log(**d):
    with (O/'run.jsonl').open('a',encoding='utf8') as f:print(json.dumps(dict(utc=now(),**d),ensure_ascii=False),file=f)
    print(now(),str(d)[:260],flush=True)
def req(ok,msg):
    if not ok:raise RuntimeError(msg)
def group():
    if len(sys.argv)==1:
        import signal
        signal.signal(signal.SIGINT,signal.SIG_IGN)
        sys.exit(sp.call([sys.executable,'-B','-u',sys.argv[0],'group'],stdin=sp.DEVNULL,creationflags=sp.CREATE_NEW_PROCESS_GROUP))
def lock(first=False,release=False):
    with K.open('r+b') as f:
        cur=f.read().decode('utf8')
        req((not cur if first else cur.startswith(sid+'\t')),('lock',cur))
        start=now() if first else cur.split('\t')[1]
        line='' if release else '\t'.join([sid,start,now(6600),'wp1803 g3 F t62 diagnostic only',now()])+'\n'
        f.seek(0);f.write(line.encode());f.truncate();f.flush();os.fsync(f.fileno())
    req(K.read_bytes()==line.encode(),'lock readback')
    log(lock=line)
def record(row):
    for p in [P.parent/'do-luong.csv',O/'measure.csv']:
        with p.open('a',encoding='utf8',newline='') as f:csv.writer(f).writerow(row)
def git(*args):
    r=sp.run(['git',*args],capture_output=True,timeout=360)
    if r.returncode:raise RuntimeError((args,r.returncode,r.stderr.decode('utf8','replace')[-350:]))
    return r.stdout.decode('utf8').strip()

import signal
import collections
D=P/'T'
case="t62_qua_han_ma_khong_giet_het_cay_phai_tra_125"
def verify():
    info=git('-C',D,'show','-s','--format=%H %T %P','HEAD').split()
    req(info==[T,'fc2fd3bab0de79119fa42ccff9d7810acb9b552d','99d94c30a0368866418bd070d96f2932018a6e1b'],info)
    req(git('-C',D,'rev-parse','HEAD~4')==B,'base')
    req(not git('-C',D,'status','--porcelain','-uall'),'dirty')
    log(head=info,base=B,clean=True)
def inner(n):
    sys.path.insert(0,str(D/'.claude/dev'))
    import launcher_test as lt
    initial=lt.San.__exit__
    def capture(self,*exc):
        try:
            files=list((self.d/'runs').glob('*/run.json'))
            if files:
                req(len(files)==1,'ambiguous')
                src=files[0]
                b=src.read_bytes()
                with (O/(n+'.run.json')).open('xb') as f:f.write(b)
                print('saved',len(b),hashlib.sha256(b).hexdigest(),flush=True)
        finally:
            initial(self,*exc)
    lt.San.__exit__=capture
    sys.argv=[str(D/'.claude/dev/launcher_test.py'),'--lap-ca',case,'--lan','1','--nhat-ky',str(O/(n+'.journal'))]
    sys.exit(lt.main())
if len(sys.argv)>1 and sys.argv[1]=='inner':inner(sys.argv[2])
group()
req(socket.gethostname().upper()=='DESKTOP-T9R33P2','hostname')
req(Path(sys.executable).samefile(F),'python')
lock(first=True)
start=time.time()
try:
    if not (D/'.git').exists():
        git('clone','-q','--no-checkout','--no-hardlinks',P.parent/'codex1803g3/T',D)
        for k,v in [('core.abbrev','7'),('core.autocrlf','false'),('core.longpaths','true')]:git('-C',D,'config',k,v)
        git('-C',D,'remote','set-url','origin','https://github.com/ducthangho/tra-luat.git')
        git('-C',D,'checkout','-q','--detach',T)
    verify()
    log(host=socket.gethostname(),pid=os.getpid(),py=sys.executable,version=sys.version,mode='F',preexisting_python=[7596,7664],plan='20 + 20 only if no 125',script=sha(Path(__file__)))
    counts=collections.Counter()
    for i in range(1,41):
        if i==21 and counts[125]:break
        req(time.time()-start<1800 and now()<'2026-12-21T08:40:59Z','time')
        lock()
        n=f'F-{i:02}'
        t=time.time()
        with (O/(n+'.log')).open('xb') as f:
            rc=sp.call([str(F),'-B','-u',str(P/'trace.py'),'inner',n],cwd=D,stdout=f,stderr=sp.STDOUT,stdin=sp.DEVNULL,creationflags=sp.CREATE_NEW_PROCESS_GROUP)
        elapsed=round(time.time()-t,3)
        run=O/(n+'.run.json')
        j=O/(n+'.journal')
        logpath=O/(n+'.log')
        raw=logpath.read_text(encoding='utf8',errors='replace')
        req(run.exists() and j.exists() and j.read_text(encoding='utf8').endswith('# XONG TRON VEN\n') and 'LAP '+case+':' in raw,n)
        d=json.loads(run.read_bytes())
        req(sha(run) in raw,'digest')
        c=d.get('ma_thoat')
        counts[c]+=1
        log(n=n,rc=rc,code=c,reason=d.get('ly_do_dung'),state=d.get('trang_thai'),job=d.get('job_windows'),whole=d.get('giet_tron_ven'),tree_dead=d.get('log_bam_cay_da_chet'),pid=d.get('pid'),duration=elapsed,run_sha256=sha(run),stdout_sha256=sha(logpath),journal_sha256=sha(j))
        record([now(),sid,'wp1803',T,'trace-'+n,int(rc==0),1,case if rc else '',elapsed,'trace.py','','',f'diagnostic F rc={rc} launcher={c}'])
    verify()
    log(done=True,counts=dict(counts))
except BaseException:
    record([now(),sid,'wp1803',T,'trace-F',0,1,'interrupted',round(time.time()-start,2),'trace.py','','','interrupted'])
    raise
finally:lock(release=True)
