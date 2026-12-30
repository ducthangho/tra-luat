# VERDICT — Review đặc tả wp2175 r1 (E2, lượt 1, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2175-r1.md` (sha256: `35cf8d3314e4dd7eb90ace143781aaa14b2064eda345d3bac2fcc76768ac580d`, đã kiểm khớp trước khi đọc)
- **Đặc tả phụ thuộc:** `wp2159-r1-frozen.md` (sha256: `4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`, đã kiểm khớp)
- **Hồ sơ kế thừa đã đối chiếu:** `wp2149-r1.md` (`06b1ba8b…`), `VERDICT-wp2149-luot1.md` (`06342693…`), `VERDICT-wp2149-luot3.md` (`f6b88373…`)
- **Mốc kho (HEAD):** `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060` (M1, M3, M9), `ADR-0067`, `ADR-0068` (`INV-12`), `ADR-0069` (Q2–Q6), `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §5, §8, §8.3, §12.
- **Lượt:** 1 (review đặc tả `r1`, chưa có mã `T`)

## Tóm tắt

Đặc tả `wp2175 r1` có kiến trúc sạch, đúng hướng và xử lý tận gốc hai lớp kế thừa quan trọng từ `wp2149`:

- **F02 (`ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false`)** đóng ở tầng thiết kế nhờ hàm ba trạng thái riêng `_launcher_song(so) -> bool | None` (không gọi `_con_song_dung_khoa`/`_con_song`, đọc `/proc/<pid>/stat` đúng một lần bằng `latin-1`, chỉ `ProcessLookupError` / zombie `Z` / lệch `starttime` mới trả `False`).
- **F06 (`dinh-danh-launcher-thieu-ranh-gioi-may`)** đóng ở tầng thiết kế nhờ `launcher_may = platform.node()` và so khác rỗng cả hai vế.
- Phép chia nhịp sống sang E2b trước review hợp lệ theo `ADR-0053` và §12; `review_class: sensitive`, phân loại Windows `required` theo đúng thứ tự `ADR-0060` M3 trước miễn, hai dòng `mien_cong:` (`K6,K7`, `D2`), hai OID `ADR-0053`/`ADR-0055`, `tran_dung_som: ADR-0069`, `pham_vi_e` (`E5`, không `E4`), và số đếm đột biến `5 + 9 + 6 + 1 = 21` (tối đa `26`) đều khớp.

Tuy nhiên, **`wp2175 r1` chưa đủ điều kiện approve** (`approve` đòi 0 P0, P1, P2 mở). Còn **2 lớp P2** mở (cùng 1 lớp P3):

1. **P2 — `bo-sot-ca-va-neo-dot-bien-bi-pha` (lớp mới, 2 biểu hiện chắc chắn vỡ + 2 lưu ý neo gần):** đặc tả chưa liệt kê hai điểm chắc chắn vỡ trong `launcher_test.py`:
   - `r1757_cach_ly` (`launcher_test.py:9421, 9747-9748`) so nguyên sổ giữa hai tiến trình CLI trừ `_R1757_BIEN`, mà `_R1757_BIEN` chưa có `launcher_pid`, `launcher_khoa_danh_tinh` (và `launcher_khoa_thieu_ly_do`) → M1 làm đỏ `r1757_cach_ly`.
   - Đột biến sẵn có `de_len_quyet_dinh_cua_stop` (`launcher_test.py:19971-19973`) neo vào đúng dòng `    if so_moi.get("trang_thai") == "da_dung":` (`launcher.py:3871`) → sửa dòng này theo M4 làm đỏ `t117` và `chay_dot_bien` nếu không cập nhật đồng bộ.
2. **P2 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (F04 kế thừa, 5 biểu hiện):** sót ca `launcher_may == ""` / `platform.node() == ""`, ca `IndexError` khi `/proc/<pid>/stat` có `)` nhưng thiếu trường, hành vi và ca gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid` (theo M3.1 sẽ ném `Chan(MA_THAM_SO)` rc 2 thay vì giữ trạng thái kết thúc) cùng nhánh `song is True` khi thiếu `pid`, ca `tu_choi=True` (rc 10) khi `song is False` + đột biến `song is not None`, và chốt test/đột biến cho nhánh B3 của E1b nếu M4 phải sửa danh sách cố định.
3. **P3 — `mau-thuan-nho-cau-chu-va-bien-du-tran` (F07 kế thừa, 5 biểu hiện):** ước lượng `~360/450` hơi lạc quan (thực tế dễ chạm `~380–455`), chênh phiên bản Python `3.13.18` (Hiện trạng/A4) vs `3.12` (`nghiem_thu`), mô tả trùng hostname ở `chua_do_duoc` sót nhánh M3.1 (`Chan(MA_THAM_SO)` → `mo_coi`/125) và `status`, `luat_dung` thiếu `ADR-0069 Q5, Q6` và `ADR-0052`, và M3 dùng `so["trang_thai"]` thay vì `so.get("trang_thai")` / M2 chưa kiểm khuôn `linux:<digits>`.

> **Lưu ý `ADR-0069` Q3/Q4:** vì `F04` và `F07` vào `wp2175` ở đếm **2** (kế thừa từ `wp2149`), việc cả hai xuất hiện ở lượt `dac_ta` 1 này là **lần xuất hiện thứ 3**. Trước khi mở `r2`, phiên điều phối cần ghi mục sổ `uy_quyen_quyet_dinh.v1` mới (`loai: xet_lai_cach_lam`) neo vào lượt `dac_ta` 1 theo `ADR-0069` Q4.2 và Q6. Chưa chạm dừng cứng lần 5.

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Vị trí trong đặc tả | Trạng thái |
|---|---:|---:|---|---|
| `bo-sot-ca-va-neo-dot-bien-bi-pha` | P2 | 2 | M1 (`L129-137`), M4 (`L179-184`), A3 (`L245-247`), `nghiem_thu` (`L188-190`) | mở (lớp mới) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 5 | M2 (`L145,L150`), M3 (`L162-177`), M4 (`L183-184`), A2–A4 (`L208-256`) | mở (F04 kế thừa, đếm 2→3) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 5 | M2 (`L152`), M3 (`L160`), `nghiem_thu` (`L188`), A4 (`L255`), ước lượng (`L258-272`), `luat_dung` (`L319-321`), `chua_do_duoc` (`L328-331`) | mở (F07 kế thừa, đếm 2→3) |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` | P1 | 0 | M2 (`L139-157`), A2 (`L208-230`) | đóng ở tầng thiết kế (F02 kế thừa; kiểm lại trên mã T) |
| `dinh-danh-launcher-thieu-ranh-gioi-may` | P3 | 0 | M1 (`L135`), M2 (`L145`), `chua_do_duoc` (`L328-331`) | đóng ở tầng thiết kế (F06 kế thừa; kiểm lại trên mã T) |
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | 0 | Chốt đối chiếu E1b (`L45-58`) | không kích hoạt (chỉ mang vào nếu đối chiếu E1b thất bại, F01) |
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` | P2 | 0 | *Chia packet* (`L75-82`), `ngoai_pham_vi` (`L276`) | chuyển E2b (F05 kế thừa, đếm 2; ngoài phạm vi `wp2175`) |

Tổng trong phạm vi `wp2175 r1`: **3 lớp mở** (0 P0, 0 P1, **2 P2**, 1 P3), **12 biểu hiện**; **2 lớp kế thừa đóng ở tầng thiết kế** (`F02`, `F06`); `F01` chưa kích hoạt; `F05` chuyển E2b.

## Chi tiết từng finding

### 1. `bo-sot-ca-va-neo-dot-bien-bi-pha` — **P2** (lớp mới, 2 biểu hiện)

- **Vị trí trong đặc tả:** M1 (`wp2175-r1.md:129-137`), M4 (`wp2175-r1.md:179-184`), A3 (`wp2175-r1.md:245-247`), `nghiem_thu` (`wp2175-r1.md:188-190`).
- **Bằng chứng tự đo trên `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`:**
  1. **Ca cũ `r1757_cach_ly` chắc chắn đỏ khi M1 thêm `launcher_pid` / `launcher_khoa_danh_tinh`:**
     - `.claude/dev/launcher_test.py:9421`:
       ```python
       _R1757_BIEN = {"run_id", "short_id", "pid", "khoa_danh_tinh", "bat_dau_utc", "ket_thuc_utc", "log_bam_luc_utc", "log_bam_cho_giay", "thoi_luong_giay"}
       ```
     - `.claude/dev/launcher_test.py:9747-9748` chạy hai tiến trình CLI riêng (`nen` và `bay`) cho tuyến `codex` và `khong`, rồi so bằng nhau cả `sorted(so)` lẫn `{k: x for k, x in so.items() if k not in _R1757_BIEN}`.
     - Hai tiến trình CLI có `launcher_pid` và `launcher_khoa_danh_tinh` khác nhau. Vì hai trường này chưa có trong `_R1757_BIEN`, `r1757_cach_ly` sẽ đỏ (`codex:lech-truong-so`, `khong:lech-truong-so`). Đặc tả không nêu `r1757_cach_ly` hay việc bổ sung `_R1757_BIEN`.
  2. **Đột biến sẵn có `de_len_quyet_dinh_cua_stop` và ca `t117` chắc chắn đỏ khi M4 sửa `lenh_run:3871`:**
     - `.claude/dev/launcher_test.py:19971-19973`:
       ```python
       ("de_len_quyet_dinh_cua_stop",
        ('    if so_moi.get("trang_thai") == "da_dung":', '    if False:'),
        ["t50_stop_roi_runner_KHONG_duoc_de_len_so"]),
       ```
     - M4 đòi giữ `mo_coi` *"cùng nhánh"* với `da_dung` tại `launcher.py:3871` (và nhớ gán `ban_ghi["trang_thai"] = so_moi["trang_thai"]` thay vì cứng `"da_dung"`). Đổi dòng 3871 sang `in ("da_dung", "mo_coi")` làm `nguon.count(c)` của `de_len_quyet_dinh_cua_stop` tụt về `0 != 1`, làm đỏ cả `t117_moi_mau_dot_bien_phai_khop_DUNG_MOT_cho` (`launcher_test.py:4139-4193`) lẫn `chay_dot_bien()`.
  - *Lưu ý thêm hai neo sẵn có dễ chạm nhầm (chưa vỡ nếu thi công khéo, nên ghi nhắc trong đặc tả):*
    - `luu_argv_nguyen_van` (`launcher_test.py:20010`) neo nguyên dòng `'"ten": a.name, "lenh": _tom_tat_lenh(a.lenh), "trang_thai": "dang_chay",'` (`launcher.py:3569`) — M1 nên chèn ba trường ở dòng khác hoặc bằng `ban_ghi.update(...)`.
    - `stop_de_len_luot_da_xong` (`launcher_test.py:20336`) neo hai dòng liền kề `'    ket = _giet_cay(int(pid), khoa)\n    if so.get("trang_thai") in TRANG_THAI_KET_THUC:'` (`launcher.py:4037-4038`) — không chèn dòng vào giữa hai dòng ấy.
- **Đề xuất sửa:** Ghi rõ trong M1/M4 và A3 việc cập nhật `_R1757_BIEN` (chỉ thêm `launcher_pid`, `launcher_khoa_danh_tinh`, không nới bất kỳ khẳng định cách ly trust nào khác của `r1757_cach_ly`; thêm `r1757_cach_ly` vào danh sách chạy tập trung) và cập nhật neo đột biến `de_len_quyet_dinh_cua_stop` đồng bộ với dòng 3871 mới (giữ xanh `t117`). Ghi chú thêm hai neo `luu_argv_nguyen_van` và `stop_de_len_luot_da_xong`.

### 2. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` — **P2** (F04 kế thừa, đếm 2→3, 5 biểu hiện)

- **Vị trí trong đặc tả:** M2 (`wp2175-r1.md:145,150`), M3 (`wp2175-r1.md:162-177`), M4 (`wp2175-r1.md:183-184`), A2–A4 (`wp2175-r1.md:208-256`).
- **Bằng chứng đối chiếu đặc tả và mã:**
  1. **M2 vế 3 (`launcher_may` rỗng `""` / `platform.node()` trả `""`):** M2 đòi trả `None` nếu `launcher_may` không phải `str` khác rỗng, khác `platform.node()`, hoặc `platform.node()` rỗng. Bảng A2 (`wp2175-r1.md:208-221`) chỉ có `khác máy` và `sổ cũ` (thiếu mọi trường); không có dòng `launcher_may: ""` hoặc vá `platform.node()` trả `""` (cũng không có `launcher_may: 123`). Nếu mã chỉ viết `if so.get("launcher_may") != platform.node(): return None`, trường hợp `"" == ""` lọt qua mọi ca và đột biến A2.
  2. **M2 vế 5 gạch 3 (`IndexError` khi `/proc/<pid>/stat` có `)` nhưng thiếu trường):** dòng `nội dung hỏng` của A2 chỉ thử *"chuỗi không có `)`"* (phủ `ValueError`), chưa thử chuỗi có `)` nhưng cụt trường (ví dụ `"123 (sh) R"`, phủ `IndexError`).
  3. **M3.1 khi gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid`, và khi `song is True` mà thiếu `pid`:**
     - Tracing M3 nguyên văn: lượt 1 tạo `trang_thai: "mo_coi"`, `pid: null`, trả `125`. Lần gọi `stop` thứ hai thấy `trang_thai == "mo_coi"` (khác `"dang_chay"`) nên `song = None`, rồi rơi vào M3.1 (`not pid` và `song` khác `False`) → ném `Chan(MA_THAM_SO, "so khong co pid")` (rc `2`), khác với hành vi *"gọi `stop` lần hai không đổi nhãn, rc 0"* ở lượt có `pid`. Đặc tả chưa nêu đây là hành vi mong muốn hay cần xử lý riêng, và A3 chỉ kiểm gọi lần hai trên lượt có `pid`.
     - Ngoài ra A3 chỉ kiểm thiếu `pid` khi `song is None`, chưa kiểm khi `song is True`.
  4. **M3.3 / M3.4 (`tu_choi=True`, rc 10 khi `song is False`, và đột biến `song is not True`):** A3 kiểm `giet_tron_ven` `True` (rc 0) và `False` (rc 125), chưa kiểm ca `song is False` mà `_giet_cay` trả `tu_choi=True` (rc 10, đúng M3.4). Trong 6 đột biến A3 chỉ có *"ghi `mo_coi` khi `launcher_song` là `None`"*, chưa có đột biến tương ứng cho `True` (dạng lỗi `if song is not None:` thay vì `if song is False:` vẫn bị ca `True` giết, nhưng nên ghi rõ đột biến `song is not None` hoặc thêm một đột biến).
  5. **M4 đối với nhánh B3 của E1b (`wp2175-r1.md:183-184`):** M4 nói *"nếu chốt đối chiếu E1b cho thấy nhánh B3 so với danh sách cố định thì thêm `mo_coi` vào danh sách ấy"*, nhưng A4 không đòi thêm ca kiểm và đột biến cho nhánh B3 khi nhánh điều kiện đó xảy ra.
- **Lưu ý thực thi kèm cho người thi công (không tăng số biểu hiện):**
  - A2 ca zombie: **không gọi `p.poll()`/`p.wait()`** trước khi gọi `_launcher_song`, vì `Popen.poll()` thu hồi zombie; nên chờ `/proc/<pid>/stat` mang trạng thái `Z`.
  - A3 dựng con `sleep 120` giả: bắt buộc dùng `start_new_session=True` để qua chốt trưởng nhóm `pgid == pid` trong `_giet_cay` (`launcher.py:1633-1639`).
  - A1 chặn `_phong`: khi gọi `lenh_run` trong tiến trình (vá `m._phong` và `m._khoa_danh_tinh`), không truyền `--prompt-file` để tránh lần `_ghi_so` thứ hai tại `:3625` trước `_phong`.
  - `nghiem_thu` nên nhắc thêm: không dùng `assert` trần (`r1122_khong_assert_tran_trong_ca`, dùng `bang(...)`), hàm helper phải bắt đầu bằng `_` (để không vi phạm `t116`), và ca/đột biến POSIX-only mang `if LA_WINDOWS: return ...` / `("posix", ...)`.

### 3. `mau-thuan-nho-cau-chu-va-bien-du-tran` — **P3** (F07 kế thừa, đếm 2→3, 5 biểu hiện)

- **Vị trí trong đặc tả:** M2 (`wp2175-r1.md:152`), M3 (`wp2175-r1.md:160`), `nghiem_thu` (`wp2175-r1.md:188`), A4 (`wp2175-r1.md:255`), bảng ước lượng (`wp2175-r1.md:258-272`), `luat_dung` (`wp2175-r1.md:319-321`), `chua_do_duoc` (`wp2175-r1.md:328-331`).
- **Bằng chứng:**
  1. **Biên dư kích thước `~360/450` hơi hẹp hơn dự tính:** phép cộng bảng khớp (`73 + 285 = 358`), nhưng sau khi thêm sửa `_R1757_BIEN`, sửa neo `de_len_quyet_dinh_cua_stop`, tới 26 đột biến (mỗi mục kèm nhãn `("posix", ...)` thường 3–4 dòng trong `DOT_BIEN`), cùng đủ các dòng A2/A3 mới nêu ở Finding 2, tổng thực tế dễ rơi vào khoảng **~380–455 dòng** (sát trần 450 của `ADR-0053`; vẫn có đường chia sẵn M3.1 sang E2b).
  2. **Lệch phiên bản Python giữa *Hiện trạng*/A4 và `nghiem_thu`:** *Hiện trạng* (`wp2175-r1.md:85`) đo trên Python `3.13.18`; A4 (`wp2175-r1.md:255`) đòi lặp *"cùng lệnh, cùng máy"*; `nghiem_thu` (`wp2175-r1.md:188`) đòi Python `3.12`. Cần nói rõ phép đo thật của A4 dùng Python nào và ghi chú chênh phiên bản nếu khác `3.13.18`.
  3. **Câu chữ `chua_do_duoc` về trùng hostname (`wp2175-r1.md:328-331`):** câu *"Rủi ro này chỉ làm `stop` ghi `da_dung` thay cho `mo_coi` hoặc ngược lại trên sổ chép từ máy khác"* bỏ sót (i) nhánh M3.1 khi sổ chép thiếu `pid` con (`stop` có thể chuyển `Chan(MA_THAM_SO)` rc 2 thành `mo_coi` rc 125) và (ii) `status` có thể báo `true`/`false` thay vì `null`.
  4. **`luat_dung` (`wp2175-r1.md:319-321`)** liệt kê `ADR-0069 Q2–Q4`, sót `Q5` (`verdict_lop.v1`) và `Q6` (neo sổ `xet_lai_cach_lam`); câu ngay sau lại dẫn `ADR-0052` nhưng `luat_dung` chưa liệt kê `ADR-0052`.
  5. **Chi tiết nhỏ M3 và M2:** M3 (`wp2175-r1.md:160`) viết `so["trang_thai"] == "dang_chay"`, còn `lenh_stop:4038` sẵn có dùng `so.get("trang_thai")` (an toàn hơn khi sổ thiếu khoá). M2 bước 5 chưa kiểm định dạng `launcher_khoa_danh_tinh` bắt đầu bằng `linux:` (`^linux:[0-9]+$`) trước khi so `f"linux:{starttime}" != launcher_khoa_danh_tinh` — cùng quy ước với `_launcher_da_chet:1995`, nên chỉ là P3 (nếu một sổ lỗi mang khoá `win:...` trên máy Linux trùng hostname thì trả `False` thay vì `None`).

## Trả lời 6 câu hỏi bắt buộc

1. **M2 `_launcher_song` — còn đường nào ép KHÔNG ĐO ĐƯỢC thành `True`/`False` (F02) hay đánh dấu nhầm launcher sống là chết?**
   - **Không** còn đường ép KHÔNG ĐO ĐƯỢC thành `True`/`False` hay đánh dấu nhầm launcher còn sống là chết trong thiết kế M2. Thứ tự 5 vế chặt: (1) `type(x) is int and 0 < x < 2**31` (loại `bool`, `<= 0`, `>= 2**31`, chuỗi, thiếu); (2) `launcher_khoa_danh_tinh` là `str` khác rỗng; (3) `launcher_may` là `str` khác rỗng, khớp `platform.node()`, và `platform.node()` khác rỗng; (4) `platform.system() != "Linux"` → `None`; (5) đọc `/proc/<pid>/stat` **một lần** bằng `latin-1` (song ánh byte↔ký tự, không `UnicodeDecodeError`), `FileNotFoundError`/`ProcessLookupError` hỏi tiếp `os.kill(pid, 0)` một lần (chỉ `ProcessLookupError` → `False`, còn lại → `None`), `OSError` khác (gồm `PermissionError`, `NotADirectoryError`) → `None`, lỗi cắt `ValueError`/`IndexError` → `None`, trạng thái `Z` → `False`, lệch `starttime` → `False`, còn lại `True`. Điểm nhỏ duy nhất là chưa kiểm khuôn `^linux:[0-9]+$` trước khi so (đã ghi P3 ở F07 mục 5).
2. **M1 + vế so máy có đóng lớp F06 không; giới hạn trùng hostname ở `chua_do_duoc` có đúng và đủ?**
   - **Có**, đóng lớp F06 (`launcher_may = platform.node()`, fail-closed khi `launcher_may` hoặc `platform.node()` rỗng hoặc lệch nhau; chặt hơn `_launcher_da_chet` hiện có ở `launcher.py:1990`). Giới hạn trùng hostname ở `chua_do_duoc` cơ bản đúng (cảnh báo vẫn không làm `_giet_cay` giết nhầm vì `_giet_cay` kiểm khoá con), chỉ thiếu nhắc nhánh M3.1 (`Chan(MA_THAM_SO)` → `mo_coi`/125 khi sổ chép thiếu `pid` con) và `status` (đã ghi P3 ở F07 mục 3).
3. **M3 `stop` — nhánh thiếu `pid` (125), nhánh thiếu khoá con (`t32`), `mo_coi` vào `TRANG_THAI_KET_THUC`, gọi `stop` lần hai; có ca cũ nào khác bị phá mà đặc tả chưa liệt kê?**
   - Nhánh thiếu khoá con giữ đúng doctrine `t32` (rc 10, không đổi nhãn); `mo_coi` vào `TRANG_THAI_KET_THUC` đúng thiết kế; gọi `stop` lần hai trên lượt **có `pid`** giữ nguyên nhãn và rc 0. Mọi ca cũ liệt kê ở A3 (`t31`, `t32`, `t33`, `t50`, `t69`, `r1252_stop_giu_trang_thai_ket_thuc`, `r387_m1_stop_trong_luc_cho_khong_bi_de`, `r1252_status_va_chu_ky_byte_la`, các ca `r2118_*` qua `_r2118_run`) đều **không** bị phá về hành vi.
   - **Có điểm chưa khép:** gọi `stop` lần hai lên lượt `mo_coi` **thiếu `pid`** (tạo bởi M3.1) sẽ ném `Chan(MA_THAM_SO)` rc 2 theo đúng thứ tự M3.1 (Finding 2 mục 3).
   - **Có 2 ca/đột biến cũ bị phá chưa được đặc tả liệt kê:** `r1757_cach_ly` (do M1 thêm trường biến thiên chưa vào `_R1757_BIEN`) và `de_len_quyet_dinh_cua_stop` / `t117` (do M4 sửa `launcher.py:3871`) — Finding 1.
4. **M4 và chốt đối chiếu E1b: quan hệ với nhánh B1–B3 của `_voi_tin_hieu` trong `wp2159-r1-frozen.md` có đúng không; chốt trước khi cấp lease có đủ và kiểm được không?**
   - **Đúng.** Trong `wp2159-r1-frozen.md` (`M2.2`), nhánh A không ghi sổ khi chưa hoàn tất `_ghi_so` đầu tiên; nhánh B1 (`so is None`) không ghi đè/tạo lại `run.json`; nhánh B2 đọc `so` từ đĩa (tự giữ ba trường M1 đã ghi từ `:3591`) và chỉ chốt `bi_ngat` khi `so.get("trang_thai") == "dang_chay"`; nhánh B3 không ghi đè mọi `trang_thai != "dang_chay"` (nên tự giữ `mo_coi`, kể cả khi B3 kiểm `in TRANG_THAI_KET_THUC`). Chốt `tam.chot()` cũng dùng `{**so, **self.so}` nên giữ nguyên M1 và `mo_coi`.
   - Chốt trước khi cấp lease (3 điểm ở `wp2175-r1.md:45-58`) **rõ ràng và kiểm được** khi E1b đã land. Chỉ lưu ý: nếu điểm 2 phát hiện B3 dùng danh sách cố định và M4 phải thêm `mo_coi` vào đó, A4 nên thêm ca/đột biến cho B3 (Finding 2 mục 5).
5. **A1–A4: đủ ca/đột biến chưa (F04); làm được với giàn hiện có không; số đột biến 21 + tối đa 5 có khớp?**
   - **Khả thi với giàn hiện có:** tất cả ca A1–A4 đều dựng được bằng `_tai_launcher_thu()`, `patch.object`, `subprocess.Popen(..., start_new_session=True)`, `chay("status"/"stop")`, `chay_dot_bien()` + `patch.dict` theo khuôn `r1079` (`launcher_test.py:12100-12126`). Lưu ý các bẫy thực thi đã nêu ở cuối Finding 2 (không gọi `p.poll()` trước khi đo zombie; `start_new_session=True` cho con giả ở A3; bỏ `--prompt-file` khi chặn `_phong` ở A1).
   - **Số đột biến khớp chính xác:** A1 = `5`, A2 = `9`, A3 = `6`, A4 = `1` → tổng **`21`**, cộng tối đa `5` (canh riêng các vế dừng 1–4 và zombie, thực tế một số đã có trong 9 mục của A2) → tối đa **`26`**.
   - **Chưa đủ 100% chốt (F04):** còn 5 điểm ở Finding 2.
6. **Phép chia `ADR-0053`, ước lượng `~360/450`, `hinh_dang_ke_thua` (`ADR-0069` Q3), Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `luat_dung`, `chua_do_duoc`:**
   - Phép chia nhịp sống sang E2b (mang F05 và `nhip_loi` ở đếm 2): **đúng và hữu ích độc lập** (`ADR-0053`, §12).
   - `hinh_dang_ke_thua` theo `ADR-0069` Q3: **đúng** (mỗi lớp xuất hiện ≥ 2 lần ở `wp2149` vào đếm 2).
   - `review_class`: **`sensitive`** — đúng (`_tinh_lop_tu_write_set` xác nhận).
   - `ADR-0060` M3 theo đúng thứ tự: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước bước miễn tài liệu — đúng.
   - Hai dòng `mien_cong:` (`K6,K7`, `D2`): **khớp đúng `_MIEN_RE`** (`packet_loop.py:3677`), dùng dấu `\u2014`, giữ kiểm tay `landed: true`, 4 mốc `moc_10_2_2` và `nghiem_thu` theo `ADR-0073`.
   - `pham_vi_e`: không E4, có E5 — đúng (`ADR-0067`).
   - Ước lượng `~360/450`, `luat_dung` (`ADR-0069 Q5/Q6`, `ADR-0052`), `chua_do_duoc` (nhánh M3.1 và `status` khi trùng hostname): các điểm lệch nhỏ đã ghi ở Finding 3 (F07).

## Đã kiểm mà không thấy lỗi

- Băm SHA-256 của `wp2175-r1.md`, `wp2159-r1-frozen.md`, `wp2149-r1.md`, `VERDICT-wp2149-luot1.md`, `VERDICT-wp2149-luot3.md` đều kiểm trước khi đọc; `wp2175-r1.md` và `wp2159-r1-frozen.md` khớp đúng băm giao.
- `git rev-parse HEAD` đúng `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`; `git status --short` sạch.
- Cả 8 số dòng tham chiếu trong `launcher.py` (`:108`, `:378`, `:803`, `:855`, `:1988`, `:3871`, `:3982`, `:4013`) đều khớp chính xác hàm/nhánh tương ứng.
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả đúng `sensitive`.
- Hai OID `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` đều thoả `git cat-file` (`at=0`, `parent=128`) và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` khớp mẫu Q1.
- Cả hai dòng `mien_cong:` dùng đúng `\u2014` (`—`) và khớp `_MIEN_RE` tại `.claude/dev/packet_loop.py:3677` (`K6,K7` ⊆ `MIEN_MA_K`, `D2` ⊆ `MIEN_MA_D`).
- `_ghi_ly_do_con` (`launcher.py:3456-3460`) chỉ chạm khi `so.get("trang_thai") == "xong"` nên không ghi đè `mo_coi`.
- Các dòng 3881, 3885, 3893, 3924, 3964 trong `lenh_run` đều kiểm `== "xong"` nên không ghi đè `mo_coi`.
- `ky_ban_ghi_luot` (`launcher.py:108-119`) ký mọi khoá trừ `chu_ky`, nên thêm trường M1 không phá HMAC.
- Các ca cũ nêu ở A3 (`t31`, `t32`, `t33`, `t50`, `t69`, `r1252_stop_giu_trang_thai_ket_thuc`, `r387_m1_stop_trong_luc_cho_khong_bi_de`, `r1252_status_va_chu_ky_byte_la`, `r2118_*` qua `_r2118_run`) đều giữ nguyên hành vi khi áp M1–M4.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows**, nên không tự đo lại bảng `SIGKILL` trên Linux (`launcher.py run ... -- sleep 120`, `status`, `stop`).
- Không chạy `launcher_test.py`, `chay_dot_bien()` hay `packet_loop.py` (review đặc tả chỉ đọc, chưa có mã `T`).
- Không có mạng / GitHub API: chưa đọc trực tiếp Issue #2175, Issue #2159, comment #1967, và chưa xác minh ref/trạng thái lease `wp2159-r1-g2-google_antigravity` trên remote (không thấy ref `agent/wp2159*` hay tệp `wp2159` trong `ops/` tại HEAD cục bộ `c2bd2a89`).
- Chưa fetch `origin/master` (chỉ kiểm `--first-parent HEAD`).
- Mã đã land của E1b chưa có lúc review nên quan hệ M4 ↔ B1–B3 được đối chiếu với đặc tả đóng băng `wp2159-r1-frozen.md`, chưa đối chiếu với mã thật của E1b.

KET_LUAN: changes_requested
