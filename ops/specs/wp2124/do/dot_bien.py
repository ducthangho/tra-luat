"""Đột biến kiem_than.py: mỗi đột biến gỡ hay nới đúng một chốt; ma trận `--tu-thu` phải ĐỎ (rc khác 0) với từng cái.

Dùng: python3 -I dot_bien.py   (chạy trên bản sao trong thư mục tạm, không ghi vào tệp thật)
In mỗi dòng `GIET <tên> <ca đỏ>` hay `SONG <tên>`; dòng cuối `TONG: <giết>/<tổng>`; rc 0 khi mọi đột biến bị giết.
"""
import pathlib
import subprocess
import sys
import tempfile

GOC = pathlib.Path(__file__).with_name("kiem_than.py")

DB = [
    ("lui_toi_da_2", "if lui > 3:", "if lui > 2:"),
    ("lui_toi_da_1", "if lui > 3:", "if lui > 1:"),
    ("lui_toi_da_0", "if lui > 3:", "if lui > 0:"),
    ("bo_chot_cr", 'if "\\r" in than:', "if False:"),
    ("tab_khong_la_khoang_trang", 'd.lstrip("`").strip(" \\t") == ""', 'd.lstrip("`").strip(" ") == ""'),
    ("bo_phan_duoi_rao", 'return d.lstrip("`").strip(" \\t") == ""', "return True"),
    ("nhan_dau_nga", 'if not d.startswith("```"):\n        return False\n    return d.lstrip("`")',
     'if not d.startswith(("```", "~~~")):\n        return False\n    return d.lstrip("`~")'),
    ("bo_chot_dong_cuoi", "if k != len(dong) - 1:", "if False:"),
    ("bo_chot_dung_ba_backtick", "if dong[k] != DONG:", "if False:"),
    ("bo_chot_dong_mo", "if not truoc.startswith(MO):", "if False:"),
    ("bo_chot_mapping", "if not isinstance(d, dict):", "if False:"),
    ("ngoai_pham_vi_thanh_dat", 'return None, "không kết bằng chữ ký: mục không áp"', 'return True, "x"'),
    ("nhan_chu_ky_hai_lf", 'elif than.endswith(CHU_KY):', 'elif than.endswith(CHU_KY[1:]):'),
]


def main():
    goc = GOC.read_text(encoding="utf-8")
    giet = 0
    with tempfile.TemporaryDirectory() as tmp:
        for ten, cu, moi in DB:
            if goc.count(cu) != 1:
                print(f"LOI {ten}: chuỗi gốc xuất hiện {goc.count(cu)} lần")
                return 2
            p = pathlib.Path(tmp) / f"kiem_than_{ten}.py"
            p.write_text(goc.replace(cu, moi), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", "-B", str(p), "--tu-thu"], capture_output=True, text=True)
            do = [ln.split()[2].rstrip(":") for ln in r.stdout.splitlines() if ln.startswith("KHONG DAT")]
            if r.returncode != 0 and do:
                giet += 1
                print(f"GIET {ten} {','.join(do)}")
            else:
                print(f"SONG {ten} rc={r.returncode}")
    print(f"TONG: {giet}/{len(DB)}")
    return 0 if giet == len(DB) else 1


if __name__ == "__main__":
    sys.exit(main())
