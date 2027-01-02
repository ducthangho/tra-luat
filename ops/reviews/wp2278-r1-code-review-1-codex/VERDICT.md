## 1. Findings

**Approve mã — 0 P0, 0 P1, 0 P2, 0 P3.**

Không phát hiện lỗi thuộc phạm vi `wp2278` r1, lượt 1. Cả năm luật L1–L5 đều đạt qua đối chiếu mã và phép đo độc lập.

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `wp2278` r1, Issue #2278, sensitive |
| reviewed_sha | `3891dceb87335d5bcdd86d36c442a7939c0aa835` |
| reviewed_tree | `1d35fdda5d0bee3b9efc1aa1c7320b9413641a7a` |
| Cha duy nhất | `da4f8ec4606b01255bcc675048ddbfcee17a7841` |
| SHA-256 đặc tả | `734d14abb7a8116414cfe4cd81955dab0d3845ca107b0014bd83457658be7ca0` |
| Diff B..H | Đúng `scripts/tl_core/command_registry_test.py`, +14/−7 |
| Worktree | Detached HEAD, sạch trước và sau review |
| Reviewer | `codex` / `openai`, `codex_cli`, `machine`, read-only |

Các lệnh `git log -1`, `git rev-parse`, `git diff --name-only`, `git diff --numstat`, `git diff --check`, `sha256sum` đều rc 0. SHA-256 tệp test khớp báo cáo Executor.

## 2. Bảng lớp theo ADR-0068

| class_slug | Finding IDs / biểu hiện | Mức cao nhất còn mở | Nguồn | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|
| — | Không có | — | Lượt 1, `3891dceb` | Không áp dụng | Không áp dụng |

Tổng cộng **0 lớp lỗi, 0 biểu hiện**. Không có lịch sử lớp cần đối chiếu. Theo ADR-0069 Q5, `bang_lop` trong JSON là danh sách rỗng.

Đã quét toàn tệp đối với số đếm chép cứng, đường đọc golden, hành vi khi golden lỗi, các bất biến coverage, strict mode, bộ lọc và các parser giả lập.

## 3. Đối chiếu L1–L5

Các dòng dưới đây thuộc `scripts/tl_core/command_registry_test.py` tại H.

| Luật | Dòng | Kết quả |
|---|---|---|
| L1 | 8, 12, 17–20, 25–28 | Đạt. Đường dẫn từ `__file__`, đọc UTF-8, lấy `registry.coverage`. Đã bỏ năm số chép cứng và chú thích `199/199` cũ. |
| L2 | 84–91 | Đạt. `assertEqual(summary, _load_golden_coverage())` so nguyên dictionary tám khóa. |
| L3 | 108–114 | Đạt. Độ dài danh sách đầy đủ đối chiếu `expected["total_leaf_commands"]`. |
| L4 | 25–28, 91, 112–113 | Đạt. Truy cập trực tiếp, không fallback hoặc skip. Đã phản chứng bằng golden thiếu khóa, vắng tệp và JSON hỏng. |
| L5 | 92–106, 114, 170–239 | Đạt. Giữ bốn bất biến `0/0/0/100.0`, strict mode, các ca khác và đủ 10 tên test. |

**Không còn số đếm cố định nào khiến test đỏ chỉ vì thêm một lệnh hợp lệ và cập nhật golden tương ứng.**

Các số còn lại đã kiểm riêng:

- Dòng 49 và 82 dùng `> 150`, là ngưỡng dưới. Thêm lệnh không làm vi phạm ngưỡng.
- Dòng 77 kiểm độ sâu của `rasoat keywords`.
- Dòng 92–95, 106, 114, 177–178 kiểm bất biến coverage và danh sách chưa đăng ký.
- Dòng 206–215, 235 kiểm số lượng trong parser giả lập độc lập với cây CLI thật.

## 4. Bằng chứng tự đo

Môi trường Linux, Python 3.13.18. Các đột biến chạy bằng `python -B -c`, nạp unittest và thay đối tượng đọc golden trong bộ nhớ. Với #1915, dùng `git show` nạp các module Python liên quan và golden từ ref đã xác minh.

Quy ước tên ca:

- **S** = `test_compute_parser_coverage_schema_and_metrics`
- **F** = `test_compute_parser_coverage_unregistered_only_filter`
- **T** = `test_compute_parser_coverage_strict_mode`
- **V** = `test_validate_registry_full_tree_passes`

| Phép đo | rc thực | Bằng chứng dương | Trạng thái |
|---|---:|---|---|
| A1 | 0 | `Ran 10 tests in 0.336s`, `OK` | passed |
| A2 trong bộ nhớ | 0 | #1915 với test H và golden #1915, `Ran 10 tests`, `OK` | passed |
| A3 | 1 từng lần | 8/8 đột biến đỏ đúng ca | passed |
| A4 thiếu khóa | 1 | S FAIL, F ERROR `KeyError` | passed |
| A4 vắng tệp | 1 | S và F ERROR | passed |
| Bổ sung JSON hỏng | 1 | S và F ERROR `JSONDecodeError` | passed |
| A5 trong bộ nhớ | 1 | S, F, T, V FAIL, có `UNREGISTERED_PARSER_CMD:new_unregistered` | passed |
| A6 trong bộ nhớ | 1 | S và F FAIL, `202 != 201` | passed |
| A7 | 0 | Ruff `All checks passed!`, diff đúng một tệp | passed |

Lệnh A1 và Ruff:

```bash
python -B scripts/tl_core/command_registry_test.py
python -B -m ruff check --no-cache --select F scripts/tl_core/command_registry_test.py
```

### Chi tiết A3

Mỗi lần cộng 1 vào đúng một khóa trong golden, chạy đủ 10 ca.

| Khóa | rc | Ca đỏ |
|---|---:|---|
| `total_nodes` | 1 | S |
| `container_commands` | 1 | S |
| `total_leaf_commands` | 1 | S, F |
| `registered_leaf_commands` | 1 | S |
| `unregistered_leaf_commands` | 1 | S |
| `high_risk_unregistered_count` | 1 | S |
| `registry_orphaned_commands` | 1 | S |
| `coverage_percent` | 1 | S |

### Chi tiết A2 và A6

Đã xác minh ref `refs/heads/wp1915-r2-g4-agy-va` trỏ đúng `5122fad9510ebfb83fb7fa8b935e7f1d4f912090`.

| Chỉ số | Golden B | Golden #1915 | Parser #1915 tự đo |
|---|---:|---:|---:|
| `total_nodes` | 203 | 205 | 205 |
| `container_commands` | 2 | 3 | 3 |
| `total_leaf_commands` | 201 | 202 | 202 |
| `registered_leaf_commands` | 201 | 202 | 202 |

Bốn chỉ số còn lại cùng bằng `0/0/0/100.0`. Test H tương thích với cây #1915 và bắt đúng trường hợp cây ấy dùng golden cũ.

## 5. Rủi ro cây lệnh và golden cùng trôi

**Có mất một năng lực phát hiện so với B.** B giữ một mốc số lượng độc lập trong mã test. Nếu cây lệnh và golden cùng thay đổi số lượng ngoài ý muốn, B vẫn đỏ nhờ mốc cũ. H có thể xanh khi cả hai cùng thay đổi nhất quán.

Đây là đánh đổi được đặc tả chủ động lựa chọn tại L1–L3. Không xếp thành finding.

H vẫn phát hiện được:

- Sai lệch giữa toàn bộ `summary` và golden.
- Sai lệch giữa độ dài danh sách lệnh và số lá golden.
- Lệnh chưa đăng ký, metadata mồ côi, lệnh rủi ro cao chưa đăng ký và coverage dưới 100%.
- Vi phạm cấu trúc, metadata cụ thể, strict mode và các phản chứng parser giả lập đang được kiểm.

Các lớp kiểm khác trong kho:

| Cơ chế | Vị trí | Phạm vi bảo vệ |
|---|---|---|
| `golden-test` | `scripts/tl_core/workflow.py:1561,1829–1840` | So đầu ra workflow audit sau projection với golden, phát hiện golden thiếu hoặc lệch. |
| `workflow-audit --strict` | `scripts/tl_core/workflow.py:753–766,797–801` | Chạy `validate_registry`, kết hợp kết quả registry với các điều kiện audit và strict. |
| Review diff golden | `CLAUDE.md:1148–1149` | Kiểm diễn biến thực tế và tính hợp lệ của thay đổi kiểm kê trước commit. |

Hai cổng tự động trên không bảo đảm phát hiện một thay đổi đồng bộ, hợp lệ về cấu trúc nhưng sai mục đích. Review diff golden giữ vai trò quyết định đối với trường hợp đó. B cũng không phát hiện đầy đủ việc thay thế lệnh mà giữ nguyên tổng số.

## 6. Windows — ADR-0060 M3

**Phân loại `required`, dừng tại bước 2.**

1. Bước 1 không khớp vì đây là packet sửa mã test, ngoài làn lưu trữ M8.
2. Bước 2 khớp vì dòng 27 được thêm trong tệp `.py` chứa `encoding="utf-8"`. Đặc tả cũng khai `windows: required`.

Không xét bước 3 hoặc 4.

Đã đọc `windows.log` và đối chiếu các neo Git.

| Lượt | SHA | Máy | Python | rc | Kết quả khai báo |
|---|---|---|---|---:|---|
| win_b | `da4f8ec4` | DESKTOP-T9R33P2 | 3.12.10 | 0 | 10 tests, OK |
| win_h | `3891dceb` | DESKTOP-T9R33P2 | 3.12.10 | 0 | 10 tests, OK |

Hai tree khớp Git. Log ghi cùng tiến trình PowerShell, có lấy và nhả khóa, hai lượt đều có `status=[]`.

**Giới hạn M3(a):** log cung cấp kết quả tổng hợp, thiếu danh sách test ID kèm kết quả từng ca theo ADR-0060 M3(a). Vì vậy có bằng chứng dương cho kết quả tổng hợp A9, nhưng chưa đủ để chứng nhận toàn bộ M3 xanh. Đây là giới hạn evidence trước push/merge, không phải finding mã của H.

## 7. Giới hạn phép đo

- **passed:** A1–A7 trong phạm vi phép đo độc lập nêu trên. Các rc 1 của đột biến là kết quả mong đợi.
- **failed:** Không có phép kiểm nghiệm thu mã tự đo nào sai kỳ vọng.
- **skipped:** Không có ca unittest bị skip trong các lượt tự chạy.
- **not_run:** A8, A9 native Windows và A10. Chưa chạy toàn bộ cổng release, CI, connector hay `kiem-merge`.
- A2/A6 dùng module lấy từ Git trong bộ nhớ, không dựng worktree #1915 đầy đủ. A5 thêm lệnh trực tiếp vào parser trong bộ nhớ. A4 vắng tệp được mô phỏng bằng `FileNotFoundError`.
- `agy-bao-cao.md`, `linux.txt` và `windows.log` là evidence bên ngoài đã đọc. Không nhận các lượt chạy của Executor hoặc Dispatcher làm phép đo của reviewer.
- Đặc tả có trường `trang_thai: nhap`. Review này dựa trên assignment trực tiếp và băm đóng băng khớp yêu cầu. Chưa xác minh độc lập receipt đóng băng hoặc lease generation qua nguồn bên ngoài.
- Không ghi checkout, không dùng mạng, không commit, push hay merge.

Verdict này approve **mã offline trên đúng SHA đã giao**. CHƯA ĐỦ ĐIỀU KIỆN MERGE vì còn thiếu các gate sau review và bằng chứng đầy đủ M3(a).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp2278",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "3891dceb87335d5bcdd86d36c442a7939c0aa835",
  "luc": "2027-01-02T07:40:50Z",
  "reviewer": {
    "provider": "codex",
    "model_family": "openai"
  },
  "nguon": "ef681ecf",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [],
  "doi_chieu": []
}
```

KET_LUAN=approve