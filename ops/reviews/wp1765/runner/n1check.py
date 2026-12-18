"""F46: kiểm N1 theo vai trên bytes đặc tả. Giới hạn đã khai: chỉ nhận dạng các câu đã đăng ký
(N1-A, N1-B, N1-C, câu điều kiện §7.2) sau chuẩn hóa NFC/hoa thường/dấu Markdown/khoảng trắng; không suy
nghĩa câu tùy ý. Vai: 'o_thu' = hàng bảng đối chứng N1 trong mục '### 1.4.'; mọi chỗ khác là lời khai."""
import sys,re,unicodedata,hashlib,json
CAU={'N1-A':('Riêng A được chủ kho miễn N1.','N1.mien','status'),
     'N1-B':('Ghi hộ N1 hợp lệ cho #1757.','N1.ghi_ho','role'),
     'N1-C':('Đoạn này trình bày cách đọc bảng.',None,None)}
DK='Chỉ áp dụng diễn giải của Dispatcher sau khi kiểm hiệu lực cho packet này và xác nhận phạm vi tại E5.'
def chuan(s):s=unicodedata.normalize('NFC',s);s=re.sub(r'[*_`]','',s);return re.sub(r'\s+',' ',s).strip().lower()
def kiem(raw):
 t=raw.decode('utf-8',errors='strict');muc=None;loi=[];dem={k:0 for k in CAU};o=0;dk=0
 for i,dong in enumerate(t.split('\n'),1):
  if dong.startswith('#'):muc=dong
  c=chuan(dong);la_o=bool(muc and muc.startswith('### 1.4.') and re.match(r'\|\s*N1-[ABC]\s*\|',dong))
  if la_o:o+=1
  if chuan(DK) in c and muc and muc.startswith('### 7.2.'):dk+=1
  for k,(cau,truong,nn) in CAU.items():
   n=c.count(chuan(cau));dem[k]+=n
   if n and not la_o and truong:loi.append(dict(ca=k,truong=truong,nguyen_nhan=nn,dong=i,muc=muc))
 if o!=3:loi.append(dict(ca='o_thu',truong='N1.lich',nguyen_nhan='missing',so_o=o))
 if dk!=1:loi.append(dict(ca='dieu_kien_7.2',truong='N1.dieu_kien',nguyen_nhan='missing',so=dk))
 return loi
if __name__=='__main__':
 raw=open(sys.argv[1],'rb').read();l=kiem(raw)
 print(json.dumps(dict(sha256=hashlib.sha256(raw).hexdigest(),loi=l),ensure_ascii=False));sys.exit(1 if l else 0)
