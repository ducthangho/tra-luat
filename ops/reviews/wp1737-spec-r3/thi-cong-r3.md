# Hồ sơ thi công Common Launch R3

Yêu cầu của anh Thắng “Chốt đặc tả hãy chuyển sang thi công theo đúng quy trình. Lặp lại cho tới khi được approve đủ điều kiện merge”.

Đặc tả chốt là [R3](../dac-ta-tien-kiem-launcher-r3.md), SHA-256 `19c2c17650636028a48bea2dba85e82f37aae20ddb6ed34fcc8b0a539c27eba1`. Giữ nguyên bytes bản đã duyệt. Quyết định chốt được ghi ở hồ sơ này. Dòng trạng thái trong bản Markdown R3 là một phần của bytes đã duyệt.

| Lượt | Tuyến | Kết quả trên đúng SHA-256 R3 |
| --- | --- | --- |
| Antigravity | Common Launch, subscription, lượt `2e477c1e` | [Approve](../review-antigravity-r3.md) |
| Claude Code | Common Launch trên Desktop, Anthropic API, lượt `200ff80c` | [Approve](../review-claude-r3.md) |

## Điều kiện mở thi công

Nền đã kiểm tra là master `30866b0807c382ffc6df4141e51f3938b1680bb0`, launcher 1.6.2. Bộ đọc A đã có ở nền này. Lệnh preflight T1 và chốt trước khi phóng B còn cần triển khai.

Phạm vi T1 gồm `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py`. [Quét launcher](lease-scan-launcher.txt) trả mã 11 vì [lease #1808 R2/g1](https://github.com/ducthangho/tra-luat/issues/1808#issuecomment-7913208647) còn hiệu lực đến `2026-12-22T13:05:48Z`. [Quét launcher_test](lease-scan-launcher-test.txt) trả mã 0. Cần đủ cả hai tệp mới mở lượt T1. B dùng lại launcher và có thứ tự sau T1.

Khi lease được nhả hoặc hết hạn, tải lại master và các ref lease, quét lại toàn bộ write set chính thức và kiểm tra ancestry của A. Chỉ bắt đầu sửa khi quét sạch và lease dành cho packet T1 đã được ghi theo quy trình. Nếu trên master mới có thay đổi layout hoặc hợp đồng, ghi rõ tác động trước lượt thi công. T1 là [#1737](https://github.com/ducthangho/tra-luat/issues/1737), B là [#1740](https://github.com/ducthangho/tra-luat/issues/1740).

## Tiêu chí bàn giao

1. T1 đấu nối bộ đọc A vào CLI, dùng metadata của cùng phép đọc. Kiểm cú pháp trước khi xét provider. Từ chối workspace rỗng và cờ bắt buộc lặp. Kiểm mã thoát trùng nhau giữa văn bản và JSON.
2. Chạy lối vào CLI trên Windows và Linux. Đối chiếu các trạng thái và mã thoát với R3, kể cả dữ liệu biến đổi giữa hai lượt và blocker sớm. Dùng fixture cục bộ quan sát syscall để kiểm điều kiện chỉ đọc, không mở tác vụ và không tạo kết nối.
3. Sau T1, B chốt đúng binding trước khi phóng Claude. Chốt token lý do cho binding và wrapper trong hồ sơ B. Kiểm đối chứng dương, phủ định, thứ tự lỗi, thay đổi binding ngay trước khi phóng, và phân biệt tiến trình probe với tác vụ.
4. Mỗi lượt sửa ghi SHA mới, kết quả test và finding đã đóng. Reviewer kiểm đúng HEAD, đúng write set và đúng quyền. Điều kiện merge cần kết luận review trên HEAD cuối và các cổng của packet. Phê duyệt R3 chỉ xác nhận đặc tả.

## Kiểm tra nền đã chạy

Trên Linux Cloud, 5/6 nhóm kiểm của A qua. Nhóm `r1757_cach_ly` đỏ ở hai hồi quy launcher dùng Codex. Chạy riêng tái hiện mã 13 trước khi tạo `run.json` ở `r1335_khop_hai_cua_15_to_hop` và thiếu thư mục kết quả ở `r1335_hanh_vi_codex_theo_agent_da_quyet`. Với một fixture mới dưới `/tmp`, gọi chốt lưu trữ trên cùng launcher cho thấy `Codex home is inside a repository` vì môi trường này có dấu `/tmp/.git`. Giữ nguyên chốt. Chạy lại trên runner Linux có fixture phù hợp và trên Windows trước khi chấp nhận code. [Log nhóm A](a-baseline-linux.txt) và [log chẩn đoán](a-baseline-diagnostic-linux.txt).
