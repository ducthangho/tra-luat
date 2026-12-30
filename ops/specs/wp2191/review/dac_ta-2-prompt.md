Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 2 của packet wp2191 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = d9d2b73b3cf57eb0d057405996dc2b23949e4eaa (nhánh ops/wp2191-spec-r1), trên base
  60404e6a4815962d81a3a197362996f137bd251d (= refs/remotes/origin/master của bản sao này). Nhánh CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2191.md, revision 2, sha256 bfb58656f7c1594a0e9c37517388f86d1f0ab53e1ec2bb973f28efbec1e42746. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2191/do/ (bảng ở mục 9).
- Lượt trước: lượt 1 trên r1 (commit d46d8f1d7ece1badd24b7521072e35a8b72db71d, sha256 84bd7b3d…fc24d6). Báo cáo và bản ghi verdict ở
  ops/specs/wp2191/review/dac_ta-1-codex-stdout.md và ops/specs/wp2191/review/verdict_lop/dac_ta-1.json. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC`
  phải xếp TỪNG finding F03, F05, F06, F07, F09, F11, F12, F13 vào một trong bốn nhãn, kèm bằng chứng bạn tự đo; `doi_chieu` của
  verdict mới ghi đúng các finding ấy. Mục 10 của đặc tả khai cách r2 xử lý từng finding; đừng tin lời khai, đo lại.
- Hồ sơ tiền nhiệm wp2182 ở ref refs/remotes/origin/ops/wp2182-spec-r1 (3f968075255282e67b861eda6d61583ee4398310). Lease wp2188 ở ref
  refs/remotes/origin/ops/wp2188-r3-g1-lease. Mục sổ xet_lai_cach_lam của lượt 1 đã đăng ở #2191 issuecomment-8231254504 (không đọc
  được từ sandbox thì ghi not_measured; nội dung tóm tắt ở mục 7 của đặc tả).
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184): E5; K2 theo luật base B; `merge -s ours` gộp nhánh rẽ
  TRƯỚC B được cho qua; review đặc tả trên nền 60404e6 dù lease wp2188 đang giữ packet_loop_test.py. Đừng báo các quyết định ấy là
  finding. Đặc tả không có lời miễn nào; đừng đòi đo Windows hay full mutant audit trong review đặc tả.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2.3, §12, §20 và docs/adr/0060*, 0063*, 0067*, 0068*, 0069*, 0072*, 0073*, 0053*,
   0055*, cùng .claude/skills/soan-spec/SKILL.md.
2. Đọc mã liên quan trên base: `_kiem_phien_ban_wf`, `_git_do`, `_1174_SCOPED`, `_1174_git_env`, `_1174_git_view`, `_khop_pr_run`,
   phần K2 của kiem-merge, `_dk` hay nơi in dòng `  THIẾU  ` trong .claude/dev/packet_loop.py; `_c1106`, `_k2g_chay`, `_rev_list_loi`,
   `chay_suite`, `_legacy_main`, `_phan_loai_giet`, `_co_sap_do`, `_cap_thay_the`, `_phan_loai_dot_bien` và bảng MUTANTS k2g2156 trong
   .claude/dev/packet_loop_test.py. Kiểm: M1 (gồm bước 0) có giữ đúng bất biến không, còn lỗ nào; M2, M3 có đóng lớp tín dụng giả và
   lớp đầu ra không; mỗi tiêu chí A1–A18, R1, R2, N4 làm được ĐỎ bằng đột biến nêu kèm không, đột biến có phân biệt được không; fixture
   ba mốc có qua K0, K6 thật không; bộ chạy tap_trung.py r2 có còn đường báo xanh giả không (docstring là hợp đồng).
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) tap_trung_test.py và ít nhất hai phản chứng mới của chính bạn cho tap_trung.py; (b)
   k2_canh5.py và ít nhất hai phản chứng mới cho M1, gồm một ca về nguồn đồ thị; (c) mô phỏng M1 r2 trên mã base (bản sao tạm) với
   fixture `_c1106` của vài ca trong bảng A, kiểm định dạng dòng stderr; (d) nếu còn thời gian, tap_trung.py --ky-vong
   ky_vong_nen.json trên clone sạch của base với `--tin-dung` một tiền tố không tồn tại (phải đỏ) và chế độ ghi chỉ `--giu-mau k2g2156_`
   (đối chiếu nen-r2.log). Thiếu công cụ hay quyền thì ghi not_measured, không suy ra đạt.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2191, loai dac_ta, luot 2, doi_tuong = sha256 đặc tả r2) ra /tmp/wp2191-d2/dac_ta-2.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2191-d2/dac_ta-2.json --truoc
   ops/specs/wp2191/review/verdict_lop/dac_ta-1.json`.

Đầu ra (stdout): FINDINGS (mã, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); ĐỐI CHIẾU LƯỢT TRƯỚC; BẢNG LỚP; TỶ LỆ HỘI TỤ
theo ADR-0069 Q4; TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
