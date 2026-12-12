import pathlib,subprocess,json,hashlib,collections,re,yaml,datetime,shlex
root=pathlib.Path.cwd(); r=root.parent/'ra'; target=root/'ops/gate_output_doi_chieu_test.py'
sha=hashlib.sha256(target.read_bytes()).hexdigest(); base='5fbf6db913338ea02f50a6222e8cc1ab926e3b80'
read=lambda p:[json.loads(x) for x in (r/p).read_text().splitlines()]
steps=read('nghiem-thu.jsonl'); extra=read('bo-sung.jsonl')
assert all(x['rc']==0 and x['test_sha256']==sha for x in steps+extra)
b,h=read('nen-5fbf6db/kq.jsonl'),read('dau-head/kq.jsonl')
b0,h0=b.pop(0),h.pop(0); bm={x['id']:x for x in b}; hm={x['id']:x for x in h}
assert len(b)==len(h)==len(bm)==len(hm)==1062 and set(bm)==set(hm)
assert h0['neo']['test']==sha and h0['neo']['manifest']==b0['neo']['manifest']
assert all(bm[k]['sha256']==hm[k]['sha256'] for k in bm)
regress=[k for k in bm if bm[k]['phan_hang']=='GIET' and hm[k]['phan_hang']!='GIET']
assert not regress and not any(x['phan_hang']=='LOI_CHAY' for x in h)
assert 'HOAN_TAT neo=' in (r/'7-luat9.log').read_text()
(r/'bang-chuyen-hang.tsv').write_text('id\tbase\thead\tca_giet\n'+''.join(f'{k}\t{bm[k]["phan_hang"]}\t{hm[k]["phan_hang"]}\t{",".join(hm[k]["giet"])}\n' for k in sorted(bm)))
trans=collections.Counter((bm[k]['phan_hang'],hm[k]['phan_hang']) for k in bm)
(r/'chuyen-hang.json').write_text(json.dumps(dict(total=1062,transitions=[dict(base=a,head=b,count=n) for (a,b),n in sorted(trans.items())],regressions=regress),indent=2)+'\n')
proof=json.loads((r/'tuong-duong-r2.json').read_text()); control=json.loads((r/'tuong-duong-doi-chung-r2.json').read_text()); timing=json.loads((r/'timing-result.json').read_text())
assert proof['ok'] and control['ok'] and timing['passed'] and timing['test_sha256']==sha
reasons=json.loads((r/'lap-luan-r2.json').read_text())
dups={'kho:identity_126_7':'j1:_kiem_tep:185:7','kho:identity_131_7':'j1:_kiem_tep:190:7','kho:identity_154_11':'j1:_kiem_tep:221:11','kho:identity_262_25':'j1:kiem_mien:340:25','kho:identity_271_11':'j1:kiem_ho_so:349:11','kho:identity_285_19':'j1:kiem_ho_so:363:19','kho:identity_85_11':'j1:_la_so:96:11'}
for k,v in dups.items():
 assert bm[k]['sha256']==bm[v]['sha256']; reasons[k]='Cùng toàn bộ nguồn đột biến (sha256 '+bm[k]['sha256']+') với '+v+'. '+reasons[v]
ids=[x.split('\t')[0] for x in (r/'spec/dot-a-rang-r2.ton-kho.tsv').read_text().splitlines() if x and not x.startswith('#')]
assert len(ids)==len(set(ids))==30
lines=['# Bảng 30 ID — dot-a-rang r2/g2', '', f'Base `{base}`; ứng viên là cây chưa commit, test sha256 `{sha}`. Hạng head bên dưới là phép đo trên đúng bytes ấy, không phải HEAD nền.', '',
'Đã đọc lại module r2 (sha256 4507d4a99fc57013cd7a31c44d2b227fa31edfcdf8b575cd9390f66bf586bedf), mọi biểu thức và caller liên quan. Tương đương được xét trên các đầu vào mà caller thực có thể đưa vào theo đặc tả, không bao gồm monkeypatch hàm/regex/loader hay lớp Python tùy ý không nạp được qua dữ liệu thực. Phép thử hữu hạn hỗ trợ lập luận miền đầu vào; nó không tự chứng minh mọi đầu vào.', '',
'`do-tuong-duong-r2.py` được tái dẫn xuất từ script g1 sau khi đọc lại từng neo r2; các tên counter có số dòng lịch sử được giữ làm khóa, không phải số dòng r2. Chạy đủ ca trên bản có đo, gồm CLI; `tuong-duong-r2.json` ghi số lần/độ lệch. `--doi-chung` thêm một cặp RE_DAU fullmatch/match đã biết khác: phải phát hiện lệch; xem `tuong-duong-doi-chung-r2.json`. `do-sentinel-r2.py` và `do-kieu-r2.py` là phép thử bổ sung. Các kết quả không thay luật 9 đầy đủ.', '',
'| ID | Hạng base | Hạng head | Kết luận | Ca giết hoặc lập luận và phép thử |','|---|---|---|---|---|']
counts=collections.Counter()
for k in ids:
 raw=hm[k]['phan_hang']; status='GIET' if raw=='GIET' else 'TUONG_DUONG'
 if status=='GIET': desc='Luật 9: '+', '.join(hm[k]['giet'])+'; '+hm[k]['assertion']
 else:
  assert raw=='SONG' and k in reasons,k; desc=reasons[k]
 counts[status]+=1; lines.append(f'| `{k}` | {bm[k]["phan_hang"]} | {raw} | {status} | {desc.replace(chr(10)," ").replace("|","∣")} |')
assert hm['g:kiem_v4:385:42']['phan_hang']=='GIET'
lines+=['',f'Tổng: {counts["GIET"]} GIET + {counts["TUONG_DUONG"]} TUONG_DUONG + 0 chờ quyết định = 30.', '',
'Kết quả phép đo biểu thức: `'+json.dumps(proof['dem'],ensure_ascii=False)+'`; 0 vị trí vắng, 0 lần lệch. Các caller ngoài module có tác động được ghi rõ trong từng dòng; đặc biệt D2b kiểm kiểu chuỗi của merge_commit trước khi truyền làm head cho kiem_mien.', '',
'Không phát hiện module sai cần quyết định. Các ID/tập toán tử ngoài inventory và 66 mục kho KHONG_AP_DUNG nằm ngoài nghĩa vụ packet.']
(r/'bang-30-id.md').write_text('\n'.join(lines)+'\n')
obligations='''# Bảng nghĩa vụ — dot-a-rang r2/g2

| Nghĩa vụ | Mệnh đề/ca | Phản chứng | Kết quả/hiện vật |
|---|---|---|---|
| R4-01: chép độc lập đúng năm bộ | BO_DOI_SO_DAC_TA, _hang_doi_so_doc_lap, kiem_bo_sinh/a135 | Q1 đổi đồng thời từng bộ 1..5 ở lời gọi và BO_SINH_MONG | 5 biến thể rc 3, DO:a135; phan-chung.json; repr/codepoints gốc tại doi-so-base-repr.txt |
| R4-01: không thừa/thiếu | len=5, set(AST)=set(MONG)=set(goi)=dac_ta | Q2 bỏ bộ rỗng ở mọi caller; thêm bộ thứ sáu ở cả hai nơi | 2 biến thể rc 3, DO:a135 |
| R4-01: hằng không phụ thuộc nguồn kiểm | Bộ đọc biểu thức chỉ literal, tuple, cộng, chr(int) | Q3 dựng từ MONG, AST, hoặc vòng gọi bộ sinh | 3 biến thể rc 3, DO:a135 |
| Đối chứng nguyên vẹn | a137 nạp và chạy cùng đường | Q4 không sửa nguồn | rc 0 |
| Giữ phản chứng a136 | a136 và các ca hiện có không đổi tên | Bộ sinh sai ở từng miền; bỏ/lặp/thay MONG; AST không đọc được | Full suite 84/84; luật 9 baseline đủ ca |
| VO_CAN bắt buộc GIET | a138 kiểm kiem_v4 trên dữ liệu hợp lệ, chặn riêng KeyError bằng TinHieuChotCa | g:kiem_v4:385:42 | GIET bởi luật 9; control xanh, mutant DO:a138 |
| Phụ thuộc v4 chính xác | a138 so nhãn passed/not_measured và lý do v4_phu_thuoc_la | h2:BO_SINH_V4_PHU và k3:_kiem_tep:203:75 | GIET bởi luật 9; băm đúng xanh, ~them~/prefix/suffix bị từ chối |
| 30 ID có kết luận | bang-30-id.md: ca giết hoặc miền kiểu/caller/lập luận theo ID | Probe biểu thức, CLI, sentinel, kiểu; đối chứng dương RE_DAU | 3 GIET + 27 TUONG_DUONG = 30; script và JSON kèm theo |
| Không tụt hạng | So đủ ID/sha256 đột biến của base/head | Mọi GIET ở base phải còn GIET | bang-chuyen-hang.tsv, chuyen-hang.json; 0 tụt hạng |
| Hợp đồng bốn dòng, ca cũ | Full suite A, B và consumer nguồn | 247 đột biến trong suite A, tự kiểm phân hạng | Log bước 1–3; N/N và TONG/TỔNG dương |
| Lint, selftest, diff | Ruff base/head; selftest; git diff so base với working tree | Cùng runtime/bytes test cuối | nghiem-thu.txt |
| Thời gian | Ba cặp base/head cùng máy, xen kẽ thứ tự | Full suite ở cả sáu mẫu; không chạy heavy gate song song | timing-result.json, timing-samples.json và sáu log; median delta ≤60s, max delta ≤120s |
| Phạm vi | Chỉ ops/gate_output_doi_chieu_test.py | diff --check, --numstat, status | +122/-3, ≤300 dòng thêm; không commit/push/PR/workflow/bundle |
'''
(r/'bang-nghia-vu.md').write_text(obligations)
# Require the four contractual lines at the end of A, plus nonzero measured denominators.
a_log=(r/'1-test-A.log').read_text().splitlines(); last=a_log[-4:]
assert re.fullmatch(r'CA: (\d+)/(\d+) dat',last[0]) and re.fullmatch(r'DOT BIEN: (\d+)/(\d+) bi giet dung ly do',last[1])
for line in last[:2]:
 a,b=map(int,re.search(r'(\d+)/(\d+)',line).groups()); assert a==b and a>0
assert last[2].startswith('TU KIEM PHAN HANG: DAT') and last[3]=='TONG: DAT'
for step in steps+extra:
 step['status']='passed'; step['positive_evidence']=(r/pathlib.Path(step['log']).name).read_text().splitlines()[-8:]
assert 'TỔNG: ĐẠT' in (r/'3-nguon.log').read_text()
assert re.search(r'(\d+)/\1', (r/'4-selftest.log').read_text())
num=subprocess.check_output(['git','diff','--numstat',base],text=True).strip(); assert num=='122\t3\tops/gate_output_doi_chieu_test.py'
assert subprocess.run(['git','diff','--check',base]).returncode==0
assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==base
patch=subprocess.check_output(['git','diff',base]); (r/'dot-a-rang-final.patch').write_bytes(patch)
text=[f'Test sha256 lúc đo và bàn giao: {sha}', 'Phạm vi: working tree cuối = base 5fbf6db + đúng bytes test này, chưa commit. HEAD nền không phải candidate commit.', 'Provider: openai_codex; execution_surface: codex_cli; transport: machine; Linux Python 3.13.18.', '']
for x in steps+extra:
 text += [shlex.join(x['command']),f'rc={x["rc"]}; seconds={x["seconds"]:.3f}; log={x["log"]}']
 text += (r/pathlib.Path(x['log']).name).read_text().splitlines()[-8:]+['']
text+=['Ruff base rc=0; head rc=0; delta=0.', 'Bước 6 dùng git diff <base> đối chiếu working tree theo đính chính prompt; <base>...HEAD sẽ rỗng do không commit.', num, 'Luật 9: '+json.dumps(list(trans.items()),ensure_ascii=False),'0 GIET nền đổi hạng.', 'Thời gian: '+json.dumps(timing,ensure_ascii=False),'CI/Windows/review: not_run; điều phối xử lý sau khi commit hộ.']
(r/'nghiem-thu.txt').write_text('\n'.join(text)+'\n')
artifact_names=['COMMIT_MSG.txt','bang-30-id.md','bang-nghia-vu.md','dot-a-rang-final.patch','nghiem-thu.txt','nghiem-thu.jsonl','bo-sung.jsonl','dau-head/kq.jsonl','7-luat9.log','bang-chuyen-hang.tsv','chuyen-hang.json','phan-chung.json','do-phan-chung.py','do-tuong-duong-r2.py','tuong-duong-r2.json','tuong-duong-doi-chung-r2.json','do-sentinel-r2.py','sentinel-r2.json','do-kieu-r2.py','proof-types-r2.json','timing-result.json','timing-samples.json','chay-nghiem-thu.py','chay-bo-sung.py','preflight.json','doi-so-base-repr.txt','lap-luan-r2.json','callers-r2.txt','diffs-30.txt','manifest-30.jsonl','tat-ca-base-reconstructed.jsonl']
artifacts=[dict(path=str(r/p),sha256=hashlib.sha256((r/p).read_bytes()).hexdigest(),size=(r/p).stat().st_size) for p in artifact_names]
handoff=dict(schema_version=1,packet='dot-a-rang',packet_issue=1569,revision=2,generation=2,lease_id='dot-a-rang-r2-g2-codex',spec_hash='6a91b6c29cf42599626cae72dcbb20c973df5546ce5e60890d62a9957518a719',spec_source_oid='a1738521ede9591fc01021d64d4e76723249c0b9',provider='openai_codex',model_family='openai',execution_surface='codex_cli',transport='machine',role='executor',session_id='3d8623c1',status='needs_followup',executor_work='done',base_sha=base,head_sha=base,head_tree=subprocess.check_output(['git','rev-parse','HEAD^{tree}'],text=True).strip(),candidate_sha=None,tested_sha=None,test_sha256=sha,working_tree_patch_sha256=hashlib.sha256(patch).hexdigest(),numstat=num,changed_paths=['ops/gate_output_doi_chieu_test.py'],commits=[],tests=steps+extra,inventory=dict(total=30,GIET=counts['GIET'],TUONG_DUONG=counts['TUONG_DUONG'],cho_quyet_dinh=0),regressions=0,performance=timing,artifacts=artifacts,commit_message=str(r/'COMMIT_MSG.txt'),next_role='reviewer',manual_next_action='Điều phối kiểm băm test, commit hộ đúng bytes, đo lại trên SHA ấy và gọi reviewer Claude độc lập; Executor không tự review/push/PR/merge/workflow.',remaining_work=['Điều phối tạo candidate commit và nghiệm thu exact SHA theo prompt.','Reviewer Claude độc lập; CI ci-dot-bien-du và Windows theo phân loại của reviewer do điều phối gọi.'],limitations=['Chưa có candidate commit; các kết quả neo bytes working tree, HEAD/tree báo ở đây là nền.','Không có review/approval/CI/Windows trong run này.','Phép thử tương đương hữu hạn chỉ hỗ trợ lập luận miền kiểu/caller theo từng ID.','66 mục kho KHONG_AP_DUNG ngoài phạm vi; không tuyên bố bao phủ toán tử ngoài bộ quét ghim.'],hint_provenance_note='Áp lại bản vá của chính executor cùng generation, xác minh hash; dùng script g1 làm tư liệu rồi đọc lại mọi neo/caller r2 và đo lại. Không áp patch reviewer.',copyable_prompt=f'Kiểm {r}/handoff.yaml và test sha256 {sha}; commit hộ đúng một tệp từ working tree trên base {base}, giữ revision 2/generation 2, đo lại nghiệm thu exact SHA rồi gọi reviewer Claude độc lập. Không nhận bằng chứng working tree là CI/review trên commit.',completed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(r/'handoff.yaml').write_text(yaml.safe_dump(handoff,allow_unicode=True,sort_keys=False))
print(json.dumps(dict(test_sha256=sha,numstat=num,inventory=handoff['inventory'],transitions=handoff['regressions'],handoff=str(r/'handoff.yaml')),ensure_ascii=False))
