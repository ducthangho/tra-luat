# wp1901 dừng ở r4, việc còn lại tách sang packet kế nhiệm

Ngày 26-12-2026 (UTC). Nền `208b803`. Đặc tả r4 sha256 `c3fdb6bff494f96d720305ad57226741ded56561c5686d376b7e6d7030db885f`, chưa đóng băng, không cấp lease.

## Vì sao dừng

ADR-0069 Q4 mục 4: hai chuyển tiếp liên tiếp đóng dưới một nửa số lớp đang mở. Đếm từ ba bản ghi ở `review/verdict_lop/`: lượt 1 sang 2 đóng 3/10 lớp, lượt 2 sang 3 đóng 3/7. Dừng cứng này độc lập với trần revision, nên không đi tiếp bằng r5.

Phiên đã tự chạy lại sáu phản chứng của lượt 3 trên mã T (`91b1624f`), cả sáu tái hiện: F02 ba dạng, F05, F19, F22. F20, F21, F23 lấy từ verdict, phiên chưa tự chạy lại.

## Đề xuất chia

| thứ tự | nội dung | mục của r4 | finding mang theo |
|---|---|---|---|
| 1 | gương lệch thì fetch lại; đọc GitHub khi không có `gh` | G8, G6 | F22 |
| 2 | nhận đúng thứ phải giữ: kho đang cho mượn, worktree, tệp mà git không báo | G7 | F02, F19 |
| 3 | cách gỡ, xử lỗi từng mục, sao lưu và đo tuổi | G1 tới G5, G9 | F05, F20, F21 |

F23 (nghiệm thu) áp cho cả ba. Gói 1 không đụng đường xoá trên máy. Gói 2 chỉ được làm công cụ giữ nhiều hơn. Gói 3 làm sau gói 2; chỉ khi cả ba xong mới chuyển lịch hai máy khỏi bộ bọc. Tới lúc ấy hai máy tiếp tục chạy mã B với bộ bọc.

## Lịch sử lớp phải mang sang

Lớp có từ hai lần xuất hiện: `kho-muon-doi-tuong-khong-duoc-giu` (3), `xoa-tac-dong-dich-lien-ket` (3), `phan-loai-loi-va-trang-thai-tung-ung-vien` (3), `nghiem-thu-khong-phu-tung-chot` (3), `ban-sao-luu-khong-phuc-hoi-du` (2), `chay-kho-khong-co-bien-ghi-ro` (2), `neo-commit-bi-xoa-cung-clone` (2), `pham-vi-chot-giu-thu-muc` (2). Theo ADR-0069 Q3, mỗi lớp ấy được tính là đã có đúng hai lần ở packet kế nhiệm.
