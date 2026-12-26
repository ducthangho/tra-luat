import subprocess,os,shutil,sys,re,concurrent.futures as cf
import resource; resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
# dot-bien.py <thu muc rust/ cua cay da ap ban-thu.patch> <thu muc nhap> [ten dot bien...]
R=sys.argv[1]+'/dkmt-hostd'
W=sys.argv[2]+'/m'
src=open(R+'/src/supervisor.rs').read()
i=src.index('#[cfg(test)]\nmod tests {'); m0,t0=src[:i],src[i:]
from thay import THAY
def them_truong(s):
    # Hai o nho chi dung cho dot bien 'chi_xet_mot_lan'
    if '_seen' not in s: return s
    k='    pub mcp_start_id: String,'; o='\n    #[serde(skip)]\n    pub '
    return s.replace(k,k+o+'mcp_seen: std::sync::OnceLock<u32>,'+o+'tunnel_seen: std::sync::OnceLock<u32>,',1)
M=[(f'bo_cho_doi_{n}','g2',b,a,1) for n,(a,b) in enumerate(THAY) if n not in (2,5,6,7,8,9,10,15,16)]
M+=[
('tat_theo_pid_tho_host','g2','io.stop_bridge(now.live_bridge(io)','io.stop_bridge(now.mcp_pid',1),
('tat_theo_pid_tho_tunnel','g2','io.kill(now.live_tunnel(io)','io.kill(now.tunnel_pid',1),
('cho_theo_pid_tho_host','g2','bridge_runs(io, bridge.live_bridge(io))','bridge_runs(io, bridge.mcp_pid)',1),
('cho_theo_pid_tho_tunnel','g2','io.running(tunnel.live_tunnel(io)','io.running(tunnel.tunnel_pid',1),
('so_ban_ghi_bang_pid_da_loc_host','g2','if st.mcp_pid == bridge.mcp_pid {','if st.live_bridge(io) == bridge.live_bridge(io) {',1),
('so_ban_ghi_bang_pid_da_loc_tunnel','g2','if st.tunnel_pid == tunnel.tunnel_pid {','if st.live_tunnel(io) == tunnel.live_tunnel(io) {',1),
('so_bang_pid_da_loc_stop_host','g2','(st.mcp_pid, if st.port > 0','(st.live_bridge(io), if st.port > 0',1),
('so_bang_pid_da_loc_stop_tunnel','g2','let tunnel = forgotten.tunnel_pid;','let tunnel = forgotten.live_tunnel(io);',1),
('so_bang_pid_da_loc_supervise','g2','let seen = st.tunnel_pid;','let seen = st.live_tunnel(io);',1),
('khong_loc','g2','start == now {','start == now || true {',1),
('khong_can_gio_ghi','g2','if start.is_empty() || now.is_empty()','if now.is_empty()',1),
('khong_can_gio_that','g2','if start.is_empty() || now.is_empty()','if start.is_empty()',1),
('chi_so_he_dieu_hanh','g2','|| start == now {',"|| start.split(':').next() == now.split(':').next() {",1),
('chi_so_nhip','g2','|| start == now {',"|| start.rsplit(':').next() == now.rsplit(':').next() {",1),
('chi_so_do_dai','g2','|| start == now {',"|| start.len() == now.len() {",1),
('chi_so_dau_chuoi','g2','|| start == now {',"|| now.starts_with(start) {",1),
('doi_cheo_gio_host','g2','live(io, self.mcp_pid, &self.mcp_start_id)','live(io, self.mcp_pid, &self.tunnel_start_id)',1),
('doi_cheo_gio_tunnel','g2','live(io, self.tunnel_pid, &self.tunnel_start_id)','live(io, self.tunnel_pid, &self.mcp_start_id)',1),
('host_ghi_gio_rong','g2','io.started(std::process::id())','String::new()',1),
('host_giu_gio_cu_khi_rong','g2','        Ok(true)\n    })?;\n    Ok((listener','        if st.mcp_start_id.is_empty() { st.mcp_start_id = "old".into(); }\n        Ok(true)\n    })?;\n    Ok((listener',1),
('tunnel_ghi_gio_cua_host','g2','let start = io.started(pid);','let start = io.started(std::process::id()).replace("99", "98");',1),
('tunnel_giu_gio_cu_khi_rong','g2','(st.tunnel_pid, st.tunnel_start_id) = (pid, start.clone());','st.tunnel_pid = pid; if !start.is_empty() { st.tunnel_start_id = start.clone(); }',1),
('ghi_ca_khi_rong_host','g2','#[serde(rename = "mcpStartId", skip_serializing_if = "String::is_empty")]','#[serde(rename = "mcpStartId")]',1),
('ghi_ca_khi_rong_tunnel','g2','#[serde(rename = "tunnelStartId", skip_serializing_if = "String::is_empty")]','#[serde(rename = "tunnelStartId")]',1),
('sai_ten_truong_host','g2','rename = "mcpStartId"','rename = "mcpStart"',1),
('sai_ten_truong_tunnel','g2','rename = "tunnelStartId"','rename = "tunnelStart"',1),
('tunnel_khong_ghi_gio','g2','(st.tunnel_pid, st.tunnel_start_id) = (pid, start.clone());','st.tunnel_pid = pid;',1),
('g01_khong_hoi_lai_host','g2','if bridge_again && bridge_runs','if false && bridge_runs',1),
('g01_khong_hoi_lai_tunnel','g2','|| tunnel_again && io','|| false && io',1),
('g01_hoi_lai_pid_tho_host','g2','bridge_again && bridge_runs(io, st.live_bridge(io))','bridge_again && bridge_runs(io, st.mcp_pid)',1),
('g01_hoi_lai_pid_tho_tunnel','g2','tunnel_again && io.running(st.live_tunnel(io)','tunnel_again && io.running(st.tunnel_pid',1),
('g01_hoi_lai_ban_ghi_cu','g2','bridge_again && bridge_runs(io, st.live_bridge(io))','bridge_again && bridge_runs(io, bridge.live_bridge(io))',1),
('g01_tu_choi_ca_pid_khac','g2','bridge.mcp_start_id && st.mcp_pid == bridge.mcp_pid;','bridge.mcp_start_id;',1),
('g01_tu_choi_ca_tunnel_khac','g2','tunnel.tunnel_start_id && st.tunnel_pid == tunnel.tunnel_pid;','tunnel.tunnel_start_id;',1),
('g01_bo_qua_ban_ghi_khong_doi_host','g2','st.mcp_start_id != bridge.mcp_start_id && ','',1),
('g01_bo_qua_ban_ghi_khong_doi_tunnel','g2','st.tunnel_start_id != tunnel.tunnel_start_id && ','',1),
('g01_khong_can_con_chay_host','g2','bridge_again && bridge_runs(io, st.live_bridge(io))','bridge_again',1),
('g01_khong_can_con_chay_tunnel','g2','tunnel_again && io.running(st.live_tunnel(io), &TUNNEL_IMAGES)','tunnel_again',1),
('chi_xet_mot_lan_host','g2','live(io, self.mcp_pid, &self.mcp_start_id)','{ if self.mcp_seen.get().is_none() { let _ = self.mcp_seen.set(live(io, self.mcp_pid, &self.mcp_start_id)); } *self.mcp_seen.get().unwrap() }',1),
('chi_xet_mot_lan_tunnel','g2','live(io, self.tunnel_pid, &self.tunnel_start_id)','{ if self.tunnel_seen.get().is_none() { let _ = self.tunnel_seen.set(live(io, self.tunnel_pid, &self.tunnel_start_id)); } *self.tunnel_seen.get().unwrap() }',1),
('start_xoa_gio_host','g2','        // Keep a process that somebody','        st.mcp_start_id.clear();\n        // Keep a process that somebody',1),
('start_xoa_gio_tunnel','g2','        // Keep a process that somebody','        st.tunnel_start_id.clear();\n        // Keep a process that somebody',1),
('token_xoa_gio_host','g2','        written = put_token(st, seen, fresh);','        written = put_token(st, seen, fresh); st.mcp_start_id.clear();',1),
('token_xoa_gio_tunnel','g2','        written = put_token(st, seen, fresh);','        written = put_token(st, seen, fresh); st.tunnel_start_id.clear();',1),
('url_xoa_gio','g2','            st.url = url.to_string();','            st.url = url.to_string(); st.mcp_start_id.clear(); st.tunnel_start_id.clear();',1),
('host_xoa_gio_tunnel','g2','        (st.mcp_pid, st.mcp_start_id) = ','        st.tunnel_start_id.clear(); (st.mcp_pid, st.mcp_start_id) = ',1),
('tunnel_xoa_gio_host','g2','                    (st.tunnel_pid, st.tunnel_start_id) = ','                    st.mcp_start_id.clear(); (st.tunnel_pid, st.tunnel_start_id) = ',1),
('g02_xet_nhu_r2','g2','!["", &start].contains(&st.tunnel_start_id.as_str())','st.live_tunnel(io) != pid',1),
('g02_khong_xet','g2',' || !["", &start].contains(&st.tunnel_start_id.as_str())','',1),
('g02_tat_ca_khi_ban_ghi_khong_gio','g2','!["", &start].contains(&st.tunnel_start_id.as_str())','start != st.tunnel_start_id',1),
('khong_doc_gio_cua_devtunnel','g2','    fn started(&self, pid: u32) -> String {\n        process_start(pid)','    fn started(&self, pid: u32) -> String {\n        if is_ours(pid, &TUNNEL_IMAGES) { return String::new(); }\n        process_start(pid)',1),
('khong_doc_gio_cua_minh','g2','    fn started(&self, pid: u32) -> String {\n        process_start(pid)','    fn started(&self, pid: u32) -> String {\n        if pid == std::process::id() { return String::new(); }\n        process_start(pid)',1),
('lan_gio_host','g2','live(io, self.mcp_pid, &self.mcp_start_id)','live(io, self.mcp_pid, if self.tunnel_start_id.is_empty() { &self.mcp_start_id } else { &self.tunnel_start_id })',1),
('lan_gio_tunnel','g2','live(io, self.tunnel_pid, &self.tunnel_start_id)','live(io, self.tunnel_pid, if self.mcp_start_id.is_empty() { &self.tunnel_start_id } else { &self.mcp_start_id })',1),
('io_khong_doc_gio','g2','    fn started(&self, pid: u32) -> String {\n        process_start(pid)','    fn started(&self, _: u32) -> String {\n        String::new()',1),
('boot_co_dinh','g2','format!("linux:{}:{}", boot.strip_suffix(\'\\n\')?, ticks)','{ boot.strip_suffix(\'\\n\')?; format!("linux:b-1:{}", ticks) }',1),
('truong_21','g2',".split(' ').nth(19)?",".split(' ').nth(18)?",1),
('truong_23','g2',".split(' ').nth(19)?",".split(' ').nth(20)?",1),
('ngoac_dau','g2','.rsplit_once(") ")?.1.split','.split_once(") ")?.1.split',1),
('stat_cut','g2',"stat.strip_suffix('\\n')?","stat.trim_end()",1),
('boot_cut','g2',"boot.strip_suffix('\\n')?","boot.trim_end()",1),
('bo_boot','g2','format!("linux:{}:{}", boot.strip_suffix(\'\\n\')?, ticks)','{ boot.strip_suffix(\'\\n\')?; format!("linux::{}", ticks) }',1),
('stat_cua_minh','g2','format!("/proc/{}/stat", pid)), &read','format!("/proc/{}/stat", pid.min(1))), &read',1),
]
if __name__=='__main__':
    N=4
    for x in M: assert m0.count(x[2])==x[4],(x[0],m0.count(x[2]))
    for k in range(N):
        d=f'{W}{k}'
        if not os.path.exists(d): (os.makedirs(d),shutil.copytree(os.path.dirname(R)+'/common',d+'/common'),shutil.copytree(R,d+'/dkmt-hostd'))
    import queue; q=queue.Queue(); [q.put(k) for k in range(N)]
    def one(x):
        n,ca,a,b,c=x
        assert m0.count(a)==c,(n,m0.count(a))
        k=q.get()
        try:
            d=f'{W}{k}/dkmt-hostd'; open(d+'/src/supervisor.rs','w').write(them_truong(m0.replace(a,b))+t0)
            r=subprocess.run(['cargo','+1.83.0','test','--offline','--','supervisor::tests::g22','supervisor::tests::g23','supervisor::tests::g24','supervisor::tests::g25'],cwd=d,capture_output=True,text=True)
            o=r.stdout+r.stderr
            do=[l.split('::')[-1].split(' ')[0] for l in o.splitlines() if l.startswith('test ') and l.endswith('FAILED')]
            if 'could not compile' in o: return n,'KHONG DICH',[l for l in o.splitlines() if l.startswith('error')][:2]
            return n,'GIET' if any(re.match('g2[2345]_',z) for z in do) else ('KHAC' if do else 'SONG'),do
        finally: q.put(k)
    pick=[x for x in M if len(sys.argv)<4 or x[0] in sys.argv[3:]]
    with cf.ThreadPoolExecutor(N) as ex: rs=list(ex.map(one,pick))
    for r in rs: print(*r)
    print(sum(r[1]=='GIET' for r in rs),'/',len(rs))
