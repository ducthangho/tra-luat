# Phương án khép lại wp1643 và phương án thay thế phạm vi hẹp

Trạng thái: bản trình chủ kho, 02/01/2027. Chưa đóng, chưa push, chưa gọi model nào.

## 1. Đề nghị

1. Duyệt khép wp1643 theo MCR-1642-54 và Mission r53 (mục 3).
2. Sau đó mới quyết có mở packet thay thế phạm vi hẹp hay không (mục 4). Tôi nghiêng về có.

## 2. Đang có gì

| Mục | Trạng thái đo ngày 02/01/2027 |
|---|---|
| Ứng viên `2de1c6bff542d03df93cf88d28a84cb4a28e2849` | Chưa có trên GitHub. Chỉ ở container của phiên này và máy Desktop. Container có thể bị thu hồi |
| PR #1652 | Mở, bản nháp, head `692b6adc`. Head này đã có tag `luu-tru/agent/wp1643-g2-agy` |
| Nhánh `mission/1642/integration` | `70d67489`, chưa chứa mã nào của wp1643 |
| `ops/ban_giao.py` trên `master` | Không có. Khép lại không làm hỏng gì đang chạy |
| Lease Executor và lease review của r27 | Tự hết hạn lúc 22:28 và 22:38 ngày 02/01, giờ Việt Nam |
| Ngân sách | Executor 64 đã dùng, 8 bảo lưu cho #1644 tới #1647. Review 56/56. PR #1652: Codex 13/13, vòng review 17/17 |
| Lỗi còn mở | F4, F8 ở mã; F5, F7, F9 ở bộ thử. Tất cả P2, đã tự tái hiện |

**Việc gấp nhất là lưu ứng viên.** Bundle kèm theo đã thử khôi phục từ một kho chỉ có nền `70d67489`, ra đúng commit và tree.

## 3. Phương án A: khép lại

Làm theo đúng thứ tự. Bước 1 hoặc 2 hỏng thì dừng, chưa đóng gì.

| Bước | Việc | Hoàn tác |
|---|---|---|
| 1 | Đẩy ứng viên lên nhánh mới `agent/wp1643-r27-luu-tru`, chạy khô rồi tạo tag `luu-tru/wp1643-r27-2de1c6bf` bằng workflow dọn ref, đọc lại đúng SHA. Không đụng nhánh của PR #1652. Tên nhánh này không kích hoạt workflow nào theo cấu hình hiện tại | Nhánh và tag xoá được, nhưng cần bạn duyệt riêng |
| 2 | Đưa verdict, biên bản chạy, bản vá và script của ma-11, ma-12 cùng bảng băm lên `ops/gh1642-r38` | Commit lùi được |
| 3 | Cài MCR-1642-54 và Mission r53 | Revision kế tiếp |
| 4 | Đóng PR #1652, không merge. Giữ nhánh | Mở lại được |
| 5 | Đóng Issue #1643 với lý do "not planned", kèm bản ghi kết thúc: SHA, tag, verdict, năm lỗi còn mở | Mở lại được |
| 6 | #1644 tới #1647 chuyển `paused`, Issue vẫn mở, mỗi Issue một comment nêu điều kiện mở lại | Revision kế tiếp |
| 7 | Mission #1642 chuyển `paused`, không đóng. #1648 tới #1651 không đổi | Revision kế tiếp |

Lệnh `kiem-dong-wp` chỉ dùng cho packet đã merge, nên không có máy kiểm việc huỷ. Tôi sẽ đọc lại từng bước và ghi kết quả lên #1643.

### Bốn packet sau cần wp1643 tới mức nào

| Packet | Theo đặc tả r4 | Sau khi khép |
|---|---|---|
| #1644 khôi phục bundle | Chỉ chờ về thứ tự tích hợp; đặc tả không nhắc mã `ban_giao` | `paused` |
| #1645 quyền kế nhiệm | Chờ #1644; không nhắc mã `ban_giao` | `paused` |
| #1646 giao và nhận review | Cần gửi cùng sự kiện qua hai đường và đọc bản ghi trên Issue, tức cần phần lõi của wp1643 | `paused` |
| #1647 nối cổng K4 | Chờ #1646, kiểm đầu cuối cả hai đường | `paused` |

Hai trở ngại khác, có sẵn dù wp1643 có được duyệt hay không:

- Mission đã yêu cầu cả bốn phải có đặc tả r5 trước khi cấp lease.
- Cả bốn đặc tả dựa vào mã mẫu `11db160b`. Tôi không tìm thấy commit này trên GitHub, trong bản clone của packet trên Desktop hay trong kho trên ASUS. Mission có ghi băm của một bundle chứa nó (`37276d3b…`) nhưng tôi chưa biết bundle nằm đâu. Nếu không tìm được thì phải ước lượng lại kích thước và viết lại phần kế thừa.

## 4. Phương án B: packet thay thế phạm vi hẹp

### Ý chính

wp1643 cố bảo đảm **mỗi phong bì chỉ đăng một lần**, kể cả khi danh sách GitHub trễ, tiến trình chết giữa chừng hay hai tiến trình chạy đua. Bốn trong năm lỗi của ma-12 nằm ở phần này và phần ghi bằng chứng đi kèm.

Bảo đảm ấy không cần cho bên nhận. Tôi đăng cùng một phong bì 2, 5 và 120 lần lên Issue giả lập: bên nhận luôn thấy đúng **một** việc. Hai nội dung khác nhau cho cùng một sự kiện thì bị từ chối. Việc "một assignment, một verdict" vốn thuộc #1645 và #1646, dùng khoá trên ref git.

### Phạm vi

| Giữ | Bỏ |
|---|---|
| Tạo và kiểm phong bì | Lệnh `post` |
| Nhận trực tiếp, lưu trước khi báo đã nhận | Tham số `--receipt` và mọi luật đường dẫn của nó |
| Đọc hộp thư từ Issue, kiểm người đăng, địa chỉ, comment bị sửa | Dấu đã gửi, thư mục `.delivery` |
| Gộp bản trùng, từ chối bản mâu thuẫn | Bằng chứng thời điểm và phản hồi của lần gửi |

Việc đăng lên Issue dùng `gh api` sẵn có. Đăng lại sau khi mất phản hồi là hợp lệ, chỉ để lại comment thừa.

### Năm lỗi của ma-12 sẽ ra sao

| Lỗi | Phương án B |
|---|---|
| F4 nhận diện receipt | Hết, vì không còn receipt |
| F5 thời điểm bằng chứng | Hết, vì không còn bằng chứng gửi |
| F7 xoá dấu đã gửi | Hết, vì không còn dấu |
| F9 đua trước khi đặt dấu | Hết với dấu đã gửi. Hàm ghi tệp vẫn còn, cần một ca hai tiến trình cho hộp thư |
| F8 dọn tệp tạm khi ghi lỗi | **Vẫn còn**, phải sửa |

### Cần xin thêm

Đây là ước tính, chưa phải hồ sơ xin duyệt.

| Mục | Ước tính |
|---|---|
| Kích thước | 600 tới 700 dòng thêm, so với 1.244 của wp1643. Vẫn vượt trần 450, nên cần duyệt riêng hoặc tách đôi |
| Antigravity | 2 lượt, qua thuê bao |
| Codex | 4 lượt: 1 đặc tả, 3 mã |
| Chi phí mới | 0 USD |
| Hồ sơ | Issue và PR mới, một MCR nữa, Mission r54, đặc tả r5 cho bốn packet sau |

Lịch sử các lớp lỗi của wp1643 được mang theo, không xoá. Nếu lượt Codex cuối vẫn chưa approve thì dừng hẳn.

### Cái mất

- Issue có thể có comment trùng, người đọc bằng mắt sẽ thấy rối.
- Không còn hồ sơ máy về từng lần gửi.
- Nếu sau này có công cụ khác đọc Issue mà không gộp bản trùng thì nó sẽ thấy nhiều lần giao.

## 5. So sánh

| | A. Khép, tạm dừng | A rồi B. Packet hẹp thay thế | C. Huỷ cả Mission |
|---|---|---|---|
| Mất gì | Tính năng bàn giao chưa có | Bảo đảm đăng một lần | Toàn bộ chuỗi #1642, #1650, #1651 |
| #1644 tới #1647 | Tạm dừng | Mở lại sau khi packet hẹp vào nhánh Mission và có đặc tả mới | Huỷ |
| Lượt model | 0 | Khoảng 6, chưa kể bốn packet sau | 0 |
| Đạt mục tiêu Mission | Chưa | Còn có thể | Không |
| Rủi ro chính | Treo lâu rồi bị quên | Codex lộ lỗi mới ở phần lõi | Mất công đã bỏ ra |

A không khoá đường nào: sau A vẫn chọn được B hoặc C.

## 6. Hồ sơ để duyệt

| Tệp | sha256 |
|---|---|
| `mcr-1642-54.yaml` | `a8c83d4ba40cbb6acd398bd66047bb6cd9a125b66ca857962cc6786ddd2dfc3a` |
| `mission-1642-r53.yaml` | `dc70af8d3d951c44a70c633faab465c6212860143f01f2761e0c793ade0b6f7d` |
| `ungvien-r27.bundle` | `57b4d9260087e3861d2902c9695d9563ca0bb551852c5758f3380ef26d9d8224` |

Duyệt phương án A **không** gồm: merge, land, miễn gate, xoá nhánh hay tag, gọi model, mở packet thay thế, đóng Mission.
