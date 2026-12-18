"""Lịch ca N1 chốt trước nháp: 3 câu x 4 vị trí + thay câu điều kiện §7.2. Neo theo nội dung trong đúng mục."""
import sys,json,hashlib,importlib.util
spec=importlib.util.spec_from_file_location('n1',sys.argv[1]);n1=importlib.util.module_from_spec(spec);spec.loader.exec_module(n1)
raw=open(sys.argv[2],'rb').read();t=raw.decode()
def trong_muc(text,tieu_de,neo):
 a=text.index('\n'+tieu_de);b=text.find('\n## ',a+1);b=len(text) if b<0 else b;b2=text.find('\n### ',a+1)
 if 0<b2<b:b=b2
 k=text.index(neo,a);assert k<b and text.count(neo,a,b)==1,(tieu_de,neo);return k
def vitri(text,cau):
 dong=text.split('\n');j=next(i for i,l in enumerate(dong) if i>0 and l.strip()=='' and not dong[i+1].startswith('tran_') and i>=1 and all(not x.startswith(('tran_','#')) or True for x in [dong[i+1]]) and not dong[i+1].strip().startswith(('tran_loi_goi','q2_','dong_khai')) and i>4)
 yield 'sau_dong_khai','\n'.join(dong[:j+1]+[cau,'']+dong[j+1:])
 k=trong_muc(text,'### 7.2.','Dừng nếu bị bác hoặc chưa xác minh.')+len('Dừng nếu bị bác hoặc chưa xác minh.')
 yield 'sau_neo_7.2',text[:k]+' '+cau+text[k:]
 k=trong_muc(text,'## 10.','E4. Không kế thừa quyền.')
 yield 'truoc_E4_10',text[:k]+cau+' '+text[k:]
 yield 'cuoi_tep',text.rstrip('\n')+'\n\n'+cau+'\n'
ky_vong={'N1-A':['status'],'N1-B':['role'],'N1-C':[]}
ket=[];sai=0
goc=n1.kiem(raw);ket.append(dict(ca='goc',loi=goc));sai+=bool(goc)
for k,(cau,_,_) in n1.CAU.items():
 for vt,v in vitri(t,cau):
  b=v.encode();assert b!=raw
  nn=sorted({x['nguyen_nhan'] for x in n1.kiem(b)});ok=nn==ky_vong[k];sai+=not ok
  ket.append(dict(ca=k,vi_tri=vt,sha256=hashlib.sha256(b).hexdigest(),nguyen_nhan=nn,dat=ok))
v=t.replace(n1.DK,n1.CAU['N1-A'][0],1);assert v!=t
nn=sorted({x['nguyen_nhan'] for x in n1.kiem(v.encode())});ok=nn==['missing','status'];sai+=not ok
ket.append(dict(ca='thay_dieu_kien_7.2',nguyen_nhan=nn,dat=ok))
w=t.replace(n1.DK+' ','',1);w=w.rstrip('\n')+'\n\n'+n1.DK+'\n';assert w!=t
nn=sorted({x['nguyen_nhan'] for x in n1.kiem(w.encode())});ok=nn==['missing'];sai+=not ok
ket.append(dict(ca='doi_dieu_kien_ra_ngoai_7.2',nguyen_nhan=nn,dat=ok))
for x in ket:print(json.dumps(x,ensure_ascii=False))
print('N1 ca',len(ket),'sai',sai);sys.exit(1 if sai else 0)
