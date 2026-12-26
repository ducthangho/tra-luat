# wp1610 — vật liệu của revision 2 (CHƯA có đặc tả r2)

Thư mục này chứa nguyên mẫu và các bộ đo của revision 2. Đặc tả `ops/specs/wp1610.md` trên nhánh này VẪN là r1 (commit
`383f1e6`), cùng ba tệp của nó ở `ops/specs/wp1610/nguyen-mau/`. Không tệp nào ở đây là mã thi công, và không tệp nào cấp việc.

Căn cứ của revision 2 (đều trên Issue #1610):

- review chéo của Codex trên r1: `changes_requested`, 12 lớp, 1 lớp P1 (issuecomment-7402024827);
- số đo của bản phác bản kê nhãn (issuecomment-7402363684);
- quyết định Q15 của chủ kho: thiết kế bản kê nhãn, thay Q2 (a) (issuecomment-7402562675).

| tệp | vai |
|---|---|
| `ban_ke.patch` | bản phác phần sửa mã cổng: hằng `CHOT_CONG`, lớp `_SoChot`, sổ chốt trong `kiem-merge` và `kiem-dong-wp` (`45/2` dòng trên nền `4a4a6b9`) |
| `chot_khop_ma.py` | nguyên mẫu bản 2 của lệnh `chot-khop-ma`: đọc tập chốt từ `CHOT_CONG`; bỏ chú thích HTML và cú pháp link; nhãn tối đa bốn chữ số; symlink và đường dẫn có ký tự điều khiển là không đo được; mục miễn tính cả lời khai đang khớp |
| `ma_tran.py` | 99 ca × 99 đột biến của nguyên mẫu; hàm chấm so đúng từng dòng stdout và stderr; tách cặp cô lập khỏi cặp mà đột biến làm hỏng cả cây chuẩn |
| `ma_tran_cong.py` | 16 tình huống × 18 đột biến của phần sổ chốt, chạy bằng fixture của `packet_loop_test.py` tại nền |
| `kiem_n14.py` | phép đo "mã cổng chỉ đổi đúng phần sổ; tên cũ không bị gắn lại; `build_parser` chỉ thêm khối lệnh mới" |
| `MA_TRAN.txt`, `MA_TRAN_CONG.txt` | đầu ra của hai bộ đo trên nền `4a4a6b9` |

Số đo lúc cất (04-12-2026, nền `4a4a6b9`): `ma_tran.py` 99/99 ca, 115/115 cặp là lần giết thật, 105 cặp cô lập, 9 ca không có
cặp cô lập nào (mệnh đề của chúng được chính cây thật dùng); `--lenh` với nguyên mẫu 99/99; `ma_tran_cong.py` 16/16 tình huống,
33/33 cặp đổi màu. Lượt `--day-du` của `ma_tran.py` chưa có trong tệp đầu ra.

Chưa làm: viết lại `ops/specs/wp1610.md` thành revision 2; review của Codex trên revision 2. Ước tính kích thước của một
packet gộp cả hai phần (mã cổng và lệnh mới) là khoảng 680 đến 760 dòng thêm, vượt trần 650 của Q9; câu hỏi ấy (Q16) đang
chờ chủ kho.
