"""Đo nền #2022: gọi _nap_helper_b1 của agy_route trên một clone sạch, liệt kê tệp mới trong cây."""
import importlib.util, os, subprocess, sys
from pathlib import Path
goc = Path(sys.argv[1]).resolve()
def cay():
    return {str(p.relative_to(goc)) for p in goc.rglob("*") if ".git" not in p.parts}
truoc = cay()
sys.dont_write_bytecode = True  # harness: nạp agy_route không ghi (thật ra nó chạy như __main__)
spec = importlib.util.spec_from_file_location("agy_route_do", goc / ".claude/dev/agy_route.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
sau_nap_route = cay() - truoc
sys.dont_write_bytecode = bool(int(sys.argv[2])) if len(sys.argv) > 2 else False
m._nap_helper_b1()
moi = sorted(cay() - truoc)
print("dont_write_bytecode=", sys.dont_write_bytecode)
print("moi_sau_nap_agy_route:", sorted(sau_nap_route))
print("moi_sau__nap_helper_b1:", moi)
print("KET_QUA:", "GHI_WORKSPACE" if any("ops/__pycache__" in x for x in moi) else "SACH")
