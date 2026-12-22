SPEC_SHA256 19c2c17650636028a48bea2dba85e82f37aae20ddb6ed34fcc8b0a539c27eba1
VERDICT approve

Phạm vi review gồm T1 (CLI ngoại tuyến), chốt Claude trong B và Skill. Tôi không thấy lỗi nào về tính đúng, biên bảo mật hay khả năng kiểm thử đủ nặng để chặn.

**Lý do chấp thuận**
- Bảng ánh xạ là tập đóng. Mọi cặp ngoài bảng, kể cả `DAT` đi với sai lý do, đều về `internal_error`/15. Chỉ `DAT/exact_entry` cho mã 0 và qua được chốt B, nên lỗi luôn dẫn tới chặn.
- Trust và metadata lấy từ cùng một phép quan sát. Spec kiểm số lần đọc file và có ca symlink ở T1.1, nên output không thể ghép hai đích khác nhau.
- B đọc lại trust ngay tại chốt và ràng buộc env/cwd/user với `_phong`. Cờ bỏ probe không vượt được chốt. Probe và task spawn được đếm riêng.
- Output không lộ nội dung tệp, giá trị env hay argv bị từ chối. Với UNC, spec nói rõ chỉ cam kết "không chủ động gọi mạng".

**Ghi chú không chặn**
1. §2, `--workspace ""`: cần nói rõ đây là lỗi cú pháp (mã 2) hay `workspace_invalid` (15), nhất là với `codex`/`agy`. Ảnh hưởng: hai cách hiểu cho hai mã thoát khác nhau. Test: thêm vào T1.2 ca chuỗi rỗng cho cả ba agent.
2. §2, đối số lặp (ví dụ `--agent` hai lần): nên quy định từ chối với mã 2 và thêm test tương ứng.
3. §3, Windows không casefold nên có thể ra `entry_missing` giả. Kết quả vẫn an toàn vì chặn, nhưng Skill nên giải thích trường hợp này.
4. Chế độ hiển thị cho người đọc nên khẳng định dùng cùng mã thoát như bảng. Test: so mã thoát giữa có và không có `--json`.

Dòng SHA được giữ nguyên theo yêu cầu. Tôi không dùng công cụ nên chưa tự tính băm; người tích hợp cần đối chiếu SHA với đúng bản đã review.
