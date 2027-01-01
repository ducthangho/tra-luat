verdict: changes_requested
reviewed_sha: e3c5cb020a50316730c7b6885bf66edf79f6a7ee
spec_sha256: 702d7604e68e9266804d04050caf6e69470cdc84ff691c221528fa27344b4af6

# Review đặc tả wp2244-p2e r1

Reviewer `openai_codex`, họ `gpt`, phiên Codex API với shell cục bộ Linux. Đặc tả khớp byte của commit trên. B là `0ebd9fb76bb022c948828cd01e5e3484403f527d` và T mẫu là `41621c12b54d84a8b49cbaa4aa8bffe8ed0d9182`, tree `11f85d1a6e9254be090e24796a247f16cc681a45`. Bản vá khớp SHA-256 và hai cặp blob. A1 in `A1 DAT` với T và `A1 DO` với B, cả hai rc 0. Cổng Python 3.11 của T đạt 112/112.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt đặc tả đầu tiên của wp2244-p2e. Packet p2d dừng cứng ở lượt 3 theo ADR-0069 Q4 và sổ tách cục bộ. Cổng Python 3.11 và các ca A2 đã được chạy lại trong lượt này.

F05 của p2d **đã vá thật**. Phần bản vá bọc ở p2d r3 và p2e r1 trùng từng byte. So trực tiếp blob test `29ddb2eb276f72078f7d3d92b0ebfffcf20aa488` với T cho +4/−3 tại 3160 và 3192–3197. Lượt này tự chạy cổng ra 112/112 và cả chín ca trả rc 0 với Python 3.11. Hai chỗ tạo link gọi `tao_symlink`; helper 1107–1113 đổi WinError 1314 thành `KhongDoDuoc`, runner phân hạng riêng. Nhánh Windows thiếu quyền được xác nhận qua đọc mã. F01/F02 của p2d giữ trạng thái nợ ngoài ranh giới theo dòng 287 của đặc tả. Bản ghi Q5 dùng `doi_chieu: []` vì đây là lượt 1 của packet mới.

## FINDING

### F01 · P2 · `nghiem-thu-khong-phu-tung-chot` · Điều nghiệm thu (4)

Dòng 244 nói `r2244g` xác minh “đúng lỗi ấy được ném ra” với lỗi hỏi loại và lỗi mở thư mục. Tại `ops/don_rac_test.py:3204–3216`, phép thử bắt chung `OSError` rồi chỉ so `nem.args[1]`. Cả hai nhánh đều có thể xanh khi phép duyệt thay lỗi gốc bằng `OSError` mới giữ cùng thông báo, đổi `errno`, hoặc đổi `PermissionError` thành `OSError`. Khi ấy A2 chấp nhận thay đổi làm mất loại và số lỗi của chốt dừng trước xoá. Chẳng hạn, thay `PermissionError(13, "khong mo duoc")` trên đường truyền bằng `OSError(5, "khong mo duoc")` vẫn thoả assert. Đây là phản chứng từ biểu thức kiểm.

Trong hiện vật hiện tại, ca so thông báo của lỗi kiểu `OSError` ở hai nhánh và kiểm nhánh junction không sinh lỗi. Để giữ hợp đồng hiện tại, tạo sẵn hai ngoại lệ riêng, cho stub ném đúng từng đối tượng, rồi kiểm đối tượng trả về từ `loi_cua` là chính ngoại lệ ấy. Thêm đối chứng cho biến thể bọc lại giữ thông báo. Cùng lớp, nếu muốn chứng minh không duyệt vào `.git` gốc thì cần marker bên dưới nó. Cây hiện có ở 3191 chỉ chứa `.git/objects`, nên đoạn 3193 chứng minh bỏ qua tên tại gốc và bỏ qua link ra ngoài, chưa phân biệt được việc lén đi xuống `.git/objects`.

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Điều nghiệm thu (2), (3)

Dòng 219 giới hạn loại thứ hai vào tệp theo dõi còn trên đĩa. `ops/don_rac_may_boc.py:218–222,231–232` chỉ dùng `lstat` để loại đường dẫn vắng. Với clone tới hạn, HEAD và index cùng có tệp thường `a` (hoặc symlink `a`), đánh dấu `skip-worktree` thủ công rồi thay `a` bằng thư mục thường có `a/note.txt`. Dùng clone không bật sparse checkout và để nội dung đủ cũ. Index dựng từ HEAD thấy mục theo dõi `a` bị xoá do thư mục thế chỗ; index cũ có thể che lần xoá. `lstat(a)` lại thành công trên thư mục. Nếu hai diff cho hiệu đó, T gắn `may.sua_bi_che` dù tệp Git theo dõi đã vắng, blob đó còn ở HEAD và `note.txt` đi đường tệp chưa theo dõi. Hai phép thử hiện có cho đường vắng dùng `unlink` (`ops/don_rac_test.py:3095–3096,3237–3240`), nên không phân biệt được thư mục thế chỗ. Hậu quả là một clone đủ điều kiện có thể bị giữ qua mọi lượt, dù còn nguyên dữ liệu cần phục hồi. **CHỜ ĐIỀU PHỐI ĐO** cặp B/T, cả skip-worktree và assume-unchanged, và đọc lại tệp chưa theo dõi trong gói B. Phân tích dựa trên điểm khác nhau giữa kiểu mục Git và kết quả `lstat`; chưa có biên nhận của bố trí này.

Trong hiện vật hiện tại, hiệu hai diff hiện nhận mọi đường dẫn còn mục trên đĩa, kể cả thư mục thay chỗ một tệp theo dõi đã mất. Vá theo lớp bằng cách phân biệt xoá mục theo dõi với sửa nội dung còn ở đường dẫn đó, giữ kiểm tra gitlink riêng, giữ lỗi truy cập theo hướng an toàn và vẫn kiểm bản chỉ còn trong index ở index-2. Bổ sung đối chứng thư mục thế chỗ có dữ liệu chưa theo dõi và ca bản index thực sự khác HEAD.

## ĐỐI CHIẾU CÁC CÂU TRONG ĐẶC TẢ

| Dòng | Đối chiếu |
|---|---|
| 1–28 | Đúng packet, r1/g1, hai tệp đúng write set. Hợp đồng gọi A1/A2 trước review và A3 trên đúng SHA được duyệt. `windows: required` và `full_mutant_audit: required` là phân loại, chủ kho có miễn riêng. |
| 30–39 | Sổ tách cục bộ và verdict p2d xác nhận dừng cứng. P2c đã được gộp trong phạm vi đã giao. B và các blob khớp. So sánh p2d r3 → p2e r1 xác nhận +4/−3. Các mốc chủ kho và số máy là thông tin hồ sơ, chưa đọc lại nguồn ngoài sandbox. |
| 41–209 | Băm bản vá và cây dựng lại đúng. Diff bọc nhúng trùng `khac-boc.diff` và phần tương ứng của bản vá. A1 đo đúng hợp đồng stdout. Việc hàm gỡ đổi tên rồi gỡ cờ chỉ đọc, REST dự phòng GET, retry lệch gương, hỏi ref theo lô, kiểm tuổi và sao lưu nhanh là cơ chế kế thừa từ B. |
| 213–215 | Bọc 261–273 giữ theo thứ tự liên kết, nguồn dùng chung, tên phần sót. B bọc có `a.hong` và thử gỡ phần sót ở áp dụng nếu cờ chưa bật. Lõi 762–789 vẫn quản lý lỗi đọc, và có thể xếp `D8.cho_xoa` hay `D8.doc_loi` trước khi giao ứng viên cho bọc. b/e chạm nhánh bọc cả khi có lỗi ứng viên trước. |
| 216, 223, 225–230 | Bọc 55–70 so tên trước stat, miễn đúng tên gốc theo hai loại Git, bỏ qua việc đi vào link và junction con. Lõi 924–939 gọi trên nhánh tới hạn, trước sao lưu. Thư mục thường đi qua 946–974, chỉ chạy P1 khi tuổi đạt và trước kích thước. Bọc 252–257 dùng `finally`; các đường trả sớm, `Giu` và lỗi I/O đều khôi phục hàm tuổi của bọc. Kho trần, metadata riêng và thứ tự ứng viên là giới hạn đã công bố. |
| 217–222, 231–234 | Bọc 211–236 hợp ba nhóm tên. Gói lưu patch và tar tệp chưa theo dõi; nội dung tracked từ đĩa đi vào patch khi Git thấy, theo lõi 645–675. Hiệu hai diff loại đường dẫn vắng theo `lstat`, xem F02 với thư mục thế chỗ. Giao hai diff bắt staged blob khác đĩa. Các bố trí đã đo giữ byte index thật trong chốt. Tên dùng NUL và các lệnh nhận đường dẫn từ diff được ngăn với revision bằng `--`. Giới hạn rm-cached, chuẩn hoá và reflog nằm trong đặc tả. |
| 235, 237–245 | Số CA/DOT_BIEN khớp. b kiểm sentinel và lỗi trước đó, e kiểm thư mục con của phần sót trong hai lượt. f kiểm biên nhận, đường chọn packet, index worktree ngoài cây và đối chứng xoá. g đo marker, link và junction giả nhưng phép kiểm lỗi yếu hơn câu, xem F01. h đo cờ, mốc giờ, gitlink, worktree, mode và patch của mẫu đổi tên/thêm; có tín hiệu dương và các đối chứng. i đo đủ năm bố trí, assert byte index, ảnh cây và blob ở hai lượt, cùng hunk của mẫu đối chứng. |
| 247–259 | Áp bốn điều nghiệm thu. G2/G3/G4, H17, đường backup `HEAD` mơ hồ và lịch phần 3 là ranh giới đã khai. |
| 261–293 | A1/A2 đã chạy lại, A3 dành cho sau approve. Đối chiếu kích thước, E4/E5, lớp kế thừa và M3 bên dưới. Các số DESKTOP/ASUS chưa được đo thêm. |

## BẢNG LỚP

| `class_slug` | Kết quả và lần xuất hiện |
|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 P2 mở. F05 của p2d đã giải quyết, F01 là biểu hiện khác. Quét b/e/f/g/h/i, tín hiệu đối chứng, đăng ký, đột biến, cú pháp và thiếu quyền symlink. Hai lượt kế thừa → ba. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 P2 mở. Quét hai diff HEAD, giao stage/đĩa, gitlink, index vắng/rỗng, split/sparse, stage xung đột, tên lạ và luồng backup. Hai lượt kế thừa → ba. |
| `pham-vi-chot-giu-thu-muc` | Hai lượt kế thừa. Quét P0, phân loại gốc, miễn metadata, hai chỗ gọi P1, link/junction, thứ tự ứng viên. Các ví dụ ngoài ranh giới ở mục tương ứng. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien`, `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai` | Mỗi lớp giữ hai lượt kế thừa. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan`, `dem-lop-ke-thua`, `lich-so-ban-chep-khong-chinh-xac`, `so-dem-thay-doi-bang-ca` | Mỗi lớp mang vào 0 lần. |

Đếm theo Q3 từ sổ tách, verdict p2d và mục kế thừa của r1. Ba lớp đạt năm lần ở p2d cùng bảy lớp đạt hai lần chuyển thành đúng hai lần mỗi lớp. F08 khi gộp p2c không cộng thêm lượt. F01 và F02 đưa hai lớp lên lần thứ ba. ADR-0069 Q4.2/Q6 yêu cầu mục sổ mới neo lượt này cho các lớp ấy khi đi tiếp. Đây là lượt đầu, chưa có chuyển tiếp để đo hội tụ, hai lớp chưa đến ngưỡng năm của packet này.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng đã đọc hoặc tự chạy | Bố trí còn chờ |
|---|---|---|
| 1. Phần sót, ưu tiên và lỗi trước đó | b kiểm rc 3, mục hỏng, thư mục sau bị dừng và sentinel riêng của phần sót; e kiểm cả khô và áp dụng. T đạt, B đỏ ở b/e. Bọc 265–273 đặt hai chốt ưu tiên trước P0. | **CHỜ ĐIỀU PHỐI ĐO** phần sót thật có hậu tố chờ xoá và mất một phần `.git`, có lỗi đọc đứng trước, và phần sót làm nguồn dùng chung. Xem cả đường lõi 764–779 giữ trước bọc. |
| 2. Marker trong từng loại ứng viên | f/g đo tên gốc, tên lồng, tên khác hoa thường, symlink `.git` treo, clone trong clone, worktree trong thư mục thường và tên Linux có byte lạ. Clone/worktree sạch và thư mục thường cũ có đối chứng gỡ. | **CHỜ ĐIỀU PHỐI ĐO** worktree tới hạn chứa clone lồng, và marker dưới chính `.git` để chứng minh ngoại lệ không duyệt metadata. |
| 3. Link và junction thực | g kiểm link thật ra cây có marker, và junction giả qua reparse tag. Bọc 55–70 chỉ xét tên của các mục ấy. Hai đường gỡ riêng ở bọc 40–48 và lõi 693–701. | **CHỜ ĐIỀU PHỐI ĐO** junction Windows trỏ ra ngoài và về tổ tiên, cả trong clone/thư mục thường và trong linked worktree. Đọc lại đích sau áp dụng. Đo marker `.git` và phần sót chính là junction. |
| 4. Khôi phục `m.con_moi` và thứ tự giữ | Lõi 946–986 và bọc 252–257. f đo thiếu dấu, lọc packet và một mục xếp cuối. `finally` bao trọn lời gọi gốc kể cả giữ tuổi, giữ do lớn hoặc ném lỗi. | **CHỜ ĐIỀU PHỐI ĐO** cùng instance mô-đun trước/sau từng đường, gồm lỗi scandir thật và `Giu`; kiểm dư lượng của wrapper tuổi giữa hai ứng viên. |
| 5. Staged blob và dạng index | h/i qua A2. `soi10` giữ split index có blob staged riêng. `soi11` giữ hai bố trí stage 1/2/3, trước và sau sửa file xung đột; giữ byte index qua hai lượt. `ls-files -s` xuất entry đã mở rộng đối với sparse index mặc định, không yêu cầu `--sparse`. Dòng 234 nạp bản ghi mode/OID/stage, NUL và tab cho phần tách tên gitlink giữ được tên có byte lạ. | **CHỜ ĐIỀU PHỐI ĐO** sparse-index cone thật có entry thư mục, index rỗng có checkout, split index bằng cấu hình `core.splitIndex` và byte/mtime của tệp căn cứ `sharedindex.*`, stage 1/2 hoặc 1/3 và add/add 2/3, xung đột file/thư mục và gitlink ở stage khác 0. |
| 6. Tên, rename, ITA và đối chứng còn trên đĩa | h có `HEAD` sạch, rename/thêm staged và tạo lại tên cũ. `soi10` có tên `-la` kèm LF và byte lạ, giữ đúng blob riêng; mẫu `add -N` và rm-cached đi tiếp ở lượt khô. Lượt áp dụng của `soi10` phải chạy lại do sparse bẩn, hàng trống lần hai không đo patch/tar lần đầu. | **CHỜ ĐIỀU PHỐI ĐO** rename rồi sửa/xoá đích staged, tên `HEAD` hoặc bắt đầu gạch có thay đổi được thấy, ITA rỗng và ITA kèm cờ, đọc lại patch/tar. Đo cả lượt áp dụng đầu, thay vì suy gói từ biên nhận lần hai. |
| 7. Phân biệt đường vắng với thư mục thế chỗ | Bọc 218–232 dùng `lstat` và cả hai diff. h/i có đối chứng `unlink`. F02 phân tích kiểu của mục ở đường dẫn. | **CHỜ ĐIỀU PHỐI ĐO** B/T cho file hoặc symlink tracked đã được thay bằng thư mục có tệp chưa theo dõi, với skip-worktree/assume-unchanged và đối chứng index bằng/khác HEAD. |
| 8. Đọc nhất quán và ứng viên chồng | Bọc 223 và 229 đọc index ở hai thời điểm. Lõi lưu status tại 924 và quyết định sao lưu/gỡ tại 934–939. Lõi 749–789 xử lý worktree trước, rồi clone và thư mục thường theo gốc. | **CHỜ ĐIỀU PHỐI ĐO** thay stage giữa hai lần đọc, marker xuất hiện trong lúc quét, và chuỗi gốc chồng với clone sau có commit chỉ trong reflog. Tách bố trí đồng thời khỏi trường hợp tạo dữ liệu sau khi chốt đã chạy. |
| 9. Hợp đồng hoa thường, lỗi và nền tảng ca | F01 qua đọc biểu thức. Hai phiên bản Python đều chạy được f/g; g có tín hiệu dương từ đột biến dù bọc B thiếu hàm. h có mẫu `core.filemode=true` và mẫu ép false trên Linux. | **CHỜ ĐIỀU PHỐI ĐO** Windows có và thiếu quyền symlink, quyền chạy trong Git for Windows, `.GIT` trên ổ không phân biệt hoa thường, tên có Unicode qua Git for Windows. |
| 10. Thẩm quyền và số liệu máy | A1, blob và numstat thấy được trên snapshot. Sổ tách xác nhận phạm vi gộp, đặc tả ghi 0 phần sót và 10 marker ở DESKTOP. | **CHỜ ĐIỀU PHỐI ĐO** neo miễn và bằng chứng trên SHA thi công thật; số ASUS và số clone có staged blob riêng trên cả hai máy. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18 và Python 3.11.18, Ruff 0.17.8. Các phép chạy từ T mẫu hoặc đối chiếu có chỉ rõ B. Các phiên dùng `TMPDIR=$PWD/tmp` tuyệt đối từ gốc sandbox. A1 tự dùng `env -i` nên tạo hai kho shared nhỏ riêng trong `/tmp`, khoảng 3,1 MiB mỗi kho. Dữ liệu tạm trong sandbox quan sát khoảng 59 MiB khi chạy đồng thời, dưới giới hạn 1 GB cả khi tính hai kho A1.

| Phép đo | Lệnh và kết quả |
|---|---|
| Đặc tả | `git -C cay-kho rev-parse HEAD`, `git show HEAD:ops/specs/wp2244-p2e-r1.md` đối chiếu bằng `cmp`, `sha256sum`, rc 0. Tree hồ sơ `e7a3f12f92d2514a7ca6c144badaac0395fc2870`. SHA-256 bản vá `479554e25554bf12f255e0ddf95c14899deb63d84dde207376dfb3f7b1fdc762`. Lõi ở cả B/T có blob `2583802d1ca5891f94890b302071bc61483c93ee`. T có cha duy nhất B. |
| A1 | `bash cay-kho/ops/specs/wp2244-p2e/a1.sh <cay-T tuyệt đối> <B> <T> <bản vá tuyệt đối>` **passed**, rc 0, `A1 DAT 11f85d1a6e9254be090e24796a247f16cc681a45`. Thay T bằng B in `A1 DO: T co cay e3a7042475d7b72687480f7fbb84d30f308b4bde, dung ra 11f85d1a6e9254be090e24796a247f16cc681a45`, rc 0 theo hợp đồng stdout. |
| A2 T, từng ca | `python3 -B ops/don_rac_test.py --mot-ca <ID>` và `/usr/bin/python3.11 -B ops/don_rac_test.py --mot-ca <ID>`. a/b/c/d/e/f/g/h/i đều rc 0 ở cả hai phiên bản, **passed 9/9 + 9/9**. |
| A2 đối chứng bọc B | `cmp` xác nhận `do-san/boc-M.py` giống bọc B từng byte. Cùng runner T và `DON_RAC_BOC` trỏ tệp đó, b/e/f/h/i rc 3; g rc 4 do thiếu `ben_trong`. b thấy `D8.doc_loi` cho phần sót, e thấy `se_lam`, f không giữ như yêu cầu, h/i rơi vào đường `se_lam` ở mẫu sửa bị che và mẫu trả về HEAD. Đối chứng đỏ đúng hợp đồng A2. |
| A2 compile và đột biến | `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` **passed**, rc 0, `112/112`. Chạy đồng thời với các ca. `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` **passed**, rc 0, `42 / 42`, 0 dòng `XAU`. Theo runner, hạng GIẾT yêu cầu đúng tín hiệu `DO:<ca>:`, đồng thời ca trên bản gốc phải xanh. |
| A2 kiểm rẻ | `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` rc 0, `All checks passed!`. `git -C cay-T diff --check 0ebd9fb HEAD` rc 0, stdout rỗng. |
| Đăng ký | Import hai bảng với `-B` và so ID/dữ liệu. CA 125→129, thêm đúng f/g/h/i. DOT_BIEN 362→384, thêm 24, bỏ đúng `r2244_sot_khong_go`, `r2244_sot_xoa_sau_khi_hong`, đổi duy nhất `r2244_nuot_loi_thu_muc`; nhóm r2244_ 20→42. TU_KIEM 15→15, dữ liệu trùng. |
| Bố trí có sẵn | `python3 -B ../do-san/soi9.py`, `soi10.py`, `soi11.py` từ T, cả ba script rc 0. `soi9` clone/worktree sparse vắng hoặc giống HEAD được gỡ, sparse bẩn báo gói dựng lại lệch. `soi10` có lượt áp dụng nội bộ rc 4 rồi chạy lại; các hàng trống ở lần hai không chứng minh gói lần đầu. `soi11` giữ hai mẫu conflict, đọc lại stage và byte index. Các bố trí giữ được liệt kê ở Bảng săn thay vì suy cho toàn bộ dạng index. |
| Kích thước | `git diff --numstat B T` cho bọc +84/−22 và test +222/−7, tổng +306/−29 trên 2 tệp. Classifier `_tinh_lop_tu_write_set` trả `sensitive`. Có đúng một dòng khai ADR-0053. OID land `8ab100793df9831505f495543a74044b91c2c9ab` có tệp ADR rc 0, cha thứ nhất chưa có tệp rc 128, ref `origin/master` cục bộ bằng B và first-parent qua OID land, kho không shallow. Dưới trần 6 tệp/+450 theo snapshot B được giao. Điều kiện ref vừa fetch chưa đo được ngoại tuyến; nếu không xác nhận được mốc theo ADR-0053 thì ngưỡng fail-closed là 3 tệp/+300, và +306 vượt ngưỡng đó. |
| Sau approve và máy thật | **not_run** cho A3, gồm 129 ca/384 đột biến/15 tự kiểm đầy đủ, `tl.py --selftest` và CI Linux. Windows native, CI Windows, full mutant audit và CI hậu merge **not_run**, thuộc phạm vi miễn chủ kho được giao. T vẫn là commit mẫu, chưa có SHA thi công thật cho việc neo các phép đo hay miễn. |

## CHỐT WINDOWS

1. M3 bước 1 dành cho làn lưu trữ M8. Đối tượng nghiệm thu ở đây là bản vá thực thi hai tệp Python trong `ops/`.
2. M3 bước 2 khớp cả khai báo `windows: required` và diff có dòng `os.name` ở f. Chốt **`required`** tại bước 2.
3. Bằng chứng Windows native và CI Windows ở lượt này là **owner_waived**, theo lời giao và nguồn ở đặc tả dòng 38. Không có cặp B/T native hay danh sách ca để áp M3(a)–(c). Khi có SHA thi công, miễn cần neo đúng SHA. Miễn `full_mutant_audit` và CI hậu merge thuộc M9, độc lập với phân loại M3.
4. Đọc mã cho thấy bọc dùng tiền tố đường dài ở đường cục bộ, giữ xử lý UNC kế thừa. P1 đọc marker trước stat; traversal dùng no-follow và bỏ junction con. P2 nhận byte phân cách NUL, lấy index worktree qua `rev-parse --git-path` và giải tên qua hệ tệp. f dùng phần sót thay hai mẫu `.GIT` trên Windows. f/g phân hạng thiếu quyền từ WinError 1314, và h lấy kỳ vọng quyền chạy theo `core.filemode`. Việc gỡ bằng Git for Windows và junction thực nằm trong Bảng săn.

## NGOÀI RANH GIỚI

- **P3 từ p2d, `pham-vi-chot-giu-thu-muc`.** Phân loại gốc theo lõi, chính tả `.GIT` trên ổ không phân biệt hoa thường, kho trần và nội dung nằm dưới metadata riêng theo dòng 225–227. Chốt tên nhận cả marker là thư mục hay link thường, theo hợp đồng đã khai. Chốt tuổi ở thư mục thường có thể dừng trước P1.
- **P3 từ p2d, `ban-sao-luu-khong-phuc-hoi-du`.** `rm --cached` và tên cũ đã rời index chỉ còn trạng thái stage xoá, hoặc đi qua nhánh untracked nếu tệp còn trên đĩa. Sparse bẩn có thể bị giữ vì gói cũ dựng lại lệch. `soi9` còn thấy đường sao lưu worktree làm đổi byte index mà các entry vẫn giống, thuộc đường sau chốt như ở B. Object vô danh và reflog là giới hạn đã khai. 
- Lệnh sao lưu ở bọc 161 và lõi 649 thiếu `--`, có thể báo lỗi với clone bẩn có tệp tên `HEAD`. Tên untracked chứa byte lỗi UTF-8 gặp `decode(..., "replace")` ở lõi 574–578. Đây là đường cũ của B. Các ứng viên chứa G2/G3/G4 và gốc nằm trong cây gói cũ thuộc #2133 hoặc giới hạn H17. Phần triển khai lịch thuộc packet khác.
- Một phần sót có hậu tố tên chờ có thể được giữ ở lõi trước wrapper. Công bố mã `may.phan_sot` áp dụng khi wrapper nhận ứng viên và hai chốt ưu tiên của nó cho đi tiếp.

## GHI NHẬN

- Ranh giới xét từng ứng viên trên cùng trạng thái đĩa có thể che hậu quả nặng trong một lượt dùng bình thường với gốc chồng. Nếu B gỡ cha trước rồi kho con đã lên danh sách mất đường đọc, lỗi ấy có thể ngăn gỡ các mục sau. T giữ cha, kho con còn đọc được, và clone sau có thể bị gỡ dù chỉ reflog còn giữ một commit riêng. Giới hạn dòng 227 chấp nhận thay đổi thứ tự hiệu lực này, còn đối tượng chỉ trong reflog nằm ở dòng 234. Đây là đường suy từ mã, **CHỜ ĐIỀU PHỐI ĐO**, cùng rủi ro đồng thời riêng tại Bảng săn.
- ADR-0070 D8 yêu cầu neo máy chủ, tuổi, bản sao ngoài ứng viên và đọc lại trước khi gỡ. D9 miễn E4 cho các thao tác ref/tag cụ thể. Hành vi gỡ checkout thật theo lịch được khai E4 theo hậu quả, và hai tệp không đổi thẩm quyền E5. ADR-0067 QĐ2/QĐ4/QĐ5 yêu cầu chủ kho duyệt băm và duyệt merge neo SHA, không dùng lease theo uỷ quyền thường trực cho phần E4. Đặc tả tại máy chưa đóng băng theo lịch sử commit. Lượt này chỉ review, không cấp lease và không làm bước chạy lịch. Các comment và hiệu lực miễn trên SHA ứng viên chưa có readback trong lượt ngoại tuyến.
- Ba cây vẫn có đúng HEAD/tree và sạch ở kiểm tra tracked, untracked và ignored sau các phép chạy. A1/A2 xác nhận được trên cây mẫu. Kết luận thay đổi theo F01 và F02, với mức chứng cứ khác nhau đã ghi ngay trong từng finding.

- `kiem-verdict dac_ta-1.json` trả rc 0. Hai bản JSON khớp từng byte, SHA-256 `56495065c2f43fbb862289099ef941fe3e6b80011c946f049d5af918c3803b29`, giờ UTC `2027-01-01T12:05:00Z`.

KET_LUAN: changes_requested
