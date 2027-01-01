verdict: changes_requested
reviewed_sha: daf2369f5e04c78956bde1f2dd5491c24d02be56
spec_sha256: 936cf63c4f75ae56886f1bdbe19015c89bb2d2fd103b9671bb042a9a0d21c8b3

# Review đặc tả wp2244-p2c r3, lượt 3

Codex, họ GPT, shell cục bộ qua API, đối chiếu offline. HEAD và SHA-256 đặc tả khớp trước khi đọc bản vá. A1 dựng đúng cây mẫu T và báo DO khi thay T bằng B. Diff đúng hai tệp, +230/−29. Ruff F và diff --check đều rc 0.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng |
|---|---|---|
| F03 | **ĐÃ VÁ THẬT** | R3 dòng 221 và 229 phân biệt lỗi do chính P3 gặp với lỗi ở phép tuổi. Bọc 145–153, 238–250 và lõi 917–926, 947–975 xác nhận trật tự đó. P3 bắt lỗi liệt kê/stat ở bọc 60–69 rồi ném `Giu` ở 231–234. g đạt cả hai nhánh lỗi giả lập. Lỗi tuổi ở thư mục thường hoặc checkout tới hạn lên main như B. |
| F05 | **ĐÃ VÁ THẬT** | f 3104–3106 đòi rc 0 và đúng hai mục, gồm `zz-packet-7` có dấu hợp lệ xếp cuối. Harness 306–310 đọc biên nhận rồi kiểm rc. h 3160–3165 đo mode trước/sau chmod và diff, 3184–3186 kiểm mode sau từng lượt, có điều kiện Windows. Cả hai ca tự chạy đều rc 0. |

F01 giữ trạng thái đóng. Lõi 886–889 chỉ xác thực cây Git một lần và 924–939 gọi chốt trước nhánh khô và sao lưu/gỡ. F02 giữ trạng thái đóng đối với việc đi qua đích junction/symlink. g 3116–3139 có đích chứa marker, một đối chứng thư mục thật và junction giả. F06 dưới đây là biến thể khác cùng lớp P3, tại chính gốc. F04 giữ trạng thái đóng. Bọc 234 và 243 escape tên con trong ghi chú, f 3087, 3093–3106 đọc lại biên nhận thật với tên byte lạ và LF.

## FINDING

### F06 · P2 · `pham-vi-chot-giu-thu-muc` · Ranh giới (2), (3)

P3 miễn mọi tên khớp `.git` ở tầng gốc, kể cả tên không phải metadata của chính ứng viên. Đặc tả dòng 221 đòi giữ khi ở bất kỳ tầng nào có tên `.git` không phải của chính nó, so không phân biệt hoa thường. Bọc 62–63 đổi tên thành chữ thường rồi kiểm `thu != goc`; phép duyệt không phân biệt loại ứng viên hay mục metadata thực. Lõi 755–756 phân loại theo `(p / ".git").exists()`, còn 245–250 của bọc gọi cùng phép duyệt cho thư mục thường.

Trên hệ tệp phân biệt hoa thường, đặt một thư mục `.GIT` ngay trong ứng viên thường có dấu Issue đã đóng, mọi tệp đã cũ. Lõi nhận ứng viên là thư mục thường, P3 bỏ tên `.GIT` ở tầng đầu. Nếu không có marker khác, lượt khô ghi `se_lam`; lượt áp dụng H16 có thể sao lưu rồi gỡ ứng viên cùng marker. Clone hoặc worktree có `.git` hợp lệ và một mục `.GIT` riêng cùng tầng cũng bỏ qua marker thứ hai. Với thư mục thường có symlink `.git` treo ở gốc, phép `exists()` trả false, P3 bỏ tên và không theo link, còn lõi 561–566 loại chính mục ấy khỏi cả sao lưu và đối chiếu H16. Lượt áp dụng có thể gỡ luôn entry mà không có trong gói. Các biến thể áp dụng cả khi chạy đúng packet; bộ lọc đứng trước P3.

**Câu đúng với T:** Phép nhận marker khớp `.git` không phân biệt hoa thường ở các tầng dưới gốc và bỏ qua mọi tên khớp ở tầng gốc. **Vá theo lớp:** xác định entry metadata riêng từ loại ứng viên đã được lõi xác thực. Chỉ miễn entry đó, cho cả dạng thư mục và Gitfile, rồi đối chiếu tên của mọi entry khác theo cùng quy tắc ở mọi tầng. Đo thư mục thường có `.GIT` hoặc symlink `.git` treo tại gốc, clone có tên khác chỉ về chữ hoa cùng tầng với metadata thật, và clone/worktree sạch chỉ có metadata của chính nó. Các bố trí chưa chạy ghi trong Bảng săn.

### F07 · P2 · `doi-so-git-mo-ho-giua-ref-va-duong-dan` · Ranh giới (2), (3)

P2 không so được một clone sạch có tệp theo dõi tên `HEAD` ngay ở gốc. Đặc tả dòng 215–220 mô tả phép đối chiếu index trên clone/worktree đủ điều kiện. Bọc 224 đặt đối số cuối của cả hai diff là `HEAD` mà thiếu dấu phân cách `--`. Git coi chuỗi đó vừa là ref vừa là tên tệp. Bọc 212–215 chuyển rc 128 thành `Dung(3)`, và lõi 1106–1117 dừng lượt. Đây là lỗi tạo đối số trên đầu vào hợp lệ, xảy ra cả lượt khô lẫn áp dụng. Bộc lộ ở clone sạch tới hạn vì B có status rỗng và không gọi sao lưu hay diff ở lõi 924–939; T luôn gọi P2 và làm các ứng viên sau phải chờ. Cơ chế tương tự với worktree hợp lệ, sau lọc packet nếu có.

Tôi chạy chính lệnh diff của bọc ở chế độ chỉ đọc, dùng thư mục metadata có sẵn của T làm worktree để Git gặp đồng thời tệp và ref `HEAD`. Git 2.43.0 trả 128 với `both revision and filename`, thêm `--` trả 0. `rev-parse HEAD` trên cùng mẫu trả 0. Đây là phép đo bộ phân tích đối số. Bố trí clone/worktree đầy đủ chưa chạy.

**Câu đúng với T:** Hai phép diff dừng với lỗi đối số khi gốc checkout có tệp `HEAD`, kể cả lúc index và worktree sạch. **Vá theo lớp:** phân tách rõ revision và pathspec ở cả hai lần diff P2 qua tuple chung. Quét các nơi cùng cách gọi trong đường sao lưu. Bọc 160 và lõi 649 gọi diff tạo bản vá cũng thiếu dấu phân cách, nhưng giới hạn đó đã có ở B trên đường cây bẩn. Đối chứng nên có clone sạch và worktree bẩn mang tệp `HEAD`, với một ứng viên hợp lệ đứng sau để xác nhận lượt đi hết.

## BẢNG LỚP

| Lớp | Số lần sau lượt 2 → lượt 3, kể cả kế thừa | Kết quả và phạm vi đã quét |
|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | 3 → 4 | F06 P2 mở. P1, P3, tên ở gốc và dưới gốc, marker của link/junction, loại ứng viên và metadata riêng. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan` | 0 → 1 | F07 P2 mở. Hai lần so P2, đường gỡ clone/worktree và diff cùng dạng ở nhánh sao lưu cũ. |
| `ban-sao-luu-khong-phuc-hoi-du` | 3 → 3 | F01 đóng. P2, lúc chốt, index thật/tạm, cờ, gitlink, đổi tên và stage. |
| `chay-kho-khong-co-bien-ghi-ro` | 3 → 3 | F04 đóng. JSON khô/áp dụng, tên byte lạ, LF và đường lỗi. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 4 → 4 | F03 đóng. Lỗi tuổi, P3, Git và index tạm sau lọc packet. |
| `nghiem-thu-khong-phu-tung-chot` | 3 → 3 | F05 đóng. Hoàn tất lượt packet, mode và đối chứng, P4/A2. |
| `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `neo-commit-bi-xoa-cung-clone` | 2 → 2 mỗi lớp | Không mở. Đọc phạm vi gỡ và chốt nguồn chung, neo ref trước P2/P3, đối chiếu ca a, d, g. |
| `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai` | 2 → 2 mỗi lớp | Không mở. Đọc E4/E5, scope packet và đường gương/REST ở ca c. |
| `dem-lop-ke-thua`, `lich-so-ban-chep-khong-chinh-xac`, `so-dem-thay-doi-bang-ca` | 0 → 0 mỗi lớp | Không mở. Đếm lịch sử lớp, đối chiếu số liệu có sẵn và đăng ký ca thực tế. |

## BẢNG SĂN

| Hướng | Bằng chứng tự đọc hoặc đo | Bố trí chưa đo |
|---|---|---|
| 1. Đóng băng và nhầm cây | A1 áp bản vá lên index của bản sao B, đối chiếu toàn cây và mode/blob hai tệp. T cho DAT, thay bằng B cho DO. Diff bọc đầy đủ OID trùng khối nhúng và `khac-boc.diff`. Hai patch r2/r3 có cùng phần bọc. | **CHỜ ĐIỀU PHỐI ĐO** B thay thế nếu dùng master mới. Kiểm cả ba blob ở dòng 44 và 53–56. |
| 2. P1 và lỗi lõi | Bọc 254–273 xét link, nguồn chung rồi phần sót. B 186–219 chỉ dùng `a.hong` để quyết định nhánh phần sót cũ. Lõi 762–789 vẫn theo dõi lỗi đọc và giữ ứng viên tới hạn/thư mục thường đứng sau. b/e đạt trên T và đỏ trên bọc B. | **CHỜ ĐIỀU PHỐI ĐO** phần sót thật trước/sau ứng viên hỏng, phần sót đồng thời vướng nguồn chung và tên phần sót chứa dấu chờ bị lõi xử lý trước khi giao bọc. |
| 3. Đổi tên và gỡ trực tiếp | Lõi 774, 782, 886–889, 924–939 dùng `p_goc` để định lượt. Nhánh đổi tên giữ nguyên luồng cũ. P3 rồi P2 chạy sau chốt gốc, trước khi tách khô/áp dụng, sao lưu, `git worktree remove --force` hay gỡ clone. f đi qua worktree có Gitfile; h đo clone tới hạn. Worktree đã đăng ký xét trước nhóm clone/thư mục thường ở 741–756. P3 của cha nhìn cây còn lại sau các bước đã thực hiện. | **CHỜ ĐIỀU PHỐI ĐO** tên quá hạn với lỗi tạm `rev-parse --show-toplevel` và lần sau thành công, kèm mẫu đổi tên chưa tới hạn mang cờ và marker lồng. |
| 4. Tên lồng và loại entry | Bọc 54–69 xét tên trước khi stat, bỏ traverse ở symlink/junction và đọc cả thư mục metadata thật. f và g đạt. Kho trần có ngoại lệ đã khai. Ở tầng đầu, biến thể F06 không cùng hành vi với marker ở tầng dưới. | **CHỜ ĐIỀU PHỐI ĐO** cả ba biến thể F06 ở khô/áp dụng và các đối chứng metadata riêng. Thêm link/junction tự mang tên marker, junction Windows trỏ ra ngoài hoặc về tổ tiên và kho trần trùng tên cần giữ. |
| 5. Index, sparse và sao lưu | Bọc 210–229 gom cờ `ls-files -v -z` và gitlink mode 160000, so hai tập tên NUL cùng `--no-renames` để tệp đổi tên không thành chênh lệch giả. Index phụ dựng từ HEAD, tắt fsmonitor và sparse checkout ở index phụ. Cặp diff vẫn dùng quy tắc nội dung của kho, gồm EOL/filter/filemode theo cấu hình. Lọc `S/s` khi lstat trả ENOENT/ENOTDIR; lỗi khác giữ nếu tên thuộc tập che. Không ghi index thật qua lệnh P2. h đạt mẫu mốc giờ, cờ, gitlink, add, rename và skip vắng thủ công. | **CHỜ ĐIỀU PHỐI ĐO** cone sparse-checkout có sparse-index thật, tên ở thư mục sparse hiện lại và tên vắng, cờ kép, split index, Git fsmonitor, symlink thay thư mục cha và kiểm byte index trước/sau ở clone và worktree. Mẫu h `mot-phan` tự gắn cờ trên một tệp. |
| 6. Thứ tự và lỗi theo packet | Lõi 892–900 và 947–970 lọc packet trước chốt mới; dấu không hợp lệ được xử trước bộ lọc. Bọc 245–250 dùng `finally` trả hook tuổi về chỗ cũ. `Giu` từ P2/P3 vượt qua thân lõi, tới bọc 267–270 tạo mục giữ. P3 bắt OSError từ scandir/stat và giữ riêng. P2 Git rc khác 0 thành `Dung(3)`; lỗi khởi chạy, tạo hoặc dọn index tạm đi tới main, thường rc 3. Cả hai chế độ đều dừng trước sao lưu/gỡ mục đang xét trong đường lỗi P2, có thể để biên nhận dở dang nếu đã có mục. Git lỗi trước lọc hoặc `D8.cho_xoa` trước lọc vốn có ở B. | **CHỜ ĐIỀU PHỐI ĐO** mở/stat lỗi tại P3 sau khi tuổi đã qua và lỗi ngay tại phép tuổi, thử cùng ứng viên đúng/sai packet, có mục đứng sau. Tiêm lỗi vào các lệnh index và bước tạm, cả khô/áp dụng. |
| 7. Biên nhận và tên lạ | Bọc 234, 243 escape tên con; 270 cắt ghi chú ở 300 ký tự. f đọc JSON khô/áp dụng với tên chứa byte lỗi UTF-8 và LF, giết mutant bỏ repr. Lõi 1106–1128 phân biệt biên nhận đầy đủ và dở dang, đầu ra tệp và stdout. | **CHỜ ĐIỀU PHỐI ĐO** tên tracked có byte lạ/tab/LF ở P2, stdout và biên cắt ghi chú với nhiều tên. |
| 8. Độ nhạy của ca | Tám ca đạt, 39/39 mutant đúng ID. f kiểm hành trình packet qua ứng viên cuối. h kiểm đổi và giữ mode, byte thay đổi trong mẫu mốc giờ và nội dung gói. Bảng ca bên dưới đối chiếu từng nhánh. | **CHỜ ĐIỀU PHỐI ĐO** mutant dừng có biên nhận sau mục `D8.dau` trong f và mutant bỏ chmod trong h, nếu cần số đo riêng cho hai sửa đổi r3. |
| 9. Đối số Git trùng tên tệp | F07. Đo hai dạng đối số trên cùng cây và đọc đường thoát `Dung(3)`. Bỏ qua sao lưu khi clone sạch là lý do B không gặp đường lỗi này. | **CHỜ ĐIỀU PHỐI ĐO** clone sạch, clone bẩn và worktree tới hạn có tệp `HEAD`, mục hợp lệ đứng sau và đối chứng cùng nội dung dưới tên thông thường. |
| 10. Số liệu máy, thẩm quyền và lớp | Phép cờ/gitlink 4 ASUS + 37 DESKTOP = 41. Phép index mới 4 + 21 = 25, cộng 9 sparse và 7 chưa đo = 41. So các bản ghi p2a và p2c với Q3/Q4. Sổ xét lại 2 đủ hai slug đang mở của lượt 2 và neo đúng SHA/hash r2. | **CHỜ ĐIỀU PHỐI ĐO** log máy thật, quét tên trên ASUS, index mới cho 9 + 7 clone và chứng từ của ứng viên T thật. |

### Đối chiếu ca P4

| Ca | Tín hiệu |
|---|---|
| b | Test 2934–2940 dựng thư mục hỏng và phần sót ở gốc xét sau, kiểm rc 3, đúng mã và byte `x`. Kiểm riêng mục lỗi và ứng viên sau được giữ. 2941–2947 đo chốt đích ngoài gốc và từ chối nạp khi thiếu tên. |
| e | 3035, 3046–3061 kiểm đúng mã và thư mục con rỗng `x` còn ở cả hai lượt. Nhánh gói thường và diff phục hồi byte mẫu, gói lệch giữ cây. 3062–3066 đo rename lỗi trước khi mất byte và gỡ thành công hết tên tạm. |
| f | 3074–3103 dựng và so ảnh bốn ứng viên gồm worktree chính mang Gitfile, hai cha có marker và clone lồng clone. Dấu vắng nhận D8.dau. 3104–3108 đo rc và đúng hai mục theo packet 7, rồi kiểm ba đối chứng trong lượt không lọc có kết quả gỡ và không còn tên cũ/tên tạm. Ảnh theo 2892–2894 loại `.git/index` và mode. |
| g | 3114–3139 gọi riêng P3, đo âm với metadata gốc và symlink tới kho ngoài. Bốn marker đặt riêng, mỗi lần đòi đúng đường. Junction giả đặt trên thư mục thực có marker phía dưới, lỗi mở và lỗi stat có kỳ vọng riêng. Ca này không chạy đường tuổi hay gỡ thật. |
| h | 3147–3178 dựng chín mẫu giữ và ba đối chứng. So status/diff, xác nhận byte mới trong biến thể mốc giờ và đổi mode thực sự ở hai mẫu POSIX. 3179–3188 kiểm mã/ảnh/mode sau từng lượt, không còn tên tạm ở các đối chứng sau áp dụng, rồi kiểm dấu tệp thêm và đổi tên trong diff.patch. |

## BẢNG ĐO

Linux x86_64, Python mặc định 3.13.18, Git 2.43.0, Ruff 0.17.8. Lượt đo dùng `TMPDIR=$PWD/tmp` và Python `-B`. A1 tự xóa biến môi trường qua `env -i`; hai clone scratch chia sẻ object ở `/tmp` khoảng 3,1 MiB mỗi cây. Scratch quan sát khi các ca đang chạy khoảng 23 MiB và còn khoảng 252 KiB sau khi chạy xong. Phần phát sinh nằm dưới 1 GB.

| Phép đo | Kết quả |
|---|---|
| Neo đặc tả và bản vá | HEAD và SHA-256 tệp/commit như đầu verdict; cây đặc tả `54aced061866d63d387feaac8e2401a82d4f98f3`. SHA-256 vá `cab0238246086446f7f4b446d5700076274040be253a36a072f71690630373bb`. |
| B và T | B `404dc4ee2d8ebdb91f35f0262a2e9011d89b7b90`, cây `401b10a807985bd726ac49a2d59934ea2da8c779`. T mẫu `61444721db01e1ce3e2a9bc556c52a4178e5729c`, cây `caf70231b9a71ad5780ff8040fbbf73a8adcc333`, con trực tiếp của B. Hai cặp blob mode 100644 đúng bảng. Blob lõi ở cả hai `2583802d1ca5891f94890b302071bc61483c93ee`. |
| A1 và đối chứng | `bash cay-kho/ops/specs/wp2244-p2c/a1.sh <cay-T> <B> <T> <noi-dung-r3.patch>` dùng đường dẫn tuyệt đối cho repo và vá. rc 0, `A1 DAT caf70231b9a71ad5780ff8040fbbf73a8adcc333`. Thay T bằng B: rc 0 theo thiết kế, `A1 DO: T co cay 401b10a807985bd726ac49a2d59934ea2da8c779, dung ra caf70231b9a71ad5780ff8040fbbf73a8adcc333`. |
| A2 · ca trên T | Trong `cay-T`, tám tiến trình song song `python3 -B ops/don_rac_test.py --mot-ca <ID đầy đủ>`. a, b, c, d, e, f, g, h đều rc 0. Lần gọi bằng tên rút gọn ban đầu trả usage rc 2, đã gọi lại bằng đúng ID đăng ký. |
| A2 · đối chứng B | `DON_RAC_BOC` đặt đường dẫn tuyệt đối tới `do-san/boc-B.py`, cmp blob B rc 0. b rc 3 phần sót sau lỗi; e rc 3 phần sót khô; f rc 3 worktree khô; g rc 4 vì B thiếu `ben_trong`; h rc 3 mẫu assume-unchanged khô. |
| A2 · mutant | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` trong `cay-T`: rc 0, `39 / 39`, không có `XAU`. Harness kiểm ca gốc đạt, neo duy nhất và rc 3 với `DO:<ID>:` đúng đích ở mutant. |
| P4 và mẫu số A3 | Đọc trực tiếp CA/DOT_BIEN/TU_KIEM hai cây: CA 125→128, thêm đúng f/g/h. DOT_BIEN 362→381, riêng `r2244_` 20→39: thêm 9 P2, 11 P3, 1 P1; bỏ hai tên dòng 231; chỉ đổi tuple `r2244_nuot_loi_thu_muc`. TU_KIEM 15→15, các tuple trùng nhau. |
| Kiểm rẻ, lớp và chọn bộ | Ruff F hai tệp rc 0, `All checks passed!`. `git diff --check B T` rc 0. Numstat bọc +77/−22, test +153/−7. Write set hai tệp và classifier trả `sensitive`. Selector chọn `ops/don_rac_test.py` vì diff chạm chính tệp. |
| Đối số Git P2 | Cùng Git 2.43.0, dùng `cay-T/.git` có sẵn làm worktree cho lệnh chỉ đọc. `diff --name-only -z --no-ext-diff --no-renames HEAD` rc 128, thêm `--` rc 0. |
| Chưa chạy | A3, selftest và CI Linux ứng viên thật `not_run` theo ADR-0072. Windows local, CI Windows, full mutant audit và CI hậu merge `not_run` theo miễn ở mốc kế hoạch. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp vì diff B..T sửa hai tệp mã `ops/`. Bước 2 khớp `windows: required` dòng 25 và có dòng sửa về `os.name`. Chốt **required**, dừng phân loại ở bước 2. Hàm phân loại trả `required`; M9 trả True.
2. M3(a) chưa có cặp Windows cùng máy, cùng ID và kết quả. Trạng thái `not_run` theo miễn đã giao. Vì (a) chưa đo, chưa xét (b)/(c). Miễn kiểm ở mốc ứng viên/merge cần neo theo SHA như dòng 46 và ADR-0060.
3. Bọc 29–31 dùng tiền tố `\\?\` cho đường ổ đĩa tuyệt đối, giữ nguyên chuỗi UNC đã bắt đầu bằng hai dấu gạch chéo ngược. P3 lấy đường con từ cùng chuỗi gốc. `ntpath.relpath` trên Linux trong CPython 3.11.18, 3.12.3 và 3.13.18 cho `tang\.git` ở cả mẫu ổ đĩa lẫn UNC extended cùng share. Đây là phép đo xử lý chuỗi. I/O đường dài Windows, nhất là UNC, chưa đo.
4. `os.walk` công khai trong phép tuổi dùng `islink` để bỏ symlink trên cả ba bản và có thể đi vào junction. P3 dùng stat không theo link và bỏ tag mount point. Với `rmtree`, 3.11 nhận mount-point tag, 3.12 dùng `entry.is_junction()`, 3.13 dùng chế độ nội bộ của walk không xuống junction. Bọc 34–47 chọn `onerror` ở 3.11 và `onexc` từ 3.12, callback nhận ba đối số. Worktree đi qua Git riêng ở lõi 695. Phép junction g mô phỏng P3, không đo Git hoặc I/O Windows.

## NGOÀI RANH GIỚI

- G2 gốc mặc định thiếu `--goc-clone`, G3 đổi cờ read-only của inode dùng chung và G4 phần sót dọn gói sao lưu thuộc nợ #2133. Đường H17 ở lõi 1017–1036 và gốc clone nằm trong thư mục sao lưu thuộc ngoại lệ đã khai. `xoa_cay` không đổi từ B.
- Kho trần lồng sâu, thay đổi mà EOL/filter/filemode bỏ qua, thay đổi ở tệp không cờ mà diff index thật đã kể tên, và dữ liệu chỉ nằm trong index/reflog là các giới hạn đã khai hoặc có ở B. Phép tuổi có sẵn có thể đi vào junction hoặc báo lỗi trước P3. Lỗi đó giữ đường xử lý B như dòng 229. Đua với thao tác ngoài công cụ sau chốt thuộc giới hạn của B.
- Phần 2b, triển khai lịch ở phần 3 và khai phụ thuộc script bọc riêng nằm ngoài write set. Bảng chọn bộ xác nhận PR thay chính test sẽ chạy bộ này.

## GHI NHẬN

- Ranh giới để lại một đường mất dữ liệu trong thao tác Git bình thường. Khi sửa tệp, `git add`, rồi đưa byte trên đĩa về HEAD, bản stage có thể là bản duy nhất. Diff tới HEAD của cả hai index có thể rỗng trong khi status vẫn bẩn. Bọc 160–186 đi đường chỉ gói tệp chưa theo dõi, rồi lõi 935–939 có thể gỡ clone và object chứa blob đã stage. Đây là giới hạn dòng 224, có sẵn ở B. **CHỜ ĐIỀU PHỐI ĐO** với clone tới hạn có cả mẫu index-only và đối chứng còn byte sửa trên đĩa, kiểm khôi phục từ gói sau lượt áp dụng.
- `so-tach.yaml` ghi lời chủ kho thu hẹp xuống hai việc. ADR-0067 đặt việc xoá thật trên máy vào E4. ADR-0070 D8 quy định điều kiện dọn và đọc lại gói; D9 giới hạn miễn E4 ở luồng ref được khai. Thay đổi này không đổi thẩm quyền E5. Duyệt băm E4, lease và duyệt merge neo SHA là các mốc thẩm quyền trong đặc tả. Lượt offline dùng hồ sơ tại chỗ và lời giao về sổ lượt 2/miễn Windows; chưa đối chiếu được trạng thái nhận xét trên Issue hay lần neo miễn ở SHA ứng viên thật.
- ADR-0053 đúng một dòng neo. OID khai có tệp ADR (rc 0), cha đầu thiếu (rc 128), OID có trên first-parent của origin/master cục bộ và repo không shallow. Do chưa xác nhận ref vừa fetch, áp trần cũ 3 tệp/+300. Diff 2 tệp/+230 đạt cả hai trần.
- Q3 cho mang vào hai lần với lớp đạt ít nhất hai ở tiền nhiệm, tính cả lịch sử đã mang vào p2a. Ba verdict p2a và mục kế thừa r3 xác nhận số ở dòng 275 và 279; `dem-lop-ke-thua` chỉ có một lượt ở p2a nên vào 0. Lượt này đóng 2/2 finding còn mở của lượt 2 và mở F06 ở lớp đã có ba lần, đưa lớp đó lên lần 4. F07 là lần đầu của lớp đối số Git này trong packet. ADR-0069 Q4/Q6 đòi sổ mới neo `dac_ta/3` trước vòng tiếp theo. Không có lần xuất hiện thứ năm hay hai chuyển tiếp liên tiếp dưới 50%. Đã review đến revision thứ ba; nếu còn cần revision mới, áp Q3.
- Kiểm lại HEAD và tree của cả ba cây, `git status --porcelain --untracked-files=all --ignored` rỗng. Trình `kiem-verdict` kiểm bản ghi ở gốc và tại `KET_QUA` với bản ghi lượt 2, cả hai rc 0, `HỢP LỆ`. Hai bản JSON khớp từng byte.

KET_LUAN: changes_requested
