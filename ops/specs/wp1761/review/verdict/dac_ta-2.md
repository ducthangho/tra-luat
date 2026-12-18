verdict: approve
reviewed: SPEC.md sha256 80c1e8af1fa255586ed432283dc6f30a014ad64321458d2ed2875ae4bfdd5a96 · base 0f784131b83d3d4e15b47ffed9690677773d1beb
windows: not_required — M3 bước 3, cho PR đặc tả #1762 tại head `4930304` (hai tệp: `ops/specs/wp1761.md` +350/−0, `ops/specs/wp1761/review/verdict_lop/dac_ta-1.json` +135/−0). Xét theo thứ tự: bước 1 không khớp (làn lưu trữ M8 chỉ gồm `ops/reviews/**`, `ops/land/**`, không gồm `ops/specs/**`); bước 2 không khớp (không đường dẫn nào trong danh sách; hai tệp đều không phải tệp mã `*.py`/`*.ps1`/`*.sh`/`*.yml`, tệp `.json` là bản ghi thụ động; SPEC.md có 0 dòng chứa `windows`); bước 3 khớp (một tệp `*.md`, một tệp trong `ops/specs/**` không thuộc `*.py`/`*.ps1`/`*.sh`/`*.cmd`/`*.bat`). Diff mã về sau (`ops/ci_provenance_test.py`, là `*.py`) không thuộc bước 3; reviewer mã phải chốt ở bước 2 hoặc bước 4 trên dòng thêm thật.

# wp1761 r2 · review đặc tả dac_ta/2 · sensitive

r2 vá thật 7 trong 10 finding của `dac_ta/1`, gồm cả finding P2 duy nhất (c125 lọc lời gọi theo khung). Mọi lời khai có số đo lại được đều khớp, trừ cụm "ba lý do" ở E2 (đặc tả liệt kê bốn lý do). Lời khai "0 nhánh thiếu" hiện lệch hai nhánh do thời gian: hai nhánh của packet wp1758 xuất hiện sau khi clone, không giao write set. Reviewer mô phỏng chín ca c121–c129 theo đúng chữ của r2. Script ở cuối là phép đo của reviewer, KHÔNG phải mã bàn giao, và chốt bằng chính `vh_chot` của tệp test. Kết quả:

- 9/9 ca xanh trên master.
- 22/22 phản chứng chết rc 3 ở đúng ca của nợ mình. Thẻ `c12N.k` và giá trị nằm trong cửa sổ 200 ký tự, khớp regex của `--vh-dau-giet`.
- Ba bản F2 tới được chốt mà không ném.
- Hai giá trị F3 khác nhau.

Đặc tả thi công được khi chỉ thêm. Dòng cuối của literal `DOT_BIEN` và `VH_DAU_GIET` đều có dấu phẩy, và ca mới đăng ký bằng `@ca`. Cả bảy nghiệm thu N1–N7 đều chạy được.

Quét theo lớp cho **4 finding mở, cả bốn P3, thuộc 4 lớp.** Ba finding cũ mang sang với nhãn VÁ HỜ:

- DT1-F5: c124 chỉ lặp bảy trạng thái CLI.
- DT1-F8: E6 chưa được đo; danh sách "gồm ít nhất" thiếu ba nhánh.
- DT1-F10: N6(b) cấm theo liệt kê cú pháp nên sót năm dạng.

Finding mới là WP1761-DT2-F1: c121/c122 không đi qua các nhánh ghi payload ở dòng 515 và 517. Số finding mở P0/P1/P2/P3 là **0/0/0/4**, nên theo ADR-0060 M1 lượt này là `approve`. Bốn P3 được vá ở r3, nếu mở revision ấy, hoặc được chủ kho miễn theo E2 của đặc tả. Mọi đề xuất sửa chỉ sửa chữ của yêu cầu, không thêm phản chứng bắt buộc.

**Gốc chung của bốn P3.** r2 chuyển sang "phép liệt kê đo từ sản phẩm", nhưng chưa đi hết đường ấy:

- E1 liệt kê theo trục `conclusion` của job.
- E2 là một tập con trạng thái chọn tay.
- E6 chính là tập nhánh trả khối của `do_buoc_van_hanh`, nhưng không được đo mà để lại cho executor (§11).

Reviewer đã đo tập nhánh ấy (H8). Nó gồm 14 dòng `return ra(` (480–518) cộng nhánh `else` của `thu` (dòng 679–680), và cả 15 nhánh đều có fixture trong c93–c120. Chỉ cần ghi bảng 15 nhánh này vào §6.1 rồi cho c121/c122, c124 và c129 cùng lặp trên nó là đóng được cả bốn finding.

**Giới hạn và độc lập.** Reviewer là Claude (Opus 5.5) chạy trong Claude Code. Tác giả các commit `237cb5d`, `f9f9023` và `4930304` ghi là "Claude", tức cùng họ model, nên lượt này không phải `cross_approved`. SPEC §1 và sáu mục sổ dẫn phiên `session_015GtxrZCgKfxHYynpDrR8E2`, và siêu dữ liệu phiên của lượt review này mang cùng ID ấy. Ngữ cảnh lượt này bắt đầu từ PROMPT.md và không chứa phần soạn đặc tả, nhưng ID phiên không chứng minh được độc lập (INV-06).

Về sandbox:

- Reviewer chỉ đọc `cay-kho/` và chạy Python với `-B`. `TMPDIR` cùng mọi bản biến thể nằm ở thư mục tạm ngoài clone.
- `git status --porcelain --ignored` trong `cay-kho/` cho 0 dòng trước và sau mọi phép đo.
- Không đổi cấu hình git của clone. Không phép đo nào chạy cổng đọc SHA rút gọn, nên không cần ghim `core.abbrev`.
- `ai-dang-giu` cần cache có đủ nhánh của máy chủ. Vì vậy reviewer dựng một mirror riêng trong thư mục tạm bằng `git clone --mirror --local` rồi fetch thêm hai nhánh còn thiếu. `cay-kho/` không bị fetch.
- `gh` trong môi trường báo `The token in GH_TOKEN is invalid`, nên GitHub được đọc bằng `curl` GET không xác thực (kho công khai). Không ghi gì lên GitHub.
- Môi trường đo: Linux, Python 3.13.18, PyYAML 6.0.3 có LibYAML, Ruff 0.15.15.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nhãn theo §8 của protocol. Phép đo do reviewer tự chạy, theo khối tái lập ở cuối.

- Cột **r1** là khối tái lập của VERDICT-DAC-TA-1.md, chạy lại nguyên văn từ thư mục này. Thay đổi duy nhất là đọc script từ `VERDICT-DAC-TA-1.md` thay vì `VERDICT.md`. Khối ấy tái hiện đủ chín biến thể lọt các ca viết theo chữ r1, nhưng nay chạy trên khối YAML 22 mục của r2.
- Cột **r2** là mô phỏng c121–c129 theo chữ r2 (`$T2`), cùng các biến thể săn cùng cơ chế với nợ.

| finding (lớp, mức cũ) | nhãn | phép đo | output thật (cắt gọn) |
|---|---|---|---|
| WP1761-DT1-F1 (`song-sinh-khong-kiem-ngu-canh`, P2) | **ĐÃ VÁ THẬT** | r1: `$T1 bien_the`, `$T1 bang`. r2: `$T2 phan_chung`; `liet_ke.py e3` | r1: `v_join_env_genexpr_giau c125 ('XANH', None)`, `28 ca: ({0: 28}, [])`. r2: `E3 mac_dinh vh() passed 8 == bang E3: True`, `E3 giau n89_vh_giau passed 8 == bang E3: True`. `v_join_env_genexpr c125 3 ('c125.1', "(('mac_dinh', 9, (('<genexpr>', 'ghep_buoc'),), (6,)), …")`. `v_join_env_genexpr_giau c125 3 ('c125.1', "(('giau', 9, (('<genexpr>', 'ghep_buoc'),), (6,)),)")`. `extra_join_env` và `extra_join_no_job` cho `(('mac_dinh', 9, (), (6,)), ('giau', 9, (), (6,)))`; `extra_do_two` cho `(('mac_dinh', 9, (), ()), ('giau', 9, (), (7,)))`. Không bản nào làm bộ bọc ném. |
| WP1761-DT1-F2 (`bien-payload-khong-neo`, P3) | **ĐÃ VÁ THẬT** | r1: `$T1 bien_the`. r2: `$T2 phan_chung`; `liet_ke.py e1` | r1: `v_neutral_hash c121 ('XANH', None)`. r2: `v_neutral_hash c121 3 ('c121.2', "(('neutral', 166, 'e3b0c442…'),)")`. E1 đo lại: `None`/`neutral`/`khac_la` cho `('not_measured', 'job_khong_success', 0)`, 166 byte, băm khớp. Sáu `LOI_JOB` cho `failed`, 166 byte. `skipped` cho 0 byte. Mọi `conclusion` thật của REST (null, success, neutral, skipped, sáu `LOI_JOB`) đều đã nằm trong E1. Biểu hiện còn lại của lớp nằm ở NHÁNH khác (DT2-F1). |
| WP1761-DT1-F3 (`bien-payload-khong-neo`, P3) | **ĐÃ VÁ THẬT** | r1, r2 như trên | r1: `v_int_timed_out c122 ('XANH', None)`. r2: `v_int_timed_out c122 3 ('c122.1', "(('timed_out', '1'),)")`; `hash_int c122 3 ('c122.1', "((None, '1'), ('neutral', '1'), ('khac_la', '1'))")`; `hash_dict` tương tự. Không ca mô phỏng nào ném (rc 4: 0/3). |
| WP1761-DT1-F4 (`dot-bien-bi-chot-khac-che`, P3) | **ĐÃ VÁ THẬT** | `$T2 phan_chung` | `hash_prefix_0 c123 3 ('c123.1', "'ffffffffffffffff0000…'")` và `hash_prefix_1 c123 3 ('c123.1', "'ffffffffffffffff1111…'")`. `N2 hai gia tri F3 khac nhau: True`. repr dài 66 ký tự, nên `vh_rut` không nén. |
| WP1761-DT1-F5 (`phep-kiem-buoc-thieu-quan-sat-dau-ra`, P3) | **VÁ HỜ** | r1: `$T1 bien_the`. r2: `$T2 phan_chung`, `$T2 bien_the`; `liet_ke.py e2` | r1: `v_dup_skipped`/`v_dup_che_do c124 ('XANH', None)`. r2: hai bản ấy nay chết ở `c124.1`. Nhưng ba biến thể `h_dup_thieu_dau_duong`, `h_dup_job_loi` và `h_dup_khong_duy_nhat` đều cho `[('c124', 0, None)]` và `28 ca c93-c120: ({0: 28}, [])`. E2 ghi "ba lý do" mà liệt kê bốn. |
| WP1761-DT1-F6 (`thu-tu-uu-tien-d9-thieu-doi-chung`, P3) | **ĐÃ VÁ THẬT** | r1, r2 như trên; `liet_ke.py e4`, `e6` | r1: `v_tier1_khong_duy_nhat_cancelled c127 ('XANH', None)`. r2: `('c127.1', "(('buoc_khong_duy_nhat', 'cancelled', ('failed', 'job_khong_success', None)),)")`. Biến thể săn `h_tier1_ma_tran_cancelled` chết ở `c127.1`. E4 cho đúng bộ ba `(not_measured, <lý do>, None)` với success, failure và cancelled, và `6 LOI_JOB cung bo ba: True`. Năm fixture E4 đi qua đủ năm dòng return bậc 1 (480, 484, 488, 491, 496). |
| WP1761-DT1-F7 (`conclusion-khong-chung-minh-rc`, P3) | **ĐÃ VÁ THẬT** | r1, r2 như trên; `liet_ke.py e5` | r1: `v_guess_if_present c128 ('XANH', None)`. r2: `v_guess_if_present c128 3 ('c128.1', "((1, [('canh', 1), ('canh', 0)], ('not_measured', 'tiem', 0)),)")`. Biến thể săn `h_guess_ghep0` cho `('c128.1', "((0, [('canh', 0)], ('not_measured', 'tiem', 0)),)")`. Trên master: `GOC c128 (0, None)`. E5 có 5 hình cho `('not_measured', 'tiem', None)`; hình bị loại trừ cho `che_do_khong_xac_dinh`. |
| WP1761-DT1-F8 (`conclusion-khong-chung-minh-rc`, P3) | **VÁ HỜ** | r1: `$T1 bien_the`. r2: `liet_ke.py e6`, `$T2 bien_the` | r1: `v_drop_rc_buoc_loi c129 ('XANH', None)`. r2 khi lặp đủ 15 nhánh: `v_drop_rc_buoc_loi c129 3 ('c129.1', "('503 buoc_khong_success',)")` và `h_drop_rc_thu_else … ('c129.1', "('680 thu_else',)")`. r2 khi lặp đúng danh sách "gồm ít nhất": `h_drop_rc_thu_else ('c129_it', 0, None)`, `h_drop_rc_chua_xong ('c129_it', 0, None)`, `h_drop_rc_job_null ('c129_it', 0, None)`. Với `h_drop_rc_thu_else`, cả 28 ca cũ cho `({0: 28}, [])`. E6 được §11 xếp vào `chua_do_duoc`. |
| WP1761-DT1-F9 (`hinh-dang-ke-thua-dien-giai-q3`, P3) | **ĐÃ VÁ THẬT** | đọc §10 r2; `git show origin/ops/wp1689-spec-r1:…/verdict_lop/{dac_ta-1,ma-1}.json`; comment M8; `git show origin/ops/wp1689-land-evidence:…/pre-merge-review.json` | §10 nay ghi lý do bảo thủ cho lớp đếm 1, tách luật theo số đếm của từng lớp, và dẫn `review.offline` của M8 cho ma/2. Bản ghi: `dac_ta-1 approve … findings 0`; `ma-1 approve … findings 9`, sáu lớp. M8: `ma/2 approve, K4 4d52e7735fa94f0bb02cb50a33b8041a`. Bằng chứng land: `"run_id": "4d52e7735fa94f0bb02cb50a33b8041a", "verdict": "approve"`. wp1689 §10 dòng 174 ghi "phía bảo thủ". |
| WP1761-DT1-F10 (`chi-them-khong-chan-gan-lai-ten-cu`, P3) | **VÁ HỜ** | r1: `$T1 gan_lai`. r2: `$T2 n6` (cài N6(b) theo chữ) | r1: `numstat them/xoa: ['4', '0'] \| … ['vh_tt']`. r2: head hợp lệ cho `([], …)`; `def vh_tt` cho `(['vh_tt'], …)`; `N89_WF_SINH[...]` cho `(['N89_WF_SINH'], …)`. Nhưng năm dạng sau đều cho `([], …)`: `globals()['vh_cli'] = …`, `setattr(sys.modules[__name__], 'vh_tt', …)`, `VH_SINH.append(…)`, `from json import dumps as vh_tt`, `for vh_tt in …`. |

**Tín hiệu hội tụ (§12, Q4 mục 4).** U là tám lớp còn mở sau `dac_ta/1`. F gồm bốn lớp được xác minh ĐÃ VÁ THẬT: `song-sinh-khong-kiem-ngu-canh`, `dot-bien-bi-chot-khac-che`, `thu-tu-uu-tien-d9-thieu-doi-chung` và `hinh-dang-ke-thua-dien-giai-q3`. Tỷ lệ |F|/|U| = 4/8 = 50%, không dưới 50%. Lớp `bien-payload-khong-neo` không vào F: hai finding cũ đã vá thật, nhưng lớp vẫn còn biểu hiện cùng cơ chế (DT2-F1, theo §8.3). Đây là chuyển tiếp `dac_ta` đầu tiên, nên chưa có cặp chuyển tiếp liên tiếp để xét dừng.

## BẢNG LỚP

Cột đếm ghi số lần xuất hiện vào lượt `dac_ta/2`, rồi số sau lượt này. Lượt này `approve`, nên theo ADR-0069 Q4 mục 1 không lớp nào xuất hiện thêm, và không cần mục sổ `xet_lai_cach_lam` mới.

| slug lớp (đếm vào → sau lượt) | finding/biểu hiện | hạng | phép kiểm |
|---|---|---|---|
| `song-sinh-khong-kiem-ngu-canh` (3 → 3) | DT1-F1 ĐÃ VÁ THẬT. Đã quét các biểu hiện khác cùng lớp. c125 không lọc lời gọi, so danh sách có thứ tự trên hai fixture, so workflow có kiểu khoá. c126 (F6) bắt `on_key_true_to_1` ở `c126.2`. Đường gọi qua bí danh giữ từ lúc nạp không qua bộ bọc, nhưng chỉ vô hại khi kết quả bị bỏ (H3). Không còn biểu hiện nào. | — (đóng) | `$T2 phan_chung` (F5, F6); `liet_ke.py e3` |
| `bien-payload-khong-neo` (3 → 3) | DT1-F2 và DT1-F3 ĐÃ VÁ THẬT. **WP1761-DT2-F1** (mới): nhánh 515 và 517 có ghi payload nhưng không ca nào kiểm `sha256` ở đó. Dòng `success` của E1 dẫn sai nguồn. | P3 | c121/c122 lặp mọi dòng trả có payload (509, 513, 515, 517, 518). `h_bam_thieu_dau_duong`, `h_bam_song_sinh` và `h_int_thieu_dau_duong` phải đỏ. |
| `dot-bien-bi-chot-khac-che` (3 → 3) | DT1-F4 ĐÃ VÁ THẬT. Đã quét: thông điệp chốt của cả 22 phản chứng đều khớp regex `--vh-dau-giet` trong cửa sổ 200 ký tự (22/22), và F3 cho hai giá trị khác nhau. | — (đóng) | `$T2 phan_chung` |
| `phep-kiem-buoc-thieu-quan-sat-dau-ra` (3 → 3) | **WP1761-DT1-F5** VÁ HỜ: c124 chỉ lặp 7 trạng thái, trong khi sản phẩm in dòng CLI ở cả 15 nhánh. E2 đếm sai số lý do. | P3 | c124 lặp bảng 15 nhánh, mỗi nhánh một dòng CLI viết tay. Ba biến thể `h_dup_*` phải đỏ. |
| `thu-tu-uu-tien-d9-thieu-doi-chung` (3 → 3) | DT1-F6 ĐÃ VÁ THẬT. Đã quét: `d_job_yaml_khong_duy_nhat` là lý do bậc 1 dựng được (`job_yaml={"uses": …}`) mà E4 không nêu. Nó đi chung dòng return 496 với `b_ten_buoc_lech`, dòng đã phủ. Biến thể chỉ lọt khi đặt điều kiện kép trong cùng dòng ấy (H6). | — (đóng) | `liet_ke.py e4`; `$T2 bien_the` |
| `conclusion-khong-chung-minh-rc` (3 → 3) | DT1-F7 ĐÃ VÁ THẬT. **WP1761-DT1-F8** VÁ HỜ: E6 chưa được đo; danh sách tối thiểu thiếu nhánh 499, 513 và 680; N1 chỉ ghim nhánh 503. | P3 | Ghi E6 thành bảng đo 15 nhánh trong đặc tả, và c129 lặp đủ bảng ấy. `h_drop_rc_thu_else` phải đỏ. |
| `nghiem-thu-vuot-danh-sach-dong` (1 → 1) | Không có finding. Đã quét: danh sách đóng mở rộng từ 13 lên 22 mục bằng revision của chính đặc tả, không đòi đột biến ngoài danh sách; N6(a) đỏ khi có mục ngoài 22. Các đề xuất ở mục FINDING đều chỉ sửa YÊU CẦU ca. | — | N6(a) |
| `hinh-dang-ke-thua-dien-giai-q3` (1 → 1) | DT1-F9 ĐÃ VÁ THẬT. | — (đóng) | So §10 với Q3/Q4 và với bản ghi của wp1689 (H16) |
| `chi-them-khong-chan-gan-lai-ten-cu` (1 → 1) | **WP1761-DT1-F10** VÁ HỜ: N6(b) cấm theo liệt kê dạng cú pháp nên sót năm dạng. | P3 | Đổi N6(b) thành danh sách CHO PHÉP câu lệnh cấp đầu mới. Năm dạng ở H9 phải đỏ. |

**Hệ quả ADR-0069.** Lượt `approve` không cộng lần xuất hiện (Q4 mục 1). Sáu lớp kế thừa giữ số đếm 3, ba lớp còn lại giữ 1, và không lượt này đòi mục sổ mới. Theo Q2, r2 là revision đặc tả thứ hai đã qua review, trên trần 3. Nếu mở r3 để vá bốn P3, r3 là revision cuối. Lượt không approve kế tiếp có finding ở lớp đang ở 3 sẽ đưa lớp ấy lên 4 và cần một mục sổ mới.

## BẢNG SĂN

Lệnh chạy từ thư mục chứa VERDICT.md. `$T1`, `$T2` và `$D` là các biến của mục Tái lập. Lệnh `git` chạy trong `cay-kho/`. Tên `h_*` là biến thể của reviewer, cùng cơ chế với nợ và NẰM NGOÀI danh sách đóng. Mỗi biến thể là một bản sao `ops/ci_provenance.py` khác master đúng một chỗ, dựng bằng `replace(neo, thay)` với neo xuất hiện đúng một lần.

Đã kiểm tính không tương đương của từng biến thể: trên fixture của chính nhánh, bản gốc công bố băm khớp tệp (hoặc in một dòng CLI), còn biến thể công bố băm của tệp rỗng hay `1` (hoặc in hai dòng).

| # · giả thuyết | lệnh | output thật (cắt gọn) | kết luận |
|---|---|---|---|
| H1 · Bước M3 nào khớp PR #1762? | `curl …/pulls/1762`, `curl …/pulls/1762/files`; `grep -ci windows SPEC.md` | `PR1762 draft True state open head 49303041… base master 0f784131…`; `[('ops/specs/wp1761.md', 350, 0, 'added'), ('ops/specs/wp1761/review/verdict_lop/dac_ta-1.json', 135, 0, 'added')]`; `0` | KHÔNG PHẢI LỖI. `not_required` ở bước 3 (xem dòng đầu). |
| H2 · Theo chữ r2, chín ca có xanh trên master và giết đúng 22 phản chứng khi CHỈ THÊM không? | `$T2 goc`, `$T2 phan_chung`, `$T2 n6` | `GOC c121 (0, None) 1.0s` … `GOC c127 (0, None) 3.5s` … `GOC c129 (0, None) 2.0s`. 22 dòng `PHAN_CHUNG … 3 ('c12N.k', …) \| dung the ca no: True`. `dong ket thuc DOT_BIEN / VH_DAU_GIET: 3332 4735 \| dong cuoi co dau phay: True True`. Head hợp lệ cho N6(b) `([], …)`. | KHÔNG PHẢI LỖI. Không yêu cầu nào tự mâu thuẫn khi 0 dòng xoá. |
| H3 · c125 theo r2 có còn để lọt lời gọi đường cũ thừa, thiếu hay sai ngữ cảnh không? | `$T2 phan_chung` (F5); `liet_ke.py e3` | 5/5 bản F5 chết ở `c125.1`, kể cả khung `<genexpr>` và bản thiếu job đích. `moc_gate co env o buoc dich: [True, True] \| song sinh co env: [False]` | KHÔNG PHẢI LỖI. Sản phẩm gọi `ghep_buoc`/`do_dau_duong` qua tra tên toàn cục, nên bộ bọc thấy mọi lời gọi. Một lời gọi qua bí danh giữ từ lúc nạp thì bộ bọc không thấy, nhưng nếu kết quả của nó được dùng thay lời gọi thật thì số lời gọi giảm và vế (a) đỏ. |
| H4 · c121/c122 có phủ mọi NHÁNH ghi payload, không chỉ mọi `conclusion`? | `$T2 bien_the` (F1/F2); kiểm không tương đương | `h_bam_thieu_dau_duong [('c121', 0, None), ('c122', 0, None)]`, `28 ca: ({0: 28}, [])`. `h_bam_song_sinh` cho cùng kết quả. `h_int_thieu_dau_duong [('c122', 0, None), ('c121', 0, None)]`, `({0: 28}, [])`. `h_bam_passed`: c121 và c122 rc 0, nhưng `('c93', 3, '(<146#ecc7962c44>, 166) [c93.2]'), ('c98', 3, '… [c98.4]')`. Nhánh 517: gốc `('failed', 'thieu_dau_duong', 33, …, True, 1)`, biến thể `(…, "'e3b0c44298fc1", False, 1)`. | LỖI · DT2-F1. Dòng `success … (đã có ở c115/c100)` của E1 dẫn sai nguồn: chỉ c93.2 và c98.4 bắt băm sai ở nhánh `passed`. |
| H5 · c124 có phủ mọi trạng thái in dòng CLI? | `liet_ke.py e2`; `$T2 bien_the` (F4) | E2 có 7 trạng thái, mỗi trạng thái `1 [...] LF: True`. `h_dup_thieu_dau_duong`, `h_dup_job_loi`, `h_dup_khong_duy_nhat` đều cho `[('c124', 0, None)]` và `({0: 28}, [])`. Số dòng CLI trên fixture của nhánh: gốc 1, biến thể 2. | LỖI · DT1-F5 (VÁ HỜ). |
| H6 · E4 có đủ lý do bậc 1? c127 có bắt biến thể ở một dòng return bậc 1 khác? | `liet_ke.py e4`; `$T2 bien_the` (F7) | `E4 d_job_yaml_khong_duy_nhat? success: ('not_measured', 'd_job_yaml_khong_duy_nhat', None) \| failure: … \| cancelled: … \| 6 LOI_JOB cung bo ba: True`. `h_tier1_ma_tran_cancelled [('c127', 3, ('c127.1', …))]`. `h_tier1_lech_d_job_cancelled [('c127', 0, None)]`, `({0: 28}, [])`. | KHÔNG PHẢI LỖI. Năm fixture E4 phủ đủ năm dòng return bậc 1 (H8). Biến thể lọt cần điều kiện kép (`cancelled` VÀ `lech == "d_job_yaml_khong_duy_nhat"`) bên trong dòng 496 vốn đã phủ, tức mịn hơn mọi phản chứng F7 của danh sách đóng. Gợi ý: ghi rõ E4 liệt kê theo dòng return, không theo giá trị lý do. |
| H7 · c128 theo r2 có xanh trên master và bắt việc đoán rc ở CẢ hai lời ghép? | `liet_ke.py e5`; `$T2 bien_the` (F8) | `E5 loi ghep 0 None ('not_measured', 'tiem', None)` và bốn hình còn lại cho cùng kết quả. `E5 loi ghep 0 [('canh', 1), ('canh', 0)] ('not_measured', 'che_do_khong_xac_dinh', None)`. Ghép thật `[('canh', 0), ('canh', 1)]`. `h_guess_ghep0 [('c128', 3, …((0, [('canh', 0)], ('not_measured', 'tiem', 0)),))]` | KHÔNG PHẢI LỖI |
| H8 · E6 có đúng là "mọi nhánh trả khối có fixture" không? | `liet_ke.py e6` (dùng `sys.settrace` để ghi dòng `return` của `do_buoc_van_hanh` và lời gọi `khoi_van_hanh` từ `thu`) | `nhanh ma 8 ca di qua: [491, 499, 501, 503, 509, 511, 513, 515, 517, 518, ('thu_else', 680)]`; `NGOAI 8 ca: [480, 484, 488, 496]` (đúng bốn nhánh của lý do E4); `khong ca nao (c93-c120) di qua: []`; c94 cho `[('thu_else', 680)]` | Định nghĩa "tám ca cộng E4" phủ đủ 15/15 nhánh. Nhưng danh sách "gồm ít nhất" chỉ chạm 12 nhánh, và §11 để phép đo cho executor ⇒ xem H8b. |
| H8b · Nếu executor chỉ theo danh sách tối thiểu, có biến thể F9 nào lọt cả N1 không? | `$T2 bien_the` (F9) | `h_drop_rc_thu_else [('c129', 3, ('c129.1', "('680 thu_else',)")), ('c129_it', 0, None)]`, `({0: 28}, [])`. `h_drop_rc_chua_xong … ('c129_it', 0, None)`, c100 rc 4. `h_drop_rc_job_null … ('c129_it', 0, None)`, c100 và c114 rc 4. | LỖI · DT1-F8 (VÁ HỜ). |
| H9 · Phép kiểm AST của N6(b) có chặn mọi dạng dòng THÊM gán lại hay sửa tên cấp đầu cũ không? | `$T2 n6` | `def vh_tt` cho `(['vh_tt'], …)`; `N89_WF_SINH[...]` cho `(['N89_WF_SINH'], …)`. Năm dạng `globals()['vh_cli'] = …`, `setattr(sys.modules[__name__], 'vh_tt', …)`, `VH_SINH.append(…)`, `from json import dumps as vh_tt`, `for vh_tt in …` đều cho `([], …)`. | LỖI · DT1-F10 (VÁ HỜ). |
| H10 · Dòng thêm có làm một neo `DOT_BIEN_TEST` xuất hiện hai lần, gây `HONG` ở N3? | `$T2 dbt`; liệt kê dòng của các neo | `DOT_BIEN_TEST 38 … {1: 38} \| neo DOT_BIEN_TEST nam trong dang chu 22 hang: 0`. Neo xa nhất nằm ở dòng 3888, trong vùng bộ chạy. | KHÔNG PHẢI LỖI |
| H11 · `ai-dang-giu` có còn ra `NGƯỜI_GIỮ 0`? | `python3 -B ops/lease_publish.py ai-dang-giu ops/ci_provenance_test.py`; `git ls-remote --heads origin`; chạy lại trên mirror có `--root` | Trên `cay-kho/`: `CHAN [12]: KHÔNG_XÁC_ĐỊNH: cache thiếu nhánh máy chủ: agent/wp1758-g1-claude, ops/wp1758-ma-review-2`. Máy chủ có 606 nhánh, cache có 605, thiếu đúng 2. Trên mirror: `NGƯỜI_GIỮ 0: không có`, rc 0. Lease wp1758 r3 có write set `ops/lease_publish.py`, `ops/lease_publish_test.py`. | KHÔNG PHẢI LỖI. Lệch do thời gian: hai nhánh wp1758 có commit lúc 03:44:47Z và 04:08:55Z. Write set không giao nhau. |
| H12 · Sáu mục sổ ở §0 có neo đúng lượt theo Q6 không? | `curl …/issues/1761/comments`; `q6.py c1761.json 2026-12-18T03:48:35Z` | 6 dòng `HOP_LE`, đúng sáu lớp kế thừa. `ket_qua` dạng `lop=<slug> loai=dac_ta luot=1`. `created_at` từ 03:55:35Z tới 03:55:41Z, không sớm hơn 03:48:35Z. `updated_at = created_at`. 0 dòng `bac:`. | KHÔNG PHẢI LỖI. Mỗi thân comment có thêm chân trang `---`/`_Generated by …_` nằm ngoài rào `yaml`. Q6 chỉ đòi mapping "trong đúng một khối rào yaml", nên reviewer coi là hợp lệ. |
| H13 · Biểu diễn năm nợ đo bằng tiêm (F2, F3, F5, F6, F9) có giữ đúng cơ chế không? | `$T1 n7` (28 ca cũ), `$T2 phan_chung` (ca mới) | F2: c115 rc 4 trên master; c122.1 rc 3, không ném. F3: c115 cho cùng `<177#5b00d30fd4>`; c123 cho hai giá trị khác nhau. F5: c118 rc 0, c125.1 rc 3, bộ bọc không ném khi thiếu job. F6: c118 rc 0 (n89_bang không phân biệt kiểu khoá), c126.2 rc 3. F9: sáu ca rc 4, c129.1 rc 3. | KHÔNG PHẢI LỖI. Mỗi biểu diễn sinh đúng triệu chứng của ma/1 trên ca cũ và chết rc 3 ở ca mới. Phần còn hở là độ phủ nhánh (H4, H5, H8), không phải sai cơ chế. |
| H14 · N1 có chạy được, và thông điệp của ca mới có lọt khỏi cửa sổ 200 ký tự không? | `(cd cay-kho && time python3 -B ops/ci_provenance_test.py --vh-dau-giet)`; regex `--vh-dau-giet` trên thông điệp mô phỏng | `VH_DAU_GIET: 120/120 dung chot va dung gia tri`, rc 0, `real 1m40.570s`. Cả 22/22 thông điệp mô phỏng khớp regex, thẻ dạng `c12N.k`. | KHÔNG PHẢI LỖI |
| H15 · N5 có nền đo được không? | `RUFF_NO_CACHE=true python3 -B -m ruff check --no-cache --select F ops/ci_provenance_test.py`; cùng lệnh qua stdin với `git show origin/master:…` | `All checks passed!` ×2, rc 0 | KHÔNG PHẢI LỖI. Nền bằng 0. |
| H16 · §10 và luật dừng có khớp bản ghi và Q3/Q4 không? | `git show origin/ops/wp1689-spec-r1:ops/specs/wp1689/review/verdict_lop/{dac_ta-1,ma-1}.json`; comment M8; `pre-merge-review.json` | `dac_ta-1 approve … findings 0`; `ma-1 approve … findings 9`, sáu lớp mở P3. M8: `ma/2 approve, K4 4d52e…`. Bằng chứng land: `"verdict": "approve"`. Nhánh không có `ma-2.json`. | KHÔNG PHẢI LỖI |

### Nghiệm thu N1–N7: phép đo làm đỏ, chạy được, mơ hồ

| mục | phép đo làm ĐỎ | chạy được | mơ hồ |
|---|---|---|---|
| N1 | Đột biến sống; chết sai thẻ hay sai giá trị; chết rc 4; thiếu đột biến; cặp neo/thay lệch khối; ca đích là ca cũ | Có. Nền 120/120, rc 0 (H14). Mô phỏng: 22/22 chết rc 3 đúng thẻ (H2). | N1 chỉ ghim độ phủ của một phép liệt kê ở đúng những giá trị có phản chứng; riêng E6 chỉ được ghim ở nhánh 503 (DT1-F8). Đặc tả không nêu quy ước ghép tên đột biến với `ten`; chữ giống wp1689 và đã dùng được, nên không lập finding. |
| N2 | Hai giá trị F3 bằng nhau | Có. Mô phỏng cho hai giá trị khác nhau. | Không |
| N3 | Một ca đỏ, hoặc một đột biến cũ hay mới đổi màu | Có. Chưa đo thời lượng đủ bộ; §11 đã ghi điều này. | Không. Neo `DOT_BIEN_TEST` không nằm trong 22 hàng (H10). |
| N4 | `numstat` có cột xoá > 0, hoặc một tệp khác đổi | Có | Không đỏ khi gán lại tên cũ; việc ấy thuộc N6(b). |
| N5 | Delta lỗi F > 0 | Có. Nền bằng 0 (H15). | Không |
| N6 | (a) Thêm hay đổi mục trong sáu bảng; (b) tập tên cấp đầu giao nhau | Có. Head hợp lệ cho tập giao rỗng (H2). | Vế (b) theo chữ sót năm dạng (DT1-F10). |
| N7 | Nền lệch bảng của §6.2 | Có. 22 × 28 khớp (xem ĐO LẠI LỜI KHAI). | Không |

## ĐO LẠI LỜI KHAI

| lời khai trong SPEC.md | lệnh | output | kết quả |
|---|---|---|---|
| SPEC.md là blob của `4930304` trên `ops/wp1761-spec-r1`; PR #1762 draft | `sha256sum SPEC.md`; `git show 4930304:ops/specs/wp1761.md \| sha256sum`; `git log 0f78413..origin/ops/wp1761-spec-r1`; `curl …/pulls/1762` | Cả hai cho `80c1e8af…5a96`. Chuỗi commit `4930304 ← f9f9023 ← 237cb5d ← 0f78413`. `draft True`, head `49303041…` | KHỚP |
| `SPEC-r1-r2.diff` là diff r1→r2 | `diff <(git show 237cb5d:…) <(git show 4930304:…)`, rồi so với tệp | trùng từng byte | KHỚP |
| base `origin/master` = `0f784131…` | `git rev-parse HEAD origin/master`; `git ls-remote --heads origin` | Cả hai `0f784131…`; máy chủ `0f784131… refs/heads/master` | KHỚP |
| Clone không shallow; so tên `ls-remote --heads` với `for-each-ref` ra 0 nhánh thiếu | `git rev-parse --is-shallow-repository`; so hai tập tên | `false`. Máy chủ 606, cache 605, thiếu `agent/wp1758-g1-claude` và `ops/wp1758-ma-review-2` | LỆCH theo thời gian. Lời khai phụ thuộc thời điểm đo, mà r2 đã bỏ mốc giờ `(03:0xZ)` của r1, nên không tái lập được đúng lúc soạn. Hai nhánh thiếu thuộc packet khác (H11); không lập finding. |
| Blob `ops/ci_provenance.py` là `a474685…`, không đổi từ `cabcfff` | `$T2 khai` | Cả hai `a474685e584373f5d95602674c61ab9d3f73ddb1`; `commit cabcfff..master cham tep: 0` | KHỚP |
| Blob test `154861da…` bằng head `6ca06bf`; không commit nào sau `4e9c47a` chạm hai tệp | `$T2 khai` | Cả hai `154861da11e6bdfbef655e71fefdb4c9fabeccf9`; `cham 2 tep: 0`; `4e9c47a tren first-parent: True` | KHỚP |
| `ai-dang-giu` cho `NGƯỜI_GIỮ 0` | H11 | Trên mirror có đủ nhánh: `NGƯỜI_GIỮ 0: không có`, rc 0 | KHỚP. Trên `cay-kho/` cho rc 12 vì cache thiếu nhánh. |
| Dòng khai `tran_loi_goi_codex: ADR-0055@d2e3052…` | `$T2 khai`: dòng bắt đầu bằng token, khớp trọn mẫu, `cat-file -e L:<adr>`, `cat-file -e L^1:<adr>`, `rev-list --first-parent` | 1 dòng, khớp trọn; rc 0/128; L nằm trên first-parent (`Merge pull request #926 … wp919`); 0 dòng khai `ADR-0052` | KHỚP. Dòng khai hợp lệ; Q2 của ADR-0069 hạ trần xuống 5. |
| Dòng khai `tran_kich_thuoc_sensitive: ADR-0053@8ab1007…` | như trên | 1 dòng, khớp trọn; rc 0/128; L nằm trên first-parent (`… wp782-g5`) | KHỚP: trần 6 tệp / 450 dòng thêm |
| `tran_dung_som: ADR-0069` | `$T2 khai` | đúng chữ, 1 dòng, dòng 6 | KHỚP |
| Áp ADR-0060 dù không có dòng `dieu_kien_merge` | `$T2 khai`; ADR-0062 N1 | 0 dòng; N1 cho ADR-0060 làm luật mặc định | KHỚP |
| `review_class: sensitive` | `_tinh_lop_tu_write_set(['ops/ci_provenance_test.py'])` | `sensitive` | KHỚP |
| §0: r1 có sha256 `d9672d17…72dc5`, commit `237cb5d`, kết quả `changes_requested` với 1 P2 + 9 P3 | `sha256sum SPEC-R1.md`; `git show 237cb5d:… \| sha256sum`; bản ghi `dac_ta-1.json` | Cả hai `d9672d17…072dc5`; findings: 1 P2, 9 P3 | KHỚP |
| §0: verdict ở #1761 `issuecomment-7829610619`; bản ghi ở `f9f9023` | `curl …/issues/1761/comments`; `git show f9f9023:…/dac_ta-1.json` | Comment đầu tiên là verdict `dac_ta/1`. JSON ở `f9f9023` bằng JSON trong VERDICT-DAC-TA-1.md (`True`). | KHỚP |
| §0: sáu lớp lên lần 3, kèm sáu mục sổ `7829616805` … `7829618367` | H12 | Sáu comment, mỗi comment đúng một lớp kế thừa, hợp lệ theo Q6 vế 1–5 | KHỚP |
| §1: ba comment của wp1689/#1691 và nguồn thẩm quyền ma/1 | `curl …/issues/comments/{7692039580,7665348596,7689500266,7665327634}`; `sha256sum VERDICT-WP1689-MA-1.md` | M8 `ma/2 approve, K4 4d52e…`; bảng `WP1689-NO-R1-F1 \| WP1689-R1-F1 …`; `mien_p3: 6ca06bf… WP1689-R1-F1,…,F9` và `windows: 6ca06bf… not_required`; ma/1 dẫn sha256 `2a57158f…`, tệp ở đây cũng `2a57158f…` | KHỚP |
| `ISSUE-1761.md` là thân Issue #1761 | `curl …/issues/1761` | Trùng nội dung, chỉ khác một dòng trống cuối | KHỚP |
| Khối YAML có 22 mục; mỗi `neo` xuất hiện 1 lần; `replace` bằng bản sao; sinh bằng `safe_dump` | `$T2 yaml` | `muc 22 {'F1': 2, 'F2': 3, 'F3': 2, 'F4': 3, 'F5': 5, 'F6': 1, 'F7': 2, 'F8': 2, 'F9': 2}`; `22 / 22 []`; tệp trùng tên (22); `safe_dump round-trip: True` | KHỚP |
| 13 mục giữ từ r1; 9 mục `v_…` chép từ khối tái lập của dac_ta/1 | `$T2 yaml` (nạp `BIEN_THE` của `$T1`) | `13 muc r1 giu nguyen trong r2: True`; 9/9 mục `v_` bằng `BIEN_THE` cả `no`, `neo` lẫn `thay` | KHỚP |
| E1: các bộ (khối, byte) theo từng `conclusion` | `liet_ke.py e1` | 11 dòng khớp bảng (byte 166, 166, 166, 6 × 166, 0, 166); `LOI_JOB module … == viet tay: True` | KHỚP |
| E1, dòng `success`: "(đã có ở c115/c100)" | `$T2 bien_the` (`h_bam_passed`) | c115 và c100 rc 0; c93 rc 3 `[c93.2]`, c98 rc 3 `[c98.4]` | LỆCH về nguồn: độ phủ có thật, nhưng nằm ở c93/c98 (DT2-F1). |
| E2: bảy trạng thái, mỗi trạng thái in đúng một dòng kết LF | `liet_ke.py e2` | 7 × `1 [...] LF: True`; nhánh ngoài danh sách in `buoc=None` | KHỚP |
| E2: "`not_measured` với ba lý do" | đếm danh sách trong đặc tả | Bốn lý do: `job_khong_success`, `khong_co_trong_BUOC_VAN_HANH`, `che_do_khong_xac_dinh`, `song_sinh_khong_dat` | LỆCH (diễn đạt; gộp vào DT1-F5) |
| E3: danh sách 8 lời gọi có thứ tự, trên hai fixture | `liet_ke.py e3` | `8 == bang E3: True` ×2 | KHỚP |
| E4: năm lý do × job `failure`/`cancelled` cho `(not_measured, <lý do>, None)` | `liet_ke.py e4` | 5/5 khớp, đủ cả sáu `LOI_JOB` | KHỚP. Còn một lý do bậc 1 dựng được ngoài danh sách (H6). |
| E5: năm hình cho `(not_measured, "tiem", None)`; cặp đích `("canh", 1)` | `liet_ke.py e5` | 5/5 khớp; ghép thật `[('canh', 0), ('canh', 1)]`; hình bị loại trừ cho `che_do_khong_xac_dinh` | KHỚP |
| E6 | `liet_ke.py e6` | Không có số. Đo được 15 nhánh; danh sách tối thiểu chạm 12. | Không phải lời khai số; xem DT1-F8 |
| N7: bảng nền 22 phản chứng × 28 ca | `$T1 n7` (đủ 22 bản); `$T2 n7` (19 dòng chung, trùng từng dòng, rồi bị dừng vì giới hạn thời gian của tác vụ nền); CLI `--mot-ca` cho bốn bản | 12 bản `{0: 28}`; `hash_int`/`hash_dict` `{0: 27, 4: 1}` ở c115; `hash_prefix_0/1` `{0: 27, 3: 1}` cùng `<177#5b00d30fd4> [c115.1]`; `extra_join_env`/`extra_do_two`/`v_join_env_genexpr` `{0: 26, 3: 2}` ở c107.1/c108.1, c118 rc 0; `extra_join_no_job` `{0: 24, 4: 4}` `KeyError: 'canh'`; `drop_rc_key`: c93, c94 rc 3, c100/c103/c106/c114/c119/c120 rc 4; `v_drop_rc_buoc_loi` `{0: 26, 4: 2}` ở c100/c114. CLI: `hash_int rc=4`, `hash_prefix_0 rc=3`, `extra_join_env rc=0`, `drop_rc_key rc=4`. | KHỚP |
| §6.3: chín ca, 22 đột biến, 22 mục `VH_DAU_GIET` | H2 | Thi công được; 22/22 | KHỚP |
| §7: ước 280–400 dòng thêm, dưới trần `sensitive` | đọc §7; dòng khai ADR-0053 | 400 < 450, 1 tệp < 6; mã mô phỏng của chín ca và helper khoảng 150 dòng, chưa kể 44 dòng bảng | KHÔNG ĐO ĐƯỢC (là ước lượng), nhưng hợp lý |
| §10: số đếm vào và sau `dac_ta/1` | H16; bản ghi `dac_ta-1.json` của wp1761 | Sáu lớp 2 → 3; `nghiem-thu-vuot-danh-sach-dong` 1 → 1; hai lớp mới 0 → 1; "ba lớp đang ở 1" đúng ba lớp | KHỚP |
| Write set một tệp; ngoài phạm vi; `luat_dung`; E2 | đọc §4, §5, §8; `grep -n mien_p3 .claude/dev/packet_loop.py` | Khớp ISSUE mục 1–2. M9 áp vì diff chạm `ops/**/*.py`. K5 vẫn đòi dòng `mien_p3: <h> …` của chủ kho (dòng 3897), nên câu hỏi miễn P3 là E2 theo bảng chuyển tiếp của ADR-0067. | KHỚP |

## FINDING

### WP1761-DT1-F5 · P3 · `phep-kiem-buoc-thieu-quan-sat-dau-ra` · VÁ HỜ (mang sang)

**Vị trí:** SPEC.md dòng 92–95 (E2) và dòng 249–250 (c124).

**Vấn đề:** Sản phẩm in đúng MỘT dòng `BUOC_VAN_HANH:` cho mọi khối (`ops/ci_provenance.py` dòng 1121–1123). Vì vậy mọi cặp (trạng thái, lý do) mà `do_buoc_van_hanh` hay `thu` trả ra đều là một trạng thái in dòng CLI. Truy vết H8 cho 15 nhánh trả khối, nhánh nào cũng có fixture trong c93–c120.

E2 chỉ chọn tay bảy cặp: `failed` có một lý do (`buoc_khong_success`), còn `not_measured` có bốn lý do. Danh sách đóng đã dùng phản chứng điều kiện theo lý do (`v_dup_che_do`), nên một phản chứng điều kiện theo lý do khác là cùng cơ chế. Ba biến thể dưới đây lọt c124 theo chữ r2, và lọt cả 28/28 ca cũ:

- c103 và c100 chỉ đọc dòng khớp ĐẦU tiên qua `vh_cli`.
- c116 chỉ xét `passed`.

Đây chính là vế "các lý do not_measured khác lý do được chọn" của DT1-F5, cộng thêm vế `failed`.

Ngoài ra, E2 ghi "`not_measured` với ba lý do" nhưng liệt kê bốn. Cả bốn đều đo lại đúng: một dòng, kết LF. Reviewer xếp chỗ đếm sai này ở mức diễn đạt, theo tiền lệ DT1-F9 của `dac_ta/1`. Lý do: danh sách tường minh và đủ, và c124 lặp "mọi trạng thái của E2". Dù vậy, chỗ ấy vẫn phải sửa.

**Tái hiện:** chạy `python3 -B "$T2" bien_the`, đọc ba dòng F4. Ba biến thể dùng chung neo với `dup_failed` (dòng `f"buoc=… du_bon_moc=…")` của `main`), chỉ khác điều kiện:

- `vh["ly_do"] == "thieu_dau_duong"`;
- `vh["trang_thai"] == "failed" and vh["ly_do"] == "job_khong_success"`;
- `vh["ly_do"] == "buoc_khong_duy_nhat"`.

```
BIEN_THE F4 h_dup_thieu_dau_duong [('c124', 0, None)]
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F4 h_dup_job_loi [('c124', 0, None)]
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F4 h_dup_khong_duy_nhat [('c124', 0, None)]
    28 ca c93-c120: ({0: 28}, [])
h_dup_thieu_dau_duong | so dong CLI goc/bien the: 1 2
```

**Đề xuất sửa:**

- c124 lặp bảng 15 nhánh của E6 (xem DT1-F8). Mỗi nhánh dùng một fixture và một dòng CLI viết tay, so nguyên dòng.
- Sửa "ba lý do" thành "bốn lý do", hoặc bỏ con số.
- Không thêm phản chứng bắt buộc.

### WP1761-DT1-F8 · P3 · `conclusion-khong-chung-minh-rc` · VÁ HỜ (mang sang)

**Vị trí:** SPEC.md dòng 113–115 (E6), 265–266 (c129), 348–349 (§11) và 276–278 (N1).

**Vấn đề:**

- E6 định nghĩa nhánh bằng "mọi nhánh mà c93, c94, c100, c103, c106, c114, c119, c120 đi qua (gồm ít nhất …)", còn §11 xếp phép đo E6 vào `chua_do_duoc`. Như vậy DT1-F8 được vá bằng một phép liệt kê chưa đo, trái với luật r2 tự đặt ở §2: phép liệt kê phải đo từ sản phẩm và viết tay thành bảng kèm nguồn đo. Theo §8.3, lớp còn "phần phải đo để đóng" thì chưa phải ĐÃ VÁ THẬT.
- Reviewer đã đo E6 (H8). Tám ca đi qua 11 nhánh; cộng bốn nhánh của lý do E4 thì đủ 15/15. Nhưng danh sách "gồm ít nhất" chỉ chạm 12 nhánh. Nó thiếu nhánh 499 (`buoc_chua_xong`), nhánh 513 (`not_measured/job_khong_success`) và nhánh `else` của `thu` ở dòng 679–680. Nhánh `else` là khối dựng bằng `khoi_van_hanh` khi bộ (lượt, attempt, job) không khớp; c94.6 đi qua nhánh này.
- N1 chỉ ghim nhánh 503 (`v_drop_rc_buoc_loi`) và nhánh chung (`drop_rc_key`). Một c129 chỉ lặp danh sách tối thiểu vẫn qua N1, mà để lọt `h_drop_rc_thu_else`, biến thể không ca cũ nào thấy (28/28 xanh). Hai biến thể còn lại chỉ làm ca cũ chết rc 4, tức đúng triệu chứng của nợ F9.
- §11 bảo executor chọn fixture "từ các fixture có sẵn (c106, c93, c94, c100, c103, c114, c119, c120)". Nhưng bốn lý do E4 nằm trong E6 lại có fixture ở c101, c109, c112, hoặc ở chính E4.

**Tái hiện:** chạy `python3 -B "$D/liet_ke.py" e6`, rồi `python3 -B "$T2" bien_the` và đọc ba dòng F9.

```
E6 nhanh (dong return) ma 8 ca di qua: [('dbvh', 491), ('dbvh', 499), ('dbvh', 501), ('dbvh', 503), ('dbvh', 509), ('dbvh', 511), ('dbvh', 513), ('dbvh', 515), ('dbvh', 517), ('dbvh', 518), ('thu_else', 680)]
E6 nhanh c93-c120 di qua NGOAI 8 ca: [('dbvh', 480), ('dbvh', 484), ('dbvh', 488), ('dbvh', 496)]
E6 dong `return ra(` cua san pham: [480, 484, 488, 491, 496, 499, 501, 503, 509, 511, 513, 515, 517, 518] | khong ca nao (c93-c120) di qua: []
BIEN_THE F9 h_drop_rc_thu_else [('c129', 3, ('c129.1', "('680 thu_else',)")), ('c129_it', 0, None)]
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F9 h_drop_rc_chua_xong [('c129', 3, ('c129.1', "('499 buoc_chua_xong',)")), ('c129_it', 0, None)]
    28 ca c93-c120: ({0: 27, 4: 1}, [('c100', 4, "HONG:c100_vh_ket_luan:KeyError: 'rc_suy_tu_conclusion'")])
BIEN_THE F9 h_drop_rc_job_null [('c129', 3, ('c129.1', "('513 job_null',)")), ('c129_it', 0, None)]
    28 ca c93-c120: ({0: 26, 4: 2}, [('c100', 4, …), ('c114', 4, …)])
```

Trong output, `c129` là mô phỏng lặp đủ 15 nhánh (bảng `E6_DU` trong script), còn `c129_it` là mô phỏng chỉ lặp đúng danh sách "gồm ít nhất" (bảng `E6_IT`).

**Đề xuất sửa:**

- Ghi E6 thành bảng đo trong §6.1: 15 nhánh, gồm 14 dòng `return ra(` từ 480 tới 518 và nhánh `else` của `thu`. Mỗi nhánh kèm một fixture và nguồn của fixture ấy; `E6_DU` trong script là một bản như vậy.
- Bỏ chữ "gồm ít nhất".
- Sửa §11 cho khớp nguồn fixture: c101, c109, c112 cho các lý do E4, và c94.6 cho nhánh `else`.
- Không cần thêm phản chứng bắt buộc.

### WP1761-DT1-F10 · P3 · `chi-them-khong-chan-gan-lai-ten-cu` · VÁ HỜ (mang sang)

**Vị trí:** SPEC.md dòng 285–290 (N6(b)).

**Vấn đề:** N6(b) cấm theo một liệt kê dạng cú pháp: `def`, `class`, gán, và gán thuộc tính hay phần tử lên một tên cấp đầu. Dòng thêm vẫn gán lại hay sửa một tên cấp đầu cũ được bằng ít nhất năm dạng nằm ngoài liệt kê ấy:

- gán qua `globals()[…]`; kho đã dùng mẫu này bên trong hàm, có hoàn nguyên, ở `n89_wd` và `n89_vh_giau`;
- `setattr(sys.modules[__name__], …)`;
- `import … as <tên cũ>`;
- tên cũ làm đích của `for` hay `with`;
- sửa tại chỗ một đối tượng cũ, như `VH_SINH.append(…)` hay `N89_WF_SINH.update(…)`.

Cả năm dạng đều cho 0 dòng xoá ở `numstat`, và tập giao rỗng nếu cài N6(b) đúng theo chữ. Đây là cùng gốc "danh sách CẤM không bao giờ đủ" mà §8 của protocol đã nêu. N3 chỉ bắt được những lần sửa làm một đột biến có sẵn đổi màu; những lần sửa làm yếu ca cũ mà không chạm đột biến nào thì không ai thấy.

**Tái hiện:** chạy `python3 -B "$T2" n6`. Script chèn một hàng vào hai literal, thêm một ca `@ca` và một helper làm head hợp lệ, rồi thêm từng dạng vào cuối tệp.

```
N6b hop le: 1 ca @ca + helper + hang chen vao 2 literal -> ([], [...])
N6b def vh_tt them (vi du cua SPEC) -> (['vh_tt'], [...])
N6b N89_WF_SINH[...] = (gan phan tu) -> (['N89_WF_SINH'], [...])
N6b globals()['vh_cli'] = ... (gan qua globals) -> ([], [..., 'Assign:globals'])
N6b setattr(sys.modules[__name__], 'vh_tt', ...) -> ([], [..., 'Expr:'])
N6b VH_SINH.append(...) (sua doi tuong cu) -> ([], [..., 'Expr:'])
N6b import ... as vh_tt -> ([], [..., 'ImportFrom:'])
N6b for vh_tt in ... -> ([], [..., 'For:'])
```

**Đề xuất sửa:** đổi N6(b) thành danh sách CHO PHÉP. Một câu lệnh cấp đầu mới chỉ được thuộc một trong ba loại:

1. `def` hay `class` mang tên mới, với decorator duy nhất là `ca`;
2. phép gán mà mọi đích đều là Name mới;
3. hai lần chèn phần tử vào literal `DOT_BIEN` và `VH_DAU_GIET`.

Mọi câu lệnh cấp đầu mới khác đều làm N6(b) đỏ: Expr, Import, For, With, Del, AugAssign, hay phép gán có đích không phải Name mới. Có thể kèm một phép so không gian tên sau khi nạp: trên HEAD, mọi tên cấp đầu của master phải giữ đúng định nghĩa cũ.

### WP1761-DT2-F1 · P3 · `bien-payload-khong-neo` · mới

**Vị trí:** SPEC.md dòng 81–90 (E1) và dòng 243–246 (c121, c122).

**Vấn đề:** E1 liệt kê theo trục `conclusion` của job, với bước đích `success` và log mặc định. Vì vậy c121 và c122 chỉ đi qua hai dòng trả có payload: 509 và 513.

Payload (kèm `sha256`) được tạo một lần ở `_vh_log`, dòng 462. Sau đó, nhánh trả quyết định payload có đi ra khối hay không. Ngoài 509 và 513, ba nhánh khác cũng trả `byte` kèm payload:

- dòng 515: `song_sinh_khong_dat` và các lý do của đường cũ;
- dòng 517: `failed/thieu_dau_duong`;
- dòng 518: `passed`.

Nếu băm chỉ sai ở 515 hay 517 thì không ca nào thấy. c103 chỉ so byte, còn c93.2 và c98.4 chỉ xét nhánh `passed`. Đây là cùng cơ chế với nợ F1/F2: `timed_out_hash` và `v_int_timed_out` cũng là băm sai, hay sai kiểu, ở MỘT dòng trả. Ở nhánh 517, băm sai KIỂU cũng lọt, nên luật kiểu của F2 chưa từng được thử ở đó. Ba biến thể đều không tương đương: trên fixture của nhánh, bản gốc công bố băm khớp tệp, còn biến thể công bố băm của tệp rỗng hay giá trị `1`.

Phụ: dòng `"success" | passed | 166 (đã có ở c115/c100)` của E1 dẫn sai nguồn. c115 chỉ lặp `None`, `failure` và `cancelled`, còn c100 không đọc `sha256`. Hai ca thật sự bắt băm sai ở nhánh `passed` là c93.2 và c98.4.

**Tái hiện:** chạy `python3 -B "$T2" bien_the` và đọc bốn dòng F1/F2. Neo của 517 là `return ra("failed", "thieu_dau_duong", byte)`; thay của nó chèn thêm `payload=` mang băm của `b""` (hoặc `{"sha256": 1}`) như `timed_out_hash`.

```
BIEN_THE F1 h_bam_thieu_dau_duong [('c121', 0, None), ('c122', 0, None)]
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F1 h_bam_song_sinh [('c121', 0, None), ('c122', 0, None)]
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F1 h_bam_passed [('c121', 0, None), ('c122', 0, None)]
    28 ca c93-c120: ({3: 2, 0: 26}, [('c93', 3, '(<146#ecc7962c44>, 166) [c93.2]'), ('c98', 3, "('passed', (2, False), <228#430a9f5758>) [c98.4]")])
BIEN_THE F2 h_int_thieu_dau_duong [('c122', 0, None), ('c121', 0, None)]
    28 ca c93-c120: ({0: 28}, [])
h_bam_thieu_dau_duong nhanh 517 | goc: ('failed', 'thieu_dau_duong', 33, "'9f7fa5f4f3ddf", True, 1) | bien the: ('failed', 'thieu_dau_duong', 33, "'e3b0c44298fc1", False, 1)
```

**Đề xuất sửa:**

- c121 và c122 lặp thêm mỗi dòng trả có payload: 515 với `vh([vh_nhom(in_lai=[])])`, 517 với fixture của c103, và 518 với `vh()`. Ở mỗi dòng, so byte với payload viết tay của chính fixture ấy, và so `sha256` với băm của byte đọc từ đĩa. Luật kiểu áp ở mọi dòng.
- Sửa nguồn ở dòng `success` của E1 thành c93.2 và c98.4.
- Không cần thêm phản chứng bắt buộc.

## Bản ghi verdict_lop.v1 · dac_ta/2

Kiểm bằng lệnh sau, chạy từ `cay-kho/`:

```
python3 -B .claude/dev/packet_loop.py kiem-verdict <tệp dac_ta-2> --truoc <dac_ta-1.json của f9f9023>
```

Kết quả: `kiem-verdict HỢP LỆ: wp1761 dac_ta-2 ket_luan=approve`, rc 0.

Theo Q5 ràng buộc 3, `bang_lop` có đủ tám lớp còn mở ở lượt 1. Bốn lớp đóng ở lượt này mang `dong`, bốn lớp có finding mang `mo` ở mức P3.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1761",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "80c1e8af1fa255586ed432283dc6f30a014ad64321458d2ed2875ae4bfdd5a96",
  "luc": "2026-12-18T04:34:38Z",
  "reviewer": {
    "provider": "claude",
    "model_family": "claude"
  },
  "nguon": "VERDICT.md",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "WP1761-DT1-F5",
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "muc": "P3"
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
      "class_slug": "song-sinh-khong-kiem-ngu-canh",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "bien-payload-khong-neo",
      "finding_ids": [
        "WP1761-DT2-F1"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "dot-bien-bi-chot-khac-che",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "finding_ids": [
        "WP1761-DT1-F5"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "thu-tu-uu-tien-d9-thieu-doi-chung",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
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
      "class_slug": "hinh-dang-ke-thua-dien-giai-q3",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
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
      "finding_id_truoc": "WP1761-DT1-F1",
      "class_slug": "song-sinh-khong-kiem-ngu-canh",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Mô phỏng c125 theo chữ r2 (bọc không lọc, danh sách có thứ tự = E3, so có kiểu khoá) trên vh() và n89_vh_giau: xanh trên master; 5/5 phản chứng F5 chết rc 3 ở c125.1, gồm v_join_env_genexpr (khung <genexpr>) và v_join_env_genexpr_giau; extra_join_no_job tới chốt, không ném. Đo lại E3: 8 lời gọi, đúng thứ tự, cả hai fixture."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F2",
      "class_slug": "bien-payload-khong-neo",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "c121 r2 lặp E1 = None, neutral, khac_la, sáu LOI_JOB (mọi conclusion đi tới dòng 509/513): v_neutral_hash và timed_out_hash chết rc 3 ở c121.2; E1 đo lại khớp (166 byte, băm khớp, skipped 0 byte)."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F3",
      "class_slug": "bien-payload-khong-neo",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Luật kiểu áp c121–c123, c122 lặp đủ E1: v_int_timed_out, hash_int, hash_dict chết rc 3 ở c122.1, không ca mô phỏng nào ném (rc 4 = 0/3)."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F4",
      "class_slug": "dot-bien-bi-chot-khac-che",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "c123 đưa repr trần 66 ký tự vào vh_chot: hash_prefix_0/1 cho ('c123.1', 'ffff…0000') ≠ ('c123.1', 'ffff…1111') qua đúng regex và cửa sổ 200 ký tự của --vh-dau-giet; N2 đạt."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F5",
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "nhan": "VÁ HỜ",
      "bang_chung": "c124 r2 chỉ lặp 7 trạng thái của E2; h_dup_thieu_dau_duong, h_dup_job_loi, h_dup_khong_duy_nhat (in lặp dòng ở lý do ngoài E2) xanh trên c124 mô phỏng và 28/28 ca c93–c120. E2 còn ghi 'ba lý do' nhưng liệt kê bốn."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F6",
      "class_slug": "thu-tu-uu-tien-d9-thieu-doi-chung",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "c127 r2 lặp 5 lý do E4 × 6 LOI_JOB, phủ đủ 5 dòng return bậc 1 (480, 484, 488, 491, 496): v_tier1_khong_duy_nhat_cancelled, cancelled_tier và biến thể săn h_tier1_ma_tran_cancelled chết rc 3 ở c127.1."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F7",
      "class_slug": "conclusion-khong-chung-minh-rc",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "E5 đo lại: 5 hình ra (not_measured, tiem, None), hình loại trừ ra che_do_khong_xac_dinh; c128 r2 xanh trên master; guess_wrong_position, v_guess_if_present và biến thể săn h_guess_ghep0 (đoán rc ở lời ghép 0) chết rc 3 ở c128.1."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F8",
      "class_slug": "conclusion-khong-chung-minh-rc",
      "nhan": "VÁ HỜ",
      "bang_chung": "E6 không được đo trong đặc tả (§11 chua_do_duoc). Truy vết: 8 ca + E4 đi qua 15 nhánh; danh sách 'gồm ít nhất' bỏ 499, 513 và nhánh else của thu (dòng 680). h_drop_rc_thu_else xanh trên 28/28 ca cũ và trên c129 lặp danh sách tối thiểu, chỉ đỏ khi c129 lặp đủ 15 nhánh; N1 chỉ ghim nhánh 503."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F9",
      "class_slug": "hinh-dang-ke-thua-dien-giai-q3",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "§10 r2 ghi lý do bảo thủ cho lớp đếm 1, tách luật theo số đếm từng lớp, dẫn M8 review.offline (ma/2 approve, K4 4d52e…) cho ma/2; khớp dac_ta-1.json/ma-1.json của wp1689 và pre-merge-review.json."
    },
    {
      "finding_id_truoc": "WP1761-DT1-F10",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "nhan": "VÁ HỜ",
      "bang_chung": "Cài N6(b) theo chữ: đỏ với def vh_tt và N89_WF_SINH[...] = …, nhưng xanh với globals()['vh_cli'] = …, setattr(sys.modules[__name__], 'vh_tt', …), from json import dumps as vh_tt, for vh_tt in …, VH_SINH.append(…) — mọi dạng đều gán lại hay sửa tên cấp đầu cũ bằng dòng thêm, N4 vẫn 0 dòng xoá."
    }
  ]
}
```

## Tái lập

Chạy từ thư mục chứa VERDICT.md, tức thư mục có SPEC.md, SPEC-R1.md, VERDICT-DAC-TA-1.md, `phan-chung/` và `cay-kho/`. Khối dưới trích bốn script vào thư mục tạm `$D`: một script từ VERDICT-DAC-TA-1.md và ba script từ tệp này. Script chỉ đọc `cay-kho/`; mọi bản biến thể được ghi vào `tempfile.mkdtemp()`.

Thời lượng đo được:

- `$T1`: khoảng 7–8 phút cho chín chế độ (riêng `n7` khoảng 6 phút).
- `--vh-dau-giet`: 1 phút 41 giây.
- `$T2 bien_the`: khoảng 6 phút.
- `liet_ke.py e6`: vài phút, vì chạy dưới `sys.settrace`.
- Các chế độ còn lại: dưới 1 phút mỗi chế độ.

~~~bash
D=$(mktemp -d); export D
python3 -B - <<'EXTRACT'
import os, re
from pathlib import Path
for src, n in (("VERDICT-DAC-TA-1.md", 1), ("VERDICT.md", 3)):
    blocks = re.findall(r'<!-- do: ([a-z_0-9]+\.py) -->\n~~~python\n(.*?)\n~~~', Path(src).read_text(encoding='utf-8'), re.S)
    assert len(blocks) == n, (src, len(blocks))
    for name, code in blocks:
        (Path(os.environ['D']) / name).write_text(code + '\n', encoding='utf-8')
EXTRACT
T1="$D/tai_lap_1761.py"; T2="$D/tai_lap_1761_r2.py"
# (1) khối tái lập của VERDICT-DAC-TA-1.md, chạy lại từ thư mục này (ca theo chữ r1, nay trên khối YAML 22 mục của r2)
for m in yaml reviewer goc phan_chung bien_the bang dbt gan_lai n7; do python3 -B "$T1" $m; done
(cd cay-kho && time python3 -B ops/ci_provenance_test.py --vh-dau-giet)   # nền N1: 120/120
# (2) phép đo lượt 2: lời khai, khối YAML, ca theo chữ r2, biến thể săn, N6(b), DOT_BIEN_TEST, phép liệt kê E1–E6
for m in khai yaml goc phan_chung bien_the n6 dbt; do python3 -B "$T2" $m; done
python3 -B "$D/liet_ke.py" tat_ca
# (3) ai-dang-giu trên mirror riêng có đủ nhánh máy chủ (cay-kho không bị fetch)
git clone -q --mirror --local cay-kho "$D/kho2.git" && git -C "$D/kho2.git" remote set-url origin https://github.com/ducthangho/tra-luat.git \
  && git -C "$D/kho2.git" config remote.origin.mirror false && git -C "$D/kho2.git" fetch -q origin '+refs/heads/*:refs/remotes/origin/*'
(cd cay-kho && python3 -B ops/lease_publish.py ai-dang-giu --root "$D/kho2.git" ops/ci_provenance_test.py | tail -1)
# (4) sáu mục sổ theo Q6 (GET công khai, không ghi)
curl -s 'https://api.github.com/repos/ducthangho/tra-luat/issues/1761/comments?per_page=100' -o "$D/c1761.json"
python3 -B "$D/q6.py" "$D/c1761.json" 2026-12-18T03:48:35Z
# (5) bản ghi Q5 của lượt này, kiểm với tiền nhiệm ở f9f9023
python3 -B - <<'JSON' > "$D/dac_ta-2.json"
import re
from pathlib import Path
print(re.search(r'## Bản ghi verdict_lop.v1 · dac_ta/2.*?```json\n(.*?)\n```', Path('VERDICT.md').read_text(encoding='utf-8'), re.S)[1])
JSON
git -C cay-kho show f9f9023:ops/specs/wp1761/review/verdict_lop/dac_ta-1.json > "$D/dac_ta-1.json"
(cd cay-kho && python3 -B .claude/dev/packet_loop.py kiem-verdict "$D/dac_ta-2.json" --truoc "$D/dac_ta-1.json")
git -C cay-kho status --porcelain --ignored | wc -l   # phải là 0
~~~

<details>
<summary>tai_lap_1761_r2.py</summary>

<!-- do: tai_lap_1761_r2.py -->
~~~python
"""Tái lập phép đo của reviewer wp1761 dac_ta/2 trên SPEC r2 (sha256 80c1e8af…). Chạy từ thư mục chứa VERDICT.md (có SPEC.md,
SPEC-R1.md, phan-chung/, cay-kho/); chế độ `yaml` cần thêm `$D/tai_lap_1761.py` trích từ VERDICT-DAC-TA-1.md.
Chỉ ĐỌC cay-kho; bản biến thể ghi vào thư mục tạm của reviewer. Mô phỏng c121–c129 theo CHỮ của SPEC r2 §6.1/§6.3 — phép đo
của reviewer, KHÔNG phải mã bàn giao. Chốt dùng chính `vh_chot` của tệp test nên thông điệp, thẻ và cửa sổ 200 ký tự như N1.
Chế độ: khai · yaml · n7 · goc · phan_chung · bien_the · n6 · dbt · thoi_gian
"""
import ast, copy, hashlib, importlib.util, os, re, subprocess, sys, tempfile, time, yaml
from collections import Counter
from pathlib import Path

R = Path.cwd()
K = R / "cay-kho"
BT = Path(tempfile.mkdtemp(prefix="bt1761r2_"))
sys.path.insert(0, str(K / "ops"))
import ci_provenance_test as t   # noqa: E402

GOC = t.MA
SRC = GOC.read_text(encoding="utf-8")
SPEC_TXT = (R / "SPEC.md").read_text(encoding="utf-8")
KHOI = re.search(r"^```yaml\n(.*?)^```", SPEC_TXT, re.M | re.S)[1]
SPEC = yaml.safe_load(KHOI)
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


# ---------- bảng liệt kê viết tay (đo trên master 0f78413, SPEC §6.1) ----------
E1 = (None, "neutral", "khac_la") + LOI
L = "BUOC_VAN_HANH: {} run=5 attempt=1 job=1 buoc={} du_bon_moc=false\n"
E2 = [("passed", {}, L.format("passed", 3)),
      ("failed", {"buoc_rest": {"conclusion": "failure"}}, L.format("failed", 3)),
      ("skipped", {"buoc_rest": {"conclusion": "skipped"}}, L.format("skipped", 3)),
      ("nm_job_null", {"jk": {"conclusion": None}}, L.format("not_measured", 3)),
      ("nm_ngoai", {"buoc_yaml": [{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}]}, L.format("not_measured", None)),
      ("nm_che_do", {"nhom": [t.vh_nhom(dong=False)]}, L.format("not_measured", 3)),
      ("nm_song_sinh", {"nhom": [t.vh_nhom(in_lai=[])]}, L.format("not_measured", 3))]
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
# E6 ĐO bằng truy vết (liet_ke.py e6): mọi dòng `return ra(` của do_buoc_van_hanh + nhánh else của `thu` (dòng 680), một fixture mỗi nhánh
E6_DU = [("480 steps_rest_sai_dang", dict(jk={"steps": 1})),
         ("484 job_ma_tran", dict(job_yaml={"strategy": {"matrix": {"label": ["x"]}}})),
         ("488 buoc_khong_duy_nhat", dict(buoc_yaml=[{"run": t.VH_RUN, "env": dict(t.VH_ENV)}] * 2)),
         ("491 khong_co_trong", dict(buoc_yaml=[{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}])),
         ("496 lech", dict(buoc_yaml=t.vh_buoc(), buoc_sau=True, dao_so=True)),
         ("499 buoc_chua_xong", dict(buoc_rest={"status": "in_progress", "conclusion": None})),
         ("501 skipped", dict(buoc_rest={"conclusion": "skipped"})),
         ("503 buoc_khong_success", dict(buoc_rest={"conclusion": "failure"})),
         ("509 job_loi", dict(jk={"conclusion": "failure"})),
         ("511 hong", dict(nhom=[t.vh_nhom() + [f"{t.vh_g(16)} {t.VH_JSON[0]}"]], jk={"conclusion": None})),
         ("513 job_null", dict(jk={"conclusion": None})),
         ("515 song_sinh", dict(nhom=[t.vh_nhom(in_lai=[])])),
         ("517 thieu_dau_duong", dict(nhom=[t.vh_nhom(pl=('{"ma": "x"}', "{}", '{"workflow": "a"}'))])),
         ("518 passed", dict()),
         ("680 thu_else", dict(khoa="khac", jk={"run_id": 6}))]
# Cách đọc tối thiểu của E6: đúng danh sách "gồm ít nhất" của SPEC §6.1 (passed, failed/buoc, failed/job, failed/thieu_dau_duong,
# skipped, lý do E4, not_measured header chưa xác thực — bốn fixture c106)
E6_IT = ([x for x in E6_DU if x[0].split()[0] in ("518", "503", "509", "517", "501")] + [(f"E4 {a}", b) for a, b in E4]
         + [(f"c106 {k}", dict(nhom=[n])) for k, n in enumerate((t.vh_nhom(in_lai=["echo unrelated"]), t.vh_nhom(in_lai=[]),
                                                                  t.vh_nhom(dong=False), t.vh_nhom(header=("##[group]x",) + t.VH_HEADER)))])
CHE_DO_E6 = {"e6": "du"}


# ---------- chín ca mô phỏng theo chữ SPEC r2 §6.3 ----------
def c121():
    m = tuple(t.nap().LOI_JOB)
    t.vh_chot(m == LOI, "c121.1", "F1 LOI_JOB viết tay khớp module", m)
    sai = []
    for kl in E1:
        r = t.vh(jk={"conclusion": kl})
        bam, ok = s_bam(r)
        if not (r.byte == t.VH_BYTE and ok):
            sai.append((kl, len(r.byte) if type(r.byte) is bytes else None, bam if type(bam) is str else repr(bam)))
    t.vh_chot(not sai, "c121.2", "F1 byte tệp và băm công bố trên mọi dòng ghi payload của E1", tuple(sai))


def c122():
    sai = []
    for kl in E1:
        r = t.vh(jk={"conclusion": kl})
        bam, ok = s_bam(r)
        if not (type(bam) is str and len(bam) == 64 and re.fullmatch(r"[0-9a-f]{64}", bam) and ok):
            sai.append((kl, repr(bam)))
    t.vh_chot(not sai, "c122.1", "F2 sha256 công bố là str 64 hex thường bằng băm byte tệp", tuple(sai))


def c123():
    r = t.vh(jk={"conclusion": None})
    bam, ok = s_bam(r)
    t.vh_chot(ok, "c123.1", "F3 băm công bố ở nhánh job null", bam)   # repr trần ≤ 110 ký tự: vh_rut không nén


def c124():
    sai = []
    for nhan, kw, dong in E2:
        ds = s_cli(t.vh(**kw))
        if ds != [dong]:
            sai.append((nhan, len(ds), tuple(ds)))
    t.vh_chot(not sai, "c124.1", "F4 đúng một dòng BUOC_VAN_HANH kết LF trên mọi trạng thái của E2", tuple(sai))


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


def c129():
    vang = []
    for nhan, kw in (E6_DU if CHE_DO_E6["e6"] == "du" else E6_IT):
        kq = t.vh(**kw).kq
        if not (type(kq) is dict and "rc_suy_tu_conclusion" in kq):
            vang.append(nhan)
    for k in (0, 1):   # nhánh tiêm của c120
        sua, _ = t.vh_boc(gia_ghep=(dict(TIEM), None), ghep_thu=k)
        kq = t.vh(sua=sua).kq
        if not (type(kq) is dict and "rc_suy_tu_conclusion" in kq):
            vang.append(f"c120.{k}")
    t.vh_chot(not vang, "c129.1", "F9 khoá rc_suy_tu_conclusion có mặt trên mọi nhánh E6", tuple(vang))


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


# ---------- biến thể săn (cùng cơ chế với nợ, NGOÀI danh sách đóng) ----------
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
NEO_G0 = "    if ghep is None or (khoa, i) not in ghep:\n"
NEO_LECH = '        return ra("not_measured", lech)\n'
NEO_MT = '        return ra("not_measured", "job_ma_tran_hoac_ten_bieu_thuc")   # mục 7: job ma trận / tên sinh từ biểu thức — ngoài phạm vi\n'
BIEN_THE = [   # (nợ, tên, neo, thay, ca mới đích)
    ("F1", "h_bam_thieu_dau_duong", NEO_TDD, f'        return ra("failed", "thieu_dau_duong", byte, {BAM_RONG})\n', ["c121", "c122"]),
    ("F1", "h_bam_song_sinh", NEO_SS, NEO_SS.replace(", byte)\n", f", byte, {BAM_RONG})\n"), ["c121", "c122"]),
    ("F1", "h_bam_passed", NEO_PASS, f'    return ra("passed", None, byte, {BAM_RONG}, dong_khop=', ["c121", "c122"]),
    ("F2", "h_int_thieu_dau_duong", NEO_TDD, '        return ra("failed", "thieu_dau_duong", byte, payload=kq["payload"] and kq["payload"] | {"sha256": 1})\n', ["c122", "c121"]),
    ("F4", "h_dup_thieu_dau_duong", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "thieu_dau_duong"'), ["c124"]),
    ("F4", "h_dup_job_loi", NEO_IN, NEO_IN + IN2.format(dk='vh["trang_thai"] == "failed" and vh["ly_do"] == "job_khong_success"'), ["c124"]),
    ("F4", "h_dup_khong_duy_nhat", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do"] == "buoc_khong_duy_nhat"'), ["c124"]),
    ("F7", "h_tier1_ma_tran_cancelled", NEO_MT, NEO_MT.replace('        return ra("not_measured", "job_ma_tran_hoac_ten_bieu_thuc")',
     '        return ra("failed", "job_khong_success") if job.get("conclusion") == "cancelled" else ra("not_measured", "job_ma_tran_hoac_ten_bieu_thuc")'), ["c127"]),
    ("F7", "h_tier1_lech_d_job_cancelled", NEO_LECH, '        return ra("failed", "job_khong_success") if job.get("conclusion") == "cancelled" and lech == "d_job_yaml_khong_duy_nhat" else ra("not_measured", lech)\n', ["c127"]),
    ("F8", "h_guess_ghep0", NEO_G0, NEO_G0 + '        if ghep is not None:\n            kq["rc_suy_tu_conclusion"] = 0\n', ["c128"]),
    ("F9", "h_drop_rc_thu_else", NEO_THU, NEO_THU.replace("khoi_van_hanh(*van_hanh) |", '{x: v for x, v in khoi_van_hanh(*van_hanh).items() if x != "rc_suy_tu_conclusion"} |'), ["c129", "c129_it"]),
    ("F9", "h_drop_rc_chua_xong", NEO_CX, '        return {x: v for x, v in ra("not_measured", "buoc_chua_xong")[0].items() if x != "rc_suy_tu_conclusion"}, b""\n', ["c129", "c129_it"]),
    ("F9", "h_drop_rc_job_null", NEO_JN, '        return {x: v for x, v in ra("not_measured", "job_khong_success", byte)[0].items() if x != "rc_suy_tu_conclusion"}, byte\n', ["c129", "c129_it"]),
]


def chay_dich(ca):
    if ca == "c129_it":
        CHE_DO_E6["e6"] = "it"
        try:
            return chay("c129")
        finally:
            CHE_DO_E6["e6"] = "du"
    return chay(ca)


# ---------- N6(b) theo chữ SPEC ----------
def ten_gan(stmt):
    """Tên cấp đầu mà một câu lệnh cấp đầu gán, theo đúng liệt kê của N6(b): def, class, gán, gán thuộc tính hay phần tử lên tên cấp đầu."""
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {stmt.name}
    ra = set()
    if isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        for tg in (stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]):
            for n in ast.walk(tg):
                if isinstance(n, ast.Name):
                    ra.add(n.id)
    return ra


def n6b(goc_src, moi_src):
    g, h = ast.parse(goc_src), ast.parse(moi_src)
    ten_goc = set().union(*(ten_gan(s) for s in g.body))
    dump_goc = Counter(ast.dump(s) for s in g.body)
    moi = []
    for s in h.body:
        d = ast.dump(s)
        if dump_goc[d]:
            dump_goc[d] -= 1
        else:
            moi.append(s)
    ngoai_le = {"DOT_BIEN", "VH_DAU_GIET"}
    return sorted({x for s in moi for x in ten_gan(s)} & ten_goc - ngoai_le), [type(s).__name__ + ":" + ",".join(sorted(ten_gan(s))) for s in moi]


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "khai":
        def g(*a):
            p = subprocess.run(["git", "-C", str(K), *a], capture_output=True, text=True)
            return p.returncode, p.stdout.strip()
        print("blob ci_provenance.py master/cabcfff:", g("rev-parse", "origin/master:ops/ci_provenance.py")[1], g("rev-parse", "cabcfff:ops/ci_provenance.py")[1],
              "| commit cabcfff..master cham tep:", g("rev-list", "--count", "cabcfff..origin/master", "--", "ops/ci_provenance.py")[1])
        fp = g("rev-list", "--first-parent", "origin/master")[1].split()
        print("blob ci_provenance_test.py master/6ca06bf:", g("rev-parse", "origin/master:ops/ci_provenance_test.py")[1], g("rev-parse", "6ca06bf:ops/ci_provenance_test.py")[1],
              "| commit 4e9c47a..master cham 2 tep:", g("rev-list", "--count", "4e9c47a..origin/master", "--", "ops/ci_provenance.py", "ops/ci_provenance_test.py")[1],
              "| 4e9c47a tren first-parent:", g("rev-parse", "4e9c47a")[1] in fp)
        print("shallow:", g("rev-parse", "--is-shallow-repository")[1])
        dong = SPEC_TXT.split("\n")
        # ADR-0055: dòng khai = mọi dòng BẮT ĐẦU bằng token; hợp lệ khi khớp trọn + ba phép đo; trần 10 chỉ khi đúng một dòng hợp lệ VÀ 0 dòng ADR-0052.
        # ADR-0053: áp khi có ĐÚNG MỘT dòng khớp trọn mẫu, và OID qua ba phép đo.
        for tok, duong, re_ in (("tran_loi_goi_codex: ADR-0055@", "docs/adr/0055-tran-loi-goi-codex-len-muoi.md", r"tran_loi_goi_codex: ADR-0055@([0-9a-f]{40})"),
                                ("tran_kich_thuoc_sensitive: ADR-0053@", "docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md", r"tran_kich_thuoc_sensitive: ADR-0053@([0-9a-f]{40})")):
            ds = [d for d in dong if d.startswith(tok)]
            tron = [d for d in dong if re.fullmatch(re_, d)]
            m = re.fullmatch(re_, ds[0]) if len(ds) == 1 else None
            oid = m[1] if m else None
            print("dong khai", tok, "so dong bat dau token:", len(ds), "| so dong khop tron:", len(tron), "| rc cat-file L:path / L^1:path:",
                  subprocess.run(["git", "-C", str(K), "cat-file", "-e", f"{oid}:{duong}"], capture_output=True).returncode,
                  subprocess.run(["git", "-C", str(K), "cat-file", "-e", f"{oid}^1:{duong}"], capture_output=True).returncode,
                  "| L tren first-parent:", oid in fp, "| commit:", g("log", "-1", "--format=%h %ad %s", "--date=short", oid)[1][:80])
        print("dong khai ADR-0052 (tran_loi_goi_codex: ADR-0052@):", sum(d.startswith("tran_loi_goi_codex: ADR-0052@") for d in dong),
              "| moi dong bat dau 'tran_loi_goi_codex:':", sum(d.startswith("tran_loi_goi_codex:") for d in dong),
              "| 'tran_kich_thuoc_sensitive:':", sum(d.startswith("tran_kich_thuoc_sensitive:") for d in dong))
        print("tran_dung_som: dong bat dau token:", sum(d.startswith("tran_dung_som: ADR-0069") for d in dong), "| dung chu:", sum(d == "tran_dung_som: ADR-0069" for d in dong),
              "| so dong:", [i + 1 for i, d in enumerate(dong) if d.startswith("tran_dung_som")])
        print("dieu_kien_merge: so dong:", sum(d.startswith("dieu_kien_merge:") for d in dong), "(ADR-0062 N1: khong dong khai van ap ADR-0060)")
        spec = importlib.util.spec_from_file_location("lp", K / "ops/lease_publish.py")
        lp = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True
        spec.loader.exec_module(lp)
        print("review_class:", lp._tinh_lop_tu_write_set(["ops/ci_provenance_test.py"]))
        p = subprocess.run([sys.executable, "-B", "ops/lease_publish.py", "ai-dang-giu", "ops/ci_provenance_test.py"], cwd=K, capture_output=True, text=True)
        print("ai-dang-giu rc", p.returncode, "|", [x for x in p.stdout.splitlines() if "NGƯỜI_GIỮ" in x], "| so dong HET_HAN:", p.stdout.count("HẾT_HẠN"))
    elif mode == "yaml":
        code = (K / "ops/ci_provenance.py").read_bytes()
        print("blob", hashlib.sha1(b"blob %d\0" % len(code) + code).hexdigest(), "| muc", len(SPEC), dict(Counter(e["no"] for e in SPEC)),
              "| ten duy nhat:", len({e["ten"] for e in SPEC}) == len(SPEC), "| moi muc dung 4 khoa:", all(set(e) == {"no", "ten", "neo", "thay"} for e in SPEC))
        ok = [(e["ten"], code.count(e["neo"].encode()), code.replace(e["neo"].encode(), e["thay"].encode()) == (R / "phan-chung" / (e["ten"] + ".py")).read_bytes()) for e in SPEC]
        print("neo 1 lan va replace == ban sao:", sum(c == 1 and b for _, c, b in ok), "/", len(SPEC), [x for x in ok if not (x[1] == 1 and x[2])])
        print("tep phan-chung == ten:", {p.stem for p in (R / "phan-chung").glob("*.py")} == {e["ten"] for e in SPEC}, len(list((R / "phan-chung").glob("*.py"))))
        print("safe_dump round-trip:", yaml.safe_dump(SPEC, default_style='"', allow_unicode=True, width=float("inf"), sort_keys=False) == KHOI)
        r1 = yaml.safe_load(re.search(r"^```yaml\n(.*?)^```", (R / "SPEC-R1.md").read_text(encoding="utf-8"), re.M | re.S)[1])
        print("13 muc r1 giu nguyen trong r2:", all(e in SPEC for e in r1), len(r1), "| muc moi:", [e["ten"] for e in SPEC if e not in r1])
        spec = importlib.util.spec_from_file_location("tl1", Path(os.environ["D"]) / "tai_lap_1761.py")   # khối tái lập dac_ta/1 (BIEN_THE)
        cwd = os.getcwd(); os.chdir(R)
        try:
            tl1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(tl1)
        finally:
            os.chdir(cwd)
        bt1 = {b[1]: b for b in tl1.BIEN_THE}
        print("9 muc v_ chep tu khoi tai lap dac_ta/1:", [(e["ten"], e["no"] == bt1[e["ten"]][0] and e["neo"] == bt1[e["ten"]][2] and e["thay"] == bt1[e["ten"]][3])
                                                         for e in SPEC if e["ten"] in bt1])
    elif mode == "n7":
        for n in ["__goc__"] + [e["ten"] for e in SPEC]:
            t.MA = GOC if n == "__goc__" else R / "phan-chung" / (n + ".py")
            print("N7", n, *ca_cu_28(), flush=True)
        t.MA = GOC
    elif mode == "goc":
        for ca in CAC_CA:
            t0 = time.time()
            print("GOC", ca, chay(ca), f"{time.time() - t0:.1f}s", flush=True)
        CHE_DO_E6["e6"] = "it"
        print("GOC c129 (E6 cach doc toi thieu)", chay("c129"))
        CHE_DO_E6["e6"] = "du"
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
        for no, ten, neo, thay, dich in BIEN_THE:
            t.MA = ban(ten, neo, thay)
            kq = [(ca, *chay_dich(ca)) for ca in dich]
            print("BIEN_THE", no, ten, [(c, rc, (v[0], v[1][:70]) if rc == 3 else v) for c, rc, v in kq], flush=True)
            print("    28 ca c93-c120:", ca_cu_28(), flush=True)
        t.MA = GOC
    elif mode == "n6":
        goc = subprocess.run(["git", "-C", str(K), "show", "origin/master:ops/ci_provenance_test.py"], capture_output=True, check=True, text=True).stdout
        dong = goc.split("\n")
        i_db = next(i for i, d in enumerate(dong) if d.startswith("DOT_BIEN = ("))
        j_db = next(j for j in range(i_db, len(dong)) if dong[j] == ")")
        i_vg = next(i for i, d in enumerate(dong) if d.startswith("VH_DAU_GIET = {"))
        j_vg = next(j for j in range(i_vg, len(dong)) if dong[j] == "}")
        print("dong ket thuc DOT_BIEN / VH_DAU_GIET:", j_db + 1, j_vg + 1, "| dong cuoi co dau phay:", dong[j_db - 1].rstrip().endswith(","), dong[j_vg - 1].rstrip().endswith(","))
        def head(them_cuoi, chen=True):
            d = list(dong)
            if chen:
                d[j_vg:j_vg] = ["    'VH_Y1_mau': ('c121.2', 'None'),"]
                d[j_db:j_db] = ['    ("VH_Y1_mau", "a", "b", "c121"),']
            return "\n".join(d) + them_cuoi
        hop_le = "\n@ca\ndef c121_wp1761_f1_mau():\n    pass\n\ndef n61_bang(a, b):\n    return a == b\n\nN61_E1 = (None, 'neutral')\n"
        for nhan, src in (("hop le: 1 ca @ca + helper + hang chen vao 2 literal", head(hop_le)),
                          ("def vh_tt them (vi du cua SPEC)", head(hop_le + "\ndef vh_tt(*a, **k):\n    return None\n")),
                          ("N89_WF_SINH[...] = (gan phan tu)", head(hop_le + "\nN89_WF_SINH['x'] = 1\n")),
                          ("globals()['vh_cli'] = ... (gan qua globals)", head(hop_le + "\nglobals()['vh_cli'] = lambda r: None\n")),
                          ("setattr(sys.modules[__name__], 'vh_tt', ...)", head(hop_le + "\nsetattr(sys.modules[__name__], 'vh_tt', lambda *a: None)\n")),
                          ("VH_SINH.append(...) (sua doi tuong cu)", head(hop_le + "\nVH_SINH.append({'run': 'x'})\n")),
                          ("import ... as vh_tt", head(hop_le + "\nfrom json import dumps as vh_tt\n")),
                          ("for vh_tt in ...", head(hop_le + "\nfor vh_tt in (1,):\n    pass\n"))):
            print("N6b", nhan, "->", n6b(goc, src))
    elif mode == "dbt":
        src = (K / "ops/ci_provenance_test.py").read_text(encoding="utf-8")
        dang = [f(e[k]) for e in SPEC for k in ("neo", "thay") for f in (str, repr)]
        print("DOT_BIEN_TEST", len(t.DOT_BIEN_TEST), "so lan moi neo trong tep:", dict(Counter(src.count(d[1]) for d in t.DOT_BIEN_TEST)),
              "| neo DOT_BIEN_TEST nam trong dang chu 22 hang:", sum(d[1] in x for d in t.DOT_BIEN_TEST for x in dang))
        print("DOT_BIEN_DK", len(t.DOT_BIEN_DK), "| TU_KIEM", len(t.TU_KIEM), "| DOT_BIEN", len(t.DOT_BIEN), "| VH_*", sum(d[0].startswith("VH_") for d in t.DOT_BIEN),
              "| VH_DAU_GIET", len(t.VH_DAU_GIET), "| CA", len(t.CA))
~~~

</details>

<details>
<summary>liet_ke.py</summary>

<!-- do: liet_ke.py -->
~~~python
"""Đo lại phép liệt kê E1–E6 của SPEC wp1761 r2 §6.1 trên master (cay-kho, origin/master 0f78413). Chỉ ĐỌC cay-kho. Chạy từ thư mục chứa VERDICT.md.
Chạy: python3 -B liet_ke.py <che_do>   (che_do: e1 · e2 · e3 · e4 · e5 · e6 · tat_ca)"""
import copy, hashlib, re, sys
from collections import Counter
from pathlib import Path

R = Path.cwd()   # chạy từ thư mục chứa VERDICT.md
sys.path.insert(0, str(R / "cay-kho/ops"))
import ci_provenance_test as t   # noqa: E402

LOI = ("failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale")


def bo3(kq):
    return (kq.get("trang_thai"), kq.get("ly_do"), kq.get("rc_suy_tu_conclusion", "VANG")) if type(kq) is dict else ("KQ", repr(kq))


def dong_cli(r):
    return re.findall(r"^BUOC_VAN_HANH:[^\n]*\n?", r.out, re.M)


def e1():
    print("LOI_JOB module:", tuple(t.nap().LOI_JOB), "== viet tay:", tuple(t.nap().LOI_JOB) == LOI)
    for kl in (None, "neutral", "khac_la") + LOI + ("skipped", "success"):
        r = t.vh(jk={"conclusion": kl})
        p = r.kq.get("payload")
        bam = p.get("sha256") if type(p) is dict else None
        print("E1", repr(kl), bo3(r.kq), "byte", len(r.byte or b""), "byte==VH_BYTE", r.byte == t.VH_BYTE,
              "sha_khop", type(bam) is str and type(r.byte) is bytes and bam == hashlib.sha256(r.byte).hexdigest())


E2 = [("passed", {}), ("failed", {"buoc_rest": {"conclusion": "failure"}}), ("skipped", {"buoc_rest": {"conclusion": "skipped"}}),
      ("nm job null", {"jk": {"conclusion": None}}), ("nm ngoai danh sach", {"buoc_yaml": [{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}]}),
      ("nm che do", {"nhom": [t.vh_nhom(dong=False)]}), ("nm song sinh", {"nhom": [t.vh_nhom(in_lai=[])]})]


def e2():
    for nhan, kw in E2:
        r = t.vh(**kw)
        ds = dong_cli(r)
        print("E2", nhan, bo3(r.kq), len(ds), ds, "LF:", all(d.endswith("\n") for d in ds))


E3 = ([("moc_gate", "ghep_buoc"), ("moc_gate", "do_dau_duong")] + [("_vh_nhat_quan", "ghep_buoc")] * 3
      + [("_vh_log", "ghep_buoc")] * 2 + [("_vh_log", "do_dau_duong")])


def boc_tat(nk):   # bọc KHÔNG lọc: mọi lời gọi, khung gọi trực tiếp, chụp sâu workflow
    def sua(m):
        for ten, vt in (("ghep_buoc", 2), ("do_dau_duong", 3)):
            goc = getattr(m, ten)
            def w(*a, _goc=goc, _ten=ten, _vt=vt, **k):
                nk.append((sys._getframe(1).f_code.co_name, _ten, copy.deepcopy(a[_vt]) if len(a) > _vt else None))
                return _goc(*a, **k)
            setattr(m, ten, w)
    return sua


def e3():
    for nhan, fx in (("mac_dinh vh()", lambda s: t.vh(sua=s)), ("giau n89_vh_giau", t.n89_vh_giau)):
        nk = []
        r = fx(boc_tat(nk))
        ds = [(a, b) for a, b, _ in nk]
        print("E3", nhan, r.kq["trang_thai"], len(ds), "== bang E3:", ds == E3)
        print("   ", ds)
        print("    so workflow khac nhau:", len({repr(sorted(map(repr, w.items()))) for _, _, w in nk}),
              "| moc_gate co env o buoc dich:", [("env" in w["jobs"]["canh"]["steps"][1]) for k, _, w in nk if k == "moc_gate"],
              "| song sinh co env:", sorted({("env" in w["jobs"]["canh"]["steps"][1]) for k, _, w in nk if k != "moc_gate"}))


E4 = [("khong_co_trong_BUOC_VAN_HANH", dict(buoc_yaml=[{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}])),
      ("buoc_khong_duy_nhat", dict(buoc_yaml=[{"run": t.VH_RUN, "env": dict(t.VH_ENV)}] * 2)),
      ("job_ma_tran_hoac_ten_bieu_thuc", dict(job_yaml={"strategy": {"matrix": {"label": ["x"]}}})),
      ("steps_rest_sai_dang", dict(jk={"steps": 1})),
      ("b_ten_buoc_lech", dict(buoc_yaml=t.vh_buoc(), buoc_sau=True, dao_so=True))]
# Ứng viên lý do bậc 1 khác (hướng săn): đi qua `_vh_nhat_quan` (dòng `return ra("not_measured", lech)`) với lý do khác b_ten_buoc_lech
E4_THEM = [("d_job_yaml_khong_duy_nhat?", dict(job_yaml={"uses": "o/r/.github/workflows/x.yml@v1"})),
           ("steps_rest_sai_dang (vế ghep_buoc)?", dict(bo_khoa_buoc=("number",))),
           ("a_so_buoc_rest_khac_so_buoc_yaml?", dict(buoc_yaml=t.vh_buoc() + [{"name": "khac", "run": "echo khac", "if": "false"}]))]


def jk_kl(kw, kl):
    return dict(kw) | {"jk": dict(kw.get("jk") or {}) | {"conclusion": kl}}


def e4():
    for ly_do, kw in E4 + E4_THEM:
        kq = {kl: bo3(t.vh(**jk_kl(kw, kl)).kq) for kl in ("success",) + LOI}
        print("E4", ly_do, "success:", kq["success"], "| failure:", kq["failure"], "| cancelled:", kq["cancelled"],
              "| 6 LOI_JOB cung bo ba:", len({kq[k] for k in LOI}) == 1)


E5 = [(0, None), (0, [("canh", 0)]), (1, None), (1, [("canh", 0)] * 2), (1, [("canh", 1), ("canh", 0)]), (0, [("canh", 1), ("canh", 0)])]


def e5():
    for k, L in E5:
        sua, so = t.vh_boc(gia_ghep=({"trang_thai": "not_measured", "ly_do": "tiem", "so_buoc": 0}, L), ghep_thu=k)
        r = t.vh(sua=sua)
        print("E5 loi ghep", k, L, bo3(r.kq), "byte", len(r.byte or b""))
    tra = []
    def sua(m):
        goc = m.ghep_buoc
        def w(*a):
            kq = goc(*a)
            if sys._getframe(1).f_code.co_name == "_vh_log":
                tra.append(kq[1])
            return kq
        m.ghep_buoc = w
    t.vh(sua=sua)
    print("E5 ket qua ghep THAT cua hai loi ghep trong _vh_log (fixture mac dinh):", tra)


# E6: truy vết dòng `return` của `do_buoc_van_hanh` và nhánh `else` của `thu` (khối dựng bằng `khoi_van_hanh` khi bộ không khớp)
def truy(ham):
    hit = Counter()
    ten_ma = str(t.MA)
    def tr(frame, ev, arg):
        co = frame.f_code
        if co.co_filename != ten_ma:
            return None
        if co.co_name == "do_buoc_van_hanh":
            def loc(f, e, a):
                if e == "return":
                    hit[("dbvh", f.f_lineno, a[0].get("trang_thai") if type(a) is tuple and a and type(a[0]) is dict else None,
                         a[0].get("ly_do") if type(a) is tuple and a and type(a[0]) is dict else None)] += 1
                return loc
            return loc
        if co.co_name == "khoi_van_hanh" and ev == "call" and frame.f_back and frame.f_back.f_code.co_name == "thu":
            hit[("thu_else", frame.f_back.f_lineno)] += 1
        return None
    sys.settrace(tr)
    try:
        rc, m = ham()
    finally:
        sys.settrace(None)
    return rc, hit


def e6():
    tam = ("c93", "c94", "c100", "c103", "c106", "c114", "c119", "c120")
    theo_ca = {}
    for c in t.CA:
        so = c.split("_")[0]
        if not (so.startswith("c") and so[1:].isdigit() and 93 <= int(so[1:]) <= 120):
            continue
        rc, hit = truy(lambda c=c: t.chay_ca(c))
        theo_ca[so] = (rc, hit)
    nhanh = lambda hs: {(k[0], k[1]) for k in hs}
    e6 = set().union(*(nhanh(theo_ca[c][1]) for c in tam))
    tat = set().union(*(nhanh(h) for _, h in theo_ca.values()))
    print("E6 rc 28 ca:", dict(Counter(rc for rc, _ in theo_ca.values())))
    print("E6 nhanh (dong return) ma 8 ca di qua:", sorted(e6))
    print("E6 nhanh c93-c120 di qua NGOAI 8 ca:", sorted(tat - e6))
    ret = sorted({n for n, d in enumerate(t.MA.read_text(encoding="utf-8").splitlines(), 1) if re.match(r"\s+return ra\(", d)})
    print("E6 dong `return ra(` cua san pham:", ret, "| khong ca nao (c93-c120) di qua:", sorted(set(ret) - {k[1] for k in tat if k[0] == "dbvh"}))
    for c in tam:
        print("   ", c, sorted({(k[1], k[2], k[3]) for k in theo_ca[c][1] if k[0] == "dbvh"}), [k for k in theo_ca[c][1] if k[0] == "thu_else"])
    for c in sorted(set(theo_ca) - set(tam), key=lambda x: int(x[1:])):
        th = sorted({(k[1], k[2], k[3]) for k in theo_ca[c][1] if k[0] == "dbvh"} | {k for k in theo_ca[c][1] if k[0] == "thu_else"}, key=repr)
        if th:
            print("   ngoai", c, th)


if __name__ == "__main__":
    for m in (["e1", "e2", "e3", "e4", "e5", "e6"] if sys.argv[1] == "tat_ca" else sys.argv[1:]):
        print(f"===== {m}", flush=True)
        globals()[m]()
        sys.stdout.flush()
~~~

</details>

<details>
<summary>q6.py</summary>

<!-- do: q6.py -->
~~~python
"""Kiểm sáu mục sổ xet_lai_cach_lam của #1761 theo ADR-0069 Q6 vế 1–5 (đọc JSON comment đã tải, không mạng)."""
import json, re, sys, yaml
from urllib.parse import urlparse
cs = json.load(open(sys.argv[1], encoding="utf-8"))
LUC_TRUOC = sys.argv[2]            # luc của bản ghi lượt được neo (dac_ta-1)
KHOA = {"schema", "loai", "packet", "revision", "sha", "spec_sha256", "can_cu", "phep_do", "kiem_e", "nguoi_quyet", "hoan_tac", "luc"}
VAI = {"uy_quyen", "review", "audit", "kiem_merge", "luat", "bi_bac", "log"}
LUC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
bac = [c for c in cs if c["body"].split("\n", 1)[0].startswith("bac:")]
print("dong bac: trong #1761:", len(bac))
for c in cs:
    b = c["body"]
    if not (b.startswith("```yaml\n") or b.startswith("schema:")):
        continue
    rao = re.findall(r"^```yaml\n(.*?)\n```$", b, re.S | re.M)
    assert len(rao) == 1, ("so khoi rao yaml", len(rao))
    van = rao[0]
    print("   phan ngoai rao:", repr(b.split("```", 2)[-1][:60]) if b.startswith("```") else "-")
    node = yaml.compose(van)
    def nut(k):
        return next((v for kk, v in node.value if kk.value == k), None)
    d = yaml.safe_load(van)
    loi = []
    if set(d) != KHOA: loi.append(("khoa", sorted(set(d) ^ KHOA)))
    if d.get("schema") != "uy_quyen_quyet_dinh.v1" or d.get("loai") != "xet_lai_cach_lam" or d.get("packet") != "wp1761": loi.append("schema/loai/packet")
    if type(d.get("revision")) is not int: loi.append("revision")
    for k, n in (("sha", 40), ("spec_sha256", 64)):
        v = d.get(k)
        if v is not None and not (type(v) is str and re.fullmatch(f"[0-9a-f]{{{n}}}", v) and nut(k).style == '"'): loi.append(k)
    cc = d.get("can_cu")
    if not (type(cc) is list and cc and all(type(x) is dict and set(x) == {"vai", "url"} and x["vai"] in VAI and type(x["url"]) is str
            and urlparse(x["url"]).scheme in ("http", "https") and urlparse(x["url"]).netloc and not re.search(r"\s", x["url"]) for x in cc)
            and any(x["vai"] == "review" for x in cc)): loi.append("can_cu")
    pd = d.get("phep_do")
    if not (type(pd) is list and pd and all(type(x) is dict and set(x) == {"lenh", "rc", "ket_qua"} and type(x["lenh"]) is str
            and type(x["rc"]) is int and type(x["ket_qua"]) is str for x in pd)): loi.append("phep_do")
    ke = d.get("kiem_e")
    if not (type(ke) is dict and set(ke) == {"E1", "E2", "E3", "E4", "E5"} and all(v == "khong" for v in ke.values())): loi.append(("kiem_e", ke))
    ng = d.get("nguoi_quyet")
    if not (type(ng) is dict and set(ng) == {"provider", "model_family", "session_id"} and all(type(v) is str and v.strip() for v in ng.values())): loi.append("nguoi_quyet")
    if not (type(d.get("hoan_tac")) is str and d["hoan_tac"].strip()): loi.append("hoan_tac")
    if not (type(d.get("luc")) is str and LUC.fullmatch(d["luc"])): loi.append("luc")
    kq = [re.fullmatch(r"lop=([a-z0-9-]+) loai=([a-z_]+) luot=([0-9]+)", x.get("ket_qua", "")) for x in pd or []]
    cap = {(k[2], k[3]) for k in kq if k}
    if not all(kq) or cap != {("dac_ta", "1")}: loi.append(("ket_qua", [x.get("ket_qua") for x in pd]))
    t = (c["created_at"] >= LUC_TRUOC, c["updated_at"] == c["created_at"])
    if not all(t): loi.append(("thoi_diem", t))
    print(c["id"], c["created_at"], "lop:", sorted(k[1] for k in kq if k), "sha:", d.get("sha"), "spec_sha256:", (d.get("spec_sha256") or "")[:12],
          "revision:", d.get("revision"), "| HOP_LE" if not loi else f"| LOI {loi}")
~~~

</details>
