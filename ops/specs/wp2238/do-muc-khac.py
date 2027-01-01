"""Giữ kho nguồn làm kết quả của kho khác trong cùng lượt đổi ra sao. Dùng:
python3 -B do-muc-khac.py <cay-T>/ops <don_rac.py cần đo>
a: clone đủ hạn có kho con đã deinit. m: clone đủ hạn khác, có một commit chỉ còn trong reflog. z: clone sạch đủ hạn."""
import sys
sys.path.insert(0, sys.argv[1])
from pathlib import Path
import don_rac_test as t
t.MA["don_rac"] = Path(sys.argv[2])
print("mã:", "B" if "sua_ngam" not in t.MA["don_rac"].read_text(encoding="utf-8") else "T")
for kieu in ("muon", "gitdir", "rieng"):
    with t.kho() as k:
        t.nhanh_co_sub(k)
        goc, _ = t.dung_may(k, "c0", "master")
        a = goc / f"work/a{t.DUOI_CU}"
        t.g(k.t, "-c", "protocol.file.allow=always", "clone", "-q", "--recurse-submodules", "-b", "x_sub", k.mc, a)
        t.g(a, "submodule", "deinit", "-q", "-f", "sub")
        m = goc / f"work/m{t.DUOI_CU}"
        if kieu == "muon":
            t.g(k.t, "clone", "-q", "--shared", a, m)
            t.g(m, "remote", "set-url", "origin", t.g(a, "remote", "get-url", "origin"))
        elif kieu == "gitdir":
            t.g(k.t, "clone", "-q", "--separate-git-dir", a / ".git/cua-m", "-b", "master", k.mc, m)
        else:
            m = t.dung_may(k, m.name, "master")[1]
        dau = t.g(m, "rev-parse", "HEAD")
        t.g(m, "checkout", "-q", "--detach")
        t.ghi_commit(m, "rieng.txt", "chi con trong reflog\n")
        t.g(m, "checkout", "-q", "x_sub" if kieu == "muon" else "master")
        assert t.g(m, "rev-parse", "HEAD") == dau
        z = t.dung_may(k, f"z{t.DUOI_CU}", "master")[1]
        for c in (a, m, z):
            t.lam_cu(c)
        try:
            _, d, _ = t.chay_may(k, goc, ap=True)
            kq = [(x, *t.tt(d, "thu_muc", c)) for x, c in (("a", a), ("m", m), ("z", z))]
        except AssertionError as e:
            kq = str(e)[:300]
        print(kieu, kq, {x: c.exists() for x, c in (("a", a), ("m", m), ("z", z))})
