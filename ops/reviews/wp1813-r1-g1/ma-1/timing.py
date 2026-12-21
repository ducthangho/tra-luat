from finalsetup import *
D=BIG/'T'
case="t62_qua_han_ma_khong_giet_het_cay_phai_tra_125"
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
            if 'in_snapshot' in data:
                table=real()
                data['launcher_recheck_present']=None if table is None else data['middle'] in table
                return table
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
        record([now(),sid,'wp1813',T,n,int(rc==(125 if mode=='masked' else 124)),1,case if rc!=(125 if mode=='masked' else 124) else '',data['seconds'],'timing.py','','','controlled timing '+mode+' rc='+str(rc)])
        req(data['job'] and rc==d['ma_thoat'] and d['pid']==data['root'] and data['child_parent']==data['middle'] and not data['child_alive'],'invalid fixture')
        req(data['in_snapshot']==(mode!='before'),'unexpected schedule')
        if mode in ('between','masked','held'):
            req(data['second_census_present'] == (mode!='between'),'census result')
            req(data['live'] is (mode!='between'),'live probe')
        req(rc==(125 if mode=='masked' else 124),'wrong launcher result')
        if mode!='held':req(data['launcher_recheck_present']==(mode=='masked'),'recheck mismatch')
        return rc
lock(first=True)
try:
    verify('T')
    sys.path.insert(0,str(D/'.claude/dev'))
    import launcher_test as lt
    log(host=socket.gethostname(),python=sys.executable,script=sha(Path(__file__)),plan='3 rounds of between/masked/held, controlled, not acceptance')
    for i in range(3):
        order=['between','masked','held']
        for mode in order[i:]+order[:i]:
            lock()
            experiment(mode,str(i+1)+'-'+mode,lt)
    verify('T')
    log(timing_done=True)
finally:lock(release=True)

