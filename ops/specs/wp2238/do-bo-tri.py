# Gọi sua_ngam của T trên 12 bố trí; cột cuối so băm mọi tệp trong thư mục git trước và sau. Dùng: python3 -B do-bo-tri.py <cay-T>/ops <thư mục tạm có sẵn>
import sys,os,subprocess as sp,tempfile,hashlib
sys.path.insert(0,sys.argv[1]); import don_rac as m
from pathlib import Path
t=Path(tempfile.mkdtemp(dir=sys.argv[2])); os.environ['GIT_CONFIG_GLOBAL']='/dev/null'
g=lambda c,*a: sp.run(['git','-C',str(c),'-c','user.name=a','-c','user.email=a@a',*a],check=True,capture_output=True,text=True).stdout
n=t/'n'; n.mkdir(); g(n,'init','-q','-b','master')
for x in ('a','b','d/c','d/e'): (n/x).parent.mkdir(exist_ok=True); (n/x).write_text(x+'\n'*3)
g(n,'add','.'); g(n,'commit','-qm','x')
def moi(k): c=t/k; g(t,'clone','-q',str(n),str(c)); return c
def bam(c): return {str(p.relative_to(c)):hashlib.sha256(p.read_bytes()).hexdigest() for p in c.rglob('*') if p.is_file()}
def do(ten,c,mong):
    gd=m.gitdir_cua(c); a=bam(gd); r=m.sua_ngam(c); print(ten,r,'DUNG' if r==mong else 'SAI','git khong doi' if a==bam(gd) else 'GIT DOI')
do('sach',moi('sach'),False)
c=moi('sparse'); g(c,'sparse-checkout','set','--no-cone','/a'); do('sparse',c,False)
c=moi('sparse2'); g(c,'sparse-checkout','set','--no-cone','/a'); (c/'b').write_text('khac\n'); do('sparse, tep ngoai vung ton tai va khac (status da neu)',c,False)
c=moi('staged'); (c/'a').write_text('z'); g(c,'add','a'); do('staged',c,False)
c=moi('mv'); g(c,'mv','a','a2'); do('doi ten da staged',c,False)
c=moi('mvan'); g(c,'mv','a','a2'); g(c,'update-index','--assume-unchanged','b'); (c/'b').write_text('s'); do('doi ten + sua an',c,True)
c=moi('goc'); w=t/'w'; g(c,'worktree','add','-q','--detach',str(w)); do('worktree sach',w,False)
g(w,'update-index','--skip-worktree','a'); (w/'a').write_text('s'); do('worktree sua an',w,True)
c=moi('fsm'); g(c,'update-index','--split-index'); do('split-index',c,False)
c=moi('crlf'); g(c,'config','core.autocrlf','true'); (c/'a').write_bytes(b'a\r\n\r\n\r\n'); do('autocrlf, dia CRLF',c,False)
c=moi('ita'); (c/'moi').write_text('x'); g(c,'add','-N','moi'); do('intent-to-add',c,False)
c=moi('rmc'); g(c,'rm','-q','--cached','a'); (c/'a').write_text('doi'); do('go khoi index, con tren dia',c,False)
