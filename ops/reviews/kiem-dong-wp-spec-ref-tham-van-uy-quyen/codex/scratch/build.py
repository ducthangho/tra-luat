from pathlib import Path
import subprocess
def base(path):
    return subprocess.check_output(["git","-C","w","show","cc8e782:.claude/dev/"+path])
new='''def _kiem_spec_ref(root: Path, ls: dict):
    if "spec_ref" not in ls:
        return None
    src = "refs/remotes/origin/master:ops/kiem_dong_wp_gate.py"
    try:
        rc, b = _git_do(root, "--no-replace-objects", "cat-file", "blob", src)
        if rc or not b:
            raise OSError
        ns = {"__name__": "_bo_thu_d4", "__file__": src}
        exec(compile(b, src, "exec", dont_inherit=True), ns)
        doc, do, kdd = ns["doc_dac_ta"], ns["Do"], ns["KhongDoDuoc"]
        if (not callable(doc) or not all(issubclass(k, Exception) for k in (do, kdd))
                or issubclass(do, kdd) or issubclass(kdd, do)):
            raise TypeError
    except (Exception, SystemExit) as ex:
        return f"D4 spec_ref: KHÔNG ĐO ĐƯỢC: không nạp được bộ thu ({type(ex).__name__})"
    try:
        if not isinstance(doc(root, ls, None, None, None), bytes):
            raise TypeError
    except do as ex:
        return f"D4 spec_ref: {ex.ma}: {ex.ly_do}"
    except kdd as ex:
        return f"D4 spec_ref: KHÔNG ĐO ĐƯỢC: {ex.ma}: {ex.ly_do}"
    except Exception as ex:
        return f"D4 spec_ref: KHÔNG ĐO ĐƯỢC: loi_bat_ngo: {type(ex).__name__}"
    return None


'''
call='''        if (loi_ref := _kiem_spec_ref(root, ls)) is not None:
            thieu.append(loi_ref)
'''
s=base("packet_loop.py").decode()
for key,add in [('def cmd_kiem_dong_wp(',new),('        _d2b(root, bb, thieu)\n',call)]:
    assert s.count(key)==1
    s=s.replace(key,add+key)
Path("scratch/bin/launcher.py").write_bytes(base("launcher.py"))
Path("scratch/bin/packet_loop.py").write_bytes(s.encode())
print("built helper + call", len(new.splitlines()),len(call.splitlines()))
