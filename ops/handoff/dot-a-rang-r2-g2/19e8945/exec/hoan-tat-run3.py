"""Build final handoff only from completed, positively validated measurements."""
import pathlib,subprocess,hashlib,json,collections,datetime,shlex,yaml
R=pathlib.Path.cwd(); A=R.parent/'ra'; F='ops/gate_output_doi_chieu_test.py'; BASE='5fbf6db913338ea02f50a6222e8cc1ab926e3b80'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads((A/p).read_text())
lines=lambda p:[json.loads(s) for s in (A/p).read_text().splitlines() if s.strip()]
run=lambda *c:subprocess.check_output(c,text=True).strip()
TEST=sha(R/F); assert TEST=='76bc46298b9e452f0bb487fa515070fb6b2f57d962028c5d9748622c960c7304'
assert run('git','rev-parse','HEAD')==BASE
assert run('git','diff','--name-only',BASE)==F
assert run('git','status','--porcelain=v1','--untracked-files=all')=='M '+F
numstat=run('git','diff','--numstat',BASE); assert numstat=='122\t3\t'+F
assert subprocess.run(['git','diff','--check',BASE]).returncode==0
base,head=lines('nen-5fbf6db/kq.jsonl'),lines('dau-head/kq.jsonl')
assert head[0]['neo']['test']==TEST and base[0]['neo']['test']=='ddff3b959142460da22b52451f03918acd4b9e72d1016aeb43f9e52975134688'
for k in ('cong_cu','goc','manifest','python','kho'): assert head[0]['neo'][k]==base[0]['neo'][k],k
assert head[0]['neo']['manifest']=='2e11a528093de5c6ff1d69f283128c9bd0481def52bb5b3298c5aaf691ddf6b9'
assert head[0]['tap_con'] is False and len(head[0]['baseline_ca_dat'])==98
B={r['id']:r for r in base[1:]}; H={r['id']:r for r in head[1:]}; assert len(B)==len(H)==1062 and B.keys()==H.keys()
assert all(B[k]['sha256']==H[k]['sha256'] for k in B)
assert all(r['phan_hang']!='LOI_CHAY' for r in H.values())
trans=[{'id':k,'base':B[k]['phan_hang'],'head':H[k]['phan_hang'],'giet':H[k]['giet'],'assertion':H[k]['assertion']} for k in B]
regress=[r for r in trans if r['base']=='GIET' and r['head']!='GIET']; assert not regress
(A/'chuyen-hang-1062.json').write_text(json.dumps(trans,ensure_ascii=False,indent=2)+'\n')
summary=collections.Counter((r['base'],r['head']) for r in trans)
(A/'chuyen-hang-1062.tsv').write_text('id\tbase\thead\tca_giet\n'+''.join(f"{r['id']}\t{r['base']}\t{r['head']}\t{','.join(r['giet'])}\n" for r in trans))
scan=next(r for r in lines('nghiem-thu.jsonl') if r['step']=='7-luat9' and r.get('run')=='9aba7bbc'); assert scan['rc']==0
assert 'HOAN_TAT neo=' in (A/'7-luat9.log').read_text()
proof=read('tuong-duong-r2.json'); control=read('tuong-duong-doi-chung-r2.json'); timing=read('timing-result.json'); q=read('phan-chung.json')
assert proof['ok'] and not proof['vang'] and not proof['lech'] and not proof['exit_lech']
assert control['ok'] and control['dem']['doi_chung'][1]>0
assert timing['passed'] and len(timing['rows'])==3 and timing['test_sha256']==TEST
for sample in lines('bo-sung.jsonl'):
 if sample['step'].startswith('timing-'):
  assert sample['rc']==0
  is_head=sample['step'].endswith('-head')
  assert sample['measured_test_sha256']==(TEST if is_head else base[0]['neo']['test'])
  log=pathlib.Path(sample['log']).read_text()
  assert ('CA: 84/84 dat' if is_head else 'CA: 82/82 dat') in log
  assert 'DOT BIEN: 247/247 bi giet dung ly do' in log and 'TONG: DAT' in log
assert q['test_sha256']==TEST and len(q['q'])==11 and all(x['passed'] for x in q['q'])
assert read('proof-types-r2.json')['passed'] and read('sentinel-r2.json')['count']==160 and read('sentinel-r2.json')['mismatch']==0
assert all(x['rc']==0 for x in lines('tail-run3.jsonl')) and len(lines('tail-run3.jsonl'))==4
ids=[s.split('\t') for s in (A/'spec/dot-a-rang-r2.ton-kho.tsv').read_text().splitlines() if s and not s.startswith('#')]; assert len(ids)==30
arguments=read('lap-luan-r2.json')
counter={'i7:doc_danh_gia:77:16':'i7_66','j1:_la_so:96:11':'j1_85','j1:doc_danh_gia:83:43':'j1_72','j1:_kiem_tep:185:7':'j1_126','k3:_kiem_tep:187:7':'k3_128','h2:BO_SINH':'h2_BO_SINH','j1:_kiem_tep:190:7':'j1_131','j1:_kiem_tep:221:11':'j1_154','kho:r11_consumer_ascii_conclusion':'r11','h2:PHI_LOI_KHAI':'h2_PHI','i4:RE_TOKEN:luong_tu@13 +→*':'i4','h2:TOKEN':'h2_TOKEN','j1:kiem_mien:340:25':'j1_264','j1:kiem_ho_so:349:11':'j1_273','j1:kiem_ho_so:363:19':'j1_287','j1:chon_provenance:160:77':'j1_160','j1:kiem_v4:384:51':'j1_384','j1:kiem_v4:385:15':'j1_385'}
dups={'kho:identity_126_7':'j1:_kiem_tep:185:7','kho:identity_131_7':'j1:_kiem_tep:190:7','kho:identity_154_11':'j1:_kiem_tep:221:11','kho:identity_262_25':'j1:kiem_mien:340:25','kho:identity_271_11':'j1:kiem_ho_so:349:11','kho:identity_285_19':'j1:kiem_ho_so:363:19','kho:identity_85_11':'j1:_la_so:96:11'}
for x,y in dups.items(): assert H[x]['sha256']==H[y]['sha256']
rows=[]; disposition=collections.Counter()
for ident,old,_,_,mutsha,_ in ids:
 h=H[ident]; assert h['sha256']==mutsha and B[ident]['phan_hang']==old
 if h['phan_hang']=='GIET':
  final='GIET'; detail='Ca `'+','.join(h['giet'])+'`; tín hiệu `'+h['assertion'].replace('|','\\|')+'`. Đối chứng nguyên vẹn rc 0 trong phan-chung.json.'
 else:
  assert h['phan_hang']=='SONG' and old!='VO_CAN',ident
  final='TUONG_DUONG'; key=dups.get(ident,ident); detail=arguments[key].replace('|','/').replace('\n',' ')
  if ident in dups: detail=f'Cùng toàn bộ src/sha256 với `{key}` (đã đối chiếu manifest). '+detail
  if key in counter:
   c=counter[key]; n,d=proof['dem'][c]; assert n>0 and d==0; detail+=f' Đã đo `{c}`: {n} lượt, 0 lệch; tuong-duong-r2.json.'
  elif key.startswith('e:'): detail+=f" Đã đo {len(proof['exit'])}/10 argv, 0 lệch rc/stdout/stderr; tuong-duong-r2.json."
  else: assert key=='g:_thu_muc_dung_ten:309:52'; detail+=' Đã đo sentinel-r2.json: 160/160, 0 lệch.'
 disposition[final]+=1; rows.append(f'| `{ident}` | {old} | {h["phan_hang"]} | {final} | {detail} |')
assert disposition=={'GIET':3,'TUONG_DUONG':27}
intro=f'''# Bảng 30 ID — dot-a-rang r2 g2

Base `{BASE}`; ứng viên là working tree chưa commit, tệp test sha256 `{TEST}`.
Module sha256 `{head[0]['neo']['goc']}`; luật 9 `do` rc 0, HOAN_TAT, đủ 1062 ID.
Hạng máy `SONG` được giữ riêng với kết luận `TUONG_DUONG`; không đổi nhãn máy để tạo GIET.

Lập luận đã đọc lại trên module r2 và caller hiện hành: module CLI, `land_evidence_nguon.l8`, D2b `_d2b_kiem`/`cmd_kiem_dong_wp`, test A/B và `danh_gia_gate_test`.
Tập kiểu nói về các đường gọi thực trong kho; không giả định có caller ngoài kho tiêm lớp Python, thay monkeypatch YAML loader hoặc thay hằng module.
`callers-r2-run3.txt` được trích bằng rg các tên hàm trong tệp Python kể cả `.claude`; danh sách gồm cả bản sao module lịch sử trong `ops/reviews` và không tự chứng minh alias/getattr động. Các bản sao ấy có module riêng; caller đang dùng module chính được đối chiếu bằng đọc mã.
Phép đo hữu hạn hỗ trợ lập luận miền kiểu/caller, không tự chứng minh mọi đầu vào. Windows native chưa đo; `PureWindowsPath` và seam mô phỏng không thay bằng chứng Windows.
Mỗi mục bỏ sót mà reviewer tìm được vẫn là finding; bảng này không giới hạn phạm vi review.

| ID | Hạng base | Hạng máy head | Kết luận | Ca giết hoặc lập luận + phép thử |
|---|---|---|---|---|
'''
(A/'bang-30-id.md').write_text(intro+'\n'.join(rows)+'\n\nTổng: GIET 3 + TUONG_DUONG 27 + chờ quyết định 0 = 30.\n')
obligations=[
('R4-01: năm bộ độc lập','BO_DOI_SO_DAC_TA; kiem_bo_sinh/a135 so AST, BO_SINH_MONG và lời gọi','Q1 đổi đồng thời từng bộ 1..5','5/5 rc 3 DO:a135; repr/codepoints tại doi-so-base-repr-run3.txt; phan-chung.json'),
('Không thừa/thiếu','Độ dài 5 và tập danh tính bằng nhau','Q2 bỏ bộ ở mọi caller; thêm bộ thứ sáu','2/2 rc 3 DO:a135'),
('Hằng không dựng từ nguồn động','_hang_doi_so_doc_lap chỉ nhận literal/tuple/cộng/chr(int)','Q3 từ MONG, AST, vòng gọi','3/3 rc 3 DO:a135'),
('Đối chứng xanh','a137 cùng đường nạp/chạy a135','Q4 nguyên vẹn','rc 0; đủ 11 biến thể Q1–Q4'),
('Giữ ca cũ/a136 và hợp đồng','Full suite A','247 đột biến và 2 tự kiểm','CA 84/84; DOT BIEN 247/247; WAVE C 14/14, 15/15; TONG: DAT (luật 9 duyệt cả 98 ca)'),
('VO_CAN phải GIET','a138 nhận dữ liệu v4 hợp lệ; bắt riêng KeyError thành TinHieuChotCa','g:kiem_v4:385:42','GIET theo luật 9 do; DO:a138; baseline rc 0'),
('Băm phụ thuộc v4 toàn bộ','a138 so nhãn và lý do v4_phu_thuoc_la','h2:BO_SINH_V4_PHU; k3:_kiem_tep:203:75','2 GIET theo luật 9 do; DO:a138'),
('30 ID có kết luận','bang-30-id.md; miền kiểu và mọi caller thực','Đếm biểu thức + đối chứng RE_DAU; CLI exit; sentinel; kiểu','3 GIET + 27 TUONG_DUONG; 0 chờ quyết định'),
('Không tụt hạng','Đối chiếu đủ 1062 ID và băm nguồn','Mọi 1032 GIET nền còn GIET','0 GIET → hạng khác; chuyen-hang-1062.json/.tsv'),
('Consumer B','Full suite B và cổng nguồn','145 đột biến, 2 tự kiểm','CA 44/44; DOT BIEN 145/145; WAVE C 12/12, 14/14; TỔNG: ĐẠT'),
('Selftest','Sandbox và chứng cứ điều phối tách riêng','Base/head cùng 16 lỗi sandbox; điều phối ngoài sandbox','Sandbox failed 1776/1792 rc 1, delta 0; điều phối 1792/1792 hai vế, raw rc không được ghi trong log; theo prompt tiếp tục'),
('Lint/phạm vi','Ruff base/head; diff --check/numstat','Đối chiếu base','Ruff rc 0 hai vế, delta 0; diff rc 0; +122/-3 đúng một tệp'),
('Thời gian','Ba cặp xen kẽ B/H, H/B, B/H','Sáu lượt full suite cùng máy',f"median delta {timing['median_delta']:.3f}s; max delta {timing['max_delta']:.3f}s; passed; timing-result.json")]
(A/'bang-nghia-vu.md').write_text('# Bảng nghĩa vụ — dot-a-rang r2 g2\n\n| Nghĩa vụ | Mệnh đề/ca | Phản chứng | Kết quả |\n|---|---|---|---|\n'+''.join('| '+' | '.join(x)+' |\n' for x in obligations))
# Working tree identity: calculate Git tree hashes without writing index or object store.
def tree_oid(tree,replacements):
 entries=[]
 for item in subprocess.check_output(['git','ls-tree','-z',tree]).split(b'\0'):
  if not item: continue
  hdr,name=item.split(b'\t',1); mode,typ,oid=hdr.split(); oid=replacements.get(name,oid)
  entries.append(mode.lstrip(b'0')+b' '+name+b'\0'+bytes.fromhex(oid.decode()))
 data=b''.join(entries); return hashlib.sha1(b'tree '+str(len(data)).encode()+b'\0'+data).hexdigest()
blob=run('git','hash-object',F); ops=tree_oid('HEAD:ops',{b'gate_output_doi_chieu_test.py':blob.encode()}); working_tree=tree_oid('HEAD',{b'ops':ops.encode()})
patch=subprocess.check_output(['git','diff',BASE]); (A/'dot-a-rang-final.patch').write_bytes(patch)
assert sha(A/'dot-a-rang-final.patch')=='b0c0f1a3689871387225c5496e1ca70f7049ef064455e05cc955f960cb2f436e'
tests=[]
ledger=lines('nghiem-thu.jsonl')
for n in ('1-test-A','2-test-B','3-nguon','4-selftest','5-ruff-head','6-diff-check','6-numstat'):
 x=next(x for x in ledger if x['step']==n); assert x['test_sha256']==TEST
 tests.append(dict(x,status='passed' if x['rc']==0 else 'failed',evidence_origin='run2 3d8623c1; reused exact bytes as authorized in prompt'))
tests.append(dict(scan,status='passed',positive='HOAN_TAT; 1062 IDs; 0 LOI_CHAY; 0 regressions'))
tests.append(dict(step='8-timing',status='passed',command='python3 -B ../ra/chay-bo-sung.py (after law9)',rc=0,evidence='timing-result.json',samples=timing['rows'],median_delta=timing['median_delta'],max_delta=timing['max_delta']))
handoff=dict(schema_version=1,packet='dot-a-rang',packet_id='dot-a-rang',revision=2,generation=2,role='executor',provider='openai_codex',model_family='openai',execution_surface='codex_cli',transport='machine',session_id='9aba7bbc474a4a78bc2545e30155564e',model='KHONG_DO_DUOC',effort='KHONG_DO_DUOC',identity_source='../run3/9aba7bbc/run.json',sandbox='workspace-write; approval never; repository .git read-only',status='needs_followup',executor_work='complete on frozen uncommitted bytes',base_sha=BASE,head_sha=BASE,head_tree=run('git','rev-parse','HEAD^{tree}'),candidate_sha=None,working_tree_hash=working_tree,working_tree_hash_method='Git SHA-1 tree computed from HEAD trees with sole test blob replacement; no objects/index written',test_sha256=TEST,test_blob_oid=blob,spec_hash=sha(A/'spec/dot-a-rang-r2.md'),spec_source_oid='a1738521ede9591fc01021d64d4e76723249c0b9',lease_id='dot-a-rang-r2-g2-codex',authority_evidence='authority-run3.json',immutable_acceptance_baseline=BASE,continuation_base=BASE,reviewed_candidate=None,changed_paths=[F],numstat=numstat,patch='dot-a-rang-final.patch',patch_sha256=sha(A/'dot-a-rang-final.patch'),commit_message='COMMIT_MSG.txt',tests=tests,law9=dict(base=base[0]['neo'],head=head[0]['neo'],counts=dict(collections.Counter(r['phan_hang'] for r in H.values())),transitions={f'{x} -> {y}':n for (x,y),n in summary.items()},regressions=0,inventory_disposition=dict(disposition),pending_decision=0),equivalence=dict(status='passed',evidence=['bang-30-id.md','lap-luan-r2.json','tuong-duong-r2.json','tuong-duong-doi-chung-r2.json','sentinel-r2.json','proof-types-r2.json','callers-r2-run3.txt'],counterexample_control=control['dem']['doi_chung']),selftest=dict(sandbox_status='failed',sandbox_rc=1,base='1776/1792',head='1776/1792',delta=0,coordinator_reported_status='passed',coordinator_base='1792/1792',coordinator_head='1792/1792',coordinator_raw_rc=None,coordinator_source='selftest-dieu-phoi/nen.selftest.log and sau.selftest.log; supplied prompt run3',disposition='Continue per explicit run3 instruction; preserve failed sandbox status'),limits=['Windows native not_run; coordinator/reviewer determines required lane.','Full GitHub CI not_run; workflow dispatch forbidden to this executor.','Local admission on committed candidate not_measured; coordinator commits identical bytes then measures exact SHA.','66 KHONG_AP_DUNG regression anchors out of scope, retained in dau-head/hoi_quy.jsonl.','Finite executable probes supplement proofs over actual caller/type domains; no claim of exhaustive arbitrary Python object space.','Serving model/effort and final launcher rc are not measurable from inside active run.'],findings=[],remaining_work=['Coordinator commits exact test bytes after sha256 readback, then remeasures gates on that SHA.','Independent Claude review is dispatched by coordinator.','Coordinator handles required CI/Windows and later approval/land.'],next_role='reviewer',manual_next_action='Commit exact bytes, measure on resulting SHA, dispatch independent Claude reviewer. Do not change test bytes while retaining this evidence.',copyable_prompt=f'Packet dot-a-rang r2 g2 #1569: verify test sha256 {TEST}, commit unchanged sole file {F}, record full SHA/tree, remeasure acceptance, then independent Claude read-only review of diff from {BASE}; spec/lease in authority-run3.json; no executor self-review.',committed=False,pushed=False,pr_opened=False,workflow_dispatched=False,bundle_created=False,created_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
# Human readable command/rc/output summary, including original failures.
text=[f'Packet dot-a-rang r2 g2; test_sha256={TEST}',f'BASE={BASE}; HEAD remains base; candidate uncommitted; working_tree={working_tree}','Provider openai_codex / codex_cli / machine; Linux Python 3.13.18; core.abbrev=7; full clone.', 'Steps 1–4 retained from run2 on identical bytes, authorized by run3 prompt.']
for t in tests:
 text += ['',str(t['step']), 'command: '+(shlex.join(t['command']) if isinstance(t['command'],list) else t['command']),f"rc={t['rc']} status={t['status']}"]
 if 'log' in t:
  out=pathlib.Path(t['log']).read_text(); positive=[s for s in out.splitlines() if s.startswith(('CA:','DOT BIEN:','TU KIEM','TONG:','TỔNG:','== tl selftest','All checks passed','HOAN_TAT','TONG 1062'))]
  text+=positive or [out[-1500:]]
text+=['','Selftest coordinator: base=1792/1792, head=1792/1792; logs checked; raw process rc unavailable in supplied logs. Sandbox remains failed 1776/1792 rc=1 both sides, 16 same IDs, delta=0. Run3 explicitly instructs continuation.','',f'numstat: {numstat}',f'law9 transitions: {dict(summary)}','GIET regressions=0; inventory 3 GIET + 27 TUONG_DUONG + 0 pending = 30','',json.dumps(timing,ensure_ascii=False,indent=2),'','Per-command probe receipts: tail-run3.jsonl, bo-sung.jsonl, kiem-hien-vat-run3.json.']
(A/'nghiem-thu.txt').write_text('\n'.join(text)+'\n')
artifacts=['dot-a-rang-final.patch','COMMIT_MSG.txt','bang-30-id.md','bang-nghia-vu.md','nghiem-thu.txt','nghiem-thu.jsonl','chuyen-hang-1062.json','chuyen-hang-1062.tsv','dau-head/kq.jsonl','dau-head/tat_ca.jsonl','dau-head/hoi_quy.jsonl','7-luat9.log','tuong-duong-r2.json','tuong-duong-doi-chung-r2.json','proof-types-r2.json','sentinel-r2.json','phan-chung.json','timing-result.json','timing-samples.json','bo-sung.jsonl','tail-run3.jsonl','authority-run3.json','preflight-run3.json','kiem-hien-vat-run3.json','do-tuong-duong-r2.py','do-sentinel-r2.py','do-kieu-r2.py','do-phan-chung.py','chay-bo-sung.py','tiep-run3.py','sau-luat9-run3.py','hoan-tat-run3.py','doi-so-base-repr-run3.txt','callers-r2-run3.txt','lap-luan-r2.json','selftest-delta.json','selftest-dieu-phoi/nen.selftest.log','selftest-dieu-phoi/sau.selftest.log']
handoff['artifacts']=[dict(path=str(A/p),size=(A/p).stat().st_size,sha256=sha(A/p)) for p in artifacts]
(A/'handoff.yaml').write_text(yaml.safe_dump(handoff,allow_unicode=True,sort_keys=False))
print(json.dumps(dict(status='complete',test_sha256=TEST,numstat=numstat,law9=handoff['law9']['counts'],inventory=dict(disposition),working_tree=working_tree,timing=timing),ensure_ascii=False,indent=2))
