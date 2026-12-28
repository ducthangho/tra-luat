verdict: changes_requested
reviewed_sha: bb80682cbf75085acdb019bddddbf890c6bc7989
spec_sha256: 0526bc1d1a784f149fb83cd92b1f41a4019b26ceead09bb445134af3e291e4c0

# Review đặc tả wp2127 r1 · lượt 1

HEAD và commit cuối chạm đặc tả ở `cay-kho` trùng SHA trên. SHA-256 của blob tại commit đó và của tệp giao đều khớp. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T mẫu là `c9cedd9aa26248697b795caffd7ce4774f8a2884`. Dẫn dòng mã theo T. Bản vá r3 của wp2117 áp sạch lên hai blob B trong thư mục tạm, cho hai blob `a914d2db…`, `354f3fbc…`. So với r3, các hàm mã đổi là `_kho_can`, `_chot_muon`, hai chỗ gọi `xu_ly_git/xu_ly_thuong` và hàm mới `_phai_giu`. Phần test đổi đúng ba ca kho thật và đăng ký đột biến.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding wp2117 lượt 3 | Nhãn | Bằng chứng trên T |
|---|---|---|
| F01 · `kho-muon-doi-tuong-khong-duoc-giu` | ĐÃ VÁ THẬT | `don_rac.py:768–773` kiểm phạm vi riêng trước khi loại các điểm dò nằm trong đích. `j15` giữ clone cha và clone con, còn commit `chi-o-con`, dọn `z_dat`. `chua_kho_con` xác nhận thêm mục `D8.giu` của con. `chinh_no` và `thuong_kho` kiểm kho lồng, mục `.git` và đối chứng clone chỉ có `.git` của mình. |
| F02 · `khoi-phuc-ten-tam-khi-do-kho-muon` | ĐÃ VÁ THẬT | `767–773` quét chính gitdir ngoài gốc và giữ khi chứa tên tạm. `j16` có tên tạm còn và Git 128→128, vốn cũng giữ ở r3 theo bố trí giao. Bằng chứng phân biệt trên T là `m12nc:ten_tam_ngoai_goc` giữ đúng tên ở gitdir đó rồi trả tên để đọc commit, cùng `muon_pham_vi_bo_gd` và `muon_pham_vi_bo_tam` bị giết. |
| F03 · `nghiem-thu-khong-phu-tung-chot` | VÁ HỜ | `liet_ke_con` tiêm lỗi dưới gitdir khi đo, và `muon_bo_onerror_khoe` bị giết. Các ca phạm vi mới bắt lỗi theo bố trí H15–H18 cũ. A2 vẫn xanh khi mất mắt xích qua đường đích của liên kết hay mất bản staged duy nhất, xem F02, F03 và F05 của lượt này. |
| F04 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | ĐÃ VÁ THẬT | `753–755` lọc vị trí liên kết bên trong hai tên của đích đổi. `j17` gỡ nguồn và đối chứng, `j17-that` giữ nguồn khi index của kho khác thật sự phụ thuộc. `lien_trong` thêm đường common dir qua liên kết và hai đột biến lọc đều bị giết. |
| F05 · `ban-sao-luu-khong-phuc-hoi-du` | VÁ HỜ | `758–773` giữ đích trực tiếp trong admin. `j18` giữ worktree bẩn, `ban_va=None` vì chưa tạo gói. `j19-giu` còn mục giữ, `j20-bien-nhan` còn biên nhận. Biến thể đường đi qua mắt xích trong cây vẫn có thể làm mất biên nhận hoặc làm đường trong biên nhận không mở được. Xem F02 và F03. |

## FINDING

### F01 · P2 · `xoa-tac-dong-dich-lien-ket` · Phép đổi tên không mô phỏng việc gỡ qua điểm gắn kết Linux

Một bind mount bên dưới ứng viên là thư mục đối với `lstat` và được `kho_git` đi xuống (`653–656,675–685`). Dựng hai clone đủ điều kiện, giữ kho mượn bằng `--giu` và tạo trong kho mượn commit chỉ có trên máy. Gắn thư mục `muon/.git/objects` vào thư mục `nguon/.git/du-lieu` qua bind mount ghi được. Tên `du-lieu` không chứa dấu hiệu kho khác, còn clone nguồn có thể hoàn toàn sạch. Kho mượn nằm trong gốc quét, Git vẫn đọc bộ đối tượng bằng đường bình thường khi đổi tên tổ tiên `nguon` (`734–755`). Không có tín hiệu khác trong bốn câu hỏi hay danh sách liên kết. Sau trả tên, `go_clone` dùng `shutil.rmtree` (`896–913,961–969`), có thể xoá các tệp đối tượng qua cây gắn kết rồi mới báo lỗi khi gỡ chính điểm mount. Commit chỉ có trong kho mượn có thể mất dù kho mượn mang mục giữ và clone nguồn không cần sao lưu. Việc tỉa symlink/junction và kiểm hardlink ở G1 không kiểm ranh giới mount Linux. **CHỜ ĐIỀU PHỐI ĐO**, H19.

**Vá theo lớp.** So phạm vi gỡ với ranh giới của hệ tệp trước khi đổi tên/gỡ. Giữ hoặc báo không đo được nếu một cây sắp gỡ chứa điểm mount mà thao tác gỡ có thể đi xuống, gồm bind mount có cùng device ID. Áp dụng kiểm soát ở cả đường clone, thư mục thường và cây/admin mà Git sẽ gỡ cho worktree. Dùng đối chứng với symlink, cây thư mục riêng và bind mount. Kiểm byte hoặc object ở đường bên ngoài sau lượt, kể cả khi thao tác gỡ báo lỗi.

### F02 · P2 · `pham-vi-chot-giu-thu-muc` · Kiểm đường phải giữ bỏ sót mắt xích do hệ tệp đi qua

`_phai_giu:758–761` lấy đích cuối sau `realpath` và từng tiền tố của đường đã bị `abspath` rút gọn. Đây là hai biểu diễn của đường, chưa đủ để nhận ra mọi mục thực sự cần cho việc mở đường. Hai biến thể trên POSIX:

- Đặt `ngoai/loi-vao → nguon/.git/cau` và `nguon/.git/cau → ngoai/dich`. Với `--bien-nhan ngoai/loi-vao/bn.json` mọi đường `_phai_giu` tính ra đều ở ngoài `nguon`, trong khi xoá `nguon` cắt mắt xích `cau`. `main:1131–1136` sau đó ghi bằng tên gốc, lỗi và mất biên nhận. Với `--sao-luu ngoai/loi-vao`, ghi và đọc lại gói có thể đạt trước khi gỡ, nhưng `ban_va` dùng đường qua mắt xích đã mất. Dữ liệu vật lý lúc đó còn ở `ngoai/dich`. Với một mục giữ tuyệt đối, chính tên người dùng giữ trở thành đường gãy. Đặt liên kết ngoài gốc quét và cây được gỡ ngoài gitdir kho chính để tín hiệu Git không tình cờ giữ hộ.
- Dùng `--bien-nhan /…/work/nguon/../bn.json` trên POSIX. `abspath` bỏ `nguon`, trong khi mở tên gốc sau khi gỡ vẫn cần mục ấy để đi qua `..`. Lỗi cùng loại với đích sao lưu và đường giữ. Chiều giữ oan cũng có: nếu `/base/alias → /outside/con`, thì `/base/alias/../p/bn.json` đi qua `/outside/p`, còn `abspath` đưa nó vào ứng viên `/base/p`. Trên volume POSIX không phân biệt hoa thường, so chuỗi `normcase` cũng có thể bỏ sót hai cách viết của cùng đường. Cần đo biến thể theo nền.

Ngoài ra `doc_giu:511–518` đọc chính tệp `--giu`, nhưng `_phai_giu` chỉ nhận các dòng bên trong. Đặt tệp đó dưới `.git` riêng của clone và cho nó chỉ giữ một kho ngang cấp. Clone có thể được dọn với `ban_va=None`, làm mất tệp quy tắc duy nhất. Cả ba đường gỡ dùng cùng hàm. **CHỜ ĐIỀU PHỐI ĐO**, H20.

**Vá theo lớp.** Tính các thành phần đã thực sự đi qua khi phân giải, gồm các bước bên trong đích liên kết, tiền tố trước `..` và các bí danh đường hợp lệ của nền. Dùng cùng cách nhận diện đường cho kiểm trước vòng, nơi ghi và đường trả trong biên nhận. Đưa chính nguồn danh sách giữ vào phạm vi bảo toàn. Khi không thể xác minh một đường phải giữ, giữ ứng viên có liên quan và ghi nguyên nhân. Thêm ca đường đích còn nguyên nhưng tên sử dụng bị gãy, đối chứng giữ oan và ca đọc lại gói qua đường trong biên nhận.

### F03 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Gói đã đọc lại vẫn có thể thiếu dữ liệu chưa commit

`sao_luu_git:605–635` lưu một diff từ HEAD đến cây làm việc rồi đối chiếu cây làm việc. Nó không lưu riêng nội dung staged. Trong clone đủ D8, ghi nội dung duy nhất vào một tệp tracked, `git add`, rồi `git show HEAD:<tệp>` ra chính tệp đó. `git status --porcelain` còn `MM` và `git show :<tệp>` còn đọc được nội dung duy nhất. `git diff --binary HEAD` rỗng và `so_cay` cho bằng nhau. Nếu clone được gỡ ở `955–970`, gói có manifest và biên nhận `da_lam`, nhưng blob staged duy nhất đã mất cùng clone. Với worktree, bản sao index cũng mất, còn blob trong common object store có thể thành đối tượng không neo.

Biến thể cùng lớp là chỉnh tệp sau `git update-index --assume-unchanged` hoặc `--skip-worktree`. Nếu Git báo sạch thì `ban` rỗng và mã bỏ cả sao lưu lẫn đối chiếu; `ls-files --others` không gồm tệp tracked đó. Tệp tùy ý trong `.git` hoặc admin riêng cũng không nằm trong gói; H20 có ví dụ cụ thể là tệp danh sách giữ. Với thư mục thường, vòng lưu và đối chiếu chỉ qua tệp/liên kết nên các thư mục rỗng không được dựng lại (`521–526,568–583,638–650`); hậu quả riêng của biến thể này là mất cấu trúc rỗng. Luồng staged và cờ index đã có ở B, còn lời đảm bảo về sao lưu trong `pham_vi_e` và D8 vẫn áp dụng. **CHỜ ĐIỀU PHỐI ĐO**, H21.

**Vá theo lớp.** Bảo toàn và kiểm khả năng dựng lại cả cây làm việc lẫn dữ liệu index chưa commit; giữ ứng viên nếu chưa thể biểu diễn trạng thái có nội dung duy nhất. Đừng dùng riêng `status` để quyết định rằng không cần bảo toàn tệp bị cờ index che. Cổng đỏ cần đọc được nội dung staged từ gói sau khi gỡ, hoặc xác nhận ứng viên còn nguyên với lý do giữ. Ghi rõ phạm vi dữ liệu quản trị nào được bảo toàn.

### F04 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Mục giữ không hợp lệ làm mất cả biên nhận

`doc_giu` nhận dòng chứa NUL nếu đọc được UTF-8. Dòng tuyệt đối như `/a/b<NUL>c` đi qua `isabs`. Trên Python 3.13.18, `os.path.realpath(Path('/a/b\0c'))` ném `ValueError: lstat: embedded null character in path`. `_phai_giu` được tính ngay tại vị trí gọi ở `955,1006`, trước khi tới bộ bắt của `_chot_muon:792–794`. `main:1125–1136` chỉ bắt `Dung` quanh lệnh. Một mục giữ sai định dạng vì thế làm traceback ở ứng viên đầu tiên tới chốt, không ra `khong_do_duoc` và không có biên nhận cho các mục trước đó. Bộ bắt ở `_ten_tam:719` chỉ bảo vệ gitfile. Đưa kiểm định lỗi dữ liệu đường vào xử lý danh sách giữ theo hợp đồng `D8.giu` hiện có, hoặc bao lỗi phân giải ở chốt để lượt vẫn ghi biên nhận. **CHỜ ĐIỀU PHỐI ĐO** lệnh đầy đủ, H22. Phép Python độc lập đã xác nhận ngoại lệ.

### F05 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 có thể xanh khi các bảo đảm mới còn thủng

A2 có 84 đột biến giết được, và các ca `liet_ke_con`, tên tạm ngoài gốc, mục giữ và đích ghi trực tiếp đều có tín hiệu bất lợi tương ứng. Tuy vậy `muon_phai_giu_mat_lien_ket` chỉ cần ví dụ đường ghi trực tiếp tới một liên kết (`don_rac_test.py:1405–1406,1415,2325`). Mã hiện tại bỏ sót mắt xích bên trong đích của liên kết đầu tiên mà A2 vẫn xanh. `m14` dựng lại tệp ngoài `.git` và kiểm manifest (`1545–1570`), đạt ngay cả khi dữ liệu staged khác cả HEAD lẫn checkout biến mất. Cũng chưa có tín hiệu đỏ cho đường giữ tuyệt đối chứa dữ liệu lỗi hoặc hiệu ứng đi xuyên điểm mount ở đường gỡ. Thêm các đối chứng từ H19–H22 cho phần hợp đồng được chốt và một phép phân biệt việc phạm vi quét thật sự ngăn gỡ, qua dấu vết trên đĩa, gói đọc lại và biên nhận. A1 có tín hiệu đỏ riêng qua dòng `A1 DO`; A3 vẫn `not_run` đúng trình tự.

## BẢNG LỚP

| Class slug | Trạng thái tại wp2127 | Số lần theo Q4 sau lượt 1 |
|---|---|---:|
| `xoa-tac-dong-dich-lien-ket` | F01 mở P2 | 3 |
| `pham-vi-chot-giu-thu-muc` | F02 mở P2 | 3 |
| `ban-sao-luu-khong-phuc-hoi-du` | F03 mở P2 | 3 |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F04 mở P3 | 3 |
| `nghiem-thu-khong-phu-tung-chot` | F05 mở P3 | 3 |
| `kho-muon-doi-tuong-khong-duoc-giu` | Đã vá lỗi kho lồng wp2117 | 2 |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Đã vá lỗi tên tạm ngoài gốc wp2117 | 2 |
| `mo-ta-pham-vi-bo-kiem-trong-issue`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone` | Không mở finding | 2 mỗi lớp |

## ĐỐI CHIẾU G1–G5 VÀ BỘ BỌC

1. **G1.** `862–877` mở handle với `DELETE` và `OPEN_REPARSE_POINT`, lớp 21 và DWORD `0x13`, đóng handle mở được trong `finally`. Không có thao tác đổi cờ. `896–913` đúng điều kiện nền, kiểu tên, tiền tố, tập đã thử và số còn lại. Xoá bản thân liên kết và từ chối thư mục/junction dựa trên hành vi handle Windows, ca Linux kiểm lời gọi mô phỏng. F01 xét thao tác đi xuống của bộ gỡ ở Linux.
2. **G2.** `653–656` gọi một lần `lstat`, truyền lỗi gốc. `880–893` tỉa thư mục con liên kết hay có lỗi `lstat`. `906–913` đếm một lần sau các điều kiện hợp lệ, giữ `PermissionError` gốc và nối lỗi phụ nếu có.
3. **G3.** `812–824` bao bước nhận mỗi mục gồm chọn loại, cắt ghi chú lỗi sau 300 ký tự và chạy kiểm đích sao lưu checkout trước vòng xử lý. Lỗi liệt kê chính gốc vẫn ở ngoài bộ bắt như giới hạn đã khai. `715–721,835–843` xử lý tên tạm, gitfile thường, bỏ NUL và xét tổ tiên/tên kề, áp cho ba loại và khử trùng theo cặp. Lỗi trả tên hoặc khoá dừng vòng chính. Biên nhận thực tế còn tùy việc mở được đường ghi ở `1131–1136`, nên chữ “luôn” cần ràng buộc theo F02.
4. **G4.** `663–708,825–834` khớp gốc thực, quét lười và nhớ lỗi, gom dấu hiệu độc lập, quy tắc mục vừa mất, bốn lệnh theo đúng thứ tự, bốn tiền tố số liệu, chuẩn hoá đường rc 0 và tối đa tám worker. `os.listdir` đỉnh truyền mọi lỗi, còn callback của `walk` bỏ `FileNotFoundError`. `734–794` khớp hai ảnh Git, danh sách đích, phép trả ngược với tối đa 20 lần khi lỗi quyền, lọc liên kết, ghi chú đầy đủ, khoá sau kiểm cây và xử lý ngoại lệ đã khai. `955,1006` gọi sau D8.lon và trước sao lưu, chỉ áp dụng khi làm thật. Công thức ở G4 khớp với `_phai_giu`; lời khai thu hết mắt xích và chỉ gỡ sau khi bảo toàn đủ dữ liệu không đúng ở F02–F04. F01 chỉ ra phép đổi tên chưa kiểm được một ranh giới của thao tác gỡ.
5. **G5.** Ba hàm ở `1351–1470` có đúng các nhóm 18+8, 12+3, 27 như đặc tả. Các ca ra `loi` kiểm còn đối chứng và chưa tới ứng viên sau. 64 `muon_*`, 15 `chi_doc_*`, hai `theo_*`, ba `quet_*` khớp A2, đăng ký và log. Thiếu đối chứng ở F05.

Đoạn **Bộ bọc ngoài kho** giống từng ký tự so với wp2117 r3. Phần sửa nêu đường gọi thẳng và phạm vi gỡ mới đúng chỗ tích hợp ở `boc.py:32–55,164–210`. Bộ bọc tự thay `rmtree`, có quét riêng và chỉ chuyển đối số `lay_kho` khi gọi hàm gốc. Các nhánh giữ sớm và `.dang-xoa-*` rẽ trước. Các giới hạn về nội dung cấu hình, đường object rời là liên kết, lịch sử sâu, partial clone, cây làm việc, kho ngoài gốc hoặc sau thư mục liên kết, chạy khô, ghi đồng thời, lỗi liệt kê gốc và #1997/#2101 được xét theo phạm vi đã khai. Pha `prune` ở `1036–1037` và dọn gói cũ ở `1040–1059` là các thao tác riêng sau vòng ứng viên; ghi chú về lock được đối chiếu bằng các ca chết và lỗi trả tên.

## BẢNG SĂN

| Hướng | Bằng chứng hoặc bố trí giao điều phối |
|---|---|
| H01 · Alternate trực tiếp, tương đối và bắc cầu | `san.log:shared,alias,quoted,literal-cr`, `m12n:truc_tiep,tuong_doi,trung_gian,cham_cham`; nguồn được giữ, kho mượn đọc object, đối chứng dọn. `alt_cu,nul_alt,rac` phân biệt alternate hỏng và số liệu rác. |
| H02 · Kiểu kho và phạm vi gốc | `h07-bare,h07-objects,explicit-object-root,goc-la-git` đọc Git 0→0. Kho lồng `j15` giữ cùng cha; submodule, bare, thư mục có dấu hiệu Git và mục `.git` trong thư mục thường được quét theo `675–685,768–773`. Các ca giả loại bỏ giữ oan ở phép hỏi Git, nhưng dấu hiệu nằm trong cây sắp gỡ vẫn được giữ theo chủ ý của đặc tả. |
| H03 · Metadata ngoài checkout | `worktree-admin,worktree-borrower,i09-lf,i09-lf-common,h09-ref,h10-reuc,hook-lien` giữ nguồn. Các ảnh khác nhau dù có Git lỗi ở câu hỏi riêng hoặc REUC có dữ liệu mà stage rỗng. `j17` và `j17-that` phân biệt liên kết đi cùng đích với liên kết của kho độc lập. |
| H04 · Lỗi quyền cục bộ và lỗi quét dùng chung | `m12m` kiểm `D8.doc`, gồm đối chứng `is_dir` còn dọn `z_dat`; lỗi `lstat` ảnh hưởng kiểm kê thì giữ `z_dat` ở `D8.muon`. `i10-gitdir,i10-hooks` chạy dưới người dùng không đặc quyền, cả nguồn và `z_dat` ra `khong_do_duoc`, không thoát giữa lượt. `liet_ke_con` khoá callback dưới gitdir. |
| H05 · Tên tạm, khoá và biên nhận khi phục hồi lỗi | `i11-cha,j16` vẫn còn cây chờ trả tên. 128→128 là trạng thái đã dựng. `wt-chet,wt-tra-loi` giữ được admin qua prune và phục hồi tay, `i12-loi-sau` rc 4 có biên nhận và chưa xử lý đối chứng. `m12nc` kiểm lỗi unlock, hai lỗi trả tên, gitdir ngoài gốc và đọc lại object. |
| H06 · Đích ghi, gói và giữ trực tiếp | `j18` giữ worktree trước khi tạo sao lưu, `j19-giu` còn mục ghi chú, `j20-bien-nhan` ghi được biên nhận ở gitdir admin. `m14b` kiểm dừng mã 2 với đích sao lưu nằm trong checkout; `m14c` kiểm giữ khi gói đọc lại lệch; `lien_trong` kiểm chính một liên kết nằm trong phạm vi gỡ và được nêu trực tiếp. |
| H07 · Dỡ tệp chỉ đọc và tác động tới tên khác | `m12b,m14d,m14e` đạt. Mã mở handle tên lá và không đổi cờ, từ chối thử tiếp ngoài tiền tố, dùng lỗi gốc nếu lỗi phụ xảy ra. `m14e` đo mô phỏng trên Linux, hành vi NTFS chưa đo theo miễn mức kế hoạch. |
| H19 · Điểm mount trong clone hoặc admin | **CHỜ ĐIỀU PHỐI ĐO.** Trong fixture cách ly trên Linux, dùng `git clone --no-local` tạo nguồn, kho mượn và đối chứng. Tạo commit riêng trong kho mượn, giữ kho ấy bằng `--giu`, dùng bind mount ghi được của `muon/.git/objects` tại `nguon/.git/du-lieu`. Dùng các kho thử dùng một lần. So `git cat-file -e <commit>` trước, khi nguồn đổi tên và sau lượt. Dự đoán hai ảnh chốt bằng nhau, lúc gỡ có thể mất object rồi báo `loi` do điểm mount còn. Độ chắc cao cho đường `shutil.rmtree` trên Linux khi rename tổ tiên và unlink trong mount đều có quyền. Đối chứng symlink tới cùng đích; thử thêm mount dưới admin tạo bằng `git worktree add --detach` để xác nhận cách Git của máy gỡ. |
| H20 · Các thành phần thật sự cần để mở đường | **CHỜ ĐIỀU PHỐI ĐO.** Tạo clone sạch đủ D8 qua `git clone --no-local`, đặt hai liên kết và thử từng đối số như F02. Kiểm riêng tệp vật lý bên ngoài, tên người dùng đưa vào, rc và biên nhận; tạo sửa đổi tracked cũ cho nhánh sao lưu. Lặp với đường qua `nguon/..`, với một alias trỏ vòng ra tệp ngang cấp, và `--giu nguon/.git/giu.txt` chỉ chứa đường ngang cấp. Đối chứng đổi đường về đích vật lý, rồi đổi qua mắt xích trực tiếp như `lien_trong`. Độ chắc cao trên Linux cho hai bước symlink và `..`. Biến thể hoa/thường cần volume có quy tắc tương ứng. |
| H21 · Dữ liệu chưa commit ở index và cấu trúc rỗng | **CHỜ ĐIỀU PHỐI ĐO.** Tạo clone đủ D8, ghi nội dung duy nhất ở tệp tracked, `git add`, ghi lại bản HEAD bằng `git show HEAD:<tệp>` rồi làm cũ. So `git show :<tệp>`, `git diff --cached`, `git diff HEAD` trước lượt và thử dựng lại từ `ban_va` sau lượt. Lặp với `git update-index --assume-unchanged` và `--skip-worktree` trong hai fixture riêng, xác nhận `status` sạch trước lượt. Thử thêm thư mục rỗng trong thư mục thường có dấu hợp lệ. Độ chắc cao cho ca staged và mất cấu trúc rỗng, các ca cờ index có điều kiện Git thực tế báo sạch. |
| H22 · Danh sách giữ có dữ liệu không thành đường dẫn | **CHỜ ĐIỀU PHỐI ĐO.** Clone một kho sạch bằng `git clone --no-local`, làm cũ, khai `--giu` với một dòng tuyệt đối chứa byte NUL và đích biên nhận hợp lệ nằm ngoài kho. Dự đoán traceback trước chốt, ứng viên còn và thiếu biên nhận. Đối chứng dùng dòng tuyệt đối hợp lệ. Độ chắc cao trên Python đã đo, vì đã chạy phép `realpath` độc lập và kiểm vị trí bắt lỗi. |

## BẢNG ĐO

Linux, Git 2.43.0, Python 3.13.18. Đặt `TMPDIR="$PWD/tmp"` từ gốc sandbox trước lệnh. A1 tự dùng `env -i`, nên `mktemp` trong A1 dùng thư mục mặc định. Sandbox đo khoảng 50 MB.

| Phép đo | Kết quả |
|---|---|
| A1 · kiểm lại T và đối chứng B | `bash a1.sh <cay-T> <B> <T> <patch>` bằng đường tuyệt đối ra `A1 DAT 72e2b44b8d63c7c385610ffa275a91528c91a157`. Thay T bằng B ra `A1 DO`, cây thực `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Hai lệnh đều rc 0; A1 đọc dòng `DAT/DO`. Kiểm băm bản vá, mode/blob ở B/T và toàn cây. |
| A2 · ca chạy lại | 11 ca theo ID đều rc 0, gồm `m12n_giu_kho_dang_cho_muon`, `m12nb_chinh_no_ten_gan_va_thuong`, `m12nc_loi_va_khoi_phuc`. Chạy `ci1_mau_dang_ky_duong_va_am` bằng đường dẫn Python tuyệt đối với PATH không có Git. `do-san/ca.log` ghi tổng 34 đạt và `ci1=0`. |
| A2 · đột biến nhắm đích | `do-san/dot-bien.log` có 84/84 dòng `GIET` với 84 ID duy nhất. Tập ID A2, đăng ký và log trùng nhau, mọi chuỗi gốc có đúng một vị trí trong tệp đích. Dùng số đo điều phối cho đột biến. |
| A2 · lint và diff | Tự chạy Ruff 0.17.8 đúng ghim CI với `--no-cache --select F`, đạt. `git diff --check B T` rc 0. |
| A3 · trọn bộ | `not_run` theo ADR-0072. Đếm đăng ký trên T có 101 ca, 329 đột biến chính, 7 tự kiểm phân hạng. `TONG: DAT` cùng số đếm và dòng tự kiểm, cộng selftest `N/N`, thuộc bước sau approve. |
| Hồi quy cấp lượt | Tự chạy `san_wp2127.py j15 j16 j17 j17-that j18 j19-giu j20-bien-nhan` dưới T. Mọi cột quyết định khớp `san.log`. Cột phụ `scan` ở script gọi hàm cũ `kho_phu_thuoc` và ra `AttributeError`; cột này không phải phép chốt đang dùng. H19–H22 đang chờ điều phối. |
| Hiệu năng | Số 101 kho, 0,01 giây liệt kê và 0,77 giây mỗi ứng viên là số đặc tả ghi trước đóng băng. Chưa đo lại hiệu năng ở lượt này. |

## CHỐT WINDOWS

1. **M3 bước 1.** Diff nghiệm thu B..T là hai tệp mã theo write set, ngoài làn lưu trữ M8.
2. **M3 bước 2.** Đặc tả khai `windows: required`; diff thêm/sửa dòng có `os.name`, `os.sep` và `encoding=`. Chốt **required** ở bước 2.
3. **M3(a), (b), (c).** Cặp đo B/T cùng máy và cùng tập ca là `not_run`. Dừng xét xanh ở (a). Chưa có tập ID đỏ để so ở (b) và chưa có kết quả thuộc write set để chuyển chủ kho quyết ở (c).
4. **Miễn.** Đã có miễn mức kế hoạch của chủ kho cho đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge. Ghi nhận theo chỉ dẫn lượt này và đặc tả. Khi có H được approve, cần neo lời miễn đúng SHA và bước/cổng theo ADR-0060, ví dụ dòng `windows: <H> mien` cho Windows. Lượt này chưa có H để ghi MIỄN neo ứng viên.

## GHI NHẬN

- **Kích thước và nâng trần.** `git diff --numstat B T` có `ops/don_rac.py +236/-14`, `ops/don_rac_test.py +444/-1`. Tổng +680/-15, đúng hai tệp và băm patch `1c528ac50041165c71d728de6c43d043c143e9877a403273454014a4c1c9d809`. Khối `nang_tran` đủ bốn trường, trần cũ 6 tệp/+450, chủ kho cho 2 tệp/+750 và còn 70 dòng. Đối chiếu mẫu wp2100 r5 `3b7c467ae1b98f3e0abcff59435b0dfdee537f58` có +308 từ B. Mốc OID dẫn cho ADR-0053/0055 là commit merge có trong cây giao. Dùng phê duyệt nâng trần của chủ kho theo dữ kiện cung cấp và tham chiếu comment trong đặc tả, chưa đọc lại comment từ xa.
- **Thẩm quyền.** ADR-0067 E4 theo hậu quả, ADR-0070 D8 đòi sao lưu ngoài vùng gỡ và đọc lại được. Mệnh đề `không chạm E4` chưa đủ căn cứ trong khi còn đường làm mất đối tượng hoặc dữ liệu duy nhất, xem F01–F03. Hai tệp trong write set không đổi thẩm quyền E5. Chủ kho giữ quyền duyệt băm, cấp lease và duyệt merge/miễn cổng theo đặc tả. T chỉ là commit mẫu.
- **Kế thừa và số đếm.** Đối chiếu `wp2117-r3.md:hinh_dang_ke_thua`, ba JSON wp2117 và `so-tach.yaml`. Trước tách, hai lớp kho mượn và nghiệm thu có 5 lần, phân loại có 4, khôi phục tên tạm và sao lưu có 3, tám lớp còn lại có 2. Đúng 13 lớp được mang sang, mỗi lớp bắt đầu ở 2 theo ADR-0069 Q3. Sau wp2127 lượt 1, năm lớp đang mở có lần thứ 3 và cần mục sổ `xet_lai_cach_lam` mới neo `lop=… loai=dac_ta luot=1` theo Q4/Q6. Tám lớp còn lại ở 2. Chưa có chuyển tiếp để tính hội tụ tại packet này; chưa chạm lần thứ 5. Trần kích thước không đổi trần số lượt.
- **Kết luận.** Ba finding P2 và hai finding P3 mở. Các bố trí độc lập mới ghi rõ mức chắc và phép đo cần điều phối; kết quả A1/A2 và các hồi quy kế thừa vẫn đạt theo số đo ở trên.
