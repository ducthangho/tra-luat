#!/usr/bin/env python3
"""T9, nửa cổng lease của DEEPSEEK-REVIEWER-CODEX-2: do_lease.py KHO [--gay-sap]. Chỉ quan sát: ghi mọi ngoại lệ không phải `Chan`
mà `kiem()` ném trong t312 và t314 (mọi đột biến của hai ca). Thoát 0 khi không có cái nào. --gay-sap cài KeyError để thử răng."""
import os, sys
from pathlib import Path
kho = str(Path(sys.argv[1]).resolve()); gay = "--gay-sap" in sys.argv; os.chdir(kho); sys.path.insert(0, kho + "/ops"); sys.argv = ["x"]
import lease_publish_test as T
that, that_db, sap, hien, goi, dem = T._kiem_sach, T._dot_bien_wp1846, [], ["nền"], [0], [0]


def kiem(mod, *a):
    goi[0] += 1
    try:
        if gay and goi[0] == 500:
            raise KeyError("gay sap")
        return that(mod, *a)
    except mod.Chan:
        raise
    except Exception as ex:
        sap.append(f"{type(ex).__name__}: {ex}"); raise


def dot_bien(nhom, k, muts):
    dem[0] += len(muts); return that_db(nhom, k, muts)


T._kiem_sach, T._dot_bien_wp1846 = kiem, dot_bien
for fn in (T.t312_wp1899_deepseek_o_cong_lease, T.t314_wp1992_cau_hinh_reviewer_cua_deepseek_khop_bien_nhan):
    try:
        fn()
    except Exception as ex:
        print("ĐỎ", fn.__name__, str(ex)[:300]); sap.append("ca đỏ")
print(f"T9-lease: {dem[0]} đột biến, {goi[0]} lần gọi kiem(), {len(sap)} lần sập", sorted(set(sap))[:12])
sys.exit(bool(sap))
