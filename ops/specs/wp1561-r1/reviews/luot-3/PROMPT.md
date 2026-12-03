# Review ĐẶC TẢ wp1561 r3 (#1561, Mission #1172) — lượt 3/3, ĐIỂM DỪNG cứng, Codex, chỉ đọc

Bạn là REVIEWER độc lập (Codex gpt-6-astra, suy luận cao nhất) cho ĐẶC TẢ packet wp1561 của kho ducthangho/tra-luat. Đây là review đặc tả, chưa có mã.
Bạn KHÔNG sửa tệp nào trong `src/`, KHÔNG commit, KHÔNG push, KHÔNG gọi GitHub để ghi, KHÔNG dispatch workflow.
Trả lời bằng tiếng Việt.

Lượt này là lượt review đặc tả CUỐI theo quyết định chủ kho (Mission r133). Không có lượt 4. Vì vậy hãy quét TOÀN LỚP một lần cho đủ, theo nguyên tắc chủ kho: **vá và review theo LỚP lỗi**, không theo từng câu.

## Thứ được review (định danh là BĂM)
- `src/`: clone của https://github.com/ducthangho/tra-luat. Đã fetch mọi `origin/*`, không shallow. HEAD = `29a9ce373e0e72b1270cea5f05e3e306542434f0` (nhánh `ops/wp1561-r1`).
- Đặc tả: `src/ops/specs/wp1561-r1/SPEC.md`. sha256 phải là `32c0fd59a169c190dfd514eed1257162fccb6250c796349f8e58c77910d890c9`; đo trước khi đọc.
- Script đo nền của tác giả: `src/ops/specs/wp1561-r1/do-nen-r3/` (`do_sha.py`, `do_luoi.py`, đầu ra `*.out`, `thoi_diem.txt`). Chúng nhận đối số là thư mục gốc của một bản sao có hai tệp đích ở base.
- Mã đích tại base `f40e2f4885c5f3425504470fcc3355bb1be33ca4`:
  - `ops/canh_tuoi_audit.py`, sha256 `14b5bea0…`;
  - `ops/canh_tuoi_audit_test.py`, sha256 `b7609371…`.
- Đặc tả gốc: `git -C src show a819291bb08af5e72cdd833b86544ea48d97b1fd:ops/specs/wp1494-r1/SPEC.md`, sha256 `345520e1…`. Đọc mục 3, 4, 5, 6, 7, 9 và bảng đột biến.
- Nguồn quyết định: `git -C src show origin/ops/wp1172-plan-r4:ops/specs/wp1172-source-plan-r4/MCR-1172-r132.md` và `…/MCR-1172-r133.md` (ngân sách, quyết định "r3 bảng oracle + 1 review"); `…/mission-r96.json` (Windows local).
- Nguồn finding: `origin/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md` mục OOS-01; đính chính M8 https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7196507884; miễn RV5-F01 7198022915.
- Đọc bắt buộc: `src/.claude/skills/soan-spec/SKILL.md` (L1–L7, mục 4), `src/.claude/skills/work-packet/SKILL.md`, `src/.claude/skills/cross-review/SKILL.md`, `src/docs/PROTOCOL_DA_PHIEN.md` §3.2, §4, §7, §8, §8.3, §12, ADR-0053, ADR-0055, ADR-0060 (M1–M12), ADR-0067, `src/CLAUDE.md`, `src/AGENTS.md`.

## Lượt trước
- Lượt 1 trên r1 (`5fb7383`): `review-1/VERDICT.md`, probe `review-1/evidence/`. SP1-F01..F05 (P2), SP1-F06 (P3).
- Lượt 2 trên r2 (`5b01037`): `review-2/VERDICT.md`, probe `review-2/evidence/` (`probe_r2.py`, `measure_sources.py`…). SP2-F01, F02, F03, F05 (P2), SP2-F04 (P3). Bản commit của cả hai ở `src/ops/specs/wp1561-r1/reviews/`.
- r3 có các mục `xet_lai_cach_lam`, "Đối chiếu SP1/SP2 → r3 (§8.3)" và "Thay đổi r2 → r3". Cột "khai của tác giả" chỉ là lời khai.

## Việc của bạn
1. **BẢNG ĐỐI CHIẾU BẮT BUỘC (§8.3):** với TỪNG finding SP1-F01..F06 và SP2-F01..F05, xếp đúng một nhãn `ĐÃ VÁ THẬT` · `VÁ HỜ` · `CHƯA VÁ` · `VÁ SINH LỖI MỚI`, kèm phép đo. Nhãn xét CẢ LỚP, không chỉ câu cũ. Chạy lại probe lượt 1–2 của bạn nếu còn áp dụng.
2. **Đo lại nền fixture.** Dựng bản sao tạm của base NGOÀI `src/`, chạy `do_sha.py` và `do_luoi.py` của tác giả, so với `*.out` và với mục Fixture của SPEC (giá trị, băm, tập 20 khoá, nhật ký ghi). Đọc script để chắc nó dựng đúng F4a/F4b như SPEC mô tả. Tự viết probe độc lập nếu cần.
3. **Soi BẢNG ORACLE từng hàng O1a…O14** theo lớp `mutant-oracles-non-discriminating` (đã lặp 6 lần; §12 đã kích hoạt):
   - kỳ vọng có ĐÓNG không (một giá trị duy nhất), có nhất quán với base và với các mục tiêu không;
   - mỗi đột biến có thật sự đổi trường ghi ở cột phải trên CHÍNH fixture ấy không; đột biến nào sẽ SỐNG hoặc chết sai lý do; có phép so nào bị ký hiệu chung nuốt (như RV5-F01, như `≥ 1` ở r2);
   - điểm tiêm có tồn tại trên base không, ca có ĐỎ trên base đúng tên không (nhất là O1a);
   - có biên nào của lớp còn thiếu ca không.
   Phát lại phép so trên JSON khi được, như `probe_r2.py`. Nói rõ cái nào là phát lại hợp đồng, cái nào là chạy mã base.
4. **Lớp `evaluation-report-evidence-dropped`:** tự quét lại `ops/canh_tuoi_audit.py` tại base; bảng đường L1–X6 không phải trần. Soi riêng: X6 ba mức (mục tiêu 6, O10a–e) có còn mất bằng chứng không; tầng nguyên tử (Q7) và `luoi_an_toan` object (Q8); luật điền trường và `khong_biet` của chốt ngoài (mục tiêu 5, O9).
5. **Lớp `report-contract-inconsistent`:** bảng thay thế §3/§5/§6/§9, `TOI_THIEU`/`DANG`, mục tiêu 1–6 và bảng oracle có cho MỘT kết quả duy nhất mỗi fixture không. Có điều nào mâu thuẫn wp1494 r5 mà không khai trong bảng thay thế không.
6. **Lớp `ad-hoc-owner-checkpoint` và `precedent-over-rule`:** bảng Ngân sách so với r132/r133/r96; mọi câu hỏi hay dừng có mã E đúng điều kiện; `luat_dung` §12.
7. **Lớp `measured-claims-not-reproducible`:** đo lại mọi con số, giờ, băm, dòng mã, số ca (37), số khoá (20, 13), ba dòng khai ADR theo ba phép đo của mục Trạng thái.
8. Mỗi finding gắn một slug lớp (§8.3, M2). Quét MỌI biểu hiện cùng lớp trong đặc tả trước khi báo. Đầu vào thù địch chỉ mô tả bằng lời; chỉ dựng fixture dữ liệu thường.

## Đầu ra
Ghi TĂNG DẦN vào `out/VERDICT.md` (thư mục hiện tại):
- dòng đầu `VERDICT: approve | changes_requested | blocked`;
- `reviewed_spec_sha256: 32c0fd59…`, `reviewed_commit: 29a9ce3…`;
- bảng finding: id (SP3-Fnn), severity P0–P3, slug lớp, vị trí trong đặc tả, mô tả, bằng chứng chạy được (lệnh và output), gợi ý sửa;
- BẢNG ĐỐI CHIẾU SP1/SP2 → r3;
- BẢNG LỚP: slug, các biểu hiện, severity cao nhất, phép kiểm đóng lớp;
- bảng đo lại lời khai và nền fixture;
- bảng soát từng hàng oracle (hàng, kết luận, đột biến sống/sai lý do nếu có);
- danh sách đường của lớp bạn tìm được, so với bảng đường;
- mục KHÔNG ĐO ĐƯỢC.

Approve chỉ khi không còn P0–P2. Dọn nháp của chính bạn khi xong, giữ `out/`.
