VERDICT: changes_requested
reviewed_spec_sha256: 51afcabd66b9edf642dc036104153464f4868bbd9d2e6f2640c20cb30acadb90
reviewed_commit: 5b01037545c83b693547ccbfb835b37b993a33b9

product_base: f40e2f4885c5f3425504470fcc3355bb1be33ca4

**Lượt 2/2: còn 4 finding P2 và 1 finding P3; không approve.** Đây là review đặc tả, chưa có mã wp1561. Không coi phản chứng hợp đồng nghiệm thu là mutant đã chạy trên một bản vá chưa tồn tại.

Reviewer: OpenAI Codex qua API, shell Linux, Python 3.13.18. Không có metadata độc lập để chứng thực tên model/effort phục vụ; không tự khai đã xác minh `gpt-6-astra`/mức suy luận. Băm được đo trước khi đọc SPEC. Đã đọc các skill `soan-spec`, `work-packet`, `cross-review`, `CLAUDE.md`, `AGENTS.md`, các mục protocol được yêu cầu, ADR-0053/0055/0060/0067 và đối chiếu nguồn wp1494 r5, review tiền nhiệm, Mission r96/r128. Báo cáo được ghi tăng dần rồi hoàn thiện. Chỉ ghi `out/` và bản sao tạm ngoài `src/`; không commit, push, gọi GitHub ghi hay dispatch.

Mọi dòng SPEC dưới đây thuộc băm ở đầu báo cáo; dòng mã thuộc base `f40e2f4`. Probe dùng fixture thường và lỗi lập trình tiêm có nhãn. Không dựng payload đầu vào thù địch.

## Finding

| id | severity | slug lớp | vị trí | mô tả | bằng chứng chạy được | gợi ý sửa |
|---|---|---|---|---|---|---|
| SP2-F01 | P2 | `mutant-oracles-non-discriminating` | Fixture F4, TC1–2/5/9/10 | F4 yêu cầu khung rỗng thuộc tập xét và hai khung có lượt, nhưng lại đòi nền fresh. Khung rỗng cũ thuộc R tạo nghĩa vụ S3 trước S5. TC9 còn chỉ so khung, không khóa bằng chứng ghi/S đã quyết; TC10 chỉ đòi mã ≥1 nên nuốt mã 3 thành 1 vẫn đạt. | `python3 -B out/evidence/probe_r2.py`: F4 đủ bốn lượt, C10, đóng tay và rỗng ⇒ `stale_or_missing/slot_cu_chua_dong`, rc1; lấp khung rỗng ⇒ fresh, rc0. Replay TC9 bỏ ghi/đoán chưa gửi/đổi S: true→true; TC10 mã3→1: true→true. | Tách fixture bảo toàn khỏi fixture fresh; khóa các quan sát độc lập của từng biên và mã thoát chính xác cho từng mã gốc. |
| SP2-F02 | P2 | `evaluation-report-evidence-dropped` | X6, Q5, mục tiêu 6, TC10 | X6 cho phép đầu ra tối thiểu năm khóa không giữ bất kỳ lượt, phép con hay trạng thái ghi nào. Đây vẫn là biểu hiện mất bằng chứng đã có, chỉ thêm chẩn đoán. Bảng thay thế §6 chỉ khai ngoại lệ trước E và L9, chưa khai X6. | `python3 -B out/evidence/probe_r2.py`: `normal_rows=2`, `output_rows=0`, `output_has_ghi=false` cho đầu ra thỏa mục tiêu 6. Đây là phép đo hợp đồng đầu ra, không phải chạy mã wp1561. | Giữ ảnh bằng chứng JSON an toàn từ lúc đo; chỉ bỏ trường không biểu diễn được và khai phần mất. Đồng bộ ngoại lệ §6; đo từng phần giữ lại, không dùng chuỗi hóa tùy tiện để giả làm bằng chứng. |
| SP2-F03 | P2 | `report-contract-inconsistent` | Mục tiêu 1 so với TC1 | Mục tiêu 1 giữ T4 đã tính; TC1 đòi mỗi phép con của lượt chưa chạy đều khong_danh_gia. Hai yêu cầu khác nhau ở T4. | `probe_r2.py`: T4=`[dat,dat]`, all_seven_unmeasured=false, six_unmeasured=true. | TC1 ghi chính xác sáu phép chưa chạy và ngoại lệ T4; đột biến riêng đổi T4 phải đỏ. |
| SP2-F04 | P3 | `measured-claims-not-reproducible` | Ngân sách dòng 208; `chua_do_duoc` dòng 280; nguồn dòng 32 | Nguồn r96 chỉ cấp Windows local cho B3, không phải chung "theo M3". Dòng 280 gọi bốn đột biến phụ thuộc cùng một ca là "bốn ca". Dẫn RV5-F01 tới mục tiêu 6 nhưng mục tiêu thật là 7. | `python3 -B out/evidence/measure_sources.py`: `windows_local_runs="B3 only: owner desktop first, then VM"`; wp1494 r5:499–501 cùng giới hạn. `baseline-tests.log`: một tên ca `n16_socket_that`, bốn tên mutant `f02_nen_*`. | Ghi đúng phạm vi cấp lượt; nếu M3 required thì phải có lượt được cấp hoặc miễn đúng H. Sửa đơn vị ca/đột biến và con trỏ mục tiêu. |
| SP2-F05 | P2 | `ad-hoc-owner-checkpoint` | `hinh_dang_ke_thua` dòng 255, so với `luat_dung` dòng 235 | "Lặp lần nữa ⇒ E1" biến tái xuất hiện thành điều kiện hỏi tự động, thiếu điều kiện đã xét lại mà không còn phương án có phép đo. §12 yêu cầu dừng để tự xét lại, không mặc định hỏi chủ kho; gắn nhãn E1 không tự tạo ra thẩm quyền. | `rg -n 'Lặp lần nữa|Cần chủ kho' src/ops/specs/wp1561-r1/SPEC.md`; `sed -n '1180,1188p' src/docs/PROTOCOL_DA_PHIEN.md`; `sed -n '24,27p' src/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md`. Dòng 255 vô điều kiện; protocol/ADR có điều kiện. Phản chứng TC9/10 trong `r2.json` còn phương án sửa có phép đo. | Viết "lặp ⇒ dừng vá, tự xét lại và ghi xet_lai_cach_lam; chỉ hỏi nếu thật sự E1/E3"; không tự mở thêm review hay xin vì hết mức dành trước. |

## Đo nền đã hoàn tất

`measure_claims.py`, `probe_paths.py`, `probe_oracles.py` đã chạy lại, rc0. Ba ADR đều có đúng một khai, phép hiện diện/tổ tiên đầu/first-parent = 0/128/1. Hai băm đích khớp. Suite tại f40e2f4 trên clone tạm: rc1, 480/481 ca, 289/293 đột biến; ca socket bị PermissionError và bốn đột biến phụ thuộc không được cấp tín dụng. Các kết quả JSON replay của probe lượt 1 chỉ đánh giá oracle r1, không được dùng để kết luận oracle r2 còn cùng lỗi.

## BẢNG ĐỐI CHIẾU SP1-F01..F06

Mỗi dòng nhận đúng một nhãn. Nhãn xét cả lớp, không chỉ câu cũ vừa sửa; việc sửa được biểu hiện cũ được ghi riêng để tránh phủ nhận tiến bộ của r2.

| finding lượt 1 | nhãn | phép đo và kết luận |
|---|---|---|
| SP1-F01 — `evaluation-report-evidence-dropped` | **VÁ HỜ** | Q1 bỏ lựa chọn xóa phép con, thêm tiến độ chung và X0–X6. `paths.log` xác nhận X0 và các biên ngoài `_danh_gia` có thật. Tuy nhiên đầu ra hợp lệ của X6 vẫn mất 2/2 lượt và toàn bộ `ghi` (`r2.json`). Mở SP2-F02; không gọi việc chỉ thêm thông báo lỗi là đóng lớp bảo toàn. |
| SP1-F02 — `mutant-oracles-non-discriminating` | **VÁ SINH LỖI MỚI** | Sáu phản chứng quan sát r1 nay **true→false** khi áp phép so r2 (`r1_six_observations_repaired_in_r2`): mất C10/definition, đổi attempt/SHA, bỏ lượt thứ tư, đổi phép chưa chạy, xóa phép nhưng giữ id, sai loại ngoại lệ thứ hai. Nhưng fixture F4 mới làm nền không fresh; TC5/9/10 mới còn true→true khi mất metadata/ghi hay nuốt mã 3. SP2-F01. |
| SP1-F03 — `report-contract-inconsistent` | **VÁ SINH LỖI MỚI** | Bảng thay thế §5/§6 đã sửa đúng mâu thuẫn cũ: gộp đã tính giữ nguyên, chưa tính KDD; ngoại lệ trước E/L9 và khung đóng tay được khai. Mâu thuẫn mới: mục tiêu 1 giữ T4=`dat`, TC1 đòi tất cả phép chưa chạy KDG; probe ra `all_seven_unmeasured=false`, `six_unmeasured=true`. SP2-F03. |
| SP1-F04 — `precedent-over-rule` | **ĐÃ SỬA ĐÚNG LỚP** | RV5-F01 thành mục tiêu 7 và TC14 bắt buộc, quét mọi phép so cùng dạng; không lấy miễn trên SHA cũ làm quyền bỏ sửa. Đọc lại comment 7198022915/7198265698/7198320762 khớp. Probe RV5 gốc vẫn 0→0; phép so chính xác độc lập cho 0→3 đúng ca, chứng minh việc phải sửa có thể đo. |
| SP1-F05 — `ad-hoc-owner-checkpoint` | **VÁ SINH LỖI MỚI** | Các mức 3/2/2 tùy ý cũ đã bỏ; đơn vị và nguồn có; hai lượt chỉ là mức dành trước; điểm hỏi băm/M9/P3 có E2. Nhưng dòng 255 mới đặt `lặp ⇒ E1` vô điều kiện, khác §12/ADR-0067. SP2-F05. Không suy rằng hết lượt dành trước tự cấp quyền gọi thêm trong phiên này. |
| SP1-F06 — `measured-claims-not-reproducible` | **VÁ SINH LỖI MỚI** | Giờ giữ chỗ đã đổi thành ISO xác định; đo lại AST có đúng 4 return trước E và 1 sau, cả ba ADR hợp lệ. Còn lời khai mới sai phạm vi Windows local, sai đơn vị 1 ca/4 đột biến socket, và con trỏ mục tiêu 6/7. SP2-F04. |

Theo §12, tập U lượt trước có 6 slug; lượt này xác minh đóng toàn lớp 1/6. Đây là **một** chuyển tiếp dưới 50%, không tự suy thành hai chuyển tiếp liên tiếp. Riêng hai lớp bằng chứng/oracle đã đủ lịch sử tái diễn nên phải tự xét lại cách làm và ghi `xet_lai_cach_lam`; điều đó không tự thành E1. Không đặt lại lịch sử khi chuyển từ review mã sang review đặc tả.

## BẢNG LỚP

Đã quét mục tiêu, nghiệm thu, Q1–Q5, bảng đường, bảng thay thế, ngân sách, luật dừng và phần chưa đo; không dừng ở một vị trí của finding.

| slug | các biểu hiện | severity cao nhất | phép kiểm đóng lớp |
|---|---|---|---|
| `evaluation-report-evidence-dropped` | L1–L4, X0; L9; X1–X5; X6; d14 và summary làm đối chứng. R2 vẫn cho X6 bỏ sạch bằng chứng. | P2 | Tiến độ chung cho lượt/phép/metadata; đối chiếu từng phần sau mọi biên, kể cả lỗi serialize ở một trường không liên quan. Báo cáo an toàn giữ các phần còn biểu diễn được và trạng thái ghi, khai rõ phần không giữ được; không đọc hay gửi lại. |
| `mutant-oracles-non-discriminating` | F4 không có nền fresh; TC1/T4; TC5 metadata và sau T7; TC9 trạng thái ghi/S và biên sau gửi; TC10 rc3→1; RV5; tiền tố lỗi, bộ đếm `_gop`, phân hạng rc4, mẫu MOI, danh mục 293 cũ. | P2 | Mỗi bất biến có gốc đạt và mutant rc3 đúng tên; fixture nền thực sự đạt điều kiện trước tiêm. So từng giá trị độc lập, gồm trạng thái/mã phép con, metadata, ghi, S, watermark và mã thoát chính xác. Không cấp tín dụng từ tổng số hay từ ca gốc đã đỏ. |
| `report-contract-inconsistent` | Bảng thay thế §3/5/6/9; mục tiêu 1/2; T4 trong TC1/5; khung đóng tay/rỗng; L9 và X6. | P2 | Một kết quả duy nhất cho mỗi fixture: T4 đã đo giữ đúng, sáu phép chưa chạy KDG; gộp đã/chưa tính được khai; ngoại lệ báo cáo không mâu thuẫn nghĩa vụ chung. X6 mất bằng chứng tính ở SP2-F02, không nhân thêm finding. |
| `ad-hoc-owner-checkpoint` | Hỏi băm theo r128, số dành trước/trần cứng, E2 miễn P3/M9/nâng trần, E3, câu tái diễn ⇒ E1. | P2 | Quét mọi câu hỏi/dừng: tái diễn chỉ kích hoạt tự xét lại; hỏi khi chứng minh điều kiện E thực sự. Xóa suy diễn tự động E1 từ số lần; giữ đúng trần độc lập và nguồn chủ kho. |
| `measured-claims-not-reproducible` | ADR, hashes, số dòng/return, counts, regex, lịch sử, nguồn ngân sách, ca/đột biến socket, con trỏ RV5. | P3 | Mỗi đơn vị/nguồn/phạm vi khớp số đo trên blob ghim; Windows chỉ B3 trong r96; một ca nền, bốn mutant phụ thuộc; RV5 dẫn mục tiêu 7. Giờ đo lịch sử không được coi là đã tái hiện bằng đo hiện tại. |
| `precedent-over-rule` | Quyết định RV5, M8/M1, miễn cũ, M5/M6/M9 và làn lưu trữ. | Không còn finding | Giữ mục tiêu 7/TC14 bắt buộc; mọi miễn phải đúng H/phạm vi và không miễn P2. |
| `bounded-evaluation-order-dependent` | Thứ tự E, cạn tổng, d99/d14, cấm đánh giá/I/O lại, chốt hoàn tất. | Không có finding mới độc lập | Hồi quy trước/bằng/quá hạn và nhật ký lời gọi; không biến khung đã `dat` thành kết luận tổng fresh sau lỗi. Các lỗ oracle đã tính SP2-F01. |
| `gate-input-under-declared`, `agent-recorded-debt` | TC19–21, M1/M3/M9 và các khoản P3 offline. | Không có hành vi sai mới được đo | Khi có H, khai đủ nghiệm thu/P3; không suy M1 từ K5 rc0, không ghi nợ hộ P2. Review này không chạy gate ứng viên. |

## TC1–10: răng của phép nghiệm thu

`r2.json` phân biệt rõ **chạy fixture base** với **phát lại điều kiện nghiệm thu trên JSON**. Chỉ RV5 trong `oracles.json` là mutant thực chạy trên bản sao mã base. Các mutant giả định dưới đây chưa được gán nhãn GIẾT/SONG của suite wp1561.

| TC | phần đã chặt hơn r1 | lỗ còn lại hoặc kết luận |
|---|---|---|
| 1 | So toàn dict hai lượt xong, tập/thứ tự E; mutant mất lượt cuối, attempt/C10; yêu cầu đỏ đúng tên trên base. | Nền F4 không fresh như đã khai; T4 mâu thuẫn mục tiêu 1. C10 được đặt ở **ít nhất một** lượt nhưng chưa buộc ở lượt đã xong trước tiêm. Đặt C10 chỉ ở lượt 4 thì `l1_bo_c10` trên kết quả đã xong không đổi quan sát. Chỉ rõ C10/definition trên lượt 1 hoặc 2; giữ một ca khác cho lượt dở. |
| 2 | Tiêm cả sớm và muộn, khóa SHA/watermark, có đối chứng fresh. | F4 làm chính đối chứng fresh đỏ trên nền đúng; sẽ không chứng minh được mutant chết vì fail-closed. Tách fixture fresh khỏi fixture có khung rỗng cần báo. |
| 3 | Hai lần `_gop`, giữ gộp đã tính, đếm lời gọi. Không còn dự đoán sai rằng gọi lại phải làm ngoại lệ lan. | Phép phân biệt đã đúng ở mức đặc tả. Cần fixture sao cho khung gộp đầu tiên thực sự có giá trị khác KDD để mutant "mọi khung KDD" có tác dụng; không dùng lần gọi rỗng do khung đóng tay. |
| 4 | So toàn `khung`, không chỉ id; mutant xóa phép. | Đúng hướng; khung đã gộp xong có thể so trọn với bản chuẩn. Cần giữ phép kiểm S1/null/watermark của TC2 ở biên muộn. |
| 5 | Tiêm nhiều ranh giới và k=1; giữ chính xác phép đã đo. | Chỉ so `phep` không phát hiện `run_attempt=None`, mất C10/definition/mốc tuổi: true→true trong probe. Chưa có biên **sau T7, trước gắn `phep`/return**: probe trace tại 670 bắt được cả 7 kết quả nhưng base mất hết. Mục tiêu 2 phủ nghĩa vụ ấy, TC5 chưa buộc đo. |
| 6 | Cạn tổng rồi dựng bù nổ; so toàn hai lượt, bộ đếm `_luot_trong`. | Đóng đúng thiếu sót X0 của r1 ở mức hợp đồng. Phải so với ca cạn tổng không tiêm, không dùng báo cáo không cạn làm bản chuẩn. R2 đã ghi đúng điều này. |
| 7 | Ba tầng L9; chuỗi đầy đủ, phân biệt hai lỗi; `except LoiTiem` hẹp và rc3 đúng ca. | Sửa đúng khe tiền tố/rc4 của r1. Nên dùng **hai lớp ngoại lệ khác nhau** và ít nhất hai lượt đã xong khi thử tầng 2/3, để không kiểm bảo toàn trên tập rỗng. Hợp đồng đã đòi lớp lỗi gốc/đệ nhị riêng; không có mã mới để xác nhận hiện thực. |
| 8 | L9+POST403 phải rc3; d14 không xóa khung, giữ marker. | Đây là đối chứng tốt cho lỗi ghi bình thường và ưu tiên ngân sách. Không thay được TC9 đối với ngoại lệ **sau POST đã gửi** hay TC10 với mã gốc3. |
| 9 | Mỗi chặng, rc3, chuỗi đúng, khung đúng, không I/O sau lỗi; hoàn tất lỗi ép S1. | Thiếu phép so `ghi`, bước đang dở `khong_biet`, S/SHA/watermark đã quyết ở các chặng sau, và marker lưới trước đó. Ba biến thể `ghi={}`, W5=`chua_gui`, đổi S đều true→true. Một ca tên `ghi` không bảo đảm có biên sau gửi; probe X4 sau POST thấy server giả đã có 1 comment và pending event. Phải khóa trước/sau gửi và từng bước W có nghĩa khác nhau, không chỉ đếm chặng. |
| 10 | Có đầu ra parse được, loại lỗi đầy đủ, không rc0. | `rc>=1` gom 1/2/3 thành cùng giá trị đạt; rc3→1 vẫn true, trái `max(mã_gốc,1)`. Đây là cùng dạng mất phân biệt như ký hiệu `-` của RV5. Đầu ra năm khóa còn cho phép mất toàn bộ bằng chứng (SP2-F02). Đo riêng gốc 0/1/2/3, yêu cầu chính xác 1/1/2/3. |

TC11–13 có đối chứng trước E/cạn tổng/d14/khóa mới và nhịp tim; TC14 bắt buộc sửa RV5; TC15 giữ **danh tính** 293 mutant, không chỉ tổng; TC16–21 là cổng/đo diff/M1/M3/M9 khi có H. Không lấy các yêu cầu tương lai này làm kết quả đã đạt. TC17 dùng Ruff F delta và TC18 numstat có phép đỏ cụ thể; TC19/20/21 có kết quả THIẾU/sai đầu vào cụ thể.

F4 không chỉ thất bại vì một fixture tôi chọn tình cờ: `xet=({F,P}∪R)−tay` (718). F có hai lượt; E phải trải ít nhất một khung khác F. Nếu R rỗng, khung thứ hai ấy chỉ có thể là P, nên không còn khung xét không đóng tay nào rỗng. Nếu R không rỗng, mọi khung xét khác F đều thuộc R; khung rỗng không đóng tay có `gop=vang`, nằm trong O, và S3 tại 745–746 thắng S5 fresh. Đặt "khung rỗng" ngoài tập báo cáo, hoặc dùng lại chính khung đóng tay, tránh được S3 nhưng không đo đối tượng khung rỗng thường mà TC đang muốn giữ. Cần tách hai fixture hoặc sửa điều kiện rõ ràng.

Kết quả fixture thường đủ bốn lượt, hai khung có lượt, một khung đóng tay riêng, một khung rỗng riêng, C10 trên lượt 20:

```text
F4_fill_empty_False: rc=1, S=[stale_or_missing,slot_cu_chua_dong], sha_audit=null
F4_fill_empty_True:  rc=0, S=[fresh,khung_xanh], sha_audit=eeee... (40 ký tự)
TC1_T4: T4=[dat,dat], all_seven_unmeasured=false, six_unmeasured=true
TC5_drop_current_metadata: before=true, after=true, full_equal=false
TC9_drop_write_evidence / assume_unsent / change_final_state: true -> true
TC10_swallow_write_exit: original_rc3=true, wrong_rc1=true, required_max=3
```

## Quét đường của lớp, không lấy L1–L9 làm trần

Đã đọc toàn bộ tệp base và lần theo nơi trả kết quả, nhánh lỗi, điểm bắt ngoại lệ, nơi lắp bản ghi/khung, writer và main. Phạm vi bằng chứng là dữ liệu báo cáo theo §6/T1–T7; không tự đổi nó thành nghĩa vụ lưu mọi byte tải xuống hay mọi biến cục bộ của một phép chưa hoàn tất.

| đường/biên base | đo/đọc mã | so với đặc tả r2 |
|---|---|---|
| L1 — `_phan_luot` lượt k≥2, 721–724 | `L1_third_start`: hoàn tất 10/20, reported ids rỗng, rc1 và 2 PATCH. | Mục tiêu 1/3, TC1–2 phủ nghĩa vụ. Lỗ nghiệm thu ở F4/T4 nêu trên. |
| L4 — phép con giữa lượt, 631–671, cả k=1 | `L4_T2_second`: lượt 10 xong, T1 của 20 đã có; lưới xóa cả khung. | Q1/mục tiêu 2 đã bắt buộc giữ, không còn quyền chọn khuôn rỗng. TC5 thiếu metadata. |
| **L4 mở rộng — sau T7, khi gắn `phep`/return, 659–671** | `probe_more_paths.py` tiêm tại 670: `pc` đã có T1–T7 đều dat; report rỗng, rc1, 2 PATCH, 1 POST. | Mục tiêu 2 theo nghĩa chung phủ; danh sách biên TC5 chỉ kết thúc sau T6, chưa có phép đo riêng. Đây là đường thêm, không phải đường ngoài lớp. |
| X0 — dựng bù 725–727 sau cạn tổng | 10/20 đã trả kết quả, `_luot_trong` cho 30 nổ ⇒ reported ids=[], rc1, 2 PATCH. | Có thêm rõ trong r2, Q3 cấm gọi lại helper; TC6 phủ. |
| L2 — gộp hoặc lắp khung 728–732 | `_gop` nổ sau mọi lượt ⇒ khung rỗng. Phân biệt trước/sau một khung đã gộp; lỗi khi `viet(k)`/lắp dict có cùng hậu quả. | Mục tiêu 1 và bảng thay thế §5 phủ. TC3 dùng bộ đếm, đã sửa đúng lớp. |
| L3 — `_da_dong`, watermark, nghĩa vụ, S và SHA, 735–767 | Probe `_da_dong` mất tất cả khung dù đã lắp xong. Đọc tiếp vòng watermark/chọn SHA: cùng catch 960. | Mục tiêu 1/3 và TC2/4 phủ, có ca muộn; không được giữ SHA fresh từ trạng thái trung gian. |
| L5 cũ — T4 hoặc D1 ném trước E | Hai probe đều called=[], completed=[], reported=[]; không có lượt đã đánh giá. | C1/TC11 phân loại KHÔNG mất lượt là đúng. Kết quả T4 chung không tự cho quyền bịa các lượt chưa được D1 chấp nhận. |
| L6 cũ — S1 bình thường trước E | T4 thiếu file, D1 HTTP403: không có lượt xong; AST bốn return 704/707/711/717. Hình D1/tính R đều trước E. | C1 đúng. Return 734 **không** thuộc nhóm này; được xét ở C2. |
| L7 cũ — cạn tổng bình thường | `L7_resource_exhaustion`, `L7_unstarted_placeholder`: bản ghi đã hoàn tất bằng nguyên bản; các id còn lại có mẫu dựng bù. | C2 đúng, đã vá RV4. Ngoại lệ khi dựng bù phải tách sang X0; không suy C2 an toàn thành X0 an toàn. |
| L8 cũ — d14 bình thường, 968–969 | `L8_time_exhaustion`: khung bằng trước d14, completed exact=true, SHA null/watermark cũ/nghĩa vụ rỗng, rc1. | C3/TC12 đúng; thêm lưới+d14 ở TC8 để giữ marker. |
| X1 — d99/d14, đổi pha/đặt hạn ghi, 966–971 | Probe đồng hồ ngay sau đánh giá: ngoại lệ lan, report=false, 0 PATCH. `viet(dong_den0)` trong d14 có thể ném khác với nhánh d14 thường. | Q4/mục tiêu 5 chặng `hoan_tat` phủ; phải ép S1 khi chưa hoàn tất, rc3 là luật mới đã khai ở bảng §9. |
| X2 — D8/D9, 973–979 | Probe lỗi lập trình D8: report=false, 0 PATCH. Lỗi HTTP bình thường qua wrapper vẫn thành dữ liệu/mã, không thuộc nhánh ngoại lệ này. | Mục tiêu 5 chặng `thong_tin` phủ; S đã quyết giữ nguyên, không gửi lại. |
| X3 — câu, C, nhịp tim/sự kiện, 980–1016 | `cau_master` nổ sau kết quả đánh giá: report=false, 0 PATCH. Lời gọi `nhip` nằm ngay trước W2/W7 nên có biên xen giữa pha ghi. | Mục tiêu 5 chặng chuẩn bị/ghi phủ theo vị trí thực thi; một tên chặng không thay nhật ký bước W. |
| X4 — helper trước gửi | `_ghi_than` trước W2 nổ: report=false, 0 PATCH. | Q4 phủ; cấm I/O sau lỗi là rõ. |
| **X4 mở rộng — sau POST đã thực hiện, trước ghi nhận kết quả, 1017–1021** | Probe gọi POST giả xong rồi ném: 1 PATCH, 1 POST, server có 1 comment, pending event bền còn true; ngoại lệ lan. | R2 đã cấm suy chưa gửi và mục tiêu 5 yêu cầu `khong_biet`, nên phủ nghĩa vụ. TC9 chưa bắt buộc biên này/so trạng thái W; SP2-F01. |
| X4 — W1/đối soát, W2/W3, W5/W6, W7/W8 | Đọc 991–1031 và `_ghi_than` 906–924: lỗi thoát helper sau bất kỳ bước nào cũng có thể bỏ report đã có. Lỗi trả về thông thường đi `loi_ghi=True` rồi vẫn trả report. | Cùng mục tiêu 5; giữ những bước đã biết, bước dở KBIET; không đổi số gửi/đối soát. Chưa tiêm từng W riêng; giới hạn ghi ở cuối. |
| **X5 — đang lắp báo cáo và sau lắp trước return, 1032–1037** | Trace tại 1034 và 1037: có khung/ghi đầy đủ trong locals, 2 PATCH+1 POST, nhưng không trả report. | Bảng liệt kê 1032–1036; mục tiêu 5 rộng tới "khi trả bc" nên phủ cả 1037. TC9 cần so `ghi`, không chỉ khung. |
| X6 — serialize ở main, 1054 | Probe cũ ném trong json.dumps: stdout 0 dòng. Replay đầu ra r2: stdout tối thiểu parse được nhưng 0/2 lượt và không ghi. | Có tên đường, chưa đóng lớp: mục tiêu 6/TC10 cho phép bỏ sạch bằng chứng. SP2-F02. |
| C4 — summary, 1055–1058 | Tệp summary không mở được: FileNotFoundError, nhưng stdout đã có 1 JSON đủ report. | Không thuộc lớp mất bằng chứng báo cáo; r2 loại phạm vi đúng. Không khẳng định mã thoát vẫn là mã `chay` nếu lỗi summary lan. |
| Đầu vào/env/W0 trước 958; lỗi thiết bị stdout | Trước đánh giá chưa có lượt/phép của E; stdout hỏng không có kênh đảm bảo xuất. | Không mở thêm nghĩa vụ giữ lượt chưa tồn tại. Thiết bị stdout ở `KHÔNG ĐO ĐƯỢC`, không giả định catch sửa được thiết bị. |
| L9 — bộ dựng mới nổ | Chưa có mã; chỉ kiểm hợp đồng ba tầng và phép tiêm được yêu cầu. | Mục tiêu 3/4 chuẩn bị S1 trước, giữ tầng trước, mã lỗi tách, tiếp tục ghi. TC7/8 cần được thi hành khi có H; chưa có bằng chứng code cho phép xanh giả. |

Các helper `_j`, `_goi`, bộ phân tích và `goi_tieu_dung` có nhánh chuyển lỗi thành kết quả Tn KDD. Khi kết quả được trả cho `_phan_luot`, các phép trước vẫn nằm trong `pc`; không tìm thêm đường **bình thường** xóa bản ghi ngoài các đường trên. Một ngoại lệ lập trình thoát helper khi đã có phép trước được tính trong L4, không gán thêm slug mới theo từng tên helper.

## Q4, L9 và quan hệ với wp1494 r5

Q4 **có mở rộng hành vi trả về**: lỗi lập trình trước đây thoát khỏi `chay`, nay phải trả report+rc3. R2 đã khai điều này ở bảng §9; không coi riêng việc thêm catch là âm thầm đổi mã thoát. §3 vẫn chỉ chứa lưới đánh giá. Ngoại lệ từ đánh giá/L9 phải tiếp tục tới writer; ngoại lệ phát sinh trong chặng sau đánh giá thì dừng chặng đang chạy, giữ những gì đã biết, không gửi thêm. Lỗi ghi HTTP/403 bình thường vẫn theo §9 rc3; Q4 không được biến nó thành rc1. Bản thiết kế không cho nuốt lỗi ghi, nhưng TC9/10 chưa chứng minh các điều ấy đủ mạnh (SP2-F01).

L9 đặt S1, SHA null, watermark cũ và nghĩa vụ rỗng trước khôi phục bằng chứng; cấm gọi lại evaluator/gộp/chọn SHA/transport/helper dựng bù. Đây là cấu trúc fail-closed hợp lý **trên giấy**: lượt dat giữ trong report không quyết định S tổng. Tầng sau nổ không tự cấp lại fresh và không được làm mất pha ghi. Ngoại lệ tầng 1 cho khung rỗng là mất bằng chứng có khai ở bảng §6; không giả vờ nó giữ được mọi thứ. Chưa có ứng viên để xác nhận các catch được đặt đúng và không ném lần nữa trong đường fallback; cần ca hai lỗi phân biệt, kể cả lỗi dựng report của chốt ngoài.

Quy tắc "khung chưa gộp ⇒ KDD trên đường lưới" là **luật mới** so §5, nhưng r2 đã ghi rõ phạm vi và giữ gộp đã tính. Vì vậy không còn finding r1 về âm thầm đổi ưu tiên gộp. §6 không đóng tập khóa báo cáo; thêm `luoi_an_toan`/`luoi_sau_danh_gia` tự nó không mâu thuẫn. Nhịp tim có tập khóa đóng và vẫn phải từ chối hai khóa ấy. Ngoại lệ trước E/L9 và khung đóng tay đã rõ; X6 vẫn thiếu nghĩa vụ/ngoại lệ tương ứng.

Mục tiêu 2 hiện đã đủ chặt về hành vi giữ phép con và metadata: executor chỉ còn chọn cách hiện thực, không được chọn xóa phép đã đo. Thiếu nằm ở các phép nghiệm thu TC5, không còn ở một quyền miễn refactor chủ quan.

## Bảng đo lại lời khai (L5)

Thời điểm đo ADR/hashes bằng script: `2026-12-03T03:13:57.652009Z`; suite nền xong `03:15:41.198811Z`; kiểm nguồn/cây cuối `03:33:50.385497Z`, ngày 2026-12-03 UTC. Giờ `03:09:48Z` trong SPEC là lời khai lịch sử của tác giả; việc đo lại xác nhận kết quả, không xác thực đồng hồ ở phiên soạn.

| lời khai | phép đo | kết quả |
|---|---|---|
| Định danh SPEC/HEAD | `sha256sum src/ops/specs/wp1561-r1/SPEC.md`; `git -C src rev-parse HEAD` trước khi đọc | `51afcabd66b9edf642dc036104153464f4868bbd9d2e6f2640c20cb30acadb90`; `5b01037545c83b693547ccbfb835b37b993a33b9`, khớp. |
| Kho đủ lịch sử, master base | `git rev-parse --is-shallow-repository`; `rev-parse origin/master` | `false`; `f40e2f4885c5f3425504470fcc3355bb1be33ca4`. Không fetch thêm, không tự xác nhận rằng server chưa đổi sau lần fetch người dùng cung cấp. |
| Ba dòng khai ADR đúng cú pháp/một dòng | `measure_claims.py`, khớp toàn dòng với OID40 | Mỗi ADR đúng 1 khai; không có khai ADR-0052 cạnh ADR-0055. |
| ADR-0053 hiệu lực | `git cat-file -e 8ab100793df9831505f495543a74044b91c2c9ab:<tệp ADR>`; cùng path ở `^1`; đếm OID trong `git rev-list --first-parent origin/master` | rc **0 / 128**, count **1**. |
| ADR-0055 hiệu lực | Cùng ba phép với `d2e3052d479d140b7e7b91df41ec4914fab7d544` | rc **0 / 128**, count **1**; trần lời gọi PR theo khai này là 10, khác đơn vị số review spec của Mission. |
| ADR-0060 hiệu lực | Cùng ba phép với `36d7c5dcdcbbb27176b75135125b9009f9fe0587` | rc **0 / 128**, count **1**. |
| SHA256 product tại base | Hash byte `git show f40e2f4:ops/canh_tuoi_audit.py` | `14b5bea083d239fc94fcb3dcac61d419675421eef77b639dec736e238cd5e264`. |
| SHA256 test tại base | Hash byte `git show f40e2f4:ops/canh_tuoi_audit_test.py` | `b76093710feeeffb8f2853304980d9cc5c6870cb4a945af35cae6d74ed3f48bb`. |
| Hai tệp so với `695916e` | So byte từng blob, không suy từ log commit | Cả hai `true`. |
| Đặc tả wp1494 r5 | Hash `git show a819291bb08af5e72cdd833b86544ea48d97b1fd:ops/specs/wp1494-r1/SPEC.md` | `345520e199ba7072c2bea92b876a3db1877cabce7969f82a379bb078d1dc2e4d`. Đọc §3/4/5/6/9 và bảng đột biến. |
| OOS-01 | Đọc blob `origin/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md` | Có OOS-01 P2 có điều kiện, lỗi khung rỗng 962; băm `ce0e534b00c628037fd7071ca7da945ec5ea5fe28f14075feec6b6967666d034`. Không biến điều kiện ngoại lệ thành lời khai đã tìm được payload dữ liệu thường tự gây lỗi. |
| `481/481`, `293/293` | Chạy nguyên lệnh `python3 ops/canh_tuoi_audit_test.py` trong clone tạm checkout base, `.git` thư mục, abbrev7 | **rc1, 480/481, 289/293**, tự kiểm phân hạng DAT(5), TONG DO. Mẫu số đo được; tử số đủ không tái xác nhận trong sandbox. |
| Giới hạn socket | Log nền cùng tên ca và các target | **1 ca** `n16_socket_that` lỗi PermissionError; **4 mutant** `f02_nen_han`, `f02_nen_han_bien`, `f02_nen_socket`, `f02_nen_loi` không có nền đạt. Dòng 280 ghi "bốn ca" sai đơn vị. |
| MOI không cần sửa khi tăng số ca/mutant | AST đọc đúng item registry ở hai ref; thử regex dương/âm (`oracles.json`) | Byte regex bằng nhau. 481/481+293/293 và 500/500+310/310 đều true; 499/500 hoặc 309/310 false. Registry tổng thể có diff +1/0, nhưng **item này** không đổi; không nói cả file giống nhau. |
| Vị trí lưới 960–963 | AST + đọc bốn dòng | Đúng: catch `Exception`, gọi lại `khung_cron`, dựng khung `{}`, S1 và mã `_ma_nem`. |
| `_danh_gia`, `_phan_luot` | AST trên blob base | 694–767 và 631–671. `return s1` tại 704/707/711/717/734: 4 trước E, 1 sau dựng khung. E chạy từ721. |
| X0–X6/d14/main được trích | Đọc dòng và probe | Dựng bù725–727; hoàn tất966–971; thông tin973–979; report1032–1036, return1037; serialize1054; summary1057–1058. Khớp phạm vi tổng quát r2. |
| RV5 còn sống trên base | `probe_oracles.py` tạo mutant tạm, chạy `--mot-ca n2_can_tn_chua_danh_gia` | Gốc0→mutant0 (`SONG`); phép so reviewer chính xác gốc0→mutant3, `DO:review_placeholder_exact:`. Ca bảo toàn mới trên base rc3 đúng tên `review_n2_nem_sau_hai_luot`. |
| RV4 làm mốc kích thước | `git diff --numstat dac537e 6ffb936 -- ops/canh_tuoi_audit.py ops/canh_tuoi_audit_test.py` | Product +16/−5; test +30/0. Khớp SPEC. |
| Ước lượng +100–160 và +300–420 | Cộng hai khoảng; chưa có mã | Tổng **+400–580**, có thể >450. Đây là **SUY**, không số đo; r2 ghi đúng tình trạng. |
| Ruff pin 0.15.15 | `python3 -m ruff --version`; đọc `.github/workflows/ci.yml` | Tool 0.15.15, CI ghim cùng bản tại196/1098. Chưa có delta trên H wp1561 để đo. |
| Lịch sử hai lớp trọng tâm | `measure_sources.py` đọc review mã lượt1–5 qua git | Oracle: F03 lượt1, F03 lượt2, RV3-F03, RV5-F01 = 4 finding tiền nhiệm; bằng chứng: RV4-F01 và OOS-01 =2. Review r1 thêm1 mỗi lớp; không tính các lần nhắc lại trong bảng thành finding mới. |
| Trần Mission r96 | Hash/read JSON và wp1494 r5:499 | JSON sha `2d9a60a5eda9537475d7bb0901e882fef2d97d96a2ad4a4aa0d97c76862e73a9`; 5 soạn,6 review spec,3 executor,3 review mã,2 connector,3 Ubuntu,1 rerun,1 full_m9,0 Windows CI khớp. Windows local chỉ B3; SP2-F04. |
| Write set rời N2 | Đọc SPEC N2 tại `origin/ops/wp1521-r1`, băm `6a7ff139ad6b2987ab982c9731ea43d291dbd10d6124944c08a9c5125e937efd` | N2 giao nộp registry và tệp đo tùy chọn riêng; không giao hai tệp wp1561. Xác nhận **phạm vi tệp**, không xác nhận quyết định chủ kho chạy song song mới nhất. |
| Mỗi mục tiêu chiếu một đường dẫn | `measure_sources.py`, 8 mục tiêu | 8/8: mục1–6 product,7–8 test. Không đòi sửa registry. |
| r1 có 5P2+1P3 | Đọc verdict r1 và bản trong nhánh | Khớp sáu finding SP1-F01..F06. Một review đã dùng/soạn r2 là trạng thái lúc viết, không chứng minh tổng ngân sách đã tiêu ở các phiên khác. |
| Hỏi/chờ chủ kho, ngân sách mềm | Quét Trạng thái, nguồn, quy trình, ngân sách, luật dừng, lịch sử | Các lời hỏi băm/nâng trần/M9/P3 có E2, đảo chỉ đạo E3; nguồn miễn cũ là lịch sử. Không còn mức dành trước2 làm trần. Còn câu E1 vô điều kiện ở255; SP2-F05. "Windows: chờ M3" là chờ phân loại diff, không tự là câu hỏi chủ kho. |

Đọc lại quyết định qua công cụ GitHub **chỉ đọc**, lưu [bốn comment](evidence/github-comments.json): [M8 đính chính 7196507884](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7196507884) không cho K5/P3 waiver che P2 OOS; [7198022915](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7198022915) bắt buộc gộp sửa RV5 vào packet; [7198265698](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7198265698) là dòng máy đọc trên SHA cũ; [7198320762](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7198320762) dẫn cả nội dung đầy đủ và dòng máy đọc. Không có bằng chứng rút hướng xử lý RV5 trong các comment này.

## ADR-0053 và L1–L7

R2 xử lý **đúng** tình huống ước lượng có thể vượt450: chưa có số đo thì chưa tuyên bố đạt; khi thực tế vượt thì dừng trước review mã. Không bắt xin nâng chỉ vì đầu trên khoảng ước lượng là580. Nếu thực tế vượt, phải theo dạng `nang_tran` của ADR-0053 (căn cứ, người nâng, trần cũ/mới) và đưa vào đặc tả/lease đúng quy định trước khi tiếp tục; không coi một câu "đã xin" là được nâng. Đây không phải lý do gọi E2 ngay trong lượt review chỉ đọc này.

| luật | kết quả |
|---|---|
| L1 — đơn vị số đếm | Bảng ngân sách đã có đơn vị; ca/đột biến socket sai ở SP2-F04. Phân biệt mức dành trước, số lần review và tổng lời gọi PR. |
| L2 — một đường dẫn/mục tiêu | 8/8 đạt ở mức đặc tả, hai tệp đủ cho các mục tiêu đang nêu. |
| L3 — phép đo làm đỏ | Chưa đạt cho toàn bộ bất biến: SP2-F01/03. Các TC có tên mutant không tự bảo đảm mutant phân biệt được. |
| L4 — kế thừa lịch sử | Đã chép đúng finding trọng tâm; lần tái diễn này vẫn phải cộng theo lớp. |
| L5 — đo lại | ADR/hashes/dòng mã/regex đo được; đủ tử số suite chưa đo được do socket; phạm vi Windows/đơn vị và con trỏ cần sửa. |
| L6 — thước đo chuỗi | Exact JSON thay tiền tố ởTC7/9; sáu khe cũ đã đỏ dưới phép so mới. TC10 vẫn dùng ngưỡng rộng trên exit code; RV5 cần áp sửa bắt buộc. |
| L7 — hỏi theo E, không ngân sách mềm | Sửa được mức dành trước và mã E trên các đường hỏi cũ; còn SP2-F05. Không tự biến lần review cuối đã được giao thành yêu cầu gọi thêm hay xin phép. |

Mục 4 của `soan-spec`: packet/issue/nguồn/write set/ngoài phạm vi/mục tiêu/nghiệm thu/quy trình/luật dừng/phạm vi E/lịch sử/không đo đều có nội dung. Việc đủ tên mục không thay thế việc đóng các mâu thuẫn bên trong chúng. Không có mã nên M1–M12 là nghĩa vụ về sau, không phải trạng thái đạt của packet: P2 ở đây chặn approve/merge; M2 cần sửa theo lớp; M3 phân loại trên diff thật; M5/M6/M8/M9/M12 không được suy từ review đặc tả.

## KHÔNG ĐO ĐƯỢC

- **Ứng viên wp1561:** chưa có mã, nên chưa đo L9/chốt ngoài/serialize fallback thực sự, mutant mới, Ruff delta, numstat giao nộp, write-set diff, SHA H, M1–M12 hay CI trên H. Phản chứng JSON chỉ bác độ mạnh/nhất quán của hợp đồng nghiệm thu.
- **Toàn bộ tử số 481/481 và293/293:** một ca socket thật bị sandbox chặn; bốn mutant phụ thuộc không có nền đạt. Không bỏ ca ấy để báo xanh, không cấp tín dụng GIẾT, không xin vượt sandbox.
- **Registry đầy đủ:** không chạy `ci_dang_ky_test.py` vì selftest của nó có tạo commit trong repo tạm (ví dụ2459,4019–4020), trái yêu cầu không commit của lượt này. Đã đọc/so item MOI và chạy dương/âm trực tiếp; không nhận đó là chứng nhận cả registry.
- **Thiết bị stdout, lỗi hệ điều hành/tài nguyên cực hạn, GitHub thật:** không chứng minh tiến trình luôn in được khi chính stdout hỏng; không tiêm lỗi vào workflow schedule thật, không gọi ghi hay dispatch. Các probe ghi chỉ là transport/server giả trong bộ test.
- **Mọi vị trí W và lỗi kép mới:** đã đo trước W2, sau POST, lắp report và trước return, nhưng chưa tiêm từng lệnh writer hay dựng lại chốt ngoài chưa tồn tại. Hợp đồng phải được hiện thực/kiểm bằng ma trận đầy đủ tại H; không suy "mọi đường đã chạy" từ vài probe đại diện.
- **Windows và quyền cấp lượt mới:** chưa có diff H để phân loại M3; r96 không cấp local cho B2/wp1561. Nếu cần Windows, phải có lượt được cấp hoặc miễn đúng H, không suy quyền từ M3. Không tự mở checkpoint ngay lúc chưa có điều kiện.
- **Authority mới nhất chạy song song N2 và sổ chi liên phiên:** xác nhận write set rời nhau và nội dung Mission r128 đã lưu, nhưng chưa có nguồn quyết định mới trong dữ liệu đọc xác minh toàn bộ lời kể của điều phối. Không lấy số lịch sử làm phần ngân sách còn lại đã được đo. Điều này không cản review chỉ đọc đã được người dùng giao rõ.
- **Giờ đo lịch sử/tên model:** không tái tạo được clock lúc tác giả đo hay model/effort phục vụ từ metadata độc lập. Ghi giờ phép đo của reviewer và giữ đúng giới hạn này.

## Lệnh và hồ sơ tái lập

Từ thư mục chứa `src/`, dựng clone ngoài `src/` bằng script kèm theo; nó chỉ clone local, checkout base và đặt cấu hình trong clone, không fetch/commit/push:

```bash
python3 -B out/evidence/prepare_base.py
python3 -B out/evidence/measure_claims.py
python3 -B out/evidence/measure_sources.py
python3 -B out/evidence/probe_paths.py
python3 -B out/evidence/probe_oracles.py
python3 -B out/evidence/probe_r2.py
python3 -B out/evidence/probe_more_paths.py
```

Đặt cwd thành đúng thư mục `base` mà `prepare_base.py` vừa in, rồi chạy:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 ops/canh_tuoi_audit_test.py
```

Cả sáu script đo/probe đã chạy rc0. Suite nền rc1 với log nguyên trạng:

```text
[HONG:n16_socket_that:PermissionError: [Errno 1] Operation not permitted]
CA: 480/481 dat
DOT BIEN: 289/293 bi giet dung ly do
TU KIEM PHAN HANG: DAT (5 dot bien)
TONG: DO
```

Hồ sơ: [claims](evidence/claims.json), [sources](evidence/sources.json), [paths](evidence/paths.json), [oracle lượt1 chạy lại](evidence/oracles.json), [probe r2](evidence/r2.json), [đường bổ sung](evidence/more-paths.json), [log suite](evidence/baseline-tests.log), [rc/cwd suite](evidence/baseline-result.json), [spec gốc](evidence/wp1494-r5-SPEC.md), [review OOS](evidence/wp1494-luot5.md). Các `.log` cùng tên lưu stdout của từng script.

Kiểm cây cuối trong [final-source-check.json](evidence/final-source-check.json): HEAD/tree/SPEC hash đúng neo; `git status --porcelain` rỗng. So 19.147 tệp ngoài `.git` với snapshot **giữa phiên** lúc 03:16:35: 0 đổi, 0 thêm, 0 xóa. Snapshot ấy không được mô tả thành ảnh trước mọi thao tác; trạng thái sạch và băm đầu phiên là phép đo riêng. Biên nhận dọn clone tạm lưu tại `evidence/cleanup.json`; giữ `out/` và dữ liệu người dùng cung cấp.
