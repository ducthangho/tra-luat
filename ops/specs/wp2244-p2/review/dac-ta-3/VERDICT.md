verdict: changes_requested
reviewed_sha: fbccdf991a747e5c236d47adccb44e20879835b1
spec_sha256: a6954ef4d35716404e434ff1494b014e3d9c5d491e9ee42d67ab2b0909a24b38

# wp2244-p2 r3 · review đặc tả lượt 3

**1 P1, 2 P2 mở.** Đặc tả hứa bảo toàn phần sót là con trực tiếp của gốc clone, dùng tệp từ commit vừa tải và có ca xác nhận từng chốt. Bản vá còn đường bỏ qua bảo vệ khi các gốc clone chồng nhau. Lịch kiểm index rồi chạy hoặc đọc từ cây làm việc. Các ca tập trung xanh, nhưng phép kiểm cây và kho cha vẫn có trường hợp xanh sai.

## Neo đối tượng

| Hiện vật | Kết quả tự kiểm |
|---|---|
| Đặc tả | HEAD và blob tại HEAD khớp hai neo ở đầu verdict. Cây đặc tả `5637cb372e009ea52348675f894a2a164ebb9a9d`. |
| B mẫu | `35a4aa77c407e0306819f917dacc2b57942fa960`, cây `a3c6d7deeae8c5778292a69f61d6e4994a19a87f`. |
| T mẫu | `9595f6d5052061ac117f70f0330f3123c79e25a4`, cây `0e07a03e6d679ee3260911b0d999590d48ba6a8a`, cha trực tiếp là B mẫu. |
| M và bản vá | SHA-256 M `a63fe66358ceb4556d4582aef53909c32e9fa914384c06d5341c0b9a194f4efa`, bản vá `c8622c838684b7158417c8bcd67c558e6b6efce22fe8b8c74cdde63c7c18354b`. `git diff --full-index B T` khớp byte bản vá. Cả hai đoạn diff trong đặc tả và hai tệp diff kèm theo khớp mã, với BOM và CRLF của M được chuẩn hoá như đã khai. |

Các viện dẫn dòng dưới đây dùng đặc tả r3 và tệp mã trên T mẫu, trừ khi chỉ rõ B hoặc M. Kết luận dựa trên phép chạy có sẵn và đối chiếu mã. Các bố trí bổ sung chỉ đọc mã được đánh dấu trong BẢNG SĂN.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `review/dac-ta-2/VERDICT.md` và `review/verdict_lop/dac_ta-2.json`, đặc tả r2 SHA-256 `30af0cb78496e671d84120ea566cf187ff82a269918133678dc5c12e53a72536`.

| Finding | Nhãn | Bằng chứng độc lập |
|---|---|---|
| F01 | **VÁ HỜ** | Wrapper 195 xét cả cha, lịch 86 bỏ qua gốc tự mở rộng mang tiền tố, wrapper 40–41 chặn đích đã có lúc kiểm. Tự chạy e và f rc 0, f với wrapper B rc 3. Lõi 749–756, 939 và 982 vẫn cho xóa qua ứng viên là tổ tiên của vùng giữ khi gốc chồng nhau. |
| F04 | **ĐÃ VÁ THẬT** | Lịch 58–71 cố định 60 giây, xét mã clone/fetch/reset và dừng khi lệnh đọc HEAD báo lỗi. Không còn đầu vào thời gian nghỉ. G đã chạy bằng pwsh thật, kiểm clone/reset phục hồi và fetch hết ba lần. Đường Gitfile và việc ràng buộc tệp chạy thuộc F08. |
| F06 | **VÁ HỜ** | Tự chạy e/f/g rc 0 và 15/15 đột biến tập trung. G có nguồn đếm lỗi Git độc lập cho clone/reset/fetch. F tại 3068–3092 chưa phân kiểu mục đầy đủ, g tại 3143–3146 chưa quan sát trạng thái kho cha, e tại 3059–3060 chỉ kiểm kiểu đích. |
| F08 | **VÁ HỜ** | G đo được bản lịch hoặc wrapper chỉ có trên đĩa và thư mục `.git` hỏng. Lịch 59, 71–80, 93–98 vẫn dùng Gitfile hợp lệ nếu có và kiểm index rồi dùng tệp trên đĩa, không ràng buộc ba tệp với cây của SHA đã in. |

F02, F03, F05 và F07 giữ trạng thái đóng. F02 đã mất đường đọc/ghi/bỏ dấu của r1, và symlink trực tiếp vẫn được xét ở lõi 753–756. F03 bỏ `a.hong` của B mà chốt `hong` trong lõi 762–789 vẫn còn, ca b rc 0. F05 giải mã, bỏ CR, so Ordinal và giữ thứ tự ưu tiên mã thoát. Ca g xác nhận BOM/LF–CRLF và dạng Unicode, còn nguồn của tệp đọc thuộc F08. F07 khớp cả ID, thứ tự và kích thước bảng khi so trên B và T.

## FINDING

### F01 · P1 · `pham-vi-chot-giu-thu-muc` · Ranh giới (2), (3)

Đặc tả dòng 15, 217–220 và 242 cần thống nhất về thư mục được bảo vệ. Lời hứa tại (2) áp khi thư mục có sẵn là con trực tiếp của **một** gốc clone, kể cả khi nằm sâu dưới một ứng viên đi từ gốc khác.

- Với gốc `g` và `g/A/nhom`, đặt sẵn `g/A/nhom/.dang-xoa-can-giu`. Cho `g/A` là thư mục thường cũ có dấu packet đã đóng, đủ điều kiện xóa. Lõi đưa cả tổ tiên lẫn thư mục cần giữ vào danh sách qua 749–756. Wrapper 195 chỉ xét tên ứng viên hiện tại và các cha của nó nên cho `A` đi qua. Lõi 981–986 gọi `rmtree` đã được thay tại wrapper 54. Cả cây `A` đổi tên rồi bị xóa, kể cả con trực tiếp của gốc thứ hai. Khi đến ứng viên đã chụp ban đầu, wrapper vẫn có thể ghi `may.phan_sot` cho đường dẫn đã mất. Clone đã đến hạn đi qua lõi 924–943 và 693–701, còn worktree tổ tiên đi qua `git worktree move/remove` ở 693–697. Cả ba dùng chung lỗ hổng xét ứng viên mà chưa xét giao nhau với vùng giữ. Dòng 220 mô tả đúng trường hợp thư mục sâu thuộc ứng viên, nhưng thiếu phân biệt trường hợp nó đồng thời là con trực tiếp của một gốc clone.
- Dòng 217 nói nhận mã giữ rồi đi tiếp. Wrapper 187–188 quét nguồn trước khi xét tên. Nếu một `.git` dạng tệp hoặc tệp `alternates` của ứng viên không đọc được, 175–182 có thể ném lỗi. Khi lỗi phát ra ở nhánh thư mục thường hoặc qua clone đủ hạn, lõi 763–787 không có catch cục bộ cho hai nhánh ấy. Khi xảy ra ở nhánh clone thường, lỗi vào `hong`, rồi có thể thử quét lại ở ứng viên sau vì cache chưa được gán. Cơ chế quét có ở B. Phần sai trong r3 là diễn đạt chốt tên như một bảo đảm đi tiếp kể cả khi quét nguồn không hoàn tất. `D8.cho_xoa` của hậu tố sai dạng và `D8.doc_loi` tại chính ứng viên đọc lỗi có thể mang trạng thái `khong_do_duoc`, dù vẫn giữ dữ liệu.
- Dòng 218 đã khai phép kiểm và đổi tên là hai bước. Câu “đích đã có” đúng cho đích nhìn thấy ở `lexists`. Nếu một lượt khác tạo đích thư mục rỗng giữa hai lệnh, POSIX vẫn có thể thay thế đích. Đây là giới hạn đã khai của cơ chế, còn ví dụ gốc chồng ở trên có cây được giữ từ trước lượt và không cần tranh chấp.

Câu đúng theo mã hiện tại là wrapper giữ **ứng viên** có tên hoặc cha mang tiền tố sau khi các chốt trước nó hoàn tất. Một thao tác đổi tên hoặc gỡ tổ tiên vẫn có thể tác động đến cây mà ứng viên khác được ghi giữ. Vá theo lớp bằng cách nhận diện các cây được bảo vệ từ toàn bộ gốc trước khi thay đổi dữ liệu, chặn cả thao tác vào trong hoặc bao trùm cây đó và thống nhất chốt ở đường clone, thư mục thường, worktree và đích đổi tên. Xác định riêng hành vi khi quét nguồn lỗi. Kiểm lại byte, kiểu mục, vị trí và biên nhận, đồng thời xác nhận ứng viên độc lập vẫn đi tiếp.

**Đối chiếu B/T.** `a.hong` chỉ được đặt tại wrapper B 191 và đọc ở 204 để đổi cách xử lý phần sót. B không có người đọc khác. T thay đường gỡ đó bằng giữ. Chốt lõi sau lỗi đọc vẫn chặn gỡ mục đủ hạn và xử lý thư mục thường. Clone mới chưa đến bước xóa vẫn có thể đổi tên chờ. Đường `xoa_cay` thông thường vẫn đổi tên rồi rmtree với callback gỡ cờ chỉ đọc, T 37–44. Đích đã có khi kiểm nay sinh `loi`; lỗi đổi tên vẫn giữ nguồn. Thao tác xóa ngay của thư mục thường và xóa gói hết hạn dùng wrapper, còn worktree dùng Git. Gói sót mang tiền tố không khớp bộ lọc gói 90 ngày tại lõi 40 và 1017–1036.

### F06 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ranh giới (3), (4)

Bảng dòng 232–234 mô tả một số thuộc tính mà ca có thể xanh trong khi thuộc tính sai.

| Ca và câu đặc tả | Dòng mã, bố trí có thể xanh sai và câu đúng |
|---|---|
| f, “cây … không đổi về đường dẫn, kiểu mục, nội dung tệp và đích liên kết” | 3068–3069 dùng chuỗi `"thư mục"` cho mọi mục còn lại, cũng có thể là đích của symlink. Đổi thư mục rỗng thành symlink trỏ `thư mục` cho cùng bản đồ. Mục đặc biệt cũng bị xếp vào cùng giá trị. 3070–3087 dựng thư mục rỗng và tệp, không tạo symlink làm đối chứng. Bản đồ chỉ ghi mục bên dưới, không ghi kiểu của hai gốc. Câu đúng là ca so bản đồ mục con với dữ liệu tệp, giá trị đọc từ symlink nếu có và một giá trị dùng chung cho các mục còn lại. |
| f, “clone khác … được đổi tên với cây không đổi” | 3087–3092 chứng minh tên cũ mất và có đúng một cây bằng bản gốc trong nhóm `sau*`. Ca chưa ràng buộc tên mới với đích của lệnh đổi tên chờ hoặc biên nhận `D8.doi_ten`. Dời sang tên `sau-khac` hay chép rồi bỏ nguồn đều có thể qua điều kiện này. |
| g(b), “kho cha không bị ghi” | 3116–3122 dựng kho cha và bỏ HEAD của kho con. 3143–3146 kiểm rc, số dòng thử lại, không gọi wrapper, khóa rỗng và không có `goc/ops`. Ghi `.git/FETCH_HEAD`, ref hoặc object vào kho cha có thể xảy ra mà `goc/ops` vẫn vắng, ví dụ fetch đi nhầm rồi reset thất bại. Câu đúng là ca xác nhận không sinh thư mục `ops` ở kho cha, chưa chứng minh metadata Git nguyên vẹn. Nhánh fetch hỏng có kiểm 3 lỗi Git thật. Nhánh `.git` hỏng kiểm hai lần báo thử lại và kết quả cuối, bỏ qua phép đếm lỗi Git độc lập. |
| e, “đích … còn nguyên” | 3059–3060 kiểm `FileExistsError`, byte tệp nguồn và `is_dir()` của đích. Đích bị thêm nội dung rồi mới báo lỗi vẫn qua. Đây là phép gọi trực tiếp `xoa_cay`, không phải phép đo biên nhận `loi` tại đường va chạm. Câu đúng là ca chứng minh lỗi, tệp nguồn còn đúng byte và đích vẫn là thư mục. |

Các phần còn lại có tín hiệu dương. F tạo lỗi giữa lần gỡ, chứng minh nguồn biến mất, `.git` còn và tệp `a` mất rồi kiểm ba mã giữ ở lượt khô và thật. G(a) dùng Git và pwsh thật, kiểm hai lỗi clone và reset theo stderr Git, hai lần ghi thử lại, đối số cả hai tệp, gốc được mở rộng đúng và không báo lệch cho BOM/LF–CRLF. G(c)/(d) đòi tệp tồn dư vẫn ở đĩa, phân biệt Unicode dựng sẵn/tổ hợp, kiểm gọi wrapper và khóa nhả ở rc 5, không gọi ở rc 1. Lịch mất khỏi commit được kiểm với bản trên đĩa khớp bản đang chạy. E kiểm byte gói, áp lại bản vá, ca gói lệch và lỗi rename giả. G thiếu pwsh có 11 chốt tĩnh kể cả giá trị 60, trong CI ca đỏ nếu thiếu pwsh. Xanh ở nhánh tĩnh chỉ xác nhận chuỗi mã có mặt.

Vá theo lớp bằng dấu hiệu quan sát trực tiếp cho từng thuộc tính đã hứa. Dùng ảnh cây có loại mục rõ ràng và mẫu symlink, kiểm đích đổi tên thực theo biên nhận, so trạng thái metadata và cây làm việc kho cha, kiểm nguyên trạng cả hai cây trong ca va chạm. Dùng kết quả Git hoặc trace khi câu đặc tả khẳng định số lệnh. Bổ sung đối chứng phá đúng từng thuộc tính để loại trường hợp xanh sai.

### F08 · P2 · `pham-vi-tham-quyen-xoa` · Ranh giới (3)

Dòng 40, 223–225 và các dòng 179–180 của diff chú giải hứa đúng kho và đúng tệp của commit vừa tải. `don_rac_chay_may.ps1:59,71–80,93–98` hiện dùng ba nguồn khác nhau.

- `--git-dir .git --work-tree .` khóa đường tìm tự động lên kho cha khi `.git` hỏng. Một Gitfile hợp lệ vẫn trỏ tới Git directory khác. Fetch/reset khi ấy có thể cập nhật metadata ở đích của Gitfile. Câu đúng là Git được chỉ định qua tên `cong-cu/.git`, gồm cả Gitfile hợp lệ, với work tree đặt ở `cong-cu`. Khởi tạo bằng clone thông thường tạo thư mục `.git`. Đường dùng Gitfile có sẵn thuộc nhánh cập nhật.
- `rev-parse` lấy HEAD, `ls-files --error-unmatch` lấy tên trong **index**, rồi `ReadAllText` và Python lấy tệp trong **worktree**. Fixture g chứng minh tệp ngoài index có sẵn từ trước không qua được phép kiểm sau reset. Chẳng hạn hai lượt lịch có thể cùng đi qua chốt khóa cùng nhãn của M/T, hoặc một người thao tác checkout trong khoảng sau lần reset. Một lượt có thể in SHA thứ nhất rồi xét index hoặc chạy wrapper của lần checkout khác. Với sparse checkout, một mục có trong index có thể thiếu trên đĩa. `ls-files` cũng không ràng buộc kiểu tệp, đường dẫn thư mục khớp pathspec qua các tệp con và symlink được theo khi mở đường dẫn. Cả script bọc, công cụ Python và tệp lịch để so đều bị ảnh hưởng. Hậu quả là `-Go` có thể chạy nội dung khác bản đã ghi, hoặc cảnh báo sai khi bản lịch trên đĩa khác blob tương ứng. Tệp lịch thiếu trong index và lỗi Git của lần `ls-files` thứ hai đều đi vào cùng nhánh cảnh báo rc 5 nếu Python thành công.
- Câu đúng theo mã hiện tại là T yêu cầu hai pathspec tìm được trong index và chạy từ cây làm việc. Sự vắng của tệp lịch trong index đóng vai trò dấu hiệu lệch, sau đó dùng nội dung cây làm việc để so nếu truy vấn thành công.

Vá theo lớp bằng cách xác nhận kho công cụ được quản lý và nguồn Git directory trước khi ghi. Neo một commit, kiểm cả ba tên tệp chính xác và kiểu blob trong cây của commit ấy, phân biệt tệp lịch vắng với lỗi đọc nguồn. Dùng một snapshot được cô lập để đọc và chạy đúng ba tệp của cùng commit. Kiểm trường hợp index hoặc worktree lệch, Gitfile, đường dẫn sai kiểu, thiếu từng tệp và lỗi đọc. Cho nhánh lỗi nguồn dừng trước Python.

## BẢNG LỚP

Các số dưới đây tính mỗi lớp tối đa một lần cho mỗi lượt không approve. Nguồn là các bản ghi `verdict_lop` cục bộ của wp1901, wp1995, wp1996, wp1997, wp2244 và wp2244-p2. Mỗi slug trong chín slug tại dòng 270 đủ điều kiện kế thừa hai lần. Số trước lượt này khớp dòng 272.

| Lớp | ID · trạng thái | Lần trước → nay | Vùng đã quét và điều kiện đóng |
|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | F01 · P1 | 4 → 5 | Gốc lồng hai chiều, từng đường xóa/đổi tên, worktree, giữ trước wrapper và đích có sẵn. Đóng khi bảo toàn vùng giữ ở cả tên, vị trí, kiểu mục và byte. |
| `xoa-tac-dong-dich-lien-ket` | F02 · đóng | 3 → 3 | Đường dấu của r1 đã bỏ, chốt symlink/junction và callback nền đã rà. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · đóng | 3 → 3 | Lỗi đọc, giữ ở lõi, cờ wrapper cũ, biên nhận từng ứng viên. B đã có giới hạn đọc sớm nguồn dùng chung. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | F04 · đóng | 2 → 2 | 60 giây, ba lệnh tải, chặn khi đọc HEAD trả lỗi, lỗi tải dở giữ nguyên đích. |
| `lich-so-ban-chep-khong-chinh-xac` | F05 · đóng | 1 → 1 | Giải mã, bỏ CR, Ordinal, thứ tự mã thoát. Bằng chứng về chọn đúng nội dung nằm ở F08. |
| `nghiem-thu-khong-phu-tung-chot` | F06 · P2 | 4 → 5 | Toàn bộ nhánh e/f/g, A1/A2 và phân hạng đột biến. Đóng khi tín hiệu kiểm trực tiếp các trường đã hứa. |
| `so-dem-thay-doi-bang-ca` | F07 · đóng | 1 → 1 | Bảng CA, DOT_BIEN, TU_KIEM và neo đổi tên. |
| `pham-vi-tham-quyen-xoa` | F08 · P2 | 3 → 4 | Git directory, SHA, index, working tree, hai tệp chạy và tệp lịch so sánh. Đóng khi các đường đều neo cùng nguồn đã xác minh. |
| `kho-muon-doi-tuong-khong-duoc-giu` | đã quét | 2 → 2 | Chốt `alternates` và Gitfile, ca a. |
| `ban-sao-luu-khong-phuc-hoi-du` | đã quét | 2 → 2 | Kiểm tar/patch và xử lý bản sao lưu lệch, ca e. |
| `chay-kho-khong-co-bien-ghi-ro` | đã quét | 2 → 2 | Trạng thái giữ và không truyền cờ áp dụng, ca f/g. |
| `neo-commit-bi-xoa-cung-clone` | đã quét | 2 → 2 | Blob lõi và chốt ref máy chủ không đổi, ca a/d/e. |

Tỷ lệ đóng lớp là 1/4 = 25%, sau chuyển tiếp 4/7 ≈ 57,1%. F01 và F06 cùng chạm lần thứ năm. ADR-0069 Q4/Q3 dẫn tới dừng cứng và tách packet. F08 ở lần thứ tư, cần neo lượt này nếu lớp được mang tiếp theo thủ tục thích hợp. Hồ sơ `so-xet-lai-2.yaml` ghi ba quyết định về gốc chốt giữ, phép đo và nguồn commit. Bản cục bộ dùng đường dẫn tương đối. Chưa có bằng chứng readback của comment tuyệt đối theo Q6. Dòng Q2 giới hạn revision và lời gọi theo revision, còn dừng cứng lần năm áp độc lập.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và phần chưa đo |
|---|---|
| 1. Blob, diff và kích thước | A1/A1 đối chứng, so full-index và hai diff trích. Numstat lịch +108/−0, wrapper +9/−26, test +125/−15. Tổng +242/−41, ba tệp. |
| 2. Cây phần sót và gốc clone | Đọc wrapper 37–54, 167–201, lõi 693–701, 733–791, 924–986 và lịch 82–96. E/f chạy đạt. **CHỜ ĐIỀU PHỐI ĐO** gốc chồng với tổ tiên là thư mục thường, clone đến hạn hoặc worktree. So cây và biên nhận trước/sau. |
| 3. Xung đột đích, liên kết và lỗi đọc | Đọc chốt symlink, đường dẫn đã resolve, nguồn dùng chung, callback chỉ đọc và cờ lỗi. A, b, e đạt. **CHỜ ĐIỀU PHỐI ĐO** giữ cây dưới junction, lỗi đọc `.git`/alternates trong lượt, đích xuất hiện giữa kiểm và rename, va chạm thư mục rỗng qua CLI. |
| 4. Retry và Git directory | G đếm hai lỗi clone, hai lỗi reset và ba lỗi fetch. Đọc lịch 57–71 với M 54–61. **CHỜ ĐIỀU PHỐI ĐO** lỗi rev-parse riêng, clone bị ngắt để lại cây không rỗng, Gitfile trỏ kho khác và ảnh toàn bộ kho cha trước/sau. |
| 5. Nhận diện và dùng tệp tải về | Lịch 71–81, 93–98, đường hai tệp tồn dư của g. **CHỜ ĐIỀU PHỐI ĐO** từng tệp Python thiếu, lịch có nhưng không đọc được, đường dẫn sai kiểu, sparse checkout hoặc lần reset khác giữa chốt và lúc gọi. So commit đã ghi, tệp đọc và hai tệp chạy. |
| 6. Khóa, biên nhận và ưu tiên lỗi | Đọc lịch 11–55, 97–108, đối chiếu M 8–52, 77–87 và lõi 1095–1125. G đo khóa có trong wrapper ở rc 5, rồi trả rỗng, và không gọi wrapper khi lỗi tải. **CHỜ ĐIỀU PHỐI ĐO** hai lượt cùng nhãn, lỗi nhả khóa, tải quá 75 phút, Python rc 3/4 hoặc rc 0 thiếu biên nhận khi lịch lệch. |
| 7. Bảng ca, đột biến và CI selector | Nạp trực tiếp CA/DOT_BIEN/TU_KIEM và so định nghĩa AST/thứ tự. `chon_bo` bỏ bộ khi diff chỉ có hai script, chọn bộ khi thêm `ops/don_rac_test.py`. `loi_phu_thuoc()` trả `[]`. Không xác nhận được hạn hai lease giữ registry ở dòng 247 bằng nguồn cục bộ. |
| 8. Thẩm quyền, ancestry và kế thừa | Đọc PHAN-2.md, các bản ghi lớp và mục xét lại. B mẫu chưa là tổ tiên của `origin/master` cục bộ. Blob lõi `2583802d1ca5891f94890b302071bc61483c93ee` khớp trên B/T/`origin/master`. **CHỜ ĐIỀU PHỐI ĐO** B đã land, T theo lease, A1/A2 trên T thật và readback miễn neo đúng SHA. |

### Đối chiếu P3 và số liệu

- CA **125 → 127**. Thêm đúng `r2244f_phan_sot_thi_giu` và `r2244g_lich_chay_ban_trong_kho`, không bỏ. Sửa đúng b và e. B so `D8.doc_loi` ở phần sót trong b, T so `may.phan_sot`.
- DOT_BIEN **362 → 374**. Mười bốn mục thêm gồm `r2244_sot_tu_xu`, `r2244_sot_chi_xet_ten_cuoi`, `r2244_sot_bi_go`, `r2244_go_de_dich_co_san` và mười hậu tố dưới tiền tố `r2244_lich_` là `mo_goc_phan_sot`, `git_tim_len_cha`, `boc_ngoai_commit`, `boc_tren_may`, `tai_mot_lan`, `lech_im_lang`, `lech_vi_xuong_dong`, `lech_theo_van_hoa`, `kho_thieu_tep`, `khong_cap_nhat`. Bỏ đúng `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong`. `r2244_go_khong_doi_ten` đổi thụt dòng của neo và chuỗi thay từ tám về bốn dấu cách. Các mục chung giữ nguyên thứ tự.
- TU_KIEM **15 → 15**, cả định nghĩa và thứ tự trùng. Các mẫu số A3 khớp bảng đã nạp. PHAN-2.md xác nhận hướng được giao, giữ khi thiếu bằng chứng và chuyển lịch vào kho. R3 chọn giữ cả phần có thể xác minh, như đã khai xin duyệt băm. E4 áp cho mã xóa thật ở phần 3. Write set không sửa thẩm quyền E5. Duyệt băm, cấp lease và duyệt merge neo SHA là ba mốc của chủ kho trong trường hợp này. Lượt review cục bộ chưa xác nhận các mốc tương lai.
- Classifier trả `sensitive`. OID ADR-0053 ở tiêu đề có đúng tệp, cha thứ nhất thiếu tệp, OID nằm trên first-parent `origin/master` cục bộ không shallow. Lượt offline thiếu ref vừa fetch theo ADR, nên dùng trần bảo thủ 3 tệp/300 dòng thêm. Bản vá vẫn dưới trần dòng và vừa trần tệp.

### Mã thoát, KHOA.txt và biên nhận

| Tuyến | Đối chiếu M và T |
|---|---|
| Chờ khóa ngoài quá 10 giờ | Cả hai bỏ qua, rc 0, chưa lấy khóa và chưa gọi Python. Lượt khô chờ được khóa nhưng không ghi khóa. Lượt thật chỉ ghi những `KHOA.txt` đã có, hạn 75 phút. |
| Tải Git lỗi | M dừng ngay. T thử clone hoặc fetch rồi reset, lệnh trước thành công mới reset, tối đa ba lần và hai lần nghỉ. Đích không rỗng và không có `.git` khiến các lần clone cùng thất bại. `.git` hỏng đến mức Git từ chối thì các lần thử không tìm lên kho cha và không tự dọn đích. Lỗi lần ba hoặc lỗi mã thoát đọc HEAD cho rc 1, chưa gọi Python, chưa có biên nhận của Python. |
| Thiếu công cụ theo phép kiểm, lỗi đọc tệp lịch | T catch trả 1, không gọi Python. Lịch vắng theo truy vấn index được coi là lệch và chạy tiếp khi hai công cụ qua chốt. F08 ghi giới hạn nguồn của phép kiểm. |
| Python rc 3 | M/T giữ 3. Lõi có thể ghi biên nhận khi đã có mục trước khi dừng. Không thấy đường dẫn thì lịch ghi `KHONG CO BIEN NHAN`. |
| Python rc 4, hoặc rc 0 thiếu biên nhận | M/T giữ 4 ở trường hợp đầu và đổi 0 thành 4 ở trường hợp sau. Lõi trả 4 sau khi ghi biên nhận nếu có mục lỗi. |
| Python rc 0 có biên nhận | M trả 0. T trả 0 khi khớp, 5 khi lệch. Cảnh báo được ghi trước khi Python chạy. Mã Python khác 0 giữ nguyên, kể cả khi đã có cảnh báo lệch. |
| Kết thúc | M/T cố nhả khóa đã ghi trong `finally` nếu còn tiền tố của lịch. Cả hai kiểm sự hiện diện của đường dẫn biên nhận. Lỗi đọc/ghi trong cleanup, JSON cấu hình ngoài `try` và tên biên nhận theo giây là đường nền. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18, pwsh 7.4.6 với ICU hiện có. Đã thêm thư mục pwsh cuối PATH. TMPDIR là `tmp` trong sandbox. A1 khởi động bằng `env -i`, nên mktemp riêng của A1 dùng `/tmp`. Tám ca chạy song song. Dữ liệu làm việc phát sinh dưới 1 GB. `git status` cuối lượt không ghi nhận mục tracked, untracked hay ignored ở ba cây. Kiểm trạng thái cuối không cung cấp nhật ký toàn bộ thao tác ghi tạm.

| Phép đo | Kết quả |
|---|---|
| `bash cay-kho/ops/specs/wp2244-p2/a1.sh <cay-T> <B> <T> <bản vá>` với đường dẫn tuyệt đối | **passed**, rc 0, `A1 DAT 0e07a03e6d679ee3260911b0d999590d48ba6a8a`. |
| A1 thay T bằng B | **passed** theo đối chứng, rc 0, `A1 DO` với cây `a3c6d7deeae8c5778292a69f61d6e4994a19a87f`. A1 dùng chỉ dấu kết quả. |
| `python3 -B ops/don_rac_test.py --mot-ca <ca>` tại T | **passed**, từng ca rc 0. `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244c_doc_github_va_guong`, `r2244d_cung_quyet_dinh_voi_cong_cu`, `r2244e_sao_luu_va_go`, `r2244f_phan_sot_thi_giu`, `r2244g_lich_chay_ban_trong_kho`, `l03_ps1_tinh_va_mac_dinh_in`. |
| f với `DON_RAC_BOC` trỏ tới wrapper B | **passed** theo đối chứng, rc 3 `DO:r2244f_phan_sot_thi_giu:ap=False`. B ghi `se_lam` cho hai phần sót trực tiếp. |
| `python3 -B ../do-san/db96.py '^r2244_(sot\|lich\|go_)' 'a^' 1 0` tại T | **passed**, 15/15 GIET, rc 0. Helper in số GIET, cần kiểm cả tử và mẫu. |
| Cùng helper, mẫu `^r2244_` có pwsh và `^r2244_lich_` thiếu pwsh | **passed**, tương ứng 32/32 và 10/10 GIET, mỗi lần rc 0. |
| G thiếu pwsh | Không đặt CI, rc 0 ở nhánh tĩnh. Với `CI=1`, rc 3, in `KHÔNG ĐO ĐƯỢC: CI không có pwsh`, đúng đối chứng. |
| `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` và `git diff --check B T` | **passed**, mỗi lệnh rc 0, Ruff 0.17.8 in `All checks passed!`. |
| Evidence có sẵn | Tệp thực tế là `do-san/a2-r3.log`. Các vế A2 chạy lại khớp kết quả có sẵn. |
| A3, Windows native, CI Windows, full mutant audit và CI hậu merge | **not_run**. A3 thuộc sau approve và trên T thật. Các phép Windows/audit/CI hậu merge thuộc miễn ở cấp kế hoạch. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không áp vì write set là hai script chạy và một tệp ca kiểm của làn thường.
2. Bước 2 khớp vì diff có `*.ps1` và đặc tả khai `windows: required`. Dừng phân loại tại bước 2. Classifier trả `required`. M9 cũng được kích hoạt do diff có Python trong `ops/`.
3. M3(a) **not_run / miễn cấp kế hoạch**, chưa có hai lượt B/T trên cùng máy Windows, cùng lệnh và danh sách kết quả từng ID. Vì vậy M3(b) chưa có tập đỏ để so, M3(c) chưa có ca đỏ trong write set để chủ kho quyết. Chốt Windows giữ `required` với trạng thái miễn, theo chỉ thị và dòng 47. Neo miễn trên SHA ứng viên thật hoặc mốc hậu merge chưa có readback trong lượt này.
4. Đọc mã cho PowerShell 7. So Ordinal và bỏ CR có cùng ý nghĩa trên hai nền. Cờ tắt native error được đặt ở T trước cả probe Git và lệnh Python. PowerShell 7.4 trên Windows mặc định chế độ đối số Windows cho native, Linux mặc định Standard. `git.exe` và `python.exe` bình thường nhận mảng đối số, còn shim batch có quy tắc truyền riêng. T giữ nhánh proxy registry của M, fixture Linux đặt HTTPS_PROXY để bỏ qua. Python trên Windows vẫn có đường dẫn dài và gỡ cờ chỉ đọc từ B. Với đích thư mục hiện hữu, Windows từ chối rename, POSIX có thể thay thư mục rỗng nếu đích xuất hiện sau kiểm. Giải liên kết, Gitfile và shim Windows cần kết quả riêng khi có máy.

## NGOÀI RANH GIỚI

- Nợ #2133, B đã bỏ sót gói sao lưu quá hạn để lại `.dang-xoa-*` trong thư mục sao lưu. Bộ lọc chỉ nhận tên timestamp và mã hex. T giữ hành vi đó.
- Độ phủ gốc clone với liên kết đã phân giải, ca quyền NTFS/junction, lối xử lý ứng viên khi nguồn đọc lỗi, và thao tác metadata `worktree prune` của kho quản lý có nền ở B. F01 chỉ chặn lời hứa mới và bảo toàn dữ liệu được ranh (2) nêu.
- M đã có khóa theo cùng nhãn cho mọi lượt, khoảng cách kiểm–ghi, hạn cố định không gia hạn, việc kill có thể bỏ qua `finally`, biên nhận theo giây và kiểm sự hiện diện. M cũng đọc JSON trước `try`. F08 xét hệ quả mới khi lịch lấy cả wrapper và bản để so từ checkout có thể đổi.
- Triển khai trên hai máy, launcher cũ và đăng ký phụ thuộc CI nằm ở phần 3 hoặc ngoài write set theo mục phạm vi. Hai máy đang chạy M theo khai báo của đặc tả.

## GHI NHẬN

- Ranh giới (2) chỉ giữ cây là con trực tiếp của gốc clone. Trong bố trí dọn máy thông thường, một cây người dùng muốn xem lại nằm sâu trong thư mục đủ điều kiện có thể đi theo cả thư mục. Dòng 220 đã khai việc này, nhưng hậu quả vẫn có thể là mất nội dung tạm mà người dùng tưởng tiền tố sẽ bảo vệ. Đây là giới hạn an toàn của ranh giới, ngoài vấn đề gốc chồng ở F01.
- Hai lần tải lại cộng thời gian nghỉ có thể đẩy một lượt mạng chậm qua hạn khóa 75 phút. Một phiên khác khi ấy có thể dùng thư mục mà lịch sắp dọn. M đã có giới hạn khóa này, T tăng thời gian giữ việc đang dở. Chưa có phép đo quá hạn.
- Review độc lập bằng OpenAI Codex, họ GPT, qua API và shell cục bộ. B/T là commit mẫu theo chỉ thị. Lượt này xác minh đặc tả và bằng chứng A1/A2 trên mẫu.

Bản ghi lớp vượt `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp2244-p2/review/verdict_lop/dac_ta-2.json`, rc 0. Hai bản JSON khớp từng byte.

KET_LUAN: changes_requested
