# Review MÃ wp1561 (#1561, Mission #1172) — lượt 2/3 HẸP, Claude, CHỈ ĐỌC

Bạn là REVIEWER mã độc lập (Claude) cho packet wp1561. Executor là Codex. Trả lời bằng tiếng Việt.

## Quyền
- CHỈ ĐỌC: không Edit/Write, không sửa `src/`, không commit/push, không gọi GitHub.
- Được chạy `python3`. Mọi bản sao, đột biến, log đặt ở thư mục tạm NGOÀI `src/` (sao bằng `python3 -c "import shutil; ..."`). Đột biến chỉ trên bản sao. Giới hạn bộ nhớ khi chạy suite (RLIMIT_AS 4 GiB). Cuối cùng kiểm `src/` sạch.
- VERDICT là tin nhắn cuối.

## Phạm vi (quyết định chủ kho, E2, ~09:00Z): review HẸP
Chỉ (a) diff H1..H2 và (b) lớp `platform-default-encoding` trong write set. KHÔNG mở lại các lớp lượt 1 đã đóng, trừ khi bạn đo được H1..H2 gây hồi quy.

## Thứ được review (định danh là BĂM)
- `src/`: nhánh cục bộ `agent/wp1561-r5-g2-codex`, H2 = `86e966ff2f78d91da22624f5d9bf848e9ec52dbb`, tree `d8b1f17aef0a7c9fb401095448790d7d93a23ff1`. H1 = `30d59d3b685092b42665feb93ed54ffd77fc51ef` (cha của H2; review lượt 1 approve, xem `review-1-VERDICT.md`). B = `f40e2f4885c5f3425504470fcc3355bb1be33ca4`.
- Diff H1..H2: chỉ `ops/canh_tuoi_audit_test.py` +42/−2, sha256 `a1dec0ea19e32b02b653e33564747adb4e899221fec7ab0670dfe3c5ff946bad`. Diff B..H2: +367/−3 (≤ 450), sha256 `d8305060b0f0ba74a94e50a4ea523e65f36e4d199c810174e260b44a1a829f38`.
- Finding cần đóng: RV1-F01 (P3, `platform-default-encoding`): `ops/canh_tuoi_audit_test.py` (H1) dòng 2347 và 2560 `TEP_MO_DUN.read_text()` thiếu `encoding=`; `ops/canh_tuoi_audit.py` có byte không ASCII ⇒ trên Windows cp1252/cp1258 không UTF-8 mode, tệp test hỏng khi import.
- Đặc tả: `git -C src show 2148ba98d420b75b3b20d349307313f9d8451ae0:ops/specs/wp1561-r1/SPEC.md` (sha256 `5d8afb45…`). Lease: `origin/ops/wp1561-r1:ops/leases/wp1561-r5-g2-codex-20261203.yaml`, prompt `…/ops/prompts/wp1561-r5-g2-codex.txt`.
- Bằng chứng executor (LỜI KHAI): `executor-evidence/HANDOFF.yaml`, `io-sites.json` (92 vị trí I/O đã rà), `wp1561-r5-g2.diff`.
- Đo của phiên điều phối trên H2 ngoài sandbox: `executor-evidence/coordinator-suite-H2.log` (`CA: 514/514`, `DOT BIEN: 352/352`, `TONG: DAT`, rc 0), `coordinator-reg-H2.log` (`PHẢN CHỨNG: 1677/1677`, rc 0); Ruff F 0.

## Việc của bạn
1. Kiểm băm H2, tree, cha = H1, diff H1..H2 chỉ một tệp và băm khớp.
2. Chạy lại suite trên H2 (bản sao) và đối chiếu số; MOI của B khớp.
3. **RV1-F01:** hai dòng đã có `encoding="utf-8"`? Mô phỏng mã hoá mặc định cp1252 (như cách bạn làm ở lượt 1: vá mặc định `read_text`/`open` hoặc chạy tiến trình con với preferred encoding không phải UTF-8 và `PYTHONUTF8=0`) — H2 phải import và chạy được; H1 phải hỏng.
4. **Săn theo lớp `platform-default-encoding`** trong CẢ HAI tệp write set tại H2: mọi I/O văn bản (read_text, write_text, open chế độ văn bản, subprocess text=True, decode() không codec, TextIOWrapper, print của chuỗi không ASCII ra stdout nếu có thể hỏng trên cp1258). Đối chiếu với `io-sites.json`; chỗ nào executor bỏ sót?
5. **Ca mới và đột biến:** ca mô phỏng không UTF-8 có thật sự đo lớp không (gỡ `encoding=` ⇒ ĐỎ đúng tên vì `TinHieuChotCa` của ca ấy); có phụ thuộc host không; có chạy được trên Windows thật không (Windows sẽ chạy suite với `utf8_mode=0`). Tự đột biến trên bản sao: gỡ từng `encoding=` đã thêm.
6. Hồi quy: 513 ca + 350 đột biến của H1 còn nguyên và đạt; numstat ≤ 450; không chuỗi bỏ-qua-CI; không gọi GitHub thật.

## Đầu ra (tin nhắn cuối)
- dòng đầu `VERDICT: approve | changes_requested | blocked`;
- `reviewed_sha: 86e966ff…`, `reviewed_tree: d8b1f17a…`;
- bảng finding (id RV2-Fnn, severity, slug, tệp:dòng, mô tả, bằng chứng chạy được, gợi ý);
- đối chiếu RV1-F01: `ĐÃ SỬA ĐÚNG LỚP` · `VÁ HỜ` · `CHƯA SỬA` · `VÁ SINH LỖI MỚI` kèm phép đo;
- bảng đo lại cổng; bảng đột biến; danh sách vị trí I/O và phán; KHÔNG ĐO ĐƯỢC.
Approve chỉ khi không còn P0–P2 trong phạm vi.
