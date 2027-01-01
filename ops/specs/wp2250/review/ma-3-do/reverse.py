from pathlib import Path
import sys, tempfile
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'ab/.claude/dev'))
import packet_loop_test as t
case='k2g2210_nhanh_phu_truoc_b_cho_qua'
with tempfile.TemporaryDirectory(dir=D) as td:
    for name in ['head','ab']:
        result=t.chay_suite(D/name/'.claude/dev/packet_loop.py',Path(td)/name,{case})
        print(name,result)
        if name=='head':assert result=={case:None}
        else:assert 'tệp workflow đã đổi' in str(result[case]) and '12' in str(result[case])
