# Bàn giao bốn lỗi còn mở của WP1643

Mã bàn giao `wp1643-ke-nhiem-bon-loi-01`. Phiên `ke_nhiem_bon_loi` đã nhận việc chuẩn bị, đọc lại hồ sơ và trả biên nhận cho Dispatcher `trien_khai_r2` ngày 05/12/2026. Chủ kho đã nói “Tôi đồng ý làm phiên kế nhiệm để xử lý tất cả các lỗi của 1643 và 1652”, sau đó làm rõ phạm vi là bốn lỗi đã được nêu dưới đây. #1643 tiếp tục là packet gốc; #1652 là PR nháp lưu review và các phép đo. Đã mở đúng một phiên chỉ đọc để chuẩn bị, không có lượt Executor mới, lease mới hay mã sản phẩm mới. [Packet #1643](https://github.com/ducthangho/tra-luat/issues/1643) · [PR #1652](https://github.com/ducthangho/tra-luat/pull/1652)

## Bản bàn giao đã nhận

- Nền `93a53ff220234bb0d1636807483ebdb171c763f9`, commit xuất phát `861ae4c7094eb13d3cc260cda3afb8707fe3f206`, tree `99157c329fa505751ed497507a1dac3ece945006`.
- Phiên chuẩn bị đã tự tính lại băm Git bundle `fd17ae199ec737b983806ecfac559c0414f1ab07e9c3e354af1b8e4449a224ed` và bản ghi sự cố `d6c4571b1e82b8a28cbb3d25d5942b93266e06900cca4510793691ecd221fcc5`. Hai transcript của lượt AGY chỉ có yêu cầu ban đầu. Git vẫn ở commit xuất phát. [Bằng chứng sự cố](https://github.com/ducthangho/tra-luat/issues/1643#issuecomment-7445196513)
- Bộ kiểm M9 trên commit xuất phát xanh 11/11 job. Windows gộp đạt 1.792/1.792 cho mỗi SHA của phép đo cũ. CI của PR chạy trên merge thử `aa28f570543afa69f7c2e47b7b29688a848b2b31`, trong khi M9 kiểm đúng `861ae4c`. [M9](https://github.com/ducthangho/tra-luat/actions/runs/47561635031) · [CI của PR](https://github.com/ducthangho/tra-luat/actions/runs/47561572723) · [Windows](https://github.com/ducthangho/tra-luat/issues/1643#issuecomment-7444253183)

## Bốn mục để giao thi công

| ID | Nội dung cần sửa và điều kiện nghiệm thu |
|---|---|
| P1 | Dùng một inbox bền theo `(repo, issue, event_id)` ở luồng nhận trực tiếp lẫn luồng đọc Issue. Chạy hai thứ tự giao, khởi động lại ở giữa, hai bản giống byte tạo một fact. Bản khác nội dung hoặc đích phải báo xung đột và giữ đủ hai chứng cứ. [Finding P1](https://github.com/ducthangho/tra-luat/pull/1652#discussion_r4813017577) |
| P2 | Trên POSIX, đồng bộ đủ các thư mục cha mới trước khi trả ACK. Cho một bước đồng bộ lỗi và kiểm rằng lần nhận đầu không ACK; khởi động lại, gửi cùng bytes và đọc được kết quả bền. [Finding P2](https://github.com/ducthangho/tra-luat/pull/1652#discussion_r4813017582) |
| G5 | Hai lệnh Bash trong bài kiểm adapter phải dùng bộ giải hiện hữu `ops/bash_nen.py::tim_bash()`. Có ca thiếu Bash, ca dương và kết quả của cả hai lệnh G5 theo workflow trên cây thật. [G5 Ubuntu](https://github.com/ducthangho/tra-luat/actions/runs/47561572723/job/145803915076) · [G5 Windows](https://github.com/ducthangho/tra-luat/actions/runs/47561572723/job/145803915063) |
| A4 | Đăng ký suite trong cấu trúc bước CI hiện hành trên cả Ubuntu và Windows. Làm từng lệnh trả lỗi để xác minh CI truyền đúng mã thoát, rồi xác nhận t58/y03/y04/y07/y13 và registry. [Job phát hiện A4](https://github.com/ducthangho/tra-luat/actions/runs/47561572723/job/145803915043) |

Sáu tệp trong đặc tả đã đóng băng là `ops/ban_giao.py`, `ops/ban_giao_test.py`, `.agents/skills/work-packet/SKILL.md`, `.claude/skills/work-packet/SKILL.md`, `.github/workflows/ci.yml` và `.claude/dev/ci_dang_ky_test.py`. Trần +450 dòng vẫn tính từ nền cho toàn bộ write set với kiểm thử; commit xuất phát đã +448. Hai lỗi launcher Windows có đối chứng trên đúng nền. Lỗi WP1174 có quan sát cùng chữ ký trên master cũ. Hai nhóm này chỉ được dẫn lại làm đối chứng. [Đặc tả r5](https://github.com/ducthangho/tra-luat/blob/8bc04d29f4b517130b836f5b16580dc85b4c98c0/ops/specs/wp1643-r5.md) · [Launcher trên nền](https://github.com/ducthangho/tra-luat/actions/runs/47396876513/job/145264644058) · [WP1174 trên master cũ](https://github.com/ducthangho/tra-luat/actions/runs/47265753806/job/144829688516)

## Điều kiện mở lượt thi công

1. Lượt r5/g3 đã dừng ở attempt 3/3. Một lệnh Dispatcher sinh hai yêu cầu model có mã phản hồi khác nhau. Ghi nhận bảo thủ 12/19 lượt Executor, còn 7, đã dành 8 cho #1644–#1647. Chủ kho đã duyệt mở phiên chuẩn bị. Cấp quyền cho lượt sửa cần một quyết định bổ sung ghi người làm, cách thực thi, disposition của attempt cũ và ngân sách. [Checkpoint](https://github.com/ducthangho/tra-luat/issues/1642#issuecomment-7445205816)
2. Nếu giao thêm đúng một lượt model và giữ tám lượt sau, đề xuất tối thiểu **21 Executor / 37 toàn Mission**. Đây là `12 + 1 + 8` Executor, cùng 12 review và 4 điều phối/audit. Nếu chọn phương án có người cung cấp bản vá, mức tối thiểu cho tám lượt sau là **20/36**, với human Executor và một người review độc lập. Provider và thay đổi các hạn mức tương ứng cần được ghi trong MCR trình chủ kho. Đây là hai phương án dự kiến.
3. Với đường dùng model, trước khi cấp lease phải đo **tại đầu nhận giả của chính đường gửi dự kiến**. Khởi động lại sau khi đầu nhận đã nhận nhưng ACK bị mất; thử thêm hai lần gửi đồng thời. Đầu nhận phải đếm đúng một yêu cầu. Nếu tiến trình chết sau khi đã ghi quyền gửi mà trước khi chuyển được yêu cầu, đánh dấu `unknown` và dừng để đối chiếu. Cần giữ được phần phản hồi đã nhận cùng băm. Chưa có bằng chứng native AGY 1.5.25 có thể chặn yêu cầu thứ hai trước khi lên dịch vụ. Theo dõi log hoặc bật `stream-json` riêng lẻ không cung cấp bằng chứng đó.
4. Sau khi chốt đường làm mới lập MCR cho đúng một lượt thi công của #1643. Có thể đề nghị r6/g4, attempt thứ 4 chỉ khi chủ kho cho phép điều chỉnh trần 3. Kế thừa attempt và ngân sách đã tiêu, review/freeze đúng spec, đọc lại quyết định và trạng thái quyền cũ trên cả sáu tệp. Dispatcher chỉ giao sau khi biên nhận bot của đúng một lease mới được kiểm. [Quy trình MCR](https://github.com/ducthangho/tra-luat/blob/93a53ff220234bb0d1636807483ebdb171c763f9/docs/PROTOCOL_DA_PHIEN.md#311-mission-change-request)

## Lịch kiểm thử theo quyết định mới của chủ kho

Ngày 05/12/2026, sau khi nhận biên nhận chuẩn bị, chủ kho yêu cầu “Đồng ý, vá thật nhanh, cho miễn full CI, chỉ test tập trung”. Lượt sửa kế nhiệm chỉ chạy các ca của bốn mục trên exact SHA. Dừng lịch full tự kiểm Linux, full Windows M3, full CI và M9 cho lượt vá này. Giữ các kết quả cũ gắn với SHA cũ. Khi có SHA mới, ghi rõ test nào chạy, OS nào chạy, test nào được miễn và cổng nào còn yêu cầu miễn đích danh H. `owner_waived` cần có căn cứ riêng cho từng gate; K7 nhận `full_mutant_audit: <H> mien`. Nghĩa vụ kiểm theo branch protection hiện có được thể hiện trong trạng thái công bố, bỏ draft hoặc merge. [Chỉ thị của chủ kho và danh sách ca kiểm](https://github.com/ducthangho/tra-luat/issues/1643#issuecomment-7446138802) · [ADR-0060](https://github.com/ducthangho/tra-luat/blob/93a53ff220234bb0d1636807483ebdb171c763f9/docs/adr/0060-dieu-kien-merge-va-moc-ready.md)

Chạy `python ops/ban_giao_test.py` trên Ubuntu và Windows, xác nhận các ca hồi quy mới P1/P2 thực chạy, tách rõ các phép POSIX và kiểm tương thích Windows. Với G5 chạy `python ops/cong_cu.py kiem-tra --json` và `python ops/cong_cu_test.py` trong chế độ `CONG_CU_TEST_BAN_KINH=manh`. Với A4, dùng `python ops/ci_duong_nhanh_test.py --mot-ca <ID>` cho từng ID sau.

- `t58_bang_uy_nhiem_phu_dung_buoc_bi_bo`
- `y03_buoc_nang_mang_if_bo_theo_che_do`
- `y04_tap_buoc_mang_if_che_do_khop_dung`
- `y07_buoc_bi_bo_tu_noi_ly_do`
- `y13_khoa_topology_cua_ci_yml_ngoai_than_run`

Đầu nhận HTTP giả tại loopback đã đo khả năng chặn trên một máy có sổ SQLite chung, với 0 lời gọi bên ngoài. Khi mất ACK, khi chết sau gửi và khi tám process cùng gửi, đầu nhận đếm đúng một. Khi chết sau khi đặt chỗ mà trước khi gửi, số đếm là 0 và lần tiếp quản nhận trạng thái `unknown`. Hai phản hồi 307 và 503 cũng không gây gửi lại. Gửi lại yêu cầu đã hoàn thành dùng kết quả đã lưu. Băm SHA-256 báo cáo bảy ca là `86eec5060b48bcfb1e55df1e091b147c7006aacbfbfb487ae2e17e7e3ea5a716`. Phép đo này dùng HTTP trực tiếp với đầu giả; khả năng chặn bên trong native Antigravity vẫn chưa được chứng minh.
