verdict: changes_requested
reviewed: SPEC.md sha256 ba1f6b0cd4bfbdda079c32b2ff0ac3b67105f8f60fef50df808a5adc4620dac1 · base 0f784131b83d3d4e15b47ffed9690677773d1beb
windows: not_required — M3 bước 3, cho PR đặc tả #1768 tại head `cfa91494` (một tệp `ops/specs/wp1766.md`, +440/−0, `added`). Xét theo thứ tự: bước 1 không khớp (làn lưu trữ M8 chỉ gồm `ops/reviews/**`, `ops/land/**`, không gồm `ops/specs/**`); bước 2 không khớp (không đường dẫn nào trong danh sách; `*.md` bị loại khỏi quy tắc token; SPEC.md có 0 dòng chứa `windows`, tức không khai `windows: required`); bước 3 khớp (mọi tệp của diff là `*.md`). Diff mã về sau chỉ gồm `ops/ci_provenance_test.py` (`*.py`, ngoài bước 3): reviewer mã chốt ở bước 2 nếu một dòng thêm chứa token của M3 (`subprocess`, `encoding=`, `pathlib`, …), không thì ở bước 4.

# wp1766 r1 · review đặc tả dac_ta/1 · sensitive

**Phần đạt.** Đặc tả thi công được khi chỉ thêm (H16). Mọi lời khai có số đều đo lại khớp, trừ câu "đúng tám loại" ở E4; ngoài số, một mục của "Lý do không dựng được bằng fixture" bị phản bác (H12 d). Phần khớp:

- blob hai tệp, ba dòng khai (OID qua đủ ba phép đo của ADR-0053/0055, dòng ADR-0069 đúng chữ), `review_class: sensitive`;
- khối YAML 40 mục: mỗi `neo` xuất hiện đúng một lần, `replace(neo, thay)` bằng byte bản trong `phan-chung/` (40/40), round-trip `safe_dump`; 22 mục chép nguyên văn từ SPEC-WP1761-R3, 10 mục `h_*` và 8 mục `h3_*` bằng từng chuỗi với bảng `BIEN_THE` trong khối tái lập của hai verdict wp1761;
- bảng K 27/27 dòng, lưới G 40/40 ô, khối H, E3 (hai fixture), E4 (K1–K8 × bảy kết luận), E5 (5/5), nền N7 40 × 28 khớp từng dòng; §10 khớp ba bản ghi `verdict_lop` của wp1761.

Reviewer mô phỏng chín ca c121–c129 theo đúng CHỮ §6.1/§6.3 (phép đo của reviewer, không phải mã bàn giao; chốt bằng chính `vh_chot`):

- 9/9 ca xanh trên master;
- 40/40 phản chứng chết rc 3 ở đúng ca của nợ mình, thẻ `c12N.k`, giá trị khớp regex `--vh-dau-giet` trong cửa sổ 200 ký tự;
- hai giá trị F3 khác nhau (N2). Bốn finding còn mở cuối wp1761 đều có biểu hiện cũ nay chết (mục cuối của BẢNG LỚP).

**Phần không đạt: trọng tâm của lượt (mục 3 PROMPT).** Đơn vị "loại khối = (dòng trả, lý do)" đủ cho trục LÝ DO. Nhưng khối của sản phẩm còn phụ thuộc những trục mà K/G/H giữ cố định, còn các ca F5–F8 không lặp trên bảng nào:

1. kết luận job ở các dòng mà K chỉ đo với `success`: bậc 1, bậc 2 và dòng 511;
2. lý do log ẩn `hong` ở dòng 509: G chỉ có `hong = None`, H chỉ có `che_do_khong_xac_dinh`;
3. trạng thái mức `thu` của khối (`ly_do_bo`, mốc `run`): mọi ô K/G/H cùng một giá trị;
4. nội dung payload mà sản phẩm đếm vào khối (`so_dong` = 0, `so_nhom_con` > 0): G cố định ba dòng, không nhóm con;
5. kết luận job và trạng thái song sinh ở c125, c126, c128: fixture cố định, job `success`, song sinh `passed`;
6. ba dòng bậc 2 (499, 501, 503) cũng trả TRƯỚC kiểm job lỗi (dòng 508), nhưng c127 chỉ lặp K1–K8. Câu E4 "(trả trước kiểm job lỗi): đúng tám loại khối" vì thế LỆCH: có 11.

Reviewer dựng 18 biến thể, mỗi bản một điều kiện ở một chỗ, tức cùng độ mịn với danh sách đóng. 16 bản xanh trên CẢ chín ca theo chữ và trên 28/28 ca cũ. Hai bản còn lại đặt đúng hình của hai ca nợ F9 gốc. Ở hai bản ấy c129 xanh, còn c119/c120 chết rc 4 `KeyError: 'rc_suy_tu_conclusion'`, tức đúng triệu chứng của nợ F9 trên chính ca của nó. Quét độc lập 28 ca cũ (H3) cho thấy chính kho đã đi qua các hình ấy (491 × job `failure` ở c119; 509 với `hong` = `a_so_nhom…` ở c100.8; 501/503 × job `failure` ở c114; 511 có payload ở c120), mà K/G/H không chứa.

**N6.** Phép so không gian tên (c) theo chữ đỏ trên MỌI head. Nạp master hai lần, không đổi gì, (c) vẫn báo 9 tên cũ "đổi giá trị":

- `XOA` là `object()`; `_KIEU_C76`, `_PHAN_LOAI_C74`, `_DOI_TEN_C75`, `DG_YAML` chứa lớp, thực thể hay `XOA` của chính mô-đun; ba hàm `chay_con`, `chay_con_ban_test`, `dg_workflow` có `__defaults__` là hàm của mô-đun. Mọi đối tượng ấy chỉ bằng nhau theo danh tính, nên hai lần nạp luôn khác nhau.
- `VH_KQ` là `namedtuple`: `inspect.getsource` ném `OSError`.

Đồng thời bốn dạng dòng thêm sửa tên cũ qua được cả (b) lẫn (c): gán thuộc tính lớp cũ, `__kwdefaults__` của hàm cũ, `__code__` giữ số dòng, thuộc tính mô-đun dùng chung.

**Kết luận.** 7 finding mở thuộc 6 lớp. Số finding mở P0/P1/P2/P3 là **0/0/6/1**, nên theo ADR-0060 M1 lượt này là `changes_requested`. Mọi đề xuất sửa chỉ sửa YÊU CẦU ca và nghiệm thu. Không đề xuất nào thêm phản chứng bắt buộc ngoài 40 mục; các biến thể `r_*` là phép đo của reviewer.

**Hệ quả ADR-0069** (chi tiết ở cuối BẢNG LỚP): sáu lớp kế thừa lên lần 3. Mỗi lớp cần một mục sổ `xet_lai_cach_lam` MỚI neo `(dac_ta, 1)`. Lần xuất hiện kế tiếp của mỗi lớp ấy là lần 4 (cần sổ), lần sau nữa là lần 5, tức dừng cứng và tách. r1 là revision đặc tả thứ nhất đã qua review, trên trần 3.

**Giới hạn và độc lập.** Reviewer là Claude (Opus 5.5) chạy trong Claude Code. Tác giả commit `cfa91494` ghi "Claude", tức cùng họ model, nên lượt này không phải `cross_approved`. SPEC §1 dẫn phiên `session_015GtxrZCgKfxHYynpDrR8E2`, và siêu dữ liệu phiên của lượt review này mang cùng ID ấy. Ngữ cảnh lượt này bắt đầu từ PROMPT.md và không chứa phần soạn đặc tả, nhưng ID phiên không chứng minh được độc lập (INV-06).

Về sandbox:

- Reviewer chỉ đọc `cay-kho/` và chạy Python với `-B`. `TMPDIR` cùng mọi bản biến thể nằm ở thư mục tạm ngoài clone.
- `git status --porcelain --ignored` trong `cay-kho/` cho 0 dòng trước và sau mọi phép đo. Không fetch, không đổi cấu hình git.
- GitHub chỉ được đọc bằng `gh api` REST GET (PR #1768, Issue #1766, năm comment dẫn ở §1). Không push, không comment, không ghi gì lên GitHub.
- Môi trường đo: Linux, Python 3.13.18, PyYAML 6.0.3 có LibYAML, Ruff 0.15.15.

## BẢNG LỚP

Cột đếm ghi số lần xuất hiện VÀO lượt `dac_ta/1` (lấy từ §10 và đã đo lại ở H15), rồi số SAU lượt này (ADR-0069 Q3/Q4). Lượt này là `changes_requested`, nên mỗi lớp có finding xuất hiện thêm một lần (Q4 mục 1).

| slug lớp (đếm vào → sau lượt) | finding/biểu hiện | hạng | phép kiểm |
|---|---|---|---|
| `conclusion-khong-chung-minh-rc` (2 → 3, cần sổ) | **WP1766-DT1-F1.** c129 lặp K/G/H, nhưng K chỉ đo bậc 1, bậc 2 và 511 với job `success`; 509 chỉ với `hong` ∈ {None, `che_do…`}; không ô nào ở trạng thái mức `thu` khác mặc định. c128 lặp E5 chỉ với job `success`. Bốn biến thể F9 (`r_drop_rc_499_job_loi`, `r_drop_rc_511_neutral`, `r_drop_rc_509_teardown`, `r_drop_rc_wd_lech`) và một biến thể F8 (`r_guess_job_loi`) xanh trên chín ca theo chữ và 28/28 ca cũ. Hai biến thể đặt đúng hình c119 và c120 làm chính hai ca ấy chết rc 4 mà c129 xanh. Lời "511 sau lời ghép thứ hai … Ngoài K" bị phản bác: fixture tiêm của c120 dựng được loại khối ấy. Đã quét: mọi (dòng, lý do) mà 28 ca cũ đi qua (H3), mọi giá trị J ở mọi dòng có thể nhận J. | **P2** | c129 lặp K1–K18 × 10 giá trị J, thêm fixture mức `thu` và fixture tiêm của c120; c128 lặp E5 × J. Các biến thể `r_drop_rc_*`, `r_guess_job_loi` phải đỏ ở `c129.k`/`c128.k`. |
| `thu-tu-uu-tien-d9-thieu-doi-chung` (2 → 3, cần sổ) | **WP1766-DT1-F2.** c127 chỉ lặp tám loại bậc 1. Ba loại bậc 2 (K9–K11) cũng trả trước kiểm job lỗi, và ca cũ c114.1 chỉ ghép bậc 2 với `failure`. `r_tier2_499/501/503_cancelled` (đảo ưu tiên bậc 2/bậc 3 chỉ ở `cancelled`, cùng độ mịn `v_tier1_khong_duy_nhat_cancelled`) xanh trên chín ca và 28/28. Câu E4 "đúng tám loại khối (trả trước kiểm job lỗi)" LỆCH: 11 loại. | **P2** | c127 lặp K1–K11 × sáu `LOI_JOB`, kỳ vọng là bộ ba của chính loại. Ba `r_tier2_*` phải đỏ ở `c127.1`. |
| `song-sinh-khong-kiem-ngu-canh` (2 → 3, cần sổ) | **WP1766-DT1-F3.** c125 quan sát lời gọi đường cũ trên hai fixture, c126 trên một, cả ba đều job `success` và song sinh `passed`. `r_extra_join_env_job_loi`, `r_extra_do_twin_nm` (F5) và `r_on_key_job_loi` (F6) xanh trên chín ca và 28/28. Đã đo: danh sách (khung, hàm) trên CẢ 40 ô G bằng đúng bảng E3. | **P2** | c125 và c126 lặp 40 ô G (cộng fixture giàu ở c125), kỳ vọng workflow viết tay theo L. Ba biến thể phải đỏ. |
| `phep-kiem-buoc-thieu-quan-sat-dau-ra` (2 → 3, cần sổ) | **WP1766-DT1-F4.** Dòng CLI in ở `main` từ MỌI trường của khối. K/G/H giữ cố định các trường mức `thu`: `ly_do_bo = None`, mốc `run = passed`, `du_bon_moc = false`, `attempt = 1`. `r_dup_ly_do_bo` và `r_dup_run_khong_passed` xanh trên chín ca và 28/28; `du_bon_moc = true` và `attempt = 2` đã có c116 bắt. Đã quét: mọi trường khối mà `main` đọc. | **P2** | c124 lặp thêm `n89_wd(1, 2)`, `n89_wd(2, 2)` và fixture mốc `run` hỏng, mỗi fixture một dòng CLI viết tay. Hai `r_dup_*` phải đỏ ở `c124.1`. |
| `bien-payload-khong-neo` (2 → 3, cần sổ) | **WP1766-DT1-F5.** Bốn fixture L của G cùng một hình payload: 3 dòng, 0 nhóm con. `r_bam_509_nhom_con` (F1, băm rỗng khi payload có nhóm con) và `r_int_517_rong` (F2, `sha256 = 1` khi payload 0 dòng) xanh trên chín ca và 28/28. Đã quét: hai trường `so_dong`, `so_nhom_con` mà sản phẩm ghi vào khối. 511 có payload chỉ dựng được bằng tiêm và tương đương bản gốc trên mọi đầu vào thật (H10). | **P2** | G thêm L5 (payload có nhóm con, như c98.1) và L6 (payload rỗng) ⇒ 60 ô. Hai biến thể phải đỏ ở `c121.k`/`c122.k`. |
| `chi-them-khong-chan-gan-lai-ten-cu` (2 → 3, cần sổ) | **WP1766-DT1-F6** (P2): N6(c) theo chữ đỏ trên mọi head; nạp master hai lần vẫn báo 9 tên cũ đổi. **WP1766-DT1-F7** (P3): bốn dạng (thuộc tính lớp cũ, `__kwdefaults__`, `__code__` giữ số dòng, thuộc tính mô-đun dùng chung) qua (b) và (c). 13/14 dạng H7 có đỏ ngoài phần đỏ giả; H7.14 bị che vì đích của nó (`_KIEU_C76`) nằm trong 9 tên đỏ giả. | **P2** | (c) theo dấu vân tay không mang danh tính, kèm tiền điều kiện (c) xanh trên (master, master). Mười bốn dạng H7 và bốn dạng R1–R4 phải đỏ; head hợp lệ phải xanh. |
| `dot-bien-bi-chot-khac-che` (2 → 2) | Không có finding. Đã quét: 40/40 phản chứng chết với thẻ `c12N.k` và giá trị khớp regex `--vh-dau-giet` trong cửa sổ 200 ký tự; hai giá trị F3 khác nhau (N2). Hai băm sai chung 16 ký tự đầu đặt ở dòng 509 thì c123 xanh, nhưng c121/c122 giết cả hai với chữ ký khác nhau, vì luật kiểu chung buộc giá trị bất thường tới chốt (H11). | — | `phan_chung`, H11 |
| `nghiem-thu-vuot-danh-sach-dong` (1 → 1) | Không có finding. Đã quét: N6(a) vẫn đỏ khi có đột biến hay mục `VH_DAU_GIET` ngoài 40; mọi đề xuất ở mục FINDING chỉ sửa yêu cầu ca và nghiệm thu, không đòi thêm phản chứng. | — | N6(a) |
| `hinh-dang-ke-thua-dien-giai-q3` (1 → 1) | Không có finding. §10 khớp ba bản ghi `verdict_lop` của wp1761 và Q3/Q4 (H15). | — | So §10 với bản ghi |

**Hệ quả ADR-0069.**

- **Q4 mục 2–3.** Sáu lớp lên lần 3: `conclusion-khong-chung-minh-rc`, `thu-tu-uu-tien-d9-thieu-doi-chung`, `song-sinh-khong-kiem-ngu-canh`, `phep-kiem-buoc-thieu-quan-sat-dau-ra`, `bien-payload-khong-neo`, `chi-them-khong-chan-gan-lai-ten-cu`. Mỗi lớp cần một mục sổ `xet_lai_cach_lam` MỚI neo lượt `(dac_ta, 1)` theo Q6:
  - `ket_qua` dạng `lop=<slug> loai=dac_ta luot=1`;
  - `created_at` không sớm hơn `luc` của bản ghi dưới đây, và sớm hơn hẳn bản ghi kế tiếp.

  Lần xuất hiện kế tiếp của sáu lớp ấy là lần 4 (cần sổ). Lần sau nữa là lần 5, tức dừng cứng và tách (Q3 mục 2).
- **Q2.** r1 là revision đặc tả thứ nhất đã qua review, trên trần 3.
- **Q4 mục 4.** Chưa có chuyển tiếp `dac_ta` nào trong packet này, nên tỷ lệ |F|/|U| là N/A.
- **Gốc chung, cho mục sổ xét lại cách làm.** Năm lớp đầu chung một gốc: phép liệt kê lấy (dòng, lý do) làm đơn vị, rồi gán MỘT fixture cho mỗi đơn vị. Mỗi fixture ghim mọi trục khác ở một giá trị: J = `success`, `hong` = một lý do, mức `thu` mặc định, payload ba dòng. Riêng c125–c128 không lặp bảng nào. Đơn vị đúng là tích các biến quyết định mà sản phẩm đọc trên đường tới khối: dòng, lý do, J, `hong`, trạng thái song sinh, mức `thu`, hình payload. Phần lớn tích ấy tự sinh được bằng vòng lặp trên chính K và G.

**Bốn finding còn mở cuối wp1761** (thông tin; `doi_chieu` của Q5 rỗng ở `luot` 1, xem mục bản ghi):

- WP1761-DT1-F5 (`phep-kiem-buoc-thieu-quan-sat-dau-ra`): `v_dup_che_do` và bốn `h3_dup_*` nay chết ở `c124.1`. Lớp quay lại ở trục khác (DT1-F4).
- WP1761-DT2-F1 (`bien-payload-khong-neo`): `h3_bam_515_che_do` và `h3_int_515_che_do` chết ở `c121.1`/`c122.1`. Lớp quay lại ở trục nội dung payload (DT1-F5).
- WP1761-DT1-F8 (`conclusion-khong-chung-minh-rc`): `h3_drop_rc_511_che_do` (K13) và `h3_drop_rc_680_job_khong_xac_dinh` (K25) chết ở `c129.1`. Lớp quay lại ở trục J, `hong` và mức `thu` (DT1-F1).
- WP1761-DT1-F10 (`chi-them-khong-chan-gan-lai-ten-cu`): phép so sau khi nạp được thêm vào. Nó vừa đỏ giả (DT1-F6) vừa sót bốn dạng (DT1-F7).

## BẢNG SĂN

Lệnh chạy từ thư mục làm việc (chứa VERDICT.md). `$S`, `$Q` là hai script trích ở mục Tái lập. Lệnh `git` và lệnh của bộ test chạy trong `cay-kho/`.

Tên `r_*` là biến thể săn của lượt này: cùng cơ chế với nợ, MỘT điều kiện ở MỘT chỗ, và NẰM NGOÀI danh sách đóng. Mỗi bản là một bản sao `ops/ci_provenance.py` khác master đúng một chỗ, dựng bằng `replace(neo, thay)` với neo xuất hiện đúng một lần.

"Xanh trên chín ca" nghĩa là chạy CẢ c121–c129 mô phỏng theo chữ, không chỉ ca của nợ mình. Với mỗi bản, reviewer đã kiểm tính không tương đương trên fixture đối chứng của chính trục (cột output, dòng `gốc / biến thể`).

| # · giả thuyết | lệnh | output thật (cắt gọn) | kết luận |
|---|---|---|---|
| H1 · Bước M3 nào khớp PR #1768? | `gh api repos/…/pulls/1768`, `…/pulls/1768/files`; `grep -ci windows SPEC.md` | `{"draft":true,"head":"ops/wp1766-spec-r1","head_sha":"cfa91494…","base_sha":"0f784131…","state":"open"}`; `[{"additions":440,"deletions":0,"filename":"ops/specs/wp1766.md","status":"added"}]`; `0` | KHÔNG PHẢI LỖI. `not_required` ở bước 3 (dòng đầu). |
| H2 · Theo chữ r1, chín ca có xanh trên master và giết đúng 40 phản chứng khi CHỈ THÊM không? | `$S goc`; `$S phan_chung` | `GOC c121 (0, None) 4.8s` … `GOC c124 (0, None) 8.2s` … `GOC c129 (0, None) 8.7s` (9/9). 40 dòng `PHAN_CHUNG … 3 ('c12N.k', …) \| dung the ca no: True`, ví dụ `v_dup_che_do c124 3 ('c124.1', '(<170#ba04980095>, <170#57a5a1fd29>, <180#176d027dbd>)')`, `h3_drop_rc_680_job_khong_xac_dinh c129 3 ('c129.1', "('K25',)")`. `N2 hai gia tri F3 khac nhau: True`. | KHÔNG PHẢI LỖI. N1 đạt được theo chữ. |
| H3 · K có đủ mọi loại khối dựng được không? Quét độc lập 28 ca cũ. | `$Q` (truy vết `sys.settrace` dòng `return` của `do_buoc_van_hanh`, và `khop_bo` ở dòng 681 của `thu`) | `SO LOAI (dong, ly do) 28 ca cu di qua: 26`. Ngoài K: `511 tiem \| ca: ['c108', 'c120'] \| … ('not_measured', None, True, 'success', 'tiem')` (payload có). Trong K nhưng trục khác: `491 … ('not_measured', None, False, 'failure', '-')` (c119); `501 … ('skipped', None, False, 'failure', '-')`, `503 … ('failed', None, False, 'failure', '-')` (c114); `509 … ('failed', None, False, 'failure', 'a_so_nhom_khac_so_buoc_rest_chay')` (c100.8). K thêm hai loại ca cũ không đi qua: K6, K8. | Trục LÝ DO: KHÔNG PHẢI LỖI, vì 26 loại ⊆ K ∪ {(511, `tiem`)}. Nhưng chính ca cũ đi qua những giá trị J, `hong` và payload mà K/G/H không chứa ⇒ H4–H10. |
| H4 · c129 có đo khoá ở mọi trục mà một biến thể F9 điều kiện được không? | `$S bien_the --ca-ca r_drop_rc_509_teardown r_drop_rc_499_job_loi r_drop_rc_511_neutral r_drop_rc_wd_lech` | Cả bốn: `[('c121', 0, None), …, ('c129', 0, None)]` (9/9 xanh) và `28 ca c93-c120: ({0: 28}, [])`. Đối chứng gốc/biến thể: `(True, ('failed', 'job_khong_success')) / (False, …)` (509, `hong` = `bien_teardown…`); `(True, ('not_measured', 'buoc_chua_xong')) / (False, …)` (499 × `failure`); `(True, ('not_measured', 'che_do_khong_xac_dinh')) / (False, …)` (511 × `neutral`); `(True, ('passed', None)) / (False, ('passed', None))` (`n89_wd(1, 2)`). | LỖI · DT1-F1. |
| H5 · c129 có phủ chính hình của hai ca nợ F9 gốc (c119, c120) không? | `$S bien_the --ca-ca r_drop_rc_491_job_loi r_drop_rc_511_co_payload` | `r_drop_rc_491_job_loi`: `('c129', 0, None)`; `28 ca: ({0: 27, 4: 1}, [('c119', 4, "HONG:c119_…:KeyError: 'rc_suy_tu_conclusion'")])`. `r_drop_rc_511_co_payload`: `('c129', 0, None)`; `({0: 27, 4: 1}, [('c120', 4, "…KeyError: 'rc_suy_tu_conclusion'")])`. Bản mô phỏng c127/c128 của reviewer giết hai bản này (rc 3), nhưng chỉ vì nó đọc khoá bằng giá trị canh `VANG`. Chữ c127/c128 không đòi phân biệt thiếu khoá với `None`, và luật "không truy cập khoá trước chốt" chỉ đặt cho c129. | LỖI · DT1-F1 (bổ trợ). Đây là triệu chứng nguyên văn của nợ F9 trên chính ca của nó. |
| H6 · c128 có bắt việc đoán rc ở mọi kết luận job không? | `$S bien_the --ca-ca r_guess_job_loi` | 9/9 xanh, `({0: 28}, [])`. Đối chứng trên hình E5 `(1, [('canh', 0)] * 2)` × `failure`: `('failed', 'job_khong_success', None) / ('failed', 'job_khong_success', 0)`. | LỖI · DT1-F1. |
| H7 · c127 có phủ mọi loại khối trả trước kiểm job lỗi (dòng 508) không? | `$S bang` (dòng `E4 ngoai (bac 2)`); `$S bien_the --ca-ca r_tier2_501_cancelled r_tier2_503_cancelled r_tier2_499_cancelled` | `E4 ngoai (bac 2) K9 499 [('failure', ('not_measured', 'buoc_chua_xong', None)), ('cancelled', …)]`, tương tự K10, K11. Ba biến thể: 9/9 xanh, `({0: 28}, [])`. Đối chứng: `('skipped', None, None) / ('failed', 'job_khong_success', None)`; `('failed', 'buoc_khong_success', None) / ('failed', 'job_khong_success', None)`; `('not_measured', 'buoc_chua_xong', None) / ('failed', 'job_khong_success', None)`. | LỖI · DT1-F2. |
| H8 · c125/c126 có quan sát đường cũ ngoài job `success`, song sinh `passed` không? Bảng E3 có giữ trên G không? | `$S bien_the --ca-ca r_extra_join_env_job_loi r_extra_do_twin_nm r_on_key_job_loi`; khối đo E3 × G ở Tái lập | Ba biến thể: 9/9 xanh, `({0: 28}, [])`. Đối chứng (số lời gọi, kiểu khoá): `(8, (), ['str'], ('failed', …)) / (9, …)`; `(8, …, ('not_measured', 'che_do_khong_xac_dinh')) / (9, …)`; `(8, (), ['bool', 'str'], …) / (8, (), ['bool', 'int', 'str'], …)`. `E3 tren 40 o G + H: khop 40 / 41 \| lech: [('H', 6)]`. | LỖI · DT1-F3. Vá rẻ: E3 giữ nguyên trên 40 ô G. |
| H9 · c124 có quan sát dòng CLI ở mọi trạng thái của khối, kể cả các trường mức `thu`? | `$S bien_the --ca-ca r_dup_ly_do_bo r_dup_run_khong_passed` | Cả hai: 9/9 xanh, `({0: 28}, [])`. Đối chứng (số dòng CLI, …, `ly_do_bo`, mốc `run`): `(1, ('passed', None), 'wd_khac_attempt', 'passed') / (2, …)` trên `n89_wd(1, 2)`; `(1, ('passed', None), None, 'failed') / (2, …)` trên fixture REST run khai `run_attempt` 9. | LỖI · DT1-F4. |
| H10 · c121/c122 có phủ mọi hình payload mà sản phẩm ghi vào khối? | `$S bien_the --ca-ca r_bam_509_nhom_con r_int_517_rong r_bam_511_co_payload` | Ba bản: 9/9 xanh, `({0: 28}, [])`. Đối chứng (byte, băm, khớp): `(145, 'bf154e83b89ba', True, …) / (145, 'e3b0c44298fc1', False, …)` (509, payload có nhóm con); `(0, 'e3b0c44298fc1', True, ('failed', 'thieu_dau_duong')) / (0, '1', False, …)` (517, payload rỗng); `(166, '3f7207dba8f4c', True, ('not_measured', 'tiem')) / (166, 'e3b0c44298fc1', False, …)` (511, fixture tiêm của c120). | LỖI · DT1-F5 với hai bản đầu. Bản 511 KHÔNG PHẢI LỖI ở lớp này: 511 có payload chỉ có khi tiêm, nên băm sai ở đó tương đương bản gốc trên mọi đầu vào thật (như `dac_ta/3` H9). |
| H11 · F3 ngoài K19: hai băm sai chung 16 ký tự đầu ở dòng 509 có cho hai chữ ký khác nhau không? | khối đo F3@509 ở Tái lập | `F3@509 0 {'c121': (3, ('c121.1', '<410#2be5138204>')), 'c122': (3, ('c122.1', '<410#08a2e30204>')), 'c123': (0, None)}`; bản `1` cho `<410#8a002b0b76>`, `<410#db037b91ec>`. `chu ky c121 khac nhau: True \| c122 khac nhau: True` | KHÔNG PHẢI LỖI. c123 chỉ đo K19, nhưng c121/c122 phân biệt được nhờ luật kiểu chung. |
| H12 · Từng lập luận "không dựng được bằng fixture" có đứng không? | đọc `ops/ci_provenance.py` dòng 254–280 (`ghep_buoc`), 363–384, 422–468, 470–518; `$Q`; `$S bien_the r_drop_rc_511_co_payload` | (a) 496 `a_so_nhom…`: vòng `so` chạy tới `len(job["steps"])` ≥ `len(chay)` ⇒ đứng. (b) 496 `c_gio…`: dòng 431 coi là nhất quán ⇒ đứng. (c) 511 `d`/`steps`/`a_so_buoc`/`b_ten`/`buoc_khong_ghep_duoc` ⇒ đứng; 28 ca cũ không đi qua cặp nào trong số ấy. (d) 511 sau lời ghép thứ hai: c120 đi qua `(511, tiem)` với payload 166 byte bằng fixture `vh_boc(gia_ghep=…, ghep_thu=1)`. Fixture ấy cùng loại `sua=` với K26 và E5. (e) 515 `khong_co_trong_MOI`, `len(dau) > 1` ⇒ đứng. | (a)(b)(c)(e) KHÔNG PHẢI LỖI. (d) LỖI · DT1-F1: lập luận bị phản bác bằng fixture của chính kho, và ca nợ F9 gốc c120 đi qua đúng loại khối bị loại. |
| H13 · N6(c) theo chữ có xanh trên head hợp lệ không? | `$S n6` (dòng đầu); khối đo `master nap hai lan` ở Tái lập | `N6 (c) theo chu, master so voi CHINH master: 9 ['XOA', '_KIEU_C76', '_PHAN_LOAI_C74', '_DOI_TEN_C75', 'chay_con', 'chay_con_ban_test', 'dg_workflow', 'DG_YAML', 'VH_KQ']`. Lý do từng tên: `('XOA', 'so co kieu: object')`, `('chay_con', '__defaults__')`, `('VH_KQ', 'getsource ném OSError')`, … Head hợp lệ: `(b) vi pham: [] \| (c) so ten bao doi: 9`. | LỖI · DT1-F6. N6 đỏ theo cấu tạo. |
| H14 · N6(b)+(c) có chặn mọi cách dòng thêm sửa tên cũ không? | `$S n6` | 14 dạng H7: dạng 1–7 đỏ ở (b); 13/14 có tên cũ bị báo NGOÀI 9 tên đỏ giả (ví dụ `H7.8 walrus -> (b) vi pham: [] \| (c) tru do gia: ['vh_tt']`). Riêng `H7.14 … (c) tru do gia: []`, vì đích `_KIEU_C76` đã đỏ giả sẵn. Bốn dạng mới: `R1 setattr phuong thuc lop cu (RestGia._trang)`, `R2 __kwdefaults__ cua ham cu (g1)`, `R3 __code__ cua ham cu, giu so dong (vh_rut)`, `R4 thuoc tinh mo-dun dung chung (yaml.safe_dump)`, mỗi dạng `(b) vi pham: [] \| (c) tru do gia: []`. `R5 CA.update(...)` cũng `[]` ở (c), nhưng nó thuộc N6(a). | LỖI · DT1-F7. |
| H15 · §10 và luật dừng có khớp bản ghi và Q3/Q4 không? | `$S lop` (`git show origin/ops/wp1761-spec-r1:…/verdict_lop/dac_ta-{1,2,3}.json`); `gh api …/issues/comments/7831143937` | `dac_ta-1 … changes_requested`, tám lớp có finding; `dac_ta-2 … approve`; `dac_ta-3 … changes_requested`, bốn lớp. Cộng dồn từ số vào wp1761 (2/1/0) cho cuối wp1761 = 4,4,4,3,3,3,2,1,1, đúng cột "Cuối wp1761". Mục sổ #1761: `ket_qua: "tach (Q3 muc 2): wp1761 dung…"`. | KHÔNG PHẢI LỖI |
| H16 · CHỈ THÊM có thi công được không, và có dưới trần kích thước không? | `awk` dòng 3330–3333, 4733–4736, 5228–5238; ruff F trên tệp và qua stdin từ `git show origin/master:…`; đếm dòng mô phỏng | Dòng cuối của `DOT_BIEN` (3331) và của `VH_DAU_GIET` (4734) đều có dấu phẩy; `)` ở 3332, `}` ở 4735. Ca cuối là `@ca` c120 (5228–5235), khối `main` ở 5237. `All checks passed!` ×2, rc 0. Mã mô phỏng chín ca, bảng và helper: 218 dòng khác rỗng (gồm cả truy vết), chưa kể 80 dòng `DOT_BIEN`/`VH_DAU_GIET`. | KHÔNG PHẢI LỖI. Riêng N6 không đạt được (H13). Kích thước ước ≈ 300 dòng, dưới trần 450. |
| H17 · Nền N1 và N3 có chạy được không? | `(cd cay-kho && time python3 -B ops/ci_provenance_test.py --vh-dau-giet)`; `time CI_PROVENANCE_KHONG_DOT_BIEN=1 python3 -B ops/ci_provenance_test.py` | `VH_DAU_GIET: 120/120 dung chot va dung gia tri`, rc 0, `real 1m46.693s`. Bộ nhẹ: xem ĐO LẠI LỜI KHAI (N3). | KHÔNG PHẢI LỖI. Bộ đủ đột biến của N3 chưa chạy; §11 đã ghi thời lượng là `chua_do_duoc`. |
| H18 · `ai-dang-giu`, PR, Issue, comment dẫn ở §1 có khớp không? | `python3 -B ops/lease_publish.py ai-dang-giu ops/ci_provenance_test.py`; `gh api` năm comment và Issue #1766 | `NGƯỜI_GIỮ 0: không có`, rc 0. Năm comment tồn tại, đúng Issue, nội dung như dẫn. Thân Issue #1766 bằng ISSUE-1766.md (so các dòng khác rỗng). | KHÔNG PHẢI LỖI |

### Nghiệm thu N1–N7: phép đo làm đỏ, chạy được, mơ hồ

| mục | phép đo làm ĐỎ | chạy được | mơ hồ |
|---|---|---|---|
| N1 | Đột biến sống; chết sai thẻ hay sai giá trị; chết rc 4; thiếu đột biến; cặp lệch khối; ca đích là ca cũ | Có. Nền 120/120, rc 0, 1m47 (H17). Mô phỏng: 40/40 chết rc 3 đúng thẻ (H2). | Đạt được theo chữ. Nhưng N1 chỉ ghim độ phủ ở đúng 40 phản chứng, nên không chặn được các trục ở DT1-F1…F5. Đặc tả không nêu quy ước ghép tên đột biến với `ten`; chữ giống wp1689/wp1761, nên không lập finding. |
| N2 | Hai giá trị F3 bằng nhau | Có. Mô phỏng cho hai giá trị khác nhau. | Không |
| N3 | Một ca đỏ, hoặc một đột biến cũ hay mới đổi màu | Có. Bộ nhẹ trên master xanh (ĐO LẠI LỜI KHAI). Bộ đủ chưa đo (§11). | Không |
| N4 | `numstat` có cột xoá > 0, hoặc một tệp khác đổi | Có | Không. Gán lại tên cũ bằng dòng thêm thuộc N6. |
| N5 | Delta lỗi F > 0 | Có. Nền 0 (H16). | Không |
| N6 | (a) thêm hay đổi mục của sáu bảng; (b) câu lệnh cấp đầu mới ngoài danh sách cho phép; (c) tên cũ đổi giá trị sau khi nạp | (a), (b) có. (c) theo chữ ĐỎ trên mọi head, kể cả head ≡ master (DT1-F6), nên N6 không đạt được. | (c) dùng "phép so có kiểu của c126" và `__defaults__` trên đối tượng chỉ bằng nhau theo danh tính; `getsource` không áp được cho `namedtuple`. Cách so GIÁ TRỊ hàm của `CA` ở (a) không nêu. (b)+(c) sót bốn dạng (DT1-F7). |
| N7 | Nền lệch bảng §6.2 | Có. 40 × 28 khớp (ĐO LẠI LỜI KHAI). | Không. Câu "Chín ca mới chưa tồn tại nên N1, N2, N6 đỏ trên nền" đúng. |

Ghi chú thi công. Ba điểm sau không lập finding. Hai điểm đầu bị phép đo lại bắt buộc ở §6.1 bắt ("Executor đo lại mọi bảng … lệch thì dừng và báo"); điểm thứ ba thì N1 bắt, vì `on_key_true_to_1` sẽ sống:

- **K6.** `ST_THUA` chỉ được tả bằng lời và phải dựng lại `b()` lồng trong `vh`. Reviewer dựng theo lời (đủ sáu bước, thêm `Run echo them` số 4) và đo ra đúng `(496, a_so_buoc_rest_khac_so_buoc_yaml)`.
- **G và H.** Bảng không ghi dòng CLI. Dòng suy được từ dòng trả và `job=1 buoc=3`.
- **c126.** Viết `wf_them={"on": …}` thì `safe_dump` ghi `'on':` trong nháy, và đọc lại ra chuỗi chứ không ra `True`. Chữ "(YAML đọc thành True)" buộc truyền khoá `True`.

## ĐO LẠI LỜI KHAI

| lời khai trong SPEC.md | lệnh | output | kết quả |
|---|---|---|---|
| SPEC.md là blob của `cfa9149` trên `ops/wp1766-spec-r1`; PR #1768 draft | `sha256sum SPEC.md`; `git show cfa9149…:ops/specs/wp1766.md \| sha256sum`; `git log origin/master..origin/ops/wp1766-spec-r1`; `gh api …/pulls/1768` | Cả hai cho `ba1f6b0c…dac1`; nhánh có đúng một commit `cfa91494…` cha `0f784131…`; `draft: true`, head `cfa91494…`, một tệp +440/−0 | KHỚP |
| base `origin/master` = `0f784131…` | `git rev-parse HEAD origin/master`; `merge-base` với nhánh | Cả ba cho `0f784131b83d3d4e15b47ffed9690677773d1beb`; clone không shallow | KHỚP |
| Blob `ops/ci_provenance.py` `a474685…`, `ops/ci_provenance_test.py` `154861da…` | `git rev-parse origin/master:<tệp>`; `git hash-object` | `a474685e584373f5d95602674c61ab9d3f73ddb1`, `154861da11e6bdfbef655e71fefdb4c9fabeccf9` | KHỚP |
| `ai-dang-giu` ⇒ `NGƯỜI_GIỮ 0` | H18 | `NGƯỜI_GIỮ 0: không có`, rc 0 | KHỚP |
| Dòng khai `tran_loi_goi_codex: ADR-0055@d2e3052…`, đo theo luật ADR-0055 | đếm dòng bắt đầu bằng token và dòng khớp trọn; `cat-file -e L:<adr>`, `cat-file -e L^1:<adr>`, `rev-list --first-parent origin/master \| grep -qx L` | 1 dòng, khớp trọn; rc 0 / 128 / 0; `d2e3052d4` là `Merge pull request #926 … wp919-g1-claude`; 0 dòng khai `ADR-0052` | KHỚP. Dòng khai hợp lệ; Q2 của ADR-0069 hạ trần xuống 5. |
| Dòng khai `tran_kich_thuoc_sensitive: ADR-0053@8ab1007…` | như trên | 1 dòng, khớp trọn; rc 0 / 128 / 0; `8ab100793` là `Merge pull request #791 … wp782-g5-claude` | KHỚP: trần 6 tệp / 450 dòng thêm |
| `tran_dung_som: ADR-0069` (Q1) | `grep -cx`; `grep -c '^tran_dung_som: ADR-0069'` | đúng chữ, 1 dòng, ở dòng 6 | KHỚP |
| Áp ADR-0060 dù không có dòng `dieu_kien_merge` | `grep -c '^dieu_kien_merge'`; ADR-0062 N1 | 0 dòng; ADR-0062 N1 cho ADR-0060 làm luật mặc định | KHỚP |
| `review_class: sensitive` | `_tinh_lop_tu_write_set(['ops/ci_provenance_test.py'])` của `ops/lease_publish.py` | `sensitive` | KHỚP |
| §1: mục sổ tách #1761 `7831143937`; lời chủ kho #1689 `7665348596`; lời miễn #1691 `7689500266`; ma/1 #1689 `7665327634`; bản chiếu `dac_ta/1` #1761 `7829610619` | `gh api …/issues/comments/<id>`; `sha256sum VERDICT-WP1689-MA-1.md` | `7831143937`: `uy_quyen_quyet_dinh.v1`, `loai: khac`, `packet: wp1761`, `revision: 3`, `ket_qua: "tach (Q3 muc 2)…"`. `7665348596`: lời miễn 9 P3 trên `6ca06bf`. `7689500266`: `mien_p3: 6ca06bf… WP1689-R1-F1,…,F9`. `7665327634`: sha256 `2a57158f…`, bằng tệp ở đây. `7829610619`: verdict `dac_ta/1` của r1 | KHỚP |
| §1: hồ sơ wp1761 (r3 ở `310037d`, verdict ở `344b0bb`, ba bản ghi `verdict_lop`) | `git show 310037d:…/wp1761.md \| cmp - SPEC-WP1761-R3.md`; `cmp` hai verdict với `344b0bb`; `git ls-tree` nhánh | Ba `cmp` bằng nhau; nhánh có `verdict/dac_ta-{2,3}.md` và `verdict_lop/dac_ta-{1,2,3}.json` | KHỚP |
| ISSUE-1766.md là thân Issue #1766 | `gh api …/issues/1766`; so các dòng khác rỗng | trùng nội dung; Issue `open`, chưa nhãn | KHỚP |
| K: 14 dòng `return ra(` (480–518) và nhánh `else` của `thu` (679–680); bốn dòng nhận lý do từ biến | `grep -n "return ra("`; đọc dòng 496, 511, 515, 677–680 | `480 484 488 491 496 499 501 503 509 511 513 515 517 518`; dòng 680 dựng `khoi_van_hanh(*van_hanh) \| {…}` với bốn lý do chọn ở 677–678 | KHỚP |
| Bảng K 27 dòng (dòng, lý do, fixture, trạng thái, rc, byte, CLI `job`/`buoc`) | `$S bang` (truy vết dòng trả, bộ ba, byte, băm, dòng CLI) | `K so dong lech bang SPEC: 0 / 27`, ví dụ `K K6 496 KHOP ([496], ('not_measured', 'a_so_buoc_rest_khac_so_buoc_yaml', None), 0, True, True, True)`, `K K26 680 KHOP ([680], ('not_measured', 'tap_jobs_khong_du', None), …)` | KHỚP |
| "Mọi khối có khoá `rc_suy_tu_conclusion`"; "ở mọi khối có byte > 0, `payload.sha256` bằng băm của byte tệp; 33 byte của K22 là ba dòng `pl` nối LF; 166 byte là `VH_BYTE`" | `$S bang` | `K/G/H thieu khoa rc_suy_tu_conclusion: []`; cột băm và byte của K12, K19–K23 cho `True, True` | KHỚP |
| "Lý do không dựng được bằng fixture" (năm mục) | H12 | Bốn mục đứng. Mục "511 sau lời ghép thứ hai … Ngoài K" dựng được bằng fixture tiêm của c120 (`(511, tiem)`, payload 166 byte), mà c120 là ca nợ F9 gốc | LỆCH (một mục). Xem DT1-F1. |
| G: 40 ô; dòng trả theo J × L; rc 0 với L1, L2 và `None` với L3, L4; byte 166/33 | `$S bang` | `G so o lech SPEC: 0 / 40` | KHỚP |
| H: dòng 509, `failed/job_khong_success`, rc `None`, 0 byte, không payload | `$S bang` | `H [509] ('failed', 'job_khong_success', None) byte 0 payload None \| KHOP: True` | KHỚP |
| E3: 8 lời gọi có thứ tự, trên `vh()` và `n89_vh_giau` | `$S bang` | `E3 mac_dinh passed 8 == bang E3: True`; `E3 giau passed 8 == bang E3: True` | KHỚP |
| E4: K1–K8 với job `failure`/`cancelled` cho `(not_measured, <lý do>, None)` | `$S bang` | `E4 K1-K8 x (success + 6 LOI_JOB) lech: []` | KHỚP |
| E4: "lý do bậc 1 của D9 (trả trước kiểm job lỗi): đúng tám loại khối K1–K8" | `$S bang` (dòng `E4 ngoai (bac 2)`); đọc dòng 497–508 | K9 (499), K10 (501), K11 (503) cũng trả trước kiểm job lỗi ở dòng 508, và giữ bộ ba của mình với `failure`/`cancelled` | LỆCH: 11 loại trả trước kiểm job lỗi, 8 trong số ấy là bậc 1. Xem DT1-F2. |
| E5: năm hình cho `(not_measured, "tiem", None)`; cặp đích `("canh", 1)` | `$S bang` | 5 dòng `E5 loi ghep … ('not_measured', 'tiem', None)`; `E5 ghep that tren song sinh (hai loi ghep cua _vh_log): [[('canh', 0), ('canh', 1)], [('canh', 0), ('canh', 1)]]` | KHỚP |
| Khối YAML: 40 mục; mỗi `neo` một lần; `replace` bằng bản sao; sinh bằng `safe_dump`; 22 mục r3 + 10 `h_*` (`dac_ta/2`) + 8 `h3_*` (`dac_ta/3`), chép nguyên văn | `$S yaml` (tự trích khối tái lập hai verdict, nạp bảng `BIEN_THE` của chúng) | `muc 40 {'F1': 6, 'F2': 5, 'F3': 2, 'F4': 10, 'F5': 5, 'F6': 1, 'F7': 2, 'F8': 2, 'F9': 7}`; `neo 1 lan va replace == ban sao: 40 / 40 []`; `tep phan-chung == ten: True 40`; `safe_dump round-trip: True`; `22 muc r3 nguyen van trong khoi: True`; `muc h_* … 10 … True` (ba `h_*` của `dac_ta/2` không vào: `h_guess_ghep0`, `h_tier1_lech_d_job_cancelled`, `h_tier1_ma_tran_cancelled`); `muc h3_* … 8 … True` | KHỚP |
| Biểu diễn năm nợ đo bằng tiêm (F2 sai KIỂU; F3 chung 16 ký tự đầu; F5 lời gọi thừa, kể cả khung lồng; F6 `True` → `1`; F9 thiếu khoá) | `$S n7`; `$S phan_chung` | Mỗi bản sinh đúng triệu chứng của ma/1 trên ca cũ (bảng N7 dưới) và chết rc 3 ở ca mới (H2) | KHỚP |
| N7: bảng nền 40 phản chứng × 28 ca | `$S n7` (40 bản trong tiến trình) | `N7 __goc__ {0: 28} []`. Dòng 1 SPEC: 26 bản `{0: 28} []` (tập tên trùng). `h_bam_passed` c93, c98 rc 3. `hash_int`/`hash_dict` `{0: 27, 4: 1}` ở c115. `hash_prefix_0/1` `{0: 27, 3: 1}`, cùng `<177#5b00d30fd4> [c115.1]`. `extra_join_env`, `extra_do_two`, `v_join_env_genexpr` c107/c108 rc 3. `extra_join_no_job` c107/c108/c118/c120 rc 4 `KeyError: 'canh'`. `drop_rc_key` c93/c94 rc 3; c100/c103/c106/c114/c119/c120 rc 4. `v_drop_rc_buoc_loi`, `h_drop_rc_job_null` c100/c114 rc 4. `h_drop_rc_chua_xong` c100 rc 4. `h3_drop_rc_511_che_do` c106 rc 4 | KHỚP (40/40 dòng) |
| N3 nền: bộ nhẹ trên master | `CI_PROVENANCE_KHONG_DOT_BIEN=1 python3 -B ops/ci_provenance_test.py` | `CA: 120/120 dat`, `DOT BIEN: 644 muc CHE DO NHE — do khi diff cham vung`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`, rc 0, `real 4m35.638s`; cây sạch sau lượt chạy | KHỚP |
| §6.3: chín ca rc 0 trên sản phẩm không đột biến; 40 đột biến chết đúng ca | H2 | 9/9 xanh; 40/40 chết rc 3 đúng thẻ | KHỚP |
| §7: ước 330–440 dòng thêm, dưới trần `sensitive` | đọc §7; dòng khai ADR-0053; đếm mã mô phỏng | 440 < 450, 1 tệp < 6. Mô phỏng 218 dòng + 80 dòng bảng đột biến | KHÔNG ĐO ĐƯỢC (là ước lượng), nhưng hợp lý |
| §10: số đếm cuối wp1761 và số vào wp1766 | H15 | Cuối wp1761: 4, 4, 4, 3, 3, 3, 2, 1, 1. Vào: 2 cho bảy lớp có từ hai lần trở lên, 1 cho hai lớp còn lại | KHỚP |
| Write set một tệp; ngoài phạm vi; `luat_dung`; E2 | đọc §4, §5, §8; ADR-0060 M1/M9; bảng E của ADR-0067 | Khớp ISSUE mục 1. M9 áp vì diff mã chạm `ops/**/*.py`. Câu hỏi miễn P3 là E2: cổng K5 đòi dòng `mien_p3: <h> …` của chủ kho (`.claude/dev/packet_loop.py` dòng 3897–3899), và hàng "Miễn P3 còn mở" của bảng chuyển tiếp ADR-0067 chưa có hiệu lực | KHỚP |

## FINDING

### WP1766-DT1-F1 · P2 · `conclusion-khong-chung-minh-rc`

**Vị trí:** SPEC.md dòng 62–96 (bảng K), 101–111 (mục "Lý do không dựng được", riêng dòng 108–109), 113–122 (G, H), 132–135 (E5), 352–354 (c128, c129).

**Vấn đề:**

- c129 lặp 27 loại khối của K, 40 ô G và khối H. Nhưng mỗi loại của K chỉ có MỘT fixture, và fixture ấy ghim các trục khác. Các dòng bậc 1 (480–496) và bậc 2 (499–503) trả trước kiểm job lỗi, nên chạy với MỌI kết luận job, mà K chỉ đo chúng với `success`. Dòng 511 chạy với mọi J ngoài `LOI_JOB`, mà K chỉ đo `success` (và `None` ở K16).
- Ở dòng 509, khối mang lý do `job_khong_success` cho dù bằng chứng log là gì. Biến `hong` (bảy giá trị, gồm `None`) không hiện trong khối, nhưng một đột biến ĐẶT Ở DÒNG 509 thấy được nó. G chỉ có `hong = None`, H chỉ có `che_do_khong_xac_dinh`.
- Khối cuối cùng còn nhận các trường mức `thu` ở dòng 684–685 (`bon_moc`, `du_bon_moc`, `ly_do_bo`). Mọi ô K/G/H đều ở cùng một trạng thái mức `thu`.
- Bốn biến thể một điều kiện, cùng độ mịn với `h3_drop_rc_511_che_do` hay `v_neutral_hash`, bỏ khoá `rc_suy_tu_conclusion` mà xanh trên CẢ chín ca theo chữ lẫn 28/28 ca cũ:
  - `r_drop_rc_499_job_loi`: dòng 499, khi `job.get("conclusion") in LOI_JOB`;
  - `r_drop_rc_511_neutral`: dòng 511, khi J = `neutral`;
  - `r_drop_rc_509_teardown`: dòng 509, khi `hong == "bien_teardown_khong_khop"`;
  - `r_drop_rc_wd_lech`: dòng 685 của `thu`, khi `lech` (lệch attempt Workflow definition).
- Hai biến thể đặt đúng HÌNH của hai ca nợ F9 gốc. Ở cả hai, c129 xanh và ca cũ chết rc 4 `KeyError: 'rc_suy_tu_conclusion'`, tức nguyên văn triệu chứng của nợ F9 trên chính ca của nó:
  - `r_drop_rc_491_job_loi`: hình c119, tức 491 × job lỗi;
  - `r_drop_rc_511_co_payload`: hình c120, tức 511 có payload, dựng bằng fixture tiêm.
- Lập luận ở dòng 108–109 ("511 sau lời ghép thứ hai … chỉ dựng được bằng tiêm … Ngoài K") bị phản bác bằng fixture. `vh_boc(gia_ghep=(…), ghep_thu=1)` của c120 dựng được đúng loại khối ấy (H3 thấy c120 đi qua `(511, tiem)` với payload 166 byte). Fixture ấy cùng loại `sua=` mà K26 và E5 dùng. Loại khối bị loại khỏi K vì thế chính là hình của một ca nợ F9.
- F8, cùng lớp: c128 lặp năm hình E5 trên fixture mặc định, job `success`. `r_guess_job_loi` đoán rc 0 ở lời ghép thứ hai khi job thuộc `LOI_JOB`, và xanh trên chín ca và 28/28. Cùng độ mịn với `v_guess_if_present`.

**Tái hiện:** chạy `python3 -B "$S" bien_the --ca-ca r_drop_rc_509_teardown r_drop_rc_499_job_loi r_drop_rc_511_neutral r_drop_rc_wd_lech r_drop_rc_491_job_loi r_drop_rc_511_co_payload r_guess_job_loi`, rồi `python3 -B "$Q"`.

```
BIEN_THE F9 r_drop_rc_509_teardown | truc: lý do log ẩn (hong) ở dòng 509 | [('c121', 0, None), …, ('c129', 0, None)]
    doi chung goc / bien the: (True, ('failed', 'job_khong_success')) / (False, ('failed', 'job_khong_success'))
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F9 r_drop_rc_499_job_loi | … | [… ('c129', 0, None)]   (True, ('not_measured', 'buoc_chua_xong')) / (False, …)   ({0: 28}, [])
BIEN_THE F9 r_drop_rc_511_neutral | … | [… ('c129', 0, None)]   (True, ('not_measured', 'che_do_khong_xac_dinh')) / (False, …)   ({0: 28}, [])
BIEN_THE F9 r_drop_rc_wd_lech | … | [… ('c129', 0, None)]       (True, ('passed', None)) / (False, ('passed', None))   ({0: 28}, [])
BIEN_THE F9 r_drop_rc_491_job_loi | … | [… ('c129', 0, None)]   28 ca c93-c120: ({0: 27, 4: 1}, [('c119', 4, "HONG:c119_wp1689_f5_ngoai_danh_sach_va_job_loi:KeyError: 'rc_suy_tu_conclusion'")])
BIEN_THE F9 r_drop_rc_511_co_payload | … | [… ('c129', 0, None)] 28 ca c93-c120: ({0: 27, 4: 1}, [('c120', 4, "HONG:c120_wp1689_f6_suy_rc_khi_ghep_hong:KeyError: 'rc_suy_tu_conclusion'")])
BIEN_THE F8 r_guess_job_loi | … | [… ('c128', 0, None), …]      ('failed', 'job_khong_success', None) / ('failed', 'job_khong_success', 0)   ({0: 28}, [])
LOAI 491 khong_co_trong_BUOC_VAN_HANH | ca: ['c105', 'c119', 'c94', 'c95'] | … ('not_measured', None, False, 'failure', '-') …
LOAI 509 job_khong_success | ca: ['c100', 'c115'] | … ('failed', None, False, 'failure', 'a_so_nhom_khac_so_buoc_rest_chay')]
LOAI 511 tiem | ca: ['c108', 'c120'] | … ('not_measured', None, True, 'success', 'tiem')]
```

**Đề xuất sửa** (vá theo lớp: một thay đổi cho c129 và c128):

- c129 lặp tích K1–K18 × 10 giá trị J của G, kỳ vọng viết tay theo luật D9:
  - K1–K11 giữ bộ ba của mình với mọi J;
  - K13–K18 với J ∉ `LOI_JOB` giữ dòng 511 và lý do; với J ∈ `LOI_JOB` thành 509 `failed/job_khong_success`, rc `None`, 0 byte.

  Vế sau tự phủ trục `hong` ở 509: sáu lý do log × sáu `LOI_JOB`. K19–K23 đã có G. K24–K27 giữ nguyên.
- c129 thêm ba fixture mức `thu`: `n89_wd(1, 2)`, `n89_wd(2, 2)` và một fixture REST run khai `run_attempt` khác `--attempt`. Thêm fixture tiêm của c120, tức 511 có payload.
- Bỏ chữ "Ngoài K" ở dòng 108–109, hoặc giữ nhưng ghi rõ loại khối ấy là hình của c120.
- c128 lặp năm hình E5 × J ∈ {`success`, `None`, `failure`} (hay đủ 10).
- Giữ luật "không truy cập khoá trước chốt" của c129 cho mọi ô mới. Đo được: mỗi `vh()` khoảng 0,1 s, nên khoảng 250 ô thêm chừng 25 s cho mỗi ca.
- Không thêm phản chứng bắt buộc. Các `r_*` ở trên là phép đo để nghiệm thu bản vá.

### WP1766-DT1-F2 · P2 · `thu-tu-uu-tien-d9-thieu-doi-chung`

**Vị trí:** SPEC.md dòng 129–130 (E4), 350–351 (c127).

**Vấn đề:**

- Bảng ưu tiên D9 có hai bậc đứng trước kiểm job lỗi (dòng 508): bậc 1 (định danh, 480–496) và bậc 2 (kết luận REST của bước, 499–503). Đặc tả tự định nghĩa E4 là "(trả trước kiểm job lỗi)", rồi khai "đúng tám loại khối K1–K8". Đo được 11: K9 (499), K10 (501), K11 (503) cũng trả trước dòng 508, và giữ bộ ba của mình với `failure`/`cancelled`.
- c127 chỉ lặp K1–K8 × sáu `LOI_JOB`. Ca cũ duy nhất ghép bậc 2 với job lỗi là c114.1, và nó chỉ dùng `failure`. Đây đúng hình của nợ F7 (c119 chỉ ghép bậc 1 với `failure`), nay ở cặp bậc 2/bậc 3.
- Ba biến thể đảo ưu tiên chỉ khi job `cancelled` xanh trên chín ca theo chữ và 28/28 ca cũ: `r_tier2_499_cancelled`, `r_tier2_501_cancelled`, `r_tier2_503_cancelled`. Mỗi bản ra `('failed', 'job_khong_success', None)` thay cho bộ ba bậc 2. Độ mịn bằng `v_tier1_khong_duy_nhat_cancelled` và `cancelled_tier`: một dòng trả, một điều kiện `cancelled`.

**Tái hiện:** chạy `python3 -B "$S" bang | grep 'E4 ngoai'`, rồi `python3 -B "$S" bien_the --ca-ca r_tier2_499_cancelled r_tier2_501_cancelled r_tier2_503_cancelled`.

```
E4 ngoai (bac 2) K9 499 [('failure', ('not_measured', 'buoc_chua_xong', None)), ('cancelled', ('not_measured', 'buoc_chua_xong', None))]
E4 ngoai (bac 2) K10 501 [('failure', ('skipped', None, None)), ('cancelled', ('skipped', None, None))]
E4 ngoai (bac 2) K11 503 [('failure', ('failed', 'buoc_khong_success', None)), ('cancelled', ('failed', 'buoc_khong_success', None))]
BIEN_THE F7 r_tier2_501_cancelled | truc: bậc 2 (501) × LOI_JOB | [('c121', 0, None), …, ('c127', 0, None), …, ('c129', 0, None)]
    doi chung goc / bien the: ('skipped', None, None) / ('failed', 'job_khong_success', None)
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F7 r_tier2_503_cancelled | … ('failed', 'buoc_khong_success', None) / ('failed', 'job_khong_success', None)   ({0: 28}, [])
BIEN_THE F7 r_tier2_499_cancelled | … ('not_measured', 'buoc_chua_xong', None) / ('failed', 'job_khong_success', None)   ({0: 28}, [])
```

**Đề xuất sửa:**

- c127 lặp K1–K11 × sáu `LOI_JOB`, kỳ vọng là bộ ba của chính loại khối: K9 `(not_measured, buoc_chua_xong, None)`, K10 `(skipped, None, None)`, K11 `(failed, buoc_khong_success, None)`.
- Sửa chữ E4: "trả trước kiểm job lỗi" là 11 loại, trong đó tám loại là bậc 1.
- Không thêm phản chứng bắt buộc.

### WP1766-DT1-F3 · P2 · `song-sinh-khong-kiem-ngu-canh`

**Vị trí:** SPEC.md dòng 124–127 (E3), 341–349 (c125, c126).

**Vấn đề:**

- c125 so nhật ký lời gọi đường cũ trên hai fixture (`vh()`, `n89_vh_giau`). c126 so workflow đường cũ nhận trên một fixture. Cả ba đều job `success`, song sinh `passed`, dòng trả 518.
- Đường song sinh (`_vh_log`, dòng 504) chạy cho MỌI khối qua được dòng 503, tức mọi ô G, kể cả job lỗi, job null, song sinh `failed`/`not_measured`/rỗng. Một lời gọi thừa hay một workflow mất ngữ cảnh chỉ ở các trạng thái ấy không fixture nào của c125/c126 thấy.
- Ba biến thể xanh trên chín ca theo chữ và 28/28 ca cũ:
  - `r_extra_join_env_job_loi` (F5): `extra_join_env` chỉ khi job thuộc `LOI_JOB`;
  - `r_extra_do_twin_nm` (F5): lời đo thừa mang workflow bỏ `permissions`, chỉ khi song sinh `not_measured`;
  - `r_on_key_job_loi` (F6): `on_key_true_to_1` chỉ khi job thuộc `LOI_JOB`.

  Độ mịn bằng `v_join_env_genexpr_giau`: một điều kiện trên đầu vào.
- Đã đo: trên CẢ 40 ô G, danh sách (khung, hàm) bằng đúng bảng E3 (8 lời gọi, cùng thứ tự). c125/c126 vì thế lặp được G mà không cần bảng lời gọi mới. Chỉ kỳ vọng workflow viết tay đổi theo L: L4 thêm `env` mức job vào cả bản gốc lẫn song sinh.

**Tái hiện:** chạy `python3 -B "$S" bien_the --ca-ca r_extra_join_env_job_loi r_extra_do_twin_nm r_on_key_job_loi`, rồi khối đo E3 × G ở mục Tái lập.

```
BIEN_THE F5 r_extra_join_env_job_loi | truc: kết luận job ở đường song sinh | [('c121', 0, None), …, ('c125', 0, None), …]
    doi chung goc / bien the: (8, (), ['str'], ('failed', 'job_khong_success')) / (9, (), ['str'], ('failed', 'job_khong_success'))
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F5 r_extra_do_twin_nm | … (8, (), ['str'], ('not_measured', 'che_do_khong_xac_dinh')) / (9, …)   ({0: 28}, [])
BIEN_THE F6 r_on_key_job_loi | … (8, (), ['bool', 'str'], ('failed', 'job_khong_success')) / (8, (), ['bool', 'int', 'str'], …)   ({0: 28}, [])
E3 tren 40 o G + H: khop 40 / 41 | lech: [('H', 6)]
```

**Đề xuất sửa:**

- c125 lặp 40 ô G cộng fixture giàu. Vế (a) so với bảng E3 ở mọi ô. Vế (b) so với workflow viết tay theo L: L1–L3 như hiện tại, L4 thêm `{"env": {"CI_DANG_KY_X": "1"}}` mức job.
- c126 lặp 40 ô G, mỗi ô thêm khoá gốc `True`.
- Không thêm phản chứng bắt buộc.

### WP1766-DT1-F4 · P2 · `phep-kiem-buoc-thieu-quan-sat-dau-ra`

**Vị trí:** SPEC.md dòng 62–66 (cột CLI), 113–122 (G, H không có cột CLI), 339–340 (c124).

**Vấn đề:**

- Dòng CLI được in ở `main` (dòng 1121–1123) từ các trường của khối CUỐI. Khối cuối gồm các trường mức `thu` (`bon_moc`, `du_bon_moc`, `ly_do_bo`, `attempt`), ngoài phần `do_buoc_van_hanh` dựng.
- Mọi ô K/G/H có `ly_do_bo = None`, mốc `run = passed`, `du_bon_moc = false` và `attempt = 1`. `du_bon_moc = true` và `attempt = 2` đã có c116 bắt; `ly_do_bo` và mốc `run` thì không ca nào bắt.
- Hai biến thể một điều kiện, cùng độ mịn `v_dup_che_do`, in dòng CLI thứ hai và xanh trên chín ca theo chữ và 28/28 ca cũ:
  - `r_dup_ly_do_bo`, khi `ly_do_bo == "wd_khac_attempt"`. c102.1 dựng đúng trạng thái này nhưng không đọc stdout.
  - `r_dup_run_khong_passed`, khi `bon_moc["run"] != "passed"`.
- Phụ (diễn đạt): G và H không có cột CLI, trong khi c124 so "nguyên dòng với dòng viết tay (… job/buoc của bảng)".

**Tái hiện:** chạy `python3 -B "$S" bien_the --ca-ca r_dup_ly_do_bo r_dup_run_khong_passed`.

```
BIEN_THE F4 r_dup_ly_do_bo | truc: ly_do_bo của khối | [('c121', 0, None), …, ('c124', 0, None), …, ('c129', 0, None)]
    doi chung goc / bien the: (1, ('passed', None), 'wd_khac_attempt', 'passed') / (2, ('passed', None), 'wd_khac_attempt', 'passed')
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F4 r_dup_run_khong_passed | truc: mốc run của khối | […, ('c124', 0, None), …]
    doi chung goc / bien the: (1, ('passed', None), None, 'failed') / (2, ('passed', None), None, 'failed')
    28 ca c93-c120: ({0: 28}, [])
```

**Đề xuất sửa:**

- c124 lặp thêm `n89_wd(1, 2)` (dòng `… attempt=2 … du_bon_moc=false`), `n89_wd(2, 2)` và một fixture mốc `run` hỏng, mỗi fixture một dòng CLI viết tay. Cùng tích K × J của DT1-F1 nếu áp chung.
- Ghi đơn vị liệt kê của c124 là "mọi trường của khối mà `main` đọc", không chỉ (dòng, lý do).
- Ghi tường minh dòng CLI của G và H: `job=1 buoc=3`, trạng thái theo dòng trả.
- Không thêm phản chứng bắt buộc.

### WP1766-DT1-F5 · P2 · `bien-payload-khong-neo`

**Vị trí:** SPEC.md dòng 113–119 (trục L của G), 334–336 (c121, c122).

**Vấn đề:**

- Khối ghi `payload.so_dong` và `payload.so_nhom_con` (dòng 462–463), và hai ca cũ riêng đo hai hình ấy: c98 (nhóm con) và c103.2 (payload rỗng). Nhưng cả bốn fixture L của G cùng một hình: ba dòng, không nhóm con.
- Hai biến thể một điều kiện, cùng độ mịn `timed_out_hash`, xanh trên chín ca theo chữ và 28/28 ca cũ:
  - `r_bam_509_nhom_con` (F1): băm của tệp rỗng ở dòng 509, khi payload có nhóm con;
  - `r_int_517_rong` (F2): `sha256 = 1` ở dòng 517, khi payload 0 dòng. c103.2 đi qua đúng ô này nhưng không so băm.
- Lưu ý: trên payload rỗng, băm của tệp rỗng là băm ĐÚNG. Vì vậy phản chứng F1 của danh sách đóng không phân biệt được ô ấy; G cần ô rỗng cho F2 và cho biến thể F1 công bố giá trị khác.

**Tái hiện:** chạy `python3 -B "$S" bien_the --ca-ca r_bam_509_nhom_con r_int_517_rong`.

```
BIEN_THE F1 r_bam_509_nhom_con | truc: payload có nhóm con | [('c121', 0, None), ('c122', 0, None), …]
    doi chung goc / bien the: (145, 'bf154e83b89ba', True, ('failed', 'job_khong_success')) / (145, 'e3b0c44298fc1', False, ('failed', 'job_khong_success'))
    28 ca c93-c120: ({0: 28}, [])
BIEN_THE F2 r_int_517_rong | truc: payload rỗng (0 dòng) | [('c121', 0, None), ('c122', 0, None), …]
    doi chung goc / bien the: (0, 'e3b0c44298fc1', True, ('failed', 'thieu_dau_duong')) / (0, '1', False, ('failed', 'thieu_dau_duong'))
    28 ca c93-c120: ({0: 28}, [])
```

**Đề xuất sửa:**

- Trục L của G thêm hai fixture, thành 60 ô; byte viết tay, luật kiểu chung áp ở mọi ô:
  - L5: payload có nhóm con, ví dụ `pl` của c98.1;
  - L6: payload rỗng, `pl=()`.
- Không thêm phản chứng bắt buộc.

### WP1766-DT1-F6 · P2 · `chi-them-khong-chan-gan-lai-ten-cu`

**Vị trí:** SPEC.md dòng 378–383 (N6(c)).

**Vấn đề:**

- N6(c) đòi, với mọi tên cấp đầu của master: "hàm và lớp có cùng mã nguồn (`inspect.getsource`) và cùng `__defaults__`; giá trị khác bằng nhau theo phép so có kiểu của c126". Hai lần nạp tạo hai bản ĐỐI TƯỢNG khác nhau cho mọi thứ định nghĩa trong mô-đun. Phép so có kiểu của c126 so lá bằng `==`, tức so danh tính với `object()`, lớp, hàm và thực thể lỗi.
- Đo: nạp tệp test của master HAI lần, không đổi byte nào, áp (c) đúng chữ. Kết quả báo 9 tên cũ "đổi giá trị":
  - `XOA` là `object()`;
  - `_KIEU_C76`, `_PHAN_LOAI_C74`, `_DOI_TEN_C75`, `DG_YAML` chứa lớp, thực thể của mô-đun hay `XOA`;
  - `chay_con`, `chay_con_ban_test`, `dg_workflow` có `__defaults__` là hàm của mô-đun;
  - `VH_KQ` là `namedtuple`, mà `inspect.getsource` ném `OSError`.
- Vậy N6 đỏ trên MỌI head, kể cả head chỉ chèn một ca hợp lệ. Executor theo đúng chữ không thể đạt N6 mà không đi ngoài đặc tả. Protocol §3.2 nói finding cho thấy chính spec thiếu thì `blocked`.
- Về hạng. Mục 6 của PROMPT chỉ đặt sàn P2 cho trường hợp N1 không đạt. Reviewer vẫn nâng lên P2: hệ quả ở đây như N1 không đạt, vì gói không qua được nghiệm thu theo chữ trên bất kỳ head nào.

**Tái hiện:** chạy `python3 -B "$S" n6 | head -2`, rồi khối đo `master nap hai lan` ở mục Tái lập.

```
N6 (c) theo chu, master so voi CHINH master: 9 ['XOA', '_KIEU_C76', '_PHAN_LOAI_C74', '_DOI_TEN_C75', 'chay_con', 'chay_con_ban_test', 'dg_workflow', 'DG_YAML', 'VH_KQ']
N6 hop le: 1 ca @ca + helper + gan ten moi + hang chen vao 2 literal -> (b) vi pham: [] | (c) so ten bao doi: 9 | (c) tru do gia: []
master nap hai lan, ten bi (c) bao doi: 9
   ('XOA', 'so co kieu: object')   ('chay_con', '__defaults__')   ('VH_KQ', 'getsource ném OSError')   …
```

**Đề xuất sửa:**

- So bằng DẤU VÂN TAY không mang danh tính:
  - hàm: code object đệ quy (`co_code`, `co_consts`, `co_names`, `co_varnames`, không số dòng), `__defaults__`, `__kwdefaults__`, `__dict__`;
  - lớp, kể cả `namedtuple`: `vars()` đệ quy theo cùng luật;
  - giá trị: phép so có kiểu, trong đó đối tượng định nghĩa trong mô-đun so bằng `__qualname__` (hay tên gán), và `object()` canh so bằng tên gán.
- Thêm tiền điều kiện đo được: (c) phải xanh trên cặp (master, master) trước khi áp lên HEAD.
- Không thêm phản chứng bắt buộc.

### WP1766-DT1-F7 · P3 · `chi-them-khong-chan-gan-lai-ten-cu`

**Vị trí:** SPEC.md dòng 376–383 (N6(b), N6(c)), 386–388 (đột biến làm N6 đổi màu).

**Vấn đề:**

- (b) cho phép phép gán tên mới với vế phải tuỳ ý. (c) chỉ đọc `getsource`, `__defaults__` và phép so giá trị. Bốn dạng sửa tên cũ lúc nạp qua cả hai, ngoài phần đỏ giả của DT1-F6:
  - R1: `N = setattr(RestGia, '_trang', …)`. Mã nguồn lớp không đổi, phương thức đổi.
  - R2: `N = g1.__kwdefaults__.update(nen=WINDOWS)`. `g1` chỉ có mặc định từ khoá, nên `__defaults__` vẫn `None`.
  - R3: `N = setattr(vh_rut, '__code__', vh_rut.__code__.replace(co_consts=…))`. Giữ `co_firstlineno` nên `getsource` không đổi.
  - R4: `N = setattr(yaml, 'safe_dump', …)`. Mô-đun dùng chung, nên hai lần nạp thấy cùng một đối tượng.
- Câu "ĐỎ khi … một tên cũ đổi giá trị sau khi nạp" vì thế không đúng cho bốn dạng ấy.
- Dạng R5, `N = CA.update(c93_vh_duong=lambda: None)`, rơi vào N6(a) ("giữ nguyên giá trị"). Nhưng (a) không nêu cách so giá trị là hàm, nên kết quả tuỳ cách cài.
- Ghi nhận: mười ba trong mười bốn dạng H7 đỏ ngoài phần đỏ giả. H7.14 không phân biệt được, vì đích của nó, `_KIEU_C76`, đã đỏ giả sẵn.

**Tái hiện:** chạy `python3 -B "$S" n6`.

```
N6 H7.8 walrus -> (b) vi pham: [] | (c) so ten bao doi: 10 | (c) tru do gia: ['vh_tt']
N6 H7.14 phan tu chen co tac dung phu -> (b) vi pham: [] | (c) so ten bao doi: 9 | (c) tru do gia: []
N6 R1 setattr phuong thuc lop cu (RestGia._trang) -> (b) vi pham: [] | (c) so ten bao doi: 9 | (c) tru do gia: []
N6 R2 __kwdefaults__ cua ham cu (g1) -> (b) vi pham: [] | (c) so ten bao doi: 9 | (c) tru do gia: []
N6 R3 __code__ cua ham cu, giu so dong (vh_rut) -> (b) vi pham: [] | (c) so ten bao doi: 9 | (c) tru do gia: []
N6 R4 thuoc tinh mo-dun dung chung (yaml.safe_dump) -> (b) vi pham: [] | (c) so ten bao doi: 9 | (c) tru do gia: []
N6 R5 gia tri trong CA thay ham khac cung ten -> (b) vi pham: [] | (c) so ten bao doi: 9 | (c) tru do gia: []
```

**Đề xuất sửa:**

- Chung với DT1-F6: dấu vân tay của lớp gồm `vars()` (bắt R1); của hàm gồm `__kwdefaults__` (R2) và code object (R3).
- Thêm dấu vân tay `vars()` của mọi mô-đun mà master import ở cấp đầu, đo trong tiến trình nạp HEAD so với tiến trình nạp master (R4).
- (a) nêu cách so giá trị hàm của `CA`: theo cùng dấu vân tay.
- Không thêm phản chứng bắt buộc.

## Bản ghi verdict_lop.v1 · dac_ta/1

Kiểm bằng lệnh sau, chạy từ `cay-kho/` (không `--truoc`, vì Q5 cấm ở `luot` 1):

```
python3 -B .claude/dev/packet_loop.py kiem-verdict <tệp dac_ta-1.json>
```

Kết quả: `kiem-verdict HỢP LỆ: wp1766 dac_ta-1 ket_luan=changes_requested`, rc 0.

Theo Q5 ràng buộc 3, `bang_lop` chỉ gồm sáu lớp có finding ở lượt này, vì không có lượt liền trước cùng `loai`. `doi_chieu` rỗng ở `luot` 1.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1766",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "ba1f6b0cd4bfbdda079c32b2ff0ac3b67105f8f60fef50df808a5adc4620dac1",
  "luc": "2026-12-18T06:33:13Z",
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
      "muc": "P2"
    },
    {
      "id": "WP1766-DT1-F2",
      "class_slug": "thu-tu-uu-tien-d9-thieu-doi-chung",
      "muc": "P2"
    },
    {
      "id": "WP1766-DT1-F3",
      "class_slug": "song-sinh-khong-kiem-ngu-canh",
      "muc": "P2"
    },
    {
      "id": "WP1766-DT1-F4",
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "muc": "P2"
    },
    {
      "id": "WP1766-DT1-F5",
      "class_slug": "bien-payload-khong-neo",
      "muc": "P2"
    },
    {
      "id": "WP1766-DT1-F6",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "muc": "P2"
    },
    {
      "id": "WP1766-DT1-F7",
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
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
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "thu-tu-uu-tien-d9-thieu-doi-chung",
      "finding_ids": [
        "WP1766-DT1-F2"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "song-sinh-khong-kiem-ngu-canh",
      "finding_ids": [
        "WP1766-DT1-F3"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "phep-kiem-buoc-thieu-quan-sat-dau-ra",
      "finding_ids": [
        "WP1766-DT1-F4"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "bien-payload-khong-neo",
      "finding_ids": [
        "WP1766-DT1-F5"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "chi-them-khong-chan-gan-lai-ten-cu",
      "finding_ids": [
        "WP1766-DT1-F6",
        "WP1766-DT1-F7"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```

## Tái lập

Chạy từ thư mục chứa VERDICT.md (có SPEC.md, SPEC-WP1761-R3.md, VERDICT-WP1761-DAC-TA-2.md, VERDICT-WP1761-DAC-TA-3.md, `phan-chung/` và `cay-kho/`). Khối dưới trích ba script vào thư mục tạm `$D`. Chế độ `yaml` của `do_1766.py` tự trích `tai_lap_1761_r2.py` và `tai_lap_1761_r3.py` từ hai verdict wp1761 để so bảng `BIEN_THE`. Script chỉ đọc `cay-kho/`; mọi bản biến thể được ghi vào `tempfile.mkdtemp()` dưới `TMPDIR`.

Thời lượng đo được (máy 4 lõi):

- `yaml` dưới 1 giây; `bang` 19 giây; `goc` 35 giây; `phan_chung` 3 phút 42 giây; `n7` khoảng 4 phút;
- `bien_the --ca-ca` khoảng 25 phút (18 biến thể × chín ca mô phỏng và 28 ca cũ);
- `n6` 20 giây; `quet28.py` 19 giây;
- `--vh-dau-giet` 1 phút 47 giây; bộ nhẹ 4 phút 36 giây.

~~~bash
W=$(pwd); D=$(mktemp -d); export D TMPDIR=$(mktemp -d)
python3 -B - <<'EXTRACT'
import os, re
from pathlib import Path
blocks = re.findall(r'<!-- do: ([a-z_0-9]+\.py) -->\n~~~python\n(.*?)\n~~~', Path('VERDICT.md').read_text(encoding='utf-8'), re.S)
assert len(blocks) == 3, len(blocks)
for name, code in blocks:
    (Path(os.environ['D']) / name).write_text(code + '\n', encoding='utf-8')
EXTRACT
S="$D/do_1766.py"; Q="$D/quet28.py"; P="$D/phu_1766.py"
git -C cay-kho status --porcelain --ignored | wc -l   # phải là 0
# (1) lời khai có số: khối YAML 40 mục, bảng K/G/H/E3/E4/E5, bản ghi verdict_lop của wp1761 (§10), nền N7 40 × 28
for m in yaml bang lop n7; do python3 -B "$S" $m; done
# (2) chín ca theo CHỮ r1 trên master và trên 40 phản chứng; N2
python3 -B "$S" goc; python3 -B "$S" phan_chung
# (3) phép liệt kê: quét 28 ca cũ; 18 biến thể săn trên CẢ chín ca và 28 ca cũ; E3 × G; F3 ở dòng 509
python3 -B "$Q"
python3 -B "$S" bien_the --ca-ca
python3 -B "$P" e3g; python3 -B "$P" f3_509
# (4) N6(b)+(c) theo chữ (mỗi dạng một tiến trình con); master nạp hai lần
python3 -B "$S" n6; python3 -B "$P" n6_hai_lan
# (5) dòng khai (ba phép đo OID), review_class, ai-dang-giu, nền N1/N3/N5
(cd cay-kho && for x in "ADR-0055 d2e3052d479d140b7e7b91df41ec4914fab7d544 docs/adr/0055-tran-loi-goi-codex-len-muoi.md" \
                        "ADR-0053 8ab100793df9831505f495543a74044b91c2c9ab docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md"; do set -- $x
  git cat-file -e $2:$3; a=$?; git cat-file -e $2^1:$3 2>/dev/null; b=$?; git rev-list --first-parent origin/master | grep -qx $2; echo "$1 rc $a $b $?"; done)
grep -nE '^(tran_loi_goi_codex|tran_kich_thuoc_sensitive|tran_dung_som|dieu_kien_merge|windows)' SPEC.md
(cd cay-kho && python3 -B -c "import sys; sys.path.insert(0, 'ops'); import lease_publish as l; print(l._tinh_lop_tu_write_set(['ops/ci_provenance_test.py']))")
(cd cay-kho && python3 -B ops/lease_publish.py ai-dang-giu ops/ci_provenance_test.py | tail -1)
(cd cay-kho && time python3 -B ops/ci_provenance_test.py --vh-dau-giet)
(cd cay-kho && time CI_PROVENANCE_KHONG_DOT_BIEN=1 python3 -B ops/ci_provenance_test.py | tail -4)
(cd cay-kho && RUFF_NO_CACHE=true python3 -B -m ruff check --no-cache --select F ops/ci_provenance_test.py; \
  git show origin/master:ops/ci_provenance_test.py | RUFF_NO_CACHE=true python3 -B -m ruff check --no-cache --select F --stdin-filename ops/ci_provenance_test.py -)
# (6) GitHub, chỉ GET REST: PR #1768, Issue #1766, năm comment dẫn ở §1
gh api repos/ducthangho/tra-luat/pulls/1768 --jq '{draft, state, head: .head.sha, base: .base.sha}'
gh api repos/ducthangho/tra-luat/pulls/1768/files --jq '[.[] | {filename, additions, deletions, status}]'
for id in 7831143937 7665348596 7689500266 7665327634 7829610619; do gh api repos/ducthangho/tra-luat/issues/comments/$id --jq '.issue_url, .body[0:160]'; done
diff <(gh api repos/ducthangho/tra-luat/issues/1766 --jq .body | grep -v '^\s*$') <(grep -v '^\s*$' ISSUE-1766.md) && echo "ISSUE-1766.md == than Issue"
# (7) bản ghi Q5 của lượt này
python3 -B - <<'JSON' > "$D/dac_ta-1.json"
import re
from pathlib import Path
print(re.search(r'## Bản ghi verdict_lop.v1 · dac_ta/1.*?```json\n(.*?)\n```', Path('VERDICT.md').read_text(encoding='utf-8'), re.S)[1])
JSON
(cd cay-kho && python3 -B .claude/dev/packet_loop.py kiem-verdict "$D/dac_ta-1.json")
git -C cay-kho status --porcelain --ignored | wc -l   # phải là 0
~~~

<details>
<summary>do_1766.py — mô phỏng chín ca theo chữ, bảng viết tay, biến thể săn, N6</summary>

<!-- do: do_1766.py -->
~~~python
"""Phép đo của reviewer wp1766 dac_ta/1 trên SPEC r1 (sha256 ba1f6b0c…dac1). Chạy từ thư mục chứa VERDICT.md (có SPEC.md,
SPEC-WP1761-R3.md, VERDICT-WP1761-DAC-TA-2.md, VERDICT-WP1761-DAC-TA-3.md, phan-chung/, cay-kho/). Chỉ ĐỌC cay-kho; bản biến
thể ghi vào thư mục tạm (tempfile). Mô phỏng c121–c129 theo CHỮ SPEC §6.1/§6.3 — phép đo của reviewer, KHÔNG phải mã bàn giao;
chốt bằng chính `vh_chot` của tệp test (thẻ, cửa sổ 200 ký tự, regex của `--vh-dau-giet`).
Chế độ: yaml · bang · goc · phan_chung · n7 · bien_the [tên…] · n6 · lop
"""
import ast, copy, hashlib, importlib.util, inspect, json, os, re, subprocess, sys, tempfile, time, types, yaml
from collections import Counter
from pathlib import Path

R = Path.cwd()
K = R / "cay-kho"
BT = Path(tempfile.mkdtemp(prefix="bt1766_"))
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
VANG = "VANG"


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


def s_noi(*suas):   # ghép nhiều `sua` (fixture K26 + bộ bọc c125, …)
    def sua(m):
        for s in suas:
            if s:
                s(m)
    return sua


def s_bam(r):
    p = r.kq.get("payload") if type(r.kq) is dict else None
    bam = p.get("sha256") if type(p) is dict else None
    return bam, type(bam) is str and type(r.byte) is bytes and bam == hashlib.sha256(r.byte).hexdigest()


def s_bo3(kq):
    return (kq.get("trang_thai"), kq.get("ly_do"), kq.get("rc_suy_tu_conclusion", VANG)) if type(kq) is dict else ("KQ", repr(kq)[:40])


def s_cli(r):
    return re.findall(r"^BUOC_VAN_HANH:[^\n]*\n?", r.out, re.M)


def s_thieu(m):   # fixture c110.2 (K26): tập job không đủ
    goc = m.lay_trang
    m.lay_trang = lambda goi, url, khoa: goc(goi, url, khoa) | ({"du": False} if khoa == "jobs" else {})


def s_run_lech(m):   # fixture của reviewer: REST của run khai run_attempt 9 ⇒ mốc run `failed`; job, log, workflow giữ nguyên
    goc = m.lay_json
    def lj(goi, url):
        d, b = goc(goi, url)
        return ((d | {"run_attempt": 9}) if re.search(r"/actions/runs/[0-9]+$", url) and type(d) is dict else d), b
    m.lay_json = lj


def s_b(ten_b, so, a, z, **them):   # như `b()` lồng trong `vh`
    g = lambda s: f"2026-12-11T09:32:{s:02d}Z"
    return {"name": ten_b, "number": so, "status": "completed", "conclusion": "success", "started_at": g(a), "completed_at": g(z)} | them


# K6: REST thừa bước `Run echo them` số 4 (dựng như `b()` trong `vh`)
ST_THUA = [s_b("Set up job", 1, 3, 4), s_b("Run actions/checkout@v4", 2, 4, 9), s_b("Run " + t.VH_RUN, 3, 9, 14), s_b("Run echo them", 4, 14, 14),
           s_b("Post Run actions/checkout@v4", 9, 14, 14), s_b("Complete job", 10, 14, 14)]
PL2 = ('{"ma": "x"}', "{}", '{"workflow": "a"}')
BYTE_L2 = "".join(x + "\n" for x in PL2).encode()

# ---------- bảng viết tay: CHÉP từ SPEC wp1766 r1 §6.1 ----------
# K: (id, dòng, lý do, fixture vh(**kw), trạng thái, rc suy, byte, (CLI job, CLI buoc))
KB = [
    ("K1", 480, "steps_rest_sai_dang", dict(jk={"steps": 1}), "not_measured", None, 0, (1, None)),
    ("K2", 484, "job_ma_tran_hoac_ten_bieu_thuc", dict(job_yaml={"strategy": {"matrix": {"label": ["x"]}}}), "not_measured", None, 0, (1, None)),
    ("K3", 488, "buoc_khong_duy_nhat", dict(buoc_yaml=[{"run": t.VH_RUN, "env": dict(t.VH_ENV)}] * 2), "not_measured", None, 0, (1, None)),
    ("K4", 491, "khong_co_trong_BUOC_VAN_HANH", dict(buoc_yaml=[{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}]), "not_measured", None, 0, (1, None)),
    ("K5", 496, "steps_rest_sai_dang", dict(buoc_rest={"number": 2}), "not_measured", None, 0, (1, None)),
    ("K6", 496, "a_so_buoc_rest_khac_so_buoc_yaml", dict(jk={"steps": ST_THUA}), "not_measured", None, 0, (1, None)),
    ("K7", 496, "b_ten_buoc_lech", dict(buoc_yaml=t.vh_buoc(), buoc_sau=True, dao_so=True), "not_measured", None, 0, (1, None)),
    ("K8", 496, "d_job_yaml_khong_duy_nhat", dict(job_yaml={"uses": "o/r/.github/workflows/x.yml@v1"}), "not_measured", None, 0, (1, None)),
    ("K9", 499, "buoc_chua_xong", dict(buoc_rest={"status": "in_progress", "conclusion": None}), "not_measured", None, 0, (1, 3)),
    ("K10", 501, None, dict(buoc_rest={"conclusion": "skipped"}), "skipped", None, 0, (1, 3)),
    ("K11", 503, "buoc_khong_success", dict(buoc_rest={"conclusion": "failure"}), "failed", None, 0, (1, 3)),
    ("K12", 509, "job_khong_success", dict(jk={"conclusion": "failure"}), "failed", 0, 166, (1, 3)),
    ("K13", 511, "che_do_khong_xac_dinh", dict(nhom=[t.vh_nhom(dong=False)]), "not_measured", None, 0, (1, 3)),
    ("K14", 511, "bien_teardown_khong_khop", dict(post_log=0), "not_measured", None, 0, (1, 3)),
    ("K15", 511, "payload_dong_khong_timestamp", dict(nhom=[t.vh_nhom() + ["khong co timestamp"]]), "not_measured", None, 0, (1, 3)),
    ("K16", 511, "payload_ngoai_cua_so", dict(nhom=[t.vh_nhom() + [f"{t.vh_g(16)} {t.VH_JSON[0]}"]], jk={"conclusion": None}), "not_measured", None, 0, (1, 3)),
    ("K17", 511, "c_gio_header_ngoai_cua_so", dict(nhom=[t.vh_nhom(gh=20)]), "not_measured", None, 0, (1, 3)),
    ("K18", 511, "a_so_nhom_khac_so_buoc_rest_chay", dict(nhom=[t.vh_nhom(), t.vh_nhom(run="echo x")], buoc_yaml=[{"run": t.VH_RUN, "env": dict(t.VH_ENV)}]),
     "not_measured", None, 0, (1, 3)),
    ("K19", 513, "job_khong_success", dict(jk={"conclusion": None}), "not_measured", 0, 166, (1, 3)),
    ("K20", 515, "song_sinh_khong_dat", dict(nhom=[t.vh_nhom(in_lai=[])]), "not_measured", None, 166, (1, 3)),
    ("K21", 515, "che_do_khong_xac_dinh", dict(job_yaml={"env": {"CI_DANG_KY_X": "1"}}), "not_measured", None, 166, (1, 3)),
    ("K22", 517, "thieu_dau_duong", dict(nhom=[t.vh_nhom(pl=PL2)]), "failed", 0, 33, (1, 3)),
    ("K23", 518, None, dict(), "passed", 0, 166, (1, 3)),
    ("K24", 680, "khong_co_trong_BUOC_VAN_HANH", dict(khoa="khac", jk={"run_id": 6}), "not_measured", None, 0, (None, None)),
    ("K25", 680, "job_khong_xac_dinh", dict(jk={"conclusion": "skipped"}), "not_measured", None, 0, (None, None)),
    ("K26", 680, "tap_jobs_khong_du", dict(sua=s_thieu), "not_measured", None, 0, (None, None)),
    ("K27", 680, "job_khac_run_hoac_attempt", dict(jk={"run_id": 6}), "not_measured", None, 0, (None, None)),
]
# G: trục J × trục L (40 ô), payload có mặt ở mọi ô
GJ = ("success", None, "neutral", "khac_la") + LOI
GL = {"L1": dict(), "L2": dict(nhom=[t.vh_nhom(pl=PL2)]), "L3": dict(nhom=[t.vh_nhom(in_lai=[])]), "L4": dict(job_yaml={"env": {"CI_DANG_KY_X": "1"}})}
G_BYTE = {"L1": t.VH_BYTE, "L2": BYTE_L2, "L3": t.VH_BYTE, "L4": t.VH_BYTE}
G_RC = {"L1": 0, "L2": 0, "L3": None, "L4": None}
G_SUCCESS = {"L1": (518, "passed", None), "L2": (517, "failed", "thieu_dau_duong"), "L3": (515, "not_measured", "song_sinh_khong_dat"),
             "L4": (515, "not_measured", "che_do_khong_xac_dinh")}


def g_o(j, l):   # (id, dòng, (trạng thái, lý do, rc), byte, kw) của ô (J, L) theo chữ SPEC
    kw = dict(GL[l])
    kw["jk"] = {"conclusion": j}
    if j == "success":
        d, tt, ld = G_SUCCESS[l]
    elif j in LOI:
        d, tt, ld = 509, "failed", "job_khong_success"
    else:
        d, tt, ld = 513, "not_measured", "job_khong_success"
    return (f"G[{j},{l}]", d, (tt, ld, G_RC[l]), len(G_BYTE[l]), kw)


GB = [g_o(j, l) for j in GJ for l in GL]
H = ("H", 509, ("failed", "job_khong_success", None), 0, dict(jk={"conclusion": "failure"}, nhom=[t.vh_nhom(dong=False)]))
L_CLI = "BUOC_VAN_HANH: {} run=5 attempt=1 job={} buoc={} du_bon_moc=false\n"


def tat_ca_khoi():   # (nhãn, fixture, dòng CLI viết tay) cho 27 K + 40 G + H — đơn vị lặp của c124/c129
    ds = [(k[0], k[3], L_CLI.format(k[4], *k[7])) for k in KB]
    ds += [(g[0], g[4], L_CLI.format(g[2][0], 1, 3)) for g in GB]
    ds.append((H[0], H[4], L_CLI.format(H[2][0], 1, 3)))
    return ds


E3 = ([("moc_gate", "ghep_buoc"), ("moc_gate", "do_dau_duong")] + [("_vh_nhat_quan", "ghep_buoc")] * 3
      + [("_vh_log", "ghep_buoc")] * 2 + [("_vh_log", "do_dau_duong")])
_B = [{"uses": "actions/checkout@v4"}]
_E = {"run": t.VH_RUN, "env": {"GH_TOKEN": "${{ github.token }}"}}
_KHAC = {"runs-on": "ubuntu-latest", "steps": [{"run": "echo khac"}]}
WF = {"mac_dinh": ({"jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [_E]}}},
                   {"jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [{"run": t.VH_RUN}]}}}),
      "giau": ({"permissions": {"contents": "read"}, "jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [_E], "timeout-minutes": 7}, "khac": _KHAC}},
               {"permissions": {"contents": "read"}, "jobs": {"canh": {"runs-on": "ubuntu-latest", "steps": _B + [{"run": t.VH_RUN}], "timeout-minutes": 7}, "khac": _KHAC}})}
E5 = [(0, None), (0, [("canh", 0)]), (1, None), (1, [("canh", 0)] * 2), (1, [("canh", 1), ("canh", 0)])]
TIEM = {"trang_thai": "not_measured", "ly_do": "tiem", "so_buoc": 0}


def kw_job(kw, kl):   # gộp kết luận job vào fixture (giữ `jk` có sẵn)
    return dict(kw) | {"jk": dict(kw.get("jk") or {}) | {"conclusion": kl}}


# ---------- truy vết: dòng `return` của do_buoc_van_hanh, hay dòng gọi khoi_van_hanh trong `thu` ----------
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


# ---------- chín ca mô phỏng theo CHỮ SPEC wp1766 r1 §6.3 ----------
def c121():   # 40 ô G: byte tệp = payload viết tay của L; sha256 = TRỌN băm của byte ấy. Không phép toán nào ném trước chốt.
    sai = []
    for nhan, _, _, _, kw in GB:
        r = t.vh(**kw)
        bam, _ = s_bam(r)
        cho = G_BYTE[nhan.split(",")[1][:-1]]
        if not (r.byte == cho and type(bam) is str and bam == hashlib.sha256(cho).hexdigest()):
            sai.append((nhan, len(r.byte) if type(r.byte) is bytes else repr(r.byte), bam))
    t.vh_chot(not sai, "c121.1", "F1 byte tệp và TRỌN băm công bố trên 40 ô G", tuple(sai))


def c122():
    sai = []
    for nhan, _, _, _, kw in GB:
        r = t.vh(**kw)
        bam, ok = s_bam(r)
        if not (type(bam) is str and len(bam) == 64 and re.fullmatch(r"[0-9a-f]{64}", bam) and ok):
            sai.append((nhan, bam))
    t.vh_chot(not sai, "c122.1", "F2 sha256 công bố là str 64 hex thường bằng băm byte tệp trên 40 ô G", tuple(sai))


def c123():
    k19 = next(k for k in KB if k[0] == "K19")
    r = t.vh(**k19[3])
    bam, ok = s_bam(r)
    t.vh_chot(ok, "c123.1", "F3 băm công bố ở K19 (job null)", bam)   # repr trần ≤ 110 ký tự: vh_rut không nén


def c124():   # 27 K + 40 G + H: đúng một dòng BUOC_VAN_HANH kết LF, so nguyên dòng
    sai = []
    for nhan, kw, dong in tat_ca_khoi():
        ds = s_cli(t.vh(**kw))
        if ds != [dong]:
            sai.append((nhan, len(ds), tuple(ds)))
    t.vh_chot(not sai, "c124.1", "F4 đúng một dòng BUOC_VAN_HANH kết LF, nguyên văn, trên K/G/H", tuple(sai))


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


def c127():   # K1–K8 × sáu LOI_JOB
    sai = []
    for k in KB[:8]:
        for kl in LOI:
            th = s_bo3(t.vh(**kw_job(k[3], kl)).kq)
            if th != ("not_measured", k[2], None):
                sai.append((k[0], kl, th))
    t.vh_chot(not sai, "c127.1", "F7 tám loại khối bậc 1 × sáu LOI_JOB", tuple(sai))


def c128():
    sai = []
    for k, ds in E5:
        sua, _ = t.vh_boc(gia_ghep=(dict(TIEM), ds), ghep_thu=k)
        th = s_bo3(t.vh(sua=sua).kq)
        if th != ("not_measured", "tiem", None):
            sai.append((k, ds, th))
    t.vh_chot(not sai, "c128.1", "F8 hình kết quả ghép của E5", tuple(sai))


def c129():   # 27 K + 40 G + H: chỉ đo SỰ HIỆN DIỆN của khoá, không truy cập khoá trước chốt
    vang = []
    for nhan, kw, _ in tat_ca_khoi():
        kq = t.vh(**kw).kq
        if not (type(kq) is dict and "rc_suy_tu_conclusion" in kq):
            vang.append(nhan)
    t.vh_chot(not vang, "c129.1", "F9 khoá rc_suy_tu_conclusion có mặt trên K/G/H", tuple(vang))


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
    return dict(Counter(r[1] for r in rows)), [(c, rc, m.split("| thuc=")[-1][-70:] if rc == 3 else m[-90:]) for c, rc, m in rows if rc]


# ---------- biến thể săn của lượt này (tiền tố r_): cùng cơ chế với nợ, NGOÀI danh sách đóng ----------
def dong(so):   # dòng `so` (1-based) của blob master, giữ LF
    return SRC.splitlines(True)[so - 1]


NEO_IN = "              f\"buoc={vh['buoc'].get('number')} du_bon_moc={str(vh['du_bon_moc']).lower()}\")\n"
IN2 = ("        if {dk}:\n            print(f\"BUOC_VAN_HANH: {{vh['trang_thai']}} run={{vh['run_id']}} attempt={{vh['attempt']}} "
       "job={{vh.get('job_id')}} buoc={{vh['buoc'].get('number')}} du_bon_moc={{str(vh['du_bon_moc']).lower()}}\")\n")
NEO_509 = '        return ra("failed", "job_khong_success", byte)\n'
NEO_499 = '        return ra("not_measured", "buoc_chua_xong")\n'
NEO_501 = '        return ra("skipped")\n'
NEO_503 = '        return ra("failed", "buoc_khong_success")\n'
NEO_511 = '        return ra("not_measured", hong, byte)\n'
NEO_517 = '        return ra("failed", "thieu_dau_duong", byte)\n'
NEO_SINH = dong(464)
NEO_G466 = dong(466)
NEO_468 = dong(468)
NEO_491 = dong(491)
NEO_WF2 = dong(494)
NEO_BO = dong(685)
BO_RC = '(lambda k: ({{x: v for x, v in k[0].items() if x != "rc_suy_tu_conclusion"}}, k[1]) if {dk} else k)({goi})'
EXTRA_ENV = ('ghep_buoc(job, sinh, {x: v for x, v in wf2.items() if x != "permissions"} | {"jobs": wf2["jobs"] | {khoa: wf2["jobs"][khoa] | {"steps": '
             '[y | {"env": {}} if c == i else y for c, y in enumerate(wf2["jobs"][khoa]["steps"])]}}}, "workflow_tai_sha_khong_doc_duoc")')
BIEN_THE = [   # (nợ, tên, neo, thay, ca mới đích theo chữ SPEC, fixture đối chứng (không tương đương với gốc), trục)
    # F9 — c129 lặp K/G/H
    ("F9", "r_drop_rc_509_teardown", NEO_509, "        return " + BO_RC.format(dk='hong == "bien_teardown_khong_khop"', goi='ra("failed", "job_khong_success", byte)') + "\n",
     ["c129"], dict(jk={"conclusion": "failure"}, post_log=0), "lý do log ẩn (hong) ở dòng 509"),
    ("F9", "r_drop_rc_499_job_loi", NEO_499, "        return " + BO_RC.format(dk='job.get("conclusion") in LOI_JOB', goi='ra("not_measured", "buoc_chua_xong")') + "\n",
     ["c129"], dict(buoc_rest={"status": "in_progress", "conclusion": None}, jk={"conclusion": "failure"}), "kết luận job ở dòng bậc 2 (499)"),
    ("F9", "r_drop_rc_511_neutral", NEO_511, "        return " + BO_RC.format(dk='job.get("conclusion") == "neutral"', goi='ra("not_measured", hong, byte)') + "\n",
     ["c129"], dict(nhom=[t.vh_nhom(dong=False)], jk={"conclusion": "neutral"}), "kết luận job ở dòng 511"),
    ("F9", "r_drop_rc_wd_lech", NEO_BO, NEO_BO + '        if lech:\n            prov["moc"]["gate_output"]["buoc_van_hanh"].pop("rc_suy_tu_conclusion")\n',
     ["c129"], "wd_lech", "lệch attempt Workflow definition (ly_do_bo)"),
    # F4 — c124 lặp K/G/H
    ("F4", "r_dup_ly_do_bo", NEO_IN, NEO_IN + IN2.format(dk='vh["ly_do_bo"] == "wd_khac_attempt"'), ["c124"], "wd_lech", "ly_do_bo của khối"),
    ("F4", "r_dup_run_khong_passed", NEO_IN, NEO_IN + IN2.format(dk='vh["bon_moc"]["run"] != "passed"'), ["c124"], dict(sua=s_run_lech), "mốc run của khối"),
    # F7 — c127 lặp K1–K8 × LOI_JOB
    ("F7", "r_tier2_501_cancelled", NEO_501, '        return ra("failed", "job_khong_success") if job.get("conclusion") == "cancelled" else ra("skipped")\n',
     ["c127"], dict(buoc_rest={"conclusion": "skipped"}, jk={"conclusion": "cancelled"}), "bậc 2 (501) × LOI_JOB"),
    ("F7", "r_tier2_503_cancelled", NEO_503, '        return ra("failed", "job_khong_success") if job.get("conclusion") == "cancelled" else ra("failed", "buoc_khong_success")\n',
     ["c127"], dict(buoc_rest={"conclusion": "failure"}, jk={"conclusion": "cancelled"}), "bậc 2 (503) × LOI_JOB"),
    ("F7", "r_tier2_499_cancelled", NEO_499, '        return ra("failed", "job_khong_success") if job.get("conclusion") == "cancelled" else ra("not_measured", "buoc_chua_xong")\n',
     ["c127"], dict(buoc_rest={"status": "in_progress", "conclusion": None}, jk={"conclusion": "cancelled"}), "bậc 2 (499) × LOI_JOB"),
    # F5/F6 — c125/c126 trên fixture cố định (job success)
    ("F5", "r_extra_join_env_job_loi", NEO_SINH, NEO_SINH + "    if job.get(\"conclusion\") in LOI_JOB:\n        " + EXTRA_ENV + "\n",
     ["c125"], dict(jk={"conclusion": "failure"}), "kết luận job ở đường song sinh"),
    ("F6", "r_on_key_job_loi", NEO_WF2, NEO_WF2 + '    wf2 = {(1 if x is True else x): v for x, v in wf2.items()} if job.get("conclusion") in LOI_JOB else wf2\n',
     ["c126"], dict(jk={"conclusion": "failure"}, wf_them={True: {"push": None}}), "kết luận job ở đường song sinh"),
    # F1/F2 — c121/c122 lặp 40 ô G (payload 3 dòng, không nhóm con)
    ("F1", "r_bam_509_nhom_con", NEO_509, '        return ra("failed", "job_khong_success", byte, payload=(kq["payload"] | {"sha256": hashlib.sha256(b"").hexdigest()}) '
     'if kq["payload"] and kq["payload"]["so_nhom_con"] else kq["payload"])\n', ["c121", "c122"],
     dict(jk={"conclusion": "failure"}, nhom=[t.vh_nhom(pl=(t.VH_JSON[0], "##[group]chi tiet", "x", "##[endgroup]", t.VH_JSON[1]))]), "payload có nhóm con"),
    ("F2", "r_int_517_rong", NEO_517, '        return ra("failed", "thieu_dau_duong", byte, payload=kq["payload"] and kq["payload"] | {"sha256": 1} '
     'if kq["payload"] and kq["payload"]["so_dong"] == 0 else kq["payload"])\n', ["c122", "c121"], dict(nhom=[t.vh_nhom(pl=())]), "payload rỗng (0 dòng)"),
    # F8 — c128 lặp năm hình E5 trên fixture mặc định (job success)
    ("F8", "r_guess_job_loi", NEO_G466, NEO_G466 + '        if ghep is not None and job.get("conclusion") in LOI_JOB:\n            kq["rc_suy_tu_conclusion"] = 0\n',
     ["c128"], "e5_job_loi", "kết luận job ở lời ghép thứ hai"),
    # F5 — c125 trên hai fixture có song sinh passed
    ("F5", "r_extra_do_twin_nm", NEO_468, '    kq_do = do_dau_duong([sinh[n]], {muc["script"]: muc["dau_duong"]}, xanh, wf2, [ghep[n]])[0]\n'
     '    if kq_do and kq_do[0].get("trang_thai") == "not_measured":\n'
     '        do_dau_duong([sinh[n]], {muc["script"]: muc["dau_duong"]}, xanh, {x: v for x, v in wf2.items() if x != "permissions"}, [ghep[n]])\n'
     '    return None, byte, kq_do\n', ["c125"], dict(job_yaml={"env": {"CI_DANG_KY_X": "1"}}), "trạng thái song sinh not_measured"),
    # F9 — đúng HÌNH của hai ca nợ gốc: c119 (bậc 1 × job lỗi) và c120 (511 có payload, dựng bằng fixture tiêm của c120)
    ("F9", "r_drop_rc_491_job_loi", NEO_491, "        return " + BO_RC.format(dk='job.get("conclusion") in LOI_JOB', goi='ra("not_measured", "khong_co_trong_BUOC_VAN_HANH")') + "\n",
     ["c129"], dict(buoc_yaml=[{"run": t.VH_RUN, "env": t.VH_ENV | {"X": "1"}}], jk={"conclusion": "failure"}), "kết luận job ở dòng bậc 1 (491) — hình c119"),
    ("F9", "r_drop_rc_511_co_payload", NEO_511, "        return " + BO_RC.format(dk="byte", goi='ra("not_measured", hong, byte)') + "\n",
     ["c129"], "tiem_ghep1", "có payload ở dòng 511 (fixture tiêm của c120)"),
    # F1 — c121/c122 không đi qua 511 có payload (fixture tiêm của c120)
    ("F1", "r_bam_511_co_payload", NEO_511, '        return ra("not_measured", hong, byte, payload=(kq["payload"] | {"sha256": hashlib.sha256(b"").hexdigest()}) if kq["payload"] else kq["payload"])\n',
     ["c121", "c122"], "tiem_ghep1", "có payload ở dòng 511 (fixture tiêm của c120)"),
]


def fx_vh(fx):   # fixture đối chứng → kết quả `vh` đủ (cần stdout)
    if fx == "wd_lech":
        return t.n89_wd(1, 2)
    if fx == "e5_job_loi":   # hình E5 (lời ghép 1, [("canh", 0)] * 2) × job failure
        sua, _ = t.vh_boc(gia_ghep=(dict(TIEM), [("canh", 0)] * 2), ghep_thu=1)
        return t.vh(sua=sua, jk={"conclusion": "failure"})
    if fx == "tiem_ghep1":   # fixture của c120: tiêm ghép hỏng ở lời ghép 1 (nhóm đã cắt) ⇒ dòng 511 có payload 166 byte
        sua, _ = t.vh_boc(gia_ghep=(dict(TIEM), None), ghep_thu=1)
        return t.vh(sua=sua)
    return t.vh(**fx)


def doi_chung(no, fx):   # gốc vs biến thể trên fixture của chính trục: số dòng CLI / băm khớp / khoá có mặt / bộ ba / lời gọi
    if no in ("F5", "F6"):
        nk = []
        r = t.vh(**(dict(fx) | {"sua": s_boc(nk)}))
        tg = [(a, b) for a, b, _ in nk]
        kt = sorted({type(k).__name__ for _, _, w in nk if type(w) is dict for k in w})
        return len(tg), tuple(x for x in tg if x not in E3), kt, s_bo3(r.kq)[:2]
    r = fx_vh(fx)
    if no == "F4":
        return len(s_cli(r)), s_bo3(r.kq)[:2], r.kq.get("ly_do_bo"), r.kq.get("bon_moc", {}).get("run")
    if no in ("F1", "F2"):
        bam, ok = s_bam(r)
        return len(r.byte or b""), (bam if type(bam) is str else repr(bam))[:13], ok, s_bo3(r.kq)[:2]
    if no in ("F7", "F8"):
        return s_bo3(r.kq)
    return "rc_suy_tu_conclusion" in r.kq, s_bo3(r.kq)[:2]


# ---------- N6 theo CHỮ SPEC wp1766 r1 §6.4: (b) danh sách cho phép theo AST, (c) so không gian tên sau khi nạp ----------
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


def chi_chen(cu, moi):   # literal chỉ đổi bằng CHÈN phần tử — phần tử cũ là dãy con giữ thứ tự của phần tử mới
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


N6C_CON = r"""
import importlib.util, inspect, json, sys, types
def bk(x, y):   # phép so có kiểu của c126 (phân biệt kiểu khoá dict như kiểu giá trị)
    if type(x) is not type(y): return False
    if type(x) is dict:
        kx = {(type(k).__name__, repr(k)): k for k in x}; ky = {(type(k).__name__, repr(k)): k for k in y}
        return set(kx) == set(ky) and all(bk(x[kx[k]], y[ky[k]]) for k in kx)
    if type(x) in (list, tuple): return len(x) == len(y) and all(bk(p, q) for p, q in zip(x, y))
    return x == y
def nap(duong, ten):
    spec = importlib.util.spec_from_file_location(ten, duong); m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m; spec.loader.exec_module(m); return m
a, b = nap(sys.argv[1], "n6_goc"), nap(sys.argv[2], "n6_moi")
doi = []
for x, v in vars(a).items():
    if x.startswith("__") or x in ("DOT_BIEN", "VH_DAU_GIET", "CA"): continue
    if not hasattr(b, x): doi.append([x, "mat"]); continue
    w = getattr(b, x)
    if inspect.isfunction(v) or inspect.isclass(v):
        try:
            if not (inspect.getsource(v) == inspect.getsource(w) and bk(getattr(v, "__defaults__", None), getattr(w, "__defaults__", None))):
                doi.append([x, "nguon/defaults"])
        except (OSError, TypeError) as e:
            doi.append([x, "getsource " + type(e).__name__])
    elif isinstance(v, types.ModuleType):
        if v is not w: doi.append([x, "module"])
    elif not bk(v, w):
        doi.append([x, "so co kieu"])
for x in ("DOT_BIEN", "VH_DAU_GIET", "CA"):
    it = iter(list(getattr(b, x)))
    if not all(e in it for e in list(getattr(a, x))): doi.append([x, "day_con"])
print(json.dumps(doi))
"""


def n6c(goc_src, moi_src):   # (c) theo CHỮ, trong TIẾN TRÌNH CON (tác dụng phụ lúc nạp không rò sang phép đo khác)
    tam = Path(tempfile.mkdtemp(prefix="n6c_", dir=BT))
    (tam / "goc.py").write_text(goc_src, encoding="utf-8")
    (tam / "moi.py").write_text(moi_src, encoding="utf-8")
    r = subprocess.run([sys.executable, "-B", "-c", N6C_CON, str(tam / "goc.py"), str(tam / "moi.py")], capture_output=True, text=True,
                       cwd=str(K / "ops"), env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"})
    if r.returncode:
        return f"NAP_LOI rc={r.returncode} {r.stderr.strip().splitlines()[-1][:100] if r.stderr.strip() else ''}"
    return [x for x, _ in json.loads(r.stdout.strip().splitlines()[-1])]


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "yaml":
        code = (K / "ops/ci_provenance.py").read_bytes()
        print("blob", hashlib.sha1(b"blob %d\0" % len(code) + code).hexdigest(), "| muc", len(SPEC), dict(Counter(e["no"] for e in SPEC)),
              "| ten duy nhat:", len({e["ten"] for e in SPEC}) == len(SPEC), "| moi muc dung 4 khoa:", all(set(e) == {"no", "ten", "neo", "thay"} for e in SPEC))
        ok = [(e["ten"], code.count(e["neo"].encode()), code.replace(e["neo"].encode(), e["thay"].encode()) == (R / "phan-chung" / (e["ten"] + ".py")).read_bytes()) for e in SPEC]
        print("neo 1 lan va replace == ban sao:", sum(c == 1 and b for _, c, b in ok), "/", len(SPEC), [x for x in ok if not (x[1] == 1 and x[2])])
        print("tep phan-chung == ten:", {p.stem for p in (R / "phan-chung").glob("*.py")} == {e["ten"] for e in SPEC}, len(list((R / "phan-chung").glob("*.py"))))
        print("safe_dump round-trip:", yaml.safe_dump(SPEC, default_style='"', allow_unicode=True, width=float("inf"), sort_keys=False) == KHOI)
        r3 = yaml.safe_load(re.search(r"^```yaml\n(.*?)^```", (R / "SPEC-WP1761-R3.md").read_text(encoding="utf-8"), re.M | re.S)[1])
        print("22 muc r3 nguyen van trong khoi:", all(e in SPEC for e in r3), len(r3), "| thu tu theo no giu:", [e["ten"] for e in SPEC if e in r3] == [e["ten"] for e in sorted(r3, key=lambda e: int(e["no"][1:]))])
        bt = {}
        for f, ten in (("tai_lap_1761_r2.py", "VERDICT-WP1761-DAC-TA-2.md"), ("tai_lap_1761_r3.py", "VERDICT-WP1761-DAC-TA-3.md")):
            code_v = re.search(rf'<!-- do: {re.escape(f)} -->\n~~~python\n(.*?)\n~~~', (R / ten).read_text(encoding="utf-8"), re.S)[1]
            p = BT / f
            p.write_text(code_v + "\n", encoding="utf-8")
            spec = importlib.util.spec_from_file_location(f[:-3], p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            bt[f] = {b[1]: b for b in m.BIEN_THE}
        moi = [e for e in SPEC if e not in r3]
        for f in bt:
            tien = "h_" if "r2" in f else "h3_"
            ds = [e for e in moi if e["ten"].startswith(tien)]
            print(f"muc {tien}* trong khoi:", len(ds), "| bang BIEN_THE cua", f, "(no, neo, thay):",
                  all(e["ten"] in bt[f] and (bt[f][e["ten"]][0], bt[f][e["ten"]][2], bt[f][e["ten"]][3]) == (e["no"], e["neo"], e["thay"]) for e in ds),
                  "| h_* cua lan do khong vao khoi:", sorted(set(n for n in bt[f] if n.startswith(tien)) - {e["ten"] for e in ds}))
        print("muc ngoai r3/h_/h3_:", [e["ten"] for e in moi if not e["ten"].startswith(("h_", "h3_"))])
    elif mode == "bang":
        sai = 0
        for kid, d, ld, kw, tt, rc, so_byte, (job, buoc) in KB:
            r, hit = truy(lambda kw=kw: t.vh(**kw))
            bam, ok = s_bam(r)
            ds = s_cli(r)
            cho_pl = {166: t.VH_BYTE, 33: BYTE_L2}.get(so_byte, b"")
            thuc = (sorted(set(hit)), s_bo3(r.kq), len(r.byte or b""), ok if so_byte else (r.kq.get("payload") is None), r.byte == cho_pl, ds == [L_CLI.format(tt, job, buoc)])
            dung = thuc == ([d], (tt, ld, rc), so_byte, True, True, True)
            sai += not dung
            print("K", kid, d, "KHOP" if dung else "LECH", thuc, ds if not dung else "", flush=True)
        print("K so dong lech bang SPEC:", sai, "/", len(KB))
        print("K/G/H thieu khoa rc_suy_tu_conclusion:", [n for n, kw, _ in tat_ca_khoi() if "rc_suy_tu_conclusion" not in t.vh(**kw).kq])
        sai = 0
        for gid, d, bo3, so_byte, kw in GB:
            r, hit = truy(lambda kw=kw: t.vh(**kw))
            bam, ok = s_bam(r)
            thuc = (sorted(set(hit)), s_bo3(r.kq), len(r.byte or b""), ok, r.kq.get("payload") is not None, s_cli(r) == [L_CLI.format(bo3[0], 1, 3)])
            dung = thuc == ([d], bo3, so_byte, True, True, True)
            sai += not dung
            print("G", gid, d, "KHOP" if dung else "LECH", thuc, flush=True)
        print("G so o lech SPEC:", sai, "/", len(GB))
        r, hit = truy(lambda: t.vh(**H[4]))
        print("H", sorted(set(hit)), s_bo3(r.kq), "byte", len(r.byte or b""), "payload", r.kq.get("payload"), "| KHOP:",
              (sorted(set(hit)), s_bo3(r.kq), len(r.byte or b""), r.kq.get("payload")) == ([509], H[2], 0, None), "| CLI", s_cli(r))
        for ten, fx in (("mac_dinh", lambda s: t.vh(sua=s)), ("giau", t.n89_vh_giau)):
            nk = []
            r = fx(s_boc(nk))
            ds = [(a, b) for a, b, _ in nk]
            print("E3", ten, r.kq["trang_thai"], len(ds), "== bang E3:", ds == E3)
        sai = []
        for k in KB[:8]:
            for kl in ("success",) + LOI:
                th = s_bo3(t.vh(**kw_job(k[3], kl)).kq)
                if th != ("not_measured", k[2], None):
                    sai.append((k[0], kl, th))
        print("E4 K1-K8 x (success + 6 LOI_JOB) lech:", sai)
        for k in KB[8:11]:   # bậc 2 cũng trả TRƯỚC kiểm job lỗi (dòng 508): đo cùng phép
            print("E4 ngoai (bac 2)", k[0], k[1], [(kl, s_bo3(t.vh(**kw_job(k[3], kl)).kq)) for kl in ("failure", "cancelled")])
        for k, ds in E5:
            sua, so = t.vh_boc(gia_ghep=(dict(TIEM), ds), ghep_thu=k)
            print("E5 loi ghep", k, ds, s_bo3(t.vh(sua=sua).kq))
        ghep_that = []
        def ghi_ghep(m):
            goc = m.ghep_buoc
            def w(job_, buoc_, wf, ly_do):
                kq = goc(job_, buoc_, wf, ly_do)
                if buoc_ and all("lenh" in x for x in buoc_) and wf is not None and "env" not in wf["jobs"]["canh"]["steps"][1]:
                    ghep_that.append(kq[1])
                return kq
            m.ghep_buoc = w
        t.vh(sua=ghi_ghep)
        print("E5 ghep that tren song sinh (hai loi ghep cua _vh_log):", ghep_that)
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
    elif mode == "n7":
        chon = set(sys.argv[2:])
        for n in ["__goc__"] + [e["ten"] for e in SPEC if not chon or e["ten"] in chon]:
            t.MA = GOC if n == "__goc__" else R / "phan-chung" / (n + ".py")
            print("N7", n, *ca_cu_28(), flush=True)
        t.MA = GOC
    elif mode == "bien_the":
        chon = set(a for a in sys.argv[2:] if not a.startswith("--"))
        for no, ten, neo, thay, dich, fx, truc in BIEN_THE:
            if chon and ten not in chon:
                continue
            t.MA = ban(ten, neo, thay)
            kq = [(ca, *chay(ca)) for ca in (CAC_CA if "--ca-ca" in sys.argv else dich)]
            b = doi_chung(no, fx)
            print("BIEN_THE", no, ten, "| truc:", truc, "|", [(c, rc, (v[0], v[1][:70]) if rc == 3 else v) for c, rc, v in kq], flush=True)
            t.MA = GOC
            print("    doi chung goc / bien the:", doi_chung(no, fx), "/", b, flush=True)
            t.MA = BT / f"{ten}.py"
            print("    28 ca c93-c120:", ca_cu_28(), flush=True)
            t.MA = GOC
    elif mode == "n6":
        goc = subprocess.run(["git", "-C", str(K), "show", "origin/master:ops/ci_provenance_test.py"], capture_output=True, check=True, text=True).stdout
        ds = goc.split("\n")
        j_db = next(j for j in range(next(i for i, d in enumerate(ds) if d.startswith("DOT_BIEN = (")), len(ds)) if ds[j] == ")")
        j_vg = next(j for j in range(next(i for i, d in enumerate(ds) if d.startswith("VH_DAU_GIET = {")), len(ds)) if ds[j] == "}")
        i_main = next(i for i, d in enumerate(ds) if d.startswith('if __name__ == "__main__":'))
        def head(them, chen_pt="    ('VH_Y1_mau', 'a', 'b', 'c121'),"):
            d = list(ds)
            d[i_main:i_main] = them.split("\n")
            d[j_vg:j_vg] = ["    'VH_Y1_mau': ('c121.2', 'None'),"]
            d[j_db:j_db] = [chen_pt]
            return "\n".join(d)
        hop_le = "@ca\ndef c121_wp1766_f1_mau():\n    pass\n\ndef n66_bang(a, b):\n    return a == b\n\nN66_E1 = (None, 'neutral')\n"
        mau = [("hop le: 1 ca @ca + helper + gan ten moi + hang chen vao 2 literal", head(hop_le)),
               # mười bốn dạng của dac_ta/3 H7 (bảy của dac_ta/2 + bảy của dac_ta/3): phải ĐỎ
               ("H7.1 def vh_tt", head(hop_le + "\ndef vh_tt(*a, **k):\n    return None\n")),
               ("H7.2 N89_WF_SINH[...] = ...", head(hop_le + "\nN89_WF_SINH['x'] = 1\n")),
               ("H7.3 globals()['vh_cli'] = ...", head(hop_le + "\nglobals()['vh_cli'] = lambda r: None\n")),
               ("H7.4 setattr(sys.modules[__name__], 'vh_tt', ...)", head(hop_le + "\nsetattr(sys.modules[__name__], 'vh_tt', lambda *a: None)\n")),
               ("H7.5 VH_SINH.append(...)", head(hop_le + "\nVH_SINH.append({'run': 'x'})\n")),
               ("H7.6 from json import dumps as vh_tt", head(hop_le + "\nfrom json import dumps as vh_tt\n")),
               ("H7.7 for vh_tt in ...", head(hop_le + "\nfor vh_tt in (1,):\n    pass\n")),
               ("H7.8 walrus", head(hop_le + "\nN66_A = (vh_tt := (lambda *a, **k: None))\n")),
               ("H7.9 ve phai sua VH_SINH", head(hop_le + "\nN66_B = VH_SINH.append({'run': 'x'})\n")),
               ("H7.10 ve phai globals().update", head(hop_le + "\nN66_C = globals().update(vh_cli=lambda r: None)\n")),
               ("H7.11 than lop gan globals", head(hop_le + "\nclass N66D:\n    globals()['vh_tt'] = lambda *a, **k: None\n")),
               ("H7.12 mac dinh gan globals", head(hop_le + "\ndef n66_e(_=globals().__setitem__('vh_tt', None)):\n    pass\n")),
               ("H7.13 chu thich AnnAssign", head(hop_le + "\nN66_F: globals().__setitem__('vh_cli', None) = 1\n")),
               ("H7.14 phan tu chen co tac dung phu", head(hop_le, chen_pt="    globals().__setitem__('_KIEU_C76', ()) or ('VH_Y1_mau', 'a', 'b', 'c121'),")),
               # dạng MỚI của lượt này: câu lệnh được phép, tác dụng phụ lên tên cũ mà (c) theo chữ không thấy
               ("R1 setattr phuong thuc lop cu (RestGia._trang)", head(hop_le + "\nN66_G = setattr(RestGia, '_trang', lambda s, ds, q, khoa: (200, b'{}'))\n")),
               ("R2 __kwdefaults__ cua ham cu (g1)", head(hop_le + "\nN66_H = g1.__kwdefaults__.update(nen=WINDOWS)\n")),
               ("R3 __code__ cua ham cu, giu so dong (vh_rut)", head(hop_le + "\nN66_I = setattr(vh_rut, '__code__', vh_rut.__code__.replace(co_consts=tuple(10 ** 6 if c == 48 else c for c in vh_rut.__code__.co_consts)))\n")),
               ("R4 thuoc tinh mo-dun dung chung (yaml.safe_dump)", head(hop_le + "\nN66_J = setattr(yaml, 'safe_dump', lambda *a, **k: '')\n")),
               ("R5 gia tri trong CA thay ham khac cung ten", head(hop_le + "\nN66_K = CA.update(c93_vh_duong=lambda: None)\n"))]
        gia = n6c(goc, goc)   # master nạp HAI lần, không đổi gì: mọi tên (c) báo ở đây là ĐỎ GIẢ theo chữ
        print("N6 (c) theo chu, master so voi CHINH master:", len(gia), gia, flush=True)
        for nhan, src in mau:
            kc = n6c(goc, src)
            print("N6", nhan, "-> (b) vi pham:", n6b(goc, src), "| (c) so ten bao doi:", len(kc) if type(kc) is list else kc,
                  "| (c) tru do gia:", sorted(set(kc) - set(gia)) if type(kc) is list else kc, flush=True)
    elif mode == "lop":
        for f in ("dac_ta-1", "dac_ta-2", "dac_ta-3"):
            p = subprocess.run(["git", "-C", str(K), "show", f"origin/ops/wp1761-spec-r1:ops/specs/wp1761/review/verdict_lop/{f}.json"], capture_output=True, text=True)
            d = json.loads(p.stdout)
            print(f, d["luot"], d["luc"], d["ket_luan"], "| findings", [(x["id"], x["class_slug"], x["muc"]) for x in d["findings"]],
                  "| bang_lop mo:", sorted(x["class_slug"] for x in d["bang_lop"] if x["trang_thai"] == "mo"))
~~~

</details>

<details>
<summary>quet28.py — quét độc lập 28 ca cũ</summary>

<!-- do: quet28.py -->
~~~python
"""Quét độc lập: chạy 28 ca c93–c120 dưới sys.settrace, thu mọi (dòng dựng khối, lý do, rc, có payload, kết luận job) mà kho đã đi qua.
Chạy từ thư mục chứa VERDICT.md. Chỉ ĐỌC cay-kho."""
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "cay-kho/ops"))
import ci_provenance_test as t   # noqa: E402

LOAI = defaultdict(set)   # (dòng, lý do) -> {ca}
TRUC = defaultdict(set)   # (dòng, lý do) -> {(trạng thái, rc, có payload, kết luận job, hong)}


def tracer_cho(ca):
    ten_ma = str(t.MA)
    def tr(frame, ev, arg):
        co = frame.f_code
        if co.co_filename != ten_ma:
            return None
        if co.co_name == "do_buoc_van_hanh":
            def loc(f, e, a):
                if e == "return" and type(a) is tuple and type(a[0]) is dict:
                    k = a[0]
                    LOAI[(f.f_lineno, k.get("ly_do"))].add(ca)
                    TRUC[(f.f_lineno, k.get("ly_do"))].add((k.get("trang_thai"), k.get("rc_suy_tu_conclusion", "VANG"), k.get("payload") is not None,
                                                            f.f_locals.get("job", {}).get("conclusion"), f.f_locals.get("hong", "-")))
                return loc
            return loc
        if co.co_name == "thu":
            def loc2(f, e, a):
                if e == "line" and f.f_lineno == 681 and not f.f_locals.get("khop_bo"):
                    vh = f.f_locals.get("vh") or {}
                    LOAI[(680, vh.get("ly_do"))].add(ca)
                    TRUC[(680, vh.get("ly_do"))].add((vh.get("trang_thai"), vh.get("rc_suy_tu_conclusion", "VANG"), vh.get("payload") is not None, "-", "-"))
                return loc2
            return loc2
        return None
    return tr


for ca in [c for c in t.CA if c.startswith("c") and 93 <= int(c.split("_")[0][1:]) <= 120]:
    sys.settrace(tracer_cho(ca.split("_")[0]))
    try:
        rc = t.chay_ca(ca)[0]
    finally:
        sys.settrace(None)
    print("CA", ca.split("_")[0], "rc", rc, flush=True)
for (d, ld), cas in sorted(LOAI.items(), key=lambda x: (x[0][0], str(x[0][1]))):
    print("LOAI", d, ld, "| ca:", sorted(cas), "| (tt, rc, payload, job, hong):", sorted(TRUC[(d, ld)], key=repr))
print("SO LOAI (dong, ly do) 28 ca cu di qua:", len(LOAI))
~~~

</details>

<details>
<summary>phu_1766.py — E3 × G, N6 nạp master hai lần, F3 ở dòng 509</summary>

<!-- do: phu_1766.py -->
~~~python
"""Ba phép đo phụ của reviewer wp1766 dac_ta/1. Chạy từ thư mục chứa VERDICT.md; cần `$D/do_1766.py` (trích cùng chỗ). Chỉ ĐỌC cay-kho.
Chế độ: e3g (danh sách lời gọi đường cũ trên 40 ô G + H, và số lời gọi trên K) · n6_hai_lan (N6(c) theo chữ, master nạp hai lần) · f3_509
"""
import importlib.util, inspect, os, runpy, subprocess, sys, tempfile, types
from pathlib import Path

sys.argv, mode = [sys.argv[0], "noop"], sys.argv[1]
g = runpy.run_path(str(Path(__file__).with_name("do_1766.py")), run_name="do1766")
t = g["t"]

if mode == "e3g":
    khop, lech = 0, []
    for nhan, _, _, _, kw in g["GB"] + [("H", None, None, None, g["H"][4])]:
        nk = []
        t.vh(**(dict(kw) | {"sua": g["s_boc"](nk)}))
        ds = [(a, b) for a, b, _ in nk]
        if ds == g["E3"]:
            khop += 1
        else:
            lech.append((nhan, len(ds)))
    print("E3 tren 40 o G + H: khop", khop, "/ 41 | lech:", lech)
    dem = {}
    for k in g["KB"]:
        nk = []
        t.vh(**(dict(k[3]) | {"sua": g["s_noi"](k[3].get("sua"), g["s_boc"](nk))}))
        dem[k[0]] = len(nk)
    print("so loi goi duong cu tren K:", dem)
elif mode == "n6_hai_lan":   # (c) đúng chữ, bộ nạp GIỮ hai mô-đun trong sys.modules (để inspect.getsource tìm được lớp)
    src = subprocess.run(["git", "-C", "cay-kho", "show", "origin/master:ops/ci_provenance_test.py"], capture_output=True, text=True, check=True).stdout
    d = Path(tempfile.mkdtemp(prefix="n6diag_"))
    def nap(ten):
        p = d / f"{ten}.py"
        p.write_text(src, encoding="utf-8")
        spec = importlib.util.spec_from_file_location(ten, p)
        m = importlib.util.module_from_spec(spec)
        sys.modules[ten] = m
        spec.loader.exec_module(m)
        return m
    a, b = nap("n6a"), nap("n6b")   # HAI lần nạp CÙNG mã master: mọi lệch là đỏ giả
    bk, doi = g["s_bk"], []
    for n, v in vars(a).items():
        if n.startswith("__") or n in ("DOT_BIEN", "VH_DAU_GIET", "CA"):
            continue
        w = getattr(b, n)
        if inspect.isfunction(v) or inspect.isclass(v):
            try:
                s = inspect.getsource(v) == inspect.getsource(w)
                dd = bk(getattr(v, "__defaults__", None), getattr(w, "__defaults__", None))
                if not (s and dd):
                    doi.append((n, "getsource" if not s else "__defaults__"))
            except (OSError, TypeError) as e:
                doi.append((n, f"getsource ném {type(e).__name__}"))
        elif isinstance(v, types.ModuleType):
            if v is not w:
                doi.append((n, "module"))
        elif not bk(v, w):
            doi.append((n, f"so co kieu: {type(v).__name__}"))
    print("master nap hai lan, ten bi (c) bao doi:", len(doi))
    for x in doi:
        print("  ", x)
elif mode == "f3_509":   # hai băm sai chung 16 ký tự đầu, đặt ở dòng 509 (ngoài K19)
    neo = '        return ra("failed", "job_khong_success", byte)\n'
    sig = {}
    for k in "01":
        thay = f'        return ra("failed", "job_khong_success", byte, payload=kq["payload"] and kq["payload"] | {{"sha256": "f" * 16 + "{k}" * 48}})\n'
        t.MA = g["ban"](f"r_prefix_509_{k}", neo, thay)
        sig[k] = {ca: g["chay"](ca) for ca in ("c121", "c122", "c123")}
        print("F3@509", k, {ca: (v[0], (v[1][0], v[1][1][:90]) if v[0] == 3 else v[1]) for ca, v in sig[k].items()})
    t.MA = g["GOC"]
    print("chu ky c121 khac nhau:", sig["0"]["c121"] != sig["1"]["c121"], "| c122 khac nhau:", sig["0"]["c122"] != sig["1"]["c122"],
          "| c123 (K19) xanh ca hai:", sig["0"]["c123"][0] == sig["1"]["c123"][0] == 0)
~~~

</details>
