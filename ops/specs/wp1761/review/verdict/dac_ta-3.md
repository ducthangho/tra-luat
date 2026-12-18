verdict: changes_requested
reviewed: SPEC.md sha256 98072f3f0ed8b33cd44a63a77bd0c8ddfdaa13607b92d8e624fc85d9e096751c · base 0f784131b83d3d4e15b47ffed9690677773d1beb
windows: not_required — M3 bước 3, cho PR đặc tả #1762 tại head `310037de` (bốn tệp, cùng 0 dòng xoá: `ops/specs/wp1761.md` +391, `ops/specs/wp1761/review/verdict/dac_ta-2.md` +1198, `ops/specs/wp1761/review/verdict_lop/dac_ta-1.json` +135, `ops/specs/wp1761/review/verdict_lop/dac_ta-2.json` +156). Xét theo thứ tự: bước 1 không khớp (làn lưu trữ M8 chỉ gồm `ops/reviews/**`, `ops/land/**`, không gồm `ops/specs/**`); bước 2 không khớp (không đường dẫn nào trong danh sách; diff không có tệp mã `*.py`/`*.ps1`/`*.sh`/`*.yml` nên quy tắc token không áp — `*.md` bị loại tường minh, hai `.json` là bản ghi thụ động; SPEC.md có 0 dòng chứa `windows`); bước 3 khớp (hai `*.md` và hai `.json`, cả bốn trong `ops/specs/**`, không thuộc `*.py`/`*.ps1`/`*.sh`/`*.cmd`/`*.bat`). Diff mã về sau (`ops/ci_provenance_test.py`, là `*.py`) không thuộc bước 3; reviewer mã phải chốt ở bước 2 hoặc bước 4 trên dòng thêm thật.

# wp1761 r3 · review đặc tả dac_ta/3 · sensitive

r3 vá đúng mọi biểu hiện mà lượt 2 đã đo:

- Cả mười biến thể săn F1, F2, F4, F9 của `dac_ta/2` nay chết ở ca viết theo chữ r3.
- N6(b) mới chặn đủ bảy dạng của H9 lượt 2.
- Bảng E6 15 nhánh đo lại khớp 15/15 dòng, từng ô.

Mọi lời khai có số đo được đều khớp: blob, ba dòng khai, `review_class`, khối YAML 22 mục, bảng nền N7 22 × 28, và các lời khai ở §0, §0a, §1, §10. Riêng hai câu suy luận ở §6.1 thì sai khi đo.

Nhưng chính bản vá DT1-F5 sinh lỗi mới, và lỗi ấy chặn nghiệm thu. r3 thay E2 bằng "cột CLI của bảng E6" và bỏ liệt kê riêng. E6 lại lấy MỘT fixture cho mỗi dòng trả, nên 15 fixture chỉ cho 14 cặp (trạng thái, lý do) và mất cặp `not_measured`/`che_do_khong_xac_dinh` mà E2 r2 có. Phản chứng `v_dup_che_do` của danh sách đóng điều kiện đúng theo lý do ấy.

Mô phỏng c124 theo chữ r3 cho `v_dup_che_do` sống (rc 0), và 28/28 ca cũ cũng xanh với bản này. Vậy N1 đỏ theo cấu tạo: yêu cầu "c124 lặp đủ 15 nhánh của E6" mâu thuẫn với N1 trên danh sách đóng 22 mục. Theo chữ r2, cùng bản chết ở `c124.1`. Đây là P2.

**Gốc chung.** §6.1 khẳng định thuộc tính mà các ca F4, F9 đo "do dòng dựng khối quyết định", và E2 suy rằng tập trạng thái in dòng CLI "là đúng cột CLI của bảng E6". Cả hai sai khi đo. Bốn dòng trả 496, 511, 515 và 680 mang nhiều lý do. Một đột biến chỉ một điều kiện theo lý do, đặt ở đúng dòng ấy hay ở dòng in của `main`, lọt ca r3 tương ứng:

- c124 (F4): `v_dup_che_do` của danh sách đóng, và bốn biến thể theo `job_khong_xac_dinh`, `tap_jobs_khong_du`, `job_khac_run_hoac_attempt`, `d_job_yaml_khong_duy_nhat`.
- c121/c122 (F1/F2): băm rỗng hay `sha256 = 1` chỉ khi dòng 515 ra `che_do_khong_xac_dinh`.
- c129 (F9): bỏ khoá chỉ ở lý do `job_khong_xac_dinh` của dòng 680. Ở dòng 511, bỏ khoá chỉ ở lý do `che_do_khong_xac_dinh` thì c106 chết rc 4, đúng triệu chứng của nợ F9.

Các biến thể này đều xanh trên 28/28 ca cũ, trừ bản 511 làm c106 rc 4. Vá chung một chỗ là đủ: đổi trục của E6 từ "dòng trả" sang "loại khối" (dòng, lý do) có fixture.

N6(b) theo danh sách cho phép chặn đủ bảy dạng cũ, nhưng chỉ xét LOẠI câu lệnh và tên ĐÍCH. Bảy dạng mới gán lại hay sửa tên cấp đầu cũ từ BIỂU THỨC nằm bên trong câu lệnh được phép: walrus, lời gọi ở vế phải, thân lớp, giá trị mặc định, chú thích, phần tử chèn. Phép so không gian tên sau khi nạp bắt đủ 14 dạng.

Kết quả là 4 finding mở, đều mang sang từ lượt 2: 1 P2 (DT1-F5, VÁ SINH LỖI MỚI) và 3 P3 (DT1-F8, DT1-F10, DT2-F1, VÁ HỜ). Số finding mở P0/P1/P2/P3 là **0/0/1/3**, nên theo ADR-0060 M1 lượt này là `changes_requested`. Mọi đề xuất sửa chỉ sửa chữ của yêu cầu ca và nghiệm thu, không thêm phản chứng bắt buộc.

Hệ quả ADR-0069 (chi tiết ở cuối BẢNG LỚP):

- r3 là revision thứ ba đã qua review, tức revision cuối theo trần Q2. Cần thêm revision thì đi đường Q3, thu hẹp hoặc tách.
- Ba lớp kế thừa lên lần 4; mỗi lớp cần một mục sổ `xet_lai_cach_lam` mới neo `(dac_ta, 3)`.
- Tỷ lệ hội tụ của chuyển tiếp này là 0/4.

**Giới hạn và độc lập.** Reviewer là Claude (Opus 5.5) chạy trong Claude Code. Tác giả các commit từ `237cb5d` tới `310037de` ghi là "Claude", tức cùng họ model, nên lượt này không phải `cross_approved`. SPEC §1 dẫn phiên `session_015GtxrZCgKfxHYynpDrR8E2`, và siêu dữ liệu phiên của lượt review này mang cùng ID ấy. Ngữ cảnh lượt này bắt đầu từ PROMPT.md và không chứa phần soạn đặc tả, nhưng ID phiên không chứng minh được độc lập (INV-06).

Về sandbox:

- Reviewer chỉ đọc `cay-kho/` và chạy Python với `-B`. `TMPDIR` cùng mọi bản biến thể nằm ở thư mục tạm ngoài clone.
- `git status --porcelain --ignored` trong `cay-kho/` cho 0 dòng trước và sau mọi phép đo.
- Không đổi cấu hình git, không fetch vào clone; `git ls-remote` chỉ đọc. Không phép đo nào chạy cổng đọc SHA rút gọn, nên không cần ghim `core.abbrev`.
- `gh` báo `The token in GH_TOKEN is invalid`, nên GitHub được đọc bằng `curl` GET không xác thực (kho công khai). Không ghi gì lên GitHub.
- Khối tái lập của hai lượt trước chạy từ một thư mục chạy gồm liên kết tới thư mục này, cộng `SPEC-R1.md` trích từ `237cb5d` (sha256 khớp `d9672d17…072dc5`), vì `$T2 yaml` đọc tệp ấy mà thư mục này không có.
- Môi trường đo: Linux, Python 3.13.18, PyYAML 6.0.3 có LibYAML, Ruff 0.15.15.

**Về bản ghi Q5.** PROMPT ghi `luot 2` cho bản ghi của lượt này. Q5 định nghĩa `luot` là thứ tự liên tục trong chuỗi lượt cùng `loai`; đây là lượt `dac_ta` thứ ba. `kiem-verdict` nhận `luot 3` (rc 0) và từ chối `luot 2`: `tiền nhiệm không phải lượt ngay trước`, rc 12. Bản ghi dưới vì vậy mang `luot: 3`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nhãn theo §8 của protocol. Phép đo do reviewer tự chạy, theo khối tái lập ở cuối.

- `$T1`, `$T2` và `liet_ke.py` là khối tái lập của VERDICT-DAC-TA-1.md và VERDICT-DAC-TA-2.md, chạy lại nguyên văn trên SPEC r3. Chúng tái hiện trọn các số của lượt 2: `GOC` 9/9 xanh; 22/22 phản chứng chết theo chữ r2; mười biến thể `h_*` của F1, F2, F4, F9 lọt chữ r2 (ba bản F9 theo cách đọc "gồm ít nhất" của E6 r2); E1–E6 khớp; N6(b) r2 sót năm dạng.
- `$T3` là mô phỏng c121–c129 theo CHỮ của r3 (§6.1 và §6.3), cùng các biến thể săn mới `h3_*`. Script ở cuối là phép đo của reviewer, KHÔNG phải mã bàn giao, và chốt bằng chính `vh_chot` của tệp test.

| finding (lớp, mức cũ) | nhãn | phép đo | output thật (cắt gọn) |
|---|---|---|---|
| WP1761-DT1-F5 (`phep-kiem-buoc-thieu-quan-sat-dau-ra`, P3) | **VÁ SINH LỖI MỚI** | `$T3 phan_chung`, `$T3 bien_the`; `$T2 phan_chung` (chữ r2); `$T1 n7`; CLI `--mot-ca` | Ba biến thể của lượt 2 nay chết: `h_dup_thieu_dau_duong [('c124', 3, ('c124.1', '(<156#30dfb1f410>)'))]`, `h_dup_job_loi … '(<156#ad2795f5c2>)'`, `h_dup_khong_duy_nhat … '(<174#d9a2e38678>)'`. Lỗi mới: chữ r3 cho `PHAN_CHUNG F4 v_dup_che_do c124 0 None \| dung the ca no: False`, còn chữ r2 cho `PHAN_CHUNG F4 v_dup_che_do c124 3 ('c124.1', '(<176#7b85836b66>)')`. `N7 v_dup_che_do {0: 28} []`; CLI `v_dup_che_do c116_… rc=0`, `c100_… rc=0`, `c106_… rc=0`. Cùng cơ chế: `h3_dup_job_khong_xac_dinh [('c124', 0, None)]`, đối chứng `(1, …) / (2, …)`, `28 ca c93-c120: ({0: 28}, [])`; `h3_dup_tap_jobs_khong_du`, `h3_dup_job_khac_run`, `h3_dup_d_job_yaml` cho cùng kết quả. |
| WP1761-DT1-F8 (`conclusion-khong-chung-minh-rc`, P3) | **VÁ HỜ** | `$T3 e6`, `$T3 phan_chung`, `$T3 bien_the` | Đã đóng: `E6 so dong lech bang SPEC: 0`; `drop_rc_key c129 3 ('c129.1', '(480, 484, 488, 491, 496, 499, 501, 503, 509, 511, 513, 515, 517, 518)')`, `v_drop_rc_buoc_loi … '(503,)'`; ba biến thể của lượt 2 chết với `(680,)`, `(499,)`, `(513,)`. Còn: `h3_drop_rc_680_job_khong_xac_dinh [('c129', 0, None)]`, đối chứng `(True, …) / (False, …)`, `28 ca c93-c120: ({0: 28}, [])`. `h3_drop_rc_511_che_do [('c129', 0, None)]`, `28 ca c93-c120: ({0: 27, 4: 1}, [('c106', 4, "HONG:c106_vh_header_chua_xac_thuc:KeyError: 'rc_suy_tu_conclusion'")])`. |
| WP1761-DT1-F10 (`chi-them-khong-chan-gan-lai-ten-cu`, P3) | **VÁ HỜ** | `$T3 n6`: N6(b) cài theo chữ r3, kèm phép so không gian tên sau khi nạp | Head hợp lệ: `vi pham danh sach cho phep: []`; không gian tên chỉ đổi `['DOT_BIEN', 'VH_DAU_GIET']`. Bảy dạng của lượt 2 nay đỏ: `['FunctionDef:vh_tt']`, `['Assign:']` (×2), `['Expr:']` (×2), `['ImportFrom:']`, `['For:']`. Bảy dạng mới đều cho `[]`: walrus `N61_A = (vh_tt := …)`, `N61_B = VH_SINH.append(…)`, `N61_C = globals().update(vh_cli=…)`, thân `class N61D`, mặc định `def n61_e(_=globals().__setitem__(…))`, chú thích `N61_F: globals().__setitem__(…) = 1`, phần tử chèn `globals().__setitem__('_KIEU_C76', ()) or (…)`. Ở mỗi dạng, phép so không gian tên báo đúng tên cũ bị đổi (`vh_tt`, `VH_SINH`, `vh_cli`, `_KIEU_C76`). |
| WP1761-DT2-F1 (`bien-payload-khong-neo`, P3) | **VÁ HỜ** | `$T3 bien_the`; `$T2 bien_the` (`h_bam_passed`); `liet_ke.py e1`, `e6` | Đã đóng: `h_bam_thieu_dau_duong … ('c121.2', "(('517', 33, 'e3b0…")`, `h_bam_song_sinh … '515'`, `h_bam_passed … '518'`, `h_int_thieu_dau_duong … ('c122.1', "(('517', '1'),)")`. Nguồn dòng `success` nay đúng: `h_bam_passed` chết ở `[c93.2]` và `[c98.4]`. Còn: `h3_bam_515_che_do [('c121', 0, None), ('c122', 0, None)]`, đối chứng `(166, '3f7207dba8f4c', True, …) / (166, 'e3b0c44298fc1', False, …)`, `28 ca c93-c120: ({0: 28}, [])`. `h3_int_515_che_do` cho cùng kết quả, với biến thể công bố `'1'`. |

**Tín hiệu hội tụ (§12, Q4 mục 4).** U là bốn lớp còn mở sau `dac_ta/2`. F là tập con của U được xác minh ĐÃ VÁ THẬT, và lượt này F rỗng, nên tỷ lệ |F|/|U| = 0/4 = 0%, dưới 50%. Chuyển tiếp trước (`dac_ta/1` → `dac_ta/2`) là 4/8 = 50%, không dưới 50%, nên chưa có hai chuyển tiếp liên tiếp dưới 50%. Chuyển tiếp `dac_ta` kế tiếp mà dưới 50% là dừng cứng. Lượt này không có lớp mới (§12, báo riêng).

## BẢNG LỚP

Cột đếm ghi số lần xuất hiện vào lượt `dac_ta/3`, rồi số sau lượt này (ADR-0069 Q3/Q4; số vào lấy từ §10 của SPEC và đã đo lại ở H13). Lượt này là `changes_requested`, nên theo Q4 mục 1 mỗi lớp có finding xuất hiện thêm một lần.

| slug lớp (đếm vào → sau lượt) | finding/biểu hiện | hạng | phép kiểm |
|---|---|---|---|
| `phep-kiem-buoc-thieu-quan-sat-dau-ra` (3 → 4, cần sổ) | **WP1761-DT1-F5** VÁ SINH LỖI MỚI. c124 theo chữ r3 chỉ lặp 15 fixture E6, tức 14 cặp (trạng thái, lý do). Phản chứng `v_dup_che_do` của danh sách đóng sống (N1 đỏ theo cấu tạo), và bốn biến thể một điều kiện theo lý do (ba lý do khác của dòng 680, cùng `d_job_yaml_khong_duy_nhat` ở 496) lọt cả 28/28 ca cũ. Đã quét: mọi lý do in dòng CLI mà ca cũ dựng được (H3). | **P2** | c124 lặp mọi loại khối (dòng, lý do) có fixture. `v_dup_che_do` và bốn `h3_dup_*` phải chết ở `c124.1`. |
| `bien-payload-khong-neo` (3 → 4, cần sổ) | **WP1761-DT2-F1** VÁ HỜ. Bốn biến thể của lượt 2 (515/517/518) đã chết. Còn trục lý do trong dòng 515: `h3_bam_515_che_do` và `h3_int_515_che_do` lọt c121/c122 r3 và 28/28. Đã quét: 509 và 513 phủ đủ trục `conclusion` qua E1; 517 và 518 mỗi dòng một lý do; 511 chỉ mang payload khi tiêm (H9). | P3 | c121/c122 lặp mọi loại khối có payload: 509 và 513 × E1, 515 × {`song_sinh_khong_dat`, `che_do_khong_xac_dinh`}, 517, 518. Hai `h3_*_515_che_do` phải chết. |
| `conclusion-khong-chung-minh-rc` (3 → 4, cần sổ) | **WP1761-DT1-F8** VÁ HỜ. 15 dòng đã phủ, ba biến thể của lượt 2 chết. Nhưng câu biện "khoá do dòng dựng khối quyết định" sai khi đo: `h3_drop_rc_680_job_khong_xac_dinh` lọt c129 r3 và 28/28; `h3_drop_rc_511_che_do` làm c106 chết rc 4 (triệu chứng nợ F9) mà c129 r3 xanh. Phần F8 (c128) không đổi ở r3, còn đóng. | P3 | c129 lặp mọi loại khối, tối thiểu thêm 511 và 515 × `che_do_khong_xac_dinh` cùng ba lý do còn lại của dòng 680. Hai `h3_drop_rc_*` phải chết ở `c129.1`. |
| `chi-them-khong-chan-gan-lai-ten-cu` (1 → 2) | **WP1761-DT1-F10** VÁ HỜ. Danh sách cho phép theo loại câu lệnh chặn bảy dạng cũ, nhưng bảy dạng mới gán lại hay sửa tên cấp đầu cũ từ biểu thức bên trong câu lệnh được phép. | P3 | N6(b) thêm phép so không gian tên sau khi nạp. Mười bốn dạng ở H7 phải đỏ, head hợp lệ phải xanh. |
| `song-sinh-khong-kiem-ngu-canh` (3 → 3) | Không có finding (đóng ở lượt 2). Đã quét lại: chữ c125, c126 không đổi ở r3; 5/5 phản chứng F5 chết ở `c125.1` (cả khung `<genexpr>` lẫn bản thiếu job đích), và `on_key_true_to_1` chết ở `c126.2`. | — | `$T3 phan_chung` |
| `dot-bien-bi-chot-khac-che` (3 → 3) | Không có finding (đóng ở lượt 2). Đã quét lại: 21/21 phản chứng bị giết cho thẻ `c12N.k` và giá trị khớp regex `--vh-dau-giet` trong cửa sổ 200 ký tự; hai giá trị F3 khác nhau. | — | `$T3 phan_chung`, N2 |
| `thu-tu-uu-tien-d9-thieu-doi-chung` (3 → 3) | Không có finding (đóng ở lượt 2). Đã quét lại: chữ c127 không đổi; `h_tier1_ma_tran_cancelled` chết ở `c127.1`. Một biến thể F7 phải điều kiện theo `conclusion` của job, vì F7 là lỗi thứ tự ưu tiên giữa bậc 1 và bậc 3. c127 đã lặp đủ năm dòng bậc 1 × sáu `LOI_JOB`, nên biến thể F7 lọt phải thêm điều kiện thứ hai theo lý do (như `h_tier1_lech_d_job_cancelled`, H6 lượt 2), tức mịn hơn mọi phản chứng F7 của danh sách đóng. | — | `$T2 bien_the` |
| `nghiem-thu-vuot-danh-sach-dong` (1 → 1) | Không có finding. Đã quét: mọi đề xuất ở mục FINDING chỉ sửa YÊU CẦU ca và nghiệm thu; không đề xuất nào thêm phản chứng bắt buộc; N6(a) vẫn đỏ khi có mục ngoài 22. | — | N6(a) |
| `hinh-dang-ke-thua-dien-giai-q3` (1 → 1) | Không có finding (đóng ở lượt 2). §10 r3 chỉ đổi tiêu đề cột, và số đếm khớp bản ghi (H13). | — | So §10 với Q3/Q4 và bản ghi wp1689 |

**Hệ quả ADR-0069.**

- **Q4 mục 2–3.** Ba lớp `phep-kiem-buoc-thieu-quan-sat-dau-ra`, `bien-payload-khong-neo` và `conclusion-khong-chung-minh-rc` lên lần 4. Mỗi lớp cần một mục sổ `xet_lai_cach_lam` MỚI neo lượt `(dac_ta, 3)` theo Q6:
  - `ket_qua` dạng `lop=<slug> loai=dac_ta luot=3`;
  - `created_at` không sớm hơn `luc` của bản ghi dưới đây, và sớm hơn hẳn bản ghi kế tiếp.

  Lần xuất hiện kế tiếp của ba lớp ấy là lần 5, tức dừng cứng và tách. `chi-them-khong-chan-gan-lai-ten-cu` lên lần 2, chưa cần sổ.
- **Q2/Q3.** r3 là revision thứ ba có review, chạm trần của trục "revision đặc tả đã qua review". Packet còn cần một revision, nên theo Q3 phiên chọn một trong hai đường:
  1. **thu hẹp:** r4 bỏ ít nhất một mục `muc_tieu` so với r3, không thêm mục nào; tối đa hai lời gọi Codex review đặc tả; không có r5.
  2. **tách:** wp1761 dừng, việc còn lại sang packet kế nhiệm. Lớp đã có từ hai lần trở lên tính là hai ở packet mới.

  Phiên tự chọn và ghi một mục sổ loại `khac`; đây không phải câu hỏi chủ kho, trừ khi rơi vào E1, E3, E4 hay E5.
- **Q4 mục 4.** Như ở trên: chuyển tiếp `dac_ta` kế tiếp mà dưới 50% là dừng cứng.

## BẢNG SĂN

Lệnh chạy từ thư mục chạy dựng ở mục Tái lập; lệnh `git` và lệnh của bộ test chạy trong `cay-kho/`. `$T1`, `$T2`, `$T3` và `$D` là các biến của mục ấy. Tên `h_*` là biến thể của lượt 2. Tên `h3_*` là biến thể của lượt này, cùng cơ chế với nợ và NẰM NGOÀI danh sách đóng. Mỗi biến thể là một bản sao `ops/ci_provenance.py` khác master đúng một chỗ, dựng bằng `replace(neo, thay)` với neo xuất hiện đúng một lần.

Với mỗi `h3_*`, reviewer đã kiểm tính không tương đương trên fixture có sẵn của chính lý do ấy:

- F4: gốc in 1 dòng `BUOC_VAN_HANH:`, biến thể in 2 dòng.
- F1/F2: gốc công bố băm khớp tệp, biến thể công bố băm của tệp rỗng hay `1`.
- F9: gốc có khoá `rc_suy_tu_conclusion`, biến thể không.

| # · giả thuyết | lệnh | output thật (cắt gọn) | kết luận |
|---|---|---|---|
| H1 · Bước M3 nào khớp PR #1762 tại head mới? | `curl …/pulls/1762`, `curl …/pulls/1762/files`; `grep -ci windows SPEC.md`; `git diff -U0 origin/master...310037de -- '*.py' '*.ps1' '*.sh' '*.yml' \| grep -cE '^\+.*(os\.name\|…\|pathlib)'` | `PR1762 draft True state open head 310037de… ref ops/wp1761-spec-r1 base 0f784131…`; `[('ops/specs/wp1761.md', 391, 0, 'added'), ('…/verdict/dac_ta-2.md', 1198, 0, 'added'), ('…/verdict_lop/dac_ta-1.json', 135, 0, 'added'), ('…/verdict_lop/dac_ta-2.json', 156, 0, 'added')]`; `0`; `0` | KHÔNG PHẢI LỖI. `not_required` ở bước 3 (dòng đầu). |
| H2 · Theo chữ r3, chín ca có xanh trên master và giết đúng 22 phản chứng khi CHỈ THÊM không? | `$T3 goc`, `$T3 phan_chung` | `GOC c121 (0, None) 1.2s` … `GOC c124 (0, None) 1.6s` … `GOC c129 (0, None) 1.7s`. 21 dòng `PHAN_CHUNG … 3 ('c12N.k', …) \| dung the ca no: True`, và `PHAN_CHUNG F4 v_dup_che_do c124 0 None \| dung the ca no: False`. `N2 hai gia tri F3 khac nhau: True`. | LỖI · DT1-F5 (P2). N1 đỏ theo cấu tạo; ngoài chỗ ấy, không yêu cầu nào tự mâu thuẫn khi 0 dòng xoá (H16). |
| H3 · E6 đo lại có khớp từng ô không? 15 fixture phủ những loại khối nào? | `$T3 e6` (truy vết `sys.settrace` dòng `return` của `do_buoc_van_hanh` và lời gọi `khoi_van_hanh` từ `thu`); `liet_ke.py e6` | 15 dòng `E6 <dòng> KHOP`, `E6 so dong lech bang SPEC: 0`. `E6 tap (trang_thai, ly_do) cua 15 fixture: 14 […]`, không có `che_do_khong_xac_dinh`. Ngoài E6: `511 che_do_khong_xac_dinh (c106.k=2 / c95.2) \| dong [511] … byte 0`; `515 che_do_khong_xac_dinh (c95.3) \| dong [515] … byte 166 bam khop True`; `496 d_job_yaml_khong_duy_nhat`; `680 job_khong_xac_dinh`, `680 tap_jobs_khong_du`, `680 job_khac_run_hoac_attempt`. Ca cũ đi qua các loại ấy: `c106 [(511, …, 'che_do_khong_xac_dinh'), (515, …, 'song_sinh_khong_dat')]`, `c114 [… (515, …, 'che_do_khong_xac_dinh')]`, `c95 [… (511, che_do…), (515, che_do…) …]`, `c109 [… (496, …, 'steps_rest_sai_dang') …]`. | KHÔNG PHẢI LỖI về số: bảng khớp. Lộ gốc của H4–H6: bốn dòng mang nhiều lý do, mỗi dòng một fixture. |
| H4 · c124 r3 có phủ mọi loại khối in dòng CLI không? | `$T3 bien_the` (F4) | `h3_dup_job_khong_xac_dinh`, `h3_dup_tap_jobs_khong_du`, `h3_dup_job_khac_run`, `h3_dup_d_job_yaml` đều cho `[('c124', 0, None)]` và `28 ca c93-c120: ({0: 28}, [])`. Đối chứng, ví dụ `(1, ('not_measured', 'job_khong_xac_dinh')) / (2, ('not_measured', 'job_khong_xac_dinh'))`. | LỖI · DT1-F5. |
| H5 · c121/c122 r3 có phủ mọi giá trị đi qua nhánh ghi payload 515 không? | `$T3 bien_the` (F1/F2) | `h3_bam_515_che_do [('c121', 0, None), ('c122', 0, None)]`, `28 ca c93-c120: ({0: 28}, [])`. `h3_int_515_che_do [('c122', 0, None), ('c121', 0, None)]`, `({0: 28}, [])`. Đối chứng trên fixture c95.3: `(166, '3f7207dba8f4c', True, …)` / `(166, 'e3b0c44298fc1', False, …)` và `(166, '1', False, …)`. | LỖI · DT2-F1. |
| H6 · c129 r3 có đo khoá ở mọi loại khối của dòng 511 và 680 không? | `$T3 bien_the` (F9) | `h3_drop_rc_680_job_khong_xac_dinh [('c129', 0, None)]`, `({0: 28}, [])`. `h3_drop_rc_511_che_do [('c129', 0, None)]`, `({0: 27, 4: 1}, [('c106', 4, "HONG:c106_vh_header_chua_xac_thuc:KeyError: 'rc_suy_tu_conclusion'")])`. Đối chứng `(True, …) / (False, …)`. | LỖI · DT1-F8. |
| H7 · N6(b) r3 có chặn mọi dạng dòng thêm gán lại hay sửa tên cấp đầu cũ không? | `$T3 n6` | Head hợp lệ cho `[]`. Bảy dạng của lượt 2 đều có vi phạm. Bảy dạng mới (walrus, `VH_SINH.append` hay `globals().update` ở vế phải, thân lớp, giá trị mặc định, chú thích AnnAssign, phần tử chèn có tác dụng phụ) đều cho `vi pham danh sach cho phep: []`, trong khi phép so không gian tên báo tên cũ bị đổi. | LỖI · DT1-F10. |
| H8 · Các biến thể săn của lượt 2 có chết ở ca theo chữ r3 không? | `$T3 bien_the` (mười `h_*`) | `h_bam_thieu_dau_duong`, `h_bam_song_sinh`, `h_bam_passed`, `h_int_thieu_dau_duong`: rc 3 ở `c121.2`/`c122.1`, với `'517'`, `'515'`, `'518'`. `h_dup_*`: rc 3 ở `c124.1`. `h_drop_rc_*`: rc 3 ở `c129.1` với `(680,)`, `(499,)`, `(513,)`. | KHÔNG PHẢI LỖI. Biểu hiện đã đo ở lượt 2 đã đóng. |
| H9 · Lời khai "Các nhánh có payload: 509, 513, 515, 517, 518" có sót dòng 511 không? | `$T3 e6` (dòng `TIEM`); đọc `ghep_buoc` (`ops/ci_provenance.py` dòng 254–280) và `_vh_log` (dòng 462–467) | `TIEM ghep 1 \| dong [511] ('not_measured', 'tiem', None) byte 166 payload co: True`; `TIEM ghep 0 … byte 0 payload co: False`. `ghep_buoc` chỉ đọc số nhóm và giờ (`b["gio"]`), không đọc `phan`. | KHÔNG PHẢI LỖI. Dòng 511 mang payload chỉ khi lời ghép thứ hai (trên nhóm đã cắt) khác lời ghép thứ nhất. Trên sản phẩm không đột biến, hai lời ghép luôn bằng nhau, nên chỉ tiêm mới dựng được; băm sai ở 511 tương đương bản gốc trên mọi đầu vào thật. |
| H10 · Biểu diễn năm nợ đo bằng tiêm (F2, F3, F5, F6, F9) có giữ đúng cơ chế không? | `$T1 n7`; `$T3 phan_chung`; CLI `--mot-ca` | F2: `hash_int c115 rc=4 … TypeError: 'int' object is not subscriptable`, `hash_dict … KeyError: slice(None, 16, None)`; c122.1 rc 3, không ném. F3: hai bản cùng `<177#5b00d30fd4> [c115.1]`; c123 cho hai giá trị khác nhau. F5: `extra_join_env c118 rc=0`, `extra_join_no_job c107 rc=4 … KeyError: 'canh'`; c125.1 rc 3, bộ bọc không ném. F6: c118 rc 0; c126.2 rc 3. F9: `drop_rc_key` cho rc 4 ở c100/c103/c106/c114/c119/c120, c129.1 rc 3. | KHÔNG PHẢI LỖI về biểu diễn: mỗi bản sinh đúng triệu chứng của ma/1 trên ca cũ và chết rc 3 ở ca mới. Phần còn hở là độ phủ loại khối (H4–H6), không phải sai cơ chế. |
| H11 · Dòng thêm có làm một neo `DOT_BIEN_TEST` xuất hiện hai lần (gây `HONG` ở N3) không? | `$T2 dbt` | `DOT_BIEN_TEST 38 so lan moi neo trong tep: {1: 38} \| neo DOT_BIEN_TEST nam trong dang chu 22 hang: 0`; `DOT_BIEN 594 \| VH_* 120 \| VH_DAU_GIET 120 \| CA 120` | KHÔNG PHẢI LỖI |
| H12 · N1 và N3 có nền đo được không? | `(cd cay-kho && time python3 -B ops/ci_provenance_test.py --vh-dau-giet)`; `CI_PROVENANCE_KHONG_DOT_BIEN=1 python3 -B ops/ci_provenance_test.py` | `VH_DAU_GIET: 120/120 dung chot va dung gia tri`, rc 0, `real 1m45.532s`. `CA: 120/120 dat`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`, rc 0, `real 4m16.349s` (644 đột biến bỏ qua ở chế độ nhẹ). | KHÔNG PHẢI LỖI. Bộ đủ đột biến của N3 chưa chạy ở lượt này; §11 đã ghi thời lượng là `chua_do_duoc`. |
| H13 · §10 và luật dừng có khớp bản ghi và Q3/Q4 không? | `git show origin/ops/wp1689-spec-r1:ops/specs/wp1689/review/verdict_lop/{dac_ta-1,ma-1}.json`; `git ls-tree` nhánh ấy; comment M8; `git show 310037de:…/wp1761/review/verdict_lop/{dac_ta-1,dac_ta-2}.json` | `dac_ta-1 … approve … findings 0`; `ma-1 … approve … findings 9`, sáu lớp mở P3; nhánh chỉ có hai tệp, không có `ma-2.json`. M8 ghi `offline: ma/2 approve, K4 4d52e7735fa94f0bb02cb50a33b8041a`. wp1761: `dac_ta-1` `changes_requested` với tám lớp mở; `dac_ta-2` `approve` với 4 P3. wp1689 §10 dòng 174 ghi "phía bảo thủ". | KHÔNG PHẢI LỖI |
| H14 · Sáu mục sổ ở §0a còn hợp lệ theo Q6, và đứng trước bản ghi `dac_ta/2` không? | `curl …/issues/1761/comments`; `q6.py c1761.json 2026-12-18T03:48:35Z` | 6 dòng `HOP_LE`, đúng sáu lớp kế thừa, `revision: 1`, `sha` `237cb5d…`. `created_at` từ 03:55:35Z tới 03:55:41Z, đều sớm hơn 04:34:38Z. `dong bac: trong #1761: 0`. Issue có 8 comment: verdict `dac_ta/1`, sáu mục sổ, bản chiếu `dac_ta/2`. | KHÔNG PHẢI LỖI |
| H15 · Tập nhánh cục bộ có khớp máy chủ, và `ai-dang-giu` còn ra `NGƯỜI_GIỮ 0` không? | `comm` của `git ls-remote --heads origin` với `git for-each-ref refs/remotes/origin`; `python3 -B ops/lease_publish.py ai-dang-giu ops/ci_provenance_test.py` | Máy chủ 606, cục bộ 607. Thiếu 0; thừa `claude/wp1689-r1-g1` (đã xoá trên máy chủ); một nhánh lệch SHA (`claude/adoring-sagan-5k1x7q`). `NGƯỜI_GIỮ 0: không có`, rc 0, 30 dòng `HẾT_HẠN`. | KHÔNG PHẢI LỖI |
| H16 · CHỈ THÊM có thi công được không: điểm chèn, `@ca`, khung `main`? | `awk` dòng 3325–3333 và 4735; `grep -n '^@ca\|^if __name__'`; `$T3 n6` (head hợp lệ) | Dòng cuối của `DOT_BIEN` (dòng 3332 là `)`) và của `VH_DAU_GIET` (dòng 4735 là `}`) đều có dấu phẩy. Ca cuối là `@ca` ở dòng 5228–5235, khối `main` ở dòng 5237. Head chèn hai hàng, một ca `@ca`, một helper và một phép gán tên mới qua N6(b). | KHÔNG PHẢI LỖI. Ngoài mâu thuẫn c124/N1 (H2). |

### Nghiệm thu N1–N7: phép đo làm đỏ, chạy được, mơ hồ

| mục | phép đo làm ĐỎ | chạy được | mơ hồ |
|---|---|---|---|
| N1 | Đột biến sống; chết sai thẻ hay sai giá trị; chết rc 4; thiếu đột biến; cặp lệch khối; ca đích là ca cũ | Có. Nền 120/120, rc 0 (H12). | Không mơ hồ, nhưng KHÔNG ĐẠT ĐƯỢC theo chữ r3: `v_dup_che_do` sống ở c124 (DT1-F5). Đặc tả vẫn không nêu quy ước ghép tên đột biến với `ten`; chữ giống wp1689, nên không lập finding. |
| N2 | Hai giá trị F3 bằng nhau | Có. Mô phỏng cho hai giá trị khác nhau. | Không |
| N3 | Một ca đỏ, hoặc một đột biến cũ hay mới đổi màu | Có. Bộ nhẹ trên master `CA: 120/120 dat`, `TONG: DAT` (H12). | Không. Neo `DOT_BIEN_TEST` không nằm trong 22 hàng (H11). |
| N4 | `numstat` có cột xoá > 0, hoặc một tệp khác đổi | Có | Không. Gán lại tên cũ bằng dòng thêm thuộc N6(b). |
| N5 | Delta lỗi F > 0 | Có. `RUFF_NO_CACHE=true python3 -B -m ruff check --no-cache --select F` trên tệp và qua stdin từ `git show origin/master:…`: `All checks passed!` ×2, rc 0; nền 0. | Không |
| N6 | (a) Thêm hay đổi mục của sáu bảng; (b) câu lệnh cấp đầu mới ngoài danh sách cho phép | Có. Head hợp lệ qua (H7, H16). | Vế (b) không xét biểu thức chạy lúc nạp bên trong câu lệnh được phép, nên sót bảy dạng (DT1-F10). "(3)" được gọi là một "loại" nhưng thực ra là ngoại lệ cho hai literal. |
| N7 | Nền lệch bảng của §6.2 | Có. 22 × 28 khớp (ĐO LẠI LỜI KHAI). | Không. Câu "Chín ca mới chưa tồn tại nên N1, N2, N6 đỏ trên nền" đúng. |

## ĐO LẠI LỜI KHAI

| lời khai trong SPEC.md | lệnh | output | kết quả |
|---|---|---|---|
| SPEC.md là blob của `310037de` trên `ops/wp1761-spec-r1`; PR #1762 draft | `sha256sum SPEC.md`; `git show 310037de:ops/specs/wp1761.md \| sha256sum`; `git log origin/master..origin/ops/wp1761-spec-r1`; `curl …/pulls/1762` | Cả hai cho `98072f3f…751c`. Chuỗi commit: `310037de ← d2017bd ← 4930304 ← f9f9023 ← 237cb5d ← 0f78413`. `draft True`, head `310037de…` | KHỚP |
| `SPEC-R2.md` và `SPEC-r2-r3.diff` | `cmp` với `git show 4930304:…`; `diff <(git show 4930304:…) <(git show 310037de:…)`, rồi `cmp` với tệp | `SPEC-R2.md == blob 4930304`; `SPEC-r2-r3.diff == diff(4930304, 310037de)` | KHỚP |
| base `origin/master` = `0f784131…` | `git rev-parse HEAD origin/master`; `merge-base` với `310037de` | Cả ba cho `0f784131b83d3d4e15b47ffed9690677773d1beb` | KHỚP |
| Clone không shallow; so tên `ls-remote --heads` với `for-each-ref` ra 0 nhánh thiếu | `git rev-parse --is-shallow-repository`; so hai tập tên | `false`. Máy chủ 606, cục bộ 607, thiếu 0 | KHỚP. Lời khai phụ thuộc thời điểm đo; lúc đo là 04:53Z. |
| Blob `ops/ci_provenance.py` là `a474685…`, không đổi từ `cabcfff` | `$T2 khai` | `a474685e584373f5d95602674c61ab9d3f73ddb1` ×2; `commit cabcfff..master cham tep: 0` | KHỚP |
| Blob test `154861da…` bằng blob ở head `6ca06bf`; không commit nào sau `4e9c47a` chạm hai tệp | `$T2 khai` | `154861da11e6bdfbef655e71fefdb4c9fabeccf9` ×2; `commit 4e9c47a..master cham 2 tep: 0`; `4e9c47a tren first-parent: True` | KHỚP |
| `ai-dang-giu` ⇒ `NGƯỜI_GIỮ 0` | H15 | `NGƯỜI_GIỮ 0: không có`, rc 0 | KHỚP |
| Dòng khai `tran_loi_goi_codex: ADR-0055@d2e3052…`, đo theo luật ADR-0055 | `$T2 khai`: số dòng bắt đầu bằng token, khớp trọn mẫu, `cat-file -e L:<adr>`, `cat-file -e L^1:<adr>`, `rev-list --first-parent` | 1 dòng, khớp trọn; rc 0/128; L nằm trên first-parent (`d2e3052d4 2026-10-25 Merge pull request #926 … wp919`); 0 dòng khai `ADR-0052` | KHỚP. Dòng khai hợp lệ; Q2 của ADR-0069 hạ trần xuống 5. |
| Dòng khai `tran_kich_thuoc_sensitive: ADR-0053@8ab1007…`, đo theo luật ADR-0053 | như trên | 1 dòng, khớp trọn; rc 0/128; L nằm trên first-parent (`8ab100793 2026-10-17 Merge pull request #791 … wp782-g5`) | KHỚP: trần 6 tệp / 450 dòng thêm |
| `tran_dung_som: ADR-0069` (ADR-0069 Q1) | `$T2 khai` | đúng chữ, 1 dòng, ở dòng 6 | KHỚP |
| Áp ADR-0060 dù không có dòng `dieu_kien_merge` | `$T2 khai`; ADR-0062 N1 | 0 dòng; N1 cho ADR-0060 làm luật mặc định | KHỚP |
| `review_class: sensitive` | `_tinh_lop_tu_write_set(['ops/ci_provenance_test.py'])` của `ops/lease_publish.py` | `sensitive` | KHỚP |
| §0: r2 sha256 `80c1e8af…bfdd5a96`, commit `4930304`, `approve` ở `dac_ta/2` với 4 P3 (0 P0/P1/P2) | `sha256sum SPEC-R2.md`; bản ghi `dac_ta-2.json` | `80c1e8af…5a96`; `ket_luan approve`, `luot 2`, `findings [('WP1761-DT1-F5', 'P3'), ('WP1761-DT1-F8', 'P3'), ('WP1761-DT1-F10', 'P3'), ('WP1761-DT2-F1', 'P3')]` | KHỚP |
| §0: verdict đầy đủ ở `ops/specs/wp1761/review/verdict/dac_ta-2.md` (commit `d2017bd`) | `git show d2017bd:… \| sha256sum`; `sha256sum VERDICT-DAC-TA-2.md`; `git show --stat d2017bd` | Cả hai cho `f203b365…0fa0a1`; `d2017bd` thêm đúng tệp ấy và `dac_ta-2.json` | KHỚP |
| §0: bản chiếu ở #1761 `issuecomment-7830444296` | `curl …/issues/1761/comments` | Comment dài 47390 ký tự, chứa sha256 r2, `verdict: approve`, và trọn 2000 ký tự đầu của VERDICT-DAC-TA-2.md; trỏ về tệp thẩm quyền | KHỚP |
| §0: bản ghi `ops/specs/wp1761/review/verdict_lop/dac_ta-2.json` | `cmp` hai commit; so với JSON trong VERDICT-DAC-TA-2.md | `dac_ta-2.json d2017bd == 310037de`; `JSON trong VERDICT-DAC-TA-2.md == dac_ta-2.json trong kho: True` | KHỚP |
| §0: "Danh sách đóng giữ nguyên 22 mục" | so khối YAML r2 với r3 | `khoi YAML r3 == r2 (tung byte): True \| so muc r3: 22` | KHỚP |
| §0a: r1 sha256 `d9672d17…72dc5`, commit `237cb5d`, `changes_requested` với 1 P2 + 9 P3; verdict #1761 `issuecomment-7829610619`; bản ghi ở `f9f9023` | `git show 237cb5d:… \| sha256sum`; `dac_ta-1.json`; danh sách comment | `d9672d17…072dc5`; `changes_requested 1 2026-12-18T03:48:35Z`, tám lớp mở (một P2); `dac_ta-1.json f9f9023 == 310037de`; comment đầu tiên là verdict `dac_ta/1` | KHỚP |
| §0a: sáu lớp lên lần 3, kèm sáu mục sổ `7829616805` … `7829618367` | H14 | 6 × `HOP_LE`, mỗi mục một lớp kế thừa | KHỚP |
| §1: M8 ở #1689 `issuecomment-7692039580`; lời chủ kho ở `7665348596`; lời miễn ở #1691 `7689500266`; nguồn thẩm quyền ma/1 ở `7665327634` | `curl …/issues/comments/<id>`; `sha256sum VERDICT-WP1689-MA-1.md` | `offline: ma/2 approve, K4 4d52e…`; bảng `WP1689-NO-R1-F1 \| WP1689-R1-F1 …`; `mien_p3: 6ca06bf… WP1689-R1-F1,…,F9` và `windows: 6ca06bf… not_required`; ma/1 ghi tệp thẩm quyền sha256 `2a57158f…`, tệp ở đây cũng `2a57158f…` | KHỚP |
| `ISSUE-1761.md` là thân Issue #1761 | `curl …/issues/1761`; so các dòng khác rỗng | Trùng nội dung. Thân Issue có hai dòng trống trước `---` và không có LF cuối; tệp có một dòng trống và LF cuối | KHỚP (nội dung) |
| Khối YAML: 22 mục; mỗi `neo` xuất hiện 1 lần; `replace` bằng bản sao; sinh bằng `safe_dump`; 13 mục r1 và 9 mục `v_…` chép từ khối tái lập `dac_ta/1` | `$T2 yaml` (PyYAML tự trích khối); `$T1 yaml` | `muc 22 {'F1': 2, 'F2': 3, 'F3': 2, 'F4': 3, 'F5': 5, 'F6': 1, 'F7': 2, 'F8': 2, 'F9': 2}`; `neo 1 lan va replace == ban sao: 22 / 22 []`; `tep phan-chung == ten: True 22`; `safe_dump round-trip: True`; `13 muc r1 giu nguyen … True`; 9/9 mục `v_` bằng `BIEN_THE` | KHỚP |
| E1: các bộ (khối, byte) theo từng `conclusion`; dòng `success` "đã có ca bắt: c93.2 và c98.4" | `liet_ke.py e1`; `$T2 bien_the` (`h_bam_passed`) | 11 dòng khớp bảng (166 ×10, `skipped` 0, `job_khong_xac_dinh`); `LOI_JOB … == viet tay: True`. `h_bam_passed`: `('c93', 3, '… [c93.2]'), ('c98', 3, '… [c98.4]')` | KHỚP |
| E2: "tập trạng thái in dòng CLI là đúng cột CLI của bảng E6 (15 nhánh)" | `$T3 e6`; `liet_ke.py e6` | 15 fixture cho 14 cặp (trạng thái, lý do). Sản phẩm in dòng CLI cả cho các cặp ngoài tập ấy, có fixture trong c93–c120 hay dựng được: `che_do_khong_xac_dinh` (511, 515), `job_khong_xac_dinh`, `tap_jobs_khong_du`, `job_khac_run_hoac_attempt` (680), `d_job_yaml_khong_duy_nhat` và `steps_rest_sai_dang` (496), cùng các lý do khác của 511 (`c_gio_header_ngoai_cua_so`, `payload_dong_khong_timestamp`, `a_so_nhom_khac_so_buoc_rest_chay`, `bien_teardown_khong_khop`, `tiem`) | LỆCH. Xem DT1-F5. |
| E3: danh sách 8 lời gọi có thứ tự, trên hai fixture | `liet_ke.py e3` | `E3 mac_dinh vh() passed 8 == bang E3: True`; `E3 giau n89_vh_giau passed 8 == bang E3: True` | KHỚP |
| E4: năm lý do × job `failure`/`cancelled` cho `(not_measured, <lý do>, None)` | `liet_ke.py e4` | 5/5 khớp, `6 LOI_JOB cung bo ba: True` | KHỚP |
| E5: năm hình cho `(not_measured, "tiem", None)`; cặp đích `("canh", 1)` | `liet_ke.py e5` | 5/5 khớp; ghép thật `[('canh', 0), ('canh', 1)]`; hình bị loại trừ cho `che_do_khong_xac_dinh` | KHỚP |
| E6: 14 dòng `return ra(` ở 480–518 và nhánh `else` của `thu` ở 679–680 | `grep -n "return ra("`; `liet_ke.py e6` | `[480, 484, 488, 491, 496, 499, 501, 503, 509, 511, 513, 515, 517, 518]`; dòng 680 `khoi_van_hanh(*van_hanh) \| {…}`; mọi dòng đều có ca c93–c120 đi qua | KHỚP |
| E6: 15 dòng bảng (dòng, bộ ba, byte, băm khớp, CLI `job`/`buoc`); "Mọi khối đều có khoá" | `$T3 e6` | `E6 so dong lech bang SPEC: 0`. Ví dụ `E6 517 KHOP ([517], ('failed', 'thieu_dau_duong', 0), 33, True, True, True)`, `E6 680 KHOP ([680], ('not_measured', 'khong_co_trong_BUOC_VAN_HANH', None), 0, None, True, True)` với dòng CLI `job=None buoc=None` | KHỚP |
| E6: "nhánh `else` của `thu` chọn một trong bốn lý do" | đọc `ops/ci_provenance.py` dòng 677–680 | Bốn lý do, chọn bằng một biểu thức điều kiện, dựng khối ở dòng 680 | KHỚP |
| E6: "thuộc tính các ca F4, F9 đo (một dòng CLI, sự hiện diện của khoá) do dòng dựng khối quyết định" | H4, H6 | Một điều kiện theo lý do ở đúng dòng 680 đổi số dòng CLI 1 → 2 (`h3_dup_job_khong_xac_dinh`) và bỏ khoá (`h3_drop_rc_680_job_khong_xac_dinh`) | LỆCH. Xem DT1-F5, DT1-F8. |
| E6: "Các nhánh có payload: 509, 513, 515, 517, 518" | H9 | Đúng trên mọi đầu vào thật; 511 mang payload chỉ khi tiêm | KHỚP |
| N7: bảng nền 22 phản chứng × 28 ca | `$T1 n7` (22 bản trong tiến trình); CLI `--mot-ca` cho 15 cặp (bản, ca) | 12 bản `{0: 28} []`. `hash_int`/`hash_dict` `{0: 27, 4: 1}` ở c115. `hash_prefix_0`/`hash_prefix_1` `{0: 27, 3: 1}`, cùng `<177#5b00d30fd4> [c115.1]`. `extra_join_env`, `extra_do_two`, `v_join_env_genexpr` `{0: 26, 3: 2}` ở c107/c108 (c118 rc 0). `extra_join_no_job` `{0: 24, 4: 4}` ở c107/c108/c118/c120, `KeyError: 'canh'`. `drop_rc_key`: c93, c94 rc 3; c100/c103/c106/c114/c119/c120 rc 4. `v_drop_rc_buoc_loi` `{0: 26, 4: 2}` ở c100/c114. CLI: `hash_int rc=4`, `hash_dict rc=4`, `hash_prefix_0/1 rc=3`, `extra_join_env c118 rc=0` và `c107 rc=3`, `extra_join_no_job c107 rc=4`, `drop_rc_key c93 rc=3` và `c119 rc=4`, `v_drop_rc_buoc_loi c100 rc=4`, `v_dup_che_do` c116/c100/c106 `rc=0`, `timed_out_hash c115 rc=0`, `on_key_true_to_1 c118 rc=0` | KHỚP |
| §6.3: chín ca, 22 đột biến, 22 mục `VH_DAU_GIET`; mỗi ca rc 0 trên sản phẩm không đột biến | H2 | 9/9 xanh; 21/22 chết đúng ca, `v_dup_che_do` sống | LỆCH (DT1-F5) |
| §7: ước 280–400 dòng thêm, dưới trần `sensitive` | đọc §7; dòng khai ADR-0053; đếm mã mô phỏng | 400 < 450, 1 tệp < 6. Mô phỏng chín ca, helper và bảng liệt kê ở `$T3` là 215 dòng, chưa kể 44 dòng `DOT_BIEN`/`VH_DAU_GIET` | KHÔNG ĐO ĐƯỢC (là ước lượng), nhưng hợp lý |
| §10: số đếm vào và sau `dac_ta/1` (cũng là sau `dac_ta/2`) | H13 | Sáu lớp 2 → 3; `nghiem-thu-vuot-danh-sach-dong` 1 → 1; hai lớp mới 0 → 1; `dac_ta/2` approve không cộng | KHỚP |
| Write set một tệp; ngoài phạm vi; `luat_dung`; E2 | đọc §4, §5, §8; `grep -n 'mien_p3: {h}' .claude/dev/packet_loop.py` | Khớp ISSUE mục 1–2. M9 áp vì diff mã chạm `ops/**/*.py`. K5 vẫn đòi dòng `mien_p3: <h> …` của chủ kho (dòng 3897), nên câu hỏi miễn P3 là E2 theo bảng chuyển tiếp của ADR-0067. | KHỚP |

## FINDING

### WP1761-DT1-F5 · P2 · `phep-kiem-buoc-thieu-quan-sat-dau-ra` · VÁ SINH LỖI MỚI (mang sang, nâng mức)

**Vị trí:** SPEC.md dòng 106–107 (E2), 150–152 (câu biện một fixture cho dòng 680), 288–289 (c124), 315–317 (N1), và dòng 24 (§0).

**Vấn đề:**

- r3 thay E2 bằng "cột CLI của bảng E6" và bỏ liệt kê riêng. Lý lẽ là sản phẩm in đúng một dòng cho mọi khối. Nhưng dòng CLI được in ở `main` (`ops/ci_provenance.py` dòng 1121–1123) từ các TRƯỜNG của khối. Một đột biến ở đó nên điều kiện được theo bất kỳ giá trị nào của khối, và chính phản chứng `v_dup_che_do` của danh sách đóng điều kiện theo `vh["ly_do"] == "che_do_khong_xac_dinh"`.
- E6 chọn một fixture cho mỗi dòng trả, nên 15 fixture chỉ cho 14 cặp (trạng thái, lý do). Lý do `che_do_khong_xac_dinh` ra ở dòng 511 (fixture `vh_nhom(dong=False)` của c106, cũng là fixture `nm_che_do` của E2 r2) và ở dòng 515 (`job_yaml={"env": …}` của c95.3, c114.2). Không fixture E6 nào cho lý do ấy.
- Vì vậy c124 viết đúng chữ r3 xanh với `v_dup_che_do`, và 28/28 ca cũ cũng xanh với bản này. N1 đòi bản ấy chết rc 3 ở ca F4 (c124), nên N1 ĐỎ theo cấu tạo. Executor theo đúng chữ không thể đạt N1 mà không đi ngoài đặc tả (protocol §3.2: finding cho thấy chính spec thiếu thì `blocked`).
- Theo chữ r2 (E2 có `nm_che_do`), cùng bản chết ở `c124.1`. Vậy đây là lỗi do bản vá r3 sinh ra, đúng loại mà mục đối chiếu của §8 nhằm bắt.
- Cùng cơ chế, ngoài danh sách đóng: bốn biến thể một điều kiện theo lý do xanh trên c124 r3 và trên 28/28 ca cũ. Ba biến thể theo ba lý do còn lại của dòng 680 (`job_khong_xac_dinh`, `tap_jobs_khong_du`, `job_khac_run_hoac_attempt`), một biến thể theo `d_job_yaml_khong_duy_nhat` (dòng 496). Độ mịn của chúng bằng `v_dup_che_do` và `v_dup_skipped`.
- Câu biện ở dòng 150–152 ("thuộc tính các ca F4, F9 đo … do dòng dựng khối quyết định") sai khi đo: `h3_dup_job_khong_xac_dinh` đổi số dòng CLI 1 → 2 chỉ ở một trong bốn lý do mà dòng 680 phục vụ.

**Tái hiện:** chạy `python3 -B "$T3" phan_chung`, `python3 -B "$T3" bien_the`, rồi `python3 -B "$T2" phan_chung` để đối chứng chữ r2.

```
PHAN_CHUNG F4 dup_failed c124 3 ('c124.1', '(<156#9cee723e6b>, <156#ad2795f5c2>, <156#30dfb1f410>)') | dung the ca no: True
PHAN_CHUNG F4 v_dup_skipped c124 3 ('c124.1', '(<158#09d5547f69>)') | dung the ca no: True
PHAN_CHUNG F4 v_dup_che_do c124 0 None | dung the ca no: False
(chữ r2) PHAN_CHUNG F4 v_dup_che_do c124 3 ('c124.1', '(<176#7b85836b66>)') | dung the ca no: True
N7 v_dup_che_do {0: 28} []
v_dup_che_do c116_wp1689_f2_dong_cli rc=0 | v_dup_che_do c100_vh_ket_luan rc=0 | v_dup_che_do c106_vh_header_chua_xac_thuc rc=0
E6 tap (trang_thai, ly_do) cua 15 fixture: 14 [… không có ('not_measured', 'che_do_khong_xac_dinh') …]
NGOAI_E6 511 che_do_khong_xac_dinh (c106.k=2 / c95.2) | dong [511] ('not_measured', 'che_do_khong_xac_dinh', None) byte 0 … | CLI ['BUOC_VAN_HANH: not_measured run=5 attempt=1 job=1 buoc=3 du_bon_moc=false\n']
BIEN_THE F4 h3_dup_job_khong_xac_dinh [('c124', 0, None)]
    doi chung goc / bien the: (1, ('not_measured', 'job_khong_xac_dinh')) / (2, ('not_measured', 'job_khong_xac_dinh'))
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F4 h3_dup_tap_jobs_khong_du [('c124', 0, None)]   … 28 ca c93-c120: ({0: 28}, [])
BIEN_THE F4 h3_dup_job_khac_run [('c124', 0, None)]        … 28 ca c93-c120: ({0: 28}, [])
BIEN_THE F4 h3_dup_d_job_yaml [('c124', 0, None)]          … 28 ca c93-c120: ({0: 28}, [])
```

**Đề xuất sửa** (vá theo lớp: một thay đổi chung cho DT1-F5, DT1-F8 và DT2-F1):

- Đổi trục của E6 từ "dòng trả" sang "loại khối": mỗi cặp (dòng, lý do) có fixture trong c93–c120, đo bằng truy vết 28 ca cũ như `liet_ke.py e6`, viết tay thành bảng có cột CLI và byte. Tối thiểu thêm:
  - 511 `che_do_khong_xac_dinh`: `nhom=[vh_nhom(dong=False)]`, của c106;
  - 515 `che_do_khong_xac_dinh`: `job_yaml={"env": {"CI_DANG_KY_X": "1"}}`, của c95.3;
  - 496 `d_job_yaml_khong_duy_nhat`: `job_yaml={"uses": "o/r/.github/workflows/x.yml@v1"}`;
  - 680 `job_khong_xac_dinh`: `jk={"conclusion": "skipped"}`;
  - 680 `tap_jobs_khong_du`: fixture của c110.2;
  - 680 `job_khac_run_hoac_attempt`: `jk={"run_id": 6}`;
  - các lý do khác của 511 đã có fixture ở c96, c97, c98.2, c99 và c120.
- c124 và c129 lặp mọi loại khối.
- Bỏ câu biện ở dòng 150–152 và câu suy ở E2. Ghi rõ rằng tập phải phủ là tập loại khối, không phải tập dòng.
- Sửa tối thiểu để gỡ P2: c124 lặp thêm hai fixture `che_do_khong_xac_dinh` nêu trên, mỗi fixture với dòng viết tay `BUOC_VAN_HANH: not_measured run=5 attempt=1 job=1 buoc=3 du_bon_moc=false`. Đã đo: trên master cả hai fixture in đúng một dòng ấy (`so dong: 1 | == [dong viet tay]: True`); trên `v_dup_che_do` cả hai in hai dòng (`so dong: 2 … False`).
- Không thêm phản chứng bắt buộc.

### WP1761-DT2-F1 · P3 · `bien-payload-khong-neo` · VÁ HỜ (mang sang)

**Vị trí:** SPEC.md dòng 152 ("Các nhánh có payload …") và dòng 281–285 (c121, c122).

**Vấn đề:**

- c121(b) và c122 nay đi qua 515, 517 và 518, mỗi dòng bằng một fixture. Bốn biến thể của lượt 2 đã chết. Nhưng dòng 515 trả `(dau[0].get("ly_do") if len(dau) == 1 else None) or "song_sinh_khong_dat"` kèm 166 byte payload. Ngoài `song_sinh_khong_dat` (fixture E6), nó còn ra `che_do_khong_xac_dinh` (đo được trên fixture của c95.3, và c95, c114 đi qua cặp này theo truy vết) và, theo mã ở dòng 379, `khong_co_trong_MOI`.
- Một bản làm băm sai, hay sai kiểu, chỉ khi lý do là `che_do_khong_xac_dinh` xanh trên c121/c122 r3 và trên 28/28 ca cũ. Ca c95 và c114 chỉ so (trạng thái, lý do, rc). Độ mịn của nó bằng `timed_out_hash` và `v_int_timed_out`: một điều kiện trên giá trị đi qua một dòng ghi payload.
- Đây đúng hình DT1-F2 của lượt 1 (một giá trị khác đi qua cùng nhánh ghi payload mà ca không lặp), nay ở trục lý do của dòng 515. Phần DT2-F1 đã nêu ở lượt 2 (515/517/518 không có ca kiểm) đã đóng; phần còn lại thuộc phạm vi câu "nếu băm chỉ sai ở 515 … thì không ca nào thấy" của chính finding ấy.
- Phụ (diễn đạt): c121(b) ghi "ba nhánh có payload của E6 mà E1 không đi qua: 515, 517, 518". Bảng E1 có dòng `success` đi qua 518; chỉ vế (a) của c121 loại nó ra.

**Tái hiện:** chạy `python3 -B "$T3" bien_the`, đọc hai dòng F1/F2 `h3_*`.

```
BIEN_THE F1 h3_bam_515_che_do [('c121', 0, None), ('c122', 0, None)]
    doi chung goc / bien the: (166, '3f7207dba8f4c', True, ('not_measured', 'che_do_khong_xac_dinh')) / (166, 'e3b0c44298fc1', False, ('not_measured', 'che_do_khong_xac_dinh'))
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F2 h3_int_515_che_do [('c122', 0, None), ('c121', 0, None)]
    doi chung goc / bien the: (166, '3f7207dba8f4c', True, ('not_measured', 'che_do_khong_xac_dinh')) / (166, '1', False, ('not_measured', 'che_do_khong_xac_dinh'))
    28 ca c93-c120: ({0: 28}, [])
```

**Đề xuất sửa:**

- Chung với DT1-F5: c121 và c122 lặp mọi loại khối có payload, tức 509 × E1, 513 × E1, 515 × {`song_sinh_khong_dat`, `che_do_khong_xac_dinh`}, 517 và 518. Byte viết tay của 515 `che_do_khong_xac_dinh` là `VH_BYTE`. Luật kiểu áp ở mọi loại.
- Sửa câu "mà E1 không đi qua" thành "mà vế (a) không đi qua".
- Không thêm phản chứng bắt buộc.

### WP1761-DT1-F8 · P3 · `conclusion-khong-chung-minh-rc` · VÁ HỜ (mang sang)

**Vị trí:** SPEC.md dòng 125–153 (E6, câu biện ở dòng 150–152) và dòng 304–305 (c129).

**Vấn đề:**

- E6 nay là bảng đo đủ 15 dòng, đo lại khớp, và c129 lặp đủ bảng. `drop_rc_key`, `v_drop_rc_buoc_loi` và ba biến thể của lượt 2 đều chết.
- Nhưng r3 gộp nhánh `else` của `thu` (bốn lý do chọn ở dòng 677–678) thành một fixture, với câu biện "sự hiện diện của khoá do dòng dựng khối quyết định". Câu ấy sai khi đo: `h3_drop_rc_680_job_khong_xac_dinh` bỏ khoá ở dòng 680 chỉ khi `ly_do == "job_khong_xac_dinh"`, và xanh trên c129 r3 lẫn 28/28 ca cũ.
- Dòng 511 cũng mang nhiều lý do. `h3_drop_rc_511_che_do` làm c106 chết rc 4 `KeyError: 'rc_suy_tu_conclusion'`, tức đúng nguyên văn triệu chứng của nợ F9, trong khi c129 r3 xanh vì fixture 511 của E6 là `payload_ngoai_cua_so`.
- DT1-F8 ở lượt 1 nêu đích danh "ít nhất là các nhánh mà c100, c103, c106 và c114 đi qua". c106 đi qua (511, `che_do_khong_xac_dinh`) và c114 đi qua (515, `che_do_khong_xac_dinh`), mà cả hai cặp đều không thuộc 15 fixture.
- Về độ mịn: tiền lệ H6 của lượt 2 loại một biến thể F7 vì nó cần hai điều kiện, mịn hơn mọi phản chứng F7 của danh sách đóng. Ở đây biến thể chỉ cần một điều kiện, đặc tả tự khẳng định thuộc tính do dòng quyết định (sai khi đo), và bản 511 tái hiện triệu chứng nợ F9 trên một ca cũ. Reviewer vì vậy xếp nó cùng cơ chế. Ghi nhận công bằng: r3 làm đúng đề xuất "15 nhánh" của lượt 2; phần sót này lượt 2 chưa đo.

**Tái hiện:** chạy `python3 -B "$T3" bien_the`, đọc hai dòng F9 `h3_*`.

```
BIEN_THE F9 h3_drop_rc_511_che_do [('c129', 0, None)]
    doi chung goc / bien the: (True, ('not_measured', 'che_do_khong_xac_dinh')) / (False, ('not_measured', 'che_do_khong_xac_dinh'))
    28 ca c93-c120: ({0: 27, 4: 1}, [('c106', 4, "HONG:c106_vh_header_chua_xac_thuc:KeyError: 'rc_suy_tu_conclusion'")])
BIEN_THE F9 h3_drop_rc_680_job_khong_xac_dinh [('c129', 0, None)]
    doi chung goc / bien the: (True, ('not_measured', 'job_khong_xac_dinh')) / (False, ('not_measured', 'job_khong_xac_dinh'))
    28 ca c93-c120: ({0: 28}, [])
```

**Đề xuất sửa:**

- Chung với DT1-F5: c129 lặp mọi loại khối, tối thiểu thêm 511 và 515 × `che_do_khong_xac_dinh` (fixture của c106 và c95.3), cùng ba lý do còn lại của dòng 680.
- Bỏ câu biện "do dòng dựng khối quyết định".
- Không thêm phản chứng bắt buộc.

### WP1761-DT1-F10 · P3 · `chi-them-khong-chan-gan-lai-ten-cu` · VÁ HỜ (mang sang)

**Vị trí:** SPEC.md dòng 324–333 (N6(b)) và dòng 336–337 (đột biến làm N6 đổi màu).

**Vấn đề:**

- N6(b) r3 là danh sách cho phép theo LOẠI câu lệnh và tên ĐÍCH. Nó chặn đủ bảy dạng của H9 lượt 2, nhưng không xét các BIỂU THỨC chạy lúc nạp bên trong câu lệnh được phép.
- Bảy dạng sau qua N6(b), vẫn có 0 dòng xoá ở `numstat`, mà gán lại hay sửa tên cấp đầu cũ:
  1. phép gán tên mới có vế phải là walrus gán lại tên cũ: `(vh_tt := …)`;
  2. vế phải sửa tại chỗ một đối tượng cũ: `VH_SINH.append(…)`;
  3. vế phải ghi qua `globals().update(…)`;
  4. `class` tên mới mà thân lớp ghi `globals()[…]`;
  5. `def` tên mới mà giá trị mặc định ghi `globals()`;
  6. AnnAssign tên mới mà chú thích ghi `globals()`;
  7. phần tử chèn vào `DOT_BIEN` có tác dụng phụ trước khi trả về đúng bộ bốn, đổi `_KIEU_C76`, một bảng của ca cũ.
- Đây vẫn là gốc "danh sách CẤM không bao giờ đủ" của §8: danh sách cho phép theo cú pháp cấp câu lệnh để biểu thức bên trong làm việc cấm.
- Phụ (diễn đạt): "(3)" được gọi là một "loại" nhưng thực ra là ngoại lệ cho hai literal.

**Tái hiện:** chạy `python3 -B "$T3" n6`. Script dựng head hợp lệ: chèn một hàng vào hai literal, một ca `@ca` và một helper sau c120 (trước khối `main`), và một phép gán tên mới. Rồi nó thêm từng dạng, và chạy cả N6(b) theo chữ r3 lẫn phép so không gian tên.

```
N6b hop le: … -> vi pham danh sach cho phep: [] | so khong gian ten, ten cu doi: ['DOT_BIEN', 'VH_DAU_GIET']
N6b dac_ta/2: def vh_tt -> vi pham …: ['FunctionDef:vh_tt'] | … ['DOT_BIEN', 'VH_DAU_GIET', 'vh_tt']
N6b dac_ta/2: setattr(sys.modules[__name__], 'vh_tt', ...) -> vi pham …: ['Expr:'] | … ['DOT_BIEN', 'VH_DAU_GIET', 'vh_tt']
N6b r3: gan ten moi, ve phai walrus gan lai vh_tt -> vi pham danh sach cho phep: [] | … ['DOT_BIEN', 'VH_DAU_GIET', 'vh_tt']
N6b r3: gan ten moi, ve phai sua VH_SINH -> vi pham danh sach cho phep: [] | … ['DOT_BIEN', 'VH_DAU_GIET', 'VH_SINH', 'VH_WF_SINH']
N6b r3: gan ten moi, ve phai globals().update -> vi pham danh sach cho phep: [] | … ['DOT_BIEN', 'VH_DAU_GIET', 'vh_cli']
N6b r3: class ten moi, than lop gan globals -> vi pham danh sach cho phep: [] | … ['DOT_BIEN', 'VH_DAU_GIET', 'vh_tt']
N6b r3: def ten moi, gia tri mac dinh gan globals -> vi pham danh sach cho phep: [] | … ['DOT_BIEN', 'VH_DAU_GIET', 'vh_tt']
N6b r3: AnnAssign ten moi, chu thich gan globals -> vi pham danh sach cho phep: [] | … ['DOT_BIEN', 'VH_DAU_GIET', 'vh_cli']
N6b r3: phan tu chen vao DOT_BIEN mang tac dung phu (ten cu dinh nghia TRUOC DOT_BIEN) -> vi pham danh sach cho phep: [] | … ['DOT_BIEN', 'VH_DAU_GIET', '_KIEU_C76']
```

**Đề xuất sửa:**

- Thêm vào N6(b) phép so không gian tên sau khi nạp. Nạp tệp của master và của HEAD thành hai mô-đun riêng (không chạy `main`). Mọi tên cấp đầu của master, trừ `DOT_BIEN`, `VH_DAU_GIET` và `CA`, phải giữ đúng định nghĩa:
  - hàm: so mã byte, hằng và tên, không so số dòng;
  - lớp: so tập thuộc tính;
  - dữ liệu: so `repr` có kiểu, sau khi bỏ địa chỉ.

  Ba tên trừ ra đã do N6(a) đo. Phép so này bắt cả 14 dạng ở trên, và với head hợp lệ chỉ báo `DOT_BIEN`, `VH_DAU_GIET`.
- Cách khác là mở rộng danh sách cho phép: cấm `NamedExpr` và mọi lời gọi trong vế phải, giá trị mặc định, chú thích, decorator, thân lớp và phần tử chèn. Cách ấy dài hơn và vẫn là liệt kê.
- Sửa chữ "(3)" thành một ngoại lệ.
- Không thêm phản chứng bắt buộc.

## Bản ghi verdict_lop.v1 · dac_ta/3

Kiểm bằng lệnh sau, chạy từ `cay-kho/`:

```
python3 -B .claude/dev/packet_loop.py kiem-verdict <tệp dac_ta-3> --truoc <dac_ta-2.json của 310037de>
```

Kết quả: `kiem-verdict HỢP LỆ: wp1761 dac_ta-3 ket_luan=changes_requested`, rc 0. Cùng bản ghi mà mang `luot: 2` thì bị từ chối: `kiem-verdict: chuyển tiếp: tiền nhiệm không phải lượt ngay trước`, rc 12.

Theo Q5 ràng buộc 3, `bang_lop` có đúng bốn lớp còn mở ở lượt 2. Cả bốn đều có finding ở lượt này, nên mang `mo`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1761",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "98072f3f0ed8b33cd44a63a77bd0c8ddfdaa13607b92d8e624fc85d9e096751c",
  "luc": "2026-12-18T05:12:44Z",
  "reviewer": {
    "provider": "claude",
    "model_family": "claude"
  },
  "nguon": "VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "WP1761-DT1-F5",
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "muc": "P2"
    },
    {
      "id": "WP1761-DT1-F8",
      "class_slug": "conclusion-khong-chung-minh-rc",
      "muc": "P3"
    },
    {
      "id": "WP1761-DT1-F10",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "muc": "P3"
    },
    {
      "id": "WP1761-DT2-F1",
      "class_slug": "bien-payload-khong-neo",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "bien-payload-khong-neo",
      "finding_ids": [
        "WP1761-DT2-F1"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "finding_ids": [
        "WP1761-DT1-F5"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "conclusion-khong-chung-minh-rc",
      "finding_ids": [
        "WP1761-DT1-F8"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "finding_ids": [
        "WP1761-DT1-F10"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "WP1761-DT1-F5",
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Mô phỏng c124 theo chữ r3 (lặp đúng 15 fixture E6, so nguyên dòng CLI viết tay): ba biến thể h_dup_* của dac_ta/2 nay chết ở c124.1, nhưng phản chứng v_dup_che_do của danh sách đóng SỐNG (c124 rc 0; N7 28/28 xanh; CLI --mot-ca c116, c100, c106 rc 0), vì 15 fixture E6 chỉ cho 14 cặp (trạng thái, lý do), không có che_do_khong_xac_dinh — cặp E2 r2 có và c124 theo chữ r2 giết được ở c124.1. N1 đỏ theo cấu tạo. Cùng cơ chế: h3_dup_job_khong_xac_dinh, h3_dup_tap_jobs_khong_du, h3_dup_job_khac_run, h3_dup_d_job_yaml (một điều kiện theo lý do; gốc in 1 dòng, biến thể 2) xanh trên c124 r3 và 28/28 ca cũ."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F8",
      "class_slug": "conclusion-khong-chung-minh-rc",
      "nhan": "VÁ HỜ",
      "bang_chung": "E6 đo lại khớp 15/15 ô; c129 r3 giết drop_rc_key, v_drop_rc_buoc_loi và h_drop_rc_thu_else/chua_xong/job_null của dac_ta/2 (c129.1: (680,), (499,), (513,)). Nhưng câu biện 'sự hiện diện của khoá do dòng dựng khối quyết định' sai khi đo: h3_drop_rc_680_job_khong_xac_dinh (bỏ khoá ở dòng 680 chỉ khi ly_do = job_khong_xac_dinh) xanh trên c129 r3 và 28/28; h3_drop_rc_511_che_do làm c106 chết rc 4 KeyError 'rc_suy_tu_conclusion' (triệu chứng nợ F9) trong khi c129 r3 xanh — c106 là ca DT1-F8 lượt 1 nêu đích danh."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F10",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "nhan": "VÁ HỜ",
      "bang_chung": "Cài N6(b) r3 theo chữ (cho phép theo loại câu lệnh và tên đích): head hợp lệ qua; đủ bảy dạng của dac_ta/2 đỏ. Nhưng bảy dạng mới qua N6(b) mà vẫn gán lại hay sửa tên cấp đầu cũ bằng biểu thức bên trong câu lệnh được phép: walrus ở vế phải (vh_tt), VH_SINH.append ở vế phải, globals().update ở vế phải (vh_cli), thân lớp mới, giá trị mặc định của def mới, chú thích AnnAssign, phần tử chèn vào DOT_BIEN có tác dụng phụ (_KIEU_C76). Phép so không gian tên sau khi nạp bắt cả 14 dạng; head hợp lệ chỉ đổi DOT_BIEN, VH_DAU_GIET."
    },
    {
      "finding_id_truoc": "WP1761-DT2-F1",
      "class_slug": "bien-payload-khong-neo",
      "nhan": "VÁ HỜ",
      "bang_chung": "c121/c122 r3 lặp thêm 515/517/518: h_bam_thieu_dau_duong, h_bam_song_sinh, h_bam_passed, h_int_thieu_dau_duong của dac_ta/2 nay chết ở c121.2/c122.1; nguồn dòng success sửa đúng (h_bam_passed chết ở c93.2, c98.4). Nhưng dòng 515 mang nhiều lý do và E6 chỉ lấy song_sinh_khong_dat: h3_bam_515_che_do và h3_int_515_che_do (băm rỗng / sha256 = 1 chỉ khi lý do là che_do_khong_xac_dinh) xanh trên c121/c122 r3 và 28/28 ca cũ; đối chứng trên fixture c95.3: gốc băm khớp, biến thể không."
    }
  ]
}
```

## Tái lập

Chạy từ thư mục chứa VERDICT.md, tức thư mục có SPEC.md, SPEC-R2.md, VERDICT-DAC-TA-1.md, VERDICT-DAC-TA-2.md, `phan-chung/` và `cay-kho/`. Khối dưới dựng một thư mục chạy gồm liên kết tới các tệp ấy, cộng `SPEC-R1.md` trích từ `237cb5d`. Nó trích năm script vào thư mục tạm `$D`: một từ VERDICT-DAC-TA-1.md, ba từ VERDICT-DAC-TA-2.md (đổi đường dẫn từ `VERDICT.md` sang tên tệp ở đây), và một từ tệp này. Script chỉ đọc `cay-kho/`; mọi bản biến thể được ghi vào `tempfile.mkdtemp()` dưới `TMPDIR`.

Thời lượng đo được (máy 4 lõi):

- `$T1`: khoảng 8 phút cho chín chế độ, riêng `n7` khoảng 6 phút.
- `$T2 bien_the` và `$T3 bien_the`: mỗi lệnh khoảng 6–8 phút.
- `liet_ke.py e6`: vài phút, vì chạy dưới `sys.settrace`.
- `--vh-dau-giet`: 1 phút 46 giây. Bộ nhẹ: 4 phút 16 giây.
- Các chế độ còn lại: dưới 1 phút mỗi chế độ.

~~~bash
W=$(pwd); R=$(mktemp -d); D=$(mktemp -d); export D TMPDIR=$(mktemp -d)
for f in SPEC.md SPEC-R2.md VERDICT.md VERDICT-DAC-TA-1.md VERDICT-DAC-TA-2.md phan-chung cay-kho; do ln -s "$W/$f" "$R/$f"; done
git -C cay-kho show 237cb5d:ops/specs/wp1761.md > "$R/SPEC-R1.md"   # $T2 yaml cần SPEC-R1.md (sha256 d9672d17…072dc5)
cd "$R" && python3 -B - <<'EXTRACT'
import os, re
from pathlib import Path
for src, n in (("VERDICT-DAC-TA-1.md", 1), ("VERDICT-DAC-TA-2.md", 3), ("VERDICT.md", 1)):
    blocks = re.findall(r'<!-- do: ([a-z_0-9]+\.py) -->\n~~~python\n(.*?)\n~~~', Path(src).read_text(encoding='utf-8'), re.S)
    assert len(blocks) == n, (src, len(blocks))
    for name, code in blocks:
        (Path(os.environ['D']) / name).write_text(code + '\n', encoding='utf-8')
EXTRACT
T1="$D/tai_lap_1761.py"; T2="$D/tai_lap_1761_r2.py"; T3="$D/tai_lap_1761_r3.py"
# (1) khối tái lập của hai lượt trước, nay trên SPEC r3 (khối YAML 22 mục không đổi)
for m in yaml reviewer goc phan_chung bien_the bang dbt gan_lai n7; do python3 -B "$T1" $m; done
for m in khai yaml goc phan_chung bien_the n6 dbt; do python3 -B "$T2" $m; done
python3 -B "$D/liet_ke.py" tat_ca
# (2) phép đo lượt 3: bảng E6, chín ca theo chữ r3, biến thể săn, N6(b) theo chữ r3 và phép so không gian tên
for m in e6 goc phan_chung bien_the n6; do python3 -B "$T3" $m; done
# (3) nền N1, nền N3 (bộ nhẹ), kiểm chéo N7 bằng CLI
(cd cay-kho && time python3 -B ops/ci_provenance_test.py --vh-dau-giet)
(cd cay-kho && time CI_PROVENANCE_KHONG_DOT_BIEN=1 python3 -B ops/ci_provenance_test.py)
(cd cay-kho && for cap in hash_int:c115 hash_dict:c115 hash_prefix_0:c115 hash_prefix_1:c115 extra_join_env:c118 extra_join_env:c107 extra_join_no_job:c107 drop_rc_key:c93 drop_rc_key:c119 v_drop_rc_buoc_loi:c100 v_dup_che_do:c116 v_dup_che_do:c100 v_dup_che_do:c106 timed_out_hash:c115 on_key_true_to_1:c118; do
  n=${cap%%:*}; ca=$(python3 -B -c "import sys; sys.path.insert(0, 'ops'); import ci_provenance_test as t; print(next(c for c in t.CA if c.startswith('${cap##*:}_')))")
  CI_PROVENANCE_MA=../phan-chung/$n.py python3 -B ops/ci_provenance_test.py --mot-ca "$ca" > /dev/null; echo "$n $ca rc=$?"; done)
# (4) tập nhánh cục bộ và ai-dang-giu
(cd cay-kho && comm -23 <(git ls-remote --heads origin | sed 's#.*refs/heads/##' | sort) <(git for-each-ref --format='%(refname:lstrip=3)' refs/remotes/origin | grep -vx HEAD | sort) | wc -l)
(cd cay-kho && python3 -B ops/lease_publish.py ai-dang-giu ops/ci_provenance_test.py | tail -1)
# (5) sáu mục sổ theo Q6 (GET công khai, không ghi), và bản ghi Q5 của lượt này kiểm với tiền nhiệm
curl -s 'https://api.github.com/repos/ducthangho/tra-luat/issues/1761/comments?per_page=100' -o "$D/c1761.json"
python3 -B "$D/q6.py" "$D/c1761.json" 2026-12-18T03:48:35Z
python3 -B - <<'JSON' > "$D/dac_ta-3.json"
import re
from pathlib import Path
print(re.search(r'## Bản ghi verdict_lop.v1 · dac_ta/3.*?```json\n(.*?)\n```', Path('VERDICT.md').read_text(encoding='utf-8'), re.S)[1])
JSON
git -C cay-kho show 310037de:ops/specs/wp1761/review/verdict_lop/dac_ta-2.json > "$D/dac_ta-2.json"
(cd cay-kho && python3 -B .claude/dev/packet_loop.py kiem-verdict "$D/dac_ta-3.json" --truoc "$D/dac_ta-2.json")
git -C cay-kho status --porcelain --ignored | wc -l   # phải là 0
~~~

<details>
<summary>tai_lap_1761_r3.py</summary>

<!-- do: tai_lap_1761_r3.py -->
~~~python
"""Tái lập phép đo của reviewer wp1761 dac_ta/3 trên SPEC r3 (sha256 98072f3f…). Chạy từ thư mục chứa VERDICT.md (có SPEC.md,
phan-chung/, cay-kho/). Chỉ ĐỌC cay-kho; bản biến thể ghi vào thư mục tạm (tempfile). Mô phỏng c121–c129 theo CHỮ của SPEC r3
§6.1/§6.3 — phép đo của reviewer, KHÔNG phải mã bàn giao. Chốt dùng chính `vh_chot` của tệp test (thẻ, cửa sổ 200 ký tự như N1).
Chế độ: e6 · goc · phan_chung · bien_the · n6 · n7
"""
import ast, copy, hashlib, re, subprocess, sys, tempfile, time, types, yaml
from collections import Counter
from pathlib import Path

R = Path.cwd()
K = R / "cay-kho"
BT = Path(tempfile.mkdtemp(prefix="bt1761r3_"))
sys.path.insert(0, str(K / "ops"))
import ci_provenance_test as t   # noqa: E402

GOC = t.MA
SRC = GOC.read_text(encoding="utf-8")
SPEC = yaml.safe_load(re.search(r"^```yaml\n(.*?)^```", (R / "SPEC.md").read_text(encoding="utf-8"), re.M | re.S)[1])
LOI = ("failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale")
NO_CA = {f"F{i}": f"c{120 + i}" for i in range(1, 10)}
NEO_VH = re.compile(r"\| thuc=(.*) \[(c[0-9]+(?:\.[0-9]+)+)\]\Z", re.S)   # regex của `--vh-dau-giet`


# ---------- helper mô phỏng (tiền tố s_) ----------
def s_bk(a, b):   # so có kiểu, PHÂN BIỆT kiểu khoá dict (c126)
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        ka = {(type(x).__name__, repr(x)): x for x in a}
        kb = {(type(x).__name__, repr(x)): x for x in b}
        return set(ka) == set(kb) and all(s_bk(a[ka[k]], b[kb[k]]) for k in ka)
    if type(a) in (list, tuple):
        return len(a) == len(b) and all(s_bk(x, y) for x, y in zip(a, b))
    return a == b


def s_boc(nk):   # c125: bọc KHÔNG lọc, ghi mọi lời gọi (khung trực tiếp, hàm, chụp sâu workflow); không ném vì hình lạ
    def sua(m):
        for ten, vt in (("ghep_buoc", 2), ("do_dau_duong", 3)):
            goc = getattr(m, ten)
            def w(*a, _goc=goc, _ten=ten, _vt=vt, **k):
                try:
                    kg = sys._getframe(1).f_code.co_name
                except Exception as e:   # pragma: no cover
                    kg = ("khung?", type(e).__name__)
                try:
                    wf = copy.deepcopy(a[_vt]) if len(a) > _vt else ("thieu_doi_so", len(a))
                except Exception as e:
                    wf = ("khong_chup", type(e).__name__)
                nk.append((kg, _ten, wf))
                return _goc(*a, **k)
            setattr(m, ten, w)
    return sua


def s_bam(r):
    p = r.kq.get("payload") if type(r.kq) is dict else None
    bam = p.get("sha256") if type(p) is dict else None
    return bam, type(bam) is str and type(r.byte) is bytes and bam == hashlib.sha256(r.byte).hexdigest()


def s_bo3(kq):
    return (kq.get("trang_thai"), kq.get("ly_do"), kq.get("rc_suy_tu_conclusion", "VANG")) if type(kq) is dict else ("KQ", repr(kq)[:40])


def s_cli(r):
    return re.findall(r"^BUOC_VAN_HANH:[^\n]*\n?", r.out, re.M)


def s_thieu(m):   # fixture c110.2: tập job không đủ
    goc = m.lay_trang
    m.lay_trang = lambda goi, url, khoa: goc(goi, url, khoa) | ({"du": False} if khoa == "jobs" else {})


# ---------- bảng liệt kê viết tay: CHÉP từ SPEC r3 §6.1 ----------
E1 = (None, "neutral", "khac_la") + LOI
L = "BUOC_VAN_HANH: {} run=5 attempt=1 job={} buoc={} du_bon_moc=false\n"
PL_517 = ('{"ma": "x"}', "{}", '{"workflow": "a"}')
E6 = [   # (dòng, fixture vh(**kw), (trạng thái, lý do, rc suy), byte, băm khớp, (CLI job, CLI buoc)) — đúng bảng E6 của SPEC r3
    (480, dict(jk={"steps": 1}), ("not_measured", "steps_rest_sai_dang", None), 0, None, (1, None)),
    (484, dict(job_yaml={"strategy": {"matrix": {"label": ["x"]}}}), ("not_measured", "job_ma_tran_hoac_ten_bieu_thuc", None), 0, None, (1, None)),
    (488, dict(buoc_yaml=[{"run": t.VH_RUN, "env": dict(t.VH_ENV)}] * 2), ("not_measured", "buoc_khong_duy_nhat", None), 0, None, (1, None)),
    (491, dict(buoc_yaml=[{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}]), ("not_measured", "khong_co_trong_BUOC_VAN_HANH", None), 0, None, (1, None)),
    (496, dict(buoc_yaml=t.vh_buoc(), buoc_sau=True, dao_so=True), ("not_measured", "b_ten_buoc_lech", None), 0, None, (1, None)),
    (499, dict(buoc_rest={"status": "in_progress", "conclusion": None}), ("not_measured", "buoc_chua_xong", None), 0, None, (1, 3)),
    (501, dict(buoc_rest={"conclusion": "skipped"}), ("skipped", None, None), 0, None, (1, 3)),
    (503, dict(buoc_rest={"conclusion": "failure"}), ("failed", "buoc_khong_success", None), 0, None, (1, 3)),
    (509, dict(jk={"conclusion": "failure"}), ("failed", "job_khong_success", 0), 166, True, (1, 3)),
    (511, dict(nhom=[t.vh_nhom() + [f"{t.vh_g(16)} {t.VH_JSON[0]}"]], jk={"conclusion": None}), ("not_measured", "payload_ngoai_cua_so", None), 0, None, (1, 3)),
    (513, dict(jk={"conclusion": None}), ("not_measured", "job_khong_success", 0), 166, True, (1, 3)),
    (515, dict(nhom=[t.vh_nhom(in_lai=[])]), ("not_measured", "song_sinh_khong_dat", None), 166, True, (1, 3)),
    (517, dict(nhom=[t.vh_nhom(pl=PL_517)]), ("failed", "thieu_dau_duong", 0), 33, True, (1, 3)),
    (518, dict(), ("passed", None, 0), 166, True, (1, 3)),
    (680, dict(khoa="khac", jk={"run_id": 6}), ("not_measured", "khong_co_trong_BUOC_VAN_HANH", None), 0, None, (None, None)),
]
PAYLOAD_E6 = {515: t.VH_BYTE, 517: "".join(x + "\n" for x in PL_517).encode(), 518: t.VH_BYTE}   # c121 (b): payload viết tay của fixture
E3 = ([("moc_gate", "ghep_buoc"), ("moc_gate", "do_dau_duong")] + [("_vh_nhat_quan", "ghep_buoc")] * 3
      + [("_vh_log", "ghep_buoc")] * 2 + [("_vh_log", "do_dau_duong")])
_B = [{"uses": "actions/checkout@v4"}]
_E = {"run": t.VH_RUN, "env": {"GH_TOKEN": "${{ github.token }}"}}
_KHAC = {"runs-on": "ubuntu-latest", "steps": [{"run": "echo khac"}]}
WF = {"mac_dinh": ({"jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [_E]}}},
                   {"jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [{"run": t.VH_RUN}]}}}),
      "giau": ({"permissions": {"contents": "read"}, "jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [_E], "timeout-minutes": 7}, "khac": _KHAC}},
               {"permissions": {"contents": "read"}, "jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [{"run": t.VH_RUN}], "timeout-minutes": 7}, "khac": _KHAC}})}
E4 = [("khong_co_trong_BUOC_VAN_HANH", dict(buoc_yaml=[{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}])),
      ("buoc_khong_duy_nhat", dict(buoc_yaml=[{"run": t.VH_RUN, "env": dict(t.VH_ENV)}] * 2)),
      ("job_ma_tran_hoac_ten_bieu_thuc", dict(job_yaml={"strategy": {"matrix": {"label": ["x"]}}})),
      ("steps_rest_sai_dang", dict(jk={"steps": 1})),
      ("b_ten_buoc_lech", dict(buoc_yaml=t.vh_buoc(), buoc_sau=True, dao_so=True))]
E5 = [(0, None), (0, [("canh", 0)]), (1, None), (1, [("canh", 0)] * 2), (1, [("canh", 1), ("canh", 0)])]
TIEM = {"trang_thai": "not_measured", "ly_do": "tiem", "so_buoc": 0}
# Fixture CÓ SẴN trong c93–c120 cho các lý do mà E6 KHÔNG có (đo ở chế độ e6; dùng làm đối chứng của biến thể săn)
LY_DO_NGOAI_E6 = [
    ("511 che_do_khong_xac_dinh (c106.k=2 / c95.2)", dict(nhom=[t.vh_nhom(dong=False)])),
    ("515 che_do_khong_xac_dinh (c95.3)", dict(job_yaml={"env": {"CI_DANG_KY_X": "1"}})),
    ("496 d_job_yaml_khong_duy_nhat", dict(job_yaml={"uses": "o/r/.github/workflows/x.yml@v1"})),
    ("680 job_khong_xac_dinh (E1 skipped)", dict(jk={"conclusion": "skipped"})),
    ("680 tap_jobs_khong_du (c110.2)", dict(sua=s_thieu)),
    ("680 job_khac_run_hoac_attempt", dict(jk={"run_id": 6})),
]


# ---------- truy vết nhánh: dòng `return` của do_buoc_van_hanh, hay dòng gọi khoi_van_hanh trong `thu` ----------
def truy(ham):
    hit = []
    ten_ma = str(t.MA)
    def tr(frame, ev, arg):
        co = frame.f_code
        if co.co_filename != ten_ma:
            return None
        if co.co_name == "do_buoc_van_hanh":
            def loc(f, e, a):
                if e == "return":
                    hit.append(f.f_lineno)
                return loc
            return loc
        if co.co_name == "khoi_van_hanh" and ev == "call" and frame.f_back and frame.f_back.f_code.co_name == "thu":
            hit.append(frame.f_back.f_lineno)
        return None
    sys.settrace(tr)
    try:
        r = ham()
    finally:
        sys.settrace(None)
    return r, hit


# ---------- chín ca mô phỏng theo CHỮ SPEC r3 §6.3 ----------
def c121():
    m = tuple(t.nap().LOI_JOB)
    t.vh_chot(m == LOI, "c121.1", "F1 LOI_JOB viết tay khớp module", m)
    sai = []
    for nhan, kw, cho in [(repr(kl), dict(jk={"conclusion": kl}), t.VH_BYTE) for kl in E1] + [(str(d), kw, PAYLOAD_E6[d]) for d, kw, *_ in E6 if d in PAYLOAD_E6]:
        r = t.vh(**kw)
        bam, ok = s_bam(r)
        if not (r.byte == cho and ok):
            sai.append((nhan, len(r.byte) if type(r.byte) is bytes else None, bam if type(bam) is str else repr(bam)))
    t.vh_chot(not sai, "c121.2", "F1 byte tệp và TRỌN băm công bố: E1 (a) và nhánh 515/517/518 của E6 (b)", tuple(sai))


def c122():
    sai = []
    for nhan, kw in [(repr(kl), dict(jk={"conclusion": kl})) for kl in E1] + [(str(d), kw) for d, kw, *_ in E6 if d in PAYLOAD_E6]:
        r = t.vh(**kw)
        bam, ok = s_bam(r)
        if not (type(bam) is str and len(bam) == 64 and re.fullmatch(r"[0-9a-f]{64}", bam) and ok):
            sai.append((nhan, repr(bam)))
    t.vh_chot(not sai, "c122.1", "F2 sha256 công bố là str 64 hex thường bằng băm byte tệp, đúng tập của c121", tuple(sai))


def c123():
    r = t.vh(jk={"conclusion": None})
    bam, ok = s_bam(r)
    t.vh_chot(ok, "c123.1", "F3 băm công bố ở nhánh job null", bam)   # repr trần ≤ 110 ký tự: vh_rut không nén


def c124():   # r3: lặp ĐỦ 15 nhánh E6, so nguyên dòng với cột CLI của E6
    sai = []
    for d, kw, (tt, _, _), _, _, (job, buoc) in E6:
        ds = s_cli(t.vh(**kw))
        if ds != [L.format(tt, job, buoc)]:
            sai.append((d, len(ds), tuple(ds)))
    t.vh_chot(not sai, "c124.1", "F4 đúng một dòng BUOC_VAN_HANH kết LF, nguyên văn, trên 15 nhánh E6", tuple(sai))


def c125():
    thuc = []
    for ten, fx in (("mac_dinh", lambda s: t.vh(sua=s)), ("giau", t.n89_vh_giau)):
        nk = []
        fx(s_boc(nk))
        goc, sinh = WF[ten]
        ds = [(a, b) for a, b, _ in nk]
        lech = [i for i, (a, _, w) in enumerate(nk) if not s_bk(w, goc if a == "moc_gate" else sinh)]
        if ds != E3 or lech:
            thuc.append((ten, len(ds), tuple(x for x in ds if x not in E3), tuple(lech)))
    t.vh_chot(not thuc, "c125.1", "F5 nhật ký MỌI lời gọi đường cũ: danh sách có thứ tự và workflow có kiểu", tuple(thuc))


def c126():
    tu = (s_bk({1: "v"}, {True: "v"}), s_bk({"a": 7}, {"a": 7.0}), s_bk({"a": [1, {True: 2}]}, {"a": [1, {True: 2}]}))
    t.vh_chot(tu == (False, False, True), "c126.1", "F6 helper so phân biệt kiểu khoá", tu)
    nk = []
    t.vh(sua=s_boc(nk), wf_them={True: {"push": None}})
    goc, sinh = (w | {True: {"push": None}} for w in WF["mac_dinh"])
    lech = tuple(sorted({repr(k) for a, _, w in nk if not s_bk(w, goc if a == "moc_gate" else sinh) for k in (w if type(w) is dict else {})}))
    t.vh_chot(len(nk) == 8 and not lech, "c126.2", "F6 workflow đường cũ nhận, khoá gốc `on` (True)", (len(nk), lech))


def c127():
    sai = []
    for ly_do, kw in E4:
        for kl in LOI:
            th = s_bo3(t.vh(**(dict(kw) | {"jk": dict(kw.get("jk") or {}) | {"conclusion": kl}})).kq)
            if th != ("not_measured", ly_do, None):
                sai.append((ly_do, kl, th))
    t.vh_chot(not sai, "c127.1", "F7 năm lý do bậc 1 × sáu LOI_JOB", tuple(sai))


def c128():
    sai = []
    for k, ds in E5:
        sua, _ = t.vh_boc(gia_ghep=(dict(TIEM), ds), ghep_thu=k)
        th = s_bo3(t.vh(sua=sua).kq)
        if th != ("not_measured", "tiem", None):
            sai.append((k, ds, th))
    t.vh_chot(not sai, "c128.1", "F8 hình kết quả ghép của E5", tuple(sai))


def c129():   # r3: ĐỦ 15 nhánh E6, chỉ đo sự hiện diện của khoá
    vang = []
    for d, kw, *_ in E6:
        kq = t.vh(**kw).kq
        if not (type(kq) is dict and "rc_suy_tu_conclusion" in kq):
            vang.append(d)
    t.vh_chot(not vang, "c129.1", "F9 khoá rc_suy_tu_conclusion có mặt trên 15 nhánh E6", tuple(vang))


CAC_CA = dict(c121=c121, c122=c122, c123=c123, c124=c124, c125=c125, c126=c126, c127=c127, c128=c128, c129=c129)


def chay(ca):   # như chay_ca: 0 đạt · 3 TinHieuChotCa · 4 lỗi vô can; trả (rc, (thẻ, giá trị) theo regex của --vh-dau-giet)
    try:
        CAC_CA[ca]()
    except t.TinHieuChotCa as e:
        ra = f"DO:{ca}_mo_phong:{e}".strip()[-200:]
        m = NEO_VH.search(ra)
        return 3, (m[2], m[1]) if m else ("KHONG_KHOP_REGEX", ra[-80:])
    except Exception as e:
        return 4, f"{type(e).__name__}: {e}"[:120]
    return 0, None


def ban(ten, neo, thay):
    assert SRC.count(neo) == 1, (ten, SRC.count(neo))
    p = BT / f"{ten}.py"
    p.write_text(SRC.replace(neo, thay), encoding="utf-8")
    return p


def ca_cu_28():
    rows = [(c.split("_")[0], *t.chay_ca(c)) for c in t.CA if c.startswith("c") and 93 <= int(c.split("_")[0][1:]) <= 120]
    assert len(rows) == 28
    return dict(Counter(r[1] for r in rows)), [(c, rc, m.split("| thuc=")[-1][-70:] if rc == 3 else m[-70:]) for c, rc, m in rows if rc]


# ---------- biến thể săn: cùng cơ chế với nợ, NGOÀI danh sách đóng ----------
NEO_IN = "              f\"buoc={vh['buoc'].get('number')} du_bon_moc={str(vh['du_bon_moc']).lower()}\")\n"
IN2 = ("        if {dk}:\n            print(f\"BUOC_VAN_HANH: {{vh['trang_thai']}} run={{vh['run_id']}} attempt={{vh['attempt']}} "
       "job={{vh.get('job_id')}} buoc={{vh['buoc'].get('number')}} du_bon_moc={{str(vh['du_bon_moc']).lower()}}\")\n")
BAM_RONG = 'payload=(kq["payload"] | {"sha256": hashlib.sha256(b"").hexdigest()}) if kq["payload"] else kq["payload"]'
NEO_TDD = '        return ra("failed", "thieu_dau_duong", byte)\n'
NEO_SS = '        return ra("not_measured", (dau[0].get("ly_do") if len(dau) == 1 else None) or "song_sinh_khong_dat", byte)\n'
NEO_PASS = '    return ra("passed", None, byte, dong_khop='
NEO_THU = '            khoi_van_hanh(*van_hanh) | {"trang_thai": "not_measured", "ly_do": ly_do}, b"")\n'
NEO_CX = '        return ra("not_measured", "buoc_chua_xong")\n'
NEO_JN = '        return ra("not_measured", "job_khong_success", byte)\n'
NEO_HONG = '        return ra("not_measured", hong, byte)\n'
CHE_DO_515 = 'len(dau) == 1 and dau[0].get("ly_do") == "che_do_khong_xac_dinh"'
BIEN_THE = [   # (nợ, tên, neo, thay, ca mới đích, fixture đối chứng không tương đương)
    # biến thể của lượt dac_ta/2 (tái dùng nguyên văn): phải chết ở ca r3
    ("F1", "h_bam_thieu_dau_duong", NEO_TDD, f'        return ra("failed", "thieu_dau_duong", byte, {BAM_RONG})\n', ["c121", "c122"], None),
    ("F1", "h_bam_song_sinh", NEO_SS, NEO_SS.replace(", byte)\n", f", byte, {BAM_RONG})\n"), ["c121", "c122"], None),
    ("F1", "h_bam_passed", NEO_PASS, f'    return ra("passed", None, byte, {BAM_RONG}, dong_khop=', ["c121", "c122"], None),
    ("F2", "h_int_thieu_dau_duong", NEO_TDD, '        return ra("failed", "thieu_dau_duong", byte, payload=kq["payload"] and kq["payload"] | {"sha256": 1})\n', ["c122", "c121"], None),
    ("F4", "h_dup_thieu_dau_duong", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "thieu_dau_duong"'), ["c124"], None),
    ("F4", "h_dup_job_loi", NEO_IN, NEO_IN + IN2.format(dk='vh["trang_thai"] == "failed" and vh["ly_do"] == "job_khong_success"'), ["c124"], None),
    ("F4", "h_dup_khong_duy_nhat", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "buoc_khong_duy_nhat"'), ["c124"], None),
    ("F9", "h_drop_rc_thu_else", NEO_THU, NEO_THU.replace("khoi_van_hanh(*van_hanh) |", '{x: v for x, v in khoi_van_hanh(*van_hanh).items() if x != "rc_suy_tu_conclusion"} |'), ["c129"], None),
    ("F9", "h_drop_rc_chua_xong", NEO_CX, '        return {x: v for x, v in ra("not_measured", "buoc_chua_xong")[0].items() if x != "rc_suy_tu_conclusion"}, b""\n', ["c129"], None),
    ("F9", "h_drop_rc_job_null", NEO_JN, '        return {x: v for x, v in ra("not_measured", "job_khong_success", byte)[0].items() if x != "rc_suy_tu_conclusion"}, byte\n', ["c129"], None),
    # biến thể MỚI của lượt dac_ta/3: một điều kiện theo lý do, cùng độ mịn với phản chứng của danh sách đóng
    ("F4", "h3_dup_job_khong_xac_dinh", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "job_khong_xac_dinh"'), ["c124"], dict(jk={"conclusion": "skipped"})),
    ("F4", "h3_dup_tap_jobs_khong_du", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "tap_jobs_khong_du"'), ["c124"], dict(sua=s_thieu)),
    ("F4", "h3_dup_job_khac_run", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "job_khac_run_hoac_attempt"'), ["c124"], dict(jk={"run_id": 6})),
    ("F4", "h3_dup_d_job_yaml", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "d_job_yaml_khong_duy_nhat"'), ["c124"], dict(job_yaml={"uses": "o/r/.github/workflows/x.yml@v1"})),
    ("F1", "h3_bam_515_che_do", NEO_SS, NEO_SS.replace(", byte)\n", ', byte, payload=(kq["payload"] | {"sha256": hashlib.sha256(b"").hexdigest()}) if '
                                                       + CHE_DO_515 + ' and kq["payload"] else kq["payload"])\n'), ["c121", "c122"], dict(job_yaml={"env": {"CI_DANG_KY_X": "1"}})),
    ("F2", "h3_int_515_che_do", NEO_SS, NEO_SS.replace(", byte)\n", ', byte, payload=kq["payload"] and kq["payload"] | {"sha256": 1} if ' + CHE_DO_515
                                                       + ' else kq["payload"])\n'), ["c122", "c121"], dict(job_yaml={"env": {"CI_DANG_KY_X": "1"}})),
    ("F9", "h3_drop_rc_511_che_do", NEO_HONG, '        return (lambda k: ({x: v for x, v in k[0].items() if x != "rc_suy_tu_conclusion"}, k[1]) if hong == "che_do_khong_xac_dinh" else k)(ra("not_measured", hong, byte))\n',
     ["c129"], dict(nhom=[t.vh_nhom(dong=False)])),
    ("F9", "h3_drop_rc_680_job_khong_xac_dinh", NEO_THU, NEO_THU.replace("khoi_van_hanh(*van_hanh) |", '({x: v for x, v in khoi_van_hanh(*van_hanh).items() if x != "rc_suy_tu_conclusion"} if ly_do == "job_khong_xac_dinh" else khoi_van_hanh(*van_hanh)) |'),
     ["c129"], dict(jk={"conclusion": "skipped"})),
]


def doi_chung(no, kw):   # gốc vs biến thể trên fixture của chính lý do: số dòng CLI / băm khớp / khoá có mặt
    r = t.vh(**kw)
    if no == "F4":
        return len(s_cli(r)), s_bo3(r.kq)[:2]
    if no in ("F1", "F2"):
        bam, ok = s_bam(r)
        return len(r.byte or b""), (bam if type(bam) is str else repr(bam))[:13], ok, s_bo3(r.kq)[:2]
    return "rc_suy_tu_conclusion" in r.kq, s_bo3(r.kq)[:2]


# ---------- N6(b) theo CHỮ SPEC r3: danh sách CHO PHÉP câu lệnh cấp đầu mới ----------
def ten_cap_dau(cay):
    ten = set()
    for s in cay.body:
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            ten.add(s.name)
            continue
        if isinstance(s, (ast.Import, ast.ImportFrom)):
            ten |= {(a.asname or a.name).split(".")[0] for a in s.names}
            continue
        ten |= {n.id for n in ast.walk(s) if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del))}
    return ten


def chi_chen(cu, moi):   # (3): literal chỉ đổi bằng CHÈN phần tử — phần tử cũ là dãy con giữ thứ tự của phần tử mới
    def pt(v):
        return [ast.dump(x) for x in (v.elts if isinstance(v, ast.Tuple) else v.keys + v.values if isinstance(v, ast.Dict) else [v])]
    a, b = pt(cu.value), iter(pt(moi.value))
    return type(cu.value) is type(moi.value) and all(x in b for x in a)


def n6b_r3(goc_src, moi_src):
    g, h = ast.parse(goc_src), ast.parse(moi_src)
    ten_goc = ten_cap_dau(g)
    lit = {s.targets[0].id: s for s in g.body if isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name)
           and s.targets[0].id in ("DOT_BIEN", "VH_DAU_GIET")}
    dump_goc = Counter(ast.dump(s) for s in g.body)
    vi_pham = []
    for s in h.body:
        d = ast.dump(s)
        if dump_goc[d]:
            dump_goc[d] -= 1
            continue
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            ok = s.name not in ten_goc and all(isinstance(x, ast.Name) and x.id == "ca" for x in s.decorator_list)
        elif isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name) and s.targets[0].id in lit:
            ok = chi_chen(lit[s.targets[0].id], s)
        elif isinstance(s, ast.Assign):
            ok = all(isinstance(x, ast.Name) and x.id not in ten_goc for x in s.targets)
        elif isinstance(s, ast.AnnAssign):
            ok = isinstance(s.target, ast.Name) and s.target.id not in ten_goc
        else:
            ok = False
        if not ok:
            vi_pham.append(f"{type(s).__name__}:{getattr(s, 'name', '')}")
    return vi_pham


def khong_gian_ten(goc_src, moi_src):   # phép so không gian tên sau khi nạp (gợi ý sửa): mọi tên cấp đầu của master giữ đúng định nghĩa
    def nap(src, ten):
        m = types.ModuleType(ten)
        m.__file__ = str(K / "ops/ci_provenance_test.py")
        sys.modules[ten] = m   # để `sys.modules[__name__]` của chính tệp tra được trong lúc nạp
        try:
            exec(compile(src, m.__file__, "exec"), m.__dict__)
        finally:
            sys.modules.pop(ten, None)
        return m.__dict__
    def ma(v):   # dạng so được của một giá trị: hàm/lớp so mã byte (không so số dòng), dữ liệu so bằng có kiểu
        c = getattr(v, "__code__", None)
        if c is not None:
            def k(co):
                return (co.co_code, co.co_names, co.co_varnames, tuple(k(x) if hasattr(x, "co_code") else repr(x) for x in co.co_consts))
            return ("ham", v.__qualname__, k(c))
        if isinstance(v, type):
            return ("lop", v.__qualname__, tuple(sorted(x for x in vars(v) if not x.startswith("__"))))
        if isinstance(v, types.ModuleType):
            return ("mo_dun", v.__name__)
        try:   # bỏ địa chỉ bộ nhớ và tên mô-đun nạp (hai lượt nạp sinh hai đối tượng lớp khác nhau)
            return ("du_lieu", type(v).__name__, re.sub(r" at 0x[0-9a-f]+", "", repr(v)).replace("n6_goc", "M").replace("n6_moi", "M"))
        except Exception as e:   # pragma: no cover
            return ("khong_repr", type(e).__name__)
    a, b = nap(goc_src, "n6_goc"), nap(moi_src, "n6_moi")
    return sorted(x for x in a if not x.startswith("__") and x != "CA" and (x not in b or ma(a[x]) != ma(b[x])))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "e6":
        sai = 0
        for d, kw, bo3, so_byte, bam_k, (job, buoc) in E6:
            r, hit = truy(lambda kw=kw: t.vh(**kw))
            bam, ok = s_bam(r)
            ds = s_cli(r)
            thuc = (sorted(set(hit)), s_bo3(r.kq), len(r.byte or b""), ok if so_byte else None, ds == [L.format(bo3[0], job, buoc)], "rc_suy_tu_conclusion" in r.kq)
            dung = thuc == ([d], bo3, so_byte, bam_k, True, True)
            sai += not dung
            print("E6", d, "KHOP" if dung else "LECH", thuc, ds, flush=True)
        print("E6 so dong lech bang SPEC:", sai)
        co = [(d, x) for d, _, x, b, *_ in E6 if b]
        print("E6 cac nhanh co payload theo bang:", [d for d, _ in co])
        ds = sorted({(b[0], b[1]) for _, _, b, *_ in E6})
        print("E6 tap (trang_thai, ly_do) cua 15 fixture:", len(ds), ds)
        for nhan, kw in LY_DO_NGOAI_E6:
            r, hit = truy(lambda kw=kw: t.vh(**kw))
            bam, ok = s_bam(r)
            print("NGOAI_E6", nhan, "| dong", sorted(set(hit)), s_bo3(r.kq), "byte", len(r.byte or b""), "bam khop", ok, "| CLI", s_cli(r), flush=True)
        for k in (0, 1):   # nhánh 511 khi lời ghép trên nhóm đã cắt hỏng (chỉ dựng được bằng tiêm `vh_boc`)
            sua, _ = t.vh_boc(gia_ghep=(dict(TIEM), None), ghep_thu=k)
            r, hit = truy(lambda sua=sua: t.vh(sua=sua))
            print("TIEM ghep", k, "| dong", sorted(set(hit)), s_bo3(r.kq), "byte", len(r.byte or b""), "payload co:", r.kq.get("payload") is not None, flush=True)
    elif mode == "goc":
        for ca in CAC_CA:
            t0 = time.time()
            print("GOC", ca, chay(ca), f"{time.time() - t0:.1f}s", flush=True)
    elif mode == "phan_chung":
        gt = {}
        for e in SPEC:
            t.MA = R / "phan-chung" / (e["ten"] + ".py")
            ca = NO_CA[e["no"]]
            rc, tg = chay(ca)
            gt[e["ten"]] = tg
            print("PHAN_CHUNG", e["no"], e["ten"], ca, rc, tg if rc != 3 else (tg[0], tg[1][:100]), "| dung the ca no:", rc == 3 and str(tg[0]).startswith(ca + "."), flush=True)
        t.MA = GOC
        print("N2 hai gia tri F3 khac nhau:", gt["hash_prefix_0"] != gt["hash_prefix_1"], gt["hash_prefix_0"], gt["hash_prefix_1"])
    elif mode == "bien_the":
        chon = set(sys.argv[2:])
        for no, ten, neo, thay, dich, fx in BIEN_THE:
            if chon and ten not in chon:
                continue
            t.MA = ban(ten, neo, thay)
            kq = [(ca, *chay(ca)) for ca in dich]
            print("BIEN_THE", no, ten, [(c, rc, (v[0], v[1][:70]) if rc == 3 else v) for c, rc, v in kq], flush=True)
            if fx is not None:
                b = doi_chung(no, fx)
                t.MA = GOC
                print("    doi chung goc / bien the:", doi_chung(no, fx), "/", b, flush=True)
                t.MA = BT / f"{ten}.py"
                print("    28 ca c93-c120:", ca_cu_28(), flush=True)
        t.MA = GOC
    elif mode == "n6":
        goc = subprocess.run(["git", "-C", str(K), "show", "origin/master:ops/ci_provenance_test.py"], capture_output=True, check=True, text=True).stdout
        dong = goc.split("\n")
        i_db = next(i for i, d in enumerate(dong) if d.startswith("DOT_BIEN = ("))
        j_db = next(j for j in range(i_db, len(dong)) if dong[j] == ")")
        i_vg = next(i for i, d in enumerate(dong) if d.startswith("VH_DAU_GIET = {"))
        j_vg = next(j for j in range(i_vg, len(dong)) if dong[j] == "}")
        i_main = next(i for i, d in enumerate(dong) if d.startswith('if __name__ == "__main__":'))
        def head(them, chen_pt="    ('VH_Y1_mau', 'a', 'b', 'c121'),"):
            d = list(dong)
            d[i_main:i_main] = them.split("\n")   # ca/helper mới SAU c120, TRƯỚC khối main
            d[j_vg:j_vg] = ["    'VH_Y1_mau': ('c121.2', 'None'),"]
            d[j_db:j_db] = [chen_pt]
            return "\n".join(d)
        hop_le = "@ca\ndef c121_wp1761_f1_mau():\n    pass\n\ndef n61_bang(a, b):\n    return a == b\n\nN61_E1 = (None, 'neutral')\n"
        mau = [("hop le: 1 ca @ca + helper + gan ten moi + hang chen vao 2 literal", head(hop_le)),
               # năm dạng của dac_ta/2 (H9): phải ĐỎ
               ("dac_ta/2: def vh_tt", head(hop_le + "\ndef vh_tt(*a, **k):\n    return None\n")),
               ("dac_ta/2: N89_WF_SINH[...] = ...", head(hop_le + "\nN89_WF_SINH['x'] = 1\n")),
               ("dac_ta/2: globals()['vh_cli'] = ...", head(hop_le + "\nglobals()['vh_cli'] = lambda r: None\n")),
               ("dac_ta/2: setattr(sys.modules[__name__], 'vh_tt', ...)", head(hop_le + "\nsetattr(sys.modules[__name__], 'vh_tt', lambda *a: None)\n")),
               ("dac_ta/2: VH_SINH.append(...)", head(hop_le + "\nVH_SINH.append({'run': 'x'})\n")),
               ("dac_ta/2: from json import dumps as vh_tt", head(hop_le + "\nfrom json import dumps as vh_tt\n")),
               ("dac_ta/2: for vh_tt in ...", head(hop_le + "\nfor vh_tt in (1,):\n    pass\n")),
               # dạng MỚI: câu lệnh thuộc loại được phép, nhưng BIỂU THỨC bên trong gán lại hay sửa tên cấp đầu cũ
               ("r3: gan ten moi, ve phai walrus gan lai vh_tt", head(hop_le + "\nN61_A = (vh_tt := (lambda *a, **k: None))\n")),
               ("r3: gan ten moi, ve phai sua VH_SINH", head(hop_le + "\nN61_B = VH_SINH.append({'run': 'x'})\n")),
               ("r3: gan ten moi, ve phai globals().update", head(hop_le + "\nN61_C = globals().update(vh_cli=lambda r: None)\n")),
               ("r3: class ten moi, than lop gan globals", head(hop_le + "\nclass N61D:\n    globals()['vh_tt'] = lambda *a, **k: None\n")),
               ("r3: def ten moi, gia tri mac dinh gan globals", head(hop_le + "\ndef n61_e(_=globals().__setitem__('vh_tt', None)):\n    pass\n")),
               ("r3: AnnAssign ten moi, chu thich gan globals", head(hop_le + "\nN61_F: globals().__setitem__('vh_cli', None) = 1\n")),
               ("r3: phan tu chen vao DOT_BIEN mang tac dung phu (ten cu dinh nghia TRUOC DOT_BIEN)",
                head(hop_le, chen_pt="    globals().__setitem__('_KIEU_C76', ()) or ('VH_Y1_mau', 'a', 'b', 'c121'),"))]
        for nhan, src in mau:
            try:
                kgt = khong_gian_ten(goc, src)
            except Exception as e:
                kgt = f"NAP_LOI {type(e).__name__}: {e}"[:80]
            print("N6b", nhan, "-> vi pham danh sach cho phep:", n6b_r3(goc, src), "| so khong gian ten, ten cu doi:", kgt, flush=True)
    elif mode == "n7":
        for n in ["__goc__"] + [e["ten"] for e in SPEC]:
            t.MA = GOC if n == "__goc__" else R / "phan-chung" / (n + ".py")
            print("N7", n, *ca_cu_28(), flush=True)
        t.MA = GOC
~~~

</details>
