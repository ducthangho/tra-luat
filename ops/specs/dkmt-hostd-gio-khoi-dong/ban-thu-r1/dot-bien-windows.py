# mot tep chay cho Windows, dot bien chon bang bien MUT
import sys
p=sys.argv[1]; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('#[cfg(windows)]\nfn process_start(','fn mu(n: &str) -> bool {\n    env::var("MUT").is_ok_and(|v| v == n)\n}\n\n#[cfg(windows)]\nfn process_start(')
r('if !start.is_empty() && !now.is_empty() && *start != now {','if !start.is_empty() && !now.is_empty() && *start != now && !mu("khong_loc") {')
r('format!("windows:{}", born)','format!("windows:{}", if mu("gio_ket_thuc") { ended } else if mu("gio_cpu") { user } else { born })')
r('if read { format!','if read && !mu("khong_doc_gio") || mu("bo_ket_qua") { format!')
r('let h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);\n        !h','let h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, 0, if mu("pid_cua_minh") { std::process::id() } else { pid });\n        !h')
r('(st.tunnel_pid, st.tunnel_start_id) = (pid, process_start(pid));','(st.tunnel_pid, st.tunnel_start_id) = (pid, if mu("tunnel_gio_rong") { String::new() } else { process_start(pid) });')
open(p,'w').write(s)
