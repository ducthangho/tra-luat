from pathlib import Path
import collections,datetime,hashlib,json,subprocess,yaml
S=Path(__file__).resolve().parents[2]; O=S/'out'; H=S/'handoff/ops/handoff/wp1553-r3-g1/9e1e3cb'
h=yaml.safe_load((O/'handoff.yaml').read_text());original=yaml.safe_load((H/'handoff.yaml').read_text())
head=subprocess.check_output(['git','-C',S/'repo','rev-parse','HEAD'],text=True).strip()
tree=subprocess.check_output(['git','-C',S/'repo','rev-parse','HEAD^{tree}'],text=True).strip()
status=subprocess.check_output(['git','-C',S/'repo','status','--porcelain'],text=True)
assert head=='9e1e3cba6550caf0f14eb783b553a36cca4ab2c0' and not status
numstat=subprocess.check_output(['git','-C',S/'repo','diff','--numstat','f40e2f4',head],text=True)
r=subprocess.run(['git','-C',S/'repo','diff','--check','f40e2f4',head],capture_output=True,text=True)
assert r.returncode==0
(O/'gate/final-git.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':head,'tree':tree,'status':status,'numstat':numstat,'diff_check_rc':r.returncode,'diff_check_output':r.stdout+r.stderr,'new_commits':0},ensure_ascii=False,indent=2)+'\n')
reason='sandbox từ chối tạo socket ở bước 4 (cong_b4_vc_trong_han_tuong, PermissionError errno 1); bước 4 và bước 7 chưa hoàn tất'
h.update(status='blocked',next_role='executor',luot_handoff='5 (generation 2: DỪNG do permission; không phải handoff sẵn sàng review)',head_sha=head,head_tree=tree,tested_sha=head,summary='Codex gen 2 đã xác minh đầu vào; bảo toàn mã và L8; đo chập chờn 3/3 lượt, mỗi lượt 96/96. Bước 4 dừng do sandbox không cho tạo socket: Python 3.13.18 mảnh 2 đạt 121/122, 3 ca native Windows bỏ qua; khác lỗi r1187 đã biết. Không sửa mã, không commit, không chạy tiếp bước 7, không push hay gọi mạng bên ngoài. Chưa đủ điều kiện giao reviewer.')
h['loi_windows']['chap_chon_sau_sua']='gate/chap-chon/: ứng viên 3/3 lượt đạt, mỗi lượt CA TAP 96/96, rc=0; đối chứng 3/3 lượt CA TAP 85/93, rc=1, cùng tám ca đỏ. Mã sản phẩm giống nhau; test đối chứng từ b866b42. Lệnh: bash out/cong_cu/lap_chap_chon.sh <cwd>/chap-chon 3 <cwd>/repo/ops/gate_output_doi_chieu.py <cwd>/repo/ops/gate_output_doi_chieu_test.py. Hai clone thường dựng trong một lệnh, --shared; log đầy đủ, không cắt stdout. XONG 2026-12-04T07:05:10Z. CA TAP 96 đếm toàn bộ CA của driver; gate chính báo 82 và chạy wave riêng, không đổi mẫu số.'
w=h['w06']['quet_lop']
w['luot_quet_ung_vien']='not_run ở gen 2 do permission-stop tại bước 4. Điểm dừng kế thừa được kiểm neo: 499/1029 đột biến áp dụng, 489 GIET + 10 SONG, còn 530. Manifest có 1054 dòng: 1029 có src + 25 KHONG_AP_DUNG. Không gọi 1054 là số đột biến chạy; không có HOAN_TAT.'
w['doi_chieu']='not_run: chưa có lượt quét đầy đủ của ứng viên và 7991e83. Không có bằng chứng 0 GIET→khác trên bốn mốc. Script đã chuẩn bị ở cong_cu/so_bon_moc.sh và cong_cu/tong_quet_g2.py, chưa chạy.'
w['song_con_lai']='10 SONG trong PHẦN điểm dừng 499/1029: '+', '.join(x['id'] for x in json.loads((O/'quet/9e1e3cb/TRANG_THAI.json').read_text())['non_killed_partial'])+'. Đây không phải danh sách đủ của ứng viên; lời khai đối ứng cũ giữ trong handoff nguồn, gen 2 chưa thực hiện đối chiếu đủ.'
w['chi_co_o_ung_vien_khong_GIET']='not_measured: thiếu lượt quét đủ và bảng đối chiếu bốn mốc; không khẳng định nhóm này rỗng.'
w['so_cai_mat_neo']='not_measured trên ứng viên. Sổ cái lịch sử của 432b8cb giữ nguyên trong gói handoff nguồn; không lấy thay kết quả ứng viên.'
w['luot_quet_432b8cb']='Kế thừa đã kiểm neo: 1029/1029, 996 GIET, 31 SONG, 2 VO_CAN; out/quet/432b8cb/kq.jsonl. Chưa đối chiếu với ứng viên hoàn tất.'
for t in h['tests']:
 if t['name'].startswith('bước 4 '):
  t.update(status='failed',evidence='G2: 2/66 việc có biên nhận hoàn tất, đều trên P313: mảnh 1 nền 43/43, rc=0; mảnh 2 nền 121/122, BỎ QUA 3 native Windows, rc=1. Ca cong_b4_vc_trong_han_tuong chết lúc socket.__init__ với PermissionError errno 1 Operation not permitted. MẢNH 125/125 là số ca được gọi, KHÔNG phải số đạt. Mảnh 0 và 3 đang chạy lúc dừng, không có tổng; 62 việc khác chưa bắt đầu. P312, gom và các mảnh đột biến chưa chạy. Driver bị ngắt bằng Ctrl-C, rc=130. Đây là blocker quyền riêng, không phải miễn trừ r1187. Log: gate/manh/manh.tong; gate/manh/repo-p313/manh-2.log; gate/dung-tien-trinh.json.')
 if t['name'].startswith('bước 7 '):
  t.update(status='not_run',evidence='Gen 2 chưa chạy do dừng tại bước 4 theo thứ tự được giao. Điểm dừng kế thừa, đã kiểm neo: ứng viên 499/1029 (489 GIET, 10 SONG; còn 530); 7991e83 110/1035 (107 GIET, 3 SONG; còn 925). Chưa có kết quả đủ hoặc bảng đối chiếu bốn mốc. gate/kiem-neo-ke-thua.json; quet/<sha>/TRANG_THAI.json.')
h['test_selection']['selected_groups']=['bước 1 (kế thừa đúng SHA)','bước 2 (kế thừa đúng SHA)','bước 3 + R3 (kế thừa đúng SHA)','bước 4 (failed/partial, permission)','bước 5 (kế thừa đúng SHA)','bước 6 (kế thừa; final diff check rc=0)','bước 7 (not_run ở gen 2)','chập chờn (3/3 × 96/96)']
h['luot_codex_g2'].update(status='blocked',completed=['Kiểm hash prompt bàn giao, handoff và SPEC; head/tree/branch/write set/trần khớp.', 'Xác minh CPython 3.12.10 và 3.13.18, PyYAML 6.0.3; sửa lỗi đường dẫn venv trong script sao chép.', 'Kiểm neo sáu bộ quét bàn giao; kiểm dấu dương và rc của gate kế thừa.', 'Đo chập chờn: ứng viên 3/3 × 96/96; đối chứng 3/3 × 85/93.', 'Khởi chạy bước 4 với tối đa hai tiến trình; dừng vì PermissionError tạo socket.', 'Bảo toàn L8, sáu prior_class_status, lớp đề xuất trong lop_moi và bang_U_F; SHA không đổi.'],stop={'reason':reason,'protocol':'docs/PROTOCOL_DA_PHIEN.md §12: permission stop condition; AGENTS.md §5/§6: evidence thiếu không là pass','log':'gate/manh/repo-p313/manh-2.log','driver_exit_code':130},unexecuted=['bước 4 còn lại','bước 7 tiếp điểm dừng','đối chiếu bốn mốc','review'],deviations=['PROMPT.md ghi venv3121 nhưng đường đúng là venv31210; đã đo đúng CPython 3.12.10.', 'Script gốc lọc/cắt log chập chờn; bản sao G2 giữ stdout đầy đủ và rc thật riêng.', 'Checkpoint ứng viên 499/1029 áp dụng, không phải 498/1054; checkpoint 7991e83 110/1035, không phải 101 hoặc 111/1029.', 'next_role giữ executor thay reviewer vì trạng thái blocked và gate chưa đủ; không kích hoạt review từ handoff dở.', 'Không có bundle mới vì không có commit mới.'],no_network_policy='Không gọi GitHub, không push/comment, không doctor/chuan-bi (có thể truy cập mạng/secrets); lỗi socket phát sinh từ ca loopback trong suite được giao.')
h['chua_do_duoc']=[reason,'Windows local và Windows CI trên ứng viên: not_run bởi gen 2; M9 not_run; điều phối phụ trách.','r1187: gen 2 chưa tới mảnh đột biến 8; không tự xác nhận miễn cho SHA này.']+[x for x in original['chua_do_duoc'][2:]]
h['remaining_work']=['Điều phối cấp môi trường chạy được test socket loopback, đúng lease/generation còn hạn; không nới hoặc mock ca để đi qua sandbox hiện tại.', 'Executor kế: chạy đủ bước 4 hai Python; lưu mọi N/N và ca bỏ qua; giữ lỗi r1187 riêng và để điều phối xử lý miễn đúng SHA.', 'Trước bước 7 và trước nhận checkpoint, kiểm lại quet-moi; dùng cong_cu/quet_g2.py sau khi bước 4 hoàn tất. Tiếp điểm dừng ứng viên và 7991e83, đối chiếu bốn mốc, liệt kê toàn bộ không-GIET. Script chuẩn bị chưa chạy; chỉ nhận điểm dừng neo khớp.', 'Chỉ thêm ca vào ops/gate_output_doi_chieu_test.py nếu quét cho đột biến sống không tương đương; commit nối lịch sử đúng trailer, rồi chạy lại bước 1–7; đổi mã sản phẩm hoặc vượt +1000 thì dừng.', 'Sau khi đủ: hoàn tất handoff reviewer, review độc lập theo họ tác giả; điều phối đo Windows, xử lý L8/miễn r1187, push/PR/CI theo authority.']
h['manual_next_action']='Điều phối nhận hồ sơ DUNG.md và log permission, chuyển phần còn lại sang môi trường có năng lực socket loopback; không giao reviewer từ hồ sơ này.'
h['copyable_prompt']='Executor tiếp nối wp1553 r3 generation 2 dưới lease wp1553-r3-g2-codex-20261204 còn hạn (kiểm authority trước khi chạy). HEAD '+head+', tree '+tree+'. Đọc PROMPT.md, out/DUNG.md và out/handoff.yaml. Mã không đổi. Chập chờn đã xong 3/3 × 96/96; bước 4 dở vì sandbox từ chối socket, không phải lỗi r1187. Cần môi trường đủ năng lực, chạy đủ bước 4 rồi bước 7 và đối chiếu bốn mốc. Không chạy lại gate đã xong nếu SHA không đổi. Bảo toàn lớp, L8, K2, trần 4 tệp/+1000; không mạng bên ngoài, không push/comment, không tự review. Prompt này không tự cấp lease.'
h['failure']={'fingerprint':hashlib.sha256(b'wp1553:b4:cong_b4_vc_trong_han_tuong:socket:PermissionError:EPERM').hexdigest(),'category':'permission'}
assert h['prior_class_status']==original['prior_class_status'] and h['bang_U_F']==original['bang_U_F'] and h['lop_moi']==original['lop_moi']
(O/'handoff.yaml').write_text(yaml.safe_dump(h,allow_unicode=True,sort_keys=False,width=160))
stop='''# Dừng do môi trường — wp1553 r3 generation 2

HEAD: `'''+head+'''`; tree: `'''+tree+'''`. Không sửa mã hoặc tạo commit.

Bước 4, Python 3.13.18, mảnh 2: `cong_b4_vc_trong_han_tuong` chết khi tạo socket với `PermissionError: [Errno 1] Operation not permitted`.
Dòng nền là `121/122 đạt · BỎ QUA: 3`; `125/125` trong dòng MẢNH chỉ là số ca được gọi.
Ba ca bỏ qua là native Windows, được ghi riêng trong log. Đây là lỗi quyền ngoài lỗi `r1187` đã biết.

Bằng chứng: `gate/manh/repo-p313/manh-2.log`, `gate/manh/manh.tong`, `gate/dung-tien-trinh.json`.
Protocol §12 yêu cầu dừng khi gặp permission stop condition. Đã ngắt driver (rc 130), không nới sandbox hoặc sửa test để né lỗi.
Mảnh 1 đạt 43/43; mảnh 0 và 3 bị ngắt, không có dòng tổng. Chỉ 2/66 việc hoàn tất, không được coi bước 4 đạt.

Phần đã xong: chập chờn 3/3 lượt ứng viên 96/96, đối chứng cả ba 85/93; kiểm băm input, neo quét, log gate kế thừa, L8 và final Git.
Bước 7 chưa chạy tiếp. Checkpoint đã kiểm neo: ứng viên 499/1029, còn 530; 7991e83 110/1035, còn 925.
Manifest có thêm dòng KHONG_AP_DUNG theo công cụ ghim; giữ toàn bộ, không giảm inventory.
Không có quét đầy đủ hay bảng đối chiếu bốn mốc của ứng viên. Chưa đủ điều kiện giao reviewer.

Điều phối cần chuyển việc còn lại sang môi trường chạy được test socket loopback, với lease/authority đúng và còn hạn.
Không phải yêu cầu đổi mã sản phẩm. Không push, comment hoặc gọi mạng bên ngoài. Không tạo bundle mới vì không có commit mới.
'''
(O/'DUNG.md').write_text(stop)
non=json.loads((O/'quet/9e1e3cb/TRANG_THAI.json').read_text())['non_killed_partial']
summary='''# wp1553 r3 — lượt 5, Codex generation 2

- SHA cuối: `'''+head+'''`.
- Tree: `'''+tree+'''`; cây sạch; không có commit mới.
- Numstat so `f40e2f4`: 4 tệp, **+809/−104**; trần +1000; `diff --check` rc 0.

| Bước | Kết quả |
|---|---|
| Chập chờn | **3/3 lượt × 96/96**, rc 0; đối chứng **3/3 × 85/93**, rc 1 |
| 1, P312/P313 | Kế thừa đúng SHA: **82/82 ca, 247/247 đột biến**, rc 0 ở cả hai |
| 2, P312/P313 | Kế thừa đúng SHA: **40/40 ca, 145/145 đột biến**, rc 0 ở cả hai |
| 3 + R3 | Kế thừa: **TỔNG ĐẠT**, 182 hồ sơ; hai vế 302 dòng, diff 0 byte |
| 4 | **DỪNG**, 2/66 việc hoàn tất: P313 mảnh 1 **43/43**; mảnh 2 **121/122**, 3 bỏ qua native Windows; 0 và 3 bị ngắt; P312/gom/đột biến chưa chạy |
| 5 | Kế thừa: **1677/1677** phản chứng, selftest **1789/1789**, rc 0 |
| 6 | Kế thừa: Ruff F **0→0, 0→0, 3→3, 13→13**; delta 0. Final Git kiểm lại đạt |
| 7 | Chưa chạy tiếp; checkpoint ứng viên **499/1029** (489 GIET, 10 SONG), còn 530; `7991e83` **110/1035**, còn 925; chưa đối chiếu bốn mốc |

Blocker: `cong_b4_vc_trong_han_tuong` không tạo được socket trong sandbox (`PermissionError errno 1`). Log gốc: `gate/manh/repo-p313/manh-2.log`.
Driver ngắt rc 130 theo permission stop condition của protocol §12. Không lấy `MẢNH 125/125` làm số ca đạt. Lỗi này khác `r1187`; không tự miễn hoặc sửa test.

**Không GIET đã biết trong điểm dừng ứng viên (danh sách chưa đầy đủ):** '''+', '.join('`'+x['id']+'`' for x in non)+'''.
Cả 10 là SONG được kế thừa; handoff G1 khai chúng đã có ở các mốc trước. G2 chỉ kiểm neo, chưa kiểm lại đối chiếu đủ hoặc chứng minh mọi trường hợp tương đương; không dùng danh sách này để nghiệm thu. Chi tiết: `quet/9e1e3cb/TRANG_THAI.json`.

Điểm lệch: đường Python đúng là `venv31210`, không phải `venv3121`; manifest ứng viên 1054 dòng = 1029 áp dụng + 25 KHONG_AP_DUNG, mốc 7991e83 là 1035 áp dụng + 22 KHONG_AP_DUNG. Log chập chờn giữ nguyên stdout và rc. L8 giữ nguyên băm; K2 và mã sản phẩm không đổi. Giữ sáu lớp, lớp đề xuất và bảng U/F.

`handoff.yaml` ghi **blocked / next_role: executor**, vì chưa đủ gate để giao reviewer; đây là điểm lệch với mẫu handoff hoàn tất. Windows, CI, M9 chưa đo bởi G2. Không push/comment; không bundle mới. Điều phối cần môi trường đủ năng lực để chạy tiếp theo `DUNG.md`.

DUNG: '''+reason+'\n'
(O/'TOM_TAT.md').write_text(summary)
print(summary)
