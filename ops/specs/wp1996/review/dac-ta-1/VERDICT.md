verdict: changes_requested
reviewed_sha: ce6628695ef40fd98770a7ac7d1718ffc7bde2dc
spec_sha256: 0f5dfd0f8f90112117db071ecfc7f6af7b0751e647ea056d0da4d83f25f761d4

# wp1996 r1 · review đặc tả lượt 1

## ĐỐI CHIẾU LƯỢT TRƯỚC

`doi_chieu: []`. Đây là lượt đầu của wp1996. Hai finding dưới đây thuộc wp1901.

| wp1901 lượt 3 | Đối chiếu với r1 |
|---|---|
| F02 · P1 | Cách hỏi Git sau khi đổi tên nhận ra symlink ở `.git` và `objects`, gitfile của linked worktree, alternates bắc cầu và kho mượn qua thư mục thường có dấu. A2 và `do-kieu-muon.sh` cho bằng chứng trên các dạng ấy. Mắt xích symlink bên trong thư mục thường có dấu cần đo riêng. Lớp vẫn mở ở F01. |
| F19 · P2 | G7 đã vá ca gốc về worktree khoá có U+2028. T nhận đúng worktree và Git từ chối move, A2 rc 0. Tách NUL ở cả ba chỗ. Vẫn có chênh với lời hứa B giữ thì T giữ và việc giải mã tên ở Linux vẫn dùng UTF-8 thay byte lỗi. Xem F02 và BẢNG SĂN. |

## FINDING

### F01 · P1 · `kho-muon-doi-tuong-khong-duoc-giu` · G1–G3

`doc_cac_kho` chỉ so mã thoát và stdout của `count-objects -v` (T:745–763). Lệnh thống kê kho đối tượng, kể cả các đường alternates Git đã nhận, nhưng không thử đọc các đối tượng thiếu qua promisor remote. Bố trí Git chuẩn: clone nguồn `a` vào gốc dọn, bật upload-pack filter ở nguồn, rồi tạo kho `z` cùng cấp bằng partial clone `--filter=blob:none --no-checkout` qua URL `file://` của `a`. Giữ `z` bằng danh sách giữ. Khi mất đường dẫn `a`, pack cục bộ và tập alternates của `z` vẫn nguyên, nên phép so có thể trùng cả mã 0 lẫn stdout. `z` sẽ không lấy được blob chưa hydrate để checkout hoặc đọc lịch sử. Đây là kho do Git tạo trong tầm nhìn và chưa được loại ở mục Giới hạn. Ở G2, tạm khôi phục tên gốc cũng không đổi thống kê, và ở G3 đường promisor có thể trỏ tới một bare repo trong thư mục có dấu. Khi nguồn bị xoá, kho mượn vẫn thiếu những blob đó. Bố trí đối chứng và cách tránh hydrate trong phép đo ở BẢNG SĂN.

Cùng lớp, G2 chỉ có thể đo sự phục hồi qua tên gốc khi tên ấy còn trống. Nguồn shared đã nằm ở tên chờ, người dùng tạo thư mục mới tại tên gốc, kho mượn vẫn chứa alternates tới tên gốc và hỏng. Hai lần đo quanh một tên chờ mới đều quan sát cùng sự vắng mặt ở tên gốc. Mã có thể xoá bản nguồn còn cứu được, trái bảo đảm ở G2 và dòng 102. A2 mới kiểm tên gốc bị chiếm trong nhánh kho mượn **tên chờ**. Ngoài ra, T:981 chỉ chạy phép thử với `loai == "clone"`. Một bare repo độc lập đặt trong linked worktree có thể là nguồn shared của kho ở cùng gốc clone. Khi Git cho move worktree, nhánh T:713–715 đổi đường của repo lồng mà không hỏi kho mượn. Điều kiện (1) bao quát cả việc làm hỏng kho mượn trong tầm nhìn.

Vá theo quan hệ đọc đối tượng: giữ phép so hiện tại cho alternates, dùng Git để nhận diện nguồn promisor cục bộ và giữ nếu không xác định được phụ thuộc, hoặc thu hẹp lời bảo đảm cùng chốt giữ an toàn cho dạng chưa đo được. Trước xoá thật phải giữ nguồn chưa xác định được nếu tên gốc bị chiếm và việc phục hồi không thể đo an toàn. Áp chốt cho mọi thao tác di chuyển hoặc xoá có thể dời kho nguồn, kể cả worktree với kho lồng. Đo quan hệ mượn bằng khả năng đọc đối tượng được chọn, kèm kết quả trước, vắng nguồn và sau khi hoàn tên. Điều kiện (1) và (3).

### F02 · P2 · `pham-vi-chot-giu-thu-muc` · G7 và lời hứa B giữ thì T giữ

Dòng 83 và phần thẩm quyền dòng 153 mô tả T chỉ thêm chốt giữ ở cùng trạng thái đĩa. Với linked worktree **không khoá**, sạch, có tên chứa U+2028 trước hậu tố chờ, đủ 15 ngày, HEAD đã neo và không có submodule, B tách danh sách ở U+2028. Ở lượt không truyền packet, đường giả tới trước và bật `hong`, mục thật nằm trong gốc clone bị `D8.doc_loi` giữ lại (B, vòng `lenh_may`). T tách NUL, nhận mục thật là worktree và có thể `git worktree remove --force` (T:784–828, 927–992, 713–715). Cấu hình đĩa giống nhau trước lượt. Ca A2 với worktree **đang khoá** chứng minh Git từ chối move và vá F19 gốc, nhưng không kiểm hướng thay đổi này. Những chuỗi bị quote trong porcelain không NUL và các ký tự ngắt dòng khác cùng làm đổi danh mục B. T còn dùng giải mã UTF-8 thay byte lỗi cho đường dẫn ở cả ba nơi, nên nghĩa rộng về nhận đúng mọi tên worktree vẫn cần giới hạn hoặc sửa cho hệ tệp cho phép tên ngoài UTF-8.

Vá bằng một bộ đọc bản ghi NUL giữ nguyên byte đường dẫn theo quy ước hệ tệp. Ghi ngoại lệ G7 vào lời hứa đơn điệu và khai đúng việc T mở lại đường dọn hợp lệ, hoặc giữ các mục mà B sẽ chặn nếu lời hứa ấy là bắt buộc. Ca chốt phải có worktree đã khoá, mở khoá, đủ hạn, và tên ở cả trong lẫn ngoài gốc clone. Điều kiện (3).

### F03 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · G4 và L3

Chỉ mục mới có thể phát hiện mode mà chốt đọc lại không so. Bố trí clone đủ hạn trên Linux với `core.fileMode=true`, tệp theo dõi có cờ `assume-unchanged` hoặc `skip-worktree`, chỉ đổi executable bit và giữ nguyên byte. Khi status thật và diff thật đều rỗng, status trên index mới có thể báo sửa mode. T đi vào sao lưu, nhưng `so_cay` chỉ so tập tên, symlink/đích và byte. Bản dựng lại từ HEAD có mode cũ, vẫn được chấp nhận, và T có thể xoá tệp cùng thay đổi mode. Xem T:608–635, 668–695, 965–988. G4 hứa trạng thái `loi` và còn nguyên thư mục. Nếu status thật đã có mục khác thì index mới còn bị bỏ qua, và cùng chốt đọc lại bỏ lọt mode khi diff thật vẫn che thay đổi ấy.

Phép phát hiện trước sao lưu vẫn dùng phép so của Git theo cấu hình kho. EOL và clean filter có thể quy hai nội dung thô khác nhau thành cùng blob. `core.fileMode=false` bỏ qua đổi executable bit. Đó là cách các cấu hình thông thường tránh báo bẩn khi checkout, nhưng chúng cũng che chỉnh sửa cục bộ thuộc lời hứa «khác biệt ở tệp còn trên đĩa». Git thường công nhận checkout với CRLF chuẩn hoặc bộ smudge ổn định là sạch. So byte thô với blob có thể giữ oan những trường hợp đó. Read-back hiện tại dùng archive chứa byte chuẩn và có thể lệch một checkout bình thường nếu mục đã đi vào nhánh sao lưu vì lý do khác. Với submodule kiểu cũ, G4 dùng `--ignore-submodules=none` khi status đầu rỗng, nhưng câu ở dòng 106 cần nói rõ điều kiện để Git báo thay đổi gitlink và điều kiện để bản sao lưu có thể phục hồi metadata kho con.

Vá theo nội dung cần bảo toàn. Khai chính xác phạm vi byte, biến đổi checkout và mode, rồi dùng cùng một khái niệm ở bước phát hiện và bước xác minh phục hồi. Với mode thực thi, kiểm cả mode ở bản dựng lại, hoặc giữ khi chỉ mục mới thấy thay đổi mà đường sao lưu không mang được. Với filter/EOL, phân biệt đầu ra checkout chuẩn và chỉnh sửa cục bộ, giữ khi không thiết lập được chuẩn đáng tin. Ca chốt cần phân biệt tệp sạch với tệp có thay đổi chỉ ở mode hoặc chỉ ở byte bị chuẩn hoá, cùng đối chứng tệp vắng. Điều kiện (3) và nghĩa vụ phục hồi D8 của ADR-0070.

### F04 · P2 · `doi-ten-thu-co-the-ghi-de` · G1–G3

Cả hai chiều trong `co_kho_can` dùng `os.rename` (T:755–762). Với G2 và tên gốc thực sự trống suốt phép thử, thao tác chỉ chuyển mục giữa hai tên cùng cha rồi chuyển về. Mã không ghi lên tệp trong lần hỏi Git. Tuy nhiên, `lexists` ở T:982 chạy trước lần quét Git thứ nhất. Nếu tên gốc được tạo lại thành thư mục rỗng trong khoảng đó, POSIX rename có thể ghi đè thư mục đó, mất inode và metadata của nó. G1 có cùng khoảng giữa chốt đích và rename thử, rồi một khoảng khác giữa trả tên và rename thật. G3 và nhánh đặt tên chờ mới của G2 thiếu chốt đích ngay cả ở mức kiểm trước. Khi trả tên, thư mục rỗng mới tạo ở đầu kia cũng có thể bị ghi đè. Nếu một tiến trình ghi vào thư mục G2 vừa xuất hiện ở tên gốc, nó ghi vào chính cây chờ sau lần kiểm tuổi/status. Nếu hai lần thống kê vẫn trùng, T có thể xoá nội dung vừa ghi. B không đưa cây chờ trở lại tên gốc. Giới hạn dòng 104 chỉ mô tả thay đổi kết quả thống kê và giữ lại, nên bỏ sót cả hai hậu quả.

Vá bằng đổi tên có đảm bảo không thay đích, áp cho chiều thử, chiều trả và đổi tên thật. Xác minh danh tính cây ở từng pha và ghi rõ tên còn giữ nếu phải dừng. Trước xoá, đo lại chốt có thể thay đổi trong khoảng thử và giải quyết việc ghi đồng thời vào tên gốc, hoặc dùng cách đo không công bố lại tên chung. Kiểm G2 với tên gốc trống, bị chiếm ngay từ đầu, được tạo lại sau lần kiểm, và có tệp mới được ghi khi tên gốc xuất hiện. Điều kiện (1) và (3).

### F05 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · hoàn tên và biên nhận

Lỗi Python khi đọc lần đầu xảy ra trước đổi tên. Sau khi rename đầu đã trả thành công và vào `try`, lỗi đọc lần hai đi qua `finally`. Lỗi so hoặc sắp xếp kết quả nằm sau hoàn tên. Mã thoát Git khác 0 được lưu như dữ liệu. Nếu rename trả tên ném `OSError`, ba nhánh G1–G3 ghi mục `loi` rồi tiếp tục (T:989–991 và 1036–1038), nhưng lỗi đọc ban đầu có thể bị che và tên còn lại chỉ có trong chuỗi lỗi cắt 300 ký tự. Lỗi khác `OSError` khi hoàn tên không có nhánh ghi mục ứng viên. Với G1 lịch dọn, một số lỗi leo lên thành `D8.doc_loi` (T:822–830). G2, G3 và G1 có packet có thể lên `main`, nơi chỉ ghi biên nhận khi danh sách đã có mục (T:1155–1172). Khi đây là mục đầu, không có biên nhận chỉ đường tới cây đã dời. Một lần ngắt mềm Ctrl+C ở lần đọc thứ hai chạy `finally` nhưng thoát khỏi `except Exception` của `main`. Biên nhận của cả lượt có thể mất dù đã có mục dọn thành công. Còn một khe giữa rename đầu và lúc vào `try`. Đây là các đường khác với việc tiến trình bị kết thúc cưỡng bức.

Cách nhận lại thư mục thường còn ở tên chờ cũng được khai sai. T:805–815 ghi `giu/D8.cho_xoa` nếu tên hợp lệ chưa đủ hạn, rồi mới có thể ghi `khong_do_duoc/D8.cho_xoa` khi đủ hạn và không đọc được cây Git (T:928–930). Dòng 103 bỏ pha chờ này và dễ làm người vận hành tìm sai trạng thái ngay sau lỗi. Ghi dấu ứng viên cùng hai tên và pha ngay khi đổi tên, cập nhật sau khi xác minh hoàn tên, thu lỗi chính lẫn lỗi hoàn tên, ghi lại khi dừng có kiểm soát kể cả ở mục đầu. Mô tả đúng đường nhận lại ở lượt sau. Ca chốt cần đo lỗi lượt đọc thứ hai, lỗi trả tên, lỗi chồng lỗi và ngắt có kiểm soát sau một mục đã làm. Điều kiện (2) và (3).

### F06 · P2 · `don-ban-sao-luu-do-khong-an-toan` · G6

T:659 tạo gốc và thư mục con trước `try`. Nếu tạo gốc được nhưng tạo thư mục con lỗi, không có nhánh thu hồi gốc đã tạo. Sau khi vào `try`, lỗi sao lưu chỉ gọi `rmtree(..., ignore_errors=True)` rồi ném lỗi gốc. Khi thao tác dọn bị từ chối, đường dẫn bản dở không xuất hiện trong `ban_va` và người vận hành vẫn gặp tích luỹ mà L6 nói đã sửa. Đường dọn 90 ngày chỉ nhận gốc có ít nhất một manifest trong thư mục con (T:1070 trở đi), nên bản dở chưa có manifest không vào đường dọn đó. Ca `r1996d` chỉ chứng minh dọn thành công khi đọc lại lệch và hệ tệp cho phép dọn. Ở chiều sở hữu, tên gốc dùng timestamp và hậu tố ngẫu nhiên, nhưng `mkdir(parents=True)` có thể dùng gốc đã có nếu thư mục con khác tên. Nếu bản thứ hai lỗi, `rmtree(goc)` sẽ dọn cả bản thứ nhất. Va chạm tên là hiếm, nhưng cùng đường dọn cần phân biệt phần vừa tạo với dữ liệu có sẵn.

Đặt quyền sở hữu gốc trong tay một lần tạo độc quyền. Bọc từ lúc tạo gốc và chỉ dọn gốc đã tạo cho chính lần đó. Nếu dọn thất bại, ghi tên còn lại và cả hai lỗi. Sửa G6 để nói rõ kết quả khi không thể dọn. Ca chốt đo lỗi tạo thư mục con, lỗi sao lưu với dọn thành công và thất bại, và gốc đã tồn tại. Điều kiện (3).

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Số lần trước → sau và phạm vi đã quét |
|---|---|---|---|
| `kho-muon-doi-tuong-khong-duoc-giu` | F01 · P1 | Mở | 2 → 3. Alternates, shared/reference, gitfile, commondir, bare, bắc cầu, symlink, promisor, tên chờ/tên gốc và kho nguồn lồng trong worktree. |
| `pham-vi-chot-giu-thu-muc` | F02 · P2 | Mở | 2 → 3. Ba bộ đọc worktree, phân loại chính, khoá, tên Unicode, byte lạ và chốt đủ hạn. |
| `ban-sao-luu-khong-phuc-hoi-du` | F03 · P2 | Mở | 2 → 3. Cờ chỉ mục, mode, nội dung thô, EOL/filter, tệp vắng, gitlink và đọc lại bản dựng. |
| `doi-ten-thu-co-the-ghi-de` | F04 · P2 | Mở | 0 → 1. Chọn tên, hai chiều đổi tên thử, khoảng giữa thử và làm thật, và ghi vào tên gốc tạm xuất hiện. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F05 · P2 | Mở | 2 → 3. Trước khi thử, giữa hai lần đo, trả tên, biên nhận mục đầu/mục sau và lần chạy kế tiếp. |
| `don-ban-sao-luu-do-khong-an-toan` | F06 · P2 | Mở | 0 → 1. Cấp gốc, lỗi trước/sau manifest, lỗi dọn và phạm vi dọn do sở hữu gốc. |
| `xoa-tac-dong-dich-lien-ket` | — | Không tái xuất | 2 → 2. Đã đối chiếu các đường xoá sẵn có với diff. F04 thuộc thao tác đổi tên mới. |
| `nghiem-thu-khong-phu-tung-chot` | — | Không tái xuất | 2 → 2. A1/A2 đạt, các bố trí cần mở rộng gắn với từng finding. |
| `chay-kho-khong-co-bien-ghi-ro` | — | Không tái xuất | 2 → 2. Không rename khi chạy khô. Vẫn có thể đo G4/G5, xem GHI NHẬN. |
| `neo-commit-bi-xoa-cung-clone` | — | Không tái xuất | 2 → 2. Chốt HEAD/ref của B vẫn chạy trước các chốt mới. |

Có 6 lớp mở, 0 P0, 1 P1, 5 P2, 0 P3. Bốn lớp kế thừa tái xuất lần thứ ba theo ADR-0069 Q3/Q4. Điều phối dừng vá để xét lại cách làm và ghi mục sổ mới neo lượt này cho bốn lớp theo Q6. Chưa có chuyển tiếp cùng loại để tính hội tụ, và chưa lớp nào đến lần thứ năm.

## BẢNG SĂN

| Hướng | Bố trí, bằng chứng và việc cần đo |
|---|---|
| 1. Alternates và các mắt xích đường dẫn | T:745–763, A2 a/b/c, 12/12 BAT trên Git 2.43.0, đối chứng SOT. Chạy thêm mắt xích symlink trong thư mục có dấu trỏ tới object store ngoài cây, theo đúng F02 cũ. **CHỜ ĐIỀU PHỐI ĐO** ca mắt xích này qua CLI. |
| 2. Promisor và cách Git đọc object | T:751 chỉ lấy rc và stdout. Dựng hai partial clone chưa checkout giống nhau, dùng một clone cho đối chứng đọc blob và clone kia để thử lúc nguồn vắng, tránh hydrate trước khi thử. So cả rc/stdout của `count-objects`, đọc đúng blob thiếu và khả năng checkout. Có đối chứng local hardlink clone hoặc clone độc lập đã đủ object. **CHỜ ĐIỀU PHỐI ĐO**. |
| 3. Đủ hạn với tên gốc trống/chiếm | A2 b đạt cả ba nhánh của fixture. Bổ sung nhánh kho mượn tên gốc trong khi tên ấy bị thư mục khác chiếm, và kho inline trong worktree có kho mượn cùng gốc. So trạng thái, tên còn tồn tại và đọc object sau lượt. **CHỜ ĐIỀU PHỐI ĐO** hai bố trí bổ sung. |
| 4. Tính nguyên vẹn của hai tên | T:758–762, 979–988, 1029–1035. Đồng bộ thời điểm ngay sau kiểm đích và trước hoàn tên để tạo thư mục rỗng có inode/metadata đã ghi nhận, hoặc ghi vào cây lúc tên gốc G2 xuất hiện. Kiểm cả bản đối chứng không có tiến trình ghi. **CHỜ ĐIỀU PHỐI ĐO**. |
| 5. Đường lỗi và dấu vết | Gây lỗi lần đọc thứ hai, lỗi hoàn tên OSError và lỗi ngoài OSError ở mục đầu, lỗi chồng lỗi và Ctrl+C sau một mục đã làm. Đọc biên nhận, mã thoát, tên thực trên đĩa ở cả G1/G2/G3. T:755–763, 815–830, 989–991, 1036–1038, 1148–1172. **CHỜ ĐIỀU PHỐI ĐO**. |
| 6. Tệp còn trên đĩa và giữ oan | A2 d đạt hai cờ ẩn, đối chứng tệp vắng và đọc lại lệch. So status thật, status index mới, diff, mode/byte bản dựng và mục cuối cho chmod-only dưới từng cờ, core.fileMode hai giá trị, CRLF checkout chuẩn so với CRLF chỉnh tay, clean/smudge chuẩn và thay đổi quy về cùng blob. Có đối chứng status thật đã có mục khác. **CHỜ ĐIỀU PHỐI ĐO** các biến thể bổ sung. |
| 7. Worktree và tính đơn điệu | A2 e giữ worktree khoá có U+2028 bằng lỗi Git. m12d/m18b đạt. So B/T trên cùng worktree sạch mở khoá đủ hạn, tên có U+2028 trước hậu tố, và tên ngoài UTF-8 trong/ngoài gốc trên Linux. Đối chiếu danh mục, nhánh còn checkout và trạng thái giữ/xoá. **CHỜ ĐIỀU PHỐI ĐO**. |
| 8. Gốc sao lưu và đường dọn | A2 d/m14c cho đường đọc lại lệch. T:643–647, 657–665, 1070 trở đi. Đo lỗi cấp thư mục con, dọn bị từ chối và hai bản sao lưu cùng tên gốc. Ghi cả tên gốc, sự tồn tại của bản đã xác minh và biên nhận. **CHỜ ĐIỀU PHỐI ĐO**. |
| 9. Lệch trạng thái cả lượt | Chạy lại script wp1997 trên B/T. Trong `dung_chung --ap-dung`, B đổi tên nguồn và giữ m tại tên cũ bằng `D8.neo`. T giữ nguồn và đổi tên m. Mã 128 của phép đọc m ở T là phép đọc tại **tên cũ**. Nhánh `head_hong` cả hai rc 3 và có biên nhận. Kiểu này khớp ngoại lệ đặc tả đã ghi cho khác biệt trạng thái cả lượt. |
## BẢNG ĐO

- HEAD đặc tả và SHA-256 tệp lẫn blob tại commit đều khớp. B và T lần lượt đúng `a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43` và `7f9cfcbbeb4e38280209a3e2d5d2d5b4b3f16398`.
- A1 tự chạy đạt `A1 DAT 15a2a48f2c13bbc7e4181c8b0188b40ba92bc6b9`. A2 tự chạy song song đạt 14/14 mã 0. Ruff mục F sạch và `git diff --check` mã 0.
- `do-kieu-muon.sh` tự chạy với Git 2.43.0. Cả 12 kiểu ra BAT, đối chứng ra SOT. Cả 13 trả về cùng kết quả sau khi hoàn tên. Hai kiểu log còn mã 0 lúc nguồn vắng là chỉ lịch sử cũ và reference.
- `git diff --numstat` đúng +64/−11 và +148/−7, tổng +212/−18 trên hai tệp.
- Sổ đăng ký B → T, đọc trực tiếp từ hai cây: `CA` 120 → 125, `DOT_BIEN` 342 → 355, `TU_KIEM` 15 → 15. Không mục mất hay tên trùng. Năm ca mới và 13 đột biến mới đúng nhóm r1996. Năm đột biến cũ đổi chuỗi, giữ nguyên ca đích, đúng năm tên dòng 144. Toàn bộ TU_KIEM giữ nguyên. Hai thay đổi kỳ vọng ca cũ đúng là m18b và m18c.
- Tự chạy nhóm `r1996_` bằng `do-san/db96.py`: 13/13 GIET. Trong số đo cung cấp, `ca.log` khớp đủ 125 tên, đều rc 0. `ca-moi-tren-B.log` có đủ năm ca đỏ trên mã B. `dot-bien.log` có 60 + 5×59 = 355/355. 15/15 TU_KIEM là kết quả khai ở đặc tả, đã đếm 15 đăng ký nhưng không tự chạy cả bộ.
- Chạy lại script wp1997 trên hai cây với cấu hình Git người dùng được cô lập sau khi môi trường mặc định làm bước tạo commit fixture trả 128. Hai lượt đều hoàn tất 12 tình huống, khớp các trạng thái nghiệp vụ trong log cung cấp. Kết quả `dung_chung` và `head_hong` ở hướng 9.
- A3, selftest `tl.py`, CI Linux và phép đo ở SHA có lease thật đều `not_run` ở lượt này. Mốc sau approve theo ADR-0072. Các số 0,85 giây trên 60 kho và 2,5 giây cho G4 là số người soạn báo, chưa đo lại. Khi kết thúc, thư mục tạm trong sandbox khoảng 32 MiB, dưới trần 1 GB. Cây B, T và đặc tả đều sạch.

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp vì đây là packet mã, không thuộc làn lưu trữ.
2. Bước 2 khớp. Đặc tả khai `windows: required`, diff test cũng thêm dòng dùng `os.name`. Chốt `required` tại đây.
3. Theo thứ tự kết quả M3(a) → (b) → (c), cặp nền/ứng viên và danh sách ca Windows là `not_run` do miễn kế hoạch của chủ kho. Vì (a) không có số đo, không kết luận (b) hay (c) và không ghi xanh. CI Windows, full mutant audit và CI hậu merge cũng `not_run` theo miễn được dẫn ở dòng 35 và hồ sơ giao.
4. M9 áp loại diff Python trong `ops/`. Full mutant audit được miễn là bước riêng với A3 nội bộ Linux. M10 của ADR-0060 đòi dòng khai `dieu_kien_merge: ADR-0060@<oid>`, blob này thiếu nên hiệu lực merge rơi về luật cũ. Phân loại M3 ở trên theo yêu cầu review của lượt này. Ghi và neo lại từng miễn đúng cổng/thủ tục trên SHA ứng viên thực khi có, theo comment chủ kho mà đặc tả dẫn. Hồ sơ offline không chứng minh việc neo lại đã xong.

## NGOÀI RANH GIỚI

- Kho mượn ở ngoài danh sách quan sát như một kho lồng sâu ở gốc không khai, ổ không được quét, hoặc đường kho không thể đọc vì quyền của một người dùng khác. Rủi ro là kho vẫn có thể mất nguồn. Trường hợp khác với kho mượn ngay trong tầm nhìn ở F01.
- Dừng cưỡng bức trong cửa sổ rename và không đổi lại tên nguồn đã bị dời từ trước thuộc giới hạn đã nêu. Đường ghi biên nhận khi có thể bắt lỗi và đường nhận lại ở lượt sau ở F05.
- Tên vượt giới hạn đường dẫn, gh lỗi và tự đo lại gương, lỗi của đích xuất stdout, đo theo lô, lịch, và công cụ bọc thuộc các mục đã tách. Tên chứa byte ngoài UTF-8 trên Linux cần đo thêm. Ca tên Unicode hợp lệ đã có kết quả. Các phát hiện mở không dựa vào đo Windows chưa được đặt lịch.
- Các cấu hình kho tự sửa metadata ngoài Git, hardlink chia sẻ inode đơn thuần và shallow clone có chủ ý cắt lịch sử chưa cho thấy quan hệ mất object do phép đổi tên. Theo dõi thêm ở #2133 nếu có bố trí làm mất khả năng đọc.

## GHI NHẬN

| Mục | Đối chiếu với mã và bằng chứng |
|---|---|
| L1, L2 | B: `xu_ly_git` đổi tên/gỡ sau chốt cũ, `xu_ly_thuong` sao lưu và rmtree mà không hỏi kho khác. Chữ «có dấu hợp lệ» ở L2 còn ngầm cần Issue đóng, các chốt giữ, tuổi, kích thước và trạng thái đọc của lượt. A2 a/b/c đỏ trên B theo log. |
| L3, L4 | B chỉ dùng status để chọn sao lưu trước gỡ clone/worktree, chưa đo bằng index mới và không giữ riêng `modules`. A2 d đỏ trên B và đạt trên T ở trường hợp nội dung và deinit. Vẫn còn sai lệch bảo đảm ở F03. |
| L5, L6 | Phân loại worktree của B dùng splitlines và ca khoá U+2028 đỏ trên B theo log. B để lại bản dở nếu xảy ra lỗi sau khi tạo gốc. T thử dọn ở một phần các đường lỗi, xem F06. |
| G1 | T:976–992, sau các chốt B, dùng đúng tên chờ dự định và ghi `D8.nguon_chung` với tối đa năm tên. A2 a có đối chứng clone không ai mượn vẫn đổi tên. Giới hạn phép so và tính nguyên vẹn của tên ở F01/F04/F05. |
| G2 | T:967–988, probe trước sao lưu và xoá, chọn tên gốc bằng lexists hoặc tên chờ mới. A2 b kiểm cả hai tên và không có bản sao lưu khi giữ. G4/G5 có thể chạy trước phép thử. Không bảo đảm phát hiện kho mượn tên gốc khi tên ấy bị chiếm, và T có thể tạm công bố lại cây ở tên gốc. |
| G3 | T:995–1039, áp phép thử sau chốt dấu/Issue, tuổi, danh sách giữ, kích thước, và trước bản tar. A2 c đạt với bare repo trong thư mục có dấu. Đường dùng chung lớp F01/F04/F05. |
| G4 | T:626–635, 965–975. Status thật rỗng mới thử index mới. Chỉ bỏ dòng ` D `. Ca tệp vắng và sửa byte có cờ ẩn đạt. T vẫn cho chạy G4 ở lượt khô với mục đủ hạn, cũng có thể dừng nếu đọc index mới lỗi. Scope của giá trị so và read-back ở F03. |
| G5 | T:967–970 theo gitdir Git trả về và nhánh `modules`, sau chốt B. A2 d kiểm deinit clone, m18b kiểm linked worktree đủ hạn. Không dò metadata kiểu cũ nằm trong cây, như mục Giới hạn đã khai. |
| G6 | T:657–665 áp cho bản sao lưu Git cả clone và worktree. Thư mục thường đi qua hàm khác. Thất bại dọn và cấp gốc xem F06. |
| G7 | T:784, 949, 1065 dùng `--porcelain -z` và tách NUL. A2 e kiểm lỗi khoá qua Git. Lần gọi đầu nằm trước vòng thay đổi ứng viên nên Git từ chối `-z` sẽ dừng rc 3 trước đổi tên/xoá ứng viên. Tiền đo/gương ở T:774–781 có thể đã đọc hoặc cập nhật. Mốc Git 2.36 chưa đối chứng bằng binary cũ. |
| Giới hạn tầm nhìn và liên kết | T:745–752 lấy mục con trực tiếp của gốc, `--kho` và worktree đã đọc. Liên kết trực tiếp chỉ khiến giữ nguồn nếu đường qua liên kết lộ `.git`/HEAD trước hoặc sau và quan sát đổi. Một liên kết tới thư mục thường không có hai dấu ấy không tự làm ứng viên được giữ. |
| Giới hạn chạy khô và nguồn đã dời | T:973–975, 1025–1027 không chạy rename thử khi khô. `se_lam` đúng cho ứng viên qua các chốt khác. Nguồn đủ hạn đã dời được trả về cùng tên sau khi thử. Bảo đảm giữ nguồn còn phụ thuộc F01. |
| Giới hạn dừng, ghi đồng thời, hoàn tên | T:758–762 có thể để cây ở tên thứ hai khi bị giết đúng lúc. Kết quả chỉ khác khi thay đổi đồng thời ảnh hưởng phần thống kê được so, ví dụ cập nhật ref tới object sẵn có có thể không đổi kết quả. Mất tên/ghi đè và lỗi trả tên ở F04/F05. |
| Giới hạn kho con kiểu cũ | Không có `modules` thì G5 bỏ qua. G4 có thể thấy gitlink đổi nhưng không bảo đảm thấy refs, stash hoặc commit riêng ở Git dir lồng. Phân biệt phát hiện khác HEAD với khả năng sao lưu phục hồi, xem F03. |

Ranh giới (1) nên giữ việc checkout một partial clone qua nguồn cục bộ và việc chạy khi một tiến trình bình thường tạo/ghi ở tên gốc trong diện nghiệm thu. Điều kiện về kho do Git tạo và dùng bình thường bao quát partial clone. Giới hạn về tiến trình ghi đồng thời ở bản hiện tại mô tả giữ oan, còn T có thể dời cây hoặc xoá nội dung ở đường dẫn mà tiến trình kia đang dùng. E4 phù hợp vì thay đổi lệnh xoá thật theo D8 của ADR-0070. D9 về ref là phạm vi khác. Write set không thay thẩm quyền nên E5 không áp. Hồ sơ nguồn cho phép bắt đầu soạn và nêu miễn đo. Duyệt băm đặc tả, cấp lease và duyệt merge cần đúng vai và neo tương ứng.

Kích thước nằm dưới cả ngưỡng ADR-0053 6 tệp/+450 và ngưỡng dự phòng 3 tệp/+300. Kiểm offline thấy OID khai `8ab100793df9831505f495543a74044b91c2c9ab` có blob ADR, cha thứ nhất chưa có blob, và OID nằm trên first-parent của `origin/master` cục bộ ở clone không shallow. Độ mới của ref không xác minh được offline. Không cần nâng trần.
