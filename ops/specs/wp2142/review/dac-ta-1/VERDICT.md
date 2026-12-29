verdict: changes_requested
reviewed_sha: a032506ae497ff8380895ad324c9625157620a4d
spec_sha256: 45e1bc451b5b73ee704c87e5828f4ddd8cbb60043b53cb0edc88ad703507aff5

# wp2142 r1 — review đặc tả lượt 1

Xác minh SHA của checkout và SHA-256 của đặc tả trước khi review. Nội dung đóng băng được kiểm trên B `1f9b97d1c87dc2db53c1c3f6824d27cb1a6f83ad`, T mẫu `30c1857ca780137cf491a94bb13c5e3e99d004b4` và bản vá SHA-256 `70c3223a6fe01ab14392958cb8d2e1759922f305dc542028a2fefde12f17f3c4`.

## FINDING

### F01 · P2 · `moc-cho-tinh-tu-doi-ten` · Đồng hồ chạy trước khi thư mục được đổi tên

G1 và G2 dùng `luc_utc` lấy ở đầu lượt để đặt tên cho mọi ứng viên. Mã làm tròn xuống giây ở `cay-T/ops/don_rac.py:116–120,1015–1017`, rồi mới dựng `TienDo`, liệt kê và đo D8. Đến thao tác đổi tên, cả clone lẫn worktree vẫn dùng mốc đầu lượt (`676–702,838–856`). Lượt sau so đúng 14 ngày với mốc đó (`652–665`), trong khi mục *pham_vi_e* cam kết tối thiểu 14 ngày **sau bước đổi tên**.

Ví dụ với một clone sạch và một worktree bình thường đã qua D8, lượt đầu ghi `12:00:00Z` rồi đổi tên lúc `12:05:00Z`. Lượt sau bắt đầu đúng `12:00:00Z` sau 14 ngày và có thể gỡ cả hai trước `12:05:00Z`. Khoảng hụt gồm cả thời gian đo trước từng mục và phần lẻ giây của lúc lập biên nhận. Một lịch chạy hằng ngày ở cùng giờ có thể rơi đúng cửa sổ này. Dữ liệu chỉ còn trong gitdir khi đó có thể mất sớm hơn thời hạn chủ kho duyệt. `m18c` đo biên của tên gắn sẵn và `m18e` tự lùi tên sau khi đổi, nên cả hai đều xanh dù mốc bắt đầu bị lấy sớm.

Vá theo lớp. Cả hai thao tác đổi tên phải dùng một mốc theo từng ứng viên, bảo đảm hạn gỡ được tính từ thời điểm thao tác đã hoàn tất hoặc từ một cận trên bảo thủ có thể kiểm chứng. Nếu cơ chế lưu mốc gặp lỗi thì tiếp tục giữ ứng viên. Giữ đồng hồ biên nhận cho mục đích ghi lượt, cập nhật G1–G4 và A2 để kiểm từ lần đổi tên thật, với đối chứng trước hạn một nhịp và đúng hạn.

CHỜ ĐIỀU PHỐI ĐO · Đo hai lượt có độ trễ trước thao tác đổi tên và có phần lẻ giây, kiểm cả clone lẫn worktree tại mốc 14 ngày của biên nhận và mốc 14 ngày của lần đổi tên.

### F02 · P2 · `nhan-dang-cay-git-cho-xoa` · Khai miễn xoá cho `--separate-git-dir` rộng hơn điều kiện trong mã

G4 và *Giới hạn đã biết* nói clone tạo bằng `--separate-git-dir` luôn bị `cay_git_dung` từ chối sau 14 ngày. Hàm ở `cay-T/ops/don_rac.py:668–673` nhận cả gitfile hợp lệ nếu Git báo top-level là đường dẫn hiện tại. Nó không kiểm gitdir nằm ở đâu. Ca `m18d` ở `cay-T/ops/don_rac_test.py:1803–1809,1820–1823` chủ động ghim `core.worktree` vào đường cũ rồi dựng lại thư mục cũ. Ca và các đột biến so top-level chỉ kiểm cấu hình ghim đường cũ.

Bố trí đối chứng là clone do `git clone --separate-git-dir` tạo với gitfile trỏ đến gitdir bên ngoài còn nguyên, không ghim `core.worktree`, và Git nhận đường tên chờ làm top-level. Ở lượt đủ hạn, clone đó qua chốt và có thể bị `go_clone` gỡ khi đủ D8. Người đọc dựa vào lời “không bao giờ tự xoá” sẽ hiểu sai số phận của cây làm việc. Biến thể Git trả đường khác, rỗng, lỗi hoặc thiếu `.git` đều được giữ như mã mô tả.

Vá theo lớp. Chốt tiêu chí dựa vào nhận dạng cây làm việc và nói rõ gitfile nào có thể qua chốt ở G4, *Giới hạn* và A2. Nếu muốn giữ mọi clone có gitdir riêng thì kiểm loại gitdir một cách tường minh, có đối chứng worktree liên kết hợp lệ để khỏi giữ nhầm. Phủ cả biến thể mặc định lẫn `core.worktree` ghim đường cũ.

CHỜ ĐIỀU PHỐI ĐO · Chạy hai biến thể `--separate-git-dir` cùng một worktree liên kết hợp lệ, ghi top-level ngay sau đổi tên và biên nhận lượt đủ hạn.

### F03 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Biên nhận báo giữ trong khi bước cuối vẫn có thể dọn gitdir worktree

G3 cam kết worktree còn thư mục trên đĩa không mất metadata qua prune, kể cả trong đoạn nói về `.git` mất/hỏng. T ghi giữ cho `cho` và `hong` trước khi đọc Git tại ứng viên. Ở lượt đủ hạn, T cũng có thể ghi `khong_do_duoc/D8.cho_xoa` nếu không còn gitfile. Cả ba nhánh đều có thể đi tiếp đến `git worktree prune` toàn kho, không lọc theo kết quả vừa ghi (`cay-T/ops/don_rac.py:690–718,800–804,908–927`). Giữ tên nhánh trong tập `gan` chỉ bảo vệ bước xoá nhánh.

Bố trí là một linked worktree do Git tạo cạnh kho chính, có index chỉ giữ trong gitdir riêng, được đổi tên chờ hợp lệ. Giữa hai lượt gitfile `.git` biến mất, còn thư mục checkout và gitdir quản trị. Với `gc.worktreePruneExpire=now`, Git có thể coi mục đăng ký là prunable vì đường đến **gitfile** không còn. T có thể báo giữ checkout và vẫn xoá index, HEAD log hoặc ref riêng trong gitdir. B đi vào đọc HEAD ở chính checkout hỏng và dừng trước prune nếu thư mục nằm ngoài mọi kho khác. Cùng đường đi tắt đến prune là gitfile thiếu với tên chờ hỏng/tương lai hoặc đã quá hạn. Một thư mục checkout còn trên đĩa không đủ chứng minh gitdir còn. Review `wp2141` lượt 2, F03, ghi cùng cơ chế prune sau khi báo giữ. `m18g` chỉ kiểm tên nhánh với worktree lành, `m18c` chỉ đặt gitfile hỏng ở clone trong phép cấm gọi Git. Bố trí `doi-cho-wt` trong `san7.log` giữ tên đăng ký cũ không có dấu chờ, nên cả hai lượt dừng mã 3 trước prune.

Vá theo lớp. Bảo toàn cả cây làm việc lẫn gitdir của mọi mục đang chờ, tên chờ hỏng hoặc chưa xác nhận được. Bỏ prune toàn kho khỏi lượt này hoặc chỉ cho phép thao tác dọn quản trị có đích đã được xác nhận. Đồng bộ G3–G4 và A2, kiểm cả biên nhận và dữ liệu quản trị thực tế.

CHỜ ĐIỀU PHỐI ĐO · Sau khi đổi tên worktree chờ, bỏ gitfile giữa hai lượt và xác nhận Git đánh dấu prunable bằng `prune -n -v`, rồi so gitdir, index và biên nhận B/T với đối chứng gitfile còn nguyên.

### F04 · P2 · `mo-ta-dieu-kien-giu-sau-cho` · Hướng dẫn giữ sau 14 ngày mâu thuẫn với G4 và G5

Mở đầu *Giới hạn đã biết* nói sau 14 ngày mà không đổi lại tên kèm `--giu` thì ứng viên bị gỡ thật. Với một clone hoặc worktree đã đủ hạn, giữ nguyên tên chờ và chỉ ghi đường dẫn gốc vào tệp `--giu` đã cho `giu/D8.giu`; đường dẫn chờ cũng có tác dụng tương tự. `m18f` kiểm trực tiếp hai đường cho clone và đường dẫn gốc cho worktree (`cay-T/ops/don_rac_test.py:1866–1873`). Ngược lại, khi không cấu hình `--giu`, commit mới chưa lên máy chủ, tệp vừa sửa hoặc tệp chưa theo dõi quá ngưỡng vẫn chặn gỡ, như `m18d:1810–1825` đã kiểm. Người vận hành có thể dời worktree vô ích để giữ nó hoặc dự trù lấy lại dung lượng cho một mục vẫn đang được giữ.

Các trạng thái ở G5 cũng cần điều kiện “khi tới chốt danh sách giữ”. Với `--packet` khác chủ, chương trình bỏ qua mục đủ hạn; mục lỗi nhận dạng hoặc qua nhánh `D8.app` trước danh sách giữ có mã riêng. Các nhánh này không thể hứa luôn trả `D8.giu`, kể cả khi tệp danh sách không đọc được (`cay-T/ops/don_rac.py:800–837`, `m18f:1874–1885` cho packet khác). Việc đổi lại tên gốc có ích để lấy lại đường dẫn cũ.

Vá theo lớp. Mô tả “đủ hạn thì xét lại; qua đủ chốt và sao lưu thành công khi cần thì mới gỡ”, và ghi ngay tại *Giới hạn* rằng `--giu` giữ theo giá trị khớp khi đến chốt này mà không cần đổi lại tên. Đồng bộ thứ tự chốt, mã và các ví dụ sử dụng với G4–G5 và A2.

## BẢNG LỚP

| class_slug | Lượt này | Số xuất hiện trước → sau | Phép kiểm đóng |
|---|---|---:|---|
| `moc-cho-tinh-tu-doi-ten` | F01 · P2 · mở | 0 → 1 | Mốc đổi tên thực và hạn xoá của cả clone lẫn worktree qua hai lượt. |
| `nhan-dang-cay-git-cho-xoa` | F02 · P2 · mở | 0 → 1 | Gitdir tách mặc định, gitdir ghim đường cũ và worktree liên kết. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · P2 · mở | 2 → 3 | Giữ gitdir của worktree vừa được báo giữ hoặc không đo được. |
| `mo-ta-dieu-kien-giu-sau-cho` | F04 · P2 · mở | 0 → 1 | Lời khai và biên nhận khớp theo thứ tự các chốt giữ sau hạn. |
| `pham-vi-chot-giu-thu-muc`, `kho-muon-doi-tuong-khong-duoc-giu`, `khoi-phuc-ten-tam-khi-do-kho-muon` | Kế thừa | 2 → 2 mỗi lớp | Đường đoán hoặc thử phụ thuộc của wp2134 đã được bỏ. |
| `nghiem-thu-khong-phu-tung-chot`, `ban-sao-luu-khong-phuc-hoi-du`, `neo-commit-bi-xoa-cung-clone` | Kế thừa | 2 → 2 mỗi lớp | A1 âm, A2, readback sao lưu và ranh giới dữ liệu nằm trong gitdir sau hạn. Các thiếu sót kiểm riêng đi với lớp nguyên nhân ở trên. |
| `xoa-tac-dong-dich-lien-ket`, `mo-ta-pham-vi-bo-kiem-trong-issue`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro` | Kế thừa | 2 → 2 mỗi lớp | Symlink đích, phạm vi gọi thẳng, giả lập lệnh, Windows và chạy khô đã được đối chiếu trong bảng dưới. |

Đối chiếu `wp2134-r3.md`, ba bản ghi `wp2134/review/verdict_lop/dac_ta-*.json` và bảng lớp của lượt 3. Có đúng 13 lớp đủ ngưỡng kế thừa và đúng tập slug đã khai. Ở wp2134, bốn lớp kết thúc ở mốc 5, hai lớp ở mốc 3 và bảy lớp ở mốc 2. Tất cả bắt đầu wp2142 ở mốc 2 theo ADR-0069 Q3. Lượt này mở 4 lớp với 0 P0, 0 P1, 4 P2, 0 P3. F03 tới mốc 3, cần mục sổ xét lại mới neo lượt này theo Q4/Q6 khi điều phối xử lý. Lượt 1 có `doi_chieu: []`; tỷ lệ đóng lớp qua hai lượt chưa có mẫu số.

## ĐỐI CHIẾU G1–G7 VÀ GIỚI HẠN

| Mục | Đối chiếu trên T |
|---|---|
| G1 | Hằng 14 ngày, tách dấu đầu tiên, bác gốc rỗng/chấm, đuôi sai hoặc có LF, ngày lỗi và mốc tương lai. Đúng 14 ngày tính từ **mốc trong tên** là đủ; mốc đó sai với cam kết thời gian thực theo F01. |
| G2 | `ung` lấy worktree ngoài `kho` và thư mục con trực tiếp, báo symlink riêng. Chạy khô báo `D8.doi_ten`; áp dụng kiểm `lexists`, dùng `os.rename` hoặc `git worktree move` không `--force`, không tạo sao lưu. Mã, ghi chú, `ban_va` và đường `OSError` khớp; mốc tên theo F01. |
| G3 | Tên hỏng/tương lai báo `khong_do_duoc`, còn hạn báo `giu` và hạn UTC. Kiểm trước loại thường, trước lọc packet và trước Git tại ứng viên. `wt` giữ nhánh gắn checkout trong bước xoá nhánh, còn Git prune đi đường riêng theo F03. |
| G4 | Sau biên tuổi, kiểm `.git`, rc và top-level rồi đo lại các chốt D8 theo thứ tự. Mất `.git` không rơi xuống nhánh thường. Chạy khô báo sao lưu chưa thử khi bẩn; áp dụng sao lưu rồi mới gỡ qua lệnh tương ứng, bắt `OSError` cục bộ. Ngoại lệ Gitdir tách và bước prune theo F02–F03. |
| G5 | Tập so khớp là đường chờ, đường gốc, tên nhánh và HEAD. Tệp giữ lỗi đọc cho `khong_do_duoc` khi đã tới chốt. Thứ tự, cách giữ trực tiếp và giới hạn lời hứa theo F04. |
| G6 | Đúng bảy ca m18 và đúng 32 mục `cho_*` trong `DOT_BIEN`. Tổng T là 105 ca, 300 đột biến chính, 7 tự kiểm. Các phép biên và đối chứng còn thiếu đã nêu ở từng finding. |
| G7 | Đủ tám kỳ vọng khô đổi sang `D8.doi_ten` và ba ca m14 gắn đuôi cũ; `m14f` dùng `git worktree move` cho worktree và kiểm đường `go_clone` riêng. |
| Giới hạn | Backup cây làm việc không bảo toàn gitdir ứng viên; đổi tên có thể làm đứt đường phụ thuộc và phục hồi đường bằng đổi lại tên. Worktree khoá/đã khởi tạo submodule có ca từ chối; lỗi khoá đường được giả lập. Trước hạn không có gói sao lưu. Thư mục thường thiếu dấu chờ và gói cũ quá 90 ngày vẫn đi nhánh riêng. Dấu chờ đặt tay mang cùng luật parse. Các lời khai về mốc, gitdir riêng và điều kiện gỡ được chỉnh qua F01, F02, F04. Linux không cung cấp phép đo Windows. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và kết quả |
|---|---|
| Mốc tuổi và tên trùng dấu | `tach_cho:652–665`, `m18c` đạt, kiểm đúng biên toán học, ngày sai, LF, tương lai và hai dấu. Truy ngược nơi bắt đầu đếm phát hiện F01. |
| Đích đổi tên có sẵn và đổi lại | `xu_ly_git:845–862`, `m18b` đạt với thư mục rỗng, symlink gãy, lỗi quyền, khoá và submodule worktree. `m18a/m18b` có đối chứng đổi lại tên. |
| Cây Git thật và gitfile | `cay_git_dung:668–673`, `m18d` đạt với thiếu/hỏng `.git`, bare và `core.worktree` ghim. Đường gitdir riêng mặc định cần phép đối chứng ở F02. |
| Vòng đời gitdir worktree và nhánh | `908–927`, `m18a/m18g` đạt khi worktree lành, giữ nhánh gắn và đọc lại reflog/ref/stash. So ca `doi-cho-wt` và kết quả đã ghi trong review wp2141 dẫn tới F03. |
| D8 sau khi sửa trong lúc chờ | `m18d` đạt với commit chưa neo, tệp mới và tệp ignored lớn. `m18f` đạt với packet khác, clone lẫn nhánh và hai tên trong danh sách giữ. Phát hiện F04 khi đối chiếu hướng dẫn vận hành. |
| Nội dung sao lưu và các đường gỡ thật | `m18e/m14/m14c/m14f` đều đạt. `sao_luu_git:604–634` đọc lại diff và tar trước gỡ; `m18e` kiểm dữ liệu sửa khi chờ và hết hạn gói cũ; `m14f` so dispatch của clone và worktree. |
| Gốc clone và đường xoá quanh ứng viên | `690–717,865–905,930–947`; symlink cấp đỉnh, thư mục thường, gói cũ và phần trùng cấp cha được rà. `m18g` đạt cho thư mục thường độc lập; bố trí gốc quét chồng lấn ghi ở ngoài ranh giới. |
| Kho lồng, submodule và dữ liệu chỉ trong Git | `m18a` đạt khi đọc lại commit submodule/kho con và dữ liệu gitdir khi chờ. `san7.log` có 35 biên nhận đổi tên trên 49 bố trí T. Cột `mat` theo `san7_wp2141.py:3,70–75` chỉ dò gói sao lưu, không chứng minh mất dữ liệu trong cây vừa dời. |
| Phạm vi tác động của chạy khô | `m18a` so trạng thái trước/sau, `k03_chay_kho_may_khong_ghi` đạt. Mã trở về trước đổi tên, sao lưu, xoá nhánh hoặc prune khi chạy khô. |

## BẢNG ĐO

| Phép đo | Nguồn | Kết quả |
|---|---|---|
| SHA/HASH đặc tả | `git -C cay-kho rev-parse HEAD`; `sha256sum` trên tệp và blob ở HEAD | Khớp cả hai giá trị. |
| A1 dương | Chạy `bash a1.sh <cay-T tuyệt đối> <B> <T> <bản vá tuyệt đối>` | `A1 DAT 455c9a743b016f4c8df16b716dbaf4a7f13cc438`, rc 0. |
| A1 âm | Cùng lệnh với B ở vị trí T | `A1 DO` với cây B `7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d`, rc 0 của lệnh in kết quả; tiêu chí A1 đọc stdout. |
| A2 · bảy ca mới | `python3 -B ops/don_rac_test.py --mot-ca` song song trên T | `m18a`, `m18b`, `m18c`, `m18d`, `m18e`, `m18f`, `m18g` đều rc 0. |
| A2 · 11 ca nền | Cùng đường gọi, song song | `m12`, `m12c`, `m12d`, `m12e`, `m12h`, `m12i`, `m12l`, `m14`, `m14c`, `m14f`, `k03` đều rc 0. |
| A2 · PATH thiếu Git | Tự chạy `ci1_mau_dang_ky_duong_va_am` bằng Python tuyệt đối với `PATH=/khong-co` | rc 0. |
| A2 · đột biến tập trung | `do-san/dot-bien.log` của điều phối và danh sách tĩnh của T | 54 `GIET`, gồm 32 `cho_*` và 22 `chi_doc_*`. |
| A2 · kiểm tĩnh | Tự chạy ruff 0.17.8 với `--no-cache --select F` và `git diff --check B T` | Cả hai rc 0. |
| Đếm ca và kích thước | AST của hai tệp kiểm và `git diff --numstat B T` | B 98/268/7, T 105/300/7. Mã +58/-11, ca kiểm +342/-12. Hai tệp, +400/-23. |
| Cổng kích thước ADR-0053 | Một dòng khai OID, xác minh tệp có ở commit land và vắng ở cha; `origin/master` cục bộ không shallow | Land `8ab100793df9831505f495543a74044b91c2c9ab` nằm trên first-parent snapshot `dca610b493d14eb56a55e90ce6ac8d00e0b03112`. Theo snapshot cấp review, 2 tệp và 400 dòng thêm dưới trần 6 tệp và 450 dòng thêm. Chưa xác minh lại độ mới của ref bằng fetch trong phiên ngoại tuyến; trước cấp lease, thiếu phép kiểm đó thì áp trần cũ 3/300 theo ADR-0053. |
| Các lượt Linux điều phối | `do-san/ca.log`, `do-san/san7.log` | 106/106 lượt gồm 105 ID và một lượt `ci1` không Git. Mỗi phía san7 có 49 bố trí, B trong log là master trước #2161 (32 mục báo gỡ), T có 35 mục báo đổi tên và 0 mục báo gỡ ở lượt đầu. B chuẩn trong review là commit #2161. |
| A3 | ADR-0072 Q2, đặc tả A3 | `not_run`. Trọn bộ và `scripts/tl.py --selftest` thuộc bước sau approve, trên đúng H. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp vì diff sửa mã và ca kiểm của tính năng, không thuộc làn lưu trữ M8.
2. Bước 2 khớp. Đặc tả khai `windows: required` và diff Python thêm dùng `subprocess` ở `cay-T/ops/don_rac_test.py:1625`. Kết luận **`required`**, dừng phân loại tại bước 2.
3. Đo Windows của chủ kho và CI Windows được miễn cho kế hoạch theo đầu vào phiên và mục *Miễn trừ*. Ghi **MIỄN / chưa chạy Windows**, chưa có phép đo M3(a)–(c), còn phải neo miễn trên đúng H khi có H được approve. Miễn `full_mutant_audit` và CI hậu merge được ghi riêng. `--ap-dung` thật và lịch trên hai máy vẫn theo điều kiện vận hành mà chủ kho đã ghi.

## NGOÀI RANH GIỚI

- Chuyển #2133 các bố trí hiếm về gốc quét trùng hoặc lồng. Một thư mục thường có marker đóng chứa clone chờ và đồng thời được khai làm `--goc-clone` có thể đi nhánh gỡ cả thư mục cha. Tương tự, cần xét một vùng backup cũ trùng vị trí lưu checkout và worktree của kho khác lọt vào gốc clone. Bằng chứng mã ở `690–717,865–905,930–947`. CHỜ ĐIỀU PHỐI ĐO · Đo riêng bố trí chồng lấn tên cha/con với kho đối chứng độc lập, ghi tree checkout và gitdir trước/sau.
- Chuyển #2133 các biến thể tên đường có LF/byte ngoài UTF-8 ở worktree, chuẩn hoá danh sách giữ và tự sửa tên chờ hoặc di chuyển checkout bằng tay. `worktree list --porcelain` được tách dòng ở `684–689`, `doc_giu` có `strip()` ở `510–517`; ISSUE-2133 đã ghi N2–N3. Biến thể đồng hồ máy nhảy và sửa đồng thời đã được nêu riêng ở ranh giới hoặc danh sách chưa đo.
- Đường bộ bọc ngoài kho, đường dài và CI Windows thuộc #1997/#2101 như đặc tả. Rủi ro đã chấp nhận về kho phụ thuộc tạm mất đường và dữ liệu chỉ trong gitdir sau hạn thuộc *Giới hạn đã biết*.

## GHI NHẬN

- Thẩm quyền của lần review dựa vào quyết định 29-12-2026 trong `QUYET-DINH.md` và phần *ranh_gioi_nghiem_thu*. ADR-0070 D8 và ADR-0067 chi phối đánh giá theo hậu quả. Bản r1 đi theo hướng đổi tên và hoãn gỡ mà chủ kho đã chọn. F01 chỉ ra một sai khác với chính thời hạn đó. Diff giới hạn ở hai tệp đã khai, không đổi thẩm quyền E5; phiên này chỉ review, không thực hiện thao tác E4. Các quyền duyệt băm, cấp lease và quyết định merge/miễn theo đúng SHA được đặc tả dành cho chủ kho.
- Git status trên ba cây sạch trước khi ghi verdict cuối. Các ca chạy trên Linux bằng `python3 -B` với `TMPDIR=/dev/shm/r42-1b/sb/tmp`. A1 giữ nguyên script cấp sẵn, lớp `env -i` của script bỏ `TMPDIR` khi gọi `mktemp` nên riêng A1 dùng `/tmp` mặc định. Phép cần thêm được giao điều phối. Không fetch, push hay sửa nội dung trong ba cây.
