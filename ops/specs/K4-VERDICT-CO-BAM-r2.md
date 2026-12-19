# K4-VERDICT-CO-BAM r2 — K4 nhận kết luận review offline từ tệp `verdict_lop.v1` có băm do launcher neo trong `run.json`
packet_id: K4-VERDICT-CO-BAM
revision: 2
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Mọi giờ là UTC
ngày 19-12-2026. Nền đo: `origin/master` `9b76f86` (đo 15:00Z; #1788 merge `c9f5168` và #1796 merge `9b76f86` đã nằm
trong nền). Đo lại trước mỗi bước công bố (luật L5 của `.claude/skills/soan-spec/SKILL.md`). Các quyết định Q1–Q12 do
chủ kho chọn trong phiên `session_015GtxraFkPSaDHtQF83oYdM` ("Q1-Q7: theo khuyến nghị", "Q8-Q12: theo khuyến nghị").

## 0. Sửa so với r1

r1: sha256 `c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3`, commit `6d98058`. Review đặc tả lượt 1
(Google Antigravity, launcher run `6d84c5d7`, 926.5s, ma_thoat 0): `changes_requested`, 9 finding.

| finding (mức, lớp) | sửa ở r2 |
|---|---|
| S01 (P1, `hop-dong-duong-dan-va-toctou-ket-qua`): resolve trước kiểm làm lọt symlink treo; tráo thư mục cha băm tệp approve cũ; TOCTOU lstat→open; FIFO; OSError; băm trước `_cho_cay_chet_truoc_bam` | §7 mục 1 viết lại: thư mục cha phải tồn tại lúc khởi chạy và được GHIM bằng fd; tên tệp là MỘT thành phần, kiểm và mở qua `dir_fd` với `O_NOFOLLOW \| O_NONBLOCK`, `fstat` + băm và đếm byte trên một luồng đọc; băm sau `_cho_cay_chet_truoc_bam`; `OSError` ⇒ `khong_doc_duoc`; cờ `append`, cấm lặp và chuỗi rỗng; B1–B3 thêm ca |
| S02 (P1, cùng lớp): K4 đọc tệp hai lần; `json.loads` nhận khoá trùng, NaN | (3b): đọc đúng một lần qua `_doc_json`; C2 thêm khoá trùng và `NaN` |
| S03 (P1, `k4-k5-va-mien-cong-che-nhau`): hai đường che P3 khỏi K5 khi K4 đỏ hay miễn; đường người nuốt `--offline-ket-qua`; `id` P3 có khoảng trắng hay dấu phẩy | (3a) kiểm hiện diện bằng `is not None`, nửa cặp là K4 đỏ kể cả khi có đường người; (3c) gom P3 từ tệp hợp lệ TRƯỚC mọi kết luận đỏ của đường khác; `id` P3 phải khớp `[A-Za-z0-9_.-]+`; (3g) dòng `MIỄN-HỆ-QUẢ K5` khi K4 miễn |
| S04 (P1, `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`): đột biến bất tử (`loai`, `schema`, lớp đã đóng); `ma_thoat: True` không giết được hai đột biến; fixture bị chốt khác che | C2, C3 viết lại: tách phép kiểm độc lập khỏi hệ quả của `_vl_noi_tai`; `ma_thoat: False` và `1`; fixture `vang` giữ băm khớp; `changes_requested` có lớp P3 mở, thêm `blocked` |
| S05 (P2, cùng lớp): `TinHieuChotCa` không có trong `packet_loop_test.py`; G1 gộp `--dot-bien`; `doctrine-scan` chỉ rc | §8 mở đầu, G1: `ChotB4` cho tiền tố `cong_c_k4v_`; lệnh đo riêng từng tệp; `doctrine-scan` đòi bằng chứng dương |
| S06 (P2, cùng lớp): B1 thiếu đột biến sau probe; B2 đường dẫn tuyệt đối và byte ASCII; B3 thiếu thư mục, FIFO, symlink treo con tạo; C2 thiếu `trang_thai == "xong"`; D1 thiếu cờ và khẳng định | B1, B2, B3, C2, D1 bổ sung đúng các ca ấy |
| S07 (P2, `sai-luat-luat-dung-va-ma-e`): duyệt băm, cấp lease, merge xếp E2; thiếu thứ mang theo | §10 viết lại theo `ADR-0067` |
| S08 (P2, `sai-so-lieu-tham-chieu-va-phan-loai-nen`): C6 xanh sẵn trên nền nhưng khai "chưa làm"; C2 bị sót | §8 cuối: danh sách chạy thử sửa; C6 chiếu mục 3e |
| S09 (P3, cùng lớp): 46→47 khoá; `xem §12`→§14; §13 sót tệp thứ năm; K4 không chạy `_vl_chuyen` | sửa cả bốn |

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

Ước tính lúc soạn r2 (chưa đo trên bản vá): khoảng 400 dòng thêm trên 5 tệp (r1 ước 300; r2 thêm chốt ghim thư mục và các ca B1–B3, C2–C4, C7), sát trần `ADR-0053`; không khối `nang_tran`.
Đo thật mà vượt trần thì cắt mục 5 (tài liệu) trước (Q5).

## 6. `ngoai_pham_vi`

- Phần K6 của #1695 (`K6-UNKNOWN-KHONG-NHAN-LUOT-WINDOWS`): #1641 và #1663 đã nhận (Q1).
- Đường audit người trước push trên Packet Issue: đề xuất #1582.
- Không bỏ đường cũ (dòng cuối stdout) (Q4).
- Không bắt buộc mọi bản ghi `verdict_lop.v1` phải có băm neo; `kiem-verdict` giữ nguyên hành vi.
- Không kiểm họ model của reviewer so với executor (Q11; xem §14).
- Không sửa prompt, skill hay adapter review; người gọi tự thêm cờ mới khi dùng.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` — lệnh `run` nhận cờ `--ket-qua-tep <đường dẫn>` (tuỳ chọn):
   - (1a) Cờ khai `action="append"`; có hơn một giá trị, hay giá trị rỗng hoặc chỉ khoảng trắng ⇒ `Chan` mã 2. Đường dẫn
     chuẩn hoá bằng `os.path.abspath(os.path.expanduser(raw))`, KHÔNG resolve thành phần cuối. Tách thành thư mục cha
     và tên tệp; tên tệp khác rỗng, khác `.` và `..`. Thư mục cha PHẢI đã tồn tại lúc khởi chạy (ràng buộc thêm vào Q9:
     vị trí vẫn tự do, chỉ thư mục chứa phải có sẵn). Thư mục cha được ghim ngay: nền có họ `*at(2)` (`_CO_DIR_FD`) thì
     mở fd `O_RDONLY | O_DIRECTORY` trên `realpath` của thư mục cha; nền không có (Windows) thì ghi `_danh_tinh` của nó.
     Tên tệp đã tồn tại trong thư mục ấy (`os.lstat(ten, dir_fd=fd)` thành công, kể cả symlink treo), hay thư mục cha
     không tồn tại, không phải thư mục, không ghim được ⇒ `Chan` mã 2. Toàn bộ (1a) chạy TRƯỚC `chay_cac_chot`,
     `chay_cac_probe`, `_cap_id` và `_phong` (Q8).
   - (1b) Sau khi tiến trình con thoát và SAU `_cho_cay_chet_truoc_bam`, cùng khối băm `stdout.log`/`stderr.log`:
     mở `ten` qua fd đã ghim với `O_RDONLY | O_NOFOLLOW | O_NONBLOCK` (Windows: kiểm `_danh_tinh` của thư mục cha còn
     bằng lúc khởi chạy, `lstat` không phải reparse point, rồi mở và so `(st_dev, st_ino)` giữa `lstat` và `fstat`);
     `fstat` phải `S_ISREG`; đọc MỘT luồng, tính `ket_qua_sha256` và `ket_qua_byte` trên cùng các byte ấy. Ghi vào
     `run.json`: `ket_qua_tep` (`realpath` thư mục cha đã ghim nối tên tệp), `ket_qua_sha256`, `ket_qua_byte`,
     `ket_qua_trang_thai`. Trạng thái: `co` khi đọc xong tệp thường; `vang` khi `FileNotFoundError`; `khong_hop_le`
     khi là symlink (kể cả treo), thư mục, FIFO hay mọi thứ không `S_ISREG`, hoặc thư mục cha không còn đúng danh tính
     đã ghim (nhánh Windows); `khong_doc_duoc` khi mở hay đọc ném `OSError` khác. Trừ `co`, hai trường băm và byte là
     `null` (Q8).
   - (1c) `ma_thoat` của lượt không đổi vì trạng thái tệp kết quả; lỗi đọc tệp không làm `lenh_run` ném ra ngoài (Q8).
   - (1d) Không khai cờ thì `run.json` không có khoá nào bắt đầu bằng `ket_qua_`. Lượt kết thúc trước khi sinh con
     (chốt hay probe chặn) mà đã khai cờ thì bốn khoá vẫn có, `ket_qua_trang_thai: "khong_chay"`, băm và byte `null`.
   - (1e) Vị trí tệp không bị giới hạn vào workspace (Q9).
2. `.claude/dev/launcher_test.py` — các ca `r1695_*` cho mục tiêu 1, mỗi ca kèm đột biến (§8), dùng `TinHieuChotCa`.
3. `.claude/dev/packet_loop.py` — `kiem-merge`:
   - (3a) Cờ mới `--offline-ket-qua <tệp>`. Hiện diện của mọi cờ offline xét bằng `is not None`. Có bất kỳ cờ nào trong
     `--offline-run-json`, `--offline-stdout`, `--offline-ket-qua` thì bắt buộc có `--offline-run-json` và ít nhất một
     trong hai `--offline-stdout`, `--offline-ket-qua`; thiếu ⇒ K4 đỏ, kể cả khi có `--human-audit-comment` (Q12; giữ
     luật `ADR-0063`: có cả model và người thì cả hai phải hợp lệ).
   - (3b) Đường mới đọc `--offline-ket-qua` ĐÚNG MỘT LẦN bằng `_doc_json(a.offline_ket_qua, RC_GATE)` (lấy cả đối tượng và
     sha256 trên cùng mảng byte; khoá trùng, `NaN`, `Infinity` bị từ chối). Đạt khi: `run.json` có `head == H`,
     `trang_thai == "xong"`, `type(ma_thoat) is int and ma_thoat == 0`, `ket_qua_trang_thai == "co"`, `ket_qua_sha256`
     bằng sha256 do `_doc_json` trả; đối tượng qua `_vl_noi_tai` (tập lỗi rỗng); `packet_id` bằng `packet_id` của lease;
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
5. `docs/GOI_AGENT_DA_NEN.md` — MỘT đoạn mô tả `--ket-qua-tep`: thư mục cha phải có sẵn và tệp phải vắng lúc khởi chạy,
   bốn khoá `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai` ghi vào `run.json`, và cách đưa tệp
   sang `kiem-merge --offline-ket-qua`.

## 8. `nghiem_thu`

Mỗi tiêu chí: phép đo, rồi đột biến làm nó ĐỎ. Đột biến chạy trên bản sao. Tính là giết khi ca đích đỏ bằng tín hiệu
riêng của chính ca ấy: `TinHieuChotCa` với `launcher_test.py`; `ChotB4(tên_ca, …)` với `packet_loop_test.py` (tiền tố
`cong_c_k4v_` thêm vào nhánh `ChotB4` của `chay_suite`). Mọi kết cục khác là tín dụng giả. Ca chạy với đường dẫn
TƯƠNG ĐỐI trừ khi ghi khác.

| id | mục tiêu | phép đo | đột biến phải làm đỏ |
|---|---|---|---|
| B1 | 1a | qua `main run`: P (tương đối) đã là tệp; P là symlink treo; thư mục cha của P không tồn tại; cờ lặp hai lần; cờ rỗng ⇒ mỗi ca rc 2, 0 lần gọi `_probe_spawn`, 0 lần gọi `_phong`, không thư mục lượt | bỏ chốt tồn tại; `exists()` thay `lstat` (symlink treo lọt); `resolve()` tên tệp trước khi kiểm; đặt chốt sau `chay_cac_probe`; đặt chốt sau `_phong`; nhận giá trị cuối khi cờ lặp |
| B2 | 1b | P tương đối; con ghi P nội dung UTF-8 nhiều byte (tiếng Việt) rồi thoát 0 ⇒ `ket_qua_trang_thai == "co"`, `ket_qua_sha256` bằng sha256 đo lại, `ket_qua_byte` bằng số BYTE, `ket_qua_tep` tuyệt đối và bằng `realpath(cha)/tên` | băm trước `_cho_cay_chet_truoc_bam`; băm đường dẫn thay nội dung; ghi đường dẫn tương đối; đếm `len(str)` thay số byte |
| B3 | 1b | con không ghi P ⇒ `vang`; con tạo P là symlink tới tệp có nội dung ⇒ `khong_hop_le`; con tạo P là symlink treo ⇒ `khong_hop_le`; con tạo P là thư mục ⇒ `khong_hop_le`; con tạo P là FIFO (chỉ POSIX) ⇒ `khong_hop_le`, launcher không treo; con thay thư mục cha bằng symlink trỏ thư mục có sẵn `v.json` cũ (chỉ nền có `dir_fd`) ⇒ không phải `co` với băm của tệp cũ; P không đọc được (chỉ POSIX không root; trên root ghi bỏ qua) ⇒ `khong_doc_duoc`. Mọi ca không `co`: `ket_qua_sha256 is None` và `ket_qua_byte is None` | theo symlink khi mở; bỏ `S_ISREG`; kiểm `exists()` trước symlink; mở không `O_NONBLOCK`; mở lại theo đường dẫn thay vì fd đã ghim; không bắt `OSError` |
| B4 | 1c | con thoát 3 và có ghi P ⇒ `ma_thoat == 3`, `co`; con thoát 0 không ghi P ⇒ `ma_thoat == 0`, `vang` | đổi `ma_thoat` theo trạng thái tệp |
| B5 | 1d | không khai cờ ⇒ không khoá nào bắt đầu `ket_qua_`; khai cờ mà chốt nền chặn trước khi sinh con ⇒ bốn khoá có, `khong_chay` | luôn ghi bốn khoá; bỏ bốn khoá ở đường kết thúc sớm |
| B6 | 1e | P nằm ngoài workspace ⇒ chạy bình thường, `co` | chặn P ngoài workspace |
| C1 | 3a, 3b | fixture hợp lệ (run.json có `ket_qua_*` khớp, tệp `verdict_lop.v1` approve, `doi_tuong == H`, `packet_id` khớp lease), KHÔNG `--offline-stdout` ⇒ K4 đạt | bỏ nhánh đường mới; vẫn đòi `--offline-stdout` |
| C2 | 3b | mỗi ca K4 đỏ, các trường khác giữ hợp lệ: băm lệch một byte; `ket_qua_trang_thai: "vang"` nhưng `ket_qua_sha256` vẫn khớp tệp; `trang_thai: "ghi_workspace"` với `ma_thoat 0` và băm khớp; `ma_thoat: False`; `ma_thoat: 1`; `head` khác H; `doi_tuong` khác H (40 hex); `packet_id` khác lease; `ket_luan: "changes_requested"` có một lớp P3 mở; `ket_luan: "blocked"` 0 finding; khoá trùng `ket_luan`; giá trị `NaN`; JSON hỏng. Đối chứng (không đòi đột biến riêng, là hệ quả của `_vl_noi_tai`): `schema` sai; `loai: "dac_ta"` | mỗi phép so một đột biến: bỏ `ket_qua_sha256`; bỏ `ket_qua_trang_thai == "co"`; bỏ `trang_thai == "xong"`; bỏ `type(...) is int`; bỏ `== 0`; bỏ `head == H`; bỏ `doi_tuong == H`; bỏ `packet_id`; bỏ `ket_luan == "approve"`; thay `_doc_json` bằng `json.loads`; bỏ gọi `_vl_noi_tai` |
| C3 | 3c | bản ghi approve có lớp mở P3 (`F07`), không `mien_p3` ⇒ K5 đỏ nêu `offline:F07`; thêm dòng `mien_p3: <H> offline:F07` của chủ kho ⇒ K5 đạt; `id` P3 là `F 07` ⇒ K4 đỏ; đưa cả hai đường, stdout dòng cuối `**KET_LUAN: approve**` (K4 đỏ ở đường cũ) và tệp approve có `F07` ⇒ K5 vẫn nêu `offline:F07` | không đẩy P3; đẩy `class_slug` thay `id`; đổi tiền tố `offline`; bỏ kiểm mẫu `id`; kiểm đường cũ và `_die` trước khi gom P3 |
| C4 | 3a, 3d, 3f | cả hai đường: tệp approve + stdout `changes_requested` ⇒ đỏ; tệp `changes_requested` (P3 mở) + stdout `KET_LUAN: approve` ⇒ đỏ; cả hai approve ⇒ đạt. Nửa cặp: `--offline-ket-qua` không `--offline-run-json` ⇒ đỏ; `--offline-run-json` một mình ⇒ đỏ; `--human-audit-comment` hợp lệ + `--offline-ket-qua` không `--offline-run-json` ⇒ đỏ | `or` thay `and` giữa hai đường; kiểm hiện diện bằng giá trị thật thay `is not None`; giữ nhánh `return` sớm của đường người |
| C5 | 3e | ba ca có sẵn `cong_c_k4_head`, `cong_c_k4_ma_thoat`, `cong_c_k4_stdout` vẫn đỏ đúng chỗ; fixture cũ hợp lệ (chỉ stdout) vẫn đạt | — (canh hồi quy; răng từ ba ca và hai đột biến `c1106_k4_*` có sẵn) |
| C6 | 3e | stdout JSON một dòng mà trường `response` chứa `\nKET_LUAN: approve` (dạng ca #1774), KHÔNG `--offline-ket-qua` ⇒ K4 đỏ | nới phép so dòng cuối sang "chứa chuỗi" |
| C7 | 3g | `mien_cong: <H> K4 …` của chủ kho, có `--offline-ket-qua` đỏ (head sai), K5 đạt ⇒ stderr có đúng dòng `MIỄN-HỆ-QUẢ  K5: P3 từ K4 không chắc đầy đủ vì K4 miễn`; không miễn K4 ⇒ không có dòng ấy | bỏ dòng in; in cả khi K4 không miễn |
| D1 | 5 | đo ngoài giàn trên `docs/GOI_AGENT_DA_NEN.md`: tách đoạn theo dòng trống, gộp khoảng trắng trong TỪNG đoạn; có ĐÚNG MỘT đoạn chứa đủ: `--ket-qua-tep`, cụm `phải vắng lúc khởi chạy`, cụm `thư mục cha`, bốn tên khoá `ket_qua_*`, và `kiem-merge --offline-ket-qua`. Nền `9b76f86`: 0 đoạn | trên bản sao: ngắt dòng lại giữa câu giữ chữ ⇒ vẫn xanh; xoá `--ket-qua-tep` ⇒ đỏ; đổi `phải vắng` thành `có thể có` ⇒ đỏ; xoá một tên khoá ⇒ đỏ; tách đoạn làm hai bằng dòng trống ⇒ đỏ (đo đủ năm và ghi) |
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
- Hành vi trên Windows của chốt symlink treo (B1) và phân loại `khong_hop_le` (B3): chỉ đo được ở lượt M3 trên máy chủ kho.
- K4 đường mới chỉ chạy `_vl_noi_tai` trên bản ghi của lượt cuối, không chạy `_vl_chuyen` đối chiếu lượt trước; bản ghi
  `luot >= 2` thiếu `doi_chieu` vẫn qua K4. Muốn đối chiếu thì chạy riêng `kiem-verdict --truoc`.
- Nhánh Windows của (1b) yếu hơn nhánh `dir_fd`: kiểm danh tính thư mục cha lúc đầu và lúc cuối, không ghim fd, nên còn
  cửa sổ giữa lần kiểm và lần mở.
