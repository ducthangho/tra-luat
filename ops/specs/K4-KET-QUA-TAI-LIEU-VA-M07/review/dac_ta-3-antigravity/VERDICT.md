VERDICT: approve

# Review đặc tả lượt 3 — `K4-KET-QUA-TAI-LIEU-VA-M07` r3 (Issue #1806)

## Định danh, preflight & môi trường đo
- **Commit đặc tả (`reviewed_sha`):** `d66c0795abeb51a43b0fbcacbe0ad3292ed9e683` (commit đặc tả giao việc; đối tượng đặc tả r3 được đo trực tiếp theo nội dung tệp `SPEC.md`).
- **Đặc tả review (`SPEC.md`):** revision `3`, `sha256`: `ac12d2135f6730f1afe5d2c39693f16006b2ed025f0412fb091bbbd8895e703a` (tự kiểm bằng `sha256sum`, khớp nguyên văn định danh giao việc). Revision 2 (`SPEC_R2.md`): `cf294396baa495c16c4f4314e0a1a802250b8451a19f9227a05afe8772b5d6c4` (khớp §0).
- **Thư mục bằng chứng (`bang-chung/`):** tự kiểm `sha256sum` cả sáu tệp khớp nguyên văn §8.1:
  - `ca_nhap.py`: `9a4871e20340845ffac04f6b88fc0c9ba0665f69577a0c360fba098a5ba41219`
  - `dot_bien_tai_lieu.py`: `1b9e7b3e924aff3bea12dbefc72da15cf46243701bbf847571d30482ac943761`
  - `dung_nhap.py`: `d221ab9b7bdb05488255a819dab0efb97a6240af6b4ee4dd5eaf5563f91c2ee6`
  - `kiem_tai_lieu.py`: `61417c7e9761f0194bfb1e01abc91aeb45ab2cc5f7f9d0ed2f36a7cac83b68c4`
  - `muc_nhap.md`: `f418d7b472c5b0cc67687e80e1825dff9415d7cc104396673cb395b2e0be9c96`
  - `skill_nhap.md`: `24ecf0354e789f9efb05f98ea9355b1cb4690156ed7a30fdff52b063361b2a34`
- **Kho nền (`cay-kho/`):** chỉ đọc, `HEAD` `deda408bd3a2056063ca2eacb62d7a9d11852971` (merge PR #1805 của packet #1695), tree `b3a0343fb3f65fcf9459c148ef1145946faf55ae`; có đối tượng `f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd`, nhánh `ops/wp1806-r3-codex` tại `119bb69bdd89f30ad730d882351a0cddcdccc3a4` và tag `luu-tru/wp1695-r4-lease-hoso` (`bdfb6ae7c61de1a4a59d509811a9dd609c9f9865`). `git status --porcelain --ignored` sạch trước và sau toàn bộ phép đo; không sửa `cay-kho/` hay `SPEC.md`, không gọi dịch vụ mạng; mọi thử nghiệm áp bản nháp và đột biến chạy trên bản sao tạm trong `out/` và đã dọn sạch trước khi chốt verdict.
- **Lượt review:** đặc tả, lượt `3` (đối chiếu đủ `S04`, `S05` của `dac_ta-2.json` / `VERDICT_DAC_TA_2.md`, giữ nguyên `class_slug` lượt 2).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine/local` (độc lập, chỉ đọc).
- **Thời điểm & môi trường đo:** `2026-12-20T07:05:46Z`, `Linux 6.18.64 x86_64`, `uid=1000`, `Python 3.12.14` (`PYTHONDONTWRITEBYTECODE=1 python3 -B`), `ruff 0.15.15`.
- **Phân loại Windows (`ADR-0060` M3, theo đúng thứ tự, dừng ở bước đầu tiên khớp):**
  1. Bước 1 (PR làn lưu trữ M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): không khớp (`write_set` gồm `.claude/dev/launcher_test.py`, `docs/GOI_AGENT_DA_NEN.md`, `.claude/skills/cross-review/SKILL.md`).
  2. Bước 2 (`required` khi diff chạm `.claude/dev/**`, hoặc đặc tả khai `windows: required`): khớp cả hai (`.claude/dev/launcher_test.py` và `SPEC.md:7` `windows: required`; tự đo máy kiểm `packet_loop._phan_loai_windows(root, deda408, <commit nháp>, SPEC.md) == "required"`).
  ⇒ **Chốt: `windows: required`** (dừng ở bước 2). `full_mutant_audit` (`ADR-0060` M9): **bắt buộc** (`packet_loop._cham_m9(...) == True`).
- **Kết luận tổng hợp:** **`approve`** — đã đóng sạch **2/2** finding lượt 2 (`S04` P2, `S05` P3) và đóng hoàn toàn **2/2** lớp còn mở (`tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`, `sai-luat-luat-dung-va-ma-e`; tỷ lệ hội tụ `|F|/|U| = 2/2 = 100%`). Không còn finding mở nào (`0` P0, `0` P1, `0` P2, `0` P3). Đạt điều kiện `approve` theo `ADR-0060` M1, `ADR-0068` và `ADR-0069` Q5.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`S04`, `S05`)

| ID lượt 2 | Mức lượt 2 | `class_slug` (giữ lượt 2) | Nhãn | Bằng chứng tự đo trên r3 (`ac12d213…`) và `bang-chung/` |
|---|---:|---|---|---|
| `S04` | P2 | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`ĐÃ VÁ THẬT`** | Theo mục sổ `xet_lai_cach_lam` (#1806 `issuecomment-7881976317`), r3 bỏ hẳn `D2` (regex cực tính gây đỏ oan/xanh giả ở r2) và tách rõ trách nhiệm đúng `soan-spec` L3 & L6: **(1) D1/S1 (`bang-chung/kiem_tai_lieu.py`) chỉ đo cấu trúc Markdown ATX và tên kỹ thuật nguyên vẹn** — dùng bộ phân tích khối rào `khoi()` (` ``` ` hoặc `~~~`, ≥3 dấu, đóng bằng cùng dấu ≥ độ dài mở), tiêu đề ATX cấp 1–3 cắt mục, không bị chú thích `# ví dụ` / tiêu đề `###` / gạch `-` trong khối mã cắt mục hay làm sai danh sách nhãn; kiểm đúng 1 tiêu đề nguyên văn ngay sau `` ### `{PROMPT_FILE}` ``, đúng 5 gạch đầu dòng ngoài mã với tập nhãn chính xác `{khong_chay, co, vang, khong_hop_le, khong_doc_duoc}` (mỗi nhãn một lần, không lặp/thừa/sai hậu tố), đủ 4 khoá `ket_qua_*` ngoài mã, ít nhất 1 khối mã đóng rào chứa cùng lúc `--offline-run-json` và `--offline-ket-qua`; S1 kiểm đúng đoạn văn liền sau mốc §7.3 chứa nguyên vẹn 5 tên kỹ thuật (`verdict_lop.v1`, `{KET_QUA_FILE}`, `--offline-run-json`, `--offline-ket-qua`, `docs/GOI_AGENT_DA_NEN.md`). **(2) R1 (§8.3) và §14 khai rõ ranh giới máy/người** — mọi câu nghĩa (kể cả phủ định, nội dung sau 5 nhãn, hợp đồng `--offline-ket-qua`, ví dụ và đoạn skill) giao reviewer đối chiếu từng hàng theo §8.3 kèm phản chứng tự đặt; §7.2 nhất quán (*"Câu chữ có thể đổi. Cần cả D1 và đối chiếu nghĩa §8.3"*). **(3) Tái lập trọn vẹn từ `bang-chung/`** — bổ sung đủ `skill_nhap.md` và `dung_nhap.py` (6/6 tệp khớp SHA-256 §8.1). **Tự đo trên bản sao trong `out/`:** `dung_nhap.py` dựng sạch (`+63/+34/+5 = +102`, `git diff --check` rc=0); `kiem_tai_lieu.py` trên nền ⇒ `D1 DO`, `S1 DO` (`rc=1`), trên nháp ⇒ `D1 DAT`, `S1 DAT` (`rc=0`); `dot_bien_tai_lieu.py` ⇒ **`35/35` đúng màu** (`rc=0`: D1 22 đỏ + 3 xanh, S1 8 đỏ + 2 xanh); **13 biến thể diễn đạt/Markdown đúng tự đặt** (rào `~~~bash`, rào 4 dấu bọc 3 dấu, nhãn không dấu huyền `- co:`, dấu `—`, viết lại toàn bộ văn xuôi giữ cấu trúc, đảo thứ tự 5 gạch, thêm nguyên 4 câu phủ định tiếng Việt `FP1`–`FP4` của r2, tiêu đề `####` trong mục, gạch xuống dòng thụt 4 cách, CRLF, cờ `--co=gia-tri`, gạch `*`/`+`, áp trên `119bb69` có mục `## agy` trước `{PROMPT_FILE}`) đều **`DAT`**; **12 đột biến cấu trúc tự đặt** (rào không đóng tới EOF, rào đóng ngắn hơn rào mở, khoá chỉ trong khối mã, hỏng hậu tố `.json`/`bytes`, cờ ngoài khối mã, thêm gạch thứ 6, bọc đậm `**` hay huyền lẻ trên nhãn, chen `###` giữa `{PROMPT_FILE}` và mục mới, dời mục ra cuối tệp, thêm dấu `-` thừa `---offline-run-json`, đổi đoạn S1 thành gạch/tiêu đề) đều **`DO`**; **R1 (§8.3) đối chiếu đủ 6/6 hàng bên dưới** xác nhận 100% khớp mã `launcher.py`/`packet_loop.py`, không câu mâu thuẫn ngoài bảng. Quét lại cả lớp trên mọi tiêu chí A1–A4, D1, S1, R1, S2, G1, G2: sạch. |
| `S05` | P3 | `sai-luat-luat-dung-va-ma-e` | **`ĐÃ VÁ THẬT`** | Cả hai vế của S05 lượt 2 đã sửa sạch và không sinh lệch mới trong cả lớp: **(1) §10 dòng 210** bỏ hoàn toàn con số ngưỡng *"lần ba"* và *"lần năm"*, chỉ dẫn bằng tên nguồn luật: `Điểm dừng theo protocol §12, ADR-0053, ADR-0055 và ADR-0069 Q2 (trần), Q3 (thu hẹp hoặc tách), Q4 (lớp lặp).` — đúng `soan-spec` L7 (*"dẫn bằng tên mục hay ADR, không chép lại"*) và `ADR-0069` Q2 (*"con số trần và ngưỡng lớp lặp chỉ ở tệp này"*); **(2) §10 dòng 213** thu hẹp điều kiện E2 của Windows về đúng `máy Windows cho M3 không có hay ca đỏ thuộc tệp trong \`write_set\` theo ADR-0060 M3(c)` (không mở rộng sang ca đỏ nền ngoài write set vốn qua theo M3(b)), đồng thời chỉnh `thiếu quyền mở Issue mới khi tách theo Q3` khớp `ADR-0069` Q3. Quét toàn lớp trên cả 252 dòng `SPEC.md`: mọi câu nhắc tới chủ kho ở §11 (dòng 221) và §13 (dòng 244) đều gắn `(E2)`; E1–E3 đủ thông tin bắt buộc mang theo theo bảng `ADR-0067`; §9 không ngân sách mềm, không khối `nang_tran`; §12 giữ đúng bảng đếm kế thừa theo L4 và khớp 100% với 8 tệp `verdict_lop_1695/` + `dac_ta-2.json`. |

---

## Bảng lớp (`ADR-0068` · `ADR-0069`)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | — | 0 | `dong` |
| `sai-luat-luat-dung-va-ma-e` | — | 0 | `dong` |

*(Ghi chú lịch sử lớp theo `ADR-0069` Q4 & Q5:*
- *Hai lớp `tuong-thich-windows-ca-va-dot-bien-launcher` và `sai-so-lieu-tham-chieu-va-phan-loai-nen` đã `dong` từ lượt 2 và không có finding mới ở lượt 3 nên không còn dòng trong `bang_lop` lượt 3 theo luật chuyển tiếp `_vl_chuyen` (`packet_loop.py:7723–7724`).*
- *Lượt 3 kết luận `approve` với 0 finding mở, đóng sạch cả hai lớp còn lại; không lớp nào tăng bộ đếm lượt khác `approve` theo `ADR-0069` Q4 mục 1.*
- *Tỷ lệ hội tụ `|F|/|U|` của chuyển tiếp `dac_ta-2 → dac_ta-3` (protocol §12, `ADR-0069` Q4 mục 4): `2/2 = 100%`.)*

---

## Chi tiết finding còn mở

Không có finding mở ở lượt 3 (`0` P0, `0` P1, `0` P2, `0` P3).

---

## Đối chiếu R1 (§8.3) — nghĩa từng hàng, vị trí và phản chứng tự đặt

*(Phân biệt phạm vi: `kiem_tai_lieu.py` chỉ đo cấu trúc và tên kỹ thuật nguyên vẹn — tự đo phản chứng đảo nghĩa `vang` → `"đọc được tệp thường hợp lệ"` vẫn ra `D1 DAT`, đảo `skill_nhap.md` `"yêu cầu reviewer ghi"` → `"KHÔNG ghi"` vẫn ra `S1 DAT` — đúng như §14 đã khai. Dưới đây là phép đối chiếu nghĩa R1 trực tiếp trên bản nháp thực tế trong `out/nhap` và mã `deda408`.)*

| Hàng §8.3 | Vị trí thực tế (nháp / sau dựng `out/nhap`) | Tóm tắt câu thực tế & đối chiếu mã nền (`deda408`) | Phản chứng tự đặt & kết quả |
|---|---|---|---|
| **1** (§3.3 gạch 1) | `muc_nhap.md:3–6` (`docs/GOI_AGENT_DA_NEN.md:608–611`) | Thay `{KET_QUA_FILE}` bằng đường dẫn tuyệt đối `<thư mục lượt>/ket-qua.json` ở mọi lần xuất hiện kể cả lồng (`--out={KET_QUA_FILE}`); launcher tự cấp, người gọi không chọn vị trí và không có cờ đổi. Khớp `launcher.py:1237` (`_TEN_KET_QUA = "ket-qua.json"`), `2869` (`run_root.resolve()`), `2871` (`thu_muc = run_root / sid`), `2880` (`co_kq`), `2939` (`x.replace(...)` không giới hạn số lần); `grep ket.qua\|KET_QUA` toàn `launcher.py` xác nhận 0 cờ CLI cho người gọi chọn đường dẫn. | Thử phản chứng: tìm xem có cờ CLI nào đổi tên/vị trí tệp hoặc chỗ nào chỉ `replace(..., 1)` hay bỏ qua đối số thứ hai không ⇒ **bác bỏ**: 0 cờ CLI, `replace` không tham số `count` chạy trên mọi `x in lenh_con`. **ĐẠT.** |
| **2** (§3.3 gạch 2) | `muc_nhap.md:8–10` (`docs/GOI_AGENT_DA_NEN.md:613–615`) | Có `{KET_QUA_FILE}` ⇒ `run.json` có 4 khoá `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai` (đầu `khong_chay`), điền sau `_cap_id`, trước kiểm prompt và thay chỗ giữ; lỗi chốt/probe trước `_cap_id` chưa có; không có `{KET_QUA_FILE}` ⇒ không có khoá `ket_qua_*`. Khớp `launcher.py:2814` (`chay_cac_chot`), `2826–2843` (`chay_cac_probe` ghi sổ `giai_doan="probe"` riêng không có `ket_qua_*`), `2870` (`_cap_id`), `2880–2882` (`ban_ghi.update`), `2905–2936` (kiểm prompt), `2939` (thay chỗ giữ). | Thử phản chứng: kiểm xem khi lệnh không có `{KET_QUA_FILE}` hoặc hỏng ở `chay_cac_probe` thì `ban_ghi` có rơi khoá `ket_qua_*` nào không, hoặc `prompt` đổi có chạy trước `ban_ghi.update` không ⇒ **bác bỏ**: `2882` chạy trước `2905` và chỉ chạy khi `co_kq`; nhánh `probe` (`2833–2842`) không chứa `ket_qua_*`. **ĐẠT.** |
| **3** (§3.3 gạch 3) | `muc_nhap.md:12–18` (`docs/GOI_AGENT_DA_NEN.md:617–623`) | Năm giá trị `ket_qua_trang_thai`: `khong_chay` (dừng trước khi đọc: prompt đổi, ghim lỗi, không sinh được con — ví dụ minh hoạ đúng các nhánh `2907`, `2997`, `3024` cùng mọi thoát sớm trước `3216`), `co` (tệp thường, `ket_qua_sha256` & `ket_qua_byte` của đúng lần đọc — `1248–1254`, `1281–1283`), `vang` (`FileNotFoundError` — `1267–1268`, `1284–1285`), `khong_hop_le` (không phải tệp thường: thư mục, symlink, FIFO; hoặc nền không `dir_fd` thiếu/đổi danh tính thư mục lượt, reparse point, lệch `(st_dev, st_ino)` — `1265–1282`), `khong_doc_duoc` (tệp thường mà mở/đọc lỗi — `1270`, `1286–1287`). | Thử phản chứng: kiểm từng trạng thái có bị đảo nhãn hay bỏ sót điều kiện nền Windows (`danh_tinh_truoc is None`, `FILE_ATTRIBUTE_REPARSE_POINT`, `(st_dev, st_ino)`) hoặc nhầm `FileNotFoundError` thành `khong_doc_duoc` ở nhánh `dir_fd` không ⇒ **bác bỏ**: `1267–1268` ném lại `FileNotFoundError` ra `1284` (`vang`), `1270` kiểm `S_ISREG(lstat)` trước khi trả `khong_doc_duoc`, cả 3 chốt Windows ở `1272–1279` đều nêu đủ và đúng. **ĐẠT.** |
| **4** (§3.3 gạch 4) | `muc_nhap.md:20–22` (`docs/GOI_AGENT_DA_NEN.md:625–627`) | Đọc một lần, một luồng sau `_cho_cay_chet_truoc_bam`, cùng mốc với băm `stdout.log`/`stderr.log`; phép đợi có hạn, hết hạn/bị ngắt/nền không dò được vẫn đọc tệp và `log_bam_cay_da_chet` ghi `false`; `ma_thoat` không đổi theo trạng thái tệp. Khớp `launcher.py:619–646` (`_cho_cay_chet_truoc_bam` có hạn `han`, trả `False` khi hết hạn/`None`/nền không dò), `3140–3144` (bắt `KeyboardInterrupt` đặt `log_cay_chet=False`, ghi `log_bam_cay_da_chet`), `3199` (`ma_thoat=ma_that`), `3214–3231` (`_doc_ket_qua` dùng `_doc_fd_tron` một lần một luồng ngay trước `log_bam_luc_utc` và vòng băm `stdout.log`/`stderr.log`, không đụng `ma_thoat` hay `ma`). | Thử phản chứng: kiểm xem khi `_cho_cay_chet_truoc_bam` hết hạn hay bị `KeyboardInterrupt` thì `lenh_run` có nhảy qua `if co_kq:` (`3214`) hay ghi đè `ma_thoat` khi tệp `vang`/`khong_hop_le` không ⇒ **bác bỏ**: `3142–3143` chỉ đặt cờ rồi đi tiếp tới `3214`; `ma_thoat` giữ `ma_that` (`3199`) và `return ma` (`3247`) không đọc `ket_qua_*`. **ĐẠT.** |
| **5** (§3.3 gạch 5) | `muc_nhap.md:24–33` (`docs/GOI_AGENT_DA_NEN.md:629–638`) | Ví dụ lệnh `python .claude/dev/packet_loop.py kiem-merge ... --offline-run-json <thư mục lượt>/run.json --offline-ket-qua <thư mục lượt>/ket-qua.json`; `--offline-run-json` đi cùng `--offline-stdout`, `--offline-ket-qua` hoặc cả hai (cả hai thì cả hai phải đạt); với `--offline-ket-qua`, cổng đòi `ket_qua_trang_thai == "co"`, `ket_qua_sha256` khớp băm tệp, `verdict_lop.v1` hợp lệ nội tại, `packet_id` khớp lease, `doi_tuong` là head, `ket_luan` là `approve`; P3 còn mở chuyển sang K5. Khớp `packet_loop.py:3926–3968`, `7662–7712`, `7965–7968`. | Thử phản chứng: kiểm xem đưa cả `--offline-stdout` và `--offline-ket-qua` thì cổng dùng `or` hay `and`, và P3 trong `--offline-ket-qua` có đổ vào K5 không ⇒ **bác bỏ**: `3953` (`if co["offline_stdout"]`) và `3958` (`if co["offline_ket_qua"]`) chạy độc lập liên tiếp (`and`), `3933–3936` đẩy `("offline", f["id"])` vào `p3` cho `k5()` (`3964–3968`), tên cờ khớp `7965–7968`. **ĐẠT.** |
| **6** (§7 mục 3) | `skill_nhap.md:1–4` (`.claude/skills/cross-review/SKILL.md:129–132`) | *"Khi review mã, yêu cầu reviewer ghi bản ghi `verdict_lop.v1` vào `{KET_QUA_FILE}`. Đưa `run.json` và tệp ấy cho `kiem-merge --offline-run-json <run.json> --offline-ket-qua <ket-qua.json>`. Xem mục `{KET_QUA_FILE}` của `docs/GOI_AGENT_DA_NEN.md`."* | Thử phản chứng: (a) phạm vi *"Khi review mã"* có chính xác không? **Đúng**, vì `kiem-merge` đối chiếu `doi_tuong == h` (SHA 40 hex ⇒ `loai == "ma"` theo `_vl_noi_tai`), review đặc tả/kế hoạch không đi qua `kiem-merge`; (b) có chép luật protocol/ADR không? **Không**, chỉ là hướng dẫn cú pháp + con trỏ sang `docs/GOI_AGENT_DA_NEN.md`; (c) đặt ngay sau dòng 127 (`bản chụp), chứ đừng dán cả prompt vào argv.`) có mâu thuẫn đoạn trước/sau không? **Không**, nối trực tiếp mạch bọc lệnh bằng `launcher.py run`. **ĐẠT.** |

- **Kiểm câu ngoài bảng trong cả hai tệp:** đã đọc lại toàn bộ các dòng chứa `kiem-merge`, `offline`, `verdict`, `PROMPT_FILE`, `run.json`, `KET_LUAN` trong `docs/GOI_AGENT_DA_NEN.md` và `.claude/skills/cross-review/SKILL.md` (cả bản nền `deda408` và bản nháp `out/nhap`), đồng thời kiểm mục `## agy` của `119bb69`: không có câu nào mâu thuẫn với mục/đoạn mới thêm, không có tuyên bố cũ cần xoá, và không có tên ca test đặt trong dấu nháy ngược (L12 `doc-claims-check` sạch).

---

## Đã kiểm và sạch

### 1. Bảng bằng chứng thực thi độc lập
- **Reviewed Spec Commit:** `d66c0795abeb51a43b0fbcacbe0ad3292ed9e683` · **SPEC r3 sha256:** `ac12d2135f6730f1afe5d2c39693f16006b2ed025f0412fb091bbbd8895e703a`.
- **Base SHA (`cay-kho/`):** `deda408bd3a2056063ca2eacb62d7a9d11852971` · **Tree:** `b3a0343fb3f65fcf9459c148ef1145946faf55ae`.
- **Provider / Surface / Transport:** `google_antigravity` (`model_family: gemini`) · `antigravity_cli` · `machine/local` (`Linux 6.18.64 x86_64`, `uid=1000`, `Python 3.12.14`, `ruff 0.15.15`).

| Phép đo | Lệnh (tóm tắt) | Mã thoát | Kết quả (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| Preflight băm đặc tả r3/r2, 6 tệp `bang-chung/`, HEAD/tree, đối tượng `f4b1b5a`, `119bb69` & sạch `cay-kho/` | `sha256sum SPEC.md SPEC_R2.md bang-chung/*`; `git -C cay-kho rev-parse HEAD HEAD^{tree} f4b1b5a^{commit}`; `git -C cay-kho status --porcelain --ignored`; `git -C cay-kho diff --stat deda408..119bb69` | 0 | **passed:** `SPEC.md` `ac12d213…`, `SPEC_R2.md` `cf294396…`, 6/6 tệp `bang-chung/*` khớp §8.1 từng byte; HEAD `deda408b…`, tree `b3a0343f…`, `f4b1b5ae…` hiện diện; `119bb69b…` thêm mục `## agy` (+38 dòng trước `{PROMPT_FILE}`); `cay-kho/` sạch trước và sau đo · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Hiệu lực dòng khai `ADR-0055`, `ADR-0053`, `ADR-0069`, `windows: required` | `git rev-parse --is-shallow-repository`, `git cat-file -e <L>:<adr>`, `<L>^1:<adr>`, `git rev-list --first-parent HEAD` | 0 *(parent `128` đúng luật)* | **passed:** `is-shallow=false`; `ADR-0055@d2e3052d…` và `ADR-0053@8ab10079…` đạt 3/3 phép đo hiệu lực; `tran_dung_som: ADR-0069` và `windows: required` đúng định dạng · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Đối chiếu mọi trích dẫn dòng §3, §4, §7 & `git grep` trên `deda408` | `git -C cay-kho grep -nE 'KET_QUA_FILE\|offline-ket-qua' -- docs/ .claude/skills/`; `grep -n "import gc" .claude/dev/launcher_test.py`; đọc trực tiếp mọi khoảng dòng nêu ở §3, §4, §7 | 1 *(0 dòng khớp đúng kỳ vọng)* / 0 | **passed:** 0 dòng `KET_QUA_FILE`/`offline-ket-qua` trong `docs/` và `.claude/skills/`; 0 `import gc` trong `launcher_test.py` nền; khớp `launcher.py:619–646`, `1237–1245`, `1257–1291`, `2880–2882`, `3140–3144` (trích `3141–3145`), `3214–3219`; `packet_loop.py:3926–3968`; `GOI_AGENT_DA_NEN.md:588–604, 606`; `cross-review/SKILL.md:122–127`; `ops/lease_publish.py:59–67, 394–395` · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Dựng bản nháp bằng `dung_nhap.py` trên `out/nhap` + diff & Ruff F | `python3 -I bang-chung/dung_nhap.py out/nhap`; `git -C out/nhap diff --numstat`; `git -C out/nhap diff --check`; `ruff check --select F --no-cache --output-format json` trên nền và nháp | 0 | **passed:** `dung_nhap.py` `rc=0`; `numstat`: `launcher_test.py +63/-0`, `GOI_AGENT_DA_NEN.md +34/-0`, `cross-review/SKILL.md +5/-0` (tổng 3 tệp, `+102/-0`, `git diff --check` `rc=0`); Ruff F `5→5` (`5×F841`, delta `0`) · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Mục tiêu 1 & A1–A4 trên `out/nhap` và `out/nen` (+ phản chứng nền, 9 đột biến phản chứng, GC, meta-test `r1122_*`) | `launcher_test.py --lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 1/3/10`, `chay_dot_bien()` Linux & mô phỏng Windows (`LA_WINDOWS=True`, `_CO_DIR_FD=False`), 2 đột biến nền vs 5 ca `r1695_*`, 9 đột biến phản chứng, kiểm thông điệp `TinHieuChotCa` & trạng thái `gc`, `r1122_*`, `_dot_bien_du_san` | 0 *(nền A1 `2`, A3 `1` đúng kỳ vọng)* | **passed:** nền A1 `rc=2` (`khop 0 ca`); nháp A1 `--lan 3` ⇒ `3/3 qua` (`rc=0`); 2 đột biến nền vs 5 ca `r1695_*` ⇒ sống `SAI giet 0/5` `(2, 0)`; A2 Linux 4/4 `OK giet 1/1` (`TinHieuChotCa`, `(0, 0)`: bỏ try rò ở `nem=True`, bỏ đóng & `except BaseException` rò ở `nem=False`, đóng trước đọc ⇒ `OSError(9, 'Bad file descriptor')` ở `nem=False`); A3 (`r1806_bo_dong_trong_finally`, `--lan 10`) ⇒ `0/10 qua, 10 hong` (`rc=1`); A4 mô phỏng Windows: ca `qua`, 4 đột biến có thẻ `posix` ⇒ `(0, 4)` `KHONG DO DUOC` kèm lý do, gỡ thẻ `posix` 1 đột biến ⇒ `SAI (1, 0)`; `gc` khôi phục `True→True` (cả khi qua lẫn khi 4 đột biến làm đỏ) và `False→False`; phản chứng bổ sung giết **8/9** (`adv_raw_os_close`, `adv_except_Exception`, `adv_except_Exception_plus_after`, `adv_swallow_KI`, `adv_close_before_os_close`, `adv_skip_doc`, `adv_close_only_sets_flag_no_os_close`, `adv_del_only_no_try_finally` đều `OK giet 1/1`; chỉ `adv_except_KI_plus_after` sống); `r1122_*` `2/2 qua`; `_dot_bien_du_san(905, 19) == True` · `failed: 0`, `skipped: 0`, `not_run: 0` |
| D1, S1, 35 đột biến tác giả, đột biến cấu trúc & diễn đạt đúng tự đặt, S2 (`doctrine-scan`) & `doc-claims-check` | `python3 -I bang-chung/kiem_tai_lieu.py out/nen` & `out/nhap`; `python3 -I bang-chung/dot_bien_tai_lieu.py out/nhap`; 25+ biến thể tự đặt (cả trên `119bb69`); `packet_loop.py doctrine-scan --root … --path …/docs/GOI_AGENT_DA_NEN.md` (+ 2 đột biến 14 từ protocol); `scripts/tl.py doc-claims-check --strict --json` | 0 *(nền D1/S1 `1`, đột biến S2 `6` đúng kỳ vọng)* | **passed:** nền `kiem_tai_lieu.py` `rc=1` (`D1 DO`, `S1 DO`); nháp `rc=0` (`D1 DAT`, `S1 DAT`); `dot_bien_tai_lieu.py` **`35/35` đúng màu** (`rc=0`); 13 biến thể diễn đạt/Markdown đúng (gồm trên `119bb69`) ⇒ `DAT`, 12 đột biến cấu trúc ⇒ `DO`; S2 nền & nháp `rc=0` (`doctrine-scan: sạch — đã quét 13 tệp, 0 chỗ chép doctrine`), chèn 14 từ §1 protocol vào mục mới ⇒ `rc=6` (`[chep-protocol]`), vào đoạn skill mới ⇒ `rc=6` (`[chep-protocol]`); `doc-claims-check --strict --json` nền & nháp `rc=0, ok=true, flags=[], files_scanned=136` · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Phân loại `review_class`, Windows M3, M9 & đối chiếu §12 với `verdict_lop_1695/` + tag lưu trữ | `ops/lease_publish._tinh_lop_tu_write_set`, `packet_loop._phan_loai_windows`, `packet_loop._cham_m9` (trên commit tạm `out/nhap`), so từng byte 8 tệp `verdict_lop_1695/*.json` với tag `luu-tru/wp1695-r4-lease-hoso` | 0 | **passed:** cả 3 đường dẫn `write_set` ⇒ `sensitive` qua nhánh mặc định fail-closed; `_phan_loai_windows == "required"`; `_cham_m9 == True`; 8/8 tệp `verdict_lop_1695/*.json` khớp từng byte với tag (`0` diff), bộ đếm `ADR-0069` Q4 (chỉ lượt khác `approve`) và kế thừa Q3 ở §12 khớp 100% · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Kiểm bản ghi `out/dac_ta-3.json` với tiền nhiệm `dac_ta-2.json` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-3.json --truoc dac_ta-2.json` | 0 | **passed:** `kiem-verdict HỢP LỆ: K4-KET-QUA-TAI-LIEU-VA-M07 dac_ta-3 ket_luan=approve` · `failed: 0`, `skipped: 0`, `not_run: 0` |

### 2. Các phần của đặc tả đã kiểm và sạch (kèm ghi nhận biên kỹ thuật)
- **Định danh, dòng khai trần, L5, §4–§6, §9–§14:** đầy đủ `packet_id`, `revision: 3`, ba dòng khai `ADR-0055`, `ADR-0053`, `ADR-0069`, `windows: required`; mọi con số có thời điểm đo (L5) và cảnh báo drift `119bb69`; `write_set` 3 tệp khớp 1–1 với §7 (L2), kích thước nháp `+102` dòng trên 3 tệp nằm sâu dưới trần `ADR-0053` (`≤6` tệp / `≤450` dòng thêm), không khối `nang_tran`, không ngân sách mềm; `luat_dung` dẫn đúng tên nguồn theo L7, E1–E3 đủ trường mang theo của `ADR-0067`, M3(c) giới hạn đúng trong `write_set`, mọi câu nhắc chủ kho ở §11/§13 gắn `(E2)`; §12 đếm và kế thừa Q3/Q4 chính xác 100%; §14 khai trung thực giới hạn máy và phần chưa đo.
- **Mục tiêu 1 & A1–A4 (`ca_nhap.py` + 4 đột biến `r1806_*`):** ca chạy ổn định trên Linux và mô phỏng Windows (`qua`, không `BO QUA` nên tương thích K6), giết 4/4 đột biến bằng `TinHieuChotCa` (0 tín dụng giả), không thể xanh nhờ `__del__` (A3 10/10 đỏ), khôi phục `gc` và đóng fd sót trong `finally`. *(Ghi nhận biên kỹ thuật, không phải finding: đột biến giả định `except KeyboardInterrupt: dfd_kq.dong(); raise` kèm `dfd_kq.dong()` sau khối vẫn sống vì ca chỉ tiêm `KeyboardInterrupt`, nhưng mọi đột biến thực tế — bỏ `try/finally`, `finally: pass`, `except BaseException:` bỏ đường thường, `except Exception:` + đóng sau, `os.close` trần, chỉ đặt `da_dong` không đóng fd, `del dfd_kq`, đóng trước đọc, nuốt `KeyboardInterrupt`, bỏ gọi `_doc_ket_qua` — đều bị giết 1/1.)*
- **Mục tiêu 2–3, D1/S1/R1/S2 & `bang-chung/`:** toàn bộ 6 tệp trong `bang-chung/` tái lập được đầy đủ; D1/S1 qua 35/35 đột biến tác giả cộng 25 biến thể tự đặt (cả trên nền `119bb69`); R1 xác minh sạch 6/6 hàng §8.3 và toàn văn ngoài bảng; S2 `doctrine-scan` sạch (13 tệp) và đỏ `rc=6` khi chèn 14 từ protocol vào bất kỳ phần nào trong hai phần mới. *(Ghi nhận biên kỹ thuật, không phải finding: theo đúng quy tắc CommonMark, nếu riêng dòng đóng ` ``` ` của khối ví dụ trong mục mới bị xoá mất — hoặc đóng sai bằng ` ~~~ ` — ngay trước các mục kế tiếp của `docs/GOI_AGENT_DA_NEN.md`, khối rào mở sẽ khớp với dòng đóng ` ``` ` trần của mục `## Chạy bộ phản chứng` (vì dòng mở ```` ```bash ```` có chuỗi thông tin không đóng rào) nên `khoi()` không phát `("loi", "rao")` và `d1()` trả `True` trong khi bốn mục sau bị nuốt vào khối mã; ngược lại nếu rào mở kéo tới EOF thì `d1()` trả `False`. Đây là tính chất cố hữu của cú pháp rào CommonMark trên tệp nhiều mục; khi review mã ứng viên, R1 §8.3 hàng 5 và đọc diff sẽ bắt ngay vì đoạn giải thích sau khối mã cùng `### Neo theo *kho*` bị nuốt vào khối mã.)*

---

## Không đo được
- **Đối tượng commit đặc tả `d66c0795abeb51a43b0fbcacbe0ad3292ed9e683` và các URL GitHub / trạng thái remote:** `cay-kho/` là bản clone cục bộ tại nền `deda408` nên không chứa commit đặc tả `d66c0795…`; phiên review chỉ đọc cục bộ, không gọi dịch vụ mạng theo quy tắc nên các URL Issue/comment (#1806 `-7881326624`, `-7881326718`, `-7881326831`, `-7881976317`; #1695 M8/Q1), commit lịch sử `0e4deae`/`ccc08455…` và kiểm `ai-dang-giu` live trên remote là `not_measured`.
- **Thực thi thật trên Windows (`ADR-0060` M3):** môi trường review là Linux (`x86_64`, `uid=1000`), chưa có ứng viên mã; nhánh không `dir_fd` của `ca_nhap.py` và 4 đột biến `r1806_*` mới đo qua mô phỏng (`LA_WINDOWS=True`, `m._CO_DIR_FD=False`), chưa đo trên máy Windows thật.
- **Trọn bộ `scripts/tl.py --selftest`, `launcher_test.py` trọn suite, `launcher_test.py --dot-bien` trọn bộ và `full_mutant_audit` M9:** chưa chạy trọn trong lượt review đặc tả này (`not_run`); chỉ chạy mục tiêu cho `r1806_dong_fd_khi_doc_kq_nem`, 5 ca `r1695_*`, 2 meta-test `r1122_*`, 4 đột biến `r1806_*`, 9 đột biến phản chứng, `kiem_tai_lieu.py`, `dot_bien_tai_lieu.py`, `doctrine-scan`, `doc-claims-check` và Ruff F.

---

## Phụ lục: bản ghi `verdict_lop.v1` (`ADR-0069` Q5)

Khớp nguyên văn tệp `out/dac_ta-3.json` (đã qua `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-3.json --truoc dac_ta-2.json`, `rc=0`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-KET-QUA-TAI-LIEU-VA-M07",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "ac12d2135f6730f1afe5d2c39693f16006b2ed025f0412fb091bbbd8895e703a",
  "luc": "2026-12-20T07:05:46Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [
    {
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r3 bỏ hẳn D2 (regex cực tính gây đỏ oan/xanh giả ở r2) và tách rõ phạm vi: D1/S1 (kiem_tai_lieu.py) chỉ đo cấu trúc Markdown ATX và tên kỹ thuật nguyên vẹn, R1 (§8.3) giao reviewer đối chiếu nghĩa từng hàng kèm phản chứng, §14 khai rõ giới hạn máy; bang-chung/ bổ sung đủ 6 tệp (thêm skill_nhap.md và dung_nhap.py, 6/6 khớp sha256 §8.1). Tự đo trên bản sao trong out/ (dung_nhap.py tạo diff sạch +63/+34/+5 = +102, git diff --check rc=0): kiem_tai_lieu.py đỏ trên nền (D1 DO, S1 DO, rc=1) và xanh trên nháp (D1 DAT, S1 DAT, rc=0); 35/35 đột biến tác giả (dot_bien_tai_lieu.py: D1 22 đỏ + 3 xanh, S1 8 đỏ + 2 xanh) đúng màu (rc=0); 13 biến thể diễn đạt/Markdown đúng tự đặt (rào ~~~/bash/4 dấu, bỏ dấu huyền nhãn, đảo thứ tự 5 gạch, viết lại toàn văn, câu phủ định tiếng Việt FP1-FP4 của r2, CRLF, tiêu đề cấp 4, --co=gia-tri, áp trên 119bb69) đều DAT, 12 đột biến cấu trúc tự đặt (rào mở không đóng tới EOF, rào đóng ngắn hơn, khoá chỉ trong mã, hỏng hậu tố, cờ ngoài mã, thêm gạch thứ 6, bọc đậm/lẻ huyền nhãn, chen/dời mục, sai loại khối S1) đều DO; R1 đối chiếu đủ 6/6 hàng §8.3 (muc_nhap.md dòng 3-6, 8-10, 12-18, 20-22, 24-33 và skill_nhap.md dòng 1-4) khớp 100% mã launcher.py và packet_loop.py, không mâu thuẫn ngoài bảng."
    },
    {
      "finding_id_truoc": "S05",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Tự đối chiếu toàn bộ SPEC.md (252 dòng) với soan-spec L7, ADR-0060 M3(c), ADR-0067 và ADR-0069 Q2-Q4: (1) §10 dòng 210 bỏ hoàn toàn con số ngưỡng 'lần ba'/'lần năm', chỉ dẫn bằng tên nguồn 'protocol §12, ADR-0053, ADR-0055 và ADR-0069 Q2 (trần), Q3 (thu hẹp hoặc tách), Q4 (lớp lặp)', đúng L7 và ADR-0069 Q2; (2) §10 dòng 213 thu hẹp điều kiện E2 Windows về đúng 'ca đỏ thuộc tệp trong write_set theo ADR-0060 M3(c)' (và ghi chính xác 'thiếu quyền mở Issue mới khi tách theo Q3' theo ADR-0069 Q3); (3) quét toàn lớp trên cả 252 dòng: mọi câu nhắc chủ kho ở §11 (dòng 221) và §13 (dòng 244) đều gắn mã (E2), §9 không ngân sách mềm và không khối nang_tran, E1-E3 đủ phần bắt buộc mang theo theo bảng ADR-0067, §12 chỉ giữ sổ đếm kế thừa theo L4 và khớp 100% với 8 tệp verdict_lop_1695/ (0 diff với tag luu-tru/wp1695-r4-lease-hoso) cùng dac_ta-2.json."
    }
  ]
}
```
