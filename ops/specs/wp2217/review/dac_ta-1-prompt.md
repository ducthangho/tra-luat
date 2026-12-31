Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 1 của packet wp2217 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = b89a68bc1459fa84c7a8c371bda66c7a6be5d546 (nhánh ops/wp2217-spec-r1), trên base
  f99f9a6e69b9ecd56f935a75f0cb0c349a645b57; origin/master hiện là f2745ad (f99f9a6 là tổ tiên). Nhánh CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2217.md, revision 1, sha256 3b3ba9f33e978ed6737486c12cedbf4a65ad19991d54ac3a7fca6fa11dfe6071. Thứ định danh tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi
  đọc. Hiện vật đo ở ops/specs/wp2217/do/ (bảng ở mục 9).
- wp2217 là kế nhiệm của wp2211, packet đã DỪNG CỨNG theo ADR-0069 Q4 mục 3 và 4 sau ba lượt review đặc tả. Hồ sơ wp2211 ở ref
  refs/remotes/origin/ops/wp2211-spec-r1 (25ccf2d): ops/specs/wp2211.md (r3) và ops/specs/wp2211/review/ (ba báo cáo, ba verdict_lop).
  wp2217 r1 lấy wp2211 r3 làm nền, GIỮ tiền tố ca k2g2210_, và CHỈ đổi R3 theo lựa chọn của chủ kho "Thu hẹp bằng chứng R3"
  (31-12-2026): bỏ R3 (iv) và kiem_r3_log.py; khoảng hở F45 (ca K2 bị bỏ qua, thiếu hay đổi tên trong sổ ca của lượt CI) chuyển vào
  mục 8 và nợ Issue #2201 (comment bổ sung đã đăng). Đừng báo khoảng hở đã khai ấy là finding; vẫn báo nếu đặc tả khai sai về nó,
  hay nếu lượt tập trung tại máy (mục 5 (a), (d)) không đo được điều mục 5 nói. Dùng
  `git diff refs/remotes/origin/ops/wp2211-spec-r1:ops/specs/wp2211.md HEAD:ops/specs/wp2217.md` và
  `git diff --name-status refs/remotes/origin/ops/wp2211-spec-r1:ops/specs/wp2211/do HEAD:ops/specs/wp2217/do` để thấy phần đổi. Phần còn
  lại đã qua review của wp2206, wp2210, wp2211 nhưng vẫn thuộc đối tượng review. Trong mục ĐỐI CHIẾU, xếp F45, F39 lượt 3 của wp2211 vào
  CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT (với F45: khoảng hở đã chuyển vào chua_do_duoc theo quyết định chủ kho), kèm bằng chứng
  tự đo. Hồ sơ các packet trước ở refs/remotes/origin/ops/<packet>-spec-r1. Mục 7 khai lớp kế thừa theo ADR-0069 Q3; tự đếm lại.
- Lượt này là lời gọi Codex thứ nhất của wp2217.
- QUYẾT ĐỊNH CHỦ KHO từ wp2206 r3 ("Soạn r3 thu hẹp", 31-12-2026): K2 KHÔNG bảo đảm trước kênh cấu hình Git (mọi khoá qua GIT_CONFIG_*,
  GIT_CONFIG_PARAMETERS, tệp cấu hình hệ thống/toàn cục/của kho, gồm remote.*.uploadpack, url.*, protocol.*); kênh ấy đi nguyên vẹn qua
  M1 và thuộc nợ Issue #2197 (mục 2 "Ranh giới bảo đảm", mục 3, mục 8). Đừng báo một phản chứng CHỈ dùng kênh cấu hình là finding. Vẫn
  báo finding khi: một biến môi trường GIT_* ngoài danh sách cho phép, hay một nguồn đồ thị cục bộ, đổi được kết luận K2; đặc tả khai
  ranh giới ấy không nhất quán; một ca hay đột biến không làm được điều đặc tả nói. Ranh giới ấy giữ nguyên ở wp2217.
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184; lựa chọn "Open narrow K2 successor" rồi "Open clean-env successor" ngày 31-12):
  E5; K2 theo luật base B (luật P∩Q đo đúng ở mọi review từ wp2196); môi trường Git dựng sẵn thay cho danh sách từ chối; `merge -s ours` gộp nhánh rẽ TRƯỚC B được cho qua;
  ca test theo khuôn `k2g2156_` có sẵn (`_k2g_chay`) và bộ chấm hiện hành, KHÔNG dựng trình bọc, phép đo đặc trưng fixture hay trình
  chạy lỗi Git mới. Các lỗ của giàn test (F05, F06, F07 lượt 3 của wp2196: ID ca gắn với hàm dựng, ca riêng cho chốt lỗi Git, tách
  luồng trong `_k2g_chay`, lỗi của phép đo bị chấm là giết, dòng tóm tắt `CHƯA ĐỦ`) đã tách thành nợ Issue #2201 và khai ở mục 3, mục 8.
  Đừng báo các quyết định ấy hay các lỗ đã khai ấy là finding. Báo finding khi: M1 sai; một lỗ giàn test KHÔNG nằm trong danh sách
  đã khai; đặc tả khai sai về chính nó (số đếm, tệp kỳ vọng, tham chiếu); một ca hay đột biến trong bảng mục 5 không làm được điều đặc
  tả nói với khuôn hiện có. Đặc tả không có lời miễn nào; đừng đòi đo Windows hay full mutant audit trong review đặc tả.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §12, §20 và docs/adr/0060*, 0063*, 0068*, 0069*, 0072*, 0053*, 0055*, cùng
   .claude/skills/soan-spec/SKILL.md.
2. Đọc mã trên base: `_kiem_phien_ban_wf`, `_git_do`, `_1174_git_env`, `_khop_pr_run`, phần K2 của kiem-merge trong
   .claude/dev/packet_loop.py; `_c1106`, `_k2g_chay`, các ca `_k2g_a3_*`, bảng CASES/MUTANTS k2g2156, `_legacy_main` trong
   .claude/dev/packet_loop_test.py; `chay` trong .claude/dev/packet_loop_test_manh.py. Kiểm: M1; mỗi ca A1–A20 với tham số `_k2g_chay`
   và điều kiện dựng ở mục 4 có làm đúng kết luận trên M1 và đổi màu dưới đột biến kèm theo không; ba tệp kỳ vọng và sáu điều kiện
   mục 5 có khớp nhau, khớp R1, khớp số đếm khai không.
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) do/tt_manh.py k2g2156_ trên clone sạch của base và ba lệnh diff của mục 5 trên log
   ấy (đối chiếu số dòng lệch khai ở mục 5); (b) mô phỏng M1 trên mã base (bản sao tạm) cùng một số ca bảng A dựng bằng `_k2g_chay`,
   kiểm rc và chuỗi `phai2`, và đột biến kèm theo đổi màu; (c) do/moi_truong_sach.sh và ít nhất hai phản chứng của chính
   bạn cho môi trường dựng sẵn (một biến `GIT_*` hay cấu hình Git làm K2 đọc đồ thị sai mà môi trường ấy không chặn; một vế của bảng vế mà
   đột biến của nó không bị ca nào bắt). Thiếu công cụ hay quyền thì ghi not_measured.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2217, loai dac_ta, luot 1, doi_tuong = sha256 đặc tả r1) ra /tmp/wp2217-d1/dac_ta-1.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2217-d1/dac_ta-1.json`.

Đầu ra (stdout): ĐỐI CHIẾU LƯỢT TRƯỚC; FINDINGS (mã, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); BẢNG LỚP (kèm số lần, tính kế thừa);
TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
