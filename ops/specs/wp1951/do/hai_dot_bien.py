"""python hai_dot_bien.py <gốc checkout>: chạy đúng máy đột biến của launcher_test.py, chỉ với các đột biến lấy t56 làm đích."""
import importlib.util, sys
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode = True
p = Path(sys.argv[1]).resolve() / ".claude" / "dev" / "launcher_test.py"; sys.path.insert(0, str(p.parent))
sp = importlib.util.spec_from_file_location("launcher_test", p); t = importlib.util.module_from_spec(sp); sys.modules["launcher_test"] = t; sp.loader.exec_module(t)
loc = [x for x in t.DOT_BIEN if any(c.startswith("t56_") for c in x[2])]; print("chon", [x[0] for x in loc])
with patch.dict(t.chay_dot_bien.__globals__, {"DOT_BIEN": loc, "DOT_BIEN_HARNESS": [], "DOT_BIEN_HOOK": []}): kq = t.chay_dot_bien()
print("HAI_DOT_BIEN", len(loc), kq); sys.exit(0 if loc and kq == (0, 0) else 1)
