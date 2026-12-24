VERDICT: changes_requested

## Thông tin đối tượng review

- **Đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md` (Issue #1899, commit nền `1ce4261aae2255d78a7ae82432626bac7285f592`).
- **SHA-256 đặc tả (như được giao):** `5e44ef8f9f4e7b163609a4a603df26e5469a44b35189d7ebb813b01eb641fb39` *(reviewer chỉ đọc, không chạy lệnh terminal nên **không tự tính băm**).*
- **Bề mặt thực tế:** `google_antigravity` / họ model `gemini` / chỉ đọc trong kho được giao.

---

## Bảng lớp (ADR-0060, ADR-0068)

Ghi chú phân loại slug:
- Dùng lại đúng 5 slug mục 9 đặc tả khi cùng cơ chế: `loi-phep-do-thanh-dat`, `bang-chung-kiem-trong`, `ca-khong-do-dau-ra-hop-dong`, `huong-dan-goi-agent-khong-dong-bo`, `hoan-tac-cach-ly-thieu-trang-thai`.
- Mở 3 slug mới cho các lớp còn mở có cơ chế thật sự khác mục 9:
  - `lo-vai-va-danh-tinh-hai-cong`: lỗ hổng hợp đồng hành vi ở hai cổng sản phẩm (`ops/lease_publish.py`, `.claude/dev/packet_loop.py`) khi kiểm vai, bộ bốn, state và đường `init`/`record-lease` cũ.
  - `cong-bien-nhan-luong-ngu-va-ho-canon`: nhầm luồng sống với luồng `ADR-0054` đã đóng băng bởi `ADR-0062` và lỗi `KeyError` (traceback) trong `_du_dieu_kien_approve`.
  - `thieu-dong-bo-protocol-va-luat-quan-tri`: thiếu đồng bộ tài liệu/luật quản trị giữa đặc tả, `docs/PROTOCOL_DA_PHIEN.md`, `ADR-0041`, `ADR-0045`, `ADR-0067` và `soan-spec` L7.
- Mở 2 slug cho 2 lớp kiểm độc lập đã sạch: `pham-vi-1174-va-ho-canon-doi-goi2` và `chuan-muc-dau-tep-va-khoa-adr0068`.
- *(Lưu ý kỹ thuật cho khối JSON cuối cùng: theo `_vl_noi_tai` ở `.claude/dev/packet_loop.py:7709-7710`, ở `luot: 1` với `doi_chieu: []`, trường JSON `bang_lop` chỉ được chứa tập lớp có finding; các lớp sạch trình bày tại bảng Markdown này và mục "Đã kiểm và sạch".)*

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Mọi đường vào của cổng lease và máy trạng thái phải chặn `deepseek` khỏi vai reviewer, chặn mượn họ `deepseek`, không cho lease/state `deepseek` thiếu bộ bốn hoặc lách §2.3/Q8, và trả đúng mã thoát ở §2.4. | 16 | `S01`, `S02` | `mo` | `P1` |
| `cong-bien-nhan-luong-ngu-va-ho-canon` | Mọi cổng biên nhận được khai đang cưỡng chế (§2.5(h), §2.5(k), P09) phải thật sự chạy trên luồng mặc định sau `ADR-0062`, không tự mâu thuẫn, và thoát có kiểm soát mã `11` (không traceback) trên mọi biên nhận hỏng/lệch họ. | 7 | `S03` | `mo` | `P1` |
| `loi-phep-do-thanh-dat` | Mọi ca nghiệm thu và đột biến ở §6.1–§6.3 phải chạy được trên hạ tầng test của đúng tệp đó, ca âm không bị chốt khác chặn hộ, và đột biến phải giết đúng vế đích bằng assertion của ca. | 25 | `S04` | `mo` | `P2` |
| `bang-chung-kiem-trong` | Tiêu chí đếm chuỗi ở §6.4 và lời khai "0 cổng" ở §2.5(k) phải tuân thủ `soan-spec` L3 và L6(c)/(e): đếm theo từng vị trí, có lệnh tái lập + đột biến, và đo đủ 6 vị trí cổng của §20 protocol. | 9 | `S05` | `mo` | `P2` |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Đặc tả phải cập nhật đủ mọi vị trí bị tác động trong `docs/PROTOCOL_DA_PHIEN.md`, chốt quan hệ với `ADR-0041`/`ADR-0045`, và khai đủ hệ quả E5 (`ADR-0067`) cùng dữ kiện mang theo khi hỏi E2 (`soan-spec` L7). | 12 | `S06`, `S07` | `mo` | `P2` |
| `pham-vi-1174-va-ho-canon-doi-goi2` | Lời khai §4 về `_1174_*`, tác động thêm `HO_CANON` trên nhánh có biên nhận, và việc hoãn `launcher.py`/`bien_nhan_v2.py` sang gói 2 phải khớp đúng mã nền và không vỡ mã ngoài write set. | 8 | — | `sach` | — |
| `chuan-muc-dau-tep-va-khoa-adr0068` | Dòng khai trần đầu tệp, write set, phân lớp `sensitive`/`windows`, số đếm A1 và phạm vi sửa §2.6 phải khớp `soan-spec`, `ADR-0053`, `ADR-0055`, `ADR-0060`, `ADR-0068` (không chạm 7 đơn vị khoá K01–K07). | 11 | — | `sach` | — |
| `ca-khong-do-dau-ra-hop-dong` | Các ca hành vi §6.1–§6.2 đi qua giao diện lệnh thật (`check`, `init`, `record-lease`, `begin-attempt`, `status`, `record-review`) thay vì kiểm nội bộ giả lập. | 24 | — | `sach` | — |
| `huong-dan-goi-agent-khong-dong-bo` | Không sửa skill/adapter gọi agent trong gói 1 (hoãn sang gói 2 theo Q6). | 4 | — | `sach` | — |
| `hoan-tac-cach-ly-thieu-trang-thai` | Không mở vùng cách ly hay trạng thái tạm mới cần hoàn tác. | 2 | — | `sach` | — |

---

## Chi tiết từng finding

### `S01` — `P1` — `lo-vai-va-danh-tinh-hai-cong`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:27`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:49-61`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:67-74`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:132-138`.
- **Cơ chế hỏng cụ thể:** Áp trực tiếp §2.1–§2.4 lên cấu trúc hiện hành của `ops/lease_publish.py` phát sinh 4 cửa lọt/lệch mã trên cùng lớp danh tính & vai của cổng lease:
  1. **Lệch mã thoát (8 thay vì 10) và thiếu chữ `deepseek` khi `reviewer: deepseek` nằm trên lease `role: reviewer`:** Với lease `role: reviewer`, `provider: human` (hoặc `claude`/`codex`/`google_antigravity`) nhưng khai kèm `reviewer: deepseek`, hai chốt kiểm khớp ở `ops/lease_publish.py:195-196` (`"reviewer không khớp provider human"`) và `ops/lease_publish.py:227-228` (`"reviewer không khớp provider của lease reviewer"`) chặn sớm bằng `RC_NOI_DUNG` (`8`) và không nêu chữ `deepseek`, trái §2.2 #4 và bảng §2.4 (`10`, thông báo phải nêu `deepseek`).
  2. **Lọt kiểm `executor: deepseek` và §2.3 qua lease thiếu `provider` hoặc có `role` rỗng/lạ:** `ops/lease_publish.py:183` suy `provider = lease.get("provider") or lease.get("executor")`. Nếu chốt §2.3 kiểm `lease.get("provider") == "deepseek"` hoặc chỉ chạy khi `role == "executor"`, thì lease legacy khai `executor: deepseek` không có `provider` sẽ lọt §2.3; ngược lại lease có `provider: claude`, `role: ""` (hoặc `role: land_operator`), `executor: deepseek` đi vào nhánh `else:` ở `ops/lease_publish.py:234-237`, không kích kiểm khớp (vì dòng 235 chỉ chạy khi `role == "executor"`) rồi bị dòng 237 ghi đè `executor = provider` (`claude`), bỏ qua hoàn toàn `executor: deepseek`.
  3. **Hai bẫy suy diễn bộ bốn làm lọt thiếu `executor_*` trên lease `role: reviewer` có `executor: deepseek`:**
     - Với reviewer `human`, `_kiem_executor_khai_voi_human_reviewer` (`ops/lease_publish.py:157-164`) chỉ gọi `_kiem_capability_khai(..., required=True)` cho `executor == "google_antigravity"`; nhánh `else:` gọi với `required=False`, còn nhánh AG dùng `family not in MODEL_FAMILIES` vốn sẽ từ chối `deepseek` (vì §2.1 #3 giữ `MODEL_FAMILIES` ở 3 họ). Nếu đặc tả không nêu rõ nhánh `required=True` riêng cho `deepseek` tách khỏi `MODEL_FAMILIES`, lease human reviewer thiếu `executor_model_family`/`executor_execution_surface`/`executor_transport` sẽ lọt `rc=0` (hoặc L03 đỏ oan).
     - Với reviewer không phải `human`, `ops/lease_publish.py:230` tính `executor_family = declared_executor_family or PROVIDER_FAMILIES.get(executor)` và `ops/lease_publish.py:260` kiểm `not effective`. Khác `google_antigravity` (`PROVIDER_FAMILIES` là `None`), `deepseek` có họ cố định là `"deepseek"`, nên `effective` luôn truthy ngay cả khi `declared_executor_family` vắng! Mở rộng dòng 260 theo kiểu AG (`actor in ("google_antigravity", "deepseek") and not effective`) sẽ **không** bắt được lease reviewer thiếu `executor_model_family` (L06).
  4. **Lỗ hổng Q8 trên lease `role: reviewer`:** Q8 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:27`) chốt *"reviewer là Antigravity, có người đọc lại trước merge"*. §2.3 #7 chỉ ràng buộc `reviewer: google_antigravity` trên lease **executor** `deepseek`, còn §2.1 #2 và L02/L03 chỉ thử AG và `human` nhưng không có điều khoản cấm lease `role: reviewer` với `provider: claude` hoặc `provider: codex` kèm `executor: deepseek`. Làm đúng đặc tả hiện tại cho phép cấp lease reviewer `claude`/`codex` cho `executor: deepseek` với `rc=0`, trái Q8.
- **Bằng chứng:** `ops/lease_publish.py:121-131`, `ops/lease_publish.py:151-164`, `ops/lease_publish.py:183`, `ops/lease_publish.py:195-196`, `ops/lease_publish.py:207-237`, `ops/lease_publish.py:254-261`; `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:27`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:49-61`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - Trong §2.1–§2.3 của đặc tả, định nghĩa một quy tắc duy nhất cho mọi actor (`provider`, `executor`, `reviewer`) ở đầu kiểm danh tính của `ops/lease_publish.py`: (a) chặn `reviewer == "deepseek"` với `RC_LOP` (`10`) + nêu `"deepseek"` **trước** mọi chốt `"reviewer không khớp provider"`; (b) chuẩn hoá phép suy actor để không bao giờ ghi đè/bỏ sót `executor: deepseek` khi `provider` vắng hoặc `role` khác `"executor"`, đồng thời tách rõ một hằng nhóm bắt buộc khai đủ bộ bốn (kiểm trên `declared`, không kiểm trên `effective`, và kiểm họ bằng hàm riêng `ho_hop_le(provider, family)` thay vì gộp vào `MODEL_FAMILIES`); (c) làm rõ Q8 cho lease `role: reviewer` có `executor: deepseek`: chỉ nhận `provider in ("google_antigravity", "human")` (từ chối `claude`/`codex` bằng `RC_LOP = 10` nêu `"deepseek"`), hoặc nêu tường minh nếu chủ kho cho phép ngoại lệ.
  - *Rủi ro có thể đẻ ra:* Đặt kiểm `reviewer == "deepseek"` quá sớm trước kiểm kiểu/rỗng có thể làm thay đổi mã `8` của các trường rỗng ở ca cũ — cần đặt ngay sau vòng chuẩn hoá alias và kiểm actor rỗng (`ops/lease_publish.py:173-182`).
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Bổ sung 4 vế vào §6.1: (i) lease `role: reviewer` (`provider: human` và `provider: claude`) có `reviewer: deepseek` ⇒ `rc=10` + `"deepseek"`; (ii) lease không có `provider`, `executor: deepseek`, `role: ""` ⇒ `rc=10` + `"deepseek"`, và lease `provider: claude`, `role: ""`, `executor: deepseek` ⇒ bị chặn; (iii) L06 xác nhận cả `executor_model_family` vắng trên lease reviewer AG (đã có `PROVIDER_FAMILIES["deepseek"] == "deepseek"`) ⇒ `rc=8`; (iv) lease `role: reviewer`, `provider: claude`, `executor: deepseek`, đủ `executor_*` ⇒ `rc=10` + `"deepseek"`.
  - *Đột biến:* (a) Dời kiểm `reviewer == "deepseek"` xuống sau dòng 195/227; (b) đổi kiểm thiếu `executor_model_family` của `deepseek` từ `not declared` sang `not effective`; (c) bỏ vế cấm `role: reviewer` khác AG/`human` cho `executor: deepseek` — mỗi đột biến làm đỏ đúng vế tương ứng của ca.

---

### `S02` — `P1` — `lo-vai-va-danh-tinh-hai-cong`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:39`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:49-60`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:67-72`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:118`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:158-160`.
- **Cơ chế hỏng cụ thể:** Trên `.claude/dev/packet_loop.py`, máy trạng thái còn 4 đường hở khiến chính P06 và bảng §2.4 vỡ trên nền `master` thật (sau `ADR-0062`):
  1. **`_load` bỏ qua `_nc_hop_le` trên mọi state hiện hành (`luat_adr0054: False`):** `_apply_lease_ref` (`packet_loop.py:2879`) ghi `ngu_canh_lease` kể cả khi `luat_adr0054` là `False`. Sau `ADR-0062`, `_che_do_0054` (`packet_loop.py:2743-2763`) luôn trả `False` trên `master` thật. Nhưng `_load` ở `.claude/dev/packet_loop.py:699` chỉ gọi `_nc_hop_le` khi `st.get("luat_adr0054") is True`: `(st.get("luat_adr0054") is not True or _nc_hop_le(st["ngu_canh_lease"]))`. Hệ quả: trên state thật do `record-lease --lease-ref` tạo ra, lệnh `status` (P06) bỏ qua `_nc_hop_le`, nên `ngu_canh_lease.reviewer.provider == "deepseek"` và AG mượn `model_family: "deepseek"` đều thoát **`rc=0`** thay vì `rc=8`!
  2. **`_load` không kiểm `st["reviewer"]` và không kiểm danh tính trong `executor_identity`/`reviewer_identity`:** Dòng `.claude/dev/packet_loop.py:685` chỉ kiểm `st["executor"] in PROVIDERS`, không kiểm `st["reviewer"] in PROVIDERS` hay `st["reviewer"] != "deepseek"`; vòng kiểm identity ở `.claude/dev/packet_loop.py:671-674` chỉ kiểm `reviewer == "codex"`. Do đó state có `st["reviewer"] == "deepseek"`, hoặc `st["executor_identity"]` có AG mượn họ `deepseek`, đều lọt `status` (`rc=0`).
  3. **`_nc_hop_le` không ghép cặp `provider ↔ model_family` và không bắt buộc `surface`/`transport` cho `deepseek`:** `.claude/dev/packet_loop.py:2714-2728` chỉ kiểm `nc[v]["provider"] in PROVIDERS` và `nc[v]["model_family"] in MODEL_FAMILIES` độc lập nhau, đồng thời cho phép `execution_surface`/`transport` bằng `None`. Đặc tả (§2.1 #2–#3, §2.2 #4) không chỉ ra phải ghép cặp `provider == "deepseek" ⇔ model_family == "deepseek"` và từ chối `None` ở `execution_surface`/`transport` cho `deepseek` (và AG) ngay trong `_nc_hop_le`.
  4. **Đường `init` + `record-lease` cũ lách hoàn toàn §2.3 trái bảng §2.4:** Bảng §2.4 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:69-70`) khai vi phạm §2.3 ở máy trạng thái đi *"qua cổng lease, mã 7"*, và §1 dòng 39 khẳng định điều kiện mới có hiệu lực ở cả hai nơi. Thực tế, `cmd_init` (`.claude/dev/packet_loop.py:783-846`) cho phép `--executor deepseek --reviewer claude` (hoặc `codex`), và nhánh cũ của `cmd_record_lease` (`.claude/dev/packet_loop.py:988-1021`, dùng `--lease-id/--granted-by/--evidence/--expires-utc`) không gọi `ops/lease_publish.py`, không đòi `du_kien_dong_them`, `chi_dinh_executor` hay `reviewer == google_antigravity`, cho phép packet `deepseek` đi thẳng tới `accepted` (`rc=0`).
- **Bằng chứng:** `.claude/dev/packet_loop.py:121-133`, `.claude/dev/packet_loop.py:671-705`, `.claude/dev/packet_loop.py:783-795`, `.claude/dev/packet_loop.py:976-1021`, `.claude/dev/packet_loop.py:2714-2728`, `.claude/dev/packet_loop.py:2743-2763`, `.claude/dev/packet_loop.py:2876-2884`; `docs/PROTOCOL_DA_PHIEN.md:325`; `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:39`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:69-70`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:158`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - Trong §2.1–§2.4 của đặc tả, quy định gom phép kiểm danh tính state/ngữ cảnh lease về một vị từ dùng chung trong `.claude/dev/packet_loop.py` (`_kiem_cap_provider_ho_va_surface` / `_nc_hop_le`), gọi từ `_load` **mỗi khi `st.get("ngu_canh_lease") is not None`** (không phụ thuộc `luat_adr0054`), kiểm luôn `st["reviewer"] in PROVIDERS and st["reviewer"] != "deepseek"` và cặp provider–family trong `executor_identity`/`reviewer_identity`; đồng thời chốt rõ với `executor == "deepseek"`: hoặc `cmd_init` đòi `--reviewer google_antigravity` và `cmd_record_lease` từ chối đường cũ bắt dùng `--lease-ref` (rc 7/4), hoặc nếu cố ý giữ đường cũ thì thu hẹp lời khai ở §1, §2.4 và ghi rõ vào §10 `chua_do_duoc`.
  - *Rủi ro có thể đẻ ra:* Bật `_nc_hop_le` khi `luat_adr0054 is False` sẽ bắt mọi fixture test cũ có `ngu_canh_lease` cố tình dựng dở dang trên nhánh `luat_adr0054=False` — khi thi công cần chạy toàn bộ `packet_loop_test.py` để xác minh không có fixture hợp lệ nào lưu `ngu_canh_lease` rỗng/sai lược đồ.
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Dựng state từ `record-lease --lease-ref` trên nền `master` thật (`luat_adr0054 == False`, có `ngu_canh_lease`), thử `status` khi (a) `ngu_canh_lease.reviewer.provider = "deepseek"`, (b) `ngu_canh_lease.executor` là AG khai `model_family: "deepseek"`, (c) `ngu_canh_lease.executor` là `deepseek` nhưng `execution_surface: None`, (d) `st["reviewer"] = "deepseek"` ⇒ cả 4 phải trả `rc=8`; cộng ca `init --executor deepseek --reviewer claude` (hoặc `record-lease` đường cũ với `deepseek`) kiểm đúng quyết định chặn đã chọn.
  - *Đột biến:* Giữ điều kiện `st.get("luat_adr0054") is not True or _nc_hop_le(...)` ở `_load`; bỏ kiểm ghép cặp `provider ↔ model_family` trong `_nc_hop_le`; bỏ chặn `st["reviewer"] == "deepseek"` trong `_load` — từng đột biến phải làm đỏ đúng vế tương ứng của ca trên.

---

### `S03` — `P1` — `cong-bien-nhan-luong-ngu-va-ho-canon`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:85`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:87`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:109`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:161-163`.
- **Cơ chế hỏng cụ thể:** Có ba đứt gãy nối nhau xoay quanh §2.5(h), §2.5(k) và ca P09:
  1. **Nhánh `record-review` mã `11` không chạy trên `master` hiện hành sau `ADR-0062`:** `cmd_record_review` (`.claude/dev/packet_loop.py:1249`) chỉ gọi `_du_dieu_kien_approve` khi `_pending_human_lane(st)` (`.claude/dev/packet_loop.py:1168-1183`) trả `True` — tức `st.get("luat_adr0054") is True` hoặc giao dịch scoped WP1174. Trên `master` thật, `ADR-0054` đã bị đóng băng vĩnh viễn bởi `ADR-0062` (`docs/PROTOCOL_DA_PHIEN.md:325`, `docs/PROTOCOL_DA_PHIEN.md:1770`, `.claude/dev/packet_loop.py:2743-2763`), nên `luat_adr0054` luôn là `False`. Do đó, đi tiếp P07 tới `reviewing` rồi gọi `record-review --verdict approve --bien-nhan ...` trên nền thật **không chạy** `_du_dieu_kien_approve`, bỏ qua `--bien-nhan`, trả **`rc=0`** và chuyển packet thẳng sang **`accepted`** (`.claude/dev/packet_loop.py:1280`). Lời khai ở §2.5(h) (*"Trước đó cổng biên nhận chưa biết họ `deepseek`, nên `record-review` từ chối, mã 11"*) chỉ đúng trong kho giả mở khoá `ADR-0054`, không đúng trên luồng vận hành thực tế (cổng thật đang chặn biên nhận `cross_approved` họ `deepseek` trên `master` là `ops/bien_nhan_v2.py:768-773` với mã thoát **`1`**).
  2. **Uncaught `KeyError: 'deepseek'` (`rc=1`, traceback thô) trong `_du_dieu_kien_approve`:** Ngay cả khi chạy trên nhánh ngủ `luat_adr0054=True` (hoặc kịch bản P09 dựng kho giả `ADR-0054`), `.claude/dev/packet_loop.py:2929` định nghĩa `ho = lambda vai: HO_CANON[nc[vai]["model_family"]]` (với `HO_CANON` cố ý không có `"deepseek"` ở `.claude/dev/packet_loop.py:2569`), và dòng `.claude/dev/packet_loop.py:2949` đánh giá `("ho-executor", bool(ho_exec) and ho_exec == ho("executor"))` **nằm ngoài** khối `try/except` (chỉ bọc dòng 2933–2937). Với biên nhận khai họ `deepseek`, `bnv._giai_ho_model_executor(d)` trả `""` nên `bool(ho_exec)` short-circuit che mất lỗi và ra mã `11`. Nhưng nếu biên nhận cho lease `deepseek` khai bất kỳ họ hợp lệ nào (như `claude`, `gpt`, `gemini` — đúng kịch bản giả mạo/nhầm họ executor!), `bool(ho_exec)` là `True` ⇒ `HO_CANON["deepseek"]` ném **`KeyError: 'deepseek'`**, tiến trình sập mã `1` kèm traceback thô, vi phạm trực tiếp yêu cầu *"11, state giữ nguyên từng byte, không traceback"* của P09 và bất biến I4 của `packet_loop.py`.
  3. **Tự mâu thuẫn giữa §2.5(h) và §2.5(k):** §2.5(h) (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:85`) và P09 (`:161-163`) khẳng định `record-review` cưỡng chế điều `h` bằng mã `11`, nhưng ngay 2 dòng sau đó §2.5(k) (`:87`) lại ghi điều `h` có *"0 cổng lúc land"*.
- **Bằng chứng:** `.claude/dev/packet_loop.py:1168-1183`, `.claude/dev/packet_loop.py:1249`, `.claude/dev/packet_loop.py:1280`, `.claude/dev/packet_loop.py:2569`, `.claude/dev/packet_loop.py:2743-2763`, `.claude/dev/packet_loop.py:2929-2959`; `ops/bien_nhan_v2.py:768-773`; `docs/PROTOCOL_DA_PHIEN.md:325`, `docs/PROTOCOL_DA_PHIEN.md:1770`; `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:85`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:87`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:161-163`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - Sửa cả tài liệu lẫn hành vi quy định cho `_du_dieu_kien_approve`:
    1. Trong §2.5(h) và §2.5(k), nói đúng sự thật sau `ADR-0062`: trên luồng hiện hành, cổng biên nhận chặn `cross_approved` cho họ `deepseek` là `ops/bien_nhan_v2.py` (mã `1`, chưa nhận họ `deepseek` cho tới gói 2), còn nhánh `record-review` (mã `11`) chỉ chạy trên đường có biên nhận `ADR-0054`/scoped; gỡ mâu thuẫn *"0 cổng"* ở §2.5(k) cho điều `h` bằng cách tách rõ cổng hiện có (`bien_nhan_v2.py`) với phần kỷ luật (*"không cấp lease trước khi gói 2 land"* = 0 cổng cấp lease).
    2. Trong §2/§5 cho `.claude/dev/packet_loop.py`, yêu cầu đổi `ho = lambda vai: HO_CANON.get(nc[vai]["model_family"], "")` (không tra `[]` trực tiếp ngoài `try/except`) để mọi biên nhận cho lease `deepseek` — kể cả biên nhận khai họ `claude`/`gpt`/`gemini` — đều thoát sạch mã `11`, giữ nguyên state, không traceback.
    3. Trong P09 (§6.2), khai rõ P09 dựng ngữ cảnh đường có biên nhận (luồng `ADR-0054`) để khoá `_du_dieu_kien_approve`, hoặc bổ sung vế kiểm biên nhận khai họ `claude` trên lease `deepseek` (chặn `KeyError`), và bổ sung phép kiểm đối chiếu với `ops/bien_nhan_v2.py` (chỉ đọc, không sửa tệp đó) nếu muốn đo trực tiếp điều `h` trên đường mặc định.
  - *Rủi ro có thể đẻ ra:* Nếu sửa `HO_CANON.get(...)` trả `""`, cần bảo đảm `bool(ho_exec) and ho_exec == ho("executor")` vẫn `False` khi cả hai vế cùng rỗng — `bool(ho_exec)` đã chặn sẵn trường hợp `"" == ""`.
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* P09 gồm hai vế trên đường `_pending_human_lane`: (i) biên nhận khai họ `deepseek` ⇒ `rc=11`, state nguyên byte, không traceback; (ii) biên nhận cho cùng lease `deepseek` nhưng khai họ `claude` (họ hợp lệ của `bien_nhan_v2`) ⇒ `rc=11`, `"ho-executor"` trong thông báo, state nguyên byte, không traceback.
  - *Đột biến:* Giữ nguyên `HO_CANON[nc[vai]["model_family"]]` (tra `[]` trực tiếp) ⇒ vế (ii) văng `KeyError` (`rc=1`, có traceback), làm đỏ ngay ca P09.

---

### `S04` — `P2` — `loi-phep-do-thanh-dat`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:125`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:136`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:142-147`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:158-160`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:165-166`.
- **Cơ chế hỏng cụ thể:** Bảng nghiệm thu §6.1–§6.2 và quy tắc §6.3 chứa 5 lỗi thiết kế phép đo/đột biến khiến ca không chạy được theo đúng yêu cầu hoặc đột biến không giết được ca bằng đúng lý do:
  1. **P08 + §6.3 bất khả thi theo hạ tầng `MUTANTS` của `packet_loop_test.py`:** P08 (`:160`) đòi đột biến *"cổng lease bỏ gọi hàm điều kiện"* (sửa `ops/lease_publish.py`), còn §6.3 (`:166`) bắt đăng ký *"theo cơ chế sẵn có của từng tệp test"*. Nhưng trong `.claude/dev/packet_loop_test.py`, `_moc_khop_sai` (`packet_loop_test.py:678-693`) và `_phan_loai_dot_bien` (`packet_loop_test.py:4320-4326`) chỉ chấp nhận đúng 2 tệp nguồn là `packet_loop.py` và `packet_loop_test.py` (qua `MUTANTS_NHAM_TEST`). Hơn nữa `_verify_lease_ref` (`packet_loop.py:2792-2796`) chạy bản `ops/lease_publish.py` trích từ `refs/remotes/origin/master` qua `_canon`, không chạy tệp trên đĩa. Vì vậy không thể đăng ký đột biến sửa `ops/lease_publish.py` vào `MUTANTS` của `packet_loop_test.py`.
  2. **L12 bị chốt capability/family chặn hộ `rc=8` thay vì `rc=10`:** Luật chung §6 (`:125`) bắt dựng mỗi ca âm từ lease hợp lệ (L01) bằng cách *"đổi đúng một điều"*. L01 bắt buộc mang `reviewer: google_antigravity` cùng bộ ba `reviewer_model_family: gemini`, `reviewer_execution_surface: antigravity`, `reviewer_transport: machine/local` (`ops/lease_publish.py:242-248`). Nếu L12 chỉ đổi `reviewer: claude` (hoặc bỏ `reviewer`) mà giữ các trường `reviewer_*` của AG, `_kiem_capability_khai` (`ops/lease_publish.py:246-248`) và kiểm khớp họ (`ops/lease_publish.py:257-259`) sẽ thoát **`rc=8`** trước khi tới chốt `deepseek` (`rc=10`) — trừ khi chốt §2.3 chạy trước kiểm `reviewer_*` hoặc đặc tả cho phép L12 đổi đồng bộ bộ `reviewer_*` của `claude` (hay bỏ kèm khi bỏ `reviewer`).
  3. **L13 không giết được đột biến `"bỏ deepseek khỏi bảng provider"` hoặc sai luật dựng fixture:**
     - Nếu dựng L13 từ L01 (`provider: deepseek`, đổi `granted_by: deepseek`), đột biến bỏ `deepseek` khỏi `PROVIDERS` làm hỏng cả vế dương L01 và làm L13 thoát `rc=8` (`"provider không hợp lệ"`, `ops/lease_publish.py:206`) trước khi chạm chốt `granted_by` (`ops/lease_publish.py:1132`).
     - Nếu dựng L13 từ lease `claude` (khác L01), chốt `NGUOI_CO_THAM_QUYEN` ngay sau (`ops/lease_publish.py:1138`) vẫn trả **`rc=4`** cho `granted_by: deepseek`! Để đột biến giết được L13, đặc tả phải chỉ rõ dựng từ lease non-`deepseek` (L14) **và** assert nguyên cụm `"là tên một provider"` (chứ không chỉ mã `4` + chữ `"deepseek"`).
  4. **L15 dựa vào tiền đề kiến trúc ngầm chưa đặc tả và §6.3 mơ hồ với cơ chế đột biến của `ops/lease_publish_test.py`:** Đặc tả (`:145-147`) khẳng định *"thiếu L15 thì `t191` đỏ"*, nhưng `_liet_ke_chot_kiem` (`ops/lease_publish_test.py:10772-10774`, `:10786-10815`) chỉ nhìn thấy lời gọi `_kiem_*` trực tiếp trong thân `kiem()`, **không** nhìn thấy chốt đặt bên trong `_kiem_provider_identity`. §2 và §5 không hề quy định phải gọi hàm `_kiem_deepseek(lease)` trực tiếp trong `kiem()`; nếu người thi công đặt §2.3 bên trong `_kiem_provider_identity` thì `t191` vẫn xanh dù thiếu L15. Ngoài ra, trong `ops/lease_publish_test.py`, catalog `t139` khoá cứng mẫu số `106` (`ops/lease_publish_test.py:7408-7409`: `103 giết / 3 sống`) còn các ca mới dùng đột biến cục bộ riêng — câu *"đăng ký theo cơ chế sẵn có"* ở §6.3 không nêu rõ phải dùng cơ chế nào (hoặc có sửa mẫu số `t139` hay không).
  5. **Đột biến chưa phủ đủ các vế của L06, P06 và P07:**
     - L06 (`:136`) thử 6 ca (bỏ từng trường `executor_model_family`, `executor_execution_surface`, `executor_transport` trên cả AG reviewer lẫn human reviewer), nhưng chỉ có 1 đột biến cho `executor_model_family`, bỏ ngỏ 4 ca `surface`/`transport` (nhất là nhánh `required=True` cho human reviewer ở S01).
     - P06 (`:158`) có 3 vế (`0; 8; 8`), nhưng chỉ nêu 2 đột biến (*"bỏ vế reviewer; bỏ vế nhận `deepseek`"*), thiếu đột biến khoá vế 3 (*"Antigravity họ `deepseek` bị từ chối"*).
     - P07 (`:159`) có 4 vế (`0; 2; 2; 8`), nhưng chỉ nêu 1 đột biến cho vế 4, 3 vế đầu không có đột biến riêng hoặc ánh xạ sang đột biến nào.
- **Bằng chứng:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:125`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:136`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:142-147`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:158-166`; `.claude/dev/packet_loop_test.py:678-693`, `.claude/dev/packet_loop_test.py:4320-4326`; `.claude/dev/packet_loop.py:2792-2796`; `ops/lease_publish.py:206`, `ops/lease_publish.py:242-259`, `ops/lease_publish.py:1132-1143`; `ops/lease_publish_test.py:7408-7409`, `ops/lease_publish_test.py:10772-10815`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - Chỉnh trọn §6.1–§6.3 theo cùng một chuẩn đo đột biến:
    - Với **P08**: đổi đột biến sang tầng `packet_loop.py` (vd: bỏ lời gọi `lease_publish check` ở `_verify_lease_ref` để đăng ký được trong `MUTANTS` của `packet_loop_test.py`), hoặc ghi rõ kiểm đột biến `ops/lease_publish.py` trong repo fixture `origin/master` của riêng P08 (ngoài `MUTANTS`).
    - Với **L12**: quy định rõ hoặc chốt §2.3 chạy trước kiểm `reviewer_*`, hoặc fixture L12 dựng từ L01 thay đồng bộ bộ `reviewer` + `reviewer_*` của `claude` (và bỏ `reviewer_*` khi bỏ `reviewer`) để không bị chốt `rc=8` chặn hộ.
    - Với **L13**: chỉ rõ dựng từ lease `claude` (L14) và kiểm nguyên thông điệp `"là tên một provider"`.
    - Với **L15 & §6.3**: chốt rõ trong §5/§6.1 rằng chốt §2.3 là một hàm `_kiem_*` gọi trực tiếp từ thân `kiem()` (nên `t191` mới thật sự bắt buộc L15), và nêu rõ quy ước đăng ký đột biến của `ops/lease_publish_test.py` (chạy cục bộ trong ca mới, không tự ý đổi hằng mẫu số `106` của `t139` — hoặc ghi tường minh tăng mẫu số `t139`).
    - Bổ sung đủ đột biến theo từng vế cho **L06** (thêm đột biến bỏ `required=True` cho `executor_execution_surface`/`executor_transport` ở cả hai nhánh reviewer), **P06** (thêm đột biến nới ghép cặp AG–`deepseek` trong `_nc_hop_le`), và **P07** (bổ sung đột biến cho 3 vế `begin-attempt` hoặc chỉ rõ ràng buộc tới `_check_runtime_identity`).
  - *Rủi ro có thể đẻ ra:* Thay đổi thứ tự kiểm `reviewer_*` trước/sau §2.3 có thể làm đổi mã trả về khi lease `deepseek` vừa sai reviewer vừa khai `reviewer_model_family` sai — cần cố định rõ thứ tự ưu tiên trong §2.4.
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Chạy đủ các ca chỉnh sửa L06, L12, L13, L15, P06, P07, P08 cùng `case_moc_dot_bien_phai_khop_DUNG_MOT_CHO` (`packet_loop_test.py:689`) và `t191` (`lease_publish_test.py:10786`).
  - *Đột biến:* Nới kiểm `L13` chỉ còn check `rc == 4` (không check `"là tên một provider"`), hoặc đặt đột biến sửa `ops/lease_publish.py` vào `MUTANTS` của `packet_loop_test.py` ⇒ tương ứng L13 để sống đột biến `PROVIDERS`, và `case_moc_dot_bien_phai_khop_DUNG_MOT_CHO` lập tức báo đỏ.

---

### `S05` — `P2` — `bang-chung-kiem-trong`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:87`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:174-176`.
- **Cơ chế hỏng cụ thể:** Đặc tả vi phạm trực tiếp hai vế bắt buộc của `soan-spec` L6 (`.claude/skills/soan-spec/SKILL.md:90-124`):
  1. **A3 và A4 đếm gộp toàn tệp (vi phạm L6(c) và L3):**
     - `docs/PROTOCOL_DA_PHIEN.md` hiện có **7** dòng `^\s*(executor|provider):` thuộc các khối schema: Packet §3.2 (`:233`), Lease §4 `executor:` (`:337`) và `provider:` (`:338`), Handoff Executor §7 `provider:` (`:574`), `successors` §7 `executor:` (`:613`), **Reviewer evidence §7 `provider:` (`:661`)** và **Land evidence §7 `provider:` (`:712`)**.
     - A3 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:174`) chỉ đếm tổng toàn tệp `^\s*(executor|provider):.*deepseek == 5`. Nếu người thi công **bỏ sót** `successors` (`:613`) nhưng **thêm nhầm `deepseek` vào Reviewer evidence `provider:` (`:661`) hoặc Land evidence `provider:` (`:712`)**, tổng toàn tệp vẫn là **`5`**, và A5 (`^\s*reviewer:.*deepseek == 0`) vẫn ra **`0`**! Do đó lời khai cột "Đỏ khi" của A3 (*"hoặc thêm nhầm vào danh sách reviewer"*) là **sai** đối với khối Reviewer evidence `:661`.
     - Tương tự, `docs/PROTOCOL_DA_PHIEN.md` có **4** dòng `^\s*model_family:` là Lease §4 (`:339`), Handoff Executor §7 (`:575`), **Reviewer evidence §7 (`:663`)** và **Land evidence §7 (`:714`)**. A4 (`:175`) đếm gộp toàn tệp `== 2`, nên bỏ sót Lease (`:339`) nhưng thêm nhầm vào Reviewer evidence (`:663`) hoặc Land evidence (`:714`) vẫn đạt **`2`**.
     - Ngoài ra, A3–A5 chỉ viết mô tả văn xuôi, thiếu lệnh tái lập cụ thể và thiếu đột biến làm đổi màu tiêu chí (vi phạm L3/L6).
  2. **§2.5(k) tuyên bố *"0 cổng lúc land"* mà không đo đủ 6 vị trí cổng của §20 protocol (vi phạm L6(e)):** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:87` khai *"Điều b, c, d, e, g, h, i: 0 cổng lúc land"* nhưng không ghi lệnh và kết quả đo trên từng tệp trong 6 vị trí cổng (`ops/lease_publish.py`, `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py`, `.github/workflows/ci.yml`, `.github/workflows/ops-publish-lease.yml`) như `soan-spec` L6(e) (`.claude/skills/soan-spec/SKILL.md:116-120`) bắt buộc. Hơn nữa, tuyên bố *"0 cổng"* cho điều `h` còn lệch với cổng thực tế `ops/bien_nhan_v2.py:768-773` (đang chặn biên nhận `cross_approved` họ `deepseek` ở `rc=1`, chưa kể mâu thuẫn với §2.5(h) đã nêu ở S03).
- **Bằng chứng:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:87`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:174-176`; `.claude/skills/soan-spec/SKILL.md:90-124`; `docs/PROTOCOL_DA_PHIEN.md:233`, `docs/PROTOCOL_DA_PHIEN.md:337-339`, `docs/PROTOCOL_DA_PHIEN.md:574-575`, `docs/PROTOCOL_DA_PHIEN.md:613`, `docs/PROTOCOL_DA_PHIEN.md:661-663`, `docs/PROTOCOL_DA_PHIEN.md:712-714`; `ops/bien_nhan_v2.py:768-773`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - Trong §6.4, thay A3–A5 đếm gộp bằng một lệnh ngắn kiểm **từng khối schema theo mục** (5 dòng dương bắt buộc có `deepseek` tại §3.2 `executor:`, §4 `executor:`/`provider:`, §7 Handoff `provider:`, §7 `successors` `executor:`; 2 dòng dương `model_family:` tại §4 và §7 Handoff; và **vế âm riêng theo từng vị trí** = `0` cho `reviewer:` ở §4/`:342` và §7 `hint_provenance`/`:598`, `provider:` và `model_family:` ở §7 Reviewer evidence `:661,663` và Land evidence `:712,714`), kèm cột đột biến đổi màu cho từng tiêu chí.
  - Trong §1 (bảng phép đo nền) hoặc §2.5(k), ghi lệnh và kết quả đo đủ 6 vị trí cổng của protocol §20 cho mọi điều khoản được khai *"0 cổng lúc land"*, và sửa phân loại điều `h` cho khớp thực tế.
  - *Rủi ro có thể đẻ ra:* Nếu lệnh kiểm vị trí neo cứng số dòng tuyệt đối thì sẽ dễ gãy khi protocol dịch dòng — phải neo bằng tiêu đề mục + nhãn khối (`Packet`, `Lease`, `Handoff`, `successors`, `Reviewer`, `Land`), không neo số dòng.
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Chạy lệnh kiểm A3–A5 mới theo từng khối trên `docs/PROTOCOL_DA_PHIEN.md` (trên nền: 5 vế dương đỏ, các vế âm xanh; sau vá: toàn bộ xanh).
  - *Đột biến:* Trên bản sau vá, xoá `deepseek` ở khối `successors` (`:613`) và thêm `deepseek` vào khối Reviewer evidence `provider:` (`:661`) (giữ nguyên tổng toàn tệp = 5) — phép đo đếm gộp cũ vẫn xanh, còn lệnh kiểm theo từng khối mới phải đỏ ở cả hai vị trí.

---

### `S06` — `P2` — `thieu-dong-bo-protocol-va-luat-quan-tri`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:187`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:193`.
- **Cơ chế hỏng cụ thể:** Hai mục bắt buộc về quản trị (`luat_dung` và `pham_vi_e`) bỏ sót yêu cầu rõ ràng của `ADR-0067` và `soan-spec` L7:
  1. **§8 `pham_vi_e` bỏ sót hai hệ quả bắt buộc của E5 (`ADR-0067` QĐ3 & QĐ5):** Đặc tả khai đúng *"E5: có chạm"* (`:193`), nhưng chỉ liệt kê 2 hệ quả là *"chủ kho duyệt băm đặc tả và duyệt merge neo SHA; không tự đóng băng, không tự merge"* (QĐ2 & QĐ4). Theo `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:45-58`, packet chạm E5 còn có **hai hệ quả bắt buộc nữa**:
     - **QĐ3 (`docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:45-48`):** Không được dùng `delegated_audited`; bắt buộc có **chủ kho audit (`human_audited`)**.
     - **QĐ5 (`docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:54-58`):** Phiên điều phối **không được cấp lease theo uỷ quyền thường trực**; phải hỏi chủ kho cấp lease.
     Nếu người điều phối chỉ làm theo chữ của §8 hiện tại thì vẫn có thể tự cấp lease theo uỷ quyền thường trực hoặc dùng `delegated_audited`, trái trực tiếp `ADR-0067`.
  2. **§7 `luat_dung` thiếu dữ kiện bắt buộc mang theo khi hỏi E2 (`soan-spec` L7):** Dòng `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:187` chỉ viết *"Trần kích thước: `ADR-0053`; vượt mà không chia được thì hỏi theo E2."* Trong khi `soan-spec` L7 (`.claude/skills/soan-spec/SKILL.md:133-135`) đòi dòng loại (ii) của `luat_dung` phải ghi *"Mã E1, E2 hay E3 của danh sách đóng, **kèm thứ ADR ấy bắt mang theo khi hỏi**"*, tức với E2 là 3 mục: *mức đã dùng, còn thiếu bao nhiêu, để làm gì* (`docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:25`).
- **Bằng chứng:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:187`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:193`; `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:25`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:42-58`; `.claude/skills/soan-spec/SKILL.md:133-140`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - Trong §8 `pham_vi_e`: liệt kê đủ cả **bốn** hệ quả E5 của `ADR-0067` (QĐ2: chủ kho duyệt băm đặc tả, không tự đóng băng; QĐ3: chủ kho audit, không dùng `delegated_audited`; QĐ4: chủ kho duyệt merge neo SHA, không tự merge; QĐ5: hỏi chủ kho cấp lease, không dùng uỷ quyền thường trực).
  - Trong §7 `luat_dung`: bổ sung cụm bắt buộc của E2 ngay cạnh dẫn chiếu E2 (*"mang theo: mức đã dùng, còn thiếu bao nhiêu, để làm gì"*).
  - *Rủi ro có thể đẻ ra:* Chép nguyên văn định nghĩa E5/E2 vào đặc tả có thể gây trôi nếu `ADR-0067` đổi sau này — chỉ dẫn chiếu QĐ2–QĐ5 và liệt kê đúng 3 cụm đầu mục bắt buộc theo yêu cầu tường minh của L7.
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Bổ sung một mục đối chiếu trong §6.4 (kèm A6) kiểm đủ 4 hệ quả E5 (QĐ2–QĐ5) ở §8 và đủ 3 thành phần payload E2 ở §7 so với bảng `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:25,42-58`.
  - *Đột biến:* Xoá vế QĐ3 (*"không dùng `delegated_audited`"*) hoặc QĐ5 (*"không dùng uỷ quyền thường trực cấp lease"*) khỏi §8, hoặc xoá payload E2 khỏi §7 ⇒ phép đối chiếu báo thiếu đúng mục bị xoá.

---

### `S07` — `P2` — `thieu-dong-bo-protocol-va-luat-quan-tri`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:83`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:89-93`.
- **Cơ chế hỏng cụ thể:** §2.6 bỏ sót 2 vị trí bắt buộc trong `docs/PROTOCOL_DA_PHIEN.md` và §2.5(f) để ngỏ một mâu thuẫn công thức với `ADR-0041`:
  1. **Protocol §4 không mô tả các trường và điều kiện bắt buộc của lease `deepseek`:** §2.6 (`:90-93`) chỉ thêm `deepseek` vào 4 danh sách provider và 2 dòng `model_family:`, không cập nhật §4 (`docs/PROTOCOL_DA_PHIEN.md:334-366`). Hiện tại §4 chú thích `execution_surface`/`transport` chỉ cho AG (`:340-341`), và đoạn văn lease `role: reviewer` (`:357-364`) chỉ yêu cầu khai metadata đầy đủ cho AG mà không nhắc 3 trường bắt buộc của lease executor `deepseek` (§2.3: `du_kien_dong_them`, `chi_dinh_executor`, `reviewer: google_antigravity`) cũng như nghĩa vụ khai đủ `executor_*` trên lease `role: reviewer` có `executor: deepseek` (§2.1 #2). Hệ quả: một lease `deepseek` soạn đúng theo schema §4 của protocol sẽ bị chính cổng lease `ops/lease_publish.py` từ chối! (Ngoài ra §7 Land evidence `:730` chỉ nêu ngoại lệ `land_operator` của AG; nên ghi chú tương ứng cho `deepseek` để nhất quán.)
  2. **Protocol §20 dòng `ADR-0045` vẫn ghi `**0 cổng**`:** `docs/PROTOCOL_DA_PHIEN.md:1762` đang ghi cột cổng của `ADR-0045` là `**0 cổng**`. Trong khi §2.3 #6 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:58`) cài cổng máy cho dấu vết chỉ định của `ADR-0045` (`chi_dinh_executor: deepseek@ADR-0071`), nhưng §2.6 (`:93`) chỉ thêm dòng `ADR-0071` mà không cập nhật (hoặc ghi chú chéo) ở dòng `ADR-0045` của §20 để tránh hai dòng liền kề trong cùng bảng §20 nói ngược nhau về tình trạng cổng của `ADR-0045`.
  3. **Quan hệ với sàn ≥70% Claude của `ADR-0041` chưa kín ở §2.5(f):** `docs/adr/0041-ngan-sach-executor-claude-70-codex-30.md:6-10` và `docs/PROTOCOL_DA_PHIEN.md:882` đặt đồng thời **hai** ràng buộc trên tổng ngân sách Executor dự kiến của Mission: sàn **≥70% cho Claude** và trần **≤30% cho Codex**. §2.5(f) (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:83`) mới chốt DeepSeek *"không đổi mặc định Claude Executor, không tính vào trần 30% của Codex"*, nhưng bỏ lửng công thức mẫu số cho sàn ≥70% của Claude: DeepSeek nằm ngoài mẫu số `Claude+Codex` (giữ nguyên tỷ lệ 70/30 của cặp cũ), hay nằm trong cùng phần ≤30% ngoài Claude? Nếu tính DeepSeek vào tổng ngân sách Executor mà không trừ vào phần ≤30% thì tổng `Codex + DeepSeek` sẽ đẩy phần của Claude xuống dưới 70%, trái trực tiếp `ADR-0041`.
- **Bằng chứng:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:57-59`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:83`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:89-93`; `docs/PROTOCOL_DA_PHIEN.md:334-366`, `docs/PROTOCOL_DA_PHIEN.md:730`, `docs/PROTOCOL_DA_PHIEN.md:882`, `docs/PROTOCOL_DA_PHIEN.md:1762`; `docs/adr/0041-ngan-sach-executor-claude-70-codex-30.md:6-10`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - Bổ sung vào §2.6: (a) cập nhật §4 protocol (`docs/PROTOCOL_DA_PHIEN.md:339-364`) ghi rõ chú thích `execution_surface: api_ban_va`, `transport: machine`, 3 điều kiện bắt buộc của lease executor `deepseek` (trỏ `ADR-0071`), và yêu cầu đủ 3 trường `executor_*` trên lease `role: reviewer` có `executor: deepseek`; (b) cập nhật cột cổng của dòng `ADR-0045` ở §20 (`:1762`) ghi rõ phần ngoại lệ `deepseek` được cổng `ops/lease_publish.py` đọc qua `chi_dinh_executor` (`ADR-0071`), các ngoại lệ đảo vai khác vẫn `0 cổng`.
  - Bổ sung đúng một câu vào §2.5(f) chốt rõ công thức với `ADR-0041`: ngân sách DeepSeek nằm ngoài mẫu số `Claude+Codex` của `ADR-0041` (hoặc chia chung phần tối đa 30% ngoài Claude để sàn ≥70% Claude không đổi).
  - *Rủi ro có thể đẻ ra:* Khi sửa `docs/PROTOCOL_DA_PHIEN.md`, phải giữ nguyên 7 đơn vị khoá `INV_KHOA_PROTOCOL` K01–K07 (`.claude/dev/packet_loop.py:1703-1715`); cả §4 (`:334-366`) và §20 (`:1762`) đều nằm ngoài 7 đơn vị khoá này và được xác minh ngay bằng `doctrine-scan` (A2).
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Mở rộng A3/A6 trong §6.4 kiểm: (i) khối §4 protocol có nêu `chi_dinh_executor`, `du_kien_dong_them` và `api_ban_va`; (ii) dòng `ADR-0045` ở §20 nhất quán với dòng `ADR-0071`; (iii) `ADR-0071` mục f chốt tường minh mẫu số đối với sàn ≥70% Claude của `ADR-0041`; và `packet_loop.py doctrine-scan --root .` vẫn xanh.
  - *Đột biến:* Bỏ ghi chú 3 điều kiện §2.3 khỏi §4 protocol hoặc giữ `**0 cổng**` trơn trên dòng `ADR-0045` ở §20 ⇒ kiểm đối chiếu §6.4 báo đỏ.

---

## Đã kiểm và sạch

- **Lời khai §4 về `_1174_*` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:110`):** Đã kiểm trong `.claude/dev/packet_loop.py:660-676`, `.claude/dev/packet_loop.py:1173-1182` — các đường `_1174_*` chỉ nhận packet đã ghi danh/admission cố định theo transaction và enrollment, không nhận packet mới tự do.
- **Lời khai §4 về `HO_CANON` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:109`):** Đã kiểm ở `.claude/dev/packet_loop.py:2569`, `.claude/dev/packet_loop.py:2899-2900` — `_du_dieu_kien_approve` kiểm `not set(HO_CANON.values()) <= bnv.HO_MODEL_CHO_PHEP` và thoát mã `11` (`RC_BIEN_NHAN`). *(Lưu ý: chỉ xảy ra trên đường có biên nhận `_pending_human_lane(st)` như phân tích ở `S03`, không phải mọi `record-review` trên nền hiện hành.)*
- **Hoãn `.claude/dev/launcher.py` và `ops/bien_nhan_v2.py` sang gói 2 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:25`, `:108-109`):** Nhất quán với Q6 và kiến trúc thực tế — `ops/bien_nhan_v2.py:217-309` đọc `_TRANSPORT_CONTRACTS`/`_PROVIDER_NGOAI_CLI` trực tiếp từ `.claude/dev/launcher.py` qua AST, nên tách sang gói 2 cùng nhau là hợp lý. Các tệp khác đã quét (`.claude/dev/chon_reviewer.py`, `ops/lease_publish.py` `_kiem_lop_review` dòng `406-440`, `.claude/dev/packet_loop.py` `_la_codex` dòng `712` và `cmd_record_codex_call` dòng `1345`, `_ten_provider` dòng `2643-2649`) không có nhánh provider ẩn làm hỏng `executor: deepseek`.
- **Chốt `granted_by` / `thu_hoi_boi` ở `ops/lease_publish.py:1132-1143`:** Thêm `deepseek` vào `PROVIDERS` chặn đúng `granted_by: deepseek` với `RC_TU_CAP = 4` (tuy nhiên cần chỉnh fixture/assertion của L13 như nêu ở `S04`).
- **Số đếm A1 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:172`):** Đã đếm từng hàng trong `docs/PROTOCOL_DA_PHIEN.md` §20 (`:1730-1812`) — bảng A có 53 hàng (`ADR-0017` đến `ADR-0050`, `ADR-0052` đến `ADR-0070`, không có `0051`) + bảng B có 16 hàng (`ADR-0001` đến `ADR-0016`) = **69 ADR**; thêm `ADR-0071` ra **70 ADR**, khớp A1.
- **Không đụng 7 đơn vị khoá `ADR-0068` (`INV_KHOA_PROTOCOL` K01–K07):** Đã đối chiếu `.claude/dev/packet_loop.py:1703-1715` với `docs/PROTOCOL_DA_PHIEN.md:23-65` — các đơn vị khoá nằm ở §1, §1.1, §8 (đoạn đối chiếu), §8.3 và §12 (3 đoạn hội tụ). Các phần §2.6 dự định sửa (§0 đầu tệp, §3.2, §4, §7, §20) không chạm đơn vị khoá nào.
- **Chuẩn đầu tệp, write set, phân loại và 3 lớp sạch của §9:** 3 dòng khai trần đầu tệp (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:1-3`) khớp đúng OID ở `.claude/skills/soan-spec/SKILL.md:145-165`; write set 6 tệp / ~330 dòng thêm nằm trong trần `ADR-0053`; `review_class: sensitive` khớp `_BANG_LOP` (`ops/lease_publish.py:59-67`); `windows: required` khớp `ADR-0060` M3; các lớp §9 `ca-khong-do-dau-ra-hop-dong`, `huong-dan-goi-agent-khong-dong-bo`, `hoan-tac-cach-ly-thieu-trang-thai` đều sạch.
- **Phù hợp với Q1–Q7:** Ngoại trừ lỗ hổng Q8 trên lease `role: reviewer` (`S01`) và sai lệch luồng `ADR-0054` của §2.5(h) (`S03`), các quyết định Q1–Q7 đã được phản ánh nhất quán trong hợp đồng §2 và phạm vi §3–§4.

---

## Không đo được

- **Bản thử nêu ở §1 và §10** (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md:44`, `:104`, `:210-211`: 18 ca lệch nền / 0 ca lệch bản thử, 59 dòng thêm, 350 ca `lease_publish_test.py`, 162/2026 ca `packet_loop_test.py`): nằm ngoài kho, reviewer không đọc và không chạy được — xếp là lời khai của người soạn, chưa phải bằng chứng.
- **SHA-256 đặc tả** (`5e44ef8f9f4e7b163609a4a603df26e5469a44b35189d7ebb813b01eb641fb39`): không tự tính vì lượt review chỉ đọc, không chạy lệnh terminal.
- **Toàn văn hai tệp `docs/adr/0045-*.md` và `docs/adr/0050-*.md`:** Vì không được chạy lệnh liệt kê thư mục và tên tệp chính xác không xuất hiện trong các tệp đã đọc, reviewer chỉ đối chiếu được hai ADR này qua bảng định tuyến §20 (`docs/PROTOCOL_DA_PHIEN.md:1762`, `:1767`), mục §8 (`docs/PROTOCOL_DA_PHIEN.md:785`), và mã tiêu thụ `ops/bien_nhan_v2.py:768-800`; các chi tiết ngoài bảng §20 trong thân hai tệp ADR này chưa đo được trực tiếp.
- **Dữ liệu đo từ Issue/PR/remote trong §1** (số đo 14/18, 15/18, 12/12 của Issue #1899; PR #1726, #1623, #1185; `ai-dang-giu` trên mọi nhánh remote; `ADR-0071` chưa dùng trên nhánh khác; chênh lệch giữa `679d621` và `9e72107`): không truy cập mạng hay GitHub trong lượt chỉ đọc.
- **Hành vi trên Windows và chất lượng bản vá DeepSeek trên packet thật:** Chưa có mã/lượt chạy, thuộc phạm vi CI Windows và lần xem lại sau 3 packet thật (§2.5(i), §10).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-THI-CONG",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "5e44ef8f9f4e7b163609a4a603df26e5469a44b35189d7ebb813b01eb641fb39",
  "luc": "2026-12-24T21:15:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S01",
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "muc": "P1"
    },
    {
      "id": "S02",
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "muc": "P1"
    },
    {
      "id": "S03",
      "class_slug": "cong-bien-nhan-luong-ngu-va-ho-canon",
      "muc": "P1"
    },
    {
      "id": "S04",
      "class_slug": "loi-phep-do-thanh-dat",
      "muc": "P2"
    },
    {
      "id": "S05",
      "class_slug": "bang-chung-kiem-trong",
      "muc": "P2"
    },
    {
      "id": "S06",
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "muc": "P2"
    },
    {
      "id": "S07",
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "finding_ids": ["S01", "S02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "cong-bien-nhan-luong-ngu-va-ho-canon",
      "finding_ids": ["S03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "loi-phep-do-thanh-dat",
      "finding_ids": ["S04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "bang-chung-kiem-trong",
      "finding_ids": ["S05"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "finding_ids": ["S06", "S07"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```
