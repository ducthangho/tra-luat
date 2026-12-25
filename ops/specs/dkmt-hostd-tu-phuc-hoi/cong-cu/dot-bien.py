import subprocess,shutil,sys,os,re,signal,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
S=Path('/tmp/claude-0/s/862171019894/scratchpad'); G=S/'w1907/.agents/skills/dieu-khien-may-tinh/rust'; D=S/'db07'
b,s,h='dkmt-hostd/src/bridge.rs','dkmt-hostd/src/supervisor.rs','dkmt-hostd/src/http_server.rs'
TRY='            io.try_dc(&opts.dc_entry, &before.local_secret, TRY_LIMIT).map_err(stays)?;\n'
A='a_new_bridge_is_tried'; Q='a_silent_child'; R='a_child_that_stays_silent'; W='one_watch'; H='a_silent_desktop'
READ='''        let now = read_state(io, path)?.unwrap_or_default();
        setup.check(&now)?;
        if !tried'''
M=[
('T1-bo-mo-thu',s,TRY,'',A),('T1-bo-chot-goi',s,'Err(e) if tried => return Err(stays(e)),','',A),
('T1b-refresh-roi-goi',s,'            dc_entry: opts.dc_entry.clone(),\n','',A),
('T1c-supervise-tu-tim',s,'Ok(p) => opts.dc_entry = p.to_string_lossy().into_owned(),','Ok(p) => { let e = p.to_string_lossy(); if tried { io.try_dc(&e, "", TRY_LIMIT).map_err(stays)?; } }',A),
('T3-force-bo-thu',s,'        if tried {\n','        if tried && !opts.force {\n',A),
('T5-luon-thu',s,'        if tried {\n','        if true {\n',A),
('T5b-doc-truoc-thu',s,TRY+'        }\n'+READ,'        }\n'+READ.replace('        if !tried','')+'        if tried {\n'+TRY+'        }\n        if !tried',A),
('T5c-bo-muc-5',s,'if !tried && bridge_runs(io, now.mcp_pid)','if false',A),
('T4-khong-dong',b,'    bridge.close();\n    let _ = starting.join();\n    done','    std::mem::forget(Arc::clone(&bridge));\n    done','a_try_leaves'),
('T4c-bo-cau-het-han',b,'format!("Desktop Commander did not start within {}s", limit.as_secs())','limit.as_secs().to_string()','a_try_leaves'),
('T2b-bo-che-secret',b,'dc_entry, 0, vec![secret.to_string()]','dc_entry, 0, vec![secret[..0].to_string()]','a_try_leaves'),
('T6-im-2',b,'SILENT_BEATS: u32 = 3','SILENT_BEATS: u32 = 2',Q),('T6-im-4',b,'SILENT_BEATS: u32 = 3','SILENT_BEATS: u32 = 4',Q),
('T6-health-cau-cu',h,'= bridge.health_snapshot()','= bridge.status_snapshot()',H),('T6-ok-theo',h,'"ok": true,\n        "pc"','"ok": ready,\n        "pc"',H),
('T7-health-cho',h,'    let (ready, dc_version','    if !bridge.health_snapshot().0 { thread::sleep(Duration::from_millis(1500)); }\n    let (ready, dc_version',H),
# Chi doi phep hoi thu nhat cua ensure_ready thi khong doi hanh vi (ensure_ready_in_turn hoi lai cau cu): dot bien tuong duong, bo. T7-ensure-ca-hai doi ca hai.
('T7-ensure-ca-hai',b,'self.status_snapshot().0','self.health_snapshot().0',Q),
('T7-list-cau-cu',b,'= self.health_snapshot();\n        let text','= self.status_snapshot();\n        let text',Q),
('T8-bo-tu-choi',b,'return Err(BridgeCallError::not_executed(why, "bridge_init"));','drop(why);',Q),
('T9-khong-ve-0',b,None,None,Q),
('T9-ghi-last-error',b,'(snap.0, snap.3) = (false, why);','*lock(&self.last_error) = why.clone(); (snap.0, snap.3) = (false, why);',Q),
('T10-39',b,'DEAD_BEATS: u32 = 40','DEAD_BEATS: u32 = 39',R),('T10-41',b,'DEAD_BEATS: u32 = 40','DEAD_BEATS: u32 = 41',R),
('T10-bo-thay',b,'        let _ = self.ensure_ready();\n        false','        false',R),
('T10-bo-retire',b,'        self.retire(Some(link.gen_id), "Desktop Commander stopped answering and was replaced", None);\n','',R),
('T11-chi-dong-tron',b,None,None,'bytes_without'),('T12-ping-tai-cho',b,None,None,'a_child_that_stopped'),
('T13-dong-ho',b,'        let ask = !self.waiting;','        let _t = Instant::now().elapsed();\n        let ask = !self.waiting;','beats_are'),
('T14-loi-la-khong-con',h,'Err(e) => no(409, "Cannot tell whether terminal sessions are open", json!([e])),','Err(_) => Ok(drain),',H),
('T15-bo-thoat-theo-doi',b,'if state.as_ref().map(|st| st.link.gen_id) != Some(link.gen_id) {','if state.is_none() {',W),
('T15-bo-thoat-khi-dong',b,'if state.as_ref().map(|st| st.link.gen_id) != Some(link.gen_id) {','if state.as_ref().is_some_and(|st| st.link.gen_id != link.gen_id) {',W),
('T16-bo-so-doi',b,'if self.gen_id == gen_id {','if gen_id > 0 {',R),
]
def sua(t,ten,cu,moi):
    def r(t,a,c): assert t.count(a)==1,(ten,a,t.count(a)); return t.replace(a,c)
    if ten=='T9-khong-ve-0': return r(r(t,'(self.waiting, self.missed) = (false, 0);','self.waiting = false;'),'if ask { 0 } else { self.missed + 1 }','if ask { self.missed } else { self.missed + 1 }')
    if ten=='T11-chi-dong-tron':
        x='''                if let Some(br) = end.bridge.upgrade() {
                    lock(&br.pulse).heard(gen_id);
                }
'''; y='                    br.handle_child_line(&line, &reader_link);\n                }\n            }\n'; return r(r(t,x,''),y,'                    lock(&br.pulse).heard(gen_id);\n'+y)
    if ten=='T12-ping-tai-cho': return r(t,'                    let _ = sin.write_all(line.as_bytes()).and_then(|_| sin.flush());\n                }\n            });','                    let _ = sin.write_all(line.as_bytes()).and_then(|_| sin.flush());\n                }\n            }).join().ok();')
    if ten=='T7-ensure-ca-hai':
        assert t.count(cu)>=3; i=t.index('pub fn ensure_ready(self'); j=t.index('/// End one generation'); return t[:i]+t[i:j].replace(cu,moi)+t[j:]
    return r(t,cu,moi)
def lam(k,ms):
    W_=D/f'l{k}'; shutil.copytree(G,W_/'rust',ignore=shutil.ignore_patterns('target'),dirs_exist_ok=True); out=[]
    for ten,f,cu,moi,ca in ms:
        p=W_/'rust'/f; goc=(G/f).read_text(); 
        try: p.write_text(sua(goc,ten,cu,moi))
        except AssertionError as e: out.append((ten,'KHONG AP',str(e)[:200])); continue
        lg=W_/'o.txt'; t=time.time()
        with open(lg,'w') as o:
            q=subprocess.Popen(['cargo','+1.83.0','test','--locked','--target-dir',str(D/f't{k}'),'--manifest-path',str(W_/'rust/dkmt-hostd/Cargo.toml'),ca],stdout=o,stderr=o,stdin=subprocess.DEVNULL,start_new_session=True)
            try: q.wait(230); rc=q.returncode
            except subprocess.TimeoutExpired: os.killpg(q.pid,signal.SIGKILL); rc='QUA HAN'
        x=lg.read_text(); loi=re.findall(r'panicked at (src/\S+):',x); kq='GIET' if re.search(r'test \S*'+ca+r'\S* \.\.\. FAILED',x) else 'BIEN DICH' if 'could not compile' in x else 'SONG'
        out.append((ten,kq,rc,loi[:2],round(time.time()-t))); print(out[-1],flush=True); p.write_text(goc)
    return out
if __name__=='__main__':
    loc=[m for m in M if len(sys.argv)<2 or any(a in m[0] for a in sys.argv[1:])]; N=4
    with ThreadPoolExecutor(N) as e: r=[x for l in e.map(lambda k:lam(k,loc[k::N]),range(N)) for x in l]
    print('TONG',sum(x[1]=='GIET' for x in r),'/',len(r)); [print(x) for x in r if x[1]!='GIET']
