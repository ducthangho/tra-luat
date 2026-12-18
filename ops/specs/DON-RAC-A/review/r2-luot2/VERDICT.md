ket_luan: request_changes

### BẢNG LỚP FINDING

| class_slug | mức | số finding | tóm tắt |
|---|---|---|---|
| `mat-dau-lease-truoc-nha` | P1 | 1 | Đợt 1 xoá nhánh mã chứa lease trước khi nhả, gây mất dấu lease. |
| `url-hieu-ung-phu-khi-xoa-nhanh` | P1 | 1 | Xoá nhánh làm hỏng URL trực tiếp dẫn verdict bằng tên nhánh. |
| `mau-thuan-thoi-gian-m8` | P1 | 1 | M8 không thể chứa biên nhận của đợt dọn 2 diễn ra sau nó. |
| `tieu-chi-n3-mu` | P2 | 1 | N3 đếm thiếu mục dư thừa, bỏ lọt lỗi dư D14+. |
| `muc-tieu-chieu-da-duong-danh` | P3 | 1 | Một mục tiêu chiếu vào nhiều đường dẫn (vi phạm L7). |

### ĐỐI CHIẾU LƯỢT TRƯỚC
Lượt 1 (đặc tả r1) không có finding nào (0 finding). Lượt này rà soát lại từ đầu với kịch bản tấn công và công cụ đo chặt chẽ hơn.

### CHI TIẾT FINDING

**F01 — mat-dau-lease-truoc-nha (P1)**
- Vị trí: D1 và D3.
- Mô tả: D3 loại trừ nhánh `ops/**` chứa lease khỏi Đợt 1, nhưng lại quên rằng tệp lease hoàn toàn có thể được cấp và nằm trên nhánh mã `claude/**` (như chính lease `wp1507-r1-g1-claude` nằm trên nhánh `claude/wp1507-don-rac-a`). Theo D1, Đợt 1 diễn ra TRƯỚC `nha_lease`. Nếu Đợt 1 dọn dẹp các nhánh mã này, tệp lease sẽ bị xoá trước khi có thể nhả. `ai-dang-giu` quét `refs/heads/*` sẽ lập tức mất dấu lease, và lệnh ghi nhả lease sau đó sẽ thất bại vì nhánh đã biến mất.
- Bằng chứng: Phép thử kịch bản (mentally trace protocol) cho thấy lệnh xoá của Đợt 1 huỷ hoại trực tiếp context cần thiết cho `nha_lease`.
- Đề xuất sửa: D3 phải bảo vệ MỌI nhánh có chứa tệp lease chưa nhả, không phân biệt là `ops/**` hay `claude/**`. Hoặc chuyển toàn bộ việc xoá nhánh chứa tệp lease sang Đợt 2.

**F02 — url-hieu-ung-phu-khi-xoa-nhanh (P1)**
- Vị trí: D5.
- Mô tả: Xoá nhánh `ops/**` theo D5 sẽ làm hỏng URL của các tệp (ví dụ `VERDICT.md`) được dẫn trong Issue, PR của các packet khác nếu chúng dùng liên kết dựa trên tên nhánh (ví dụ: `blob/ops/wp1507/VERDICT.md`). GitHub không tự động chuyển hướng đường dẫn nhánh đã xoá sang tag lưu trữ. Việc này làm commit công bố verdict trở thành "không tra được" qua đường link cũ.
- Bằng chứng: Hành vi tiêu chuẩn của GitHub.
- Đề xuất sửa: Cần có quy định nhắc nhở: "Verdict bị xoá khỏi nhánh phải đảm bảo URL tham chiếu trong bản ghi dùng permalink SHA, không dùng tên nhánh" hoặc D5 không được xoá nhánh nếu chưa kiểm toán liên kết.

**F03 — mau-thuan-thoi-gian-m8 (P1)**
- Vị trí: Mục tiêu 2, kết hợp D1.
- Mô tả: Mục tiêu 2 yêu cầu M8 thêm trường "biên nhận dọn hai đợt (ADR-0070 D10)". Tuy nhiên, D1 định nghĩa thứ tự: `ghi_so` (tạo M8) -> `don_rac_dot_2` -> biên nhận dọn. M8 được tạo TRƯỚC khi đợt 2 chạy, do đó nó không thể chứa URL biên nhận của đợt 2.
- Bằng chứng: Dòng thời gian do chính D1 đặc tả xung đột trực tiếp với yêu cầu của Mục tiêu 2.
- Đề xuất sửa: Mục tiêu 2 không bắt M8 phải chứa URL biên nhận. Biên nhận D10 là một bình luận độc lập trên Issue, và cổng `dong_wp` sẽ kiểm tra sự hiện diện của cả bản ghi M8 và comment biên nhận D10.

**F04 — tieu-chi-n3-mu (P2)**
- Vị trí: §6 (N3).
- Mô tả: Tiêu chí N3 kiểm tra "Mỗi tiêu đề **D1 — … **D13 — xuất hiện đúng một lần" để xác minh "đủ 13 mục". Tiêu chí này bị mù (trả về XANH) nếu người viết thêm mục `**D14 —` (dư thừa).
- Bằng chứng: Đã dựng bản thảo "fake done" và đo bằng đoạn mã Python. Khi thêm `**D14 —`, tiêu chí N3 vẫn báo GREEN do nó chỉ quan tâm đến các mục từ D1 đến D13.
- Đề xuất sửa: N3 cần bổ sung điều kiện để đảm bảo không có `**D14 —` hoặc đếm tổng số lượng mục đúng bằng 13.

**F05 — muc-tieu-chieu-da-duong-danh (P3)**
- Vị trí: §5 (mục tiêu 7).
- Mô tả: Mục tiêu 7 "Đặc tả này và lease g2 → (5), (6)" chiếu một mục tiêu vào hai đường dẫn khác nhau, vi phạm quy tắc soạn thảo L7.
- Bằng chứng: `.claude/skills/soan-spec/SKILL.md` yêu cầu "mỗi dòng chiếu vào một đường dẫn".
- Đề xuất sửa: Tách mục 7 thành hai mục riêng biệt.

### Phép đo đã chạy
- Phép đo nhánh: `git branch -r --no-merged origin/master` đếm được chính xác 604 nhánh, trong đó 530 `ops`, 42 `claude`, 25 `agent`, 5 `do-ci`, 2 `luu-tru`. Đúng từng con số trong §1.
- Số tag `luu-tru/*` trỏ đầu nhánh: Đo qua `git show-ref --tags` khớp đúng 5 tag trỏ tới 5/604 nhánh, khớp đặc tả.
- Script tự động đo N3–N7 chạy trên mô hình nháp (fake_done), cho thấy mọi tiêu chí đổi màu ĐỎ đúng như kỳ vọng với các đột biến chỉ định (N3 mù một chiều với lỗi dư thừa).
- `adr-song` và `doctrine-scan` đều sạch (rc=0).
- `ai-dang-giu`: Khớp cấu trúc quét của `.github/workflows/ops-don-ref.yml` khi tấn công. Đoạn mã cho phép khởi tạo tag `luu-tru/ops/...` không vấp luật bảo vệ, nhưng phát hiện kịch bản D3 xoá mất lease trước `nha_lease` trên nhánh `claude/**`.
