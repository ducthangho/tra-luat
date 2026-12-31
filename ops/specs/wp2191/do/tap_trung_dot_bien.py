"""Đột biến chính tap_trung.py r3, đo bằng tap_trung_test.py: mỗi đột biến phải làm bộ tự kiểm đỏ (rc khác 0, ít nhất một kịch bản SAI).
Dùng: python3 tap_trung_dot_bien.py (chạy trong thư mục chứa hai tệp). Dòng cuối: giờ UTC; dòng trước: `DOT_BIEN_RUNNER: <giết>/<tổng>`."""
import datetime, subprocess, sys, tempfile
from pathlib import Path
goc = open('tap_trung.py').read()
DB = [("nhan_moi_str_bat_ky", 'if not (loai[t] == "GIET" and type(v) is str and v.startswith("ChotWp2191: (" + repr(t) + ",")):', 'if v is None:'),
      ("tien_to_khong_dau_phay", 'v.startswith("ChotWp2191: (" + repr(t) + ",")', 'v.startswith("ChotWp2191: ")'),
      ("bo_kiem_doi_chung", '                if t in ket and ket[t] is not None:\n                    bao("DOI_CHUNG_CHET", ten, t)', '                pass'),
      ("ky_vong_tap_con", '        if set(kv["ca"]) != can_nen:', '        if not set(kv["ca"]) <= can_nen:'),
      ("bo_kiem_thieu_id_mut", '            for t in sorted(can - set(ket)):\n                bao("THIEU_ID", ten, t)', '            pass'),
      ("cu_nhan_bo_qua", 'if loai[t] not in ("GIET", "TIN_DUNG_GIA"):', 'if loai[t] == "SONG":'),
      ("phan_loai_bang_module_goc", 'loai = {t: suite._phan_loai_giet(ket.get(t)) for t in dich}', 'loai = {t: m._phan_loai_giet(ket.get(t)) for t in dich}'),
      ("do_san_nhan_moi_ket_cuc", 'if set(loai.values()) == {"GIET"}:', 'if set(loai.values()) != {"SONG"}:'),
      ("bo_loi_nhom", '            bao("LOI_NHOM", ten)', '            pass'),
      ("bo_kiem_bang_a", '            bao("LECH_KY_VONG", "bang_a",', '            print("LECH_KY_VONG", "bang_a",'),
      ("bo_tieu_chi", '                bao("THIEU_TIEU_CHI", c)', '                pass'),
      ("nap_qua_pyc", '    exec(compile(duong.read_text(encoding="utf-8"), str(duong), "exec"), mod.__dict__)', '    import importlib.util as iu; sp = iu.spec_from_file_location(ten, duong); sys.dont_write_bytecode = False; sp.loader.exec_module(mod)'),
      ("bo_neo", '                bao("MAT_NEO", ten)\n                continue', '                continue')]
giet = 0
for ten, a, b in DB:
    assert goc.count(a) == 1, ten
    d = Path(tempfile.mkdtemp()); (d / 'tap_trung.py').write_text(goc.replace(a, b))
    p = subprocess.run([sys.executable, 'tap_trung_test.py', str(d / 'tap_trung.py')], capture_output=True, text=True)
    sai = [l.split()[0] for l in p.stdout.splitlines() if l.endswith(" SAI")]
    giet += p.returncode != 0 and bool(sai)
    print(f"{ten} rc={p.returncode} sai={sai}")
print(f"DOT_BIEN_RUNNER: {giet}/{len(DB)}")
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
sys.exit(0 if giet == len(DB) else 1)
