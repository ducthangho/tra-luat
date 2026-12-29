import sys,json
from pathlib import Path
sys.path.insert(0,'ops')
import don_rac_test as T
anchor='bn.them("thu_muc", p, "khong_do_duoc", ma="D8.neo", ghi_chu="không đọc được HEAD")'
actual, detail=T.chay_dot_bien('h5_sai_trang_thai','don_rac',anchor,anchor.replace('"khong_do_duoc"','"giu"'),'m13n5_git_phai_doc_dung_clone')
r={'mutant':'h5_sai_trang_thai','actual':actual,'detail':str(detail),'expected_for_reproduction':'SONG_SOT'}
print(json.dumps(r,ensure_ascii=False))
Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/h5-mutant.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
assert actual=='SONG_SOT'
