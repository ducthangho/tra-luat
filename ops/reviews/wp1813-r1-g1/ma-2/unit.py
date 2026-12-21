import sys
sys.path.insert(0,'.claude/dev')
import launcher_test as t
for n in dir(t):
 if n.startswith(('r1813_', 'r1803_', 't81_', 't83_', 'r766_', 't117_', 'r1252_trang_thai_khac')):
  print(n,getattr(t,n)())
