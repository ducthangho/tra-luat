VERDICT: approve

# Review đặc tả lượt 4 — `K4-VERDICT-CO-BAM` r4 (Issue #1695)

## Định danh & môi trường đo
- **Đặc tả lượt 4:** `SPEC.md`, `sha256`: `44c80cb7c0627d055f4df2e4725b04134f557f751163354d8d51b4a1f4e9caa8` (tự kiểm khớp bằng `sha256sum SPEC.md`).
- **Đặc tả lượt 3 tham chiếu:** `SPEC_R3.md`, `sha256`: `20a1cca523da9fa61f1b8e9d749dddaf80910db92b72849c6fe8709ab2eb07ca`; verdict lượt 3: `VERDICT_DAC_TA_3.md`, `dac_ta-3.json`.
- **Kho nền `cay-kho/`:** `HEAD` `9b76f8684ca11d193af799a562046ebdef2336de`, `tree` `abd3e7e451a7d6fb57a6e2500ab244d653350685`, `git status --ignored --short` sạch (chỉ đọc, không sửa `cay-kho/` hay `SPEC.md`, không gọi mạng; mọi phép thử chạy trong thư mục tạm trong `out/` và đã dọn sạch).
- **Thời điểm đo:** `2026-12-19T16:31:52Z` (Linux `uid=0`, Python 3.13.18).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine`.
- **Luật thu hẹp (`ADR-0069` Q3 mục 1):** Đạt. So `diff -u SPEC_R3.md SPEC.md`: r4 bỏ mục tiêu 5 của r3 (`docs/GOI_AGENT_DA_NEN.md`, tiêu chí `D1`), gỡ `docs/GOI_AGENT_DA_NEN.md` khỏi `write_set` (còn 4 tệp) và §13 (`bốn tệp`), ghi rõ phần bỏ ra thành packet kế nhiệm ở §0 và §6 `ngoai_pham_vi`, **không thêm mục `muc_tieu` nào** (mục 3 và mục 4 giữ nguyên từng chữ; mục 1 và `nghiem_thu` chỉ sửa để vá `S01`, `S06`, `S11` lượt 3). Không còn tàn dư `D1`/`GOI_AGENT_DA_NEN`/`năm tệp`/`--ket-qua-tep` ngoài đoạn mô tả thu hẹp ở §0 và §6.
- **Tổng hợp:** Đối chiếu cả 3 finding lượt 3 (`S01`, `S06`, `S11`) ⇒ **`3/3 ĐÃ VÁ THẬT`**. Ghi nhận thêm `1` finding mức **P3** (`S12`) ở đường `ghim lỗi` mới thêm của r4. Tổng mở ở lượt 4: **1 finding (`0 P0`, `0 P1`, `0 P2`, `1 P3`) thuộc 1 lớp mở mức P3** ⇒ **`approve`** (0 P0–P2 mở theo `ADR-0060`/`ADR-0068`; các quyết định Q1–Q12 của chủ kho được giữ nguyên, không quyết định nào làm mục tiêu vô nghĩa hay mở lỗ an ninh).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`S01`, `S06`, `S11`)

| ID lượt 3 | `class_slug` (giữ lượt trước) | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| `S01` | `hop-dong-duong-dan-va-toctou-ket-qua` | **`ĐÃ VÁ THẬT`** | Cả 3 gốc lỗi lượt 3 đã được đóng dứt điểm trên `SPEC.md` r4: **(1)** `(1a)` (dòng 101–107) và `(1c)` (dòng 117–119) tách hẳn fd ghim RIÊNG cho tệp kết quả, không dùng lại `dfd_luot` của khối chụp workspace vốn bị đóng ở `launcher.py:3056–3057` (trước `_cho_cay_chet_truoc_bam` dòng 3080 và khối băm log dòng 3133), giữ nguyên vòng đời fd của khối chụp (bảo toàn `r1252_mo_thu_muc_luot_dung_mot_lan` ở `launcher_test.py:15725` khi không có `{KET_QUA_FILE}`); tự đo Python 3.13: mở `dfd_luot` và `dfd_kq` trên cùng thư mục lượt, đóng `dfd_luot`, rồi `os.open("reg.json", O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK, dir_fd=dfd_kq)` đọc khớp trọn byte (`ok=True`). Cấm nuốt `OSError` của `_mo_thu_muc_luot` và cấm mọi lời gọi `os.open(..., dir_fd=None)` trên đường tệp kết quả; **(2)** `(1a)` (dòng 103–106) chốt đầy đủ kết cục ghim lỗi (nền `_CO_DIR_FD` mà `_mo_thu_muc_luot` ném `OSError`, hoặc nền không `dir_fd` mà `_danh_tinh` trả `None`): không sinh con, `trang_thai: "hong"`, `ly_do_dung: "khong ghim duoc thu muc luot cho {KET_QUA_FILE}"`, bốn khoá giữ `khong_chay`, khoá chụp đủ theo `_khoa_chup_som`, đóng `stdout.log`/`stderr.log` và fd đã mở, ghi sổ, rồi `Chan(MA_THAM_SO, …)`; **(3)** `(1a)` (dòng 98–100) + `(1d)` (dòng 120–125) hết tự mâu thuẫn về `ket_qua_tep`: bốn khoá điền sẵn vào `ban_ghi` ngay lúc thay chỗ giữ (trước `_ghi_so` ở `launcher.py:2837`), nên mọi đường kết thúc trước khi sinh con sau đó (`prompt` đổi dòng 2851, `{PROMPT_FILE}` thiếu dòng 2874, `KeyboardInterrupt` khi chụp đầu dòng 2906–2912, hạn chót chụp dòng 2914–2919, ghim lỗi, `_phong` lỗi dòng 2937–2947) đều mang `ket_qua_trang_thai: "khong_chay"`, `ket_qua_tep` bằng đường dẫn đã thay, băm và byte `null`; đường probe lỗi có `e.probe` (ghi `run.json` trước lúc thay chỗ giữ, dòng 2777–2788) và `chay_cac_chot` (không ghi `run.json`) không có bốn khoá. |
| `S06` | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`ĐÃ VÁ THẬT`** | Cả 5 lỗ hở đo lường L3 lượt 3 đã được vá dứt điểm trên `SPEC.md` r4: **(1)** `B6` (dòng 167) bắt buộc `--chup-workspace` cùng `{KET_QUA_FILE}`, đòi `xong`, `snapshot_ket_qua == "sach"`, `ket_qua_trang_thai == "co"` với băm đúng, kèm cả hai đột biến (`đặt tệp kết quả trong workspace`; `dùng lại dfd_luot của khối chụp`); **(2)** `B5` (dòng 166) bổ sung đủ đường `prompt` đổi giữa lúc kiểm và lúc chạy (khớp mẫu `launcher_test.py:6728–6738`), đường `ghim lỗi` cho cả `_CO_DIR_FD = True` (tiêm `OSError` vào `_mo_thu_muc_luot`) lẫn `_CO_DIR_FD = False` (tiêm `_danh_tinh` trả `None`, đòi `trang_thai == "hong"`, đúng `ly_do_dung` của `(1a)`, rc mã tham số, 0 lần gọi `_phong`), đường `_phong` ném `OSError`, và đường probe hỏng có `e.probe` (không có khoá `ket_qua_`), đồng thời thay đột biến bất tử `bỏ khoá ở đường _phong` bằng đột biến đúng tầng `bỏ điền bốn khoá lúc thay chỗ giữ` (khớp kiến trúc `r1252_bo_dien_san_khoa` ở `launcher_test.py:17172`) cộng ba đột biến đường ghim lỗi; **(3)** `B2` (dòng 163) khôi phục kiểm tra `ket_qua_tep` tuyệt đối bằng đường dẫn con nhận + đột biến `ghi ket_qua_tep tương đối`, và chốt ca thứ tự tất định qua `_cho_cay_chet_truoc_bam` (`_r387_va`); **(4)** `C3` (dòng 170) bổ sung nhánh `(b)` `--human-audit-comment` đỏ (sai `reviewed_sha`) ⇒ K5 vẫn nêu `offline:F07` + đột biến `chạy _human_merge và để nó ném trước khi gom P3` (đối chiếu `packet_loop.py:3926–3930` và dòng 4008: K5 vẫn chạy khi K4 đỏ); **(5)** `B1` (dòng 162) đặt `{KET_QUA_FILE}` hai lần trong cùng một đối số (`a={KET_QUA_FILE};b={KET_QUA_FILE}`) và một đối số khác chứa nó một lần — tự đo Python 3.13: `replace(..., 1)` để sót `b={KET_QUA_FILE}` (`leftover=True`), chỉ thay đối số đầu để sót đối số 2 (`leftover=True`), thay hết ra `leftover=False`. |
| `S11` | `sai-so-lieu-tham-chieu-va-phan-loai-nen` | **`ĐÃ VÁ THẬT`** | Đoạn cuối §8 (dòng 177–179 `SPEC.md` r4) đã sửa chính xác theo hợp đồng `{KET_QUA_FILE}` và phạm vi thu hẹp (bỏ `D1`): `B1–B6` ra màu "chưa làm" vì `{KET_QUA_FILE}` không được thay và `run.json` thiếu khoá `ket_qua_*` (lượt vẫn `rc=0`); `C1–C4` và `C7` ra "chưa làm" vì cờ `--offline-ket-qua` chưa tồn tại (lỗi tham số) hay thiếu dòng `MIỄN-HỆ-QUẢ`; `C5` và `C6` xanh sẵn trên nền là đúng. Tự đo trên `cay-kho/` `9b76f86`: `launcher.py run` với `a={KET_QUA_FILE};b={KET_QUA_FILE}` và `{KET_QUA_FILE}` trả `rc=0`, stdout nguyên văn `'a={KET_QUA_FILE};b={KET_QUA_FILE} {KET_QUA_FILE}'`, `ket_qua_keys=[]`; `packet_loop.py kiem-merge ... --offline-ket-qua x.json` trả `rc=2`, `'packet_loop.py: error: unrecognized arguments: --offline-ket-qua x.json'`. |

---

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `hop-dong-duong-dan-va-toctou-ket-qua` | — | 0 | `dong` |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | P3 | 1 (`S12`) | `mo` |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | — | 0 | `dong` |

---

## Chi tiết từng finding còn mở

### `S12` · P3 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §7 mục 1 `(1a)` (dòng 103–106) và §8 `B5` (dòng 166).
- **Cơ chế:**
  - `(1a)` yêu cầu trên đường thoát sớm `ghim lỗi`: `khoá chụp đủ theo _khoa_chup_som`, `đóng stdout.log/stderr.log và fd đã mở`, nhưng không nêu `ket_thuc_utc` (trong khi mọi nhánh `trang_thai="hong"` khác của `launcher.py` — probe dòng 2784, hạn chót chụp dòng 2917, `_phong` lỗi dòng 2940 — đều điền `ket_thuc_utc = _bay_gio().isoformat()`, còn `ban_ghi` dòng 2824 khởi tạo `"ket_thuc_utc": None`).
  - Đồng thời, `B5` (cột `mục tiêu` ghi `1d`, thiếu `1a`) đo đường `ghim lỗi` nhưng không đòi chạy cùng `--chup-workspace`. Vì `ban_ghi` ở `launcher.py:2827` đã điền sẵn tám khoá `_khoa_chup_som(bat, None)` (`khong_do_duoc`/`chup_loi`), ca `ghim lỗi` không bật `--chup-workspace` vẫn xanh ngay cả khi mã quên cập nhật `**_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)` (khiến `snapshot_truoc_sha256` giữ `None` dù đã chụp đầu thành công) hoặc quên đóng `dfd_luot` đã mở ở dòng 2927.
  - Mức P3 (không chặn `approve` r4): mọi đột biến đã liệt kê trong `B5` đều chết sạch, `launcher.py:2827` vốn đã fail-closed `khong_do_duoc`/`chup_loi` khi `--chup-workspace` bật, không mở lỗ an ninh hay làm yếu cổng K4/K5, và executor xử lý trọn vẹn được trong lúc viết mã/test mà không cần sửa đặc tả đã đóng băng.
- **Bằng chứng tự đo (đọc trực tiếp `cay-kho/` `9b76f86`):**
  - `launcher.py:2784` (`"ket_thuc_utc": luc`), `launcher.py:2824` (`"ket_thuc_utc": None`), `launcher.py:2827` (`**_khoa_chup_som(bool(getattr(a, "chup_workspace", False)), None)`), `launcher.py:2917` (`ket_thuc_utc=_bay_gio().isoformat()`), `launcher.py:2925–2927` (`dfd_luot = _mo_thu_muc_luot(thu_muc)`), `launcher.py:2939–2942` (`trang_thai="hong"`, `ket_thuc_utc=_bay_gio().isoformat()`, `**_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)`).
  - `launcher_test.py:15713` (`r1252_ket_thuc_som_du_khoa`: `bang(not ten.startswith("popen") or so["snapshot_truoc_sha256"], ...)`).
- **Đề xuất sửa (đủ 4 phần theo protocol §8 — áp trực tiếp khi thi công, không cần revision đặc tả mới):**
  - **Vá ở đâu:** `.claude/dev/launcher.py` (nhánh thoát sớm `ghim lỗi` trong `lenh_run` ngay trước `_phong`, cạnh dòng 2928) và `.claude/dev/launcher_test.py` (ca `r1695_*` ứng với `B5` đường `ghim lỗi`).
  - **Vá thế nào:** Trên nhánh `ghim lỗi`, cập nhật `ban_ghi` giống hệt nhánh `_phong` lỗi ở dòng 2939–2942 (gồm cả `ket_thuc_utc=_bay_gio().isoformat()` và `**_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)`), đóng `f_out`, `f_err` và `dfd_luot` (nếu đã mở), gọi `_ghi_so`, rồi ném `Chan(MA_THAM_SO, ...)`. (Hoặc mở `dfd_kq` trước `dfd_luot` để khi `dfd_kq` lỗi thì `dfd_luot` chưa mở.)
  - **Ca test khoá nó:** Trong ca `ghim lỗi` của `B5`, bật `--chup-workspace` (ít nhất một lượt) và khẳng định thêm `so["snapshot_truoc_sha256"]` khác `None` và `so["ket_thuc_utc"]` khác `None` (cùng đột biến bỏ `**_khoa_chup_som(..., chup_truoc)` ở nhánh `ghim lỗi` hoặc bọc spy `os.close` để xác nhận `dfd_luot` đã đóng). Nếu coi quá nhỏ cho packet này thì ghi nợ P3 / xin miễn P3 theo `ADR-0060` M1.
  - **Bản vá này có thể đẻ ra gì:** Nếu đặt spy `os.close` quá rộng trong tiến trình thử dễ va chạm fd đóng ngầm của `San()`/`tempfile`; chỉ cần ghi lại đúng giá trị `dfd_luot` trả về từ `_mo_thu_muc_luot` lần 1 rồi kiểm `os.fstat(dfd_luot)` ném `EBADF` sau `lenh_run`, hoặc mở `dfd_kq` trước `dfd_luot` để triệt tiêu hẳn cửa sổ rò fd `dfd_luot`.

---

## Đã kiểm và sạch
- **Định danh, băm, ngữ pháp `ADR-0063` và luật thu hẹp `ADR-0069` Q3 mục 1:**
  - `sha256sum SPEC.md` = `44c80cb7c0627d055f4df2e4725b04134f557f751163354d8d51b4a1f4e9caa8` (khớp prompt).
  - `SPEC_R3.md` = `20a1cca523da9fa61f1b8e9d749dddaf80910db92b72849c6fe8709ab2eb07ca` (khớp §0 r4).
  - `_che_khong_render` trả 0 lỗi, 0 byte `\r`, `bad_lines = []`, `packet_id = ['K4-VERDICT-CO-BAM']`, `revision = ['4']`, H1 khớp tuyệt đối.
  - Thu hẹp đúng `ADR-0069` Q3 mục 1: bỏ mục tiêu 5 (`docs/GOI_AGENT_DA_NEN.md`) và tiêu chí `D1`, không thêm `muc_tieu` nào, `write_set` rút còn 4 tệp, §5 ước tính rút còn ~380 dòng thêm trên 4 tệp (≤ 6 tệp, ≤ 450 dòng thêm của `ADR-0053`), §13 cập nhật "bốn tệp", §6 ghi phần bỏ ra thành packet kế nhiệm.
- **Khai ADR, trần & quy tắc quản trị (§4, §5, §9, §10, §11, §12, §13):**
  - `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: cả 3 phép đo hiệu lực đạt (`cat-file -e` rc 0, `^1` rc 128, thuộc `rev-list --first-parent HEAD`, `is-shallow-repository == false`), không kèm `ADR-0052`.
  - `tran_dung_som: ADR-0069`, `windows: required`, không khai `dieu_kien_merge` (áp mặc định `ADR-0060` theo `ADR-0062` N1), không khối `nang_tran`, không ngân sách mềm (`soan-spec` L7).
  - `review_class: sensitive` khớp kết quả `ops/lease_publish.py._tinh_lop_tu_write_set` trên đủ 4 tệp trong `write_set` (cả 4 tệp tồn tại trên `9b76f86`); mỗi `muc_tieu` 1–4 chiếu 1–1 vào đúng 1 tệp trong `write_set` (`soan-spec` L2).
  - §10 `luat_dung`, §11 `pham_vi_e` (`E5`), §12 `hinh_dang_ke_thua` (`khong_ap_dung`), §13 thứ tự & lease (kèm giờ đo `15:00Z` và yêu cầu đo lại `ai-dang-giu` trước khi cấp, L5) đều khớp `ADR-0067`, `ADR-0069`, `soan-spec` L4/L5/L7.
- **Khớp mã nền §3 và đối chiếu `#1788`/`#1796` trên `cay-kho/master` `9b76f86`:**
  - `packet_loop.py`: `k4` dòng 3926–3942, `_vl_noi_tai` dòng 7638 (`approve_clean` ⇒ `set()`; `approve_p3` ⇒ `{'lop-p3'}`; `approve_p2` ⇒ `ValueError`; `changes_req_p3` ⇒ `{'lop-p3'}`; `blocked_0` ⇒ `set()`; `bad_schema` và `dac_ta_40hex` ⇒ `ValueError`).
  - `MAU_run_e83564b0.json` có đúng 47 khoá cấp đầu, 0 khoá `ket_qua_*`/`verdict*`; `MAU_verdict_lop_ma-2.json` qua `_vl_noi_tai` trả `set()`; `ADR-0069-VERDICT-CHEP-TAY` ở `docs/adr/0069-dung-som-vong-va.md:169`; commit `6bf7c6e`, `c9f5168` (#1788), `9b76f86` (#1796) tồn tại trên `cay-kho/`.
  - Tương tác `#1788` (`mien_cong:`): `(3g)` và `C7` dùng đúng tập `dung`/`dat`, không sửa `phu`, bảo toàn `mc_bang_phu_thuoc` (`packet_loop_test.py:21028`) và `mc_mien_k4` (vì `mc_mien_k4` chạy đường chỉ stdout nên không in `MIỄN-HỆ-QUẢ`). Cổng D5 `#1796` (`packet_loop.py:4206–4340`) nằm ở `kiem-dong-wp`, tách biệt hoàn toàn khỏi `kiem-merge` K4/K5 và `launcher.py`.
  - Mục 4 khớp `packet_loop_test.py`: nhánh `ChotB4` ở dòng 9261 (`("cong_b4_", "cong_d2b_")`), ba ca `cong_c_k4_head`, `cong_c_k4_ma_thoat`, `cong_c_k4_stdout` ở dòng 9514–9516, hai đột biến `c1106_k4_bo_head`, `c1106_k4_bo_stdout_sha` ở dòng 9587–9588.
  - `packet_loop.py doctrine-scan --root cay-kho` ⇒ `rc=0`, `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine`; `adr-song --root cay-kho` ⇒ `rc=0`, `69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1`.
- **Mô hình an ninh đường mới (launcher + K4/K5) & nghiệm thu `B1`–`B6`, `C1`–`C7`, `G1`–`G2`:**
  - `_cap_id` (`launcher.py:1914–1970`) tạo thư mục lượt nguyên tử (`mkdir(parents=False)`), nên `ket-qua.json` vắng lúc sinh con.
  - Tự đo `openat(dir_fd, ..., O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` trên Linux 3.13: tệp UTF-8 tiếng Việt (`len_str=20`, `len_bytes=30`) ⇒ `is_reg=True`; vắng ⇒ `FileNotFoundError (ENOENT)`; symlink thường & symlink treo ⇒ `OSError (ELOOP)`; thư mục ⇒ `is_reg=False (S_ISDIR)`; FIFO ⇒ mở không chặn, `is_reg=False (S_ISFIFO)`; Unix socket ⇒ `OSError (ENXIO)` với `lstat S_ISSOCK`; `dfd_kq` riêng vẫn đọc bình thường sau khi `dfd_luot` bị đóng.
  - Nhánh K4 `(3a)`–`(3g)` và `C1`–`C7`: đọc `--offline-ket-qua` một lần bằng `_doc_json` (`packet_loop.py:2968`, chặn khoá trùng/`NaN`/`Infinity` và TOCTOU đọc hai lần); ràng buộc chặt `run.json` (`head == H`, `trang_thai == "xong"`, `type(ma_thoat) is int and ma_thoat == 0`, `ket_qua_trang_thai == "co"`, `ket_qua_sha256 == sha256`) và bản ghi (`_vl_noi_tai`, `packet_id == lease["packet_id"]`, `doi_tuong == H` ⇒ kéo theo `schema == "verdict_lop.v1"` và `loai == "ma"`, `ket_luan == "approve"`); chặn nửa cặp/chuỗi rỗng kể cả khi có `--human-audit-comment` (`is not None`); gom P3 với `id` khớp `[A-Za-z0-9_.-]+` trước khi đường stdout hay đường người kết luận đỏ; cả hai đường đều phải đạt khi đưa song song; in `MIỄN-HỆ-QUẢ  K5` khi K4 bị miễn trên đường có khả năng cấp P3; `C6` chặn chuỗi `\nKET_LUAN: approve` trong JSON một dòng (`len(dong)=1`, `last_eq=False`).
  - Các giới hạn ở §6 và §14 khai chính xác, nhất quán với mô hình tin cậy hiện hành của launcher và không làm vô nghĩa mục tiêu.

## Không đo được
- **Nguồn ngoài mạng / GitHub:** Nội dung các comment GitHub dẫn ở §0–§3 (#1683 `issuecomment-7670309225`, #1695 `issuecomment-7869205992`, `7870423789`, `7870424016`, `7870424244`, commit `84a974d` ở nhánh metadata, stdout gốc / trường `response` 2937 ký tự của run `e83564b0`, phiên chat Q1–Q12 và chỉ thị đổi Q9) và trạng thái lease sống trên remote (`ops/lease_publish.py ai-dang-giu` cho 4 tệp): không gọi mạng theo quy tắc review. (Xác nhận cục bộ từ lịch sử git `cay-kho`: `6bf7c6e49` merge #1774, `c9f5168da` merge #1788, `9b76f8684` merge #1796.)
- **Thực thi thật trên Windows:** Nhánh không `dir_fd` của `(1b)` (`lstat` reparse point, `(st_dev, st_ino)` trên Windows, hành vi `os.rename` thư mục lượt đang mở tệp trên Windows ở `B3`), việc gắn thẻ `("posix", ...)` cho các đột biến đặc thù `dir_fd`/`O_NONBLOCK` trong `DOT_BIEN` khi chạy `launcher_test.py --dot-bien` trên Windows (`launcher-windows.yml`), và lượt ghép nền/ứng viên Windows M3 (`G2`): môi trường review là Linux, chỉ đo trực tiếp được trên máy chủ kho ở lượt M3.
- **Quyền đọc tệp trên tài khoản POSIX không phải root:** Container review chạy với `uid=0`, nên không đo trực tiếp `chmod 0o000` (nhánh `PermissionError` của `B3` đã dùng cơ chế tiêm qua helper).
- **Kích thước diff thật (`git diff --numstat`) và kết quả chạy bộ test/đột biến trên mã vá (`G1`, `G2`):** Đây là review đặc tả, chưa có mã triển khai.

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Khớp nguyên văn tệp `out/dac_ta-4.json` (đã kiểm qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-4.json --truoc dac_ta-3.json` ⇒ `rc=0`, `kiem-verdict HỢP LỆ: K4-VERDICT-CO-BAM dac_ta-4 ket_luan=approve`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "dac_ta",
  "luot": 4,
  "doi_tuong": "44c80cb7c0627d055f4df2e4725b04134f557f751163354d8d51b4a1f4e9caa8",
  "luc": "2026-12-19T16:31:52Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "S12",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "finding_ids": [
        "S12"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S01",
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Cả 3 gốc lỗi lượt 3 của S01 đã được vá dứt điểm trên SPEC.md r4: (1) (1a) và (1c) tách hẳn fd ghim RIÊNG cho tệp kết quả (không dùng lại dfd_luot của khối chụp workspace vốn bị đóng ở launcher.py:3056–3057), giữ nguyên vòng đời fd của khối chụp (bảo toàn r1252_mo_thu_muc_luot_dung_mot_lan khi không có {KET_QUA_FILE}), tự đo Python 3.13 xác nhận đóng dfd_luot vẫn mở đọc được tệp thường qua dfd_kq riêng; không nuốt OSError của _mo_thu_muc_luot và cấm gọi os.open(..., dir_fd=None) trên đường tệp kết quả; (2) (1a) chốt đầy đủ kết cục đường ghim lỗi (nền _CO_DIR_FD mà _mo_thu_muc_luot ném OSError hoặc nền không dir_fd mà _danh_tinh trả None): không sinh con, trang_thai 'hong', ly_do_dung 'khong ghim duoc thu muc luot cho {KET_QUA_FILE}', bốn khoá giữ khong_chay, khoá chụp đủ theo _khoa_chup_som, đóng stdout.log/stderr.log và fd đã mở, ghi sổ, rồi Chan(MA_THAM_SO, ...); (3) (1a)+(1d) hết tự mâu thuẫn về ket_qua_tep: điền sẵn bốn khoá vào bản ghi ngay lúc thay chỗ giữ (trước _ghi_so dòng 2837) nên mọi đường thoát sớm sau đó (kể cả prompt đổi dòng 2851, KeyboardInterrupt chụp đầu dòng 2906–2912, hạn chót chụp dòng 2914–2919, ghim lỗi, _phong lỗi dòng 2937–2947) đều mang ket_qua_trang_thai='khong_chay', ket_qua_tep=<đường dẫn đã thay>, sha/byte null; đường probe lỗi có e.probe (trước lúc thay chỗ giữ, dòng 2777–2788) và chay_cac_chot (không ghi run.json) không có bốn khoá."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Cả 5 lỗ hở đo lường L3 lượt 3 của S06 đã được vá dứt điểm trên SPEC.md r4: (1) B6 bắt buộc --chup-workspace cùng {KET_QUA_FILE}, đòi trang_thai=='xong', snapshot_ket_qua=='sach', ket_qua_trang_thai=='co' với băm đúng, kèm 2 đột biến (đặt tệp kết quả trong workspace; dùng lại dfd_luot của khối chụp bị đóng trước khi đọc); (2) B5 bổ sung đầy đủ đường prompt đổi giữa lúc kiểm và lúc chạy, đường ghim lỗi (cả _CO_DIR_FD=True tiêm OSError vào _mo_thu_muc_luot lẫn _CO_DIR_FD=False tiêm _danh_tinh trả None, đòi trang_thai=='hong', đúng ly_do_dung (1a), rc mã tham số, 0 lần gọi _phong), đường _phong ném OSError và đường probe hỏng có e.probe (không khoá ket_qua_), đồng thời thay đột biến bất tử 'bỏ khoá ở đường _phong' bằng đột biến đúng tầng 'bỏ điền bốn khoá lúc thay chỗ giữ' (mẫu r1252_bo_dien_san_khoa:17172) cộng 3 đột biến cho đường ghim lỗi; (3) B2 khôi phục khẳng định ket_qua_tep tuyệt đối bằng đường dẫn con nhận + đột biến 'ghi ket_qua_tep tương đối' và chốt ca thứ tự tất định qua _cho_cay_chet_truoc_bam; (4) C3 bổ sung nhánh (b) --human-audit-comment đỏ (sai reviewed_sha) ⇒ K5 vẫn nêu offline:F07 + đột biến 'chạy _human_merge và để nó ném trước khi gom P3' (đối chiếu packet_loop.py:3926–3930 và 4008: K5 vẫn chạy khi K4 đỏ); (5) B1 đặt {KET_QUA_FILE} hai lần trong cùng một đối số (a={KET_QUA_FILE};b={KET_QUA_FILE}) cộng một đối số khác — tự đo Python 3.13: replace(..., 1) để sót b={KET_QUA_FILE} (leftover=True) và thay đối số đầu để sót đối số 2 (leftover=True)."
    },
    {
      "finding_id_truoc": "S11",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Đoạn cuối §8 (dòng 177–179 SPEC.md r4) đã sửa chính xác theo hợp đồng {KET_QUA_FILE} và phạm vi thu hẹp (bỏ D1): 'B1–B6 ra màu chưa làm vì {KET_QUA_FILE} không được thay và run.json thiếu khoá ket_qua_* (lượt vẫn rc=0); C1–C4 và C7 ra chưa làm vì cờ --offline-ket-qua chưa tồn tại (lỗi tham số) hay thiếu dòng MIỄN-HỆ-QUẢ; C5 và C6 xanh sẵn trên nền là đúng'. Tự đo trên cay-kho 9b76f86: launcher.py run với {KET_QUA_FILE} trả rc=0, stdout nguyên văn 'a={KET_QUA_FILE};b={KET_QUA_FILE} {KET_QUA_FILE}', ket_qua_keys=[]; packet_loop.py kiem-merge --offline-ket-qua trả rc=2 'unrecognized arguments: --offline-ket-qua x.json'."
    }
  ]
}
```
