# VERDICT — Review đặc tả wp2178 r2 (E2b, lượt 2, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2178-r2.md` (sha256: `3175a669c4817215192f1e4eecbb209584fb8be3686ff33ffe6ed233fb0565bd`, đã kiểm khớp trước khi đọc)
- **Bản trước & lượt trước:** `wp2178-r1.md` (`7dd1ff3e32a1bae884ecae74a543a3bd7c92ed5d77e6538175c36f6cf4615e57`), `VERDICT-luot1.md` (`3976dc0dfb8b3a15eac49c8ed7810e3d6537f3eaceec537b7ad18f6212afab79`)
- **Đặc tả phụ thuộc:** `wp2175-r3.md` (`34013eccdfc5ff8d76e66feb3350cec6b861e09ecd22867fa9b46d5ece4af695`), `wp2159-r1-frozen.md` (`4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`)
- **Mốc kho (HEAD):** `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060` (M1, M3, M9), `ADR-0067` (E1–E5), `ADR-0068` (Q1 / `INV-12`), `ADR-0069` (Q2–Q6), `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §5, §8, §8.3, §12.
- **Lượt:** 2 (review đặc tả `r2`, chưa có mã `T`)

## Tóm tắt

`wp2178 r2` đã vá sạch hai biểu hiện gốc của `F05` (CRLF và vị trí lần ghi nhịp đầu trong `try`), sửa đúng `nhip_loi` ở `M1.4`/`chua_do_duoc` cùng các điểm câu chữ `F07`, bổ sung đủ danh sách ca tập trung ở `Kiểm chung`, tách đúng `124_khi_chau_con_song` khỏi đích `(0, 0)`, và tách hợp lệ M4 sang `E2c` theo `ADR-0053` (ước lượng `388/450`, 19 đột biến khớp).

Tuy nhiên, phần **tự mở rộng mới** trong `F05` (kiểm danh tính thư mục lượt và tạo tệp tạm độc quyền trong lúc con còn sống) và một số điểm nhỏ khi chuyển M4 sang `E2c` tạo ra lỗi mới cần sửa trước khi approve:

1. **`F05` (`hop-dong-nhip-chua-khep-dua-luong-va-bien-test`) — P2 (`VÁ SINH LỖI MỚI`):**
   - `chua_do_duoc` (`L314-316`) khẳng định sai rằng `os.replace` *"không ghi đè được tệp có sẵn ở nơi khác"* trong khe TOCTOU; thực tế tự đo cho thấy nếu con tráo `thu_muc` thành symlink sang thư mục khác giữa bước kiểm và bước ghi, `os.replace` đi theo symlink ở thư mục cha và **ghi đè** tệp `nhip` có sẵn ở thư mục đích.
   - M1.3 (`L138-139`) giữ `finally` xoá tệp tạm vô điều kiện (`"xb"` / `O_CREAT|O_EXCL` nhưng không giới hạn chỉ xoá khi đã tạo thành công); tự đo cho thấy khi `"xb"` ném `FileExistsError` (đúng kịch bản symlink/tệp cài sẵn ở A1 `L196-197`), `finally: tam.unlink()` xoá mất tệp/symlink có sẵn.
   - M1.3 (`L132-135`) còn mơ hồ khi `chup_workspace=True`, `_CO_DIR_FD=True` mà `_mo_thu_muc_luot` lỗi (`dfd_luot=None`); đồng thời phía đọc M2 (`L152-153`) chưa buộc `is_file()` nằm trong `try ... except OSError` (tự đo: `Path.is_file()` ném lại `PermissionError`) và còn khe TOCTOU `is_file()` → `open("rb")` có thể treo FIFO khi con đang sống (khác `_doc_ket_qua` dùng `O_NONBLOCK` + `fstat`).
2. **`F04` (`tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`) — P3 (`VÁ HỜ`, finding mang sang E2c):** hai biểu hiện gốc (#3: `ket_thuc_utc` + hai biến thể `nhip` cho M4.1; #5: thông điệp `"so khong co pid"` cho M4.3) chỉ "đóng" nhờ tách M4 sang `E2c`, nên theo §8.3 phải ghi `VÁ HỜ` (định mức **P3** theo tiền lệ `wp2175 r2`), không phải `ĐÃ VÁ THẬT`.
3. **`F07` (`mau-thuan-nho-cau-chu-va-bien-du-tran`) — P3 (`VÁ HỜ` + 4 điểm nhỏ mới):** #6 (`KET LUAN` stdout của M4.1) theo M4 sang `E2c`; `L178` gán nhầm nguyên nhân `KHONG_DO` trên Linux cho nhãn `("posix", ...)`; `L67-68` sót danh sách mang sang E2c (`F04 #3`, `F04 #5`, `F07 #6`); `M1.4` (`L143-145`) liệt kê ví dụ thiếu vài nhãn cũng đi qua `L3967`; `A1` (`L193-194`, `L198-199`) nên nêu rõ vá `os.replace` có lọc `dst == thu_muc / "nhip"`.

Vì còn **1 lớp P2 mở (`F05`)**, theo `ADR-0060` M1 kết luận là **`changes_requested`**.

**Cảnh báo đếm `ADR-0069` Q4 & Q6:** `F05`, `F04`, `F07` đang ở đếm **3**; vì lượt 2 là `changes_requested` và cả ba lớp đều còn finding (kể cả finding mang sang), cả ba tăng lên đếm **4** (**không** chạm dừng cứng 5 — lần thứ 5 mới dừng cứng). Trước lượt sửa `r3` (cũng là revision cuối cùng trước trần 3 revision đặc tả ở Q2), phiên điều phối phải ghi mục sổ `uy_quyen_quyet_dinh.v1` loại `xet_lai_cach_lam` neo đúng lượt `(dac_ta, 2)` trên Issue #2178 cho cả ba slug.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu từng finding và từng biểu hiện của `VERDICT-luot1.md` trên `wp2178-r2.md` và mã `c2bd2a8`:

### 1. `F05` — `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (lượt 1: P2, 2 biểu hiện)

- **Biểu hiện #1 (lệch CRLF giữa ghi và đọc trên Windows):** **ĐÃ VÁ THẬT.** M1.3 (`L136-137`) buộc ghi đúng 21 byte ASCII (`YYYY-MM-DDTHH:MM:SSZ\n`, `bytes`, không qua chế độ văn bản). M2 (`L153-155`) buộc mở `"rb"`, đọc tối đa 64 byte, giải mã `ascii`, khớp `r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z)(\r?\n)?"` (nhận cả LF và CRLF). A1 (`L188-189`) kiểm đúng 21 byte kết thúc `\n`; A2 (`L213`, `L233`) thêm dòng `...\r\n` và đột biến bỏ `\r?`. Tự đo Python: `len(b'2026-12-30T09:00:00Z\n') == 21`; regex khớp LF, CRLF, không newline và loại `\r`, `\n\n`, `\r\r\n`, `Zx`.
- **Biểu hiện #2 (vị trí lần `_ghi_nhip` đầu so với `try:` bọc `except KeyboardInterrupt`):** **ĐÃ VÁ THẬT.** M1.2 (`L122-124`) khoá tường minh cả `ban_ghi["nhip_loi"] = 0` và lần gọi `_ghi_nhip(...)` đầu tiên nằm **bên trong** khối `try:` có `except KeyboardInterrupt`. A1 (`L198-199`, `L207`) tiêm `KeyboardInterrupt` ở lần ghi thứ **nhất** (và riêng một ca ở lần thứ hai), đòi `bi_ngat` qua đường trong (không qua lưới ngoài E1b), có khoá `nhip_loi`, kèm đột biến *"lần ghi nhịp đầu đặt trước `try`"*.
- **Phần tự thêm ở r2 (kiểm danh tính thư mục lượt, tạo tệp tạm độc quyền):** **VÁ SINH LỖI MỚI (xem chi tiết F05 bên dưới).** Hai lỗi cụ thể: lời khai sai ở `chua_do_duoc` (`L314-316`) về `os.replace` trong khe TOCTOU, và `finally` xoá tệp tạm vô điều kiện (`M1.3:139`) làm xoá tệp/symlink cài sẵn khi `"xb"` ném `FileExistsError`; cộng thêm khe mơ hồ `dfd_luot` (`M1.3:132-135`) và `is_file()`/`open("rb")` trong M2 (`L152-153`).
- **Xếp nhãn cả lớp `F05`:** **`VÁ SINH LỖI MỚI`** (mức lượt 2: **P2**).

### 2. `F04` — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (lượt 1: P2, 5 biểu hiện)

- **Biểu hiện #1 (`124_khi_chau_con_song` không thể cho `(0, 0)` trên `chay_dot_bien()`):** **ĐÃ VÁ THẬT** về tiêu chí nghiệm thu (`L178`, `L281-283` đã tách khỏi đích `(0, 0)` và chỉ đòi `t117` xanh). Lưu ý sai lệch câu chữ về cơ chế Linux tại `L178` được ghi ở `F07`.
- **Biểu hiện #2 (danh sách ca tập trung ở `Kiểm chung` thiếu `t116`, `t63`, `r1252_status_va_chu_ky_byte_la`, `t52_so_hong_KHONG_duoc_im_lang`, `r1757_cach_ly`, `r2118_*`):** **ĐÃ VÁ THẬT.** `Kiểm chung` (`L280-283`) đã bổ sung đầy đủ cả 6 nhóm (cộng `r387_*`), đã đối chiếu tồn tại trong `.claude/dev/launcher_test.py`.
- **Biểu hiện #3 (A4 thiếu khẳng định `ket_thuc_utc` và thiếu hai biến thể `nhip` hợp lệ / `khong_co` cho M4.1):** **VÁ HỜ** (chỉ rời khỏi đặc tả vì M4 tách sang `E2c`; theo §8.3 *"chuyển biểu hiện ra ngoài scope không được tính là vá"*). Định mức mang sang E2c ở lượt này: **P3** (theo tiền lệ `wp2175 r2` cho phần tách sang packet kế nhiệm).
- **Biểu hiện #4 (A1 thiếu `KeyboardInterrupt` lần ghi đầu, `type(so["nhip_loi"]) is int`, `OSError` ở `os.replace` / thư mục bị xoá):** **ĐÃ VÁ THẬT** cho phần cốt lõi (`L189`, `L193-194`, `L198-199` đã thêm đủ `type(so["nhip_loi"]) is int`, `OSError` ở cả ghi tệp tạm lẫn `os.replace`, `KeyboardInterrupt` ở lần 1 và lần 2; trường hợp thư mục bị xoá được chặn bởi kiểm danh tính `L195` và không gọi `mkdir` `L192`). Lưu ý nhỏ: A1 (`L196-197`) chưa kiểm symlink cài sẵn không bị xoá bởi `finally` (đã neo vào `F05`).
- **Biểu hiện #5 (A4 nhánh 3 chưa đòi khớp thông điệp `"so khong co pid"`):** **VÁ HỜ** (chỉ rời khỏi đặc tả vì M4 tách sang `E2c`; theo §8.3 không tính là vá). Định mức mang sang E2c ở lượt này: **P3**.
- **Xếp nhãn cả lớp `F04`:** **`VÁ HỜ`** (mức lượt 2: **P3** — không còn biểu hiện P2 mở trong phạm vi E2b; #3 và #5 mang sang E2c ở mức **P3**).

### 3. `F07` — `mau-thuan-nho-cau-chu-va-bien-du-tran` (lượt 1: P3, 6 biểu hiện)

- **Biểu hiện #1 (lời khai `nhip_loi` ở lưới ngoài E1b sai với mã):** **ĐÃ VÁ THẬT.** M1.4 (`L143-146`) và `chua_do_duoc` (`L312-313`) nói đúng rằng lối ra trước vòng chờ và lưới ngoài E1b **không có** khoá `nhip_loi`, vắng khoá nghĩa là không đo. Đã kiểm lại trên `launcher.py:3477-3980` và `wp2159-r1-frozen.md` M1.5 / M2.2 Nhánh B2.
- **Biểu hiện #2 (`nguon_cap_viec:41` khai sai E1b sửa `lenh_status`, `lenh_stop`):** **ĐÃ VÁ THẬT** (`L41` đã sửa đúng: E1b sửa `lenh_run` và thêm decorator bọc nó).
- **Biểu hiện #3 (`ngoai_pham_vi:247` mâu thuẫn M4.1–M4.2 về mã thoát):** **ĐÃ VÁ THẬT** trong phạm vi E2b (M4 đã tách sang E2c, nên E2b không đổi mã thoát nào).
- **Biểu hiện #4 (`hinh_dang_ke_thua:57` gộp nhầm F11 vào đếm 2):** **ĐÃ VÁ THẬT** (`L85-87` tách đúng 4 lớp đếm 2 và F11 đếm 0).
- **Biểu hiện #5 (M2 thiếu `is_file()` và kiểm ngày giờ có thật):** **ĐÃ VÁ THẬT** (`L152`, `L154-155` đã thêm `is_file()` và `datetime.strptime`). Hai biên nhỏ (`is_file()` ngoài `try` và TOCTOU FIFO) được xếp vào `F05` do cùng cơ chế đua luồng/lỗi đọc tệp `nhip` sống.
- **Biểu hiện #6 (M4.1 thiếu quy định stdout `KET LUAN`):** **VÁ HỜ** (chỉ rời khỏi đặc tả theo M4 sang E2c; chưa được ghi vào danh sách mang sang E2c ở `L67-68`). Định mức mang sang E2c: **P3**.
- **Xếp nhãn cả lớp `F07`:** **`VÁ HỜ`** (mức lượt 2: **P3**, cộng 4 điểm nhỏ mới ghi bên dưới).

### Đánh giá riêng phép chia M4 → E2c (`ADR-0053` & §12)

- **Hợp lệ theo `ADR-0053`:** nếu giữ M4 cùng toàn bộ vá r2, ước lượng tăng từ `397` (`r1`) lên ~`479` dòng (`388` của r2 + `~91` của M4 gồm `~21` mã, `55` test A4, `15` cho 5 đột biến), vượt trần `450` của `sensitive` (`ADR-0053@8ab10079...` hợp lệ trên `--first-parent HEAD`). Tách M4 cùng ca và 5 đột biến theo đúng đường chia đã khai ở `r1` (`L235-236`) trước khi cấp lease/code là hợp lệ.
- **Hợp lệ theo §12 (Stable Slice):** E2b (M1–M3) hữu ích độc lập (`status` và `stop` biết mốc nhịp cuối), không phụ thuộc M4, không làm yếu security/gate (lượt `dang_chay` thiếu `pid` vẫn giữ `Chan(MA_THAM_SO, "so khong co pid")`), và có bộ test/đột biến dương riêng.
- **Thiếu sót khi bàn giao finding sang E2c:** `wp2178-r2.md` `L67-68` mới ghi E2c mang *"F04 phần gọi `stop` lần hai trên lượt `mo_coi` thiếu `pid` ở đếm 2"* (từ `wp2175-r3.md`), **bỏ sót** ba biểu hiện đi theo M4 từ `VERDICT-luot1.md`: `F04 #3` (`ket_thuc_utc` + hai biến thể `nhip` M4.1), `F04 #5` (`"so khong co pid"` M4.3), và `F07 #6` (stdout `KET LUAN` M4.1). Phải bổ sung đủ ba mục này vào câu mang sang E2c (F04 vẫn ở đếm 2 theo `ADR-0069` Q3).

## Bảng lớp

| `class_slug` | Mức | Số biểu hiện | Vị trí trong đặc tả | Trạng thái | Đếm `ADR-0069` |
|---|---:|---:|---|---|---:|
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (`F05`) | **P2** | 4 (mới) | M1.3 (`L132-135`, `L138-139`), M2 (`L152-153`), A1 (`L196-197`), `chua_do_duoc` (`L314-316`) | mở (`VÁ SINH LỖI MỚI`) | **4** (3 → 4; lần thứ 4, chưa chạm dừng cứng 5; cần `xet_lai_cach_lam`) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) | **P3** | 2 (mang sang E2c: #3, #5) | `L67-68`, `ngoai_pham_vi` (`L266`) | mở (`VÁ HỜ`, mang sang E2c) | **4** (3 → 4; lần thứ 4, chưa chạm dừng cứng 5; cần `xet_lai_cach_lam`) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) | **P3** | 5 (1 mang sang E2c: #6; 4 nhỏ mới) | `L67-68`, M1.4 (`L143-145`), `L178`, A1 (`L193-194`, `L198-199`) | mở (`VÁ HỜ`) | **4** (3 → 4; lần thứ 4, chưa chạm dừng cứng 5; cần `xet_lai_cach_lam`) |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` (`F02`) | — | 0 | M2 (`L150-158`), A2 (`L209-233`) | không có finding | **2** (giữ nguyên) |
| `bo-sot-ca-va-neo-dot-bien-bi-pha` (`F11`) | — | 0 | bảng neo (`L174-182`), chốt 2 (`L75-78`) | không có finding | **0** (giữ nguyên) |

Tổng: **3 lớp mở** (0 P0, 0 P1, **1 P2**, **2 P3**), **11 biểu hiện** (trong đó 3 biểu hiện mang sang E2c ở mức P3: `F04 #3`, `F04 #5`, `F07 #6`). **Tất cả ba lớp `F05`, `F04`, `F07` chuyển lên đếm 4** (cần ghi mục sổ `xet_lai_cach_lam` neo `(dac_ta, 2)` trước `r3`; **lần thứ 5 sẽ là dừng cứng**).

## Chi tiết từng finding

### 1. `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (`F05`) — **P2** (4 biểu hiện mới trong phần r2 thêm)

- **Vị trí:** `wp2178-r2.md:132-135`, `L138-139`, `L152-153`, `L196-197`, `L314-316`.
- **Bằng chứng tự đo:**
  1. **Lời khai sai ở `chua_do_duoc` (`L314-316`) về `os.replace` trong khe TOCTOU.** Đặc tả viết: *"Tệp tạm tạo độc quyền và `os.replace` không đi theo symlink ở đích, nên trong khe ấy **không ghi đè được tệp có sẵn ở nơi khác**; nhiều nhất là để lại một tệp `nhip` hay tệp tạm trong thư mục bị lái tới."* Tự đo bằng Python 3.12 trên thư mục tạm ngoài kho: `os.replace(victim / 'nhip.1.abcdef12.tmp', victim / 'nhip')` khi `victim / 'nhip'` đã chứa `b'OLD-CONTENT'` đã **ghi đè thành `b'2026-12-30T09:00:00Z\n'`**. Nếu con tráo `thu_muc` thành symlink sang `victim` sau bước `_cung_thu_muc`/`_danh_tinh`, `os.replace` đi theo symlink ở **thư mục cha** và ghi đè `victim/nhip` có sẵn. Đối chứng trong mã: `_ghi_tep_0600` (`launcher.py:1386-1405`) phải dùng `dir_fd=dfd` cho cả `os.open`, `os.replace` (`src_dir_fd=dfd, dst_dir_fd=dfd`), và `os.unlink` chính vì lý do này.
  2. **`finally` xoá tệp tạm vô điều kiện làm xoá tệp/symlink có sẵn khi `"xb"` ném `FileExistsError` (`M1.3:138-139`, `A1:196-197`).** M1.3 kết hợp tạo độc quyền (`"xb"` / `O_CREAT|O_EXCL`) với *"Khối `finally` xoá tệp tạm nếu còn, bỏ qua `OSError` khi xoá."* Tự đo bằng Python:
     - `open(sym, 'xb')` ném `FileExistsError` và giữ nguyên `outside.txt` (`b'KEEP'`);
     - `open(existing, 'xb')` ném `FileExistsError`, nhưng nếu `finally` gọi `f.unlink()` vô điều kiện (chép khuôn `_ghi_so` tại `launcher.py:2495-2498`), **tệp có sẵn bị xoá** (`exists = False`).
     Đối chứng trong mã: `_ghi_tep_0600` (`launcher.py:1395-1405`) chỉ gọi `os.unlink(tam, dir_fd=dfd)` trong `except BaseException:` **sau** khi `os.open(..., O_CREAT | O_EXCL)` thành công. A1 (`L196-197`) hiện cũng chưa khẳng định symlink/tệp cài sẵn còn nguyên sau lần ghi thất bại.
  3. **Mơ hồ nhánh `dfd_luot is None` khi `chup_workspace=True` (`M1.3:132-135` vs `launcher.py:3695-3700, 3828`).** Trên `c2bd2a8`, `dfd_luot` chỉ mở khi `ban_ghi["chup_workspace"]` là `True` (đóng ở `L3841-3842`, tức còn mở suốt vòng chờ khi bật cờ chụp). Khi bật `chup_workspace` trên POSIX mà `_mo_thu_muc_luot` lỗi (bị `contextlib.suppress(OSError)` nuốt ở `L3698`), `dfd_luot` là `None`. Ở `L3828`, chốt chụp kiểm `if _CO_DIR_FD` nên `_cung_thu_muc(thu_muc, None)` trả `False` (fail-closed). Câu *"có `dir_fd` thì `_cung_thu_muc`, không có thì `_danh_tinh`..."* ở M1.3 chưa phân biệt rõ `chup_workspace=False` (dùng `danh_tinh_luot`) với `chup_workspace=True` nhưng mở `dfd_luot` lỗi (nên fail-closed như `L3828`).
  4. **M2 (`L152-153`): `Path.is_file()` ném lại `PermissionError` và còn khe TOCTOU FIFO.** Tự đo `inspect.getsource(pathlib.Path.is_file)` và `pathlib._IGNORED_ERRNOS` trên Python 3.12: `is_file()` chỉ nuốt `(ENOENT=2, ENOTDIR=20, EBADF=9, ELOOP=10062/40)`, **ném lại `PermissionError` (`EACCES`)**. Nếu executor đặt `if not p.is_file(): return None` trước khối `try: ... except OSError:`, lỗi quyền ở `stat` sẽ thoát ra thay vì trả `null`. Ngoài ra, khi lượt còn `dang_chay` (con đang sống), con có thể thay `nhip` bằng FIFO giữa `is_file()` và `open("rb")`, làm `status` treo (đối chứng: `_doc_ket_qua` tại `launcher.py:1357-1370` dùng `O_RDONLY | O_NOFOLLOW | O_NONBLOCK` rồi `fstat` + `stat.S_ISREG`).
- **Hướng vá đề xuất (cho `r3`):**
  - Sửa `M1.3` để: (a) chỉ xoá tệp tạm khi phép tạo độc quyền đã thành công (như `_ghi_tep_0600:1402-1405`), và A1 (`L196-197`) kiểm symlink cài sẵn không bị xoá; (b) hoặc thao tác qua `dir_fd` (khi có `dfd_luot`, đóng thật khe TOCTOU) và sửa lại đúng câu `chua_do_duoc` (`L314-316`) cho nhánh không có `dir_fd` (nói thẳng `os.replace` có thể ghi đè `nhip` có sẵn trong thư mục đích nếu bị tráo thư mục cha giữa hai bước); (c) ghi rõ khi `chup_workspace=True` và `_CO_DIR_FD` mà `dfd_luot is None` thì fail-closed (`nhip_loi += 1`), còn khi `chup_workspace=False` thì dùng `danh_tinh_luot`.
  - Sửa `M2` để đặt `is_file()` **bên trong** `try ... except OSError` (và trên POSIX nên mở bằng `O_RDONLY | O_NOFOLLOW | O_NONBLOCK` + `fstat` kiểm `S_ISREG` như `_doc_ket_qua`, hoặc ghi rõ giới hạn TOCTOU FIFO trong `chua_do_duoc`).

### 2. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) — **P3** (2 biểu hiện mang sang E2c)

- **Vị trí:** `wp2178-r2.md:67-68`, `L266`.
- **Bằng chứng tự đo:** đối chiếu `VERDICT-luot1.md` với `wp2178-r2.md`: hai biểu hiện `F04 #3` (`ket_thuc_utc` và hai biến thể `nhip` hợp lệ/`khong_co` của M4.1) và `F04 #5` (khớp thông điệp `"so khong co pid"` của M4.3) chỉ rời khỏi phạm vi vì M4 tách sang `E2c`. Theo `PROTOCOL §8.3`, chuyển ra ngoài scope không tính là vá, nên xếp **`VÁ HỜ`** và mang sang `E2c` ở mức **P3** (cùng tiền lệ `wp2175 r2`).

### 3. `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) — **P3** (1 mang sang E2c + 4 điểm nhỏ mới)

- **Vị trí:** `wp2178-r2.md:67-68`, `L143-145`, `L178`, `L193-194`, `L198-199`.
- **Bằng chứng tự đo:**
  1. **#6 của lượt 1 (`KET LUAN` stdout của M4.1):** theo M4 sang `E2c` (`VÁ HỜ`, mức **P3**).
  2. **`L67-68` sót danh sách mang sang E2c:** chỉ liệt kê *"F04 phần gọi `stop` lần hai trên lượt `mo_coi` thiếu `pid` ở đếm 2"*, chưa ghi `F04 #3`, `F04 #5`, và `F07 #6` từ `VERDICT-luot1.md`.
  3. **`L178` sai cơ chế Linux của `124_khi_chau_con_song`:** viết *"đã mang nhãn ấy [`("posix", ...)`] từ nền, nên `chay_dot_bien()` báo nó là không đo được trên Linux"*. Đọc `.claude/dev/launcher_test.py:21737-21740`: `if (nen == "posix") == LA_WINDOWS:` chỉ bỏ qua trên **Windows**. Trên **Linux**, `chay_dot_bien()` vẫn chạy `t62`, và chính `t62` (`L1321-1334`) trả chuỗi skip nên `ket_luan_mutant` (`L21883-21888`) trả `KHONG_DO` (kết quả vẫn là `(0, 1)`, chỉ lệch lý do).
  4. **`M1.4` (`L143-145`):** liệt kê ví dụ lối ra đi qua `L3967` thiếu `ghi_workspace`, `khong_do_duoc_workspace`, `trust_tam_chua_go` và `bi_ngat` ở `chup_sau`/`_cho_cay_chet_truoc_bam` (dù câu dẫn *"mọi lối ra đi qua lần ghi ấy sau khi khối `try` của vòng chờ đã bắt đầu"* đã bao hàm đúng).
  5. **`A1` (`L193-194`, `L198-199`):** nên ghi rõ phép vá `os.replace` lọc theo đích `thu_muc / "nhip"` (như `L187`), tránh làm đỏ `_ghi_so` (`launcher.py:2494`). *(Lưu ý thêm: ở A2, dòng thư mục `nhip` không giết được đột biến bỏ `is_file` vì `IsADirectoryError` là `OSError` trả `null`; dòng FIFO mới giết được trên POSIX.)*

## Trả lời 5 câu hỏi bắt buộc

1. **M1 — còn khe ghi nhịp ngoài `try`, sau vòng, vào `run.json`, tạo lại thư mục, để lại tệp tạm, hay ghi theo đường dẫn bị lái?**
   - Ngoài `try`: **đã khép** (`ban_ghi["nhip_loi"] = 0` và lần ghi đầu đặt trong `try` có `except KeyboardInterrupt`).
   - Sau vòng: **đã khép** (vòng lặp trong luồng chính, không có luồng nền).
   - Vào `run.json`: **đã khép** (cấm đọc/ghi `run.json`, A1 kiểm byte & `mtime_ns`).
   - Tạo lại thư mục: **đã khép** (cấm `mkdir`/`makedirs`, A1 bọc kiểm).
   - Tệp tạm: **còn lỗi `finally`** — không được xoá khi `"xb"` chưa tạo được tệp (`F05 #2`).
   - Đường dẫn bị lái: **chưa đóng hẳn** khi ghi theo đường dẫn (không qua `dir_fd`), và câu `chua_do_duoc` (`L314-316`) **khai sai** rằng không ghi đè được tệp có sẵn ở nơi khác (`F05 #1`); thêm điểm mơ hồ khi `chup_workspace=True` mà `dfd_luot is None` (`F05 #3`).
2. **M1.4 — lời khai `nhip_loi` có khớp mã và E1b không?**
   - **Khớp.** Đã đối chiếu `launcher.py:3477-3980` và `wp2159-r1-frozen.md` M1.5 / M2.2 Nhánh B2: giữa `_ghi_so` `L3769` và `L3967` không có `_ghi_so` nào; pha `hoan_phat_lai` của E1b phát lại `KeyboardInterrupt` ngay sau `L3769` (trước `try:` `L3778`); nên mọi lối ra trước vòng chờ (`L3522`, `L3667`, `L3677`, `L3692`, `L3711`, `L3749`, các nhánh `Chan`) và lưới ngoài E1b Nhánh B2 **đều không có khoá `nhip_loi`**. Chỉ các lối ra đi qua `L3967` sau khi vào `try` `L3778` mới có `nhip_loi` (nên liệt kê đủ cả `ghi_workspace`, `khong_do_duoc_workspace`, `trust_tam_chua_go` — `F07 #4`).
3. **M2 — khuôn `(\r?\n)?`, `is_file`, `strptime`, đọc nhị phân 64 byte còn đường nào ép không đo được thành giá trị (`F02`), hay treo?**
   - **Không có đường nào ép không đo được thành giá trị (`F02` = 0 finding).** Tự đo 20 ca biên trên Python 3.12: `LF`, `CRLF`, không newline đều trích đúng nhóm 1; rỗng, `abc`, `2026-99-99T99:99:99Z`, `2026-02-29T00:00:00Z`, `2026-12-30T24:00:00Z`, `2026-12-30T09:00:60Z`, `0000-01-01T00:00:00Z`, `\n\n`, `\r`, `\r\r\n`, `Zx`, byte `0x80`, chuỗi 64 byte `'a'` đều ra `None`; `2024-02-29T00:00:00Z` hợp lệ.
   - **Còn 2 rủi ro (đã xếp `F05 #4`):** `Path.is_file()` ném lại `PermissionError` nếu đặt ngoài `try ... except OSError`; và khe TOCTOU giữa `is_file()` với `open("rb")` có thể treo FIFO khi con đang sống (nên dùng `O_NONBLOCK` + `fstat` như `_doc_ket_qua`).
4. **A1–A4, bảng neo, danh sách ca tập trung, 19 đột biến, ước lượng ~388/450:**
   - **Số đột biến:** A1 (`11`) + A2 (`7`) + A3 (`1`) = **`19`** — **khớp chính xác**.
   - **Ước lượng kích thước (`L246-256`):** `launcher.py`: `27 + 28 + 22 + 4 = 81`; `launcher_test.py`: `45 + 120 + 60 + 20 + 5 + 57 (=19×3) = 307`; tổng **`388 / 450`** (biên dư `62` dòng) — **khớp chính xác**.
   - **Quét AST độc lập bảng neo trên `c2bd2a8`:** quét mọi `ast.Constant` chuỗi `len >= 8` khớp đúng 1 lần trong `launcher.py` tại `dfd_luot` (`L3694-3705`), vòng chờ (`L3765-3815`), `lenh_status` (`L3982-4011`), `lenh_stop` (`L4013-4052`):
     - `dfd_luot` (`L3695-3700`): 0 neo (4 neo ở `L3703-3704` thuộc nhánh drift `dau_profile`);
     - vòng chờ (`L3765-3800`): chỉ `124_khi_chau_con_song` (`L3792`, đã có trong bảng; 4 neo `L3805-3813` thuộc `finally:` không sửa);
     - `lenh_status`: `r1252_status_khong_an_toan` (`L3991`) và `so_hong_im_lang` (`L4010`), đều có trong bảng;
     - `lenh_stop`: `stop_de_len_luot_da_xong` (`L4037-4038`) và `bao_da_giet_du_chua_giet` (`L4046-4047`), đều có trong bảng của E2.
     → **0 neo bị sót (`F11` = 0 finding).**
   - **Danh sách ca tập trung (`L280-283`):** đầy đủ, khớp các tên có thật trong `.claude/dev/launcher_test.py`.
   - **A1–A4:** đủ cấu trúc, chỉ cần bổ sung kiểm symlink cài sẵn không bị xoá (`F05 #2`) và ghi rõ lọc đích khi vá `os.replace` (`F07 #5`), cùng sửa câu cơ chế `124_khi_chau_con_song` (`F07 #3`).
5. **Phần còn lại (`hinh_dang_ke_thua`, chốt trước lease, Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `luat_dung`, `chua_do_duoc`, `ngoai_pham_vi`):**
   - `hinh_dang_ke_thua`: đếm chuẩn (`F05`, `F07`, `F04`, `F02` vào đếm 2; `F11` đếm 0; sau lượt 1, `F05`, `F04`, `F07` ở đếm 3).
   - Chốt trước lease: đã bỏ đúng vế M4 ở Chốt 1, thu hẹp đúng Chốt 2 sang nhánh ghi `mo_coi`, thêm Chốt 3 cho `dfd_luot`/`danh_tinh_luot`, thêm Chốt 4. Đúng và đủ.
   - `review_class`: `sensitive` (`.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`).
   - `ADR-0060` M3 (đúng thứ tự): bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước miễn (`owner_waived`, không ghi `not_required`). Dòng `mien_cong:` (`K6,K7`, `D2`) dùng đúng gạch dài `—`.
   - `pham_vi_e`: E4 không, E5 có (công cụ gọi agent). `luat_dung` đủ. `ngoai_pham_vi` sạch sau khi tách M4 sang E2c. `chua_do_duoc` đúng trừ `L314-316` (`F05 #1`).

## Đã kiểm mà không thấy lỗi

- SHA-256 kiểm bằng Python `hashlib` trước khi đọc: `wp2178-r2.md` (`3175a669...65bd`), `wp2175-r3.md` (`34013ecc...af695`), `wp2159-r1-frozen.md` (`4f78afa2...4c9e`), `wp2178-r1.md` (`7dd1ff3e...5e57`), `VERDICT-luot1.md` (`3976dc0d...ab79`).
- `git rev-parse HEAD` đúng `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`, `git status --short` rỗng.
- Đọc trọn `wp2178-r2.md`, `wp2178-r1.md`, `VERDICT-luot1.md`, `wp2175-r3.md`, `wp2159-r1-frozen.md`, `docs/THE_VONG_VA_REVIEW.md`, `docs/PROTOCOL_DA_PHIEN.md` (§5, §8, §8.3, §12), `ADR-0053`, `ADR-0060`, `ADR-0067`, `ADR-0068`, `ADR-0069`, `ADR-0072`, `ADR-0073`.
- Đọc mã `.claude/dev/launcher.py`: `_danh_tinh` (`L1277`), `_cung_thu_muc` (`L1286`), `_mo_thu_muc_luot` (`L1321`), `_doc_ket_qua` (`L1349`), `_ghi_tep_0600` (`L1386`), `_TrustTam`/`_voi_trust_tam` (`L2100-2145`), `_ghi_so` (`L2479`), `_doc_so` (`L2502`), `lenh_run` (`L3477-3980`), `lenh_status` (`L3982-4010`), `lenh_stop` (`L4013-4052`).
- Đọc mã `.claude/dev/launcher_test.py`: `t62` (`L1321`), `t63` (`L1392`), `t117` (`L4139`), `t116` (`L4195`), các neo đột biến (`L19098`, `L19930-19975`, `L20335`), `chay_dot_bien` (`L21705-21755`, `L21880-21910`); kiểm bằng script Python AST toàn bộ chuỗi `len >= 8` trong `launcher_test.py` neo vào 4 vùng sửa.
- Phép đo hành vi Python 3.12.10 (ngoài kho): 20 chuỗi biên của regex + `strptime` M2; `len(b'2026-12-30T09:00:00Z\n') == 21`; `os.replace` ghi đè tệp `nhip` có sẵn; `open(..., "xb")` với symlink & tệp có sẵn kèm `finally: unlink()`; mã nguồn `pathlib.Path.is_file` và `_IGNORED_ERRNOS`.
- Đối chiếu phép đếm `19` đột biến và tổng ước lượng `81 + 307 = 388/450` dòng.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows**, chỉ đọc kho, chưa có mã `T`: không chạy `launcher_test.py`, `chay_dot_bien()`, `t116`, `t117`, `ruff`, `doctrine-scan`, hay phép đo `SIGKILL` trên Linux (A4).
- Không có mạng / GitHub API: chưa đọc trực tiếp Issue #2178, Issue #2175, comment #8220703573, comment #8218254461, và chưa fetch `origin/master`.
- Mã đã land của `E1b` (`wp2159`) và `E2` (`wp2175`) chưa có trên mốc `c2bd2a89`, nên đối chiếu dựa trên đặc tả đóng băng `wp2159-r1-frozen.md` và `wp2175-r3.md`; Chốt 1–3 vẫn phải chạy lại trên nền `B` trước khi cấp lease.

KET_LUAN: changes_requested
