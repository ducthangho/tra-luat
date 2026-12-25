VERDICT: approve

## Thông tin đối tượng review

- **Đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md` (Issue #1899, clone kho tại commit `332d86fd9b652c57250c1eb41d70ab0918095155`).
- **SHA-256 đặc tả (như được giao):** `b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186` *(reviewer chỉ đọc, không chạy lệnh terminal nên **không tự tính băm**).*
- **Bề mặt thực tế:** `google_antigravity` / họ model `gemini` / chỉ đọc trong thư mục kho được giao.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu toàn bộ 3 finding mở của lượt 2 (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG/review/r2-l2/VERDICT.md`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG/review/verdict_lop/dac_ta-2.json`) trên `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md` và mã nền:

| Finding lượt 2 | `class_slug` | Nhãn | Bằng chứng tự đọc trên r3 và mã nền |
|---|---|---|---|
| `S02` | `lo-vai-va-danh-tinh-hai-cong` | `ĐÃ VÁ THẬT` | Cả 3 kẽ hở lượt 2 và 2 điểm mù tự phát hiện đều đã đóng khớp `.claude/dev/packet_loop.py`: (1) `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:119` neo `_ds_hop_le` ngay trước `_1174_same_family` (`.claude/dev/packet_loop.py:675`), trong khối `try` sẵn có (`:663-705`), ném `ValueError` ra `8` (không đặt vào `vi_pham` `:683`), khoá bởi đột biến `P06` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:213`); (2) `:113` định nghĩa phạm vi kích hoạt không phân biệt hoa thường trên đủ 6 trường (`executor`, `reviewer`, `executor_identity`, `reviewer_identity`, `ngu_canh_lease.executor`, `ngu_canh_lease.reviewer`), `:109` bắt buộc đủ `reviewer_identity` và hai vế `ngu_canh_lease` sau `awaiting_lease`, và `P06` (`:209-213`) bổ sung 2 gốc không dùng executor `deepseek` (`claude`+AG, AG+`claude`) cùng 6 ca đột biến phạm vi/luồng; (3) `:120` neo chốt vai `cmd_init` (`4`) trước hai lời gọi `_identity` (`.claude/dev/packet_loop.py:785-788`, `2`), khoá bởi `P04` (`:207`) với đủ cả hai vế có/không cờ danh tính; (4) `:126` và `P08` (`:215`) khớp thứ tự sẵn có của `_verify_lease_ref` (`.claude/dev/packet_loop.py:2803-2869`: hình dạng `2` → cổng lease `7` → so state `4`). |
| `S03` | `cong-bien-nhan-luong-ngu-va-ho-canon` | `ĐÃ VÁ THẬT` | `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:111,123,128` bổ sung `_doi_ho_canon(nc)` ngay trước dòng `ho = lambda vai: HO_CANON[nc[vai]["model_family"]]` (`.claude/dev/packet_loop.py:2929`) trong `_du_dieu_kien_approve` — giữ nguyên từng ký tự dòng `:2929` để không phá mỏ neo `r812_ho_theo_ten_provider` (`.claude/dev/packet_loop_test.py:8280`), chặn sạch `KeyError: 'deepseek'` tại `:2949` ở cả ba cửa gọi (`cmd_record_review:1249`, `_slug_connector:3129`, `cmd_mo_lai:3241`); đồng thời `:124` bổ sung `_doi_ho_canon(nc)` ngay sau dòng `slug_cn` (`.claude/dev/packet_loop.py:3156`) của `cmd_accept` để chặn luôn nhánh connector sạch (bảo toàn `r834_xet_dung_truoc_h` `.claude/dev/packet_loop_test.py:8986-8987` và không đổi hành vi packet họ cũ). Bốn ca `P09a`–`P09d` (`:217-222`) khoá trọn cả ba lệnh và hai luồng. |
| `S06` | `thieu-dong-bo-protocol-va-luat-quan-tri` | `ĐÃ VÁ THẬT` | Toàn bộ lỗi thẩm quyền E5 của lượt 2 đã gỡ sạch: `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:29` hạ lời chat ngày 24-12-2026 xuống chỉ đạo quy trình, nêu rõ không neo băm nên không phải duyệt băm và không phải lệnh cấp lease; `:287-292` (§8) đòi chủ kho duyệt đúng `spec_sha256` sau khi review approve (QĐ2, khớp comment `ADR-0071` dẫn ở `:130`), `human_audited` (QĐ3), duyệt merge neo SHA (QĐ4), chủ kho cấp lease không dùng uỷ quyền thường trực (QĐ5), gộp hỏi QĐ2+QĐ5 trong một lượt mã `E5` kèm đủ dữ kiện E5, và ghi hộ đúng `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:182-188` (*"Bản ghi hộ không tự cấp lease hay merge; thiếu lời của chủ kho cho đúng băm ấy thì dừng"*); `:74,136,139-140` cấm phiên điều phối tự điền `chi_dinh_executor` hay tự cấp lease `deepseek`, gắn mã `E2` ở §2.5(f) và `E5` ở §2.5(i), kèm bảng đối chiếu `A6` (`:244-252`). *(Lưu ý: sót nhỏ mới ghi nhận ở §2.5(g) và §7 về gắn mã E được tách thành `S08` mức `P3`.)* |

---

## Bảng lớp (ADR-0060, ADR-0068)

Ghi chú phân loại slug: giữ nguyên toàn bộ `class_slug` của các lượt trước; không mở slug mới vì `S08` thuộc cùng cơ chế đồng bộ quy tắc quản trị / mã E của lớp `thieu-dong-bo-protocol-va-luat-quan-tri`. *(Khối JSON `verdict_lop.v1` cuối cùng chỉ chứa đúng 3 lớp mở ở lượt 2 theo `ADR-0069` Q5 và `.claude/dev/packet_loop.py:7720,7735`; các lớp đã đóng từ lượt 2 và lớp sạch được trình bày đủ trong bảng này.)*

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Mọi đường vào của cổng lease và máy trạng thái chặn `deepseek` khỏi vai reviewer, chặn mượn họ `deepseek` ở mọi state/lease (kể cả gốc khác `deepseek`), neo đúng thứ tự chốt và không khoá oan state hợp lệ. | 28 | — | `dong` | — |
| `cong-bien-nhan-luong-ngu-va-ho-canon` | Mọi nơi tra `HO_CANON` và mọi cửa gọi `_du_dieu_kien_approve` (`record-review`, `mo-lai`, `accept`, kể cả connector sạch) đều thoát mã `11` không traceback trên họ `deepseek`, không đổi hành vi họ cũ và giữ nguyên mỏ neo đột biến sẵn có. | 12 | — | `dong` | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Đặc tả đồng bộ hoàn toàn với `docs/PROTOCOL_DA_PHIEN.md`, các ADR viện dẫn (`ADR-0060`, `ADR-0067`, `ADR-0069`) và `soan-spec` L7; không lấy lời trước khi có băm làm thẩm quyền, mọi câu chờ/hỏi chủ kho đều mang đúng mã E và phạm vi mã E nhất quán giữa §2.5, §7, §8 và `A6`. | 18 | `S08` | `mo` | `P3` |
| `loi-phep-do-thanh-dat` | Mọi ca nghiệm thu và đột biến ở §6.1–§6.3 dựng được đầu vào thật, khớp mã nền và hạ tầng test (`_dot_bien_wp1846`, `t190`/`t191`, `MUTANTS`, `CliSapDo`), và từng đột biến giết đúng ca đích. | 34 | — | `sach` *(đã đóng từ lượt 2)* | — |
| `bang-chung-kiem-trong` | Tiêu chí kiểm chuỗi protocol đo theo vị trí (dương/âm/phản chứng) và lời khai "0 cổng" đo đủ 6 vị trí cổng §20 protocol (`soan-spec` L6). | 10 | — | `sach` *(đã đóng từ lượt 2)* | — |
| `pham-vi-1174-va-ho-canon-doi-goi2` | Phạm vi §4 hoãn `launcher.py`, `bien_nhan_v2.py`, `HO_CANON` sang gói 2 và ranh giới `_1174_*` không làm vỡ các lệnh khác của máy trạng thái. | 11 | — | `sach` | — |
| `chuan-muc-dau-tep-va-khoa-adr0068` | Dòng khai trần đầu tệp (`ADR-0055`, `ADR-0053`, `ADR-0069`), write set, phân loại `sensitive`/`windows: required`, bộ đếm §9 và phạm vi §2.6 không chạm 7 đơn vị khoá K01–K07 của `ADR-0068`. | 12 | — | `sach` | — |
| `ca-khong-do-dau-ra-hop-dong` | Toàn bộ ca §6.1–§6.2 đi qua cổng/dòng lệnh thật, không bỏ qua giao diện hợp đồng. | 27 | — | `sach` | — |
| `huong-dan-goi-agent-khong-dong-bo` | Không sửa skill/adapter gọi agent trong gói 1 (hoãn sang gói 2 theo Q6). | 4 | — | `sach` | — |
| `hoan-tac-cach-ly-thieu-trang-thai` | Không tạo vùng cách ly hay trạng thái tạm mới cần hoàn tác. | 2 | — | `sach` | — |

---

## Chi tiết từng finding

### `S08` — `P3` — `thieu-dong-bo-protocol-va-luat-quan-tri`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:137` (§2.5 điều g), `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:252` (§6.3 bảng `A6` dòng `Điểm hỏi`), `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:282` (§7 `luat_dung`).
- **Cơ chế hỏng cụ thể:** Hai chỗ nhỏ còn sót trong lớp gắn mã E theo `soan-spec` L7 và `ADR-0067`:
  1. **§2.5(g) thiếu mã E trên luật chờ chủ kho duyệt merge của `ADR-0071`:** Ngay phía trên, §2.5(f) (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:136`) gắn tường minh mã `E2` cho việc không dùng uỷ quyền thường trực cấp lease `deepseek`, và phía dưới §2.5(i) (`:139`) gắn tường minh mã `E5` cho lần xem lại sau 3 packet; nhưng ở giữa, §2.5(g) (`:137`) quy định *"lượt duyệt merge của chủ kho neo SHA (`ADR-0060` M7) là lượt đọc ấy. Packet DeepSeek không đi đường tự merge của `ADR-0067`"* mà không ghi mã E (tức `E2` vì quyền duyệt merge packet DeepSeek chỉ chủ kho có, hoặc `E4`/`E5` nếu packet chạm E4/E5). Nếu người thi công chép nguyên §2.5(g) vào `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` mà không tự bổ sung mã `E2`, điều g sẽ thiếu mã E theo `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:33` và có thể bị bắt ở dòng 5 bảng `A6` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:252`: *"mọi câu nói tới hỏi hay chờ chủ kho đều có mã E"*).
  2. **§7 (`:282`) thu hẹp câu tóm tắt `E2` của packet #1899:** Câu *"Điểm hỏi chủ kho của packet này: E2 ở gạch đầu, và ba điểm E5 ở §8 (duyệt băm cùng cấp lease; audit; duyệt merge). E1 và E3 theo `ADR-0067` khi phát sinh. Không có điểm hỏi nào khác"* liệt kê `E1 và E3` khi phát sinh mà quên gộp các tình huống `E2` khác của `ADR-0067` áp dụng cho chính packet này (`windows: required` ở `:10` → máy Windows offline quá hạn hoặc ca đỏ trong write set theo `ADR-0060` M3; `full_mutant_audit` không chạy được theo M9; chạm số lần push theo M5).
  - **Vì sao xếp `P3` (không chặn approve):** (a) Không gây hành vi sai ở bất kỳ cổng mã nào, không hạ hay lách bất kỳ chốt E5 nào của #1899 (§8 QĐ2–QĐ5 và *Comment ghi hộ* đã đầy đủ và đúng luật), không sai Q1–Q8; (b) theo `ADR-0067:25,33,194` và `.claude/skills/soan-spec/SKILL.md:140-141`, mã E cho việc giữ quyền duyệt merge packet DeepSeek không chạm E4/E5 là duy nhất `E2` (cùng căn cứ như §2.5(f) ngay trên), nên người thi công soạn `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` (mục tiêu 5) có thể ghi thẳng mã `E2` (hoặc `E4`/`E5` khi chạm E4/E5) ngay trong điều g mà không trái bất kỳ chữ nào của §2.5(g) và làm `A6` xanh trọn vẹn; (c) khi thi công #1899, `ADR-0060` M3/M5/M9 và `ADR-0067` vốn có thẩm quyền cao hơn câu tóm tắt §7 nếu phát sinh `E2` vận hành.
- **Bằng chứng:** `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:10`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:136-139`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:244-252`, `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:279-282`; `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:25`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:33`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:194`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:229-235`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:248-250`; `.claude/skills/soan-spec/SKILL.md:139-142`; `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:44,51-56,102-104,167-169`.
- **Đề xuất vá cả lớp ở một chỗ:**
  - *Vá ở đâu:* Khi thi công mục tiêu 5 (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`, điều g) và — nếu có bản đặc tả kế sau — §2.5(g) + §7 (`:282`).
  - *Vá thế nào:* Trong điều g của `ADR-0071`, bổ sung đúng một mệnh đề sau `ADR-0060 M7`: *"(câu hỏi mang mã E2 vì quyền duyệt merge packet DeepSeek chỉ chủ kho có, hoặc E4/E5 nếu packet chạm E4/E5)"*; và hiểu câu cuối §7 là *"E1, E2 khác và E3 theo `ADR-0067` khi phát sinh"* (bao gồm M3/M5/M9 của `ADR-0060`).
  - *Bản vá này có thể đẻ ra gì:* Không mở thêm điểm hỏi mới và không đổi đường tự merge của packet không dùng DeepSeek; chỉ đồng bộ đúng mã E sẵn có trong bảng đóng `ADR-0067`.
- **Ca + đột biến khoá cả lớp:**
  - *Ca:* Dòng 5 `Điểm hỏi` của `A6` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:252`): khi review mã PR #1899, rà mọi câu nhắc hỏi/chờ chủ kho trong `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` (cả ba điều f, g, i) đều mang mã E thuộc E1–E5 khớp `ADR-0067`.
  - *Đột biến:* Bỏ cụm mã `E2` ở điều g trong `ADR-0071` ⇒ phép đối chiếu `A6` dòng `Điểm hỏi` báo đỏ đúng câu chờ duyệt merge thiếu mã E.

---

## Đã kiểm và sạch

- **Bảng thứ tự chốt với chốt sẵn có ở §2.4 và toàn bộ lệnh khác của `.claude/dev/packet_loop.py` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:115-126`):**
  - `_load`: đặt `_ds_hop_le` ngay trước `_1174_same_family` (`.claude/dev/packet_loop.py:675`), trong `try` (`:663-705`), ném `ValueError` → `RC_STATE (8)`. Hai kiểm tra đứng trước (`:669-674`: state retired và `*_identity` không phải dict / codex khác `openai`) đều đã trả `8`, không va chạm.
  - `cmd_init`: đặt chốt vai (`4`) trước hai lời gọi `_identity` (`.claude/dev/packet_loop.py:785-788`, `2`); chốt giới hạn dương (`:784`, `2`) không ảnh hưởng các ca dùng mặc định dương.
  - `cmd_record_lease` đường cũ: sau chốt loại trừ hai đường (`:981`, `2`), `_xet_dung` (`:984`, no-op cho `record-lease`) và `awaiting_lease` (`:985`, `8`), sau nhánh `moi_co` (`:989`), trước `_kiem_luoc_do_lease` (`:993`).
  - `cmd_record_review`: sau đúng ba chốt sẵn có (`state != "reviewing"` `:1188` → `8`; `a.provider != st["reviewer"]` `:1190` → `4`; `_check_runtime_identity` `:1194` → `2`/`4`), trước mọi chốt còn lại (`:1204-1249`) và trước mọi lần ghi state (`:1256`), áp cho cả luồng mặc định lẫn `ADR-0054`, có hay không có `--bien-nhan`.
  - `_du_dieu_kien_approve`: `_doi_ho_canon(nc)` ngay trước `:2929`, giữ nguyên từng ký tự dòng `:2929` cho đột biến `r812_ho_theo_ten_provider` (`.claude/dev/packet_loop_test.py:8280`).
  - `cmd_accept`: `_doi_ho_canon(nc)` ngay sau `slug_cn` (`:3156`), trước quyết định P3 (`:3159`), `_xet_dung` (`:3166`) và `_save` (`:3167`). Thứ tự này giữ nguyên mọi mỏ neo đột biến `r834_*` (`.claude/dev/packet_loop_test.py:8986-8987`) và giúp `P09c` đi vào `_slug_connector` trước rồi mới tới chốt ở `cmd_accept` (`P09d`).
  - `record-lease --lease-ref` và `begin-attempt` (`:126`): khớp đúng `_verify_lease_ref` (`.claude/dev/packet_loop.py:2803-2869`: hình dạng `2` → `lease_publish check` `7` → so identity state `4`) và `cmd_begin_attempt` (`:1015-1041`: lease trong state `8` → provider `4` → bộ bốn `2` → so state `4`).
  - Đã quét mọi lệnh còn lại của `.claude/dev/packet_loop.py` (`void-attempt:1058`, `chup-anh-doctor:1117`, `transition:1303`, `record-codex-call:1344`, `nang-tran:1362`, `record-rescue:1376`, `record-post:1399`, `_reader_state:1414`, `guard:1516`, `chu-kho-duyet:3275`): không có va chạm thứ tự nào bị bỏ sót.
- **Phạm vi kích hoạt 6 trường của `_ds_hop_le` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:109,113`):**
  - Không khoá oan state hợp lệ của packet `deepseek`: `CHUYEN_HOP_LE["awaiting_lease"] == ()` (`.claude/dev/packet_loop.py:201`), đường cũ bị chặn mã `7` (`P10`), nên mọi packet `deepseek` rời `awaiting_lease` chỉ qua `_apply_lease_ref` (`:2880`), vốn luôn ghi đủ `ngu_canh_lease` kể cả khi `luat_adr0054=False`; không lệnh nào (`begin-attempt`, `void-attempt`, `transition`, `record-rescue`, `nang-tran`, `_xet_dung`) xoá `ngu_canh_lease` hay `*_identity`.
  - Không khoá oan state của provider khác: state không nhắc `deepseek` ở 6 trường danh tính đi thẳng qua `_ds_hop_le`, giữ nguyên `rc=0`/`4`/`8` cũ (kể cả khi `finding_id` hay ghi chú chứa chữ `deepseek`).
  - Không lọt state sửa tay nhắc `deepseek`: cả 6 trường danh tính được quét không phân biệt hoa thường; riêng `reviews[i].provider == "deepseek"` trên state khác vẫn bị bất biến `so` (`.claude/dev/packet_loop.py:686`) chặn mã `8`.
- **`_doi_ho_canon`, mọi nơi đọc `HO_CANON` và tương thích packet cũ (`.claude/dev/packet_loop.py`):**
  - Danh sách ở `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:128` đầy đủ: ngoài khai báo `:2569`, `HO_CANON` chỉ được đọc ở phép kiểm tập con `:2899`, dòng `:2929` (và hai chốt mới ở `cmd_record_review` và `_doi_ho_canon`); `_du_dieu_kien_approve` có đúng 3 nơi gọi (`cmd_record_review:1249`, `_slug_connector:3129`, `cmd_mo_lai:3241`). Nhánh `_1174_advisory_reopen_lane` (`:3186-3193`) chỉ mở cho target WP1174 với `codex_service`, không lọt với DeepSeek.
  - Ở `cmd_accept`, `_doi_ho_canon(nc)` không đổi hành vi của packet cũ (`claude`, `openai`, `gemini`), vì mọi họ trong `MODEL_FAMILIES` đều đã có sẵn trong `HO_CANON` (`.claude/dev/packet_loop.py:2569`).
- **Bảng §6.2 — `P04`, `P06`, `P08`, `P09a`–`P09d` (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:207-222`):**
  - Toàn bộ đầu vào đều dựng được bằng fixture thật của `.claude/dev/packet_loop_test.py` (kể cả `P09b`–`P09d` từ gốc `approved_pending` Claude sửa sang DeepSeek đủ bộ bốn qua `_load`, cùng biên nhận họ `claude` mặc định của `_bn812` `:7902`).
  - Mã thoát khớp mã nền: `P04` (`4`), `P06` (`0` cho 3 gốc, `8` cho 19 ca hỏng), `P08` (`7; 2; 4`, neo đúng `r812_bo_h_check:8235`, `r812_bo_role_lease:8261`, `r812_r7_lease_init_identity:8642`), `P09a`–`P09d` (`11`, state nguyên byte, không traceback).
  - Mọi đột biến đều làm đỏ đúng ca đích: đặc biệt đột biến `P09b`/`P09c` bỏ `_doi_ho_canon` theo verdict làm `:2949` ném `KeyError: 'deepseek'` khi gọi CLI qua `run()`, và trong harness của `.claude/dev/packet_loop_test.py` chỉ `CliSapDo` mới xếp `TIN_DUNG_GIA`, nên assertion của `ds1899_*` kiểm mã/traceback/tên ngoại lệ giết đột biến hợp lệ; đột biến 3 của `P09a` (chỉ chặn luồng mặc định) bị giết ở vế `ADR-0054` + không `--bien-nhan` vì `_du_dieu_kien_approve` (`:2895`) in `"review phải kèm --bien-nhan"` thay vì thông báo `HO_CANON`/`deepseek`.
- **Cổng lease (§2.4, §6.1), protocol (§2.6), §6.3 A1–A5, §3 và §9:**
  - `ops/lease_publish.py`: `_kiem_deepseek` đặt giữa `BAT_BUOC` (`:1123-1125`) và `_kiem_provider_identity` (`:1126`), kết hợp cập nhật kiểm họ ở `:217,261` (giữ `MODEL_FAMILIES` 3 họ, khoá bởi `L01`/`L02`); phần §6.1, §2.6 và §6.3 A1–A5 không đổi nội dung so với r2 đã sạch (chỉ cập nhật mốc giờ chạy lại và bổ sung bảng `A6`).
  - §3 (`:160`) 6 tệp / 429 dòng ≤ 450 (`ADR-0053`, dừng trước review nếu vượt); §9 (`:298-315`) đếm khớp `ADR-0069` Q3–Q4 (`3, 3, 2, 2, 2, 2, 2, 2`), dẫn hai comment `xet_lai_cach_lam`.

---

## Không đo được

- **Bản thử ngoài kho nêu ở §1, §3, §6 và §10** (`ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:48-61,160,198-204,224-228,240-244,275,342-355`: 429 dòng thêm, 53/53 đầu vào & 36/36 đột biến cổng lease, 9/9 ca & 32/32 đột biến máy trạng thái, 503/2035 ca & 85 đột biến sẵn có, quét 21 lệnh × 9 trạng thái và 222+128+63 lượt sửa state, số chạy trọn bộ từ r2, `adr-song`, `doctrine-scan`, `ruff`): nằm ngoài kho, reviewer không đọc và không chạy được — ghi nhận là lời khai của người soạn, không tính là bằng chứng và không tính là lỗi.
- **SHA-256 của `ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md`** (`b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186`): không tự tính vì lượt review chỉ đọc, không chạy lệnh terminal.
- **Toàn văn bốn tệp `docs/adr/0036-*.md`, `0045-*.md`, `0050-*.md`, `0068-*.md`:** Do chỉ đọc và không chạy lệnh liệt kê thư mục, bốn ADR này được đối chiếu gián tiếp qua bảng định tuyến §20 (`docs/PROTOCOL_DA_PHIEN.md:1749,1762,1767,1784`), `ops/bien_nhan_v2.py` và `.claude/dev/packet_loop.py` *(các ADR `0041`, `0053`, `0055`, `0060`, `0067`, `0069` đã đọc trực tiếp)*.
- **Số đo GitHub/remote và lịch sử chat ở §1, §9** (số đo 14/18, 15/18, 12/12 trên Issue #1899; PR #1726, #1623, #1185; `ai-dang-giu` mọi nhánh; nhánh dùng `ADR-0071`; so sánh `679d621` với `9e72107`; nội dung hai comment `xet_lai_cach_lam` ở `:315`; nguyên văn chat ngày 24-12-2026): không truy cập mạng, GitHub hay lịch sử ngoài kho.
- **Lượt CI Windows, `chu-kho-duyet` vượt chốt hiện vật trên `origin/master` và chất lượng DeepSeek trên packet thật:** Chưa có mã/lượt chạy, đo ở bước thi công và kỳ xem lại sau 3 packet (§2.5(i), §10).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-THI-CONG",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186",
  "luc": "2026-12-25T03:05:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "S08",
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "cong-bien-nhan-luong-ngu-va-ho-canon",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "finding_ids": [
        "S08"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S02",
      "class_slug": "lo-vai-va-danh-tinh-hai-cong",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:109,113,119-121,126,207,209-215 neo _ds_hop_le trước _1174_same_family (.claude/dev/packet_loop.py:675) trong khối try ném ValueError ra 8, khai đủ phạm vi 6 trường danh tính không phân biệt hoa thường cùng 2 gốc claude/AG trong P06, neo chốt vai cmd_init (4) trước _identity (:785-788), và khớp thứ tự hình dạng (2) -> cổng lease (7) -> so state (4) ở _verify_lease_ref (:2803-2869)."
    },
    {
      "finding_id_truoc": "S03",
      "class_slug": "cong-bien-nhan-luong-ngu-va-ho-canon",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:111,122-124,128,217-222 bổ sung _doi_ho_canon(nc) ngay trước dòng ho = lambda (.claude/dev/packet_loop.py:2929, giữ nguyên ký tự cho r812_ho_theo_ten_provider) bảo vệ cả ba cửa gọi _du_dieu_kien_approve (record-review, mo-lai, accept/_slug_connector), thêm _doi_ho_canon(nc) ngay sau slug_cn (:3156) trong cmd_accept cho nhánh connector sạch mà không đổi hành vi họ cũ, và khoá bằng P09a-P09d."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md:29,74,130,136,139-140,244-252,287-292 gỡ lời chat ngày 24-12-2026 khỏi căn cứ đóng băng và cấp lease, đòi chủ kho duyệt đúng spec_sha256 (QĐ2, khớp nguồn dẫn ADR-0071), human_audited (QĐ3), duyệt merge neo SHA (QĐ4), chủ kho cấp lease không dùng uỷ quyền thường trực (QĐ5) với bản ghi hộ đúng docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:182-188 và bổ sung bảng đối chiếu A6."
    }
  ]
}
```
