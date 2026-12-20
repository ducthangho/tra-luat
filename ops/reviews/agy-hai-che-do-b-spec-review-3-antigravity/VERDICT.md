# Báo cáo Review Độc Lập ĐẶC TẢ — Lượt 3 — Packet `#1807` (`agy-hai-che-do-b` r3)

## 1. Preflight, danh tính thực tế và giới hạn đo

- **Đối tượng review:** [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md) (chỉ đọc, không sửa tệp, không đọc env/secrets, không gọi mạng, không chạy `agy` hay `kill`).
- **Danh tính phiên reviewer thực tế (khai theo §4, §8.1):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini` (khác họ `openai` của `executor: codex`; tên model hiển thị của cấu hình phiên: Gemini 4 Neon (High); mức bằng chứng đo máy độc lập bên ngoài phiên: `KHONG_DO_DUOC` theo `ADR-0065`)
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
- **Hai lệnh preflight chạy riêng rẽ:**
  1. `git rev-parse HEAD` → `rc=0`:
     `5b773daef548494745365acadce48474c055a851` (**khớp** SHA được giao).
  2. `sha256sum ops/specs/agy-hai-che-do-b-r3.md` → `rc=0`:
     `4599fbfed7646725309bea82aec4e60c7935176f4074cc52a0012841515a23f5  ops/specs/agy-hai-che-do-b-r3.md` (**khớp** băm được giao).
- **Phạm vi và phần chưa đo được (`not_run` / `KHÔNG ĐO ĐƯỢC`):**
  - **Số lease đang sống trên GitHub:** `KHÔNG ĐO ĐƯỢC` từ bản sao này (clone có 596 ref `origin/ops/*` từ remote cục bộ, không gọi mạng và không suy số lease sống từ bản sao cục bộ).
  - **Ba phép đo Git kiểm OID land của `ADR-0055` và `ADR-0053` trên `origin/master` thật:** `not_run` (ưu tiên đọc tệp theo chỉ dẫn và remote là bản sao cục bộ; đã đối chiếu chuỗi OID hai dòng đầu tệp r3 khớp nguyên văn [SKILL.md](file:///tmp/r3review/.claude/skills/soan-spec/SKILL.md#L174-L187)).
  - **Chạy thử `launcher_test.py` / `agy`:** `not_run` (chỉ đọc; đánh giá dựa trên đối chiếu tĩnh trực tiếp mã nguồn [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py), [launcher_test.py](file:///tmp/r3review/.claude/dev/launcher_test.py), [agy_route.py](file:///tmp/r3review/.claude/dev/agy_route.py), [ci_dang_ky_test.py](file:///tmp/r3review/.claude/dev/ci_dang_ky_test.py) và [tl_gws.py](file:///tmp/r3review/scripts/tl_gws.py)).
- **Phân biệt chặn lease thi công với chất lượng đặc tả:** Theo [PROTOCOL_DA_PHIEN.md](file:///tmp/r3review/docs/PROTOCOL_DA_PHIEN.md#L428-L441) §4–§5, việc `.claude/dev/launcher.py` có thể đang bị lease khác giữ (`wp1803-r2-g1-claude` theo số đo mục 13) là **điều kiện chặn cấp lease thi công**, **không** phải lỗi chất lượng đặc tả. Mọi finding P1–P3 bên dưới chỉ phản ánh khiếm khuyết nội tại của bản đặc tả r3.
- **Chốt phân loại Windows theo đúng thứ tự `ADR-0060` M3 ([0060-dieu-kien-merge-va-moc-ready.md](file:///tmp/r3review/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#L42-L55)):**
  1. Bước 1 (làn lưu trữ M8): không khớp.
  2. Bước 2 (`write_set` chạm `.claude/dev/**`: `.claude/dev/launcher.py`, `.claude/dev/launcher_agy_test.py`, `.claude/dev/ci_dang_ky_test.py`): **khớp → dừng ngay tại bước 2, chốt `windows: required`**.
  - Kèm theo `ADR-0060` M9: `full_mutant_audit` **bắt buộc** khi thi công vì diff chạm `.claude/dev/**`.

---

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC (§8, `ADR-0068`)

Lượt liền trước là **Lượt 2** ([VERDICT.md](file:///tmp/r3review/ops/reviews/agy-hai-che-do-b-spec-review-2-antigravity/VERDICT.md), SHA `2027f3fce4fb951508c0a81bd2c272cd3c8848fd` trên [agy-hai-che-do-b-r2.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r2.md)): kết luận `APPROVE` với **0 finding mở** (`U = ∅`, do đó tỷ lệ đóng lớp `|F|/|U| = N/A` theo §12). Để bảo đảm không tái mở trên r3, bảng dưới đối chiếu lại toàn bộ 5 lớp lịch sử từ Lượt 1 ([VERDICT.md](file:///tmp/r3review/ops/reviews/agy-hai-che-do-b-spec-review-1-antigravity/VERDICT.md)) đã đóng ở Lượt 2 trên cây hiện tại (`5b773dae…`):

| `class_slug` | nguồn (lượt / mức cũ) | phân loại trên r3 | bằng chứng tự đo trên `5b773daef548494745365acadce48474c055a851` |
|---|---|---|---|
| `l2_thieu_tep_trong_write_set` | Lượt 1 (P1; Lượt 2 chấp nhận bác) | **ĐÃ VÁ THẬT** | Đối chiếu 10 mỏ neo đột biến AGY ở [launcher_test.py](file:///tmp/r3review/.claude/dev/launcher_test.py#L18873-L18928) và `t145`–`t148` ([launcher_test.py](file:///tmp/r3review/.claude/dev/launcher_test.py#L6166-L6410)) với [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py#L5007-L5064) và [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py#L5935-L5937): giữ nguyên từng ký tự dòng `KHA_NANG`, `da_do = _XAC_THUC_DA_DO.get(...)`, `_xac_thuc_kem_dau_ra(...)`, `so_dong = ...`, hai nhánh `loi_cuoi` và tách `/usage` sang `agy-han-muc` (Q1, Q3) cho phép triển khai mà không chạm `launcher_test.py`. |
| `quyet_dinh_q7a_khong_kha_thi` | Lượt 1 (P1; Lượt 2 chấp nhận bác) | **ĐÃ VÁ THẬT** | Cùng căn cứ kỹ thuật với lớp trên: Q1+Q7(a) khả thi về mã nguồn; việc còn hay hết lease trên `launcher.py` là điều kiện cấp lease thi công (§4–§5), không phủ định tính khả thi của Q7(a). |
| `l3_n12_thieu_phep_do_do` | Lượt 1 (P1; Lượt 2 xác nhận) | **ĐÃ VÁ THẬT** | [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L95) giữ nguyên điều kiện ĐỎ tường minh cho N12 (thiếu 1 trong 4 mục, `antigravity` ≠ `DUNG_DUOC` hoặc thiếu `sub`, `antigravity-api` ≠ `CO_CREDENTIAL`, lộ giá trị khoá; máy offline ⇒ `KHÔNG ĐO ĐƯỢC`). |
| `l5_so_do_lease_da_troi` | Lượt 1 (P2; Lượt 2 chấp nhận bác) | **ĐÃ VÁ THẬT** | Mục 1 ([agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L32)) gắn mốc `05:35Z`, mục 11 gắn mốc `06:15Z`, mục 13 ([agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L139)) cập nhật mốc `06:32 UTC` (`1` lease `wp1803-r2-g1-claude`) kèm yêu cầu đo lại trước khi xin lease. Số lease sống hiện tại trên GitHub là `KHÔNG ĐO ĐƯỢC` từ clone cục bộ này. |
| `bo_dem_xac_thuc_lech_duong` | Phát hiện khi vá r2 (Lượt 2 xác nhận) | **ĐÃ VÁ THẬT** | [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L43) (Q1) và [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L89) (N6b) giữ ràng buộc bỏ qua `_XAC_THUC_DA_DO` khi gỡ được ≥1 biến, trong khi [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py#L5028-L5033) cho phép thêm điều kiện `and not da_go_khoa` mà không làm hỏng mỏ neo `agy_bo_qua_ket_qua_doctor` hay `t148` (khi env không có biến khoá). |

**Xác minh độc lập phần sửa mới ở r3 — N1:**
- Ở [agy-hai-che-do-b-r2.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r2.md#L83), N1 bị **ngược chiều logic** (*"agy giả chỉ trả rc=0 cho `models` khi env KHÔNG có khoá ⇒ `antigravity` = `CO_MAT`"* — thực tế nếu `models` rc=0 khi không có khoá thì sau khi gỡ khoá sẽ ra `DUNG_DUOC`).
- Ở [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L83), N1 đã sửa đúng chiều theo [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py#L5028-L5058): `models` trả `rc≠0` khi env không có khoá và `rc=0` kèm đầu ra khi có khoá, `--version` trả `rc=0` ⇒ gỡ khoá thành công sẽ cho `CO_MAT`, còn đột biến bỏ gỡ khoá sẽ cho `DUNG_DUOC` (làm N1 ĐỎ). Tuy nhiên N1 vẫn còn thiếu vế nhỏ về 2 biến khoá còn lại và đầu ra khác rỗng của `--version` (gom vào lớp `l3_thieu_tieu_chi_va_nhanh_am` dưới đây).

---

## 3. Các finding mới phát hiện trên r3 (6 lớp mở P1–P2, 1 lớp P3)

> Các lớp mới dưới đây (không nằm trong `U` của Lượt 2) gồm cả những lỗi nền đã tồn tại từ r2 bị Lượt 2 bỏ sót và những lỗi gắn với thay đổi ở r3.

### F1 — `q4_n3_sai_co_che_agent_creds` (**P1**)
- **Mô tả & bằng chứng tự đo:**
  - [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L46) (Q4) quy định nhánh thứ hai của `antigravity-api`: *"không có biến nhưng **có tệp** `tl_agent_creds.enc` (chỉ kiểm tồn tại, không đọc) ⇒ `CO_CREDENTIAL (qua agent-creds-exec --gemini)`"*.
  - [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L85) (N3) nghiệm thu theo đúng tiền đề đó: *"không biến, có tệp `.enc` giả (rỗng) ⇒ `CO_CREDENTIAL` + `agent-creds`"*.
  - **Trái ngược với mã nguồn thật của kho:** tại [tl_gws.py](file:///tmp/r3review/scripts/tl_gws.py#L1090-L1092) và [tl_gws.py](file:///tmp/r3review/scripts/tl_gws.py#L1507-L1522) (`cmd_agent_creds_exec`), `tl_agent_creds.enc` **không tồn tại thành tệp cục bộ trên đĩa** — nó là tệp trên **Google Drive** (`AGENT_CREDS_FILEID = "1I0-p-FKSy3255OUNv7xkhRACy3k1zqWQ"`), được tải thẳng vào RAM qua `_public_curl_bytes(fid)` mỗi lần chạy (*"không export cho phiên, không ghi tệp, không bộ đệm — tải mỗi lần"*). Điều kiện cục bộ mà `cmd_agent_creds_exec` thật sự kiểm là `TL_MASTER_KEY` (qua `_master_key()` ở [tl_gws.py](file:///tmp/r3review/scripts/tl_gws.py#L662-L663)) và `TL_AGENT_CREDS_FILEID` hoặc hằng `AGENT_CREDS_FILEID` đã bake.
  - Đặc tả r3 còn tự mâu thuẫn ở [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L117) (mục 11: *"đường `antigravity-api` qua `agent-creds-exec` cần `TL_MASTER_KEY`; ASUS có, DESKTOP chưa có"*) và không hề nêu đường dẫn đĩa nào cho `tl_agent_creds.enc`. Nếu thi công nguyên văn Q4/N3, `doctor` sẽ báo sai `CHUA_XAC_THUC` trên cả cloud lẫn ASUS dù `agent-creds-exec` hoạt động, hoặc báo sai `CO_CREDENTIAL` khi có tệp `.enc` rỗng nhưng thiếu `TL_MASTER_KEY` (`agent-creds-exec` chắc chắn thoát `rc=4`).
- **Gợi ý vá (4 phần theo §7):**
  - *Vá ở đâu:* Q4 (dòng 46) và N3 (dòng 85) của đặc tả (khi lập bản sửa đổi/tách kế tiếp), do hai chỗ này định nghĩa tín hiệu offline của nhánh `agent-creds-exec`.
  - *Vá thế nào:* Đổi điều kiện phát hiện offline của nhánh dự phòng `antigravity-api` từ *"có tệp `tl_agent_creds.enc`"* sang *"biến `TL_MASTER_KEY` khác rỗng (và có `TL_AGENT_CREDS_FILEID` hoặc nguồn `scripts/tl_gws.py` có sẵn `AGENT_CREDS_FILEID` — chỉ kiểm hiện diện, không gọi mạng, không giải mã, không in giá trị)"*. Vì Q4 nằm trong bảng quyết định chủ kho đã chốt, ghi rõ đây là đính chính tiền đề kỹ thuật (báo chủ kho khi duyệt băm bản kế tiếp).
  - *Ca test khoá nó:* N3 thử 4 vế: có `TL_GEMINI_API_KEY` ⇒ `CO_CREDENTIAL`; không có `TL_GEMINI_API_KEY` nhưng có `TL_MASTER_KEY` khác rỗng ⇒ `CO_CREDENTIAL` + `agent-creds` (không chứa giá trị `TL_MASTER_KEY`); `TL_MASTER_KEY` rỗng/chỉ khoảng trắng và không `TL_GEMINI_API_KEY` ⇒ `CHUA_XAC_THUC`; không có binary `agy` ⇒ `THIEU`. Đột biến phải chết: bỏ kiểm `TL_MASTER_KEY`, nhận chuỗi khoảng trắng làm `CO_CREDENTIAL`, hoặc in giá trị khoá vào mô tả.
  - *Bản vá này có thể đẻ ra gì:* Có `TL_MASTER_KEY` nhưng khoá sai hoặc Drive lỗi vẫn cho `CO_CREDENTIAL` ở chế độ offline — đúng nghĩa *"có credential ≠ dùng được"* (chỉ `--kiem-song` mới được cấp `DUNG_DUOC`).

### F2 — `q3_han_muc_nang_nhan_khong_do_duoc` (**P1**)
- **Mô tả & bằng chứng tự đo:**
  - [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L45) (Q3) quy định cho `agy-han-muc`: *"có `--kiem-song` ⇒ gọi `agy_route.kiem_sub`: **`dung` ⇒ `DUNG_DUOC` kèm nhóm + hạn mức**; không ⇒ `CO_MAT` kèm `ly_do`."*
  - Kiểm tra mã thật tại [agy_route.py](file:///tmp/r3review/.claude/dev/agy_route.py#L215-L218): khi `/usage` hỏng (`rc≠0`, quá hạn, không phải JSON, thiếu `groups`/`buckets`), `kiem_sub` trả **`{"dung": True, "ly_do": "/usage khong do duoc (...)", "nhom": "-", "han_muc": "KHONG_DO_DUOC"}`** (chủ ý theo D5 của packet A để `agy_route exec` vẫn chạy đường `sub`).
  - Ánh xạ thẳng `k["dung"] == True ⇒ DUNG_DUOC` sẽ làm `doctor --kiem-song` dán nhãn **`DUNG_DUOC`** cho `agy-han-muc` khi `/usage` chết/timeout — tức nâng trạng thái *"không đo được"* thành *"đã chứng minh khả dụng"*, vi phạm trực tiếp bất biến `None ≠ False` và `DA_CHUNG_MINH_KHA_DUNG = frozenset({"DUNG_DUOC"})` của [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py#L6002) lẫn `AGENTS.md` §5.
  - Cùng lớp trong `agy-han-muc`: `kiem_sub` còn có thể ném `LoiCauHinh` ([agy_route.py](file:///tmp/r3review/.claude/dev/agy_route.py#L202-L204)) và cần kiểm vắng binary `agy` (`THIEU`) trước khi gọi `kiem_sub`.
- **Gợi ý vá (4 phần theo §7):**
  - *Vá ở đâu:* Q3 (dòng 45) và N6 (dòng 88) của đặc tả.
  - *Vá thế nào:* Bổ sung phân nhánh tường minh cho `agy-han-muc`: (i) không thấy `agy` ⇒ `THIEU`; (ii) không `--kiem-song` ⇒ `CO_MAT · chua do, them --kiem-song`; (iii) có `--kiem-song` và `kiem_sub` trả `han_muc == "KHONG_DO_DUOC"` hoặc ném `LoiCauHinh` ⇒ **`KHONG_DO_DUOC`** kèm `ly_do`; (iv) `dung is True` và `han_muc != "KHONG_DO_DUOC"` ⇒ `DUNG_DUOC` kèm nhóm + hạn mức; (v) `dung is False` ⇒ `CO_MAT` kèm `ly_do`.
  - *Ca test khoá nó:* Bổ sung vào N6 vế `/usage` hỏng (`rc=2` / không JSON / timeout) ⇒ `agy-han-muc` = `KHONG_DO_DUOC` (không phải `DUNG_DUOC`), vế `TL_AGY_SUB_SAN=khong_so` ⇒ `KHONG_DO_DUOC`, và vế thiếu `agy` ⇒ `THIEU`. Đột biến phải chết: bỏ kiểm `han_muc == "KHONG_DO_DUOC"` (để `dung=True` lọt thành `DUNG_DUOC`).
  - *Bản vá này có thể đẻ ra gì:* Khi `/usage` lỗi tạm thời, `doctor --kiem-song --doi-kha-dung` trả `rc=13` (`chua_chung_minh`) thay vì `0` — đúng hành vi fail-closed của `--doi-kha-dung` trong `launcher.py`.

### F3 — `l1_dem_muc_va_loi_import_mau_thuan` (**P2**)
- **Mô tả & bằng chứng tự đo (đã quét toàn bộ tệp, 5 biểu hiện cùng lớp trôi sửa từng phần r1→r2→r3):**
  1. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L44) (Q2): ghi *"Import lỗi ⇒ **hai mục mới** báo `KHONG_DO_DUOC`"* trong khi Q1 (dòng 43) đã tăng lên **ba mục mới** (`antigravity-api`, `agy-thu-tu`, `agy-han-muc`) — bỏ trống hợp đồng cho `agy-han-muc` khi `agy_route` nạp lỗi.
  2. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L90) (N7): tiếp tục chỉ đòi *"hai mục mới `KHONG_DO_DUOC`"*, không kiểm mục mới thứ ba (`agy-han-muc`).
  3. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L58) (`write_set`): ghi *"thêm đoạn về **ba dòng** `doctor`"*, mâu thuẫn N10 và N12 (**bốn mục**).
  4. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L79) (`muc_tieu` #8): ghi *"đoạn mô tả **ba dòng** `doctor`"*, mâu thuẫn N10/N12 (**bốn mục**).
  5. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L48) (Q6): ghi *"chờ hai lease trên `launcher.py`"* chưa chú thích đây là số đo tại thời điểm quyết định 05:35Z (mục 13 đã cập nhật còn 1 lease lúc 06:32 UTC).
  - Vi phạm luật **L1** của [SKILL.md](file:///tmp/r3review/.claude/skills/soan-spec/SKILL.md#L38-L41) và lớp lỗi tự mâu thuẫn nội tại của §8.
- **Gợi ý vá (4 phần theo §7):**
  - *Vá ở đâu:* Đồng bộ cùng lúc Q2 (dòng 44), Q6 (dòng 48), `write_set` (dòng 58), `muc_tieu` #8 (dòng 79) và N7 (dòng 90).
  - *Vá thế nào:* Đổi nhất quán sang **ba mục mới** (`antigravity-api`, `agy-thu-tu`, `agy-han-muc`) khi `agy_route` nạp lỗi (nêu rõ trạng thái của `agy-han-muc` cả khi có và không `--kiem-song`: hoặc đều `KHONG_DO_DUOC`, hoặc không `--kiem-song` vẫn `CO_MAT` còn `--kiem-song` là `KHONG_DO_DUOC` — chọn một và chốt thẳng) và **bốn dòng `doctor`** ở `write_set` + `muc_tieu` #8; ghi chú ở Q6 là quyết định theo mốc 05:35Z, đối chiếu lại theo mục 13 trước khi xin lease.
  - *Ca test khoá nó:* N7 kiểm tường minh đủ cả 3 mục mới (`antigravity-api`, `agy-thu-tu`, `agy-han-muc`) trên cùng kịch bản hỏng import `agy_route` (bao gồm cả `--kiem-song`). Đột biến phải chết: bỏ bọc `try`/kiểm `agy_route is None` ở bất kỳ hàm nào trong 3 mục mới.
  - *Bản vá này có thể đẻ ra gì:* Nếu chọn `agy-han-muc` trả `KHONG_DO_DUOC` ngay cả khi không `--kiem-song` lúc `agy_route` hỏng import, cần đồng bộ khẳng định ở N6/N7 để hai ca không đá nhau.

### F4 — `luat_dung_mau_thuan_adr0069_va_adr0067` (**P2**)
- **Mô tả & bằng chứng tự đo (3 biểu hiện cùng lớp ở mục 7–8):**
  1. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L3) khai `tran_dung_som: ADR-0069`, nhưng [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L99) (mục 7 `nang_tran`) lại viết *"dưới trần lời gọi của `ADR-0055`"* — trái [0069-dung-som-vong-va.md](file:///tmp/r3review/docs/adr/0069-dung-som-vong-va.md#L44-L45) Q2 (*"Dòng khai `ADR-0055` hay `ADR-0052` không nâng trần nào của bảng này"*).
  2. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L104) (mục 8 `luat_dung`) viết *"E2: chạm trần kích thước `ADR-0053` **hay trần lời gọi review ⇒ hỏi chủ kho nâng trần**, mang số đo"* — trái thẳng [0069-dung-som-vong-va.md](file:///tmp/r3review/docs/adr/0069-dung-som-vong-va.md#L47-L56) Q3: với đặc tả mang dòng khai `tran_dung_som: ADR-0069`, chạm bất kỳ trục nào trong 4 trục của Q2 (gồm trần lời gọi review) **không `nang_tran` và không hỏi chủ kho (không phải E2)**, mà phải **tách** (hoặc **thu hẹp** riêng cho revision đặc tả thứ tư).
  3. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L105) (mục 8 `luat_dung`) gắn mã **`E3`** cho việc *"lease trên `launcher.py` vẫn bị giữ khi đã sẵn sàng code ⇒ báo chủ kho tên lease và hạn"*. Theo [0067-danh-sach-dong-va-uy-quyen-thuong-truc.md](file:///tmp/r3review/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md#L27) và [SKILL.md](file:///tmp/r3review/.claude/skills/soan-spec/SKILL.md#L148-L155) L7, **`E3`** là *"phát hiện đảo ngược chỉ đạo"*, không phải chờ/xung đột lease.
- **Gợi ý vá (4 phần theo §7):**
  - *Vá ở đâu:* Mục 7 (`nang_tran`, dòng 97–99) và Mục 8 (`luat_dung`, dòng 101–105) của đặc tả.
  - *Vá thế nào:* (i) Mục 7 chỉ đối chiếu trần kích thước `ADR-0053` (nằm ngoài 4 trục Q2 của `ADR-0069`) và dẫn trần review/lời gọi về `ADR-0069` Q2–Q3 (không `nang_tran`); (ii) Mục 8 tách rõ: chạm 4 trục của `ADR-0069` Q2 thì đi đường Q3 (thu hẹp/tách, không hỏi chủ kho); chỉ chạm trần kích thước `ADR-0053` mới hỏi E2; dòng chờ lease bỏ mã `E3` (dẫn §4/§5: chờ lease hết hạn/nhả; chỉ khi thiếu tài nguyên/quyền giải phóng mới là `E2`).
  - *Ca test khoá nó:* Đối chiếu câu chữ mục 7–8 với [0069-dung-som-vong-va.md](file:///tmp/r3review/docs/adr/0069-dung-som-vong-va.md#L33-L65) Q2–Q3 và bảng E1–E5 ở [0067-danh-sach-dong-va-uy-quyen-thuong-truc.md](file:///tmp/r3review/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md#L23-L30) (không còn cụm *"trần lời gọi review ⇒ hỏi chủ kho nâng trần"* và không còn gán `E3` cho chờ lease).
  - *Bản vá này có thể đẻ ra gì:* Khi áp đúng `ADR-0069` Q3, phiên điều phối phải sẵn sàng tách packet thay vì kỳ vọng xin `nang_tran` cho trục review/lời gọi — chính là hệ quả chủ ý của `ADR-0069`.

### F5 — `executor_codex_sensitive_thieu_ngoai_le_adr0045` (**P2**)
- **Mô tả & bằng chứng tự đo (3 biểu hiện cùng lớp quanh thay đổi `executor: codex` ở r3):**
  1. [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L18-L22) và [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L137) chuyển `executor` từ `claude` sang `codex` cho packet **`review_class: sensitive`** nhưng không ghi căn cứ ngoại lệ có vết (`ADR-0045`) hoặc chỉ thị chủ kho nào để vượt giới hạn tại [PROTOCOL_DA_PHIEN.md](file:///tmp/r3review/docs/PROTOCOL_DA_PHIEN.md#L879-L884) §8 và [0041-ngan-sach-executor-claude-70-codex-30.md](file:///tmp/r3review/docs/adr/0041-ngan-sach-executor-claude-70-codex-30.md#L6-L11) (*"Codex chỉ nhận Packet `routine`/`systemic` nhỏ, đóng và độc lập..."*, *"PR do Codex code phải được phiên Claude mới độc lập hoặc human review"*).
  2. Đầu đặc tả và mục 13 chưa neo đầy đủ hợp đồng assurance/identity cho cặp `codex` + `google_antigravity` trên packet `sensitive` theo §4, §8 và [lease_publish.py](file:///tmp/r3review/ops/lease_publish.py#L216-L225): cần khai rõ `assurance_target: cross_approved` (hoặc `human_audited`) cùng bộ trường lease bắt buộc cho AG reviewer (`reviewer_model_family` ∈ `{gemini, claude}`, `reviewer_execution_surface: antigravity`, `reviewer_transport: machine/local`).
  3. Đổi `executor: codex · environment: cloud` nhưng không cập nhật điều kiện thực thi của N12 ([agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L95): *"Đo sống trên Windows (ASUS, qua Desktop Commander)"*) — không nêu rõ phiên `codex` cloud có đường Desktop Commander tới ASUS hay bước N12 do phiên điều phối/chủ kho chạy trên máy khác.
- **Gợi ý vá (4 phần theo §7):**
  - *Vá ở đâu:* Khối metadata đầu đặc tả (dòng 18–24), N12 (dòng 95), mục 11 (`chua_do_duoc`) và mục 13 (dòng 137).
  - *Vá thế nào:* Ghi tường minh nguồn/chỉ thị chủ kho cấp ngoại lệ `ADR-0045` cho `executor: codex` trên packet `sensitive` (hoặc đổi lại `executor: claude` nếu chưa có chỉ thị chủ kho), khai đủ `assurance_target` + bộ thuộc tính `google_antigravity` reviewer cho lease, và nói rõ ai/bề mặt nào thực hiện phép đo Windows Desktop Commander ở N12.
  - *Ca test khoá nó:* Khi cấp lease, chạy `python3 ops/lease_publish.py check` trên tệp lease mang đủ `executor: codex`, `reviewer: google_antigravity`, `reviewer_model_family: gemini` (hoặc `claude`), `reviewer_execution_surface: antigravity`, `reviewer_transport: machine/local`, `assurance_target: cross_approved` ⇒ `rc=0`; đột biến đặt `reviewer_model_family: openai` phải bị cổng từ chối.
  - *Bản vá này có thể đẻ ra gì:* Nếu `codex` chạy qua bề mặt `codex_service` (cloud), [KE_HOACH_THI_CONG_DA_PROVIDER.md](file:///tmp/r3review/ops/KE_HOACH_THI_CONG_DA_PROVIDER.md#L33-L49) lưu ý bề mặt này không chứng minh model/session độc lập ở tầng máy — cần giữ `execution_surface` khai đúng thực tế lúc chạy, không khai `codex_service` thành `codex_cli`.

### F6 — `l3_thieu_tieu_chi_va_nhanh_am` (**P2**)
- **Mô tả & bằng chứng tự đo (3 biểu hiện cùng lớp thiếu độ phủ nghiệm thu / nhánh âm có răng):**
  1. **Mục tiêu 8 bỏ trống nghiệm thu:** [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L79) (`muc_tieu` #8: cập nhật `docs/GOI_AGENT_DA_NEN.md`) không có bất kỳ tiêu chí nào trong Mục 6 (N1–N12) — vi phạm [SKILL.md](file:///tmp/r3review/.claude/skills/soan-spec/SKILL.md#L202) Mục 4 (*"mỗi mục tiêu ≥1 tiêu chí, mỗi tiêu chí nêu phép đo làm nó ĐỎ"*). Không sửa `docs/GOI_AGENT_DA_NEN.md` hoặc viết lệnh sai `doc-claims-check` vẫn qua hết N1–N12.
  2. **N4 thiếu nhánh `agent-creds-exec`, nhánh âm `--kiem-song` và nhánh `THIEU`:** Q4 (dòng 46) hứa cả nhánh `tl agent-creds-exec --gemini -- agy models` khi `--kiem-song` và nhánh không có `agy` ⇒ `THIEU`, nhưng N4 (dòng 86) chỉ đo vế dương dùng `TL_GEMINI_API_KEY`; chưa chốt điều kiện ĐỎ khi `--kiem-song` gặp `agy models` trả `rc≠0`, `rc=0` đầu ra rỗng (cần bằng chứng dương theo `_xac_thuc_kem_dau_ra` ở [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py#L3817-L3825)), hoặc quá hạn.
  3. **N1 và N6b thiếu 2 khoá còn lại / điều kiện đầu ra của `--version`:** Q2 yêu cầu gỡ đủ 3 biến `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY` (không phân biệt hoa thường), nhưng N1 (dòng 83) mới nêu `GEMINI_API_KEY (và biến thể hoa thường)`. Đồng thời, cả N1 lẫn N6b cần nêu rõ agy giả trả `rc=0` **kèm dòng phiên bản khác rỗng** cho `--version`, vì `_phien_ban` ở [launcher.py](file:///tmp/r3review/.claude/dev/launcher.py#L3769-L3773) trả `False` (dẫn tới `KHONG_DO_DUOC` thay vì `CO_MAT`) nếu đầu ra rỗng.
- **Gợi ý vá (4 phần theo §7):**
  - *Vá ở đâu:* Mục 6 (N1, N4, N6b và thêm tiêu chí N13 cho mục tiêu 8).
  - *Vá thế nào:* (i) Thêm tiêu chí kiểm `docs/GOI_AGENT_DA_NEN.md` có đủ 4 tên mục `doctor` (`antigravity`, `antigravity-api`, `agy-thu-tu`, `agy-han-muc`) và `doc-claims-check --strict` xanh (theo L6); (ii) bổ sung vào N4 vế `--kiem-song` đường `agent-creds-exec` (qua `tl` giả), vế âm `models` `rc≠0` / `rc=0` đầu ra rỗng / quá hạn, và vế thiếu `agy` ⇒ `THIEU`; (iii) mở rộng N1 đặt cả 3 biến khoá (kèm biến thể chữ thường) và nêu rõ `--version` in phiên bản khác rỗng ở N1 và N6b.
  - *Ca test khoá nó:* Bảng đột biến `launcher_agy_test.py` thêm đột biến bỏ một tên khỏi bộ 3 khoá gỡ, bỏ nhánh `agent-creds-exec` khi `--kiem-song`, và nhận `rc=0` rỗng thành `DUNG_DUOC`.
  - *Bản vá này có thể đẻ ra gì:* Làm tăng nhẹ số dòng trong `launcher_agy_test.py`; cần đo `git diff --numstat` trước review để bảo đảm vẫn dưới trần `ADR-0053` (≤ 6 tệp / ≤ 450 dòng thêm).

### F7 — `n8_thieu_t148_trong_lenh_nham_dich` (**P3**)
- **Mô tả & bằng chứng tự đo:** [agy-hai-che-do-b-r3.md](file:///tmp/r3review/ops/specs/agy-hai-che-do-b-r3.md#L91) (N8) nêu lệnh chạy nhắm đích `--lap-ca` cho `t145`, `t146`, `t147` mà bỏ sót `t148` (`t148_doctor_chay_agy_models_MOT_lan_cho_ca_CONG_CU_lan_KHA_NANG`), dù Mục 1 đã chạy cả 4 ca và `t148` là ca trực tiếp canh `_XAC_THUC_DA_DO`. (Mức P3 vì vế sau *"cả bộ `launcher_test.py` delta đỏ so nền = 0"* vẫn bao phủ `t148`.)
- **Gợi ý vá (4 phần theo §7):**
  - *Vá ở đâu:* N8 (dòng 91).
  - *Vá thế nào:* Đổi danh sách `t145`, `t146`, `t147` thành `t145`, `t146`, `t147`, `t148`.
  - *Ca test khoá nó:* Chạy `python3 .claude/dev/launcher_test.py --lap-ca t148_doctor_chay_agy_models_MOT_lan_cho_ca_CONG_CU_lan_KHA_NANG --lan 1` trên ứng viên.
  - *Bản vá này có thể đẻ ra gì:* Không mở rủi ro mới.

---

## 4. Bảng lớp (`ADR-0068` Q1 mục 3, §8.3)

Tổng hợp lượt 3: **12 lớp** được theo dõi (5 lớp lịch sử đã đóng, **7 lớp mới mở**: 2 P1, 4 P2, 1 P3; tổng **14 biểu hiện** thuộc 7 lớp mở).

| `class_slug` | finding / biểu hiện | trạng thái | mức cao nhất còn mở | nguồn lượt / SHA | cách vá chung & phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `l2_thieu_tep_trong_write_set` | 0 | đóng | — | Lượt 1 (`bba21fd`) → đóng Lượt 2 (`2027f3f`), xác nhận Lượt 3 (`5b773da`) | Đã đóng (bảo toàn nguyên văn 10 mỏ neo `launcher_test.py`). |
| `quyet_dinh_q7a_khong_kha_thi` | 0 | đóng | — | Lượt 1 (`bba21fd`) → đóng Lượt 2 (`2027f3f`), xác nhận Lượt 3 (`5b773da`) | Đã đóng cùng lớp trên. |
| `l3_n12_thieu_phep_do_do` | 0 | đóng | — | Lượt 1 (`bba21fd`) → đóng Lượt 2 (`2027f3f`), xác nhận Lượt 3 (`5b773da`) | Đã đóng (N12 có điều kiện ĐỎ rõ). |
| `l5_so_do_lease_da_troi` | 0 | đóng | — | Lượt 1 (`bba21fd`) → đóng Lượt 2 (`2027f3f`), xác nhận Lượt 3 (`5b773da`) | Đã đóng về kỷ luật L5; số lease sống GitHub `KHÔNG ĐO ĐƯỢC` từ clone này. |
| `bo_dem_xac_thuc_lech_duong` | 0 | đóng | — | Vá r2 → đóng Lượt 2 (`2027f3f`), xác nhận Lượt 3 (`5b773da`) | Đã đóng (Q1 + N6b giữ nguyên mỏ neo `t148`). |
| `q4_n3_sai_co_che_agent_creds` | F1 (2 biểu hiện: Q4, N3) | **mở** | **P1** | Lượt 3 (`5b773da`) | Sửa Q4 & N3 dùng hiện diện `TL_MASTER_KEY` (+ fileId đã cấu hình/bake) thay cho tệp đĩa `tl_agent_creds.enc` không tồn tại; đối chiếu [tl_gws.py](file:///tmp/r3review/scripts/tl_gws.py#L1507-L1522). |
| `q3_han_muc_nang_nhan_khong_do_duoc` | F2 (1 biểu hiện: Q3 + N6) | **mở** | **P1** | Lượt 3 (`5b773da`) | Tách nhánh `han_muc == "KHONG_DO_DUOC"` / `LoiCauHinh` ⇒ `KHONG_DO_DUOC` và thiếu `agy` ⇒ `THIEU` ở Q3 & N6; đối chiếu [agy_route.py](file:///tmp/r3review/.claude/dev/agy_route.py#L215-L218). |
| `l1_dem_muc_va_loi_import_mau_thuan` | F3 (5 biểu hiện: Q2, N7, `write_set`, `muc_tieu` #8, Q6) | **mở** | **P2** | Lượt 3 (`5b773da`) | Đồng bộ toàn tệp về 3 mục mới / 4 dòng `doctor` và chốt hành vi `agy-han-muc` khi lỗi import `agy_route`. |
| `luat_dung_mau_thuan_adr0069_va_adr0067` | F4 (3 biểu hiện: mục 7, mục 8 E2, mục 8 E3) | **mở** | **P2** | Lượt 3 (`5b773da`) | Đưa mục 7–8 về đúng `ADR-0069` Q2–Q3 (4 trục không `nang_tran`/không hỏi) và đúng mã E của `ADR-0067` (bỏ gán `E3` cho chờ lease). |
| `executor_codex_sensitive_thieu_ngoai_le_adr0045` | F5 (3 biểu hiện: thiếu ngoại lệ §8/`ADR-0041`/`ADR-0045`, thiếu tuple AG/`assurance_target`, thiếu phân công N12) | **mở** | **P2** | Lượt 3 (`5b773da`) | Ghi căn cứ chủ kho / ngoại lệ `ADR-0045` (hoặc trả `executor: claude`), chốt `assurance_target` + bộ thuộc tính AG reviewer và người/bề mặt chạy N12. |
| `l3_thieu_tieu_chi_va_nhanh_am` | F6 (3 biểu hiện: mục tiêu 8 thiếu tiêu chí, N4 thiếu nhánh âm/`agent-creds`/`THIEU`, N1/N6b thiếu 2 khoá + đầu ra `--version`) | **mở** | **P2** | Lượt 3 (`5b773da`) | Thêm tiêu chí cho mục tiêu 8 (`GOI_AGENT_DA_NEN.md` + `doc-claims-check`), đủ nhánh âm/dương ở N4, đủ 3 biến khoá và đầu ra `--version` ở N1/N6b. |
| `n8_thieu_t148_trong_lenh_nham_dich` | F7 (1 biểu hiện: N8) | **mở** | **P3** | Lượt 3 (`5b773da`) | Bổ sung `t148` vào danh sách `--lap-ca` của N8. |

---

## 5. Lưu ý dừng sớm theo `ADR-0069` Q2–Q3

Vì bản đặc tả mang dòng khai `tran_dung_som: ADR-0069` và `r3` là **revision đặc tả thứ 3 đã qua review** (`r1` → `r2` → `r3`, chạm trần 3 của [0069-dung-som-vong-va.md](file:///tmp/r3review/docs/adr/0069-dung-som-vong-va.md#L33-L61) Q2), sau kết luận `REQUEST_CHANGES` này phiên điều phối phải áp `ADR-0069` Q3 (không `nang_tran`, không có `r5` trên `packet_id` cũ):
1. **Thu hẹp** (`r4`, bỏ ít nhất một `muc_tieu` so với `r3` và không thêm mục nào — phần bỏ ra sang packet kế nhiệm), **hoặc**
2. **Tách** sang `packet_id` mới (ghi mục sổ `uy_quyen_quyet_dinh.v1` loại `khac` theo `ADR-0067`).

Còn **2 P1**, **4 P2** và **1 P3** mở ⇒ không đạt ngưỡng `0 P0–P2 mở` của `ADR-0060` M1.

VERDICT: REQUEST_CHANGES
