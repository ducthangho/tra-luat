#!/usr/bin/env python3
"""A4: chạy ca `t20zn` của hai cây B và T xen kẽ, cùng lúc có mount/umount trong namespace riêng. Cần Linux, root, `unshare`.

    python3 do_tai_hien.py <cây B> <cây T> <số lượt mỗi cây> <giây nghỉ giữa hai lần mount> <tệp kết quả>

In một dòng JSON và ghi đầu ra từng lượt vào tệp kết quả. Mã thoát: 0 đạt; 1 T có lượt không đạt; 3 không kết luận được
(không mount được, B không đỏ vì ELOOP lần nào, hay có lượt hỏng vì lý do khác)."""
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CA = "t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do"
DONG = re.compile(r"OSError\[(ELOOP/\d+\] tai os\.(?:walk|stat|lstat \(la\))|khong_ro/None\] tai DirEntry\.is_dir \(la\)): '[^']*(?:/l){21,}'")
VONG = 'while :; do mount -t tmpfs none "$1" && umount "$1" || exit 3; echo x >> "$2"; sleep "$3"; done'


def phan_loai(rc, ra):
    """`dat`; `eloop`: đỏ mà MỌI dòng không đo được đều đúng dạng ELOOP oan; còn lại `khac`."""
    if rc == 0:
        return "dat"
    so = ra.count("KHONG DO DUOC: ")
    return "eloop" if rc == 3 and ra.startswith("DO:" + CA) and 0 < so == len(DONG.findall(ra)) else "khac"


def main(argv):
    cay, luot, nghi, tep = {"B": argv[0], "T": argv[1]}, int(argv[2]), argv[3], Path(argv[4])
    tam = Path(tempfile.mkdtemp(prefix="do2030_"))
    (tam / "m").mkdir()
    dem = tam / "dem"
    dem.touch()
    tai = subprocess.Popen(["unshare", "-m", "--propagation", "private", "bash", "-c", VONG, "_", str(tam / "m"), str(dem), nghi])
    kq, nhat_ky, truoc = {"B": {}, "T": {}}, [], 0
    try:
        time.sleep(1)
        for i in range(luot):
            for ten, goc in cay.items():
                r = subprocess.run([sys.executable, "-W", "ignore", "-B", "ops/ci_duong_nhanh_test.py", "--mot-ca", CA], cwd=goc,
                                   capture_output=True, text=True, timeout=120)
                loai = phan_loai(r.returncode, r.stdout)
                sau = dem.stat().st_size // 2
                if tai.poll() is not None or sau == truoc:
                    loai = "khac"   # không có mount nào trong lúc chạy ca: lượt không đo được gì
                truoc = sau
                kq[ten][loai] = kq[ten].get(loai, 0) + 1
                nhat_ky.append({"cay": ten, "luot": i, "rc": r.returncode, "loai": loai, "stdout": r.stdout, "stderr": r.stderr})
    finally:
        tai.kill()
        tai.wait()
    tep.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in nhat_ky), encoding="utf-8")
    ma = 3 if any("khac" in kq[t] for t in kq) or not kq["B"].get("eloop") else int(kq["T"] != {"dat": luot})
    print(json.dumps({"ma": ma, "so_lan_mount": truoc, **kq}, ensure_ascii=False))
    return ma


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
