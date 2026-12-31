verdict: blocked
reviewed_sha: 620345de39396ab8d01dd928600413afb8b342c3
spec_sha256: 0d925a32c9044bdbcb0d67e6e900e072183c39cfc960e45f6b076f88a15a99b7

# wp1901 r3 · review đặc tả lượt 2

OpenAI Codex (GPT-6), Codex CLI, transport máy. Linux, Python 3.13.18, Git 2.43.0. Đã kiểm đúng commit và SHA-256 trước khi đọc bản vá. Tree của commit được giao là `7abafb30a47e8e02fe25500c6a6a19854d990c70`. SHA-256 bản vá là `f8e7ad5f4733bd3f67683b29705501bbcc0c939aed53010acdd702f254cebb77`. Bốn blob và mode 100644 ở hai phía đều khớp đặc tả. Cây thử `cay-T` có HEAD `c4e0848042f473276cc415d0208c7cb3422f6c30`, tree `e0ab4716fc52fd8fc08cfae8bb977b746a25d890`, cha cục bộ `284bae57ea8b1af124e1a4bf9d4f03b493f8ae69` cùng tree với commit đặc tả. Đây là cây thử, chưa phải SHA T được cấp lease. Hai checkout được giữ sạch. Các lượt xoá thử dùng Git thật với remote cục bộ, dữ liệu tổng hợp trong `.review-tmp` và phản hồi GitHub giả trong tiến trình.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | VÁ HỜ | `eol` giữ với rc 4 dù diff rỗng. `submodule` giữ `may.kho_long`. Biến thể `cache` có status chỉ untracked, diff rỗng và cờ index đều H. B giữ, T gỡ và mất byte tracked đã sửa. |
| F02 | VÁ HỜ | `alternate` giữ nguồn khi kho mượn có gitfile. `alternate_relative` giữ nguồn qua alternates tương đối và worktree. Hai biến thể U+2028 gỡ kho nguồn, `cat-file` từ kho mượn hoặc worktree còn lại đổi từ rc 0 sang 128. |
| F03 | ĐÃ VÁ THẬT | `leftover` có hoặc không có sổ cũ vẫn giữ nguồn và `cat-file` rc 0. `ledger` giữ clone mới theo tuổi. `newline_ledger` gỡ đúng sau khi sao lưu, không có sổ. Trường hợp mới có marker sau khi mất .git xem F17. |
| F04 | ĐÃ VÁ THẬT | `hidden` dùng đúng byte FF, T giữ `may.co_an`, B gỡ. `skip_worktree` giữ tệp mang cờ còn trên đĩa và vẫn gỡ clone có tệp mang cờ đã vắng. Tên untracked đi đường khác, xem F14. |
| F05 | VÁ HỜ | `old_link` giữ link và mode đích 0755. `w02` qua. Biến thể `retry_other_error` ném EIO trên tệp chỉ đọc, T thử lại và đổi mode inode có hardlink bên ngoài từ 0444 thành 0600. |
| F06 | ĐÃ VÁ THẬT | `long_name` đổi tên 245 byte thành tên tạm 18 byte, gỡ và có backup. `unc` qua mô phỏng ntpath. Ca 245 mã Unicode đa byte và đường drive/extended kiểm thêm bên dưới. UNC và rename dài thật trên Windows **KHÔNG ĐO ĐƯỢC**. |
| F07 | VÁ HỜ | `cleanup` với OSError giữ lỗi rename, backup và trạng thái riêng. `backup_status` rc 4, giữ clone, dọn backup. Biến thể dọn backup ném ValueError làm mất lỗi chính và đường backup. |
| F08 | VÁ HỜ | `ordinary` giữ D8.dau cho Issue như lời ngoại lệ mới, lỗi MemoryError tiền đo rc 3. `old_phase` ghi biên nhận khi có `da_lam`. `discover` vẫn dừng ở lỗi resolve một ứng viên, và biến thể chỉ có gỡ dở mất biên nhận. |
| F09 | VÁ HỜ | `refs` xác nhận khác biệt tag chú thích trỏ tree đã được ghi. Tag chú thích trỏ blob cũng làm B rc 3 trong khi T giữ D8.neo. Tag commit lồng, stash, HEAD rời và worktree cho kết quả tương ứng đã ghi ở bảng săn. |
| F10 | ĐÃ VÁ THẬT | `age` cho FIFO mới B False/T True như câu mới. Cùng bỏ .git gốc, cùng giữ symlink treo mới. `link_age` cho cùng kết quả True lúc symlink thư mục mới và False khi nó cũ. |
| F11 | VÁ HỜ | Gốc thử A5 có đối chứng POSIX cả hai chiều. Biên nhận thật tổng hợp `old_phase` có rc 3 và không có mục `loi`, vẫn lọt bước chuyển 3. |
| F12 | VÁ HỜ | A1 đúng cây đậu, T = B đỏ, mode sai ở T hay cả B/T đều không còn đậu. A2 đã nêu lệnh từng ID và A3 bắt lưu hai phía. Ba ca B vẫn hỏng ở khâu dựng hook, trái điều kiện M3(a) của A3. |
| F13 | ĐÃ VÁ THẬT | `worktree` gỡ worktree do --kho quản lý nằm ngoài gốc theo ngoại lệ đã ghi. `fresh_ordinary_nested` gỡ thư mục thường có kho lồng. `nested_restore` bung gói và xác nhận HEAD commit riêng của kho lồng còn nguyên. |

## BẢNG LỚP

Các lớp xuất phát từ lượt đặc tả 1. Cột cuối nêu các đường đã quét và điều kiện kiểm đóng của lớp.

| class_slug | Finding còn mở | Mức cao nhất | Trạng thái và cách kiểm đóng |
|---|---|---|---|
| `ban-sao-luu-khong-phuc-hoi-du` | F01, F14, F15 | P1 | Mở. Quét status/diff rỗng, index flags, byte tên tệp, gitlink, gói nhẹ và bung cây, clone/worktree dùng chung hàm lưu. Dựng lại dữ liệu từ bản sao và HEAD, kiểm byte, kiểu, danh tính tên và hardlink. |
| `kho-muon-doi-tuong-khong-duoc-giu` | F02 | P1 | Mở. Quét gitfile, commondir, cả đường tương đối và tuyệt đối, bắc cầu, worktree và đường bằng nhau. Sau từng lượt kiểm HEAD của kho còn sống bằng cat-file. |
| `chay-kho-khong-co-bien-ghi-ro` | F17 | P2 | Mở. Quét có/không sổ cũ, có/không .git, có/không marker, tuổi và nguồn chung. Chốt chính sách phần sót mất .git và kiểm cả hai kiểu marker. |
| `xoa-tac-dong-dich-lien-ket` | F05 | P2 | Mở. Quét clone/thư mục, dọn backup cũ và dọn backup vừa tạo qua cùng callback. Kiểm lỗi I/O, chia sẻ, chỉ đọc, symlink/junction và inode dùng chung. |
| `chuyen-doi-duong-dan-xoa-dai` | — | — | Đóng lỗi ghép tên và chuyển đổi chuỗi. Đã đo hai tên 245 byte và bốn dạng drive/UNC/extended. Phép đo Windows thật thuộc A3/A5. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F07, F08, F16 | P2 | Mở. Quét tiền đo, gỡ, dọn lỗi kép, worktree remove và hậu kỳ. Đo mã thoát, mục ứng viên sau, hai lỗi và biên nhận kể cả khi chỉ có gỡ dở. |
| `neo-commit-bi-xoa-cung-clone` | F09 | P3 | Mở. Quét HEAD, nhánh, stash, tag commit nhiều lớp, ref tree và tag chú thích đích tree/blob. Cập nhật câu hợp đồng theo kiểu đối tượng. |
| `phep-do-tuoi-khac-loai-tep` | — | — | Đóng. Đo tệp trong .git gốc/lồng, gitfile, symlink thư mục, symlink treo và FIFO. |
| `nghiem-thu-khong-phu-tung-chot` | F11, F12, F18 | P2 | Mở. Quét A1–A5 và điều kiện chuyển máy. Đo đối chứng âm cho mode, lỗi setup Windows và rc hậu kỳ có biên nhận. |
| `pham-vi-chot-giu-thu-muc` | — | — | Đóng. Worktree thuộc --kho ngoài gốc được gỡ. Kho trong thư mục thường được phục hồi từ tar, gồm commit lồng. |

Đóng 3/10 lớp còn mở ở lượt trước. Bản ghi lượt này vẫn giữ nguyên ID của các finding mang sang theo ADR-0069 Q5. Các finding mới bắt đầu từ F14.

## FINDING

### F01 · P1 · `ban-sao-luu-khong-phuc-hoi-du` · G9/D8

Ở T 661–663, diff rỗng và status chỉ có untracked vẫn chưa chứng minh được byte tracked khớp HEAD. `hunt_r3.py cache` đặt `core.trustctime=false`, làm cũ và refresh stat index của `data.txt`, thay bằng nội dung khác cùng kích thước, trả mtime về giá trị đã cache rồi thêm tệp untracked cũ. Git thật trả cờ H, status chỉ `?? untracked`, diff 0 byte. B bung cây và giữ clone, rc 4. T ghi `da_lam`, rc 0, gói chỉ có tệp untracked. Byte tracked riêng mất. Đây là hồi quy trên đường G9 có backup. Trường hợp status hoàn toàn rỗng là hành vi có sẵn ở B, được r3 liệt kê ngoài phạm vi.

Cách vá theo lớp là chỉ dùng đường nhẹ khi kiểm được nội dung và kiểu tracked từ đĩa đối chiếu dữ liệu nguồn, bỏ qua cache stat, hoặc dùng lại đường bung và so cây. Ví dụ chốt lựa chọn `if not diff and only_untracked(status) and tracked_matches_head(cay): ...`. Bản sao thử dùng lại đường bung cây đã giữ fixture `cache`, rc 4. Đo thêm checkout có filter và thuộc tính trước khi đưa phép xác nhận byte vào nhánh nhẹ.

### F02 · P1 · `kho-muon-doi-tuong-khong-duoc-giu` · G7/D8

T 716–736 dùng một hàm `splitlines()` kèm `strip()` cho gitfile, commondir, alternates và gitdir của worktree. U+2028 hợp lệ trong tên đường dẫn mà Python lại nhận làm dấu xuống dòng. `hunt_r3.py alt_unicode` dùng `git clone --shared` từ clone `a<U+2028>safe`, giữ kho mượn `z`, và xác nhận `cat-file -e HEAD^{commit}` rơi từ 0 xuống 128 sau khi T gỡ nguồn. `worktree_unicode` dùng `git worktree add --detach` tới một đường chứa U+2028. T gỡ kho chính, worktree còn trên đĩa nhưng `cat-file` cũng rơi từ 0 xuống 128. G7 khai đã chữa lỗi phụ thuộc có sẵn ở B. Các dạng gitfile bình thường, commondir có kho chính ngoài tập quét, alternates tương đối/bắc cầu và worktree còn sống đã được đo dương.

Cách vá chung là đọc đúng ngữ pháp từng định dạng, giữ byte đường dẫn và chỉ bóc dấu kết dòng thật. Lấy gitdir và common dir qua Git ở nơi có thể, xử lý mục hiện diện nhưng đọc lỗi như tiền đo hỏng. Ví dụ tại parser dòng LF `records = raw.split(b"\n")`, sau đó chuyển từng đường bằng `os.fsdecode` theo định dạng của Git. Bản sao thử chỉ tách LF, bóc CR cuối dòng, đã giữ cả hai nguồn và giữ `cat-file` rc 0. Windows thật **KHÔNG ĐO ĐƯỢC**.

### F05 · P2 · `xoa-tac-dong-dich-lien-ket` · G1

T 536–543 chỉ xét tên callback và bit ghi, rồi `chmod` theo đường dẫn. Theo G1 các lỗi khác phải được ném nguyên, đặc biệt khi việc đổi quyền có thể chạm đích khác. `hunt_r3.py retry_other_error` tạo hardlink 0444 từ một tệp bên ngoài vào .git của clone rồi giả đúng `unlink` của hardlink trả EIO. T vẫn gọi lại unlink hai lần và đổi mode tệp bên ngoài thành 0600 dù gỡ thất bại. B không có callback đổi quyền. Symlink ở đầu mục backup cũ được chặn đúng trong `old_link`. Cùng `go_cay` được gọi cho backup cũ, backup vừa tạo, clone và thư mục thường.

Chỉ thử lại lỗi phù hợp với cờ chỉ đọc trên đúng primitive và kiểm danh tính bằng `lstat`, gồm symlink/junction/reparse point. Ví dụ chốt đầu `if not isinstance(ex, PermissionError) or is_reparse(st): raise ex`. Cần cách gỡ tệp chỉ đọc có nhiều hardlink mà giữ quyền các mục còn lại, hoặc giữ thư mục nếu chưa làm được. Bản thử có chốt loại lỗi và kiểu node chỉ gọi unlink một lần cho EIO, giữ mode 0444. Các lỗi và reparse point thật trên Windows **KHÔNG ĐO ĐƯỢC**.

### F07 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G4/G5

T 798–808 bảo toàn lỗi gốc khi dọn backup ném OSError. Với lỗi phụ khác thuộc tập G5, `hong` để ngoại lệ đi ra vòng ngoài và vòng ngoài ghi như lỗi đọc. `hunt_r3.py cleanup_secondary` làm rename clone a hỏng bằng PermissionError rồi làm dọn backup ném ValueError. T ghi a `khong_do_duoc/may.doc_loi` chỉ kèm lỗi phụ, mất trạng thái `giu/may.dang_dung` và đường backup còn tồn tại. b vẫn gỡ được. Hành vi tương tự về scope bắt lỗi ảnh hưởng TarError/MemoryError nếu phát sinh khi gỡ. R3 chỉ mô phỏng OSError trong w15.

Dùng cùng tập lỗi G5 để bắt lỗi thứ hai, giữ riêng trạng thái và trường lỗi chính đã có trước khi cleanup. Ví dụ `except (Dung, *LOI_UNG_VIEN) as e2: ban_va, ghi = thua, f"{ghi}; {e2}"`. Đặt đường backup dự kiến ngay khi đã tạo được thư mục gốc của nó để lỗi tạo thư mục con cũng có đích dọn xác định. Bản thử chốt bắt lỗi phụ giữ đúng mã, lỗi rename và đường backup cho a, b vẫn gỡ và không dính backup của a.

### F08 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G5

T 770–776 phân giải đường dẫn và suy loại ứng viên trước biên lỗi riêng ở 786–793. `probes_r3.py discover` để liệt kê gốc thành công rồi ném PermissionError khi resolve đúng một ứng viên a. Mã trả 3, bỏ cả lượt, mất mục báo a và bỏ qua clone b hợp lệ. Đây là lỗi có sẵn ở B mà G5 khai cô lập theo ứng viên. Nhánh chung đã cải thiện mã thoát từ ngoại lệ thoát ra thành 3. G5 đã mô tả chính xác ngoại lệ D8.dau của marker/Issue. Phép thử riêng cho việc đọc Issue và MemoryError tiền đo đều khớp hợp đồng mới.

Tách liệt kê và chứng minh đồ thị dùng chung khỏi việc chuẩn hoá/đọc từng ứng viên. Dừng chung nếu không xác định được quan hệ dùng chung. Khi tiền đo chung đủ an toàn, lỗi riêng của ứng viên đi qua `except (Dung, *LOI_UNG_VIEN): ghi_khong_do_duoc(...)` rồi xét ứng viên sau. Canh hai ca với điểm ném lỗi riêng, một ca thiếu tiền đo buộc rc 3 và một ca ứng viên lỗi buộc ghi mục rồi tiếp tục.

### F09 · P3 · `neo-commit-bi-xoa-cung-clone` · G9

G9 liệt kê đúng khác biệt tag chú thích trỏ tree, còn bỏ tag chú thích trỏ blob. `hunt_r3.py refs_blob` tạo tag Git thật trỏ blob đã có trên máy chủ. B dừng rc 3, T giữ D8.neo và trả rc 0. Sửa câu sang tag chú thích có đích không thể bóc thành commit, chẳng hạn tree hoặc blob. Phần đo số lần gọi đúng cho ref trong clone. Tag chú thích của gương vẫn có chi phí riêng ngoài phép đo đó.

### F11 · P2 · `nghiem-thu-khong-phu-tung-chot` · Chuyển hai máy, bước 3

A5 thêm được chiều gỡ và giữ có kiểm chứng. Điều kiện chuyển lịch vẫn có thể duyệt một lượt thật hỏng hậu kỳ. `accept_r3.py a5` gỡ clone a rồi để thư mục backup có manifest và tháng 13 làm pha cuối ném ValueError. Mã trả 3, biên nhận ghi a `da_lam`, không có mục `loi` hoặc `khong_do_duoc`. Câu “rc 0 hoặc mọi mục loi có lý do đã hiểu” cho kết quả True trên tập lỗi rỗng, dù pha cuối đã dừng giữa chừng. A5 phần 2 hiện cho cả hai lượt cùng không đo được các mục cũ, nên việc nhận diện lượt thật và phân loại rc càng quan trọng.

Chốt biên nhận cùng lượt và chỉ cho phép trường hợp lỗi có chủ đích `rc == 0 or (rc == 4 and bool(loi) and all(da_hieu(x) for x in loi))`, đồng thời kiểm các mục `khong_do_duoc` theo A5 và lưu stderr. Trên chính biên nhận fixture, chốt sửa cho False. Bước sửa lịch và rollback trên Windows **KHÔNG ĐO ĐƯỢC**.

### F12 · P2 · `nghiem-thu-khong-phu-tung-chot` · A3/M3(a)

A3 định đậu khi T đạt và B chỉ đạt w14. Trong bộ cặp, ba ca B rơi vào lỗi setup trước khi đo hành vi: w05/w15 tra `go_cay` chưa có ở B, w06 tra `urllib` chưa nhập ở B. `DON_RAC_MA=… python3 -B cay-T/ops/don_rac_test.py --mot-ca <ID>` trả 4 trong cả ba ca và in `HONG:...:AttributeError`. Test runner gọi đây là lỗi vô can. Bảng ASUS cũng ghi HONG cho cả ba. M3(a) loại lỗi setup khỏi cặp xanh. A3 như viết vẫn đậu, và schema phía K6 chỉ kiểm lượt T nên chưa có cổng tự bác lượt B hỏng setup.

Đưa seam thử về API dùng chung với B/T, ví dụ thay `shutil.rmtree` trong probe gỡ và patch `urllib.request.urlopen` từ module chuẩn của chính bộ test. Do B không dùng fallback, ca vẫn có tín hiệu đỏ hành vi. Chốt A3 phải phân biệt `DO:<id>:` với `HONG:<id>:` và mã setup, chạy cặp cùng máy với đủ danh sách ID, hai mã SHA và log từng ca. Nếu giữ ba ca hiện tại thì kết quả M3(a) chưa xanh, xử lý theo E2. Windows **KHÔNG ĐO ĐƯỢC**.

### F14 · P1 · `ban-sao-luu-khong-phuc-hoi-du` · G9/D8

T 564–568 vẫn decode tên untracked với `replace`, và T 683–695 gom thành viên tar vào dict rồi chỉ so tập tên đã bị sửa. `hunt_r3.py names` tạo hai tệp hợp lệ trên POSIX, `local-<byte FF>` và `local-<ký tự U+FFFD>`, mỗi tệp nội dung khác. B dùng decode giống vậy nhưng đường bung cây phát hiện mất tên nên rc 4 và giữ clone. T ghi `da_lam`, rc 0. Tar có hai thành viên cùng tên U+FFFD, đều mang nội dung tệp thứ hai. Cả D8 lẫn điều kiện “đối chiếu từng tệp” G9 đều bị vi phạm. Đây là đường untracked, độc lập với cờ index ở F04.

Giữ bản ghi NUL và byte tên đến ranh giới filesystem. Ví dụ `ds = [os.fsdecode(x) for x in raw.split(b"\0") if x]`. Ghi danh sách tên bằng biểu diễn round-trip được, từ chối tên trùng hoặc số thành viên sai, kiểm bung và so tên/byte cho clone lẫn worktree. Bản thử dùng `os.fsdecode`, ghi danh sách bằng byte và giữ đường dựng lại đã gỡ clone sau khi lưu được hai thành viên khác tên, mỗi thành viên mang nội dung đúng.

### F15 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · G9

Đường nhẹ tại T 693 chỉ nhận tar member `isreg()` hoặc symlink. Hai tên untracked là hardlink đến cùng một file là dữ liệu thông thường. `hunt_r3.py links` tạo cặp bằng `os.link`. B bung gói, so đúng và gỡ, rc 0. T trả rc 4, “gói sao lưu lệch tệp local-b”, giữ thư mục và dọn gói. Lịch sẽ lặp lại lỗi này ở mọi clone có kiểu dữ liệu đó. Có thể chạm cả tệp bị ignore; chúng đi chung danh sách.

So loại hardlink và dữ liệu đích trong phạm vi gói, hoặc chọn đường bung và so khi thấy `any(i.islnk() for i in members)`. Thêm ca chứng minh khôi phục được hai tên, payload và inode dùng chung nếu hợp đồng yêu cầu. Bản thử quay về đường bung gỡ được cùng fixture, có backup.

### F16 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G3/G5

Sau rename, T 554–557 chỉ đính tên mới với OSError. `hunt_r3.py phase_after_rename` thay đúng lời gọi gỡ bằng ValueError thuộc G5. T lưu backup và ghi `loi` nhưng mất tên mới. Một lỗi khác dễ gặp hơn: `hunt_r3.py error_after_only_partial` làm gỡ đứt sau rename bằng OSError rồi để phép đọc backup tháng 13 thất bại. T 1031 chỉ ghi biên nhận khi có mục `da_lam`, nên rc 3 và không còn biên nhận, dù tên gốc đã mất, tên tạm và backup còn trên đĩa. Cả hai hiện tượng che nơi cần kiểm hoặc phục hồi sau khi có tác động thật.

Đính đích rename cho mọi lỗi G5 trong pha gỡ. Giữ biên nhận khi đã thực hiện thao tác gỡ hoặc đổi vị trí, dùng phase rõ hay chốt bảo thủ như `any(m["trang_thai"] in ("da_lam", "loi") for m in muc)`. Nếu ghi file biên nhận lỗi, phát rc theo hợp đồng và thử xuất biên nhận qua stdout để giữ dấu vết. Bản thử đã báo tên mới với ValueError và xuất biên nhận có mục lỗi, tên mới và backup khi hậu kỳ trả 3.

### F17 · P2 · `chay-kho-khong-co-bien-ghi-ro` · G3/A5

G3 hứa phần sót đã mất .git được giữ cho người dọn tay. A5 phần 2 lại nói T xét phần sót “như thư mục thường”. T 776 và 877–918 thực thi nghĩa thứ hai khi .git đã mất. `hunt_r3.py marked_remainder` cắt gỡ ngay sau khi .git bị xoá. Với clone không marker, lượt sau giữ D8.dau. Với clone có marker hợp lệ cho một Issue đã đóng và dữ liệu đủ tuổi, lượt sau sao lưu rồi gỡ thật. Điều kiện thư mục thường có marker là hành vi có sẵn ở B. G3 đưa ra bảo đảm giữ riêng trường hợp sau xóa dở, và bọc B có thể để lại những tên đó ngay khi chuyển lịch.

Cần một chính sách duy nhất cho .dang-xoa-* đã mất .git. Nếu giữ bảo đảm G3, có thể giữ bảo thủ bằng `if name.startswith(".dang-xoa-") and not co_git: ...`, kể cả khi marker hợp lệ. Nếu dùng điều kiện thư mục thường như A5, cần ghi đúng phạm vi gỡ của G3 và đo gốc thử với hai loại phần sót trước khi bỏ chúng khỏi so sánh. Thử âm có và không marker, cả tên cũ của bộ bọc và tên cố định của T.

### F18 · P3 · `nghiem-thu-khong-phu-tung-chot` · A1

Cây sai và mode sai đều bị chặn. Riêng mode sai là đối chứng xác định được nhưng script ra rc 1, im lặng, và văn bản xếp mọi trường hợp im lặng vào “không đo được”. Cả hai mode 100755 cho ra hiện tượng này. In `A1 DO` và chỉ rõ tệp/mode khi `ls-tree` đọc thành công mà mode sai. Giữ trạng thái chưa đo cho sự cố môi trường hoặc không đọc được đầu vào.

### Lỗi có sẵn ở B và giới hạn của phép đo

- Đã stage rồi sửa ngược working tree về HEAD, và vài cơ chế cache làm status hoàn toàn rỗng, vẫn có thể che dữ liệu trước khi vào đường backup. R3 nêu ngoài phạm vi. F01 tái hiện khác ở chỗ status có untracked và B giữ nhờ đường kiểm backup đầy đủ.
- Tag gương đổi giữa fetch và ls-remote --heads vẫn không được đối chiếu. G8 kiểm các cặp nhánh và sửa trường hợp lệch nhánh. Có sẵn ở B, r3 ghi rõ giới hạn.
- `chay-may.ps1`, cấu hình thật, khoá máy, task đã cài, hành vi reparse point và lần chạy bù/đăng nhập trên máy thật **KHÔNG ĐO ĐƯỢC**. Chỉ kiểm lịch theo D6(b), hợp đồng A4, điều kiện chuyển và fixture cục bộ.
