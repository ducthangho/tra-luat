Reviewed head: 09a45befdc44b3eeb44b06401dbc3e03ee72fa61

Tree: `0a19254faab8b46cd6d44f216379bbcef5c5b32a`

**Bản vá sửa đúng nguyên nhân. Còn một P2 ở phép kiểm hồi quy của M2.**

### 1. Bảng finding

| Mã | Mức | class_slug | Tệp:dòng | Sai gì | Phản chứng và cách vá |
|---|---|---|---|---|---|
| N01 | P2 | `kiem-lenh-cai-actionlint` | `ops/ci_duong_nhanh_test.py:5909`, đặc tả r1:38 | `y17` chỉ tìm chuỗi con, trong khi M2 đòi một bước chạy lệnh cài. | Đổi `run` tại `ci.yml:796` thành `echo bash ops/cai_cong_cu.sh actionlint`. `y17`, bốn bảng khóa và actionlint đều xanh, nhưng A1 đỏ 179/180. Khóa nguyên văn thân `run` và thêm đột biến giữ chuỗi nhưng vô hiệu hóa lệnh. |

### 2. Bảng lớp

Nguồn là lượt `dac_ta/1`, SHA nêu trên.

| Lớp | Finding | Mức mở cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `kiem-lenh-cai-actionlint` | N01 | P2 | Mở | Lệnh thật xanh, các biến thể `echo`, `true \|\|`, thay bằng `rg` đều đỏ đúng `y17`. |

Đã thử cách vá bằng so sánh `x.get("run") == "bash ops/cai_cong_cu.sh actionlint"` trên bản sao tạm. Bản đúng rc 0, cả ba biến thể rc 3.

### 3. Bằng chứng

**Passed**

- Base, SHA-256 đặc tả, SHA-256 patch, hai blob A5 và diff +19/−5 đều khớp. Classifier trả `sensitive`.
- `phan_loai_nghi` với hai tệp `agy_route` cho nghỉ 7/7 nhóm. Khi sửa `ci.yml`, không nhóm nào nghỉ.
- A1 chạy các lệnh liên quan lấy từ YAML, loại `actionlint` khỏi PATH ban đầu và áp `GITHUB_PATH` từ bước kế tiếp. Nền thiếu công cụ, 179/180 rc 1 đúng dự kiến. Bản vá cài rc 0, 180/180 rc 0.
- Quét 10 job, 10 bước có điều kiện `outputs.nghi` thuộc `gate` và `gate-ops`. Chưa thấy phụ thuộc cùng lớp còn sót qua PATH, ENV, OUTPUT, tệp, gói cài hoặc cấu hình Git.
- `python3 ops/ci_duong_nhanh_test.py --mot-ca <ca>` với t58, y03, y04, y07, y12, y13, y14, y17 đều rc 0. Xóa bước cài, gắn `nghi`, chuyển xuống sau lease hoặc đổi thành `rg` đều làm y17 rc 3. Đột biến đăng ký mới trả `GIET`.
- Bốn bảng khóa, chú thích sửa, năm dòng ghim `AL_VER` và M1 khớp. `actionlint` 1.7.7, Ruff 0.16.9 nhóm F, `kiem()` 46/46 và `loi_ruff_ci()` ba mục đều rc 0.

**Failed:** phản chứng N01.

**Skipped:** bước lease trong A1, đúng kịch bản.

**Not_run / chưa đo:** tải GitHub, băm gói phát hành, Windows, CI thật và các suite toàn phần. A1 dùng binary 1.7.7 đóng gói cục bộ qua `AL_GOI` và `AL_SHA256`.

### 4. Windows theo M3

Bước 1 không thuộc làn lưu trữ. Bước 2 khớp `.github/workflows/ci.yml`, chốt **`required`**. Đặc tả ghi chủ kho miễn, chưa xác minh biên nhận miễn neo SHA.

Linux, Python 3.13.18, `openai_codex / codex_cli / machine`, run `2740b538`. Checkout sạch đầu và cuối.

Đã ghi `ket-qua.json`. `python3 .claude/dev/packet_loop.py kiem-verdict` trả **HỢP LỆ**, rc 0.

KET_LUAN: changes_requested
