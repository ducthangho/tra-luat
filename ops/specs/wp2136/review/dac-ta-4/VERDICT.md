## Thông tin review và các mốc tôi tự đo

- **Vai trò:** reviewer độc lập, chỉ đọc. Danh tính: `provider: claude`, `model_family: anthropic`, Opus 5.5. Phiên mới, không gọi mạng, không đọc bí mật, không chạy selftest hay bộ test nặng.
- **Các mốc đều khớp với đề bài:**
  - `HEAD` = `eef99952e44815d01380eced28f8aa1cdd4b7a06`; `tree` = `9d521cfcf1468b700aa1db15433ca28cf1a3c2f0`; commit cha là `B` = `dbc536787ff2b379b513cbe2e358e7d3b5f20bd3`.
  - `git status --porcelain` rỗng, cả trước và sau khi kiểm.
  - `git diff --check B T` ra rc=0. Diff gồm 7 tệp (+725 dòng), đều mode `100644`, tất cả nằm trong `ops/specs/**` (một tệp `.md` đặc tả, ba `VERDICT.md`, ba `.json`).
  - EOL đo trên byte của blob: 0 ký tự CR, kết thúc bằng LF, không có BOM, ở cả 7 tệp.
  - `sha256(ops/specs/wp2136-r1.md)` = `7100b0b7581783d89aeef240c0347068fe27d6b6ccbfa28bd3f58e8a98ae5867`. Kết quả khớp trên cả bản làm việc lẫn blob tại `T`.
- **Kết quả các cổng:**
  - `adr-song`: rc=0, 72 ADR trên đĩa khớp 72 dòng §20, chỉ tha `0016` thiếu trạng thái.
  - `doctrine-scan`: rc=0, quét 21 tệp, không chỗ nào chép doctrine.
  - `kiem-verdict` cho chuỗi ba lượt trước: `dac_ta-1` rc=0 (changes_requested), `dac_ta-2 --truoc dac_ta-1` rc=0 (approve), `dac_ta-3 --truoc dac_ta-2` rc=0 (approve).
- **Phần đầu đặc tả:**
  - H1 là `# wp2136 r1 — Đọc kết luận của đúng lượt gate trên head SHA`, và tệp có đúng một H1.
  - Có dòng `tran_dung_som: ADR-0069` đứng riêng, đúng Q1 của ADR-0069.
  - Không có `dieu_kien_merge:`.
  - Không lặp số trần của ADR-0053: grep `450|6 tệp|sáu tệp|300 dòng|≤` ra 0 kết quả.
- **Ba phép đo OID:** clone không shallow. Phép đo thứ 3 chạy trên `origin/master` cache cục bộ (`19a0f30`) vì không được fetch.

  | Dòng khai | `cat-file -e L:adr` | `cat-file -e L^1:adr` | first-parent `origin/master` (cache) | first-parent `T` |
  |---|---|---|---|---|
  | `ADR-0055@d2e3052…` (merge PR #926) | 0 | 128 | có | có |
  | `ADR-0053@8ab1007…` (merge PR #791) | 0 | 128 | có | có |

- **Lời khai nền của đặc tả mà tôi đo lại được:** `git diff dbc5367 19a0f30` trên `packet_loop.py` và `packet_loop_test.py` ra 0 dòng. `dbc5367` là tổ tiên của `19a0f30`.
- **Các helper đặc tả viện dẫn đều có trong mã nền:** `_doc_json` (chặn khóa trùng và NaN/Infinity, trả SHA-256 của byte gốc), `_trang_du` (dùng `type(...) is int`, so trùng `id` bằng `json.dumps(sort_keys=True)`), `_kiem_ci` (chọn `max(id)`), `RC_GATE = 12`, `_die` (chỉ ghi stderr), `_1174_MUTATORS`, `_kich_ban_in` có `buoc`, và lệnh `where`.
- **Ước lượng kích thước:** 115 + 290 = 405 dòng thêm trên 2 tệp, nằm trong cặp trần `sensitive` của ADR-0053 khi dòng khai hợp lệ.

## Phân loại Windows theo đúng thứ tự `ADR-0060` M3

1. Làn lưu trữ: không khớp, vì diff chỉ chạm `ops/specs/**`.
2. `required`: không khớp. Diff không chạm `*.ps1/*.cmd/*.bat/*.sh`, `scripts/deploy-*`, `.claude/dev/**` hay `.github/workflows/**`, không sửa dòng mã nào trong `*.py/*.ps1/*.sh/*.yml`, và đặc tả không khai `windows: required`.
3. `not_required`: **khớp, dừng ở đây.** Mọi tệp nằm trong `ops/specs/**` và không có tệp `*.py/*.ps1/*.sh/*.cmd/*.bat`.

- **Diff hiện tại: `not_required`.**
- **Packet mã D sau này** (write set `.claude/dev/**`) sẽ khớp từ bước 2, tức `required`, trừ khi có lời miễn hợp lệ neo đúng SHA.

## Tách nguồn bằng chứng

- **Tôi tự đo:** mọi mốc ở trên. Ngoài ra tôi chạy một probe audit hook trong thư mục tạm ngoài clone, trên Windows Python 3.12.10:

  | Lời gọi | Sự kiện audit thực tế |
  |---|---|
  | `open('w')` | `open` |
  | `os.open(O_RDONLY)` | `open` |
  | `os.unlink` | **`os.remove`** |
  | `os.replace` | **`os.rename`** |
  | `os.popen` | **`subprocess.Popen`** (cùng `_winapi.CreateProcess`, `_winapi.CreatePipe`, `open`) |
  | `os.spawnv` | **chỉ `os.spawn`**, không có sự kiện `subprocess.*` nào |
  | `os.startfile` | `os.startfile`, `os.startfile/2` |
  | `os.chmod` | `os.chmod` |
  | `shutil.rmtree` | `os.remove`, `os.rmdir`, `shutil.rmtree` |
  | `sqlite3.connect` | `sqlite3.connect` |

- **Tôi chỉ đọc từ log hoặc tài liệu, không đo lại:**
  - `dac-ta-3/VERDICT.md`. Trong đó có ghi bản lượt 3 "kèm mệnh đề API phát sự kiện qua tên khác".
  - Các con số trong đặc tả: hai mẫu Actions (6 run và 12 run, run `52387476232` và `52410162222`), "19/19 đối chứng dương", và nhiễu ở pha import.
- **Chưa đo được:**
  - Byte của đặc tả lượt 3: blob `f0333…` không có trong clone, nên tôi không diff r3 với r4 trực tiếp được.
  - Nội dung Issue #2136 và lời miễn "mục 0" của comment `8143879438`.
  - Lời khai `NGƯỜI_GIỮ 0` trên `refs/heads/*`, vì không fetch được.
  - Phép đo first-parent trên một ref vừa fetch.
  - Hành vi audit hook trên Linux.
  - Mọi thứ thuộc `main(['doc-gate', …])`, vì lệnh này chưa tồn tại.

## ĐỐI CHIẾU LƯỢT TRƯỚC (dac-ta-3 → dac-ta-4)

| ID | `class_slug` | Mức lượt 3 | Nhãn | Bằng chứng tự đo |
|---|---|---|---|---|
| F1–F5 | (đã `dong` từ lượt 2) | — | `ĐÃ VÁ THẬT` (giữ nguyên) | Các nội dung đã đóng vẫn còn ở T. F1: dòng 186–187. F2: dòng 75–98 và 107–122. F3: dòng 147–148 cùng write set 2 tệp. F4: dòng 146–163 và 172–183. F5: dòng 56–63, cộng việc không lặp số trần. Không có thoái lui. |
| F6 | `audit-hook-and-write-isolation-precision` | P3 | **`VÁ SINH LỖI MỚI`** | Cả ba phần còn hở ở lượt 3 đều đã có trong văn bản. (a) Dòng 199 có `os.rmdir`, `os.link`, `os.symlink`, `os.chmod`, `os.utime`; dòng 195 có `os.startfile` kèm `hasattr`. (b) Dòng 196–198 có `isinstance(mode, str)` chứa `wax+`, `isinstance(flags, int)` với tập bit, và xử lý `mode=None`. (c) Dòng 202–212 tách bằng chứng `where` khỏi nghĩa vụ trên `doc-gate`, và dòng 230 ghi phần chưa đo được. Hook gắn sau import và trước `main()`, tách nhiễu import (190–191), không coi là sandbox (192), ghi `seen` trước khi chặn (200), chụp thư mục thứ ba kèm ca ghi rồi xóa (189, 201). **Nhưng bản vá viết lại danh sách thành "tên chính xác"** và vì thế đưa vào ba tên sự kiện mà CPython không bao giờ phát (xem F7). Theo PROTOCOL §8.3 dòng 1026, lớp chưa đóng được khi còn biểu hiện cùng cơ chế do chính bản vá sinh ra. |

## Findings mới (đã quét cả lớp)

**F7 · `audit-hook-and-write-isolation-precision` · P3**
- **Vị trí:** dòng 194–199 và 173.
- **Vấn đề:** đặc tả liệt kê `os.popen`, `os.unlink`, `os.replace` như "tên chính xác" của sự kiện audit. Đo thực tế thì `os.unlink` phát `os.remove`, `os.replace` phát `os.rename`, `os.popen` phát `subprocess.Popen`. Ba tên này không bao giờ khớp sự kiện nào.
  - Mức độ phủ của hook vẫn đủ, vì ba lời gọi đó vẫn bị bắt qua tên gốc.
  - Hệ quả là dòng 173 ("mỗi nhóm phải có đột biến bỏ từng chốt, mỗi đột biến phải bị đúng kiểm tương ứng bắt") **không thể thỏa** với ba tên này: bỏ chúng khỏi hook thì kiểm vẫn xanh, tức là đột biến tương đương.
- **Phần quét cả lớp bổ sung:** packet D là Windows `required`, và đặc tả đã ghi riêng `os.startfile` cho Windows, nhưng lại không có tiền tố `os.spawn`. Đo được: `os.spawnv` chỉ phát `os.spawn`, nên lọt qua mọi tiền tố đã liệt kê. Các thay đổi siêu dữ liệu như `os.chown` và `os.setxattr` cũng nằm ngoài danh sách, và ảnh chụp "cây và byte" không thấy được chúng.
- **Hướng sửa:** ghi rõ `os.unlink`, `os.replace`, `os.popen` là API được bắt qua tên gốc (`os.remove`, `os.rename`, `subprocess.Popen`), không phải tên sự kiện. Thêm `os.spawn`, `os.chown`, `os.chflags`, `os.setxattr`, `os.removexattr`, `os.mkfifo`, `os.mknod`, hoặc tự khai rõ là danh sách không đầy đủ. Ghi rằng đột biến bỏ chốt chỉ áp cho tên có phát sự kiện thật.

**Ghi chú, không mở finding:** khi `_trang_du` gặp `id` trùng mà khác nội dung, thông báo hiện tại là `"{nhan}: id … mang hai nội dung"` và không chứa `KHÔNG ĐO ĐƯỢC`. Bảng đầu ra yêu cầu có chuỗi đó, và đặc tả cấm nới helper chung. Hai yêu cầu vẫn thỏa được cùng lúc nếu bên thi công truyền `nhan` bắt đầu bằng `KHÔNG ĐO ĐƯỢC`. Nên ghi cách này cho executor.

Tôi không thấy finding P0, P1 hay P2 nào về hợp đồng `doc-gate`, `write_set`, `nghiem_thu`, `Giới hạn` hay việc đổi vai.

## Bảng lớp (`ADR-0068` Q1)

| `class_slug` | Finding ID | Mức cao nhất còn mở | Trạng thái | Tóm tắt |
|---|---|---:|---|---|
| `codepage-matrix-coverage` | F1 | — | `dong` | `doc-gate` có trong `_kich_ban_in` ở cp1252 và cp1258, không vào danh sách miễn trừ |
| `spec-contract-ambiguity` | F2 | — | `dong` | Đã chốt `head_branch`, mơ hồ path/name, rc, `allow_abbrev` |
| `spec-write-set-fixture-gap` | F3 | — | `dong` | Fixture nhúng vào `packet_loop_test.py` |
| `acceptance-criteria-coverage-gap` | F4 | — | `dong` | A1–A4 và phần bổ sung đủ ca âm, dương và đột biến |
| `waiver-and-example-hygiene` | F5 | — | `dong` | Lời miễn neo theo SHA, ví dụ có trap/rc, không lặp số trần |
| `audit-hook-and-write-isolation-precision` | F6, F7 | P3 | `mo` | Các phần hở của F6 đã phủ. Còn tên sự kiện không tồn tại (`os.unlink`/`os.replace`/`os.popen`), đột biến tương đương, thiếu `os.spawn` (Windows) và thiếu nhóm sự kiện siêu dữ liệu |

## Tổng kết mức độ mở

- P0: 0, P1: 0, P2: 0, P3: 1 lớp mở (F6 chuyển thành `VÁ SINH LỖI MỚI`, F7 mới, cùng lớp).
- Theo ADR-0060 M1, đặc tả đạt điều kiện approve vì không còn P0, P1, P2 mở. Lớp F6/F7 vẫn để `mo`, cần vá ở revision sau hoặc xử lý theo luật P3 của M1 và ADR-0067.
- Kết luận này không đóng băng đặc tả, không cấp lease và không thay việc chủ kho duyệt băm (E5).
- Tôi không sửa tệp nào trong clone. Probe nằm ở `/tmp/f6probe/p.py`, ngoài clone; lệnh xóa của tôi bị từ chối nên tệp vẫn còn đó.

KET_LUAN: approve
