"""Hàng 'thay nguồn và đo hồi quy': phản chứng trên bản sao: (1) đổi một byte tệp gói thì so thân phải ra không khớp; (2) bỏ một run.json thì bảng Q2 phải đổi; (3) đổi một byte đặc tả thì sha256 n1check đổi."""
import sys,json,subprocess,tempfile,shutil,os
D3,goi_cid,goi_tep,spec,n1=sys.argv[1:6]
with tempfile.TemporaryDirectory() as tmp:
  x=os.path.join(tmp,os.path.basename(goi_tep)); b=bytearray(open(goi_tep,'rb').read()); b[len(b)//2]^=1; open(x,'wb').write(b)
  r=subprocess.run([sys.executable,'-B',D3+'/doc_so_than.py','c',goi_cid,os.path.join(tmp,'than.md'),x],capture_output=True,text=True)
  print('PHAN_CHUNG 1 doi byte tep goi', json.dumps(dict(rc=r.returncode,khop=json.loads(r.stdout)['khop'])))
  rr=os.path.join(tmp,'runs'); shutil.copytree(D3+'/runs-goc',rr); shutil.rmtree(os.path.join(rr,'8378da86'))
  a=subprocess.run([sys.executable,'-B',D3+'/bang_q2.py',rr,D3+'/ngoai-run.json'],capture_output=True,text=True).stdout.strip().split('\n')[-1]
  print('PHAN_CHUNG 2 bo run review dac_ta/2', json.dumps(json.loads(a)['q2_wp1765']), 'envelope', json.loads(a)['envelope_luot_can_tren'])
  s=os.path.join(tmp,'spec.md'); b=bytearray(open(spec,'rb').read()); b[100]^=1; open(s,'wb').write(b)
  o=json.loads(subprocess.run([sys.executable,'-B',n1,spec],capture_output=True,text=True).stdout); m=json.loads(subprocess.run([sys.executable,'-B',n1,s],capture_output=True,text=True).stdout)
  print('PHAN_CHUNG 3 doi byte dac ta', json.dumps(dict(goc=o['sha256'][:12],doi=m['sha256'][:12],khac=o['sha256']!=m['sha256'])))
print('CHUA_LAM: phản chứng nguồn R2 wp1757 §1.4 và F45b (tráo vai, mốc, lớp, provider, revision, thời điểm lỗi) đầy đủ; việc của reviewer')
