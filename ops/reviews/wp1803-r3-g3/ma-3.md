Reviewed commit: 99d94c30a0368866418bd070d96f2932018a6e1b

- **Đối tượng rà soát (`ma/3`, `wp1803` r3/g3):** `T = 99d94c30a0368866418bd070d96f2932018a6e1b` (`tree = 318cfbce70880949605521abcfbe20aa3a62ff4f`, cha `6741589c0d9b28518819867409890105a2a7c2e6`), trên nền `B = deda408bd3a2056063ca2eacb62d7a9d11852971` (`tree = b3a0343fb3f65fcf9459c148ef1145946faf55ae`).
- **Phạm vi & chế độ đánh giá:** Review tĩnh độc lập từ gói dữ liệu [input.txt](file:///C:/tl-win/codex1803g3/rev3/input.txt); không chạy lệnh, không chạy test/đột biến, không ghi tệp, không tự kết luận M3 hay nghiệm thu Windows 1–5.
- **Write set & vòng vá:** Diff `B..T` chạm đúng 2 tệp `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` (`+440/-39`), nằm trọn trong `effective_write_set` của `lease.yaml` và giữ đúng phạm vi `t62`, `r927`, `r1252`. Đây là vòng `ma/3` (vòng 3/5 theo `ADR-0069` Q2; chưa lớp nào đạt ngưỡng xuất hiện ở 3 lượt review khác nhau).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`ma/2` · `6741589c0d9b28518819867409890105a2a7c2e6` · `changes_requested`)

Đối chiếu độc lập từng finding `F-01`..`F-05` của lượt `ma/2` trên mã thực của `T = 99d94c30a0368866418bd070d96f2932018a6e1b`:

| ID | `class_slug` | Mức `ma/2` | Nhãn đối chiếu | Dẫn chứng độc lập trên `T` |
|---|---|:---:|---|---|
| `F-01` | `phong-thu-giet-windows-sot-hau-due` | P1 | **ĐÃ VÁ THẬT** | (1) Trong `_giet_windows` (`.claude/dev/launcher.py:1442-1473`), nhánh `job is not None` đã kiểm mã trả về `BOOL` của `TerminateJobObject` (`:1447-1448`, trả `0` thì ném `OSError`), buộc `anh is not None` (`:1458-1459`) và kiểm `_con_song_dung_khoa(q, k) is not False` (`:1460`, fail-closed cả với `None`) trước khi cho phép trả `KetGiet(True, True)` (`:1465`). Khi `TerminateJobObject` lỗi, `con_job` còn PID hoặc `con_job is None`, hàm không còn rơi xuống `taskkill`: chỉ gọi `_giet_rieng(anh, signal.SIGTERM)` và trả ngay `KetGiet(not _con_song(pid, khoa), False, ...)` (`:1471-1473`, luôn 125). (2) `lenh_run` (`:3189`) chuyển sang gọi `_giet_qua_han(p.pid, khoa, job)` (`:1518-1523`), ép `tron_ven=False` (`125`) mọi khi `platform.system() == "Windows" and job is None` trong khi vẫn giữ tương thích đường `stop` (như `t69`) trong `_giet_cay`. Được neo bởi `r1803_job_loi_va_me_da_thoat` (`.claude/dev/launcher_test.py:15288-15305`) và hai đột biến `r1803_tin_taskkill`, `r1803_bo_kiem_job` (`:17385-17388`). |
| `F-02` | `phong-thu-giet-windows-sot-hau-due` | P2 | **ĐÃ VÁ THẬT** | (1) `_chup_cay` (`.claude/dev/launcher.py:712`) khởi tạo `hang = list(con.get(pid, [])) if he == "Windows" and pid not in tt else [pid]`, nên khi `pid` đã rời bảng tiến trình vẫn duyệt đủ con trực tiếp (`ppid == pid`) và toàn bộ hậu duệ dưới chúng thay vì thoát sớm với `{}`. (2) `_giet_cay` (`:1551-1558`) đổi điều kiện thoát sớm trên Windows thành `rong = con == {} and job is None` (`:1553`): khi `job is not None` và `hien is None`, hàm không còn bỏ qua `job` để trả `KetGiet(True, True)` mà đi xuống `:1566` gọi `_giet_windows(..., job)` để chấm dứt và xác minh `_pid_trong_job(job) == []`. Được phủ bởi `r1803_job_loi_va_me_da_thoat` (`.claude/dev/launcher_test.py:15297-15305`). |
| `F-03` | `chot-handle-windows-toctou-va-loi-mo-handle` | P2 | **ĐÃ VÁ THẬT** | Thay `_da_thoat_windows` bằng `_song_windows(pid, khoa)` (`.claude/dev/launcher.py:815-838`): dùng `ctypes.WinDLL("kernel32", use_last_error=True)` (`:820`), mở đúng **một** handle với quyền `0x101000` (`SYNCHRONIZE | QUERY_LIMITED_INFORMATION`, `:824`). Khi `OpenProcess` trả `NULL`, tách rạch ròi `ctypes.get_last_error() == 87` (`ERROR_INVALID_PARAMETER` ⇒ `False`, đã biến mất) khỏi mọi lỗi khác như `5` (`ERROR_ACCESS_DENIED` ⇒ `None`, `:826`). Trên cùng handle `h` đó, gọi `WaitForSingleObject(h, 0)` (`0` ⇒ `False`, `!= 258` ⇒ `None`) rồi gọi `_khoa_danh_tinh(pid, handle=h)` (`:833`, `:531-543` dùng lại `h` và không đóng kép ở `finally`), đóng `h` một lần ở `:836`. `_con_song_dung_khoa` (`:791-792`) uỷ quyền trực tiếp về `_song_windows` (bỏ handle thứ 2 và 3); `_con_song` (`:858`) và `_giet_windows` (`:1460`, `:1494`) fail-closed theo `is not False`, còn `_giet_rieng` (`:807`) bỏ qua khi falsy (`False` hoặc `None`, không giết nhầm tiến trình bất định). |
| `F-04` | `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia` | P2 | **ĐÃ VÁ THẬT** | (1) Thêm helper `_api_job()` (`.claude/dev/launcher.py:945-959`) khởi tạo `ctypes.WinDLL("kernel32")` cục bộ (khi không bị mock) và khai đủ `argtypes`/`restype` 64-bit (`wintypes.HANDLE`) cho toàn bộ 8 API Win32 (`CreateJobObjectW`, `CloseHandle`, `SetInformationJobObject`, `QueryInformationJobObject`, `AssignProcessToJobObject`, `OpenProcess`, `TerminateProcess`, `TerminateJobObject`); chuyển `_khoa_danh_tinh` (`:515`), `_job_windows` (`:986`), `_nhot_job_roi_tiep_tuc` (`:1077`), `_pid_trong_job` (`:1087`), `_giet_windows` (`:1447`, `:1500`) và `lenh_run` (`:3132`) sang dùng `WinDLL` riêng có khai kiểu thay vì `ctypes.windll.kernel32` không khai kiểu. (2) `_job_windows` (`:1027-1038`) đóng `h` trong `finally` và đóng `job` trong `except`. (3) Kiểm mã trả về `TerminateJobObject` (`:1447-1448`). (4) `lenh_run` (`:3116-3139`) khởi tạo `p = job = None`, bắt `(OSError, ValueError, RuntimeError)` và dọn `job` (`KILL_ON_JOB_CLOSE`), `p.kill()`, `p.wait(timeout=5)`, `p.stderr.close()` khi lỗi sau `_phong`. *(Lưu ý phần đóng `job` sau dòng 3190 không có trong gói đầu vào được ghi ở mục giới hạn tĩnh.)* |
| `F-05` | `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia` | P3 | **ĐÃ VÁ THẬT** | (1) `r1803_windows_khong_tra_124_khi_con_hau_due` (`.claude/dev/launcher_test.py:15340-15343`) đã patch `m._api_job` bằng `Mock()` và assert `CloseHandle` được gọi đúng 1 lần với `("J",)`, không còn gọi Win32 `CloseHandle("J")` thật trên Windows. (2) `_r1803_song_windows` (`:15226-15241`) chuyển sang `ctypes.WinDLL("kernel32", use_last_error=True)`, đặt `OpenProcess.restype = w.HANDLE`, truyền `w.HANDLE(h)` cho `WaitForSingleObject`/`CloseHandle`, dùng `WaitForSingleObject(..., 0)` + `get_last_error() == 87`, và sửa docstring `:15227` khớp với `t62:1362`. (3) `_r1803_tat_windows` (`:15244-15246`) bỏ gọi `ctypes.windll.kernel32` không khai kiểu, dùng `os.kill(pid, signal.SIGTERM)` (là `TerminateProcess` trên Windows). |

- **Tín hiệu hội tụ theo lớp (`PROTOCOL_DA_PHIEN` §12):**
  - Tập lớp mở cuối `ma/2`: `|U| = 3` (`phong-thu-giet-windows-sot-hau-due`, `chot-handle-windows-toctou-va-loi-mo-handle`, `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia`).
  - Tập con trong `U` được xác minh `ĐÃ VÁ THẬT` tại `ma/3`: `|F| = 3` ⇒ **`|F|/|U| = 3/3 (100%)`**.
  - **Lớp tái mở ngoài `U`:** 1 lớp (`dot-bien-tin-dung-gia`, mở lại ở mức **P3** do `F-06` phát sinh khi chuyển `_con_song_dung_khoa` sang kiểu 3 trạng thái `bool | None`).
  - **Lớp mới tại `ma/3`:** 1 lớp (`ca-test-dung-pid-gia-trung-pid-chinh`, mức **P3**, `F-07`).

### Đối chiếu nhanh 4 lớp đã đóng ở `ma/2` và 7 đột biến trên `T`
- `tien-trinh-windows-thoat-treo-ngoai-job`: giữ nguyên `CREATE_SUSPENDED` (`_co_sinh_con_windows:1048`) + `_nhot_job_roi_tiep_tuc` (`:1060-1079`, `lenh_run:3123`) ⇒ **ĐÃ ĐÓNG**.
- `chot-thoi-gian-dua-voi-khoi-dong`: `r1252_trang_thai_khac_khong_bi_de` (`.claude/dev/launcher_test.py:15601-15639`) giữ nguyên cơ chế bọc `m._phong` đợi `.tl_state/x` trước lần `wait` đầu với `--deadline-utc mai_sau(8)` ⇒ **ĐÃ ĐÓNG**.
- `fixture-link-python-thieu-cfg-venv-windows`: `_cfg_venv_windows` + `_bin_python_gia` (`:133-175`) và `r927` (`:15171-15191`) giữ nguyên, kiểm đủ `effort_phuc_vu == ["xhigh"]`, `DO_DUOC`, `sandbox_lech`, `KHONG_DO_DUOC` trước nhánh `return` skip ngoài Linux ⇒ **ĐÃ ĐÓNG**.
- `dot-bien-tin-dung-gia`: kiểm tĩnh đủ 7 cặp neo đột biến (`DOT_BIEN:17385-17396`: `r1803_tin_taskkill`, `r1803_bo_kiem_job`, `r1803_bo_kiem_tra_handle`, `r1803_bo_gan_job`, `r1803_tra_124_khi_con_hau_due`, `r1803_bo_treo`; `DOT_BIEN_HARNESS:19930-19931`: `r1803_go_cfg_venv_windows`): mọi cặp neo đều khớp đúng vị trí và bị ca đích giết bằng `TinHieuChotCa`. Tuy nhiên phát hiện chốt khẳng định nhánh Windows thật tại `r1803_pid_da_thoat_con_handle:15284` chấp nhận nhầm giá trị `None` ⇒ **MỞ LẠI ở mức P3 (`F-06`)**.

---

## Bảng lớp finding (`ADR-0060` M2, `ADR-0068` INV-12, `PROTOCOL_DA_PHIEN` §8.3)

| `class_slug` | Finding IDs / biểu hiện | Số biểu hiện mở | Mức cao nhất còn mở | Tình trạng | Phạm vi đã quét & cách đóng cả lớp |
|---|---|:---:|:---:|---|---|
| `tien-trinh-windows-thoat-treo-ngoai-job` | — | 0 | — | ĐÃ ĐÓNG | Đã quét `_co_sinh_con_windows`, `_tiep_tuc_tien_trinh`, `_nhot_job_roi_tiep_tuc`, `lenh_run` (`.claude/dev/launcher.py:1041-1079`, `:3070-3151`). |
| `chot-thoi-gian-dua-voi-khoi-dong` | — | 0 | — | ĐÃ ĐÓNG | Đã quét `r1252_trang_thai_khac_khong_bi_de` (`.claude/dev/launcher_test.py:15601-15639`). |
| `fixture-link-python-thieu-cfg-venv-windows` | — | 0 | — | ĐÃ ĐÓNG | Đã quét `_cfg_venv_windows`, `_bin_python_gia`, `r927`, `r1803_bin_python_gia_chep_cfg_cua_venv_tren_windows` (`.claude/dev/launcher_test.py:133-175`, `:15171-15223`). |
| `phong-thu-giet-windows-sot-hau-due` | `F-01` (đóng), `F-02` (đóng) | 0 | — | ĐÃ ĐÓNG | Đã quét toàn bộ `_chup_cay`, `_giet_windows`, `_giet_qua_han`, `_giet_cay`, `lenh_run` (`.claude/dev/launcher.py:702-735`, `:1427-1567`, `:3186-3190`). Mọi nhánh `lenh_run` trên Windows chỉ trả `tron_ven=True` (124) khi có `job is not None`, `TerminateJobObject` thành công, `_pid_trong_job(job) == []`, `anh is not None` và mọi `q in anh` cho `_con_song_dung_khoa(q, k) is False`. |
| `chot-handle-windows-toctou-va-loi-mo-handle` | `F-03` (đóng) | 0 | — | ĐÃ ĐÓNG | Đã quét `_khoa_danh_tinh`, `_con_song_dung_khoa`, `_giet_rieng`, `_song_windows`, `_con_song` (`.claude/dev/launcher.py:487-546`, `:789-858`). Một handle `0x101000` duy nhất, `use_last_error=True`, tách lỗi 87 khỏi lỗi khác. |
| `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia` | `F-04` (đóng), `F-05` (đóng) | 0 | — | ĐÃ ĐÓNG | Đã quét toàn bộ lời gọi `ctypes` nhìn thấy trong gói ở `.claude/dev/launcher.py` (`:513-543`, `:743-784`, `:817-836`, `:945-1088`, `:1447-1508`, `:3130-3139`) và `.claude/dev/launcher_test.py` (`:15226-15246`, `:15340-15357`). |
| `dot-bien-tin-dung-gia` | `F-06` | 1 | **P3** | **MỞ** | Đã quét toàn bộ chốt `bang(...)` và 7 đột biến trong các ca `t62`, `r927`, `r1252`, `r1803_*` (`.claude/dev/launcher_test.py:1351-1380`, `:15171-15403`, `:15601-15639`, `:17385-17396`, `:19930-19931`). Đóng cả lớp: mọi chốt kiểm giá trị 3 trạng thái `bool | None` của `_con_song_dung_khoa` phải dùng so sánh định danh (`is False` / `is True` / `is None`), không dùng `not ...`. |
| `ca-test-dung-pid-gia-trung-pid-chinh` | `F-07` | 1 | **P3** | **MỞ** | Đã quét toàn bộ PID giả trong các ca `r1803_*` (`.claude/dev/launcher_test.py:15250-15349`) đối chiếu với `ra.pop(os.getpid(), None)` (`.claude/dev/launcher.py:723`). Đóng cả lớp: sinh PID giả cách biệt `os.getpid()` (ví dụ dịch từ `os.getpid() + 10000`) thay vì hằng số nhỏ `100/200/300`. |

- **Tổng hợp số lớp:** **8 lớp** (6 lớp ĐÃ ĐÓNG, **2 lớp MỞ**).
- **Tổng hợp số biểu hiện (finding mở):** **2 finding** (**0 P0**, **0 P1**, **0 P2**, **2 P3**).

---

## Chi tiết finding mới trên `T`

### `F-06` · `dot-bien-tin-dung-gia` · **P3**
- **Vị trí:** `.claude/dev/launcher_test.py:15284` (trong `r1803_pid_da_thoat_con_handle`, nhánh `if LA_WINDOWS:`).
- **Mô tả:** Delta `ma/2..T` đổi kiểu trả về của `_con_song_dung_khoa` trên Windows từ `bool` sang 3 trạng thái `bool | None` (trong đó `None` là "không xác minh được" — được `_con_song:858` và `_giet_windows:1460,1494` coi là **còn sống**, dẫn tới mã 125). Phần mock ở `:15263, :15267, :15270, :15272` đã đổi sang so `is False` / `is None` / `is True`, nhưng nhánh Windows thật ở `:15284` vẫn giữ `bang(not m._con_song_dung_khoa(p.pid, khoa), ...)`. Vì `not None` là `True`, nếu `_song_windows` trên Windows thật trả `None` cho PID đã thoát còn giữ handle, chốt `:15284` sẽ **xanh giả** dù `_con_song` và `_giet_windows` đang coi PID ấy còn sống.
- **Phản chứng:** Trên Windows, nếu `_song_windows(p.pid, khoa)` trả `None` sau `p.wait()` (ví dụ lỗi mở handle khác 87 hoặc `WaitForSingleObject` trả `WAIT_FAILED`), `:15284` tính `not None == True` (vẫn qua) trong khi `m._con_song(p.pid, khoa)` trả `True` (làm hỏng đường 124). *(Lưu ý: đột biến `r1803_bo_kiem_tra_handle` vẫn bị phần mock `:15263` giết nên đây là mức P3.)*
- **Cách đóng cả lớp:** Sửa `:15279` thành `bang(khoa and m._con_song_dung_khoa(p.pid, khoa) is True, ...)` và `:15284` thành `bang(m._con_song_dung_khoa(p.pid, khoa) is False and not m._con_song(p.pid, khoa), ...)`.

### `F-07` · `ca-test-dung-pid-gia-trung-pid-chinh` · **P3**
- **Vị trí:** `.claude/dev/launcher_test.py:15293, 15297` (trong `r1803_job_loi_va_me_da_thoat`).
- **Mô tả:** Ca test đóng cứng các PID giả `{200: 100, 300: 200}` rồi chốt `bang(m._chup_cay(100) == {200: "200", 300: "300"}, ...)`. Tuy nhiên `_chup_cay` (`.claude/dev/launcher.py:723`) luôn loại `os.getpid()` khỏi kết quả (`ra.pop(os.getpid(), None)`). Trong môi trường container/CI mới khởi tạo, PID tiến trình chạy test thường rơi vào dải thấp `100–500`; nếu `os.getpid()` đúng bằng `200` hoặc `300`, ca sẽ đỏ ngẫu nhiên dù mã sản phẩm đúng.
- **Phản chứng:** Giả lập `os.getpid() == 200` khi chạy `r1803_job_loi_va_me_da_thoat`: `_chup_cay(100)` trả `{300: "300"}` thay vì `{200: "200", 300: "300"}`, ném `TinHieuChotCa: mat cay khi me da thoat`.
- **Cách đóng cả lớp:** Chọn bộ PID giả bảo đảm khác `os.getpid()` (ví dụ `p0 = os.getpid() + 10000`, dùng `p0`, `p0 + 1`, `p0 + 2`).

---

## Phân loại Windows theo `ADR-0060` M3 (xét đúng thứ tự, dừng ở bước đầu tiên khớp)

1. **Bước 1 (làn lưu trữ M8):** Không khớp — diff sửa mã trong `.claude/dev/**`, không phải PR lưu trữ thụ động.
2. **Bước 2 (`required`):** **KHỚP** — diff chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` (`.claude/dev/**`), thêm/sửa các dòng chứa `platform.system`, `subprocess`, `encoding=`, `pathlib`, và đặc tả `ops/specs/wp1803-r3-g3.md` khai `windows: required`.

**Chốt phân loại Windows: `required` (dừng ở bước 2).**

---

## Phần chưa đo / giới hạn đánh giá tĩnh

Do đây là lượt đánh giá tĩnh độc lập từ gói đầu vào (không chạy lệnh, không chạy test, không có toàn văn kho):
- **Không tự kết luận M3** và **không giả lập kết quả test**.
- Toàn bộ các mục sau ở trạng thái **`KHÔNG ĐO ĐƯỢC` / chưa chạy trên `T = 99d94c30a0368866418bd070d96f2932018a6e1b`**:
  1. **Nghiệm thu 1 (Windows):** 20/20 ổn định cho `r1252`, `t62`, `r927` trên `DESKTOP-T9R33P2` dưới cả môi trường harness venv (`H`) lẫn PATH đầy đủ (`F`).
  2. **Nghiệm thu 2 (Windows):** Đột biến `effort_phuc_vu` làm `r927` đỏ bằng `TinHieuChotCa` dưới cả `H` và `F`.
  3. **Nghiệm thu 3 (Linux + Windows):** Chạy thực tế toàn bộ đột biến (bao gồm 7 đột biến mới trong `DOT_BIEN`/`DOT_BIEN_HARNESS` và đột biến bỏ ghi `snapshot_ket_qua` cho `r1252`, vốn trước đó trên `ef610814` ở `g2.json` trả `snapshot-F: rc=0` — Dispatcher cần xác minh lại mỏ neo đột biến `snapshot_ket_qua` trên `T`).
  4. **Nghiệm thu 4:** Toàn bộ `launcher_test` không hồi quy trên Ubuntu CI và Windows `DESKTOP-T9R33P2` (kèm kết quả mọi ca khác dùng `_bin_python_gia`, đặc biệt kiểm tra xem việc `_api_job()` dùng `WinDLL` cục bộ có ảnh hưởng tới ca cũ nào patch thuộc tính trực tiếp trên `ctypes.windll.kernel32` không), cùng bare Ruff lint và `full_mutant_audit` (`ADR-0060` M9).
  5. **Nghiệm thu 5:** Windows M3 chính thức so `B` và `T` trong một lệnh trên máy chủ kho (do Dispatcher thực hiện sau review).
  6. **Đoạn mã ngoài trích dẫn gói:** Phần `finally:` đóng `job` sau dòng 3190 của `lenh_run` và thân hàm `_pid_trong_job` sau dòng 1090 không nằm trong gói đầu vào nên chưa kiểm tĩnh trực tiếp. Lưu ý rủi ro cần đối chiếu khi chạy Windows: vì `delta.diff` đã đổi `_khoa_danh_tinh:515` từ `ctypes.windll.kernel32` sang `ctypes.WinDLL("kernel32")` cục bộ, nếu nhánh `finally:` sau dòng 3190 vẫn gọi `ctypes.windll.kernel32.CloseHandle(job)` không khai `argtypes`, handle 64-bit vượt `0x7FFFFFFF` có thể bị cắt cụt ở đường kết thúc bình thường. Ngoài ra, ghi nhận hai chi tiết nhỏ ngoài phạm vi chặn: `_giet_qua_han:1522` không giữ cờ `tu_choi=ket.tu_choi` (không ảnh hưởng `lenh_run`), và `lenh_run:3130-3132` chỉ dọn `p` trên Windows (nếu `RuntimeError` xảy ra ở `bo_loc`/`sandbox` trên POSIX thì không dọn `p`) và gọi `_api_job().CloseHandle(job)` không có `suppress`.

---

KET_LUAN: approve

**Lý do:** Toàn bộ 5 finding của lượt `ma/2` (`F-01` P1, `F-02` P2, `F-03` P2, `F-04` P2, `F-05` P3) đều đã được xác minh **ĐÃ VÁ THẬT** theo đúng gốc lớp trên `T = 99d94c30a0368866418bd070d96f2932018a6e1b` (`|F|/|U| = 3/3 = 100%`), không còn finding **P0, P1 hay P2** nào mở — đạt ngưỡng `approve` của `ADR-0060` M1 và `ADR-0069` Q5. Hai finding mới phát hiện (`F-06` ở `.claude/dev/launcher_test.py:15284` và `F-07` ở `.claude/dev/launcher_test.py:15293,15297`) đều thuộc mức **P3** (nhỏ, thuần phía test); theo `ADR-0060` M1 và `lease.yaml` M-1, trước khi merge hai P3 này cần được đóng có bằng chứng hoặc có dòng miễn của chủ kho neo đúng SHA `99d94c30a0368866418bd070d96f2932018a6e1b`. Phân loại Windows là `required`; các bước nghiệm thu Windows 1–5, CI bắt buộc và Windows M3 vẫn chưa chạy và phải thực hiện sau lượt review tĩnh này.
