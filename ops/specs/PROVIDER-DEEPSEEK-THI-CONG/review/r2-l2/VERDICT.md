VERDICT: changes_requested

## Thông tin đối tượng review

- **Đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md` (Issue #1899, clone kho tại commit `585e5737b369841766480eeffd90fb5f60feac5b`).
- **SHA-256 đặc tả (như được giao):** `59a817b0fec9a5c1857c9832be5fd2e918aaa6e9eb4bae9ee1495a720fbbdbbb` *(reviewer chỉ đọc, không chạy lệnh terminal nên **không tự tính băm**).*
- **Bề mặt thực tế:** `google_antigravity` / họ model `gemini` / chỉ đọc trong thư mục kho được giao.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu toàn bộ 7 finding của lượt 1 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG/review/r1-l1/VERDICT.md`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG/review/verdict_lop/dac_ta-1.json`) trên `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md` và mã nền tại `585e5737b369841766480eeffd90fb5f60feac5b`:

| Finding lượt 1 | `class_slug` | Nhãn | Bằng chứng tự đọc trên r2 và mã nền |
|---|---|---|---|
| `S01` | `lo-vai-va-danh-tinh-hai-cong` | `ĐÃ VÁ THẬT` | Cả 4 vế cổng lease của S01 đã đóng kiến trúc bằng một hàm `_kiem_deepseek(lease)` gọi thẳng từ thân `kiem()` ngay trước `_kiem_provider_identity` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:76-94`, đối chiếu `ops/lease_publish.py:1126-1127`): chốt 1 chặn `reviewer: deepseek` và `role: reviewer` + `provider: deepseek` mã 10 trước kiểm khớp provider (`L08`); chốt 2 chặn mượn họ `deepseek` ở cả 3 trường họ trước early-return (`L09`); chốt 3 đòi `role in ("executor", "reviewer")` kể cả hoa/thường và `role` rỗng (`L07`); chốt 4 giới hạn lease `role: reviewer` có `executor: deepseek` ở `google_antigravity` hoặc `human` đúng Q8 (`L16`); chốt 5 kiểm giá trị khai trực tiếp cho cả lease executor (`L04`, `L05`, `L17`) lẫn lease reviewer AG và `human` (`L02`, `L03`, `L06`), tránh hoàn toàn bẫy `effective` và nhánh `required=False` ở `ops/lease_publish.py:157-164,230,260`. |
| `S02` | `lo-vai-va-danh-tinh-hai-cong` | `VÁ HỜ` | r2 đã bổ sung vị từ `_ds_hop_le` gọi trong `_load` không phụ thuộc `luat_adr0054`, chặn `init` sai vai (`P04`) và chặn `record-lease` đường cũ (`P10`) (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:67-68,73,97-105,185,187,191`). Tuy nhiên còn 3 kẽ hở cụ thể trên `.claude/dev/packet_loop.py`: (1) §2.4 không neo thứ tự gọi `_ds_hop_le` **trước** `_1174_same_family(st)` (`.claude/dev/packet_loop.py:675`) — đặt `_ds_hop_le` vào danh sách `vi_pham` chuẩn ở `:683` làm 2 ca của `P06` (`reviewer_identity` họ `deepseek`, `reviewer` là `deepseek`) thoát mã `4` thay vì `8`; (2) §2.4 không nêu điều kiện kích hoạt `_ds_hop_le` trên mọi trường danh tính và cả 11 ca sửa hỏng của `P06` đều dựng từ state executor `deepseek`, bỏ trống state không có executor `deepseek` (như `claude` + `google_antigravity`, `luat_adr0054=False`) bị sửa `reviewer: deepseek` hoặc mượn họ `deepseek`; (3) §2.4 không neo thứ tự chốt vai `init` (mã `4`) **trước** `_identity` (`.claude/dev/packet_loop.py:785-788`, mã `2`), nên đặt cạnh chốt mã `4` sẵn có ở `:790` làm `init --executor claude --reviewer deepseek` (không truyền bộ cờ reviewer giả) thoát mã `2` thay vì `4`. |
| `S03` | `cong-bien-nhan-luong-ngu-va-ho-canon` | `VÁ HỜ` | r2 đã sửa đúng hai vế lớn: đặt chốt mã `11` ở `record-review` cho cả luồng mặc định lẫn `ADR-0054` trước mọi tra cứu `HO_CANON` và trước khi đổi state (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:104-106,190`), đồng thời gỡ mâu thuẫn §2.5(h) với §2.5(k) (`:117,119`). Nhưng lõi gây `KeyError: 'deepseek'` tại `.claude/dev/packet_loop.py:2929,2949` (`HO_CANON[nc[vai]["model_family"]]` trong `_du_dieu_kien_approve`) vẫn không có chốt bảo vệ ở hai cửa gọi còn lại là `cmd_mo_lai` (`.claude/dev/packet_loop.py:3241`) và `cmd_accept` → `_slug_connector` (`:3129`), trong khi `_ds_hop_le` theo §2.4 cũng không loại state `approved_pending` khi `HO_CANON` chưa có `deepseek` — nên state `approved_pending` bị sửa tay có `executor: deepseek` kèm biên nhận khai họ hợp lệ (`claude`/`gpt`) vẫn làm tiến trình sập traceback mã `1`. |
| `S04` | `loi-phep-do-thanh-dat` | `ĐÃ VÁ THẬT` | Cả 5 lỗi thiết kế phép đo/đột biến của lượt 1 đã được sửa khớp hạ tầng thật: (1) `P08` đổi sang đột biến sẵn có `r812_bo_h_check` trong `MUTANTS` của `.claude/dev/packet_loop_test.py:8235` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:189,193`); (2) `L12` nêu rõ đổi nhóm trường reviewer và đứng trong `_kiem_deepseek` trước chốt chung (`:167`); (3) `L13` dựng từ `cl` và khẳng định nguyên cụm `"là tên một provider"` (`:168`); (4) `L15` neo rõ hàm `_kiem_deepseek` gọi thẳng từ `kiem()` khớp `_liet_ke_chot_kiem` (`ops/lease_publish_test.py:10772-10815`), thêm vế cho `t190`/`t191`, đăng ký `t312` dùng `_dot_bien_wp1846` (`ops/lease_publish_test.py:19216-19240`), giữ nguyên mẫu số `106` của `t139`, và dùng `_kiem_sach` + `GITHUB_ACTOR` rỗng cho `t125` (`:170,174-176`); (5) bổ sung đủ 3 đột biến cho `L06`, 11 cho `P06` và 3 cho `P07` (`:161,187-188`). *(Ghi chú: kẽ hở thiếu state gốc khác `deepseek` ở `P06` và thứ tự `P04` thuộc cùng cơ chế chốt máy trạng thái của `S02` và được gộp vào `S02`.)* |
| `S05` | `bang-chung-kiem-trong` | `ĐÃ VÁ THẬT` | §6.3 thay phép đếm gộp bằng script cụ thể neo theo tiêu đề mục và `role:` của từng khối `yaml`, kiểm chính xác 7 vị trí dương (`DUONG`), 6 vị trí âm (`AM`) và 6 chuỗi bắt buộc ở §4 và §20, kèm đột biến đổi màu từng vị trí và phản chứng hoán đổi `7/executor/executor` ↔ `7/reviewer/provider` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:201-233`, mô phỏng khớp từng khối của `docs/PROTOCOL_DA_PHIEN.md:223-728,1762`). §1 đo đủ cả 6 vị trí cổng §20 protocol bằng lệnh cụ thể có mốc giờ UTC, khớp `soan-spec` L6(e), và tách rõ phần có cổng với phần 0 cổng ở §2.5(k) (`:47-59,119`). |
| `S06` | `thieu-dong-bo-protocol-va-luat-quan-tri` | `VÁ SINH LỖI MỚI` | r2 đã bổ sung đủ 3 dữ kiện mang theo khi hỏi E2 ở §7 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:239`) và liệt kê đủ 4 mục QĐ2–QĐ5 của E5 ở §8 (`:245-249`). Nhưng ngay trong bản vá §8, r2 biến câu chat ngày 24-12-2026 (nói trước khi r2 và băm r2 tồn tại, `:29`) thành lệnh tự đóng băng đặc tả E5 khi review `approve` (`:246`) và lệnh cấp lease cho write set E5 qua bản ghi lời nói ấy (`:249`). Điều này trái trực tiếp `ADR-0067` QĐ2 (`docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:42-44`: đặc tả chạm E5 cần chủ kho duyệt băm), `soan-spec` L7 (`.claude/skills/soan-spec/SKILL.md:143-145`), `ADR-0067` QĐ5 (`:56-58`: chạm E5 phải hỏi chủ kho cấp lease) và *Comment ghi hộ* (`:188`: *"Ghi hộ không tự cấp lease hay merge"*), đồng thời tự mâu thuẫn với chính §2.5 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:109`) vốn đòi `ADR-0071` *"dẫn comment chủ kho duyệt băm của đặc tả này"*. |
| `S07` | `thieu-dong-bo-protocol-va-luat-quan-tri` | `ĐÃ VÁ THẬT` | Cả 3 điểm của S07 đều đã vá sạch: §2.6 cập nhật đủ §4 protocol (`execution_surface`, `transport`, `du_kien_dong_them`, `chi_dinh_executor`, `reviewer: google_antigravity`, bộ `executor_*` của lease Reviewer), câu `land_operator` ở §7, và cột cổng của cả hai dòng `ADR-0045` và `ADR-0071` ở §20 kèm kiểm máy `A5` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:127-129,206,227-230`); §2.5(f) chốt rõ ngân sách DeepSeek nằm ngoài mẫu số Claude + Codex của `ADR-0041`, giữ nguyên tỷ lệ 70/30 của cặp ấy (`:115`, đối chiếu `docs/adr/0041-ngan-sach-executor-claude-70-codex-30.md:6-10`). |

---

## Bảng lớp (ADR-0060, ADR-0068)

Ghi chú phân loại slug: giữ nguyên toàn bộ `class_slug` của lượt 1, không mở slug mới vì mọi khuyết tật còn mở đều thuộc đúng ba lớp đã mở ở lượt 1. *(Theo `ADR-0069` Q5 và `_vl_noi_tai`/`_vl_chuyen` ở `.claude/dev/packet_loop.py:7709-7726`, khối JSON `verdict_lop.v1` cuối cùng chỉ chứa đúng 5 lớp của lượt 1 — 3 lớp `mo`, 2 lớp `dong`; 5 lớp sạch độc lập trình bày trong bảng Markdown này và mục "Đã kiểm và sạch".)*

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Mọi đường vào của cổng lease và máy trạng thái phải chặn `deepseek` khỏi vai reviewer, chặn mượn họ `deepseek` ở mọi state/lease (kể cả gốc không phải executor `deepseek`), neo đúng thứ tự chốt để trả đúng mã thoát ở §2.4 và không khoá oan state hợp lệ. | 21 | `S02` | `mo` | `P2` |
| `cong-bien-nhan-luong-ngu-va-ho-canon` | Mọi cửa gọi tra `HO_CANON` trên state có họ `deepseek` (`record-review`, `mo-lai`, `accept`) đều phải thoát có kiểm soát (không `KeyError`/traceback) trên cả hai luồng, trước khi đổi state, và khớp mô tả ở §2.5(h)/(k). | 8 | `S03` | `mo` | `P2` |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Đặc tả phải đồng bộ hoàn toàn với `docs/PROTOCOL_DA_PHIEN.md`, các ADR viện dẫn và luật thẩm quyền E5 (`ADR-0067` QĐ2–QĐ5, *Comment ghi hộ*, `soan-spec` L7), không tự tạo lối tắt miễn duyệt băm hoặc cấp lease E5 trái luật và không tự mâu thuẫn nội tại. | 14 | `S06` | `mo` | `P2` |
| `loi-phep-do-thanh-dat` | Mọi ca nghiệm thu và đột biến ở §6.1–§6.3 chạy được trên hạ tầng thật của từng tệp test (`_dot_bien_wp1846`, `t190`/`t191`, `MUTANTS`), không phá mẫu số `t139` hay `t125`, và mỗi đột biến làm đỏ đúng ca đích. | 27 | — | `dong` | — |
| `bang-chung-kiem-trong` | Tiêu chí kiểm chuỗi protocol đo theo từng vị trí (có vế dương, vế âm và phản chứng hoán đổi) và lời khai "0 cổng" được đo trên đủ 6 vị trí cổng của §20 protocol (`soan-spec` L6). | 10 | — | `dong` | — |
| `pham-vi-1174-va-ho-canon-doi-goi2` | Phạm vi §4 hoãn `launcher.py`, `bien_nhan_v2.py`, `HO_CANON` sang gói 2 và tách `_1174_*` khớp đúng mã nền, không làm vỡ các lệnh khác (`kiem-merge`, `kiem-dong-wp`, `kiem-verdict`, `bien-nhan`, `doi-chieu-uy-quyen`). | 9 | — | `sach` | — |
| `chuan-muc-dau-tep-va-khoa-adr0068` | Dòng khai trần đầu tệp, write set, phân loại `sensitive`/`windows`, đếm §9 theo `ADR-0069` Q3–Q4 và phạm vi §2.6 không chạm 7 đơn vị khoá K01–K07 của `ADR-0068`. | 12 | — | `sach` | — |
| `ca-khong-do-dau-ra-hop-dong` | Toàn bộ ca §6.1–§6.2 đi qua giao diện lệnh/cổng thật (`kiem`/`kiem_github`, `init`, `record-lease`, `begin-attempt`, `status`, `record-review`). | 27 | — | `sach` | — |
| `huong-dan-goi-agent-khong-dong-bo` | Không sửa skill/adapter gọi agent trong gói 1 (hoãn sang gói 2 theo Q6). | 4 | — | `sach` | — |
| `hoan-tac-cach-ly-thieu-trang-thai` | Không tạo vùng cách ly hoặc trạng thái tạm mới cần hoàn tác. | 2 | — | `sach` | — |

---

## Chi tiết từng finding còn mở

### `S02` — `P2` — `lo-vai-va-danh-tinh-hai-cong`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:67-68`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:97-105`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:185`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:187`.
- **Cơ chế hỏng cụ thể:** Khác với cổng lease (nơi §2.4 neo rõ thứ tự 8 chốt và vị trí *"ngay trước `_kiem_provider_identity`"*), phần máy trạng thái `.claude/dev/packet_loop.py` còn 3 khe hở cùng cơ chế thứ tự chốt & phạm vi kích hoạt ở `_load` và `cmd_init`:
  1. **Va chạm thứ tự trong `_load` với `_1174_same_family(st)` (`rc=4` thay vì `rc=8`):** Tại `.claude/dev/packet_loop.py:675-676`, `_load` chạy `if tx is None and _1174_same_family(st): _die(RC_PROVIDER, ...)` **trước** khối bất biến `vi_pham` ở `:683-705` (nơi chứa mọi chốt `RC_STATE = 8`, kể cả `adr0054`). §2.4 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:103`) chỉ ghi *"vị từ `_ds_hop_le` trong `_load`"* mà không quy định đứng trước `_1174_same_family`. Nếu đặt `("deepseek", _ds_hop_le(st))` vào `vi_pham` ở `:683`, hai ca sửa hỏng ngay trong `P06` (`reviewer_identity` họ `deepseek` và `reviewer` là `deepseek`, dựng từ state có `executor: deepseek` và `executor_identity.model_family: deepseek`) đều kích `_1174_same_family(st) == True` (`.claude/dev/packet_loop.py:5182-5185`) và thoát **`rc=4`** thay vì **`rc=8`**.
  2. **Điểm mù của `_ds_hop_le` và `P06` với state có `executor` không phải `deepseek`:** Toàn bộ 11 biến thể sửa hỏng của `P06` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:187`) đều xuất phát từ state `executor: deepseek` (ngay cả biến thể thứ 11 đổi `executor: claude` vẫn còn `executor_identity.provider == "deepseek"` và `ngu_canh_lease.executor.provider == "deepseek"`). Nếu `_ds_hop_le` chỉ kiểm khi `st["executor"] == "deepseek"` hoặc `executor_identity.provider == "deepseek"` (quên kích hoạt khi chỉ `reviewer`, `reviewer_identity` hoặc `ngu_canh_lease.reviewer` nhắc `deepseek`), thì **cả 11 ca `P06` đều qua và cả 11 đột biến `P06` đều chết** — nhưng một state `executor: claude` (hoặc `google_antigravity`), `reviewer: google_antigravity` trên luồng mặc định (`luat_adr0054=False`) bị sửa thành `st["reviewer"] = "deepseek"`, `st["reviewer_identity"]["model_family"] = "deepseek"`, `st["executor_identity"]["model_family"] = "deepseek"` (trên AG) hoặc `st["ngu_canh_lease"]["reviewer"]` là `deepseek` đều không kích `_1174_same_family` và lọt qua `status` với **`rc=0`**, trái §2.1 #3 và §2.2 #4–#5.
  3. **Va chạm thứ tự trong `cmd_init` giữa chốt vai (`rc=4`) và `_identity` (`rc=2`):** Tại `.claude/dev/packet_loop.py:785-795`, `_identity(a.executor, ...)` và `_identity(a.reviewer, ...)` chạy **trước** chốt `RC_PROVIDER (4)` ở `:790`. §2.4 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:99-100`) không quy định thứ tự giữa hai dòng `init` (`2` và `4`), và `P04` (`:185`) không nêu rõ `executor` lẫn bộ cờ của vế `init với reviewer deepseek`. Nếu người thi công đặt chốt vai mới cạnh chốt `RC_PROVIDER` sẵn có ở `:790`:
     - Gọi `init --packet 55 --mission 54 --executor claude --reviewer deepseek` (không bịa bộ cờ `--reviewer-model-family deepseek ...` cho vai không tồn tại) bị `_identity` chặn sớm bằng **`rc=2`** thay vì **`rc=4`**;
     - Dựng `P04` từ gốc `P01` đổi một trường (`--reviewer claude` hoặc `--reviewer deepseek` giữ nguyên cờ `gemini/antigravity` của `P01`) cũng bị `_identity` chặn sớm bằng **`rc=2`**, hoặc nếu `executor` vẫn là `deepseek` thì vế `--reviewer deepseek` bị chốt `a.executor == a.reviewer` sẵn có ở `:790` chặn hộ làm đột biến bỏ vế `reviewer == deepseek` sống sót.
- **Bằng chứng:** `.claude/dev/packet_loop.py:100-118`, `.claude/dev/packet_loop.py:671-705`, `.claude/dev/packet_loop.py:783-797`, `.claude/dev/packet_loop.py:5182-5185`; `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:67-68`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:97-105`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:149`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:185`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:187`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - *Vá ở đâu:* `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md` §2.4 (bảng máy trạng thái và một câu quy tắc thứ tự ngay dưới bảng, tương tự cách làm cho cổng lease) cùng `P04` và `P06` ở §6.2.
  - *Vá thế nào:* Quy định tường minh ba điểm: (a) trong `_load`, gọi `_ds_hop_le(st)` **ngay trước** `_1174_same_family(st)` (`.claude/dev/packet_loop.py:675`), trả `RC_STATE (8)` khi sai, và định nghĩa rõ `_ds_hop_le(st)` kiểm **mọi** state nhắc `deepseek` ở bất kỳ vị trí danh tính nào trong 5 chỗ (`executor`, `reviewer`, `executor_identity`, `reviewer_identity`, `ngu_canh_lease`) chứ không chỉ khi `executor == deepseek` — trả `True` chỉ khi không chỗ nào nhắc `deepseek` hoặc state hợp lệ hoàn toàn cho executor `deepseek`; (b) trong `cmd_init`, đặt chốt vai `deepseek` (`a.reviewer == "deepseek"` hoặc `a.executor == "deepseek" and a.reviewer != "google_antigravity"` ⇒ `RC_PROVIDER = 4`) **trước** hai lời gọi `_identity(...)` ở `:785-788`; (c) trong `P04`, ghi rõ vế 1 dùng `--executor claude --reviewer deepseek` (không cần cờ reviewer giả), vế 2 dùng `--executor deepseek --reviewer claude`.
  - *Bản vá này có thể đẻ ra gì:* Đặt `_ds_hop_le(st)` trước `_1174_same_family(st)` đòi `_ds_hop_le` đọc khoá bằng `.get()` an toàn với state thiếu trường/sai kiểu để không đổi mã của các state hỏng khác `deepseek` (trả `True` cho mọi state không nhắc `deepseek` nên mọi ca `_1174_same_family` cũ vẫn ra `rc=4`); đặt chốt vai `init` trước `_identity` giữ nguyên `P02`/`P03`/`P05` vì cả ba đều dùng cặp vai hợp lệ (`deepseek`+`google_antigravity` hoặc `google_antigravity`+`claude`).
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Bổ sung vào `P06` một state gốc hợp lệ luồng mặc định không dùng executor `deepseek` (`executor: claude`, `reviewer: google_antigravity`, `luat_adr0054: False`), sửa lần lượt từng chỗ: `st["reviewer"] = "deepseek"`, `st["reviewer_identity"]["model_family"] = "deepseek"`, `st["ngu_canh_lease"]["reviewer"]` là `deepseek` (nhóm bộ bốn) và `st["ngu_canh_lease"]["reviewer"]["model_family"] = "deepseek"` (cộng state `executor: google_antigravity` có `executor_identity.model_family = "deepseek"`) ⇒ tất cả phải trả `rc=8` ở `status`; và trong `P04`, chạy `init --executor claude --reviewer deepseek` không kèm cờ reviewer ⇒ `rc=4`.
  - *Đột biến:* (a) Dời lời gọi `_ds_hop_le` xuống sau `_1174_same_family` (vào `vi_pham`) ⇒ 2 vế của `P06` đỏ (`rc=4` thay vì `8`); (b) thu hẹp `_ds_hop_le` chỉ kiểm khi `st.get("executor") == "deepseek"` hoặc `executor_identity.provider == "deepseek"` ⇒ các vế state gốc `claude`/`google_antigravity` mới của `P06` đỏ (`rc=0` thay vì `8`); (c) dời chốt vai `init` xuống sau `_identity` ⇒ vế 1 của `P04` đỏ (`rc=2` thay vì `4`).

---

### `S03` — `P2` — `cong-bien-nhan-luong-ngu-va-ho-canon`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:103-106`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:190`.
- **Cơ chế hỏng cụ thể:** r2 đặt chốt mã `11` ở `cmd_record_review` (trước dòng `:1249` của `.claude/dev/packet_loop.py`), nên `record-review` đã an toàn trên cả luồng mặc định lẫn luồng `ADR-0054`. Tuy nhiên, hàm `_du_dieu_kien_approve(st, a)` — nơi chứa dòng tra trực tiếp `ho = lambda vai: HO_CANON[nc[vai]["model_family"]]` (`.claude/dev/packet_loop.py:2929`) và phép gọi `ho("executor")` ngoài khối `try/except` (`:2949`) — còn được gọi từ **hai cửa khác**: `cmd_mo_lai` (`:3241`) và `cmd_accept` → `_slug_connector` (`:3129`). Đồng thời, `_ds_hop_le` theo §2.4 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:103`) không cấm trạng thái `approved_pending` khi `HO_CANON` chưa có `deepseek`. Hệ quả: với một tệp state `wp<N>.json` bị sửa tay có `state: "approved_pending"`, `luat_adr0054: true`, `executor: "deepseek"`, `reviewer: "google_antigravity"`, `ngu_canh_lease` hợp lệ (`executor.model_family: "deepseek"`), `pending_sha` và `bien_nhan_approve` đúng dạng:
  1. `_load` (cả vế `adr0054` ở `:697-699` lẫn `_ds_hop_le` theo r2) **cho qua**;
  2. Gọi `mo-lai` hoặc `accept` (khi connector có P3) với biên nhận khai họ hợp lệ của `bien_nhan_v2` (như `claude`/`gpt`) khiến `bool(ho_exec)` là `True` tại `:2949`, gọi `ho("executor")` ⇒ **`HO_CANON["deepseek"]` ném `KeyError: 'deepseek'` không được bắt (`rc=1`, traceback thô)**, phá trực tiếp nguyên tắc fail-closed không traceback của `packet_loop.py` (`.claude/dev/packet_loop.py:663,2936`).
- **Bằng chứng:** `.claude/dev/packet_loop.py:697-699`, `.claude/dev/packet_loop.py:2569`, `.claude/dev/packet_loop.py:2929`, `.claude/dev/packet_loop.py:2949`, `.claude/dev/packet_loop.py:3129`, `.claude/dev/packet_loop.py:3156`, `.claude/dev/packet_loop.py:3241`; `.claude/dev/packet_loop_test.py:8280`; `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:103-106`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:190`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - *Vá ở đâu:* `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md` §2.4 (dòng `record-review` và chú thích ngay dưới bảng) và `P09` (§6.2).
  - *Vá thế nào:* Bổ sung chốt bảo vệ chung ngay trong `_du_dieu_kien_approve` (ngay **trước** dòng `:2929`, kiểm tra `nc["executor"]["model_family"] not in HO_CANON or nc["reviewer"]["model_family"] not in HO_CANON` ⇒ `_die(RC_BIEN_NHAN, ...)`) — vừa giữ nguyên chốt ở `cmd_record_review` (để chặn cả luồng mặc định không gọi `_du_dieu_kien_approve` lẫn trường hợp không có `--bien-nhan`), vừa đóng kín mọi cửa gọi `_du_dieu_kien_approve` (`record-review`, `mo-lai`, `accept`). **Lưu ý giữ nguyên từng ký tự dòng `:2929` (`ho = lambda vai: HO_CANON[nc[vai]["model_family"]]`)** để không làm hỏng mỏ neo của đột biến sẵn có `r812_ho_theo_ten_provider` (`.claude/dev/packet_loop_test.py:8280`). *(Hoặc song song, `_ds_hop_le` từ chối `state in ("approved_pending", "cho_chu_kho", "accepted")` khi `executor == "deepseek"` và `"deepseek" not in HO_CANON`, nhưng chốt trong `_du_dieu_kien_approve` đóng lớp cho mọi họ ngoài `HO_CANON` ở đúng nơi tra bảng.)*
  - *Bản vá này có thể đẻ ra gì:* Chốt đặt trước `:2929` trong `_du_dieu_kien_approve` không đụng tới dòng `:2929` nên không phá `r812_ho_theo_ten_provider`, và chỉ kích hoạt khi họ trong `ngu_canh_lease` không có trong `HO_CANON`, nên không đổi hành vi của bất kỳ họ cũ nào (`claude`, `openai`, `gemini`); khi gói 2 thêm `deepseek` vào `HO_CANON`, chốt này tự mở cùng lúc với chốt `record-review`.
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Bổ sung một vế vào `P09`: dựng state `approved_pending` (`luat_adr0054: True`, `executor: deepseek`, `ngu_canh_lease` hợp lệ), chạy `mo-lai --nguyen-nhan ci-do` với biên nhận hợp lệ khai họ `claude` ⇒ phải thoát `rc=11`, không traceback, state giữ nguyên từng byte.
  - *Đột biến:* Gỡ chốt kiểm `model_family not in HO_CANON` trước `:2929` trong `_du_dieu_kien_approve` ⇒ ca mới ở `P09` sập `KeyError: 'deepseek'` (`rc=1`, có traceback), làm đỏ ngay ca này.

---

### `S06` — `P2` — `thieu-dong-bo-protocol-va-luat-quan-tri`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:29`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:109`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:245-250`.
- **Cơ chế hỏng cụ thể:** Khi bổ sung đủ 4 hệ quả E5 của `ADR-0067` vào §8, r2 chèn thêm quy ước dùng nguyên câu chat ngày 24-12-2026 ở §1 (*"Sau khi đặc tả xanh thì đóng băng. Lặp vá, thi công theo phân lớp tới khi approve. Merge và các bước tới đóng theo quy trình"*, nói sau review r1 và **trước khi r2 tồn tại**) làm căn cứ tự đóng băng đặc tả E5 (QĐ2) và căn cứ cấp lease cho write set E5 (QĐ5). Quy ước này tạo ra ba xung đột trực tiếp với luật hiện hành và chính nội dung đặc tả:
  1. **Trái `ADR-0067` QĐ2 và `soan-spec` L7:** Cả `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:42-44` lẫn `.claude/skills/soan-spec/SKILL.md:143-145` đều quy định đặc tả chạm **E5** *không* được đóng băng tự động sau review độc lập mà **chờ chủ kho duyệt băm**. Câu chat ngày 24-12-2026 phát ra trước khi r2 được soạn, không gắn `spec_sha256` của r2 (`59a817b0...` chưa tồn tại lúc nói) và không phải dòng miễn bước tường minh theo `ADR-0060` *Quyền miễn của chủ kho* (`docs/adr/0060-dieu-kien-merge-va-moc-ready.md:216-235`).
  2. **Tự mâu thuẫn với chính §2.5 (`ADR-0071`):** Dòng `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:109` bắt buộc `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` ghi *"`Trạng thái: Accepted`, dẫn comment chủ kho duyệt băm của đặc tả này"*. Nếu làm theo §8 QĐ2 (`:246`: *"comment đóng băng ghi băm và dẫn lời ấy"*), phiên sẽ đóng băng đặc tả mà không có comment duyệt băm nào của chủ kho cho băm r2 — khiến mục tiêu 5 (§5) hoặc bị tắc khi soạn `ADR-0071`, hoặc dẫn một comment tự đóng băng làm giả thành *"comment chủ kho duyệt băm"*.
  3. **Trái `ADR-0067` QĐ5, *Comment ghi hộ* và `INV-23`:** `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:56-58` quy định write set chạm **E5** không cấp lease theo uỷ quyền thường trực mà **hỏi chủ kho** (kèm dữ kiện E5 ở `:28`: diff/phạm vi, lý do, ai được thêm quyền gì), và `:188` chốt nguyên văn ***"Ghi hộ không tự cấp lease hay merge."*** Việc §8 QĐ5 (`:249`) quy định *"Lời ngày 24-12-2026 là lệnh thi công cho packet này; lease dẫn URL bản ghi của lời ấy"* biến một câu chỉ đạo tổng quát trong chat (`docs/PROTOCOL_DA_PHIEN.md:39,86` — `INV-23`) được agent ghi hộ thành lệnh cấp lease E5 trên một bản đặc tả chưa tồn tại lúc nói, bỏ qua bước hỏi chủ kho cấp lease sau khi r2 đóng băng.
- **Bằng chứng:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:29`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:109`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:245-250`; `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:28`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:42-58`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:182-188`; `.claude/skills/soan-spec/SKILL.md:143-145`, `.claude/skills/soan-spec/SKILL.md:213-216`; `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:216-235`; `docs/PROTOCOL_DA_PHIEN.md:39,86`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - *Vá ở đâu:* `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md` §1 (`:29`), §8 (`:245-250`) và (nếu đi phương án miễn bước) §2.5 (`:109`).
  - *Vá thế nào:* Chọn rõ một trong hai đường hợp luật, giữ nhất quán giữa §1, §2.5 và §8:
    - **Đường chuẩn (khuyến nghị, rẻ và khớp trọn `ADR-0067` lẫn §2.5):** Bỏ hai câu tự đóng băng/tự cấp lease dựa vào lời chat tiền-r2 ở §1 (`:29`) và §8 (`:246,249`); ghi thẳng QĐ2 = sau khi review đặc tả `approve`, hỏi chủ kho duyệt đúng `spec_sha256` trên Issue #1899 (đồng thời xin cấp lease E5 theo QĐ5 trong cùng một lượt hỏi mang mã E5 kèm phạm vi 6 tệp, lý do, ai được thêm quyền gì). Một comment duyệt băm + cấp lease của chủ kho (hoặc comment ghi hộ sau khi chủ kho đã duyệt đúng băm đó, không dùng ghi hộ thay thao tác cấp lease) giải quyết đồng thời QĐ2, QĐ5 và đường dẫn *"comment chủ kho duyệt băm"* của `ADR-0071` ở §2.5.
    - **Hoặc đường miễn bước (nếu chủ kho thật sự muốn miễn duyệt băm E5):** Yêu cầu dòng miễn thủ tục tường minh theo `ADR-0060` *Quyền miễn của chủ kho* (`mien_buoc: #1899 … — <lý do>`) do chủ kho xác nhận rõ bước bị miễn, vẫn hỏi chủ kho cấp lease E5 theo QĐ5 (*Comment ghi hộ* không tự cấp lease), và sửa §2.5 (`:109`) để `ADR-0071` dẫn đúng comment miễn + comment đóng băng thay vì ghi sai thành *"comment chủ kho duyệt băm"*.
  - *Bản vá này có thể đẻ ra gì:* Đường chuẩn thêm đúng một lần hỏi E5 sau khi đặc tả approve (đây là điểm hỏi hợp lệ theo danh sách đóng E5 của `ADR-0067`, không phải điểm hỏi tự đặt vi phạm L7), đổi lại loại hoàn toàn nguy cơ lease E5 và `ADR-0071` bị bác lúc audit người (QĐ3) hay lúc duyệt merge (QĐ4).
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Mở rộng `A6` (§6.3) gồm kiểm đối chiếu §8 (`pham_vi_e`) và §2.5 (`ADR-0071`) với `ADR-0067` QĐ2–QĐ5 và *Comment ghi hộ*: xác nhận E5 đòi chủ kho duyệt `spec_sha256` đã tồn tại (hoặc dòng miễn `mien_buoc:` khớp lời dẫn ở §2.5), không dùng lời chat tiền-revision hay `Comment ghi hộ` thay thao tác cấp lease E5, và giữ đủ 4 mục QĐ2–QĐ5 cùng 3 dữ kiện E2 ở §7.
  - *Đột biến:* Giữ câu dùng lời chat trước r2 để tự đóng băng QĐ2 hoặc cấp lease QĐ5 mà §2.5 vẫn đòi *"comment chủ kho duyệt băm"* ⇒ phép đối chiếu `A6` báo đỏ rõ hai điều khoản xung đột.

---

## Đã kiểm và sạch

- **Bảng 8 chốt cổng lease (§2.4) và toàn bộ 53 đầu vào / 36 đột biến của §6.1 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:76-94,153-177`):** Đã mô phỏng từng chốt theo đúng thứ tự 1→8 ngay trước `_kiem_provider_identity` (`ops/lease_publish.py:168-274,1126-1127`). Không có lối lọt nào đưa `deepseek` vào `provider`, `executor`, `reviewer`, 3 trường `*_model_family` hay `granted_by` mà bỏ qua chốt; mọi lease không nhắc `deepseek` (`cl`, `ag`, `cu`, `vo_vai`) đi qua early-return sau chốt 2 nên không đổi hành vi (`L14`), ngoại trừ `granted_by: deepseek` đi vào chốt tên provider mã `4` (`L13`). Cả 53 đầu vào và 36 đột biến đều khớp mã/lý do; `L15` + vế `t190`/`t191` khớp `_liet_ke_chot_kiem` (`ops/lease_publish_test.py:10772-10815`), đăng ký `t312` qua `_dot_bien_wp1846` (`ops/lease_publish_test.py:19216-19240`) giữ nguyên mẫu số `106` của `t139`, và dùng `_kiem_sach` + `GITHUB_ACTOR` rỗng tránh đỏ `t125` (`ops/lease_publish_test.py:105-120,5820-5920`).
- **Tính hợp lệ của mọi trạng thái sống trong `_ds_hop_le`, đường đọc/ghi state và state cũ không có `deepseek` (`.claude/dev/packet_loop.py`):**
  - Đã kiểm toàn bộ `CHUYEN_HOP_LE` (`.claude/dev/packet_loop.py:199-231`) và mọi lệnh chuyển state (`cmd_init`, `cmd_record_lease`, `cmd_begin_attempt`, `cmd_void_attempt`, `cmd_transition`, `cmd_record_review`, `cmd_record_rescue`, `_xet_dung`, `_vao_rescue`): không có đường hợp lệ nào đưa packet `deepseek` rời `awaiting_lease` sang `blocked` hay bất kỳ trạng thái nào khác mà không đi qua `record-lease --lease-ref` (vì đường cũ bị chặn mã `7` ở `P10`), và không lệnh nào (`void-attempt`, `record-rescue`, `begin-attempt`, `blocked`) xoá `ngu_canh_lease`; cấp lại lease dùng `--state-dir` mới từ `init` (`awaiting_lease`). Do đó không trạng thái hợp lệ nào của packet `deepseek` bị `_ds_hop_le` khoá oan.
  - Đã kiểm mọi nơi gọi `_save` và đọc state trong `.claude/dev/packet_loop.py`: trừ `cmd_init` tạo state mới (không ghi đè, `:803`), mọi lệnh ghi state và mọi lệnh đọc (`status`, `next-comment` qua `_reader_state` `:1414-1445`, kể cả v3 qua `_1174_state` `:5592`) đều đi qua `_load`.
  - State cũ v1/v2 không nhắc `deepseek` không bị đổi hành vi (§2.2 #5, `.claude/dev/packet_loop.py:678-681`).
- **Chốt mã `11` của `record-review` và các lệnh không đọc `HO_CANON` (`.claude/dev/packet_loop.py`):**
  - Tại `cmd_record_review` (`.claude/dev/packet_loop.py:1186-1255`), các bước `:1187-1246` không tra `HO_CANON` và không ghi state; đặt chốt mã `11` trước `:1249` đứng trước cả `_du_dieu_kien_approve` lẫn `_xet_dung` trên cả luồng mặc định lẫn `ADR-0054`, có hay không có `--bien-nhan` (`P09`).
  - Đã quét mọi lệnh còn lại trong `.claude/dev/packet_loop.py`: `kiem-merge` (`:3897-4090`), `kiem-dong-wp` (`:4289-4347`), `kiem-verdict` (`:7660-7748`), `doi-chieu-uy-quyen` (`:1553-1620`), `record-codex-call` (`:1344-1360`) và `ops/bien_nhan_v2.py` (`:1-1672`) đều không đọc `HO_CANON` của `packet_loop.py` và không phát sinh lỗi chưa bắt với họ `deepseek`.
- **Mô phỏng trọn script §6.3 trên `docs/PROTOCOL_DA_PHIEN.md` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:213-233`):** Đã duyệt toàn bộ 1971 dòng của `docs/PROTOCOL_DA_PHIEN.md` và mô phỏng chính xác regex tách đoạn `(?m)^(?=#{2,3} |```)` cùng regex khớp khoá trên từng khối `yaml`:
  - Khớp đúng 7 vị trí dương (`DUONG`): `3.2/-/executor` (`:233`), `4/executor/executor` (`:337`), `4/executor/provider` (`:338`), `4/executor/model_family` (`:339`), `7/executor/provider` (`:574`), `7/executor/model_family` (`:575`), `7/executor/executor` (`:613`).
  - Khớp đúng 6 vị trí âm (`AM`): `4/executor/reviewer` (`:342`), `7/executor/reviewer` (`:598`), `7/reviewer/provider` (`:661`), `7/reviewer/model_family` (`:663`), `7/land_operator/provider` (`:712`), `7/land_operator/model_family` (`:714`).
  - Không có khối `yaml` nào khác từ §8 đến §20 (`:729-1971`). Trên nền hiện tại, `co == []` (thiếu cả 7), `AM <= set(khong)` đúng, và `A5` thiếu đủ 6 mục (`api_ban_va`, `du_kien_dong_them`, `chi_dinh_executor`, `` `executor: deepseek` `` ở §4 `:318-397`; `_kiem_deepseek` ở hai dòng `ADR-0045` `:1762` và `ADR-0071` của §20). Phản chứng hoán đổi `7/executor/executor` ↔ `7/reviewer/provider` làm `sorted(co) == sorted(DUONG)` sai như đặc tả nêu.
- **Đối chiếu Q1–Q8, các ADR khác và chuẩn đầu tệp / §7 / §9:**
  - Q1–Q8 được ánh xạ nhất quán vào §2.1–§2.5 (trừ mâu thuẫn tự đóng băng/cấp lease E5 ở `S06`).
  - Khớp `ADR-0036`, `ADR-0041`, `ADR-0053`, `ADR-0055`, `ADR-0060` (M1, M3, M7), `ADR-0069` (Q1–Q4: dòng khai trần đầu tệp `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:1-3`, §7 phân tách rõ trục Q2 với trần kích thước `ADR-0053` + đủ 3 dữ kiện E2, §9 đếm đúng 3 lần cho hai lớp `loi-phep-do-thanh-dat` và `bang-chung-kiem-trong` kèm yêu cầu ghi sổ `xet_lai_cach_lam` neo lượt 1).
  - Phạm vi sửa §2.6 (`docs/PROTOCOL_DA_PHIEN.md` §0, §3.2, §4, §7, §20) không đụng 7 đơn vị khoá `INV_KHOA_PROTOCOL` K01–K07 của `ADR-0068` (`.claude/dev/packet_loop.py:1703-1715`), và số đếm 69 → 70 ADR ở `A1` khớp bảng §20 (`docs/PROTOCOL_DA_PHIEN.md:1730-1812`).

---

## Không đo được

- **Bản thử nêu ở §1, §3, §6 và §10** (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:49-61,139,173-176,193,200-208,236,275-279`: 389 dòng thêm, 53/53 đầu vào, 36/36 đột biến cổng lease, 7/7 ca và 24/24 đột biến máy trạng thái, 347/351 `ops/lease_publish_test.py`, 2033 ca `.claude/dev/packet_loop_test.py`, `ruff`, `adr-song`, `doctrine-scan`): nằm ngoài kho, reviewer không đọc và không chạy được — ghi nhận là lời khai của người soạn, không tính là bằng chứng và không tính là lỗi.
- **SHA-256 đặc tả** (`59a817b0fec9a5c1857c9832be5fd2e918aaa6e9eb4bae9ee1495a720fbbdbbb`): không tự tính vì lượt review chỉ đọc, không chạy lệnh terminal.
- **Toàn văn ba tệp `docs/adr/0045-*.md`, `docs/adr/0050-*.md`, `docs/adr/0068-*.md`:** Do không được chạy lệnh liệt kê thư mục và tên tệp chính xác không xuất hiện trong các tệp đã đọc, reviewer đối chiếu ba ADR này gián tiếp qua bảng định tuyến §20 (`docs/PROTOCOL_DA_PHIEN.md:1762,1767,1784`), các mục §1.1/§8/§8.3 (`docs/PROTOCOL_DA_PHIEN.md:48-90,785,876-940`), `docs/THE_VONG_VA_REVIEW.md`, `ops/bien_nhan_v2.py:180-205` và `INV_KHOA_PROTOCOL` (`.claude/dev/packet_loop.py:1703-1715`); các chi tiết ngoài các nguồn này chưa đọc trực tiếp. *(Các ADR 0036, 0041, 0053, 0055, 0060, 0067, 0069 đã đọc nguyên văn.)*
- **Số đo từ GitHub/remote và lịch sử chat ở §1** (số đo 14/18, 15/18, 12/12 ở Issue #1899; PR #1726, #1623, #1185; `ai-dang-giu` trên mọi nhánh remote; `ADR-0071` chưa dùng trên nhánh khác; so sánh commit `679d621` với `9e72107`; nguyên văn đoạn chat ngày 24-12-2026 ngoài kho): không truy cập mạng, GitHub hay chat ngoài kho trong lượt chỉ đọc.
- **Hành vi trên Windows và chất lượng bản vá DeepSeek trên packet thật:** Chưa có mã/lượt chạy, thuộc lượt CI Windows của PR và kỳ xem lại sau 3 packet thật (§2.5(i), §10).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-THI-CONG",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "59a817b0fec9a5c1857c9832be5fd2e918aaa6e9eb4bae9ee1495a720fbbdbbb",
  "luc": "2026-12-25T01:45:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S02",
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "muc": "P2"
    },
    {
      "id": "S03",
      "class_slug": "cong-bien-nhan-luong-ngu-va-ho-canon",
      "muc": "P2"
    },
    {
      "id": "S06",
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "finding_ids": [
        "S02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "cong-bien-nhan-luong-ngu-va-ho-canon",
      "finding_ids": [
        "S03"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "loi-phep-do-thanh-dat",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "bang-chung-kiem-trong",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "finding_ids": [
        "S06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S01",
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:76-94,156-172 gom đủ 8 chốt vào _kiem_deepseek gọi thẳng từ kiem() trước _kiem_provider_identity (ops/lease_publish.py:1126-1127), đóng kín cả 4 vế của S01 (L02, L03, L06, L07, L08, L09, L16, L17)."
    },
    {
      "finding_id_truoc": "S02",
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:99-103,185,187 đã thêm _ds_hop_le, P04 và P10, nhưng chưa neo _ds_hop_le trước _1174_same_family (.claude/dev/packet_loop.py:675, khiến 2 vế P06 ra rc=4 thay vì 8 nếu đặt ở vi_pham :683), P06 chỉ thử trên gốc executor deepseek (bỏ hở state claude/google_antigravity), và chưa neo chốt vai init (rc=4) trước _identity (:785-795, rc=2)."
    },
    {
      "finding_id_truoc": "S03",
      "class_slug": "cong-bien-nhan-luong-ngu-va-ho-canon",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:104-106,117,119,190 đã bịt cmd_record_review trên cả hai luồng và gỡ mâu thuẫn §2.5(h)/(k), nhưng HO_CANON[nc[vai]['model_family']] trong _du_dieu_kien_approve (.claude/dev/packet_loop.py:2929,2949) vẫn chưa được bảo vệ cho hai cửa gọi còn lại là cmd_mo_lai (:3241) và cmd_accept/_slug_connector (:3129) trên state approved_pending sửa tay có executor deepseek."
    },
    {
      "finding_id_truoc": "S04",
      "class_slug": "loi-phep-do-thanh-dat",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:161,167-170,174-176,187-189,193 sửa đủ cả 5 lỗi hạ tầng test/đột biến của lượt 1: P08 dùng r812_bo_h_check (.claude/dev/packet_loop_test.py:8235), L12 đổi nhóm reviewer, L13 dùng gốc cl và assert cụm tên provider, L15 neo _kiem_deepseek trực tiếp trong kiem() + t190/t191 + t312/_dot_bien_wp1846 giữ mẫu số t139=106 + _kiem_sach/t125, và bổ sung đủ đột biến L06/P06/P07."
    },
    {
      "finding_id_truoc": "S05",
      "class_slug": "bang-chung-kiem-trong",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:47-59,119,201-233 thay đếm gộp bằng script neo theo mục và role của khối yaml (mô phỏng khớp đúng 7 vị trí dương, 6 vị trí âm, 6 chuỗi A5 trên docs/PROTOCOL_DA_PHIEN.md:223-728,1762) và đo đủ 6 vị trí cổng §20 protocol đúng soan-spec L6(e)."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:239,245-249 đã thêm đủ dữ kiện E2 và 4 mục QĐ2-QĐ5, nhưng ở :29,246,249 lại dùng lời chat trước r2 làm lệnh tự đóng băng đặc tả E5 và lệnh cấp lease E5, trái ADR-0067 QĐ2/QĐ5 và Comment ghi hộ (docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:42-58,188), soan-spec L7 (.claude/skills/soan-spec/SKILL.md:143-145) và tự mâu thuẫn với §2.5 (:109) đòi dẫn comment chủ kho duyệt băm."
    },
    {
      "finding_id_truoc": "S07",
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md:115,127-129,206 cập nhật đủ §4 protocol (surface/transport/du_kien_dong_them/chi_dinh_executor/reviewer/executor_*), câu land_operator ở §7, cột cổng dòng ADR-0045 ở §20 kèm kiểm A5, và chốt rõ mẫu số ADR-0041 ở §2.5(f)."
    }
  ]
}
```
