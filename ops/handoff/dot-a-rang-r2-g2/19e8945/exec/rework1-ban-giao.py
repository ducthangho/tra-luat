"""Kết xuất bàn giao sau nghiệm thu, từ rc và marker thật; không commit hoặc ghi .git."""
import collections,datetime,hashlib,json,pathlib,subprocess,yaml
R=pathlib.Path.cwd(); A=R.parent/'ra'; F='ops/gate_output_doi_chieu_test.py'; BASE='5fbf6db913338ea02f50a6222e8cc1ab926e3b80'; HEAD='3db701f19296928b4ba28bc0291e6fe5d6acfeae'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads((A/p).read_text())
def lines(p):return [json.loads(s) for s in (A/p).read_text().splitlines() if s.strip()]
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
TEST=sha(R/F); assert TEST=='7f19881f36256207258c32d8bb4111d9ebfae1f22a2912af987e93338801a162'
assert git('rev-parse','HEAD')==HEAD
assert git('diff','--name-only',BASE)==F
assert git('status','--porcelain=v1','--untracked-files=all')=='M '+F
numstat=git('diff','--numstat',BASE); assert numstat=='132\t3\t'+F
assert subprocess.run(['git','diff','--check',BASE]).returncode==0
steps=read('rework1-nghiem-thu.json'); assert len(steps)==11,len(steps)
assert all(x['status']=='passed' for x in steps if x['step']!='rw1-4-selftest')
assert next(x for x in steps if x['step']=='rw1-4-selftest')['status']=='not_run'
assert all(x['test_sha256']==TEST for x in steps)
proof=read('rework1-phan-chung.json'); q=read('rework1-Q.json')
assert proof['test_sha256']==q['test_sha256']==TEST and len(proof['rows'])==62
assert all(x['passed'] for x in proof['rows']) and len(q['rows'])==19 and all(x['passed'] for x in q['rows'])
b,h=lines('nen-5fbf6db/kq.jsonl'),lines('dau-head-rw1/kq.jsonl'); B={x['id']:x for x in b[1:]}; H={x['id']:x for x in h[1:]}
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
(A/'rework1-chuyen-hang.json').write_text(json.dumps(trans,ensure_ascii=False,indent=2)+'\n')
(A/'rework1-chuyen-hang.tsv').write_text('id\tbase\thead\tca_giet\n'+''.join(f"{x['id']}\t{x['base']}\t{x['head']}\t{','.join(x['giet'])}\n" for x in trans))
summary=collections.Counter((x['base'],x['head']) for x in trans)
old_path=A/'handoff-before-rework1.yaml'
if not old_path.exists(): old_path.write_bytes((A/'handoff.yaml').read_bytes())
old=yaml.safe_load(old_path.read_text())
# Thay đúng metadata đo, giữ nguyên 27 lập luận với module/caller không đổi.
p=A/'bang-30-id.md'; text=p.read_text(); text=text.replace(old['test_sha256'],TEST).replace('phan-chung.json','rework1-phan-chung.json')
text+='\nRework 1: luật 9 đầy đủ `dau-head-rw1/kq.jsonl`, rc 0, HOAN_TAT; 1035 GIET + 27 SONG; 0 GIET tụt hạng. Ba ID tồn kho vẫn GIET bởi a138, 27 ID còn lại SONG và giữ kết luận TUONG_DUONG. Lập luận/vi sai lịch sử trên module r2 giữ nguyên vì module và caller không đổi; phép đo luật 9 trên bộ test mới được ghi riêng ở `rework1-chuyen-hang.json`.\n'
p.write_text(text)
timing=next(x for x in steps if x['step']=='rw1-8-timing')
(A/'bang-nghia-vu.md').write_text(f'''# Bảng nghĩa vụ — dot-a-rang r2 g2, rework 1

Tệp test sha256 `{TEST}`; kết quả đo trên working tree, HEAD nền `{HEAD}`.

| Nghĩa vụ | Mệnh đề/ca | Phản chứng | Kết quả / hiện vật |
|---|---|---|---|
| R4-01: năm bộ độc lập | BO_DOI_SO_DAC_TA, kiem_bo_sinh/a135 | Q1 từng bộ 1..5 đổi đồng thời | 5/5 rc3 DO:a135; rework1-Q.json |
| Không thừa/thiếu | tập và số phần tử | Q2 bỏ/thêm | 2/2 rc3 DO:a135 |
| Hằng độc lập | _hang_doi_so_doc_lap | Q3 MONG/AST/goi, globals ghi đè, hai literal | 5/5 rc3 DO:a135 |
| Nguồn AST có chốt riêng | a137 Q5 | chỉ lời gọi lệch ở từng bộ; A1 gỡ mắt xích AST | 5/5 rc3 DO:a135; gỡ chốt => DO:a137 |
| Độ dài hằng thô | a137 Q6 | lặp phần tử dù tập không đổi; A7 gỡ độ dài | rc3 DO:a135; gỡ chốt => DO:a137 |
| Đối chứng xanh | a137 Q4 | cùng đường nạp/chạy | rc0; toàn bộ 19/19 biến thể đạt |
| Tự kiểm giàn sửa nguồn | thay, doi_ca | A12/A13/A14: neo vắng/lặp, không sửa, tên caller không số | DO:a137; caller không số mới rc0, bộ lọc cũ rc3 |
| Phân biệt kết quả và lỗi | a137, a138, _hang_doi_so_doc_lap | A15 và B1–B6 | sai rc/ca/mệnh đề bị bắt; 16 lỗi vô can rc4, không rc3 |
| Chốt miền cũ | kiem_bo_sinh, a136 | A8/A9 gỡ cặp tương đương; A11 gỡ từng vị từ Unicode | từng phép rc3 DO:a136; không nhận cặp tương đương là hai chốt độc lập |
| v4/phụ thuộc | a138 | A16–A18, ba mutant tồn kho | cả ba rc3 DO:a138 đúng lý do; import KeyError rc4 |
| Phản chứng toàn lớp | rework1-lop.md lập trước sửa | rework1-do-phan-chung.py | 62/62: 41 DO/3, 16 HONG/4, 5 đối chứng xanh |
| Luật 9 | scanner ghim, cùng kho/base | toàn bộ 1062 ID | 1035 GIET + 27 SONG; 0 GIET tụt hạng; rework1-chuyen-hang.json |
| 30 ID có kết luận | bang-30-id.md | luật 9 mới và lập luận theo caller r2 | 3 GIET + 27 TUONG_DUONG + 0 chờ = 30 |
| Hợp đồng A/B | full suite trên bytes cuối | 247 / 145 mutant và tự kiểm phân hạng | A 84/84, 247/247; B 44/44, 145/145; rework1-nghiem-thu.txt |
| Cổng nguồn | land_evidence_nguon --root . | đọc toàn repo | rc0, TỔNG: ĐẠT |
| Selftest | phiên điều phối ngoài sandbox | không chạy ở đây theo prompt.snapshot | not_run trên bytes mới; số 1776/1792 sandbox và 1792/1792 điều phối cũ chỉ là lịch sử |
| Lint/phạm vi | ruff F, diff check/numstat | so base 5fbf6db | rc0; +132/-3 đúng một tệp, ≤300 |
| Thời gian | một cặp cùng máy, clone dựng cùng lệnh | base rồi head, đủ bộ A | {timing['base']:.3f}s / {timing['head']:.3f}s; delta {timing['delta']:+.3f}s; đạt ngưỡng +60s |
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
classes=[dict(class_slug='nghiem-thu-khong-co-lap-chot-dich',findings=['F1.1','F1.2','F1.3'],paths=['A'+str(i) for i in range(1,19)],executor_result='Các phép đóng đã đạt; chờ reviewer độc lập xác nhận'),dict(class_slug='vo-can-doi-thanh-tin-hieu-chot',findings=['F2.1','F2.2'],paths=['B'+str(i) for i in range(1,7)],executor_result='Các phép đóng đã đạt; chờ reviewer độc lập xác nhận')]
# Lưu toàn log trong tệp chứng cứ; handoff chỉ giữ dòng dương/đường dẫn để đọc được.
small_steps=[]
for row in steps:
 s=dict(row); out=s.pop('output',None)
 if out is not None:s['positive_evidence']=out.splitlines()[-5:]
 small_steps.append(s)
rework=dict(test_sha256=TEST,numstat=numstat,steps=small_steps,classes=classes,inventory='rework1-lop.md',counterexamples='rework1-phan-chung.json',counterexample_log='rework1-phan-chung.txt',counterexample_script='rework1-do-phan-chung.py',counterexample_counts=dict(collections.Counter(str(x['rc']) for x in proof['rows'])),q='rework1-Q.json',law9=dict(base=b[0]['neo'],head=h[0]['neo'],counts=dict(counts),transitions={f'{x} -> {y}':n for (x,y),n in summary.items()},regressions=0,inventory=dict(GIET=3,TUONG_DUONG=27,pending=0)),timing=timing,previous_handoff=old_path.name)
handoff=dict(schema_version=1,packet='dot-a-rang',packet_id='dot-a-rang',revision=2,generation=2,role='executor',provider='openai_codex',model_family='openai',execution_surface='codex_cli',transport='machine',session_id='274801c9db4d4289a4dcc70d48f79c61',identity_source='../run-rw1/274801c9/run.json',model='KHONG_DO_DUOC',effort='KHONG_DO_DUOC',sandbox='workspace-write; approval never; repository .git read-only',status='needs_followup',executor_work='rework1 complete on frozen uncommitted bytes; selftest delegated per prompt',base_sha=BASE,head_sha=HEAD,head_tree=git('rev-parse','HEAD^{tree}'),candidate_sha=None,working_tree_hash=working,working_tree_hash_method='Git SHA-1 tree computed without writing index or object store',test_sha256=TEST,test_blob_oid=blob,spec_hash=sha(A/'spec/dot-a-rang-r2.md'),spec_source_oid='a1738521ede9591fc01021d64d4e76723249c0b9',lease_id='dot-a-rang-r2-g2-codex',authority_evidence='authority-rw1.json',rework_authority='https://github.com/ducthangho/tra-luat/issues/1569#issuecomment-7616877407',immutable_acceptance_baseline=BASE,continuation_base=HEAD,reviewed_candidate=HEAD,reviewed_candidate_note='Ứng viên lượt review1 request_changes; không phải bytes rework1 đã đo',changed_paths=[F],numstat=numstat,patch='dot-a-rang-final.patch',patch_sha256=sha(A/'dot-a-rang-final.patch'),commit_message='COMMIT_MSG.txt',tests=small_steps,rework1=rework,hint_provenance=[dict(finding_id='F1.1/F1.2/F1.3/F2.1/F2.2',reviewer='claude',source='review1/goi-y-r1.patch',source_sha256=sha(A/'review1/goi-y-r1.patch'),paths=[F],hunks=['Q5, Q3-gan-lai, doi_ca count/filter, G outside try, narrow exceptions'],da_tai_dan_xuat=True,additional_changes='Q3-hai-gan, Q6-lap-dac-ta và chuyển đọc/parse ra ngoài try để cả ValueError/TypeError vô can ra rc4')],equivalence=dict(status='retained',count=27,scope='caller thực của kho r2; không mọi đối tượng Python tuỳ ý',evidence=['bang-30-id.md','lap-luan-r2.json','tuong-duong-r2.json','tuong-duong-doi-chung-r2.json','sentinel-r2.json','proof-types-r2.json','callers-r2-run3.txt'],reason='Module và caller không đổi; luật 9 mới xác nhận cùng 27 SONG'),selftest=dict(status='not_run',reason='prompt.snapshot cấm chạy trong sandbox, điều phối đo ngoài sandbox',historical_evidence=old['selftest'],historical_scope='76bc4629…; không phải pass của bytes rework1'),limits=['Windows required theo review1; not_run tại đây, điều phối thực hiện tập trung.','GitHub CI not_run; executor không được gọi workflow.','Selftest bytes mới not_run, thuộc phiên điều phối ngoài sandbox.','Admission trên candidate đã commit not_measured; chưa có commit rework1.','66 KHONG_AP_DUNG ngoài phạm vi packet.','62 phản chứng hữu hạn không thay review độc lập; mục bỏ sót vẫn là finding.','Model/effort phục vụ và mã thoát cuối launcher không đo được từ lượt đang chạy.'],remaining_work=['Điều phối kiểm sha256, commit đúng bytes rồi neo exact SHA/tree.','Điều phối đo selftest ngoài sandbox và các gate trên SHA mới.','Reviewer Claude độc lập xác nhận hai lớp và review trên SHA mới; hiện đã dùng 1/4 lời gọi.','Điều phối xử lý Windows/CI/audit/approval theo authority riêng.'],next_role='reviewer',manual_next_action='Kiểm hash, commit hộ đúng bytes, đo ngoài sandbox và gọi review độc lập.',copyable_prompt=f'Packet dot-a-rang r2 g2 #1569 rework1: kiểm test sha256 {TEST}, commit hộ đúng một tệp {F}, ghi exact SHA/tree, đo selftest ngoài sandbox và các gate của đặc tả; reviewer Claude session mới chỉ đọc diff từ {BASE}, xác minh F1.1–F2.2 cùng rework1-lop.md/rework1-phan-chung.txt; không dùng verdict cũ cho SHA mới.',committed=False,pushed=False,pr_opened=False,workflow_dispatched=False,bundle_created=False,created_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
handoff['law9'] = {k:v for k,v in rework['law9'].items() if k != 'inventory'}
handoff['law9']['inventory_disposition'] = dict(TUONG_DUONG=27, GIET=3)
handoff['law9']['pending_decision'] = 0
handoff['findings'] = [dict(finding_id=f, executor_result='Đã sửa và đo phản chứng; chờ reviewer độc lập xác nhận', evidence='rework1-phan-chung.txt') for f in ('F1.1','F1.2','F1.3','F2.1','F2.2')]
paths=['dot-a-rang-final.patch','COMMIT_MSG.txt','bang-30-id.md','bang-nghia-vu.md','authority-rw1.json','rework1-preflight.json','rework1-lop.md','rework1-phan-chung.txt','rework1-phan-chung.json','rework1-do-phan-chung.py','rework1-Q.json','rework1-do-Q.py','rework1-nghiem-thu.txt','rework1-nghiem-thu.json','rework1-nghiem-thu.py','rework1-chuyen-hang.json','rework1-chuyen-hang.tsv','dau-head-rw1/kq.jsonl','dau-head-rw1/tat_ca.jsonl']
handoff['artifacts']=[dict(path=p,sha256=sha(A/p),size=(A/p).stat().st_size) for p in paths]
(A/'handoff.yaml').write_text(yaml.safe_dump(handoff,allow_unicode=True,sort_keys=False))
print(json.dumps(dict(test_sha256=TEST,working_tree_hash=working,numstat=numstat,law9=dict(counts),timing=timing),ensure_ascii=False,indent=2))
