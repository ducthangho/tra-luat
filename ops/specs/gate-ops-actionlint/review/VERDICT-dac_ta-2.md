Reviewed head: bcb729951276e12613e935ad9e69a9a1623cba14

Tree: `e46b65eadbcafe208fb8884d1006f6552853f613`

**Đặc tả r1 đạt yêu cầu. N01 đã đóng. Không còn finding mở.**

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `dac_ta/1`, SHA `09a45befdc44b3eeb44b06401dbc3e03ee72fa61`.

**N01 — ĐÃ VÁ THẬT.** `y17` đã chuyển từ tìm chuỗi con sang so sánh nguyên văn `run`. Trên bản sao tạm, lệnh đúng trả rc 0. Cả tám biến thể thân lệnh và bốn biến thể điều kiện, vị trí hoặc thiếu bước đều trả rc 3 đúng ca đích.

## 1. Bảng finding

| Mã | Mức | class_slug | Tệp:dòng | Sai gì | Phép đo và cách vá |
|---|---|---|---|---|---|
| N01 | P2 đã đóng | `kiem-lenh-cai-actionlint` | `ops/ci_duong_nhanh_test.py:5909` | Lượt trước nhận cả lệnh chỉ in ra | Đã khóa nguyên văn `run`. Phản chứng `echo`, `true \|\|`, `rg` và các biến thể đều bị bắt. |

Không phát hiện finding mới.

## 2. Bảng lớp

| Lớp | Nguồn | Finding mở | Mức mở cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `kiem-lenh-cai-actionlint` | `dac_ta/1`, N01 | Không | Không | Đóng | 12 phản chứng đỏ đúng `y17`, hai đột biến đăng ký trả `GIET`, A1 đạt |

## 3. Bằng chứng

**Passed**

- Base, SHA-256 đặc tả và patch khớp. `git apply` trên bản sao nền và `cmp` trả rc 0. Hai blob A5 khớp. Diff đúng +20/−5, classifier `sensitive`.
- `phan_loai_nghi` cho PR sửa hai tệp `agy_route` nghỉ 7/7 nhóm. Sửa `ci.yml` hoặc chạy `push` thì không nhóm nào nghỉ.
- A1 chạy lệnh lấy từ YAML với PATH ban đầu thiếu `actionlint`, áp `GITHUB_PATH` từ bước tiếp theo.

| A1 | Bước cài | don_ref | rc |
|---|---|---|---|
| Nền | Vắng | 179/180 | 1 |
| Bản vá | 0 | 180/180 | 0 |
| Phản chứng `echo` | 0, PATH trống | 179/180 | 1 |

- Quét 10 job, 10 bước có điều kiện `outputs.nghi`. Chưa thấy phụ thuộc còn sót qua PATH, ENV, OUTPUT, tệp, gói cài hoặc cấu hình Git.
- `python3 ops/ci_duong_nhanh_test.py --mot-ca <ca>` với t58, y03, y04, y07, y12, y13, y14, y17, tng1, tng2 đều rc 0.
- Đặt `if` thành false hoặc đảo điều kiện đường nhanh khiến y17 rc 0 nhưng y12 và y13 rc 3. M2 mô tả đúng giới hạn này.
- Bốn bảng khóa, chú thích và năm dòng ghim `AL_VER` khớp. `actionlint` 1.7.7 và Ruff 0.16.9 nhóm F rc 0. Sổ đăng ký 46/46, không lỗi. Năm ca phụ của `lease_publish_test.py` đạt.

**Failed** — Không có lỗi ứng viên.

**Skipped** — Bước lease trong A1 theo kịch bản.

**Not_run** — Tải GitHub, kiểm băm gói phát hành chính thức, Windows, CI thật và các suite toàn phần. A1 dùng binary 1.7.7 đóng gói cục bộ qua `AL_GOI` và `AL_SHA256`.

## 4. Windows theo M3

Bước 1 không thuộc làn lưu trữ. Bước 2 khớp `.github/workflows/ci.yml`, chốt **`required`**. Đặc tả ghi chủ kho miễn, chưa xác minh biên nhận miễn neo SHA.

Linux, Python 3.13.18, `openai_codex / codex_cli / machine`, run `27fa8fcf`. Checkout sạch đầu và cuối.

Đã ghi `ket-qua.json` đúng đường dẫn. `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/gate-ops-actionlint/review/verdict_lop/dac_ta-1.json` trả **HỢP LỆ**, rc 0.

KET_LUAN: approve
