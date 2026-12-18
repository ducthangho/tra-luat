"""Bảng Q2 và envelope theo từng run: run.json có sẵn + hàng ngoài (không có run.json). Cận trên: mọi lượt đều tính vào envelope."""
import json,glob,hashlib,sys,datetime as d
goc,ngoai=sys.argv[1],sys.argv[2]
p=lambda s:d.datetime.fromisoformat(s.replace('Z','+00:00'))
pk=lambda t:'wp1765' if t>='2026-12-18T04:4' else 'wp1757'
hang=[];phut=0.0
for f in sorted(glob.glob(goc+'/*/run.json'),key=lambda f:json.load(open(f))['bat_dau_utc']):
  j=json.load(open(f));m=(p(j['ket_thuc_utc'])-p(j['bat_dau_utc'])).total_seconds()/60;phut+=m
  hang.append(dict(run_id=j['run_id'],packet=pk(j['bat_dau_utc']),ten=j.get('ten'),provider=j['provider'],agent=j.get('agent_da_khai') or j.get('agent_suy_ra'),
   bat_dau=j['bat_dau_utc'],ket_thuc=j['ket_thuc_utc'],phut=round(m,1),ma_thoat=j['ma_thoat'],trang_thai=j['trang_thai'],
   run_json_sha256=hashlib.sha256(open(f,'rb').read()).hexdigest(),tinh_envelope='có',tinh_phut_cloud='có'))
ng=json.load(open(ngoai))
for h in hang+ng: print(json.dumps(h,ensure_ascii=False))
tong=len(hang)+len(ng)
print(json.dumps(dict(tong_luot_co_run_json=len(hang),tong_luot_ngoai=len(ng),tong_envelope_can_tren=tong,con_lai_so_50=50-tong,phut_cloud_run_json=round(phut,1),con_lai_so_360=round(360-phut,1),
 q2_wp1765=dict(revision_da_review=1,codex_review_dac_ta_r2=0,vong_review_ma=0,codex_review_ma=0),
 ghi_chu='Phút cloud thiếu hai run R1 wp1757 (không có run.json). Tiền kiểm "9 lời gọi model" của wp1757 tách: 3 codex (22f41579, 1f3fed05, e86f5322) + 3 claude rc 0 (8d07b55f, aa8e1e15, e8e26080) + 52653404 CHAN 15, 625b4f47 rc 1, 5 local_process agy; con số 9 không khớp tách theo run nào, giữ như lời khai'),ensure_ascii=False))
