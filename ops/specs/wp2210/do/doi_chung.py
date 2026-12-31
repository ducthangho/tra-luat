"""wp2210 r3: đo một đối chứng dưới đúng một đột biến (F38 lượt 1, 2; F40 lượt 2).
Dùng (ở gốc clone sạch của H, core.abbrev 7): python3 doi_chung.py <tên đột biến> <ca đối chứng> <ca đích>
                                         hoặc: python3 doi_chung.py --tu-kiem
Áp các cặp (tìm, thay) của MUTANTS[<tên>] lên BẢN SAO packet_loop.py trong một thư mục tạm tự dọn (mỗi mỏ neo phải xuất hiện đúng
một lần), gọi chay_suite của bộ test gốc trên bản sao, chỉ cho hai ca; lượt nền chạy cùng hai ca trên bản gốc. Mỗi kết quả phân loại
bằng _phan_loai_giet của bộ test, sau khi kiểm ID có mặt trong kết quả. rc 0 khi và chỉ khi: nền cả hai ca SONG; dưới đột biến đối
chứng SONG và ca đích GIET. BO_QUA, TIN_DUNG_GIA, thiếu ID đều là rc 1. --tu-kiem chạy hàm kết luận trên các kết quả dựng sẵn."""
import datetime, shutil, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
DEV = Path(".claude/dev").resolve()
sys.path.insert(0, str(DEV))
import packet_loop_test_manh as M
T = M.nap(DEV)
VANG = "VẮNG"

def loai(ket, t):
    return T._phan_loai_giet(ket[t]) if t in ket else VANG

def ket_luan(nen, db, doi_chung, dich):
    n = (loai(nen, doi_chung), loai(nen, dich)); d = (loai(db, doi_chung), loai(db, dich))
    return (0 if n == ("SONG", "SONG") and d == ("SONG", "GIET") else 1), n, d

def tu_kiem():
    a, b = "a", "b"
    ca = [("dung", {a: None, b: None}, {a: None, b: "AssertionError: x"}, 0),
          ("doi_chung_chet", {a: None, b: None}, {a: "AssertionError: x", b: "AssertionError: y"}, 1),
          ("dich_bo_qua", {a: None, b: None}, {a: None, b: T.BoQua("x")}, 1),
          ("dich_tin_dung_gia", {a: None, b: None}, {a: None, b: T._TinDungGia("x")}, 1),
          ("dich_vang", {a: None, b: None}, {a: None}, 1),
          ("dich_song", {a: None, b: None}, {a: None, b: None}, 1),
          ("nen_do", {a: None, b: "AssertionError: x"}, {a: None, b: "AssertionError: y"}, 1),
          ("nen_vang", {a: None}, {a: None, b: "AssertionError: y"}, 1)]
    sai = 0
    for ten, nen, db, mong in ca:
        rc = ket_luan(nen, db, a, b)[0]; sai += rc != mong
        print(f"TU_KIEM {ten}: rc={rc} mong={mong} {'ok' if rc == mong else 'SAI'}")
    print(f"TU_KIEM: {len(ca) - sai}/{len(ca)}"); return 0 if not sai else 1

def luot(nhan, ma, doi_chung, dich):
    with tempfile.TemporaryDirectory(prefix=f"dc2210-{nhan}-") as tam:
        d = Path(tam)
        (d / "packet_loop.py").write_text(ma, encoding="utf-8", newline="\n")
        shutil.copy(DEV / "launcher.py", d / "launcher.py")
        ket = dict(T.chay_suite(d / "packet_loop.py", d / "run", chi_chay={doi_chung, dich}))
    print(f"{nhan}: {doi_chung}={loai(ket, doi_chung)} {dich}={loai(ket, dich)}")
    return ket

def main(argv):
    if argv == ["--tu-kiem"]: return tu_kiem()
    ten, doi_chung, dich = argv
    for t in (doi_chung, dich):
        if t not in {x for x, _ in T.CASES}: print(f"KHÔNG ĐO ĐƯỢC: không có ca {t}"); return 2
    if ten not in T.MUTANTS: print(f"KHÔNG ĐO ĐƯỢC: không có đột biến {ten}"); return 2
    goc = (DEV / "packet_loop.py").read_text(encoding="utf-8"); than = goc
    for neo, thay in T._cap_thay_the(*T.MUTANTS[ten][:2]):
        if than.count(neo) != 1: print(f"KHÔNG ĐO ĐƯỢC: mỏ neo của {ten} xuất hiện {than.count(neo)} lần"); return 2
        than = than.replace(neo, thay, 1)
    if than == goc: print(f"KHÔNG ĐO ĐƯỢC: {ten} không đổi gì"); return 2
    rc, n, d = ket_luan(luot("nen", goc, doi_chung, dich), luot("dot_bien", than, doi_chung, dich), doi_chung, dich)
    print(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    print(f"DOI_CHUNG: rc={rc} nen={','.join(n)} dot_bien={','.join(d)}")
    return rc

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
