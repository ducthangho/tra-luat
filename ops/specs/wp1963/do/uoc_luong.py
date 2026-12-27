#!/usr/bin/env python3
"""wp1963 r2: đọc `registry-7.json` (trích từ log bước `test registry`) và in phần thời gian chồng được của từng lượt.

`truoc` = từ lúc gọi lệnh tới lúc bộ đầu bắt đầu (tiền kiểm + phản chứng); `bo` = từ bộ đầu bắt đầu tới bộ cuối xong, N=2.
`tran_giam` = min(truoc, bo): CẬN TRÊN của số giây bớt được khi hai phần chạy cùng lúc mà không phần nào chậm đi.
`chiem_suat` = số giây bớt được nếu phản chứng CHIẾM một trong hai luồng bộ (cách của r1), mô phỏng theo thứ tự đăng ký.
Dùng: python3 -B ops/specs/wp1963/do/uoc_luong.py"""
import heapq
import json
import pathlib
import statistics

ds = json.loads(pathlib.Path(__file__).with_name("registry-7.json").read_text(encoding="utf-8"))
tran = []
for r in ds:
    a, b = r["truoc_bo_dau_giay"], r["bo_dau_den_bo_cuoi_giay"]
    tran.append(min(a, b))
    luong = [0.0, a]
    for x in r["bo"]:
        heapq.heappush(luong, heapq.heappop(luong) + x[3])
    chiem = a + b - max(luong)
    print(f"run {r['run']}: N={r['N']} nhân={r['nhan']} bộ={len(r['bo'])} truoc={a/60:.1f} bo={b/60:.1f} nay={(a+b)/60:.1f} "
          f"tran_giam={min(a, b)/60:.1f} phút ({100*min(a, b)/(a+b):.0f}%) chiem_suat={chiem/60:.1f}")
print(f"TỔNG: {len(ds)} lượt · trung vị tran_giam {statistics.median(tran)/60:.1f} phút · nhỏ nhất {min(tran)/60:.1f} · lớn nhất {max(tran)/60:.1f}")
