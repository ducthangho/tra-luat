VERDICT: approve

## Thông tin đối tượng review

- **Packet:** `PROVIDER-DEEPSEEK-THI-CONG` r3 (Issue #1899, `review_class: sensitive`, `windows: required`).
- **SHA đã review (ứng viên):** `a0a6ab42d3c4e547b7b9d81d21cec228dd455eb5` (clone cục bộ, chưa đẩy lên GitHub).
- **SHA nền:** `c423f998134f896196a5a0606337c65df45194d0` (`diff.patch`: 6 tệp thuộc đúng `write_set` ở `SPEC.md:151-158` và `LEASE.yaml:47-53`, `+433/-27` dòng ≤ trần `450` của `ADR-0053`, dư `17` dòng; chênh `+4` dòng so ước tính `429` của `SPEC.md:160` đến từ `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` dài 42 dòng do bổ sung điều g cho `S08` và liên kết duyệt băm).
- **Đặc tả đóng băng:** `SPEC.md`, `sha256` như được giao `b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186` *(chưa tự băm vì chỉ đọc)*.
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`, phiên độc lập, chỉ đọc trong hai thư mục được giao.

---

## Bảng lớp (ADR-0060, ADR-0068)

Ghi chú phân loại slug: dùng lại toàn bộ 6 `class_slug` của các lượt review đặc tả; không mở slug mới vì không phát sinh cơ chế lỗi nào nằm ngoài các lớp này. Khối JSON `verdict_lop.v1` ở cuối đặt `bang_lop: []` đúng luật `ADR-0069` Q5 (`.claude/dev/packet_loop.py:7720`: chỉ gồm lớp có finding ở lượt này hợp lớp trong `doi_chieu`).

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Mọi đường vào của cổng lease (`ops/lease_publish.py`) và máy trạng thái (`.claude/dev/packet_loop.py`) chặn `deepseek` khỏi vai reviewer, chặn mượn họ `deepseek` ở mọi trường họ/state, đòi đủ bộ bốn và điều kiện §2.3 cho executor `deepseek`, neo đúng thứ tự với chốt cũ, không văng ngoại lệ trần trên đầu vào sai kiểu, và không đổi hành vi hay mã thoát của lease/state không nhắc `deepseek`. | 34 | — | `sach` | — |
| `cong-bien-nhan-luong-ngu-va-ho-canon` | `HO_CANON` và `ops/bien_nhan_v2.py` chưa nhận `deepseek`; mọi nơi đọc `HO_CANON` và mọi cửa `record-review`, `mo-lai`, `accept` (cả luồng mặc định lẫn `ADR-0054`, cả nhánh connector sạch lẫn có P3) thoát mã `11` đúng thông báo, không traceback, state nguyên từng byte, không đổi hành vi họ cũ và giữ nguyên mỏ neo đột biến sẵn có. | 11 | — | `sach` | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` đủ 10 điểm a–k của §2.5 và vá dứt điểm `S08`; câu "0 cổng" khớp mã cổng thực tế; `docs/PROTOCOL_DA_PHIEN.md` khớp đủ vị trí dương/âm/văn xuôi/§20 của §2.6, không chạm 7 đơn vị khoá K01–K07 của `ADR-0068`, và bảng A6 khớp §1, §7, §8, `LEASE.yaml`, `ADR-0067`. | 29 | — | `sach` | — |
| `loi-phep-do-thanh-dat` | Toàn bộ 53 đầu vào của `_CA_DS1899`, vế `t190`, 9 ca `ds1899_*` và 68 đột biến (36 trong `t312`, 31 `ds_*` + `r812_bo_h_check` trong `packet_loop_test.py`) kiểm đúng cả mã thoát lẫn lý do, không thoát sớm sai lý do, mỏ neo khớp duy nhất và đột biến chết ở đúng ca đích. | 45 | — | `sach` | — |
| `bang-chung-kiem-trong` | Mọi vị trí kiểm chuỗi trong `docs/PROTOCOL_DA_PHIEN.md` khớp đủ 7 vị trí dương, 6 vị trí âm, 6 chuỗi bắt buộc của script §6.3, và lời khai "0 cổng" không bỏ sót cổng thật nào trong phần mã đã đọc. | 19 | — | `sach` | — |
| `ca-khong-do-dau-ra-hop-dong` | Mọi ca `t312` đi qua `kiem()` qua `_kiem_sach` (cả hai nhánh `bo_qua_han=False/True`), mọi ca `ds1899_*` gọi CLI thật qua `run()` với `GITHUB_ACTOR` rỗng ở các luồng chạm cổng lease, giữ nguyên danh mục `t139`. | 14 | — | `sach` | — |

---

## Chi tiết từng finding

Không có finding nào mở ở lượt review mã 1 (`0 P0`, `0 P1`, `0 P2`, `0 P3`).

---

## Bảng A6 (`SPEC.md:129-140,244-252` và `VERDICT-DAC-TA-3.md` `S08`)

### 1. Đối chiếu `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` với 10 điểm a–k của §2.5 và `S08`

| Điểm | Yêu cầu §2.5 / `S08` | Đối chiếu trong `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` | Kết quả |
|---|---|---|---|
| Đầu tệp | Tên tệp đúng, `Trạng thái: Accepted`, dẫn comment chủ kho duyệt đúng `spec_hash` | `:1-3`: `Trạng thái: Accepted`, neo đúng `spec_hash` `b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186` và comment `issues/1899#issuecomment-8054553651` (khớp `LEASE.yaml:40`) | Đạt |
| a | Cách làm: nhận văn bản, trả bản vá; không chạy lệnh, không vào kho, không đọc tệp ngoài thứ gửi; bộ bốn duy nhất | `:12-13`: đủ cả bốn vế và bộ bốn `deepseek` / `deepseek` / `api_ban_va` / `machine` | Đạt |
| b | Claude áp nguyên văn, chạy test, commit, gửi log; sửa tay 1 chữ thì dừng, chờ lease mới cho Claude cấp theo §4 | `:14-15`: đầy đủ | Đạt |
| c | Tối đa 3 lời gọi mỗi lease (1 soạn, 2 sửa tính cả sau review); hết chưa đạt thì dừng như điều b | `:16-17`: đầy đủ | Đạt |
| d | Gửi kèm mọi ADR viện dẫn; vòng sửa chạy mọi ca cũ của tệp test trong write set; chỉ gửi nội dung công khai và log qua `scripts/pkg_secret_scan.py`; không gửi bí mật/hồ sơ dự thảo/nội bộ | `:18-19`: đầy đủ | Đạt |
| e | Trần 100 dòng áp cho dự kiến; dòng thêm thật ghi evidence; vượt ghi rõ, không tự dừng | `:20`: đầy đủ | Đạt |
| f | Điều kiện lease §2.3; chủ kho chỉ định riêng (mã `E2`), không dùng uỷ quyền thường trực, không tự điền `chi_dinh_executor`, `granted_on_instruction` trỏ comment chỉ định; ngoài mẫu số 70/30 `ADR-0041`, giữ mặc định Claude | `:21-25`: đủ điều kiện lease executor + lease reviewer (`google_antigravity`/`human`), mã `E2`, cấm tự điền/uỷ quyền thường trực, quan hệ `ADR-0041`/`ADR-0045` | Đạt |
| g + `S08` | Lượt duyệt merge neo SHA (`ADR-0060` M7) là lượt đọc lại `ADR-0045`; không tự merge `ADR-0067`; bổ sung mã E theo `S08` | `:26-28`: bổ sung tường minh *"Câu hỏi duyệt mang mã E2, vì quyền ấy chỉ chủ kho có; packet chạm E4 hay E5 thì mang mã đó"* — đóng trọn `S08` | Đạt |
| h | Không cấp lease trước khi packet sau land (kỷ luật, cổng lease vẫn nhận); cổng máy chặn `record-review`, `mo-lai`, `accept` mã 11 khi `HO_CANON` chưa có `deepseek`, tự hết khi thêm họ | `:29-31`: đầy đủ và khớp mã `packet_loop.py:1217,2910-2913,2959,3186` | Đạt |
| i | Sau 3 packet đã land hoặc đã dừng, chủ kho xem lại giữ/thu quyền (mã `E5`); trước đó không cấp lease thứ 4 | `:32-33`: đầy đủ | Đạt |
| k | Phân định đúng phần có cổng và phần "0 cổng lúc land" | `:34-37` + mục *Giới hạn* `:41-42`: khớp mã cổng `ops/lease_publish.py` (`_kiem_deepseek`), `.claude/dev/packet_loop.py` (`_ds_hop_le`, `init`, `record-lease`, `begin-attempt`, `record-review`, `_doi_ho_canon`) và `.github/workflows/ops-publish-lease.yml` (0 logic riêng cho các điều b, c, d, e, g, i và vế kỷ luật của a, f, h) | Đạt |

### 2. Năm dòng đối chiếu của bảng A6 (`SPEC.md:244-252`)

| Dòng | Đối chiếu trên ứng viên, `SPEC.md`, `LEASE.yaml` và `ADR-0067` | Kết quả |
|---|---|---|
| QĐ2 | `SPEC.md:29,287` tách lời chat 24-12-2026 không neo băm, đòi chủ kho duyệt đúng `spec_sha256`; `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md:3` dẫn chính comment `issues/1899#issuecomment-8054553651` và đúng băm r3 (khớp `LEASE.yaml:33-35,40`) | Đạt |
| QĐ3, QĐ4 | `SPEC.md:288-289`, `LEASE.yaml:64,69-74`, `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md:26-28`: giữ `human_audited` (không `delegated_audited`), `uy_quyen_merge: false`, duyệt merge neo SHA (`ADR-0060` M7), không tự merge | Đạt |
| QĐ5 | `SPEC.md:290-292`, `LEASE.yaml:38-40`, `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md:23-24`: `granted_by: ducthangho`, `recorded_by` ghi hộ theo `ADR-0067` (`docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:182-188`), không dùng uỷ quyền thường trực, không tự cấp lease hay merge | Đạt |
| Dữ kiện khi hỏi | `SPEC.md:280,289,291` đủ dữ kiện `E5` (phạm vi/diff, lý do, ai được thêm quyền gì) và `E2` ở §7 (mức đã dùng, còn thiếu bao nhiêu, để làm gì), khớp bảng đóng `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:24-28` | Đạt |
| Điểm hỏi | Mọi câu nói tới hỏi/chờ chủ kho trong `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md` đều có mã E khớp `ADR-0067`: điều f (`:23`, `E2`), điều g (`:27`, `E2` hoặc `E4`/`E5` — đã vá `S08`), điều i (`:32`, `E5`); khớp §7–§8 của `SPEC.md` | Đạt |

---

## Phân loại Windows theo M3 (`docs/adr/0060-dieu-kien-merge-va-moc-ready.md:44-56`)

Xét theo đúng thứ tự các bước của M3, dừng ở bước đầu tiên khớp:

1. **Bước 1 (làn lưu trữ M8 ⇒ `not_required`):** Không khớp — diff sửa mã cổng và test ngoài làn lưu trữ (`ops/lease_publish*.py`, `.claude/dev/packet_loop*.py`). Tiếp sang bước 2.
2. **Bước 2 (`required`):** **KHỚP VÀ DỪNG ⇒ `required`**, do thỏa đồng thời hai điều kiện độc lập:
   - Diff chạm `.claude/dev/**` (`.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py` — `diff.patch:1,115`).
   - Đặc tả đóng băng khai `windows: required` (`SPEC.md:10`, và `LEASE.yaml:65`).
3. *(Bước 3 và bước 4 không xét vì đã dừng ở bước 2.)*

**Trạng thái lượt Windows:** Chưa chạy (`SO_DO.md:8`). Trước khi bỏ draft hoặc merge, phải chạy cặp lượt nền (`c423f998134f896196a5a0606337c65df45194d0`) và ứng viên (`a0a6ab42d3c4e547b7b9d81d21cec228dd455eb5`) cùng máy Windows của chủ kho trong một lệnh, đạt đủ M3(a), M3(b), M3(c).

---

## Đã kiểm và sạch

- **Đối chiếu §2, §3, §6 giữa `SPEC.md` và diff (`diff.patch:1-701`):** Đủ 6 mục tiêu của §5, đúng 6 tệp của §3/`LEASE.yaml:47-53`, tổng `+433/-27` ≤ `450`, không chạm tệp ngoài phạm vi §4 (`ops/bien_nhan_v2.py` vẫn giữ `HO_MODEL_CHO_PHEP = frozenset({"claude", "gpt", "gemini"})` ở `ops/bien_nhan_v2.py:194`; `HO_CANON` giữ 3 họ ở `.claude/dev/packet_loop.py:2595`).
- **`_kiem_deepseek` (`ops/lease_publish.py:286-318`) và đường gọi `kiem()`:**
  - Đặt trong `kiem()` tại `ops/lease_publish.py:1167`, ngay sau chốt `BAT_BUOC` (`:1164-1166`, mã `8`) và ngay trước `_kiem_provider_identity` (`:1168`), trước chốt `granted_by` (`:1173`, mã `4` — chặn `granted_by: deepseek` vì `"deepseek"` thuộc `PROVIDERS` `:120-121`).
  - Đủ 8 chốt đúng thứ tự và mã/thông báo §2.4 (`:294-317`). Đọc trực tiếp giá trị khai trên 11 trường danh tính + `du_kien_dong_them` + `chi_dinh_executor`.
  - Hoa thường / khoảng trắng / kiểu YAML không phải chuỗi / `bool`:
    - `co(...)` dùng `.casefold()` (`:293`) nên biến thể hoa thường (`DeepSeek`) hay giá trị không phải chuỗi chứa `"deepseek"` (`["deepseek"]`, `{"a": "deepseek"}`) đều kích hoạt; phép so bộ bốn (`:305-308`) và `v["reviewer"] != "google_antigravity"` (`:316`) đòi chuỗi khớp chính xác nên mọi kiểu YAML không phải chuỗi hoặc sai hoa thường đều bị chặn.
    - `role` dùng đúng quy ước chữ thường toàn tệp (`"executor"`, `"reviewer"`), nên `role: "Reviewer"` bị chặn ở chốt 3 mã `10`.
    - Khoảng trắng đầu/cuối ở trường danh tính được `.strip()` nhất quán với `_kiem_provider_identity` (`:191,196,217-219`) và `_ten_provider`/`_identity` của `packet_loop.py` (`:115-117,2678`); riêng `chi_dinh_executor` (`:314`) so bằng nghiêm `!= "deepseek@ADR-0071"` (chặn cả khoảng trắng thừa lẫn `True`/int/list/`None`).
    - `du_kien_dong_them` (`:311-313`) dùng `type(dong) is not int or not 1 <= dong <= TRAN_DONG_DEEPSEEK` (chặn `True`, `False`, `"50"`, `50.0`, `0`, `-1`, `101`, `None`, list/dict).
  - Lease không nhắc `deepseek` thoát sớm tại `:299-300`, giữ nguyên hành vi và mã thoát cũ (kể cả `cl`, `ag`, `cu`, `vo_vai`).
  - Mọi đường gọi `kiem()` đều đi qua `_kiem_deepseek`: `lenh_check` (`ops/lease_publish.py:2786`), `lenh_body` (`:2805`), `kiem_github` ở cả nhánh đã đăng `bo_qua_han=True` và chưa đăng (`:1409,1411` qua `lenh_kiem_github:2811`), `ops/ci_duong_nhanh.py:119` (`MA_KIEM_HET_HAN` gọi `lp.kiem(..., bo_qua_han=True)`), và `.claude/dev/packet_loop.py:2826` (`_verify_lease_ref` gọi `lease_publish.py check`).
- **`_ho_sai` ở cả hai tệp (`ops/lease_publish.py:136-139`, `.claude/dev/packet_loop.py:106-109`):**
  - `co_dinh = PROVIDER_FAMILIES.get(provider); return family != co_dinh if co_dinh else family not in MODEL_FAMILIES`.
  - Bảo toàn đúng tập chấp nhận/từ chối cho `claude` (`"claude"`), `codex` (`"openai"`), `google_antigravity` (`MODEL_FAMILIES` giữ nguyên 3 họ, từ chối `"deepseek"`), `human` (chặn trước `_ho_sai` tại `ops/lease_publish.py:264`), `actor == ""` (rơi về `family not in MODEL_FAMILIES` như cũ) và `deepseek` (`"deepseek"`).
- **`_ds_hop_le` và các chốt của `.claude/dev/packet_loop.py`:**
  - `_ds_hop_le` (`:663-672`) chạy trong `_load` (`:689-690`) ngay trước `_1174_same_family` (`:691`), trong khối `try` (`:679-714`) bắt `(ValueError, TypeError, KeyError, AttributeError, StopIteration)` → `RC_STATE (8)` có thông báo.
  - Đã kiểm state hợp lệ (không khoá oan): state `deepseek` ở `awaiting_lease` (chưa có `ngu_canh_lease` ⇒ `chua=True`), state `deepseek` đã qua `record-lease --lease-ref` trên cả hai luồng (`_apply_lease_ref:2901` luôn ghi đủ `ngu_canh_lease`), và state không nhắc `deepseek` ở 6 chỗ danh tính (kể cả khi `finding_counts`/`history` có chữ `deepseek`).
  - Đã kiểm state sửa tay (không lọt): đọc cả 6 chỗ danh tính không phân biệt hoa thường (`executor`, `reviewer`, `executor_identity`, `reviewer_identity`, `ngu_canh_lease.executor`, `ngu_canh_lease.reviewer`), áp cho cả gốc `claude`/`google_antigravity` và trên luồng mặc định (`luat_adr0054=False`); đòi đủ `bo_bon` (khớp exact dict, chặn khoá thừa/thiếu), chặn mọi xuất hiện `deepseek` ở vế reviewer, đòi mọi trường provider của reviewer là `"google_antigravity"`, và đòi đủ `ngu_canh_lease` ngay khi rời `awaiting_lease` (hoặc khi `ngu_canh_lease` khác rỗng tại `awaiting_lease`).
  - Đã kiểm state hỏng kiểu (không traceback): `st` không phải dict (`AttributeError` tại `:685`), thiếu `executor`/`reviewer` (`KeyError` tại `:667`), `*_identity` không phải dict (`ValueError` tại `:687`), `nc["reviewer"]` là kiểu sai có giá trị truthy (`AttributeError` tại `:672`), `rv[0]` hay `provider` là list/dict không hash được (`TypeError` tại `:672`) đều rơi vào `except` ở `:714` và thoát gọn `RC_STATE (8)`.
  - Thứ tự các chốt khác khớp §2.4: `cmd_init` (`:818-819` mã `4` trước hai lời gọi `_identity:820-823` mã `2`); `cmd_record_lease` (`:1022-1023` mã `7` sau chốt loại trừ `:1013`, `awaiting_lease` `:1017`, `if moi_co:` `:1020`); `_nc_hop_le` (`:2759`) nhận `(*MODEL_FAMILIES, "deepseek")` và dựa vào `_ds_hop_le` khoá vai/cặp; `cmd_begin_attempt` (`:1071-1076`) giữ thứ tự cũ và đi qua `_check_runtime_identity` → `_identity` (`:120-124`).
- **`_doi_ho_canon` và mọi nơi đọc `HO_CANON` (`.claude/dev/packet_loop.py`):**
  - `HO_CANON` (`:2595`) chỉ được đọc tại kiểm miền `:2929`, chốt `cmd_record_review:1217-1218` (chạy trên cả hai luồng, có/không biên nhận, sau 3 chốt sẵn có `:1209-1216` và trước mọi ghi state), `_doi_ho_canon:2910-2913`, và dòng `ho = lambda vai: HO_CANON[nc[vai]["model_family"]]` (`:2960`, giữ nguyên từng ký tự cho mỏ neo `r812_ho_theo_ten_provider` ở `.claude/dev/packet_loop_test.py:8280`).
  - `_doi_ho_canon(nc)` phủ đủ hai cửa `accept` và cửa `mo-lai`: đặt ngay trước `:2960` trong `_du_dieu_kien_approve` (`:2959`, bảo vệ `cmd_record_review:1273`, `_slug_connector:3160` cho `accept` có P3 connector, và `cmd_mo_lai:3272` cho cả `ci-do` và `connector`), cộng cửa thứ hai ở `cmd_accept:3186` ngay sau `slug_cn` (`:3185`) cho nhánh connector sạch. Không đổi hành vi họ cũ (`claude`, `openai`, `gemini`).
- **Ca test và đột biến (`ops/lease_publish_test.py`, `.claude/dev/packet_loop_test.py`):**
  - `ops/lease_publish_test.py`: `_CA_DS1899` (`:19767-19797`) đủ 53/53 đầu vào (`L01`–`L17`), chạy hai nhánh `bo_qua_han=False/True` qua `_kiem_sach` (`:19800-19806`), mỗi ca âm kiểm cả mã thoát lẫn đoạn thông báo; `t312` (`:19809-19847`) đủ 36/36 đột biến khớp §6.1, kiểm tra bằng mắt toàn bộ 36 chuỗi neo đều khớp mã trong `ops/lease_publish.py` và chết đúng tiền tố ca đích (kể cả đột biến `"provider lệch được qua"` chết ở `L17 provider` vì thông báo đổi sang `model_family`); `t190` (`:10677`) thêm vế `deepseek` thiếu `chi_dinh_executor` (mã `10` ở cả `co_dau=False/True`); `t139` giữ nguyên.
  - `.claude/dev/packet_loop_test.py`: đủ 9 ca `ds1899_*` (`:21238-21336`) phủ trọn `P01`–`P10`; `_ds_doi` (`:21215-21222`) kiểm không traceback, đúng mã, đúng đoạn thông báo và state nguyên từng byte; truyền `GITHUB_ACTOR: ""` ở `_ds_vong:21232`, `_ds_accept:21321`, `case_ds1899_mo_lai:21326`; đủ 32 đột biến (`:21337-21378`: 31 `ds_*` mới + nối `ds1899_lease_sai` vào `r812_bo_h_check`), kiểm tra bằng mắt toàn bộ mỏ neo và ca đích đều khớp (kể cả `ds_load_sau_same_family` chết ở `reviewer_identity họ deepseek`, `ds_review_chi_mac_dinh` chết ở `ho=None` trên luồng `ADR-0054`, `ds_approve_chi_duyet`/`ds_approve_chi_am` chết bằng kiểm tra `_co_banner` trước `KeyError`).
- **Tài liệu `docs/PROTOCOL_DA_PHIEN.md` và `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`:**
  - `docs/PROTOCOL_DA_PHIEN.md`: đoạn mở đầu `:15-17`, đủ 7 vị trí dương (`:237,341-343,588-589,627`), giữ sạch 6 vị trí âm (`:348,609,677,679,724,726`), đủ 4 chuỗi bắt buộc ở §4 (`:344,346-347,378-380`), câu `land_operator` ở §7 (`:738-739`), hai dòng §20 (`ADR-0045` `:1766`, `ADR-0071` `:1791`) đều có `_kiem_deepseek`, và không đụng 7 đơn vị khoá K01–K07 của `ADR-0068` (§1, §1.1, §8, §8.3, §12).
  - Đã đọc thẳng `.github/workflows/ops-publish-lease.yml:1-277`: xác nhận không có chốt nào đọc các điều "0 cổng" của `ADR-0071` điều k.

---

## Không đo được

- **Thực thi toàn bộ phép đo trong `SO_DO.md` (`SO_DO.md:1-8`):** Phiên review chỉ đọc, không chạy lệnh terminal nên không tự chạy `ops/lease_publish_test.py` (`t312`, `t190`, `t191`, trọn bộ 351 ca), `.claude/dev/packet_loop_test.py` (`ds1899_*`, 32 đột biến mới, 85 đột biến sẵn có, trọn bộ 2035 ca, `void_*`), `packet_loop.py adr-song`, `packet_loop.py doctrine-scan`, script §6.3, `ruff check --select F`, hay `ci_dang_ky_test.py`. Toàn bộ con số trong `SO_DO.md` là lời khai của bên thi công.
- **Đối chiếu git và băm SHA:** Không chạy `git` hay `sha256sum` để tự kiểm SHA-256 `b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186` của `SPEC.md`, đối chiếu `HEAD == a0a6ab42d3c4e547b7b9d81d21cec228dd455eb5`, cây nền `c423f998134f896196a5a0606337c65df45194d0`, tính trọn vẹn của `diff.patch` so với kho git, hay chạy `packet_loop.py kiem-verdict` trên khối JSON dưới đây.
- **Ba tệp cổng không nằm trong diff của §20 protocol:** `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py` và `.github/workflows/ci.yml` không nằm trong `write_set` nên không đọc toàn văn ở lượt này; câu "0 cổng" của `ADR-0071` điều k trên 3 tệp đó căn cứ vào việc chúng không đổi so với bảng nền `SPEC.md:53-60`.
- **Lượt CI trên PR, trọn bảng `MUTANTS`, và lượt Windows theo `ADR-0060` M3:** Chưa chạy (`SO_DO.md:8`), bắt buộc đo trước khi bỏ draft / merge.
- **Dữ liệu ngoài kho trên GitHub:** Nội dung thật của `issues/1899#issuecomment-8054553651` dẫn ở `LEASE.yaml:40` và `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md:3` (không truy cập mạng).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-THI-CONG",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "a0a6ab42d3c4e547b7b9d81d21cec228dd455eb5",
  "luc": "2026-12-25T05:48:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [],
  "doi_chieu": []
}
```
