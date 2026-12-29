verdict: changes_requested
reviewed_sha: ba4a16d2adacece4cfd6bba932a5d026a371d37c
spec_sha256: c266bee02d031173145a57740428c9fcdf71233b6a4915cb5220fdc6430bb687

# Review độc lập đặc tả wp2141 r1 · lượt 1

Đã đối chiếu HEAD của `cay-kho`, nội dung blob tại commit và byte của tệp trên đĩa trước khi đọc bản vá. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T mẫu là `65a538c1a45bc4a7f3545934975380057668427e`. Số dòng mã dưới đây theo T.

## FINDING

### F01 · P2 · `neo-commit-bi-xoa-cung-clone` · Commit còn tên Git dùng được vẫn bị xoá

Ở `ops/don_rac.py:543–563`, clone chỉ neo `HEAD` và `refs/*`. `_che_giau` ở 798–810 chỉ thêm một số dấu thao tác dở. Khi status sạch, 859–872 gỡ ứng viên với `ban_va=null`. Ca mang tên `reflog` trong `san7_wp2141.py:28` tạo commit có dữ liệu duy nhất rồi chạy `git reset --hard HEAD~1`. Lệnh reset ghi đầu cũ vào `ORIG_HEAD`. Commit ấy còn được Git gọi bằng `ORIG_HEAD`, ngoài reflog. Log ghi mất ở cả B và T (`san7.log:15,41`), đúng vế (b). Người dùng mất đường quay lại bằng `git reset ORIG_HEAD` và nội dung commit chưa đẩy. Giới hạn chỉ khai commit *chỉ còn* trong reflog.

Quét cùng lớp gồm `FETCH_HEAD` từ fetch không cập nhật tracking ref, các OID của merge/cherry-pick/revert đang dở, các ref theo riêng worktree như `refs/bisect/*`, `refs/rewritten/*` và `refs/worktree/*`. `HEAD`, ref thường, `refs/stash` và tag tại clone có đối chứng giữ ở B/T trong log. Đối với worktree, object trong kho chung có thể còn sau gỡ, nhưng ref riêng trong gitdir biến mất và có thể để object mất neo khi GC. Submodule init và gitdir submodule ở worktree đã có chốt khác ở 805–807. Kho Git dùng chung bên ngoài thuộc #2142.

Vá theo lớp bằng cách đo các neo Git có nghĩa trong gitdir sẽ mất, kể cả neo ngoài `refs/*` và ref riêng của worktree. Chỉ cho gỡ khi xác nhận dữ liệu có neo bền ở nơi còn sống, hoặc giữ ứng viên khi trạng thái chưa đo được. Ca đỏ phải kiểm OID và đọc nội dung duy nhất trước lẫn sau, có đối chứng commit thật sự chỉ còn reflog.

- **CHỜ ĐIỀU PHỐI ĐO** · Chạy lại ca `reflog` đã giao, ghi `git show ORIG_HEAD:<tệp>` và đối chiếu `for-each-ref` trước gỡ. Đối chứng gọi thêm `git reset --hard HEAD` để thay `ORIG_HEAD`, giữ reflog. Độ chắc cao, log hiện có đã ghi hệ quả mất.
- **CHỜ ĐIỀU PHỐI ĐO** · Clone cũ có HEAD đã neo, `git fetch --refmap= /đường/tới/kho-thử topic` để chỉ ghi `FETCH_HEAD`; bảo đảm commit đó vắng ở remote nghiệm thu, không còn bản sao nguồn, và không nằm trong `refs/*`. Dự đoán B/T gỡ với `ban_va=null`. Với worktree, tạo commit riêng lúc HEAD rời, dùng `git update-ref refs/worktree/giu HEAD` rồi checkout commit đã neo. Đo ref trước/sau và phân biệt mất ref với object còn trong kho chung. Độ chắc cao về chốt bị bỏ qua.

Bố trí thông thường tại dòng 67 cũng bỏ lọt một đường dùng dễ gặp: tạo bản sao bằng `git init`, `git remote add origin <kho>`, `git fetch origin`, rồi `git switch -c <nhánh> --track origin/<nhánh>`. Mã nhận nó là clone qua `.git` ở 714 và gỡ theo đúng đường F01/F02. Tiêu chí nên mô tả trạng thái kho mà công cụ thực sự nhận thay vì loại bố trí tương đương theo lệnh khởi tạo. **CHỜ ĐIỀU PHỐI ĐO** nếu cần đối chứng bằng lệnh, dùng lại ca `ORIG_HEAD` với cách khởi tạo này. Dự đoán như clone ở mức chắc cao.

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Dữ liệu thao tác Git có thể chỉ nằm trong gitdir

Ba tên ở `ops/don_rac.py:808–810` bảo vệ hai backend rebase và merge autostash. Bản sao ở 603–633 và phép so ở 518–523, 566–581 chỉ xét cây làm việc. Git còn lưu dữ liệu do người dùng tạo vào chỗ khác trong vùng sẽ gỡ. Ví dụ, bật `rerere.enabled` trong clone, xử lý xung đột bằng nội dung duy nhất, chạy `git rerere`, rồi `git merge --abort`. Cây trở lại sạch, nhưng lời giải được Git lưu để lần merge sau áp lại. `rr-cache/*/postimage` của clone không thuộc index, cấu hình, hook hay reflog và không có dấu hiệu kho con. Nếu qua các chốt trước, T dự kiến xoá clone và bản lời giải với `ban_va=null`.

Cùng lớp có thông điệp đang chờ commit do Git ghi. Ví dụ `git merge --no-ff --no-commit -m 'DUY-NHAT'` giữa hai lịch sử đã neo có cùng cây và không bật autostash. `MERGE_MSG` còn thông điệp người dùng, trong khi porcelain sạch và ba dấu hiện có đều vắng. Cần rà `MERGE_HEAD/MERGE_MSG`, `CHERRY_PICK_HEAD`, `REVERT_HEAD`, `sequencer/`, thông điệp squash chưa commit và trạng thái bisect theo đúng gitdir bị gỡ. Cây làm việc đã bẩn có thể qua đường sao lưu nhưng vẫn không chứa trạng thái kể trên. Hai backend rebase, merge autostash và xung đột `UU` đã có chốt. Ở worktree liên kết, xét dữ liệu trong gitdir riêng, giữ phân biệt với `rr-cache` trong common dir vẫn còn.

Vá theo lớp bằng cách xác định tập trạng thái có dữ liệu người dùng trong vùng gỡ. Giữ thao tác đang dở và dữ liệu riêng chưa được bảo toàn, hoặc bổ sung sao lưu được phục hồi và đọc lại. Ghi rõ giới hạn đã được duyệt đối với dữ liệu tái tạo được hay người dùng chủ động bỏ, thay vì coi cả gitdir là cấu hình riêng. Ca nghiệm thu cần kiểm nội dung bên trong gitdir, cả khi porcelain rỗng.

- **CHỜ ĐIỀU PHỐI ĐO** · Tạo clone bình thường có hai nhánh đã neo và xung đột cùng tệp. `git config rerere.enabled true`, `git merge origin/topic`, ghi lời giải duy nhất, `git rerere`, `git merge --abort`. Xác nhận porcelain rỗng và postimage còn trước khi chạy B/T. Dự đoán cả hai gỡ, không có bản sao của lời giải. Độ chắc cao khi tiền điều kiện postimage đã được kiểm.
- **CHỜ ĐIỀU PHỐI ĐO** · Lặp trên clone và worktree cũ với hai commit phân kỳ cùng tree và lệnh merge có `-m` như trên. Xác nhận `MERGE_MSG` bằng `git rev-parse --git-path MERGE_MSG`, status sạch, không có `MERGE_AUTOSTASH`. Dự đoán cả hai gỡ và mất thông điệp. Độ chắc cao trên Linux.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Cô lập lỗi bắt đầu muộn hơn bước đọc đường và ứng viên

Objective hứa không theo symlink/junction ở bước liệt kê gốc clone, đồng thời ghi riêng `D8.doc` nếu gốc không đọc được. G3 và mã 688–716 lại `Path.resolve()` toàn bộ gốc trước vòng `try`. Một `--goc-clone` là alias symlink/junction đến thư mục chứa clone cũ sẽ quét đích thật. Đường qua liên kết trung gian cũng được chuẩn hoá. Khi phép chuẩn hoá ném lỗi, việc liệt kê các gốc còn lại và xuất biên nhận chưa có cơ hội chạy. B cũng theo liên kết gốc, nhưng đặc tả T tuyên bố chặn. M12m tiêm lỗi sau chuẩn hoá, vào `is_dir`/`iterdir` hoặc mục con.

Ngoài liệt kê, các lần đọc trước `_che_giau` vẫn có thể dừng cả lượt ngoài ví dụ cấu hình hỏng được ghi ở *Giới hạn*: `rev-parse HEAD`, `for-each-ref`, `symbolic-ref`, `worktree list`, lần `ls-files --others` để tính kích thước, `lstat` tính tuổi/kích thước và `status` (813–848). Lần `ls-files --others` khi sao lưu ném `Dung` nhưng chỉ có `except OSError` (531–536, 611, 859–871). Biên nhận nằm sau toàn bộ lệnh ở 1025–1036, nên lỗi của mục sau còn làm mất biên nhận của mục trước đã gỡ. Quét cả đường worktree: 696–702 bẻ `worktree list --porcelain` theo dòng và đưa nguyên trường đường dẫn vào `Path`; đường được Git quote không được giải mã. Tên worktree Unicode hợp lệ hoặc có dấu nháy bên trong có thể gặp hiện tượng này, dù thỏa định nghĩa bố trí thông thường. Không cần sửa tệp Git bằng tay để dùng các tên ấy. Trên phiên bản `pathlib` mà `is_dir`/`exists` nuốt lỗi quyền, bọc ngoại lệ quanh các hàm này vẫn có thể bỏ qua gốc hoặc phân loại thiếu `.git` thay vì ghi `D8.doc`.

Vá theo lớp bằng cách đọc gốc từng mục, kiểm loại đường trước khi chuẩn hoá và không đánh đồng không tồn tại với không đo được. Dùng bản ghi NUL cho danh sách worktree và giải mã từng đường theo byte. Tách lỗi đo riêng ứng viên khỏi lỗi tiền điều kiện chung. Giữ trường hợp không đo được, tiếp tục ứng viên độc lập và xuất biên nhận đã có. Nếu chủ kho chủ ý giữ chính sách dừng cho một số lỗi của B, khai chính xác loại lỗi, phạm vi và hệ quả biên nhận rồi kiểm đường đó.

- **CHỜ ĐIỀU PHỐI ĐO** · Hai gốc độc lập, gốc đầu là symlink/junction trỏ đến thư mục có clone cũ đủ D8, gốc hai là thư mục thật. Dự đoán B/T đều theo gốc đầu với độ chắc cao. Đo riêng lỗi chuẩn hoá trên nền thực tế, vì hành vi `resolve(strict=False)` tùy phiên bản.
- **CHỜ ĐIỀU PHỐI ĐO** · Clone cũ hợp lệ, bỏ quyền đọc riêng index bằng ACL/quyền hệ thống tệp, giữ cấu hình và HEAD đọc được, chạy không đặc quyền trước clone hợp lệ khác. Dự đoán B/T rc 3 từ `ls-files --others` hoặc status, ứng viên sau chưa xử lý, không có biên nhận. Độ chắc cao khi đã xác nhận Git trả lỗi đọc index. Lặp với lỗi chỉ phát sinh ở lần đọc khi sao lưu để kiểm ngoại lệ.
- **CHỜ ĐIỀU PHỐI ĐO** · `git worktree add --detach 'bản thử' <ref>` và trên POSIX thêm tên `bản "thử"`; ghi byte của `git worktree list --porcelain` và dạng `-z`. Với đường bị quote, dự đoán B/T rc 3 khi dùng đường nguyên văn như cwd. Độ chắc cao có điều kiện trên output do Git in.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ca và log có thể xanh mà chưa chứng minh các nhánh đặc tả

Mục *chua_do_duoc* khai cả 25 bố trí do bản `wp2141/san7_wp2141.py` chạy. Bản đó giống script giao ở gốc từng byte, nhưng không có nhánh `lk-ngoai`, `lk-td` hay `lk-trong` và sẽ dừng bằng `SystemExit("?")` cho ba tên ấy (dòng 16–37). Log vẫn ghi sáu hàng B/T với `mat=MAT` (`san7.log:7–9,33–35`). Do thiếu nguồn dựng ca, chưa thể đọc đây là mất dữ liệu hoặc là hiệu ứng của chỉ báo sentinel. Cả 25 hàng không thể quy cho script đã giao. Dòng `reflog` còn gộp nhầm `ORIG_HEAD` (F01). Chỉ báo `mat` dựa trên việc tìm chuỗi trong gói, không xác nhận kiểu liên kết, đích liên kết hay khả năng đọc lại toàn bộ dữ liệu.

A2/G6 yêu cầu các ca hiện có và 60 đột biến đã nêu. Tập đó có đối chứng hữu ích và vẫn xanh với vi phạm F01–F03. Cụ thể, `m12m` không thử gốc là liên kết hoặc lỗi trước `is_dir`; `m14g` gắn lỗi ở `kho_con` và `--absolute-git-dir` sau các lần đọc trước chốt; `m14f` dựng index, autostash, đường byte và sparse, không độc lập thử neo ngoài refs hoặc dữ liệu gitdir ngoài autostash. A1 phát hiện thay blob/cây và A3 đọc trạng thái thực của toàn bộ ca đã đăng ký, nên phạm vi thiếu nằm ở dữ liệu và đối chứng của A2/G6. Tuyên bố về Windows giữ ở mức giả lập Linux cho phần bắt buộc đã đo.

Vá theo lớp bằng cách giao đúng script đã sinh log với nhận dạng B/T và trước/sau cho mỗi bố trí, hoặc thu hẹp số bố trí đã kiểm chứng. Đưa các đối chứng F01–F03 vào nghiệm thu theo điểm vào CLI. Mỗi ca cần có biến thể sai mà nó làm đỏ và kiểm đúng kiểu/ngữ nghĩa dữ liệu, biên nhận và ứng viên độc lập. Các ca liên kết cần đo `readlink`, đối chiếu nội dung đích trong cây hay ngoài cây tương ứng, và phân biệt đích còn tồn tại với gói có thể phục hồi chính liên kết.

## BẢNG LỚP

| Lớp | Kết quả lượt 1 | Lần xuất hiện ADR-0069 Q3–Q4 | Cách đóng |
|---|---|---|---|
| `neo-commit-bi-xoa-cung-clone` | F01 · P2 · mở | 2 → 3 | Đọc và kiểm neo ngoài refs và ref riêng trong gitdir thực sự bị gỡ. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 · P2 · mở | 2 → 3 | Giữ hoặc phục hồi được dữ liệu người dùng trong gitdir, kể cả porcelain sạch. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · P2 · mở | 2 → 3 | Cô lập lỗi từ lúc đọc gốc và đo ứng viên, kiểm cả biên nhận và ứng viên độc lập. |
| `nghiem-thu-khong-phu-tung-chot` | F04 · P2 · mở | 2 → 3 | Khớp script với log, thêm ca CLI và đối chứng âm cho các đường còn thiếu. |
| `pham-vi-chot-giu-thu-muc` | Không mở | 2 → 2 | Đường `D8.muon` đã bỏ. Vấn đề quét gốc trong gói A thuộc F03. |
| `xoa-tac-dong-dich-lien-ket` | Không mở | 2 → 2 | G1–G2 kiểm handle, hardlink và việc tỉa nhánh. Không có đo Windows thực. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Không mở | 2 → 2 | Phụ thuộc của kho khác thuộc #2142. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Không mở | 2 → 2 | Bản vá không còn đổi tên để đo kho mượn hay tháo khoá. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | Không mở | 2 → 2 | Issue-2141 khớp phép tách gói A/B và write set. Bằng chứng đo của đặc tả thuộc F04. |
| `mo-ta-ngoai-le-bo-boc` | Không mở | 2 → 2 | Gọi thẳng được giới hạn nhất quán, phần bộ bọc dẫn #1997. |
| `phan-giai-lenh-gia` | Không mở | 2 → 2 | Giữ ca đăng ký với PATH không có Git, log ghi rc 0. |
| `nhan-dang-loi-windows-m14` | Không mở | 2 → 2 | Đối chiếu điều kiện loại lỗi/tên, số lần thử và chuỗi nguyên nhân trong m14d/m14e. |
| `chay-kho-khong-co-bien-ghi-ro` | Không mở | 2 → 2 | D8.index giữ cả hai chế độ. Mất cả biên nhận vì lỗi đo thuộc F03. |

Tổng 13 lớp kế thừa ở mốc đầu 2, bốn lớp lên lần thứ ba và chín lớp giữ mốc 2. Có 0 P0, 0 P1, 4 P2 và 0 P3 mở. Mỗi lớp ở lần thứ ba cần một mục `xet_lai_cach_lam` neo đúng `dac_ta/1` theo Q4/Q6. Chưa có cặp lượt wp2141 để tính hội tụ. Đây là lần gọi Codex thứ nhất của r1 và revision đặc tả thứ nhất đã review của wp2141. Dừng cứng wp2134 đã đọc ở verdict lượt 3 và `so-dung-3.yaml`. Các biểu hiện F01/F03/F05/F06 lúc đó ở đường `D8.muon` đã hết đối tượng, dù những lớp cùng nguyên nhân có thể xuất hiện lại ở các đường khác.

## ĐỐI CHIẾU G1–G6 VÀ GIỚI HẠN

| Cam kết | Đối chiếu với T |
|---|---|
| G1 · xoá tệp chỉ đọc | 744–759 khớp quyền DELETE, share 7, `OPEN_EXISTING`, `OPEN_REPARSE_POINT`, lớp 21, `DWORD(0x13)`, 4 byte và đóng handle hợp lệ trong `finally`. Không có lệnh đổi thuộc tính. Cờ mở của handle và việc không dùng backup semantics khớp thiết kế xoá chính tên tệp, từ chối thư mục. 859–869 chọn `go_clone` ở nhánh gỡ clone sau khi đã thử gói nếu status bẩn, còn worktree gọi Git. Hành vi hệ điều hành kiểm bằng giả lập và đọc mã, chưa đo Windows thật. |
| G2 · đếm, lỗi gốc | 651–654 dùng một `lstat`, symlink theo mode, junction theo tag. 762–775 tỉa nhánh liên kết/lỗi rồi đếm `ts`. 778–795 phân loại nền, kiểu tên, tiền tố, tập đã thử và chặn theo số đếm tính lần đầu đủ điều kiện. Lỗi phụ được nối vào nguyên `PermissionError`; m14d kiểm cả định danh lỗi và số lượt. |
| G3 · gốc, nhận, khử trùng | 693–725 khớp mô tả cơ học về các `try` quanh `is_dir/iterdir` và mục con, `D8.symlink`/junction, lỗi có ghi chú dài tối đa 300, điều kiện đích sao lưu nằm trong ứng viên, và `dict.fromkeys` giữ thứ tự lần đầu cho cặp `(p, loai)`. Objective rộng hơn các `try` và bước chuẩn hoá gốc theo liên kết, F03. Kiểm đích ở 717–719 là đích bên trong checkout, placement dưới admin worktree nằm ngoài cách dùng thông thường vì đối số đi vào vùng bị gỡ. |
| G4 · trạng thái index và kho con | 669–685, 798–810 và 844–855 khớp bỏ LF rồi CR trên Windows, `fsdecode`, `realpath/normcase`, xét hai cột status, quét cây và admin với worktree, `.git` hoặc cặp `head` với `objects/commondir` sau `lower`, tỉa liên kết và bỏ mục mất. Ba dấu của thao tác dở và hai cờ index có `lexists` đúng mô tả. `OSError/ValueError/Dung` chỉ được cô lập bên trong `_che_giau`. Các chỗ đọc trước đó và dữ liệu khác trong gitdir thuộc F01–F03. |
| G5 · đường theo byte | 531–536, 603–615, 844–846 và 1031–1036 khớp delimiter NUL, giữ byte tên, tính cả ignored, lọc `lexists` ở tính cỡ, và ghi danh sách/biên nhận với hai error handler đã nêu. Lọc chỉ áp dụng lúc tính cỡ. Nếu `lexists` che lỗi truy cập, không thể suy ra tệp chắc chắn vắng. `stdout` có `errors="replace"` qua `_utf8`, như giới hạn đã khai. Các đường đọc danh sách ngoài chốt lỗi ở F03. |
| G6 · ca kiểm, đột biến | Đúng năm ca mới, các bố trí thường/ignored/bare, submodule clone/worktree/gitdir, `commondir`, liên kết ra, dấu đơn lẻ, mục vừa mất, `scandir` và `rev-parse` đều có tại test 1568–1661. `commondir` riêng là ca tổng hợp sửa đường admin, dùng làm đối chứng nhận dạng. 60 ID và neo khớp. Phạm vi tuyên bố của log và đường còn xanh với vi phạm nằm ở F04. |
| Giới hạn · kho khác | Không còn `D8.muon`, khớp phần tách #2142, kể cả mức xoá trọn khi Windows qua được tệp chỉ đọc. `--giu` đối chiếu đường ứng viên đã chuẩn hoá, nhánh và SHA. Kết luận về các clone/phụ thuộc khác dựa trên đọc mã và ranh giới đã duyệt. |
| Giới hạn · nội dung gói | 518–523, 566–581, 603–633 và 859–863 xác nhận ranh giới nội dung tệp thường/đích symlink ngoài gitdir, sao lưu chỉ khi status có nội dung. Reflog thuần, hook, cấu hình riêng, thư mục rỗng, quyền/mốc giờ và tệp đặc biệt đã khai. `filter`, xuống dòng, quyền bị che, thay đổi cùng cỡ/mốc giờ hoặc gitlink chưa init có thể bị bỏ nếu Git báo sạch. Nếu status bẩn và bản dựng thiếu tệp của sparse checkout, `so_cay` ghi `loi` và giữ. Nếu sparse checkout vẫn chứa đầy đủ tệp cần so thì `so_cay` có thể đạt, và sparse sạch cũng có thể được gỡ như kiểm ở m14f. Thông tin ngoài giới hạn đã khai được nêu ở F01–F02. |
| Giới hạn · giữ thêm và lỗi | `UU` bắt bằng hai cột, submodule init và dấu `head` + `objects/commondir` được giữ kể cả dương tính giả. Git cấu hình hỏng có thể ném `Dung(3)` trước biên nhận như B. Worktree khoá tay đi qua `git worktree remove --force` một lần, Git trả lỗi, ghi `loi` và rc 4 nếu qua được chốt trước. Bộ bọc, đường dài, đồng thời và Windows cũ/hệ tệp khác nằm ở giới hạn đã khai. Những đường dừng thêm ở F03. |
| `ngoai_pham_vi` | Không có thay đổi CI, bộ bọc hay xử lý phụ thuộc từ kho khác trong write set. #2133 dành cho lỗi có sẵn ở B ngoài bố trí thông thường. #1997 và #2101 giữ phạm vi Windows còn lại. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và kết quả |
|---|---|
| Neo commit của clone và worktree | 543–563, `san7.log:2–3,14–18,23,28–29,40–44,49`. HEAD rời, tag, nhánh, stash giữ. Hàng `reflog` thực tế còn `ORIG_HEAD` và mất ở cả hai. F01 ghi phép phân biệt `FETCH_HEAD` và ref riêng **CHỜ ĐIỀU PHỐI ĐO**. |
| Index, autostash và cấu hình cây | 798–810, m14f tự chạy rc 0. Kiểm staged khác bản đĩa, staged rồi xoá tệp, assume/skip, cây chỉ định ngoài, merge và cả hai backend rebase. `san7.log:26,52` cho thấy T giữ `UU`. |
| Trạng thái thao tác trong gitdir | 603–633, 798–810, 859–871. Hai ví dụ `rr-cache` và `MERGE_MSG` ở F02, đối chiếu common dir với admin riêng **CHỜ ĐIỀU PHỐI ĐO**. |
| Kho lồng, submodule và Git admin | 669–677, 805–807, m14g tự chạy rc 0. Log B/T đối chiếu 10–12 với 36–38 và 21–22 với 47–48. Ca Git admin-only xác nhận mất checkout không làm mất dấu kho con. |
| Nội dung làm việc, ignored, kích thước và đọc lại | 531–540, 566–633, `san7.log:5–6,13,19–20,31–32,39,45–46`, ca m13f/m14/m14b/m14c từ `ca.log`. Đã phục hồi dữ liệu thường và ignored từ gói trong các ca có sentinel. |
| Liên kết trong và ngoài cây | m12b/m12m, m14g `c_lk`, 651–676 và 688–716. Nhận dạng mục con junction/linked không đồng nghĩa với nhận dạng gốc liên kết. Bằng chứng `lk-*` thiếu khả năng tái tạo như F04 **CHỜ ĐIỀU PHỐI ĐO**. |
| Ranh giới lỗi đọc và tiếp tục ứng viên | 693–725, 813–855, 859–871, 1025–1036. m12m/m14g đo lỗi tiêm đã được cô lập sau khi vào `try`; lỗi Git trước chốt, lần đọc sao lưu và tên worktree có quote ở F03 **CHỜ ĐIỀU PHỐI ĐO**. |
| Xoá chỉ đọc, giới hạn thử và hardlink | 744–795, m14d tự chạy rc 0, m14e trong log rc 0. Kiểm nhánh giả lập Win32, bảo toàn lỗi gốc và thuộc tính hardlink. |
| Tên đường theo byte và kênh biên nhận | 51–55, 531–536, 680–685, 612, 1031–1036 và m14f rc 0. Phân biệt tên có byte FF với tên có U+FFFD, đối chiếu byte của `untracked.lst` và tên trong tar. |
| Ranh giới kho bị phụ thuộc, khóa và cấu hình | 832–834, 863–869, `san7.log:24–25,50–51`, so bản vá wp2134 r3 và ISSUE-2142. Chốt clone có worktree giữ nguyên; D8.muon và các đường đổi tên/khóa của nó đã rời khỏi write set. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Định danh và nội dung | HEAD và SHA-256 khớp như đầu biên bản. Patch SHA-256 `78a1a9b83371b5ebfc800172cdeff03dd7a3947fbe8d25b9c74f8257882aacba` qua A1. Nội dung hai tệp chạy ở mỗi cây khớp byte với blob HEAD tương ứng. |
| A1 · tự chạy với đường tuyệt đối | Dùng `bash a1.sh <kho> <B> <ứng viên> <patch>`. T in `A1 DAT 2cb3c483d51ffe0b5c776c6069fcb725ab527ebc`. Thay đối số ứng viên bằng B in `A1 DO`, cây hiện có `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Đã kiểm ở cả hai đường kho vì cả hai có các object cần thiết. Script trả rc 0 với marker âm, tiêu chí chấm chữ in như đặc tả. |
| A2 · bốn ca tự chạy song song trên T | `python3 -B ops/don_rac_test.py --mot-ca` lần lượt cho `m12m_lien_ket_va_muc_khong_doc_duoc`, `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14f_giu_noi_dung_chi_index_co`, `m14g_giu_kho_con_ben_trong`, cả bốn rc 0. |
| A2 · ca còn lại và đột biến | `ca.log` có 34 hàng rc 0, gồm đủ ca gọi riêng của A2 và `ci1` với PATH không có Git. `dot-bien.log` ghi 60/60 GIET, 278 s. Đếm tĩnh khớp đủ 60 ID, neo mỗi ID có đúng một lần xuất hiện, có ca đích đăng ký, gồm 57 ID thêm và ba tuple đổi (`theo_symlink`, `goi_bo_ignored`, `lon_bo_ignored`). Log chỉ ghi ID và kết quả tổng hợp, số này không phải lượt reviewer chạy lại 60 đột biến. |
| San7 · log giao | `san7.log` có 25 hàng mỗi bên. Script giao tái tạo được tên của 22 bố trí, thiếu ba nhánh `lk-*` theo F04. Log cho thấy T giữ thêm ở kho lồng, submodule và xung đột. `sach` và `exec` không có nội dung duy nhất, nên sentinel vắng không phải mất dữ liệu. `reflog` có mất thật theo log và còn `ORIG_HEAD` theo lệnh dựng. |
| Kích thước và lint | Đã chạy `git diff --numstat B T`: `ops/don_rac.py +135/-13`, `ops/don_rac_test.py +299/-4`. `git diff --check B T` và Ruff 0.17.8 `--no-cache --select F` rc 0. Linux, Python 3.13.18, Git 2.43.0. |
| A3 · sau approve | `not_run` theo ADR-0072. Đếm tĩnh T có 100 ca, 303 đột biến chính, 7 tự kiểm phân hạng. Mã in `TONG: DAT` và rc 0 chỉ khi phân hạng và đếm đều đạt. `scripts/tl.py --selftest` cùng lượt A3 trên đúng H. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp vì B..T là thay đổi hai tệp mã, không thuộc làn lưu trữ M8.
2. Chốt **required** ở bước 2. Đặc tả khai `windows: required`; diff thêm/sửa dòng có `os.name`, `sys.platform`, `os.sep`, `encoding=`. Dừng phân loại tại bước 2.
3. M3(a) ghi **not_run** vì không có cặp đo B/T trên cùng máy, cùng lệnh và báo cáo từng test ID. Chưa tới M3(b) so tập ca đỏ hoặc M3(c) xin quyết định ca đỏ thuộc write set. Ca Linux giả lập và đột biến không thay cặp đo.
4. Dữ kiện giao và đặc tả ghi chủ kho đã miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge cho kế hoạch. Trạng thái phép đo vẫn là `not_run`. Khi có H được approve, ghi `owner_waived` và neo đúng bước/cổng tương ứng trên H theo mục Quyền miễn của ADR-0060, gồm K6/K7 khi áp dụng, và ghi rõ bước CI hậu merge theo neo của bước đó. Lượt này chưa có H được approve hay readback miễn cổng cho H.

## NGOÀI RANH GIỚI

- #2142 nhận alternates/shared/reference, remote, hook/alias, submodule của kho khác, mount hoặc đường đối số dùng thư mục bị gỡ. Trường hợp T xoá trọn trên Windows cũng nằm ở đây. Không đưa các biểu hiện D8.muon của wp2134 lên thành finding gói này.
- #2133 nhận lỗi có sẵn ở B về đường worktree có xuống dòng hoặc byte ngoài UTF-8; ref/tag có U+2028; điểm gắn, đường lưu gói hay đường đối số nằm trong gitdir bị gỡ; cây làm việc không chuẩn với hiện tượng B đã có và T không hứa phủ. F03 tách riêng tên UTF-8 hợp lệ dù có thể bị Git quote. Việc xử lý tên byte ở G4/G5 trong phạm vi đã hứa được kiểm riêng.
- Commit đã thực sự chỉ nằm trong reflog và dữ liệu đã khai ở *Giới hạn* thuộc ngoại lệ. Hàng `reflog` của log không chứng minh ngoại lệ này vì còn `ORIG_HEAD`.
- Windows đường dài/bộ bọc và chạy song song #1997, chạy bộ kiểm trực tiếp trên Windows #2101, Windows cũ thiếu disposition mới và ngoài NTFS theo *Giới hạn*. Không dựng mới các bố trí ấy.

## GHI NHẬN

- Write set khớp packet Issue và mode cả hai tệp là `100644`. Tổng +434/-17 trong hai tệp, còn 16 dòng thêm tới trần thường +450 và bốn tệp tới trần 6 tệp (ADR-0053). Không cần `nang_tran`. Hai neo ADR-0053/0055 trong đầu đặc tả là object commit có sẵn.
- ISSUE-2141 xác nhận hai vế (a)/(b) và tách #2142, còn vế (c) do điều phối thêm. Đặc tả chọn chủ kho duyệt băm, cấp lease, duyệt merge và neo miễn trên H. ADR-0067 quy định thẩm quyền theo hậu quả. Khi F01/F02 mở, chưa xác lập được lời khai không chạm E4 cho dữ liệu mất trong chính ứng viên, nhất là khi Windows có thể hoàn tất gỡ. D8 của ADR-0070 yêu cầu bảo toàn và đọc lại thay đổi chưa commit, D9 dành ngoại lệ E4 cho các ref/tag đã quy định. Diff không sửa thẩm quyền E5. Đây là review chỉ đọc, chưa có lease hoặc quyết định merge được kiểm chứng trong bản giao.
- Chỉ ghi hiện vật review ở sandbox và đường KET_QUA. Giữ nguyên ba cây kho. Dùng `TMPDIR` của sandbox cho ca kiểm, A1 tự xoá môi trường qua `env -i` nên `mktemp` nội bộ dùng thư mục tạm mặc định của hệ thống. Không chạy trọn bộ, không dùng mạng và không push.
