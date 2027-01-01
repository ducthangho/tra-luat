"""Chạy cùng một bố trí qua M và T (lịch, xoá thật), in mã thoát, thư mục còn lại và biên nhận. Dùng:
python3 -B do-m-t.py <cay-T>/ops <may-20270101.py>
Mỗi bố trí dựng ở hai kho riêng. `sot` là phần sót có `.git`, nằm ở gốc clone thứ hai nên được xét cuối cùng."""
import sys
sys.path.insert(0, sys.argv[1])
from pathlib import Path
import don_rac_test as t
BOC = {"M": Path(sys.argv[2]), "T": Path(sys.argv[1]) / "don_rac_may_boc.py"}
HONG_QUET = """_con_moi = m.con_moi
def con_moi(p):
    if p.name == "b0":
        raise PermissionError("khong doc duoc b0")
    return _con_moi(p)
m.con_moi = con_moi
"""


def bo_tri(k, kieu):
    """Trả (kho chính, {tên: đường dẫn}, mã chèn)."""
    chen = ""
    if kieu == "dung_som":      # h không có commit · mục đủ hạn có tag chú thích chỉ ở máy · phần sót
        t.dung_packet(k)
        goc, c1 = t.dung_may(k, "c1", "master")
        d0 = t.dung_may(k, f"d0{t.DUOI_CU}", "master")[1]
        t.g(d0, "tag", "-a", "-m", "t", "rieng")
        h = goc / "work/b1"
        t.g(k.t, "init", "-q", h)
        ds = {"b1_hong": h, "c1_doi_ten": c1, "d0_du_han_tag_rieng": d0}
    elif kieu == "clone_hong":
        goc, c1, h, _ = t._dung_1997(k)
        ds = {"a0_du_han": goc / f"work/a0{t.DUOI_CU}", "b1_hong": h, "c1_doi_ten": c1, "d0_du_han": goc / f"work/d0{t.DUOI_CU}", "t0_thuong": goc / "work/t0"}
    else:                       # thuong_hong: thư mục thường của Issue đã đóng ném PermissionError khi quét tuổi
        t.dung_packet(k)
        goc, c1 = t.dung_may(k, "c1", "master")
        b0 = goc / "work/b0"
        b0.mkdir()
        (b0 / ".don-rac.json").write_text('{"packet_issue": 5}')
        k.st["issues"]["5"] = {"state": "closed", "body": "", "comments": []}
        k.luu()
        ds, chen = {"b0_hong": b0, "c1_doi_ten": c1}, HONG_QUET
    for c in ds.values():
        t.lam_cu(c)
    sot = k.t / "work2/.dang-xoa-cu"
    (sot / ".git").mkdir(parents=True)
    (sot / "x").write_text("rieng")
    ds["sot"] = sot
    return goc, ds, chen + f"sys.argv += ['--goc-clone', {str(sot.parent)!r}]\n"


for kieu in ("clone_hong", "dung_som", "thuong_hong"):
    for ten, boc in BOC.items():
        t.MA["boc"] = boc
        with t.kho() as k:
            goc, ds, chen = bo_tri(k, kieu)
            rc, d, _ = t.may_boc(k, goc, chen, ap=True, rc_mong=None, cho_sap=True)
            print(kieu, ten, f"rc={rc}", {x: ("còn" if p.exists() else "không còn", t.tt(d, "thu_muc", p) if d else None) for x, p in ds.items()})
