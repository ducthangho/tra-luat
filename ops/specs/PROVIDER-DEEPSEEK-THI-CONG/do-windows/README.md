# Đo Windows cặp (ADR-0060 M3) cho PR #1917

- Máy: DESKTOP, 25-12-2026. Nền `c423f998134f896196a5a0606337c65df45194d0`, ứng viên `a0a6ab42d3c4e547b7b9d81d21cec228dd455eb5`.
- Phạm vi: trọn ca nền `ops/lease_publish_test.py` và `.claude/dev/packet_loop_test.py`, trừ các ca chỉ chạy trên Linux. Không đo lượt đột biến trên Windows.

| | Nền | Ứng viên |
|---|---|---|
| packet: đạt / đỏ / bỏ qua | 1.903 / 13 / 3 | 1.912 / 13 / 3 |
| lease: đạt / đỏ / bỏ qua | 335 / 2 / 13 | 336 / 2 / 13 |

- (b) Đỏ mới: không có. Tập đỏ hai bên trùng nhau, 15 ca. Mười ca mới của packet (9 `ds1899_*` và `t312`) đều đạt.
- (c) Cả 15 ca đỏ nằm trong hai tệp test thuộc write set: chủ kho quyết.
- 13 ca packet: `unsupported native operating system` (#1342). `t40`: `unzip absent`. `t125`: lượt con quá 1.900 giây.

## Lệch so với (a) "một lệnh"
- `m3_1899.py` chạy nền rồi ứng viên trong một lệnh từ 07:00Z. Nền xong 08:40Z. Máy được khởi động lại từ Explorer lúc 09:47Z khi ứng viên đã có 1.941 ca.
- 52 ca đỏ sinh lúc Windows đang tắt hoặc quá hạn được chạy lại, cùng các ca chưa chạy: `m3b_1899.py`, 390 ca, 10:16Z tới 10:45Z, cùng máy, cùng cây mã. Cả 52 đạt.
- `t131` đỏ một lần ở ứng viên (hết hạn chờ), chạy xen kẽ sau đó đạt 5/5 trên nền và 5/5 trên ứng viên.
- `wp1350_nang_tran_attempts_scoped` ở lượt chạy nốt đỏ vì tiến trình con chết `0xC0000409`; chạy riêng lúc 10:53Z (`m3c_1899.py`) thì đỏ cùng lý do với nền.

`ket-qua.json`: kết quả từng ca, nguồn từng ca, lý do đỏ (đường dẫn máy đã lược).
