verdict: changes_requested
reviewed_sha: 94c40b69da4a8a41b4abf9a1ee0057dc451f1581
spec_sha256: a56cc7f3bfcf619cad0a06fed0b4e8c073369be09cd4cb4a57aca6977fad6eeb

# Review đặc tả wp2117 r3 · lượt 3

HEAD và commit cuối chạm đặc tả trùng `reviewed_sha`. SHA-256 của blob tại commit đó và của tệp giao trùng `spec_sha256`. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T mẫu là `d67b5373af49dc41bf94ebc8e0adb24d2c8b466c`. Số dòng mã dưới đây chỉ cây T.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 2 | Nhãn | Bằng chứng trên T |
|---|---|---|
| F01 · `kho-muon-doi-tuong-khong-duoc-giu` | VÁ HỜ | `don_rac.py:693–702` tách hai đầu ra đường Git, bỏ đúng kết dòng, liệt kê gốc và truyền `onerror` xuống dưới. `m12n` đạt, `san.log:i09-lf,i09-lf-common` giữ nguồn và dọn đối chứng. Hai phép không đặc quyền `i10-gitdir,i10-hooks` giữ nguồn ở `khong_do_duoc`, index/hook còn. Lớp vẫn bỏ qua kho mượn độc lập nằm trong đích gỡ, xem F01/H15. |
| F02 · `khoi-phuc-ten-tam-khi-do-kho-muon` | VÁ HỜ | `675–686,756–762` giữ clone cha và admin khi tên tạm đã vào danh sách, `830–834` trả ngay sau lỗi phục hồi. `san.log:i11-cha` còn cả cây cha lẫn thư mục con mang tên tạm, `i12-loi-sau` rc 4 có biên nhận. `m12nc` đạt cả ca chứa tên tạm ở admin, nhưng admin của worktree có thể nằm ngoài nơi lập danh sách, xem F02/H16. |
| F03 · `nghiem-thu-khong-phu-tung-chot` | VÁ HỜ | `don_rac_test.py:1427–1477` thêm ca ném lỗi unlock, lấy gitdir trước lock, lỗi liệt kê, tên tạm dưới admin và kết thúc sớm. `m12nc` đạt và `dot-bien.log` xác nhận các đột biến tương ứng bị giết. Ca liệt kê chỉ tiêm lỗi ở `os.listdir` đỉnh nên A2 vẫn xanh nếu vòng duyệt con của `_khoe` nuốt lỗi. Xem F03. |
| F04 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | VÁ HỜ | `697–702` chỉ lấy đường trả rc 0 và dùng `normcase` để tỉa `Objects` trên Windows thông thường. `m12nb` đạt và `i13-git-gia,i13-bare-gia` gỡ nguồn. H14 được xem theo mã với miễn đo Windows ở mức kế hoạch. Phép so liên kết còn báo giữ oan khi đổi tên chính thư mục chứa liên kết; xem F04/H17. |

## FINDING

### F01 · P2 · `kho-muon-doi-tuong-khong-duoc-giu` · Kho mượn lồng trong thư mục bị gỡ được coi là một phần của ứng viên

`_kho_can` loại mọi điểm dò dưới đích đổi tên ở `734–737`. `lenh_may` quyết định theo từng ứng viên, theo thứ tự gốc ở `800–830`. Đặt clone cha sạch, đủ D8 ở `work/cha`. Tạo kho con độc lập bằng `git clone --shared <cha> <cha>/.git/kho-con`, rồi tạo một commit chỉ có trong kho con. Khai `--goc-clone work` trước `--goc-clone work/cha/.git` và ghi đường tuyệt đối của kho con vào `--giu`. Kho con được phát hiện và xếp hàng. Khi xét cha, chốt gạt kho con khỏi cả hai phép hỏi. Kho cha có thể vẫn sạch vì `.git` không thuộc cây làm việc cha và `tep_trong` bỏ mục ấy. `go_clone` có thể gỡ cả kho con lẫn commit độc nhất trước khi mã xét D8 của nó. Sau đó `git -C` trên ứng viên con đã lên lịch còn có thể làm lượt thoát rc 3 trước khi ghi biên nhận. Ca `chinh_no` hiện kiểm một kho nội bộ có thể đi cùng cha, nên không phân biệt được kho cần giữ trong bố trí này.

Cùng quy tắc loại trừ áp dụng cho kho độc lập bên trong một thư mục thường đủ điều kiện, hoặc trong vùng quản trị mà Git sẽ gỡ cùng worktree. Dữ liệu trong `.git` của clone cha sạch cho hậu quả trực tiếp nhất vì không có gói phục hồi của cha. G4 mô tả đúng phép loại theo `_duoi`. Cả mục tiêu và giới hạn đã biết đều thiếu điều kiện loại kho độc lập nằm dưới đích, trong khi các gốc có thể lồng nhau. **CHỜ ĐIỀU PHỐI ĐO**, H15.

**Vá theo lớp.** Lập phạm vi gỡ thực tế trước khi xử lý các ứng viên lồng. Phân biệt gitdir phụ của ứng viên với kho độc lập, kiểm các chốt giữ của các kho độc lập có thể mất cùng đích, và ghi nhận rõ khi đã xử lý một cây bao ngoài. Dùng ca giữ kho con cùng đối chứng kho nội bộ có thể gỡ và kiểm đọc lại object của kho con sau lượt.

### F02 · P2 · `khoi-phuc-ten-tam-khi-do-kho-muon` · Tên tạm dưới gitdir quản trị ngoài gốc quét vẫn có thể mất

`kho_git` giữ danh sách tên tạm lấy từ các thư mục đã đi qua. Điều kiện ở `756–762` so đích `gd` với danh sách ấy, còn `_ten_tam:715–721` chỉ dò đích Git, tên kề và các tổ tiên. Với `git clone --separate-git-dir <ngoai>/admin … <kho>` và `git -C <kho> worktree add <wt>`, gitdir quản trị của `wt` nằm trong `<ngoai>/admin/worktrees/…`. `kho_git` gặp gitfile ở checkout nhưng không đi vào đích bên ngoài. Trường hợp `--kho` là checkout liên kết tới một common dir ngoài các gốc có cùng cơ chế.

Nếu một lượt trước có khai chính `gd` làm gốc và chết sau khi đổi tên một clone con nằm trong `gd`, lượt sau bỏ gốc bổ sung ấy có thể gỡ `wt` cùng toàn bộ `gd`. Dùng kho mượn lồng dưới gốc quét và clone con chứa object duy nhất như `i11-cha`. Trước và trong phép hỏi, alternate tới tên cũ của clone con đều đã hỏng. Chọn cây admin không có liên kết hệ tệp nào đổi trạng thái khi thử. Lượt có thể ghi `da_lam` dù mất bản duy nhất có thể trả tên để khôi phục object. Quyền giữ cây chứa tên tạm ở G4 cần áp dụng cả cho `gd` mà chốt chủ động đổi tên và Git sẽ dọn. Ngoại lệ về kho mượn **bên ngoài** gốc không che trường hợp này vì checkout mượn nằm trong gốc và admin là đích gỡ. **CHỜ ĐIỀU PHỐI ĐO**, H16.

**Vá theo lớp.** Kiểm tra tên tạm ở mọi đích thật sắp gỡ, gồm cây làm việc và gitdir quản trị của worktree. Nếu đích quản trị chưa được liệt kê, dò đích ấy hoặc giữ với lý do không đo được khi không thể kiểm. Đối chứng bằng lượt có và không khai thêm gốc admin, rồi trả tên và đọc lại object.

### F03 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 chưa bắt được việc nuốt lỗi liệt kê dưới gitdir

`m12nc:liet_ke_loi` tiêm lỗi vào `os.listdir(g)` ở đỉnh. Bỏ riêng `onerror=_nem` khỏi `os.walk` trong `_khoe:699` vẫn giữ ca này và đột biến `muon_bo_listdir` có hiệu lực, trong khi `i10-hooks` dưới người dùng không đặc quyền có thể mất tín hiệu bảo vệ. Đặc tả có khai bỏ đột biến này vì `chmod` dưới root không gây lỗi. Có thể dùng cùng kỹ thuật tiêm lỗi của bộ kiểm trên một đường con và gắn riêng với lượt đo Gitdir ngoài gốc. Khi đó `os.listdir(g)` vẫn thành công, lỗi ở thư mục con phải tạo `khong_do_duoc`, và cả ứng viên lẫn hook phải còn sau khi trả tên. Hai ca mất dữ liệu ở F01/F05 và đích quản trị ngoài gốc ở F02 cũng vắng khỏi tiêu chí đỏ A2. Giữ các đối chứng unlock rc/ngoại lệ, gitdir lỗi trước lock, và rc 4 có biên nhận. Windows thật thuộc chốt M3. Vế chuẩn hoá CRLF có thể kiểm bằng dữ liệu mô phỏng nếu đưa vào A2.

### F04 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Dời vị trí của liên kết khỏe có thể ghi nhầm nguồn đang được mượn

`_khoe:699–702` đưa cả đường dẫn của liên kết và giá trị `exists` vào ảnh, rồi `_kho_can:753` xem mọi khác biệt là tín hiệu phụ thuộc. Tạo clone đủ D8 dưới một thư mục scratch trong gitdir của kho chính, khai scratch làm `--goc-clone`, và cho clone có một symlink/junction ở dưới `.git` riêng trỏ tới đích ngoài cả hai kho. Khi đổi tên clone, vòng đi trong gitdir của kho chính vẫn đi vào clone có hậu tố tạm. Tên của liên kết trong hai ảnh khác nhau dù cả hai đều trỏ tới cùng đích còn sống, và Git của kho chính không dùng liên kết đó. Nguồn có thể nhận `giu/D8.muon`; clone đối chứng có thể dọn. Cùng cơ chế với ứng viên thư mục thường chứa liên kết và với scratch trong common dir. Giới hạn ghi việc giữ khi liên kết hỏng và khi kho khác bị ghi giữa hai ảnh; ở đây chính phép đổi tên làm lệch trường đường dẫn. **CHỜ ĐIỀU PHỐI ĐO**, H17.

**Vá theo lớp.** Khi đo kho đã được Git xác nhận, so các liên kết thuộc chính kho ấy và nằm ngoài đích đang dời. Đo hết các liên kết còn lại có đường dẫn qua đích. Dùng hai ca riêng cho liên kết nằm trong ứng viên với đích ổn định và cho liên kết của kho mượn có đích ẩn theo ứng viên.

### F05 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Worktree có thể được gỡ cùng bản sao lưu vừa xác minh

`lenh_may:811–813` chỉ cấm `--sao-luu` nằm trong đường checkout của ứng viên. `_chot_muon:759` biết đích quản trị thứ hai, nhưng chức năng kiểm đích sao lưu không dùng đường này. `sao_luu_git:591–635` có thể tạo và đọc lại bản sao lưu thành công ngay dưới gitdir quản trị. `git worktree remove --force` ở `950–956` sau đó xóa checkout cùng gitdir quản trị; biên nhận vẫn có thể ghi `da_lam` với `ban_va` nằm trong phần vừa xóa. Chỉ cần thay đổi tracked hoặc untracked cũ, duy nhất trên worktree đủ D8.

Dùng worktree chuẩn tạo bằng `git worktree add --detach <wt>` từ ref máy chủ, và `--sao-luu <gd>/ban-sao` với `gd` lấy từ `git -C <wt> rev-parse --absolute-git-dir`. Ca có thể xảy ra với common dir mặc định hay bên ngoài, và khi thư mục sao lưu bằng chính `gd` hoặc là hậu duệ của nó. Đối chứng dùng thư mục cùng cấp với `gd`. Đây là lỗ có sẵn ở B trên đường worktree, đi ngược lời bảo đảm sao lưu của packet và ADR-0070 D8. **CHỜ ĐIỀU PHỐI ĐO**, H18.

**Vá theo lớp.** Dùng chung phạm vi gỡ thực tế để kiểm đường sao lưu đã chuẩn hoá của cả lượt, gồm mọi gitdir quản trị sắp gỡ, trước mọi thao tác ghi và xóa. Khoá bằng ca worktree bẩn kiểm cả trạng thái trên đĩa và khả năng dựng lại từ đường dẫn trong biên nhận.

## BẢNG LỚP

| Class slug | Finding và mức mở | Gốc lịch sử và bằng chứng để đóng |
|---|---|---|
| `kho-muon-doi-tuong-khong-duoc-giu` | F01 · P2 | F01 ở cả hai lượt trước, kế thừa wp2106. H01–H05/H09–H10 cùng H15 bao quát cách nhận và đo phụ thuộc, kể cả đối chứng kho lồng tự gỡ và kho lồng cần giữ. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | F02 · P2 | F02 ở cả hai lượt trước. Các cặp tên, khoá, biên nhận và tổ tiên đã kiểm ở H06–H07/H11–H12. H16 đòi kiểm cả đích quản trị ngoài gốc và đọc object sau trả tên. |
| `nghiem-thu-khong-phu-tung-chot` | F03 · P3 | F03 ở cả hai lượt trước, kế thừa wp2106. Ca A2 màu đỏ khi bỏ xử lý lỗi liệt kê con, hoặc khi mất các bảo đảm phạm vi gỡ và sao lưu đang mở. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F04 · P3 | F04 lượt 2, kế thừa wp2106. Dữ liệu giả, rác, alternate, phạm vi lỗi và biên nhận ở H05–H06/H13–H14. H17 xác nhận phân biệt liên kết thuộc kho mượn với liên kết chỉ dời theo tên ứng viên. |
| `ban-sao-luu-khong-phuc-hoi-du` | F05 · P2 | Kế thừa qua wp2106 từ wp2100/wp2056. H08 xác nhận luồng sao lưu hiện có. H18 kiểm vùng quản trị và dựng lại từ biên nhận sau gỡ. |

Ba lớp P2, hai lớp P3. F01–F04 giữ ID và slug của lượt 2. F05 là lớp kế thừa tái mở trong chuỗi wp2117.

## BẢNG SĂN

| Hướng | Bằng chứng, đối chứng hoặc phép đo giao điều phối |
|---|---|
| H01 · Alternate và tên đường | `m12n` đạt cho trực tiếp, tương đối, qua trung gian, alias và CR ở tên nguồn. `san.log:shared,alias,quoted,literal-cr,h08` giữ nguồn, Git 0→0, dọn `z_dat`. `696` chỉ giữ bốn tiền tố số liệu và alternate. |
| H02 · Nhận diện dưới nhiều loại gốc | `675–686` gom dấu hiệu độc lập và tỉa thư mục liên kết. `san.log:h07-bare,h07-objects,goc-la-git,explicit-object-root` giữ nguồn và dọn `z_dat`. `m12nb:lien_ngoai` kiểm tỉa junction mô phỏng và đối chứng không dọn kho ngoài qua liên kết. |
| H03 · Gitfile, common dir và admin | `m12n:lien_git,objects_ngoai,commondir,quan_tri,gitdir_rieng` đạt. `san.log:submodule,valid-gitfile-suffix,valid-commondir-suffix,worktree-borrower,worktree-admin` giữ nguồn. `736–743,759` cho thấy riêng worktree có thêm đích admin phải đổi tên. |
| H04 · Ref, HEAD, index và hook | `san.log:h09-ref,h09-head,h09-ref-mot-minh,h10-reuc,hook-lien,cau-hinh-lien` giữ nguồn, Git 0→0. `h10-reuc` có stage rỗng và REUC có dữ liệu. `m12n` kiểm khả năng đọc sau lượt và `for-each-ref` theo `695`. |
| H05 · Object store và tín hiệu giữ thừa | `san.log:part-pack,separate-objects` giữ nguồn. `h10,rac-count,nul-alt,ordinary-dotgit,ordinary-signature` gỡ nguồn và `z_dat`. `696,702` lọc số rác và tỉa phần dưới `objects`; các liên kết vào pack cha hoặc object store vẫn qua tín hiệu của Git. |
| H06 · Biên lỗi quét, hỏi và ứng viên độc lập | Tự chạy `m12m,m12nc`. Lỗi nhận từng mục cho `D8.doc` và còn dọn đối chứng. Lỗi kiểm kê và liệt kê cho `D8.muon` và bảo toàn đích. `mot_lan_loi` kiểm nhớ lỗi, `hoi_loi_sau` kiểm sau trả tên, `muc_bien_mat` kiểm trường hợp mục biến mất. |
| H07 · Khoá và trả tên worktree | `san.log:wt-chet,wt-tra-loi` có rc 9 hoặc 4 ở lượt đầu. `prune --expire now` giữ admin, lượt giữa rc 0, đổi tên và mở khoá tay xong Git rc 0. Nhãn `da_lam` cuối thuộc lượt sau phục hồi. `m12nc` khóa ca hai lỗi trả tên, lỗi unlock dạng rc và dạng ngoại lệ, gitdir lỗi trước lock và lỗi lock có sẵn. |
| H08 · Gỡ qua handle, sao lưu và đọc lại | Tự chạy `m12b,m14,m14b,m14c,m14d,m14e` đạt. Ca `m14b:1760–1765` chặn sao lưu trong **checkout** của clone. `don_rac.py:851–902,930–959` đặt gỡ sau chốt D8 và bước đọc lại. H18 kiểm vùng Git sẽ gỡ ngoài checkout. |
| H09 · LF trong gitdir hoặc common dir | `san.log:i09-doi-chung,i09-lf,i09-lf-common` cho Git 0→0, nguồn giữ và đối chứng dọn. Hook ở common dir còn, index còn đọc được. `693–698` bỏ đúng dấu kết dòng và không chia đường Git theo LF. |
| H10 · Gitdir và thư mục con không liệt kê được | `san.log:i10-gitdir,i10-hooks` chạy dưới người dùng không đặc quyền. Index đọc được và hook còn, nguồn `khong_do_duoc/D8.muon`. Dòng log `i10-gitdir` cụt ở cột đối chứng; `i10-hooks` xác nhận cả `z_dat` được giữ. So `_nem:663–665` và `698–702`. |
| H11 · Dọn tổ tiên của tên tạm | `san.log:i11-cha` xác nhận cha và thư mục con mang tên tạm còn; phép Git trước/sau là 128/128 vì chưa trả tên. `m12nc:chua_ten_tam` kiểm thêm trả tên rồi đọc object và giữ tên tạm dưới admin thật trong gốc. |
| H12 · Ứng viên lỗi sau lỗi phục hồi | `i12-loi-sau` và `m12nc:loi_sau` xác nhận rc 4, còn biên nhận và chưa tới ứng viên sau. `831–834` chặn luôn nhánh dọn ref và sao lưu cũ trong trường hợp ấy. |
| H13 · Dữ liệu giả Git | `i13-bare-gia,i13-git-gia` và `m12nb` cho nguồn và đối chứng được dọn, Git của checkout độc lập vẫn rc 0. `697` lọc theo rc của hai câu hỏi đường. |
| H14 · Tên `Objects` trên Windows | Xem `702`. `normcase("Objects")` trên Windows thông thường cho `objects`, nên tỉa trước khi xuống nhánh. H14 chưa đo trên Windows theo miễn của chủ kho; không dùng để báo M3 xanh. |
| H15 · Kho mượn độc lập lồng dưới cha đủ D8 | **CHỜ ĐIỀU PHỐI ĐO.** Tạo clone cha sạch từ máy chủ, `git clone --shared` kho con vào `cha/.git/kho-con`, `git commit --allow-empty` một commit riêng ở con, ghi con vào `--giu`. Khai hai gốc theo thứ tự ở F01; kiểm thư mục, `git cat-file -e` cho commit riêng và biên nhận. Đảo thứ tự gốc để kiểm khả năng biên nhận ghi giữ con trước khi cha gỡ con. Đối chứng chuyển checkout con ra cạnh cha và xác nhận chốt giữ nguồn theo alternate. Độ chắc cao theo `737,800–830,906`; việc cha đáp ứng hết D8 là điều kiện dựng ca. |
| H16 · Phạm vi phục hồi của admin tách ngoài gốc | **CHỜ ĐIỀU PHỐI ĐO.** Dùng `git clone --separate-git-dir` và `git worktree add` như F02. Đặt clone con trong admin, tạo commit riêng và checkout mượn nằm trong gốc bằng `git clone --shared`, rồi reset clone con về ref máy chủ. Dừng lượt đầu có khai admin làm gốc ngay sau khi đổi tên clone con. Giữ worktree khỏi lượt đầu bằng D8.giu. Lượt sau bỏ gốc admin và bỏ mục giữ, xem tên tạm, biên nhận và khả năng trả tên để đọc object. Đối chứng giữ gốc admin. Độ chắc cao khi admin nằm ngoài mọi gốc và các ảnh Git còn lại ổn định. |
| H17 · Vị trí liên kết đổi nhưng đích còn khỏe | **CHỜ ĐIỀU PHỐI ĐO.** `git clone --no-local` nguồn và đối chứng đủ D8 vào scratch dưới gitdir kho chính, thêm liên kết riêng trong `.git` của nguồn đến tệp ngoài hai kho. Khai scratch làm gốc clone. So đường liên kết và `exists` ở hai ảnh, kiểm Git kho chính và trạng thái dọn. Đối chứng bỏ liên kết, rồi thử biến thể liên kết đặt ở bên kho mượn và trỏ vào nguồn. Độ chắc cao theo `699–702,753`. |
| H18 · Bản sao lưu chung đích gỡ với admin | **CHỜ ĐIỀU PHỐI ĐO.** Dựng `git worktree add --detach` rồi sửa tracked và thêm untracked với tuổi đủ D8. Lấy `gd` bằng Git, chạy `may --ap-dung --sao-luu <gd>/ban-sao` bằng fixture máy chủ cục bộ. Kiểm rc, `ban_va`, checkout, gitdir và khả năng dựng lại nội dung sau lượt. Đối chứng dùng đích sao lưu ngoài cả hai cây. Độ chắc cao theo `811–813,949–959`; phép đo cần xác nhận `git worktree remove` xóa cây admin và đường sao lưu trong đó. |

## ĐỐI CHIẾU G1–G5 VÀ BỘ BỌC

1. **G1.** `851–866` mở handle với `DELETE` và `OPEN_REPARSE_POINT`, dùng lớp 21 và DWORD `0x13`, đóng handle đã mở trong `finally`. Không có thao tác đổi cờ thuộc tính. `885–902` thử lại `rmtree` theo nền, kiểu tên, tiền tố, tập tên đã thử và số còn lại. Thao tác xóa chính liên kết và hành vi từ chối thư mục/junction theo hợp đồng handle; Linux kiểm lời gọi mô phỏng, tính chất trên NTFS thật không được đo trong lượt này.
2. **G2.** `653–656` dùng một `lstat`, nhận symlink và tag junction, truyền lỗi gốc. `869–882` tỉa thư mục liên kết và thư mục con lỗi lstat trước khi đếm. `895–902` tính giới hạn một lần sau khi qua các điều kiện đầu, giữ `PermissionError` gốc và nối lỗi gỡ phụ.
3. **G3.** `801–810` bọc bước nhận từng mục, ghi mã đã nêu và giới hạn 300 ký tự cho lỗi nhận. G3 tóm tắt việc thêm `ung`; mã còn gọi `(p / ".git").exists()` trong cùng `try` để chọn clone hoặc thư mục thường. `824–832` khử trùng theo cặp đường đã resolve và loại, áp `_ten_tam` trước cả ba loại và trả ngay sau `loi/D8.muon`. `715–721` đọc gitfile thường với bộ bắt `OSError, ValueError`, kiểm NUL và đi lên các tổ tiên. Kiểm tra sao lưu đi trước vòng xử lý nhưng chỉ phủ đường checkout, xem F05.
4. **G4.** `675–686,814–823` duyệt các gốc thực, gom riêng kho và tên tạm, khử trùng gốc và gitdir, lưu lười cả lỗi. `692–708` hỏi đúng bốn lệnh và lọc đúng bốn tiền tố, giải mã từng đường rc 0, đo liên kết và tỉa ở đúng tầng được khai, dùng tối đa tám worker. `_nem` bỏ qua `FileNotFoundError` trong callback của `os.walk`, còn lời gọi `os.listdir(g)` ở đỉnh ném lỗi nếu mất đỉnh. Câu G4/giới hạn về lỗi liệt kê cần ghi ngoại lệ mục biến mất này; `m12nc:muc_bien_mat` và hai đột biến đã khoá cách xử lý. `724–753` trả tên ngược trong `finally`, tối đa 20 lần thử khi gặp lỗi quyền và tối đa 19 khoảng nghỉ 0,25 giây, nối các lỗi còn lại, hỏi lại và lấy khác biệt đầu tiên. `756–783` chuẩn hóa admin trước lock, giữ lock khi chưa trả tên, kiểm unlock, ghi lỗi và ghi chú đầy đủ. `940–947,989–999` đặt chốt sau D8.lon, chỉ lúc áp dụng, trước sao lưu. G4 khớp phép so đã viết; F01, F02 và F04 chỉ ra ranh giới chưa đạt lời hứa ở mục tiêu và giới hạn.
5. **G5.** `don_rac_test.py:1354–1477,2305–2355` có 14+8, 11+2 và 25 kiểu như đặc tả, trong đó lỗi phục hồi kiểm `z_dat` nguyên. Danh sách A2 trùng 50 `muon_*`, 15 `chi_doc_*`, 2 `theo_*` và 3 `quet_*` đã đăng ký và có trong log. F03 ghi phần còn có thể lọt qua tiêu chí đỏ.

Đoạn **Bộ bọc ngoài kho** giống từng byte giữa r2 và r3. Câu cập nhật phạm vi gọi thẳng phù hợp `boc.py:32–55,164–210`: chỉ nhánh chuyển tới hàm gốc chuyển cả đối số `lay_kho`; thay `rmtree`, các lượt quét riêng, giữ sớm và xử lý `.dang-xoa-*` vẫn theo bộ bọc. Giới hạn #1997/#2101, alternate cố ý giữ thừa, nội dung cấu hình, object rời liên kết, lịch sử sâu, partial clone, cây làm việc và kho mượn ngoài gốc được đọc theo phạm vi đã khai. Chạy khô chưa qua thử đổi tên. Lock tồn tại qua ca chết ở worktree do kho chính quản lý. Giới hạn prune của worktree thuộc kho chủ khác vẫn có căn cứ vì nhánh clone không lock. Ghi đồng thời chỉ làm thay đổi kết quả khi làm lệch hai ảnh quan sát.

## BẢNG ĐO

Ubuntu 24.04.5 LTS, Git 2.43.0, Python 3.13.18. Đặt `TMPDIR="$PWD/tmp"` từ gốc sandbox; A1 dùng `env -i` trong chính script nên `mktemp` của A1 dùng thư mục tạm mặc định. Sandbox khoảng 48 MB.

| Phép đo | Kết quả |
|---|---|
| A1 · hai đối chứng | Chạy `bash a1.sh <cay-T> <B> <T> <patch>` bằng đường tuyệt đối, `A1 DAT cabd3abb42bec3d1c1665ac2cbe5f4a33dfeba02`. Thay T bằng B nhận `A1 DO` với cây thực `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Dòng kết quả là tín hiệu đỏ theo đặc tả, vì script trả rc 0 ở cả hai nhánh. A1 xác minh cả băm patch, mode và blob, cùng cây đầy đủ. |
| A2 · ca bắt buộc | Tự chạy cả 11 ID theo từng lệnh `--mot-ca` trên T. Ba ca bắt buộc `m12n_giu_kho_dang_cho_muon`, `m12nb_chinh_no_ten_gan_va_thuong`, `m12nc_loi_va_khoi_phuc` đều rc 0. Bảy ca m còn lại đều rc 0. `ci1_mau_dang_ky_duong_va_am` rc 0 với Python tuyệt đối và `PATH=/khong-co-git`. `do-san/ca.log` chỉ có tổng 34 ca. |
| A2 · đột biến nhắm đích | 70 dòng GIET trong `do-san/dot-bien.log`, 50/50 và 20/20. Đối chiếu tĩnh ba tập tên đặc tả, đăng ký và log bằng nhau; chuỗi gốc của cả 70 mục có đúng một vị trí trong tệp đích. Đích ca áp vào đúng các nhóm A2. Dùng kết quả điều phối cho lượt đột biến. |
| A2 · diff và lint | `git diff --check B T` rc 0. Ruff 0.17.8 đúng ghim `.github/workflows/ci.yml:196`, `--no-cache --select F` sạch. |
| A3 · trọn bộ | `not_run` theo ADR-0072. Đếm đăng ký tĩnh được 101 ca, 315 đột biến chính, 7 tự kiểm. `TONG: DAT` và dòng tự kiểm là dấu hiệu chấp nhận của bộ kiểm; điều kiện selftest `N/N` còn ở bước sau approve. |
| Săn hồi quy | Tự chạy lại `i09-doi-chung,i09-lf,i09-lf-common,i11-cha,i12-loi-sau,i13-git-gia,i13-bare-gia` bằng script giao, với `PYTHONPATH` trỏ tới `cay-T/ops`. Kết quả Git, nguồn, đối chứng và biên nhận khớp log. Cột phụ `scan` gọi hàm cũ đã bỏ và hiện `AttributeError`; các cột Git và biên nhận là phép dò đang dùng. |
| Thời gian và bố trí | Số 101 kho, 0,02 giây liệt kê và 0,65 giây mỗi ứng viên là số trước đóng băng. Chưa đo lại hiệu năng. H15–H18 được suy từ mã và chờ điều phối đo. |

## CHỐT WINDOWS

1. **M3 bước 1.** Đối tượng nội dung B..T chạm hai tệp mã của write set, nằm ngoài làn lưu trữ M8.
2. **M3 bước 2.** Đặc tả khai `windows: required`; diff thêm/sửa dòng mã chứa `os.name`, `os.sep` và `encoding=`. Chốt **required** ở bước 2.
3. **M3(a), (b), (c).** Cặp B/T trên cùng máy Windows, cùng lệnh và tập ID là `not_run`. Chưa có tập ca đỏ để so (b) hay ca đỏ thuộc write set để chủ kho quyết theo (c). H14 có đối chiếu theo mã.
4. **Miễn của chủ kho.** Đặc tả ghi miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge ở mức kế hoạch. Chưa có H được approve và lời miễn đúng neo H để ghi MIỄN cho ứng viên. ADR-0060 yêu cầu lời miễn ghi đúng bước hoặc cổng; vế Windows có thể dùng dòng `windows: <head> mien` theo cổng hiện hành. Kết quả Linux và miễn mức kế hoạch không tạo kết quả đo Windows.

## GHI NHẬN

- **Kích thước.** `git diff --numstat B T` cho `ops/don_rac.py +225/-14` và `ops/don_rac_test.py +437/-1`. Tổng 662 dòng thêm, 15 dòng xoá, hai tệp, khớp băm và write set của bản vá. Trần sensitive cũ là 6 tệp/+450. Chủ kho duyệt 2 tệp/+700, dư 38 dòng thêm. `nang_tran` đủ bốn trường và có căn cứ. Hai OID ADR-0053/0055 là commit đưa ADR tương ứng lên first-parent `origin/master` trong cây giao. Mẫu wp2100 r5 `3b7c467ae1b98f3e0abcff59435b0dfdee537f58` thêm đúng 308 dòng từ B; bốn hàm G1–G2 và hai ca m14d/m14e trùng nguyên văn trên T. Comment nâng trần là dữ kiện do chủ kho cung cấp và được đặc tả dẫn riêng. Sandbox không có readback comment.
- **Thẩm quyền.** ADR-0067 xét E4 theo hậu quả; ADR-0070 D8 yêu cầu gói chưa commit nằm ngoài vùng bị gỡ và đọc lại được. Các đường mất object và tự xoá nơi sao lưu làm lời khai `pham_vi_e` cần được làm rõ trước khi dùng làm căn cứ tự cấp quyền. Write set không đổi thẩm quyền E5. Bản mẫu T chưa phải H được approve hay lease chính thức. Việc duyệt băm, cấp lease, merge và miễn neo H theo đặc tả vẫn do chủ kho thực hiện; các đường uỷ quyền thường trực có điều kiện Mission, write set và E3–E5.
- **Kế thừa.** `wp2106-r3.md`, ba verdict JSON wp2106 và `so-tach.yaml` xác nhận tập 12 lớp đủ ngưỡng. Ba lớp F01, F03, F04 từng đến lần thứ năm tại wp2106. Hai slug `khoi-phuc-ten-tam-khi-do-kho-muon` và `ke-thua-thieu-lop-review` chỉ xuất hiện một lượt tại wp2106 nên không mang số kế thừa. Hai sổ `so-xet-lai-1.yaml` và `so-xet-lai-2.yaml` kê đúng các lớp tới ngưỡng tương ứng, và chuỗi `lop=… loai=dac_ta luot=…` trỏ đúng từng lượt. Việc xác minh thời điểm đăng/chỉnh và hiệu lực comment cần readback; dữ liệu offline chỉ xác nhận nội dung sổ.
- **Số đếm sau lượt 3.** F01 **5**, F02 **3**, F03 **5**, F04 **4**, F05 **3**; tám lớp kế thừa còn lại **2**. F05 xuất hiện lần đầu trong verdict wp2117 nhưng có hai lần kế thừa. Tỷ lệ đóng lớp 0/3 rồi 0/4. Cả Q4 mục 3 (F01, F03 chạm năm) và Q4 mục 4 (hai chuyển tiếp dưới 50%) đều dẫn tới dừng cứng/tách theo Q3. Không dùng sổ xét lại để đi tiếp ở lần năm. Các lớp ở lượt 3 đạt ngưỡng 3/4 cần ghi nhận đúng lượt theo Q4/Q6 trong hồ sơ xử lý. Revision 3 đã dùng hết ba revision thường; `nang_tran` duyệt kích thước và không nâng trần review.

- **Kết luận.** Ba finding P2 còn mở. Các bố trí H15–H18 chờ điều phối đo; phân hạng dựa trên hậu quả và đường thực thi được chỉ ra ở từng finding.
- **Bản ghi.** `kiem-verdict` xác thực lượt 3 đối chiếu lượt 2. Hai bản JSON trùng từng byte.
