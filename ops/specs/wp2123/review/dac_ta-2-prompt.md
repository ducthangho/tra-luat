Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 2 của packet wp2123 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = 8c1ab30f9c3a894854848c733db8adb45ac1976f (nhánh ops/wp2123-spec-r1); chuỗi: base
  dca610b493d14eb56a55e90ce6ac8d00e0b03112 (= refs/remotes/origin/master của bản sao này) → 22aff5d (r1) → 41dec96 (hồ sơ lượt 1) → 8c1ab30 (r2). Nhánh này CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2123.md, revision 2, sha256 76562a963deb42e49d8bb04944b3615edc5ec06695d57449c81b258285c7ff6d.
  Thứ định danh tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc.
- Hiện vật ở ops/specs/wp2123/do/ (ban-thu.diff, chay2.sh, rc.tsv, log/), hồ sơ lượt 1 ở ops/specs/wp2123/review/.
- Mission #2170 mới mở ở trạng thái proposed để đặc tả ghi được mission_issue (finding D1-F2). Mục sổ xet_lai_cach_lam cho ba
  lớp xuất hiện lần thứ ba ở lượt 1: #2123 issuecomment-8196048580; bản chiếu verdict lượt 1: issuecomment-8196032810.
- wp2123 là packet kế nhiệm của wp2046 (Issue #2123). Hồ sơ wp2046 ở ref refs/remotes/origin/ops/wp2046-spec-r1 của bản sao này
  (d8a3501): ops/specs/wp2046.md (r4), ops/specs/wp2046/do/, ops/specs/wp2046/review/ (bốn stdout và bốn verdict_lop của chính bạn
  ở các lượt trước). Đặc tả wp2123 cố ý nhỏ hơn wp2046 (mục 4 "xét lại cách làm"): không bộ đo riêng làm nghiệm thu, không lời miễn
  CI hậu merge, không chép thủ tục. Tám lớp kế thừa (mục 7) giữ nguyên class_slug; finding cùng lớp dùng đúng slug ấy, và ghi rõ
  trong bảng lớp lớp nào xuất hiện lại ở lượt này.
- Bối cảnh lời miễn: chủ kho miễn CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge cho mọi packet của kế hoạch
  này, và chỉ chạy test tập trung. Đặc tả wp2123 dùng lời miễn Windows và full mutant audit qua dòng neo H, KHÔNG dùng lời miễn CI
  hậu merge. Đừng đòi đo Windows hay full mutant audit.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.1, §3.2, §8, §8.3, §10.2.3, §12, §20 và docs/adr/0060*, 0063*, 0067*, 0068*, 0069*, 0072*,
   0073*, 0053*, 0055*.
2. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp TỪNG finding lượt 1 (ops/specs/wp2123/review/verdict_lop/dac_ta-1.json, stdout
   dac_ta-1-codex-stdout.md — output của chính bạn) vào đúng một trong bốn nhãn, kèm bằng chứng tự đo; chạy lại phản chứng của
   chính bạn (sáu ca kiem-merge của D1-F1, năm ca K4 của D1-F3, umask 0300 của D1-F5, ba đối chứng log của D1-F6, chuỗi đếm của
   D1-F7). Kiểm mục sổ xet_lai_cach_lam có neo đúng lượt 1 theo ADR-0069 Q6 không (đọc GitHub nếu được). Tính tỉ lệ hội tụ lượt 1 → 2.
2b. Xét r2: lịch đo mục 5 có khớp ADR-0072 Q1, Q2 không; chữ ký N3 có phân biệt được đột biến đúng với lỗi setup và với nhau không;
   cách đọc rc và dòng tổng có xác định không; đường miễn Windows và full_mutant_audit ở mục 6 có đúng §10.2.3 đường E và ADR-0060
   không, có mở rộng sang chỗ không được miễn không; K4 đường model và M7 có đúng ADR-0063, ADR-0060 không; hợp đồng §3.2 với
   mission_issue và spec_hash null; câu copyfile ở M1; đếm hinh_dang_ke_thua.
3. Tự đo nếu môi trường cho phép, mỗi lượt một clone mới dưới /tmp, $DO là đường dẫn tuyệt đối tới ops/specs/wp2123/do trong thư
   mục làm việc hiện tại (chỉ đọc): dựng T(H) theo N1; chạy N2 và ít nhất một đột biến N3 bằng $DO/chay2.sh (cần capsh và quyền
   root; thiếu thì ghi not_measured, không suy ra đạt). Bộ gate_output mất khoảng 8 phút một lượt.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và
   đừng để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2123, loai dac_ta, luot 2, doi_tuong = sha256 của đặc tả r2) ra
   /tmp/wp2123-d2/dac_ta-2.json, rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2123-d2/dac_ta-2.json --truoc ops/specs/wp2123/review/verdict_lop/dac_ta-1.json`.
   Giữ class_slug và ID gốc của lượt trước cho finding cùng lớp.

Đầu ra (stdout):
- Mục ĐỐI CHIẾU LƯỢT TRƯỚC.
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (mọi lớp đã xét, kể cả tám lớp kế thừa và lớp không có finding).
- Mục TỰ ĐO: lệnh, rc, kết quả, hoặc not_measured kèm lý do.
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
