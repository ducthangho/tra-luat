# mot tep chay, dot bien chon bang bien MUT
p='src/supervisor.rs'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('fn judge(','fn mu(n: &str) -> bool {\n    env::var("MUT").is_ok_and(|v| v == n)\n}\n\nfn judge(')
r('Ok(p.start == seen.start)','Ok(p.start == seen.start || mu("bo_so_gio"))')
r('if judge(p, h.look(), names)? =>','if judge(p, h.look(), names)? || mu("tat_khong_kiem") =>')
r('if p.pid == std::process::id() || !is_ours(p, names)? {','if p.pid == std::process::id() || (!is_ours(p, names)? && !mu("tat_khong_kiem")) {')
r('unsafe { TerminateProcess(self.0, 1) };','if !super::mu("khong_tat") { unsafe { TerminateProcess(self.0, 1) }; }')
r('win::Process::open(p.pid, win::PROCESS_TERMINATE, names)','win::Process::open(p.pid, if mu("thieu_quyen") { 0 } else { win::PROCESS_TERMINATE }, names)')
r('if dated { format!("windows:{born}") }','if super::mu("gio_ket_thuc") { format!("windows:{ended}") } else if dated && !super::mu("gio_rong") { format!("windows:{born}") }')
r('(cfg!(windows) && image.is_empty()) || is_called','(cfg!(windows) && image.is_empty()) || mu("khong_hoi_ten") || is_called')
r('_ if code == 87 => Ok(()),','_ if code == 87 && !mu("het_la_khong_ro") => Ok(()),')
r('e.pid != pid {','e.pid != pid && !super::mu("liet_ke_dong_dau") {')
open(p,'w').write(s)
