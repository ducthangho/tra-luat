from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent
O=Path('/tmp/wp2250-m1')
def records(d):
    return {p.parent.name:json.loads(p.read_text()) for p in (d/'probes').glob('*/result.json')}
old,now=records(O),records(D)
ids={r.split()[1] for r in (D/'focus.log').read_text().splitlines() if r.startswith('KE_CA ')}
assert len(ids)==34
full={n:v for n,v in now.items() if len(v)>1}
each={n:v for n,v in now.items() if len(v)==1}
print('count',len(full),len(each))
assert len(full)==49 and len(each)==6
assert all(set(v)==ids for v in full.values())
assert all(list(v)==['k2g2210_bien_git_thua_ke_khong_tac_dung'] and all(v.values()) for v in each.values())
green=lambda z:all(v is None for v in z.values())
survivors={n for n,v in old.items() if len(v)==31 and green(v)}
assert len(survivors)==20 and not survivors-set(full)
print('r1 survived both',sorted(n for n in survivors if green(now[n])))
print('r1 killed now',sorted(n for n in survivors if not green(now[n])))
print('r2 survive',len([n for n in full if green(now[n])]),sorted(n for n in full if green(now[n])))
print('r2 killed',len([n for n in full if not green(now[n])]),sorted(n for n in full if not green(now[n])))
text=['# Đối chiếu đột biến độc lập','', 'Mỗi biến thể thay một dòng của `.claude/dev/packet_loop.py` từ HEAD. Kết quả từng ID ở `probes/<tên>/result.json`. Ở hàng noSort, PYTHONHASHSEED bằng 3 và thời điểm tác giả, người tạo commit đều là 2025-07-07T02:03:04Z.','', '| Tên | Dòng | Neo | Thay bằng | Số ca xanh r1 | Số ca xanh r2 | Ca đỏ r2 |','|---|---:|---|---|---|---|---|']
base=(D/'head/.claude/dev/packet_loop.py').read_text().splitlines()
def score(rec):
    if not rec:return '—'
    return f'{sum(x is None for x in rec.values())}/{len(rec)}'
for n,rec in sorted(now.items()):
    orig=n
    if n.startswith('unsanitized'):
        orig='unsanitized'+str({3266:3266,3268:3268,3274:3273,3276:3275,3281:3278,3294:3291}[int(n[11:])])
    var=(D/'probes'/n/'packet_loop.py').read_text().splitlines()
    assert len(base)==len(var)
    line,=[i for i,(x,y) in enumerate(zip(base,var)) if x!=y]
    def fmt(s):return '`'+s.strip().replace('|','&#124;')+'`'
    red=', '.join(k for k,v in rec.items() if v is not None) or '—'
    text.append(f'| {n} | {line+1} | {fmt(base[line])} | {fmt(var[line])} | {score(old.get(orig))} | {score(rec)} | {red} |')
(D/'ma-tran.md').write_text('\n'.join(text)+'\n')
