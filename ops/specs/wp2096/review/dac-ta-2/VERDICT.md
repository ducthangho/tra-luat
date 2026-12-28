### Nhận diện & Preflight

- **Vai trò:** Reviewer đặc tả độc lập, chỉ đọc (`wp2096` r1, lượt 2 — trước đóng băng, chưa lease, chưa thi công).
- **Identity:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (cài đặt phiên hiển thị `Gemini Helium (High)`; chưa có phép đo model ID độc lập từ trong shell).
- **`base_sha` (B):** `a293b7523678249992cc41f59f61cef786804068`
- **`reviewed_sha` (T):** `ad42d8492eaf050299eb562607cd8a44d74ca894` (`tree`: `2deefb55eab092504ebc4c6b19ec9c12537dcbee`)
- **SHA-256 `ops/specs/wp2096-r1.md`:** `226ccd433492458e89fdb94534f60dac9fd4a634f9e81b7db0bd9ff144cb153e` (khớp prompt).
- **Phân loại Windows theo đúng thứ tự `ADR-0060` M3 (trên diff `B..T` gồm `ops/specs/wp2096-r1.md`, `ops/specs/wp2096/review/dac-ta-1/VERDICT.md`, `ops/specs/wp2096/review/verdict_lop/dac_ta-1.json`):**
  1. PR thuộc làn lưu trữ M8? **Không** (`ops/specs/**` nằm ngoài làn lưu trữ).
  2. `required` (chạm tệp mã/script/workflow, thêm/sửa từ khóa nền trong tệp mã, hoặc khai `windows: required`)? **Không**.
  3. `not_required` (mọi tệp là `*.md` hoặc trong `docs/**`, `ops/land/**`, `ops/reviews/**`, `ops/specs/**` và không phải tệp mã)? **Có** → **dừng ở bước 3: `not_required`**.
  *(Write set thi công dự kiến `docs/PROTOCOL_DA_PHIEN.md` và `docs/adr/0073-lease-24-gio.md` cũng dừng ở bước 3: `not_required`.)*

### Phần tự đo vs chỉ đọc log / chưa đo

- **Tự đo (chỉ đọc trên `T`, không mạng, không sửa tệp):**
  - `git rev-parse HEAD` = `ad42d8492eaf050299eb562607cd8a44d74ca894`; `HEAD^{tree}` = `2deefb55eab092504ebc4c6b19ec9c12537dcbee`; `git status --short` rỗng.
  - `git diff --check B T` (`rc=0`); `git diff --stat B T`: 3 tệp, 315 dòng thêm.
  - `ops/specs/wp2096-r1.md`: 116 dòng, 18.745 byte, `crlf=0`, kết thúc bằng LF, SHA-256 `226ccd433492458e89fdb94534f60dac9fd4a634f9e81b7db0bd9ff144cb153e`.
  - Hai mốc khai `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: có tệp tại OID, thiếu ở `^1`, đều nằm trên `first-parent` của `B`. `docs/adr/0073*` chưa tồn tại tại `T`.
  - Đối chiếu trực tiếp mẫu dòng `mien_cong:` ở dòng 111 với `_MIEN_RE` (`.claude/dev/packet_loop.py:3493`) sau khi thay `<HEAD40>`/`<MERGE40>` bằng 40 hex và bỏ dấu in đậm: cả hai khớp `True` (có dấu `—` U+2014).
  - Đọc toàn văn `ops/specs/wp2096-r1.md`, `diff.txt`, `evidence.txt`, `ops/specs/wp2096/review/dac-ta-1/VERDICT.md`, `ops/specs/wp2096/review/verdict_lop/dac_ta-1.json`, `docs/THE_VONG_VA_REVIEW.md`, `CONTEXT.md`, `CLAUDE.md`, các mục liên quan của `docs/PROTOCOL_DA_PHIEN.md` (§1, §1.1, §4, §5, §5.1, §12, §13.1, §20), ADR `0028`, `0055`, `0056`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`, và các đoạn mã liên quan ở `.claude/dev/packet_loop.py`, `ops/lease_publish.py`, `.github/workflows/ops-publish-lease.yml`, `ops/leases/wp929-r1-g1-claude.yaml`.
  - Kiểm `INV_KHOA_PROTOCOL` (`.claude/dev/packet_loop.py:1740`): bảy đơn vị khoá không nằm ở §4, §13.1 hay §20.
- **Chỉ đọc log (`evidence.txt`) / chưa tự đo:**
  - `doctrine-scan` (`rc=0`, 21 tệp, 0 chỗ chép), `adr-song` (`rc=0`, 71/71), `preflight.py` trên `B` (`rc=0`): chỉ đọc từ `evidence.txt`, không chạy lại.
  - `ai-dang-giu` trên `refs/heads/*` hiện tại và nội dung trực tiếp trên Issue `#2096` (đòi mạng, kể cả việc xác nhận chỉ thị miễn nằm ở thân Issue hay comment riêng `#issuecomment-…`): chưa đo được.

---

### ĐỐI CHIẾU LƯỢT TRƯỚC (so `e10282e97a81c78e8a579a5af5f3c3be71412994` → `ad42d8492eaf050299eb562607cd8a44d74ca894`)

Lưu ý nhỏ về đường dẫn trong prompt: tệp verdict máy đọc thực tế nằm tại `ops/specs/wp2096/review/verdict_lop/dac_ta-1.json` (đúng quy ước `ADR-0069` Q5).

| ID | `class_slug` | Mức r1 | Nhãn | Bằng chứng tự đo tại `T` |
|---|---|---|---|---|
| `F1` | `fencing-after-early-release-gap` | P1 | **ĐÃ VÁ THẬT** | `ops/specs/wp2096-r1.md:69` (`Sau nhả`) tách tường minh fencing quyền ghi (*"Từ chối mọi heartbeat, push, handoff từ lease đã nhả"*) khỏi việc tăng generation/đánh `stale`, và chốt xử lý khi head đổi (*"dừng merge, đối soát và cấp generation mới trước khi sửa, làm hết hiệu lực review, CI và duyệt cũ"*). Dòng 77 (`ADR-0028 đoạn đầu`) khẳng định chặn cả ba thao tác trong cả ba trường hợp. Dòng 94 (`A3`) bổ sung ca kiểm fencing và đổi head do conflict. |
| `F2` | `waiver-syntax-and-scope-mismatch` | P1 | **ĐÃ VÁ THẬT** | `ops/specs/wp2096-r1.md:107-111` trích nguyên văn chỉ thị chủ kho và dẫn Issue `#2096`; phân loại M3/M9 trước để tránh `MIỄN-THỪA` (không miễn thừa khi không bắt buộc); cả hai mẫu `mien_cong:` đều khớp `_MIEN_RE` (dấu `:`, `<HEAD40>`/`<MERGE40>`, em-dash `—` U+2014, ghi rõ bỏ in đậm khi đăng); với `D2`, bắt buộc kiểm tay `landed == true`, đủ bốn mốc `moc_10_2_2` và `nghiem_thu` khớp M8, thiếu thì chặn đóng. `A4` dòng 95 kiểm miễn sai neo và miễn `D2` thiếu mốc M8. *(Lưu ý xác minh khi đóng băng: nếu chỉ thị trên `#2096` nằm trong comment chứ không phải thân Issue thì ghi thêm `#issuecomment-…`.)* |
| `F3` | `early-release-publisher-workflow-and-format` | P2 | **ĐÃ VÁ THẬT** | Dòng 45 khóa chuẩn `YYYY-MM-DDTHH:MM:SSZ` cho cả ba trường (`leased_at_utc`, `lease_until`, `lease_expires_at_utc`) và mốc rút hạn, nêu `leased_at_utc` phải bằng thời điểm quyết định cấp. Dòng 63 chốt lý do/URL/UTC chỉ lưu tại biên nhận Issue (không ghi khối `rut_han:` vào YAML). Dòng 65 nêu tiền điều kiện đã có dấu bot đăng thành công (tránh `rc=8` ở `kiem-github`), giữ kích hoạt `ops-publish-lease.yml` không bỏ CI, đọc lại run với `kiem-github` dự kiến `rc=9`, và khóa `han_sau < han_truoc`, `han_sau <= luc_commit`, `han_sau <= now` (khớp và chặt hơn `D5_DUNG_SAI_RUT_HAN`). Đã đối chiếu `ops/lease_publish.py:1236,1390-1407` xác nhận nhánh có dấu bot gọi `kiem(..., bo_qua_han=True)` rồi trả `rc=9`. |
| `F4` | `spec-missing-clock-and-trigger-definitions` | P2 | **ĐÃ VÁ THẬT** | Dòng 53 đóng danh sách sự kiện đặt lại đồng hồ 360 phút và khóa chỉ `Dispatcher` độc lập với `Executor` mới xác nhận/đọc lại mốc treo trên Issue. Dòng 61 neo mốc bắt đầu >30 phút vào giá trị muộn nhất giữa gate cuối kết thúc, đủ M6 + bỏ draft, và mốc xác nhận vào chờ duyệt (gián đoạn thì tính lại). Dòng 63 chốt rõ không nhận ghi hộ cho quyền nhả sớm (comment trực tiếp từ chủ kho). Dòng 65 đóng lối thoát khi công bố/đọc lại dở dang. Dòng 69 chốt conflict cần sửa phải cấp thế hệ mới và review/CI/duyệt lại, còn tệp giao đã merge trúng kích hoạt 2 của §5.1. |
| `F5` | `spec-acceptance-coverage-gap` | P2 | **ĐÃ VÁ THẬT** | `ops/specs/wp2096-r1.md:92-95` bổ sung đủ ca dương/âm và đột biến hai chiều cho mọi quy tắc mới: `A1` (`leased_at_utc` sai, sai dạng UTC, từ chối 3 thao tác sau hết hạn/thu hồi); `A2` (chồng lấn `[0,20]` & `[10,30]` chỉ trừ 30 phút, Windows đang đo vs chờ máy, tự xác nhận, heartbeat rỗng, tiến triển đủ/thiếu bằng chứng); `A3` (chỉ chờ Windows, thiếu đồng ý dừng, ghi hộ, thiếu dấu bot, fencing sau nhả, conflict đổi head không cấp mới, kích hoạt 2); `A4` (`han_sau == han_truoc`, sau commit, ngoài 20 phút D5, sau giờ đo, sai mẫu UTC, `rc=9`/`rc=8`, công bố dở dang, miễn sai neo, miễn `D2` thiếu mốc M8). |
| `F6` | `spec-minor-consistency-and-metadata` | P3 | **ĐÃ VÁ THẬT** | Dòng 37 ghi rõ phạm vi cập nhật §4 (mẫu lease thêm `leased_at_utc`, `lease_expires_at_utc`), §13.1, §20 (cập nhật cột trạng thái cả 5 ADR và thêm 1 dòng ADR mới). Dòng 41 chốt mốc hiệu lực ngoại lệ là commit thứ hai trên `first-parent master` (comment điều phối chỉ để truy vết) và định lượng tiêu chí xem lại sau 28 ngày. Dòng 114 ghi rõ 0 lượt Codex offline + ≥1 lượt connector cho PR mã, tính theo `ADR-0052`, `0055`, `0069`. |

### Quét lỗi mới và toàn lớp trên `T`

- Đã rà toàn bộ các câu sửa đổi và ngữ cảnh liên quan tại `ops/specs/wp2096-r1.md` (dòng 1–116): không phát hiện finding mới mức P0–P3.
- Ghi nhận nhất quán nội bộ: dòng 103–105 (selftest đầy đủ sau approve theo `ADR-0072` Q1; sau merge chỉ test tập trung) khớp với dòng 109 (vòng vá, review và sau merge chỉ chạy test tập trung); dòng 63 cấm ghi hộ riêng cho quyền nhả sớm không mâu thuẫn với dòng 111 dùng nhãn ghi hộ cho chỉ thị miễn của kế hoạch CI bản sửa 2.

---

### Bảng lớp (`ADR-0068` Q1)

| `class_slug` | Finding ID | Trạng thái | Mức cao nhất còn mở | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `fencing-after-early-release-gap` | `F1` | `dong` | `null` | lượt 1 / `e10282e9…` → lượt 2 / `ad42d849…` | Tách fencing quyền ghi (luôn giữ) khỏi `stale`/tăng generation; khóa xử lý head đổi sau nhả | Đối chiếu dòng 69, 77, 94 với `ADR-0028` |
| `waiver-syntax-and-scope-mismatch` | `F2` | `dong` | `null` | lượt 1 / `e10282e9…` → lượt 2 / `ad42d849…` | Chuẩn hóa `_MIEN_RE`, trích nguyên văn + nguồn, phân loại M3/M9 trước, kiểm tay phần còn lại của `D2` | Khớp regex `_MIEN_RE` và đối chiếu `packet_loop.py:3493,4413` |
| `early-release-publisher-workflow-and-format` | `F3` | `dong` | `null` | lượt 1 / `e10282e9…` → lượt 2 / `ad42d849…` | Khóa chuẩn UTC nghiêm, `leased_at_utc`, dấu bot trước push, `rc=9`/không bỏ CI, ràng buộc D5 và biên nhận Issue | Đối chiếu `ops-publish-lease.yml`, `lease_publish.py:1236,1390`, `packet_loop.py:4263,4291` |
| `spec-missing-clock-and-trigger-definitions` | `F4` | `dong` | `null` | lượt 1 / `e10282e9…` → lượt 2 / `ad42d849…` | Đóng 5 điểm biên về tiến triển, xác nhận treo, mốc 30 phút, cấm ghi hộ nhả sớm, lối thoát dở dang và conflict đổi head | Kiểm từng tình huống biên còn đúng một đáp án (dòng 53, 61, 63, 65, 69) |
| `spec-acceptance-coverage-gap` | `F5` | `dong` | `null` | lượt 1 / `e10282e9…` → lượt 2 / `ad42d849…` | Bổ sung ca dương/âm và đột biến hai chiều cho `A1`–`A4` | Ánh xạ 1–1 quy tắc ↔ ca phản chứng tại dòng 85–95 |
| `spec-minor-consistency-and-metadata` | `F6` | `dong` | `null` | lượt 1 / `e10282e9…` → lượt 2 / `ad42d849…` | Đồng bộ đếm connector, phạm vi §4/§20, mốc hiệu lực và tiêu chí xem lại 28 ngày | Đối chiếu dòng 37, 41, 114 với `PROTOCOL` §4/§20 và `ADR-0055`/`0069` |

- **Tổng hợp:** 6 lớp, 0 lớp còn mở (**0 P0, 0 P1, 0 P2, 0 P3 mở**; 6/6 finding lượt trước `ĐÃ VÁ THẬT`).
- **Phán quyết:** `reviewed_sha: ad42d8492eaf050299eb562607cd8a44d74ca894` — đủ điều kiện approve đặc tả đề xuất `wp2096` r1 trước đóng băng (chưa cấp lease, chưa thi công, chưa merge).

KET_LUAN: approve
