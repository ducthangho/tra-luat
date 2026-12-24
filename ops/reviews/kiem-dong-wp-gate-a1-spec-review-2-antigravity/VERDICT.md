## Biên bản Review ĐẶC TẢ — Lượt 2 (`kiem-dong-wp-gate-a1` r2, Issue `#1878`)

### 0. Preflight, định danh & bằng chứng tự đo (chỉ đọc)

- **Đối tượng review:** [kiem-dong-wp-gate-a1-r2.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-2b/w/ops/specs/kiem-dong-wp-gate-a1-r2.md) (578 dòng, 79.634 byte, LF thuần, `has_CR=False`, `ends_with_LF=True`) — packet `KIEM-DONG-WP-GATE-A1` (`kiem-dong-wp-gate-a1`, `revision: 2`, `thay_the_revision: 1`, Issue `#1878`).
- **Exact `reviewed_sha`:** `e6971a856499322a007767c85560a3567547c471`
- **Exact `HEAD^{tree}`:** `8049f58f0a804aedd6367a84191a2bddaa0bae61`
- **SHA-256 đặc tả r2:** `2bbfde35f8fbde7b5b6b59734c2b5511dee0729516efb6ff3552b1ef0c1dcd19` (r1: `a7db553209394bc6f3aad0f45a469d11945831b1862c5c3d87d85809e0190add`, 57.602 byte)
- **Worktree đầu/cuối:** sạch (`## HEAD (no branch)`, không tạo/sửa tệp trong repo; script dò chỉ đặt trong thư mục scratch ngoài repo).
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, `model` (cấu hình phiên): `Gemini Helium` (chế độ suy luận cao nhất), `serving_model` / `serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, sandbox chuẩn (không truy cập mạng GitHub).
- **Phân loại Windows (`ADR-0060` M3, đúng thứ tự):** (1) không phải PR làn lưu trữ M8 → xét tiếp; (2) write set chạm `.claude/dev/ci_dang_ky_test.py` (`.claude/dev/**`), thêm mã Python dùng `subprocess`/`pathlib`/`encoding=`, và đặc tả khai `windows: required` ⇒ **`required`** (khớp N29).

**Kết quả kiểm (`passed` / `failed` / `skipped` / `not_run` / `KHONG_DO_DUOC`):**

| nhóm | phép kiểm / lệnh | rc | bằng chứng dương / kết luận |
|---|---|---:|---|
| `passed` | `python -B .claude/dev/packet_loop.py adr-song --root .` | `0` | `sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])` |
| `passed` | `python -B .claude/dev/packet_loop.py doctrine-scan --root .` | `0` | `sạch — đã quét 19 tệp, 0 chỗ chép doctrine` |
| `passed` | `python -B scripts/tl.py doc-claims-check --strict --json` | `0` | `ok: true`, `files_scanned: 136`, `flags: []`, `advisory_count: 393` |
| `passed` | `git diff-tree --check e6971a856499322a007767c85560a3567547c471` | `0` | 0 lỗi whitespace/EOL |
| `passed` | `packet_loop.py kiem-verdict` trên `a1/dac_ta-1.json` và `#1864/dac_ta-{1,2,3}.json` | `0` | cả 4 `HỢP LỆ` (`changes_requested`); số lần ở `#1864`: `tim-lease-…` 3, `trich-m8-…` 3, `tieu-chi-…` 3, `sai-luat-…` 2, `write-set-…` 2, `so-do-nen-…` 2, `an-ninh-…` 1, `hop-dong-cli-…` 1; ở A1 `dac_ta-1`: `trich-m8-…` (`F03`, P2) = 1 |
| `passed` | Kiểm grammar `_spec_merge`, `_che_khong_render`, 4 dòng khai đầu tệp, §3↔§5, §2↔§2.1 | `0` | `fence_errs=[]`, `bad_decl/inline/h1=[]`, `pids=['kiem-dong-wp-gate-a1']`, `revs=['2']`, `h1s=[('kiem-dong-wp-gate-a1', '2')]`; 4 dòng khai `ADR-0055`/`0053`/`0069`/`0060` đúng OID; 18 khoá §2.1, 17 mã `ma_ly_do` chủ động khớp 1–1 §2↔§2.1 (+ 2 mã giữ chỗ A2) |
| `passed` | Kiểm `continuation_base` `77408e2547…` (`H1`), `S2` `5650b6483b…`, PR `#1881` (`8d3bbd7674…`), `master` | `0` | `H1` vs `S2`: `rc=1`, `mb=bbe8290e45`, `diff M0..H1` = **21 tệp**, đều trong `ops/` (`ops/agy`, `ops/reviews`, `ops/specs`); `H1` vs `master` (`8d3bbd7674`): **`rc=0`** (`H1` nay đã là tổ tiên `master` qua merge PR `#1881`, cha `5650b6483b` và `77408e2547`) |
| `passed` | Đối chiếu §1 cục bộ trên [packet_loop.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-2b/w/.claude/dev/packet_loop.py), [don_rac.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-2b/w/ops/don_rac.py), [ci_dang_ky_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-2b/w/.claude/dev/ci_dang_ky_test.py), [lease_publish.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-2b/w/ops/lease_publish.py) | `0` | 3 blob (`115a47f6`, `29fc7836`, `260a949c`) trùng giữa `H0`, `S`, `H1`, `S2`, `master`, `HEAD`; 13/13 dòng hàm khớp; `ADR-0063` land tại `6fc9f6d9` (`2026-11-05`); `ops/specs/*.md` mức đỉnh: `M0` `44/555`, `H0` `49/560`, `H1` `50/561`; `tu_merge` grep 0 dòng; `_tinh_lop_tu_write_set` = `sensitive` cả bộ và từng tệp; M8 trên `H1`: **60/60** đủ `packet`, `merge_commit`, `lease_cuoi`, `tree_m`, 3 khoá đầu chuỗi khác rỗng; YAML mapping `ops/` trên `H1`: **949** (`mc+tm_no_lc=[]`); lease `ops/leases/` trên `H1`: **303/303** `lease_id`/`packet_id` cắt trắng khác rỗng và `packet_id` khớp `[A-Za-z0-9][A-Za-z0-9_-]{0,63}`; `478c6b2c` (`#1578`) ném `ValueError('YAML có anchor/alias')`; `_d5_ap`: `#1507` (`6a9fea09^1`) `False`, `#1509` (`92e97dcb^1`) `False`, `#1846` (`57c9873c^1`) `True`; 6/6 lease N28 đọc được trong ODB, `#1846` không có lease trên `H1`; 4 PR `numstat` khớp (`#1859` 2/+386, `#930` 5/+727, `#1589` 3/+939, `#1670` 4/+989); `MOI` khớp nguyên văn `ops/canh_do_lien_tiep_test.py`; 8/8 chuỗi cổng (`D5…`, `MIỄN…`, `CHƯA ĐÓNG ĐƯỢC WP`, `  THIẾU  `, `ĐÓNG ĐƯỢC WP `, `CÓ MIỄN:`) có mặt; `_doc_mien_cong` xác nhận `mien_cong:` trống / tốt+trống ⇒ `({}, True)`, `<!-- x --> mien_cong:` ⇒ `({}, False)`; `ops/don_rac.py` dòng 107–110 & 800–820 xác nhận `dot: None` cho `pr`, `may` và lượt theo lịch |
| `passed` | Kiểm bảng đột biến §6 & §13.1 & số học `nang_tran` (`ADR-0053`) | `0` | **205/205** tên đột biến duy nhất (0 trùng; `r1=161`, thêm **44**, bỏ **0**), khớp số `205` ở N26 và §1; **33/33** hàng §13.1 đủ đột biến trong §6 (`missing=[]`); dự toán tệp 1–3 `1.276–1.416` / trần `1.550` (dư `134` ≈ `9,46%`); tệp 4 hiện **578** / trần `590` (dư `12` dòng); `1.550 + 590 = 2.140` khớp khối `nang_tran` §7 (còn `# CHƯA DUYỆT`, có hiệu lực khi chủ kho duyệt băm r2) |
| `failed` | — | — | `0` |
| `skipped` | — | — | `0` |
| `not_run` | `ops/kiem_dong_wp_gate_test.py` (N1–N27), N28–N30; trọn `ci_dang_ky_test.py` trên nền | — | Tệp mã/test chưa tồn tại ở bước review đặc tả |
| `KHONG_DO_DUOC` | Mọi dữ kiện cần mạng GitHub & máy ASUS: nội dung Issue `#1878`, `#1879`, `#1864` và các comment `8024265232`, `8020087743`, `8020088319`, `8020115394`, `8025909735` (duyệt trần `ADR-0053` cho A1), `8025360786` (mục sổ `xet_lai_cach_lam` neo `loai=dac_ta luot=1`); log CI `gate-registry` job `159185326973` / run `51508557035`; 899 comment REST 17–24/12, 29 khối M8, 37 khối JSON `don_rac.v1`, `8000675685` (`#1687`), `7867554039` (`#1790`), 3 biên nhận YAML (`7860041269` `#1507`, `7861658264` `#1509`, `8000643195` `#1846`), `8000576371` (`#1846`), 8 comment `mien_cong:`, 15 Issue chạy cổng trên `S`, 1.532 cặp ref; `ai-dang-giu` sống; T1/T2 trên Windows và `KHONG_KHE_1460` của ASUS; model G4 trên đường subscription; `serving_model`/`serving_effort` | — | Sandbox không gọi được GitHub và không truy cập ASUS |

---

### 1. ĐỐI CHIẾU LƯỢT TRƯỚC (`dac_ta-1` @ `214813ac` → `dac_ta-2` @ `e6971a85`)

- **Hội tụ (`PROTOCOL §8.3`, `ADR-0069` Q4):** `U = 1` lớp mở cuối lượt 1 (`F03`, `trich-m8-don-rac-va-mien-cong-khong-kha-thi`), `F = 1` lớp **`ĐÃ VÁ THẬT`** ⇒ tỷ lệ hội tụ `r1 → r2` = **`1/1 = 100%`**.
- **Trần `ADR-0069` Q4:** Vì `dac_ta-2` đạt `APPROVE`, lớp `trich-m8-…` giữ nguyên ở **`3/5`** (không tăng lên 4; bản ghi `xet_lai_cach_lam` neo lượt 1 dẫn ở §10 `issuecomment-8025360786`, nội dung `KHONG_DO_DUOC` trong sandbox).

| `finding_id` | `class_slug` | mức lượt 1 → lượt 2 | nhãn đối chiếu | bằng chứng tự đo trên `e6971a85` |
|---|---|---|---|---|
| `F03` | `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | **P2** → *(đóng)* | **ĐÃ VÁ THẬT** | **Bất biến & thứ tự lọc:** `Q4.0` đặt bất biến chỉ cho phép bỏ khối nhờ giá trị đúng kiểu, khác rỗng, đúng mẫu (kèm 3 ngoại lệ có lý do). `Q4.4` viết lại thành bước 1→2→3: bước 1 dùng danh sách cho phép `[A-Za-z0-9][A-Za-z0-9_-]{0,63}` + `casefold() != lease.packet_id.casefold()`, nên `""`, `"   "`, `U+00A0`, `U+200B`, `"#1846"`, `" wp1 "`, khác hoa/thường đều rơi vào bước 2 `khoi_hong`; `merge_commit`/`lease_cuoi` rỗng/sai kiểu, thiếu `lease_cuoi` (khi có `merge_commit`+`tree_m`), mức đỉnh không phải mapping, dấu M8 linh hoạt hơn, rào không nhãn/`json` đều đi tới `khoi_hong` (`N14b`, 13 đột biến mới). **Quét mở rộng cả lớp:** `Q4.5` bỏ lọc trước theo chữ `don_rac.v1`, xử lý `schema` rỗng/vắng/sai kiểu (kèm khoá riêng `dot`/`ban_ghi_m8`/`nha_lease`), `schema` đệm khoảng trắng, mức đỉnh không phải object, `packet <= 0`, đưa bước 2 (`che_do`) lên trước bước 3 (`dot: null`), tách `dot` vắng/`""`/`0`/`false` khỏi `null`, và tách nhánh *sai khuôn* cho biên nhận YAML/không nhãn (khớp phép đo `_d5_ap` thật: `#1507`/`#1509` `False`, `#1846` `True`; `N16b`, 16 đột biến mới). `Q1.5` bổ sung `login.strip() == ""` ⇒ `readback_hong` (`N19`, `Q1_login_rong_la_nguoi_la`). **P3 lượt 1 của `F03`:** `Q4.6` đã xử lý `mien_cong:` trống (`split()==[]` không neo, `canh_bao`, không `IndexError`) và `<!-- x --> mien_cong:` (yêu cầu phần trước `mien_cong:` trên dòng gốc toàn khoảng trắng; `N17(m)-(n)`, 2 đột biến mới); §11 dòng 495 cập nhật tương ứng. Toàn bộ **33/33** hàng §13.1 đều có ca và đột biến trong §6 (`missing=[]`). |

**Kiểm các ghi chú P3 lượt 1 (không mở lớp ở lượt 1, r2 đã dọn đủ):**

- `F05` (`write-set-…`): §7 nêu `4 tệp / 2.140` (`tệp 1–3 ≤ 1.550`, `tệp 4 ≤ 590`, r2 = 578 dòng, còn `# CHƯA DUYỆT`); §8 ghi rõ merge nhánh `H1` cần **E2 M7** (đã hết vướng vì PR `#1881` merge `8d3bbd7` đã đưa `H1` vào tổ tiên `master`); §4 nêu đích danh `#1578` (`478c6b2c`, đã tự đo ném `ValueError('YAML có anchor/alias')`) và `#1695`; §10 tách `tim-lease-…` thành hàng riêng đúng `ADR-0069` Q3.
- `F06` (`tieu-chi-…`): N18 thêm `issue.json` không phải object và `html_url` Issue (`Q1_issue_khong_object`, `Q1_bo_kiem_url_issue`); N19 thêm `id: 0` (`Q1_nhan_id_0`); N21 thêm `<dir>` là symlink qua tiêm `os.path.islink` (`Q1_bo_kiem_symlink`); N31 thêm vế đỏ bỏ/sửa khối `nang_tran` trong lease.
- `F08` (`hop-dong-cli-…`): Q1.6 chốt `--lay` gặp PR ⇒ rc 10, stderr có `la_pr`, không ghi `<dir>` (`Q1_lay_nhan_pr`); QR.1 tách `rc != 0` (`git_loi`) với `kho_nong` (`QR_rev_parse_loi_la_nong`); QL.3 bác `lease_id`/`packet_id` thừa khoảng trắng (`QL_nhan_ten_khoang_trang`); QL.4 chốt `nha_lease` thành `None` khi `C[2]` vắng/sai dạng (`QL_nha_lease_tho`); Q5.1 ghi rõ `--lease <tệp chứa byte gốc của lease>` (`Q5_truyen_doi_so_lease`); Q5.3 chốt bỏ tiền tố `  THIẾU  ` trước khi so `X` và chép `thieu` (`Q5_giu_tien_to_thieu`).

---

### 2. Quét lớp mới & lưu ý kỹ thuật không chặn cho lượt thi công

Đã chạy phép thử phản chứng logic trên toàn bộ `Q1–Q5`, `QR`, `QL`, `§2.1`, `§3`, `§5`, `§6`, `§7`, `§8`, `§10`, `§11`, `§13` (gồm thử trực tiếp `_che_khong_render`, `_doc_mien_cong`, `_yaml_cay` của cây và đối chiếu `ops/don_rac.py`): **0 P0 · 0 P1 · 0 P2 mới** (mọi đường biên mới dò được đều fail-closed hoặc hẹp không gây hỏng hợp đồng đặc tả).

**Ghi chú triển khai không chặn** *(không mở finding P3 theo `ADR-0060` M1; executor lưu ý khi viết `ops/kiem_dong_wp_gate.py`)*:

1. **`Q4.5` bước 3 (`packet` là `null` hay đúng `N`):** Khi cài cần viết `packet is None or (type(packet) is int and packet == N)` (giống bước 4) để `packet: true` với `N = 1` không lọt qua phép so `True == 1` của Python (thực tế cổng D5 chỉ áp từ `#1509` trở đi).
2. **`Q4.6` đối chiếu *body gốc* khi có `<!-- … -->` chứa ký tự tách dòng Unicode:** Tự đo với `<!-- a\u2028b -->\nmien_cong: <M> D5 — ok`: `_che_khong_render` đổi `\u2028` thành dấu cách nên `raw.splitlines()` có **3** dòng còn `masked.splitlines()` có **2** dòng (`len(raw) == len(masked)`). Khi kiểm phần đứng trước `mien_cong:` ở body gốc, phải cắt theo offset `(start, end)` từ `masked.splitlines(keepends=True)` trên `raw` (đã đổi `\r\n` → `\n`), **không** ghép `zip()` theo chỉ số dòng.
3. **`Q1.6` `os.path.islink` với dấu gạch chéo cuối:** `os.path.islink("dir/")` trả `False` kể cả khi `dir` là symlink — chuẩn hoá bỏ dấu phân cách cuối (`os.path.normpath` hoặc `rstrip("/\\")`) trước khi gọi `islink`.
4. **`Q5.3` thay đường dẫn thư mục tạm bằng `<tam>`:** Trong dòng `D5 biên nhận <đường dẫn tạm>/don_rac_dot2.json: …`, đường dẫn tạm nằm sau tiền tố `"D5 biên nhận "` (không ở cột 0), và trên Windows dùng `\` — thay theo đúng tiền tố đường dẫn tệp (chuẩn hoá dấu phân cách của thư mục tạm).
5. **`Q4.4` / `Q4.5` biên phụ fail-closed:** `"\u200b".strip()` vẫn là `"\u200b"` (không ảnh hưởng `packet` vì `Q4.4` dùng danh sách cho phép; `merge_commit: "\u200b"` bị `Q4.6` bác và D1 đỏ; `lease_cuoi: "\u200b"` bị D4 đỏ). Biên nhận JSON hỏng viết trên 1 dòng có `lease_cuoi` (không ở đầu dòng) hay YAML `don_rac.v1` bị lỗi cú pháp kèm `lease_cuoi:` thụt lề (`8000643195`) đều hiếm hoặc vẫn fail-closed (`khoi_hong`). `Q4.5` bước 1 bỏ `che_do == "chay_kho"` trước bước 2 là chủ đích cho biên nhận chạy khô (`ops/don_rac.py` ghi `packet: null` ở lượt lịch).
6. **Cập nhật trạng thái sau khi soạn r2:** `continuation_base` `77408e2` nay đã là tổ tiên của `master` (`rc=0`, PR `#1881` merge `8d3bbd76742e205b8da5d5c89b198ab1493a6501`); §1 ghi `rc 1` so với `S2` là đúng tại thời điểm soạn (07:49Z), khi cấp lease vẫn đo lại theo §0/§8. Khối `nang_tran` §7 giữ `# CHƯA DUYỆT` và sẽ có hiệu lực khi chủ kho duyệt băm r2 `2bbfde35…` (cần chép nguyên khối vào lease theo `ADR-0053`, N31).

---

### 3. Bảng lớp (`ADR-0068` Q1 / `PROTOCOL §8.3`)

- **Tổng số lớp mở ở A1:** **0 lớp** (**0 P0 · 0 P1 · 0 P2 · 0 P3**).
- **Tổng số biểu hiện mở:** **0 biểu hiện**.

| `class_slug` | `finding_ids` / biểu hiện | mức cao nhất còn mở | lượt / SHA | lần xuất hiện (`ADR-0069`) | trạng thái | hướng vá chung | phép kiểm đóng lớp |
|---|---|---:|---:|---:|---|---|---|
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | `F03` *(0 biểu hiện mở; P2 và P3 lượt 1 đã đóng)* | `null` | `dac_ta-2` @ `e6971a85` | **3/5** *(không tăng ở lượt approve; đã có link sổ `8025360786` trong §10 — nội dung `KHONG_DO_DUOC`)* | `dong` (`ĐÃ VÁ THẬT`) | `Q4.0` bất biến lọc + bước 1→2→3 danh sách cho phép ở `Q4.4`/`Q4.5` + `Q4.6` `split()==[]`/HTML + `Q1.5` `login.strip()` | 33/33 hàng §13.1 có ca/đột biến ở `N14`/`N14b`/`N16b`/`N17(m)-(n)`/`N19` |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | *(0 finding mở; P3 lượt 1 đã dọn)* | `null` | `dac_ta-2` @ `e6971a85` | `2` *(kế thừa từ `#1864`)* | `dong` | Đóng đủ vế thiếu ở `N18`/`N19`/`N21`/`N31`, thêm `N14b`/`N16b` | `N1–N31`, N26 khớp đủ **205/205** tên đột biến duy nhất |
| `sai-luat-hieu-luc-adr0062` | *(0 finding mở)* | `null` | `dac_ta-2` @ `e6971a85` | `2` *(kế thừa từ `#1864`)* | `dong` | `Q2.1–Q2.6` giữ nguyên từ r1 | `N1–N6` (23 đột biến) |
| `write-set-tran-adr0053-va-tham-quyen-e5` | *(0 finding mở; P3 lượt 1 đã dọn)* | `null` | `dac_ta-2` @ `e6971a85` | `2` *(kế thừa từ `#1864`)* | `dong` | `nang_tran` `4 tệp / 2.140` (`1.550` + `590`), §8 E2 M7, §4 `#1578`/`#1695`, §10 tách hàng | `N31`, đo numstat, chủ kho duyệt băm r2 |
| `so-do-nen-troi-va-sai-so-l1-l5` | *(0 finding mở)* | `null` | `dac_ta-2` @ `e6971a85` | `2` *(kế thừa từ `#1864`)* | `dong` | Mọi phép đo cục bộ kiểm lại được (gồm `949`, `303/303`, `60/60`, `_d5_ap`, `478c6b2c`) đều khớp; tự sửa số liệu YAML `don_rac.v1` của r1 | Tái chạy lệnh §1 đúng OID (`M0`, `H0`, `H1`) |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | *(0 finding mở; P3 lượt 1 đã dọn)* | `null` | `dac_ta-2` @ `e6971a85` | `0` *(<2 ở `#1864`, giữ slug)* | `dong` | Vá đủ 6 P3 lượt 1 ở `Q1.6`/`QR.1`/`QL.3`/`QL.4`/`Q5.1`/`Q5.3` | `N7–N10`, `N18–N25` |
| `tim-lease-va-ref-mu-sau-don-rac-d4` | *(chuyển A2 `#1879`; 0 biểu hiện mở ở A1)* | `null` | `dac_ta-2` @ `e6971a85` | `2` *(kế thừa nếu gặp ở A1)* | `dong` *(chuyển A2)* | §4 ghi rõ `#1547`, `#1578` (`478c6b2c`), `#1695` chuyển A2 | `§4 ngoai_pham_vi`, `N7–N10` |

*(Lớp `an-ninh-workflow-va-vong-lap-dong-mo` ở `#1864` mới 1 lần, đã chuyển lát B — §4.)*

---

### 4. Phần chưa đo được (`KHONG_DO_DUOC`)

- Toàn bộ dữ kiện cần mạng GitHub: `git ls-remote origin`, nội dung Issue `#1878`, `#1879`, `#1864` và các comment `8024265232`, `8020087743`, `8020088319`, `8020115394`, `8025909735` (duyệt trần `ADR-0053`), `8025360786` (mục sổ `xet_lai_cach_lam` lượt 1); log CI `gate-registry` job `159185326973` / run `51508557035`; 899 comment REST 17–24/12, 29 khối M8, 37 khối JSON `don_rac.v1`, `8000675685` (`#1687`), `7867554039` (`#1790`), 3 biên nhận YAML (`7860041269` `#1507`, `7861658264` `#1509`, `8000643195` `#1846`), `8000576371` (`#1846`), 8 comment `mien_cong:`, 15 lượt cổng trên `S`, 1.532 cặp ref.
- `ai-dang-giu` sống trên remote, kết quả trọn `ci_dang_ky_test.py` trên nền `H1`, thời gian T1/T2 và `KHONG_KHE_1460` trên máy Windows ASUS, model G4 trên đường subscription, và `serving_model`/`serving_effort` (`ADR-0065`).

---

Bản đặc tả A1 r2 (`2bbfde35…`) đã vá triệt để `F03` cùng toàn bộ P3 lượt 1, tự quét mở rộng sang `Q4.5`/`Q1.5` với 44 đột biến mới (đủ **205/205** tên duy nhất), khớp kiểm tra cục bộ và không còn P0, P1 hay P2 mở. Nhắc bước kế tiếp: chủ kho duyệt băm r2 kèm khối `nang_tran` §7 (chép nguyên khối vào lease), đo lại `ai-dang-giu` và `tổ tiên` (`H1` nay đã là tổ tiên `master` qua PR `#1881`) trước khi cấp lease, và lưu ý 6 ghi chú triển khai ở mục 2 khi thi công.

VERDICT: APPROVE
