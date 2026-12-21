from finalsetup import *
group()
import finalsetup as state
O=state.O=BIG/'selected'
O.mkdir(exist_ok=True)
req(not (O/'run.jsonl').exists(),'retry exists')
scratch=BIG/'temp-selected'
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
    cmd+=[str(script)]
    if case:cmd+=['--lap-ca',case,'--lan','1']
    cmd+=['--nhat-ky',str(j)]
    log(begin=name,cmd=cmd,mode=mode,root=str(root))
    start=time.time()
    f=O/(name+'.log')
    with f.open('xb') as out, (O/(name+'.err')).open('xb') as err:
        rc=sp.call(cmd,timeout=360,env=env[mode],cwd=root,stdout=out,stderr=err,stdin=sp.DEVNULL,creationflags=sp.CREATE_NEW_PROCESS_GROUP)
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
    record([now(),sid,'wp1813',B if k=='B' else T,name,passed,total,'|'.join(bad),dur,'selected.py','','',f'{mode} rc={rc} skip={skipped} complete={complete}'])
    guard()
    return detail
def measure():
    global env,phase
    checkh()
    env={'F':dict(os.environ)}
    log(reason='Separate diagnostic only. Original M3 T red and two additional skips retained.',source=sha(Path(__file__)),pid=os.getpid(),host=socket.gethostname(),load=O.joinpath('selected-load.txt').read_text(encoding='utf8'),python=sys.version)
    log(diagnostic=True,mode='F')
    verify('T')
    old=P/'retry'/'full-T.journal'
    req(sha(old)=='676a547babdefea17fa3eda37e7b2b675b5bfae6be2eb2474cb19c809d1b97ed','previous journal')
    rows=dict(re.findall(r'^<<< ra +[0-9]+ (\w+) -> (.*)$',old.read_text(encoding='utf8'),re.M))
    req(len(rows)==487,'IDs')
    selected=[c for c,v in rows.items() if v.startswith(('HONG:','LOI:','BO QUA: KHONG DO DUOC: khong dung duoc venv/pip'))]
    req(selected==['r347_dot_bien_bo_duong_lui_310_lam_ca_dich_DO','r348_goi_chi_co_CLI_khong_duoc_bao_dong_gia','r1122_kenh_loi_phai_thuoc_luot_ngoai'],'selection')
    log(selected=selected,prior=sha(old),sha=T)
    for case in reversed(selected):
        phase=case.split('_')[0]
        d=sample()
        req(d['commit_free']>512*2**20 and d['f_free']>5*2**30 and d['c_free']>5*2**30,'resource pressure')
        run('T-'+phase,'T','F',case)
        sample()
    verify('T')
    log(done=True)
lock(first=True)
thread=threading.Thread(target=heartbeat,daemon=True)
thread.start()
try:measure()
except BaseException:
    traceback.print_exc()
    record([now(),sid,'wp1813',T,'interrupted',0,1,'interrupted',0,'selected.py','','','see measure.err'])
    raise
finally:
    stop.set();thread.join()
    lock(release=True)

