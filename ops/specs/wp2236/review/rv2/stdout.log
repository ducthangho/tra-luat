# Review độc lập wp2236 r2 — lượt 2

## Tóm tắt

**Đề nghị duyệt đặc tả r2.** Finding P2 duy nhất của lượt 1 đã được vá thật. Không phát hiện finding mới.

| Thuộc tính | Kết quả |
|---|---|
| `reviewed_sha` | `4cba33f4d6e44119230025186a40a08c69fb8a0a` |
| Tree | `1e62e659faa958126dedbc93f7cdbfd8ba61a03f` |
| Mốc soạn | `348a37d0b7e7f96db4254baa15b71e022d976170` |
| Đặc tả | `ops/specs/wp2236-r2.md` |
| SHA-256 | `5a9c5f3a831397bb60a44ea6f845a6376a85a75b5529ca31a7e6bed24b1918f4` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `d3606d63` |
| Model / effort theo receipt | `KHONG_DO_DUOC` |
| Môi trường | Linux, Python 3.13.18, sandbox `workspace-write` |

Đã kiểm băm trước khi đọc đặc tả. Blob Git và bản local khớp nhau. HEAD và tree không đổi sau review. Worktree không có thay đổi tracked hoặc untracked, có thư mục ignored `.codex/`.

## Bảng lớp

| class_slug | Finding IDs | Trạng thái | Mức cao nhất còn mở | Nguồn | Cách đóng lớp và phép kiểm |
|---|---|---|---|---|---|
| `spec-provider-placeholder` | `f01` | Đã đóng | Không | Lượt 1, `2f218f7bd8e1c9cfa1e78609b6b15d4dc3649dba` | Chốt cả hai provider, kiểm YAML, quét toàn bộ r2 và kiểm identity cho cả hai vai lease |

Lịch sử có 1 lớp, 1 finding với 2 biểu hiện. Hiện còn **0 lớp mở, 0 finding mở**.

P0 = 0, P1 = 0, P2 = 0, P3 = 0.

## ĐỐI CHIẾU LƯỢT TRƯỚC

### f01 — P2 — `spec-provider-placeholder`

**Phân loại: ĐÃ VÁ THẬT.**

Vị trí tại `ops/specs/wp2236-r2.md:19–20`.

```yaml
executor: claude
reviewer: codex
```

**Bằng chứng tự đo**

Đọc YAML bằng `yaml.safe_load`, gọi `_kiem_provider_identity` trong `ops/lease_publish.py` với `assurance_target=cross_approved`. Kiểm cả hai vai và lần lượt đưa lại từng giá trị tạm của r1 để phản chứng.

| Vai lease | Executor | Reviewer | Kết quả |
|---|---|---|---|
| Executor | `claude` | `codex` | Đạt |
| Executor | `chon_khi_cap_lease` | `codex` | Chặn provider |
| Executor | `claude` | `chon_khi_cap_lease` | Chặn reviewer |
| Reviewer | `claude` | `codex` | Đạt |
| Reviewer | `chon_khi_cap_lease` | `codex` | Chặn executor |
| Reviewer | `claude` | `chon_khi_cap_lease` | Chặn provider |

Script `python -B` trả rc 0. Cả hai ca dương đạt và cả bốn ca âm bị chặn đúng dự kiến.

PROTOCOL §3.2 cho phép `executor: claude`. Trường `reviewer` không thuộc danh sách tối thiểu của §3.2 nhưng giá trị `codex` hợp lệ theo §4. Hai provider tương thích với định tuyến khác họ model.

Quét toàn bộ r2 không còn `chon_khi_cap_lease`. Các đề cập provider trong lịch sử revision nhất quán với YAML.

**Đề xuất:** Đóng `f01`, giữ nguyên khai báo r2 khi đóng băng và chuyển sang lease.

## Đã kiểm mà không thấy lỗi

### 1. Phạm vi thay đổi r1 → r2

Đã đọc trọn `diff -u ops/specs/wp2236-r{1,2}.md`. Lệnh trả rc 1 đúng quy ước của `diff` khi hai tệp khác nhau.

| Thành phần | Thay đổi |
|---|---|
| Tiêu đề | r1 → r2 |
| `revision` | 1 → 2 |
| `executor` | `chon_khi_cap_lease` → `claude` |
| `reviewer` | `chon_khi_cap_lease` → `codex` |
| Lịch sử revision | Thêm sáu dòng |

Đã kiểm độc lập bằng Python trên byte gốc của hai blob Git. Sau khi loại mục lịch sử và chuẩn hóa đúng bốn thay đổi còn lại, hai nội dung bằng nhau từng byte. Kết quả `byte match`, rc 0.

**Không có thay đổi nào khác.** Objective, write set, dependency, environment, risk, M1, M2, A1–A4 và các điều kiện cấp lease, merge đều giữ nguyên.

### 2. Tính toàn vẹn và khả năng chuyển sang lease

| Phép kiểm | Kết quả |
|---|---|
| `sha256sum ops/specs/wp2236-r1.md` | `passed`, rc 0, khớp băm trong lịch sử r2 |
| `sha256sum ops/specs/wp2236-r2.md` | `passed`, rc 0, khớp assignment |
| So byte local với `git show HEAD:<path>` | `passed`, cả hai revision |
| `_tinh_lop_tu_write_set` | `passed`, cả hai revision đều `sensitive` |
| `_kiem_provider_identity` | `passed`, hai ca dương và bốn ca âm |
| `git diff --check HEAD^ HEAD` | `passed`, rc 0 |

Việc tăng revision phù hợp với thay đổi executor theo §3.2. Trường `spec_hash` tiếp tục được ghi ngoài tệp khi đóng băng, đúng mô tả của đặc tả.

### 3. Mâu thuẫn và thiếu sót

Không phát hiện mâu thuẫn mới hoặc thiếu sót cần sửa trong r2.

Đã đối chiếu nội dung kỹ thuật với verdict lượt 1. Vì phần này bất biến từng byte, không cần lặp lại các phép đo Darwin, Linux và 54 đột biến của lượt trước. Kết quả đó thuộc evidence lượt 1.

## Không chạy được hoặc chưa chạy

| Phép đo | Trạng thái | Lý do |
|---|---|---|
| Nghiệm thu lại A1–A4 trên bản thử | `not_run` | Nội dung kỹ thuật không đổi |
| macOS và Windows thật | `not_run` | Review đặc tả trên Linux |
| Selftest trọn bộ, full mutant audit, Ruff | `not_run` | Không có thay đổi mã sản phẩm trong phạm vi lượt 2 |
| Cấp và xác thực lease thực tế | `not_run` | Chỉ kiểm identity trong bộ nhớ, chưa cấp generation thi công |
| GitHub và CI | `not_run` | Chỉ thị review ngoại tuyến |

Không có phép kiểm nhắm đích nào `failed` hoặc `skipped`. Các mục `not_run` không được tính là đạt.

## Phân loại Windows theo ADR-0060 M3

**Đối với bản thi công wp2236**

1. Không thuộc làn lưu trữ M8.
2. Chạm `.claude/dev/launcher_test.py` và sửa điều kiện chứa `platform.system` trong tệp Python. Khớp `required`, dừng tại bước 2.

**Windows của packet là `required`.** Không có bằng chứng miễn riêng trong phạm vi review này.

Đối với riêng commit đặc tả r2, bước 1 và 2 không khớp. Các tệp đều thuộc `ops/specs/**` và không có đuôi mã bị loại trừ, nên khớp `not_required` tại bước 3.

Verdict này chỉ duyệt đặc tả r2 trên exact SHA đã nêu. Chưa xác nhận điều kiện merge của bản thi công.

KET_LUAN: approve
