Reviewed commit: 6741589c0d9b28518819867409890105a2a7c2e6

- **Đối tượng rà soát:** `T = 6741589c0d9b28518819867409890105a2a7c2e6` (`tree = 10381dac0aaff303b0d03aaa654c63b008b6ce89`, cha `ef610814824aa5e574755b7fe6b3eeb2964da6fb`), trên nền `B = deda408bd3a2056063ca2eacb62d7a9d11852971`.
- **Phạm vi & chế độ đánh giá:** Đánh giá tĩnh độc lập (chỉ đọc từ gói đầu vào; không chạy lệnh, không chạy test/đột biến, không kết luận M3).
- **Write set & trần kích thước (`ADR-0053`, `ADR-0069`):**
  - Diff `B..T` chạm đúng 2 tệp: `.claude/dev/launcher.py` (+90/−9) và `.claude/dev/launcher_test.py` (+260/−9), tổng +350/−18 dòng — nằm trong `effective_write_set` của `lease.yaml` và dưới trần `sensitive` của `ADR-0053`.
  - Lượt `ma/2` (vòng 2/5 theo `ADR-0069` Q2; chưa lớp nào đạt ngưỡng xuất hiện ở 3 lượt review khác nhau vì `ma/1` có `ket_luan: approve`, 0 finding).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`ma/1` · `ef610814824aa5e574755b7fe6b3eeb2964da6fb` · comment `#1803#issuecomment-7881810955`)

- `ma/1` kết luận `approve` với **0 finding** (`U = ∅`), do đó không có finding lượt trước để gán 4 nhãn `ĐÃ VÁ THẬT` / `VÁ HỜ` / `VÁ SINH LỖI MỚI` / `CHƯA VÁ`, và tỷ lệ hội tụ `|F|/|U| = N/A` (`PROTOCOL_DA_PHIEN` §12).
- Tuy nhiên, thực đo Windows `g2.json` trên `ef610814` cho thấy bản `ma/1` thất bại 40/40 `t62` (20/20 `H-t62`, 20/20 `F-t62`) và làm đỏ thêm 5 ca quá hạn trên Windows (`t27`, `t62`, `r925`, `r484`, `r1803_windows_khong_tra_124_khi_con_hau_due`) với rc `125` dù cây đã chết, đồng thời `r1803_bo_gan_job-H` trả `rc=0` và `snapshot-F` trả `rc=0`.
- Đối chiếu độc lập **đủ 5 lớp cũ của `ma/1`** và **phát hiện mới** trên toàn diff `B..T` (và phần delta `ef610814..T`):

1. **`tien-trinh-windows-thoat-treo-ngoai-job` (cũ — ĐÃ ĐÓNG):**
   - `lenh_run` (`.claude/dev/launcher.py:3039`, `:3085-3090`) sinh con với cờ `_co_sinh_con_windows()` (`CREATE_NEW_PROCESS_GROUP | 0x00000004`, tức `CREATE_SUSPENDED`, `:1021-1028`), gọi `_nhot_job_roi_tiep_tuc(p)` (`:1040-1060`) để gán Job Object (`:1047`) trước khi gọi `_tiep_tuc_tien_trinh(p)` (`NtResumeProcess(ctypes.c_void_p(int(p._handle))) == 0`, `:1031-1037`). Nếu resume thất bại thì `p.kill()`, đóng `job`, ném `OSError` để `lenh_run` (`:3096-3108`) ghi `trang_thai="hong"`, đóng descriptor và ném `Chan(MA_THAM_SO)`.
   - Không có biểu hiện mở thuộc lớp con thoát treo ngoài job (các lỗi `ctypes`/`CloseHandle` và dọn tài nguyên khi `bo_loc`/`sandbox` lỗi được tách đúng gốc sang lớp `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia`, F-04).

2. **`chot-thoi-gian-dua-voi-khoi-dong` (cũ — ĐÃ ĐÓNG):**
   - `r1252_trang_thai_khac_khong_bi_de` (`.claude/dev/launcher_test.py:15580-15617`) giữ nguyên từ `ma/1`: nạp `m = _tai_launcher_thu()`, bọc `m._phong` để lần `p.wait` đầu đợi tối đa 25 s tới khi `.tl_state/x` tồn tại rồi mới chuyển sang `wait_goc(timeout=timeout)` với `--deadline-utc mai_sau(8)` (< 30 s con ngủ). Chốt `da_cho[-1:] == [True]`, `trang_thai == "qua_han"`, `rc in (124, 125)` và `snapshot_ket_qua in ("ghi_workspace", "khong_do_duoc")` đúng yêu cầu đặc tả r3 mục 4.
   - Ghi nhận riêng ở phần chưa đo: `g2.json` có `snapshot-F: rc=0` trên `ef610814` (không có script đột biến `snapshot-F` trong gói nên không đủ cơ sở kết luận lỗi của `r1252`, nhưng Dispatcher cần xác minh lại mỏ neo đột biến `snapshot_ket_qua` trên `T`).

3. **`fixture-link-python-thieu-cfg-venv-windows` (cũ — ĐÃ ĐÓNG):**
   - `_cfg_venv_windows` và `_bin_python_gia` (`.claude/dev/launcher_test.py:133-175`) giữ nguyên từ `ma/1`: nhánh POSIX (`not windows`, `:165-167`) không đổi; nhánh Windows (`:168-174`) chỉ chép `pyvenv.cfg` khi tìm thấy ở `goc.parent` hoặc `goc.parent.parent` (venv), giữ nguyên khi là Python hệ thống, và chặn xung đột `pyvenv.cfg` khác gốc (`:172-173`).
   - `r927_lenh_run_ghi_effort_va_sandbox_vao_run_json` (`.claude/dev/launcher_test.py:15171-15191`) kiểm đủ `r.returncode == 0`, `effort_phuc_vu == ["xhigh"]`, `effort_phuc_vu_trang_thai == "DO_DUOC"`, `sandbox_lech` và `sandbox_trang_thai == "KHONG_DO_DUOC"` trước khi chạm nhánh `return` skip ngoài Linux.

4. **`dot-bien-tin-dung-gia` (cũ — ĐÃ ĐÓNG):**
   - Kiểm tĩnh đủ 5 đột biến trong diff (`DOT_BIEN` `.claude/dev/launcher_test.py:17363-17370`: `r1803_bo_kiem_tra_handle`, `r1803_bo_gan_job`, `r1803_tra_124_khi_con_hau_due`, `r1803_bo_treo`; `DOT_BIEN_HARNESS` `:19904-19905`: `r1803_go_cfg_venv_windows`): mọi cặp neo đều tồn tại duy nhất ở đúng vị trí đích trong `.claude/dev/launcher.py` / `.claude/dev/launcher_test.py` và làm ca đích đỏ bằng `TinHieuChotCa`.
   - Trong `t62` (`.claude/dev/launcher_test.py:1362`, `:1373-1374`), thay `_con_song_that(chau)` bằng `_r1803_song_windows(chau)` và thêm chốt `so.get("job_windows") is True` sau nhánh kiểm `chau_song` / `r.returncode`, đóng đường xanh giả của đột biến `r1803_bo_gan_job` khi nhánh dự phòng trả 125.
   - Lưu ý khoảng hở kiểm tra `CloseHandle("J")` không được assert trong `r1803_windows_khong_tra_124_khi_con_hau_due:15308-15320` được ghi ở `F-05`.

5. **`phong-thu-giet-windows-sot-hau-due` (cũ — MỞ LẠI · 2 biểu hiện: `F-01` P1, `F-02` P2):**
   - Delta `ef610814..T` thêm `_da_thoat_windows(pid)` vào `_con_song` (`.claude/dev/launcher.py:812-837`, `:860`) để giải quyết lỗi 40/40 trả 125 ở nhánh job (`:1435-1444`) khi `Popen._handle` còn giữ PID đã thoát.
   - Tuy nhiên, chính việc làm `_con_song(pid, khoa)` trả `False` cho `p.pid` đã chết đã **kích hoạt đường rơi `:1463 -> :1471`** trong `_giet_windows` (trước `T` đường này không chạm tới được trong `lenh_run` vì `p._handle` làm `_con_song` luôn `True`), tạo lại đúng lỗi trả **124 khi còn hậu duệ mồ côi hoặc khi Job Object vẫn báo còn tiến trình** (`F-01`, P1). Quét cả lớp trên `.claude/dev/launcher.py` cũng phát hiện thêm `_chup_cay(pid)` + `_giet_cay` (`:711-717`, `:1502-1526`) trả `KetGiet(True, True)` rỗng khi `pid` đã thoát dù còn con sống hoặc còn `job` (`F-02`, P2).

6. **Hai lớp mới phát hiện trên `T`:**
   - **`chot-handle-windows-toctou-va-loi-mo-handle`** (`F-03`, P2): tách 2–3 lần `OpenProcess` giữa `_khoa_danh_tinh` và `_da_thoat_windows` + gộp `ERROR_INVALID_PARAMETER` với `ERROR_ACCESS_DENIED`.
   - **`ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia`** (`F-04` P2, `F-05` P3): gọi `ctypes.windll.kernel32` không khai `argtypes`/`restype` 64-bit trên các API handle Windows (kể cả trong đường chạy trước `_khoa_danh_tinh`), bỏ qua mã trả về `TerminateJobObject`, thiếu dọn `job`/`p` khi lỗi sau resume, và ca test gọi `kernel32.CloseHandle("J")` thật trên Windows.

---

## Bảng lớp finding (`ADR-0060` M2, `ADR-0068` INV-12, `PROTOCOL_DA_PHIEN` §8.3)

| class_slug | finding IDs / biểu hiện | số biểu hiện | mức cao nhất còn mở | tình trạng | phạm vi đã quét & cách đóng cả lớp |
|---|---|:---:|:---:|---|---|
| `tien-trinh-windows-thoat-treo-ngoai-job` | — | 0 | — | ĐÃ ĐÓNG | Đã quét `lenh_run`, `_co_sinh_con_windows`, `_tiep_tuc_tien_trinh`, `_nhot_job_roi_tiep_tuc` (`.claude/dev/launcher.py:1021-1060`, `:3039`, `:3085-3108`). |
| `chot-thoi-gian-dua-voi-khoi-dong` | — | 0 | — | ĐÃ ĐÓNG | Đã quét `r1252_trang_thai_khac_khong_bi_de` (`.claude/dev/launcher_test.py:15580-15617`). |
| `fixture-link-python-thieu-cfg-venv-windows` | — | 0 | — | ĐÃ ĐÓNG | Đã quét `_cfg_venv_windows`, `_bin_python_gia`, `r927`, `r1803_bin_python_gia_chep_cfg_cua_venv_tren_windows` (`.claude/dev/launcher_test.py:133-175`, `:15171-15223`). |
| `dot-bien-tin-dung-gia` | — | 0 | — | ĐÃ ĐÓNG | Đã quét 5 đột biến trong `DOT_BIEN` và `DOT_BIEN_HARNESS` cùng các chốt `t62`, `r1803_*` (`.claude/dev/launcher_test.py:1351-1380`, `:15250-15380`, `:17362-17370`, `:19901-19905`). |
| `phong-thu-giet-windows-sot-hau-due` | `F-01`, `F-02` | 2 | **P1** | **MỞ** | Đã quét toàn bộ `_chup_cay`, `_giet_windows`, `_giet_cay` (`.claude/dev/launcher.py:702-734`, `:1408-1535`). Đóng cả lớp: cấm `_giet_windows` trả `tron_ven=True` (124) khi không có Job Object đã chứng minh rỗng (`job is not None` và `_pid_trong_job(job) == []`); không bỏ qua `job` / con sống trong `_giet_cay` + `_chup_cay` khi `pid` đã thoát; thêm ca test và đột biến tương ứng. |
| `chot-handle-windows-toctou-va-loi-mo-handle` | `F-03` | 1 | **P2** | **MỞ** | Đã quét `_khoa_danh_tinh`, `_con_song_dung_khoa`, `_da_thoat_windows`, `_con_song` (`.claude/dev/launcher.py:508-545`, `:788-794`, `:812-860`). Đóng cả lớp: gộp thành một lần `OpenProcess(0x00101000, ...)` trên cùng handle với `use_last_error=True`, tách `ERROR_ACCESS_DENIED` (5) với `ERROR_INVALID_PARAMETER` (87), và cho `_con_song_dung_khoa` uỷ quyền về `_con_song`. |
| `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia` | `F-04`, `F-05` | 2 | **P2** | **MỞ** | Đã quét toàn bộ lời gọi `ctypes` Windows trong `.claude/dev/launcher.py` (`:513-542`, `:742-783`, `:819-836`, `:968-1017`, `:1036-1058`, `:1066-1090`, `:1428-1486`, `:3085-3108`) và `.claude/dev/launcher_test.py` (`:15226-15347`). Đóng cả lớp: tách helper `WinDLL("kernel32")` khai đủ `argtypes`/`restype` dùng `wintypes.HANDLE`, kiểm mã trả về `TerminateJobObject`, dọn `job`/`p` khi lỗi sau resume, và mock `CloseHandle` + xác nhận gọi đóng trong test. |

- **Tổng hợp số lớp:** **7 lớp** (4 lớp ĐÃ ĐÓNG, **3 lớp MỞ**).
- **Tổng hợp số biểu hiện (finding mở):** **5 finding** (**0 P0**, **1 P1**, **3 P2**, **1 P3**).

---

## Chi tiết từng finding

### `F-01` · `phong-thu-giet-windows-sot-hau-due` · **P1**
- **Vị trí:** `.claude/dev/launcher.py:1423-1473` (trọng tâm `:1429`, `:1445-1448`, `:1463-1471`), liên đới `:1047-1060`.
- **Mô tả:** Khi thêm `_da_thoat_windows(pid)` vào `_con_song` (`:860`), nhánh dự phòng `taskkill` tại `:1463` (`if ma_tk == 0 and not _con_song(pid, khoa):`) lần đầu trở nên **chạm tới được** trong `lenh_run` sau khi `p` chết (trước `T`, `p._handle` làm `_con_song` luôn `True` nên nhánh này bị chặn ngầm). Tuy nhiên nhánh `:1463-1471` chỉ kiểm `anh` (`_chup_cay(pid)`), vốn **bỏ sót mọi hậu duệ mồ côi** (chính docstring `:950-955` và chú thích `:1459-1462` xác nhận điều này), rồi trả `KetGiet(True, True, ...)` ⇒ mã **124** (`giet_tron_ven: true`) trong hai tình huống sau:
  1. **Job Object còn tiến trình hoặc lỗi rồi rơi xuống `taskkill`:** Nếu `job is not None` nhưng `TerminateJobObject(job, 1)` thất bại (trả `0` không được kiểm ở `:1429`, hoặc ngoại lệ ở `:1430`) hoặc `_pid_trong_job(job)` trả danh sách khác rỗng (`:1445-1446`, ví dụ cháu mồ côi trong job chưa thoát sau 0,3 s) hoặc `None` (`:1447-1448`), hàm chỉ nối thông báo vào `buoc` rồi rơi thẳng xuống `taskkill` (`:1449`). Nếu `taskkill /PID pid /T /F` giết được `me` (`ma_tk == 0`), `_con_song(me, khoa)` nay là `False`, `anh` không chứa cháu mồ côi ⇒ `:1471` trả `KetGiet(True, True, "job con 1 tien trinh; taskkill rc=0; ca cay da tat")` ⇒ **trả 124 dù Job Object vừa xác nhận vẫn còn tiến trình sống hoặc không đọc được**.
  2. **Đường dự phòng `job is None` trong `lenh_run`:** Nếu `_job_windows(p.pid)` trả `None`, `_nhot_job_roi_tiep_tuc` (`:1047-1060`) vẫn cho `p` chạy (`job_windows: false`). Khi quá hạn, `_giet_windows(..., job=None)` chạy `taskkill /PID me /T /F` → giết `me` (`ma_tk == 0`), bỏ sót cháu mồ côi `chau` (cũng không nằm trong `anh`), `_con_song(me, khoa)` nay là `False` ⇒ `:1471` trả `KetGiet(True, True, ...)` ⇒ **trả 124 trong khi cháu mồ côi còn sống**. Chú thích mới tại `.claude/dev/launcher_test.py:1371` (*"Đường dự phòng có thể trả 125 đúng dù thiếu job"*) dựa trên giả định cũ trước khi `_da_thoat_windows` mở khoá dòng `:1463`.
- **Phản chứng (tĩnh, có thể dựng trực tiếp thành ca test):**
  - Trường hợp (1): Gọi `m._giet_windows(me.pid, khoa_me, {me.pid: khoa_me}, job=fake_job)` với `TerminateJobObject` trả `0` (hoặc `_pid_trong_job` trả `[chau.pid]`), `taskkill` trả `rc=0` và `me` đã thoát ⇒ `_giet_windows` trả `KetGiet(True, True, ...)` (`tron_ven=True`, dẫn tới rc 124) dù `con_job` khác rỗng.
  - Trường hợp (2): Trên Windows, dựng cây `me → giua → chau` (`giua` thoát trước hạn chót), ép `job = None` (chính đột biến `r1803_bo_gan_job`) và `taskkill` trả `rc=0` ⇒ `me` chết, `anh` chỉ có `{me: khoa_me}`, `_da_thoat_windows(me)` trả `True` ⇒ `:1471` trả `KetGiet(True, True)` (124) dù `chau` vẫn đang ngủ 60 s.
- **Cách đóng cả lớp:**
  - Trong `_giet_windows`, kiểm tra kết quả `BOOL` của `TerminateJobObject`. Khi đã vào nhánh `job is not None` mà `con_job != []` (hoặc `TerminateJobObject` lỗi), sau khi thử `taskkill`/`_giet_rieng` tuyệt đối **không** trả `KetGiet(True, True)` trừ khi đo lại `_pid_trong_job(job) == []` **và** `con_lai == []`; ngược lại bắt buộc trả `KetGiet(True, False, ...)` (125).
  - Trong nhánh `job is None` trên Windows: khi gọi từ `lenh_run` (hoặc toàn cục nếu hợp đồng `stop` cho phép — cần đối chiếu các ca `stop` Windows hiện có như `t69`), không bao giờ trả `ca_cay=True` (124) khi không có Job Object đã chứng minh rỗng, vì `taskkill /T` và `_chup_cay` đều không chứng minh được không còn hậu duệ mồ côi.
  - Bổ sung ca test hồi quy (chạy được đa nền bằng mock) và đột biến bảo vệ cả hai nhánh (1) và (2).

---

### `F-02` · `phong-thu-giet-windows-sot-hau-due` · **P2**
- **Vị trí:** `.claude/dev/launcher.py:711-717` (`_chup_cay`) và `.claude/dev/launcher.py:1502-1526` (`_giet_cay`).
- **Mô tả:** Quét cùng lớp trên đường kiểm còn hậu duệ Windows khi tiến trình gốc đã thoát (`hien is None`):
  1. Trong `_chup_cay(pid)` (`:711-717`), vòng duyệt bắt đầu với `hang = [pid]`, nhưng dòng `:714` viết `if q in ra or q not in tt: continue`. Khi `pid` đã biến mất khỏi bảng tiến trình (`pid not in tt`), vòng lặp nhảy `continue` ngay vòng đầu và **không bao giờ chạy dòng `:717` (`hang.extend(con.get(q, []))`)**. Kết quả là `_chup_cay(pid)` luôn trả `{}` rỗng kể cả khi có tiến trình con trực tiếp mang `ppid == pid` vẫn đang chạy trong `tt`.
  2. Trong `_giet_cay(pid, khoa, job)` (`:1502-1526`), khi `hien is None` trên Windows, hàm gọi `con = _chup_cay(pid)` (`:1520`) và chỉ cần `con == {}` là trả `KetGiet(True, True, "tien trinh da khong con chay")` (`:1525-1526`), **bỏ qua hoàn toàn tham số `job`** (nếu `job is not None`) và không bao giờ phát hiện con trực tiếp còn sống do lỗi ở `:714`.
- **Phản chứng:**
  - Giả lập `_cac_pid_cha_windows()` trả `{200: 100}` (cha `100` đã thoát khỏi `tt`, con `200` còn sống với `ppid=100`). Gọi `_chup_cay(100)` trên Windows: `100 not in tt` ⇒ trả `{}` thay vì `{200: khoa_200}`!
  - Gọi `_giet_cay(100, "win:1", job=active_job)` khi `_khoa_danh_tinh(100)` trả `None`: `con == {}` ⇒ trả `KetGiet(True, True)` mà không gọi `TerminateJobObject(active_job, 1)` hay kiểm `_pid_trong_job(active_job)`.
- **Cách đóng cả lớp:**
  - Trong `_chup_cay(pid)` (`:711-717`), nếu `q == pid` và `q not in tt`, vẫn mở rộng `hang.extend(con.get(q, []))` để thu toàn bộ con/cháu đang nhận `pid` làm cha.
  - Trong `_giet_cay` (`:1503-1526`), trên Windows nếu `job is not None` thì không được thoát sớm sang `KetGiet(True, True)` ở nhánh `hien is None` mà phải đi qua nhánh `job` của `_giet_windows` để chấm dứt và xác minh `_pid_trong_job(job) == []`. (Giữ tương thích ca `t69` khi `job is None` và thật sự không còn con nào trong `con.get(pid, [])`.)

---

### `F-03` · `chot-handle-windows-toctou-va-loi-mo-handle` · **P2**
- **Vị trí:** `.claude/dev/launcher.py:788-794` (`_con_song_dung_khoa`), `:812-837` (`_da_thoat_windows`), `:856-860` (`_con_song`).
- **Mô tả:** Chốt kiểm tiến trình đã thoát trên Windows đang mở nhiều handle tách rời theo PID (TOCTOU) và không phân biệt nguyên nhân `OpenProcess` thất bại:
  1. `_con_song(pid, khoa)` (`:856-860`) gọi `OpenProcess` **2 lần tách biệt**: lần 1 trong `_khoa_danh_tinh(pid)` (`0x1000`, `:531`) rồi đóng handle; lần 2 trong `_da_thoat_windows(pid)` (`0x00100000`, `:829`) rồi đóng handle.
  2. `_con_song_dung_khoa(pid, khoa)` (`:788-794`) gọi `_con_song(pid)` (với `khoa=None`, mở handle #1 và #2) rồi lại gọi `_khoa_danh_tinh(pid)` lần nữa ở `:794` (mở handle #3).
  3. `_da_thoat_windows` tạo `ctypes.WinDLL("kernel32")` **không bật `use_last_error=True`** và không kiểm `GetLastError()`: mọi trường hợp `OpenProcess(SYNCHRONIZE, False, pid)` trả `NULL` đều trả `False` (`:830-831`), đánh đồng `ERROR_INVALID_PARAMETER` (87 — PID đã biến mất hoàn toàn, đã chết) với `ERROR_ACCESS_DENIED` (5 — thiếu quyền `SYNCHRONIZE`).
- **Phản chứng:**
  - **Đua thoát sạch (false 125):** Với một hậu duệ `q` trong `anh` không bị `Popen` giữ handle, `_khoa_danh_tinh(q)` mở handle #1 đúng lúc `q` sắp kết thúc (`hien == khoa`) rồi đóng handle; OS giải phóng ngay PID `q`. Tới `:860`, `_da_thoat_windows(q)` gọi `OpenProcess(SYNCHRONIZE, False, q)` thất bại với `ERROR_INVALID_PARAMETER` (87) và trả `False` ⇒ `_con_song` trả **`True` (còn sống)** cho tiến trình đã biến mất ⇒ `_giet_windows` đưa `q` vào `ngoai` và trả **125**.
  - **Đua tái dùng PID trong `_con_song(pid, khoa)` (gọi trực tiếp ở `_giet_windows:1463, :1488`):** Handle #1 thấy tiến trình cũ A (`hien == khoa`); A thoát hẳn và OS cấp lại `pid` cho tiến trình mới B đang chạy; handle #2 trong `_da_thoat_windows` mở trúng B, `WaitForSingleObject(h2, 0)` trả `WAIT_TIMEOUT` (258) ⇒ `_da_thoat_windows` trả `False` ⇒ `_con_song(pid, khoa)` trả **`True`** (báo A còn sống do nhầm sang B) ⇒ 125 / `KHONG GIET DUOC` giả.
- **Cách đóng cả lớp:**
  - Gộp phép kiểm danh tính + trạng thái thoát trên Windows thành **một lần mở handle duy nhất** bằng `ctypes.WinDLL("kernel32", use_last_error=True)` với quyền `0x00101000` (`PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`), thực hiện cả `GetProcessTimes(h, ...)` lẫn `WaitForSingleObject(h, 0)` trên cùng một handle `h` (triệt tiêu hoàn toàn TOCTOU và tái dùng PID giữa hai phép đo).
  - Chỉ khi `OpenProcess(0x00101000, ...)` trả `NULL` với `ctypes.get_last_error() == 5` (`ERROR_ACCESS_DENIED`) mới lùi về `OpenProcess(0x1000, ...)` theo hướng bảo thủ (so khoá, không kết luận đã thoát); các lỗi khác như `ERROR_INVALID_PARAMETER` (87) trả `False` (đã thoát).
  - Rút gọn `_con_song_dung_khoa(pid, khoa)` thành `return _con_song(pid, khoa or None)` để bỏ handle thứ 3.
  - Cập nhật `r1803_pid_da_thoat_con_handle` để phủ đủ `0x00101000`, nhánh `ERROR_ACCESS_DENIED` (5 → bảo thủ `True`) và `ERROR_INVALID_PARAMETER` (87 → `False`).

---

### `F-04` · `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia` · **P2**
- **Vị trí:** `.claude/dev/launcher.py:970-1016` (`_job_windows`), `:1055-1058` (`_nhot_job_roi_tiep_tuc`), `:1068-1082` (`_pid_trong_job`), `:1428-1429` và `:1476-1484` (`_giet_windows`), `:3090-3108` (`lenh_run`).
- **Mô tả:** Khác với `_da_thoat_windows` (dùng `ctypes.WinDLL("kernel32")` riêng và khai `argtypes`/`restype` với `wintypes.HANDLE`), các hàm xử lý Job Object và handle tiến trình còn lại trong `launcher.py` (kể cả dòng mới `:1058` của wp1803) đều gọi trực tiếp đối tượng toàn cục `ctypes.windll.kernel32` **mà không khai `argtypes`/`restype`**:
  - Trong `lenh_run`, `_nhot_job_roi_tiep_tuc(p)` (`:3090`) chạy **trước** `_khoa_danh_tinh(p.pid)` (`:3118`), nên ở thời điểm gọi `_job_windows` (`:971`, `:1004`, `:1007`, `:1011`, `:1012`, `:1014`) và `CloseHandle(job)` (`:1058`), ngay cả `OpenProcess` và `CloseHandle` cũng chưa có `argtypes`/`restype` (mặc định `c_int` 32-bit có dấu). `CreateJobObjectW`, `SetInformationJobObject`, `AssignProcessToJobObject`, `QueryInformationJobObject`, `TerminateJobObject`, `TerminateProcess` đều không có `argtypes`/`restype` ở bất cứ đâu.
  - Tại `:1056`, `contextlib.suppress(OSError, AttributeError, ValueError)` không bắt `ctypes.ArgumentError` hay `OverflowError` nếu handle vượt 32-bit hoặc kiểu truyền sai khi chưa khai `argtypes`.
  - Tại `:1429`, `TerminateJobObject(job, 1)` bỏ qua giá trị `BOOL` trả về (`0` = thất bại không ném `OSError` trong `ctypes`).
  - Tại `lenh_run:3090-3108`, nếu `_nhot_job_roi_tiep_tuc(p)` thành công nhưng `bo_loc.bat_dau()` / `sandbox.bat_dau()` (`:3092-3095`) ném `OSError`, khối `except` (`:3096-3108`) không đóng `job` và không dừng `p`; còn khi `_nhot_job_roi_tiep_tuc` thất bại ở nhánh `do_model=True`, `p.stderr` (PIPE) và `p.wait()` không được dọn.
- **Phản chứng:**
  - Nếu `CreateJobObjectW` hoặc `OpenProcess` trả handle 64-bit > `0x7FFFFFFF` (đúng điều `r1803_pid_da_thoat_con_handle:15257` đặt `h = 0x100000001` để kiểm), `restype` mặc định `c_int` cắt cụt dấu 32-bit và `CloseHandle(job)` ở `:1058` (trước khi `_khoa_danh_tinh` chạy) ném `OverflowError` không nằm trong `suppress(...)`.
  - Nếu `TerminateJobObject(job, 1)` trả `0` (thất bại), `:1429` không ghi lỗi vào `buoc` mà đi thẳng vào `else:` (`:1432`), kết hợp `F-01` có thể rơi xuống `taskkill` rồi trả 124.
- **Cách đóng cả lớp:**
  - Dùng một helper riêng (ví dụ `_k32_windows()` với `ctypes.WinDLL("kernel32", use_last_error=True)`) khai báo đầy đủ `argtypes`/`restype` (`wintypes.HANDLE`, `wintypes.DWORD`, `wintypes.BOOL`, `ctypes.c_void_p`) cho mọi hàm Win32 được dùng trong `launcher.py`, không làm bẩn singleton `ctypes.windll.kernel32`.
  - Kiểm tra giá trị trả về `BOOL` của `TerminateJobObject`; đóng `p.stderr` + `p.wait(timeout=...)` khi resume thất bại và dọn `job`/`p` nếu `bo_loc`/`sandbox` lỗi sau `:3090`.

---

### `F-05` · `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia` · **P3**
- **Vị trí:** `.claude/dev/launcher_test.py:15226-15247` (`_r1803_song_windows`, `_r1803_tat_windows`) và `:15308-15320` (`r1803_windows_khong_tra_124_khi_con_hau_due`).
- **Mô tả:**
  1. Trong `r1803_windows_khong_tra_124_khi_con_hau_due` (`:15308-15320`), ca test giả lập `m._job_windows` trả về chuỗi `"J"` rồi ép `_tiep_tuc_tien_trinh` trả `False`, **nhưng không mock `CloseHandle`**. Trên Windows, `_nhot_job_roi_tiep_tuc:1058` gọi `ctypes.windll.kernel32.CloseHandle("J")` thật — truyền địa chỉ bộ đệm heap của chuỗi Python `"J"` vào Win32 `CloseHandle` (handle không hợp lệ; dưới strict handle check / debugger sẽ ném ngoại lệ SEH `STATUS_INVALID_HANDLE`). Đồng thời chốt `:15320` chỉ kiểm `vet == [("job", 4242), "tiep", "kill"]`, **không kiểm chứng `CloseHandle` có được gọi với `"J"` hay không** (xoá dòng đóng `job` ở `:1055-1058` ca vẫn xanh).
  2. Hai helper mới `_r1803_song_windows` (`:15226-15238`) và `_r1803_tat_windows` (`:15241-15247`) dùng `ctypes.windll.kernel32` không khai `argtypes`/`restype` 64-bit (`wintypes.HANDLE`), và docstring `:15227-15228` ghi sai `os.kill(pid, 0)` là `TerminateProcess` trên Windows, mâu thuẫn với chính chú thích của bản vá ở `t62:1362` (`os.kill(pid, 0) gửi Ctrl+C trên Windows`).
- **Phản chứng:**
  - Chạy `r1803_windows_khong_tra_124_khi_con_hau_due` trên Windows với bật strict handle check (hoặc thay `CloseHandle` trong `_nhot_job_roi_tiep_tuc` thành `pass`): nhánh đầu gây gọi Win32 `CloseHandle` với con trỏ chuỗi `"J"`, nhánh sau chứng minh ca test không phát hiện rò rỉ `job` handle khi resume thất bại.
- **Cách đóng cả lớp:**
  - Trong `r1803_windows_khong_tra_124_khi_con_hau_due:15308-15320`, patch helper đóng handle (hoặc `CloseHandle` của `WinDLL` cục bộ) bằng `Mock` và assert `CloseHandle` được gọi đúng 1 lần với handle giả (không bao giờ gọi `CloseHandle` thật của OS trên chuỗi `"J"`).
  - Khai `argtypes`/`restype` với `WinDLL("kernel32")` trong `_r1803_song_windows`/`_r1803_tat_windows` (và cân nhắc dùng `WaitForSingleObject(h, 0) != 0` đồng nhất với `_da_thoat_windows`), đồng thời sửa docstring `:15227-15228` cho nhất quán với `:1362`.

---

## Phân loại Windows theo `ADR-0060` M3 (xét đúng thứ tự, dừng ở bước đầu tiên khớp)

1. **Bước 1 (làn lưu trữ M8):** Không khớp — diff sửa mã trong `.claude/dev/**`, không phải PR lưu trữ thụ động.
2. **Bước 2 (`required`):** **KHỚP** — diff chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` (`.claude/dev/**`), thêm/sửa các dòng chứa `platform.system`, `subprocess`, `encoding=`, `pathlib`, và đặc tả `ops/specs/wp1803-r3-g3.md` khai `windows: required`.

**Chốt phân loại Windows: `required` (dừng ở bước 2).**

---

## Phần chưa đo / giới hạn đánh giá tĩnh

Do đây là lượt đánh giá tĩnh độc lập từ gói văn bản đầu vào (không chạy lệnh, không chạy test):
- **Không tự kết luận M3** và **không giả lập kết quả test**.
- Toàn bộ các mục dưới đây ở trạng thái **`KHÔNG ĐO ĐƯỢC` / chưa chạy trên `T = 6741589c0d9b28518819867409890105a2a7c2e6`**:
  1. Nghiệm thu 1 (ổn định 20/20 `r1252`, `t62`, `r927` trên `DESKTOP-T9R33P2` dưới cả môi trường harness venv `H` và PATH đầy đủ `F`).
  2. Nghiệm thu 2 (đột biến `effort_phuc_vu` của `r927` trên Windows ở cả hai môi trường `H` và `F`).
  3. Nghiệm thu 3 (chạy thực tế toàn bộ đột biến trên cả Linux và Windows — lưu ý riêng: trong `g2.json` trên `ef610814`, `snapshot-F` trả `rc=0`; Dispatcher cần xác minh lại đúng mỏ neo đột biến `snapshot_ket_qua` cho `r1252` trên ứng viên mới sau khi vá).
  4. Nghiệm thu 4 (toàn bộ `launcher_test` không hồi quy trên Ubuntu CI và Windows `DESKTOP-T9R33P2`, kèm kết quả mọi ca khác dùng `_bin_python_gia`; bare Ruff lint và `full_mutant_audit` theo `ADR-0060` M9).
  5. Nghiệm thu 5 (Windows M3 chính thức so `B` và `T` trong cùng một lệnh trên máy chủ kho — do Dispatcher thực hiện sau khi bản vá được duyệt).
  6. Các đoạn ngoài trích dẫn của gói (như định nghĩa `_cay_da_chet` và phần đóng `job` sau dòng 3190 của `lenh_run`) không nằm trong dữ liệu đầu vào nên chưa đối chiếu trực tiếp.

---

KET_LUAN: changes_requested

**Lý do:** Còn **5 finding mở thuộc 3 lớp** (**0 P0, 1 P1, 3 P2, 1 P3**), vượt ngưỡng phê duyệt của `ADR-0060` M1 (yêu cầu 0 P0/P1/P2 mở): trọng yếu nhất là `F-01` (P1) — việc thêm `_da_thoat_windows` mở khoá lại nhánh rơi `taskkill` (`launcher.py:1463-1471`), khiến `_giet_windows` có thể trả **124** khi Job Object còn tiến trình/lỗi hoặc khi `job is None` còn hậu duệ mồ côi; kèm `F-02` (P2, `_chup_cay`/`_giet_cay` bỏ sót con sống và `job` khi `pid` đã thoát), `F-03` (P2, TOCTOU 2–3 handle và gộp `ERROR_INVALID_PARAMETER` với `ERROR_ACCESS_DENIED` trong `_da_thoat_windows`/`_con_song`), `F-04` (P2, thiếu `argtypes`/`restype` 64-bit và kiểm trả về `TerminateJobObject`/dọn tài nguyên), và `F-05` (P3, test gọi `kernel32.CloseHandle("J")` thật trên Windows và thiếu assert đóng handle). Cần vá theo cả 3 lớp rồi review lại trước khi chạy đo Windows 1–5 và M3 chính thức.
