## Thông tin review (lượt 3 — đặc tả sơ bộ tại máy, chưa đóng băng)

- **Vai trò:** Reviewer độc lập, chỉ đọc (không sửa clone, không gọi mạng, không đọc bí mật/credentials, không chạy agent con, không chạy bộ nặng, không cấp lease).
- **Identity:** `provider: google_antigravity` · model: Gemini (họ `gemini`, bản Gemini Helium (High)) · `execution_surface: antigravity` · `transport: machine/local` (qua Google sub), độc lập với Executor Codex (`openai`).
- **Đối tượng:** review ĐẶC TẢ SƠ BỘ packet D lượt 3 (`ops/specs/ci-d-gate-sha-r1.md`, ID tạm, chưa có Issue D, chưa lease, PR/push chỉ là fixture). Không phải review mã sản phẩm và không phải băm cuối. Sau khi C merge, phải đo lại trên nền master mới, gắn Issue/đường dẫn/H1 thật và review độc lập lại trên đúng bytes cuối.
- **Mốc Git và băm (tự đo):**
  - `base` (`B`): `70b62c38b9b7f78fd896bdbb399b8a793f141885`
  - `reviewed_sha` (`T`): `b6b65c1b659c5029f82ecc3c2bbcef6e15792210`
  - `tree`: `a81ffb1c9bd2b78ed358e519fe8d6c266dd8ffbf`
  - `spec_sha256` (`ops/specs/ci-d-gate-sha-r1.md`): `f0333095254d9e1edbe999672157eadb5f50a2b2131f5804528943cde3df83fd` (17597 byte, 0 CRLF, 206 LF, kết thúc LF; khớp từng byte với bản `spec.md` trong thư mục prompt).
  - Khoảng cách `B..T`: 1 commit, `B` là tổ tiên của `T`, `0880408e1f24dc91027d0df2446ce6c5e166eb26` là tổ tiên của `B`.
  - Diff `B..T` (`git diff --check` rc=0, cả 5 tệp mode `100644`, 0 CRLF, kết thúc LF):
    - `ops/specs/ci-d-gate-sha-r1.md` (+206)
    - `ops/specs/ci-d-gate-sha/review/dac-ta-1/VERDICT.md` (+106)
    - `ops/specs/ci-d-gate-sha/review/dac-ta-2/VERDICT.md` (+84)
    - `ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-1.json` (+84)
    - `ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-2.json` (+93)
  - `worktree`: sạch trước và sau khi kiểm (`## HEAD (no branch)`).

## Phân loại Windows theo đúng thứ tự `ADR-0060` M3

Áp cho **diff hiện tại** (`70b62c38b9b7f78fd896bdbb399b8a793f141885..b6b65c1b659c5029f82ecc3c2bbcef6e15792210`):
1. Làn lưu trữ (M8): **không khớp** (M8 chỉ gồm `ops/reviews/**` và `ops/land/**`, không gồm `ops/specs/**`).
2. `required`: **không khớp** (diff không chạm `*.ps1`, `*.cmd`, `*.bat`, `*.sh`, `scripts/deploy-*`, `.claude/dev/**`, `.github/workflows/**`; không thêm/sửa dòng mã trong `*.py`/`*.ps1`/`*.sh`/`*.yml`; đặc tả không khai `windows: required`).
3. `not_required`: **khớp — dừng ở bước 3** (mọi tệp của diff nằm trong `ops/specs/**` và không phải `*.py`, `*.ps1`, `*.sh`, `*.cmd`, `*.bat`).

- **Chốt Windows cho diff hiện tại:** `not_required`.
- Lưu ý cho **packet mã D tương lai** (`write_set`: `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`): theo đúng thứ tự M3, bước 1 không khớp, **bước 2 khớp** (chạm `.claude/dev/**`) ⇒ `required` (nếu miễn phải có lời miễn hợp lệ neo đúng SHA theo `ADR-0060`).

## Tách nguồn bằng chứng: tự đo vs đọc log vs chưa đo được

- **Tự đo (chỉ đọc trên clone review, Python 3.13.1 Windows):**
  - Kiểm `HEAD`, `tree`, `status`, `diff --name-status`, `diff --stat`, `diff --check` (rc=0), `diff-tree` (mode `100644`), EOL, `spec_sha256` khớp, đối chiếu byte với `spec.md` (`diff --no-index` rc=0).
  - Kiểm 3 phép đo OID trên `B`: `ADR-0055` (`d2e3052d479d140b7e7b91df41ec4914fab7d544`) `at=0 parent=128 first_parent=True`; `ADR-0053` (`8ab100793df9831505f495543a74044b91c2c9ab`) `at=0 parent=128 first_parent=True`; có dòng `tran_dung_som: ADR-0069`; không có `dieu_kien_merge:` (mặc định `ADR-0060` theo `ADR-0062` N1).
  - `packet_loop.py adr-song --root .` ⇒ rc=0 (72 ADR trên đĩa, 72 dòng §20, tha thiếu trạng thái `['0016']`).
  - `packet_loop.py doctrine-scan --root .` ⇒ rc=0 (21 tệp, 0 chỗ chép doctrine).
  - `packet_loop.py kiem-verdict ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-1.json` ⇒ rc=0 (`HỢP LỆ`).
  - `packet_loop.py kiem-verdict ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-2.json --truoc ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-1.json` ⇒ rc=0 (`HỢP LỆ`).
  - Kiểm `build_parser()`: `doc-gate` chưa có (`False`); `SHA_RE = ^[0-9a-f]{40}\Z`; `RC_GATE = 12`.
  - Đối chiếu hai ảnh JSON rút gọn trong thư mục prompt:
    - `b9152e287672a1326e71cbe0cb0d5675f25283bb.json`: `total_count=4`, `len=4`, `uniq=4`, gate `52280595081`, `run_attempt=1`, `head_branch='agent/wp2096-r1-g1-codex'`, `completed / success`, đủ 10 trường trên mọi bản ghi.
    - `fdc876c4e25f2018ad2d054db950a2f674f50a1e.json`: `total_count=10`, `len=10`, `uniq=10`, gate `52290008794`, `run_attempt=1`, `head_branch='master'`, `completed / success`, đủ 10 trường trên mọi bản ghi.
  - Phép thử audit hook độc lập trên Windows Python 3.13.1:
    - **Thời điểm gắn hook:** lúc nạp `packet_loop` phát sinh `('socket.gethostname', None)` và `('subprocess.Popen', ...)`; sau khi nạp xong, `main(['where'])` phát sinh `[]`.
    - **Đường chỉ đọc (chống dương tính giả):** `Path.read_bytes()` phát sinh `('open', 'r', 32896)` với `32896 = O_BINARY (32768) | O_NOINHERIT (128)`, không mang cờ ghi/tạo/nối/cắt ngắn (`O_WRONLY=1`, `O_RDWR=2`, `O_APPEND=8`, `O_CREAT=256`, `O_TRUNC=512`).
    - **Sự kiện process/socket/write trong danh sách `A4`:** `open` (`w`/`a`/`x`/`r+`) → `('open', mode, flags)`; `os.open(O_CREAT|O_WRONLY)` → `('open', None, flags)` (`mode` là `None`); `Path.write_text` → `('open', 'w', flags)`; `os.mkdir`/`os.makedirs` → `os.mkdir`; `os.remove`/`os.unlink`/`Path.unlink` → `os.remove`; `os.rename`/`os.replace` → `os.rename`; `os.truncate` → `os.truncate`; `subprocess.run` → `subprocess.Popen`; `os.system` → `os.system`; `os.popen` → `open('r')` + `subprocess.Popen`; `socket.socket()` → `socket.__new__`; `socket.getaddrinfo` → `socket.getaddrinfo`; `socket.gethostname` → `socket.gethostname`.
    - **Sự kiện ghi/biến đổi tệp NGOÀI danh sách `A4`:** `os.rmdir` → `os.rmdir`, `os.link` → `os.link`, `os.symlink` → `os.symlink`, `os.chmod` → `os.chmod`, `os.utime` → `os.utime`, `os.startfile` (Windows) → `os.startfile` (đều là tên sự kiện riêng, không gom vào danh sách đã nêu ở `A4`).
  - Đối chiếu trực tiếp `ops/specs/ci-d-gate-sha-r1.md`, `ops/specs/ci-d-gate-sha/review/dac-ta-1/VERDICT.md`, `ops/specs/ci-d-gate-sha/review/dac-ta-2/VERDICT.md`, `ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-1.json`, `ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-2.json`, `docs/THE_VONG_VA_REVIEW.md`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`, `docs/adr/0068-bat-bien-protocol-va-review-theo-lop.md`, `docs/PROTOCOL_DA_PHIEN.md` (§8), `.claude/dev/packet_loop.py` (`_doc_json`, `_trang_du`), `.claude/dev/packet_loop_test.py` (`_kich_ban_in`, `_lenh_con_tu_parser`, `LENH_KHONG_CO_STDOUT`, `LENH_STDOUT_JSON_ASCII`).
- **Đọc log (thư mục prompt):**
  - `base.log`: `70b62c38b9b7f78fd896bdbb399b8a793f141885`, Python 3.12.14, hai mẫu JSON `4`/`52280595081` và `10`/`52290008794`, `doc-gate rc 2 invalid choice`.
  - `verify.log`: `b6b65c1b659c5029f82ecc3c2bbcef6e15792210`, tree `a81ffb1c9bd2b78ed358e519fe8d6c266dd8ffbf`, Python 3.12.14, `diff rc=0`, `where rc=0 events []`, `controls 8`, `doctrine-scan` sạch (21 tệp), `adr-song` sạch (72/72), `kiem-verdict dac_ta-2` hợp lệ, `all rc=0`.
  - `check_F6.py`: phép thử riêng của điều phối, chỉ kiểm `main(['where'])` và 8 đối chứng cơ bản.
- **Chưa đo được:**
  - Commit lượt 2 (`2bed6b70c072c3c71e25469a9ec6bd37c4beea29`) không có object trong clone review nên không diff trực tiếp bytes lượt 2 vs lượt 3 (chỉ đối chiếu qua `dac-ta-2/VERDICT.md` và `dac_ta-2.json`).
  - Lệnh `doc-gate` chưa tồn tại nên hành vi audit hook khi chạy `main(['doc-gate', ...])` chưa đo được.
  - Issue `#1967`, PR `#2104`, nguồn gốc online của hai ảnh Actions, phụ thuộc `wp2097` (C), số dòng thực, `ruff`, đột biến, `selftest`, CI (`not_run` theo phạm vi lượt review đặc tả này).

## ĐỐI CHIẾU LƯỢT TRƯỚC (`dac-ta-2` → `dac-ta-3`)

Theo `ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-2.json`, các lớp `F1`–`F5` đã `dong` từ lượt 2 (`ĐÃ VÁ THẬT`); finding duy nhất còn mở từ lượt trước là `F6` (`P3`).

| ID | `class_slug` | Mức lượt 2 | Nhãn | Bằng chứng tự đo |
|---|---|---|---|---|
| F6 | `audit-hook-and-write-isolation-precision` | P3 | `VÁ HỜ` | **Đã khắc phục phần lớn ở `ops/specs/ci-d-gate-sha-r1.md` dòng 175–182 (`A4`):** (1) chốt rõ gắn hook **sau** khi nạp mô-đun và ngay **trước** `main()`, có đối chứng trước khi nạp chỉ để phát hiện nhiễu — đã tái xác nhận trên Windows Python 3.13.1 (`import` phát sinh `socket.gethostname` và `subprocess.Popen`, `main(['where'])` phát sinh `[]`, `Path.read_bytes()` chỉ mang cờ đọc `32896`); (2) nêu đủ họ `subprocess.*`, `socket.*`, `os.system`, `os.popen`, `os.exec*`, `os.posix_spawn`, `os.fork` (kèm mệnh đề API phát sự kiện qua tên khác); (3) nêu `open` (mode/flags ghi, tạo, nối, cắt ngắn kể cả `os.open`), `os.mkdir`, `os.remove`, `os.unlink`, `os.rename`, `os.replace`, `os.truncate`, kiểm đường dẫn ngoài `cwd`/`state-dir` kể cả ghi rồi xóa, ghi sự kiện trước khi chặn, có đối chứng dương/âm, không coi hook là sandbox và phát hiện dù nuốt ngoại lệ. **Còn hở mức P3 nên chưa đóng:** (a) nhóm biến đổi hệ tệp liệt kê chưa có `os.rmdir`, `os.link`, `os.symlink`, `os.chmod`, `os.utime` (và `os.startfile` trên Windows) — tự đo xác nhận mỗi hàm phát tên sự kiện riêng ngoài danh sách; (b) với `open`, `os.open` phát `(path, None, flags)` (`mode=None`), nên cần ghi rõ kiểm `isinstance(flags, int)` và xét `mode` (`wax+`) hoặc `flags` để tránh `TypeError` như cách `check_F6.py` gọi thẳng `args[2] & ...` mà không kiểm kiểu hay xét `mode`; (c) phép thử `check_F6.py` của điều phối mới chạy `main(['where'])`, chưa phủ `os.popen`, `os.unlink`, `os.replace` và các sự kiện nêu ở (a), và chưa đo được trên `main(['doc-gate', ...])` vì chưa có mã. |

## Findings mới (quét cả lớp)

Không phát sinh finding `P0`, `P1`, `P2` hay lớp mới nào ngoài phạm vi `audit-hook-and-write-isolation-precision` (`F6`, giữ `P3` mở để hoàn thiện khi cập nhật bản đặc tả thật sau C và khi có bằng chứng chạy thật trên `doc-gate`).

Ghi chú tham chiếu thêm (không mở finding mới): ở `check_F6.py` (không thuộc diff kho), nên bổ sung kiểm `isinstance(args[2], int)`, nhánh kiểm `mode`, và thêm đối chứng `os.popen`/`os.rmdir`/`os.link`/`os.symlink`/`os.chmod`/`os.utime` khi chuyển thành fixture kiểm thử thật trong packet mã D.

## Bảng lớp (`ADR-0068` Q1)

| `class_slug` | Finding ID | Mức cao nhất còn mở | Trạng thái | Tóm tắt lớp |
|---|---|---:|---|---|
| `codepage-matrix-coverage` | F1 | — | `dong` | Đã đóng từ `dac-ta-2`: đăng ký `doc-gate` trong `_kich_ban_in()` ở `cp1252` và `cp1258`, cấm đưa vào danh sách miễn trừ WP1174 |
| `spec-contract-ambiguity` | F2 | — | `dong` | Đã đóng từ `dac-ta-2`: `head_branch` (`push`), mơ hồ `path`/`name`, hợp đồng `stderr`/digest, ranh giới `rc=2` và `allow_abbrev=False` |
| `spec-write-set-fixture-gap` | F3 | — | `dong` | Đã đóng từ `dac-ta-2`: nhúng fixture rút gọn vào `.claude/dev/packet_loop_test.py` khớp `write_set` |
| `acceptance-criteria-coverage-gap` | F4 | — | `dong` | Đã đóng từ `dac-ta-2`: đủ ca dương/âm, chống lùi và đột biến cho `A1`, `A3`, `A4` cùng kiểm tĩnh K2 |
| `waiver-and-example-hygiene` | F5 | — | `dong` | Đã đóng từ `dac-ta-2`: diễn đạt miễn neo SHA theo điều kiện, `trap`/`rc` trong ví dụ bash, bỏ lặp số trần `ADR-0053` |
| `audit-hook-and-write-isolation-precision` | F6 | P3 | `mo` | Thời điểm bật hook, process/socket/write chính và chống dương tính giả đã rõ; còn thiếu `os.rmdir`/`os.link`/`os.symlink`/`os.chmod`/`os.utime`/`os.startfile`, điều kiện kiểu `mode`/`flags` của `open` và bằng chứng chạy trên `doc-gate` |

## Tổng kết mức độ mở

- `P0`: 0 · `P1`: 0 · `P2`: 0 · `P3`: 1 (`F6`, `mo`).
- Theo `ADR-0060` M1 (approve khi 0 `P0`, `P1`, `P2` mở), bản **đặc tả sơ bộ tại máy** `b6b65c1b659c5029f82ecc3c2bbcef6e15792210` (`spec_sha256=f0333095254d9e1edbe999672157eadb5f50a2b2131f5804528943cde3df83fd`) đạt ở lượt 3; `F6` (`P3`) vẫn giữ `mo` để đóng có bằng chứng hoặc ghi nhận miễn hợp lệ theo `ADR-0060` M1 khi hoàn thiện bản thật sau khi C merge. Kết luận này không cấp lease, không dùng thay review độc lập trên SHA/băm cuối sau C.

KET_LUAN: approve
