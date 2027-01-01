from pathlib import Path
from datetime import datetime,timezone
import subprocess,hashlib,json
D=Path(__file__).resolve().parent
R=Path('/tmp/wp2250-m3')
prev=(R/'ma-3.json').read_bytes()
assert hashlib.sha256(prev).hexdigest()=='263dd8eb8dd3078d99735dc77b0596bd8b5807f3a371436b374d940f7ea5ac28'
prev=json.loads(prev)
run=json.loads(Path('../runs-rv/41ed6f16/run.json').read_text())
def git(*args):return subprocess.check_output(['git',*args]).decode().strip()
assert prev['doi_tuong']==git('rev-parse','HEAD^')=='4648541b219d23489a32a2cb1d2ee0adbf58b51a'
assert run['head']==git('rev-parse','HEAD')=='86267affe370a9469a57d8204a7d7e24e35cc6cb'
assert git('rev-parse','HEAD^{tree}')=='9790ea0d813894b7bcbcc741053246b341bdd53d'
assert not git('status','--porcelain=v1','--untracked-files=all')
for path,needle in [('ranges.log','27/27 CLI replays matched'),('range_check.log','24 K2 calls and 12 CLI calls checked'),('anchors.log','All 10 targeted checks matched'),('controls.log','2/2 fixture positions and 4/4 additional argv mutants checked'),('check_focus.log','ca 37 dot_bien 97 doi_chung 291 bo_qua 0'),('ruff-delta.log','added: Counter() removed: Counter()')]:
    assert needle in (D/path).read_text()
evidence={
'F17':'f17.log và ranges/results.jsonl tái hiện đúng B, H, M của r3. P và Q trên r4 cùng trả 0 khi M = B hoặc M giữ workflow, 12 nêu đúng M df842b288686 khác B khi M đổi workflow. r3 báo lỗi tập tương ứng cả 6 lần. range_check.log và argv.jsonl xác nhận cả hai lệnh kết thúc bằng -- ở gốc và docs/. anchors.log và controls.log cho thấy bỏ từng dấu làm đỏ đúng trung_p hoặc trung_q và ca argv.',
'F14':'Chưa bổ sung thứ tự run đảo trong _k2b_b_cua_run_chon.',
'F18':'Chưa thêm đối chứng rc cho rev-parse, ls-remote và cat-file. _k2b_loi_va_argv chỉ đổi kỳ vọng rev-list.',
'F19':'Chưa thêm kiểm tra đúng thời điểm hết hạn và giá trị timeout.',
'F20':'Chưa thêm phép thử bỏ từng ngoại lệ ở _git_do.',
'F21':'Chưa thêm dữ liệu thừa bản ghi hoặc trường header ls-tree tại tip.',
'F22':'Chưa bổ sung các kiểm tra thông điệp ở nhánh chặn về ref, OID, rc và chỉ dẫn.',
'F23':'Chưa thêm đối chứng biên GIT_PREFIX và hai tên biến chỉ số rỗng.'}
assert set(evidence)=={f['id'] for f in prev['findings']}
findings=[f for f in prev['findings'] if f['id']!='F17']
assert len(findings)==7 and all(f['muc']=='P3' for f in findings)
classes=sorted({f['class_slug'] for f in prev['findings']})
rows=[]
for slug in classes:
    ids=[f['id'] for f in findings if f['class_slug']==slug]
    rows.append(dict(class_slug=slug,finding_ids=ids,trang_thai='mo' if ids else 'dong',muc_cao_nhat_con_mo='P3' if ids else None))
dc=[]
for f in prev['findings']:
    k=f['id']
    dc.append(dict(finding_id_truoc=k,class_slug=f['class_slug'],nhan='ĐÃ VÁ THẬT' if k=='F17' else 'CHƯA VÁ',bang_chung=evidence[k]+('' if k=='F17' else ' Đối chiếu diff4.patch với ma-3.json. Giữ P3 theo phạm vi lượt 4, không đo lại, theo dõi tại #2201.')))
verdict=dict(schema='verdict_lop.v1',packet_id='wp2250',loai='ma',luot=4,doi_tuong=run['head'],luc=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),reviewer=dict(provider=run['provider'],model_family='openai'),nguon=run['run_id'],ket_luan='approve',findings=findings,bang_lop=rows,doi_chieu=dc)
p=D/'ma-4.json'
p.write_text(json.dumps(verdict,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
assert json.loads(p.read_bytes())==verdict
print(p,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
print(verdict['luc'],verdict['ket_luan'],len(findings),'P3',len(dc),'doi_chieu',len(rows),'classes')
