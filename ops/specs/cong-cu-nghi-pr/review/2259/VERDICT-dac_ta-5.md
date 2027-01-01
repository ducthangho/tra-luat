Reviewed head: 8964b0496d97e4c28b5d82776a298e46abc33fdc

**Yêu cầu sửa.** Còn 3 P2 và 1 P3 thuộc 4 lớp.

Tree `e02c67fbd3dea31e1e201e23a6eb22912b691fd3`. Băm đặc tả và bản vá khớp. Áp bản vá vào `HEAD~2` cho tree `8c6a57770932925763ad89dbc01a34833a057fee`, trùng `HEAD~1`.

## A. ĐỐI CHIẾU LƯỢT TRƯỚC

- **F02 — ĐÃ VÁ THẬT.** Liên kết `ops/lease_publish_test` vẫn làm `t5_thoat_som` chuyển `giet_that` sang `tin_dung_gia`, nhưng thêm, đổi đích hoặc bỏ liên kết đều chạy đủ. Năm tên gây tranh luận lượt trước cũng chạy đủ đúng M2 mới.
- **F05 — ĐÃ VÁ THẬT.** Cả chín log nghỉ đều `not_measured`. Chín log đủ đều `passed`. Bộ đánh giá không đổi.
- **F06 — ĐÃ VÁ THẬT.** Bảng 496 và 499 đồng nhất gom rc 0, trộn hai bảng rc 1. Workflow tuần không thuộc diff, push có mã giữ đường đủ.
- **F07 — VÁ HỜ.** Đo 24/24 ví dụ đúng. Lỗi `rev-list` cho `day_du` nhưng tám mảnh và gom vẫn nghỉ, đúng §7.2. Còn vấn đề nghĩa vụ bằng chứng.
- **F11 — VÁ HỜ.** A10 đã loại nhầm lẫn với push hồ sơ. A9 vẫn loại được lượt đáng lẽ phải quan sát khi phép đo cục bộ lỗi.
- **F12 — ĐÃ VÁ THẬT.** Nguồn N, G và `70d6748` đã tách. Đếm lại 61 ca, 499 đột biến, mảnh 3 có 62. G và `70d6748` lệch tám tệp.
- **F13 — VÁ HỜ.** Tái lập 138 merge, 9 nhanh, 98 nghỉ, 31 đủ. Dự báo phút đã sửa, §7.6 còn phát biểu quá rộng.

## B. Finding còn mở hoặc mới

| Mã | Mức | class_slug | Tệp:dòng | Phản chứng và cách vá |
|---|---|---|---|---|
| F07 | P2 | `ngoai-le-gate` | Đặc tả:112–117 | `_b4_che_do` nhận tám job nghỉ là `du`, bảy job là `khac`. Chín log nghỉ đều `not_measured`. Xin lệch chọn test §10.1 chưa xác định cách xử lý mốc bắt buộc thiếu bằng chứng theo ADR-0060 M6 và §10.2.3. §12(a) cũng không tự bảo đảm chạy 499 tại T2. Xác định rõ mốc nào còn bắt buộc, điều kiện đo bù hoặc miễn. |
| F11 | P2 | `dieu-kien-chon-canary` | Đặc tả:94, `cong_cu_chon.py:69–71` | Cùng merge `ae0b077bd77e9cf327dc09e110114e37d2cc39d7`, cùng base và run 142, checkout đủ sinh phiếu 499, checkout nông sạch trả `IndexError`. A9 loại luôn lỗi đo nên có thể không bao giờ đỏ. Đòi đủ lịch sử, tách lỗi đo và dùng đối chứng dương cố định. |
| F13 | P3 | `mau-lich-su` | Đặc tả:117 | Push chỉ thêm `ops/leases/x.yaml` cho `duong_nhanh`, gom thiếu thư mục rc 0. Giới hạn phát biểu chạy đủ ở push `day_du`. |
| F14 | P2 | `so-khop-nhanh-dich` | `ci.yml:686,745`, đặc tả:49 | Git giữ được hai ref `Master` và `master`. Mô phỏng phép `==` không phân biệt hoa thường của Actions trên cả hai biểu thức cho cùng SHA gốc, bộ chọn nghỉ 499. So tên chính xác trong Python hoặc shell, kiểm thêm cặp khác hoa thường. Đây là lỗi chọn sự kiện trước khi tính diff, khác F01. |

**Giới hạn F02 đã khai ở §7.3.** Thêm `if sys.argv[1:]: build_parser().parse_args()` cuối `launcher.py` vẫn nhận phiếu nghỉ 499. `t1`, `t16`, `t18` nền qua, nhưng chạy riêng `--ban-kinh-con '[]' t1_rc_gop` chuyển từ rc 0 với một `BKCON` đủ 61 ca sang rc 2, mất bản ghi vì `t18` nạp launcher. Rủi ro đã khai có thể làm hỏng cả tiến trình con.

## C. Bảng lớp

Nguồn lượt 4 `a09f127f4c7cdda734601e6e7546b2a838d6fa4d` và lượt 5 trên SHA đầu báo cáo. Phép kiểm đóng lớp theo A–B.

| class_slug | Finding | Cao nhất mở |
|---|---|---|
| phu-thuoc-thuc | F02 | Đóng |
| doi-chieu-log | F05 | Đóng |
| phu-bang-tuan | F06 | Đóng |
| ngoai-le-gate | F07 | P2 |
| dieu-kien-chon-canary | F11 | P2 |
| cay-nguon-phep-do | F12 | Đóng |
| mau-lich-su | F13 | P3 |
| so-khop-nhanh-dich | F14 | P2 |

F07 xuất hiện lần thứ năm. **Dừng cứng, tách packet theo ADR-0069 Q3–Q4.**

## D. Bằng chứng

**Passed**, Linux, Python 3.12/3.13, rc 0.

- `python3 ops/cong_cu_chon_test.py` đạt 13/13 và 77/77.
- `--mot-ca` đạt t56, t111, t114, y04, y12, y13, y17. Đã khắc phục hai Git object thiếu khi chạy t56.
- 798 neo áp được, 111 nhắm workflow. Sổ 46/46, ba chốt Ruff và `actionlint` sạch.
- Gốc rỗng chuyển 8/8 mảnh sang lệnh cũ. Gom 499 bản ghi giả rc 0.

**Failed** gồm phản chứng bảng B. **Skipped** không có. **Not_run** gồm ba bộ toàn phần bị giới hạn, Windows và Actions thật. **Not_measured** gồm thời lượng CI, biểu thức trên runner thật và vận chuyển artifact xuyên attempt.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`. Kho nguồn sạch.

Đã ghi `/dev/shm/dk/g5rv/runs/88936d77/ket-qua.json`. `python3 .claude/dev/packet_loop.py kiem-verdict` kèm `--truoc` trả **HỢP LỆ**, rc 0.

## E. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`. Chốt **required**. Miễn xét riêng theo exact SHA.

KET_LUAN: changes_requested
