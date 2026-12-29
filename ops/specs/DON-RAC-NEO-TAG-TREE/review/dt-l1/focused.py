import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'candidate'/'ops'))
import don_rac_test as T

tests = ('m13n1_tag_khong_tro_commit_tren_may_chu', 'm13n2_tag_khong_tro_commit_chi_o_clone',
         'm13n3_tag_chu_thich_cuc_bo_tro_commit_da_len', 'm13c_neo_chi_cuc_bo', 'm13d_neo_stash')
for name in tests:
    rc, output = T.chay_ca(name)
    print(json.dumps({'type':'test', 'name':name, 'rc':rc, 'output':output}, ensure_ascii=False), flush=True)
for mutant in T.DOT_BIEN:
    if mutant[0] in ('neo_chi_nhanh', 'neo_bo_stash') or mutant[0].startswith(('neo_bo_doi', 'neo_bo_tag', 'neo_lay_ref', 'neo_khong_phai', 'neo_tag_', 'neo_khong_boc')):
        grade, output = T.chay_dot_bien(*mutant[:5])
        print(json.dumps({'type':'mutant', 'name':mutant[0], 'grade':grade, 'output':output}, ensure_ascii=False), flush=True)
for name in tests[:3]:
    grade, output = T.chay_dot_bien('unrelated_stop', 'don_rac', 'def dung_guong(a) -> Path:\n',
                                 'def dung_guong(a) -> Path:\n    raise Dung(3, "UNRELATED_SETUP_FAILURE")\n', name)
    print(json.dumps({'type':'oracle_control', 'name':name, 'grade':grade, 'output':output}, ensure_ascii=False), flush=True)
