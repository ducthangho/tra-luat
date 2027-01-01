"""Mô phỏng K2 trên lịch sử thật: với mỗi commit gộp PR (hai cha) trên chuỗi cha thứ nhất của origin/master, lấy M_tip = cha thứ nhất,
H = cha thứ hai, B = merge-base(H, M_tip), rồi so mã nền (`rev-list -n 1 --full-history H..M_tip -- wf`) với luật B của wp2191 (giao hai lệnh độc lập).
Dùng: python3 k2_lich_su.py <kho> [số commit gộp, mặc định 150]. Chỉ đọc."""
import subprocess
import sys
import time

KHO, N, W = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150, ".github/workflows/ci.yml"
o = lambda *a: subprocess.run(["git", "-C", KHO, *a], capture_output=True, text=True, check=True).stdout.strip()
bl = lambda c: o("ls-tree", c, "--", W)
t, nen_n, b_n, tip_n, lech, dai = time.time(), 0, 0, 0, [], 0
gop = o("rev-list", "--first-parent", "--merges", "-n", str(N), "origin/master").split()
for M in gop:
    p = o("rev-list", "--parents", "-n", "1", M).split()
    if len(p) != 3:
        continue
    m, h = p[1], p[2]
    b = o("merge-base", h, m)
    nen = bool(o("rev-list", "-n", "1", "--full-history", f"{h}..{m}", "--", W))
    tap_h = set(o("rev-list", f"{h}..{m}").split()); ds = [c for c in o("rev-list", "--ancestry-path", f"{b}..{m}").split() if c in tap_h]
    dai = max(dai, len(ds))
    luat = any(bl(c) != bl(b) for c in ds)
    nen_n, b_n, tip_n = nen_n + nen, b_n + luat, tip_n + (bl(m) != bl(b))
    if nen != luat:
        lech.append(M[:7])
print(f"gop={len(gop)} nen_chan={nen_n} luat_b_chan={b_n} tip_khac_B={tip_n} lech={len(lech)} khoang_dai_nhat={dai} giay={time.time() - t:.1f}")
print("lech:", " ".join(lech))
