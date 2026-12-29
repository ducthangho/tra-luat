verdict: changes_requested
reviewed_sha: 73efce5bee163cd4bc27a31d3535073650795cf3
spec_sha256: 20ed37a187a4325e9cf424b8afc1dfc2b7894107aa98ba1e745287cd9a9ded2f

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 2 | Nhãn | Bằng chứng tự đo và phần còn mở |
|---|---|---|
| F01 · `neo-commit-bi-xoa-cung-clone` | **ĐÃ VÁ THẬT** | Tự chạy `rewritten-wt`, `refbisect-wt`, `refwt-wt` trên B/T. B gỡ cả ba, T giữ cả ba với `D8.neo`. Tự chạy ba đột biến bỏ từng namespace, cả ba `GIET` đúng `m14h`. Mã hỏi Git về ref thay vì dựa vào cách lưu thành tệp. |
| F02 · `ban-sao-luu-khong-phuc-hoi-du` | **VÁ HỜ** | Tự chạy `nhap`, `nhap-wt`: B/T đều gỡ và không lưu bản nháp, đúng quyết định mới của chủ kho. `m14f/g/h` đều rc 0. Đọc nhánh duyệt gitdir cho thấy vẫn bỏ qua kho khác tại chính `<gitdir-worktree>/.git`; kho khác thuộc danh sách bảo vệ. |
| F03 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ HỜ** | Tự chạy `doi-cho-wt`: B rc 3, T rc 0 và `D8.doc`, cả hai còn gitdir. `m12m/m12f` rc 0, đột biến trả lại prune bị giết. `m13b` rc 0 trên cả B và T xác nhận `--giu` không đọc được vẫn có biên nhận, trái *Giới hạn*. |
| F04 · `nghiem-thu-khong-phu-tung-chot` | **VÁ HỜ** | Tự chạy `m14h` và bốn đột biến mới: ca gốc xanh, từng đột biến đỏ đúng ca đích. Tự chạy `lk-trong` trên B/T, tar có `lk -> a`, nhưng riêng `manifest.json` ở cả hai gói đã đủ làm phép tìm chuỗi trả `KHONG` ngay cả nếu bỏ phần đọc thành viên `lk`. |

Xác minh HEAD và SHA-256 của đặc tả trên blob và tệp trước khi đọc bản vá. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T là `e49b9d8fe3b8a36e0262671f326ca6539f0fa484`. Số dòng mã dưới đây theo T.

## FINDING
F01 lượt trước đã đóng theo phần đối chiếu.

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Có thể gỡ kho con thuộc danh sách bảo vệ trong gitdir của worktree

G4 và *Giới hạn* bảo vệ kho Git khác nằm trong ứng viên và gitdir quản trị của worktree. Ở `ops/don_rac.py:669–677,809–812`, mỗi gốc quét đều loại chính gốc và mục `.git` ngay dưới gốc khỏi phép nhận kho. Loại `<checkout>/.git` tránh nhầm gitdir của ứng viên với kho con. Khi gốc đang quét là `gd` của linked worktree, gitdir của ứng viên chính là `gd`. Một kho độc lập đặt tại `gd/.git` bị bỏ qua ở cả bước thấy tên `.git` trong `gd` và bước thấy `HEAD+objects` tại `gd/.git`. Việc vẫn duyệt xuống các thư mục `objects` và `refs` không nhận lại chữ ký ở gốc kho đó. Biến thể cùng lớp là clone có gitfile trong `gd/.git` được tạo bằng `--separate-git-dir`. Khi gitdir rời nằm ngoài vùng quét, dữ liệu làm việc của clone con vẫn nằm trong vùng sắp gỡ và lọt qua cùng hai điều kiện loại trừ.

**CHỜ ĐIỀU PHỐI ĐO.** Từ kho chính có một worktree detached sạch, HEAD đã neo, lấy `gd` bằng `git -C <worktree> rev-parse --absolute-git-dir`. Chạy `git clone --bare --no-local <remote-ngoài> <gd>/.git`. Dùng `git --git-dir=<gd>/.git commit-tree` rồi `update-ref refs/heads/chi-o-day` để đặt một commit duy nhất trong kho con. Đối chứng đặt cùng kho bare tại `<gd>/kho-con.git`. Với gitfile, dùng `git clone --separate-git-dir=<gitdir-ngoài> <remote-ngoài> <gd>/.git` rồi ghi tệp chưa commit chỉ ở cây con. Các bố trí dùng đường hợp lệ và Git tự ghi metadata, khớp năm điều trong định nghĩa hiện tại. Chạy khô và áp dụng sau mốc tuổi, kiểm `D8.index`, `ban_va`, gitdir và khả năng đọc lại commit/tệp. Dự đoán chắc cao từ mã: với tên `.git`, T đi qua chốt, báo `da_lam` ở lượt áp dụng và `git worktree remove` gỡ admin cùng dữ liệu bên trong. Gói Git chỉ dựng từ checkout ngoài. Với tên đối chứng, `kho_con` giữ được ứng viên. B không có chốt dò kho con. Bản nháp, reflog, `ORIG_HEAD`, `FETCH_HEAD`, `rr-cache` và những mục chủ kho miễn vẫn nằm ngoài finding này.

**Vá theo lớp.** Loại đúng các đường Git thuộc chính ứng viên theo vai trò từng gốc quét. Với gốc gitdir quản trị, tiếp tục nhận kho con từ tên `.git` hay chữ ký kho ở mọi thư mục con. Kiểm cả repo bare và gitfile có gitdir rời, có đối chứng worktree sạch vẫn được gỡ. Phép kiểm cần xác nhận commit hoặc tệp riêng còn đọc được sau lượt.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Lời khai về lỗi chung và lỗi từng ứng viên vẫn lệch hành vi

- *Giới hạn* nói lỗi tệp `--giu` dừng cả lượt không biên nhận như B. `doc_giu` ở 508–515 nuốt cả lỗi đọc lẫn lỗi giải mã và trả `hong`. Mã xử lý tiếp, ghi `khong_do_duoc/D8.giu` cho các clone/worktree đi tới chốt ấy, rồi gọi bước nhánh cục bộ và gói cũ ở 729–730. `m13b_giu_hong_giu_tat_ca` chạy riêng trên B lẫn T đều rc 0, khẳng định có biên nhận và ứng viên còn. Người dùng dựa vào lời khai dừng toàn lượt có thể gặp một lượt kết thúc rc 0 và vẫn dọn gói cũ đủ tuổi. Trường hợp không có tệp đã đo. Lỗi quyền đọc và UTF-8 hỏng đi cùng đường `hong`.
- G3 đúng cho ngoại lệ đã liệt kê, nhưng mục tiêu còn hứa ghi `D8.doc` khi không đo được từng gốc/mục. `Path.resolve()` mặc định không strict, và `Path.is_dir()/exists()` có đường trả `False` thay vì ném. Ở 704–714, gốc lỗi có thể bị bỏ im lặng, mục có gitfile không stat được có thể bị phân loại là `thuong`. `m12m` kiểm nhánh được ném lỗi bằng giả lập. Mỗi đường worktree còn được chuẩn hoá trước vòng bắt lỗi tại 695–698. Lỗi phát sinh ở đó đi theo đường chung, dù lệnh `worktree list` đã thành công. Khi đọc lại gói, `tarfile.TarError` cũng nằm ngoài cả nhóm ngoại lệ tại 726 và nhánh `OSError` tại 869 và 912. Nếu xảy ra, nó thoát trước lúc ghi biên nhận. Việc bỏ prune đã khép hồi quy xoá gitdir sau một `D8.doc`.
- `git diff` lỗi trong bước sao lưu được nâng thành `OSError` và ghi `loi`/rc 4, đúng mô tả mới. `ls-files` lỗi ở đó đi đường `Dung` rồi `D8.doc`. Lần ghi `status.txt` ở 605 lấy riêng stdout, bỏ rc. Lỗi ở gương, đọc danh sách worktree, nhánh cục bộ và duyệt gói cũ có thể thoát qua đường chung đã khai. Đường ghi tệp biên nhận ở 1031 cũng có thể lỗi sau khi các mục đã được gỡ.

**CHỜ ĐIỀU PHỐI ĐO.** Trên Python 3.14, chạy với tài khoản thường và một gốc nằm dưới thư mục không có quyền search, cạnh gốc tốt. Lặp với ACL chặn stat gitfile của một clone. Dự đoán chắc cao về việc không ghi `D8.doc` nếu pathlib trả `False`; cần đo quyền và nền cụ thể. Kiểm chuẩn hoá từng worktree bằng một đường đăng ký không còn phân giải được, có clone đối chứng. Nếu `resolve` ném thì chắc chắn lượt thoát trước vòng. Để phân biệt lỗi đọc lại của riêng ứng viên với lỗi bước chung, dùng clone có thay đổi, ép lần đọc tar của nó nhận gói cụt để ném `ReadError`, cạnh clone sạch. Theo mã, ngoại lệ này làm mất biên nhận toàn lượt. Đối chứng gói cũ tên hợp regex nhưng tháng 13 và tệp đầu ra biên nhận không ghi được để kiểm các đường chung, không suy diễn chúng là hồi quy của r3.

**Vá theo lớp.** Phân biệt mục vắng với mục không đọc được, bắt lỗi từ khi diễn giải đường của từng ứng viên tới khi đọc lại gói, và giữ phân biệt `D8.doc` với `loi`/rc 4. Ghi đúng hành vi fail-closed có biên nhận của `--giu`, những bước vẫn chạy sau đó, và các điểm thoát ở bước chung. Ca kiểm phải khẳng định trạng thái của mục lỗi, của mục lành và biên nhận cuối lượt.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot` · Phép dò có thể báo phục hồi được khi thiếu dữ liệu ở đúng ứng viên

`san7_wp2141.py:60–75` hiện mở cả đích symlink, nhưng ghép thành một luồng byte mọi tệp ở toàn bộ thư mục sao lưu, mọi nội dung trong tar và mọi đích liên kết. Sau đó tìm chuỗi con trong luồng đó. Với `lk-trong`, mốc chỉ là `a`. Đọc lại các gói vừa tự chạy trên B/T cho thấy cả hai thật sự có thành viên symlink `lk -> a`, đồng thời riêng `manifest.json` ở cả hai gói cũng đã chứa byte `a`. Vì vậy ngay cả khi phép dò bỏ thành viên `lk` hoặc archive thiếu symlink, cột vẫn có thể báo `KHONG`. Cùng lớp gồm khớp chuỗi trong gói ứng viên khác, trong tên/mốc của tệp trạng thái, trong một thành viên khác, hoặc vắt qua hai nội dung ghép liền. `MAT` trên ca không cài mốc như `partial` cũng không phải kết luận mất dữ liệu.

A2 và G6 đã có phản chứng thật cho ba ref riêng và prune. Đối với F02, `m14g` có kho trong `gd/modules/con` và kho có `commondir` ở một thư mục con bình thường. Thiếu phản chứng phân biệt loại đúng gitdir của ứng viên với bỏ nhầm kho ở `gd/.git`. Đối với F03, log xanh `m12m` không phân biệt được `False` do không thể stat với `False` do mục thực sự vắng, và danh sách A2 không đối chiếu lời khai về `--giu` dù đã có ca `m13b`.

**Vá theo lớp.** Dùng `ban_va` của đúng mục để chọn gói, đọc lại đúng đường và kiểu thành viên, so toàn bộ byte hoặc đích liên kết. Cho ca thiếu mốc trạng thái riêng. Giữ ba đột biến ref và đột biến prune. Thêm phản chứng liệt kê tại F02/F03 để ca có thể đỏ khi đúng cam kết bị phá.

## BẢNG LỚP

| Lớp | Finding lượt này | Lần hết lượt 2 → hết lượt 3 | Kết quả |
|---|---|---:|---|
| `neo-commit-bi-xoa-cung-clone` | F01 lượt trước | 4 → 4 | Đóng. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 · P2 | 4 → 5 | Mở. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · P2 | 4 → 5 | Mở. |
| `nghiem-thu-khong-phu-tung-chot` | F04 · P2 | 4 → 5 | Mở. |

Mỗi lớp trên có 2 lần kế thừa và 2 lần từ lượt 1–2 của wp2141. Đối chiếu ba bản ghi wp2134 với phần kế thừa từ wp2127 xác nhận đủ 13 lớp đưa sang wp2141. Chín lớp còn lại giữ ở 2: `pham-vi-chot-giu-thu-muc`, `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `khoi-phuc-ten-tam-khi-do-kho-muon`, `mo-ta-pham-vi-bo-kiem-trong-issue`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro`. Các finding còn mở của wp2134 lượt 3 ở đường `D8.muon` đã bỏ khỏi gói.

Lượt này có 0 P0, 0 P1, 3 P2, 0 P3. Tỷ lệ đóng lớp lượt 1 → 2 là 0/4 và lượt 2 → 3 là 1/4. Ba lớp xuất hiện lần thứ năm và hai chuyển tiếp liên tiếp dưới 50% đều chạm dừng cứng của ADR-0069 Q4. Điều phối áp đường tách Q3 mục 2 cho wp2141. Kết quả các finding được xác định theo hậu quả và ranh giới nghiệm thu.

## ĐỐI CHIẾU G1–G6 VÀ GIỚI HẠN

| Điều khoản | Đối chiếu với bản vá |
|---|---|
| G1 | `xoa_chi_doc` (747–762) khớp quyền `DELETE`, share 7, `OPEN_EXISTING`, `OPEN_REPARSE_POINT`, lớp 21, cờ 0x13, bộ đệm 4 byte và đóng handle trong `finally`. Nhánh clone ở 864–868 gọi `go_clone`; worktree vẫn dùng Git và thư mục thường vẫn dùng `rmtree`. Mục tiêu chỉ tác động tên bị chặn được kiểm bằng giả lập Linux, kết quả nền thật theo mục Windows. |
| G2 | 651–655 dùng một `lstat`, nhận symlink và tag junction. 765–778 tỉa thư mục con là liên kết hay lỗi `lstat`, đếm tệp còn lại. 781–798 chỉ đếm ở lỗi Windows đủ điều kiện đầu tiên, giữ giới hạn dưới gốc, kiểu `str`, các tên đã thử và lỗi gốc kèm nguyên nhân phụ. |
| G3 | 688–730 quét từng gốc và mục, dùng `D8.symlink`, loại worktree đã biết khỏi danh sách clone, kiểm đích sao lưu trước sửa, rồi khử trùng cặp đường/loại và xử lý mỗi ứng viên. `OSError` tại sao lưu/đọc lại/gỡ đi đường `loi` như B. `co_loi()` chỉ đếm `loi`; `D8.doc` riêng không làm rc 4. 918–937 bỏ prune. Các khác biệt giữa lời khai, ngoại lệ bắt được và lỗi chung ở F03. |
| G4 | 680–685 bỏ đúng LF hoặc CRLF Windows, giải mã bằng `fsdecode` rồi `realpath`; 801–814 so `normcase`, nhận hai cột porcelain và xét tám dấu `rebase-merge`, `rebase-apply`, `MERGE_HEAD`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`, `sequencer`, `BISECT_LOG`, `SQUASH_MSG`. 815 nhận `S` hoặc chữ thường từ `ls-files -v` khi đường còn `lexists`. 847–859 đặt `D8.lon` trước `D8.index`, dùng cùng chốt cho chạy khô và thật. 543–563 hỏi đúng ba namespace riêng qua Git, kiểm commit ở gương và tới được từ ref máy chủ. 657–677 bỏ `FileNotFoundError`, tỉa liên kết và nhận dấu kho con không phân biệt hoa/thường. Phạm vi thật của phép loại gốc gitdir còn hở ở F02. |
| G5 | 531–536 lấy `ls-files -z` và giữ byte bằng `fsdecode`, rc Git lỗi thành `Dung(3)`. 848–849 lọc `lexists` trước khi tính kích thước, gồm ignored. 610–615 lưu danh sách bằng `surrogateescape` và tar theo tên gốc. 1029–1034 dùng `backslashreplace` cho biên nhận tệp, còn stdout dùng luồng `_utf8()` như khai. |
| G6 | Sáu ca thêm và ca `m12f` sửa đúng tên. `m12m` kiểm lỗi ở resolve/is_dir/iterdir, junction và trùng nguồn. `m14g` kiểm kho lồng bình thường/ignored/bare, submodule clone/worktree, admin, commondir, liên kết, chữ ký thiếu, mục mất và lỗi đọc. `m14h` kiểm sáu thao tác thật có porcelain sạch, ba ref giữ commit khác HEAD, index hỏng, worktree dời và gitdir còn, cùng worktree sạch được gỡ. 71 ID A2, ca đích và neo khớp mã/log. Lỗ hổng phản chứng ở F04. |
| Giới hạn · dữ liệu | `sao_luu_git` lấy diff HEAD và tệp chưa theo dõi, đọc lại archive HEAD + patch + tar và so kiểu/nội dung tệp hoặc đích symlink. `tep_trong` bỏ metadata `.git` ở gốc, thư mục rỗng và tệp đặc biệt. Chốt chuẩn bị giữ index và trạng thái Git theo G4. Các phần riêng được chủ kho miễn có kết quả như B; F02 thuộc phần chủ kho giữ. Các sai khác Git không báo do filter, xuống dòng, quyền, mốc giờ hay gitlink được khai trong giới hạn. Sparse checkout thiếu đường trong cây đọc lại có thể thành `loi`. |
| Giới hạn · vận hành | T giữ thêm UU, submodule đã init và chữ ký giống kho con. Gốc clone do người dùng chỉ rõ vẫn resolve liên kết, mục con qua `la_lien_ket`. Worktree đã mất đường vẫn còn bản ghi và được báo riêng. Worktree khoá tay gặp Git từ chối một lần `--force` tại 864–871, ghi `loi`/rc 4 khi tới bước gỡ. Các trường hợp bị kho ngoài trỏ tới thuộc #2142. Lời khai về lỗi chung cần hiệu chỉnh theo F03. |

## BẢNG SĂN

| Hướng độc lập | Dấu vết và kết quả |
|---|---|
| Commit chỉ còn ở ref riêng | 543–563, ba cặp san7 tự chạy và ba đột biến `neo_bo_ref_*`. T giữ cả ba namespace. Log san7 cho đối chứng nhánh, tag, stash, HEAD rời và kho có worktree phụ. Backend reftable chưa tự đo trên Git 2.43.0. |
| Index, cờ che và thao tác dở | 801–816, `m14f/m14h` tự chạy. Log san7 có `merge-msg[-wt]`, `squash[-wt]`, `pick[-wt]`, `bisect-wt`, và kiểm nháp theo quyết định mới. |
| Kho khác thực sự nằm trong vùng gỡ | 669–677, `m14g` tự chạy, san7 có kho lồng, ignored và submodule. Trường hợp bị trừ nhầm khỏi gốc gitdir **CHỜ ĐIỀU PHỐI ĐO** ở F02. |
| Giữ gitdir của worktree không đo được | So B và T tại cuối `xu_ly_nhanh_cuc_bo`. Tự chạy `doi-cho-wt`, `m12f`, `m14h` và đột biến trả lại prune. Gitdir còn, clone/worktree lành trong ca vẫn được xử lý. |
| Đọc đường và ranh giới lỗi | 508–515, 695–730, 1016–1035. Tự chạy `m12m/m12f` và `m13b` trên B/T. Các lỗi pathlib, đầu đọc tar và bước chung **CHỜ ĐIỀU PHỐI ĐO** ở F03. |
| Gói, ignored, đường ngoài UTF-8 và đọc lại | 531–536, 566–648 và 848–862. Tự chạy `m13f`, `m14`, `m14b/c/f`, đọc đường và kiểu thành viên tar của `lk-trong` trên B/T. Tự chạy `partial`, kiểm kết quả gỡ đối chứng sạch. |
| Windows, handle, hardlink và reparse | 651–655, 747–798. `m12m/m14d/m14e` tự chạy trên Linux. Phân loại M3 và miễn đo Windows ở mục riêng. |
| Khả năng làm nghiệm thu đỏ | A1 đúng T, đỏ đối chứng B. So 71 ID/neo/ca đích với log, tự giết bốn đột biến mới. F04 có đối chứng `manifest.json` và miền còn thiếu của `m14g/m12m`. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Nhận dạng | HEAD `73efce5bee163cd4bc27a31d3535073650795cf3`; SHA-256 của tệp và blob đặc tả `20ed37a187a4325e9cf424b8afc1dfc2b7894107aa98ba1e745287cd9a9ded2f`. SHA-256 bản vá `8f5e3b26169249d0446e2e403b39e83d66016a94da6b5c1cad53a1c475654a67`. |
| A1 tự chạy, T và B đối chứng | `bash a1.sh` với đường tuyệt đối trả `A1 DAT f34bc9bd80ebd2550a5cd8d9aaba598463a67905`. Dùng B ở vị trí T cho `A1 DO` với cây B `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Cả hai rc 0 theo script, tiêu chí xét marker. A1 kiểm bốn blob và mode `100644`. Shell ngoài đã export `TMPDIR`, `env -i` của A1 dùng thư mục tạm mặc định bên trong. |
| Sáu ca bắt buộc trên T | Chạy song song bằng `python3 -B ops/don_rac_test.py --mot-ca`: `m12m_lien_ket_va_muc_khong_doc_duoc`, `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14f_giu_noi_dung_chi_index_co`, `m14g_giu_kho_con_ben_trong`, `m14h_giu_thao_tac_dang_do`, `m12f_git_loi_khong_phai_head_roi`. Từng ca rc 0. |
| Các ca tập trung còn lại | Tự chạy `m12b`, `m13f`, `m14`, `m14b`, `m14c`, `m14e` và `ci1` với Python tuyệt đối/PATH không có Git. Từng ca rc 0. `m13b` đối chứng trên B và T đều rc 0. |
| Đột biến | 71 ID trong A2 khớp 71 ID `GIET` trong `do-san/dot-bien.log` (259 giây). Mỗi neo có một lần xuất hiện và từng ca đích đã đăng ký. Tự chạy bốn ID `neo_bo_ref_bisect`, `neo_bo_ref_rewritten`, `neo_bo_ref_worktree`, `may_prune`, đều `GIET` đúng `m14h`. |
| Số liệu | Đếm mã T được 101 ca, 314 đột biến chính, 7 tự kiểm phân hạng. `do-san/ca.log` có 102 lượt rc 0, trong đó `ci1` chạy hai chế độ. 49 bố trí san7 đủ tên trên cả KB và A, không hàng nào cho thấy T gỡ khi B giữ trong mẫu này. Script san7 giao kèm khớp byte với bản trong kho. |
| San7 tự chạy | Tám cặp B/T: `rewritten-wt`, `refbisect-wt`, `refwt-wt`, `doi-cho-wt`, `nhap`, `nhap-wt`, `lk-trong`, `partial`. Lệnh `PYTHONPATH=<cây>/ops python3 -B san7_wp2141.py <cây>/ops/don_rac.py <bố trí>` trên Linux, Git 2.43.0, Python 3.13.18. Hai tar của `lk-trong` có `lk -> a`. |
| Kích thước | Tự đo `git diff --numstat B T`: `ops/don_rac.py +143/-23`, `ops/don_rac_test.py +303/-8`; hai tệp, +446. `git diff --check B T` rc 0. Ruff 0.17.8 sạch theo `do-san/a1.log`. |
| ADR-0053 | Dòng khai duy nhất neo `8ab100793df9831505f495543a74044b91c2c9ab`. Blob ADR có tại neo, vắng ở cha thứ nhất. Neo nằm trên first-parent của `origin/master` được giao tại B, kho không shallow. Tính trên ref offline được giao, đạt trần 6 tệp/+450, dư 4 dòng thêm. Độ mới của ref ở lúc cấp lease do phiên cấp lease kiểm trên ref đã fetch. |
| A3 | `not_run` theo ADR-0072. Trọn bộ Linux và `scripts/tl.py --selftest` ở bước sau approve đúng SHA H. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1. Diff mã B..T thuộc packet thay đổi công cụ, không thuộc làn lưu trữ.
2. M3 bước 2. **`required`** vì đặc tả khai `windows: required` và diff Python thêm/sửa dòng chứa `os.name`, `os.sep`, `encoding=`. Phân loại dừng ở bước 2.
3. Kiểm xanh theo M3(a) cần cặp B/H cùng máy, cùng lệnh dựng, đủ ID và kết quả từng ca. Lượt này `not_run` trên Windows, nên (a) chưa có bằng chứng xanh, (b) và (c) chưa tới. Các ca Linux và giả lập là bằng chứng cho logic đã đo. Chủ kho đã miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge cho kế hoạch. Bản miễn cổng gắn với SHA H khi có H. Phân loại vẫn là `required`.

## NGOÀI RANH GIỚI

- Kho khác ở ngoài vùng gỡ bị hỏng vì trỏ vào ứng viên, gồm alternates/shared/reference, remote, submodule, hook, alias và đường đối số. ISSUE-2142 nhận phần này kể cả đường Windows nay gỡ được trọn.
- Theo QUYET-DINH.md, reflog, `ORIG_HEAD`, `FETCH_HEAD`, rerere, bản nháp thông điệp commit, hook, cấu hình và các phần gitdir ngoài danh sách đóng được dọn như B. Một số mục rerere của worktree nằm ở common dir còn sau lượt. Cột `mat` chỉ là tín hiệu về gói sao lưu.
- #2133 nhận lỗi có sẵn ở B ngoài bố trí thông thường, gồm tên worktree/nhánh có ký tự tách dòng và bản liệt kê worktree có byte ngoài UTF-8. Điểm gắn, lượt chạy song song, bộ bọc ngoài kho và đường dài Windows ở ngoài phạm vi theo đặc tả. Giữ byte tên tệp/gitdir ở G4–G5 đã được kiểm trong phạm vi công cụ mới.
- Các bố trí sạch, `partial` và các hàng khác thiếu mốc từ đầu không dùng `MAT` làm chứng cứ mất dữ liệu. Tệp đặc biệt, quyền, mốc giờ và các khác biệt Git không báo đã được khai ở *Giới hạn*.

## GHI NHẬN

- Hai tệp và mode khớp write set ISSUE-2141. So bản vá wp2134 r3 và cây T xác nhận phần handle/đường byte/index có nguồn như mô tả. `D8.muon` và đường đổi tên thử của wp2134 đã bỏ, r3 thêm dò kho con, ref riêng và bỏ prune.
- Theo ADR-0067, E5 không xuất hiện trong diff này. Xét E4 theo hậu quả và điều kiện D8 của ADR-0070: đoạn Windows hoàn tất gỡ sau chốt D8 hiện có, còn F02 có đường gỡ kho con giữ dữ liệu riêng trong gitdir mà chốt chưa nhận ra. Lời khai E4 của toàn gói vì vậy chưa thể xác nhận cho bố trí ấy. Quyết định chủ kho về danh sách đóng và tách ISSUE-2142 đã được đối chiếu tại chỗ. Duyệt đặc tả, lease và miễn cổng trên H là các quyết định riêng với verdict này.
- Đọc và đo offline. `cay-kho`, `cay-B` và `cay-T` sạch theo `git status --porcelain`. Dữ liệu đo ở `tmp` dưới 1 GB. Các bố trí mới chưa chạy đã ghi **CHỜ ĐIỀU PHỐI ĐO**.
