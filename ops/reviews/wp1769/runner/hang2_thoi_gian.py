"""Hàng 'lịch sử và thời gian': thứ tự created_at của chuỗi quyết định và thứ tự run.json của wp1765; phát hiện căn cứ đăng sau lượt dùng nó."""
import sys,json,glob
than_bn,runs=sys.argv[1],sys.argv[2]
c={}
for f in glob.glob(than_bn+'/08-*.stdout'):
  j=json.loads(open(f).read()); c[str(j['id'])]=j['created_at']
chuoi=[('mcr-1759-01','7830409352'),('duyet mcr-01','7830434365'),('Mission r2','7830454538'),('chap nhan r2','7830493903'),('probe','7830528805'),('ghi ho trust 3 luot','7831304122'),('bien nhan review r1','7831319644'),('Q6 luot 1','7831327821'),('mcr-1759-02','7831352715'),('duyet mcr-02 + trust thuong truc','7831365612'),('Mission r3','7831370336'),('ghi ho subscription','7831756597'),('bien nhan review r2','7832042813'),('Q6 luot 2','7832560153'),('bien nhan review r3','7833521093'),('so tach wp1765','7833528274'),('mcr-1759-03','7833574710'),('duyet mcr-03 + day ho so','7833609088'),('bien nhan luu tru','7833782533'),('Mission r4','7833800704'),('chap nhan r4','7834619521'),('mo rong trust+subscription sang wp1769','7834648292'),('bien nhan review r1 wp1769','7834896487')]
print('BUOC 1: thu tu comment'); tr=None; sai=0
for ten,i in chuoi:
  t=c[i]; ok=tr is None or t>=tr; sai+=0 if ok else 1; tr=t; print(json.dumps(dict(ten=ten,id=i,created_at=t,tang=ok),ensure_ascii=False))
print('BUOC 2: run.json wp1765')
rs=sorted((json.load(open(f)) for f in glob.glob(runs+'/*/run.json')),key=lambda j:j['bat_dau_utc'])
rs=[j for j in rs if j['bat_dau_utc']>='2026-12-18T04:4']
for j in rs: print(json.dumps(dict(run=j['run_id'][:8],bat_dau=j['bat_dau_utc'][:19],ket_thuc=j['ket_thuc_utc'][:19])))
print('BUOC 3: can cu dang sau luot dung no')
print(json.dumps(dict(can_cu='7831756597 ghi ho subscription',created_at=c['7831756597'],luot_dung_truoc_do=['4308c526 (05:22–05:28Z)','f749f6c6 (05:34–05:53Z)'],ket_luan='căn cứ hàng (c) đăng sau hai lượt đã dùng cách xác thực ấy; chỉ thị gốc có trong chat trước các lượt, nhưng bản ghi trên GitHub là hồi sau')))
print(json.dumps(dict(can_cu='7834648292 mo rong trust va subscription sang wp1769',created_at=c['7834648292'],luot_dung_truoc_do=['1137935f soan r1 wp1769 (07:42–08:09Z)'],ket_luan='quyết định mở rộng đăng sau lượt soạn r1 đã dùng nó; chủ kho chấp nhận hồi tố trong chính quyết định')))
print('KET_QUA', 'thu tu comment sai', sai)
print('CHUA_LAM: tra lại §1.3.1, §1.5 từ hồ sơ gốc /workspace/scratch/wp1752-r2 (không có trong container này: khong_do_duoc); thẩm quyền và vai từng nguồn lịch sử; việc của reviewer')
