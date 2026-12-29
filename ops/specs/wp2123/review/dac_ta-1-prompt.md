Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 1 của packet wp2123 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = 22aff5d (nhánh ops/wp2123-spec-r1, một commit trên base
  dca610b493d14eb56a55e90ce6ac8d00e0b03112 = refs/remotes/origin/master của bản sao này). Nhánh này CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2123.md, revision 1, sha256 a62613c16532a922da4a277746f4ca07da7afdd6424d236cf69d8ede5ec2191f.
  Thứ định danh tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc.
- Hiện vật ở ops/specs/wp2123/do/ (ban-thu.diff, chay2.sh, rc.tsv, log/).
- wp2123 là packet kế nhiệm của wp2046 (Issue #2123). Hồ sơ wp2046 ở ref refs/remotes/origin/ops/wp2046-spec-r1 của bản sao này
  (d8a3501): ops/specs/wp2046.md (r4), ops/specs/wp2046/do/, ops/specs/wp2046/review/ (bốn stdout và bốn verdict_lop của chính bạn
  ở các lượt trước). Đặc tả wp2123 cố ý nhỏ hơn wp2046 (mục 4 "xét lại cách làm"): không bộ đo riêng làm nghiệm thu, không lời miễn
  CI hậu merge, không chép thủ tục. Tám lớp kế thừa (mục 7) giữ nguyên class_slug; finding cùng lớp dùng đúng slug ấy, và ghi rõ
  trong bảng lớp lớp nào xuất hiện lại ở lượt này.
- Bối cảnh lời miễn: chủ kho miễn CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge cho mọi packet của kế hoạch
  này, và chỉ chạy test tập trung. Đặc tả wp2123 dùng lời miễn Windows và full mutant audit qua dòng neo H, KHÔNG dùng lời miễn CI
  hậu merge. Đừng đòi đo Windows hay full mutant audit.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2.3, §12, §20 và docs/adr/0060*, 0067*, 0068*, 0069*, 0072*, 0073*, 0053*,
   0055*.
2. Xét đặc tả: bốn câu M1 có đúng và đủ để ba bộ đạt trên checkout chỉ đọc không, có câu nào khác trong ba tệp còn ghi vào bản sao
   chép kèm mode mà gói bỏ sót không; copyfile có đổi hành vi khác của các ca (symlink trong copytree, tệp thực thi cần bit x, mode
   mà ca đọc lại) không; N1–N4 có đo thật không ("ca có MẶT khác ca có ĐO"), đặc biệt N3 có khoá đúng điểm thay không; hợp đồng
   Packet §3.2; các mốc chủ kho ở mục 6 và cách dùng lời miễn có đúng nguồn không; dẫn nguồn hậu merge; Review Class; Windows M3;
   đếm lớp kế thừa ở mục 7 có khớp bốn verdict_lop của wp2046 không.
3. Tự đo nếu môi trường cho phép, mỗi lượt một clone mới dưới /tmp, $DO là đường dẫn tuyệt đối tới ops/specs/wp2123/do trong thư
   mục làm việc hiện tại (chỉ đọc): dựng T(H) theo N1; chạy N2 và ít nhất một đột biến N3 bằng $DO/chay2.sh (cần capsh và quyền
   root; thiếu thì ghi not_measured, không suy ra đạt). Bộ gate_output mất khoảng 8 phút một lượt.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và
   đừng để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2123, loai dac_ta, luot 1, doi_tuong = sha256 của đặc tả r1) ra
   /tmp/wp2123-d1/dac_ta-1.json, rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2123-d1/dac_ta-1.json`.

Đầu ra (stdout):
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (mọi lớp đã xét, kể cả tám lớp kế thừa và lớp không có finding).
- Mục TỰ ĐO: lệnh, rc, kết quả, hoặc not_measured kèm lý do.
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
