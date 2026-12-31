# wp1996 dừng và tách

Sau lượt review đặc tả thứ ba ([verdict](review/dac-ta-3/VERDICT.md): 0 P0, 0 P1, 2 P2, 1 P3), hai lớp `kho-muon-doi-tuong-khong-duoc-giu` và `pham-vi-chot-giu-thu-muc` xuất hiện lần thứ năm. Theo ADR-0069 Q4 mục 3 và Q3 mục 2, `wp1996` dừng: không review mới, không lease, không merge. Bản vá [`noi-dung-r2.patch`](noi-dung-r2.patch) giữ làm vật liệu, chưa vào `master`.

Đặc tả gộp hai việc khác nhau, nên mỗi lượt lại có câu của việc này làm hỏng việc kia. Tách theo việc:

| packet kế nhiệm | nội dung | lấy từ r3 | việc phải làm thêm |
|---|---|---|---|
| K1 · giữ thay đổi và kho con mà git không báo | trước khi xoá thật một clone hay worktree: giữ khi git thấy thay đổi mà `git status` không nêu, giữ khi có kho con | G4, G5 | sửa câu về kiểu xuống dòng (F03 lượt 3) |
| K2 · giữ kho đang cho mượn đối tượng | đổi tên thử rồi hỏi git ở các kho khác trước khi đổi tên hay xoá | G1, G2, G3, *Lỗi trong phép thử* | đọc tên remote bằng đầu ra tách byte 0 và chốt `--` trước tên; giữ luôn kho mượn trong lượt mà nguồn của nó được giữ; dựng và đo bố trí clone mượn đủ hạn có commit chỉ còn trong reflog; sửa câu về kho đọc qua tên chờ (F01, F02 lượt 3) |

Bỏ khỏi cả hai, đề nghị ghi nợ vào #2133: tên worktree có ký tự tách dòng (G6 của r3), bản sao lưu dở (G6 của r1), kho nguồn lồng trong worktree, tên gốc bị chiếm.

K1 làm trước: không cần phép thử đổi tên, và không đụng hai lớp đã gây dừng. K2 sau K1.

Đã dùng ba lời gọi Codex. Lớp chép sang mục `hinh_dang_ke_thua` của mỗi packet kế nhiệm, tính là đã có đúng hai lần xuất hiện: `kho-muon-doi-tuong-khong-duoc-giu`, `pham-vi-chot-giu-thu-muc`, `ban-sao-luu-khong-phuc-hoi-du`, `phan-loai-loi-va-trang-thai-tung-ung-vien`, `xoa-tac-dong-dich-lien-ket`, `nghiem-thu-khong-phu-tung-chot`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`.
