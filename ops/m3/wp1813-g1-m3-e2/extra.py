from finalsetup import *
group()
import finalsetup as state
O=state.O=BIG/'e2pair'
O.mkdir(exist_ok=True)
req(not (O/'run.jsonl').exists(),'pair already started')
scratch=BIG/'temp-e2pair'
scratch.mkdir(exist_ok=True)
os.environ.update(TEMP=str(scratch), TMP=str(scratch), TMPDIR=str(scratch))
req(socket.gethostname().upper()=='DESKTOP-T9R33P2' and Path(sys.executable).samefile(F),'identity')
stop=threading.Event()
lost=threading.Event()
import ctypes
class Memory(ctypes.Structure):
    _fields_=[('size',ctypes.c_uint32),('load',ctypes.c_uint32)]+[(n,ctypes.c_uint64) for n in ('physical','available','limit','commit_free','virtual','virtual_free','extended')]
kernel=ctypes.WinDLL('kernel32',use_last_error=True)
kernel.GlobalMemoryStatusEx.argtypes=[ctypes.POINTER(Memory)]
kernel.GlobalMemoryStatusEx.restype=ctypes.c_int
phase='preflight'
def sample():
    mem=Memory()
    mem.size=ctypes.sizeof(mem)
    if not kernel.GlobalMemoryStatusEx(ctypes.byref(mem)): raise ctypes.WinError(ctypes.get_last_error())
    d=dict(utc=now(),phase=phase,ram_free=mem.available,commit_free=mem.commit_free,ram_total=mem.physical,commit_limit=mem.limit,c_free=shutil.disk_usage('C:/').free,f_free=shutil.disk_usage('F:/').free)
    with (O/'resources.jsonl').open('a',encoding='utf8') as f: print(json.dumps(d),file=f)
    return d
def ready():
    for i in range(3):
        d=sample()
        print(d,flush=True)
        if any(d[k]<mb*1024**2 for k,mb in dict(ram_free=768,commit_free=2048,c_free=64,f_free=5120).items()):return False
        if i!=2:time.sleep(5)
    return True
def heartbeat():
    due=time.monotonic()+240
    while not stop.wait(5):
        try:
            sample()
            if time.monotonic()>=due:
                lock()
                due=time.monotonic()+240
        except Exception:
            lost.set();traceback.print_exc();return
def guard():
    req(not lost.is_set() and K.read_bytes().startswith((sid+'\t').encode()),'lost lock')
cases=['r1252_trang_thai_khac_khong_bi_de','t62_qua_han_ma_khong_giet_het_cay_phai_tra_125','r927_lenh_run_ghi_effort_va_sandbox_vao_run_json']
skip='phan sandbox can /proc cua Linux (effort va KHONG_DO_DUOC ngoai Linux da do o tren)'
cases.extend(['r1803_windows_khong_tra_124_khi_con_hau_due','r1803_pid_da_thoat_con_handle','r1803_job_loi_va_me_da_thoat'])
def run(name,k,mode,case='',mut=None):
    guard()
    root=BIG/k if not mut else BIG/mut
    script=root/'.claude/dev/launcher_test.py'
    j=O/(name+'.journal')
    cmd=[str(V if mode=='H' else F),'-B','-u']
    if case:
        cmd+=['-c',(P/'capture.txt').read_text(encoding='utf8'),str(O/name),str(script.parent)]
    else:cmd+=[str(script)]
    if case:cmd+=['--lap-ca',case,'--lan','1']
    cmd+=['--nhat-ky',str(j)]
    log(begin=name,cmd=cmd,mode=mode,root=str(root))
    start=time.time()
    f=O/(name+'.log')
    with f.open('xb') as out, (O/(name+'.err')).open('xb') as err:
        rc=sp.call(cmd,env=env[mode],cwd=root,stdout=out,stderr=err,stdin=sp.DEVNULL,creationflags=sp.CREATE_NEW_PROCESS_GROUP)
    dur=round(time.time()-start,2)
    raw=f.read_text(encoding='utf8',errors='replace')
    journal=j.read_text(encoding='utf8',errors='replace') if j.exists() else ''
    rows=re.findall(r'^<<< ra +\d+ (\w+) -> (.*)$',journal,re.M)
    total=1 if case else int(re.search('tong so ca=(\\d+)',journal)[1]) if journal else -1
    complete=journal.endswith('# XONG TRON VEN\n') and len(rows)==len(dict(rows))==total and (not case or rows[0][0]==case)
    bad=[c for c,v in rows if v.startswith(('HONG:','LOI:'))]
    passed=sum(v=='qua' for c,v in rows)
    skipped=sum(v.startswith('BO QUA:') for c,v in rows)
    signal=bool(case and ("'"+case+"': 'TinHieuChotCa'") in raw)
    detail=dict(end=name,mode=mode,rc=rc,seconds=dur,complete=complete,passed=passed,skipped=skipped,failed=bad,total=total,signature=signal,skip_exact=('  BO QUA '+cases[2]+': '+skip) in raw.splitlines(),log_sha256=sha(f),journal_sha256=sha(j) if j.exists() else None)
    detail['runs']={x.name:sha(x) for x in O.glob(name+'.*.run.json')}
    detail['stderr_sha256']=sha(O/(name+'.err'))
    log(**detail)
    record([now(),sid,'wp1813',B if k=='B' else T,name,passed,total,'|'.join(bad),dur,'extra.py','','',f'{mode} rc={rc} skip={skipped} complete={complete}'])
    guard()
    return detail
def measure():
    global env,phase
    checkh()
    env={'F':dict(os.environ)}
    log(reason='E2 7909513754, one complete B then T. Old evidence preserved.',source=sha(Path(__file__)),pid=os.getpid(),host=socket.gethostname(),load=O.joinpath('load.txt').read_text(encoding='utf8'),python=sys.version)
    log(pair='M3',sequence=['B','T'],suite='launcher_test',mode='F')
    for k in 'BT':
        git('-C',BIG/k,'checkout','-q','--detach',B if k=='B' else T)
        verify(k)
        phase=k
        sample()
        run('full-'+k,k,'F')
        sample()
        verify(k)
    phase='done'
    sample()
    log(done=True)
req(sha(P/'finalsetup.py')=='128405a57868500d5a0a36ecb2bd6fbd1a220ab674d84cb2dba5873e2013465f','helper')
req(not K.read_bytes(),'busy')
for name,oid in [('B',B),('T',T)]:
    req(git('-C',BIG/name,'rev-parse','HEAD')==oid and not git('-C',BIG/name,'status','--porcelain'),'dirty or stale '+name)
checkh()
req(ready(),'insufficient capacity before start')
lock(first=True)
thread=threading.Thread(target=heartbeat,daemon=True)
thread.start()
try:measure()
except BaseException:
    traceback.print_exc()
    record([now(),sid,'wp1813',T,'interrupted',0,1,'interrupted',0,'extra.py','','','see measure.err'])
    raise
finally:
    stop.set();thread.join()
    lock(release=True)

