#!/usr/bin/env python3
"""A4: chạy ca `t20zn` của hai cây B và T xen kẽ, cùng lúc có mount/umount trong namespace riêng. Cần Linux, root, `unshare`.

    python3 do_tai_hien.py <cây B> <cây T> <số lượt mỗi cây> <giây nghỉ giữa hai lần mount> <tệp nhật ký>
    python3 do_tai_hien.py --tu-kiem      # kiểm bộ phân loại và bảng mã thoát, không mount

Mỗi lượt ghi ngay một dòng JSON vào nhật ký; cuối cùng in một dòng JSON tổng. Loại của một lượt:
`dat`; `eloop`: đỏ, đúng cấu trúc và có ít nhất một dòng ghi thẳng ELOOP/40; `mat_errno`: như trên nhưng chỉ có dòng `is_dir` đã mất errno;
`do_khac`: ca đỏ kiểu khác; `ha_tang`: rc lạ, quá hạn, tiến trình mount chết, hay ca đạt mà không có mount nào trong lúc chạy.
Mã thoát, xét theo thứ tự: 1 khi T có lượt đỏ; 3 khi có lượt `ha_tang`, B có `do_khac`, B không có `eloop` hay T không có lượt đạt; 0 còn lại."""
import ast
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CA = "t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do"
DO = re.compile(rf"DO:{CA}:(xuoi|nguoc): chuoi khong vong qua gioi han phan giai phai DO, dung mot dong TREO tu dau chuoi: (\[.*\])\n")
DONG = re.compile(r"KHONG DO DUOC: khong duyet duoc cay de tim symlink treo: "
                  r"OSError\[(?:(ELOOP/40)\] tai os\.(?:walk|stat|lstat \(la\))|khong_ro/None\] tai DirEntry\.is_dir \(la\)): "
                  r"'/[^']*/ops/specs/c/(d[0-4]\d)((?:/l)+)'")
VONG = 'while :; do mount -t tmpfs none "$1" && umount "$1" || exit 3; echo x >> "$2"; sleep "$3"; done'


def phan_loai(rc, ra):
    if rc == 0:
        return "dat"
    if rc != 3:
        return "ha_tang"
    khop = DO.fullmatch(ra)
    if not khop:
        return "do_khac"
    dau = {"xuoi": "d00", "nguoc": "d41"}[khop[1]]
    try:
        muc = [(loai, dong) for loai, dong in ast.literal_eval(khop[2])]
    except (ValueError, SyntaxError, TypeError):
        return "do_khac"
    treo = [dong for loai, dong in muc if loai == "TREO"]
    loi = [DONG.fullmatch(dong) for loai, dong in muc if loai == "?"]
    if len(treo) + len(loi) != len(muc) or not loi or not all(loi) or not all(21 <= len(x[3]) // 2 <= 40 for x in loi):
        return "do_khac"
    # thiếu dòng TREO chỉ giải thích được khi lượt duyệt gãy ngay trên đường từ đầu chuỗi
    if treo != [f"ops/specs/c/{dau}" + "/l" * 41] and (treo or not any(x[2] == dau for x in loi)):
        return "do_khac"
    return "eloop" if any(x[1] for x in loi) else "mat_errno"


def ma_thoat(kq):
    b, t = set(kq["B"]), set(kq["T"])
    if t & {"eloop", "mat_errno", "do_khac"}:
        return 1
    return 3 if "ha_tang" in b | t or "do_khac" in b or "eloop" not in b or "dat" not in t else 0


def chay(cay_b, cay_t, luot, nghi, tep):
    cay, tam = {"B": cay_b, "T": cay_t}, Path(tempfile.mkdtemp(prefix="do2030_"))
    (tam / "m").mkdir()
    dem = tam / "dem"
    dem.touch()
    tai = subprocess.Popen(["unshare", "-m", "--propagation", "private", "bash", "-c", VONG, "_", str(tam / "m"), str(dem), nghi])
    kq = {"B": {}, "T": {}}
    try:
        with open(tep, "x", encoding="utf-8") as nhat_ky:
            time.sleep(1)
            for i in range(int(luot)):
                for ten, goc in cay.items():
                    truoc = dem.stat().st_size // 2
                    try:
                        r = subprocess.run([sys.executable, "-W", "ignore", "-B", "ops/ci_duong_nhanh_test.py", "--mot-ca", CA], cwd=goc,
                                           capture_output=True, text=True, timeout=120)
                        rc, ra, loi = r.returncode, r.stdout, r.stderr
                    except subprocess.TimeoutExpired as e:
                        rc, ra, loi = "qua_han", str(e.stdout), str(e.stderr)
                    sau = dem.stat().st_size // 2
                    loai = phan_loai(rc, ra)
                    if loai == "dat" and (sau == truoc or tai.poll() is not None):
                        loai = "ha_tang"
                    kq[ten][loai] = kq[ten].get(loai, 0) + 1
                    nhat_ky.write(json.dumps({"cay": ten, "luot": i, "rc": rc, "loai": loai, "mount": [truoc, sau], "stdout": ra, "stderr": loi},
                                             ensure_ascii=False) + "\n")
                    nhat_ky.flush()
    finally:
        tai.kill()
        tai.wait()
    ma = ma_thoat(kq)
    print(json.dumps({"ma": ma, "so_lan_mount": dem.stat().st_size // 2, **kq}, ensure_ascii=False))
    return ma


def tu_kiem():
    def dong(so_mat=30, loi="ELOOP/40", noi="os.walk", d="d05", dau=""):
        return ("?", f"KHONG DO DUOC: {dau}khong duyet duoc cay de tim symlink treo: OSError[{loi}] tai {noi}: '/tmp/k/ops/specs/c/{d}{'/l' * so_mat}'")

    def ra(*muc, nhanh="xuoi", ca=CA):
        return f"DO:{ca}:{nhanh}: chuoi khong vong qua gioi han phan giai phai DO, dung mot dong TREO tu dau chuoi: {list(muc)}\n"
    treo, mat = ("TREO", "ops/specs/c/d00" + "/l" * 41), dong(loi="khong_ro/None", noi="DirEntry.is_dir (la)")
    bang = [(0, "", "dat"), (4, "HONG:x", "ha_tang"), ("qua_han", "", "ha_tang"), (3, "", "do_khac"), (3, ra(), "do_khac"), (3, ra(treo), "do_khac"),
            (3, ra(treo, dong()), "eloop"), (3, ra(treo, dong(21), dong(40, noi="os.stat"), dong(noi="os.lstat (la)")), "eloop"),
            (3, ra(treo, mat), "mat_errno"), (3, ra(treo, mat, dong()), "eloop"), (3, ra(dong(d="d00")), "eloop"), (3, ra(dong()), "do_khac"),
            (3, ra(dong(d="d41"), nhanh="nguoc"), "eloop"), (3, ra(treo, dong(), nhanh="nguoc"), "do_khac"),
            (3, ra(treo, dong(20)), "do_khac"), (3, ra(treo, dong(41)), "do_khac"), (3, ra(treo, dong(loi="ELOOP/999")), "do_khac"),
            (3, ra(treo, dong(loi="EIO/5")), "do_khac"), (3, ra(treo, dong(), dong(loi="EIO/5")), "do_khac"),
            (3, ra(treo, dong(loi="khong_ro/None")), "do_khac"), (3, ra(treo, dong(noi="DirEntry.is_dir (la)")), "do_khac"),
            (3, ra(treo, dong(dau="EIO ")), "do_khac"), (3, ra(treo, ("VONG", "x"), dong()), "do_khac"), (3, ra(treo, treo, dong()), "do_khac"),
            (3, ra(("TREO", "ops/specs/c/d01" + "/l" * 41), dong()), "do_khac"), (3, ra(("TREO", "ops/specs/c/d00" + "/l" * 21), dong()), "do_khac"),
            (3, ra(("TREO", "ops/specs/c/d01" + "/l" * 41), dong(d="d00")), "do_khac"), (3, ra(treo, ("?", dong()[1] + " va EIO")), "do_khac"),
            (3, ra(treo, dong(), ca="t20zm"), "do_khac"), (3, ra(treo, dong()) + "x\n", "do_khac")]
    sai = [(rc, r[-90:], mong, phan_loai(rc, r)) for rc, r, mong in bang if phan_loai(rc, r) != mong]
    bang_ma = [("eloop dat", "dat", 0), ("eloop mat_errno dat", "dat", 0), ("dat", "dat", 3), ("mat_errno", "dat", 3), ("eloop do_khac", "dat", 3),
               ("eloop ha_tang", "dat", 3), ("eloop", "dat ha_tang", 3), ("eloop", "", 3), ("eloop", "dat eloop", 1), ("dat", "dat eloop", 1),
               ("dat", "dat mat_errno", 1), ("ha_tang", "do_khac", 1), ("eloop", "ha_tang do_khac", 1)]
    sai += [(b, t, mong) for b, t, mong in bang_ma if ma_thoat({"B": dict.fromkeys(b.split(), 1), "T": dict.fromkeys(t.split(), 1)}) != mong]
    print(f"tu-kiem: {len(bang) + len(bang_ma) - len(sai)}/{len(bang) + len(bang_ma)}", *sai, sep="\n")
    return int(bool(sai))


if __name__ == "__main__":
    raise SystemExit(tu_kiem() if sys.argv[1:] == ["--tu-kiem"] else chay(*sys.argv[1:]))
