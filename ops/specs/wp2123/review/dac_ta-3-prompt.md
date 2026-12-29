Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 3 của packet wp2123 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = aeff0807fe2068ac58edb535ee97baa1476eac5f (nhánh ops/wp2123-spec-r1); chuỗi: base
  dca610b493d14eb56a55e90ce6ac8d00e0b03112 (= refs/remotes/origin/master của bản sao này) → 22aff5d (r1) → 41dec96 (hồ sơ lượt 1) → 8c1ab30 (r2) → 5bd2429 (hồ sơ lượt 2) → aeff080 (r3). Nhánh này CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2123.md, revision 3, sha256 44a023d18aeee41042d32a45bb5e232e1e27756fb8bf066e331622fc3ba0065b.
  Thứ định danh tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc.
- Hiện vật ở ops/specs/wp2123/do/ (ban-thu.diff, chay2.sh, rc.tsv, log/), hồ sơ lượt 1 ở ops/specs/wp2123/review/.
- Mission #2170 mới mở ở trạng thái proposed để đặc tả ghi được mission_issue (finding D1-F2). Mục sổ xet_lai_cach_lam cho ba
  lớp xuất hiện lần thứ ba ở lượt 1: #2123 issuecomment-8196048580; bản chiếu verdict lượt 1: issuecomment-8196032810.
  Lượt 2: bản chiếu issuecomment-8196585109, mục sổ cho dong-ky-vong-duong (lần thứ tư) issuecomment-8196593509.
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
2. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp TỪNG finding lượt 2 (ops/specs/wp2123/review/verdict_lop/dac_ta-2.json, stdout
   dac_ta-2-codex-stdout.md — output của chính bạn) vào đúng một trong bốn nhãn, kèm bằng chứng tự đo; chạy lại phản chứng của
   chính bạn (bảy phép thử hợp đồng của D1-F2, bốn log một byte và các đối chứng log của D1-F6). Kiểm mục sổ lượt 2 có neo đúng
   lượt 2 theo ADR-0069 Q6 không. Tính tỉ lệ hội tụ lượt 2 → 3. Đây là revision đặc tả cuối được review theo ADR-0069 Q2.
2b. Xét r3: bảng kết quả theo loại lượt ở mục 5 có xác định, đủ và không mâu thuẫn N2, N3 không; đoạn spec_hash và trường phái
   sinh ở mục 1 có đúng protocol §3.2 không; bước 2 mục 6 có đúng ADR-0067 QĐ2 và bảng chuyển tiếp không; mọi phần còn lại của r2
   mà r3 không đổi chỉ cần xác nhận không bị hỏng.
3. Tự đo nếu môi trường cho phép, mỗi lượt một clone mới dưới /tmp, $DO là đường dẫn tuyệt đối tới ops/specs/wp2123/do trong thư
   mục làm việc hiện tại (chỉ đọc): dựng T(H) theo N1; chạy N2 và ít nhất một đột biến N3 bằng $DO/chay2.sh (cần capsh và quyền
   root; thiếu thì ghi not_measured, không suy ra đạt). Bộ gate_output mất khoảng 8 phút một lượt.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và
   đừng để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2123, loai dac_ta, luot 3, doi_tuong = sha256 của đặc tả r3) ra
   /tmp/wp2123-d3/dac_ta-3.json, rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2123-d3/dac_ta-3.json --truoc ops/specs/wp2123/review/verdict_lop/dac_ta-2.json`.
   Giữ class_slug và ID gốc của lượt trước cho finding cùng lớp.

Đầu ra (stdout):
- Mục ĐỐI CHIẾU LƯỢT TRƯỚC.
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (mọi lớp đã xét, kể cả tám lớp kế thừa và lớp không có finding).
- Mục TỰ ĐO: lệnh, rc, kết quả, hoặc not_measured kèm lý do.
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
