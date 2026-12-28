### Nhận diện phiên review & kết quả preflight

- **Vai trò:** Reviewer đặc tả độc lập, chỉ đọc (`wp2096` r1, lượt 1 — chưa có finding lượt trước nên chưa áp mục đối chiếu 4 nhãn).
- **Identity:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (cài đặt phiên hiển thị `Gemini Helium (High)`; chưa có phép đo model ID độc lập từ trong sandbox).
- **`base_sha` (B):** `a293b7523678249992cc41f59f61cef786804068`
- **`reviewed_sha` (T):** `e10282e97a81c78e8a579a5af5f3c3be71412994` (tree: `0ae9109a8329db24ab30aa1aecd8095b6c3930ed`)
- **SHA-256 `ops/specs/wp2096-r1.md`:** `1853f72280c88cfb800939bbdae6b693e5c4bf545f3ba91c30c9f3c6d2a9d91b` (khớp prompt).
- **Phân loại Windows theo đúng thứ tự `ADR-0060` M3 (trên diff `B..T` = duy nhất `ops/specs/wp2096-r1.md`):**
  1. PR thuộc làn lưu trữ M8? **Không** (`ops/specs/**` nằm ngoài làn lưu trữ).
  2. `required` (chạm tệp script/workflow/mã, chứa từ khoá nền trong tệp mã, hoặc khai `windows: required`)? **Không**.
  3. `not_required` (mọi tệp là `*.md` hoặc trong `docs/**`, `ops/land/**`, `ops/reviews/**`, `ops/specs/**` và không phải tệp mã)? **Có** → **dừng ở bước 3: `not_required`**.
  *(Ghi chú: write set thi công dự kiến `docs/PROTOCOL_DA_PHIEN.md` + `docs/adr/0073-lease-24-gio.md` cũng dừng ở bước 3 → `not_required`.)*

### Phần tự đo vs chỉ đọc log

- **Tự đo (chỉ đọc trên clone T, không mạng, không sửa tệp):**
  - `git rev-parse HEAD` = `e10282e97a81c78e8a579a5af5f3c3be71412994`, `HEAD^{tree}` = `0ae9109a8329db24ab30aa1aecd8095b6c3930ed`, `git status --short` rỗng.
  - `git diff --stat B T`: `ops/specs/wp2096-r1.md | 105 +` (1 tệp, 13.560 byte, `CRLF=0`, kết thúc bằng LF).
  - `git diff --check B T`: `rc=0`.
  - SHA-256 `ops/specs/wp2096-r1.md`: `1853f72280c88cfb800939bbdae6b693e5c4bf545f3ba91c30c9f3c6d2a9d91b`.
  - `docs/adr/0073*`: chưa tồn tại tại T (ADR lớn nhất hiện tại là `0072`).
  - `ops/lease_publish.py::_tinh_lop_tu_write_set(['docs/PROTOCOL_DA_PHIEN.md', 'docs/adr/0073-lease-24-gio.md'])` = `sensitive`.
  - Hai mốc khai `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: có tệp ở OID (`rc=0`), vắng ở `^1` (`rc=128`), đều thuộc `first-parent` của B (`True`).
  - Đọc toàn văn [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md), [diff.txt](local-review), [evidence.txt](local-review), [THE_VONG_VA_REVIEW.md](../../../../../docs/THE_VONG_VA_REVIEW.md), [CONTEXT.md](../../../../../CONTEXT.md), [CLAUDE.md](../../../../../CLAUDE.md), các mục liên quan của [PROTOCOL_DA_PHIEN.md](../../../../../docs/PROTOCOL_DA_PHIEN.md) (§1, §1.1, §2, §3.1–§3.3, §4, §5, §5.1, §8, §8.3, §10.1–§10.2.4, §11–§13.2, §20), các ADR `0028`, `0053`, `0055`, `0056`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`, và các mã cổng liên quan ([lease_publish.py](../../../../../ops/lease_publish.py), [packet_loop.py](../../../../../.claude/dev/packet_loop.py), [kiem_dong_wp_gate.py](../../../../../ops/kiem_dong_wp_gate.py), [ops-publish-lease.yml](../../../../../.github/workflows/ops-publish-lease.yml), [wp929-r1-g1-claude.yaml](../../../../../ops/leases/wp929-r1-g1-claude.yaml)).
- **Chỉ đọc log (`evidence.txt`) / chưa tự đo (do giới hạn lệnh & không mạng):**
  - `doctrine-scan` (`rc=0`, 21 tệp, 0 chỗ chép), `adr-song` (`rc=0`, 71/71), `preflight.py` trên B (`rc=0`) — chỉ đọc từ `evidence.txt`, không tự chạy lại.
  - `ai-dang-giu` toàn kho trên `refs/heads/*` hiện tại (đòi fetch/mạng) — chưa tự đo.
  - Bảy đơn vị khoá trong `packet_loop.py::INV_KHOA_PROTOCOL` (§1, §1.1, §8, §8.3, §12): xác nhận qua mã nguồn `INV_KHOA_PROTOCOL` và `ADR-0068` Q3 không khoá §4, §13.1 hay §20 (lưu ý `doctrine-scan` vẫn cấm đặt mã `INV-NN` trên dòng bảng ngoài §1.1 tại [packet_loop.py](../../../../../.claude/dev/packet_loop.py#L1802)).

---

### Các finding (đã quét cả lớp trên toàn đặc tả)

#### F1 — `fencing-after-early-release-gap` (**P1**)
- **Vị trí:** [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L66) (`Sau nhả`), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L74) (bảng thay thế `ADR-0028 đoạn đầu`), liên quan dòng 57 và 87 (`A3`).
- **Cơ chế:** Hàng `ADR-0028 đoạn đầu` chỉ ghi *"Tách nhả tự nguyện hợp lệ khỏi hết hạn và thu hồi làm stale. Giữ fencing **khi hết hạn thật hoặc thu hồi**"*. Mục `Sau nhả` chỉ ghi *"chỉ kết thúc quyền ghi. Không tăng generation ngay, không đánh stale PR vì lần rút hạn này. Muốn sửa tiếp phải có lease thế hệ mới."* Đối chiếu [0028-stale-generation-va-retention.md](../../../../../docs/adr/0028-stale-generation-va-retention.md#L5-L7), đặc tả không khẳng định rõ rằng sau **nhả tự nguyện**:
  1. `heartbeat`, `push` mã mới và `handoff` mang generation/lease cũ **vẫn bị từ chối** (cùng lớp fencing quyền ghi như `ADR-0028`), và
  2. xử lý thế nào nếu sau khi đã nhả sớm mà head PR vẫn đổi (vi phạm cam kết ngừng ghi hoặc race với bên đã nhận write set).
  Tạo lỗ hổng hai cách đọc trên đúng quy tắc `sensitive` sửa `ADR-0028`, và `A3` chưa có phản chứng cho fencing sau nhả sớm.
- **Cách vá cả lớp:** Tách tường minh trong cả dòng 66 và hàng `ADR-0028 đoạn đầu` (dòng 74): (i) **fencing quyền ghi** (từ chối `heartbeat`, `push`, `handoff` của lease/generation cũ) áp cho **cả** nhả tự nguyện lẫn hết hạn/thu hồi; (ii) chỉ **tăng generation ngay, đánh `stale` PR và cấm merge head nguyên vẹn** được tách khỏi nhả tự nguyện. Bổ sung xử lý nếu head đổi sau nhả sớm (vô hiệu review/CI/duyệt cũ, dừng merge, đối soát/cấp generation mới). Bổ sung ca kiểm vào `A3`.

#### F2 — `waiver-syntax-and-scope-mismatch` (**P1**)
- **Vị trí:** [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L100).
- **Cơ chế:** Dòng 100 ghi *"Chỉ thị miễn nguyên văn tại Issue. Windows CI và đo Windows, full mutant audit, CI hậu merge là owner_waived. Khi có SHA thật ghi mien_cong K6,K7 trên PR và D2 trên Issue neo commit merge, kèm nguồn và nguyên văn."* Có ba lỗi cùng lớp khớp sai `ADR-0060` *Quyền miễn của chủ kho* và [packet_loop.py](../../../../../.claude/dev/packet_loop.py#L3493-L3515):
  1. **Sai cú pháp `mien_cong`:** `_MIEN_RE` đòi đúng `mien_cong: <NEO40> <mã,…> — <lý do>` (có `:`, `<NEO40>` riêng cho dòng PR, gạch dài `—` em-dash, trong comment của chủ kho đọc qua `_dong_chu_kho`). Một dòng sai dạng làm `_doc_mien_cong` trả `({}, True)` và **vô hiệu toàn bộ lời miễn trong comment ấy**.
  2. **Phạm vi `D2` rộng hơn "CI hậu merge":** Tại [packet_loop.py](../../../../../.claude/dev/packet_loop.py#L4413-L4415), `D2` gộp cả `landed is True`, bốn mốc `moc_10_2_2`, `nghiem_thu` và `ci_master.conclusion == "success"`. Miễn `D2` miễn luôn ba vế còn lại, nhưng đặc tả không ghi nghĩa vụ kiểm tay bắt buộc các vế không thuộc "CI hậu merge".
  3. **Miễn `K6,K7` thừa theo M3/M9 & thiếu nguồn chỉ thị miễn:** Write set `docs/**` theo `ADR-0060` M3 bước 3 là Windows `not_required` và theo M9 không bắt buộc `full_mutant_audit` (theo `PROTOCOL §10.2.3`, `windows: <head> mien` chỉ đọc khi Windows `required`; miễn mốc đạt/không đòi tạo `MIỄN-THỪA`). Câu *"nguyên văn tại Issue"* chưa dẫn URL comment hay trích nguyên văn để xác minh khi đóng băng đặc tả.
- **Cách vá cả lớp:** Rà toàn bộ lời miễn trong đặc tả theo đúng `ADR-0060` *Quyền miễn của chủ kho* và `PROTOCOL §10.2.3`: dẫn URL comment/nguyên văn chỉ thị miễn của chủ kho; ghi đúng mẫu `mien_cong: <HEAD40> ... — <lý do>` / `mien_cong: <MERGE40> D2 — <lý do>` (không ghi `K6,K7` nếu M3/M9 đã không bắt buộc); và với miễn `D2`, nêu rõ mọi vế ngoài `ci_master` (`landed`, `nghiem_thu`, `moc_10_2_2`) vẫn phải kiểm tay và đọc lại khớp.

#### F3 — `early-release-publisher-workflow-and-format` (**P2**)
- **Vị trí:** [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L45), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L61), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L85), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L87).
- **Cơ chế:**
  1. **Tự kích hoạt `ops-publish-lease.yml`:** [ops-publish-lease.yml](../../../../../.github/workflows/ops-publish-lease.yml#L42-L46) và dòng 182 chạy trên mọi `push` vào `ops/**` sửa `ops/leases/*.yaml|*.yml` (`--diff-filter=ACM`). Khi đẩy commit rút hạn lên chính nhánh lease, workflow vẫn chạy `kiem-github`: lease đã có dấu bot sẽ đi nhánh `bo_qua_han=True` → `rc=9` (bỏ qua, comment cũ giữ nguyên); lease **chưa từng có dấu bot** sẽ bị chặn đỏ `rc=8` (*"lease đã hết hạn"*). Đặc tả viết *"Không dùng đường cấp lease mới để đăng lease quá hạn"* mà không nêu tiền điều kiện lease đã có dấu đăng, kết quả dự kiến `rc=9`, hay quy tắc cấm dùng dấu bỏ-qua-CI (`CLAUDE.md`).
  2. **Thiếu định dạng UTC nghiêm & tên trường `leased_at_utc`:** `cmd_kiem_dong_wp` D4 ([packet_loop.py](../../../../../.claude/dev/packet_loop.py#L4423)) và `_d5_lease_until` ([packet_loop.py](../../../../../.claude/dev/packet_loop.py#L4263)) chỉ nhận `%Y-%m-%dT%H:%M:%SZ` (khác `_doc_han` của `lease_publish.py` vốn nhận `+00:00`/phân giây). Dòng 45 cũng chưa gọi tên trường `leased_at_utc` (dùng tại [lease_publish.py](../../../../../ops/lease_publish.py#L462), [kiem_dong_wp_gate.py](../../../../../ops/kiem_dong_wp_gate.py#L568), [wp929-r1-g1-claude.yaml](../../../../../ops/leases/wp929-r1-g1-claude.yaml#L73)) và chưa nêu xử lý khi `leased_at_utc` lệch thời điểm trong quyết định cấp.
  3. **Ràng buộc `D5` và xung đột metadata `rut_han`:** `_d5_nha_that` ([packet_loop.py](../../../../../.claude/dev/packet_loop.py#L4291-L4310)) đòi `han_sau < han_truoc`, `han_sau <= luc_commit + 20m` (`D5_DUNG_SAI_RUT_HAN`) và `han_sau <= now`. Đặc tả chưa nêu rõ điều kiện `han_sau < han_truoc`, và chưa chốt lý do/URL quyết định nhả sớm chỉ ghi ở biên nhận Issue (commit *"chỉ rút cả hai hạn"*) hay được thêm khối `rut_han:` như tiền lệ [wp929-r1-g1-claude.yaml](../../../../../ops/leases/wp929-r1-g1-claude.yaml#L77-L84).
- **Cách vá cả lớp:** Khoá chuẩn `YYYY-MM-DDTHH:MM:SSZ` cho `leased_at_utc`, `lease_until`, `lease_expires_at_utc` và thời điểm rút hạn; nêu rõ `leased_at_utc` phải khớp quyết định cấp; mô tả rõ hành vi `ops-publish-lease.yml` trên push rút hạn (tiền điều kiện đã có dấu bot, chấp nhận `rc=9`, không dùng dấu bỏ-qua-CI, dừng nếu chưa có dấu bot); ghi rõ `han_sau < han_truoc`, `han_sau <= luc_commit` (tương thích `D5_DUNG_SAI_RUT_HAN`) và nơi duy nhất lưu lý do/URL quyết định.

#### F4 — `spec-missing-clock-and-trigger-definitions` (**P2**)
- **Vị trí:** [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L51), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L53), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L57), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L59), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L61), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L66).
- **Cơ chế:** Trái với tiêu chí dòng 83 (*"Mỗi hàng phải cho đúng một kết quả, thiếu căn cứ hay có hai đáp án đều đỏ"*), còn năm điểm biên chưa đơn trị:
  1. **"Lần tiến triển thật gần nhất"** (dòng 51): mới loại trừ *"heartbeat trống"*, chưa có danh sách đóng sự kiện nào **được** đặt lại đồng hồ 360 phút.
  2. **"Người xác nhận" khoảng treo** (dòng 53): không cấm Executor tự xác nhận khoảng treo của chính mình.
  3. **Mốc UTC bắt đầu cửa sổ *"chỉ chờ liên tục quá 30 phút"*** (dòng 57): chưa neo vào sự kiện cụ thể (kết thúc gate cuối, đủ M6/bỏ draft hay mốc vào chờ duyệt có chứng cứ), khiến biên `30 phút` vs `30 phút + 1 giây` tại `A3` không chấm đơn trị được.
  4. **Quy chế `Comment ghi hộ` (`ADR-0067`) cho quyết định nhả sớm** (dòng 59): chỉ nói *"Chỉ chủ kho quyết định riêng trên Issue"*, chưa nêu rõ có chấp nhận `Quyết định chủ kho — ghi hộ` theo `ADR-0067` hay bắt buộc comment trực tiếp từ chủ kho (lưu ý `INV-19`).
  5. **Điều kiện thoát trạng thái *"dừng cả hai bên"* khi công bố/đọc lại dở dang** (dòng 61) và **rủi ro hiểu nhầm ở câu *"xử lý conflict"* sau nhả sớm** (dòng 66): câu *"xử lý conflict, chạy lại gate theo §5.1"* đứng ngay sau *"Chỉ merge head nguyên vẹn không cần lease ghi mới"* — cần viết tường minh rằng xử lý conflict làm đổi head **buộc cấp lease thế hệ mới, review/CI/duyệt lại** (và khi bên chờ đã merge phần write set giao nhau thì kích hoạt #2 của §5.1 luôn trúng, bắt buộc chạy lại gate).
- **Cách vá cả lớp:** Đóng đủ năm điểm biên bằng quy tắc đơn trị ngay trong mục `Đồng hồ`, `Nhả sớm` và `Sau nhả`.

#### F5 — `spec-acceptance-coverage-gap` (**P2**)
- **Vị trí:** [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L85-L88) (`A1`–`A4`).
- **Cơ chế:** Bốn mục nghiệm thu thiếu ca phản chứng/đột biến trực tiếp cho các quy tắc chính trong đặc tả:
  - **A1:** thiếu ca `leased_at_utc` lệch quyết định cấp, định dạng UTC sai chuẩn D4/D5, và worker cũ thử heartbeat/push/handoff sau hết hạn thật/thu hồi (`ADR-0028`).
  - **A2:** thiếu ca **hai khoảng treo chồng lấn** (đo vế *"trừ hợp... không trừ hai lần"* dòng 51 và đột biến trừ hai lần), ca phân biệt *"Windows đang chạy kiểm"* với *"chờ máy Windows"*, và ca Executor tự xác nhận khoảng treo / heartbeat trống.
  - **A3:** thiếu ca nhả sớm khi **chỉ chờ Windows**, ca Executor chưa/không đồng ý ngừng ghi, ca fencing sau nhả sớm (heartbeat/push/handoff cũ), ca xử lý conflict làm đổi head, và ca lease chưa có dấu bot khi đẩy commit rút hạn.
  - **A4:** thiếu ca kiểm điều kiện `D5` của commit rút hạn (`han_sau < han_truoc`, `han_sau <= luc_commit + 20m`, `han_sau <= now`, định dạng `%Y-%m-%dT%H:%M:%SZ`) và ca *"công bố dở dang"* phải dừng cả hai bên.
- **Cách vá cả lớp:** Bổ sung từng ca dương/âm và đột biến tương ứng vào `A1`–`A4` để mọi quy tắc bắt buộc đều có phép kiểm phủ hai chiều.

#### F6 — `spec-minor-consistency-and-metadata` (**P3**)
- **Vị trí:** [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L37), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L41), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L61), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L88), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L98), [wp2096-r1.md](../../../../../ops/specs/wp2096-r1.md#L103).
- **Cơ chế:**
  1. Dòng 98 lên lịch `connector @codex review`, trong khi dòng 103 ghi *"Dự kiến 0 lời gọi Codex review độc lập"* — theo [0055-tran-loi-goi-codex-len-muoi.md](../../../../../docs/adr/0055-tran-loi-goi-codex-len-muoi.md#L18) và `ADR-0069` Q2, lượt connector cũng tính vào trục lời gọi Codex; nên ghi rõ *"0 lượt offline + ≥1 lượt connector"*.
  2. Dòng 37 & 88 chưa nêu rõ có cập nhật cột `trạng thái` của 5 dòng cũ (`ADR-0028`, `ADR-0056`, `ADR-0060`, `ADR-0067`, `ADR-0070`) trong bảng §20 và mẫu YAML lease tại §4 ([PROTOCOL_DA_PHIEN.md](../../../../../docs/PROTOCOL_DA_PHIEN.md#L356-L357) hiện thiếu `leased_at_utc` và `lease_expires_at_utc`). *(Lưu ý khi thi công: không đặt `INV-01` trong dòng bảng nào ngoài §1.1 để tránh đỏ `doctrine-scan`.)*
  3. Dòng 41 chưa chốt rõ comment ghi hai SHA land của điều phối chỉ là hồ sơ truy vết (hiệu lực tính từ commit land thứ hai trên `first-parent master`) hay là công tắc kích hoạt.
  4. Dòng 41 & 61 chưa nêu mốc/tiêu chí cụ thể cho *"cách xem lại"* `ADR-0073` (mới nêu các đại lượng ghi lại).
- **Cách vá cả lớp:** Đồng bộ các chi tiết đếm lời gọi connector, phạm vi cập nhật §4/§20, mốc hiệu lực chuyển tiếp và tiêu chí xem lại trong bản revision tiếp theo.

---

### Bảng lớp (ADR-0068 Q1)

| `class_slug` | Biểu hiện / finding ID | Mức cao nhất còn mở | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `fencing-after-early-release-gap` | F1 (dòng 66, 74, 87) | **P1** | lượt 1 / `e10282e97a81c78e8a579a5af5f3c3be71412994` | Tách rõ fencing quyền ghi (luôn giữ) khỏi `stale`/tăng generation; quy định xử lý head đổi sau nhả sớm | Đối chiếu `ADR-0028`, mục `Sau nhả` và ca phản chứng trong `A3` |
| `waiver-syntax-and-scope-mismatch` | F2 (dòng 100) | **P1** | lượt 1 / `e10282e97a81c78e8a579a5af5f3c3be71412994` | Chuẩn hoá mẫu `mien_cong:` khớp `_MIEN_RE`, dẫn URL nguyên văn chỉ thị miễn, bỏ `K6,K7` thừa hoặc nêu điều kiện M3/M9, khoá kiểm tay phần còn lại của `D2` | Kiểm regex `_MIEN_RE` và đối chiếu `ADR-0060` M3/M9 + `packet_loop.py` D2 |
| `early-release-publisher-workflow-and-format` | F3 (dòng 45, 61, 85, 87) | **P2** | lượt 1 / `e10282e97a81c78e8a579a5af5f3c3be71412994` | Khoá `YYYY-MM-DDTHH:MM:SSZ` và `leased_at_utc`, mô tả rõ hành vi `ops-publish-lease.yml` (`rc=9`/chưa có dấu bot/cấm bỏ-qua-CI), ràng buộc `han_sau < han_truoc` và vị trí ghi `rut_han` | Đối chiếu `ops-publish-lease.yml`, `lease_publish.py`, `packet_loop.py` D4/D5 |
| `spec-missing-clock-and-trigger-definitions` | F4 (dòng 51, 53, 57, 59, 61, 66) | **P2** | lượt 1 / `e10282e97a81c78e8a579a5af5f3c3be71412994` | Đóng định nghĩa tiến triển thật, người xác nhận khoảng treo, mốc bắt đầu 30 phút, quy chế comment ghi hộ, lối thoát dở dang và conflict đổi head | Kiểm từng tình huống biên chỉ còn đúng một đáp án |
| `spec-acceptance-coverage-gap` | F5 (dòng 85–88) | **P2** | lượt 1 / `e10282e97a81c78e8a579a5af5f3c3be71412994` | Bổ sung ca âm/dương và đột biến hai chiều vào `A1`–`A4` cho mọi vế luật mới | Bảng ánh xạ 1–1 quy tắc ↔ ca phản chứng/đột biến |
| `spec-minor-consistency-and-metadata` | F6 (dòng 37, 41, 61, 88, 98, 103) | **P3** | lượt 1 / `e10282e97a81c78e8a579a5af5f3c3be71412994` | Ghi rõ connector `@codex review` trong đếm lời gọi, phạm vi cập nhật §4/§20, mốc hiệu lực và tiêu chí xem lại | Đọc đối chiếu §4, §20, `ADR-0055`/`0069` và dòng 41/61/98/103 |

- **Tổng hợp:** 6 lớp, 6 finding (0 P0, 2 P1, 3 P2, 1 P3).
- **Trạng thái:** `reviewed_sha: e10282e97a81c78e8a579a5af5f3c3be71412994` — chưa đạt điều kiện approve (còn 2 P1 và 3 P2 mở).

KET_LUAN: changes_requested
