"""Bảng Q2 và envelope theo từng run, đủ cột model và sáu trục (bốn trục Q2 của wp1765, hai trục envelope Mission)."""
import json,glob,hashlib,sys,os,datetime as d
goc,ngoai=sys.argv[1],sys.argv[2]
p=lambda s:d.datetime.fromisoformat(s.replace('Z','+00:00'))
VAI={'62e714e4':'probe Executor','47ac0c9f':'soạn r1','4308c526':'review dac_ta/1','f749f6c6':'soạn r2','8378da86':'review dac_ta/2','f1bf87d4':'soạn r3','e3899c06':'review dac_ta/3','1137935f':'soạn r1 wp1769','7b11acc1':'review dac_ta/1 wp1769','bb9d8abc':'soạn r2 wp1769'}
def model(dr):
  f=os.path.join(dr,'stdout.log')
  if not os.path.exists(f): return 'khong_do_duoc: gói WP1757-B chỉ có run.json, không có stdout.log'
  t=open(f).read()
  try: return ','.join(json.loads(t[t.index('{'):]).get('modelUsage',{}).keys()) or 'khong_co_modelUsage'
  except Exception as e: return 'khong_do_duoc: '+type(e).__name__
hang=[];phut=0.0
for f in sorted(glob.glob(goc+'/*/run.json'),key=lambda f:json.load(open(f))['bat_dau_utc']):
  j=json.load(open(f));m=(p(j['ket_thuc_utc'])-p(j['bat_dau_utc'])).total_seconds()/60;phut+=m
  pk='wp1769' if j['bat_dau_utc']>='2026-12-18T07:40' else ('wp1765' if j['bat_dau_utc']>='2026-12-18T04:4' else 'wp1757'); s=j['run_id'][:8]; vai=VAI.get(s,'')
  q=lambda c,l:('tính: '+l) if c else ('không tính: '+l)
  hang.append(dict(run_id=j['run_id'],packet=pk,vai=vai or j.get('ten'),provider=j['provider'],model=model(os.path.dirname(f)),agent=j.get('agent_da_khai') or j.get('agent_suy_ra'),
   bat_dau=j['bat_dau_utc'],ket_thuc=j['ket_thuc_utc'],phut=round(m,1),ma_thoat=j['ma_thoat'],trang_thai=j['trang_thai'],run_json=os.path.relpath(f,goc),run_json_sha256=hashlib.sha256(open(f,'rb').read()).hexdigest(),
   q2_revision=q(pk in ('wp1765','wp1769') and vai.startswith('review'),('review đặc tả của '+pk+' đánh dấu revision đã qua review') if pk in ('wp1765','wp1769') and vai.startswith('review') else ('không phải review đặc tả của '+pk)),
   q2_codex_dac_ta=q(False,'không phải lời gọi Codex review đặc tả của wp1765' if not(pk=='wp1765' and j['provider']=='openai_codex') else ''),
   q2_vong_ma=q(False,'chưa có review mã'),q2_codex_ma=q(False,'chưa có review mã'),
   env_luot=q(True,'mọi lượt Common Launch của Mission tính vào max_agent_invocations (cận trên)'),
   env_phut=q(True,'phút cloud từ bat_dau đến ket_thuc')))
ng=json.load(open(ngoai))
for h in ng:
  h.update(model='khong_do_duoc',q2_revision='không tính: wp1757',q2_codex_dac_ta='không tính: wp1757',q2_vong_ma='không tính: chưa có review mã',q2_codex_ma='không tính: chưa có review mã',
   env_luot='tính: cận trên',env_phut=('không tính: Desktop, không phải cloud' if 'Desktop' in h['ten'] else 'tính: cận trên tối đa 18 phút cho hai run R1 (theo verdict-r2 §3)' if 'R1' in h['ten'] else 'tính: 0 phút'))
for h in hang+ng: print(json.dumps(h,ensure_ascii=False))
tong=len(hang)+len(ng); rev=sum(1 for h in hang if h['q2_revision'].startswith('tính') and h['packet']=='wp1765'); rev69=sum(1 for h in hang if h['q2_revision'].startswith('tính') and h['packet']=='wp1769')
print(json.dumps(dict(tong_luot_co_run_json=len(hang),tong_luot_ngoai=len(ng),envelope_luot_can_tren=tong,con_lai_so_50=50-tong,phut_cloud_run_json=round(phut,1),phut_cloud_can_tren=round(phut+18,1),con_lai_so_360=round(360-phut-18,1),
 q2_wp1765=dict(revision_da_review=rev),q2_wp1769=dict(revision_da_review=rev69,codex_review_dac_ta=0,vong_review_ma=0,codex_review_ma=0),
 tach_9_loi_goi='wp1757 trong gói: codex 22f41579, 1f3fed05, e86f5322; claude rc 0 8d07b55f, aa8e1e15, e8e26080; claude không tới model 52653404 (CHAN 15), 625b4f47 (rc 1); agy local_process 5. Tổng có tới model tối đa 6 + 5 agy = 11; con số 9 của tiền kiểm không khớp một cách tách nào, ghi là lời khai'),ensure_ascii=False))
