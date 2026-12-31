verdict: changes_requested
reviewed_sha: ca771d00397544fb1d07d251de82e77ecf7649a8
spec_sha256: 4ac1771815152016e2382836c414d5d04968c3e578dfb3b8612cfdff141dc0c8

# Review đặc tả wp1939 r2, lượt 1

SHA-256 và HEAD khớp. Review còn hai finding P2 và một finding P3.

## ĐỐI CHIẾU PACKET CŨ

Đã đọc bốn verdict wp1929, kiểm từng bản ghi Q5 bằng `kiem-verdict` và kiểm SHA-256 r4 `16b37522c4ea032a84db0bb4608675831ebb116f6a3779c926d6fb63a5ad9c74`.

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F04 | **VÁ HỜ** | `python3 -B phep-do/summarize.py` xác nhận N7 chết ở y01, rc 3, `[thu tu] [kho tran]`. `python3 -B phep-do/probe.py order zero` cho hai đột biến ngoài bảng đều rc 0 ở y01–y05 và H4. Với ngày bằng nhau, nhánh bị xoá đổi từ `ops/a` sang `ops/z`. Với ngày `0` ở khô không trần, biên nhận đổi từ `khong_do_duoc/D6.tuoi` sang `tag se_lam` và `nhanh se_lam`. |
| F05 | **VÁ SINH LỖI MỚI** | `python3 -B phep-do/evidence.py` cho S6 bỏ/thừa nhánh, M3 sai đích, M5 SHA rút gọn, M6 thiếu mục và M4 thiếu object kèm vi phạm đều `DO`. `python3 -B phep-do/attempt.py` cho a1 `failure R=DO A5=DO`, a2 `success R=DAT A5=DAT`. Phép đọc dấu mới nhận `dau_vao: hong dau_vao: …` là `DAT`. R còn đổi màu theo replace ref trong kho kiểm chứng mà dấu mới vẫn khớp. |
| F11 | **ĐÃ VÁ THẬT** | `python3 -B phep-do/probe.py m1` tạo commit thật thiếu committer. Git cho `rev-list → 0`, `for-each-ref → ''`. B thử rc 1 trong cả hai chế độ có trần, `ValueError`, vắng biên nhận. Bản thử rc 0 trong cả bốn chế độ, nhánh hỏng luôn `khong_do_duoc/D6.tuoi`, nhánh cũ `se_lam` khi khô và `da_lam` khi thật. Đột biến đưa phép ép kiểu cũ trở lại chết đúng `[hong thieu '0']`. |

`python3 -B phep-do/meta.py` đếm các cặp `(loai, luot)` không approve mà trong `findings` thực sự có lớp đó. Năm tổng từ hai trở lên đúng thứ tự bảng đặc tả là **4, 4, 3, 2, 2**. Sáu lớp còn lại đều đúng một lần. Cột kế thừa bằng hai đúng Q3 mục 2. F04 và F05 vì thế chạm lần xuất hiện thứ ba trong wp1939 tại lượt này theo Q4. Mỗi lớp cần một mục sổ mới neo lượt 1 trước khi tiếp tục đường vá. Lượt r1 bị ngắt có một lời gọi đã khai, không có verdict để đếm một lần xuất hiện lớp. Chưa có chuỗi chuyển tiếp nội bộ wp1939 để tính hội tụ. Hai mục sổ của wp1929 neo lượt 4 thuộc phần không đo được offline.

## BẢNG LỚP

| class_slug | Finding IDs | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F04 | Mở | P2 | Chốt cả khóa phụ khi bằng ngày và giá trị ngày Git nguyên dạng theo từng chế độ. | N7 chết, H1/H2 sống. Hai kho bare cho thấy hậu quả. |
| `chay-kho-khong-co-bien-ghi-ro` | F05 | Mở | P2 | Khoá cách đọc ngày gốc, so toàn khuôn log, giữ tập đầu vào và neo attempt. | S6, M3–M6, M8 đã đo, H3/H4 tái hiện lỗi còn lại. A5 thật chưa chạy. |
| `tuoi-khong-neo-sha` | F01 | Đóng | — | Ngày đọc theo SHA mà vòng dùng, chốt so đủ OID. | y04 xanh, đọc theo ref và sửa đuôi SHA đều chết. Lớp bằng chứng của R theo dõi riêng tại F05. |
| `kiem-pham-vi-adr-thieu-ve-am` | F07 | Đóng | — | Cố định toàn blob ADR và so danh sách đường dẫn cùng phần văn bản AST. | B và bản thử có OID khác nhau, khớp phép dựng thay đúng bốn dòng. T chưa có. |
| `sai-diem-hoi-chu-kho` | F08 | Đóng ở phép đo cục bộ | — | Kiểm điều kiện Mission và cổng thực tế ở thời điểm hành động, dẫn mã E2 cho quyền còn ở chủ kho. | K6 và quyền cấp lease đọc được. Nội dung Mission và quyền trên Issue chưa xác minh offline. |
| `moc-tuoi-khong-dong-nhat` | F02 | Đóng | — | Chung mốc `luc_utc` cho mọi đường. | y01 và các đột biến 6/8 ngày, giờ máy, đổi biên. |
| `ngay-khong-do-duoc-khong-co-doi-chung` | F03 | Đóng | — | Giữ đối chứng B đỏ, thử nguyên trạng và lỗi lệnh. | A2 trả `[hong` và `[ca lenh]` đúng mẫu. Độ phủ chế độ khô của fixture theo F04. |
| `fixture-phu-thuoc-moi-truong-may` | F06 | Đóng | — | Ghim tiếp đầu ngày cho nhánh và mốc ca, thử với ngày môi trường. | 73/73 ca trong hai môi trường Linux. |
| `duong-ra-khi-cham-tran` | F09 | Đóng | — | Tách theo Q3 khi đã hết trục còn cần dùng, dùng Q4 cho lớp lặp. | Mục luật dừng dẫn đúng Q2–Q4, không khai ngân sách mềm. Sổ cũ chưa đo. |
| `anh-chup-h1-doi-nghia-lenh-dung-chung` | F10 | Đóng theo phạm vi | — | Giữ nguyên ảnh H1 của B và khoanh công việc sửa H1 sang packet kế nhiệm. | So byte `dung_guong`, `TienDo`, `lenh_pr`, `lenh_may`. Cửa sổ H1 vốn có vẫn được ghi ngoài phạm vi. |
| `ngay-hong-lam-sap-xep-dung-ca-luot` | F11 | Đóng | — | Chuẩn hoá ngày lỗi theo từng SHA, dùng chung bảng ngày đã chuẩn hoá cho thứ tự. | M1 đủ bốn chế độ, đột biến `tuoi_xep_ep_kieu_ngay_rong` chết đúng dấu. |
| `thoi-diem-ghi-dau-dau-vao` | F12 | Mở | P3 | Định nghĩa lúc phải phát dấu khi đã có bảng nhánh và phép đo sau đó lỗi. | H5 rc 3 có lỗi gốc, không biên nhận/dấu, không có tác động lên kho fixture. |

Còn **0 P0, 0 P1, 2 P2, 1 P3**. Hai lớp P2 tiếp tục từ wp1929, một lớp P3 phát hiện ở lượt này.

## FINDING

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

Sửa G4, các hàng `[thu tu]`, `[hong` và A1 (dòng 58, 89, 93, 96). N7 đã bị bắt. Hàng thứ tự mới buộc các ngày khác nhau, nên thiếu chốt tên khi ngày bằng nhau. Đột biến đảo tên riêng khi có trần qua y01–y05 và H4, đều rc 0. Với hai nhánh cũ có cùng giây committer và `--ap-dung --toi-da 1`, bản thử xoá `ops/a` và dời `ops/z`. Đột biến xoá `ops/z` và dời `ops/a`. Như vậy một triển khai qua các chốt đã định vẫn có thể xoá nhánh khác với thứ tự quy định.

Hàng `[hong` đòi cả trường hợp Git in `0` nguyên dạng ở chế độ khô không trần, rồi thêm rỗng và chữ. y03 chỉ chạy hai biến thể tiêm rỗng/chữ cho chế độ đó. Đột biến coi `0` là cũ riêng ở chế độ đó qua y01–y05 và H4. Với commit thiếu committer, nó ghi cả tag lẫn nhánh `se_lam` và tạo một biên nhận khô sai dùng để duyệt dọn. Bản thử gốc ghi đúng `khong_do_duoc/D6.tuoi`. Nguồn đo cho hai phản chứng là `python3 -B phep-do/probe.py order zero`, log đã lưu tại [probe.log](phep-do/probe.log).

Thêm kho có hai nhánh cũ cùng giây với tên khác nhau, bắt đúng thứ tự ở cả hai đường có trần và nhánh thật sự bị xoá khi làm thật. Giết đột biến đảo khóa tên ở `[thu tu]`. Giữ ba lần chạy khô không trần cho mỗi loại commit hỏng, với lần đầu để nguyên byte Git, rồi mới tiêm rỗng và chữ. Thêm đột biến chỉ bỏ chốt `0` ở đường khô không trần. Chốt theo bảng cũng cần so đủ thứ tự và hậu điều kiện ở mỗi đường mà các giá trị dùng chung có thể tách ra.

### F05 · P2 · `chay-kho-khong-co-bien-ghi-ro`

Sửa luật R và các vế A3/A5 dùng R (dòng 98–102, 111–115). R chỉ định đọc ngày bằng `git rev-list --no-walk --timestamp` theo SHA trong kho của người đo. Git có thể đọc ngày từ đối tượng thay thế cục bộ ở cùng tên SHA. Với một biên nhận đúng, `python3 -B phep-do/evidence.py` cho R `DAT` trên kho gốc và `DO` sau khi thêm một replace ref cục bộ, ngày nhìn qua Git đổi từ `1578355200` sang `1262304000`. Giữ replace ref và đổi mục nhánh mới thành `da_lam`, cùng một nhánh mới hợp lệ thứ hai để đủ mẫu, thì R trả `DAT`. Dấu đầu vào vẫn khớp vì các cặp tên/SHA giữ nguyên. Land Operator làm đúng lệnh được đặc tả có thể ghi đạt bằng chứng dù mục xoá trỏ vào commit chưa đủ bảy ngày, hoặc mở packet sửa vì một biên nhận đúng bị đánh đỏ.

G5 và luật R mới còn lệch ở phép so khuôn log. Thêm tiền tố `dau_vao: hong ` vào chính dòng hợp lệ của biên nhận thật thì script mẫu trả `DAT`, dù dòng sai khuôn. Một tiền tố thời gian của Actions cũng được script chấp nhận, cần giữ trường hợp hợp lệ đó. Phản chứng này dùng dữ liệu fixture và log mô phỏng, không có kết luận về attempt lịch thật. Output tại [evidence.log](phep-do/evidence.log).

Đo ngày từ đối tượng gốc trong cả đường ghi lẫn kiểm, vô hiệu hóa replace refs và định rõ cách xử lý việc đọc một object thất bại mà vẫn bảo toàn vi phạm đã biết ở mục khác. Định rõ cách bóc phần đầu do GitHub thêm rồi khớp toàn bộ đúng một thông điệp `dau_vao:`. Bắt thêm hai đối chứng replace ref và hai dấu trên cùng một dòng. Giữ phép kiểm tập tên/SHA, quan hệ tag/nhánh, ưu tiên ĐỎ và neo attempt vì các phản chứng cũ tương ứng đã đổi màu đúng.

### F12 · P3 · `thoi-diem-ghi-dau-dau-vao`

Làm rõ G5 dòng 59 và chốt `[ca lenh]`. G5 nói in đúng một dấu trước mọi quyết định. G3 dừng cả lượt khi đọc ngày thất bại. Trong bản thử, dấu đứng sau lệnh đọc ngày. Phép tiêm lỗi sau khi đã dựng đầy đủ bảng nhánh cho rc 3, không biên nhận, stderr chỉ có `DỪNG [3]: đọc ngày commit rc=1: gia`. Không có tác động lên nhánh hay tag. Output ở [probe.log](phep-do/probe.log).

Chốt thứ tự cho toàn lớp lỗi khởi tạo. Nếu đã đọc xong bảng nhánh thì in dấu trước truy vấn ngày, kể cả truy vấn sau đó thất bại. Nếu chủ ý chỉ in dấu cho lượt đã qua các phép đo chung, ghi điều kiện đó ở G5. Dùng cùng ca lỗi lệnh để đo nhánh điều kiện được chọn và giữ yêu cầu rc 3, vắng biên nhận.

## ĐỐI CHIẾU MỤC TIÊU, TIÊU CHÍ VÀ LUẬT

| Mục | Kết quả |
|---|---|
| G1, ADR-0070 | Phép dựng từ B cho đúng toàn văn và blob G1. D6(a) bổ sung điều kiện giữ, các điều kiện D5 vẫn được thử qua ca cũ. D3/D4 có đối chứng khô/thật y02 và D7/D8 giữ nguyên phạm vi mã. Ngày không đo được được G3 đặt rõ cả hai hậu điều kiện giữ nhánh và không tag. |
| G2 | y01 đo biên bằng giây, ngày tương lai, nhánh đã gộp, committer tách author. y02 đo cả hai đợt, y04 so đủ SHA khi ref gương lùi. CLI từ chối `--packet` cùng `--toi-da`, nên hai cách khởi tạo bảng ngày không xung đột khi dọn packet. |
| G3 | M1 và y03 bao phủ commit thiếu/hỏng cùng việc đi tiếp, y05 kiểm lỗi cả lệnh trong bốn chế độ. Vế nguyên dạng `0` khi khô không trần lọt chốt của bản thử. Dạng chữ nhiều từ làm parser mẫu sập khi tiêm đầu ra, chưa thấy Git thật in dạng đó. Ghi cả hai nhánh định dạng vào chốt nếu đặc tả giữ cách nói mọi đầu ra không phải số. |
| G4 | Phép giữ không chiếm trần chết đúng ở `[tran]` và `[di tiep]`. Có chốt đảo thứ tự ngày ở khô có trần và áp thứ tự ngày oan ở đường không trần. Phép đo khóa phụ còn thiếu theo F04. |
| G5 | Đã xác minh dấu lấy trực tiếp từ `TienDo` và dấu vẫn loại đúng nhánh mặc định tên `main`. Ba đột biến dấu đúng màu. Thời điểm dấu trên đường lỗi lệnh cần chọn rõ ở F12, khuôn đọc dấu cần chỉnh ở F05. |
| G6, A1 | Fixture định ngày tường minh, hai môi trường đủ 73 ca. Bộ đã ghi 35/35 dấu mong đợi và đột biến H4 chết đúng ca. Hai phản chứng nhắm vào nghĩa vụ thiếu chốt được ghi ở F04. |
| A2 | y02 rc 0 với mã B. y01, y03, y04, y05 rc 3 lần lượt bắt đầu `[kho]`, `[hong`, `[sha]`, `[ca lenh]`. H4 xanh ở B và bản thử. |
| A3 và R | Hai biên nhận thật lưu sẵn đổi màu đúng. 523 SHA phân giải đủ. Cấu trúc mới bắt thiếu/thừa nhánh, tag lệch, OID ngắn và ưu tiên vi phạm biết được. D5 trôi trạng thái của nhánh cũ vẫn có thể cho R ĐẠT theo đúng giới hạn của A3. Các phản chứng xanh giả/đỏ oan còn lại thuộc F05. |
| A4 | Ba đường dẫn, check whitespace, blob, AST, ca/đột biến cũ, hai môi trường, ADR, doctrine và Ruff có số đo kèm dưới đây. Cổng yêu cầu checkout Executor hoặc exact T được giữ ở trạng thái chưa đo. |
| A5 | `run_id` + `run_attempt` ở tên artifact và ghi log/step cùng attempt đủ để lưu cả lần thất bại và lần chạy lại. Hai lượt mô phỏng M8 xác nhận ĐỎ được giữ khi bước ghép hỏng. R vẫn có thể cấp sai màu theo F05. A5 lịch thật chưa đo. |
| L1, L5 | Các số 531/484/128 và 138/393/372/356 có đơn vị/mốc. Hai lượt lưu cùng `luc_utc`, tập 531 tên/SHA khớp. Kích thước có nền và thời điểm, cổng B neo ba blob. Số lease/PR là dữ kiện thời điểm, quét lại lúc cấp lease. |
| L2 | G1 chiếu ADR, G2–G5 chiếu mã, G6 chiếu bộ kiểm. Tên artifact và log dùng workflow sẵn. Các cách vá F04/F05/F12 có thể nằm trong ba đường dẫn đã khai và câu chữ đặc tả. |
| L3, L6 | Mỗi hàng có dấu và phép âm đối chứng, A2 dùng B, A4 dùng toàn blob so byte. Số mục log được kiểm theo từng lượt, các quy tắc số viết bằng chữ và phủ vị trí cổng không liên quan đến hash/OID. Độ phủ biên, cách xác định thông điệp hợp lệ và hậu quả sai màu thuộc F04/F05. |
| L4, ADR-0068/0069 | 11 dòng lớp khớp Q4 và bảng kế thừa đúng Q3. Chốt P2 theo ADR-0060 M1 dựa vào nhánh bị xoá sai thứ tự hoặc chứng cứ có thể cấp sai màu. |
| L7, ADR-0067 | Các câu hỏi quyền ở bảng dòng 127–136 dẫn E2 và vật mang theo. K6, allowlist cấp lease và chuyển tiếp ở thời điểm dùng cổng được kiểm ở mã/tài liệu. A5 ghi vấn đề vào Issue và mở packet sửa, chưa yêu cầu chủ kho ra quyết định. Cổng/phạm vi thao tác D5/D9 phù hợp khai E4/E5. Quyền Mission và hai mục sổ chưa đo offline. |

## BẢNG SĂN

Các hướng H1–H7 dưới đây được so với bốn verdict wp1929. Các tên N, S, M giữ nghĩa của lượt 4 wp1929.

| Hướng | Giả thuyết | Lệnh | Output thật cắt gọn | Kết luận |
|---|---|---|---|---|
| H1 mới · bằng ngày | Đảo khóa tên khi bằng giây vẫn qua các chốt, đổi nhánh bị xoá dưới trần. | `python3 -B phep-do/probe.py order` | `tie.py` rc 0 ở y01–y05, H4. Gốc `ops/a da_lam`, đột biến `ops/z da_lam`. | **LỖI** F04 |
| H2 mới · ngày 0 không tiêm | Bỏ riêng `0` ở đường khô không trần sống vì y03 chỉ tiêm rỗng/chữ tại đó. | `python3 -B phep-do/probe.py zero` | `zero.py` rc 0 ở y01–y05, H4. Commit thiếu committer cho `tag se_lam` và `nhanh se_lam`. | **LỖI** F04 |
| H3 mới · hai dấu cùng dòng | Bộ đọc nhận một dấu hợp lệ ở đuôi một thông điệp sai khuôn. | `python3 -B phep-do/evidence.py` | `duplicate marker same line … DAT`, prefix thời gian Actions cũng `DAT`. | **LỖI** F05 ở script đọc mẫu |
| H4 mới · replace ref trong kho đọc | Cùng OID và dấu cho nhóm ngày khác nếu kho đọc có thay thế đối tượng. | `python3 -B phep-do/evidence.py` | `dates overlay/raw 1262304000 1578355200`, biên nhận đúng `DO`, biên nhận sai `DAT`. | **LỖI** F05 |
| H5 mới · dấu khi truy vấn ngày lỗi | Đã có bảng nhánh nhưng dừng trước khi in dấu. | `python3 -B phep-do/probe.py input_failure` | `3 False`, stderr `DỪNG [3]: đọc ngày commit rc=1: gia`, không có `dau_vao:`. | **LỖI** F12 về câu chữ |
| H6 mới · đầu ra ngày nhiều từ | Một token ngày không phải số chứa khoảng trắng có thể làm parser dừng cả lượt. | `python3 -B phep-do/probe.py input_failure` | Tiêm `bad date <SHA>` cho rc 1, không biên nhận, `ValueError: too many values to unpack`. | **LỖI** của bản thử với đầu ra tiêm, chưa đo được dạng này từ Git thật |
| H7 mới · mặc định tên khác | Bảng dấu bỏ cứng nhánh `master` thay vì nhánh do `TienDo` xác định. | `python3 -B phep-do/probe.py default_branch` | rc 0, `stamp_equal True master_input True`, mục gồm `master`, `ops/moi`. | **KHÔNG PHẢI LỖI** của bản thử |
| N7 | Cắt khóa ngày khi khô có trần vẫn qua. | `python3 -B phep-do/matrix.py` và `probe.py order` | y01 rc 3 `[thu tu] [kho tran]`, H4 rc 0. Thứ tự khô đổi từ z/a thành a/z. | **KHÔNG PHẢI LỖI** đối với phản chứng N7 |
| S6 | R nhận tập thiếu/thừa hoặc D5 đổi lý do giữ. | `python3 -B phep-do/evidence.py` | `omit DO`, `extra DO`, `D5 drift DAT`. | **KHÔNG PHẢI LỖI** theo phạm vi A3 |
| M1 | Thiếu committer làm hỏng sort có trần. | `python3 -B phep-do/probe.py m1` | B rc 1 với trần, bản thử rc 0 đủ bốn chế độ và xử lý nhánh kế tiếp. | **KHÔNG PHẢI LỖI** của bản thử |
| M3 | Tag tên nhánh mới với SHA cũ lọt R. | `python3 -B phep-do/evidence.py` | `DO … tag lech`. | **KHÔNG PHẢI LỖI** của bản thử |
| M4 | Một object thiếu lấn màu ĐỎ đã xác định. | `python3 -B phep-do/evidence.py` | Thiếu + vi phạm tuổi `DO`, thiếu riêng với dấu khớp `CHUA DO DUOC`. | **KHÔNG PHẢI LỖI** với object thiếu đã thử |
| M5 | SHA viết tắt được chấp nhận. | `python3 -B phep-do/evidence.py` | Dấu tính lại cho đúng tập sửa vẫn `DO … sha khong du 40`. | **KHÔNG PHẢI LỖI** |
| M6 | Bỏ toàn bộ mục của nhánh trẻ thứ hai vẫn qua A5. | `python3 -B phep-do/evidence.py` | `DO … tap muc lech dau vao`. | **KHÔNG PHẢI LỖI** với dấu nguyên vẹn |
| M8 | Attempt mới hoặc lỗi ở bước ghép che màu ĐỎ cũ. | `python3 -B phep-do/attempt.py` và đọc hai lệnh trong workflow | a1 `failure R=DO A5=DO`, a2 `success R=DAT A5=DAT` với cùng head mô phỏng. | **KHÔNG PHẢI LỖI** theo thứ tự áp tiêu chí, A5 thật chưa đo |
| M9 | Từ khóa Windows trong thân đột biến kích hoạt M3 bước 2. | `python3 -B phep-do/meta.py` và `python3 -B phep-do/windows.py` | r4 có 1 `encoding=`, r2 có 0 từ khóa và classifier trả `unknown`. Bản dựng thêm lại `encoding=` trả `required`. | **KHÔNG PHẢI LỖI** của đặc tả |

## BẢNG ĐO

Linux, Git 2.43.0, môi trường thử cấm Git transport ngoài `file`. Reviewer độc lập OpenAI Codex (GPT-6), API có shell cục bộ. Đã dùng kho bare và API giả cho mọi ca làm thật. HEAD của kho được review là `ca771d00397544fb1d07d251de82e77ecf7649a8`, tree `0ad026fe83b852e44da0610e7ae1b6fe8421015c`. Checkout rời của bản thử neo `93ada135f6b702c21e6f30efd1395b044def4b2a`. Tree sau áp patch đo bằng index riêng là `12805c755aa90d9b3296646314e5a7ca5ec14f78`. Các số dưới đây là phép đo reviewer ngày 26-12-2026 và chứng cứ đầu vào neo lúc 08:53:20Z cùng ngày.

| Mục | Lệnh hoặc phép kiểm | Output và giới hạn |
|---|---|---|
| Định danh | `sha256sum cay-kho/ops/specs/wp1939-r2.md`, `git -C cay-kho rev-parse HEAD` | Khớp cả hai neo. `git status --porcelain` của `cay-kho` rỗng. |
| Diff, cỡ và trần | `git -C ban-thu diff --numstat`, `python3 -B phep-do/meta.py` | ADR +4/-1, mã +21/-7, test +191/-17. 3 tệp, tổng **216** dòng thêm, trong trần ADR-0053 là 6 tệp/450 dòng thêm. Ba đường dẫn đúng write set, `diff --check` rc 0. |
| Blob B và ADR | `python3 -B phep-do/meta.py` | Ba blob B đúng dòng 37 theo thứ tự `de3fb16e64fdd288ef9faa79e26f7ae082d5627c`, `d33606731bb91fcec93b75ae3a55c96edc055c96`, `967d90888dfeb2b25578809bf69a34a589447255`. ADR của bản thử `ff98d71d796cc38055e95bbb673d7d20eddf47ef`, dựng đúng bốn dòng. |
| A4 AST | `python3 -B phep-do/meta.py` | 39 hàm/lớp cũ, chỉ `lenh_nhanh` đổi. Thêm đúng `ngay_theo_sha` và một khai báo ngoài hàm `TUOI_NHANH`. Trong 68 thân ca cũ chỉ H4 đổi, trong 84 đột biến chính cũ chỉ neo của `toi_da_theo_ten` đổi, 2 tự kiểm giữ nguyên. |
| A1/A2 và môi trường | `python3 -B phep-do/matrix.py` điều phối `python3 -B ops/don_rac_test.py --mot-ca <ca>` với 4 luồng. `summarize.py` đưa kết quả đã đo qua bộ đếm của harness, không chạy lại ca. | Bản thử y01–y05 và H4 đều rc 0. Với `DON_RAC_MA` trỏ B thử, y01 `3 [kho]`, y02 `0`, y03 `3 [hong sai '']`, y04 `3 [sha]`, y05 `3 [ca lenh]`, H4 `0`. Tổng 73/73 ca ở cả hai môi trường, lần có ngày thừa kế dùng `2026-12-26T08:57:16Z`. |
| Đột biến | `matrix.py` chạy từng file đột biến trên đúng ca đích, `summarize.py` kiểm cả dấu. | 119/119 đột biến chính rc 3 và `DO:<ca>:`, 35/35 mới đúng dấu, H4 chết ở chốt nhánh cũ nhất. Hai đối chứng cách phân hạng cho `TIN_DUNG_GIA` (rc 4) và `SONG_SOT` (rc 0) đúng kỳ vọng. Bộ đếm ghi `TONG: DAT`. Xem [matrix.log](phep-do/matrix.log) và [totals.log](phep-do/totals.log). |
| A3 biên nhận B | `python3 -B phep-do/evidence.py` và `B.rc` | Biên nhận gốc rc 0. **531** nhánh, **484** `se_lam`, trong đó **128** mới. Toàn bộ **138** mới và **393** cũ. R `DO`, có 101 tag nhóm mới. |
| A3 biên nhận bản thử | `python3 -B phep-do/evidence.py` và `T.rc` | Biên nhận gốc rc 0. **138** mới, **393** cũ, 0 không đo được. **372** tag đều cũ, **356** nhánh `se_lam`. Dấu khớp **531** cặp tên/SHA. Đã đọc đủ **523** SHA phân biệt, **393** nhánh cũ cùng trạng thái/mã giữa hai biên nhận. R `DAT` trên dữ liệu gốc. |
| ADR và lint | Trong bản thử, `python3 -B .claude/dev/packet_loop.py adr-song --root .`, `doctrine-scan --root .`, `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` | Cả ba rc 0. 70 ADR khớp bảng, 20 tệp doctrine sạch, Ruff 0.17.8 đúng bản CI ghim. |
| A4 selftest | Hai lệnh `python3 -B scripts/tl.py --selftest` chạy song song ở B thử và bản thử | Cả hai rc 1 và đạt **1777/1794**. Tập **17 ID đỏ** trùng nhau, chênh lệch rỗng. Đặc tả ghi 16 lỗi trong sandbox người soạn. Ở hai bản sao shallow của lượt này, `wp1099_nlm_nap_lai` báo không đọc được blob của nền lịch sử, blob đó có trong `cay-kho`. Kết quả tại [self-B.log](phep-do/self-B.log) và [self-T.log](phep-do/self-T.log). Cổng Executor còn chưa đo. |
| A4/evidence mốc thi công | CI, `full_mutant_audit`, connector, audit và selftest trên checkout Executor | **KHÔNG ĐO ĐƯỢC** ở lượt này. B lúc cấp lease và T chưa có ở đây. |
| A5 thực | Workflow chạy theo lịch trên hai blob đã land | **KHÔNG ĐO ĐƯỢC**. M8 chỉ là mô phỏng nhằm kiểm thứ tự quyết định. |
| Dữ kiện GitHub | Plan revision 2 của Mission #1506, Issue #1939, hai mục sổ `xet_lai_cach_lam` và `khac` trên Issue #1929 neo lượt 4 | **KHÔNG ĐO ĐƯỢC OFFLINE**. Chưa kiểm phát biểu plan chỉ gồm DON-RAC-A, B, C, quyền từ Issue, và nội dung/neo sổ. Số lease và PR chạm đường dẫn cũng cần đo lại ở mốc cấp lease. |

## CHỐT WINDOWS

Áp ADR-0060 M3 theo thứ tự trên diff B thử đến tree bản thử.

1. Bước 1 không khớp. Diff có hai tệp mã và một ADR, nên ở ngoài làn lưu trữ M8.
2. Bước 2 không khớp. Diff không chạm nhóm đường dẫn bắt buộc, khai `windows: unknown`, và `git diff -U0` trên hai tệp Python có 0 dòng thêm chứa 7 từ khóa M3. Đưa `encoding=` của M9 trở lại thân đột biến tạo kết quả máy `required`. [windows.log](phep-do/windows.log)
3. Bước 3 không khớp vì có hai tệp `*.py`.
4. Máy phân loại `unknown`. Reviewer chốt **`not_required` cho bản thử**. Phần thay đổi chạy trong `lenh_nhanh` trên workflow Ubuntu. Task Windows gọi `may` và phép so AST xác nhận đường đó cùng các cấu phần chung giữ văn bản. Trên B..T phải chạy lại M3 từ bước 1. Nếu K6 tại mốc thi công vẫn trả `unknown`, bản hiện tại của cổng đòi dòng `windows: <H> not_required` của chủ kho theo E2. Windows CI theo A4 thuộc bằng chứng exact T.

## KIỂM BẢN GHI Q5

`python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json` trả rc 0 và `HỢP LỆ: wp1939 dac_ta-1 ket_luan=changes_requested`. `doi_chieu` rỗng vì đây là lượt 1. Với ba finding hiện tại, yêu cầu `bang_lop` rỗng xung đột với Q5 và bộ kiểm. Bản thử để rỗng trả rc 12, `bang_lop phải đúng tập lớp có finding hợp lớp của doi_chieu`. Bản ghi hợp lệ liệt kê đúng ba lớp có finding của lượt này.
