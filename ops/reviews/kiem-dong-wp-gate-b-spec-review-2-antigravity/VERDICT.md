## Biên bản Review ĐẶC TẢ — Lượt 2 (`kiem-dong-wp-gate-b-r2`)

### 0. Preflight, định danh & tách biệt kết quả kiểm tra (chỉ đọc)

- **Đối tượng review:** [kiem-dong-wp-gate-b-r2.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/ops/specs/kiem-dong-wp-gate-b-r2.md) (912 dòng, 108.609 byte, LF thuần, `CRLF = 0`) — packet `KIEM-DONG-WP-GATE-B` (`kiem-dong-wp-gate-b`, Issue `#1911`, revision `2`, thay thế r1 `98b15ff7…1386`).
- **Exact `reviewed_sha`:** `d206cb706deae79322658ef227ca7938f9aaffde`
- **Exact `HEAD^{tree}`:** `2883b062d88b7e1c1c125de7016d90003d118a4f`
- **SHA-256 đặc tả:** `235be239d8236bcabd42c28ae88cb895c2789303934bc8c1dce416bd9571392c`
- **SHA-256 hai kịch bản nhúng (tự đo khớp 100%):**
  - `do_nen_b.py`: `34238e2c9ae31b44aa2d419c3c37ce1e7975cf008294d48d2fe964795c3fba7c`
  - `kiem_b.py`: `4d635ff429f87395f3e5cbf9f293e10af385121e5e844c06e4a7c2e52559bcae`
- **Trạng thái worktree đầu/cuối:** sạch (`git status --short` rỗng; không ghi/sửa tệp trong kho; script phản chứng đặt ở `scratch/` ngoài kho).
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, model cấu hình phiên: `Gemini Helium (XHigh)`, `serving_model` / `serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, sandbox không có mạng.
- **Khối `nang_tran` (`7 tệp / 2.360 dòng thêm`, tệp 1–6 ≤ `1.430`, tệp 7 ≤ `930`):** **CHƯA DUYỆT** (đúng như header/mục 7 ghi; chỉ có hiệu lực khi chủ kho duyệt băm kèm đúng khối này — **E5** / **E2**). Dự toán tệp 1–6 (`70+280+780+1+22+2 = 1.155` tới `80+330+930+1+30+3 = 1.374 ≤ 1.430`) và tệp 7 (`912 ≤ 930`) nhất quán.
- **Phân loại Windows (`ADR-0060` M3 bước 2):** **`required`** (chạm `.github/workflows/**`, `.claude/dev/**`, mã dự kiến dùng `subprocess`, và đặc tả khai `windows: required`).
- **Tài liệu đã đối chiếu:** verdict lượt 1 (`8c9fd8db…:ops/reviews/kiem-dong-wp-gate-b-spec-review-1-antigravity/VERDICT.md`), [THE_VONG_VA_REVIEW.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/docs/THE_VONG_VA_REVIEW.md), [SKILL.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/.claude/skills/soan-spec/SKILL.md), [PROTOCOL_DA_PHIEN.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/docs/PROTOCOL_DA_PHIEN.md), `ADR-0053/0060/0062/0063/0067/0068/0069/0070`, toàn bộ 15 tệp `.github/workflows/*.yml`, [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/ops/kiem_dong_wp_gate.py), [don_rac.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/ops/don_rac.py), [canh_do_lien_tiep.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/ops/canh_do_lien_tiep.py), [lease_publish_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/ops/lease_publish_test.py), [ci_dang_ky_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/.claude/dev/ci_dang_ky_test.py), [packet_loop.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/.claude/dev/packet_loop.py).

| nhóm | phép kiểm / lệnh | rc | bằng chứng dương / kết luận |
|---|---|---:|---|
| `passed` | `TRICH kiem_b.py ten` | `0` | `19 ca, 186 đột biến` (khớp từng hàng N1–N19: 24+8+5+8+11+9+20+6+10+9+15+14+11+16+8+4+2+1+5 = 186, 0 trùng), `DAT` |
| `passed` | `TRICH kiem_b.py khung` | `0` | `34 đột biến YAML, 4 uses ghim SHA40, 11 biểu thức, 4 thân run`, `DAT` |
| `passed` | `TRICH kiem_b.py khu` | `0` | `20007 đầu vào, 5 vế; 6 đột biến bị giết`, `DAT` |
| `passed` | `TRICH kiem_b.py windows --tu-kiem` | `0` | `7 ca tự kiểm`, `DAT` |
| `passed` | `TRICH kiem_b.py tai-lieu . --thu-nen` | `0` | Nền đỏ đúng 16 vế (`a1 a1- a2 a2- b1 b1- b2 c c- d e1 e1- e2 p1 p1- p2`); sau `SUA` trong bộ nhớ: `18 đột biến`, `TAI LIEU: DAT` |
| `passed` | `TRICH kiem_b.py spec . d206cb706deae79322658ef227ca7938f9aaffde` | `0` | `sha256 235be239…392c, 912 dòng, 7 đường dẫn`, `DAT` |
| `passed` | `TRICH do_nen_b.py .` (so mục 1) | `0` | Chạy `05:56:32Z` trên `1.575` ref (`5d52910f…14ed`); cả 4 bất biến giữ nguyên (bảng chi tiết bên dưới) |
| `passed` | `actionlint` 1.7.7 + `shellcheck` 0.11.0 trên khung B1 r2 + canary | `0` | `actionlint -shellcheck=`: rc `0`, rỗng; `actionlint` (kèm `shellcheck`): rc `0`, rỗng; `shellcheck -s bash -e SC1091,SC2194,SC2050,SC2154,SC2157,SC2043` trên cả 4 thân `run`: rc `0`; canary `echo $X` & `echo $KDWG_CANARY`: rc `1` (`SC2086`); `types: [dong]`: rc `1` (`[events]`); `Y_lint_bieu_thuc_hong` (`viecc`): rc `1` (`[expression]`); `Y_lint_run_khong_nhay` qua `-shellcheck=`: rc `0`, qua `shellcheck`: rc `1` (`SC2086`) |
| `passed` | Fuzz `khu()` 50.000 mẫu + probe `thu_m8`/`thu_don_rac`/`thu_mien` thật + `B5` regex | `0` | `FUZZ 50000: CLEAN` (lũy đẳng, ≤300, NFC, không còn `/blob/`, `/tree/`, `skip-checks`, `@`, `[]`, `<>`, `` ` ``, `~`, whitespace lạ); comment B8 vào hàm thật: `khong_co_m8`, `{}`, `None`, `0` khối rào, `0` cảnh báo, `0` `@`, `0` dòng mở `/` |
| `passed` | Cổng sẵn có: `adr-song`, `doctrine-scan`, `doc-claims-check --strict --json`, `lease_publish_test.py --chi-ca=t31_` | `0` | `69 ADR / 69 §20`; `20 tệp, 0 chỗ chép`; `ok: true, files_scanned: 136, flags: []`; `lease_publish: 1/1 đạt` |
| `passed` | Đối chiếu commit/OID/blob/mã lý do/§20/15 workflow/`411191c2`/`b111588d`/`ci.yml`/`don_rac.py` | `0` | 3 OID đầu tệp (`at=0, p1=128, in_fp=True`); `022f86a6` tree `987275e5…`, `12:10:15+07:00` (`05:10:15Z`); 6 blob nền khớp H0 & H; 19 mã lý do (`4` `Do`, `14` `KhongDoDuoc`, `1` `loi_bat_ngo`); 6 vị trí §20 (`packet_loop.py`: `10`, 5 tệp kia: `0`); 15 workflow (`0` nghe `issues`, `3` `issues: write`, `11` `concurrency`); `411191c2` chỉ tham chiếu `#484`, `355`/`972` nằm trong băm; `a26af69b…` có mặt tại `b111588d:.github/workflows/nlm-ingest-ui-windows.yml:263,288` & log `setup-python@v5`; `ci.yml` cài cả `actionlint` và `shellcheck` ở `gate-registry` (dòng 1090–1126); `don_rac.py` dò `/blob/`, `/tree/` phân biệt hoa thường (`git grep -F`) |
| `failed` | — | — | `0` (2 lớp P3 ghi riêng bên dưới) |
| `skipped` | — | — | `0` |
| `not_run` | `ops/kiem_dong_wp_gate_test.py` | — | Đã chạy thử nhưng hủy ở ~4m12s chưa ra kết quả (Windows chạy chậm); không nhận số của mình. Ghi chú riêng: phiên điều phối báo `304/304`, `TONG: DAT` trên `022f86a` |
| `KHONG_DO_DUOC` | GitHub API / `git ls-remote` / `ai-dang-giu` / `#1911#issuecomment-8056989695` / `N25`–`N26` | — | Sandbox không có mạng (ghi nhận riêng kết quả ngoài đặc tả của phiên điều phối: `11bd719…` = `actions/checkout v4.2.2`, `a26af69…` = `actions/setup-python v5.6.0`) |

---

### 1. Kiểm chứng cách làm mới (`xet_lai_cach_lam` — `#1911 issuecomment-8056989695`)

1. **So sánh từng số của `do_nen_b.py` nhúng ở mục 14:**

| chỉ số | đặc tả mục 1 (`05:39Z`) | tự chạy (`05:56:32Z`) | chênh / nhận xét |
|---|---|---|---|
| `ref` | `1.575 = 521 origin + 1.054 luu-tru` | `1.575 = 520 origin + 1.055 luu-tru` | 1 nhánh đã lưu thành tag `luu-tru/*` |
| `sha256 tập ref` | `073c3d7e…5efb` | `5d52910f…14ed` | khác băm ⇒ phép đo mới; xét 4 bất biến |
| `origin/master` | `022f86a6…73ef` (H) | `affd1ddd…a6cb` (PR `#1914`) | tiến 1 PR, chỉ sửa 3 tệp `dkmt` (0 giao `write_set`) |
| `blob lease` | `1.532` | `1.533` | `+1` |
| `Issue có V` | `388` | `389` | `+1` |
| `chỉ có vai khác` | `3 (#213 #214 #728)` | `3 (#213 #214 #728)` | khớp đúng |
| `role ngoài năm vai` | `0` | `0` | **bất biến giữ nguyên** |
| `luật B3` | `197 ap · 191 khong_ap · 0 khong_ro_moc` | `198 ap · 191 khong_ap` (`0 khong_ro_moc`) | **bất biến giữ nguyên** (`+1 ap`) |
| `chỉ đọc leased_at_utc` | `10 (#1166 #1170 #1302 #1303 #1308 #1309 #1422 #1434 #1448 #1707)` | đúng 10 Issue đó | **bất biến giữ nguyên** |
| `đọc thêm lease_until` | `0` | `0` | khớp đúng |
| `mục giờ (blob × trường)` | `2.689` | `2.691` | `+2` (khớp `+1` blob) |
| `ngoài mẫu …SSZ` | `80 mục (72 .ffffff+00:00, 8 .ffffffZ), 8 Issue` | `80 mục ({'.999999+99:99': 72, '.999999Z': 8}), 8 Issue` | khớp đúng danh sách 8 Issue |
| `bỏ mục ngoài mẫu / mẫu nới cũng bác` | `0 · 0` | `0 · 0` | khớp đúng |
| `blob không rõ chủ` | `1: 411191c2` | `1: 411191c2` | khớp đúng |
| `số trong blob ấy, có V` | `3 (#355 #484 #972)`, cả ba `khong_ap` | `3 (#355 #484 #972) ['khong_ap', 'khong_ap', 'khong_ap']` | **bất biến giữ nguyên** |
| `số trong blob ấy, không có V` | `33` (4 số > 5 chữ số) | `33` (`389917, 837055, 941797, 2841784` > 5 chữ số) | khớp đúng |

2. **Kiểm tra cách làm mục 6 (`nghiem_thu`):** Bảng công cụ ở đầu mục 6 nói đúng phạm vi thật của `t24`, `t31`, `t33`, `t137`, `loi_actionlint`, `adr-song`, `doctrine-scan`, `doc-claims-check` (khớp mã nguồn). Mọi hàng N1–N19 và N20–N27 đều nêu đủ công cụ, đầu vào, lệnh, đột biến đối chứng và người đo. Riêng `ops/cong_cu.py kiem-tra --json` trên máy này cho thấy `actionlint` 1.7.7 `DAT`, `shellcheck` 0.11.0 `DAT` (chú ý `cong_cu.yaml` đặt `bat_buoc: false` cho `shellcheck`, nên N19 tự đỏ `KHONG DO DUOC` khi vắng công cụ là đúng).

---

### 2. ĐỐI CHIẾU LƯỢT TRƯỚC

| finding lượt 1 | lớp | xếp loại | bằng chứng tự đo trên r2 (`d206cb70…`) |
|---|---|---|---|
| **F01** (P1) — 5 biểu hiện `V1.1(1)–(5)` | `an-ninh-workflow-va-vong-lap-dong-mo` | **ĐÃ VÁ THẬT** | `V1.1(1)`: `khu.py` bẻ mọi `(?i)skip-checks` (`skip checks: true`) và dùng lookahead `/(blob\|tree)(?=/)` khớp `don_rac.py` (phân biệt hoa thường); `kiem_b.py khu` `DAT` + fuzz 50.000 mẫu `CLEAN`. `V1.1(2)`: 4 `uses:` ghim SHA40 + `ghi` có `setup-python` `3.12`; `actionlint` + `shellcheck` rc `0`. `V1.1(3)`: B9 in `::add-mask::<base64>` sau kiểm `GITHUB_ACTIONS == 'true'` của B2 và trước tiến trình con đầu tiên; `ghi` không dựng/in. `V1.1(4)`: B3 tách tập `L` (`role` ngoài `VAI + VAI_BO`, gồm `null`/sai kiểu) ⇒ `nghi_packet` rc `1`; N5 có đột biến `M_vai_la_im_lang`, `M_vai_la_kem_cu_im_lang`. `V1.1(5)`: B7.1 khép đủ vế `VIEC`; B7.3 áp luật GET của B2, kiểm từng phần tử `events`, `actor: null`, khử trùng `id` (N12, N13). |
| **F02** (P2) — 6 biểu hiện `V1.2(1)–(6)` | `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | **ĐÃ VÁ THẬT** | `V1.2(1)`: N19 vào tệp 3 gọi tách `actionlint -shellcheck=` + `shellcheck -s bash -e <SC của t137>` + canary mỗi lần chạy + đỏ khi `tim` trả `None` hoặc `chay` giả trả 0; `ci.yml` cài cả hai ở `gate-registry`; `t31` tách sang N27. `V1.2(2)`: `tai-lieu` trong `kiem_b.py` kiểm đủ 10 chỗ sửa, vế dương/âm, nối đoạn, dạng chữ/số (`(1\|một)`, `(sáu\|6)`, `(hai\|2)`), bảng 8 vị trí từng dòng; `18` đột biến phủ hết 17 vế; N27 chạy `doc-claims-check --strict --json`. `V1.2(3)`: N2 đếm 11 `${{` trên chữ thô, bảng đóng `{đường dẫn: biểu thức}` ngoài `run:`, 5 đột biến `Y_bieu_thuc_*`. `V1.2(4)`: N14 phủ cả `lease_id`, 4 dạng `skip-checks:`, lũy đẳng chuỗi >300 cắt qua `/blob/`. `V1.2(5)`: đủ 4 đột biến `Y_*` ở N1, 3 ở N5, `HET_GIO_GIT = 120 s` ở B3, regex `<[^<>]*>` ở B5/N10, regex `(?i)\bADR[-_ ]?([0-9]{4})\b` ở N21. `V1.2(6)`: đồng bộ *not planned* / *duplicate* ở §5.1(d), B5, B8, N9, N14. |
| **F03** (P2) — 3 biểu hiện `V1.3(1)–(3)` | `so-do-nen-troi-va-sai-so-l1-l5` | **ĐÃ VÁ THẬT** | `V1.3(1)`: `do_nen_b.py` nhúng đo trên 1.575 ref (`388 / 197 / 191 / sót 10`), băm tập ref + quy tắc bất biến; tự chạy khớp cả 4 bất biến. `V1.3(2)`: mô tả đúng `411191c2` (đã `git cat-file -p`), cập nhật `continuation_base` = `022f86a6` (3 merge sau H0, 22 tệp, 0 giao `write_set`). `V1.3(3)`: tách 3 hàng công cụ/`actionlint -shellcheck=`/`shellcheck` ở mục 1 và ghi rõ 80 mục timestamp được B3 nhận. |
| **F04** (P3) — 6 biểu hiện `V1.4(1)–(6)` | `hop-dong-cli-readback-va-goi-cong-chua-khep` | **ĐÃ VÁ THẬT** (6 biểu hiện cũ; còn 4 điểm P3 nhỏ mới của r2 ở mục 3) | `V1.4(1)`: "một lượt, một ảnh" (`<dir>` của lượt cuối) + kiểu `thieu`/`lease_id`/`merge_commit`/`m8_url` (N7, N9). `V1.4(2)`: B5 ghi rõ `_khoi_m8` rộng là cố ý, cấm lọc hẹp. `V1.4(3)`: B7.5 GET đọc lại comment theo `id`, đủ 4 vế (N11). `V1.4(4)`: B7.6 thoát mã 1 cho `bo_thu_hong` ở mọi nhánh gồm `da_doi` (N11). `V1.4(5)`: B3 dùng `MOC_ADR0062 = "2026-11-04T08:36:24Z"` khớp `ADR0062_TIME` (`packet_loop.py:3516`) và `ADR-0063`, ghi chú lệch 1 s so với committer time. `V1.4(6)`: B3 nhận phần lẻ 1–9 chữ số với `Z`/`+00:00`, fail-closed `khong_ro_moc` khi lỗi (N6). |

---

### 3. Finding P3 còn mở (0 P0 · 0 P1 · 0 P2 · 2 lớp P3)

> Không có lỗi P0/P1/P2 mở (đủ điều kiện approve theo tiêu chí lượt này). Theo `ADR-0060` M1, **cả hai lớp P3** dưới đây phải được đóng có bằng chứng ở revision mới **hoặc** được chủ kho miễn tường minh neo đúng SHA trước khi đóng băng/merge.

1. **`F04` — `hop-dong-cli-readback-va-goi-cong-chua-khep` — P3** *(4 điểm chính xác nhỏ mới phát sinh/lộ rõ ở r2; cả 6 biểu hiện lượt 1 đã vá thật)*:
   - **B2 / B6 / B7.1 `closed_at`:** B2 không yêu cầu `closed_at` phải tồn tại và qua `_ngay` khi `state == "closed"`, trong khi B6 nói *"Trường phụ không qua được luật dạng của B7.1 thì `thu` ghi `null`"* còn B7.1 không cho `closed_at` là `null` (thực tế vẫn fail-closed ở `ghi` mã 2, nhưng nên nói rõ `closed_at` hỏng dừng ngay ở `thu` thay vì đẩy sang `ghi`).
   - **B7.5 `id` bool & `doc_json`:** B7.3 ghi rõ `id nguyên ≥ 1 (không nhận bool)`, nhưng B7.5 chỉ ghi `id nguyên ≥ 1` và không nhắc lại đọc thân phản hồi POST 201 qua `doc_json`.
   - **B2 / B9 `GH_TOKEN` khoảng trắng & số dòng `GITHUB_OUTPUT`:** B2 chỉ đòi `GH_TOKEN` *"khác rỗng"* (trong khi `lay()` của bộ thu `.strip()` và ký tự `\n` trong token sẽ bẻ dòng `::add-mask::`); B6 nói nhánh khác chỉ ghi `can_ghi=false` trong khi B9 nói `GITHUB_OUTPUT` *"nhận đúng hai dòng"* (nên ghi rõ có ghi `viec=` rỗng hay không).
   - **B3 hàng 6 bỏ qua `hong`:** cố ý để `#355 #484 #972` (do chữ số nằm trong `411191c2`) không thành `nghi_packet`, nhưng nên chú thích thẳng hệ quả: một blob hỏng mới (không đọc được `packet_issue`) xuất hiện trên một Issue cũ `khong_ap` sẽ không bật `nghi_packet` ở hàng 6.

2. **`F05` — `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` — P3** *(mới ở r2, lần 1)*:
   - Ở [kiem-dong-wp-gate-b-r2.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-spec-2/w/ops/specs/kiem-dong-wp-gate-b-r2.md#L367-L372) mục 5.1(d) (chèn vào `ADR-0060`) và chuỗi `p1` của `bang_sua` (chèn vào `PROTOCOL_DA_PHIEN.md` §20, dòng 850), đặc tả viết *"chỉ ghi khi biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`; chưa đặt thì nó chỉ đo và in kết quả"*, bỏ sót nhánh `workflow_dispatch` với `inputs.ap_dung: true` của B1 (`AP_DUNG` ghi thật kể cả khi biến kho chưa đặt). Không làm hở an ninh vì B1 và mục *Công tắc* đã nêu đúng (`ops-don-rac-lich.yml` cũng ghi đủ cả hai vế ở chú thích đầu tệp), nhưng câu văn đưa vào `ADR-0060` và `PROTOCOL` nên bổ sung *"(hoặc khi gọi tay với `ap_dung: true`)"*.

*(Ghi chú không tính finding: `kiem_b.py` `so_log` chỉ bắt `LỌT`/`ĐỎ:`/`ĐỘT BIẾN ...: mong ...` ở T1 — đã kiểm khớp toàn bộ lệnh `print` hiện tại của `ci_dang_ky_test.py` dòng 2022–5302; `§1` dòng 95 ghi khung r2 "khác ở bốn dòng `uses:` và một bước mới" thực tế là 3 dòng `uses:` thay + 1 bước mới thành 4 `uses:`.)*

---

### 4. Bảng lớp

| `class_slug` | finding / biểu hiện | mức cao nhất còn mở | nguồn / SHA | trạng thái | cách vá chung | phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `an-ninh-workflow-va-vong-lap-dong-mo` | `F01` (`V1.1(1)–(5)`) | — (đã đóng) | `#1864` F04, B lượt 1 @ `583a2d91…` → r2 @ `d206cb70…` (lịch sử: **2**, không tăng ở lượt `approve`) | `dong` | `khu.py`, ghim SHA40 + `setup-python` ở `ghi`, `::add-mask::` base64 sau kiểm `GITHUB_ACTIONS`, tập `L` fail-closed, khép B7.1/B7.3 | `kiem_b.py khung/khu`, `actionlint`+`shellcheck`+canary, N1/N3/N5/N12/N13/N14/N15 |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F02` (`V1.2(1)–(6)`) | — (đã đóng) | `#1864` (2), B lượt 1 @ `583a2d91…` → r2 @ `d206cb70…` (lịch sử: **3**, không tăng ở lượt `approve`) | `dong` | Áp cách làm mới (`xet_lai_cach_lam` `#1911 issuecomment-8056989695`): tách phạm vi từng công cụ, N19/N20/N21/N27 chạy được kèm đột biến | `kiem_b.py ten/tai-lieu --thu-nen`, N1/N2/N5/N10/N14/N19/N20/N21/N27 |
| `so-do-nen-troi-va-sai-so-l1-l5` | `F03` (`V1.3(1)–(3)`) | — (đã đóng) | `#1864` (2), B lượt 1 @ `583a2d91…` → r2 @ `d206cb70…` (lịch sử: **3**, không tăng ở lượt `approve`) | `dong` | `do_nen_b.py` nhúng kèm băm tập ref và 4 bất biến; sửa mô tả `411191c2`, cập nhật `continuation_base`, tách trạng thái `actionlint`/`shellcheck` | Chạy lại `TRICH do_nen_b.py .` (4 bất biến đạt) |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | `F04` (`V1.4(1)–(6)` đã vá; 4 điểm P3 nhỏ mới ở B2/B3/B6/B7.5/B9) | **P3** | `#1864` (1), B lượt 1 @ `583a2d91…`, r2 @ `d206cb70…` | `mo` | Siết 4 dòng đặc tả B2/B3/B6/B7.5/B9 (hoặc chủ kho miễn P3 neo đúng SHA theo `ADR-0060` M1) | Đối chiếu trực tiếp r3 hoặc comment miễn của chủ kho |
| `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` | `F05` (§5.1(d) và `p1` §20 bỏ sót nhánh `workflow_dispatch` `ap_dung: true`) | **P3** | B lượt 2 @ `d206cb70…` | `mo` | Bổ sung cụm `(hoặc gọi tay với ap_dung: true)` vào §5.1(d) và `p1` (hoặc chủ kho miễn P3 neo đúng SHA) | `kiem_b.py tai-lieu` sau cập nhật hoặc comment miễn của chủ kho |

---

### 5. Phần chưa đo được (`KHONG_DO_DUOC`)

- **GitHub API / live remote:** `master` sống, lease sống, `ai-dang-giu` cho 7 đường dẫn `write_set`, nội dung sống của mục sổ `issuecomment-8056989695`, `git ls-remote` hai tag `v4.2.2`/`v5.6.0` (chỉ dẫn riêng đo ngoài đặc tả của phiên điều phối), số Issue đóng mỗi tháng, phút Actions, và ba hành vi GitHub ở mục 11 (đo ở N25/N26).
- **`ops/kiem_dong_wp_gate_test.py` trên HEAD hiện hành:** đã hủy khi chưa xong ở ~4m12s (`not_run`; ghi nhận riêng số đo ngoài đặc tả của phiên điều phối `304/304`, `TONG: DAT` trên `022f86a`).
- **T1/T2 trên máy Windows thật (N22), `full_mutant_audit` (N23), và model G4 lúc thi công.**

---

**Ghi chú trước khi cấp lease/thi công:**
- **0 P0, 0 P1, 0 P2 mở** ⇒ đủ điều kiện `APPROVE` đặc tả ở lượt 2.
- Còn **2 lớp P3 mở** (`hop-dong-cli-readback-va-goi-cong-chua-khep`, `loi-khai-cong-tac-adr-thieu-nhanh-dispatch`) — xử lý theo `ADR-0060` M1 (vá ở bản mới hoặc chủ kho miễn neo đúng SHA) trước khi đóng băng/merge.
- Khối **`nang_tran` (`7 tệp / 2.360 dòng thêm`: tệp 1–6 ≤ `1.430`, tệp 7 ≤ `930`)** vẫn **CHƯA DUYỆT** — chờ chủ kho duyệt băm kèm đúng khối này (**E5**).

VERDICT: APPROVE
