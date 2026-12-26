# Đo Windows cặp (ADR-0060 M3) cho wp1919

- Máy DESKTOP-T9R33P2, Python 3.12.10, 26-12-2026, khoá giữ từ 02:36Z tới 04:44Z. Một lệnh `m3_1919_1920.py`, chung một nền cho wp1919 và wp1920.
- Nền `c404dd5c7673b923dd0a7e37f5acb8da66468a68`, ứng viên `b8bdc43611c87b0477e72273818f2bff722e1b14`. Phạm vi: trọn ca nền của `packet_loop_test.py`, trừ ca chỉ chạy trên Linux. Không đo lượt đột biến trên Windows.

| đạt / đỏ / bỏ qua | nền | ứng viên |
|---|---|---|
| `packet_loop_test.py` | 1912 / 13 / 3 | 1913 / 13 / 3 |

- (a) Đủ hai lượt, đủ danh sách ca. 15/15 ca `void_*` đạt trên ứng viên, gồm ca mới.
- (b) Không có ca đỏ mới, không có ca bỏ qua mới, không mất ca nào.
- (c) Các ca đỏ nằm trong tệp thuộc write set: chủ kho quyết.
- 13 ca đỏ, cả hai bên như nhau: 11 ca `wp1315_*`, 2 ca `wp1350_*`, cùng lý do `unsupported native operating system` (#1342).
- 3 ca bỏ qua, cả hai bên như nhau.

`ket-qua.json`: kết quả từng ca của hai lượt, lý do đỏ (đường dẫn máy đã lược).
