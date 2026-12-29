verdict: changes_requested
reviewed_sha: 58afeb7ef086214853c6ed6797b9c332e3995379
spec_sha256: bc56869a66459f1d326a2cdd493d0970db021c682ec340002f17fe42bf1b83d2

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 1 | Nhãn | Bằng chứng trực tiếp và phần còn mở |
|---|---|---|
| F01 · `neo-commit-bi-xoa-cung-clone` | **VÁ HỜ** | Tự chạy `san7_wp2141.py` ca `refwt-wt`. B gỡ, T giữ `D8.index` vì `refs/worktree`. Chủ kho đã miễn reflog, `ORIG_HEAD`, `FETCH_HEAD` và đặc tả đã ghi rõ. Điều kiện đường tệp duy nhất ở T:801,814 vẫn bỏ lọt ref riêng trong namespace khác hoặc lưu bằng backend khác. |
| F02 · `ban-sao-luu-khong-phuc-hoi-du` | **VÁ HỜ** | Tự chạy `merge-msg-wt`. B gỡ và mất thông điệp, T giữ theo `MERGE_HEAD`. `m14f`, `m14g` và `m14h` đều rc 0. Quyết định về `rerere` đã được ghi đúng. Bản nháp Git còn giữ sau lần commit bị từ chối nằm ngoài tập tên được kiểm và ngoài gói sao lưu. |
| F03 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ SINH LỖI MỚI** | Tự chạy `m12m` và `m12f`, cả hai rc 0. `idx-hong-wt` với B rc 3, T rc 0 có `D8.doc`. `ten-wt` đi đúng đường có dấu nháy ở cả hai bản. Đường mới tiếp tục sau lỗi worktree có thể tới `worktree prune` và gỡ gitdir vừa được báo giữ. |
| F04 · `nghiem-thu-khong-phu-tung-chot` | **VÁ HỜ** | Hai bản script giống từng byte. Tự chạy `lk-trong` ở B/T và đọc cả hai tar, đều có symlink `lk -> a`. Tự chạy `m14h` rc 0 và kiểm danh sách 68 đột biến khớp từng ID, neo và ca đích. Các kiểm hiện tại có thể xanh khi ref riêng, bản nháp Git hoặc gitdir của worktree ghi `D8.doc` bị mất. |

Đã khớp commit và SHA-256 của đặc tả trên cả blob và tệp trước khi đọc bản vá. Đối chiếu r3 của wp2134 xác nhận phần handle và index được lấy lại, còn `D8.muon` đã bỏ. R2 dùng `MERGE_HEAD` để giữ bố trí merge autostash của m14f thay cho dấu `MERGE_AUTOSTASH` riêng ở wp2134 r3. Các số dòng mã dưới đây theo cây T `388ae323b6e9f31bc21fe95b256687c5dc64d3c7`, trừ chỗ ghi B. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`.

## FINDING

### F01 · P2 · `neo-commit-bi-xoa-cung-clone` · Worktree vẫn có thể mất ref riêng mang commit chưa đẩy

`ops/don_rac.py:543–564` đo mọi ref ở clone, nhưng chỉ đo HEAD và nhánh checkout ở worktree. Chốt `DANG_DO` tại 801,814 kiểm tồn tại của đường tệp `refs/worktree`, không hỏi Git ref nào sẽ biến mất theo gitdir của worktree. Các ref dùng chung, kể cả nhánh, tag và stash, còn ở kho chính sau `worktree remove`. Ref riêng `refs/bisect/*`, `refs/rewritten/*` và `refs/worktree/*` sống theo worktree. Dấu `BISECT_LOG` và hai thư mục rebase che các ca bisect/rebase đang diễn ra thông thường, nhưng không che ref còn tồn tại độc lập với thao tác. Backend reftable cũng không biểu diễn `refs/worktree` bằng thư mục đó.

**CHỜ ĐIỀU PHỐI ĐO.** Tạo worktree detached bằng `git worktree add`, commit tệp chỉ có ở đó, dùng `git update-ref refs/rewritten/giu HEAD`, rồi `git switch --detach <commit-đã-neo>`. Xác nhận `git show refs/rewritten/giu:<tệp>`, status sạch và vắng dấu rebase/bisect. Lặp với `refs/bisect/giu`, rồi với `refs/worktree/giu` trên Git hỗ trợ worktree và `git clone --ref-format=reftable`. Đối chứng là `refwt-wt` đang giữ trên backend files. Dự đoán chắc cao đối với hai namespace đầu từ các chốt tại 550–552,801,814. Với reftable cần xác nhận backend và phiên bản khi dựng. Sau gỡ, tên ref không còn dùng để lấy commit. Object còn trong kho chung có thể đọc theo OID trong một thời gian, rồi có thể mất khi GC. Phần này còn neo trong `refs/*` trước khi gỡ, nên quyết định miễn các neo tạm ở F01 lượt 1 không áp dụng.

**Vá theo lớp.** Hỏi Git về ref riêng theo worktree, độc lập backend. Giữ ứng viên nếu có ref riêng sẽ mất và chưa có chỗ giữ bền, hoặc nếu không xác định được tập đó. Kiểm nội dung và ref sau lượt trên mỗi namespace, cộng đối chứng ref dùng chung vẫn còn sau khi gỡ.

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Bản nháp do Git ghi còn sau lần commit bị từ chối nằm ngoài gói

`DANG_DO` bảo vệ merge, cherry-pick, revert, sequencer, bisect, squash và hai backend rebase bằng các dấu tại 801,814. `m14f` tự chạy xác nhận merge autostash đi cùng `MERGE_HEAD`, hai dạng rebase autostash và dữ liệu chỉ còn trong index được giữ. `rr-cache` đã được chủ kho miễn. Còn một đường dùng thường gặp ngoài các dấu ấy. Git để lại `COMMIT_EDITMSG` khi lần commit bị từ chối sau bước soạn thông điệp. Người dùng có thể lấy bản nháp để thử lại. Khi cây sạch và HEAD còn neo, mã 854–874 gỡ ứng viên với `ban_va=null`. Khi cây có thay đổi và gói được tạo, `sao_luu_git` tại 603–633 và `tep_trong` tại 518–523 vẫn chỉ đọc nội dung checkout, nên bản nháp không đi vào gói. Rủi ro áp dụng cho clone và cho gitdir riêng của worktree. Phạm vi miễn của chủ kho không liệt kê bản nháp.

**CHỜ ĐIỀU PHỐI ĐO.** Ở clone và worktree detached cũ đủ D8, chạy `git commit --allow-empty --edit`, nhập thông điệp duy nhất rồi cho editor thoát khác 0. Xác nhận thông điệp tại `git rev-parse --git-path COMMIT_EDITMSG`, porcelain rỗng và HEAD không đổi. Dự đoán chắc cao B/T đều gỡ và mất bản nháp. Lặp với `git commit --amend` bị dừng tại editor, và với commit có thay đổi đã stage bị hook `commit-msg` từ chối để kiểm nhánh có gói. Dùng lần commit đã hoàn tất làm đối chứng vì Git cũng có thể để lại `COMMIT_EDITMSG` cũ. Cùng lớp cần kiểm tệp soạn thông điệp tag/notes được giữ sau khi trình soạn thảo lỗi trên bản Git mục tiêu. Chúng là phép đo mở, không dùng để suy rộng rằng mọi bản Git đều để lại cùng các tệp.

**Vá theo lớp.** Kiểm cả dữ liệu soạn thảo có thể khôi phục sau thao tác thất bại, ngoài các thao tác có lệnh `--continue`. Giữ hoặc đưa bản nháp thực sự vào gói và đọc lại. Thử cả trạng thái Git sạch, trạng thái có gói, và thông điệp cũ đã nằm trong commit để tránh biến mọi clone từng commit thành mục giữ vĩnh viễn.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Giữ worktree lỗi trong biên nhận nhưng vẫn chạy bước có thể xoá gitdir

Vòng ở 721–728 giữ một worktree lỗi và tiếp tục, nhưng 729 gọi `xu_ly_nhanh_cuc_bo`, nơi 938–939 luôn chạy `git worktree prune` khi áp dụng. Lệnh không nhận tập worktree đã được giữ, và kết quả prune không được ghi vào biên nhận. Nếu một worktree đã được đăng ký mất đường dẫn checkout hoặc mất gitfile, phép đọc HEAD tại 820 có thể lỗi trước tất cả chốt giữ. B dừng trước prune (B:698–699,815). T có thể ghi `khong_do_duoc/D8.doc` rồi xoá gitdir đủ điều kiện prune. Dữ liệu riêng ở đó, như index, HEAD rời và ref riêng, có thể mất neo hoặc mất đường khôi phục dù cây checkout đã được chuyển nguyên vẹn. Đây là hồi quy của việc cho lượt chạy tiếp, cả khi tên đường hợp lệ và người dùng chỉ từng dời một worktree cũ bằng trình quản lý tệp trước lượt dọn.

**CHỜ ĐIỀU PHỐI ĐO.** Tạo `git worktree add --detach`, dùng `git add` cho bản nội dung duy nhất và sửa lại tệp sau khi add. Di chuyển thư mục checkout ra một đường khác khi chưa chạy `git worktree repair`. Dùng `git worktree prune -n -v` xác nhận bản ghi cũ đủ điều kiện prune, rồi chạy B/T cùng một clone đối chứng độc lập. Ghi gitdir, `git show :<tệp>` từ checkout đã di chuyển, và biên nhận trước/sau. Dự đoán chắc cao B dừng trước prune, T ghi `D8.doc`, tiếp tục rồi xoá admin nếu phép `prune -n -v` đã xác nhận. Đối chứng khoá tay bằng `git worktree lock` trước khi di chuyển và thêm trường hợp gitfile tạm thời không đọc được. Phép đo cần tách mất gitdir khỏi việc checkout ở tên mới vẫn còn.

Các biến thể cô lập còn hở ở G3:

- `worktree list` thuộc phép đọc chung của kho chính, nhưng mỗi đường worktree vẫn được `Path.resolve()` ngoài vòng bảo vệ tại 695–701. Nếu chuẩn hoá một đường ném lỗi, cả lượt dừng trước vòng. Ca `ten-wt` đã loại nghi vấn về dấu nháy thông thường. Ở Python 3.12, vòng symlink còn có thể làm `Path.resolve(strict=False)` ném `RuntimeError`, ngoài `except OSError` của gốc và mục con. `Path.is_dir/exists` trên Python 3.14 có thể trả `False` cả khi lỗi quyền. Khi đó 705 có thể im lặng bỏ gốc, 713–714 có thể bỏ mục hoặc nhầm gitfile không đọc được thành thư mục thường. **CHỜ ĐIỀU PHỐI ĐO.** Dùng gốc trỏ vòng bên cạnh một gốc thật trên Python 3.12. Trên Python 3.14, chạy không đặc quyền với một tổ tiên thiếu quyền search hoặc ACL làm riêng gitfile không stat được, bên cạnh clone hợp lệ. Chắc về phân nhánh nếu nền trả đúng lỗi/giá trị nêu trên, chưa tự đo các nền này.
- Các lỗi đo trong lúc làm gói không thống nhất. Lỗi `ls-files` ném `Dung` đi ra `D8.doc`, trong khi `git diff` lỗi được đổi thành `OSError` ở 606–609 và bắt chung với lỗi gỡ ở 861–873, ghi `loi` và rc 4. `sao_luu_git` cũng bỏ qua rc của lần đọc `status.txt` tại 605. Guard G3 nói lỗi đo đều là `D8.doc` và rc 0, còn mã tổng trả 4 nếu bất kỳ mục nào có `loi` (131–132,1037–1041). **CHỜ ĐIỀU PHỐI ĐO.** Giữ HEAD đã neo, cho riêng lần đọc `git diff HEAD` hoặc lần status trong bước sao lưu bị lỗi, cạnh clone sạch. Kiểm trạng thái mục, sự tồn tại của cây và nội dung biên nhận. Đây là đối chứng lỗi đọc của gói, tách với `m14c` cố ý làm lệch bản đọc lại.
- Bước hậu kiểm cũng có hai đường thoát ngoài vòng ứng viên. Một thư mục gói cũ có tên khớp regex nhưng ngày vô hiệu gây `ValueError` ở 949–951, hoặc quyền đọc cây sao lưu lỗi tại 944–949, sau khi đã gỡ clone và trước khi viết biên nhận. Gốc/cổng chung có thể được giữ riêng về chính sách, nhưng *Giới hạn* chỉ liệt kê lỗi kho chính/gương lúc bắt đầu. **CHỜ ĐIỀU PHỐI ĐO.** Dựng một gói cũ có manifest, sao chép thư mục ấy thành tên có tháng 13, đặt dưới đích sao lưu ngoài mọi clone. Dự đoán chắc cao B/T đều có thể mất biên nhận sau khi đã gỡ clone khác. Phân biệt ca này với hồi quy prune.

**Vá theo lớp.** Gắn quyết định giữ vào toàn bộ lượt, qua cả cây làm việc và gitdir. Chỉ để bước cuối áp dụng lên danh sách được phép gỡ hoặc hoãn prune khi còn bản ghi chưa đo. Dùng thao tác đọc không đánh đồng lỗi quyền với không tồn tại, bao từng worktree từ lúc diễn giải đường, và tách lỗi đo, lỗi sao lưu/kiểm lại, lỗi gỡ và lỗi chung. Đặc tả cần nêu chính xác các trạng thái và khi nào vẫn xuất được biên nhận.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot` · Đối chứng hiện tại bỏ lọt dữ liệu và gitdir vừa được báo giữ

G6 gọi cả bảy bố trí của `m14h` là thao tác đang dở. Bố trí thứ bảy chỉ tạo một ref riêng trỏ tới chính HEAD (test 1644–1646). Ca xác nhận có dấu và cây còn, chưa đo ref chứa dữ liệu độc lập, backend lưu ref hay admin còn sau cả lượt. `m12f` và `m14h` đặt index hỏng trong worktree còn ở đường đang đăng ký. Chúng chứng minh cô lập lỗi và gỡ đối chứng, nhưng không thể đỏ với hồi quy prune của F03. A2 không có trường hợp bản nháp sau lỗi trong F02. Ca log `refwt-wt` có dữ liệu độc lập và đúng là T giữ, nhưng chỉ quét backend files và một namespace. `m14f` đọc lại blob autostash thật, vẫn xanh khi các trạng thái Git ngoài các dấu đang thử bị mất.

`san7_wp2141.py` r2 đã có ba nhánh symlink. Tự chạy lại `lk-trong` và đọc hai tar xác nhận thành viên symlink và đích `a` dù log cả hai in `mat=MAT`. Phép quét ở script 54–67 tìm chuỗi trong nội dung tệp thường, không kiểm oid/ref, nội dung gitdir còn, hay khả năng phục hồi symlink và đích. Nó cũng không phân biệt dữ liệu `rerere-wt` sống trong common dir với mất theo checkout. Dòng *chua_do_duoc* chỉ đúng về số bố trí và kết quả theo marker, chưa đủ bằng chứng cho câu về mọi thứ B giữ. Khi chạy lại, bản script gốc cần `PYTHONPATH` trỏ tới `cay-T/ops` trong bố trí sandbox này để nạp fixture từ `san_wp2134.py`.

Ranh giới ở dòng 67 cũng loại cả clone tạo bằng `git clone --filter=blob:none`, một cách tạo bản sao thông dụng cho kho lớn. T:714 và 819–874 vẫn nhận và có thể gỡ clone ấy. Ví dụ một partial clone đã checkout và có HEAD neo vẫn có thể giữ bản nháp của F02 chỉ trong gitdir, nhưng tiêu chí hiện tại loại bố trí đó khỏi phép xét mất dữ liệu. **CHỜ ĐIỀU PHỐI ĐO.** Dùng remote cục bộ hỗ trợ lọc, clone qua `file://` với `--filter=blob:none` và lặp ca bản nháp cạnh clone đầy đủ. Dự đoán chắc cao nhánh gỡ giống nhau khi HEAD/checkout đọc được và status sạch.

**Vá theo lớp.** Dựng A2 đỏ trên đúng kết quả quan sát được ở F01–F03 và qua điểm vào CLI. Đo ref/OID, bản nháp đọc được, gitdir còn, biên nhận và clone đối chứng sau toàn lượt. Mỗi hàng về gói cần kiểm loại tệp và đích liên kết, rồi phục hồi từ HEAD cộng gói khi có gói. Đưa partial clone thông dụng vào phạm vi, hoặc ghi điều kiện kỹ thuật cụ thể cần giới hạn. Thu hẹp câu khai về log tới đúng đại lượng đã đo và giao lệnh chạy lại có đường import rõ. Giữ tiêu chí A1 theo marker và A3 trên đúng H sau approve.

## BẢNG LỚP

| Lớp kế thừa | Lượt 2 | Số xuất hiện trước → sau | Cách đóng hoặc bằng chứng |
|---|---|---:|---|
| `neo-commit-bi-xoa-cung-clone` | F01 · P2 · mở | 3 → 4 | Giữ ref riêng theo ngữ nghĩa Git trên mọi backend thuộc phạm vi. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 · P2 · mở | 3 → 4 | Đọc lại được dữ liệu người dùng trong gitdir còn sau thao tác thất bại. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · P2 · mở | 3 → 4 | Quyết định giữ chi phối cả gitdir cuối lượt. Đối chiếu lại mọi đường lỗi đo. |
| `nghiem-thu-khong-phu-tung-chot` | F04 · P2 · mở | 3 → 4 | Ca đích và phép đo trước/sau có đối chứng âm cho F01–F03. |
| `pham-vi-chot-giu-thu-muc` | Không mở | 2 → 2 | `D8.muon` đã bỏ. Prune sau khi cô lập lỗi thuộc F03. |
| `xoa-tac-dong-dich-lien-ket` | Không mở | 2 → 2 | T:747–798 và m14d/m14e. Cờ handle và trường hợp hardlink được xem trong phạm vi số đo ở chốt Windows. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Không mở | 2 → 2 | ISSUE-2142 nhận phần kho khác mất phụ thuộc. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Không mở | 2 → 2 | Hết đường đổi tên tạm để đo kho mượn. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | Không mở | 2 → 2 | ISSUE-2141, quyết định về bốn mục miễn và write set khớp phạm vi packet. |
| `mo-ta-ngoai-le-bo-boc` | Không mở | 2 → 2 | Đặc tả xét đường gọi thẳng. #1997 nhận đường bọc. |
| `phan-giai-lenh-gia` | Không mở | 2 → 2 | Tự chạy `ci1` bằng Python tuyệt đối với PATH không có Git, rc 0. |
| `nhan-dang-loi-windows-m14` | Không mở | 2 → 2 | m14d/m14e đi qua lọc đường, số lần thử và nối nguyên nhân. |
| `chay-kho-khong-co-bien-ghi-ro` | Không mở | 2 → 2 | m14h có đối chứng chạy khô và áp dụng. Vấn đề prune/biên nhận thuộc F03. |

Tổng 13 lớp kế thừa theo Q3. Bốn lớp mở, 0 P0, 0 P1, 4 P2, 0 P3. Đã đọc verdict dừng của wp2134 và `so-dung-3.yaml`. Bốn finding còn mở của lượt ấy thuộc đường `D8.muon`. `so-xet-lai-1.yaml` neo lượt 1. Bốn lớp ở lần thứ tư cần mục `xet_lai_cach_lam` mới neo `dac_ta/2` tại điều phối theo ADR-0069 Q4/Q6. Chưa có lớp nào lên lần thứ năm. Tín hiệu hội tụ lần chuyển `dac_ta/1 → dac_ta/2` là `0/4 = 0%`. Hiện có một chuyển tiếp dưới 50%. Đây là lời gọi đã thấy thứ nhất cho revision 2, lượt đặc tả thứ hai của packet và revision thứ hai đã review. Bản ghi verdict này giữ ID của các finding đang mang sang theo Q5.

## ĐỐI CHIẾU G1–G6 VÀ GIỚI HẠN

| Cam kết | Đối chiếu với mã và phép đo |
|---|---|
| G1 · API và điểm gọi | T:747–762 dùng `DELETE=0x10000`, share 7, `OPEN_EXISTING=3`, `OPEN_REPARSE_POINT=0x200000`, lớp 21 và DWORD 0x13 dài 4 byte. Mở handle lỗi ném `OSError`, handle hợp lệ đóng qua `finally`. Không có lệnh đổi cờ tệp. T:861–874 thử gói khi status bẩn, rồi clone đi qua `go_clone`, worktree qua Git. m14e xác nhận lời gọi bằng giả lập Linux. |
| G2 · Đếm và lỗi gốc | T:651–654 lstat một lần, đọc mode và junction tag. T:765–798 tỉa thư mục con liên kết hoặc lỗi lstat, cộng số tệp, tính trần một lần sau lỗi đầu tiên hợp lệ. Bộ lọc nền, kiểu str, tiền tố, tập tên và số lần thử đều có. Lỗi phụ được nối vào `PermissionError` gốc, m14d tự chạy kiểm cả identity. |
| G3 · Gốc, mục con, ứng viên | T:702–728 đúng thứ tự `resolve`, liệt kê, `la_lien_ket`, kiểm gitfile, chặn đích sao lưu trong cây và khử trùng theo cặp. `--goc-clone` là symlink/junction được theo như B. Có cùng thông báo và cắt ghi chú khi ngoại lệ đi đúng handler. Các đường trước, trong và sau vòng có ngoại lệ thực tế nêu ở F03. |
| G4 · Index, đường, kho con và thao tác dở | T:657–685,801–816 và 850–856 khớp `fsdecode`, bỏ LF/CR Windows, realpath/normcase, hai cột status, thứ tự sau `D8.lon`, `os.walk(onerror)` và tỉa nhánh. Nhận `.git` hoặc `head` cùng `objects/commondir`, xét cây và admin cho worktree, dùng `lexists` cho cờ và danh sách đóng. Giới hạn ngữ nghĩa danh sách thuộc F01/F02. |
| G5 · Đường theo byte | T:531–540,603–615,850–852,1035–1038 khớp delimiter NUL, `fsdecode`, ignored, lọc `lexists` lúc tính cỡ và hai error handler khi ghi. Bộ lọc không áp vào lần đọc danh sách khi làm gói. `stdout` qua `_utf8` thay byte lỗi như B. m14f có ca đối chứng giải gói, đọc nội dung và giữ đúng tên byte trên Linux. |
| G6 · Ca mới/sửa, số lượng | Sáu ca mới, sửa `m12f`, `m12m` có ba lỗi gốc, `m14g` có kho lồng/ignored/bare, submodule ở checkout và admin, `commondir`, liên kết, dấu đứng lẻ, mục vừa mất và lỗi đọc/Git. `m14h` có bảy dấu với porcelain rỗng, index hỏng và ca được gỡ. Số dấu và mutation log khớp, phạm vi ngữ nghĩa và điểm mù ở F04. |
| Giới hạn · kho khác và `--giu` | Gói không có `D8.muon`. Phụ thuộc kho khác có thể hỏng như B, Windows đi xa hơn vì retry xoá tệp chỉ đọc. ISSUE-2142 nhận tác động ấy. `--giu` so đường chuẩn hoá, nhánh và SHA tại T:508–515,733–738,834–836. |
| Giới hạn · gitdir và gói | `QUYET-DINH.md` xác nhận bốn mục miễn. Log phân biệt `reflog` còn `ORIG_HEAD`, `orig-moi` chỉ còn reflog và `fetch-head` không cập nhật ref. Hook/cấu hình riêng, thư mục rỗng, metadata, tệp đặc biệt và biến đổi Git không báo đúng phạm vi gói tại 518–523,566–581,603–633. Sparse sạch có thể gỡ (m14f), sparse bẩn làm lệch bản dựng ghi `loi` khi so cây. Câu khái quát về gitdir cần khớp các chốt riêng và phần dữ liệu chưa có trong quyết định, như F01/F02. |
| Giới hạn · nền và lỗi | Giữ thêm xung đột UU, submodule đã init, dấu kho con dương tính giả, đúng T:669–676,807–815. Lỗi tiền đo ở kho chính/gương đi đường chung, khoá tay giữ nhờ Git từ chối một `--force`. Trường hợp ấy ghi `loi`, rc 4 nếu biên nhận viết thành công. Lỗi ngoài mô tả ở F03. #1997/#2101 nhận đường dài, song song, bộ bọc và hạ tầng Windows như đã ghi. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và kết quả |
|---|---|
| Neo bền của clone và ref riêng của worktree | T:543–564,801,814. Stash, tag, nhánh và detached có đối chứng `D8.neo` ở san7. Tự đo `refwt-wt`. Namespace còn lại/backend khác **CHỜ ĐIỀU PHỐI ĐO** ở F01. |
| Nội dung Git đang soạn hoặc đang giải xung đột | T:801–816. Tự đo `merge-msg-wt`, m14f/h rc 0. Log san7:63–74 cho merge/squash/pick và phần miễn. Bản nháp **CHỜ ĐIỀU PHỐI ĐO** ở F02. |
| Bảo toàn gitdir sau lỗi và cuối lượt | T:721–730,820,938–939 đối chiếu B:698–699,815. Tự đo `idx-hong-wt`, m12f, m14h. Prunable và biên nhận cuối lượt **CHỜ ĐIỀU PHỐI ĐO** ở F03. |
| Đường ứng viên, lỗi đọc, tên Git | T:695–728 và m12m tự chạy. `ten-wt` B/T đều gỡ ở đúng tên có dấu nháy. Khác biệt quyền/phiên bản pathlib **CHỜ ĐIỀU PHỐI ĐO** ở F03. |
| Cây repo lồng, bare, submodule, admin | T:651–685,811–813, m14g tự chạy và san7:60–62,82–83. T giữ kho con thật và bố trí dương tính giả đã khai. Kho khác trỏ vào ứng viên thuộc #2142. |
| Gói, ignored, độ lớn và đọc lại | T:603–633,850–856. m14/m14c/m14f tự chạy. Log A2 có m13f và hai mutation ignored. Đọc hai tar `lk-trong` xác nhận kiểu và đích symlink, qua đó phân biệt marker với mất dữ liệu. |
| Hardlink, reparse và giới hạn retry | T:747–798, m14d/m14e tự chạy. Xác nhận cờ handle và lỗi gốc theo giả lập. Phần đo Windows thật được chủ kho miễn. |
| Khả năng phản chứng của nghiệm thu | A1 tự đo B âm, T dương. 68 ID log khớp danh sách A2 và từng neo/ca đích. Đường còn xanh dù có vi phạm nêu ở F04. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Nhận dạng | HEAD, blob và byte tệp đặc tả khớp hai giá trị đầu verdict. Băm bản vá tại commit là `30fdec92c7186b06aebe9cd63757ec2840ba001849ec515e7aa4e9169b5b17b2`. Hai mode `100644` và bốn blob B/T khớp đặc tả. |
| A1 tự chạy | `bash a1.sh` với đường tuyệt đối và T cho `A1 DAT e28610e1d8ae5766fc2467621f7f34d2f9e39fdd`. Đối chứng dùng B làm T cho `A1 DO`, cây B `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Cả hai rc 0 theo thiết kế xét marker. Shell ngoài đã export TMPDIR. `env -i` của A1 làm `mktemp` nội bộ dùng chỗ tạm mặc định. |
| Sáu ca bắt buộc chạy song song trên T | `m12m_lien_ket_va_muc_khong_doc_duoc`, `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14f_giu_noi_dung_chi_index_co`, `m14g_giu_kho_con_ben_trong`, `m14h_giu_thao_tac_dang_do`, `m12f_git_loi_khong_phai_head_roi`: rc 0 từng ca. |
| Ca tự chạy thêm | m14, m14c, m14e và ci1 với Python tuyệt đối và PATH không có Git đều rc 0. Git 2.43.0, Python 3.13.18 trên Linux. |
| Log và số đăng ký | `ca.log` có 102 lượt rc 0, 101 ID và duy nhất ci1 chạy hai chế độ. `dot-bien.log` ghi 68 GIET phân biệt, 235 giây. Đối chiếu độc lập đủ 68 ID A2 xuất hiện trong `DOT_BIEN`, mỗi neo khớp một lần và mỗi ca đích đã đăng ký. Đếm từ mã T có 101 ca, 311 đột biến chính, 7 tự kiểm. Phép tự chạy chỉ gồm các ca tập trung. |
| San7 | Log đủ 43 tên khác nhau cho mỗi B/T. Tự chạy lại 5 cặp `refwt-wt`, `merge-msg-wt`, `idx-hong-wt`, `ten-wt`, `lk-trong`. Lệnh là `PYTHONPATH=<cay-T/ops> python3 -B san7_wp2141.py <don_rac.py của B hoặc T> <tên ca>`. Phân biệt kết quả tự đo với các bố trí mới ghi `CHỜ ĐIỀU PHỐI ĐO`. |
| Kích thước | `git diff --numstat B T`: `ops/don_rac.py +143/-19`, `ops/don_rac_test.py +304/-8`, 2 tệp, +447. `git diff --check B T` rc 0 tự đo. Ruff 0.17.8 sạch theo log giao. |
| Áp trần ADR-0053 | Dòng neo duy nhất ghi `8ab100793df9831505f495543a74044b91c2c9ab`. Blob ADR có tại neo, vắng ở cha đầu, neo nằm trên first-parent của `origin/master` được giao tại B, kho không shallow. Theo cây nền được giao thì đạt 6 tệp/+450, dư 3 dòng thêm. Độ mới của ref lúc cấp lease cần đối chiếu ở phiên cấp lease, vì phép đo này dùng ref offline. |
| A3 | `not_run` theo thứ tự ADR-0072. Bộ đầy đủ và `scripts/tl.py --selftest` chờ đúng H được approve. |

## CHỐT WINDOWS

1. M3 bước 1, không thuộc làn lưu trữ. Đối tượng là diff mã B..T cố định trong đặc tả.
2. M3 bước 2, **required**. Đặc tả dòng 25 khai `windows: required` và diff Python thêm/sửa `os.name`, `os.sep`, `encoding=`. Dừng phân loại ở đây. Bước 3 và 4 không áp dụng.
3. Theo M3(a), chưa có cặp B/H Windows cùng máy với báo cáo theo từng ID. Linux và giả lập không đủ bằng chứng để chốt xanh. M3(b) và (c) chưa có dữ liệu để xét. Chủ kho đã miễn đo Windows và CI Windows cho kế hoạch, cùng `full_mutant_audit` và CI hậu merge. Miễn cổng phải neo đúng H khi có H. Giữ nguyên phân loại `required`.

## NGOÀI RANH GIỚI

- Kho ngoài ứng viên hỏng do mất alternates, đối tượng dùng chung, remote, submodule, hook, alias hoặc đường đối số. ISSUE-2142 nhận phần này kể cả khi Windows gỡ được trọn.
- Theo quyết định chủ kho, bỏ dữ liệu chỉ còn qua reflog, `ORIG_HEAD`, `FETCH_HEAD` hoặc `rerere` là được phép. `rerere` của worktree có thể nằm ở common dir vẫn còn, nên marker của san7 không xác nhận mất phần ấy.
- Giới hạn #2133 gồm tên worktree/nhánh có ký tự tách dòng, byte ngoài UTF-8 trong bản liệt kê worktree và biến thể có sẵn ở B ngoài bố trí thường. Khác với đường giải mã byte cho tệp hoặc gitdir ở G5. Loại trừ điểm gắn, tiến trình song song, bộ bọc và đường dài Windows theo phạm vi đã giao.
- Các hàng `sach`, `exec`, `ten-wt`, `idx-*`, `head-*`, `squash*`, `pick*`, `bisect*` và `lk-*` thiếu mốc ở ít nhất một trạng thái nên không dùng chữ `MAT` để chứng minh mất. Với `lk-trong`, đã kiểm trực tiếp kiểu và đích của thành viên tar.

## GHI NHẬN

- Đặc tả, bản vá và write set chỉ có hai tệp mã/test như ISSUE-2141 duyệt. Mã lấy đường handle và dữ liệu từ wp2134 r3, đã bỏ `D8.muon`. Tự chạy ca cô lập lỗi thực của Git và đối chiếu các call site cho thấy mức cải thiện đã nêu trong bảng đầu.
- ADR-0067 xét theo hậu quả. Không thấy thay đổi thẩm quyền E5. Gói công bố không chạm E4, nhưng đường prune đến được trong F03 có thể xoá ref và index riêng của mục chưa qua D8. Cần khép đường đó trước khi xác nhận lời khai E4. Việc chủ kho chấp nhận phần reflog/`ORIG_HEAD`/`FETCH_HEAD`/`rerere` và tách ISSUE-2142 có căn cứ cục bộ. Các quyết định duyệt băm, lease và duyệt hoặc miễn trên H được đặc tả giao chủ kho, review này không đại diện cho các quyết định ấy.
- Đối chiếu cục bộ, không gọi GitHub. Các cây `cay-kho`, `cay-B`, `cay-T` đều sạch theo `git status --porcelain` sau phép đo. Dữ liệu đo trong `tmp` dưới 1 GB.
