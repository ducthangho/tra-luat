ket_luan: request_changes

### Bảng lớp phân loại Finding (ADR-0060 & ADR-0068)

| Class Slug | Mức | Lỗi/Rủi ro |
|---|---|---|
| `lo-hong-committer-date-c2` | P0 | Lỗ hổng cho phép vượt rào rút hạn lease qua việc giả mạo thời gian commit. |
| `ls-remote-mang-c2` | P1 | Phụ thuộc kết nối mạng của `ls-remote` chặn oan cổng D5 ở môi trường offline/CI. |

### Các phát hiện (Findings)

**F01 (lo-hong-committer-date-c2) - P0**
*   **Tệp:** `.claude/dev/packet_loop.py` : 4240-4243
*   **Mô tả:** Lỗ hổng cho phép kẻ tấn công gia hạn lease vô thời hạn bằng cách giả mạo biến môi trường `GIT_COMMITTER_DATE` lúc tạo commit nhả lease. Hàm `_d5_nha_that` lấy `luc_commit` từ `%cI` (committer date) và kiểm tra `han_sau <= luc_commit + D5_DUNG_SAI_RUT_HAN`. Người dùng có thể đặt `GIT_COMMITTER_DATE` vào tương lai xa (ví dụ năm 2030), khiến `luc_commit + 20 phút` cũng ở năm 2030, giúp thoả mãn kiểm tra này cho bất kỳ `han_sau` nào (chỉ cần `< han_truoc`). Hệ quả là không thể ép nhả lease đúng hạn.
*   **Bằng chứng:** Mã lấy `%cI` qua `datetime.fromisoformat(luc.decode().strip()).astimezone(timezone.utc)`. Biến này hoàn toàn chịu sự kiểm soát của người chạy `git commit` qua `GIT_COMMITTER_DATE`.
*   **Đề xuất:** Cần giới hạn chặn các commit có `luc_commit` lớn hơn thời gian hiện tại (`luc_commit <= datetime.now(timezone.utc) + dung_sai`). Như vậy, nếu cố tình giả mạo thời gian vào tương lai để vượt rào, commit sẽ bị chặn.

**F02 (ls-remote-mang-c2) - P1**
*   **Tệp:** `.claude/dev/packet_loop.py` : 4215
*   **Mô tả:** Lệnh `git ls-remote origin` trong hàm `_d5_ref_giu_tren_may_chu` yêu cầu mạng. Khi CI hoặc cổng kiểm tra `kiem-dong-wp` chạy trong điều kiện offline (hoặc GitHub sập mạng, hoặc origin bị trỏ lỗi), `ls-remote` sẽ trả về `rc != 0`, làm hàm trả về `False`. Điều này khiến `kiem-dong-wp` chặn oan bằng mã lỗi `RC=12` (thiếu D5) dù lease đã nhả và commit đã được giữ hợp lệ bằng tag/branch trong kho.
*   **Bằng chứng:** Khi dựng kho bare giả và chạy thử với mạng hỏng, hàm trả về `False`. Khi ngắt mạng (`git remote set-url origin hỏng`), `kiem-dong-wp` báo thiếu D5 và trả về `RC=12`. Khi có mạng/môi trường giả lập đúng, `RC=0`. (Tag có chú thích vẫn qua được nhờ `for-each-ref` và `ls-remote` đều xuất `<tag_oid>`, nên không bị chặn oan).
*   **Đề xuất:** Thêm xử lý lỗi/fallback: nếu `ls-remote` thất bại do mạng nhưng commit đã được thấy trong `refs/remotes/origin/` cục bộ (đã fetch trước đó), thì vẫn nên cho phép; hoặc cảnh báo tuỳ theo chính sách CI offline của kho.

### Phép đo đã chạy (A-G)

*   **A & D. Test tự động (`ops/don_rac_test.py`):** Đã chạy qua `GIT_CONFIG_NOSYSTEM=1 python3 ops/don_rac_test.py`. Kết quả xuất ra đúng 4 dòng tổng như sau:
    *   `CA: 65/65 dat`
    *   `DOT BIEN: 82/82 bi giet dung ly do`
    *   `TU KIEM PHAN HANG: DAT (2 dot bien)`
    *   `TONG: DAT`
    (Các ca c21g–c21l đo đúng nội dung tuyên bố, ca c21k/l đo hạn giờ thực không gặp lỗi chập chờn nhờ dung sai lớn 20 phút bảo vệ thời gian trễ của máy. Mọi đột biến đều giết đúng ca liên quan).
*   **B. Phân tích `_d5_ref_giu_tren_may_chu`:** Đã dựng kho bare giả để kiểm chứng. Kết quả: tag có chú thích không bị chặn (vì cả `for-each-ref` và `ls-remote` đều trả về `tag_oid` dòng đầu); khoảng trắng trong ref bị Git chặn trước lúc tạo; `refs/remotes/origin/HEAD` bị loại bỏ an toàn. Lỗi duy nhất là khi `ls-remote` mất mạng (F02).
*   **C. Kiểm tra H2 (Dung sai):** Giới hạn 20 phút là chính xác. Tuy nhiên, việc sử dụng `%cI` gặp lỗ hổng giả mạo qua biến `GIT_COMMITTER_DATE` (F01).
*   **E. Lệnh SKILL H3/H4:** Đã kiểm tra CLI thật và mọi tham số CLI (`ops/don_rac.py nhanh --help`, `pr --help`, `kiem-dong-wp --help`, và YAML) đều khớp hoàn toàn, không có lỗi lạm dụng tham số. Lệnh `doctrine-scan` trả về sạch (0 chỗ chép doctrine).
*   **F. Phép đo N2 (`kiem-dong-wp` WP1790):** Đã lấy lease `wp1790-r1-g1-claude` từ tag `luu-tru/ops/wp1790-g1-lease` và tái tạo bản ghi M8 / don_rac JSON từ kho. Khi chạy có kết nối (đến repo local bare/mock): cổng thông qua `RC=0`, `D2b ĐẠT`. Khi chạy offline giả lập (`origin` hỏng): cổng báo `RC=12` và chặn D5 (khớp với F02).
*   **G. Đặc tả write_set:** Delta so với base `01c8fdab0` đúng 3 tệp (`packet_loop.py`, `SKILL.md`, `don_rac_test.py`). Kích thước thêm 131 dòng (đạt trần sensitive ADR-0053). `ruff --select F` trả về delta 0 (3 lỗi F841 đã có sẵn trong base, không thêm lỗi mới).
