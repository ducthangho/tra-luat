# K4-KET-QUA-TAI-LIEU-VA-M07 r2 — tài liệu `{KET_QUA_FILE}` và `--offline-ket-qua`; khoá `finally` đóng fd ghim quanh `_doc_ket_qua`
packet_id: K4-KET-QUA-TAI-LIEU-VA-M07
revision: 2
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Mọi giờ là UTC ngày
20-12-2026. Nền đo: `origin/master` `deda408bd3a2056063ca2eacb62d7a9d11852971` (merge PR #1805, packet #1695). Mọi số đo
trong r2 chạy lúc 05:50Z–06:15Z trên worktree tách tại nền. Đo lại trước mỗi bước công bố (luật L5 của
`.claude/skills/soan-spec/SKILL.md`). Quyết định Q1–Q11 do chủ kho chọn trong phiên `session_015GtxraFkPSaDHtQF83oYdM`
("Q1-Q6: theo khuyến nghị", "Q7-Q11: theo khuyến nghị"); chủ kho yêu cầu r2: "Soạn r2 cho #1806 vá đủ 8 finding lượt 1 rồi
review Antigravity lượt 2".

## 0. Sửa so với r1

r1: sha256 `f8c2380e7ab5ed6032d0e49d0d08a730a15a557efbb6b5ec19fc39d6fb932b9a`, commit `4793dbc`. Review đặc tả lượt 1 (Google
Antigravity, launcher run `f2bfd246`, 989.4s, `ma_thoat` 0; verdict ở
`ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07/review/dac_ta-1-antigravity/`, commit `f1356e9`): `changes_requested`, 4 P1, 3 P2, 1 P3.
Trục "revision đặc tả đã qua review" của `ADR-0069` Q2: r1 đã dùng 1. Sổ `xet_lai_cach_lam` cho lần xuất hiện thứ ba (tính
kế thừa) của ba lớp: #1806 issuecomment-7881326624 (`tuong-thich-windows-ca-va-dot-bien-launcher`), -7881326718
(`tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`), -7881326831 (`sai-so-lieu-tham-chieu-va-phan-loai-nen`).

Cách làm mới, theo ba mục sổ ấy: mọi câu §3 về mã kèm `tệp:dòng` đọc lại ở nền; mọi tiêu chí kèm phép đo và đột biến ĐÃ
CHẠY trước khi gửi review, với bản nháp thật của thứ cần làm. Bản nháp và công cụ đo nằm ở
`ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07/bang-chung/` (§8.1). Chúng là bằng chứng của đặc tả, không phải mã của packet.

| finding lượt 1 (mức, lớp) | sửa ở r2 |
|---|---|
| S01 (P1, `tuong-thich-windows-ca-va-dot-bien-launcher`): "thẻ `posix` trên ca" không tồn tại; Windows `BO QUA` mâu thuẫn K6 | ca chạy cả hai nền như `r1695_ket_thuc_som`: không `dir_fd` thì khẳng định `dfd_kq is None` và ngoại lệ ra nguyên ⇒ `qua`; chỉ bốn đột biến mang phần tử thứ tư `("posix", …)`. Đo mô phỏng (`_CO_DIR_FD = False`): ca `qua` |
| S02 (P1, `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`): đọc `da_dong` thẳng; `gc.disable()` không chặn `__del__`; thiếu đường thường, đột biến `except BaseException` lọt; trạng thái `gc` rò | đọc `getattr(g, "da_dong", False)`; giữ tham chiếu mạnh tới `_FdGhim` qua hàm bọc `_doc_ket_qua`; ca đo cả đường thường lẫn đường `KeyboardInterrupt`; đòi fd còn mở lúc vào; khôi phục `gc` và đóng fd sót trong `finally` của ca. Bốn đột biến, đo cả bốn chết bằng `TinHieuChotCa` |
| S03 (P1, cùng lớp): `doctrine-scan --root .` không quét `docs/` | S2 thêm `--path docs/GOI_AGENT_DA_NEN.md`, đòi dòng dương `đã quét 13 tệp, 0 chỗ chép`; đột biến chép câu protocol 14 từ vào từng chỗ mới ⇒ rc 6 (đã đo). §6 và §14 khai đúng phạm vi canh |
| S04 (P2, cùng lớp): D1/D2/S1 đếm từ khoá rời, D2 chỉ có vế âm, đỏ oan câu đúng | D1 đòi 14 lời khẳng định TRỌN trong một đoạn đã nối dòng, biên mục chốt bằng tiêu đề nguyên văn; D2 thành vế âm đi cặp vế dương của D1, có xét cực tính; S1 đòi ba lời khẳng định trọn. 13 đột biến đo đúng màu, gồm hai phản chứng của reviewer |
| S05 (P1, `sai-luat-luat-dung-va-ma-e`): gộp trần ADR-0069 vào E2; mã E thiếu phần mang theo; hai câu nhắc chủ kho thiếu mã | §10 viết lại theo `ADR-0069` Q3 và bảng `ADR-0067`; §11, §13 gắn mã |
| S06 (P2, cùng lớp): §12 không áp luật kế thừa Q3 | §12 tách số lần ở #1695 và số kế thừa (2), thêm nghĩa vụ sổ cho từng lần |
| S07 (P2, `sai-so-lieu-tham-chieu-va-phan-loai-nen`): §3 khai quá mạnh `_cho_cay_chet_truoc_bam`, sai thời điểm điền khoá, thiếu vế không có chỗ giữ và vế dùng cả hai cờ | §3 mục 3 viết lại từ mã, mỗi câu kèm `tệp:dòng` |
| S08 (P3, cùng lớp): dòng `121`; lý do §4; thiếu `doc-claims-check`; khối nền thiếu số | sửa `122–127`; §4 theo `ops/lease_publish.py`; G1 thêm `doc-claims-check`; §8.2 ghi đủ số nền |

## 1. `packet_id` · `packet_issue`

- `packet_id`: `K4-KET-QUA-TAI-LIEU-VA-M07`
- `packet_issue`: #1806

## 2. `nguon_cap_viec`

Packet khắc phục, kế nhiệm #1695. Nguồn: bản ghi M8 của #1695
https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7880879628 (`no_con_mo` mục 1, 2). Ba mục nợ còn lại
xử lý ngoài packet theo Q1, ghi ở https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7881053866.

## 3. Vấn đề (đo trên nền `deda408`)

1. **M07 vế 2** (P3, lớp `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`; review mã lượt 4 của #1695, Google Antigravity, launcher
   run `ef607e39`, verdict ở tag `luu-tru/wp1695-r4-lease-hoso`, `ops/specs/K4-VERDICT-CO-BAM/review/ma-4-antigravity/`).
   `.claude/dev/launcher.py:3214–3219` gọi `_doc_ket_qua` trong `try`, đóng fd ghim `dfd_kq` trong `finally`. Đo lúc 05:40Z:
   hai đột biến (bỏ `try/finally` giữ lời gọi trần; `finally: pass`) đều SỐNG trước năm ca `r1695_*` (10/10 lượt `qua`).
   `_FdGhim` (`launcher.py:1239–1245`) tạo `da_dong` lười trong `dong()` và đặt `__del__ = dong`.
2. **Tài liệu.** Đo `git grep` trên `deda408`: 0 dòng chứa `KET_QUA_FILE` hoặc `offline-ket-qua` trong `docs/` và
   `.claude/skills/`. Mục `{PROMPT_FILE}` ở `docs/GOI_AGENT_DA_NEN.md:588–604`, mục kế tiếp
   `### Neo theo *kho*, không theo đường dẫn` ở dòng 606. Đoạn "Dạng này KHÔNG dùng được khi bọc bằng `launcher.py run`" ở
   `.claude/skills/cross-review/SKILL.md:122–127`.
3. **Hợp đồng cần tài liệu hoá** (đọc lại từ mã `deda408`):
   - `launcher.py:2880`: `co_kq` đúng khi một đối số bất kỳ của lệnh chứa `{KET_QUA_FILE}`. Chỗ giữ được thay ở MỌI lần xuất
     hiện, kể cả lồng trong đối số, bằng đường dẫn tuyệt đối `<thư mục lượt>/ket-qua.json` (`_TEN_KET_QUA`). Người gọi không
     có cờ chọn vị trí.
   - `launcher.py:2881–2882`: khi `co_kq`, bốn khoá `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai`
     (giá trị đầu `khong_chay`) điền ngay lúc lập bản ghi lượt sau `_cap_id`, TRƯỚC khi kiểm prompt và trước khi thay chỗ giữ
     trong lệnh con. Lỗi chốt hay probe trước `_cap_id` không có bốn khoá. Lệnh không có `{KET_QUA_FILE}` thì `run.json`
     không có khoá `ket_qua_*` nào.
   - `launcher.py:1257–1291`, `_doc_ket_qua` trả: `co` (tệp thường, đọc được; kèm băm và số byte của đúng lần đọc), `vang`
     (`FileNotFoundError`), `khong_hop_le` (không phải tệp thường: symlink, thư mục, FIFO; hoặc nền không có `dir_fd` mà danh
     tính thư mục lượt đổi, hay reparse point, hay `(st_dev, st_ino)` lệch), `khong_doc_duoc` (tệp thường mà mở hay đọc lỗi).
     Cộng `khong_chay` ⇒ năm giá trị.
   - `launcher.py:3141–3145`, `619–646`: `_cho_cay_chet_truoc_bam` đợi cây tiến trình chết, CÓ HẠN; hết hạn, bị ngắt hay nền
     không dò được thì ghi `log_bam_cay_da_chet = False`. `launcher.py:3214–3219`: tệp vẫn được đọc sau phép đợi ấy, cùng
     mốc với băm `stdout.log`/`stderr.log`, một lần, một luồng (`_doc_fd_tron`). `ma_thoat` không đổi theo trạng thái tệp.
   - `packet_loop.py:3926–3968`: `kiem-merge` nhận `--offline-run-json` cùng `--offline-stdout`, `--offline-ket-qua`, hoặc cả
     hai (khi có cả hai thì cả hai vế phải đạt). Với `--offline-ket-qua`: `run.json` có `ket_qua_trang_thai == "co"` và
     `ket_qua_sha256` khớp băm tệp; tệp là `verdict_lop.v1` hợp lệ nội tại, `packet_id` khớp lease, `doi_tuong` là head,
     `ket_luan == "approve"`; P3 mở trong tệp đổ vào K5.

## 4. `review_class`

`sensitive`. Đo: `ops/lease_publish.py` `_tinh_lop_tu_write_set` trên từng đường dẫn của `write_set` trả `sensitive` qua
nhánh mặc định fail-closed (không đường nào có trong `_BANG_LOP`, `ops/lease_publish.py:59–67`, `394–395`; đo của reviewer
lượt 1, mục S08). Windows M3: `required` theo bước 2 vì diff chạm `.claude/dev/**` (và dòng `windows: required`);
`full_mutant_audit` bắt buộc theo M9.

## 5. `write_set`

- `.claude/dev/launcher_test.py`
- `docs/GOI_AGENT_DA_NEN.md`
- `.claude/skills/cross-review/SKILL.md`

## 6. `ngoai_pham_vi`

- Không sửa `.claude/dev/launcher.py`, `.claude/dev/packet_loop.py`: mã đã đúng (ca nháp xanh trên nền, §8.2).
- Không sửa `packet_loop_test.py`: các ca `cong_c_k4v_*` của #1695 đã phủ K4.
- Không thêm công cụ đo vào kho: `kiem_tai_lieu.py`, `dot_bien_tai_lieu.py` là bằng chứng của đặc tả (§8.1), chạy ngoài giàn.
- Tài liệu không chép luật protocol. `doctrine-scan` chỉ canh n-gram nguyên văn từ `docs/PROTOCOL_DA_PHIEN.md` (≥10 từ với
  skill, ≥15 với `CLAUDE.md`) và `FORBIDDEN_DOCTRINE_PHRASES`; nó không đọc `docs/adr/` và không bắt câu ngắn hay diễn đạt
  lại (nợ `INV-20-CHI-DO-CHEP-NGUYEN-VAN` của `ADR-0068`). Phần ấy do reviewer đọc.
- Tài liệu không ghi tên ca test trong dấu nháy ngược (quy tắc L12 của `doc-claims-check`).
- Windows M3 và `full_mutant_audit` của mã đã land ở `deda408`: đo ngoài packet (#1695 issuecomment-7881053866).

## 7. `muc_tieu`

1. `.claude/dev/launcher_test.py` — một ca `r1806_dong_fd_khi_doc_kq_nem` và bốn đột biến, theo bản nháp
   `bang-chung/ca_nhap.py` (§8.1). Ca:
   - thay `m._doc_ket_qua` của module thử (`_tai_launcher_thu`) bằng hàm bọc: ghi lại `dfd` nhận được (giữ tham chiếu mạnh
     tới `_FdGhim`), khi `dfd` khác `None` thì `os.fstat(dfd)` (fd phải còn mở lúc vào), ném `KeyboardInterrupt` ở vòng
     `nem=True`, ngược lại gọi hàm gốc;
   - hai vòng `nem=False`, `nem=True`, mỗi vòng chạy `lenh_run` thật qua `_r1695_trong` với `{KET_QUA_FILE}` trong lệnh con;
     đòi đúng một lần gọi hàm bọc; `nem=True` thì `KeyboardInterrupt` ra khỏi `lenh_run`; `nem=False` thì lượt trả `0`;
   - có `dir_fd`: `getattr(g, "da_dong", False) is True` và `os.fstat(int(g))` ném `OSError` `EBADF`; không `dir_fd`: `g is None`;
   - `gc.disable()` trong ca; `finally` của ca khôi phục hàm gốc, gọi `dong()` cho mọi fd còn giữ, trả `gc` về trạng thái trước ca.
   Kèm `import gc` ở đầu tệp (nền chưa import). Bốn đột biến trên `.claude/dev/launcher.py`, đích `r1806_dong_fd_khi_doc_kq_nem`,
   mỗi cái mang phần tử thứ tư `("posix", "khong dir_fd thi dfd_kq luon None (#1806)")`:
   - `r1806_bo_try_finally_doc_kq`: bỏ `try/finally`, giữ lời gọi đóng sau lời gọi đọc (chỉ hỏng đường ngoại lệ);
   - `r1806_bo_dong_trong_finally`: `finally: pass` (hỏng cả hai đường);
   - `r1806_finally_thanh_except`: `except BaseException:` đóng rồi `raise` (chỉ hỏng đường thường);
   - `r1806_dong_truoc_doc`: đóng `dfd_kq` trước lời gọi đọc.
2. `docs/GOI_AGENT_DA_NEN.md` — mục `### \`{KET_QUA_FILE}\` — tệp kết quả của lượt, có băm` đặt NGAY SAU mục `{PROMPT_FILE}`
   (trước `### Neo theo *kho*, không theo đường dẫn`), nội dung theo §3 mục 3, theo bản nháp `bang-chung/muc_nhap.md` (§8.1).
   Đạt khi D1, D2 đạt; câu chữ có thể khác bản nháp miễn giữ 14 lời khẳng định của D1.
3. `.claude/skills/cross-review/SKILL.md` — một đoạn ngay sau đoạn kết bằng `bản chụp), chứ đừng dán cả prompt vào argv.`
   (dòng 127): dặn reviewer ghi `verdict_lop.v1` vào `{KET_QUA_FILE}`, đưa `run.json` và tệp ấy cho
   `kiem-merge --offline-run-json … --offline-ket-qua …`, trỏ về mục mới của `docs/GOI_AGENT_DA_NEN.md`. Chỉ cú pháp.

## 8. `nghiem_thu`

| id | mục tiêu | phép đo | làm nó ĐỎ |
|---|---|---|---|
| A1 | 1 | `launcher_test.py --lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 3` và lượt chạy trọn: ca `qua` 3/3, Linux | nền: `--lap-ca` không có ID ⇒ rc 2 (đã đo); xoá ca ⇒ đỏ |
| A2 | 1 | `launcher_test.py --dot-bien`: bốn đột biến `r1806_*` mỗi cái GIẾT `r1806_dong_fd_khi_doc_kq_nem` bằng `TinHieuChotCa` của chính ca ấy | một đột biến sống, hay chết bằng lỗi khác (tín dụng giả) ⇒ đỏ |
| A3 | 1 | ca không xanh nhờ `__del__`: `r1806_bo_dong_trong_finally` (không ai đóng fd tường minh) phải làm ca đỏ 10/10 lượt `--lap-ca … --lan 10` trên bản sao đã áp đột biến | 1 lượt xanh ⇒ ca dựa vào `__del__` ⇒ đỏ |
| A4 | 1 | không `dir_fd`: ca `qua` (Windows thật trong M3; trên Linux mô phỏng `_CO_DIR_FD = False` bằng cách bọc `_tai_launcher_thu`); bốn đột biến báo `KHONG DO DUOC` có lý do | ca `hong` hay `BO QUA` trên Windows ⇒ đỏ (K6 đòi mọi ca `passed`); gỡ phần tử `("posix", …)` của một đột biến ⇒ trên Windows nó báo `SAI` vì ca vẫn `qua` |
| D1 | 2 | `python -I bang-chung/kiem_tai_lieu.py <gốc kho>`: mục chốt bằng tiêu đề nguyên văn, kết thúc trước tiêu đề `#{1,3} ` kế tiếp, tiêu đề `###` liền trước là mục `{PROMPT_FILE}`; tách đoạn theo dòng trống (khối ``` là một đoạn), gộp khoảng trắng; mỗi lời khẳng định trong danh sách `D1` của công cụ (14 cái: vị trí và mọi lần xuất hiện; launcher tự cấp, người gọi không chọn; bốn khoá khi có chỗ giữ; không khoá khi không có; năm trạng thái, mỗi cái một gạch đầu dòng; đọc một lần một luồng sau `_cho_cay_chet_truoc_bam`; đợi có hạn mà vẫn đọc; `ma_thoat` không đổi; ví dụ lệnh `kiem-merge` đủ hai cờ; quy tắc kết hợp `--offline-stdout`/`--offline-ket-qua`) phải nằm TRỌN trong một đoạn | đột biến đã đo, §8.2 |
| D2 | 2 | cùng công cụ: trong mục, 0 lời khẳng định ngược cực tính: `người gọi (tự) chọn (vị trí\|đường dẫn)` không đứng sau `không `, `đọc trước \`_cho_cay_chet_truoc_bam\``, `\`ma_thoat\` … đổi theo`, `đường dẫn tương đối`, `đọc (hai\|nhiều) lần`. Đi cặp vế dương của D1 (L6 a) | đột biến đã đo, §8.2; câu đúng "không có cờ `--ket-qua-file` và người gọi không được tự chọn đường dẫn" vẫn ĐẠT |
| S1 | 3 | cùng công cụ: đoạn liền sau đoạn mốc (kết bằng `bản chụp), chứ đừng dán cả prompt vào argv.`) chứa trọn ba lời khẳng định: `` `verdict_lop.v1` vào `{KET_QUA_FILE}` ``; `` `run.json` và tệp ấy cho `kiem-merge --offline-run-json <run.json> --offline-ket-qua <ket-qua.json>` ``; `` mục `{KET_QUA_FILE}` của `docs/GOI_AGENT_DA_NEN.md` `` | đột biến đã đo, §8.2 |
| S2 | 2, 3 | `python .claude/dev/packet_loop.py doctrine-scan --root . --path docs/GOI_AGENT_DA_NEN.md`: rc 0 và dòng `doctrine-scan: sạch — đã quét 13 tệp, 0 chỗ chép doctrine` | chép một câu 14 từ ngoài khối mã của `docs/PROTOCOL_DA_PHIEN.md` vào mục mới ⇒ rc 6; vào đoạn skill mới ⇒ rc 6 (đã đo cả hai, §8.2) |
| G1 | mọi | `python scripts/tl.py --selftest` N/N; `python scripts/tl.py doc-claims-check --strict --json` `ok: true`, `flags: []`; `launcher_test.py` trọn bộ: tập đỏ trên head ⊆ tập đỏ trên nền; `--dot-bien` không đột biến sống ngoài tập sống của nền; Ruff F trên `launcher_test.py` bằng nền (5); `git diff --check` sạch; `git diff --numstat` trong trần `ADR-0053` | bất kỳ vế nào lệch ⇒ đỏ |
| G2 | mọi | Windows M3 cặp nền/ứng viên (`ADR-0060` M3); `full_mutant_audit` M9 trên ứng viên | M3: ca mới không `passed` trên Windows ⇒ đỏ; M9: run không success ⇒ đỏ |

Vế L6 không áp dụng: (d) chữ hay chữ số — D1, D2, S1 không kiểm số lượng viết bằng chữ ("bốn khoá", "năm giá trị" chỉ là
lời văn; phép đo đòi chính tên từng khoá, từng trạng thái); (e) không tiêu chí nào khai "không cổng nào cưỡng chế".

### 8.1 Bằng chứng của đặc tả

Thư mục `ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07/bang-chung/` (sha256):
- `ca_nhap.py` `9a4871e20340845ffac04f6b88fc0c9ba0665f69577a0c360fba098a5ba41219` — bản nháp ca, chèn trước `def _r1695_trong(`.
- `muc_nhap.md` `f5fa9b381bf81a754809db66a9373ca26e19c9cbee16b5a848948ecc6ec062ca` — bản nháp mục tài liệu.
- `kiem_tai_lieu.py` `ee27d746d151f210c5adda3c20ce91ec581e555539db5df24aa803d7194112dd` — công cụ D1, D2, S1.
- `dot_bien_tai_lieu.py` `3e5dbd3a0e707d023dad65d3c4dc9de5686ea10e124d0ef8ad3205d08fb15dc9` — 13 đột biến tài liệu.

### 8.2 Đã đo (nền `deda408`, bản nháp áp trên worktree tách tại nền)

- A1, nền: `--lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 1` ⇒ `khop 0 ca (khong ca nao)`, rc 2. Bản nháp: `3/3 qua`.
- A2, bản nháp, mỗi đột biến áp vào bản sao `launcher.py`, `--lap-ca … --lan 1`: bỏ `try/finally` ⇒ `TinHieuChotCa: nem=True:
  fd ghim chua dong ngay`; `finally: pass` ⇒ `TinHieuChotCa: nem=False: …`; `except BaseException` ⇒ `TinHieuChotCa:
  nem=False: …`; đóng trước khi đọc ⇒ `TinHieuChotCa: nem=False: … kq=(OSError(9, 'Bad file descriptor') …`. Bốn/bốn chết
  bằng tín hiệu của ca. (Bản nháp đầu không đòi `rc 0` ở đường thường nên đột biến thứ tư chỉ chết ở vòng `nem=True`; đã thêm vế ấy.)
- Phản chứng trước packet (05:40Z): hai đột biến đầu SỐNG trước năm ca `r1695_*`, 10/10 lượt `qua`.
- A4 mô phỏng: bọc `_tai_launcher_thu` đặt `_CO_DIR_FD = False` ⇒ ca `qua`.
- D1, D2, S1, nền: `D1 DO` (tiêu đề vắng), `D2 DO` (không có mục để đo), `S1 DO` (thiếu cả ba). Bản nháp: cả ba `DAT`, rc 0.
- 13 đột biến tài liệu (`dot_bien_tai_lieu.py`), 13/13 đúng màu: ngắt dòng lại giữ chữ ⇒ D1, D2 `DAT`; xoá trạng thái
  `vang` ⇒ D1 `DO`; `sau` → `trước` ⇒ D1 `DO`; thêm câu "đọc trước" ⇒ D2 `DO`; "người gọi chọn vị trí" ⇒ D1, D2 `DO`; dời
  mục ra cuối tệp ⇒ D1 `DO`; tách câu bốn khoá bằng dòng trống ⇒ D1 `DO`; đổi hậu tố `ma_thoat` ⇒ D1 `DO`; thêm câu đúng của
  reviewer (S04) ⇒ D1, D2 `DAT`; thêm "đường dẫn tương đối do người gọi tự chọn" ⇒ D2 `DO`; S1 xoá `verdict_lop.v1` ⇒ `DO`;
  S1 ngắt dòng lại ⇒ `DAT`; S1 chen một đoạn giữa mốc và đoạn mới ⇒ `DO`.
- S2: nền và bản nháp `sạch — đã quét 13 tệp, 0 chỗ chép doctrine`, rc 0; chép 14 từ của protocol vào mục mới ⇒ rc 6;
  vào đoạn skill mới ⇒ rc 6.
- G1 phần đo được: `doc-claims-check --strict --json` nền và bản nháp `ok: true`, `flags: 0`, `files_scanned: 136`; Ruff F
  `launcher_test.py` nền 5, bản nháp 5; `git diff --numstat` bản nháp: `launcher_test.py` +46, `GOI_AGENT_DA_NEN.md` +34,
  `cross-review/SKILL.md` +5 (3 tệp, +85, 0 dòng xoá).

## 9. `tran_*`

Dòng khai ở đầu tệp: `ADR-0055` (trần lời gọi Codex), `ADR-0053` (trần kích thước `sensitive`), `ADR-0069` (dừng sớm). Bản
nháp đo +85 dòng thêm trên 3 tệp (§8.2). Không khối `nang_tran`. Review do Google Antigravity thực hiện; không ngân sách mềm.

## 10. `luat_dung`

- Điểm dừng: protocol §12; trần `ADR-0053`, `ADR-0055`; `ADR-0069` Q2 (bốn trục trần), Q3 (chạm trần hay dừng cứng của Q4
  thì phiên tự chọn thu hẹp ở trục revision đặc tả, hay tách; không `nang_tran`, không hỏi chủ kho; ghi sổ
  `uy_quyen_quyet_dinh.v1`), Q4 (lớp lặp: từ lần ba mỗi lần một mục sổ `xet_lai_cach_lam` mới; lần năm dừng cứng).
- E1 (bế tắc sau `xet_lai_cach_lam`): mang theo gốc rễ, các phương án đã thử và vì sao hỏng, một đề xuất.
- E2 (tài nguyên hay quyền chủ kho giữ; không gồm trần của Q2): duyệt băm đặc tả, cấp lease và cho phép nhánh, duyệt merge
  M7, máy Windows cho M3 không có hay ca đỏ trên Windows, lượt `full_mutant_audit` không chạy được, mở Issue mới khi tách
  theo Q3. Mang theo mức đã dùng, còn thiếu bao nhiêu, để làm gì.
- E3 (bằng chứng đảo một quyết định Q1–Q11, kể cả: ca mới không xanh được trên mã `launcher.py` hiện hành, tức mã sai):
  dừng, không tự mở rộng `write_set`. Mang theo quyết định nào, bằng chứng, hậu quả nếu giữ nguyên.

## 11. `pham_vi_e`

Không chạm E4, E5: packet thêm ca test và tài liệu, không đổi cổng merge, không đổi luật. #1806 không thuộc Mission đã
duyệt hướng nên đặc tả chờ chủ kho duyệt băm (E2).

## 12. `hinh_dang_ke_thua`

Chép từ tám bản `verdict_lop.v1` của #1695 (tag `luu-tru/wp1695-r4-lease-hoso`). Đếm theo `ADR-0069` Q4 mục 1 (chỉ lượt
khác `approve`); kế thừa theo Q3: lớp có từ hai lần ở #1695 tính là đúng hai lần ở #1806.

| lớp | lần ở #1695 (lượt) | kế thừa vào #1806 | #1806 đến nay | lần kế tiếp |
|---|---|---|---|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | 2 (mã-1, mã-3) | 2 | dac_ta-1 (S01) ⇒ lần 3, sổ -7881326624 | lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng, tách |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | 3 (đặc tả-1, -2, -3) | 2 | dac_ta-1 (S02–S04) ⇒ lần 3, sổ -7881326718 | lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng, tách |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | 3 (đặc tả-1, -2, -3) | 2 | dac_ta-1 (S07, S08) ⇒ lần 3, sổ -7881326831 | lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng, tách |
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | 2 (mã-1, mã-3) | 2 | chưa | lần 3 ⇒ sổ; lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng |
| `hop-dong-duong-dan-va-toctou-ket-qua` | 3 (đặc tả-1, -2, -3) | 2 | chưa | lần 3 ⇒ sổ; lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng |
| `sai-luat-luat-dung-va-ma-e` | 1 (đặc tả-1) | không (dưới hai) | dac_ta-1 (S05, S06) ⇒ lần 1 | lần 2; lần 3 ⇒ sổ |

Lớp chỉ có một lần ở #1695 và đã đóng, không kế thừa theo Q3, ghi để tham chiếu (L4): `ro-ri-fd-ghim-ket-qua-khi-ngoai-le`
(mã-1, đóng ở mã-3), `k4-k5-va-mien-cong-che-nhau` (đặc tả-1, đóng ở đặc tả-2).

## 13. Thứ tự và lease

Base dự kiến: `deda408`. Đo `ai-dang-giu` cho ba đường dẫn của `write_set` sau `git fetch --prune` trước khi cấp lease.
Nhánh dự kiến: `ops/lease-k4-ket-qua-tai-lieu-va-m07-r2-g1-claude` (lease) và `agent/k4-ket-qua-tai-lieu-va-m07-r2-g1-claude`
(ứng viên); chủ kho cho phép từng nhánh khi cấp lease (E2).

## 14. `chua_do_duoc`

- A2 trên bảng `DOT_BIEN` thật (`--dot-bien` trọn bộ), A3 10/10, A4 trên Windows thật, G1 trọn bộ, G2: chỉ đo được trên ứng
  viên. A2 và A4 đã đo trên bản nháp bằng `--lap-ca` và mô phỏng.
- `doctrine-scan` không bắt câu chép từ ADR, câu ngắn dưới ngưỡng, hay câu diễn đạt lại (§6); D1, D2 đo sự có mặt và cực
  tính của lời khẳng định, không đo nghĩa của mọi câu khác trong mục. Phần ấy do reviewer đọc.
