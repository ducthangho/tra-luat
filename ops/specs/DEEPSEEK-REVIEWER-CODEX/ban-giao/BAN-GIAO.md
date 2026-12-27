# Bàn giao #1992 (`DEEPSEEK-REVIEWER-CODEX` r1) sang Antigravity

Lập 28-12-2026, phiên Claude `session_015GtxragebH5TKh1kG9v1BE`. Sau khi bàn giao, phiên ấy không thi công #1992 nữa.

## Trạng thái
- Mã ứng viên: `437146fec4a133c7de62b369dee7fa55bb476255` trên nền `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`, 2 commit, 7 tệp, 397 dòng thêm (trần 7 tệp / 450 dòng). Chỉ có trong `../ma/ung-vien-437146f.bundle`, chưa push nhánh mã, chưa có PR.
- Ba lượt Codex review mã đều `changes_requested`, cùng finding M01 (P2), chỉ ở bộ test. Không lượt nào nêu lỗi mã sản phẩm. Hồ sơ: `../review/ma-l1` tới `ma-l3`, `../review/verdict_lop/`.
- Packet dừng cứng, chủ kho cho đúng MỘT lượt Codex nữa: https://github.com/ducthangho/tra-luat/issues/1992#issuecomment-8123861902 . Lượt ấy không approve thì dừng và tách packet mới (`ADR-0069` Q3 mục 2).
- Lease g1 đã hết hạn 15:41Z 27-12-2026. Chưa có lease g2.
- Chủ kho xếp #1985 trước #1992 vì cùng hai tệp `.claude/dev/packet_loop.py`, `packet_loop_test.py`.

## Đã đo trên `437146f` (Linux)
| Phép đo | Kết quả |
|---|---|
| ca `ds1899_` | 13/13 |
| đột biến có đích ds1899 | 47/47 giết bằng `ChotDs` (46 `ds*` và `r812_bo_h_check`) |
| đột biến của bộ test `t1992_*` | 9/9 |
| t312, t314 | 50/50, 13/13 |
| cài lỗi vào 63 hàm, hai kiểu | 126 lượt, 9 lượt GIET sai: xem `VA-M01.md` |
| ghép lên mã #1985 (patch-id 6671605153a7) | cherry-pick không xung đột, chưa chạy test trên cây ghép |

Chưa đo: Windows, CI, bộ `packet_loop_test.py` và `lease_publish_test.py` đầy đủ trên `437146f`. Trên máy cloud, `lease_publish_test.py` có năm ca đỏ sẵn ở nền: t136, t139, t222, t231, t235 (Git không báo tên TLS).

## Tệp trong thư mục này
- `VA-M01.md`: phần phải vá.
- `tao_lease_g2.py <sha_nen> <tep_ra>`: sinh lease `wp1992-r1-g2-antigravity`, hạn 24 giờ kể từ lúc chạy.
- `loc.py <kho> 0/1 ca ds1899_` và `loc.py <kho> i/4 db ds r812_bo_h_check`: chạy ca, đột biến chọn lọc. Dòng `TEST-MUT` nghĩa là CHƯA chạy; chạy riêng bằng `tmut.py`.
- `tmut.py <kho> <ten t1992_*>`: chạy một đột biến của bộ test trên bản sao; phải ra `GIET` kèm `ChotDs`. Kho phải commit trước, vì nó clone từ HEAD.
- `sap2.py <kho> i/n KE|UH|AT <tep danh sach ham>`: cài lỗi vào từng hàm; dòng cuối `XAU 0 / N` là đạt. Mỗi lượt để lại nhiều tệp tạm: chạy tối đa 3 tiến trình, chia nhỏ danh sách, theo dõi đĩa và bộ nhớ.
- `wid.py <kho> <ra.json> <tien to...>`: ghi kết quả từng ca, dùng cho cặp nền và ứng viên trên Windows.
- `PROMPT-REVIEW-4.md`: mẫu prompt Codex lượt 4; điền các ô `<...>`, rồi giữ nguyên đặc tả ở cuối.
Các script này viết và chạy trên Linux; trên Windows chưa thử, đặt `PYTHONUTF8=1` và `PYTHONDONTWRITEBYTECODE=1`.
