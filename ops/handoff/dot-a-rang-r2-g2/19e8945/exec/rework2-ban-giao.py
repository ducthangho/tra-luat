"""Bàn giao rework2 từ bytes đo và log thật; không ghi Git index/object store."""
import collections, datetime, hashlib, json, pathlib, subprocess, yaml
R=pathlib.Path.cwd(); A=R.parent/'ra'; F='ops/gate_output_doi_chieu_test.py'
BASE='5fbf6db913338ea02f50a6222e8cc1ab926e3b80'; HEAD='9277180ad04c98657c7a945e0f599ebb8e21d87f'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads((A/p).read_text())
def lines(p): return [json.loads(s) for s in (A/p).read_text().splitlines() if s.strip()]
def git(*args): return subprocess.check_output(['git',*args],text=True).strip()
TEST=sha(R/F); assert TEST=='5eea54e393e6574447ed203f8aeffb5e5935f20b98b43ed89dfbd1793b7e80b8'
assert git('rev-parse','HEAD')==HEAD
assert git('diff','--name-only',BASE)==F
assert git('status','--porcelain=v1','--untracked-files=all')=='M '+F
numstat=git('diff','--numstat',BASE); assert numstat=='138\t4\t'+F
assert subprocess.run(['git','diff','--check',BASE]).returncode==0
steps=read('rework2-nghiem-thu.json'); assert len(steps)==11,len(steps)
assert all(x['status']=='passed' for x in steps if x['step']!='rw2-4-selftest')
assert next(x for x in steps if x['step']=='rw2-4-selftest')['status']=='not_run'
assert all(x['test_sha256']==TEST for x in steps)
proof=read('rework2-phan-chung.json'); q=read('rework2-Q.json'); meta=read('rework2-meta-phan-chung.json')
assert meta['test_sha256']==TEST and len(meta['rows'])==38 and all(x['passed'] for x in meta['rows'])
assert proof['test_sha256']==q['test_sha256']==TEST
assert all(x['passed'] for x in proof['rows']) and len(q['rows'])==21 and all(x['passed'] for x in q['rows'])
b,h=lines('nen-5fbf6db/kq.jsonl'),lines('dau-head-rw2/kq.jsonl'); B={x['id']:x for x in b[1:]}; H={x['id']:x for x in h[1:]}
assert len(B)==len(H)==1062 and B.keys()==H.keys() and h[0]['neo']['test']==TEST
for k in ('cong_cu','goc','manifest','python','kho'): assert b[0]['neo'][k]==h[0]['neo'][k],k
assert h[0]['tap_con'] is False and len(h[0]['baseline_ca_dat'])==98 and h[0]['baseline']=='SONG'
assert all(B[k]['sha256']==H[k]['sha256'] for k in B)
trans=[dict(id=k,base=B[k]['phan_hang'],head=H[k]['phan_hang'],giet=H[k]['giet'],assertion=H[k]['assertion']) for k in B]
assert not [x for x in trans if x['base']=='GIET' and x['head']!='GIET']
counts=collections.Counter(x['phan_hang'] for x in H.values()); assert dict(counts)=={'GIET':1035,'SONG':27},counts
inventory=[s.split('\t')[0] for s in (A/'spec/dot-a-rang-r2.ton-kho.tsv').read_text().splitlines() if s and not s.startswith('#')]
assert len(inventory)==30
killed={k for k in inventory if H[k]['phan_hang']=='GIET'}; assert killed=={'g:kiem_v4:385:42','h2:BO_SINH_V4_PHU','k3:_kiem_tep:203:75'}
assert all(H[k]['giet']==['a138_v4_khoa_bo_sinh_va_phu_thuoc'] for k in killed)
(A/'rework2-chuyen-hang.json').write_text(json.dumps(trans,ensure_ascii=False,indent=2)+'\n')
(A/'rework2-chuyen-hang.tsv').write_text('id\tbase\thead\tca_giet\n'+''.join(f"{x['id']}\t{x['base']}\t{x['head']}\t{','.join(x['giet'])}\n" for x in trans))
summary=collections.Counter((x['base'],x['head']) for x in trans)
old_path=A/'handoff-before-rework2.yaml'
if not old_path.exists(): old_path.write_bytes((A/'handoff.yaml').read_bytes())
old=yaml.safe_load(old_path.read_text()); handoff=dict(old)
p=A/'bang-30-id.md'; text=p.read_text().replace(old['test_sha256'],TEST)
text=text.replace('Đối chứng nguyên vẹn rc 0 trong rework1-phan-chung.json.','Đối chứng nguyên vẹn rc 0 trong rework2-phan-chung.json.')
text+='\nRework 2: luật 9 đầy đủ `dau-head-rw2/kq.jsonl`, rc 0, HOAN_TAT; 1035 GIET + 27 SONG; 0 GIET tụt hạng. Ba ID tồn kho vẫn GIET bởi a138; 27 ID còn lại SONG, giữ lập luận TUONG_DUONG trên module/caller r2 không đổi. `rework2-chuyen-hang.json` giữ mọi ID và tín hiệu giết.\n'
p.write_text(text)
timing=next(x for x in steps if x['step']=='rw2-8-timing')
(A/'bang-nghia-vu.md').write_text(f'''# Bảng nghĩa vụ — dot-a-rang r2 g2, rework 2

Test sha256 `{TEST}`; đo working tree chưa commit, HEAD nền `{HEAD}`.

| Nghĩa vụ | Mệnh đề/ca | Phản chứng | Kết quả / hiện vật |
|---|---|---|---|
| R4-01: năm bộ độc lập | BO_DOI_SO_DAC_TA, kiem_bo_sinh/a135 | Q1 từng bộ 1..5 đổi đồng thời | 5/5 rc3 DO:a135; rework2-Q.json |
| Không thừa/thiếu | tập và số phần tử | Q2 bỏ/thêm | 2/2 rc3 DO:a135 |
| Hằng độc lập | _hang_doi_so_doc_lap | Q3 MONG/AST/goi, globals ghi đè, hai literal, hàm lạ | 6/6 rc3 DO:a135 |
| Nguồn AST | a137 Q5 | chỉ lời gọi lệch từng bộ; A1 gỡ mắt xích AST | 5/5 rc3 DO:a135; gỡ chốt => DO:a137 |
| Độ dài hằng thô | a137 Q6 | lặp phần tử, tập không đổi; A7 gỡ độ dài | rc3 DO:a135; gỡ chốt => DO:a137 |
| F1.4: năm bộ phân biệt | a137 Q7 | A10 gỡ cả len(dac_ta)/len(mien), năm thô bốn phân biệt | DO:a137:Q7-trung-bo: rc=0; gỡ riêng từng vế rc0 vì suy ra nhau |
| F1.5: chỉ chr | a137 Q3-ham-la | A19 gỡ n.func.id == chr | DO:a137:Q3-ham-la: rc=0 |
| Q4 đối chứng xanh | a137 | cùng đường nạp/chạy | rc0; cả 21/21 biến thể đúng kỳ vọng |
| Chốt và giàn thử | rework2-lop.md lập trước sửa | A1–A21; mỗi đường có phép gỡ/kích thích, cặp dư thừa đo riêng và nhóm | rework2-phan-chung.txt, bảng ánh xạ kết quả trong rework2-lop.md; 19 cặp ca đo ngoài: có chốt xanh, gỡ chốt DO/3; không lẫn với 115 phép đo trực tiếp |
| Lỗi vô can | hai vùng except và các đường ngoài try | B1–B6, A17 | giữ rc4/HONG; KeyError đúng hợp đồng kiem_v4 là rc3/DO:a138 |
| Năm phép đóng lượt 1 | A1, A4, A5, A13, B1, B2/B3 | gỡ chốt và tiêm lỗi riêng | giữ đúng tín hiệu; log rework2 |
| Ba ID GIET | a138 | g:kiem_v4:385:42, h2:BO_SINH_V4_PHU, k3:_kiem_tep:203:75 | cả ba GIET đúng lý do, có DO:a138 |
| 30 ID có kết luận | bang-30-id.md | luật 9 mới; lập luận caller r2 không đổi | 3 GIET + 27 TUONG_DUONG + 0 chờ = 30 |
| Luật 9 | bộ quét ghim, cùng kho/base | toàn bộ 1062 ID | 1035 GIET + 27 SONG; 0 GIET tụt hạng; rework2-chuyen-hang.json |
| Bộ A/B và nguồn | các lệnh §nghiệm thu | bộ đầy đủ trên bytes cuối | rework2-nghiem-thu.txt; rc0, các marker dương |
| Selftest | điều phối ngoài sandbox | không chạy theo prompt.snapshot | not_run trên bytes mới; không lấy số đo cũ làm pass |
| Lint và phạm vi | ruff F, diff check/numstat | so 5fbf6db | rc0, +138/-4 đúng một tệp, dưới 300 |
| Thời gian | một cặp base/head cùng máy | clone dựng cùng lệnh; base rồi head | {timing['base']:.3f}s / {timing['head']:.3f}s; delta {timing['delta']:+.3f}s |
''')
def tree_oid(tree,replacements):
 entries=[]
 for item in subprocess.check_output(['git','ls-tree','-z',tree]).split(b'\0'):
  if not item: continue
  hdr,name=item.split(b'\t',1); mode,typ,oid=hdr.split(); oid=replacements.get(name,oid)
  entries.append(mode.lstrip(b'0')+b' '+name+b'\0'+bytes.fromhex(oid.decode()))
 data=b''.join(entries); return hashlib.sha1(b'tree '+str(len(data)).encode()+b'\0'+data).hexdigest()
blob=git('hash-object',F); ops=tree_oid('HEAD:ops',{b'gate_output_doi_chieu_test.py':blob.encode()}); working=tree_oid('HEAD',{b'ops':ops.encode()})
(A/'dot-a-rang-final.patch').write_bytes(subprocess.check_output(['git','diff',BASE]))
small_steps=[]
for row in steps:
 s=dict(row); out=s.pop('output',None)
 if out is not None: s['positive_evidence']=out.splitlines()[-5:]
 small_steps.append(s)
classes=[dict(class_slug='nghiem-thu-khong-co-lap-chot-dich',findings=['F1.1','F1.2','F1.3','F1.4','F1.5'],paths=['A'+str(i) for i in range(1,22)],executor_result='Đã đo các đường kiểm kê, gồm F1.4/F1.5; chờ reviewer độc lập xác nhận'),dict(class_slug='vo-can-doi-thanh-tin-hieu-chot',findings=['F2.1','F2.2'],paths=['B'+str(i) for i in range(1,7)],executor_result='Giữ các phép đóng lượt 1 và đo thêm đường ngoài try; chờ reviewer độc lập xác nhận')]
rework=dict(test_sha256=TEST,numstat=numstat,steps=small_steps,classes=classes,inventory='rework2-lop.md',counterexamples='rework2-phan-chung.json',counterexample_log='rework2-phan-chung.txt',counterexample_script=['rework2-do-phan-chung.py','rework2-bo-sung-phan-chung.py'],counterexample_counts=dict(collections.Counter(str(x['rc']) for x in proof['rows'])),meta_counterexamples=dict(path='rework2-meta-phan-chung.json',count=38,controls=19,removed_guards_DO_rc3=19),q='rework2-Q.json',law9=dict(base=b[0]['neo'],head=h[0]['neo'],counts=dict(counts),transitions={f'{x} -> {y}':n for (x,y),n in summary.items()},regressions=0,inventory=dict(GIET=3,TUONG_DUONG=27,pending=0)),timing=timing,previous_handoff=old_path.name)
handoff.update(session_id='3c9db330',identity_source='../run-rw2/3c9db330/run.json',status='needs_followup',executor_work='rework2 complete on frozen uncommitted bytes; selftest delegated per prompt',head_sha=HEAD,head_tree=git('rev-parse','HEAD^{tree}'),candidate_sha=None,working_tree_hash=working,test_sha256=TEST,test_blob_oid=blob,authority_evidence='authority-rw2.json',rework_authority='https://github.com/ducthangho/tra-luat/issues/1569#issuecomment-7621943344',continuation_base=HEAD,reviewed_candidate=HEAD,reviewed_candidate_note='Ứng viên review2 request_changes; không phải bytes rework2 đã đo',numstat=numstat,patch_sha256=sha(A/'dot-a-rang-final.patch'),tests=small_steps,rework2=rework,remaining_work=['Điều phối kiểm sha256 và commit hộ đúng bytes, neo exact SHA/tree.','Điều phối đo selftest ngoài sandbox và các gate trên SHA mới.','Reviewer Claude độc lập xác nhận hai lớp trên SHA mới; đã dùng 2/4 lời gọi review, không gọi thêm ở lượt Executor.','Điều phối xử lý Windows/CI/audit/approval theo authority riêng.'],copyable_prompt=f'Packet dot-a-rang r2 g2 #1569 rework2: kiểm test sha256 {TEST}, commit hộ đúng một tệp {F}, ghi exact SHA/tree; đo selftest ngoài sandbox; review Claude lượt 3/4 trên context mới chỉ đọc, xác minh F1.4/F1.5 và năm phép đóng lượt 1, toàn lớp theo rework2-lop.md/rework2-phan-chung.txt; không dùng verdict cũ cho SHA mới.',created_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
handoff['hint_provenance']=list(old['hint_provenance'])+[dict(finding_id='F1.4/F1.5',reviewer='claude',source='review2/goi-y-r2.patch',source_sha256=sha(A/'review2/goi-y-r2.patch'),paths=[F],hunks=['a137 Q7-trung-bo và Q3-ham-la'],da_tai_dan_xuat=True,additional_changes='Sửa chú thích sai về bộ thứ sáu; tự đo gỡ cả cặp độ dài và tên chr, cùng mọi đường kiểm kê')]
handoff['law9']={k:v for k,v in rework['law9'].items() if k!='inventory'}
handoff['law9'].update(inventory_disposition=dict(TUONG_DUONG=27,GIET=3),pending_decision=0)
handoff['findings']=[dict(finding_id=f,executor_result='Phép đóng đạt; chờ reviewer độc lập xác nhận',evidence='rework2-phan-chung.txt') for f in ('F1.1','F1.2','F1.3','F1.4','F1.5','F2.1','F2.2')]
handoff['selftest']=dict(status='not_run',reason='prompt.snapshot cấm chạy sandbox; điều phối đo ngoài sandbox trên bytes mới',historical_evidence=old['selftest'],historical_scope='Lịch sử, không phải pass cho rework2')
handoff['limits']=['Windows required theo review2; not_run tại đây.','GitHub CI not_run; không gọi workflow.','Selftest bytes mới not_run, điều phối thực hiện ngoài sandbox.','Candidate commit chưa tồn tại; mọi gate ở đây neo hash bytes working tree.','66 KHONG_AP_DUNG ngoài phạm vi packet.','Phản chứng hữu hạn và bảng đường vào không giới hạn review độc lập; mục bỏ sót vẫn là finding.','Model/effort thực phục vụ và rc cuối launcher KHONG_DO_DUOC từ phiên đang chạy.']
paths=['dot-a-rang-final.patch','COMMIT_MSG.txt','bang-30-id.md','bang-nghia-vu.md','authority-rw2.json','spec-readback-rw2.md','rework2-preflight.json','rework2-lop.md','rework2-phan-chung.txt','rework2-phan-chung.json','rework2-do-phan-chung.py','rework2-bo-sung-phan-chung.py','rework2-Q.json','rework2-do-Q.py','rework2-meta-phan-chung.py','rework2-meta-phan-chung.json','rework2-meta-phan-chung.txt','rework2-equivalence-retained.json','rework2-phan-chung-attempt1.json','rework2-phan-chung-correction.json','rework2-nghiem-thu.txt','rework2-nghiem-thu.json','rework2-nghiem-thu.py','rework2-chuyen-hang.json','rework2-chuyen-hang.tsv','dau-head-rw2/kq.jsonl','dau-head-rw2/tat_ca.jsonl']
handoff['artifacts']=[dict(path=p,sha256=sha(A/p),size=(A/p).stat().st_size) for p in paths]
(A/'handoff.yaml').write_text(yaml.safe_dump(handoff,allow_unicode=True,sort_keys=False))
print(json.dumps(dict(test_sha256=TEST,working_tree_hash=working,numstat=numstat,law9=dict(counts),timing=timing),ensure_ascii=False,indent=2))
