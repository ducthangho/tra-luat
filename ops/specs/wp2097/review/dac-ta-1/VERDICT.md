# Review đặc tả độc lập — `wp2097` r1 (lượt 1)

## Định danh & phạm vi

- **Repository:** `ducthangho/tra-luat`
- **Vai trò:** Reviewer đặc tả độc lập, chỉ đọc (phiên mới, không sửa tệp, không gọi mạng, không đọc secrets).
- **Provider / identity thực tế:** `provider: google_antigravity`, `model_family: gemini`, `model: Gemini Helium (High)`, `execution_surface: antigravity`, `transport: machine/local` (đối tác `codex` / `openai` soạn).
- **Assurance:** cross-provider (`gemini` review `openai`), **review đặc tả trước đóng băng** (chưa lease, chưa thi công, chưa merge).
- **`base_sha` (B):** `a293b7523678249992cc41f59f61cef786804068`
- **`reviewed_sha` (T):** `93923096fe34e19b0013b5b33a95e4d6668b4617`
- **Tree của T:** `b5fe407b830563ff7fe99ca9a1924203b634039d`
- **Tệp đặc tả:** `ops/specs/wp2097-r1.md` (99 dòng, 14.544 byte, LF, có `\n` cuối)
- **SHA-256 đặc tả:** `411c0bf0aa0be2c1a06acf106a651d2acc9b022ca4886e7f30fb089034e583e8`
- **Phạm vi E (`ADR-0067`):** `E4: không`, `E5: có` (sửa `.claude/dev/packet_loop.py`, `docs/PROTOCOL_DA_PHIEN.md` §1/§1.1 và băm `INV_KHOA_PROTOCOL`). Khai trong đặc tả đúng.
- **Lượt review:** Lượt 1 (chưa có finding lượt trước để đối chiếu).

## Phân tách tự đo và đọc log

**Tự đo trên T (`93923096fe34e19b0013b5b33a95e4d6668b4617`):**
- `git rev-parse HEAD` → `93923096fe34e19b0013b5b33a95e4d6668b4617`, `HEAD^{tree}` → `b5fe407b830563ff7fe99ca9a1924203b634039d`, cha duy nhất là `a293b7523678249992cc41f59f61cef786804068`.
- `git diff --check B T` → `rc=0`; `git diff --name-status B T` → `A ops/specs/wp2097-r1.md`.
- SHA-256 `ops/specs/wp2097-r1.md` (Python `hashlib.sha256`) → `411c0bf0aa0be2c1a06acf106a651d2acc9b022ca4886e7f30fb089034e583e8` (khớp đề bài); kiểm LF (`crlf: False, ends_lf: True`).
- Kiểm ba phép đo OID land của `ADR-0055` (`d2e3052d479d140b7e7b91df41ec4914fab7d544`) và `ADR-0053` (`8ab100793df9831505f495543a74044b91c2c9ab`): cả hai có tệp tại OID (`rc=0`), thiếu ở cha thứ nhất (`rc=128`), là tổ tiên của B (`rc=0`) và nằm trong `--first-parent` của B (`True`).
- Gọi read-only `ops/lease_publish.py::_tinh_lop_tu_write_set` trên ba đường dẫn trong `write_set` → `sensitive`.
- Gọi read-only `.claude/dev/packet_loop.py::_inv_kiem_protocol(Path('.'))` → `[]` (sạch); đối chiếu bảy đơn vị khoá `K01`–`K07`: chỉ `K01` (§1.1, dòng 53–86, `thu_tu=0`, dòng 59 `INV-01`) và `K02` (§1 danh sách 1–12, dòng 35–51, `thu_tu=3`, dòng 35 mục 1) chứa câu sửa. Kiểm `.claude/dev/packet_loop_test.py:20937` dùng tiền tố `_K["K02"] = "1. Mỗi work packet"` nên không gãy khi đổi phần sau.
- Đọc trực tiếp toàn bộ `ops/specs/wp2097-r1.md`, `diff.txt`, `evidence.txt`, `docs/THE_VONG_VA_REVIEW.md`, `CONTEXT.md`, `CLAUDE.md`, `docs/PROTOCOL_DA_PHIEN.md`, `ADR-0053`, `ADR-0055`, `ADR-0060`, `ADR-0067`, `ADR-0068`, `ADR-0069`, `ADR-0072` và tra nguồn trong `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`, `.claude/dev/launcher.py`, `ops/lease_publish.py`.

**Chỉ đọc log (`evidence.txt`), không tự chạy lại:**
- Kết quả CLI `doctrine-scan --root .` (`rc=0`, 21 tệp, 0 chỗ chép), `adr-song --root .` (`rc=0`, 71 ADR / 71 dòng §20, tha `['0016']`).
- Kết quả `chay_suite` 5 ca cũ trên nền B (đều `None`), kèm `SyntaxWarning` sẵn có ở `packet_loop_test.py:3851`.
- Kết quả chạy CLI nền B: `begin-attempt` không cờ trả `8` (`không mở được lượt từ state 'accepted'`), kèm nhóm cờ trả `2` (`unrecognized arguments`).

**Chưa đo được:** hành vi mã T, đột biến trên T, review mã, CI, Windows (được chủ kho miễn ở Issue).

## Phân loại Windows (`ADR-0060` M3, đúng thứ tự)

1. **Cho nhánh đặc tả hiện tại (`B..T` chỉ thêm `ops/specs/wp2097-r1.md`):**
   - Bước 1 (làn lưu trữ M8): không khớp (làn lưu trữ loại trừ `ops/specs/**`).
   - Bước 2 (`required`): không khớp (không chạm `*.ps1/*.cmd/*.bat/*.sh/scripts/deploy-*/.claude/dev/**/.github/workflows/**`, không phải tệp mã, đặc tả không khai `windows: required`).
   - Bước 3 (`not_required`): **KHỚP** — mọi tệp trong diff là `*.md` thuộc `ops/specs/**` ⇒ **`not_required`**.
2. **Cho packet mã `wp2097` khi thi công (`docs/PROTOCOL_DA_PHIEN.md`, `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`):**
   - Bước 1 (làn lưu trữ M8): không khớp.
   - Bước 2 (`required`): **KHỚP** — diff chạm `.claude/dev/**` ⇒ **`required`** (chỉ được miễn bằng `mien_cong` `K6` neo head PR khi có chỉ thị chủ kho tại Issue; miễn không biến thành đạt).

## Các finding

### F1 — `wp1174-scoped-reopen-unreachable-contract` (**P1**)
- **Đường dẫn & dòng:** `ops/specs/wp2097-r1.md:55`, `ops/specs/wp2097-r1.md:63`, `ops/specs/wp2097-r1.md:81` (A3).
- **Cơ chế:**
  - Dòng 55 chốt *"Máy nhận đủ nhóm chỉ từ accepted mặc định... Không mở lại lane ADR-0054 ngủ hay state đã qua accept/human."*
  - Dòng 63 lại viết quy tắc chi tiết cho *"đường scoped còn được phép chạy và tạo được accepted từ record-review"* (kiểm `scoped_review approve`, `human_acceptance == null`, lưu dấu vết `scoped_review` vào lịch sử, cho phép postimage bổ sung `accepted_sha` và `scoped_review` về `null`), và **A3 (dòng 81)** đòi *"Trên scoped thử **đúng** và sai revision, witness, generation, lease, danh tính, scoped_review, human và postimage thay dư trường"*.
  - Tự tra mã nguồn trên B/T (`.claude/dev/packet_loop.py`): **không có đường WP1174 scoped nào đi từ `record-review` tới `accepted`:**
    - `_pending_human_lane(st)` (dòng 1188–1204) luôn trả `True` khi `tx["admission"]` khớp (target) hoặc `_1174_SOURCE_POLICY.get() is not None` (source).
    - `_1174_review` (dòng 6256) bắt buộc `_pending_human_lane(st)`. Nhánh không phải service gọi `cmd_record_review` (dòng 6278); do `_pending_human_lane(st)` là `True`, `bn` khác `None` (dòng 1272) nên dòng 1305 luôn ghi `approved_pending`. Nhánh service (dòng 6309) ghi cứng `approved_pending`.
    - `_1174_source_command` (dòng 7174–7177) đi qua `_1174_review` và cấm `accept`, `adopt-state`, `chu-kho-duyet`.
    - Đường WP1174 duy nhất ghi `state = "accepted"` là `_1174_accept` (dòng 6961–6976) → `cmd_accept` (dòng 3182), và đường này luôn ghi `human_acceptance` khác `null` (dòng 6975).
    - `_1174_adopt_image` (dòng 5766) yêu cầu `accepted_sha is None`, `human_acceptance is None`, `state == "approved_pending"`.
    - `_1174_CORE_WRITES["begin-attempt"]` (dòng 5536) không chứa `accepted_sha` hay `scoped_review`.
  - Như vậy, nếu Executor làm theo A3 (*"thử đúng ... trên scoped"*), họ buộc phải dựng state `accepted + human_acceptance=null + scoped_review` tổng hợp không thể sinh hợp lệ trên B, nới điều kiện dòng 55 và mở thêm nhánh whitelist đặc quyền không tới được trong `_1174_postimage` / `_1174_CORE_WRITES`. Ngược lại, nếu họ làm theo vế sau dòng 63 (*"Với đường không đạt tới accepted hợp lệ trên B, chứng minh điểm chặn..."*), thì A3 không đạt được vế *"thử đúng"*.
- **Quét cả lớp:** Đã quét toàn bộ nơi gán `state = "accepted"` (`packet_loop.py:1305`, `3182`), `_pending_human_lane` (`1188–1204`), `_1174_ordinary` (`6083–6135`), `_1174_source_command` (`7137–7197`), `_1174_review` (`6252–6321`), `_1174_accept` (`6961–6976`), `_1174_adopt_image` (`5765–5782`), `_1174_lifecycle_records` (`6227–6249`) và `_1174_CORE_WRITES`/`_1174_OPTIONAL_WRITES` (`5527–5545`).
- **Gợi ý vá cả lớp (§7):**
  - *Vá ở đâu:* `ops/specs/wp2097-r1.md` mục *Phạm vi state* (dòng 63) và A3 (dòng 81).
  - *Vá thế nào:* Chốt thẳng một phương án trước đóng băng: vì trên B không đường WP1174 scoped (target lẫn source) nào tạo `accepted` từ `record-review`, loại bỏ yêu cầu mở nhánh dương scoped (`accepted_sha`/`scoped_review -> null`) khỏi whitelist `_1174_CORE_WRITES`/`_1174_postimage`; giữ nguyên whitelist gốc; đổi A3 thành bằng chứng vị trí chặn trong mã + ca âm (gồm state `accepted` giả mạo có `scoped_review` và `human_acceptance=null`, state `approved_pending`, state sau `accept` có `human_acceptance` khác `null`, và các ca từ chối sai witness/revision/generation/lease). Nếu thực sự muốn mở lại từ `approved_pending` của scoped, đó là hợp đồng khác và cần quyết định riêng.
  - *Ca test khoá:* Ca âm cho mọi đường WP1174 scoped + đột biến thêm `accepted_sha`/`scoped_review` vào `_1174_CORE_WRITES["begin-attempt"]` hoặc nới `not _pending_human_lane(st)` phải làm đỏ ca tương ứng.
  - *Bản vá có thể đẻ ra gì:* Giảm bề mặt mã đặc quyền nên không mở rủi ro mới; cần kiểm lại các ca WP1174 hiện hữu (`wp1174_lifecycle_*`, `wp1174_writer_*`) giữ xanh.

### F2 — `review-budget-exhaustion-unspecified-stop` (**P1**)
- **Đường dẫn & dòng:** `ops/specs/wp2097-r1.md:55`, `ops/specs/wp2097-r1.md:59`, `ops/specs/wp2097-r1.md:80` (A2).
- **Cơ chế:**
  - Dòng 55 yêu cầu *"Dùng lại toàn bộ phép kiểm ... trần và stop của begin-attempt."*
  - Dòng 59 yêu cầu *"Cạn lượt hay chạm same_failure giữ đúng blocked và RC_TRAN của _xet_dung, không mở lượt. Khi không còn vòng review hoặc lời gọi cần thiết không còn ngân sách, dừng theo §12 và ADR-0069 trước cấp lượt sửa, không reset, không cấp thêm bằng ngoại lệ mới. Trần ngoài state do điều phối kiểm tay trước gọi."*
  - Dòng 80 (A2) yêu cầu *"Thử từng trần tại biên và ngay dưới, kể cả finding lặp. Kiểm chính xác event và rc khi dừng có ghi."*
  - Tự tra `.claude/dev/packet_loop.py:3344-3369`: `_xet_dung(state_dir, st, "begin-attempt")` **chỉ** kiểm `attempts_used >= attempts_limit` (`blocked_attempts_exhausted`, `RC_TRAN=3`) và `finding_counts[f] >= same_failure_limit` (`blocked_same_failure`, `RC_TRAN=3`). Nó **không** kiểm `review_rounds_used >= review_rounds_limit` hay `codex_review_calls_used >= codex_review_calls_limit`.
  - Đồng thời ở dòng 3366, `approve` **không bao giờ** kích rescue (`if a.verdict != "approve":`). Do đó một state `accepted` hoàn toàn hợp lệ trên đường mặc định có thể đang ở `review_rounds_used == review_rounds_limit` hoặc `codex_review_calls_used == codex_review_calls_limit` (được duyệt ở đúng vòng/lời gọi cuối).
  - Nếu Executor chỉ tái dùng `_xet_dung(state_dir, st, "begin-attempt")` nguyên trạng, lệnh mở sửa sẽ **vẫn mở lượt `running`, tăng `attempts_used`, xoá `accepted_sha = None`** khi không còn ngân sách vòng review hay lời gọi Codex. Đặc tả cũng không chốt: (i) máy có chặn hai trục đó không, (ii) nếu chặn thì có ghi `blocked_rescue_required` (qua `_vao_rescue`) hay từ chối không ghi để giữ `accepted`, (iii) trục `codex_review_calls` có chỉ áp khi `_la_codex(st)` không, và (iv) quan hệ với `ADR-0069` Q3 (chạm trần thì tách, **không** `nang_tran` như `cmd_record_rescue:1407`).
- **Quét cả lớp:** Đã kiểm đủ cả bốn trục (`attempts`, `same_failure`, `vong_review`, `codex_review_calls`) tại `_xet_dung` (`3344–3369`), `cmd_begin_attempt` (`1089`), `cmd_record_review` (`1273`, `1303`), `cmd_record_codex_call` (`1368–1377`), `cmd_record_rescue` (`1399–1415`).
- **Gợi ý vá cả lớp (§7):**
  - *Vá ở đâu:* `ops/specs/wp2097-r1.md` dòng 59 và A2 (dòng 80).
  - *Vá thế nào:* Chốt bảng hành vi máy cho từng trục trong state khi mở sửa từ `accepted`: `attempts_used >= attempts_limit` và `finding_counts >= same_failure_limit` đi nguyên `_xet_dung` (`blocked`, event cũ, `RC_TRAN=3`); `review_rounds_used >= review_rounds_limit` và `_la_codex(st) and codex_review_calls_used >= codex_review_calls_limit` chọn rõ một trong hai (a) `_vao_rescue` (`blocked`, `ly_do="rescue_required"`, `truc=...`, `blocked_rescue_required`, `RC_TRAN=3`, kèm ghi chú với packet khai `ADR-0069` thì dừng để tách, không dùng `nang_tran`), hoặc (b) từ chối không ghi với `RC_TRAN=3`. Tách rõ các trần ngoài state vẫn là kiểm tay của điều phối ở A2.
  - *Ca test khoá:* Ca biên `review_rounds_used == review_rounds_limit` (và `- 1`), `codex_review_calls_used == codex_review_calls_limit` (và `- 1`) trên cả reviewer `codex` và không phải `codex` (`google_antigravity`), kèm đột biến bỏ từng chốt trục trên đường mở sửa.
  - *Bản vá có thể đẻ ra gì:* Nếu chặn `codex_review_calls` cả với reviewer không phải `codex` sẽ chặn oan — bắt buộc chốt `_la_codex(st)`.

### F3 — `cli-flag-schema-and-event-contract-underspecified` (**P2**)
- **Đường dẫn & dòng:** `ops/specs/wp2097-r1.md:49-53`, `55`, `57`, `79-80` (A1, A2), `86`.
- **Cơ chế:**
  1. **Schema event chưa chốt tên khoá/kiểu:** Dòng 57 nói *"Ghi bổ sung trong event begin_attempt mã lượt cũ, H, loại kiểm và rc"*, dòng 86 cấm đổi schema bền ngoài phần event này, và A1 đòi *"kiểm toàn bộ delta"*, nhưng đặc tả không ấn định tên khoá và kiểu JSON chính xác (ví dụ `rc` phải là `int`, không phải `str`; tên `event` phải giữ nguyên `"begin_attempt"` để consumer như `packet_loop.py:3258` còn nhận; nhánh `begin-attempt` không cờ không thêm khoá `null` thừa).
  2. **Biên cú pháp `--rc-do` và cờ CLI:** Python `int()` nhận cả `01`, `-01`, `1_0`, chữ số Unicode (`١`), và ném `ValueError` khi quá `sys.get_int_max_str_digits()`. Đặc tả chưa chốt mẫu regex chặt (vd `^-?[1-9][0-9]*\Z` ASCII). Ngoài ra `build_parser()` (`packet_loop.py:7826`) đang để mặc định `allow_abbrev=True`, nên đặc tả cần nhắc rõ phải tắt viết tắt trên parser `begin-attempt` và quét `argv` thô (tôn trọng `--` và không nhầm giá trị của cờ khác thành tên cờ).
  3. **Dấu vết `accept`/`approved_pending` còn sót trên state `accepted` giả mạo:** Dòng 55 đòi *"Không mở lại lane ADR-0054 ngủ hay state đã qua accept/human"*, nhưng chưa liệt kê rõ các trường dư phải vắng/`null` (`moc_connector`, `quyet_dinh_p3`, `pending_sha`, `bien_nhan_approve`, `human_acceptance`, sự kiện `event == "accept"` trong `history`) để chặn một state `accepted` bị sửa `luat_adr0054: false`.
  4. **Thiếu bảng `rc` kỳ vọng cho A2:** A2 đòi *"Kiểm rc cụ thể của từng cửa"* nhưng đặc tả chưa gán rõ mã thoát cho từng nhóm lỗi (`RC_ARG=2` cho cú pháp/thiếu/lặp/rút gọn/sai dạng nhóm cờ, `RC_STATE=8` cho sai state/lane/SHA/trường/dấu vết `accept`, `RC_PROVIDER=4` cho sai provider/identity, `RC_TRAN=3` cho chạm trần). Lưu ý: trên nhánh `scoped_syntax` (`packet_loop.py:8136`), `SystemExit(2)` được `_1174_emit("input_rejected")` đổi thành JSON vẫn trả `rc=2` (`_1174_status:4878`).
- **Quét cả lớp:** Đã quét `build_parser` (`7825–7881`), `main` (`8128–8154`), `cmd_begin_attempt` (`1047–1104`), `cmd_record_review` (`1207–1320`), `cmd_accept` (`3161–3189`), `_load` (`675–736`), `_1174_status` (`4870–4880`), và consumer `launcher.py:3440` (dùng `attempt_open`, `attempt_anchor`, `hmac_key` — tương thích).
- **Gợi ý vá cả lớp (§7):**
  - *Vá ở đâu:* `ops/specs/wp2097-r1.md` dòng 49–57 và A1–A2 (dòng 79–80).
  - *Vá thế nào:* Ghim tên khoá/kiểu của phần bổ sung trong event `"begin_attempt"` (giữ nguyên event cũ khi không cờ); ghim regex `^-?[1-9][0-9]*\Z` (ASCII) cho `--rc-do` và quy tắc quét `argv` thô + `allow_abbrev=False`; liệt kê rõ các trường dư của `accept`/`approved_pending`/`human` phải vắng/`null`; thêm ánh xạ `RC_*` ngắn gọn cho từng cửa.
  - *Ca test khoá:* Ca âm cho `01`, `-01`, `1_0`, `١`, `--rc-do` có số quá dài, `--sua`, `--rc-do=1 --rc-do 2`, `--provider --rc-do`, state `accepted` giả có `moc_connector`/`event: accept`/`human_acceptance`, và kiểm exact delta event cho cả nhánh thường lẫn nhánh mở sửa.
  - *Bản vá có thể đẻ ra gì:* Khớp cứng tên khoá trong đặc tả giúp tránh lệch giữa mã và test; chú ý tránh làm `allow_abbrev=False` phá cờ của subcommand cũ khác.

### F4 — `connector-codex-call-count-ambiguity` (**P3**)
- **Đường dẫn & dòng:** `ops/specs/wp2097-r1.md:92`, `ops/specs/wp2097-r1.md:97`.
- **Cơ chế:** Dòng 97 ghi *"Dự kiến 0 lời gọi Codex review độc lập"*, còn dòng 92 vẫn yêu cầu *"connector @codex review"* trên PR. Theo `ADR-0055` và `ADR-0069` Q2, lượt connector `@codex review` vẫn tính vào trục `LỜI GỌI Codex review mã` (trần 5). Viết gọn *"0 lời gọi"* dễ làm phiên điều phối hiểu nhầm tổng lời gọi Codex bằng 0 trước khi gọi connector.
- **Quét cả lớp:** Đã kiểm các dòng 31, 92, 97 của đặc tả với `ADR-0055` và `ADR-0069` Q2.
- **Gợi ý vá cả lớp (§7):** Ghi tách rõ ở dòng 97: 0 lời gọi Codex review độc lập tại máy (reviewer là `google_antigravity`), dự kiến tối thiểu 1 lượt connector `@codex review` trên PR (được tính vào trần Q2 của `ADR-0069`). Ca kiểm: đọc đối chiếu khi r2. Rủi ro: không có.

### F5 — `adr0053-line-budget-tight-headroom` (**P3**)
- **Đường dẫn & dòng:** `ops/specs/wp2097-r1.md:33`.
- **Cơ chế:** Dự kiến *"3 tệp, khoảng 410 dòng thêm"* so với trần `ADR-0053` là 6 tệp / 450 dòng thêm — chỉ còn dư 40 dòng (~9%) cho cả bộ parser chặt, mở lại từ `accepted`, chốt ngân sách (F2), cập nhật `PROTOCOL` §1/§1.1/§4, cập nhật băm `K01`/`K02`, ma trận A1–A4 (`sua2097_*`) và `MUTANTS`.
- **Quét cả lớp:** Đã kiểm cả hai trục `ADR-0053` (số tệp 3 ≤ 6 ổn; số dòng thêm rất sát trần; lưu ý `ADR-0069` Q3 không thay trần kích thước `ADR-0053`).
- **Gợi ý vá cả lớp (§7):** Sau khi cắt phần scoped dương không tới được ở F1, đo lại ước lượng dòng thêm ở r2; nếu sát/vượt 450 thì tổ chức test dạng bảng tham số gọn hoặc xin `nang_tran` đúng luật `ADR-0053` trước khi thi công. Ca kiểm: `git diff --numstat B...T` lúc review mã. Rủi ro: tránh cắt test để ép số dòng.

## Bảng lớp (`ADR-0068` Q1, `PROTOCOL` §8.3)

| class_slug | finding IDs / biểu hiện | mức cao nhất còn mở | nguồn lượt / SHA | cách vá chung | phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `wp1174-scoped-reopen-unreachable-contract` | F1 (3 chỗ: dòng 55, 63, 81) | P1 | L1 / `93923096fe34e19b0013b5b33a95e4d6668b4617` | Xoá hợp đồng dương scoped không tới được trên B; giữ nguyên whitelist `_1174_CORE_WRITES`/`_1174_postimage`; đổi A3 sang bằng chứng mã + ca âm | Đọc lại §Phạm vi state và A3 không còn mâu thuẫn với dòng 55 và khớp `packet_loop.py` trên B |
| `review-budget-exhaustion-unspecified-stop` | F2 (3 chỗ: dòng 55, 59, 80) | P1 | L1 / `93923096fe34e19b0013b5b33a95e4d6668b4617` | Chốt rõ hành vi máy (event, state, `RC_TRAN`, điều kiện `_la_codex`) cho `review_rounds` và `codex_review_calls` khi mở sửa từ `accepted`, tách rõ quan hệ với `ADR-0069` Q3 | Đọc lại dòng 55, 59, A2 nhất quán với `_xet_dung` và `cmd_record_rescue` |
| `cli-flag-schema-and-event-contract-underspecified` | F3 (4 biểu hiện: event schema, `--rc-do`/parser, dấu vết `accept` sót, bảng `rc`) | P2 | L1 / `93923096fe34e19b0013b5b33a95e4d6668b4617` | Ghim tên khoá/kiểu event `"begin_attempt"`, regex ASCII chặt cho `--rc-do`, `allow_abbrev=False` + quét `argv` thô, trường dư `accept`/`human` phải vắng, bảng `RC_*` cho A2 | Đối chiếu đủ bốn mục trên r2 trước khi đóng băng |
| `connector-codex-call-count-ambiguity` | F4 (dòng 92, 97) | P3 | L1 / `93923096fe34e19b0013b5b33a95e4d6668b4617` | Tách đếm review độc lập tại máy và lượt connector `@codex review` theo `ADR-0069` Q2 | Đọc lại dòng 97 trên r2 |
| `adr0053-line-budget-tight-headroom` | F5 (dòng 33) | P3 | L1 / `93923096fe34e19b0013b5b33a95e4d6668b4617` | Cập nhật ước lượng dòng thêm sau khi gọn F1 và/hoặc ghi kế hoạch test gọn/`nang_tran` | Kiểm ước lượng trên r2 và `git diff --numstat B...T` lúc review mã |

- **Tổng kết:** 5 lớp, 5 finding (0 P0, 2 P1, 1 P2, 2 P3 mở).
- **Điểm đạt (đã tự xác minh):**
  - Ba dòng khai đầu (`ADR-0055`, `ADR-0053`, `ADR-0069`) hợp lệ; hai OID land đúng ba phép đo first-parent.
  - Classifier trả `sensitive`, khớp khai báo.
  - Phép thay câu `INV-01` khớp nguyên văn cả §1 (1) lẫn §1.1, đúng hai đơn vị khoá `K01` và `K02`, không đụng `K03`–`K07`, không làm gãy `_K["K02"]` ở `packet_loop_test.py:20937`.
  - Mô tả `void-attempt` sau mở sửa khớp đường mã thật (`cmd_void_attempt:1106-1160`): không hồi sinh `accepted`/`accepted_sha` và lượt kế đi `begin-attempt` thường từ `running`.
  - Mục §4 và `ADR-0072` *Phạm vi hiệu lực* khớp nhau, không viết lại `ADR-0072`.
  - Phạm vi E5, không tự đóng băng, miễn `K6,K7` và `D2` neo đúng SHA khi có SHA thật đều khớp `ADR-0060`/`ADR-0067`.

## Phán quyết

Còn 2 P1 (`F1`, `F2`) và 1 P2 (`F3`) mở trên `93923096fe34e19b0013b5b33a95e4d6668b4617`, chưa đủ điều kiện approve đặc tả trước đóng băng (yêu cầu 0 P0, P1, P2 mở theo `ADR-0060` M1). Cần lập revision mới sửa đủ `F1`–`F3` (và khuyến nghị chốt luôn `F4`–`F5`).

KET_LUAN: changes_requested
