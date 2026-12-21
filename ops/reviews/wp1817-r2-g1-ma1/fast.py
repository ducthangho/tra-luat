import sys
sys.path.insert(0,'.claude/dev')
import launcher_test as m
for f in m.CA:
 if f.__name__.startswith(('t116_','t117_','r1817_','r1079_cham_lap_ca','r1079_harness_duoi_stdout','r1122_reporter_giu_loai')):
  print(f.__name__,f())
s=open('.claude/dev/launcher_test.py').read()
s=s.split('\nDOT_BIEN_HARNESS = [')[0]+'\n\n\ndef chay_dot_bien()'+s.split('\n]\n\n\ndef chay_dot_bien()')[1]
for n,cap,_ in m.DOT_BIEN_HARNESS:
 for a,b in ([cap] if isinstance(cap,tuple) else cap):
  if s.count(a)!=1: print('BAD',n,s.count(a),a[:80]);raise SystemExit(2)
print('all harness anchors',len(m.DOT_BIEN_HARNESS))
