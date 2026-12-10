# WP1657 · Đo lại các nhóm CI đỏ trên Windows

Đầu vào công khai của phép đo là `e5d738647f8566453322a47c7dc56486a9bc96d9`. Ba commit sửa trong bản thử tạo `c2f8b18a9d98da434d84da36d441cb76b2394618`, tree `9d1db904769c9ded71a8bd24327ce60b0394a1d7`. Workflow đo nằm trên commit con `f4eeb86077ee0a58c07c4be2f75aa2f85587470c`, tree `129acd3ee1e4afcaf069f9579df72e30fbf8ff09`. Đích duy nhất cho mã cùng lịch sử Git bắt buộc là `refs/heads/agent/wp1657-ci-red-only-r1` (tạo mới với ref đang vắng); trạng thái mới của các PR nguồn vẫn do chủ packet nguồn điều phối.

## Nguồn và phạm vi

- `ops/cai_actionlint.sh` dùng bsdtar đi kèm Windows khi Git Bash thiếu unzip. Tiếp tục kiểm hash của ZIP và phiên bản executable.
- `.claude/dev/packet_loop_test.py` lấy đúng hai hunk chức năng và ca hồi quy từ #1623 `cd12aacf128355ede1dc16f9f58e71c46583f35e` trên C. Hai ca admission cần đạt với cùng một đường dẫn đã chuẩn hóa. Mười ba ca native áp dụng Linux theo #1342 và #1613, cần giữ bằng chứng trên Linux. Từ chối Windows vẫn là hành vi sản phẩm bắt buộc.
- `.claude/dev/launcher_test.py` lấy đúng blob `d965c63cc7e9a098101c47caa4660cb1fe419012` của packet #1639. Kiểm riêng hai fixture Chocolatey trong quy trình launcher thật.
- `ops/ci_provenance_test.py` giữ nguyên tập ca, bộ phân hạng, thời gian chờ và số worker mặc định. Chỉ tái dùng bytecode kiểm hash cho mã fixture giống từng byte. Mỗi lần vẫn import một module mới trong thư mục riêng.
- Các tệp trên nhánh đo so với bản sửa gồm `.github/workflows/ci.yml` và ba tệp trong `ops/ci_red_1657/`. Workflow của cây sản phẩm giữ nguyên. Hai delta được đếm riêng trên đúng cha (193 dòng thêm ở cây sản phẩm và 320 dòng thêm ở driver; bốn tệp mỗi delta).

Kết quả Windows cục bộ ngày 10/12: hàm tổng hợp ci_provenance trả xanh với 601 kết quả giữ + 17 phép đo lại; 249/249 ca packet-loop và 2/2 ca Chocolatey đạt. Giữ tách riêng kết quả hosted của C gốc.

## Điều kiện để công bố

1. Chủ kho duyệt revision và thông tin được công bố. Chủ kho hoặc người độc lập đủ thẩm quyền đọc hai delta đầy đủ và ghi quyết định audit/review thật ở đúng hai commit; một câu duyệt kế hoạch không tự tạo verdict. Nếu còn finding thì giữ nhánh công khai hiện hữu; quay lại đúng packet có quyền sửa.
2. Hai bộ nguồn do #1613/#1623 và #1639 giữ trách nhiệm. So OID, blob, trạng thái và người giữ ngay trước khi dùng. Đối chiếu chính thức `ai-dang-giu` trên tất cả ref cho cả đường sản phẩm và driver. Chờ #1663 nhả `.claude/dev/packet_loop_test.py` hoặc phối hợp dưới authority được repo cho phép; không cấp lease cạnh tranh. Nếu nguồn upstream thay đổi thì dừng để so lại đúng cây. Các bản thử đã làm chỉ là phép đo ở checkout cô lập.
3. Chọn chính hai snapshot bất biến đã được đọc, kiểm pre-push bắt buộc ở §12(a) trên SHA của ref được công bố, cùng các điều kiện áp dụng của M5/M12. Đọc lại remote và trạng thái trước khi tạo ref. Kiểm tree và object sau khi tạo; giữ nguyên Issue/PR và branch sản phẩm hiện tại.
4. Ghi intent bền trước khi dispatch; nếu response API mất, tìm lại run qua ref/SHA/sự kiện/attempt và thời gian đã ghi. Khi không chứng minh được chưa gửi, giữ unknown và dừng. Một run/attempt, một Windows standard, job giới hạn 180 phút; không re-run hoặc khởi động CI tổng.

## Lượt đo hosted

Driver checkout sạch đúng cây `c2f8b18a9d98da434d84da36d441cb76b2394618` đã được duyệt. Mỗi lần chạy gắn head/tree, run và attempt. Thực hiện các bước sau:

- Cài archive actionlint 1.7.7 chính thức dưới điều kiện thiếu unzip, sau đó chạy đúng G5 Windows 0/8 từng bị chặn setup. Ghim CPython 3.12.10 x64, rồi 3.13.17 x64 cho launcher. Cài dependency trong từng môi trường, giữ cơ chế setup-python trên PATH. Dùng PyYAML 6.0.3 và jsonschema 4.26.0 theo launcher CI.
- Dựng tập các ID ở hai mảnh Windows 2/4 bị chặn setup trên C gốc, lấy giao với các ca còn áp dụng rồi thêm hai ID admission và một ID hồi quy mới. Tổng cộng 251 tên duy nhất; băm SHA-256 danh sách đã sắp xếp với mỗi tên một dòng là `0d84f89f4e7141b80084c2945f0072cadbd35dec3bc79c6f35c7013f9c79e07d`. Chạy qua bộ chấm native của kho và kiểm tập thực đo.
- Chạy hai ca launcher đỏ với Python 3.13 và `--lap-ca <ID> --lan 1`.
- Chạy riêng `ops/ci_provenance_test.py` với Python 3.12, một worker mặc định, chế độ đủ, trần 5400 giây; native oracle phải xanh và đủ 618 ID. Mốc START/END theo từng đơn vị gửi ra log trong lúc chạy; tới lúc mất runner chỉ kế thừa dòng thực sự đã phát/đối chiếu. Các job gom cũ được đối chiếu bằng artifact và kết quả thật. Chỉ báo thành công cho các phép có kết quả tương ứng trong run chẩn đoán; mọi thiếu dữ liệu hoặc lỗi phải giữ nguyên.
- Không chạy lại 19 bộ registry đã đạt, toàn CI, M9, các mảnh hoặc bộ xanh ngoài phạm vi, hoặc bộ launcher đầy đủ. Không dùng ngân sách AI thêm. Không công khai prompt/credential/biên nhận riêng, không merge, land hay bật rollout.

Bất kỳ thay đổi SHA, đích công khai, số lượt hoặc ngân sách hosted nào đều nằm ngoài đề xuất đã ghim.
