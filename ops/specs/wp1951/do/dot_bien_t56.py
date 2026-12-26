"""python dot_bien_t56.py <gốc checkout>: chạy đúng máy đột biến của launcher_test.py, chỉ với các đột biến lấy t56 làm đích; tập ấy phải đúng là khong_chup_prompt với đích t56 và r16."""
import importlib.util, sys
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode = True
p = Path(sys.argv[1]).resolve() / ".claude" / "dev" / "launcher_test.py"; sys.path.insert(0, str(p.parent))
sp = importlib.util.spec_from_file_location("launcher_test", p); t = importlib.util.module_from_spec(sp); sys.modules["launcher_test"] = t; sp.loader.exec_module(t)
MONG = {"khong_chup_prompt": ["t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con", "r16_consumer_doc_dung_byte_va_trao_snapshot_cung_co_phai_DO"]}
loc = [x for x in t.DOT_BIEN if any(c.startswith("t56_") for c in x[2])]; dich = {x[0]: list(x[2]) for x in loc}; print("chon", dich)
with patch.dict(t.chay_dot_bien.__globals__, {"DOT_BIEN": loc, "DOT_BIEN_HARNESS": [], "DOT_BIEN_HOOK": []}): kq = t.chay_dot_bien()
print("DOT_BIEN_T56", len(loc), kq); sys.exit(0 if dich == MONG and kq == (0, 0) else 1)
