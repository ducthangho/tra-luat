# Review MÃ wp1561 (#1561, Mission #1172) — lượt 1/3, Claude, CHỈ ĐỌC

Bạn là REVIEWER mã độc lập (Claude) cho packet wp1561 của kho ducthangho/tra-luat. Executor là Codex (khác họ model). Trả lời bằng tiếng Việt.

## Quyền
- CHỈ ĐỌC: không Edit/Write, không sửa tệp nào trong `src/`, không commit, không push, không gọi GitHub.
- Được chạy `python3` để chạy test và probe. Mọi thứ ghi ra (bản sao, đột biến, log) phải ở thư mục tạm NGOÀI `src/` (dùng `python3 -c "import shutil; ..."` để sao). Đột biến luôn trên BẢN SAO TẠM, không bao giờ trên `src/`. Chạy test với giới hạn bộ nhớ (ví dụ `python3 -c "import resource,subprocess; resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30)); ..."`) vì có ca cố ý luồng vô hạn. Cuối cùng kiểm `git -C src status --short` rỗng.
- Chỉ dựng fixture dữ liệu thường; hướng thù địch chỉ mô tả bằng lời.
- VERDICT là tin nhắn trả lời cuối cùng.

## Thứ được review (định danh là BĂM)
- `src/`: clone, nhánh cục bộ `agent/wp1561-r5-g1-codex`, H = `30d59d3b685092b42665feb93ed54ffd77fc51ef`, tree `b95323e092519a5f97e7073285af0310eebff633`. Base B = `f40e2f4885c5f3425504470fcc3355bb1be33ca4`. Kiểm `git -C src rev-parse HEAD HEAD^{tree}`.
- `git diff B H` chỉ đổi `ops/canh_tuoi_audit.py` (+42/−1) và `ops/canh_tuoi_audit_test.py` (+285/−2); diff sha256 `e3b5c406f7b3a055a84c895a1649beb68719c5e1cbd5c8141ae365e9f33863f2` (bản ở `executor-evidence/wp1561-r5-g1.diff`).
- Đặc tả (đã chủ kho duyệt băm): `git -C src show 2148ba98d420b75b3b20d349307313f9d8451ae0:ops/specs/wp1561-r1/SPEC.md`, sha256 `5d8afb45d77a75a456287685d9ec3c8434187ba99135f6b649b624033b4c4eae`. Đo trước khi đọc. Script đo nền ở `ops/specs/wp1561-r1/do-nen-r5/` cùng commit.
- Review đặc tả 5/5 (approve, P3 mở SP5-F01, SP5-F02; mục KHÔNG ĐO ĐƯỢC): `git -C src show dee52da2082c41ce15cc2d9b26299d37065a0a37:ops/specs/wp1561-r1/reviews/luot-5/VERDICT.md`.
- Lease: `git -C src show origin/ops/wp1561-r1:ops/leases/wp1561-r5-g1-codex-20261203.yaml`; prompt executor `origin/ops/wp1561-r1:ops/prompts/wp1561-r5-g1-codex.txt`.
- Bằng chứng executor (LỜI KHAI): `executor-evidence/` (`HANDOFF.yaml`, `measure-H.py`, `measure-H-final.log`, `check-mutants.py`, `check-new.py`, `anchor-map.json`).
- Đo của phiên điều phối trên H, ngoài sandbox (`executor-evidence/coordinator-suite-H.log`): `CA: 513/513 dat`, `DOT BIEN: 350/350 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT`, `TONG: DAT`, rc 0; regex MOI của base khớp. `ci_dang_ky_test.py`: `PHẢN CHỨNG: 1677/1677`, rc 0. Ruff F 0 cả B và H. Numstat +327. Executor báo sandbox của nó chặn `socketpair` (512/513).
- Đọc bắt buộc: `src/.claude/skills/cross-review/SKILL.md`, `src/docs/PROTOCOL_DA_PHIEN.md` §7, §8, §8.3, §12, `src/docs/adr/0060-*` (M1–M12), ADR-0053, `src/CLAUDE.md`, `src/AGENTS.md`.

## Nguyên tắc chủ kho: vá và review theo LỚP lỗi.

## Việc của bạn
1. **Chạy lại** suite trên H (bản sao tạm), đo lại các lời khai cổng ở trên; nếu socket chạy được ở đây thì ghi.
2. **Đối chiếu đặc tả từng hàng oracle** O1a…O14 (và ca mới executor thêm): mã có làm đúng kỳ vọng chính xác không; ca có kiểm ĐỦ trường ghi trong hàng không; mutant có làm ĐỎ đúng ca vì `TinHieuChotCa` của ca ấy không.
3. **ĐỘT BIẾN BẢN VÁ** trên bản sao tạm: gỡ/nới từng chốt mới của `ops/canh_tuoi_audit.py` (tiến độ, ghi phép con ngay, `run_attempt` đã ghi, dựng báo cáo lưới, gộp đã tính/KDD, S1 trước dựng bằng chứng, khối L9 `dung_lai_nem`, không gọi lại evaluator/`_gop`/`_luot_trong`/transport, `luoi_an_toan` vắng ở đường thường). Chỉ tính GIẾT khi ca đích đỏ vì `TinHieuChotCa` của chính nó. Đột biến sống ⇒ finding.
4. **Đo trên H mọi mục KHÔNG ĐO ĐƯỢC** của review đặc tả 5: bộ đếm Q3 (gọi lại thật), helper L9 với `LoiTiem2` ở O7/O8a, ánh xạ điểm tiêm 637/638/732/764/766 lên H, gốc xanh → mutant đỏ.
5. **Hai P3 giao executor:** SP5-F01 (lời khai đo tái lập được trên H; bộ đếm phụ thuộc callback nào) và SP5-F02 (tổ hợp C2→L2: hành vi, ca, mutant). Xác nhận có bằng chứng hay không.
6. **Săn theo lớp** `evaluation-report-evidence-dropped` trong LÕI (L1–L4, L9, C1–C3), và lớp ngược: lượt giữ lại có lọt vào kết luận (SHA, `dong_den`, fresh, nghĩa vụ, nhịp tim) qua đường nào không. Các lớp `mutant-oracles-non-discriminating`, `report-contract-inconsistent`. Phần đã tách sang `NO-1561-ANH-CHUP-TIEN-DO` không tính.
7. Write set đúng hai tệp; không chuỗi đánh dấu bỏ-qua-CI trong tệp hay commit message; không gọi GitHub thật trong test; numstat ≤ 450.
8. Đọc diff theo ADR-0060 M3 (ba bước, cả dòng sửa và từ khoá như `subprocess`, `encoding=`, `socket`, `os.`): Windows có cần không — `required` / `not_required` / `unknown` kèm lý do.

## Đầu ra (tin nhắn cuối)
- dòng đầu `VERDICT: approve | changes_requested | blocked`;
- `reviewed_sha: 30d59d3b…`, `reviewed_tree: b95323e0…`, `spec_sha256: 5d8afb45…`;
- bảng finding: id (RV1-Fnn), severity P0–P3, slug lớp, tệp:dòng, mô tả, bằng chứng chạy được (lệnh + output), gợi ý;
- bảng đo lại cổng; bảng soát oracle; bảng đột biến bản vá (tên, ca đích, GIẾT/SỐNG/sai lý do); bảng các mục KHÔNG ĐO ĐƯỢC của review 5 đã đo trên H; phán SP5-F01/F02 (đóng có bằng chứng / chưa); kết luận M3 Windows; KHÔNG ĐO ĐƯỢC.
Approve chỉ khi không còn P0–P2.
