verdict: blocked
reviewed_sha: e81fb399627ce3b226b8c2cbc0eda9c584643f76
spec_sha256: b286c5fee674fbbfcae8a903ec5e19ab91c9507ac075e83f0382e673b235b0e1

Đang đo độc lập trên bản sao rời.

## FINDING

### F17 · P3 · `nghiem-thu-khong-phu-tung-chot`

Sửa G5, câu “Ở các ca ấy, lượt chạy con chết vì lỗi ngoài điều đang đo thì ca ra mã thoát 4”, và chốt phân hạng tại `ops/don_rac_test.py:703–716`. `chay_xong` đã sửa đúng các đường y01–y04, y06–y07. y05 chỉ nhận diện lỗi vô can không có traceback khi mã thoát con đúng bằng 3. `python3 -B .wp1944-lab/rank_probe.py` tiêm lỗi ở `dung_guong`, trước chỗ gọi `cat-file`: cả bảy ca ra 4 với `ValueError` và `Dung(3, 'vo can')`; riêng y05 với `Dung(2, 'vo can')` hoặc `SystemExit(1)` vẫn ra 3 và `GIET` với dấu `[ca lenh]`. y05 của r2 cũng đưa lỗi này vào `bang()`, nên đây là phần còn sót của lớp cũ. Hậu quả là một thay đổi hồi quy về sau có thể được tính là bị đúng chốt G3 bắt dù lượt thử chưa tới điểm đọc ngày. Mã đóng băng hiện tại đi tới điểm đọc ngày và A1 khóa blob của nó, nên mức là P3.

Cho y05 ghi dấu riêng khi lượt thực sự nhận payload tiêm của `cat-file --batch`. Thất bại trước dấu đó là lỗi chạy ca, còn lượt trả thành công sai hậu điều kiện hoặc trả sai mã/lý do **sau** dấu đó mới là phản chứng của G3. Thêm tự kiểm ở bước dựng gương với mã 2 và một lối thoát không traceback. Giữ đối chứng nền `y05` đỏ vì bỏ hẳn phép đọc và hoàn thành lượt với biên nhận, cùng các đột biến y05 đỏ do sai hậu điều kiện sau khi đã đi vào phép đo.

### F18 · P2 · `doi-chieu-write-set-bo-sot-duong-dan`

Sửa câu A1 “`git diff --name-only B T` đúng bằng `write_set`” và lời khẳng định “sửa thêm một tệp đều đỏ”. Git cho lệnh đó kế thừa `diff.ignoreSubmodules`. `python3 -B .wp1944-lab/tree_probe.py` dựng cây đúng ba blob rồi stage thêm đúng một gitlink, như trường hợp lỡ đưa một checkout lồng vào index. Cây `8fd9fc758895a23839ccd338d9c79facf05049a6`: cả hai vế A1 theo nguyên văn xanh với cấu hình `diff.ignoreSubmodules=all`; `git diff --check B T` cũng rc 0. Phép đọc độc lập `git diff --name-status --no-renames --ignore-submodules=none B T` in thêm `A extra-embedded`; `ls-tree` xác nhận mode `160000`. Cấu hình mặc định bác cây này. Với cấu hình trên máy, người thi hành có thể áp đúng bản vá và đo đúng lệnh A1 nhưng xác nhận một commit chứa đường dẫn ngoài write set. Đây là đường xanh giả của A1 và trái PROTOCOL §5 / INV-09. Các cổng kiểm tra phạm vi độc lập, nếu có ở bước sau, vẫn phải giữ.

Đo toàn bộ cây với `git diff --name-only --no-renames --ignore-submodules=none -z "$B" "$T" --`, đòi rc 0 và so tập đường dẫn phân tách NUL. Giữ vế so mode, loại và blob cho từng đường dẫn. Đối chứng một gitlink dưới `diff.ignoreSubmodules=all` phải đỏ, bên cạnh cây thêm tệp thường và cây chỉ đổi bit thực thi. F15 vẫn đóng ở vế thêm byte/lệnh vào một trong ba blob. F18 thuộc vế đọc tập đường dẫn của cả cây.
