VERDICT: approve

Băm đặc tả như được giao (không tự tính): `2db8f4a8ee3c03c25133540e5dd7cf8a66b039b877fbd28d0df21043f54623f2` (`IN/r1.md`, lượt 1).

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `con-duong-mo-cua-so` | Mọi tiến trình con của `dkmt-hostd` và `dkmt-router` khi chạy nền trên Windows đều có console ẩn hoặc dùng chung console ẩn của cha, không bật cửa sổ; giải thích cờ `CreateProcessW` đúng tài liệu Microsoft. | 13 chỗ gọi tiến trình con (`supervisor.rs`, `daemon.rs`, `bridge.rs`, `main.rs`, `config.rs`, `ui.rs`, `osutil.rs`, `basics.rs`) + 2 chỗ giải thích cờ | F01 | `mo` | P3 |
| `host-chet-theo-cua-so-cha` | Bỏ `DETACHED_PROCESS` không làm `supervise`, `daemon`, `node` hay `devtunnel host` chết khi console/phiên lệnh cha đóng, khi có Ctrl+C hoặc Ctrl+Break; không có đường mã dựa vào việc không có console. | 6 (`supervisor.rs`, `daemon.rs`, `bridge.rs`, `http_server.rs`, `song-sau-khi-dong.py`, `r1.md` §4/§11) | F02 | `mo` | P3 |
| `ke-thua-ong-xuat` | `b_inherit_handles` và các handle chuẩn không rò ống xuất của tiến trình cha, không làm cha treo chờ EOF khi chạy nền. | 6 (`supervisor.rs`, `daemon.rs`, `bridge.rs`, `http_server.rs`, `osutil.rs`, `test_dkmt.py`) | F03 | `mo` | P3 |
| `ca-test-mat-rang` | Hai ca `hidden_console` và hai công cụ đo (`dem-cua-so.py`, `song-sau-khi-dong.py`) đỏ đúng lý do, chịu được chạy song song/máy chậm và không làm hỏng console của bộ test. | 5 (`ban-thu.patch` `CONSOLE_OF`, `far_cases`, `hostd_cases`, `dem-cua-so.py`, `song-sau-khi-dong.py`) | F04 | `mo` | P3 |
| `bin-lech-nguon` | `write_set` phủ đủ mọi tệp phải đổi khi dựng lại `bin/`; thứ tự với `#1912`, `#1902`, `#1907` khả thi trên nền `4646da79b9d5c237b530b7775c81a7268c7a5f09`. | 6 (`write_set`, `build-release.sh`, `build-rust.sh`, `dkmt-bin.yml`, `bin/SHA256SUMS`, `test_dkmt.py`) | — | `dong` | null |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai trần/`ADR-0069`/`windows`, `nang_tran` đúng `ADR-0053`, tuân thủ L1–L7, số liệu nhất quán. | 7 (đầu tệp, §2–§11, đối chiếu `ban-thu.patch` numstat và số ca `test_dkmt.py`) | F05 | `mo` | P3 |

Không mở thêm lớp ngoài sáu lớp đã giao vì không phát sinh cơ chế hỏng độc lập.

---

## Chi tiết finding

### F01 — P3 — `con-duong-mo-cua-so`
- **Chỗ trong đặc tả:** `IN/r1.md` §2 (đoạn về `whoami` và `icacls.exe`), §3 (M1), §4 (mục *Không chọn*), §8 (`ngoai_pham_vi`).
- **Cơ chế hỏng:** Trong `dkmt-hostd supervise`, sau khi bỏ `DETACHED_PROCESS`, `whoami` và `icacls.exe` ở `grant_only_us` dùng chung console ẩn của `supervise` nên không bật cửa sổ. Tuy nhiên, `grant_only_us` cũng được gọi ngoài `supervise`: `save_host_state` (`supervisor.rs`) chạy ở tiến trình CLI cha trong `cmd_start`, `ensure_tunnel`, `cmd_stop`, `cmd_refresh_token`; và `lock_private_dir` được gọi bởi `Backup::make_dir` (`fileguard.rs:436`, có thể chạy cả ở chế độ `dkmt-hostd bridge`). Ngoài ra `local_hostname()` có nhánh dự phòng `Command::new("hostname")` (`rust/common/basics.rs:703`) không đặt `CREATE_NO_WINDOW`. Khi các lệnh này chạy từ console thường hoặc qua `dkmt-router ui` (`run_with_timeout` đã đặt `CREATE_NO_WINDOW`), không có cửa sổ bật lên; nhưng nếu một trình gọi bên ngoài không có console (ví dụ `pythonw.exe`, GUI, tiến trình `DETACHED_PROCESS`) chạy `dkmt-hostd start/stop/refresh-token/bridge`, `whoami`/`icacls.exe` (và nhánh dự phòng `hostname`) vẫn bật cửa sổ console. Không nâng lên P2 vì M1 của đặc tả giới hạn rõ ở tiến trình giám sát (`supervise`) và `r1.md` đã ghi lý do nhường phần `whoami`/`icacls` cho `#1902`.
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:149` (`Command::new("whoami")`, không có `creation_flags`)
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:163` (`Command::new("icacls.exe")`, không có `creation_flags`)
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:911`, `935`, `960`, `985`, `1012` (các điểm gọi `save_host_state` trong lệnh CLI cha — `cmd_start`, `ensure_tunnel`, `cmd_stop`, `cmd_refresh_token`)
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/fileguard.rs:436` (`lock_private_dir(&self.root)`)
  - `.agents/skills/dieu-khien-may-tinh/rust/common/basics.rs:703` (`Command::new("hostname")` không có `CREATE_NO_WINDOW`)
- **Đề xuất vá cả lớp:** Ở `r1.md` §8 hoặc §11 ghi rõ phạm vi chưa phủ là lời gọi `dkmt-hostd start/stop/refresh-token/bridge` từ tiến trình cha không có console (để `#1902` xử lý dứt điểm bằng cách đưa mọi lệnh con qua helper ẩn chung hoặc Win32 ACL API); cân nhắc đặt `CREATE_NO_WINDOW` cho cả `basics.rs:703` trong packet chạm `rust/` kế tiếp. Ca khoá lớp: chạy `dkmt-hostd host start` (hoặc `stop`) từ một tiến trình con mở bằng `DETACHED_PROCESS` dưới `dem-cua-so.py`; đột biến: bỏ `CREATE_NO_WINDOW` ở helper chung hoặc ở `grant_only_us` thì số cửa sổ > 0.

### F02 — P3 — `host-chet-theo-cua-so-cha`
- **Chỗ trong đặc tả:** `IN/r1.md` §5 (A3) và §11 (`chua_do_duoc`), cùng `IN/song-sau-khi-dong.py`.
- **Cơ chế hỏng:** Về mặt thiết kế, bỏ `DETACHED_PROCESS` vẫn giữ an toàn cho mọi tiến trình con: `supervise` và `daemon` có console ẩn riêng (`CREATE_NO_WINDOW`) kèm `CREATE_NEW_PROCESS_GROUP`; `node` (`bridge.rs:668`) và `devtunnel host` (`supervisor.rs:1166`) đều mở với `CREATE_NO_WINDOW` (mỗi tiến trình một console ẩn riêng), nên đóng console cha (`CTRL_CLOSE_EVENT`), Ctrl+C hoặc Ctrl+Break trên console cha đều không chạm tới chúng. Tuy nhiên phép đo A3 (`IN/song-sau-khi-dong.py`) chỉ kiểm `khoe()` (`GET /health` trả HTTP 200) mà không kiểm `mcpReady == True` hay PID `node` trước/sau khi đóng cửa sổ (`http_server.rs` gọi `wait_for_ready_with_timeout`, có thể tự khởi động lại `node` nếu `node` chết), và chỉ chạy chế độ `direct` nên không đo `devtunnel host`.
- **Bằng chứng:**
  - `IN/song-sau-khi-dong.py:34-40` (`khoe()` chỉ kiểm `r.status == 200`, không kiểm `mcpReady` hay PID `node`)
  - `IN/song-sau-khi-dong.py:18-19` (`--transport-mode direct`, không mở `devtunnel host`)
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs` (`health_payload` gọi `wait_for_ready_with_timeout`)
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:668` và `supervisor.rs:1166` (cùng đặt `CREATE_NO_WINDOW`)
- **Đề xuất vá cả lớp:** Ghi nhận giới hạn này ở §11 (hoặc cập nhật `song-sau-khi-dong.py` kiểm `mcpReady == True`, so PID `node` từ tệp `pids` trước/sau đóng cửa sổ, và thêm ghi chú về Ctrl+C / Ctrl+Break / Job Object `KILL_ON_JOB_CLOSE`). Ca khoá lớp: kiểm `node_pid_truoc == node_pid_sau` và `mcpReady == True` sau khi đóng console cha; đột biến: bỏ `CREATE_NO_WINDOW` ở `spawn_supervise_detached` (còn `0x0000_0200`) hoặc ở `bridge.rs:668` thì `con_song` hoặc kiểm PID `node` đỏ.

### F03 — P3 — `ke-thua-ong-xuat`
- **Chỗ trong đặc tả:** `IN/r1.md` §3 (dòng *Bất biến*) và §5 (`nghiem_thu`).
- **Cơ chế hỏng:** Ở nền và bản vá thử, cả `spawn_supervise_detached` và `spawn_detached` đều truyền `b_inherit_handles = 0` và `si.dw_flags = 0` (không đặt `STARTF_USESTDHANDLES`), nên chuyển từ không-console sang console ẩn mới của `conhost.exe` không làm rò ống xuất của cha; `println!`/`eprintln!` ghi vào buffer console ẩn chứ không vào ống của cha. Tuy nhiên, §3 đặt "không kế thừa ống xuất của tiến trình cha" làm bất biến nhưng §5 chưa có tiêu chí nào đỏ nếu sau này ai đó đổi `b_inherit_handles` thành `1`: `Rig.run` ghi ra tệp chứ không phải ống, còn `far_cases` chỉ bỏ `stdout=subprocess.DEVNULL`.
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:781,798` (`dw_flags: 0`, `b_inherit_handles = 0`)
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs:289,307` (`dw_flags: 0`, `b_inherit_handles = 0`)
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:613` (`stdout=subprocess.DEVNULL`, không đặt `stderr=subprocess.PIPE`)
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:846` (`stdout=out, stderr=out` là tệp, không phải ống)
- **Đề xuất vá cả lớp:** Thêm một phép kiểm (hoặc ghi rõ trong §11 là kiểm tĩnh) chạy `dkmt-hostd start` và `dkmt-router daemon start` với `subprocess.run(..., capture_output=True, timeout=...)` (ống cả stdout và stderr) rồi xác nhận lệnh trả về ngay mà không treo chờ EOF. Đột biến: đổi `b_inherit_handles` thành `1` kèm `STARTF_USESTDHANDLES` sẽ treo và vượt `timeout`.

### F04 — P3 — `ca-test-mat-rang`
- **Chỗ trong đặc tả:** `IN/ban-thu.patch` (`CONSOLE_OF`, `far_cases`), `IN/dem-cua-so.py`, `IN/song-sau-khi-dong.py`, `IN/r1.md` §5 (hàng A1).
- **Cơ chế hỏng:** Gộp năm điểm làm yếu/mờ phép đo trong bộ ca mới và công cụ đo:
  1. `CONSOLE_OF` không kiểm `GetConsoleWindow()` khác `NULL`: trong `ctypes`, `IsWindowVisible(None)` trả `0` nên sẽ in `"hidden"` dù `AttachConsole` thành công nhưng không có HWND.
  2. `dem-cua-so.py` không kiểm `r.returncode` và không in `r.stderr`, nên tự nó vẫn thoát `0` khi `test_dkmt.py` sập hoặc chạy 0 ca (dù A2 bắt được qua stdout `13/13` và `2/2`); `cua_so()` quét toàn desktop mỗi 5 ms không lọc PID (có thể đỏ oan khi tiến trình nền khác mở terminal cùng lúc, hoặc hụt cửa sổ tồn tại dưới 5 ms).
  3. `far_cases` gọi `router + ["daemon", "start"]` không kiểm mã thoát; nếu máy chậm khiến `spawn_daemon_background` chạm hạn 2000 ms (`daemon.rs:344`), `daemon status` thiếu khoá `"pid"` và ném `KeyError` thay vì báo lỗi khởi động daemon.
  4. `song-sau-khi-dong.py` tạo thư mục tạm `nha` không dọn (và khi `assert` đỏ sớm có thể để sót `ping`/host).
  5. Hàng A1 của `r1.md` §5 ghi mục tiêu `M1 M2`, nhưng như §2 đã nói, nền `bin/` của daemon phát `0` cửa sổ (`2` cửa sổ trong `28 và 2` đến từ `hostd:hidden_console`); riêng A1 không thể đỏ vì M2 (chỉ A2 bắt được M2).
- **Bằng chứng:**
  - `IN/ban-thu.patch:40-48` (`u.IsWindowVisible(k.GetConsoleWindow())` không kiểm `hwnd`)
  - `IN/ban-thu.patch:63-64` (`run(router + ["daemon", "start"], ...)` không kiểm `returncode`)
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs:344` (`Duration::from_millis(2000)`)
  - `IN/dem-cua-so.py:21-27`, `49-51` (quét toàn desktop 5 ms, không kiểm `r.returncode`, không in `r.stderr`)
  - `IN/song-sau-khi-dong.py:13` (`tempfile.mkdtemp()` không `try/finally` dọn)
  - `IN/r1.md` §5 hàng A1 (`M1 M2` đối với `28 và 2`)
- **Đề xuất vá cả lớp:** Siết một chỗ trong `CONSOLE_OF` (kiểm `hwnd` khác `None` rồi mới gọi `IsWindowVisible`), `dem-cua-so.py` (in `r.stderr`, trả `r.returncode` nếu khác 0, đặt `EnumWindows.argtypes`), `far_cases` (kiểm `returncode` sau `daemon start`), `song-sau-khi-dong.py` (dọn `nha` và dừng `host`/`ping` trong `finally`), và đổi cột mục tiêu của A1 thành `M1` (để `M2` ở A2). Ca khoá lớp: truyền `--only khong_ton_tai` vào `dem-cua-so.py` phải trả mã khác 0; giả `GetConsoleWindow` trả `0` trong `CONSOLE_OF` phải đỏ (không in `"hidden"`).

### F05 — P3 — `tuan-thu-trinh-bay-dac-ta`
- **Chỗ trong đặc tả:** `IN/r1.md` §2 (bảng số đo), §4–§5 (đường dẫn công cụ), §7 (`nang_tran`), §8 (`ngoai_pham_vi`).
- **Cơ chế hỏng:** Bốn tiểu tiết hình thức nhỏ, không làm sai hành vi hay mất cổng:
  1. Dòng đầu của bảng §2 (`whoami` ba lần, lặp hai lượt) chỉ ghi ngày `25-12-2026` ở đoạn trên, thiếu giờ `HH:MMZ` (L5; hai dòng còn lại đều có `HH:MMZ`).
  2. §7 `nang_tran` đặt số đo `git diff --numstat` ở §6 ngay phía trên thay vì nhắc lại trong trường `can_cu` như `ADR-0053` mô tả (đếm tay `ban-thu.patch` cho 35 thêm / 3 bớt, cộng `bin/SHA256SUMS` 5/5 = đúng 40 thêm / 8 bớt).
  3. §8 `ngoai_pham_vi` viết *"Cài bản mới lên hai máy: việc riêng, hỏi chủ kho sau khi merge."* nhưng chưa gắn mã `(E4)` theo L7.
  4. §4 và §5 trỏ `ops/specs/dkmt-hostd-cua-so-nhay/{ban-thu.patch, dem-cua-so.py, song-sau-khi-dong.py}` ngoài `write_set` PR mã (đúng §12(c) nhánh sổ sách, nhưng nên ghi rõ đường lấy tệp nếu chưa ở `master`).
- **Bằng chứng:** `IN/r1.md` §2 (bảng số đo), §4, §5, §6, §7, §8; `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md:37`; `.claude/skills/soan-spec/SKILL.md` (L5, L7).
- **Đề xuất vá cả lớp:** Rà một lượt khi đóng băng bản sửa đổi nếu có (hoặc bản kế tiếp): bổ sung `HH:MMZ` cho dòng 1 bảng §2, dẫn `40+/8-` ngay trong `can_cu`, gắn `(E4)` ở §8, và ghi chú vị trí commit của `ops/specs/dkmt-hostd-cua-so-nhay/`. Không cần mở vòng review riêng chỉ vì F05.

---

## Đã kiểm và sạch

- **`bin-lech-nguon`:**
  - `scripts/build-release.sh` sinh đúng 4 tệp (`linux-x64/dkmt-router`, `windows-x64/dkmt-router.exe`, `windows-x64/dkmt-hostd.exe`, `SHA256SUMS`), khớp chính xác mục 4–7 của `write_set`.
  - `scripts/build-rust.sh --source-sha` băm mọi `.rs`/`.toml`/`.lock`/`.html` dưới `rust/` (loại `target/`), nên sửa `supervisor.rs` và `daemon.rs` buộc đổi `DKMT_BUILD_ID` và cả 4 tệp `bin/`.
  - `.github/workflows/dkmt-bin.yml` đã bắt sẵn `.agents/skills/dieu-khien-may-tinh/**` và chạy `build-release.sh --check` cùng `test_dkmt.py` trên cả `ubuntu-latest` và `windows-latest`; không cần sửa workflow.
  - `closed_port` (`test_dkmt.py:63`) và `wait_until` (`test_dkmt.py:82`) đều đã có trên nền `4646da79b9d5c237b530b7775c81a7268c7a5f09`; thứ tự `#1912 → #1913 → #1902 → #1907` khả thi.
- **Giải thích cờ `CreateProcessW` (§2 và §4):** Đúng hành vi Windows và tài liệu Microsoft: dùng chung `CREATE_NO_WINDOW` và `DETACHED_PROCESS` thì Windows bỏ qua `CREATE_NO_WINDOW` (tiến trình không có console); bỏ `DETACHED_PROCESS` thì `CREATE_NO_WINDOW` tạo một console ẩn mới (`conhost.exe` ẩn), tách khỏi console của cha nên đóng cửa sổ cha không gửi `CTRL_CLOSE_EVENT` tới `supervise`/`daemon`.
- **Quét các đường mở tiến trình con khác đã có cờ ẩn hoặc là tương tác:** `supervisor.rs:437` (`taskkill.exe`), `487` (`run_devtunnel_json`), `570` (`push_cloud_bundle`), `969` (`ensure_tunnel`), `config.rs:789` (`mint_token`), `ui.rs:582` (`run_host_command`) đều qua `osutil::run_with_timeout` (`osutil.rs:235`, có `CREATE_NO_WINDOW`); `supervisor.rs:1166` (`devtunnel host`) và `bridge.rs:668` (`node`) đều tự đặt `CREATE_NO_WINDOW`; `main.rs:186` (`delegate_ui`) là CLI tương tác; `ui.rs:990` (`ShellExecuteW`) chủ đích mở trình duyệt.
- **Không có mã dựa vào việc không có console:** Đọc toàn bộ `rust/dkmt-hostd/src/`, `rust/dkmt-router/src/` và `rust/common/` không thấy lời gọi `GetConsoleWindow`, `AllocConsole`, `AttachConsole`, `FreeConsole` hay `GetStdHandle`.
- **Đối chiếu con số trong đặc tả với mã nền:**
  - `ban-thu.patch` có 35 dòng thêm / 3 dòng bớt; cộng `bin/SHA256SUMS` 5 thêm / 5 bớt (2 dòng header `# build`/`# source` + 3 dòng hash tệp, giữ `# image`) = **40 thêm / 8 bớt**, khớp `r1.md` §6.
  - Số ca `hostd:` trên Windows: 12 nền + 1 mới = **13** (khớp `13/13` và `12/13`).
  - Số ca `daemon:far:` trên Linux (`os.name == "posix"`): **21** (khớp `21 ca daemon:far:`).
  - `review_class: sensitive` khớp `_tinh_lop_tu_write_set` / `_BANG_LOP` trong `ops/lease_publish.py` (mọi đường dẫn ngoài danh sách cho phép đều fail-closed về `sensitive`).
  - Các dòng trích dẫn `supervisor.rs:149`, `163`, `799`, `daemon.rs:308`, `bridge.rs:668` đều khớp từng dòng với clone.
- **Dòng khai và trần (`ADR-0053`, `ADR-0055`, `ADR-0069`, L1–L4):** Đủ ba dòng khai đầu tệp đúng mẫu, không thêm `ADR-0052`, không đặt ngân sách mềm, không chép số của `ADR-0069` Q2–Q4, giữ `nang_tran` cho trục kích thước tệp (`ADR-0053`, nằm ngoài bốn trục Q2 của `ADR-0069`), `pham_vi_e` đúng (`Không chạm E4, E5`), `hinh_dang_ke_thua: khong_ap_dung`. Mọi `muc_tieu` (M1–M4) đều chiếu vào `write_set`.
- **Tính cô lập khi chạy song song của hai ca mới:** Mỗi ca `daemon:far:hidden_console` và `hostd:hidden_console` có thư mục tạm và cổng/PID riêng; `FreeConsole()`/`AttachConsole()` chạy trong tiến trình Python con nên không ảnh hưởng console của `test_dkmt.py`.

## Không đo được

- Không tự tính `sha256` của `IN/r1.md` (`2db8f4a8…`) hay `IN/ban-thu.patch` (`e9c03e6a…`) vì không được chạy lệnh terminal.
- Không xác minh ba phép đo OID land của `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` (`git cat-file`, `git rev-list`).
- Không chạy lại `cargo build`/`test`, `scripts/build-release.sh --check`, `scripts/test_dkmt.py`, `dem-cua-so.py`, `song-sau-khi-dong.py`, hay `ops/lease_publish.py ai-dang-giu` (review chỉ đọc, không chạy terminal).
- Mọi số đo trong `IN/r1.md` (`whoami` 3/0, `dem-cua-so.py` 28/0 và 2/0, A2 `13/13` và `2/2` so với nền `12/13` và `0/2`, A3 đạt/đột biến đỏ hai lượt, Linux `bin:matches_its_sums` 1/1 và 21 ca `daemon:far:`, `ai-dang-giu` lúc `04:28Z`, `git diff --numstat` trên bản dựng có `bin/`) là lời khai của người soạn, chưa được reviewer đo lại.
- A3 trọn bộ cho `daemon`, hành vi khi đăng xuất Windows, hành vi khi mở từ Task Scheduler, và đếm cửa sổ trên CI Windows đều chưa có phép đo.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-cua-so-nhay",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "2db8f4a8ee3c03c25133540e5dd7cf8a66b039b877fbd28d0df21043f54623f2",
  "luc": "2026-12-25T04:36:36Z",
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
      "class_slug": "host-chet-theo-cua-so-cha",
      "muc": "P3"
    },
    {
      "id": "F03",
      "class_slug": "ke-thua-ong-xuat",
      "muc": "P3"
    },
    {
      "id": "F04",
      "class_slug": "ca-test-mat-rang",
      "muc": "P3"
    },
    {
      "id": "F05",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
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
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "ke-thua-ong-xuat",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "ca-test-mat-rang",
      "finding_ids": ["F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "bin-lech-nguon",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": ["F05"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: approve
