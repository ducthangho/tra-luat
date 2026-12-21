import sys
sys.path.insert(0,'.claude/dev')
import launcher_test as t
for lst in (t.DOT_BIEN,t.DOT_BIEN_HOOK,t.DOT_BIEN_HARNESS):lst[:]=[x for x in lst if x[0].startswith(('r1813_','r1803_','chup_cay_fail_closed_ca_may','job_pid_khong','job_bo_qua','none_nhom','windows_khong_co_duong','chup_cay_khong_fail'))]
assert t.chay_dot_bien()==(0,0)
