#!/usr/bin/env python3
"""T5 của DS1899-TINH-GIET-CHO-PHEP. do_hang.py KHO RA.json...: mọi lời gọi đã ghi khớp đúng MỘT hàng, và không hàng nào thừa."""
import json, re, sys
sys.path.insert(0, sys.argv[1] + "/.claude/dev")
import packet_loop_test as T
R, dung = [x for f in sys.argv[2:] for x in json.load(open(f))], set()
for lenh, rc, o, e in R:
    if rc == 0:
        assert re.fullmatch(T._DS_RA[lenh], o, re.S) and not e, (lenh, o, e)
        dung.add(("ma0", lenh))
    else:
        h = [i for i, x in enumerate(T._DS_TU_CHOI[rc]) if re.fullmatch(x, e)]
        assert len(h) == 1, (rc, e, h)
        dung.add((rc, h[0]))
        if o:
            assert re.fullmatch(T._DS_RA_GATE, o), o
            dung.add(("gate", ""))
tat = {("ma0", x) for x in T._DS_RA} | {(rc, i) for rc, v in T._DS_TU_CHOI.items() for i in range(len(v))} | {("gate", "")}
print(f"lời gọi khác nhau {len(R)}, hàng {len(tat)}, hàng thừa {sorted(map(str, tat - dung))}")
sys.exit(bool(tat - dung))
