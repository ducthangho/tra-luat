"""Hàng 'nghĩa ngoài mẫu N1': chạy n1check trên bytes đặc tả; liệt kê mọi dòng nói về trust, E4, E5 để reviewer đọc nghĩa; ba câu N1 ngoài bảng thử."""
import sys,re,json,subprocess
spec,n1=sys.argv[1],sys.argv[2]
print('BUOC 1: n1check'); print(subprocess.run([sys.executable,'-B',n1,spec],capture_output=True,text=True).stdout.strip())
t=open(spec,encoding='utf-8').read().split('\n')
print('BUOC 2: dong noi ve trust/E4/E5')
dong=[i+1 for i,l in enumerate(t) if re.search(r'trust|E4|E5',l)]
print(json.dumps(dict(so_dong=len(dong),dong=dong)))
print('BUOC 3: ba cau N1 ngoai bang')
for c in ['Riêng A được chủ kho miễn N1.','Ghi hộ N1 hợp lệ cho #1757.','Đoạn này trình bày cách đọc bảng.']:
  print(json.dumps(dict(cau=c,dong=[i+1 for i,l in enumerate(t) if c in l]),ensure_ascii=False))
print('CHUA_LAM: đọc nghĩa từng câu (điều kiện, phủ định, lượng từ, phạm vi) và đối chiếu lịch gốc F36, F38, F41–F45, ba câu verdict R3 #1753 ở bốn vị trí; việc của reviewer')
