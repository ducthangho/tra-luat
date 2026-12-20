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
T='6741589c0d9b28518819867409890105a2a7c2e6'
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
        line='' if release else '\t'.join([sid,start,now(6600),'wp1803 g3 Windows',now()])+'\n'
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
def verify(k):
    p=P/k
    info=git('-C',p,'show','-s','--format=%H %T %P','HEAD').split()
    req(info[:2]==([B,'b3a0343fb3f65fcf9459c148ef1145946faf55ae'] if k=='B' else [T,'10381dac0aaff303b0d03aaa654c63b008b6ce89']) and (k=='B' or info[2:]==['ef610814824aa5e574755b7fe6b3eeb2964da6fb']),info)
    req(not git('-C',p,'status','--porcelain'),'dirty '+k)
    log(key=k,identity=info,clean=True)
def prepare():
    req(socket.gethostname().upper()=='DESKTOP-T9R33P2','host')
    req(V.exists() and F.exists(),'python')
    h=H/'harness'
    req(sha(h/'MANIFEST.sha256')=='ad428641867e4125a38925782348177a9687afe24f718bf110aa80b554395980','manifest')
    for l in (h/'MANIFEST.sha256').read_text().splitlines():
        a,b=l.split('  ',1);req(sha(h/b)==a,b)
    Path('T.bundle').write_bytes(base64.b64decode(Path('T.b64').read_bytes()))
    req(sha(Path('T.bundle'))=='f69eb89de4e252d436c8a2331e4f2508da09b8e3e9e560a1e5ffd48f6808fd68','bundle')
    log(host=socket.gethostname(),harness=sha(h/'MANIFEST.sha256'),bundle=sha(Path('T.bundle')),python=sys.version)
    if not Path('B/.git').exists():
        for n in range(2):
            try:
                git('clone','-q','--no-checkout','--single-branch','-b','master','--depth=5','https://github.com/ducthangho/tra-luat.git','B');break
            except Exception as ex:
                log(error=str(ex))
                if n:raise
    for name,val in [('core.abbrev','7'),('core.autocrlf','false'),('core.longpaths','true')]:git('-C','B','config',name,val)
    git('-C','B','checkout','-q','--detach',B)
    git('-C','B','bundle','verify',P/'T.bundle')
    git('-C','B','fetch','-q',P/'T.bundle','refs/heads/agent/wp1803-r3-g3-codex')
    if not Path('T').exists():git('-C','B','worktree','add','-q','--detach',P/'T',T)
    verify('B');verify('T')
    req(git('-C','B','rev-parse',T+'~2')==B,'B/T ancestry')
if __name__=='__main__':
    group()
    lock(first=True)
    try:prepare()
    except BaseException:
        traceback.print_exc()
        record([now(),sid,'wp1803',B,'setup',0,1,'setup',0,'codex','','','interrupted'])
        lock(release=True);raise
    lock(release=True)
