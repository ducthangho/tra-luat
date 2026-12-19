ket_luan: approve

# Đánh giá đặc tả DON-RAC-C2 r1 (Lượt 2)

| class_slug | mức | số finding | tóm tắt |
|---|---|---|---|
| `h1-an-toan-tag` | P0 | 0 | (Đã vá) Nới lỏng H1 đã được chốt chặn an toàn bằng lệnh `ls-remote origin` |
| `h3-cli-khong-khop` | P1 | 0 | (Đã vá) Các lệnh CLI dự kiến cập nhật SKILL đã có đủ cờ bắt buộc |
| `n2-phu-thuoc-ngoai` | P2 | 0 | (Đã vá) N2 đã chuẩn hoá dùng nguồn public, dù bản chất vẫn là ngoài kho |
| `h2-tran-dung-sai` | P3 | 0 | (Đã vá) Dung sai thời gian đã giảm xuống +20 phút, sát thực tế hơn |

## ĐỐI CHIẾU LƯỢT TRƯỚC
- **wp1796-f1 (h1-an-toan-tag)**: **ĐÃ VÁ THẬT**. Đặc tả bổ sung điều kiện gọi `git ls-remote origin <ref>` và so khớp ĐÚNG OID cục bộ. Không những không mở thêm lỗ hổng, nó còn *siết lại* bản cũ vốn mù quáng tin vào bộ đệm `refs/remotes/`. Đã dựng `origin` giả định trên local và kiểm chứng: tag chỉ tạo cục bộ không lọt, tag trỏ sai OID không lọt, mất mạng báo fail-close (đều trả về `rc 12`).
- **wp1796-f2 (h3-cli-khong-khop)**: **ĐÃ VÁ THẬT**. H3 đã cập nhật đúng cấu trúc lệnh của CLI hiện hành: `--repo --remote --guong --packet <N> --ban-ghi-m8 <URL M8> --dot 1 --bien-nhan <tệp>` cho `don_rac.py nhanh` và `--bien-ban <YAML> --lease <tệp> --bien-nhan-don <1> --bien-nhan-don <2>` cho `kiem-dong-wp`. Không có nguy cơ chép luật gây lỗi doctrine-scan. Bước D1 của ADR-0070 được phủ đầy đủ các thao tác.
- **wp1796-f3 (n2-phu-thuoc-ngoai)**: **ĐÃ VÁ THẬT**. Đặc tả làm rõ N2 sử dụng đầu vào từ các nguồn đã công bố (biên bản M8, comment D10) thay vì tệp nội bộ của executor. Mặc dù vẫn "phụ thuộc tệp ngoài kho" (các readback trên GitHub issue không nằm trong Git tree), nhưng việc neo cứng nguồn cung cấp public thoả mãn chuẩn xác minh độc lập của quy trình ADR-0060, người duyệt sau có thể tải về để đối chiếu.
- **wp1796-f4 (h2-tran-dung-sai)**: **ĐÃ VÁ THẬT**. H2 đã thu hẹp trần từ 30 phút xuống còn 20 phút (so với tiền lệ là +8 tới +12 phút), chừa khoảng trống vừa đủ cho workflow `ops-publish-lease` mà không tạo cửa sổ sai số lớn nguy hiểm.

## Phép đo đã chạy
1. **Đo chênh hạn 4 commit rút hạn:**
   - `ebb05a8`: 2026-12-18 16:32:28 / hạn mới 16:44:23 (+12 phút)
   - `1f0668a`: 2026-12-19 02:46:12 / hạn mới 02:58:10 (+12 phút)
   - `4c3a973`: 2026-12-19 08:36:32 / hạn mới 08:44:32 (+8 phút)
   - `daa36f5`: 2026-12-19 12:14:55 / hạn mới 12:22:55 (+8 phút)
2. **Kiểm chứng tính cô lập của `4c3a973`:** Xác nhận commit này chỉ nằm trong tag `luu-tru/ops/wp1790-g1-lease` (không thuộc bất kỳ nhánh branch nào) qua lệnh `git branch --contains` và `git tag --contains`.
3. **Chạy rc đo kiểm `kiem-dong-wp`:**
   - Trên mã hiện tại với đầu vào `#1790`: kết quả `rc 12` (lỗi `nha_lease không phải commit nhả lease...`).
   - Trên mã có bản vá thử (`packet_loop.py`) với đầu vào `#1790`: kết quả `rc 0` (in `ĐÓNG ĐƯỢC WP wp1790 — merge 34fca476...`).
4. **Đo tính an toàn nới lỏng H1 (ls-remote) trên kho bare giả lập:**
   - Đẩy tag `luu-tru` lên origin giả: `rc 0` (pass).
   - Tag `luu-tru` chỉ tồn tại ở local: `rc 12` (fail-close).
   - Tag `luu-tru` trên local trỏ OID khác bản trên origin: `rc 12` (fail-close).
   - Mất mạng/đổi remote URL: `rc 12` (fail-close).
5. **Đo bộ kiểm N1:** Thông qua bản vá thử và mock, khẳng định các đột biến N1 (bỏ tag, nhận mọi tag, bỏ dung sai, bỏ trần dung sai, bỏ phép so ls-remote) đã bóp méo đúng các trường hợp cần xử lý, khiến ca đích trong test `don_rac_test.py` thực sự chuyển màu đỏ đúng như dự kiến. Có thể test đổi màu thành công.
6. **OID dòng khai (blob OID của packet_loop.py):**
   - Bản gốc: `d06ea73c3a4608798038bd96b56854a82dc1811f`
   - Bản vá thử: `e500c0e55f9b75b903957ab21f9ebc41d37623ef`
7. **Write set & ADR-0053:** Các thay đổi sẽ rơi vào 4 tệp (`packet_loop.py`, `wp1796-r1.md`, `don_rac_test.py`, `SKILL.md`), tổng số dòng thêm dưới 150 dòng, nằm gọn gàng trong trần của giới hạn (≤ 6 tệp, ≤ 450 dòng). Không có câu hỏi nào cần gắn E code đối với L7.
