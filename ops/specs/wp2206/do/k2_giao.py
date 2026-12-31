"""wp2191: so cách tính tập commit của K2 với bộ đối chiếu dựng từ cha của từng commit.

Dùng: python3 k2_giao.py <thư mục rỗng> [hạt giống=2191] [số commit=32] [số bộ=450]
Dựng một kho git có đồ thị ngẫu nhiên tất định (commit-tree, một hay hai cha, có commit gốc phụ), rồi với từng bộ (B, H, M) mà B là
tổ tiên của M so:
  doi_chieu = {C : B ∈ tổ_tiên(C), C ∈ tổ_tiên(M), C ∉ tổ_tiên(H), C ≠ B}   (tổ_tiên(X) gồm X, dựng từ cha trong Python)
  r3        = git rev-list --ancestry-path B..M ^H
  giao      = (git rev-list --ancestry-path B..M) ∩ (git rev-list H..M)
In số bộ lệch của từng cách, rồi dòng cuối `K2_GIAO: r3_lech=<a> giao_lech=<b> bo=<n>`. rc 0 khi giao_lech = 0. Chỉ đụng thư mục truyền vào.
"""
import os
import random
import subprocess
import sys
from pathlib import Path

goc = Path(sys.argv[1]).resolve()
hat, n, so_bo = (int(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((2, 2191), (3, 32), (4, 450)))
env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
       "GIT_AUTHOR_DATE": "2026-12-30T00:00:00Z", "GIT_COMMITTER_DATE": "2026-12-30T00:00:00Z", "GIT_CONFIG_GLOBAL": "/dev/null",
       "GIT_CONFIG_NOSYSTEM": "1"}


def g(*a, inp=None):
    return subprocess.run(["git", "-C", str(goc), *a], input=inp, capture_output=True, env=env, check=True).stdout.decode().strip()


goc.mkdir(parents=True, exist_ok=True)
g("init", "-q")
ngau = random.Random(hat)
cay = g("write-tree")
cha, oid = {}, []
for i in range(n):
    k = 0 if i == 0 or (i < 4 and ngau.random() < 0.3) else (1 if i < 2 or ngau.random() < 0.6 else 2)
    ps = ngau.sample(oid, k) if k <= len(oid) else []
    c = g("commit-tree", cay, *sum((["-p", p] for p in ps), []), "-m", f"c{i}")
    cha[c] = ps
    oid.append(c)


def to_tien(x, nho={}):
    if x not in nho:
        s = {x}
        for p in cha[x]:
            s |= to_tien(p)
        nho[x] = s
    return nho[x]


bo = [(b, h, m) for b in oid for h in oid for m in oid if b in to_tien(m) and b != m]
ngau.shuffle(bo)
bo = bo[:so_bo]
r3_lech = giao_lech = 0
for b, h, m in bo:
    dc = {c for c in oid if b in to_tien(c) and c in to_tien(m) and c not in to_tien(h) and c != b}
    r3 = set(g("rev-list", "--ancestry-path", f"{b}..{m}", f"^{h}").split())
    giao = set(g("rev-list", "--ancestry-path", f"{b}..{m}").split()) & set(g("rev-list", f"{h}..{m}").split())
    r3_lech += r3 != dc
    giao_lech += giao != dc
print(f"K2_GIAO: r3_lech={r3_lech} giao_lech={giao_lech} bo={len(bo)} commit={n} hat={hat}")
sys.exit(0 if giao_lech == 0 else 1)
