# Review đặc tả độc lập — `wp2097` r2 (lượt 2)

## Định danh & phạm vi

- **Repository:** `ducthangho/tra-luat`
- **Vai trò:** Reviewer đặc tả độc lập, chỉ đọc (phiên mới, không sửa tệp, không gọi mạng, không đọc bí mật).
- **Provider / identity thực tế:** `provider: google_antigravity`, `model_family: gemini`, `model: Gemini Helium (High)`, `execution_surface: antigravity`, `transport: machine/local` (đối tác `codex` / `openai` soạn).
- **Assurance:** cross-provider (`gemini` review `openai`), **review đặc tả trước đóng băng** (chưa lease, chưa thi công, chưa merge).
- **`base_sha` (B):** `a293b7523678249992cc41f59f61cef786804068`
- **`reviewed_sha` (T):** `a3c443f1e76cc7edf64803a9c784cc3da8328630`
- **Tree của T:** `36a5f4765df7ba4caa11116ff91c9c506108fe82`
- **Tệp đặc tả:** `ops/specs/wp2097-r2.md` (107 dòng, 19.031 byte, LF, kết thúc bằng `\n`)
- **SHA-256 đặc tả:** `78997a63478d087d75f4c739d0a7bfe97383ad3910144e903c56e6afd55b5149`
- **Phạm vi E (`ADR-0067`):** `E4: không`, `E5: có` (sửa công cụ gác cổng và khóa bất biến `K01`/`K02`); không tự đóng băng.

## Phân tách tự đo và đọc log

**Tự đo trên T (`a3c443f1e76cc7edf64803a9c784cc3da8328630`):**
- `git rev-parse HEAD` → `a3c443f1e76cc7edf64803a9c784cc3da8328630`; `HEAD^{tree}` → `36a5f4765df7ba4caa11116ff91c9c506108fe82`; chuỗi cha `a3c443f → b300b84 → 9392309 → a293b75`.
- `git diff --check B T` → `rc=0`, không lỗi định dạng; `git diff --name-status B T` → thêm `ops/specs/wp2097-r2.md`, `ops/specs/wp2097/review/dac-ta-1/VERDICT.md`, `ops/specs/wp2097/review/verdict_lop/dac_ta-1.json`; `ops/specs/wp2097-r1.md` không còn trên T.
- SHA-256 `ops/specs/wp2097-r2.md` (`hashlib.sha256`) → `78997a63478d087d75f4c739d0a7bfe97383ad3910144e903c56e6afd55b5149` (khớp đề bài); `crlf=False`, `ends_lf=True`.
- Kiểm ba phép đo OID land `ADR-0055` (`d2e3052d479d140b7e7b91df41ec4914fab7d544`) và `ADR-0053` (`8ab100793df9831505f495543a74044b91c2c9ab`): đều `at_oid=0`, `at_p1=128`, `is_anc_B=0`, `in_fp_B=True`.
- Gọi read-only `ops/lease_publish.py::_tinh_lop_tu_write_set` trên ba đường dẫn trong `write_set` → `sensitive`.
- Gọi read-only `.claude/dev/packet_loop.py::_inv_kiem_protocol(Path('.'))` → `[]`; kiểm `INV_KHOA_PROTOCOL`: cả 7 băm khớp, chỉ `K01` (§1.1 dòng 53–86, dòng 59 `INV-01`) và `K02` (§1 dòng 35–51, dòng 35 mục 1) chứa nội dung thay; tiền tố `_K["K02"] = "1. Mỗi work packet"` ở `.claude/dev/packet_loop_test.py:20937` vẫn khớp.
- Thử nghiệm read-only `argparse.ArgumentParser` Python 3.12 xác nhận `sub.add_parser("begin-attempt", allow_abbrev=False)` từ chối viết tắt cả cờ cũ lẫn mới với `SystemExit(2)` mà không ảnh hưởng subparser khác.
- Kiểm đủ sự tồn tại của 5 ca cũ nêu ở A3 và `chay_suite` trong `.claude/dev/packet_loop_test.py`, và consumer `begin_attempt` duy nhất ở `.claude/dev/packet_loop.py:3258`.
- Đối chiếu trực tiếp `ops/specs/wp2097-r2.md`, `diff.txt`, `ops/specs/wp2097/review/dac-ta-1/VERDICT.md`, `ops/specs/wp2097/review/verdict_lop/dac_ta-1.json`, `docs/THE_VONG_VA_REVIEW.md`, `CLAUDE.md`, `CONTEXT.md`, `docs/PROTOCOL_DA_PHIEN.md` (§1, §1.1, §4, §12), `ADR-0053`, `ADR-0055`, `ADR-0060`, `ADR-0067`, `ADR-0068`, `ADR-0069`, `ADR-0072` và mã nguồn `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`.

**Chỉ đọc log (`evidence.txt`), không tự chạy lại:**
- `doctrine-scan --root .` (`rc=0`, 21 tệp, 0 chỗ chép), `adr-song --root .` (`rc=0`, 71 ADR / 71 dòng §20, tha `['0016']`).
- Kết quả `chay_suite` 5 ca cũ trên nền B (đều `None`, kèm `SyntaxWarning` sẵn có ở `packet_loop_test.py:3851`).
- Kết quả CLI nền B: `begin-attempt` không cờ trả `8`, kèm nhóm cờ mới trả `2`.

**Chưa đo được:** hành vi mã T, đột biến trên T, review mã, CI, Windows (chủ kho miễn ở Issue).

## Phân loại Windows (`ADR-0060` M3, đúng thứ tự)

1. **Nhánh đặc tả hiện tại (`B..T`: 3 tệp trong `ops/specs/**`):**
   - Bước 1 (làn lưu trữ M8): không khớp (có `ops/specs/wp2097-r2.md`).
   - Bước 2 (`required`): không khớp (không chạm vùng mã/workflow/script, không phải tệp mã, không khai `windows: required`).
   - Bước 3 (`not_required`): **KHỚP** — mọi tệp trong diff thuộc `ops/specs/**`, không phải `*.py`/`*.ps1`/`*.sh`/`*.cmd`/`*.bat` ⇒ **`not_required`**.
2. **Packet mã `wp2097` khi thi công (`docs/PROTOCOL_DA_PHIEN.md`, `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`):**
   - Bước 1 (làn lưu trữ M8): không khớp.
   - Bước 2 (`required`): **KHỚP** — chạm `.claude/dev/**` ⇒ **`required`** (chỉ miễn bằng `mien_cong` `K6` neo head PR khi đăng theo chỉ thị chủ kho tại Issue; miễn ghi `owner_waived`, không đổi thành đạt).

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **`F1` — `wp1174-scoped-reopen-unreachable-contract` (cũ: P1) → `ĐÃ VÁ THẬT`**
  - `ops/specs/wp2097-r2.md:65` và `:85` (A3) đã bỏ hẳn hợp đồng dương scoped và giữ nguyên `_1174_CORE_WRITES`, `_1174_postimage`, mọi kiểm quyền WP1174 gốc; chỉ còn ca âm trên `approved_pending`, sau `accept` có `human_acceptance`, `accepted` giả có `scoped_review`/`human_acceptance=null`, `accepted` giả bỏ dấu lane, và đối chiếu đúng mã lỗi sớm với nền B.
  - Tự đo khớp `packet_loop.py`: `_pending_human_lane` (1188–1204) luôn trả `True` ở target/source; `_1174_review` (6252–6321) luôn đẩy `approve` sang `approved_pending`; `_1174_source_command` (7174–7177) cấm `accept`/`adopt-state`/`chu-kho-duyet`; `_1174_accept` (6961–6976) luôn ghi `human_acceptance` khác `null`; `_1174_CORE_WRITES["begin-attempt"]` (5536) không có `accepted_sha`/`scoped_review`. Không còn mâu thuẫn nội bộ.
- **`F2` — `review-budget-exhaustion-unspecified-stop` (cũ: P1) → `ĐÃ VÁ THẬT`**
  - `ops/specs/wp2097-r2.md:61` và `:84` (A2) đã chốt thứ tự ưu tiên rõ ràng sau kiểm đầu vào: (1) `_xet_dung` cũ cho `attempts_used >= attempts_limit` (`blocked_attempts_exhausted`, `RC_TRAN 3`, có ghi), (2) `finding_counts >= same_failure_limit` (`blocked_same_failure`, `RC_TRAN 3`, có ghi), (3) chỉ khi mở sửa: `review_rounds_used >= review_rounds_limit` cho mọi reviewer (`RC_TRAN 3`, không ghi byte, giữ `accepted`, không gọi rescue), (4) chỉ khi `_la_codex(st)`: `codex_review_calls_used >= codex_review_calls_limit` (`RC_TRAN 3`, không ghi byte, giữ `accepted`, không gọi rescue); gắn `ADR-0069` Q3 không nâng trần.
  - Tự đo khớp `_xet_dung` (`packet_loop.py:3344-3369`) và `_la_codex` (`packet_loop.py:732-733`). A2 khoá đủ cả Codex và Agy, biên, nhiều trục cùng chạm và đột biến.
- **`F3` — `cli-flag-schema-and-event-contract-underspecified` (cũ: P2) → `ĐÃ VÁ THẬT`**
  - Cả bốn thiếu sót đã chốt đủ trên `ops/specs/wp2097-r2.md:53,57,59,84`:
    1. Event giữ `"begin_attempt"`, `attempt`, `nen`; chỉ đường mới thêm đúng 4 trường JSON (`attempt_truoc` int dương, `sha_da_duyet` string H, `kiem_do` string enum, `rc_do` int khác 0); đường cũ không thêm khóa `null` (tương thích consumer `packet_loop.py:3258`).
    2. `--rc-do` dùng `fullmatch` ASCII `-?[1-9][0-9]*`, tối đa 10 chữ số, `|rc| <= 4294967295`, từ chối trước khi chuyển số, loại `01`/`-01`/`1_0`/Unicode; khóa viết tắt ở subparser `begin-attempt` khi dùng nhóm mới, xử lý `argv` thô tôn trọng `--` và token giá trị, không đụng cửa khác.
    3. Liệt kê đủ dấu vết phải vắng/`null` trên `accepted` mặc định: không `_pending_human_lane`, không `luat_adr0054` bật, vắng/`null` ở `moc_connector`, `quyet_dinh_p3`, `pending_sha`, `bien_nhan_approve`, `human_acceptance`, `scoped_review`, và `history` không có event `accept` (khớp `_1174_CORE`/`_1174_OPTIONAL`, `cmd_accept:3182`).
    4. Ghim đủ bảng mã thoát `RC_ARG 2`, `RC_STATE 8`, `RC_PROVIDER 4`, `RC_MOI_TRUONG 10`, `RC_TRAN 3`, và `input_rejected` `rc 2` trên nhánh cú pháp scoped (`_1174_status:4878`).
- **`F4` — `connector-codex-call-count-ambiguity` (cũ: P3) → `ĐÃ VÁ THẬT`**
  - `ops/specs/wp2097-r2.md:105` tách rõ *"0 lượt Codex offline và ít nhất một lời gọi connector cho PR mã, ghi riêng và tính theo ADR-0052, 0055, 0069"*.
- **`F5` — `adr0053-line-budget-tight-headroom` (cũ: P3) → `ĐÃ VÁ THẬT`**
  - `ops/specs/wp2097-r2.md:33` và `:45` hạ ước lượng sau khi bỏ nhánh dương scoped từ 410 xuống ~370 dòng thêm (105 máy + 250 test/đột biến + 15 giao thức; dư ~80 dòng dưới trần 450) kèm chỉ dẫn đo lại trước review và xử lý theo `ADR-0053`, không bớt ca hay nén câu.

## Quét phát sinh trên r2

- Không phát hiện finding mới mức P0–P3.
- Các mẫu `mien_cong:` (`K6,K7` neo `<HEAD40>` trên PR, `D2` neo `<MERGE40>` trên Issue) khớp `ADR-0060` (dấu `—`, mã hợp lệ, lưu ý bỏ in đậm khi đăng, kèm dòng `Quyết định chủ kho — ghi hộ` theo `ADR-0067`).
- Câu thay thế `INV-01` khớp nguyên văn hai vị trí `K01`/`K02`, không đụng `K03`–`K07`; mô tả §4 và `ADR-0072` *Phạm vi hiệu lực* nhất quán; mô tả `void-attempt` sau mở khớp `cmd_void_attempt:1106-1160`.
- `revision: 2` nằm trong trần `ADR-0069` Q2 (tối đa 3 revision đặc tả đã qua review), không lớp nào lặp từ 3 lượt.

## Bảng lớp (`ADR-0068` Q1, `PROTOCOL` §8.3)

| class_slug | finding IDs / biểu hiện | trạng thái | mức cao nhất còn mở | nguồn lượt / SHA | phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `wp1174-scoped-reopen-unreachable-contract` | F1 (cũ: dòng 55, 63, 81) | đóng | — | L1 `9392309` → L2 `a3c443f1e76cc7edf64803a9c784cc3da8328630` | Tự đo `packet_loop.py` + đọc r2 dòng 65, 85 không còn nhánh dương scoped |
| `review-budget-exhaustion-unspecified-stop` | F2 (cũ: dòng 55, 59, 80) | đóng | — | L1 `9392309` → L2 `a3c443f1e76cc7edf64803a9c784cc3da8328630` | Đối chiếu r2 dòng 61, 84 với `_xet_dung` và `_la_codex` |
| `cli-flag-schema-and-event-contract-underspecified` | F3 (cũ: 4 biểu hiện) | đóng | — | L1 `9392309` → L2 `a3c443f1e76cc7edf64803a9c784cc3da8328630` | Đối chiếu r2 dòng 53, 57, 59, 84 với `build_parser`, `main`, `cmd_accept`, `_1174_status` và thử `argparse` |
| `connector-codex-call-count-ambiguity` | F4 (cũ: dòng 92, 97) | đóng | — | L1 `9392309` → L2 `a3c443f1e76cc7edf64803a9c784cc3da8328630` | Đọc đối chiếu r2 dòng 105 với `ADR-0052`/`0055`/`0069` |
| `adr0053-line-budget-tight-headroom` | F5 (cũ: dòng 33) | đóng | — | L1 `9392309` → L2 `a3c443f1e76cc7edf64803a9c784cc3da8328630` | Đọc đối chiếu ước lượng mới r2 dòng 33, 45 với trần `ADR-0053` |

- **Tổng kết:** 5 lớp, 5/5 finding lượt trước `ĐÃ VÁ THẬT` (tỷ lệ đóng lớp 5/5); **0 P0, 0 P1, 0 P2, 0 P3 mở** trên `a3c443f1e76cc7edf64803a9c784cc3da8328630`.

## Phán quyết

`ops/specs/wp2097-r2.md` (SHA-256 `78997a63478d087d75f4c739d0a7bfe97383ad3910144e903c56e6afd55b5149`) tại `a3c443f1e76cc7edf64803a9c784cc3da8328630` đã vá đủ cả 5 finding lượt 1, không phát sinh lỗi mới, đủ điều kiện approve đặc tả trước đóng băng (chủ kho duyệt băm và cấp lease riêng vì phạm vi E5).

KET_LUAN: approve
