#!/usr/bin/env python3
"""T6 của DS1899-TINH-GIET-CHO-PHEP. do_nhieu.py KHO RA.json...: lấy MỌI đầu ra thật đã ghi, chèn từng mẩu nhiễu vào từng vị trí của stdout và stderr, thêm
hay bớt newline cuối, đổi mã thoát; `_ds_ngoai_bang` phải chê. Mẩu nào vẫn được nhận thì in ra, trừ hai chỗ khai ở §10: bên trong một chuỗi JSON của `status`
(kết quả vẫn là JSON đúng dạng) và bên trong đường dẫn (`wp55.json`, `*.yaml`)."""
import json, re, sys
sys.path.insert(0, sys.argv[1] + "/.claude/dev")
import packet_loop_test as T
R = sorted({tuple(x) for f in sys.argv[2:] for x in json.load(open(f))})
rut = lambda s: re.sub(r"[0-9a-f]{40}|[0-9a-f]{64}", lambda m: "a" * len(m[0]), re.sub(r"(?:/dev/shm|/tmp)/[^\s:]*/(?=[\w.-]+)", "/t/", s))  # khử trùng băm và đường dẫn tạm
S = {}
for l, rc, o, e in R:
    assert T._ds_ngoai_bang(l, rc, o.encode(), e.encode()) is None, (l, rc, o, e)
    a, b = (o, e) if l == "status" and rc == 0 else (rut(o), rut(e))
    if l == "status" and rc == 0: S.setdefault((l, rc, tuple(sorted(json.loads(o)))), (o, e))
    else: S.setdefault((l, rc, a, b), (o, e))
thu = lot = khai = 0; xau = {}
def nhan(l, rc, o, e): return T._ds_ngoai_bang(l, rc, o.encode(), e.encode()) is None
for (l, rc, *_), (o, e) in S.items():
    for m in ("KeyError: 'x'", "\n", " ", "\t", "Traceback (most recent call last):\n"):
        for kenh, s in (("o", o), ("e", e)):
            for i in range(len(s) + 1):
                t = s[:i] + m + s[i:]; thu += 1
                if not nhan(l, rc, *((t, e) if kenh == "o" else (o, t))): continue
                if l == "status" and rc == 0:
                    x = json.loads(t); ok = json.dumps(x, ensure_ascii=False, indent=2, sort_keys=True) + "\n" == t   # chỉ có thể nằm trong chuỗi
                else: ok = m == " " and any(a.start() < i < a.end() for a in re.finditer(T._DS_DUONG + r"(?:wp55\.json|\.yaml)", s))
                if ok: khai += 1
                else: lot += 1; xau.setdefault((l, rc, kenh, m, s[max(0, i - 25):i] + "§" + s[i:i + 15]), 0)
    for t in (o[:-1], o + "\n") if o else (): thu += 1; lot += nhan(l, rc, t, e)
    for t in (e[:-1], e + "\n") if e else (): thu += 1; lot += nhan(l, rc, o, t)
    for r in {0, 1, 2, 3, 4, 8, 11, 17} - {rc}: thu += 1; lot += nhan(l, r, o, e)
for k in {(a[0], a[1], a[2], a[3], a[4][:12]): a for a in xau}.values(): print("LỌT", k)
print(f"mẫu {len(S)}, phép thử {thu}, nhận ở chỗ đã khai {khai}, LỌT {lot}"); sys.exit(bool(lot))
