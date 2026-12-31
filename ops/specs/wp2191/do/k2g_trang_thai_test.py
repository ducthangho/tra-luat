"""Tự kiểm k2g_trang_thai.py (helper M3) trên bộ ba (rc, out, err) dựng tay, gồm sáu phản chứng của review wp2191 lượt 2 F07.
Dùng: python3 k2g_trang_thai_test.py <đường dẫn k2g_trang_thai.py>. Hai dòng cuối: giờ UTC, rồi `TRANG_THAI_TEST: <đạt>/<tổng>`."""
import datetime, importlib.util, sys
sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location("tt", sys.argv[1]); tt = importlib.util.module_from_spec(sp); sp.loader.exec_module(tt)
H = "c" * 40
MSG = "  THIẾU  K2 CI: .github/workflows/ci.yml: tệp workflow đã đổi trên master (aaaaaaaaaaaa) ngoài tổ tiên của cccccccccccc — cần cập nhật nhánh và chạy lại CI"
KDD = "  THIẾU  K2 CI: KHÔNG ĐO ĐƯỢC: K2 từ chối biến môi trường GIT_DIR"
CUOI = "CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2 CI"
OK_OUT = f"  ĐẠT  K1 hiệu lực M10\nĐỦ ĐIỀU KIỆN MERGE trên {H}\n"
def b(s): return s.encode("utf-8")
CA = [  # tên, rc, out, err, kỳ vọng ("dat"/"chan"/"kdd" hay "SAP")
    ("dat_dung", 0, b(OK_OUT), b""),
    ("chan_dung", 12, b("  ĐẠT  K1\n"), b(f"{MSG}\n{CUOI}\n")),
    ("kdd_dung", 12, b(""), b(f"{KDD}\n{CUOI}\n")),
    ("chan_crlf", 12, b(""), b(f"{MSG}\r\n{CUOI}\r\n")),
    ("dat_crlf", 0, b(OK_OUT.replace("\n", "\r\n")), b"")]
SAP = [
    ("k2_sang_stdout", 12, b(MSG + "\n"), b(CUOI + "\n")),
    ("k2_ca_hai_luong", 12, b(MSG + "\n"), b(f"{MSG}\n{CUOI}\n")),
    ("utf8_hong", 12, b"", b(MSG)[:-3] + b"\xff\n" + b(CUOI)),
    ("traceback", 12, b"", b("Traceback (most recent call last):\n" + MSG + "\n" + CUOI + "\n")),
    ("rc_am_rong", -15, b"", b""),
    ("rc_2_rong", 2, b"", b""),
    ("them_k0", 12, b"", b(f"  THIẾU  K0 GitHub: lệch\n{MSG}\n{CUOI}\n")),
    ("dat_co_mien", 0, b(f"ĐỦ ĐIỀU KIỆN MERGE (CÓ MIỄN: K2) trên {H}\n"), b("  MIỄN  K2: neo H\n")),
    ("dat_sai_h", 0, b(f"ĐỦ ĐIỀU KIỆN MERGE trên {'d' * 40}\n"), b""),
    ("dat_co_thieu", 0, b(OK_OUT), b(MSG + "\n")),
    ("chan_thieu_dong_cuoi", 12, b"", b(MSG + "\n")),
    ("chan_kem_du", 12, b(OK_OUT), b(f"{MSG}\n{CUOI}\n")),
    ("rc_12_khong_k2", 12, b"", b(f"  THIẾU  K3 review: x\nCHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K3 review\n")),
    ("canh_bao_k0", 0, b(OK_OUT), b(f"  CẢNH BÁO  K0 miễn: chưa xác minh\n"))]
KY = {"dat_dung": ("dat", None), "chan_dung": ("chan", MSG[16:]), "kdd_dung": ("kdd", KDD[16:]), "chan_crlf": ("chan", MSG[16:]),
      "dat_crlf": ("dat", None)}
dat = 0
for ten, rc, o, e in CA + SAP:
    try:
        kq = tt.phan_loai(rc, o, e, H)
    except tt.CliSapDo:
        kq = "SAP"
    except Exception as ex:  # noqa: BLE001
        kq = "LOI " + type(ex).__name__
    ky = KY.get(ten, "SAP")
    ok = kq == ky
    dat += ok
    print(f"{ten} {'DAT' if ok else 'SAI ' + repr(kq)}")
print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
print(f"TRANG_THAI_TEST: {dat}/{len(CA) + len(SAP)}")
sys.exit(0 if dat == len(CA) + len(SAP) else 1)
