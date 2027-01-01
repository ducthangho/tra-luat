from pathlib import Path
from collections import Counter
import json,re,hashlib,subprocess
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(x):return (D/x).read_text()
p=D/'bao-cao.md'
assert read('before')==read('after')
assert read('snapshot.log')==read('snapshot-after.log')
manifest=sha(D/'after')
assert manifest in read('snapshot.log')
rows=read('replay.log').strip().splitlines()
assert len(rows)==20 and all(x.endswith(' 0') for x in rows)
assert 'TT_MANH: rc=0 ca=36 dot_bien=95 luot=95' in read('focus.log')
assert len(re.findall('AssertionError',read('fixtures.log')))==60
assert read('kiem-verdict.log').strip()=='kiem-verdict HỢP LỆ: wp2250 ma-3 ket_luan=changes_requested'
assert len(read('ranges/results.jsonl').splitlines())==18
assert 'prior 55 green 3 ' in read('matrix.log')
assert 'new 17 green 17 ' in read('matrix.log')
assert 'r2 green 28 green 3 ' in read('matrix.log')
assert 'joint 36/36' in read('matrix.log')
assert 'kinds 7 pairs 49 count Counter({12: 132, 0: 64})' in read('kinds.log')
assert 'DAG 37 nodes 18 tips Counter({0: 36, 12: 36})' in read('dag.log')
assert len(read('order.log').strip().splitlines())>=10
assert len(list((D/'probes').glob('*/result.json')))==72
assert len(read('redo.log').split(' / '))==54
assert len(read('extra.log').split(' / '))==18
assert sha(D/'ma-3.json')==read('make.log').split()[0]
s=read('bao-cao.md')
data={'RCREDO':'0','RCEXTRA':'0','RCMATRIX':'0','RCSNAP':'0, 0, 0','RCVERDICT':'0, 0',
      'VALID':'`'+read('kiem-verdict.log').strip()+'`',
      'HASH':sha(D/'ma-3.json'),
      'MATRIX':'`ma-tran.md` đối chiếu đúng 55 bản r2. Trong 28 bản từng qua đủ 34 ca, 25 bản nay bị bắt. Còn fixedTimeout, afterDeadline và noSha. 17 bản đơn mới qua 36/36, gồm modeKind chưa có đầu vào phân biệt. Sáu bản bỏ g đều đỏ trên ca đo riêng.',
      'SNAP':f'{len(read("after").splitlines()):,} tệp kể cả Git. HEAD/tree, index, diff, mode và băm nội dung khớp. Không có tệp untracked hoặc ignored, status chỉ liệt kê thư mục .codex/. SHA-256 của cả hai danh sách là `{manifest}`.'.replace('22,931','22.931')}
for k,v in data.items():s=s.replace('@'+k+'@',v)
assert not re.search(r'@[A-Z]+@',s)
assert s.count('KET_LUAN:')==1 and s.rstrip().endswith('KET_LUAN: request_changes')
p.write_text(s)
print('Bao cao, JSON, matrix, snapshots and logs agree')
