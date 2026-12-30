"""do_bien_gio.py OPS MA_NEN: sáu chỗ đọc đồng hồ (`clone`: đổi tên; `clone_cho`, `cho_xoa`: xoá thật thư mục đã đổi tên), đồng hồ GHIM một giây trước và một giây sau ngưỡng. Đòi: trước ngưỡng cả hai bản giữ, sau ngưỡng
cả hai bản xoá, và biên nhận như nhau. Tức với cùng giá trị đồng hồ thì hai bản quyết như nhau, và bản thử không xoá sớm hơn ngưỡng."""
import os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(sys.argv[1])); import don_rac_test as T
MOI, NEN, MOC = T.MA["don_rac"], Path(sys.argv[2]).resolve(), datetime(2030, 1, 1, tzinfo=timezone.utc)
GHIM = """from datetime import datetime as goc, timezone
class DongHo(goc):
    @classmethod
    def now(cls, tz=None): return goc.fromtimestamp(%d, tz)
m.datetime = DongHo
nap = m.nap_lease_publish
def nap_gia():
    lp = nap(); lp.datetime = DongHo; return lp
m.nap_lease_publish = nap_gia""" % MOC.timestamp()

T.m_cho = lambda t: t.strftime(".don-rac-cho-%Y%m%dT%H%M%SZ-0123abcd")


def dung(k, kieu, lech):
    """Trả (lệnh, thứ phải theo dõi còn không). `lech`: số giây còn thiếu tới ngưỡng (âm: đã quá)."""
    if kieu == "lease":
        duong, nd = k.lease("l", 7, "cu", lease_expires_at_utc=(MOC + timedelta(seconds=lech)).strftime("%Y-%m-%dT%H:%M:%SZ"))
        k.nhanh("cu", tep={duong: nd}); k.gop("cu")
        return (lambda: k.chay("nhanh", ap=True, rc_mong=None, chen=GHIM)), lambda: k.con("cu")
    ten = "c1"
    if kieu in ("clone_cho", "cho_xoa"):
        ten += T.m_cho(MOC - (timedelta(days=15, seconds=1) - timedelta(seconds=lech) if kieu == "cho_xoa" else timedelta(days=99)))
    k.nhanh("x"); goc, c = T.dung_may(k, ten, "x")
    luc = (MOC - timedelta(days=1) + timedelta(seconds=lech)).timestamp()
    if kieu == "thuong":
        c = goc / "work" / "t"; c.mkdir(); (c / ".don-rac.json").write_text('{"packet_issue": 7}')
        k.st["issues"]["7"] = {"state": "closed", "body": "", "comments": []}; k.luu()
    elif kieu == "sao_luu":
        c = k.t / "sao_luu" / ((MOC - timedelta(days=90) + timedelta(seconds=lech)).strftime("%Y%m%dT%H%M%SZ") + "-0123abcd")
        (c / "x").mkdir(parents=True); (c / "x" / "manifest.json").write_text("{}")
    if kieu not in ("sao_luu", "cho_xoa"):
        for p in [c, *c.rglob("*")]: os.utime(p, (luc, luc), follow_symlinks=False)
    return (lambda: T.chay_may(k, goc, ap=True, rc_mong=None, chen=GHIM)), c.exists


hong = 0
for kieu in ("clone", "clone_cho", "cho_xoa", "thuong", "sao_luu", "lease"):
    for lech in (1, -1):
        kq = []
        for ma in (NEN, MOI):
            T.MA["don_rac"] = ma
            with T.kho() as k:
                goi, con = dung(k, kieu, lech); rc, d, e = goi()
                kq.append((rc, con(), d and sorted((m["loai"], Path(m["dich"]).name.split("Z-")[-1], m["trang_thai"], m["ma"]) for m in d["muc"])))
        ok = kq[0] == kq[1] and kq[0][:2] == (0, lech > 0); hong += not ok
        print("ok " if ok else "SAI", kieu, "truoc nguong" if lech > 0 else "sau nguong", "con" if kq[1][1] else "xoa", "" if ok else kq)
sys.exit(1 if hong else 0)
