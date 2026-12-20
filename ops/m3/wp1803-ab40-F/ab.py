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
        line='' if release else '\t'.join([sid,start,now(6600),'wp1803 Dispatcher F AB40 read-only',now()])+'\n'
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
    for filename,expected in [('launcher.py','a53a905ecb0fc5ff8c7071211dde4cd057808ddf05938bafbd80032a5e1f9c6f'),('launcher_test.py','bfd4ec48ed2a06a4b081c6c4b8751756afa20b4e2210ab6f6e43b836f88b6640')]:
        req(sha(D/'.claude/dev'/filename)==expected,filename)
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
def watch(proc,tmp,dest,prior):
    # Read final record only. Allow concurrent writes and deletion by the fixture.
    import ctypes,msvcrt
    from ctypes import wintypes as w
    api=ctypes.WinDLL('kernel32',use_last_error=True)
    op=api.CreateFileW
    op.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,w.LPVOID,w.DWORD,w.DWORD,w.HANDLE]
    op.restype=w.HANDLE
    base=None
    history=[]
    last=None
    while proc.poll() is None:
        if not base:
            candidates=[q for q in tmp.glob('lt_*') if q not in prior and all((q/f).is_file() for f in ('me.py','giua.py','chau.py'))]
            req(len(candidates)<=1,'ambiguous fixture')
            if not candidates:
                time.sleep(0.04)
                continue
            base=candidates[0]
        for p in base.glob('runs/*/run.json'):
            # Do not open the initial or PID-only versions. Observe only the final, larger record.
            try:
                if p.stat().st_size<1920:continue
            except OSError:continue
            h=op(str(p),0x80000000,7,None,3,128,None)
            if h==w.HANDLE(-1).value:continue
            with os.fdopen(msvcrt.open_osfhandle(h,os.O_RDONLY|os.O_BINARY),'rb') as f:b=f.read()
            try:d=json.loads(b)
            except ValueError:continue
            digest=hashlib.sha256(b).hexdigest()
            if not history or history[-1]!=digest:history.append(digest)
            last=b
            if d.get('ket_thuc_utc') and d.get('ma_thoat') is not None:
                req(d['short_id']==p.parent.name and Path(d['workspace']).parent==p.parents[2],'fixture')
                with dest.open('xb') as f:f.write(b)
                log(observed=dest.name,versions=history,final=digest)
                return digest
        time.sleep(0.025)
    if last:dest.with_suffix('.incomplete').write_bytes(last)
    log(observer_failed=dest.name,versions=history,fixture=str(base))
    return None
def test(n,i,member,order,seq):
    lock()
    import tempfile
    tmp=Path(tempfile.gettempdir())
    prior=set(tmp.glob('lt_*')) if member=='A' else None
    j=O/(n+'.journal')
    out=O/(n+'.log')
    run=O/(n+'.run.json')
    args=[str(F),'-B','-u']
    if member=='A':args+=[str(D/'.claude/dev/launcher_test.py'),'--lap-ca',case,'--lan','1','--nhat-ky',str(j)]
    else:args+=[str(P/'ab.py'),'inner',n]
    log(begin=n,cmd=args,tmp=str(tmp))
    start=time.monotonic()
    with out.open('xb') as f:
        with sp.Popen(args,cwd=D,stdout=f,stderr=sp.STDOUT,stdin=sp.DEVNULL,creationflags=sp.CREATE_NEW_PROCESS_GROUP) as proc:
            original=watch(proc,tmp,run,prior) if member=='A' else None
            rc=proc.wait()
    elapsed=round(time.monotonic()-start,3)
    raw=out.read_text(encoding='utf8',errors='replace')
    req(j.is_file() and j.read_text(encoding='utf8').endswith('# XONG TRON VEN\n') and 'LAP '+case+':' in raw,'invalid test '+n)
    req(run.exists(),'missing run '+n)
    d=json.loads(run.read_bytes())
    req(sha(run)==original if member=='A' else sha(run) in raw,'digest '+n)
    req(d['ket_thuc_utc'] and Path(d['workspace']).parent.parent==tmp,'mismatch '+n)
    c=d['ma_thoat']
    log(n=n,pair=i,group=member,order=order,seq=seq,rc=rc,code=c,reason=d.get('ly_do_dung'),state=d.get('trang_thai'),job=d.get('job_windows'),whole=d.get('giet_tron_ven'),tree_dead=d.get('log_bam_cay_da_chet'),pid=d['pid'],id=d['run_id'],duration=elapsed,run_sha256=sha(run),stdout_sha256=sha(out),journal_sha256=sha(j))
    record([now(),sid,'wp1803',T,'AB40-'+n,int(rc==0),1,case if rc else '',elapsed,'ab.py','','',f'diagnostic F rc={rc} launcher={c} order={order} seq={seq}/80'])
lock(first=True)
start=time.monotonic()
try:
    if not (D/'.git').exists():
        git('clone','-q','--no-checkout','--no-hardlinks',P.parent/'wp1803F-b2578ef0/T',D)
        for k,v in [('core.abbrev','7'),('core.autocrlf','false'),('core.longpaths','true')]:git('-C',D,'config',k,v)
        git('-C',D,'remote','set-url','origin','https://github.com/ducthangho/tra-luat.git')
        git('-C',D,'checkout','-q','--detach',T)
    verify()
    log(host=socket.gethostname(),pid=os.getpid(),py=sys.executable,version=sys.version,mode='F',preexisting_python=[7596,7664],plan='resume pair 06 BA through 40; incomplete original 06 archived separately',script=sha(Path(__file__)),path_sha256=hashlib.sha256(os.environ['PATH'].encode()).hexdigest())
    for i in range(6,41):
        order='AB' if i%2 else 'BA'
        for rank,g in enumerate(order,1):
            req(time.monotonic()-start<3600,'budget')
            test(f'{g}-{i:02}',i,g,order,2*(i-1)+rank)
    verify()
    log(done=True)
except BaseException:
    record([now(),sid,'wp1803',T,'AB40',0,1,'interrupted',round(time.monotonic()-start,2),'ab.py','','','interrupted'])
    raise
finally:lock(release=True)
