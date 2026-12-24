import importlib.util,subprocess,shutil,os,re,sys,threading,queue
S='/tmp/claude-0/s/652141465725/scratchpad/'
sp=importlib.util.spec_from_file_location('m0',S+'proto1874/mut.py');m0=importlib.util.module_from_spec(sp);sp.loader.exec_module(m0)
R=S+'proto1874-m/.agents/skills/dieu-khien-may-tinh'
P=R+'/rust/dkmt-hostd/src/supervisor.rs'
src=open(P).read(); cut=src.index('#[cfg(test)]\nmod tests')
PW='prepare_write(io, &opts, mode, &secret, st)?;'
KILLT='        io.kill(now.tunnel_pid, &TUNNEL_IMAGES);\n        tunnel = now.tunnel_pid;\n'
SB='        io.stop_bridge(now.mcp_pid, old_port, &now.local_secret, opts.force)?;\n'
SS='    io.stop_bridge(bridge, port, &st.local_secret, force)?;\n'
MZ='        if st.mcp_pid == bridge {\n            st.mcp_pid = 0;\n        }\n'
TZ='        if st.tunnel_pid == tunnel {\n            st.tunnel_pid = 0;\n        }\n'
SWAP='        let swap = || match locks_intact(path) {'
CH='    if Setup::of(&old) != Setup::of(st) && !(direct && old.is_direct()) {'
drop=('start-truoc-khi-tat','start-truoc-khi-sinh','start-ghi-tunnel','start tat tunnel','stop dung','stop tat','stop: mcpPid','start: mcpPid','start: khong xoa','khong xet lai khi','chi xet tunnel','chi xet cau noi','bo direct && tunnel','coi PID','stop so danh','stop xoa','stop: khong xoa')
M=[]
for n,g,a,b in m0.M:
    if n.startswith(drop): continue
    a=a.replace('            if made.is_err()','            if made.is_err()')
    if a=='    if changed && !(direct && old.is_direct()) {':
        b=b.replace('changed','Setup::of(&old) != Setup::of(st)'); a=CH
    if n=='dung lai du setup vua doi': a=a.replace('first == setup','first == Setup::of(&plan)')
    a=a.replace('prepare_state(io, &opts, mode, &secret, st)?;',PW) if src[:cut].count(a)==0 else a
    if PW in a: b=b.replace('prepare_state(io, &opts, mode, &secret, st)?;',PW)
    if n.startswith(('bo tu choi','cong 0 khong tinh','thong bao')):
        a=a.replace('(runs && (changed || needs_tunnel))','runs && (changed || needs_tunnel)'); b=b.replace('direct != direct','DD').replace('old.is_direct() != direct','old.is_direct() != new.is_direct()').replace('st.port','new.port').replace('st.tunnel_id','new.tunnel_id')
    M.append((n,g,a,b))
def place(n,t,r,s):
    call=f'{r}.check({s})'; assert call in t,(n,call)
    M.append((n+': bo so','g7',t,t.replace(call,'Ok::<(), String>(())')))
    st=s.lstrip('&')
    for fld,fix in [('co tep','on_disk: __r.on_disk'),('che do','transport_mode: if __r.direct { "direct".into() } else { String::new() }'),('tunnelId','tunnel_id: __r.tunnel_id.clone()'),('cong','port: __r.port')]:
        M.append((f'{n}: bo {fld}','g7',t,t.replace(call,f'{{ let __r = {r}.clone(); let __s = ({st}).clone(); __r.check(&HostState {{ {fix}, ..__s }}) }}')))
place('start-ghi-tunnel','                setup.check(st)?;\n                prepare_write','setup','st')
place('start-truoc-khi-dung-cau','        setup.check(&now)?;\n        let old_port','setup','&now')
place('start-truoc-khi-tat-tunnel','        setup.check(&now)?;\n        io.kill','setup','&now')
def A(n,g,a,b): M.append((n,g,a,b))
LOOP=src[src.index('    let mut looks = 0;\n'):src.index('    let mut stored_token = false;\n    let state')]
BLOCK=src[src.index('    if direct || first != Setup::of(&plan) {\n'):src.index('    let mut looks = 0;\n')]
STOPB=src[src.index('    if !reusable {\n        let now'):src.index('    if direct || first != Setup::of(&plan) {\n')]
A('chi xet tunnel','g6','io.running(old.tunnel_pid, &TUNNEL_IMAGES) || bridge_runs(io, old.mcp_pid)','io.running(old.tunnel_pid, &TUNNEL_IMAGES)')
A('chi xet cau noi (r3)','g6','io.running(old.tunnel_pid, &TUNNEL_IMAGES) || bridge_runs(io, old.mcp_pid)','bridge_runs(io, old.mcp_pid)')
A('khong xet lai khi ghi chinh','g6','        '+PW+'\n        stored_token','        prepare_state(io, &opts, mode, &secret, st)?;\n        stored_token')
A('khong xet lai khi ghi tunnel','g6','                '+PW,'                prepare_state(io, &opts, mode, &secret, st)?;')
A('khong xet truoc khi tao tunnel','g6','            refuse_running(io, &before, &plan)?;\n','')
A('coi PID cua chinh minh la con chay','g6','pid != std::process::id() && io.running','io.running')
A('start: tat tunnel truoc cau noi','g6',STOPB+BLOCK,BLOCK+STOPB)
A('start: tat tunnel truoc khi hoi cau noi','g6',SB,'        io.kill(now.tunnel_pid, &TUNNEL_IMAGES);\n'+SB)
A('start: ghi truoc khi dung','g6',SB,'        update_host_state(io, path, true, |st| prepare_state(io, &opts, mode, &secret, st).map(|_| true))?;\n'+SB)
A('start: xoa mcpPid truoc khi dung','g6',SB,'        update_host_state(io, path, true, |st| { st.mcp_pid = 0; Ok(true) })?;\n'+SB)
A('start: bo qua loi tu choi','g6',SB,SB.replace('io.stop','let _ = io.stop').replace(')?;',');'))
A('start: dung host truoc loi goi mang','g7','    let (mut exe, mut fresh, mut opts) = (None, None, opts.clone());\n','    io.stop_bridge(before.mcp_pid, before.port, &before.local_secret, opts.force)?;\n    let (mut exe, mut fresh, mut opts) = (None, None, opts.clone());\n')
A('start: khong dung cau noi','g6',SB,'')
A('start: luon ngat','g6',SB,SB.replace('opts.force','true'))
A('start: bo --force','g6',SB,SB.replace('opts.force','false'))
A('start: dung bang cong moi','g6',SB,SB.replace('old_port','port'))
A('start: cong 0 tren dia','g6','let old_port = if now.port > 0 { now.port } else { port };','let old_port = now.port;')
A('start: secret doc luc dau','g6',SB,SB.replace('&now.local','&plan.local'))
A('start: PID cau noi doc luc dau','g6',SB+'        bridge = now.mcp_pid;',SB.replace('now.mcp_pid','before.mcp_pid')+'        bridge = before.mcp_pid;')
A('start: PID tunnel doc luc dau','g6',KILLT,KILLT.replace('now.','before.'))
A('start: khong tat tunnel khi doi danh tinh','g6','    if direct || first != Setup::of(&plan) {','    if direct {')
A('start: khong tat tunnel o direct','g6','    if direct || first != Setup::of(&plan) {','    if first != Setup::of(&plan) {')
A('start: luon tat tunnel','g6','    if direct || first != Setup::of(&plan) {','    if true {')
A('start: vua tao tunnel khong tinh la doi','g8','    if direct || first != Setup::of(&plan) {','    if direct || setup != Setup::of(&plan) {')
A('start: khong cho tien trinh het','g6',LOOP,'')
A('start: het cho van ghi','g6','        if looks == 50 {','        if looks == 50 { break; }\n        if false {')
A('start: cho qua ngan','g6','        if looks == 50 {','        if looks == 5 {')
A('start: chi cho cau noi','g6','while bridge_runs(io, bridge) || io.running(tunnel, &TUNNEL_IMAGES) {','while bridge_runs(io, bridge) {')
A('start: chi cho tunnel','g6','while bridge_runs(io, bridge) || io.running(tunnel, &TUNNEL_IMAGES) {','while io.running(tunnel, &TUNNEL_IMAGES) {')
A('start: mcpPid 0 vo dieu kien','g11',MZ,'        st.mcp_pid = 0;\n')
A('start: khong xoa mcpPid','g11',MZ,'')
A('start: tunnelPid 0 vo dieu kien','g11',TZ,'        st.tunnel_pid = 0;\n')
A('start: khong xoa tunnelPid','g6',TZ,'')
A('stop: bo qua loi tu choi','g11',SS,SS.replace('io.stop','let _ = io.stop').replace(')?;',');'))
A('stop: luon ngat','g11',SS,SS.replace('force)','true)'))
A('stop: bo --force','g11',SS,SS.replace('force)','false)'))
A('stop: cong dong lenh thang dia','g11','(st.mcp_pid, if st.port > 0 { st.port } else { fallback_port })','(st.mcp_pid, fallback_port)')
A('stop: cong 0 tren dia','g11','(st.mcp_pid, if st.port > 0 { st.port } else { fallback_port })','(st.mcp_pid, st.port)')
A('stop: khong dua secret','g11',SS,SS.replace('&st.local_secret','""'))
A('stop: tat tunnel truoc khi hoi','g11',SS,'    io.kill(st.tunnel_pid, &TUNNEL_IMAGES);\n'+SS)
A('stop: xoa mcpPid truoc khi hoi','g11',SS,'    update_host_state(io, path, false, |st| { st.mcp_pid = 0; Ok(true) })?;\n'+SS)
A('stop: dung tunnelPid cu','g11','    let tunnel = forgotten.tunnel_pid;','    let _ = forgotten;\n    let tunnel = st.tunnel_pid;')
A('stop: mcpPid 0 vo dieu kien','g11','        let same = st.mcp_pid == bridge;','        let same = true;')
A('stop: khong xoa mcpPid','g11','            st.mcp_pid = 0;\n        }\n        Ok(same)','        }\n        Ok(same)')
A('stop: khong xoa tunnelPid','g11','            st.tunnel_pid = 0;\n        }\n        Ok(same)','        }\n        Ok(same)')
A('stop so danh tinh','g11','    let forgotten = update_host_state(io, path, false, |st| {','    let seen = Setup::of(&st);\n    let forgotten = update_host_state(io, path, false, |st| {\n        seen.check(st)?;')
A('stop xoa ca token','g8','            st.tunnel_pid = 0;\n        }\n        Ok(same)','            st.tunnel_pid = 0;\n            st.connect_token.clear();\n        }\n        Ok(same)')
A('stop xoa ca url','g8','            st.tunnel_pid = 0;\n        }\n        Ok(same)','            st.tunnel_pid = 0;\n            st.url.clear();\n        }\n        Ok(same)')
A('refresh: chuyen tiep --force','g9','            // Never `force`: this runs on a schedule.\n','            force: opts.force,\n')
A('refresh: tu them --force','g9','            // Never `force`: this runs on a schedule.\n','            force: true,\n')
A('khong kiem con giu khoa','g2',SWAP,SWAP.replace('locks_intact(path)','true || locks_intact(path)'))
A('kiem khoa truoc khi chuan bi tep','g2','        io.lock_acl(&tmp)?;\n','        let mine = locks_intact(path);\n        io.lock_acl(&tmp)?;\n')
A('loi khoa chi con loai loi','g2','"Cannot lock host state {}: {}", path.display(), e)','"Cannot lock host state {}: {}", path.display(), e.kind())')
A('luong nen doc co khoa','g12','    let read = load_host_state(path).and_then','    let read = read_state(io, path).and_then')
A('luong token doc co khoa','g15','    let read = load_host_state(path).and_then','    let read = read_state(io, path).and_then')
A('F03: supervise chi ghi khi PID chua doi','g10','        st.mcp_pid = std::process::id();\n','        if st.mcp_pid == stored.as_ref().map_or(0, |s| s.mcp_pid) {\n            st.mcp_pid = std::process::id();\n        }\n')
UC=CH+'\n        st.url.clear();\n    }\n'
A('F04: xoa url sau --public-url','g8',src[src.index(UC):src.index('    Ok(())\n}\n\nfn bridge_runs')],src[src.index(UC)+len(UC):src.index('    Ok(())\n}\n\nfn bridge_runs')]+UC)
A('F04: --public-url khong thay url cu','g8','            st.url = url;\n','            if st.url.is_empty() { st.url = url; }\n')
A('F04: --public-url khong them vao allowedHosts','g8','                if !st.allowed_hosts.contains(&h) {\n                    st.allowed_hosts.push(h);\n                }\n            }\n            st.url','                let _ = h;\n            }\n            st.url')
A('tu choi: thieu cach --force','g6','--force ends the commands of every session','')
A('tu choi: thieu cach chay tach roi','g6','from there, run this as a detached process and close the shell','')
A('tu choi: noi host con chay','g6','this command did not stop the host (PID {})','the host (PID {}) keeps running')
A('F03: hoi dia chi ca o direct','g8','    if let Some(exe) = exe {\n        for _ in 0..8 {','    {\n        let exe = exe.unwrap_or_default();\n        for _ in 0..8 {')
A('F03: tunnel vua tao thi luon ghi token cua minh','g15','fresh.is_some_and(|t| put_token(st, &plan, &t))','fresh.is_some_and(|t| if first.tunnel_id.is_empty() { st.connect_token = t; true } else { put_token(st, &plan, &t) })')
A('thoat: han chi 10 giay','g21','Duration::from_secs(3 * (CLOSE_GRACE.as_secs() + LEAVE_LIMIT.as_secs()))','Duration::from_secs(10)')
A('thoat: han quen thoi gian dong Desktop Commander','g21','3 * (CLOSE_GRACE.as_secs() + LEAVE_LIMIT.as_secs())','5 * LEAVE_LIMIT.as_secs()')
A('thoat: khong cho','g21','    let deadline = Instant::now() + exit_wait;\n','    if exit_wait > Duration::ZERO { return Ok(()); }\n    let deadline = Instant::now() + exit_wait;\n')
A('thoat: ban that khong cho','g21','stop_bridge(pid, port, secret, force, EXIT_WAIT)','stop_bridge(pid, port, secret, force, Duration::ZERO)')
A('thoat: bo qua han duoc truyen','g21','    let deadline = Instant::now() + exit_wait;\n','    let deadline = Instant::now() + EXIT_WAIT;\n')
A('thoat: het han coi nhu xong','g21','            return Err(format!(\n                "The host (PID {}) agreed','            return Ok(());\n            #[allow(unreachable_code)]\n            return Err(format!(\n                "The host (PID {}) agreed')
A('thoat: noi host tu choi','g21','"The host (PID {}) agreed to stop but is still ending after {}s. It runs no command any more: run this command again, or with --force"','"PID {} {}; this command did not stop the host --force"')
A('thoat: khong neu cach lam tiep','g21',': run this command again, or with --force"','"')
A('thoat: tu choi bi bao la dang thoat','g21','{}; this command did not stop the host (PID {}). A','{}; agreed to stop (PID {}). A')
A('han cau tra loi shutdown bang han xa lenh','g21','const SHUTDOWN_ANSWER: Duration = Duration::from_secs(45);','const SHUTDOWN_ANSWER: Duration = Duration::from_secs(30);')
A('zombie: tinh la con chay','g21',"(!rest.starts_with('Z') || threads > 1)","(!rest.starts_with('?') || threads > 1)")
A('zombie: luong khac con chay ma tinh la het','g21',"(!rest.starts_with('Z') || threads > 1)","(!rest.starts_with('Z'))")
A('zombie: het han roi van tinh con chay khi con mot luong','g21',"threads > 1)","threads > 0)")
assert len({m[0] for m in M})==len(M),[m[0] for m in M if [x[0] for x in M].count(m[0])>1]
NOTE={}
if __name__=='__main__':
    env={**os.environ}; W=int(os.environ.get('W','4'))
    CMD=['cargo','+1.83.0','test','--locked','--offline','supervisor']
    b=subprocess.run(CMD,cwd=R+'/rust/dkmt-hostd',capture_output=True,text=True,env={**env,'CARGO_TARGET_DIR':S+'tgtM'})
    if b.returncode: sys.exit('NEN DO\n'+b.stdout[-3000:])
    only=sys.argv[1:]; q=queue.Queue(); res={}
    for i,m in enumerate(M):
        if not only or any(o in m[0] for o in only): q.put((i,m))
    def work(w):
        D=f'{S}mut4/{w}'
        shutil.copytree(R+'/rust',D,ignore=shutil.ignore_patterns('target'),dirs_exist_ok=True)
        e={**env,'CARGO_TARGET_DIR':f'{S}mut4/t{w}'}
        while True:
            try: i,(n,g,a,b)=q.get_nowait()
            except queue.Empty: return
            c=src[:cut].count(a)
            if c!=1 or a==b: res[i]=(n,g,'MAU SAI %d'%c,''); continue
            code=src[:cut].replace(a,b,1)
            if n in m0.SEEN: code=code.replace('    let healthy = mcp','    let seen = Setup::of(&st); let healthy = mcp',1)
            if n=='kiem khoa truoc khi chuan bi tep': code=code.replace(SWAP,SWAP.replace('locks_intact(path)','mine'),1)
            if 'RAW.with' in b: code=code.replace('    let mut plan = before.clone();','    RAW.with(|r| *r.borrow_mut() = before.connect_token.clone()); let mut plan = before.clone();',1).replace('struct RealIo;','thread_local!(static RAW: std::cell::RefCell<String> = std::cell::RefCell::new(String::new())); struct RealIo;',1)
            open(D+'/dkmt-hostd/src/supervisor.rs','w').write(code+src[cut:])
            r=subprocess.run(CMD,cwd=D+'/dkmt-hostd',capture_output=True,text=True,env=e)
            o=r.stdout+r.stderr
            f=sorted(set(re.findall(r'test supervisor::tests::([a-z]+\d*)_\w* \.\.\. FAILED',o)))
            at=re.findall(r"thread 'supervisor::tests::"+g+r"_\w*'(?: \(\d+\))? panicked at src/supervisor.rs:(\d+)",o)
            line=int(at[0])-(code.count('\n')-src[:cut].count('\n')) if at else 0
            L=src.split('\n'); txt=L[line-1].strip()[:110] if line else ''
            st='KHONG BIEN DICH '+str(re.findall(r'error.*',o)[:2]) if 'could not compile' in o else ('GIET' if g in f else 'SONG')
            res[i]=(n,g,st,f'{f} {line}: {txt}')
    T=[threading.Thread(target=work,args=(w,)) for w in range(W)]
    [t.start() for t in T]; [t.join() for t in T]
    bad=0
    for i in sorted(res):
        n,g,st,x=res[i]; print(st,'|',n,'|',g,'|',x); bad+=st!='GIET'
    print('tong',len(res),'bad',bad)
