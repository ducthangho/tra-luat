# Chay trong dkmt-hostd/ cua ban sao da ap ban-thu.patch; roi dat bien MUT=<ten> khi chay tep test.
# mot tep chay, dot bien chon bang bien MUT
p='src/supervisor.rs'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('fn same_process(','fn mu(n: &str) -> bool {\n    env::var("MUT").is_ok_and(|v| v == n)\n}\n\nfn same_process(')
r('        return p.start == *start;','        return p.start == *start || mu("bo_so_gio");')
r('if h.look().is_some_and(|seen| same_process(p, &seen, names)) {','if h.look().is_some_and(|seen| same_process(p, &seen, names)) || mu("tat_khong_kiem") {')
r('unsafe { TerminateProcess(self.0, 1) };','if !super::mu("khong_tat") { unsafe { TerminateProcess(self.0, 1) }; }')
r('win::Process::open(p.pid, win::PROCESS_TERMINATE)','win::Process::open(p.pid, if mu("thieu_quyen") { 0 } else { win::PROCESS_TERMINATE })')
r('if dated { format!("windows:{born}") }','if super::mu("gio_ket_thuc") { format!("windows:{ended}") } else if dated && !super::mu("gio_rong") { format!("windows:{born}") }')
r('(cfg!(windows) && stem.is_empty()) || names','(cfg!(windows) && stem.is_empty()) || mu("khong_hoi_ten") || names')
open(p,'w').write(s)
