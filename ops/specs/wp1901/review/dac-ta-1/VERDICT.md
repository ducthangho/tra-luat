verdict: changes_requested
reviewed_sha: dbb254a4e941323a902dc37002fce1bcadf8e5cd
spec_sha256: 6c497a62eabc0db45c71819942f7fc5dee5aedb1867a2bda96c9aae09e34edf9

Reviewer OpenAI Codex (GPT-6), Codex CLI, transport máy, Linux (Python 3.13.18, Git 2.43.0).

# Review đặc tả wp1901 r2 · lượt 1

Đã kiểm trước khi review: commit và SHA-256 đặc tả khớp yêu cầu, tree tại commit review `013cda6255bff9a77329fa5d05b521b10b44fbb8`. SHA-256 patch `9e6ddb91a1a0647fc02300b53f7c6b1cf2331b9dea0b3f8d02e35f850b92940e`. Hai blob B và T khớp bảng đặc tả. `cay-T` giữ cùng HEAD như B, có đúng hai tệp vá trong working tree. Dựng commit fixture cục bộ `c82832fcd7566ac1dffce3af0bf4e71cea060fbb`, tree `adff0eb8b6a35441718c787b60ad30a6d6a8710d` để đo A1. Fixture này chưa phải ứng viên được cấp lease. Các phép thử filesystem chỉ tác động lên kho và dữ liệu tổng hợp trong `.review-tmp`.

## BẢNG LỚP

Mọi dòng dưới đây có nguồn là lượt đặc tả 1 trên SHA và băm ở đầu tệp, trạng thái **mở**. Các lớp tiền nhiệm được giữ nguyên slug ở F01/F04, F03, F09 và F11/F12.

| class_slug | Finding | Mức cao nhất | Phạm vi đã quét, cách vá chung và kiểm đóng |
|---|---|---|---|
| `ban-sao-luu-khong-phuc-hoi-du` | F01, F04 | P1 | Clone, worktree, thư mục thường, diff rỗng và diff có nội dung, cờ index và gitlink. Chứng minh dữ liệu phục hồi theo byte/kiểu hoặc giữ. Dựng lại từ gói và HEAD rồi kiểm fixture LF/CRLF, commit riêng trong submodule và tên không UTF-8. |
| `kho-muon-doi-tuong-khong-duoc-giu` | F02 | P1 | Alternates từ clone thường, gitfile, common dir, bare và worktree đang sống, cả ở gốc clone và `--kho`. Xác định nguồn theo topology Git rồi đo lại `cat-file` từ kho mượn sau từng lượt. |
| `chay-kho-khong-co-bien-ghi-ro` | F03 | P1 | Sổ path-only, ghi trước rename, xử lý lại khi có và không có `--packet`, biên nhận và chốt giữ ở lượt sau. Gắn sổ với danh tính và phase của thư mục, đối chiếu chốt chung và xác nhận dry run không làm bẩn sổ. |
| `xoa-tac-dong-dich-lien-ket` | F05 | P2 | Junction cấp đầu, thư mục đổi tên, phần sót, dọn backup và callback retry. Chặn đối tượng liên kết ở đầu vào xoá và giới hạn retry vào primitive xoá thích hợp. Dùng link và junction kiểm mode, dữ liệu và biên nhận. |
| `chuyen-doi-duong-dan-xoa-dai` | F06 | P2 | Dạng drive, extended, UNC, tên thành phần và ghép tên đổi tạm. Đo cả rename lẫn xoá ở Windows với LongPaths tắt và đích hợp lệ dài. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F07, F08 | P2 | Liệt kê, tiền đo, đọc Issue, dọn backup lỗi, trạng thái sau rename/worktree remove và phân loại ngoại lệ. Giới hạn trạng thái theo ứng viên, chuẩn hoá lỗi theo phase và đo tiếp sang ứng viên thứ hai. |
| `neo-commit-bi-xoa-cung-clone` | F09 | P3 | Tag có chú thích, tag lồng, ref tới tree, HEAD rời, stash, nhánh worktree. Khóa rõ chính sách giữ khi tag không bóc được thành commit và canh kết quả lẫn số lời gọi. |
| `phep-do-tuoi-khac-loai-tep` | F10 | P3 | Tệp thường, symlink đích thiếu, FIFO, `.git` dạng thư mục và gitfile. Dùng cùng tập kiểu tệp như B hoặc ghi thay đổi chính sách giữ. |
| `pham-vi-chot-giu-thu-muc` | F13 | P3 | Chốt đường dẫn worktree đăng ký và kho lồng trong thư mục thường. Viết rõ phạm vi từng loại, canh đích worktree ngoài và kho lồng còn phục hồi được. |
| `nghiem-thu-khong-phu-tung-chot` | F11, F12 | P2 | A1 đến A5 và ba điểm chuyển lịch. Bổ sung đối chứng âm theo chốt, kiểm hai SHA Windows và định nghĩa điều kiện chuyển máy đo được. |

## FINDING

### F01 · P1 · `ban-sao-luu-khong-phuc-hoi-du` · G9/G7

`sao_luu_git` chọn đường nhẹ chỉ dựa vào `git diff --binary HEAD` rỗng, rồi chỉ so thành viên untracked (T 641–690). Git có thể báo diff rỗng trong khi cây trên đĩa khác HEAD. Hai phản chứng cuối đường `lenh_may`:

- Đặt `data.txt text eol=lf`, sửa byte thành LF lẫn CRLF, thêm một tệp untracked, đặt thời gian cũ. Diff rỗng, status có ` M`. B bung cây, phát hiện byte khác và giữ clone. T ghi `da_lam`, chỉ lưu tệp untracked và mất byte cục bộ.
- Clone có submodule thông thường, đặt `submodule.sub.ignore=all`, tạo commit riêng trong submodule, thêm tệp untracked ở kho cha. Diff rỗng, status chỉ có untracked. B giữ sau phép so cây. T xóa cả kho cha lẫn kho đối tượng của submodule. HEAD.txt và gói không có commit riêng.

Vá cả lớp bằng một điều kiện đường nhẹ có bằng chứng rằng dữ liệu tracked thực sự tái tạo được. Kiểm byte/kiểu với blob HEAD theo lô hoặc rơi về đường dựng lại nếu không chứng minh được. Giữ gitlink/kho lồng có dữ liệu riêng trước khi gỡ, kể cả khi `status` cấu hình bỏ qua. Áp cùng điều kiện cho nhánh `status` rỗng khi có bằng chứng dữ liệu bị ẩn. Ví dụ guard bảo thủ cho hai phản chứng là `if gitlinks: return giu_kho_long(...)` và `if not diff and only_untracked_or_ignored(status): ...`. Thử guard đó ở bản sao làm B/T cùng giữ hai fixture, phần so byte tổng quát vẫn cần hoàn thiện. So `status.txt`, `HEAD.txt`, diff patch và tar sau ghi theo cùng hợp đồng phục hồi.

### F02 · P1 · `kho-muon-doi-tuong-khong-duoc-giu` · G7

`nguon_chung` (699–714) đọc text trong gitfile và thêm đích vào tập, nhưng vẫn đi tìm alternates dưới đường `.git` đang là tệp. Dựng `git clone --shared --separate-git-dir <meta> a b` với cả `a` và `b` trực tiếp trong gốc clone và giữ `b` bằng `--giu`. T ghi `a da_lam`, `b D8.giu`, rồi `git -C b cat-file -e 'HEAD^{commit}'` trả 128. L5 có sẵn ở B, G7 khai đã chặn loại phụ thuộc này.

Đi qua gitfile rồi tôn trọng `commondir`, lấy đường đối tượng thật trước khi đọc alternates, xử lý cả đường bare và đường tương đối, so `p == src or p in src.parents` (807 hiện chỉ thử tổ tiên nghiêm ngặt). Theo dõi nguồn của mỗi kho trực tiếp và `--kho` trước khi bắt đầu gỡ. Dùng parser phân biệt entry thiếu hợp lệ với entry hiện diện mà lỗi hoặc không đọc được. Bản sao thử gitfile/common đã giữ `a` với `may.nguon_chung` và `cat-file` ở `b` rc 0. Cần thêm ca common-dir, tương đối và phép so bằng đường nguồn.

### F03 · P1 · `chay-kho-khong-co-bien-ghi-ro` · G3/G1

`xoa_cay` (544–555) ghi sổ trước rename, rồi để nguyên dòng qua mọi kết quả. `xu_ly_sot` (781–793) coi dòng path là bằng chứng đủ. Mô phỏng chia sẻ tệp chặn rename với token cố định, đặt một clone khác tại tên đã ghi và thêm tệp mới chưa sao lưu. Lượt sau xóa clone mới, gói backup không tồn tại. ID ngẫu nhiên giảm xác suất va tên tự phát, sổ vẫn có thể mất đúng quan hệ với filesystem. Probe tên POSIX có LF tạo hai dòng sổ, lượt sau phân loại chính phần sót này thành `may.sot_la` dù trước đó đã rename và có backup.

Kể cả mục sổ thật, `xu_ly_sot` bỏ qua tiền đo G7 và `--giu`. Khi một kho trực tiếp mượn từ tên đã đổi và cả hai có tên trong `--giu`, lượt sau xóa nguồn, kho mượn giữ nguyên thư mục nhưng hỏng HEAD. Nhật ký giữ path vô thời hạn sau khi xóa thành công, và biên nhận lần xóa nốt không ghi đường backup vốn có.

Ghi bản ghi có cấu trúc với nguồn, đích, danh tính thư mục trước rename và đường backup. Đồng bộ bản ghi trước rename, chỉ xử lý lại nếu danh tính tại đích khớp và trạng thái tiền đo/giữ hiện hành cho phép. Thu hồi mục thành công và ghi lại backup ở biên nhận. Ví dụ `if not pending.matches(p.lstat()) or protected(p): return giu(...)`. Chốt G7 trên phần sót đã thử riêng, giữ được kho nguồn. Chưa thử cơ chế danh tính/durability hoàn chỉnh trên Windows.

### F04 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · G7

`co_an` dùng `git_ra` thay byte không UTF-8 bằng U+FFFD trước `lexists` (73–77, 693–696). Dựng Git POSIX với tệp tracked tên chứa byte FF, `git update-index --assume-unchanged`, sửa bản làm việc và đặt tuổi cũ. Status rỗng, T ghi `da_lam` không backup như B, mất nội dung riêng. Đây là lỗi có sẵn ở B và r2 khai đã chữa L6. Nếu `ls-files -v -z` trả mã cờ đúng nhưng kiểm nhầm tên, `assume-unchanged` và `skip-worktree` cùng mất chốt.

Giữ raw byte của bản ghi NUL-delimited đến lúc chuyển sang tên hệ tệp, ví dụ `out.decode("utf-8", "surrogateescape").split("\\0")` cho Git chạy trên POSIX, giữ lỗi decode theo chế độ bảo thủ nếu nền không biểu diễn được tên. Quét luôn đường `chua_theo_doi`, hiện decode theo `replace` và có thể nhận sai tên/untracked. Bản sao thử đã giữ `may.co_an` cho fixture byte FF khi tên thực tồn tại.

### F05 · P2 · `xoa-tac-dong-dich-lien-ket` · G1/G7

`xu_ly_sao_luu_cu` dùng `is_dir()` và tìm manifest qua symlink. `rmtree` từ chối symlink, callback của T lại `chmod` đối tượng theo liên kết rồi gọi lại hàm báo lỗi (536–541, 937–956). Dựng symlink tên backup quá 90 ngày tới thư mục ngoài `--sao-luu` có tệp manifest con. Linux ghi `da_lam`, symlink vẫn tồn tại và mode đích đổi từ 0755 xuống 0600. B không chmod. Cùng callback xuất hiện trong dọn phần sót, gỡ cây và dọn backup vừa tạo.

Đọc danh tính không theo liên kết trước khi thao tác, chặn reparse point đầu vào, và chỉ thử lại primitive gỡ dự kiến khi đúng lỗi chỉ đọc trên node thực. Ví dụ `if p.is_symlink() or is_junction(p): return giu(...)` và `if not readonly_unlink_error(fn, ex): raise ex`. Bản sao chặn symlink thư mục backup cho mode đích giữ 0755. Trường hợp junction và callback ở mức hệ điều hành Windows **KHÔNG ĐO ĐƯỢC**.

### F06 · P2 · `chuyen-doi-duong-dan-xoa-dai` · G1

Ghép `.dang-xoa-<8 hex>-` vào nguyên tên có thể vượt giới hạn **một thành phần**, dù tên nguồn hợp lệ và đường dẫn có tiền tố. Clone tên 245 byte tạo được, T cố rename sang tên 264 byte, lỗi `ENAMETOOLONG`, rc 4 và thư mục nằm lại. B trên Linux gỡ trực tiếp. `dai` (530–533) còn để nguyên đường UNC chuẩn `\\server\share`, trái yêu cầu tiền tố Windows cho rename/xoá. w01 đặt đường dài sâu trong `.git`, chưa đặt chính đường rename ở độ dài đó.

Dành ngân sách tên tạm cho phần cố định và mã ID rồi cắt phần tên người dùng theo đơn vị filesystem của nền. Trên Windows chuẩn hoá `\\?\UNC\server\share\...` và `\\?\C:\...` và giữ đường đã extended. Dùng cùng chuyển đổi cho sink rename và xoá. Tái hiện Linux qua `long_name`, kết quả chuỗi UNC từ `ntpath`. Phép rename UNC thực và giới hạn tên Windows **KHÔNG ĐO ĐƯỢC**.

### F07 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G4

`a.ban_moi` là trạng thái dùng chung. `hong` gọi `go_cay` trước khi xoá trường; nếu cleanup cũng lỗi, biên nhận không còn lỗi chính, không có đường backup và ứng viên sau thừa hưởng backup ấy (626–631, 796–802). Mô phỏng rename chia sẻ tệp và backup bị khoá lần dọn. A lỗi cleanup và B sạch không có backup, nhưng biên nhận của cả hai là `may.doc_loi backup locked`, rc 0 và một backup nguyên vẫn nằm lại. Không còn kết quả G2 `may.dang_dung` cho lỗi rename tương ứng. Độc lập, dòng 644 bỏ qua rc của lần `git status` thứ hai khi đã mở backup. Ép lần đó trả 128 trong khi status đầu bình thường, T vẫn xóa, ghi `da_lam` với `status.txt` 0 byte. B cũng bỏ qua rc ấy, G4 r2 khai sẽ bỏ backup và giữ ứng viên nếu lệnh Git hỏng giữa sao lưu.

Dùng trạng thái backup/phase riêng cho mỗi ứng viên, reset trước khi cleanup có thể lỗi và giữ lỗi gốc trong biên nhận. Ví dụ `backup = state.pending_backup; state.pending_backup = None`, thử cleanup và, khi thất bại, ghi đường còn lại và lỗi cleanup riêng. Kiểm rc từng lệnh Git trước khi coi backup sẵn sàng và dùng một lần đo status đã kiểm lỗi nếu dữ liệu đó đủ. Theo dõi cả thư mục backup vừa tạo dở và vị trí sau rename. Đo riêng lần lỗi bậc hai và ứng viên tiếp theo.

### F08 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G5/G6

Biên bắt lỗi hiện bắt sai phạm vi. `lenh_may` resolve và phân loại ứng viên trước vòng try (732–774), tiền đo chung G7 chỉ đổi `OSError` thành `Dung(3)`. Lỗi bộ nhớ ở preflight thoát dưới dạng `MemoryError`, không mã 3 theo G5. Ép một `Path.resolve()` của ứng viên ném `PermissionError` thì cả lượt thoát khi chưa xét ứng viên sau và không có biên nhận. Khi phép đọc Issue của thư mục thường ném `Dung(3)`, T ghi `D8.dau` và tiếp tục với mã 0 (885–889). Hành vi mục Issue này có sẵn ở B, nhưng G5 hứa `may.doc_loi` và G6 hứa `Dung(3)` nếu cả hai nguồn hỏng. Tương tự, Unicode/OSError khi đọc marker bị gộp vào nhánh marker không hợp lệ. G5 còn viết mọi lỗi khi xét ứng viên ghi `khong_do_duoc` trong khi G4 và bảng G9 cố ý dùng `loi` ở pha sao lưu/gỡ.

Tách rõ phase tiền đo chung, đọc riêng và gỡ trong đặc tả lẫn mã. Đưa điều tra đường dẫn của từng ứng viên vào biên ngoại lệ tương ứng. Ví dụ `except (Dung, *LOI_UNG_VIEN) as ex: raise Dung(3, ...) from ex` quanh các phép tiền đo chung. Ở việc đọc Issue, ánh xạ lỗi kép sang `may.doc_loi` trong biên ứng viên nếu quyết định tiếp tục theo G5. Đo màn lỗi chung trước mọi gỡ và màn lỗi ứng viên rồi vẫn chạy ứng viên tiếp theo. MemoryError hệ thống thật **KHÔNG ĐO ĐƯỢC**, phép thay đúng một lời gọi đã tái hiện lỗi thoát.

### F09 · P3 · `neo-commit-bi-xoa-cung-clone` · G9

Tag chú thích trỏ tree hợp lệ cho B `Dung(3)` và T `False`, tức từ dừng cả lượt thành giữ riêng `D8.neo`. Không thấy T gỡ cho trường hợp này. Hai mã đồng ý trên tag chú thích nhiều lớp trỏ commit, ref trỏ tree trực tiếp, HEAD rời có/không có trên máy chủ, stash riêng và nhánh/HEAD riêng của worktree. Cập nhật câu “cùng câu trả lời” và bổ sung ca theo chính sách an toàn đã chọn. Số tiến trình **bên trong** `neo_may_chu` cố định, còn tiền đo `TienDo._tag_commit` vẫn gọi theo tag có chú thích của máy chủ và w08 chỉ tăng tag trong clone.

### F10 · P3 · `phep-do-tuoi-khac-loai-tep` · G9

`co_tep_moi` (513–523) dùng mọi tên ở `os.walk` mục tệp. FIFO mới cho B `False`, T `True`. Hai mã cùng bỏ `.git` cấp gốc ở cả kiểu thư mục và gitfile, cùng giữ khi tệp mới nằm trong `.git` lồng hoặc symlink treo mới. Phản chứng FIFO là giữ bảo thủ hơn trên POSIX. Ghi ngoại lệ hoặc dùng cùng tiêu chí `is_file / is_symlink` khi lọc, giữ `lstat` cho tuổi và không duyệt `.git` gốc.

### F11 · P2 · `nghiem-thu-khong-phu-tung-chot` · A5 và chuyển lịch

A5 phân biệt được sai khác nếu tập chứa ứng viên thích hợp, nhưng hai tập rỗng và hai mã rc 0 mặc nhiên đậu. Hai lượt trước đó trong chính r2 đã không có `se_lam`. Cũng đậu nếu cả hai biên nhận ghi `khong_do_duoc` cho mọi ứng viên (rc của T chỉ căn cứ mục `loi`). Sau đó bước chuyển 2 dùng rc 0 và biên nhận, bước 3 dùng rc 0 **hoặc** mọi lỗi đã hiểu, nên có thể chuyển lịch mà không hề đo chiều xoá hay nhận diện lượt làm thật không đánh giá được cây.

Đòi bằng chứng dương có ít nhất một `se_lam` ở cả B+bọc và T trên mẫu phù hợp, bằng fixture có kiểm soát tại máy nếu mẫu thật rỗng. Ghi lần chạy hiện trường rỗng là chưa đủ cho chiều xoá và yêu cầu biên nhận đo xong, bao gồm xử lý `khong_do_duoc`. Kiểm cả đối chứng đỏ `B giữ / T se_lam` và `B se_lam / T giữ ngoài danh sách`. Kiểm thêm xem lịch thật có trigger đăng nhập/chạy bù xảy ra trước 12:07 hay không (D6), gắn biên nhận với **lượt thực đầu tiên** sau chuyển. Windows hiện trường **KHÔNG ĐO ĐƯỢC**.

### F12 · P3 · `nghiem-thu-khong-phu-tung-chot` · A1/A2/A3

A1 đồng nhất cả cây, nhưng kiểm mode B/T qua cây dựng tương đối từ B, không xác nhận hai tệp ở B là 100644. Blob không gồm mode và patch không đổi mode, nên mode sai giống nhau ở B và T đã đậu trong fixture: cả hai mode 100755 và A1 in `A1 DAT` sau cảnh báo của Git. Thêm `git ls-tree` cho cả hai tệp ở B và T, kiểm dương và fixture mode sai. A2 cần ghi rõ lệnh chạy riêng cặp 12 ID, vì CLI của test chỉ có `--mot-ca TEN` và chạy toàn bộ khi không đối số. A3 yêu cầu lưu danh sách từng ID cả B và T trong cùng một lần chạy theo M3(a), tệp JSON K6 chỉ chứa lượt T nên cần giữ đầu ra B cạnh nó. Sửa câu “phép đo Windows duy nhất” thành bộ test A3 duy nhất, vì A5 vẫn là một phép đo Windows bắt buộc trên cả hai máy. Ba điểm này không làm A1 chính mất khả năng phân biệt cây sai trên fixture chuẩn.

### F13 · P3 · `pham-vi-chot-giu-thu-muc` · G7

G7 nói giữ ứng viên có đường thật ngoài con trực tiếp của gốc clone và kho con lồng bên trong. `giu_may` miễn worktree khỏi chốt cha, còn `xu_ly_thuong` không có kiểm kho lồng. Probe `worktree` đăng ký worktree ngoài gốc, trên HEAD đã có trên máy chủ và tuổi hợp lệ, T gỡ thật. Probe `fresh_ordinary_nested` có thư mục thường có marker và kho Git lồng trong nó, T gỡ và giữ gói tar. Hai hành vi có sẵn ở B, với worktree ngoài gốc là đường worktree vốn được hỗ trợ và với thư mục thường có bản sao lưu. Làm rõ đặc tả rằng chốt đường dẫn trực tiếp có ngoại lệ cho worktree do chính `--kho` quản lý và câu “thay cho lỗi ở B” nói về kho lồng untracked của clone/worktree. Đo lại điều kiện giữ hoặc yêu cầu phục hồi cho mỗi loại nếu phạm vi thật rộng hơn.

### Các điểm có sẵn ở B hoặc lựa chọn cần viết tường minh

- **Có sẵn ở B:** diff HEAD có thể rỗng khi thay đổi staged rồi worktree bù về lại HEAD. B so bản dựng với worktree, không khôi phục index/stage riêng, nên hai mã đều có thể mất bản staged. Với `status` rỗng, đường gỡ không hề đi qua sao lưu trong cả B lẫn T. Kho lồng (untracked) đã có ca giữ trong clone ở T. Thư mục thường có marker và kho lồng là trường hợp khác: probe `fresh_ordinary_nested` ghi `da_lam` và tar chứa tệp kho lồng như B. Câu G7 nói “thay cho lỗi ở B” phù hợp với kho lồng untracked của clone. Phạm vi được nêu ở F13, bảo vệ gitlink ở F01.
- **Có sẵn ở B:** tên backup ngày không hợp lệ qua regex nhưng `strptime` ném `ValueError` sau gỡ, probe `old_phase` tái hiện không biên nhận. r2 đã khai loại thất bại cuối lượt này ngoài phạm vi. Kiểm gương chỉ đối chiếu nhánh với ls-remote ở cả hai mã. Thay đổi tag riêng giữa fetch và phép đo không được phát hiện bởi G8. Không đo race máy chủ thật trong phiên offline.
- Worktree đăng ký của chính `--kho` với HEAD trên server và ở ngoài gốc clone vẫn được gỡ (probe `worktree`), giống B. `giu_may` hiện miễn đúng loại đó khỏi `may.lien_ket`. G7 cần nói rõ ngoại lệ worktree đã đăng ký và giữ junction dẫn tới worktree ngoài phạm vi nếu chính sách muốn giữ các lối vào đó. Một liên kết trỏ về ứng viên thật tại gốc khác vẫn có thể làm đích hiện hai lần. Nhánh bỏ ứng viên con hiện kiểm tổ tiên đã ghi `da_lam`, không kiểm tổ tiên đã rename nhưng chưa xóa xong.
- Ở D9, thay đổi này không thêm xoá ref máy chủ hay xoá/tag dịch chỗ. Ở D6(a), ngưỡng 7 ngày từ #1948 vẫn có trong mã; bản vá dùng hàm gương chung có retry, không thay quyết định tuổi nhánh. D6(b) là lịch Windows, script lịch nằm ngoài write set. Việc gỡ cây bằng `may --ap-dung` và chuyển lịch theo đúng E4 của r2.

## ĐỐI CHIẾU G1–G9

| Mục | Kết quả đối chiếu và vị trí trong T |
|---|---|
| G1 | 530–555, 865, 909, 937–956 dùng sổ → rename cạnh nguồn → xoá cho clone/thường, không rename backup cũ. Phần sót đã qua rename dùng `go_cay`, worktree dùng Git. w01, w05 đạt. Tiền tố UNC, giới hạn tên thành phần và retry chmod sai đối tượng còn mở (F05, F06). |
| G2 | 550–553, 796–802: rename `PermissionError` cho `DangDung`, `giu/may.dang_dung` và riêng lý do này không tạo rc 4. w03 đạt. Khi backup cleanup cũng hỏng, mất biên nhận chính (F07). |
| G3 | 762–792: chỉ nhánh tên có prefix và cha là một gốc trực tiếp. Lượt có packet bỏ qua, chạy khô chỉ đọc sổ. Phần sót lạ giữ, path có sổ thì gỡ. Thiếu xác nhận danh tính, chốt giữ lại, đối chiếu backup, mã hoá đường dẫn (F03). |
| G4 | 626–631, 641–675, 796–802, 855–868, 906–912: backup bình thường trước gỡ, giữ sau rename hoặc gọi `worktree remove` và gắn đường khi lỗi. w05/w12/w14 đạt các nhánh lỗi đơn. Rc của status và lỗi bậc hai trong cleanup vi phạm hợp đồng (F07). |
| G5 | 732–778: `Dung(3)` và nhóm ngoại lệ của ứng viên được tiếp tục ở vòng bao, các status riêng do đường sao lưu/gỡ lo. Đo chung Git và gương thất bại theo Dung; `nguon_chung` OSError đã có ca. Tiền đo và resolve/đọc đặc thù có nhánh lọt hoặc sai mã (F08). Ứng viên con bị bỏ qua khi tổ tiên có mục `da_lam` của lượt này, đột biến bỏ chốt sống sót trên 87 ca. |
| G6 | 80–108, 182–189, 885–889: GET của may thử gh rồi REST không Authorization, không gọi danh sách PR. `nhanh`/`pr` dùng gh cũ qua constructor chung. w06 đo một GET và `nhanh` rc 3. Lỗi kép ở nhánh mặc định rc 3, lỗi kép ở Issue được đổi thành D8.dau, cần thống nhất với G5 (F08). |
| G7 | 693–714, 746–773, 805–846: `D8.symlink` khi thấy symlink, `may.lien_ket` cho đích ngoài ở clone/thường, `may.nguon_chung` có ca shared clone và worktree, `may.co_an` kiểm tệp trên đĩa. Kho lồng untracked cho `may.kho_long`. Còn các lỗ gitfile/commondir, phần sót, cờ index với tên byte và gitlink (F01–F04). Worktree đăng ký ngoài gốc được miễn `may.lien_ket` (F13). |
| G8 | 155–176, dùng qua 184 cho cả ba lệnh. w07 xác minh lệch hai lần rồi khớp và lệch mãi đều gọi đúng ba lần đo, rc tương ứng 0/3. Lỗi gọi fetch có rc khác 0 vẫn dừng theo Git, retry dành cho gương lệch. |
| G9 | 513–523, 573–600, 641–690: bỏ duyệt `.git` gốc và trả sớm với tệp mới. Ba lệnh batch có số tiến trình cố định trong phép neo. Khi có diff dùng đường dựng lại. Khi diff rỗng, lưu HEAD.txt rồi so tar. Khả năng phục hồi hỏng ở F01, sai khác giữ bảo thủ ở F09/F10. |

## LẦN THEO ĐƯỜNG GỠ VÀ BIÊN NHẬN

Chung trước gỡ gồm đọc gương và nhánh mặc định, dữ liệu packet/lease nếu có, danh sách worktree, cấm `--sao-luu` nằm trong ứng viên, đọc danh sách giữ (đọc hỏng dẫn tới giữ) và đo nguồn dùng chung. Biên nhận ghi `muc` với loại, đích, trạng thái, lý do, head nếu đã có và bản vá nếu được truyền. Khô chỉ cho `se_lam`, `giu`, `khong_do_duoc`.

| Đường gỡ | Chốt trước sao lưu/gỡ | Thời điểm sao lưu, phần còn lại khi hỏng, biên nhận |
|---|---|---|
| Clone | Bỏ symlink đã nhận dạng → lookup HEAD/nhánh và lọc packet → link/nguồn → `.claude/worktrees` → danh sách giữ → neo HEAD và ref → tuổi → kho lồng/cờ → ngưỡng 30 MiB → status. | Status có nội dung mới sao lưu. T lưu status/diff/untracked/HEAD/manifest, đọc đối chiếu, ghi sổ, rename rồi rm. Lỗi trước backup thì nguyên cây, `khong_do_duoc/may.doc_loi` theo biên bao. Lỗi trong backup hoặc sổ/rename giữ cây và dọn backup mới nếu cleanup được, thường là `loi`, riêng rename PermissionError là `giu/may.dang_dung`. Lỗi sau rename giữ backup đã tạo, tên gốc mất, phần sót ở tên tạm, ghi `loi` với đích gốc và `ban_va`. Thành công ghi `da_lam`. Quá ngưỡng cho `chuyen_lich/D8.lon` khi áp dụng, `giu` khi khô. |
| Worktree đăng ký bằng `--kho` | Cùng chuỗi giữ như clone, phép neo chỉ kiểm HEAD và nhánh checkout, miễn kiểm parent của gốc clone. | Bảo vệ backup từ lúc gọi `git worktree remove --force`. Git lỗi có thể để nguyên hoặc đã gỡ một phần, ghi `loi` và backup nếu có. Không có sổ rename tự làm. Thành công `da_lam`. Bản ghi Git worktree được prune sau xử lý nhánh cục bộ. |
| Thư mục thường | Marker đúng schema và packet khớp → link/nguồn → Issue đóng → danh sách giữ → tuổi → ngưỡng. Marker thiếu cho `giu/D8.dau`, hỏng/Issue đọc lỗi cho `khong_do_duoc/D8.dau`. | Luôn tar, manifest và đọc lại cây. Chỉ sau đó mới ghi sổ/rename/xoá. Lỗi trước rename xử lý như clone và chưa hề đổi tên. Lỗi sau rename giữ gói, phần sót và `loi` có `ban_va`. Thành công có `da_lam` và `ban_va`. |
| Phần sót | Tên có prefix đúng cấp và không lọc packet, kiểm sổ đúng path. Thiếu mục cho `giu/may.sot_la`. T bỏ qua chốt danh sách giữ và nguồn (F03). | Không sao lưu lại. Dry run có `se_lam`. Lỗi đọc sổ cho `khong_do_duoc/may.doc_loi`. OSError xoá cho `loi` và cây có thể còn một phần, `ban_va` rỗng. Xoá hết cho `da_lam`, chú thích xoá nốt. |
| Bản sao lưu cũ | Mục trực tiếp ở `--sao-luu`, đúng dạng tên, thư mục có manifest con, quá 90 ngày từ timestamp tên. | Không sao lưu lần nữa và không rename. Dry run `se_lam`. OSError xoá ghi `loi`, phần còn lại tùy điểm dừng. Xoá hết ghi `da_lam`. Symlink đủ điều kiện đang cho biên nhận dương sai và đổi mode đích (F05). Ngoại lệ ngoài nhánh bắt ở cuối lượt như timestamp không hợp lệ có thể ngắt toàn bộ trước khi ghi biên nhận, đã có ở B. |

## BẢNG SĂN

Chạy từ gốc sandbox với `export TMPDIR="$PWD/.review-tmp" PYTHONDONTWRITEBYTECODE=1`. Harness `.review-tmp/probes.py` tạo kho bình thường bằng `git init/clone/commit/worktree`, dùng Git thật tại đường local và thay các lệnh đọc GitHub bằng fixture. Những lỗi OS có ghi “fixture” hoặc “simulated” là mô phỏng tại đúng lời gọi. Output thô ở `.review-tmp/hunt.log`, dưới đây là trích kết quả thực. Rc trong tuple là của chương trình.

| Hướng độc lập | Lệnh | Output thật |
|---|---|---|
| Worktree byte khác với diff rỗng | `python3 -B .review-tmp/probes.py eol` | Hai mã `diff bytes 0`, status ` M data.txt`. B `(4, … 'loi' …) exists True`. T `(0, … 'da_lam' … True …) exists False`. |
| Commit riêng trong submodule bị cấu hình ignore | `python3 -B .review-tmp/probes.py submodule` | `status '?? untracked\\n' diff bytes 0`. B `loi` và còn cây. T `da_lam`, không còn cây, nguồn submodule chỉ có `published`. |
| Alternates của Git metadata tách khỏi cây | `python3 -B .review-tmp/probes.py alternate` | T phát hiện `b-meta` nhưng thiếu `a/.git/objects`. `a da_lam`, `b D8.giu`, `source_exists False borrower cat-file rc 128`. |
| Nguồn alternates ở phần sót có sổ và danh sách giữ | `python3 -B .review-tmp/probes.py leftover` | Chưa có sổ `may.sot_la`. Có sổ `da_lam`, `source_exists False borrower cat-file rc 128`. |
| Sổ ghi trước rename thất bại và bị tái dùng, tên chứa LF | `python3 -B .review-tmp/probes.py ledger newline_ledger` | `failed rename … may.dang_dung`, `stale ledger … da_lam … other_exists False saved []`. Fixture LF lần 1 `loi` giữ backup, lần 2 `may.sot_la`, `ledger rows 2`. |
| Neo ref, tag chú thích/lồng, HEAD rời và stash | `python3 -B .review-tmp/probes.py refs` | `annotated+tag nested B True T True`, `ref to tree B False T False`, `annotated tag to tree B Dung(3) T False`, HEAD served `True/True`, detached private/stash `False/False`, worktree private `False/False`, worktree served `True/True`. Log chốt `.review-tmp/refs-final.log`. |
| Tuổi tệp và loại path | `python3 -B .review-tmp/probes.py age` | `root .git only B False T False`, `nested .git file B True T True`, `dangling symlink B True T True`, `FIFO B False T True`, gitfile worktree `False/False`. |
| Cờ chỉ mục trên tên byte FF | `python3 -B .review-tmp/probes.py hidden` | `B '' … da_lam … exists False`, `T '' … da_lam … exists False`. Kết quả cuối sau khi hai fixture cùng xuất phát từ ref máy chủ đã chứa file. |
| Link ở đường xoá backup | `python3 -B .review-tmp/probes.py old_link` | `before mode 0o755`, T `(0, … 'da_lam' …) after mode 0o600 link_exists True`. |
| Tên thành phần dài và dạng UNC | `python3 -B .review-tmp/probes.py long_name unc` | `original length 245 rename length 264`, `[Errno 36] File name too long`, rc 4, `exists True backups 0`. UNC không có prefix extended trong phép mô phỏng đường dẫn. |
| Lỗi kép dọn backup và status hỏng trong backup | `python3 -B .review-tmp/probes.py cleanup backup_status` | `a/b … may.doc_loi … PermissionError: backup locked`, `backup_count 1`. Status lỗi lần 2 nhưng `dirty da_lam`, `exists False`, `saved status bytes 0`. |
| Phân loại lỗi tiền đo và lỗi riêng | `python3 -B .review-tmp/probes.py ordinary discover` | `issue query Dung(3) … D8.dau … good da_lam`, `shared preflight MemoryError escaped, later_exists True`, `PermissionError … receipt exists False later exists True`. |
| Mẫu dương/âm của so A5 | `python3 -B .review-tmp/compare_a5.py` | Hai biên nhận rỗng → `A5 red: False`. Hai biên nhận chỉ `khong_do_duoc` → `False`. Hai `se_lam` → `False`. Biên nhận giả giữ/xoá và xoá/giữ D8.giu → `True`. Xoá/giữ may.co_an → `False`. |

Bốn đột biến độc lập trong bản sao riêng. Mỗi bản có một thay đổi và chạy toàn bộ 87 ca Linux dùng mã thay thế. Log ở `.review-tmp/mutant-*.log`.

| Lệnh | Đổi chốt | Output |
|---|---|---|
| `python3 -B .review-tmp/custom.py rename-prefix` | Bỏ chuyển đường dẫn dài của riêng rename | `rename-prefix {0: 87}` |
| `python3 -B .review-tmp/custom.py candidate-exceptions` | Chỉ giữ OSError, bỏ UnicodeError/TarError/MemoryError ở nhóm ngoại lệ | `candidate-exceptions {0: 87}` |
| `python3 -B .review-tmp/custom.py skip-descendants` | Tắt bỏ qua ứng viên con khi cha vừa gỡ | `skip-descendants {0: 87}` |
| `python3 -B .review-tmp/custom.py old-readonly` | Backup cũ dùng rmtree không retry chỉ đọc | `old-readonly {0: 87}` |

Kết quả cho thấy lỗ coverage trên Linux, chưa suy diễn kết quả Windows. Log prototype `.review-tmp/prototype.log` chứa kết quả thử các guard cục bộ. Các dạng dữ liệu Git hỏng phức tạp như chuỗi metadata worktree sai lệch hoặc pack hỏng ở giữa chuỗi alternates chỉ xét bằng lời. Trong những ca đó, lookup trước gỡ phải phân biệt “không có phụ thuộc” và “không đọc được phụ thuộc”. **KHÔNG ĐO ĐƯỢC** với dữ liệu hỏng phức tạp.

## BẢNG ĐO

| Tiêu chí | Lệnh/nguồn | Kết quả |
|---|---|---|
| A1 block | Trích fenced bash từ đặc tả, thay chuỗi bốn chỗ điền bằng `"$@"` và so `a1-1901.sh` | Khớp từng byte sau thay. `env -i` xoá TMPDIR nên cung cấp một launcher `mktemp` trong PATH để đặt thư mục A1 dưới sandbox, giữ nguyên thân script. |
| A1 cây đúng / sai | `bash a1-1901.sh <fixture> <B> <T hoặc B> <patch>` | Đúng `A1 DAT adff0eb8b6a35441718c787b60ad30a6d6a8710d`, rc 0. Sai `A1 DO: T co cay 013cda6255bff9a77329fa5d05b521b10b44fbb8, dung ra adff0eb8b6a35441718c787b60ad30a6d6a8710d`, rc 0 như đặc tả. Fixture mode B/T 100755 cho `A1 DAT 2a59de1b9f29cefaa88d86775b12c7887b6c60ec` (F12). |
| A2 12 ca T và nền | `cay-T/ops/don_rac_test.py` gọi `chay_ca` cho ID `w*`, lặp với `DON_RAC_MA=$PWD/cay-kho/ops/don_rac.py` | T 12/12 rc 0. B w14 rc 0, w05 và w06 rc 4, w01/w03/w04/w07/w08/w10/w11/w12/w13 rc 3. Log `.review-tmp/cases-{T,kho}.log`. |
| A2 nhánh đột biến mới | `python3 -B manh.py cay-T i 4 w`, i=0,1,2,3 song song | Ca 3+3+3+3 / 12. Đột biến 8+7+7+7 / 29, tất cả bị giết đúng dấu hiệu. Log `.review-tmp/w-*.log`. |
| A2 toàn bộ | `python3 -B manh.py cay-T i 4`, i=0,1,2,3 song song | 87/87 ca, 170/170 đột biến chính, 7/7 tự kiểm. Bốn mảnh lần lượt (22,43,1), (22,42,2), (22,42,2), (21,43,2), mọi mảnh rc 0. Log `.review-tmp/full-*.log`. |
| A2 lint và diff | `python3 -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py`, `git diff --check B T` trên fixture | Ruff đúng ghim 0.17.8, `All checks passed!`, rc 0. Diff rc 0. |
| A2 selftest | `python3 -B scripts/tl.py --selftest` | B và T cùng `1778/1794`, rc 1, cùng 16 ID đỏ (diff dòng FAIL rc 0). Có sẵn ở B trong sandbox. A2 tổng thể chưa xanh. Log `.review-tmp/selftest-B.log` và `.review-tmp/selftest.log`. |
| A2 CI, audit CI và assurance | A2, M9, M12, K3/K4/K7 | **KHÔNG ĐO ĐƯỢC**. Phiên offline thiếu kết quả PR/CI trên ứng viên cấp lease. Kết quả 170/170 cục bộ chỉ xác nhận harness. |
| A3 | Kiểm mã harness và bộ đọc JSON K6. Log Windows được giao ở dưới | **KHÔNG ĐO ĐƯỢC** trên DESKTOP. K6 đọc đúng sha ứng viên, `os: Windows`, danh sách ID duy nhất, khác rỗng, mọi kết quả passed. M3(a) còn yêu cầu evidence đầy đủ cặp B/T với từng ID. A3 đưa T sang theo M4. |
| A4 | `python3 -B boc.py cay-T/ops/don_rac.py may --help` và cùng lệnh trỏ B | T rc 1, `bộ bọc không khớp công cụ, không xoá gì` do thiếu `con_moi`. B rc 0, in help. Log `.review-tmp/a4-{T,kho}.log`. |
| A5 | Đọc predicate và đẩy biên nhận fixture qua đối chứng POSIX ở bảng săn | Hai hướng sai khác chính đỏ được. Rỗng hoặc toàn `khong_do_duoc` vẫn qua (F11). **KHÔNG ĐO ĐƯỢC** trên ASUS/DESKTOP. Script ngoài kho và đối số thực không có trong checkout. |
| Thứ tự | `git log --first-parent`, log ASUS cung cấp, so `lam_cu`, `m14`, `m16` | Mốc #1948 có trên first-parent qua merge #1955 ở `3a2435b`. Log ASUS ghi Windows 10.0.26300.0 / Python 3.13.1 / Git 2.55.0.windows.5, LongPaths=1, 18:15:20Z–18:16:45Z, đúng blob. 14 ca cũ B 12/14, T 13/14, đúng hai/một ID đỏ trong r2. `m16` ghi bằng text `quy\\n` rồi kỳ vọng raw LF trong tar, khớp giả thuyết CRLF. `lam_cu` có nhánh dựa trên capability `os.supports_follow_symlinks`. Nội dung Issue #1962/#1977 và nguyên nhân runtime Windows **KHÔNG ĐO ĐƯỢC**. Trình tự theo r2 phù hợp với log và xung đột file test đã khai. |
| Kích thước | `git diff --cached --numstat` ngay sau khi áp patch trong clone | `212 43 ops/don_rac.py` và `254 4 ops/don_rac_test.py`. Tổng 2 tệp, +466/-47, hơn 450 đúng 16, dưới 500 đúng 34. Có đủ bốn trường `nang_tran`. Git local không shallow, cả neo ADR-0053 và ADR-0055 cho land rc 0, cha rc 128, có trên first-parent `origin/master` cục bộ. Ref mới của máy chủ **KHÔNG ĐO ĐƯỢC** trong phiên offline. Trần xin và lease còn cần thẩm quyền đã khai. |
| Chuyển hai máy | Đọc bước 1–4, A4 và D6(b) | Có trình tự lấy khoá, giữ file cũ, khô rồi lịch thật và rollback ghim B. `chay-may.ps1` và `cau-hinh.json` thực không thuộc hiện vật giao, nên bỏ chính xác một đối số, giành khoá, kích hoạt theo lịch và rollback đều **KHÔNG ĐO ĐƯỢC**. A4 đo đường chạy bộ bọc với mã B/T. Kiểm điều kiện dương của A5 và biên nhận lượt đầu ở F11. |

## CHỐT WINDOWS

1. M3(1). Diff hai tệp mã Python trong `ops/`, không thuộc làn lưu trữ M8.
2. M3(2). **`required`**. Diff thêm/sửa các dòng `os.name`, `subprocess`, `encoding=`, v.v. và đặc tả có `windows: required`. Bộ phân loại cục bộ `packet_loop._phan_loai_windows` trên cây fixture trả `required`. Dừng phân loại ở bước này.
3. M3(a). **KHÔNG ĐO ĐƯỢC**. Chưa có cặp B/T từ một lệnh trên DESKTOP, từng ID đủ 12 và đúng SHA B/T ứng viên. Log ASUS do người soạn đưa có 12/12 T và 1/12 B trên blob thử, không phải cặp A3 trên DESKTOP. A5 trên từng máy cũng chưa đo.
4. M3(b). Chưa thể xác nhận quan hệ tập đỏ trên máy bắt buộc. M3(c). Chưa có tập đỏ hợp lệ để đưa chủ kho quyết nếu chạm write set.
5. Khi đo, đưa ứng viên bằng M4, kiểm commit/tree/cha và chạy theo ADR-0057/0058/0059. Áp mốc báo chủ kho sau 15 phút và blocked sau 24 giờ nếu xác nhận máy không Online. Phiên này không đo trạng thái thiết bị. M3 chưa xanh, không có miễn do chủ kho cấp trong hiện vật đã giao.

Đối chiếu cuối lượt giữ nguyên checkout B và bản vá làm sẵn ở T. Còn mở 3 P1, 6 P2, 4 P3, thuộc 10 lớp. Tỷ lệ đóng lớp của lượt đầu là 0/10. Các sửa thử chỉ là prototype ngoài hai checkout.
