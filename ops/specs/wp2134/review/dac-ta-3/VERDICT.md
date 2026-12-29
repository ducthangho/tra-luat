verdict: changes_requested
reviewed_sha: 831294490d377d043223c32cb3ee4b10f285ca7a
spec_sha256: e086be758090443799b4d5914c990bf0ad062af8a8fa141ffea40615d09343c3

# WP2134 r3 — rà soát đặc tả lượt 3

HEAD của cay-kho, băm byte trên đĩa và băm blob đặc tả trong commit đều khớp. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T mẫu là `5f16f8a301728d19074a4ea0709eb8812db9c3cb`. A1 trên T in `A1 DAT 74fc03e11217c7307f6da28863996c796a94e521`. Đối chứng âm dùng B làm ứng viên in `A1 DO` đúng hợp đồng. Các số dòng mã chỉ cây T trừ khi ghi rõ B.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 2 | Nhãn | Bằng chứng |
|---|---|---|
| F01 | **VÁ SINH LỖI MỚI** | H33 xác nhận các bố trí đã yêu cầu: remote tương đối, localhost, push, hook phía nhận, include, submodule chưa init và URL thô đã rewrite (`san6.log:2–9,27–34`). Ca `m12n` và `m12nd` tự chạy rc 0. Phép thử hậu tố vô điều kiện mới ở `don_rac.py:724–726` giữ thêm cả kho `foo.git` độc lập khi Git đang dùng kho `foo`. Chốt cũng còn bỏ sót đường lệnh tương đối và một số nguồn URL submodule. |
| F03 | **VÁ SINH LỖI MỚI** | H34 ghi đúng lỗi quyền admin/config/gốc và có đối chứng dọn được (`san6.log:10–13,35–38`). `m12nc` và `m12nd` tự chạy rc 0. Cách đọc mới ở `691–707` có thể chờ vô hạn trên FIFO; lỗi `Dung` ở ứng viên sau còn đi vòng qua cảnh báo đã hứa. |
| F05 | **VÁ HỜ** | Tự chạy đủ 14 ID ghi tên ở A2 đều rc 0, danh sách 165 đột biến khớp log và neo mã. `m12nc:1424–1427,1451–1468` đã khoá số đếm và nhánh rc 4, nhưng dùng cùng lệnh Git để tạo “khoá sót” như người dùng có thể dùng để đặt khoá tay. `m12nd:1486–1519` kiểm các đường đã liệt kê, vẫn xanh với các biểu hiện F01, F03 và F06 dưới đây. |
| F06 | **VÁ HỜ** | Năm khoá tay H35 được giữ (`san6.log:14–18,39–43`); `m12nc` tự chạy xác nhận giữ đúng byte khi lý do khác đường/khác khoảng trắng và dùng lại khoá mang lý do mới. Chính fixture `khoa_sot` tại `don_rac_test.py:1427,1453` cho thấy lệnh khoá tay dùng đúng lý do sẽ bị nhận là khoá của công cụ và worktree đủ D8 bị gỡ. B từ chối gỡ khi chỉ dùng một `--force`. |

## FINDING

### F01 · P2 · `pham-vi-chot-giu-thu-muc` · Đường đo khác đường Git dùng

H33 và H36 xác nhận các sửa đổi có hiệu lực với bố trí đã đo. Cơ chế `don_rac.py:715–747` vẫn có các đường bỏ sót hoặc giữ oan sau. Trong các bố trí dưới đây có thể dùng tên ASCII, clone riêng, không mount hay liên kết, và chỉ một lượt dọn. Giữ kho mượn bằng danh sách giữ, dùng clone nguồn đủ tuổi, sạch và đã neo.

- **Lệnh cấu hình gọi tệp tương đối.** Ở kho chính A, đặt `git -C A config alias.kiem '!./work/nguon/bin/kiem --local'`. Clone `A/work/nguon` chứa script được theo dõi và có quyền chạy. Alias shell chạy từ gốc checkout A. Dòng 723 chỉ đo nguyên chuỗi và các mảnh **tuyệt đối**. Chuỗi cả lệnh không phải tên tệp, còn `./work/nguon/bin/kiem` bị loại. Sáu câu hỏi Git không chạy alias. T có thể gỡ nguồn và làm `git -C A kiem` hỏng. Cùng lớp là đường tương đối có tham số trong các lệnh filter/diff/merge hay helper, và đường executable có khoảng trắng được shell escape. Đây là đường trong giá trị cấu hình, kể cả khi nội dung script không bao giờ được đọc.
- **URL tương đối của submodule và rewrite của remote mặc định.** Trong clone mượn, đặt `git remote set-url origin /tmp/nhom/sieu` rồi `git config url./tmp/doc-lap/sieu.insteadOf /tmp/nhom/sieu`; commit `.gitmodules` với URL `../nguon`. Git có thể tính URL submodule từ URL cấu hình thô của remote mặc định trước khi rewrite URL kết quả. Khi prefix rewrite khớp riêng `/tmp/nhom/sieu`, `/tmp/nhom/nguon` vẫn là nguồn thật. Dòng 722 bỏ cả URL thô lẫn luật rewrite, dòng 726 chỉ có remote sau rewrite để tính gốc. Đặt checkout mượn, remote sau rewrite và clone nguồn ở ba vị trí tách biệt để phép ghép từ checkout/gitdir không tình cờ trúng. Nếu Git dùng URL thô như dự đoán, khả năng init/update submodule bị mất. Ngoài ra, ở clone chưa init với `.gitmodules` vắng mặt trong checkout nhưng còn trong index/HEAD, dòng 721 cũng mất nguồn URL. Trường hợp sau khác với “nhánh khác hay kho bare” trong Giới hạn.
- **Đường dự phòng bị tính như đích đang dùng.** Kho mượn trỏ `origin` tới đường tuyệt đối `/tmp/work/nguon` và đường này là kho Git hoạt động. Bên cạnh có clone độc lập `/tmp/work/nguon.git`, đến hạn dọn. Git có thể mở ngay `nguon`, còn T đo cả `nguon.git` bất kể `nguon` có hợp lệ hay không. Dòng 725 tạo lệch khi thử đổi tên clone độc lập và giữ nó ở `D8.muon`; B dọn được và fetch/push của kho mượn vẫn dùng nguồn thật. Cách nhân mọi gốc/cộng hậu tố cũng có thể giữ các đích dự phòng của cấu hình hoạt động. Trường hợp này khác với URL thô đã bị rewrite hoặc giá trị của công cụ khác vốn đã khai ở Giới hạn.
- **Phạm vi loại cả việc dùng nguồn cấu hình chung thông thường.** Dòng 75 loại toàn bộ `include` ngoài kho, kể cả `git config --local include.path ../nguon/team.gitconfig` khi hai clone cùng nằm trong gốc quét, tệp cấu hình là tệp theo dõi của clone nguồn và không dùng liên kết. Đây là cách Git hỗ trợ trực tiếp để dùng lại alias/thiết lập nhóm. H33-include cho thấy hậu quả thực ở B và T đã giữ đúng ca này (`san6.log:6,31`). Ranh giới nên bao gồm đường chia sẻ giữa các kho trong gốc quét. Giới hạn ngoài gốc quét vẫn có thể khai riêng.

**CHỜ ĐIỀU PHỐI ĐO · H37.** Dùng H33-lệnh làm nền, đặt alias tương đối như trên và một đối chứng dùng executable nằm ngoài nguồn. Thử biến thể đường có khoảng trắng với dấu gạch ngược trong giá trị lệnh. Đo `git kiem` trước/sau, kết quả dọn và gói sao lưu. Dự đoán chắc cao cho lệnh tương đối có tham số: B/T đều dọn nguồn, lệnh phụ thuộc hỏng; đối chứng vẫn chạy. Biến thể escape cần đo shell thực tế.

**CHỜ ĐIỀU PHỐI ĐO · H38.** Dùng clone submodule chưa init như H33, chuyển remote mặc định bằng rewrite chính xác như trên. Trong một bản sao kiểm tra riêng, chạy `git submodule init` rồi đọc `git config --get submodule.con.url` trước khi thử `git -c protocol.file.allow=always submodule update --init`. Tại bản được quét, thử thêm biến thể `rm .gitmodules` giữ bản index và kiểm `git show :.gitmodules`, hoặc sparse-checkout non-cone bỏ riêng tệp này. So kết quả B/T và đối chứng H33. Chắc cao về tập đường T bỏ qua; cần đo thứ tự Git 2.43 dùng URL thô/rewrite và thứ tự nguồn khi thiếu tệp.

**CHỜ ĐIỀU PHỐI ĐO · H39.** Dùng `git clone --no-local` tạo hai clone đồng cấp `nguon` và `nguon.git`; giữ clone thứ nhất còn clone thứ hai đủ D8. Ở kho mượn đã giữ, `git remote set-url origin <đường tuyệt đối tới nguon>`; dùng ref phân biệt để chứng minh `git ls-remote origin` thực sự dùng clone thứ nhất trước và sau. Dự đoán chắc cao: T giữ `nguon.git`, B dọn, và nguồn hiệu dụng còn nguyên ở cả hai. Đổi đối chứng để đường gốc không còn là kho hợp lệ và Git thực sự dùng hậu tố thì T phải giữ.

**Vá theo lớp.** Dùng cách phân giải và thứ tự chọn đích của Git theo từng loại giá trị. Xét đường thực thi từ đúng thư mục làm việc, nguồn URL submodule mà Git đang dùng, cấu hình đã rewrite và đích dự phòng chỉ khi Git có thể dùng nó. Chốt phạm vi bao gồm cấu hình chia sẻ giữa các kho được quét. Dùng thao tác Git cục bộ và đối chứng độc lập để kiểm cả hai hướng.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Phép đọc mới có thể treo lượt, đường thoát rc 3 làm mất cảnh báo

- **Đọc không giới hạn kiểu tệp.** `don_rac.py:694–704` mở mọi thứ không phải thư mục bằng `open(x, "rb")`, rồi đọc đến EOF. Với `.gitmodules` là FIFO không có bên ghi trong một clone mượn đã được giữ dưới gốc quét, Python chờ ngay ở `open`. Chốt đang ở giữa `_kho_can:785–799` với ứng viên khác dưới tên tạm, và `_do_khoe:751–753` chờ các luồng. Không biên nhận, không cảnh báo, các ứng viên sau chưa được xử lý. Dừng cưỡng bức có thể để lại tên tạm và khoá worktree. B không mở `.gitmodules` của clone đã giữ. Cùng lớp là mục giả `.git` hoặc tên tệp quản trị khác gặp FIFO/liên kết dẫn tới FIFO. Vế (a) áp dụng dù FIFO hiếm.
- **Cảnh báo ở cuối vòng bị bỏ qua nếu ứng viên sau trả rc 3.** H36 xác nhận clone hỏng config hoặc định dạng dừng trong `git_ra(... "HEAD")` như B. Ghép một worktree khoá tay ở đầu lượt, đã ghi `khong_do_duoc/D8.muon`, với clone hỏng sau nó. `lenh_may:912–924` thoát khỏi vòng qua `Dung` trước khi in cảnh báo, `main:1227–1234` chỉ in lỗi dừng rồi trả rc 3, cũng không ghi biên nhận. G3 và objective tuyên bố luôn có `CẢNH BÁO:` khi đã phát sinh trạng thái ấy. `m12nc:loi_sau` chỉ kiểm đường rc 4, nơi vòng thoát bằng `break`.
- **Giới hạn giữ mọi ứng viên có ngoại lệ đo được từ mã.** `_kho_can:802` dùng `or`, nên khi đường cần giữ hoặc bảng mount đã khác thì không chạy phép so kho sau trả tên với `chac=True`. Nếu cùng lượt có kho mượn config lỗi cú pháp chỉ được phát hiện bởi nhánh `chac=True`, ứng viên này ghi `giu/D8.muon`, còn ứng viên độc lập tới nhánh đo sau có thể ghi `khong_do_duoc/D8.muon`. Bản thân việc giữ là đúng, nhưng câu “mọi thư mục tới `_chot_muon` ghi `khong_do_duoc/D8.muon`” chưa đúng. Tương tự, G4 mô tả đọc trạng thái sau khi trả tên còn G3 đã tách đối tượng riêng `D8.doc` khỏi lỗi của phép quét chung. Sáu mã trả về Git, mã trả của parser `.gitmodules` và lỗi đọc Python cần được mô tả riêng theo cơ chế thực.

**CHỜ ĐIỀU PHỐI ĐO · H40.** Clone kho mượn độc lập bằng `git clone --no-local`, giữ nó qua `--giu` và tạo FIFO chưa có writer bằng `mkfifo <kho-mượn>/.gitmodules`. Chạy B/T với giới hạn thời gian ngắn trong fixture, quan sát biên nhận và tên của clone riêng đủ D8 lúc chờ, sau đó trả tên fixture nếu bị dừng. Đối chứng dùng tệp thường rỗng. Dự đoán chắc cao B dọn được ứng viên riêng; T chờ và có thể còn tên tạm khi bị kết thúc. Không cần FIFO trong `.git` để chứng minh.

**CHỜ ĐIỀU PHỐI ĐO · H41.** Ghép worktree từ `git worktree add --detach` và `git worktree lock --reason giu-tay` với clone H36-config được xử lý sau, rồi so với ca rc 4 của `m12nc`. Thử riêng config hỏng nằm trong kho được giữ với một ứng viên làm đổi đường tuyệt đối trong danh sách giữ và một clone đối chứng. Dự đoán chắc cao cho việc thiếu cảnh báo ở rc 3 và hai biên nhận khác loại khi điều kiện `or` đi tắt. Cấu hình cố ý hỏng là phép kiểm hợp đồng lỗi.

**Vá theo lớp.** Nhận dạng và mở tệp quản trị theo kiểu có thể đọc an toàn, phân biệt lỗi đo với mục giả, và trả tên trước khi báo lỗi. Dùng một điểm tổng hợp cảnh báo dùng được cả khi hết vòng, gặp rc 4 hoặc gặp lỗi Git toàn cục. Đồng bộ lời khai với từng đường có thể đi tắt và kiểm bằng hai ứng viên có kết quả khác nhau.

### F05 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 có thể xanh với đường hiệu dụng, lỗi đọc và quyền sở hữu khoá sai

`m12nd:1486–1519` có 27 hàng và các đối chứng, nhưng so toàn bộ snapshot, trong đó các mẫu lệnh đều dùng đường tuyệt đối, đối chứng hậu tố chỉ kiểm khi hậu tố cần được phát hiện, kho mượn không dùng `.gitmodules` từ index hay kết hợp rewrite chính xác với URL submodule tương đối. Nó không thực thi một alias hay khởi tạo submodule để đối chiếu với ngữ nghĩa Git. Tám phép giả lập lỗi `open` xác nhận `PermissionError` được truyền ra, không phân biệt việc mở tệp đặc biệt chờ vô hạn. `m12nc` có điểm đỏ cho rc 4, số cảnh báo và khoá tay khác dấu, nhưng không có tổ hợp rc 3, và chấp nhận một khoá tay trùng từng byte làm đối chứng khoá sót. A1 có đối chứng âm thật, A3 có thể đỏ và sẽ chạy đúng thời điểm quy định; cả hai không bù các khoảng trống hồi quy của A2.

**Vá theo lớp.** Đưa các cặp hành vi và đối chứng H37–H43 vào ca đích, gồm mất phụ thuộc, giữ oan, treo, thứ tự thoát và nguồn gốc khoá. Với lỗi có khả năng treo, dùng giới hạn thời gian ở fixture và kiểm cả tên, khoá và biên nhận. Ràng buộc tiêu chí vào hành vi qua lệnh trực tiếp, cùng đột biến làm mất từng tín hiệu cần kiểm.

### F06 · P2 · `khoi-phuc-ten-tam-khi-do-kho-muon` · Khoá do Git tạo vẫn có thể bị nhận là khoá sót của công cụ

`don_rac.py:845–859` quyết định quyền mở khoá từ đúng byte `.don-rac-thu <đường worktree>\n`. Git cho người dùng đặt chính lý do đó. Fixture `khoa_sot` ở `don_rac_test.py:1427` tự tạo khoá bằng `git worktree lock --reason`, không có lượt dọn trước đó. Assertion tại 1453 xác nhận cả worktree lẫn gitdir bị gỡ. B dùng `git worktree remove --force` một lần và bảo toàn khoá tay. Trong bố trí có kho mượn, T vẫn gọi unlock trước khi trả `giu/D8.muon`, làm mất chính trạng thái bảo vệ mà người dùng đặt. Dòng 133 của đặc tả đã khai ngoại lệ trùng lý do; hậu quả vẫn thuộc vế (a), và cùng lớp với finding cũ. Thêm nữa, `os.path.isfile(locked)` theo symlink, nên “locked là tệp thường” ở objective/G4 chưa đủ để mô tả điều kiện thực: symlink trỏ tới tệp có đúng byte cũng qua so khớp và có thể bị tháo khoá. Biến thể symlink cần sửa tay trong gitdir; chính phép khoá tay bằng Git đủ tạo vấn đề.

**CHỜ ĐIỀU PHỐI ĐO · H42.** Lặp H35 với hai worktree từ `git worktree add --detach`, dùng `git worktree lock --reason ".don-rac-thu <đường tuyệt đối chuẩn hoá>"` và đo nguyên byte tệp khoá. Một worktree độc lập đủ D8, worktree kia là nguồn remote cục bộ của clone mượn được giữ. Dự đoán chắc cao: B giữ cả hai khoá, T gỡ worktree độc lập (đã có ca tự chạy chứng minh trên T) và giữ cây thứ hai nhưng xoá khoá. **H43** kiểm riêng symlink: từ fixture khoá tay thay `locked` bằng symlink tới tệp chứa đúng byte, so trước/sau và xác nhận hành vi Git trên nền. Chắc về Python nhận symlink; tác động sau đó cần đo Git thật.

**Vá theo lớp.** Ghi dấu sở hữu có thể kiểm chứng cho lượt của công cụ, gắn với đúng gitdir và worktree; chỉ dùng lại khoá khi có dấu ấy và đối chiếu tệp khoá theo kiểu mục tại chỗ. Mở khoá sau khi trả tên thành công và giữ nguyên khoá mặc định khi thiếu bằng chứng sở hữu. Kiểm cả hai cửa sổ dừng, khoá tay trùng byte, khoá khác đường và nhánh giữ vì có kho mượn.

## BẢNG LỚP

Các dòng mở đều có nguồn đối chiếu là `dac_ta-2.json`, SHA đặc tả r2 `93bf7495de2d36e491dd19a6c327aebfd436eb0e3258fdc3ed9c7833f0b105fc`, và bốn mục trong `so-xet-lai-2.yaml`. Lượt 3 có bốn lớp mở, 0 P0, 0 P1, 3 P2, 1 P3.

| `class_slug` | Lượt 3 | Số xuất hiện trước → sau | Phép kiểm đóng |
|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | F01 · P2 · mở | 4 → **5** | H37–H39, chạy Git từ ngữ cảnh thật, đo cả nguồn cần giữ lẫn đích dự phòng độc lập. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · P2 · mở | 4 → **5** | H40–H41, chặn thao tác đọc bất định, xác nhận tên đã trả, tình trạng từng ứng viên, cảnh báo và rc. |
| `nghiem-thu-khong-phu-tung-chot` | F05 · P3 · mở | 4 → **5** | H37–H43 qua điểm vào chính và đối chứng làm từng tiêu chí đỏ đúng lý do. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | F06 · P2 · mở | 4 → **5** | H42–H43, đối chiếu sở hữu khoá trước/sau cả khi gỡ được và khi cần giữ. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 lượt 1, đã đóng từ lượt 2 | 3 → 3 | H30 và `m14f` xác nhận autostash được giữ. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | F04 lượt 1, đã đóng từ lượt 2 | 3 → 3 | Issue và r3:70 ghi đúng nguồn của (a), (b), (c); phân biệt tên đối số và đích Git tìm. |
| `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone` | Các mốc kế thừa | 2 → 2 mỗi lớp | So lịch sử `wp2127-r1.md` và các biên nhận của hai packet. |

Tập lớp mở ở lượt 2 có bốn lớp và chưa lớp nào được xác minh đã đóng ở lượt này. Tỷ lệ hội tụ là 0/4, sau 2/6 ở chuyển tiếp lượt 1→2. Cả lần xuất hiện thứ năm và hai chuyển tiếp dưới 50% đều kích hoạt dừng cứng/tách theo ADR-0069 Q3/Q4 độc lập với trần kích thước. Bảng JSON theo Q5 chỉ có bốn lớp thuộc tập mở của lượt trước hoặc có finding hiện tại.

## ĐỐI CHIẾU G1–G6 VÀ GIỚI HẠN

| Mục | Đối chiếu |
|---|---|
| G1 | `945–960` mở handle với DELETE `0x10000`, share 7, OPEN_EXISTING 3, OPEN_REPARSE_POINT `0x200000`, gọi lớp 21 với DWORD `0x13` cỡ 4 và đóng handle trong `finally`. Từ chối thư mục/junction dựa vào mở handle không có BACKUP_SEMANTICS. `979–996,1060–1067` áp dụng đường mở handle cho clone sau D8/sao lưu, với giới hạn vị trí và tên lỗi. Hai ca mock Linux tự chạy đạt; API thật chưa đo Windows. |
| G2 | `655–658,963–996` lstat một lần, nhận symlink/junction và để lỗi lstat lan ra. Phép đếm bỏ thư mục con nếu là liên kết hoặc lstat lỗi, chỉ tính ở lần lỗi quyền đủ điều kiện đầu tiên. Kiểm nền, kiểu tên, tiền tố, tên đã thử và giới hạn giữ nguyên lỗi gốc; lỗi phụ là cause của lỗi gốc. |
| G3 | `875–900` dùng realpath để dựng gốc, bắt lỗi liệt kê gốc và lỗi nhận từng ứng viên, kiểm đường sao lưu trước vòng. `760–766,912–926` khử trùng cặp, chặn tên tạm ở checkout/gitfile/tổ tiên, dừng sớm khi có `loi/D8.muon`, gom cảnh báo trước khi trả rc 4. `927–928,1237` tiếp tục các pha cũ khi không dừng sớm, rc 0 nếu không có `loi`. Cam kết cảnh báo khi có mục không đo được còn lệch ở đường rc 3 của F03. |
| G4 · kiểm tên và cấu hình | `805–824,827–832,1195–1196` giữ byte Git bằng fsdecode, xử lý LF/CR theo nền, giữ tên đối số remote sau chuẩn hoá Path và lấy tổ tiên gần nhất qua tối đa 40 bước symlink; Linux so dòng byte của mountinfo. `677–708,903–911` thu ba dạng marker độc lập, tỉa liên kết, nhớ kết quả/lỗi; đọc trực tiếp các tệp đã liệt kê. `715–753` so 6 đầu ra, lọc số rác, thử giá trị cấu hình/`.gitmodules`/remote hiệu dụng và liên kết của gitdir/common dir; sử dụng tám luồng. Giải mã phần trăm và bỏ slash trước tên ổ chỉ áp cho tiền tố `file://` được nhận. Các chỗ đọc thiếu hoặc tính thừa đích ở F01 và cách đọc lỗi ở F03. |
| G4 · đổi tên và khoá | `769–802,835–867` loại kho nằm trong đích bị đổi tên khỏi so sánh, kiểm kho lồng và tên tạm, khoá worktree trước đổi tên, trả tên theo thứ tự ngược và thử lại PermissionError tối đa 20 lần, giữ khoá khi chưa trả đủ hoặc báo lỗi nếu unlock hỏng. `giu` khi phát hiện khác, `khong_do_duoc` khi phép đo lỗi, `loi` nếu chưa khôi phục. Điều kiện `locked` và bằng chứng sở hữu lệch ở F06; phép đo sau có thể đi tắt như F03. |
| G5 | `535–540,607–619,999–1057,1232–1236` giữ byte tên, lexists trước tính cỡ, xét status khác index, toplevel, ba dấu autostash, cờ S/chữ thường khi tệp có thật; sót phép đo giữ riêng ứng viên ở cả hai chế độ. Tệp danh sách và tệp biên nhận dùng đúng hai chế độ lỗi đã khai. Phép lấy status ở 1045 ở ngoài try chỉ dành cho `_che_giau`; không đánh đồng lỗi này với lỗi hỏi gitdir riêng được bắt. |
| G6 | Kiểm tĩnh số kiểu: `m12n` 21 chung + 15 POSIX + 3 Linux, `m12nb` 14 + 3 POSIX, `m12nc` 30 + 1 Linux, `m12nd` 27 dạng/8 lỗi đọc/4 mục giả và kiểm config hỏng, `m14f` 10 + 2 POSIX. Số ID A2 đúng. Khả năng chạy thực của `m12nd` trên Windows chưa đo. Các điểm mù A2 ở F05. |
| Giới hạn về bản sao lưu | `522–527,547–585,607–637,1058–1071` cho thấy sao lưu là nội dung thường/đích symlink ở checkout, cộng diff và tệp chưa theo dõi, đối chiếu khi có gói. Cây sạch theo Git có thể không tạo gói. Thư mục rỗng, quyền, mốc giờ, tệp đặc biệt, dữ liệu quản trị ngoài các dấu đã chặn và khác biệt Git không báo thuộc giới hạn khai. Ví dụ dữ liệu commit chỉ còn trong reflog sau reset không được `neo_may_chu` đếm như ref đang sống và không ở gói; đây là hệ quả của giới hạn dữ liệu quản trị đã công bố. Sparse/byte/autostash đối chiếu `san.log:64–89`, `san5.log:35–38`, `m14f`. |
| Giới hạn về phạm vi quét và lỗi | Đúng về vị trí duyệt `.gitmodules` (chỉ hỏi tệp ở `cay`, không đọc blob nhánh khác hoặc bare), URL .gitmodules thô đã rewrite, các kho ngoài gốc, mountinfo cùng tiến trình, đường đối số giữ nguyên tên, không kiểm D8.muon khi chạy khô/dọn gói cũ. H34 và H36 phân biệt lỗi gốc, lỗi kho mượn và ứng viên git hỏng trả rc 3; ngoại lệ còn lệch ở F03. Bộ bọc/đường dài/song song thuộc #1997, hạ tầng Windows thuộc #2101. |

## NGOÀI RANH GIỚI

| Tình huống | Kết quả hoặc cách hiểu |
|---|---|
| N1 · Gitfile, symlink và hậu tố `.git` của chính đối số `--remote` | `san4.log:2–5,21–24` cho thấy B/T đều làm hỏng ba bố trí đo, đối chứng độc lập vẫn dùng được. H26-hauto dùng một symlink đích mang hậu tố, nên log đó không phải phép đo mọi bố trí hậu tố. |
| N2 · Dòng giữ có dấu cách cuối hoặc U+2028 | `san4.log:6–8,25–27`: cả B/T đều bỏ sót tên hiếm, T giữ đối chứng tên thường. `doc_giu:512–519` đúng là dùng splitlines/strip. |
| N3 · Worktree có xuống dòng hoặc byte ngoài UTF-8 trong tên | `san4.log:12–13,31–32`: cả B/T rc 3 trước gỡ; khác với tên gitdir quản trị có byte ngoài UTF-8 đã được giữ ở H28. |
| N4 · Nhánh/tag có U+2028 | `san4.log:9–11,28–30`: cả B/T rc 1, không biên nhận. Chỉ nhánh cục bộ của kho chính có thể gây lỗi sau khi đã gỡ. |
| Bộ bọc ngoài kho | Chiếu theo phạm vi đường gọi thẳng của r3. Bố trí bộ bọc và bước gỡ phần sót đã ghi nhận ở verdict lượt 2, thuộc #1997; không suy ra là đường trực tiếp đã làm hỏng kho. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và kết quả |
|---|---|
| Đối tượng dùng chung, alternates bắc cầu, pack và hardlink | `677–688,735–747`, `san.log:93–106`, `san5.log:26–34`, `m12n` tự chạy. Hardlink độc lập còn đọc được object sau unlink; cấu hình remote của clone vẫn có thể cần tên nguồn. |
| Gitfile, worktree, common dir, bare và kho lồng | `691–708,837–844`, `san.log:95–108`, H28 `san4.log:33–38`, `m12n/m12nb` tự chạy. Kiểm riêng worktree admin và gitdir tên byte. |
| Hook, lệnh cấu hình và include | `san6.log:5–6,30–31,46` cho hook nhận, include và alias tuyệt đối; `715–726` để lọt đường lệnh tương đối. H37 **CHỜ ĐIỀU PHỐI ĐO**. |
| Remote cục bộ, fetch/push, rewrite và hậu tố | `san6.log:27–34,45–50`, `m12nd` tự chạy. Gốc phát sinh và đường dự phòng không đồng nghĩa với đích Git chọn. H39 **CHỜ ĐIỀU PHỐI ĐO**. |
| Submodule chưa init và nguồn URL hiệu dụng | `san6.log:2–3,27–28` cho URL tuyệt đối/tương đối cơ bản; `721–726` thiếu nguồn URL thô có điều kiện và thiếu index khi checkout vắng mặt. H38 **CHỜ ĐIỀU PHỐI ĐO**. |
| Liên kết bên ngoài và phạm vi đường cần giữ, mount | `742–747,779–824`; `san.log:43–63,74–81` và H26; `m12n` tự chạy. h09-lan-sau, i11-cha và j16 đã có Git rc 128 trước lượt nên không được dùng làm chứng cứ hỏng do T. |
| Index/autostash, tệp ignored và khả năng phục hồi | `san5.log:35–38`, `san.log:64–89`; `m14`, `m14b/c/f` tự chạy. Kiểm thêm ranh giới gói và siêu dữ liệu ở bảng G5/Giới hạn. |
| Lỗi đọc thật, phạm vi giữ và ghi biên nhận | `san6.log:35–38,44,49`, `san.log:119–121`, `m12nc/m12nd` tự chạy. FIFO và đường thoát kết hợp H40–H41 **CHỜ ĐIỀU PHỐI ĐO**. |
| Trả tên và quyền sở hữu khoá | `san.log:109–118`, `san5.log:39–40`, `san6.log:39–43`, `m12nc` tự chạy. H42–H43 **CHỜ ĐIỀU PHỐI ĐO** cho khoá tay đúng byte và kiểu mục khoá. |
| Xoá Windows và cô lập lỗi quét ứng viên | `m12b/m12m/m14d/m14e` tự chạy Linux, kiểm nhánh giả lập gồm junction, giới hạn retry và handle; G1–G2 và chốt Windows có ghi phạm vi đo. |

## BẢNG ĐO

| Phép kiểm | Kết quả |
|---|---|
| Định danh | HEAD `831294490d377d043223c32cb3ee4b10f285ca7a`; sha256 tệp và blob cùng `e086be758090443799b4d5914c990bf0ad062af8a8fa141ffea40615d09343c3`. A1 kiểm băm patch `7e9a31ed742fc0f59a56f03cc8c461145cc6424df6b4fb6cedd71315e18ea533`. |
| A1 · tự chạy | `bash a1.sh` với đường dẫn tuyệt đối, trên T và với B làm đối chứng âm. `A1 DAT 74fc03e11217c7307f6da28863996c796a94e521`; B in `A1 DO`, cây B `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Script trả rc 0 cho cả hai marker, đúng tiêu chí xét chữ in. |
| A2 · bốn ca tự chạy song song | `m12n_giu_kho_dang_cho_muon`, `m12nd_khoe_theo_dang_duong`, `m12nc_loi_va_khoi_phuc`, `m14f_giu_noi_dung_chi_index_co` đều rc 0. |
| A2 · mười ca ghi tên còn lại | Tự chạy trên T: `m12b`, `m12m`, `m12nb`, `m13f`, `m14`, `m14b`, `m14c`, `m14d`, `m14e`, `ci1_mau_dang_ky_duong_va_am` đều rc 0; ca cuối dùng Python tuyệt đối và PATH không có Git. Log giao ghi 36 ca đạt ở mức tổng số. |
| A2 · đột biến | `do-san/dot-bien.log` có đúng 165 ID phân biệt được ghi GIET, khớp từng ID trong đặc tả; kiểm tĩnh đủ 165 neo xuất hiện một lần, 162 ID mới và đổi tuple `goi_bo_ignored`, `lon_bo_ignored`, `theo_symlink`. Nhóm 122+18+2+15+8. Thời gian 2488 s, 6 luồng và đo lại riêng `muon_bo_goc_xa` là số khai trong đặc tả; không tự chạy lại toàn bộ đột biến. |
| Lint và kích thước | `git diff --check B T` rc 0; Ruff cục bộ 0.16.9 sạch với `--no-cache --select F`, log `a1.log` ghi bản CI ghim 0.17.8 sạch. `git diff --numstat`: `ops/don_rac.py +346/-23`, `ops/don_rac_test.py +377/-4`, tổng `+723/-27`. |
| H26–H36 và hiệu năng | Đối chiếu log B/T theo từng hàng, đặc biệt `san6.log` chạy không đặc quyền. `tg.log` ghi 101 kho, liệt kê 0,02 s, r3 khoảng 1,46–1,56 s/ứng viên, r1 0,64–0,73 s. Phép thử gọi `kho_git` trên B thất bại vì B không có hàm/chốt này, không có số B tương đương. |
| A3 | `not_run` theo ADR-0072. Đếm tĩnh 103 ca, 408 đột biến chính, 7 tự kiểm. Cả trọn bộ và `scripts/tl.py --selftest` thuộc một lượt sau approve trên đúng H. Linux, Python 3.13.18, Git 2.43.0. |

## CHỐT WINDOWS

1. M3 bước 1 không áp dụng. Nội dung B..T sửa hai tệp mã và không thuộc làn lưu trữ M8.
2. Bước 2 chốt **required** vì đặc tả khai `windows: required` và diff chạm các dòng có `os.name`, `sys.platform`, `os.sep`, `encoding=`. Dừng phân loại ở bước 2.
3. M3(a) **not_run**. Không có cặp B/T cùng máy, cùng lệnh và kết quả theo từng ID Windows. Chưa tới M3(b) đối chiếu tập ca đỏ hay M3(c) giao chủ kho quyết ca đỏ trong write set.
4. Dữ kiện giao và đặc tả ghi chủ kho đã miễn đo Windows, CI Windows, full_mutant_audit và CI hậu merge cho kế hoạch. Phép đo giữ trạng thái `not_run`. Khi có đúng H được approve, ghi thẩm quyền `owner_waived` trong M8 và neo lời miễn tương ứng đúng H, gồm K6/K7 theo ADR-0060. Lượt này chưa có H được approve.

## GHI NHẬN

- `nang_tran` đủ bốn trường. Trần cũ 6 tệp/+450, trần chủ kho cấp trong ISSUE-2134 là 2 tệp/+750. Bản đóng băng đúng write set và cách trần mới 27 dòng thêm. `git apply --numstat` trên wp2100 r5 cho +69 và +239, tổng 308 như căn cứ. Hai OID neo ADR-0053 và ADR-0055 đều là commit có sẵn. Trần kích thước tách với luật số lượt theo ADR-0069.
- ISSUE-2134 xác nhận chủ kho duyệt hai vế (a)/(b) và trần, điều phối thêm (c). Đặc tả giao chủ kho duyệt băm, cấp lease, duyệt merge và neo miễn. Không có readback ngoại tuyến riêng cho comment miễn hoặc lease của H. Diff không sửa đường quyền E5. Hậu quả gỡ khoá do người dùng đặt và làm hỏng phụ thuộc cần được xét theo cam kết D8 và thẩm quyền E4 trên đường sửa tiếp; D9 chỉ nêu ngoại lệ E4 cho ref D5/tag D4.
- Đọc khác biệt hai patch r2→r3, đối chiếu verdict trước, sổ xét lại và 13 mốc kế thừa. Giữ kết luận kỹ thuật độc lập với việc đã chạm dừng cứng. Các bố trí H37–H43 là dự đoán từ mã, ghi ca cần điều phối đo. 
- Chỉ đọc ba cây kho, không push và không dùng mạng. Kết quả được ghi ở sandbox và đường dẫn KET_QUA của lời gọi.
