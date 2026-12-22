# Mission #1824 · Kế hoạch tích hợp r2

**Đề xuất, chưa khởi động.** [Quyết định E3](https://github.com/ducthangho/tra-luat/issues/1823#issuecomment-7933179146) cho phép lập kế hoạch. [R2 bị chặn](https://github.com/ducthangho/tra-luat/blob/c66b07bd744f2ffb3caafe2ceaadf5881cac79b0/ops/reviews/wp1823-r2-dac-ta/reviewruns/66b744a9/stdout.log) vì còn ca Windows ngoài phạm vi sửa luôn trả skip và bốn ca lai không thể vừa ghi skip vừa xác nhận phần bắt buộc qua cùng một ID.

[R3 của #1823](https://github.com/ducthangho/tra-luat/issues/1823#issuecomment-7934790688) đã giải quyết F-06 nhưng không đủ điều kiện đóng băng vì F-10 P1. Chọn đường tách Q3, giữ toàn bộ phạm vi. Đề xuất thay bước nối cuối bằng #1828. Không thay spec_hash đã công bố, không chuyển thẩm quyền #1823. Đây là thay đổi bản đề xuất trước kích hoạt. Không cài revision vào trạng thái đang chạy. Nếu Mission đã được kích hoạt hoặc quy trình đòi MCR, phải dừng và xử lý MCR trước.

## Đích và cách tránh phụ thuộc vòng

Tạo nhánh mission/1824/integration từ B0 = 30866b0807c382ffc6df4141e51f3938b1680bb0 **chỉ sau khi Mission được kích hoạt**. Ba packet đầu tạo các mô-đun kiểm thử chạy độc lập. Không thay launcher_test.py từng phần, không coi bộ cũ đã được sửa. Chỉ packet cuối nối đồng thời 14 ca, mọi nghĩa vụ Windows hoặc dùng chung ở nhóm shell và bốn ca lai. Không chuyển công việc chưa đạt thành nợ được phép qua master.

| Thứ tự | Packet, phạm vi duy nhất | Sản phẩm buộc phải chứng minh trước khi tích hợp |
|---|---|---|
| 1 | [#1825](https://github.com/ducthangho/tra-luat/issues/1825) · .claude/dev/wp1823_cli.py | Công cụ thử nghiệm, PATH, hook, bridge và tệp giả cho t03, t55, t60, t108, t125, t126, hai r484. Mỗi ID có phép đo Windows thật và phản chứng. |
| 2 | [#1826](https://github.com/ducthangho/tra-luat/issues/1826) · .claude/dev/wp1823_process.py | Vòng đời thật, timeout, stop, ngắt, bản prompt, ống stderr và dọn cây cho t28, t33, t50, t72, t76, r925_chau. |
| 3 | [#1827](https://github.com/ducthangho/tra-luat/issues/1827) · .claude/dev/wp1823_shell.py và .claude/dev/wp1823_platform.py | Rà toàn bộ 66 mục shell, thực thi từng nghĩa vụ Windows hoặc dùng chung, giữ phép đo POSIX. Dựng đủ nhánh kiểm độc lập cho 4 ca lai. |
| 4 | [#1828](https://github.com/ducthangho/tra-luat/issues/1828) · .claude/dev/launcher_test.py | Nối mô-đun đã integrated vào đúng ID trong cùng một thay đổi, sao chép vào bản thử đột biến, đối chiếu toàn bộ bảng nền, chạy lại toàn bộ cổng trên cây hợp nhất. |

Mỗi mô-đun phải có giao diện tự kiểm độc lập, chạy trực tiếp bằng Python, dùng launcher và hook thật của checkout. Không hiệu ứng phụ khi import. Nhận đường dẫn đích thật hoặc bản sao đột biến qua tham số tường minh và hàm chốt của bên gọi. Không gọi vòng qua import launcher_test ở cấp module. Không tự nhận thành công qua mã thoát chung, phải xuất từng ID, lý do, kết quả, dấu thực thi và đột biến. Mọi đường dẫn và giao diện cụ thể phải được chốt trong đặc tả packet tương ứng trước cấp. Nếu đăng ký kiểm thử hoặc CI đòi thêm đường dẫn thì dừng, làm MCR theo §3, không lách bằng đổi tên.

## Cổng cho từng packet

- Tuần tự I0=B0, Ii là commit tích hợp đã đọc lại sau packet i. Mỗi packet có lease và checkout riêng từ I trước, không PR chồng. PR đích là integration. Không cấp packet sau khi tiền nhiệm chưa integrated. Đo git diff --numstat từ I trước đến H và thống kê cộng dồn B0..H riêng. Kiểm trần từng packet theo ADR-0044/0053. Không tự nâng trần, không chia để bỏ tiêu chí, không chỉnh mã khác. Nếu cần thêm packet hoặc thay hợp đồng thì dừng trước review để xử lý theo ADR-0069 và MCR.
- Tất cả packet sensitive, Windows required. Từng packet phải đạt worker gate, review độc lập, kiểm §12(a), M5/M12, PR draft, K0–K7 kể cả K6 và M9, audit và thẩm quyền riêng đúng SHA trước khi merge vào integration. Không suy quyền từ E3. Phân biệt phiên executor, reviewer, auditor và land operator. Chỉ Dispatcher có thẩm quyền tích hợp theo ADR-0027 và §2. Chỉ Land Operator có thẩm quyền hợp lệ mới đưa vào canonical.
- K0 của packet_loop.py tại B0 đòi --base là tổ tiên cả head và origin/master. Do đó dùng B0 cho --base của kiem-merge để kiểm cả phạm vi tích lũy của K0/K6/K7. Vẫn ghi I trước làm gốc triển khai và so diff PR như trên. Không dùng I trước chưa vào master làm --base K0. Đo thêm cặp M3 theo I trước và H nếu quy định của packet yêu cầu. Không thay thế bằng SHA khác. Nếu công cụ hoặc chính sách không chấp nhận đồng thời các mốc, dừng trước cấp, không miễn.
- Với mỗi packet 1–3, M3 là cặp trọn bộ trên cùng máy trong một lệnh. Chạy đầy đủ bộ launcher cũ cả hai bên, cả bộ độc lập của mọi mô-đun đã có trên từng SHA và toàn bộ ca mới trên H. Chốt trước đo mọi ID bắt buộc của packet và từng nhánh nền. K6 trên H phải gồm đủ các ca Windows chạy được của bộ nền, mọi nghĩa vụ môi trường, bộ tự kiểm Windows đã tích hợp và bộ mới. Các ID chưa được nối ở bộ cũ phải lưu nguyên trạng và lý do trong cả hai nhật ký, đối chiếu khóa theo B0. Không được gọi chúng là passed, loại bởi kết quả đo, hay dùng biên nhận worker làm K6 của #1828 hoặc master. Trước khi cấp mỗi worker phải chứng minh tập nghĩa vụ đó hợp lệ theo M3(a) và K6, nếu không thì dừng E2/E3, không tự hoãn cổng. Bất kỳ ca bắt buộc skip, mất ID, đỏ mới, lỗi dựng môi trường hoặc skip mới đều chặn. Áp M3(c). Không dùng ngoại lệ #1748.
- Phân lớp theo **nhánh**, không gắn nhãn toàn ca từ một nhánh. Ví dụ điều kiện thiếu tệp hook không bao giờ được lấy làm lý do ngoài nền, kể cả khi cùng ID còn có một đường POSIX. Kiểm cả fixture tốt và hỏng. Chạy đủ đột biến từng module trên hai nền, không chấp nhận tín dụng giả. Tất cả bằng chứng phải được niêm phong, kiểm băm và đọc lại.

## Cổng hợp nhất

#1828 phải kiểm trên H cuối so với B0 **và** với I3. Chỉ dùng một cặp nếu hai nền thực sự cùng OID. Không bỏ cổng chỉ vì mô-đun trước đã tích hợp. Sau khi tích hợp, đóng băng I4. Một PR land duy nhất vào master. Chạy lại T3/T4, M3, K0–K7, M9 và mọi cổng bắt buộc trên đúng SHA theo quy trình. Rà drift và kiểm lại khi đổi SHA. Không lấy kết quả H làm kết quả I4. Trên I4, mọi nghĩa vụ Windows và dùng chung phải thực thi đạt, không để ID ngoài 14 còn thiếu phép thử Windows, không có tập nợ thứ ba. Hai tập ID phải là K6 và ngoài nền có chứng minh. Không miễn, không thay skip bằng passed, không thay kết quả cặp bằng lượt riêng. Land cần phê duyệt M7 riêng, hậu kiểm, biên nhận, ghi sổ và dọn theo ADR-0070. Không tự đóng #1817, #1813, #1803.

## Quyền và điểm dừng

Mission chỉ bắt đầu theo §3.1, §3.3 và §11 sau phê duyệt bền đúng revision cùng plan_hash, lệnh start trong inbox và readback state-event của bộ xử lý canonical. Nếu chưa có bộ xử lý hợp lệ hoặc thiếu quyền thì giữ proposed và báo chủ kho. Không tạo nhánh tích hợp hay cấp lease theo bản đề xuất. Mỗi packet phải có đặc tả đóng băng và kiểm xung đột trước khi thi công. Chỉ định Codex của #1823 không tự áp dụng cho bất kỳ packet khác. Nếu giữ Codex ở bước nối #1828 thì phải được chỉ định riêng và có ngoại lệ ADR-0045, Antigravity độc lập khác họ và human audit đúng SHA. Không đủ thì dừng E2. Không kích hoạt deferred numbering hay sửa cổng. Mọi sai khác phạm vi, ngân sách, thẩm quyền hoặc dependency được xử lý theo protocol trước khi làm tiếp.

## Kiểm soát F-10 trước khi trình đặc tả kế nhiệm

Phạm vi và ngưỡng tối thiểu lấy từ [r3 lịch sử](../specs/wp1823-r3.md). Đó không phải đặc tả thi công. Kế thừa số đếm 2 của lớp F-06 và giữ F-10 P1. Bảy mục trong [bảng đối chiếu](../reviews/wp1823-r3-dac-ta/check.json) phải có ma trận từng tên đột biến, ca đích cũ, đường thực thi B0/Linux và B0/Windows, phản chứng sau khi nối, kết quả cần đạt và cách xác minh đúng chốt. Không suy bảy mục này đã được chạy trên Windows. Giữ tất cả ca đích và ID. Không gắn cờ bỏ nền, không hạ chuẩn và không đánh tráo skip thành passed.

1. #1827 phải chứng minh được cách quan sát lời gọi thật tới bộ lấy mẫu khi chạy trên nền không có /proc, kiểm cả đường gọi và kết quả, không thay chốt Linux. Khi bỏ lời gọi, chính ca cũ phải phát tín hiệu.
2. Với ba mục kiểm thư mục, giữ nguyên A10. Bổ sung phép kiểm có điều khiển trong cùng ID để buộc đi vào kiểm tra danh tính sau khi con đã thoát, trên dữ liệu tạm. Không suy đã phát hiện thay đổi nếu hệ điều hành chặn thao tác ngay từ đầu. Phải đo riêng cả ba phản chứng.
3. Với ba mục shell của r484, cần dùng chung phần dựng fixture mà neo đột biến chạm tới trên cả hai nền và chứng minh từng đích bị chốt đúng. Không thay đường mã kiểm bằng một đường giả chỉ để tạo tín hiệu.
4. Với r1252_status_khong_an_toan, ngoài bảy mục trên, kiểm dữ liệu JSON thử có surrogate đơn trên cả hai nền để chốt chính hành vi status, giữ ca tên tệp byte trên POSIX.

Đây là giả thuyết kỹ thuật cần thẩm định. Trước cấp lease sản phẩm, phải có thiết kế khả thi của các phép đo và đối chiếu độc lập, không để ràng buộc chưa giải được trượt sang master. Nếu không khả thi trong phạm vi và trần đã nêu thì giữ blocked, trình phương án khác. Không tự động nối thêm packet. Chỉ đề nghị duyệt start sau khi có đặc tả, chủ thể thực thi và tài nguyên phù hợp.
