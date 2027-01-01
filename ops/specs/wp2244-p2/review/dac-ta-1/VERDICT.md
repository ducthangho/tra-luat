verdict: changes_requested
reviewed_sha: a6c418f7e01b64ca5b9b1e7cb8bf9fe010603fb7
spec_sha256: 2ac5d197db3d64e17cbd41186f1e3936501ad88ef1dbfaff5de912e917c31ead

luc: 2027-01-01T07:49:19Z

## Neo đối tượng

- HEAD đặc tả, SHA-256 của tệp làm việc và byte trong commit đã khớp. HEAD của B và T khớp chỉ thị. A1 dựng đúng cây T `4840687bd13f17064e2b094f6c33d1806fffd028`; đối chứng thay T bằng B in `A1 DO` cho cây `a3c6d7deeae8c5778292a69f61d6e4994a19a87f`. Hai lệnh rc 0, đọc dấu hiệu theo A1.
- SHA-256 của M và bản vá khớp dòng 34, 40. Numstat ba tệp là +98/−0, +33/−11, +101/−14.
- Tám ca A2 chạy riêng trên Linux đã trả rc 0, gồm r2244g có PowerShell 7.4.6. Đối chứng r2244f với B trả rc 3, dấu vết rỗng. Ruff, diff --check và năm đột biến lịch không có pwsh đã đạt.


## FINDING

**0 P0, 2 P1, 4 P2, 1 P3.** Các phản chứng từ đọc mã được phân biệt với phép chạy trong BẢNG SĂN.

### F01 · P1 · `pham-vi-chot-giu-thu-muc` · Ranh giới (2), (3)

**Dấu vết hiện là ý định đổi tên và không gắn đối tượng được kiểm với đối tượng bị gỡ.** Dòng 208 nói bộ bọc chỉ gỡ thư mục mà chính nó đã đổi tên sau bước sao lưu. `ops/don_rac_may_boc.py:38–62,222–236` tạo dấu trước `rename`, duyệt theo mã ổ, mã tệp và chuỗi đường dẫn, rồi gọi lại hàm xoá theo tên. Lần `lstat` trong `xoa_cay` chỉ dùng để tính tên dấu sẽ bỏ, không so lại dấu với đối tượng mới. Bố trí một phần sót thật có dấu hợp lệ và một thư mục chưa sao lưu. Sau khi dòng 226 đọc dấu nhưng trước dòng 230, một lượt khác hoặc người dùng dời phần sót thật đi rồi chuyển thư mục kia vào đúng tên. T gọi `rmtree` trên thư mục thay thế dù mã tệp khác. Làm tương tự giữa `lstat` lấy mã nguồn và `rename` ở lần gỡ đầu có thể làm T đổi tên và xoá cây khác với cây đã sao lưu. Ranh giới (2) áp ngay cả khi B cũng từng xoá nhầm.

Dừng sau ghi dấu nhưng trước `rename` để lại ý định. Nếu chủ kho về sau tự đổi chính thư mục đó sang tên đích, dấu cũ đủ cho T gỡ dù lượt ghi dấu chưa đổi tên xong. Dừng sau `rmtree` nhưng trước `unlink` để lại dấu mồ côi. Nếu hệ tệp tái sử dụng cặp mã và thư mục mới có đúng tên đích, T nhận nhầm. Hai mẫu NTFS và ca dựng đồng thời hai thư mục không chứng minh mã không bao giờ được tái sử dụng. Bố trí và các trạng thái còn lại ở BẢNG SĂN.

**Câu đúng cho dòng 208 ở r1** là T kiểm dấu ý định theo mã và tên hiện hành rồi gỡ theo đường dẫn. **Vá theo lớp** bằng vùng cách ly do công cụ sở hữu và nhận dạng gắn với thư mục đã kiểm, từ sau D8 tới lúc xoá. Phân biệt ý định với lần chuyển thành công. Chỉ tự gỡ trạng thái đã xác nhận và chặn thay thế tên hoặc đối tượng trong suốt bước nhận diện–gỡ, kể cả khi phục hồi sau dừng. Trạng thái mơ hồ giữ lại và ghi lý do. Đo hoán đổi đối tượng, dừng ở từng mốc và dấu mồ côi với thư mục thay thế.

### F02 · P1 · `xoa-tac-dong-dich-lien-ket` · Ranh giới (1), (3)

**T có thể ghi đè nội dung không thuộc nó trước cả khi đổi tên.** Dòng 208 nói T ghi tệp dấu dưới `<sao-luu>/phan-sot/`. `ops/don_rac_may_boc.py:38–41,50–57,61–62,226` dùng `mkdir(exist_ok=True)`, `write_text` mở ghi đè, `is_file/read_text` theo liên kết, và `unlink` theo tên qua thư mục cha. Bố trí `phan-sot` là symlink hoặc junction đến một thư mục người dùng từng chuyển sang ổ khác, trong đó tệp cùng tên mã mang dữ liệu cần giữ. Hoặc đặt symlink/hardlink từ đúng tên dấu đến tệp người dùng. Lượt dọn clone hợp lệ, thư mục thường hoặc gói cũ có thể cắt mất byte của tệp đó ngay ở dòng 52, kể cả khi `rename` sau đó thất bại. Qua liên kết ở thư mục cha, `unlink` còn xoá mục ngoài sổ dự kiến. Một tệp thường cùng tên có từ trước cũng bị ghi đè. B không mở hay bỏ các tệp dấu này. Biến thể đọc là T tin nội dung mà đường dẫn liên kết trỏ tới để cấp quyền gỡ.

**Câu đúng cho dòng 208 ở r1** là T dùng đường dẫn dưới tên `phan-sot` và có thể đi qua liên kết hoặc dùng lại mục hiện hữu. **Vá theo lớp** bằng sổ có vùng sở hữu được xác minh, thao tác từ thư mục đã neo, kiểm symlink/junction ở các thành phần, tạo mục mới độc quyền và từ chối mục trùng hoặc liên kết. Xác minh nơi đọc/bỏ dấu cũng thuộc sổ ấy. Đo cùng cơ chế với liên kết ở cha, liên kết ở tệp, hardlink và mục thường trùng tên.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Ranh giới (3)

**Đặc tả gộp lỗi đọc dấu, lỗi gỡ và trạng thái sau khi đã gỡ vào các câu tuyệt đối.** Dòng 208 bảo “Không đạt thì giữ, mã `may.phan_sot`” và “lượt có thư mục không đọc được thì vẫn giữ mọi phần sót, mã `D8.doc_loi`”. Dòng 66 nói lỗi thoát thì từ đó không xoá, còn dòng 85 nói công cụ chỉ gọi sau khi sao lưu xong.

| Bố trí và tuyến | Hậu quả và câu đúng cho r1 |
|---|---|
| Thiếu dấu hoặc đọc được nhưng nội dung lệch, `don_rac_may_boc.py:226–227` | Giữ với `may.phan_sot`. Trên POSIX, tên có CR có thể bị `read_text` đổi xuống dòng, làm giữ nhầm dấu chính mình vừa ghi. |
| `lstat` hỏng, stat/read dấu bị từ chối, hoặc dấu UTF-8 lỗi, wrapper 204–210,222–227 và `don_rac.py:763–789,1103–1117` | Lỗi phát sinh ngoài try gỡ. Git chưa mang dấu chờ trong lượt lịch không có packet ghi `D8.doc_loi`, rồi dừng rc 3 sau vòng. Mục đủ hạn, thư mục thường hoặc lượt có packet có thể dừng ngay, rc 3 khi ngoại lệ đọc, và có thể chưa sinh biên nhận nếu chưa có mục. `lstat` chạy trước chốt `a.hong`. Ví dụ sau clone hỏng, một `.dang-xoa-*` có .git và không có hậu tố chờ bị dời giữa liệt kê và xử lý: T ném lỗi thêm, còn B vào nhánh ghi GIỮ trước bất kỳ tra mã tệp nào. Phần sót đã gỡ trước lỗi không được hoàn tác. |
| Tạo thư mục dấu hoặc ghi dấu lỗi trước rename, wrapper 46–58, `don_rac.py:848–870,934–942,979–985,1032–1036` | OSError giữ nguồn, có thể để dấu rỗng/cụt. Clone, thư mục thường và gói cũ ghi lỗi theo mục, lượt tiếp tục và kết thúc rc 4 nếu lỗi ấy còn trong biên nhận. Lỗi đổi tên tìm cách bỏ dấu, lỗi bỏ dấu có thể che lỗi đổi tên. Ngoại lệ ngoài OSError ở clone được `go_clone` quy về OSError. Với luồng thường/gói cũ, ngoại lệ không được bắt tại chỗ có thể tới main. |
| Gỡ lỗi hoặc gỡ xong nhưng bỏ dấu bị từ chối, wrapper 59–62,228–233 | Gỡ lỗi có thể đã làm mất một phần cây. Gỡ xong rồi lỗi bỏ dấu cũng ghi `loi` dù cây đã mất hết. Cả hai có thể còn dấu, rc 4 khi lượt hoàn tất. Chỉ lỗi gỡ dạng OSError vào handler tại chỗ của phần sót. |
| Gói sao lưu quá hạn, `don_rac.py:1017–1036`, wrapper 44–62,72–73,212–215 | Đây là gỡ một gói thuộc chính sách 90 ngày, không làm bản sao của gói trước khi gỡ. Nếu đã đi qua handler ứng viên, dùng cùng wrapper và để dấu khi gỡ dở. Nếu không đi qua handler nào, `so` rỗng trong tiến trình mới, vẫn đổi tên và gỡ nhưng không ghi dấu. Cả hai trường hợp nằm ngoài lượt quét phần sót trong gốc clone ở cấu hình lịch thường. |

Clone đủ hạn gọi `sao_luu_git` nếu bẩn, clone sạch đã qua chốt không cần bản sao, thư mục thường đọc lại bản sao trước `rmtree`. Worktree được Git gỡ riêng. Mô tả đúng phải nói rõ các đường này và ngoại lệ gói 90 ngày, cụ thể phạm vi chốt lỗi có hiệu lực từ lúc nào và biên nhận nào còn lại. **Vá theo lớp** bằng kết quả riêng cho “không xác minh được dấu”, “đã xác minh nhưng gỡ lỗi” và “đã gỡ, chưa thu dọn được dấu”. Kiểm chốt dừng trước I/O mới khi đã biết lượt hỏng. Ghi rõ cách khởi tạo sổ dấu cho mỗi tuyến gỡ và tương ứng mã/biên nhận.

### F04 · P2 · `lich-thu-lai-khong-bao-trum-loi-tai` · Ranh giới (3)

**“Tải hỏng thì thử lại” ở dòng 209 rộng hơn luồng triển khai.** `ops/don_rac_chay_may.ps1:56–69` chỉ thử lại lệnh Git trả mã khác 0 mà PowerShell không ném ngoại lệ. Ví dụ fetch được nhưng reset bị khoá tệp ở checkout: lần đó mã 1, không thử phục hồi checkout. Với PowerShell 7 khi phiên bật `PSNativeCommandUseErrorActionPreference`, `ErrorActionPreference=Stop` có thể đưa lần clone/fetch thất bại thẳng vào catch. Một lệnh Git lỗi trên PowerShell 7.4.6 đã cho `NativeCommandExitException` khi bật biến này. Môi trường ca g dùng `-NoProfile`. Nếu lần clone dở để lại một thư mục đích không rỗng, thiếu `.git`, lần sau lặp clone vào cùng đích. Nếu còn `.git`, vòng chỉ dựa vào sự hiện diện của đường dẫn đó để đổi sang fetch/reset, không xác thực checkout dở. Không thể suy từ ca nguồn bị giấu rằng hai tình huống tải dở tự phục hồi. Giá trị `nghi_giay` mặc định là 60, được ép sang số nguyên, cấu hình sai hoặc số âm có thể dừng lượt thay vì thực hiện đủ ba lần.

**Câu đúng cho dòng 209 ở r1** là tối đa ba lần clone/fetch khi nhận được mã thất bại của Git, rồi reset một lần nếu tải theo đường fetch. **Vá theo lớp** bằng hợp đồng rõ cho tải trọn bản dùng được, đặt cách xử lỗi lệnh native trong phạm vi script và xử lý đích dở do lần hiện tại tạo một cách an toàn, hoặc khai chính xác giới hạn cùng hậu quả. Đo ít nhất lỗi clone ban đầu hồi phục, lỗi fetch và reset, clone dở và thứ tự nhả khoá/biên nhận.

### F05 · P2 · `lich-so-ban-chep-khong-chinh-xac` · Ranh giới (3)

**Có bản khác nội dung nhưng không cảnh báo, và có lỗi đọc mới làm lịch không tiếp tục.** Dòng 209 chỉ loại BOM và CR khỏi phép so. `ops/don_rac_chay_may.ps1:69–71,88–92` giải mã bằng `ReadAllText` rồi dùng `-cne`. Trên PowerShell 7.4.6 Linux với ICU, hai dạng Unicode dựng sẵn và tổ hợp của chữ é so `-ceq` thành đúng. Với globalization invariant, cùng phép so trả sai. Bố trí hai bản chỉ khác hai dạng đó trong một chú thích thì việc đối chiếu theo văn hoá có thể mất cảnh báo và để rc 0 thay vì 5. Văn bản Unicode và cấu hình .NET của hai máy chưa được đo. Giải mã tự nhận BOM nhiều encoding và không phải so byte. Ngoài ra đặt bản checkout từ master cũ chưa có tệp lịch, hoặc làm tệp đó không đọc được: lỗi ở phép so vào catch, rc 1, không gọi Python, trong khi M không cần đọc tệp này. Header dòng 155 chỉ mô tả tiếp tục khi so được.

**Câu đúng cho r1** là so hai chuỗi đã giải mã bằng phép so có phân biệt hoa thường của PowerShell, và dừng nếu không đọc được một bản. **Vá theo lớp** bằng quy ước encoding và chuẩn hoá được nêu rõ, so ordinal sau chuẩn hoá BOM/CR, khai và kiểm riêng trạng thái tệp lịch vắng/không đọc được. Giữ ưu tiên mã Python và biên nhận khi phép so đã hoàn thành.

### F06 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ranh giới (4), (3)

**Các ca có thể xanh dù một hiệu ứng được hứa ở bảng dòng 214–218 không xảy ra.**

| Ca | Kiểm thật và khoảng trống |
|---|---|
| `r2244e`, `ops/don_rac_test.py:3020–3060` | Các byte mẫu LF và byte phục hồi được kiểm, gói lệch được xác nhận đúng lý do, mock lỗi đổi tên kiểm byte nguồn và không còn tệp dấu. Ca không còn phép đo gỡ phần sót qua lịch. Phép đo rename lỗi sẽ xanh nếu không hề ghi dấu, nhưng r2244f kiểm việc đã ghi. |
| `r2244f`, 3064–3094 | Stub lần đầu xoá `a` rồi ném lỗi. Lần thứ hai `a` đã mất nên stub chỉ ném, không tạo lần xoá dở thứ hai. Ca đo dấu còn qua cả hai lỗi, và giữ đủ byte ở hai cây không dấu/trùng tên. Cây đổi tên chỉ được kiểm còn thư mục `.git`, nên có thể mất dữ liệu mà vẫn xanh. Lượt khô chỉ kiểm trạng thái, sự tồn tại thư mục và số tệp dấu. Lượt thật kiểm cây và dấu đều mất. |
| `r2244g`, 3098–3137 | Chạy clone thật, hai lỗi fetch rồi thành công, ba lỗi fetch/rc 1, khoá trong lượt thành công và trả rỗng, cảnh báo/rc 5, BOM/LF đối chiếu CRLF. Nhánh ba lỗi kiểm `not bn` trên nội dung đã tách dòng, không quan sát Python có chạy không, và tệp biên nhận rỗng cũng lọt. Có thể gọi Python mà không ghi biên nhận rồi vẫn đạt. Sáu mẫu tĩnh có thể xuất hiện trong chú thích hay mã chết. Nhánh thiếu pwsh ngoài CI chỉ đo tĩnh theo đúng dòng 218. Ở CI có giá trị, thiếu pwsh làm ca đỏ. |

**Câu đúng cho r1** là lượt hai của f mô phỏng thử lại rồi lỗi trước lần xoá tiếp theo, cây đổi tên chỉ được kiểm còn `.git`, lượt khô kiểm ba chỉ dấu nêu trên, và g xác nhận không có nội dung biên nhận ở lỗi tải. **Vá theo lớp** bằng kiểm hiệu ứng từng nhánh qua tuyến chạy thật: đặt hai tệp chứng kiến cho hai lần gỡ dở, so nguyên cây và nguyên dấu ở các nhánh GIỮ/chạy khô, và dùng tín hiệu gọi Python độc lập với biên nhận. Giữ nhánh sáu kiểm tĩnh ở mức bằng chứng tĩnh.

### F07 · P3 · `so-dem-thay-doi-bang-ca` · Ranh giới (3)

Dòng 210 nói “mười hai đột biến mới thay cho một đột biến cũ”. So bảng `DOT_BIEN` theo ID và thứ tự cho thấy **11 ID mới, 1 mục đổi định nghĩa và không mất ID nào**. `r2244_sot_khong_go` giữ tên và chuyển ca đích từ e sang f. Câu đúng là “thêm 11 đột biến, sửa định nghĩa của một đột biến hiện có”. Hai ca mới và cách ghi fixture byte của r2244e đúng như khai.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Kế thừa → hiện tại | Phạm vi quét |
|---|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | F01 | Mở P1 | 2 → 3 | Tạo/đọc/bỏ dấu, thời điểm dừng, đối tượng bị thay và đường gỡ khi chạy lại. |
| `xoa-tac-dong-dich-lien-ket` | F02 | Mở P1 | 2 → 3 | Symlink, junction, hardlink, tệp dấu trùng và tác động ngoài sổ. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 | Mở P2 | 2 → 3 | Tất cả đường rmtree, lỗi I/O trước/sau đổi tên và biên nhận. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | F04 | Mở P2 | 0 → 1 | Clone, fetch, reset, lỗi native, cấu hình nghỉ và checkout dở. |
| `lich-so-ban-chep-khong-chinh-xac` | F05 | Mở P2 | 0 → 1 | Nội dung, encoding, phép so, lỗi đọc và ưu tiên mã thoát. |
| `nghiem-thu-khong-phu-tung-chot` | F06 | Mở P2 | 2 → 3 | Ca e/f/g thực thi, kiểm byte/cây/biên nhận và nhánh tĩnh. |
| `so-dem-thay-doi-bang-ca` | F07 | Mở P3 | 0 → 1 | ID, định nghĩa, số lượng và thứ tự các bảng. |
| `kho-muon-doi-tuong-khong-duoc-giu` | — | Đã quét | 2 → 2 | Chốt alternates, Gitfile và nguồn chung đi trước phần sót, r2244a đạt. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Đã quét | 2 → 2 | Đọc lại tar và patch, clone sạch, thư mục thường, gói quá 90 ngày. |
| `chay-kho-khong-co-bien-ghi-ro` | — | Đã quét | 2 → 2 | Dấu hợp lệ ghi `se_lam`, thiếu dấu ghi GIỮ, ca khô lịch thiếu `--ap-dung`. Lỗi biên nhận ở F03. |
| `neo-commit-bi-xoa-cung-clone` | — | Đã quét | 2 → 2 | Công cụ, chốt ref và so quyết định r2244d giữ nguyên. Phần sót có đường riêng ở F01. |
| `pham-vi-tham-quyen-xoa` | — | Đã quét | 2 → 2 | Write set, E4/E5, thẩm quyền lease và chuyển lịch. |

Chín lớp khai ở dòng 252 đều có nguồn trong JSON của năm packet được nêu. Đối chiếu các lượt có verdict khác approve, mỗi lớp xuất hiện ít nhất hai lần ở hồ sơ tiền nhiệm. ADR-0069 Q3 mang đúng hai lần vào packet này. F01, F02, F03 và F06 chạm lần thứ ba. Trước khi vá tiếp, điều phối cần xét lại cách làm và ghi mục sổ mới `xet_lai_cach_lam` neo `dac_ta/1` theo Q4/Q6. Một mục sổ có thể neo cả bốn lớp. Chưa chạm dừng cứng lần năm và chưa có chuyển tiếp giữa hai lượt cùng loại để tính hội tụ. ADR-0067 giao checkpoint này cho phiên điều phối. JSON Q5 chỉ có bảy lớp mang finding ở lượt đầu.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| 1. Neo nội dung và kích thước | A1 và đối chứng B qua đúng chỉ dấu. Patch đầy đủ `git diff --binary --full-index B T` so byte với patch đóng băng, rc 0. Hai khối diff trong đặc tả trùng byte hai tệp đính kèm. Công cụ `ops/don_rac.py` có blob `2583802d1ca5891f94890b302071bc61483c93ee` ở B, T và `origin/master` trong bản sao cục bộ. |
| 2. Quyền gỡ theo danh tính | f giữ cây không dấu, cây khác inode trùng tên và cây dời tên theo các assertion đã nêu. **CHỜ ĐIỀU PHỐI ĐO**: hoán đổi cây sau lần tra dấu, và hoán đổi nguồn sau xác minh sao lưu nhưng trước rename. Dựng hai cây riêng và kiểm byte của cây thay thế. |
| 3. Các mốc dừng đột ngột | Wrapper 50–62. Trước ghi dấu: nguồn còn. Giữa ghi và đóng tệp: nguồn còn và dấu có thể rỗng/cụt. Ghi xong trước rename: nguồn còn và dấu mồ côi, đổi tên tay về đích gây nhận nhầm. Sau rename trước gỡ: có dấu hợp lệ thì lượt sau xử tiếp. Trong gỡ: một phần cây và dấu còn như e/f đo bằng ngoại lệ, không phải kill. Gỡ xong trước bỏ dấu: chỉ còn dấu mồ côi. Bỏ dấu xong: cả hai mất nếu các thao tác đã bền. Mất điện có thể làm marker không bền hoặc lệch thứ tự với rename, vì không đồng bộ marker và cập nhật thư mục. **CHỜ ĐIỀU PHỐI ĐO**: dừng tại từng mốc, tái sử dụng mã nếu nền cho phép, và kiểm dấu/gói/cây còn bền. |
| 4. Liên kết và phạm vi ổ | `dau_vet` dùng `lstat(dai(p))`, còn thao tác tệp dấu dùng đường dẫn thường và đi qua thư mục cha. **CHỜ ĐIỀU PHỐI ĐO**: các nhánh F02, cây thư mục bị thay, đường dài, junction/reparse và sao lưu trên ổ khác. Log NTFS có sẵn chỉ đo đổi tên cùng ổ trên D: và F:. |
| 5. Điều kiện sao lưu trước gỡ | Ba lời gọi `shutil.rmtree` trong `don_rac.py` ở 855, 982, 1033. Clone bẩn đủ hạn đi qua 924–939 rồi 693–701, clone sạch chỉ gỡ sau chốt, đổi tên chờ và worktree có đường khác. Thư mục thường đi 679–690 rồi 981–982. Gói quá hạn đi theo tên, manifest và 90 ngày. **CHỜ ĐIỀU PHỐI ĐO**: thư mục thường và gói quá hạn có/không có ứng viên, mô phỏng lỗi giữa gỡ và xem dấu với hai cách khởi tạo `so`. |
| 6. Lỗi I/O của dấu | Wrapper 204–236, core 763–789 và 1095–1119. **CHỜ ĐIỀU PHỐI ĐO**: UTF-8 hỏng và lỗi quyền ở stat/đọc dấu sau một clone hỏng, và lỗi ở mkdir/write/unlink trên ba đường rmtree. So rc, dòng biên nhận và byte còn trước/sau, có và không có mục đã ghi. |
| 7. Tải lịch và bản tải dở | M bỏ BOM đầu tệp và đổi CRLF sang LF, `diff -u --label may --label kho` rc 1 và `cmp` với `khac-lich.diff` rc 0. g chạy clone ban đầu và hai nhánh fetch với kho cục bộ. **CHỜ ĐIỀU PHỐI ĐO**: clone bị dừng giữa chừng, đích còn/thiếu `.git`, lỗi reset và lỗi lệnh native qua hồ sơ thật Windows. |
| 8. Mã thoát, KHOA.txt và biên nhận | M và T cùng tìm các `KHOA.txt` có sẵn, bỏ qua khoá của cùng nhãn, chờ tối đa 10 giờ, chỉ ghi khoá khi `-Go`, hạn 75 phút, chỉ xoá khoá còn đúng tiền tố mình trong `finally`. g xác nhận khoá có nội dung trong lượt rc 5 và rỗng khi hoàn tất các lượt thật được thử. Đọc đủ nhánh ở bảng dưới. **CHỜ ĐIỀU PHỐI ĐO**: Python rc 3/4, rỗng hoặc không sinh biên nhận, mất điện, khoá hết hạn trong lúc tải. |
| 9. Dò lệch nội dung và môi trường | g đo BOM/LF với CRLF, và một chú thích ASCII thêm tạo rc 5. Phép so chuỗi trực tiếp trong PowerShell 7.4.6 cho hai dạng Unicode bằng nhau khi bật ICU, khác nhau với globalization invariant. **CHỜ ĐIỀU PHỐI ĐO**: chạy cả lịch với hai dạng Unicode, tệp đích thiếu/không đọc được và so hành vi trên máy Windows thật. |
| 10. Đăng ký test và CI | Nạp bảng thật từ B/T để so ID, định nghĩa và thứ tự. `CA` 125 → 127, thêm đúng f/g. `DOT_BIEN` 362 → 373, thêm 11, chỉ `r2244_sot_khong_go` đổi trong các ID cũ. `TU_KIEM` 15 → 15, trùng. Không mất hay đảo vị trí tương đối mục cũ. Với PR đích master có diff đọc được, `chon_bo` trên hai script cho bỏ qua bộ, thêm chính tệp test cho chạy. `loi_phu_thuoc()` trả `[]`. |
| 11. Kích thước, quyền, tổ tiên | `_tinh_lop_tu_write_set` trả `sensitive`, ba tệp +232/−25. Commit land của ADR-0053 có tệp ADR, cha thứ nhất chưa có, OID nằm trên first-parent `origin/master` cục bộ. Ref chưa được fetch trong lượt offline, nên không xác nhận điều kiện “vừa fetch”. +232/3 đạt cả trần bảo thủ +300/3 lẫn trần +450/6. B là head PR mẫu, ref master cục bộ chưa chứa B và không có wrapper. Khi có B land, A1 phải dựng từ B thật và kiểm điều kiện blob, chưa có phép đo ấy. |

### Tuyến mã thoát của lịch

| Nhánh | Mã, biên nhận và khoá |
|---|---|
| Khoá của người khác chưa nhả quá 10 giờ | Nhánh `return` với rc 0 và nhật ký bỏ qua, không Python/biên nhận, không khoá nào đã ghi. |
| Lỗi bắt được trước Python | rc 1. T thêm các đường lỗi cấu hình nghỉ, tải đến giới hạn và đọc bản lịch. Không có biên nhận do Python tạo, và `finally` cố nhả khoá đã lấy. Lỗi đọc JSON/tạo nhật ký trước try đi theo lỗi của host như M. |
| Python rc 3 (dừng) hoặc mã khác 0 | Giữ rc Python, kể cả có/không có biên nhận. Công cụ có thể ghi biên nhận dừng nếu đã có mục. Lịch ghi thiếu biên nhận theo sự tồn tại của đường dẫn. |
| Python rc 4 | Giữ 4. Công cụ dùng 4 cho lỗi theo mục sau khi ghi biên nhận. Nếu Python rc 0 mà thiếu đường dẫn biên nhận, lịch tự đổi thành 4 trên cả M/T. |
| Python rc 0, có đường dẫn biên nhận | Bản khớp trả 0. T đổi thành 5 nếu phát hiện lệch, cảnh báo đã ghi trước Python. Kiểm chỉ là đường dẫn tồn tại, không đọc/kiểm schema hay nội dung biên nhận. `finally` nhả khoá đã lấy. |

## BẢNG ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, PowerShell 7.4.6 thêm cuối PATH, `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1` khi chạy các ca yêu cầu. Đã xuất `TMPDIR="$PWD/tmp"` từ gốc. A1 dùng `env -i` nên hai clone chia sẻ khoảng 3,1 MiB mỗi bản nằm ở `/tmp`. Scratch trong sandbox sau đo khoảng 56 KiB. Tổng phát sinh dưới 1 GB.

| Phép đo | Kết quả |
|---|---|
| `bash a1.sh <cay-T tuyệt đối> <B> <T> <bản vá tuyệt đối>` | **passed**, rc 0, `A1 DAT 4840687bd13f17064e2b094f6c33d1806fffd028`. |
| A1 thay đối số T bằng B | **passed** theo đối chứng. rc 0, `A1 DO`, cây B `a3c6d7deeae8c5778292a69f61d6e4994a19a87f`. |
| A2, `python3 -B ops/don_rac_test.py --mot-ca <ID>` chạy song song tại T | **passed**, rc 0 từng ca: `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244c_doc_github_va_guong`, `r2244d_cung_quyet_dinh_voi_cong_cu`, `r2244e_sao_luu_va_go`, `r2244f_phan_sot_can_dau_vet`, `r2244g_lich_chay_ban_trong_kho`, `l03_ps1_tinh_va_mac_dinh_in`. |
| A2, f với `DON_RAC_BOC` trỏ script B | **passed** theo đối chứng, ca đỏ rc 3, `DO:r2244f_phan_sot_can_dau_vet:dấu vết: []`. |
| `python3 -B ../do-san/db96.py '^r2244_(sot\|dau\|khong_ghi\|lich\|go_)' 'a^' 1 0` | **passed**, rc 0, 14/14 `GIET`. |
| Cùng helper, mẫu `^r2244_`, có pwsh | **passed**, rc 0, 31/31 `GIET`. Helper kiểm phân hạng bằng tín hiệu ca đích, không suy từ rc tổng. |
| Cùng helper, mẫu `^r2244_lich`, PATH không có pwsh | **passed**, rc 0, 5/5 `GIET` qua nhánh tĩnh. |
| `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` | **passed**, rc 0, `All checks passed!`. |
| `git diff --check B T` | **passed**, rc 0. |
| `do-san/a2.log` | Bằng chứng có sẵn cho các vế A2, khớp các kết quả chạy lại. |
| `do-san/so-hieu-tep-{asus,desktop}.log` | Bằng chứng có sẵn, rc 0. NTFS D: Python 3.13.1 và F: Python 3.12.10, hai phép so riêng cho đổi tên và tạo thư mục khác. |
| A3, trọn bộ 127/373/15, `scripts/tl.py --selftest`, CI Linux PR | **not_run**. Kiểm tĩnh số mục trong bảng khớp. ADR-0072 và đặc tả đặt A3 sau approve trên ứng viên thật. |
| Windows M3, Windows CI, full mutant audit và CI hậu merge | **not_run** theo miễn cấp kế hoạch. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp vì nội dung đóng băng là bản vá mã chạy và ca kiểm.
2. Bước 2 khớp ở `*.ps1`, `encoding=` trong dòng mã thêm và `windows: required`. Dừng ở bước 2. `_phan_loai_windows` trả **`required`**. `_cham_m9` trả `True` do Python dưới `ops/`, nên kiểm toán đầy đủ cũng thuộc diện required.
3. M3(a) chưa có cặp chạy B/T cùng máy trong một lệnh và danh sách kết quả native. Do đó chưa tới M3(b) so tập ID đỏ, rồi M3(c) chủ kho quyết ca đỏ trong write set. Các log NTFS chỉ kiểm mã tệp. Miễn đo và CI Windows, kiểm toán đủ đột biến, CI hậu merge được khai ở dòng 36 và giao trong lời gọi. Việc ghi miễn đúng bước/cổng, neo SHA ứng viên hoặc mốc hậu merge khi có, vẫn thuộc chủ kho theo ADR-0060 và ADR-0067. Lượt này không có readback neo đó.
4. PowerShell 7 mặc định trên Linux dùng chế độ đối số `Standard`. Trên Windows chế độ `Windows` dùng quy tắc tương tự cho `git.exe` và `python.exe` thông thường, nhưng shim kiểu batch có quy tắc khác. So nội dung bản lịch chịu ảnh hưởng globalization như F05. Registry proxy là nhánh có sẵn của M, bị bỏ qua trong fixture g do HTTPS_PROXY có giá trị. Đổi tên vào đích đã tồn tại, cờ chỉ đọc, junction, tên đường dẫn và ngữ nghĩa NTFS không được suy từ fixture Linux.

## NGOÀI RANH GIỚI

- Nợ #2133 có sẵn: người dùng chép dữ liệu mới vào phần sót hợp lệ thì gỡ phần sót cuốn theo dữ liệu ấy. Gói quá hạn xoá dở nằm ngoài gốc clone và không được lượt sau quét lại. T có thể để thêm dấu, như F03 nêu về câu đặc tả.
- Giới hạn có sẵn của B: quét nguồn dùng chung và giải liên kết, tên dài và callback gỡ cờ chỉ đọc có thể đổi thuộc tính nội dung chung qua hardlink, khoá phía Python đến sau một số lượt quét, khác biệt hành vi rename của POSIX khi đích là thư mục rỗng và Windows khi đích tồn tại. Khi không truyền gốc clone tường minh, wrapper B và T đều có thể giữ theo `may.lien_ket` với gốc mặc định của công cụ. Các điểm này không dùng làm finding độc lập.
- Giới hạn có sẵn của M: khoá chỉ dùng các tệp đã tồn tại, lượt cùng nhãn có thể chồng nhau, thao tác kiểm và ghi khoá không nguyên tử, kill không bảo đảm chạy finally, biên nhận được kiểm theo sự tồn tại và tên có độ phân giải giây. F01 đánh giá hệ quả của những khoảng chồng lấn lên cơ chế dấu mới. F04 đánh giá vòng thử mới.
- Đăng ký hai script vào CI, launcher cũ và thao tác chuyển hai máy thuộc phạm vi đã tách. Kiểm selector xác nhận hệ quả dòng 229. Không có readback online về hạn của hai lease giữ registry.
- Phạm vi xếp E4 ở dòng 248 phù hợp với code làm thật trên máy và ADR-0070 D8. Không sửa quyền/cổng nên không chạm E5. Nguồn giao phần 2 có trong `ops/specs/wp2244/PHAN-2.md`; nó không thay việc duyệt băm revision, cấp lease và duyệt merge neo SHA của chủ kho theo ADR-0067. Bản T mẫu là một commit con của B mẫu, không có bằng chứng lease ứng viên thật.

## GHI NHẬN

- Ranh giới dòng 224 che một hậu quả nặng trong thao tác có thể xảy ra khi khôi phục sau sự cố: chép trở lại, chỉnh sửa hoặc tiếp tục làm việc ngay trong thư mục phần sót đã đánh dấu. Lượt sau có thể xoá vĩnh viễn byte mới duy nhất dù dấu xác nhận đúng thư mục. Vấn đề đã có ở B và nêu là nợ, nhưng định danh thư mục không chứng minh nội dung hiện tại đã sao lưu. Đây là điểm điều phối cần đưa ra khi xét lại cách làm, cùng quyết định bảo vệ dữ liệu máy theo D8.
- Phân biệt hai mẫu lịch sử: B có thể gỡ phần sót chỉ theo tiền tố. T có lợi ích giữ mục thiếu dấu, nhưng quyền gỡ theo dấu chưa vững ở F01/F02. Với phần sót do B/M để lại từ trước khi chuyển lịch, T giữ như `may.phan_sot` nếu đi được tới chốt và không có dấu hợp lệ.
- Reviewer độc lập OpenAI Codex GPT-6, API và shell cục bộ. Ba checkout sạch sau phép đo. Các kết luận phân biệt phản chứng đọc mã, phép đo Linux và bằng chứng NTFS có sẵn.

KET_LUAN: changes_requested
