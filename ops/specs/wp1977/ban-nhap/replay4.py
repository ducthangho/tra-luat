import sys
sys.path.insert(0,'ban_nhap/ops')
from don_rac_test import *
def plan(k,b):
 goc,c=dung_may(k,'c8',b)
 d=k.chay('nhanh',packet=7,dot=2,nha=SHA0,rc_mong=0)[1]
 print(b,'branch',tt(d,'nhanh',b),'tag',tt(d,'tag','luu-tru/'+b))
 k.pr(30,b,g(k.w,'rev-parse',b))
 print('pr',tt(k.chay('pr',packet=7,land=11,rc_mong=0)[1],'pr','#30'),'clone',tt(chay_may(k,goc,packet=7)[1],'thu_muc',c))
for old in [True,False]:
 with kho() as k:
  s,_=dung_packet(k)
  g(k.w,'merge','--squash','ops/wp7-lease');g(k.w,'commit','-qm','squash');g(k.w,'push','-q','origin','master')
  k.pr(11,'claude/wp7',s,merged=True,state='closed',mc=g(k.w,'rev-parse','master'))
  if old:
   k.nhanh('claude/wp8')
   MA['don_rac']=Path('../repo/ops/don_rac.py').resolve()
   plan(k,'claude/wp8')
   MA['don_rac']=Path('ban_nhap/ops/don_rac.py').resolve()
   continue
  b='ops/wp7-lease-cu'
  d7,n7=k.lease('wp7-r1-g1',7,'claude/wp7',False,da_bi_thay_the='wp8-r1-g1')
  d8,n8=k.lease('wp8-r1-g1',8,'claude/wp8',False,thay_the_cho=['wp7-r1-g1'])
  k.nhanh(b,tu='ops/wp7-lease',tep={d7:n7,d8:n8,'ops/specs/wp8-r2.md':'# wp8 r2'})
  print('head',g(k.w,'rev-parse',b))
  print('before',tt(k.chay('nhanh',packet=7,dot=2,nha=SHA0)[1],'nhanh',b))
  k.nhanh('ops/wp8-lease',tep={d8:n8});k.gop('ops/wp8-lease')
  print('head',g(k.w,'rev-parse',b),'equal',g(k.w,'rev-parse',b+':'+d8)==g(k.w,'rev-parse','master:'+d8),'tomb',g(k.w,'rev-parse',b+':'+d7)!=g(k.w,'rev-parse','master:'+d7))
  plan(k,b)
with kho() as k:
 s,_=dung_packet(k)
 s8=k.nhanh('claude/wp8',tep={'a':'base'})
 goc,c=dung_may(k,'c7')
 out=k.t/'ngoai';g(c,'worktree','add','-q','--detach',out,s8)
 (out/'a').write_text('index');g(out,'add','a');(out/'a').write_text('different')
 print(g(out,'rev-parse','--git-dir'),g(out,'show',':a'),(out/'a').read_text())
 g(goc,'branch','claude/wp7','origin/claude/wp7')
 w=k.t/'w8';g(goc,'worktree','add','-q','-B','claude/wp8',w,s8)
 lam_cu(c);lam_cu(w)
 for p in [7,None]:
  d=chay_may(k,goc,packet=p)[1];print(p,tt(d,'thu_muc',c),tt(d,'thu_muc',w))
