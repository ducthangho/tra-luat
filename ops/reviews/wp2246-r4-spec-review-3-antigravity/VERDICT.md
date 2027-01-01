# Verdict đặc tả wp2246 r4 (lượt 3) — `changes_requested`

**1 finding mở (0 P0, 0 P1, 1 P2, 0 P3): `F10` (P2, lớp `lease-base-precondition`).**

Các lời khai về bản vá và tương tác mã với `wp2192` đều đúng khi tự đo: bản vá `noi-dung-r4.patch` chỉ đổi đúng 1 giá trị băm `_legacy_main` (`6db3bd1d…` → `15e0f67b…`) so với r3, `cham2181_khoa` khớp 15/15 hàm và vẫn bắt đỏ đột biến trên `_legacy_main`; thay đổi của `wp2192` (`b890a24b..5e472a8f`) không làm hỏng chốt kẹp, hai ca canh, 25 mỏ neo `BIEN`, 30 đột biến `DICH`, 40 ca `CA`, `.glob(` hay A6 Ruff; A1 bỏ `patch-id` vẫn đủ chặt nhờ so blob + cây + diff thô; A8c (`gate_output: not_measured`) được xác minh trực tiếp trên `kiem-dong-wp` không kéo theo D2b; 14/14 băm bảng tệp, `r4/ket-qua-linux.txt`, `r4/ke_thua/dem_lop.py` và cách đếm revision `ADR-0069` Q2 (r2 không có verdict nên không tính, r4 là revision thứ 3/3) đều khớp.

Tuy nhiên, **điều kiện cấp lease ở mục `thay_doi_so_voi_r3` không chặt** (`F10`, P2): điều kiện `"commit ấy đã là tổ tiên của origin/master, và ai-dang-giu trả không còn người giữ"` vẫn **đạt (`rc=0`)** ngay cả khi head của PR #2253 tiến thêm một commit sửa lỗi `C_fix` đè trên `5e472a8f` trước khi merge (trái chính câu sau đó của đặc tả: *"Head của #2253 đổi trước khi merge thì r4 hết dùng"*), và vẫn **đạt** khi `origin/master` đã đổi `.claude/dev/packet_loop.py` / `.claude/dev/packet_loop_test.py` / `.claude/dev/packet_loop_test_manh.py` / `.claude/dev/launcher.py` sau `5e472a8f` (r4 đã xoá câu bất biến 3 tệp từng có ở `do_nen` của r3 mà không đưa vào điều kiện cấp lease). Vì Executor rẽ nhánh từ `5e472a8f` cố định (không phải `origin/master`), lệch ở `packet_loop.py` cho phép A1–A6 và K0 đều đạt trên bản cũ `5e472a8f` và merge sạch (`merge-tree rc=0`) mà A2–A4 chưa từng đo `objective` trên `packet_loop.py` thật của `origin/master` (CI Ubuntu không chạy `nghiem_thu.py`, còn `full_mutant_audit` được miễn theo A8b); lệch ở `packet_loop_test.py` gây xung đột merge (`merge-tree rc=1`) sau khi đã cấp lease mà sửa thì vỡ A1. Chưa đủ điều kiện `approve` theo `ADR-0060`, `ADR-0068`, `ADR-0069`.

Đã ghi `dac_ta-3.json` (`verdict_lop.v1`, 12 khoá) và xác minh bằng `packet_loop.py kiem-verdict --truoc ws\ops\specs\wp2246\review\verdict_lop\dac_ta-2.json rv4\dac_ta-3.json` (`rc=0`, **HỢP LỆ**).

---

## 1. Đối tượng review và danh tính reviewer

| Thuộc tính | Giá trị xác minh |
|---|---|
| Repository đặc tả (`GOC\ws`) | HEAD `7c92a2a13ee30b7f90e87081cc444845d68e564f`, tree `1d52bd2177034c8de0f2573c05db76de04931f51` (worktree sạch đầu và cuối lượt) |
| Đặc tả đối tượng | `ops/specs/wp2246-r4.md` — SHA-256 `b8a47605d957bccb70de5c0c2ea3ee760b51c0d21245d2a1bb6f8f676e98fe35` (khớp tuyệt đối) |
| Cây chạy kiểm (`GOC\cay`) | HEAD `5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef`, tree `77ca382da17a56a34c8a65b77cd1623c5515b47f`, `M .claude/dev/packet_loop_test.py` (`+379/−12`), blob `3407cbe02b41a0337756682dd8d98c431e7ba43e` (chỉ đọc đầu và cuối lượt) |
| Hiện vật đi kèm | Khớp 14/14 SHA-256 trong bảng tệp của `ops/specs/wp2246-r4.md` |
| Trục / Lượt | `dac_ta` / lượt `3` (kế thừa `dac_ta-2.json` trên r3) |
| Review Class / Risk | `sensitive` (`lease_publish._tinh_lop_tu_write_set([".claude/dev/packet_loop_test.py"]) == "sensitive"`) |
| Model & Reviewer | Google Antigravity — model họ Gemini (`provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`) |
| Môi trường đo cục bộ | Windows, `C:\Python313\python.exe` (Python 3.13, `-W ignore`), `PYTHONPATH=GOC\cay\.claude\dev`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `TEMP/TMP=GOC\rv4` |

---

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu: `ops/reviews/wp2246-r3-spec-review-2-antigravity/VERDICT.md`, `GHI-CHU.md` và `ops/specs/wp2246/review/verdict_lop/dac_ta-2.json`.

- Lượt trước (`dac_ta-2`, r3) có kết luận **`approve`**, **0 finding mở** (`findings: []`), cả 6 lớp của lượt 1 (`clamp-companion-copy-integrity`, `guard-clamp-test-coverage`, `acceptance-observation`, `review-history-evidence`, `spec-evidence-accuracy`, `patch-context-whitespace`) đều đã `dong`.
- Do lượt trước không có finding nào mở, mục `doi_chieu` trong `dac_ta-3.json` là `[]` theo `ADR-0069` Q5 (đã được `kiem-verdict --truoc dac_ta-2.json` xác nhận hợp lệ).
- Ba ghi chú sau r3 đều đã được đưa vào r4 và đã kiểm chứng lại:
  1. Ghi chú điều phối (`GHI-CHU.md`) về `git patch-id` dừng ở dòng ngữ cảnh trống không có dấu cách → A1 đã bỏ `patch-id`.
  2. Ghi chú vận hành 1 của reviewer r3 (dòng 5 `r3/ket-qua-linux.txt` bị cắt đuôi) → `r4/ket-qua-linux.txt` dòng 5 đã đủ trọn vẹn (`... · 1 tệp đổi · đạt`).
  3. Ghi chú vận hành 2 của reviewer r3 (cách điền biên bản cho A8c không kéo theo D2b) → A8c đã ghi rõ `gate_output: not_measured`, đã chạy thử `kiem-dong-wp` xác nhận đạt `rc=0` với mã miễn `D2` mà không kích hoạt `D2b`.

---

## 3. Bảng khác biệt r3 so với r4

Đã so trực tiếp bằng `git diff --no-index` trên đặc tả (`wp2246-r3.md` vs `wp2246-r4.md`), bản vá (`noi-dung-r3.patch` vs `noi-dung-r4.patch`) và toàn bộ thư mục `ops/specs/wp2246/r3/` vs `r4/`.

| # | Vị trí / Tệp | Khác biệt r3 → r4 | Có khai ở `thay_doi_so_voi_r3`? | Nhận xét |
|---|---|---|---|---|
| 1 | `wp2246-r4.md` L5, L12, L20 | `# wp2246 r3` → `r4`, `revision: 3` → `4`, ghi chú YAML `Review đặc tả r3` → `r3, r4` | Có | Khớp |
| 2 | `wp2246-r4.md` L25 | `continuation_base`: `b890a24b…` → `5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef` | Có (mục **Nền**) | Khớp |
| 3 | `wp2246-r4.md` L37 (`nguon_cap_viec`) | Thêm câu: `"Chủ kho nhắc lại cho PR #2254 ngày 01-01-2027."` | **Chưa nêu** ở 4 gạch `thay_doi_so_voi_r3` | Ghi chú ngữ cảnh nhắc lại lời miễn (ngoại tuyến không kiểm được PR #2254) |
| 4 | `wp2246-r4.md` L39–49 | Thêm mới mục `## thay_doi_so_voi_r3` (Nền + điều kiện cấp lease, Bản vá, A1, A8c, đếm revision `ADR-0069` Q2) | Có | Điều kiện cấp lease chưa chặt → **`F10` (P2)** |
| 5 | `wp2246-r4.md` L100 (`thay_doi_so_voi_wp2195_r3`) | `"So với nền, _phan_loai_giet, … không đổi một byte;"` → `"So với nền, bản vá không đổi một byte nào của _phan_loai_giet, …;"` | Chưa nêu riêng | Chỉnh diễn đạt chính xác vì `_legacy_main` đổi ở nền `5e472a8f`, bản vá không đổi byte nào của 4 hàm này |
| 6 | `wp2246-r4.md` L104 (`do_nen`) | Đổi nền đo sang `5e472a8f` và **xoá hẳn câu** `"Từ b890a24b tới origin/master 260a1aff lúc soạn, packet_loop.py, packet_loop_test.py và packet_loop_test_manh.py không đổi."` | Chỉ khai đổi nền; **không thay thế** phép bất biến 3 tệp tới `origin/master` | Góp phần trực tiếp vào **`F10` (P2)** |
| 7 | `wp2246-r4.md` L139, L206, L225, L227, L274 | Cập nhật đường dẫn `noi-dung-r3.patch` → `r4`, `r3/*` → `r4/*` | Có | Khớp |
| 8 | `wp2246-r4.md` L211 (A1) | Bỏ `; phụ: git patch-id --stable` và `. Patch-id cd6f96d1…`; đổi blob `676cdb35…` → `3407cbe02b41a0337756682dd8d98c431e7ba43e` | Có (mục **A1**) | Đủ chặt (xem Mục 4.3) |
| 9 | `wp2246-r4.md` L220 (A8c) | Thêm `; biên bản điền gate_output: not_measured để không kéo theo D2b` | Có (mục **A8c**) | Khớp mã `packet_loop.py` |
| 10 | `wp2246-r4.md` L230–245 | Bảng 14 SHA-256: đổi 4 băm (`noi-dung-r4.patch`, `r4/nghiem_thu.py`, `r4/pha_nghiem_thu.py`, `r4/ket-qua-linux.txt`); 10 tệp còn lại giữ nguyên băm | Có | Tự đo khớp 14/14 |
| 11 | `noi-dung-r3.patch` vs `noi-dung-r4.patch` | Header `index 6995acb..676cdb3` → `8bb1256..3407cbe`; đúng 1 giá trị băm `_legacy_main` trong `case_cham2181_khoa` (`6db3bd1d…` → `15e0f67b…`) ở dòng `-` và `+`. **0 dòng mã khác thay đổi.** | Có (mục **Bản vá**) | Khớp tuyệt đối; 0 trailing whitespace |
| 12 | `r3/` vs `r4/` (13 tệp) | Chỉ 3 tệp đổi: `nghiem_thu.py` (docstring `r3→r4`, hằng `BLOB`), `pha_nghiem_thu.py` (docstring `r3→r4`), `ket-qua-linux.txt` (số đo nền `5e472a8f`, bỏ `patch-id`, sửa dòng 5 bị cắt, `wp2246: 2 verdict`). 10 tệp còn lại (`tiem_nen.py`, `pha_thu.py`, `ke_thua/dem_lop.py` và 7 JSON) trùng từng byte. | Có | Khớp tuyệt đối |
| 13 | `wp2246-r4.md` L258 (`Việc của Executor`) | Vẫn ghi `"Đặc tả r1 do Codex review, r3 do Antigravity (họ gemini) review…"` (chưa thêm `, r4` như L20) | Không đổi | Chênh diễn đạt nhỏ (ghi chú vận hành, không chặn) |

*Lưu ý về diff `cay` vs `noi-dung-r4.patch`*: `git -C cay diff` chênh đúng 11 byte dấu cách ở 11 dòng ngữ cảnh trống (bản vá bỏ dấu cách theo F09 để sạch `git diff --check`), còn blob tạo ra sau khi áp lên `5e472a8f` trùng từng byte (`3407cbe02b41a0337756682dd8d98c431e7ba43e`).

---

## 4. Kiểm chứng các hạng mục kỹ thuật r4

1. **Băm `_legacy_main` và `cham2181_khoa`:** Tự phân tích AST `cay\.claude\dev\packet_loop_test.py` xác nhận cả **15/15** hàm/lớp trong `BAM` khớp SHA-256 tuyệt đối, trong đó `_legacy_main` = `15e0f67bba43e86d52ea232f22acca40577f63bd02463ceb776adde80fa6aeaf`. Cả 4 hàm nền (`_phan_loai_giet`, `cham_dot_bien`, `_legacy_main`, `_co_sap_do`) trùng từng byte giữa `5e472a8f` và `cay`. Chép sang `rv4` và sửa `_legacy_main` (bỏ `+ _controls2192(ten_mut, phai_chet)`): `cham2181_khoa` lập tức báo đỏ (`GIET`, `Chot2181: hàm khoá đã đổi; …`).
2. **Tương tác với `wp2192` (`b890a24b..5e472a8f`):**
   - `packet_loop.py` (`+37` dòng): `_dong_chu_kho` nhận thêm `list`/`tuple`, `_doc_mien_cong` kiểm mâu thuẫn lý do, `--chu-kho-comment` đổi sang `action="append"` ở `kiem-merge` và `kiem-dong-wp`.
   - `packet_loop_test.py` (`+275` dòng): `_legacy_main` thêm `+ _controls2192(ten_mut, phai_chet)`, cập nhật `mc_tac_gia_bo`, cập nhật băm `_legacy_main` trong `case_cham2181_khoa`, nối 9 ca `wp2192_*` và 8 đột biến `m2192_*` ở cuối tệp.
   - Kiểm chứng tương tác: (i) `_controls2192` trả `()` cho mọi đột biến không bắt đầu bằng `m2192_`, `_doi_chung_khac_ho` giữ nguyên 3 đối chứng cho mọi `gd2065_*`; (ii) chốt kẹp chỉ tác động tiền tố `sr1985_` và `gd2065_`; (iii) chạy trực tiếp `cay\.claude\dev\packet_loop.py kiem-dong-wp` với `sitecustomize.py` (`_GD_CON`) chứng minh dù `--chu-kho-comment` là `list`, cả `doc_tep` (`rc=12`, `dau=True`, `cmt.json: OSError: [Errno 5] gd`) lẫn `git_con` (`rc=12`, `dau=True`, `git check-ref-format trả mã -1`) vẫn kích hoạt đúng; (iv) 25/25 mỏ neo `BIEN` khớp đúng 1 chỗ, 30/30 `DICH` và 40/40 `CA` khớp, `.glob(` vẫn 5 dòng / 3 lời gọi AST (0 trên đường chấm), Ruff `--select F` vẫn 13/13 lỗi nền với hiệu đa tập rỗng hai chiều.
3. **A1 bỏ `patch-id` và A8c `gate_output: not_measured`:**
   - `r4/nghiem_thu.py blob` dựng cây độc lập từ `B` + `noi-dung-r4.patch` trong chỉ mục tạm rồi kiểm đồng thời `blob(H) == BLOB`, `blob(B+patch) == BLOB`, `tree(H) == tree(B+patch)`, đúng `1` tệp đổi ở `git diff --raw --no-renames --no-abbrev`, mode `100644 → 100644`, trạng thái `M`, đường dẫn `.claude/dev/packet_loop_test.py`. Phép này chặt hơn hẳn `patch-id` (vốn bỏ qua khoảng trắng và bị gãy ở dòng ngữ cảnh trống không có dấu cách sau F09). Quan hệ tổ tiên `B → H` do `kiem-merge` K0 cưỡng chế. Tự chạy `NT blob` (`rc=0`) và `pha_nghiem_thu.py blob_cach` (`rc=0`, NT trả `rc=1`) đều khớp.
   - Chạy trực tiếp `cay\.claude\dev\packet_loop.py kiem-dong-wp` xác nhận: với `mien_cong: <merge_commit> D2 — …`, `gate_output: not_measured` cho `rc=0` (`CÓ MIỄN: D2`, không chạy `D2b`), còn `gate_output: owner_waived` thiếu `gate_output_mien` cho `rc=12` (`THIẾU D2b thieu_nguon`).
4. **Bảng băm, `r4/ket-qua-linux.txt`, `r4/ke_thua/dem_lop.py` và cách đếm revision `ADR-0069` Q2:**
   - Khớp 14/14 SHA-256 trong bảng tệp; 2 OID `ADR-0053`/`ADR-0055` đạt đủ 3 phép kiểm trên `5e472a8f` (`at_L=0`, `at_L^1=128`, `in_first_parent_B=True`); `git diff --check HEAD~1..HEAD` trên `ws` trả `rc=0`.
   - `r4/ket-qua-linux.txt` khớp hoàn toàn số blob/tree/kết quả `blob_cach` và `dem_lop.py` tự đo (lưu ý `wp2246: 2 verdict` đã tính `dac_ta-2.json` nhưng bỏ qua đúng Q4 mục 1 vì `ket_luan == "approve"`).
   - `packet_loop.py kiem-verdict` xác nhận 9/9 tệp JSON hiện có (7 tệp kế thừa + `dac_ta-1.json` + `dac_ta-2.json`) đều `HỢP LỆ` (`rc=0`).
   - **Đếm revision theo `ADR-0069` Q2:** `r1` (`dac_ta-1.json`, `changes_requested`), `r2` (run Codex `230af04f` bị bộ lọc `cyber_policy` dừng sau 12 phút, `rc=1`, `ket_qua_trang_thai: "vang"`, không có verdict, chỉ tính là 1 lời gọi Codex), `r3` (`dac_ta-2.json`, `approve`), `r4` (`dac_ta-3.json`). Theo Q4 mục 1 và Q5 (*"Lượt là cặp (loai, luot) của bản ghi ở Q5"*), chỉ có 3 revision có bản ghi lượt review (`r1`, `r3`, `r4`), nên cách đếm r4 là revision thứ 3/3 đã qua review trong trần Q2 là hợp lý. **Hệ quả với verdict `changes_requested` lần này:** r4 đã dùng hết trần 3 revision của Q2; revision kế tiếp (`r5`) sẽ là revision thứ 4 đã qua review và phải đi theo `ADR-0069` Q3 (thu hẹp theo mục 1 hoặc tách packet theo mục 2).

---

## 5. Bảng đo tự thực hiện

**Danh tính & môi trường đo:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`; Windows, `C:\Python313\python.exe -W ignore`, `PYTHONPATH=GOC\cay\.claude\dev`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `TEMP/TMP=GOC\rv4`.

### 5.1. Phép đo `passed`

| # | Lệnh / Phép đo | rc | Bằng chứng dương tính (rút gọn) |
|---|---|---:|---|
| 1 | `git -C ws rev-parse HEAD 'HEAD^{tree}'`, `status --short`, `Get-FileHash` đặc tả + 14 tệp, `git -C cay rev-parse/status/diff --numstat/hash-object` | 0 | `ws` HEAD `7c92a2a1…`, tree `1d52bd21…`, sạch; spec sha256 `b8a47605…`; 14/14 tệp đính kèm khớp; `cay` HEAD `5e472a8f…`, `M packet_loop_test.py` (`+379/−12`), blob `3407cbe0…` |
| 2 | `git -C ws diff --no-index` (r3 vs r4 spec, patch, thư mục `r3/` vs `r4/`), `git -C ws diff --check HEAD~1..HEAD`, `git -C cay diff b890a24b..5e472a8f` | 0 | Patch chỉ đổi 1 băm `_legacy_main`; `r3/→r4/` chỉ đổi 3 tệp; `diff --check` sạch; 0 trailing whitespace trong `noi-dung-r4.patch` |
| 3 | Kiểm AST 15 hàm `case_cham2181_khoa`, 4 hàm bất biến `B→H`, `.glob(`, 25 mỏ neo `BIEN`, 30 `DICH`, 40 `CA`, `_doi_chung_khac_ho`, `_controls2192` | 0 | 15/15 băm `BAM` khớp (`_legacy_main=15e0f67b…`); 4/4 hàm bất biến `byte_eq=True`; `.glob(` 5 dòng / 3 AST; 25/25 mỏ neo khớp đúng 1 chỗ; 40/40 `CA`, 30/30 `DICH` khớp |
| 4 | Kiểm `ADR-0053`/`ADR-0055` OID trên `5e472a8f`, `lease_publish._tinh_lop_tu_write_set`, `r4/ke_thua/dem_lop.py`, `packet_loop.py kiem-verdict` trên 9 JSON | 0 | 2/2 OID đạt (`at_L=0, at_L^1=128, in_first_parent_B=True`); classifier=`sensitive`; `dem_lop.py` `rc=0` khớp bảng kế thừa; 9/9 JSON `HỢP LỆ` |
| 5 | A6 Ruff cục bộ (`python -m ruff check --no-cache --output-format concise --select F` trên `B` và `H`) | 0* | Ruff `0.15.15` trả `rc=1` với cùng 13 lỗi nền ở cả `B` và `H`, đa tập chuẩn hoá sau bỏ số dòng khớp tuyệt đối (delta rỗng) |
| 6 | `C:\Python313\python.exe -W ignore ws\ops\specs\wp2246\r4\nghiem_thu.py bien 2 25` (2m52s) | 0 | `ok   H03 n2_dong_nhat_bo_thu                             GIET` · `TONG: 1/1` |
| 7 | Chạy 10 ca `cham2181_*` (5), `trung2188_*` (2), `moc_*` (2), `gd2065_kep_canh` (1) qua `T.chay_suite(T.CANONICAL, …)` (4m39s) | 0 | `TONG: 10/10 SONG in 242.4s; bad=[]` |
| 8 | A1 `r4/nghiem_thu.py blob rv4\bare_a1 <H_test> 5e472a8f… noi-dung-r4.patch` (kho bare `alternates` tới `cay\.git\objects`) | 0 | `TONG: {'blob H': '3407cbe0…', 'blob B+bản vá': '3407cbe0…'} · cây H 6bdbfe04…, cây B+bản vá 6bdbfe04… · 1 tệp đổi · đạt` |
| 9 | 7 phép phá ngắn `r4/pha_nghiem_thu.py`: `blob_cach`, `neo_trung`, `dich_rong`, `dich_sai`, `thieu_dot_bien`, `thua_dot_bien`, `ca_trao` | 0 | **7/7 `bị bắt`** (`rc=0`, NT trả lỗi đúng chỗ; `blob_cach` ra `blob H 56015935…` / `cây H 0afef28d…` khớp `r4/ket-qua-linux.txt`) |
| 10 | Đột biến `_legacy_main` (bỏ `+ _controls2192(…)`) trên bản sao ở `rv4` rồi chạy `cham2181_khoa` | 0 | `cham2181_khoa` trả **`GIET`** (`Chot2181: hàm khoá đã đổi; …`) |
| 11 | Thử trực tiếp `cay\.claude\dev\packet_loop.py kiem-dong-wp` với A8c (`not_measured` vs `owner_waived`) và `_GD_CON` (`doc_tep`, `git_con`) | 0 | `not_measured + mien D2`: `rc=0` (`CÓ MIỄN: D2`); `owner_waived`: `rc=12` (`THIẾU D2b thieu_nguon`); `doc_tep`: `rc=12, dau=True, has_hq=True`; `git_con`: `rc=12, dau=True, has_hq=True` |
| 12 | Tái hiện phản chứng `F10` (Nhánh A: `packet_loop.py` đổi trên `origin/master`; Nhánh B: `C_fix` đè lên `5e472a8f` đổi `packet_loop_test.py` trước khi merge #2253) trong `rv4` | 0 | Nhánh A: `is-ancestor(B, origin/master)=0`, `is-ancestor(B, H)=0`, `merge-tree(origin/master, H)=0` (không xung đột!), `diff --quiet=1`; Nhánh B: `M^2 ≠ B`, `is-ancestor(B, origin/master)=0` (vẫn qua!), `merge-tree=1` (xung đột!), `diff --quiet=1` |
| 13 | `C:\Python313\python.exe -W ignore ws\.claude\dev\packet_loop.py kiem-verdict --truoc ws\ops\specs\wp2246\review\verdict_lop\dac_ta-2.json rv4\dac_ta-3.json` | 0 | `kiem-verdict HỢP LỆ: wp2246 dac_ta-3 ket_luan=changes_requested` |

*\*Phép so đa tập A6 đạt (`rc=0`); bản thân lệnh `ruff check` trả `rc=1` ở cả hai phía như đặc tả khai.*

### 5.2. Phép đo `failed` do giới hạn hộp cát Windows (ghi `KHÔNG ĐO ĐƯỢC`, không phải lỗi đặc tả/bản vá)

| # | Lệnh | rc | Đầu ra thực tế & giải thích |
|---|---|---:|---|
| 14 | `git push -q origin master` tới kho bare cục bộ trong `rv4` | 128 | `0 [main] sh (…) C:\Program Files\Git\usr\bin\sh.exe: *** fatal error - NtCreateDirectoryObject(\BaseNamedObjects\msys-2.0S5-…): 0xC0000022` → hộp cát chặn MSYS2 `sh.exe`, làm mọi phép đo dùng `git push` cục bộ (`sr1985_goi_d4`, `sr1985_n1_*`, hàng 7–14 của `gd2065_kep_mgm`) thành **`KHÔNG ĐO ĐƯỢC`** |
| 15 | `ops/lease_publish.py ai-dang-giu --root rv4\_tmp_lease_repro .claude/dev/packet_loop_test.py` | 12 | `CHAN [12]: KHÔNG_XÁC_ĐỊNH: git ls-remote --heads origin rc=128: … NtCreateDirectoryObject(…): 0xC0000022` → cùng giới hạn hộp cát MSYS2 (đồng thời minh hoạ trực tiếp vì sao điều kiện lease phải đòi `ai-dang-giu` trả `rc=0`, không thể đọc mơ hồ mọi kết quả không in tên người giữ) |

### 5.3. Phân tách `skipped` và `not_run`

- **`skipped`**: `0` (không có phép đo nào bị bỏ qua được tính đạt).
- **`not_run`**: liệt kê đầy đủ tại Mục 10.

---

## 6. Findings và ghi chú vận hành

### F10 — P2 — Lớp `lease-base-precondition` — Điều kiện cấp lease không chặn head PR #2253 tiến thêm commit và không chặn `origin/master` trôi lệch các tệp `.claude/dev/packet_loop*`

**Quét cả lớp trong `ops/specs/wp2246-r4.md` (3 vị trí cùng gốc):**

1. **`thay_doi_so_voi_r3` (dòng 43–44):**
   > `- **Nền.** continuation_base là 5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef, head của PR #2253. Nhánh mã của wp2246 rẽ từ đúng commit ấy. **Điều kiện cấp lease:** commit ấy đã là tổ tiên của origin/master, và ai-dang-giu trả không còn người giữ.`
   > `  Head của #2253 đổi trước khi merge thì r4 hết dùng, trả về người soạn.`
   - Phép kiểm `"commit ấy đã là tổ tiên của origin/master"` (`git merge-base --is-ancestor 5e472a8f origin/master`) **không phân biệt** trường hợp PR #2253 merge đúng `5e472a8f` với trường hợp PR #2253 được thêm một commit sửa lỗi `C_fix` đè lên `5e472a8f` rồi mới merge (`M^2 = C_fix`, `C_fix^1 = 5e472a8f`): `5e472a8f` vẫn là tổ tiên của `origin/master` và `ai-dang-giu` trả không còn người giữ sau khi `wp2192` nhả lease, trái chính câu kế tiếp của đặc tả.
   - Ngay cả khi PR #2253 merge nguyên vẹn `5e472a8f` (`M^2 = 5e472a8f`), điều kiện vẫn đạt nếu một PR khác đã sửa `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`, `.claude/dev/packet_loop_test_manh.py` hoặc `.claude/dev/launcher.py` trên `origin/master` (PR chỉ sửa `packet_loop.py` thậm chí không giữ lease của `packet_loop_test.py`; PR sửa `packet_loop_test.py` trước khi cấp lease cũng đã nhả lease hoặc đã ghép 3 chiều vào `M`).
   - Vế `"ai-dang-giu trả không còn người giữ"` không ghi rõ đòi `rc=0` trên đường dẫn `.claude/dev/packet_loop_test.py` sau khi fetch đủ nhánh (khác với `rc=12` `KHÔNG_XÁC_ĐỊNH`, cũng không in tên người giữ).
2. **`do_nen` (dòng 104):** r4 xoá câu kiểm bất biến từng có ở r3 (*"Từ `b890a24b` tới `origin/master` … `packet_loop.py`, `packet_loop_test.py` và `packet_loop_test_manh.py` không đổi"*) mà không chuyển kiểm tra này vào điều kiện cấp lease.
3. **`Việc của Executor` (dòng 257):** vẫn ghi *"Bản vá không áp được vì master đã đổi, hoặc một phép A không đạt: dừng và trả về người soạn"*, nhưng vì Executor rẽ nhánh từ `5e472a8f` cố định (không phải `origin/master`), `git apply` lên `5e472a8f` **luôn thành công** và A1–A6 chạy trên cây cũ `5e472a8f` nên không hề phát hiện `origin/master` đã đổi.

**Hậu quả cụ thể với `objective` và nghiệm thu:**

- **Nhánh A (lệch `packet_loop.py` trên `origin/master` — ảnh hưởng trực tiếp phép đo `objective`):** Nếu `C_fix` của PR #2253 (vốn đang sửa chính `_dong_chu_kho` / `_doc_mien_cong` mà `sr1985_n1_mien_*` và `doc_tep` của `gd2065_kep_mgm` đo) hoặc một PR khác trên `origin/master` sửa `.claude/dev/packet_loop.py`: điều kiện cấp lease vẫn đạt (`is-ancestor=0`, `ai-dang-giu=0`), Executor rẽ từ `5e472a8f` nên toàn bộ A1–A6 (`NT duong` 44 hàng, `NT bien` 25 biến thể, `NT dot_bien` 30 đột biến, `NT ca` 40 ca) đều chạy và xanh trên bản `packet_loop.py` cũ của `5e472a8f`; `kiem-merge` K0 chỉ kiểm `is-ancestor(B, H)` và `is-ancestor(B, origin/master)` nên vẫn xanh; `git merge-tree origin/master H` hợp sạch không xung đột (`rc=0`); CI Ubuntu `gate-packet-loop` chỉ chạy `packet_loop_test_manh.py` (không chạy `NT duong`/`NT bien`/`NT dot_bien`, còn `full_mutant_audit` đã được miễn theo A8b). Kết quả là `wp2246` có thể qua đủ cổng và land mà các phép đo A2–A4 chứng minh `objective` chưa từng chạy trên `packet_loop.py` thật của `origin/master`.
- **Nhánh B (lệch `packet_loop_test.py` trên `origin/master` — bế tắc xung đột / vỡ A1 sau khi đã cấp lease):** Nếu `C_fix` của PR #2253 hoặc PR khác trên `origin/master` sửa `packet_loop_test.py` (ví dụ `_legacy_main` hay `case_cham2181_khoa`): điều kiện cấp lease vẫn đạt, A1–A6 xanh cục bộ trên `5e472a8f`, rồi PR gặp xung đột merge (`merge-tree rc=1`) hoặc đỏ `cham2181_khoa` trên cây hợp của GitHub; mọi cách hoà `origin/master` vào `H` đều làm đổi blob/tree và vỡ A1.

**Tái hiện chạy được (đã chạy cục bộ trong `rv4`):**

- **Nhánh A (`_tmp_lease_wayA`):** Tạo nhánh `pr2253` tại `B`, merge vào `master`, thêm 1 commit trên `master` sửa `.claude/dev/packet_loop.py` (không đụng `packet_loop_test.py`), trỏ `refs/remotes/origin/master`, rẽ `wp2246` từ `B` sửa `.claude/dev/packet_loop_test.py` thành `H`:
  - `git merge-base --is-ancestor B refs/remotes/origin/master` → **`rc=0`** (đạt điều kiện lease);
  - `git merge-base --is-ancestor B H` → **`rc=0`** (đạt vế tổ tiên của K0);
  - `git merge-tree --write-tree refs/remotes/origin/master H` → **`rc=0`** (merge sạch, không xung đột);
  - `git diff --quiet B refs/remotes/origin/master -- .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py` → **`rc=1`** (phát hiện lệch).
- **Nhánh B (`_tmp_lease_repro`):** Tạo `B` (`b128780ff8`), thêm commit `C_fix` (`e20db0f909`) đè lên `B` sửa `packet_loop.py` và `packet_loop_test.py`, merge `C_fix` vào `origin/master` (`M^2 = e20db0f909 ≠ B`), rẽ `H` từ `B`:
  - `git merge-base --is-ancestor B refs/remotes/origin/master` → **`rc=0`** (điều kiện lease vẫn đạt dù head #2253 đã đổi!);
  - `git merge-tree --write-tree refs/remotes/origin/master H` → **`rc=1`** (xung đột merge);
  - `git diff --quiet B refs/remotes/origin/master -- .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py` → **`rc=1`** (phát hiện lệch).

**Hướng sửa theo lớp:** Siết `Điều kiện cấp lease` ở `thay_doi_so_voi_r3` (và đồng bộ câu ở `Việc của Executor`) thành bốn điều kiện đo được trên kho vừa fetch đủ ref:
1. Commit merge `M` của PR #2253 trên `rev-list --first-parent origin/master` có đúng `M^2 == 5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef` (chứng minh head #2253 không đổi trước khi merge);
2. `git diff --quiet 5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef origin/master -- .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py .claude/dev/packet_loop_test_manh.py .claude/dev/launcher.py` trả **`rc=0`** (không tệp liên đới nào trôi trên `origin/master` so với nền đã đo);
3. `python ops/lease_publish.py ai-dang-giu --root . .claude/dev/packet_loop_test.py` trên đủ nhánh đã đồng bộ trả **`rc=0`** (`NGƯỜI_GIỮ 0: không có`, bác `rc=11` và `rc=12`);
4. Nếu một trong ba điều kiện trên lệch (hoặc tới lúc Executor chạy `origin/master` đã đổi 4 tệp trên so với `5e472a8f`), dừng và trả về người soạn thay vì tin rằng `git apply` lên `5e472a8f` sẽ phát hiện.

### Ghi chú vận hành nhỏ (không chặn, không nâng thành finding)

- `ops/specs/wp2246-r4.md` dòng 258 (`Việc của Executor`) còn ghi *"Đặc tả r1 do Codex review, r3 do Antigravity (họ gemini) review…"* (chưa thêm `, r4` như dòng YAML 20); có thể đồng bộ cùng lượt sửa `F10`.
- Câu thêm ở `nguon_cap_viec` dòng 37 (*"Chủ kho nhắc lại cho PR #2254 ngày 01-01-2027"*) chưa được liệt kê trong 4 gạch của `thay_doi_so_voi_r3` và không đọc được trực tuyến trong phiên ngoại tuyến này.

---

## 7. Bảng lớp

Nguồn: `wp2246 / dac_ta-3`, đối tượng `b8a47605d957bccb70de5c0c2ea3ee760b51c0d21245d2a1bb6f8f676e98fe35`.
*(Tất cả 6 lớp từ lượt 1 đã `dong` ở lượt 2 `dac_ta-2.json`, không mở lại; lượt 3 phát sinh 1 lớp mới.)*

| `class_slug` | Finding mở | Mức cao nhất còn mở | Trạng thái | Ghi chú |
|---|---|---|---|---|
| `lease-base-precondition` | `["F10"]` | `P2` | `mo` | Điều kiện cấp lease cho nền PR chưa merge (`5e472a8f`) để lọt `C_fix` đè trên `5e472a8f` và trôi lệch `packet_loop*.py` trên `origin/master` |

---

## 8. Bảng hướng săn (8 hướng)

| # | Hướng săn | Cách thử / Phép kiểm | Kết quả |
|---|---|---|---|
| 1 | Đối chiếu toàn bộ khác biệt r3 vs r4 (lời khai vs thực tế) | `git diff --no-index` đặc tả, bản vá và 13 tệp `r3/` vs `r4/`; so `git -C cay diff` với `noi-dung-r4.patch` | Bản vá đổi đúng 1 băm `_legacy_main`; phát hiện 2 điểm không nêu ở 4 gạch (`nguon_cap_viec` PR #2254 và xoá câu bất biến 3 tệp ở `do_nen`) + chênh nhỏ dòng 258 |
| 2 | Băm `_legacy_main` và khả năng bắt sửa đổi của `cham2181_khoa` | Tự băm AST 15 hàm trong `BAM` trên `cay`; chép sang `rv4`, xoá `+ _controls2192(…)` trong `_legacy_main` rồi chạy `cham2181_khoa` | 15/15 khớp (`_legacy_main=15e0f67b…`); đột biến bị `cham2181_khoa` bắt đỏ (`GIET`) |
| 3 | Tương tác mã `wp2192` (`b890a24b..5e472a8f`) với chốt kẹp, ca canh, mỏ neo, đột biến | Đọc trọn diff `packet_loop.py` (+37) và `packet_loop_test.py` (+275); kiểm 25 mỏ neo `BIEN`, 30 `DICH`, 40 `CA`, `_doi_chung_khac_ho`, `_controls2192`, `.glob(`, Ruff; chạy `kiem-dong-wp` với `_GD_CON` (`doc_tep`, `git_con`) | 0 hỏng tương tác; `doc_tep` và `git_con` vẫn qua `--chu-kho-comment` dạng `list` (`rc=12`, `dau=True`, `has_hq=True`) |
| 4 | Độ chặt của A1 sau khi bỏ `patch-id` | Đọc `r4/nghiem_thu.py blob`; dựng kho bare ở `rv4` chạy `NT blob` và `pha_nghiem_thu.py blob_cach` | Đủ chặt: kiểm blob, full tree, 1 tệp đổi, mode `100644`; `blob_cach` bị bắt (`rc=0`, NT trả `1`) |
| 5 | Độ chặt điều kiện cấp lease ở `thay_doi_so_voi_r3` | Thử 2 kịch bản phản chứng bằng Git thật trong `rv4` (Nhánh A: `origin/master` sửa `packet_loop.py`; Nhánh B: PR #2253 thêm `C_fix` đè lên `5e472a8f` trước khi merge) và đối chiếu K0 + `ci.yml` + dòng 257 | **Phát hiện `F10` (P2)**: cả hai nhánh đều vượt `is-ancestor` (`rc=0`); Nhánh A merge sạch (`rc=0`) bỏ sót A2–A4 trên `packet_loop.py` thật; Nhánh B gây xung đột (`rc=1`) vỡ A1 |
| 6 | Hành vi A8c (`gate_output: not_measured`) với `D2` và `D2b` | Chạy trực tiếp `cay\.claude\dev\packet_loop.py kiem-dong-wp` trên kho tạm ở `rv4` với `not_measured` vs `owner_waived` và `mien_cong D2` | Khớp: `not_measured` trả `rc=0` (`CÓ MIỄN: D2`, không kéo `D2b`); `owner_waived` thiếu nguồn trả `rc=12` (`THIẾU D2b`) |
| 7 | Thực thi Windows (A3 mẫu, 10 ca lõi, 7 phép phá ngắn `pha_nghiem_thu.py`, dò `git push`) | Chạy tuần tự từng lệnh một với `C:\Python313\python.exe -W ignore` và biến môi trường quy định | `bien 2 25` `rc=0` (1/1 `H03 GIET`); 10/10 ca `SONG`; 7/7 phép phá ngắn `bị bắt`; `git push` bị hộp cát chặn (`0xC0000022`) |
| 8 | Bảng băm 14 tệp, `ket-qua-linux.txt`, `dem_lop.py`, 9 JSON kế thừa và cách đếm `ADR-0069` Q2 | Tự tính SHA-256 14 tệp, kiểm 2 OID ADR, chạy `dem_lop.py` và `kiem-verdict` trên 9 JSON, đối chiếu run `230af04f` của r2 với Q2/Q4/Q5 | Khớp 14/14 băm, 9/9 JSON `HỢP LỆ`, `dem_lop.py` `rc=0`; r4 là revision thứ 3/3 đã qua review đúng Q2 |

---

## 9. Chốt phân loại Windows theo đúng thứ tự `ADR-0060` M3 (cho PR mã tương lai)

Xét theo đúng trình tự M3 của `ADR-0060` trên phạm vi PR mã của `wp2246` (`.claude/dev/packet_loop_test.py`):

1. **Bước 1 (`archive` theo M8):** Không khớp — PR sửa mã kiểm thử Python trong `.claude/dev/`, không phải làn lưu trữ tài liệu.
2. **Bước 2 (`required`):** **KHỚP — DỪNG TẠI ĐÂY.** Diff chạm `.claude/dev/**` (`.claude/dev/packet_loop_test.py`), có các thao tác `subprocess`, `encoding=`, `pathlib` trong tệp `*.py`, và đặc tả khai `windows: required`.
3. **Bước 3–4 (`not_required` / `unknown`):** Không xét tiếp vì đã chốt ở Bước 2.

- **Kết luận phân loại M3:** **`windows: required`**.
- **Đối chiếu lời miễn của chủ kho (`issuecomment-8272843837`):** Đặc tả giữ nguyên `windows: required` trong frontmatter (không tự hạ mức M3), ghi đúng ba nghĩa vụ được chủ kho miễn ở A8a–A8c (CI Windows / K6 neo H, `full_mutant_audit` / K7 neo H, CI hậu merge / D2 neo `merge_commit` với `gate_output: not_measured`) và giữ nguyên câu **"Lời miễn không phủ ca đỏ"**.

---

## 10. Phần chưa đo được

- **`KHÔNG ĐO ĐƯỢC` (giới hạn hộp cát Windows & ngoại tuyến):**
  - Mọi phép đo đòi `git push` cục bộ (`sr1985_goi_d4`, 27 ca `sr1985_n1_*`, hàng 7–14 của `gd2065_kep_mgm`, các mảnh `NT duong`/`NT bien`/`NT dot_bien` chạm `n1_*`) và `ai-dang-giu` gọi `git ls-remote`: hộp cát chặn MSYS2 `sh.exe` (`NtCreateDirectoryObject: 0xC0000022`, `rc=128`).
  - Trạng thái trực tuyến của `origin/master`, PR #2253, PR #2254, danh sách lease trên mọi nhánh từ xa và nội dung trực tuyến của `issuecomment-8272843837` / `issuecomment-8273369841` (không gọi mạng theo lệnh).
- **`not_run` (không tính là `passed`):**
  - 24 biến thể còn lại của A3 (`NT bien`), toàn bộ 44 hàng A2 (`NT duong`), toàn bộ 30 đột biến A4 (`NT dot_bien`), 30 ca còn lại của A5 (`NT ca`), 2 phép phá dài của `r4/pha_nghiem_thu.py` (`thieu_m2`, `m2_khong_hong`) và 80 phép `r4/pha_thu.py` trên Windows.
  - Ruff đúng phiên bản CI `0.17.8` (cục bộ đo bằng `ruff 0.15.15`, ra cùng 13/13 lỗi nền và hiệu rỗng).
  - CI Ubuntu trên PR thật (A7), CI Windows, `full_mutant_audit`, `tl.py --selftest`, và CI hậu merge.

`ws` và `cay` được giữ nguyên chỉ đọc, không sửa/commit/push, không gọi mạng hay dừng tiến trình ngoài phạm vi.

KET_LUAN: changes_requested
