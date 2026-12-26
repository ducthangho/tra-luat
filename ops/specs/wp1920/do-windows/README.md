# Đo Windows cặp (ADR-0060 M3) cho wp1920

- Máy DESKTOP-T9R33P2, Python 3.12.10, 26-12-2026, khoá giữ từ 02:36Z tới 04:44Z. Một lệnh `m3_1919_1920.py`, chung một nền cho wp1919 và wp1920.
- Nền `c404dd5c7673b923dd0a7e37f5acb8da66468a68`, ứng viên `c7ba0c5e7630b658828717630045f1e996e1fb12`. Phạm vi: trọn ca nền của `lease_publish_test.py`, trừ ca chỉ chạy trên Linux. Không đo lượt đột biến trên Windows.

| đạt / đỏ / bỏ qua | nền | ứng viên |
|---|---|---|
| `lease_publish_test.py` | 336 / 2 / 13 | 337 / 2 / 13 |

- (a) Đủ hai lượt, đủ danh sách ca. `t131`, `t139`, `t260`, `t308`, `t309`, `t313` đều đạt trên ứng viên. `t313` trên Windows chỉ đo phần giả.
- (b) Không có ca đỏ mới, không có ca bỏ qua mới, không mất ca nào.
- (c) Các ca đỏ nằm trong tệp thuộc write set: chủ kho quyết.
- 2 ca đỏ, cả hai bên như nhau: `t40` (máy không có `unzip`), `t125` (lượt con quá 1.900 giây).
- 13 ca bỏ qua, cả hai bên như nhau: ca theo sổ `SO_BO_QUA` trên Windows.

`ket-qua.json`: kết quả từng ca của hai lượt, lý do đỏ (đường dẫn máy đã lược).
