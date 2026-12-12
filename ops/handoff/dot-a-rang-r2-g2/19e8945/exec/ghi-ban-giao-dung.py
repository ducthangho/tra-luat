import pathlib,json,subprocess,hashlib,yaml,datetime,re,shlex
root=pathlib.Path.cwd(); ra=root.parent/'ra'; path=root/'ops/gate_output_doi_chieu_test.py'
base='5fbf6db913338ea02f50a6222e8cc1ab926e3b80'; sha=hashlib.sha256(path.read_bytes()).hexdigest()
steps=[json.loads(x) for x in (ra/'nghiem-thu.jsonl').read_text().splitlines()]
baseline=json.loads((ra/'4-selftest-base.json').read_text())
fail=lambda p: re.findall(r'^  \[FAIL\] (.+)$',p.read_text(),re.M)
f_head=fail(ra/'4-selftest.log'); f_base=fail(ra/'4-selftest-base.log')
comparison=dict(base=baseline,head=next(x for x in steps if x['step']=='4-selftest'),base_failed_ids=f_base,head_failed_ids=f_head,added_failures=sorted(set(f_head)-set(f_base)),removed_failures=sorted(set(f_base)-set(f_head)),base_summary=(ra/'4-selftest-base.log').read_text().splitlines()[-1],head_summary=(ra/'4-selftest.log').read_text().splitlines()[-1])
(ra/'selftest-delta.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2)+'\n')
reason='Selftest bắt buộc không đạt N/N; cần điều phối xử lý gate/môi trường ngoài phạm vi một tệp test, không tự sửa ngoài write set.'
for x in steps:
 x['status']='passed' if x['rc']==0 else 'failed'; x['positive_evidence']=pathlib.Path(x['log']).read_text().splitlines()[-6:]
steps += [dict(step='7-luat9',command=['python3','-B','ops/reviews/wp1236-r10-soan/quet_dot_bien.py','do','ops/gate_output_doi_chieu.py','ops/gate_output_doi_chieu_test.py',str(ra/'spec/dot-a-rang-r2.kho-A.jsonl'),'--thu-muc-ra',str(ra/'dau-head'),'--song-song','4'],rc=None,status='not_run',reason=reason),dict(step='8-thoi-gian',command='python3 -B ../ra/chay-bo-sung.py (ba cặp base/head xen kẽ)',rc=None,status='not_run',reason=reason)]
patch=subprocess.check_output(['git','diff',base]); (ra/'dot-a-rang-final.patch').write_bytes(patch)
num=subprocess.check_output(['git','diff','--numstat',base],text=True).strip(); head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(); tree=subprocess.check_output(['git','rev-parse','HEAD^{tree}'],text=True).strip()
assert head==base and num=='122\t3\tops/gate_output_doi_chieu_test.py'
assert sha=='76bc46298b9e452f0bb487fa515070fb6b2f57d962028c5d9748622c960c7304'
rows=[x.split('\t') for x in (ra/'spec/dot-a-rang-r2.ton-kho.tsv').read_text().splitlines() if x and not x.startswith('#')]
reasons=json.loads((ra/'lap-luan-r2.json').read_text()); kills={'g:kiem_v4:385:42','h2:BO_SINH_V4_PHU','k3:_kiem_tep:203:75'}
dups={'kho:identity_126_7':'j1:_kiem_tep:185:7','kho:identity_131_7':'j1:_kiem_tep:190:7','kho:identity_154_11':'j1:_kiem_tep:221:11','kho:identity_262_25':'j1:kiem_mien:340:25','kho:identity_271_11':'j1:kiem_ho_so:349:11','kho:identity_285_19':'j1:kiem_ho_so:363:19','kho:identity_85_11':'j1:_la_so:96:11'}
for k,v in dups.items(): reasons[k]='Cùng sha256 nguồn đột biến với '+v+' (manifest-30.jsonl). '+reasons[v]
lines=['# Bảng 30 ID — bàn giao dừng trước luật 9 head','',f'Test working tree sha256 `{sha}`; HEAD nền `{base}`. **Chưa phải bảng nghiệm thu cuối.** Hạng head là not_run vì selftest bắt buộc đỏ; không gán GIET/TUONG_DUONG chính thức từ phép thử riêng hay lập luận chưa đo đủ.','',
'| ID | Hạng base | Hạng head | Ca/lập luận đã có và việc còn thiếu |','|---|---|---|---|']
for row in rows:
 k=row[0]
 if k in kills: desc='a138: bản gốc rc 0, mutant rc 3 với DO:a138_v4_khoa_bo_sinh_va_phu_thuoc; phan-chung.json. Còn thiếu phân hạng GIET từ luật 9 đầy đủ.'
 else: desc='DỰ THẢO TUONG_DUONG, chưa nghiệm thu: '+reasons[k]+' Script phép đo biểu thức do-tuong-duong-r2.py mới kiểm neo/compile, chưa chạy cả suite.'
 lines.append(f'| `{k}` | {row[1]} | not_run | {desc.replace("|","∣")} |')
lines+=['','Tổng inventory: 30 = 3 có phản chứng a138 đã chạy + 27 có lập luận r2 dự thảo. Tổng nghiệm thu chính thức: 0 GIET đã xác nhận bằng luật 9 head + 0 TUONG_DUONG đã hoàn tất toàn bộ phép đo + 30 chưa nghiệm thu = 30. Đây là công việc còn thiếu khi dừng, không phải trạng thái thứ ba được đặc tả chấp nhận để hoàn tất §2.2.','',
'Đã đọc lại mọi lập luận trên module r2; bổ sung caller D2b của kiem_mien mà bảng g1 bỏ sót. Probe sentinel 160/160 và probe kiểu 13/13, Path 4/4 đã chạy; chúng chỉ chứng minh miền mẫu đã đo. Không phát hiện module sai cần sửa ngoài write set trong phạm vi đã đọc.']
assert len(rows)==30
(ra/'bang-30-id.md').write_text('\n'.join(lines)+'\n')
(ra/'bang-nghia-vu.md').write_text('''# Bảng nghĩa vụ — bàn giao chưa hoàn tất

| Nghĩa vụ | Mệnh đề/ca | Phản chứng | Kết quả |
|---|---|---|---|
| Năm bộ chép từ đặc tả | BO_DOI_SO_DAC_TA; kiem_bo_sinh/a135 đòi cả ba nguồn bằng hằng độc lập | Q1: đổi đồng thời từng bộ 1..5 | 5/5 rc 3, DO:a135; phan-chung.json; repr/codepoints gốc: doi-so-base-repr.txt |
| Không thừa/thiếu | Các độ dài bằng 5 và tập danh tính bằng nhau | Q2 bỏ một bộ ở mọi caller; thêm bộ thứ sáu | 2/2 rc 3, DO:a135 |
| Không dựng hằng từ nguồn đang kiểm | _hang_doi_so_doc_lap chỉ nhận literal/tuple/cộng/chr(int) | Q3 từ MONG, AST, vòng gọi | 3/3 rc 3, DO:a135 |
| Đối chứng xanh | a137 cùng đường nạp/chạy a135 | Q4 nguyên vẹn | rc 0 |
| Giữ ca cũ/a136 và hợp đồng đầu ra | Full suite A | 247 mutant trong suite và 2 tự kiểm phân hạng | CA 84/84; DOT BIEN 247/247; TONG: DAT |
| ID VO_CAN phải GIET | a138 kiểm L8v4 hợp lệ, KeyError chuyển thành tín hiệu chốt riêng | g:kiem_v4:385:42 | Targeted control rc 0, mutant rc 3 DO:a138; luật 9 head not_run |
| Phụ thuộc v4 chính xác | a138 so nhãn và lý do v4_phu_thuoc_la | h2:BO_SINH_V4_PHU, k3:_kiem_tep:203:75 | Targeted control rc 0, mutant rc 3 DO:a138; luật 9 head not_run |
| 30 ID có kết luận cuối | Bảng 30 ID | Lập luận miền kiểu/caller; script biểu thức; probe sentinel/kiểu | Chưa hoàn tất: 27 lập luận dự thảo, 3 phản chứng riêng; không coi là nghiệm thu §2.2 |
| Không tụt hạng | So 1062 ID base/head | Mọi GIET nền còn GIET | not_run vì dừng tại gate selftest; chưa có bảng chuyển hạng head |
| Tương thích consumer B | Full suite B, cổng nguồn | 145 mutant và tự kiểm | 44/44, 145/145; TỔNG: ĐẠT, 0 vi phạm/0 không đo được |
| Selftest bắt buộc | scripts/tl.py --selftest trên working tree và base sạch | Đối chiếu danh sách ca đỏ | failed; xem selftest-delta.json, không coi delta 0 là pass |
| Lint và phạm vi | Ruff base/head; diff --check/numstat | Đối chiếu với base | Ruff rc 0 cả hai, delta 0; diff check rc 0; +122/-3 đúng một tệp |
| Ba cặp thời gian | Chạy base/head xen kẽ cùng máy | Sáu mẫu full suite | not_run; chỉ có mẫu A head 423.625s, không dùng thay ba cặp |
''')
summary=[f'Test sha256 cuối: {sha}',f'HEAD nền: {head}',f'Tree nền: {tree}','Provider openai_codex / execution_surface codex_cli / transport machine','Working tree chưa commit theo chỉ thị.','']
for x in steps:
 cmd=shlex.join(x['command']) if isinstance(x['command'],list) else x['command']; summary += [cmd,f'status={x["status"]}; rc={x["rc"]}',*x.get('positive_evidence',[]),x.get('reason',''),'']
summary += ['Đối chiếu selftest với base:',json.dumps(comparison,ensure_ascii=False,indent=2),'','Ruff base/head đều rc 0; delta 0.','Bước 6 dùng working tree so base; base...HEAD rỗng do không commit, không phải diff cần nghiệm thu.','Các phản chứng riêng: python3 -B ../ra/do-phan-chung.py rc 0; 11/11 Q variants đúng tín hiệu; control a138 rc0, 3 mutants rc3.','python3 -B ../ra/do-sentinel-r2.py rc0: 160/160 cặp; python3 -B ../ra/do-kieu-r2.py rc0: 13/13 kiểu và 4/4 Path.','do-tuong-duong-r2.py: chỉ xác minh mọi neo duy nhất và compile, chưa thực thi; không nhận kết luận phép đo.','CI, Windows, review, commit, push, PR, workflow: not_run.']
(ra/'nghiem-thu.txt').write_text('\n'.join(summary)+'\n')
files=['COMMIT_MSG.txt','bang-30-id.md','bang-nghia-vu.md','dot-a-rang-final.patch','nghiem-thu.txt','nghiem-thu.jsonl','selftest-delta.json','4-selftest-base.json','4-selftest-base.log','4-selftest.log','selftest-environment-probe.json','preflight.json','phan-chung.json','do-phan-chung.py','do-tuong-duong-r2.py','do-sentinel-r2.py','sentinel-r2.json','do-kieu-r2.py','proof-types-r2.json','lap-luan-r2.json','doi-so-base-repr.txt','manifest-30.jsonl','tat-ca-base-reconstructed.jsonl','callers-r2.txt','diffs-30.txt','clone-pair.json','chay-nghiem-thu.py','chay-bo-sung.py']
artifacts=[dict(path=str(ra/f),sha256=hashlib.sha256((ra/f).read_bytes()).hexdigest(),size=(ra/f).stat().st_size) for f in files]
handoff=dict(schema_version=1,packet='dot-a-rang',packet_id='wp1569',packet_issue=1569,revision=2,generation=2,lease_id='dot-a-rang-r2-g2-codex',spec_hash='6a91b6c29cf42599626cae72dcbb20c973df5546ce5e60890d62a9957518a719',spec_source_oid='a1738521ede9591fc01021d64d4e76723249c0b9',provider='openai_codex',model_family='openai',execution_surface='codex_cli',transport='machine',model_identity='Exact model/effort serving this run not independently measured',session_id='3d8623c1',role='executor',status='blocked',reason=reason,stop_source='AGENTS.md §6: gate thiếu bằng chứng dương; protocol §12 stop condition. Không sửa các module/selftest ngoài write set.',base_sha=base,head_sha=head,tree=tree,candidate_sha=None,tested_sha=None,test_sha256=sha,working_tree_patch_sha256=hashlib.sha256(patch).hexdigest(),numstat=num,changed_paths=['ops/gate_output_doi_chieu_test.py'],commits=[],tests=steps,selftest_comparison=comparison,inventory=dict(total=30,confirmed_head_GIET=0,completed_TUONG_DUONG=0,targeted_kill_receipts=3,draft_equivalence_arguments=27,acceptance_pending=30),regression_status='not_run',performance=dict(status='not_run',head_single_seconds=steps[0]['seconds'],paired_samples=[]),environment=dict(os='Linux',python='3.13.18',core_abbrev=7,shallow=False,sandbox='workspace-write; original .git read-only; /tmp/.git empty ancestor present'),artifacts=artifacts,commit_message=str(ra/'COMMIT_MSG.txt'),next_role='executor',manual_next_action='Điều phối xử lý gate selftest/môi trường; tái giao run nếu authority còn hiệu lực. Giữ đúng bytes test/patch, không review như ứng viên đã nghiệm thu.',remaining_work=['Selftest đạt N/N trong môi trường hợp lệ; giữ kết quả đỏ của run này.','Chạy luật 9 do đầy đủ trên final working bytes, so đủ 1062 ID và 0 GIET tụt hạng.','Chạy script đo tương đương/đối chứng, hoàn tất bảng 30 ID và bảng chuyển hạng.','Ba cặp thời gian base/head xen kẽ, rồi handoff hoàn tất.','Điều phối commit hộ đúng bytes và đo lại trên SHA; reviewer Claude độc lập; CI/Windows theo packet.'],copyable_prompt=f'Nối tiếp dot-a-rang r2/g2 từ {ra}/handoff.yaml; HEAD nền {base}; test working tree sha256 {sha}; diff +122/-3. A/B/source/ruff/diff đã đạt; selftest đỏ, xem selftest-delta.json. Xử lý môi trường bằng authority phù hợp trước khi tiếp tục. Không sửa ngoài ops/gate_output_doi_chieu_test.py, không commit/push/PR/merge/workflow. Hoàn tất remaining_work và đo exact bytes cuối.',failure=dict(category='content',fingerprint='tl-selftest-16-failures-under-tmp-git'),hint_provenance_note='Áp lại bản vá của chính Executor generation này, xác minh sha256; đọc lại module/caller r2 trước khi dùng lập luận/script g1. Không áp patch reviewer.',limitations=['Chưa hoàn tất packet; không có candidate SHA đã nghiệm thu.','Delta selftest bằng 0 nếu đo được không thay nghĩa vụ N/N.','Probe /tmp/.git chỉ xác nhận guard thấy tổ tiên này, chưa chứng minh nguyên nhân toàn bộ 16 lỗi.','Không có phân hạng luật 9 head, không có kết quả không tụt hạng, chưa có ba cặp thời gian.','27 lập luận tương đương vẫn là dự thảo chưa có phép đo biểu thức đầy đủ.'],timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(ra/'handoff.yaml').write_text(yaml.safe_dump(handoff,allow_unicode=True,sort_keys=False))
print(json.dumps(dict(test_sha256=sha,status=handoff['status'],base_failed=len(f_base),head_failed=len(f_head),delta=comparison['added_failures'],numstat=num,handoff=str(ra/'handoff.yaml')),ensure_ascii=False))
