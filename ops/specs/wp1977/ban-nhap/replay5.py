import sys
sys.path.insert(0,'ban_nhap/ops')
from don_rac_test import *
for auto in (True,False):
 with kho() as k:
  s,_=dung_packet(k)
  k.gop('ops/wp7-lease')
  b='claude/wp7' if auto else 'ops/wp7-lease-cu'
  neu=[] if auto else [b]
  d7,n7=k.lease('wp7-r1-g1',7,'claude/wp7',False,da_bi_thay_the='wp8-r1-g1')
  d8,n8=k.lease('wp8-r1-g1',8,'claude/wp8',False,**({} if auto else {'thay_the_cho':['wp7-r1-g1']}))
  h=k.nhanh(b,tep={d8:n8,'ops/specs/wp8-r2.md':'# wp8 r2'})
  def plan():
   br=k.chay('nhanh',packet=7,nhanh=neu,dot=2,nha=SHA0,rc_mong=0)[1]
   print(b,h[:8],tt(br,'nhanh',b),tt(br,'tag','luu-tru/'+b))
  plan()
  k.nhanh('ops/wp8-lease',tep={d8:n8} if auto else {d8:n8,d7:n7})
  k.gop('ops/wp8-lease')
  plan()
  k.pr(11,'claude/wp7',s,merged=True,state='closed',mc=g(k.w,'log','-1','--format=%H','--grep=^gop claude/wp7$','master'))
  k.pr(30,b,h)
  goc,c=dung_may(k,'wp8',b)
  print('delta',g(k.w,'diff','--name-only','master',b),'pr',tt(k.chay('pr',packet=7,nhanh=neu,land=11)[1],'pr','#30'),'clone',tt(chay_may(k,goc,packet=7,nhanh=neu)[1],'thu_muc',c))
