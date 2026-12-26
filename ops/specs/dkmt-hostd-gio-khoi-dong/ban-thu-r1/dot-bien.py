import subprocess,os,shutil,sys,concurrent.futures as cf
# dot-bien.py <thu muc rust/ cua cay da ap ban-thu.patch> <thu muc nhap> [ten dot bien...]
R=sys.argv[1]+'/dkmt-hostd'
W=sys.argv[2]+'/m'
src=open(R+'/src/supervisor.rs').read()
i=src.index('#[cfg(test)]\nmod tests {'); m0,t0=src[:i],src[i:]
M=[
('khong_loc','g22','if !start.is_empty() && !now.is_empty() && *start != now {','if false {',1),
('khong_can_gio_ghi','g22','!start.is_empty() && !now.is_empty()','!now.is_empty()',1),
('khong_can_gio_that','g22','!start.is_empty() && !now.is_empty()','!start.is_empty()',1),
('loc_khi_trung_gio','g22','*start != now','*start == now',1),
('chi_loc_host','g22','[(&mut self.mcp_pid, &mut self.mcp_start_id), (&mut self.tunnel_pid, &mut self.tunnel_start_id)]','[(&mut self.mcp_pid, &mut self.mcp_start_id)]',1),
('chi_loc_tunnel','g22','[(&mut self.mcp_pid, &mut self.mcp_start_id), (&mut self.tunnel_pid, &mut self.tunnel_start_id)]','[(&mut self.tunnel_pid, &mut self.tunnel_start_id)]',1),
('doi_cheo_gio','g22','(&mut self.mcp_pid, &mut self.mcp_start_id), (&mut self.tunnel_pid, &mut self.tunnel_start_id)','(&mut self.mcp_pid, &mut self.tunnel_start_id), (&mut self.tunnel_pid, &mut self.mcp_start_id)',1),
('giu_gio_khi_bo_pid','g22','(*pid, *start) = (0, String::new());','*pid = 0;',1),
('giu_pid_khi_bo_gio','g22','(*pid, *start) = (0, String::new());','*start = String::new();',1),
('status_khong_loc','g22','.ok().map(HostState::without_reused_pids)','.ok()',1),
('lenh_khong_loc','g22','..st.without_reused_pids() }','..st }',1),
('host_khong_ghi_gio','g22','(st.mcp_pid, st.mcp_start_id) = (std::process::id(), process_start(std::process::id()));','st.mcp_pid = std::process::id();',1),
('host_ghi_gio_rong','g22','(std::process::id(), process_start(std::process::id()))','(std::process::id(), String::new())',1),
('tunnel_khong_ghi_gio','g22','(st.tunnel_pid, st.tunnel_start_id) = (pid, process_start(pid));','st.tunnel_pid = pid;',1),
('tunnel_ghi_gio_cua_host','g22','(pid, process_start(pid))','(pid, process_start(std::process::id()))',1),
('ghi_ca_khi_rong_host','g22','#[serde(rename = "mcpStartId", skip_serializing_if = "String::is_empty")]','#[serde(rename = "mcpStartId")]',1),
('ghi_ca_khi_rong_tunnel','g22','#[serde(rename = "tunnelStartId", skip_serializing_if = "String::is_empty")]','#[serde(rename = "tunnelStartId")]',1),
('sai_ten_truong_host','g22','rename = "mcpStartId"','rename = "mcpStart"',1),
('sai_ten_truong_tunnel','g22','rename = "tunnelStartId"','rename = "tunnelStart"',1),
('truong_21','g22',".split(' ').nth(19)?",".split(' ').nth(18)?",1),
('truong_23','g22',".split(' ').nth(19)?",".split(' ').nth(20)?",1),
('ngoac_dau','g22','.rsplit_once(") ")?.1.split','.split_once(") ")?.1.split',1),
('stat_cut','g22',"stat.strip_suffix('\\n')?","stat.trim_end()",1),
('boot_cut','g22',"boot.strip_suffix('\\n')?","boot.trim_end()",1),
('bo_boot','g22','format!("linux:{}:{}", boot.strip_suffix(\'\\n\')?, ticks)','{ boot.strip_suffix(\'\\n\')?; format!("linux::{}", ticks) }',1),
('stat_cua_minh','g22','format!("/proc/{}/stat", pid)), &read','format!("/proc/{}/stat", pid.min(1))), &read',1),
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
            d=f'{W}{k}/dkmt-hostd'; open(d+'/src/supervisor.rs','w').write(m0.replace(a,b)+t0)
            r=subprocess.run(['cargo','+1.83.0','test','--offline','--','supervisor'],cwd=d,capture_output=True,text=True)
            o=r.stdout+r.stderr
            do=[l.split('::')[-1].split(' ')[0] for l in o.splitlines() if l.startswith('test ') and l.endswith('FAILED')]
            if 'could not compile' in o: return n,'KHONG DICH',[l for l in o.splitlines() if l.startswith('error')][:2]
            return n,'GIET' if any(z.startswith(ca+'_') for z in do) else ('KHAC' if do else 'SONG'),do
        finally: q.put(k)
    pick=[x for x in M if len(sys.argv)<4 or x[0] in sys.argv[3:]]
    with cf.ThreadPoolExecutor(N) as ex: rs=list(ex.map(one,pick))
    for r in rs: print(*r)
    print(sum(r[1]=='GIET' for r in rs),'/',len(rs))
