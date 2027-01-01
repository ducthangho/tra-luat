verdict: changes_requested
reviewed_sha: 888699083b81d9433dcf59440fdf49cd5a6a48de
spec_sha256: ab98ad17d1f15c8bd762dc8a4aa363a35266a6f3b581b5442f02fecf87100a9f

Review đặc tả wp2244-p2c revision 2, lượt 2. Reviewer OpenAI Codex, họ GPT, phiên độc lập qua shell Linux trong sandbox workspace-write, run bcfe8b25. “Đặc tả” chỉ wp2244-p2c-r2.md, “bọc” chỉ ops/don_rac_may_boc.py, “lõi” chỉ ops/don_rac.py và “test” chỉ ops/don_rac_test.py. Đối tượng là commit đặc tả ở trên. T mẫu dùng để kiểm nội dung đóng băng.

## Neo và đo đầu lượt

Commit đặc tả và SHA-256 khớp bản làm việc lẫn blob HEAD. B và T mẫu khớp lời giao. Hash bản vá khớp. A1 in `A1 DAT 4f327468346eff130eb55d30c0f350873150a5d6`, rc 0. Thay T bằng B in `A1 DO` với cây B `401b10a807985bd726ac49a2d59934ea2da8c779`, rc 0 theo thiết kế của script. Numstat đúng +225/−29, hai tệp. Ruff 0.17.8 (select F, no-cache) và diff --check đều rc 0.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `dac_ta/1`, SHA `6fc881d19b416f1efbc679cce8127149a4715085`, và sổ xét lại có trong gói. Đối chiếu trên T mẫu.

| Finding | Nhãn | Bằng chứng độc lập |
|---|---|---|
| F01 · `ban-sao-luu-khong-phuc-hoi-du` | **ĐÃ VÁ THẬT** | Lõi 886–889 chỉ dò `cay_git_dung` một lần, trả ngay khi dò âm. Lõi 924–939 gọi `chot_them` trước cả nhánh khô lẫn sao lưu/gỡ. Bọc 238–252 đặt hai chốt ở đúng lần gọi này, P3 trước P2, và bọc 245–250 chặn nhánh thư mục thường ở phép hỏi tuổi. A1 xác nhận lõi giữ nguyên. f/h đạt trong cả hai chế độ. |
| F02 · `pham-vi-chot-giu-thu-muc` | **ĐÃ VÁ THẬT** | Bọc 54–69 xét tên trước rồi dùng stat không theo liên kết, chỉ xuống thư mục thật, chặn tag mount-point 0xA0000003. g đạt với symlink thật, junction giả có marker ở đích và thư mục thật đối chứng. Đây là kết luận về phạm vi của chính phép duyệt P3. Phép hỏi tuổi có sẵn dùng đường khác, xem F03. |
| F03 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ HỜ** | Lõi 892–900 và 947–970 loại mục khác packet trước chốt mới, ca f có đối chứng packet. Bọc 68–69, 231–234 biến lỗi đọc tại P3 thành giữ, nhưng phép hỏi tuổi cũ 145–151 chạy trước P3 ở cả hai đường và vẫn có thể ném lỗi đọc cùng thư mục, dừng lượt. g chỉ tiêm lỗi vào hàm riêng. |
| F04 · `chay-kho-khong-co-bien-ghi-ro` | **ĐÃ VÁ THẬT** | Bọc 234 dùng repr của đường tương đối, 243 dùng repr của danh sách tên. f 3086 và 3093–3107 đã chạy với byte không phải UTF-8 và LF, ghi rồi đọc biên nhận tệp ở khô và áp dụng; đột biến bỏ repr nhắm đúng ca này. Giới hạn ghi tên ứng viên của lõi vốn có ở B. |

## FINDING

### F03 · P2 · phan-loai-loi-va-trang-thai-tung-ung-vien · Ranh giới (2), (3)

**Lỗi đọc ở trong ứng viên vẫn có thể dừng cả lượt trước khi P3 ghi giữ.** Đặc tả dòng 38 nói “mục không đọc được ở bên trong thì giữ ứng viên, không dừng lượt”. Dòng 223 hứa `giu/may.ben_trong` khi hệ điều hành báo lỗi liệt kê hoặc hỏi loại. Bọc 145–151 gọi `os.walk(..., onerror=nem)` và ném lỗi `lstat` khi kiểm tuổi. Với thư mục thường, bọc 246 gọi phép tuổi trước P3. Clone và worktree tới hạn cũng gọi phép tuổi ở lõi 917 trước `chot_them` ở 926. Lõi 774 và 779 nằm ngoài nhánh bắt lỗi xử lý lượt đổi tên. Bọc 267–270 chỉ bắt `Giu`. Lỗi quyền hay I/O đi đến lõi 1106–1117 và dừng với mã 3, có thể chỉ để lại biên nhận dở dang.

Bố trí: một thư mục thường có dấu hợp lệ của Issue đã đóng, thuộc packet đang xét, các tệp đều cũ, có thư mục con được phép thấy tên nhưng không được phép liệt kê. Xếp một thư mục thường sạch, cùng packet, ở sau nó. Khi phép hỏi tuổi đi vào thư mục con, cả lượt khô lẫn lượt áp dụng dừng trước ứng viên sạch. Cùng cơ chế áp dụng cho clone/worktree đã đủ ngày và qua các chốt trước tuổi. Một biến thể là `lstat` báo lỗi trên tệp hoặc liên kết khi kiểm tuổi. B cũng dừng ở phép tuổi đó. Revision này nhận chữa việc phân loại lỗi đọc bên trong, nên điểm sai là hợp đồng P3 và tóm tắt xử lý F03, thuộc ranh giới (2)/(3). Trái lại, P2 lỗi Git hoặc index tạm vẫn phải dừng theo dòng 230, và mục của packet khác được lọc trước khi vào hai chốt mới.

**Câu đúng với T:** lỗi mà P3 tự gặp thì giữ riêng ứng viên, lỗi đọc mà phép hỏi tuổi gặp trước đó vẫn dừng cả lượt đối với ứng viên đã tới hạn hoặc thư mục thường. **Vá theo lớp:** sau khi xác nhận phạm vi, đưa lỗi duyệt cây từ cả bước tuổi và bước P3 về cùng quyết định giữ có đường dẫn, giữ thứ tự ưu tiên `D8.tuoi` khi thực sự có bằng chứng tệp mới. Giữ đường lỗi riêng đã khai cho chốt Git. Đo lỗi mở thư mục và lỗi stat qua đầu vào `may` cho ba loại ứng viên, với hậu kiểm ứng viên hợp lệ đứng sau và đối chứng khác packet. Bảng săn ghi bố trí chưa đo.

### F05 · P2 · nghiem-thu-khong-phu-tung-chot · Ranh giới (4)

**Đối chứng theo packet có thể đạt bằng biên nhận dở dang.** Dòng 239 mô tả một lượt khô theo packet khác dùng để kiểm chỉ còn mục `D8.dau`. Test 3103–3105 chạy với `rc_mong=None`, bỏ rc và chỉ so tập mã. Test 306–309 đọc biên nhận ngay cả khi rc khác 0, còn lõi 1111–1117 ghi biên nhận một phần sau một `Dung`. Trong bố trí f, `khong-dau` xếp trước `nhom`, `nhom-sot` và `thuong` (lõi 749–756). Một lần dừng ở nhóm khác packet sau mục `D8.dau` có thể tạo chính tập mã cần thấy. Nhánh sẽ đạt dù các ứng viên còn lại chưa tới bộ lọc, tức chưa bác được việc tái diễn F03. Đột biến `r2244_trong_truoc_cong_cu` báo giữ sai và bị giết, nhưng đường dừng với `Dung` có biên nhận một phần cho cùng lỗi phân phạm vi không bị phép so này loại.

Cùng lớp, hai mẫu đổi quyền chạy trong h gọi `chmod` rồi tìm chữ `mode` vắng ở diff (test 3159–3169). Ca xanh cả khi lần đổi quyền không có tác dụng, vì phần đã stage và cờ vẫn cho các tín hiệu được kiểm. Ảnh cây 2892–2894 và 3174–3181 kiểm nội dung chứ bỏ mode đúng như dòng 234 mô tả, nên bảng ca chưa có tín hiệu độc lập xác nhận phần “đổi quyền chạy” thực sự diễn ra trong hai bố trí. Điều này đặc biệt đáng phân biệt giữa nền có bit thực thi và Windows.

**Câu đúng với test hiện tại:** f chấp nhận tập mã trong biên nhận cả khi lần gọi dừng sớm. h kiểm mã giữ, ảnh theo định nghĩa và việc diff không in thay đổi mode, với lần gọi chmod ở bước dựng mẫu. **Vá theo lớp:** khẳng định tiền điều kiện, hoàn tất lượt và hậu điều kiện cho mỗi vế được công bố. Với f, đòi rc 0, biên nhận không có `dung`, kiểm đúng đích `khong-dau` và thêm một ứng viên cùng packet đứng sau làm tín hiệu đã đi hết vòng. Với h trên nền có mode, đo bit trước và sau chmod, xác nhận Git che chính thay đổi đó và kiểm mode sau hai lượt. Công bố rõ phần không đo được ở nền không có bit thực thi hữu hiệu. Đối chứng âm phải đỏ nếu lượt packet dừng sau mục đầu hoặc bước đổi mode không có tác dụng.

## BẢNG LỚP

Bốn lớp có finding ở lượt 1. Lượt 2 khép ba lớp cũ, còn một lớp cũ và mở lại một lớp kế thừa. Tổng lượt này có 2 lớp mở, 2 finding mở, cả hai P2.

| Lớp | Lượt 1 → lượt 2, gồm kế thừa | Trạng thái | Cơ chế và phép đóng |
|---|---|---|---|
| `ban-sao-luu-khong-phuc-hoi-du` | 3 → 3 | Đóng F01 | Tích hợp vào lần xác thực duy nhất. f/h và đọc luồng lõi xác nhận không còn bỏ hai chốt qua lần dò lại. |
| `pham-vi-chot-giu-thu-muc` | 3 → 3 | Đóng F02 | Duyệt theo entry, bỏ junction/symlink sau khi xét tên entry. g đo âm và dương, Windows miễn đo native. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 3 → 4 | Mở F03, P2 | Cùng phân loại lỗi duyệt trước xoá, sau lọc phạm vi. Xác minh khô/áp dụng tiếp tục qua lỗi đọc của đúng ứng viên và P2 lỗi vẫn dừng. |
| `chay-kho-khong-co-bien-ghi-ro` | 3 → 3 | Đóng F04 | Escape tên con ở biên tạo ghi chú. f ghi/đọc biên nhận với tên lạ thật, đột biến thô bị giết. |
| `nghiem-thu-khong-phu-tung-chot` | 2 → 3 | Mở F05, P2 | Đo hoàn tất lượt packet và tiền/hậu điều kiện của biến thể mode, với đối chứng âm từng vế. |

## BẢNG SĂN

Các bố trí cần chạy thêm được mô tả để điều phối. Kết luận hiện tại dùng số đo sẵn đã chạy lại và phân tích luồng mã.

| Hướng độc lập | Bằng chứng đã kiểm | Bố trí chưa đo |
|---|---|---|
| 1. Nội dung đóng băng, nhận sai B/T | A1 và đột biến đạt hai tín hiệu DAT/DO. Cây, mode, blob, hash vá và hai bản diff bọc trùng Git. Thay B bằng master mới phải giữ cả ba blob và quan hệ master của dòng 46. | **CHỜ ĐIỀU PHỐI ĐO** base master thay thế nếu có, trên lease/commit ứng viên thật. |
| 2. P1, ưu tiên và lỗi lõi | Bọc 254–273 đặt P1 sau liên kết và nguồn chung. Bọc B 186–219 có `a.hong` chỉ phục vụ nhánh cũ tự gỡ phần sót. Lõi 762–789 vẫn giữ các ứng viên còn lại khi đã bắt lỗi đọc ở lượt đổi tên. b/e đạt trên T, đỏ trên bọc B. | **CHỜ ĐIỀU PHỐI ĐO** phần sót thật của lần gỡ dở, có/không Gitfile, tên có hậu tố chờ, đứng trước/sau ứng viên hỏng hoặc đồng thời vướng nguồn chung. Nếu lõi chặn tên chờ trước khi giao cho bọc, dùng mã của lõi. |
| 3. Gỡ trực tiếp checkout và worktree | Lõi 693–701, 774, 886–889, 924–943. Một lần dò checkout. P2/P3 được gọi trước backup, `git worktree remove --force` và `go_clone`. Nhánh đổi tên 782 không truyền `p_goc`. f đo Gitfile của chính worktree và phần sửa bị che, h đo clone. | **CHỜ ĐIỀU PHỐI ĐO** một lỗi tạm ở `rev-parse --show-toplevel`, lần sau đổi sang xanh giữa hai lượt riêng; kỳ vọng lượt lỗi chỉ có `D8.cho_xoa`. Kiểm thêm lượt đổi tên với cờ index và dấu lồng. |
| 4. Gỡ qua cha, loại entry và tên lồng | Lõi 775–779, 946–986. f đo ba cha có Gitfile, clone con và phần sót. g đo chữ hoa, marker ở bốn vị trí, symlink ngoài cây, junction giả và thư mục thật. P3 chỉ bỏ chính tên `.git` ở gốc, vẫn đi vào metadata nếu là thư mục thật. | **CHỜ ĐIỀU PHỐI ĐO** junction Windows trỏ ngoài, vào trong và về tổ tiên, symlink/junction bản thân mang tên cần giữ, và mục không đọc được nằm trong metadata của chính clone. |
| 5. Index, tên và sao lưu | Bọc 210–229 dùng NUL cho hai `ls-files` và hai diff, cùng `--no-renames`. Tách tab đầu tiên của entry gitlink. Index phụ từ HEAD, tắt fsmonitor/sparse cho index phụ, dùng no-optional-locks. Bỏ đường S/s vắng, gồm ENOENT và ENOTDIR. h đo cờ, giả mốc giờ, Gitlink, add/rename và tệp skip vắng thủ công. f đo worktree có cờ và chính Gitfile. | **CHỜ ĐIỀU PHỐI ĐO** sparse-checkout cone với sparse-index thật, thư mục sparse và tệp hiện lại, hai cờ đồng thời, split index/fsmonitor, skip có lỗi stat và so byte index trước/sau với clone và worktree. |
| 6. Phân loại lỗi P2/P3 và packet | Lõi 892–900, 947–969 kiểm phạm vi trước các chốt; bọc 238–250 khôi phục hook tuổi bằng finally. `Giu` vượt qua thân lõi tới bọc 269; không bị nhánh OSError của backup/gỡ bắt. Lỗi Git rc khác 0 thành `Dung(3)`; lỗi khởi chạy Git/tạo hoặc dọn index tạm đi ra main rc 3, trước backup hiện tại ở cả hai chế độ. g đo OSError trực tiếp trong P3. F03, F05 ghi lỗ hổng khi tích hợp. | **CHỜ ĐIỀU PHỐI ĐO** lỗi mở thư mục và lstat trước P3 với ứng viên trong/ngoài packet và đối chứng đứng sau; tiêm lỗi vào từng lệnh ls-files, read-tree, diff và bước tạo/dọn tạm, hai chế độ. |
| 7. Biên nhận, tên lạ | Bọc 234 và 243 escape dữ liệu tên mới, bọc 270 cắt ghi chú ở 300 ký tự. f đọc tệp biên nhận từ hai lượt với tên con có byte lỗi UTF-8 và LF. Lõi 1106–1128 có đường biên nhận một phần và stdout riêng. | **CHỜ ĐIỀU PHỐI ĐO** stdout với cùng tên và khi một ứng viên đứng trước đã gỡ, P2 có tên tracked chứa byte lạ hoặc tab/LF, và độ dài ghi chú ở biên cắt. |
| 8. Bảng ca và độ nhạy | So CA/DOT_BIEN/TU_KIEM bằng đăng ký thực tế. Tám ca đạt trên T, năm đối chứng B có tín hiệu ở bảng đo, 39/39 đột biến đúng ca. Phân tích từng ca bên dưới. | **CHỜ ĐIỀU PHỐI ĐO** đột biến dừng sau `D8.dau` nhưng ghi biên nhận, và bỏ chmod trong h. |
| 9. Số liệu máy và thẩm quyền | 4 + 37 = 41. Phép cờ/gitlink trên 41, phép index mới trên 25 = 4 + 21. 25 + 9 + 7 = 41 theo các nhóm đặc tả. Duyệt hướng thu hẹp ở `so-tach.yaml`, sổ xét lại lượt 1 ở `so-xet-lai-1.yaml` và nguồn miễn nêu dòng 48. | **CHỜ ĐIỀU PHỐI ĐO** log máy thật, index mới cho 9 clone sparse và 7 clone khác, quét tên ở ASUS, lease và miễn neo ứng viên thật. |

### Đối chiếu từng ca P4

| Ca | Tín hiệu và giới hạn |
|---|---|
| `r2244b` | Test 2934–2940 tạo phần sót với `.git` giả ở gốc thứ hai. Đòi rc 3 từ ứng viên hỏng, kiểm đúng mã phần sót và toàn bộ byte mẫu, cùng mã lỗi lõi cho mục hỏng và mục tới hạn đứng sau. 2941–2947 kiểm chốt liên kết và điều kiện nạp bọc độc lập. |
| `r2244e` | 3035, 3046–3047 và 3049–3061 kiểm `giu/may.phan_sot` và toàn bộ nội dung mẫu của phần sót, là thư mục con rỗng x, ở cả khô lẫn áp dụng. Các đường sao lưu kiểm byte archive, áp lại diff lên bản sạch, và ảnh ở nhánh gói lệch. 3062–3066 kiểm lỗi rename và gỡ thành công không còn tên tạm. |
| `r2244f` | 3074–3107 đo đúng ba cha, chính worktree có Gitfile, tên byte lạ/LF trên Linux, dấu vắng và hai đối chứng xoá hết. Ảnh ở 2892–2894 ghi mục gốc/loại/link/đích/byte, loại `.git/index`, bỏ quyền. Lượt theo packet có thể đạt trên biên nhận một phần, F05. |
| `r2244g` | 3114–3138 gọi thẳng hàm gốc, đo âm với metadata của chính nó và symlink vào kho ngoài, bốn tên dương và ba mô phỏng junction/lỗi stat/lỗi mở. Mỗi nhánh có kỳ vọng riêng. Không đi qua tuổi và điều phối, nên chưa đóng F03. Đối chứng B ngã vì thiếu hàm, các đột biến g mới là tín hiệu ngữ nghĩa. |
| `r2244h` | 3147–3174 có chín bố trí giữ và ba đối chứng xoá, đo status/diff, tệp khác byte thật ở mẫu mốc giờ, gitlink 160000 và tệp skip vắng. 3175–3183 kiểm mã/ảnh hai lượt, tên tạm vắng ở ba đối chứng và patch có add/rename. Phép đổi quyền chạy còn lỗ hổng F05. Không đo mode sau lượt hay hash .git/index trong ảnh, đúng giới hạn ảnh ở đặc tả. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, CPython 3.13.18 mặc định. `TMPDIR=$PWD/tmp` từ gốc sandbox, ca chạy với `-B`. A1 tự làm sạch môi trường qua `env -i` trước `mktemp`, nên tạo hai clone chia sẻ object trong `/tmp`, mỗi clone khoảng 3,1 MiB sau lượt. Scratch quan sát khi ca chạy khoảng 21 MiB và còn 56 KiB log sau ca. Ba cây cấp sẵn chiếm khoảng 1,4 GiB. Dữ liệu phát sinh của lượt nằm dưới 1 GB.

| Phép đo | Kết quả |
|---|---|
| Đặc tả | SHA và SHA-256 ở đầu verdict. Cây commit đặc tả `738b92feb40a88cd8a4f8bf57ab1b3b454013033`. SHA-256 lấy từ worktree và blob commit. |
| B/T và bản vá | B `404dc4ee2d8ebdb91f35f0262a2e9011d89b7b90`, cây `401b10a807985bd726ac49a2d59934ea2da8c779`. T mẫu `7810a8eccb149eaa3095a3ca8f877377c232eada`, cây `4f327468346eff130eb55d30c0f350873150a5d6`, con trực tiếp của B. SHA-256 vá `8538155a6aead445dd42047fed8540badf1df7a8ccc64a474b5d035586444fb1`. Hai blob mode 100644 ở mỗi đầu khớp bảng 55–58, lõi ở cả hai là `2583802d1ca5891f94890b302071bc61483c93ee`. Diff bọc Git trùng từng byte với `khac-boc.diff` và khối nhúng dòng 62–206. |
| A1 và đột biến | `bash cay-kho/ops/specs/wp2244-p2c/a1.sh <cay-T> <B> <T> <noi-dung-r2.patch>`, đường dẫn tuyệt đối. Gốc in `A1 DAT 4f327468346eff130eb55d30c0f350873150a5d6`, rc 0. Truyền B ở chỗ T in `A1 DO: T co cay 401b10a807985bd726ac49a2d59934ea2da8c779, dung ra 4f327468346eff130eb55d30c0f350873150a5d6`, rc 0 theo thiết kế. |
| A2, tám ca trên T | Từ cay-T, `python3 -B ops/don_rac_test.py --mot-ca <ID>`, song song. r2244a rc 0, b rc 0, c rc 0, d rc 0, e rc 0, f rc 0, g rc 0, h rc 0. |
| A2, năm đối chứng bọc B | `DON_RAC_BOC` trỏ tới đường tuyệt đối `do-san/boc-B.py`, cmp với bọc B rc 0. b rc 3 (`DO` phần sót sau lỗi), e rc 3 (`DO` phần sót lúc khô), f rc 3 (`DO` worktree lúc khô, xác nhận độc lập chỗ log cấp sẵn để trống), g rc 4 (`HONG` AttributeError thiếu `ben_trong`), h rc 3 (`DO` mẫu assume-unchanged lúc khô). |
| A2, đột biến theo yêu cầu | Từ cay-T, `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0`, rc 0, in `39 / 39`, không có dòng XAU. Test 3699–3747 yêu cầu neo duy nhất, ca trên bản gốc rc 0, mutant rc 3 và `DO:<ID>:` đúng đích. |
| CA/DOT_BIEN/TU_KIEM và P4 | CA 125→128, chỉ thêm f/g/h. DOT_BIEN 362→381, tập `r2244_` 20→39: thêm 9 đột biến P2, 11 P3 và 1 P1, bỏ đúng hai ID dòng 232, đổi đúng tuple `r2244_nuot_loi_thu_muc`, các tuple khác giữ nội dung. TU_KIEM 15→15, giống nhau. Mẫu số A3 trùng đăng ký. |
| Ruff và whitespace | `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` rc 0, `All checks passed!`, bản 0.17.8. `git diff --check HEAD^ HEAD` rc 0, đầu vào là B..T. |
| Kích thước, lớp và CI chọn bộ | Bọc +77/−22, test +148/−7. Hai tệp đúng write set, +225/−29. `lease_publish._tinh_lop_tu_write_set` trả sensitive. `ci_dang_ky_test.chon_bo` trả True cho `ops/don_rac_test.py`, lý do chạm chính tệp test. Đây là đo selector cục bộ. |
| Phép chưa chạy | A3 trọn bộ, selftest và CI Linux PR trên ứng viên thật là `not_run` ở lượt này theo ADR-0072. Windows native, CI Windows, full mutant audit và CI hậu merge là `not_run`; áp miễn của chủ kho ở mốc kế hoạch như đặc tả. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp: B..T là hai tệp mã `ops/`.
2. Bước 2 khớp dòng 25 `windows: required` và có dòng mã sửa chứa từ khoá Windows ở test. Kết quả **required**, dừng tại bước 2. `packet_loop._phan_loai_windows` trả `required` và `_cham_m9` trả True. ADR-0062 N1 áp ADR-0060 mặc định.
3. M3(a) chưa có cặp Windows cùng máy, cùng tập ID. Local Windows, CI Windows và M9 được chủ kho miễn ở mốc kế hoạch, vẫn ghi `not_run`. Do (a) chưa được đo, chưa sang (b)/(c). Quyền miễn khi nghiệm thu/merge cần đọc lại và neo đúng SHA theo dòng 48 và ADR-0060.
4. Đọc `dai` ở bọc 29–31: tiền tố `\\?\` cho đường ổ đĩa tuyệt đối, giữ UNC hiện có. Trong P3, `scandir` và đường trả từ entry chung gốc đã thêm tiền tố, `relpath` dùng cùng drive/share. Đo thuần `ntpath.relpath` trên Linux CPython 3.11.18, 3.12.3 và 3.13.18, cả mẫu ổ đĩa và UNC có tiền tố dài đều trả đường `tang\.git`. Win32 I/O và UNC dài thực địa chưa đo.
5. Đọc thư viện ở ba bản: `os.walk` công khai mặc định của phép tuổi (bọc 147) chỉ chặn symlink bằng `islink`, có thể đi vào đích junction; khác với `ben_trong` 54–69. Với `rmtree` Windows, 3.11 xét mount-point tag, 3.12 dùng `is_junction()`, 3.13 gọi `os.walk` với chế độ nội bộ coi junction/symlink là tệp. Bọc 34–47 chọn `onerror` ở 3.11 và `onexc` từ 3.12, callback nhận ba đối số. Gỡ worktree đi qua Git riêng ở lõi 695. Junction mới chỉ mô phỏng cho P3 ở g, chưa đo đường Git native hoặc đường tuổi trên junction thực.

## NGOÀI RANH GIỚI

- G2 gốc clone mặc định khi thiếu `--goc-clone`, G3 đổi cờ read-only của inode dùng chung và G4 gói quá hạn xoá dở được chuyển nợ #2133. H17 ở lõi 1017–1036 đi ngoài hai chốt mới, và gốc clone trong thư mục sao lưu thuộc ngoại lệ đã khai. `xoa_cay` giữ nguyên byte ở B/T.
- Kho trần lồng sâu, byte được filter/EOL/filemode bỏ qua, thay đổi ẩn ở đường không cờ mà diff thật đã kể và dữ liệu riêng chỉ còn trong index/reflog. Chốt mới theo giới hạn 225–228. Lần thao tác đồng thời sau chốt, nguồn đối tượng dùng chung lồng ngoài phạm vi quét cũ và nguồn tuổi đi vào junction vốn có ở B. F03 xét phần lỗi đọc mà r2 đã hứa phân loại khác.
- Gói 2b, triển khai lịch phần 3 và khai phụ thuộc riêng cho wrapper ngoài hai tệp của write set. Bộ test đã được selector chọn vì diff chạm chính test.

## GHI NHẬN

- Ranh giới chừa một đường mất dữ liệu trong thao tác Git bình thường. Khi sửa tệp, `git add`, rồi đặt nội dung worktree về HEAD và giữ stage, blob đã stage có thể là bản duy nhất. Status vẫn bẩn nhưng hai diff tới HEAD có thể rỗng. Bọc 160–186 chỉ đóng gói tệp chưa theo dõi ở đường này, lõi 935–939 sau đó có thể gỡ clone cùng object store. Đây là giới hạn được khai ở dòng 226, có sẵn ở B. Tình huống cần đo được mô tả từ mã, chưa chạy thêm ca mới.
- Thẩm quyền phù hợp với E4 ở thời điểm đem mã xoá thật lên máy và dùng lịch triển khai. ADR-0070 D8 quy định điều kiện dọn và đọc lại backup, D9 giới hạn miễn E4 cho luồng ref D4/D5. Duyệt băm E4, cấp lease và duyệt merge đúng SHA cần chủ kho theo ADR-0067. Write set không sửa quyền E5. Bản `so-tach.yaml` xác nhận phạm vi đã thu hẹp theo lời chủ kho. Số đo hai máy và miễn chính thức trên ứng viên thật cần chứng từ tương ứng; lượt offline dựa trên đặc tả và lời giao.
- ADR-0053 có đúng một dòng neo; tệp ADR có tại OID khai (rc 0), vắng ở cha một (rc 128), OID nằm ở first-parent của origin/master cục bộ, kho không shallow. Vì ref chưa được xác nhận vừa fetch, ngưỡng bảo thủ áp tại đây là 3 tệp/+300. Diff cũng nằm trong 6 tệp/+450 nếu xác nhận được neo mới.
- Kế thừa dùng số vào packet ở dòng 276 và dấu vết `wp2244-p2a`: so ba bản ghi đặc tả, ba lớp hiện diện cả ba lượt và lớp nghiệm thu, cùng chuẩn Q3 kể cả số đã mang vào từ packet trước. `dem-lop-ke-thua` chỉ mở một lượt ở p2a nên mang vào 0. Lượt này khép 3/4 finding cũ. Hai lớp còn mở lần lượt ở lần 4 (F03) và lần 3 (F05), cần mục sổ mới neo `dac_ta/2` theo ADR-0069 Q4/Q6 trước vòng tiếp. Sổ lượt 1 không thay sổ lượt 2. Lượt này là lời gọi đặc tả đầu trên r2 theo hồ sơ được giao; đã có hai revision được review. Chưa chạm dừng cứng do lớp lần thứ năm hay hai chuyển tiếp liên tiếp dưới 50%.
- Cuối lượt, Git HEAD/tree của ba cây vẫn khớp neo đầu lượt. `git --no-optional-locks status --porcelain --untracked-files=all --ignored` rỗng trên cả ba cây. Đây là kiểm tra trạng thái quan sát được, cùng việc chạy ca với cache ngoài cây và không phát bytecode.
- Bản ghi `verdict_lop.v1` qua `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp2244-p2c/review/verdict_lop/dac_ta-1.json`, rc 0, in `HỢP LỆ`. Hai tệp JSON khớp từng byte (cmp rc 0).

KET_LUAN: changes_requested
