"""python do_nen.py <kho> <B> <tai-lieu.patch>: phần TĨNH của "B hợp lệ" ở đặc tả wp1933. rc 0 khi khớp.
Khoá TRỌN tệp, không liệt kê ký hiệu: launcher.py đổi một byte là đỏ. Tài liệu thì khoá trọn mục Antigravity và đòi bản vá áp được."""
import hashlib, os, subprocess, sys, tempfile
kho, B, va = sys.argv[1:4]; S = "035c3a4fedb23b52ad1bf58d36a9c9afb9fe9554"; TL = "docs/GOI_AGENT_DA_NEN.md"
TEP = (".claude/dev/agy_route.py", ".claude/dev/agy_route_test.py", ".claude/dev/launcher_agy_test.py", ".claude/dev/launcher_agy_run_test.py",
       ".claude/dev/launcher_agy_api_test.py", ".claude/dev/launcher.py", "ops/cloud_agent_creds.py", "scripts/tl_core/agent_creds_id.py")
g = lambda *a: subprocess.run(["git", "-C", kho, *a], check=True, capture_output=True).stdout
def muc(oid):
    """Từ tiêu đề mục Antigravity tới hết mục Hợp đồng `launcher run`; mỗi mốc phải có đúng một."""
    t = g("show", f"{oid}:{TL}"); dau, cuoi = "\n## agy chỉ chạy đường subscription".encode(), "\n## Các chốt\n".encode()
    if t.count(dau) != 1 or t.count(cuoi) != 1: sys.exit(f"KHONG THAY MOC trong {TL} o {oid}")
    return t[t.index(dau):t.index(cuoi)]
lech = [t for t in TEP if g("show", f"{S}:{t}") != g("show", f"{B}:{t}")]
if muc(S) != muc(B): lech.append(TL + "::muc Antigravity")
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, *TL.split("/")); os.makedirs(os.path.dirname(p)); open(p, "wb").write(g("show", f"{B}:{TL}"))
    r = subprocess.run(["git", "apply", os.path.abspath(va)], cwd=td, capture_output=True, env=dict(os.environ, GIT_CEILING_DIRECTORIES=os.path.dirname(td)))
    if r.returncode: lech.append("tai-lieu.patch khong ap duoc")
    sau = hashlib.sha256(open(p, "rb").read()).hexdigest()
print(f"DO_NEN {len(TEP)} tep, lech={lech}, tai lieu sau va={sau}"); sys.exit(1 if lech else 0)
