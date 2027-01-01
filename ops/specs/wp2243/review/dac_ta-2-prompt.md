Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 2 của packet wp2243 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = fc46e23205915160846090254f68349aa9c909ae (nhánh ops/wp2243-spec-r1). Base đã review
  a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43; origin/master lúc soạn là b890a24b26be7a3602904ea2f1eb4107c1aed50e (có trong clone). Nhánh
  CHƯA được đẩy lên GitHub; cha của nó là a628956 (nhánh cục bộ ops/wp2232-spec-r1, chứa toàn bộ hồ sơ wp2232), rồi 545aa18 (nhánh
  ops/wp2217-spec-r1, đã đẩy).
- Tệp đặc tả: ops/specs/wp2243.md, revision 2, sha256 04dc2ffeaa70eda0e6a3b3f9fcae5cda999881417427d4c1348790f9227e9de1. Thứ định danh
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
- Lượt trước: review lượt 1 trên r1 (910e6c0); báo cáo và verdict ở ops/specs/wp2243/review/ (commit 2a28acd, cùng nhánh). Dùng
  `git diff 910e6c0 HEAD` để thấy phần r2 đổi. Bắt buộc mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp F49 (P2, doi-chung-va-do-phu-r1), F50 (P2,
  muc-tieu-va-pham-vi), F51 (P3, moc-do-va-bo-dem) vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. r2 đổi cách
  làm theo đề xuất của chính F49: không còn khai rằng mục 5 bắt được mọi lệch base; bảo đảm thu về đúng phần mục 4 sửa, thay đổi base
  ngoài mục 4 (kể cả trong hai tệp write set) nằm ngoài bảo đảm và thuộc review của packet đã làm ra nó; bước 0 đưa danh sách toàn kho
  cho review mã (mục 8 điểm 8). Kiểm: lời khai thu hẹp ấy có nhất quán ở MỌI chỗ của đặc tả không (đầu tệp, mục 4, 5, 6, 8, bảng mục 7),
  có chỗ nào còn hứa rộng hơn; ranh giới "phần mục 4 sửa" có đủ rõ để review mã áp không; và một phản chứng thuộc CHÍNH phần mục 4 sửa
  (M1, ca, đột biến) mà tiêu chí mục 5 xanh giả thì vẫn là finding. Phản chứng chỉ dựa vào thay đổi base ngoài mục 4 thì không còn là
  finding trừ khi đặc tả khai sai về nó. Mục sổ xet_lai_cach_lam của lượt 1: Issue #2243 comment 8272200372 (bản chiếu 8272197118);
  kiểm theo ADR-0069 Q6.
- Lượt này là lời gọi Codex thứ hai của wp2243, lời gọi đầu tiên trên r2. Ba lớp đang ở lần 3. Mục 7 khai lớp kế thừa từ wp2232 và số đếm; tự đếm lại từ
  ops/specs/wp2232/review/verdict_lop/dac_ta-{1,2,3}.json và bảng mục 7 của wp2232 r3. Mục sổ của wp2232 ở Issue #2232 (8261532139,
  8262074572, sổ dừng 8262438689).
- Lease: .claude/dev/packet_loop_test.py đang bị lease wp2195-r3-g1-google_antigravity giữ (nhánh origin ops/wp2195-r3-g1-lease); đặc
  tả khai lease chỉ cấp khi lease ấy nhả và không có phép đo nào là điều kiện cấp. Kiểm lời khai ấy, đừng đòi packet này cấp lease.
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
   bạn; (b) mô phỏng M1 trên mã base (bản sao tạm) đủ để kiểm A1–A20, tám điều kiện mục 5 và R1, như ba lượt review của wp2232 đã làm;
   (c) ít nhất một phản chứng cho trọng tâm (i) ở trên, đo tới tiêu chí mục 5 trên H mô phỏng. Thiếu công cụ hay quyền thì ghi not_measured.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2243, loai dac_ta, luot 2, doi_tuong = sha256 đặc tả r2) ra /tmp/wp2243-d2/dac_ta-2.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2243-d2/dac_ta-2.json --truoc ops/specs/wp2243/review/verdict_lop/dac_ta-1.json`.

Đầu ra (stdout): ĐỐI CHIẾU LƯỢT TRƯỚC; FINDINGS (finding cũ giữ mã, mới từ F52, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); BẢNG LỚP (kèm số lần, tính kế thừa);
TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
