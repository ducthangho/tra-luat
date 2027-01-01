Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 3 của packet wp2243 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = ad0dd9e17e716bc53e858a12ad7da7f672d043d7 (nhánh ops/wp2243-spec-r1). Base đã review
  a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43; origin/master lúc soạn là b890a24b26be7a3602904ea2f1eb4107c1aed50e (có trong clone). Nhánh
  CHƯA được đẩy lên GitHub; cha của nó là a628956 (nhánh cục bộ ops/wp2232-spec-r1, chứa toàn bộ hồ sơ wp2232), rồi 545aa18 (nhánh
  ops/wp2217-spec-r1, đã đẩy).
- Tệp đặc tả: ops/specs/wp2243.md, revision 3, sha256 8205bb5e70e2aa0739d44ea390dc2fb72f7fa3e7279f6435f7918c12dc0377a6. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2243/do/ (bảng ở mục 9).
- wp2243 là kế nhiệm của wp2232 (ops/specs/wp2232.md, r3, sha256 2b82542f6c7efc7a54238469cecc12bb2ae5354354e823d7494c5d4ec3b48105).
  wp2232 dừng cứng sau review đặc tả lượt 3 vì lớp doi-chung-va-do-phu-r1 lên lần 5: ba lượt review (hồ sơ ops/specs/wp2232/review/ ở
  a628956) bác phép đo trước lease của r1, r2, r3; F48 (moc-do-va-bo-dem) đã vá thật ở lượt 3. Chủ kho chọn "Mở kế nhiệm wp2232, bỏ phép
  đo trước lease". wp2243 r1 khai: giữ nguyên wp2232 r3 trừ phép đo trước lease, thay bằng "Bước 0 của thi công" (chỉ dừng sớm, không phải
  bằng chứng tương đương base) và lời khai rằng bảo đảm đứng trên tiêu chí mục 5 đo trên H. Dùng
  `git diff --no-index <(git show HEAD:ops/specs/wp2232.md) <(git show HEAD:ops/specs/wp2243.md)` và
  `git diff --name-status a628956:ops/specs/wp2232/do HEAD:ops/specs/wp2243/do` để thấy phần đổi.
  Kiểm trọng tâm: (i) lời khai "lệch base hoặc làm đỏ bước 0 hay một tiêu chí, hoặc không đổi đầu ra của tiêu chí nào" có đúng không, và
  đặc tả có còn chỗ nào hứa con số đúng trên base lease không; (ii) bảng bảy thay đổi base ở đầu tệp: từng dòng xếp đúng chỗ dừng không,
  nguồn có đúng không (đối chiếu dac_ta-{1,2,3}-codex-stdout.md của wp2232); (iii) khối bước 0 chạy đúng như văn bản không (chạy lại,
  gồm chiều đỏ của do/buoc0_b890a24.log và phản chứng của chính bạn); (iv) luật dừng mới ở mục 6 có nhất quán với mục 4, 5 không.
  Cố gắng dựng một thay đổi base làm một tiêu chí ở mục 5 XANH GIẢ trên H (đạt mà M1 sai, hay đạt mà một ca không đo điều đặc tả nói);
  đó là phản chứng có giá trị nhất cho cách làm mới. Phần giữ nguyên của wp2232 r3 vẫn thuộc đối tượng review, nhưng finding trên phần ấy
  phải nói vì sao cách làm mới làm nó sai, hoặc vì sao ba lượt review của wp2232 đã bỏ sót (kèm bằng chứng tự đo).
- Lượt trước: review lượt 2 trên r2 (fc46e23); báo cáo và verdict ở ops/specs/wp2243/review/ (commit d723789, cùng nhánh; lượt 1
  cũng ở đó). Dùng `git diff fc46e23 HEAD` để thấy phần r3 đổi. Bắt buộc mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp F49 (P2), F52 (P2), cùng lớp
  doi-chung-va-do-phu-r1, F51 (P3, moc-do-va-bo-dem) và F50 (đã vá thật ở lượt 2, muc-tieu-va-pham-vi) vào CHƯA VÁ, VÁ HỜ, VÁ SINH
  LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. r3 vá theo đề xuất của chính lượt 2: A8 thêm lượt (ii) có H với tổ tiên qua cha thứ hai
  và đột biến k2g2210_q_cha_thu_nhat; thêm điều kiện (i) chạy từng ca k2g2210_ trong tiến trình riêng dưới môi trường (g); ba tệp kỳ
  vọng dựng lại (68 đột biến); câu đầu tệp trỏ bảng nguồn mục 9. Kiểm: hai phản chứng của lượt 2 nay có đỏ đúng chỗ đặc tả nói không
  (dựng lại trên H mô phỏng); mọi con số đổi theo đột biến mới (67 → 68, 32 → 33, 31 → 32, 87 → 89, 34 → 35) đã đổi ở MỌI chỗ; (i)
  chạy đúng như văn bản và có đỏ khi cần; lượt (ii) của A8 có dựng được bằng khuôn `_k2g_chay` hiện có không. Tiếp tục tìm phản chứng
  trong phần mục 4 sửa mà chín điều kiện xanh giả. Phản chứng chỉ dựa vào thay đổi base ngoài mục 4 không phải finding trừ khi đặc tả
  khai sai về nó. Mục sổ xet_lai_cach_lam lượt 2: Issue #2243 comment 8272564978 (bản chiếu 8272564727); kiểm theo ADR-0069 Q6.
- Lượt này là lời gọi Codex thứ ba của wp2243, lời gọi đầu tiên trên r3, revision cuối được review theo ADR-0069 Q2. Hai lớp đang ở lần
  4: lần 5 là dừng cứng; hội tụ lượt 2 → 3 dưới 50% cũng là dừng cứng (lượt 1 → 2 là 1/3). Quét kỹ cả hai lớp trước khi báo.
- QUYẾT ĐỊNH CHỦ KHO từ wp2206 r3 ("Soạn r3 thu hẹp", 31-12-2026): K2 KHÔNG bảo đảm trước kênh cấu hình Git (mọi khoá qua GIT_CONFIG_*,
  GIT_CONFIG_PARAMETERS, tệp cấu hình hệ thống/toàn cục/của kho, gồm remote.*.uploadpack, url.*, protocol.*); kênh ấy đi nguyên vẹn qua
  M1 và thuộc nợ Issue #2197. Đừng báo một phản chứng CHỈ dùng kênh cấu hình là finding. Vẫn báo finding khi: một biến môi trường
  GIT_* ngoài danh sách cho phép, hay một nguồn đồ thị cục bộ, đổi được kết luận K2; đặc tả khai ranh giới ấy không nhất quán; một ca
  hay đột biến không làm được điều đặc tả nói.
- Quyết định chủ kho "Thu hẹp bằng chứng R3" (wp2217): R3 chỉ đọc ba tín hiệu gate; khoảng hở F45 lượt 1–3 của wp2211 ở mục 8 điểm 7
  và nợ #2201. Đừng báo khoảng hở đã khai ấy là finding, vẫn báo nếu đặc tả khai sai về nó.
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184): E5; K2 theo luật base B; môi trường Git dựng sẵn thay cho
  danh sách từ chối; `merge -s ours` gộp nhánh rẽ TRƯỚC B được cho qua; ca test theo khuôn `k2g2156_` có sẵn (`_k2g_chay`) và bộ chấm
  hiện hành, KHÔNG dựng trình bọc, phép đo đặc trưng fixture hay trình chạy lỗi Git mới. Các lỗ của giàn test đã tách thành nợ Issue
  #2201 và khai ở mục 3, mục 8. Đừng báo các quyết định ấy hay các lỗ đã khai ấy là finding. Báo finding khi: M1 sai; một lỗ giàn
  test KHÔNG nằm trong danh sách đã khai; đặc tả khai sai về chính nó (số đếm, tệp kỳ vọng, tham chiếu, giờ đo, base của log); một ca
  hay đột biến trong bảng mục 5 không làm được điều đặc tả nói với khuôn hiện có. Đặc tả không có lời miễn nào; đừng đòi đo Windows
  hay full mutant audit trong review đặc tả.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §4, §8, §8.3, §12, §20 và docs/adr/0060*, 0063*, 0067*, 0068*, 0069*, 0072*, 0053*, 0055*, cùng
   .claude/skills/soan-spec/SKILL.md.
2. Đọc mã trên base a1d97f0 (giống b890a24 trên ba tệp mã): `_kiem_phien_ban_wf`, `_git_do`, `_1174_git_env`, phần K2 của kiem-merge
   trong .claude/dev/packet_loop.py; `_c1106`, `_k2g_chay`, `_k2g_copy_run`, các ca `_k2g_a*`, bảng CASES/MUTANTS k2g2156,
   `chay_suite`, `_proto_co_khoa` trong .claude/dev/packet_loop_test.py; `chay` trong .claude/dev/packet_loop_test_manh.py.
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) khối bước 0 nguyên văn trên clone sạch của b890a24 và trên ít nhất hai phản chứng của
   bạn; (b) mô phỏng M1 trên mã base (bản sao tạm) đủ để kiểm A1–A20, chín điều kiện mục 5 và R1, như các lượt review trước đã làm;
   (c) ít nhất một phản chứng cho trọng tâm (i) ở trên, đo tới tiêu chí mục 5 trên H mô phỏng. Thiếu công cụ hay quyền thì ghi not_measured.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2243, loai dac_ta, luot 3, doi_tuong = sha256 đặc tả r3) ra /tmp/wp2243-d3/dac_ta-3.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2243-d3/dac_ta-3.json --truoc ops/specs/wp2243/review/verdict_lop/dac_ta-2.json`.

Đầu ra (stdout): ĐỐI CHIẾU LƯỢT TRƯỚC; FINDINGS (finding cũ giữ mã, mới từ F53, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); BẢNG LỚP (kèm số lần, tính kế thừa);
TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
