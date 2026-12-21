# Báo cáo Review Mã Độc Lập — #1808 R2/g1 (Lượt 2)

## 1. Thông tin danh tính, mốc SHA và phạm vi

- **Packet:** `agy-hai-che-do-b-api` (#1808, revision `2`, generation `1`, `review_class: sensitive`, `assurance_target: cross_approved`)
- **Đặc tả đóng băng (`spec_sha256`):** `4f34c66ce9546bb25aa6e8a9241501b35480e1a0aff662b0c6df2d3bad0ea7a1`
- **Identity reviewer:**
  - `role`: `reviewer` (phiên độc lập, chỉ đọc, offline trước push)
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `model_cau_hinh`: Gemini Neon (High) (lời khai cấu hình phiên)
  - `model_phuc_vu`: `KHONG_DO_DUOC` (không có biên nhận runtime máy chủ theo ADR-0065)
  - `effort_phuc_vu`: `KHONG_DO_DUOC`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - `sandbox_mode`: chỉ đọc theo giới hạn lệnh được cấp; không ghi tệp, không đọc env/secrets/credentials, không gọi mạng, không thực thi mã ứng viên
- **Mốc Git thực đo tại checkout `C:/tl-win/wp1808g1/reviewer2`:**
  - `reviewed_sha` (`HEAD`): `4465cc682dcffc22e41c639212d6aedeb499f1a4` (khớp yêu cầu)
  - `tree` (`HEAD^{tree}`): `4bba42a6511d1a8ca6900293448325d9b124c618` (khớp yêu cầu)
  - `base_sha`: `30866b0807c382ffc6df4141e51f3938b1680bb0`
  - `luot_truoc_sha`: `60a62aa66b1b876013b4f58bdf81580afdd62623` (biên nhận `ad191bad9beca9e02b5bd1000d0e6bf7bd961a7e`)
- **Phạm vi diff (so với nền `30866b0807c382ffc6df4141e51f3938b1680bb0`):**
  - [.claude/dev/launcher.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher.py): `+122 / -2`
  - [.claude/dev/launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py): `+306 / -13`
  - [docs/GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer2/docs/GOI_AGENT_DA_NEN.md): `+22 / -2`
  - **Tổng:** 3 tệp, `+450 / -17` (khớp tuyệt đối `write_set`, không chạm tệp ngoài phạm vi; đúng ngưỡng dòng thêm so với trần `ADR-0053`).
- **Tệp bối cảnh đã đọc đối chiếu:** [.claude/dev/agy_route.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/agy_route.py), [scripts/tl_gws.py](file:///C:/tl-win/wp1808g1/reviewer2/scripts/tl_gws.py), [scripts/tl.py](file:///C:/tl-win/wp1808g1/reviewer2/scripts/tl.py), [.claude/dev/launcher_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_test.py), [.claude/dev/ci_dang_ky_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/ci_dang_ky_test.py), [docs/THE_VONG_VA_REVIEW.md](file:///C:/tl-win/wp1808g1/reviewer2/docs/THE_VONG_VA_REVIEW.md), [docs/PROTOCOL_DA_PHIEN.md](file:///C:/tl-win/wp1808g1/reviewer2/docs/PROTOCOL_DA_PHIEN.md), [CLAUDE.md](file:///C:/tl-win/wp1808g1/reviewer2/CLAUDE.md), [CONTEXT.md](file:///C:/tl-win/wp1808g1/reviewer2/CONTEXT.md).

## 2. Lệnh đã đo và trạng thái kiểm chứng

| Lệnh | Mã thoát | Trạng thái | Bằng chứng dương |
|---|---|---|---|
| `git rev-parse HEAD` | `0` | `passed` | `4465cc682dcffc22e41c639212d6aedeb499f1a4` |
| `git rev-parse "HEAD^{tree}"` | `0` | `passed` | `4bba42a6511d1a8ca6900293448325d9b124c618` |
| `git diff --check 30866b0807c382ffc6df4141e51f3938b1680bb0 4465cc682dcffc22e41c639212d6aedeb499f1a4` | `0` | `passed` | Đầu ra rỗng (0 lỗi khoảng trắng/EOF) |
| `git diff --numstat 30866b0807c382ffc6df4141e51f3938b1680bb0 4465cc682dcffc22e41c639212d6aedeb499f1a4` | `0` | `passed` | `122/2` `launcher.py`, `306/13` `launcher_agy_test.py`, `22/2` `docs/GOI_AGENT_DA_NEN.md` |
| `git diff 60a62aa66b1b876013b4f58bdf81580afdd62623 4465cc682dcffc22e41c639212d6aedeb499f1a4` | `0` | `passed` | Đọc trọn 290 dòng delta lượt 1 → lượt 2 |
| `git diff 30866b0807c382ffc6df4141e51f3938b1680bb0 4465cc682dcffc22e41c639212d6aedeb499f1a4` | `0` | `passed` | Đọc trọn 609 dòng diff toàn ứng viên |

- **Tổng hợp trạng thái kiểm tra trong phiên review này:**
  - `passed`: 6/6 lệnh Git xác minh tĩnh nêu trên.
  - `failed`: 0.
  - `skipped`: 0.
  - `not_run`: toàn bộ lệnh thực thi mã ứng viên (`launcher_agy_test.py`, `launcher_test.py` gồm `--dot-bien` và `t117/t134/t140/t145–t148`, `ci_dang_ky_test.py`, `doc-claims-check`), cùng `M3`/`N12` trên máy Windows `DESKTOP-T9R33P2` và CI sau push (cấm thực thi theo ràng buộc phiên review chỉ đọc).

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu từng finding của Lượt 1 (`60a62aa66b1b876013b4f58bdf81580afdd62623`, biên nhận `ad191bad9beca9e02b5bd1000d0e6bf7bd961a7e`) trên `4465cc682dcffc22e41c639212d6aedeb499f1a4`:

### F1 — `windows-dot-bien-don-cay-song-sot-do-job-close` (P1) — **ĐÃ VÁ THẬT**
- **Chứng cứ tự đo:**
  - Mã sản phẩm trong `_chay_agy_doctor` ([launcher.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher.py#L5012-L5039)) giữ nguyên đầy đủ lớp bảo vệ Windows: gắn Job Object `_job_windows(p.pid)` (có `KILL_ON_JOB_CLOSE`), gọi `_giet_windows(p.pid, job=job)` khi `TimeoutExpired`, thu hồi hữu hạn `p.wait(timeout=3)` và đóng handle trong `finally` bằng `ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(job))` (an toàn hơn với handle 64-bit khi `argtypes` chưa đặt).
  - Đột biến Windows trong [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L533-L534) thay đúng dòng duy nhất `'job = _job_windows(p.pid) if os.name == "nt" else None'` (đã xác minh mỏ neo duy nhất trong `launcher.py`: `lenh_run` tại [launcher.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher.py#L3038) là `job = _job_windows(p.pid)` không có nhánh `if os.name == "nt"`) thành `job = None\n        _giet_windows = lambda pid, job: p.kill()`.
- **Phản chứng:** Khi áp đột biến trên Windows ở lượt đầu `rlagy_treo` (`("models", True)` — wrapper `tl.py` sinh con `agy` treo chờ `LOG.thoat`), không tạo Job Object (nên `CloseHandle` không chạy và `KILL_ON_JOB_CLOSE` không cứu được con) và `_giet_windows` chỉ giết cha `p.kill()`, để con `agy` sống sót; `da_don(1)` trả `False`, chốt `"don"` ném đúng `TinHieuChotCa("rlagy_treo", "don")`, sau đó khối `finally` chạm `thoat` và kiểm `da_don(3)` dọn sạch con. Nhánh POSIX giữ nguyên đột biến `os.killpg` → `p.kill()`.

### F2 — `cli-gia-timeout-race-windows` (P2) — **ĐÃ VÁ THẬT**
- **Chứng cứ tự đo:**
  - Trong `GIA` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L43-L54)): ở chế độ `kieu == "cong"`, bước 1 (`models`) ghi PID dòng 1, ngủ `0.65s` rồi thoát 0; bước 2 (`/usage`, `buoc == "json"`) ghi PID dòng 2 rồi dừng chờ tệp tín hiệu `LOG.thoat` (tối đa 20s), sau khi nhận `thoat` mới ngủ `0.65s`.
  - Trong `rlagy_treo` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L454-L485)): `cho_san_sang` luôn đợi đủ `len(goi)` dòng PID (`2` dòng cho `cong`, tách hẳn độ trễ khởi động Python trên Windows bằng trần 10s và đánh dấu lỗi hạ tầng `b.loi_cli = RuntimeError("khong san sang")` nếu quá hạn hoặc con thoát sớm), chỉ sau khi `/usage` sẵn sàng mới gọi `thoat.touch()` và chờ `min(timeout, 2) - 0.65 = 0.35s` so với `0.65s` còn lại của `/usage`, tiếp đó xác minh `0 < doi[0] <= 1.01`, `route.MODELS_TIMEOUT == 120`, `da_don(1)` và `b.p.poll() is not None`.
- **Phản chứng:** Khởi động chậm của 3 tiến trình Python trên Windows không còn làm `models` bị giết trước khi `/usage` ghi PID, và `/usage` sau `thoat.touch()` luôn vượt hạn còn lại `0.35s` (biên ~300ms), buộc `_chay_agy_doctor` dọn cả cây rồi kiểm PID thực tế. (Ghi chú nhỏ không thành lỗi: `time.sleep(.5)` ở dòng 43 của `GIA` nằm trước khi ghi dòng 2 nên thuộc cửa sổ sẵn sàng 10s, không gây race với pha `0.35s`.)

### F3 — `thieu-doi-chung-va-dot-bien-bat-buoc-spec-n3-n6-n10` (P2) — **ĐÃ VÁ THẬT**
- **Chứng cứ tự đo:** Đủ cả 5 thành phần bị thiếu ở lượt 1:
  1. *Đối chứng cảnh báo và khắc phục mục cũ (N10):* `rlagy_ket` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L412-L438)) đặt `ds[1]` (`claude`) trả `CHUA_XAC_THUC`, `ds[0]` (`codex`) và `ds[-1]` (`agy-han-muc`) trả `SAP_HET_HAN`, khẳng định `"CANH BAO SOM   codex" in sau and "CHUA DUNG DUOC claude" in sau` tại điểm `"cu"` đồng thời `lay(ds[:-2]) == lay(ds)` tại `"ket"`; bổ sung đủ 4 đột biến `if False:` (`"ket"`) và `if True:` (`"cu"`) cho cả `# khac phuc` và `# canh bao` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L546-L547)).
  2. *Canary `ly_do` ở nhánh hợp lệ (N6):* `rlagy_kq` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L383-L391)) kiểm thêm `(dict(dung=True), DUOC)` và `(dict(dung=False), MAT)` có `ly_do=CANARY` ở cả JSON và text, kèm đột biến dòng 517 nối `route.kiem_sub(agy, mt, None)["ly_do"]` vào `mo`, bị giết đúng tại `("rlagy_kq", "ro")`.
  3. *Thứ tự nguồn ID mặc định khi thiếu `TL_MASTER_KEY` (N3/N7):* `rlagy_api` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L328-L333)) với `tl.py` có mặt và `tl_gws.py` hỏng (`mal`) kiểm cả khi `TL_AGENT_CREDS_FILEID=CANARY` lẫn `TL_AGENT_CREDS_FILEID=""` đều trả `CHUA_XAC_THUC` và `not nap.called`; đột biến dòng 515 gọi `runpy.run_path(tl_gws.py)` trước nhánh kiểm `TL_MASTER_KEY` bị giết tại `("rlagy_api", "nhan")`.
  4. *`LoiCauHinh` sai kiểu (N7):* `rlagy_giao_dien` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L398)) thêm `LoiCauHinh=object`, kiểm `issubclass(object, Exception) is False` làm `ORDER`/`API`/`HAN` về `KHONG_DO_DUOC` trong khi `SUB` giữ dự phòng `CO_MAT`.
  5. *Lỗi giao diện riêng lọt vào bộ nạp chung (N7):* đột biến dòng 516 chèn `callable(route.kiem_sub)` vào `_nap_agy_route` bị giết tại `("rlagy_giao_dien", "cu")` vì kéo `agy-thu-tu` từ `DUNG_DUOC` thành `KHONG_DO_DUOC`.
- **Phản chứng:** Mọi tiêu chí và đột biến bắt buộc của §6 cho N3, N4, N6, N7, N10, N11 đều đã có ca đối chứng dương/âm tương ứng và mỏ neo duy nhất trong `launcher.py`.

### F4 — `cach-ly-thu-muc-tam-test-windows` (P2) — **ĐÃ VÁ THẬT**
- **Chứng cứ tự đo:**
  - `chay()` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L551-L555)) bọc toàn bộ ca bằng `patch.object(tempfile, "tempdir", tam)` cùng `patch.dict(os.environ, dict(HOME=tam, USERPROFILE=tam, PATH=tam, TEMP=tam, TMP=tam, TMPDIR=tam, ...), clear=True)`, tự phục hồi `tempfile.tempdir`, `os.environ` và `sys.dont_write_bytecode` kể cả khi ca ném ngoại lệ.
  - `San.__init__` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L98)) đặt `TEMP=thu_muc, TMP=thu_muc, TMPDIR=thu_muc` vào `self.env`, lan truyền tới mọi CLI giả, wrapper `tl.py` và tiến trình worker Python chạy `_AGY_KIEM_SUB` / `agy_route._chay`.
- **Phản chứng:** Cả `tempfile.TemporaryFile()` trong tiến trình cha (`_chay_agy_doctor`, `chay_cli`) lẫn trong tiến trình worker con (`agy_route._chay`) đều cô lập trong `tam` và dọn sạch khi thoát khối `with`.

### F5 — `so-sanh-monotonic-xuyen-tien-trinh-va-redirect-none` (P3) — **ĐÃ VÁ THẬT**
- **Chứng cứ tự đo:**
  - `_AGY_KIEM_SUB` ([launcher.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher.py#L5069-L5075)) và `_agy_han_muc` ([launcher.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher.py#L5086)) đã gỡ bỏ hoàn toàn `sys.argv[3]` và phép so `time.monotonic()` xuyên tiến trình; chỉ tiến trình cha cưỡng chế `het_han` trên cùng một đồng hồ đơn điệu. `rlagy_han` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L368)) cài thêm `b.m.time = types.SimpleNamespace(monotonic=lambda: 0)` (kèm `do()` dùng `b.m.time.monotonic()+han`) làm chốt hồi quy chống tái diễn so đồng hồ chéo tiến trình.
  - `_agy_api` ([launcher.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher.py#L5053)) thay `redirect_stdout(None), redirect_stderr(None)` bằng `with open(os.devnull, "w", encoding="utf-8") as an, contextlib.redirect_stdout(an), contextlib.redirect_stderr(an):`. `rlagy_api` ([launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L336)) bổ sung ca `tl_gws.py` ghi `CANARY` ra `sys.stderr`, xác nhận vừa không ném `AttributeError` vừa không rò `CANARY`.
- **Phản chứng:** Cả hai cơ chế lỗi của F5 đều đã bị loại bỏ triệt để ở mã sản phẩm và có ca kiểm thử khóa hồi quy.

## 4. Soát độc lập toàn bộ diff & tìm lỗi mới

Đã tự dựng tiêu chí độc lập đối chiếu toàn bộ diff trên cả 3 tệp với Đặc tả R2 (`4f34c66ce9546bb25aa6e8a9241501b35480e1a0aff662b0c6df2d3bad0ea7a1`), `agy_route.py`, `scripts/tl_gws.py`, `launcher_test.py` và `ci_dang_ky_test.py`:

1. **Hợp đồng ưu tiên & giao diện (§2.1, N7):** Thứ tự trong `_do_agy_bo_sung` ([launcher.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher.py#L5098-L5115)) tuân thủ đúng 1 → 4: hết hạn chung ⇒ `KHONG_DO_DUOC` → tìm `agy` qua `_cac_duong_dan` (không đọc `TL_AGY_BIN`), vắng ⇒ `THIEU` trước khi nạp `agy_route` → `_nap_agy_route()` chỉ kiểm giao diện chung (`dung_env`, `thu_tu_hieu_luc`, `issubclass(LoiCauHinh, Exception)`) → từng mục tự kiểm phần riêng (`SETTINGS_API` JSON bằng `{"modelProvider": "gemini"}` cho API; `callable(route.kiem_sub)` cho hạn mức).
2. **Đường API trực tiếp/gián tiếp (§2.2, N3/N4):** Dùng `route.dung_env(mt, "api")` nên `TL_GEMINI_API_KEY` khác trắng đi thẳng, bỏ qua hoàn toàn `tl.py` và `tl_gws.py`; không dùng `GEMINI_API_KEY`/`GOOGLE_API_KEY` có sẵn hay tên thường trên POSIX; nhánh gián tiếp kiểm đúng thứ tự `tl.is_file()` + `TL_MASTER_KEY` rồi `TL_AGENT_CREDS_FILEID` trước khi nạp `AGENT_CREDS_FILEID` từ `tl_gws.py` (đã xác minh top-level `scripts/tl_gws.py` chỉ import stdlib, không hiệu ứng phụ, khớp `cmd_agent_creds_exec`), không đọc `.enc`, không cắt trắng ID, truyền đúng `[sys.executable, str(tl), "agent-creds-exec", "--gemini", "--", agy, "--settings", route.SETTINGS_API, "models"]` với env sạch cả 3 khóa khi `--kiem-song`.
3. **Đường hạn mức (§2.3, N6):** Không `--kiem-song` trả `CO_MAT` + hướng dẫn `--kiem-song` mà không chạy CLI; có `--kiem-song` kiểm `TL_AGY_USAGE_TIMEOUT` (`""`/vắng → mặc định A, khác rỗng phải `0 < float < inf`) trước khi gọi `_chay_agy_doctor`, bọc `agy_route.kiem_sub(agy, env, None)` trong tiến trình con `-I` chịu hạn chung `het_han`, giữ nguyên `route.MODELS_TIMEOUT`, xác thực chặt `type(dung) is bool`, `nhom == "Gemini Models"`, `isinstance(so, str)`, `0 <= float(so) <= 1` (loại `nan`/`inf`/`-0.1`/`1.1`/`KHONG_DO_DUOC`/thiếu trường), tôn trọng `dung` trước khi làm tròn chuỗi (`0.2` vs `0.2000001`), không in `ly_do` hay stdout/stderr thô.
4. **Tương thích ngược & mỏ neo `launcher_test.py` (N8, N9, N10):**
   - Không đổi bản ghi `antigravity`, `agy-thu-tu`, `CONG_CU`, `_XAC_THUC_DA_DO`, `DA_CHUNG_MINH_KHA_DUNG`, `_ma_doctor`.
   - Hai mục mới đặt cuối `KHA_NANG`, bị loại khỏi `chua_xac_thuc`, `chua_chung_minh` (kể cả khi hết ngân sách) và hai vòng chân trang `CHUA DUNG DUOC` / `CANH BAO SOM`.
   - Đã soát toàn bộ `DOT_BIEN` của [launcher_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_test.py#L17600-L19700): mỏ neo `'        if time.monotonic() >= het_han:'` (8 dấu cách, `kha_dung_chay_ngoai_tran`) không bị trùng vì code mới dùng `het_han <= time.monotonic()` trong thân 8 dấu cách; các mỏ neo `t145–t148`, `t134`, `t140`, `t117` đều nguyên vẹn.
   - Dòng tổng kết [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/launcher_agy_test.py#L571) khớp `fullmatch` regex `MOI[".claude/dev/launcher_agy_test.py"]` trong [ci_dang_ky_test.py](file:///C:/tl-win/wp1808g1/reviewer2/.claude/dev/ci_dang_ky_test.py#L62) (`13/13 ca QUA · 57/57 dot bien GIET`), đã `reconfigure` UTF-8 cho `PYTHONIOENCODING=ascii`.
5. **Tài liệu [docs/GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer2/docs/GOI_AGENT_DA_NEN.md#L446-L508) (N13):** Thu hẹp chính xác câu "KHÔNG gọi mạng" sang riêng `anthropic-api`; bảng và đoạn mô tả đủ cả 4 mục (`antigravity`, `agy-thu-tu`, `antigravity-api`, `agy-han-muc`), phân biệt mặc định vs `--kiem-song`, nguồn trực tiếp vs gián tiếp, `.enc` không chứng minh cấu hình, rc≠0 vẫn giữ `CO_CREDENTIAL`, sàn `TL_AGY_SUB_SAN`, `KHONG_DO_DUOC` khác hết hạn mức và khác hành vi `agy_route.py exec`.

**Kết quả tìm lỗi mới:** 0 finding mới (P0: 0 · P1: 0 · P2: 0 · P3: 0).

## 5. Bảng lớp finding (ADR-0068 / ADR-0069 Q5)

- **Tổng số lớp từng mở:** 5 · **Tổng số biểu hiện/finding:** 5 · **Số lớp còn mở tại `4465cc682dcffc22e41c639212d6aedeb499f1a4`:** 0 (P0: 0, P1: 0, P2: 0, P3: 0).

| `class_slug` | Finding IDs / biểu hiện | Mức mở cao nhất | Trạng thái lượt 2 | Nguồn lượt / SHA | Cách vá chung đã xác minh | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `windows-dot-bien-don-cay-song-sot-do-job-close` | `F1` (mutant Windows chỉ thay `_giet_windows` bị `KILL_ON_JOB_CLOSE` che) | Đóng (gốc P1) | ĐÃ VÁ THẬT | L1 `60a62aa` → L2 `4465cc6` | Giữ nguyên Job Object + `_giet_windows` + `CloseHandle(ctypes.c_void_p(job))` ở sản phẩm; đột biến Windows tắt cả `job = None` lẫn `_giet_windows = lambda pid, job: p.kill()` | Soát mã & mỏ neo duy nhất; thực thi xác nhận runtime trên Windows `DESKTOP-T9R33P2` ở bước M3/N12 |
| `cli-gia-timeout-race-windows` | `F2` (race ca `cong` khi Python khởi động chậm) | Đóng (gốc P2) | ĐÃ VÁ THẬT | L1 `60a62aa` → L2 `4465cc6` | `GIA` dừng `/usage` ở `LOG.thoat` trước khi ngủ `0.65s`; `cho_san_sang` đợi đủ `len(goi)` dòng PID trong trần khởi động 10s rồi mới chạm `thoat` và áp hạn còn lại `0.35s`, kiểm PID và `da_don(1)` | Soát luồng đồng bộ & biên thời gian; thực thi trên `DESKTOP-T9R33P2` ở bước M3 |
| `thieu-doi-chung-va-dot-bien-bat-buoc-spec-n3-n6-n10` | `F3` (5 thiếu sót đối chứng/đột biến N3, N6, N7, N10) | Đóng (gốc P2) | ĐÃ VÁ THẬT | L1 `60a62aa` → L2 `4465cc6` | Bổ sung đủ đối chứng `claude`/`codex` + 4 đột biến chân trang, canary `ly_do` nhánh hợp lệ + đột biến `"ro"`, kiểm `TL_MASTER_KEY=""` + `TL_AGENT_CREDS_FILEID=""` + đột biến thứ tự, `LoiCauHinh=object`, đột biến `kiem_sub` vào `_nap_agy_route` | Đối chiếu 1-1 với mọi mục §6 và mỏ neo trong `launcher.py`; thực thi full suite ở §12(a) & M3 |
| `cach-ly-thu-muc-tam-test-windows` | `F4` (chưa cô lập `TEMP`/`TMP`/`TMPDIR` & `tempfile.tempdir`) | Đóng (gốc P2) | ĐÃ VÁ THẬT | L1 `60a62aa` → L2 `4465cc6` | `patch.object(tempfile, "tempdir", tam)` + đặt `TEMP`/`TMP`/`TMPDIR` trong `patch.dict(os.environ, ..., clear=True)` của `chay()` và trong `San.env` cho mọi tiến trình con | Soát đường truyền env & cơ chế phục hồi ngữ cảnh `with`; thực thi trên `DESKTOP-T9R33P2` ở bước M3 |
| `so-sanh-monotonic-xuyen-tien-trinh-va-redirect-none` | `F5` (so `monotonic` chéo tiến trình & `redirect_stdout/stderr(None)`) | Đóng (gốc P3) | ĐÃ VÁ THẬT | L1 `60a62aa` → L2 `4465cc6` | Bỏ so `monotonic` trong `_AGY_KIEM_SUB`, khóa hồi quy bằng `monotonic=lambda: 0` trong `rlagy_han`; đổi redirect sang `os.devnull` kèm ca `tl_gws.py` ghi `CANARY` ra stderr | Soát mã & ca hồi quy ở `launcher.py` và `launcher_agy_test.py`; thực thi full suite ở §12(a) & M3 |

## 6. Giới hạn, phân loại Windows (M3) và điều kiện hậu-review

- **Giới hạn phiên review:** Phiên chỉ đọc, không thực thi mã ứng viên, không truy cập mạng/env/secrets/credentials. Kết luận dựa trên kiểm toán tĩnh toàn bộ diff, bối cảnh mã nguồn liên quan và kiểm tra tính duy nhất của mỏ neo/logic đối chứng; chưa đo kết quả chạy thực tế trên máy đích.
- **Phân loại Windows theo ADR-0060 M3:** **`required`** (đặc tả R2 khai tường minh `windows: required`, xét theo đúng thứ tự bước của M3). Theo chỉ thị chủ kho (ADR-0058), máy nghiệm thu Windows đổi từ `ASUS` sang **`DESKTOP-T9R33P2`**, giữ nguyên toàn bộ tiêu chí N12 và cặp M3(a,b,c).
- **Phân biệt điều kiện môi trường / cổng hậu-review với lỗi diff:**
  - `M3` (cặp đo nền `30866b08` vs ứng viên `4465cc68` trên `DESKTOP-T9R33P2` gồm `launcher_test.py`, `launcher_agy_test.py`, `ci_dang_ky_test.py`), `N12` trên `DESKTOP-T9R33P2`, các lệnh kiểm tại chỗ theo §12(a) (`launcher_test.py --dot-bien`, `t117/t134/t140/t145–t148`, `launcher_agy_test.py`, `ci_dang_ky_test.py`, `doc-claims-check`), `M9` (`full_mutant_audit: true`) và CI sau push đều **chưa chạy (`not_run` / `chua_do_duoc`)**.
  - Đây là các điều kiện môi trường và cổng bắt buộc nằm sau bước review mã tĩnh offline, **không phải lỗi của diff**.
- **Trạng thái merge:** `CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu bằng chứng chạy tại chỗ §12(a) trên 4465cc682dcffc22e41c639212d6aedeb499f1a4, M3 và N12 trên DESKTOP-T9R33P2, M9, CI trên PR và phê duyệt M7 neo đúng SHA.`

KET_LUAN: approve
