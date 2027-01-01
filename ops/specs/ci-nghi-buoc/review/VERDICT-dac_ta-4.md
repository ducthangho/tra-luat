ket_luan: approve

doi_tuong_sha256:
- `ci-nghi-buoc-r4.md`: `a6ae8104a1d1ee15b5d036652bb0a0d5e88b62eaeb5f3aff0df5c129403a673b`
- `ban-ma-r4.patch`: `7be984ac1307e4e46d628b87b81ebf918345d1c5dfe38fe49762c0e338a2562d` (khớp `ban_ma_sha256`; bằng đúng `git diff origin/master HEAD` của cây đọc, HEAD `2f6e1d1d`, nền `d1e2a19f`)

Lượt 4, 31-12-2026, tới 18:30Z, máy cloud Linux. Đo trên bản clone riêng, đã xoá. Hai băm đo lại trước khi kết luận, không đổi.

Còn mở: 0 P0, 0 P1, 0 P2, 3 P3 (F17, F18, F19). Không cái nào buộc ra revision mới.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Id | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F15 (P3) | ĐÃ VÁ THẬT | Mục 6 và mục 8 điểm 7 nay nói PR gắn nhãn `windows` cũng nghỉ trên nhánh Windows và không có lượt bù. Đúng với `outputs.os` của `chuan-bi`: `push` chỉ ra `ubuntu-latest`; `workflow_dispatch` mặc định ra hai nền và `phan_loai_nghi` trả rỗng với sự kiện ấy |
| F16 (P3) | ĐÃ VÁ THẬT | Câu "`master` lúc 13:50Z" đã bỏ. Câu thay thế về lease `ci-nghi-buoc-r3-g1` buộc đo lại lúc cấp lease mới; nhánh lease ấy có trong bản sao cục bộ |

M-01 (P2, `cap-mot-la-khop-tien-to`, review mã lượt 1): đã vá thật. 568 biến thể gần giống của 29 mục (thêm đuôi, thêm `/a.py`, bỏ ký tự cuối, đổi hoa thường, dấu chấm hay dấu cách cuối, `./`, `../`, `/` đầu, tệp trùng tên thư mục và ngược lại), mỗi cái đo một mình và đo kèm một tệp `docs/`: không cái nào cho nghỉ. Tên rỗng, `docs/`, `docs//a`, `ops/../LICENSE` cũng trả rỗng. Chiều ngược lại: 28 mục cấp một thật đều nằm trong bảng, 0 trên 20.750 tệp của kho bị coi là lạ. Bảng có thêm `README.md` chưa có trong kho; vô hại vì tệp ấy nằm trong nhóm gói.

M-02 (P3, `y17-chi-thay-ten-tep-duoi`): vá phần chính, còn sót dạng viết, xem F19. `import gate_lifecycle`, tức chỗ duy nhất đang có thật trong mười bước, nay được `y17` thấy: thu hẹp bảng còn `gate_lifecycle_test` thì ca đỏ.

## Finding mới

### F17 · `loi-khai-rong-hon-phep-do` · P3
**Chỗ:** mục 1 ("Khi gói `registry-chon-bo` cũng đã land…", "trung vị vẫn 50,5 phút, vì `gate-registry` là job xong cuối"), mục 5 ("hai gói land trước sau thế nào cũng được"), mục 6.
**Lỗi:** gói ấy đã land: PR #2226, merge `8bd1021`, là tổ tiên của chính `base_sha` d1e2a19 của r4. Lời khai còn viết như việc tương lai.
**Ảnh hưởng:** chỉ là số dự báo và câu chữ. Bảy hàm A5 chạy lại trên nền mới đều rỗng, nên hai gói không vướng nhau.
**Vá:** khi trình duyệt băm nói một câu: `registry-chon-bo` đã land, nên số đáng nhìn là khoảng 27 phút có gói này so với 38 phút không có.

### F18 · `loi-khai-rong-hon-phep-do` · P3
**Chỗ:** đoạn mở đầu r4 ("r4 chỉ vá chỗ ấy, thêm một chốt nhỏ ở `y17`, và sửa hai câu khai").
**Lỗi:** thiếu hai chỗ đổi có thật: `base_sha` (d5ed5b2e sang d1e2a19) và A2. r3 đòi trọn bộ đột biến trước review; r4 chỉ đòi 27 cái, trọn 792 dời sang CI của PR. Ô A2 có viết rõ, đoạn tóm tắt thì không.
**Vì sao chỉ P3:** cách làm ấy hợp `ADR-0072` (xem dưới), và ô A2 không giấu gì.
**Vá:** nói thêm một câu khi trình duyệt băm.

### F19 · `y17-chi-thay-ten-tep-duoi` · P3
**Chỗ:** biểu thức `(?:\bimport|\s-m)\s+(\w+)` trong `y17`.
**Lỗi:** bốn dạng còn lọt, đo bằng đột biến trên `ci.yml`: `from packet_loop import main`, `import gate_lifecycle as gl, packet_loop`, `python -mpacket_loop`, `python -m ops.lease_publish`.
**Vì sao chỉ P3:** không bước nào trong mười bước dùng bốn dạng ấy. Muốn thêm thì phải sửa `ci.yml`, tức PR chạy đủ và có người review. r4 cũng không khai là bắt hết.
**Vá:** để gói sau, ví dụ bắt thêm `from\s+([\w.]+)\s+import` và danh sách cách nhau bằng dấu phẩy.

## BẢNG LỚP

| Lớp | Finding | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|
| `loi-khai-rong-hon-phep-do` | F16, F17, F18 | F16 đóng, còn P3 | Đối chiếu lời khai với lịch sử của `base_sha` và với `diff` r3, r4 |
| `y17-chi-thay-ten-tep-duoi` | M-02, F19 | còn P3 | Đột biến từng dạng gọi mô-đun |
| `cap-mot-la-khop-tien-to` | M-01 | đóng | 568 biến thể, mọi mục cấp một thật |
| `khai-lech-protocol-thieu` | F15 | đóng | `outputs.os` với điểm 7 |

Lớp `loi-khai-rong-hon-phep-do` đã có mặt ở cả bốn lượt đặc tả (F08, F12, F16, nay F17, F18), `khai-lech-protocol-thieu` ở ba lượt đầu. Theo `ADR-0068` Q1 mục 7, phiên giữ việc phải ghi sổ `xet_lai_cach_lam` nếu chưa ghi. Đề xuất: không ra revision để vá câu chữ; nói F17, F18 trong tin trình duyệt.

## Đã kiểm và đạt

- **So r3 với r4:** bản vá chỉ khác ở `CAP_MOT_DA_BIET` và điều kiện dùng nó, một dòng `y17`, ba dòng `tng1`, hằng `_NG_CM`, hai neo sửa theo và hai đột biến mới; còn lại là số dòng của khối. Phần `ci.yml` giống hệt. Ba bảng `NGHI_CHUNG`, `_GOI`, `NHOM_NGHI` không đổi.
- **Số:** numstat 39/11, 49/1, 212/55, tổng thêm 300; 792 đột biến, 27 tên `ng_*`, không trùng tên; không đột biến nào ngoài `ng_*` có đích `tng1`, `tng2`, `y17`. `git diff --check` sạch.
- **27 đột biến `ng_*`:** 27 bị giết đúng ca đích, tự chạy lại.
- **14 đột biến tự viết:** 8 bị giết (bỏ nhánh tên tệp, `rfind`, bỏ phân biệt thư mục với tệp, tệp so tiền tố, tập thành chuỗi, thêm `requirements-dev.txt`, thu hẹp bảng của `gate_lifecycle`, `python -m packet_loop`). 6 sống: bốn ở F19, và hai cái cho `tng1` là so không phân biệt hoa thường và bỏ dấu chấm cuối. Hai cái sau chỉ là thiếu ca thử; mã thật đúng ở cả hai (đo ở M-01), nên không ghi thành finding.
- **Ca:** `y17`, `tng1`, `tng2`, `tng3`, `y09`, `y12`, `y13`, `t17`: rc 0. **A5:** cả bảy hàm rỗng trên nền mới.
- **Nền mới và A10:** từ d5ed5b2e tới d1e2a19 không commit nào chạm ba tệp của gói. `ops/lease_publish.py` và bộ test của nó có đổi; đọc diff thì phần thêm không đọc tệp mới nào của kho ngoài bảng, nên không chạy lại A10 là chấp nhận được.
- **Luật chạy lại A2:** hợp `ADR-0072`. Q2 cho bộ quá hai phút chỉ chạy ca liên quan trước review. Bất biến (a) đòi "các cổng đặc tả", và đặc tả tự đặt lượt trọn bộ ở `gate-ops` của PR; PR này chạm `ci.yml` nên lượt ấy không nghỉ được. Selftest trọn bộ của `tl.py` sau approve, trước push vẫn phải chạy. Lượt 790 của r3 thuộc SHA khác, chỉ là thông tin, không thay A6.
- **Lệch protocol ở mục 8:** r4 không sinh lệch mới; đủ.

## Chưa đo được

- Trọn 792 đột biến và trọn 158 ca trên r4 (theo ràng buộc của lượt này); lời khai 158 trên 158 ở `ket-qua-thu.md` chưa tự kiểm.
- A10 trên nền mới; A6 tới A9; Windows; `actionlint`, `shellcheck`, `pwsh`.
- Trạng thái lease trên GitHub, lời chủ kho, số REST ở mục 1 và 4.
