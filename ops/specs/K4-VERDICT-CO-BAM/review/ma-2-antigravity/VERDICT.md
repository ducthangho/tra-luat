VERDICT: approve

# Review mã lượt 2 — `K4-VERDICT-CO-BAM` r4 (Issue #1695)

## Định danh, preflight & môi trường đo
- **SHA ứng viên đã review:** `97ae54053d63cae18ed168fe0e240a3081c1b270` (tree `2ac1c39e2d388f62ea34859399452beed18e8a35`), checkout detached chỉ đọc tại `cay-kho/`.
- **SHA nền:** `a47f405c179941db9352d275d7a93589bb8bdc48` (`that/master`). SHA ứng viên lượt 1: `71de0726773454e6c6e9c6e46bc39f8de228171c` (`VERDICT_MA_1.md`, `ma-1.json`).
- **Kích thước diff (`git diff --numstat a47f405c..97ae5405`):** 4 tệp khớp đúng `effective_write_set` (`write_set_hash` tự tính: `94208798226e277b07df2f84461822c1557c676e44303d20af9871f48cc6c18b`, khớp `LEASE.yaml`), **+450 / −9** (`.claude/dev/launcher.py` +80/−0; `.claude/dev/launcher_test.py` +189/−0; `.claude/dev/packet_loop.py` +34/−8; `.claude/dev/packet_loop_test.py` +147/−1). Hợp lệ đúng ngưỡng trần `ADR-0053` (≤ 6 tệp / ≤ 450 dòng thêm; đã tự kiểm cả 3 phép đo hiệu lực của `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` trên `cay-kho/`: `is-shallow-repository == false`, `cat-file -e L:...` rc 0, `L^1:...` vắng, `L` thuộc `rev-list --first-parent that/master`). **Lưu ý trần dòng:** diff đang chạm đúng **450/450** dòng thêm (không còn dư dòng nếu muốn sửa thêm mà không gom gọn test).
- **Đặc tả đóng băng:** `SPEC.md` (r4, thu hẹp), `sha256sum`: `44c80cb7c0627d055f4df2e4725b04134f557f751163354d8d51b4a1f4e9caa8` (khớp `LEASE.yaml` `spec_hash` / `spec_sha256_required`).
- **Lease:** `k4-verdict-co-bam-r4-g1-claude` (`review_class: sensitive`, `windows: required`, `base_sha: a47f405c179941db9352d275d7a93589bb8bdc48`).
- **Thời điểm & môi trường đo:** `2026-12-19T19:02:45Z`, Linux (`uid=0`), Python `3.13.18`, Ruff `0.16.9`, chỉ đọc trên `cay-kho/` (`PYTHONDONTWRITEBYTECODE=1`, `python3 -B`, không gọi mạng; mọi bản sao thử nghiệm đặt ngoài `cay-kho/`, `git status --porcelain --ignored` sạch trước và sau đo).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine/local` (độc lập với executor `claude` / `claude_code`).
- **Phân loại Windows (`ADR-0060` M3, theo đúng thứ tự, dừng ở bước đầu tiên khớp):**
  1. Bước 1 (PR làn lưu trữ M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): **không khớp** (diff sửa 4 tệp mã `.claude/dev/*.py`).
  2. Bước 2 (`required` khi diff chạm `.claude/dev/**`, hoặc thêm/sửa dòng chứa `encoding=`/`subprocess`/… trong `*.py`, hoặc đặc tả khai `windows: required`): **khớp cả ba điều kiện** (4 tệp `.claude/dev/**`; thêm dòng chứa `encoding=` và `subprocess` trong `.claude/dev/launcher_test.py`; `SPEC.md:7` khai `windows: required`).
  ⇒ **Chốt: `windows: required`** (dừng ở bước 2; máy kiểm `packet_loop._phan_loai_windows(...) == "required"`). Lượt Windows M3 trên máy chủ kho chưa chạy.
- **Tái kiểm tra P3 `S12` của `VERDICT_DAC_TA_4.md` ("S12 vá khi thi công") trên `97ae54053`:** **`ĐÃ VÁ THẬT`** và còn nguyên vẹn sau lượt vá 2:
  - `launcher.py:2989-2998`: mở `dfd_kq` TRƯỚC `dfd_luot` (3002), nhánh ghim lỗi cập nhật `ket_thuc_utc=_bay_gio().isoformat()` (2994) và `**_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)` (2995), đóng `f_out`/`f_err` rồi ném `Chan(MA_THAM_SO, …)`.
  - `launcher_test.py:17098-17104`: ca `ghim` trong `r1695_ket_thuc_som` chạy kèm `chup=True`, khẳng định `so.get("ket_thuc_utc")` và `so.get("snapshot_truoc_sha256")`; đột biến `r1695_ghim_bo_moc_chup` (`17153-17155`) giết 1/1 trên cả Linux lẫn bản mô phỏng Windows.
- **Tổng hợp kết luận:** **`approve`** — cả **4 finding P2 lượt 1 (`M01`–`M04`) đều `ĐÃ VÁ THẬT`**, đóng trọn 2 lớp P2; riêng **`M05` (P3, `ro-ri-fd-ghim-ket-qua-khi-ngoai-le`) là `VÁ HỜ`** và mang sang lượt 2 ở mức **P3**. Hiện còn **1 finding mở (`0 P0`, `0 P1`, `0 P2`, `1 P3`) thuộc 1 lớp P3 mở** ⇒ đạt điều kiện `approve` theo `ADR-0060` M1 và `ADR-0068` (0 P0–P2 mở; trước khi merge cần chủ kho miễn `M05` theo `ADR-0060` M1 — `mien_p3: 97ae54053d63cae18ed168fe0e240a3081c1b270 offline:M05` — hoặc đóng có bằng chứng ở lượt vá sau).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`M01`–`M05`)

| ID lượt 1 | `class_slug` (giữ lượt 1) | Nhãn | Bằng chứng tự đo trên `97ae54053` |
|---|---|---|---|
| `M01` | `tuong-thich-windows-ca-va-dot-bien-launcher` | **`ĐÃ VÁ THẬT`** | `launcher_test.py:17006` đã thêm `newline='\n'` vào `open(sys.argv[1],'w',encoding='utf-8',newline='\n')` trong `r1695_bam_dung`; mọi lời gọi `open(...,'w')` còn lại trong `r1695_*` (`17018`, `17031`, `17047`, `17053`) chỉ ghi chuỗi ASCII một dòng (`'x'`, `'cu'`) không `\n` và không so sha/byte, còn `r1695_chup_workspace` dùng `'wb'`. Ngoài finding: ca FIFO (`17039`) đã bổ sung `encoding="utf-8", errors="replace"`. Tự đo: `--lap-ca r1695_bam_dung` và `--lap-ca r1122_con_python_giai_ma_utf8` đều `1/1 qua` (`rc=0`); trên bản mô phỏng Windows (`LA_WINDOWS=True`, `_CO_DIR_FD=False`, ép `newline='\r\n'` cho `open(sys.argv[1],'w')` không khai `newline`), `r1695_bam_dung` trả `('qua', 'r1695_bam_dung')` và 5/5 đột biến nhắm nó (`r1695_duong_dan_tuong_doi`, `r1695_bam_truoc_cho_cay`, `r1695_bam_ten_tep`, `r1695_dem_ky_tu`, `r1695_doi_ma_thoat`) giết `OK` (0 neutral đỏ). |
| `M02` | `tuong-thich-windows-ca-va-dot-bien-launcher` | **`ĐÃ VÁ THẬT`** | 6 đột biến đặc thù `dir_fd`/POSIX hoặc tương đương trên Windows (`r1695_theo_symlink`, `r1695_bo_s_isreg`, `r1695_ton_tai_truoc_symlink`, `r1695_bo_nonblock`, `r1695_mo_theo_duong_dan`, `r1695_dung_lai_fd_chup`) đã gắn thẻ `("posix", <lý do>)` trong `DOT_BIEN` (`17139-17144`, `17156`; tổng toàn `DOT_BIEN` chỉ 14/900 đột biến mang thẻ `posix`, rất xa ngưỡng sàn 70% của `_dot_bien_du_san`). `r1695_phan_loai` (`17061-17065`) đã bổ sung gọi trực tiếp `m._doc_ket_qua(d, None, dt)` cho 4 nhánh (`co`, danh tính lệch `(0,0,"khac")` ⇒ `khong_hop_le`, thư mục ⇒ `khong_hop_le`, vắng ⇒ `vang`), phủ dòng `1272-1280` trên cả Linux lẫn Windows và giết `r1695_bo_danh_tinh` dù A10 chặn `os.rename`. Tự đo: Linux `24/24` đột biến `r1695_*` `OK` (`hong=0, khong_do=0`); bản mô phỏng Windows (`LA_WINDOWS=True`, `_CO_DIR_FD=False`, tắt `mkfifo`, A10 `PermissionError` ở `os.rename`, `PermissionError` khi `os.open` thư mục): `5/5` ca `r1695_*` qua, `18/18` đột biến đo được `OK` (gồm `r1695_bo_danh_tinh`), `6/24` `KHONG DO DUOC` có lý do, `hong=0`; đột biến tự tạo `CM4` (bỏ `S_ISREG(st_l)`) bị `r1695_phan_loai` giết trên mô phỏng Windows. |
| `M03` | `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | **`ĐÃ VÁ THẬT`** | `packet_loop_test.py` đã bổ sung trọn `C6` (`_K4V_C6` dạng stdout JSON một dòng #1774 ở `9672`, ca `cong_c_k4v_c6_json` ở `9678` không `--offline-ket-qua` đòi `rc=12` K4 đỏ bằng `ChotB4`, đột biến `k4v_c6_chua_chuoi` ở `9726`) và vế thứ hai của `C2` trong `_k4v_doc_mot_lan` (`9641-9660`: `mock.patch.object(Path, "read_bytes")` trả nội dung gốc ở lần 1 và `b"{}"` từ lần 2 trở đi). Tự đo: `packet_loop_test` thu hẹp `47/47` ca qua, `33/33` đột biến giết đúng ca đích bằng `ChotB4` (gồm `k4v_c6_chua_chuoi` và `k4v_doc_lai`); đột biến tự tạo `PL_CM1` (nới dòng cuối với `"\\nKET_LUAN: approve" in dong[-1]`, từng sống sót lượt 1) bị `cong_c_k4v_c6_json` giết; `PL_CM3` (đọc lần 1 băm, lần 2 parse JSON) bị `cong_c_k4v_doc_mot_lan` giết; `PL_CM4` xác nhận trên `k4v_doc_lai` bản thân lần đọc 2 trả `b"{}"` làm `rc` đổi từ `0` sang `12` (không chỉ dựa vào bộ đếm `len(dem)==2`). |
| `M04` | `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | **`ĐÃ VÁ THẬT`** | `r1695_ket_thuc_som` (`launcher_test.py:17076-17090`) đã sửa `du_khoa` khẳng định đường tuyệt đối trong đúng `<short_id>/ket-qua.json`, sửa ca `"prompt"` truyền `--prompt-file` + `--expected-prompt-sha256` và sửa nội dung tệp trong `m.chay_cac_probe` rồi khẳng định `kq.ma == m.MA_PROMPT`; sửa `r1695_bo_thoat_ghim` (`17149`) sang nuốt `OSError` và sinh con thật; bổ sung `r1695_ghim_loi_dir_fd_none` (`17150-17151`). Tự đo: `r1695_ket_thuc_som` qua `1/1` trên Linux và mô phỏng Windows; đột biến tự tạo `CM1` (bỏ điền 4 khoá riêng khi có `prompt_sha256`, từng sống sót lượt 1) nay bị `r1695_ket_thuc_som` giết; `r1695_bo_thoat_ghim` và `r1695_ghim_loi_dir_fd_none` đều `OK` giết `1/1` trên cả Linux lẫn mô phỏng Windows; đột biến tự tạo `CM5` (`if dfd is not None or _CO_DIR_FD` không nuốt lỗi ghim) bị `r1695_phan_loai` giết trên Linux. |
| `M05` | `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` | **`VÁ HỜ`** | `launcher.py:1240-1246` bọc `dfd_kq` bằng `_FdGhim(int)` tự đóng qua `__del__`, đồng thời xoá lời gọi `os.close(dfd_kq)` tường minh ở khối `except (OSError, ValueError)` của `_phong` (`3020`). Dù giải quyết được rò vĩnh viễn sau khi ngoại lệ bị hủy hoàn toàn (CPython refcount về 0 ⇒ `open_after_del=[False]`), nó **không đóng tất định** khi `lenh_run` thoát bằng ngoại lệ vì `__traceback__` của ngoại lệ giữ sống khung ngăn xếp `lenh_run` chứa biến cục bộ `dfd_kq`. Tự đo (`probe_luot2.py` Probe 1): **(1B)** lỗi `OSError` ở `_phong` kèm `chup=True` ⇒ `dfd_luot` đóng ngay (`False`), còn `dfd_kq` **vẫn mở (`True`)** trong khối `except` và suốt lúc giữ đối tượng ngoại lệ (thụt lùi so với lượt 1 vốn đóng `dfd_kq` tường minh trước `raise Chan`); **(1C)** ngay cả `except m.Chan:` không gán `as e` ⇒ trong khối `except`, `dfd_kq` vẫn mở (`True`); **(1D)** `KeyboardInterrupt` trong `_doc_ket_qua` và **(1E)** `OSError` ở `_ghi_so` lần 2 ⇒ `open_inside=[True]`, `open_while_held=[True]`; **(1F)** `_r1695_trong` (hàm chính `launcher_test.py` dùng) trả `(Chan, so)` khi `_phong` lỗi ⇒ sau khi `_r1695_trong` trả về, `dfd_kq` **vẫn mở (`True`)** cho tới khi `del kq`; và `CM6` (xoá `dfd_kq.dong()`) sống sót `5/5` ca `r1695_*`. Vẫn giữ mức **P3**. |

---

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | — | 0 | `dong` |
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | — | 0 | `dong` |
| `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` | P3 | 1 (`M05`) | `mo` |

---

## Đối chiếu §7 (mục tiêu 1–4) & §8 (B1–B6, C1–C7, G1)

| Mục / Tiêu chí | Đối chiếu mã & ca trên `97ae54053` | Trạng thái |
|---|---|---|
| §7.1 (1a) | Bật đúng khi có `{KET_QUA_FILE}`, thay mọi chỗ trong mọi đối số bằng `<thu_muc>/ket-qua.json` tuyệt đối, 4 khoá vào `ban_ghi` lúc thay, ghim `dfd_kq` riêng trước `dfd_luot`, ghim lỗi đúng `hong`/`ly_do_dung`/`ket_thuc_utc`/`_khoa_chup_som(..., chup_truoc)`/`MA_THAM_SO` (S12 giữ nguyên), không `os.open(..., dir_fd=None)` | Đạt |
| §7.1 (1b) | Đọc 1 luồng `_doc_fd_tron` sau `_cho_cay_chet_truoc_bam`; nhánh `dir_fd` dùng `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK`, `lstat` trước khi báo `khong_doc_duoc`, `fstat S_ISREG`; nhánh không `dir_fd` kiểm `_danh_tinh`, `lstat S_ISREG` + `FILE_ATTRIBUTE_REPARSE_POINT`, `os.open(..., O_BINARY)`, so `(st_dev, st_ino)` và `fstat S_ISREG`; refactor gộp `except FileNotFoundError` ở `1285-1286` đã đo sạch mọi nhánh biên (Probe 2) | Đạt (nhánh Windows thật chờ M3) |
| §7.1 (1c) | `ma_thoat` giữ nguyên, `OSError` đọc tệp không ném ra ngoài; nhưng dựa vào `_FdGhim.__del__` thay vì đóng tất định trên đường ngoại lệ (`_phong` lỗi, `_doc_ket_qua` ngắt, `_ghi_so` lỗi) khiến `dfd_kq` còn mở suốt thời gian ngoại lệ/traceback sống (`M05`, P3) | Lệch nhẹ (`M05`, P3) |
| §7.1 (1d), (1e) | Không chỗ giữ ⇒ 0 khoá `ket_qua_*`; mọi `_ghi_so` sau lúc điền bản ghi giữ 4 khoá `khong_chay`; probe lỗi `e.probe` và `chay_cac_chot` không có 4 khoá; không thêm chốt vị trí | Đạt |
| §8 B1 | `r1695_thay_moi_vi_tri` + 5 đột biến: qua 1/1, giết 5/5 trên Linux và mô phỏng Windows | Đạt |
| §8 B2 & B4 | `r1695_bam_dung` (gộp B4 để giữ trần 450/450 dòng `ADR-0053`, giữ đủ cả 2 vế `(3, "co")` và `(0, "vang")` cùng đột biến `r1695_doi_ma_thoat`, đã thêm `newline='\n'`) + 4 đột biến B2/B4 (+ `r1695_duong_dan_tuong_doi`): qua 1/1, giết sạch trên Linux và mô phỏng Windows | Đạt |
| §8 B3 | `r1695_phan_loai` (đã thêm `encoding`/`errors` ở ca FIFO và gọi thẳng nhánh `dfd=None` cho `co`/`danh_tinh`/`thu_muc`/`vang`) + 7 đột biến (5 mang thẻ `posix` hợp lệ): Linux 7/7 OK; mô phỏng Windows 2/2 đo được OK (`r1695_bo_danh_tinh`, `r1695_khong_bat_oserror`), 5 `posix` bỏ qua có lý do | Đạt |
| §8 B5 | `r1695_ket_thuc_som` (đã sửa đường `prompt` đổi sang `MA_PROMPT` + `du_khoa` tuyệt đối đúng `<short_id>/ket-qua.json` + S12) + 6 đột biến (`r1695_luon_ghi_khoa`, `r1695_bo_dien_khoa`, `r1695_bo_thoat_ghim`, `r1695_ghim_loi_dir_fd_none`, `r1695_doi_ly_do_ghim`, `r1695_ghim_bo_moc_chup`): qua 1/1, giết 6/6 trên Linux và mô phỏng Windows | Đạt |
| §8 B6 | `r1695_chup_workspace` + 2 đột biến (`r1695_dung_lai_fd_chup` mang thẻ `posix`, `r1695_tep_trong_workspace`): qua 1/1, Linux giết 2/2, mô phỏng Windows 1/1 đo được OK + 1 `posix` bỏ qua có lý do | Đạt |
| §7.3 (3a)–(3g) | `packet_loop.py` không đổi so với lượt 1 (`k4()` `3926-3964`, `MIỄN-HỆ-QUẢ` `4077-4078`, parser `--offline-ket-qua` `7967-7968`); đã đo độc lập lại toàn bộ 13 ca biên K4/K5: đạt cả 7 vế | Đạt |
| §7.4 & §8 C1–C7 | `ChotB4` tiền tố `"cong_c_k4v_"` (`9261`); giữ 3 ca `cong_c_k4_*` và 2 đột biến `c1106_k4_*`; đã bổ sung đủ `C6` (`cong_c_k4v_c6_json` + `k4v_c6_chua_chuoi`) và vế tráo lần đọc 2 của `C2` (`_k4v_doc_mot_lan`); thu hẹp 47/47 ca qua, 33/33 đột biến giết sạch bằng `ChotB4` (0 tín dụng giả) | Đạt |
| §8 G1 | Ruff F delta = 0 trên cả 4 tệp; `doctrine-scan` sạch (12 tệp, 0 chỗ chép); `r1122_con_python_giai_ma_utf8` qua 1/1; thu hẹp `r1695_*` 5/5 + 24/24 trên Linux; thu hẹp `packet_loop_test` 47/47 + 33/33 (ghi chú: lời khai executor nêu "34/34" do bộ lọc bắt thêm 1 đột biến ngoài phạm vi K4 là `kg_k40_bo_break`, còn đúng tiền tố `k4v_` + `c1106_k4` có 33 đột biến: 31 `k4v_` + 2 `c1106_k4*`). Trọn suite đầy đủ chưa chạy ở lượt review này (xem *Không đo được*) | Đo từng phần |

---

## Chi tiết từng finding còn mở

### `M05` · P3 · `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` *(mang sang từ lượt 1 — `VÁ HỜ`)*
- **Tệp:dòng:** `.claude/dev/launcher.py:1240-1246`, `2989`, `3014-3023`, `3213-3216`
- **Cơ chế:** Để vá `M05` mà không tăng thụt lề 220 dòng của `lenh_run` (sẽ chạm trần 450 dòng `ADR-0053`), lượt 2 đổi `dfd_kq` thành `_FdGhim(int)` đóng qua `__del__` (`1240-1246`), giữ `dfd_kq.dong()` ở đường bình thường (`3216`) và **xoá** `os.close(dfd_kq)` tường minh khỏi nhánh `except (OSError, ValueError)` của `_phong` (`3020`). Khi `lenh_run` thoát bằng ngoại lệ — kể cả ngoại lệ điều khiển bình thường `Chan(MA_THAM_SO, ...)` khi `_phong` lỗi, hay `KeyboardInterrupt` trong `_doc_ket_qua`, hay `OSError` ở `_ghi_so` lần 2 — đối tượng `__traceback__` của ngoại lệ giữ sống khung ngăn xếp `lenh_run`, và khung ấy giữ tham chiếu tới biến cục bộ `dfd_kq`. Hệ quả là `_FdGhim.__del__` **không chạy** khi `lenh_run` kết thúc:
  1. Suốt thân bất kỳ khối `except` nào ở phía gọi (kể cả `except m.Chan:` không gán `as e`, vì `sys.exc_info()` giữ traceback), `dfd_kq` vẫn mở;
  2. Khi phía gọi lưu/trả ngoại lệ (như chính `_r1695_trong` trong `launcher_test.py:16982-16983` làm `kq = e; return kq, so`), `dfd_kq` vẫn giữ fd mở sau khi hàm gọi đã trả về, chỉ đóng khi `kq` bị huỷ và GC thu hồi;
  3. Trên nhánh `_phong` lỗi, đây là thụt lùi về tính tất định so với lượt 1 (lượt 1 đóng `dfd_kq` ngay cạnh `dfd_luot` trước khi `raise Chan`, còn lượt 2 chỉ đóng `dfd_luot` ngay và để `dfd_kq` mở theo vòng đời ngoại lệ). Ngoài ra chưa có khẳng định nào trong `launcher_test.py` khoá việc đóng `dfd_kq` (`CM6` xoá `dfd_kq.dong()` sống sót 5/5 ca `r1695_*`).
  - Giữ mức **P3** (không chặn `approve`): khi chạy CLI bình thường hoặc trong vòng lặp bắt-rồi-bỏ ngoại lệ trên CPython, fd cuối cùng vẫn được đóng (khi tiến trình thoát hoặc khi ngoại lệ ra khỏi phạm vi), không gây rò vĩnh viễn trong vòng lặp `except: pass`, không ảnh hưởng tính đúng đắn hay an ninh của `ket_qua_sha256` và cổng K4/K5.
- **Phép đo:**
  - Lệnh: `PYTHONDONTWRITEBYTECODE=1 python3 -B /root/.gemini/antigravity-cli/brain/8cf5316a-d3b6-448d-a15d-9ce68cfbc4fe/scratch/probe_luot2.py` (Probe 1A–1F bọc `m._mo_thu_muc_luot` ghi lại số fd rồi kiểm `os.fstat(fd)`, và Probe 4 `CM6`).
  - Kết quả (`rc=0`):
    - `1A normal run: rc=0, fds=[(5, False)], open_after_return=[False]` (`O_CLOEXEC` đạt, đường bình thường đóng ngay).
    - `1B _phong OSError (chup=True -> fds=[dfd_kq, dfd_luot]=[5, 7]): open_inside_except=[True, False], open_while_caught_held=[True, False], open_after_del_caught=[False, False]` (`dfd_luot` đóng ngay, `dfd_kq` còn mở suốt thời gian giữ `e`).
    - `1C _phong OSError (bare 'except Chan:'): fds=[5], open_inside=[True], open_after=[False]`.
    - `1D KI in _doc_ket_qua: fds=[5], open_inside=[True], open_while_held=[True], open_after_del=[False]`.
    - `1E OSError in 2nd _ghi_so: fds=[5], open_inside=[True], open_while_held=[True], open_after_del=[False]`.
    - `1F _r1695_trong on _phong OSError: type(kq)=Chan, fds=[5], STILL_OPEN_AFTER_RETURN=[True]`, `after del kq: open=[False]`.
    - `CM6_drop_dfd_kq_dong`: `killed=[]` (5/5 ca `r1695_*` trả `'qua'`).
- **Đề xuất vá theo lớp (`ro-ri-fd-ghim-ket-qua-khi-ngoai-le`):**
  - **Vá ở đâu:** `.claude/dev/launcher.py:3020` và `3213-3216` (nếu muốn vá mà không phình diff); hoặc gói toàn bộ vòng đời sau khi mở `dfd_kq` trong một khối `try ... finally` / trợ hàm ở packet kế nhiệm (hoặc chủ kho miễn P3 `M05` theo `ADR-0060` M1 cho SHA này rồi xử lý sau).
  - **Vá thế nào:** Tối thiểu giữ `_FdGhim` làm lưới an toàn cho các ngoại lệ bất ngờ ở đoạn giữa (không phải đổi thụt lề 220 dòng), **đồng thời** khôi phục đóng tường minh `if dfd_kq is not None: dfd_kq.dong()` trong nhánh `except (OSError, ValueError)` của `_phong` (`3020`, để khớp `dfd_luot` và đường thoát sớm `(1d)`) và bọc `try: ban_ghi.update(_doc_ket_qua(...)) finally: if dfd_kq is not None: dfd_kq.dong()` ở `3214-3216` (+3 dòng, cần nén bớt 3 dòng trong `launcher_test.py` nếu muốn ở trong trần 450/450). Về dài hạn (packet sau, không vướng trần 450 dòng), tách phần chạy sau khi mở `dfd_kq` sang một `contextlib.ExitStack` hoặc trợ hàm `try ... finally` đóng mọi fd (`dfd_kq`, `dfd_luot`, `f_out`, `f_err`) tất định ở đúng một chỗ.
  - **Ca test khoá nó:** Trong `r1695_ket_thuc_som` đường `_phong` lỗi (và một ca tiêm `KeyboardInterrupt` vào `_doc_ket_qua`), bọc `_mo_thu_muc_luot` lấy `fd` rồi khẳng định `os.fstat(fd)` ném `OSError(EBADF)` **ngay khi `_r1695_trong` trả về (trước khi huỷ `kq`)**.
  - **Bản vá có thể đẻ ra gì:** Diff hiện đã đúng `450/450` dòng thêm (`ADR-0053`, không `nang_tran` theo `ADR-0069`); thêm dòng vá mà không nén lại test sẽ vượt trần 450 dòng và làm hỏng kiểm tra kích thước. Nếu chọn không vá thêm ở packet này, chủ kho chỉ cần đăng dòng `mien_p3: 97ae54053d63cae18ed168fe0e240a3081c1b270 offline:M05` theo `ADR-0060` M1.

---

## Đã kiểm và sạch

### 1. Bằng chứng thực thi đã đo độc lập (không nhận lời khai)
| Phép đo | Lệnh (tóm tắt) | Mã thoát | Kết quả dương (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| Preflight SHA, tree, SPEC băm, `write_set_hash`, `numstat`, hiệu lực `ADR-0053` | `git rev-parse HEAD HEAD^{tree} that/master`, `sha256sum SPEC.md`, `git diff --numstat a47f405c..97ae5405`, `git cat-file -e`/`rev-list --first-parent` cho `ADR-0053@8ab10079…` | 0 | HEAD `97ae5405…`, tree `2ac1c39e…`, base `a47f405c…`, SPEC sha256 khớp, `write_set_hash` khớp, 4 tệp `+450/−9` (≤ 6 tệp, ≤ 450 dòng thêm), `ADR-0053` hiệu lực đạt 3/3, worktree `cay-kho/` sạch trước và sau đo |
| 5 ca `r1695_*` + `r1122_con_python_giai_ma_utf8` + 3 ca hồi quy `r1252_*` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/launcher_test.py --lap-ca <ten> --lan 1` (9 lệnh) | 0 (9/9) | **9/9 passed**, 0 failed, 0 skipped, 0 not_run (`r1695_thay_moi_vi_tri`, `r1695_bam_dung`, `r1695_phan_loai`, `r1695_ket_thuc_som`, `r1695_chup_workspace`, `r1122_con_python_giai_ma_utf8`, `r1252_mo_thu_muc_luot_dung_mot_lan`, `r1252_ket_thuc_som_du_khoa`, `r1252_doi_to_tien_thu_muc_luot`) |
| 24 đột biến `r1695_*` của `launcher_test` (Linux) | Nạp `launcher_test`, lọc `DOT_BIEN` theo tiền tố `r1695_`, làm rỗng `DOT_BIEN_HOOK`/`DOT_BIEN_HARNESS`, gọi `chay_dot_bien()` | 0 | **24/24 passed** (`hong=0`, `khong_do=0`; 6 mang thẻ `posix`, tổng toàn `DOT_BIEN` chỉ 14/900 mang thẻ `posix`), mọi đột biến giết đúng ca đích bằng `TinHieuChotCa` |
| Mô phỏng Windows cho 5 ca & 24 đột biến `r1695_*` (bản sao ngoài `cay-kho/`) | Bản sao đặt `LA_WINDOWS=True`, `_CO_DIR_FD=False`, tắt `mkfifo`, giả lập A10 `PermissionError` ở `os.rename`, `PermissionError` khi `os.open` thư mục, CRLF mặc định cho `open(sys.argv[1],'w')` | 0 | **5/5 ca passed**, **18/18 đột biến đo được passed** (`hong=0`), **6/24 skipped có thẻ `posix`** (`khong_do=6`), 0 failed; đột biến tự tạo `CM4` (bỏ `S_ISREG(st_l)`) bị `r1695_phan_loai` giết |
| `packet_loop_test` thu hẹp (`cong_c_k4*` + 5 ca hồi quy) & đột biến (`k4v_*`, `c1106_k4*`) | Nạp `packet_loop_test`, lọc `CASES` (47 ca gồm 42 `cong_c_k4*`, `cong_c_merge_du`, `r1187_cli_human`, `r1187_cli_conflict`, `mc_mien_k4`, `mc_bang_phu_thuoc`) và `MUTANTS` (33 đột biến: 31 `k4v_*` + 2 `c1106_k4*`), gọi `_legacy_main()` | 1 *(chỉ do AC 18 khi lọc `MUTANTS`, tạo tác đã biết)* | **47/47 ca passed** (`BỎ QUA: 0`), **33/33 đột biến passed** (giết đúng ca đích bằng `ChotB4`, 3 đối chứng khác họ còn sống, 0 tín dụng giả), 0 failed |
| Ruff `--select F` (JSON exact count, delta so nền `a47f405c`) | `ruff check --select F --no-cache --output-format json <file>` vs `git show a47f405c:<file> \| ruff check --select F ... -` | 0 | Delta = **0** trên cả 4 tệp (`launcher.py` 0→0, `launcher_test.py` 5→5, `packet_loop.py` 3→3, `packet_loop_test.py` 13→13) |
| `doctrine-scan` | `python3 -B cay-kho/.claude/dev/packet_loop.py doctrine-scan --root cay-kho` | 0 | `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine` |
| Phân loại Windows M3 máy kiểm | `packet_loop._phan_loai_windows(cay-kho, base, head, SPEC.md)` | 0 | `required` |
| Phản chứng biên `_doc_ket_qua` (Probe 2) | `python3 -B probe_luot2.py` (cả `dir_fd` lẫn `dfd=None`) | 0 | Tệp UTF-8 (22B), rỗng (0B), nhị phân có byte NUL (3B) ⇒ `co` khớp sha/byte; vắng ⇒ `vang`; thư mục, symlink thường, symlink treo, FIFO (không treo), Unix domain socket, reparse point giả lập, lệch `(st_dev, st_ino)` giả lập, `danh_tinh_truoc=None` ⇒ `khong_hop_le`; `PermissionError` mở tệp thường ở cả hai nhánh ⇒ `khong_doc_duoc`; `os.get_inheritable(dfd_kq) == False` (`O_CLOEXEC`) |
| Phản chứng biên K4/K5 (13 ca biên) | Gọi `_c1106` trên `cay-kho/.claude/dev/packet_loop.py` | 0 | 11/11 ca lỗi đều fail-closed `rc=12` (`lease` thiếu `packet_id`; `id` P3 chứa `\n`/`:`/chữ số Unicode `٠٧`; `findings` trộn `id` P3 hợp lệ + sai mẫu vẫn báo K5 `offline:F07`; thiếu `--offline-run-json` nhưng có `--offline-ket-qua` hợp lệ vẫn báo K5 `offline:F07`; `run.json` là `[]`; `--offline-stdout ""` kèm `--offline-ket-qua` hợp lệ; `Infinity`/`-Infinity`; đường người hợp lệ kèm `--offline-run-json` đứng một mình); 2/2 ca miễn đạt `rc=0` (`MIỄN-THỪA K4` khi K4 đạt không in `MIỄN-HỆ-QUẢ`; miễn đồng thời K3+K4 in đủ cả hai dòng `MIỄN-HỆ-QUẢ K5`) |
| Đột biến tự tạo (Probe 4) | `python3 -B probe_luot2.py` trên bản sao ngoài `cay-kho/` | 0 | Giết sạch: `CM1` (bỏ 4 khoá khi có `prompt_sha256`), `CM4` (bỏ `S_ISREG(st_l)` trên mô phỏng Windows), `CM5` (`dir_fd=None` trên Linux), `PL_CM1` (C6 `"\\nKET_LUAN: approve"`), `PL_CM2` (`re.match` thay `re.fullmatch`), `PL_CM3` (đọc ngược 2 lần), `PL_CM4` (lần đọc 2 trả `b"{}"` tự làm `rc=12`). Ghi nhận không có mock trong suite (theo `SPEC.md` §14): `CM2` (`FILE_ATTRIBUTE_REPARSE_POINT`), `CM3` (`(st_dev, st_ino)`), và `CM6` (`M05`) |

### 2. Bất biến an ninh đã xác minh sạch trên mã
- **`launcher.py` `_doc_ket_qua` / `_doc_fd_tron` / `lenh_run`:** Không có đường nào để `run.json` ghi `ket_qua_trang_thai: "co"` với băm khác nội dung thực của `ket-qua.json` trong thư mục lượt đã ghim (trong mô hình tin cậy đã khai ở `SPEC.md` §14). `_cap_id` tạo thư mục lượt nguyên tử; `dfd_kq` mở `O_DIRECTORY | O_NOFOLLOW` (kèm `O_CLOEXEC`) TRƯỚC khi sinh con, tách hoàn toàn khỏi `dfd_luot` (bảo toàn `r1252_mo_thu_muc_luot_dung_mot_lan`); không gọi `os.open(..., dir_fd=None)`; phân loại `lstat`/`fstat` đứng trước nhánh `khong_doc_duoc`; `S12` giữ nguyên vẹn.
- **`packet_loop.py` `k4()` / `MIỄN-HỆ-QUẢ`:** Không có đường nào để K4 đạt khi chưa có bằng chứng approve hợp lệ cho đúng `packet_id` và `head` `H`; `_doc_json` đọc đúng một lần trên cùng mảng byte (cấm khoá trùng, `NaN`, `Infinity`, `-Infinity`); `_vl_noi_tai` ràng buộc chặt `verdict_lop.v1`, `loai == "ma"` (hệ quả từ `doi_tuong` 40 hex) và cấm `approve` còn lớp mở P0–P2; P3 được gom trước mọi kết luận đỏ của đường người hay đường stdout; cả hai đường đều phải đạt khi đưa song song; đường cũ (chỉ stdout) và đường người giữ nguyên hành vi; dòng `MIỄN-HỆ-QUẢ  K5` khớp nguyên văn §7 (3g).

---

## Không đo được
- **Thực thi thật trên Windows (`windows: required`, M3 và `launcher-windows.yml`):** Môi trường review là Linux (`uid=0`), lượt Windows M3 trên máy chủ kho chưa chạy (`not_run`). Chưa đo trực tiếp trên nhân Windows thật hành vi `os.lstat` với NTFS reparse point thật (`FILE_ATTRIBUTE_REPARSE_POINT`), `(st_dev, st_ino)` trên NTFS, `os.O_BINARY`, khóa thư mục A10 thật ở `os.rename`, và chạy trọn `launcher_test.py` + `launcher_test.py --dot-bien` + `packet_loop_test.py` trên Windows. (Các nhánh `reparse point` và `(st_dev, st_ino)` đã được xác minh qua giả lập ở Probe 2, không có mock riêng trong `launcher_test.py` — nhất quán với `SPEC.md` §14.)
- **Trọn bộ suite đầy đủ (`G1` toàn phần) và `full_mutant_audit` M9 (`G2`):** Lượt review này chỉ chạy tập thu hẹp theo phạm vi giao việc (5 ca `r1695_*` + `r1122` + 3 ca `r1252_*`, 24 đột biến `r1695_*`, 47 ca & 33 đột biến K4 của `packet_loop_test`, ruff F, `doctrine-scan`). Trọn `launcher_test.py`, trọn `launcher_test.py --dot-bien`, trọn `packet_loop_test.py` và workflow CI `ci-dot-bien-du.yml` là `not_run` trong phiên này (executor ghi đang chạy lúc bàn giao, chưa có số).
- **Quyền đọc tệp trên tài khoản POSIX không phải root:** Container review chạy với `uid=0`, không đo trực tiếp `chmod 0o000` ở mức nhân (đã đo nhánh `PermissionError` qua tiêm vào `os.open` và `_doc_fd_tron`).
- **Tài nguyên GitHub / mạng:** Không gọi mạng theo quy tắc review; không xác minh trạng thái PR/CI từ xa.

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Khớp nguyên văn tệp `out/ma-2.json` (đã xác minh qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/ma-2.json --truoc ma-1.json` ⇒ `rc=0`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "97ae54053d63cae18ed168fe0e240a3081c1b270",
  "luc": "2026-12-19T19:02:45Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "M05",
      "class_slug": "ro-ri-fd-ghim-ket-qua-khi-ngoai-le",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "ro-ri-fd-ghim-ket-qua-khi-ngoai-le",
      "finding_ids": [
        "M05"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M01",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "launcher_test.py:17006 đã thêm newline='\\n' vào open(sys.argv[1],'w',encoding='utf-8',newline='\\n') trong r1695_bam_dung; mọi lời gọi open(...,'w') khác trong r1695_* chỉ ghi chuỗi ASCII một dòng ('x', 'cu') không xuống dòng và không so sha/byte, còn r1695_chup_workspace ghi nhị phân 'wb'; ca FIFO (17039) cũng đã bổ sung encoding='utf-8', errors='replace'. Tự đo: --lap-ca r1695_bam_dung và r1122_con_python_giai_ma_utf8 đều qua 1/1 (rc=0); trên bản sao mô phỏng Windows (LA_WINDOWS=True, _CO_DIR_FD=False, ép newline='\\r\\n' cho open(...,'w') trần), r1695_bam_dung trả ('qua','r1695_bam_dung') và 5/5 đột biến nhắm nó (r1695_duong_dan_tuong_doi, r1695_bam_truoc_cho_cay, r1695_bam_ten_tep, r1695_dem_ky_tu, r1695_doi_ma_thoat) giết OK với 0 neutral đỏ."
    },
    {
      "finding_id_truoc": "M02",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "6 đột biến đặc thù POSIX/tương đương trên Windows (r1695_theo_symlink, r1695_bo_s_isreg, r1695_ton_tai_truoc_symlink, r1695_bo_nonblock, r1695_mo_theo_duong_dan, r1695_dung_lai_fd_chup) đã gắn thẻ ('posix', <lý do>) trong DOT_BIEN (17139-17144, 17156; tổng 14/900 đột biến mang thẻ posix, xa ngưỡng sàn 70% của _dot_bien_du_san). r1695_phan_loai (17061-17065) bổ sung gọi trực tiếp m._doc_ket_qua(d, None, dt) cho tệp thường ('co'), danh tính lệch (0,0,'khac') ('khong_hop_le'), thư mục ('khong_hop_le') và vắng ('vang'), phủ nhánh không dir_fd trên cả Linux lẫn Windows. Tự đo: Linux 24/24 đột biến r1695_* OK (hong=0, khong_do=0); bản mô phỏng Windows (LA_WINDOWS=True, _CO_DIR_FD=False, tắt mkfifo, A10 PermissionError ở os.rename, PermissionError khi os.open thư mục): 5/5 ca r1695_* qua, 18/18 đột biến đo được OK (gồm r1695_bo_danh_tinh giết 1/1), 6/24 KHONG DO DUOC có lý do, hong=0; đột biến tự tạo CM4 bỏ S_ISREG(st_l) bị r1695_phan_loai giết trên mô phỏng Windows."
    },
    {
      "finding_id_truoc": "M03",
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "packet_loop_test.py đã bổ sung đủ tiêu chí C6 (_K4V_C6 dạng stdout JSON một dòng #1774 ở 9672, ca cong_c_k4v_c6_json ở 9678 đòi rc=12 K4 đỏ không --offline-ket-qua, đột biến k4v_c6_chua_chuoi ở 9726) và vế thứ hai của C2 trong _k4v_doc_mot_lan (9641-9660: mock.patch.object(Path,'read_bytes') trả nội dung gốc lần 1 và b'{}' từ lần 2). Tự đo: packet_loop_test thu hẹp 47/47 ca qua, 33/33 đột biến giết đúng ca đích bằng ChotB4 (gồm k4v_c6_chua_chuoi và k4v_doc_lai); đột biến tự tạo PL_CM1 (lỏng dòng cuối với '\\\\nKET_LUAN: approve') bị cong_c_k4v_c6_json giết; PL_CM3 (đọc lần 1 băm, lần 2 parse JSON) bị cong_c_k4v_doc_mot_lan giết; PL_CM4 xác nhận trên k4v_doc_lai bản thân lần đọc 2 trả b'{}' làm rc đổi từ 0 sang 12 (không chỉ bắt nhờ bộ đếm len(dem)==2)."
    },
    {
      "finding_id_truoc": "M04",
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r1695_ket_thuc_som (launcher_test.py:17076-17090) đã sửa du_khoa kiểm đường tuyệt đối trong đúng thư mục short_id/ket-qua.json, sửa ca 'prompt' truyền --prompt-file + --expected-prompt-sha256 và đổi nội dung tệp trong m.chay_cac_probe rồi khẳng định kq.ma == m.MA_PROMPT; sửa r1695_bo_thoat_ghim (17149) nuốt OSError và sinh con; bổ sung r1695_ghim_loi_dir_fd_none (17150-17151). Tự đo: r1695_ket_thuc_som qua 1/1 trên Linux và mô phỏng Windows; đột biến tự tạo CM1 (bỏ điền 4 khoá riêng trên nhánh prompt_sha256, từng sống sót lượt 1) nay bị r1695_ket_thuc_som giết; r1695_bo_thoat_ghim và r1695_ghim_loi_dir_fd_none đều giết 1/1 trên cả Linux lẫn mô phỏng Windows; đột biến tự tạo CM5 (if dfd is not None or _CO_DIR_FD không nuốt lỗi ghim) bị r1695_phan_loai giết trên Linux."
    },
    {
      "finding_id_truoc": "M05",
      "class_slug": "ro-ri-fd-ghim-ket-qua-khi-ngoai-le",
      "nhan": "VÁ HỜ",
      "bang_chung": "launcher.py:1240-1246 bọc dfd_kq bằng _FdGhim(int) đóng qua __del__ và xoá lời gọi os.close(dfd_kq) tường minh trong khối except (OSError, ValueError) của _phong (3020). Cách này đóng được rò vĩnh viễn khi ngoại lệ bị bắt rồi hủy hẳn (Probe 1C/1D/1E: open_after_del=[False]), nhưng KHÔNG đóng tất định khi thoát lenh_run bằng ngoại lệ vì __traceback__ của ngoại lệ giữ sống khung ngăn xếp lenh_run cùng biến cục bộ dfd_kq. Tự đo trên 97ae54053 (probe_luot2.py Probe 1): (1B) lỗi OSError ở _phong kèm chup=True ⇒ dfd_luot đóng ngay [False] còn dfd_kq VẪN MỞ [True] trong khối except và suốt lúc giữ biến ngoại lệ (thụt lùi so với lượt 1 vốn đóng dfd_kq trước khi raise Chan); (1C) ngay cả bare 'except Chan:' không gán 'as e' ⇒ trong khối except dfd_kq VẪN MỞ [True]; (1D) KeyboardInterrupt trong _doc_ket_qua và (1E) OSError ở _ghi_so lần 2 ⇒ open_inside=[True], open_while_held=[True]; (1F) _r1695_trong trả về (Chan, so) khi _phong lỗi ⇒ sau khi _r1695_trong trả về, dfd_kq VẪN MỞ [True] cho tới khi del kq; và CM6 (xoá dfd_kq.dong()) sống sót 5/5 ca r1695_*. Vẫn giữ mức P3 (không mở lỗ an ninh hay hỏng cổng)."
    }
  ]
}
```
