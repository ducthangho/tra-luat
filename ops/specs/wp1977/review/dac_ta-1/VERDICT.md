Reviewed commit: ac49f79f07240d7205c15d45edf864ccd0aac1be

**Yêu cầu sửa đặc tả r1.** Còn hai lớp P1 mở. Đã ghi [ket-qua.json](../runs/29ddac29/ket-qua.json) và kiểm bằng `kiem-verdict`, rc 0.

### Kết quả kiểm tra

1. **Danh tính — đạt.** SHA-256 đặc tả `2a5c51bf0b2da133060a29960edca97ad2f0832eb5de985c4755a94ae37d7a0d`. Cha là `fa8ba864155daa9a50d843db01b4c79cdffbd78e`. Diff chỉ thêm `ops/specs/wp1977-r1.md`.

2. **Lỗi gốc — xác nhận.** Trên gương 438 nhánh, luật cũ nhận 436 nhánh cho packet 219. Ba nơi gọi tại `don_rac.py:379,457,620` đều chịu lỗi. Fixture xác nhận luật cũ lên kế hoạch xử lý nhánh, đóng PR và dọn clone packet 8 khi yêu cầu packet 7.

3. **B1–B5 — chưa đủ.** B1 ưu tiên `branch:` và B3 giữ nhánh chung hoạt động trong ca đã đo. B4 nhận PR land chung và chỉ đóng PR riêng. B5 giữ cơ chế dừng khi thiếu lease N. B2 và phạm vi B3 còn hai phản chứng nguy hiểm dưới đây.

4. **Nghiệm thu — cần bổ sung.** Đo lại 23/23 ca đạt, 13/13 đột biến bị giết, không neo hỏng, Ruff F sạch cả hai nền. Gương dựng lại cho kết quả 1488 từ 41 xuống đúng bảy tên và SHA, 1547 từ 337 xuống 1, 1923 giữ 4, 1579 giữ 5. N4 cần thêm đột biến B4 như đặc tả đã thừa nhận và các phản chứng S-01, S-02.

5. **Phạm vi — cơ bản đạt.** Lease wp2003 giữ đúng hai tệp, head `d32c7f8f` sửa `dung_guong`, bản nháp áp sạch. Hai tệp mã thêm 98 dòng, dưới trần 6 tệp/450 dòng. Ba OID ADR khai báo qua kiểm tra lịch sử cục bộ. Hai lượt dự kiến dưới trần 10. Giữ D5 và lịch dọn là phù hợp, nhưng S-01 còn cho phép đóng PR trái D7.

6. **Windows — `not_required`.** Với diff thi công dự kiến, M3 bước 1 không thuộc M8, bước 2 không khớp đường dẫn hay từ khóa, bước 3 không khớp vì có Python, bước 4 chốt `not_required` do dùng Git qua hàm sẵn có. Riêng diff H chỉ Markdown nên dừng bước 3. M9 bắt buộc `full_mutant_audit` cho mã thi công.

7. **Săn thêm**
   - Fast-forward hoặc trùng master làm mất nhận diện, B2 và fixture Git — **KHÔNG PHẢI LỖI** theo hướng an toàn, lịch xét sau.
   - Gộp nhánh lease khác, squash, đổi tên lease hoặc sửa bia mộ, B2 và fixture Git — **LỖI**, S-01.
   - Worktree dùng chung ref hoặc clone trùng SHA, `xu_ly_git` và fixture — **LỖI**, S-02.
   - Nhánh đã bỏ lease vẫn bị nhận qua lịch sử, B2 và fixture — **KHÔNG PHẢI LỖI**, không được chọn.

### Findings

**S-01 · P1 · `suy-chu-so-huu-tu-tep-thua-huong` · dòng 46–53, 64–70.** Squash lease 7 vào master, tạo nhánh đặc tả 8 từ commit lease 7 gốc. Commit gốc vẫn là commit riêng theo B2. Đo được `se_lam` cho tag, xoá nhánh, đóng PR và dọn clone 8. Gộp nhánh lease 7 vào nhánh đặc tả 8 cũng tái hiện. Cần quy định bằng chứng sở hữu độc lập với việc commit lease xuất hiện trong lịch sử, giữ khi không phân biệt được nguồn gốc.

**S-02 · P1 · `suy-chu-thu-muc-tu-ref-dung-chung` · dòng 15, 51–53, 64–65.** `don_rac.py:659–664` nhận mọi worktree nếu tập nhánh cục bộ chung chứa nhánh 7. Worktree checkout nhánh 8 và clone nhánh 8 trùng SHA nhánh 7 đều được ghi `se_lam`. Cần ràng buộc quyền sở hữu từng thư mục theo nhánh checkout và giữ trường hợp mơ hồ.

### Bảng lớp — lượt 1, SHA nêu đầu

| Lớp | ID | Mở | Kiểm đóng lớp |
|---|---|---|---|
| suy-chu-so-huu-tu-tep-thua-huong | S-01 | P1 | Ba lệnh bỏ qua nhánh 8 trên mọi đồ thị phản chứng |
| suy-chu-thu-muc-tu-ref-dung-chung | S-02 | P1 | Giữ worktree và clone 8 dù chung ref hoặc SHA |

**Chưa đo được** giới hạn lịch sử 3,1 giây. Lượt lạnh packet 219 tại đây mất 6,39 giây. Không truy vấn GitHub trực tiếp, dùng gương và fixture. Không chạy toàn bộ suite.

KET_LUAN: changes_requested
