Reviewed head: a09f127f4c7cdda734601e6e7546b2a838d6fa4d

**Yêu cầu sửa r4.** Còn 4 finding thuộc 4 lớp, gồm 3 P2 và 1 P3.

Tree `ae69dfc2ed9486f9013bb4048080199c953d866f`. Băm đặc tả và bản vá khớp. Áp bản vá vào bản sao `HEAD~2` cho cả năm tệp trùng `HEAD~1`.

## A. ĐỐI CHIẾU LƯỢT TRƯỚC

- **F02 — VÁ HỜ.** Ba tên nhiều dấu chấm đã được nghỉ. Liên kết thư mục `ops/lease_publish_test` vẫn lọt, làm `t5_thoat_som` chuyển từ `giet_that` sang `tin_dung_gia`.
- **F05 — ĐÃ VÁ THẬT.** Phiếu 496 và 499 đều gom được khi đồng nhất. Dòng nghỉ không còn khai tổng. Log trộn hoặc chèn số vào dòng gom đều `not_measured`. Phép âm đạt 9/9.
- **F06 — ĐÃ VÁ THẬT.** `luot_tuan` bắt cả hai giá trị biến kế thừa, ma trận bool, đổi lịch, bỏ dispatch và `merge-multiple: 1`. Gom trộn 496/499 trả rc 1.
- **F07 — VÁ HỜ.** Đủ chín nhóm trong bảng. Đo 24/24 đường dẫn đúng quyết định của tệp bọc. Lỗi bộ phân loại phía trước vẫn có thể dẫn tới nghỉ.
- **F11 — VÁ HỜ.** `404dc4ee` đã bị loại khỏi A9. A10 vẫn chọn được lượt đường nhanh không chạy mảnh.
- **F12 — ĐÃ VÁ THẬT.** Nguồn từng phép đo đã tách. `70d6748` và G lệch 14 tệp, chỉ `ci.yml` trong chín tệp của bảng.

## B. Finding còn mở hoặc mới

| Mã | Mức | class_slug | Tệp:dòng | Phản chứng và cách vá |
|---|---|---|---|---|
| F02 | P2 | `phu-thuoc-thuc` | `ops/cong_cu_chon.py:43–50,71–74` | Tạo `ops/lease_publish_test → ../docs/pkg` có `__init__.py`. Python 3.12 và 3.13 nạp package ấy, ca đích nhận tín dụng giả nhưng bộ chọn cho nghỉ. Đổi đích hoặc xóa liên kết cũng lọt. Ngược lại `ops/sys.py` buộc chạy đủ dù `sys` là built-in. Kiểm nguồn import, liên kết và đích trên cả hai cây. |
| F07 | P2 | `ngoai-le-gate` | Đặc tả:118–126, `ci.yml:85,103–123,681–688` | Giả lập `phan_loai` không đọc được diff, kết quả `day_du`. Với commit sửa launcher và `CLAUDE.md`, tám mảnh và gom vẫn nghỉ rc 0. `ops/leases/x.yaml` riêng lẻ đi đường nhanh. Phân biệt lỗi từng bộ chọn, truyền trạng thái đo được hoặc khai ngoại lệ tương ứng. |
| F11 | P2 | `dieu-kien-chon-canary` | Đặc tả:93–94, `cong_cu_chon.py:50–61` | Thêm `ops/specs/.audit.md` cho `duong_nhanh`, nhưng `quyet_dinh` trả chạy đủ. Thiếu run cũng luôn trả đủ. Nạp trước `ci_duong_nhanh` làm số merge chạy đủ tăng từ 23 lên 27. Cả A9 và A10 cần loại đường nhanh, truyền run thật, dùng tiến trình sạch tương đương CI và tách lỗi đo khỏi đối chứng. |
| F13 | P3 | `mau-lich-su` | Đặc tả:35,107,128,146 | Chín push hồ sơ đã đi đường nhanh trước bản vá. Dựng merge hợp lệ có base tiến thêm sửa `cong_cu.yaml`, PR chỉ sửa tài liệu. PR chạy đủ, push được nghỉ. Giới hạn phát biểu về chạy đủ và chỉ tính 340 phút khi cả hai lượt đủ điều kiện nghỉ. |

## C. Bảng lớp

Nguồn lượt 3 `53597193808f89ad61909b27f235967009ec1f47`, lượt 4 trên SHA đầu báo cáo. Phép kiểm đóng lớp và hướng vá theo bảng A–B.

| class_slug | Finding | Cao nhất mở |
|---|---|---|
| goc-diff | F01 | Đóng |
| phu-thuoc-thuc | F02 | P2 |
| nguon-phieu | F03 | Đóng |
| che-do-nghi | F04 | Đóng |
| doi-chieu-log | F05 | Đóng |
| phu-bang-tuan | F06 | Đóng |
| ngoai-le-gate | F07 | P2 |
| goi-tay-day-du | F08 | Đóng |
| mau-lich-su | F09, F13 | P3 |
| allowlist-ghim-bam-tep-khac-khong-canh-head | F10 | Đóng |
| dieu-kien-chon-canary | F11 | P2 |
| cay-nguon-phep-do | F12 | Đóng |

Đóng 3/6 lớp cũ. F02 và F07 xuất hiện lần thứ tư. Áp ADR-0069 Q3–Q4, không có revision thứ năm.

## D. Bằng chứng

**Passed**, Linux, Python 3.13.18, rc 0.

- `python3 ops/cong_cu_chon_test.py` đạt 13/13, 73/73.
- `python3 ops/danh_gia_gate_test.py` đạt 30/30, 40/40.
- `--mot-ca` đạt y04, y13, t114, wx02, wx04, wx05.
- 792 neo hợp lệ, 111/111 đột biến workflow qua các lượt đo. Đã khắc phục thiếu Git object trong bản sao thử.
- Sổ 46/46, ba chốt Ruff, actionlint sạch.
- F01, F03, F04 không thụt lùi. F08 dispatch mặc định đi nhanh, ép `day_du` đúng. F09 tái đo 138 merge, 9 nhanh, 23 đủ, 106 nghỉ. F10 băm `85ad8387…` khớp, giữ đủ bốn băm cũ.

**Failed** gồm phản chứng bảng B. **Skipped** không có. **Not_run** gồm ba bộ toàn phần bị giới hạn, Windows và Actions thật. Chưa đo vận chuyển artifact xuyên attempt hoặc thời lượng CI.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`. Checkout nguồn không có delta quan sát được.

## E. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`. Chốt **required**. Miễn xét riêng.

Đã ghi đúng `/dev/shm/dk/g5rv/runs/233c9760/ket-qua.json`. `python3 .claude/dev/packet_loop.py kiem-verdict` kèm `--truoc` trả **HỢP LỆ**, rc 0.

KET_LUAN: changes_requested
