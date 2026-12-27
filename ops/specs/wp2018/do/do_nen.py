"""python do_nen.py <kho> <B>: phần TĨNH của "B hợp lệ" ở đặc tả wp2018, so với nền lúc soạn. rc 0 khi khớp.
Khoá trọn mọi hàm mà mục tiêu và phép đo dựa vào, cộng dòng đột biến khong_chup_prompt."""
import ast, subprocess, sys
kho, B = sys.argv[1:3]; S = "00e522e5defaf43051eb945a68da48f20251bb0f"
TEN = {"launcher.py": ("lenh_run", "_ghi_so"),
       "launcher_test.py": ("ca", "TinHieuChotCa", "bang", "chot_tu_ca_khac", "cham_mot_ca", "ket_luan_mutant", "chay_dot_bien", "chay_bo_ca", "mo_ta_loi", "kiem_registry", "_r1757_thay", "t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con", "r16_consumer_doc_dung_byte_va_trao_snapshot_cung_co_phai_DO")}
def phan(oid):
    ra = {}
    for tep, ten in TEN.items():
        t = subprocess.run(["git", "-C", kho, "show", f"{oid}:.claude/dev/{tep}"], check=True, capture_output=True).stdout.decode("utf-8")
        co = [n for n in ast.parse(t).body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in ten]
        if sorted(n.name for n in co) != sorted(ten): sys.exit(f"{oid} {tep}: thieu hay trung ham {set(ten) ^ {n.name for n in co}}")
        ra |= {f"{tep}::{n.name}": ast.get_source_segment(t, n) for n in co}
        if tep == "launcher_test.py":
            dau, cuoi = '    ("khong_chup_prompt",', '    ("prompt_sau_preflight_khong_rehash",'
            if t.count(dau) != 1 or t.count(cuoi) != 1: sys.exit("KHONG THAY DUNG MOT MOC dot bien")
            ra["dot bien"] = t[t.index(dau):t.index(cuoi)]
    return ra
a, b = phan(S), phan(B); lech = [k for k in a if a[k] != b[k]]
print(f"DO_NEN {len(a)} phan, lech={lech}"); sys.exit(1 if lech else 0)
