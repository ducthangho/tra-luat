VERDICT: request_changes

# Review mã lượt 1 — `K4-VERDICT-CO-BAM` r4 (Issue #1695)

## Định danh, preflight & môi trường đo
- **SHA ứng viên đã review:** `71de0726773454e6c6e9c6e46bc39f8de228171c` (tree `9003e77cfd57df7a0ecc37ced1b7ac8298315bc1`), checkout detached chỉ đọc tại `cay-kho/`.
- **SHA nền:** `a47f405c179941db9352d275d7a93589bb8bdc48` (`that/master` / `origin/master`).
- **Kích thước diff (`git diff --numstat`):** 4 tệp trong `effective_write_set`, **+449 / −9** (`.claude/dev/launcher.py` +74/−0; `.claude/dev/launcher_test.py` +177/−0; `.claude/dev/packet_loop.py` +34/−8; `.claude/dev/packet_loop_test.py` +164/−1). Hợp lệ dưới trần `ADR-0053` (≤ 6 tệp / ≤ 450 dòng thêm); `write_set_hash` tự tính khớp `LEASE.yaml` (`94208798226e277b07df2f84461822c1557c676e44303d20af9871f48cc6c18b`). **Cảnh báo ngân sách dòng cho lượt vá:** hiện đã ở **449/450** (+1 dòng là chạm trần `ADR-0053`, và packet mang `tran_dung_som: ADR-0069` nên không dùng khối `nang_tran`); lượt vá cần nén/gom gọn phần test đã thêm để giữ tổng dòng thêm ≤ 450.
- **Đặc tả đóng băng:** `SPEC.md` (r4, thu hẹp), `sha256sum`: `44c80cb7c0627d055f4df2e4725b04134f557f751163354d8d51b4a1f4e9caa8` (khớp `LEASE.yaml` `spec_hash` / `spec_sha256_required`).
- **Lease:** `k4-verdict-co-bam-r4-g1-claude` (`review_class: sensitive`, `windows: required`, `base_sha: a47f405c179941db9352d275d7a93589bb8bdc48`).
- **Thời điểm & môi trường đo:** `2026-12-19T18:38:58Z`, Linux (`uid=0`), Python `3.13.18`, Ruff `0.16.9`, chỉ đọc trên `cay-kho/` (chạy với `PYTHONDONTWRITEBYTECODE=1` và `python3 -B`, không gọi mạng; mọi bản sao đột biến/phản chứng đặt ngoài `cay-kho/`).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine/local` (độc lập với executor `claude` / `claude_code`).
- **Phân loại Windows (`ADR-0060` M3, theo đúng thứ tự, dừng ở bước đầu khớp):**
  1. Bước 1 (làn lưu trữ M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): **không khớp** (diff sửa 4 tệp `.claude/dev/*.py`).
  2. Bước 2 (`required` khi diff chạm `.claude/dev/**`, hoặc thêm/sửa dòng chứa `encoding=`/`subprocess`/… trong tệp `*.py`, hoặc đặc tả khai `windows: required`): **khớp cả ba điều kiện** (4 tệp `.claude/dev/**`; thêm dòng chứa `encoding=` và `subprocess` trong `.claude/dev/launcher_test.py`; `SPEC.md` dòng 7 khai `windows: required`).
  ⇒ **Chốt: `windows: required`** (dừng ở bước 2; đối chiếu máy: `packet_loop._phan_loai_windows(...) == "required"`). Lượt Windows M3 trên máy chủ kho chưa chạy.
- **Kiểm tra P3 `S12` của `VERDICT_DAC_TA_4.md` ("S12 vá khi thi công"):** **`ĐÃ VÁ THẬT`** trên mã và ca:
  - `launcher.py:2985–2990`: nhánh `ghim lỗi` điền `ket_thuc_utc=_bay_gio().isoformat()` (dòng 2986) và `**_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)` (dòng 2987); mở `dfd_kq` (dòng 2981) TRƯỚC `dfd_luot` (dòng 2995) nên khi ghim lỗi thì `dfd_luot` chưa từng được mở; đóng `f_out`/`f_err` rồi ném `Chan(MA_THAM_SO, …)`.
  - `launcher_test.py:17083–17088`: ca `r1695_ket_thuc_som` đường `ghim lỗi` chạy kèm `chup=True`, khẳng định `so.get("ket_thuc_utc")` và `so.get("snapshot_truoc_sha256")`, và có đột biến `r1695_ghim_bo_moc_chup` (`17142–17145`, giết 1/1).
- **Tổng hợp kết luận:** **`request_changes`** — mở **5 finding (`0 P0`, `0 P1`, `4 P2`, `1 P3`) thuộc 3 lớp mở** (2 lớp P2 chặn approve theo `ADR-0060` M1 và `ADR-0068`; phần lõi logic an ninh của `launcher.py` `_doc_ket_qua` và `packet_loop.py` `k4` đạt yêu cầu thiết kế, nhưng có lỗi vỡ gate Windows ở `launcher_test.py`, thiếu nghiệm thu bắt buộc của §8 ở cả hai tệp test, và rò fd `dfd_kq` trên đường ngoại lệ của `lenh_run`).

---

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | P2 | 2 (`M01`, `M02`) | `mo` |
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | P2 | 2 (`M03`, `M04`) | `mo` |
| `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` | P3 | 1 (`M05`) | `mo` |

---

## Đối chiếu §7 (mục tiêu 1–4) & §8 (B1–B6, C1–C7, G1)

| Mục / Tiêu chí | Đối chiếu mã & ca trên `71de0726` | Trạng thái |
|---|---|---|
| §7.1 (1a) | Bật đúng khi có `{KET_QUA_FILE}`, thay mọi chỗ trong mọi đối số bằng đường tuyệt đối `<thu_muc>/ket-qua.json`, 4 khoá vào `ban_ghi` lúc thay, ghim `dfd_kq` riêng trước `dfd_luot`, ghim lỗi đúng `hong`/`ly_do_dung`/`ket_thuc_utc`/`_khoa_chup_som(..., chup_truoc)`/`MA_THAM_SO`, không `os.open(..., dir_fd=None)` | Đạt |
| §7.1 (1b) | Đọc 1 luồng `_doc_fd_tron` sau `_cho_cay_chet_truoc_bam`; nhánh `dir_fd` dùng `O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK`, `lstat` trước khi báo `khong_doc_duoc`, `fstat S_ISREG`; nhánh không `dir_fd` kiểm `_danh_tinh`, `lstat S_ISREG` + `FILE_ATTRIBUTE_REPARSE_POINT`, `os.open(..., O_BINARY)`, so `(st_dev, st_ino)` và `fstat S_ISREG` | Đạt (nhánh không `dir_fd` chưa chạy Windows thật; xem `M02` về 0% độ phủ Linux) |
| §7.1 (1c) | `ma_thoat` giữ nguyên, `OSError` đọc tệp không ném ra ngoài; nhưng `dfd_kq` thiếu `try ... finally` bảo vệ vòng đời từ dòng 2981 đến 3210 ⇒ rò fd khi gặp ngoại lệ (`M05`) | Lệch (`M05`, P3) |
| §7.1 (1d), (1e) | Không chỗ giữ ⇒ 0 khoá `ket_qua_*`; mọi `_ghi_so` sau lúc điền bản ghi giữ 4 khoá `khong_chay`; probe lỗi `e.probe` và `chay_cac_chot` không có 4 khoá; không thêm chốt vị trí | Đạt |
| §8 B1 | `r1695_thay_moi_vi_tri` + 5 đột biến: qua 1/1, giết 5/5 | Đạt |
| §8 B2 | `r1695_bam_dung` + 3 đột biến: xanh trên Linux, nhưng **ghi `open(..., 'w')` không `newline='\n'` ⇒ đỏ tất định trên Windows** (`M01`); cũng chưa so `ket_qua_tep` trực tiếp bằng đường con nhận trong chính `r1695_bam_dung` (đã so ở B1) | Lệch (`M01`, P2) |
| §8 B3 | `r1695_phan_loai` + 7 đột biến: xanh trên Linux, nhưng **6/7 đột biến sống sót trên Windows** (thiếu thẻ `("posix", ...)` / A10 rename lock), và nhánh không `dir_fd` (`launcher.py:1266–1274`) có 0% độ phủ trên Linux (`M02`) | Lệch (`M02`, P2) |
| §8 B4 | `r1695_ma_thoat_giu_nguyen` + 1 đột biến: qua 1/1, giết 1/1 | Đạt |
| §8 B5 | `r1695_ket_thuc_som` + 5 đột biến (gồm S12): xanh trên Linux, nhưng **đo sai đường `prompt đổi`** (dùng nhánh thiếu `--prompt-file` thay vì `MA_PROMPT`), `r1695_bo_thoat_ghim` không sinh con, và **thiếu đột biến `dir_fd=None` khi ghim lỗi** (`M04`) | Lệch (`M04`, P2) |
| §8 B6 | `r1695_chup_workspace` + 2 đột biến: xanh trên Linux, nhưng **`r1695_dung_lai_fd_chup` sống sót trên Windows** vì cả `dfd_luot` lẫn `dfd_kq` đều là `None` (`M02`) | Lệch (`M02`, P2) |
| §7.3 (3a)–(3g) | `packet_loop.py` `k4()` (3926–3964), `MIỄN-HỆ-QUẢ` (4077–4078), parser `--offline-ket-qua` (7967–7968): đúng đầy đủ cả 7 vế; đã kiểm biên bằng Probe 6A | Đạt |
| §7.4 & §8 C1, C3, C4, C5, C7 | Đã thêm `"cong_c_k4v_"` vào nhánh `ChotB4` (`packet_loop_test.py:9261`); giữ nguyên 3 ca `cong_c_k4_*` và 2 đột biến `c1106_k4_*`; C1, C3, C4, C5, C7 đủ ca và đột biến, qua và giết sạch | Đạt |
| §8 C2 | Đủ ca trường/JSON và 12 đột biến, nhưng **`_k4v_doc_mot_lan` thiếu vế thứ hai: "tệp đổi nội dung ở lần mở thứ hai ⇒ K4 vẫn kết luận theo lần đọc đầu"** (`M03`) | Lệch (`M03`, P2) |
| §8 C6 | **Thiếu hoàn toàn** cả ca test (`stdout JSON một dòng` dạng #1774 không có `--offline-ket-qua` ⇒ K4 đỏ) lẫn đột biến (`nới phép so dòng cuối sang "chứa chuỗi"`) (`M03`) | Thiếu (`M03`, P2) |
| §8 G1 | Ruff F delta = 0 trên cả 4 tệp; `doctrine-scan` sạch (12 tệp, 0 chỗ chép); thu hẹp `r1695_*` 6/6 + 23/23 trên Linux; thu hẹp `packet_loop_test` 46/46 + 32/32 (ghi chú: lời khai executor nêu "33/33", trong khi đúng bộ lọc `k4v_` + `c1106_k4` có 32 đột biến; 33 là do dính thêm `kg_k40_bo_break`). Trọn suite đầy đủ chưa chạy ở lượt review này (xem *Không đo được*) | Đo từng phần |

---

## Chi tiết từng finding

### `M01` · P2 · `tuong-thich-windows-ca-va-dot-bien-launcher`
- **Tệp:dòng:** `.claude/dev/launcher_test.py:17003-17008`
- **Cơ chế:** Trong `r1695_bam_dung` (tiêu chí B2), biến `nd = "kết quả review — đạt\n"` chứa ký tự xuống dòng `\n`, và tiến trình con ghi tệp bằng `open(sys.argv[1],'w',encoding='utf-8').write({nd!r})` không truyền `newline='\n'` (và không dùng chế độ nhị phân `'wb'`). Trên Windows, `open(..., 'w')` mặc định `newline=None` dịch `\n` thành `\r\n` (31 byte thay vì 30 byte, SHA-256 khác hẳn). Vì `launcher.py` `_doc_ket_qua` mở tệp ở chế độ nhị phân (`os.O_RDONLY | getattr(os, "O_BINARY", 0)`), `run.json` ghi đúng 31 byte và băm CRLF trên đĩa, trong khi `r1695_bam_dung` so với `b = nd.encode("utf-8")` (30 byte LF). Kết quả: `r1695_bam_dung` sẽ **đỏ tất định trên mọi lượt Windows** (cả M3 lẫn `launcher-windows.yml`), đồng thời kéo 4 đột biến nhắm nó (`r1695_duong_dan_tuong_doi`, `r1695_bam_truoc_cho_cay`, `r1695_bam_ten_tep`, `r1695_dem_ky_tu`) thành `SAI - KHONG DO DUOC (neutral do)`. Đây là cùng cơ chế từng bị bắt P2 ở #1116 (`packet_loop_test.py:9313` `_c1106_crlf`).
- **Phép đo:**
  - Lệnh: chạy script phản chứng `probe_1695.py` (Probe 1: ghi `nd` với `newline="\r\n"` rồi gọi `launcher._doc_ket_qua` ở cả hai chế độ `dfd` và `du_phong`) và `probe_win_and_mutants.py` (Probe 4: tạo bản sao `launcher_test.py` thay `open(..., 'w', encoding='utf-8')` thành `newline='\r\n'` như mặc định Windows, đặt `LA_WINDOWS = True`, `_CO_DIR_FD = False`, gọi `cham_mot_ca(r1695_bam_dung)`).
  - Kết quả (`rc=0`):
    - Probe 1: `expected LF len=30 sha=294d1a67dfb8755e` vs `actual CRLF (dfd) len=31 sha=ac9918eea8da926d match=False` và `actual CRLF (win) len=31 sha=ac9918eea8da926d match=False`.
    - Probe 4: `r1695_bam_dung with simulated Windows CRLF: ('giet', 'r1695_bam_dung')` (ca đỏ ở trạng thái neutral!).
- **Đề xuất vá theo lớp (gộp lớp `tuong-thich-windows-ca-va-dot-bien-launcher` cùng `M02`):** xem cuối `M02`.

### `M02` · P2 · `tuong-thich-windows-ca-va-dot-bien-launcher`
- **Tệp:dòng:** `.claude/dev/launcher_test.py:17019-17056`, `17127-17134`, `17146` (liên đới `.claude/dev/launcher.py:1263-1277`)
- **Cơ chế:**
  1. Workflow `.github/workflows/launcher-windows.yml:106` chạy `python .claude/dev/launcher_test.py --dot-bien` trên `windows-latest`, và packet khai `windows: required`. Toàn bộ 23 mục `r1695_*` trong `DOT_BIEN` đều không có phần tử thứ tư `("posix", <lý do>)` (khác tiền lệ `r1252_ghi_de_dich_truc_tiep` ở `launcher_test.py:17361`), trong khi ca đích `r1695_phan_loai` và `r1695_chup_workspace` không trả `"bo qua"` trên Windows. Khi chạy trên Windows (`_CO_DIR_FD = False`, `LA_WINDOWS = True`, không `os.mkfifo`, `os.rename(D, D+'-goc')` ném `PermissionError` do A10 tệp `stdout.log`/`stderr.log` đang mở):
     - `r1695_theo_symlink`, `r1695_ton_tai_truoc_symlink`, `r1695_bo_nonblock`, `r1695_mo_theo_duong_dan` đột biến bên trong `if dfd is not None:` — nhánh không bao giờ thực thi trên Windows ⇒ **sống sót**;
     - `r1695_bo_s_isreg` chỉ đột biến `if not stat.S_ISREG(st_f.st_mode):` ở `launcher.py:1276`, đứng SAU khi dòng `1270` (`not stat.S_ISREG(st_l.st_mode)`) của nhánh Windows đã chặn thư mục trước ⇒ **sống sót**;
     - `r1695_bo_danh_tinh` bỏ kiểm `_danh_tinh(thu_muc) != danh_tinh_truoc` ở `launcher.py:1264`, nhưng trên Windows tiến trình con gặp `PermissionError` A10 ở `os.rename`, thoát 0 không tạo `ket-qua.json` ⇒ `ket_qua_trang_thai == "vang" != "co"` ⇒ ca qua êm mà không hề kiểm `_danh_tinh` ⇒ **sống sót**;
     - `r1695_dung_lai_fd_chup` thay `dfd_kq` bằng `dfd_luot if dfd_luot is not None else dfd_kq`, nhưng trên Windows cả hai đều là `None` ⇒ đột biến tương đương ⇒ **sống sót**.
  2. Cùng gốc đó trên Linux: `r1695_phan_loai` chỉ chạy nhánh `_CO_DIR_FD = False` (`du_phong`) cho ĐÚNG ca tráo thư mục — vốn thoát ngay ở `launcher.py:1265` (`_danh_tinh != danh_tinh_truoc`). Vì vậy mọi dòng còn lại của nhánh Windows (`launcher.py:1266–1274`: `os.lstat`, `vang`, `S_ISREG(st_l)`, `FILE_ATTRIBUTE_REPARSE_POINT`, `os.open(..., O_BINARY)`, so `(st_dev, st_ino)`) có **0% độ phủ trên Linux**.
- **Phép đo:**
  - Lệnh: `python3 -B probe_win_and_mutants.py` (Probe 4: chạy 23 đột biến `r1695_*` qua `chay_dot_bien()` trên bản sao `launcher.py`/`launcher_test.py` mô phỏng Windows `_CO_DIR_FD=False`, `LA_WINDOWS=True`, tắt `mkfifo`, giả lập `PermissionError` A10 tại `os.rename`, đã bỏ lỗi CRLF của `M01` để cô lập sống sót; Probe 5 `CustomMut2`: xoá `S_ISREG(st_l)`, `FILE_ATTRIBUTE_REPARSE_POINT`, `(st_dev, st_ino)` tại `launcher.py:1270–1274` rồi chạy cả 6 ca `r1695_*` trên Linux).
  - Kết quả (`rc=0`):
    - Probe 4: `SIMULATED WINDOWS MUTANTS RESULT: total=23 hong(survived)=7 khong_do=0` — chính xác 7 đột biến `r1695_theo_symlink`, `r1695_bo_s_isreg`, `r1695_ton_tai_truoc_symlink`, `r1695_bo_nonblock`, `r1695_mo_theo_duong_dan`, `r1695_bo_danh_tinh`, `r1695_dung_lai_fd_chup` báo `SAI  giet 0/1: (khong ca nao chet)`.
    - Probe 5 (`CustomMut2`): cả 6/6 ca `r1695_*` trên Linux trả `('qua', ...)`.
- **Đề xuất vá theo lớp (`tuong-thich-windows-ca-va-dot-bien-launcher`, áp chung cho `M01` và `M02`):**
  - **Vá ở đâu:** `.claude/dev/launcher_test.py` (`r1695_bam_dung`, `r1695_phan_loai`, và các mục `r1695_*` trong `DOT_BIEN`).
  - **Vá thế nào:**
    1. Trong `r1695_bam_dung`: ghi tệp bằng `open(sys.argv[1],'w',encoding='utf-8',newline='\n')` (hoặc `open(sys.argv[1],'wb').write(...)`) để không phụ thuộc dịch `\n`→`\r\n` của Windows.
    2. Trong `DOT_BIEN`: gắn thẻ `("posix", <lý do>)` cho 6 đột biến không thể chạy/tương đương trên Windows (`r1695_theo_symlink`, `r1695_bo_s_isreg`, `r1695_ton_tai_truoc_symlink`, `r1695_bo_nonblock`, `r1695_mo_theo_duong_dan`, `r1695_dung_lai_fd_chup`), giữ ngưỡng sàn `_dot_bien_du_san` ≥ 70%.
    3. Trong `r1695_phan_loai`: bổ sung kiểm trực tiếp `m._doc_ket_qua` ở nhánh `dfd=None` (cả Linux lẫn Windows): (a) truyền `danh_tinh_truoc=(0, 0, "khac")` trên thư mục có `ket-qua.json` thật ⇒ `khong_hop_le` (giết được `r1695_bo_danh_tinh` trên CẢ Windows lẫn Linux dù A10 chặn `os.rename`!); (b) kiểm `vang`, `thu_muc`, tệp thường hợp lệ, và mô phỏng `FILE_ATTRIBUTE_REPARSE_POINT` + lệch `(st_dev, st_ino)` trên `dfd=None` để phủ dòng 1266–1274 ngay trên Linux.
  - **Ca test khoá nó:** Chạy lại `launcher_test.py` và `chay_dot_bien()` cho `r1695_*` ở cả Linux thật lẫn bản mô phỏng Windows (`LA_WINDOWS=True`, `_CO_DIR_FD=False`, `newline='\r\n'`, A10 `PermissionError`), rồi chạy Windows M3 thật trên máy chủ kho (`G2`).
  - **Bản vá có thể đẻ ra gì:** Thêm nhiều dòng kiểm mới dễ chạm trần `ADR-0053` (hiện 449/450 dòng thêm); cần gom gọn các vòng lặp/helper trong `r1695_*` và `cong_c_k4v_*` để tổng `git diff --numstat` dòng thêm vẫn ≤ 450.

### `M03` · P2 · `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`
- **Tệp:dòng:** `.claude/dev/packet_loop_test.py:9642-9664`, `9679-9763`
- **Cơ chế:**
  1. **Thiếu trọn tiêu chí `C6` của `SPEC.md` §8:** Đặc tả đóng băng r4 đòi ca `stdout JSON một dòng mà trường response chứa \nKET_LUAN: approve (dạng ca #1774), KHÔNG --offline-ket-qua ⇒ K4 đỏ` VÀ đột biến `nới phép so dòng cuối sang "chứa chuỗi"` (nhấn mạnh ở §8 cuối: `C5 và C6 xanh sẵn trên nền là đúng (răng từ đột biến)`). Trong `packet_loop_test.py` không có cả ca lẫn đột biến cho `C6`.
  2. **Thiếu vế thứ hai của tiêu chí `C2` trong `_k4v_doc_mot_lan`:** `SPEC.md` §8 `C2` đòi: `Ca đọc một lần: bọc hàm mở tệp trong tiến trình thử, đếm số lần mở đường dẫn --offline-ket-qua ⇒ đúng 1; thêm ca tệp đổi nội dung ở lần mở thứ hai ⇒ K4 vẫn kết luận theo lần đọc đầu`. Hàm `_k4v_doc_mot_lan` (`packet_loop_test.py:9642–9664`) chỉ đếm `len(dem) != 1`, không có vế đổi nội dung ở lần mở thứ hai (và `k4v_doc_lai` hiện chỉ kiểm nhờ bộ đếm `len(dem) == 1`).
- **Phép đo:**
  - Lệnh: `grep -n '1774\|response.*KET_LUAN\|chua chuoi' cay-kho/.claude/dev/packet_loop_test.py` và chạy Probe 6B (`chay_suite` trên 44 ca K4 với bản sao `packet_loop.py` đột biến dòng 3956 `dong[-1].strip() == "KET_LUAN: approve"`).
  - Kết quả:
    - `grep` ⇒ `NO_C6_FOUND` (0 dòng).
    - Probe 6B:
      - Đột biến `C6_mut_contains` (`"KET_LUAN: approve" in dong[-1]`): chỉ bị giết ngẫu nhiên bởi `cong_c_k4v_gom_khi_stdout_do` (ca có `--offline-ket-qua` + `**KET_LUAN: approve**`, không có mục đột biến nào trong `MUTANTS` khoá phép so này).
      - Đột biến `C6_mut_json_newline` (`dong[-1].strip() == "KET_LUAN: approve" or "\\nKET_LUAN: approve" in dong[-1]`): **sống sót 44/44 ca K4 (`killed=[]`)**.
    - Probe 6A xác nhận hành vi mã thật `packet_loop.py` đúng ở cả hai điểm (`C6_json_one_line_no_kq`: `rc=12`, K4 đỏ; `C2_second_read_swap_real`: `rc=0`, `reads=1`).
- **Đề xuất vá theo lớp (gộp lớp `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` cùng `M04`):** xem cuối `M04`.

### `M04` · P2 · `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`
- **Tệp:dòng:** `.claude/dev/launcher_test.py:17076-17077`, `17139-17145`
- **Cơ chế:**
  1. **Ca `B5` đo sai đường `prompt đổi`:** `SPEC.md` §8 `B5` yêu cầu ca cho đường `prompt đổi giữa lúc kiểm và lúc chạy` (`launcher.py:2904`, `MA_PROMPT`; `VERDICT_DAC_TA_4.md` đã dẫn trực tiếp mẫu `launcher_test.py:6728–6738`). Hiện `r1695_ket_thuc_som` dòng 17077 chỉ gọi `[PY, "{PROMPT_FILE}", "{KET_QUA_FILE}"]` không truyền `--prompt-file`, nên thực tế chỉ chạy nhánh `MA_THAM_SO` (dòng 2926), hoàn toàn bỏ trống nhánh `kq.get("prompt_sha256")` / `MA_PROMPT` (dòng 2902–2905). Ngoài ra `du_khoa` (dòng 17074) mới kiểm `.endswith("ket-qua.json")`, chưa khẳng định đường tuyệt đối đúng trong thư mục lượt như lời đặc tả (`ket_qua_tep là đường dẫn đã thay`).
  2. **Thiếu / lệch đột biến bắt buộc của `B5`:** `SPEC.md` §8 `B5` yêu cầu hai đột biến `bỏ đường thoát ghim lỗi (vẫn sinh con)` và `gọi os.open với dir_fd=None khi ghim lỗi`:
     - `r1695_bo_thoat_ghim` (`launcher_test.py:17140`) đổi `except OSError:` thành `except ZeroDivisionError:`, khiến `OSError` văng thẳng ra ngoài **mà không sinh con** (`dem == []`, không chứng minh chốt `not dem` trong ca);
     - Đột biến `gọi os.open với dir_fd=None khi ghim lỗi` vắng hoàn toàn trong `DOT_BIEN`.
- **Phép đo:**
  - Lệnh: `python3 -B probe_win_and_mutants.py` (Probe 5 `CustomMut1`: sửa bản sao `launcher.py` đổi điều kiện điền 4 khoá sang `if co_kq and not kq.get("prompt_sha256"):`, rồi gọi `cham_mot_ca(r1695_ket_thuc_som)`; và `CustomMut5`: thay khối `except OSError:` của ghim lỗi bằng `except OSError: dfd_kq = None`, rồi gọi `cham_mot_ca(r1695_ket_thuc_som)`).
  - Kết quả (`rc=0`):
    - `CustomMut1` (bỏ 4 khoá trên đường `prompt_sha256` / `MA_PROMPT`): `('qua', 'r1695_ket_thuc_som')` — đột biến sống sót!
    - `CustomMut5` (bỏ đường thoát ghim lỗi và vẫn sinh con): `('giet', 'r1695_ket_thuc_som')` — ca sẵn sàng giết đúng đột biến này.
- **Đề xuất vá theo lớp (`thieu-ca-va-dot-bien-nghiem-thu-dac-ta`, áp chung cho `M03` và `M04`):**
  - **Vá ở đâu:** `.claude/dev/packet_loop_test.py` (`_k4v_doc_mot_lan`, `CASES`, `MUTANTS`) và `.claude/dev/launcher_test.py` (`r1695_ket_thuc_som`, `DOT_BIEN`).
  - **Vá thế nào:**
    1. Trong `packet_loop_test.py`: thêm ca `cong_c_k4v_c6_json_mot_dong` (stdout JSON một dòng dạng #1774 có `\nKET_LUAN: approve` trong `response`, KHÔNG `--offline-ket-qua` ⇒ `rc=12`, K4 đỏ, ném `ChotB4`) và đột biến `k4v_c6_chua_chuoi` (`dong[-1].strip() == "KET_LUAN: approve"` → `"KET_LUAN: approve" in dong[-1]`) nhắm `cong_c_k4v_c6_json_mot_dong`.
    2. Trong `_k4v_doc_mot_lan`: mở rộng hook `Path.read_bytes` sao cho lần đọc thứ 2 trở đi trên `kq.json` trả nội dung đã bị đổi (vd `b'{"tampered": true}'` hoặc đổi `ket_luan` khác), kiểm cả `len(dem) == 1` lẫn kết luận vẫn theo lần đọc đầu (`rc == 0`, đồng thời thêm ca ngược: lần 1 `changes_requested` khớp sha + lần 2 đổi thành `approve` vẫn phải đỏ nếu muốn, hoặc kiểm trong cùng `_k4v_doc_mot_lan` để gọn dòng).
    3. Trong `launcher_test.py`: sửa ca `"prompt"` của `r1695_ket_thuc_som` theo đúng mẫu `launcher_test.py:6728–6738` (truyền `--prompt-file` + `--expected-prompt-sha256`, đổi nội dung prompt trong `chay_cac_probe` ⇒ `kq.ma == m.MA_PROMPT` và `run.json` có đủ 4 khoá `khong_chay` với `ket_qua_tep` tuyệt đối trong thư mục lượt); đổi `r1695_bo_thoat_ghim` sang nuốt `OSError` và vẫn sinh con; bổ sung đột biến `r1695_ghim_loi_dir_fd_none` (kết hợp bỏ thoát ghim lỗi trên `_CO_DIR_FD` và gọi `os.open(..., dir_fd=dfd)` không kiểm `dfd is not None`, gắn thẻ `("posix", ...)` nếu cần).
  - **Ca test khoá nó:** Mọi mục §8 B1–B6 và C1–C7 đều có ca đích và đột biến tương ứng giết đúng ca bằng `TinHieuChotCa`/`ChotB4`.
  - **Bản vá có thể đẻ ra gì:** Rất dễ vượt trần 450 dòng thêm của `ADR-0053` (hiện 449/450); cần nén bớt bảng lặp dài ở `launcher_test.py` / `packet_loop_test.py` (không làm giảm số ca/đột biến và không chạm vùng ngoài `write_set`).

### `M05` · P3 · `ro-ri-fd-ghim-ket-qua-khi-ngoai-le`
- **Tệp:dòng:** `.claude/dev/launcher.py:2978-3017`, `3207-3210`
- **Cơ chế:** `dfd_kq` được mở bằng `_mo_thu_muc_luot(thu_muc)` ở dòng 2981, nhưng không có khối `try ... finally:` bảo vệ từ lúc mở cho tới lúc đóng ở dòng 3210. Hiện `dfd_kq` chỉ được đóng ở hai điểm rời rạc: `except (OSError, ValueError)` của khối `_phong` (dòng 3015–3016) và sau khi `_doc_ket_qua` trả về bình thường (dòng 3209–3210). Do đó trên bất kỳ đường thoát ngoại lệ nào khác giữa dòng 2981 và 3210 — gồm `KeyboardInterrupt` hoặc ngoại lệ ngoài `(OSError, ValueError)` trong `_phong`/`bo_loc.bat_dau`/`sandbox.bat_dau`, `OSError` từ `_ghi_so` hậu sinh con (dòng 3038) hoặc `p.wait()`, hay `KeyboardInterrupt` ngay trong `_doc_ket_qua` (dòng 3208) — `dfd_kq` không bao giờ được đóng và rò fd thư mục cho tới khi tiến trình kết thúc (ảnh hưởng trực tiếp khi gọi `lenh_run` lặp trong cùng tiến trình). Ngay bên cạnh, `dfd_luot` có `finally:` riêng ở dòng 3121–3123; còn `dfd_kq` ở dòng 3207–3210 thậm chí không có `try ... finally:` quanh `_doc_ket_qua`.
- **Phép đo:**
  - Lệnh: `python3 -B probe_1695.py` (Probe 3: bọc `m._mo_thu_muc_luot` ghi lại số fd `dfd_kq`; tiêm (a) `KeyboardInterrupt` trong `m._doc_ket_qua` và (b) `OSError(28, "ENOSPC simulated")` ở lần gọi thứ 2 của `m._ghi_so` dòng 3038; sau khi `lenh_run` ném ra, kiểm `os.fstat(dfd_kq)`).
  - Kết quả (`rc=0`):
    - `opened_fds (fd, inheritable): [(5, False)]` (`O_CLOEXEC` đạt).
    - `LEAK CONFIRMED on KI in _doc_ket_qua: fd=5 STILL OPEN!`
    - `LEAK CONFIRMED on post-spawn _ghi_so OSError: fd=5 STILL OPEN!`
- **Đề xuất vá theo lớp:**
  - **Vá ở đâu:** `.claude/dev/launcher.py:2978-3211` (và thêm khẳng định đóng fd ở `.claude/dev/launcher_test.py` nếu còn chỗ trong trần dòng).
  - **Vá thế nào:** Dùng một khối `try: ... finally:` duy nhất bao từ ngay sau khi mở `dfd_kq` (dòng 2991) tới hết dòng 3210: đóng `dfd_kq` ngay sau `_doc_ket_qua` rồi đặt `dfd_kq = None`, và trong `finally:` đóng `dfd_kq` (với `contextlib.suppress(OSError)`) nếu `dfd_kq is not None`. Nhờ đó `dfd_kq` đóng đúng một chỗ trong mọi đường đi bình thường lẫn ngoại lệ, không làm thay đổi vòng đời `dfd_luot`.
  - **Ca test khoá nó:** Bọc `_mo_thu_muc_luot` lấy `dfd_kq`, tiêm `KeyboardInterrupt` vào `_doc_ket_qua` (hoặc `OSError` vào `_ghi_so` lần 2) và khẳng định `os.fstat(dfd_kq)` ném `OSError(EBADF)`.
  - **Bản vá có thể đẻ ra gì:** Nếu đặt `try:` quá rộng (phủ cả trước `f_out`/`f_err` hoặc đổi thụt lề lớn của `lenh_run`) sẽ tạo diff hàng trăm dòng vượt trần `ADR-0053`! Vì vậy cách an toàn và ít dòng nhất là tách phần thân sau khi mở `dfd_kq` (hoặc tối thiểu bọc `try/finally` quanh khối gọi `_doc_ket_qua` + đóng `dfd_kq` ở mọi `except`/`finally` không tăng thụt lề toàn hàm, vd `contextlib.ExitStack` hoặc trợ hàm 3 dòng để không đổi thụt lề 200 dòng ở giữa!).

---

## Đã kiểm và sạch

### 1. Bằng chứng thực thi đã đo độc lập (không nhận lời khai)
| Phép đo | Lệnh (tóm tắt) | Mã thoát | Kết quả dương (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| Preflight SHA, tree, SPEC băm, `write_set_hash`, `numstat` | `git rev-parse HEAD HEAD^{tree} that/master`, `sha256sum SPEC.md`, `git diff --numstat a47f405c..71de0726` | 0 | HEAD `71de0726…`, tree `9003e77c…`, base `a47f405c…`, SPEC sha256 khớp, `write_set_hash` khớp, 4 tệp `+449/−9`, worktree `cay-kho/` sạch trước và sau đo |
| 6 ca `r1695_*` + 3 ca hồi quy `r1252_*` | `python3 -B cay-kho/.claude/dev/launcher_test.py --lap-ca <ten> --lan 1` (9 lệnh) | 0 (9/9) | **9/9 passed**, 0 failed, 0 skipped (`r1695_thay_moi_vi_tri`, `r1695_bam_dung`, `r1695_phan_loai`, `r1695_ma_thoat_giu_nguyen`, `r1695_ket_thuc_som`, `r1695_chup_workspace`, `r1252_mo_thu_muc_luot_dung_mot_lan`, `r1252_ket_thuc_som_du_khoa`, `r1252_doi_to_tien_thu_muc_luot`) |
| 23 đột biến `r1695_*` của `launcher_test` (Linux) | Nạp `launcher_test`, thu hẹp `DOT_BIEN` về `r1695_*`, làm rỗng `DOT_BIEN_HOOK`/`DOT_BIEN_HARNESS`, gọi `chay_dot_bien()` | 0 | **23/23 passed** (`hong=0`, `khong_do=0`), mọi đột biến giết đúng ca đích bằng `TinHieuChotCa` (trên Linux; xem `M02` cho Windows) |
| `packet_loop_test` thu hẹp (`cong_c_k4*` + 5 ca hồi quy) & đột biến (`k4v_*`, `c1106_k4*`) | Nạp `packet_loop_test`, lọc `CASES` (46 ca gồm 41 `cong_c_k4*`, `cong_c_merge_du`, `r1187_cli_human`, `r1187_cli_conflict`, `mc_bang_phu_thuoc`, `mc_mien_k4`) và `MUTANTS` (32 đột biến: 30 `k4v_*` + 2 `c1106_k4*`), gọi `_legacy_main()` | 1 *(chỉ do AC 18 khi lọc `MUTANTS`, tạo tác đã biết)* | **46/46 ca passed** (`BỎ QUA: 0`), **32/32 đột biến passed** (giết đúng ca đích bằng `ChotB4`, 3 đối chứng khác họ còn sống, 0 tín dụng giả) |
| Ruff `--select F` (JSON exact count, delta so nền `a47f405c`) | `ruff check --select F --no-cache --output-format json <file>` vs `git show a47f405c:<file> \| ruff check --select F --no-cache --stdin-filename <file> --output-format json -` | 0 (so đếm) | Delta = **0** trên cả 4 tệp (`launcher.py` 0→0, `launcher_test.py` 5→5, `packet_loop.py` 3→3, `packet_loop_test.py` 13→13) |
| `doctrine-scan` | `python3 -B cay-kho/.claude/dev/packet_loop.py doctrine-scan --root cay-kho` | 0 | `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine` |
| Phân loại Windows M3 máy kiểm | `packet_loop._phan_loai_windows(cay-kho, base, head, SPEC.md)` | 0 | `required` |
| Phản chứng biên `_doc_ket_qua` (Probe 2) | `python3 -B probe_1695.py` (cả `dir_fd` lẫn `dfd=None`) | 0 | Tệp UTF-8 (22B), rỗng (0B), nhị phân có byte NUL (3B) ⇒ `co` khớp sha/byte; vắng ⇒ `vang`; thư mục, symlink thường, symlink treo, FIFO (không treo), Unix domain socket, reparse point giả lập, lệch `(st_dev, st_ino)` giả lập ⇒ `khong_hop_le`; `PermissionError` khi mở tệp thường trên `dir_fd` ⇒ `khong_doc_duoc`; `os.get_inheritable(dfd_kq) == False` (`O_CLOEXEC`) |
| Phản chứng biên K4/K5 (Probe 6A) | `python3 -B probe_k4_edge.py` | 0 | Mọi ca biên đều fail-closed (`rc=12`): JSON 1 dòng #1774 không `--offline-ket-qua`; `lease` thiếu `packet_id`; `id` P3 chứa `\n` / `:` / chữ số Unicode `٠٧`; `findings` trộn `id` P3 hợp lệ + sai mẫu (K4 đỏ và K5 vẫn nêu `offline:F07`); thiếu `--offline-run-json` nhưng có `--offline-ket-qua` hợp lệ (K4 đỏ và K5 vẫn nêu `offline:F07`); `--offline-stdout ""` kèm `--offline-ket-qua` hợp lệ; `--offline-run-json ""` kèm đường người hợp lệ; `run.json` là JSON list `[]`; đọc một lần khi đổi nội dung lần 2 (`rc=0`, `reads=1`) |

### 2. Bất biến an ninh đã xác minh sạch trên mã
- **`launcher.py` `_doc_ket_qua` / `_doc_fd_tron` / `lenh_run`:** Không tìm thấy đường nào để `run.json` ghi `ket_qua_trang_thai: "co"` với băm khác nội dung thực của `ket-qua.json` trong thư mục lượt đã ghim (ngoài giới hạn cùng user đã khai tường minh ở `SPEC.md` §14). `_cap_id` tạo thư mục lượt nguyên tử; `dfd_kq` mở `O_DIRECTORY | O_NOFOLLOW` (và mặc định `O_CLOEXEC`) TRƯỚC khi sinh con, tách hoàn toàn khỏi `dfd_luot` (giữ nguyên `r1252_mo_thu_muc_luot_dung_mot_lan`); không có lời gọi `os.open(..., dir_fd=None)`; phân loại `lstat`/`fstat` xảy ra trước nhánh `khong_doc_duoc`; `S12` đã vá thật đầy đủ.
- **`packet_loop.py` `k4()` / `MIỄN-HỆ-QUẢ`:** Không tìm thấy đường nào để K4 đạt khi chưa có bằng chứng approve hợp lệ cho đúng `packet_id` và `head` `H`; `_doc_json` đọc đúng 1 lần trên cùng mảng byte (cấm khoá trùng, `NaN`, `Infinity`); `_vl_noi_tai` ràng buộc chặt cấu trúc `verdict_lop.v1`, `loai == "ma"` (hệ quả từ `doi_tuong` 40 hex), và cấm `approve` còn lớp mở P0–P2; P3 được gom trước mọi kết luận đỏ của đường người hay đường stdout; cả hai đường phải cùng đạt khi đưa song song; đường cũ (chỉ stdout) và đường người giữ nguyên hành vi (`cong_c_merge_du`, `cong_c_k4_*`, `r1187_cli_human`, `r1187_cli_conflict`, `mc_bang_phu_thuoc`, `mc_mien_k4` đều qua); dòng `MIỄN-HỆ-QUẢ  K5` khớp nguyên văn §7 (3g).

---

## Không đo được
- **Thực thi thật trên Windows (`windows: required`, M3 và `launcher-windows.yml`):** Môi trường review là Linux (`uid=0`), lượt Windows M3 trên máy chủ kho chưa chạy. Do đó chưa đo trực tiếp trên nhân Windows thật hành vi `os.lstat` với NTFS reparse point thật, `(st_dev, st_ino)` trên NTFS, `os.O_BINARY`, hành vi `os.rename` khóa thư mục A10 thật, và chạy trọn `launcher_test.py` + `launcher_test.py --dot-bien` + `packet_loop_test.py` trên Windows. (Các kết quả ở `M01` và `M02` đo bằng mô phỏng có kiểm soát trên bản sao.)
- **Trọn bộ suite đầy đủ (`G1` toàn phần) và `full_mutant_audit` M9 (`G2`):** Lượt review mã này chỉ đo tập thu hẹp theo đúng phạm vi yêu cầu (6 ca `r1695_*` + 3 ca `r1252_*`, 23 đột biến `r1695_*`, 46 ca & 32 đột biến K4 của `packet_loop_test`, ruff F, `doctrine-scan`). Trọn `launcher_test.py`, trọn `launcher_test.py --dot-bien`, trọn `packet_loop_test.py` và workflow CI `ci-dot-bien-du.yml` là `not_run` trong phiên này (executor cũng ghi đang chạy lúc bàn giao, chưa có số).
- **Quyền đọc tệp trên tài khoản POSIX không phải root:** Container review chạy với `uid=0`, nên không đo trực tiếp `chmod 0o000` ở mức nhân (đã đo nhánh `PermissionError` qua tiêm vào `os.open` và `_doc_fd_tron`).
- **Tài nguyên GitHub / mạng:** Không gọi mạng theo quy tắc review; không xác minh trạng thái PR/CI từ xa.

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Khớp nguyên văn tệp `out/ma-1.json` (đã xác minh qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/ma-1.json` ⇒ `rc=0`, `kiem-verdict HỢP LỆ: K4-VERDICT-CO-BAM ma-1 ket_luan=changes_requested`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "71de0726773454e6c6e9c6e46bc39f8de228171c",
  "luc": "2026-12-19T18:38:58Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "M01",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "muc": "P2"
    },
    {
      "id": "M02",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "muc": "P2"
    },
    {
      "id": "M03",
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "muc": "P2"
    },
    {
      "id": "M04",
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "muc": "P2"
    },
    {
      "id": "M05",
      "class_slug": "ro-ri-fd-ghim-ket-qua-khi-ngoai-le",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "finding_ids": [
        "M01",
        "M02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "thieu-ca-va-dot-bien-nghiem-thu-dac-ta",
      "finding_ids": [
        "M03",
        "M04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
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
  "doi_chieu": []
}
```
