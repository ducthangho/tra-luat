import json,re,pathlib
from collections import Counter
D=pathlib.Path(__file__).resolve().parent
prev=D.parent/'wp2250-m2'
def read(p):return p.read_text(encoding='utf-8')
def results(d):
    return {p.parent.name:json.loads(read(p)) for p in (d/'probes').glob('*/result.json')}
def ok(ds):return all(a is None for a in ds.values())
def score(ds):return ('%s/%s' % (sum(a is None for a in ds.values()),len(ds))) if ds is not None else '—'
def code(s):return '`'+s.strip().replace('|','&#124;')+'`'
before,after=results(prev),results(D)
base=read(D/'head/.claude/dev/packet_loop.py')
assert base==read(prev/'head/.claude/dev/packet_loop.py')
ca={k.split()[1] for k in read(D/'focus.log').splitlines() if k.startswith('KE_CA ')}
assert len(ca)==36
old=sorted(before)
new=sorted(set(after)-set(old))
assert len(old)==55 and len(new)==17 and set(old)<=set(after),(len(old),new,set(old)-set(after))
s1=['# Ma trận đột biến độc lập · wp2250 · lượt 3','',
'HEAD `4648541b219d23489a32a2cb1d2ee0adbf58b51a`. Số xanh chia cho số ca đã chạy của từng bản. Cột r2 lấy từ `/tmp/wp2250-m2/probes`. Cột r3 lấy từ `probes/<tên>/result.json` của lượt này. Mỗi hàng thay đúng một dòng trong `.claude/dev/packet_loop.py`. Tên ca đỏ cho biết phép thử phân biệt được bản sao với HEAD. Sáu bản bỏ g chỉ chạy ca nhắm đích. Những hàng xanh toàn bộ cần xem thêm đầu vào phân biệt và phạm vi ở báo cáo.','',
'| Tên | Dòng | HEAD | Bản thử | r2 | r3 | Ca đỏ r3 |','|---|---:|---|---|---:|---:|---|']
def changed(p):
    got=read(p)
    orig=base.split('\n')
    lines=got.split('\n')
    assert len(orig)==len(lines)
    return [(i,a,b) for i,(a,b) in enumerate(zip(orig,lines),1) if a!=b]
for n in old+new:
    m=after[n]
    p=D/'probes'/n/'packet_loop.py'
    if n in old:assert p.read_bytes()==(prev/'probes'/n/'packet_loop.py').read_bytes(),n
    if n.startswith('unsanitized'):
        assert list(m)==['k2g2210_bien_git_thua_ke_khong_tac_dung'] and not ok(m),n
    else:assert set(m)==ca
    (i,x,y),=changed(p)
    red=', '.join(k for k,v in m.items() if v is not None) or '—'
    s1.append(f'| {n} | {i} | {code(x)} | {code(y)} | {score(before.get(n))} | {score(m)} | {red} |')
s1+=['','## Đột biến phối hợp về thông báo','','Tám thay đổi nằm trên tám lối ra riêng. Chạy chung trên 36 ca, rồi đối chiếu mỗi dòng riêng bằng đầu vào tương ứng trong `messages.py`. Chi tiết ở `messages.log` và `joint/result.json`.','','| Dòng | HEAD | Bản thử |','|---|---|---|']
joint=json.loads(read(D/'joint/result.json'))
assert set(joint)==ca and ok(joint)
rows=changed(D/'joint/packet_loop.py')
assert len(rows)==8
s1.extend(f'| {i} | {code(x)} | {code(y)} |' for i,x,y in rows)
(D/'ma-tran.md').write_text('\n'.join(s1)+'\n')
for label,group in [('prior',old),('r2 green',[n for n in old if ok(before[n])]),('new',new)]:
    alive=[n for n in group if ok(after[n])]
    print(label,len(group),'green',len(alive),alive,'red',len(group)-len(alive))
print('joint',score(joint))
print('by totals',Counter(score(v) for v in after.values()))
print('non-assertions',[(n,k,v[:90]) for n,r in after.items() for k,v in r.items() if v and 'AssertionError' not in v][:10])
