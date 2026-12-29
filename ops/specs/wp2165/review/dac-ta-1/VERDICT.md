verdict: changes_requested
reviewed_sha: 470cc5cd1f2e4d83ae8c0d61b0d88986feb07787
spec_sha256: 8e44b931a36cfae9d2b4cad682cfabd39b97ae633ea32872c95379574863c9df

## FINDING

### F01 · P2 · `moc-cho-tinh-tu-doi-ten` · Mốc bỏ phần lẻ có thể mở đường gỡ khi chưa đủ 14 ngày sau đổi tên

`ten_cho` ghi mốc UTC nguyên giây bằng `strftime` trước khi đổi tên. `tach_cho` cho qua tại đúng mốc đã ghi cộng 15 ngày. Cả hai đường đổi tên dùng cùng một mốc và cùng bộ xét hạn (`cay-T/ops/don_rac.py:652–679,717–728,861–867`). Mốc được lấy trước cả việc sinh đuôi, kiểm `lexists` và gọi thao tác. Cửa sổ còn thiếu ở đây tồn tại ngay cả khi tính thời gian từ lúc lấy mốc đến khi đổi tên hoàn tất và toàn bộ khoảng đó nằm trong 24 giờ.

Ví dụ, một clone nhỏ hoặc linked worktree sạch đủ D8 lấy mốc lúc `01/12 12:00:00.900Z`, ghi vào tên `01/12 12:00:00Z`, và đổi tên xong lúc `02/12 12:00:00.800Z`. Tổng thời gian là 23 giờ 59 phút 59,900 giây. Lượt bắt đầu từ `16/12 12:00:00Z` được xét gỡ, trong khi đủ 14 ngày kể từ khi đổi tên xong là `16/12 12:00:00.800Z`. Nếu D8 và thao tác gỡ mục sạch hoàn tất trong cửa sổ 800 ms này, cây làm việc và dữ liệu chỉ có trong Git mà D8 không giữ có thể bị gỡ sớm. Bố trí dùng đồng hồ đều, một lượt dọn tại mỗi thời điểm và không cần ai sửa thư mục lúc lệnh chạy.

*Giới hạn đã biết* nhận diện việc cắt phần lẻ, nhưng áp giả định của chủ kho cho tổng **thời gian thực cộng phần lẻ bị cắt**. Quyết định chỉ giới hạn thời gian thao tác ở 24 giờ. `m18c` kiểm biên nguyên giây bằng tên đặt sẵn, còn `m18a` kiểm vị trí lấy mốc trong lượt. Hai ca chưa kiểm tổ hợp ở trên. Lớp này kế thừa F01 của wp2142. Cách xảy ra ở wp2165 là lượng tử hoá mốc, sau khi cơ chế trả tên đã được bỏ.

Vá chung đường tính hạn cho clone và worktree. Giữ phần lẻ của mốc thực ngay trước khi đổi tên, hoặc dùng mốc bảo thủ và xét hạn sao cho thời điểm có thể gỡ luôn từ mốc thực cộng 15 ngày trở đi. Tính cả khoảng từ lúc lưu mốc đến lúc gọi thao tác trong chứng minh biên, rồi đồng bộ G1–G4, *Giới hạn*, `pham_vi_e` và các ca biên.

CHỜ ĐIỀU PHỐI ĐO · Dùng đồng hồ điều khiển được cho một clone sạch và một linked worktree sạch, với mốc có phần lẻ và tổng thời gian tới khi đổi tên xong sát 24 giờ từ phía dưới. So lượt ở biên nguyên giây cũ, ngay trước và đúng 14 ngày kể từ lúc hoàn tất đổi tên.

### F02 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Danh sách đầu lượt có thể làm bỏ prune sau khi worktree đã được gỡ

`lenh_may` thu `wt` một lần rồi truyền nó đến cuối lượt. Khi worktree mang tên chờ đã đủ hạn và `git worktree remove --force` thành công, đường dẫn đã mất và tên vẫn có trong `wt`. Điều kiện `not (p / ".git").exists()` vì vậy đúng cho chính worktree vừa gỡ (`cay-T/ops/don_rac.py:652–656,698–706,728–734,861–871,935–938`). Bước prune toàn kho bị bỏ ngay trong ca gỡ thành công, dù Git đã xoá mục đăng ký cần xét. G3 mô tả đúng phép thử trên `wt`, nhưng lý do nêu trong G3 và cam kết tại `pham_vi_e` mô tả việc bỏ prune chỉ để giữ sổ worktree đang chờ. Ngoài ra, với gitfile mất, việc Git có prune một mục cụ thể còn tuỳ điều kiện của Git, chẳng hạn khoá và thời hạn mặc định.

`m18e` và `m14f` đã tạo đúng bố trí gỡ worktree thật và xác nhận đường dẫn hoặc đăng ký mất. `m18g` kiểm cả bỏ prune khi còn ba đăng ký chờ thiếu gitfile và cho prune trở lại khi khôi phục gitfile giữa các lượt. Ba ca chưa đo việc gọi prune sau một lượt gỡ thành công. Hậu quả đã thấy từ mã là việc dọn đăng ký tồn đọng của cả kho có thể bị hoãn thêm một lượt. Nhánh giữ worktree còn đăng ký nhưng thiếu gitfile vẫn chặn được prune theo dự kiến. Clone gỡ thành công không tự kích hoạt điều kiện này vì không có mặt trong `wt`.

Đồng bộ G3 và `pham_vi_e` với phạm vi bỏ prune thực tế. Nếu chỉ muốn bỏ prune khi còn đăng ký chờ cần bảo vệ, tách danh sách bảo vệ prune khỏi tập nhánh đầu lượt và loại đúng worktree đã gỡ thành công, giữ cả ba dạng tên chờ khi thao tác không gỡ. Ca đích cần kiểm đồng thời biên nhận, danh sách đăng ký và việc gọi prune.

CHỜ ĐIỀU PHỐI ĐO · Từ bố trí của `m18e`, ghi nhận lệnh prune sau khi worktree đủ hạn được gỡ. So với lượt giữ worktree thiếu gitfile và lượt chỉ gỡ clone.

## BẢNG LỚP

| `class_slug` | Lượt này | Q3/Q4 trước → sau | Đối chiếu |
|---|---|---:|---|
| `moc-cho-tinh-tu-doi-ten` | F01 · P2 · mở | 2 → 3 | Cùng lớp với F01 wp2142. Bỏ trả tên và tăng thời gian chờ đã bỏ đường lỗi cũ. Biên nguyên giây vẫn để lọt phần lẻ. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 · P3 · mở | 2 → 3 | Cùng lớp với F03 wp2142. Ca giữ đủ ba trạng thái thiếu gitfile đạt. Đối chiếu sổ quản trị sau gỡ cho thấy một lượt bỏ prune rộng hơn lời khai. |
| `pham-vi-chot-giu-thu-muc` | Kế thừa | 2 → 2 | Chốt app, danh sách giữ, worktree phụ, neo, tuổi và kích thước vẫn đứng trước bước thao tác. |
| `nghiem-thu-khong-phu-tung-chot` | Kế thừa | 2 → 2 | A1 dương/âm, bộ ca đích và 35 đột biến mới. Phép đo biên cần thêm thuộc F01. |
| `xoa-tac-dong-dich-lien-ket` | Kế thừa | 2 → 2 | Kiểm symlink cấp đỉnh, `lexists`, đường gỡ clone và giới hạn Windows. |
| `ban-sao-luu-khong-phuc-hoi-du` | Kế thừa | 2 → 2 | `m14/m14c/m18e`, đọc lại dữ liệu và giới hạn dữ liệu riêng Git. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Kế thừa | 2 → 2 | So chốt neo với B và khuôn tổn hại phụ thuộc đã duyệt. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Kế thừa | 2 → 2 | Hai đường đổi tên chỉ thực hiện sau D8. Đổi tên trở lại bằng tay có đối chứng trong `m18a/m18b`. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | Kế thừa | 2 → 2 | Đếm AST và so tập đăng ký với G6, G7, A2, A3. |
| `mo-ta-ngoai-le-bo-boc` | Kế thừa | 2 → 2 | Phạm vi gọi thẳng, script bọc thuộc điều kiện vận hành riêng. |
| `phan-giai-lenh-gia` | Kế thừa | 2 → 2 | `ci1` đạt khi dùng Python tuyệt đối và PATH thiếu Git. |
| `nhan-dang-loi-windows-m14` | Kế thừa | 2 → 2 | Ca giả lập và 22 đột biến `chi_doc_*` theo log. Xem Chốt Windows. |
| `chay-kho-khong-co-bien-ghi-ro` | Kế thừa | 2 → 2 | `m18a/k03` so ảnh đĩa và biên nhận. |
| `neo-commit-bi-xoa-cung-clone` | Kế thừa | 2 → 2 | Chốt neo của clone dùng HEAD và toàn bộ ref. `m18d` chặn commit phát sinh trong lúc chờ. |

Ba lớp có một lần xuất hiện ở wp2142 là `nhan-dang-cay-git-cho-xoa`, `mo-ta-dieu-kien-giu-sau-cho` và `mo-ta-tu-choi-doi-ten-va-go-worktree`. Chúng đã đóng ở wp2142 và không cộng vào 14 lớp kế thừa của wp2165. Đối chiếu ba bản ghi `verdict_lop` và bảng lượt 3 của wp2142 cho thấy tập kế thừa khớp mục `hinh_dang_ke_thua`. Lượt này có 0 P0, 0 P1, 1 P2 và 1 P3 mở. Đây là lượt đầu của wp2165 nên `doi_chieu` rỗng, chưa có chuyển tiếp để tính hội tụ. Hai lớp đạt lần xuất hiện thứ ba, cần mục sổ mới trước khi tiếp tục vá theo Q4/Q6. Các giá trị neo cho mục sổ của lượt này:

```text
lop=moc-cho-tinh-tu-doi-ten loai=dac_ta luot=1
lop=phan-loai-loi-va-trang-thai-tung-ung-vien loai=dac_ta luot=1
```

## ĐỐI CHIẾU G1–G7 VÀ GIỚI HẠN

| Mục | Đối chiếu đặc tả với T |
|---|---|
| G1 | `35–38,663–679,717` khớp hằng số 15 ngày, tên UTC và 8 hex thường, tách dấu đầu, regex chặn LF, gốc rỗng/chấm, ngày sai, mốc tương lai và biên đúng 15 ngày. Lấy mốc riêng từng mục. Tính đủ 14 ngày thời gian thực thuộc F01. |
| G2 | `698–716,729–732,816–871` khớp cách lập ứng viên, giữ symlink đỉnh, đo đủ D8, chạy khô, kiểm cả symlink gãy ở đích, không sao lưu ở lượt dời, và sinh tên riêng sau D8. `652–660` dùng `os.rename` hoặc `git worktree move` không force, cắt lỗi Git sau `strip()` ở 200 ký tự. Biên nhận thành công, lỗi, trường sao lưu và giới hạn 300 ký tự khớp. |
| G3 | `719–732,917–938` xử lý tên hỏng và còn hạn trước nhánh thường/lọc packet, biên nhận SHA rỗng, ghi chú đúng, không gọi Git trực tiếp trên hai loại ứng viên này. Tập nhánh gắn giữ theo `wt`. Chốt prune xét cả ba trạng thái khi thiếu `.git`, với ngoại lệ mô tả sau gỡ ở F02. |
| G4 | `682–687,717–732,816–871` nhận diện `.git`, rc, đầu ra đã cắt CR/LF và gốc resolve trước khi đọc HEAD. Tên đủ hạn mất `.git` không rơi sang dọn thường. Tiếp tục đầy đủ lọc packet, app, giữ, worktree phụ, nhiều packet, neo, tuổi, dung lượng và trạng thái bẩn. Sao lưu và đọc lại khi bẩn trước `go_clone` hoặc `remove --force`. Chạy khô, thành công và lỗi khớp G4. |
| G5 | `510–517,737–742,820–836` giữ theo đường hiện tại, đường gốc, nhánh hoặc HEAD khi tới chốt này. Tệp lỗi đọc cho `khong_do_duoc/D8.giu`. `m18f` kiểm clone, worktree và lọc sai packet. Đường dẫn có ký tự trắng ở biên được ghi ở Ngoài ranh giới. |
| G6 | Bảy ca mới `m18a–m18g` và đúng 35 tên `cho_*`. Tập tên A2, `DOT_BIEN` và log bằng nhau. Mỗi đột biến đăng ký một ca đích tồn tại. Log đích ghi 35 `GIET`. |
| G7 | Đúng tám ca khô đổi sang `se_lam/D8.doi_ten` và ba ca m14 dùng tên đã quá hạn. Worktree của `m14f` được đổi bằng `git worktree move`. Tự chạy lại đủ 11 ca nền, đều rc 0. |
| Giới hạn đã biết | Đo lại D8, giữ bằng tên cũ hoặc mới, đổi ngược rồi đếm lại, phạm vi dữ liệu sao lưu, phụ thuộc trỏ cố định, gitdir tách thường và loại ghim đường cũ, khóa/submodule, lỗi đường dài/khóa đường dẫn và luật tên chờ đều có đường mã hoặc ca đối chứng tương ứng. `m18g` kiểm mất gitfile và dọn thư mục thường đứng riêng. `m18e` phân biệt gói mới và gói quá 90 ngày. Hạn làm tròn thuộc F01 và phạm vi bỏ prune thuộc F02. Các hành vi Windows thật ở phần Chốt Windows. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Mốc từng mục, biên 15 ngày và tên hỏng | `663–679,717–728`, `m18a/m18c` rc 0, có đối chứng mốc bằng giờ lượt, mốc tương lai và ký tự LF. Biên hoàn tất dời nằm trong 24 giờ thuộc F01. |
| Đổi tên không ghi đè và phản ứng với lỗi | `652–660,861–871`, `m18b` rc 0 cho thư mục rỗng, symlink gãy, lỗi quyền, khóa worktree và submodule. `m18a` đọc lại worktree bằng Git sau dời. |
| Danh tính cây, lỗi Git và gitdir tách | `682–687,816–819`, `m18d` rc 0 cho thiếu/hỏng gitfile, bare, gitdir tách mặc định và `core.worktree` ghim đường cũ. `m18e/m14f` đi qua linked worktree thật. |
| Nhánh gắn, dữ liệu riêng và prune toàn kho | `917–938`, `m18a` giữ reflog, ref riêng và stash, `m18g` giữ index khi thiếu gitfile ở cả ba trạng thái tên chờ. F02 xét việc thành công sau khi qua hạn. |
| D8 khi phát sinh dữ liệu trong lúc chờ | `816–855`, `m18d/m18f` rc 0 với commit mới chưa neo, tệp mới sửa, ignored quá ngưỡng, packet khác, danh sách giữ lỗi đọc và giữ theo hai tên. |
| Sao lưu, đọc lại và đường gỡ thật | `604–634,652–660,860–871`, `m18e/m14/m14c/m14f` rc 0. Gói chứa tệp phát sinh trong lúc chờ, lỗi dựng lại giữ mục và chỉ clone đi qua `go_clone`. |
| Đường phụ thuộc và kho lồng | `m18a` giữ commit riêng của clone con và submodule qua đổi tên. `san7.log` cho 35 đổi tên và 0 gỡ ở T lượt đầu. Cột `mat` dò gói sao lưu, không dùng nó để suy ra mất dữ liệu trong cây đã dời. |
| Phạm vi gốc quét, gỡ cha và sao lưu cũ | `698–716,874–914,941–960`; `m18g` và `m18e` xác nhận hành vi thư mục thường và gói hết hạn. Bố trí lồng được ghi ở Ngoài ranh giới. |
| Chạy khô, ca nền và đăng ký kiểm | `m18a/k03` rc 0 cho trạng thái đĩa và biên nhận. `ci1` rc 0 khi PATH không có Git. Đối chiếu AST với log cho số ca, mutant và tập ID. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Danh tính đặc tả | `cay-kho` HEAD `470cc5cd1f2e4d83ae8c0d61b0d88986feb07787`. SHA-256 bản làm việc và blob ở HEAD cùng bằng `8e44b931a36cfae9d2b4cad682cfabd39b97ae633ea32872c95379574863c9df`. |
| B, T và bản vá | B `1f9b97d1c87dc2db53c1c3f6824d27cb1a6f83ad` khớp verdict mã approve của #2161. T mẫu `b81b80ec546b5873805fafa6f8cc0fbd5a6ce089` có cha là B. SHA-256 bản vá `72d270777f93b78acb5c8142753662619eaf0d70a959f0f11a100d788e162f03`. B mẫu mang nội dung đã duyệt của #2161. OID nền cấp lease sẽ được xác nhận khi #2161 đã có trên master. |
| A1 tự chạy, cả hai phía | `bash a1.sh` dùng đường dẫn tuyệt đối. T in `A1 DAT d3e3f617c12151ea18b2ee34cc76fd2a000c8d19`, kiểm mode/blob B và T. Đưa B vào vị trí T in `A1 DO`, cây thực `7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d`. Đọc theo stdout. Cả hai khớp `do-san/a1.log`. |
| A2 tự chạy tập trung | Linux, Python 3.13.18, Git 2.43.0. Dùng `python3 -B ops/don_rac_test.py --mot-ca` theo hai lô song song. Bảy ca m18, 11 ca nền của G7 và `ci1` với PATH thiếu Git đều rc 0. Lô thứ nhất gồm bảy ca m18, `m14` và `m14f` theo yêu cầu. |
| A2 tĩnh | `git diff --check B T` rc 0. `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` đạt, ruff 0.17.8. |
| A2 log và đăng ký | `do-san/ca.log` có 106/106 lượt rc 0, đủ 105 ID và lượt `ci1` không Git. `do-san/dot-bien.log` có 57 ID riêng ghi `GIET`, gồm 35 `cho_*` và 22 `chi_doc_*`. Log ghi ID/mức, ánh xạ ca đích lấy từ `DOT_BIEN`. Đếm AST trên B được 98 ca, 268 đột biến chính, 7 tự kiểm. T có 105, 303, 7. |
| San7 Linux | 49 bố trí mỗi phía. B trong log là snapshot master **trước** #2161, có 32 biên nhận gỡ. T có 35 biên nhận đổi tên và 0 gỡ ở lượt đầu. `san7_wp2141.py:1–3,69–76` giải thích cột `mat`. |
| Kích thước | `git diff --numstat B T` cho mã +73/−15, ca +367/−13, tổng +440/−28 và đúng hai tệp write set. |
| ADR-0053 | Dòng khai OID `8ab100793df9831505f495543a74044b91c2c9ab` đúng một lần, ADR có ở OID và vắng ở cha thứ nhất (rc 0/128). Kho không shallow, OID có trên first-parent của snapshot `origin/master` `dca610b493d14eb56a55e90ce6ac8d00e0b03112`. Số đo +440/2 nằm dưới +450/6. Phiên ngoại tuyến thiếu chứng cứ ref vừa fetch, nên vế 3 chưa đủ để áp trần mới theo ADR-0053. Với trần dự phòng +300/3, phần thêm vượt 140 dòng. CHỜ ĐIỀU PHỐI ĐO · Xác minh lại first-parent trên ref vừa fetch khi xét cấp lease. |
| A3 | `not_run` theo ADR-0072. Chạy trọn 105 ca, 303 đột biến chính, 7 tự kiểm và `scripts/tl.py --selftest` trên đúng H sau approve. |

## CHỐT WINDOWS

1. Bước 1 M3 xét làn sổ sách M8. Diff nghiệm thu B..T là hai tệp mã tính năng, nên sang bước 2.
2. Bước 2 khớp `windows: required` và dòng Python mới chứa `subprocess` ở `cay-T/ops/don_rac_test.py:1625`. Phân loại `required`, dừng ở bước 2.
3. Trạng thái đo là **MIỄN / `not_run`** theo quyết định chủ kho ghi trong hồ sơ. M3(a) chưa có cặp nền và ứng viên cùng máy. Vì vậy không có tập ID để so ở (b) và không có ca đỏ để trình theo (c). Neo miễn đo, CI Windows, `full_mutant_audit` và CI hậu merge vào đúng H khi có H đã được approve. Lịch trên ASUS và DESKTOP cùng việc chạy `may --ap-dung` thật vẫn theo ràng buộc vận hành của đặc tả.

## NGOÀI RANH GIỚI

- Gốc quét chồng nhau, checkout nằm trong thư mục thường đủ điều kiện gỡ, trong worktree cha, hoặc trong gói sao lưu cũ, chuyển #2133. Các đường gỡ cha đi theo `shutil.rmtree` ở `909–910,957` hoặc thao tác lên cây cha. CHỜ ĐIỀU PHỐI ĐO · So checkout chờ lồng với checkout đồng cấp và xem cả gitdir quản trị.
- Đường dẫn có LF, tên có byte ngoài UTF-8 hoặc tên gốc/nhánh kết thúc bằng khoảng trắng, chuyển #2133. `700–705` đọc porcelain theo dòng, `515` cắt ký tự trắng ở biên mục giữ. CHỜ ĐIỀU PHỐI ĐO · Kiểm đọc đăng ký và so khớp danh sách giữ với các tên đó và một tên thông dụng.
- Đường phụ thuộc cố định giữa các kho, dời worktree bằng tay, thời gian đổi tên hơn 24 giờ, hai lượt dọn đồng thời, đồng hồ nhảy và sửa cây từ tác nhân khác lúc lệnh chạy, chuyển #2133 theo phạm vi chủ kho. San7 có bố trí `doi-cho-wt` với đăng ký còn đường cũ và lượt dừng rc 3.
- CHỜ ĐIỀU PHỐI ĐO · Trong bố trí hiếm mà Git dời được thư mục nhưng lỗi ghi lại đăng ký worktree, đo lại đường Git quản trị, biên nhận và prune. San7 đo đối chứng dời tay trước khi chạy.

## GHI NHẬN

`QUYET-DINH.md` và lời duyệt trong `ISSUE-2165.md` khớp ranh giới nghiệm thu và hướng làm. Theo ADR-0067 và ADR-0070 D8, thay đổi nằm ở thao tác dọn cục bộ, các chốt D8 vẫn đứng tại điểm gỡ. Diff không thêm thao tác E4/E5, cơ chế quyền, thay đổi cổng hay thay đổi ref/tag máy chủ. Phê duyệt băm đặc tả, lease, merge và neo miễn theo H là những mốc riêng do hồ sơ thẩm quyền quyết định. Phiên này xét đặc tả tại chỗ và dùng T mẫu.

Các ca Python dùng `TMPDIR` của sandbox. A1 dùng môi trường sạch theo đặc tả nên `mktemp` của A1 dùng vị trí tạm mặc định. Cả ba checkout Git được kiểm tra sạch sau phép đo. Bản ghi Q5 chỉ liệt kê hai lớp đang có finding theo lược đồ. Bảng lớp ở trên giữ toàn bộ dấu vết kế thừa.
