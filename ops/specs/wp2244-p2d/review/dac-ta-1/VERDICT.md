verdict: changes_requested
reviewed_sha: 533bc5efb65f35e65254c812570c1ef9030ee91e
spec_sha256: 6759282402e040d860502fd1886cf813051406827d48b0a3c201c1185f37995e

Đã khớp SHA của checkout, SHA-256 đặc tả và SHA của hai cây mẫu.

# Review đặc tả wp2244-p2d r1, lượt 1

OpenAI Codex, họ GPT, phiên reviewer độc lập qua API và shell Linux cục bộ. Phạm vi là đặc tả và bản vá đóng băng trên B/T mẫu. Các số dòng dưới đây thuộc T và đặc tả r1, trừ chỗ chỉ rõ B.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt đầu của wp2244-p2d. F06 của wp2244-p2c r3 đã được chữa cho cả ba bố trí được nêu trên hệ tệp phân biệt hoa thường. Bọc 54–69 và 237–254 xét `.GIT` riêng cạnh `.git`, `.GIT` ở gốc thư mục thường và symlink `.git` treo ở gốc thư mục thường. Ca f trên T đạt cả chạy khô lẫn áp dụng, còn ca f với bọc B đỏ ngay ở thư mục cha của worktree. Trên nền không phân biệt hoa thường, đường phân loại ứng viên và ca f còn vướng F01, F03. Ca i xác nhận mẫu trả bản trên đĩa về HEAD trong ghi nhận của p2c r4 được giữ trên T. Với bọc B, chính mẫu ấy ghi `se_lam`. Q5 ghi `doi_chieu: []` vì hai finding của gói trước thuộc chuỗi verdict khác.

## FINDING

### F01 · P2 · `pham-vi-chot-giu-thu-muc` · Phạm vi giữ còn lệch ở gốc và ở các ứng viên xét sau

Dòng 162 hứa thư mục thường có mục tên `.git` bất kể hoa thường ở gốc sẽ được giữ bằng `may.ben_trong`, và clone/worktree miễn metadata gốc của chính nó. Hai biến thể đầu nằm ở NTFS không phân biệt hoa thường.

- Thư mục thường có dấu hợp lệ, Issue đã đóng, đủ tuổi, chứa một thư mục rỗng tên `.GIT` ở ngay gốc. Lõi 755–756 dùng `(p / ".git").exists()`, nên giao ứng viên cho đường clone, dù marker không phải metadata Git. T không gọi hook ở bọc 249–254. Lõi 890 thử đọc HEAD. Khi không có kho tổ tiên, phép này lỗi và có thể làm các ứng viên sau mất lượt xoá; khi Git tìm được kho tổ tiên, ứng viên có thể nhận quyết định dựa trên HEAD và danh sách worktree của kho đó. Vế tương tự là tệp marker `.GIT` hỏng hoặc một liên kết lành tới nội dung không phải metadata. Một ứng viên đã mang tên chờ nhưng không phải checkout hợp lệ dừng ở lõi 887–889 với `D8.cho_xoa`. Cách phân loại đã có ở B, nhưng T nhận chữa chính hành vi đối với marker ở gốc, thuộc ranh giới (2), (3).
- Clone sạch hoặc worktree sạch có đúng metadata gốc nhưng entry được ghi tên `.GIT`, chẳng hạn sau đổi cách viết tên qua một tên trung gian. Các đường tra `.git` có thể vẫn xác thực đúng checkout trên hệ tệp đó. Bọc 63 so tên nguyên dạng với `.git`, rồi 65 nhận `.GIT` là một kho khác. Ứng viên có thể giữ mãi với `may.ben_trong`. So sánh tên không phân biệt hoa thường một cách vô điều kiện sẽ làm hở lại F06 trên ext4 hay thư mục NTFS phân biệt hoa thường có cả hai mục độc lập.

- **Khác B ở quyết định xoá sau một lần giữ (ranh giới 1).** Chạy lịch áp dụng với ba gốc clone theo thứ tự: gốc ngoài chứa thư mục thường `a` có dấu hợp lệ; chính `a`, chứa clone `m` chưa mang tên chờ; rồi gốc thứ ba, chứa clone `z` đã hết hạn chờ. Lõi 749–756 lập hết danh sách trước khi xử lý. B có thể sao lưu và gỡ `a` (lõi 678–689, 979–986; `.git` của `m` ở tầng sâu vẫn vào gói H16). Khi đến `m`, `git -C m` lỗi vì đường đã mất, lõi 781–789 bật `hong` và giữ `z` ở 771–772. T giữ `a` vì marker lồng, `m` còn nguyên để vào đường đổi tên, rồi `z` có thể bị gỡ. Đặt ở `z` một commit từng checkout nhưng nay chỉ còn trong reflog, với HEAD/ref hiện tại đều đã neo và status sạch. Lõi 924–939 không sao lưu và mất bản commit duy nhất, trong khi cùng đầu vào B chưa gỡ `z`. Biến thể cùng cơ chế là kho mượn bắc cầu cần metadata hoặc object dưới `a` dù chốt nguồn chung ở bọc 192–208 không thấy đích bắc cầu. Đây là suy luận từ luồng mã; chưa chạy hai bố trí.

**Câu đúng theo mã hiện tại.** Phân loại ứng viên dựa vào việc đường dẫn viết `.git` có tồn tại. Chỉ mục được liệt kê dưới tên đúng `.git` được miễn ở tầng gốc của đường clone/worktree. Một lần giữ mới cũng có thể tránh lỗi đọc ở ứng viên sau và mở những đường xoá mà B đã chặn.

**Vá theo lớp.** Phân biệt metadata của chính checkout với marker ngay ở bước định tuyến. Miễn đúng entry đã được xác thực là metadata và cùng mục của hệ tệp, gồm Gitfile lẫn thư mục; xét các entry còn lại theo cùng luật ở mọi tầng. Giữ riêng đường báo checkout hỏng theo hợp đồng cũ, không dùng HEAD của kho tổ tiên để xử lý thư mục nhầm loại. Ở cấp lượt, tìm quan hệ cha/con và phụ thuộc trước khi xoá; giữ hoặc hoãn những đường xoá sau mà T chỉ đi tới nhờ lần giữ mới nếu chưa bảo toàn dữ liệu trên các đường đó. Đo NTFS mặc định và thư mục phân biệt hoa thường, thêm đối chứng nhiều gốc chồng. Xem Bảng săn cho các bố trí chưa chạy.

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Giao hai danh sách tên bỏ sót trạng thái đã stage khi index không có entry

Dòng 164 hứa giữ khi index khác HEAD và đĩa khác index, trong khi bọc 222–232 lấy giao của diff cached với diff chỉ xét các đường dẫn được theo dõi trong index tạm số hai. Với tệp `a` trong HEAD, bỏ theo dõi bằng `git rm --cached -- a`, rồi giữ lại hoặc chép lại đúng bản HEAD trên đĩa. Diff cached có xoá `a`, vế diff từ index tạm không thể liệt kê tệp hiện là untracked. Với tệp sạch, không cờ và không có lý do giữ khác, vế `che` cũng không bù: index thứ nhất dựng từ HEAD thấy đĩa khớp nên không đưa `a` vào vế trái của hiệu, dù diff của index thật có thể báo xoá. Nếu gói sao lưu đạt, lõi 935–939 có thể gỡ checkout. Gói có thể giữ byte của tệp, dòng trạng thái và cả một hunk xoá trong bản vá. Cây dựng lại có thể trùng HEAD sau khi bung tệp untracked, còn công cụ gỡ chính index đã stage. Không có bằng chứng mất byte hay mất mọi dấu vết của thao tác xoá trong bố trí này. Cùng cơ chế cho stage xoá rồi khôi phục tệp; khi tệp vẫn vắng, trạng thái trên đĩa và index trùng, là đối chứng phải đi tiếp. Một rename đã stage có thể mang biến thể này ở tên nguồn nếu tên ấy được tạo lại. Đây là khe hở của điều kiện công bố về trạng thái index, không phải bằng chứng mất byte ở bố trí này.

**Câu đúng theo mã hiện tại.** T giữ đường dẫn cùng xuất hiện trong hai diff, cộng với tập che kế thừa; tệp untracked do entry đã bị bỏ khỏi index không được diff của index tạm liệt kê.

**Vá theo lớp.** Chốt theo trạng thái index và worktree của từng đường dẫn đã đổi so với HEAD, gồm entry vắng, entry có dữ liệu và stage xung đột. Kiểm riêng intent-to-add để placeholder không bị coi là bản đã stage; phân biệt tên nguồn và đích của rename. Nếu hợp đồng chỉ bảo vệ blob, đặc tả cần nói rõ giới hạn với trạng thái xoá đã stage. Bảng săn ghi các biến thể cần đo bao gồm gitlink và sparse-index thật.

### F03 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ca f dựng sai loại ứng viên trên Windows, ca i chưa chứng minh bản stage còn đọc được

- **Ca f, dòng 179 của đặc tả.** Test 3147 luôn tạo `hoa/.GIT`. Trên NTFS mặc định, lõi 755–756 dán nhãn clone cho chính mẫu được bảng gọi là thư mục thường. Khi đó test 3153–3163 đòi `may.ben_trong` từ hook dành cho thư mục thường mà mẫu không qua được. Nhánh dùng phần sót ở test 3148 chỉ sửa mẫu `c_hoa`. Câu đúng là ca f đo đầy đủ biến thể `.GIT` gốc của thư mục thường trên hệ tệp phân biệt hoa thường. Cần bố trí riêng theo khả năng hệ tệp, hoặc sửa định tuyến như F01 rồi đo Windows native. Khi không tạo được symlink, phép dựng 3147 cũng có thể lỗi trước khi đo; đó là lỗi thiết lập, không phải tín hiệu chốt.
- **Ca i, dòng 164, 170, 175 và 181.** Test 3226 đọc blob đã stage trước lượt dọn; 3235–3236 chỉ so biên nhận và ảnh cây, trong khi `cay_du` 2892–2894 loại chính `.git/index`. Một hồi quy xoá staging hoặc đổi index về HEAD sau khi tính tập cần giữ có thể vẫn cho cả năm đối chứng đạt dù blob chỉ còn là đối tượng rời. Với worktree, cách chụp ảnh tương tự ở f/h còn không gồm index ngoài cây. Câu đúng là ca i chứng minh chốt giữ và ảnh đã định nghĩa, và chỉ xác nhận bản stage trước lượt. Đối chứng `con-tren-dia` chỉ kiểm trạng thái và tên gốc, đúng phần hẹp của bảng, nhưng chưa đọc gói; ca h có kiểm nội dung gói ở mẫu add/rename khác. Thêm đối chiếu blob và trạng thái/stage của index sau mỗi mốc ở ca i, thêm phép đọc gói cho đối chứng dọn, và giữ ảnh cây độc lập với phép đo index. Ca g có cả hai lỗi giả, nhưng 3198–3201 chỉ kiểm lớp `OSError`; kiểm dấu lỗi hoặc đường gọi để lỗi khác không thay được tín hiệu.

## BẢNG LỚP

Số lần tính theo ADR-0069 Q3–Q4, gồm kế thừa. Mục 215 của r1 khớp với đặc tả p2c r4 và bốn JSON tiền nhiệm. Lượt 4 p2c approve nên không cộng lần.

| Lớp | p2c → vào p2d → sau lượt 1 | Đã quét |
|---|---|---|
| `pham-vi-chot-giu-thu-muc` | 4 → 2 → 3 | F01 mở. Tên ở gốc và tầng dưới, metadata thực, hai đường chốt, gốc chồng và thứ tự ứng viên. |
| `ban-sao-luu-khong-phuc-hoi-du` | 3 → 2 → 3 | F02 mở. Index thật và hai index tạm, stage, cờ, gitlink, sparse, xoá entry, add/rename, đường sao lưu. |
| `nghiem-thu-khong-phu-tung-chot` | 3 → 2 → 3 | F03 mở. A1, A2, f/g/h/i, đối chứng B, mã thoát, đột biến, biên nhận, byte và index. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 4 → 2 → 2 | Lỗi tuổi, scan, tmp và Git. Sai loại ở gốc và hệ quả lên lượt ghép được nêu trong F01. |
| `chay-kho-khong-co-bien-ghi-ro` | 3 → 2 → 2 | Mã giữ/dừng, tên byte lạ, đầu ra tệp, lọc packet và đường Git ghi dữ liệu phụ. |
| `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai` | 2 → 2 → 2 mỗi lớp | Đích link/junction, nguồn chung, HEAD/ref, E4/E5 và nhật trình đọc gương. Ghi chú reflog trong F01 là tác động của phạm vi xoá cả lượt. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan` | 1 → 0 → 0 | Các diff P2 truyền `--`. Đường sao lưu bẩn còn nợ ở B. |
| `dem-lop-ke-thua`, `lich-so-ban-chep-khong-chinh-xac`, `so-dem-thay-doi-bang-ca` | 0 → 0 → 0 mỗi lớp | Đếm lớp, số liệu và CA/DOT_BIEN/TU_KIEM. |

Ba lớp mở chạm lần thứ ba. Trước vòng kế, ADR-0069 Q4/Q6 cần sổ xét lại mới neo `dac_ta/1` cho ba lớp. Lượt đầu chưa có chuyển tiếp để tính hội tụ và không có lớp ở lần thứ năm.

## BẢNG SĂN

| Hướng | Bằng chứng | Bố trí chưa đo |
|---|---|---|
| 1. Neo blob, nền và quyền | SHA đặc tả khớp với byte từ commit. A1 trên T khớp toàn cây và mode/blob, T=B cho DO. A1 p2c r4 dựng đúng B. Diff nhúng khớp từng byte với `khac-boc.diff`, cũng là đầu bản vá. Blob lõi giống B/T. | **CHỜ ĐIỀU PHỐI ĐO** B/T thật sau khi p2c merge, ba blob, mốc duyệt băm, lease và miễn đúng SHA. |
| 2. P1, marker và tầng gốc | Bọc 54–69 so tên trước khi stat, nhận cả thư mục, tệp và link. Miễn đúng tên gốc `.git` ở bọc 244 sau chốt lõi, đường thường không miễn ở 250. f đo ba biến thể F06 trên Linux, clone lồng, worktree con và checkout sạch. F01/F03 ở đường case-insensitive. | **CHỜ ĐIỀU PHỐI ĐO** `.GIT` dạng rỗng, Gitfile hỏng, link lành và metadata thực trên NTFS mặc định, cùng NTFS phân biệt hoa thường có cả hai mục. |
| 3. P1, duyệt cây, lỗi và hook tuổi | Bọc 67–69 không theo symlink và bỏ tag junction sau khi đã xét tên. g đo link thật, junction giả và hai lỗi giả. `finally` ở 251–254 trả lại hook `con_moi` khi lõi return, giữ vì `Giu` hoặc ném lỗi. Đường thường hỏi tuổi trước P1, rồi mới tới dung lượng lõi 973–975. Đường Git xét dung lượng ở 921 và chỉ gọi P1/P2 khi tới hạn ở 925–926. | **CHỜ ĐIỀU PHỐI ĐO** lỗi scandir/stat sau khi hỏi tuổi thành công và có mục sau, khô/áp dụng. Junction thật ra ngoài hoặc về tổ tiên, junction mang tên marker và hook trên ứng viên tiếp theo sau lỗi. |
| 4. Xoá qua nhiều gốc | Lõi 749–791 lập danh sách trước khi xử lý. Cờ `hong` và khối ngoại lệ khác nhau giữa ứng viên tới hạn và ứng viên chỉ đổi tên. f đo packet 7 đủ hai mục tới cuối, và worktree con được xét trước cha. F01 là phần xoá sau lần giữ. | **CHỜ ĐIỀU PHỐI ĐO** ba gốc chồng và alternate bắc cầu, xác nhận biên nhận của z và commit chỉ còn trong reflog sau lượt trên B/T. |
| 5. P2, đường dẫn và stage | Bọc 223–232 chuyển mode/OID/stage qua NUL, giữ tab và byte đường dẫn. Tập hợp không giữ thứ tự, mỗi entry stage vẫn là một bản ghi riêng. Index tạm bắt đầu trống. Diff có đường báo unmerged. i qua năm mẫu stage-only và một đối chứng trên đĩa. F02 là lỗ hổng entry vắng. | **CHỜ ĐIỀU PHỐI ĐO** staged delete có/không tạo lại tệp, rename có lại tên nguồn, index rỗng do stage xoá hết, đủ stage 1/2/3 và xung đột D/F, stage-only trong worktree, tên tab/LF/byte lỗi UTF-8/dấu gạch. Đọc blob và index trước/sau lượt. |
| 6. P2, cờ, sparse, Git config | `ls-files -s` không dùng `--sparse`, nên danh sách có thể mở rộng entry trong vùng sparse. Tắt fsmonitor/sparse checkout ở các diff tạm. Gitlink mode 160000 vào `che`, qua lọc `S/s` vắng ở 233. Mẫu skip ở h/i là gắn cờ thủ công. h đo tên `HEAD` sạch và add/mv, còn bọc 225–232 tách đối số cho mọi diff P2 và không đưa tên tệp từ stdout thành option. | **CHỜ ĐIỀU PHỐI ĐO** cone sparse-index thật, gitlink đổi OID với deinit/skip vắng và ignore submodule, split index với `core.splitIndex=true`, fsmonitor, LFS và partial clone. Với intent-to-add, kiểm Git mục tiêu có liệt kê placeholder trong diff cached hay không. Index tạm mất cờ này, nên nếu diff cached liệt kê, vế còn lại có thể giữ nhầm tệp mới chưa stage byte. |
| 7. Từng ca và tín hiệu | f 3157–3169 kiểm rc, mã, ảnh, đủ hai kết quả theo packet và hết tên cũ/tên tạm ở bốn đối chứng. g 3177–3201 đòi đúng đường tương đối cho ba marker và đo hai lỗi. i 3226–3236 đọc blob trước lượt, đo cả sửa cùng cỡ/cùng mtime khi diff thường rỗng. Hai mẫu mới h 3098–3099 chỉ gắn cờ lên clone sạch; 3106–3119 đòi đúng mã và ảnh ở hai lượt, đối chứng add/mv có đọc bản vá. Không có mẫu f/g/i/h trên Linux thoát sớm rồi đạt. | **CHỜ ĐIỀU PHỐI ĐO** index bị đổi nhưng ảnh còn nguyên, đọc lại gói đối chứng i, dấu lỗi chính xác trong g và quyền tạo symlink Windows. |
| 8. Lỗi, biên nhận và thời điểm | Chốt mới nằm ngoài khối sao lưu/gỡ ở lõi 925–941. `Giu` thành biên nhận giữ; lỗi tới main 1106–1117 khi lọt vào chốt xoá thật. Bọc dùng repr cho đường lồng và danh sách tên; f đọc biên nhận tệp với tên lạ thật trên Linux. Phép tuổi không stat mọi mục và có thể đi vào junction như B. | **CHỜ ĐIỀU PHỐI ĐO** lỗi từng index tạm, biên nhận stdout với tên lạ, marker tạo hoặc stage thay đổi giữa lần chốt và lần gỡ. |
| 9. Số liệu và thẩm quyền | Diff +184/−18, hai tệp. Dòng 224 là số người soạn khai, không có log máy trong bộ giao. Nguồn việc, bản ghi miễn và thẩm quyền theo đặc tả, lời giao và sổ tiền nhiệm. | **CHỜ ĐIỀU PHỐI ĐO** mười mục ở DESKTOP, số ASUS, số bản index-only trên hai máy, neo miễn ứng viên thật. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18, Ruff 0.17.8. Đã đặt `TMPDIR="$PWD/tmp"` tại gốc sandbox. A1 tự dùng `env -i`, nên ba clone shared của hai phép A1 và đối chiếu p2c ở thẳng `/tmp`, mỗi bản 3,1 MiB. Scratch quan sát khi chạy song song khoảng 51 MiB, dưới giới hạn 1 GB.

| Phép đo | Kết quả |
|---|---|
| Neo | Commit đặc tả và SHA-256 ở đầu. Cây đặc tả `88169abf841613f6fd2e4f5f87f71164f0b93822`. SHA-256 bản vá `85e5490db0f25d92a22e5de0b7d00407f285518bcb5f603d38f2b732b0e232da`. |
| B/T | B `7a60d3b8f7785c28d039817bfb8fb192c418816e`, cây `3f99dd3a8c7a54c38135df03b7727ec3574940f6`, cha `0ebd9fb76bb022c948828cd01e5e3484403f527d`. T `eb46b0afa4c61d4d090ae78e31132fe4867b8f1f` là con trực tiếp của B, cây `26e7904738baa2ac977d80ded8a65b401f022a46`. Mode/blob bọc và test khớp dòng 43–46. Blob lõi ở cả hai là `2583802d1ca5891f94890b302071bc61483c93ee`. |
| A1 và đột biến | `bash cay-kho/ops/specs/wp2244-p2d/a1.sh <cay-T> <B> <T> <bản vá>`, dùng đường tuyệt đối cho checkout và vá. **passed**, rc 0, `A1 DAT 26e7904738baa2ac977d80ded8a65b401f022a46`. Thay T bằng B, rc 0, `A1 DO: T co cay 3f99dd3a8c7a54c38135df03b7727ec3574940f6, dung ra 26e7904738baa2ac977d80ded8a65b401f022a46`. A1 của p2c với master, cay-B và vá p2c r4 cũng rc 0, `A1 DAT 3f99dd3a8c7a54c38135df03b7727ec3574940f6`. |
| A2 trên T | Chạy song song trong `cay-T` bằng `python3 -B ops/don_rac_test.py --mot-ca <ID>`. **passed**. a, b, c, d, e, f, g, h, i đều rc 0. |
| A2 với bọc B | `cmp` tệp `do-san/boc-2c.py` với blob B rc 0. Đặt `DON_RAC_BOC` tới đường tuyệt đối của tệp đó. f rc 3, cha của worktree nhận `se_lam`; g rc 4 vì thiếu `ben_trong`; i rc 3, mẫu trả về HEAD nhận `se_lam`. Khớp các đối chứng âm A2. |
| A2 đột biến | Trong T, `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0`, **passed**, rc 0, `44 / 44`, không có dòng `XAU`. Harness 3776–3804 yêu cầu neo duy nhất, bản gốc đạt và mutant trả đúng tín hiệu của ca đích. |
| Delta CA, DOT_BIEN, TU_KIEM | CA 126→129, thêm f/g/i. DOT_BIEN 371→386, họ `r2244_` 29→44. Ba mutant P2 và 12 P1 mới, không bỏ tuple. Đổi đúng sáu tuple `r2244_che_` có hậu tố `bo_qua_tep_co`, `theo_doi_ten`, `thieu_gach`, `tin_index_cu`, `tinh_ca_sua_thay_duoc`, `tinh_ca_tep_vang`. TU_KIEM 15→15, không đổi tuple. |
| Kiểm rẻ và kích thước | `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` và `git diff --check B T` đều **passed**, rc 0. Numstat +46/−11 và +138/−7, đúng hai tệp. Classifier trả `sensitive`. Ref master cục bộ không shallow, có OID ADR-0053 trên first-parent. Offline chưa xác nhận ref vừa fetch. Đạt cả trần thận trọng 3 tệp/+300 và trần ADR-0053 6 tệp/+450. |
| A3 | **not_run** theo ADR-0072. Mẫu số dòng 202 khớp bảng đăng ký; `a2.log` có số riêng của người soạn. Selftest trọn bộ, CI Linux trên T thật, audit đầy đủ, CI hậu merge và Windows native/CI đều **not_run** trong lượt này. |

## CHỐT WINDOWS

1. M3 bước 1 xét làn lưu trữ. Gói thực thi sửa hai tệp Python trong `ops/`, nằm ngoài M8.
2. M3 bước 2 khớp `required`. Dòng 25 khai trực tiếp và diff thêm điều kiện `os.name` ở các ca. Dừng phân loại ở đây.
3. M3(a) cặp B/T cùng máy, (b) so tập ID đỏ, (c) quyền quyết ca đỏ trong write set và CI Windows đều `not_run` theo miễn của chủ kho. Phân loại vẫn `required`. Ca g dùng junction giả. Dòng 36 nêu miễn cấp kế hoạch gồm Windows local, Windows CI, full mutant audit và CI hậu merge. Hồ sơ lượt này chưa có neo miễn ở SHA ứng viên thật.
4. Bọc 29–31 thêm tiền tố đường dài cho đường local, bọc 62 so tên theo `lower()` và 67–69 xét tag junction trước khi xuống. Phép tuổi cũ ở 147–153 không lọc tag tương tự. Clone/thư mục thường đi qua `shutil.rmtree` ở bọc 39–47, còn worktree đi qua `git worktree remove --force` ở lõi 693–701. P2 hỏi vắng bằng `lstat` và truyền tên đường dẫn ở dạng byte NUL trong index. Chưa đo Git for Windows với junction thật, tên/đường dài, filter và sparse-index. F01/F03 suy từ đường phân loại và setup ca trên NTFS không phân biệt hoa thường.

## NGOÀI RANH GIỚI

- G2, G3, G4 thuộc nợ #2133. H17 ở lõi 1017–1036 không dùng P1. Dọn bản sao lưu khi gốc clone nằm trong cây sao lưu là đường cũ.
- `git diff --binary HEAD` ở bọc 160 và lõi 649 vẫn thiếu `--` khi tạo gói. Clone bẩn có tệp tên `HEAD` có thể nhận `loi` như B. Ca h chỉ đo đối chứng tên `HEAD` sạch.
- Kho trần hoặc thư mục metadata riêng không có marker `.git`, và mục bên trong metadata `.git` của chính ứng viên, thuộc giới hạn tên ở dòng 166. So EOL/filter/filemode theo cấu hình kho như dòng 170. Lệnh Git từ B đã có đường ghi phụ qua filter, lazy fetch và split index. Mức tác động thêm của lần dựng index thứ hai chưa đo.
- `worktree prune` ở lõi 1010–1014 là đường cũ khi worktree bị mất marker hoặc dời thủ công. Phần 2b và chuyển lịch phần 3 ở ngoài write set.

## GHI NHẬN

- Clone sạch có thể chứa commit chỉ còn trong reflog hoặc object rời duy nhất. Trên từng ứng viên, giới hạn ở dòng 172 mô tả đúng chốt trực tiếp. Khi xét cả lượt, lần giữ mới của P1 có thể mở đường xoá mục ấy như F01. Cũng có khoảng từ khi chốt xong đến khi gỡ: nếu người dùng tạo repo con hoặc stage bản mới trong lúc sao lưu, ứng viên có thể bị xoá theo kết quả đã cũ. Luồng này có từ B và chưa được đo.
- Checkout có submodule đã init, thư mục mẫu chứa entry `.git`, hay liên kết có tên marker sẽ tiếp tục được giữ theo luật tên nếu marker còn. Tuổi, kích thước clone và các chốt lõi khác có thể quyết định trước khi đến P1.
- ADR-0067 E4 áp theo hậu quả xoá thật trên máy và ADR-0070 D8 theo điều kiện sao lưu/gỡ. Miễn D9 chỉ dành cho luồng ref đã nêu. Hai tệp không đổi thẩm quyền E5. Duyệt băm, lease và duyệt merge của chủ kho neo đúng mốc ở dòng 211. Số liệu thực địa và trạng thái nhận xét bên ngoài dùng hồ sơ tại chỗ và lời giao. Giờ UTC bản ghi lấy từ đồng hồ Linux.
- Hai bản JSON qua `kiem-verdict`, rc 0, và `cmp` khớp từng byte. Lần gọi validator đầu tạo một tệp bytecode tạm trong cay-kho. Đã dọn tệp đó, kiểm lại với bytecode tắt và xác nhận cả ba cây sạch, kể cả mục bị ignore.

KET_LUAN: changes_requested
