"""Kiểm tra từng ca đích trên bản gốc: xanh (rc=0 và kênh hết hạn rỗng) và không làm đổi nội dung hay mode trong cây tạm.

Dùng: python3 -B do_cay.py [<ten_ca> ...]
  Không truyền đối số thì chạy mọi ca đích của DOT_BIEN.
  Mã thoát: 0 khi mọi ca đạt; 1 khi có ca không xanh hoặc đổi cây; 2 khi đối số sai hoặc danh sách rỗng.
"""
import concurrent.futures as cf
import hashlib
import importlib.util
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True


def anh(g):
    return {
        str(p.relative_to(g)): (
            oct(p.lstat().st_mode),
            hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "",
        )
        for p in sorted(Path(g).rglob("*"))
    }


def main(argv):
    tep = Path("ops/ci_duong_nhanh_test.py")
    if not tep.is_file():
        print("KHÔNG ĐO ĐƯỢC: không thấy ops/ci_duong_nhanh_test.py ở thư mục hiện tại")
        return 2
    s = importlib.util.spec_from_file_location("m", tep)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    m.cai_chinh_sach_han()
    tat_ca = list(dict.fromkeys(x for _, _, d in m.DOT_BIEN for x in d))
    tap_hop = set(tat_ca)
    if argv:
        la = [x for x in argv if x not in tap_hop]
        if la:
            print(f"KHÔNG ĐO ĐƯỢC: tên ca đích không hợp lệ: {la}")
            return 2
        ca = list(dict.fromkeys(argv))
    else:
        ca = tat_ca
    if not ca:
        print("KHÔNG ĐO ĐƯỢC: danh sách ca đích rỗng")
        return 2

    def mot(c):
        g = m.dung_cay_tam({})
        try:
            a = anh(g)
            try:
                r = m.chay_con(c, g)
                rc = r[0]
                het = list(r[2]) if len(r) > 2 else []
                err = None
            except Exception as e:
                rc, het, err = None, [], f"{type(e).__name__}: {e}"
            doi = a != anh(g)
            return c, rc, het, err, doi
        finally:
            shutil.rmtree(g, ignore_errors=True)

    with cf.ThreadPoolExecutor(2) as p:
        kq = list(p.map(mot, ca))
    khong_xanh = [(c, rc, het, err) for c, rc, het, err, _ in kq if err is not None or rc != 0 or het]
    doi_cay = [c for c, _, _, _, doi in kq if doi]
    print(f"{len(kq)} ca; khong xanh {khong_xanh}; doi cay {doi_cay}")
    dat = len(kq) == len(ca) > 0 and not khong_xanh and not doi_cay
    print(f"KET QUA: {'DAT' if dat else 'TRUOT'}")
    return 0 if dat else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
