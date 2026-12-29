Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 1 của packet wp2172 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = c0edac808a98f05c3197f6b210e7632bdf6d534b (nhánh ops/wp2172-spec-r1, một commit
  trên base 5cba795b41b7d0503b3f068064308a2226194e4a = refs/remotes/origin/master của bản sao này). Nhánh này CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2172.md, revision 1, sha256 7f841e955ed1d148bb83baeecf08f29bacaf42a4032829c44e02ae56e7d439eb.
  Thứ định danh tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc.
- Hiện vật ở ops/specs/wp2172/do/ (ban-thu.diff, chay2.sh, rc.tsv, log/), giống hệt ops/specs/wp2123/do của wp2123.
- wp2172 là packet kế nhiệm của wp2123 (Issue #2172; mục sổ tách: #2123 issuecomment-8197053055). wp2123 dừng vì chạm trần
  revision đặc tả của ADR-0069 Q2 sau ba lượt review của chính bạn; còn đúng một P2 (hop-dong-packet-thieu-mission: năm trường phái
  sinh của protocol §3.2 nằm ngoài blob được băm). Hồ sơ wp2123 ở ref refs/remotes/origin/ops/wp2123-spec-r1 của bản sao này
  (6c970c2): ops/specs/wp2123.md (r3), ops/specs/wp2123/review/ (ba stdout và ba verdict_lop của bạn). wp2172 r1 là wp2123 r3 cộng
  mục 1.1 (trường phái sinh do Dispatcher tính), đổi base sang 5cba795 và các định danh. So `git diff` giữa hai tệp để thấy đúng phần đổi.
  Hồ sơ wp2046 ở refs/remotes/origin/ops/wp2046-spec-r1 (d8a3501).
- Chín lớp kế thừa ở mục 7 giữ nguyên class_slug; finding cùng lớp dùng đúng slug ấy, và ghi rõ trong bảng lớp lớp nào xuất hiện ở
  lượt này.
- Bối cảnh lời miễn: chủ kho miễn CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge cho mọi packet của kế hoạch
  này, và chỉ chạy test tập trung. Đặc tả dùng lời miễn Windows và full mutant audit theo đường E (mục 6), KHÔNG dùng lời miễn CI
  hậu merge. Đừng đòi đo Windows hay full mutant audit.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.1, §3.2, §5, §8, §8.3, §10.2.3, §12, §20 và docs/adr/0060*, 0063*, 0067*, 0068*, 0069*, 0072*,
   0073*, 0053*, 0055*.
2. Đối chiếu với finding lượt 3 của wp2123 (ops/specs/wp2123/review/verdict_lop/dac_ta-3.json trên ref wp2123): mục 1.1 có đóng lớp
   hop-dong-packet-thieu-mission không — chạy lại phản chứng của chính bạn (thay riêng từng trường phái sinh, đổi Mission, đổi policy,
   sai revision, sai băm). Giá trị từng trường có đúng nguồn không: đọc lại ruleset 20856202 nếu được, kiểm sự vắng mặt của
   .github/coordination/change-impact.v1.json và classifier _tinh_lop_tu_write_set trên base. Các phần chép từ wp2123 r3 chỉ cần xác
   nhận không bị hỏng khi đổi base và định danh (T(H) mới, đếm hinh_dang_ke_thua theo ADR-0069 Q3, đếm lời gọi Codex theo packet_id).
3. Tự đo nếu môi trường cho phép, mỗi lượt một clone mới dưới /tmp, $DO là đường dẫn tuyệt đối tới ops/specs/wp2172/do trong thư
   mục làm việc hiện tại (chỉ đọc): dựng T(H) theo N1 trên base 5cba795; nếu còn thời gian chạy vài lượt N2/N3 nhanh bằng $DO/chay2.sh
   (cần capsh và quyền root; thiếu thì ghi not_measured, không suy ra đạt).
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và
   đừng để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2172, loai dac_ta, luot 1, doi_tuong = sha256 của đặc tả r1) ra
   /tmp/wp2172-d1/dac_ta-1.json, rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2172-d1/dac_ta-1.json`.

Đầu ra (stdout):
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (mọi lớp đã xét, kể cả chín lớp kế thừa và lớp không có finding).
- Mục TỰ ĐO: lệnh, rc, kết quả, hoặc not_measured kèm lý do.
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
