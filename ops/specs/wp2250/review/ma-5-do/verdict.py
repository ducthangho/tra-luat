from pathlib import Path
import json,datetime as dt,hashlib,subprocess as sp
D=Path(__file__).resolve().parent
prior=Path('/tmp/wp2250-m4/ma-4.json').read_bytes()
assert hashlib.sha256(prior).hexdigest()=='d9b1d7b51767e9af3e501053278b6b3855728e3af04dcd802bda04a21b6f0832'
old=json.loads(prior)
assert old['doi_tuong']=='86267affe370a9469a57d8204a7d7e24e35cc6cb' and old['ket_luan']=='approve'
run=json.loads(Path('../runs-rv/3826c1d6/run.json').read_text())
assert sp.check_output(['git','rev-parse','HEAD','HEAD^{tree}']).decode().splitlines()==[run['head'],'7e94c672b374c175ebc79447da73be40eb799ff7']
assert run['head']=='28ea453a0d97623a89c832efba3ff467c93ccd8a'
assert not sp.check_output(['git','--no-optional-locks','status','--porcelain=v1','--untracked-files=all'])
assert (D/'verify.log').read_text().endswith('CHECKS OK\n')
missing={
 'F14':'_k2b_b_cua_run_chon vẫn thiếu trường hợp đảo thứ tự các run.',
 'F18':'_k2b_loi_va_argv chưa có đối chứng riêng cho mã thoát của rev-parse, ls-remote và cat-file.',
 'F19':'Chưa bổ sung phép thử đúng thời điểm hết hạn và giá trị timeout.',
 'F20':'Chưa có phép thử bỏ riêng từng loại ngoại lệ trong _git_do.',
 'F21':'Chưa bổ sung dữ liệu ls-tree có bản ghi thừa hoặc trường thừa trong header tại tip.',
 'F22':'Chưa kiểm đủ ref, OID, mã thoát và chỉ dẫn trong thông báo chặn.',
 'F23':'Chưa có đối chứng biên GIT_PREFIX và hai tên biến có chỉ số rỗng.'}
fs=old['findings']
assert {f['id'] for f in fs}==set(missing) and all(f['muc']=='P3' for f in fs)
bang=[row for row in old['bang_lop'] if row['trang_thai']=='mo']
assert len(bang)==3
dc=[dict(finding_id_truoc=f['id'],class_slug=f['class_slug'],nhan='CHƯA VÁ',bang_chung=missing[f['id']]+' Đối chiếu ma-4.json với combined.patch và registry.log trên HEAD. Các hàm và ca K2 liên quan giữ nguyên từ lượt 4. Giữ P3 theo #2201, không đo lại phản chứng cũ trong lượt 5.') for f in fs]
out=dict(schema='verdict_lop.v1',packet_id='wp2250',loai='ma',luot=5,doi_tuong=run['head'],luc=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),reviewer={'provider':run['provider'],'model_family':'openai'},nguon=run['run_id'],ket_luan='approve',findings=fs,bang_lop=bang,doi_chieu=dc)
p=D/'ma-5.json'
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(p,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
