# K4-VERDICT-CO-BAM r3 — K4 nhận kết luận review offline từ tệp `verdict_lop.v1` có băm do launcher neo trong `run.json`
packet_id: K4-VERDICT-CO-BAM
revision: 3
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

## 0. Sửa so với r2

r1: sha256 `c73f4a1b…`, commit `6d98058`; review lượt 1 (run `6d84c5d7`) 9 finding. r2: sha256
`d03baa02fe1d6414882fb60f8810e3a3e0d7e0c17db1ab1bec620573a4bc4976`, commit `6c6e52b`; review lượt 2 (Google Antigravity,
launcher run `d41f2a77`, 961.4s, ma_thoat 0): `changes_requested`; đối chiếu lượt 1: S03, S05, S07, S08, S09 ĐÃ VÁ THẬT;
S02, S06 VÁ HỜ; S01, S04 VÁ SINH LỖI MỚI; mới S10. Bảng sửa của r2 so với r1 nằm ở §0 của r2.

Lớp `hop-dong-duong-dan-va-toctou-ket-qua` đã có ở hai lượt; mỗi lượt vá hợp đồng "đường dẫn do người gọi chọn" lại lộ
cửa mới (`..` sau symlink, tráo thư mục cha, Windows, quyền đọc). Xét lại cách làm: chủ kho đổi Q9 (dòng đầu), r3 bỏ cả
hợp đồng ấy thay vì vá tiếp.

| finding lượt 2 (mức, lớp) | sửa ở r3 |
|---|---|
| S01 (P1, `hop-dong-duong-dan-va-toctou-ket-qua`): `abspath` trước tách làm chết chốt `.`/`..` và lái qua `sym/..`; nhánh Windows xếp thư mục thành `khong_doc_duoc`; (1d) gọi sai đường thoát sớm | §7 mục 1 viết lại: không còn cờ `--ket-qua-tep` hay đường dẫn do người gọi; launcher thay `{KET_QUA_FILE}` bằng `<thư mục lượt>/ket-qua.json`. Thư mục lượt do `_cap_id` tạo mới nguyên tử nên tệp chắc chắn vắng lúc sinh con; ghim thư mục lượt bằng `_mo_thu_muc_luot` hay `_danh_tinh` (cơ chế đã có); nhánh Windows phân loại theo `lstat` trước khi mở; (1d) nêu đúng các đường ghi `run.json` trước khi sinh con |
| S02 (P2, cùng lớp): "đọc đúng một lần" chưa có phép đo | C2 thêm ca đếm số lần mở `--offline-ket-qua` (phải bằng 1) kèm đột biến đọc lại để băm |
| S04 (P1, `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`): đột biến `is not None` và "băm trước `_cho_cay_chet_truoc_bam`" sống; C2 đánh rơi ca approve còn P2 | C4 thêm ca chuỗi rỗng; B2 thêm ca cháu ghi tệp SAU khi con thoát; C2 khôi phục ca approve còn lớp mở P2, đối chứng `loai: "dac_ta"` giữ `doi_tuong == H` |
| S06 (P2, cùng lớp): B3 dựa `chmod` (vô hiệu khi root), FIFO có thể treo `--dot-bien`, thiếu nhánh `_danh_tinh`; B5 sai đường thoát; C3 thiếu dấu phẩy; C7 thiếu ca; D1 thiếu khẳng định | B3: tiêm `PermissionError` qua hàm đọc, FIFO chạy trong tiến trình con có hạn giờ, đo cả `_CO_DIR_FD = True` lẫn `False`; B5 đo hai đường thoát sớm; C3 thêm `F07,F08`; C7 thêm đường người và đường chỉ stdout; D1 đổi theo hợp đồng mới |
| S10 (P2, `sai-so-lieu-tham-chieu-va-phan-loai-nen`): `_vl_noi_tai` không trả "tập lỗi" | (3b) sửa câu: không ném `ValueError`; hàm trả tập lớp `mo`, khác rỗng khi có P3 mở |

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
- `docs/GOI_AGENT_DA_NEN.md`

Ước tính lúc soạn r3 (chưa đo trên bản vá): khoảng 400 dòng thêm trên 5 tệp (mã launcher gọn hơn r2 vì dùng lại `_mo_thu_muc_luot`, nhưng bộ ca B1–B5, C2–C4, C7 dày hơn), sát trần `ADR-0053`; không khối `nang_tran`.
Đo thật mà vượt trần thì cắt mục 5 (tài liệu) trước (Q5).

## 6. `ngoai_pham_vi`

- Phần K6 của #1695 (`K6-UNKNOWN-KHONG-NHAN-LUOT-WINDOWS`): #1641 và #1663 đã nhận (Q1).
- Đường audit người trước push trên Packet Issue: đề xuất #1582.
- Không bỏ đường cũ (dòng cuối stdout) (Q4).
- Không cho người gọi chọn vị trí tệp kết quả (Q9 mới); không thêm cờ dòng lệnh cho launcher.
- Không bắt buộc mọi bản ghi `verdict_lop.v1` phải có băm neo; `kiem-verdict` giữ nguyên hành vi.
- Không kiểm họ model của reviewer so với executor (Q11; xem §14).
- Không sửa prompt, skill hay adapter review; người gọi tự đặt `{KET_QUA_FILE}` và cờ `--offline-ket-qua` khi dùng.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` — lệnh `run` nhận chỗ giữ `{KET_QUA_FILE}` trong lệnh con (Q9 mới):
   - (1a) Bật khi và chỉ khi có ít nhất một đối số của lệnh con chứa chuỗi `{KET_QUA_FILE}`. Sau `_cap_id`, launcher thay
     MỌI lần xuất hiện bằng đường dẫn tuyệt đối `<thư mục lượt>/ket-qua.json` (`run_root` đã `resolve()`, như
     `{PROMPT_FILE}`). Tên tệp cố định `ket-qua.json`. Thư mục lượt do `_cap_id` tạo mới nguyên tử, nên lúc sinh con tệp
     chưa thể tồn tại. Ngay trước `_phong`, launcher ghim thư mục lượt: nền có `_CO_DIR_FD` thì mở fd bằng
     `_mo_thu_muc_luot` (dùng lại fd ấy nếu `--chup-workspace` đã mở); không có thì ghi `_danh_tinh(thu_muc)`. Ghim lỗi
     ⇒ lượt kết thúc trước khi sinh con theo (1d), không sinh con.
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
   - (1c) `ma_thoat` của lượt không đổi vì trạng thái tệp kết quả; lỗi đọc tệp không làm `lenh_run` ném ra ngoài. fd đã
     ghim được đóng trên mọi đường thoát.
   - (1d) Không có chỗ giữ thì `run.json` không có khoá nào bắt đầu bằng `ket_qua_`. Có chỗ giữ mà lượt kết thúc trước khi
     sinh con ở một đường CÓ ghi `run.json` (lỗi probe có `e.probe` trước `_cap_id`; mọi đường sau `_cap_id` mà chưa sinh
     con: prompt đổi, `{PROMPT_FILE}` thiếu `--prompt-file`, hạn chót sau chụp workspace, ghim lỗi, `_phong` ném lỗi) thì
     bốn khoá có, `ket_qua_trang_thai: "khong_chay"`, ba khoá còn lại `null` (`ket_qua_tep` `null` nếu chưa tới `_cap_id`).
     Đường không ghi `run.json` (`chay_cac_chot`) giữ nguyên.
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
5. `docs/GOI_AGENT_DA_NEN.md` — MỘT đoạn mô tả `{KET_QUA_FILE}`: launcher tự cấp đường dẫn trong thư mục lượt, bốn khoá
   `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai` ghi vào `run.json`, và cách đưa tệp sang
   `kiem-merge --offline-ket-qua`.

## 8. `nghiem_thu`

Mỗi tiêu chí: phép đo, rồi đột biến làm nó ĐỎ. Đột biến chạy trên bản sao. Tính là giết khi ca đích đỏ bằng tín hiệu
riêng của chính ca ấy: `TinHieuChotCa` với `launcher_test.py`; `ChotB4(tên_ca, …)` với `packet_loop_test.py` (tiền tố
`cong_c_k4v_` thêm vào nhánh `ChotB4` của `chay_suite`). Mọi kết cục khác là tín dụng giả. Ca có thể treo (FIFO) chạy
launcher trong tiến trình con có hạn giờ; hết giờ là `TinHieuChotCa`, để `--dot-bien` không treo.

| id | mục tiêu | phép đo | đột biến phải làm đỏ |
|---|---|---|---|
| B1 | 1a | qua `main run` với lệnh con có `{KET_QUA_FILE}` ở hai đối số (một đối số chứa nó giữa chuỗi khác) ⇒ con nhận đúng `<thư mục lượt>/ket-qua.json` tuyệt đối ở cả hai chỗ, không còn chuỗi nguyên văn `{KET_QUA_FILE}`; `--run-root` tương đối vẫn ra đường dẫn tuyệt đối | chỉ thay lần đầu; thay bằng đường dẫn tương đối; thay trước `_cap_id` bằng thư mục khác; đổi tên tệp |
| B2 | 1b | con ghi `ket-qua.json` nội dung UTF-8 nhiều byte (tiếng Việt) rồi thoát 0 ⇒ `co`, `ket_qua_sha256` bằng sha256 đo lại, `ket_qua_byte` bằng số BYTE. Ca thứ tự: con sinh cháu, con thoát ngay, cháu ghi tệp sau khi con đã thoát (hay tiêm qua hàm `_cho_cay_chet_truoc_bam` trong tiến trình thử, theo mẫu `_r387_va`) ⇒ vẫn `co` với băm của nội dung cháu ghi | băm trước `_cho_cay_chet_truoc_bam`; băm đường dẫn thay nội dung; đếm `len(str)` thay số byte |
| B3 | 1b | mỗi ca băm và byte `None`: con không ghi ⇒ `vang`; con tạo symlink tới tệp có nội dung ⇒ `khong_hop_le`; symlink treo ⇒ `khong_hop_le`; thư mục ⇒ `khong_hop_le`; FIFO (chỉ POSIX; ca chạy launcher trong tiến trình con có hạn giờ ngắn, hết giờ ⇒ `TinHieuChotCa`) ⇒ `khong_hop_le`; tiêm `PermissionError` vào hàm mở/đọc (mẫu `r1252_khong_do_duoc`, chạy được cả root lẫn Windows) ⇒ `khong_doc_duoc`, `lenh_run` không ném; con tráo thư mục lượt (đổi tên thư mục lượt, đặt thư mục khác có `ket-qua.json` cũ vào tên ấy) ⇒ không `co` với băm tệp cũ. Ca tráo chạy với cả `_CO_DIR_FD = True` và `_CO_DIR_FD = False` (mẫu `r1252_doi_to_tien_thu_muc_luot`) | theo symlink khi mở; bỏ `S_ISREG`; kiểm tồn tại trước symlink; mở không `O_NONBLOCK`; mở lại theo đường dẫn thay vì fd đã ghim; bỏ kiểm `_danh_tinh` ở nhánh không `dir_fd`; không bắt `OSError` |
| B4 | 1c | con thoát 3 và có ghi ⇒ `ma_thoat == 3`, `co`; con thoát 0 không ghi ⇒ `ma_thoat == 0`, `vang` | đổi `ma_thoat` theo trạng thái tệp |
| B5 | 1d | không có chỗ giữ ⇒ không khoá nào bắt đầu `ket_qua_`; có chỗ giữ và probe hỏng có `e.probe` ⇒ bốn khoá, `khong_chay`, `ket_qua_tep` `None`; có chỗ giữ và `_phong` ném `OSError` ⇒ bốn khoá, `khong_chay` (mẫu `r1252_ket_thuc_som_du_khoa`) | luôn ghi bốn khoá; bỏ khoá ở đường probe; bỏ khoá ở đường `_phong` |
| B6 | 1e | `--run-root` ngoài workspace, workspace sạch ⇒ lượt `xong`, `co`; `chup_workspace` (nếu bật) không thấy thay đổi trong workspace | đặt tệp kết quả trong workspace |
| C1 | 3a, 3b | fixture hợp lệ (run.json có `ket_qua_*` khớp, tệp `verdict_lop.v1` approve, `doi_tuong == H`, `packet_id` khớp lease), KHÔNG `--offline-stdout` ⇒ K4 đạt | bỏ nhánh đường mới; vẫn đòi `--offline-stdout` |
| C2 | 3b | mỗi ca K4 đỏ, các trường khác giữ hợp lệ: băm lệch một byte; `ket_qua_trang_thai: "vang"` nhưng `ket_qua_sha256` vẫn khớp tệp; `trang_thai: "ghi_workspace"` với `ma_thoat 0` và băm khớp; `ma_thoat: False`; `ma_thoat: 1`; `head` khác H; `doi_tuong` khác H (40 hex); `packet_id` khác lease; `ket_luan: "changes_requested"` có một lớp P3 mở; `ket_luan: "blocked"` 0 finding; `ket_luan: "approve"` còn một lớp mở P2; khoá trùng `ket_luan`; giá trị `NaN`; JSON hỏng. Ca đọc một lần: bọc hàm mở tệp trong tiến trình thử, đếm số lần mở đường dẫn `--offline-ket-qua` ⇒ đúng 1; thêm ca tệp đổi nội dung ở lần mở thứ hai ⇒ K4 vẫn kết luận theo lần đọc đầu. Đối chứng (hệ quả của `_vl_noi_tai`, không đòi đột biến riêng): `schema` sai; `loai: "dac_ta"` với `doi_tuong == H` 40 hex | mỗi phép so một đột biến: bỏ `ket_qua_sha256`; bỏ `ket_qua_trang_thai == "co"`; bỏ `trang_thai == "xong"`; bỏ `type(...) is int`; bỏ `== 0`; bỏ `head == H`; bỏ `doi_tuong == H`; bỏ `packet_id`; bỏ `ket_luan == "approve"`; thay `_doc_json` bằng `json.loads`; bỏ gọi `_vl_noi_tai`; đọc lại tệp để băm thay vì dùng sha của `_doc_json` |
| C3 | 3c | bản ghi approve có lớp mở P3 (`F07`), không `mien_p3` ⇒ K5 đỏ nêu `offline:F07`; thêm dòng `mien_p3: <H> offline:F07` của chủ kho ⇒ K5 đạt; `id` P3 là `F 07` ⇒ K4 đỏ; `id` P3 là `F07,F08` ⇒ K4 đỏ; đưa cả hai đường, stdout dòng cuối `**KET_LUAN: approve**` (K4 đỏ ở đường cũ) và tệp approve có `F07` ⇒ K5 vẫn nêu `offline:F07` | không đẩy P3; đẩy `class_slug` thay `id`; đổi tiền tố `offline`; bỏ kiểm mẫu `id`; chỉ cấm khoảng trắng; kiểm đường cũ và `_die` trước khi gom P3 |
| C4 | 3a, 3d, 3f | cả hai đường: tệp approve + stdout `changes_requested` ⇒ đỏ; tệp `changes_requested` (P3 mở) + stdout `KET_LUAN: approve` ⇒ đỏ; cả hai approve ⇒ đạt. Nửa cặp: `--offline-ket-qua` không `--offline-run-json` ⇒ đỏ; `--offline-run-json` một mình ⇒ đỏ; `--human-audit-comment` hợp lệ + `--offline-ket-qua` không `--offline-run-json` ⇒ đỏ. Chuỗi rỗng: `--human-audit-comment` hợp lệ + `--offline-ket-qua ""` ⇒ đỏ; `--offline-run-json` + `--offline-stdout` hợp lệ + `--offline-ket-qua ""` ⇒ đỏ | `or` thay `and` giữa hai đường; kiểm hiện diện bằng giá trị thật thay `is not None`; giữ nhánh `return` sớm của đường người |
| C5 | 3e | ba ca có sẵn `cong_c_k4_head`, `cong_c_k4_ma_thoat`, `cong_c_k4_stdout` vẫn đỏ đúng chỗ; fixture cũ hợp lệ (chỉ stdout) vẫn đạt | — (canh hồi quy; răng từ ba ca và hai đột biến `c1106_k4_*` có sẵn) |
| C6 | 3e | stdout JSON một dòng mà trường `response` chứa `\nKET_LUAN: approve` (dạng ca #1774), KHÔNG `--offline-ket-qua` ⇒ K4 đỏ | nới phép so dòng cuối sang "chứa chuỗi" |
| C7 | 3g | `mien_cong: <H> K4 …` của chủ kho, K5 đạt: có `--offline-ket-qua` đỏ (head sai) ⇒ stderr có đúng dòng `MIỄN-HỆ-QUẢ  K5: P3 từ K4 không chắc đầy đủ vì K4 miễn`; có `--human-audit-comment` đỏ, không `--offline-ket-qua` ⇒ có dòng ấy; chỉ `--offline-run-json` + `--offline-stdout` đỏ ⇒ không có dòng ấy; không miễn K4 ⇒ không có; miễn K4 mà K5 đỏ ⇒ không có | bỏ dòng in; in cả khi K4 không miễn; bỏ vế đường người; in cả khi chỉ có đường stdout; bỏ vế K5 đạt |
| D1 | 5 | đo ngoài giàn trên `docs/GOI_AGENT_DA_NEN.md`: tách đoạn theo dòng trống, gộp khoảng trắng trong TỪNG đoạn; có ĐÚNG MỘT đoạn chứa đủ: `{KET_QUA_FILE}`, cụm `launcher tự cấp đường dẫn trong thư mục lượt`, bốn tên khoá `ket_qua_*`, và `kiem-merge --offline-ket-qua`. Nền `9b76f86`: 0 đoạn | trên bản sao: ngắt dòng lại giữa câu giữ chữ ⇒ vẫn xanh; xoá `{KET_QUA_FILE}` ⇒ đỏ; đổi `launcher tự cấp` thành `người gọi chọn` ⇒ đỏ; xoá một tên khoá ⇒ đỏ; tách đoạn làm hai bằng dòng trống ⇒ đỏ (đo đủ năm và ghi) |
| G1 | mọi mục | `python3 .claude/dev/launcher_test.py` N/N; `python3 .claude/dev/launcher_test.py --dot-bien` không đột biến nào sống; `python3 .claude/dev/packet_loop_test.py` (chạy cả `MUTANTS`) N/N và 0 tín dụng giả; ruff F delta so master = 0; `doctrine-scan --root .` in `sạch`, số tệp > 0, `0 chỗ chép doctrine` | — |
| G2 | mọi mục | Windows M3 cặp nền/ứng viên trên máy chủ kho (`ADR-0057`), dùng `.claude/dev/chay-cong-windows.ps1` hay mẫu giữ handle tiến trình; `full_mutant_audit` M9 (`ci-dot-bien-du.yml`) trên exact head | — |

Chạy thử trên nền `9b76f86` trước khi đóng băng: B1–B6, C1, C2, C3, C4, C7, D1 phải ra màu "chưa làm" (cờ chưa tồn tại
⇒ lỗi tham số, hoặc 0 khớp); C5 và C6 xanh sẵn trên nền là đúng (răng từ đột biến).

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
  `mien-cong-k-r6-g1-claude`; `launcher.py`, `launcher_test.py` không ai giữ. `docs/GOI_AGENT_DA_NEN.md` chưa đo lúc ấy.
  Cả #1788 (`c9f5168`) và #1796 (`9b76f86`) đã merge vào master; lease của chúng chỉ còn chờ nhả.
- Q6: đóng băng đặc tả trước; cấp lease sau khi các lease trên nhả, base là master lúc ấy. Đo lại `ai-dang-giu` cho cả
  năm tệp ngay trước khi cấp.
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
