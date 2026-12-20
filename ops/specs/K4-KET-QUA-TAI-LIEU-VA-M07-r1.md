# K4-KET-QUA-TAI-LIEU-VA-M07 r1 — tài liệu `{KET_QUA_FILE}` và `--offline-ket-qua`; khoá `try/finally` quanh `_doc_ket_qua`
packet_id: K4-KET-QUA-TAI-LIEU-VA-M07
revision: 1
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Mọi giờ là UTC ngày
20-12-2026. Nền đo: `origin/master` `deda408bd3a2056063ca2eacb62d7a9d11852971` (merge PR #1805, packet #1695), đo 05:25Z.
Đo lại trước mỗi bước công bố (luật L5 của `.claude/skills/soan-spec/SKILL.md`). Quyết định Q1–Q11 do chủ kho chọn trong
phiên `session_015GtxraFkPSaDHtQF83oYdM` ("Q1-Q6: theo khuyến nghị", "Q7-Q11: theo khuyến nghị").

## 1. `packet_id` · `packet_issue`

- `packet_id`: `K4-KET-QUA-TAI-LIEU-VA-M07`
- `packet_issue`: #1806

## 2. `nguon_cap_viec`

Packet khắc phục, kế nhiệm #1695. Nguồn: bản ghi M8 của #1695
https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7880879628 (`no_con_mo` mục 1, 2). Ba mục nợ còn lại
(Windows M3 và `full_mutant_audit` của mã đã land, lỗi thứ 7 của `packet_loop_test` cục bộ, nhánh tạo lại nhầm) xử lý
ngoài packet theo Q1, ghi ở https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7881053866.

## 3. Vấn đề (đo trên nền `deda408`, 05:25Z)

1. **M07 vế 2** (P3, lớp `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`; review mã lượt 4 của #1695, Google Antigravity, launcher
   run `ef607e39`, verdict ở tag `luu-tru/wp1695-r4-lease-hoso`, `ops/specs/K4-VERDICT-CO-BAM/review/ma-4-antigravity/`).
   `.claude/dev/launcher.py:3214–3219` đọc tệp kết quả trong `try`, đóng fd ghim `dfd_kq` trong `finally`. Không ca nào trong
   `.claude/dev/launcher_test.py` khoá hai dòng ấy: reviewer dựng hai đột biến, bỏ cả khối `try/finally`
   (`cm_bo_try_finally_doc_kq`) và bỏ lời gọi `dfd_kq.dong()` trong `finally` (`cm_bo_dfd_kq_dong_o_doc`); cả hai SỐNG,
   giết 0/5 ca `r1695_*`. Khi đó một `BaseException` ném ra trong `_doc_ket_qua` để fd ghim chờ `_FdGhim.__del__` thay vì
   đóng ngay.
2. **Tài liệu.** Revision r4 của #1695 bỏ mục tiêu tài liệu (ADR-0069 Q3 mục 1). Đo `git grep` trên `deda408`: 0 dòng
   chứa `KET_QUA_FILE` hoặc `offline-ket-qua` trong `docs/` và `.claude/skills/`. Mục `{PROMPT_FILE}` có sẵn ở
   `docs/GOI_AGENT_DA_NEN.md:588`; đoạn "bọc bằng `launcher.py run`" ở `.claude/skills/cross-review/SKILL.md:121–127`.
3. **Hợp đồng cần tài liệu hoá** (đọc từ mã trên `deda408`):
   - chỗ giữ `{KET_QUA_FILE}` được thay bằng đường dẫn tuyệt đối `<thư mục lượt>/ket-qua.json` (`_TEN_KET_QUA`); người gọi
     không chọn vị trí;
   - bốn khoá trong `run.json`: `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai`, điền lúc thay chỗ giữ
     (`launcher.py:2882`);
   - `ket_qua_trang_thai` nhận năm giá trị: `khong_chay` (gán lúc thay chỗ giữ, lượt dừng trước khi đọc), và bốn giá trị
     của `_doc_ket_qua` (`launcher.py:1257–1287`): `co`, `vang`, `khong_hop_le`, `khong_doc_duoc`;
   - tệp chỉ được đọc sau `_cho_cay_chet_truoc_bam` (cả cây tiến trình đã chết), đọc một luồng; `ma_thoat` không đổi theo
     trạng thái tệp;
   - `kiem-merge` nhận `--offline-run-json` đi cặp với `--offline-stdout`, hoặc với `--offline-ket-qua` (`packet_loop.py`).

## 4. `review_class`

`sensitive`: chạm `.claude/dev/launcher_test.py` (`.claude/dev/**`). Windows M3 bước 2: `required` (dòng `windows: required`).

## 5. `write_set`

- `.claude/dev/launcher_test.py`
- `docs/GOI_AGENT_DA_NEN.md`
- `.claude/skills/cross-review/SKILL.md`

## 6. `ngoai_pham_vi`

- Không sửa `.claude/dev/launcher.py`, `.claude/dev/packet_loop.py`: mã đã đúng (reviewer đo trực tiếp, Probe 3E:
  `KeyboardInterrupt` trong `_doc_ket_qua` ⇒ `dfd_kq` đóng ngay). Packet chỉ thêm phép đo và tài liệu.
- Không sửa `packet_loop_test.py`: các ca `cong_c_k4v_*` của #1695 đã đủ cho K4.
- Không chép luật protocol hay ADR vào tài liệu; `doctrine-scan` canh.
- Windows M3 và `full_mutant_audit` của mã đã land ở `deda408`: đo ngoài packet (#1695 issuecomment-7881053866).

## 7. `muc_tieu`

1. `.claude/dev/launcher_test.py` — một ca `r1806_dong_fd_khi_doc_kq_nem`: chạy `lenh_run` thật với `{KET_QUA_FILE}` trong
   lệnh con, tiêm `KeyboardInterrupt` vào `_doc_ket_qua` (thay hàm qua thuộc tính module trong phạm vi ca), tắt `gc` trong
   suốt ca, bắt ngoại lệ ra khỏi `lenh_run`, rồi đòi fd ghim của tệp kết quả đã đóng NGAY lúc ấy: `os.fstat` trên số fd đã
   ghi lại ném `OSError` `EBADF`, và thuộc tính `da_dong` của đối tượng `_FdGhim` (`launcher.py:1239–1245`) là `True`. Ca mang thẻ `posix` (khi không có `dir_fd` thì
   `dfd_kq` luôn `None`). Kèm hai đột biến, đều thẻ `posix`, đặt trên `launcher.py`:
   `r1806_bo_try_finally_doc_kq` (thay khối `try/finally` bằng lời gọi trần) và `r1806_bo_dong_trong_finally` (bỏ
   `dfd_kq.dong()` trong `finally`).
2. `docs/GOI_AGENT_DA_NEN.md` — một mục `### \`{KET_QUA_FILE}\` — tệp kết quả của lượt, có băm` đặt NGAY SAU mục
   `{PROMPT_FILE}`, gồm đúng các ý của §3 mục 3 và một ví dụ lệnh
   `kiem-merge … --offline-run-json <run.json> --offline-ket-qua <ket-qua.json>`.
3. `.claude/skills/cross-review/SKILL.md` — ngay sau đoạn "bọc bằng `launcher.py run`" (dòng 121–127), một đoạn cú pháp:
   reviewer ghi `verdict_lop.v1` vào `{KET_QUA_FILE}`; đưa `run.json` và tệp ấy cho
   `kiem-merge --offline-run-json … --offline-ket-qua …`; trỏ về mục mới của `docs/GOI_AGENT_DA_NEN.md`, không chép luật.

## 8. `nghiem_thu`

| id | mục tiêu | phép đo | làm nó ĐỎ |
|---|---|---|---|
| A1 | 1 | `launcher_test.py --lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 1` và lượt chạy trọn: ca xanh trên head, Linux (launcher_test không có cờ chọn ca nào khác) | xoá ca ⇒ ID vắng ⇒ đỏ; ca trên nền `deda408` không tồn tại ⇒ "chưa làm" |
| A2 | 1 | `launcher_test.py --dot-bien`: `r1806_bo_try_finally_doc_kq` và `r1806_bo_dong_trong_finally` mỗi cái GIẾT `r1806_dong_fd_khi_doc_kq_nem` bằng đúng ca ấy, không tín dụng giả | đột biến sống sót ⇒ đỏ. Phản chứng trước packet: dựng hai đột biến trên nền `deda408`, chạy 5 ca `r1695_*` ⇒ cả hai SỐNG (đo lại và ghi; reviewer đã đo `giet 0/5`) |
| A3 | 1 | ca không tự xanh nhờ `__del__`: trong ca, `gc.disable()` trước `lenh_run` và chỉ `gc.enable()` sau khẳng định; ca giữ tham chiếu tới đối tượng `_FdGhim` | đột biến `r1806_bo_dong_trong_finally` phải đỏ cả khi chạy riêng ca 10 lần liên tiếp (`--lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 10` trên bản sao cây đã áp đột biến vào `launcher.py`): 10/10 đỏ; 1 lần xanh ⇒ ca phụ thuộc `gc`, tiêu chí đỏ |
| A4 | 1 | thẻ `posix` có trên ca và cả hai đột biến; Windows (M3) liệt kê ba thứ ấy là `BO QUA`/`KHONG DO DUOC` có lý do, không `hong` | gỡ thẻ `posix` của ca ⇒ trên Windows ca chạy với `dfd_kq = None` và phải đỏ hoặc bỏ qua sai lý do |
| D1 | 2 | đo ngoài giàn trên `docs/GOI_AGENT_DA_NEN.md`: tách đoạn theo dòng trống (khối mã tính là một đoạn), gộp khoảng trắng trong TỪNG đoạn; trong mục bắt đầu bằng tiêu đề `### \`{KET_QUA_FILE}\``, đếm theo TỪNG chuỗi, mỗi chuỗi phải có ≥1 lần: `<thư mục lượt>/ket-qua.json`, bốn tên khoá `ket_qua_tep` `ket_qua_sha256` `ket_qua_byte` `ket_qua_trang_thai`, năm giá trị `khong_chay` `co` `vang` `khong_hop_le` `khong_doc_duoc` (khớp nguyên từ, trong dấu nháy ngược), `--offline-ket-qua`, `_cho_cay_chet_truoc_bam`; mục đứng NGAY SAU mục `{PROMPT_FILE}` (tiêu đề `###` kế tiếp sau tiêu đề `{PROMPT_FILE}`). Nền `deda408`: tiêu đề vắng ⇒ 0 | trên bản sao: ngắt dòng lại giữ chữ ⇒ vẫn xanh; xoá một trạng thái ⇒ đỏ; xoá một tên khoá ⇒ đỏ; đổi `<thư mục lượt>/ket-qua.json` thành đường dẫn khác ⇒ đỏ; dời mục ra cuối tệp ⇒ đỏ (đo đủ năm và ghi) |
| D2 | 2 | mục mới không khai rằng người gọi chọn vị trí tệp: trong mục ấy, 0 khớp (gộp khoảng trắng, không phân biệt hoa thường) các cụm `người gọi chọn`, `tự chọn đường dẫn`, `--ket-qua-file` | thêm câu "người gọi chọn vị trí" ⇒ đỏ |
| S1 | 3 | đo ngoài giàn trên `.claude/skills/cross-review/SKILL.md`: trong đoạn đầu tiên sau đoạn chứa `bản chụp), chứ đừng dán cả prompt vào argv`, gộp khoảng trắng, có ≥1 lần mỗi chuỗi `{KET_QUA_FILE}`, `--offline-ket-qua`, `docs/GOI_AGENT_DA_NEN.md`. Nền `deda408`: 0 | xoá `--offline-ket-qua` ⇒ đỏ; dời đoạn sang mục khác ⇒ đỏ |
| S2 | 2, 3 | `python .claude/dev/packet_loop.py doctrine-scan --root .` rc 0 trên head | chép một câu luật của protocol vào đoạn mới (đột biến trên bản sao) ⇒ rc khác 0; nếu không đỏ, ghi thẳng là `doctrine-scan` không canh câu ấy, không làm tròn thành đạt |
| G1 | mọi | `python scripts/tl.py --selftest` N/N; `launcher_test.py` trọn bộ: tập đỏ trên head ⊆ tập đỏ trên nền `deda408`; `launcher_test.py --dot-bien` không đột biến nào sống sót ngoài tập sống sót của nền; Ruff F delta 0 trên `launcher_test.py`; `git diff --check` sạch | bất kỳ vế nào lệch ⇒ đỏ |
| G2 | mọi | Windows M3 cặp nền/ứng viên (ADR-0060 M3), `full_mutant_audit` M9 trên ứng viên | M3: ca mới đỏ trên Windows ⇒ đỏ; M9: run không success ⇒ đỏ |

Chạy thử trên nền `deda408` trước khi đóng băng: A1, A2 (vế phản chứng), D1, S1 phải ra màu "chưa làm"; D2, S2, G1 xanh
sẵn trên nền là đúng (tiêu chí canh bất biến), răng đến từ đột biến ghi trong cột cuối. A3, A4, G2 chỉ đo được khi có ứng
viên.

Đã chạy thử trên nền `deda408` lúc 05:40Z:
- A2 vế phản chứng: áp từng đột biến vào bản sao `launcher.py`, chạy `--lap-ca <ca> --lan 1` cho năm ca `r1695_thay_moi_vi_tri`,
  `r1695_bam_dung`, `r1695_phan_loai`, `r1695_ket_thuc_som`, `r1695_chup_workspace`: cả hai đột biến SỐNG, 10/10 lượt `qua`.
- D1: 0 tiêu đề `### \`{KET_QUA_FILE}\`` ⇒ "chưa làm". S1: đoạn mốc có 1 lần, `{KET_QUA_FILE}` 0, `--offline-ket-qua` 0 ⇒
  "chưa làm". D2: 0 cụm cấm ⇒ xanh sẵn.

## 9. `tran_*`

Dòng khai ở đầu tệp: `ADR-0055` (trần lời gọi Codex), `ADR-0053` (trần kích thước `sensitive`), `ADR-0069` (dừng sớm).
Ước lượng (đo theo kích thước tương đương của #1695, 05:25Z): 3 tệp, khoảng 80 dòng thêm (ca + hai đột biến khoảng 30,
mục tài liệu khoảng 40, đoạn skill khoảng 6). Không khối `nang_tran`. Review do Google Antigravity thực hiện; không đặt
ngân sách mềm.

## 10. `luat_dung`

- Điểm dừng của protocol §12 và các trần của `ADR-0053`, `ADR-0055`, `ADR-0069` (Q2 trần vòng; Q4 lớp lặp lại). Dẫn theo
  tên, không chép ngưỡng.
- E2: chạm trần cứng của các ADR trên, hoặc cần `nang_tran`, thì hỏi chủ kho kèm số đo và phương án tách.
- E3: phát hiện mã `launcher.py` sai (ca mới không xanh được trên mã hiện hành) ⇒ dừng, báo chủ kho kèm phép đo; không tự
  mở rộng `write_set` sang `launcher.py`.

## 11. `pham_vi_e`

Không chạm E4, E5: packet thêm ca test và tài liệu, không đổi cổng merge, không đổi luật. #1806 không thuộc Mission đã
duyệt hướng nên đặc tả chờ chủ kho duyệt băm.

## 12. `hinh_dang_ke_thua`

Chép từ tám bản `verdict_lop.v1` của #1695 (tag `luu-tru/wp1695-r4-lease-hoso`, `ops/specs/K4-VERDICT-CO-BAM/review/verdict_lop/`).
Đếm theo `ADR-0069` Q4 mục 1: chỉ đếm lượt có kết luận khác `approve`.

| lớp | lượt khác `approve` có lớp | số lần | lần kế tiếp trong packet này |
|---|---|---|---|
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | mã-1, mã-3 | 2 | lần 3 ⇒ ghi sổ `xet_lai_cach_lam` (Q4) |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | đặc tả-1, -2, -3 | 3 (sổ #1695 issuecomment-7870424016) | lần 4; lần 5 là dừng cứng |
| `tuong-thich-windows-ca-va-dot-bien-launcher` | mã-1, mã-3 | 2 | lần 3 ⇒ ghi sổ `xet_lai_cach_lam` |
| `hop-dong-duong-dan-va-toctou-ket-qua` | đặc tả-1, -2, -3 | 3 (sổ #1695 issuecomment-7870423789) | lần 4; lần 5 là dừng cứng |
| `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` | mã-1 | 1 | lần 2 |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | đặc tả-1, -2, -3 | 3 | lần 4; lần 5 là dừng cứng |

Lớp `k4-k5-va-mien-cong-che-nhau`, `sai-luat-luat-dung-va-ma-e` đã đóng ở đặc tả-2 (mỗi lớp 1 lần).

## 13. Thứ tự và lease

Base dự kiến: `deda408`. Đo `ai-dang-giu` cho ba đường dẫn của `write_set` sau `git fetch --prune` trước khi cấp lease.
Nhánh dự kiến: `ops/lease-k4-ket-qua-tai-lieu-va-m07-r1-g1-claude` (lease) và `agent/k4-ket-qua-tai-lieu-va-m07-r1-g1-claude`
(ứng viên); chủ kho cho phép từng nhánh khi cấp lease.

## 14. `chua_do_duoc`

- A3, A4, G2 chỉ đo được trên ứng viên.
- Hành vi của ca trên Windows thật: phụ thuộc lượt M3; ca mang thẻ `posix` nên kỳ vọng bỏ qua có lý do, chưa đo.
- Chưa có phép đo cho câu "mục tài liệu đúng nghĩa": D1, D2 chỉ đo sự có mặt các chuỗi và một cụm cấm. Nghĩa của từng câu
  do reviewer đọc.
