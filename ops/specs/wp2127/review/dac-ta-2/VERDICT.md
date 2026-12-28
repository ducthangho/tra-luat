verdict: changes_requested
reviewed_sha: f6355ee1cc8ca4ffd3203b4063f33c345644532a
spec_sha256: 7fdcbe2de105b9387488e506101152d38bcd1ea9b7f2a0d5f6a536b0bf5d2709

# Review đặc tả wp2127 r2 · lượt 2

Băm và HEAD của đặc tả khớp trước khi review. Đối tượng mã là bản vá đóng băng, trên B `0880408e1f24dc91027d0df2446ce6c5e166eb26` và T mẫu `fb918881073978918dfe4c93c7618789f62b19f9`. Số dòng mã trong các phần dưới đây theo `cay-T`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng |
|---|---|---|
| F01 · `xoa-tac-dong-dich-lien-ket` | VÁ HỜ | `don_rac.py:774–793`, `san.log:k19-mount` và ca chạy lại `m12n:diem_gan` xác nhận giữ khi **điểm gắn** nằm trong ứng viên. Chiều ngược lại, gắn dữ liệu của ứng viên ở kho mượn, vẫn làm hai ảnh đổi tên giống nhau trong khi thao tác gỡ xoá dữ liệu dùng chung. Xem F01. |
| F02 · `pham-vi-chot-giu-thu-muc` | VÁ HỜ | `734–771,798`, `san.log:k20-*` và `m12n` xác nhận giữ các ca mắt xích, đường qua `..`, tệp giữ, đích treo và dọn được các đối chứng. Đường được dò và đường mà `Path` mở còn khác nhau với dấu phân cách cuối tên. Xem F02. |
| F03 · `ban-sao-luu-khong-phuc-hoi-du` | VÁ HỜ | `937–941,975–991`, `san.log:k21-*` và ca chạy lại `m14f` xác nhận giữ bản chỉ index có và các tệp cờ index có tên UTF-8, đồng thời gói còn dữ liệu staged trùng cây làm việc. Tra tệp bằng tên đã mất byte vẫn bỏ lọt nội dung dưới cờ index. Xem F03. |
| F04 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | ĐÃ VÁ THẬT | `760–771,797–815,986,1037` bỏ phép `realpath` trên dòng giữ, cấp giá trị mặc định cho tổ tiên, chỉ hỏi CWD với tên tương đối và chạy phép tính trong chốt. `san.log:k22-nul` trả 0, có biên nhận và dọn cả nguồn lẫn đối chứng. `m12nb` đạt với `giu_nul` và `bien_nhan_ngoai`. |
| F05 · `nghiem-thu-khong-phu-tung-chot` | VÁ HỜ | Hai nhóm tên đường/điểm gắn và ca `m14f` có tín hiệu đỏ mới, 97 ID A2 khớp log và đăng ký. Toàn bộ các ca A2 chạy lại vẫn xanh với ba đường mất dữ liệu hoặc biên nhận nêu ở F01–F03. Xem F05. |

## FINDING

### F01 · P2 · `xoa-tac-dong-dich-lien-ket` · Điểm gắn ngoài cây vẫn có thể dùng nội dung trong cây sắp gỡ

`_diem_gan` chỉ lấy trường 5 của mountinfo, tức tên điểm gắn. `_chot_muon` chỉ đối chiếu tên ấy với checkout và admin của worktree (`774–793`). Hai ảnh Git của `_kho_can` (`689–703,734–757`) quan sát hiệu ứng đổi tên. Bind mount đang mở vẫn cung cấp cùng thư mục dưới tên điểm gắn dù tên gốc của thư mục đổi. Khi gỡ qua tên gốc, các mục trong thư mục dùng chung bị xoá. Điểm gắn ngoài đích không cản tác vụ xoá qua tên gốc.

**CHỜ ĐIỀU PHỐI ĐO · H23.** Dùng hai clone thử `git clone --no-local` trong gốc quét. Trong namespace mount cách ly, bind `nguon/.git/objects` vào `muon/.git/objects` và giữ `muon` bằng `--giu`. Sau bind, tạo commit riêng bằng `git -C muon commit --allow-empty -m chi-o-muon`. Ref riêng nằm ở kho mượn, còn đối tượng riêng nằm trong thư mục đang dùng chung. Làm cũ nguồn đủ D8. Kiểm `git -C muon cat-file -e <sha>^{commit}` trước, khi nguồn mang tên tạm, và sau lượt. Dự đoán chắc cao rằng trong lúc đổi tên, bốn phép hỏi và các mục liên kết của `muon` giữ nguyên, mountinfo chỉ có điểm gắn dưới `muon`, nguồn ra `da_lam` với `ban_va=null`, và commit riêng của `muon` mất. Đối chứng `k19-mount` đã đo chiều điểm gắn nằm trong nguồn. Cùng nguyên nhân áp cho thư mục refs, index/admin hoặc thư mục người dùng cần giữ nếu chúng nằm trong phần dữ liệu được gắn ra ngoài. Đối chứng thường nên dùng hai kho có object store tách biệt.

**Vá theo lớp.** Đối chiếu cả ranh giới mount bên trong cây gỡ và phần cây gỡ đang được các điểm gắn khác tham chiếu. Với Linux, dùng định danh hệ tệp và root của mountinfo, hoặc đối chiếu đối tượng thư mục của hai lối vào, có xét mount gắn từ tổ tiên. Áp dụng cho cây checkout và admin. Khi chưa phân giải được phần giao có thể bị xoá, giữ ứng viên liên quan hoặc ghi rõ không đo được. Ca đỏ phải kiểm đối tượng ở kho mượn sau lượt, kể cả nếu lệnh gỡ báo lỗi.

### F02 · P2 · `pham-vi-chot-giu-thu-muc` · Tên dò và tên thực sự được mở có thể khác nhau

`_phai_giu:760–771` gọi `islink` trên tên nguyên văn, lấy tổ tiên qua `Path(x).parents`. Với `/ngoai/lien/` hoặc `/ngoai/lien/.` và `lien` trỏ tới **tệp**, trên POSIX cả ba phép `islink`, `lexists`, `exists` trên tên nguyên văn đều sai. Tổ tiên gần nhất từ `Path(x).parents` là `/ngoai`, nên không có điểm dò nào dẫn vào ứng viên. Trong khi đó `Path(a.bien_nhan).write_text` ở `1162–1167` và `Path(a.giu).read_text` ở `511–518` bỏ dấu phân cách cuối hoặc `/.`, rồi đi qua liên kết.

**CHỜ ĐIỀU PHỐI ĐO · H24.** Dùng `git clone --no-local` tạo nguồn đủ D8. Tạo tệp `nguon/.git/bn.json` và symlink `ngoai/lien` trỏ tới tệp này, ngoài gốc quét. Dùng đúng chuỗi shell `--bien-nhan "$ngoai/lien/"`, sau đó thử `"$ngoai/lien/."`. Tạo đối chứng dùng tên `"$ngoai/lien"`. Dự đoán chắc cao rằng hai tên có hậu tố đều ghi được qua `Path` trước lượt, nhưng chốt bỏ lọt, nguồn bị gỡ và lúc ghi biên nhận thì phát sinh `FileNotFoundError`. Biến thể `--giu "$ngoai/lien/"` trỏ tới tệp cấu hình giữ trong `.git` chỉ liệt kê kho ngang cấp. Lượt đọc được danh sách, giữ kho ngang cấp, sau đó xoá tệp giữ duy nhất cùng nguồn và vẫn có thể báo `da_lam`. Cùng lỗi lệch biểu diễn có thể bỏ qua một mắt xích treo nếu đường đọc/ghi rút gọn hậu tố ấy trước khi đi qua liên kết.

Chiều giữ dư cần phân biệt ở cùng lớp. `_giu_theo_danh_sach:869–874` dùng dòng có thể là tên nhánh hoặc SHA. `_phai_giu:763–767` biến mọi token tương đối thành đường dưới CWD rồi bảo vệ cả tổ tiên hiện hữu. Nếu chạy từ một clone đủ D8, danh sách chỉ có tên một nhánh riêng của kho khác, token ấy có thể giữ clone hiện hành vì tổ tiên dò được là CWD. Độ chắc cao nếu chính token không trùng nhánh/SHA của clone hiện hành. Dùng bố trí `k20-cwd` + `git -C muon branch giu/rieng`, ghi `giu/rieng` vào danh sách, giữ các đối số đường còn lại tuyệt đối. **CHỜ ĐIỀU PHỐI ĐO**.

**Vá theo lớp.** Lấy tên hiệu dụng từ cùng giao diện thực sự mở nó, đồng thời giữ các thành phần có nghĩa với hệ tệp như `..` và các bước qua liên kết treo. Phân biệt ngữ nghĩa dòng nhánh/SHA và dòng đường dẫn khi lấy tổ tiên. Kiểm lại nguồn danh sách giữ, vị trí biên nhận và đường gói sau lượt bằng chính những tên mà bộ mở dùng.

### F03 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Tên tệp bị thay byte làm chốt cờ index bỏ sót nội dung

`git ls-files -v -z` cung cấp tên theo byte. `_che_giau:937–941` dùng `git_ra:72–76` giải mã UTF-8 với `replace` trước khi kiểm `lexists(p / d[2:])`. Tên POSIX có byte ngoài UTF-8 biến thành tên khác. Khi tệp thật bị `assume-unchanged` hoặc `skip-worktree` che và Git báo sạch, không có tín hiệu từ vế porcelain. Tệp tracked ấy cũng không nằm trong danh sách `--others`. Lượt khô có thể ghi `se_lam`, lượt áp dụng bỏ qua cả sao lưu và đọc lại theo `979–1001`, rồi báo `da_lam` với `ban_va=null`. Một chiều khác của phép tra sai tên là tệp cờ index vắng mặt có thể trùng sau giải mã với tệp khác đang có tên thật chứa U+FFFD. Xử lý tên theo byte ở vế này cũng loại được giữ dư do trùng tên.

**CHỜ ĐIỀU PHỐI ĐO · H25.** Trong repo thử POSIX, tạo tệp tên byte `b"du-lieu-\xff"` bằng giao diện tên byte của hệ tệp, `git add -- <tên>`, commit và đưa commit lên remote thử cục bộ để đủ D8.neo. Tạo clone bằng `git clone --no-local`; dùng `git update-index --assume-unchanged -- <tên>`, rồi ghi nội dung riêng vào tệp và làm cũ checkout. Chạy lần lượt khô và áp dụng với kho đối chứng. Kiểm porcelain sạch, bản ghi `ls-files -v -z` còn byte FF và tên sau giải mã mất byte không tồn tại. Độ chắc cao. Lặp với `--skip-worktree` khi sparse checkout tắt và Git còn cờ trên đường hiện hữu. Đối chứng `m14f` dùng tên UTF-8 thường, gồm sparse có đường vắng hợp lệ và staged/checkout được sao lưu.

**Vá theo lớp.** Tách record NUL ở dạng byte rồi tra tên theo biểu diễn hệ tệp không mất byte, như cách `_khoe` dùng `os.fsdecode` cho tên đường Git. Biểu diễn tên riêng cho JSON để tránh lỗi ghi UTF-8 do surrogate. Nếu chưa đo được tệp có cờ, giữ hoặc ghi rõ không đo được. Ca phải kiểm còn nội dung duy nhất sau lượt, cùng đối chứng tên thật có U+FFFD và đường vắng do sparse.

### F05 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 thiếu phản chứng cho ranh giới xoá và cho đường/tên mà bộ mở thực sự dùng

`m12n:diem_gan` chèn một dòng mountinfo có điểm gắn bên trong đích. Bản đo thật `k19-mount` cũng đo đúng chiều đó. Cả hai đều xanh cho mã bỏ lọt chiều ngược của F01. Các ca mắt xích và đường treo trong `m12n` dùng tên tương thích với `Path.write_text` và `Path.read_text`; chúng không nhận ra lệch tên ở F02. `m14f` dùng `a`, `moi` và `f_x`; toàn bộ tám đột biến index giết được mà lỗi tên byte của F03 vẫn lọt. Dùng ba bố trí H23–H25, ghi kiểm chứng sau lượt vào A2 và khóa bằng phản chứng đúng lớp. Vế A1 có tín hiệu đỏ thực, A3 tiếp tục chỉ đo sau approve. Phần khai kế thừa ghi “19 đột biến mới”; đối chiếu đăng ký r1/r2 cho **16 ID mới, 3 ID bỏ và 8 ID giữ tên nhưng đổi tuple**. Cần ghi rõ cách đếm hoặc sửa con số, tổng 97 ID đúng.

## BẢNG LỚP

| Class slug | Trạng thái lượt 2 | Lần xuất hiện theo Q4 |
|---|---|---:|
| `xoa-tac-dong-dich-lien-ket` | F01 mở P2 | 4 |
| `pham-vi-chot-giu-thu-muc` | F02 mở P2 | 4 |
| `ban-sao-luu-khong-phuc-hoi-du` | F03 mở P2 | 4 |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F04 lượt 1 đóng | 3 |
| `nghiem-thu-khong-phu-tung-chot` | F05 mở P3 | 4 |
| `kho-muon-doi-tuong-khong-duoc-giu` | Lỗi lồng kho kế thừa đã đóng. Biến thể mount ở F01. | 2 |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Lỗi tên tạm ngoài gốc kế thừa đã đóng | 2 |
| `mo-ta-pham-vi-bo-kiem-trong-issue`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone` | Không có finding lượt này | 2 mỗi lớp |

## ĐỐI CHIẾU G1–G6 VÀ GIỚI HẠN

1. **G1.** `883–898` dùng `CreateFileW` với DELETE, OPEN_REPARSE_POINT, OPEN_EXISTING và chia sẻ 7, chuyển đúng lớp 21, DWORD `0x13` dài 4 byte rồi đóng handle đã mở trong `finally`. Không có lệnh đổi thuộc tính. Điều kiện xoá đúng tên liên kết và từ chối thư mục/junction dựa vào handle Windows. `917–934` lặp `rmtree` với giới hạn kiểu `str`, tiền tố dưới ứng viên, tên chưa thử và số còn lại như khai. Linux kiểm lời gọi mô phỏng.
2. **G2.** `653–656` nhận symlink hoặc reparse tag junction bằng một lần `lstat`; lỗi đi ra nguyên. `901–914` tỉa thư mục con nếu là liên kết hoặc lỗi `lstat`. `925–934` chỉ tính số tệp một lần sau các điều kiện hợp lệ, ném lại lỗi gốc với `raise ex from phu` khi lời gọi xoá phụ lỗi.
3. **G3.** `833–846` bao bước nhận từng mục trong `try`, ghi `D8.symlink` hoặc `D8.doc` với ghi chú tối đa 300 ký tự, rồi giữ điều kiện dừng 2 cho đường sao lưu resolve nằm trong checkout. Lỗi liệt kê chính gốc vẫn ở ngoài bộ bắt theo giới hạn. `715–721,856–864` xét cả checkout, đích gitfile thông thường không NUL, tổ tiên và tên kề; bỏ lỗi đọc/giải mã như khai. Khử trùng theo cặp. Mục `loi/D8.muon` dừng vòng và bỏ cả pha nhánh/prune, sao lưu cũ kế tiếp; `1156–1167` xuất biên nhận và rc 4 nếu đích ghi được.
4. **G4.** `659–708,846–855` khử trùng gốc thật, quét lười một lần kể cả khi có lỗi, gom dấu hiệu Git và tên tạm độc lập, tỉa qua `_bo_qua`, bỏ `FileNotFoundError` trong callback. Bốn phép Git, đối số, lọc bốn tiền tố, giải mã đường rc 0, `listdir`, tỉa đường liên kết và `objects` trực tiếp, tám worker khớp. `774–793` đọc trường 5 với `surrogateescape`, giải mã bát phân, báo không đo được khi lỗi đọc trên Linux và dùng danh sách rỗng khi lỗi ở nền khác; trừ đúng `.git` gốc và admin. Giữ theo tên điểm gắn trước khoá/đổi tên. F01 nêu giới hạn về phạm vi dữ liệu thực sự bị xoá. `760–771` thu các đối số và dòng giữ theo công thức G4, thêm tổ tiên hiện hữu gần nhất, theo tối đa 41 lượt khi tên cuối là symlink, chỉ gọi `getcwd` cho tên tương đối. F02 nêu hai nơi công thức khác cách CLI mở hay hiểu tên. `785–815,986,1037` đặt chốt sau D8.lon và D8.index, chỉ khi áp dụng và trước sao lưu. Worktree khoá trước khi gọi phép đo, giữ khoá khi `ChuaTraTen`, thử mở khoá khi phép đo xong hoặc có lỗi đã khai; lỗi mở khoá chuyển thành `loi`. `724–757` từ chối đè tên tạm, đo qua hai trạng thái, trả ngược trong `finally`, thử tối đa 20 lần khi lỗi quyền với 0,25 giây giữa lần, gộp lỗi. Ưu tiên đường đổi trạng thái, chỉ so tiếp ảnh Git khi cần; lọc liên kết có thư mục cha thực nằm trong tên cũ/tạm. Ghi chú giữ hoặc lỗi giữ nguyên độ dài.
5. **G5.** `937–941,975–986` lấy porcelain đúng tham số, chỉ tỉa CR/LF cuối, xét hai cột trước khi kiểm tag `S` hoặc chữ thường từ `ls-files -v -z`. Kết quả chốt xuất trước nhánh chạy khô, ghi `giu/D8.index` và lý do. Sửa `.strip()` bảo toàn cột đầu. F03 chỉ ra chỗ tên được giải mã mất byte trước khi tra tồn tại.
6. **G6.** `1351–1390` có 19 kiểu đa nền, 13 POSIX, 1 Linux. `1393–1421` có 14 đa nền, 3 POSIX. `1424–1479` có 27 đa nền, 1 Linux. Chỉ các kiểu thuộc `loi_k` trong nhóm sau phải rc 4 và giữ nguyên `z_dat` chưa xử lý; các kiểu lỗi đo `khong_do_duoc` và các kiểu gián đoạn mô phỏng có khẳng định riêng. `1757–1765` kiểm 6 kiểu index ở cả hai chế độ, đọc lại cả bản staged và diff của đối chứng. ID, ca đích đã đăng ký và dấu neo của 69 `muon_*`, 8 `index_*`, 15 `chi_doc_*`, 2 `theo_*`, 3 `quet_*` có trong T. F05 nêu các bố trí còn lọt qua tập này.

Phần bộ bọc ngoài kho giống từng ký tự với r1. Các chỗ mới chỉ khai lợi ích trên lệnh gọi thẳng, và đúng với việc `boc.py:32–55,164–210` dùng bộ gỡ riêng và chỉ nối `lay_kho` khi chuyển vào hàm gốc. `sao_luu_git`, `sao_luu_thuong`, `tep_trong` và `so_cay` ở `521–526,568–650` khớp mục bảo toàn nội dung tệp và đích symlink, với giới hạn thư mục rỗng, metadata, tệp đặc biệt, dữ liệu quản trị và bộ lọc đã khai. Quy tắc đích sao lưu trong checkout, đích biên nhận vốn hỏng, bước sao lưu cũ và chạy khô khớp mã. Phạm vi bốn câu hỏi Git, liên kết ngoài phạm vi gỡ, phần dưới `objects`, kho lỗi sẵn, cấu hình, lịch sử sâu, partial clone, gốc sau thư mục liên kết, kho ngoài gốc, qua môi trường và thay đổi đồng thời được xét theo lời khai. Cổng Windows trực tiếp xem phần chốt dưới đây.

## BẢNG SĂN

| Hướng | Bằng chứng hoặc bố trí giao điều phối |
|---|---|
| H01 · Alternate trực tiếp, tương đối, bắc cầu và dữ liệu rác | `san.log:shared,alias,quoted,literal-cr`, `m12n:truc_tiep,tuong_doi,trung_gian,cham_cham` và `m12nb:alt_cu,nul_alt,rac`. Bốn tiền tố `_khoe:696` cùng đối chứng dọn khi alternate vốn hỏng hoặc Git chỉ đổi số liệu rác. |
| H02 · Kiểu kho, phạm vi gốc và kho lồng | `san.log:goc-la-git,h07-bare,h07-objects,explicit-object-root,j15`. `675–686,787–794` nhận bare/gitfile/kho có commondir, giữ kho lồng và tên tạm trong admin cả khi ở ngoài gốc quét. `i13-bare-gia,i13-git-gia` và `m12nb:thuong_kho,chinh_no` phân biệt dấu hiệu giả trong phép hỏi với việc chủ ý giữ dấu hiệu trong cây sắp gỡ. |
| H03 · Metadata liên kết và phạm vi lọc | `san.log:h09-ref,h10-reuc,hook-lien,i09-lf,i09-lf-common,j17,j17-that`; `689–703,755–757` giữ khi liên kết đến index/ref/hook ngoài đích gỡ đổi khả năng mở, cả khi stage rỗng còn REUC. Liên kết chỉ nằm trong cây sắp gỡ bị lọc đúng. |
| H04 · Lỗi đọc, khóa và phục hồi | `san.log:i10-gitdir,i10-hooks,i12-loi-sau,wt-chet,wt-tra-loi,j16`. `m12m` và `m12nc` chạy đạt cho lỗi nhận từng mục, quét lười nhớ lỗi, lỗi trả tên/khóa và đối chứng chưa chạy sau `loi`. Trạng thái Git 128→128 ở `j16` có từ lúc dựng. |
| H19 · Điểm gắn trong phạm vi gỡ | `san.log:k19-mount` giữ nguồn và commit riêng còn, đối chứng dọn. `m12n:diem_gan` kiểm cả giải mã khoảng trắng, `m12nc:diem_gan_loi` kiểm phân loại khi không đọc được mountinfo. Kiểm admin qua cùng tập `goc` ở `785–793`. |
| H20 · Biên nhận, đường gói và giữ qua mắt xích | `san.log:k20-bn,k20-cham,k20-sl,k20-giu,k20-tep-giu,k20-treo*,k20-ngoai,k20-vong,k20-cwd`. Cột `nguon con` và `duong con` xác nhận các ca cần giữ và đối chứng gỡ được. Các dòng có mảng mục trống không được dùng để suy ra mã giữ riêng. `m12n` và `m12nb` có khẳng định riêng về mục biên nhận. |
| H21 · Nội dung index và sao lưu | `san.log:k21-staged,k21-assume,k21-skip,k21-add,k21-sparse`; `m14f` đọc blob/tệp còn nguyên và đối chứng có bản staged trong diff. `m14b` đo rc 2 với đích sao lưu trong checkout, `m14c` đo ngăn gỡ khi dựng lại không khớp. Thư mục rỗng và dữ liệu quản trị thông thường ngoài phạm vi gói như khai. |
| H22 · Dòng giữ NUL | `san.log:k22-nul` và `m12nb:giu_nul`; `760–771` đi tiếp và mục biên nhận còn. `bien_nhan_ngoai` kiểm cơ chế CWD với đường tuyệt đối. |
| H23 · Mount từ dữ liệu ứng viên ra object store của kho mượn | **CHỜ ĐIỀU PHỐI ĐO.** Bố trí và dự đoán ở F01. Khác chiều `k19-mount`; so cả lúc tên tạm và sau khi gỡ. |
| H24 · Biểu diễn đường biên nhận và nguồn danh sách giữ | **CHỜ ĐIỀU PHỐI ĐO.** Bố trí và dự đoán ở F02. Phép đọc độc lập trên `/proc/self/exe/` và `/proc/self/exe/.` đã xác nhận cả ba phép dò trả sai trong khi `Path.open` mở được tệp. Ca kho kiểm thêm đối chứng bỏ hậu tố và dòng giữ là tên nhánh khi CWD ở trong ứng viên. |
| H25 · Cờ index và tên POSIX ngoài UTF-8 | **CHỜ ĐIỀU PHỐI ĐO.** Bố trí và dự đoán ở F03. Phép Python độc lập đã xác nhận `replace` đổi FF thành U+FFFD và `os.fsdecode` bảo toàn khả năng đổi lại thành đúng byte. |

## BẢNG ĐO

Đo trên Linux, Git 2.43.0, Python 3.13.18. `TMPDIR` trỏ vào `tmp` dưới sandbox. A1 tự dùng `env -i`, nên `mktemp` của A1 dùng thư mục mặc định của hệ thống. Sandbox khoảng 49–51 MiB.

| Phép đo | Kết quả |
|---|---|
| A1 · T và đối chứng B | Chạy lại `bash a1.sh <đường tuyệt đối cay-T> <B> <T> <đường tuyệt đối patch>`. `A1 DAT 9913b97e42bee9bb9418b7e24fcecd66844cc0f3`. Truyền B vào cả vị trí T cho `A1 DO`, cây thực `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Hai lệnh đều rc 0, dùng dòng DAT/DO làm kết quả. Kiểm cả mode/blob B/T và băm patch `69baf96896c7aef78ab36742de4ba9aac40efc18933db0b7e62082efa3f81fa9`. |
| A2 · Bốn ca được yêu cầu | Trên T, `m12n_giu_kho_dang_cho_muon`, `m12nb_chinh_no_ten_gan_va_thuong`, `m12nc_loi_va_khoi_phuc`, `m14f_giu_noi_dung_chi_index_co` đều mã 0 qua `python3 -B ops/don_rac_test.py --mot-ca`. Lần đầu `m12n` chạm giới hạn 65 giây khi chạy đồng thời; chạy riêng sau đó đạt. |
| A2 · Các ca còn lại | Tự chạy từng ID còn lại `m12b,m12m,m14,m14b,m14c,m14d,m14e`, đều mã 0. `ci1_mau_dang_ky_duong_va_am` mã 0 với Python tuyệt đối và PATH không có Git. `do-san/ca.log` ghi 35 đạt và `ci1=0`. |
| A2 · Đột biến nhắm đích | 97/97 dòng `GIET` của điều phối, 97 ID duy nhất; tập ID log, A2, đăng ký T khớp. Chuỗi gốc của từng đột biến có đúng một vị trí trong tệp đích. Log ghi tám đột biến đường giữ đã đo lại sau sửa cuối. |
| A2 · Lint và diff | `git diff --check B T` mã 0. `do-san/a1.log` báo Ruff 0.17.8 ghim CI đạt; tôi chạy thêm bản có sẵn 0.16.9 với `--select F --no-cache` và cũng đạt. |
| A3 · Trọn bộ | `not_run` theo ADR-0072 và đặc tả. Đếm tĩnh T có 102 ca, 342 đột biến chính và 7 tự kiểm phân hạng. `TONG: DAT` và selftest `N/N` thuộc bước sau approve. |
| Hồi quy và hiệu năng | Đối chiếu trực tiếp `do-san/san.log` với fixture và mã. H23–H25 chưa chạy bố trí kho. Mốc 101 kho, liệt kê 0,01 giây, 0,87 giây mỗi ứng viên kèm 20 đường là số đặc tả khai trước đóng băng, chưa đo lại. |

## CHỐT WINDOWS

1. **M3 bước 1.** Diff nghiệm thu B..T chứa hai tệp mã trong write set và nằm ngoài làn lưu trữ M8.
2. **M3 bước 2.** Đặc tả khai `windows: required`; diff mã thêm/sửa dòng chứa `os.name`, `os.sep`, `sys.platform` và `encoding=`. Chốt **required** tại bước 2.
3. **M3(a).** Cặp B/T trên cùng máy với danh sách ID bắt buộc là `not_run`. Dừng xét xanh tại (a). (b) chưa có tập đỏ để so; (c) chưa có kết quả thuộc write set để chuyển chủ kho quyết.
4. **Miễn.** Ghi nhận lời miễn mức kế hoạch của chủ kho cho đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge. Chờ neo lời miễn vào đúng SHA H và đúng bước/cổng theo ADR-0060, gồm `windows: <H> mien` cho phần Windows. T hiện là mẫu và chưa có H được approve.

## GHI NHẬN

- **Kích thước.** `git diff --numstat B T` cho `ops/don_rac.py +268/-15`, `ops/don_rac_test.py +470/-1`, tổng +738/-16 trên đúng hai tệp. ADR-0053 đặt trần cũ 6 tệp và +450. Khối `nang_tran` đủ bốn trường. Căn cứ +308 của wp2100 r5 khớp mẫu `3b7c467ae1b98f3e0abcff59435b0dfdee537f58` với B (+69 và +239). Trần chủ kho cấp 2 tệp/+750 còn 12 dòng, theo dữ kiện giao và tham chiếu trong đặc tả. Hai OID dẫn ADR-0053/0055 có trong kho. Đọc lại thẩm quyền và chứng từ từ bản cục bộ, theo yêu cầu ngoại tuyến. Chép khối nâng trần vào lease khi cấp theo ADR-0053.
- **Thẩm quyền.** Hai tệp trong write set không đổi E5. ADR-0067 xét E4 theo hậu quả, và D8 của ADR-0070 yêu cầu giữ dữ liệu chưa commit ngoài vùng gỡ rồi đọc lại trước khi xoá. F01 và F03 vẫn dẫn đến mất dữ liệu duy nhất theo mã, F02 làm mất đích biên nhận hoặc tệp giữ. Lời khai `không chạm E4` chưa đủ căn cứ cho bản đóng băng. Quyền duyệt băm, lease, merge và miễn cổng theo đặc tả vẫn thuộc chủ kho.
- **Số đếm.** Hồ sơ `wp2117` cho hai lớp ở 5 lần (kho mượn, nghiệm thu), một lớp ở 4 (phân loại), hai lớp ở 3 (tên tạm, sao lưu) và tám lớp ở 2. Theo Q3, 13 lớp vào `wp2127` cùng mốc 2. `so-xet-lai-1.yaml` có năm neo lớp cho `dac_ta luot=1`; đọc bản cục bộ, chưa đối chiếu metadata comment. Lượt 2 đưa bốn lớp mở lên lần 4, cần mục xét lại mới neo `loai=dac_ta luot=2` trước khi vá tiếp. Lớp phân loại đóng ở lần 3. Tỷ lệ hội tụ một chuyển tiếp là 1/5 (20%), chưa đủ hai chuyển tiếp thấp liên tiếp. Chưa có lớp chạm lần 5 trong packet. Trần kích thước không đổi trần số lượt.
- **Kết luận.** Ba P2 và một P3 mở. Ba bố trí kho mới có dự đoán theo mã và chờ điều phối đo. Không chạy A3 hoặc Windows, không sửa các cây và không push.
