"""Phép đo A2, A3, A4 của wp2176. Chỉ đọc cây được đo; không phải mã sản phẩm, không vào write set.

ca <gốc cây> <tiền tố ca,…> [tên hay tiền tố đột biến,…]   chạy riêng nhóm ca, rồi nhóm đột biến; rc 0 khi mọi thứ đạt
so <gốc B> <thư mục log B> <gốc T> <thư mục log T>          so trọn bảng đột biến theo từng tên và từng dòng kết quả

`so` nhận log của `packet_loop_test_manh.py --dot-bien j/m`, mỗi mảnh một tệp *.txt. rc: 0 không hồi quy và không tên đỏ;
3 không hồi quy nhưng còn tên đỏ sẵn trên B (vẫn CHẶN cổng); 1 có hồi quy; 2 không đo được."""
import re
import subprocess
import sys
from pathlib import Path

# Bảng nhắm tệp test không đi qua bộ đếm lượt của bộ chia mảnh, nên nhóm chỉ gồm chúng cần thêm một đột biến sản phẩm.
KEM = "bien_nhan_root_xuong_dong_tach_tu_trai"
NAP = "import sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1] + '/.claude/dev'); import packet_loop_test_manh as M; T = M.nap(); "


def ca(goc, tien_to, dot_bien=""):
    chay = ("ca = [t for t in M.ca_dang_ky(T) if t.startswith(tuple(sys.argv[2].split(',')))]; d = tuple(x for x in sys.argv[3].split(',') if x); "
            "ca or sys.exit('KHÔNG ĐO ĐƯỢC: không ca nào'); "
            "all(any(k.startswith(x) for k in T.MUTANTS) for x in d) or sys.exit('KHÔNG ĐO ĐƯỢC: tiền tố không khớp đột biến nào'); "
            f"sys.exit(M.chay(T, ca, (lambda ten: {{t for t in ten if t.startswith(d) or t == '{KEM}'}}) if d else None)[0])")
    return subprocess.run([sys.executable, "-B", "-W", "ignore", "-c", NAP + chay, goc, tien_to, dot_bien]).returncode


def doc(goc, thu_muc):
    """(tên → các dòng kết quả, lỗi đo) của một cây."""
    p = subprocess.run([sys.executable, "-B", "-W", "ignore", "-c", NAP + "print(*T.MUTANTS, sep='\\n')", goc], capture_output=True, encoding="utf-8")
    ten, loi = {t: [] for t in p.stdout.split()}, []
    if p.returncode or not ten:
        return ten, [f"{goc}: không nạp được bảng đột biến"]
    for tep in sorted(Path(thu_muc).glob("*.txt")):
        van, do = tep.read_text(encoding="utf-8", errors="replace"), 0
        for d in van.splitlines():
            m = re.match(r"  (ok|ĐỎ|BỎ QUA)  (?:đột biến )?([A-Za-z0-9_]+)(?: →|:)", d)
            if m and m[2] in ten:
                ten[m[2]].append(d.strip())
                do += m[1] == "ĐỎ"
        tong = re.findall(r"^TỔNG: (?:(ĐẠT)|(\d+) lỗi)$", van, re.M)
        if len(tong) != 1 or int(tong[0][1] or 0) != do:
            loi.append(f"{tep.name}: TỔNG {tong} không khớp {do} dòng đỏ của đột biến")
        if "No space left" in van:
            loi.append(f"{tep.name}: đĩa đầy giữa lượt")
    return ten, loi + [f"{goc}: {t} có {len(v)} dòng kết quả" for t, v in ten.items() if not v or (len(v) > 1 and any(x.startswith("ok") for x in v))]


def so(goc_b, log_b, goc_t, log_t):
    (b, loi_b), (t, loi_t) = doc(goc_b, log_b), doc(goc_t, log_t)
    if loi_b or loi_t:
        print(*loi_b, *loi_t, "KHÔNG ĐO ĐƯỢC", sep="\n")
        return 2
    lech = [f"mất tên {k}" for k in b if k not in t] + [f"{k}: B {b[k]} ≠ T {t[k]}" for k in b if k in t and sorted(b[k]) != sorted(t[k])]
    moi = [k for k in t if k not in b]
    lech += [f"tên mới {k}: {t[k]}" for k in moi if not k.startswith("t2176_") or not t[k][0].startswith("ok")]
    do = sorted(k for k in t if any(x.startswith("ĐỎ") for x in t[k]))
    print(*lech, f"B {len(b)} tên, T {len(t)} tên, {len(moi)} tên mới, {len(lech)} chỗ lệch · đỏ trên T: {do}", sep="\n")
    return 1 if lech else 3 if do else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 4 or sys.argv[1] not in ("ca", "so"):
        sys.exit(__doc__)
    sys.exit((ca if sys.argv[1] == "ca" else so)(*sys.argv[2:]))
