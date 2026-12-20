VERDICT: request_changes

# Review mã lượt 3 — `K4-VERDICT-CO-BAM` r4 (Issue #1695)

## Định danh, preflight & môi trường đo
- **SHA ứng viên đã review:** `8d2b1970f6a050e2f8c7856c16cdc9e7b3dba9d8` (tree `c2cefbf3d5e0de2aa2d2b8d631603a99288d31d9`), checkout detached chỉ đọc tại `cay-kho/`.
- **SHA nền:** `a47f405c179941db9352d275d7a93589bb8bdc48` (`that/master`). SHA ứng viên lượt 2: `97ae54053d63cae18ed168fe0e240a3081c1b270` (`VERDICT_MA_2.md`, `ma-2.json`).
- **Kích thước diff (`git diff --numstat a47f405c..8d2b1970`):** 4 tệp khớp đúng `effective_write_set` (`write_set_hash` tự tính: `94208798226e277b07df2f84461822c1557c676e44303d20af9871f48cc6c18b`, khớp `LEASE.yaml`), **+450 / −11** (`.claude/dev/launcher.py` +83/−0; `.claude/dev/launcher_test.py` +188/−0; `.claude/dev/packet_loop.py` +34/−8; `.claude/dev/packet_loop_test.py` +145/−3). `diff.patch` và `diff_luot2.patch` khớp `git diff --abbrev=7` từng byte (0 dòng lệch). Hợp lệ đúng ngưỡng trần `ADR-0053` (≤ 6 tệp / ≤ 450 dòng thêm; đã tự kiểm cả 3 phép đo hiệu lực của `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` trên `cay-kho/`: `is-shallow-repository == false`, `cat-file -e L:...` rc 0, `L^1:...` rc 128, `L` thuộc `rev-list --first-parent that/master` rc 0). **Lưu ý trần dòng:** diff đang chạm đúng **450/450** dòng thêm; cả hai đề xuất vá (`M06` và vế giữ `kq` của `M07`) đều vá được với **+0 dòng** (sửa tại chỗ trên đúng hai dòng hiện có).
- **Đặc tả đóng băng:** `SPEC.md` (r4, thu hẹp), `sha256sum`: `44c80cb7c0627d055f4df2e4725b04134f557f751163354d8d51b4a1f4e9caa8` (khớp `LEASE.yaml` `spec_hash` / `spec_sha256_required`).
- **Lease:** `k4-verdict-co-bam-r4-g1-claude` (`review_class: sensitive`, `windows: required`, `base_sha: a47f405c179941db9352d275d7a93589bb8bdc48`).
- **Thời điểm & môi trường đo:** `2026-12-19T20:28:47Z`, Linux (`Linux-6.18.44-fc-v3140-x86_64-with-glibc2.39`, `uid=0`), Python `3.13.18`, Ruff `0.16.9`, chỉ đọc trên `cay-kho/` (`PYTHONDONTWRITEBYTECODE=1`, `python3 -B`, không gọi mạng; mọi bản sao thử nghiệm đặt trong scratch ngoài `cay-kho/`, `git status --porcelain --ignored` sạch trước và sau đo).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine/local` (độc lập với executor `claude` / `claude_code`).
- **Phân loại Windows (`ADR-0060` M3, theo đúng thứ tự, dừng ở bước đầu tiên khớp):**
  1. Bước 1 (PR làn lưu trữ M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): **không khớp** (diff sửa 4 tệp mã `.claude/dev/*.py`).
  2. Bước 2 (`required` khi diff chạm `.claude/dev/**`, hoặc thêm/sửa dòng chứa `encoding=`/`subprocess`/… trong `*.py`, hoặc đặc tả khai `windows: required`): **khớp cả ba điều kiện** (4 tệp `.claude/dev/**`; thêm dòng chứa `encoding=` và `subprocess` trong `.claude/dev/launcher_test.py`; `SPEC.md:7` khai `windows: required`).
  ⇒ **Chốt: `windows: required`** (dừng ở bước 2; máy kiểm `packet_loop._phan_loai_windows(...) == "required"`). Lượt Windows M3 trên máy chủ kho chưa chạy.
- **Tái kiểm tra P3 `S12` của `VERDICT_DAC_TA_4.md` (`LEASE.yaml` M-1) trên `8d2b1970f`:** **`ĐÃ VÁ THẬT`** và còn nguyên vẹn sau lượt vá 3:
  - `launcher.py:2985-2997`: mở `dfd_kq` TRƯỚC `dfd_luot` (`3001`), nhánh ghim lỗi cập nhật `ket_thuc_utc=_bay_gio().isoformat()` (`2993`) và `**_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)` (`2994`), đóng `f_out`/`f_err` rồi ném `Chan(MA_THAM_SO, …)`.
  - `launcher_test.py:17096-17098`: ca `ghim` trong `r1695_ket_thuc_som` chạy kèm `chup=True`, khẳng định `so.get("ket_thuc_utc")` và `so.get("snapshot_truoc_sha256")`; đột biến `r1695_ghim_bo_moc_chup` (`17153-17155`) giết 1/1 trên cả Linux lẫn bản mô phỏng Windows.
- **Tái kiểm tra 3 ca đỏ của gate đầy đủ `packet_loop_test` sau lượt 2:** đã vá sạch trên `8d2b1970f` — `packet_loop.py:3949` giữ cụm `"thiếu cặp --offline-run-json/--offline-stdout (hoặc --offline-run-json/--offline-ket-qua)"`, `packet_loop_test.py:11049` (`r1187_skip_human_with_model`) và `11198` (`r1187_partial_model_diagnostic`) khớp đúng 1 chỗ; tự đo `moc_dot_bien_phai_khop_DUNG_MOT_CHO` PASS, `r1187_cli_missing_model_run` / `r1187_cli_missing_model_stdout` / `r1187_cli_bad_human_good_model` / `r1187_cli_neither` qua và cả 5 đột biến `r1187_*` chạm `k4` (`r1187_drop_human_call`, `r1187_drop_neither`, `r1187_ignore_model_conflict`, `r1187_skip_human_with_model`, `r1187_partial_model_diagnostic`) giết đúng ca đích (0 đối chứng đỏ).
- **Tổng hợp kết luận:** **`request_changes`** — `M05` (P3 lượt 2, `ro-ri-fd-ghim-ket-qua-khi-ngoai-le`) là **`ĐÃ VÁ THẬT`** ở mã sản phẩm `launcher.py`, đóng lớp ấy; tuy nhiên phần test/đột biến thêm vào `launcher_test.py` để khoá `M05` làm tái xuất hiện lỗi chặn **P2** **`M06`** thuộc lớp `tuong-thich-windows-ca-va-dot-bien-launcher` (đột biến mới `r1695_bo_dong_fd_phong` trên nhánh `dir_fd` thiếu thẻ `("posix", …)` ⇒ **sống sót 0/1 trên Windows**, làm đỏ `launcher_test.py --dot-bien` ở lượt Windows M3 bắt buộc) và một finding **P3** **`M07`** thuộc lớp `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` (ca `r1695_ket_thuc_som:17103` giải gói `*_r1695_trong(...)` không giữ biến `kq` qua vòng `for f in fds:`, nên phụ thuộc chu kỳ GC của CPython chưa dọn vòng tham chiếu thay vì giữ ngoại lệ tất định; đồng thời nhánh `try/finally` quanh `_doc_ket_qua` chưa có ca/đột biến khoá). Hiện còn **2 finding mở (`0 P0`, `0 P1`, `1 P2`, `1 P3`) thuộc 2 lớp mở** ⇒ chưa đạt điều kiện `approve` theo `ADR-0060` M1 và `ADR-0068`.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`M05`)

| ID lượt 2 | `class_slug` (giữ lượt 1–2) | Nhãn | Bằng chứng tự đo trên `8d2b1970f` |
|---|---|---|---|
| `M05` | `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` | **`ĐÃ VÁ THẬT`** | `launcher.py` đã thực hiện đúng đề xuất tối thiểu của `VERDICT_MA_2.md`: khôi phục đóng tường minh `if dfd_kq is not None: dfd_kq.dong()` ở nhánh `except (OSError, ValueError)` của `_phong` (`3022-3023`) và bọc `try: ban_ghi.update(_doc_ket_qua(...)) finally: if dfd_kq is not None: dfd_kq.dong()` (`3215-3219`), giữ `_FdGhim` làm lưới an toàn cho ngoại lệ bất ngờ ở đoạn giữa (như `_ghi_so` lần 2). Tự đo (`probe_luot3.py` Probe 1): **1A** chạy thường `open_after_return=[False]`, `O_CLOEXEC` đạt (`inheritable=False`); **1B** `_phong` `OSError` kèm `chup=True` ⇒ `open_inside=[False, False]`, `open_held=[False, False]`, `open_del=[False, False]` (đóng ngay cả `dfd_kq` lẫn `dfd_luot`); **1C** `_phong` `ValueError` ⇒ `open_inside=[False]`, `open_held=[False]`; **1D** `KeyboardInterrupt` trong `_doc_ket_qua` ⇒ `open_inside=[False]`, `open_held=[False]`; **1F** `_r1695_trong` khi `_phong` `OSError` ⇒ `open_held=[False]`. Riêng **1E** (`OSError` ở `_ghi_so` lần 2, dòng `3048`, nơi `dfd_luot`/`f_out`/`f_err` cũng không nằm trong `try/finally`) vẫn đóng qua `_FdGhim.__del__` (`open_inside=[True]`, `open_del=[False]`), đúng giới hạn đã chốt ở lượt 2 để giữ trần 450 dòng `ADR-0053`. Phần test/đột biến thêm kèm trong `launcher_test.py` lại phát sinh hai finding mới thuộc hai lớp khác (`M06` P2 và `M07` P3 — tách riêng bên dưới theo đúng lớp gốc của `ADR-0068`). |

---

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | P2 | 1 (`M06`) | `mo` |
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | P3 | 1 (`M07`) | `mo` |
| `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` | — | 0 | `dong` |

*(Ghi chú đếm lần xuất hiện theo `ADR-0069` Q4: hai lớp đang mở đều ở lần xuất hiện thứ **2** — lượt mã 1 và lượt mã 3; lượt mã 2 là `approve` nên không tính — chưa chạm ngưỡng 3 cần mục sổ `xet_lai_cach_lam`.)*

---

## Đối chiếu §7 (mục tiêu 1–4) & §8 (B1–B6, C1–C7, G1)

| Mục / Tiêu chí | Đối chiếu mã & ca trên `8d2b1970f` | Trạng thái |
|---|---|---|
| §7.1 (1a) | Bật đúng khi có `{KET_QUA_FILE}`, thay mọi chỗ trong mọi đối số bằng `<thu_muc>/ket-qua.json` tuyệt đối, 4 khoá vào `ban_ghi` lúc thay, ghim `dfd_kq` riêng trước `dfd_luot`, ghim lỗi đúng `hong`/`ly_do_dung`/`ket_thuc_utc`/`_khoa_chup_som(..., chup_truoc)`/`MA_THAM_SO` (S12 giữ nguyên), không gọi `os.open(..., dir_fd=None)` | Đạt |
| §7.1 (1b) | Đọc 1 luồng `_doc_fd_tron` sau `_cho_cay_chet_truoc_bam`; nhánh `dir_fd` dùng `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK`, `lstat` trước khi báo `khong_doc_duoc`, `fstat S_ISREG`; nhánh không `dir_fd` kiểm `_danh_tinh`, `lstat S_ISREG` + `FILE_ATTRIBUTE_REPARSE_POINT`, `os.open(..., O_BINARY)`, so `(st_dev, st_ino)` và `fstat S_ISREG`; đo sạch 12 biến thể biên (Probe 3) | Đạt (nhánh Windows thật chờ M3) |
| §7.1 (1c) | `ma_thoat` giữ nguyên, `OSError` đọc tệp không ném ra ngoài; `dfd_kq` đóng tường minh ngay ở `_phong` lỗi (`3022-3023`) và trong `try/finally` quanh `_doc_ket_qua` (`3215-3219`), còn `_FdGhim.__del__` bọc lưới an toàn cho ngoại lệ đoạn giữa (`M05` `ĐÃ VÁ THẬT`) | Đạt |
| §7.1 (1d), (1e) | Không chỗ giữ ⇒ 0 khoá `ket_qua_*`; mọi `_ghi_so` sau lúc điền bản ghi giữ 4 khoá `khong_chay`; probe lỗi `e.probe` và `chay_cac_chot` không có 4 khoá; không thêm chốt vị trí | Đạt |
| §8 B1 | `r1695_thay_moi_vi_tri` + 5 đột biến: qua 1/1, giết 5/5 trên Linux và mô phỏng Windows | Đạt |
| §8 B2 & B4 | `r1695_bam_dung` (gộp B4 để giữ trần 450/450 dòng `ADR-0053`, đủ cả 2 vế `(3, "co")` và `(0, "vang")`, có `newline='\n'`) + 4 đột biến B2/B4 (+ `r1695_duong_dan_tuong_doi`): qua 1/1, giết sạch trên Linux và mô phỏng Windows | Đạt |
| §8 B3 | `r1695_phan_loai` (đủ `encoding`/`errors` ở FIFO, gọi thẳng nhánh `dfd=None` cho `co`/`danh_tinh`/`thu_muc`/`vang`) + 7 đột biến (5 mang thẻ `posix` hợp lệ): Linux 7/7 OK; mô phỏng Windows 2/2 đo được OK, 5 `posix` bỏ qua có lý do | Đạt |
| §8 B5 | `r1695_ket_thuc_som` + 7 đột biến (thêm `r1695_bo_dong_fd_phong` cho M05): Linux 7/7 OK; **mô phỏng Windows ĐỎ 1/7 (`r1695_bo_dong_fd_phong` thiếu thẻ `posix` ⇒ sống sót `giet 0/1`, `M06` P2)**; ngoài ra dòng `17103` giải gói `*_r1695_trong(...)` không giữ `kq` qua vòng `for f in fds:` (`M07` P3) | **Lệch (`M06` P2, `M07` P3)** |
| §8 B6 | `r1695_chup_workspace` + 2 đột biến (`r1695_dung_lai_fd_chup` mang thẻ `posix`, `r1695_tep_trong_workspace`): qua 1/1, Linux giết 2/2, mô phỏng Windows 1/1 đo được OK + 1 `posix` bỏ qua có lý do | Đạt |
| §7.3 (3a)–(3g) | `packet_loop.py`: giữ cụm `"thiếu cặp --offline-run-json/--offline-stdout (hoặc --offline-run-json/--offline-ket-qua)"` (`3949`) không đổi ngữ nghĩa K4/K5; đã đo độc lập 13 ca biên K4/K5: đạt cả 7 vế | Đạt |
| §7.4 & §8 C1–C7 | `ChotB4` tiền tố `"cong_c_k4v_"` (`9261`); giữ 3 ca `cong_c_k4_*`, 2 đột biến `c1106_k4_*`, sửa mốc 2 đột biến `r1187_*` (`11049`, `11198`); `moc_dot_bien_phai_khop_DUNG_MOT_CHO` PASS; thu hẹp 56/56 ca qua (kèm `r1187_cli_missing_model_*`, `r1187_cli_bad_human_good_model`, `r1187_cli_human`, `r1187_cli_conflict`), 37/37 đột biến + `r1187_drop_neither` (38/38 tổng) giết sạch bằng đúng tín hiệu (0 tín dụng giả) | Đạt |
| §8 G1 | Ruff F delta = 0 trên cả 4 tệp; `doctrine-scan` sạch (12 tệp, 0 chỗ chép); `r1122_con_python_giai_ma_utf8` và `r1122_khong_assert_tran_trong_ca` qua 1/1; Linux `r1695_*` 5/5 + 25/25; `packet_loop_test` thu hẹp 56/56 + 38/38. **Tuy nhiên `launcher_test.py --dot-bien` trên mô phỏng Windows đỏ 1/25 (`r1695_bo_dong_fd_phong`, `M06` P2)**. Trọn suite đầy đủ chưa chạy ở lượt review này (xem *Không đo được*) | **Đỏ trên mô phỏng Windows (`M06` P2)** |

---

## Chi tiết từng finding còn mở

### `M06` · P2 · `tuong-thich-windows-ca-va-dot-bien-launcher`
- **Tệp:dòng:** `.claude/dev/launcher_test.py:17151` (liên quan `.claude/dev/launcher.py:2988`, `3022-3023`)
- **Cơ chế:** Đột biến mới thêm ở lượt 3 để khoá `M05`:
  ```python
  ("r1695_bo_dong_fd_phong", ('        if dfd_kq is not None:   # #1695 M05: đóng TƯỜNG MINH', '        if False:   # #1695 M05: đóng TƯỜNG MINH'), ["r1695_ket_thuc_som"]),
  ```
  đột biến nhánh đóng `dfd_kq` tại `launcher.py:3022`. Nhưng ở `launcher.py:2988`:
  ```python
  dfd_kq = _FdGhim(_mo_thu_muc_luot(thu_muc)) if _CO_DIR_FD else None
  ```
  Trên Windows, `_CO_DIR_FD` luôn là `False`, nên `dfd_kq` luôn là `None` và `m._mo_thu_muc_luot` không bao giờ được gọi (`fds == []` trong `r1695_ket_thuc_som:17100-17106`). Vì vậy, trên Windows, đổi `if dfd_kq is not None:` thành `if False:` là đột biến tương đương **bất tử 100%**. Do mục `r1695_bo_dong_fd_phong` **không mang thẻ thứ tư `("posix", ...)`** (khác với 6 đột biến `dir_fd`/POSIX đã vá ở `M02` ngay cạnh nó: `17139-17143`, `17156`), `chay_dot_bien()` trên Windows (`LA_WINDOWS == True`) sẽ chạy nó và kết luận `SAI  giet 0/1: (khong ca nao chet)` (`hong=1`, `rc=1`), **chắc chắn làm đỏ gate `launcher_test.py --dot-bien` ở lượt Windows M3** (`windows: required`, `SPEC.md` §8 G1/G2, `LEASE.yaml` M-2/M-3).
  - **Quét cả lớp (`tuong-thich-windows-ca-va-dot-bien-launcher`):** Đã quét và đo trên bản mô phỏng Windows toàn bộ 5 ca `r1695_*` và cả 25 đột biến `r1695_*` cùng mọi dòng thêm ở `packet_loop.py` / `packet_loop_test.py`: 5/5 ca `r1695_*` qua, 18/19 đột biến không gắn thẻ `posix` giết `OK`, 6/25 có thẻ `posix` bỏ qua có lý do (`KHONG DO DUOC`), **duy nhất `r1695_bo_dong_fd_phong` bị sót thẻ `posix` và sống sót**. Tổng đột biến mang thẻ `posix` sau khi thêm sẽ là 15/901 (1,66%), `_dot_bien_du_san(901, 15) == True` (rất xa ngưỡng sàn 70%).
- **Phép đo:**
  - Lệnh: `PYTHONDONTWRITEBYTECODE=1 python3 -B /root/.gemini/antigravity-cli/brain/c245e296-ef3e-4193-98b8-1935cd709edb/scratch/probe_win_sim.py` (chạy bản sao ngoài `cay-kho/` với `LA_WINDOWS=True`, `_CO_DIR_FD=False`, bỏ `os.mkfifo`, giả lập A10 `PermissionError` ở `os.rename` và `PermissionError` khi `os.open` thư mục).
  - Kết quả (`rc=0`):
    - `WIN_SIM CA count: 5` — 5/5 `r1695_*` trả `('qua', ...)`.
    - `WIN_SIM DOT_BIEN count: 25`: 18 `OK`, 6 `KHONG DO DUOC` (`r1695_theo_symlink`, `r1695_bo_s_isreg`, `r1695_ton_tai_truoc_symlink`, `r1695_bo_nonblock`, `r1695_mo_theo_duong_dan`, `r1695_dung_lai_fd_chup`), và **1 `SAI`**:
      `r1695_bo_dong_fd_phong       SAI  giet 0/1: (khong ca nao chet)`
    - `WIN_SIM DOT_BIEN RESULT (hong, khong_do): (1, 6)`.
  - Đối chứng bản vá đề xuất (trên bản sao ngoài `cay-kho/`): thêm `("posix", "khong dir_fd thi dfd_kq luon None (#1695 M05)")` vào `r1695_bo_dong_fd_phong` ⇒ `WITH_M06_FIX_WIN_SIM: (0, 1)` (`hong=0`).
- **Đề xuất vá theo lớp (`tuong-thich-windows-ca-va-dot-bien-launcher`):**
  - **Vá ở đâu:** `.claude/dev/launcher_test.py:17151`.
  - **Vá thế nào:** Gắn phần tử thứ tư `("posix", "khong dir_fd thi dfd_kq luon None (#1695 M05)")` cho `r1695_bo_dong_fd_phong` trên đúng dòng `17151` (**+0 dòng**, giữ diff ở 450/450 theo `ADR-0053`), đồng thời áp nguyên tắc lớp: mọi đột biến mới trong `DOT_BIEN` nhắm vào nhánh chỉ chạy khi `_CO_DIR_FD == True` hoặc POSIX-only phải gắn thẻ `("posix", <lý do>)` và kiểm bằng mô phỏng `_CO_DIR_FD=False, LA_WINDOWS=True` trước khi gửi review.
  - **Ca test khoá nó:** Chạy lại `launcher_test.py --dot-bien` trên mô phỏng Windows (`LA_WINDOWS=True, _CO_DIR_FD=False`) và lượt Windows M3 thật (`hong == 0`, `_dot_bien_du_san` đạt).
  - **Bản vá có thể đẻ ra gì:** Không tăng số dòng diff (vẫn 450/450); số đột biến `posix` tăng 14→15/901 (không ảnh hưởng ngưỡng sàn `_dot_bien_du_san`, đã đo `True`).

### `M07` · P3 · `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`
- **Tệp:dòng:** `.claude/dev/launcher_test.py:17099-17106` (liên quan `.claude/dev/launcher.py:3215-3219`)
- **Cơ chế:**
  1. Ở `launcher_test.py:17099-17106`, chú thích ghi `# M05: fd ghim phải đóng NGAY khi lenh_run trả về, kể cả khi người gọi còn giữ ngoại lệ`, nhưng dòng `17103` lại viết:
     ```python
     du_khoa("phong", *_r1695_trong(m, _r1252_kho(s), s / "runs", _R1695_LENH("pass")))
     for f in fds:
         ...
     ```
     Vì kết quả `_r1695_trong(...)` được giải gói trực tiếp vào đối số của `du_khoa(...)` mà **không gắn `kq` vào biến cục bộ**, nên khi `du_khoa(...)` trả về, phía gọi không còn giữ tham chiếu nào tới ngoại lệ `kq`. Trên đột biến `r1695_bo_dong_fd_phong`, fd `f` ở dòng `17105` chỉ còn mở nhờ một **tạo tác ngẫu nhiên** của CPython: trong `_r1695_trong`, `except Exception as e: kq = e` để lại vòng tham chiếu `kq → __traceback__ → frame(_r1695_trong) → kq` chưa bị cyclic GC quét ngay. Hễ cyclic GC chạy trong lúc thực thi `du_khoa(...)` (hoặc bất kỳ thời điểm nào trước vòng `for f in fds:`), vòng tham chiếu bị thu hồi, `_FdGhim.__del__` đóng `f`, và `os.fstat(f)` ném `EBADF` ⇒ ca **lọt đột biến `r1695_bo_dong_fd_phong` ngay trên Linux** (flaky theo ngưỡng GC).
  2. Ngoài ra, nửa thứ hai của bản vá `M05` trong `launcher.py:3215-3219` (`try: ban_ghi.update(_doc_ket_qua(...)) finally: if dfd_kq is not None: dfd_kq.dong()`) chưa có ca kiểm và đột biến nào khoá nó (đột biến tự tạo `cm_bo_try_finally_doc_kq` và `cm_bo_dfd_kq_dong_o_doc` đều sống sót `0/3` qua các ca `r1695_*`).
  - **Mức P3:** không chặn `approve` sau khi vá `M06`, vì trên Linux CPython bình thường `r1695_bo_dong_fd_phong` vẫn giết `1/1`, nhánh `try/finally` của `_doc_ket_qua` đã được xác minh trực tiếp bằng Probe 1D (`open_inside=[False], open_held=[False]`), và bản thân `M05` không nằm trong bảng B1–B6 bắt buộc của đặc tả r4 (vế giữ `kq` sửa mất **+0 dòng**, nên rất rẻ để đóng cùng lượt vá `M06`).
- **Phép đo:**
  - Lệnh 1 (đo tính flaky theo GC trên bản sao đột biến `if False:` ở `launcher.py:3022`): so sánh cách giải gói hiện tại (`Case A`) với giữ biến `kq, so = _r1695_trong(...)` (`Case B`) khi `gc.collect()` chạy trước `for f in fds:`:
    - `Case A (unpacked + gc.collect): fds= [5] open= [False]` *(lọt đột biến!)*
    - `Case B (bound kq + gc.collect): fds= [5] open= [True]` *(bắt tất định dù GC chạy!)*
    - `Case B (after del kq + gc):     fds= [5] open= [False]`.
  - Lệnh 2 (`probe_luot3.py` Probe 5):
    - `cm_bo_try_finally_doc_kq     SAI  giet 0/3: (khong ca nao chet)`
    - `cm_bo_dfd_kq_dong_o_doc      SAI  giet 0/3: (khong ca nao chet)`.
- **Đề xuất vá theo lớp (`thieu-ca-va-dot-bien-nghiem-thu-dac-ta`):**
  - **Vá ở đâu:** `.claude/dev/launcher_test.py:17103` (và tuỳ chọn thêm kiểm nhánh `try/finally` của `_doc_ket_qua` nếu còn dư dòng dưới trần 450 hoặc ghi nhận miễn P3 phần thứ hai).
  - **Vá thế nào:** Đổi dòng `17103` thành `kq, so = _r1695_trong(m, _r1252_kho(s), s / "runs", _R1695_LENH("pass")); du_khoa("phong", kq, so)` (**+0 dòng**, giữ biến `kq` sống suốt vòng `for f in fds:` đúng như chú thích dòng `17099`). Nếu muốn đóng luôn vế 2 trong cùng trần 450 dòng, có thể nén 2 dòng trống/biểu thức trong `r1695_*` để thêm một khối kiểm `KeyboardInterrupt` trong `_doc_ket_qua` kèm đột biến bỏ `try/finally` (nhớ gắn thẻ `("posix", ...)` để không lặp `M06`!).
  - **Ca test khoá nó:** Chạy `r1695_bo_dong_fd_phong` kể cả khi tiêm `gc.collect()` trước `for f in fds:`.
  - **Bản vá có thể đẻ ra gì:** Lưu ý nếu thêm đột biến cho `try/finally` quanh `_doc_ket_qua` thì phải gắn thẻ `("posix", ...)` (cùng lý do `M06`) và kiểm `git diff --numstat` không vượt trần 450 dòng `ADR-0053`.

---

## Đã kiểm và sạch

### 1. Bằng chứng thực thi đã đo độc lập (không nhận lời khai)
| Phép đo | Lệnh (tóm tắt) | Mã thoát | Kết quả dương (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| Preflight SHA, tree, SPEC băm, `write_set_hash`, `numstat`, `diff.patch`, hiệu lực `ADR-0053` | `git rev-parse HEAD HEAD^{tree} that/master`, `sha256sum SPEC.md`, `git diff --numstat a47f405c..8d2b1970`, `diff -u` với `diff.patch` & `diff_luot2.patch`, 3 lệnh hiệu lực `ADR-0053@8ab10079…` | 0 | HEAD `8d2b1970…`, tree `c2cefbf3…`, base `a47f405c…`, SPEC sha256 khớp, `write_set_hash` khớp, `diff.patch` & `diff_luot2.patch` lệch 0 dòng, 4 tệp `+450/−11` (≤ 6 tệp, ≤ 450 dòng thêm), `ADR-0053` hiệu lực 3/3, `git status --porcelain --ignored` sạch trước và sau đo |
| 5 ca `r1695_*` + 2 ca `r1122_*` + 3 ca hồi quy `r1252_*` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/launcher_test.py --lap-ca <ten> --lan 1` (10 lệnh) | 0 (10/10) | **10/10 passed**, 0 failed, 0 skipped, 0 not_run (`r1695_thay_moi_vi_tri`, `r1695_bam_dung`, `r1695_phan_loai`, `r1695_ket_thuc_som`, `r1695_chup_workspace`, `r1122_con_python_giai_ma_utf8`, `r1122_khong_assert_tran_trong_ca`, `r1252_mo_thu_muc_luot_dung_mot_lan`, `r1252_ket_thuc_som_du_khoa`, `r1252_doi_to_tien_thu_muc_luot`) |
| 25 đột biến `r1695_*` của `launcher_test` (Linux) | Nạp `launcher_test`, lọc `DOT_BIEN` theo tiền tố `r1695_`, làm rỗng `DOT_BIEN_HOOK`/`DOT_BIEN_HARNESS`, gọi `chay_dot_bien()` | 0 | **25/25 passed** (`RESULT: (0, 0)` — `hong=0`, `khong_do=0`; 6 mang thẻ `posix`, tổng toàn `DOT_BIEN` 14/901 mang thẻ `posix`), mọi đột biến giết đúng ca đích bằng `TinHieuChotCa` |
| Mô phỏng Windows cho 5 ca & 25 đột biến `r1695_*` (bản sao ngoài `cay-kho/`) | `PYTHONDONTWRITEBYTECODE=1 python3 -B probe_win_sim.py` (`LA_WINDOWS=True`, `_CO_DIR_FD=False`, bỏ `os.mkfifo`, A10 `PermissionError` ở `os.rename`, `PermissionError` khi `os.open` thư mục) | 0 | **5/5 ca passed**, **18/19 đột biến đo được passed**, **1/19 failed** (`r1695_bo_dong_fd_phong SAI giet 0/1`, finding **`M06`**), **6/25 skipped có thẻ `posix`** (`khong_do=6`), `WIN_SIM DOT_BIEN RESULT: (1, 6)`. Đột biến tự tạo `cm_bo_s_isreg_lstat_win` (bỏ `S_ISREG(st_l)`) bị `r1695_phan_loai` giết `OK` `(0, 0)` |
| `packet_loop_test` thu hẹp (`cong_c_k4*` + 14 ca hồi quy/r1187/mc/mốc) & 38 đột biến (`k4v_*`, `c1106_k4*`, 5 `r1187_*` chạm `k4`) | Nạp `packet_loop_test`, lọc `CASES` (56 ca gồm 42 `cong_c_k4*`, `cong_c_merge_du`, `r1187_cli_human`, `r1187_cli_conflict`, `r1187_cli_missing_model_run`, `r1187_cli_missing_model_stdout`, `r1187_cli_bad_human_good_model`, `r1187_cli_both_valid`, `r1187_spec_positive`, `r1187_human_positive`, `r1187_cli_transition`, `r1187_docs_positive`, `mc_mien_k4`, `mc_bang_phu_thuoc`, `moc_dot_bien_phai_khop_DUNG_MOT_CHO`) và `MUTANTS` (37 đột biến: 31 `k4v_` + 2 `c1106_k4*` + 4 `r1187_*`); thêm lượt riêng cho `r1187_cli_neither` + `r1187_drop_neither` | 1 *(chỉ do AC 18 khi lọc `MUTANTS`, tạo tác đã biết)* | **57/57 ca passed** (`BỎ QUA: 0`, gồm `moc_dot_bien_phai_khop_DUNG_MOT_CHO: PASS`), **38/38 đột biến passed** (giết đúng ca đích, đối chứng khác họ đều sống, 0 tín dụng giả), 0 failed |
| Ruff `--select F` (JSON exact count, delta so nền `a47f405c`) | `ruff check --select F --no-cache --output-format json <file>` vs `git show a47f405c:<file> \| ruff check --select F … -` | 0 | Delta = **0** trên cả 4 tệp (`launcher.py` 0→0, `launcher_test.py` 5→5, `packet_loop.py` 3→3, `packet_loop_test.py` 13→13) |
| `doctrine-scan` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/packet_loop.py doctrine-scan --root cay-kho` | 0 | `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine` |
| Phân loại Windows M3 máy kiểm | `packet_loop._phan_loai_windows(cay-kho, base, head, SPEC.md)` | 0 | `required` |
| Phản chứng vòng đời fd `M05` & `_FdGhim` / `_doc_ket_qua` (Probes 1 & 3) | `PYTHONDONTWRITEBYTECODE=1 python3 -B probe_luot3.py` | 0 | Probe 1: 1A/1B/1C/1D/1F tất cả `[False]` ngay khi thoát; 1E `[True]`→`[False]` sau `del`; `_FdGhim` đóng đúng 1 lần khi gọi `dong()`×2 + `__del__()`. Probe 3: 12 biến thể `_doc_ket_qua` (UTF-8, rỗng 0B, nhị phân NUL, Unix socket, reparse point mock, `(st_dev, st_ino)` lệch mock, `PermissionError` mở tệp ở cả 2 nhánh, `danh_tinh_truoc=None`) đều phân loại đúng |
| Phản chứng biên K4/K5 (13 ca biên, Probe 4) | Gọi `_c1106` trên `cay-kho/.claude/dev/packet_loop.py` | 0 | 10/10 ca lỗi đều fail-closed `rc=12` (`lease` thiếu `packet_id`; `id` P3 chứa `\n`/`:`/chữ số Unicode `٠٧`; trộn `id` P3 hợp lệ + sai mẫu vẫn báo K5 `offline:F07`; thiếu `--offline-run-json` + `--offline-ket-qua` hợp lệ vẫn báo K5 `offline:F07`; `run.json` là `[]`; `--offline-stdout ""` kèm `--offline-ket-qua` hợp lệ; `Infinity`; đường người hợp lệ kèm `--offline-run-json` đứng một mình); 3/3 ca miễn đạt `rc=0` (`MIỄN-THỪA K4` không in `MIỄN-HỆ-QUẢ`; miễn K3+K4 in đủ cả hai dòng `MIỄN-HỆ-QUẢ K5`; miễn K4 chỉ đường stdout không in `MIỄN-HỆ-QUẢ`) |
| Đột biến tự tạo trên `packet_loop.py` (Probe 5 + C6) | Chạy trên bản sao ngoài `cay-kho/` | 0 | Giết sạch bằng `ChotB4`: `pl_cm_re_match` (`re.match` thay `re.fullmatch`), `pl_cm_c6_nl` (`"\\nKET_LUAN: approve" in dong[-1]`), `pl_cm_doc_hai_lan_parse` (đọc băm rồi đọc parse) |

### 2. Bất biến an ninh đã xác minh sạch trên mã
- **`launcher.py` `_doc_ket_qua` / `_doc_fd_tron` / `lenh_run`:** Không có đường nào để `run.json` ghi `ket_qua_trang_thai: "co"` với băm khác nội dung thực của `ket-qua.json` trong thư mục lượt đã ghim (trong mô hình tin cậy đã khai ở `SPEC.md` §14). `_cap_id` tạo thư mục lượt nguyên tử; `dfd_kq` mở `O_DIRECTORY | O_NOFOLLOW` (kèm `O_CLOEXEC`) TRƯỚC khi sinh con, tách hoàn toàn khỏi `dfd_luot` (bảo toàn `r1252_mo_thu_muc_luot_dung_mot_lan`); không gọi `os.open(..., dir_fd=None)`; phân loại `lstat`/`fstat` đứng trước nhánh `khong_doc_duoc`; `dfd_kq` đóng tường minh trên nhánh `_phong` lỗi và `try/finally` quanh `_doc_ket_qua`; `S12` giữ nguyên vẹn.
- **`packet_loop.py` `k4()` / `MIỄN-HỆ-QUẢ`:** Không có đường nào để K4 đạt khi chưa có bằng chứng approve hợp lệ cho đúng `packet_id` và `head` `H`; `_doc_json` đọc đúng một lần trên cùng mảng byte (cấm khoá trùng, `NaN`, `Infinity`, `-Infinity`); `_vl_noi_tai` ràng buộc chặt `verdict_lop.v1`, `loai == "ma"` (hệ quả từ `doi_tuong` 40 hex) và cấm `approve` còn lớp mở P0–P2; P3 được gom trước mọi kết luận đỏ của đường người hay đường stdout; cả hai đường đều phải đạt khi đưa song song; đường cũ (chỉ stdout) và đường người giữ nguyên hành vi; dòng `MIỄN-HỆ-QUẢ  K5` khớp nguyên văn §7 (3g); cụm thông báo cũ `"thiếu cặp --offline-run-json/--offline-stdout"` giữ nguyên cho hồi quy `r1187_*`.

---

## Không đo được
- **Thực thi thật trên Windows (`windows: required`, M3 và `launcher-windows.yml`):** Môi trường review là Linux (`uid=0`), lượt Windows M3 trên máy chủ kho chưa chạy (`not_run`). Chưa đo trực tiếp trên nhân Windows thật hành vi `os.lstat` với NTFS reparse point thật (`FILE_ATTRIBUTE_REPARSE_POINT`), `(st_dev, st_ino)` trên NTFS, `os.O_BINARY`, khóa thư mục A10 thật ở `os.rename`, và chạy trọn `launcher_test.py` + `launcher_test.py --dot-bien` + `packet_loop_test.py` trên Windows. (Nhánh không `dir_fd` đã được đo qua mô phỏng ở `probe_win_sim.py` và giả lập ở Probe 3.)
- **Trọn bộ suite đầy đủ (`G1` toàn phần) và `full_mutant_audit` M9 (`G2`):** Lượt review này chạy tập thu hẹp theo phạm vi giao việc (10 ca `launcher_test`, 25 đột biến `r1695_*` trên Linux và mô phỏng Windows, 57 ca & 38 đột biến K4/r1187 của `packet_loop_test`, `moc_dot_bien_phai_khop_DUNG_MOT_CHO`, ruff F, `doctrine-scan`). Trọn `launcher_test.py`, trọn `launcher_test.py --dot-bien`, trọn `packet_loop_test.py` và workflow CI `ci-dot-bien-du.yml` là `not_run` trong phiên này (executor khai đang chạy lúc bàn giao, chưa có số).
- **Quyền đọc tệp trên tài khoản POSIX không phải root:** Container review chạy với `uid=0`, không đo trực tiếp `chmod 0o000` ở mức nhân (đã đo nhánh `PermissionError` qua tiêm vào `os.open` và `_doc_fd_tron`).
- **Tài nguyên GitHub / mạng:** Không gọi mạng theo quy tắc review; không xác minh trạng thái PR/CI từ xa.

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Khớp nguyên văn tệp `out/ma-3.json` (đã xác minh qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/ma-3.json --truoc ma-2.json` ⇒ `rc=0`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "ma",
  "luot": 3,
  "doi_tuong": "8d2b1970f6a050e2f8c7856c16cdc9e7b3dba9d8",
  "luc": "2026-12-19T20:28:47Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "M06",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "muc": "P2"
    },
    {
      "id": "M07",
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "finding_ids": [
        "M06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "finding_ids": [
        "M07"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "ro-ri-fd-ghim-ket-qua-khi-ngoai-le",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M05",
      "class_slug": "ro-ri-fd-ghim-ket-qua-khi-ngoai-le",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "launcher.py đã thực hiện đúng đề xuất tối thiểu lượt 2: khôi phục đóng tường minh `if dfd_kq is not None: dfd_kq.dong()` ở nhánh `except (OSError, ValueError)` của `_phong` (3022–3023) và bọc `try: ban_ghi.update(_doc_ket_qua(...)) finally: if dfd_kq is not None: dfd_kq.dong()` (3215–3219), giữ `_FdGhim` làm lưới an toàn cho ngoại lệ bất ngờ ở đoạn giữa (như `_ghi_so` lần 2). Tự đo trên `8d2b1970f` (`probe_luot3.py` Probe 1): 1A chạy thường `open_after_return=[False]`; 1B `_phong` OSError kèm `chup=True` `open_inside=[False, False]`, `open_held=[False, False]` (đóng ngay cả `dfd_kq` lẫn `dfd_luot`); 1C `_phong` ValueError `open_inside=[False]`, `open_held=[False]`; 1D `KeyboardInterrupt` trong `_doc_ket_qua` `open_inside=[False]`, `open_held=[False]`; 1F `_r1695_trong` khi `_phong` OSError `open_held=[False]`; 1E `OSError` ở `_ghi_so` lần 2 vẫn dựa `_FdGhim.__del__` (`open_inside=[True]`, `open_del=[False]`, đúng giới hạn chấp nhận ở lượt 2 để giữ trần 450 dòng). Lưu ý: phần test/đột biến thêm kèm để khoá M05 trong `launcher_test.py` lại phát sinh hai finding thuộc hai lớp khác (`M06` P2 ở `tuong-thich-windows-ca-va-dot-bien-launcher` vì `r1695_bo_dong_fd_phong` thiếu thẻ `posix`, và `M07` P3 ở `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` vì `r1695_ket_thuc_som:17103` không giữ biến `kq` qua vòng kiểm `fds`)."
    }
  ]
}
```
