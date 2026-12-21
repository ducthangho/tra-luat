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
T='16083133e28994987b0b1c70b96fc0744bfb3700'
BIG=Path('F:/tl-win')/sid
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
        line='' if release else '\t'.join([sid,start,now(6600),'wp1803 g4 Windows',now()])+'\n'
        f.seek(0);f.write(line.encode());f.truncate();f.flush();os.fsync(f.fileno())
    req(K.read_bytes()==line.encode(),'lock readback')
    log(lock=line)
def record(row):
    row[-1]+=' may='+socket.gethostname()
    for p in [P.parent/'do-luong.csv',O/'measure.csv']:
        with p.open('a',encoding='utf8',newline='') as f:csv.writer(f).writerow(row)
def git(*args):
    r=sp.run(['git',*args],capture_output=True,timeout=360)
    if r.returncode:raise RuntimeError((args,r.returncode,r.stderr.decode('utf8','replace')[-350:]))
    return r.stdout.decode('utf8').strip()
def verify(k):
    p=BIG/k
    info=git('-C',p,'show','-s','--format=%H %T %P','HEAD').split()
    req(info[:2]==([B,'b3a0343fb3f65fcf9459c148ef1145946faf55ae'] if k=='B' else [T,'b208204c8e69c15381afd79e4f45196e053491ad']) and (k=='B' or info[2:]==['b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32']),info)
    req(not git('-C',p,'status','--porcelain'),'dirty '+k)
    log(key=k,identity=info,clean=True)

def checkh():
    h=H/'harness'
    req(sha(h/'MANIFEST.sha256')=='ad428641867e4125a38925782348177a9687afe24f718bf110aa80b554395980','manifest')
    for line in (h/'MANIFEST.sha256').read_text().splitlines():
        a,n=line.split('  ',1);req(sha(h/n)==a,n)
    req(V.exists() and F.exists(),'python')
def setup():
    req(socket.gethostname().upper()=='DESKTOP-T9R33P2','host')
    BIG.mkdir(parents=True,exist_ok=True)
    checkh()
    bundle=P/'g4.bundle'
    bundle.write_bytes(base64.b64decode((P/'g4.b64').read_bytes()))
    req(sha(bundle)=='d7d90453d617c6cb6de8cef26c0f8f6dfd5ddc5d8cf2af97f5bf413b0b2fe5d5','bundle')
    for name in ('B','T','R'):
        p=BIG/name
        if not (p/'.git').exists():
            if name=='B':
                for attempt in range(2):
                    try:
                        git('clone','-q','--single-branch','--no-checkout','--depth=10','-b','master','https://github.com/ducthangho/tra-luat.git',p);break
                    except Exception as ex:
                        log(error=str(ex))
                        if attempt:raise
            else:git('clone','-q','--no-checkout','--no-hardlinks',BIG/'B',p)
        for k,v in [('core.abbrev','7'),('core.autocrlf','false'),('core.longpaths','true')]:git('-C',p,'config',k,v)
        git('-C',p,'remote','set-url','origin','https://github.com/ducthangho/tra-luat.git')
        if name!='B':
            git('-C',p,'bundle','verify',bundle)
            git('-C',p,'fetch','-q',bundle,'refs/heads/agent/wp1803-r3-g4-codex')
            req(git('-C',p,'rev-parse','FETCH_HEAD')==T and git('-C',p,'rev-parse',T+'~5')==B,'ancestry')
        git('-C',p,'checkout','-q','--detach',B if name=='B' else T)
        verify(name)
        lock()
    log(verified=sha(bundle),harness=sha(H/'harness/MANIFEST.sha256'),python=sys.version)
if __name__=='__main__':
    group()
    lock(first=True)
    try:setup()
    finally:lock(release=True)
