# wp1813 r2 · review đặc tả lượt 2 (kiểm lại hẹp)

Reviewer: phiên Claude phụ trong cùng phiên soạn đặc tả, chỉ đọc, cùng họ model với người soạn. Đây không phải review khác họ. Bản tóm tắt do phiên soạn chép lại; giờ làm tròn tới phút.

- Đối tượng: `ops/specs/wp1813-r2.md`, SHA-256 `5e79e8ea0267b8811ded71218a3b6b920610a94468e9dddae4e41471d1e54aca`.
- Kết luận: **approve** (0 P0, 0 P1, 0 P2, 1 P3 mới).

| ID | Nhãn | Bằng chứng |
|---|---|---|
| F-01 | ĐÃ VÁ THẬT | A9 so dãy theo thứ tự; A4, A5 đòi tập ID T = B + ID mới của T1. Xoá một dòng @ca: so dãy khác, so tập vẫn bằng. |
| F-02 | ĐÃ VÁ THẬT | A9 tách B..C (so dãy với T1) khỏi C..T (hunk L1, L2, finding có ID). |
| F-03 | ĐÃ VÁ THẬT | can_cu nói tách được và nêu cái giá; đo +534/-48, T1 +510/-43. |
| F-04 | ĐÃ VÁ THẬT | Có câu kế thừa r1 và đặc tả cha, đủ các nghĩa vụ; A5 ghi môi trường F. |
| F-05 | ĐÃ VÁ THẬT | Reviewer phải khác họ claude và openai, khai model_family kèm mức bằng chứng; câu đọc lại trước land đã trở lại. |
| F-06 | ĐÃ VÁ THẬT | Mục tiêu 2 và A8 phủ mọi lý do p chưa thoát. |
| F-07 | ĐÃ VÁ THẬT | Duyệt băm cho đúng một cặp, từ cặp thứ hai hỏi E2. |
| F-08 | ĐÃ VÁ THẬT | Đã thêm, khớp wp1803 ma-2.json. |
| F-09 | ĐÃ VÁ THẬT | Có permalink c66b07bd, nhóm ID và bốn ca lai. |

**N-01 · P3 · `spec-nghiem-thu-ghep-khong-phu-tep-ngoai-T1`**: A9 không có phép đo riêng cho câu "C không sửa tay" ở tệp ngoài T1. Xử lý lúc bàn giao, không đổi băm: `git merge-tree --write-tree B T1` phải bằng tree của C.

Không đo: Windows, trọn `launcher_test.py`, selftest.
