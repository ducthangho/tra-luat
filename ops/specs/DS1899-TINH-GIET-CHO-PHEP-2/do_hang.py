#!/usr/bin/env python3
"""T5 của DS1899-TINH-GIET-CHO-PHEP-2. do_hang.py KHO RA.json...: hợp mọi tệp rồi khử trùng theo (lệnh, mã, stdout, stderr); mỗi lời gọi được `_ds_ngoai_bang`
nhận, bằng đúng MỘT hàng của bảng từ chối khi mã khác 0; và không hàng nào thừa."""
import json, sys
sys.path.insert(0, sys.argv[1] + "/.claude/dev")
import packet_loop_test as T
R, dung, bang = {tuple(x[:4]): x[4:] for f in sys.argv[2:] for x in json.load(open(f))}, set(), dict(T._DS_TU_CHOI)
for (lenh, rc, o, e), (sd, *bn) in R.items():
    dat = lambda: T._ds_ngoai_bang(lenh, rc, o.encode(), e.encode(), sd, bn) is None
    assert dat(), (lenh, rc, o, e)
    if rc == 0: dung.add(("ma0", lenh)); continue
    h = []
    for i, x in enumerate(bang[rc]):
        T._DS_TU_CHOI[rc] = (x,); h += [i] * dat()
    T._DS_TU_CHOI[rc] = bang[rc]
    assert len(h) == 1, (rc, e, h)
    dung.add((rc, h[0]))
    if o: dung.add(("gate", ""))
tat = {("ma0", x) for x in (*T._DS_RA, "status")} | {(rc, i) for rc, v in bang.items() for i in range(len(v))} | {("gate", "")}
print(f"lời gọi khác nhau sau khử trùng {len(R)}, hàng {len(tat)}, hàng thừa {sorted(map(str, tat - dung))}")
sys.exit(bool(tat - dung))
