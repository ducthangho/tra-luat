verdict: changes_requested
reviewed_sha: 85b54616ad52247560500806fffb71d11fde46a3
spec_sha256: 30af0cb78496e671d84120ea566cf187ff82a269918133678dc5c12e53a72536
luc: 2027-01-01T08:02:07Z

## Neo đối tượng

HEAD đặc tả và SHA-256 tệp làm việc khớp chỉ thị. HEAD mẫu B và T lần lượt là `35a4aa77c407e0306819f917dacc2b57942fa960` và `e7cea9f6d99820aa25303b576e60ea478f285fd1`.

SHA-256 bản vá và M khớp đặc tả. SHA-256 của đặc tả đọc từ commit cũng khớp. A1 dựng cây `63e110caf0e9f8b5e9987d1602942a33d01d7f56`; thay T bằng B cho `A1 DO`. Hai đoạn diff trong đặc tả khớp bản đính kèm và diff tính lại. Tám ca A2 đều rc 0, trong đó g chạy bằng PowerShell 7.4.6 có ICU. Kết quả chi tiết ở BẢNG ĐO.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `dac_ta/1`, đặc tả r1 SHA-256 `2ac5d197db3d64e17cbd41186f1e3936501ad88ef1dbfaff5de912e917c31ead`. Đối chiếu dưới đây neo vào T mẫu do A1 xác nhận.

| Finding | Nhãn | Bằng chứng tự đọc hoặc tự chạy |
|---|---|---|
| F01 | **VÁ HỜ** | Sổ và đường gỡ trực tiếp đã biến mất. Tự chạy f trên T rc 0, với wrapper B rc 3 ở kiểm mã giữ. Đọc `may_boc.py:37–42,183–199`, `don_rac.py:749–791` và lịch 78–85 cho thấy chốt tên chỉ áp cho ứng viên trực tiếp. Gốc lồng nhau và đích đổi tên POSIX rỗng vẫn tác động tới cây đã có. |
| F02 | **ĐÃ VÁ THẬT** | Diff đóng băng và rà ba nơi gọi `rmtree` xác nhận không còn dựng, đọc, ghi đè hoặc bỏ tệp dấu. Các hoạt động liên kết và thuộc tính có sẵn của B được ghi riêng. |
| F03 | **ĐÃ VÁ THẬT** | Bỏ cả I/O của sổ lẫn handler gỡ lại, nên các trạng thái lỗi đọc/ghi/bỏ dấu không còn được tạo. `a.hong` bên B chỉ được đọc ở nhánh gỡ lại. `hong` của công cụ vẫn điều khiển chốt cũ. Tự chạy b rc 0, xác nhận giữ hậu tố đủ hạn theo `D8.doc_loi`, phần sót đang đi qua wrapper theo `may.phan_sot`, và lượt vẫn dừng rc 3. Ranh giới của chốt theo từng loại ứng viên còn được xét ở F01. |
| F04 | **VÁ HỜ** | Tự chạy g rc 0 với clone/reset phục hồi và fetch hỏng. Đọc lịch 7, 41–42, 58–70 thấy xử lý mã trả về của clone/fetch/reset đã thống nhất. Cấu hình nghỉ vẫn chỉ ép kiểu, số âm có thể lọt khi tải thành công, và `rev-parse HEAD` bỏ mã thoát. |
| F05 | **ĐÃ VÁ THẬT** | Lịch 71–77, 94–98 dùng Ordinal sau giải mã và bỏ CR, xử lý đường dẫn vắng và nhánh `ReadAllText` ném lỗi. Tự chạy g rc 0 với BOM/LF–CRLF, dạng Unicode và đường dẫn vắng. F08 xét việc các đường dẫn đọc từ cây làm việc có thuộc commit vừa tải hay không. |
| F06 | **VÁ HỜ** | g có tín hiệu Python riêng, f so danh sách đường dẫn tệp và byte. Tự chạy e/f/g rc 0 và 10/10 đột biến tập trung bị giết. Đọc `don_rac_test.py:2894–2895,3076–3085,3110–3135` cho thấy vẫn có đường đạt dù thiếu hiệu ứng mà bảng hứa. |
| F07 | **ĐÃ VÁ THẬT** | Nạp bảng thật B và T: CA 125→127, DOT_BIEN 362→369, TU_KIEM 15→15. Có đúng 9 ID đột biến mới, mất đúng 2 ID cũ, `r2244_go_khong_doi_ten` chỉ đổi độ thụt của neo/thay thế, thứ tự tương đối không đổi. |

## FINDING

Các ID mang sang giữ nguyên theo ADR-0069 Q5. Finding mới bắt đầu ở F08. Tất cả bố trí dưới đây chưa có phép chạy riêng đều dựa trên đường mã đã dẫn.

### F01 · P1 · `pham-vi-chot-giu-thu-muc` · Ranh giới (2), (3)

Dòng 15 hứa “giữ mọi thư mục `.dang-xoa-*`”, dòng 206 mô tả giữ với `may.phan_sot` và tiếp tục. Chốt trong `ops/don_rac_may_boc.py:183–199` chỉ thấy từng ứng viên đã tới handler và chỉ xét tên cuối. Các đường còn lại:

- **Gốc lồng nhau trên đường gọi lịch.** Đặt `<gốc>/.dang-xoa-cho-xem` là thư mục người dùng còn giữ, không có `.git` ở chính nó, nhưng chứa một clone đủ điều kiện và đã đến hạn gỡ. Lịch 78–91 thêm chính thư mục này làm gốc clone do tìm thấy thư mục con có `.git`. `don_rac.py:749–756` đưa cả cha và con vào danh sách. T có thể ghi `may.phan_sot` cho cha rồi đổi tên, sao lưu và gỡ con qua 924–941, 693–701. Thư mục được biên nhận báo giữ đã bị sửa. Một worktree đăng ký nằm bên dưới cũng đi vào danh sách độc lập ở dòng 743–749, và khi đủ điều kiện sẽ đi qua `git worktree move/remove` ở 693–697. Với gốc chồng nhau, còn cần kiểm chiều ngược, khi ứng viên là tổ tiên đủ điều kiện của cây được giữ.
- **Đích đổi tên đã tồn tại.** `may_boc.py:37–42` tạo đích `.dang-xoa-` ghép tên nguồn rồi gọi `os.rename` trực tiếp. Trên POSIX, dựng một đích đúng tên là thư mục rỗng có từ trước và một clone đủ điều kiện gỡ. Phép đổi tên có thể thay thế thư mục rỗng đó rồi `rmtree` xoá cây vừa đặt vào tên ấy. B đã dùng cùng cơ chế cho nguồn không mang tiền tố. Trên Windows với đích thư mục có sẵn, đường này dự kiến báo `loi` và giữ nguồn, như dòng 206 khai cho Windows.
- **Ứng viên giữ trước khi gọi wrapper.** `don_rac.py:753–774,775–787` ghi `D8.symlink` cho symlink, `D8.cho_xoa` cho hậu tố chờ còn hạn/sai dạng, và `D8.doc_loi` cho ứng viên đủ hạn hoặc thư mục thường sau lỗi đọc. Ví dụ `.dang-xoa-demo.don-rac-cho-<mốc mới>-<mã>` vẫn nguyên nhưng không nhận `may.phan_sot`. Các mã giữ của công cụ lõi có sẵn ở B. Câu “Ở B, lượt thật gỡ nó” còn cần điều kiện không có `a.hong` tại handler B 203–211. Ca b chính là bố trí B dùng `D8.doc_loi` ở chỗ này.

Câu đúng cho r2 là chốt giữ trực tiếp chỉ áp nếu ứng viên tới handler và tên cuối sau khi phân giải mang tiền tố, sau hai chốt của wrapper. Sửa theo lớp bằng cách nhận diện cây đã có trước khi mở rộng gốc, dùng vùng giữ nhất quán cho đường gỡ, đổi tên, worktree và đổi tên vào đích hiện hữu. Khai thứ tự ưu tiên mã biên nhận. Đóng khi cha và con giữ nguyên, không thay đích cũ và ứng viên độc lập vẫn đi tiếp.

### F04 · P2 · `lich-thu-lai-khong-bao-trum-loi-tai` · Ranh giới (3)

Dòng 209–211 nói nghỉ giữa các lần thử, cấu hình nghỉ không hợp lệ thì rc 1 và không gọi Python, còn lỗi lệnh ngoài xét bằng mã thoát.

- Lịch 58–68 ép `[int]` trước vòng, rồi chỉ dùng thời gian nghỉ khi Git thất bại. Với `nghi_giay: -1` và lần tải đầu thành công, vòng thoát trước `Start-Sleep` và Python có thể chạy thật. Cùng giá trị với lỗi tải đầu tiên, lệnh nghỉ bác giá trị và thoát catch trước lần hai. Số phân số, boolean và chuỗi rỗng thuộc các dạng ép kiểu cần quy định rõ. Trường thiếu hoặc null lấy 60, còn giá trị không chuyển được thành Int32 mới chắc chắn lỗi ngay.
- Lịch 64–70 xét mã của ba lệnh tải nhưng gọi `git rev-parse HEAD` chỉ để ghép vào nhật ký. Với lệnh tải về 0 mà bước xác nhận HEAD lỗi, T có thể tiếp tục tới Python. Câu đúng là mã thoát kiểm ở clone/fetch/reset, lệnh thăm proxy và Python, còn rev-parse hiện chỉ phục vụ nhật ký. Git không khởi chạy được thì đi qua xử lý ngoại lệ, không có mã native để thử lại.
- Vòng hiện dùng sự tồn tại của `cong-cu/.git` làm tín hiệu chọn nhánh. Câu “`.git` hỏng thì hỏng cả ba lần” rộng hơn mã. Ví dụ một `.git` dạng thư mục không hợp lệ dưới một worktree hợp lệ có thể dẫn Git tới kho cha. Xác minh đúng checkout trước thao tác ghi thuộc F08. Với đích không rỗng thiếu `.git`, vòng chỉ thử lại clone vào cùng đích.

Vá theo lớp bằng kiểu và miền giá trị rõ, kiểm tra cấu hình trước khi lấy khoá hoặc tải, và phân định mã của từng bước tải/xác nhận cùng lỗi gọi tiến trình. Đóng khi một lần thành công vẫn bác giá trị bị cấm, mọi lỗi native trong hợp đồng có số lần và mã thoát đúng, và trạng thái tải dở được mô tả theo nhánh thực tế.

### F06 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ranh giới (4)

- **f, dòng 216 đặc tả.** `ops/don_rac_test.py:3067–3077` tạo lần xoá thật, đổi tên, xoá tệp `a` rồi ném lỗi, và xác nhận rc 4, tình trạng `loi` cùng cây sót. Sau đó 3078–3085 kiểm hai mục `may.phan_sot` và so đường dẫn/từng byte tệp, nhưng `cay_byte` ở 2894–2895 chỉ lấy mục `is_file()`. Xoá thư mục con rỗng hoặc đổi kiểu/mục tiêu liên kết tới một tệp cùng byte có thể lọt. Với clone thứ ba, `sau.exists() != ap` đạt nếu clone còn đường dẫn nhưng mất nội dung ở lượt khô, hoặc bị gỡ thẳng ở lượt thật. Ca không quan sát tên đích của phép đổi tên. Ca e có kiểm rename ở hàm thấp hơn, nhưng không đóng khoảng trống ở tuyến clone thứ ba của f.
- **g, dòng 217 và 220.** `ops/don_rac_test.py:3094–3135` có Git thật và gây lỗi thật khi giấu kho nguồn hoặc giữ `index.lock`. Hai lần phục hồi được quan sát bằng hai chuỗi `thu lai` rồi rc 0, kèm tên wrapper, công cụ, chế độ khô và khoá rỗng trong lúc gọi. Nhánh fetch hỏng xác nhận rc 1, hai log thử lại, không có tín hiệu gọi Python và khoá trả rỗng. Nó không đếm lệnh fetch hoặc đối chiếu lỗi lần ba. Nếu mã ghi hai log rồi dừng trước lần fetch thứ ba và giữ đoạn kiểm tra tĩnh trong mã chết, ca vẫn có thể xanh. Hai nhánh rc 5 đo cảnh báo, cờ chạy thật, tiền tố khoá trong wrapper giả và khoá rỗng sau lượt. BOM/LF so CRLF được đo qua hai lượt rc 0. Không có pwsh ngoài CI thì chỉ có bảy phép đếm chuỗi, đúng giới hạn ghi ở dòng 220. Khi CI có giá trị, dòng 3092 làm ca đỏ nếu thiếu pwsh.
- **e, dòng 212 và 218.** Tệp mẫu đã ghi bằng byte. Ca còn đo khôi phục bản vá, byte tar, lý do gói lệch, giữ nguồn khi rename lỗi và gỡ thành công ở lần kế tiếp. Ca đã bỏ phép đo lượt sau xử lý phần sót có sẵn, phù hợp việc chuyển sang f.

Câu đúng cho bảng là f so byte của các tệp có đường dẫn đã thấy và kiểm sự hiện diện đường dẫn gốc của clone thứ ba. g xác nhận hai log thử lại rồi rc 1 tại nhánh cuối, có tín hiệu Python riêng, và chưa quan sát độc lập lần gọi Git thứ ba. Vá theo lớp bằng cây kiểm có đủ kiểu mục và đích liên kết, dấu hiệu độc lập cho rename và cây sau rename ở f, cùng luồng ghi nhận thứ tự lệnh/mã Git ở g. Đóng khi giữ sai một thành phần, gỡ mà không đổi tên, hoặc bỏ lần thử thứ ba đều làm ca đỏ đúng lý do.

### F08 · P2 · `pham-vi-tham-quyen-xoa` · Ranh giới (3)

Dòng 208 và 210 nói lịch chạy wrapper của bản vừa tải và báo lệch khi bản vừa tải thiếu tệp lịch. `ops/don_rac_chay_may.ps1:60–75,87–94` dùng đường dẫn cây làm việc sau fetch/reset. `git reset --hard FETCH_HEAD` không dọn tệp không được theo dõi nếu tệp ấy không cản việc checkout. Bố trí `cong-cu` có `.git` hợp lệ và có tệp wrapper không theo dõi từ lần chép tay, trong khi commit vừa tải không chứa wrapper. T có thể chạy tệp chép tay với `--ap-dung`. Tương tự, đặt bản lịch không theo dõi trùng với bản đang chạy lúc commit vừa tải không có bản lịch. T có thể không cảnh báo và để rc 0. Phép so Ordinal hoạt động đúng trên hai chuỗi được chọn, nhưng mã chưa kiểm nguồn của chuỗi thứ hai hay của wrapper. `rev-parse HEAD` ở dòng 70 chỉ in log và không xác nhận kho trên cùng là `cong-cu`.

Câu đúng cho r2 là T dùng các tệp nằm ở hai đường dẫn của cây làm việc sau tải, kể cả tệp tồn dư không theo dõi. Vá theo lớp bằng xác minh checkout là đúng gốc trước fetch/reset, xác định commit đã tải thành công, rồi ràng buộc bản lịch so sánh và wrapper được chạy với các blob thuộc commit đó. Đóng bằng đối chứng có checkout chứa tệp không theo dõi, commit thiếu một trong hai tệp, và `.git` không hợp lệ dưới kho cha. Thiếu wrapper đã xác minh phải dừng trước khi gọi Python, và thiếu bản lịch trong commit phải đi đúng nhánh cảnh báo nếu wrapper hợp lệ.

## BẢNG LỚP

Kết quả có **0 P0, 1 P1, 3 P2, 0 P3** trên bốn lớp mở. Nguồn cho F01–F07 là `dac_ta/1`, đối tượng và bằng chứng lượt này ghi ở đầu verdict. F08 dùng slug có sẵn ở wp1995.

| class_slug | Finding lượt 2 | Trạng thái | Số lần qua lượt 1 → lượt 2 | Phạm vi quét hoặc phép đóng |
|---|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | F01 | Mở P1 | 3 → 4 | Cây con, gốc lồng, worktree, đích đã có và nhánh lõi đi trước wrapper. |
| `xoa-tac-dong-dich-lien-ket` | — | Đóng | 3 → 3 | Bỏ sổ và mọi thao tác đọc, ghi, bỏ dấu. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | — | Đóng | 3 → 3 | Rà handler và ba đường rmtree. b xác nhận cờ lỗi của lõi và mã giữ qua wrapper. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | F04 | Mở P2 | 1 → 2 | Ba lệnh tải, kiểm HEAD, lỗi native, cấu hình nghỉ và checkout dở. |
| `lich-so-ban-chep-khong-chinh-xac` | — | Đóng | 1 → 1 | Ordinal, giải mã và bỏ CR, đường dẫn vắng, lỗi đọc và ưu tiên rc. |
| `nghiem-thu-khong-phu-tung-chot` | F06 | Mở P2 | 3 → 4 | So cây, tín hiệu rename, từng lần gọi Git và nhánh chỉ kiểm tĩnh. |
| `so-dem-thay-doi-bang-ca` | — | Đóng | 1 → 1 | So ID, định nghĩa, thứ tự và số lượng của ba bảng. |
| `pham-vi-tham-quyen-xoa` | F08 | Mở P2 | 2 → 3 | Xác nhận đúng kho/commit, quyền chạy wrapper và nguồn tệp lịch so sánh. |
| `kho-muon-doi-tuong-khong-duoc-giu` | — | Đã quét | 2 → 2 | Chốt alternates và Gitfile đi trước chốt tên; a rc 0. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Đã quét | 2 → 2 | e đối chiếu byte tar, áp lại patch, xác nhận bản lệch bị giữ. |
| `chay-kho-khong-co-bien-ghi-ro` | — | Đã quét | 2 → 2 | f xác nhận mã giữ ở lượt khô, g kiểm thiếu cờ áp dụng ở lượt khô. |
| `neo-commit-bi-xoa-cung-clone` | — | Đã quét | 2 → 2 | Blob công cụ chung, chốt ref máy chủ và d rc 0. |

Nạp các JSON của wp1901, wp1995, wp1996, wp1997 và wp2244, đếm mỗi lớp tối đa một lần trong mỗi lượt khác approve. Cả chín slug dòng 254 đều có ít nhất hai lần trong một packet nguồn, khớp ADR-0069 Q3. So với lượt trước đã đóng 4/7 lớp, một chuyển tiếp 57,1%. Chưa có lớp đạt lần năm. Theo Q4/Q6, F01, F06 và F08 cần mục `xet_lai_cach_lam` mới neo `dac_ta/2` trước khi vá tiếp. Bản `so-xet-lai-1.yaml` ghi quyết định đổi cơ chế đúng bốn lớp của lượt 1. Đây là bản chép cục bộ với URL tương đối. Tình trạng comment nguồn đáp ứng các điều kiện URL tuyệt đối, thời điểm và readback của Q6 chưa xác minh.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| 1. Blob, diff và kích thước | A1 và đối chứng đã chạy, so byte diff đầy đủ và hai đoạn diff kèm đặc tả đều khớp. `git diff --numstat` cho +104/−0, +7/−26, +96/−15, tổng +207/−41, ba tệp. `_tinh_lop_tu_write_set` trả `sensitive`. Kiểm OID ADR-0053 thấy tệp ở commit land, vắng ở cha thứ nhất, commit nằm trên first-parent `origin/master` cục bộ. Không có ref vừa fetch trong lượt offline nên dùng trần bảo thủ +300/3, vẫn đạt. |
| 2. Toàn bộ tuyến phần sót | Đọc hai handler, cách lập danh sách, nhánh hậu tố chờ, `worktree move/remove`, xử lý nhánh cục bộ và ba điểm rmtree. f đạt đối chứng, b xác nhận cờ lỗi trong lõi. **CHỜ ĐIỀU PHỐI ĐO** dựng gốc tự mở rộng với clone/worktree bên dưới cây phần sót, gốc chồng theo chiều ngược, đích POSIX rỗng và đích NTFS đã có. So biên nhận với cấu trúc và byte còn lại. |
| 3. Liên kết, nguồn dùng chung và cờ chỉ đọc | Đọc `don_rac.py:753–756`, wrapper 27–42, 165–195. Symlink trực tiếp có `D8.symlink`; nguồn alternates và Gitfile được xét trước phần sót, a đạt. Cách phân giải junction, đường dẫn dài và chmod sau lỗi gỡ là cơ chế của B. **CHỜ ĐIỀU PHỐI ĐO** junction tới cây trùng tiền tố, cây giữ với hardlink, và lỗi quyền hoặc đường dài trên NTFS. |
| 4. Cờ lỗi và thứ tự sửa dữ liệu | `a.hong` bên B chỉ có một nơi ghi và một nơi đọc, đều ở wrapper. `hong` trong lõi vẫn giữ thư mục thường và mục đủ hạn đi sau lỗi. Chuỗi clone chưa có hậu tố chỉ có thể đổi tên chờ ở lõi. Đổi tên rồi xoá của wrapper cho nguồn không mang tiền tố giữ nguyên mã gọi. Lần gỡ gói 90 ngày vẫn theo đường riêng. |
| 5. Tải, cấu hình và chốt quyền chạy | g chạy Git thật, có phép hồi phục clone, reset và thất bại fetch. **CHỜ ĐIỀU PHỐI ĐO** ghi trace từng lệnh; thử số âm, phân số, boolean và giá trị ngoài miền; thử clone bị dừng khi thư mục đích còn dở, `.git` lỗi dưới kho cha, lỗi rev-parse sau khi tải và tệp wrapper/lịch không thuộc commit. |
| 6. So bản chép | g có BOM/LF–CRLF, Unicode dựng sẵn/tổ hợp và mất đường dẫn. Lịch 74–75 dùng `ReadAllText` rồi so Ordinal. **CHỜ ĐIỀU PHỐI ĐO** bản lịch có thật nhưng không đọc được theo quyền của tài khoản chạy task. So lỗi, Python không gọi và khoá được nhả. |
| 7. Khoá và biên nhận | Lịch 11–55 và 89–104, M tương ứng, cùng tuyến khoá và kiểm đường dẫn biên nhận. g tách tín hiệu gọi khỏi biên nhận, xác nhận khoá rỗng ở lỗi tải và có tiền tố rồi nhả ở hai lượt rc 5. **CHỜ ĐIỀU PHỐI ĐO** Python rc 3/4/0 thiếu biên nhận, tranh khoá, thời gian tải kéo quá hạn 75 phút. |
| 8. Ca, đột biến và selector CI | Nạp bảng, so mọi ID/định nghĩa và thứ tự. CA thêm f/g. DOT_BIEN thêm `r2244_sot_tu_xu`, `r2244_sot_bi_go` và 7 mục `r2244_lich_*`, bỏ `r2244_sot_khong_go`, `r2244_sot_xoa_sau_khi_hong`, đổi neo `r2244_go_khong_doi_ten`. TU_KIEM trùng. Selector thực tế bỏ bộ đối với diff chỉ có hai script, chạy khi có tệp test, `loi_phu_thuoc()` trả `[]`. |
| 9. Thẩm quyền, nguồn việc và tổ tiên | `PHAN-2.md` ghi giao phạm vi và điều kiện chứng cứ trước khi gỡ. r2 xin chủ kho chốt phương án giữ. E4 có căn cứ ở việc xoá dữ liệu thật trên máy, không có diff thuộc E5. Theo ADR-0067, chủ kho duyệt băm, cấp lease và duyệt merge neo SHA. B là head mẫu PR #2256, chưa nằm trên `origin/master` cục bộ. T là commit con của B. Blob `don_rac.py` ở B/T/master cục bộ trùng `2583802d1ca5891f94890b302071bc61483c93ee`. **CHỜ ĐIỀU PHỐI ĐO** khi có B đã land và T theo lease thật, chạy A1 và kiểm thẩm quyền/miễn neo SHA thật. |

### Mã thoát, KHOA.txt và biên nhận

Lịch và M cùng tìm `KHOA.txt` đã tồn tại trong các gốc hợp lệ, chờ khoá người khác tối đa 10 giờ, chỉ viết khoá với `-Go`, đặt hạn 75 phút, và trong `finally` làm rỗng khoá có tiền tố của lịch. Mã 0, 1, 3, 4, 5 đọc theo nhánh dưới đây.

| Tuyến | Kết quả theo mã |
|---|---|
| Khoá của người khác quá giờ | `return` sau đặt rc 0, có log bỏ qua và `finally`, chưa gọi Python, chưa nhận khoá, không sinh biên nhận. |
| Lỗi tải đến lần ba, lỗi đọc bản lịch, hoặc lỗi cấu hình bị ném vào catch | rc 1, không gọi Python, không sinh biên nhận của Python, `finally` nhả khoá đã lấy. F04 ghi trường hợp cấu hình âm lọt và mã rev-parse bị bỏ qua. JSON cấu hình và tạo thư mục nhật ký nằm trước try ở cả M/T. |
| Python rc 3 | T và M giữ 3. Lỗi dừng của lõi có thể để biên nhận nếu đã có mục, theo `don_rac.py:1106–1117`. Nếu không thấy đường dẫn thì lịch ghi `KHONG CO BIEN NHAN`. |
| Python rc 4 | T và M giữ 4. Lõi trả 4 cho kết quả có mục lỗi sau lúc ghi biên nhận. Lịch cũng đổi rc 0 thành 4 nếu thiếu đường dẫn biên nhận. Mã lỗi Python khác 0 giữ nguyên. |
| Python rc 0 và đường dẫn biên nhận tồn tại | M trả 0, T trả 0 khi bản lịch khớp, hoặc 5 nếu đánh dấu lệch. Cảnh báo ghi trước Python, nên nhánh lỗi Python vẫn có thể có cảnh báo. M/T chỉ kiểm sự hiện diện của đường dẫn. |

## BẢNG ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0 và PowerShell 7.4.6 thêm vào cuối PATH. PowerShell khởi động với ICU hiện có. `TMPDIR` trỏ vào `$PWD/tmp` tính từ gốc sandbox. A1 xoá môi trường bằng `env -i` nên clone chia sẻ nội bộ dùng `/tmp`. Dữ liệu phát sinh dưới 1 GB.

| Phép đo | Kết quả |
|---|---|
| `bash cay-kho/ops/specs/wp2244-p2/a1.sh <cay-T tuyệt đối> <B> <T> <patch tuyệt đối>` | **passed**, rc 0, `A1 DAT 63e110caf0e9f8b5e9987d1602942a33d01d7f56`. |
| A1 thay T bằng B | **passed** theo đối chứng, rc 0, `A1 DO`, cây sai `a3c6d7deeae8c5778292a69f61d6e4994a19a87f`. Đọc chỉ dấu, vì A1 trả rc 0 ở cả hai nhánh. |
| `python3 -B ops/don_rac_test.py --mot-ca <ca>`, chạy song song tại T | **passed**, rc 0 từng ca `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244c_doc_github_va_guong`, `r2244d_cung_quyet_dinh_voi_cong_cu`, `r2244e_sao_luu_va_go`, `r2244f_phan_sot_thi_giu`, `r2244g_lich_chay_ban_trong_kho`, `l03_ps1_tinh_va_mac_dinh_in`. |
| f với `DON_RAC_BOC` trỏ vào wrapper B | **passed** theo đối chứng, rc 3, `DO:r2244f_phan_sot_thi_giu:ap=False`, B ghi `se_lam` cho hai phần sót. |
| `python3 -B ../do-san/db96.py '^r2244_(sot\|lich\|go_)' 'a^' 1 0` tại T | **passed**, rc 0, 10/10 `GIET`, có pwsh. |
| Cùng helper, mẫu `^r2244_`, có pwsh | **passed**, rc 0, 27/27 `GIET`. |
| Cùng helper, mẫu `^r2244_lich_`, PATH không có pwsh | **passed**, rc 0, 7/7 `GIET` ở nhánh tĩnh. |
| `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py`, `git diff --check B T` | **passed**, rc 0 mỗi lệnh, Ruff in `All checks passed!`. |
| `do-san/a2-r2.log` | Đây là tên tệp có sẵn ở sandbox. Kết quả khớp các vế A2 đã chạy lại. |
| A3 trên SHA ứng viên thật | **not_run**, gồm trọn bộ và selftest/CI. Bảng thật trên T mẫu xác nhận các mẫu số 127/369/15. ADR-0072 đặt phép chạy trọn bộ sau approve. |
| Windows M3, CI Windows, full mutant audit, CI hậu merge | **not_run**, miễn cấp kế hoạch theo chỉ thị và mục nguồn việc. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp vì write set đóng băng là mã chạy và ca kiểm, thuộc làn thường.
2. Bước 2 khớp do có `*.ps1`, có dòng thêm chứa `encoding=` và đặc tả khai `windows: required`. Dừng phân loại tại bước 2. `_phan_loai_windows` trả `required`. `_cham_m9` trả `True` vì diff chạm Python trong `ops/`.
3. M3(a) chưa có lượt B/T cùng máy Windows, dựng trong một lệnh với danh sách kết quả từng ID. Vì vậy chưa áp M3(b) so tập ca đỏ và M3(c) quyết ca đỏ thuộc write set. Miễn cấp kế hoạch áp cho lượt này. Đặc tả dòng 48 yêu cầu neo miễn theo SHA ứng viên hoặc mốc hậu merge khi có. Readback cho neo ứng viên thật nằm ngoài bằng chứng hiện có.
4. Với PowerShell 7, `Ordinal` và việc bỏ CR không phụ thuộc collation của Windows/Linux. `PSNativeCommandUseErrorActionPreference` được đặt false ngay trong script. Công cụ native dạng `git.exe/python.exe` trên Windows dùng chế độ đối số Windows mặc định, còn Linux dùng Standard. Shim batch trên Windows có quy tắc riêng và g hiện không đo. Nhánh proxy registry vốn có ở M, fixture g bỏ qua bằng `HTTPS_PROXY`. Phần Python giữ đường dài và gỡ cờ chỉ đọc của B. Xung đột đích thư mục đã có có kết quả khác trên POSIX và Windows như F01.

## NGOÀI RANH GIỚI

- Nợ #2133 về gói sao lưu quá hạn bị xoá dở nằm ngoài gốc clone và không được phát hiện ở lượt sau, như ở B. T không bổ sung cơ chế quét gói sót.
- B đã có chốt giải liên kết và quét nguồn dùng chung trước khi xử lý từng thư mục. Việc dò kiểu đường dẫn, junction, hardlink và việc gỡ cờ chỉ đọc trong callback có cùng giới hạn nền. Bản lõi vốn xử lý hậu tố chờ và một số trạng thái lỗi đọc trước khi vào wrapper. F01 đưa chúng vào câu mô tả ưu tiên của r2.
- M đã có khoá cùng nhãn có thể chồng lượt, khoảng cách giữa kiểm và ghi khoá, kill có thể bỏ qua `finally`, tên biên nhận theo giây và kiểm theo sự tồn tại. M cũng dùng reset trên cây làm việc và gốc tìm bởi Git. F08 xét hệ quả của việc dùng cây đó làm nguồn wrapper/bản lịch mới.
- Thay lịch trên hai máy, launcher cũ và bổ sung bảng phụ thuộc CI thuộc các mục phạm vi đã khai. Chưa có readback hạn của hai lease registry. Selector cục bộ xác nhận hệ quả ở dòng 231.

## GHI NHẬN

- Ranh giới cho ghi nợ các giới hạn của M. Trong dùng bình thường, đường tải qua mạng gián đoạn hoặc reset bị kẹt có thể kéo qua hạn khoá 75 phút, nhất là khi đặt thời gian nghỉ dài. Lượt khác có thể xem khoá hết hạn trong lúc lượt lịch vẫn chạy, rồi mở thư mục hoặc đổi nội dung mà lịch sắp dọn. M đã có nguy cơ quá hạn, T kéo dài cửa sổ bằng hai lần nghỉ và các lần tải bổ sung. Chưa có phép đo tải kéo qua hạn.
- Lượt này dùng checkout mẫu, reviewer độc lập OpenAI Codex GPT-6 qua API, phép đo shell tại máy. Bằng chứng đọc mã và phép chạy được ghi riêng trong BẢNG SĂN. Không có cơ sở lấy trạng thái xanh của ca tập trung thay cho A3 hay Windows native.

Bản ghi lớp vượt `packet_loop.py kiem-verdict dac_ta-2.json --truoc <bản ghi dac_ta/1>`, rc 0. Cổng yêu cầu `--truoc` cho lượt 2. Hai bản JSON khớp từng byte.

KET_LUAN: changes_requested
