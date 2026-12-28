verdict: changes_requested
reviewed_sha: bc442f2366e5cfd8c781fe1befced59c9596ab20
spec_sha256: 5b139d44060f3669aad11b78fb3b89a17a24449b3050129ea7d4883f9ee9147d

# Review đặc tả wp2106 r2 · lượt 2

Đã xác nhận HEAD và SHA-256 của cả blob tại commit lẫn tệp đặc tả. Cây đặc tả là `176bf5ff8e9a84eb9e47ec077455e48325e641c3`. B = `0880408e1f24dc91027d0df2446ce6c5e166eb26`, cây `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. T mẫu = `9a3c36a03eb9d29481fa4be8e45b59095cf8323d`, cây `6486baa2424b5041e9e0fb625dc69ef4026877d6`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng |
|---|---|---|
| F01 | VÁ HỜ | `san.log` trên T cho thấy sáu bố trí mất phụ thuộc ở r1 đều còn đọc được Git sau dọn. Năm ca giữ đúng nguồn, ca CR giữ ở chế độ không xác minh được. Tôi kiểm cách thu đường ở 670–737 và chạy lại `m12n` trên T. Lớp vẫn mở vì bỏ sót gitdir có `commondir` khi gitdir là thư mục thật và làm mất chặng khi chuẩn hóa `..` trước khi đọc liên kết. Xem F01. |
| F02 | VÁ HỜ | Tôi chạy lại `m12nc` và các nhánh `valid-gitfile-suffix`, `valid-commondir-suffix`, `ordinary-signature`, `ordinary-dotgit`, `nul-alt`, `nul-gitfile`, `nul-commondir`. Gitfile/commondir có dòng trắng không còn giữ oan `z_dat`, dấu hiệu dữ liệu thường được bỏ qua, NUL trong alternate không văng traceback. Hai ca NUL ở ứng viên trực tiếp vẫn dừng rc 3 trước chốt, đúng ngoại lệ đã khai. `ordinary-dotgit` vẫn giữ cả các ứng viên độc lập. Mã còn thu liên kết hook/cache và đường alternate thô không được Git xác nhận. |
| F03 | VÁ HỜ | Đã có worktree/commondir, gitdir quản trị, gốc lồng, chạy khô thường và ca biên nhận lỗi. Tôi đọc từng phép khẳng định ở 1366–1486 và đối chiếu danh mục đột biến theo tên. Thiếu khóa cho cache một lần, đường raw riêng của `commondir`, và trạng thái đúng của `z_dat` khi alternate có NUL. |
| F04 | ĐÃ VÁ THẬT | Tôi so `boc.py` với bản đi kèm log và tự chạy lại `boc-chuyen-tiep`, `boc-thuong`, `thang-phan-sot`, `boc-phan-sot`. `*con` truyền đúng `lay_pt` cho hai hàm gốc. Đường thẳng giữ phần sót, còn nhánh riêng của bọc ghi `da_lam`, Git bên mượn 0→128. Mục Giới hạn và `pham_vi_e` đã kể đúng ngoại lệ này. |
| F05 | ĐÃ VÁ THẬT | Tôi đếm năm biên nhận Q5 của wp2100, loại `dac_ta-4` vì approve, rồi cộng 10 lớp mang từ wp2056 theo mục kế thừa wp2100 r5. Hai lớp thêm là `mo-ta-pham-vi-bo-kiem-trong-issue` (`dac_ta-1`, `dac_ta-2`) và `mo-ta-ngoai-le-bo-boc` (`dac_ta-1`, `ma-1`). Tập đúng 12 lớp, mỗi lớp đi vào wp2106 với hai lần. |

## FINDING

### F01 · P2 · `kho-muon-doi-tuong-khong-duoc-giu` · Chốt có thể gỡ nguồn trong khi bên mượn vẫn cần đường dẫn qua nguồn

**Gitdir thật dùng common dir.** Ở `ops/don_rac.py:719–732`, scanner chỉ đăng ký `thu/.git` tại thư mục cha nếu `.git` là tệp hoặc liên kết. Khi đi vào `.git` thật, scanner đòi `HEAD`, `refs` và `objects` đều ở đó. Git hỗ trợ gitdir có `HEAD` tại chỗ và `commondir` trỏ tới nơi giữ `refs` và `objects`. Một gitdir thật theo bố trí ấy vẫn nằm trong phạm vi đã khai nhưng bị bỏ qua trước khi hỏi Git. Điều này cũng áp dụng cho gitdir đứng riêng hoặc bare chỉ có phần quản trị cục bộ. Ca hiện có dùng tệp `.git` của worktree nên được nhận ngay ở bước trước.

**Giải chặng qua liên kết.** Ở 672 và 681, `abspath` và `normpath` gộp `..` bằng chuỗi trước khi `lstat` thành phần đứng trước nó. Với đích của liên kết `muon/.git/objects` đi qua `nguon/.git/bridge/../../../objects`, Git phải theo `bridge` rồi mới đi lên ba cấp. Nếu `bridge` trỏ tới `ngoai/a/b/c`, object store thật là `ngoai/objects`. Scanner bỏ mất `nguon/.git/bridge` khi chuẩn hóa, trong khi đường do Git in nếu đã giải chỉ cho biết đích ngoài nguồn. Cùng lỗi thứ tự có thể xảy ra ở đích đường `gitdir`, `commondir`, `alternates` và các liên kết trong metadata. Biến thể chặng alias Windows được đưa vào bảng săn để đo riêng.

Trong cả hai bố trí chính, đặt kho mượn lồng dưới `work/du-an` và để nó giữ một commit riêng chưa lên remote. Đưa các ref của clone nguồn về mốc đã có trên remote và để đủ tuổi. Theo mã, clone nguồn tới `D8.muon` với tập cạnh thiếu, được ghi `da_lam`, còn `git -C <muon> log -1` dự kiến từ 0 thành 128. Bản sao lưu phần chưa commit không chứa commit riêng của bên mượn. Trong ca gitdir thật, đối tượng chỉ có ở nguồn có thể mất theo clone. Trong ca alias, object store ngoài còn nhưng đường mượn cần dựng lại. Hai bố trí chính có mức chắc cao từ đường mã và cần phép đo đầu cuối của điều phối. Xem H07–H08.

**Vá theo lớp.** Đăng ký cả gitdir dạng thư mục thật trước khi hỏi Git, kể cả hình dạng có `commondir` cấp kho chung. Với mọi loại đường, xử lý lần lượt từng thành phần, giữ vị trí của liên kết trước khi bước qua và xử lý `..` trên vị trí đã đi tới. Ghi kết quả không xác minh được nếu không mô tả được đầy đủ một đường trong phạm vi. Khóa bằng hai ca đầu cuối độc lập, mỗi ca kiểm Git của kho mượn trước/sau, biên nhận của nguồn, và một ứng viên độc lập được dọn.

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Một tệp dữ liệu có thể giữ cả lượt, và các đường không dùng có thể giữ oan nguồn

- **Dấu hiệu mơ hồ trở thành lỗi toàn lượt.** `ordinary-dotgit` tạo tệp nội dung thường `work/tai-lieu/tep/.git`. Tại 726–727 cấu hình `chac=True` chỉ do tên. Hai lệnh Git thất bại vì định dạng, lỗi được lưu ở 783–786, rồi cả nguồn lẫn `z_dat` ra `khong_do_duoc/D8.muon` dù đều đọc được và đủ D8. Mỗi lượt sau sẽ tiếp tục giữ toàn bộ ứng viên tới chốt nếu tệp tài liệu vẫn còn. `m12nc:hong` hiện yêu cầu đúng cách xử lý này. Đặc tả có mô tả cách nhận dạng theo tên ở G4 nhưng phần Giới hạn gọi tình huống này là “một kho git không đọc được”, bỏ mất trường hợp dữ liệu thường mang tên `.git`.
- **Cạnh không thuộc kho đối tượng.** Ở 706–710 mã thu mọi liên kết trong gitdir/common dir, gồm `.git/hooks/pre-commit`, trái giới hạn loại hook. Ví dụ, hook của kho mượn trỏ vào script mẫu dưới một clone khác. Mã sẽ giữ clone ấy dù Git vẫn đọc được toàn bộ đối tượng. Cùng cơ chế thu nhầm áp cho liên kết cache và, ở 700–705 cùng 672–686, dòng alternate cũ đi vào một thư mục đã mất dưới nguồn. Scanner giữ chính đường thô trước khi kiểm nó có tồn tại. H09–H10 có bố trí cụ thể. Phép đo `nul-alt` hiện xác nhận một mặt khác của cơ chế: Git có thể tự bỏ dòng hỏng, scanner lọc NUL và không coi đó là lỗi toàn lượt.
- **Ranh giới dừng toàn lượt.** `nul-gitfile` và `nul-commondir` dạng ứng viên trực tiếp dừng ở `git rev-parse HEAD` (866), rc 3 và mất biên nhận. Đặc tả khai ngoại lệ này đúng. Mã có thêm lệnh Git riêng cho worktree ở 900, đánh giá trước khi vào `try` của `_chot_muon`. Nếu lệnh đó lỗi sau các phép kiểm trước nhờ lỗi I/O muộn thì cũng dừng toàn lượt. Đây là điểm lỗi mới ở đường quét, cần ghi rõ hoặc chuyển vào phạm vi ghi biên nhận. `os.walk` metadata ở 706–709 còn thu junction mà chỉ tỉa thư mục tên `objects`. Trên Windows nó có thể đi theo junction trong metadata, kéo theo phạm vi dò ngoài dự kiến, cả đường vòng. Xem H11.

**Vá theo lớp.** Phân biệt thư mục/tệp mang tên gợi ý, Git directory được nhận, và bằng chứng về kho hỏng. Với trường hợp mơ hồ thật sự phải giữ, ghi rõ phạm vi và lý do để chủ kho định vị. Chỉ đưa cạnh raw vào tập sau khi xác nhận Git đi qua nó, loại các dữ liệu ngoài phạm vi như hooks, tỉa junction lúc duyệt metadata và đưa truy vấn gitdir quản trị vào cùng xử lý lỗi có biên nhận. Dùng ứng viên độc lập `z_dat` để khóa không giữ oan và kiểm trạng thái khi thật sự không xác minh được.

### F03 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 vẫn xanh khi sai một số hành vi G4

- Ca `commondir` dùng `git worktree add` và giữ nguồn qua alternate do Git báo. Nó không có một liên kết nằm riêng trên đường raw từ `commondir` mà xóa đường đó sẽ làm kho mượn mất kho chung. `muon_bo_dong_goc` và `muon_bo_go_nhay` có thể đỏ nhờ ca alias alternates dù đường raw của `commondir` hỏng. `m12n` cũng chưa có H07–H08.
- Nhánh `nul_alt` ở 1481–1483 chỉ đòi có đủ ba đích trong biên nhận. Bỏ lọc NUL ở 705 sẽ cho phép `lstat` ném `ValueError`, nhánh `_chot_muon` vẫn ghi đủ ba mục nhưng có thể giữ cả `z_dat`. Ca này cần khóa riêng trạng thái nguồn, bên mượn và `z_dat`. Với `hong` và `ten_cr`, test hiện có điều kiện trạng thái và đường lỗi rõ.
- Các nhánh giữ nguồn ở chạy khô và chạy thật của hai loại ứng viên đã được khóa. Lời hứa lập kiểm kê một lần mỗi lượt chưa được đếm. Thử bỏ memo tại 779–787 vẫn có thể cho cùng kết quả trên cây tĩnh. Có thể kiểm bằng đếm lệnh Git trên lượt có từ hai ứng viên tới chốt, kể cả cache lỗi. So `giu/khong_do_duoc/da_lam` riêng trên các phản chứng F01–F02. A1 đã có oracle đỏ khi thay T bằng B dù shell vẫn trả 0 như thiết kế.

## BẢNG LỚP

| Class slug | Finding | Trạng thái |
|---|---|---|
| `kho-muon-doi-tuong-khong-duoc-giu` | F01 P2 | Mở. Đã rà nguồn trực tiếp, tương đối, chuỗi qua kho ngoài gốc, bare, submodule, gitdir/commondir, liên kết objects/pack, worktree và gốc lồng. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 P2 | Mở. Đã rà cách nhận dạng, đọc định dạng, trả mã Git, quét liên kết, cache lỗi và biên nhận. |
| `nghiem-thu-khong-phu-tung-chot` | F03 P3 | Mở. Đã rà A1 dương/âm, oracle của ba ca mới, đột biến theo tên và điều kiện A2/A3. |
| `mo-ta-ngoai-le-bo-boc` | F04 lượt trước | Đóng. Hai đường chuyển tiếp và đường bọc bỏ qua chốt khớp mô tả phạm vi. |
| `ke-thua-thieu-lop-review` | F05 lượt trước | Đóng. Tập 12 lớp và mốc hai lần đi vào wp2106 khớp hồ sơ. |

## BẢNG SĂN

| Hướng độc lập | Căn cứ và kết quả |
|---|---|
| H01 · Mượn qua alternate trực tiếp, tương đối và bắc cầu | 693–705. `san.log:shared` và `m12n` chạy lại rc 0, gồm relative với dòng trống và comment, kho trung gian ngoài gốc và bên mượn lồng sâu. |
| H02 · Đường tệp git, common dir và đối tượng ngoài gốc | 700–712, 726–732. `separate-objects`, `submodule`, `worktree-borrower`, `valid-gitfile-suffix` và `valid-commondir-suffix` giữ nguồn, Git 0→0. Hai ca có hậu tố được chạy lại. |
| H03 · Liên kết vốn bị r1 bỏ qua | 670–687, 703–711. `alias`, `part-pack`, `quoted` ở log. `m12n` xác nhận alias có/không có nháy, liên kết objects, pack và .git. `literal-cr` ra `khong_do_duoc/D8.muon` có biên nhận, Git 0→0. |
| H04 · Ranh giới ứng viên, gốc lồng và gitdir bị gỡ cùng worktree | 721–737, 900–915. `explicit-object-root` và `worktree-admin` ở log đều giữ nguồn. `m12nb` chạy lại xác nhận kho con không tự ghim cha, tên gần không khớp nhầm, thư mục thường có thể bị giữ cả trong lượt khô và thật. |
| H05 · Dữ liệu sai và ứng viên độc lập | Chạy lại `ordinary-signature`, `ordinary-dotgit` và ba ca NUL. Dữ liệu chỉ giống bộ tên HEAD/refs/objects không giữ oan. Tệp thường lồng tên .git giữ cả `z_dat`. NUL ở alternate vẫn có biên nhận, hai ứng viên lỗi ngay tại HEAD đi vào ngoại lệ đã khai. |
| H06 · Bộ bọc Windows hiện hành | `boc.py:32–55,164–210`. bốn ca chạy lại, hai đường chuyển tiếp giữ nguồn, `thang-phan-sot` giữ nguồn, `boc-phan-sot` ghi nguồn `da_lam`, Git 0→128. |
| H07 · Gitdir là thư mục thật mà chỉ có HEAD và commondir | **CHỜ ĐIỀU PHỐI ĐO.** Dùng `git clone` dựng nguồn và một bản cho bên mượn. Dùng `git worktree add --detach` trên nguồn để có mẫu gitdir gồm HEAD + commondir, rồi chép HEAD vào `work/du-an/muon/.git/HEAD` và đặt `commondir` tuyệt đối tới `nguon/.git`. Gỡ checkout mẫu bằng `git worktree remove` sau khi chép để nguồn không còn worktree đăng ký. Dùng commit riêng của nguồn cho HEAD bên mượn rồi đưa ref nguồn về mốc đã lên remote. Xác nhận `git -C muon rev-parse --git-common-dir` và `log -1` trước dọn. Để ứng viên đủ tuổi. Dự đoán mức chắc cao: 726–730 không đăng ký `.git` thật thiếu refs và objects cục bộ, nguồn `da_lam`, log bên mượn 0→128. Thử thêm gitdir đứng riêng cùng cấu trúc. |
| H08 · Symlink trước `..` | **CHỜ ĐIỀU PHỐI ĐO.** Dùng `git clone --no-local` và `git repack -a` để chuẩn bị kho mượn có commit riêng. Dời objects của nó sang `S/ngoai/objects`. Tạo `S/ngoai/a/b/c`, rồi `ln -s S/ngoai/a/b/c S/work/nguon/.git/bridge` và cho `muon/.git/objects` trỏ tới đường tuyệt đối `S/work/nguon/.git/bridge/../../../objects` (thay S bằng gốc tuyệt đối). Để nguồn sạch và đủ tuổi như bộ dựng ca. Dự đoán mức chắc cao: Git mở được `S/ngoai/objects` trước dọn, 681 gộp đường sang `S/work/objects` và bỏ bridge, nên nguồn `da_lam` rồi Git 0→128. Kiểm thêm chặng UNC trên Windows nếu có symlink tới mạng chia sẻ của chủ kho: 680 bỏ tiền tố `\\?\` và có thể biến `UNC\máy\share` thành đường tương đối. Biến thể UNC có mức chắc trung bình và cần Git thực tế xác nhận đường trả về. |
| H09 · Cạnh hook không thuộc kho dữ liệu | **CHỜ ĐIỀU PHỐI ĐO.** Dùng hai clone độc lập từ remote cục bộ, giữ kho mượn bằng danh sách giữ. Tạo symlink từ `muon/.git/hooks/pre-commit` tới `nguon/.git/hooks/pre-commit.sample`. Kiểm `git log` trước/sau khi bỏ đường hook trên bản đối chứng. Dự đoán mức chắc cao: 706–709 thu liên kết, nguồn bị `giu/D8.muon` dù không phục vụ việc đọc Git của bên mượn. |
| H10 · Alternate cũ chỉ tới đường đã mất | **CHỜ ĐIỀU PHỐI ĐO.** Dùng `git clone --no-local` cho bên mượn có đầy đủ đối tượng, ghi vào `objects/info/alternates` một đường dưới nguồn không tồn tại. So `git count-objects -v` gồm rc, stderr và dòng alternate, và so `git log`. Dự đoán mức chắc trung bình-cao: Git bỏ alternate không dùng được, nhưng 704–705 và 674 thêm đường raw, nên nguồn `giu/D8.muon`. |
| H11 · Lỗi ở đường riêng của worktree và junction metadata | **CHỜ ĐIỀU PHỐI ĐO.** Dùng `git worktree add --detach` cho ứng viên đủ D8, rồi cho đúng lời gọi `rev-parse --absolute-git-dir` lỗi I/O trong fixture khi các Git trước đó đã qua. Dự đoán mức chắc cao với lỗi đó: 900 chạy trước 741, mất biên nhận. Với NTFS, thêm junction dưới gitdir tới thư mục ngoài chứa junction quay lại rồi đếm đường đã duyệt. Dự đoán mức chắc trung bình: 707 đi vào junction và có thể giữ cả lượt hoặc kéo dài đáng kể. |
| H12 · Tên checkout trong `worktree list` | **CHỜ ĐIỀU PHỐI ĐO.** Trên POSIX dùng `git worktree add --detach` với tên checkout chứa LF, ngoài gốc clone nhưng thuộc kho chính. Đọc `git worktree list --porcelain` và so bản `-z`. Dự đoán mức chắc cao: 758–764 tách dòng mà không giải quote, tạo mục worktree sai, 866 gọi Git trên đường sai và mất biên nhận. Đây là giới hạn phân tích danh sách đã có từ B. R2 còn dùng cùng danh sách làm gốc quét. |

## BẢNG ĐO

Các phép tự chạy dùng Ubuntu 24.04.5 LTS x86-64, Python 3.13.18 và Git 2.43.0. Bản vá và bộ kiểm đều lấy từ các cây giao tại cửa vào thông thường.

| Phép | Kết quả |
|---|---|
| A1, đối chứng âm | `bash a1.sh <cay-T> <B> <T> <bản vá>` với đường dẫn tuyệt đối: `A1 DAT 6486baa2424b5041e9e0fb625dc69ef4026877d6`, rc 0. Cùng lệnh với B ở vị trí T: `A1 DO`, cây thực `028e8ad33afc3cb51083195d6018aeb831ffbd6f` khác cây mong đợi, rc 0. Đặc tả quy định đọc dòng DAT. SHA-256 bản vá được A1 kiểm là `2fcca9945c5ca7be9db774e76dd56ed66ed0886e25a7d0dee00357dcaec9abda`; cả mode và blob khớp. |
| Kích thước và đối chiếu r5 | Tự chạy `git diff --numstat B T`: `don_rac.py +181/-10`, `don_rac_test.py +413/-1`, đúng 2 tệp, 594 thêm, 11 xóa. `git diff --check B T` rc 0. Áp patch r5 lên bản sao B: `+69/-5`, `+239/-1`, 308 dòng thêm. `git diff --no-index` r5→T: `+112/-5` và `+175/-1`, có diff như dự kiến. Mã năm hàm/vòng kế thừa chỉ được dời vị trí trong tệp. |
| 11 lần chạy A2 | Tự chạy `python3 -B ops/don_rac_test.py --mot-ca <ID>` cho toàn bộ 10 ID A2, tất cả rc 0, gồm `m12nb_chinh_no_ten_gan_va_thuong` và `m12nc_tep_git_va_alternates_hong`. Với Python tuyệt đối và `PATH=/khong-co-git`, `ci1_mau_dang_ky_duong_va_am` rc 0. |
| Ruff | Tự chạy `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py`, rc 0, `All checks passed!`, 0.17.8. |
| Bộ săn giao kèm | `do-san/san.log` chứa 21 bố trí và một dòng chẩn đoán. Tôi chạy lại 11 bố trí bằng `python3 -B do-san/san_wp2106.py <tên…>`, lệnh rc 0. Mã của `may` bên trong hai ca NUL ở ứng viên trực tiếp là 3. Những bố trí mới H07–H12 chờ điều phối. |
| A2, 37 đột biến | `linux-r2.jsonl` có đúng 37 tên, đều `GIET`, nhưng ordinal lệch T ở 20 mục. Tôi chạy lại `python3 -B manh.py <cay-T> "$TMPDIR/wp2106-r2-mutants-recheck.jsonl" muon_,chi_doc_,theo_,quet_`, rc 0. Đối chiếu danh mục T: 17 muon + 15 chi_doc + 2 theo + 3 quet, 37/37 `GIET` đúng ca, toàn bộ ordinal khớp, 172 giây. Chỉ chạy nhóm nhắm đích. |
| A3 | `not_run` theo ADR-0072. Tôi đọc trực tiếp đăng ký trong T: 101 ca, 282 đột biến chính, 7 tự kiểm phân hạng. Đây là số đăng ký, A3 cần số đạt trên H đã approve. |

### Đối chiếu từng mục G1–G5

- **G1.** 811–826 mở handle với DELETE `0x10000`, OPEN_REPARSE_POINT `0x200000`, rồi lớp 21, cờ `0x13` dài 4 byte và đóng handle hợp lệ trong `finally`. 845–862 lặp `rmtree` đúng điều kiện Windows, kiểu và tiền tố đường dẫn, chặn tên lặp và giới hạn thử. Hành vi thực của Win32 với symlink, hardlink, junction và hệ tệp được dẫn từ mã kế thừa và hợp đồng ca giả trên Linux. Bản mẫu này chưa đo Win32.
- **G2.** 650–653 gọi đúng một `lstat`, nhận symlink và tag junction. 829–842 tỉa thư mục con có liên kết hoặc không đọc được, đếm tệp ở thư mục đã vào. 854–862 tính `con` một lần khi đủ điều kiện và giữ nguyên `PermissionError`, gắn lỗi phụ bằng `raise ex from phu`. Ca m14d/e và 15 đột biến nhắm đích đều đạt phép kiểm.
- **G3.** 765–774 bọc nguyên bước nhận từng mục. `D8.symlink` cho symlink/junction và `D8.doc` cho OSError, có ghi chú cắt 300 ký tự. Gốc `g.iterdir()` nằm ngoài try đúng phần Giới hạn. `m12m` xác nhận `is_dir` lỗi vẫn dọn `z_dat` và `lstat` lỗi làm `z_dat` còn nguyên với `D8.muon`. Các thứ tự D8, sao lưu và đọc lại hiện hữu trước bước gỡ được giữ tại cửa vào bình thường.
- **G4.** 719–732 và 779–787 khớp danh sách gốc, khử trùng realpath, giữ gốc khai lồng, tỉa liên kết và tránh đi lại gốc con. Chữ ký nhận Git directory có lỗ hổng F01. 690–705 dùng chính xác hai lệnh được khai, với `safe.directory=*` và `core.quotePath=false`, đòi ba dòng rev-parse, lấy `alternate: `, kiểm nháy, lọc NUL, đọc raw gitfile/commondir và giải nháy C. 706–711 thực sự thu rộng cả liên kết dưới hooks như F02. 670–687 thực hiện các nhánh lỗi và giới hạn bước đã khai, nhưng đánh mất ngữ nghĩa của `..` sau liên kết. 735–747 so đúng ranh giới đường dẫn và bỏ cạnh từ bên mượn cùng miền xóa. 788–792 chuyển `lay_pt` cuối hai lời gọi. 900 và 952 đặt chốt ngay sau `D8.lon`, trước chạy khô. 793–794 vẫn chạy khâu nhánh và sao lưu cũ. Lệnh lấy gitdir quản trị tại 900 có phạm vi lỗi riêng đã nêu ở F02.
- **G5.** Khớp ba ca, 16 + 5 + 3 bố trí trên Windows và thêm ca `ten_cr` trên POSIX, cùng 17 đột biến muon và 20 đột biến kế thừa. Ca dùng kho Git thật và remote cục bộ, còn trạng thái Issue do fixture cung cấp. Trong m12nb, chỉ kiểu `thuong` chạy cả hai chế độ. Trong m12n, kiểu `chay_kho` khóa nhánh Git. A2 có thể xanh ở những khoảng trống F03.

**Bộ bọc và ngoài phạm vi.** `boc.py` trùng byte với `do-san/boc.py`. Bọc thay `m.shutil.rmtree` bằng `xoa_cay`, dùng đổi tên trước và handler `chmod`. Khi bộ bọc đã đổi tên, lỗi ở tên mới cũng nằm ngoài tiền tố mà `go_clone` chấp nhận. `nguon_chung` quét riêng trước try gọi hàm gốc, theo `a.goc_clone or []`. Cả hai hàm chuyển `*con` nguyên vẹn khi tới lời gọi gốc. Giữ sớm và phần sót đi đường riêng nên đúng lời khai. Giữ phạm vi #1997 và #2101 như đặc tả. Các giới hạn fanout từng tệp, kho ngoài gốc quét, môi trường, kho mới sinh sau lần quét, promisor và lỗi nền Windows đã được phân biệt với những thiếu sót trong phạm vi F01–F02. Số 26 kho/0,29 giây là số đo tham khảo trong đặc tả, lượt này không đo lại.

## CHỐT WINDOWS

1. M3 bước 1 không khớp vì diff B..T chạm hai tệp mã thi công.
2. M3 bước 2 khớp do khai `windows: required` và diff thêm dòng chứa `os.sep` trong Python. Dừng phân loại tại đây. Tôi gọi `packet_loop._phan_loai_windows(..., B, T, spec_bytes)`, kết quả `required`, rc 0.
3. M3(a) chưa xanh vì không có cặp exact B/H cùng máy, cùng lệnh, kèm kết quả theo đủ ID bắt buộc. Dừng ở (a), chưa xét (b) hay (c). Các ca Linux giả Win32 và số đo cũ ở wp2100 không phải cặp B/H của packet này.
4. Lời miễn kế hoạch #2100 được đặc tả dẫn, chưa có biên nhận miễn neo H được approve trong hồ sơ giao. M3/K6, CI Windows, full mutant audit/K7 và CI hậu merge có trạng thái chờ chứng cứ theo từng cổng. Khi có miễn hợp lệ thì ghi MIỄN theo ADR-0060, không ghi đạt. Không có phép chạy Windows trực tiếp ở lượt này.

## GHI NHẬN

- Reviewer OpenAI Codex GPT-6, môi trường Cloud Linux sandbox, transport cục bộ ngoại tuyến. Điều phối Claude viết phần quét, Antigravity viết ca kiểm và đặc tả, có các phần sửa bổ sung đã khai. Đối tượng Q5 là SHA-256 đặc tả. T là commit mẫu dùng để đọc và đo nội dung đóng băng.
- Write set đúng hai tệp khai báo. Classifier `lease_publish._tinh_lop_tu_write_set` trả `sensitive`. Khối `nang_tran` có đủ `ai_nang`, `can_cu`, `tran_cu` và `tran_moi`. Số 308 dòng kế thừa khớp phép dựng, cặp 6/450 được khai theo ADR-0053. OID land có tệp ADR, cha đầu chưa có, và first-parent của origin/master cục bộ chứa OID trên clone không shallow. Dùng hồ sơ cục bộ vì lượt này offline. Mức 2/600 do chủ kho duyệt theo lời giao. 594 dòng nằm trong mức đã duyệt. Quyết định chấp nhận một packet dù có thể tách được thuộc chủ kho. Hồ sơ offline không có bản readback comment hay lease để kiểm độc lập nội dung của chúng. ADR-0053 yêu cầu chép khối đã duyệt vào lease.
- ADR-0070 D8 là quy tắc dọn đang được triển khai. Review không thay write set, danh sách thẩm quyền hoặc cổng E5 và không thực hiện hành động E4 trên kho người dùng. F01 cho thấy cần xác minh lại tuyên bố chỉ gỡ trong phạm vi D8 trước khi thành lập phương thức dọn được duyệt. Quyền đóng băng/cấp lease/duyệt merge và miễn cổng tuân mốc áp dụng của ADR-0060/0067 và đặc tả.
- F01/F02/F03 là lần xuất hiện thứ tư của mỗi lớp tính cả hai lần kế thừa. `so-xet-lai-1.yaml` ghi lần thứ ba, không dùng thay mục sổ mới cho lượt này theo ADR-0069 Q4/Q6. F04 và F05 đóng. Hội tụ lượt này 2/5, một chuyển tiếp dưới 50%. Đây là lời gọi Codex thứ hai của r2. Trần kích thước riêng không cấp thêm lời gọi hoặc vòng. Lượt review này trả verdict và bản ghi, không thực hiện bước điều phối.
- Log được giao và các phép tự chạy đã được ghi riêng trong bảng đo. Các dự đoán cần bố trí mới mang nhãn CHỜ ĐIỀU PHỐI ĐO. Scratch khoảng 450 MiB trong sandbox. `TMPDIR="$PWD/tmp"` được xuất cho lệnh chạy. A1 tự xóa môi trường bằng `env -i` nên `mktemp` của nó dùng mặc định hệ thống. Đã kiểm ba cây `cay-*` sạch. Không dùng mạng hay GitHub.

- `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp2106/review/verdict_lop/dac_ta-1.json` trả 0. `--truoc` là đối số bắt buộc cho lượt 2 của bộ kiểm hiện hành. Hai bản JSON giống từng byte.

KET_LUAN: changes_requested
