verdict: changes_requested
reviewed_sha: 05bcd4322e160ac03dd759b1484e537be23ed440
spec_sha256: b011a4d4a14fa962650a24c784054209269c9301b3fbb30fea19ac67ec1db31e

# Review đặc tả wp2134 r1 · lượt 1

HEAD của cay-kho và commit cuối của tệp đặc tả khớp reviewed_sha. Tệp trên đĩa và blob ở commit ấy có cùng SHA-256 nêu trên. B là 0880408e1f24dc91027d0df2446ce6c5e166eb26, T mẫu là 50b70263c957e8a41b4267c632cc577e23afc525. Số dòng mã bên dưới chỉ cây T trừ khi ghi khác.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding wp2127 r3 | Nhãn | Bằng chứng |
|---|---|---|
| F02 · `pham-vi-chot-giu-thu-muc` | **CHƯA VÁ** · chuyển #2133 | `san4.log:2–8,21–27`: cả B và T làm hỏng remote gitfile/symlink/hậu tố và đường giữ có dấu cách cuối hoặc U+2028. T giữ được đường danh sách tên thường. `doc_giu:511–518` và `_phai_giu:761–772` vẫn có cùng giới hạn; đặc tả thu hẹp lời khai. |
| F04 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **CHƯA VÁ** · chuyển #2133 | `san4.log:9–13,28–32`: B và T đều thiếu biên nhận. Tên worktree FF/LF dừng rc 3; nhánh remote và tag U+2028 dừng rc 1 trước khi gỡ, nhánh chỉ ở kho chính dừng sau khi gỡ. Bộ đọc worktree B/T và cách tách dòng ref còn nguyên. |
| F05 · `nghiem-thu-khong-phu-tung-chot` | **VÁ HỜ** · phần thiếu H26/H26b/H27 chuyển #2133 | `m12n:gd_ten_byte` dùng tên thật và mồi U+FFFD, kiểm kho mượn, đích thật và clone đối chứng. `muon_gd_mat_byte` bị GIET. H26/H26b/H27 vẫn nằm ngoài tập kiểm chặn, việc chuyển phạm vi không tính là vá. |
| F06 · `kho-muon-doi-tuong-khong-duoc-giu` | **ĐÃ VÁ THẬT** | `783–797` giữ byte trước khi chuẩn hoá và dùng gitdir thật xuyên suốt phép thử. `san4.log:14–19,33–38`: B làm mất gói hoặc khiến kho mượn không mở được; T giữ worktree với và không có mồi, giữ cả ca đường sao lưu dưới gitdir ASCII, rồi dọn đối chứng. Ca byte tự chạy đạt. |

## FINDING

### F01 · P2 · `pham-vi-chot-giu-thu-muc` · Gỡ clone đang làm remote cục bộ cho kho khác

Tại `690–704,735–758`, đổi tên nguồn không đổi bốn câu trả lời của kho khác nếu nó có object store riêng và chỉ phụ thuộc vào nguồn qua cấu hình remote. Bảng mount và các đường CLI cũng giữ nguyên. `--remote` của lệnh dọn và `remote.origin.url` của kho được quét là hai đầu vào khác nhau. Một bản sao tạo bằng `git clone --no-local <nguon> <ban-sao>` nằm trong gốc quét có đầy đủ object nhưng mất khả năng fetch từ origin khi nguồn bị gỡ. Biến thể clone cục bộ dùng hardlink cũng giữ được object sau unlink nhưng mất origin. Với nguồn là một linked worktree, URL trỏ vào checkout cũng hỏng dù common dir đứng chỗ khác. Cơ chế này còn áp dụng với URL `file://` của kho khác, URL fetch/push cục bộ riêng và URL cục bộ được Git ghi khi thêm submodule. Với phụ thuộc tệp do Git đọc từ config, `core.hooksPath` trỏ vào checkout nguồn có thể làm hook của kho kia biến mất mà bốn probe không đổi. Đường dẫn ASCII, lệnh Git thông thường, không symlink, không sửa tay gitdir và remote của chính lệnh dọn nằm ngoài mọi ứng viên. B thiếu cùng chốt nhưng đây là bố trí thông thường theo §ranh_gioi_nghiem_thu.

**CHỜ ĐIỀU PHỐI ĐO · H29.** Clone nguồn và clone đối chứng từ bare remote đứng riêng, neo đủ refs và làm cũ. Trong gốc quét dùng `git clone --no-local <nguon> <ban-sao>`, ghi đường bản sao vào `--giu`. Đọc `git -C <ban-sao> ls-remote origin` và `git -C <ban-sao> cat-file -t HEAD` trước và sau lượt. Đối chứng dùng bản sao có origin độc lập. Lặp với clone cục bộ mặc định, `file://`, worktree làm origin và submodule được thêm từ đường cục bộ. Với hook, trỏ `core.hooksPath` của bản sao vào thư mục hook trong nguồn bằng `git config`, so `git hook run` trước và sau. Dự đoán chắc cao cho clone: nguồn và đối chứng ra `da_lam`, object ở bản sao còn đọc được nhưng origin hỏng; hook/submodule cần xác nhận trong cùng bộ đo.

**Vá theo lớp.** Xác định các đường cục bộ hiệu dụng mà Git dùng từ mỗi kho được quét, gồm URL đã áp dụng rewrite, gitfile và hậu tố Git có thể mở. Kiểm tra các đường cục bộ ấy trong phép đổi tên, không liên hệ remote mạng. Kho có phụ thuộc được xác nhận phải giữ nguồn, và kho có đường độc lập vẫn cho phép dọn. Khoá bằng ca trước/sau dùng chính thao tác Git phụ thuộc vào đường.

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Nội dung chưa commit trong autostash biến mất khi gỡ clone

`neo_may_chu:546–566` xét HEAD và refs, không xét autostash do thao tác Git đang dở giữ bằng trạng thái riêng. `_che_giau:943–949` chỉ kiểm các cột status, cây làm việc và cờ index; `xu_ly_git:987–1009` bỏ qua sao lưu khi porcelain rỗng. Nếu có bản vá, `606–635` dựng lại HEAD và cây làm việc hiện tại, còn `tep_trong:521–526` bỏ dữ liệu cấp gốc trong .git. Một rebase đang dừng ở bước edit sau khi autostash có thể có HEAD và mọi ref đã neo, status porcelain rỗng, còn bản sửa duy nhất nằm trong commit autostash mà Git sẽ khôi phục khi tiếp tục. Xoá clone gỡ cả commit này và trạng thái tham chiếu tới nó, ghi `da_lam` không có gói. Một merge sạch có `--autostash --no-commit` có thể sinh diff/đọc lại thành công trong khi bỏ sót chính nội dung autostash. Cùng cơ chế với rebase do pull gọi. B có cùng đường quyết định. Giới hạn về metadata Git mô tả phạm vi gói đúng, nhưng ở đây metadata trỏ đến nội dung người dùng chưa commit do một lệnh Git thường dùng tạm cất, thuộc D8 của ADR-0070 và vế (b).

**CHỜ ĐIỀU PHỐI ĐO · H30.** Tạo clone ASCII độc lập; chuẩn bị hai nhánh phân kỳ có mọi đầu nhánh được neo trên remote. Sửa tệp theo dõi bằng nội dung duy nhất. Chạy `git rebase -i --autostash <nhánh-đích-đã-neo>` và thêm `break` đầu todo, trước commit sẽ phát lại. Kiểm HEAD lúc dừng đúng nhánh đích đã neo, rồi làm cũ cây. Đọc `git status --porcelain`, đường `git rev-parse --git-path rebase-merge/autostash` và đọc blob autostash trước lượt. Đối chứng kết thúc rebase và để bản sửa khôi phục ra cây trước khi làm cũ. Biến thể merge dùng hai nhánh sửa tệp khác nhau và `git merge --autostash --no-commit --no-ff <nhánh>`; xác minh `MERGE_AUTOSTASH`, đọc gói thực tế. Khi các tiền điều kiện trên đạt, dự đoán chắc cao cho clone: ca rebase ra `da_lam` với `ban_va=null`, ca merge có thể ra `da_lam` với gói thiếu bản sửa duy nhất. Đo linked worktree riêng: object có thể còn trong common dir nhưng tên tham chiếu autostash riêng và đường phục hồi vẫn mất.

**Vá theo lớp.** Trước khi gỡ, nhận diện trạng thái thao tác Git đang giữ thay đổi chưa commit ngoài cây và index, dùng đường quản trị do Git trả. Giữ ứng viên và ghi lý do, hoặc sao lưu đủ nội dung và đường phục hồi rồi đọc lại. Ca nghiệm thu cần đọc chính nội dung duy nhất ở đích còn lại hoặc trong gói, có đối chứng thao tác đã hoàn tất.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Một lỗi đọc có thể làm ngừng toàn bộ việc dọn thư mục

G3 bắt lỗi ở từng ứng viên, nhưng `676–686,853–861` phát lại lỗi cùng mục từ phép quét chung và nhớ lỗi cho các ứng viên còn lại. Lỗi listdir/walk của một gitdir đã nhận diện ở `698–709,747–758` cũng làm hỏng toàn bộ phép so của mỗi ứng viên. Cả hai đường biến đối chứng độc lập thành `khong_do_duoc/D8.muon` và có thể trả rc 0. `m12m:lstat` chủ động đòi z_dat không được dọn; `m12nc:mot_lan_loi,liet_ke_loi,liet_ke_con` đòi tương tự. `san.log:119–121` xác nhận cả nguồn và đối chứng đều được giữ ở hai bố trí thật dùng người dùng không đặc quyền. B không có phép quét hoặc so toàn cục, nên clone sạch độc lập không vướng lỗi metadata ở kho khác. Giữ an toàn khi không chứng minh được độc lập là hợp lý, nhưng phạm vi ảnh hưởng này cần hiện rõ trong mục tiêu “không dừng cả lượt” và biên nhận.

**CHỜ ĐIỀU PHỐI ĐO · H31.** Chạy lại hai bố trí i10 với B, cùng quyền và CLI. Bổ sung hai gốc clone với một thư mục lồng bị từ chối liệt kê ở gốc thứ nhất, clone sạch đã neo ở gốc thứ hai. Dự đoán chắc cao từ mã và log T: B dọn clone đối chứng; T trả rc 0 nhưng không dọn nó, và gốc gây lỗi có thể nằm ở mục ghi chú của ứng viên khác.

**Vá theo lớp.** Ghi rõ gốc/gitdir thất bại và phạm vi không đo được. Giữ các ứng viên mà lỗi làm mất căn cứ an toàn, nhưng vẫn xử lý khi có bằng chứng các ứng viên khác độc lập. Công bố rõ khi toàn bộ pha dọn thư mục không thể tiến hành; khóa hợp đồng này bằng bố trí lỗi cục bộ và đối chứng qua gốc.

### F04 · P2 · `mo-ta-pham-vi-bo-kiem-trong-issue` · Nguồn nghiệm thu và mô tả chốt ghi hai hợp đồng khác nhau

Đặc tả dòng 70 nói #2134 duyệt đủ (a), (b), (c), nhưng bản Issue ngoại tuyến dùng “chỉ chặn” rồi liệt kê (a) và (b). Theo brief, lượt này áp dụng cả (c); cần ghi lại vế (c) trong nguồn thẩm quyền để hai reviewer không áp mức chặn khác nhau trên cùng SHA. Trong đặc tả, objective dòng 15 giới hạn `--remote` trong tập đường phải giữ theo `Path(a.remote).exists()` và đường tuyệt đối. G4 dòng 59 và mã `764,1133–1134` chỉ dùng `exists` khi chuẩn hoá đối số; mọi remote vốn đã tuyệt đối đều được đưa vào tập đường, kể cả tên mà `Path.exists()` là false nhưng Git vẫn chọn biến thể hậu tố. H26 hậu tố xác nhận đường tên đầu vào khác đích Git mở. Khoá cả hai lời khai bằng cùng điều kiện và diễn đạt rõ phép giữ tên đường so với cách Git phân giải tên.

### F05 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 chưa kiểm khả năng dùng remote cục bộ và phục hồi nội dung autostash

`m12n:truc_tiep` và các ca alternate xác minh dữ liệu Git qua `_log_ok`, còn ca remote trực tiếp qua symlink đưa `--remote` của lệnh dọn vào chốt. Cả hai có thể xanh nếu `origin` riêng của clone đầy đủ hỏng. `m14f` kiểm cờ index, cây nơi khác, byte tên và dựng lại gói từ cây hiện tại, không có bước xác nhận nội dung tạm cất của một thao tác Git đang dở. `m12m` và `m12nc` khóa việc ghi biên nhận và giữ đối chứng khi không đo được, chưa phân biệt một pha dọn bị vô hiệu hoàn toàn với giới hạn ảnh hưởng tới từng gốc. 110 đột biến đang đăng ký có đích hợp lệ và tín hiệu đỏ trong log; chúng vẫn để lọt các hành vi trên. Bổ sung phép đo trước/sau tương ứng H29–H31 và đột biến làm mất từng quan sát cần thiết. A1 có ca âm thật; A3 tự đỏ theo kết quả bộ thử nhưng kế thừa khoảng trống của bộ thử.

### F06 · P3 · `khoi-phuc-ten-tam-khi-do-kho-muon` · Khoá do lượt chết để lại có thể tồn tại dù cả hai tên đã đúng

Khoảng từ `worktree lock` đến lần rename đầu (`801–804`) và khoảng từ khi trả tên xong đến `unlock` (`748–758,809–813`) đều có thể để lại riêng file khoá. Lượt sau `_ten_tam:716–722,862–870` chỉ nhận diện hậu tố tên, nên đến `worktree lock` mới đụng khoá cũ. Nó ghi `khong_do_duoc`, tiếp tục các mục khác và có thể rc 0, dù worktree đủ D8 tiếp tục bị giữ trong mọi lượt sau. B không tự tạo khoá này. `m12nc:chet_wt` che cửa sổ đã có tên tạm; `mo_khoa_loi` và `mo_khoa_nem` che lượt đầu báo còn khoá, còn `khoa_san` bảo toàn khoá tay.

**CHỜ ĐIỀU PHỐI ĐO · H32.** Tạo worktree ASCII bằng `git worktree add --detach`, đã neo và đủ tuổi. Dừng tiến trình ngay sau ghi khoá, hoặc ngay sau lần trả tên cuối, rồi chạy lượt thứ hai. Giữ một worktree khoá tay bằng `git worktree lock --reason giu-tay` và clone độc lập làm đối chứng. Dự đoán chắc cao hai tên nguyên vẹn, khoá `.don-rac-thu` vẫn còn và ứng viên không được dọn, bắt đầu từ lượt sau chỉ thấy lỗi khoá chung. Báo đúng khoá do công cụ để lại và đường khôi phục theo từng trạng thái; việc gỡ khoá tay vẫn thuộc người đã đặt khoá.

## BẢNG LỚP

Mỗi lớp mở có một biểu hiện ghi thành một finding. Số đếm là mốc vào wp2134 cộng tối đa một lần xuất hiện mỗi lớp ở lượt này.

| Lớp | Trạng thái, nguồn và số lần | Cách vá chung và phép kiểm đóng |
|---|---|---|
| `pham-vi-chot-giu-thu-muc` | F01 · P2; wp2127 r3 F02, mốc 2 → **3** | Theo các đường hiệu dụng của kho còn lại. H29 kiểm fetch cục bộ và đối chứng. N1/N2 đi #2133. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 · P2; wp2127 r2 F03, mốc 2 → **3** | Giữ trạng thái chứa nội dung duy nhất ngoài index/cây hoặc chứng minh phục hồi. H30 kiểm rebase/merge và đối chứng. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · P2; wp2127 r3 F04, mốc 2 → **3** | Ghi rõ lỗi gốc, sức ảnh hưởng và kết quả kho độc lập. H31 kiểm T/B; N3/N4 đi #2133. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | F04 · P2; kế thừa wp2117 qua wp2127, mốc 2 → **3** | Đồng bộ điều kiện chặn và tên đường thực sự được kiểm. Đối chiếu Issue, objective, G4 và mã. |
| `nghiem-thu-khong-phu-tung-chot` | F05 · P3; wp2127 r3 F05, mốc 2 → **3** | Thêm ca/đột biến phân biệt H29–H31; H28 đã khoá riêng. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | F06 · P3; wp2117 r3 F02, qua wp2127, mốc 2 → **3** | Báo và khôi phục đúng khoá công cụ khi tên đã trở lại. H32 kiểm hai cửa sổ và khoá tay. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Đóng biểu hiện wp2127 r3 F06, giữ mốc **2** | H28, `gd_ten_byte`, mutant mất byte và hai đối chứng. |
| `xoa-tac-dong-dich-lien-ket` | Giữ mốc **2**, wp2127 r2 F01 đã đóng r3 | So bảng mountinfo, hai chiều bind, đối chứng gỡ. |
| `mo-ta-ngoai-le-bo-boc` | Giữ mốc **2**, kế thừa | Đối chiếu đoạn rút gọn với nhánh gọi thực tế của bộ bọc. |
| `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone` | Giữ mốc **2** mỗi lớp, kế thừa | Không có biểu hiện mở ở lượt này; giữ lịch sử lớp cho lượt sau. |

## ĐỐI CHIẾU G1–G6 VÀ GIỚI HẠN

1. **G1.** `889–904`: CreateFileW dùng DELETE 0x10000, OPEN_REPARSE_POINT 0x200000, share 7, OPEN_EXISTING 3. Handle hợp lệ được đóng trong finally. Lớp 21 nhận DWORD 0x13 dài 4 byte. Không có lời gọi đổi thuộc tính. Hành vi hardlink, symlink và từ chối thư mục/junction dựa vào Windows. `923–940` thử lại rmtree với đúng điều kiện kiểu tên, tiền tố, số lượt và tên đã thử.
2. **G2.** `654–657,907–920,927–940` dùng một lstat cho phép nhận symlink/junction, tỉa thư mục con khi lstat lỗi. Chỉ đếm một lần sau khi lỗi đủ điều kiện thử. Sai nền/tên/tiền tố, lặp tên hoặc hết giới hạn đều ném lỗi gốc; lỗi phụ từ xoá giữ trong chuỗi ngoại lệ bằng `raise ex from phu`.
3. **G3.** `716–722,824–872` khớp thứ tự intake, D8.symlink/D8.doc và giới hạn chuỗi 300, phép kiểm đích sao lưu trong checkout dừng mã 2, khử trùng cặp, đọc gitfile thường bằng byte, xét chính tên/các tổ tiên và tên kề. `loi/D8.muon` dừng sau mục hiện tại, trước nhóm nhánh cục bộ và dọn gói cũ; `1170–1175` ghi biên nhận rồi trả 4 nếu có lỗi. Ảnh hưởng dây chuyền của phép quét sau intake ở F03.
4. **G4.** `783–788` bỏ đúng LF và CR trên Windows, báo rc/lỗi và giải mã byte trước realpath. `1133–1134` cập nhật tên `--remote` bằng Path, giữ symlink/.., xem F04 về đầu vào tuyệt đối không tồn tại. `664–709,853–861` quét realpath khử trùng, ba dấu hiệu độc lập, bỏ FileNotFoundError, tỉa liên kết/junction, nhớ kết quả hoặc lỗi; bốn lệnh Git và bốn tiền tố đúng, đọc đường của hai probe rc 0 bằng byte/normpath, listdir trước walk, chỉ tỉa objects ngay dưới g và liên kết, tám worker. `761–780` dùng đúng các đối số, mục tuyệt đối sau `doc_giu`, Path, tổ tiên hiện có và tối đa 41 mục trong chuỗi, đọc mountinfo byte có sắp xếp hoặc trả rỗng ngoài Linux. `735–758,791–821,994–999,1045–1049` đúng thứ tự chốt: trừ .git gốc và gitdir đúng, kiểm tên/kho lồng, khoá, đổi tên, so mount/đường/kho, thử trả từng tên theo thứ tự ngược tối đa 20 lần với lỗi quyền, mở khoá nếu trả được, lưu toàn bộ ghi chú lỗi. Phạm vi của bốn probe và hai cửa sổ khoá ở F01/F06.
5. **G5.** `534–543,943–949,983–994` đúng giao thức ls-files -z, lọc lexists, bao ignored bằng --others không exclude, kiểm hai cột status, rồi top-level đã giải mã byte, rồi tag S/chữ thường có đường còn tồn tại. Cùng chốt trước nhánh khô và nhánh áp dụng. `606–635,1170–1174` ghi danh sách surrogateescape, ghi tệp biên nhận backslashreplace; stdout dùng _utf8 với replace. H30 là trạng thái Git không được ba phép kiểm nhận diện.
6. **G6.** `1351–1391`: 19 đa nền + 15 POSIX + 3 Linux. `1395–1424`: 14 + 3. `1426–1484`: 27 + 1 Linux. `1759–1778`: 7 đa nền + 2 POSIX, gồm đối chứng U+FFFD và đọc lại gói. Ba nhóm chi_doc/theo/quet còn đủ 20 ID. So B thêm 107, đổi tuple của `lon_bo_ignored`, `goi_bo_ignored`, `theo_symlink`. So wp2127 r3, thay đổi hành vi của mã tập trung ở _duong_git và hai call site, lỗi --show-toplevel có thông tin cụ thể hơn; thay đổi test thêm gd_ten_byte/muon_gd_mat_byte và chỉnh neo index_bo_toplevel.

Giới hạn về phạm vi bản sao lưu khớp `tep_trong/so_cay`, ở cả phần dựng từ diff/tar lẫn gói thư mục thường. Tệp đặc biệt, thư mục rỗng, metadata, gitlink chưa khởi tạo, filter, thay đổi mốc giờ/kích thước và dữ liệu quản trị nói chung có giới hạn như đã khai. Trạng thái Git giữ thay đổi chưa commit ở F02 tách riêng theo D8. Mount chỉ đo trong namespace của tiến trình; chạy khô, dọn gói cũ và những đường nằm ngoài tập _phai_giu như khai. Đo Windows chưa thực hiện.

Đoạn về bộ bọc đã rút gọn từ wp2127 r3. `boc.py:32–55,164–210` xác nhận nó thay rmtree, có các nhánh riêng và chỉ đến chốt khi gọi xử lý gốc; `san.log:2–4` phân biệt ba đường, gồm phần sót đi qua cơ chế khác. Phần này thuộc #1997.

## NGOÀI RANH GIỚI

| Bố trí | Hậu quả và bằng chứng có sẵn ở B |
|---|---|
| N1 / H26 · remote CLI bên ngoài đi vào ứng viên qua .git symlink/gitfile hoặc tên kèm hậu tố .git | `san4.log:2–5,21–24`: remote cục bộ mất sau khi nguồn bị gỡ trong B và T. Remote độc lập còn mở được. Đường hiệu dụng đi vào ứng viên hoặc dựa vào liên kết ngoài bố trí quy định. |
| N2 / H26b · đường trong danh sách có dấu cách cuối hoặc U+2028 | `san4.log:6–8,25–27`: B phá đường, T bảo toàn đối chứng với tên thường nhưng vẫn phá hai tên ngoại lệ. B đã tách/cắt dòng và không kiểm đường hiệu dụng. |
| N3 / H27 · worktree có FF hoặc LF trong tên | `san4.log:12–13,31–32`: B và T dừng rc 3, không có biên nhận, các ứng viên còn nguyên. Cùng bộ đọc porcelain dạng văn bản dùng trước khi xử lý ứng viên. |
| N4 / H27 · nhánh/tag có U+2028 | `san4.log:9–11,28–30`: rc 1, không biên nhận ở cả hai cây. Khi chỉ ở kho chính, đã gỡ thư mục trước lỗi; khi ở remote/tag, lỗi trước khi gỡ. B cũng dùng splitlines cho dữ liệu Git tách bằng LF. |
| Bộ bọc dọn phần sót .dang-xoa-* | `san.log:3` ghi kho mượn 0 → 128 sau khi phần sót bị gỡ. Nhánh riêng của boc.py không qua mã ứng viên của B hay T; nợ bộ bọc #1997 đã được ghi. |

## BẢNG SĂN

| Hướng | Bằng chứng |
|---|---|
| Alternate trực tiếp, tương đối, bắc cầu, loại pack và object độc lập | `san.log` nhóm alias, shared, quoted, rac-count, part-pack, explicit-object-root; tự chạy m12n/m12nb. |
| Kho bare, gitfile, common dir, kho lồng, submodule và gitdir đã chuyển tên | `san.log` h07-*, j15, submodule, separate-objects, worktree-admin, worktree-borrower; `san4.log:14–19,33–38` và H28. |
| Ref, HEAD, index/reuc, hook qua liên kết, đối chứng liên kết thuộc chính đích | `san.log` h09-*, h10-reuc, i09-*, j17/j17-that. `698–703,756–758` chỉ loại đúng phần thuộc đích trong probe. |
| Hai chiều mount, định danh trước/sau umount | `san.log:47–48,77–79`. `san_wp2134.py:434` chạy cat-file trước umount nên rc 128 sau umount không phải mất do dọn. |
| Đường cần giữ, dòng danh sách, receipt/backup, tên remote mà Git mở | `san.log` k20-*, k22-nul, k24-*; `san4.log:2–8,21–27,33–35`. H29 mở rộng sang remote và đường config của chính kho khác — **CHỜ ĐIỀU PHỐI ĐO** theo F01. |
| Index/cây, tên byte, kho có core.worktree nơi khác, gói phục hồi và trạng thái đang dở | `san.log:65–74,85–92` và tự chạy m14f. H30 về autostash — **CHỜ ĐIỀU PHỐI ĐO** theo F02. |
| Quyền và cô lập lỗi một mục so với gốc quét | `san.log:119–121`; `m12m` lstat/is_dir và m12nc lỗi cache/listdir. H31 đối chứng B — **CHỜ ĐIỀU PHỐI ĐO** theo F03. |
| Đổi tên, trả tên, khoá và luồng thoát an toàn | `san.log:32–33,109–118` và tự chạy m12nc. H32 khoá sót với tên nguyên — **CHỜ ĐIỀU PHỐI ĐO** theo F06. |
| Git record hợp lệ có phân cách ngoài dự kiến | `san4.log:9–13,28–32`, so từng vị trí dừng và biên nhận. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| A1 · dương và âm | Chạy lại a1.sh với đường tuyệt đối và hai commit B/T. `A1 DAT 3b7f6d77e6e0ffd7fc8729fa3421e83374c88db1`. Khi truyền B vào vị trí T, `A1 DO` với cây B `028e8ad33afc3cb51083195d6018aeb831ffbd6f` và cây mong đợi `3b7f6d77e6e0ffd7fc8729fa3421e83374c88db1`. Đọc DAT/DO theo hợp đồng, không chỉ rc. Băm bản vá và cả hai cặp blob/mode khớp. |
| Nơi chứa tạm A1 | Lệnh gốc có env -i, bỏ TMPDIR. Đã chạy T thành công trực tiếp. Lần đầu đối chứng gặp ENOSPC ở /tmp. Chạy lại cả hai với mktemp được chuyển bằng PATH vào tmp của sandbox, giữ nguyên a1.sh và đầu vào. |
| A2 · tự chạy bốn ca | `python3 -B ops/don_rac_test.py --mot-ca` trên cay-T cho `m12n_giu_kho_dang_cho_muon`, `m12nb_chinh_no_ten_gan_va_thuong`, `m12nc_loi_va_khoi_phuc`, `m14f_giu_noi_dung_chi_index_co` đều rc 0; m12n chạy lại 59 giây. |
| A2 · log và kiểm tĩnh | `do-san/ca.log`: 35 dat, ci1=0. `dot-bien.log`: 110/110 GIET, không trùng, đúng tập ID đặc tả. Đối chiếu AST: mỗi ID có ca đích đăng ký, chuỗi neo xuất hiện một lần ở đúng tệp. Nhật ký 110 ID không phải một lượt chạy lại đột biến độc lập. |
| A2 · lint và diff | Tự chạy Ruff 0.16.9 và diff --check đều rc 0; log điều phối Ruff 0.17.8 cũng đạt và diff --check rc 0. |
| A3 · trọn bộ | `not_run` ở lượt này theo ADR-0072. Đếm tĩnh 102 ca, 353 đột biến chính, 7 tự kiểm. TONG: DAT và tl.py --selftest thuộc SHA sau approve. |
| Môi trường / thời gian | Git 2.43.0, Python 3.13.18, Linux. Log điều phối 101 kho, 0,01 s liệt kê, 0,79 s mỗi ứng viên với 20 đường giữ. 0,76 s ở đặc tả là phép đo trước đóng băng, nên đây là hai lượt đo. Sandbox khoảng 50 MiB khi chạy kiểm tập trung. |

## CHỐT WINDOWS

1. M3 bước 1: diff B..T là hai tệp mã, ngoài làn lưu trữ M8.
2. M3 bước 2: **required**. Đặc tả khai required, diff mã có os.name, sys.platform, encoding và os.sep. Dừng phân loại ở bước 2.
3. M3(a): cặp nền/ứng viên cùng máy, cùng lệnh và kết quả từng ID là `not_run`. Chưa có bằng chứng xanh để sang (b) đối chiếu ca đỏ hay (c) giao quyết định ca đỏ trong write set.
4. Chủ kho miễn đo Windows và CI Windows cùng full_mutant_audit và CI hậu merge theo đặc tả và dữ kiện giao. Ghi `owner_waived` khi lập M8, với neo đúng H sau approve, gồm `windows: <H> mien` và `full_mutant_audit: <H> mien` ở nơi cổng đọc. Trạng thái phép đo vẫn `not_run`.

## GHI NHẬN

- Kích thước B..T đúng `+284/-23` và `+456/-4`, hai tệp, tổng `+740/-27`. Cặp B và mẫu wp2100 r5 cho 69 + 239 dòng thêm. Khối nang_tran có bốn trường, đúng trần cũ 6 tệp/+450 và trần chủ kho cho 2 tệp/+750 theo #2134, dư 10 dòng thêm. Hai OID khai cho ADR-0053/0055 đều tồn tại. Chép khối kích thước vào lease khi cấp. Đây là trần kích thước; các trục lượt/revision và dừng cứng áp ADR-0069 Q2/Q4.
- Hai tệp nằm đúng write set. Chưa có thay đổi E5. Với E4, đánh giá theo hậu quả theo ADR-0067; D9 của ADR-0070 nói về xoá nhánh theo D5, còn D8 yêu cầu bảo toàn phần chưa commit trước khi gỡ thư mục. Lời khai không chạm E4 cần xét lại với F01/F02 trước khi duyệt băm hoặc cấp lease. Chủ kho duyệt phạm vi, trần, băm/lease và neo miễn cổng theo dữ kiện giao; bản ngoại tuyến không đủ để xác minh metadata từng comment.
- Đếm lịch sử từ 13 mốc kế thừa ghi ở wp2127 r1 và ba verdict lớp r1–r3. Trước tách: F02 và F05 ở lần 5, F01/F03 của các lượt trước ở lần 4, lớp F04 ở lần 4, lớp F06 ở lần 3, bảy lớp khác ở lần 2. Hội tụ hai chuyển tiếp lần lượt 1/5 và 2/4. Sổ tách khớp ADR-0069 Q3 mục 2/Q4. wp2134 khởi tạo đúng 13 lớp ở mốc 2; sáu lớp có finding lượt này lên 3 và cần mục sổ xét lại neo lượt trước khi tiếp tục theo Q4/Q6. Tách packet không tính là đã vá.
- Bốn P2 và hai P3 mở. H29–H32 là kết luận từ đọc mã hoặc log có bố trí và điểm kiểm chờ điều phối. Đặc tả chưa đạt approve.
