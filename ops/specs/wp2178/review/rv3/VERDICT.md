# VERDICT — Review đặc tả wp2178 r3 (E2b, lượt 3, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2178-r3.md` (sha256: `0ea7b647c4cffc8da60d9df6eba47332464487c5d394d13a33e3d118a5169c3b`, đã kiểm khớp trước khi đọc)
- **Bản trước & lượt trước:** `wp2178-r2.md` (`3175a669c4817215192f1e4eecbb209584fb8be3686ff33ffe6ed233fb0565bd`), `VERDICT-luot2.md` (`5aa85090f40d7dfc362251a3bd40d3794ea53d38c18a9b8f876e154a3cdf026c`), `VERDICT-luot1.md` (`3976dc0dfb8b3a15eac49c8ed7810e3d6537f3eaceec537b7ad18f6212afab79`)
- **Đặc tả phụ thuộc:** `wp2175-r3.md` (`34013eccdfc5ff8d76e66feb3350cec6b861e09ecd22867fa9b46d5ece4af695`), `wp2159-r1-frozen.md` (`4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`)
- **Mốc kho (HEAD):** `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060` (M1, M3, M9), `ADR-0067` (E1–E5), `ADR-0068` (Q1 / `INV-12`), `ADR-0069` (Q2–Q6), `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §5, §8, §8.3, §12.
- **Lượt:** 3 (review đặc tả `r3` — revision cuối 3/3 theo `ADR-0069` Q2, chưa có mã `T`)

## Tóm tắt

`wp2178 r3` bỏ hẳn phần tự dựng bảo vệ đường dẫn và tệp tạm của `r2`, chuyển sang dùng đúng các hàm sẵn có của kho: `_mo_thu_muc_luot` + `_FdGhim` + `_ghi_tep_0600` cho phía ghi nhịp (`M1.3`), và `os.open` với `O_NOFOLLOW | O_NONBLOCK` cho phía đọc (`M2`). Cách đổi này giải quyết triệt để **cả 4 biểu hiện P2 của `F05`** từ lượt 2 mà không sinh lỗi P0/P1/P2 mới nào; đồng thời đóng đủ 4 điểm câu chữ của `F07` (danh sách mang sang `E2c`, cơ chế `124_khi_chau_con_song` trên Linux, danh sách nhãn `nhip_loi` ở `M1.4`, lọc đích khi bọc ghi nhịp ở `A1`). Số đột biến (`19`: A1 `10`, A2 `8`, A3 `1`), ước lượng kích thước (`71 + 304 = 375/450`), bảng neo AST trên `c2bd2a8`, và phân loại Windows theo `ADR-0060` M3 đều khớp chính xác.

Còn **0 P0, 0 P1, 0 P2** mở và **3 lớp P3** mở (gồm 3 biểu hiện mang sang `E2c` ở mức **P3** và 4 điểm nhỏ P3 mới):

- **`F04` (`tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`) — P3 (`VÁ HỜ`, mang sang E2c):** 2 biểu hiện (#3: `ket_thuc_utc` + 2 biến thể `nhip` của M4.1; #5: `"so khong co pid"` của M4.3) đã được ghi đầy đủ vào danh sách mang sang E2c (`L62-64`).
- **`F07` (`mau-thuan-nho-cau-chu-va-bien-du-tran`) — P3 (`VÁ HỜ` + 3 điểm nhỏ mới):** 1 biểu hiện (#6: dòng `KET LUAN` stdout của M4.1) mang sang E2c (`L65`). Ba điểm nhỏ P3 mới trong `r3`: (1) lệch 1 byte giữa `M2` (`L166`: đọc tới 65 byte) và `A2` (`L259`: khẳng định không quá 64 byte — đã tự đo ra `65`); (2) câu giải thích bỏ `S_ISREG` ở `M2` (`L168-169`) nói quá tuyệt đối (FIFO **có người ghi** ghi mốc hợp lệ rồi đóng sẽ trả mốc thay vì `null`, và `_doc_ket_qua` tại `launcher.py:1370-1372` **có** `fstat`+`S_ISREG`); (3) câu `dfd_nhip.dong()` ở `M1.3` (`L150-151`) cần chú thích rào `if dfd_nhip is not None:` như `dfd_kq`.
- **`F02` (`ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false`) — P3 (1 điểm chỉ trên Windows):** `M2` (`L165`) chép nhánh POSIX của `_doc_ket_qua` mà thiếu `getattr(os, "O_BINARY", 0)` ở Windows (`launcher.py:1367`). Tự đo trên Windows Python 3.12: `os.open` không `O_BINARY` mở chế độ text, làm `2026-12-30T09:00:00Z\x1ajunk`, `...\n\x1a`, và `...\r\r\n` đều khớp regex thành mốc hợp lệ thay vì `null`. Không ảnh hưởng POSIX, không ảnh hưởng tệp `nhip` hợp lệ do `_ghi_nhip` ghi, và Windows đã được chủ kho miễn CI/đo — nên định mức **P3** (executor nên thêm `| getattr(os, "O_BINARY", 0)` khi thi công).

Vì **0 P0, 0 P1, 0 P2 mở**, theo `ADR-0060` M1 kết luận là **`approve`**. Theo `ADR-0069` Q4.1, lượt `approve` không làm tăng đếm lớp lặp: `F05`, `F04`, `F07` giữ ở đếm **4** và `F02` giữ ở đếm **2** (không chạm dừng cứng 5). Các finding P3 còn mở (gồm finding mang sang E2c) cần được chủ kho miễn khi duyệt băm / cổng K5 theo `ADR-0060` M1.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu từng finding và từng biểu hiện của `VERDICT-luot2.md` trên `wp2178-r3.md` và mã `c2bd2a8`:

### 1. `F05` — `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (lượt 2: P2, 4 biểu hiện, `VÁ SINH LỖI MỚI`)

- **Biểu hiện #1 (`chua_do_duoc` khai sai rằng `os.replace` không ghi đè tệp có sẵn ở nơi khác trong khe TOCTOU):** **ĐÃ VÁ THẬT.** `r3` bỏ toàn bộ logic tự dựng `os.replace` theo đường dẫn; `M1.3` (`L148-156`) mở `dfd_nhip = _FdGhim(_mo_thu_muc_luot(thu_muc))` khi `_CO_DIR_FD` trước `_phong`, rồi gọi `_ghi_tep_0600(thu_muc / "nhip", du_lieu, dfd_nhip)`. Kiểm mã `.claude/dev/launcher.py:1386-1409`: khi `dfd` khác `None`, `rieng = False` (không mở lại theo đường dẫn, không đóng `dfd_nhip`), tạo tệp tạm bằng `os.open(tam, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=dfd)`, `f.flush()` + `os.fsync(f.fileno())`, và đổi tên bằng `os.replace(tam, duong.name, src_dir_fd=dfd, dst_dir_fd=dfd)`. Mục `chua_do_duoc` (`L342-344`) nói đúng sự thật cho cả hai nền (POSIX dùng fd ghim; Windows không có `dir_fd` nên `_ghi_tep_0600` đi đường `mkstemp` có khe giữa kiểm và tạo như chính `launcher.py:1410` khai).
- **Biểu hiện #2 (`finally` xoá tệp tạm vô điều kiện làm xoá tệp/symlink có sẵn khi `"xb"` ném `FileExistsError`):** **ĐÃ VÁ THẬT.** `r3` bỏ khối tạo tệp tạm/`finally` tự dựng, đi qua `_ghi_tep_0600` (`launcher.py:1396-1405`), nơi `except BaseException: with contextlib.suppress(OSError): os.unlink(tam, dir_fd=dfd); raise` nằm **bên trong** sau khi `os.open(..., O_CREAT | O_EXCL | O_NOFOLLOW)` đã thành công. Nếu `os.open` ném `FileExistsError` (trùng tệp/symlink cài sẵn), `except BaseException` không chạy nên tệp có sẵn không bị xoá; ngược lại nếu lỗi (`OSError` hay `KeyboardInterrupt`) xảy ra sau khi tạo tệp tạm thì `tam` được dọn sạch qua `dir_fd=dfd` trước khi ném lại.
- **Biểu hiện #3 (mơ hồ nhánh `dfd_luot is None` khi `chup_workspace=True`):** **ĐÃ VÁ THẬT.** `M1.3` (`L148-155`) cấp `dfd_nhip` riêng, độc lập hoàn toàn với `dfd_luot` và `dfd_kq`; khi `_CO_DIR_FD` mà `_mo_thu_muc_luot` lỗi (`dfd_nhip is None`) thì **không ghi gì**, tăng `nhip_loi += 1`, không có đường dự phòng ghi theo đường dẫn.
- **Biểu hiện #4 (`M2`: `Path.is_file()` ngoài `try` và khe TOCTOU FIFO):** **ĐÃ VÁ THẬT.** `M2` (`L165-169`) bỏ `is_file()`, mở trực tiếp bằng `os.open(thu_muc / "nhip", os.O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` (hai cờ lấy qua `getattr(os, ..., 0)`), đóng fd trong `finally`. Không còn `is_file()` ném `PermissionError` ngoài `try`, và trên POSIX `O_NONBLOCK` loại hẳn nguy cơ treo khi mở/đọc FIFO không người ghi cũng như `O_NOFOLLOW` chặn symlink (`ELOOP`).
- **Đánh giá việc dùng lại `_mo_thu_muc_luot`, `_FdGhim`, `_ghi_tep_0600` và khuôn `_doc_ket_qua`:**
  - Chữ ký khớp: `_mo_thu_muc_luot(duong)` (`launcher.py:1321`), `_FdGhim(int)` (`L1331`), `_ghi_tep_0600(duong: Path, data: bytes, dfd=None)` (`L1386`).
  - Khi `dfd_nhip` là `None`: trên POSIX (`_CO_DIR_FD`), `_ghi_nhip` chặn trước khi gọi `_ghi_tep_0600` và tăng `nhip_loi`; trên Windows (`not _CO_DIR_FD`), gọi `_ghi_tep_0600(thu_muc / "nhip", du_lieu, None)` đi vào nhánh `mkstemp` sẵn có (`L1410-1421`). Không rò `dfd_nhip` (đóng tường minh ở `finally` vòng chờ, `_FdGhim.__del__ = dong` cho mọi đường rời trước vòng chờ).
  - Điểm nhỏ phát sinh (đều ở mức **P3**, không phải P2): `M1.3` cần rào `if dfd_nhip is not None: dfd_nhip.dong()` (`F07`); `M2` thiếu `getattr(os, "O_BINARY", 0)` trên Windows (`F02` P3) và câu giải thích bỏ `S_ISREG` quá tuyệt đối (`F07` P3).
- **Xếp nhãn cả lớp `F05`:** **`ĐÃ VÁ THẬT`** (0 biểu hiện P2 mở).

### 2. `F04` — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (lượt 2: P3, 2 biểu hiện mang sang E2c, `VÁ HỜ`)

- **Biểu hiện #3 (`ket_thuc_utc` + 2 biến thể `nhip` hợp lệ/`khong_co` cho M4.1):** **VÁ HỜ** (ngoài phạm vi E2b theo tách M4 sang E2c; đã liệt kê đầy đủ ở `L62-64`). Định mức mang sang E2c: **P3**.
- **Biểu hiện #5 (khớp thông điệp `"so khong co pid"` cho M4.3):** **VÁ HỜ** (ngoài phạm vi E2b theo tách M4 sang E2c; đã liệt kê đầy đủ ở `L64`). Định mức mang sang E2c: **P3**.
- **Xếp nhãn cả lớp `F04`:** **`VÁ HỜ`** (mức lượt 3: **P3** — 2 biểu hiện mang sang E2c ở mức **P3**; cùng mục `stop` lần hai trên `mo_coi` thiếu `pid` ở `L62`).

### 3. `F07` — `mau-thuan-nho-cau-chu-va-bien-du-tran` (lượt 2: P3, 1 mang sang E2c + 4 điểm nhỏ mới, `VÁ HỜ`)

- **Biểu hiện #1 (cũ: #6 lượt 1 — dòng `KET LUAN` stdout của M4.1):** **VÁ HỜ** (theo M4 sang E2c; đã liệt kê ở `L65`). Định mức mang sang E2c: **P3**.
- **Biểu hiện #2 (`L67-68` r2 sót danh sách mang sang E2c):** **ĐÃ VÁ THẬT.** `wp2178-r3.md:60-66` đã ghi đủ cả 4 ý (`stop` lần hai trên `mo_coi` thiếu `pid`, `ket_thuc_utc` + 2 biến thể `nhip`, `"so khong co pid"`, và `KET LUAN` stdout).
- **Biểu hiện #3 (`L178` r2 sai cơ chế Linux của `124_khi_chau_con_song`):** **ĐÃ VÁ THẬT.** `wp2178-r3.md:195-199` ghi đúng: trên Linux, ca đích `t62` tự bỏ qua nên ra `KHONG_DO`; trên Windows, nhãn `("posix", ...)` làm `chay_dot_bien()` bỏ qua nó. Khớp `.claude/dev/launcher_test.py:1321-1334`, `21737-21740`, `21883-21888`.
- **Biểu hiện #4 (`M1.4` r2 liệt kê ví dụ thiếu nhãn):** **ĐÃ VÁ THẬT.** `wp2178-r3.md:160-161` liệt kê đủ `xong`, `qua_han`, `bi_ngat`, `da_dung`, `mo_coi`, `ghi_workspace`, `khong_do_duoc_workspace`, `trust_tam_chua_go`.
- **Biểu hiện #5 (`A1` r2 vá `os.replace` cần lọc đích):** **ĐÃ VÁ THẬT.** `r3` (`L224-225`) đổi sang bọc `_ghi_tep_0600` lọc theo `duong.name == "nhip"`, không đụng `_ghi_so` hay tệp chụp.
- **Xếp nhãn cả lớp `F07`:** **`VÁ HỜ`** (mức lượt 3: **P3** — 1 biểu hiện mang sang E2c ở mức **P3**, cộng 3 điểm nhỏ P3 mới ghi bên dưới).

## Bảng lớp

| `class_slug` | Mức | Số biểu hiện | Vị trí trong đặc tả | Trạng thái | Đếm `ADR-0069` |
|---|---:|---:|---|---|---:|
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (`F05`) | — | 0 | M1.3 (`L148-158`), M2 (`L165-169`), `chua_do_duoc` (`L342-344`) | đóng (`ĐÃ VÁ THẬT`) | **4** (giữ nguyên do `approve`) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) | **P3** | 2 (mang sang E2c: #3, #5) | `L62-64`, `ngoai_pham_vi` (`L304`) | mở (`VÁ HỜ`, mang sang E2c) | **4** (giữ nguyên do `approve`) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) | **P3** | 4 (1 mang sang E2c: #6; 3 nhỏ mới) | `L65`, M1.3 (`L150-151`), M2 (`L166-169`), A2 (`L259`) | mở (`VÁ HỜ`) | **4** (giữ nguyên do `approve`) |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` (`F02`) | **P3** | 1 (chỉ trên Windows) | M2 (`L165`) | mở (nhỏ, Windows miễn) | **2** (giữ nguyên do `approve`) |
| `bo-sot-ca-va-neo-dot-bien-bi-pha` (`F11`) | — | 0 | bảng neo (`L193-201`), chốt 2 (`L103-106`) | không có finding | **0** (giữ nguyên) |

Tổng: **0 P0, 0 P1, 0 P2, 3 lớp P3 mở** (`F04`, `F07`, `F02`), 7 biểu hiện P3 (3 mang sang E2c ở mức **P3**: `F04 #3`, `F04 #5`, `F07 #6`; 4 điểm nhỏ P3 mới trong `r3`). `F05` đã đóng (`ĐÃ VÁ THẬT`). Vì kết luận là `approve`, theo `ADR-0069` Q4.1 không lớp nào tăng đếm (nếu lượt này `changes_requested` thì các lớp đếm 4 đã chạm dừng cứng 5).

## Chi tiết từng finding

### 1. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) — **P3** (2 biểu hiện mang sang E2c)

- **Vị trí:** `wp2178-r3.md:62-64`, `L304`.
- **Bằng chứng tự đo:** đối chiếu `VERDICT-luot1.md` và `VERDICT-luot2.md` với `wp2178-r3.md`: hai biểu hiện `F04 #3` (`ket_thuc_utc` + 2 biến thể `nhip` cho M4.1) và `F04 #5` (thông điệp `"so khong co pid"` cho M4.3) vẫn nằm ngoài phạm vi E2b do tách M4 sang E2c. Đặc tả `r3` đã liệt kê đủ cả hai (cộng `stop` lần hai trên lượt `mo_coi` thiếu `pid` từ `wp2175-r3.md`). Theo `PROTOCOL §8.3`, chuyển ra ngoài scope không tính là `ĐÃ VÁ THẬT`, nên ghi `VÁ HỜ` và mang sang E2c ở mức **P3**.

### 2. `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) — **P3** (1 mang sang E2c + 3 điểm nhỏ mới)

- **Vị trí:** `wp2178-r3.md:65`, `L150-151`, `L166-169`, `L259`.
- **Bằng chứng tự đo:**
  1. **#6 lượt 1 (`KET LUAN` stdout của M4.1):** theo M4 sang E2c (`VÁ HỜ`, mức **P3**; đã ghi rõ ở `L65`).
  2. **Lệch 1 byte giữa `M2` (`L166-167`) và `A2` (`L259`).** `M2` viết: *"Đọc bằng `os.read` tới khi đủ **65** byte hay hết tệp; đóng fd trong `finally`. Đọc được hơn **64** byte thì `null`."* `A2` viết: *"1 MB chữ `a` | `null`, và ca đếm byte đã đọc không quá **64**"*. Tự đo Python 3.12 với đúng vòng lặp `while len(buf) < 65: chunk = os.read(fd, 65 - len(buf))` trên tệp 1 MB: **`bytes read for 1MB file following M2: 65`**, làm assertion `<= 64` của `A2` đỏ. Đề nghị khi thi công: sửa khẳng định `A2` thành `<= 65` (giữ đúng logic phát hiện `> 64` của `M2`).
  3. **Câu lý do bỏ `S_ISREG` ở `M2` (`L168-169`) nói quá tuyệt đối và lệch chi tiết với `_doc_ket_qua`.** `r3` viết *"đúng khuôn `_doc_ket_qua`"* và *"FIFO mở không treo và đọc ra rỗng ... nên mọi tệp không thường đều ra `null`"*. Thực tế `.claude/dev/launcher.py:1370-1372` (`_doc_ket_qua`) **có** kiểm `st_f = os.fstat(fd); if not stat.S_ISREG(st_f.st_mode):`. Với FIFO **có người ghi** (vd. con mở đầu ghi), nếu ghi `b"2026-12-30T09:00:00Z\n"` rồi đóng thì `os.read` đọc được mốc hợp lệ thay vì `null` (không gây treo vì có `O_NONBLOCK`, và không mở bề mặt tấn công mới vì con vốn ghi được tệp thường `nhip` nếu muốn giả mạo nội dung trong `thu_muc`). Đề nghị khi thi công: có thể giữ 3 dòng `os.fstat` + `stat.S_ISREG` như `_doc_ket_qua`, hoặc sửa lời giải thích.
  4. **Câu `dfd_nhip.dong()` ở `M1.3` (`L150-151`):** nên ghi rõ `if dfd_nhip is not None: dfd_nhip.dong()` (giống `dfd_kq` tại `launcher.py:3711, 3747, 3940`), vì trên Windows hoặc khi `_mo_thu_muc_luot` lỗi thì `dfd_nhip` là `None`.

### 3. `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` (`F02`) — **P3** (1 điểm chỉ trên Windows)

- **Vị trí:** `wp2178-r3.md:165`.
- **Bằng chứng tự đo:** `M2` quy định `os.open(thu_muc / "nhip", os.O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` (hai cờ sau lấy qua `getattr(os, ..., 0)`), không nhắc `getattr(os, "O_BINARY", 0)` như nhánh Windows của `_doc_ket_qua` (`launcher.py:1367`). Tự đo trên Windows Python 3.12 (`os.O_BINARY` có mặt, `os.O_NOFOLLOW`/`os.O_NONBLOCK` không có):
  - `2026-12-30T09:00:00Z\x1ajunk`: không `O_BINARY` đọc ra `b'2026-12-30T09:00:00Z'` (`match=True`) | có `O_BINARY` đọc ra `b'2026-12-30T09:00:00Z\x1ajunk'` (`match=False`);
  - `2026-12-30T09:00:00Z\r\r\n`: không `O_BINARY` đọc ra `b'2026-12-30T09:00:00Z\r\n'` (`match=True`) | có `O_BINARY` đọc ra `b'2026-12-30T09:00:00Z\r\r\n'` (`match=False`);
  - `2026-12-30T09:00:00Z\n\x1a`: không `O_BINARY` đọc ra `b'2026-12-30T09:00:00Z\n'` (`match=True`) | có `O_BINARY` đọc ra `b'2026-12-30T09:00:00Z\n\x1a'` (`match=False`).
- **Vì sao P3:** POSIX không có `O_BINARY` và không dịch `0x1a`/`\r\r\n`; tệp `nhip` hợp lệ do `_ghi_nhip` tạo không bao giờ chứa `0x1a` hay `\r`; Windows đã được chủ kho miễn CI và đo lường. Khi thi công chỉ cần thêm `| getattr(os, "O_BINARY", 0)` cho đúng khuôn `_doc_ket_qua:1367`.

## Trả lời 4 câu hỏi bắt buộc cho r3

1. **M1 mục 3 (ghim `dfd_nhip` trước `_phong`, đi qua `_ghi_tep_0600`, mở lỗi thì không ghi và đếm lỗi) — còn khe ghi theo đường dẫn bị lái, để lại tệp tạm, xoá tệp có sẵn, rò fd, hay đụng `dfd_kq`/`dfd_luot`/E1b?**
   - **Ghi theo đường dẫn bị lái (POSIX):** **đã đóng.** `dfd_nhip` mở bằng `_mo_thu_muc_luot(thu_muc)` (`O_RDONLY | O_DIRECTORY | O_NOFOLLOW`) trước `_phong`, và `_ghi_tep_0600` (`launcher.py:1391-1401`) dùng `dir_fd=dfd` cho `os.open` và `src_dir_fd=dfd, dst_dir_fd=dfd` cho `os.replace`. Mở `dfd_nhip` lỗi thì `dfd_nhip = None`, không gọi `_ghi_tep_0600` và tăng `nhip_loi` (không dự phòng ghi theo đường dẫn). Trên Windows (không có `dir_fd`), `chua_do_duoc` (`L342-344`) khai trung thực là đi đường `mkstemp` của `_ghi_tep_0600`.
   - **Để lại tệp tạm:** **đã đóng.** `_ghi_tep_0600` dọn `tam` trong `except BaseException:` (`launcher.py:1402-1405`), bao phủ cả `OSError` lẫn `KeyboardInterrupt`.
   - **Xoá tệp có sẵn:** **đã đóng.** `except BaseException` chỉ bọc sau khi `os.open(..., O_CREAT | O_EXCL | O_NOFOLLOW)` đã thành công; trùng tệp/symlink cài sẵn ném `FileExistsError` và không chạy `os.unlink`.
   - **Rò fd:** **đã đóng.** `_ghi_tep_0600` thấy `rieng = False` nên không đóng `dfd_nhip`; `dfd_nhip.dong()` đóng ở `finally` vòng chờ (nhớ rào `if dfd_nhip is not None:` — `F07 #4`); `_FdGhim.__del__ = dong` tự đóng trên các đường thoát sớm trước vòng chờ (`dau_profile`, `_phong` lỗi, `hoan_phat_lai` ném).
   - **Đụng `dfd_kq`/`dfd_luot`/E1b:** **không.** `dfd_nhip` là `_FdGhim` riêng; mở ở cùng vùng `L3682-3700` (trước `_phong` và trước pha `hoan_phat_lai` của E1b); `A1` vá `_mo_thu_muc_luot` trên ca không bật chụp workspace và không có `{KET_QUA_FILE}`; `A1` bọc `_ghi_tep_0600` lọc `duong.name == "nhip"`.
2. **M2 (đọc bằng `os.open` với `O_NOFOLLOW | O_NONBLOCK`, không kiểm `S_ISREG`) — lý do bỏ `S_ISREG` có đúng không; còn đường nào ép không đo được thành giá trị (`F02`) hay treo?**
   - **Không treo trên POSIX:** đúng (`O_NOFOLLOW` → `ELOOP` cho symlink; `O_NONBLOCK` mở/đọc không chặn với FIFO cả khi không có hay có người ghi; thư mục → `EISDIR`; socket → `ENXIO`).
   - **Lý do bỏ `S_ISREG` chưa chính xác hoàn toàn (`F07 #3`):** FIFO **có người ghi** ghi `2026-12-30T09:00:00Z\n` rồi đóng sẽ trả mốc thay vì `null` (khác `_doc_ket_qua:1370-1372` có `fstat`+`S_ISREG`); tuy nhiên không mở bề mặt tấn công mới vì con vốn ghi được vào `thu_muc`.
   - **Ép không đo được thành giá trị (`F02`):** trên POSIX **không** còn đường nào. Trên Windows, thiếu `getattr(os, "O_BINARY", 0)` làm `0x1a` và `\r\r\n` bị dịch chế độ text thành mốc hợp lệ (`F02` P3, Windows đã miễn).
3. **A1–A4, 19 đột biến, ước lượng ~375/450, danh sách mang sang E2c, bảng neo:**
   - **Số đột biến:** `A1 (10) + A2 (8) + A3 (1) = 19` — **khớp chính xác**.
   - **Ước lượng kích thước (`L287-300`):** `launcher.py`: `27 + 16 + 24 + 4 = 71`; `launcher_test.py`: `45 + 115 + 62 + 20 + 5 + 57 (=19×3) = 304`; tổng **`375 / 450`** (biên dư `75` dòng) — **khớp chính xác**.
   - **Danh sách mang sang E2c (`L60-66`):** đầy đủ cả `F04` (`stop` lần hai trên `mo_coi` thiếu `pid`, `ket_thuc_utc` + 2 biến thể `nhip`, `"so khong co pid"`) và `F07` (`KET LUAN` stdout).
   - **Quét AST độc lập bảng neo trên `c2bd2a8`:** quét mọi `ast.Constant` chuỗi `len >= 8` trong `launcher_test.py` xuất hiện đúng 1 lần trong `launcher.py` tại `dfd_kq/luot` (`L3680-3715`), `wait_loop` (`L3765-3815`), `status` (`L3982-4011`), `stop` (`L4013-4052`):
     - `dfd_kq/luot`: 3 neo `L3688-3690` thuộc nhánh lỗi `dfd_kq`, 5 neo `L3703-3706` thuộc `dau_profile` — không chạm khi chèn mở `dfd_nhip` riêng;
     - `wait_loop`: `124_khi_chau_con_song` (`L3792`, đã có trong bảng), 4 neo `L3805-3813` thuộc `finally:` không sửa;
     - `status`: `r1252_status_khong_an_toan` (`L3991`) và `so_hong_im_lang` (`L4010`), đều có trong bảng;
     - `stop`: `stop_de_len_luot_da_xong` (`L4037-4038`) và `bao_da_giet_du_chua_giet` (`L4046-4047`), đều có trong bảng của E2.
     → **0 neo bị sót (`F11` = 0).**
   - **A1–A4:** đủ và khả thi; chỉ còn lưu ý `<= 65` vs `<= 64` ở dòng 1 MB của A2 (`F07 #2`).
4. **Còn mâu thuẫn nào giữa các phần của r3, hay giữa r3 và mã?**
   - Ngoài 3 điểm P3 (`M2:166` `65` vs `A2:259` `64`; `M2:168-169` nói *"đúng khuôn `_doc_ket_qua`"* mà bỏ `fstat`/`S_ISREG`; `M2:165` thiếu `O_BINARY` trên Windows) và chú thích `if dfd_nhip is not None:` (`M1.3:150-151`), không còn mâu thuẫn nào khác.
   - Phân loại Windows theo `ADR-0060` M3 đúng thứ tự: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước miễn (`owner_waived`, không ghi `not_required`). Dòng `mien_cong:` (`K6,K7`, `D2`) dùng đúng gạch dài `—`.

## Đã kiểm mà không thấy lỗi

- SHA-256 kiểm bằng Python `hashlib` trước khi đọc: `wp2178-r3.md` (`0ea7b647...69c3b`), `wp2178-r2.md` (`3175a669...565bd`), `VERDICT-luot2.md` (`5aa85090...f026c`), `VERDICT-luot1.md` (`3976dc0d...fab79`), `wp2175-r3.md` (`34013ecc...af695`), `wp2159-r1-frozen.md` (`4f78afa2...94c9e`).
- `git rev-parse HEAD` đúng `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`, `git status --short` rỗng.
- Đọc trọn `wp2178-r3.md`, `wp2178-r2.md`, `VERDICT-luot2.md`, `VERDICT-luot1.md`, `wp2175-r3.md`, `wp2159-r1-frozen.md`, `ADR-0060`, `ADR-0068`, `ADR-0069`.
- Đọc mã `.claude/dev/launcher.py`: `_danh_tinh`, `_cung_thu_muc`, `_mo_thu_muc_luot` (`L1321`), `_FdGhim` (`L1331`), `_doc_ket_qua` (`L1349`), `_ghi_tep_0600` (`L1386`), `_ghi_so` (`L2479`), toàn bộ `lenh_run` (`L3477-3980`, kiểm chỗ mở/đóng `dfd_kq`, `dfd_luot`, vòng chờ con, nhánh quá hạn), `lenh_status` (`L3982-4011`), `lenh_stop` (`L4013-4052`). Quét mọi chỗ dùng `_ghi_tep_0600`, `_mo_thu_muc_luot`, `_FdGhim`, `dfd_kq`, `dfd_luot`, `_doc_ket_qua` trong `launcher.py`.
- Đọc mã `.claude/dev/launcher_test.py`: `t62` (`L1318-1390`), `124_khi_chau_con_song` (`L19935-19942`), `chay_dot_bien` (`L21720-21760`, `L21875-21915`); quét AST độc lập mọi `ast.Constant` chuỗi `len >= 8` khớp đúng 1 lần trong 4 vùng sửa.
- Tự đo bằng Python trên Windows: sự có mặt của `O_NOFOLLOW`/`O_NONBLOCK`/`O_BINARY`/`O_DIRECTORY`; mở thư mục bằng `os.open` (`PermissionError`); so sánh `os.open(..., os.O_RDONLY)` có và không có `O_BINARY` trên `0x1a`, `\r\n`, `\r\r\n`, `\r`, `\nx`, `\n\x1a`; vòng lặp đọc 65 byte của M2 trên tệp 1 MB trả `65`.
- Kiểm lại phép đếm `19` đột biến (`10 + 8 + 1`) và ước lượng kích thước (`71 + 304 = 375/450`).

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows**, chỉ đọc kho, chưa có mã `T`: không chạy `launcher_test.py`, `chay_dot_bien()`, `t116`, `t117`, `ruff`, `doctrine-scan`, hay phép đo `SIGKILL` trên Linux (A4); không tự tạo/đo được FIFO/symlink POSIX (`ELOOP`, `O_NONBLOCK`) tại máy này.
- Không có mạng / GitHub API: chưa đọc trực tiếp Issue #2178, Issue #2175, comment #8223024782, #8220703573, #8218254461, và chưa fetch `origin/master`.
- Mã đã land của `E1b` (`wp2159`) và `E2` (`wp2175`) chưa có trên mốc `c2bd2a8`, nên đối chiếu dựa trên đặc tả đóng băng `wp2159-r1-frozen.md` và `wp2175-r3.md`; Chốt 1–3 vẫn phải chạy lại trên nền `B` trước khi cấp lease.

KET_LUAN: approve
