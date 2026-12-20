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
    req(info[:2]==([B,'b3a0343fb3f65fcf9459c148ef1145946faf55ae'] if k=='B' else [T,'fc2fd3bab0de79119fa42ccff9d7810acb9b552d']) and (k=='B' or info[2:]==['99d94c30a0368866418bd070d96f2932018a6e1b']),info)
    req(not git('-C',p,'status','--porcelain'),'dirty '+k)
    log(key=k,identity=info,clean=True)
