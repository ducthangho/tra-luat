VERDICT: approve

Commit đã review: `a99b22001c5b48008d6dd905a961e8864524d6bf` (nền: `affd1ddde3080a2dd8e5d9d1a7109769f85ba6cb`).
Đặc tả đối chiếu: `IN/r1.md` (sha256 như được giao, không tự tính: `2db8f4a8ee3c03c25133540e5dd7cf8a66b039b877fbd28d0df21043f54623f2`).

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `con-duong-mo-cua-so` | `supervise` và `daemon` có console ẩn riêng (`CREATE_NO_WINDOW`, không `DETACHED_PROCESS`), tiến trình con dùng chung console ẩn hoặc có cờ ẩn riêng; chú thích đúng hành vi Windows. | 13 (`supervisor.rs`, `daemon.rs`, `bridge.rs`, `osutil.rs`, `basics.rs`, `config.rs`, `ui.rs`, `main.rs`, `test_dkmt.py`) | F01 | `mo` | P3 |
| `host-chet-theo-cua-so-cha` | Bỏ `DETACHED_PROCESS` không làm `supervise`, `daemon`, `node` hay `devtunnel host` chết khi đóng console cha, Ctrl+C hoặc Ctrl+Break. | 6 (`supervisor.rs`, `daemon.rs`, `bridge.rs`, `http_server.rs`, `IN/song-sau-khi-dong.py`, `IN/r1.md` §4/§8/§11) | — | `dong` | null |
| `ke-thua-ong-xuat` | `supervise` và `daemon` không kế thừa ống xuất/lỗi của cha; đổi sang ống ở `Rig.run` và `far_cases.session` không gây treo oan, mất đầu ra, hỏng giải mã hay che lỗi. | 5 (`supervisor.rs`, `daemon.rs`, `test_dkmt.py:611-614`, `test_dkmt.py:873-878`, `IN/ma-diff.patch`) | F02 | `mo` | P3 |
| `ca-test-mat-rang` | Hai ca `hidden_console` đỏ đúng lý do, chịu được máy chậm/chạy song song và không làm ca khác mất răng. | 5 (`CONSOLE_OF`, `has_a_hidden_console`, `far_cases.hidden_console`, `hostd_cases.hidden_console`, `IN/dem-cua-so.py`) | F03 | `mo` | P3 |
| `test-treo-hoac-ro-ri` | Khi ca hoặc công cụ đo đỏ giữa chừng, tiến trình, ống và thư mục tạm được dọn. | 4 (`IN/song-sau-khi-dong.py`, `far_cases.session`, `Rig`, `has_a_hidden_console`) | F04 | `mo` | P3 |
| `pham-vi-va-trinh-bay` | Thay đổi nằm đúng trong 7 tệp `write_set`, trong trần 7 tệp và 450 dòng thêm, `bin/SHA256SUMS` hiện diện hợp lệ. | 4 (`IN/ma-diff.patch`, `IN/r1.md` §6–§7, `bin/SHA256SUMS`, `scripts/build-release.sh`) | — | `dong` | null |

Không mở thêm lớp ngoài sáu lớp đã giao vì không phát sinh cơ chế hỏng độc lập.

---

## Chi tiết finding

### F01 — P3 — `con-duong-mo-cua-so`
- **Tệp:dòng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:799-800`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs:263-264`
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:239`
- **Cơ chế hỏng:** Cơ chế cốt lõi của chú thích là đúng tài liệu Microsoft (có `DETACHED_PROCESS` thì Windows bỏ qua `CREATE_NO_WINDOW`). Tuy nhiên cả ba câu chú thích/docstring đều nói hơi quá rộng: *"every console program the host/daemon runs opens a window of its own"*. Thực tế chỉ những chương trình console được gọi **không kèm cờ tạo tiến trình ẩn** (như `whoami` ở `supervisor.rs:149`, `icacls.exe` ở `supervisor.rs:163`, nhánh dự phòng `hostname` ở `basics.rs:669`) mới mở cửa sổ khi cha không có console; các tiến trình con đã đặt `CREATE_NO_WINDOW` (`node` ở `bridge.rs:668`, `devtunnel host` ở `supervisor.rs:1155`, mọi lệnh qua `osutil::run_with_timeout` ở `osutil.rs:236`) không mở cửa sổ dù cha không có console. Hiện trạng `daemon.rs` chưa gọi lệnh console nào thiếu cờ ẩn. (Lưu ý bối cảnh: `whoami`/`icacls.exe` khi chạy từ lệnh CLI ngoài `supervise` và nhánh dự phòng `basics.rs:669` là hành vi có sẵn từ nền và nằm ngoài M1 / thuộc `#1902`, không tính thành finding riêng của packet này.)
- **Bằng chứng:** `supervisor.rs:799-800`, `daemon.rs:263-264`, `test_dkmt.py:239` đối chiếu với `bridge.rs:668`, `supervisor.rs:1155`, `osutil.rs:236`.
- **Đề xuất vá cả lớp:** Đổi ba câu chú thích/docstring về đúng nghĩa *"every console program ... run without its own creation flag"*. Trong `#1902` (khi chạm `rust/`), gom mọi lệnh con ngoài (`whoami`, `icacls.exe`, `basics.rs:669`) qua helper có `CREATE_NO_WINDOW` hoặc Win32 ACL API. Ca khoá lớp: chạy `dkmt-hostd start/stop` từ cha không có console dưới `dem-cua-so.py`; đột biến bỏ `CREATE_NO_WINDOW` ở helper chung thì số cửa sổ > 0.

### F02 — P3 — `ke-thua-ong-xuat`
- **Tệp:dòng:**
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:613`
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:874-878`
- **Cơ chế hỏng:** Gộp hai hệ quả của việc đổi sang `subprocess.run(..., stdout/stderr=PIPE, timeout=...)`:
  1. **Trên Windows, `timeout` của `subprocess.run` không ngắt được khi hồi quy kế thừa ống:** Cả `far_cases.session` (`test_dkmt.py:613`, `timeout=60`) và `Rig.run` (`test_dkmt.py:875-876`, `timeout=100`) dựa vào `subprocess.run(..., timeout=...)` để bắt trường hợp host/daemon giữ ống. Trong CPython trên Windows, khi `TimeoutExpired` xảy ra, `subprocess.run` gọi `process.kill()` rồi gọi lại `process.communicate()` **không có timeout**. Nếu có hồi quy đặt `b_inherit_handles = 1` kèm `STARTF_USESTDHANDLES`, tiến trình con (`supervise`/`daemon serve`) vẫn giữ đầu ghi ống sau khi CLI cha đã thoát hoặc bị giết, nên `process.communicate()` treo vô hạn thay vì báo `TimeoutExpired` đúng hạn 60s/100s (cũng kéo `IN/dem-cua-so.py:49` treo theo vì không có timeout). Trên mã ứng viên không xảy ra vì `supervisor.rs:781,798` và `daemon.rs:290,308` vẫn giữ `dw_flags = 0` và `b_inherit_handles = 0`.
  2. **Mất `stderr` khi `daemon start` lỗi:** Trước diff (`IN/ma-diff.patch`), `daemon start` chỉ đặt `stdout=subprocess.DEVNULL` và để `stderr` chảy ra console test. Sau diff, `test_dkmt.py:613` thêm `stderr=subprocess.PIPE` nhưng bỏ rơi giá trị trả về và không kiểm `returncode`. Khi `daemon start` thất bại (rc != 0), thông báo lỗi trên `stderr` bị nuốt mất; ca `hidden_console` phải đợi đủ 60s rồi chỉ báo `"the daemon has not started"`.
- **Bằng chứng:** `test_dkmt.py:613` (`run(router + ["daemon", "start"], stderr=subprocess.PIPE)` không kiểm mã thoát, không in `stderr`), `test_dkmt.py:874-876` (`# Hangs when the host keeps this pipe.` + `subprocess.run(..., timeout=100, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)`).
- **Đề xuất vá cả lớp:** Thêm một helper chung trong `test_dkmt.py` cho các lệnh mở tiến trình nền (`daemon start`, `Rig.run`): dùng `subprocess.Popen` kèm thread `daemon=True` rút `stdout`/`stderr`, gọi `wait(timeout=...)`, khi quá hạn thì `kill()`, `join` thread có hạn ngắn rồi ném `TimeoutError` kèm phần đầu ra đã đọc được; kiểm `returncode` và đưa `stderr` vào thông báo lỗi khi `daemon start` thất bại. Ca khoá lớp: đột biến `b_inherit_handles = 1` kèm `STARTF_USESTDHANDLES` phải đỏ bằng `TimeoutError` đúng trong hạn 60s/100s thay vì treo vô hạn; giả `daemon start` ghi stderr rồi thoát 1 phải thấy nội dung stderr trong dòng `FAIL`.

### F03 — P3 — `ca-test-mat-rang`
- **Tệp:dòng:**
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:629-632`
  - `IN/dem-cua-so.py:17-28`, `IN/dem-cua-so.py:49-53`
- **Cơ chế hỏng:** Hai điểm nhỏ về độ bền phép đo:
  1. `far_cases.hidden_console` (`test_dkmt.py:631-632`) gọi `far.status()` hai lần liên tiếp: `wait_until(lambda: far.status()["running"], ...)` rồi `has_a_hidden_console(far.status()["pid"])`. Dù hiếm (nhờ `DKMT_DAEMON_IDLE_SEC` mặc định 900s), nếu daemon tắt và xoá tệp trạng thái giữa hai lời gọi, `daemon_status()` (`daemon.rs:403-411`) trả `{"running": false}` không có khoá `"pid"`, gây `KeyError: 'pid'` thay vì lỗi assert rõ ràng.
  2. `IN/dem-cua-so.py:51-53` không gọi `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` (khác `IN/song-sau-khi-dong.py:11`), và `cua_so()` (`IN/dem-cua-so.py:17-28`) quét toàn desktop mỗi 5 ms không lọc PID (có thể đỏ oan nếu tiến trình khác mở terminal lúc đo hoặc hụt cửa sổ tồn tại dưới 5 ms — cùng giới hạn như nền). Ngoài ra `dem-cua-so.py:49` không đặt `timeout` cho `subprocess.run`.
- **Bằng chứng:** `test_dkmt.py:631-632`, `daemon.rs:403-411`, `IN/dem-cua-so.py:17-28,49-53`.
- **Đề xuất vá cả lớp:** Ở `far_cases.hidden_console`, dùng lại đúng dict trạng thái từ lời gọi `far.status()` đã thấy `running == True` để đọc `pid`. Ở `IN/dem-cua-so.py`, thêm `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` và `timeout` hợp lý cho `subprocess.run`. Ca khoá lớp: giả `far.status()` lần đầu trả `{"running": True, "pid": 123}` và lần sau trả `{"running": False}` thì `hidden_console` vẫn dùng PID `123`, không `KeyError`.

### F04 — P3 — `test-treo-hoac-ro-ri`
- **Tệp:dòng:**
  - `IN/song-sau-khi-dong.py:14`, `IN/song-sau-khi-dong.py:23`, `IN/song-sau-khi-dong.py:52-66`
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:611-627`
- **Cơ chế hỏng:**
  1. Trong `IN/song-sau-khi-dong.py`, `shutil.rmtree(nha, ignore_errors=True)` (dòng 66) nằm **ngoài** khối `finally:` (dòng 61-64), và tiến trình đối chứng `ping` (mở ở `mo.py`, dòng 23) không được dọn trong `finally:`. Nếu `assert con(ping)` đỏ, `cha.wait(30)` quá hạn hoặc `wait_until` thất bại trước khi `mo.py` tự đóng cửa sổ, thư mục tạm `nha` bị bỏ lại và `ping` có thể sống sót (`cha.kill()` không giết tiến trình con `ping`).
  2. Trong `test_dkmt.py:611-627`, `Far(...)` và `run(router + ["daemon", "start"], stderr=subprocess.PIPE)` chạy ngoài `try: ... yield far finally: ...` (vốn đã vậy ở nền). Nếu `daemon start` bị quá hạn (hoặc ném ngoại lệ), `far.close()` và `daemon stop` không chạy. (Tương tự, `Rig.__enter__` gọi `self.start()` nên nếu `start()` lỗi sau khi `supervise` đã mở thì `__exit__` không chạy — có sẵn từ nền.)
- **Bằng chứng:** `IN/song-sau-khi-dong.py:14,23,52-66`, `test_dkmt.py:611-627`.
- **Đề xuất vá cả lớp:** Đưa việc dừng `ping` (nếu tệp `ping` đã có) và `shutil.rmtree(nha, ignore_errors=True)` vào `finally:` của `IN/song-sau-khi-dong.py`; trong `far_cases.session`, đặt `try: ... finally:` bọc từ ngay sau khi tạo `far` và `daemon start`. Ca khoá lớp: làm `assert con(ping)` hoặc `cha.wait` ném ngoại lệ giả trong `song-sau-khi-dong.py`; sau khi thoát, thư mục `nha` không còn và PID `ping` không còn chạy.

---

## Đã kiểm và sạch

- **`con-duong-mo-cua-so` (cờ và đường mở tiến trình con):**
  - `supervisor.rs:801`: `0x0800_0000 | 0x0000_0200` (`CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`), đã bỏ `0x0000_0008` (`DETACHED_PROCESS`).
  - `daemon.rs:262,265,309`: `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`, đã bỏ `const DETACHED_PROCESS`.
  - Mọi tiến trình con trong `supervise` và `daemon` đều dùng chung console ẩn của cha (`whoami` `supervisor.rs:149`, `icacls.exe` `supervisor.rs:163`, nhánh dự phòng `hostname` `basics.rs:669`) hoặc có `CREATE_NO_WINDOW` riêng (`devtunnel host` `supervisor.rs:1155`, `node` `bridge.rs:668`, `run_with_timeout` `osutil.rs:236` được dùng bởi `taskkill.exe`, `devtunnel`, `python` cloud push, `config.rs:786` `mint_token`, `ui.rs:573` `run_host_command`). `main.rs:177` (`delegate_ui`) là CLI tương tác; `ui.rs:990` (`ShellExecuteW`) chủ đích mở trình duyệt.
- **`host-chet-theo-cua-so-cha`:**
  - `CREATE_NO_WINDOW` cấp cho `supervise` và `daemon` một console ẩn **mới**, tách khỏi console của cha; kèm `CREATE_NEW_PROCESS_GROUP`. Đóng cửa sổ cha (`CTRL_CLOSE_EVENT`), Ctrl+C và Ctrl+Break gửi tới console cha không chạm tới `supervise`, `daemon`, `node` (`bridge.rs:668`, `CREATE_NO_WINDOW`) hay `devtunnel host` (`supervisor.rs:1155`, `CREATE_NO_WINDOW`).
  - Job Object trong `bridge.rs:266-318` (`end_with_this_process`: `SILENT_BREAKAWAY_OK | KILL_ON_JOB_CLOSE`) thuộc `supervise` để quản lý `node`, không gắn vào CLI cha.
  - `IN/song-sau-khi-dong.py:39` đã kiểm `mcpReady is True` và dòng 54, 59-60 đã kiểm `dc == dc_sau and all(con(p) for p in dc)` (đã khép góp ý F02 của đặc tả cho chế độ `direct`).
- **Tự xét lý lẽ mục 1 của F04 (`CONSOLE_OF`, `test_dkmt.py:227-235`):** Lý lẽ của người viết mã **vững**. `AttachConsole(pid)` trả khác 0 đã chứng minh tiến trình đích thực sự có console (khi thiếu console do `DETACHED_PROCESS`, `AttachConsole` thất bại với mã lỗi 6 `ERROR_INVALID_HANDLE`). Với `CREATE_NO_WINDOW`, console ẩn hợp lệ có thể không có HWND (`GetConsoleWindow()` trả `NULL`), khi đó `IsWindowVisible(None)` trả `0` và in `"hidden"` là đúng nghĩa "không có cửa sổ hiện"; ép `hwnd != NULL` sẽ gây đỏ oan trên các console ẩn không cửa sổ. (`has_a_hidden_console` cũng chạy trong tiến trình Python con nên `FreeConsole()`/`AttachConsole()` không đụng vào console của `test_dkmt.py` khi chạy song song.)
- **`ca-test-mat-rang` (tính độc lập và độ phủ đột biến):**
  - `hostd:hidden_console` (`test_dkmt.py:1081-1085`) lấy `r.old["mcpPid"]`, khớp PID tiến trình `supervise` được `run_supervise_daemon` ghi tại `supervisor.rs:1228-1229` trước khi mở HTTP server; mỗi `Rig` có thư mục tạm và cổng `closed_port()` riêng.
  - `daemon:far:hidden_console` (`test_dkmt.py:629-632`, đăng ký dòng 704 chỉ khi `kind == "daemon" and WINDOWS`) chờ `far.status()["running"]` tối đa 60s nên chịu được trường hợp `spawn_daemon_background` chạm hạn 2000 ms (`daemon.rs:372`) trên máy chậm.
  - Trên Linux (`not WINDOWS`), hai ca mới không được đăng ký nên không ảnh hưởng tập ca Linux.
  - Lưu ý giới hạn thiết kế đã biết: nếu `test_dkmt.py` chạy từ một cha không có cửa sổ hiện và đột biến bỏ cả `CREATE_NO_WINDOW` lẫn `DETACHED_PROCESS` (chỉ còn `CREATE_NEW_PROCESS_GROUP`), `supervise`/`daemon` sẽ kế thừa console ẩn của cha nên `hidden_console` vẫn xanh; A3 (`song-sau-khi-dong.py`) mới bắt đột biến này cho host.
- **`ke-thua-ong-xuat` (mã ứng viên và giải mã):**
  - `supervisor.rs:781,798` và `daemon.rs:290,308` đều đặt `dw_flags = 0` và `b_inherit_handles = 0`.
  - Đổi `Rig.run` từ tệp tạm sang `stdout=PIPE, stderr=STDOUT, encoding="utf-8"` giữ nguyên kiểm tra `rc`, giữ nguyên thông báo lỗi khi đỏ và cùng chế độ universal newlines (`\r\n` -> `\n`) như `open(..., encoding="utf-8")` trước đó; `subprocess.run` rút ống song song nên không tự treo do đầy bộ đệm ống.
- **`IN/dem-cua-so.py`:** Đã đặt `EnumWindows.argtypes = [GOI, w.LPARAM]` (dòng 14), đã in `r.stderr[-1500:]` và trả `sys.exit(r.returncode)` (dòng 53-54), khép mục 2 của F04 ở đặc tả.
- **`pham-vi-va-trinh-bay`:**
  - `IN/ma-diff.patch` chỉ chạm 3 tệp nguồn thuộc mục 1–3 của `write_set` (`supervisor.rs`, `daemon.rs`, `test_dkmt.py`).
  - Đếm dòng trực tiếp trên `IN/ma-diff.patch`: `supervisor.rs` `+3/-1`, `daemon.rs` `+3/-2`, `test_dkmt.py` `+36/-8` — tổng `+42/-11` trên phần mã nguồn/test (cộng `bin/SHA256SUMS` tối đa 6 dòng), nằm gọn dưới trần 450 dòng thêm.
  - `scripts/build-release.sh` sinh đúng 4 tệp ở mục 4–7 của `write_set`; `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS` có đúng 3 mục băm (`linux-x64/dkmt-router`, `windows-x64/dkmt-hostd.exe`, `windows-x64/dkmt-router.exe`) và 3 dòng header `# build`, `# source`, `# image`.

## Không đo được

- Không chạy lệnh terminal nên không tự xác minh `git diff --stat` trên đủ 7 tệp (gồm 4 tệp `bin/`), không tự tính `sha256` của `IN/r1.md` hay các tệp nhị phân trong `bin/`, và không chạy `scripts/build-release.sh --check`.
- Không chạy lại `scripts/test_dkmt.py`, `cargo test`, `IN/dem-cua-so.py` hay `IN/song-sau-khi-dong.py` trên Windows hoặc Linux; mọi kết quả chạy do người viết mã báo đều chưa được reviewer đo lại.
- Hành vi thực tế của A3 đối với `daemon`, chế độ `devtunnel` (có `devtunnel host`), khi mở từ Task Scheduler, khi đăng xuất Windows, và khi chạy trên CI Windows đều chưa có phép đo.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-cua-so-nhay",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "a99b22001c5b48008d6dd905a961e8864524d6bf",
  "luc": "2026-12-25T06:08:10Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F01",
      "class_slug": "con-duong-mo-cua-so",
      "muc": "P3"
    },
    {
      "id": "F02",
      "class_slug": "ke-thua-ong-xuat",
      "muc": "P3"
    },
    {
      "id": "F03",
      "class_slug": "ca-test-mat-rang",
      "muc": "P3"
    },
    {
      "id": "F04",
      "class_slug": "test-treo-hoac-ro-ri",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "con-duong-mo-cua-so",
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "host-chet-theo-cua-so-cha",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "ke-thua-ong-xuat",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "ca-test-mat-rang",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "test-treo-hoac-ro-ri",
      "finding_ids": ["F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "pham-vi-va-trinh-bay",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: approve
