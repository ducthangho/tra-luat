---
verdict: changes_requested
reviewed_sha: a4287740b9bc30fc17f936544281fa77e49a407f
spec_sha256: d9a1ac5ebb092e3c8786f988a7b07c7c2004510af8befd16703ebe7becb0b5a6
---

Review đặc tả r2 của `wp2244-p2a`, do OpenAI Codex (họ GPT) thực hiện qua API và shell cục bộ. Số dòng mã dưới đây thuộc T mẫu, trừ chỗ ghi B. Commit đặc tả, SHA-256 của tệp và SHA-256 của blob tại commit đã được đối chiếu. A1 xác nhận cây T mẫu `4386d011369c22caa55ba7677dc65f3f86068272` từ đúng B và bản vá.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Điểm | Nhãn | Bằng chứng tự đọc hoặc tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | Wrapper 192–200, 222–229, 243–245 sửa gốc mặc định vắng/alias và chặn gói chứa gốc. f/j đạt trên T. Mô tả phạm vi của chốt tên, thứ tự và va chạm với clone tại đặc tả 259–263 vẫn sai. |
| F02 | **VÁ HỜ** | Wrapper 177–190, 231–236 chặn trước việc xoá thật cả khi status rỗng. h đạt sáu ca che và ba đối chứng. So tên ở index ngoài vẫn bỏ sót phần sửa trong submodule và có thể bỏ phần sửa ẩn ở tên đã xuất hiện trong diff. |
| F03 | **VÁ SINH LỖI MỚI** | Glob xoá của r1 đã bỏ, callback 36–45 giới hạn loại lỗi và thao tác, i đạt. Đường ghi marker mới ở 248–250 có thể theo liên kết hoặc ghi vào inode dùng chung ngoài gói. |
| F04 | **VÁ HỜ** | Tách đúng đường H17 và j đo phục hồi sau mất manifest (241–256). Lượt khô ghi `se_lam` trước khi gọi chốt dành cho gói phải giữ (lõi 1029–1033), trái câu P4 áp chung. |
| F05 | **VÁ HỜ** | f/h/i/j đạt. `cay_du` 2892–2894 nay ghi loại gốc, f có liên kết và đối chứng, h có status rỗng, i kiểm đích, j đi qua H17. Các điều kiện xanh còn hở ở việc xác nhận xoá thật và một số tín hiệu hậu điều kiện. |
| F06 | **ĐÃ VÁ THẬT** | Dòng 307 tách lịch sử một lượt của hai lớp và số lần mang vào là 0, đúng Q3. Dòng 311 đếm `dem-lop-ke-thua` một lần ở lượt 1. |
| G1 | **VÁ HỜ** | h xác nhận che ở index ngoài. Wrapper 185–190 dựng đúng một index tạm, không mở index riêng của submodule. Xem F02. |
| G2 | **VÁ SINH LỖI MỚI** | Wrapper 194 dùng đúng đường dẫn mặc định và j đạt ở hai bố trí alias/vắng. Dùng tập `Path` đã chuẩn hoá làm đầu vào quét nguồn có thể bỏ một gốc tường minh vật lý trên Windows khi hai tên chỉ khác hoa thường. Xem F07. |
| G3 | **VÁ HỜ** | Callback 38–45, test 3151–3164 giữ cờ hardlink trên nhánh unlink giả Windows. Chốt `islink` không nhận diện junction và callback dùng đường dẫn để đổi thuộc tính. Xem F03. |
| G4 | **VÁ SINH LỖI MỚI** | j xác nhận gói ở đúng tên và lượt hai gỡ hết. Ghi lại marker có thể sửa đích ngoài gói. Lượt khô bỏ qua phân loại gói phải giữ. Xem F03/F04. |

## FINDING

### F02 · P1 · `ban-sao-luu-khong-phuc-hoi-du` · Ranh giới (2), (4)

**G1 ở đặc tả 250–255 hứa giữ phần sửa bị che.** Ở ứng viên Git đến hạn, lõi 774 truyền `p_goc`, là đối số thứ sáu trong `con` của wrapper. Wrapper 231–236 chạy phép so trước khi lõi chọn giữa khô/thật, trước `status`, sao lưu và cả hai lối gỡ (lõi 693–701, 924–943). Thuộc tính này đúng cho clone và worktree tới bước ấy. Các chốt ở lõi 763–779 hoặc wrapper 219–230 có thể quyết định sớm hơn. `cay_git_dung` sai thì lõi 887–889 trả `khong_do_duoc`. Lỗi Git trong `ds` làm dừng mã 3, kể cả lỗi `ls-files`; đường tới hạn ở 774 không nằm trong catch 781–787.

- **Index bên trong submodule.** Wrapper 184–188 bắt Git kiểm gitlink kể cả khi kho ngoài đặt ignore, nhưng chỉ dựng index của kho ngoài. Khi gitlink vẫn ở đúng commit và một tệp bên trong submodule bị `assume-unchanged`, `skip-worktree` hoặc stat cache của *chính submodule* che, việc kiểm trạng thái của submodule vẫn dựa vào index đó. Nếu cả hai status rỗng và không còn điều kiện giữ nào, lõi 924–939 bỏ sao lưu rồi gỡ clone, mất byte sửa. Cùng vấn đề ở cấp submodule lồng sâu. Cấu hình ignore của gitlink thường được chặn bởi `--ignore-submodules=none` khi Git thật sự thấy trạng thái bẩn. Điều này chưa bảo đảm các index ở dưới gitlink được soi.
- **Một tên vừa có phần sửa hiện, vừa có phần sửa ẩn.** Ở 188 phép trừ chỉ so tên. Ví dụ trên POSIX, stage nội dung mới của một tệp thường, đánh dấu `assume-unchanged` rồi đổi bit thực thi của tệp làm việc, giữ nguyên byte đã stage. Diff thật vẫn kể tên do nội dung staged, diff tạm cũng kể tên và phép trừ bỏ tên đó. Bản vá sao lưu mang nội dung staged; đọc lại ở lõi 608–623 kiểm loại symlink và byte, bỏ mode. Xoá làm mất bit thực thi chỉnh ở cây làm việc. Nếu sự khác biệt ẩn là byte, đường sao lưu đầy đủ thường phát hiện ở `so_cay` và giữ dưới trạng thái `loi`; đây vẫn là trường hợp không nhận được mã `may.sua_bi_che`. Với `skip-worktree` vắng, dòng 190 loại tên theo cờ và sự vắng, không chứng minh index thật không có nội dung riêng. Phần chỉ còn ở index là giới hạn của sao lưu nền.
- **Đối chứng và phạm vi câu 255.** h đo sạch, vắng có cờ skip thủ công, add mới và rename đã add. Tắt phát hiện rename cho cả hai phép so giúp đồng nhất tên nguồn/đích. `ls-files` mặc định cho tên tệp khi đọc sparse-index (không truyền `--sparse`); vẫn cần đối chứng sparse-index thật. Checkout submodule sạch ở cùng commit không nên tạo tên khác; ca h chưa đo. Những thay đổi quy về cùng biểu diễn theo EOL, filter và `core.filemode=false` thuộc ngoại lệ 252. Câu “mỗi clone tới hạn bị đọc lại toàn bộ tệp theo dõi” đúng ở mức mô tả ý định của so Git trên các mục HEAD khi tới chốt, không bảo đảm đọc byte ở gitlink, mục vắng hoặc trường hợp chốt trước đã trả.

**Câu đúng:** Phép so dựng mới index kho ngoài, lấy hiệu tập tên giữa hai diff rồi bỏ các mục vắng có cờ skip. Nó nhận ba kiểu che ở các mẫu h, nhưng không xác nhận mọi phần sửa ẩn theo cây, nhất là ở các index con hoặc ngay trên tên đã có trong diff.

**Vá theo lớp:** Kiểm HEAD, index thật và cây theo từng trạng thái thay vì dùng sự có mặt của tên làm chứng cứ đã sao lưu cả thay đổi. Qua gitlink, hoặc xác minh từng checkout và index con theo cùng bất biến, hoặc giữ khi chưa chứng minh có thể bỏ. Ràng buộc bước gỡ với kết quả giữ hoặc bản đọc lại đủ nội dung cần phục hồi, kể cả mode theo nền. Đo các đối chứng sạch, thưa, staged, đổi tên và submodule riêng.

### F01 · P2 · `pham-vi-chot-giu-thu-muc` · Ranh giới (4)

**Đặc tả 259–263 khai quá rộng về tên và va chạm.** T 219–230 áp chốt trên đường đã resolve sau khi lõi 753–779 lọc theo loại, symlink, tên chờ hợp lệ, tuổi của tên chờ và cờ lỗi. `may.lien_ket`, `may.goc_clone` và `may.nguon_chung` có thể thắng `may.phan_sot`. Ngay cả khi không có lỗi đọc, B 197–214 chỉ tự gỡ ứng viên có tiền tố ngay ở tên cuối và tới được nhánh ấy. Clone đủ hạn dưới một thư mục cha mang tiền tố nhưng đã được truyền làm gốc vẫn đi qua luật Git của B; nếu clone nằm trong danh sách giữ, B giữ nó. Câu 263 cũng lặp lại vế sai của lượt trước. Khi chủ máy clone lại dưới tên gốc sau một lần gỡ clone dở, lần xoá tiếp của clone mới dùng hậu tố chờ khác (lõi 704–706, 928–939). `xoa_cay` kiểm đích từ tên **hiện tại** này (T 48–54); phần sót của clone cũ không tự tạo va chạm. Thư mục thường cùng đúng tên nguồn thì có thể va chạm. Biên nhận và dự đoán dọn dựa vào câu hiện tại sẽ sai ở các bố trí này.

**Phạm vi giữ đã sửa:** Với gốc ngoài và gốc trong, cả hai thứ tự danh sách đưa cùng tập gốc vào chốt 222–224. Ứng viên trùng gốc hoặc là tổ tiên bị giữ, kể cả worktree đăng ký; ứng viên con của gốc trong vẫn được xét và gặp chốt tên nếu ở dưới phần sót. T 243–245 dùng phép trùng/tổ tiên với gói H17, kể cả gốc chính là gói. f đo một thứ tự gốc tường minh; j đo gốc nằm trong gói. Gốc mặc định dùng resolve toàn đường và gốc vắng hoặc là tệp được bỏ qua khi quét. Giới hạn riêng của nhận diện Windows ở F07.

**Câu đúng và cách vá:** Viết điều kiện khớp tiền tố, thứ tự trên từng đường ứng viên và phạm vi gói theo đối tượng thực được kiểm. Nói rõ va chạm chỉ xảy ra khi tên đích thực đã có lúc `lexists`, và tách trường hợp thư mục thường khỏi clone/worktree qua lượt đổi tên chờ. Đo chốt tổ tiên/trùng gốc và lý do trong biên nhận trên cả hai thứ tự, tên chờ mới và tên chờ đủ hạn.

### F03 · P1 · `xoa-tac-dong-dich-lien-ket` · Ranh giới (1), (2), (4)

- **P3/P4 và docstring 4–6.** Wrapper 36–45 đã bỏ glob và chỉ retry khi đúng callback và loại lỗi. Đường file Windows gọi helper 808–829 của lõi, mở handle và so lại tên thật; i chứng minh nhánh gọi helper giả và bảo toàn byte/cờ của hardlink ngoài. Nhánh `chmod` ở 38–40 chỉ hỏi `os.path.islink`. Điều đó không chứng minh `duong` là thư mục thường còn nằm trong cây: junction không đồng nghĩa symlink, và đường cha có thể thay giữa callback và `chmod` kể cả khi tên cuối không là symlink. Ví dụ khi do lỗi quyền ở `rmdir` và một thư mục cha được đổi đường dẫn trước khi retry, `chmod` rồi `rmdir` có thể tác động lên thư mục khác. Biến thể cạnh tranh này có tiền lệ trong B. Với junction tĩnh ở các stdlib đã đọc, nhánh thông thường gỡ entry bằng unlink và không duyệt đích; không suy diễn rằng nó mặc nhiên chạy nhánh chmod.
- **Mất dữ liệu mới ở đường ghi marker.** Khi một gói H17 thật lỗi giữa chừng và entry `xoa-do` còn lại, T 249 chấp nhận thư mục đã có, kể cả symlink tới thư mục hoặc junction. T 250 mở marker theo đường dẫn bằng `write_text`. Đích ở ngoài gói có thể bị tạo hoặc bị ghi đè. Một `xoa-do` thật vẫn có cùng nguy cơ nếu marker là symlink lá hoặc tệp hardlink với bản khác; `write_text` mở để cắt nội dung inode cũ, nên tên ngoài gói cũng mất nội dung. B chỉ đổi tên/gỡ và không ghi marker. Chốt `p.resolve()` 243–245 kiểm gốc trước gỡ, không ràng buộc đường marker về sau. Trên NTFS có phân biệt hoa thường, một liên kết gói tới thư mục cùng tên khác hoa thường còn có thể qua phép so `WindowsPath`. Khi stdlib từ chối gỡ gốc liên kết, nhánh 248–250 vẫn ghi qua tên gốc ấy. Các biến thể tồn tại ngay khi cây còn nguyên một phần, không cần giả định đổi tên đồng thời.

**Câu đúng:** T thử lại đúng nhóm lỗi quyền được liệt kê, nhưng chốt loại của nhánh đổi cờ chỉ kiểm symlink tại tên cuối. Khi xoá gói lỗi, T ghi đè một tên marker cố định qua đường dẫn; tên đó chưa được xác minh là mục riêng trong gói.

**Vá theo lớp:** Dùng một kiểm tra ranh giới và danh tính xuyên suốt từ thao tác gỡ đến ghi dấu. Đổi thuộc tính chỉ sau khi xác nhận chính thư mục còn ở trong cây và loại trừ reparse point. Ghi dấu bằng tạo độc quyền trong phần còn lại đã xác minh, hoặc dùng dữ liệu đánh dấu ngoài cây được H17 đọc theo định danh gói. Không mở cắt nội dung tên lá có sẵn. Giữ nguyên đích và inode ngoài cây ở mọi nhánh lỗi.

### F04 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Ranh giới (2), (4)

**P4, dòng 258:** Gói là liên kết, trùng gốc hoặc chứa gốc được hứa ghi `loi` và giữ. H17 ở lõi 1022–1036 tìm cả gói symlink mà đích có manifest, nhưng ở lượt khô nó ghi `se_lam` rồi `continue`, trước điểm duy nhất gọi `xoa_goi`. Gói symlink hoặc gói chứa gốc như fixture j vì vậy được báo sẽ dọn khi khô và báo lỗi khi áp dụng. j gọi H17 đúng entry point, nhưng hai lượt của nhánh này đều có `ap=True`. Người vận hành dùng kết quả khô để chọn gói cần kiểm sẽ nhận kế hoạch sai. Điều này thuộc lỗi phân loại, độc lập với việc ghi marker đi ra ngoài cây ở F03.

**Câu đúng:** Lượt thật phân loại khoảng gốc và gói có liên kết ở callback. Lượt khô báo mọi gói H17 đủ tuổi là `se_lam`. Lỗi giữa chừng khi đã vào gỡ tại chỗ sẽ thử đặt marker, và lần kế tiếp còn thấy gói khi marker hợp lệ. `mkdir`/ghi marker lỗi có thể làm gói mất dấu, như ngoại lệ đã khai. Nếu ghi lỗi, lõi 1036 ghi lỗi của bước ghi, còn lỗi gỡ ban đầu chỉ nằm trong chuỗi exception.

**Vá theo lớp:** Chạy cùng phân loại đủ điều kiện ở cả hai chế độ trước khi ghi kế hoạch hoặc gọi gỡ, giữ hành vi khô chỉ đọc. Giữ bằng chứng của cả lỗi gỡ và lỗi ghi dấu. Xác nhận lần chạy kế tiếp với gói lồng, marker cũ bị mất và lỗi còn lặp.

### F05 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ranh giới (4), (5)

| Câu trong bảng P6 | Tín hiệu thật và trường hợp có thể xanh sai |
|---|---|
| f (270), ba ảnh, đối chứng bị xoá, clone độc lập đổi đúng tên | 3065–3075 tạo gỡ dở và kiểm tên cũ vắng, `.git` còn và `a` mất; 3076–3091 kiểm cả loại gốc, liên kết thật, đủ năm cặp trạng thái/mã và ba ảnh. 3094–3096 so tên clone dựa trên biên nhận, đúng trạng thái và ảnh. 3092–3093 chỉ kiểm `doi` biến mất ở tên cũ. Nếu helper chỉ đổi tên `doi-chung` sang tên tạm và trả thành công, ca vẫn có thể xanh dù đối chứng chưa bị gỡ. |
| h (271), sáu mẫu che và ba đối chứng bị xoá | 3105–3126 dựng đúng ba kiểu, mỗi kiểu có/không có tệp chưa theo dõi, và đo điều kiện status/diff. 3127–3133 đòi đúng mã giữ và giữ ảnh ở cả hai chế độ. Nhánh xanh 3130–3131 chỉ kiểm `da_lam` và tên nguồn vắng; đổi tên cả ba cây sang `.dang-xoa-*` rồi trả thành công vẫn có thể xanh. 3134–3135 kiểm đúng dấu nội dung add và rename trong `diff.patch`, đủ cho câu về sự hiện diện, không tự xác nhận phục hồi index thật. |
| i (272), đổi tên lỗi không có đích và gỡ bảo toàn hardlink | 3146–3149 đo exception và ảnh; lần đầu `not sot.exists()` vẫn đúng với đích là symlink hỏng, dù bảng nói không có đích. 3151–3164 đo callback giả với lỗi đĩa/quyền, giữ mode và byte ngoài, gỡ cả hai tên đã biết khi thành công. Đối chứng B lỗi chữ ký đúng như A2 khai. |
| j (273), H17 hai lượt và gốc mặc định | 3174–3190 đo đúng lỗi sau mất manifest, thành công và gói mất chỉ ở lượt kế, đồng thời đo trạng thái của hai gói giữ và ảnh gốc/đích. 3191–3202 đo `se_lam/D8.doi_ten` khi work mặc định là symlink, và xác nhận worktree vẫn tới được chốt khi work vắng. Không có nhánh bảng j nào chỉ xác nhận rc. Bố trí chưa nói rằng nó thử nguồn dùng chung ở gốc mặc định, gói trùng gốc hoặc lượt khô của H17. |

**Câu đúng:** f/h đo thành công theo biên nhận và vắng ở đường dẫn ban đầu, còn i dùng phép tồn tại theo đích ở nhánh rename lỗi. Tín hiệu hiện tại chưa đủ để khẳng định cây đối chứng đã gỡ hết hay tên đích hoàn toàn vắng.

**Vá theo lớp:** Kiểm trạng thái của cây dưới toàn bộ các tên mà từng thao tác có thể để lại, kể cả tên tạm, và kiểm sự vắng của entry bằng phép không theo symlink. Tách tín hiệu gỡ thật khỏi tín hiệu biên nhận và đổi tên. Dùng một đột biến chỉ đổi tên rồi trả về để xác nhận phép đo gỡ thất bại đúng lý do.

### F07 · P2 · `kho-muon-doi-tuong-khong-duoc-giu` · Ranh giới (1), (4)

**Dòng 256 mô tả quét nguồn dùng chung theo các gốc của `lenh_may`.** Lõi 740 giữ một danh sách các gốc đã resolve, B 171–182 quét từng gốc tường minh trong danh sách gốc của argv. T 192–200 chuyển thành tập `Path` trước khi quét. Trên Windows, so sánh và băm `Path` gộp các chuỗi chỉ khác hoa thường, cả khi thư mục cha trên đĩa có bật phân biệt hoa thường và hai gốc là hai thư mục khác nhau. Đặt một kho mượn trong gốc bị gộp, với Gitfile hoặc alternates trỏ vào một clone đủ điều kiện trong gốc được quét. Lõi vẫn xét cả hai gốc, nhưng T có thể bỏ chứng cứ mượn rồi gỡ clone nguồn. B với hai gốc tường minh đã quét kho mượn đó. Hậu quả là kho mượn mất khả năng đọc đối tượng, kể cả đối tượng riêng không có ở các ref máy chủ. Đây là đường suy từ mã và quy tắc so `Path`; cặp bố trí trên NTFS cần đo.

**Câu đúng và cách vá:** T quét mỗi phần tử của tập `Path`, một tập có thể nhỏ hơn danh sách gốc của lõi. Giữ danh sách gốc khi quét hoặc khử trùng theo danh tính hệ thống tệp đã xác minh, rồi bao phủ cả Gitfile, alternates của kho thường và kho bare. Kiểm hai thứ tự gốc, borrower/source ở cả hai phía, đường 8.3 trỏ cùng thư mục, và hai thư mục vật lý chỉ khác hoa thường.

## BẢNG LỚP

Cột lần đếm ghi số mang vào packet → sau `dac_ta/1` → sau `dac_ta/2`. Đếm một lần mỗi lớp mỗi lượt có finding và kết luận khác approve. Tôi đọc các JSON của wp1901/wp1995/wp1996/wp1997/wp2244/wp2244-p2 và bảng lớp tích luỹ wp2244-p2 lượt 3. Mười lớp mang vào hai lần có đủ ít nhất hai lần ở chuỗi tiền nhiệm. Hai lớp có lịch sử đúng một lần nằm trong wp2244-p2, nên vào 0 theo Q3.

| `class_slug` | ID và trạng thái | Lần đếm | Điều kiện đóng hoặc bằng chứng quét |
|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | F01 · P2 mở | 2 → 3 → 4 | Khớp phạm vi và ưu tiên chốt với mọi loại ứng viên, tên chờ và đường gỡ. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 · P1 mở | 2 → 3 → 4 | Phát hiện sửa ẩn ở tên trùng trong diff và ở cả index/Gitlink con, hoặc giữ khi chưa chứng minh phục hồi. |
| `xoa-tac-dong-dich-lien-ket` | F03 · P1 mở | 2 → 3 → 4 | Xác minh ranh giới cây cho xoá, đổi cờ và ghi dấu; đích link và inode ngoài còn nguyên. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F04 · P2 mở | 2 → 3 → 4 | Quyết định cùng phạm vi khi khô và thật, phân biệt lỗi gỡ/ghi dấu, lần sau nhận gói dở. |
| `nghiem-thu-khong-phu-tung-chot` | F05 · P2 mở | 2 → 3 → 4 | Tín hiệu trực tiếp kiểm cả tên gốc, tên tạm và đích trong các đường đã hứa. |
| `dem-lop-ke-thua` | F06 · đóng | 0 → 1 → 1 | Dòng 307/311 khớp số lần tiền nhiệm và luật chuyển. |
| `kho-muon-doi-tuong-khong-duoc-giu` | F07 · P2 mở, mới trong packet | 2 → 2 → 3 | Quét mọi gốc vật lý và cả hai kiểu nguồn trước xoá. Ca a xác nhận các đường bình thường, NTFS phân biệt hoa thường cần đối chứng. |
| `chay-kho-khong-co-bien-ghi-ro` | Đã quét | 2 → 2 → 2 | f/h kiểm mã và trạng thái khô; lệch quyết định H17 đã gộp theo cơ chế ở F04. |
| `neo-commit-bi-xoa-cung-clone` | Đã quét | 2 → 2 → 2 | Blob lõi giữ nguyên, kiểm ref theo lô của wrapper giữ nguyên, ca d đạt. Phần chưa commit ở F02. |
| `pham-vi-tham-quyen-xoa` | Đã quét | 2 → 2 → 2 | Exact blob, E4, quyền cấp lease và duyệt SHA, hồ sơ triển khai gói sau. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | Đã quét phần liên quan | 2 → 2 → 2 | Wrapper thử lại gương không đổi, ca c đạt. Tệp lịch thuộc gói 2b. |
| `lich-so-ban-chep-khong-chinh-xac` | Ngoài write set | 0 → 0 → 0 | So bản chép nằm ở lịch, không nằm trong hai blob. |
| `so-dem-thay-doi-bang-ca` | Đã quét | 0 → 0 → 0 | Phép đọc bảng B/T khớp toàn bộ thay đổi P6. |

Tỷ lệ đóng lớp là **1/6 ≈ 16,7%**, một chuyển tiếp dưới 50% trong chuỗi đặc tả của packet. F07 là lớp mới ở lượt này và đứng ngoài tử số. Chưa lớp nào đạt lần thứ năm. `so-xet-lai-1.yaml` neo lượt 1 và mang đủ năm slug xuất hiện lần thứ ba ở lượt ấy. Việc đăng trước lượt này là thông tin giao việc. Theo Q4/Q6, trước khi tiếp tục vòng vá cần mục sổ mới neo `dac_ta/2` cho sáu lớp mở trong bảng. Mục sổ của lượt 1 không thể dùng lại.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng đọc hoặc đã đo | Bố trí cần đo tiếp |
|---|---|---|
| 1. Hiện vật đóng băng | Hai cách lấy SHA-256 đặc tả khớp. SHA-256 patch và hai blob B/T khớp; khối diff nhúng bằng `khac-boc.diff`. A1 thấy cây T và đối chứng đổi T thành B đỏ. | **CHỜ ĐIỀU PHỐI ĐO** trên T được cấp lease. Với B thay thế, kiểm riêng blob lõi mà A1 không neo trực tiếp. |
| 2. G1 ở từng điểm xoá thật | Lõi 774, 886–889, 924–939 và wrapper 231–236. h đạt, h đối chứng B đỏ ngay mẫu assume-unchanged có status rỗng; `doi_ten_hay_go` tách clone và worktree. | **CHỜ ĐIỀU PHỐI ĐO** trên worktree đăng ký đã đến hạn, ba cờ/timing mẫu h ở trong submodule, và trạng thái lồng qua hai gitlink. Đo status, byte sau lượt và biên nhận. |
| 3. G1 và clone sạch | T 177–190 và lõi 608–623, 645–675. h đo sạch/add/rename/skip vắng; bộ đột biến giết cách so có rename và cách miễn cả mục skip đang hiện diện. | **CHỜ ĐIỀU PHỐI ĐO** tên vừa có staged vừa có sửa ẩn, mode đã đổi, `intent-to-add`, staged-only, sparse-index thật, submodule sạch/ignore, file checkout qua EOL/filter và tên byte/LF. |
| 4. Phạm vi gốc và phần sót | Lõi 740–779, T 192–229, 243–245. f xác nhận nhánh gốc bằng ứng viên và gốc nằm dưới ứng viên, j xác nhận gói chứa gốc và mặc định alias/vắng. | **CHỜ ĐIỀU PHỐI ĐO** thứ tự gốc trong→ngoài, worktree tổ tiên, gói trùng chính gốc, clone dùng lại tên gốc và đích va chạm dùng chính tên chờ. |
| 5. Nguồn dùng chung | B 171–184 và T 194–211 khác kiểu tập đầu vào. a đạt; đo trên `PureWindowsPath` được hai tên khác hoa thường bằng nhau và tập có một phần tử. | **CHỜ ĐIỀU PHỐI ĐO** hai gốc NTFS phân biệt hoa thường, đảo thứ tự và chiều mượn; cả Gitfile/alternates/bare. Thêm alias 8.3, default chứa borrower và gốc tường minh vắng. |
| 6. Ranh giới ghi/đổi cờ | T 34–54, 243–251 và lõi 808–829. i đạt với 3.11/3.12/3.13 Linux; đọc nhánh symlink/junction và callback trong ba stdlib. | **CHỜ ĐIỀU PHỐI ĐO** đích gói là junction hoặc khác mỗi hoa thường, marker ở thư mục liên kết, marker lá symlink/hardlink, hardlink read-only thật, lỗi quyền ở scan/rmdir và cha thay giữa các lần gọi. Đo tên, mode và byte bên ngoài. |
| 7. H17 và gói xoá dở | T 239–258 và lõi 1017–1036, j đạt và đỏ với B. Gói giữ trong j chỉ đo lượt thật. | **CHỜ ĐIỀU PHỐI ĐO** dự báo lượt khô cạnh lần áp, lỗi sau mất nhiều manifest, lỗi khi ghi dấu, sau mất quyền thư mục, đường dài ổ đĩa/UNC và lỗi quyền tái diễn. |
| 8. Tín hiệu ca và đột biến | Đọc f/h/i/j từng assertion. 9/9 đạt T, bốn đối chứng B khác 0, 36/36 đột biến theo `phan_hang`. | **CHỜ ĐIỀU PHỐI ĐO** đối chứng chỉ đổi tên rồi báo thành công, đích symlink hỏng sau rename lỗi; gom đầy đủ ảnh tên còn lại và biên nhận. |
| 9. Kích thước, quyền và lớp | Diff chỉ hai tệp +253/−55, classifier `sensitive`, CI chọn bộ do có chính tệp test. JSON lớp tiền nhiệm, bản sổ lượt 1 và dòng khai ADR đã đọc. | **CHỜ ĐIỀU PHỐI ĐO** readback quyền duyệt băm, lease #2251 và gói này, comment sổ lượt mới, miễn đúng mốc trên ứng viên thật. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python mặc định 3.13.18. `TMPDIR="$PWD/tmp"` đặt từ sandbox trước khi chạy. A1 tự dùng `env -i`, nên tạo hai clone dùng chung object dưới `/tmp`, khoảng 3,1 MiB mỗi clone. `tmp` cuối lượt khoảng 56 KiB. Phần tạo ra cho review dưới 1 GB.

| Phép đo | Kết quả |
|---|---|
| HEAD đặc tả, SHA-256 tệp và blob ở HEAD | **passed**, rc 0. HEAD `a4287740b9bc30fc17f936544281fa77e49a407f`, tree `85307eb88dd6345f309da7bdb17ffcf76e0ff584`, SHA-256 ở đầu verdict. |
| B/T và patch | **passed**, B `2e5ea7466308d8ad7d2eed9e034ec473a4ffcf54`, tree `4023de20b6aec8e422f36bfe6e06a1eaeb8e351d`. T mẫu `1a21c672def05e144a33a5fcaa3f1a314b04c626` là con trực tiếp của B. Patch SHA-256 `b10dba9467b9b8de866332e12a527011d5e4d79b8fa9512a00397328cf688c20`. Blob lõi B/T cùng `2583802d1ca5891f94890b302071bc61483c93ee`, mode `100644`. |
| `bash a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối | **passed**, rc 0, `A1 DAT 4386d011369c22caa55ba7677dc65f3f86068272`. Đột biến dùng B làm T in `A1 DO`, rc 0 như thiết kế. Điều kiện theo đầu ra, đọc A1 9–12. |
| `python3 -B ops/don_rac_test.py --mot-ca <ca>` ở T, song song | **passed**. Mỗi ca rc 0: `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244c_doc_github_va_guong`, `r2244d_cung_quyet_dinh_voi_cong_cu`, `r2244e_sao_luu_va_go`, `r2244f_phan_sot_thi_giu`, `r2244h_khong_mat_phan_sua_bi_che`, `r2244i_go_khong_dung_ngoai_cay`, `r2244j_goi_sao_luu_cu_va_goc_mac_dinh`. |
| Cùng lệnh ở T, `DON_RAC_BOC` trỏ `do-san/boc-B.py` | **passed** theo đối chứng; bản wrapper so byte với B rc 0. f rc 3 `DO` ở khô, h rc 3 `DO` ở mẫu assume-unchanged, i rc 4 `HONG:TypeError` vì chữ ký, j rc 3 `DO` ở lượt gói lỗi. Khớp `do-san/a2.log`. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` trong T | **passed**, rc 0, `36 / 36`, vắng `XAU`. Hàm 3734–3762 chạy mẫu gốc trước, `phan_hang` 3722–3727 chỉ chấp nhận tín hiệu đỏ đúng ca. |
| `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` và `git diff --check B T` | **passed**, cả hai rc 0. Ruff in `All checks passed!`. |
| Bảng đăng ký B/T qua nạp mô-đun, không chạy bộ | **passed**. CA 125→129, thêm f/h/i/j, giữ thứ tự cũ. DOT_BIEN 362→378, riêng `r2244_` 20→36, thêm đúng 18, bỏ hai ID P6, chỉ sửa tuple `r2244_go_khong_doi_ten`, chỉ dời tuple `r2244_sua_khong_luu`. 36 neo mới/giữ đều xuất hiện đúng một lần ở T. TU_KIEM 15→15, các tuple khớp. A3 có đúng các mẫu số; đầu ra của tự kiểm khi đạt là `TU KIEM PHAN HANG: DAT (15 dot bien)`. |
| Ca i bổ sung với `/usr/bin/python3.11`, `/usr/bin/python3.12` trên Linux | **passed**, lần lượt 3.11.18 và 3.12.3, mỗi lệnh rc 0. Ca i trong A2 chạy 3.13.18. |
| A3, Windows native, CI Windows, full mutant audit, CI hậu merge | **not_run**. A3 thuộc sau approve trên T thật. Các phép Windows/audit/CI hậu merge được miễn ở kế hoạch theo hồ sơ. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp vì write set là hai tệp mã ở làn thường.
2. Bước 2 khớp ngay ở khai báo `windows: required` và dòng mã có `os.name` hoặc `encoding=`. Kết quả **required**, dừng phân loại ở bước 2. Classifier cục bộ trả `required`. M9 trả `True` vì có tệp Python trong `ops/`.
3. M3(a) **not_run, miễn ở cấp kế hoạch**. Chưa có cặp B/T trên cùng máy với tập ID nên M3(b) và (c) chưa có dữ liệu. CI Windows và full mutant audit cũng **not_run, miễn ở cấp kế hoạch**. Miễn trừ neo đúng SHA/mốc của ứng viên thật là việc riêng theo M3/M9 và quyền miễn của chủ kho; đặc tả 50 đã ghi sẽ neo lại.
4. Đọc ba bộ stdlib cài cục bộ. Python 3.11 chuyển tuple `exc_info` vào `onerror`; 3.12 và 3.13 chuyển exception vào `onexc`. T 36–45 nhận cả hai, trả nguyên lỗi đọc/quét và lỗi ngoài hai nhánh đã định. Trên nhánh Windows của các bộ đọc được, `rmtree` từ chối symlink/junction gốc và không duyệt nội dung junction con. 3.11 dùng reparse tag trong `_rmtree_isdir`, 3.12 dùng `entry.is_junction()`, 3.13 dùng `os.walk(..., followlinks=os._walk_symlinks_as_files)` và loại junction khỏi nhóm thư mục cần vào. Junction con có thể tới `os.unlink`, nơi helper lõi có thể từ chối khi Windows từ chối gỡ junction. 3.13 cũng bỏ qua `FileNotFoundError` ở mục con trong lối đi này. Callback đổi cờ vẫn không tự kiểm tag hoặc danh tính thư mục ở thời điểm thao tác.
5. `Path.resolve` trên Windows đi qua `ntpath.realpath` và `_getfinalpathname`. Đường tồn tại thường ra dạng dài/casing do hệ thống trả. Nhánh non-strict có thể chỉ chuẩn hoá phần mở được rồi nối đuôi còn lại, nên tên còn dạng 8.3 hoặc khác cách viết cần đo riêng khi có lỗi truy cập. Trong H17, tên lá đến từ `iterdir()` và thông thường đã là tên dài; hai cách viết hoa thường của *cùng thư mục* được coi bằng nhau. Cùng quy tắc đó có thể gộp hai thư mục vật lý case-sensitive (F07) hoặc che sự khác biệt của một đích liên kết (F03). Dòng 824 của lõi so tên handle sau `normcase` và bỏ tiền tố dài, không tự biến tên 8.3 của đối số thành tên dài. `dai` chỉ thêm tiền tố dài cho đường không bắt đầu bằng hai dấu gạch ngược, và marker dùng trực tiếp `Path`. Không có đo native cho 8.3, UNC, junction hay helper Windows thực. i đã thay `dai` và helper, nên rc 0 ở ba đời Python chỉ xác nhận phối hợp callback giả trên Linux.

## NGOÀI RANH GIỚI

- Ghi nợ #2133 cho giới hạn B: nguồn dùng chung chỉ quét con trực tiếp, phép `p in n.parents` bỏ trường hợp đích đúng bằng ứng viên, giải mã alternates/Gitfile bằng UTF-8 thay thế và lỗi quét có thể dừng lượt. F07 giới hạn ở gốc mà T bỏ quét thêm do dùng tập.
- Ghi nợ #2133 cho dữ liệu chỉ tồn tại ở index hoặc reflog, tệp chưa theo dõi có tên POSIX không giải mã được, thông tin mode trong bước đọc lại của lõi, quy tắc filter/EOL/filemode đã khai, và khoảng tranh chấp chung giữa đọc và gỡ. F02 giới hạn ở lời hứa chữa G1 và phần sửa cây thực tế vẫn bị che. Thao tác `git worktree remove --force` trong lõi không qua `xoa_cay`; chốt G1 của wrapper vẫn đứng trước đường gọi này.
- Tên dài UNC ở helper nền, thời điểm prune worktree, lịch 2b, chép script/đổi lịch phần 3 và đăng ký wrapper vào bảng phụ thuộc thuộc ngoài write set. i chưa thử helper Windows thật; đặc tả dẫn ca `m14e` ngoài chín ca giao lượt.

## GHI NHẬN

- Ranh giới (3) chỉ bảo vệ phần sót là con trực tiếp của gốc clone. Trong cách dùng bình thường, chủ máy có thể để một cây `.dang-xoa-*` sâu hơn trong thư mục nhóm để kiểm sau. Nếu nhóm đủ điều kiện gỡ và lịch không còn truyền gốc bên trong, cả phần sót có thể đi theo nhóm. Bản sao của thư mục thường không mang thư mục rỗng và không đối chiếu metadata cấp thư mục, nên ảnh cây phục hồi cũng có thể thiếu cấu trúc. Cần đọc lời hứa giữ phần sót cùng giới hạn 263 để thấy hậu quả này.
- Số liệu kích thước khớp 298: wrapper +79/−38, test +174/−17, tổng +253/−55. Dòng ADR-0053 có đúng một lần, blob ADR tồn tại ở OID khai và vắng ở cha thứ nhất, OID nằm trên first-parent `origin/master` cục bộ không shallow. Ref chưa fetch mới do chế độ offline, nên dùng ngưỡng bảo thủ 3 tệp/+300. Diff vẫn trong ngưỡng. Phân loại local `sensitive`; CI selector chọn bộ với cả write set và bỏ nếu chỉ có wrapper, đúng dòng 285.
- E4 phù hợp với hậu quả gỡ dữ liệu thật trên máy theo ADR-0067. D9 của ADR-0070 chỉ miễn E4 cho thao tác ref/tag giới hạn ở D4/D5. Diff không thay cổng thẩm quyền E5. Duyệt băm, cấp lease E4 và duyệt merge neo SHA cần chủ kho. B là merge PR #2256 theo Git. Thẩm quyền soạn, miễn cấp kế hoạch, việc đăng sổ lượt 1, mốc 16-01 và số đo 25 clone/18–91 giây là thông tin từ hồ sơ giao việc/đặc tả. Chưa tự xác minh comment duyệt băm, lease, hạn #2251, log máy thật hay readback miễn neo SHA trong lượt offline.
- Đã so khớp P6, chi tiết A1/A2 và phạm vi A3 theo ADR-0072. Các bản sao B/T/kho sạch qua `git status --porcelain` sau đo. Các bố trí ghi **CHỜ ĐIỀU PHỐI ĐO** là kết luận đọc mã hoặc phép đối chứng còn thiếu số đo, chưa được chạy.

Bản ghi lớp qua `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp2244-p2a/review/verdict_lop/dac_ta-1.json`, rc 0. Hai bản JSON giống từng byte theo `cmp`, rc 0.

KET_LUAN: changes_requested
