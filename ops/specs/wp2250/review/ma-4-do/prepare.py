from pathlib import Path
D=Path(__file__).parent
R=Path('/tmp/wp2250-m3')
f=(R/'f17.py').read_text()
f=f.replace('checkout r3','checkout r4').replace('4648541b219d23489a32a2cb1d2ee0adbf58b51a','86267affe370a9469a57d8204a7d7e24e35cc6cb').replace('dev = Path(".claude/dev").resolve()','dev = Path(__file__).resolve().parent/"head/.claude/dev"')
i=f.index('        assert rc == (12 if collision')
f=f[:i]+'''        assert rc == 0 and not t._txt(e).strip() and "ĐỦ ĐIỀU KIỆN MERGE" in t._txt(o)
'''
(D/'f17.py').write_text(f)
shared='''import sys,tempfile,json,os,subprocess
from pathlib import Path
from unittest.mock import patch
from io import StringIO
D=Path(__file__).resolve().parent
dev=D/'head/.claude/dev'
sys.path.insert(0,str(dev))
import packet_loop_test as t
g,cm,wf=t._g,t._k2b_cm,t._K2B_WF
prod=dev/'packet_loop.py'
source=prod.read_text()
def variant(name):
    return {'head':prod,'r3':D/'r3/.claude/dev/packet_loop.py','separated':D/'ranges/separated/packet_loop.py'}[name]
'''
a=(R/'ranges.py').read_text().replace('from diagnose import *',shared)
a=a.replace("prod if scname=='head' else D/'ranges'/scname/'packet_loop.py'","variant(scname)").replace("and scname=='head'", "and scname=='r3'")
a=a.replace("elif changed:assert 'khác base.sha' in t._txt(e)",'''elif changed:assert f"tại {data['M'][:12]} trên master ({data['M'][:12]}) khác base.sha {data['B'][:12]}, ngoài tổ tiên của {data['H'][:12]}" in t._txt(e)''').replace("else:assert not t._txt(e).strip()",'''else:assert not t._txt(e).strip() and data['H'] in t._txt(o)''')
a=a[:a.index('    directory=D/')] + '''    (D/'ranges'/'results.jsonl').write_text('')
''' + a[a.index('    with patch.dict(os.environ'):]
a=a.replace("('head','separated')","('r3','head','separated')")
a+='''
    def rows(path):
        values=[json.loads(line) for line in path.read_text().splitlines()]
        table={(r['kind'],r['distinct'],r['changed'],r['candidate']):r for r in values}
        assert len(values)==len(table)
        return table
    current=rows(D/'ranges/results.jsonl')
    old=rows(Path('/tmp/wp2250-m3/ranges/results.jsonl'))
    assert len(current)==27 and len(old)==18
    for (kind,distinct,changed,v),record in current.items():
        ref=old[kind,distinct,changed,'head' if v=='r3' else 'separated']
        assert all(record[k]==ref[k] for k in ('B','H','M','path','root_head','tree_B','tree_M','rc','stderr','stdout')), (record,ref)
        for pos in 'PQ':
            assert record[pos]['rc']==ref[pos]['rc'] and record[pos]['with_dash']==ref[pos]['with_dash']
            if kind==pos:assert "both revision and filename" in record[pos]['err']
    print('27/27 CLI replays matched r3 fixtures and reference outcomes')
'''
(D/'ranges.py').write_text(a)
