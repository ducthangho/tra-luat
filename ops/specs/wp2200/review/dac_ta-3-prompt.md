Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 3 của packet wp2200 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = aa512a2db03d3de8ff37a90c675847adcb202d29 (nhánh ops/wp2200-spec-r1), trên base
  f99f9a6e69b9ecd56f935a75f0cb0c349a645b57 (= refs/remotes/origin/master của bản sao này). Nhánh CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2200.md, revision 3, sha256 c4db98159b8edc24b0309119541a3c0f872b2b2a54d4e302c249dd5f0e2dee13. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2200/do/ (bảng ở mục 9).
- wp2200 là kế nhiệm HẸP của wp2196, packet đã DỪNG CỨNG theo ADR-0069 Q4 sau ba lượt review đặc tả. Hồ sơ wp2196 ở ref
  refs/remotes/origin/ops/wp2196-spec-r1 (7c6b1b3): ops/specs/wp2196.md (r3) và ops/specs/wp2196/review/ (ba báo cáo, ba verdict_lop).
  Hồ sơ wp2191, wp2182 ở refs/remotes/origin/ops/wp2191-spec-r1, refs/remotes/origin/ops/wp2182-spec-r1. Mục 7 khai lớp kế thừa theo
  ADR-0069 Q3; kiểm lại số lần bằng cách tự đếm trên các verdict_lop.
- Lượt trước: review lượt 2 trên r2 (commit 91b2a29, sha256 747a81d3…a77a), báo cáo ops/specs/wp2200/review/dac_ta-2-codex-stdout.md,
  verdict ops/specs/wp2200/review/verdict_lop/dac_ta-2.json (commit ffffdbe); lượt 1 ở dac_ta-1-*. Mục sổ xet_lai_cach_lam lượt 2 ở #2200
  comment 8242380117. Đối chiếu bằng `git diff 91b2a29 HEAD -- ops/specs/wp2200.md ops/specs/wp2200/do`. Đây là lượt CUỐI theo ADR-0069:
  ba lớp neo-va-ngu-nghia-dot-bien, moc-do-va-bo-dem, phan-chung-kiem-tra-chung đang ở lần 4. Báo đúng những gì bạn đo được, không nới và
  không siết vì lý do ngân sách. Trong mục ĐỐI CHIẾU LƯỢT TRƯỚC, xếp từng finding F21, F22, F23, F24 vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo (chạy lại chính phản chứng của lượt 2 trên r3).
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184; lựa chọn "Open narrow K2 successor" ngày 31-12): E5; K2
  theo luật base B (M1 giữ nguyên từ wp2196 r3, review lượt 3 của wp2196 đo đúng); `merge -s ours` gộp nhánh rẽ TRƯỚC B được cho qua;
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
   .claude/dev/packet_loop_test.py; `chay` trong .claude/dev/packet_loop_test_manh.py. Kiểm: M1; mỗi ca A1–A17 với tham số `_k2g_chay`
   và điều kiện dựng ở mục 4 có làm đúng kết luận trên M1 và đổi màu dưới đột biến kèm theo không; ba tệp kỳ vọng và sáu điều kiện
   mục 5 có khớp nhau, khớp R1, khớp số đếm khai không.
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) do/tt_manh.py k2g2156_ trên clone sạch của base và ba lệnh diff của mục 5 trên log
   ấy (đối chiếu số dòng lệch khai ở mục 5); (b) do/dung_ky_vong.py, đối chiếu do/dung_ky_vong.log và ba tệp kỳ vọng; (c) mô phỏng M1 trên mã base (bản sao tạm) cùng một số ca bảng A dựng bằng `_k2g_chay`,
   kiểm rc và chuỗi `phai2`, và đột biến kèm theo đổi màu. Thiếu công cụ hay quyền thì ghi not_measured.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2200, loai dac_ta, luot 3, doi_tuong = sha256 đặc tả r3) ra /tmp/wp2200-d3/dac_ta-3.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2200-d3/dac_ta-3.json --truoc ops/specs/wp2200/review/verdict_lop/dac_ta-2.json`.

Đầu ra (stdout): ĐỐI CHIẾU LƯỢT TRƯỚC; FINDINGS (mã, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); BẢNG LỚP (kèm số lần, tính kế thừa);
TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
