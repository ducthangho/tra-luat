Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 2 của packet wp2196 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = d4501ffacccd4ae5052bef24809897b7ac45cdb9 (nhánh ops/wp2196-spec-r1), base
  6504f7156defc7ff10f3270a222bd521b6aab081 (= refs/remotes/origin/master của bản sao này). Nhánh CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2196.md, revision 2, sha256 b7ba9ae4c004a3c2e63738d2c8d44b57289681cb924db2b27d50497099d7cf2c. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2196/do/ (bảng ở mục 9).
- Lượt trước: review lượt 1 trên r1 (commit a94ae9d, sha256 0885c166…57ff), báo cáo ops/specs/wp2196/review/dac_ta-1-codex-stdout.md,
  verdict ops/specs/wp2196/review/verdict_lop/dac_ta-1.json (commit ccc2337). Mục sổ xet_lai_cach_lam lượt 1 ở #2196 comment
  8240348237 (tóm tắt trong mục 7 của đặc tả). Đối chiếu bằng `git diff a94ae9d HEAD -- ops/specs/wp2196.md ops/specs/wp2196/do`.
- wp2196 là kế nhiệm của wp2191 (dừng cứng, ADR-0069 Q4). Hồ sơ wp2191 ở refs/remotes/origin/ops/wp2191-spec-r1 (f180b70), wp2182 ở
  refs/remotes/origin/ops/wp2182-spec-r1. Năm lớp mở ở lượt 1 đang ở lần thứ ba sau kế thừa; lớp nào còn finding ở lượt này lên lần 4.
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184, và lựa chọn "Tách hẹp chỉ luật K2" ngày 31-12): E5; K2
  theo luật base B; `merge -s ours` gộp nhánh rẽ TRƯỚC B được cho qua; không dựng bộ chạy, helper trạng thái hay bộ kiểm riêng, đo bằng
  đường có sẵn của kho; lỗ insteadOf tách sang #2197. Đừng báo các quyết định ấy là finding. Đặc tả không có lời miễn nào; đừng đòi đo
  Windows hay full mutant audit trong review đặc tả.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §12, §20 và docs/adr/0060*, 0063*, 0068*, 0069*, 0072*, 0053*, 0055*, cùng
   .claude/skills/soan-spec/SKILL.md.
2. Đọc mã trên base: `_kiem_phien_ban_wf`, `_git_do`, `_1174_git_env`, `_khop_pr_run`, `_dk`, phần K2 của kiem-merge trong
   .claude/dev/packet_loop.py; `_c1106`, `_k2g_chay`, `_rev_list_loi`, `chay_suite`, `_legacy_main`, `_phan_loai_giet`, `_co_sap_do`,
   bảng MUTANTS k2g2156 trong .claude/dev/packet_loop_test.py; `chay` trong .claude/dev/packet_loop_test_manh.py.
3. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp từng finding F03, F05, F06, F07, F11 của lượt 1 vào đúng một trong bốn nhãn, mỗi cái kèm bằng chứng
   bạn tự đo (ưu tiên chạy lại chính phản chứng của lượt 1 trên thiết kế r2).
4. Kiểm M1, trình bọc `_k2g96_chay`, fixture, thay và đổi mỏ neo đột biến, bảng A1–A18, R1–R3, sáu điều kiện của lượt tập trung (mục 5) và
   ba tệp kỳ vọng: mỗi tiêu chí làm được ĐỎ bằng đột biến nêu kèm không; còn đường xanh giả nào qua sáu điều kiện không; tệp kỳ vọng có
   khớp bảng A và log nền không.
5. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) do/tt_manh.py k2g2156_ trên clone sạch của base, đối chiếu do/tt_manh_nen.log và ba lệnh
   diff của mục 5 (trên nền phải ra đúng số dòng khác đặc tả khai); (b) do/k2_canh.py và ít nhất hai phản chứng mới cho M1;
   (c) mô phỏng M1 cùng `_k2g96_chay` trên mã base (bản sao tạm) với vài ca bảng A qua lượt tập trung, kèm ít nhất hai phản chứng của
   chính bạn cho sáu điều kiện. Thiếu công cụ hay quyền thì ghi not_measured.
6. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng để
   lại /tmp/.git.
7. Ghi bản ghi verdict_lop.v1 (packet_id wp2196, loai dac_ta, luot 2, doi_tuong = sha256 đặc tả r2) ra /tmp/wp2196-d2/dac_ta-2.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2196-d2/dac_ta-2.json`.

Đầu ra (stdout): ĐỐI CHIẾU LƯỢT TRƯỚC; FINDINGS (mã, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); BẢNG LỚP (kèm số lần,
tính kế thừa); TỶ LỆ HỘI TỤ theo ADR-0069; TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải
đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
