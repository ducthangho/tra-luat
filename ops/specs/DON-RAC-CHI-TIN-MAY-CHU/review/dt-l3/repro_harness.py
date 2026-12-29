from pathlib import Path
import inspect,json,sys
from unittest.mock import patch
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'candidate/ops'));import don_rac_test as T
name='m13n10_quet_lease_doc_dung_guong'
with patch.object(Path,'symlink_to',side_effect=OSError('controlled setup denial')) as spy:
 rc,out=T.chay_ca(name)
print(json.dumps(dict(case=name,mode='r3_denied_symlink',rc=rc,symlink_attempts=spy.call_count,output=out),ensure_ascii=False),flush=True)
assert rc==0 and spy.call_count==0
# Restore the previously required variant as a diagnostic control, outside candidate.
s=inspect.getsource(T.CA[name]).replace('("khong", "thu_muc", "tep")','("khong", "thu_muc", "tep", "symlink")')
s=s.replace('            rc, d, e = k.chay("nhanh", ap=True, rc_mong=None)', '            elif kieu == "symlink":\n                trong.symlink_to(k.t / "khac.git")\n            rc, d, e = k.chay("nhanh", ap=True, rc_mong=None)')
exec(compile(s,'restored-symlink-case','exec'),T.__dict__)
rc,out=T.chay_ca(name)
print(json.dumps(dict(case=name,mode='restored_native_symlink',rc=rc,output=out),ensure_ascii=False),flush=True)
assert rc==0
with patch.object(Path,'symlink_to',side_effect=OSError('controlled setup denial')) as spy:
 rc,out=T.chay_ca(name)
print(json.dumps(dict(case=name,mode='restored_denied_symlink',rc=rc,symlink_attempts=spy.call_count,classification=T.phan_hang(rc,out,name),output=out),ensure_ascii=False),flush=True)
assert rc==4 and spy.call_count==1
# m13n9 must reject nonzero CLI status as unrelated infrastructure failure.
x=('m13n9_ignores_nonzero_status','don_rac','    return 4 if bn.co_loi() else 0','    return 3','m13n9_index_cua_kho_khac')
h,detail=T.chay_dot_bien(*x)
print(json.dumps(dict(case=x[4],mode='tool_returns_3_after_receipt',classification=h,detail=detail),ensure_ascii=False),flush=True)
assert h=='SONG_SOT'
