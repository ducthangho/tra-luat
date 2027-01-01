## Verdict WP2205 r1 g1 — lượt 1

**changes_requested** — 0 P0, 0 P1, 3 P2, 1 P3.

- `reviewed_sha`: `85fa6d540cde77d614ddd7cdc14296c344bf3625`
- `tree`: `e97b097cb52d21c428e29b2c761fcda4f2b8942b`
- `base_sha`: `baa4055aed0608cb75962eb6bda69140e8029e0d`
- Reviewer `openai_codex / codex_cli / machine`, họ `openai`, sandbox `workspace-write`, thực hiện review chỉ đọc.
- Windows `required` theo ADR-0060 M3 bước 2. Lời miễn thuộc cổng merge riêng.

### Bảng lớp

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| M01 | `tin-dung-gia-loi-gian` | P2 | Mở |
| M02 | `thieu-quan-sat-luot-long` | P2 | Mở |
| M03 | `cach-ly-moi-truong-ca-long` | P3 | Mở |
| M04 | `lo-gia-tri-moi-truong-qua-log` | P2 | Mở |

### Findings và phản chứng tự đo

**M01 — Ngoại lệ giàn được tính là giết.**
`.claude/dev/packet_loop_test.py:24707–24747, 24815–24838, 24939`

- Tiêm `OSError("probe-io-2205")` vào phép đọc Git ngoài của cả `cham2205_khai_bao` và `cham2205_dau_cuoi`. Cả hai được phân loại `GIET`, ba đối chứng sống, `cham_dot_bien` trả số lỗi bằng 0.
- Giả lập Git trả `rc=128` bên trong ca khai báo và carrier cũng được tính là `GIET`.
- Thay ngoại lệ mong đợi của đích giả `dich_2205` bằng `OSError`; `cham2205_legacy_dot_bien` vẫn xanh.

Cần phân biệt rõ lỗi thực thi probe với sai kết quả nghiệp vụ, giữ tín hiệu `CliSapDo` qua biên suite và xác minh đúng nguyên nhân chết của đích giả.

**M02 — B4 bỏ sót các lượt đột biến nhắm test.**
`.claude/dev/packet_loop_test.py:24722–24726`

Tiêm `GIT_AUTHOR_NAME="probe-wrong-author"` trong `chay_suite` của các module đột biến được nạp lại. Đo được 15 lượt mang danh tính sai, chỉ 6 lần quan sát qua helper, nhưng `cham2205_dau_cuoi` vẫn trả `None`.

Cần quan sát cả `suite.chay_suite` của module vừa nạp và kiểm đủ số lượt theo từng nhóm.

**M03 — Fixture carrier làm mất trạng thái của caller.**
`.claude/dev/packet_loop_test.py:24913–24936`

Đặt trước module sentinel `wp1174_native_exact_h`. Ca carrier xanh nhưng sentinel biến mất. Khi caller đặt sẵn `WP2205_CARRIER_BOOM=1`, đường thành công cũng nổ và sentinel vẫn mất.

Cần bảo toàn module có trước bằng `try/finally` hoặc context manager, đồng thời chủ động loại biến `BOOM` khỏi lượt thành công.

**M04 — Thông báo lỗi có thể in giá trị môi trường.**
`.claude/dev/packet_loop_test.py:24659–24661, 24746, 24779, 24839, 24865, 24940`

Dùng môi trường tổng hợp chứa `NONSECRET-CHECK-2205`, tạo sai lệch một khóa rồi chạy `_legacy_main`. Giá trị đánh dấu xuất hiện **hai lần** trong log lỗi.

Cần so sánh toàn bộ môi trường nhưng chỉ báo tên khóa và loại sai lệch, không đưa giá trị vào thông báo.

### Kết quả kiểm tra

| Phép kiểm | Kết quả |
|---|---|
| SHA-256 đặc tả và công cụ | `passed` — khớp cả hai |
| Git OID, write set, mode, numstat, `diff --check` | `passed` — 1 tệp, `100644`, `+398/-21` |
| `nghiem_thu.py a1` | `passed`, rc=0 |
| AST toàn tệp | 24 điểm nạp, 28/28 mỏ neo mới duy nhất |
| 4 ca `cham2205_*` và `cham2181_khoa` | `passed` 5/5, rc=0 |
| Ruff contract | `passed`, rc=0 |
| Ruff 0.15.15 `--no-cache --select F` | `failed`, rc=1 trên cả B và H, cùng 13 lỗi, delta 0 |
| A4 nguyên lệnh | Lượt chạy bị dừng do đệ quy `platform.system()` trong sandbox |
| Sáu thành phần A4 chạy riêng | 6/6 rc=0 sau khi nhận diện Windows trước ở t101–t103 |
| `idiom_py_test` | 5 đạt, 2 `skipped` theo nền |
| A2 và A3 đầy đủ | `not_run` độc lập, đã đối chiếu evidence Executor |
| A5 | `not_run` đúng ADR-0072 |

Yêu cầu chạy lại A4 ngoài sandbox bị hệ thống từ chối với `approval request failed`. Kết quả sáu thành phần chạy riêng không thay thế bằng chứng A4 nguyên lệnh.

### Tệp kết quả

Đã ghi [ket-qua.json](../runs_ma/6ccd0f40/ket-qua.json) đúng 12 khóa, UTF-8 không BOM.

- `kiem-verdict` **rc=0**, xác nhận hợp lệ hai lần.
- `git status` rc=0. Không phát sinh thay đổi workspace. Sáu tệp `.pyc` có sẵn giữ nguyên băm và thời gian sửa đổi.
- Không commit, push hoặc gọi mạng.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE.** Cần xử lý các finding và đồng bộ phép biến đổi đóng băng trước lượt review tiếp theo.

KET_LUAN: changes_requested
