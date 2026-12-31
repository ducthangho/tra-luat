Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 3 của packet wp2191 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = 93935f60f98eec9834974a1105f831ceb80578fe (nhánh ops/wp2191-spec-r1), trên base
  60404e6a4815962d81a3a197362996f137bd251d (= refs/remotes/origin/master của bản sao này). Nhánh CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2191.md, revision 3, sha256 a3cccc9404ae2aec69aa9fe6b0b63b9ae23632251b43055b6345c4bc8a27f53d. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2191/do/ (bảng ở mục 9; chạy với thư mục hiện
  hành là thư mục ấy).
- Lượt trước: lượt 2 trên r2 (commit d9d2b73b3cf57eb0d057405996dc2b23949e4eaa, sha256 bfb58656…42746). Báo cáo và bản ghi verdict ở
  ops/specs/wp2191/review/dac_ta-2-codex-stdout.md và ops/specs/wp2191/review/verdict_lop/dac_ta-2.json (lượt 1 cạnh đó). Mục
  `ĐỐI CHIẾU LƯỢT TRƯỚC` phải xếp TỪNG finding lượt 2 (F03, F05, F06, F07, F09, F11) vào một trong bốn nhãn, kèm bằng chứng bạn tự đo;
  `doi_chieu` của verdict mới ghi đúng các finding ấy. Mục 10 của đặc tả khai cách r3 xử lý từng finding; đừng tin lời khai, đo lại.
- Hồ sơ tiền nhiệm wp2182 ở ref refs/remotes/origin/ops/wp2182-spec-r1 (3f968075255282e67b861eda6d61583ee4398310). Lease wp2188 ở ref
  refs/remotes/origin/ops/wp2188-r3-g1-lease. Mục sổ xet_lai_cach_lam của lượt 2 đã đăng ở #2191 issuecomment-8239092683, lượt 1 ở
  issuecomment-8231254504 (không đọc được từ sandbox thì ghi not_measured; nội dung tóm tắt ở mục 7 của đặc tả).
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184): E5; K2 theo luật base B; `merge -s ours` gộp nhánh rẽ
  TRƯỚC B được cho qua; review đặc tả trên nền 60404e6 dù lease wp2188 đang giữ packet_loop_test.py; "Soạn r3 thu hẹp". Đừng báo các
  quyết định ấy là finding. Đặc tả không có lời miễn nào; đừng đòi đo Windows hay full mutant audit trong review đặc tả.
- Đây là revision cuối được review theo ADR-0069 Q2. Năm lớp đang ở lần thứ tư; hãy tính đúng số lần và tỷ lệ hội tụ, không nới tay
  cũng không thổi phồng: chỉ báo finding khi tự đo được nó.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2.3, §12, §20 và docs/adr/0060*, 0063*, 0067*, 0068*, 0069*, 0072*, 0073*, 0053*,
   0055*, cùng .claude/skills/soan-spec/SKILL.md.
2. Đọc mã liên quan trên base: `_kiem_phien_ban_wf`, `_git_do`, `_1174_git_env`, `_khop_pr_run`, phần K2 của kiem-merge và nơi in dòng
   `  THIẾU  `, `ĐỦ ĐIỀU KIỆN MERGE` trong .claude/dev/packet_loop.py; `_c1106`, `_rev_list_loi`, `chay_suite`, `_phan_loai_giet`,
   `_co_sap_do`, `_cap_thay_the`, `_phan_loai_dot_bien` và bảng MUTANTS k2g2156 trong .claude/dev/packet_loop_test.py. Kiểm: M1 bước 0
   (từ chối biến môi trường trước mọi lời gọi, `khong_thay`) có giữ đúng bất biến và giữ xác thực `ls-remote` không, còn lỗ nào; M2,
   M3 (hàm thuần ở do/k2g_trang_thai.py) có đóng lớp tín dụng giả và lớp đầu ra không; mỗi tiêu chí A1–A22, R1, R2, N4 làm được ĐỎ bằng
   đột biến nêu kèm không; bộ chạy do/tap_trung.py r3, do/n4_kiem.py, do/kiem_moc.py có còn đường báo xanh giả không (docstring là hợp
   đồng).
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) chạy lại mọi bộ tự kiểm và bộ đột biến trong do/ (mục 9), cùng ít nhất hai phản chứng
   mới của chính bạn cho mỗi tệp tap_trung.py, k2g_trang_thai.py, n4_kiem.py; (b) k2_canh6.py và ít nhất hai phản chứng mới cho M1,
   gồm một ca về biến môi trường Git; (c) mô phỏng M1 r3 trên mã base (bản sao tạm) và chạy hàm thuần của do/k2g_trang_thai.py trên
   đầu ra THẬT của `_c1106` cho vài ca bảng A (chặn, KHÔNG ĐO ĐƯỢC, đạt); (d) nếu còn thời gian, tap_trung.py --ghi-ky-vong chỉ
   `--giu-mau k2g2156_` trên clone sạch của base (đối chiếu nen-r3.log). Thiếu công cụ hay quyền thì ghi not_measured.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2191, loai dac_ta, luot 3, doi_tuong = sha256 đặc tả r3) ra /tmp/wp2191-d3/dac_ta-3.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2191-d3/dac_ta-3.json --truoc
   ops/specs/wp2191/review/verdict_lop/dac_ta-2.json`.

Đầu ra (stdout): FINDINGS (mã, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); ĐỐI CHIẾU LƯỢT TRƯỚC; BẢNG LỚP; TỶ LỆ HỘI TỤ
theo ADR-0069 Q4; TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
