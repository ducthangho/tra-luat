## Biên bản Review ĐẶC TẢ — Lượt 3 (`kiem-dong-wp-gate-b-r3`)

### 0. Preflight, định danh & tách biệt kết quả kiểm tra (chỉ đọc)

- **Đối tượng review:** [kiem-dong-wp-gate-b-r3.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/ops/specs/kiem-dong-wp-gate-b-r3.md) (982 dòng, 122.395 byte, LF thuần, `CRLF = 0`) — packet `KIEM-DONG-WP-GATE-B` (`kiem-dong-wp-gate-b`, Issue `#1911`, `revision: 3`, thay thế r2 `235be239…392c`).
- **Exact `reviewed_sha`:** `28ce505db2c8a0b769cde2a24a92059724d6b8fd`
- **Exact `HEAD^{tree}`:** `b7bf50bcc79f99654d294c056398dc9d1ad674bb`
- **SHA-256 đặc tả (trên đĩa và git blob khớp nhau):** `888a217459d282adce04308c33b93f0563d79e55947c1bb0c6c909ca7caa4772`
- **SHA-256 các khối nhúng (tự đo):**
  - `do_nen_b.py`: `34238e2c9ae31b44aa2d419c3c37ce1e7975cf008294d48d2fe964795c3fba7c` (trùng r2 từng byte)
  - `kiem_b.py`: `395fc63ac4998fe5cda0539853d248f8cd07de7cbe1c665698202e3e9f3e0cc2`
  - `khu.py`: `ce34ab3f72aac612439176bf139feb0b2077aa0a3f66fba34e1e8522caa6e224` (trùng r2 từng byte)
  - Khung YAML `B1`: `91c6511ba6fb1512d7b22a5d99b2122d962f83a0a1c205742353e943f35d2` (trùng r2 từng byte)
- **Diff `r2→r3`:** commit `28ce505d…` chỉ thêm `ops/specs/kiem-dong-wp-gate-b-r3.md` (`982` dòng); `r1` (`98b15ff7…1386`) và `r2` (`235be239…392c`) giữ nguyên byte. `continuation_base` = `022f86a62b2acb295945f662e24c4520b10073ef` (tree `987275e5…`, `12:10:15+07:00`, 6 blob nền khớp H0/H; `0` giao `write_set`).
- **Worktree:** sạch (`git status --short` rỗng, chỉ đọc, không ghi trong kho).
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, model cấu hình phiên: `Gemini Helium (XHigh)`, `serving_model` / `serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, sandbox không có mạng.
- **Khối `nang_tran` (`7 tệp / 2.500 dòng thêm`, tệp 1–6 ≤ `1.500`, tệp 7 ≤ `1.000`):** **CHƯA DUYỆT** (đúng ghi chú mục 7; chỉ có hiệu lực khi chủ kho duyệt băm r3 kèm đúng khối này — **E5**/**E2**). Phép cộng khớp: dự toán tệp 1–6 `70+285+835+1+22+2 = 1.215` tới `80+340+995+1+30+3 = 1.449 ≤ 1.500` (835/199 = `4,20`, 995/199 = `5,00`), tệp 7 `982 ≤ 1.000`, `1.500+1.000 = 2.500`; khối r1 (`1.740`) và r2 (`2.360`) đã bị thay. Trục kích thước (`ADR-0053`) nằm ngoài bốn trục cấm `nang_tran` của `ADR-0069` Q2.
- **Trần `ADR-0069` Q2:** `r1` (lượt 1), `r2` (lượt 2) và `r3` (lượt 3 này) là **đủ 3 revision đặc tả đã qua review**. Mục 8 khai đúng: sau lượt này nếu còn cần revision thì chỉ còn đường **thu hẹp** (`Q3.1`, bỏ ≥1 `muc_tieu` và không thêm) hoặc **tách** (`Q3.2`, `packet_id` mới).
- **Phân loại Windows (`ADR-0060` M3 bước 2):** **`required`** (chạm `.github/workflows/**`, `.claude/dev/**`, mã dự kiến dùng `subprocess`, đặc tả khai `windows: required`).
- **Tài liệu đã đối chiếu:** verdict lượt 2 (`13418351…`), `dac_ta-1.json`, `dac_ta-2.json`, [THE_VONG_VA_REVIEW.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/docs/THE_VONG_VA_REVIEW.md), [SKILL.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/.claude/skills/soan-spec/SKILL.md), [PROTOCOL_DA_PHIEN.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/docs/PROTOCOL_DA_PHIEN.md), `ADR-0053/0060/0062/0067/0068/0069/0070`, [ops-don-rac-lich.yml](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/.github/workflows/ops-don-rac-lich.yml), [ops-thu-hoi-admission.yml](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/.github/workflows/ops-thu-hoi-admission.yml), [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/ops/kiem_dong_wp_gate.py), [lease_publish.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/ops/lease_publish.py), [packet_loop.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-3/w/.claude/dev/packet_loop.py).

| nhóm | phép kiểm / lệnh | rc | bằng chứng dương / kết luận |
|---|---|---:|---|
| `passed` | `TRICH kiem_b.py ten` | `0` | `19 ca, 199 đột biến` (`N1–N19`: 24+8+7+10+13+9+20+8+10+9+18+15+11+16+9+4+2+1+5 = 199, +13 mới so r2, 0 xóa, 0 trùng), `mot_ve(t)` rỗng (bắt 6 khối khi bỏ `ap_dung`), `DAT` |
| `passed` | `TRICH kiem_b.py khung` | `0` | `34 đột biến YAML, 4 uses ghim SHA40, 11 biểu thức, 4 thân run`, bảng `Y` trùng r2, `DAT` |
| `passed` | `TRICH kiem_b.py khu` | `0` | `20007 đầu vào, 5 vế; 6 đột biến bị giết`, `DAT` |
| `passed` | `TRICH kiem_b.py windows --tu-kiem` | `0` | `7 ca tự kiểm`, `DAT` |
| `passed` | `TRICH kiem_b.py tai-lieu . --thu-nen` | `0` | Nền đỏ 17 vế (`a1 a1- a2 a2- b1 b1- b2 c c- d e1 e1- e2 g p1 p1- p2`); áp `SUA` trong bộ nhớ: `20 đột biến`, `TAI LIEU: DAT` |
| `passed` | `TRICH kiem_b.py spec . 28ce505db2c8a0b769cde2a24a92059724d6b8fd` | `0` | `sha256 888a2174…772, 982 dòng, 7 đường dẫn`, `DAT` |
| `passed` | `TRICH do_nen_b.py .` (`07:02:38Z`) | `0` | `1579 = 520 nhánh + 1059 tag`, `6671e85e…5d18`, `origin/master: affd1ddd…`; cả 4 bất biến giữ nguyên (chi tiết mục 1) |
| `passed` | So khung YAML r1→r2→r3 (`difflib`) | `0` | `r1→r2` đúng 3 `replace` có `uses: ` + 1 `insert` 3 dòng (`setup-python`, `with:`, `python-version: "3.12"`); `r2 == r3` từng byte |
| `passed` | `ops/lease_publish.py check` trên blob `411191c2` | `8` (kỳ vọng) | Đúng lời khai `B3(iii)`: `CHAN [8]: thiếu trường bắt buộc: packet_issue, reviewed_sha_required` (lưu ý `kiem` là tên hàm `def kiem` dòng 1093, lệnh CLI là `check`) |
| `passed` | Cổng kho: `adr-song`, `doctrine-scan`, `doc-claims-check --strict --json`, `lease_publish_test.py --chi-ca=t31_` | `0` | `69 ADR / 69 §20`; `20 tệp, 0 chỗ chép`; `ok: true, files_scanned: 136, flags: []`; `lease_publish: 1/1 đạt` |
| `passed` | Áp `SUA` vào thư mục tạm ngoài kho (LF thuần) + chạy `adr-song`, `doctrine-scan` | `0` | `adr-song rc: 0` (`69/69`); `doctrine-scan rc: 0` (`0` chỗ chép; chỉ kiểm 7 đơn vị khóa khi chỉ chép `A/P/docs/adr`) |
| `passed` | Đối chiếu `ADR0062_TIME`, 6 blob nền, 6 vị trí cổng §20, `dac_ta-1/2.json`, `_ngay` | `0` | `packet_loop.py:3516` = `2026-11-04T08:36:24Z`; 6 blob khớp H0/H; `packet_loop.py`: `10`, 5 tệp kia: `0`; `§10` khớp `ADR-0069` Q4 mục 1 (`approve` không tăng đếm) |
| `failed` | — | — | `0` |
| `skipped` | — | — | `0` |
| `not_run` | `actionlint` / `shellcheck` / canary và `git ls-remote` hai tag | — | Tái dùng bằng chứng lượt 2 theo chỉ dẫn (khung B1 r3 trùng r2 từng byte, đã kiểm sha256 `91c6511b…`) |
| `KHONG_DO_DUOC` | GitHub API / `master` sống / `ai-dang-giu` / `issuecomment-8056989695` / `N25`–`N26` | — | Sandbox không có mạng |

---

### 1. Kiểm chứng `do_nen_b.py` (tự chạy trên tập ref cục bộ lúc `07:02:38Z`)

| chỉ số | mục 1 (`05:39Z`) | tự chạy (`07:02:38Z`) | kiểm bất biến |
|---|---|---|---|
| `ref` / `sha256` | `1.575 = 521 + 1.054` (`073c3d7e…`) | `1.579 = 520 + 1.059` (`6671e85e…`) | phép đo mới; `origin/master = affd1ddd…` (PR `#1914`, như lượt 2) |
| `blob lease` / `Issue có V` / vai khác | `1.532` / `388` / `3 (#213 #214 #728)` | `1.533` / `389` / `3 (#213 #214 #728)` | khớp |
| `role ngoài năm vai` | `0` | `0` | **giữ nguyên** |
| `luật B3` | `197 ap · 191 khong_ap · 0 khong_ro_moc` | `198 ap · 191 khong_ap` (`0 khong_ro_moc`) | **giữ nguyên** |
| `chỉ đọc leased_at_utc` | `10` (`#1166 … #1707`) | đúng 10 Issue đó (`#1166 #1170 #1302 #1303 #1308 #1309 #1422 #1434 #1448 #1707`) | **giữ nguyên** |
| `đọc thêm lease_until` | `0` | `0` | khớp |
| `mục giờ` / ngoài mẫu `…SSZ` / mẫu nới bác | `2.689` / `80` (`72+8`, 8 Issue) / `0` | `2.691` / `80` (`72+8`, 8 Issue) / `0` | khớp |
| `blob không rõ chủ` | `1: 411191c2`; có `V`: `#355 #484 #972` (`khong_ap`); không `V`: `33` | `1: 411191c2`; có `V`: `#355 #484 #972` (`khong_ap`); không `V`: `33` | **giữ nguyên** |

---

### 2. ĐỐI CHIẾU LƯỢT TRƯỚC & soi thay đổi executor tự thêm

| finding / mục lượt 2 | lớp | xếp loại | bằng chứng tự đo trên r3 (`28ce505d…`) |
|---|---|---|---|
| **F04** (P3) — `V2.4(1)` `closed_at` | `hop-dong-cli-readback-va-goi-cong-chua-khep` | **ĐÃ VÁ THẬT** | B2 đòi `state` là `open`/`closed` và `closed_at` bắt buộc qua `_ngay` khi `closed` (sai ⇒ `khong_doc_duoc_issue`, mã 1, dừng trước `fetch`/bộ thu/`ghi`); B6 tách `closed_at` khỏi 4 trường phụ; B7.1 bác `null` qua `_ngay`; B7.2 áp đủ vế B2 (`closed_at` hỏng ⇒ mã 1, không thành `da_doi`). Đã kiểm `_ngay` thật ở `ops/kiem_dong_wp_gate.py:180-185` (`_khop` bắt buộc `type is str`, khớp UTC không phần lẻ). Khóa bởi `N4`, `N11`, `N13`. |
| **F04** (P3) — `V2.4(2)` POST 201 `id` bool & `doc_json` | `hop-dong-cli-readback-va-goi-cong-chua-khep` | **ĐÃ VÁ THẬT** | B7.5 đòi 201, thân đọc bằng `doc_json` là object, `id` nguyên ≥ 1 `(không nhận bool)`; thiếu một vế ⇒ mã 1, không GET tiếp. Khóa bởi `N11` (`M_id_comment_nhan_bool`, `M_than_post_json_long`) với khẳng định `0 lời gọi nào sau POST`. |
| **F04** (P3) — `V2.4(3)` `GH_TOKEN` khoảng trắng/CR/LF & `GITHUB_OUTPUT` | `hop-dong-cli-readback-va-goi-cong-chua-khep` | **ĐÃ VÁ THẬT** | B2 kiểm `GH_TOKEN` sau `.strip()` khác rỗng, không chứa `\r`/`\n`, dùng token đã `.strip()` ở header, base64 B9 và env tiến trình con (khớp `lay()` ở `ops/kiem_dong_wp_gate.py:251`). B9 có bảng 3 hàng đầy đủ cho `GITHUB_OUTPUT` (chỉ `thu` ghi, một lần, cuối cùng sau tóm tắt; luôn ghi `viec=` rỗng ở nhánh có kết luận không ghi; 0 byte ở mã 2/ngoại lệ). B6 trỏ về B9. Khóa bởi `N3` (`M_token_bo_strip`, `M_token_nhan_xuong_dong`), `N8` (`M_bo_dong_viec_rong`, `M_viec_lot_khi_khong_ghi`), `N15` (`M_ghi_output_som`). |
| **F04** (P3) — `V2.4(4)` B3 hàng 6 bỏ qua `hong` | `hop-dong-cli-readback-va-goi-cong-chua-khep` | **ĐÃ VÁ THẬT** | B0.5 nêu đây là ngoại lệ duy nhất có chủ đích; B3 nêu hệ quả và 3 lý do (đã tự đo `check` gọi `kiem()` trên `411191c2` ra rc `8`); B9 thêm `bỏ qua <k> blob lease hỏng` vào tóm tắt ở `khong_ap`; mục 11 khai rủi ro dư. Khóa bởi `N5` (`M_hang_6_xet_hong`, `M_hong_bo_qua_im_lang`). |
| **F05** (P3) — `V2.5` thiếu nhánh `workflow_dispatch` `ap_dung: true` | `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` | **ĐÃ VÁ THẬT** | Đoạn `§5.1(d)` (`ADR-0060`) ghi đủ cả hai đường (`Issue bị đóng khi biến kho KIEM_DONG_WP_AP_DUNG bằng 1, hoặc gọi tay workflow_dispatch với ap_dung: true, kể cả khi biến chưa đặt`). `p1` (`PROTOCOL §20`) ghi cả hai đường (`biến kho KIEM_DONG_WP_AP_DUNG bằng 1, hoặc khi gọi tay workflow_dispatch với ap_dung: true`). Đã quét 13 dòng trong r3 (ngoài rào mã) có từ khóa công tắc: B1, §4, §5.1(d), §6.1, §8, §9, §11 nhất quán. `kiem_b.py` thêm `mot_ve`, vế `g`, `d_mot_ve`, `p1_mot_ve` (20 đột biến đạt). |
| `V2.0` (ghi chú r2, không tính finding) | — | đã sửa đúng | Mục 1 sửa thành "ba dòng `uses:` thay cùng một bước thêm", khớp `difflib` r1→r2 và khóa bởi `lech_khung` trong `kiem_b.py spec`. |

**Soi 4 thay đổi executor tự thêm trong r3 (không sinh lỗi mới — `0` `VÁ SINH LỖI MỚI`):**
1. **`state` lạ ra mã 1 (B2, B7.2, `N4 M_state_la_la_dang_mo`):** vá đúng lỗi fail-open ở r2 (trước đây `state` vắng/`null`/`"CLOSED"` rơi vào `khong_can` mã 0 hoặc `da_doi` mã 0); `open` vẫn trả `khong_can` mã 0.
2. **Đột biến `M_su_kien_id_nhan_bool` ở `N12`:** khóa đúng luật `(không nhận bool)` sẵn có của B7.3; chặn va chạm `True == 1` khi khử trùng `id` giữa hai trang.
3. **Tóm tắt đếm blob lease hỏng (`B0.5`, `B3`, `B9`, `N5 M_hong_bo_qua_im_lang`):** nhất quán với tập blob OID duy nhất từ `_quet`. Hàng 3 và hàng 5 đã trả mã 1, hàng 4 đi qua `tim_lease` Q3.4 kiểm `hong`, nên chỉ hàng 7 (`khong_ap`) thoát mã 0 khi bỏ qua `hong`.
4. **Bước `E2` mục 8 (§4, §6.1, §8, §9):** không tự thêm điểm hỏi mới trái `SKILL.md` L7 — gộp quyền gọi tay `ap_dung: true` vào **cùng một** lần duyệt E2 của việc đặt biến kho sau N25.

---

### 3. Finding mở & ghi chú không tính finding

**Không có finding P0, P1, P2 hay P3 mở (`0` mở).**

*Ghi chú kỹ thuật nhỏ khi thi công (không tính finding):*
- Chuỗi `p1` ở `PROTOCOL §20` lược cụm *"khi Issue bị đóng"* trước vế biến kho; nếu đọc tách khỏi `ADR-0060 §5.1(d)` (nơi §20 trỏ *"luật chi tiết chỉ ở ADR ấy"*) dễ tưởng biến `= 1` cũng làm lượt `workflow_dispatch` mặc định ghi thật (thực tế biểu thức B1 giữ khô). `ADR-0060 §5.1(d)` và B1 đều viết chặt.
- `B7.5` ở bước **GET đọc lại comment** ghi `id bằng số vừa nhận` (chưa nhắc `(không nhận bool)` như bước POST ngay trước); khi viết mã nên dùng `type(r.get("id")) is int and r["id"] == cid` vì Python coi `True == 1`.
- `N8` đòi so `GITHUB_OUTPUT` *"từng byte"* với bảng B9 và T2 chạy cả trên Windows (`N22`): khi viết tệp 2 nên mở với `newline="\n"` để ra LF trên cả hai nền.
- `mot_ve(s)` trong `kiem_b.py` chỉ kiểm `"ap_dung" not in d` (không bắt nếu ai viết `ap_dung: false` cạnh tên biến); hiện r3 không có khối nào như vậy.
- Ở `§8` và `§6.1 N26`, câu *"cách tắt là xoá biến và thôi gọi tay với `ap_dung: true`"* dựa vào kỷ luật; nếu cần chặn kỹ thuật cả hai đường khi login bot sai thì vô hiệu hóa workflow trong Actions (đã nêu ở `§9`).

---

### 4. Bảng lớp

| `class_slug` | finding / biểu hiện | mức cao nhất còn mở | nguồn / SHA | trạng thái | cách vá chung | phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `an-ninh-workflow-va-vong-lap-dong-mo` | `F01` (`V1.1(1)–(5)`) | — (đã đóng) | `#1864` F04, B lượt 1 @ `583a2d91…` → r2 @ `d206cb70…` (lịch sử: **2**, không đổi) | `dong` | `khu.py`, ghim SHA40 + `setup-python` ở `ghi`, `::add-mask::`, tập `L` fail-closed, khép B7.1/B7.3 | `kiem_b.py khung/khu` (trùng byte r2), N1/N3/N5/N12/N13/N14/N15 |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F02` (`V1.2(1)–(6)`) | — (đã đóng) | `#1864` (2), B lượt 1 @ `583a2d91…` → r2 @ `d206cb70…` (lịch sử: **3**, không đổi) | `dong` | Cách làm mới (`#1911 issuecomment-8056989695`): phạm vi công cụ, N19/N20/N21/N27 | `kiem_b.py ten/tai-lieu --thu-nen`, N1/N2/N5/N10/N14/N19/N20/N21/N27 |
| `so-do-nen-troi-va-sai-so-l1-l5` | `F03` (`V1.3(1)–(3)`) | — (đã đóng) | `#1864` (2), B lượt 1 @ `583a2d91…` → r2 @ `d206cb70…` (lịch sử: **3**, không đổi) | `dong` | `do_nen_b.py` nhúng + băm tập ref + 4 bất biến; sửa mô tả `411191c2`, cập nhật `continuation_base` | `TRICH do_nen_b.py .` (4 bất biến giữ nguyên lúc `07:02:38Z`) |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | `F04` (`V1.4(1)–(6)`, `V2.4(1)–(4)`) | — (đã đóng) | `#1864` (1), B lượt 1 @ `583a2d91…`, lượt 2 (`approve`) @ `d206cb70…` → r3 @ `28ce505d…` (lịch sử: **2**, không đổi) | `dong` | Khép `state`/`closed_at` tại B2/B6/B7.1/B7.2, POST 201 `doc_json` + `id` không bool, token `.strip()`/CR/LF, bảng `GITHUB_OUTPUT`, ngoại lệ `hong` ở B3 hàng 6 + tóm tắt | Đối chiếu r3 + `kiem_b.py ten` (199 đột biến) + N3/N4/N5/N8/N11/N12/N13/N15 |
| `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` | `F05` (`V2.5`) | — (đã đóng) | B lượt 2 (`approve`) @ `d206cb70…` → r3 @ `28ce505d…` (lịch sử: **0**, không đổi) | `dong` | Ghi đủ hai đường ghi thật (`KIEM_DONG_WP_AP_DUNG == '1'` hoặc `workflow_dispatch` `ap_dung: true`) ở `§5.1(d)`, `p1`, và toàn bộ đặc tả | `kiem_b.py ten` (`mot_ve`), `kiem_b.py tai-lieu` (vế `g`, `d_mot_ve`, `p1_mot_ve`, 20 đột biến) |

---

### 5. Phần chưa đo được (`KHONG_DO_DUOC`) & nhắc trước khi cấp lease

- **`KHONG_DO_DUOC`:** GitHub API / `master` sống / lease sống / `ai-dang-giu` cho 7 đường dẫn `write_set` / nội dung sống của `issuecomment-8056989695` / `git ls-remote` hai tag / số Issue đóng mỗi tháng / phút Actions / ba hành vi GitHub ở mục 11 (đo ở N25/N26).
- **Chưa chạy trong phiên này:** `actionlint`/`shellcheck`/canary (dùng lại lượt 2 do khung B1 trùng byte), `ops/kiem_dong_wp_gate_test.py`, `N1–N19` (chưa có tệp 1–3), `N22` trên ASUS thật, `N23`, `N25`, `N26`.
- **Nhắc cổng người trước khi thi công:** **0 P0, 0 P1, 0 P2, 0 P3 mở**; khối **`nang_tran` (`7 tệp / 2.500 dòng thêm`: tệp 1–6 ≤ `1.500`, tệp 7 ≤ `1.000`)** vẫn **CHƯA DUYỆT** — chờ chủ kho duyệt băm r3 `888a2174…772` kèm đúng khối này (**E5**/**E2**). Theo `ADR-0069` Q2, đây là revision đặc tả thứ 3 (cuối) của `kiem-dong-wp-gate-b`.

VERDICT: APPROVE
