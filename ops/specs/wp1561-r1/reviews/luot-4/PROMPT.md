# Review ĐẶC TẢ wp1561 r4 (#1561, Mission #1172) — lượt 4/4, ĐIỂM DỪNG cứng, Codex, chỉ đọc

Bạn là REVIEWER độc lập (Codex gpt-6-astra, suy luận cao nhất) cho ĐẶC TẢ packet wp1561 của kho ducthangho/tra-luat. Đây là review đặc tả, chưa có mã.
Bạn KHÔNG sửa tệp nào trong `src/`, KHÔNG commit, KHÔNG push, KHÔNG gọi GitHub để ghi, KHÔNG dispatch workflow.
Trả lời bằng tiếng Việt.

Đây là lượt review đặc tả CUỐI (4/4) theo quyết định chủ kho. Nguyên tắc của chủ kho: **vá và review theo LỚP lỗi**.

## Bối cảnh: phạm vi đã THU HẸP
Sau lượt 3 (`changes_requested`, SP3-F01..F04), chủ kho quyết (E1) thu hẹp #1561 về LÕI OOS-01: lưới `danh_gia_nem` giữ các lượt đã đo (L1–L4, L9), fail-closed giữ nguyên, đối chứng C1–C3. X0–X6, mô hình ảnh chụp T6/T7, `luoi_an_toan` dạng object, tầng nguyên tử, SP3-F02 và phần SP3-F03 ngoài lõi được TÁCH sang packet kế nhiệm `NO-1561-ANH-CHUP-TIEN-DO`; phần tách KHÔNG được tính là vá. Trong lõi vẫn phải vá thật SP3-F01 và SP3-F04.

**Verdict của lượt này xét LÕI.** Biểu hiện thuộc phần đã tách: liệt kê ở mục riêng "Thuộc phần tách", không tính vào verdict — TRỪ khi đặc tả khai tách sai (một thứ thuộc lõi bị đẩy ra ngoài, hoặc ranh giới lõi/tách làm lõi mâu thuẫn hay mất bằng chứng mà không khai) thì đó là finding của lõi.

## Thứ được review (định danh là BĂM)
- `src/`: clone của https://github.com/ducthangho/tra-luat, đã fetch mọi `origin/*`, không shallow. HEAD = `9ce341590c255e576f8563084d5675eea6471a83` (nhánh `ops/wp1561-r1`).
- Đặc tả: `src/ops/specs/wp1561-r1/SPEC.md`, sha256 phải là `97f9d50fb674c9c7661b36f2c785d2161334a292d6553382d25f46bd9f60fd52`; đo trước khi đọc.
- Script đo nền: `src/ops/specs/wp1561-r1/do-nen-r3/` (`do_sha.py`, `do_luoi.py`) và `src/ops/specs/wp1561-r1/do-nen-r4/do_r4.py`, kèm đầu ra `*.out`. Script nhận đối số là thư mục gốc của một bản sao có hai tệp đích ở base.
- Mã đích tại base `f40e2f4885c5f3425504470fcc3355bb1be33ca4`: `ops/canh_tuoi_audit.py` (sha256 `14b5bea0…`), `ops/canh_tuoi_audit_test.py` (sha256 `b7609371…`).
- Đặc tả gốc: `git -C src show a819291bb08af5e72cdd833b86544ea48d97b1fd:ops/specs/wp1494-r1/SPEC.md` (sha256 `345520e1…`). Đọc §3, 4, 5, 6, 7, 9 và bảng đột biến.
- Nguồn quyết định: `origin/ops/wp1172-plan-r4:ops/specs/wp1172-source-plan-r4/MCR-1172-r132.md`, `…/MCR-1172-r133.md`, `…/mission-r96.json`. Quyết định thu hẹp chưa có revision Mission trong kho; nội dung như mục Bối cảnh, đặc tả trích ở mục Trạng thái.
- Nguồn finding: `origin/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md` mục OOS-01; đính chính M8 https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7196507884; miễn RV5-F01 7198022915.
- Đọc bắt buộc: `src/.claude/skills/soan-spec/SKILL.md`, `src/.claude/skills/work-packet/SKILL.md`, `src/.claude/skills/cross-review/SKILL.md`, `src/docs/PROTOCOL_DA_PHIEN.md` §3.2, §4, §7, §8, §8.3, §12, ADR-0053, ADR-0055, ADR-0060, ADR-0067, `src/CLAUDE.md`, `src/AGENTS.md`.

## Lượt trước
- `review-1/`, `review-2/`, `review-3/`: verdict và probe của bạn ở lượt 1–3 (bản commit ở `src/ops/specs/wp1561-r1/reviews/`). Lượt 3 có `probe_r3.py`, `probe_boundaries_r3.py`, `replay_checks_r3.py`, `prepare_base.py`.

## Việc của bạn
1. **BẢNG ĐỐI CHIẾU BẮT BUỘC (§8.3):** với TỪNG finding SP1-F01..F06, SP2-F01..F05, SP3-F01..F04, xếp đúng một nhãn `ĐÃ VÁ THẬT` · `VÁ HỜ` · `CHƯA VÁ` · `VÁ SINH LỖI MỚI` · `TÁCH ĐÚNG` (phần ngoài lõi được tách và khai đủ) · `TÁCH SAI`, kèm phép đo. Một finding có cả phần lõi lẫn phần tách thì nhãn cho phần lõi và ghi thêm phần tách.
2. **Đo lại nền:** dựng base ngoài `src/`, chạy các script đo nền, so với mục Fixture (giá trị, băm, nền đỏ ở bốn điểm tiêm). Đọc script để chắc nó dựng đúng F4a, F4b, F4a-do.
3. **Soát TỪNG hàng oracle O1a…O14** theo lớp `mutant-oracles-non-discriminating` (7 biểu hiện; §12 đã kích hoạt): với từng cặp đột biến–ca, trạng thái THẬT tại điểm tiêm trên base có làm trường ghi ở cột phải khác đi không (dùng lại cách của `probe_boundaries_r3.py`); đột biến nào sẽ sống hay chết sai lý do; điểm tiêm có tồn tại trên base không; kỳ vọng có ĐÓNG không; ca có ĐỎ trên base đúng tên không. Kiểm số đếm (21 ca mới, 34 đột biến mới).
4. **Lớp `evaluation-report-evidence-dropped` trong LÕI:** tự quét lại đường L1–L4, L9, C1–C3 tại base; còn đường nào của lõi chưa có ca không. Ranh giới lõi/tách (§6 ngoại lệ c, Q1, Q4, O8b) có làm mất bằng chứng mà KHÔNG khai không.
5. **Lớp `report-contract-inconsistent`:** bảng thay thế, `TOI_THIEU`/`DANG`, mục tiêu 1–6, bảng oracle có cho MỘT kết quả duy nhất mỗi fixture không; có mâu thuẫn §4/§9 wp1494 r5 mà không khai không.
6. **Lớp `measured-claims-not-reproducible`:** đo lại mọi con số, giờ, băm, dòng mã (628, 637, 702–704, 712, 741, 764…), số khoá.
7. **Ngân sách và điểm hỏi** (`ad-hoc-owner-checkpoint`, `precedent-over-rule`): bảng Ngân sách so với r132/r133 và quyết định thu hẹp; mã E.
8. Mỗi finding gắn một slug lớp (§8.3, M2); quét MỌI biểu hiện cùng lớp trước khi báo. Đầu vào thù địch chỉ mô tả bằng lời; chỉ dựng fixture dữ liệu thường.

## Đầu ra
Ghi TĂNG DẦN vào `out/VERDICT.md` (thư mục hiện tại):
- dòng đầu `VERDICT: approve | changes_requested | blocked`;
- `reviewed_spec_sha256: 97f9d50f…`, `reviewed_commit: 9ce3415…`;
- bảng finding: id (SP4-Fnn), severity P0–P3, slug lớp, vị trí trong đặc tả, mô tả, bằng chứng chạy được (lệnh và output), gợi ý sửa;
- BẢNG ĐỐI CHIẾU SP1/SP2/SP3 → r4;
- BẢNG LỚP: slug, biểu hiện, severity cao nhất, phép kiểm đóng lớp;
- bảng đo lại lời khai và nền fixture;
- bảng soát từng hàng oracle;
- mục "Thuộc phần tách" (không tính vào verdict);
- mục KHÔNG ĐO ĐƯỢC.

Approve chỉ khi LÕI không còn P0–P2. Dọn nháp của chính bạn khi xong, giữ `out/`.
