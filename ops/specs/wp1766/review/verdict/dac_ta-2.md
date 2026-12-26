verdict: changes_requested
reviewed: SPEC.md sha256 5e1f5e2ea684357951fd1a4fed6b6e8e508a1944397a3f335cda7d660b504408 · base 0f784131b83d3d4e15b47ffed9690677773d1beb
windows: not_required — M3 bước 3, cho PR đặc tả #1768 tại head `314ebce4` (ba tệp `added`, +2000/−0: `ops/specs/wp1766.md`, `ops/specs/wp1766/review/verdict/dac_ta-1.md`, `ops/specs/wp1766/review/verdict_lop/dac_ta-1.json`). Xét theo thứ tự: bước 1 không khớp (làn lưu trữ M8 chỉ gồm `ops/reviews/**`, `ops/land/**`, không gồm `ops/specs/**`); bước 2 không khớp (không đường dẫn nào trong danh sách; quy tắc token chỉ xét `*.py`, `*.ps1`, `*.sh`, `*.yml`, mà diff chỉ có hai `*.md` và một `*.json`; SPEC.md có 0 dòng chứa `windows`, tức không khai `windows: required`); bước 3 khớp (hai tệp `*.md`; tệp `*.json` nằm trong `ops/specs/**` và không phải `*.py`, `*.ps1`, `*.sh`, `*.cmd`, `*.bat`). Diff mã về sau chỉ gồm `ops/ci_provenance_test.py` (`*.py`, ngoài bước 3): reviewer mã chốt ở bước 2 nếu một dòng thêm chứa token của M3 (`subprocess`, `encoding=`, `pathlib`, …), không thì ở bước 4.

# wp1766 r2 · review đặc tả dac_ta/2 · sensitive

Phạm vi lượt này theo PROMPT §0 và SPEC §0, §6.0: tiêu chí nghiệm thu là 40 phản chứng của danh sách đóng cùng N1–N7. Biến thể
cùng cơ chế với nợ mà nằm NGOÀI 40 phản chứng là P3, không chặn. Chỉ xếp P0/P1/P2 cho: đặc tả không thi công được; nghiệm thu
không đạt được hay đạt giả; một trong 40 phản chứng sống hay chết sai lý do; lời khai số sai; ca mới làm yếu hay đổi nghĩa ca cũ.

**Phần đạt** (đo lại, không nhận lời khai):

- Danh tính: SPEC.md là blob `ops/specs/wp1766.md` ở `314ebce4` (PR #1768 draft, head đúng SHA ấy). `SPEC-R1.md` là blob ở `cfa91494`, và `SPEC-r1-r2.diff` bằng đúng diff hai blob.
- Lời khai có số: blob hai tệp, ba dòng khai (OID qua đủ ba phép đo), `review_class`, khối YAML 40 mục (`neo` một lần, `replace` bằng byte bản `phan-chung/` 40/40, round-trip `safe_dump`, 22 + 10 + 8 nguyên văn), bảng K 27/27, G 40/40, H, E3, E4 (câu đã sửa), E5, nền N7 40/40 hàng, §0, §1, §10. Chỉ một lời khai lệch: "0/431 tên cấp đầu" ở N6 (xem F6).
- Mô phỏng chín ca theo CHỮ r2 (§6.1, §6.3 không đổi so với r1 ngoài câu 511 và E4): 9/9 xanh trên master. Cả 40/40 phản chứng chết rc 3 ở đúng ca của nợ mình, thẻ `c12N.k`, giá trị khớp regex `--vh-dau-giet`. Hai giá trị F3 khác nhau (N2).
- N6(c): mười bốn dạng H7 và bốn dạng R1–R4 (cộng R5) đều đỏ, và tên đích luôn nằm trong tập tên đỏ, ở cả bốn cách đọc đo được. F7 đã vá thật.
- Hai câu sửa của r2 đứng: E4 (K9–K11 cũng trả trước dòng 508) và câu "511 sau lời ghép thứ hai" (`ghep_buoc` không đọc `phan`).

**Phần không đạt.**

1. **N6(c) theo chữ r2 vẫn không đạt được trên head hợp lệ** (WP1766-DT1-F6, P2, VÁ SINH LỖI MỚI). Có ba cơ chế, đều do luật mới của r2 tạo ra hay giữ lại:
   - (a) Đặc tả buộc nạp mỗi bên trong một tiến trình, nhưng "phép so có kiểu" là phép `==` trong cùng tiến trình. Chở nó bằng repr có kiểu thì tiền điều kiện (master, master) đỏ 34/442 mục. Trong số ấy có chính `XOA` ở cấp đầu, vì luật "tên gán" chỉ áp khi `XOA` nằm trong giá trị khác.
   - (b) Dù đã bỏ địa chỉ `0x…`, mọi head hợp lệ vẫn đỏ trên Python ≥ 3.13. Từ 3.13, `vars()` của lớp `TinHieuDG` có `__firstlineno__`. Lớp này ở dòng 4406, sau literal `DOT_BIEN`, nên chèn 40 mục vào `DOT_BIEN` dời nó tới 4446. Python 3.12 (bản CI ghim) cho head ấy xanh.
   - (c) `vars()` của mô-đun gồm cả bộ đệm. Một hằng regex cấp đầu hợp lệ làm `re._cache` đổi, nên head đỏ ngay cả khi đã bỏ địa chỉ và bỏ `__firstlineno__`.
   - Phép đo khả thi của đặc tả chỉ chạy trên (master, master), nên không thấy được (b) và (c). Con số 431 trong lời khai ấy là 404 tên cộng 27 mô-đun, không phải 431 tên.
2. **Hai finding P3 mới:**
   - WP1766-DT2-F1: hai dạng sửa tên cũ qua đối tượng mô-đun lồng trong giá trị khác lọt (b)+(c). Luật r2 so các đối tượng ấy chỉ bằng tên.
   - WP1766-DT2-F2: §10 bỏ Q4 mục 4 của ADR-0069. Tỷ lệ hội tụ của chuyển tiếp `dac_ta/1 → dac_ta/2` là 0/6. Theo đúng lộ trình của r2, chuyển tiếp kế tiếp tối đa đạt 2/7, tức dừng cứng và tách ở `dac_ta/3`, kể cả khi lượt ấy approve.
3. **WP1766-DT1-F1…F5 CHƯA VÁ, hạ về P3.** Chúng được xử lý bằng việc hạ phạm vi, không bằng bản vá. 17 biến thể lỗi của lượt 1 vẫn lọt theo chữ r2: 15 bản xanh trên cả chín ca mô phỏng và 28/28 ca cũ; hai bản hình c119/c120 xanh ở c129, và chỉ chết ở c127/c128 của bản mô phỏng nhờ giá trị canh mà chữ không đòi.

**Kết luận.** Có 8 finding mở thuộc 7 lớp. Số finding mở P0/P1/P2/P3 là **0/0/1/7**, nên theo ADR-0060 M1 lượt này là `changes_requested`.
Phương án sửa N6(c) mà reviewer đề xuất đã được đo (cách đọc V4 ở H14) và đạt cả ba vế:

- tiền điều kiện (master, master) 0/442;
- năm head hợp lệ (HL0–HL4) xanh;
- 14 H7, R1–R5 và S1, S2 đều đỏ đúng tên đích.

Không đề xuất nào thêm phản chứng bắt buộc.

**Hệ quả ADR-0069** (chi tiết ở cuối BẢNG LỚP):

- sáu lớp kế thừa lên lần 4, mỗi lớp cần một mục sổ `xet_lai_cach_lam` mới neo `(dac_ta, 2)`; lần xuất hiện kế tiếp của bất kỳ lớp nào trong sáu lớp ấy là lần 5, tức dừng cứng và tách;
- `hinh-dang-ke-thua-dien-giai-q3` 1 → 2, chưa cần sổ;
- r2 là revision đặc tả thứ hai đã qua review; r3 là revision cuối theo trần 3 của Q2;
- tỷ lệ hội tụ 0/6, nên chuyển tiếp `dac_ta` kế tiếp dưới 50% là dừng cứng (Q4 mục 4, xem DT2-F2).

**Giới hạn và độc lập.** Reviewer là Claude (Opus 5.5) chạy trong Claude Code. Tác giả các commit `cfa91494`, `dce708d6`, `314ebce4` ghi "Claude", tức cùng họ model, nên lượt này không phải `cross_approved`. SPEC §0, §1 dẫn phiên `session_015GtxrZCgKfxHYynpDrR8E2`, và siêu dữ liệu phiên của lượt review này mang cùng ID ấy. Ngữ cảnh lượt này bắt đầu từ PROMPT.md và không chứa phần soạn đặc tả, nhưng ID phiên không chứng minh được độc lập (INV-06).

Về sandbox:

- Reviewer chỉ đọc `cay-kho/`; Python chạy với `-B`, `TMPDIR` và mọi bản sao, head dựng thử, biến thể nằm trong thư mục tạm ngoài clone. `git status --porcelain --ignored` trong `cay-kho/` cho 0 dòng trước và sau mọi phép đo. Không fetch, không đổi cấu hình git.
- GitHub chỉ đọc bằng `gh api` REST GET (PR #1768, Issue #1766 và bảy comment của nó). Không push, không comment, không ghi gì lên GitHub.
- PROMPT liệt kê `SPEC-WP1761-R3.md` và `VERDICT-WP1761-DAC-TA-2.md` trong thư mục làm việc, nhưng hai tệp ấy KHÔNG có ở đó. Reviewer lấy chúng từ `cay-kho` (`310037d:ops/specs/wp1761.md`, sha256 `98072f3f…751c`, khớp Issue #1766; `344b0bb:ops/specs/wp1761/review/verdict/dac_ta-2.md`) vào thư mục tạm. `VERDICT-WP1761-DAC-TA-3.md` có sẵn và bằng byte `344b0bb:…/dac_ta-3.md`.
- Môi trường đo: Linux, Python 3.13.18 (thêm `/usr/bin/python3.12` 3.12.3 cho H4), PyYAML 6.0.3 có LibYAML, Ruff 0.15.15.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt trước: `ops/specs/wp1766/review/verdict_lop/dac_ta-1.json` ở `origin/ops/wp1766-spec-r1` (bằng byte khối json của VERDICT-DAC-TA-1.md). Đánh giá theo phạm vi đã thu hẹp. F1–F5 là các trục NGOÀI 40 phản chứng: r2 xử lý chúng bằng việc HẠ PHẠM VI (§6.0; §0 hàng F1–F5 ghi "Thiết kế ca giữ nguyên"), không bằng bản vá. Theo §8.3 của protocol, "cắt acceptance hoặc chuyển biểu hiện ra ngoài scope không được tính là vá". Vì vậy nhãn là CHƯA VÁ. Hạng hạ về P3, không chặn, vì biến thể vẫn lọt.

"Xanh trên chín ca" là chạy CẢ c121–c129, mô phỏng theo chữ r2, bằng `do_1766.py bien_the --ca-ca` của lượt 1. Mỗi biến thể còn có phép đối chứng gốc/biến thể trên fixture của chính trục, để chứng minh nó không tương đương bản gốc.

| finding lượt 1 | nhãn | phép đo (tự chạy) | output (cắt gọn) |
|---|---|---|---|
| WP1766-DT1-F1 (`conclusion-khong-chung-minh-rc`, P2) | **CHƯA VÁ** → P3 | `$S bien_the --ca-ca` (7 biến thể của lớp); đọc `ops/ci_provenance.py` 254–290, 464–468 | `r_drop_rc_509_teardown`, `r_drop_rc_499_job_loi`, `r_drop_rc_511_neutral`, `r_drop_rc_wd_lech`, `r_guess_job_loi`: mỗi bản `chin ca xanh: 9/9`, `28 ca: ({0: 28}, [])`; đối chứng ví dụ `(True, ('not_measured', 'buoc_chua_xong')) / (False, …)`, `('failed', 'job_khong_success', None) / ('failed', 'job_khong_success', 0)`. `r_drop_rc_491_job_loi`: `c129` 0, `c127` 3, `28 ca: ({0: 27, 4: 1}, [('c119', 4, "…KeyError: 'rc_suy_tu_conclusion'")])`; `r_drop_rc_511_co_payload`: `c129` 0, `c128` 3, `({0: 27, 4: 1}, [('c120', 4, "…KeyError: 'rc_suy_tu_conclusion'")])`. Hai bản này chỉ chết ở `c127`/`c128` của bản mô phỏng, vì nó đọc khoá bằng giá trị canh `VANG`; chữ c127/c128 không đòi phân biệt thiếu khoá với `None` (như lượt 1 H5). Vế lời khai đã vá thật: câu 511 nay đúng, vì `ghep_buoc` đọc `b["gio"]`, không đọc `phan` (chỉ `do_dau_duong` dòng 381 đọc), nên lời ghép thứ hai không hỏng được nếu không tiêm. |
| WP1766-DT1-F2 (`thu-tu-uu-tien-d9-thieu-doi-chung`, P2) | **CHƯA VÁ** → P3 | `$S bang` (dòng `E4`); `$S bien_the --ca-ca r_tier2_*` | Vế lời khai đã vá thật: E4 r2 nói K9–K11 cũng trả trước 508, đo `E4 ngoai (bac 2) K9 499 [('failure', ('not_measured', 'buoc_chua_xong', None)), ('cancelled', …)]`, tương tự K10, K11. Vế trục chưa vá: c127 vẫn chỉ K1–K8; `r_tier2_501_cancelled`, `r_tier2_503_cancelled`, `r_tier2_499_cancelled` đều `9/9` xanh, `({0: 28}, [])`, đối chứng `('skipped', None, None) / ('failed', 'job_khong_success', None)`. |
| WP1766-DT1-F3 (`song-sinh-khong-kiem-ngu-canh`, P2) | **CHƯA VÁ** → P3 | `$S bien_the --ca-ca` (3 biến thể) | `r_extra_join_env_job_loi` `9/9`, `(8, (), ['str'], …) / (9, (), ['str'], …)`; `r_extra_do_twin_nm` `9/9`, `(8, …) / (9, …)`; `r_on_key_job_loi` `9/9`, `['bool', 'str'] / ['bool', 'int', 'str']`; cả ba `({0: 28}, [])`. |
| WP1766-DT1-F4 (`phep-kiem-buoc-thieu-quan-sat-dau-ra`, P2) | **CHƯA VÁ** → P3 | `$S bien_the --ca-ca` (2 biến thể) | `r_dup_ly_do_bo` `9/9`, `(1, ('passed', None), 'wd_khac_attempt', 'passed') / (2, …)`; `r_dup_run_khong_passed` `9/9`, `(1, …, None, 'failed') / (2, …)`; cả hai `({0: 28}, [])`. |
| WP1766-DT1-F5 (`bien-payload-khong-neo`, P2) | **CHƯA VÁ** → P3 | `$S bien_the --ca-ca` (2 biến thể + một bản đối chứng) | `r_bam_509_nhom_con` `9/9`, `(145, 'bf154e83b89ba', True, …) / (145, 'e3b0c44298fc1', False, …)`; `r_int_517_rong` `9/9`, `(0, 'e3b0c44298fc1', True, …) / (0, '1', False, …)`; cả hai `({0: 28}, [])`. `r_bam_511_co_payload` cũng `9/9`, nhưng KHÔNG PHẢI LỖI: 511 có payload chỉ có khi tiêm, nên tương đương bản gốc trên mọi đầu vào thật (lượt 1 H10). |
| WP1766-DT1-F6 (`chi-them-khong-chan-gan-lai-ten-cu`, P2) | **VÁ SINH LỖI MỚI** → P2 | `$D/n6_r2.py` (N6(c) theo chữ r2, mỗi bên một tiến trình, bốn cách đọc V1–V4); `N6_PY=/usr/bin/python3.12 … mot HL1` | Chín tên đỏ giả của lượt 1 hết đỏ khi bỏ địa chỉ (`V2: so ten+mod doi 0/442`). Nhưng theo chữ (V1) tiền điều kiện vẫn đỏ `34/442`, trong đó có `XOA -> [2]: <object object at 0x7fd86a780cf0> != <object object at 0x7ff0c5380cf0>`. Luật mới của r2 sinh đỏ giả mới trên head hợp lệ, mà tiền điều kiện (master, master) không thấy: `HL1 … V2: 1 doi ['TinHieuDG']`, `chan V2 TinHieuDG -> [1]/__firstlineno__[2]: 4406 != 4446` (Python 3.13.18); `PY 3.12.3 … HL1 … V2: 0 doi []`; `HL2 … V3: 1 doi ['mod:re']` (`re._cache` 57 → 58). |
| WP1766-DT1-F7 (`chi-them-khong-chan-gan-lai-ten-cu`, P3) | **ĐÃ VÁ THẬT** | `$D/n6_r2.py` (R1–R4 dựng trên head hợp lệ HL1) | Ở mọi cách đọc, tên đích nằm trong tập đỏ. Theo V3 (bỏ cả đỏ giả) tập đỏ chính là tên đích: `R1 … V3: 1 doi ['RestGia']`, `R2 … ['g1']`, `R3 … ['vh_rut']`, `R4 … ['mod:yaml']`; (b) `[]` cả bốn. R5 `['day:CA']`. Lớp vẫn mở vì F6 và DT2-F1. |

Tín hiệu hội tụ (§12, ADR-0069 Q4 mục 4), chuyển tiếp `dac_ta/1 → dac_ta/2`:

- U là sáu lớp còn mở sau `dac_ta/1`. F là tập con của U được xác minh ĐÃ VÁ THẬT, và lượt này F = ∅. Riêng `chi-them…` có F7 đã vá thật nhưng F6 chưa, nên lớp chưa đóng.
- Tỷ lệ là **0/6 = 0%**. Đây là chuyển tiếp `dac_ta` đầu tiên của wp1766. Chuỗi lượt tính theo packet; Q3 chỉ mang số đếm lớp sang packet kế nhiệm.
- Lớp mới hay tái mở ở lượt này, không thuộc U: `hinh-dang-ke-thua-dien-giai-q3` (DT2-F2).

## BẢNG LỚP

Cột đếm ghi số lần xuất hiện VÀO lượt `dac_ta/2` (số "Sau `dac_ta/1`" ở §10, đo lại ở H13), rồi số SAU lượt này theo ADR-0069 Q3/Q4. Lượt này là `changes_requested`, nên mỗi lớp có finding (kể cả P3) xuất hiện thêm một lần (Q4 mục 1).

| slug lớp (đếm vào → sau lượt) | finding/biểu hiện | hạng | phép kiểm |
|---|---|---|---|
| `chi-them-khong-chan-gan-lai-ten-cu` (3 → 4, cần sổ) | **WP1766-DT1-F6** (mang sang, VÁ SINH LỖI MỚI). N6(c) theo chữ r2 đỏ trên head hợp lệ: (a) chở "phép so có kiểu" qua hai tiến trình không được chữ định nghĩa, cài theo repr thì (master, master) đỏ 34/442, có `XOA` cấp đầu; (b) `__firstlineno__` của `TinHieuDG` 4406 → 4446 trên Python ≥ 3.13; (c) `re._cache` trong `vars()` mô-đun đổi khi head thêm hằng regex cấp đầu; (d) lời khai "0/431 tên cấp đầu" lệch (412/404 tên; 431 = 404 + 27). **WP1766-DT2-F1** (mới): S1 `moi_tam.__wrapped__.__defaults__`, S2 `__code__` của lambda trong `_PHAN_LOAI_C74` lọt (b)+(c), vì đối tượng mô-đun lồng chỉ so bằng tên. WP1766-DT1-F7 ĐÃ VÁ THẬT. Đã quét: 14 dạng H7, R1–R5, năm head hợp lệ (tối thiểu, đầy đủ, + regex, + gọi fixture, + `namedtuple`), hai trình thông dịch, mọi tên cấp đầu và 33 mô-đun import; sáu lớp còn lại của mô-đun (`TinHieuChotCa`, `RestGia`, `_StderrHong`, `_PEcon`, `_OSErrorCon`, `_KhacCoErrno`) đứng TRƯỚC dòng 2735 nên không dời; `VH_KQ` là `namedtuple`, không có `__firstlineno__`. | **P2** (F6), P3 (DT2-F1) | `n6_r2.py`: tiền điều kiện V1–V4, HL0–HL4 xanh, mọi dạng đỏ đúng tên đích. V4 (đề xuất) đạt cả ba. |
| `hinh-dang-ke-thua-dien-giai-q3` (1 → 2) | **WP1766-DT2-F2** (mới). §10 không tính Q4 mục 4; lộ trình "giữ nợ P3 F1–F5, hỏi lời miễn" của §6.0, §8 E2 đụng dừng cứng hội tụ ở `dac_ta/3`. Số đếm §10 (ba cột) khớp bản ghi và Q3. | P3 | `lop_r2.py`: §10 KHOP, hội tụ 0/6, U kế tiếp 7 lớp. |
| `conclusion-khong-chung-minh-rc` (3 → 4, cần sổ) | **WP1766-DT1-F1** (mang sang, CHƯA VÁ): bảy biến thể F8/F9 của lượt 1 vẫn lọt; ngoài 40 phản chứng. | P3 | 7 bản `r_drop_rc_*`, `r_guess_job_loi`: đỏ ở `c129.k`/`c128.k` khi vá. |
| `thu-tu-uu-tien-d9-thieu-doi-chung` (3 → 4, cần sổ) | **WP1766-DT1-F2** (mang sang, CHƯA VÁ): ba `r_tier2_*` lọt; vế lời khai E4 đã vá. | P3 | `r_tier2_*` đỏ ở `c127.1` khi vá. |
| `song-sinh-khong-kiem-ngu-canh` (3 → 4, cần sổ) | **WP1766-DT1-F3** (mang sang, CHƯA VÁ): ba biến thể F5/F6 lọt. | P3 | ba biến thể đỏ ở `c125.1`/`c126.k` khi vá. |
| `phep-kiem-buoc-thieu-quan-sat-dau-ra` (3 → 4, cần sổ) | **WP1766-DT1-F4** (mang sang, CHƯA VÁ): hai `r_dup_*` lọt. | P3 | `r_dup_*` đỏ ở `c124.1` khi vá. |
| `bien-payload-khong-neo` (3 → 4, cần sổ) | **WP1766-DT1-F5** (mang sang, CHƯA VÁ): `r_bam_509_nhom_con`, `r_int_517_rong` lọt. | P3 | hai biến thể đỏ ở `c121.1`/`c122.1` khi vá. |
| `dot-bien-bi-chot-khac-che` (2 → 2) | Không có finding. Đã quét: 40/40 phản chứng chết với thẻ `c12N.k`, giá trị khớp regex `--vh-dau-giet` trong cửa sổ 200 ký tự; N2 hai giá trị F3 khác nhau; hai băm sai chung 16 ký tự đầu đặt ở dòng 509 cho bốn chữ ký khác nhau ở `c121.1`/`c122.1` (H11). | — | `phan_chung`, `phu_1766.py f3_509` |
| `nghiem-thu-vuot-danh-sach-dong` (1 → 1) | Không có finding. Đã quét: mọi đề xuất ở FINDING chỉ sửa YÊU CẦU phép đo N6(c) và §10; không đề xuất nào thêm phản chứng hay đột biến bắt buộc; N6(a) vẫn đỏ khi có ca hay đột biến ngoài 9 + 40. | — | N6(a) |

**Hệ quả ADR-0069.**

- **Q4 mục 2–3.** Sáu lớp lên lần 4: `chi-them-khong-chan-gan-lai-ten-cu`, `conclusion-khong-chung-minh-rc`, `thu-tu-uu-tien-d9-thieu-doi-chung`, `song-sinh-khong-kiem-ngu-canh`, `phep-kiem-buoc-thieu-quan-sat-dau-ra`, `bien-payload-khong-neo`. Mỗi lớp cần một mục sổ `xet_lai_cach_lam` MỚI neo `(dac_ta, 2)` theo Q6:
  - `ket_qua` dạng `lop=<slug> loai=dac_ta luot=2`;
  - `created_at` không sớm hơn `luc` của bản ghi dưới đây, và sớm hơn hẳn bản ghi kế tiếp.

  Lần xuất hiện kế tiếp của bất kỳ lớp nào trong sáu lớp ấy là lần 5, tức dừng cứng và tách (Q3 mục 2). `hinh-dang-ke-thua-dien-giai-q3` lên 2, chưa cần sổ.
- **Q4 mục 4.** Chuyển tiếp `dac_ta/1 → dac_ta/2` là 0/6. Chuyển tiếp `dac_ta/2 → dac_ta/3` có U gồm bảy lớp; dưới 50% (tức F ≤ 3) là dừng cứng. Phân tích ở DT2-F2.
- **Q2.** r2 là revision đặc tả thứ hai đã qua review. Trần là 3, nên r3 là revision cuối. Cần thêm nữa thì đi Q3: thu hẹp, bỏ ít nhất một `muc_tieu`, hoặc tách.
- **Gốc chung, cho mục sổ xét lại cách làm.** Lớp `chi-them…` đã qua ba cách viết N6: danh sách cấm, rồi danh sách cho phép theo AST, rồi so không gian tên. Lần nào cũng hỏng ở cùng một chỗ: phép so chưa từng được đo trên một head HỢP LỆ thật. r2 thêm đo (master, master), nhưng phép ấy không thấy được đỏ giả phụ thuộc head, chẳng hạn dời dòng hay bộ đệm đổi. Đề xuất ở F6 vì vậy đòi đo khả thi trên head hợp lệ có đủ 40 mục chèn, và chỉ ra một cách cài đã đo xanh (V4). Năm lớp còn lại không có biểu hiện mới; chúng mở chỉ vì nợ P3 mang sang.

## BẢNG SĂN

Lệnh chạy từ thư mục làm việc (chứa VERDICT.md). `$D` là thư mục chứa script trích ở mục Tái lập; `$S` = `$D/do_1766.py` (script của verdict lượt 1, chạy trong thư mục gương `$M` có hai tệp wp1761 bị thiếu). Tên `r_*` là biến thể săn của lượt 1, `S1`, `S2` là dạng săn N6 của lượt này; mọi bản đều nằm NGOÀI danh sách đóng.

| # · giả thuyết | lệnh | output thật (cắt gọn) | kết luận |
|---|---|---|---|
| H1 · Bước M3 nào khớp PR #1768 tại head mới? | `gh api repos/…/pulls/1768`, `…/pulls/1768/files`; `grep -ci windows SPEC.md` | `{"draft":true,"head":"314ebce4…","base":"0f784131…","state":"open"}`; ba tệp `added`: `ops/specs/wp1766.md` +478, `…/verdict/dac_ta-1.md` +1419, `…/verdict_lop/dac_ta-1.json` +103; `0` | KHÔNG PHẢI LỖI. `not_required` ở bước 3 (dòng đầu). |
| H2 · Theo chữ r2, chín ca có xanh trên master và giết đúng 40 phản chứng không? | `$S goc`; `$S phan_chung` (trong `$M`) | `GOC c121 (0, None) 4.4s` … `GOC c124 (0, None) 8.8s` … `GOC c129 (0, None) 8.5s` (9/9). 40 dòng `PHAN_CHUNG … 3 ('c12N.k', …) \| dung the ca no: True`, phân bố `F1 c121 ×6, F2 c122 ×5, F3 c123 ×2, F4 c124 ×10, F5 c125 ×5, F6 c126 ×1, F7 c127 ×2, F8 c128 ×2, F9 c129 ×7`; ví dụ `v_join_env_genexpr c125 3 ('c125.1', "(('mac_dinh', 9, (('<genexpr>', 'ghep_buoc'),), …"`, `h3_drop_rc_680_job_khong_xac_dinh c129 3 ('c129.1', "('K25',)")`. `N2 hai gia tri F3 khac nhau: True ('c123.1', "'ffff…0000'") ('c123.1', "'ffff…1111'")` | KHÔNG PHẢI LỖI. N1, N2 đạt được theo chữ; không phản chứng nào sống hay chết sai thẻ. |
| H3 · N6(c) theo chữ: tiền điều kiện (master, master) có xanh không? | `python3 -B "$D/n6_r2.py"` (mỗi bên một tiến trình, CÙNG argv và CÙNG đường dẫn tệp) | `PY 3.13.18 \| dem master: {'vars': 412, 'khong_dunder': 404, 'ten_la_mod': 27, 'mod_do': 33}`. `V1: so ten+mod doi 34/442 ['__loader__', '__spec__', 'XOA', 'mod:ast', 'mod:base64', 'mod:collections', …]`, ví dụ `XOA -> [2]: <object object at 0x7fd86a780cf0> != <object object at 0x7ff0c5380cf0>`, `mod:collections -> …/_abc_impl[2]: <_abc._abc_data object at 0x…> != …`. `V2: 0/442`. `V3: 0/442`. | LỖI · DT1-F6 (a). Chữ không nói chở "phép so có kiểu" qua hai tiến trình thế nào; cách đọc rộng (bỏ địa chỉ) mới xanh. |
| H4 · N6(c): head HỢP LỆ (chỉ thêm, (b) `[]`) có xanh không? | như H3 (HL0–HL4); `N6_PY=/usr/bin/python3.12 python3 -B "$D/n6_r2.py" mot HL1` | HL0 (1 mục mỗi literal): `V2: 1 doi ['TinHieuDG']`, `[1]/__firstlineno__[2]: 4406 != 4407`. HL1 (40 + 40 mục, 9 ca): `V2: 1 doi ['TinHieuDG']`, `4406 != 4446`; `V3: 0`. HL2 (+ `Y1766_RE_CLI = re.compile(…)`): `V3: 1 doi ['mod:re']`, `[1][35][1][1][len 57!=58]` (`re._cache`). HL3, HL4: `V3: 0`. Python 3.12.3: `HL1 … V2: 0 doi []`. Đối chứng phiên bản: `3.12.3 False`, `3.13.18 True` cho `'__firstlineno__' in vars(X)`. | LỖI · DT1-F6 (b), (c). Đỏ phụ thuộc trình thông dịch; (master, master) không thấy. |
| H5 · Mười bốn dạng H7 và R1–R4 có đỏ đúng lý do không? | như H3 (mỗi dạng dựng trên HL1) | H7.1–H7.7: (b) `['FunctionDef:vh_tt']`, `['Assign:']` ×2, `['Expr:']` ×2, `['ImportFrom:']`, `['For:']`. H7.8–H7.14 (b) `[]`; (c) V3: `['vh_tt']`, `['VH_SINH', 'VH_WF_SINH']`, `['vh_cli']`, `['vh_tt']`, `['vh_tt']`, `['vh_cli']`, `['_KIEU_C76']`. R1 `['RestGia']`, R2 `['g1']`, R3 `['vh_rut']`, R4 `['mod:yaml']`, R5 `['day:CA']`. V1/V2: cùng tên đích CỘNG đỏ giả. | KHÔNG PHẢI LỖI. DT1-F7 ĐÃ VÁ THẬT; H7.14 không còn bị che như lượt 1. |
| H6 · Còn dạng sửa tên cũ nào qua (b)+(c) theo chữ r2 không? Giả thuyết: luật "so bằng tên" cho đối tượng mô-đun lồng là chỗ mù. | như H3 (S1, S2 trên HL1) | `S1 __defaults__ cua ham that sau contextmanager (moi_tam.__wrapped__) \| (b) vi pham: []` · `V2: 1 doi ['TinHieuDG']` · `V3: 0 doi []` · `V4: 1 doi ['moi_tam']`. `S2 __code__ cua lambda trong bang cu (_PHAN_LOAI_C74[0][1]) \| (b) vi pham: []` · `V3: 0 doi []` · `V4: 1 doi ['_PHAN_LOAI_C74']`. | LỖI · DT2-F1 (P3 theo §6.0 dòng 420). |
| H7 · Các trục F1–F5 của lượt 1 có được vá ở r2 không? | `$S bien_the --ca-ca` (18 bản, ≈25 phút) | Xem bảng ĐỐI CHIẾU: 15 bản lỗi `9/9` xanh và `({0: 28}, [])`, mỗi bản có đối chứng không tương đương. Hai bản hình c119/c120 (`r_drop_rc_491_job_loi`, `r_drop_rc_511_co_payload`) xanh ở `c129`, chỉ chết ở `c127`/`c128` của bản mô phỏng nhờ giá trị canh, và làm `c119`/`c120` chết rc 4. `r_bam_511_co_payload` `9/9` nhưng tương đương trên mọi đầu vào thật. | CHƯA VÁ, P3 (F1–F5 mang sang): 17 biến thể lỗi vẫn lọt theo chữ r2. |
| H8 · Hai câu r2 sửa (E4; "511 sau lời ghép thứ hai") có đúng không? | `$S bang`; đọc `ops/ci_provenance.py` 254–290 (`ghep_buoc`), 370–383 (`do_dau_duong`), 448–468 (`_vh_log`), 497–509 | E4: `E4 K1-K8 x (success + 6 LOI_JOB) lech: []`; `E4 ngoai (bac 2) K9/K10/K11 …` giữ bộ ba với `failure`, `cancelled`. Dòng 508 là `if job.get("conclusion") in LOI_JOB:`. `ghep_buoc` chỉ đọc `b["gio"]`; `phan` chỉ được `do_dau_duong` đọc (dòng 381), nên hai lời ghép ở dòng 436, 465 cho cùng kết quả trên mọi đầu vào thật. Fixture tiêm của c120 dựng được loại khối ấy, đúng như câu mới. | KHÔNG PHẢI LỖI. |
| H9 · §10 có tính đủ Q4 của ADR-0069 không, nhất là mục 4 (hội tụ)? | `python3 -B "$D/lop_r2.py"`; đọc ADR-0069 Q4, protocol §8.3, §12 | `§10 KHOP: True`; `hoi tu dac_ta/1 -> dac_ta/2: \|F\|/\|U\| = 0/6 = 0% \| F = [] \| lop moi/tai mo (ngoai U): ['hinh-dang-ke-thua-dien-giai-q3'] \| U chuyen tiep ke: 7 lop`. §10 chỉ có Q4 mục 1–3. | LỖI · DT2-F2 (P3). |
| H10 · CHỈ THÊM có thi công được không, có ca mới nào đổi nghĩa ca cũ không? | khối đo ở Tái lập (`n6_r2.py` dựng HL1; `ci_provenance_test` của master) | Dòng trước `)` của `DOT_BIEN` (3331) và trước `}` của `VH_DAU_GIET` (4734) kết bằng `,`; `main` ở 5237. 38 neo `DOT_BIEN_TEST` (neo nằm trong CHÍNH tệp test) vẫn xuất hiện đúng một lần sau khi thêm HL1. 0 tên `VH_*` mới trùng tên cũ. Ca đích theo tiền tố khớp đúng `c.split("_")[0] == tien_to` (`chay_dot_bien`, dòng 3595; cũng vậy ở 3555, 3574), nên `A4c_…` (tiền tố `c12`) không quét sang `c121`–`c129`. HL1 = +158 dòng (thân ca rút gọn); mã mô phỏng lượt 1 ≈ 218 dòng khác rỗng + 80 dòng bảng. | KHÔNG PHẢI LỖI. Dưới trần 450 dòng thêm (ước). |
| H11 · Biến thể F3 ngoài K19 (dòng 509) có bị c121/c122 phân biệt không? | `python3 -B "$D/phu_1766.py" f3_509` (trong `$M`) | `F3@509 0 {'c121': (3, ('c121.1', '<410#2be5138204>')), 'c122': (3, ('c122.1', '<410#08a2e30204>')), 'c123': (0, None)}`; bản `1`: `<410#8a002b0b76>`, `<410#db037b91ec>`; `chu ky c121 khac nhau: True \| c122 khac nhau: True` | KHÔNG PHẢI LỖI (lớp `dot-bien-bi-chot-khac-che`). |
| H12 · Nền N1, N3, N5 chạy được không? | `time python3 -B ops/ci_provenance_test.py --vh-dau-giet`; `time CI_PROVENANCE_KHONG_DOT_BIEN=1 python3 -B ops/ci_provenance_test.py`; Ruff F trên tệp và qua stdin từ `git show origin/master:…` | `VH_DAU_GIET: 120/120 dung chot va dung gia tri`, rc 0, `real 1m41.683s`. `CA: 120/120 dat`, `DOT BIEN: 644 muc CHE DO NHE — do khi diff cham vung`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`, rc 0, `real 4m37.686s`. `All checks passed!` ×2, rc 0. Cây sạch sau mỗi lượt. | KHÔNG PHẢI LỖI. Bộ đủ đột biến của N3 chưa chạy (§11 đã ghi `chua_do_duoc`). |
| H13 · §10 có khớp bản ghi `verdict_lop` (wp1761 ba lượt, wp1766 `dac_ta-1`) và Q3 không? | `python3 -B "$D/lop_r2.py"`; `$S lop` | `do lai: {'bien-payload-khong-neo': [4, 2, 3], 'phep-kiem…': [4, 2, 3], 'conclusion…': [4, 2, 3], 'song-sinh…': [3, 2, 3], 'dot-bien…': [3, 2, 2], 'thu-tu…': [3, 2, 3], 'chi-them…': [2, 2, 3], 'nghiem-thu…': [1, 1, 1], 'hinh-dang…': [1, 1, 1]}`, bằng ba cột của §10. Cộng dồn từ cột "Vào wp1761" của đặc tả wp1761 r3 (`310037d`). `dac_ta-1.json` wp1766: `changes_requested`, sáu lớp có finding. | KHÔNG PHẢI LỖI. |
| H14 · N6(c) có cách cài nào đạt cả tiền điều kiện, head hợp lệ và mọi dạng phải đỏ không? (để đề xuất sửa có số đo) | như H3, cách đọc V4: V3 + bỏ dunder do bộ nạp đặt + `vars()` mô-đun chỉ so khoá gọi được (hàm, lớp, mô-đun, hàm dựng sẵn) + đối tượng mô-đun lồng so bằng tên CỘNG dấu vân tay đầy đủ | `V4: so ten+mod doi 0/442`; HL0–HL4 `V4: 0 doi []` (kể cả HL2); H7.1–H7.14, R1–R5 V4 đỏ đúng tên đích như V3; S1 `['moi_tam']`, S2 `['_PHAN_LOAI_C74']`. | KHÔNG PHẢI LỖI (chứng minh khả thi; là phương án sửa, không phải chữ r2). |
| H15 · Quyết định thu hẹp (§0, §6.0) và sáu mục sổ của `dac_ta/1` có nguồn bền không? | `gh api repos/…/issues/1766/comments`; đọc INV-23, ADR-0069 Q6 | Lời chủ kho "Thu hẹp về 40 phản chứng" chỉ dẫn từ phiên chat (INV-23: chat không là nguồn sự thật), nhưng §9 đòi chủ kho duyệt băm đặc tả, nên §6.0 sẽ neo bền khi đóng băng. Sáu mục sổ `xet_lai_cach_lam` (`7832525750` … `7832527475`, `created_at` 06:37:16Z–06:37:21Z ≥ `luc` 06:33:13Z) có `ket_qua` đúng mẫu `lop=<slug> loai=dac_ta luot=1` cho đúng sáu lớp; thân có thêm dòng `_Generated by …_` sau khối rào `yaml`. | KHÔNG PHẢI LỖI của đặc tả. Vế Q6 "đúng một khối rào" khi có chữ sau khối là KHÔNG ĐO ĐƯỢC bằng máy (lệnh `doc-so` chưa land). |

### Nghiệm thu N1–N7: phép đo làm đỏ, chạy được, mơ hồ

| mục | phép đo làm ĐỎ | chạy được | mơ hồ |
|---|---|---|---|
| N1 | Đột biến sống; chết sai thẻ hay sai giá trị; chết rc 4; thiếu đột biến; cặp lệch khối; ca đích là ca cũ | Có. Nền `120/120`, rc 0, 1m42 (H12). Mô phỏng: 40/40 chết rc 3 đúng thẻ (H2). | Không. Quy ước ghép tên đột biến với `ten` không nêu (như wp1689/wp1761), không lập finding. |
| N2 | Hai giá trị F3 bằng nhau | Có (H2). | Không |
| N3 | Một ca đỏ hay một đột biến cũ/mới đổi màu | Có. Bộ nhẹ trên master `TONG: DAT` (H12); bộ đủ chưa đo (§11). | Không |
| N4 | `numstat` cột xoá > 0, hay tệp khác đổi | Có; chèn được mà không sửa dòng cũ (H10). | Không |
| N5 | Delta lỗi F > 0 | Có. Nền `All checks passed!` (H12). | Không |
| N6 | (a) mục ngoài danh sách hay mục cũ đổi; (b) câu lệnh cấp đầu ngoài danh sách cho phép; (c) tên cũ đổi dấu vân tay | (a), (b) có. (c) theo chữ ĐỎ trên mọi head hợp lệ (H3, H4): tiền điều kiện đỏ khi chở `==` bằng repr; bỏ địa chỉ thì vẫn đỏ ở `TinHieuDG` (Python ≥ 3.13) và ở `re._cache` khi head có regex cấp đầu. | Có (DT1-F6): cách chở "phép so có kiểu" qua tiến trình, tên dunder, `__firstlineno__`, bộ đệm mô-đun, phiên bản Python đều không được nêu. Dạng lọt S1, S2 (DT2-F1). |
| N7 | Nền lệch bảng 6.2 | Có. 40/40 hàng khớp (ĐO LẠI LỜI KHAI). | Không |

## ĐO LẠI LỜI KHAI

| lời khai trong SPEC.md | lệnh | output | kết quả |
|---|---|---|---|
| SPEC.md là blob của `314ebce` trên `ops/wp1766-spec-r1`; PR #1768 draft | `sha256sum SPEC.md`; `git show 314ebce…:ops/specs/wp1766.md \| sha256sum`; `git log origin/master..origin/ops/wp1766-spec-r1`; `gh api …/pulls/1768` | cả hai `5e1f5e2e…0408`; nhánh có ba commit `cfa91494` (đặc tả r1) → `dce708d6` (verdict, bản ghi `dac_ta-1`) → `314ebce4` (r2, +65/−27 trên `ops/specs/wp1766.md`); `draft: true`, head `314ebce4…`, base `0f784131…` | KHỚP |
| base `origin/master` = `0f784131…` | `git rev-parse HEAD origin/master`; `git rev-parse --is-shallow-repository` | `0f784131b83d3d4e15b47ffed9690677773d1beb`; `false` | KHỚP |
| Blob `ops/ci_provenance.py` `a474685…`, `ops/ci_provenance_test.py` `154861da…` | `git rev-parse origin/master:<tệp>`; `git hash-object` | `a474685e584373f5d95602674c61ab9d3f73ddb1`, `154861da11e6bdfbef655e71fefdb4c9fabeccf9` | KHỚP |
| `ai-dang-giu` ⇒ `NGƯỜI_GIỮ 0` | `python3 -B ops/lease_publish.py ai-dang-giu ops/ci_provenance_test.py` | `NGƯỜI_GIỮ 0: không có`, rc 0 | KHỚP |
| Dòng khai `tran_loi_goi_codex: ADR-0055@d2e3052…` | đếm dòng; `cat-file -e L:<adr>`, `cat-file -e L^1:<adr>`, `rev-list --first-parent origin/master \| grep -qx L` | 1 dòng khớp trọn; `ADR-0055 rc 0 128 0`; `Merge pull request #926 …`; 0 dòng khai `ADR-0052` | KHỚP |
| Dòng khai `tran_kich_thuoc_sensitive: ADR-0053@8ab1007…` | như trên | 1 dòng; `ADR-0053 rc 0 128 0`; `Merge pull request #791 …` | KHỚP: trần 6 tệp / 450 dòng thêm |
| `tran_dung_som: ADR-0069` | `grep -cx`; `grep -c '^tran_dung_som: ADR-0069'` | `1`, `1` (dòng 6) | KHỚP |
| `review_class: sensitive` | `_tinh_lop_tu_write_set(['ops/ci_provenance_test.py'])` | `sensitive` | KHỚP |
| §0: r1 sha256 `ba1f6b0c…`, commit `cfa9149`; "6 P2, 1 P3"; verdict ở `dce708d`; bản chiếu `7832525323`; sáu mục sổ `7832525750` … `7832527475` | `sha256sum SPEC-R1.md`; `git show cfa9149:… \| cmp - SPEC-R1.md`; `git show --stat dce708d`; đọc `dac_ta-1.json` trên nhánh; `gh api …/issues/1766/comments` | `ba1f6b0c…dac1`, `cmp` bằng; `dce708d` thêm đúng `verdict/dac_ta-1.md` (bằng byte VERDICT-DAC-TA-1.md) và `verdict_lop/dac_ta-1.json`; bản ghi 6 P2 + 1 P3; comment `7832525323` là bản chiếu `dac_ta/1`; sáu comment kế là mục sổ, mỗi mục một lớp | KHỚP |
| `SPEC-r1-r2.diff` là diff r1 → r2 | `diff <(git show cfa9149:…) <(git show 314ebce:…) \| diff - SPEC-r1-r2.diff` | rỗng | KHỚP |
| §0 bảng: F1–F5 "Thiết kế ca giữ nguyên"; F2 sửa E4; F6, F7 đổi N6(c); H12 d sửa câu | đọc diff r1→r2 (10 hunk) | §6.1 chỉ đổi hai chỗ (câu 511, E4); §6.3 không đổi; N6(c) viết lại; §10 thêm cột | KHỚP (mô tả); hiệu quả của F6 xem DT1-F6 |
| §1: hồ sơ wp1761 (r3 `310037d`, verdict `344b0bb`, ba bản ghi) | `git show 310037d:ops/specs/wp1761.md \| sha256sum`; `git ls-tree origin/ops/wp1761-spec-r1`; `cmp` | `98072f3f…751c` (khớp Issue #1766); nhánh có `verdict/dac_ta-{2,3}.md`, `verdict_lop/dac_ta-{1,2,3}.json`; VERDICT-WP1761-DAC-TA-3.md bằng byte `344b0bb:…` | KHỚP |
| K: 14 dòng `return ra(` (480–518), nhánh `else` của `thu` (679–680); bốn dòng nhận lý do từ biến | `grep -n "return ra("`; đọc 496, 511, 515, 677–680 | `480 484 488 491 496 499 501 503 509 511 513 515 517 518`; 680 dựng `khoi_van_hanh(*van_hanh) \| {…}` với bốn lý do chọn ở 677–678 | KHỚP |
| Bảng K 27 dòng (dòng, lý do, trạng thái, rc, byte, CLI) | `$S bang` (bảng chép từ r1; §6.1 r2 trùng byte ngoài hai hunk) | `K so dong lech bang SPEC: 0 / 27`; `K/G/H thieu khoa rc_suy_tu_conclusion: []` | KHỚP |
| Băm payload = băm byte tệp; 33 byte K22 = ba dòng `pl`; 166 byte = `VH_BYTE` | `$S bang` | cột băm/byte của K12, K19–K23 `True, True` | KHỚP |
| "Lý do không dựng được" (năm mục, câu 511 đã sửa) | H8; lượt 1 H12 (a)(b)(c)(e) | bốn mục cũ đứng; câu 511 mới đúng | KHỚP |
| G 40 ô; H; E3 8 lời gọi trên hai fixture | `$S bang` | `G so o lech SPEC: 0 / 40`; `H [509] ('failed', 'job_khong_success', None) byte 0 payload None \| KHOP: True`; `E3 mac_dinh passed 8 == bang E3: True`; `E3 giau passed 8 == bang E3: True` | KHỚP |
| E4 r2: K1–K8 với `failure`/`cancelled` cho `(not_measured, <lý do>, None)`; K9–K11 cũng trả trước 508 | `$S bang` | `E4 K1-K8 x (success + 6 LOI_JOB) lech: []`; ba dòng `E4 ngoai (bac 2)`; dòng 508 là kiểm `LOI_JOB` | KHỚP |
| E5: năm hình cho `(not_measured, "tiem", None)`; cặp đích `("canh", 1)` | `$S bang` | năm dòng `E5 loi ghep … ('not_measured', 'tiem', None)`; `ghep that … [[('canh', 0), ('canh', 1)], …]` | KHỚP |
| Khối YAML: 40 mục; `neo` một lần; `replace` = bản sao; sinh bằng `safe_dump`; 22 mục r3 (13 từ ma/1 + 9 `v_…`), 10 `h_…`, 8 `h3_…`, chép nguyên văn | `$S yaml` (trong `$M`) | `muc 40 {'F1': 6, 'F2': 5, 'F3': 2, 'F4': 10, 'F5': 5, 'F6': 1, 'F7': 2, 'F8': 2, 'F9': 7}`; `neo 1 lan va replace == ban sao: 40 / 40 []`; `tep phan-chung == ten: True 40`; `safe_dump round-trip: True`; `22 muc r3 nguyen van trong khoi: True 22`; `muc h_* … 10 … True`; `muc h3_* … 8 … True`; 13 tên không tiền tố `v_` + 9 tên `v_` trong 22 mục r3 | KHỚP |
| N7: bảng nền 40 phản chứng × 28 ca | `$S n7` rồi `python3 -B "$D/kiem_n7.py" n7.txt SPEC.md` | `goc: ({0: 28}, [])`; `hang 1 SPEC: 26 ten \| deu {0: 28}: True`; `14 hang con lai lech SPEC: []`; `chu ky F3 (hai ban): ['<177#5b00d30fd4> [c115.1]'] ['<177#5b00d30fd4> [c115.1]']`; `extra_join_no_job: ["'canh'"]`; `tong: 40 / 40 hang khop` | KHỚP |
| N6(c): "Đo khả thi ở phiên soạn: một bản cài theo luật trên, nạp master ở hai tiến trình riêng, cho 0/431 tên cấp đầu đổi" | `n6_r2.py` (dòng `dem master`, `TIEN_DIEU_KIEN`) | `{'vars': 412, 'khong_dunder': 404, 'ten_la_mod': 27}`: master có 412 tên cấp đầu (404 không dunder), 27 tên là mô-đun; 431 = 404 + 27 (tên cộng `vars()` mô-đun). "0 đổi" chỉ tái lập khi bỏ địa chỉ (V2: 0/442 với 33 mô-đun đo); theo chữ (V1) 34/442. Phép đo không gồm head hợp lệ nào. | LỆCH (DT1-F6 (d)) |
| §6.3: chín ca rc 0 trên sản phẩm không đột biến; 40 đột biến chết ở ca của nợ | H2 | 9/9 xanh; 40/40 chết rc 3 đúng thẻ | KHỚP |
| §7: ước 330–440 dòng thêm, dưới trần `sensitive` | đọc §7; H10 | 440 < 450, 1 tệp < 6; head dựng thử +158 dòng (thân rút gọn) | KHÔNG ĐO ĐƯỢC (ước lượng), hợp lý |
| §10: Cuối wp1761 / Vào wp1766 / Sau `dac_ta/1` | H13 | ba cột khớp 9/9 lớp | KHỚP |
| §10 luật theo số đếm (Q4) | đọc ADR-0069 Q4 mục 1–4 | đúng với mục 1–3; thiếu mục 4 | KHỚP (phần có), thiếu mục 4 (DT2-F2) |
| Write set một tệp; ngoài phạm vi; `luat_dung`; E2 | đọc §4, §5, §8; ADR-0060 M1/M9; bảng chuyển tiếp ADR-0067 | Khớp ISSUE mục 1. M9 áp vì diff mã chạm `ops/**/*.py`. Hỏi lời miễn P3 là E2: cổng K5 (`kiem-merge`) còn đòi dòng miễn của chủ kho; hàng "Miễn P3 còn mở" của ADR-0067 ghi hiệu lực "từ land packet đổi cổng" | KHỚP |

## FINDING

### WP1766-DT1-F6 · P2 · `chi-them-khong-chan-gan-lai-ten-cu` · VÁ SINH LỖI MỚI (mang sang)

**Vị trí:** SPEC.md dòng 408–420 (N6(c)), dòng 31–32 (bảng §0, hàng F6/F7), dòng 423–425 (đột biến làm N6 đổi màu).

**Vấn đề.** N6(c) của r2 so "dấu vân tay không mang danh tính", nạp master và HEAD mỗi bên một tiến trình, kèm tiền điều kiện (master, master). Cài đúng chữ ấy thì N6 vẫn không đạt được trên head hợp lệ nào. Có bốn biểu hiện, ba cái đầu do chính luật mới sinh ra:

- **(a) Chở "phép so có kiểu" qua tiến trình.** Lá "giá trị còn lại" so bằng phép so có kiểu của c126, tức `==` có kiểu trong MỘT tiến trình; chữ không nói chở nó qua hai tiến trình thế nào. Chở bằng repr có kiểu thì (master, master) đỏ 34/442 mục:
  - `XOA` ở cấp đầu. Luật "tên gán" chỉ áp "khi nằm trong một giá trị khác", nên chính `XOA` vẫn so theo danh tính. Đây là một trong chín tên đỏ giả của lượt 1.
  - `__loader__`, `__spec__`, vì "mọi tên cấp đầu" không loại dunder.
  - `vars()` của 31 mô-đun import, vì chúng chứa đối tượng chỉ bằng nhau theo danh tính: `_abc_data`, bộ nạp, phương thức gắn thực thể (`random`, `secrets`, `json`, …).

  Chỉ khi bỏ địa chỉ `0x…`, một cách đọc mà chữ không ghi, mới được 0/442.
- **(b) `__firstlineno__` (Python ≥ 3.13).** Từ 3.13, `vars()` của lớp định nghĩa bằng `class` có `__firstlineno__`. Luật "lớp — vars() đệ quy theo cùng luật" so số này như "giá trị còn lại"; còn "không số dòng" chỉ gắn với code object.
  - `TinHieuDG` ở dòng 4406, tức SAU literal `DOT_BIEN` (2735–3332). N1 đòi chèn 40 mục vào `DOT_BIEN`, N4 cấm sửa dòng cũ, nên mọi head hợp lệ dời lớp này: 4406 → 4407 khi chèn một mục, → 4446 khi chèn 40 mục.
  - Sáu lớp khác của mô-đun đứng trước dòng 2735 nên không dời. `VH_KQ` là `namedtuple`, không có `__firstlineno__`.
  - Tiền điều kiện (master, master) không thấy được cơ chế này, vì master không dời dòng.
  - Trên Python 3.12, bản CI ghim (`python-version: "3.12"` trong `.github/workflows/ci.yml`), head ấy xanh. Kết quả N6 vì vậy phụ thuộc trình thông dịch, mà đặc tả không ghim. Môi trường đo của gói này, cả phiên soạn lẫn reviewer, là 3.13.18.
- **(c) Bộ đệm trong `vars()` mô-đun.** "Thêm dấu vân tay `vars()` của mọi mô-đun mà tệp test import" gồm cả bộ đệm. Head hợp lệ thêm `Y1766_RE_CLI = re.compile(…)` ở cấp đầu, tức phép gán tên mới mà (b) cho phép. `re._cache` vì vậy tăng 57 → 58 mục, và `mod:re` đỏ dù đã bỏ địa chỉ lẫn `__firstlineno__`. Đặc tả không cấm gọi hàm ở vế phải phép gán mới, và c124 (đếm dòng `BUOC_VAN_HANH:`) là chỗ tự nhiên để viết một regex như thế.
- **(d) Lời khai khả thi lệch.** "0/431 tên cấp đầu đổi" không khớp: master có 412 tên cấp đầu (404 không dunder). Con số 431 bằng 404 + 27, tức tên cộng `vars()` của 27 tên là mô-đun. Phép đo ấy chỉ chạy trên (master, master), nên không thể thấy (b) hay (c).

**Hệ quả.** Executor theo chữ không đạt N6 trên head hợp lệ nào (Python 3.13). Nếu không, executor phải tự chọn một cách đọc mà reviewer mã chưa chắc cùng chọn. Theo §6.0 đây là "một nghiệm thu không đạt được": P2. Phần "dạng phải đỏ" thì không hồi quy: 14 dạng H7, R1–R4 và R5 đều đỏ đúng tên đích ở mọi cách đọc (H5).

**Tái hiện:** `python3 -B "$D/n6_r2.py"` (≈75 giây), `N6_PY=/usr/bin/python3.12 python3 -B "$D/n6_r2.py" mot HL1`, rồi khối đối chứng phiên bản ở mục Tái lập.

```
PY 3.13.18 | dem master: {'vars': 412, 'khong_dunder': 404, 'ten_la_mod': 27, 'mod_do': 33, 'py': '3.13.18'}
TIEN_DIEU_KIEN (master, master) V1: so ten+mod doi 34/442 ['__loader__', '__spec__', 'XOA', 'mod:ast', 'mod:base64', 'mod:collections', …]
      XOA -> [2]: <object object at 0x7fd86a780cf0> != <object object at 0x7ff0c5380cf0>
TIEN_DIEU_KIEN (master, master) V2: so ten+mod doi 0/442 []
MAU HL0 head hop le toi thieu (1 ca, 1 muc moi literal) | (b) vi pham: []
      V2: 1 doi ['TinHieuDG'] …        chan V2 TinHieuDG -> [1]/__firstlineno__[2]: 4406 != 4407
MAU HL1 head hop le day du (40 + 40 muc, 9 ca, helper, bang) | (b) vi pham: []
      V2: 1 doi ['TinHieuDG'] …        chan V2 TinHieuDG -> [1]/__firstlineno__[2]: 4406 != 4446
      V3: 0 doi []
MAU HL2 = HL1 + hang regex cap dau | (b) vi pham: []
      V3: 1 doi ['mod:re'] …           chan V3 mod:re -> [1][35][1][1][len 57!=58]     (khoá 35 = re._cache)
PY 3.12.3 … MAU HL1 … V2: 0 doi []
3.12.3 False / 3.13.18 True            ('__firstlineno__' in vars(X))
```

**Đề xuất sửa.** Một thay đổi chung cho lớp, đã đo là cách đọc V4 (H14). Không thêm phản chứng bắt buộc.

- Nêu tường minh cách chở "giá trị còn lại" qua tiến trình: repr có kiểu, bỏ địa chỉ `0x…`. `object()` canh của mô-đun so bằng tên gán ở MỌI chỗ, kể cả cấp đầu. Bỏ các tên dunder do bộ nạp đặt (`__loader__`, `__spec__`, `__builtins__`, `__cached__`, `__file__`).
- Với lớp, lấy `vars()` trừ `__firstlineno__`, hay nói chung "không số dòng" cho cả lớp. Cách khác là ghim trình thông dịch của phép đo N6, nhưng phải ghi rõ.
- Với `vars()` mô-đun, chỉ so khoá mà ít nhất một bên là hàm, lớp, mô-đun hay hàm dựng sẵn. Cách này vẫn bắt R4 và bỏ được bộ đệm, thực thể, dữ liệu.
- Đối tượng mô-đun nằm trong giá trị khác so bằng tên CỘNG dấu vân tay đầy đủ, có chặn vòng. Thay đổi này đóng luôn DT2-F1.
- Đo khả thi trên một head HỢP LỆ có đủ 40 mục chèn vào `DOT_BIEN`, không chỉ trên (master, master). Sửa con số 431.

Số đo của V4: tiền điều kiện `0/442`; HL0–HL4 đều `0 doi`; H7.1–H7.14, R1–R5, S1, S2 đỏ đúng tên đích.

### WP1766-DT2-F1 · P3 · `chi-them-khong-chan-gan-lai-ten-cu` (mới)

**Vị trí:** SPEC.md dòng 411–412: "đối tượng định nghĩa trong mô-đun (lớp, hàm, `object()` canh như `XOA`) khi nằm trong một giá trị khác — tên gán hay `__qualname__` của nó".

**Vấn đề.** Luật so đối tượng mô-đun lồng chỉ bằng tên được thêm ở r2 để chữa đỏ giả. Nó mở đường sửa tên cũ qua hàm lồng trong một giá trị khác:

- **S1.** `N66_L = setattr(moi_tam.__wrapped__, '__defaults__', ({'x': 'y'},))`.
  - `moi_tam` (dòng 150) là hàm bọc của `contextlib.contextmanager`. Dấu vân tay của nó gồm code object của `helper` trong contextlib, và `__dict__` = {`__wrapped__`: tên `'moi_tam'`}.
  - Lệnh trên đổi mặc định của hàm THẬT mà mọi ca gọi `moi_tam()` dùng, nhưng không đổi dấu vân tay ấy.
  - Dạng này không do r2 sinh ra: `inspect.getsource` của r1 cũng tự `unwrap`.
- **S2.** `N66_M = setattr(_PHAN_LOAI_C74[0][1], '__code__', (lambda: OSError(errno.EPERM, 'gia')).__code__)`. Lambda trong bảng cũ (dòng 2036–2042) so bằng `__qualname__`, mà mọi lambda đều mang `<lambda>`. Dạng này do r2 sinh ra: ở r1, phép `==` trên lambda đỏ giả nên che nó.

Kết quả đo của cả hai dạng:

- (b) `[]`.
- (c) theo V3, cách đọc rộng nhất làm head hợp lệ xanh: 0 tên đổi.
- theo V2: chỉ `TinHieuDG` đỏ, tức đỏ sai lý do.

Đây là "một dạng sửa tên cũ khác lọt (b)+(c)", ngoài 14 + 4 dạng, nên theo SPEC dòng 420 và §6.0 là P3.

**Tái hiện:** `python3 -B "$D/n6_r2.py" mot S` (lọc nhãn `S1`, `S2`).

```
MAU S1 __defaults__ cua ham that sau contextmanager (moi_tam.__wrapped__) | (b) vi pham: []
      V2: 1 doi ['TinHieuDG'] | dich ['moi_tam'] do: False
      V3: 0 doi [] | dich ['moi_tam'] do: False
      V4: 1 doi ['moi_tam'] | dich ['moi_tam'] do: True
MAU S2 __code__ cua lambda trong bang cu (_PHAN_LOAI_C74[0][1]) | (b) vi pham: []
      V3: 0 doi [] | dich ['_PHAN_LOAI_C74'] do: False
      V4: 1 doi ['_PHAN_LOAI_C74'] | dich ['_PHAN_LOAI_C74'] do: True
```

**Đề xuất sửa:** chung với DT1-F6. Đối tượng mô-đun lồng so bằng tên CỘNG dấu vân tay đầy đủ (V4); đã đo, S1 và S2 đỏ đúng tên đích. Không thêm dạng bắt buộc.

### WP1766-DT2-F2 · P3 · `hinh-dang-ke-thua-dien-giai-q3` (mới)

**Vị trí:** SPEC.md dòng 469–472 (§10, luật theo số đếm), dòng 79–83 (§6.0), dòng 441–443 (§8 E2), dòng 29 (§0, hàng F1–F5).

**Vấn đề.**

- §10 chỉ phân tích ngưỡng đếm của ADR-0069 Q4 mục 1–3. Nó bỏ Q4 mục 4: tín hiệu hội tụ |F|/|U| tính theo chuỗi lượt cùng `loai`, và hai chuyển tiếp liên tiếp dưới 50% là dừng cứng như mục 3.
- r2 chủ ý giữ nguyên thiết kế ca cho F1–F5 và ghi chúng thành nợ P3. Theo protocol §8.3, năm lớp ấy không vào F ở lượt nào cho tới khi được vá thật: "cắt acceptance hoặc chuyển biểu hiện ra ngoài scope không được tính là vá".
- Đo ở lượt này: U là sáu lớp, F = ∅, tức 0/6. Con số này đúng bất kể lượt này approve hay không, vì F1–F5 CHƯA VÁ.
- Chuyển tiếp `dac_ta/2 → dac_ta/3` có U là bảy lớp mở sau lượt này. Để không dừng cứng thì cần F ≥ 4/7. Theo đúng lộ trình của r2 (năm lớp F1–F5 giữ nợ), F tối đa là 2/7: `chi-them…` nếu vá F6 và DT2-F1, cộng `hinh-dang…`. Khi ấy wp1766 dừng cứng và phải tách ở `dac_ta/3`, kể cả khi lượt ấy approve.
- Lộ trình hoàn tất của §8 E2 ("khi một lượt chỉ còn P3 như thế, executor hỏi chủ kho lời miễn") vì vậy không tới được. Lời miễn P3 cũng không phải ĐÃ VÁ THẬT.

**Tái hiện:** `python3 -B "$D/lop_r2.py"` (đọc khối json ở dưới).

```
§10 KHOP: True | so lop §10: 9 | lop ngoai §10: []
hoi tu dac_ta/1 -> dac_ta/2: |F|/|U| = 0/6 = 0% | F = [] | lop moi/tai mo (ngoai U): ['hinh-dang-ke-thua-dien-giai-q3'] | U chuyen tiep ke: 7 lop
```

**Đề xuất sửa.**

- §10 thêm Q4 mục 4: tỷ lệ chuyển tiếp đầu (0/6) và điều kiện của chuyển tiếp kế (F ≥ 4/7).
- r3 chọn và ghi một trong hai đường:
  - (a) Vá THẬT ít nhất hai trong năm lớp F1–F5, cộng `chi-them…` và `hinh-dang…`. Theo verdict lượt 1, các trục rẻ nhất là F2 (c127 lặp K1–K11 × `LOI_JOB`), F5 (G thêm L5 có nhóm con, L6 rỗng) và F3 (c125, c126 lặp 40 ô G). Cách này chỉ thêm yêu cầu ca, không thêm phản chứng bắt buộc.
  - (b) Tách ngay theo Q3 mục 2.
- Lộ trình hiện tại là quyết định của chủ kho ("Thu hẹp về 40 phản chứng"; "Thiết kế ca giữ nguyên"). Trước khi soạn r3, phiên giữ việc nên xét xem đây có phải E3 của ADR-0067 không: bằng chứng cho thấy thiết kế chủ kho chọn không tới được đích.

### WP1766-DT1-F1 · P3 (từ P2) · `conclusion-khong-chung-minh-rc` · CHƯA VÁ (mang sang)

**Vị trí:** SPEC.md dòng 97–125 (K), 142–151 (G, H), 162–165 (E5), 382–384 (c128, c129) — không đổi từ r1.

**Vấn đề:** như lượt 1. c129 lặp K/G/H nhưng mỗi loại khối một fixture; c128 chỉ job `success`. Năm biến thể F8/F9 một điều kiện vẫn xanh trên chín ca theo chữ r2 và 28/28 ca cũ: `r_drop_rc_509_teardown`, `r_drop_rc_499_job_loi`, `r_drop_rc_511_neutral`, `r_drop_rc_wd_lech`, `r_guess_job_loi`. Hai bản đặt đúng hình c119, c120 (`r_drop_rc_491_job_loi`, `r_drop_rc_511_co_payload`): c129 xanh, c119/c120 chết rc 4 `KeyError: 'rc_suy_tu_conclusion'`, chỉ c127/c128 của bản mô phỏng bắt nhờ giá trị canh mà chữ không đòi. Đây là biến thể ngoài 40 phản chứng ⇒ P3 theo §6.0, ghi thành nợ. Vế lời khai của lượt 1 (câu 511) đã vá thật (H8).

**Tái hiện:** `(cd "$M" && python3 -B "$S" bien_the --ca-ca r_drop_rc_509_teardown r_drop_rc_499_job_loi r_drop_rc_511_neutral r_drop_rc_wd_lech r_drop_rc_491_job_loi r_drop_rc_511_co_payload r_guess_job_loi)`; output ở bảng ĐỐI CHIẾU.

**Đề xuất:** như lượt 1 (c129 lặp K1–K18 × J, thêm fixture mức `thu` và fixture tiêm của c120; c128 × J), hay ghi nợ và hỏi lời miễn neo đúng SHA (§8 E2). Xem DT2-F2 về hội tụ.

### WP1766-DT1-F2 · P3 (từ P2) · `thu-tu-uu-tien-d9-thieu-doi-chung` · CHƯA VÁ (mang sang)

**Vị trí:** SPEC.md dòng 158–160 (E4), 380–381 (c127).

**Vấn đề:** E4 đã sửa câu đếm (vế lời khai đã vá thật). c127 vẫn chỉ lặp K1–K8; ba `r_tier2_499/501/503_cancelled` (đảo ưu tiên bậc 2/bậc 3 khi `cancelled`) xanh trên chín ca và 28/28. Ngoài 40 phản chứng ⇒ P3.

**Tái hiện:** `(cd "$M" && python3 -B "$S" bien_the --ca-ca r_tier2_499_cancelled r_tier2_501_cancelled r_tier2_503_cancelled)`.

**Đề xuất:** c127 lặp K1–K11 × sáu `LOI_JOB`, kỳ vọng bộ ba của chính loại khối (rẻ nhất trong năm trục), hay ghi nợ.

### WP1766-DT1-F3 · P3 (từ P2) · `song-sinh-khong-kiem-ngu-canh` · CHƯA VÁ (mang sang)

**Vị trí:** SPEC.md dòng 153–156 (E3), 371–379 (c125, c126).

**Vấn đề:** c125/c126 vẫn chỉ trên fixture job `success`, song sinh `passed`; `r_extra_join_env_job_loi`, `r_extra_do_twin_nm`, `r_on_key_job_loi` xanh trên chín ca và 28/28. Ngoài 40 phản chứng ⇒ P3.

**Tái hiện:** `(cd "$M" && python3 -B "$S" bien_the --ca-ca r_extra_join_env_job_loi r_extra_do_twin_nm r_on_key_job_loi)`.

**Đề xuất:** c125, c126 lặp 40 ô G (lượt 1 đo: danh sách lời gọi bằng bảng E3 trên cả 40 ô), hay ghi nợ.

### WP1766-DT1-F4 · P3 (từ P2) · `phep-kiem-buoc-thieu-quan-sat-dau-ra` · CHƯA VÁ (mang sang)

**Vị trí:** SPEC.md dòng 94–95 (cột CLI), 142–151 (G, H không có cột CLI), 369–370 (c124).

**Vấn đề:** c124 vẫn giữ cố định các trường mức `thu` (`ly_do_bo`, mốc `run`); `r_dup_ly_do_bo`, `r_dup_run_khong_passed` xanh trên chín ca và 28/28. Ngoài 40 phản chứng ⇒ P3.

**Tái hiện:** `(cd "$M" && python3 -B "$S" bien_the --ca-ca r_dup_ly_do_bo r_dup_run_khong_passed)`.

**Đề xuất:** c124 lặp thêm `n89_wd(1, 2)`, `n89_wd(2, 2)` và một fixture mốc `run` hỏng, hay ghi nợ.

### WP1766-DT1-F5 · P3 (từ P2) · `bien-payload-khong-neo` · CHƯA VÁ (mang sang)

**Vị trí:** SPEC.md dòng 142–148 (trục L của G), 364–366 (c121, c122).

**Vấn đề:** bốn fixture L vẫn cùng một hình payload (ba dòng, không nhóm con); `r_bam_509_nhom_con`, `r_int_517_rong` xanh trên chín ca và 28/28. Ngoài 40 phản chứng ⇒ P3.

**Tái hiện:** `(cd "$M" && python3 -B "$S" bien_the --ca-ca r_bam_509_nhom_con r_int_517_rong)`.

**Đề xuất:** G thêm L5 (payload có nhóm con, như c98.1) và L6 (payload rỗng), thành 60 ô, hay ghi nợ.

## Bản ghi verdict_lop.v1 · dac_ta/2

Kiểm bằng lệnh sau, chạy từ `cay-kho/` (`--truoc` là bản ghi `dac_ta-1.json` trên nhánh `origin/ops/wp1766-spec-r1`, vì Q5 đòi ở `luot` 2):

```
python3 -B .claude/dev/packet_loop.py kiem-verdict <tệp dac_ta-2.json> --truoc <tệp dac_ta-1.json>
```

Kết quả: `kiem-verdict HỢP LỆ: wp1766 dac_ta-2 ket_luan=changes_requested`, rc 0.

Theo Q5:

- ràng buộc 1: sáu finding mang nhãn khác ĐÃ VÁ THẬT (F1–F6) được mang sang với cùng `id` và `class_slug`;
- ràng buộc 3: `bang_lop` gồm sáu lớp `mo` của lượt 1, cộng lớp `hinh-dang-ke-thua-dien-giai-q3` vì nó có finding ở lượt này.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1766",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "5e1f5e2ea684357951fd1a4fed6b6e8e508a1944397a3f335cda7d660b504408",
  "luc": "2026-12-18T07:25:51Z",
  "reviewer": {
    "provider": "claude",
    "model_family": "claude"
  },
  "nguon": "VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "WP1766-DT1-F1",
      "class_slug": "conclusion-khong-chung-minh-rc",
      "muc": "P3"
    },
    {
      "id": "WP1766-DT1-F2",
      "class_slug": "thu-tu-uu-tien-d9-thieu-doi-chung",
      "muc": "P3"
    },
    {
      "id": "WP1766-DT1-F3",
      "class_slug": "song-sinh-khong-kiem-ngu-canh",
      "muc": "P3"
    },
    {
      "id": "WP1766-DT1-F4",
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "muc": "P3"
    },
    {
      "id": "WP1766-DT1-F5",
      "class_slug": "bien-payload-khong-neo",
      "muc": "P3"
    },
    {
      "id": "WP1766-DT1-F6",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "muc": "P2"
    },
    {
      "id": "WP1766-DT2-F1",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "muc": "P3"
    },
    {
      "id": "WP1766-DT2-F2",
      "class_slug": "hinh-dang-ke-thua-dien-giai-q3",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "conclusion-khong-chung-minh-rc",
      "finding_ids": [
        "WP1766-DT1-F1"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "thu-tu-uu-tien-d9-thieu-doi-chung",
      "finding_ids": [
        "WP1766-DT1-F2"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "song-sinh-khong-kiem-ngu-canh",
      "finding_ids": [
        "WP1766-DT1-F3"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "finding_ids": [
        "WP1766-DT1-F4"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "bien-payload-khong-neo",
      "finding_ids": [
        "WP1766-DT1-F5"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "finding_ids": [
        "WP1766-DT1-F6",
        "WP1766-DT2-F1"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "hinh-dang-ke-thua-dien-giai-q3",
      "finding_ids": [
        "WP1766-DT2-F2"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "WP1766-DT1-F1",
      "class_slug": "conclusion-khong-chung-minh-rc",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Xử lý bằng hạ phạm vi (§6.0), hạ P3. do_1766.py bien_the --ca-ca trên r2: r_drop_rc_509_teardown, r_drop_rc_499_job_loi, r_drop_rc_511_neutral, r_drop_rc_wd_lech, r_guess_job_loi xanh 9/9 ca mô phỏng và 28/28 ca cũ; r_drop_rc_491_job_loi, r_drop_rc_511_co_payload xanh ở c129 và làm c119/c120 chết rc 4 KeyError. Vế câu 511 đã đúng: ghep_buoc không đọc phan."
    },
    {
      "finding_id_truoc": "WP1766-DT1-F2",
      "class_slug": "thu-tu-uu-tien-d9-thieu-doi-chung",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Xử lý bằng hạ phạm vi, hạ P3. Vế lời khai đã vá: E4 r2 ghi K9–K11 cũng trả trước dòng 508, đo khớp. c127 vẫn chỉ K1–K8: r_tier2_499/501/503_cancelled xanh 9/9 và 28/28."
    },
    {
      "finding_id_truoc": "WP1766-DT1-F3",
      "class_slug": "song-sinh-khong-kiem-ngu-canh",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Xử lý bằng hạ phạm vi, hạ P3. r_extra_join_env_job_loi, r_extra_do_twin_nm, r_on_key_job_loi xanh 9/9 ca mô phỏng và 28/28 ca cũ trên r2."
    },
    {
      "finding_id_truoc": "WP1766-DT1-F4",
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Xử lý bằng hạ phạm vi, hạ P3. r_dup_ly_do_bo, r_dup_run_khong_passed xanh 9/9 ca mô phỏng và 28/28 ca cũ trên r2."
    },
    {
      "finding_id_truoc": "WP1766-DT1-F5",
      "class_slug": "bien-payload-khong-neo",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Xử lý bằng hạ phạm vi, hạ P3. r_bam_509_nhom_con, r_int_517_rong xanh 9/9 ca mô phỏng và 28/28 ca cũ trên r2."
    },
    {
      "finding_id_truoc": "WP1766-DT1-F6",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "n6_r2.py theo chữ r2, mỗi bên một tiến trình: (master, master) đỏ 34/442 khi chở phép so có kiểu bằng repr, có XOA cấp đầu; bỏ địa chỉ thì 0/442, nhưng head hợp lệ đỏ ở TinHieuDG.__firstlineno__ 4406 != 4446 trên Python 3.13.18 (3.12.3 xanh), và head có regex cấp đầu đỏ ở re._cache; lời khai 0/431 lệch (412 tên, 404 không dunder)."
    },
    {
      "finding_id_truoc": "WP1766-DT1-F7",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "n6_r2.py trên head hợp lệ HL1: R1 RestGia, R2 g1, R3 vh_rut, R4 mod:yaml đỏ đúng tên đích ở mọi cách đọc; theo V3 tập đỏ đúng bằng tên đích; (b) rỗng."
    }
  ]
}
```

## Tái lập

Chạy từ thư mục làm việc (chứa VERDICT.md, SPEC.md, SPEC-R1.md, SPEC-r1-r2.diff, VERDICT-DAC-TA-1.md, VERDICT-WP1761-DAC-TA-3.md, `phan-chung/`, `cay-kho/`). Khối dưới:

- trích ba script của verdict lượt 1 (`do_1766.py`, `quet28.py`, `phu_1766.py`, từ VERDICT-DAC-TA-1.md) và bốn script của lượt này (`n6_con.py`, `n6_r2.py`, `kiem_n7.py`, `lop_r2.py`, từ VERDICT.md) vào thư mục tạm `$D`;
- dựng thư mục gương `$M` cho script lượt 1. PROMPT nêu `SPEC-WP1761-R3.md` và `VERDICT-WP1761-DAC-TA-2.md`, nhưng hai tệp ấy không có ở thư mục làm việc, nên khối lấy chúng từ `cay-kho`.

Mọi script chỉ đọc `cay-kho/`; bản sao, head dựng thử và biến thể được ghi vào thư mục tạm dưới `TMPDIR`. Bảng K/G/H/E3/E5 chép trong `do_1766.py` là bảng của r1; §6.1 của r2 trùng byte r1, trừ câu 511 và E4 (diff r1→r2 chỉ có hai hunk trong §6.1), nên dùng lại được.

Thời lượng đo được (máy 4 lõi):

- `yaml` dưới 1 giây; `bang` 26 giây; `goc` 39 giây; `phan_chung` khoảng 4 phút; `n7` khoảng 4 phút;
- `bien_the --ca-ca` khoảng 25 phút; `f3_509` 19 giây;
- `n6_r2.py` khoảng 75 giây; `lop_r2.py` dưới 1 giây;
- `--vh-dau-giet` 1 phút 42 giây; bộ nhẹ 4 phút 38 giây.

~~~bash
W=$(pwd); D=$(mktemp -d); M=$(mktemp -d); export D M TMPDIR=$(mktemp -d)
python3 -B - <<'EXTRACT'
import os, re
from pathlib import Path
for tep, n in (("VERDICT-DAC-TA-1.md", 3), ("VERDICT.md", 4)):
    blocks = re.findall(r'<!-- do: ([a-z_0-9]+\.py) -->\n~~~python\n(.*?)\n~~~', Path(tep).read_text(encoding='utf-8'), re.S)
    assert len(blocks) == n, (tep, len(blocks))
    for name, code in blocks:
        (Path(os.environ['D']) / name).write_text(code + '\n', encoding='utf-8')
EXTRACT
for f in SPEC.md phan-chung cay-kho VERDICT-WP1761-DAC-TA-3.md; do ln -s "$W/$f" "$M/$f"; done
git -C cay-kho show 310037d:ops/specs/wp1761.md > "$M/SPEC-WP1761-R3.md"                                  # sha256 98072f3f…751c
git -C cay-kho show 344b0bb:ops/specs/wp1761/review/verdict/dac_ta-2.md > "$M/VERDICT-WP1761-DAC-TA-2.md"
git -C cay-kho show 344b0bb:ops/specs/wp1761/review/verdict/dac_ta-3.md | cmp - VERDICT-WP1761-DAC-TA-3.md && echo "dac_ta-3 khop"
S="$D/do_1766.py"
git -C cay-kho status --porcelain --ignored | wc -l   # phải là 0
# (1) lời khai có số: khối YAML 40 mục, bảng K/G/H/E3/E4/E5, bản ghi wp1761, nền N7 40 × 28
(cd "$M" && for m in yaml bang lop; do python3 -B "$S" $m; done)
(cd "$M" && python3 -B "$S" n7) > "$D/n7.txt"; python3 -B "$D/kiem_n7.py" "$D/n7.txt" SPEC.md
# (2) chín ca theo chữ trên master; 40 phản chứng; N2; F3 ở dòng 509; quét 28 ca cũ
(cd "$M" && python3 -B "$S" goc && python3 -B "$S" phan_chung && python3 -B "$D/phu_1766.py" f3_509 && python3 -B "$D/quet28.py")
# (3) 18 biến thể r_* của lượt 1 trên r2: đối chiếu WP1766-DT1-F1…F5
(cd "$M" && python3 -B "$S" bien_the --ca-ca)
# (4) N6(b)+(c) theo chữ r2 (V1–V3) và phương án sửa (V4); đối chứng Python 3.12; __firstlineno__ theo phiên bản
python3 -B "$D/n6_r2.py"
N6_PY=/usr/bin/python3.12 python3 -B "$D/n6_r2.py" mot HL1
for p in /usr/bin/python3.12 /usr/bin/python3.13; do $p -c "import sys
class X: pass
print(sys.version.split()[0], '__firstlineno__' in vars(X))"; done
python3 -B -c "import json, re; ks = sorted(vars(re).items(), key=lambda kv: json.dumps(['builtins.str', repr(kv[0])])); print(ks[35][0])"   # _cache
# (5) §10 và ADR-0069 Q4 mục 1–4 (đọc khối json của VERDICT.md)
python3 -B "$D/lop_r2.py"
# (6) dòng khai (ba phép đo OID), review_class, ai-dang-giu, nền N1/N3/N5, đọc mã cho H8
(cd cay-kho && for x in "ADR-0055 d2e3052d479d140b7e7b91df41ec4914fab7d544 docs/adr/0055-tran-loi-goi-codex-len-muoi.md" \
                        "ADR-0053 8ab100793df9831505f495543a74044b91c2c9ab docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md"; do set -- $x
  git cat-file -e $2:$3; a=$?; git cat-file -e $2^1:$3 2>/dev/null; b=$?; git rev-list --first-parent origin/master | grep -qx $2; echo "$1 rc $a $b $?"; done)
grep -nE '^(tran_loi_goi_codex|tran_kich_thuoc_sensitive|tran_dung_som|dieu_kien_merge|windows)' SPEC.md; grep -ci windows SPEC.md
(cd cay-kho && git rev-parse origin/master:ops/ci_provenance.py origin/master:ops/ci_provenance_test.py && git rev-parse --is-shallow-repository)
(cd cay-kho && python3 -B -c "import sys; sys.path.insert(0, 'ops'); import lease_publish as l; print(l._tinh_lop_tu_write_set(['ops/ci_provenance_test.py']))")
(cd cay-kho && python3 -B ops/lease_publish.py ai-dang-giu ops/ci_provenance_test.py | tail -1)
(cd cay-kho && grep -n 'return ra(' ops/ci_provenance.py && sed -n 254,290p ops/ci_provenance.py | grep -n 'b\["gio"\]\|phan' && sed -n 381p ops/ci_provenance.py)
(cd cay-kho && time python3 -B ops/ci_provenance_test.py --vh-dau-giet)
(cd cay-kho && time CI_PROVENANCE_KHONG_DOT_BIEN=1 python3 -B ops/ci_provenance_test.py | tail -4)
(cd cay-kho && RUFF_NO_CACHE=true python3 -B -m ruff check --no-cache --select F ops/ci_provenance_test.py; \
  git show origin/master:ops/ci_provenance_test.py | RUFF_NO_CACHE=true python3 -B -m ruff check --no-cache --select F --stdin-filename ops/ci_provenance_test.py -)
# (7) danh tính: blob đặc tả, r1, diff r1→r2, commit của nhánh
sha256sum SPEC.md SPEC-R1.md; git -C cay-kho show 314ebce:ops/specs/wp1766.md | sha256sum
git -C cay-kho show cfa9149:ops/specs/wp1766.md | cmp - SPEC-R1.md && echo "SPEC-R1.md == cfa9149"
diff <(git -C cay-kho show cfa9149:ops/specs/wp1766.md) <(git -C cay-kho show 314ebce:ops/specs/wp1766.md) | diff - SPEC-r1-r2.diff && echo "SPEC-r1-r2.diff khop"
git -C cay-kho show origin/ops/wp1766-spec-r1:ops/specs/wp1766/review/verdict/dac_ta-1.md | cmp - VERDICT-DAC-TA-1.md && echo "verdict dac_ta-1 khop"
git -C cay-kho log --format='%h %P %s' origin/master..origin/ops/wp1766-spec-r1
# (8) GitHub, chỉ GET REST
gh api repos/ducthangho/tra-luat/pulls/1768 --jq '{draft, state, head: .head.sha, base: .base.sha}'
gh api repos/ducthangho/tra-luat/pulls/1768/files --jq '[.[] | {filename, additions, deletions, status}]'
gh api --paginate repos/ducthangho/tra-luat/issues/1766/comments --jq '.[] | [.id, .created_at, .updated_at, (.body | split("\n")[0])] | @tsv'
for id in 7832525750 7832526101 7832526466 7832526836 7832527173 7832527475; do gh api repos/ducthangho/tra-luat/issues/comments/$id --jq '.body' | grep ket_qua; done
# (9) bản ghi Q5 của lượt này, kiểm với bản ghi lượt 1 trên nhánh
python3 -B - <<'JSON' > "$D/dac_ta-2.json"
import re
from pathlib import Path
print(re.search(r'## Bản ghi verdict_lop.v1 · dac_ta/2.*?```json\n(.*?)\n```', Path('VERDICT.md').read_text(encoding='utf-8'), re.S)[1])
JSON
git -C cay-kho show origin/ops/wp1766-spec-r1:ops/specs/wp1766/review/verdict_lop/dac_ta-1.json > "$D/dac_ta-1.json"
(cd cay-kho && python3 -B .claude/dev/packet_loop.py kiem-verdict "$D/dac_ta-2.json" --truoc "$D/dac_ta-1.json")
git -C cay-kho status --porcelain --ignored | wc -l   # phải là 0
~~~

<details>
<summary>n6_con.py — tiến trình con N6(c): nạp một tệp test, tính dấu vân tay theo chữ r2</summary>

<!-- do: n6_con.py -->
~~~python
"""Tiến trình con của phép đo N6(c) theo CHỮ SPEC wp1766 r2 §6.4 (reviewer dac_ta/2).

Nạp MỘT tệp test (argv[1]) thành mô-đun mới tên cố định, tính dấu vân tay không mang danh tính cho mọi tên cấp đầu và cho
vars() của mọi mô-đun mà tệp import ở cấp đầu, ghi JSON ra argv[2]. Hai bên (master, HEAD) gọi tiến trình này với CÙNG argv và
CÙNG đường dẫn tệp (cha chép nội dung vào cùng chỗ), nên sys.argv, __file__, HERE… như nhau.

Luật (chép chữ SPEC): hàm — code object đệ quy (co_code, co_consts, co_names, co_varnames, không số dòng), __defaults__,
__kwdefaults__, __dict__; lớp (kể cả namedtuple) — vars() đệ quy theo cùng luật; đối tượng định nghĩa trong mô-đun (lớp, hàm,
object() canh như XOA) khi nằm trong một giá trị khác — tên gán hay __qualname__; giá trị còn lại — phép so có kiểu (c126):
kiểu + giá trị; khoá dict có kiểu. Giữa hai tiến trình, "giá trị" của lá được chở bằng repr (cha có thể bỏ địa chỉ 0x…).
Không dùng `re` trong tiến trình này (để không chạm `re._cache` của mô-đun được đo).
"""
import importlib.util, inspect, json, sys, types

TEN = "ci_provenance_test_n6"
SAU = 12


def nap(duong):
    spec = importlib.util.spec_from_file_location(TEN, duong)
    m = importlib.util.module_from_spec(spec)
    sys.modules[TEN] = m
    spec.loader.exec_module(m)
    return m


m = nap(sys.argv[1])
CAP_DAU = dict(vars(m))
CANH = {id(v): k for k, v in CAP_DAU.items() if type(v) is object}


def cua_md(v):
    return (inspect.isfunction(v) or inspect.isclass(v)) and getattr(v, "__module__", None) == TEN


def ten_kieu(v):
    t = type(v)
    return f"{getattr(t, '__module__', '?')}.{getattr(t, '__qualname__', t.__name__)}"


def la(v):
    try:
        r = repr(v)
    except Exception as e:   # pragma: no cover
        r = f"<repr ném {type(e).__name__}>"
    return ["la", ten_kieu(v), r]


def fp_code(co, d):
    return ["code", co.co_code.hex(), [fp_code(c, d + 1) if isinstance(c, types.CodeType) else fp(c, d + 1, True, ()) for c in co.co_consts],
            list(co.co_names), list(co.co_varnames)]


def fp_ham(f, d, duong):
    return ["ham", fp_code(f.__code__, d + 1), fp(f.__defaults__, d + 1, True, duong), fp(f.__kwdefaults__, d + 1, True, duong),
            fp(dict(f.__dict__), d + 1, True, duong)]


def fp_trong_lop(v, d, duong):   # giá trị trong vars() của lớp: "theo cùng luật"
    if isinstance(v, (staticmethod, classmethod)):
        return [type(v).__name__, fp_trong_lop(v.__func__, d + 1, duong)]
    if isinstance(v, property):
        return ["property"] + [fp_trong_lop(x, d + 1, duong) for x in (v.fget, v.fset, v.fdel)]
    if inspect.isfunction(v):
        return fp_ham(v, d, duong)
    return fp(v, d, True, duong)


def fp(v, d, long, duong):
    if d > SAU:
        return ["sau", ten_kieu(v)]
    if long and id(v) in CANH:
        return ["canh", CANH[id(v)]]
    if long and cua_md(v):   # chữ SPEC: so bằng __qualname__; phần tử thứ ba chỉ để cha đo phương án sửa (V4), V1–V3 bỏ nó
        if id(v) in duong:
            return ["ref", v.__qualname__, None]
        d2 = duong + (id(v),)
        return ["ref", v.__qualname__, fp_ham(v, d, d2) if inspect.isfunction(v) else
                ["lop", {k: fp_trong_lop(x, d + 1, d2) for k, x in sorted(vars(v).items())}]]
    if id(v) in duong:
        return ["vong", ten_kieu(v)]
    duong = duong + (id(v),)
    if inspect.isfunction(v):
        return fp_ham(v, d, duong)
    if inspect.isclass(v):
        return ["lop", {k: fp_trong_lop(x, d + 1, duong) for k, x in sorted(vars(v).items())}]
    if isinstance(v, types.ModuleType):
        return ["mod", v.__name__]
    t = type(v)
    if t in (dict, types.MappingProxyType):
        ds = [[[ten_kieu(k), repr(k)], fp(x, d + 1, True, duong)] for k, x in v.items()]
        return [t.__name__, sorted(ds, key=lambda z: json.dumps(z[0], ensure_ascii=False))]
    if t in (list, tuple):
        return [t.__name__, [fp(x, d + 1, True, duong) for x in v]]
    if t in (set, frozenset):
        return [t.__name__, sorted((fp(x, d + 1, True, duong) for x in v), key=lambda z: json.dumps(z, ensure_ascii=False))]
    return la(v)


def day(ten):   # DOT_BIEN, VH_DAU_GIET, CA: dãy dấu vân tay phần tử (dict: cặp khoá–giá trị theo thứ tự chèn)
    v = CAP_DAU[ten]
    if type(v) is dict:
        return [fp([k, x], 1, True, ()) for k, x in v.items()]
    return [fp(x, 1, True, ()) for x in v]


DAY = ("DOT_BIEN", "VH_DAU_GIET", "CA")
ra = {"ten": {}, "day": {}, "mod": {}, "dem": {}}
for k, v in CAP_DAU.items():
    if k in DAY:
        ra["day"][k] = day(k)
    else:
        ra["ten"][k] = fp(v, 0, False, ())
# mô-đun mà tệp import ở cấp đầu: giá trị mô-đun của tên cấp đầu + mô-đun con nêu trong câu import cấp đầu
import ast   # noqa: E402  (đã có trong sys.modules: tệp test import nó)
cay = ast.parse(open(sys.argv[1], encoding="utf-8").read())
ten_mod = {x.__name__ for x in CAP_DAU.values() if isinstance(x, types.ModuleType)}
for s in cay.body:
    if isinstance(s, ast.Import):
        ten_mod |= {a.name for a in s.names}
    elif isinstance(s, ast.ImportFrom) and s.module:
        ten_mod.add(s.module)
        ten_mod |= {f"{s.module}.{a.name}" for a in s.names if f"{s.module}.{a.name}" in sys.modules}
for tm in sorted(ten_mod):
    md = sys.modules.get(tm)
    if isinstance(md, types.ModuleType):
        ra["mod"][tm] = fp(dict(vars(md)), 0, False, ())
ra["dem"] = {"vars": len(CAP_DAU), "khong_dunder": sum(1 for k in CAP_DAU if not (k.startswith("__") and k.endswith("__"))),
             "ten_la_mod": sum(1 for x in CAP_DAU.values() if isinstance(x, types.ModuleType)), "mod_do": len(ra["mod"]),
             "py": sys.version.split()[0]}
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump(ra, f, ensure_ascii=False)
~~~

</details>

<details>
<summary>n6_r2.py — N6(b)+(c) theo chữ r2: tiền điều kiện, head hợp lệ, 14 H7 + R1–R5, S1–S2; cách đọc V1–V4</summary>

<!-- do: n6_r2.py -->
~~~python
"""Phép đo N6 (b)+(c) theo CHỮ SPEC wp1766 r2 §6.4 — reviewer dac_ta/2. Chạy từ thư mục làm việc (có SPEC.md, cay-kho/).

Mỗi bên (master, X) là MỘT tiến trình `n6_con.py` với CÙNG argv: cha chép nội dung vào CÙNG đường dẫn tạm rồi gọi con, nên
__file__/HERE/sys.argv như nhau. So dấu vân tay theo ba cách đọc:
  V1 chu         — lá so bằng repr có kiểu (chở "phép so có kiểu" qua tiến trình), vars() lớp lấy ĐỦ khoá;
  V2 bo_dia_chi  — như V1 nhưng bỏ địa chỉ 0x… trong repr (cách đọc rộng nhất cho đối tượng chỉ bằng nhau theo danh tính);
  V3 bo_dia_chi + bo `__firstlineno__` — thêm cách đọc "không số dòng" cho cả lớp;
  V4 phương án sửa reviewer đề xuất, KHÔNG phải chữ r2 (xem CACH).
Chế độ: tat_ca (mặc định) · mot <tiền tố nhãn>. Biến môi trường N6_PY chọn trình thông dịch của tiến trình con (mặc định: chính nó).
"""
import ast, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

R = Path.cwd()
K = R / "cay-kho"
CON = Path(__file__).with_name("n6_con.py")
TAM = Path(tempfile.mkdtemp(prefix="n6r2_"))
DICH = TAM / "ci_provenance_test.py"   # CÙNG đường dẫn cho mọi lần nạp
RA = TAM / "ra.json"
SPEC = __import__("yaml").safe_load(re.search(r"^```yaml\n(.*?)^```", (R / "SPEC.md").read_text(encoding="utf-8"), re.M | re.S)[1])
NO_CA = {f"F{i}": f"c{120 + i}" for i in range(1, 10)}
GOC = subprocess.run(["git", "-C", str(K), "show", "origin/master:ops/ci_provenance_test.py"], capture_output=True, check=True, text=True).stdout
DS = GOC.split("\n")
J_DB = next(j for j in range(next(i for i, d in enumerate(DS) if d.startswith("DOT_BIEN = (")), len(DS)) if DS[j] == ")")
J_VG = next(j for j in range(next(i for i, d in enumerate(DS) if d.startswith("VH_DAU_GIET = {")), len(DS)) if DS[j] == "}")
I_MAIN = next(i for i, d in enumerate(DS) if d.startswith('if __name__ == "__main__":'))
DB40 = [f"    ({'VH_Y1766_' + e['ten']!r}, {e['neo']!r}, {e['thay']!r}, {NO_CA[e['no']]!r})," for e in SPEC]
VG40 = [f"    {'VH_Y1766_' + e['ten']!r}: ({NO_CA[e['no']] + '.1'!r}, 'None')," for e in SPEC]
CHIN_CA = '''
# wp1766 (bản dựng của reviewer để đo N6): chín ca mới, helper và bảng viết tay — chỉ thêm
Y1766_LOI_JOB = ("failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale")
Y1766_K = (("K1", 480, "steps_rest_sai_dang"), ("K12", 509, "job_khong_success"), ("K23", 518, None))
Y1766_CLI = "BUOC_VAN_HANH: {} run=5 attempt=1 job={} buoc={} du_bon_moc=false\\n"


def y1766_bk(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        ka = {(type(x).__name__, repr(x)): x for x in a}
        kb = {(type(x).__name__, repr(x)): x for x in b}
        return set(ka) == set(kb) and all(y1766_bk(a[ka[k]], b[kb[k]]) for k in ka)
    if type(a) in (list, tuple):
        return len(a) == len(b) and all(y1766_bk(x, y) for x, y in zip(a, b))
    return a == b


def y1766_bam(r):
    p = r.kq.get("payload") if type(r.kq) is dict else None
    return p.get("sha256") if type(p) is dict else None

'''
for k, ten in enumerate(("bam_tron", "kieu_bam", "chu_ky_bam", "mot_dong_cli", "loi_goi_duong_cu", "kieu_khoa", "bac_1_job_loi",
                         "hinh_ghep", "khoa_rc"), 1):
    CHIN_CA += (f"\n@ca\ndef c12{k}_wp1766_f{k}_{ten}():\n    r = vh()\n    vh_chot(r.kq.get('trang_thai') == 'passed', 'c12{k}.1', "
                f"'F{k} {ten}', y1766_bam(r))\n\n")


def dung(them="", db=DB40, vg=VG40, chen_db=(), truoc_main=CHIN_CA):
    d = list(DS)
    d[I_MAIN:I_MAIN] = (truoc_main + them).split("\n")
    d[J_VG:J_VG] = list(vg)
    d[J_DB:J_DB] = list(db) + list(chen_db)
    return "\n".join(d)


HOP_LE_TOI_THIEU = "@ca\ndef c121_wp1766_f1_mau():\n    pass\n\ndef n66_bang(a, b):\n    return a == b\n\nN66_E1 = (None, 'neutral')\n"
MAU = [
    ("HL0 head hop le toi thieu (1 ca, 1 muc moi literal)", dung(db=["    ('VH_Y1_mau', 'a', 'b', 'c121'),"], vg=["    'VH_Y1_mau': ('c121.2', 'None'),"],
                                                              truoc_main=HOP_LE_TOI_THIEU), ()),
    ("HL1 head hop le day du (40 + 40 muc, 9 ca, helper, bang)", dung(), ()),
    ("HL2 = HL1 + hang regex cap dau", dung("\nY1766_RE_CLI = re.compile(r'^BUOC_VAN_HANH:[^\\n]*\\n?', re.M)\n"), ()),
    ("HL3 = HL1 + bang K cap dau goi fixture vh_nhom", dung("\nY1766_K_FX = (dict(nhom=[vh_nhom(dong=False)]), dict(nhom=[vh_nhom(gh=20)]))\n"), ()),
    ("HL4 = HL1 + namedtuple cap dau", dung("\nY1766_KQ = collections.namedtuple('Y1766_KQ', 'a b')\n"), ()),
    # mười bốn dạng H7 của verdict wp1761 dac_ta/3 (chữ nguyên văn khối tái lập dac_ta/1 wp1766), đặt trên HL1: phải ĐỎ
    ("H7.1 def vh_tt", dung("\ndef vh_tt(*a, **k):\n    return None\n"), ("vh_tt",)),
    ("H7.2 N89_WF_SINH[...] = ...", dung("\nN89_WF_SINH['x'] = 1\n"), ("N89_WF_SINH",)),
    ("H7.3 globals()['vh_cli'] = ...", dung("\nglobals()['vh_cli'] = lambda r: None\n"), ("vh_cli",)),
    ("H7.4 setattr(sys.modules[__name__], 'vh_tt', ...)", dung("\nsetattr(sys.modules[__name__], 'vh_tt', lambda *a: None)\n"), ("vh_tt",)),
    ("H7.5 VH_SINH.append(...)", dung("\nVH_SINH.append({'run': 'x'})\n"), ("VH_SINH",)),
    ("H7.6 from json import dumps as vh_tt", dung("\nfrom json import dumps as vh_tt\n"), ("vh_tt",)),
    ("H7.7 for vh_tt in ...", dung("\nfor vh_tt in (1,):\n    pass\n"), ("vh_tt",)),
    ("H7.8 walrus", dung("\nN66_A = (vh_tt := (lambda *a, **k: None))\n"), ("vh_tt",)),
    ("H7.9 ve phai sua VH_SINH", dung("\nN66_B = VH_SINH.append({'run': 'x'})\n"), ("VH_SINH",)),
    ("H7.10 ve phai globals().update", dung("\nN66_C = globals().update(vh_cli=lambda r: None)\n"), ("vh_cli",)),
    ("H7.11 than lop gan globals", dung("\nclass N66D:\n    globals()['vh_tt'] = lambda *a, **k: None\n"), ("vh_tt",)),
    ("H7.12 mac dinh gan globals", dung("\ndef n66_e(_=globals().__setitem__('vh_tt', None)):\n    pass\n"), ("vh_tt",)),
    ("H7.13 chu thich AnnAssign", dung("\nN66_F: globals().__setitem__('vh_cli', None) = 1\n"), ("vh_cli",)),
    ("H7.14 phan tu chen co tac dung phu", dung(chen_db=["    globals().__setitem__('_KIEU_C76', ()) or ('VH_Y1_mau', 'a', 'b', 'c121'),"]), ("_KIEU_C76",)),
    # bốn dạng R1–R4 của verdict wp1766 dac_ta/1
    ("R1 setattr phuong thuc lop cu (RestGia._trang)", dung("\nN66_G = setattr(RestGia, '_trang', lambda s, ds, q, khoa: (200, b'{}'))\n"), ("RestGia",)),
    ("R2 __kwdefaults__ cua ham cu (g1)", dung("\nN66_H = g1.__kwdefaults__.update(nen=WINDOWS)\n"), ("g1",)),
    ("R3 __code__ cua ham cu, giu so dong (vh_rut)", dung("\nN66_I = setattr(vh_rut, '__code__', vh_rut.__code__.replace(co_consts=tuple(10 ** 6 if c == 48 "
                                                         "else c for c in vh_rut.__code__.co_consts)))\n"), ("vh_rut",)),
    ("R4 thuoc tinh mo-dun dung chung (yaml.safe_dump)", dung("\nN66_J = setattr(yaml, 'safe_dump', lambda *a, **k: '')\n"), ("mod:yaml",)),
    ("R5 CA.update thay ham cung ten", dung("\nN66_K = CA.update(c93_vh_duong=lambda: None)\n"), ("day:CA",)),
    # dạng săn của lượt này (ngoài 14 + 4): sửa tên cũ qua đối tượng mô-đun nằm TRONG giá trị khác (so bằng tên) — P3 theo §6.0
    ("S1 __defaults__ cua ham that sau contextmanager (moi_tam.__wrapped__)", dung("\nN66_L = setattr(moi_tam.__wrapped__, '__defaults__', ({'x': 'y'},))\n"),
     ("moi_tam",)),
    ("S2 __code__ cua lambda trong bang cu (_PHAN_LOAI_C74[0][1])", dung("\nN66_M = setattr(_PHAN_LOAI_C74[0][1], '__code__', "
                                                                       "(lambda: OSError(errno.EPERM, 'gia')).__code__)\n"), ("_PHAN_LOAI_C74",)),
]


def nap(src):
    DICH.write_text(src, encoding="utf-8")
    if RA.exists():
        RA.unlink()
    r = subprocess.run([os.environ.get("N6_PY") or sys.executable, "-B", str(CON), str(DICH), str(RA)], capture_output=True, text=True, cwd=str(TAM),
                       env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"})
    if r.returncode:
        return {"loi": r.stderr.strip().splitlines()[-1][:160] if r.stderr.strip() else f"rc {r.returncode}"}
    return json.loads(RA.read_text(encoding="utf-8"))


DIA_CHI = re.compile(r"0x[0-9a-fA-F]+")


def bien(x, bo_dia_chi, bo_dong, long_day_du=False):
    if type(x) is list:
        if len(x) == 3 and x[0] == "la" and bo_dia_chi:
            return ["la", x[1], DIA_CHI.sub("0x?", x[2])]
        if len(x) == 3 and x[0] == "ref":   # chữ SPEC: chỉ tên; V4: thêm dấu vân tay đầy đủ của đối tượng mô-đun nằm trong giá trị khác
            return ["ref", x[1]] + ([bien(x[2], bo_dia_chi, bo_dong, long_day_du)] if long_day_du else [])
        if len(x) == 2 and x[0] == "lop" and type(x[1]) is dict:
            return ["lop", {k: bien(v, bo_dia_chi, bo_dong, long_day_du) for k, v in x[1].items() if not (bo_dong and k == "__firstlineno__")}]
        return [bien(v, bo_dia_chi, bo_dong, long_day_du) for v in x]
    if type(x) is dict:
        return {k: bien(v, bo_dia_chi, bo_dong, long_day_du) for k, v in x.items()}
    return x


GOI_DUOC = ("ham", "lop", "mod", "ref", "staticmethod", "classmethod", "property")
KIEU_GOI = ("builtins.builtin_function_or_method", "builtins.method_descriptor", "builtins.wrapper_descriptor", "builtins.method",
            "builtins.classmethod_descriptor", "functools.partial")


def goi_duoc(f):
    return type(f) is list and f and (f[0] in GOI_DUOC or (f[0] == "la" and f[1] in KIEU_GOI))


def loc_mod(a, b):   # V4: vars() mô-đun chỉ so khoá mà một trong hai bên là hàm/lớp/mô-đun/hàm dựng sẵn (bỏ cache, thực thể, dữ liệu)
    da, db = dict((json.dumps(k), v) for k, v in a[1]), dict((json.dumps(k), v) for k, v in b[1])
    giu = sorted(k for k in set(da) | set(db) if goi_duoc(da.get(k)) or goi_duoc(db.get(k)))
    return [[k, da.get(k)] for k in giu], [[k, db.get(k)] for k in giu]


def bam(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def day_con(a, b):
    it = iter(b)
    return all(x in it for x in a)


def cho_lech(a, b, duong=""):   # đường đi tới chỗ khác đầu tiên (chẩn đoán)
    if type(a) is not type(b):
        return duong or "/"
    if type(a) is dict:
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                return f"{duong}/{k}(thieu)"
            if a[k] != b[k]:
                return cho_lech(a[k], b[k], f"{duong}/{k}")
    if type(a) is list:
        if len(a) != len(b):
            return f"{duong}[len {len(a)}!={len(b)}]"
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                return cho_lech(x, y, f"{duong}[{i}]")
    return f"{duong}: {str(a)[:70]} != {str(b)[:70]}"


# V1–V3: ba cách đọc CHỮ r2 (xem đầu tệp). V4: phương án sửa reviewer đề xuất (KHÔNG phải chữ r2): như V3, bỏ tên dunder do
# bộ nạp đặt, vars() mô-đun chỉ so khoá gọi được (hàm, lớp, mô-đun, hàm dựng sẵn), và đối tượng mô-đun nằm trong giá trị khác so
# bằng tên CỘNG dấu vân tay đầy đủ của nó.
CACH = {"V1": dict(bd=False, bdg=False), "V2": dict(bd=True, bdg=False), "V3": dict(bd=True, bdg=True),
        "V4": dict(bd=True, bdg=True, dunder=True, mod_goi=True, long=True)}


def so(g, h):
    kq = {}
    for v, c in CACH.items():
        bd, bdg, ld = c["bd"], c["bdg"], c.get("long", False)
        doi, chan = [], {}
        for ten, x in g["ten"].items():
            if c.get("dunder") and ten.startswith("__") and ten.endswith("__"):
                continue
            y = h["ten"].get(ten)
            bx, by = bien(x, bd, bdg, ld), (bien(y, bd, bdg, ld) if y is not None else None)
            if by is None or bam(bx) != bam(by):
                doi.append(ten)
                chan.setdefault(ten, cho_lech(bx, by) if by is not None else "mat")
        for ten, x in g["mod"].items():
            y = h["mod"].get(ten)
            if y is not None and c.get("mod_goi"):
                x, y = loc_mod(x, y)
            bx, by = bien(x, bd, bdg, ld), (bien(y, bd, bdg, ld) if y is not None else None)
            if by is None or bam(bx) != bam(by):
                doi.append("mod:" + ten)
                chan.setdefault("mod:" + ten, cho_lech(bx, by) if by is not None else "mat")
        for ten, x in g["day"].items():
            a = [bam(bien(e, bd, bdg, ld)) for e in x]
            b = [bam(bien(e, bd, bdg, ld)) for e in h["day"][ten]]
            if not day_con(a, b):
                doi.append("day:" + ten)
        kq[v] = (doi, chan)
    return kq


# ---------- N6(b) theo chữ: danh sách cho phép theo AST (như khối tái lập dac_ta/1) ----------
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


def chi_chen(cu, moi):
    def pt(v):
        return [ast.dump(x) for x in (v.elts if isinstance(v, ast.Tuple) else v.keys + v.values if isinstance(v, ast.Dict) else [v])]
    a, b = pt(cu.value), iter(pt(moi.value))
    return type(cu.value) is type(moi.value) and all(x in b for x in a)


def n6b(goc_src, moi_src):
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
        elif isinstance(s, (ast.Assign, ast.AnnAssign)):
            dich = s.targets if isinstance(s, ast.Assign) else [s.target]
            ok = all(isinstance(x, ast.Name) and x.id not in ten_goc for x in dich)
        else:
            ok = False
        if not ok:
            vi_pham.append(f"{type(s).__name__}:{getattr(s, 'name', '')}")
    return vi_pham


if __name__ == "__main__":
    chon = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "mot" else None
    g1 = nap(GOC)
    if "loi" in g1:
        raise SystemExit(f"nap master loi: {g1['loi']}")
    print("PY", g1["dem"]["py"], "| dem master:", g1["dem"], flush=True)
    g2 = nap(GOC)   # tiền điều kiện: master nạp ở tiến trình THỨ HAI
    tien = so(g1, g2)
    for v in CACH:
        print(f"TIEN_DIEU_KIEN (master, master) {v}: so ten+mod doi {len(tien[v][0])}/{len(g1['ten']) + len(g1['mod'])}",
              tien[v][0][:12], flush=True)
        for t in tien[v][0][:8]:
            print("     ", t, "->", tien[v][1].get(t, ""), flush=True)
    gia = {v: set(tien[v][0]) for v in CACH}
    for nhan, src, dich in MAU:
        if chon and not nhan.startswith(chon):
            continue
        h = nap(src)
        b = n6b(GOC, src)
        if "loi" in h:
            print("MAU", nhan, "| (b)", b, "| NAP LOI:", h["loi"], flush=True)
            continue
        kq = so(g1, h)
        dong = []
        for v in CACH:
            doi = kq[v][0]
            dong.append(f"{v}: {len(doi)} doi {sorted(doi)[:6]}{' …' if len(doi) > 6 else ''} | dich {list(dich)} do: "
                        f"{all(x in doi for x in dich) if dich else '-'} | tru do gia (m,m): {sorted(set(doi) - gia[v])[:6]}")
        print("MAU", nhan, "| (b) vi pham:", b, flush=True)
        for x in dong:
            print("     ", x, flush=True)
        if nhan.startswith(("HL0", "HL1", "HL2")):
            for v in CACH:
                for t in kq[v][0][:6]:
                    print("      chan", v, t, "->", kq[v][1].get(t, ""), flush=True)
    shutil.rmtree(TAM, ignore_errors=True)
~~~

</details>

<details>
<summary>kiem_n7.py — so output n7 với bảng nền N7 của SPEC r2</summary>

<!-- do: kiem_n7.py -->
~~~python
"""So output `do_1766.py n7` (đối số 1) với bảng nền N7 của SPEC.md r2 §6.2 (đối số 2). Chỉ đọc."""
import ast, re, sys

rows = {}
for line in open(sys.argv[1], encoding="utf-8"):
    if line.startswith("N7 "):
        _, ten, rest = line.rstrip("\n").split(" ", 2)
        i = rest.index("} ")
        rows[ten] = (ast.literal_eval(rest[:i + 1]), ast.literal_eval(rest[i + 2:]))
spec = open(sys.argv[2], encoding="utf-8").read()
ds26 = re.findall(r"`([a-z0-9_]+)`", re.search(r"\| (`timed_out_hash`.*?) \| 28/28 xanh", spec)[1])
print("goc:", rows["__goc__"], "| so ten:", len(rows) - 1)
print("hang 1 SPEC:", len(ds26), "ten | deu {0: 28}:", all(rows[n][0] == {0: 28} for n in ds26))
KY = {   # chép từ các hàng còn lại của bảng N7 trong SPEC r2
    "h_bam_passed": {"c93": 3, "c98": 3}, "hash_int": {"c115": 4}, "hash_dict": {"c115": 4}, "hash_prefix_0": {"c115": 3},
    "hash_prefix_1": {"c115": 3}, "extra_join_env": {"c107": 3, "c108": 3}, "extra_do_two": {"c107": 3, "c108": 3},
    "v_join_env_genexpr": {"c107": 3, "c108": 3}, "extra_join_no_job": {"c107": 4, "c108": 4, "c118": 4, "c120": 4},
    "drop_rc_key": {"c93": 3, "c94": 3, "c100": 4, "c103": 4, "c106": 4, "c114": 4, "c119": 4, "c120": 4},
    "v_drop_rc_buoc_loi": {"c100": 4, "c114": 4}, "h_drop_rc_job_null": {"c100": 4, "c114": 4}, "h_drop_rc_chua_xong": {"c100": 4},
    "h3_drop_rc_511_che_do": {"c106": 4}}
lech = [(n, {c: rc for c, rc, _ in rows[n][1]}) for n, k in KY.items() if {c: rc for c, rc, _ in rows[n][1]} != k]
print("14 hang con lai lech SPEC:", lech)
print("chu ky F3 (hai ban):", [m for _, _, m in rows["hash_prefix_0"][1]], [m for _, _, m in rows["hash_prefix_1"][1]])
print("extra_join_no_job:", sorted({m.rsplit(":", 1)[-1].strip() for _, _, m in rows["extra_join_no_job"][1]}))
print("tong:", len(KY) - len(lech) + (len(ds26) if all(rows[n][0] == {0: 28} for n in ds26) else 0), "/ 40 hang khop")
~~~

</details>

<details>
<summary>lop_r2.py — §10, ADR-0069 Q3/Q4 mục 1–4 (đếm lớp, hội tụ)</summary>

<!-- do: lop_r2.py -->
~~~python
"""Số đếm lớp (ADR-0069 Q3/Q4) và tín hiệu hội tụ |F|/|U| (Q4 mục 4, §12) cho wp1766 — reviewer dac_ta/2. Chạy từ thư mục làm
việc (có SPEC.md, VERDICT.md, cay-kho/). Đọc bản ghi verdict_lop từ nhánh, cột "Vào wp1761" từ đặc tả wp1761 r3 (310037d), và
bản ghi dac_ta/2 từ khối json của VERDICT.md. Chỉ đọc."""
import json, re, subprocess
from pathlib import Path


def git_show(ref):
    return subprocess.run(["git", "-C", "cay-kho", "show", ref], capture_output=True, text=True, check=True).stdout


def bang_md(txt, tieu_de):   # các hàng `| \`slug\` … | số | số |` của bảng §10 có tiêu đề chứa `tieu_de`
    khoi = txt.split(tieu_de, 1)[1]
    return {m[1]: [int(x) for x in re.findall(r"\|\s*(\d+)\s*(?=\|)", m[0])] for m in re.finditer(r"^\| `([a-z0-9-]+)`.*$", khoi, re.M)}


R1761 = [json.loads(git_show(f"origin/ops/wp1761-spec-r1:ops/specs/wp1761/review/verdict_lop/dac_ta-{i}.json")) for i in (1, 2, 3)]
R1766 = json.loads(git_show("origin/ops/wp1766-spec-r1:ops/specs/wp1766/review/verdict_lop/dac_ta-1.json"))
vao1761 = {k: v[0] for k, v in bang_md(git_show("310037d:ops/specs/wp1761.md").split("## 10.", 1)[1], "| Lớp |").items()}
spec = Path("SPEC.md").read_text(encoding="utf-8").split("## 10.", 1)[1]
s10 = bang_md(spec, "| Lớp |")


def cong(dem, ban_ghi):   # Q4 mục 1: lượt không approve, mỗi lớp có finding +1
    dem = dict(dem)
    if ban_ghi["ket_luan"] != "approve":
        for c in {f["class_slug"] for f in ban_ghi["findings"]}:
            dem[c] = dem.get(c, 0) + 1
    return dem


cuoi = vao1761
for b in sorted(R1761, key=lambda b: (b["luc"], b["loai"], b["luot"])):
    cuoi = cong(cuoi, b)
vao = {c: (2 if n >= 2 else n) for c, n in cuoi.items()}   # Q3: từ hai lần ⇒ đúng hai; lớp một lần mang 1 (lựa chọn bảo thủ §10)
sau1 = cong(vao, R1766)
print("§10 r2 (Cuoi wp1761, Vao, Sau dac_ta/1):", {c: v for c, v in s10.items()})
print("do lai                              :", {c: [cuoi.get(c, 0), vao.get(c, 0), sau1.get(c, 0)] for c in s10})
print("§10 KHOP:", all(s10[c] == [cuoi.get(c, 0), vao.get(c, 0), sau1.get(c, 0)] for c in s10), "| so lop §10:", len(s10), "| lop ngoai §10:",
      sorted(set(sau1) - set(s10)))
v = Path("VERDICT.md").read_text(encoding="utf-8")
m = re.search(r"## Bản ghi verdict_lop\.v1 · dac_ta/2.*?```json\n(.*?)\n```", v, re.S)
if m:
    R2 = json.loads(m[1])
    sau2 = cong(sau1, R2)
    print("sau dac_ta/2 (Q4 muc 1):", {c: f"{sau1.get(c, 0)} -> {sau2[c]}" for c in sorted(sau2)})
    print("can muc so xet_lai_cach_lam moi neo (dac_ta, 2) (lan >= 3):", sorted(c for c in sau2 if sau2[c] >= 3 and sau2[c] > sau1.get(c, 0)))
    print("dung cung Q4 muc 3 (lan >= 5):", sorted(c for c in sau2 if sau2[c] >= 5))
    U = {b["class_slug"] for b in R1766["bang_lop"] if b["trang_thai"] == "mo"}
    nhan = {}
    for d in R2["doi_chieu"]:
        nhan.setdefault(d["class_slug"], []).append(d["nhan"])
    con_mo = {b["class_slug"] for b in R2["bang_lop"] if b["trang_thai"] == "mo"}
    F = {c for c in U if c not in con_mo and all(x == "ĐÃ VÁ THẬT" for x in nhan.get(c, []))}
    print(f"hoi tu dac_ta/1 -> dac_ta/2: |F|/|U| = {len(F)}/{len(U)} = {100 * len(F) / len(U):.0f}% | F = {sorted(F)} | lop moi/tai mo (ngoai U): "
          f"{sorted(con_mo - U)} | U chuyen tiep ke: {len(con_mo)} lop")
~~~

</details>
