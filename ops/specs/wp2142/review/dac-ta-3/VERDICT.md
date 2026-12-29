verdict: changes_requested
reviewed_sha: 822b0136a1ceffd4f6c7128938f295aaefb65645
spec_sha256: 430fcb7aba58fd1e68fe1dc9ad04de9c06714978065a722531f832c60dab18f3

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo trên T |
|---|---|---|
| F01 | **VÁ HỜ** | `m18a`, `m18b`, `m18c` đều rc 0. `m18b` tạo tên lùi 10 phút và xác nhận clone lẫn worktree về lại tên cũ, đọc được HEAD. Tên lùi 9 phút đi qua lượt đổi tên. `m18c` xác nhận lượt xét sau dùng đúng biên 14 ngày 10 phút từ tên. Khi trả tên thất bại hoặc lượt dừng trước bước đó, đường xét sau vẫn có thể dùng mốc đã ghi trước khi đổi tên. |
| F05 | **ĐÃ VÁ THẬT** | `m18b` rc 0. Worktree khoá và worktree có submodule đã init đều còn sau lượt đổi tên với `loi/D8.doi_ten`. Ở hai worktree mang tên đủ hạn, worktree khoá còn với `loi`, còn worktree có submodule đã init được gỡ với `da_lam`. `m18a` rc 0 với thao tác đổi lại tên của worktree không khoá, không có submodule. G2, G4 và *Giới hạn đã biết* đã phân biệt `move`, đổi lại tên bằng `move` và `remove --force`. |

## FINDING

### F01 · P2 · `moc-cho-tinh-tu-doi-ten` · Lỗi hoặc ngắt lượt khi trả tên có thể để lại tên chờ đủ điều kiện gỡ sớm

`ten_cho` ghi UTC nguyên giây trước khi dời thư mục. Sau khi dời thành công, cùng một nhánh ở `cay-T/ops/don_rac.py:861–874` gọi lại `doi_ten_hay_go` nếu đã qua 10 phút tính từ mốc trong tên. Nhánh này áp dụng cho cả `os.rename` và `git worktree move` (`652–660`). Trả tên thành công đưa cây về trạng thái an toàn. Trả tên ném `OSError` chỉ ghi biên nhận lỗi. Nếu lượt dừng giữa lần dời đi và lần dời về, bước trả tên có thể chưa chạy xong. Ở cả hai đường, khi thư mục còn ở tên chờ và, với worktree, Git còn nhận đúng đăng ký mới, lần chạy sau dùng riêng tên ấy để tính hạn (`668–681,717–728`). Nó không cần bằng chứng lần dời hoàn tất trong khoảng bù. `m18b` và đột biến `cho_doi_ten_cham_van_giu` chỉ kiểm đường trả tên thành công.

Bố trí là clone sạch hoặc linked worktree sạch đã qua D8 trên ổ lưu trữ chậm, tên chờ ghi `12:00:00Z` nhưng lệnh dời hoàn tất lúc `12:11:00Z`. Lượt dừng trước khi dời về, hoặc thao tác dời về thất bại vì lỗi I/O tạm thời và đích chờ vẫn còn. Khi ổ đĩa hoạt động lại, lượt bắt đầu lúc `12:10:00Z` sau 14 ngày đã cho qua chốt hạn. Nếu đo lại D8 và gỡ trong phút đó, cây làm việc và dữ liệu riêng trong Git mà D8 không giữ có thể bị gỡ sớm gần một phút. Không cần tiến trình khác sửa hay thay ứng viên trong lúc lệnh chạy.

*Giới hạn đã biết* có ghi cửa sổ này, trong khi G1 nói G2 không để lại tên chờ vượt phần bù, G2 chỉ mô tả đường trả tên thành công, và `pham_vi_e` cam kết tối thiểu 14 ngày sau khi đổi tên xong. Lời khai xung đột ngay cả khi coi lỗi hạ tầng hoặc ngắt lượt là tình huống hiếm.

Vá cùng một cơ chế cho clone và worktree. Chỉ cho xét gỡ sau khi lưu được mốc bảo thủ tại hoặc sau thời điểm hoàn tất dời cây. Trạng thái đang dời, bị ngắt, hay không ghi được mốc phải tiếp tục giữ qua lần chạy sau, kể cả khi không thể trả tên. Đồng bộ G1–G4, *Giới hạn*, A2 và `pham_vi_e` với trạng thái đó.

CHỜ ĐIỀU PHỐI ĐO · Cho cả clone và worktree hoàn tất dời quá phần bù, lần lượt làm bước dời về thất bại và ngắt giữa hai lần dời, rồi so lượt ngay trước và đúng 14 ngày tính từ lúc dời xong với đối chứng dời về thành công.

## BẢNG LỚP

| `class_slug` | Trạng thái lượt 3 | Số xuất hiện trước → sau | Kiểm đóng hoặc bằng chứng |
|---|---|---:|---|
| `moc-cho-tinh-tu-doi-ten` | F01 · P2 · mở | 2 → 3 | Kiểm mốc hoàn tất và trạng thái dở dang qua hai lượt cho clone lẫn worktree. |
| `mo-ta-tu-choi-doi-ten-va-go-worktree` | F05 · đóng | 1 → 1 | G2, G4, *Giới hạn*, `m18a/m18b`. |
| `nhan-dang-cay-git-cho-xoa` | F02 · đóng từ lượt 2 | 1 → 1 | `m18d/m18e/m14f` kiểm các kiểu gitdir và đường gỡ. |
| `mo-ta-dieu-kien-giu-sau-cho` | F04 · đóng từ lượt 2 | 1 → 1 | `m18d/m18f` và thứ tự chốt trong `xu_ly_git`. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Kế thừa, F03 đóng từ lượt 2 | 3 → 3 | `m18g` kiểm ba trạng thái tên chờ thiếu gitfile và lượt prune đối chứng. |
| `pham-vi-chot-giu-thu-muc`, `kho-muon-doi-tuong-khong-duoc-giu`, `khoi-phuc-ten-tam-khi-do-kho-muon` | Kế thừa | 2 → 2 mỗi lớp | Bản vá không thêm đường dò phụ thuộc hoặc đổi tên tạm để đo. |
| `nghiem-thu-khong-phu-tung-chot`, `ban-sao-luu-khong-phuc-hoi-du`, `neo-commit-bi-xoa-cung-clone` | Kế thừa | 2 → 2 mỗi lớp | A1 âm, `m14/m14c/m14f`, `m18d/m18e` và giới hạn dữ liệu riêng của Git. |
| `xoa-tac-dong-dich-lien-ket`, `mo-ta-pham-vi-bo-kiem-trong-issue`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro` | Kế thừa | 2 → 2 mỗi lớp | Chốt symlink, điểm vào gọi thẳng, cách dựng ca, M3 và biên nhận chạy khô. |

Tập 13 lớp kế thừa khớp bảng wp2134 lượt 3, gồm bốn lớp ở mốc 5, hai ở mốc 3 và bảy ở mốc 2 trước khi tách. Q3 khởi điểm cả 13 lớp ở 2 cho wp2142. `so-xet-lai-1.yaml` ghi lần xuất hiện thứ ba của lớp F03 ở lượt 1. Lượt này có 0 P0, 0 P1, 1 P2 và 0 P3 mở. Hội tụ lượt 2 → 3 là 1/2, sau 3/4 ở lượt 1 → 2. Lớp F01 xuất hiện lần thứ ba, cần mục sổ mới theo Q4/Q6 trước khi tiếp tục vá. Dòng neo của lượt này là `lop=moc-cho-tinh-tu-doi-ten loai=dac_ta luot=3`. Đã dùng ba revision đặc tả. Nếu cần revision thứ tư, Q3 yêu cầu thu hẹp hoặc tách. Áp riêng chốt lặp ID ADR-0043 nếu chạy qua state. JSON Q5 ghi hai lớp F01 và F05.

## ĐỐI CHIẾU G1–G7 VÀ GIỚI HẠN

| Mục | Đối chiếu đặc tả với T |
|---|---|
| G1 | `663–681,717` khớp format UTC nguyên giây, lấy mốc riêng từng mục, lấy giờ xét từ biên nhận, tách dấu đầu, regex ASCII và `\Z`, bác gốc rỗng/chấm, ngày sai và mốc tương lai. Mốc bằng giờ lượt hợp lệ. Tên đủ 14 ngày 10 phút vào nhánh `du`. Cam kết 14 ngày kể từ lúc dời xong thuộc F01. |
| G2 | `698–732,831–874` khớp cách lập ứng viên, giữ symlink cấp đỉnh, xét D8 trước khi đổi tên, biên nhận khô/thật, bỏ sao lưu lần dời đầu và chặn đích bằng `lexists`. Worktree dùng `move` không force, clone dùng `os.rename`. Lỗi Git cắt 200 ký tự sau `strip()`, biên nhận lỗi cắt 300. Nhánh đọc lại thời gian và trả tên có trong mã. Lỗi trả tên và dừng giữa chừng thuộc F01. |
| G3 | `719–732,920–941` xử lý tên hỏng hoặc còn hạn trước nhánh thường và lọc packet, giữ nguyên SHA rỗng và ghi chú theo đặc tả, không xét Git trực tiếp trên ứng viên ở hai nhánh đó. Giữ nhánh đang gắn và bỏ prune nếu đường worktree đăng ký mang dấu chờ mà thiếu gitfile, kể cả tên đủ hạn hoặc hỏng. |
| G4 | `684–689,816–874` kiểm dấu `.git`, rc, đầu ra đã cắt CR/LF và top-level. Tên đủ hạn thiếu `.git` vẫn đi chốt nhận dạng. Sau đó mã giữ thứ tự lọc packet, app, danh sách giữ, worktree phụ, nhiều packet, neo, tuổi, dung lượng và trạng thái bẩn của B. Ở lượt thực, mục bẩn đi sao lưu và đọc lại trước khi gỡ. `doi_ten_hay_go` dùng đúng `remove --force` hoặc `go_clone`. |
| G5 | `737–742,831–837` so khớp đường hiện tại, đường gốc, các tên nhánh và SHA HEAD ở chốt danh sách giữ. Lỗi đọc trả `khong_do_duoc/D8.giu`; khớp trả `giu/D8.giu`. `m18f` chạy xanh. |
| G6 | Bảy ca m18 và 37 ID `cho_*` đúng tên trong A2, bộ đăng ký và log. Bộ hiện có kiểm mốc trả tên thành công. Đường còn tên sau lỗi trả hoặc ngắt chưa có đối chứng, thuộc F01. |
| G7 | Bản vá đổi đúng tám kỳ vọng khô sang `se_lam/D8.doi_ten` và ba ca m14 sang tên quá hạn. `m14f` dùng `git worktree move` cho linked worktree. Cả 11 ca nền chạy lại rc 0. |
| Giới hạn | Đúng nhánh xét lại từ đầu, giữ bằng đường gốc hoặc đường chờ, và dời về làm mới lượt chờ nếu được chọn lần nữa. Gói sao lưu chỉ dựng lại cây làm việc, không tái tạo dữ liệu riêng của Git. Đường phụ thuộc cố định có thể gãy ngay khi clone đổi tên. `m18d` phân biệt gitdir tách mặc định và `core.worktree` ghim đường cũ. `m18g` kiểm mất gitfile trên đường đã đăng ký. `m18b` phân biệt khoá và submodule ở hai thao tác Git. Lỗi đường quá dài hoặc khoá đường dẫn đi nhánh lỗi thao tác. Cửa sổ sớm sau lỗi trả tên hoặc ngắt là F01. Tên người dùng đặt đi chung parser UTC. Thư mục thường không dấu và gói sao lưu cũ đi nhánh riêng. Số đo Linux chưa xác nhận hành vi Windows. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng hoặc phép đo còn thiếu |
|---|---|
| Mốc thời gian, biên 14 ngày và hoàn tác | `663–681,717,861–874`; tự chạy `m18a/m18b/m18c` rc 0. Nhánh còn tên chờ khi trả thất bại hoặc bị ngắt dẫn tới F01. |
| Đích đã tồn tại và thao tác bị từ chối | `m18b` rc 0 cho thư mục rỗng, symlink gãy và lỗi quyền giả lập. `m18a` rc 0 cho đổi lại tên và truy cập dữ liệu. |
| Khoá và submodule qua các giai đoạn worktree | `m18b` rc 0 với bốn đối chứng khoá/submodule ở lượt đổi tên và lượt đủ hạn. `san7.log:9,59` cho bố trí submodule đã init ở hai phía và xác nhận khác biệt giữa `remove --force` và `move`. |
| Gitfile, gitdir tách và nhận dạng top-level | `m18d` rc 0 với mất/hỏng gitfile, bare, và hai cấu hình gitdir tách. `m18e/m14f` rc 0 cho worktree liên kết thật. |
| Metadata quản trị, gắn nhánh và prune | `m18a` giữ reflog, stash và ref riêng qua đổi tên. `m18g` giữ index ở ba biến thể mất gitfile và kiểm prune hoạt động lại. Bố trí `doi-cho-wt` trong san7 dừng rc 3 khi đăng ký vẫn trỏ tên cũ. |
| Thay đổi trong khi chờ và chốt giữ | `m18d/m18f` rc 0 với commit chưa neo, tệp mới sửa, ignored quá trần, packet khác, tên gốc/chờ và danh sách giữ lỗi đọc. |
| Sao lưu, đối chiếu và gỡ thật sau hạn | `m18e/m14/m14c/m14f` rc 0. `604–634` đọc lại diff và tar rồi so cây trước khi gỡ. Các ca kiểm cả sai lệch lúc đọc lại và chỉ clone đi qua `go_clone`. |
| Đường phụ thuộc và dữ liệu riêng của Git | `m18a` giữ commit kho con và submodule qua đổi tên clone rồi đổi lại. San7 cho 35 đổi tên, 0 biên nhận gỡ ở T lượt đầu. Cột `mat` chỉ dò dữ liệu trong gói sao lưu theo `san7_wp2141.py:1–3,69–76`. |
| Gốc quét và dọn theo thư mục cha | `698–716,877–917,944–963` giữ cách dọn thư mục thường và backup cũ của B. `m18g` kiểm thư mục thường đứng riêng. Gốc chồng lấn được ghi ở *Ngoài ranh giới*. |
| Chạy khô, đăng ký ca và bí danh Git | `m18a/k03` rc 0 cho ảnh chụp đĩa và biên nhận, `ci1` rc 0 bằng Python tuyệt đối với PATH không có Git. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Commit và băm đặc tả | HEAD đúng `822b0136a1ceffd4f6c7128938f295aaefb65645`. SHA-256 tệp làm việc và blob HEAD đều là `430fcb7aba58fd1e68fe1dc9ad04de9c06714978065a722531f832c60dab18f3`. |
| B, T và bản vá | B `1f9b97d1c87dc2db53c1c3f6824d27cb1a6f83ad` đúng SHA trong verdict mã approve của #2161. T mẫu `4b06f5003a55c3ec5ce9e1085b7b7c50fcb27592` có cha là B. SHA-256 bản vá `5eabe6fb1e4e5a565846e0d86facc1a22fa74cd271fcb2444cd52f41dfbe6c70`. |
| A1 tự chạy dương và âm | `bash a1.sh` dùng đường dẫn tuyệt đối. T in `A1 DAT a38c1e2f36b6c9a0226f6625328b440015dece66`. Đưa B vào vị trí T in `A1 DO`, cây thực `7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d`. Đọc kết quả theo stdout. Hai lượt khớp `do-san/a1.log`. |
| A2 tự chạy tập trung | Linux, Python 3.13.18, Git 2.43.0. Dùng `python3 -B ops/don_rac_test.py --mot-ca` trên T theo lô song song. Bảy ca m18a–m18g, 11 ca nền m12/m12c/m12d/m12e/m12h/m12i/m12l/m14/m14c/m14f/k03, và ci1 không Git đều rc 0. |
| A2 kiểm tĩnh | `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` đạt với ruff 0.17.8. `git diff --check B T` rc 0. |
| A2 đột biến và log ca | `do-san/dot-bien.log` có 59 ID khác nhau đều ghi `GIET`, gồm 37 `cho_*` và 22 `chi_doc_*`. Tập 37 tên khớp A2 và `DOT_BIEN`. `do-san/ca.log` có 106/106 lượt rc 0, 105 ID và thêm ci1 với PATH không có Git. Đây là số đo điều phối. |
| San7 Linux | 49 bố trí mỗi phía. Phía B của log là master **trước** #2161 và có 32 biên nhận gỡ. T có 35 biên nhận đổi tên và 0 biên nhận gỡ lần đầu. Không dùng số của phía B trong san7 làm phép đo trực tiếp trên ứng viên #2161. |
| Kích thước và số đăng ký | `git diff --numstat B T` cho mã +76/−15, ca +374/−13, tổng hai tệp +450/−28 đúng write set. B có 98 ca, 268 đột biến chính, 7 tự kiểm. T có 105 ca, 305 đột biến chính, 7 tự kiểm. |
| ADR-0053 | Dòng khai OID `8ab100793df9831505f495543a74044b91c2c9ab` xuất hiện đúng một lần. Tệp ADR có tại OID (rc 0), vắng ở cha (rc 128). Kho đủ lịch sử, OID nằm trên first-parent của snapshot `origin/master` `dca610b493d14eb56a55e90ce6ac8d00e0b03112`. 450 dòng đúng biên 6 tệp/450 dòng khi điều kiện ref vừa fetch được xác nhận. Phiên này ngoại tuyến nên chưa xác nhận độ mới của ref. Nếu thiếu bằng chứng khi cấp lease, trần cũ 3 tệp/300 dòng áp dụng. |
| A3 | `not_run` theo ADR-0072. Trọn bộ 105 ca, 305 đột biến chính, 7 tự kiểm phân hạng và `scripts/tl.py --selftest` thuộc lượt trên đúng SHA được approve. |

## CHỐT WINDOWS

1. M3 bước 1 chưa khớp. Write set mã có hai tệp Python của tính năng, không thuộc làn sổ sách M8.
2. M3 bước 2 khớp hai điều kiện độc lập. Đặc tả khai `windows: required` và diff thêm dòng chứa `subprocess` tại `cay-T/ops/don_rac_test.py:1625`. Phân loại **`required`**, dừng tại bước 2.
3. Trạng thái đo là **MIỄN / `not_run`** theo quyết định chủ kho trong hồ sơ. Chưa có cặp nền và ứng viên của M3(a), nên chưa có tập ca để so ở (b) và xét ở (c). Miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge chờ neo đúng H khi có H được approve. `may --ap-dung` thật và lịch dọn trên ASUS, DESKTOP vẫn theo ràng buộc vận hành của đặc tả.

## NGOÀI RANH GIỚI

- Chuyển #2133 bố trí gốc quét bị lồng hoặc trùng, worktree ở trong một thư mục thường đủ điều kiện gỡ hoặc checkout nằm dưới một gói sao lưu cũ. Các đường gỡ cha theo B có thể ảnh hưởng đến cây con. CHỜ ĐIỀU PHỐI ĐO · So checkout lồng có tên chờ với checkout đồng cấp và đo cả gitdir quản trị.
- Chuyển #2133 đường dẫn có LF hoặc byte ngoài UTF-8, trường hợp Git admin path bị dời tay và các cách trỏ phụ thuộc giữa kho. `wt` đọc porcelain theo dòng, còn `--giu` đọc UTF-8, tách dòng và bỏ khoảng trắng đầu/cuối. San7 có đối chứng dời tay với đăng ký còn tên cũ. CHỜ ĐIỀU PHỐI ĐO · So đăng ký worktree và danh sách giữ với đường dẫn thông thường và đường dẫn có các byte trên.
- Chuyển #2133 việc đồng hồ UTC nhảy đủ lớn giữa các lượt, hai lượt dọn đồng thời và thay thư mục giữa lúc lệnh chạy. F01 dùng đồng hồ chạy đều và một lượt dọn mỗi thời điểm.
- CHỜ ĐIỀU PHỐI ĐO · Với worktree dời được đường vật lý nhưng Git lỗi khi cập nhật đăng ký, xác định biên nhận, gitfile và tác động của prune cuối lượt. Log `doi-cho-wt` chỉ đo tình huống dời tay trước khi chạy nên chưa kết luận đường này.

## GHI NHẬN

Quyết định phạm vi trong `QUYET-DINH.md` khớp đoạn trích ở đặc tả. Theo ADR-0067 và ADR-0070 D8, hướng thay đổi nằm trên đường dọn cục bộ đã có thẩm quyền, giữ các chốt D8 của B tại điểm gỡ, không đổi quyền, cổng, ref hoặc tag máy chủ. Không thấy hành vi E4/E5 mới qua diff; phát biểu về thời gian giữ trong `pham_vi_e` vẫn cần sửa cùng F01. Phê duyệt băm phiên bản, lease, merge và neo miễn trên H là các mốc riêng. Phiên này là review đặc tả ngoại tuyến, đã đo T mẫu và đọc hồ sơ thẩm quyền cục bộ.

A1 tự xoá môi trường nên `mktemp` bên trong dùng mặc định hệ thống. Các ca Python dùng `TMPDIR` của sandbox. Ba cây Git vẫn sạch sau phép đo. Nội dung JSON ghi theo ADR-0069 Q5 và kiểm bằng `kiem-verdict` với đúng lượt 2.
