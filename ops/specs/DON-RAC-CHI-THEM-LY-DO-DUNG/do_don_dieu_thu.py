"""Thử thước do_don_dieu.py: do_don_dieu_thu.py OPS MA_NEN. Mỗi dòng: một bản thử hay bộ ca bị làm hỏng, và mã thoát thước phải trả."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
OPS, NEN, THUOC = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(__file__).with_name("do_don_dieu.py").resolve()
CHOT = '        chot_them(td, p, loai == "worktree")\n'
GIU = '        try:\n            chot_them(td, p, loai == "worktree")\n        except Dung:\n            bn.them("thu_muc", p, "giu", head, "D8.neo")\n            return\n'
K8 = '            raise Dung(3, f"nhánh cục bộ {ten}'
HEAD = '    head = git_ra(p, "rev-parse", "HEAD").strip()\n    nhanh_cb'
TUOI = '    if con_moi(p):\n        bn.them("thu_muc", p, "giu", head, "D8.tuoi")'
DUNG_MAY = 'def dung_may(k, ten="c1", tu_nhanh="claude/wp7"):\n'
THU = (  # (tên, tệp sửa, gốc, thay, ca, mã thoát mong đợi)
    ("khong_hong_gi", None, "", "", "^(r2162[eg]|m13e)", 0),
    ("thu_muc_giu_roi_di_tiep", "don_rac.py", CHOT, GIU, "^r2162e", 3),
    ("nhanh_giu_roi_di_tiep", "don_rac.py", K8, "            continue\n" + K8, "^r2162g", 3),
    ("hoi_som_roi_di_tiep", "don_rac.py", HEAD, '    try:\n        chot_them(td, p, loai == "worktree")\n    except Dung:\n        return\n' + HEAD, "^r2162i", 3),
    ("bo_mot_chot_cu", "don_rac.py", TUOI, TUOI.replace("con_moi(p)", "False"), "^m13e", 3),
    ("dung_ngoai_danh_sach", "don_rac.py", "    kiem_guong(g)\n    for _", "    raise Dung(3, \"x\")\n    for _", "^m13e", 3),
    ("sai_ma_thoat", "don_rac.py", "    return 4 if bn.co_loi() else 0\n", "    return 4\n", "^m15", 3),
    ("ca_hong_truoc_loi_goi", "don_rac_test.py", DUNG_MAY, DUNG_MAY + "    raise OSError('dung ca hong')\n", "^(m13e|n14)", 4),
    ("khong_goi_lan_nao", None, "", "", "^khong_co_ca_nay", 4),
)


def mot(x):
    ten, tep, a, b, ca, mong = x
    with tempfile.TemporaryDirectory() as t:
        kho = Path(t, "k"); shutil.copytree(OPS, kho / "ops", ignore=shutil.ignore_patterns("specs", "land", "reviews", "leases", "__pycache__"))
        for d in (".claude", ".github"): (kho / d).symlink_to(OPS.parent / d)
        if tep:
            s = (kho / "ops" / tep).read_text(encoding="utf-8"); assert s.count(a) == 1, (ten, s.count(a)); (kho / "ops" / tep).write_text(s.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", THUOC, kho / "ops", NEN, ca], capture_output=True, text=True)
        return r.returncode == mong, ten, r.returncode, (r.stdout or r.stderr)[-260:].strip()


with ThreadPoolExecutor(4) as ex: kq = list(ex.map(mot, THU))
for ok, *x in kq: print("ok " if ok else "SAI", *x)
sys.exit(0 if all(x[0] for x in kq) else 1)
