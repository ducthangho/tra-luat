# Review ĐẶC TẢ wp1561 r5 (#1561, Mission #1172) — lượt 5/5, ĐIỂM DỪNG cứng, Claude, CHỈ ĐỌC

Bạn là REVIEWER độc lập (Claude) cho ĐẶC TẢ packet wp1561 của kho ducthangho/tra-luat. r5 do Codex soạn (chủ kho đổi tác giả); bạn review khác họ model với tác giả. Đây là review đặc tả, chưa có mã. Trả lời bằng tiếng Việt.

## Quyền
- Bạn CHỈ ĐỌC. Không có Edit/Write. Không sửa tệp nào trong `src/`, không commit, không push, không gọi GitHub.
- Được chạy `python3` để chạy script đo. Script đo có thể ghi đầu ra cạnh nó: TRƯỚC khi chạy, sao thư mục `src/ops/specs/wp1561-r1/do-nen-r5/` ra một thư mục tạm NGOÀI `src/` bằng `python3 -c "import shutil; shutil.copytree(...)"` (ví dụ dưới `/tmp/rv5-<ngẫu nhiên>/`) và chạy bản sao, truyền đường dẫn `src` làm đối số như script yêu cầu. Kiểm sau cùng rằng `git -C src status --short` vẫn rỗng (dùng `python3 -c "import subprocess; ..."` nếu cần).
- Không dựng đầu vào thù địch; chỉ fixture dữ liệu thường.
- VERDICT của bạn là tin nhắn trả lời cuối cùng (không ghi tệp). Phiên điều phối sẽ lưu nó.

## Thứ được review (định danh là BĂM)
- `src/`: clone, HEAD `2148ba98d420b75b3b20d349307313f9d8451ae0` (nhánh `ops/wp1561-r1`), không shallow.
- Đặc tả: `src/ops/specs/wp1561-r1/SPEC.md`, sha256 phải là `5d8afb45d77a75a456287685d9ec3c8434187ba99135f6b649b624033b4c4eae`. Đo trước khi đọc (`python3 -c "import hashlib;print(hashlib.sha256(open(p,'rb').read()).hexdigest())"`).
- Bằng chứng của tác giả: `src/ops/specs/wp1561-r1/do-nen-r5/` (11 tệp; băm ghi trong SPEC); bàn giao tác giả `TAC_GIA.md` (thư mục hiện tại) — đó là LỜI KHAI.
- r4 (`9ce3415`) và review lượt 4 của Codex (chặn: SP4-F01, F02 P2; SP4-F03 P3): `review-4/VERDICT.md`, probe `review-4/evidence/` (`probe_gaps_r4.py`, `probe_controls_r4.py`, `probe_r4.py`, `prepare_base.py`). Lượt 1–4 commit ở `src/ops/specs/wp1561-r1/reviews/`.
- Mã đích tại base `f40e2f4885c5f3425504470fcc3355bb1be33ca4`: `ops/canh_tuoi_audit.py` (sha256 `14b5bea0…`), `ops/canh_tuoi_audit_test.py` (sha256 `b7609371…`). Đọc bằng `git -C src show f40e2f4:<tệp>`.
- Đặc tả gốc: `git -C src show a819291bb08af5e72cdd833b86544ea48d97b1fd:ops/specs/wp1494-r1/SPEC.md` (§3, 4, 5, 6, 7, 9).
- Đọc bắt buộc: `src/.claude/skills/soan-spec/SKILL.md`, `src/.claude/skills/cross-review/SKILL.md`, `src/.claude/skills/work-packet/SKILL.md`, `src/docs/PROTOCOL_DA_PHIEN.md` §3.2, §4, §7, §8, §8.3, §12, ADR-0053, ADR-0055, ADR-0060, ADR-0067, `src/CLAUDE.md`, `src/AGENTS.md`.

## Phạm vi (quyết định chủ kho)
Lõi OOS-01: lưới `danh_gia_nem` giữ các lượt đã đo (L1–L4, L9), fail-closed, đối chứng C1–C3. Phần đã tách sang `NO-1561-ANH-CHUP-TIEN-DO` không tính vào verdict và không được tính là vá. r5 chỉ được sửa SP4-F01, F02, F03. **Verdict xét LÕI.** Biểu hiện thuộc phần tách: liệt kê riêng, không tính — TRỪ khi đặc tả tách sai.

Nguyên tắc chủ kho: **vá và review theo LỚP lỗi.** Luật lời khai của r5: mọi lời khai về mã, điểm tiêm hay kỳ vọng phải kèm script đo, đầu ra và băm; không đo được thì `chua_do_duoc`.

## Việc của bạn
1. **Đo lại băm** SPEC và 11 tệp `do-nen-r5/` so với bảng băm trong SPEC.
2. **Chạy lại script đo** (trên bản sao ngoài `src/`): `do_nguon.py`, `do_r5.py`, `kiem_spec.py`; so kết quả với `*.out`/`*.json` đã lưu (bỏ qua timestamp). Đọc script đủ để biết nó THẬT SỰ bắn điểm tiêm nào, có predicate luôn sai hay luôn đúng không (lỗi r4 ở O2b), và phép "phát lại JSON" có đổi đúng trường được khai không.
3. **BẢNG ĐỐI CHIẾU BẮT BUỘC (§8.3)** cho SP4-F01, SP4-F02, SP4-F03 (và nhắc lại nhãn lượt 4 cho SP1–SP3, chỉ đổi nhãn nếu r5 làm đổi): `ĐÃ VÁ THẬT` · `VÁ HỜ` · `CHƯA VÁ` · `VÁ SINH LỖI MỚI` · `TÁCH ĐÚNG` · `TÁCH SAI`, kèm phép đo.
4. **Soát bảng oracle** theo lớp `mutant-oracles-non-discriminating` (8 biểu hiện lịch sử): với từng cặp đột biến–ca mới hoặc đổi trong r5 (bộ đếm evaluator/transport/`_luot_trong`, ca dòng 766 cho `nghia_vu` và giữ SHA, ca sau `_gop` trước gắn khung, biên `run_attempt`, O8a), trạng thái thật tại điểm tiêm có làm trường khai ở cột phải đổi không; kỳ vọng có ĐÓNG không; cơ chế tiêm (ví dụ `sys.settrace`) có tái lập được trên mã mới không.
5. **Lớp `report-contract-inconsistent`:** ngoại lệ §4 cho lượt bị ngắt, `DANG` lấy `run_attempt` đã ghi, O8a writer: có cho MỘT kết quả duy nhất mỗi fixture không, có mâu thuẫn §3/§4/§6/§7/§9 mà không khai không.
6. **Lớp `measured-claims-not-reproducible`:** mọi con số (số ca, số cặp, số đột biến, dòng mã), giờ, băm.
7. Quét toàn lớp trong lõi trước khi báo; mỗi finding gắn một slug lớp.

## Đầu ra (tin nhắn cuối)
- dòng đầu `VERDICT: approve | changes_requested | blocked`;
- `reviewed_spec_sha256: 5d8afb45…`, `reviewed_commit: 2148ba9…`;
- bảng finding: id (SP5-Fnn), severity P0–P3, slug lớp, vị trí trong đặc tả, mô tả, bằng chứng chạy được (lệnh và output), gợi ý sửa;
- BẢNG ĐỐI CHIẾU;
- BẢNG LỚP;
- bảng đo lại băm và chạy lại script;
- mục "Thuộc phần tách" (không tính);
- mục KHÔNG ĐO ĐƯỢC.

Approve chỉ khi LÕI không còn P0–P2. Đây là lượt cuối; không tự cấp lượt 6.
