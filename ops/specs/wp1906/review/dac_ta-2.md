Đã ghi và kiểm hợp lệ biên nhận `verdict_lop.v1` tại [ket-qua.json](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/runs/6b36bf16/ket-qua.json) (`python -B .claude/dev/packet_loop.py kiem-verdict F:\tl-win\session_015GtxrcwtvqbW1WEeYUztCP\runs\6b36bf16\ket-qua.json --truoc ops/specs/wp1906/review/verdict_lop/dac_ta-1.json` ⇒ `rc=0`, `kiem-verdict HỢP LỆ: wp1906 dac_ta-2 ket_luan=approve`).

- **HEAD đã review:** `7b4429842ac331b0f3daf82ac60d629c195fd8e4` · **tree:** `82a009471605be4c4ca0cbdf67234192aef1ba22` · `git status --short`: sạch (chỉ đọc).
- **Đặc tả:** [wp1906-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-r1.md) · **SHA-256:** `7771c750706b6e786f2729295feb2b27f4584542e8ca2b9f7def12b5771c13a6` (18.885 byte, 149 dòng, thuần LF).
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (F01 – F07 từ lượt 1)

Mọi phép thử chạy trên bản sao độc lập của nền `022f86a62b2acb295945f662e24c4520b10073ef` áp [nhap8.diff](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/nhap8.diff) trong `tempfile.TemporaryDirectory()` ngoài workspace với `HOME`/`USERPROFILE` giả và đã gỡ `CLAUDE_CONFIG_DIR`.

| Finding | `class_slug` | Nhãn | Bằng chứng tự đo lại |
|---|---|---|---|
| **F01** | `go-nham-trust-nguoi-dung-do-so-chua-commit` | **ĐÃ VÁ THẬT** | Đặc tả §3.3 bước 3–5 và §3.5 đã thêm sổ theo pha (`cho_them`/`da_them`/`cho_go`) kèm `sha_a`/`sha_b`, ghi `.json` trước `.bak` và xoá `.bak` trước `.json`, cấm chạy đường gỡ khi cấu hình chưa bị thay, và bảng 5 dòng xử lý sổ chết giữ cả trust lẫn sổ khi băm lệch. Đo trên bản sao áp `nhap8.diff`: `PROOF1_DIFF_BYTES` (`rc=15`, `cfg_ok=True`, `sach=True`, `bon=[False, None, None]`), `PROOF2_CRASH_CHO_THEM_USER_TRUST` (`don_rc=18`, `trust_preserved=True`, `ledger_kept=True`). *(Lưu ý riêng cho `nhap8.diff` — **nháp sai, đặc tả §3.3 bước 5 đúng**: `PROOF1_SAME_BYTES` cho thấy nếu tiến trình ngoài tình cờ ghi trùng nguyên byte `moi`, nhánh `except BaseException:` của `nhap8.diff` dùng `tep.read_bytes() != moi` nên vẫn gán `self.giu` và gỡ nhầm trust người dùng; cần sửa `nhap8.diff` theo dõi cờ đã gọi `_ghi_tep_0600` thay vì so byte `moi`.)* |
| **F02** | `dung-ke-trust-tam-do-kiem-tra-khong-nguyen-tu` | **VÁ HỜ** | Toàn bộ phần P1 lượt 1 đã đóng: §3.3 bước 1–2 đưa cả `exact_entry` vào khoá dọn sổ chết; §3.5 fail-closed thư mục sổ (`PROOF7_SO_FAIL_CLOSED_ON_EACCES=True`) và gấp `\`→`/` trên Windows (`PROOF8_SLASH_MATCH_ON_WIN=True`); `PROOF3_OLD_TOCTOU` bị chặn (`rc=15`, `child_ran=False`). Tuy nhiên còn khe hở hẹp mức **P3** chưa đóng và chưa khai ở §7: `NEW_PROOF_A_MID_PROBE_TOCTOU` chứng minh lượt có cờ khởi chạy giữa lúc lượt không cờ chạy `_probe_spawn` rồi dọn + `rmdir` thư mục sổ ngay sau `_probe_trust_claude` làm cả hai lần `_co_so_trust()` đều trả `False` ⇒ `rc=0`, `child_ran=True`, `cfg_now={'projects': {}}`. Mang sang dưới ID `F02` (hạ mức `P3`). |
| **F03** | `xac-minh-song-chet-khong-an-toan-tren-nen` | **ĐÃ VÁ THẬT** | Đặc tả §3.3 bước 3 và §3.5 cấm dùng `_con_song_dung_khoa` trên POSIX, đòi chứng minh đã chết (PID không còn hoặc khác khoá đo được), giữ nguyên khi không đo được, từ chối cấp nếu không đo được danh tính chính launcher, và ràng buộc kiểu/rỗng/`pid > 0`. Đo lại: `PROOF4_LINUX_UNKNOWN_DEAD=False`, `NEW_PROOF_C_CAP_NO_ID` (`rc=15`, `cfg={'projects': {}}`, `sach=True`), `r1906_phuc_hoi` qua (`qua`, 37.77s) cả PID tái dùng/sống/máy khác/sổ hỏng. |
| **F04** | `khoa-claude-json-thieu-phuc-hoi-va-xung-dot-proper-lockfile` | **ĐÃ VÁ THẬT** | Đặc tả §3.2 chốt giao thức `proper-lockfile`: thu hồi khoá mồ côi > 30 giây bằng `rmdir` (không phá khoá mới hơn), nhớ `ino`+`mtime`, từ chối ghi nếu mất dấu khoá hoặc giữ ≥ 5 giây, chỉ `rmdir` khoá còn đúng dấu, và khai khe thu hồi hẹp ở §7. Đo lại: `PROOF6_STALE_LOCK_35S` (`don_rc=0`, `cfg={'projects': {}}`, `sach=True`); `r1906_tu_choi` qua (`qua`, 22.48s) các ca khoá bị giữ và khoá bị chiếm lại (`mat-khoa`); trên Windows các đột biến `r1906_khoa_mo_coi`, `r1906_khoa_mat_van_ghi`, `r1906_xoa_khoa_nguoi_khac` đều `OK giet 1/1`. |
| **F05** | `sai-co-che-ci-windows-va-thieu-cap-nen-m3` | **ĐÃ VÁ THẬT** | Đặc tả §5 A6 buộc nối `R1906_DOT_BIEN` (≥ 20 mục) vào `DOT_BIEN` và gắn thẻ `("posix", lý do)` cho chốt chỉ có nghĩa POSIX; A7 gọi tay `workflow_dispatch` trên [launcher-windows.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml) (`runner_set=windows-and-ubuntu`, kiểm checkout SHA == `H`), ghép cặp nền `022f86a` + `H` trong một lệnh trên máy Windows thật (M3(a)–(c), M4), và khai 2 điểm E3 ở cuối mục 5 xin chủ kho duyệt cùng đặc tả. Đo lại trên `nhap8.diff` trên Windows: 23/23 mục `R1906_DOT_BIEN` nằm trong `DOT_BIEN`, **21/21 đột biến Windows `OK giet 1/1`**, 2 mục `r1906_symlink` và `r1906_khong_do_duoc` mang thẻ `posix` bỏ qua sạch (`KHONG DO DUOC tren nen nay`), 0 sống sót. |
| **F06** | `xung-dot-hai-dang-khoa-windows-va-troi-env-khi-go` | **ĐÃ VÁ THẬT** | Đặc tả §3.4 tách rõ `tam_trust_da_go` (đọc trực tiếp tệp trong khoá, không còn trust `true` ở `/` lẫn `\`, độc lập `CLAUDE_CONFIG_DIR` và không coi hai dạng khoá có dữ liệu là lỗi, xoá sổ sau khi đọc) với `tam_trust_preflight_sau` (kết quả thô của bộ đọc trust, nêu rõ hai ca `custom_profile` và `config_invalid`), khớp A2 và A4. Đo lại: `PROOF5_WIN_DUAL_SLASH` (`rc=0`, `trang_thai='xong'`, `bon=[True, True, 'config_invalid']`, `sach=True`) và `r1906_go_moi_duong` (nhánh `troi`) qua (`qua`, 10.33s). |
| **F07** | `lo-hong-do-phu-nghiem-thu-chot-muc-3` | **VÁ HỜ** | Đã phủ gần như toàn bộ ~18 chốt thiếu ở lượt 1 vào A2–A6 và sửa câu `_cho_cay_chet_truoc_bam` ở §3.4. Còn 2 chốt phòng vệ bậc hai mới thêm ở mục 3 chưa có tiêu chí/đột biến đo ở A1–A7 (mức **P3**): hạn giữ khoá `< 5 giây` (§3.2) và từ chối cấp khi không đo được danh tính chính launcher (§3.3 bước 3) — đo `SURVIVAL_CHECK` gỡ đồng thời cả hai chốt trong `nhap8.diff` thì cả 4/4 ca `r1906_*` vẫn `qua`. Ngoài ra §3.5 chưa liệt kê `pha` ngoài `{cho_them, da_them, cho_go}` là sổ hỏng (`NEW_PROOF_B_UNKNOWN_PHA`: `rc_no_trust=0`, `rc_with_trust=18`). Mang sang dưới ID `F07` (hạ mức `P3`). |

---

## Các Finding còn mở (lượt 2 — 0 P0/P1/P2, 2 P3)

### F02 (mang sang từ lượt 1)
- **Lớp:** `dung-ke-trust-tam-do-kiem-tra-khong-nguyen-tu`
- **Mức:** `P3`
- **Đường lỗi:**
  - §3.5 ("Không dùng ké") kiểm sự tồn tại của thư mục `~/.claude.json.tl-tam-trust/` trước và sau `chay_cac_probe`, còn đường dọn xoá luôn thư mục bằng `rmdir`. Nếu lượt có cờ A bắt đầu **sau** phép kiểm trước probe của lượt không cờ B (trong lúc B chạy `_probe_spawn` = `claude --version`, cửa sổ dài ~0,5–3 giây), giữ trust tạm lúc B đọc `_probe_trust_claude`, rồi dọn xong + `rmdir` thư mục sổ trong khe ngắn ngay trước phép kiểm sau probe của B, cả hai lần kiểm tồn tại đều trả `False` ⇒ B bỏ qua khoá và phóng Claude không cờ trên workspace chưa trust.
  - Khe thứ hai rất hẹp (khoảng dưới 1 ms trừ khi OS đổi lịch tiến trình), hẹp hơn khe `read_bytes → fsync → os.replace` đã được chấp nhận ở §7, nhưng **§7 chưa khai nhận giới hạn này** (hoặc dùng epoch để bịt hẳn).
- **Bằng chứng tự đo:**
  - `NEW_PROOF_A_MID_PROBE_TOCTOU` trên `nhap8.diff`: hook `_probe_spawn` tạo sổ + trust tạm của lượt A, hook `_probe_trust_claude` dọn trust + `rmtree(so)` ngay sau khi đọc `exact_entry` ⇒ `rc=0`, `child_ran=True`, `cfg_now={'projects': {}}`, `so_exists=False`.
- **Cách chữa theo lớp:**
  - Khi thi công (hoặc cập nhật đặc tả nếu muốn đóng trước khi đóng băng): hoặc giữ thư mục sổ kèm tệp `epoch` nhỏ đổi trong khoá mỗi lần thêm/gỡ (lượt không cờ chỉ vào khoá khi có `*.json` hoặc `epoch` đổi giữa trước và sau probe — giữ nguyên 0 khoá và 1 lần đọc trust ở §3.7), hoặc khai tường minh khe hẹp này vào §7 cùng khe `read_bytes → os.replace`.

### F07 (mang sang từ lượt 1)
- **Lớp:** `lo-hong-do-phu-nghiem-thu-chot-muc-3`
- **Mức:** `P3`
- **Đường lỗi:**
  - Hai chốt phòng vệ bậc hai mới thêm ở lượt 2 chưa có tiêu chí trong A1–A7 và chưa có đột biến trong A6:
    1. §3.2: hạn giữ khoá dưới **5 giây** (`time.monotonic() - bat_dau < han`) trước khi thay cấu hình (A3 mới đo mất dấu `ino`/`mtime` qua `mat-khoa`, chưa đo giữ quá 5 giây mà `ino`/`mtime` không đổi).
    2. §3.3 bước 3: từ chối cấp trust khi **không đo được danh tính của chính launcher** (`_khoa_danh_tinh(os.getpid()) is None`).
  - Ngoài ra ở §3.5: câu định nghĩa sổ hỏng (*"Sổ thiếu trường, sai kiểu, chuỗi rỗng hay `pid <= 0` là sổ hỏng"*) chưa liệt kê `pha` nằm ngoài `{cho_them, da_them, cho_go}` (hệ quả trên `nhap8.diff`: nếu không còn trust thì `don-trust-tam` vẫn xoá sổ mang `pha` lạ thay vì giữ lại báo `rc=18`; nếu còn trust thì vẫn giữ an toàn).
  - Cả ba đều là phòng vệ bậc hai (có lớp chắn chính phía sau: `ino`/`mtime` ở §3.2, kiểm sổ hỏng ở `_doc_so_trust` khi `khoa=None`), nên xếp `P3`.
- **Bằng chứng tự đo:**
  - `SURVIVAL_CHECK` trên `nhap8.diff`: gỡ đồng thời ` and time.monotonic() - bat_dau < han` và `if not toi: raise ValueError(...)` khỏi `launcher.py` (`ANCHOR_5S_COUNT=1`, `ANCHOR_OWN_ID_COUNT=1`) ⇒ cả 4/4 ca `r1906_vong_doi`, `r1906_tu_choi`, `r1906_go_moi_duong`, `r1906_phuc_hoi` đều vẫn trả `qua`.
  - `NEW_PROOF_B_UNKNOWN_PHA`: sổ `pha="bogus_phase"` ⇒ `rc_no_trust=0`, `rc_with_trust=18`.
- **Cách chữa theo lớp:**
  - Thêm 2 vế kiểm ngắn vào `r1906_tu_choi` (giữ khoá quá hạn `_GIU_KHOA_TOI_DA_GIAY` ⇒ `rc=15`; `_khoa_danh_tinh` trả `None` khi cấp ⇒ `rc=15`) cùng đột biến tương ứng, và siết `_doc_so_trust` đòi `so["pha"] in ("cho_them", "da_them", "cho_go")`.

---

## Bằng chứng tự đo từng mục 1 tới 7

1. **Mục 1 (Băm đặc tả & HEAD):**
   - `git rev-parse HEAD` ⇒ `7b4429842ac331b0f3daf82ac60d629c195fd8e4`; `HEAD^{tree}` ⇒ `82a009471605be4c4ca0cbdf67234192aef1ba22`.
   - `sha256(ops/specs/wp1906-r1.md)` ⇒ `7771c750706b6e786f2729295feb2b27f4584542e8ca2b9f7def12b5771c13a6` (18.885 byte, 149 dòng, 0 CRLF — khớp đề bài).
   - Blobs tại nền `022f86a62b2acb295945f662e24c4520b10073ef` và tại `HEAD` khớp §1: [.claude/dev/launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py) = `3bf1a8eb9e933ee15866503590ffd53fe80425f0`; [.claude/dev/launcher_test.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher_test.py) = `2946294e447ffc7d36845215f3530d466752539c`.
   - `git apply --numstat nhap8.diff`: `306/1` (`launcher.py`) + `139/0` (`launcher_test.py`) = **445 dòng thêm** (khớp §3.7 và dưới trần 450 của ADR-0053); `git apply --check` `rc=0`; `git diff --check` `rc=0`.
2. **Mục 2 (Đối chiếu §1 & §3 với mã nền `022f86a`):**
   - Thứ tự `lenh_run` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L3098-L3580)), `chay_cac_probe` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1888-L1918)), `_CAP_TRUST_CLAUDE` và `_doc_trust_claude` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1780-L1865)), chốt F19 (`dau_profile` trước probe, so ở dòng 3307), `_con_song_dung_khoa` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L800-L808)), `_ghi_tep_0600` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1383-L1422)) và `r1757_cach_ly` ([launcher_test.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher_test.py#L9698-L9748)) đều khớp với mô tả trong §1 và §3. Không có chỗ nào đặc tả nói sai về nền (câu `_cho_cay_chet_truoc_bam` ở §3.4 và lưu ý `_con_song_dung_khoa` trên POSIX ở §3.5 đã chính xác).
   - Chạy thử tập ca mục tiêu trên Windows trên bản sao áp `nhap8.diff`: `r1906_vong_doi` (`qua`, 17.42s), `r1906_tu_choi` (`qua`, 22.48s), `r1906_go_moi_duong` (`qua`, 10.33s), `r1906_phuc_hoi` (`qua`, 37.77s), `r1757_cach_ly` (`qua`, 21.99s), `r1757_neo_va_bo_chan` (`qua`, 21.14s), `r1757_noi_dung` (`qua`, 1.41s), `r1757_profile` (`qua`, 0.75s), `r1757_tinh_moi` (`qua`, 0.45s), `r1884_c01_c19_qua_run` (`qua`, 49.95s), `r1884_c20_c22_phoi_hop` (`qua`, 24.16s), `r1884_c23_c24_bao_toan` (`qua`, 12.24s), `r1885_f19_troi_env` (`qua`, 17.67s). Riêng `r1757_workspace` gặp `[WinError 5] Access is denied` do hạn chế tạo symlink của sandbox Windows (đối chứng trên nền `022f86a` chưa vá ra lỗi y hệt). Đột biến trên Windows: `R1906_DOT_BIEN` **21/21 `OK giet 1/1`** + 2 mục POSIX bỏ qua sạch; `R1885_DOT_BIEN` **5/5 `OK giet 1/1`**.
3. **Mục 3 (Trust còn sót / dùng ké / gỡ nhầm trust người dùng):**
   - Bảng `pha` 5 dòng (§3.5) và cấm chạy đường gỡ khi chưa thay tệp (§3.3 bước 5) đã chặn gỡ nhầm trust người dùng (`PROOF1_DIFF_BYTES`, `PROOF2_CRASH_CHO_THEM_USER_TRUST`); riêng `nhap8.diff` lệch đặc tả ở ca trùng byte `PROOF1_SAME_BYTES`.
   - Khoá mồ côi > 30s (`PROOF6_STALE_LOCK_35S`), PID tái dùng, tiến trình sống/máy khác/không đo được (`PROOF4_LINUX_UNKNOWN_DEAD=False`), hai dạng `/`–`\` (`PROOF5_WIN_DUAL_SLASH`, `PROOF8_SLASH_MATCH_ON_WIN`), fail-closed thư mục sổ (`PROOF7_SO_FAIL_CLOSED_ON_EACCES=True`), symlink, khoá bị chiếm lại đều hoạt động đúng.
   - Còn khe hẹp dùng ké giữa `_probe_spawn` và kiểm tồn tại sau probe: **F02 (P3)** (`NEW_PROOF_A_MID_PROBE_TOCTOU`).
4. **Mục 4 (Mất dữ liệu và rò nội dung `~/.claude.json`):**
   - Chống mất dữ liệu: giữ khoá `.claude.json.lock` đúng giao thức `proper-lockfile` (< 5s, kiểm `ino`+`mtime` trước `os.replace` và trước `os.rmdir`), kiểm đọc lại byte, chống khoá JSON trùng/`NaN`/lệch round-trip, giữ nguyên phần Claude tự ghi.
   - Chống rò nội dung: ngoại lệ `_LoiTrustTam` chỉ mang thông điệp cố định + tên lớp lỗi, `from None`; ghi `.json` trước `.bak` và xoá `.bak` trước `.json` tránh `.bak` mồ côi; quyền `0700`/`0600` (POSIX) được kiểm trong A2; kiểm không rò nội dung cấu hình trên mọi lượt của cả 4 ca.
5. **Mục 5 (Soi phần mới & độ phủ A1–A7):**
   - **Bảng `pha` ở 3.5:** mạch lạc, an toàn với mọi điểm chết (`cho_them`, `da_them`, `cho_go`), khe duy nhất ở `da_them` khi người dùng xoá rồi tự cấp lại đã khai ở §7; chỉ thiếu liệt kê `pha` ngoài tập 3 giá trị là sổ hỏng (**F07 P3**).
   - **Thu hồi khoá mồ côi 30 giây ở 3.2:** giải quyết kẹt vĩnh viễn của lượt 1, tạo biên an toàn gấp 3 lần mốc `stale` ~10s của `proper-lockfile`, kết hợp giữ khoá < 5s và kiểm `ino`+`mtime` khi ghi/nhả.
   - **Nghĩa mới `tam_trust_da_go` ở 3.4:** tách rạch ròi xác minh thực tế đã gỡ (`tam_trust_da_go`, đọc thẳng tệp trong khoá, độc lập `CLAUDE_CONFIG_DIR` và hai dạng khoá có dữ liệu) với chẩn đoán `tam_trust_preflight_sau`; giải quyết triệt để F06.
   - **Hai điểm E3 ở cuối mục 5:** phân loại đúng theo [0067-danh-sach-dong-va-uy-quyen-thuong-truc.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md) (điểm 1 khác lời Issue #1906; điểm 2 thu hẹp tập test ghép cặp cục bộ M3(a) có bù trọn bộ + `--dot-bien` qua `workflow_dispatch` trên `launcher-windows.yml`), kéo theo đặc tả cần chủ kho duyệt băm theo QĐ2 của ADR-0067.
   - **Độ phủ A1–A7:** cả A1 tới A7 đều có phép đo làm nó đỏ rõ ràng; còn 2 chốt phòng vệ bậc hai ở mục 3 chưa có tiêu chí đo (hạn giữ khoá `< 5 giây` ở §3.2 và từ chối cấp khi không đo được danh tính chính launcher ở §3.3 bước 3) ⇒ **F07 (P3)**.
6. **Mục 6 (ADR-0053, ADR-0055, Review Class, Windows M3, lý do không gắn nhãn `windows`):**
   - **ADR-0053** (`tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`): đúng 1 dòng khớp regex nguyên byte (LF); `is-shallow=false`; `git cat-file -e L:docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md` ⇒ `rc=0`; `L^1:...` ⇒ `rc=128`; `L` thuộc `--first-parent origin/master` ⇒ **HỢP LỆ** (trần `sensitive`: ≤ 6 tệp / ≤ 450 dòng thêm).
   - **ADR-0055** (`tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`): đúng 1 dòng khớp regex, 0 dòng `ADR-0052`; `cat-file -e L:...` ⇒ `rc=0`; `L^1:...` ⇒ `rc=128`; `L` thuộc `--first-parent origin/master` ⇒ **HỢP LỆ**; kết hợp dòng 2 `tran_dung_som: ADR-0069` nên theo [0069-dung-som-vong-va.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/adr/0069-dung-som-vong-va.md) Q2 trần thấp hơn thắng (5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi Codex đặc tả/revision, 3 revision).
   - **Review Class:** đo bằng `ops/lease_publish.py` `_tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` ⇒ **`sensitive`**, khớp YAML `review_class: sensitive`.
   - **Phân loại Windows theo đúng thứ tự `ADR-0060` M3** ([0060-dieu-kien-merge-va-moc-ready.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#L48-L59)):
     1. Bước 1 (làn lưu trữ M8): không khớp.
     2. Bước 2 (`required`): **KHỚP VÀ DỪNG** — write set chạm `.claude/dev/**`, diff thêm `platform.system`/`encoding=`/`pathlib` trong `*.py`, và đặc tả khai `windows: required` ⇒ **`required`**.
   - **Lý do không gắn nhãn `windows`:** đã đo trực tiếp trên [ci_duong_nhanh.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/ci_duong_nhanh.py#L142) (`.claude/dev/launcher.py` nằm trong `PHU_THUOC_PACKET_LOOP`), [ci.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/ci.yml#L1200-L1234), [packet_loop_test_manh.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/packet_loop_test_manh.py#L130-L150) và [launcher-windows.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml#L45-L55): hoàn toàn chính xác về cơ chế CI, và A7 đã bù đúng bằng `workflow_dispatch` (`runner_set=windows-and-ubuntu`) kèm xin chủ kho duyệt E3.
7. **Mục 7 (Cô lập `~/.claude.json` thật):**
   - Mọi phép thử chạy trong `tempfile.TemporaryDirectory()` ngoài workspace với `HOME`/`USERPROFILE` giả và đã gỡ `CLAUDE_CONFIG_DIR`. Không đọc, không in, không sửa `~/.claude.json` thật. Không ghi hay sửa tệp nào trong workspace.

---

## Bảng lớp (ADR-0068)

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` |
|---|---|---|---|
| `go-nham-trust-nguoi-dung-do-so-chua-commit` | `[]` | `dong` | `null` |
| `dung-ke-trust-tam-do-kiem-tra-khong-nguyen-tu` | `["F02"]` | `mo` | `P3` |
| `xac-minh-song-chet-khong-an-toan-tren-nen` | `[]` | `dong` | `null` |
| `khoa-claude-json-thieu-phuc-hoi-va-xung-dot-proper-lockfile` | `[]` | `dong` | `null` |
| `sai-co-che-ci-windows-va-thieu-cap-nen-m3` | `[]` | `dong` | `null` |
| `xung-dot-hai-dang-khoa-windows-va-troi-env-khi-go` | `[]` | `dong` | `null` |
| `lo-hong-do-phu-nghiem-thu-chot-muc-3` | `["F07"]` | `mo` | `P3` |

KET_LUAN: approve
