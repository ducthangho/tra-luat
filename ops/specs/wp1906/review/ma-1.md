Đang chờ các tác vụ chạy đột biến trên bản sao ở thư mục tạm (`R1906_DOT_BIEN` 28 mục, `R1885_DOT_BIEN`, `R1884_DOT_BIEN` và phép kiểm sống sót các chốt phụ ở mục 3) hoàn tất.
Đã nhận kết quả `R1885_DOT_BIEN` (5/5 `OK`, `hong=0`). Đang chờ các nhóm đột biến còn lại hoàn tất.
Đã nhận `r1906_0_2` (6/6 `OK`, `hong=0`). Đang chờ các nhóm còn lại hoàn tất.
Đã nhận `r1906_1a` (5/5 `OK`, 1 bỏ qua POSIX `r1906_symlink`, `hong=0`). Đang chờ 5 nhóm còn lại.
Đã nhận `r1906_3a` (5/5 `OK`, 1 bỏ qua POSIX `r1906_khong_do_duoc`, `hong=0`). Đang chờ 4 nhóm còn lại.

Đã nhận `r1906_3b` (5/5 `OK`, `hong=0`). Đang chờ 3 nhóm còn lại.
Đã xong toàn bộ 28 mục `R1906_DOT_BIEN`: 26/26 mục đo được trên Windows đạt `OK giet 1/1`, 2 mục thẻ `posix` bỏ qua sạch (`hong=0`). Đang chờ `R1884_DOT_BIEN` và `survival_check`.
Đang chờ `R1884_DOT_BIEN` (đã qua 5/7 mục) và `survival_check` hoàn tất.
Đang chờ `R1884_DOT_BIEN` và phép kiểm sống sót gộp 6 chốt phụ mục 3 hoàn tất.
Đã nhận `R1884_DOT_BIEN` (7/7 `OK`, `hong=0`). Đang chờ `survival_combo.py` hoàn tất.
Đang chờ kết quả chi tiết của `r1906_phuc_hoi` trong `survival_combo.py`.
Đã ghi và kiểm hợp lệ biên nhận `verdict_lop.v1` tại [ket-qua.json](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/runs/b699384b/ket-qua.json) (`python -B .claude/dev/packet_loop.py kiem-verdict F:\tl-win\session_015GtxrcwtvqbW1WEeYUztCP\runs\b699384b\ket-qua.json` ⇒ `rc=0`, `kiem-verdict HỢP LỆ: wp1906 ma-1 ket_luan=changes_requested`).

- **HEAD đã review:** `35ae649f3725cd00a97abe66cc4876e3ce5bf39d` · **tree:** `be42273d9e27f71d676633561c05d976530d5aa4` · **cha (nền):** `022f86a62b2acb295945f662e24c4520b10073ef` · `git status --short`: sạch (chỉ đọc, 0 tệp ghi trong repo).
- **Đặc tả đóng băng:** `e9771d2ff04110af928e3960b86da9fdbdb9d817:ops/specs/wp1906-r1.md` · **SHA-256:** `7771c750706b6e786f2729295feb2b27f4584542e8ca2b9f7def12b5771c13a6` (khớp).
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` · **Môi trường đo:** Windows (Python 3.12, sandbox), mọi phép đo dùng `HOME`/`USERPROFILE` giả trong `tempfile.TemporaryDirectory()`, không đọc/in/sửa `~/.claude.json` thật.

---

## Các Finding (lượt 1 mã — 1 P2, 2 P3)

### F01
- **Lớp:** `go-lai-trong-finally-lam-lech-so-luot-va-gap-doi-han-khoa`
- **Mức:** `P2`
- **Tệp:dòng:** [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L2086-L2103), [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L2112-L2114), [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L3446), [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L3866-L3874)
- **Đường lỗi:**
  - `_voi_trust_tam` bọc toàn bộ `lenh_run` trong `finally: a.trust_tam.chot()`. Trong khi đó `lenh_run` gọi tường minh `tam.go()` ở hai điểm trước khi thoát: cuối `lenh_run` (dòng 3867, ngay trước `_ghi_so`, in `--json` và `return ma`) và nhánh `except Chan` của khối probe (dòng 3446).
  - Khi `tam.go()` thất bại (vd. `.claude.json.lock` đang bị Claude Code giữ quá 10 giây), `self.giu` vẫn khác `None`, `self.so["tam_trust_da_go"]` là `False`. Ở cuối `lenh_run`, sổ `run.json` đã ghi `trang_thai="trust_tam_chua_go"`, `tam_trust_da_go=False`, stdout `--json` đã in bản ghi ấy và `lenh_run` trả `rc=18`.
  - Ngay khi `lenh_run` trả về (hoặc ném lại `Chan` ở dòng 3448), `finally` gọi `chot()`, thấy `self.giu is not None` nên gọi `self.go()` **lần thứ hai** (đúng như docstring dòng 2087 tự cho phép: *"Gọi lần hai chỉ làm khi lần trước chưa gỡ được"*). Hệ quả trên toàn lớp (cả hai điểm gọi dòng 3867 và 3446):
    1. **Lệch và tự mâu thuẫn `run.json` (§3.4, §3.6):** nếu khoá được nhả ngay sau hạn 10s đầu, lần `go()` thứ hai trong `chot()` thành công, gỡ trust, xoá sổ trust tạm, rồi **ghi đè `run.json`** thành `"trang_thai": "trust_tam_chua_go"` đồng thời `"tam_trust_da_go": true`, `"tam_trust_preflight_sau": "entry_missing"` — mâu thuẫn nội tại trong `run.json`, mâu thuẫn với stdout `--json` (`tam_trust_da_go: false`), mâu thuẫn với `rc=18`, và xoá mất sổ trust tạm dù `trang_thai` và cảnh báo stderr bảo người vận hành chạy `don-trust-tam`. Ở nhánh probe (dòng 3446), `self.luot` là `None` nên trust và sổ bị xoá trong khi `run.json` vẫn ghi `tam_trust_da_go: false`.
    2. **Gấp đôi hạn chờ khoá (§3.2):** khi khoá bị giữ liên tục, `run` chờ 2×`_CHO_KHOA_TRUST_GIAY` = **20 giây** (vượt trần 10 giây của §3.2), in cảnh báo `CANH BAO` hai lần ra stderr, và ghi đè `run.json` thêm một lần nữa (vì `self.go()` trả `self.so` khác rỗng nên luôn truthy).
- **Bằng chứng tự đo:**
  - `PROOF_DOUBLE_GO_TRANSIENT` (`_go_mot_trust_tam` lỗi đúng lần đầu rồi thành công lần hai, kèm `--json`): `rc=18`, `go_calls=2`, `stdout_json`: `trang_thai='trust_tam_chua_go'`, `tam_trust_da_go=False`; nhưng `run.json` trên đĩa bị `chot()` ghi đè thành `trang_thai='trust_tam_chua_go'`, `tam_trust_da_go=True`, `tam_trust_preflight_sau='entry_missing'`, `sach_after=True`.
  - `PROOF_DOUBLE_GO_LOCK_2X` (con giữ `.claude.json.lock`, `_CHO_KHOA_TRUST_GIAY=0.3`): `rc=18`, `lock_attempts=3`, `lock_waits_sec=[0.063, 0.344, 0.312]` (2 lần hết hạn chờ khoá liên tiếp), `canh_bao_count=2`.
  - `PROOF_DOUBLE_GO_PROBE_FAIL` (`_probe_spawn` hỏng, `_go_mot_trust_tam` lỗi lần đầu): `rc=15`, `go_calls=2`, `run_json_da_go=False` nhưng `sach_after=True`, `cfg_after={'projects': {}}`.
- **Cách chữa theo lớp:**
  - Khoá tính lũy đẳng một lần thử gỡ ngay trong `_TrustTam`: khi `self.so["tam_trust_da_go"] is not None`, `go()` trả ngay `self.so` và `chot()` không gọi lại `go()` cũng không ghi đè `run.json` (`if self.giu is None or self.so["tam_trust_da_go"] is not None: return self.so` và `if self.giu is not None and self.so["tam_trust_da_go"] is None and ...` ở `chot()`, 0 dòng ròng tăng thêm). Điều này chặn đồng thời cả hai đường dòng 3867 và dòng 3446, đồng thời giữ nguyên lưới `finally` cho mọi đường thoát sớm chưa hề gọi `go()`.
  - Bổ sung vế kiểm trong `r1906_go_moi_duong` xác nhận khi không gỡ được thì `go()` chỉ thử 1 lần (`CANH BAO` in đúng 1 lần) và không tạo `run.json` mâu thuẫn khi lỗi thoáng qua.

### F02
- **Lớp:** `dung-ke-trust-tam-do-kiem-tra-khong-nguyen-tu` *(dùng lại đúng `class_slug` từ review đặc tả)*
- **Mức:** `P3`
- **Tệp:dòng:** [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L2039-L2049), [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L3430-L3431)
- **Đường lỗi:**
  - Chốt `dau_ch != _dau_cau_hinh_claude(tep_ch)` đã đóng khe dùng ké chính của F02 đặc tả lượt 2 (`CLAIM_A_MID_PROBE_BLOCKED`: `rc=15`, `child_ran=False`).
  - Tuy nhiên khi `co_so` là `False` và `dau_ch` đổi trong lúc probe (do tiến trình khác sửa `~/.claude.json` hoặc do lượt có cờ A vừa cấp-gỡ-`rmdir` xong), `_chan_dung_ke_trust(ws, probe, co_so=False)` chạy `_probe_trust_claude(ws, nha)` **không khoá** và **không hỏi lại `_co_so_trust()` sau lần đọc thứ hai**. Nếu một lượt có cờ C chen vào cấp trust tạm đúng lúc trước lần đọc thứ hai ấy, lượt không cờ đọc thấy `exact_entry` của C và vẫn phóng con khi thư mục sổ đang tồn tại.
- **Bằng chứng tự đo:**
  - `PROOF_A4_REREAD_NO_LOCK_BYPASS` (lượt A lọt trọn trong `chay_cac_probe`, lượt C tạo sổ+trust ngay đầu `_chan_dung_ke_trust(..., co_so=False)`): `rc=0`, `child_ran=True`, `so_exists=True`.
- **Cách chữa theo lớp:**
  - Trong `_chan_dung_ke_trust(ws, probe, co_so)`: nếu `not co_so`, sau khi `_probe_trust_claude(ws, nha)` đạt mà `_co_so_trust()` trở thành `True` thì leo thang gọi lại nhánh có khoá (`_chan_dung_ke_trust(ws, probe, True)`). Khi không có thư mục sổ vẫn giữ nguyên 0 lần khoá theo §3.7.

### F03
- **Lớp:** `lo-hong-do-phu-nghiem-thu-chot-muc-3` *(dùng lại đúng `class_slug` từ review đặc tả)*
- **Mức:** `P3`
- **Tệp:dòng:** [launcher_test.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher_test.py#L10197-L10212), [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1927-L1944), [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1966-L1983), [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L2031-L2032)
- **Đường lỗi:**
  - Cả 3 điểm của F07 đặc tả lượt 2 (`qua_han_giu`, `khong_danh_tinh`, `pha_la`) đã được vá và có đột biến giết `1/1`. Tuy vậy, còn 6 chốt phòng vệ nêu ở mục 3 chưa có ca kiểm hay đột biến nào giết được trong `r1906_*`:
    1. §3.4: phép đọc lại trong khoá sau khi thay ở `_go_mot_trust_tam` (`if _nhom_trust(_doc_cau_hinh_claude(tep.read_bytes()), so["goc"], True): raise ValueError("trust van con")`, dòng 2031).
    2. §3.5: `_co_so_trust()` fail-closed với `OSError` khác `FileNotFoundError`/`RuntimeError` (dòng 1971).
    3. §3.5: `_doc_so_trust()` kiểm `S_ISDIR` / `st_file_attributes & 0x400` chống thư mục sổ là symlink/junction (dòng 1982; ca `so-la-tep` dùng tệp thường nên `os.listdir` vẫn ném `NotADirectoryError` dù bỏ dòng này).
    4. §3.3 bước 4: `khong_trung`, `parse_constant=int` trong `_doc_cau_hinh_claude` và kiểm round-trip `ghi lai lech` trong `_dung_cau_hinh_claude` (các ca JSON trùng/NaN ở `r1906_tu_choi` đều bị chặn ngay ở bước 1 bởi `_probe_trust_claude` trước khi vào `_doc_cau_hinh_claude`).
  - Lưu ý: diff hiện đang ở 449/450 dòng thêm nên nếu bổ sung ca/đột biến cần rút gọn dòng tương ứng trong `launcher_test.py` để giữ trong trần ADR-0053.
- **Bằng chứng tự đo:**
  - `survival_combo.py` (gỡ đồng thời cả 6 chốt trên bản sao ở thư mục tạm, cả 6 neo đều khớp đúng 1 chỗ): `r1906_vong_doi` `rc=0`, `r1906_tu_choi` `rc=0`, `r1906_go_moi_duong` `rc=0`, `r1906_phuc_hoi` `rc=0` (chạy riêng xác nhận `1/1 qua, 0 hong`).
- **Cách chữa theo lớp:**
  - Khi vá F01, ưu tiên khoá tối thiểu 2 chốt cốt lõi ở §3.4–§3.5 (`go_reread` bằng cách giả lập `_thay_cau_hinh_claude` không đổi tệp rồi kiểm `tam_trust_da_go=False`/`rc=18`, và `_co_so_trust` với `PermissionError`) nếu còn ngân sách dòng trong trần 450, hoặc xin miễn P3 theo ADR-0060 M1 cho các chốt phòng vệ tầng hai.

---

## Bằng chứng tự đo mục a tới c (lời khai của executor)

- **a. F02 (dùng ké lọt giữa hai lần hỏi thư mục sổ):**
  - `CLAIM_A_UNCHANGED`: lượt không cờ, cấu hình không đổi ⇒ `rc=0`, `trust_reads=1`, `locks=0`, không có khoá `tam_trust_*`. **Khớp.**
  - `CLAIM_A_CHANGED_NO_SO`: lượt không cờ, cấu hình đổi trong lúc probe (không có thư mục sổ) ⇒ `rc=0`, `trust_reads=2`, `locks=0`. **Khớp.**
  - `CLAIM_A_MID_PROBE_BLOCKED`: lượt khác cấp rồi gỡ + `rmdir` thư mục sổ lọt trọn trong `chay_cac_probe` ⇒ `rc=15`, `child_ran=False`, `trust_reads=2`, `locks=0`. **Khớp** (và đột biến `r1906_dung_ke_lot_tron` `OK giet 1/1`).
  - Còn khe bậc hai khi `co_so=False` mà lượt thứ ba chen đúng trước lần đọc lại không khoá ⇒ **F02 (P3)** (`PROOF_A4_REREAD_NO_LOCK_BYPASS`).
- **b. F07 (hạn giữ khoá 5 giây, không đo được danh tính launcher, `pha` lạ):**
  - Cả 3 vế đã có trong mã ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1914), [#L2064](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L2064), [#L1986](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1986)) và trong `R1906_DOT_BIEN`, tự đo đều `OK giet 1/1`: `r1906_qua_han_giu` (`r1906_tu_choi`), `r1906_khong_danh_tinh` (`r1906_tu_choi`), `r1906_pha_la` (`r1906_phuc_hoi`). **Đạt.**
- **c. `PROOF1_SAME_BYTES` (trùng từng byte với bản launcher định ghi):**
  - `_thay_cau_hinh_claude` bật `con_giu.da_thay = True` ngay trước `_ghi_tep_0600` và hạ `False` nếu `OSError`; nhánh `except BaseException` ở `_them` chỉ nhận của mình khi `con_giu.da_thay and tep.read_bytes() == moi`.
  - Tự đo `CLAIM_C_SAME_BYTES`: tiến trình ngoài ghi trùng từng byte `moi` giữa lúc đọc và lúc thay ⇒ `rc=15`, `child_ran=False`, `trust_preserved=True`, `sach=True`, `bon=[False, None, None]`. Đột biến `r1906_trung_byte`: `OK giet 1/1` (`r1906_tu_choi`). **Đạt.**

---

## Bằng chứng tự đo mục 1 tới 6

1. **Mục 1 (Đối chiếu từng chốt mục 3 của đặc tả `wp1906-r1.md`):**
   - §3.1 (bật cờ, lý do 1 dòng in được, 3 cờ clone sạch chạy trước cấp, chỉ Claude): khớp (`r1906_tu_choi` `dk0`–`dk8`, đột biến `bo_can_sach`, `ly_do_nhieu_dong` `OK 1/1`, `hyp_non_claude_agent` `OK 1/1`).
   - §3.2 (khoá thư mục `proper-lockfile`, chờ 10s, mồ côi > 30s `rmdir`, dấu `ino+mtime_ns`, giữ < 5s, chỉ `rmdir` khoá đúng dấu): khớp trừ **lệch ở F01** khi gỡ thất bại (`chot()` chờ thêm 10s thành 20s).
   - §3.3 (bước 1–6: lọc `entry_missing`/`exact_entry`, dọn chết trong khoá, ghi `cho_them` + `.bak` trước, kiểm danh tính launcher, `/` Windows cho mục mới, giữ dạng cũ, đọc lại byte, chống symlink/trùng khoá/`NaN`/round-trip, `da_them`, không gỡ khi chưa thay): khớp (`CLAIM_C_SAME_BYTES`, `PROOF_CLEAN_DEAD_OTHER_WS`, `r1906_vong_doi`, `r1906_tu_choi`).
   - §3.4 (gỡ sau `_cho_cay_chet_truoc_bam` và trong `finally`, giữ phần Claude tự ghi, `tam_trust_da_go` đọc thẳng trong khoá độc lập `CLAUDE_CONFIG_DIR` và hai dạng khoá, `tam_trust_preflight_sau`, `rc=18`/`trust_tam_chua_go` giữ `ma_thoat` thật và giữ trạng thái lỗi khác `xong`): khớp ở đường chuẩn và đường thoát sớm (`PROOF_BAD_ATTEMPT_STATE_CLEANUP`, `PROOF_KI_CHUP_TRUOC`, `PROOF_HMAC_AFTER_CHOT`), nhưng **lệch ở F01** khi `tam.go()` lỗi rồi `chot()` chạy lại.
   - §3.5 (thư mục `0700`, tệp `0600`, `.json` trước `.bak`, xoá `.bak` trước `.json`, bảng `pha` 5 dòng, chứng minh đã chết không dùng `_con_song_dung_khoa`, sổ hỏng, `don-trust-tam` 0/18, chống dùng ké): khớp (`PROOF_BAD_LEDGER_*` 8/8 ra `don_rc=18`, `PROOF_DON_LOCK_HELD` `rc=18` không traceback, `PROOF_NONEMPTY_OLD_LOCK` `rc=15` giữ nguyên nội dung, `r1906_phuc_hoi`), còn khe phụ ở **F02 (P3)**. Lưu ý thêm: `PROOF_ORPHAN_BAK` cho thấy tệp không phải `.json` sót trong thư mục sổ không bị `don-trust-tam` báo (`don_rc=0`), nhưng tự thân launcher không tạo `.bak` mồ côi vì luôn ghi `.json` trước `.bak` và xoá `.bak` trước `.json`.
   - §3.6–§3.7 (4 khoá `run.json` chỉ khi có cờ, không rò nội dung, không cờ giữ nguyên nền, `--bo-qua-probe` không vượt trust): khớp (`CLAIM_A_UNCHANGED`, `PROOF_NON_CLAUDE`, `r1906_vong_doi`, `r1906_tu_choi`).
2. **Mục 2 (Đường làm trust sót, dùng ké, gỡ nhầm trust người dùng):**
   - Đã tự đo: chết thật khi con đang chạy (`r1906_phuc_hoi` `giet`), hai lượt cùng workspace (`PROOF_CONCURRENT_SAME_WS`: `p1_rc=0`, `same2_flagged_rc=15`, `same_noflag_rc=15`, cả hai `child_ran=False`, cuối cùng `sach=True`), hai lượt khác workspace (`PROOF_CONCURRENT_TWO_WS`: `rc1=0`, `rc2=0`, `sach=True`), PID dùng lại (`r1906_phuc_hoi`), ghi trùng lúc + trùng byte (`CLAIM_C_SAME_BYTES`), tệp bị khoá trên Windows (`PROOF_WIN_LOCK_RETRY_OK`: 3 lần `PermissionError` thử lại thành công, `rc=0`, `sach=True`), hai dạng `/` và `\` (`r1906_vong_doi` `hai-dang`, `r1906_phuc_hoi` `giu5`), khoá mồ côi (`r1906_phuc_hoi`, `PROOF_NONEMPTY_OLD_LOCK`), đường thoát sớm (`PROOF_BAD_ATTEMPT_STATE_CLEANUP`, `PROOF_KI_CHUP_TRUOC`, `PROOF_HMAC_AFTER_CHOT`).
   - Ghi nhận: symlink trên Windows là **chưa đo được trên nền này** (POSIX-only, cần CI Ubuntu / `launcher-windows.yml`).
3. **Mục 3 (Mất dữ liệu & rò nội dung `~/.claude.json`):**
   - `PROOF_LEAK_CONTENT`: `leaked=False` trên các nhánh `explicit_false`, JSON hỏng mang secret, sổ hỏng, và `don-trust-tam`. Trong `_khoa_cau_hinh_claude`, mọi ngoại lệ (`OSError`, `ValueError`/`UnicodeError`/`JSONDecodeError`, `TypeError`, `AttributeError`, `RecursionError`) đều bọc thành `_LoiTrustTam` chỉ chứa `type(e).__name__` kèm `from None`.
   - Không tìm thấy đường mất dữ liệu trong `~/.claude.json`; giữ nguyên trường khác và dữ liệu con ghi thêm (`r1906_vong_doi`).
4. **Mục 4 (Hồi quy lượt không cờ, agent khác, `r1757_cach_ly`):**
   - `git diff 022f86a..HEAD -- .claude/dev/launcher_test.py` xác nhận `r1757_cach_ly` (dòng 9699) **không bị sửa một byte nào**; `r1757_cach_ly` chạy qua (`1/1 qua`).
   - Lượt không cờ: `CLAIM_A_UNCHANGED` (`rc=0`, `trust_reads=1`, `locks=0`, `has_keys=False`).
   - Agent khác (`--agent khong`): `PROOF_NON_CLAUDE` (`rc=0`, `co_so_calls=0`, `dau_calls=0`, `has_tam_keys=False`).
5. **Mục 5 (4 ca `r1906_*`, các nhóm `r1757_*`/`r1884_*`/`r1885_*`, và 28 mục `R1906_DOT_BIEN`):**
   - Kết quả chạy `python -B .claude/dev/launcher_test.py --lap-ca <ca> --lan 1` (tách riêng `passed` / `failed` / `skipped` / `not_run`):
     - **`passed` (13/14):** `r1906_vong_doi` (`1/1 qua`), `r1906_tu_choi` (`1/1 qua`), `r1906_go_moi_duong` (`1/1 qua`), `r1906_phuc_hoi` (`1/1 qua`), `r1757_noi_dung` (`1/1 qua`), `r1757_profile` (`1/1 qua`), `r1757_tinh_moi` (`1/1 qua`), `r1757_cach_ly` (`1/1 qua`), `r1757_neo_va_bo_chan` (`1/1 qua`), `r1884_c01_c19_qua_run` (`1/1 qua`), `r1884_c20_c22_phoi_hop` (`1/1 qua`), `r1884_c23_c24_bao_toan` (`1/1 qua`), `r1885_f19_troi_env` (`1/1 qua`).
     - **`failed` (1/14, lỗi môi trường sandbox có sẵn ở nền):** `r1757_workspace` (`0/1 qua, 1 hong`, `rc=1`, `PermissionError: [WinError 5] Access is denied`). Đối chứng trực tiếp trên bản sao nền `022f86a62b2acb295945f662e24c4520b10073ef` cho lỗi y hệt (`BASE_R1757_WORKSPACE rc=1`, `PermissionError: [WinError 5] Access is denied`), không phải hồi quy của `wp1906`.
     - **`skipped`:** 0 ca trong 14 ca trên.
   - Đột biến chạy trên bản sao ở thư mục tạm (`run_mut_group.py`):
     - `R1906_DOT_BIEN` (28 mục, đã nối vào `DOT_BIEN`): **`passed` 26/26** (`OK giet 1/1` bằng `TinHieuChotCa`), **`failed` 0**, **`skipped` 2** (`r1906_symlink`, `r1906_khong_do_duoc` mang thẻ `("posix", "chot chi co ngu nghia POSIX")`, `KHONG DO DUOC tren nen nay`).
     - `R1885_DOT_BIEN` (5 mục): **`passed` 5/5** (`OK giet 1/1`, `hong=0`).
     - `R1884_DOT_BIEN` (7 mục): **`passed` 7/7** (`OK giet 1/1` hoặc `2/2`, `hong=0`).
     - Kiểm neo toàn bộ bảng `R1757` (30), `R1737` (12), `R1884` (7), `R1885` (5), `R1906` (28): `bad_anchors=[]` (khớp đúng 1 chỗ).
     - **`not_run`:** `R1757_DOT_BIEN`, `R1737_DOT_BIEN` và 2 mục POSIX của `R1906_DOT_BIEN` chưa chạy đột biến đầy đủ ở phiên Windows này (do `ci-dot-bien-du.yml` / `launcher-windows.yml` đo sau review); `ruff` không có trong môi trường sandbox này (`ruff: not recognized`, `python -B -m ruff`: `No module named ruff`), đã kiểm thay thế bằng `ast.parse` (cả 2 tệp sạch) và kiểm import mới thêm (`functools`, dùng 2 lần).
   - Thiếu mục ở `R1906_DOT_BIEN` so với mục 3: đã đo bằng `survival_combo.py` ⇒ **F03 (P3)**.
6. **Mục 6 (Phạm vi, Review Class, phân loại Windows M3):**
   - **Phạm vi:** `git diff --numstat 022f86a62b2acb295945f662e24c4520b10073ef..HEAD`:
     - `.claude/dev/launcher.py`: `+307 / -1`
     - `.claude/dev/launcher_test.py`: `+142 / -0`
     - Tổng: **2 tệp** (đúng `write_set`), **449 dòng thêm** (`<= 450` theo ADR-0053, còn 1 dòng biên). `git diff --check`: `rc=0`.
   - **Review Class:** đo bằng `ops/lease_publish.py` `_tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` ⇒ **`sensitive`** (khớp đặc tả).
   - **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
     1. Bước 1 (làn lưu trữ M8): không khớp.
     2. Bước 2 (`required`): **KHỚP VÀ DỪNG** — diff chạm `.claude/dev/**`, thêm các từ khoá `platform.system` (2), `subprocess` (3), `encoding=` (10) trong `*.py`, và đặc tả khai `windows: required` ⇒ chốt **`required`**.

---

## Bảng lớp (ADR-0068)

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` |
|---|---|---|---|
| `go-lai-trong-finally-lam-lech-so-luot-va-gap-doi-han-khoa` | `["F01"]` | `mo` | `P2` |
| `dung-ke-trust-tam-do-kiem-tra-khong-nguyen-tu` | `["F02"]` | `mo` | `P3` |
| `lo-hong-do-phu-nghiem-thu-chot-muc-3` | `["F03"]` | `mo` | `P3` |

KET_LUAN: changes_requested
