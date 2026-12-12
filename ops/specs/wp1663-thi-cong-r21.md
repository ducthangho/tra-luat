# WP1663 r21 — Thi công quyền sở hữu vùng tạm và hạn công bố

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

Thi công thiết kế r21 lượt 3 SHA-256 `5451a7489983b3bc2da0e44692e86d07c63d515cca5fc8d85e574ba602634302`, đã có verdict thiết kế Astra XHigh `APPROVE` lượt `d2bf4f91a31d4b57b9e519819dace4c9`, SHA-256 verdict `3bdd86a07493e953148a1c8ab06de247a31b23ef075a6d98b90962dbe80c8b33`. Kế thừa đầy đủ yêu cầu r21 lượt 2 SHA-256 `bb00be37cb6a1993db4d6d8685079fdf353958b7b3a0d34bad8873d27fea6c58` và các yêu cầu r19/r20 mà hai bản thiết kế này dẫn chiếu. [R21 lượt 3](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7642686394) · [R21 lượt 2](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7642313542)

Đầu vào exact g22 `cd729892033287eacdb73aa7b0598e90c8cdea27`, tree `40a908b54953ef3a841fc672f5f5bb6344b65387`, bundle SHA-256 `b2a05f32d788fdecff12b102a789a33d8370b3913ef0f7014244359278071605`. Nền và cha duy nhất của ứng viên tiếp theo `0587d3c5656ab32fd494bb92cd9d0db3a1475193`. G22 còn 7 P2 ở hai lớp. Phê duyệt thiết kế áp cho thiết kế.

## Phạm vi sửa kế nhiệm

Sửa theo hai lớp `parser-directory-object-identity` và `parser-artifact-provisioning` trong cùng ứng viên. Delta từ g22 chỉ gồm năm tệp dưới đây:

- `.claude/dev/chay-cong-windows.ps1`
- `.claude/dev/chay-cong-windows_test.ps1`
- `.claude/dev/packet_loop_markdown_stage.py`
- `.claude/dev/packet_loop_markdown.py`
- `.claude/dev/packet_loop_test.py`

Tệp thứ năm giữ ca consumer trực tiếp trong cùng hợp đồng binding, và phải giữ ý nghĩa các ca phản chứng inventory/package-hash. Giữ 12 đường dẫn cộng dồn của g22. Đối chiếu bảy Git blob còn lại với g22. Phạm vi phối hợp #1657 theo biên nhận riêng. Nếu kỹ thuật thực sự cần đường dẫn triển khai hoặc workflow khác thì chốt thẩm quyền trước khi ghi.

Trần đang có hiệu lực là 4.500 dòng thêm từ nền. Bản nháp t38 nếu áp nguyên vào g22 cho 4.504 dòng. Executor đo closure cả hai lớp trước khi niêm ứng viên. Vượt trần hiện hành thì giữ diff nháp và số đo chính xác để xử lý riêng, không coi đó là ứng viên có thẩm quyền. Các test case t38 đầy đủ, không chỉ biểu thức 9/9, phải được bổ sung bằng chứng.

## Phân vai và điều kiện nghiệm thu

Executor là Claude Code High qua launcher Windows Desktop, dùng đúng model phục vụ đã được chủ kho xác nhận và neo trong lease thế hệ kế nhiệm. Kiểm model thực trên lượt probe hoặc receipt hợp lệ trước khi dispatch. Astra XHigh là reviewer độc lập, có thêm Claude reviewer độc lập theo quy tắc r19/r20. Giữ ngân sách code-review cộng dồn. Không tính các lượt thiết kế hay launcher lỗi chưa có output mã thành verdict mã.

Chỉ đưa backend vào sử dụng sau khi native qualification chứng minh grant trên cấu hình thật, quyền thu hồi giữ qua lần thấy tên đầu tiên, đối chiếu ID và băm từ tệp tạm đã niêm, hành vi thu hồi/quyền ghi muộn, và hậu điều tên cuối vắng trong cùng hạn. Giữ nguyên dữ liệu đối chứng. Native holds, phục hồi khi mất xác nhận và ghi báo cáo phải đúng mốc thiết kế. Rà xử lý từng finding từ verdict g22 và kết luận theo lớp ổn định của §8.3.

Sau khi có code review kỹ thuật đủ điều kiện, xác minh bundle và identity theo M4 rồi chạy M3 bắt buộc trên Desktop cho hai vế từ cùng lệnh với ID và kết quả từng ca. Phê duyệt reviewer cuối phải neo exact code SHA, tree và biên nhận. Push và land tuân ADR-0060, quyền E5 và audit riêng.
