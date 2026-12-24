from finalsetup import *
PHA=sys.argv[-1] if sys.argv[-1] in ('a5','a123') else os.environ['PHA']
os.environ['PHA']=PHA
if len(sys.argv)==2 and sys.argv[1]==PHA:sys.argv.pop()
group()
stop=threading.Event()
lost=threading.Event()
def heartbeat():
    while not stop.wait(300):
        try:lock()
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
    record([now(),sid,'wp1813',B if k=='B' else T,name,passed,total,'|'.join(bad),dur,'measure.py','','',f'{mode} rc={rc} skip={skipped} complete={complete}'])
    guard()
    return detail
def measure():
    global env
    checkh();verify('B');verify('T')
    req(socket.gethostname().upper()=='DESKTOP-T9R33P2','host')
    req(not list(O.glob('H-r1252-*.log' if PHA=='a123' else 'full-*.log')),'duplicate sample')
    sys.path.insert(0,str(H/'harness'))
    import runner
    runner.SCR=r'F:\tl-win\w13h'
    cfg=json.loads((H/'harness/config.json').read_bytes())
    tmpF=r'F:\tl-win\w13f'; os.makedirs(tmpF,exist_ok=True)
    env={'F':dict(os.environ,TMP=tmpF,TEMP=tmpF,TMPDIR=tmpF),'H':runner.build_env(cfg,str(O),'windows',py=str(V))}
    log(pid=os.getpid(),cmd=sys.argv,baseline=B,target=T,source=sha(Path(__file__)),preexisting_python=Path('load.txt').read_text(encoding='utf8').strip(),runner=sha(H/'harness/runner.py'),config=sha(H/'harness/config.json'))
    if PHA=='a5':pair()
    else:a123()
    log(done=PHA)
def a123():
    for mode in 'HF':
        for case in cases[:3]:
            for i in range(1,21):
                run(f'{mode}-{case.split("_")[0]}-{i:02}','T',mode,case)
    cases.append('r1813_anh_windows_mat_khoa_va_tai_dung')
    for idx in range(3,7):run('control-'+str(idx),'T','F',cases[idx])
    for m,filename,before,after,idx,modes in [
      ('r1813_bo_ghim','launcher','if _khoa_danh_tinh(pid, handle=h) != khoa:', 'if False:',6,'F'),
      ('r1813_bo_con_moi','launcher','cha in cay and (c not in cay','False and (c not in cay',6,'F'),
      ('r1813_bo_khoa_me','launcher','pid in anh and anh[pid] != khoa','pid in anh and False',6,'F'),
      ('r1803_tin_pid_vang','launcher','and q not in sau and _song_windows(q, None) is False','and q not in sau',5,'F'),
      ('r1803_tin_mot_phep_do','launcher','and q not in sau and _song_windows(q, None) is False','and _song_windows(q, None) is False',5,'F'),
      ('r1803_bo_treo','launcher','CREATE_NEW_PROCESS_GROUP", 0x00000200) | _TAO_TREO','CREATE_NEW_PROCESS_GROUP", 0x00000200)',3,'F'),
      ('effort','launcher_test','so.get("effort_phuc_vu") == ["xhigh"]\n             and so.get("effort_phuc_vu_trang_thai")','so.get("effort_phuc_vu") == ["low"]\n             and so.get("effort_phuc_vu_trang_thai")',2,'HF'),
      ('r1803_bo_gan_job','launcher','    job = _job_windows(p.pid)\n','    job = None\n',1,'HF'),
      ('r1803_go_cfg_venv_windows','launcher_test','    elif (nguon := _cfg_venv_windows(goc)) is not None:\n','    elif (nguon := None) is not None:\n',2,'H'),
      ('snapshot_final','launcher','    _ghi_so(thu_muc, ban_ghi, khoa_ky)\n    if a.json:', '    ban_ghi.pop("snapshot_ket_qua", None)\n    _ghi_so(thu_muc, ban_ghi, khoa_ky)\n    if a.json:',0,'F'),
      ('r1803_tra_124_khi_con_hau_due','launcher','                if ngoai:\n','                if False:\n',3,'F'),
      ('r1803_bo_kiem_tra_handle','launcher','if wait == 0:  # WAIT_OBJECT_0','if False:  # WAIT_OBJECT_0',4,'F'),
      ('r1803_bo_kiem_job','launcher','if not _api_job().TerminateJobObject(job, 1):','if False:',5,'F'),
      ('r1803_tin_taskkill','launcher','    if platform.system() == "Windows" and job is None:', '    if False:',5,'F')]:
        guard()
        d=BIG/m/'.claude/dev'
        shutil.copytree(BIG/'T/.claude/dev',d)
        shutil.copytree(BIG/'T/.claude/hooks',d.parent/'hooks')
        (BIG/m/'ops').mkdir()
        shutil.copy2(BIG/'T/ops/bash_nen.py',BIG/m/'ops')
        path=d/(filename+'.py')
        src=path.read_text(encoding='utf8')
        req(src.count(before)==1,(m,src.count(before)))
        initial=sha(path)
        path.write_bytes(src.replace(before,after).encode())
        log(mutation=m,before=before,after=after,original=initial,modified=sha(path))
        for mode in modes:run(m+'-'+mode,'T',mode,cases[idx],m)
def pair():
    log(pair='M3',sequence=['B','T'],suite='launcher_test',mode='F')
    for k in 'BT':
        git('-C',BIG/k,'checkout','-q','--detach',B if k=='B' else T)
        verify(k)
        run('full-'+k,k,'F')
        verify(k)
    dem=[]
    for t in ('launcher_agy','launcher_agy_run','launcher_agy_api'):
        for k in 'BT':
            f=O/('bo-'+t+'-'+k+'.log')
            with f.open('xb') as x:rc=sp.call([str(F),'-B','-X','utf8',str(BIG/k/'.claude/dev'/(t+'_test.py'))],env=env['F'],cwd=BIG/k,stdout=x,stderr=sp.STDOUT,stdin=sp.DEVNULL)
            guard();log(bo=t,key=k,rc=rc,cuoi=f.read_text(encoding='utf8',errors='replace').strip().splitlines()[-1:],sha256=sha(f))
lock(first=True)
thread=threading.Thread(target=heartbeat,daemon=True)
thread.start()
try:measure()
except BaseException:
    traceback.print_exc()
    record([now(),sid,'wp1813',T,'interrupted',0,1,'interrupted',0,'measure.py','','','see measure.err'])
    raise
finally:
    stop.set();thread.join()
    lock(release=True)

