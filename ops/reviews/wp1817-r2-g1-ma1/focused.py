import sys
sys.path.insert(0,'.claude/dev')
import launcher_test as m
m.DOT_BIEN.clear()
m.DOT_BIEN_HOOK.clear()
m.DOT_BIEN_HARNESS[:]=[x for x in m.DOT_BIEN_HARNESS if x[0].startswith('r1817_') or x[0] in ('wp1079_lap_ca_tin_stdout','wp1079_lap_ca_bo_kiem_nonce','wp1117_lap_ca_bo_kiem_kieu_record','wp1117_bo_kiem_loai')]
print('count',len(m.DOT_BIEN_HARNESS))
assert m.chay_dot_bien()==(0,0)
