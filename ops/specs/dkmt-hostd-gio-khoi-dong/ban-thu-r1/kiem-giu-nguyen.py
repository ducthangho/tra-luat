# kiem-giu-nguyen.py <supervisor.rs nen> <supervisor.rs moi>: than cac ham sau phai giong nhau tung byte
import re,sys
HAM='start stop refresh_token cmd_start cmd_stop cmd_refresh_token stop_bridge stop_tracked is_ours process_image image_unless_ended image_from_stat bridge_runs refuse_running prepare_write prepare_state read_state update_host_state write_state status_json current hold_port'.split()
def than(s,ten):
    s=s[:s.index('#[cfg(test)]\nmod tests {')]
    return re.findall(r'^(?:pub )?fn '+ten+r'(?:<[^>]*>)?\(.*?^\}\n',s,re.S|re.M)
a,b=(open(p,encoding='utf-8').read() for p in sys.argv[1:3]); hong=0
for h in HAM:
    x,y=than(a,h),than(b,h); ok=bool(x) and x==y; hong+=not ok; print('GIONG' if ok else 'KHAC',h,len(x))
print(f'{len(HAM)-hong}/{len(HAM)}'); sys.exit(hong!=0)
