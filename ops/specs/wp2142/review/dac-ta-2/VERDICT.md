verdict: changes_requested
reviewed_sha: c30de82988febf21eef03f5a49d3f9e77855b116
spec_sha256: 42cf8b3c87a008ff773e802ebf9ca967b9fccfb25df38bb1fff98e48b8117b69

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo trên T |
|---|---|---|
| F01 | **VÁ HỜ** | `m18a` rc 0, xác nhận tên của cả clone và worktree lấy mốc riêng sau khi đo D8, qua đối chứng chèn 1,1 giây trước từng ứng viên. `m18c` rc 0 tại biên 14 ngày 10 phút tính từ tên. Phép đối chiếu `ten_cho` với hai lệnh đổi tên cho thấy chưa có mốc hoàn tất hoặc giới hạn thời gian đổi tên. |
| F02 | **ĐÃ VÁ THẬT** | `m18d` rc 0, xác nhận clone gitdir tách mặc định bị gỡ cây làm việc và gitdir tách còn `HEAD`, clone ghim `core.worktree` vào đường cũ được giữ. `m18e` và `m14f` rc 0 với worktree liên kết đi qua chốt nhận dạng và được gỡ bằng Git. G4 và *Giới hạn* mô tả hai trường hợp clone đã đo. |
| F03 | **ĐÃ VÁ THẬT** | `m18g` rc 0. Ba worktree thiếu `.git` với tên còn hạn, hỏng và đủ hạn có biên nhận tương ứng, còn đăng ký và còn dữ liệu staged khi phục hồi gitfile. Ca cũng kiểm prune hoạt động trở lại khi bỏ điều kiện giữ. `m18a` rc 0 với worktree vừa đổi tên có reflog và ref riêng còn đọc được. |
| F04 | **ĐÃ VÁ THẬT** | `m18f` rc 0 với đường gốc của clone và worktree, đường chờ của clone, danh sách lỗi đọc và packet khác. `m18d` rc 0 với các chốt neo, tuổi và dung lượng. G5 ghi điều kiện phải tới chốt danh sách giữ. *Giới hạn* ghi có thể dùng `--giu` ngay, và đủ hạn chỉ bắt đầu xét lại. |

## FINDING

### F01 · P2 · `moc-cho-tinh-tu-doi-ten` · Hạn vẫn tính từ trước khi đổi tên hoàn tất

G1 và `pham_vi_e` cam kết ít nhất 14 ngày kể từ khi đổi tên xong. `ten_cho` lấy UTC và bỏ phần lẻ giây ở `cay-T/ops/don_rac.py:652–654`. Sau đó mã kiểm đích và chạy `os.rename` hoặc `git worktree move` ở dòng 850–861. Chốt ở dòng 706 và 657–668 dùng mốc trong tên cộng 14 ngày 10 phút. Phần đệm có tác dụng khi thao tác hoàn tất trong khoảng được bù. Cả hai nhánh đều thiếu cận trên cho khoảng từ lúc lấy mốc đến lúc thao tác hoàn tất.

Với một clone hoặc linked worktree đủ D8 trên ổ lưu trữ chậm, giả sử tên ghi `12:00:00Z` và đổi tên thành công lúc `12:11:00Z`. Lượt sau bắt đầu lúc `12:10:00Z` sau 14 ngày đã cho qua chốt tuổi. Nếu gỡ ngay sau khi đo lại D8, cây và dữ liệu chỉ còn trong gitdir có thể bị gỡ sớm gần một phút. Tình huống chỉ cần độ trễ ở thao tác I/O hoặc khi chờ tiến trình Git kết thúc. Phần lẻ giây cũng làm cửa sổ bảo đảm ngắn hơn phần đệm danh nghĩa. `m18a` đo độ trễ **trước khi lấy mốc**. `m18c` đo tên dựng sẵn, còn `m18e` lùi tên sau lần đổi thật.

Vá cả hai đường bằng mốc lưu sau khi thao tác đổi tên hoàn tất, hoặc bằng một cận trên bảo thủ có kiểm chứng. Giữ ứng viên nếu không xác nhận được mốc. Đồng bộ G1–G4, `pham_vi_e` và A2 với mốc này.

CHỜ ĐIỀU PHỐI ĐO · Chèn độ trễ sau khi sinh tên và trước khi thao tác hoàn tất cho cả clone lẫn worktree, gồm phần lẻ giây, rồi đối chiếu lượt sát trước hạn và lượt đúng hạn tính từ thao tác đã hoàn tất.

### F05 · P2 · `mo-ta-tu-choi-doi-ten-va-go-worktree` · Lời khai từ chối worktree có submodule bao trùm cả lượt gỡ

*Giới hạn đã biết* nói worktree có submodule đã khởi tạo bị Git từ chối và trả `loi`/4 mà không ghi đó là lượt đổi tên. G2 gọi `git worktree move` không `--force`. G4 gọi `git worktree remove --force` khi đủ hạn, như B. Hai lệnh dùng cùng nhánh dispatch ở `cay-T/ops/don_rac.py:850–865` nhưng có điều kiện từ chối khác nhau. `m18b` tự chạy rc 0 cho trường hợp khoá và submodule ở lượt **đổi tên**. Bố trí `submodule-wt` trong `do-san/san7.log:9,59` dùng worktree có submodule đã khởi tạo theo `san7_wp2141.py:14–24`. B trước #2161 gỡ bằng `remove --force`, rc 0, còn T báo `loi/D8.doi_ten`, rc 4 khi gọi `move`. B chuẩn #2161 và T đủ hạn dùng cùng lệnh gỡ với phép đối chứng này.

Ví dụ, worktree có gitlink trỏ đến commit đã đẩy và chưa init submodule trong lượt đổi tên. Người dùng init submodule trong thư mục chờ rồi để toàn bộ checkout quá 24 giờ. Khi đủ hạn và đạt D8, một submodule đã init với trạng thái sạch có thể bị gỡ cùng checkout. Người dùng dựa vào lời từ chối chung có thể để mất worktree mà họ tưởng được giữ. Hướng dẫn đổi lại tên cũng cần nêu Git vẫn áp điều kiện của `move`, nên việc init trong lúc chờ có thể cản đổi tên về. Worktree khoá là đối chứng riêng vì lệnh gỡ chỉ có một cờ `--force`. Lỗi tên đích quá dài thuộc lượt tạo tên chờ, còn lỗi quyền hay khoá đường cần gắn với thao tác phát sinh lỗi.

Vá lời khai theo từng thao tác ở *Giới hạn*, G2 và G4. Ghi rõ điều kiện từ chối của `move` khi đổi sang tên chờ và khi đổi lại tên, cùng điều kiện của `remove --force` sau hạn. Bổ sung đối chứng khoá và submodule sau khi worktree đã vào chờ.

CHỜ ĐIỀU PHỐI ĐO · Đổi tên worktree khi submodule chưa init, init trong lúc chờ, để checkout đủ tuổi rồi đo biên nhận lượt đủ hạn và khả năng đổi lại tên, với hai đối chứng không init và khoá worktree trong lúc chờ.

## BẢNG LỚP

| class_slug | Lượt 2 | Số xuất hiện trước → sau | Phép kiểm đóng |
|---|---|---:|---|
| `moc-cho-tinh-tu-doi-ten` | F01 · P2 · mở | 1 → 2 | Mốc hoàn tất và biên 14 ngày qua hai lượt, cả hai loại ứng viên. |
| `nhan-dang-cay-git-cho-xoa` | F02 · đóng | 1 → 1 | `m18d`, `m18e` và `m14f` cho gitdir tách mặc định, gitdir ghim và worktree liên kết. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F03 · đóng | 3 → 3 | `m18g` kiểm lại index ở ba trạng thái tên và xác nhận prune trở lại. |
| `mo-ta-dieu-kien-giu-sau-cho` | F04 · đóng | 1 → 1 | `m18f` và `m18d` đối chiếu thứ tự chốt và cách dùng danh sách giữ. |
| `mo-ta-tu-choi-doi-ten-va-go-worktree` | F05 · P2 · mở | 0 → 1 | Phân biệt điều kiện từ chối của `move` và `remove --force`, kể cả khi người dùng init submodule trong lúc chờ. |
| `pham-vi-chot-giu-thu-muc`, `kho-muon-doi-tuong-khong-duoc-giu`, `khoi-phuc-ten-tam-khi-do-kho-muon` | Kế thừa | 2 → 2 mỗi lớp | Đường dò phụ thuộc của wp2134 đã được bỏ theo quyết định chủ kho. |
| `nghiem-thu-khong-phu-tung-chot`, `ban-sao-luu-khong-phuc-hoi-du`, `neo-commit-bi-xoa-cung-clone` | Kế thừa | 2 → 2 mỗi lớp | Kiểm A1 âm, nối kiểm D8 với readback và phân biệt dữ liệu chỉ trong gitdir khi qua hạn. |
| `xoa-tac-dong-dich-lien-ket`, `mo-ta-pham-vi-bo-kiem-trong-issue`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro` | Kế thừa | 2 → 2 mỗi lớp | Đối chiếu symlink, điểm vào gọi thẳng, giả lập trong ca kiểm, Windows và biên nhận chạy khô. |

Đối chiếu bảng lớp của wp2134 lượt 3 và ba JSON cùng loại. Tập 13 lớp khớp đặc tả, gồm bốn lớp ở mốc 5, hai ở mốc 3 và bảy ở mốc 2 khi wp2134 dừng. Tất cả mang sang wp2142 ở mốc 2 theo Q3. `so-xet-lai-1.yaml` neo lần xuất hiện thứ ba của lớp F03 vào lượt 1. Lượt 2 có 0 P0, 0 P1, 2 P2 và 0 P3 mở. Ba trong bốn lớp mở lượt trước đã đóng, tỷ lệ 3/4. Không lớp nào xuất hiện lần thứ ba trở lên ở lượt này. Bản ghi JSON chỉ gồm các lớp có finding hiện tại và các lớp mở lượt liền trước theo Q5.

## ĐỐI CHIẾU G1–G7 VÀ GIỚI HẠN

| Mục | Kết quả đối chiếu mã |
|---|---|
| G1 | Hằng số 14 ngày 10 phút, regex ASCII và `\\Z`, tách ở dấu đầu, ba gốc rỗng/chấm, ngày lỗi và mốc tương lai khớp `652–668`. Mốc bằng giờ lượt hợp lệ. Đúng biên là đủ theo tên. Cam kết tính từ khi đổi tên xong thuộc F01. |
| G2 | `681–721,843–867` lọc đúng worktree và clone, tách symlink cấp đỉnh, ghi đúng trạng thái khô và thật. `lexists` cản đích tồn tại, kể cả symlink gãy. Dùng `move` không force hoặc `os.rename`, chưa sao lưu, bắt `OSError` theo mục. Ghi chú lỗi Git cắt sau `strip()`. |
| G3 | Tên `hong` / `cho` được xử lý trước nhánh thường và trước lọc packet. Biên nhận lần lượt ghi `khong_do_duoc` và `giu`, cả hai có `D8.cho_xoa` và không đo Git trên ứng viên. `wt` bảo vệ nhánh gắn. Chốt prune bỏ lượt nếu đường worktree đã đăng ký có dấu chờ và thiếu `.git`, kể cả tên đủ hạn hoặc hỏng. |
| G4 | `cay_git_dung` kiểm sự tồn tại của `.git`, mã Git, đầu ra và top-level. Mục tên đủ hạn thiếu `.git` vẫn qua chốt này. Sau lọc packet và chốt app là danh sách giữ, chốt worktree của clone, nhiều packet, neo máy chủ, tuổi, kích thước và trạng thái bẩn. Mã chạy khô, sao lưu, lệnh gỡ và bắt lỗi khớp `805–867`. |
| G5 | `726–731,805–825` so đường chờ, đường gốc, các tên nhánh và SHA HEAD khi tới danh sách giữ. Ghi `giu/D8.giu` khi khớp và `khong_do_duoc/D8.giu` nếu lỗi đọc. |
| G6 | Đúng bảy ID m18 và đúng 36 đột biến `cho_*`. Tập tên trong A2 trùng `DOT_BIEN` và log. A2 chưa đo mốc hoàn tất và đối chứng submodule sau khi đã đổi tên. |
| G7 | Tám ca chạy khô đổi kỳ vọng sang `se_lam/D8.doi_ten`. Ba ca m14 dùng tên quá hạn, `m14f` cho worktree đi qua `git worktree move`. Cả 11 ca nền chạy lại đều rc 0. |
| Giới hạn | D8 và bản dựng lại vẫn quyết định gỡ sau hạn. Gói 90 ngày chứa dữ liệu làm việc có thể đọc lại, ngoại trừ dữ liệu chỉ nằm trong metadata Git. Việc dời clone có thể làm gãy đường cố định của kho mượn ngay tại lượt đầu. Gitdir tách và worktree mất đường gitfile đã được đối chiếu ở F02–F03. Thư mục thường không dấu chờ và backup cũ đi nhánh riêng. Tên người dùng đặt qua cùng parser. Thời hạn tuyệt đối và phạm vi Git từ chối được xử lý ở F01/F05. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và kết quả |
|---|---|
| Mốc sinh tên và cửa sổ đủ hạn | `652–668,706,850–861`, `m18a/m18c/m18e` tự chạy xanh. Truy từ biên thời gian đến lúc đổi tên hoàn tất cho F01. |
| Đích tồn tại, lỗi quyền và trả tên | `m18b` tự chạy xanh với thư mục đích rỗng, symlink gãy, lỗi quyền giả lập và đổi tên lại. `m18a` đổi worktree cùng clone trở lại và đọc được dữ liệu. |
| Phân loại worktree có submodule | So hai lệnh ở `856–859` và bố trí `submodule-wt` của hai phía san7 với `m18b`. Log trực tiếp chỉ đo lượt đầu. F05 nêu lượt đủ hạn cần đo thêm. |
| Gitfile và nhận dạng top-level | `m18d` tự chạy xanh với thiếu/hỏng `.git`, bare và hai cấu hình gitdir tách. `m14f/m18e` tự chạy xanh với worktree liên kết thật. |
| Vòng đời metadata quản trị và nhánh | `m18a/m18g` tự chạy xanh cho reflog, ref riêng, stash, index và nhánh gắn. `m18g` có ba biến thể mất gitfile và đối chứng prune. `doi-cho-wt` trong san7 dừng rc 3 trước prune do đăng ký còn tên thường cũ. |
| Đo lại dữ liệu đổi trong lúc chờ | `m18d` tự chạy xanh với commit chưa neo, tệp vừa sửa và ignored quá ngưỡng. `m18f` kiểm packet khác, clone lẫn nhánh, đường gốc/chờ và danh sách giữ lỗi đọc. |
| Sao lưu, đọc lại và chọn lệnh gỡ | `m18e/m14/m14c/m14f` tự chạy xanh. Đọc lại diff và tar trước gỡ ở `604–634`. Ca kiểm chứa tệp sửa lúc chờ, trường hợp readback lệch, đường `go_clone` riêng và vòng đời 90 ngày. |
| Cây lồng và dữ liệu chỉ trong Git | `m18a` tự chạy xanh với kho con và submodule có commit chưa đẩy. San7 ghi 35 đổi tên và 0 biên nhận gỡ ở T lượt đầu. Cột `mat` theo `san7_wp2141.py:1–3,69–75` chỉ dò dấu trong gói sao lưu. |
| Xoá theo thư mục cha và gốc sao lưu | `695–705,890–910,937–954` cho thấy đường thư mục thường và backup cũ chạy riêng. `m18g` kiểm thư mục thường đứng riêng. Bố trí chồng lấn nêu ở *Ngoài ranh giới*. |
| Phạm vi chạy khô và phép đăng ký | `m18a/k03` tự chạy xanh, kiểm ảnh chụp trạng thái đĩa và biên nhận. `ci1` dùng Python tuyệt đối, PATH không có Git, rc 0. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Commit và băm đặc tả | HEAD đúng `c30de82988febf21eef03f5a49d3f9e77855b116`. SHA-256 của tệp làm việc và blob HEAD đều đúng `42cf8b3c87a008ff773e802ebf9ca967b9fccfb25df38bb1fff98e48b8117b69`. |
| B/T và bản vá | B `1f9b97d1c87dc2db53c1c3f6824d27cb1a6f83ad` là ứng viên #2161. T mẫu `d4172cf663d5fad7c7b58fff20a9731b97d93c50` có cha là B. Băm vá `a2ba50002ba7439e9af912d8ba4a53712073427ca8d190cad6939dd00c48959f`. |
| A1 dương và âm, tự chạy | Cùng `bash a1.sh` với đường dẫn tuyệt đối, T báo `A1 DAT 2562f80aea4bed234416ef6b235ec18cc18d5d9f`. Thế B vào vị trí T báo `A1 DO` với cây `7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d`. Đọc kết quả theo stdout của A1. Cả hai khớp `do-san/a1.log`. |
| A2 ca tập trung, tự chạy | Dùng `python3 -B ops/don_rac_test.py --mot-ca` trên T, song song. `m18a–g` và `m12/m12c/m12d/m12e/m12h/m12i/m12l/m14/m14c/m14f/k03` đều rc 0. `ci1_mau_dang_ky_duong_va_am` chạy riêng với `PATH=/khong-co`, rc 0. |
| A2 đột biến nhắm đích | `do-san/dot-bien.log` có 58 `GIET`, gồm đúng 36 tên `cho_*` của A2 và 22 `chi_doc_*`. Đối chiếu tĩnh tất cả neo đột biến và ID ca trong B/T, mỗi neo khớp đúng một lần. |
| A2 kiểm tĩnh, tự chạy | `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` đạt ở 0.17.8, đúng bản CI ghim. `git diff --check B T` rc 0. |
| Số liệu điều phối | `ca.log` có 106/106 lượt rc 0, 105 ID và thêm lượt ci1 không Git. `san7.log` có 49 bố trí mỗi phía. B trong log là master trước #2161, 32 biên nhận gỡ. T có 35 biên nhận đổi tên và 0 gỡ lượt đầu. |
| Kích thước | B có 98 ca, 268 đột biến chính, 7 tự kiểm. T có 105, 304 và 7. `git diff --numstat B T` cho mã +65/−11 và ca +366/−12. Hai tệp, +431/−23, đúng write set. |
| ADR-0053 | Một dòng khai OID `8ab100793df9831505f495543a74044b91c2c9ab`. Tệp ADR có ở OID (rc 0), vắng ở cha (rc 128). Kho đầy đủ lịch sử, OID nằm trên first-parent của `origin/master` snapshot `dca610b493d14eb56a55e90ce6ac8d00e0b03112`. Diff lọt trần 6 tệp/450 dòng nếu ref là bản vừa fetch. Phiên ngoại tuyến chỉ kiểm snapshot. Trước khi cấp lease phải xác minh ref vừa fetch, thiếu bằng chứng đó thì ADR áp trần 3/300 và 431 dòng vượt trần ấy. |
| A3 | `not_run`. ADR-0072 và A3 dành trọn bộ 105 ca, 304 đột biến chính, 7 tự kiểm cùng `scripts/tl.py --selftest` cho đúng H sau approve. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp vì đây là thay đổi tính năng trong hai tệp Python, không thuộc làn sổ sách M8.
2. Bước 2 khớp theo khai báo `windows: required` và dòng thêm `subprocess` trong `cay-T/ops/don_rac_test.py:1625`. Kết luận **`required`**, dừng phân loại tại bước 2.
3. Trạng thái đo là **MIỄN / chưa chạy** theo quyết định chủ kho được cung cấp và phần *Miễn trừ* của đặc tả. Chưa có cặp lượt M3(a), nên không có kết quả để so ở (b) hoặc trình chủ kho ở (c). Miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge cần được neo trên đúng H khi có H được approve. Các bài Linux dùng lỗi khoá giả lập. Đường dài, junction và đối sánh hoa/thường chưa đo trực tiếp. Lịch trên ASUS và DESKTOP tiếp tục theo điều kiện vận hành trong đặc tả.

## NGOÀI RANH GIỚI

- Chuyển #2133 các gốc quét trùng/lồng, checkout nằm trong một ứng viên cha hoặc vùng backup cũ, và worktree của kho khác bị quét qua gốc clone. Một mục cha đi nhánh `xu_ly_thuong` hoặc `xu_ly_sao_luu_cu` có thể tác động đến cây con dù cây con có tên chờ. CHỜ ĐIỀU PHỐI ĐO · Đối chiếu cây con và gitdir với một checkout đồng cấp, gồm worktree đăng ký nằm trong thư mục thường có marker và checkout lồng trong gốc clone thứ hai.
- Chuyển #2133 các đường dẫn có LF hoặc byte ngoài UTF-8, danh sách giữ có ký tự tách dòng/dấu cách cuối, và trường hợp người dùng tự sửa tên chờ hay di chuyển checkout khiến đăng ký còn tên thường cũ. Bằng chứng ở parser dòng `689–694`, `doc_giu:510–517`, và dòng `doi-cho-wt` hai phía san7. Việc chỉnh cây đồng thời và đồng hồ máy nhảy nằm ngoài phép đo đã chốt.
- Bộ bọc ngoài kho và CI Windows thuộc #1997. Khả năng chạy trực tiếp bộ test trên Windows thuộc #2101. Mất đường cố định ở kho mượn sau đổi tên và dữ liệu chỉ trong gitdir khi đã đủ điều kiện gỡ là các giới hạn đã được đặc tả ghi.

## GHI NHẬN

- Dùng ranh giới chủ kho duyệt ngày 29-12-2026 trong `QUYET-DINH.md` và đặc tả. Theo ADR-0067 và ADR-0070 D8/D11, diff của đường gọi thẳng không mở rộng phạm vi đích được gỡ hay thay đổi người có quyền. F01 giữ nguyên hướng đổi tên rồi chờ do chủ kho chọn và yêu cầu thực hiện đúng thời hạn. F05 sửa lời khai về lệnh Git. Việc duyệt băm, cấp lease, duyệt merge và neo miễn theo H theo phân công trong đặc tả.
- ADR-0069 Q2 tính trần lời gọi theo từng revision, còn đếm lớp xuyên revision. Hồ sơ có hai lần review đặc tả trên hai revision. Bản ghi lượt này không thay thế một mục sổ xét lại của lượt khác.
- Tự đo bằng Git 2.43.0, Python 3.13.18 trên Linux. Các ca tập trung dùng `TMPDIR=/dev/shm/r42-2/sb/tmp`. `env -i` trong A1 cấp sẵn làm `mktemp` dùng `/tmp` mặc định. Ba checkout sạch sau đo. Phép cần thêm đã ghi cho điều phối, A3 thuộc mốc sau approve.
