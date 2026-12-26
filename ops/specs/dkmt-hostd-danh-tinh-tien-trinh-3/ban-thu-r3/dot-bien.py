import subprocess,os,shutil,sys,concurrent.futures as cf
# dot-bien.py <thu muc rust/ cua cay da ap ban-thu.patch> <thu muc nhap> [ten dot bien...]
R=sys.argv[1]+'/dkmt-hostd'
W=sys.argv[2]+'/m'
src=open(R+'/src/supervisor.rs').read()
i=src.index('#[cfg(test)]\nmod tests {'); m0,t0=src[:i],src[i:]
M=[
# nhan dien
('bo_so_gio','g22','Ok(p.start == seen.start)','Ok(true)',1),
('co_gio_van_hoi_ten','g22','Ok(p.start == seen.start)','Ok(p.start == seen.start && seen.image.is_some_and(|i| names.contains(&i.as_str())))',1),
('khong_gio_la_khong_phai','g22','(cfg!(windows) && image.is_empty()) || is_called(&image, names)','{ let _ = (image, names); false }',1),
('khong_gio_la_cua_minh','g22','(cfg!(windows) && image.is_empty()) || is_called(&image, names)','{ let _ = (image, names); true }',1),
('tat_khong_kiem','g22','p.pid != std::process::id() && is_ours(p, names)? {','p.pid != std::process::id() && !names.is_empty() {',1),
('khong_tat','g22','Command::new("kill").args(["-9"','Command::new("kill").args(["-0"',1),
('dung_em_khong_kiem','g22','    if pid == std::process::id() || !is_ours(p, &BRIDGE_IMAGES)? {\n        return Ok(());','    if pid == std::process::id() {\n        return Ok(());',1),
('gio_sai_truong','g21','fields.nth(1)?','fields.nth(0)?',1),
('identify_rong','g22','start: look(pid, &[]).ok()','start: look(0, &[]).ok()',1),
# ghi
('supervise_thieu_gio','g23','st.set_bridge(io.identify(std::process::id()));','st.mcp_pid = std::process::id();',1),
('supervise_gio_sai_pid','g23','st.set_bridge(io.identify(std::process::id()));','st.set_bridge(Proc { pid: std::process::id(), ..io.identify(1) });',1),
('tunnel_thieu_gio','g23','st.set_tunnel(me.clone());','st.tunnel_pid = me.pid;',1),
('ten_truong_mcp','g23','rename = "mcpStartId"','rename = "mcpId"',1),
('ten_truong_tunnel','g23','rename = "tunnelStartId"','rename = "tunnelId2"',1),
('ghi_truong_rong','g23','rename = "mcpStartId", skip_serializing_if = "String::is_empty"','rename = "mcpStartId"',1),
('set_bridge_sot_gio','g23','(self.mcp_pid, self.mcp_start_id) = (p.pid, p.start);','self.mcp_pid = p.pid;',1),
('set_tunnel_sot_gio','g23','(self.tunnel_pid, self.tunnel_start_id) = (p.pid, p.start);','self.tunnel_pid = p.pid;',1),
# xoa
('start_xoa_bridge_chi_so_pid','g23','        if st.bridge() == bridge {','        if st.mcp_pid == bridge.pid {',1),
('start_xoa_tunnel_chi_so_pid','g23','        if st.tunnel() == tunnel {','        if st.tunnel_pid == tunnel.pid {',1),
('stop_xoa_bridge_chi_so_pid','g26','let same = st.bridge() == bridge;','let same = st.mcp_pid == bridge.pid;',1),
('stop_xoa_tunnel_chi_so_pid','g23','let same = st.tunnel() == tunnel;','let same = st.tunnel_pid == tunnel.pid;',1),
# noi hoi: bo gio
('bridge_runs_bo_gio','g23','io.running(p, &BRIDGE_IMAGES)','io.running(&Proc { pid: p.pid, ..Default::default() }, &BRIDGE_IMAGES)',1),
('nhan_lai_bo_gio','g23','io.running(&seen, &TUNNEL_IMAGES)','io.running(&Proc { pid: seen.pid, ..Default::default() }, &TUNNEL_IMAGES)',1),
('status_bo_gio','g23','json!(io.running(&st.tunnel(), ','json!(io.running(&Proc { pid: st.tunnel_pid, ..Default::default() }, ',1),
('start_tat_bridge_bo_gio','g23','        bridge = now.bridge();','        bridge = Proc { pid: now.mcp_pid, ..Default::default() };',1),
('start_tat_tunnel_bo_gio','g23','        tunnel = now.tunnel();','        tunnel = Proc { pid: now.tunnel_pid, ..Default::default() };',1),
('stop_tat_bridge_bo_gio','g23','let (bridge, port) = (st.bridge(), if','let (bridge, port) = (Proc { pid: st.mcp_pid, ..Default::default() }, if',1),
('stop_tat_tunnel_bo_gio','g23','let tunnel = forgotten.tunnel();','let tunnel = Proc { pid: forgotten.tunnel_pid, ..Default::default() };',1),
('doc_lai_bo_gio','g23','if !tried && bridge_runs(io, &now.bridge())? {','if !tried && bridge_runs(io, &Proc { pid: now.mcp_pid, ..Default::default() })? {',1),
('start_xoa_vo_dieu_kien','g23','        if st.bridge() == bridge {','        if st.bridge() == bridge || bridge.pid == 0 {',1),
# cho

# 13 dot bien cua Codex (r3 luot 3)
('cx_cho_it_lan','g24','looks == 50','looks == 10',1),
('cx_cho_0ms','g24','looks += 1;\n        io.pause(Duration::from_millis(100));','looks += 1;\n        io.pause(Duration::ZERO);',1),
('cx_xoa_gio_powershell','g23','if edit(&mut st)? {','if edit(&mut st)? {\n            st.mcp_start_file_time_utc = 0; st.tunnel_start_file_time_utc = 0;',1),
('cx_dung_gio_powershell','g23','Proc { pid: self.mcp_pid, start: self.mcp_start_id.clone() }','Proc { pid: self.mcp_pid, start: if self.mcp_start_file_time_utc > 0 { format!("windows:{}", self.mcp_start_file_time_utc) } else { self.mcp_start_id.clone() } }',1),
('cx_stop_force_bo_gio','g23','io.stop_bridge(&bridge, port, &st.local_secret, force)?;','let mut target = bridge.clone(); if force { target.start.clear(); } io.stop_bridge(&target, port, &st.local_secret, force)?;',1),
('cx_start_force_bo_gio','g23','io.stop_bridge(&bridge, old_port, &now.local_secret, opts.force)?;','let mut target = bridge.clone(); if opts.force { target.start.clear(); } io.stop_bridge(&target, old_port, &now.local_secret, opts.force)?;',1),
('cx_cho_em_theo_ten','g21','while is_ours(p, &BRIDGE_IMAGES)? {','while is_ours(&Proc { pid, ..Default::default() }, &BRIDGE_IMAGES)? {',1),
('cx_ghi_de_tunnel_chi_so_pid','g23','st.tunnel() == seen;','st.tunnel_pid == seen.pid;',1),
('cx_ban_ghi_cua_minh_chi_so_pid','g23','Ok(st) if st.tunnel() != me =>','Ok(st) if st.tunnel_pid != me.pid =>',1),
('cx_bo_boot_id_khi_so','g22','Ok(p.start == seen.start)','Ok(p.start.rsplit(\':\').next() == seen.start.rsplit(\':\').next())',1),
('cx_tat_chinh_minh','g22','if p.pid != std::process::id() && is_ours(p, names)? {','if is_ours(p, names)? {\n        assert_ne!(p.pid, std::process::id(), "would signal caller");',1),
('cx_pid0','g22','    if pid == 0 {\n        return Ok(None);\n    }\n    seen_in','    if pid == 0 {\n        return Ok(Some(Seen { image: Some("node".into()), start: String::new() }));\n    }\n    seen_in',1),
# khong ro thi giu nguyen
('kr_thieu_gio_la_het','g22','Ok(Some(seen)) if seen.start.is_empty() => unknown("its start cannot be read".into()),','Ok(Some(seen)) if seen.start.is_empty() => Ok(false),',1),
('kr_thieu_gio_la_cua_minh','g22','Ok(Some(seen)) if seen.start.is_empty() => unknown("its start cannot be read".into()),','Ok(Some(seen)) if seen.start.is_empty() => Ok(true),',1),
('kr_loi_doc_la_het','g22','Err(why) => unknown(why),','Err(why) => { let _ = unknown(why); Ok(false) }',1),
('kr_stat_loi_la_het','g22','Err(e) => return Err(e.to_string()),','Err(_) => return Ok(None),',1),
('kr_esrch_la_khong_ro','g22',' || e.raw_os_error() == Some(ESRCH)',' || e.raw_os_error() == Some(ESRCH + 900)',1),
('kr_win_moi_loi_la_het','g22','_ => Err(format!("Windows error {code}")),','_ => Ok(()),',1),
('kr_win_87_la_khong_ro','g22','_ if code == 87 => Ok(()),','_ if code == 88 => Ok(()),',1),
('kr_runs_mac_dinh_het','g22','_ => code.map(|c| c == STILL_ACTIVE),','_ => Some(code == Some(STILL_ACTIVE)),',1),
('kr_status','g25','json!(io.running(&st.tunnel(), &TUNNEL_IMAGES).ok())','json!(io.running(&st.tunnel(), &TUNNEL_IMAGES).unwrap_or(false))',1),
('kr_nhan_lai','g25','        io.warn(&e);\n        true\n','        io.warn(&e);\n        false\n',1),
('kr_nhan_lai_im','g25','        io.warn(&e);\n        true\n','        let _ = e;\n        true\n',1),

# r2: hoi hai vai, thu tu, du lieu cut
('gio_thieu_boot','g22','format!("linux:{}:{}", b.trim(), ticks)','{ let _ = b; format!("linux:{}", ticks) }',1),
('hai_vai_bridge_bo_gio','g23','Ok((bridge_runs(io, &st.bridge())?, ','Ok((bridge_runs(io, &Proc { pid: st.mcp_pid, ..Default::default() })?, ',1),
('hai_vai_tunnel_bo_gio','g23','io.running(&st.tunnel(), &TUNNEL_IMAGES)?))','io.running(&Proc { pid: st.tunnel_pid, ..Default::default() }, &TUNNEL_IMAGES)?))',1),
('hai_vai_bridge_nuot','g25','Ok((bridge_runs(io, &st.bridge())?, ','Ok((bridge_runs(io, &st.bridge()).unwrap_or(false), ',1),
('hai_vai_bridge_nuot_true','g25','Ok((bridge_runs(io, &st.bridge())?, ','Ok((bridge_runs(io, &st.bridge()).unwrap_or(true), ',1),
('hai_vai_tunnel_nuot','g25','io.running(&st.tunnel(), &TUNNEL_IMAGES)?))','io.running(&st.tunnel(), &TUNNEL_IMAGES).unwrap_or(false)))',1),
('start_khong_hoi_truoc','g25','    let (tried, _) = both_run(io, &before)?;','    let tried = bridge_runs(io, &before.bridge()).unwrap_or(false);',1),
('refresh_khong_hoi_truoc','g25','    let (_, tunnel_runs) = both_run(io, &st)?;','    let tunnel_runs = io.running(&st.tunnel(), &TUNNEL_IMAGES).unwrap_or(false);',1),
('refresh_direct_khong_hoi','g25','    let (_, tunnel_runs) = both_run(io, &st)?;','    let tunnel_runs = direct || both_run(io, &st)?.1;',1),
('tu_choi_khong_hoi','g25','    let (bridge, tunnel) = both_run(io, old)?;','    let (bridge, tunnel) = both_run(io, old).unwrap_or((false, false));',1),
('cho_nuot_khong_ro','g25','p.pid != std::process::id() && io.running(p, names)? {','p.pid != std::process::id() && io.running(p, names).unwrap_or(false) {',1),
('cho_hinh_dang','g24','looks == 50','looks == 25',1),
('start_cho_host_sau_tunnel','g26','        wait_for_end(io, &bridge, &BRIDGE_IMAGES)?;\n    }','    }',1),
('start_nuot_loi_cho_host','g26','        wait_for_end(io, &bridge, &BRIDGE_IMAGES)?;\n    }','        let _ = wait_for_end(io, &bridge, &BRIDGE_IMAGES);\n    }',1),
('start_khong_cho_tunnel','g26','        wait_for_end(io, &tunnel, &TUNNEL_IMAGES)?;\n    }','    }',1),
('start_khong_nhuong','g26','    if !reusable && bridge_runs(io, &now.bridge())? {','    if false {',1),
('start_nhuong_chi_so_pid','g26','!reusable && bridge_runs','!reusable && now.mcp_pid != bridge.pid && bridge_runs',1),
('stop_khong_cho_bridge','g24','    wait_for_end(io, &bridge, &BRIDGE_IMAGES)?;\n    let forgotten','    let forgotten',1),
('stop_bo_loi_bridge','g24','    wait_for_end(io, &bridge, &BRIDGE_IMAGES)?;\n    let forgotten','    let _ = wait_for_end(io, &bridge, &BRIDGE_IMAGES);\n    let forgotten',1),
('stop_khong_cho_tunnel','g24','    wait_for_end(io, &tunnel, &TUNNEL_IMAGES)?;\n    let st','    let st',1),
('stop_bo_loi_tunnel','g24','    wait_for_end(io, &tunnel, &TUNNEL_IMAGES)?;\n    let st','    let _ = wait_for_end(io, &tunnel, &TUNNEL_IMAGES);\n    let st',1),
('stop_khong_nhuong','g26','    if bridge_runs(io, &forgotten.bridge())? {','    if false {',1),
('stop_nhuong_chi_so_pid','g26','    if bridge_runs(io, &forgotten.bridge())? {','    if forgotten.mcp_pid != bridge.pid && bridge_runs(io, &forgotten.bridge())? {',1),
('stop_tunnel_doc_truoc','g26','let tunnel = forgotten.tunnel();','let tunnel = st.tunnel();',1),
('boot_rong','g22','.filter(|b| b.trim().len() == 36)','',1),
('stat_cut_la_het','g22','image_from_stat(&stat).ok_or("its stat is incomplete")?;','match image_from_stat(&stat) { Some(x) => x, None => return Ok(None) };',1),
('ticks_khong_kiem','g22','fields.nth(1)?.parse().ok()?','fields.nth(1)?.parse().unwrap_or(0)',1),
('khong_ten_la_het','g22','None => unknown("its name cannot be read".into()),','None => Ok(false),',1),
('win_ten_khac_la_khong_ro','g22','Some(image) if !image.is_empty() && !is_called(image, names) => Ok(()),','Some(image) if !image.is_empty() && !is_called(image, names) && code == 0 => Ok(()),',1),
('win_ten_rong_la_khac','g22','Some(image) if !image.is_empty() && !is_called','Some(image) if !is_called',1),
('ten_host','g22','names.contains(&image.strip_suffix','!image.starts_with("dkmt-hostd") && names.contains(&image.strip_suffix',1),
('ten_tunnel','g22','names.contains(&image.strip_suffix','!image.starts_with("devtunnel") && names.contains(&image.strip_suffix',1),
('bo_huong_dan','g22','unless it is ours, set its PID in the state file to 0','unless it is ours, end it',1),
('gio_gia','g22','.map(|seen| seen.start).unwrap_or_default() }','.map(|seen| seen.start).unwrap_or_else(|| "unknown".into()) }',1),
('tat_nuot_khong_ro','g22','if p.pid != std::process::id() && is_ours(p, names)? {','if p.pid != std::process::id() && is_ours(p, names).unwrap_or(false) {',1),
('dung_em_nuot_khong_ro','g22','if pid == std::process::id() || !is_ours(p, &BRIDGE_IMAGES)? {','if pid == std::process::id() || !is_ours(p, &BRIDGE_IMAGES).unwrap_or(false) {',1),
('nhan_lai_1_giay','g25','true\n    }) {\n        return io.pause(Duration::from_secs(5));','true\n    }) {\n        return io.pause(Duration::from_secs(1));',1),
('doc_lai_host_nuot','g25','if !tried && bridge_runs(io, &now.bridge())? {','if !tried && bridge_runs(io, &now.bridge()).unwrap_or(false) {',1),
('start_tat_tunnel_nuot','g25','        io.kill(&tunnel, &TUNNEL_IMAGES)?;\n        wait','        let _ = io.kill(&tunnel, &TUNNEL_IMAGES);\n        wait',1),
('stop_tat_tunnel_nuot','g25','    io.kill(&tunnel, &TUNNEL_IMAGES)?;\n    wait','    let _ = io.kill(&tunnel, &TUNNEL_IMAGES);\n    wait',1),
# r3
('start_doc_tep_hai_lan','g26','        tunnel = now.tunnel();','        tunnel = read_state(io, path)?.unwrap_or_default().tunnel();',1),
('cho_em_nuot','g21','    while is_ours(p, &BRIDGE_IMAGES)? {','    while is_ours(p, &BRIDGE_IMAGES).unwrap_or(false) {',1),
('cho_em_nuot_true','g21','    while is_ours(p, &BRIDGE_IMAGES)? {','    while is_ours(p, &BRIDGE_IMAGES).unwrap_or(true) {',1),
('status_sai_vai','g23','json!(io.running(&st.tunnel(), &TUNNEL_IMAGES).ok())','json!(io.running(&st.tunnel(), &BRIDGE_IMAGES).ok())',1),
('start_host_moi_nuot','g26','!reusable && bridge_runs(io, &now.bridge())?','!reusable && bridge_runs(io, &now.bridge()).unwrap_or(false)',1),
('stop_host_moi_nuot','g26','if bridge_runs(io, &forgotten.bridge())? {','if bridge_runs(io, &forgotten.bridge()).unwrap_or(false) {',1),
('stop_host_moi_nuot_true','g26','if bridge_runs(io, &forgotten.bridge())? {','if bridge_runs(io, &forgotten.bridge()).unwrap_or(true) {',1),
('luong_mac_dinh','g22','fields.next()?.parse().ok()?','fields.next()?.parse().unwrap_or(1)',1),
('boot_9_ky_tu','g22','b.trim().len() == 36','b.trim().len() >= 9',1),
('stat_khong_can_het_dong','g22',"stat.strip_suffix('\\n')?.split_once",'stat.split_once',1),
('ten_rong_la_ten','g22','Some(name).filter(|n| !n.is_empty())','Some(name)',1),
('refresh_hoi_health_truoc','g25','    let (_, tunnel_runs) = both_run(io, &st)?;','    let _ = io.health(port, &st.local_secret);\n    let (_, tunnel_runs) = both_run(io, &st)?;',1),
('start_direct_khong_hoi','g25','    let (tried, _) = both_run(io, &before)?;','    let (tried, _) = if before.is_direct() { (false, false) } else { both_run(io, &before)? };',1),
('cho_khong_deu','g24','looks += 1;\n        io.pause(Duration::from_millis(100));','looks += 1;\n        io.pause(Duration::from_millis(if looks % 2 == 0 { 150 } else { 50 }));',1),
('dung_em_chinh_minh','g22','    if pid == std::process::id() || !is_ours(p, &BRIDGE_IMAGES)? {','    if !is_ours(p, &BRIDGE_IMAGES)? {',1),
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
