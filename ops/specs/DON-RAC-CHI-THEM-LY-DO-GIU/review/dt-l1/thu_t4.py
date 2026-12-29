import sys,json,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'cay/ops'))
import don_rac_test as T

def valid():
    with T.kho() as k:
        k.nhanh('x')
        goc,_=T.dung_may(k,'c1','x')
        T.chay_may(k,goc)

def base_stops():
    with T.kho() as k:
        k.nhanh('x')
        goc,c1=T.dung_may(k,'c1','x')
        T.dung_may(k,'c2','x')
        T.g(c1,'tag','-am','local','local','HEAD^{tree}')
        T.lam_cu(c1)
        T.chay_may(k,goc)

def no_calls():
    return

def unrelated_failure():
    raise RuntimeError('setup_failure_before_any_call')

T.CA={'positive_control':valid,'base_stops':base_stops} if sys.argv[1]=='base_stops' else {'no_calls':no_calls} if sys.argv[1]=='empty' else {'positive_control':valid,'setup_error':unrelated_failure}
source=(R/'cay/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/do_don_dieu.py').read_text()
source=source.replace('ThreadPoolExecutor(6)','ThreadPoolExecutor(1)')
if len(sys.argv)>2:
    source=source.replace('elif n is None: dem["nen_dung"] += 1', 'elif n is None:\n            dem["nen_dung"] += 1\n            if m: sai.append((ten.ca, sorted(m)))')
sys.argv=['do_don_dieu.py',str(R/'cay/ops'),'/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py']
exec(compile(source,'do_don_dieu.py','exec'))
