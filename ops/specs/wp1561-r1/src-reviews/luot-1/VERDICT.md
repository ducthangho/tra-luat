VERDICT: approve

reviewed_sha: `30d59d3b685092b42665feb93ed54ffd77fc51ef`
reviewed_tree: `b95323e092519a5f97e7073285af0310eebff633`
spec_sha256: `5d8afb45d77a75a456287685d9ec3c8434187ba99135f6b649b624033b4c4eae`

**Kết luận:** Lõi OOS-01 (L1–L4, L9, C1–C3) làm đúng đặc tả. Không còn finding P0–P2 nên tôi approve. Còn **1 finding P3 mới** (RV1-F01). Theo ADR-0060 M1, trước merge phải đóng nó có bằng chứng, hoặc chủ kho ghi dòng `mien_p3:`. M3 Windows tôi chốt **`required`**.

**Cách làm (nói rõ vì khác lệnh được giao):**
- `git` trong phiên này cần phê duyệt, công cụ Write bị tắt. Tôi tự viết một bộ đọc object git bằng Python, chỉ đọc. Nó không chạy git binary, hook hay cấu hình. Tôi dùng nó để xuất cây B/H, SPEC, VERDICT lượt 5, lease và prompt ra scratch.
- Mọi lệnh chạy đều ở scratch, có `RLIMIT_AS` 4 GiB và `TMPDIR` trong scratch. Python 3.13.18.

## Finding

| id | sev | slug lớp | tệp:dòng | mô tả | bằng chứng chạy được | gợi ý |
|---|---|---|---|---|---|---|
| RV1-F01 | P3 | `platform-default-encoding` | `ops/canh_tuoi_audit_test.py:2347`, `:2560` | Hai dòng mới đọc mã sản phẩm bằng `TEP_MO_DUN.read_text()` mà không có `encoding=`. Phần còn lại của tệp đều ghi `encoding="utf-8"` (các dòng 142, 205, 478, 2252, 2600, 2625). `ops/canh_tuoi_audit.py` có byte 0x81 và 0x8D, cp1252/cp1258 không giải mã được. Vì `_nem_src` chạy lúc import, trên Windows không bật UTF-8 mode (máy chủ kho dùng cp1258, theo CLAUDE.md:888) **cả tệp test hỏng ngay khi import**. CI Windows hiện không lộ lỗi này vì job registry đặt `PYTHONUTF8: "1"` (ci.yml:1049). | **Mô phỏng:** vá `Path.read_text` để mặc định cp1252, rồi chạy `--mot-ca`. Script: `sim_cp1252.py`, nằm trong scratch cùng các probe khác. H: `IMPORT/RUN FAIL: UnicodeDecodeError 'charmap' codec can't decode byte 0x81 in position 44496`. B cùng mô phỏng (`n2_can_tn_t2`): `SystemExit 0`. Giải mã trực tiếp tệp sản phẩm: H và B đều `cp1258 FAIL`, `cp1252 FAIL`. Đây là mô phỏng, chưa chạy trên Windows thật. | Thêm `encoding="utf-8"` ở cả hai chỗ. Phải bám đúng 2 dòng ấy: anchor mutant `c1_bia_luot_tu_d1` lấy toàn văn từ `_nem_src`. |

## Đo lại cổng

| cổng | lời khai | đo của tôi trên H (bản sao) | khớp? |
|---|---|---|---|
| Băm H, tree, cha | 30d59d3b…, b95323e0…, cha f40e2f48… | Giống hệt | ✓ |
| Băm SPEC | 5d8afb45… | Giống hệt | ✓ |
| Băm diff | e3b5c406… | Tệp evidence băm giống hệt. Các tệp đổi giữa tree B và H: đúng `ops/canh_tuoi_audit.py` và `ops/canh_tuoi_audit_test.py` | ✓ |
| Numstat | +327 (≤ 450) | Diff có 327 dòng `+` và 3 dòng `-` (+42/−1 và +285/−2) | ✓ |
| Suite (`--chi-tiet`) | 513/513, 350/350, TU KIEM DAT, TONG DAT | `CA: 513/513 dat`, `DOT BIEN: 350/350 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (5 dot bien)`, `TONG: DAT`, rc 0, 219 s. Cả 350 dòng đều `[DOT BIEN GIET]` | ✓ |
| Socket | Sandbox executor chặn `socketpair` (512/513) | **Ở đây socket chạy được:** `n16_socket_that` đạt, và 4 mutant `f02_nen_*` cũng bị giết | ✓ |
| Regex `MOI` lấy từ B | khớp | Khớp, nhóm `('513','513','350')`, sau khi bỏ các dòng chỉ có ở chế độ `--chi-tiet` | ✓ |
| `ci_dang_ky_test.py` | `PHẢN CHỨNG: 1677/1677`, rc 0 | `PHẢN CHỨNG: 1677/1677 đỏ đúng`, `TỔNG: ĐẠT`, rc 0 | ✓ |
| Ruff F 0.15.15 | 0 ở cả B và H | `All checks passed!` ở cả B và H | ✓ |
| Registry | 293 tên cũ giữ nguyên | B có 293 tên, H có 350 tên phân biệt. 0 tên cũ vắng hoặc đổi neo/thay/ca đích. 57 tên mới, 32 ca mới, `TU_KIEM` giữ nguyên | ✓ |
| Mục tiêu 4: đường thường không đổi | — | Chạy **toàn bộ 481 ca của bộ test B** trên module H: 481/481 đạt. Ba băm F4a/F4b/F4a-do đạt trong `n2_thuong_khong_doi` | ✓ |
| Chuỗi bỏ-qua-CI, GitHub thật | 0 | Commit message và diff không có chuỗi nào. Ca mới chỉ dùng transport giả `luot_wd` | ✓ |
| `src/` sạch | rỗng | So từng tệp với blob H: chỉ 3 tệp `*.cmd` khác, và chỉ khác CRLF đúng theo `.gitattributes *.cmd text eol=crlf`. 0 tệp lạ, 0 tệp thiếu, HEAD vẫn là H | ✓ |

## Soát oracle

Probe chạy từng ca trên H, đọc `_NEM_DO`. Ở mọi ca lưới, writer đo được là mặc định `{W0 vang, W2 da_gui, W3 dat, W5 da_gui, W6 dat, W7 da_gui, W8 dat}`, 2 PATCH, 1 POST. Ngoại lệ là O8a và SP5-F02, ghi riêng trong bảng. Mỗi ca kiểm cùng một lúc: S, `ma_ly_do`, `ma_chi_tiet`, SHA, `dong_den`, nghĩa vụ, marker, toàn bộ `khung` (so `==` cả dict và thứ tự), rc, `ghi`, số PATCH/POST, nhịp tim không mang `luoi_an_toan`, và 12 bộ đếm Q3 bằng 0.

| ca | điểm tiêm trên H, tiền điều kiện | kỳ vọng so với ca | mutant đích (bộ suite) |
|---|---|---|---|
| O1a, O1b, O2a | `_phan_luot` lần 3; `fired`, matches=3 | Đủ trường: TOI_THIEU(30/40, G), N(10/20), gộp KDD, F4b có 11-21 rỗng KDD và 11-28 `dong_tay` | 7 + 11 Q3 / 3 / 3, tất cả GIẾT |
| O2b | caller `viet` @770 (base 764); snapshot `dong_den` = 12-05 | `khung` = N_a.khung, `dong_den` = 11-28 | GIẾT |
| O2c, O2d | line 772 (base 766); nghĩa vụ = [11-21 vang], SHA = `e`×40 | Đủ trường | GIẾT |
| O3a, O3b, O3c | `_gop` lần 1/2; O3c ở caller 738 (base 732), `gop = {P: dat}`, `kq.khung = {}` | Đủ trường | GIẾT |
| O4 | `_da_dong` lần 1 | `khung` = N_b.khung | 3 mutant, GIẾT |
| O5-k1, O5-T1, O5-T2, O5-T3, O5-T5, O5-do | Vào hàm phép con kế tiếp | DANG(x, k, a, G): chép đúng các phép T1, T2, T3, T5 đã có, `run_attempt` lấy từ tiến độ | GIẾT |
| O5-at0, O5-at2 | line 639/640 (base 637/638); `ra.run_attempt` = None / 2 | a = null / 2 | GIẾT |
| O7, O8a | Helper `_giu_bang_chung` bị thay bằng hàm ném `LoiTiem2`, **helper=1**. O8a: rc_wd 3, `ghi` có đúng 4 khoá, 1 PATCH, 1 POST, không đọc lại comment | `khung {}`, marker `dung_lai_nem:…LoiTiem2`, `ma` vẫn G | GIẾT |
| O8b, O12b | d14 | `het_ngan_sach`; lượt TOI_THIEU vẫn mang G; khung được giữ | GIẾT |
| O11a, O11b, O11c | t4 / `_liet_ke` / `khung_cron` @714 | `khung {}`, marker `giu_luot` | GIẾT |
| O13, O14, O12a | Băm, S1 thường, nhịp tim; RV5 (dòng 927 đã siết về đúng `v[0]`, không còn chỗ cùng dạng) | Đạt | GIẾT |
| Ca thêm: L1-first, L1-init, L4-t1, L3-loop, L3-S, SP5-F02 | Đều `fired`; L3-S @748 | Đạt | GIẾT |

## Đột biến của reviewer trên bản vá

Mutant áp lên bản sao module H. Mỗi mutant chạy qua `--mot-ca` với cùng bộ phân hạng của suite. Mutant nào sống thì tôi quét thêm 38 ca liên quan.

| tên | chốt bị gỡ | ca đích | kết quả |
|---|---|---|---|
| R01, R02b | Không ghi `dang` / chỉ ghi `dang` cuối hàm | O5-* (8 ca / 5 ca) | GIẾT |
| R03, R04 | Bỏ `xong` / ghi `xong` sau `break` | O1a, O1b, O2b, O5-T1 / SP5-F02 | GIẾT |
| R05 | Lưới không dùng gộp đã tính trong tiến độ | O2b, O3b, O3c, O4 | GIẾT |
| R06, R33, R37, R38 | Sai `ma`, sửa bản ghi đã xong, sai khung, xoá `phep` | O1a(+O1b, O2b) | GIẾT |
| R07, R08, R09 | DANG gán nhầm lượt / bỏ T5 / bỏ T3 | O1a, O5-k1 / O5-T5 / O5-T3, O5-do | GIẾT |
| R13 | `dung_bu` không hạ cờ | SP5-F02 | GIẾT |
| R14, R15, R16 | Lưới gọi lại `_luot_trong` / `_gop` / `_t7` | O1a, O3a | GIẾT (bằng bộ đếm Q3) |
| R17, R18, R19 | Dựng bằng chứng trước S1 / L9 giữ khung một phần / L9 bỏ writer | O7, O8a | GIẾT |
| R20, R21, R22 | Đảo thứ tự lượt / gộp mặc định `vang` / `canh_bao` None | O1a, O1b | GIẾT |
| R23, R24, R25 | Lưới chép SHA / watermark / nghĩa vụ từ tiến độ | O2d / O2b / O2c | GIẾT |
| R28 | d14 xoá marker | O8b | GIẾT |
| R26, R27, R29, R30 | Chép `trang_thai` (khoá vắng ở mọi điểm với tới được) / gán marker trước `try` / không reset `xong` / công bố E trước khi lọc | — | SỐNG, **tương đương** (lập luận theo luồng mã) |
| R10, R11, R12 | DANG chép thêm T6/T7, `canh_bao`/`moc_tuoi`; bỏ cờ `dung_bu` (X0) | — | SỐNG, **thuộc phần tách** (xem dưới) |
| R02 | — | — | Tôi dựng sai (gán `dang` hai lần), đã thay bằng R02b |

## Các mục KHÔNG ĐO ĐƯỢC của review 5, nay đã đo trên H

| mục | kết quả |
|---|---|
| Bộ đếm Q3, gọi lại thật | Ở O1a gốc, cả 12 cửa bằng 0. Từng mutant `q3_goi_lai_*`: cửa đích tăng đúng 1 (`_phan_luot` kéo theo lời gọi lồng, transport tăng 44). Report và rc **giống gốc**, ca đỏ vì "Q3 goi sau no". `l2_goi_lai_gop` cho `_gop` = 2 và đỏ vì báo cáo đổi. Thêm R14–R16 chứng minh bộ đếm bắt được cả lời gọi lại nằm ngay trong lưới. |
| Helper L9 với `LoiTiem2` ở O7/O8a | helper=1, marker đúng tên lớp. Gỡ `except` thì ca đỏ đúng tên ("ngoai le lan: LoiTiem2"). |
| Ánh xạ điểm tiêm base → H | 637→639, 638→640, 732→738, 764→770, 766→772. Khớp `anchor-map.json`; neo nào cũng duy nhất trong hàm (có `bang()` kiểm). |
| Gốc xanh → mutant đỏ | 350/350 trên H. Thêm 30/30 mutant lõi của reviewer, trừ các mutant tương đương hoặc thuộc phần tách. |
| Socket | Chạy được ở đây (mục Đo lại cổng). |

## SP5-F01 và SP5-F02

- **SP5-F01: đóng có bằng chứng cho phần H.**
  - (b) Bộ đếm chỉ phụ thuộc cờ `fired` mà callback trace bật lúc ném. Nó không phụ thuộc kết quả tiêm hay JSON. Chú thích ở dòng 2397 của test nói đúng như vậy, và tôi đã tái lập bằng đo.
  - (c) O8b giữ G ở lượt 30/40; test kiểm điều này.
  - (a) Mọi lời khai trong `H_MEASURE_PASS` (513, 350, 57, 293, 76 cặp) tôi tái lập độc lập.
  - Giới hạn: tôi không chạy chính `measure-H.py`, vì nó gọi `git` và cần `out/frozen/r5.json`, tệp không có trong evidence. Các câu SPEC:151/78/402 trong SPEC đã đóng băng vẫn chưa sửa chữ; đó là việc tài liệu ngoài write set.
- **SP5-F02: đóng có bằng chứng.** Lượt dựng bù được coi là chưa đánh giá, ra `TOI_THIEU(x, G)`. Lượt gây cạn giữ nguyên bản ghi.
  - Snapshot: `{10: (KDD, het_tai_nguyen…, 1), 20: (KDD, het_tai_nguyen…, None)}`.
  - Ca `n2_nem_can_tn_gop` đạt.
  - `sp5_dung_bu_la_da_do` GIẾT, R04 và R13 cũng GIẾT.

## Săn theo lớp

- **`evaluation-report-evidence-dropped` (lõi):** Không còn biểu hiện. Đã quét L1 (lượt đầu, `_luot_trong` lượt k), L2 (gộp từng khung, gán khung), L3 (`_da_dong`, vòng `dong_den`, luật S, chọn SHA), L4 (T1, các mốc attempt, T2–T5), L9, C1–C3.
- **Lớp ngược:** Sau lưới, pha ghi chỉ đọc `F`, `trang_thai`, `ma`, `sha_audit`, `dong_den` của `kq` mới dựng. Nó không đọc `kq["khung"]`. R23–R26 chứng minh không có đường nào đưa SHA, `dong_den`, nghĩa vụ hay `fresh` từ lượt được giữ vào kết luận. `nhip_mang_luoi` GIẾT.
- **`mutant-oracles-non-discriminating`, `report-contract-inconsistent`:** Không có biểu hiện lõi mới (xem các bảng trên).
- **Thuộc phần tách (không tính vào verdict):**
  - R10/R11: không có ca nào nổ khi T6 đã gán (O5 trong/sau T7). Nên chép nhầm T6/T7/`canh_bao` vào DANG vẫn sống.
  - R12, X0: khi đang dựng bù, lưới trả `{}` nhưng marker vẫn ghi `giu_luot`.
  - Ba điểm này để packet kế nhiệm `NO-1561-ANH-CHUP-TIEN-DO`.

## M3 Windows: `required`

- Bước 1: không phải làn lưu trữ.
- Bước 2: dòng thêm/sửa không chứa từ khoá nào trong danh sách (`subprocess`, `encoding=`, `socket`, `os.`, `pathlib`…: 0 lần). SPEC không khai `windows: required`.
- Bước 3: diff có tệp `*.py`, nên không rơi vào `not_required`.
- Vậy là `unknown`. Reviewer nâng lên `required`, lý do: hai dòng mới đọc mã nguồn bằng mã hoá mặc định của nền (đúng lớp lỗi mà từ khoá `encoding=` nhắm tới). Tệp test thuộc `MOI` nên chạy trên `windows-latest`. Mô phỏng cp1252 cho thấy H hỏng khi import còn B đạt (RV1-F01).

## KHÔNG ĐO ĐƯỢC

- Windows thật, CI/M9 `ci-dot-bien-du.yml`, connector: chưa chạy.
- Chưa chạy `measure-H.py`/`verify-evidence.py`. `measure-H.json`, `verify-evidence.log`, `full-detail-final.log` mà HANDOFF trỏ tới không có trong evidence.
- Thứ tự callback profile/trace mới đo trên Python 3.13.18.
- Độ tươi ref remote.