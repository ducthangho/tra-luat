# Review ĐẶC TẢ wp1561 r1 (#1561, Mission #1172) — lượt 2/2 (LƯỢT CUỐI trong mức dành trước), Codex, chỉ đọc

Bạn là REVIEWER độc lập (Codex gpt-6-astra, suy luận cao nhất) cho ĐẶC TẢ packet wp1561 của kho ducthangho/tra-luat. Đây là review đặc tả, chưa có mã.
Bạn KHÔNG sửa tệp nào trong `src/`, KHÔNG commit, KHÔNG push, KHÔNG gọi GitHub để ghi, KHÔNG dispatch workflow.
Trả lời bằng tiếng Việt.

## Thứ được review (định danh là BĂM)
- `src/`: clone của https://github.com/ducthangho/tra-luat. Đã fetch mọi `origin/*`, không shallow. HEAD = `5b01037545c83b693547ccbfb835b37b993a33b9` (nhánh `ops/wp1561-r1`).
- Đặc tả: `src/ops/specs/wp1561-r1/SPEC.md`. sha256 phải là `51afcabd66b9edf642dc036104153464f4868bbd9d2e6f2640c20cb30acadb90`; đo trước khi đọc.
- Mã đích tại base `f40e2f4885c5f3425504470fcc3355bb1be33ca4` (master lúc soạn):
  - `ops/canh_tuoi_audit.py`, sha256 `14b5bea0…`;
  - `ops/canh_tuoi_audit_test.py`, sha256 `b7609371…`.
- Đặc tả gốc mà packet này sửa hành vi: `git -C src show a819291bb08af5e72cdd833b86544ea48d97b1fd:ops/specs/wp1494-r1/SPEC.md`, sha256 `345520e1…`. Đọc mục 3, 4, 5, 6, 9 và bảng đột biến.
- Nguồn finding:
  - `origin/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md`, mục OOS-01;
  - đính chính M8 https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7196507884.
- Đọc bắt buộc:
  - `src/.claude/skills/soan-spec/SKILL.md` (bảy luật L1–L7, mục 4 "Thứ phải xuất ra");
  - `src/.claude/skills/work-packet/SKILL.md`;
  - `src/.claude/skills/cross-review/SKILL.md`;
  - `src/docs/PROTOCOL_DA_PHIEN.md` §3.2, §4, §7, §8, §8.3, §12;
  - `src/docs/adr/0060-dieu-kien-merge-va-moc-ready.md` (M1–M12);
  - ADR-0053, ADR-0055, ADR-0067;
  - `src/CLAUDE.md`, `src/AGENTS.md`.

## Lượt trước
- Verdict lượt 1 trên r1 (`5fb7383`): `review-1/VERDICT.md`, probe ở `review-1/evidence/`. Bản commit ở `src/ops/specs/wp1561-r1/reviews/luot-1/`. Kết quả: `changes_requested`, SP1-F01..F05 (P2), SP1-F06 (P3).
- r2 có mục "Thay đổi r1 → r2" và `so_quyet_dinh_uy_quyen` Q1–Q5.
- **BẢNG ĐỐI CHIẾU BẮT BUỘC:** với từng finding SP1-F01..F06, xếp đúng một nhãn `ĐÃ SỬA ĐÚNG LỚP` · `VÁ HỜ` · `CHƯA SỬA` · `VÁ SINH LỖI MỚI`, kèm phép đo. Chạy lại các probe lượt 1 của bạn (`probe_paths.py`, `probe_oracles.py`, `measure_claims.py`) nếu chúng còn áp dụng.
- Soi riêng:
  - (a) chốt ngoài X1–X5 (Q4): có đổi hành vi của pha ghi, có nuốt lỗi ghi, hay có làm sai mã thoát §9 không;
  - (b) X6;
  - (c) bảng thay thế §5 trên đường lưới;
  - (d) ước lượng kích thước có thể vượt 450 dòng: đặc tả xử lý đúng ADR-0053 chưa;
  - (e) bảng ngân sách có đúng nguồn Mission r96 không (`git -C src show a819291bb08af5e72cdd833b86544ea48d97b1fd:ops/specs/wp1494-r1/SPEC.md` dòng *Trần (Mission r96 `per_new_packet`)*).

## Việc của bạn
1. **Đo lại mọi lời khai của đặc tả** (L5 của soan-spec), đặc biệt:
   - ba dòng khai ADR với ba phép đo của mục Hiệu lực;
   - sha256 hai tệp đích tại `f40e2f4`;
   - số `481/481` ca và `293/293` đột biến. Chạy `python3 ops/canh_tuoi_audit_test.py` tại `f40e2f4` trên một bản sao TẠM ngoài `src/`;
   - regex `MOI` không đổi, nên không cần sửa `.claude/dev/ci_dang_ky_test.py`;
   - các dòng mã được trích (lưới an toàn dòng 960–963, `_danh_gia`, `_phan_luot`).
2. **Bảng đường L1–L9 KHÔNG phải trần.** Tự quét `ops/canh_tuoi_audit.py` tại `f40e2f4` theo LỚP `evaluation-report-evidence-dropped`: mọi đường nơi một lỗi hay ngoại lệ giữa chừng thay báo cáo đã có một phần bằng khung rỗng, hoặc làm mất lượt hay phép con đã đánh giá. Gồm cả đường ngoài `_danh_gia` (ví dụ cạn ngân sách `d14`, phần báo cáo, `main`). Với mỗi đường bạn tìm thêm, nói đặc tả có phủ không.
3. **Soi riêng ba chỗ:**
   - **(a) Lớp `mutant-oracles-non-discriminating`** đã lặp 4 lần ở tiền nhiệm. Các tiêu chí 1–10 có phân biệt đủ không? Đột biến nào sẽ sống, hay chết sai lý do? Phép so nào bị một ký hiệu chung nuốt mất (như RV5-F01)?
   - **(b) Các đường đối chứng L5–L8.** Lời khai "không thuộc lớp" có đúng không? Đo bằng đọc mã và, nếu được, bằng một fixture dữ liệu thường trên bản sao tạm.
   - **(c) Đường L9** do chính bản vá sinh ra. Thiết kế `luoi_an_toan` có fail-closed thật không? Có mở lối cho kết luận xanh giả hay cho lỗi lan ra làm mất pha ghi không? Trường mới trong báo cáo có mâu thuẫn mục 6 của wp1494 r5 không?
4. **Tính nhất quán đặc tả:** so với mục 3, 5, 6 của wp1494 r5 (S1, gộp khung, báo cáo).
   - "Gộp khung = `khong_do_duoc` trên đường lưới" có mâu thuẫn luật §5 không, hay là một luật mới cần ghi rõ?
   - Mục tiêu 2 (cho executor chọn) có đủ chặt để nghiệm thu không?
   - Mỗi mục tiêu có chiếu đúng một đường dẫn của write set không (L2)?
   - Mỗi tiêu chí có phép đo làm nó ĐỎ không (L3)?
   - Mọi câu nói tới hỏi hay chờ chủ kho có mang mã E không (L7)? Có ngân sách mềm không?
5. **Lớp nguyên nhân (§8.3, M2):** mỗi finding gắn một slug lớp. Quét mọi biểu hiện cùng lớp trong đặc tả trước khi báo.
6. **Đầu vào thù địch chỉ mô tả bằng lời.** Chỉ dựng fixture dữ liệu thường.

## Đầu ra
Ghi TĂNG DẦN vào `out/VERDICT.md` (thư mục hiện tại):
- dòng đầu `VERDICT: approve | changes_requested | blocked`;
- `reviewed_spec_sha256: 51afcabd…`, `reviewed_commit: 5b01037…`;
- bảng finding gồm: id, severity P0–P3, slug lớp, vị trí trong đặc tả (mục hay tiêu chí), mô tả, bằng chứng chạy được (lệnh và output), gợi ý sửa;
- BẢNG LỚP: slug, các biểu hiện, severity cao nhất, phép kiểm đóng lớp;
- bảng đo lại lời khai;
- danh sách đường của lớp bạn tìm được, so với L1–L9;
- mục KHÔNG ĐO ĐƯỢC.

Approve chỉ khi không còn P0–P2. Dọn nháp của chính bạn khi xong, giữ `out/`.
