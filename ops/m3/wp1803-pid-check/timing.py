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
        line='' if release else '\t'.join([sid,start,now(6600),'wp1803 PID confirmation only',now()])+'\n'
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
D=P.parent/'wp1803-ab40-F/T'
case="t62_qua_han_ma_khong_giet_het_cay_phai_tra_125"
def verify():
    info=git('-C',D,'show','-s','--format=%H %T %P','HEAD').split()
    req(info==[T,'fc2fd3bab0de79119fa42ccff9d7810acb9b552d','99d94c30a0368866418bd070d96f2932018a6e1b'],info)
    req(git('-C',D,'rev-parse','HEAD~4')==B,'base')
    req(not git('-C',D,'status','--porcelain','-uall'),'dirty')
    for filename,expected in [('launcher.py','a53a905ecb0fc5ff8c7071211dde4cd057808ddf05938bafbd80032a5e1f9c6f'),('launcher_test.py','bfd4ec48ed2a06a4b081c6c4b8751756afa20b4e2210ab6f6e43b836f88b6640')]:
        req(sha(D/'.claude/dev'/filename)==expected,filename)
    log(head=info,base=B,clean=True)

# External controlled process tree. The middle child waits for a signal only
# in the scheduled cases. The masked case feeds an unknown key for the live middle PID only.
if len(sys.argv)==3:
    role,s=sys.argv[1],Path(sys.argv[2])
    def mark(key):
        (s/key).write_text(str(os.getpid()),encoding='ascii')
    if role=='root':
        mark('root')
        q=sp.Popen([sys.executable,'-B',__file__,'middle',str(s)])
        q.wait(timeout=30)
        del q
        mark('reaped')
        time.sleep(45)
    elif role=='middle':
        mark('middle')
        sp.Popen([sys.executable,'-B',__file__,'child',str(s)])
        until=time.monotonic()+20
        while not (s/'release').exists() and time.monotonic()<until:time.sleep(.005)
    elif role=='child':
        mark('child')
        time.sleep(45)
    else:raise ValueError(role)
    sys.exit(0)
group()
req(socket.gethostname().upper()=='DESKTOP-T9R33P2','host')
req(Path(sys.executable).samefile(F),'system Python')
def experiment(mode,n,lt):
    t=time.monotonic()
    m=lt._tai_launcher_thu()
    with lt.San() as s:
        repo=lt.tao_repo(s)
        rr=s/'runs'
        def waituntil(fn):
            end=time.monotonic()+8
            while not fn():
                req(time.monotonic()<end,'timeout')
                time.sleep(.01)
        real=m._cac_pid_cha_windows
        realkey=m._khoa_danh_tinh
        data={'mode':mode,'id':n,'keys':[]}
        def key(q,*a,**kw):
            k=realkey(q,*a,**kw)
            if q==data.get('middle') and not a and not kw:
                again=real()
                state=m._song_windows(q,None)
                data.update(first_key=k,second_census_present=None if again is None else q in again,second_census_parent=None if again is None else again.get(q),live=state)
                if mode=='masked':
                    req(k is not None and state is True,'control must be alive')
                    k=None
            data['keys'].append([q,k])
            return k
        def census():
            def ready():
                return all((s/x).exists() and (s/x).read_text().isdigit() for x in ['root','middle','child'])
            waituntil(ready)
            r,i,c=[int((s/x).read_text()) for x in ['root','middle','child']]
            data.update(root=r,middle=i,child=c)
            def release():
                (s/'release').touch()
                waituntil(lambda:(s/'reaped').exists() and i not in real() and realkey(i) is None)
                data['middle_gone']=True
            if mode=='before':release()
            table=real()
            data.update(in_snapshot=i in table,child_parent=table.get(c),root_of_middle=table.get(i))
            if mode=='between':release()
            return table
        m._cac_pid_cha_windows=census
        m._khoa_danh_tinh=key
        cmd=['run','--workspace',str(repo),'--run-root',str(rr),'--deadline-utc',lt.mai_sau(3),'--',str(F),'-B',__file__,'root',str(s)]
        a=m.build_parser().parse_args(cmd)
        a.lenh=a.lenh[1:]
        rc=m.lenh_run(a)
        path,=rr.glob('*/run.json')
        dest=O/(n+'.run.json')
        dest.write_bytes(path.read_bytes())
        d=json.loads(dest.read_bytes())
        time.sleep(.5)
        data.update(rc=rc,reason=d['ly_do_dung'],job=d['job_windows'],whole=d['giet_tron_ven'],dead_later=d['log_bam_cay_da_chet'],run_sha256=sha(dest),child_alive=lt._r1803_song_windows(data['child']),seconds=round(time.monotonic()-t,3))
        log(**data)
        record([now(),sid,'wp1803',T,n,int(rc==124),1,case if rc!=124 else '',data['seconds'],'timing.py','','','controlled timing '+mode+' rc='+str(rc)])
        req(data['job'] and rc==d['ma_thoat'] and d['pid']==data['root'] and data['child_parent']==data['middle'] and not data['child_alive'],'invalid fixture')
        req(data['in_snapshot']==(mode!='before'),'unexpected schedule')
        if mode in ('between','masked','held'):
            req(data['second_census_present'] == (mode!='between'),'census result')
            req(data['live'] is (mode!='between'),'live probe')
        return rc
lock(first=True)
try:
    verify()
    sys.path.insert(0,str(D/'.claude/dev'))
    import launcher_test as lt
    log(host=socket.gethostname(),python=sys.executable,script=sha(Path(__file__)),plan='3 rounds of between/masked/held, controlled, not acceptance')
    for i in range(3):
        order=['between','masked','held']
        for mode in order[i:]+order[:i]:
            lock()
            experiment(mode,str(i+1)+'-'+mode,lt)
    verify()
    log(done=True)
finally:lock(release=True)

