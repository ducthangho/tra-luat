Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 1 của packet wp2191 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = d46d8f1d7ece1badd24b7521072e35a8b72db71d (nhánh ops/wp2191-spec-r1), ba commit
  trên base 60404e6a4815962d81a3a197362996f137bd251d (= refs/remotes/origin/master của bản sao này). Nhánh CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2191.md, revision 1, sha256 84bd7b3d96e9289da3ba3b6440701ccca0b9d2c84d8595c0e0a2080125fc24d6. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2191/do/ (bảng ở mục 9 của đặc tả).
- wp2191 là packet kế nhiệm của wp2182 (dừng cứng ADR-0069 Q4 mục 4, tách theo Q3 mục 2). Hồ sơ wp2182, gồm ba lượt review đặc tả
  (ops/specs/wp2182/review/dac_ta-{1,2,3}-codex-stdout.md, verdict_lop/dac_ta-{1,2,3}.json) và đặc tả r3, nằm ở ref
  refs/remotes/origin/ops/wp2182-spec-r1 của bản sao này. Đây là lượt 1 của wp2191, nên `doi_chieu` của verdict rỗng; nhưng hãy kiểm
  xem các finding của wp2182 lượt 3 thuộc phần K2 (F03, F05, F09, F11; và lớp kế thừa ở mục 7) đã được xử lý thật chưa, và dùng
  đúng class_slug kế thừa khi một vấn đề thuộc các lớp ấy.
- Quyết định chủ kho, ghi hộ ở #2182 issuecomment-8229013857 và issuecomment-8229892184: làm theo E5; K2 theo luật base B; `merge -s ours`
  gộp nhánh rẽ TRƯỚC B được cho qua. Chủ kho chọn review đặc tả ngay trên nền 60404e6 dù lease wp2188 (ref
  refs/remotes/origin/ops/wp2188-r3-g1-lease) đang giữ .claude/dev/packet_loop_test.py; đừng báo chính quyết định ấy là finding, nhưng
  kiểm xem đặc tả xử lý đúng việc base có thể đổi trước khi cấp lease (đo lại, ra revision mới).
- Đặc tả không có lời miễn nào. Đừng tự đòi đo Windows hay full mutant audit trong review đặc tả.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.1, §3.2, §5, §8, §8.3, §10.2.3, §12, §20 và docs/adr/0060*, 0063*, 0067*, 0068*, 0069*, 0072*,
   0073*, 0053*, 0055*, cùng .claude/skills/soan-spec/SKILL.md (luật L1–L7 của đặc tả).
2. Đọc mã liên quan trên base: `_kiem_phien_ban_wf`, `_khop_pr_run`, phần K2 của kiem-merge trong .claude/dev/packet_loop.py; nhóm ca
   `k2g2156_*`, `_c1106`, `_k2g_chay`, `_rev_list_loi`, `chay_suite`, `_legacy_main`, `_phan_loai_giet` và bảng MUTANTS liên quan trong
   .claude/dev/packet_loop_test.py. Kiểm: M1 có giữ đúng bất biến ở mục 2 không, có lỗ nào ngoài hai mục đã khai ở mục 8; mỗi tiêu chí
   A1–A13, R1, R2, N4 làm được ĐỎ bằng đột biến nêu kèm không, đột biến có phân biệt được không; chuỗi đầu ra mà tiêu chí đòi có đúng
   như mã in; fixture có dựng được bằng helper có sẵn không; M2 có đóng lớp tín dụng giả không; bộ chạy tap_trung.py (docstring là hợp
   đồng) có còn đường báo xanh giả không.
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) `python3 <đường dẫn tuyệt đối tới ops/specs/wp2191/do/k2_giao.py> <thư mục rỗng
   dưới /tmp> <hạt giống>` với ít nhất một hạt giống khác ba hạt đã ghi, và thử thêm đồ thị lớn hơn; (b) `k2_canh4.py` và ít nhất hai
   phản chứng mới của chính bạn cho M1 (trên bản sao dưới /tmp); (c) nếu còn thời gian, `tap_trung.py --ky-vong ky_vong_k.json
   .claude/dev/packet_loop_test.py k2g2156_ < /dev/null` trên clone sạch của base và đối chiếu nen-k.log; thử thêm phản chứng cho bộ
   chạy. Thiếu công cụ hay quyền thì ghi not_measured, không suy ra đạt.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và
   đừng để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2191, loai dac_ta, luot 1, doi_tuong = sha256 của đặc tả) ra
   /tmp/wp2191-d1/dac_ta-1.json, rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2191-d1/dac_ta-1.json`.

Đầu ra (stdout):
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (mọi lớp đã xét, kể cả lớp không có finding).
- Mục TỰ ĐO: lệnh, rc, kết quả, hoặc not_measured kèm lý do.
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
