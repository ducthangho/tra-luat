# wp1813 r2 · review đặc tả lượt 1

Reviewer: phiên Claude phụ trong cùng phiên soạn đặc tả, chỉ đọc, cùng họ model với người soạn. Đây không phải review khác họ. Bản tóm tắt do phiên soạn chép lại; giờ làm tròn tới phút.

- Đối tượng: `ban-luot-1.md`, SHA-256 `81dd66513a2b6f6e216a6c8b5706253aaacc60242e3a4c38245628a4fcb6e21d`.
- Kết luận: **changes_requested** (0 P0, 0 P1, 5 P2, 4 P3).

| ID | Lớp | Mức | Nội dung |
|---|---|---|---|
| F-01 | `spec-nghiem-thu-xanh-gia` | P2 | A9 so tập dòng +/- nên bỏ sót xoá dòng @ca và đổi chỗ dòng. |
| F-02 | `spec-tu-mau-thuan` | P2 | A9 đỏ với cả bản vá hợp lệ sau review, trái phần dư của nang_tran. |
| F-03 | `spec-can-cu-nang-tran-sai` | P2 | can_cu nói sai rằng L1, L2 không tách ra trước được. |
| F-04 | `spec-ke-thua-r1-bo-sot` | P2 | Bỏ nghĩa vụ của r1 mà không nói (môi trường F, Ubuntu CI, đột biến g4, spawn=DO, niêm phong, M3(c)). |
| F-05 | `governance-executor-and-reviewer-assurance-conflict` | P2 | Đổi executor sang claude mà không chốt họ model của reviewer, bỏ câu chủ kho đọc lại trước land. |
| F-06 | `kiem-thu-va-dot-bien-bo-sot-nhanh-khong-job` | P3 | L1 chỉ dừng mẹ khi thiếu khoá. |
| F-07 | `spec-tu-dat-diem-dung` | P3 | Đòi xin suất cho cả cặp A5 đầu tiên. |
| F-08 | `spec-hinh-dang-ke-thua-thieu` | P3 | Thiếu hai lớp lỗi của wp1803 ma/2. |
| F-09 | `spec-dan-chieu-khong-du` | P3 | Dẫn review #1823 mà không có link hay nhóm ID. |

Không đo: Windows, trọn `launcher_test.py`, selftest.
