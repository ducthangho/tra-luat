VERDICT: approve

# Review mã lượt 4 — `K4-VERDICT-CO-BAM` r4 (Issue #1695)

## Định danh, preflight & môi trường đo
- **SHA ứng viên đã review:** `d100c814cab24e6eb55ab45b0b62c43ebf81a044` (tree `ef5a6653225d3134e74a5e01b224e0e4e42df38c`), checkout detached chỉ đọc tại `cay-kho/`.
- **SHA nền:** `a47f405c179941db9352d275d7a93589bb8bdc48` (`that/master`). SHA ứng viên lượt 3: `8d2b1970f6a050e2f8c7856c16cdc9e7b3dba9d8` (`VERDICT_MA_3.md`, `ma-3.json`).
- **Kích thước diff (`git diff --numstat a47f405c..d100c814`):** 4 tệp khớp đúng `effective_write_set` (`write_set_hash` tự tính: `94208798226e277b07df2f84461822c1557c676e44303d20af9871f48cc6c18b`, khớp `LEASE.yaml`), **+450 / −11** (`.claude/dev/launcher.py` +83/−0; `.claude/dev/launcher_test.py` +188/−0; `.claude/dev/packet_loop.py` +34/−8; `.claude/dev/packet_loop_test.py` +145/−3). `diff.patch` và `diff_luot3.patch` (chỉ `.claude/dev/launcher_test.py`, sửa tại chỗ 2 dòng `+2/−2`) khớp `git diff --abbrev=7` từng byte (0 dòng lệch). Hợp lệ đúng ngưỡng trần `ADR-0053` (≤ 6 tệp / ≤ 450 dòng thêm; đã tự kiểm cả 3 phép đo hiệu lực của `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` trên `cay-kho/`: `is-shallow-repository == false`, `cat-file -e L:...` rc 0, `L^1:...` rc 128, `L` thuộc `rev-list --first-parent that/master` rc 0).
- **Đặc tả đóng băng:** `SPEC.md` (r4, thu hẹp), `sha256sum`: `44c80cb7c0627d055f4df2e4725b04134f557f751163354d8d51b4a1f4e9caa8` (khớp `LEASE.yaml` `spec_hash` / `spec_sha256_required`).
- **Lease:** `k4-verdict-co-bam-r4-g1-claude` (`review_class: sensitive`, `windows: required`, `base_sha: a47f405c179941db9352d275d7a93589bb8bdc48`).
- **Thời điểm & môi trường đo:** `2026-12-20T00:32:07Z`, Linux (`Linux 6.18.44-fc-v3140 x86_64`, `uid=0`), Python `3.13.18`, Ruff `0.16.9`, chỉ đọc trên `cay-kho/` (`PYTHONDONTWRITEBYTECODE=1`, `python3 -B`, không gọi mạng; mọi bản sao thử nghiệm đặt trong scratch ngoài `cay-kho/`, `git status --porcelain --ignored` sạch trước và sau đo).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine/local` (độc lập với executor `claude` / `claude_code`).
- **Phân loại Windows (`ADR-0060` M3, theo đúng thứ tự, dừng ở bước đầu tiên khớp):**
  1. Bước 1 (PR làn lưu trữ M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): **không khớp** (diff sửa 4 tệp mã `.claude/dev/*.py`).
  2. Bước 2 (`required` khi diff chạm `.claude/dev/**`, hoặc thêm/sửa dòng chứa `encoding=`/`subprocess`/… trong `*.py`, hoặc đặc tả khai `windows: required`): **khớp cả ba điều kiện** (4 tệp `.claude/dev/**`; thêm dòng chứa `encoding=` và `subprocess` trong `.claude/dev/launcher_test.py`; `SPEC.md:7` khai `windows: required`).
  ⇒ **Chốt: `windows: required`** (dừng ở bước 2; máy kiểm `packet_loop._phan_loai_windows(...) == "required"`, `_cham_m9(...) == True`). Lượt Windows M3 trên máy chủ kho chưa chạy.
- **Tái kiểm tra P3 `S12` của review đặc tả lượt 4 (`LEASE.yaml` M-1) trên `d100c814c`:** **`ĐÃ VÁ THẬT`** và giữ nguyên vẹn:
  - `launcher.py:2985-2997`: mở `dfd_kq` TRƯỚC `dfd_luot` (`3001`), nhánh ghim lỗi cập nhật `ket_thuc_utc=_bay_gio().isoformat()` (`2993`) và `**_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)` (`2994`), ghi sổ, đóng `f_out`/`f_err` rồi ném `Chan(MA_THAM_SO, …)`.
  - `launcher_test.py:17096-17098`: ca `ghim` trong `r1695_ket_thuc_som` chạy kèm `chup=True`, khẳng định `so.get("ket_thuc_utc")` và `so.get("snapshot_truoc_sha256")`; đột biến `r1695_ghim_bo_moc_chup` (`17153-17155`) giết `1/1` trên cả Linux lẫn bản mô phỏng Windows.
- **Tổng hợp kết luận:** **`approve`** — **0 finding mở mức P0, P1, P2**; còn đúng **1 finding mở mức P3** (`M07`, vế 2 — thiếu ca/đột biến khoá `try/finally` quanh `_doc_ket_qua`). Cụ thể: `M06` (P2 lượt 3, `tuong-thich-windows-ca-va-dot-bien-launcher`) là **`ĐÃ VÁ THẬT`**, đóng lớp ấy; `M07` (P3 lượt 3, `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`) được xếp **`VÁ HỜ`** theo `PROTOCOL_DA_PHIEN.md` §8/§8.3 vì đã vá tất định vế 1 (giữ `kq` trong `r1695_ket_thuc_som:17103` chịu được `gc.collect()`) nhưng chủ ý để mở vế 2 do chạm trần 450/450 dòng `ADR-0053`, nên mang sang thành 1 P3 mở (`M07`). Theo `ADR-0060` M1, `ADR-0068` và `ADR-0069` Q5, 0 P0/P1/P2 mở đạt điều kiện **`approve`**; trước khi merge, P3 mở `M07` cần chủ kho miễn neo exact SHA `d100c814cab24e6eb55ab45b0b62c43ebf81a044` (`mien_p3: d100c814cab24e6eb55ab45b0b62c43ebf81a044 offline:M07`), cùng các gate bắt buộc G1/G2 (trọn bộ suite, Windows M3 thật và `full_mutant_audit` M9 trên đúng SHA này).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`M06`, `M07`)

| ID lượt 3 | `class_slug` (giữ lượt 1–3) | Nhãn | Bằng chứng tự đo trên `d100c814c` |
|---|---|---|---|
| `M06` | `tuong-thich-windows-ca-va-dot-bien-launcher` | **`ĐÃ VÁ THẬT`** | `launcher_test.py:17151` đã gắn thẻ thứ tư `("posix", "khong dir_fd thi dfd_kq luon None (#1695 M06)")` cho `r1695_bo_dong_fd_phong` (+0 dòng). Tự đo: (1) Linux `chay_dot_bien()` 25 đột biến `r1695_*` ⇒ **25/25 `OK`** `(0, 0)`, `r1695_bo_dong_fd_phong` giết `1/1` `r1695_ket_thuc_som`; (2) mô phỏng Windows (`probe_luot4.py` Probe 1: `LA_WINDOWS=True`, `_CO_DIR_FD=False`, bỏ `os.mkfifo`, `PermissionError` khi mở thư mục) ⇒ **5/5 ca `r1695_*` `qua`**, **18/18 đột biến không thẻ `posix` giết `OK`**, **7/7 đột biến `posix`** (gồm `r1695_bo_dong_fd_phong`) bỏ qua có lý do (`KHONG DO DUOC`), trả `(0, 7)` (`hong=0`); tổng thẻ `posix` toàn `DOT_BIEN` là **15/676** (15/901 gồm HOOK/HARNESS), `_dot_bien_du_san(676, 15) == True`; đột biến tự tạo nhánh Windows `cm_win_bo_s_isreg_lstat` bị `r1695_phan_loai` giết `OK (0, 0)`. Quét lại cả lớp trên cả 4 tệp diff: không còn biểu hiện tương thích Windows nào khác bị sót. |
| `M07` | `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | **`VÁ HỜ`** | `M07` ở lượt 3 nêu hai vế; `d100c814c` chỉ vá vế 1 và chủ ý để mở vế 2 (do diff chạm trần 450/450 dòng `ADR-0053`, không có `nang_tran`). Tự đo (`probe_luot4.py` Probe 2): **(1) Vế 1 đã vá sạch, không sinh lỗi mới** — `launcher_test.py:17103` đổi sang `kq, so = _r1695_trong(...); du_khoa("phong", kq, so)` giữ biến `kq` suốt vòng `for f in fds:`; khi tiêm `gc.collect()` ngay trước `for f in fds:` trên bản sao ngoài `cay-kho/`, ca nền `r1695_ket_thuc_som` vẫn `qua` và `r1695_bo_dong_fd_phong` vẫn giết tất định `OK giet 1/1` `(0, 0)`. **(2) Vế 2 chưa vá** — nhánh `try/finally` quanh `_doc_ket_qua` (`launcher.py:3215-3219`) vẫn chưa có ca/đột biến khoá: cả hai đột biến tự tạo `cm_bo_try_finally_doc_kq` và `cm_bo_dfd_kq_dong_o_doc` đều sống sót `SAI giet 0/5` trước cả 5 ca `r1695_*` (`(2, 0)`). Trong khi đó mã sản phẩm ở `launcher.py:3215-3219` đã được xác minh trực tiếp chạy đúng (`Probe 3E`: tiêm `KeyboardInterrupt` trong `_doc_ket_qua` ⇒ `dfd_kq` đóng ngay khi giữ ngoại lệ, `open_held=[False]`). Theo `PROTOCOL_DA_PHIEN.md` §8/§8.3 (chỉ `ĐÃ VÁ THẬT` khi đóng hết mọi biểu hiện thuộc finding), xếp **`VÁ HỜ`** và mang sang `M07` (mức **`P3`**) theo `ADR-0069` Q5. |

---

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | — | 0 | `dong` |
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | P3 | 1 (`M07`) | `mo` |

*(Ghi chú lịch sử lớp theo `ADR-0069` Q4 & Q5: lớp `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` đã `dong` từ lượt 3 và không có finding mới ở lượt 4 nên không còn dòng trong `bang_lop` lượt 4 theo luật chuyển tiếp `_vl_chuyen`; vì lượt 4 kết luận `approve`, lớp `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` không tăng số lần xuất hiện ở lượt khác `approve` theo Q4 mục 1.)*

---

## Đối chiếu §7 (mục tiêu 1–4) & §8 (B1–B6, C1–C7, G1)

| Mục / Tiêu chí | Đối chiếu mã & ca trên `d100c814c` | Trạng thái |
|---|---|---|
| §7.1 (1a) | Bật khi và chỉ khi có `{KET_QUA_FILE}` (`launcher.py:2880`), thay mọi lần xuất hiện trong mọi đối số bằng `<thu_muc>/ket-qua.json` tuyệt đối (`2939`, `run_root` đã `resolve()`), 4 khoá vào `ban_ghi` lúc thay (`2882`), ghim `dfd_kq` riêng (`_FdGhim`) trước `dfd_luot` (`2985-2997`), ghim lỗi đúng `trang_thai="hong"`, đúng `ly_do_dung`, đủ `ket_thuc_utc` + `_khoa_chup_som(..., chup_truoc)` (S12), đóng `f_out`/`f_err`, ném `Chan(MA_THAM_SO, …)`; 0 lần gọi `os.open(..., dir_fd=None)` (đo trực tiếp Probe 3H) | Đạt |
| §7.1 (1b) | Đọc 1 luồng `_doc_fd_tron` sau `_cho_cay_chet_truoc_bam` (`3214-3219`); nhánh `dir_fd` dùng `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK`, phân loại `lstat` trước khi báo `khong_doc_duoc`, `fstat S_ISREG`; nhánh không `dir_fd` kiểm `_danh_tinh`, `lstat S_ISREG` + `FILE_ATTRIBUTE_REPARSE_POINT`, `os.open(..., O_BINARY)`, so `(st_dev, st_ino)` với `fstat` và `fstat S_ISREG`; Probe 3H đo sạch 7 biến thể biên (0B, >2,5MB đa khối có NUL/CRLF, Unix socket, giả lập reparse point, giả lập lệch `st_ino`, `PermissionError` cả hai nhánh, `danh_tinh_truoc=None`) | Đạt (nhánh Windows thật chờ M3) |
| §7.1 (1c) | `ma_thoat` không đổi theo trạng thái tệp kết quả; `OSError` đọc tệp không ném ra ngoài; `dfd_kq` đóng tường minh ngay ở `_phong` lỗi (`3022-3023`) và trong `try/finally` quanh `_doc_ket_qua` (`3215-3219`), còn `_FdGhim.__del__` bọc lưới an toàn cho ngoại lệ đoạn giữa (Probe 3A–3E sạch) | Đạt |
| §7.1 (1d), (1e) | Không chỗ giữ ⇒ 0 khoá `ket_qua_*`; mọi `_ghi_so` sau lúc điền bản ghi giữ 4 khoá `khong_chay` (đo cả `KeyboardInterrupt` trong `_chup_an_toan` ở Probe 3F và `{PROMPT_FILE}` thiếu `--prompt-file` ở Probe 3G); probe lỗi `e.probe` và `chay_cac_chot` không có 4 khoá; không thêm chốt vị trí | Đạt |
| §8 B1 | `r1695_thay_moi_vi_tri` + 5 đột biến (`r1695_thay_mot_lan`, `r1695_chi_doi_so_dau`, `r1695_duong_dan_tuong_doi`, `r1695_thu_muc_khac`, `r1695_doi_ten_tep`): qua `1/1`, giết `5/5` trên Linux và mô phỏng Windows | Đạt |
| §8 B2 & B4 | `r1695_bam_dung` (gộp B4 để giữ trần 450/450 dòng `ADR-0053`, đủ cả `(3, "co")` và `(0, "vang")`, `newline='\n'`) + 4 đột biến B2/B4 (`r1695_bam_truoc_cho_cay`, `r1695_bam_ten_tep`, `r1695_dem_ky_tu`, `r1695_doi_ma_thoat`, cộng `r1695_duong_dan_tuong_doi`): qua `1/1`, giết sạch trên Linux và mô phỏng Windows | Đạt |
| §8 B3 | `r1695_phan_loai` (đủ `encoding`/`errors` ở FIFO, gọi thẳng nhánh `dfd=None` cho `co`/`danh_tinh`/`thu_muc`/`vang`) + 7 đột biến (5 mang thẻ `posix` hợp lệ): Linux `7/7 OK`; mô phỏng Windows `2/2` đo được `OK`, `5` `posix` bỏ qua có lý do; tự thêm đột biến Windows `cm_win_bo_s_isreg_lstat` bị giết `OK (0, 0)` | Đạt |
| §8 B5 | `r1695_ket_thuc_som` (đã giữ `kq` tất định ở dòng `17103`, chịu `gc.collect()`) + 7 đột biến (đã gắn thẻ `posix` cho `r1695_bo_dong_fd_phong` ở dòng `17151`): Linux `7/7 OK`; mô phỏng Windows `6/6` đo được `OK`, `1` `posix` bỏ qua có lý do. *(Ghi nhận khác/thiếu ngoài bảng B1–B6: vế 2 của `M07` P3 — chưa có ca/đột biến khoá `try/finally` quanh `_doc_ket_qua` ở `launcher.py:3215-3219`, để mở cho chủ kho miễn theo ADR-0060 M1.)* | Đạt B5 (còn P3 `M07` vế 2 ngoài B1–B6) |
| §8 B6 | `r1695_chup_workspace` + 2 đột biến (`r1695_dung_lai_fd_chup` mang thẻ `posix`, `r1695_tep_trong_workspace`): qua `1/1`, Linux `2/2 OK`, mô phỏng Windows `1/1` đo được `OK` + `1` `posix` bỏ qua có lý do | Đạt |
| §7.3 (3a)–(3g) | `packet_loop.py`: hiện diện bằng `is not None`, `_doc_json` đọc 1 lần, `_vl_noi_tai`, kiểm `id` P3 bằng `re.fullmatch(r"[A-Za-z0-9_.-]+", ...)`, gom P3 trước mọi kết luận đỏ của đường khác, hai đường `and`, đường cũ & đường người giữ nguyên, dòng `MIỄN-HỆ-QUẢ  K5` đúng nguyên văn (3g), không đổi bảng `phu`; Probe 4 đo sạch 17 ca biên K4/K5 | Đạt |
| §7.4 & §8 C1–C7 | `ChotB4` tiền tố `"cong_c_k4v_"` (`9261`); giữ 3 ca `cong_c_k4_*`, 2 đột biến `c1106_k4_*`, sửa mốc 2 đột biến `r1187_*` (`11049`, `11198`); `moc_dot_bien_phai_khop_DUNG_MOT_CHO` PASS trên toàn bộ 2.183 `MUTANTS`; thu hẹp `57/57` ca qua (`BỎ QUA: 0`), `38/38` đột biến (`31 k4v_* + 2 c1106_k4* + 5 r1187_*`) giết đúng ca bằng đúng tín hiệu (0 tín dụng giả) | Đạt |
| §8 G1 | Đo phạm vi thu hẹp đều xanh: `10/10` ca `launcher_test`, `25/25` đột biến `r1695_*` Linux `(0, 0)`, mô phỏng Windows `5/5` + `(0, 7)`, kiểm neo toàn bộ `676` `DOT_BIEN` (0 hỏng) & `2.183` `MUTANTS` (PASS), `packet_loop_test` thu hẹp `57/57` + `38/38`, Ruff F delta = `0` trên cả 4 tệp, `doctrine-scan` sạch (12 tệp, 0 chỗ chép). Trọn bộ đầy đủ (`launcher_test.py`, `--dot-bien`, `packet_loop_test.py`) và `G2` (Windows M3, `full_mutant_audit` M9) chưa chạy trong phiên này (xem *Không đo được*) | Đạt phạm vi đo được; G1 trọn bộ & G2 chờ chạy |

---

## Chi tiết finding còn mở

### `M07` · P3 · `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`
- **Tệp:dòng:** `.claude/dev/launcher_test.py:17099-17106` (liên quan `.claude/dev/launcher.py:3215-3219`)
- **Cơ chế (phần còn mở sau khi vế 1 đã vá sạch):**
  - Vế 1 của lượt 3 (`r1695_ket_thuc_som:17103` giải gói `*_r1695_trong(...)` không giữ `kq`) đã được vá tất định trên `d100c814c` và xác minh qua `gc.collect()` (Probe 2).
  - Vế 2 còn mở: nửa thứ hai của bản vá `M05` trong `launcher.py:3215-3219` (`try: ban_ghi.update(_doc_ket_qua(thu_muc, dfd_kq, danh_tinh_kq)) finally: if dfd_kq is not None: dfd_kq.dong()`) hiện chưa có ca test và đột biến nào trong `launcher_test.py` khoá nó. Nếu sau này ai đó bỏ khối `try/finally` (hoặc bỏ nhánh đóng `dfd_kq.dong()` trong `finally`) thì toàn bộ 5 ca `r1695_*` vẫn xanh (`giet 0/5`), và trên đường `KeyboardInterrupt` (hay ngoại lệ `BaseException` bất ngờ trong `_doc_ket_qua`) fd ghim sẽ phải chờ `__del__` thay vì đóng tường minh ngay lập tức.
  - **Vì sao giữ mức P3 (không chặn `approve`):** (1) hành vi thực tế của mã sản phẩm `launcher.py:3215-3219` đã được xác minh trực tiếp chạy đúng ở Probe 3E (`KeyboardInterrupt` trong `_doc_ket_qua` ⇒ `open_held=[False]` ngay lập tức); (2) bản thân nhánh `try/finally` này là gia cố bổ sung từ `M05`, không thuộc bảng đột biến bắt buộc B1–B6 của `SPEC.md` §8; (3) diff hiện đã chạm đúng **450/450** dòng thêm của `ADR-0053` (không có khối `nang_tran`), nên không thể thêm ca + đột biến mới mà không vượt trần hoặc nén mã hiện hữu.
  - **Quét cả lớp (`thieu-ca-va-dot-bien-nghiem-thu-dac-ta`):** Đã đối chiếu đủ toàn bộ B1–B6 (25 đột biến `r1695_*`) và C1–C7 (31 đột biến `k4v_*` + 2 `c1106_k4*` + 5 `r1187_*`) cùng 4 đột biến tự tạo bổ sung (`cm_win_bo_s_isreg_lstat`, `cm_re_match_vs_fullmatch`, `cm_c6_newline_contains`, `cm_doc_hai_lan_parse` — tất cả bị giết sạch); không còn khoảng trống đột biến nào khác ngoài vế 2 của `M07`.
- **Phép đo:**
  - Lệnh: `PYTHONDONTWRITEBYTECODE=1 python3 -B /root/.gemini/antigravity-cli/brain/e1f9b31f-835d-4c3a-8dd5-fa5f6ee29008/scratch/probe_luot4.py 2` (chạy trên bản sao tạm ngoài `cay-kho/`).
  - Kết quả (`rc=0`):
    - Vế 1 (đã đóng): `M07 part 1 neutral + gc.collect(): ('qua', 'r1695_ket_thuc_som')` và `r1695_bo_dong_fd_phong OK giet 1/1: r1695_ket_thuc_som` `(0, 0)`.
    - Vế 2 (còn mở):
      - `cm_bo_try_finally_doc_kq     SAI  giet 0/5: (khong ca nao chet)`
      - `cm_bo_dfd_kq_dong_o_doc      SAI  giet 0/5: (khong ca nao chet)`
    - Xác minh mã sản phẩm (`Probe 3E`): `3E KeyboardInterrupt in _doc_ket_qua: KeyboardInterrupt open_held: [False]`.
- **Đề xuất vá theo lớp (`thieu-ca-va-dot-bien-nghiem-thu-dac-ta`):**
  - **Đường rẻ nhất (khuyến nghị cho packet này — miễn P3 có căn cứ):** Chủ kho miễn P3 `M07` neo exact SHA `d100c814cab24e6eb55ab45b0b62c43ebf81a044` theo `ADR-0060` M1 (`mien_p3: d100c814cab24e6eb55ab45b0b62c43ebf81a044 offline:M07`), giữ nguyên diff ở 450/450 dòng của `ADR-0053`, và nếu muốn khoá thêm về sau thì đưa vào packet kế nhiệm (vd cùng packet tài liệu mục tiêu 5 đã tách theo `ADR-0069` Q3).
  - **Nếu chọn vá bằng mã (ở packet kế nhiệm hoặc nếu nén dòng):**
    - **Vá ở đâu:** `.claude/dev/launcher_test.py` (`r1695_ket_thuc_som` và bảng `DOT_BIEN`), vì đây là nơi đã gom ca kiểm vòng đời fd `dfd_kq`.
    - **Vá thế nào:** Thêm một khối trong `r1695_ket_thuc_som` tiêm `KeyboardInterrupt` vào `m._doc_ket_qua` (bọc `m.lenh_run(a)` trực tiếp, bắt `KeyboardInterrupt as ki` và giữ `ki` trong biến cục bộ, rồi kiểm `for f in fds: with contextlib.suppress(OSError): bang(not os.fstat(f), ...)`), kèm một mục `DOT_BIEN` bỏ `try/finally` quanh `_doc_ket_qua` và **bắt buộc gắn thẻ thứ tư `("posix", "khong dir_fd thi dfd_kq luon None")`** như `r1695_bo_dong_fd_phong`.
    - **Ca test khoá nó:** Chạy `r1695_ket_thuc_som` và đột biến mới trên cả Linux (`OK giet 1/1`, kể cả khi tiêm `gc.collect()`) lẫn mô phỏng Windows (`KHONG DO DUOC` có lý do, `hong=0`).
    - **Bản vá này có thể đẻ ra gì:** (1) Vượt trần 450 dòng của `ADR-0053` nếu thêm vào packet hiện hành mà không nén dòng khác; (2) tái sinh lớp `M06` (`tuong-thich-windows-ca-va-dot-bien-launcher`) nếu quên gắn thẻ `("posix", ...)` cho đột biến mới; (3) lưu ý `_r1695_trong` bắt `except Exception` không bắt `KeyboardInterrupt` (vốn là `BaseException`), nên phải gọi `m.lenh_run(a)` trực tiếp để không làm rò `KeyboardInterrupt` chưa bắt thành tín dụng giả.

---

## Đã kiểm và sạch

### 1. Bằng chứng thực thi đã đo độc lập (không nhận lời khai)

- **Head SHA:** `d100c814cab24e6eb55ab45b0b62c43ebf81a044` · **Tree hash:** `ef5a6653225d3134e74a5e01b224e0e4e42df38c` · **Base SHA:** `a47f405c179941db9352d275d7a93589bb8bdc48`.
- **Provider / Surface / Transport:** `google_antigravity` (`model_family: gemini`) · `antigravity_cli` · `machine/local` (đọc-chỉ trên `cay-kho/`, Linux `6.18.44-fc-v3140` x86_64, `uid=0`, Python `3.13.18`, Ruff `0.16.9`).

| Phép đo | Lệnh (tóm tắt) | Mã thoát | Kết quả dương (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| Preflight SHA, tree, SPEC băm, `write_set_hash`, `numstat`, `diff.patch`, `diff_luot3.patch`, hiệu lực `ADR-0053` | `git rev-parse HEAD HEAD^{tree} that/master`, `git status --porcelain --ignored`, `git diff --numstat a47f405c..d100c814`, `sha256sum SPEC.md`, `diff -u` với `diff.patch` & `diff_luot3.patch`, 3 lệnh hiệu lực `ADR-0053@8ab10079…` | 0 | **passed:** HEAD `d100c814…`, tree `ef5a6653…`, base `a47f405c…`, SPEC sha256 `44c80cb7…` khớp `LEASE.yaml`, `write_set_hash` `94208798…` khớp `LEASE.yaml`, 4 tệp `+450/−11` (≤ 6 tệp, ≤ 450 dòng), `diff.patch` & `diff_luot3.patch` lệch `0` dòng, `ADR-0053` hiệu lực `3/3`, `git status --porcelain --ignored` sạch trước và sau đo · `failed: 0`, `skipped: 0`, `not_run: 0` |
| 5 ca `r1695_*` + 2 ca `r1122_*` + 3 ca hồi quy `r1252_*` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/launcher_test.py --lap-ca <ten> --lan 1` (10 lệnh) | 0 (10/10) | **passed: 10/10** (`r1695_thay_moi_vi_tri`, `r1695_bam_dung`, `r1695_phan_loai`, `r1695_ket_thuc_som`, `r1695_chup_workspace`, `r1122_con_python_giai_ma_utf8`, `r1122_khong_assert_tran_trong_ca`, `r1252_mo_thu_muc_luot_dung_mot_lan`, `r1252_ket_thuc_som_du_khoa`, `r1252_doi_to_tien_thu_muc_luot`) · `failed: 0`, `skipped: 0`, `not_run: 0` |
| 25 đột biến `r1695_*` của `launcher_test` (Linux) + kiểm neo toàn bộ 676 `DOT_BIEN` | Nạp `launcher_test`, thu hẹp `DOT_BIEN` theo tiền tố `r1695_`, làm rỗng `DOT_BIEN_HOOK`/`DOT_BIEN_HARNESS`, gọi `chay_dot_bien()`; kèm quét neo toàn bộ 676 `DOT_BIEN` | 0 | **passed: 25/25** (`chay_dot_bien() -> (0, 0)`, 7 mang thẻ `posix` gồm `r1695_bo_dong_fd_phong`, tổng `15/676` `DOT_BIEN` / `15/901` tổng, `_dot_bien_du_san(676, 15) == True`, mọi đột biến giết đúng ca đích bằng `TinHieuChotCa`); kiểm neo toàn bộ `676` `DOT_BIEN`: `0` hỏng · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Mô phỏng Windows cho 5 ca & 25 đột biến `r1695_*` + 1 đột biến tự tạo Windows (`Probe 1`, bản sao ngoài `cay-kho/`) | `PYTHONDONTWRITEBYTECODE=1 python3 -B probe_luot4.py 1` (`LA_WINDOWS=True`, `_CO_DIR_FD=False`, bỏ `os.mkfifo`, `PermissionError` khi `os.open` thư mục) | 0 | **passed:** `5/5` ca `r1695_*` `qua`, `18/18` đột biến không thẻ `posix` giết `OK`, `cm_win_bo_s_isreg_lstat` giết `OK (0, 0)` · **failed: 0** · **skipped: 7/25** có thẻ `posix` hợp lệ (`r1695_theo_symlink`, `r1695_bo_s_isreg`, `r1695_ton_tai_truoc_symlink`, `r1695_bo_nonblock`, `r1695_mo_theo_duong_dan`, `r1695_bo_dong_fd_phong`, `r1695_dung_lai_fd_chup`), `WIN_SIM DOT_BIEN result: (0, 7)` · `not_run: 0` |
| Đo trực tiếp `M07` vế 1 (với `gc.collect()`) & vế 2 (`Probe 2`, bản sao ngoài `cay-kho/`) | `PYTHONDONTWRITEBYTECODE=1 python3 -B probe_luot4.py 2` | 0 | Vế 1: **passed** (`r1695_ket_thuc_som` nền + `gc.collect()` `qua`; `r1695_bo_dong_fd_phong` + `gc.collect()` `OK giet 1/1`, `(0, 0)`). Vế 2: **failed (đúng hiện trạng P3 mở `M07`)** — `cm_bo_try_finally_doc_kq` `SAI giet 0/5`, `cm_bo_dfd_kq_dong_o_doc` `SAI giet 0/5` (`(2, 0)`) |
| `packet_loop_test` thu hẹp (`cong_c_k4*` + 15 ca hồi quy/r1187/mc/mốc) & 38 đột biến (`k4v_*`, `c1106_k4*`, 5 `r1187_*`) | Nạp `packet_loop_test`, thu hẹp `CASES` (57 ca) và `MUTANTS` (38 đột biến), gọi `_legacy_main()`; kèm chạy trực tiếp `moc_dot_bien_phai_khop_DUNG_MOT_CHO` trên toàn bộ 2.183 `MUTANTS` | 1 *(tạo tác AC 18 do lọc `MUTANTS`, không phải finding)* | **passed: 57/57** ca (`BỎ QUA: 0`, gồm `moc_dot_bien_phai_khop_DUNG_MOT_CHO` PASS trên toàn bộ 2.183 `MUTANTS`), **38/38** đột biến giết đúng ca đích và giữ sống mọi đối chứng khác họ (0 tín dụng giả) · `failed: 0` (trừ tạo tác lọc AC 18), `skipped: 0`, `not_run: 0` |
| Ruff `--select F` (JSON exact count, delta so nền `a47f405c`) | `ruff check --select F --no-cache --output-format json <file>` vs `git show a47f405c:<file> \| ruff check --select F … -` | 0 | **passed:** Delta = **0** trên cả 4 tệp (`launcher.py` `0→0`, `launcher_test.py` `5→5`, `packet_loop.py` `3→3`, `packet_loop_test.py` `13→13`) · `failed: 0`, `skipped: 0`, `not_run: 0` |
| `doctrine-scan` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/packet_loop.py doctrine-scan --root cay-kho` | 0 | **passed:** `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine` · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Phân loại Windows M3 & vùng M9 máy kiểm | `packet_loop._phan_loai_windows(...)` và `packet_loop._cham_m9(...)` | 0 | **passed:** `_phan_loai_windows == "required"`, `_cham_m9 == True` |
| Phản chứng vòng đời fd & biên `_doc_ket_qua` (`Probe 3`, 3A–3H) | `PYTHONDONTWRITEBYTECODE=1 python3 -B probe_luot4.py 3` | 0 | **passed:** 3A `_FdGhim` đóng đúng 1 lần; 3B chạy thường `inheritable=[False]`, `open_after=[False]`; 3C `_phong` OSError kèm `chup=True` `open_held=[False, False]`; 3D `_phong` ValueError `open_held=[False]`; 3E `KeyboardInterrupt` trong `_doc_ket_qua` `open_held=[False]`; 3F `KeyboardInterrupt` trong `_chup_an_toan` `rc=130`, `bi_ngat`, 4 khoá `khong_chay`; 3G `{PROMPT_FILE}` thiếu `--prompt-file` `MA_THAM_SO`, 4 khoá `khong_chay`; 3H 7 biến thể biên `_doc_ket_qua` đạt hết, `os.open(..., dir_fd=None)` = `0` |
| Phản chứng biên K4/K5 (`Probe 4`, 17 ca) & đột biến tự tạo `packet_loop.py` (`Probe 5`, 3 đột biến) | `PYTHONDONTWRITEBYTECODE=1 python3 -B probe_luot4.py 4 5` | 0 | **passed: 17/17** ca biên (14 ca lỗi fail-closed `rc=12`: thiếu/sai kiểu `packet_id` lease, `id` P3 chứa `\n`/`:`/số Unicode `٠٧`, trộn P3 hợp lệ+lỗi vẫn báo `K5 offline:F07`, thiếu `run.json` vẫn báo `K5 offline:F07`, `run.json` dạng `[]`, `ket_qua_sha256` chữ hoa, `ma_thoat: 0.0`, `Infinity`, `stdout` rỗng / đối số `--offline-stdout ""` kèm `ket-qua`, đường người + `run.json` đứng một mình, K3 đỏ giữ K5 trong `phu`; 2 ca miễn `rc=0`: `MIỄN-THỪA K4` không in `MIỄN-HỆ-QUẢ`, miễn K3+K4 in đủ cả hai dòng `MIỄN-HỆ-QUẢ`) và **3/3** đột biến tự tạo (`cm_re_match_vs_fullmatch`, `cm_c6_newline_contains`, `cm_doc_hai_lan_parse`) bị giết sạch bằng `ChotB4` |

### 2. Bất biến an ninh đã xác minh sạch trên mã
- **`launcher.py` (`_doc_ket_qua`, `_doc_fd_tron`, `_FdGhim`, `lenh_run`):** Không có đường nào để `run.json` ghi `ket_qua_trang_thai: "co"` với băm khác nội dung thực của `ket-qua.json` trong thư mục lượt đã ghim (trong mô hình tin cậy đã khai ở `SPEC.md` §14). `_cap_id` tạo thư mục lượt nguyên tử; `dfd_kq` mở `O_DIRECTORY | O_NOFOLLOW` (kèm `O_CLOEXEC`) trước khi sinh con, tách hoàn toàn khỏi `dfd_luot`; không gọi `os.open(..., dir_fd=None)`; phân loại `lstat`/`fstat` đứng trước nhánh `khong_doc_duoc`; `dfd_kq` đóng tường minh trên nhánh `_phong` lỗi (`3022-3023`) và trong `try/finally` quanh `_doc_ket_qua` (`3215-3219`), còn `_FdGhim.__del__` là lưới an toàn; mọi đường thoát sớm sau khi điền `ban_ghi` đều giữ đủ 4 khoá `ket_qua_*` ở trạng thái `khong_chay`; `S12` giữ nguyên vẹn.
- **`packet_loop.py` (`k4()`, `k5()`, `MIỄN-HỆ-QUẢ`):** Không có đường nào để K4 đạt khi chưa có bằng chứng approve hợp lệ cho đúng `packet_id` và `head` `H`; `_doc_json` đọc đúng 1 lần trên cùng mảng byte (từ chối khoá trùng, `NaN`, `Infinity`, `-Infinity`); `_vl_noi_tai` cưỡng chế `schema == "verdict_lop.v1"`, `loai == "ma"` (hệ quả từ `doi_tuong` 40 hex) và cấm `approve` còn lớp mở P0–P2; P3 được gom trước mọi kết luận đỏ của đường người hay đường stdout; đưa cả hai đường thì bắt buộc cả hai đạt (`and`); cờ hiện diện bằng `is not None` (chuỗi rỗng không bị nuốt thành vắng); đường cũ (chỉ stdout) và đường người giữ nguyên hành vi; dòng `MIỄN-HỆ-QUẢ  K5` khớp nguyên văn §7 (3g); không sửa bảng `phu`.

---

## Không đo được
- **Thực thi thật trên Windows (`windows: required`, M3 và `launcher-windows.yml`):** Môi trường review là Linux (`uid=0`), lượt Windows M3 trên máy chủ kho chưa chạy (`not_run`). Chưa đo trực tiếp trên nhân Windows thật hành vi `os.lstat` với NTFS reparse point thật (`FILE_ATTRIBUTE_REPARSE_POINT`), `(st_dev, st_ino)` trên NTFS, `os.O_BINARY`, khoá thư mục A10 thật ở `os.rename`, và chạy trọn `launcher_test.py` + `launcher_test.py --dot-bien` + `packet_loop_test.py` trên Windows. (Nhánh không `dir_fd` và bộ ca/đột biến `r1695_*` trên nhánh Windows đã được đo qua mô phỏng ở `Probe 1` và `Probe 3H`.)
- **Trọn bộ suite đầy đủ (`G1` toàn phần) và `full_mutant_audit` M9 (`G2`):** Lượt review này chạy phạm vi thu hẹp theo chỉ dẫn giao việc (`10` ca `launcher_test`, `25` đột biến `r1695_*` trên Linux và mô phỏng Windows, kiểm neo toàn bộ `676` `DOT_BIEN` và `2.183` `MUTANTS`, `57` ca & `38` đột biến K4/r1187 của `packet_loop_test`, Ruff F, `doctrine-scan`, và 5 probe phản chứng). Trọn `launcher_test.py`, trọn `launcher_test.py --dot-bien`, trọn `packet_loop_test.py` và workflow CI `ci-dot-bien-du.yml` là `not_run` trong phiên này (executor khai đang chạy lúc bàn giao, chưa có số).
- **Quyền đọc tệp trên tài khoản POSIX không phải root:** Container review chạy với `uid=0`, không đo trực tiếp `chmod 0o000` ở mức nhân (đã đo nhánh `PermissionError` qua tiêm vào `os.open` ở Probe 3H và `_doc_fd_tron` ở `r1695_phan_loai`).
- **Tài nguyên GitHub / mạng:** Không gọi dịch vụ mạng theo quy tắc review; không xác minh trạng thái PR/CI từ xa.

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Khớp nguyên văn tệp `out/ma-4.json` (xác minh qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/ma-4.json --truoc ma-3.json`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "ma",
  "luot": 4,
  "doi_tuong": "d100c814cab24e6eb55ab45b0b62c43ebf81a044",
  "luc": "2026-12-20T00:32:07Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "M07",
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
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
      "finding_ids": [
        "M07"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M06",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "launcher_test.py:17151 đã gắn phần tử thứ tư `(\"posix\", \"khong dir_fd thi dfd_kq luon None (#1695 M06)\")` cho đột biến `r1695_bo_dong_fd_phong` với +0 dòng thêm (diff giữ nguyên 450/450 dòng của ADR-0053). Tự đo trên `d100c814c`: (1) trên Linux (`chay_dot_bien()` thu hẹp 25 đột biến `r1695_*`): 25/25 `OK`, `r1695_bo_dong_fd_phong` giết 1/1 `r1695_ket_thuc_som`, trả `(0, 0)`; (2) trên bản mô phỏng Windows (`probe_luot4.py` Probe 1: `LA_WINDOWS=True`, `_CO_DIR_FD=False`, bỏ `os.mkfifo`, `PermissionError` khi mở thư mục): 5/5 ca `r1695_*` `qua`, 18/18 đột biến không gắn thẻ `posix` giết `OK`, 7/7 đột biến `posix` (gồm `r1695_bo_dong_fd_phong`) bỏ qua có lý do (`KHONG DO DUOC`), trả `(0, 7)` (`hong=0`); tổng thẻ `posix` toàn `DOT_BIEN` là 15/676 (15/901 tính cả HOOK/HARNESS), `_dot_bien_du_san(676, 15) == True`; đột biến tự tạo nhánh Windows `cm_win_bo_s_isreg_lstat` bị `r1695_phan_loai` giết `OK (0, 0)`."
    },
    {
      "finding_id_truoc": "M07",
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "nhan": "VÁ HỜ",
      "bang_chung": "M07 gồm hai vế; bản vá trên `d100c814c` chỉ đóng vế 1 và chủ ý để mở vế 2 do diff đã chạm đúng trần 450/450 dòng thêm của ADR-0053 (không khối `nang_tran`). Tự đo (`probe_luot4.py` Probe 2): (1) Vế 1 ĐÃ ĐÓNG TẤT ĐỊNH — `launcher_test.py:17103` đổi sang `kq, so = _r1695_trong(...); du_khoa(\"phong\", kq, so)` giữ tham chiếu `kq` suốt vòng `for f in fds:`; khi tiêm `gc.collect()` ngay trước `for f in fds:` trên bản sao ngoài `cay-kho/`, ca nền `r1695_ket_thuc_som` vẫn `qua` và đột biến `r1695_bo_dong_fd_phong` vẫn bị giết tất định `OK giet 1/1` `(0, 0)` (không sinh lỗi mới). (2) Vế 2 CHƯA VÁ — nhánh `try/finally` quanh `_doc_ket_qua` (`launcher.py:3215-3219`) vẫn chưa có ca/đột biến khoá: cả hai đột biến tự tạo `cm_bo_try_finally_doc_kq` và `cm_bo_dfd_kq_dong_o_doc` đều sống sót `SAI giet 0/5` trước cả 5 ca `r1695_*` (`(2, 0)`). Tuy nhiên mã sản phẩm ở `launcher.py:3215-3219` đã được đo trực tiếp chạy đúng (`Probe 3E`: tiêm `KeyboardInterrupt` trong `_doc_ket_qua` ⇒ `dfd_kq` đóng ngay khi ngoại lệ đang được giữ, `open_held=[False]`). Theo PROTOCOL §8/§8.3, mới đóng một trong hai vế nên xếp `VÁ HỜ` và mang sang `M07` ở mức `P3` để chủ kho quyết miễn neo exact SHA theo ADR-0060 M1 (`mien_p3: d100c814cab24e6eb55ab45b0b62c43ebf81a044 offline:M07`)."
    }
  ]
}
```
