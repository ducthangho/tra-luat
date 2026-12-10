#!/usr/bin/env python3
"""Bằng chứng lúc soạn của wp1631 r6. KHÔNG phải hợp đồng nghiệm thu: hợp đồng là hai bản vá `ban_ke.patch` và
`ban_ke_test.patch`, áp nguyên văn (mục 8 của đặc tả); tệp này chỉ cho người đọc tái lập các số đo của mục 3.

Dùng: do_r6.py --kho <clone không shallow, có refs/remotes/origin/master> --nen <commit nền> --tam <thư mục CHƯA tồn tại>
  1. clone `--kho` vào `--tam`, checkout `--nen`, `git apply` hai bản vá; in `git diff --numstat` và blob hai tệp;
  2. chạy mọi ca `cong_so_*` của tệp test đã áp bằng `chay_suite` (phải đạt hết, và đứng cuối `CASES`);
  3. với từng đột biến GIỚI HẠN trong `GIOI_HAN` (mệnh đề của sổ mà không đường CLI nào của nền chạm tới), chạy lại mọi ca
     `cong_so_*` trên bản đột biến và in ca nào đỏ; kỳ vọng: không ca nào (lời khai "giới hạn" của mục 14 là thật);
  4. chạy vòng đột biến THẬT của tệp test (qua `packet_loop_test_manh.chay`) cho mọi đột biến tên `so_chot_*`.
Thoát: 0 khi bước 2 đạt hết, bước 3 không ca nào đỏ và bước 4 trả 0; 1 khi không; 2 khi không dựng được.
"""
import argparse
import shutil
import subprocess
import sys
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEP = (".claude/dev/packet_loop.py", ".claude/dev/packet_loop_test.py")
# (mã, mệnh đề bị gỡ, tìm, thay) — mã theo bảng đột biến của các revision trước, giữ để đối chiếu lịch sử review
GIOI_HAN = [
    ('S33', '`_d2b` ghi lên danh sách thường một dòng thay cho sổ', '    if isinstance(thieu, _SoChot):\n        thieu.xet("D2b")\n', '    getattr(thieu, "xet", lambda *n: thieu.append("D2b chưa xét"))("D2b")\n'),
    ('S34', '`_d2b` đổi dòng lý do khi phép kiểm ném', '_die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex!r}")', '_die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex}")'),
    ('S35', '`append` bỏ cắt 80 ký tự', '_die(RC_STATE, f"{self.lenh}: dòng thiếu mang nhãn ngoài bản kê: {str(dong)[:80]!r}")', '_die(RC_STATE, f"{self.lenh}: dòng thiếu mang nhãn ngoài bản kê: {str(dong)!r}")'),
    ('S36', '`dong()` báo phần tử lạ cuối cùng', '{str(la[0])[:80]!r}', '{str(la[-1])[:80]!r}'),
    ('S37', '`_nhan_dong` ép mọi thứ về `str`', 'return dong.split(" ")[0].rstrip(":") if isinstance(dong, str) else None', 'return str(dong).split(" ")[0].rstrip(":")'),
    ('S38', '`_nhan_dong` cắt `:` ở cả hai đầu', 'dong.split(" ")[0].rstrip(":")', 'dong.split(" ")[0].strip(":")'),
    ('S39', '`_nhan_dong` tách theo mọi khoảng trắng', 'dong.split(" ")[0].rstrip(":")', '(dong.split() or [""])[0].rstrip(":")'),
    ('S40', '`bo_qua` nhận nhãn có tiền tố là tiền đề', '        if (chua := [n for n in nhan if n not in self.so]) and tien_de not in map(_nhan_dong, self):\n', '        if (chua := [n for n in nhan if n not in self.so]) and not any(str(d).startswith(tien_de) for d in self):\n'),
    ('S42', '`dong()` kiểm sổ trước, nhãn dòng sau', '        if la := [d for d in self if _nhan_dong(d) not in CHOT_CONG[self.lenh]]:\n', '        if sorted(self.so) != sorted(CHOT_CONG[self.lenh]):\n            _die(RC_STATE, f"{self.lenh}: sổ chốt {sorted(self.so)} khác bản kê {sorted(CHOT_CONG[self.lenh])}")\n        if la := [d for d in self if _nhan_dong(d) not in CHOT_CONG[self.lenh]]:\n'),
    ('S43', '`dong()` so với bản kê của BẤT KỲ cổng nào', '        if sorted(self.so) != sorted(CHOT_CONG[self.lenh]):\n', '        if sorted(self.so) not in [sorted(x) for x in CHOT_CONG.values()]:\n'),
    ('S44', '`dong()` bỏ cắt 80 ký tự', '{str(la[0])[:80]!r}', '{str(la[0])!r}'),
    ('S46', '`bo_qua` ghi lại nhãn đã xét khi tiền đề đỏ', '        self.so.extend(chua)\n', '        self.so.extend(nhan if tien_de in map(_nhan_dong, self) else chua)\n'),
    ('S47', '`xet` bỏ nhãn trùng trong một lời gọi', '        self.so.extend(nhan)\n', '        self.so.extend(dict.fromkeys(nhan))\n'),
    ('S48', '`_nhan_dong` chỉ bỏ MỘT dấu `:` ở cuối', 'dong.split(" ")[0].rstrip(":")', 'dong.split(" ")[0].removesuffix(":")'),
    ('S49', '`_d2b` in một dòng `D2b ĐẠT` giả ra stdout khi phép kiểm ném', '_die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex!r}")', 'print("D2b ĐẠT giả") or _die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex!r}")'),
    ('S51', '`_d2b` ghi lý do kèm dòng trống, khoảng trắng thừa, thiếu xuống dòng cuối', '_die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex!r}")', '(sys.stderr.write(f"\\n\\n   KHÔNG ĐO ĐƯỢC: D2b {ex!r}   "), sys.exit(RC_STATE))'),
]


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    for x in ("--kho", "--nen", "--tam"):
        ap.add_argument(x, required=True)
    a = ap.parse_args()
    tam = Path(a.tam)
    if tam.exists():
        print(f"{tam} đã tồn tại", file=sys.stderr)
        return 2
    kho = tam / "kho"
    git = lambda *x: subprocess.run(["git", "-C", str(kho), *x], capture_output=True, text=True)  # noqa: E731
    r = subprocess.run(["git", "clone", "-q", "--shared", a.kho, str(kho)], capture_output=True, text=True)
    for x in (r, git("fetch", "-q", a.kho, "+refs/remotes/origin/*:refs/remotes/origin/*"), git("-c", "advice.detachedHead=false", "checkout", "-q", "--detach", a.nen),
              git("config", "core.abbrev", "7"), git("apply", str(HERE / "ban_ke.patch")), git("apply", str(HERE / "ban_ke_test.patch"))):
        if x.returncode:
            print(f"không dựng được: {' '.join(x.args[:6])}: {x.stderr}", file=sys.stderr)
            return 2
    print("NUMSTAT:", " · ".join(git("diff", "--numstat").stdout.split("\n")[:-1]).replace("\t", " "))
    print("BLOB:", " · ".join(f"{t} {git('hash-object', t).stdout.strip()}" for t in TEP))
    dev = kho / ".claude/dev"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(dev))
    warnings.simplefilter("ignore")
    import packet_loop_test as T
    import packet_loop_test_manh as P
    ten = [n for n, _ in T.CASES if n.startswith("cong_so_")]
    loi = []
    kq = T.chay_suite(dev / "packet_loop.py", tam / "ca", chi_chay=set(ten))
    dat = [n for n in ten if kq[n] is None]
    cuoi = [n for n, _ in T.CASES][-len(ten):] == ten
    print(f"CA cong_so_*: {len(dat)}/{len(ten)} đạt · đứng cuối CASES: {'có' if cuoi else 'KHÔNG'}")
    loi += [f"{n} không đạt: {str(kq[n])[:200]}" for n in ten if kq[n] is not None] + ([] if cuoi else ["ca cong_so_* không đứng cuối CASES"])
    goc = (dev / "packet_loop.py").read_text(encoding="utf-8")
    for ma, mo_ta, tim, thay in GIOI_HAN:
        if goc.count(tim) != 1:
            loi.append(f"{ma}: mỏ neo khớp {goc.count(tim)} chỗ")
            continue
        d = tam / f"gh-{ma}"
        d.mkdir()
        (d / "packet_loop.py").write_text(goc.replace(tim, thay), encoding="utf-8", newline="\n")
        shutil.copyfile(dev / "launcher.py", d / "launcher.py")
        k = T.chay_suite(d / "packet_loop.py", d / "chay", chi_chay=set(ten))
        do = [n for n in ten if k[n] is not None]
        print(f"GIỚI HẠN {ma} {mo_ta}: ca cong_so_* đỏ: {' '.join(do) or 'không có'}")
        loi += [f"{ma}: ca đỏ {do}"] if do else []
        shutil.rmtree(d, ignore_errors=True)
    t0 = time.monotonic()
    rc, _, _, luot = P.chay(T, [], lambda t: {x for x in t if x.startswith("so_chot_")})
    print(f"VÒNG ĐỘT BIẾN so_chot_*: rc={rc} · {luot} lượt · {time.monotonic() - t0:.0f}s")
    loi += [f"vòng đột biến rc={rc}"] if rc else []
    for x in loi:
        print(f"LỖI: {x}")
    print(f"TỔNG do_r6: {len(loi)} lỗi")
    return 0 if not loi else 1


if __name__ == "__main__":
    sys.exit(main())
