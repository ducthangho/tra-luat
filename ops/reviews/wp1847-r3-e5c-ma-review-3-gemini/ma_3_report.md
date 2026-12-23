# Báo cáo Review Mã Độc Lập Chỉ-Đọc — `wp1847` (Packet `L` · `E5-C` · Lượt 3 `ma-3`)

## 1. Danh tính phiên review, phạm vi & kết luận

- **Packet / Issue / PR / Revision:** `wp1847` · Issue `#1847` · PR `#1855` · `revision: 3` · `review_class: sensitive` · `windows: required` (chốt theo đúng thứ tự `ADR-0060` M3 bước 2: `ops/mission_start/gate.py` có nhánh riêng `os.name == "nt"` / `msvcrt.locking`, `ops/mission_start/shadow_gate_l2.py` có nhánh riêng `os.name == "nt"` và giết tiến trình con bằng `child.kill()` / `TerminateProcess`, đồng thời đặc tả `wp1847-r3.md` khai `windows: required`).
- **Đối tượng đóng băng đã xác minh (EXACT):**
  - Nhánh: `human/wp1847-r3-e5c-packet-l`
  - `HEAD` (`H_L3`): `be9d5b41fb12567b4529ef03a123f84e81c8b76b` (`ops(mission-start): fix ma-2 f01 PR-alias/header/env & Windows M3 LC-1/L2 (H_L3)`, nối tiếp `H_L2` `da470cf9060bee0296f121df3d5fe2845f20f828` và `H_L1` `81fdc4e487bc628a78fdee0edb3d97f5f61f8db0`)
  - `HEAD^{tree}` (`T_L3`): `a4dd2a2c43a848742553ee1c989392e4bcc06e33`
  - `HEAD:ops/mission_start` (`T_MS`): `6ab853a4e30993af608480b8f7809ae4613b2dc8`
  - `base_sha`: `79714f4311b04cc885468dead4b4c70dec325dde` (đã xác minh `merge-base --is-ancestor` cho cả `base_sha` và `H_L2`)
- **Gói bằng chứng chỉ-đọc đối chiếu (`/tmp/tl-review-bundle-code-wp1847-m3`):**
  - `wp1847-r3.md`: `sha256: 990a2ce8a020e33a6f54e38db8c1e37c6116428bcc86fc0d6e081d000578c13a` (khớp tuyệt đối)
  - `genesis_1814_raw.json`: `sha256: 2b72e797290e14e4873d57b3d2ab18d55a3a5e4eeed548e8b79c2012edadd64f` (khớp tuyệt đối từng byte với `ISSUE_1814`, `DECISION_1814`, `COMMAND_1814`)
  - `ma_2_ket_qua.json`: `sha256: d2c72143a4f0c7604b74656904eda097bbbd6b91464f939cb933ec5cf55f9c7a` (`doi_tuong: da470cf9060bee0296f121df3d5fe2845f20f828`, `luc: 2026-12-23T17:10:00Z`)
  - `diff_hl2_to_hl3.patch` (`sha256: c57061e7149c04e909bb5925ca2ecd143250003063a904cd8415af03f9fc0c0e`) và `diff_base_to_hl3.patch` (`sha256: d9fe3591faca802ab277e7f4baa650f2b31a23d4bbc2e14b72cc9ced40b1db86`): khớp nguyên văn `git diff` (`0` byte lệch).
- **Danh tính Reviewer thực tế:**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini` (Gemini 4 Neon (XHigh); đối xứng họ model với công cụ soạn thảo cục bộ `claude` theo `ADR-0050`)
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - `run_id`: `83bc944b` (`83bc944b1e8a4fc78eecb52b95d4666d`)
  - `luc`: `2026-12-23T17:46:00Z` (sau mốc `2026-12-23T17:10:00Z` của `ma-2`)
- **Kết luận lượt `ma-3`:** **`approve`** — **`0` P0, `0` P1, `0` P2, `0` P3 còn mở**.
  - Finding cuối cùng từ `ma-2` (`wp1847-r3-m1-f01`, lớp `khoa-cung-live-va-xac-minh-e4-ho`) đã được **`ĐÃ VÁ THẬT`** và đóng dứt điểm (đóng trọn `4/4` lớp lịch sử kể từ `ma-1`).
  - Các chỉnh sửa Windows `M3` trong `diff_hl2_to_hl3.patch` (`gate.py`, `shadow_gate_l2.py`, `test_reconciler.py`) sạch, tối thiểu (`+24 / -20` trên `4` tệp, tổng diff `2.199 <= 2.200` dòng trên đúng `6` tệp write set), không làm lỏng khóa OS hay làm yếu bất kỳ khẳng định/đột biến nào, và `0` phát hiện hồi quy trên toàn bộ `70 + 5 = 75` đột biến + `58/58` phép kiểm phản chứng độc lập `audit_m3.py`.

---

## 2. Bảng phép đo độc lập (Linux `6.18.65` x86_64 · Python `3.12.16`)

Mọi lệnh Python chạy với `PYTHONDONTWRITEBYTECODE=1 python3 -B`, toàn bộ script kiểm chứng và đầu ra ghi ngoài kho tại `/tmp/tl-review-bundle-code-wp1847-m3/`. Trạng thái `passed` / `failed` / `skipped` / `not_run` được tách rõ.

| Hạng mục | Lệnh đã chạy | Mã thoát (`rc`) | Trạng thái | Bằng chứng dương / Kết quả thực đo |
|---|---|---:|---|---|
| Toàn vẹn Git `H_L3` & khớp patch | `git rev-parse HEAD HEAD^{tree} HEAD:ops/mission_start`, `merge-base --is-ancestor`, `diff -u` so `diff_base_to_hl3.patch` & `diff_hl2_to_hl3.patch` | `0` | `passed` | `HEAD=be9d5b41fb12567b4529ef03a123f84e81c8b76b`, `tree=a4dd2a2c43a848742553ee1c989392e4bcc06e33`, `HEAD:ops/mission_start=6ab853a4e30993af608480b8f7809ae4613b2dc8`; `base_sha` và `H_L2` là tổ tiên trực tiếp; cả 2 tệp patch khớp tuyệt đối `git diff` |
| Write set `6` tệp, trần `<= 2.200`, `diff --check` | `git diff --numstat 79714f43...HEAD` & `git diff --check 79714f43...HEAD` | `0` / `0` | `passed` | Đúng **6 tệp exact** dưới `ops/mission_start/`: `cli.py` (`214`), `gate.py` (`252`), `reconciler.py` (`372`), `schema.py` (`345`), `shadow_gate_l2.py` (`505`), `test_reconciler.py` (`511`) ⇒ tổng **`2.199 <= 2.200`** dòng thêm (đạt `nang_tran` `E5-C`), `0` lỗi whitespace |
| CRLF, Stdlib AST & cô lập `mission_shadow` | Quét bytes + `ast.parse` cả 6 tệp; `rg -n "mission_shadow" ops/mission_start/{schema,gate,reconciler,cli,shadow_gate_l2}.py` | `0` / `1` | `passed` | **`0` CRLF / `0` CR** trên 6/6 tệp; **`0` import ngoài Python stdlib** (`non_stdlib=[]` cả 6 tệp); `rg` trả `rc=1` (**`0` dòng** chiếu tới `mission_shadow` trên 5 tệp lõi) |
| `L-A` Unit + `70` đột biến (`LA1..LISO`) | `PYTHONDONTWRITEBYTECODE=1 python3 -B ops/mission_start/test_reconciler.py -v` (stdout→`unit_stdout.log`, stderr→`unit_stderr.log`) | `0` | `passed` | `Ran 28 tests in 6.691s`, `OK`, `0` failed, `0` skipped; **`70/70` `MUTANT ... result=KILLED`** đúng khuôn và đúng thứ tự `wp1847-r3.md`; `4/4` đối chứng âm `verify_mutant_audit` (`drop`, `dup`, `swap_body`, `extra_id`) trả `False` |
| `L-B` Shadow Gate `L2` (lần 1 chính + lặp 3/3) | `PYTHONDONTWRITEBYTECODE=1 python3 -B ops/mission_start/shadow_gate_l2.py --run-mutants --out /tmp/tl-review-bundle-code-wp1847-m3/l2_m3_run.json` (và lặp lần 2, 3) | `0` (3/3) | `passed` | Cả **3/3 lần `passed=True` (`0` flake)**: **`6/6` kịch bản (`L2-1..L2-6`) `passed`**, `8/8` tiến trình bị kill tại đủ biên `L2-2` đều có `pid` & `returncode=-9`, **`5/5` đột biến `L2M-1..L2M-5` `KILLED`** (`gate.py` cho `L2M-1..2`, `reconciler.py` cho `L2M-3..5`). SHA-256 receipt: lần 1 (`l2_m3_run.json`) `81ced42dfa7bced04affa289b1df65b611e2cd7387e4096430bca0b020635041`, lần 2 `9794c80f05f976fe130ed3f799ee876a47686a75b79137282a1d57995d11c177`, lần 3 `d674bb9a12949a7498536dbd3d021e419b01b794552ce8fc7d518d265b5a68a4` |
| `L-C` Hồi quy `ops/mission_shadow` | `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest ops/mission_shadow/test_start.py -v` (stdout→`shadow_stdout.log`, stderr→`shadow_stderr.log`) | `0` | `passed` | `Ran 8 tests in 2.311s`, `OK`, `0` failed, `0` skipped; **`60/60` `MUTANT ... result=KILLED`** |
| Kiểm định phản chứng & biên độc lập `ma-3` | `PYTHONDONTWRITEBYTECODE=1 python3 -B /tmp/tl-review-bundle-code-wp1847-m3/audit_m3.py` | `0` | `passed` | **`58/58 PASS` (`0` failed, `0` skipped)**: phủ trọn `EDGE-1` (`8` biến thể PR alias/`html_url`), `EDGE-7` (`14` biến thể framing/header cắt cụt/rc mismatch/JSON escape), `CI`/`GITHUB_ACTIONS`/`GH_REPO`/`GH_HOST` không phân biệt hoa/thường (`19` ca) + `LLIVE-4`, `gate.py:release` + `LC-1..5` (`8` ca), `wait_ready` + `max_workers` (`5` ca), Genesis `#1814` nguyên byte, bảng `75/75` đột biến khớp `wp1847-r3.md`, và `PYTHONIOENCODING=cp1252` |
| Kiểm biên nhận `verdict_lop.v1` | `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/dev/packet_loop.py kiem-verdict /tmp/tl-runs-code-wp1847-m3/83bc944b/ket-qua.json --truoc /tmp/tl-review-bundle-code-wp1847-m3/ma_2_ket_qua.json` | `0` | `passed` | Xác nhận sau bước ghi tệp verdict (`kiem-verdict HỢP LỆ: wp1847 ma-3 ket_luan=approve`) |
| Vệ sinh workspace chỉ-đọc | `git -C /tmp/tl-review-code-wp1847-m3 status --porcelain --ignored` | `0` | `passed` | **`0` dòng** (`0` tệp sửa/thêm/bỏ qua, `0` `__pycache__`, `HEAD` & `tree` nguyên vẹn) |
| `scripts/tl.py --selftest` | *(không chạy theo ràng buộc vệ sinh workspace chỉ-đọc §3.3)* | — | `not_run` | Cấm chạy trong `/tmp/tl-review-code-wp1847-m3` để giữ `snapshot_ket_qua: sach`; CI `gate (ubuntu-latest)` chạy độc lập trên GitHub Actions |
| Thực thi Windows thật (`M3`/`K6`) & CI PR / `M9` | *(môi trường Linux ngoại tuyến, không mạng LIVE)* | — | `not_run` | Ghi nhận rõ tại mục 6 (Phần chưa đo được) |

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`ma-2` `da470cf` → `ma-3` `be9d5b4`)

Ở lượt `ma-2`, chỉ còn duy nhất **1 finding mở** là `wp1847-r3-m1-f01` (`P2`, lớp `khoa-cung-live-va-xac-minh-e4-ho`); 3 lớp còn lại (`wp1847-r3-m1-f02`, `f03`, `f04`) đã `ĐÃ VÁ THẬT` và đóng tại `da470cf` (và `reconciler.py`, `schema.py` có `0` dòng thay đổi trong `diff_hl2_to_hl3.patch`).

| `finding_id_truoc` | `class_slug` | Mức `ma-2` → `ma-3` | Nhãn đối chiếu | Bằng chứng tự đo trên `be9d5b41fb12567b4529ef03a123f84e81c8b76b` |
|---|---|---|---|---|
| `wp1847-r3-m1-f01` | `khoa-cung-live-va-xac-minh-e4-ho` | `P2` → *đóng* | **`ĐÃ VÁ THẬT`** | Toàn bộ 3 điểm còn lại của lớp đã được khóa kín tại `ops/mission_start/cli.py` và chứng minh dương tính bằng `audit_m3.py` (`58/58 PASS`) + `test_reconciler.py` (`28/28 OK`, `70/70 KILLED`):<br>1. **`EDGE-1` (`cli.py:39, 134`):** `Transport._comment` đã loại trường `issue_url`, và `verify_e4` kiểm chặt duy nhất `if decision["html_url"] != url: raise ConfigError(...)` (không còn nhánh fallback `issue_url` ghi đè `html_url`). Phản chứng dương tính trên `audit_m3.py` (`EDGE-1a..1e`): comment PR có `html_url = .../pull/77#issuecomment-777777` và `issue_url = https://api.github.com/repos/ducthangho/tra-luat/issues/77` (cả khi có lẫn khi không có dòng `bac: .../pull/77#issuecomment-777777`) đều bị `verify_e4` bác bằng `ConfigError`, và chạy end-to-end `cli.main(--mode live ...)` trả đúng **`rc=2`, `0` ghi kênh (`writes=[]`), không tạo `gate_dir`**; các trường hợp `html_url` là `None`, `int`, khác Issue (`#1847`), hoặc khác repo đều bị bác `ConfigError`. Ca `e4="pr_alias"` cũng đã được khóa trong `test_reconciler.py:374-376, 408`.<br>2. **`EDGE-7` (`cli.py:91-92`):** `GitHubApiTransport._send` giữ biến `sep` từ `partition(b"\n\n")` và ném `S.TransportError("phản hồi HTTP thiếu dấu kết thúc header")` ngay khi `not sep`. Phản chứng dương tính trên `audit_m3.py` (`EDGE-7_*`, 14 ca): header cắt cụt CRLF/LF/một dòng với `rc=0` và `rc=1`, header thứ 2 cắt cụt sau `HTTP/1.1 100 Continue` hoặc `302 Found`, `HTTP 200`/`201` kèm `rc=1`, trạng thái không phải số, stdout rỗng/JSON trần, và phản hồi vượt `MAX_BYTES` đều bị bác `TransportError`; phản hồi đa header hợp lệ chứa `\\r\\n` thoát trong JSON và chuỗi `"HTTP/1.1 500"` vẫn giải mã nguyên vẹn `(200, ...)`. Ca `(b"HTTP/2.0 200 OK\r\nA: b\r\n", 0)` đã được khóa trong `test_reconciler.py:395`.<br>3. **Chuẩn hóa biến môi trường không phân biệt hoa/thường (`cli.py:80, 82-83`) & mỏ neo `LLIVE-4`:** `GitHubApiTransport.__init__` chuẩn hóa `key.upper()` cho cả `("CI", "GITHUB_ACTIONS")` (18/18 tổ hợp hoa/thường tên biến × giá trị `"true"`/`"TRUE"`/`"True"` đều bị chặn `ConfigError` khi `allow_ci=False`) lẫn lọc bỏ toàn bộ biến thể `GH_REPO`/`gh_repo`/`Gh_Repo` và `GH_HOST`/`gh_host`/`Gh_Host` trước khi đặt `self.environ["GH_HOST"] = "github.com"`. Đột biến `LLIVE-4` trong `test_reconciler.py:478` giữ nguyên mỏ neo duy nhất và bị giết đúng nhãn `live_pin_repo_host` (`MUTANT_LLIVE-4_killed_exact_label`: `KILLED`). |

---

## 4. Rà soát hồi quy các sửa lỗi Windows `M3` trong `diff_hl2_to_hl3.patch`

Diff `da470cf..be9d5b4` chỉ chạm `4` tệp (`cli.py`, `gate.py`, `shadow_gate_l2.py`, `test_reconciler.py`, `+24 / -20` dòng; `schema.py` và `reconciler.py` không đổi). Đánh giá chi tiết từng thay đổi Windows `M3`:

1. **`ops/mission_start/gate.py:55-57` (`except OSError: pass` trong `ProtectedWriteGate.release()`):**
   - **Cơ chế:** Trên Windows, `msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)` ném `PermissionError`/`OSError` nếu vùng byte chưa từng được khóa — tình huống xảy ra trực tiếp trong đột biến `LC-1` (khi `_lock_fd(fd)` bị đột biến thành `pass`), khiến `OSError` từ `release()` đè mất `TargetFailure("c_os_lock")` trong `finally`.
   - **Kiểm chứng không hồi quy (`audit_m3.py` `GATE_*` & `MUTANT_LC-1..5`):**
     - `_lock()` và `_lock_fd()` giữ nguyên 100%, tranh khóa thật vẫn ném `BusyError` (`GATE_real_lock_still_busy: PASS`) và đóng ngay `fd` lỗi (`g2._fd=None`).
     - Khi mô phỏng Windows `PermissionError` lúc unlock (`_os_lock(fd, False)`), `release()` vẫn xóa `self._fd = None`, xóa sổ `self._issued`, và **luôn gọi `os.close(fd)` trong `finally`** (`GATE_release_swallows_unlock_oserror_and_closes_fd: PASS`, `closed_fds` chứa đúng `held_fd`), nhờ đó OS tự giải phóng khóa trên handle đã đóng và phiên kế tiếp lấy khóa bình thường (`GATE_lock_released_after_oserror_unlock: PASS`).
     - Toàn bộ `LC-1..LC-5` (unit) và `L2M-1..L2M-2` (Shadow Gate `L2` hai tiến trình) đều `KILLED` đúng nhãn đích.
2. **`ops/mission_start/shadow_gate_l2.py:198-204, 489` (`wait_ready()` retry trên `OSError` và `max_workers=1 if os.name == "nt" else 4`):**
   - **`wait_ready()`:** Thay vì `while not path.exists(): ...; return path.read_text(...)` (dễ dính TOCTOU / `PermissionError` chia sẻ tay cầm trên Windows ngay lúc `cli.py` gọi `os.replace(.tmp, .ready)`), vòng lặp thử trực tiếp `path.read_text(encoding="utf-8")` và retry mỗi `10ms` khi gặp `OSError`.
   - **Kiểm chứng không hồi quy (`audit_m3.py` `WAIT_READY_*`):**
     - Khi mô phỏng lỗi `PermissionError` thoáng qua trước khi tệp đọc được, `wait_ready()` retry thành công và đọc nguyên văn `"READY:lock_held"` (`WAIT_READY_transient_oserror_retry: PASS`, `attempts=6`).
     - Khi tiến trình con thoát sớm trước khi ghi `.ready`, `child.poll() is None` là `False` nên `wait_ready()` thất bại tức thì (`dt=0.000s`) với nhãn `l2_barrier` (`WAIT_READY_dead_child_fail_fast: PASS`).
     - Khi tiến trình con sống nhưng tệp không bao giờ xuất hiện, `time.monotonic() < deadline` ngắt đúng hạn `WAIT_S` với nhãn `l2_barrier` (`WAIT_READY_timeout_enforced: PASS`, `dt=0.154s` với `WAIT_S=0.15`), không có khả năng treo vô hạn.
   - **`max_workers=1 if os.name == "nt" else 4`:** Chỉ tuần tự hóa điều phối giữa các kịch bản độc lập trên Windows để tránh nghẽn tạo tiến trình/quá hạn barrier `15s`; bên trong mỗi kịch bản (`L2-1` tranh khóa & đua 2 tiến trình `cli.py` thật, `L2-2` giết tiến trình thật tại 8 biên, `L2-3..6` kiểm oracle ngoài tiến trình `http_journal.jsonl`) vẫn tách tiến trình thật hoàn toàn đúng hợp đồng Shadow Gate `L2`. Trên Linux vẫn giữ `max_workers=4` và qua `3/3` lượt (`6/6` kịch bản, `5/5` `L2M`).
3. **`ops/mission_start/test_reconciler.py:163-165, 374-376, 395, 398-399, 408`:**
   - Bọc `try: with first.session("w1"): ... finally: second.release()` đảm bảo đóng handle `write.lock` của `second` trước `temporary.cleanup()` trên Windows khi `LC-1` ném `TargetFailure("c_os_lock")`; không thay đổi hay làm yếu bất kỳ khẳng định nào của `test_C_lock_fence_and_capability`.
   - Các ca mới (`pr_alias`, header cắt cụt `rc=0`, biến môi trường `gh_host`/`gh_repo` chữ thường) làm mạnh thêm độ phủ `LIVE` mà vẫn giữ tổng số dòng ở mức `2.199 <= 2.200`.

---

## 5. Bảng lớp (`ADR-0068` · `ADR-0069` Q5)

### 5.1 Bảng lớp chuyển tiếp lượt `ma-3` (khớp nghiêm `ADR-0069` Q5 mục (3) và `packet_loop.py kiem-verdict --truoc ma_2_ket_qua.json`)

> **Lưu ý quy tắc máy (`ADR-0069` Q5 ràng buộc (3) & `.claude/dev/packet_loop.py:7708, 7722`):** Trong bản ghi máy `verdict_lop.v1` (`ket-qua.json`), `bang_lop` lượt `N` **phải bằng đúng hợp** của `{lớp có finding lượt N}` và `{lớp còn mở ở lượt N-1}` (`mo_truoc`), không chứa thêm dòng lớp đã đóng từ các lượt trước hơn. Do ở `ma-2` chỉ còn đúng `1` lớp `mo` là `khoa-cung-live-va-xac-minh-e4-ho` và ở `ma-3` có `0` finding mới, `bang_lop` trong `ket-qua.json` chứa đúng `1` dòng lớp đó ở trạng thái `dong` (để qua cổng máy `packet_loop.py kiem-verdict --truoc ma_2_ket_qua.json` với `rc=0`). Bảng 5.2 bên dưới giữ đầy đủ lịch sử cả `4/4` lớp từ `ma-1` tới `ma-3`.

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` | Chuyển trạng thái `ma-2` → `ma-3` |
|---|---|---|---|---|
| `khoa-cung-live-va-xac-minh-e4-ho` | *(rỗng)* | `dong` | `null` | Đóng dứt điểm (`wp1847-r3-m1-f01`: `VÁ HỜ` `P2` tại `da470cf` → `ĐÃ VÁ THẬT` tại `be9d5b4`) |

### 5.2 Tổng kết toàn lịch sử 4 lớp (`ma-1` → `ma-2` → `ma-3`)

- **Tổng số lớp từng mở / hiện đang mở:** `4` tổng · **`0` lớp mở** · **`4/4` lớp đã đóng (`dong`)**.
- **Tổng số finding mở (`P0–P3`):** **`0`**.

| `class_slug` | `finding_ids` hiện mở | Trạng thái cuối (`ma-3`) | Mức cao nhất còn mở | Lịch sử đóng lớp |
|---|---|---|---|---|
| `khoa-cung-live-va-xac-minh-e4-ho` | *(rỗng)* | `dong` | `null` | Mở `P1` ở `ma-1` (`81fdc4e`) → hạ `P2` (`VÁ HỜ`) ở `ma-2` (`da470cf`) → **đóng (`ĐÃ VÁ THẬT`) ở `ma-3` (`be9d5b4`)** |
| `xac-thuc-truoc-dispatch-va-phuc-hoi-chua-khep-kin` | *(rỗng)* | `dong` | `null` | Mở `P1` ở `ma-1` (`81fdc4e`) → đóng (`ĐÃ VÁ THẬT`) ở `ma-2` (`da470cf`) · không đổi tệp lõi ở `ma-3` |
| `luat-khu-trung-thu-hoi-va-tham-dinh-schema-lech-dac-ta` | *(rỗng)* | `dong` | `null` | Mở `P2` ở `ma-1` (`81fdc4e`) → đóng (`ĐÃ VÁ THẬT`) ở `ma-2` (`da470cf`) · không đổi tệp lõi ở `ma-3` |
| `ve-sinh-bo-kiem-va-fixture-audit-shadow-gate` | *(rỗng)* | `dong` | `null` | Mở `P3` ở `ma-1` (`81fdc4e`) → đóng (`ĐÃ VÁ THẬT`) ở `ma-2` (`da470cf`) · kiểm không hồi quy ở `ma-3` |

---

## 6. Phần chưa đo được, Phân loại Windows (`M3`) & Vệ sinh workspace

1. **Phân loại Windows (`ADR-0060` M3):** **`windows: required`** (dừng ở bước 2 của M3 do `gate.py` và `shadow_gate_l2.py` có nhánh riêng `os.name == "nt"` / `msvcrt.locking` / `TerminateProcess`). Do phiên review chạy trên Linux (`Linux-6.18.65-x86_64`, Python `3.12.16`), thực thi trực tiếp cặp nền + ứng viên `H_L3` (`L-A` và `L-B` 3/3 lần trên Windows Python `3.12` và `3.13`) thuộc trạng thái **`not_run` / chưa đo được** trong phiên này — bắt buộc có biên nhận cặp Windows `M3`/`K6` trên exact `H_L3` (`be9d5b41fb12567b4529ef03a123f84e81c8b76b`) trước khi bỏ draft/merge.
2. **Đột biến đủ `M9`/`K7` và CI PR (`L-D`):** Chưa đo được `.github/workflows/ci-dot-bien-du.yml`, `5` required checks của `CHECK_BAT_BUOC` và `kiem-lease-pr` trên PR `#1855` cho exact `H_L3` (thuộc cổng CI/PR ngoài phiên review ngoại tuyến).
3. **GitHub API LIVE:** Không thực hiện bất kỳ lời gọi mạng hay tương tác GitHub LIVE nào (`live_authority_e4: false`); toàn bộ kiểm `--mode live` thực hiện qua mock/fixture ngoại tuyến.
4. **`scripts/tl.py --selftest`:** Trạng thái **`not_run`** theo đúng ràng buộc cứng §3.3 của `prompt.snapshot` (tránh tạo fixture và `.tl_state/` làm bẩn snapshot workspace chỉ-đọc).
5. **Vệ sinh workspace chỉ-đọc (`/tmp/tl-review-code-wp1847-m3`):** Toàn bộ lệnh Python chạy với `PYTHONDONTWRITEBYTECODE=1 python3 -B`, toàn bộ script phản chứng (`audit_m3.py`) và receipt (`l2_m3_run*.json`, `*.log`) ghi trong `/tmp/tl-review-bundle-code-wp1847-m3`. Kiểm tra cuối phiên `git -C /tmp/tl-review-code-wp1847-m3 status --porcelain --ignored` trả `0` dòng (`snapshot_ket_qua: sach`, `tep_doi_tong: 0`), `HEAD = be9d5b41fb12567b4529ef03a123f84e81c8b76b` và `HEAD^{tree} = a4dd2a2c43a848742553ee1c989392e4bcc06e33` nguyên vẹn (ghi nhận giới hạn vốn có của kiểm tra hai mốc đầu/cuối theo `PROTOCOL_DA_PHIEN.md` §8.2).
