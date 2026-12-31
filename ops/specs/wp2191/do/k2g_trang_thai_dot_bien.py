"""Đột biến k2g_trang_thai.py, đo bằng k2g_trang_thai_test.py. Dòng áp chót: giờ UTC; dòng cuối `DOT_BIEN_TRANG_THAI: <giết>/<tổng>`."""
import datetime, subprocess, sys, tempfile
from pathlib import Path
goc = open('k2g_trang_thai.py').read()
DB = [("giai_ma_thay_the", 's = b.decode("utf-8")', 's = b.decode("utf-8", "replace")'),
      ("bo_crlf", 'return [d[:-1] if d.endswith("\\r") else d for d in ds]', 'return ds'),
      ("bo_traceback", 'd == "Traceback (most recent call last):" or ', ''),
      ("nhan_mien", ' or d.startswith("  MIỄN") or d.startswith("  CẢNH BÁO")', ''),
      ("dat_khong_neo_h", 'du_o == [f"ĐỦ ĐIỀU KIỆN MERGE trên {h}"]', 'len(du_o) == 1'),
      ("dat_bo_thieu", 'and not thieu_o and not thieu_e \\\n                and not any', 'and not any'),
      ("chan_bo_dem_thieu", 'len(thieu_e) == 1 and thieu_e[0]', 'thieu_e and thieu_e[-1]'),
      ("chan_bo_dong_cuoi", 'and cuoi and cuoi[-1] == "CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2 CI":', ':'),
      ("chan_bo_thieu_o", 'if not du_o and not thieu_o and len', 'if not du_o and len'),
      ("chan_kem_du", 'if not du_o and not thieu_o and len', 'if not thieu_o and len'),
      ("rc_khac_la_chan", '    raise CliSapDo(f"rc {rc} ngoài tập đóng")', '    return ("chan", "")')]
giet = 0
for ten, a, b in DB:
    assert goc.count(a) == 1, ten
    d = Path(tempfile.mkdtemp()); (d / 'k2g_trang_thai.py').write_text(goc.replace(a, b))
    p = subprocess.run([sys.executable, 'k2g_trang_thai_test.py', str(d / 'k2g_trang_thai.py')], capture_output=True, text=True)
    sai = [l.split()[0] for l in p.stdout.splitlines() if " SAI " in l]
    giet += p.returncode != 0 and bool(sai)
    print(f"{ten} rc={p.returncode} sai={sai}{' ' + p.stderr[-200:] if not sai else ''}")
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"DOT_BIEN_TRANG_THAI: {giet}/{len(DB)}")
sys.exit(0 if giet == len(DB) else 1)
