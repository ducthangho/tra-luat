verdict: approve
reviewed_sha: f1bb9ccfa7ac53073c500230fa3bc3b3cb33088a
spec_sha256: e52f70d61d649546c11199bc66f214e2426c44251a638fab355e9b17409cfde8

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo trên T |
|---|---|---|
| F01 | **ĐÃ VÁ THẬT** | `m18a` và `m18c` trả 0. `m18a` xác nhận mỗi mục lấy mốc sau giờ đầu lượt, và đọc lại dữ liệu ngay sau khi dời. `m18c` giữ tại đúng 15 ngày từ giây trong tên và cho qua tại 15 ngày 1 giây. Tự chạy `cho_bo_bu_1_giay`, kết quả `GIET` đúng ca `m18c`. |
| F02 | **VÁ HỜ** | `m18g` trả 0. Ca giữ index trong cả ba trạng thái tên chờ thiếu gitfile, rồi gỡ mục đủ hạn đã phục hồi gitfile và prune được một đăng ký tồn đọng trong cùng lượt. Tự chạy `cho_prune_theo_dau_luot`, kết quả `GIET` đúng ca `m18g`. Lỗi dùng danh sách cũ đã hết. G3 và `pham_vi_e` vẫn mô tả việc Git sẽ xoá sổ như một điều chắc chắn khi thiếu `.git`. |

Gọi `t` là mốc thực lấy ở `ten_cho` và `s` là mốc nguyên giây ghi vào tên. Cả hai đường dùng ngưỡng `s + 15 ngày + 1 giây` (`don_rac.py:36,652–665,668–681,717–728,861–867`). Ngưỡng này muộn hơn `t + 15 ngày` vì `0 ≤ t − s < 1 giây`. Phép tính của lượt review áp giới hạn 24 giờ đã duyệt từ lúc lấy mốc ngay trước thao tác đến lúc đổi tên xong, gồm sinh đuôi và kiểm đích. Hạn sớm nhất vì vậy vẫn sau hơn 14 ngày kể từ lúc hoàn tất. Giờ đầu lượt xét cũng bị làm tròn xuống, nên chỉ có thể giữ lâu thêm. Với ví dụ F01 cũ, ngưỡng dời từ `16/12 12:00:00Z` tới `16/12 12:00:01Z`, sau mốc đủ 14 ngày `16/12 12:00:00.800Z`. Đây là đối chiếu từ mã và biên kiểm sẵn.

## FINDING

### F02 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Lời khai về bỏ prune còn rộng hơn điều kiện Git thực sự dọn sổ

`don_rac.py:919,935–939` giữ nhánh đã gắn theo `wt` đầu lượt, rồi dùng danh sách mới riêng cho prune. Sau khi `remove --force` thành công, mục đã gỡ biến mất khỏi danh sách mới. Chốt bảo vệ xét dấu tên và việc thiếu `.git` với cả ba trạng thái `cho`, `hong`, `du`, bất kể mục có khoá hay không. Ví dụ, worktree chờ được người dùng khoá rồi mất gitfile giữa hai lượt. Git bảo vệ đăng ký đã khoá khỏi prune. T vẫn bỏ cả lệnh prune và hoãn dọn các đăng ký tồn đọng khác trong cùng kho. Lý do ở G3 nói Git **sẽ** xoá index, reflog và ref riêng. `pham_vi_e` nói **chỉ** bỏ khi prune làm mất sổ. Cả hai câu còn thiếu tính bảo thủ của phép thử. Với gitfile được phục hồi hoặc mục đã gỡ thành công, `m18g` xác nhận đường cho prune trở lại. Clone gỡ thành công không thuộc danh sách đăng ký này.

Ghi chung ở G3, *Giới hạn đã biết* và `pham_vi_e` rằng việc bỏ prune dựa vào **đăng ký còn tồn tại, tên có dấu chờ và đường `.git` thiếu**, nhằm tránh khả năng mất sổ. Giữ chốt bảo thủ. CHỜ ĐIỀU PHỐI ĐO · Dùng bố trí `m18g` với một worktree chờ đã khoá, thiếu gitfile và một đăng ký rời đủ điều kiện prune, rồi đối chiếu danh sách và lệnh prune.

Tổng mở **0 P0, 0 P1, 0 P2, 1 P3**. F02 được giữ ở P3 vì phần còn lại là sai lệch mô tả một chốt giữ bảo thủ. Không có finding mới.

## BẢNG LỚP

| `class_slug` | Lượt 2 | Số xuất hiện Q3/Q4 trước → sau | Bằng chứng đã quét |
|---|---|---|---|
| `moc-cho-tinh-tu-doi-ten` | F01 đóng | 3 → 3 | Cùng ngưỡng cho clone và worktree. `m18a/m18c`, đột biến bỏ 1 giây và phép tính biên ở trên. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 P3 mở | 3 → 3 | `m18b/m18g/m14f`, danh sách mới khi prune và danh sách đầu lượt khi giữ nhánh. |
| `pham-vi-chot-giu-thu-muc` | Kế thừa | 2 → 2 | `816–855`, so thứ tự D8 với B, `m18d/m18f`. |
| `nghiem-thu-khong-phu-tung-chot` | Kế thừa | 2 → 2 | A1 hai phía, A2 tập trung, tập ID từ AST và log. |
| `xoa-tac-dong-dich-lien-ket` | Kế thừa | 2 → 2 | `710–713,791–813,861–867`, `m18b` kiểm đích là symlink gãy. |
| `ban-sao-luu-khong-phuc-hoi-du` | Kế thừa | 2 → 2 | `604–634`, `m14/m14c/m18e`, kiểm dữ liệu đọc lại. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Kế thừa | 2 → 2 | `neo_may_chu` giữ như B. Phụ thuộc tuyệt đối thuộc Giới hạn. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Kế thừa | 2 → 2 | `m18a/m18b` kiểm đổi lại tên bằng tay và đường lỗi. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | Kế thừa | 2 → 2 | G6, G7, A2 và A3 đối chiếu với đăng ký và diff. |
| `mo-ta-ngoai-le-bo-boc` | Kế thừa | 2 → 2 | Đường gọi thẳng `may`, ràng buộc script bọc trên hai máy ở dòng 62. |
| `phan-giai-lenh-gia` | Kế thừa | 2 → 2 | `ci1` chạy bằng Python tuyệt đối với PATH không có Git. Các ca dùng máy chủ Git cục bộ và `gh` giả. |
| `nhan-dang-loi-windows-m14` | Kế thừa | 2 → 2 | `m14f`, 22 ID `chi_doc_*` trong log và chốt M3. |
| `chay-kho-khong-co-bien-ghi-ro` | Kế thừa | 2 → 2 | `m18a/k03` so trạng thái đĩa và biên nhận khô. |
| `neo-commit-bi-xoa-cung-clone` | Kế thừa | 2 → 2 | `544–564`, `m18d` thử commit mới chưa neo và `m18a` kiểm dữ liệu riêng trong lúc chờ. |

Ba lớp một lần ở wp2142 đã đóng, khớp ba bản ghi Q5 và bảng lượt 3 của wp2142. Đó là `nhan-dang-cay-git-cho-xoa`, `mo-ta-dieu-kien-giu-sau-cho` và `mo-ta-tu-choi-doi-ten-va-go-worktree`. Mười bốn lớp còn lại vào wp2165 ở mức 2. Hai lớp tăng lên 3 ở lượt 1 và có mục `so-xet-lai-1.yaml`. Lượt 2 approve nên theo Q4.1 không cộng lần xuất hiện hay cần neo Q6 mới. Hội tụ lớp mở từ lượt 1 là 1/2, đúng 50%. Hai revision đã được review. Đây là lời gọi đầu tiên trên revision 2 theo hồ sơ hai lượt, dưới trần hai lời gọi mỗi revision và ba revision của Q2.

## ĐỐI CHIẾU G1–G7 VÀ GIỚI HẠN

Các số dòng mã ở đây thuộc `cay-T/ops/don_rac.py` trừ khi ghi tệp khác.

| Mục | Đối chiếu |
|---|---|
| G1 | `36–38,663–681,717` khớp ngưỡng từ giây trong tên, UTC, đuôi 8 hex thường, cách tách dấu đầu và chặn LF. Bác gốc rỗng/chấm, ngày sai và mốc tương lai. Mốc bằng giờ lượt hợp lệ. Biên đủ hạn, mốc riêng từng mục và giới hạn 24 giờ có phép đối chiếu F01. |
| G2 | `698–716,719–732,816–871` lập ứng viên worktree trừ kho gốc và thư mục con trực tiếp, giữ symlink cấp đỉnh, đo D8 rồi mới sinh tên. Chạy khô ghi `se_lam/D8.doi_ten` với đúng ghi chú. Đích tồn tại kể cả symlink gãy bị chặn bằng `lexists`. Lượt đầu không sao lưu. `652–660` dùng `os.rename` hoặc `worktree move` không force, lỗi Git cắt 200 ký tự sau `strip()`. Biên nhận thành công và lỗi đúng các trường đã khai, lỗi cắt 300 ký tự và mã 4 ở `1033–1038`. |
| G3 | `719–732` xử lý trước nhánh thư mục thường và lọc packet. Tên hỏng ghi `khong_do_duoc`. Tên còn hạn ghi `giu` và hạn UTC. Hai nhánh có SHA rỗng và không gọi Git trực tiếp trên ứng viên. `917–939` giữ nhánh theo ảnh đầu lượt và đọc lại danh sách để quyết định prune. Phần lời khai về lý do bỏ prune còn F02. |
| G4 | `684–689,728,816–871` kiểm `.git`, rc, top-level khác rỗng sau khi cắt CR/LF và gốc resolve. Ứng viên đủ hạn thiếu gitfile vẫn vào chốt nhận dạng. Nếu đạt thì lọc packet, app, danh sách giữ, worktree phụ, nhiều packet, neo, tuổi, dung lượng và trạng thái bẩn theo thứ tự B. Chạy khô, sao lưu/đọc lại khi bẩn, `remove --force` hay `go_clone`, trường biên nhận và lỗi ứng viên khớp G4. |
| G5 | `510–517,737–742,820–836` hợp đường hiện tại và đường gốc khi vào chốt giữ, cùng tên nhánh cục bộ và HEAD. Tệp lỗi đọc cho `khong_do_duoc/D8.giu`. `m18f` đạt với tên gốc, tên chờ, packet khác và tệp thiếu. |
| G6 | Có đúng bảy ca mới m18a–m18g, 37 ID `cho_*`. Tập ID A2, `DOT_BIEN` và log trùng nhau. Tất cả ca đích đăng ký tồn tại. Hai đột biến mới tự chạy lại đều `GIET`. |
| G7 | Diff có đúng tám ca khô đổi kỳ vọng sang `se_lam/D8.doi_ten` và ba ca m14 dùng tên quá hạn. `m14f` dời worktree thật bằng `git worktree move`. Cả 11 ca nền chạy lại trả 0. |
| Giới hạn đã biết | `m18a` kiểm giữ dữ liệu khi dời và đổi lại tên. `m18b` kiểm khóa, submodule, đích có sẵn và lỗi quyền. `m18d` kiểm gitdir tách mặc định, gitdir ghim đường cũ, thay đổi trong lúc chờ và D8. `m18e` kiểm sao lưu đúng lượt gỡ và dọn gói quá 90 ngày. `m18g` kiểm thư mục thường và bảo vệ sổ khi thiếu gitfile. `sao_luu_git` chỉ lưu cây làm việc, nên phần chỉ còn trong Git có thể mất khi qua hạn và gỡ. Đường phụ thuộc ghim theo tên cũ gãy từ lúc dời, đúng giới hạn đã duyệt. Việc đổi lại tên bắt đầu chu kỳ mới khi lượt sau tiếp tục dọn. Phạm vi prune xem F02 và hành vi Windows xem chốt M3. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Đồng hồ, mốc riêng từng mục và định dạng tên | `663–681,717`, `m18a/m18c` và `cho_bo_bu_1_giay`. Đối chiếu biên 15 ngày, 15 ngày 1 giây, mốc tương lai, dấu lặp và LF. |
| Không ghi đè và lỗi đổi tên | `652–660,861–871` và `m18b`. Ca đối chứng thư mục rỗng, symlink gãy, lỗi quyền, Git lock và submodule. |
| Dữ liệu cây làm việc và dữ liệu Git trong lúc chờ | `m18a:1701–1720` trong tệp ca kiểm. Đọc lại tệp chưa commit, reflog, stash, ref riêng, commit kho con và submodule sau đổi tên. |
| Sổ worktree và nhánh sau thao tác | `917–939`, `m18g` và `cho_prune_theo_dau_luot`. Giữ index ba trạng thái, đồng thời chứng minh prune đăng ký khác chạy lại sau gỡ. |
| Danh tính cây ở lượt đủ hạn | `684–689,816–819` và `m18d` với thiếu/hỏng gitfile, bare và gitdir tách. `m18e/m14f` đi qua đăng ký linked worktree thật. |
| D8 khi người dùng quay lại làm việc | `820–855`, `m18d/m18f`. Commit mới chưa neo, tệp mới sửa, tệp ignored quá ngưỡng, giữ theo hai tên và lọc packet. |
| Sao lưu và đường gỡ thực tế | `604–634,652–660,861–871`, `m14/m14c/m14f/m18e`. Ca kiểm tái dựng, giữ khi đọc lại lệch, đường riêng clone và dữ liệu sửa trong lúc chờ. |
| Thư mục thường và vòng đời gói | `874–914,942–961`, `m18g/m18e`. Thư mục thường đủ điều kiện vẫn dọn cùng lượt, gói mới còn và gói quá 90 ngày bị gỡ. |
| Độc lập của ca và chạy khô | `m18a/k03`, `ci1` với PATH không Git, A1 âm/dương, kiểm đăng ký AST và nhật ký. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Kho đặc tả | HEAD `f1bb9ccfa7ac53073c500230fa3bc3b3cb33088a`. SHA-256 cả tệp và blob HEAD là `e52f70d61d649546c11199bc66f214e2426c44251a638fab355e9b17409cfde8`. |
| B, T và blob đóng băng | B `1f9b97d1c87dc2db53c1c3f6824d27cb1a6f83ad` khớp verdict mã approve cục bộ của #2161 và là cha trực tiếp của T `32a5e40ac698445918d96d0fcb36a6ad06c190c2`. SHA-256 bản vá `f15643d0dfe1bb37c667539106428b7a5d02a460cf467099d8aea1b6d2b97f5b`. B mẫu có nội dung đã review. OID của nền cấp lease phải là master đã có #2161 khi cấp. |
| A1 tự chạy hai phía | Dùng đường dẫn tuyệt đối. T in `A1 DAT f2a89c8207f240b8afea469e923e04a27306d166`, kiểm cả mode/blob. Đưa B vào vị trí T in `A1 DO`, cây thực `7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d`. Đọc theo stdout, khớp `do-san/a1.log`. |
| A2 chạy lại | Linux, Python 3.13.18, Git 2.43.0. Lô bắt buộc gồm bảy m18, `m14` và `m14f` chạy song song, 9/9 mã 0. Lô hai chạy song song chín ca nền còn lại và `ci1` với Python tuyệt đối, PATH không Git, 10/10 mã 0. |
| A2 đột biến và tĩnh | Hai đột biến r2 tự chạy lại cho đúng `GIET` theo ca đích. `git diff --check B T` mã 0. `python3 -B -m ruff` là bản CI ghim 0.17.8, `check --no-cache --select F` trên đúng hai tệp đạt. |
| Log và đăng ký | `ca.log` có 106/106 lượt mã 0, 105 ID khớp đăng ký AST và một lượt `ci1` bổ sung. `dot-bien.log` có 59 ID riêng đều `GIET`, gồm 37 `cho_*` và 22 `chi_doc_*`. Ánh xạ ca đích lấy từ `DOT_BIEN`, log ghi ID và phân hạng. Đếm tĩnh B có 98 ca, 268 đột biến chính, 7 tự kiểm. T có 105, 305, 7. |
| San7 Linux | `do-san/san7.log` có 49 bố trí mỗi phía. B ở đây là master trước #2161 với 32 biên nhận gỡ. T có 35 biên nhận đổi tên và 0 biên nhận gỡ ở lượt đầu. Cột `con` đo đường cũ. `mat` đa số dò dữ liệu trong gói sao lưu, nên dùng biên nhận để phân biệt dời với gỡ (`san7_wp2141.py:69–76`). |
| Kích thước | `git diff --numstat B T` cho `ops/don_rac.py +74/−15` và `ops/don_rac_test.py +370/−13`. Tổng +444/−28, đúng hai tệp trong write set. |
| ADR-0053 | Có đúng một dòng khai, OID `8ab100793df9831505f495543a74044b91c2c9ab`. `cat-file -e` với tệp ADR ở OID và ở cha thứ nhất lần lượt rc 0 và 128. Kho không shallow. OID nằm trên first-parent của snapshot `origin/master` `dca610b493d14eb56a55e90ce6ac8d00e0b03112`. +444/2 đạt trần mới +450/6 về số học. Phiên ngoại tuyến chưa xác nhận vế ref vừa fetch, nên khi áp fail-closed dùng +300/3, vượt 144 dòng thêm. CHỜ ĐIỀU PHỐI ĐO · Xác nhận vế first-parent trên ref vừa fetch trước khi cấp lease. |
| A3 | `not_run` theo ADR-0072. A3 quy định đo trên đúng H được approve, gồm 105 ca, 305 đột biến chính, 7 tự kiểm và `scripts/tl.py --selftest`. |

## CHỐT WINDOWS

1. M3 bước 1 xét làn lưu trữ M8. Diff B..T là hai tệp mã tính năng, chuyển bước 2.
2. M3 bước 2 khớp `windows: required` trong đặc tả và dòng thêm có `subprocess` tại `ops/don_rac_test.py:1625`. Chốt **required** ở bước 2.
3. Trạng thái phép đo **MIỄN / `not_run`** theo quyết định chủ kho. M3(a) thiếu cặp B/T cùng máy, nên chưa có tập ID để đối chiếu ở (b) hay ca đỏ để trình ở (c). Ghi neo miễn đo, CI Windows, `full_mutant_audit` và CI hậu merge đúng H khi có. Ràng buộc vận hành ở dòng 62 áp cho lần chạy dọn thật và lịch ASUS/DESKTOP.

## NGOÀI RANH GIỚI

- Gốc quét chồng nhau, kho nằm dưới thư mục thường đủ điều kiện gỡ, dưới worktree cha hoặc trong gói quá 90 ngày thuộc #2133. Đường gỡ cha ở `652–660,909–910,957`. CHỜ ĐIỀU PHỐI ĐO · So checkout lồng với checkout đồng cấp, gồm đường gitdir.
- Tên đường dẫn có LF, byte ngoài UTF-8 hay ký tự trắng ở biên danh sách giữ thuộc #2133. Các điểm đọc tương ứng dùng `splitlines()`, decode thay byte lỗi và `strip()` ở `71–75,510–517,700–705,937`. CHỜ ĐIỀU PHỐI ĐO · Đối chiếu tên Git đăng ký và đường trong tệp giữ với một tên thông dụng.
- Dời tay làm Git còn trỏ đường cũ, như bố trí `doi-cho-wt` trong San7. Đồng hồ nhảy, đổi tên hơn 24 giờ, hai lượt thực đồng thời và tiến trình khác sửa cây trong lúc chạy thuộc #2133 theo phạm vi đã duyệt.
- Lỗi hạ tầng giữa lúc Git dời đường và ghi lại đăng ký, hoặc lỗi đọc danh sách lần hai sau khi đã thao tác, thuộc #2133. `git_ra` ném `Dung(3)` và trình chính kết thúc trước lúc ghi biên nhận khi việc đọc lỗi. CHỜ ĐIỀU PHỐI ĐO · Đối chiếu đăng ký, đường trên đĩa và biên nhận nếu Git lỗi ở một trong hai thời điểm.

## GHI NHẬN

`QUYET-DINH.md` và lời duyệt tại `ISSUE-2165.md` là căn cứ cho hướng dời rồi chờ và ranh giới nghiệm thu. ADR-0070 D8 đối chiếu trên đường dọn cục bộ, với các chốt của B đứng trước thời điểm gỡ. Theo ADR-0067, diff không thêm thao tác E4/E5 hay đổi thẩm quyền. Review độc lập tại chỗ xong trên bản đặc tả đóng băng và T mẫu. Duyệt băm, cấp lease, merge và neo miễn trên H là các mốc riêng theo hồ sơ thẩm quyền trong đặc tả.

Các ca Python dùng `TMPDIR` ở sandbox. A1 giữ đúng môi trường sạch của đặc tả, nên `mktemp` dùng vị trí tạm mặc định. Cả ba cây Git sạch sau kiểm tra. Bản ghi Q5 giữ lớp F01 đã đóng và lớp F02 còn mở theo lược đồ. Bảng lớp của verdict ghi đủ 14 lớp kế thừa.
