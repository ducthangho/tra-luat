I hit a snag running `git clone` inside the sandbox (`git-upload-pack` via `sh.exe` returned `Could not read from remote repository`), so I am creating a base bundle from `HEAD` directly in `WP2278_OUT` (`base.bundle`) to hydrate the temporary clone and fetch `h1915.bundle` there. Waiting for the bundle command to complete.
`run_checks.py` is running in the background to execute A2, A3 (all 8 keys), A4 (both parts), A5, and A6 on clean copies in `WP2278_OUT`. I've also confirmed the SHA-256 of the edited test file (`714D3C880C473B1ABD9D6CBA89C7C9F210E69A641C50A3E531B2AA29EF5F266F`) and that `kho` only has `scripts/tl_core/command_registry_test.py` modified with clean `git diff --check`. Waiting for the mutation suite to finish.
`bsdtar` skipped UTF-8 filenames when extracting the `git archive` tarball, so I switched `run_checks.py` to use `git worktree add --detach` (reusing the already-hydrated `clone` repo in `WP2278_OUT`) and launched the script again. Waiting for the mutation results.
Stopped the slow full-tree `copytree` run and updated `run_checks.py` to reuse the clean `clean_b` and `clean_1915` detached worktrees, restoring the three touched files via `git checkout --` and checking `git status --porcelain` before and after each case. Re-running `run_checks.py` now and waiting for completion.
Đã hoàn tất sửa [command_registry_test.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/kho/scripts/tl_core/command_registry_test.py) trên base `da4f8ec4606b01255bcc675048ddbfcee17a7841` (chưa commit, không đổi nhánh, không sửa/tạo/xoá tệp nào khác trong clone).

### Thông tin tệp đã sửa

- **Đường dẫn:** `scripts/tl_core/command_registry_test.py`
- **SHA-256:** `714D3C880C473B1ABD9D6CBA89C7C9F210E69A641C50A3E531B2AA29EF5F266F`
- **`git diff --numstat`:** `14	7	scripts/tl_core/command_registry_test.py`
- **`git status --porcelain`:** chỉ có ` M scripts/tl_core/command_registry_test.py`
- **`git diff --check`:** rc `0` (sạch)
- **Môi trường:** Windows, `Python 3.13.1`, `ruff 0.15.15`, `WP2278_OUT=C:\Users\admin\tl-work\wp2278-r1-g1\ra`

### Nội dung thay đổi theo dòng và luật L1–L5

- [command_registry_test.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/kho/scripts/tl_core/command_registry_test.py#L8) (dòng 8): sửa dòng docstring cũ `(199/199 lệnh lá)` thành `(đối chiếu số đếm lệnh với references/golden/workflow_audit.json)` (**L1**).
- [command_registry_test.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/kho/scripts/tl_core/command_registry_test.py#L12) (dòng 12): thêm `import json` từ thư viện chuẩn (**L1**).
- [command_registry_test.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/kho/scripts/tl_core/command_registry_test.py#L19-L20) (dòng 19–20): thêm `REPO_ROOT` và `GOLDEN_WORKFLOW_AUDIT` tính từ `HERE = Path(__file__).resolve().parent` (**L1**).
- [command_registry_test.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/kho/scripts/tl_core/command_registry_test.py#L25-L28) (dòng 25–28): thêm `_load_golden_coverage()` mở tệp bằng `encoding="utf-8"` và trả về `json.load(f)["registry"]["coverage"]`, không có `try/except`, fallback hay `skipTest` (**L1**, **L4**).
- [command_registry_test.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/kho/scripts/tl_core/command_registry_test.py#L90-L95) (dòng 90–95): trong `test_compute_parser_coverage_schema_and_metrics`, xoá comment r380 cũ và 4 phép so số chép cứng (`total_nodes`, `container_commands`, `total_leaf_commands`, `registered_leaf_commands`), thay bằng `self.assertEqual(summary, _load_golden_coverage())` và giữ nguyên bốn phép so cố định (`unregistered_leaf_commands == 0`, `high_risk_unregistered_count == 0`, `registry_orphaned_commands == 0`, `coverage_percent == 100.0`) (**L1**, **L2**, **L4**, **L5**).
- [command_registry_test.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/kho/scripts/tl_core/command_registry_test.py#L112-L113) (dòng 112–113): trong `test_compute_parser_coverage_unregistered_only_filter`, thay số chép cứng `201` và comment r380 bằng `expected = _load_golden_coverage()` và `self.assertEqual(len(report_all["commands"]), expected["total_leaf_commands"])` (**L1**, **L3**, **L4**).
- Giữ nguyên tên và số lượng 10 ca test cùng toàn bộ các ca và assertion còn lại (**L5**).

### Kết quả kiểm tra A1–A7

Tất cả đột biến A2–A6 được chạy bằng một script Python [run_checks.py](file:///C:/Users/admin/tl-work/wp2278-r1-g1/ra/run_checks.py) và lưu kết quả tại [results.json](file:///C:/Users/admin/tl-work/wp2278-r1-g1/ra/results.json) (hoàn toàn trong `WP2278_OUT`).

Ghi chú môi trường: trong sandbox Windows, `git clone` từ thư mục local thất bại (`git-upload-pack` qua `sh.exe` báo `Could not read from remote repository`) và `bsdtar` của Windows lỗi khi giải nén tên tệp UTF-8 từ `git archive`. Do đó script đã tạo `base.bundle` từ `HEAD` vào `WP2278_OUT`, `git init` + `git fetch` cả `base.bundle` lẫn `h1915.bundle` (`refs/heads/wp1915-r2-g4-agy-va` = `5122fad9510ebfb83fb7fa8b935e7f1d4f912090`) vào `WP2278_OUT\clone`, rồi dùng hai worktree tách biệt `clean_b` (`da4f8ec4606b01255bcc675048ddbfcee17a7841`) và `clean_1915` (`5122fad9510ebfb83fb7fa8b935e7f1d4f912090`). Trước và sau mỗi ca đều chạy `git checkout --` trên 3 tệp bị chạm và kiểm tra `git status --porcelain` rỗng.

| Mục | Lệnh | Mã thoát | Kết quả / ca FAIL hoặc ERROR |
|---|---|---:|---|
| **A1** | `python -B scripts/tl_core/command_registry_test.py` (tại `kho`) | `0` | `Ran 10 tests in 2.178s`, `OK` |
| **A2** | `python -B scripts/tl_core/command_registry_test.py` (`clean_1915` + tệp test của H) | `0` | `Ran 10 tests in 2.049s`, `OK` |
| **A3** `container_commands` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A3** `coverage_percent` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A3** `high_risk_unregistered_count` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A3** `registered_leaf_commands` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A3** `registry_orphaned_commands` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A3** `total_leaf_commands` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics`, `FAIL:test_compute_parser_coverage_unregistered_only_filter` |
| **A3** `total_nodes` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A3** `unregistered_leaf_commands` (+1) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A4** (xoá khoá `total_leaf_commands`) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `ERROR:test_compute_parser_coverage_unregistered_only_filter`, `FAIL:test_compute_parser_coverage_schema_and_metrics` |
| **A4** (xoá tệp golden) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `ERROR:test_compute_parser_coverage_schema_and_metrics`, `ERROR:test_compute_parser_coverage_unregistered_only_filter` |
| **A5** (thêm `wp2278-unregistered-probe` vào `scripts/tl_core/cli.py`) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics`, `FAIL:test_compute_parser_coverage_strict_mode`, `FAIL:test_compute_parser_coverage_unregistered_only_filter`, `FAIL:test_validate_registry_full_tree_passes` |
| **A6** (`5122fad9` với golden của B + tệp test của H) | `python -B scripts/tl_core/command_registry_test.py` | `1` | `FAIL:test_compute_parser_coverage_schema_and_metrics`, `FAIL:test_compute_parser_coverage_unregistered_only_filter` |
| **A7** (lint) | `python -B -m ruff check --select F scripts/tl_core/command_registry_test.py` | `0` | `All checks passed!` |
| **A7** (phạm vi diff) | `git diff --name-only da4f8ec4606b01255bcc675048ddbfcee17a7841` | `0` | `scripts/tl_core/command_registry_test.py` |

Chưa chạy: A8, A9, A10 (ngoài phạm vi vòng chạy Executor này). Dừng tại đây theo đúng yêu cầu.

