## Thông tin review (lượt 2 — đặc tả sơ bộ tại máy, chưa đóng băng)

- **Vai trò:** Reviewer độc lập, phiên mới, chỉ đọc (không sửa clone, không mạng, không gọi agent, không đọc bí mật, không chạy selftest/bộ nặng).
- **Identity:** `provider: google_antigravity` · model: Gemini (họ `gemini`, bản Gemini Helium (High)) · `execution_surface: antigravity` · `transport: machine/local`.
- **Đối tượng:** review ĐẶC TẢ SƠ BỘ packet D lần 2 (`ci-d-gate-sha` r1 — ID tạm, chưa có số Issue D, chưa lease, không coi là hợp đồng sẵn sàng cấp lease). Không phải review mã. Sau khi C merge, phải đo lại trên nền master mới, gắn Issue/đường dẫn/H1 thật và review độc lập lại trên đúng bytes cuối.
- **Mốc Git và băm (tự đo):**
  - `base`: `0880408e1f24dc91027d0df2446ce6c5e166eb26`
  - `reviewed_sha`: `2bed6b70c072c3c71e25469a9ec6bd37c4beea29`
  - `tree`: `61b2733be5f7353690e30135277730a6364e6601`
  - `spec_sha256` (`ops/specs/ci-d-gate-sha-r1.md`): `4b1e5171cc82f8d060d11c8b92d1c544d1ee448b1448755ba346acb5670b6dcb` (16252 byte, 0 CRLF, 193 LF, kết thúc LF — khớp yêu cầu).
  - Các tệp trong diff `0880408e1f24dc91027d0df2446ce6c5e166eb26..2bed6b70c072c3c71e25469a9ec6bd37c4beea29` (đều mode `100644`, 0 CRLF, kết thúc LF, `git diff --check` rc=0):
    - `ops/specs/ci-d-gate-sha-r1.md` (+193 dòng)
    - `ops/specs/ci-d-gate-sha/review/dac-ta-1/VERDICT.md` (+106 dòng, `reviewed_sha` lượt 1: `d024527e6ff37e3333fc07aafa8e8b6dd3da5f72`)
    - `ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-1.json` (+84 dòng)
  - `spec_sha256` lượt 1 tại `d024527e6ff37e3333fc07aafa8e8b6dd3da5f72:ops/specs/ci-d-gate-sha-r1.md`: `f65ee5f26cc1b6067cd011b34862e88dd850116f906e24aeacee8c8087cf7f6f` (khớp `doi_tuong` trong `dac_ta-1.json`).
  - `worktree`: sạch (`## HEAD (no branch)`).

## Phân loại Windows theo đúng thứ tự `ADR-0060` M3

Áp cho **diff hiện tại** (`0880408e1f24dc91027d0df2446ce6c5e166eb26..2bed6b70c072c3c71e25469a9ec6bd37c4beea29`):
1. Làn lưu trữ (M8): **không khớp** (M8 chỉ gồm `ops/reviews/**` và `ops/land/**`, không gồm `ops/specs/**`).
2. `required`: **không khớp** (diff không chạm `*.ps1`, `*.cmd`, `*.bat`, `*.sh`, `scripts/deploy-*`, `.claude/dev/**`, `.github/workflows/**`; không thêm/sửa dòng chứa từ khoá trong tệp mã `*.py`/`*.ps1`/`*.sh`/`*.yml`; đặc tả không khai `windows: required`).
3. `not_required`: **khớp — dừng ở bước 3** (mọi tệp của diff là `*.md` hoặc nằm trong `ops/specs/**` và không phải `*.py`, `*.ps1`, `*.sh`, `*.cmd`, `*.bat`).

- **Chốt Windows cho diff hiện tại:** `not_required`.
- Lưu ý cho **packet mã D tương lai** (`write_set`: `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`): theo đúng thứ tự M3, bước 1 không khớp, **bước 2 khớp** (chạm `.claude/dev/**`) ⇒ `required` (nếu miễn phải có lời miễn hợp lệ neo đúng SHA head theo `ADR-0060`).

## Tách nguồn bằng chứng: tự đo vs đọc log vs chưa đo được

- **Tự đo (chỉ đọc trên clone review):**
  - Kiểm `HEAD`, `tree`, `git status`, `git diff --stat`, `git diff --check` (rc=0), `git ls-tree`, EOL và SHA-256 của cả r1 lượt 1 (`d024527e...`) lẫn r1 lượt 2 (`2bed6b70...`).
  - `python .claude/dev/packet_loop.py adr-song --root .` ⇒ rc=0 (71/71 khớp, tha thiếu trạng thái `['0016']`).
  - `python .claude/dev/packet_loop.py doctrine-scan --root .` ⇒ rc=0 (21 tệp, 0 chỗ chép doctrine).
  - `python .claude/dev/packet_loop.py kiem-verdict ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-1.json` ⇒ rc=0 (`kiem-verdict HỢP LỆ: ci-d-gate-sha dac_ta-1 ket_luan=changes_requested`).
  - Kiểm 3 phép đo OID land của `ADR-0055` (`d2e3052d479d140b7e7b91df41ec4914fab7d544`) và `ADR-0053` (`8ab100793df9831505f495543a74044b91c2c9ab`) trên nền `0880408e1f24dc91027d0df2446ce6c5e166eb26`: cả hai đều `at=0`, `parent=128`, `first_parent=True`; dòng `tran_dung_som: ADR-0069` đứng riêng đầu tệp; không có `dieu_kien_merge:` (mặc định `ADR-0060` theo `ADR-0062` N1).
  - Chạy thử `doc-gate` trên nền ⇒ rc=2 (`invalid choice: 'doc-gate'`).
  - Chạy thử hợp đồng `argparse` (subparser `allow_abbrev=False`, `action="append"` trộn `=` và tách token, `--sta` gốc vẫn hoạt động, `--he` bị bác rc=2, `--workflow-runs -`/`=-`/`""` được bắt trước đọc, giá trị `/tmp/--head.json` không bị hiểu thành cờ, `-x` rc=2, `--help` rc=0).
  - Đo audit hook khi nạp `.claude/dev/packet_loop.py` vs gọi `main(['where'])`: lúc nạp mô-đun có phát sinh `('socket.gethostname', ())` và `('subprocess.Popen', ...)` từ khởi tạo thư viện chuẩn; sau khi nạp xong, `main(['where'])` phát sinh `[]` (0 sự kiện `subprocess`/`socket`).
  - Đối chiếu trực tiếp `ops/specs/ci-d-gate-sha-r1.md`, `ops/specs/ci-d-gate-sha/review/dac-ta-1/VERDICT.md`, `ops/specs/ci-d-gate-sha/review/verdict_lop/dac_ta-1.json`, `docs/THE_VONG_VA_REVIEW.md`, `docs/PROTOCOL_DA_PHIEN.md` (§8, §8.3, §12), `docs/adr/0053`, `0060`, `0068`, `.claude/dev/packet_loop.py` (`_cung_hoa_stdout`, `_cam_khoa_trung`, `_cam_hang_ngoai_json`, `_doc_json`, `_trang_du`, `cmd_kiem_gate`, `_kiem_ci`, `cmd_kiem_merge`, `_1174_MUTATORS`, `cmd_kiem_verdict`, `build_parser`, `main`, `SHA_RE`), `.claude/dev/packet_loop_test.py` (`run`, `LENH_KHONG_CO_STDOUT`, `LENH_STDOUT_JSON_ASCII`, `_lenh_con_tu_parser`, `_kich_ban_in`, `CASES`, `MUTANTS`), `ops/ci_duong_nhanh.py` (`PHU_THUOC_PACKET_LOOP`).
- **Đọc log (`log.txt` đi kèm prompt):**
  - Hai mốc 2026-12-28T11:41:22Z (trên `d024527e...`) và 2026-12-28T13:54:08Z (trên `2bed6b70...`): Python 3.12.14 Linux, `git diff --check B HEAD` rc=0, `adr-song` rc=0 71/71, `doctrine-scan` rc=0 21 files, `kiem-verdict dac_ta-1` rc=0, không chạy selftest.
- **Chưa đo được:**
  - Issue `#1967`, PR `#2104`, run `52280595081`, phụ thuộc `wp2097` (C) và thay đổi của C trên hai tệp cùng write set.
  - Ảnh thật `actions/runs` từ GitHub API cho cả `pull_request` lẫn `push`.
  - Mã triển khai T, số dòng thực, đột biến, `ruff`, `selftest`, CI (`not_run` theo phạm vi lượt review đặc tả này).

## ĐỐI CHIẾU LƯỢT TRƯỚC (`dac-ta-1` → `dac-ta-2`)

| ID | `class_slug` | Mức lượt 1 | Nhãn | Bằng chứng tự đo |
|---|---|---|---|---|
| F1 | `codepage-matrix-coverage` | P2 | `ĐÃ VÁ THẬT` | `ops/specs/ci-d-gate-sha-r1.md` dòng 45 (`muc_tieu` #2) và dòng 172–174 (`A4`) đã yêu cầu thêm `doc-gate` vào `buoc` của `_kich_ban_in()` với ảnh hợp lệ, đo JSON UTF-8 cùng ca stderr `VẮNG`/`KHÔNG ĐO ĐƯỢC` ở cả `cp1252` và `cp1258`, cấm đưa vào `LENH_KHONG_CO_STDOUT`, `LENH_STDOUT_JSON_ASCII` hoặc `_1174_MUTATORS`, và đòi bỏ đăng ký phải đỏ kiểm độ phủ động (`packet_loop_test.py` dòng 1769–1778, 1945–1955; `packet_loop.py` dòng 5459). |
| F2 | `spec-contract-ambiguity` | P2 | `ĐÃ VÁ THẬT` | Đã chốt đủ ba khe hở: (a) dòng 89–93 quy định rõ với `push` phải kiểm `head_branch` có mặt/`str` không trắng trên mọi bản ghi khớp `head`+`event`+ít nhất một trong `path`/`name` trước khi loại nhánh khác, kiểm mơ hồ `path`/`name` trước khi loại nhánh khác `master` (kể cả `name` bằng đường dẫn), không kiểm nhánh với `pull_request`; (b) dòng 105–106 & 114 chốt `snapshot_sha256` 64 hex thường, `stderr` rỗng khi in JSON, `rc=2` stdout rỗng ngoài `--help`, thêm dòng bảng `rc=12`/`KHÔNG ĐO ĐƯỢC` cho mơ hồ `path`/`name` và sai nhánh; (c) dòng 75–77 chốt `""`/toàn khoảng trắng/`"-"` trả `rc=2` trước đọc, thư mục/lỗi đọc trả `12`, `allow_abbrev=False` trên subparser `doc-gate`, đếm lặp theo cùng đích argparse kể cả trộn `=`/tách token (đã tự đo thử với `argparse` đều khớp). |
| F3 | `spec-write-set-fixture-gap` | P2 | `ĐÃ VÁ THẬT` | Dòng 134–137 (`A1`) chọn rõ phương án nhúng ảnh thật rút gọn thành hằng trong `.claude/dev/packet_loop_test.py`, không thêm tệp ngoài `write_set`, nêu đủ 10 trường bắt buộc (`id`, `run_attempt`, `repository.full_name`, `head_sha`, `head_branch`, `name`, `event`, `path`, `status`, `conclusion`) + `total_count` tính lại, ghi run ID và giờ đọc; dòng 191 cập nhật ước lượng `115` dòng máy + `290` dòng test kể cả fixture (405 ≤ 450, 2 ≤ 6 theo `ADR-0053`). |
| F4 | `acceptance-criteria-coverage-gap` | P2 | `ĐÃ VÁ THẬT` | Mục `### Bổ sung đối chiếu lớp lượt 1` (dòng 158–179) đã phủ đủ mọi ca phản chứng và đột biến lượt 1 nêu cho `A1` (chống lùi có run cũ xanh, `head_branch` hỏng/nhánh `other`, hai chiều va chạm `path`/`name`, đảo thứ tự trang/khóa), `A3` (4 biên đường dẫn, event sai, cờ lặp trộn `=`, chữ hoa/LF cuối, `id`/`run_attempt` ngoài tập chọn, lặp `id` int vs float/bool), và `A4` (subprocess sạch với `cwd`/`state-dir` tạm, tắt bytecode, chụp cây/byte trước sau, audit hook `subprocess`/`socket` kèm đối chứng bị chặn, kiểm tĩnh diff K2 + giữ ca âm K2 cũ + đột biến trên bản sao). Ghi nhận thêm một lưu ý `P3` mới (F6) về thời điểm gắn hook và phạm vi sự kiện process/ghi tệp. |
| F5 | `waiver-and-example-hygiene` | P3 | `ĐÃ VÁ THẬT` | Dòng 187–188 (`pham_vi_e`) chuyển sang dạng điều kiện (*"có hiệu lực cho từng mốc khi đã ghi và đọc lại lời miễn hợp lệ trên đúng SHA"*); dòng 54–61 thêm `trap 'rm -f -- "$F"' EXIT` và bắt mã thoát `rc=0; ... || rc=$?; exit "$rc"`; dòng 191 đã bỏ lặp con số trần `ADR-0053`. |

## Findings mới (quét cả lớp)

### F6 — Thiếu nêu rõ thời điểm gắn audit hook và phạm vi sự kiện process/ghi tệp trong `A4`
- **`class_slug`:** `audit-hook-and-write-isolation-precision`
- **Mức:** `P3`
- **Cơ chế:** `A4` (dòng 175–178) yêu cầu *"Dùng audit hook trong trình chạy thử trước khi gọi main để phát hiện gọi subprocess hoặc socket... Đột biến ghi tệp, gọi gh/git hoặc socket phải bị phát hiện dù ngoại lệ bị nuốt."* Đo trực tiếp cho thấy hai điểm cần làm rõ khi thi công:
  1. **Thời điểm gắn hook:** nạp `.claude/dev/packet_loop.py` bằng `exec_module` có phát sinh `socket.gethostname` và `subprocess.Popen` từ khởi tạo thư viện chuẩn trên nền cục bộ, trong khi `main(['where'])` sau khi nạp không phát sinh sự kiện nào. Nếu gắn hook trước bước nạp mô-đun thì test sẽ dương tính giả.
  2. **Phạm vi sự kiện:** chỉ lọc `subprocess.*` và `socket.*` sẽ bỏ sót các đường gọi tiến trình khác trên POSIX (`os.system`, `os.popen`, `os.exec*`, `os.posix_spawn`, `os.fork`); đồng thời ảnh chụp cây/byte trước–sau chỉ bắt thay đổi bền trong `cwd`/`state-dir`, không bắt đột biến ghi tệp ra ngoài hai thư mục đó hoặc ghi rồi xóa trước khi thoát (kể cả khi nuốt ngoại lệ).
- **Vị trí:** `ops/specs/ci-d-gate-sha-r1.md` dòng 175–178 (`Bổ sung đối chiếu lớp lượt 1`, `A4`).
- **Cách vá cả lớp:** Khi đo lại và cập nhật bản đặc tả thật sau khi C merge, ghi rõ: (a) gắn audit hook **sau** khi nạp mô-đun và ngay **trước** khi gọi `main()`; (b) theo dõi đủ họ sự kiện tiến trình/mạng (`subprocess.*`, `socket.*`, `os.system`, `os.popen`, `os.exec*`, `os.posix_spawn`, `os.fork`) và họ sự kiện ghi tệp (`open` ở chế độ ghi/tạo/nối, `os.open` có cờ ghi, `os.mkdir`, `os.remove`, `os.unlink`, `os.rename`, `os.replace`, `os.truncate`).

## Bảng lớp (`ADR-0068` Q1)

| `class_slug` | Finding ID | Mức cao nhất còn mở | Trạng thái | Tóm tắt lớp |
|---|---|---:|---|---|
| `codepage-matrix-coverage` | F1 | — | `da_dong` | Đăng ký `doc-gate` trong `_kich_ban_in()` ở cả `cp1252` và `cp1258`, cấm thêm vào các danh sách miễn trừ WP1174 |
| `spec-contract-ambiguity` | F2 | — | `da_dong` | Ràng buộc `head_branch` (`push`), mơ hồ `path`/`name`, hợp đồng `stderr`/digest, ranh giới `rc=2` và `allow_abbrev=False` |
| `spec-write-set-fixture-gap` | F3 | — | `da_dong` | Chiếu nguồn ảnh thật rút gọn vào hằng trong `.claude/dev/packet_loop_test.py` khớp `write_set` và ước lượng `ADR-0053` |
| `acceptance-criteria-coverage-gap` | F4 | — | `da_dong` | Phủ đủ ca dương/âm, chống lùi và đột biến cho `A1`, `A3`, `A4` cùng kiểm tĩnh K2 |
| `waiver-and-example-hygiene` | F5 | — | `da_dong` | Diễn đạt miễn neo SHA theo điều kiện, `trap`/`rc` trong ví dụ bash, không lặp số trần `ADR-0053` |
| `audit-hook-and-write-isolation-precision` | F6 | P3 | `mo` | Làm rõ thời điểm gắn audit hook sau import và danh sách sự kiện process/ghi tệp để không bỏ lọt hoặc dương tính giả |

## Tổng kết mức độ mở

- `P0`: 0 · `P1`: 0 · `P2`: 0 · `P3`: 1 (`F6`).
- Theo `ADR-0060` M1 (approve khi 0 `P0`, `P1`, `P2` mở), bản **đặc tả sơ bộ tại máy** `4b1e5171cc82f8d060d11c8b92d1c544d1ee448b1448755ba346acb5670b6dcb` đạt ở lượt 2. Lưu ý `F6` (`P3`) vẫn đang mở: cần đóng có bằng chứng hoặc ghi nhận miễn đúng `ADR-0060` M1 khi hoàn thiện bản thật sau C. Kết luận này không cấp lease, không dùng thay cho lượt review độc lập trên đúng bytes cuối sau khi C merge và đo lại nền.

KET_LUAN: approve
