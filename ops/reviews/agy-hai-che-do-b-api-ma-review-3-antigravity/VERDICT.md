# Báo cáo Review Mã Độc Lập — Antigravity Lượt 3 (`#1808` · `agy-hai-che-do-b-api` R2/g1)

## 1. Thông tin định danh và mỏ neo phiên

- **Packet:** `agy-hai-che-do-b-api` (`#1808`, revision `2`, generation `1`, `review_class: sensitive`, `full_mutant_audit: true`)
- **Mỏ neo Git (tự đo):**
  - `reviewed_sha`: `26bc31f553cfa73d03dfebc8bbb1594c0be82c12`
  - `tree`: `79dbc39978b44d0cdc3ef6ec8b2aa955dbb06c2d`
  - `base_sha`: `30866b0807c382ffc6df4141e51f3938b1680bb0`
  - `previous_round_sha` (lượt 2): `4465cc682dcffc22e41c639212d6aedeb499f1a4` (biên nhận `9d656f7fc137775965f783cd026481e2c6c6b0c1`)
- **Identity reviewer:**
  - `provider`: `google_antigravity`
  - `role`: `reviewer`
  - `model_family`: `gemini` (cấu hình yêu cầu: Gemini Neon High; model ID phục vụ không có phép đo máy độc lập trong phiên → `KHONG_DO_DUOC` theo ADR-0065)
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - `independent_from_executor_session`: `true` (executor: `codex` / họ `openai` / `codex_service` / `machine`)
  - `github_submitter_identity`: `null` (review tĩnh cục bộ trước push)
  - `assurance_target`: `cross_approved`
- **Phân loại Windows (ADR-0060 M3):** `windows: required` (xét đúng thứ tự M3: đặc tả khai `windows: required`, diff chạm đường Win32/Job Object/`_winapi` trong [launcher.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py) và [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py); không miễn cổng nào; thực thi cặp M3 trên máy `DESKTOP-T9R33P2` theo chỉ thị chủ kho & ADR-0058 là cổng riêng chưa hoàn tất).

---

## 2. Bằng chứng tự đo và giới hạn

### 2.1. Các phép đo đã chạy (`passed`)

| Lệnh | Mã thoát (`rc`) | Bằng chứng dương |
|---|---|---|
| `git rev-parse HEAD` | `0` | `26bc31f553cfa73d03dfebc8bbb1594c0be82c12` (khớp exact SHA giao) |
| `git rev-parse "HEAD^{tree}"` | `0` | `79dbc39978b44d0cdc3ef6ec8b2aa955dbb06c2d` (khớp exact tree giao) |
| `git diff --numstat 30866b0807c382ffc6df4141e51f3938b1680bb0 26bc31f553cfa73d03dfebc8bbb1594c0be82c12` | `0` | 3 tệp nằm trọn trong `write_set`: `.claude/dev/launcher.py` (`+122/-2`), `.claude/dev/launcher_agy_test.py` (`+306/-13`), `docs/GOI_AGENT_DA_NEN.md` (`+22/-2`); tổng `+450/-17` |
| `git diff --check 30866b0807c382ffc6df4141e51f3938b1680bb0 26bc31f553cfa73d03dfebc8bbb1594c0be82c12` | `0` | Đầu ra rỗng (0 lỗi whitespace/conflict marker) |
| `git diff 30866b0807c382ffc6df4141e51f3938b1680bb0 26bc31f553cfa73d03dfebc8bbb1594c0be82c12` | `0` | Đã đọc toàn bộ diff 3 tệp và đối chiếu từng dòng với [launcher.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py), [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py), [agy_route.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/agy_route.py), [ci_dang_ky_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/ci_dang_ky_test.py), [tl_gws.py](file:///C:/tl-win/wp1808g1/reviewer3/scripts/tl_gws.py) và [GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer3/docs/GOI_AGENT_DA_NEN.md) |
| `git diff 4465cc682dcffc22e41c639212d6aedeb499f1a4 26bc31f553cfa73d03dfebc8bbb1594c0be82c12` | `0` | Delta lượt 2 → 3 chỉ sửa `.claude/dev/launcher_agy_test.py` (không sửa `launcher.py` hay `docs/GOI_AGENT_DA_NEN.md`) |

*(Ghi chú kỹ thuật: PowerShell trên máy báo `Access to the path '...Microsoft.PowerShell_profile.ps1' is denied` do profile nằm ngoài sandbox; các lệnh `git` đều thực thi độc lập và trả `rc=0` với đầu ra đầy đủ.)*

### 2.2. Tách trạng thái phép kiểm

- **`passed`:** 6/6 lệnh git kiểm tra toàn vẹn/diff + kiểm tĩnh toàn bộ 3 tệp thay đổi và các tệp phụ thuộc.
- **`failed`:** `0`.
- **`skipped`:** `0`.
- **`not_run` (theo ràng buộc review tĩnh chỉ đọc, không thực thi mã ứng viên, không gọi mạng, không đọc env/secrets):**
  - `python .claude/dev/launcher_agy_test.py` (N9/N11 — kiểm thực thi 13/13 ca và 57/57 đột biến)
  - `python .claude/dev/launcher_test.py` (N8 — `t117`, `t134`, `t140`, `t145`–`t148`, toàn bộ & `--dot-bien`)
  - `python .claude/dev/ci_dang_ky_test.py` (N9)
  - `python scripts/tl.py doc-claims-check --path docs/GOI_AGENT_DA_NEN.md --strict --json` (N13)
  - `python scripts/tl.py --selftest` (§12(a))
  - Cặp M3(a,b,c) Windows trên `DESKTOP-T9R33P2`, phép đo N12 cấu hình TL, CI GitHub Actions và duyệt chủ kho (M7).

### 2.3. Giới hạn

Review này là **review mã tĩnh độc lập trước push**, không thực thi mã ứng viên. Các cổng thực thi động trên đúng SHA `26bc31f553cfa73d03dfebc8bbb1594c0be82c12` (bất biến §12(a), cặp M3 đủ hai SHA trên `DESKTOP-T9R33P2`, N12 cấu hình TL, CI và M7 duyệt chủ kho) vẫn là các cổng riêng chưa hoàn tất; không coi trạng thái `not_run` do ràng buộc môi trường review là lỗi của diff.

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (ADR-0068 / ADR-0069 Q5)

- **Tập finding mở từ lượt 2 (`4465cc682dcffc22e41c639212d6aedeb499f1a4`, biên nhận `9d656f7fc137775965f783cd026481e2c6c6b0c1`):** rỗng (`U = ∅`; F1–F5 của lượt 1 đã đóng ở lượt 2). Tỷ lệ hội tụ `|F|/|U|` = `N/A`.
- **Kiểm hồi quy 5 lớp của lượt 1 trên `26bc31f553cfa73d03dfebc8bbb1594c0be82c12`:**

| `class_slug` | Trạng thái đối chiếu | Bằng chứng tự đo trên `26bc31f5` |
|---|---|---|
| `windows-dot-bien-don-cay-song-sot-do-job-close` | **ĐÃ VÁ THẬT** (không hồi quy; củng cố thêm trên Windows) | [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L533-L534) giữ mutant Windows `job = None` + `_giet_windows = lambda pid, job: p.kill()`, vô hiệu hóa cả `KILL_ON_JOB_CLOSE` lẫn `TerminateJobObject`. Kết hợp với `con_song(pid)` mới tại [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L433-L446), cháu còn sống trả `True` (`WAIT_TIMEOUT`) khiến `da_don(1)` đỏ đúng tín hiệu `"don"`. |
| `cli-gia-timeout-race-windows` | **ĐÃ VÁ THẬT** (không hồi quy) | [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L455-L466) giữ tách tín hiệu sẵn sàng `log.read_bytes().count(b"\n") < len(goi)` với trần 10s thực (`b.loi_cli = RuntimeError(...)`, không tính giết mutant) và `da_don(1)` / `da_don(3)` đợi PID kết thúc; `San.chay_cli` tại [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L149-L176) giữ nguyên. |
| `thieu-doi-chung-va-dot-bien-bat-buoc-spec-n3-n6-n10` | **ĐÃ VÁ THẬT** (không hồi quy) | Đủ đối chứng N3/N4 (`rlagy_api`, `rlagy_song`), N6 (`rlagy_han`, `rlagy_kq`), N7 (`rlagy_giao_dien`), N10 (`rlagy_ket` tách chân trang sau `"KET LUAN  :"` so toàn bộ phần sau với đối chứng `ds[:-2]`), N11 (`rlagy_treo`). Đủ 39 đột biến mới + 18 đột biến cũ = 57 đột biến khớp `TinHieuChotCa`. |
| `cach-ly-thu-muc-tam-test-windows` | **ĐÃ VÁ THẬT** (không hồi quy) | `chay()` tại [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L550-L554) giữ nguyên `patch.object(sys, "dont_write_bytecode", True)`, `patch.object(tempfile, "tempdir", tam)` và `patch.dict(os.environ, ..., clear=True)` cô lập `HOME`/`USERPROFILE`/`PATH`/`TEMP`/`TMP`/`TMPDIR` (chỉ giữ `SystemRoot`/`WINDIR`). |
| `so-sanh-monotonic-xuyen-tien-trinh-va-redirect-none` | **ĐÃ VÁ THẬT** (không hồi quy) | `_chay_agy_doctor` tại [launcher.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py#L5012-L5039) chỉ so `time.monotonic()` trong cùng tiến trình cha; `_agy_api` tại [launcher.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py#L5053-L5054) giữ `open(os.devnull, "w", encoding="utf-8")` cho `redirect_stdout`/`redirect_stderr`. |

---

## 4. Thẩm định toàn bộ diff và delta sau M3 Windows thực lượt 2

### 4.1. Delta lượt 2 → lượt 3 trong [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py)

1. **Phân biệt PID sống/chết và lỗi truy vấn trên Windows (`rlagy_treo::con_song`, dòng 433–446):**
   - Nguyên nhân đỏ M3 Windows thực sau lượt 2 đã khớp cơ chế: `rlagy_treo` giữ đối tượng `b.p` (`subprocess.Popen` giữ `HANDLE` tiến trình con chưa đóng), nên `b.m._con_song(pid)` gọi `GetProcessTimes` vẫn đọc được thời gian tạo của tiến trình đã thoát còn giữ handle và trả `True`.
   - Cách vá dùng `_winapi.OpenProcess(0x100000, False, pid)` (`SYNCHRONIZE`) + `_winapi.WaitForSingleObject(h, 0) != 0`, đóng handle trong `finally`:
     - Tiến trình đã thoát nhưng còn handle mở (như `b.p`): đối tượng tiến trình đã signaled → `WaitForSingleObject(h, 0)` trả `0` (`WAIT_OBJECT_0`) → `False` (không nhầm với mã thoát `259`/`STILL_ACTIVE` như `GetExitCodeProcess`).
     - Tiến trình đã thoát và mất hẳn PID: `OpenProcess` ném `OSError` với `winerror == 87` (`ERROR_INVALID_PARAMETER`) → `False`.
     - Tiến trình con/cháu còn sống (gồm ca mutant Windows bỏ Job Object và chỉ `p.kill()`): `WaitForSingleObject(h, 0)` trả `258` (`WAIT_TIMEOUT`) → `True` → `da_don(1)` trả `False` → giết mutant đúng tín hiệu `("rlagy_treo", "don")`, sau đó `finally:` chạm `thoat` để cháu thoát gọn trước `da_don(3)`.
     - Lỗi truy vấn khác (vd `winerror == 5` `ERROR_ACCESS_DENIED`, hoặc `WAIT_FAILED`): không nuốt về `False`, ném lại `OSError` (fail-closed, không phải `TinHieuChotCa` nên không tính giết mutant giả).
   - Trên POSIX giữ nguyên `b.m._con_song(pid)`.

2. **Bắt sớm lệnh CLI trái phép và đồng nhất tín hiệu mutant `inf` trên Linux/Windows (`do()`, `rlagy_han()`, `DOT_BIEN`):**
   - Trong `rlagy_han`, khi mutant bỏ `< float("inf")` cho `TL_AGY_USAGE_TIMEOUT="inf"`, tiến trình con `_AGY_KIEM_SUB` được gọi thật: trên Linux `Popen.wait(timeout=inf)` cho phép lệnh hoàn tất (`DUOC`, trước đây chết ở `"nhan"`), còn trên Windows `int(inf * 1000)` ném `OverflowError` làm con thoát `rc=1` (`KHONG`, trùng nhãn mong đợi nên lọt qua `"nhan"` và chết ở `"cli"`).
   - [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L293) thêm chốt sớm `b.chot(api or not song or goi or not b.lenh, "cli")` trước kiểm `"nhan"`, đồng thời cập nhật tín hiệu đích của mutant bỏ `< float("inf")` tại [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L535) thành `"cli"`.
   - Kiểm tra không nới chốt:
     - Mọi chốt cũ (`ro`, `nhan`, `chu in mo`, `cu == b.env`, `ds == goi`, `len(b.lenh)`, `stdin == DEVNULL`, `not shell`, `cmd`) vẫn giữ nguyên đầy đủ phía sau dòng 293.
     - Điều kiện `api or not song or goi` chỉ kích hoạt kiểm sớm `not b.lenh` ở đúng nhánh `agy-han-muc` có `--kiem-song` mà `goi` rỗng (tức các giá trị `TL_AGY_USAGE_TIMEOUT` không hợp lệ); không làm ảnh hưởng `rlagy_song` (`kieu="oserror"`, `api=True`), `rlagy_api` (`api=True`), hay nhánh `tran=""` của mutant `tran is not None` (`goi=HAI` truthy nên vẫn chết đúng ở `"nhan"`).
     - Gộp vòng lặp `TL_AGY_USAGE_TIMEOUT` trong `rlagy_han` dưới `b.m.time = types.SimpleNamespace(monotonic=lambda: 0)` tại [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L353-L358) giúp kiểm thêm chế độ không `--kiem-song` cho `""`/`"30"` và giữ ổn định hạn 15s khi chạy trên Windows.

### 4.2. Kiểm tra toàn bộ mã sản phẩm và tài liệu (từ `base_sha` đến `26bc31f5`)

- **[launcher.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py#L5009-L5115), [KHA_NANG](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py#L6092-L6095), [lenh_doctor](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py#L6368-L6388), [chân trang text](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher.py#L6555-L6572):**
  - Đúng thứ tự ưu tiên §2.1: hết `het_han` → `KHONG_DO_DUOC`; dò binary bằng `_cac_duong_dan` (không dùng `TL_AGY_BIN`) → thiếu binary trả `THIEU` trước nạp `agy_route`; nạp `agy_route` qua `_nap_agy_route` giữ nguyên bộ nạp chung của `#1807`; kiểm giao diện riêng `SETTINGS_API` / `kiem_sub` độc lập.
  - Đúng §2.2 (`antigravity-api`): dùng `route.dung_env(mt, "api")`, ưu tiên `TL_GEMINI_API_KEY` khác trắng và bỏ qua hoàn toàn `tl.py`/`tl_gws.py`; nhánh gián tiếp kiểm lần lượt `tl.is_file()` và `mt.get("TL_MASTER_KEY")`, sau đó override `TL_AGENT_CREDS_FILEID` rồi mới đọc `AGENT_CREDS_FILEID` từ `tl_gws.py` cạnh `tl.py` với stdout/stderr chuyển hướng `os.devnull`; không đụng `.enc`; khi `--kiem-song` gọi đúng `[agy, "--settings", route.SETTINGS_API, "models"]` (nhánh gián tiếp thêm tiền tố `[sys.executable, str(tl), "agent-creds-exec", "--gemini", "--"]`), không shell, `stdin=DEVNULL`, `stderr=DEVNULL`, chỉ `rc == 0` và stdout khác trắng mới là `DUNG_DUOC`, không lộ bí mật/stdout/stderr/lỗi thô.
  - Đúng §2.3 (`agy-han-muc`): không cờ trả `CO_MAT`; có cờ kiểm `TL_AGY_USAGE_TIMEOUT` (`0 < float(tran) < inf`, thiếu hoặc rỗng dùng mặc định A) trước khi gọi tiến trình con `python -I -c _AGY_KIEM_SUB`; truyền env `route.dung_env(mt, "sub")`; không đổi biến toàn cục của A; tôn trọng hạn `het_han` chung cho cả chuỗi và dọn cây qua Job Object/`_giet_windows` (Windows) hoặc `killpg(SIGKILL)` (POSIX) kèm `TemporaryFile` cho stdout; kiểm chặt kiểu `bool`, nhóm `"Gemini Models"`, `isinstance(so, str)`, `0 <= float(so) <= 1`; giữ quyết định `dung` của A trước khi làm tròn chuỗi.
  - Đúng §2.1 về cách ly kết luận: đặt hai mục cuối `KHA_NANG`, loại `_AGY_BO_SUNG` khỏi `chua_chung_minh`, `chua_xac_thuc`, `ok`/`ok_kha_dung`/`ma_thoat` (cả có và không `--doi-kha-dung`) và khỏi cả hai vòng `CHUA DUNG DUOC`/`CANH BAO SOM` sau `KET LUAN  :`.
  - Không sửa mã ngoài `write_set` (§4).
- **[GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer3/docs/GOI_AGENT_DA_NEN.md#L446-L506):**
  - Đã thu hẹp câu không gọi mạng cạnh mục `agy` vào đúng `anthropic-api` (dòng 446).
  - Bảng 4 mục (`antigravity`, `agy-thu-tu`, `antigravity-api`, `agy-han-muc`) và đoạn giải thích bên dưới phản ánh chính xác hành vi mặc định vs `--kiem-song`, nguồn trực tiếp/gián tiếp, vai trò tệp `.enc`, `CO_CREDENTIAL` khi `rc != 0`, sàn `TL_AGY_SUB_SAN`, `KHONG_DO_DUOC` khác hết hạn mức và khác hành vi `agy_route.py exec`, cùng phạm vi chỉ bổ sung thông tin (N13).
- **Đầu ra báo cáo N9:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/launcher_agy_test.py#L571-L572) in đúng một dòng khớp regex `MOI` trong [ci_dang_ky_test.py](file:///C:/tl-win/wp1808g1/reviewer3/.claude/dev/ci_dang_ky_test.py#L55) (`13/13 ca QUA · 57/57 dot bien GIET`), đã cấu hình UTF-8 cho `stdout`/`stderr`.

---

## 5. Danh sách Finding (P0–P3)

- **P0:** 0
- **P1:** 0
- **P2:** 0
- **P3:** 0

Không phát hiện finding mới trên `26bc31f553cfa73d03dfebc8bbb1594c0be82c12`.

---

## 6. Bảng lớp `class_slug` ổn định (ADR-0068 / ADR-0069 Q5)

| `class_slug` | Nguồn | Mức | Trạng thái tại lượt 3 (`26bc31f5`) | Ghi chú |
|---|---|---|---|---|
| `windows-dot-bien-don-cay-song-sot-do-job-close` | Lượt 1 | P1 | ĐÃ VÁ THẬT (đóng, không hồi quy) | Đã bổ sung `con_song` qua `SYNCHRONIZE` + `WaitForSingleObject` xử lý zombie handle trên Windows |
| `cli-gia-timeout-race-windows` | Lượt 1 | P2 | ĐÃ VÁ THẬT (đóng, không hồi quy) | Giữ nguyên ranh giới sẵn sàng và `loi_cli` |
| `thieu-doi-chung-va-dot-bien-bat-buoc-spec-n3-n6-n10` | Lượt 1 | P2 | ĐÃ VÁ THẬT (đóng, không hồi quy) | Đã đồng nhất tín hiệu `"cli"` cho mutant bỏ `< float("inf")` trên cả Linux và Windows |
| `cach-ly-thu-muc-tam-test-windows` | Lượt 1 | P2 | ĐÃ VÁ THẬT (đóng, không hồi quy) | Giữ nguyên cô lập `tempfile.tempdir` và env trong `chay()` |
| `so-sanh-monotonic-xuyen-tien-trinh-va-redirect-none` | Lượt 1 | P2 | ĐÃ VÁ THẬT (đóng, không hồi quy) | Giữ nguyên so monotonic trong tiến trình cha và `os.devnull` |
| *(Không có lớp mới)* | Lượt 3 | — | 0 lớp mở | Chờ chạy riêng cặp M3(a,b,c) Windows trên `DESKTOP-T9R33P2`, N12, §12(a), CI và M7 |

KET_LUAN: approve
