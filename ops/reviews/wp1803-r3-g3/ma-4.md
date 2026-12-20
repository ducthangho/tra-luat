Reviewed commit: b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32

- **Đối tượng rà soát (`ma/4`, `wp1803` r3/g3):** `T = b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32` (`tree = fc2fd3bab0de79119fa42ccff9d7810acb9b552d`, cha `99d94c30a0368866418bd070d96f2932018a6e1b`), trên nền `B = deda408bd3a2056063ca2eacb62d7a9d11852971` (`tree = b3a0343fb3f65fcf9459c148ef1145946faf55ae`).
- **Phạm vi & chế độ đánh giá:** Review tĩnh độc lập từ gói dữ liệu [input.txt](file:///C:/tl-win/codex1803g3/rev4/input.txt); không chạy lệnh, không ghi tệp, không chạy test hay đột biến, không tự kết luận Windows M3 hay nghiệm thu Windows 1–5.
- **Write set & vòng vá:** Diff tổng `B..T` chạm đúng 2 tệp `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` (`+441/-39`), nằm trọn trong `effective_write_set` của `lease.yaml` và giữ đúng phạm vi `t62`, `r927`, `r1252`. Riêng `delta.diff` (`ma/3..T`) chỉ sửa `.claude/dev/launcher_test.py` (`+10/-9`), không đổi `.claude/dev/launcher.py`. Đây là vòng `ma/4` (vòng 4/5 theo `ADR-0069` Q2; không có lớp nào chạm ngưỡng xuất hiện ở 3 lượt review khác nhau có `ket_luan != approve`).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`ma/3` · `99d94c30a0368866418bd070d96f2932018a6e1b` · `approve` kèm 2 P3)

Đối chiếu độc lập từng finding mở của lượt `ma/3` (`F-06`, `F-07`) trên mã thực của `T = b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32`:

| ID | `class_slug` | Mức `ma/3` | Nhãn đối chiếu | Dẫn chứng độc lập trên `T` |
|---|---|:---:|---|---|
| `F-06` | `dot-bien-tin-dung-gia` | P3 | **ĐÃ VÁ THẬT** | Trong `r1803_pid_da_thoat_con_handle` (`.claude/dev/launcher_test.py:15274-15284`, nhánh `if LA_WINDOWS:`), `delta.diff` đã thay chốt truthy/falsy bằng so sánh định danh chặt cho kiểu 3 trạng thái `bool \| None`: `:15279` đổi thành `bang(khoa and m._con_song_dung_khoa(p.pid, khoa) is True, "con dang cho stdin")` và `:15284` đổi thành `bang(m._con_song_dung_khoa(p.pid, khoa) is False, f"PID da thoat {code} van bao song")`. Khi `_song_windows` trả `None` (không xác minh được), cả hai chốt đều thất bại thay vì xanh giả qua `not None == True`. Quét cả lớp trên `T`: toàn bộ nhánh mock (`:15263, :15267, :15270, :15272`) và nhánh thật (`:15279, :15284`) đều dùng `is True` / `is False` / `is None`; các chỗ gọi trong `launcher.py` đều nhất quán với hợp đồng 3 trạng thái (`_con_song:858`, `_giet_windows:1460,1494` fail-closed bằng `is not False`; `_giet_rieng:807` tránh giết nhầm khi falsy). |
| `F-07` | `ca-test-dung-pid-gia-trung-pid-chinh` | P3 | **ĐÃ VÁ THẬT** | Trong `r1803_job_loi_va_me_da_thoat` (`.claude/dev/launcher_test.py:15292-15305`), `delta.diff` thay bộ hằng số nhỏ `100, 200, 300` bằng `me, con, chau = (os.getpid() + n for n in (1, 2, 3))` (`:15292`) và dùng đồng nhất `me`, `con`, `chau` cho `_cac_pid_cha_windows` (`:15294`), `_khoa_danh_tinh` (`:15295`), `_chup_cay(me)` (`:15298`), `_giet_qua_han(me, ...)` (`:15300`), `pids = [chau]` (`:15301`) và `_giet_cay(me, ...)` (`:15304`). Cả ba PID giả bảo đảm khác hẳn `os.getpid()`, nên `ra.pop(os.getpid(), None)` (`.claude/dev/launcher.py:723`) không bao giờ loại nhầm `con` hoặc `chau` trong container/CI có PID thấp. Quét cả lớp trên `T`: không còn ca nào trong `B..T` truyền PID hằng vào `_chup_cay` hay hàm lọc theo `os.getpid()` (giá trị `42` ở `:15263-15272` đi vào `_song_windows` có mock đầy đủ và không so `os.getpid()`; `4242` ở `:15327` chỉ đi qua mock `_job_windows`/`_tiep_tuc_tien_trinh`; các ca thật dùng `p.pid`/`sub.pid` của tiến trình con). |

- **Tín hiệu hội tụ theo lớp (`PROTOCOL_DA_PHIEN` §12):**
  - Tập lớp mở cuối `ma/3`: `|U| = 2` (`dot-bien-tin-dung-gia`, `ca-test-dung-pid-gia-trung-pid-chinh`).
  - Tập con trong `U` được xác minh `ĐÃ VÁ THẬT` tại `ma/4`: `|F| = 2` ⇒ **`|F|/|U| = 2/2 (100%)`**.
  - **Lớp tái mở:** `0`.
  - **Lớp mới tại `ma/4`:** `0`.

### Kiểm chứng lại các phần giữ nguyên từ `ma/3` trên `T`
- `.claude/dev/launcher.py` không có bất kỳ thay đổi nào giữa `99d94c30` và `b2578ef0`: toàn bộ chốt của `F-01`..`F-04` (`_khoa_danh_tinh:515-543`, `_chup_cay:712`, `_con_song_dung_khoa:789-797`, `_song_windows:815-838`, `_con_song:858`, `_api_job:945-959`, `_job_windows:982-1038`, `_co_sinh_con_windows`/`_tiep_tuc_tien_trinh`/`_nhot_job_roi_tiep_tuc:1041-1079`, `_giet_windows:1442-1515`, `_giet_qua_han:1518-1523`, `_giet_cay:1551-1558`, `lenh_run:3071,3116-3140,3189`) giữ nguyên trên `T`.
- Quét tĩnh lại đủ **7 cặp neo đột biến** trên `T` (`DOT_BIEN:17385-17396`: `r1803_tin_taskkill`, `r1803_bo_kiem_job`, `r1803_bo_kiem_tra_handle`, `r1803_bo_gan_job`, `r1803_tra_124_khi_con_hau_due`, `r1803_bo_treo`; `DOT_BIEN_HARNESS:19930-19931`: `r1803_go_cfg_venv_windows`): mọi chuỗi neo đều khớp nguyên văn đúng vị trí đích trong `launcher.py` / `launcher_test.py` và ca đích đều có khẳng định giết đột biến bằng `TinHieuChotCa`.
- `_bin_python_gia` (`:133-175`), `t62` (`:1313-1380`), `r927` (`:15171-15191`), `r1803_bin_python_gia_chep_cfg_cua_venv_tren_windows` (`:15195-15223`), `r1803_windows_khong_tra_124_khi_con_hau_due` (`:15310-15403`) và `r1252_trang_thai_khac_khong_bi_de` (`:15603-15639`) không có hồi quy tĩnh nào mới.

---

## Bảng lớp finding (`ADR-0060` M2, `ADR-0068` INV-12, `PROTOCOL_DA_PHIEN` §8.3)

| `class_slug` | Finding IDs / biểu hiện | Số biểu hiện mở | Mức cao nhất còn mở | Tình trạng | Phạm vi đã quét & cơ sở đóng cả lớp |
|---|---|:---:|:---:|---|---|
| `tien-trinh-windows-thoat-treo-ngoai-job` | — | 0 | — | ĐÃ ĐÓNG | Quét `_co_sinh_con_windows`, `_tiep_tuc_tien_trinh`, `_nhot_job_roi_tiep_tuc`, `lenh_run` (`.claude/dev/launcher.py:1041-1079`, `:3070-3151`). |
| `chot-thoi-gian-dua-voi-khoi-dong` | — | 0 | — | ĐÃ ĐÓNG | Quét `r1252_trang_thai_khac_khong_bi_de` (`.claude/dev/launcher_test.py:15603-15639`). |
| `fixture-link-python-thieu-cfg-venv-windows` | — | 0 | — | ĐÃ ĐÓNG | Quét `_cfg_venv_windows`, `_bin_python_gia`, `r927`, `r1803_bin_python_gia_chep_cfg_cua_venv_tren_windows` (`.claude/dev/launcher_test.py:133-175`, `:15171-15223`). |
| `phong-thu-giet-windows-sot-hau-due` | `F-01` (đóng), `F-02` (đóng) | 0 | — | ĐÃ ĐÓNG | Quét `_chup_cay`, `_giet_windows`, `_giet_qua_han`, `_giet_cay`, `lenh_run` (`.claude/dev/launcher.py:702-735`, `:1427-1567`, `:3186-3190`). Mọi đường `lenh_run` trên Windows chỉ trả `tron_ven=True` (124) khi có `job`, `TerminateJobObject` thành công, `_pid_trong_job(job) == []`, `anh is not None` và mọi `q in anh` cho `_con_song_dung_khoa(q, k) is False`. |
| `chot-handle-windows-toctou-va-loi-mo-handle` | `F-03` (đóng) | 0 | — | ĐÃ ĐÓNG | Quét `_khoa_danh_tinh`, `_con_song_dung_khoa`, `_giet_rieng`, `_song_windows`, `_con_song` (`.claude/dev/launcher.py:487-546`, `:789-858`). Một handle `0x101000` duy nhất, `use_last_error=True`, tách mã lỗi `87` khỏi mọi lỗi khác. |
| `ctypes-handle-windows-khong-khai-kieu-va-closehandle-gia` | `F-04` (đóng), `F-05` (đóng) | 0 | — | ĐÃ ĐÓNG | Quét toàn bộ lời gọi `ctypes` nhìn thấy trong gói ở `.claude/dev/launcher.py` (`:513-543`, `:743-784`, `:817-836`, `:945-1088`, `:1447-1508`, `:3130-3139`) và `.claude/dev/launcher_test.py` (`:15226-15246`, `:15340-15357`). |
| `dot-bien-tin-dung-gia` | `F-06` (đóng ở `ma/4`) | 0 | — | **ĐÃ ĐÓNG** | Quét toàn bộ chốt khẳng định của `t62`, `r927`, `r1252`, `r1803_*` (`.claude/dev/launcher_test.py:1351-1380`, `:15171-15403`, `:15603-15639`) và 7 cặp neo đột biến (`:17385-17396`, `:19930-19931`). Mọi chốt kiểm `_con_song_dung_khoa` trên Windows đều dùng so sánh định danh (`is True` / `is False` / `is None`). |
| `ca-test-dung-pid-gia-trung-pid-chinh` | `F-07` (đóng ở `ma/4`) | 0 | — | **ĐÃ ĐÓNG** | Quét toàn bộ PID giả trong các ca `r1803_*` (`.claude/dev/launcher_test.py:15250-15350`) đối chiếu với `ra.pop(os.getpid(), None)` (`.claude/dev/launcher.py:723`). `r1803_job_loi_va_me_da_thoat` dùng `os.getpid() + 1..3`, không thể trùng `os.getpid()`. |

- **Tổng hợp số lớp:** **8 lớp** (8 ĐÃ ĐÓNG, **0 lớp MỞ**).
- **Tổng hợp số finding mở trên `T`:** **0 finding** (**0 P0**, **0 P1**, **0 P2**, **0 P3**).

---

## Finding mới trên `T`

Không phát hiện finding mới nào trong phạm vi tĩnh của gói dữ liệu gửi kèm (`0 P0`, `0 P1`, `0 P2`, `0 P3`).

---

## Phân loại Windows theo `ADR-0060` M3 (đúng thứ tự, dừng ở bước đầu tiên khớp)

1. **Bước 1 (làn lưu trữ M8):** Không khớp — diff sửa mã trong `.claude/dev/**`, không phải PR lưu trữ thụ động.
2. **Bước 2 (`required`):** **KHỚP** — diff chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` (`.claude/dev/**`), thêm/sửa dòng chứa `platform.system`, `subprocess`, `encoding=`, `pathlib`, và đặc tả `ops/specs/wp1803-r3-g3.md` khai `windows: required`.

**Chốt phân loại Windows: `required` (dừng ở bước 2).**

---

## Giới hạn đánh giá tĩnh & phần chưa đo trên `T`

Do đây là review tĩnh độc lập từ gói dữ liệu gửi kèm (không chạy lệnh, không chạy test/đột biến, không truy cập toàn văn kho):
- **Không tự kết luận M3** và **không giả định đã chạy bất kỳ phép đo/test nào trên `T = b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32`**.
- Toàn bộ các mục sau hiện ở trạng thái **`KHÔNG ĐO ĐƯỢC` / phải chạy sau review**:
  1. **Nghiệm thu 1 (Windows `DESKTOP-T9R33P2`):** 20/20 ổn định cho `r1252`, `t62`, `r927` dưới cả môi trường harness venv (`H`) lẫn PATH đầy đủ (`F`), với `r927` kết thúc đúng nhánh `return` khớp nguyên văn.
  2. **Nghiệm thu 2 (Windows `H` & `F`):** Đột biến `effort_phuc_vu` (`["xhigh"]` → `["low"]`) phải làm `r927` đỏ với `TinHieuChotCa` của chính `r927`.
  3. **Nghiệm thu 3 (Linux + Windows):** Chạy thực tế toàn bộ đột biến (`r1803_*` trong `DOT_BIEN`/`DOT_BIEN_HARNESS` và đột biến bỏ ghi `snapshot_ket_qua` cho `r1252`, lưu ý trước đó trên `ef610814` ở `g2.json` ghi `snapshot-F: rc=0` nên Dispatcher cần xác minh lại mỏ neo đột biến này trên `T`).
  4. **Nghiệm thu 4:** Toàn bộ `launcher_test` không hồi quy trên Ubuntu CI và Windows `DESKTOP-T9R33P2` (kèm kết quả các ca khác dùng `_bin_python_gia`), `required_checks` trên head cuối, bare Ruff lint, và `full_mutant_audit` (`ADR-0060` M9).
  5. **Nghiệm thu 5 (Windows M3):** So sánh cặp `B` và `T` dựng trong một lệnh trên máy Windows của chủ kho (do Dispatcher chạy sau review).
  6. **Đoạn mã nằm ngoài trích dẫn gói:** Nhánh `finally:` đóng `job` sau dòng 3190 của `lenh_run` và thân `_pid_trong_job` sau dòng 1090 không có trong gói đầu vào nên chưa kiểm tĩnh trực tiếp (giữ nguyên lưu ý từ `ma/3`: đối chiếu xem nhánh `finally:` sau dòng 3190 có dùng `_api_job()` thay vì `ctypes.windll.kernel32.CloseHandle` không khai kiểu hay không khi kiểm trên Windows).

---

KET_LUAN: approve

**Lý do:** Cả 2 finding P3 còn mở từ lượt `ma/3` (`F-06` lớp `dot-bien-tin-dung-gia` tại `.claude/dev/launcher_test.py:15279,15284` và `F-07` lớp `ca-test-dung-pid-gia-trung-pid-chinh` tại `.claude/dev/launcher_test.py:15292-15305`) đều đã được xác minh độc lập là **ĐÃ VÁ THẬT** theo đúng gốc lớp trên `T = b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32` (`|F|/|U| = 2/2 = 100%`), không phát sinh lỗi mới và không còn finding nào mở (**0 P0, 0 P1, 0 P2, 0 P3** — đạt trọn ngưỡng `ADR-0060` M1 mà không cần miễn P3). Diff `B..T` (`+441/-39`) nằm gọn trong `effective_write_set` và đúng phạm vi `t62`, `r927`, `r1252`. Phân loại Windows là `required`; mọi phép đo động (nghiệm thu Windows 1–5, CI bắt buộc, `full_mutant_audit` và Windows M3) vẫn chưa chạy và cần được thực hiện trên đúng SHA `b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32` sau lượt review tĩnh này.
