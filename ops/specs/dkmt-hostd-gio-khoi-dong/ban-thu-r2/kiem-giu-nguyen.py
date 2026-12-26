# kiem-giu-nguyen.py <supervisor.rs nen> <supervisor.rs moi>: doi nen theo bang THAY (moi cap dung mot lan) roi so
# tung byte: moi dong san xuat cua nen phai con nguyen, dung thu tu; in ra moi dong them.
import difflib,sys
sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.')
from thay import THAY
M=b'#[cfg(test)]\nmod tests {'
a,b=(open(p,'rb').read() for p in sys.argv[1:3]); a,b=a[:a.index(M)],b[:b.index(M)]
for x,y in THAY:
    assert a.count(x.encode())==1,x; a=a.replace(x.encode(),y.encode())
A,B=a.splitlines(True),b.splitlines(True); mat=0; them=[]
for op,i,j,k,l in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
    if op!='equal': mat+=j-i; them+=B[k:l]
print('cho doi',len(THAY),'| dong nen con nguyen',len(A)-mat,'/',len(A),'| dong them',len(them))
if len(sys.argv)>3: sys.stdout.buffer.write(b''.join(them))
sys.exit(mat!=0)
