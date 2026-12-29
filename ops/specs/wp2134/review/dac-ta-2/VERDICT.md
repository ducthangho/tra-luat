verdict: changes_requested
reviewed_sha: 483dcd902bf7da98ba8c51735ed5ef8562650ad3
spec_sha256: 93bf7495de2d36e491dd19a6c327aebfd436eb0e3258fdc3ed9c7833f0b105fc

# WP2134 — rà soát đặc tả lượt 2

HEAD của `cay-kho`, commit cuối của tệp đặc tả, byte trên đĩa và blob trong commit đều khớp. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T mẫu là `4cdafb23fd5027c3f5836417ea4358c8758df168`. Số dòng mã bên dưới chỉ cây T, trừ khi ghi rõ B hay r1. Báo cáo phân biệt phép đo tự chạy, log được giao và dự đoán từ mã cần điều phối đo.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng |
|---|---|---|
| F01 | **VÁ HỜ** | Diff r1→r2 thêm hai probe ở `don_rac.py:691–708`. H29 trong `san5.log:6–14,26–34` xác nhận tám nguồn có phụ thuộc nay được giữ và đối chứng độc lập vẫn được dọn. Tuy nhiên bộ lọc đường tại dòng 701 và ngữ cảnh tính đường tại 694 bỏ sót đường cục bộ hợp lệ; danh sách probe cũng thiếu URL chỉ có trong `.gitmodules` của clone chưa khởi tạo submodule. |
| F02 | **ĐÃ VÁ THẬT** | `don_rac.py:951–959,997–1009` hỏi gitdir bằng byte và giữ `rebase-merge`, `rebase-apply`, `MERGE_AUTOSTASH` trước khi chọn chạy khô hoặc sao lưu. `san5.log:15–18,35–38` phân biệt clone rebase, linked worktree rebase, merge và đối chứng. Tự chạy `m14f` rc 0, có đọc lại đúng blob của cả ba autostash; `m12nc:gitdir_loi` rc 0, xác nhận lỗi riêng ở `D8.index`. |
| F03 | **VÁ HỜ** | G3 và Giới hạn nay công bố rõ việc giữ toàn pha dọn thư mục khi phép quét chung lỗi. `don_rac.py:859–878`, `san.log:116–118` và `m12nc` tự chạy xác nhận cảnh báo với kiểu lỗi được ném ra. Đường nhận gốc quét và đường Git trả lỗi thay vì Python ném lỗi vẫn đi theo hai kết quả khác lời khai. |
| F04 | **ĐÃ VÁ THẬT** | So `ISSUE-2134.md` với r2 dòng 70, nguồn của (a), (b) và (c) nay được ghi đúng. Objective, G4 và Giới hạn mô tả `Path.exists()` là điều kiện chuẩn hoá, còn `os.path.isabs` là điều kiện đưa tên vào tập giữ; mã tại 769–776 và 1147–1148 khớp. Phân biệt đúng tên đầu vào với đường Git tự tìm qua gitfile/hậu tố như H26. |
| F05 | **VÁ HỜ** | A2 đã thêm 13 đột biến với đúng neo/ca đích và bổ sung các nhóm remote, autostash, cảnh báo, khoá sót. Ba ca bắt buộc tự chạy đều rc 0. Hai nhánh tự khai chưa khoá và các ca đối chứng ở F05 vẫn cho phép A2 xanh với hành vi sai. |
| F06 | **VÁ SINH LỖI MỚI** | `san5.log:19–20,39–40` và `m12nc:khoa_sot,khoa_san` phân biệt khoá công cụ ở tên nguyên và khoá tay lý do `giu-tay`. Dòng 807 dùng `.strip()`, nên còn nhận cả lý do khoá tay có thêm khoảng trắng quanh dấu. B từ chối gỡ worktree có khoá tay; r2 có thể mở khoá và gỡ. |

## FINDING

### F01 · P2 · `pham-vi-chot-giu-thu-muc` · Chốt bỏ sót đường Git thực sự dùng và có thể giữ oan một nguồn đã được thay thế

`don_rac.py:691–709,740–763` so câu trả lời Git và cặp tồn tại của các đường trích từ cấu hình. Một clone có object riêng có thể mất fetch/push cục bộ, mất hook đang dùng hoặc mất nguồn khởi tạo submodule trong khi cả sáu câu trả lời và các cặp tồn tại đều bằng nhau. Những bố trí sau dùng tên ASCII, không có mount hay symlink, và cấu hình do lệnh Git ghi. Remote của chính lệnh dọn đứng ngoài ứng viên.

- **Đường tương đối không có dấu chấm đầu.** Kho chính A cũng là kho được quét. Clone ứng viên ở `A/work/nguon` và chạy `git -C A remote add ban-sao work/nguon` (hoặc `remote set-url --push` cho URL push riêng). Git dùng đường từ checkout khi gọi ở A. Dòng 701 bỏ cả giá trị thô lẫn URL hiệu dụng. H29-tuongdoi chỉ dùng `../nguon`. Đây là cách đặt đường tương đối bình thường, thuộc cả năm điều kiện của r2 dù Giới hạn dòng 66 nói chốt bỏ qua nó.
- **Đường `file://` có phần authority cục bộ.** Dùng `git clone file://localhost/<đường-tuyệt-đối>/nguon muon` hoặc đặt URL này bằng `git remote set-url`. Git xử lý `localhost` như nguồn cục bộ; dòng 701 cắt tiền tố thành `localhost/…` rồi bỏ giá trị. Ca `origin_file` chỉ truyền đường rỗng authority có mã hoá phần trăm. Biến thể `file:///C:/…` cũng cần kiểm cách diễn giải ổ đĩa theo Git for Windows, do mã hiện chỉ cắt tiền tố rồi gọi `os.path.isabs`.
- **Đường có dấu chấm nhưng gốc tính của Git khác.** Với kho A thường, cấu hình `git -C A config core.hooksPath ../hook-scripts`, đặt `A/hook-scripts` là clone ứng viên chứa hook `pre-receive` có thể chạy. Hook phía nhận push chạy từ gitdir `A/.git`, nên mở `A/hook-scripts/pre-receive`. Probe của `.git` đo từ `A`, tức đường `A/../hook-scripts`. Ca hook hiện tại dùng đường tuyệt đối và hook phía cây làm việc. Cùng lớp là URL/đường cấu hình được resolve theo nguồn cấu hình thay vì thư mục chung giả định. `include` ra tệp cấu hình dùng chung được chính đặc tả loại khỏi bố trí thường; đây là một thiết lập Git thông dụng, chẳng hạn `git config --local include.path ../work/nguon/team.gitconfig` với tệp dùng chung trong clone khác. Cấu hình được include có thể xuất hiện trong đầu ra probe nếu được nạp thành công. Hook phía nhận push đủ tạo lỗi trong ranh giới hiện hành.
- **URL chỉ nằm trong `.gitmodules`.** Từ clone soạn thảo riêng, thêm submodule với `git -c protocol.file.allow=always submodule add /<gốc-quét>/nguon con`, commit và đưa lên remote độc lập. Tạo clone thường của superproject trong gốc quét và giữ nó bằng `--giu`, chưa chạy `submodule init`. URL chỉ có trong tệp theo dõi `.gitmodules`; chưa có gitdir con hoặc thiết lập con ở cấu hình kho. Hai probe mới không hỏi tệp này. `san5.log:12,32` dùng kho đã chạy `submodule add` tại chỗ, có cấu hình và gitdir con. Với clone chưa khởi tạo, nếu nguồn bị gỡ thì lần `submodule update --init` đầu tiên không thể lấy commit ghim từ URL đó. Cùng lớp là URL submodule tương đối, phải tính theo remote mặc định của superproject.
- **Giữ oan do so đồng thời URL thô và hiệu dụng.** Với clone có object riêng, đặt URL thô của `origin` là đường tuyệt đối tới ứng viên nhưng dùng `git config url.<đường-kho-độc-lập>.insteadOf <đường-ứng-viên>` đổi cả URL sang kho độc lập. `git remote -v` và `ls-remote origin` đều dùng kho độc lập, nhưng đường thô từ `git config --list` vẫn làm phép so khác và T giữ ứng viên. B dọn được. G4 kê phép so trên mọi giá trị có dạng đường, nên đây là hệ quả trực tiếp của phép đo đã khai. Cũng cần đối chứng cấu hình tự đặt cho công cụ khác có giá trị trông giống đường nhưng Git không dùng.

**CHỜ ĐIỀU PHỐI ĐO · H33.** Lặp fixture H29 với năm nhóm trên, giữ clone mượn và làm cũ các ứng viên đã neo. Dùng `ls-remote origin` trước/sau, kiểm URL push qua `remote get-url --push`, quan sát hook trên push tới một nhánh thử của kho thử, và khởi tạo submodule sau lượt trên clone còn nguyên. Với URL submodule làm đối chứng trước lượt, chạy khởi tạo ở clone kiểm riêng để kho đo vẫn chưa khởi tạo. Với ca đổi URL sang kho độc lập, xác nhận nguồn hiệu dụng trước/sau và kiểm chính ứng viên có bị giữ oan không. Dự đoán chắc cao với đường không dấu chấm, clone chưa init, URL thô bị rewrite và phần authority trên Linux. Trường hợp hook cần xác nhận cwd thực của hook, còn biến thể ổ Windows chỉ là đọc mã trong lượt được miễn.

**Vá theo lớp.** Đo đích cục bộ theo quy tắc Git của từng nguồn, dựa trên ngữ cảnh hiệu dụng và kiểu đường thay vì tiền tố chung. Đọc cả khai báo submodule chưa khởi tạo, nhận URL fetch lẫn push sau rewrite, nhận đường cục bộ Git hỗ trợ và phân biệt đầu vào cấu hình thô đã bị thay thế. Khoá bằng thao tác Git thật trước/sau và đối chứng độc lập, không liên hệ remote mạng.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Lỗi đọc có thể bị nuốt hoặc vượt qua đường cảnh báo

G3 và Giới hạn đã mô tả đúng trường hợp lỗi quét chung được ném ra rồi giữ toàn bộ ứng viên tới chốt. `san.log:116–118` xác nhận hai bố trí lỗi quyền kiểu này. Các đường còn lệch với objective, G3–G4 và Giới hạn có hành vi riêng:

- `don_rac.py:695–705` bỏ stderr của Git và chỉ gọi `listdir` cho hai `rev-parse` thành công. Với một clone ở dưới gốc quét nhưng gitdir riêng ở ngoài, mất quyền truy cập đích gitfile có thể làm cả hai `rev-parse` trả lỗi ở cả hai phía, không có `listdir` nào. Với gitdir có quyền liệt kê nhưng tệp `config` bị từ chối đọc, `os.walk` cũng không đọc nội dung tệp đó; probe cấu hình hoặc remote lỗi cùng kiểu ở cả hai phía. So hai kết quả lỗi bằng nhau cho phép báo `da_lam` mà không biết kho kia có cần nguồn đang gỡ hay không. Khi quyền được phục hồi, remote của kho mượn có thể đã biến mất. Đây là đường khác với `i10-gitdir` và `m12nc:liet_ke_loi`, vốn kích hoạt lỗi liệt kê sau khi đã lấy được đường.
- Tại 845–854, `sorted(g.iterdir())` nằm trước `try` từng mục. Một gốc clone đã tồn tại, stat được nhưng không liệt kê được có thể làm dừng cả lệnh và không ghi biên nhận (`main:1179–1189` chỉ bắt `Dung`). B cũng dừng ở bước liệt kê gốc. Phạm vi “không dừng cả lượt” riêng bước nhận từng mục ở G3 là đúng, nhưng lời khai về phản ứng với lỗi liệt kê gốc cần nói rõ cả đường lỗi xảy ra trước `lay_kho`.
- `m12nc:gitdir_muon_loi` cố tình cho `--absolute-git-dir` lỗi ở riêng ứng viên worktree tại 799, rồi xác nhận `z_dat` vẫn được dọn. Điều này đúng với mã. Câu “một gitdir không đọc được” trong objective/G3/Giới hạn cần tách lỗi tìm gitdir của một ứng viên khỏi lỗi đọc kho khi so toàn cục. Nếu cùng lượt có mục `khong_do_duoc/D8.muon` rồi có `loi/D8.muon`, đường 875–878 trả biên nhận rc 4 trước khi in cảnh báo. Đây là ngoại lệ đã có trong cấu trúc G3, cần ghi cùng lời khai cảnh báo ở Giới hạn.

**CHỜ ĐIỀU PHỐI ĐO · H34.** Chạy bằng người dùng không đặc quyền. Dưới gốc quét, đặt clone mượn bên trong một thư mục thường không có marker; tạo nó bằng `git clone --no-local --separate-git-dir <ngoài-gốc>/admin <nguồn> <kho-mượn>`. Ghi kết quả `ls-remote origin` trước, bỏ quyền vào admin trước lượt, sau đó trả quyền và hỏi lại. Biến thể dùng clone với `.git` ở chỗ thường và chặn đọc riêng `.git/config`. Đặt clone đối chứng cùng gốc. Dự đoán chắc cao từ mã về việc không chuyển lỗi probe thành cảnh báo; xác nhận mã trả và kết quả sau khôi phục quyền. Ca riêng dùng hai gốc quét, một gốc có mode cho phép stat nhưng từ chối liệt kê. Dự đoán chắc cao B và T đều dừng trước biên nhận. Lá chắn kiểm thử phải bắt được cả lỗi Git trả mã khác 0 và lỗi Python ném ngoại lệ.

**Vá theo lớp.** Phân biệt mục giả, đường biến mất đúng lúc thử và kho thật bị lỗi đọc. Giữ bằng chứng đường và lỗi của pha so, xử lý lỗi liệt kê gốc qua cùng hợp đồng biên nhận hoặc mô tả lỗi tiền kiểm riêng. Giữ phạm vi cô lập khi biết lỗi chỉ thuộc một ứng viên. Dùng đối chứng xuyên gốc để khoá phạm vi lan truyền.

### F05 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 có thể xanh khi sai ngữ nghĩa đường, cảnh báo hoặc quyền sở hữu khoá

`m12n:1351–1394` có các ca remote trực tiếp, worktree làm nguồn, URL percent-encode, `../`, rewrite tới nguồn và hook tuyệt đối. Chưa có ca đổi URL từ nguồn sang đích độc lập, đường tương đối thông thường không dấu chấm, submodule chưa init hay hook phía nhận push. Hai nhánh `expanduser` và `x + ".git"` chưa có ca/đột biến, như dòng 154 tự ghi. `m12nc:1428–1480` có lỗi liệt kê giả lập và đối chứng phạm vi, nhưng có thể xanh khi một Git probe thật trả lỗi đọc với rc khác 0 mà không được chuyển sang biên nhận. Ca cảnh báo kiểm sự có mặt và, ở `liet_ke_loi`, nội dung đường; có thể xanh khi số mục trong lời cảnh báo sai. Ca khoá kiểm hai chuỗi cách xa nhau `.don-rac-thu` và `giu-tay`, nên không bắt được khoá tay bị nhận nhầm do chuẩn hoá. `m14f:1772–1780` nay thật sự đỏ khi mất các chỉ dấu autostash và kiểm đúng blob ở ba biến thể. A1 có đối chứng âm thật. A3 có thể đỏ do runner và số đếm, nhưng dùng lại bộ ca nên không tự phát hiện khoảng trống ngữ nghĩa.

**Vá theo lớp.** Bổ sung kiểm trước/sau cho H33–H35 và các biến thể được hứa trong G3–G4. Dùng đột biến bỏ từng phép quan sát hiệu dụng với ca đích tương ứng, nhắm cả phép đếm cảnh báo và việc giữ khoá tay sát dấu. Ghi rõ đối chứng nào do bộ thử thực thi và đối chứng nào nằm ở log ngoại tuyến.

### F06 · P2 · `khoi-phuc-ten-tam-khi-do-kho-muon` · Nhận nhầm khoá tay làm khoá của lượt chết

`don_rac.py:806–819` so `Path(k).read_bytes().strip()` với `.don-rac-thu`. Một khoá tay có lý do khác ở byte đầu/cuối, chẳng hạn `git worktree lock --reason ' .don-rac-thu '`, được tái sử dụng như khoá của công cụ. T sau đó tự mở khoá. Nếu worktree sạch, đã neo, đủ tuổi và không có kho mượn, dòng 1015 gỡ nó và ghi `da_lam`; kể cả khi chốt phải giữ vì có phụ thuộc, khoá tay vẫn bị mở tại dòng 817. B từ chối gỡ worktree đang khoá với một lần `--force` (nhánh khoá tay H32 có rc 4). R1 cũng không nhận khoá tay. G4 hứa khoá tay mang nội dung khác vẫn làm lệnh lock lỗi. Nội dung tay trùng byte hoàn toàn với dấu công cụ cũng không có chứng cứ về nguồn tạo từ tệp `locked` đơn lẻ.

**CHỜ ĐIỀU PHỐI ĐO · H35.** Mở rộng H32 bằng `git worktree add --detach` và Git lock với lý do có dấu cách đầu/cuối, tab ở đầu/cuối, dấu công cụ chính xác, cùng lý do tay độc lập. Đọc byte của `locked` trước, rồi đo rc, biên nhận, sự còn của cây và khoá sau lượt; thử thêm một kho mượn để buộc chốt giữ cây. Dự đoán chắc cao khi Git ghi nguyên khoảng trắng trong reason. Dự đoán T mở khoá và dọn đối chứng đủ D8 hoặc giữ cây nhưng mất khoá ở biến thể có kho mượn. B giữ khoá tay.

**Vá theo lớp.** Chỉ nhận khoá có chứng cứ thuộc đúng lượt của công cụ và đúng gitdir. Tránh so bằng chuẩn hoá khoảng trắng tuỳ ý, phân biệt byte kết thúc do Git ghi với byte của lý do và có dấu sở hữu riêng nếu cùng lý do có thể do người dùng đặt. Chỉ mở khoá do công cụ sở hữu sau khi trả tên thành công. Khoá lại cả hai cửa sổ chết, khoá tay và trường hợp giữ do có kho mượn.

## BẢNG LỚP

| `class_slug` | Tình trạng lượt 2 | Số xuất hiện trong wp2134 | Phép kiểm đóng |
|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | Mở · F01 P2 | 4 | H33, đường Git dùng hiệu dụng và đối chứng độc lập. |
| `ban-sao-luu-khong-phuc-hoi-du` | Đóng · F02 lượt 1 | 3 | H30 và `m14f` đọc lại nội dung autostash. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Mở · F03 P2 | 4 | H34, quyền thực, lỗi từ Git, lỗi gốc quét và phạm vi giữ. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | Đóng · F04 lượt 1 | 3 | Issue, mục tiêu, G4 và nhánh chuẩn hoá đồng nhất. |
| `nghiem-thu-khong-phu-tung-chot` | Mở · F05 P3 | 4 | Ca đích và đột biến cho các quan sát còn thiếu. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Mở · F06 P2 | 4 | H35, khoá tay và hai cửa sổ chết có tên đã nguyên. |
| `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone` | Mốc kế thừa, không mở ở lượt 1 hay lượt 2 | 2 mỗi lớp | Mốc kế thừa từ wp2127 theo ADR-0069 Q3. |

## ĐỐI CHIẾU G1–G6 VÀ GIỚI HẠN

1. **G1.** `don_rac.py:897–912` đặt `DELETE=0x10000`, share 7, `OPEN_EXISTING=3`, `OPEN_REPARSE_POINT=0x200000`, lớp 21 và `DWORD(0x13)` cỡ 4. Handle không hợp lệ báo WinError; handle mở được được đóng trong `finally`. Không có lệnh đổi cờ tệp. Việc từ chối thư mục/junction dựa vào Windows khi mở handle không có `FILE_FLAG_BACKUP_SEMANTICS`. `931–948,1014–1019` lặp rmtree theo điều kiện G1 và chỉ dùng đường này cho clone, worktree dùng lệnh Git.
2. **G2.** `655–658,915–948` gọi lstat một lần, nhận symlink/junction; khi đếm bỏ nhánh thư mục có liên kết hoặc lỗi lstat. Chỉ tính `con` ở lỗi quyền đầu tiên thoả nền/kiểu/phạm vi/chưa thử, giữ nguyên lỗi chặn khi vượt giới hạn, và nối lỗi phụ qua `raise ex from phu`. Chưa đo API thật trên Windows theo miễn.
3. **G3.** `721–727,830–878` đúng thứ tự kiểm mục con, loại symlink/junction, khử trùng danh sách ứng viên, từ chối đường sao lưu nằm dưới cây ứng viên trước xử lý, tìm hậu tố tạm ở checkout/gitfile/tổ tiên, dừng ngay sau `loi/D8.muon`. Cảnh báo được gom từ biên nhận sau vòng và pha nhánh cục bộ/gói cũ vẫn có thể chạy. Xem F03 về gốc không liệt kê được, gitdir lỗi và trường hợp kết thúc sớm. Ngoại lệ chủ ý đã khai cho phép giữ toàn bộ phần dọn thư mục khi mất căn cứ so sánh.
4. **G4.** `788–793` giữ byte và xử lý LF/CR theo nền; `1147–1148,766–777` tách điều kiện chuẩn hoá khỏi điều kiện đưa tên tuyệt đối vào tập giữ, theo tối đa 40 bước liên kết và lấy tổ tiên tồn tại gần nhất ở mỗi bước. `665–714,859–867` khử gốc, nhận ba dấu hiệu độc lập, tỉa liên kết, nhớ lần quét cả khi lỗi, hỏi sáu câu với tám worker; bộ lọc `count-objects`, cách phân tích và tồn tại đường, hai probe đường và việc tỉa `objects`/liên kết đúng như thuật toán G4. Độ đầy đủ và trạng thái lỗi thuộc F01, F03. `740–763,780–785,796–827` đúng thứ tự lấy phạm vi cây và admin, loại đúng gitdir gốc, bảo vệ worktree trước đổi tên, đọc bảng mount byte, so đường và kho, trả tên ngược thứ tự. Thử lại tối đa 20 lần khi PermissionError với khoảng cách 0,25 s. Không unlock khi trả tên thất bại; lỗi unlock thành `ChuaTraTen`. Nhận dạng khoá tại F06.
5. **G5.** `535–544,951–959,993–1013` dùng `ls-files -z` và `os.fsdecode`, lọc `lexists` trước tính dung lượng, kiểm hai cột status, top-level, trạng thái thao tác dở và cờ index cho cả hai chế độ. `except` bọc `_che_giau`, còn bước lấy status ở ngoài đúng thứ tự đã khai. `606–636,1184–1188` ghi danh sách qua surrogateescape và tệp biên nhận qua backslashreplace; stdout dùng replace tại 55–59. H30 và ca tự chạy xác nhận nội dung autostash nguyên vẹn.
6. **G6.** `don_rac_test.py:1351–1480,1770–1781,2332–2373` khớp biến thể 25+15+3, 14+3, 29+1, 10+2 và các nhóm `chi_doc_*`, `theo_*`, `quet_*`. Trong 25 kiểu của m12n, thao tác hook thật chỉ được gọi trên POSIX như đặc tả nêu. Mười ba đột biến mới từ r1 cùng đúng 123 ID của A2, đọc từ danh sách và log. So B thêm 120 ID, đổi ba tuple `lon_bo_ignored`, `goi_bo_ignored`, `theo_symlink`. Phần G6 mô tả những phép kiểm hiện có; giới hạn bao phủ ở F05.

Giới hạn sao lưu khớp `tep_trong`, `so_cay`, `sao_luu_git`, `sao_luu_thuong` tại 522–527, 570–585, 607–652. Gói kiểm lại nội dung tệp thường và đích symlink. Thư mục rỗng, metadata, tệp đặc biệt, nội dung Git không biểu hiện trong cây/index và dữ liệu quản trị Git còn lại nằm trong giới hạn đã khai. Ví dụ commit chỉ còn trong reflog sau reset không có trong gói hay biên nhận; đây là dữ liệu quản trị đã nêu, khác với autostash chứa bản sửa chưa commit đã được giữ. Nếu đã vào nhánh sao lưu và bản dựng sparse khác cây, `so_cay` làm nhánh đó ghi lỗi và giữ. Phạm vi Linux là bảng mount của namespace hiện tại; chạy khô và dọn gói cũ không qua chốt. `boc.py:32–55,164–210` và `san.log:119–122` xác nhận bộ bọc có nhánh riêng, trong đó phần sót `.dang-xoa-*` không qua chốt gọi thẳng. Phần này đã giao #1997.

## NGOÀI RANH GIỚI

| Bố trí | Kết quả nền và ứng viên |
|---|---|
| N1 / H26 · Đối số `--remote` ngoài ứng viên nhưng Git dùng gitfile, symlink hoặc hậu tố `.git` dẫn vào ứng viên | `san4.log:2–5,21–24` thấy remote mất ở cả B và T, đối chứng độc lập vẫn dùng được. Khác URL trong cấu hình của kho mượn ở F01. |
| N2 / H26b · Dòng đường giữ có dấu cách cuối hoặc U+2028 | `san4.log:6–8,25–27` thấy B và T cùng bỏ sót hai tên; T giữ đường tên thường. `doc_giu` vẫn dùng splitlines/strip. |
| N3 / H27 · Worktree có FF hoặc LF trong tên | `san4.log:12–13,31–32` cho rc 3, thiếu biên nhận, các ứng viên còn nguyên ở B/T. Cùng đường đọc porcelain cũ. |
| N4 / H27 · Nhánh hay tag có U+2028 | `san4.log:9–11,28–30` cho rc 1, thiếu biên nhận ở B/T. Khi lỗi chỉ ở nhánh cục bộ của kho chính, có thể đã dọn; khi lỗi ở nhánh/tag remote, dừng trước dọn. |
| Bộ bọc dọn phần sót `.dang-xoa-*` | `san.log:120,122` ghi kho mượn 0→128, cùng kết quả trên B/r1 theo ghi chú giao. Thuộc #1997. |

## BẢNG SĂN

| Hướng | Bằng chứng |
|---|---|
| Đối tượng mượn theo alternate trực tiếp, relative, bắc cầu, pack, hardlink | `don_rac.py:695–698`; `san.log:1–10,95–105`; m12n tự chạy. Hardlink riêng không phụ thuộc inode nguồn sau unlink, nhưng URL origin của clone đó vẫn cần nguồn, thể hiện ở `san5.log:8,28`. |
| Remote fetch/push, đường hook, rewrite và submodule chưa init | `san5.log:6–14,26–34`, `don_rac.py:694–708`; H33 **CHỜ ĐIỀU PHỐI ĐO**. |
| Kho lồng, kho bare, gitfile, common dir và admin worktree | `kho_git` và `_chot_muon:677–688,798–805`, `san.log:6–10,18–21,32–38,98–105`, H28 trong `san4.log:33–38`. |
| Ref, HEAD, index REUC, hook và symlink thuộc chính đích | `don_rac.py:703–708,761–763`; `san.log:11–17,22–27,39–40`; m12n tự chạy. `h09-lan-sau`, `i11-cha`, `j16` đã có git=128 từ trước. |
| Mount, chiều vào/ra và đường đối số cần giữ kể cả symlink treo | `don_rac.py:743–744,766–785`; `san.log:43–63,74–81` và `san4.log:21–27`. Với `k23-ra`, kiểm trước umount còn đọc được đối tượng, nên rc 128 sau umount không phải do công cụ gỡ. |
| Dữ liệu trong index, sparse, tên byte và autostash ngoài cây | `san.log:64–72,82–89`; `san5.log:15–18,35–38`; m14f tự chạy có đọc lại blob, đối chứng staged/cây và phục hồi gói. |
| Giới hạn thiệt hại khi không đọc được và lỗi tiền kiểm | `don_rac.py:690–709,845–878,1179–1189`; `san.log:116–118`; m12nc. H34 **CHỜ ĐIỀU PHỐI ĐO**. |
| Trả tên dở, khóa sót, khoá tay, xử lý sau lỗi mở khoá | `san.log:28–29,106–115`; `san5.log:19–20,39–40`; m12nc và đột biến khoá sót tự chạy. H35 **CHỜ ĐIỀU PHỐI ĐO**. |
| Tên lạ, phân cách Unicode và biên nhận | `san4.log:6–19,25–38`; các tình huống N2–N4 giữ phân loại ngoài ranh giới, H28 kiểm cả tên byte thật và đối chứng gần giống. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Nhân thân hiện vật | Kiểm HEAD, commit cuối và blob đặc tả, SHA-256 tệp trên đĩa. A1 đối chiếu SHA-256 bản vá `ec13e294de4da3bf25d5868e7623a748fbe08cbb9726049a00264bf287157052` và mode/blob ở B và T. |
| A1 · chạy lại dương/âm | `bash a1.sh` với đường tuyệt đối và B, T cố định cho `A1 DAT c4eddc2a7c6368b04e53b6323dd62ae2072d057d`. Truyền B ở vị trí T cho `A1 DO` với cây B `028e8ad33afc3cb51083195d6018aeb831ffbd6f` và cây đích `c4eddc2a7c6368b04e53b6323dd62ae2072d057d`. Nhánh DO trả rc 0 theo thiết kế; tiêu chí đọc dòng kết quả. A1 tự bỏ TMPDIR bằng `env -i`; đã chạy lại cả cặp với `mktemp` qua PATH ghi vào `tmp` của sandbox, dùng nguyên a1.sh, mục tạm 6 MiB. |
| A2 · tự chạy song song tại `cay-T` | `python3 -B ops/don_rac_test.py --mot-ca` cho `m12n_giu_kho_dang_cho_muon`, `m12nc_loi_va_khoi_phuc`, `m14f_giu_noi_dung_chi_index_co` đều rc 0. Chạy thêm `m12nb_chinh_no_ten_gan_va_thuong` rc 0. Ca `ci1_mau_dang_ky_duong_va_am` chạy bằng Python tuyệt đối với PATH không có Git, rc 0. |
| A2 · log điều phối | `ca.log` ghi 35 ca đạt ở mức tổng số; phép kiểm ci1 với PATH thiếu Git đã được chạy riêng tại T. `dot-bien.log` có 123 ID khác nhau đều `GIET`, khớp chính xác danh sách A2, cuối log ghi 2906 giây. Đếm tĩnh xác nhận neo đúng một lần, ca đích có đăng ký, 83+18+2+15+5 ID. |
| A2 · mẫu đột biến và lint | Tự chạy ba ID `index_bo_rebase_merge`, `muon_nuot_canh_bao`, `muon_bo_khoa_sot` qua runner của T, đều `GIET` đúng ca đích. `git diff --check B T` rc 0. Ruff cục bộ 0.16.9 sạch với `--select F`; `a1.log` cũng ghi Ruff 0.17.8 sạch. |
| A3 · trọn bộ | `not_run` theo ADR-0072. Đếm tĩnh 102 ca, 366 đột biến chính và 7 tự kiểm phân hạng. `TONG: DAT` và `scripts/tl.py --selftest` thuộc lần chạy sau approve trên đúng H. |
| Môi trường | Git 2.43.0, Python 3.13.18, Linux. Các ca H33–H35 chưa dựng trong lượt reviewer, xem dự đoán và cách phân biệt ở finding. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp vì diff nội dung B..T là hai tệp mã, không thuộc làn lưu trữ M8.
2. Bước 2 chốt **required**. Đặc tả ghi `windows: required` và diff có `os.name`, `sys.platform`, `encoding=`, `os.sep`. Dừng phân loại tại đây.
3. M3(a) là `not_run`: chưa có cặp B/T cùng máy, cùng lệnh và danh sách kết quả ID. Chưa sang (b) so tập ca đỏ hay (c) giao quyết định ca đỏ trong write set.
4. Chủ kho đã miễn đo Windows, CI Windows, full_mutant_audit và CI hậu merge theo dữ kiện giao và đặc tả. Khi có SHA H được approve, ghi `owner_waived` trong M8, neo lời miễn vào đúng H, gồm `windows: <H> mien` ở K6 và `full_mutant_audit: <H> mien` ở K7. Trạng thái phép đo vẫn `not_run`.

## GHI NHẬN

- Bản vá đúng hai tệp trong write set, `+298/-23` và `+441/-4`, tổng `+739/-27`. Bản vá wp2100 r5 có 69+239 dòng thêm, khớp 308 dòng trong căn cứ. `nang_tran` đủ bốn trường, trần cũ 6 tệp/+450, trần được chủ kho cấp qua #2134 là 2 tệp/+750, còn 11 dòng thêm. Hai OID của ADR-0053/0055 đều là commit có sẵn. Trần kích thước ghi lại khi cấp lease; các trục Q2 của ADR-0069 tính riêng.
- `ISSUE-2134.md` và dữ kiện giao xác nhận thẩm quyền của chủ kho đối với (a), (b), trần, băm/lease và miễn cổng, còn (c) do điều phối thêm. Bản ngoại tuyến không có metadata readback của từng comment. Write set không đổi chính sách thẩm quyền E5. Theo ADR-0067, cần đánh giá E4 theo hậu quả thực tế của F01 và F06 trước khi duyệt băm/cấp lease. T hiện có đường tự mở khoá tay và gỡ checkout; D9 của ADR-0070 miễn E4 cho thao tác ref theo D5, còn D8 ràng buộc bảo toàn thay đổi chưa commit khi dọn trên máy.
- Đã đối chiếu 13 mốc từ `wp2127-r1.md`, ba biên nhận lớp của wp2127, `wp2127/so-tach.yaml` và biên nhận lượt 1 wp2134. Mọi lớp vào wp2134 ở mốc 2 theo Q3. Sáu lớp lên 3 ở lượt 1, sổ `so-xet-lai-1.yaml` ghi đúng lượt. Bốn lớp mở nay lên 4, cần mục xét lại mới neo đúng lượt này theo Q4/Q6 nếu tiếp tục. Hội tụ lần chuyển tiếp này là 2/6 theo Protocol §12. Chưa có hai chuyển tiếp dưới 50% liên tiếp trong wp2134, chưa có lớp tới lần 5. Hai lượt đặc tả hiện nằm trên hai revision khác nhau.
- Bản ghi `verdict_lop.v1` qua `kiem-verdict --truoc` với biên nhận lượt 1. Hai bản JSON đầu ra đồng nhất theo byte.
- Kết luận `changes_requested`, với ba P2 và một P3 mở, không có P0/P1. Các phép đo mới cần dựng đã được giao rõ dưới nhãn **CHỜ ĐIỀU PHỐI ĐO**.
