# BÁO CÁO REVIEW MÃ LƯỢT 1 — `wp1737` (R3 · G1 · `sensitive`)

- **Packet:** `wp1737` (Issue #1737 — Common Launch T1: CLI `preflight` đọc trạng thái Trust Folder ngoại tuyến theo R3), `revision: 3`, `generation: 1`, `review_class: sensitive`
- **`base_sha`:** `30866b0807c382ffc6df4141e51f3938b1680bb0`
- **`reviewed_sha`:** `b3dba74eef184254d7fdf7e28b18ecd898be6914`
- **`tree`:** `6942cf5acda0e2286de3efe5a00e186d539089cc`
- **`spec_sha256` (`ops/specs/wp1737-r3.md`):** `19c2c17650636028a48bea2dba85e82f37aae20ddb6ed34fcc8b0a539c27eba1`
- **Reviewer:** `provider: google_antigravity` · `model_family: claude` · `execution_surface: antigravity` · `transport: machine/local` · `session_id: fae41628d171557ca562540c70ace670` (subagent chỉ đọc, ngữ cảnh độc lập; same-provider review)
- **Phân loại Windows (`ADR-0060` M3):** `required` (dừng ở Bước 2 do chạm `.claude/dev/**`); `full_mutant_audit: required` (`ADR-0060` M9).
- **`verdict`:** `changes_requested` (0 P0 · 1 P1 · 2 P2 · 1 P3 trên 4 lớp mở / 8 lớp đã quét).

## BẢNG LỚP

| `class_slug` | Trạng thái | Finding | Mức cao nhất mở | Phép kiểm đóng lớp |
| --- | --- | --- | --- | --- |
| `pham-vi-va-tran-kich-thuoc` | SẠCH | — | — | `3` tệp, `+293/-3` dòng (`<= 3` tệp / `<= 300` dòng thêm); băm R3 khớp từng byte. |
| `cach-ly-check-run-va-bo-doc-a` | SẠCH | — | — | `check`/`run` không đổi; `_doc_trust_claude` giữ chữ ký 2 tham số, 30/30 đột biến `R1757_DOT_BIEN` + `r1757_cach_ly` đạt. |
| `cu-phap-cli-va-khong-echo-argv` | MỞ | `F1` | `P1` | Hợp nhất 1 parser `_phan_tich_preflight` cho cả `main()` (`preflight`, `-- preflight`) và `build_parser()`; chỉ nhận `-h`/`--help` khi đứng độc lập một mình; không `pop("CODEX_AUTH_JSON")` khi `lenh_con == "preflight"`. |
| `cung-phep-quan-sat-metadata` | SẠCH | — | — | `_META_TRUST` (`ContextVar`) lấy từ cùng phép quan sát; ca TOCTOU + `r1737_phan_giai_lai_ws` giết `1/1`. |
| `bang-anh-xa-dong-va-loi-noi-bo` | MỞ | `F2` | `P2` | Thu hồi metadata chưa chứng minh hoặc mâu thuẫn (`hop == False` hoặc `workspace is None` đi kèm `profile_kind != "unknown"`) về `None`/`"unknown"` trước khi trả `internal_error`. |
| `dau-ra-json-text-va-escape` | MỞ | `F4` | `P3` | Escape ký tự phi in ngoài BMP (`ord(c) >= 0x10000`) bằng `\U{ord(c):08x}` để không trùng với `\uXXXX` + ký tự theo sau. |
| `chi-doc-khong-spawn-khong-mang` | SẠCH | — | — | `_r1757_doc` audit hook `sk == []`, `fx.anh()` không đổi; phần `pop("CODEX_AUTH_JSON")` qua `-- preflight` đóng cùng `F1`. |
| `chat-luong-test-va-dot-bien` | MỞ | `F3` | `P2` | Kiểm trọn 8 trường JSON + 8 dòng text cho đủ 11 hàng (gồm `profile_mismatch`, `config_unreadable`, `workspace: null`); thêm ca đổi `workspace` giữa 2 lượt ở T1.3; xác minh thực chất filesystem cục bộ (Linux `/proc/mounts`, Windows `GetDriveTypeW != DRIVE_REMOTE`, chặn UNC) và ghi nhận điều kiện FS. |

## CHI TIẾT FINDING

- **`F1` (`P1`, `cu-phap-cli-va-khong-echo-argv`):** `.claude/dev/launcher.py:6511-6521, 6573-6575, 6665-6674` — (1) `launcher.py -- preflight ...` và `build_parser().parse_args(["preflight", ...])` đi qua subparser `argparse` chuẩn thay vì `_phan_tich_preflight`, làm echo giá trị argv bị từ chối ra `stderr`, cho lọt cờ lặp (`--agent`), viết tắt cờ (`--ag`, `--wo`, `--js`) và chạy `os.environ.pop("CODEX_AUTH_JSON", None)`. (2) `-h`/`--help` ở vị trí giá trị của `--workspace` (`--workspace --help`) hoặc trộn với cờ lỗi (`--agent SENTINEL --help`) trả `rc=0` thay vì `rc=2`.
- **`F2` (`P2`, `bang-anh-xa-dong-va-loi-noi-bo`):** `.claude/dev/launcher.py:6542-6546` — Khi `meta` bất nhất với `ax` (`hop == False`) hoặc `workspace` là `None`/`""` nhưng `profile_kind` bị gán `"default"`/`"custom"`, `_chay_preflight_claude` hạ về `internal_error` nhưng chưa xoá phần metadata mâu thuẫn/chưa chứng minh về `None`/`"unknown"`.
- **`F3` (`P2`, `chat-luong-test-va-dot-bien`):** `.claude/dev/launcher_test.py:9838-9845, 9862-9864, 9891-9904` — (1) Chưa kiểm đủ toàn bộ trường JSON + 8 dòng văn bản cho `profile_mismatch`, `config_unreadable` và `workspace: null` (3 đột biến thử nghiệm sống sót). (2) T1.3 chưa có phép đổi `workspace` giữa hai lượt để bắt cache `Path(ws).resolve`. (3) `os.stat(fx.d).st_dev is not None` là hằng đúng, chưa kiểm mount/ổ cục bộ thật và chưa ghi điều kiện filesystem.
- **`F4` (`P3`, `dau-ra-json-text-va-escape`):** `.claude/dev/launcher.py:6554` — Ký tự phi in ngoài BMP (`ord(c) >= 0x10000`) format bằng `\u{ord(c):04x}` sinh 5–6 hex nhập nhằng với `\uXXXX` + ký tự kế tiếp; cần dùng `\U{ord(c):08x}`.

KET_LUAN: changes_requested
