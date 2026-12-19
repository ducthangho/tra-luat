# K4-VERDICT-CO-BAM r4 — K4 nhận kết luận review offline từ tệp `verdict_lop.v1` có băm do launcher neo trong `run.json`
packet_id: K4-VERDICT-CO-BAM
revision: 4
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Mọi giờ là UTC
ngày 19-12-2026. Nền đo: `origin/master` `9b76f86` (đo 15:00Z; #1788 merge `c9f5168` và #1796 merge `9b76f86` đã nằm
trong nền). Đo lại trước mỗi bước công bố (luật L5 của `.claude/skills/soan-spec/SKILL.md`). Các quyết định Q1–Q12 do
chủ kho chọn trong phiên `session_015GtxraFkPSaDHtQF83oYdM` ("Q1-Q7: theo khuyến nghị", "Q8-Q12: theo khuyến nghị"). Sau review đặc tả lượt 2, chủ kho đổi Q9 (E3, nguyên văn):
"Đổi Q9: launcher cấp {KET_QUA_FILE} trong thư mục lượt; soạn r3 và review lượt 3". Q9 mới: người gọi không chọn vị
trí; launcher cấp đường dẫn tệp kết quả trong thư mục lượt qua chỗ giữ `{KET_QUA_FILE}`.

## 0. Sửa so với r3 — revision THU HẸP

r3: sha256 `20a1cca523da9fa61f1b8e9d749dddaf80910db92b72849c6fe8709ab2eb07ca`, commit `84a974d`. Review đặc tả lượt 3 (Google
Antigravity, launcher run `c14f225a`, 1068.6s, ma_thoat 0; verdict ở `ops/specs/K4-VERDICT-CO-BAM/review/dac_ta-3-antigravity/`):
`changes_requested`, 0 P0, 0 P1, 2 P2, 1 P3; đối chiếu lượt 2: S02, S04, S10 ĐÃ VÁ THẬT; S01, S06 VÁ SINH LỖI MỚI; mới S11.

Trục "revision đặc tả đã qua review" của `ADR-0069` Q2 đã dùng 3/3 (r1, r2, r3). r4 là revision THU HẸP theo Q3 mục 1:
bỏ mục tiêu 5 của r3 (đoạn tài liệu, tiêu chí D1), không thêm mục nào; `docs/GOI_AGENT_DA_NEN.md` ra khỏi `write_set`;
không có revision thứ năm — lượt review r4 không approve thì tách theo Q3 mục 2. Sổ: chọn thu hẹp
https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7870424244; xét lại cách làm cho lần xuất hiện thứ ba của
hai lớp: https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7870423789 (`hop-dong-duong-dan-va-toctou-ket-qua`),
https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7870424016 (`tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`).
Lịch sử sửa của r2, r3 nằm ở §0 của hai revision ấy.

| finding lượt 3 (mức, lớp) | sửa ở r4 |
|---|---|
| S01 (P2, `hop-dong-duong-dan-va-toctou-ket-qua`): (1a) dùng lại `dfd_luot` mà nền đóng ở dòng 3056–3057; `dir_fd=None` mở theo CWD; ghim lỗi không chốt mã, trạng thái; (1d) tự mâu thuẫn về `ket_qua_tep`, sai vị trí đường probe, sót `KeyboardInterrupt` khi chụp | (1a) fd ghim RIÊNG cho tệp kết quả, không dùng lại fd của khối chụp; nền có `_CO_DIR_FD` mà mở fd lỗi ⇒ đường thoát sớm có tên, mã và trạng thái chốt; không bao giờ gọi `os.open(..., dir_fd=None)`. (1d) bốn khoá điền vào bản ghi lúc thay chỗ giữ, nên MỌI `_ghi_so` sau đó (kể cả `KeyboardInterrupt` khi chụp) mang chúng; đường probe (ghi `run.json` trước lúc thay chỗ giữ) không có bốn khoá |
| S06 (P2, `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`): B6 không bắt bật `--chup-workspace`; không ca nào đo `--chup-workspace` cùng `{KET_QUA_FILE}`; B5 sót đường prompt, ghim lỗi, đột biến `_phong` bất tử theo kiến trúc; B2 bỏ kiểm `ket_qua_tep`; C3 không đo đường người đỏ; B1 không phân biệt đột biến thay một lần | B6 bắt buộc `--chup-workspace`; B5 đo đường prompt đổi, ghim lỗi, `_phong`, probe, với đột biến đặt đúng tầng (bỏ điền khoá lúc thay chỗ giữ); B2 kiểm `ket_qua_tep`; C3 thêm đường người đỏ; B1 đặt hai chỗ giữ trong CÙNG một đối số |
| S11 (P3, `sai-so-lieu-tham-chieu-va-phan-loai-nen`): câu chạy thử trên nền là tàn dư của r2 | §8 cuối sửa theo hợp đồng `{KET_QUA_FILE}` |

## 1. `packet_id` · `packet_issue`

- `packet_id`: `K4-VERDICT-CO-BAM`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1695 (Q1: dùng #1695, chỉ phần K4; tiêu đề Issue sửa cho
  đúng phạm vi khi đăng băm)

## 2. `nguon_cap_viec`

Nợ 2 `K4-DONG-CUOI-STDOUT-KHONG-CHIU-MARKDOWN` của đề xuất #1695 (tách từ bản ghi M8 của wp1683,
https://github.com/ducthangho/tra-luat/issues/1683#issuecomment-7670309225), cộng ca thứ hai #1774
(https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7869205992). Không phải packet khắc phục một packet đã land.

## 3. Vấn đề (đo trên nền `9b76f86`)

1. `kiem-merge` K4, đường review model (`.claude/dev/packet_loop.py`, hàm `k4` trong `cmd_kiem_merge`, dòng 3926–3942 lúc
   đo): đạt khi `run.json` có `head == H`, `trang_thai == "xong"`, `ma_thoat == 0`, `stdout_sha256` khớp tệp stdout, VÀ dòng
   không rỗng cuối cùng của stdout, sau `strip()`, bằng đúng chuỗi `KET_LUAN: approve`.
2. Ca wp1683 (13-12): Codex approve thật nhưng in `**KET_LUAN: approve**` ⇒ K4 đỏ; tốn thêm một lời gọi Codex chỉ để có
   dòng cuối đúng chuỗi.
3. Ca #1774 (19-12): Google Antigravity gọi bằng `agy -p … --output-format json` ghi stdout là MỘT dòng JSON (khoá
   `conversation_id, status, response, duration_seconds, num_turns, usage`); trường `response` (2937 ký tự) không có dòng
   nào chứa `KET_LUAN`. Kết luận nằm trong tệp verdict reviewer tự ghi (`verdict_lop.v1`, `"ket_luan": "approve"`). K4 đỏ
   với mọi cách gọi hiện có; chủ kho phải miễn K4 rồi merge `6bf7c6e`.
4. `run.json` của launcher không có trường nào ghi tệp kết quả: đo trên run `e83564b0` (lượt review #1774) có 47 khoá cấp đầu,
   không khoá nào là tệp đầu ra hay verdict.
5. Nợ `ADR-0069-VERDICT-CHEP-TAY` (`docs/adr/0069-dung-som-vong-va.md`): bản ghi `verdict_lop.v1` do phiên điều phối chép
   thì không có gì chứng minh nó khớp lượt review. Packet này cho một đường chứng minh (băm do launcher ghi lúc lượt kết
   thúc), nhưng KHÔNG bắt buộc mọi bản ghi `verdict_lop.v1` đi đường ấy (xem §6).
6. Bộ kiểm nội tại `_vl_noi_tai` (`.claude/dev/packet_loop.py`, dòng 7638 lúc đo) đã từ chối `ket_luan: approve` khi còn
   lớp mở mức P0–P2, và bác `changes_requested` khi không có lớp mở nào.

## 4. `review_class`

`sensitive`: chạm `.claude/dev/**` và đổi điều kiện merge K4 (E5 của `ADR-0067`).

## 5. `write_set`

- `.claude/dev/launcher.py`
- `.claude/dev/launcher_test.py`
- `.claude/dev/packet_loop.py`
- `.claude/dev/packet_loop_test.py`

Ước tính lúc soạn r4 (chưa đo trên bản vá): khoảng 380 dòng thêm trên 4 tệp, dưới trần `ADR-0053`; không khối `nang_tran`.

## 6. `ngoai_pham_vi`

- Phần K6 của #1695 (`K6-UNKNOWN-KHONG-NHAN-LUOT-WINDOWS`): #1641 và #1663 đã nhận (Q1).
- Đường audit người trước push trên Packet Issue: đề xuất #1582.
- Không bỏ đường cũ (dòng cuối stdout) (Q4).
- Không cho người gọi chọn vị trí tệp kết quả (Q9 mới); không thêm cờ dòng lệnh cho launcher.
- Không bắt buộc mọi bản ghi `verdict_lop.v1` phải có băm neo; `kiem-verdict` giữ nguyên hành vi.
- Không kiểm họ model của reviewer so với executor (Q11; xem §14).
- Tài liệu cho `{KET_QUA_FILE}` và `--offline-ket-qua` trong `docs/GOI_AGENT_DA_NEN.md` (mục tiêu 5 của r3): bỏ ra theo
  thu hẹp `ADR-0069` Q3 mục 1, thành packet kế nhiệm mở sau khi packet này land.
- Không sửa prompt, skill hay adapter review; người gọi tự đặt `{KET_QUA_FILE}` và cờ `--offline-ket-qua` khi dùng.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` — lệnh `run` nhận chỗ giữ `{KET_QUA_FILE}` trong lệnh con (Q9 mới):
   - (1a) Bật khi và chỉ khi có ít nhất một đối số của lệnh con chứa chuỗi `{KET_QUA_FILE}`. Sau `_cap_id`, launcher thay
     MỌI lần xuất hiện, trong mọi đối số, bằng đường dẫn tuyệt đối `<thư mục lượt>/ket-qua.json` (`run_root` đã
     `resolve()`, như `{PROMPT_FILE}`). Tên tệp cố định `ket-qua.json`. Thư mục lượt do `_cap_id` tạo mới nguyên tử, nên
     lúc sinh con tệp chưa thể tồn tại. Ngay lúc thay, bản ghi lượt nhận bốn khoá: `ket_qua_tep` (đường dẫn ấy),
     `ket_qua_trang_thai: "khong_chay"`, `ket_qua_sha256: null`, `ket_qua_byte: null`.
     Ngay trước `_phong`, launcher ghim thư mục lượt bằng một fd RIÊNG cho tệp kết quả, không dùng lại fd của khối chụp
     workspace: nền có `_CO_DIR_FD` thì `_mo_thu_muc_luot(thu_muc)`; không có thì ghi `_danh_tinh(thu_muc)`. Nền có
     `_CO_DIR_FD` mà mở fd ném `OSError`, hay nền không có mà `_danh_tinh` trả `None` ⇒ không sinh con: bản ghi
     `trang_thai: "hong"`, `ly_do_dung: "khong ghim duoc thu muc luot cho {KET_QUA_FILE}"`, bốn khoá giữ `khong_chay`,
     khoá chụp đủ theo `_khoa_chup_som`, đóng `stdout.log`/`stderr.log` và fd đã mở, ghi sổ, rồi `Chan(MA_THAM_SO, …)`.
     Không có lời gọi `os.open(..., dir_fd=None)` nào trên đường tệp kết quả.
   - (1b) Sau khi tiến trình con thoát và SAU `_cho_cay_chet_truoc_bam`, cùng khối băm `stdout.log`/`stderr.log`, launcher
     đọc `ket-qua.json` đúng MỘT luồng và ghi vào `run.json` bốn khoá: `ket_qua_tep` (đường dẫn tuyệt đối đã thay),
     `ket_qua_sha256`, `ket_qua_byte` (số BYTE), `ket_qua_trang_thai`. Nhánh `_CO_DIR_FD`: `os.open("ket-qua.json",
     O_RDONLY | O_NOFOLLOW | O_NONBLOCK, dir_fd=fd)`, `fstat` phải `S_ISREG`. Nhánh không `dir_fd` (Windows): `_danh_tinh`
     của thư mục lượt phải bằng giá trị đã ghi; `lstat` tệp phải `S_ISREG` và không có cờ reparse point; mở rồi so
     `(st_dev, st_ino)` giữa `lstat` và `fstat`, `fstat` phải `S_ISREG`. Trạng thái: `co` khi đọc xong; `vang` khi
     `FileNotFoundError`; `khong_hop_le` khi symlink (kể cả treo), thư mục, FIFO, mọi thứ không `S_ISREG`, reparse point,
     `(st_dev, st_ino)` lệch, hay danh tính thư mục lượt đổi; `khong_doc_duoc` khi mở hay đọc ném `OSError` khác. Trừ
     `co`, băm và byte là `null`. Phân loại dựa trên `lstat`/`fstat` TRƯỚC khi coi lỗi mở là `khong_doc_duoc`, nên thư mục
     trên Windows ra `khong_hop_le`.
   - (1c) `ma_thoat` của lượt không đổi vì trạng thái tệp kết quả; lỗi đọc tệp không làm `lenh_run` ném ra ngoài. fd ghim
     tệp kết quả đóng ở MỘT chỗ ngay sau khi đọc (hay trên đường thoát sớm của (1a), (1d)); khối chụp workspace giữ
     nguyên vòng đời fd của nó.
   - (1d) Không có chỗ giữ thì `run.json` không có khoá nào bắt đầu bằng `ket_qua_`. Có chỗ giữ thì mọi lần ghi `run.json`
     SAU lúc thay chỗ giữ mang bốn khoá của (1a), vì chúng nằm trong bản ghi lượt chứ không gán riêng từng đường; lượt
     kết thúc trước khi sinh con ở đường nào (prompt đổi giữa lúc kiểm và lúc chạy, `KeyboardInterrupt` hay hạn chót khi
     chụp workspace, ghim lỗi ở (1a), `_phong` ném lỗi) thì `run.json` có `ket_qua_trang_thai: "khong_chay"`,
     `ket_qua_tep` là đường dẫn đã thay, băm và byte `null`. Đường ghi `run.json` TRƯỚC lúc thay chỗ giữ (probe hỏng có
     `e.probe`) và đường không ghi `run.json` (`chay_cac_chot`) không có bốn khoá.
   - (1e) Thư mục lượt nằm dưới `--run-root`, ngoài workspace khi người gọi đặt như vậy; reviewer ghi vào qua quyền thư mục
     (vd `agy --add-dir <run-root>`). Launcher không thêm chốt vị trí.
2. `.claude/dev/launcher_test.py` — các ca `r1695_*` cho mục tiêu 1, mỗi ca kèm đột biến (§8), dùng `TinHieuChotCa`.
3. `.claude/dev/packet_loop.py` — `kiem-merge`:
   - (3a) Cờ mới `--offline-ket-qua <tệp>`. Hiện diện của mọi cờ offline xét bằng `is not None`. Có bất kỳ cờ nào trong
     `--offline-run-json`, `--offline-stdout`, `--offline-ket-qua` thì bắt buộc có `--offline-run-json` và ít nhất một
     trong hai `--offline-stdout`, `--offline-ket-qua`; thiếu ⇒ K4 đỏ, kể cả khi có `--human-audit-comment` (Q12; giữ
     luật `ADR-0063`: có cả model và người thì cả hai phải hợp lệ).
   - (3b) Đường mới đọc `--offline-ket-qua` ĐÚNG MỘT LẦN bằng `_doc_json(a.offline_ket_qua, RC_GATE)` (lấy cả đối tượng và
     sha256 trên cùng mảng byte; khoá trùng, `NaN`, `Infinity` bị từ chối). Đạt khi: `run.json` có `head == H`,
     `trang_thai == "xong"`, `type(ma_thoat) is int and ma_thoat == 0`, `ket_qua_trang_thai == "co"`, `ket_qua_sha256`
     bằng sha256 do `_doc_json` trả; đối tượng qua `_vl_noi_tai` (không ném `ValueError`; hàm trả tập lớp `mo`, khác rỗng khi có P3 mở); `packet_id` bằng `packet_id` của lease;
     `doi_tuong == H`; `ket_luan == "approve"`. Với bản ghi đã qua `_vl_noi_tai`, `schema == "verdict_lop.v1"` và
     `loai == "ma"` là HỆ QUẢ (schema do `_vl_noi_tai` cưỡng chế; `doi_tuong` 40 hex chỉ hợp lệ khi `loai == "ma"`), nên
     K4 không thêm phép so riêng cho hai điều ấy (Q3, Q11).
   - (3c) Mọi finding `muc == "P3"` trong `findings` của bản ghi (sau `_vl_noi_tai`, mọi finding đã thuộc lớp `mo`) được
     thêm vào tập P3 mà K5 xét, khoá `("offline", id)`. `id` của finding P3 phải khớp `[A-Za-z0-9_.-]+`, không thì K4 đỏ.
     P3 của một tệp đọc được và qua `_vl_noi_tai` được gom TRƯỚC khi K4 kết luận đỏ vì bất kỳ đường nào khác (Q10).
   - (3d) Đưa cả `--offline-ket-qua` lẫn `--offline-stdout` thì cả hai đường đều phải đạt; một đường đỏ là K4 đỏ (Q4).
   - (3e) Đường cũ (chỉ `--offline-run-json` + `--offline-stdout`) giữ đúng hành vi cũ (Q4).
   - (3f) Đường audit người (`--human-audit-comment`) không đổi, trừ luật hiện diện ở (3a).
   - (3g) Khi K4 được miễn bằng `mien_cong:` (#1788) mà có `--offline-ket-qua` hay `--human-audit-comment`, và K5 đạt, in
     thêm dòng `  MIỄN-HỆ-QUẢ  K5: P3 từ K4 không chắc đầy đủ vì K4 miễn`. Không đổi bảng `phu`, giữ nguyên ca
     `mc_bang_phu_thuoc`.
4. `.claude/dev/packet_loop_test.py` — các ca `cong_c_k4v_*` cho mục tiêu 3; thêm tiền tố `"cong_c_k4v_"` vào nhánh
   `ChotB4` của `chay_suite`; mọi ca ấy ném `ChotB4(tên_ca, …)` khi lệch; ba ca `cong_c_k4_*` và hai đột biến
   `c1106_k4_bo_head`, `c1106_k4_bo_stdout_sha` có sẵn được giữ (cập nhật chuỗi bám nếu mã `k4` đổi).

## 8. `nghiem_thu`

Mỗi tiêu chí: phép đo, rồi đột biến làm nó ĐỎ. Đột biến chạy trên bản sao. Tính là giết khi ca đích đỏ bằng tín hiệu
riêng của chính ca ấy: `TinHieuChotCa` với `launcher_test.py`; `ChotB4(tên_ca, …)` với `packet_loop_test.py` (tiền tố
`cong_c_k4v_` thêm vào nhánh `ChotB4` của `chay_suite`). Mọi kết cục khác là tín dụng giả. Ca có thể treo (FIFO) chạy
launcher trong tiến trình con có hạn giờ; hết giờ là `TinHieuChotCa`, để `--dot-bien` không treo.

| id | mục tiêu | phép đo | đột biến phải làm đỏ |
|---|---|---|---|
| B1 | 1a | qua `main run`, `--run-root` TƯƠNG ĐỐI, lệnh con có MỘT đối số chứa `{KET_QUA_FILE}` HAI lần (vd `a={KET_QUA_FILE};b={KET_QUA_FILE}`) và một đối số khác chứa nó một lần ⇒ con nhận cả ba vị trí là đúng `<thư mục lượt>/ket-qua.json` tuyệt đối, không còn chuỗi nguyên văn `{KET_QUA_FILE}`; `run.json` ngay sau lúc thay (đọc ở lượt mà con chỉ in argv rồi thoát) có `ket_qua_tep` bằng chuỗi ấy | thay một lần mỗi đối số (`replace(..., 1)`); chỉ thay đối số đầu tiên; thay bằng đường dẫn tương đối; thay trước `_cap_id` bằng thư mục khác; đổi tên tệp |
| B2 | 1b | con ghi `ket-qua.json` nội dung UTF-8 nhiều byte (tiếng Việt) rồi thoát 0 ⇒ `co`, `ket_qua_sha256` bằng sha256 đo lại, `ket_qua_byte` bằng số BYTE, `ket_qua_tep` tuyệt đối và bằng đường dẫn con đã nhận. Ca thứ tự: tiêm qua hàm `_cho_cay_chet_truoc_bam` trong tiến trình thử (mẫu `_r387_va`) để hàm ấy ghi tệp khi được gọi, con không ghi ⇒ `co` với băm của nội dung ấy | băm trước `_cho_cay_chet_truoc_bam`; băm đường dẫn thay nội dung; đếm `len(str)` thay số byte; ghi `ket_qua_tep` tương đối |
| B3 | 1b | mỗi ca băm và byte `None`: con không ghi ⇒ `vang`; con tạo symlink tới tệp có nội dung ⇒ `khong_hop_le`; symlink treo ⇒ `khong_hop_le`; thư mục ⇒ `khong_hop_le`; FIFO (chỉ POSIX; ca chạy launcher trong tiến trình con có hạn giờ ngắn, hết giờ ⇒ `TinHieuChotCa`) ⇒ `khong_hop_le`; tiêm `PermissionError` vào hàm mở/đọc (mẫu `r1252_khong_do_duoc`, chạy được cả root lẫn Windows) ⇒ `khong_doc_duoc`, `lenh_run` không ném; con tráo thư mục lượt (đổi tên thư mục lượt, đặt thư mục khác có `ket-qua.json` cũ vào tên ấy) ⇒ không `co` với băm tệp cũ. Ca tráo chạy với cả `_CO_DIR_FD = True` và `_CO_DIR_FD = False` (mẫu `r1252_doi_to_tien_thu_muc_luot`) | theo symlink khi mở; bỏ `S_ISREG`; kiểm tồn tại trước symlink; mở không `O_NONBLOCK`; mở lại theo đường dẫn thay vì fd đã ghim; bỏ kiểm `_danh_tinh` ở nhánh không `dir_fd`; không bắt `OSError` |
| B4 | 1c | con thoát 3 và có ghi ⇒ `ma_thoat == 3`, `co`; con thoát 0 không ghi ⇒ `ma_thoat == 0`, `vang` | đổi `ma_thoat` theo trạng thái tệp |
| B5 | 1d | không có chỗ giữ ⇒ không khoá nào bắt đầu `ket_qua_`. Có chỗ giữ, mỗi đường một ca, mỗi ca `run.json` có bốn khoá, `khong_chay`, `ket_qua_tep` là đường dẫn đã thay, băm và byte `None`: prompt đổi giữa lúc kiểm và lúc chạy; ghim lỗi (tiêm `OSError` vào `_mo_thu_muc_luot` khi `_CO_DIR_FD = True`, và `_danh_tinh` trả `None` khi `_CO_DIR_FD = False`) — kèm `trang_thai == "hong"`, đúng `ly_do_dung` của (1a), rc mã tham số, 0 lần gọi `_phong`; `_phong` ném `OSError`. Có chỗ giữ và probe hỏng có `e.probe` ⇒ `run.json` không có khoá `ket_qua_` | luôn ghi bốn khoá kể cả khi không có chỗ giữ; bỏ điền bốn khoá lúc thay chỗ giữ (mọi ca đường sớm đỏ); bỏ đường thoát ghim lỗi (vẫn sinh con); đổi `ly_do_dung` hay `trang_thai` của đường ghim lỗi; gọi `os.open` với `dir_fd=None` khi ghim lỗi |
| B6 | 1a, 1c, 1e | BẮT BUỘC `--chup-workspace`; `--run-root` ngoài workspace, workspace sạch; con ghi `ket-qua.json` ⇒ lượt `xong`, `snapshot_ket_qua == "sach"`, `ket_qua_trang_thai == "co"` với băm đúng (đo cặp `--chup-workspace` + `{KET_QUA_FILE}` cho lỗi dùng lại fd của khối chụp) | đặt tệp kết quả trong workspace; dùng lại `dfd_luot` của khối chụp (bị đóng trước khi đọc ⇒ không `co`) |
| C1 | 3a, 3b | fixture hợp lệ (run.json có `ket_qua_*` khớp, tệp `verdict_lop.v1` approve, `doi_tuong == H`, `packet_id` khớp lease), KHÔNG `--offline-stdout` ⇒ K4 đạt | bỏ nhánh đường mới; vẫn đòi `--offline-stdout` |
| C2 | 3b | mỗi ca K4 đỏ, các trường khác giữ hợp lệ: băm lệch một byte; `ket_qua_trang_thai: "vang"` nhưng `ket_qua_sha256` vẫn khớp tệp; `trang_thai: "ghi_workspace"` với `ma_thoat 0` và băm khớp; `ma_thoat: False`; `ma_thoat: 1`; `head` khác H; `doi_tuong` khác H (40 hex); `packet_id` khác lease; `ket_luan: "changes_requested"` có một lớp P3 mở; `ket_luan: "blocked"` 0 finding; `ket_luan: "approve"` còn một lớp mở P2; khoá trùng `ket_luan`; giá trị `NaN`; JSON hỏng. Ca đọc một lần: bọc hàm mở tệp trong tiến trình thử, đếm số lần mở đường dẫn `--offline-ket-qua` ⇒ đúng 1; thêm ca tệp đổi nội dung ở lần mở thứ hai ⇒ K4 vẫn kết luận theo lần đọc đầu. Đối chứng (hệ quả của `_vl_noi_tai`, không đòi đột biến riêng): `schema` sai; `loai: "dac_ta"` với `doi_tuong == H` 40 hex | mỗi phép so một đột biến: bỏ `ket_qua_sha256`; bỏ `ket_qua_trang_thai == "co"`; bỏ `trang_thai == "xong"`; bỏ `type(...) is int`; bỏ `== 0`; bỏ `head == H`; bỏ `doi_tuong == H`; bỏ `packet_id`; bỏ `ket_luan == "approve"`; thay `_doc_json` bằng `json.loads`; bỏ gọi `_vl_noi_tai`; đọc lại tệp để băm thay vì dùng sha của `_doc_json` |
| C3 | 3c | bản ghi approve có lớp mở P3 (`F07`), không `mien_p3` ⇒ K5 đỏ nêu `offline:F07`; thêm dòng `mien_p3: <H> offline:F07` của chủ kho ⇒ K5 đạt; `id` P3 là `F 07` ⇒ K4 đỏ; `id` P3 là `F07,F08` ⇒ K4 đỏ. Gom trước kết luận đỏ của đường khác: (a) đưa thêm `--offline-stdout` có dòng cuối `**KET_LUAN: approve**` (đường cũ đỏ) ⇒ K5 vẫn nêu `offline:F07`; (b) đưa thêm `--human-audit-comment` đỏ (bản ghi sai `reviewed_sha`) ⇒ K5 vẫn nêu `offline:F07` | không đẩy P3; đẩy `class_slug` thay `id`; đổi tiền tố `offline`; bỏ kiểm mẫu `id`; chỉ cấm khoảng trắng; kiểm đường cũ và `_die` trước khi gom P3; chạy `_human_merge` và để nó ném trước khi gom P3 |
| C4 | 3a, 3d, 3f | cả hai đường: tệp approve + stdout `changes_requested` ⇒ đỏ; tệp `changes_requested` (P3 mở) + stdout `KET_LUAN: approve` ⇒ đỏ; cả hai approve ⇒ đạt. Nửa cặp: `--offline-ket-qua` không `--offline-run-json` ⇒ đỏ; `--offline-run-json` một mình ⇒ đỏ; `--human-audit-comment` hợp lệ + `--offline-ket-qua` không `--offline-run-json` ⇒ đỏ. Chuỗi rỗng: `--human-audit-comment` hợp lệ + `--offline-ket-qua ""` ⇒ đỏ; `--offline-run-json` + `--offline-stdout` hợp lệ + `--offline-ket-qua ""` ⇒ đỏ | `or` thay `and` giữa hai đường; kiểm hiện diện bằng giá trị thật thay `is not None`; giữ nhánh `return` sớm của đường người |
| C5 | 3e | ba ca có sẵn `cong_c_k4_head`, `cong_c_k4_ma_thoat`, `cong_c_k4_stdout` vẫn đỏ đúng chỗ; fixture cũ hợp lệ (chỉ stdout) vẫn đạt | — (canh hồi quy; răng từ ba ca và hai đột biến `c1106_k4_*` có sẵn) |
| C6 | 3e | stdout JSON một dòng mà trường `response` chứa `\nKET_LUAN: approve` (dạng ca #1774), KHÔNG `--offline-ket-qua` ⇒ K4 đỏ | nới phép so dòng cuối sang "chứa chuỗi" |
| C7 | 3g | `mien_cong: <H> K4 …` của chủ kho, K5 đạt: có `--offline-ket-qua` đỏ (head sai) ⇒ stderr có đúng dòng `MIỄN-HỆ-QUẢ  K5: P3 từ K4 không chắc đầy đủ vì K4 miễn`; có `--human-audit-comment` đỏ, không `--offline-ket-qua` ⇒ có dòng ấy; chỉ `--offline-run-json` + `--offline-stdout` đỏ ⇒ không có dòng ấy; không miễn K4 ⇒ không có; miễn K4 mà K5 đỏ ⇒ không có | bỏ dòng in; in cả khi K4 không miễn; bỏ vế đường người; in cả khi chỉ có đường stdout; bỏ vế K5 đạt |
| G1 | mọi mục | `python3 .claude/dev/launcher_test.py` N/N; `python3 .claude/dev/launcher_test.py --dot-bien` không đột biến nào sống; `python3 .claude/dev/packet_loop_test.py` (chạy cả `MUTANTS`) N/N và 0 tín dụng giả; ruff F delta so master = 0; `doctrine-scan --root .` in `sạch`, số tệp > 0, `0 chỗ chép doctrine` | — |
| G2 | mọi mục | Windows M3 cặp nền/ứng viên trên máy chủ kho (`ADR-0057`), dùng `.claude/dev/chay-cong-windows.ps1` hay mẫu giữ handle tiến trình; `full_mutant_audit` M9 (`ci-dot-bien-du.yml`) trên exact head | — |

Chạy thử trên nền `9b76f86` trước khi đóng băng: B1–B6 ra màu "chưa làm" vì `{KET_QUA_FILE}` không được thay và
`run.json` thiếu khoá `ket_qua_*` (lượt vẫn `rc=0`); C1–C4 và C7 ra "chưa làm" vì cờ `--offline-ket-qua` chưa tồn tại
(lỗi tham số) hay thiếu dòng `MIỄN-HỆ-QUẢ`; C5 và C6 xanh sẵn trên nền là đúng (răng từ đột biến).

## 9. `tran_*`

Các dòng khai ở đầu tệp: `ADR-0055` (trần lời gọi), `ADR-0053` (trần kích thước `sensitive`), `ADR-0069` (dừng sớm).
Không khối `nang_tran`.

## 10. `luat_dung`

- (i) Điểm dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và trần, dừng cứng của `ADR-0069` (Q2–Q4). Đặc tả mang
  `tran_dung_som: ADR-0069`, nên chạm trần hay dừng cứng thì đi đường thu hẹp hoặc tách theo `ADR-0069` Q3; không khối
  `nang_tran`, không hỏi E2 vì trần.
- (ii) E5 (`ADR-0067`, sửa mã cổng merge K4): duyệt băm đặc tả này và mọi revision mở rộng `write_set`, cấp lease, duyệt
  merge M7. Mang theo: diff (hay băm đặc tả), lý do, ai được thêm quyền gì (ở đây: không ai thêm quyền; K4 nhận thêm một
  nguồn bằng chứng).
- (iii) E2: máy Windows của chủ kho cho M3 không sẵn quá hạn, hết quota CI cho `full_mutant_audit`, hay credential
  reviewer chết. Mang theo: mức đã dùng, còn thiếu bao nhiêu, để làm gì.
- (iv) E3: bằng chứng cho thấy một quyết định Q1–Q12 không đạt mục tiêu. Mang theo: quyết định nào, bằng chứng, hậu quả
  nếu giữ nguyên.

## 11. `pham_vi_e`

Chạm E5 (`ADR-0067`): đổi điều kiện merge K4. Không chạm E4. Đặc tả chờ chủ kho duyệt băm.

## 12. `hinh_dang_ke_thua`

`khong_ap_dung`: không phải packet khắc phục. Lớp liên quan đã ghi ở nguồn: `K4-DONG-CUOI-STDOUT-KHONG-CHIU-MARKDOWN`
(2 ca: wp1683, #1774).

## 13. Thứ tự và lease

- Đo `ops/lease_publish.py ai-dang-giu` lúc 15:00Z: `.claude/dev/packet_loop.py` bị giữ bởi `wp1796-r1-g1-claude` (#1796,
  tới 2026-12-20T05:51:27Z) và `mien-cong-k-r6-g1-claude` (#1788, tới 2026-12-19T17:18:34Z); `packet_loop_test.py` bởi
  `mien-cong-k-r6-g1-claude`; `launcher.py`, `launcher_test.py` không ai giữ.   Cả #1788 (`c9f5168`) và #1796 (`9b76f86`) đã merge vào master; lease của chúng chỉ còn chờ nhả.
- Q6: đóng băng đặc tả trước; cấp lease sau khi các lease trên nhả, base là master lúc ấy. Đo lại `ai-dang-giu` cho cả
  bốn tệp ngay trước khi cấp.
- Executor Claude Opus; reviewer Google Antigravity (họ gemini) qua `launcher.py run` (Q7).

## 14. `chua_do_duoc`

- Họ model thật sự phục vụ lượt review: launcher không đo được; K4 không kiểm (Q11). Biên nhận review vẫn theo
  `ops/bien_nhan_v2.py`.
- Kích thước diff thật: chỉ có ước tính (§5).
- Tệp kết quả vẫn có thể do tiến trình khác (không phải reviewer) ghi trong lúc lượt chạy, nếu nó biết đường dẫn: launcher
  chỉ chứng minh tệp xuất hiện SAU lúc khởi chạy và được băm lúc lượt kết thúc, không chứng minh ai ghi.
- Hành vi trên Windows của phân loại `khong_hop_le` (B3) và nhánh reparse point: chỉ đo được ở lượt M3 trên máy chủ kho.
- K4 đường mới chỉ chạy `_vl_noi_tai` trên bản ghi của lượt cuối, không chạy `_vl_chuyen` đối chiếu lượt trước; bản ghi
  `luot >= 2` thiếu `doi_chieu` vẫn qua K4. Muốn đối chiếu thì chạy riêng `kiem-verdict --truoc`.
- Nhánh Windows của (1b) yếu hơn nhánh `dir_fd`: kiểm danh tính thư mục lượt lúc đầu và lúc cuối, không ghim fd, nên còn
  cửa sổ giữa lần kiểm và lần mở.
- Tiến trình nào chạy cùng người dùng cũng ghi được vào thư mục lượt (kể cả `run.json`), như mọi tệp khác của launcher hôm
  nay; packet không đổi mô hình tin cậy ấy.
