#!/usr/bin/env python3
"""Bằng chứng lúc soạn của wp1631 r10. KHÔNG phải hợp đồng nghiệm thu: hợp đồng là hai bản vá `ban_ke.patch` và
`ban_ke_test.patch`, áp nguyên văn (mục 8 của đặc tả); tệp này chỉ cho người đọc tái lập các số đo của mục 3.

Dùng: do_r10.py --kho <clone không shallow, có refs/remotes/origin/master> --nen <commit nền> --tam <thư mục CHƯA tồn tại>
  1. clone `--kho` vào `--tam`, checkout `--nen`, `git apply` hai bản vá; in `git diff --numstat` và blob hai tệp;
  2. chạy mọi ca `cong_so_*` của tệp test đã áp bằng `chay_suite` (phải đạt hết, và đứng cuối `CASES`);
  2b. chạy lại các ca `cong_so_g*` trên `packet_loop.py` của NỀN (chưa áp `ban_ke.patch`): mọi ca có `rc` mong đợi 0 hay 12 (sổ khớp)
     phải đạt, tức kỳ vọng của chúng bằng đúng đầu ra của nền; in danh sách ca đạt và ca đỏ trên nền;
  3. với từng đột biến trong `CHUA_DO` (mệnh đề của sổ mà mục 8.1 ghi `CHƯA ĐO`), chạy lại mọi ca `cong_so_*` trên bản đột biến và in ca nào
     đỏ; kỳ vọng: không ca nào (nhãn `CHƯA ĐO` không che một phép đo đã có). Bước này KHÔNG chứng minh đường ấy không tới được;
  4. chạy vòng đột biến THẬT của tệp test (qua `packet_loop_test_manh.chay`) cho mọi đột biến tên `so_chot_*`.
Thoát: 0 khi bước 2 đạt hết, bước 2b đạt mọi ca sổ khớp, bước 3 không ca nào đỏ và bước 4 trả 0; 1 khi không; 2 khi không dựng được.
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
# (mã, mệnh đề bị gỡ, tìm, thay) — các đột biến của sổ mà CHƯA ca nào giết (mục 8.1 ghi `CHƯA ĐO`); mã theo bảng đột biến các revision trước
CHUA_DO = [
    ('S33', '`_d2b` ghi lên danh sách thường một dòng thay cho sổ', '    if isinstance(thieu, _SoChot):\n        thieu.xet("D2b")\n', '    getattr(thieu, "xet", lambda *n: thieu.append("D2b chưa xét"))("D2b")\n'),
    ('S37', '`_nhan_dong` ép mọi thứ về `str`', 'return dong.split(" ")[0].rstrip(":") if isinstance(dong, str) else None', 'return str(dong).split(" ")[0].rstrip(":")'),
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
    nen = tam / "nen-pl"
    nen.mkdir()
    (nen / "packet_loop.py").write_bytes(subprocess.run(["git", "-C", str(kho), "show", f"{a.nen}:.claude/dev/packet_loop.py"], capture_output=True, check=True).stdout)
    shutil.copyfile(dev / "launcher.py", nen / "launcher.py")
    g = [n for n in ten if n.startswith("cong_so_g")]
    kn = T.chay_suite(nen / "packet_loop.py", nen / "chay", chi_chay=set(g))
    khop = [n for n in g if T._SO_TH[n.removeprefix("cong_so_")][4] in (0, 12)]
    print(f"TRÊN NỀN, ca sổ khớp (rc 0/12): {sum(kn[n] is None for n in khop)}/{len(khop)} đạt")
    print(f"TRÊN NỀN, ca đạt: {' '.join(n.removeprefix('cong_so_') for n in g if kn[n] is None)}")
    print(f"TRÊN NỀN, ca đỏ: {' '.join(n.removeprefix('cong_so_') for n in g if kn[n] is not None)}")
    loi += [f"{n} (sổ khớp) đỏ trên nền: {str(kn[n])[:200]}" for n in khop if kn[n] is not None]
    goc = (dev / "packet_loop.py").read_text(encoding="utf-8")
    for ma, mo_ta, tim, thay in CHUA_DO:
        if goc.count(tim) != 1:
            loi.append(f"{ma}: mỏ neo khớp {goc.count(tim)} chỗ")
            continue
        d = tam / f"cd-{ma}"
        d.mkdir()
        (d / "packet_loop.py").write_text(goc.replace(tim, thay), encoding="utf-8", newline="\n")
        shutil.copyfile(dev / "launcher.py", d / "launcher.py")
        k = T.chay_suite(d / "packet_loop.py", d / "chay", chi_chay=set(ten))
        do = [n for n in ten if k[n] is not None]
        print(f"CHƯA ĐO {ma} {mo_ta}: ca cong_so_* đỏ: {' '.join(do) or 'không có'}")
        loi += [f"{ma}: ca đỏ {do}"] if do else []
        shutil.rmtree(d, ignore_errors=True)
    t0 = time.monotonic()
    rc, _, _, luot = P.chay(T, [], lambda t: {x for x in t if x.startswith("so_chot_")})
    print(f"VÒNG ĐỘT BIẾN so_chot_*: rc={rc} · {luot} lượt · {time.monotonic() - t0:.0f}s")
    loi += [f"vòng đột biến rc={rc}"] if rc else []
    for x in loi:
        print(f"LỖI: {x}")
    print(f"TỔNG do_r10: {len(loi)} lỗi")
    return 0 if not loi else 1


if __name__ == "__main__":
    sys.exit(main())
