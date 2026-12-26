"""python do_nen.py <kho> <B>: phần TĨNH của "B hợp lệ" ở đặc tả wp1932. rc 0 khi khớp.
Phần còn lại của launcher.py được phép đổi; khi ấy đặc tả đòi đo lại hành vi trên B."""
import ast, subprocess, sys
kho, B = sys.argv[1:3]; S = "61bb087cfd8093b0608a593950b44782b7f77bdc"
TEP = (".claude/dev/agy_route.py", ".claude/dev/agy_route_test.py", ".claude/dev/launcher_agy_test.py", "docs/GOI_AGENT_DA_NEN.md",
       ".claude/dev/launcher_agy_run_test.py", ".claude/dev/launcher_agy_api_test.py", "ops/cloud_agent_creds.py", "scripts/tl_core/agent_creds_id.py")
g = lambda *a: subprocess.run(["git", "-C", kho, *a], check=True, capture_output=True).stdout
def muc(oid):
    """Mọi hàm và phép gán mức module của launcher.py có `agy` trong tên, cùng `_ten_lenh_chuan`."""
    cay, ra = ast.parse(g("show", f"{oid}:.claude/dev/launcher.py")), {}
    for n in cay.body:
        ten = [n.name] if hasattr(n, "name") else [t.id for t in getattr(n, "targets", [getattr(n, "target", None)]) if isinstance(t, ast.Name)]
        for t in ten:
            if "agy" in t.lower() or "antigravity" in t.lower() or t == "_ten_lenh_chuan": ra[t] = ast.dump(n)
    return ra
lech = [t for t in TEP if g("show", f"{S}:{t}") != g("show", f"{B}:{t}")]
a, b = muc(S), muc(B); lech += [f"launcher.py::{t}" for t in sorted(a.keys() | b.keys()) if a.get(t) != b.get(t)]
print(f"DO_NEN {len(TEP)} tep, {len(a)} muc launcher, lech={lech}"); sys.exit(1 if lech or not a else 0)
