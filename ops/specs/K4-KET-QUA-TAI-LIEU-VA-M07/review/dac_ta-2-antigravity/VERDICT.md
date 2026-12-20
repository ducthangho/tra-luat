VERDICT: request_changes

# Review đặc tả lượt 2 — `K4-KET-QUA-TAI-LIEU-VA-M07` r2 (Issue #1806)

## Định danh, preflight & môi trường đo
- **Đặc tả review (`SPEC.md`):** revision `2`, `sha256`: `cf294396baa495c16c4f4314e0a1a802250b8451a19f9227a05afe8772b5d6c4` (tự kiểm bằng `sha256sum`, khớp nguyên văn định danh giao việc). Revision 1 (`SPEC_R1.md`): `f8c2380e7ab5ed6032d0e49d0d08a730a15a557efbb6b5ec19fc39d6fb932b9a`.
- **Thư mục bằng chứng (`bang-chung/`):** tự kiểm `sha256sum` cả bốn tệp khớp nguyên văn §8.1:
  - `ca_nhap.py`: `9a4871e20340845ffac04f6b88fc0c9ba0665f69577a0c360fba098a5ba41219`
  - `muc_nhap.md`: `f5fa9b381bf81a754809db66a9373ca26e19c9cbee16b5a848948ecc6ec062ca`
  - `kiem_tai_lieu.py`: `ee27d746d151f210c5adda3c20ce91ec581e555539db5df24aa803d7194112dd`
  - `dot_bien_tai_lieu.py`: `3e5dbd3a0e707d023dad65d3c4dc9de5686ea10e124d0ef8ad3205d08fb15dc9`
- **Kho nền (`cay-kho/`):** chỉ đọc, `HEAD` `deda408bd3a2056063ca2eacb62d7a9d11852971` (merge PR #1805 của packet #1695), tree `b3a0343fb3f65fcf9459c148ef1145946faf55ae`; `git status --porcelain --ignored` sạch trước và sau toàn bộ phép đo; không sửa `cay-kho/` hay `SPEC.md`, không gọi dịch vụ mạng; mọi thử nghiệm áp bản nháp và đột biến chạy trên bản clone tạm trong `out/` và đã dọn sạch trước khi chốt verdict.
- **Lượt review:** đặc tả, lượt `2` (đối chiếu đủ `S01`–`S08` của `dac_ta-1.json` / `VERDICT_DAC_TA_1.md`, giữ nguyên toàn bộ `class_slug` lượt 1).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc).
- **Thời điểm & môi trường đo:** `2026-12-20T06:29:26Z`, `Linux 6.18.44-fc-v3140 x86_64`, `uid=0`, `Python 3.13.18` (`PYTHONDONTWRITEBYTECODE=1 python3 -B`), `ruff 0.16.9`.
- **Phân loại Windows (`ADR-0060` M3, theo đúng thứ tự, dừng ở bước đầu tiên khớp):**
  1. Bước 1 (PR làn lưu trữ M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): không khớp (`write_set` chạm `.claude/dev/launcher_test.py`, `docs/GOI_AGENT_DA_NEN.md`, `.claude/skills/cross-review/SKILL.md`).
  2. Bước 2 (`required` khi diff chạm `.claude/dev/**`, hoặc đặc tả khai `windows: required`): khớp cả hai (`.claude/dev/launcher_test.py` và `SPEC.md:7` `windows: required`; tự đo máy kiểm `packet_loop._phan_loai_windows(...) == "required"` trên commit bản nháp tạm trong `out/`).
  ⇒ **Chốt: `windows: required`** (dừng ở bước 2). `full_mutant_audit` (`ADR-0060` M9): **bắt buộc** (`packet_loop._cham_m9(...) == True`).
- **Kết luận tổng hợp:** **`request_changes`** — đã đóng sạch **6/8** finding lượt 1 (`S01`, `S02`, `S03`, `S06`, `S07`, `S08`) và đóng hoàn toàn **2/4** lớp (`tuong-thich-windows-ca-va-dot-bien-launcher`, `sai-so-lieu-tham-chieu-va-phan-loai-nen`; tỷ lệ hội tụ `|F|/|U| = 2/4 = 50%`). Còn **2 finding mở**: **1 P2** (`S04` — **`VÁ HỜ`**, chặn `approve`) thuộc lớp `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`, và **1 P3** (`S05` — **`VÁ SINH LỖI MỚI`**, hạ từ P1 xuống P3) thuộc lớp `sai-luat-luat-dung-va-ma-e`.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`S01`–`S08`)

| ID lượt 1 | Mức lượt 1 | `class_slug` (giữ lượt 1) | Nhãn | Bằng chứng tự đo trên r2 (`cf294396…`) và `bang-chung/` |
|---|---:|---|---|---|
| `S01` | P1 | `tuong-thich-windows-ca-va-dot-bien-launcher` | **`ĐÃ VÁ THẬT`** | `SPEC.md` bỏ hoàn toàn cụm *"thẻ `posix` trên ca"* ở §7.1, A4, §14; `ca_nhap.py` chạy được cả hai nền (khi `not m._CO_DIR_FD` khẳng định `g is None` và `KeyboardInterrupt` thoát ra nguyên vẹn ⇒ `qua`, 0 ca `BO QUA`, khớp K6); chỉ 4 mục `DOT_BIEN` mang phần tử thứ tư `("posix", "khong dir_fd thi dfd_kq luon None (#1806)")`. Tự đo trên bản sao trong `out/` với mô phỏng Windows (`LA_WINDOWS=True`, `m._CO_DIR_FD=False`): `cham_mot_ca(r1806_dong_fd_khi_doc_kq_nem)` ⇒ `('qua', 'r1806_dong_fd_khi_doc_kq_nem')`; `chay_dot_bien()` trên 4 đột biến `r1806_*` có thẻ `posix` ⇒ `hong=0, khong_do=4` (cả bốn báo `KHONG DO DUOC` có lý do); gỡ thẻ `posix` của `r1806_bo_try_finally_doc_kq` ⇒ `SAI giet 0/1` (`hong=1, khong_do=0`); `_dot_bien_du_san(905, 19) == True`. Quét lại cả lớp trên toàn đặc tả và `ca_nhap.py`: sạch. |
| `S02` | P1 | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`ĐÃ VÁ THẬT`** | `ca_nhap.py` đọc `getattr(g, "da_dong", False) is True`, giữ tham chiếu mạnh tới `_FdGhim` qua `ghim.append(dfd)`, gọi `os.fstat(dfd)` ngay lúc vào `gia` (bắt đóng trước khi đọc), chạy đủ cả hai nhánh `for nem in (False, True)` (bắt `except BaseException:` và đường thường `kq[0] == 0`), và trong `finally:` khôi phục `m._doc_ket_qua`, đóng mọi `g` sót, trả `gc` về trạng thái trước ca. Tự đo trên bản sao trong `out/`: A1 `--lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 3` ⇒ `3/3 qua` (`rc=0`); `chay_dot_bien()` thật trên 4 đột biến `r1806_*` ⇒ **4/4 `OK giet 1/1`** bằng `TinHieuChotCa` (`0 loi`), `hong=0, khong_do=0`; A3 (`r1806_bo_dong_trong_finally`, `--lan 10`) ⇒ **`0/10 qua, 10 hong`** (`TinHieuChotCa`); trạng thái `gc` khôi phục đúng cả `True→True` sau khi ca đỏ lẫn `False→False`; phản chứng bổ sung giết `5/6` (`adv_raw_os_close`, `adv_except_Exception_plus_close`, `adv_swallow_KI_in_try`, `adv_close_before_doc_os_close`, `adv_no_doc_call` đều `OK giet 1/1`; ghi nhận quan sát biên duy nhất `adv_except_KI_plus_close` sống do ca chỉ tiêm `KeyboardInterrupt`, xem mục *Đã kiểm và sạch*); meta-test `r1122_khong_assert_tran_trong_ca` và `r1122_con_python_giai_ma_utf8` `1/1 qua`; Ruff F `launcher_test.py` giữ `5→5`. |
| `S03` | P1 | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`ĐÃ VÁ THẬT`** | S2 (`SPEC.md:142`) thêm `--path docs/GOI_AGENT_DA_NEN.md`, đòi cả `rc 0` lẫn dòng bằng chứng dương `doctrine-scan: sạch — đã quét 13 tệp, 0 chỗ chép doctrine`; §6 (`SPEC.md:102–105`) và §14 (`SPEC.md:226–227`) khai đúng giới hạn của `doctrine-scan` (chỉ n-gram nguyên văn `docs/PROTOCOL_DA_PHIEN.md` ≥10/15 từ và `FORBIDDEN_DOCTRINE_PHRASES`, không đọc `docs/adr/`, nợ `INV-20-CHI-DO-CHEP-NGUYEN-VAN`). Tự đo trên bản sao trong `out/`: nền và bản nháp đều `rc=0`, `13 tệp, 0 chỗ chép`; đột biến chép câu 14 từ nguyên văn ngoài khối mã của `docs/PROTOCOL_DA_PHIEN.md` vào `docs/GOI_AGENT_DA_NEN.md` ⇒ `rc=6` (`[chep-protocol]`), vào `.claude/skills/cross-review/SKILL.md` ⇒ `rc=6` (`[chep-protocol]`). |
| `S04` | P2 | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`VÁ HỜ`** | r2 bổ sung ghi chú vế không áp dụng L6(d)/(e) (`SPEC.md:145–146`) và cung cấp `bang-chung/kiem_tai_lieu.py` + `dot_bien_tai_lieu.py` (`13/13` đúng màu khi tự dựng lại đoạn `SKILL.md` bị thiếu). Tuy nhiên phép đo phản chứng độc lập trên `kiem_tai_lieu.py` và `dot_bien_tai_lieu.py` chứng minh còn bốn khiếm khuyết thực thuộc cùng lớp: **(1) D1 vẫn khớp tiền tố trần cho cả 5 trạng thái (`- \`vang\`:`…) và bỏ trống toàn bộ hợp đồng xác minh `--offline-ket-qua` + thay lồng + thời điểm + `log_bam_cay_da_chet`** (`FN1`, `FN2`, `FN3` đảo nghĩa sạch vẫn đạt `rc=0`, `D1 DAT, D2 DAT, S1 DAT`); **(2) D2 vẫn báo đỏ oan trên 4 câu đúng tiếng Việt tự nhiên** vì 4/5 regex không xét cực tính và mẫu 1 đặt `(?<!không )` sai vị trí (`FP1`–`FP4` đều làm `D2 DO`, `rc=1`, trong khi `FN4` thêm `--ket-qua-file` + đổi mã thoát thành 1 lại lọt `rc=0`); **(3) `muc()` không bỏ qua khối rào ` ``` `** (chú thích `# ví dụ` trong khối mã cắt cụt mục làm `D1 DO`, `FP5`), đồng thời §7.2 hứa *"câu chữ có thể khác bản nháp"* mâu thuẫn với khớp chuỗi cứng từng chữ của D1 (bỏ một chữ `"này"` ở `FP6` ⇒ `D1 DO`, `rc=1`); **(4) S1 thiếu vế cực tính** (`FN5` đảo bằng `KHÔNG` vẫn `S1 DAT`, `rc=0`) và **`bang-chung/` thiếu tệp bản nháp đoạn `cross-review/SKILL.md`** mà `dot_bien_tai_lieu.py:39–40` neo cứng (`"bản ghi\n\`verdict_lop.v1\`"`, `"argv.\n\nĐể cổng merge"`), khiến phép đo §8.2 không tự tái lập được từ `bang-chung/`. Giữ **`S04` (P2)**. |
| `S05` | P1 | `sai-luat-luat-dung-va-ma-e` | **`VÁ SINH LỖI MỚI`** | Ba lỗi P1 của lượt 1 đã đóng sạch: §10 tách rõ `ADR-0069` Q3 (tự quyết thu hẹp/tách, không `nang_tran`, không hỏi chủ kho, ghi sổ `uy_quyen_quyet_dinh.v1`) khỏi E2 (`không gồm trần của Q2`), bổ sung đúng bộ thông tin bắt buộc mang theo của E1, E2, E3 theo bảng `ADR-0067`, và gắn `(E2)` vào cả §11 (`SPEC.md:197`) lẫn §13 (`SPEC.md:220`). Tuy nhiên bản viết lại §10 sinh hai lỗi nhỏ mức **P3** cùng lớp: **(1)** dòng 186 chép trực tiếp ngưỡng *"lần ba"* và *"lần năm"* của `ADR-0069` Q4 vào `luat_dung` (r1 vốn ghi *"Dẫn theo tên, không chép ngưỡng"*), trái `soan-spec` L7 (*"dẫn bằng tên mục hay ADR, không chép lại"*) và `ADR-0069` Q2 (*"con số trần và ngưỡng lớp lặp chỉ ở tệp này"*); **(2)** dòng 189 mở rộng quá mức M3(c) từ *"ca đỏ thuộc tệp trong write set"* thành *"ca đỏ trên Windows"* dưới E2 (trong khi ca đỏ nền sẵn ngoài write set qua theo `ADR-0060` M3(b), không phải E2). Mang sang **`S05` ở mức P3**. |
| `S06` | P2 | `sai-luat-luat-dung-va-ma-e` | **`ĐÃ VÁ THẬT`** | §12 tách rõ cột số lần ở #1695 và số kế thừa theo `ADR-0069` Q3 (cả 5 lớp có ≥2 lần khác `approve` ở #1695 kế thừa đúng `2`), cập nhật 3 lớp xuất hiện ở `dac_ta-1` thành lần 3 kèm ID comment sổ `xet_lai_cach_lam` (`-7881326624`, `-7881326718`, `-7881326831`) và ghi rõ lần 4 ⇒ sổ mới, lần 5 ⇒ dừng cứng/tách (`ADR-0069` Q4 mục 2–3); lớp `sai-luat-luat-dung-va-ma-e` (`1` lần ở #1695) không kế thừa Q3 và ghi lần 1 ở `dac_ta-1`; hai lớp `1` lần đã đóng còn lại (`ro-ri-fd-ghim-ket-qua-khi-ngoai-le` đóng ở mã-3, `k4-k5-va-mien-cong-che-nhau` đóng ở đặc tả-2) gom đồng nhất vào ghi chú tham chiếu L4. Tự kiểm khớp từng byte giữa 8 tệp `verdict_lop_1695/*.json` và tag `luu-tru/wp1695-r4-lease-hoso` (`0` diff) cùng `dac_ta-1.json`. |
| `S07` | P2 | `sai-so-lieu-tham-chieu-va-phan-loai-nen` | **`ĐÃ VÁ THẬT`** | §3.3 viết lại trực tiếp từ mã `deda408`, kèm trích `tệp:dòng` khớp mã thật (`launcher.py:2880`, `2881–2882`, `1257–1291`, `3141–3145` [khối `try` mở ở `3140`, `ban_ghi.update` ở `3144`], `619–646`, `3214–3219`; `packet_loop.py:3926–3968`): đủ vế thay mọi vị trí kể cả lồng, không chỗ giữ ⇒ không có khoá `ket_qua_*`, điền 4 khoá sau `_cap_id` trước kiểm prompt và thay chỗ giữ (lỗi chốt/probe trước `_cap_id` không có), đủ 5 giá trị trạng thái, `_cho_cay_chet_truoc_bam` đợi có hạn và vẫn đọc tệp sau phép đợi (`log_bam_cay_da_chet = False` khi hết hạn/ngắt/nền không dò), `ma_thoat` không đổi, và đủ hợp đồng `kiem-merge` (`--offline-stdout`, `--offline-ket-qua` hoặc cả hai `and`; `ket_qua_trang_thai == "co"`, `ket_qua_sha256`, `verdict_lop.v1`, `packet_id`, `doi_tuong == head`, `ket_luan == "approve"`, P3 đổ vào K5). |
| `S08` | P3 | `sai-so-lieu-tham-chieu-va-phan-loai-nen` | **`ĐÃ VÁ THẬT`** | Tự đo trên `deda408` xác nhận cả bốn vế của S08 đã sửa sạch: (1) trích dẫn `.claude/skills/cross-review/SKILL.md` sửa thành `122–127` ở §3.2 và §7.3 (dòng 121 rỗng, đoạn đúng ở `122–127`); (2) §4 giải thích `review_class: sensitive` theo đúng nhánh mặc định fail-closed của `ops/lease_publish.py:_tinh_lop_tu_write_set` (`59–67`, `394–395`) và tách Windows M3 bước 2 + M9; (3) G1 bổ sung `python scripts/tl.py doc-claims-check --strict --json` (`ok: true`, `flags: []`; tự đo nền & bản nháp đều `rc=0`, `files_scanned=136`, `flags=[]`); (4) §8.2 bổ sung đủ số đo nền (A1 `rc=2`, D1/D2/S1 đỏ, S2 `13 tệp` `rc=0`, Ruff F `5→5`, `numstat` bản nháp `+46/+34/+5 = +85` — lưu ý đối chiếu thêm: khi thêm 4 mục `DOT_BIEN` vào `launcher_test.py` thì diff là `+63/+34/+5 = +102`, vẫn rất xa dưới trần 450 `ADR-0053`). |

---

## Bảng lớp (`ADR-0068` · `ADR-0069`)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | — | 0 | `dong` |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | P2 | 1 (`S04`) | `mo` |
| `sai-luat-luat-dung-va-ma-e` | P3 | 1 (`S05`) | `mo` |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | — | 0 | `dong` |

*(Ghi chú bộ đếm `ADR-0069` Q4 cho lượt này vì `ket_luan = changes_requested`:*
- *`tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`: 2 kế thừa từ #1695 + `dac_ta-1` + `dac_ta-2` = **lần xuất hiện thứ 4** ⇒ bắt buộc có một mục sổ `xet_lai_cach_lam` MỚI neo lượt `dac_ta-2` theo `ADR-0069` Q4 mục 2 & Q6 trước khi sang r3; lần xuất hiện thứ 5 sẽ là dừng cứng, tách theo Q3.*
- *`sai-luat-luat-dung-va-ma-e`: không kế thừa Q3 (1 lần ở #1695) + `dac_ta-1` + `dac_ta-2` = **lần xuất hiện thứ 2** ⇒ chưa cần mục sổ `xet_lai_cach_lam`.*
- *Hai lớp `tuong-thich-windows-ca-va-dot-bien-launcher` và `sai-so-lieu-tham-chieu-va-phan-loai-nen`: đã **`dong`**, không tăng bộ đếm ở lượt này.*
- *Tỷ lệ hội tụ `|F|/|U|` của chuyển tiếp `dac_ta-1 → dac_ta-2` (protocol §12, `ADR-0069` Q4 mục 4): `2/4 = 50%` — đạt ngưỡng `≥ 50%`.)*

---

## Chi tiết finding còn mở

### `S04` · P2 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` *(mang sang từ lượt 1 — `VÁ HỜ`)*
- **Chỗ trong đặc tả:** §7 mục 2–3 (`SPEC.md:122–131`), §8 D1/D2/S1 (`SPEC.md:139–141`), §8.1 (`SPEC.md:148–153`), §8.2 (`SPEC.md:166–170`), và các tệp bằng chứng đi kèm `bang-chung/kiem_tai_lieu.py`, `bang-chung/dot_bien_tai_lieu.py`.
- **Cơ chế (đã quét đủ các thước đo và đột biến của cả hai mục tiêu tài liệu theo L6 (a)–(e) của `soan-spec`):**
  1. **D1 vẫn khớp tiền tố trần cho 5 giá trị `ket_qua_trang_thai` (vi phạm L6(b)) và bỏ trống hợp đồng xác minh `--offline-ket-qua` cùng ba vế khác của §3.3:**
     - Trong `bang-chung/kiem_tai_lieu.py:33`, năm mục trạng thái chỉ kiểm tiền tố trần `"- \`khong_chay\`:"`, `"- \`co\`:"`, `"- \`vang\`:"`, `"- \`khong_hop_le\`:"`, `"- \`khong_doc_duoc\`:"` — đúng hình dạng *"rút mẫu xuống phần đầu … một hậu tố sai vẫn khớp (tiêu chí xanh giả)"* mà `soan-spec` L6(b) cảnh báo. Đảo ngược định nghĩa của cả năm trạng thái (thậm chí xoá trống phần mô tả sau dấu `:`) vẫn qua D1 và D2 (`FN1`).
     - Toàn bộ đoạn cuối của `muc_nhap.md:30–33` (khớp §3.3 gạch đầu dòng 5: với `--offline-ket-qua`, cổng đòi `ket_qua_trang_thai` là `co`, `ket_qua_sha256` khớp băm tệp, bản ghi `verdict_lop.v1` đúng packet và head, `ket_luan` `approve`, mọi P3 mở chuyển sang mốc P3/K5) hoàn toàn không có vế nào trong D1 hay D2; đảo ngược sạch đoạn ấy thành *"chấp nhận cả `changes_requested`, bỏ qua `ket_qua_sha256` và bỏ qua mọi P3"* vẫn qua D1 và D2 (`FN2`). Tương tự, đảo ba vế thay lồng (`--out={KET_QUA_FILE}`), thời điểm điền bốn khoá (`trước lúc kiểm prompt`), và `log_bam_cay_da_chet` ghi `false` cũng lọt qua 100% (`FN3`).
  2. **D2 vẫn báo đỏ oan trên các câu đúng tiếng Việt tự nhiên (4/5 regex không xét cực tính, mẫu 1 đặt lookbehind sai vị trí) đồng thời lọt câu sai:**
     - `SPEC.md` §0 khai S04 đã sửa bằng *"D2 thành vế âm đi cặp vế dương của D1, có xét cực tính"*. Nhưng trong `bang-chung/kiem_tai_lieu.py:42–43`:
       ```python
       D2 = [r"(?<!không )người gọi (tự )?chọn (vị trí|đường dẫn)", r"đọc trước `_cho_cay_chet_truoc_bam`",
             r"`ma_thoat` (của lượt )?(bị )?đổi theo", r"đường dẫn tương đối", r"đọc (hai|nhiều) lần"]
       ```
     - Bốn mẫu sau **không có bất kỳ xét cực tính nào**; mẫu đầu chỉ có `(?<!không )` đứng sát trước `người gọi`, trong khi cấu trúc phủ định tiếng Việt đặt động từ giữa `không` và `người gọi` (*"không cho người gọi chọn vị trí"*). Kết quả là cả bốn câu đúng hợp đồng (`FP1`–`FP4` bên dưới) đều làm **D2 ĐỎ (`rc=1`)**, trong khi câu sai *"Người gọi có thể đặt đường dẫn khác qua cờ `--ket-qua-file`, và khi tệp vắng mã thoát đổi thành 1."* lại **lọt `rc=0`** (`FN4`).
  3. **Lỗi cắt mục sớm trong `muc()` với khối mã ` ``` ` và mâu thuẫn giữa lời hứa §7.2/§7.3 với phép khớp cứng của `kiem_tai_lieu.py`:**
     - `kiem_tai_lieu.py:22` (`muc()`) và dòng `53` (`truoc`) quét `re.match(r"#{1,3} ", dong[k])` mà **không bỏ qua khối rào ` ``` `** (dù `doan()` ở dòng 9–10 ngay phía trên có biến `trong_rao`). Đặt một dòng chú thích shell hoàn toàn hợp lệ `# ví dụ gọi cổng merge` trong khối ```` ```bash ```` của mục mới sẽ cắt cụt mục tại dòng chú thích đó và làm **D1 ĐỎ oan (`FP5`, `rc=1`)**.
     - §7.2 (`SPEC.md:125`) viết *"Đạt khi D1, D2 đạt; câu chữ có thể khác bản nháp miễn giữ 14 lời khẳng định của D1"*, nhưng `kiem_tai_lieu.py:29–40` khớp nguyên chuỗi văn xuôi trích từ `muc_nhap.md` (gồm cả từ đệm như `"này"`, `"ấy"`): bỏ đúng một chữ `"này"` (`"Launcher tự cấp đường dẫn; người gọi không chọn vị trí"`) vẫn làm **D1 ĐỎ (`FP6`, `rc=1`)**. Tương tự §7.3 viết `kiem-merge --offline-run-json … --offline-ket-qua …` nhưng `kiem_tai_lieu.py:44` khoá cứng chuỗi nguyên văn ``"`run.json` và tệp ấy cho `kiem-merge --offline-run-json <run.json> --offline-ket-qua <ket-qua.json>`"``.
  4. **S1 thiếu vế cực tính (L6(a)/(b)) và `bang-chung/` thiếu tệp bản nháp đoạn `cross-review/SKILL.md` khiến `dot_bien_tai_lieu.py` không tái lập được từ `bang-chung/`:**
     - S1 chỉ kiểm sự hiện diện của 3 chuỗi con; thêm `"KHÔNG ghi … và KHÔNG đưa …; bỏ qua mục …"` vẫn qua **`S1 DAT` (`rc=0`, `FN5`)**.
     - `bang-chung/dot_bien_tai_lieu.py:39–40` có `assert s2 != s` phụ thuộc cứng vào hai chuỗi `"bản ghi\n\`verdict_lop.v1\`"` và `"argv.\n\nĐể cổng merge"` trong `.claude/skills/cross-review/SKILL.md`, nhưng `bang-chung/` và §8.1 chỉ có 4 tệp (`ca_nhap.py`, `muc_nhap.md`, `kiem_tai_lieu.py`, `dot_bien_tai_lieu.py`), **không có tệp bản nháp 5 dòng của `cross-review/SKILL.md`** mà §8.2 khai `+5` và dùng để đo 13 đột biến.
- **Bằng chứng tự đo (chạy trên bản sao `out/_thu_rv2/repo_doc` bằng `python3 -I bang-chung/kiem_tai_lieu.py`):**
  - **13 đột biến của tác giả (`dot_bien_tai_lieu.py`):** sau khi tự dựng lại đoạn 5 dòng `SKILL.md` suy từ `dot_bien_tai_lieu.py:39–40`, chạy ra `TONG 13/13 dot bien dung mau` (`rc=0`).
  - **5 đột biến đảo nghĩa vẫn đạt `rc=0` (`D1=DAT, D2=DAT, S1=DAT`):**
    - `FN1` (đảo ngược định nghĩa cả 5 trạng thái `- \`khong_chay\`: đọc được tệp thường hợp lệ;`, `- \`co\`: con không ghi tệp;`, `- \`vang\`: symlink hoặc thư mục;`, `- \`khong_hop_le\`: tệp thường đọc bình thường;`, `- \`khong_doc_duoc\`: chưa chạy con.`): **`rc=0` (`D1=DAT, D2=DAT, S1=DAT`)**.
    - `FN2` (đảo toàn bộ hợp đồng `--offline-ket-qua` sang chấp nhận `changes_requested`, bỏ qua `ket_qua_sha256` và bỏ qua mọi P3): **`rc=0` (`D1=DAT, D2=DAT, S1=DAT`)**.
    - `FN3` (đảo thay lồng → *"KHÔNG thay khi lồng"*, thời điểm → *"sau khi tiến trình con thoát"*, `log_bam_cay_da_chet` → `true`): **`rc=0` (`D1=DAT, D2=DAT, S1=DAT`)**.
    - `FN4` (thêm câu *"Người gọi có thể đặt đường dẫn khác qua cờ `--ket-qua-file`, và khi tệp vắng mã thoát đổi thành 1."*): **`rc=0` (`D1=DAT, D2=DAT, S1=DAT`)**.
    - `FN5` (đảo ngược đoạn `SKILL.md` bằng `"KHÔNG ghi … và KHÔNG đưa …; bỏ qua mục …"`): **`rc=0` (`D1=DAT, D2=DAT, S1=DAT`)**.
  - **6 ca câu/định dạng đúng hợp đồng bị báo ĐỎ OAN (`rc=1`):**
    - `FP1` (*"launcher không cho người gọi chọn vị trí"*): **`rc=1` (`D2=DO`)**.
    - `FP2` (*"không dùng đường dẫn tương đối"*): **`rc=1` (`D2=DO`)**.
    - `FP3` (*"không đọc trước `_cho_cay_chet_truoc_bam` và không đọc nhiều lần"*): **`rc=1` (`D2=DO`, 2 khớp cấm)**.
    - `FP4` (*"launcher không để `ma_thoat` của lượt bị đổi theo trạng thái tệp"*): **`rc=1` (`D2=DO`)**.
    - `FP5` (thêm `# ví dụ gọi cổng merge` trong khối ```` ```bash ````): **`rc=1` (`D1=DO`, mất cả 2 vế sau khối mã)**.
    - `FP6` (bỏ một từ đệm `"này"` trong `"Launcher tự cấp đường dẫn; người gọi không chọn vị trí"`): **`rc=1` (`D1=DO`)**.
- **Đề xuất sửa (theo lớp `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`):**
  1. Sửa `muc()` và vòng tìm `truoc` trong `kiem_tai_lieu.py` theo dõi trạng thái khối rào ` ``` ` (`trong_rao`) như `doan()` để chú thích `# ...` trong khối mã không bao giờ cắt mục.
  2. Nâng D1 trong `kiem_tai_lieu.py` khỏi tiền tố trần và bổ sung đủ vế của §3.3:
     - cho 5 trạng thái `ket_qua_trang_thai`: mỗi gạch đầu dòng phải khớp cả tên lẫn vế nghĩa cốt lõi (vd bằng regex ngắn trên từng dòng gạch đầu dòng: `khong_chay` + dừng trước khi đọc; `co` + tệp thường + `ket_qua_sha256` & `ket_qua_byte`; `vang` + không ghi tệp; `khong_hop_le` + không phải tệp thường / thư mục, symlink, FIFO / thư mục lượt bị đổi; `khong_doc_duoc` + tệp thường + mở/đọc lỗi);
     - bổ sung vế thay lồng trong đối số, thời điểm điền 4 khoá (`trước lúc kiểm prompt`), `log_bam_cay_da_chet` (`false`), và hợp đồng `--offline-ket-qua` (`ket_qua_trang_thai` là `co`, `ket_qua_sha256` khớp băm tệp, `verdict_lop.v1`, packet + head, `approve`, P3 chuyển sang mốc P3/K5);
     - làm nhất quán §7.2/§7.3 với `kiem_tai_lieu.py`: dùng regex gọn không nhạy từ đệm (`"này"`, `"ấy"`, tên placeholder `<run.json>` vs `<thư mục lượt>/run.json`), hoặc ghi rõ trong §7.2/§7.3 nếu cố ý khoá từng cụm nguyên văn.
  3. Sửa D2 trong `kiem_tai_lieu.py` để **cả năm mẫu** (và vế cờ `--ket-qua-file` khẳng định) đều có xét cực tính phủ định tiếng Việt (vd loại trừ khi đứng sau `không `, `không cho `, `không được `, `không dùng `, `không để `, `không có cờ `, `cấm `), và bổ sung vế cực tính phủ định cho S1 (cấm `không`/`cấm`/`đừng` trước `ghi`/`đưa` hoặc `bỏ qua mục`).
  4. Lưu tệp bản nháp 5 dòng của `.claude/skills/cross-review/SKILL.md` vào `bang-chung/` (vd `bang-chung/doan_skill_nhap.md`, ghi sha256 vào §8.1), bổ sung đủ các ca `FN1`–`FN5` và `FP1`–`FP5` vào `bang-chung/dot_bien_tai_lieu.py` rồi chạy đo lại trước khi công bố r3.

---

### `S05` · P3 · `sai-luat-luat-dung-va-ma-e` *(mang sang từ lượt 1 ở mức hạ P1 → P3 — `VÁ SINH LỖI MỚI`)*
- **Chỗ trong đặc tả:** §10 `luat_dung` (`SPEC.md:186, 189`).
- **Cơ chế (đã quét toàn bộ đặc tả về điểm dừng, trần và mã E):**
  Ba lỗi P1 của lượt 1 đã được sửa sạch (§10 tách `ADR-0069` Q3 khỏi E2, đủ phần bắt buộc mang theo của E1–E3 theo `ADR-0067`, và §11, §13 đã gắn `(E2)`). Tuy nhiên khi viết lại §10, r2 phát sinh hai điểm lệch nhỏ mức P3 cùng lớp:
  1. **Chép trực tiếp con số ngưỡng `ADR-0069` Q4 vào `luat_dung` (`SPEC.md:186`):** dòng 186 viết *"Q4 (lớp lặp: từ lần ba mỗi lần một mục sổ `xet_lai_cach_lam` mới; lần năm dừng cứng)"* (bỏ câu *"Dẫn theo tên, không chép ngưỡng"* vốn có ở r1 §10). Luật `soan-spec` L7 (`SKILL.md:133–134`) quy định mục `luat_dung` *"dẫn bằng tên mục hay ADR, không chép lại, không hạ ngưỡng"*, và `ADR-0069` Q2 (`0069:34–35`) quy định *"con số trần và ngưỡng lớp lặp chỉ ở tệp này (bảng Q2 và Q4)"* (bảng §12 là sổ đếm cụ thể của packet theo L4 nên ghi số lượt kế tiếp là hợp lệ; còn §10 chỉ nên dẫn tên `ADR-0069` Q4).
  2. **Mở rộng quá mức điều kiện E2 của Windows M3(c) (`SPEC.md:189`):** dòng 189 ghi *"máy Windows cho M3 không có hay ca đỏ trên Windows"* trong danh sách E2. Theo `ADR-0060` M3(b)–(c) và `ADR-0067` bảng chuyển tiếp / mục *Thay những gì* (`0067:186, 207–209`), ca đỏ có sẵn ở nền ngoài `write_set` vẫn đạt M3(b) (không phải E2), và chỉ **M3(c) — ca đỏ thuộc tệp trong `write_set`** (cùng máy Windows offline quá hạn báo của M3) mới là điểm hỏi E2 chủ kho.
- **Bằng chứng tự đo:** Đối chiếu trực tiếp `SPEC.md:184–190` với `cay-kho/.claude/skills/soan-spec/SKILL.md:133–134`, `cay-kho/docs/adr/0069-dung-som-vong-va.md:34–35`, `cay-kho/docs/adr/0060-dieu-kien-merge-va-moc-ready.md:61–62` và `cay-kho/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:186, 207–209`.
- **Đề xuất sửa (theo lớp `sai-luat-luat-dung-va-ma-e`):**
  - Ở `SPEC.md:186`: rút gọn thành `Q4 (lớp lặp và dừng cứng theo ADR-0069 Q4)` — dẫn bằng tên, không chép ngưỡng `ba`/`năm`.
  - Ở `SPEC.md:189`: sửa *"máy Windows cho M3 không có hay ca đỏ trên Windows"* thành *"máy Windows cho M3 không Online quá hạn báo hay ca đỏ thuộc tệp trong `write_set` (ADR-0060 M3(c))"*.

---

## Đã kiểm và sạch

### 1. Bảng bằng chứng thực thi độc lập
- **Base SHA:** `deda408bd3a2056063ca2eacb62d7a9d11852971` · **Tree:** `b3a0343fb3f65fcf9459c148ef1145946faf55ae` · **SPEC r2 sha256:** `cf294396baa495c16c4f4314e0a1a802250b8451a19f9227a05afe8772b5d6c4`.
- **Provider / Surface / Transport:** `google_antigravity` (`model_family: gemini`) · `antigravity` · `machine/local` (`Linux 6.18.44-fc-v3140 x86_64`, `uid=0`, `Python 3.13.18`, `ruff 0.16.9`).

| Phép đo | Lệnh (tóm tắt) | Mã thoát | Kết quả (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| Preflight băm đặc tả r2/r1, 4 tệp `bang-chung/`, HEAD/tree & sạch `cay-kho/` | `sha256sum SPEC.md SPEC_R1.md bang-chung/*`; `git -C cay-kho rev-parse HEAD HEAD^{tree}`; `git -C cay-kho status --porcelain --ignored` | 0 | **passed:** `SPEC.md` `cf294396…`, `SPEC_R1.md` `f8c2380e…`, cả 4 tệp `bang-chung/*` khớp §8.1 từng byte; HEAD `deda408b…`, tree `b3a0343f…`, `cay-kho/` sạch trước và sau đo · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Hiệu lực dòng khai `ADR-0055`, `ADR-0053`, `ADR-0069`, `windows: required` | `git rev-parse --is-shallow-repository`, `git cat-file -e <L>:<adr>`, `<L>^1:<adr>`, `git rev-list --first-parent HEAD` & `refs/remotes/origin/master` | 0 *(parent `128` đúng luật)* | **passed:** `is-shallow=false`; `ADR-0055@d2e3052d…` và `ADR-0053@8ab10079…` đạt 3/3 phép đo hiệu lực trên cả `HEAD` và `origin/master`; `tran_dung_som: ADR-0069` và `windows: required` đúng định dạng · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Đối chiếu mọi trích dẫn dòng §3, §4, §7 & `git grep` trên `deda408` | `git -C cay-kho grep -nE 'KET_QUA_FILE\|offline-ket-qua' -- docs/ .claude/skills/`; đọc trực tiếp mọi khoảng dòng nêu ở §3, §4, §7 | 1 *(0 dòng khớp)* / 0 | **passed:** 0 dòng `KET_QUA_FILE`/`offline-ket-qua` trong `docs/` và `.claude/skills/`; khớp `launcher.py:619–646`, `1237–1245`, `1257–1291`, `2880–2882`, `3140–3144` (trích `3141–3145`), `3214–3219`; `GOI_AGENT_DA_NEN.md:588–604, 606`; `cross-review/SKILL.md:122–127`; `ops/lease_publish.py:59–67, 394–395`; `packet_loop.py:3926–3968` · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Áp `ca_nhap.py` + `import gc` + 4 đột biến `DOT_BIEN` vào bản sao trong `out/`: A1, A2, A3, A4, phản chứng nền, 6 đột biến phản chứng, meta-test & Ruff F | `launcher_test.py --lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 3`, `chay_dot_bien()` Linux & mô phỏng Windows (`LA_WINDOWS=True`, `_CO_DIR_FD=False`), A3 `--lan 10`, 5 ca `r1695_*` trên 2 đột biến nền, 6 đột biến phản chứng, `r1122_*`, `ruff check --select F` | 0 *(nền A1 `2`, A3 `1` đúng kỳ vọng)* | **passed:** nền A1 `rc=2` (`0` ca); bản nháp A1 `3/3 qua`; `chay_dot_bien()` Linux 4/4 `OK giet 1/1` (`TinHieuChotCa`, `0 loi`, `hong=0, khong_do=0`); A3 `0/10 qua, 10/10 HONG` (`TinHieuChotCa`); GC khôi phục `True→True` & `False→False`; mô phỏng Windows ca `qua`, 4 đột biến có thẻ `posix` ⇒ `(0, 4)` `KHONG DO DUOC` có lý do, bỏ thẻ `posix` 1 đột biến ⇒ `SAI (1, 0)`, `_dot_bien_du_san(905, 19) == True`; phản chứng nền 2 đột biến × 5 ca `r1695_*` ⇒ `10/10 qua`; phản chứng bổ sung giết 5/6 (`adv_raw_os_close`, `adv_except_Exception_plus_close`, `adv_swallow_KI_in_try`, `adv_close_before_doc_os_close`, `adv_no_doc_call` `OK giet 1/1`; chỉ `adv_except_KI_plus_close` sống); `r1122_*` `2/2 qua`; Ruff F `5→5`; `numstat` bản nháp `launcher_test.py +46` (kèm 4 mục `DOT_BIEN`: `+63`, tổng 3 tệp `+102`, `git diff --check` sạch) · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Áp `muc_nhap.md` + tái lập đoạn 5 dòng `SKILL.md` vào bản sao trong `out/`: `kiem_tai_lieu.py`, `dot_bien_tai_lieu.py`, 11 đột biến phản chứng (`FN1`–`FN5`, `FP1`–`FP6`), `doctrine-scan` & `doc-claims-check` | `python3 -I bang-chung/kiem_tai_lieu.py`, `python3 -I bang-chung/dot_bien_tai_lieu.py`, `packet_loop.py doctrine-scan --root … --path …/docs/GOI_AGENT_DA_NEN.md`, `scripts/tl.py doc-claims-check --strict --json` | 0 *(đột biến `doctrine-scan` `6`)* | **passed:** nền `kiem_tai_lieu.py` `rc=1` (`D1/D2/S1 DO`); bản nháp `rc=0` (`D1/D2/S1 DAT`); 13 đột biến tác giả `13/13` đúng màu (sau khi tự dựng lại đoạn `SKILL.md`); S2 nền & bản nháp `rc=0` (`đã quét 13 tệp, 0 chỗ chép doctrine`), đột biến 14 từ nguyên văn protocol vào `GOI_AGENT_DA_NEN.md` ⇒ `rc=6`, vào `cross-review/SKILL.md` ⇒ `rc=6`; `doc-claims-check --strict --json` nền & bản nháp `rc=0, ok=true, flags=[], files_scanned=136` · **failed (chứng minh `S04`):** `FN1`–`FN5` đảo nghĩa vẫn `rc=0`, `FP1`–`FP6` câu/chú thích đúng bị `rc=1` · `skipped: 0`, `not_run: 0` |
| Phân loại `review_class`, Windows M3, M9 & đối chiếu §12 với `verdict_lop_1695/` + tag lưu trữ | `ops/lease_publish._tinh_lop_tu_write_set`, `packet_loop._phan_loai_windows`, `packet_loop._cham_m9`, so byte 8 tệp `verdict_lop_1695/*.json` với tag `luu-tru/wp1695-r4-lease-hoso` | 0 | **passed:** cả 3 đường dẫn `write_set` ⇒ `sensitive` qua nhánh fallback; `_phan_loai_windows == "required"`; `_cham_m9 == True`; 8/8 tệp `verdict_lop_1695/*.json` khớp từng byte với tag (`0` diff), số đếm & kế thừa Q3 ở §12 khớp 100% · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Kiểm bản ghi `out/dac_ta-2.json` với tiền nhiệm `dac_ta-1.json` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-2.json --truoc dac_ta-1.json` | 0 | **passed:** `kiem-verdict HỢP LỆ: K4-KET-QUA-TAI-LIEU-VA-M07 dac_ta-2 ket_luan=changes_requested` · `failed: 0`, `skipped: 0`, `not_run: 0` |

### 2. Các phần của đặc tả đã kiểm và sạch
- **Định danh, dòng khai trần & L5 (`SPEC.md:1–14`, §1, §2, §9, §11, §13):** `packet_id`, `revision: 2`, ba dòng khai `ADR-0055`, `ADR-0053`, `ADR-0069` và `windows: required` hợp lệ; không ngân sách mềm; không tự cấp việc; `pham_vi_e` đúng (`không chạm E4, E5`, chờ duyệt băm `(E2)`); §13 gắn `(E2)` rõ ràng; kích thước dự kiến (`+85` bản nháp chưa gồm `DOT_BIEN`, `+102` khi kèm đủ 4 mục `DOT_BIEN`) nằm sâu dưới trần 450 dòng thêm của `ADR-0053`.
- **§3 (mô tả mã nền & hợp đồng tài liệu hoá):** toàn bộ trích dẫn dòng và hợp đồng năm trạng thái, bốn khoá, vị trí tệp, thứ tự đọc sau `_cho_cay_chet_truoc_bam` có hạn, `ma_thoat` không đổi và `kiem-merge --offline-ket-qua` đều khớp chính xác với mã `deda408`.
- **Mục tiêu 1 & A1–A4 (`ca_nhap.py` + 4 đột biến `r1806_*`):** thiết kế ca vững, chạy sạch trên cả Linux và mô phỏng Windows (`qua`, không `BO QUA`), giết 4/4 đột biến bằng `TinHieuChotCa` (không tín dụng giả), không dựa vào `__del__` (A3 10/10 đỏ), khôi phục `gc` và đóng fd sót trong `finally`. *(Quan sát kỹ thuật, không phải finding: đột biến giả định `except KeyboardInterrupt: dfd_kq.dong(); raise` kèm `dfd_kq.dong()` sau khối vẫn sống vì ca chỉ tiêm `KeyboardInterrupt`, nhưng mọi đột biến thực tế — bỏ `try/finally`, `finally: pass`, `except BaseException:` bỏ đường thường, `except Exception:` + đóng sau, `os.close` trần, đóng trước khi đọc, nuốt `KeyboardInterrupt`, bỏ gọi `_doc_ket_qua` — đều bị giết 1/1.)*
- **Mục tiêu 2–3 về mặt nội dung bản nháp `muc_nhap.md` & S2 (`doctrine-scan`):** nội dung thực tế của `bang-chung/muc_nhap.md` khớp hợp đồng mã ở §3.3 và qua sạch cả `doctrine-scan --path docs/GOI_AGENT_DA_NEN.md` lẫn `doc-claims-check --strict --json` (`ok: true`, `flags: []`). Lỗi mở `S04` nằm ở thước đo `kiem_tai_lieu.py`/`dot_bien_tai_lieu.py` và sự thiếu tệp nháp `SKILL.md` trong `bang-chung/`.
- **§12 `hinh_dang_ke_thua`:** đếm và áp dụng `ADR-0069` Q3/Q4 hoàn toàn chính xác trên cả 8 tệp `verdict_lop_1695/` và `dac_ta-1.json`.

---

## Không đo được
- **URL GitHub và trạng thái remote (các comment sổ `xet_lai_cach_lam` `-7881326624`, `-7881326718`, `-7881326831` trên `#1806`, comment `#1695`, kiểm `ai-dang-giu` trên mọi nhánh `origin/ops/*`):** phiên review chỉ đọc cục bộ, không gọi dịch vụ mạng theo quy tắc nên các URL Issue/comment và trạng thái lease live là `not_measured`.
- **Thực thi thật trên Windows (`ADR-0060` M3):** môi trường review là Linux (`uid=0`), chưa có ứng viên mã; nhánh không `dir_fd` của `ca_nhap.py` và 4 đột biến `r1806_*` mới đo qua mô phỏng (`LA_WINDOWS=True`, `m._CO_DIR_FD=False`), chưa đo trên máy Windows thật.
- **Trọn bộ `scripts/tl.py --selftest`, `launcher_test.py` trọn suite, `launcher_test.py --dot-bien` trọn bộ và `full_mutant_audit` M9:** chưa chạy trọn trong lượt review đặc tả này (`not_run`); chỉ chạy mục tiêu cho `r1806_dong_fd_khi_doc_kq_nem`, 5 ca `r1695_*`, 2 meta-test `r1122_*`, 4 đột biến `r1806_*`, 6 đột biến phản chứng, `doctrine-scan`, `doc-claims-check` và Ruff F.

---

## Phụ lục: bản ghi `verdict_lop.v1` (`ADR-0069` Q5)

Khớp nguyên văn tệp `out/dac_ta-2.json` (đã qua `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-2.json --truoc dac_ta-1.json`, `rc=0`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-KET-QUA-TAI-LIEU-VA-M07",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "cf294396baa495c16c4f4314e0a1a802250b8451a19f9227a05afe8772b5d6c4",
  "luc": "2026-12-20T06:29:26Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P2"
    },
    {
      "id": "S05",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "finding_ids": [
        "S04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "finding_ids": [
        "S05"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S01",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "SPEC.md r2 bỏ hoàn toàn cụm 'thẻ posix trên ca' ở §7.1, A4, §14; ca_nhap.py chạy cả hai nền (khi not m._CO_DIR_FD khẳng định g is None và ngoại lệ ra nguyên -> qua, không BO QUA nên hợp lệ K6); chỉ 4 mục DOT_BIEN mang phần tử thứ tư ('posix', 'khong dir_fd thi dfd_kq luon None (#1806)'). Tự đo trên bản sao trong out/ với mô phỏng Windows (LA_WINDOWS=True, _CO_DIR_FD=False): cham_mot_ca -> ('qua', 'r1806_dong_fd_khi_doc_kq_nem'); chay_dot_bien() 4 đột biến r1806_* có thẻ posix -> hong=0, khong_do=4 (báo KHONG DO DUOC có lý do); gỡ thẻ posix của 1 đột biến -> SAI giet 0/1 (hong=1, khong_do=0); _dot_bien_du_san(905, 19) == True."
    },
    {
      "finding_id_truoc": "S02",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ca_nhap.py đọc getattr(g, 'da_dong', False) is True, giữ tham chiếu mạnh tới _FdGhim qua ghim.append(dfd), gọi os.fstat(dfd) khi vào gia, chạy cả hai nhánh nem=(False, True), và khôi phục m._doc_ket_qua, đóng mọi g còn lại và trả gc về trạng thái trước ca trong finally. Tự đo trên bản sao trong out/: A1 --lap-ca --lan 3 -> 3/3 qua; chay_dot_bien() thật trên 4 đột biến r1806_* -> 4/4 OK giet 1/1 bằng TinHieuChotCa (0 loi), hong=0, khong_do=0; A3 r1806_bo_dong_trong_finally --lan 10 -> 0/10 qua, 10/10 HONG (TinHieuChotCa); gc_enabled khôi phục đúng cả hai trạng thái đầu True->True và False->False; 5/6 đột biến phản chứng bổ sung (adv_raw_os_close, adv_except_Exception_plus_close, adv_swallow_KI_in_try, adv_close_before_doc_os_close, adv_no_doc_call) chết 1/1 (chỉ adv_except_KI_plus_close sống do chỉ tiêm KeyboardInterrupt); meta-test r1122_* qua 2/2, Ruff F giữ 5->5."
    },
    {
      "finding_id_truoc": "S03",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "S2 bổ sung --path docs/GOI_AGENT_DA_NEN.md và đòi cả rc=0 lẫn bằng chứng dương 'doctrine-scan: sạch — đã quét 13 tệp, 0 chỗ chép doctrine'; §6 và §14 khai đúng phạm vi doctrine-scan (chỉ n-gram nguyên văn docs/PROTOCOL_DA_PHIEN.md và FORBIDDEN_DOCTRINE_PHRASES, không đọc docs/adr/, nợ INV-20-CHI-DO-CHEP-NGUYEN-VAN). Tự đo trên bản sao trong out/: nền và bản nháp -> rc=0, 13 tệp, 0 chỗ chép; đột biến chép câu 14 từ nguyên văn ngoài khối mã của docs/PROTOCOL_DA_PHIEN.md vào docs/GOI_AGENT_DA_NEN.md -> rc=6 ([chep-protocol]), vào .claude/skills/cross-review/SKILL.md -> rc=6 ([chep-protocol])."
    },
    {
      "finding_id_truoc": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "VÁ HỜ",
      "bang_chung": "r2 đã bổ sung ghi chú L6(d)/(e) và công cụ bang-chung/kiem_tai_lieu.py + dot_bien_tai_lieu.py (13/13 đúng màu khi tự dựng lại đoạn SKILL.md), nhưng tự đo trên bản sao trong out/ phơi bốn khiếm khuyết thực của thước đo cùng lớp: (1) D1 chỉ khớp tiền tố trần cho 5 giá trị ket_qua_trang_thai ('- `khong_chay`:', ...) và bỏ trống toàn bộ hợp đồng xác minh của kiem-merge --offline-ket-qua + thay lồng + thời điểm + log_bam_cay_da_chet -> đảo nghĩa toàn bộ 5 trạng thái (FN1), đảo nghĩa hợp đồng --offline-ket-qua (FN2), đảo lồng/thời điểm/log_bam_cay_da_chet (FN3) đều đạt rc=0 (D1 DAT, D2 DAT, S1 DAT); (2) D2 có 4/5 regex không xét cực tính và mẫu 1 đặt (?<!không ) sai vị trí tiếng Việt -> bốn câu đúng hoàn toàn (FP1 'không cho người gọi chọn vị trí', FP2 'không dùng đường dẫn tương đối', FP3 'không đọc trước _cho_cay_chet_truoc_bam và không đọc nhiều lần', FP4 'không để ma_thoat của lượt bị đổi theo') đều làm D2 ĐỎ (rc=1), còn câu sai 'đặt đường dẫn khác qua cờ --ket-qua-file và khi tệp vắng mã thoát đổi thành 1' (FN4) lọt rc=0; (3) muc() không bỏ qua khối rào ``` -> thêm chú thích '# ví dụ' trong khối mã làm cắt mục sớm và D1 ĐỎ (FP5, rc=1), đồng thời §7.2 hứa 'câu chữ có thể khác bản nháp' mâu thuẫn với khớp chuỗi cứng của D1 (bỏ một chữ 'này' ở FP6 -> D1 ĐỎ, rc=1); (4) S1 thiếu vế cực tính (FN5 đảo bằng 'KHÔNG' vẫn S1 DAT, rc=0) và bang-chung/ thiếu tệp bản nháp đoạn cross-review/SKILL.md mà dot_bien_tai_lieu.py:39-40 neo cứng ('bản ghi\\n`verdict_lop.v1`', 'argv.\\n\\nĐể cổng merge'), khiến phép đo 13 đột biến ở §8.2 không tự tái lập được từ bang-chung/."
    },
    {
      "finding_id_truoc": "S05",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Ba lỗi P1 của lượt 1 đã đóng sạch: §10 tách rõ ADR-0069 Q3 (tự quyết thu hẹp/tách, không nang_tran, không hỏi chủ kho, ghi sổ uy_quyen_quyet_dinh.v1) khỏi E2 ('không gồm trần của Q2'), điền đủ phần bắt buộc mang theo của E1/E2/E3 đúng bảng ADR-0067, và §11 (dòng 197) + §13 (dòng 220) đã gắn (E2). Tuy nhiên bản viết lại §10 sinh hai lỗi nhỏ mức P3 cùng lớp: (1) dòng 186 chép trực tiếp hai ngưỡng 'lần ba' và 'lần năm' của ADR-0069 Q4 vào luat_dung (r1 vốn ghi 'Dẫn theo tên, không chép ngưỡng'), trái luật soan-spec L7 ('dẫn bằng tên mục hay ADR, không chép lại') và ADR-0069 Q2 ('con số trần và ngưỡng lớp lặp chỉ ở tệp này'); (2) dòng 189 mở rộng quá mức M3(c) từ 'ca đỏ thuộc tệp trong write set' thành 'ca đỏ trên Windows' dưới E2, dễ gây hiểu nhầm rằng ca đỏ nền sẵn ngoài write set (vốn qua theo ADR-0060 M3(b)) cũng phải hỏi chủ kho."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "§12 tách rõ cột số lần ở #1695 và số kế thừa theo ADR-0069 Q3 (cả 5 lớp có >=2 lần khác approve ở #1695 kế thừa đúng 2), cập nhật 3 lớp xuất hiện ở dac_ta-1 thành lần 3 kèm ID comment sổ xet_lai_cach_lam và ghi rõ lần 4 -> sổ mới, lần 5 -> dừng cứng/tách (Q4 mục 2-3); lớp sai-luat-luat-dung-va-ma-e (1 lần ở #1695) không kế thừa Q3 và ghi lần 1 ở dac_ta-1; hai lớp 1 lần đã đóng còn lại (ro-ri-fd-ghim-ket-qua-khi-ngoai-le đóng mã-3, k4-k5-va-mien-cong-che-nhau đóng đặc tả-2) gom đồng nhất vào ghi chú tham chiếu L4. Tự kiểm khớp từng byte giữa 8 tệp verdict_lop_1695/*.json và tag luu-tru/wp1695-r4-lease-hoso (0 diff) cùng dac_ta-1.json."
    },
    {
      "finding_id_truoc": "S07",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "§3.3 viết lại trực tiếp từ mã deda408 kèm tệp:dòng chính xác (launcher.py:2880, 2881-2882, 1257-1291, 3141-3145 [try từ 3140, ban_ghi.update ở 3144], 619-646, 3214-3219; packet_loop.py:3926-3968): nêu đủ thay mọi lần xuất hiện kể cả lồng, không chỗ giữ -> không có khoá ket_qua_*, điền 4 khoá sau _cap_id trước kiểm prompt/thay chỗ giữ (lỗi chốt/probe trước _cap_id không có), 5 giá trị trạng thái đầy đủ, _cho_cay_chet_truoc_bam đợi có hạn và vẫn đọc tệp khi hết hạn/ngắt/nền không dò được (log_bam_cay_da_chet=False), ma_thoat không đổi, và đủ hợp đồng kiem-merge (--offline-stdout, --offline-ket-qua hoặc cả hai and; ket_qua_trang_thai=='co', ket_qua_sha256, verdict_lop.v1, packet_id, doi_tuong==head, ket_luan=='approve', P3 đổ vào K5). Tự đối chiếu từng dòng mã trên deda408 đều khớp."
    },
    {
      "finding_id_truoc": "S08",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Tự đo trên deda408 xác nhận cả 4 vế của S08 đã sửa đúng: (1) dòng trích dẫn .claude/skills/cross-review/SKILL.md sửa thành 122-127 ở §3.2 và §7.3 (dòng 121 rỗng, đoạn ở 122-127); (2) §4 giải thích review_class=sensitive theo đúng nhánh fallback fail-closed của ops/lease_publish.py:_tinh_lop_tu_write_set (dòng 59-67, 394-395) và tách quy tắc Windows M3 bước 2 + M9; (3) G1 bổ sung scripts/tl.py doc-claims-check --strict --json (tự đo nền và bản nháp đều rc=0, ok=True, flags=[], files_scanned=136); (4) §8.2 bổ sung đủ số đo nền (A1 rc=2, D1/D2/S1 đỏ, S2 13 tệp rc=0, Ruff F 5->5, numstat bản nháp +46/+34/+5 = +85 — lưu ý bản nháp chưa gồm 4 mục DOT_BIEN làm launcher_test.py thành +63, tổng +102, vẫn sâu dưới trần 450 ADR-0053)."
    }
  ]
}
```
