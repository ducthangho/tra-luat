verdict: changes_requested
reviewed_sha: 6fc881d19b416f1efbc679cce8127149a4715085
spec_sha256: dac5ca43c580a093ea45495a8767d7b627995e27eb43fc4363cecc60753c7941

Review đặc tả wp2244-p2c r1, lượt 1. Reviewer OpenAI Codex, họ GPT, phiên độc lập qua shell cục bộ trong sandbox Linux. Đã kiểm hai neo trước khi review. **Đặc tả** là cay-kho/ops/specs/wp2244-p2c-r1.md, **bọc** là cay-T/ops/don_rac_may_boc.py, **lõi** là cay-T/ops/don_rac.py, và **test** là cay-T/ops/don_rac_test.py.

## FINDING

### F01 · P1 · ban-sao-luu-khong-phuc-hoi-du · Ranh giới (1), (2), (3)

**Có thể gỡ checkout mà chưa chạy P2 và P3.** Đặc tả 161, 165 và 171 nói hai chốt chạy ở lượt xoá thật, và nếu cay_git_dung không nhận thì lõi trả D8.cho_xoa. Bọc 228–239 dùng một lần gọi cay_git_dung để quyết định có chạy cả hai chốt rồi vẫn gọi lõi khi kết quả là false. Lõi 725–730 và 886–889 gọi lại phép dò độc lập. Câu đúng với bản vá là lần đầu false bỏ qua hai chốt, còn lần gọi lại mới quyết định có trả D8.cho_xoa hay không.

Đặt một clone tên chờ đã đủ ngày, HEAD có trên máy chủ, tệp cũ đã sửa và gắn assume-unchanged. Cho đúng lần git rev-parse --show-toplevel đầu trả mã lỗi tạm thời, rồi để Git hoạt động bình thường. T tiếp tục qua lõi sau khi lần dò thứ hai thành công. Status rỗng ở lõi 924–939 cho phép gỡ mà không tạo gói, nên phần sửa biến mất. Với cùng lỗi tại lần dò đầu, B đi thẳng vào phép dò duy nhất của lõi và trả D8.cho_xoa. Nhánh này còn xảy ra với worktree, và cũng bỏ P3 khi clone/worktree chứa kho con hoặc phần sót. Thư mục thường có dấu đi qua nhánh độc lập ở bọc 229. Đây là suy luận từ luồng gọi và tiền điều kiện đã dựng trong ca h.

**Vá theo lớp.** Ở nhánh có p_goc, khi lần dò đầu trả false, trả luôn biên nhận D8.cho_xoa tương đương với lõi. Có thể dùng một kết quả xác thực duy nhất cho chốt và đường gỡ. Đo lỗi một lần và lỗi liên tục, cả khô và áp dụng, với clone có phần sửa bị che và với worktree hoặc clone chứa mục cần giữ. Kiểm lượt sau khi lỗi đã hết để lỗi tạm thời không biến thành giữ vĩnh viễn.

### F02 · P2 · pham-vi-chot-giu-thu-muc · Ranh giới (2), (3)

**P3 quét vào đích junction Windows mà thao tác gỡ thư mục cha không gỡ.** Đặc tả 165 đặt chốt vì “xoá thư mục cha là xoá luôn thứ bên trong”. Bọc 188–196 dùng os.walk công khai mặc định. Trên CPython 3.11–3.13, vòng lặp đi vào thư mục nếu islink trả false. Junction là mount-point reparse, khác symlink. shutil.rmtree trên Windows bỏ qua cây đích của junction con trên cả ba bản. Vì vậy câu đúng với T là chốt dò cả tên ở đích của junction có thể đi vào, kể cả tên ngoài cây sẽ gỡ.

Một clone sạch đến hạn có junction cũ trỏ vào thư mục ngoài cây chứa một .git hoặc .dang-xoa-cu sẽ nhận may.ben_trong ở mỗi lượt. Đối chứng B là ứng viên qua các chốt cũ, chẳng hạn thư mục thường có Issue đóng với junction vào một cây chỉ có các thư mục rỗng, gồm .dang-xoa-cu. H16 chỉ gói tệp và link. Khi gỡ cha, rmtree gỡ entry junction và để nguyên đích. Junction trỏ vào đích khó đọc có thể làm phép quét lỗi hoặc duyệt lại cùng cây theo nhiều đường. Symlink thư mục thông thường được os.walk bỏ qua. T vẫn phải xét tên của chính entry nếu nó khớp dấu. Junction ở gốc được lõi phân giải rồi đi qua chốt liên kết cũ. Phản chứng junction con là đọc mã, chưa đo native.

**Vá theo lớp.** Đồng bộ phạm vi duyệt P3 với phạm vi gỡ. Xét tên của entry trước rồi chỉ xuống thư mục thật. Python 3.11 có thể nhận junction qua lstat().st_reparse_tag như lõi 832–844. Đo junction trỏ ra ngoài, vào trong và quay về tổ tiên, kèm symlink và thư mục thật. Dùng đối chứng thư mục thật có marker để tránh bỏ sót tên thực sự sẽ bị gỡ.

### F03 · P2 · phan-loai-loi-va-trang-thai-tung-ung-vien · Ranh giới (3)

**Chế độ theo packet có thể dừng cả lượt vì ứng viên B vốn bỏ qua.** Đặc tả 170 mô tả khác biệt ở ứng viên packet khác là có thể thêm một mục giu. Đặc tả 171 mô tả việc lỗi dò làm dừng, nhưng không nêu rằng phạm vi phát sinh lỗi gồm cả ứng viên lõi chưa nhận hoặc đã loại. Bọc 228–239 dò trước lọc packet. Lõi 892–900 bỏ checkout của packet khác, còn 947–957 đọc/xác thực dấu rồi bỏ thư mục thường của packet khác. Ví dụ một nhóm có .don-rac.json hợp lệ của packet khác, có thư mục con mở không được, đứng trước các ứng viên của packet đang chạy. B bỏ qua nhóm. T mở nhóm ở bọc 193, onerror ném lỗi, và thoát qua lõi 779, 1106–1117. Cả lượt khô và lượt áp dụng lặp lại đều dừng trước những ứng viên sau. Đường lỗi tương tự áp cho checkout packet khác nếu quét cây lỗi hoặc Git dò index trả rc lỗi. Dấu hỏng nhưng tồn tại, Issue đang mở, ứng viên trong danh sách giữ, hoặc vùng .git của chính checkout có mục không đọc được cũng có thể làm T dừng dù B trả giữ hay không đo được.

Câu đúng là hai chốt đánh giá cả những ứng viên sau đó B mới bỏ hay giữ, nên ngoài mã giữ còn có thể mở rộng điều kiện dừng. Ở 171, Dung(3) áp cho Git chạy được nhưng trả rc khác 0. Khi không khởi chạy được Git, tạo/dọn index tạm lỗi, hay scandir lỗi, exception lên main theo đường lỗi khác. os.walk chuyển lỗi liệt kê thư mục, còn lỗi DirEntry.is_dir() bị CPython 3.11–3.13 coi như mục không phải thư mục và callback không nhận lỗi ấy. lexists ở bọc 206 có thể trả false khi không xác định được sự tồn tại. Câu “vắng” ở 162–163 cần phân biệt hai trạng thái. Lỗi phân loại entry và quyền stat trên tệp skip chưa có bố trí chạy thực địa.

**Vá theo lớp.** Đặt phép dò sau khi đã xác định ứng viên thuộc packet và hợp lệ ở nhánh tương ứng, trước mọi thao tác xoá. Nếu cần giữ ưu tiên mã đối với các chốt khác, xác định rõ vị trí của bộ lọc packet. Truyền lỗi phân loại entry và lỗi kiểm tồn tại khi chưa đủ bằng chứng để kết luận âm tính. Đo hai chế độ với ứng viên lạ và ứng viên hợp lệ đứng sau, rồi đổi quyền sở hữu để cùng lỗi trên ứng viên đúng phạm vi vẫn dừng trước xoá. Kiểm thư mục thật không đọc được, tệp đã vắng và junction nằm ngoài phạm vi duyệt.

### F04 · P2 · chay-kho-khong-co-bien-ghi-ro · Ranh giới (3)

**Tên con P3 có thể làm mất biên nhận cả lượt.** Đặc tả 165 nói T ghi giu/may.ben_trong. Bọc 196 và 232 chèn nguyên đường tương đối vào ghi_chu, lõi 162–166 lưu nguyên trường đó. Trên Linux, tên chứa byte không hợp UTF-8 có thể được Python biểu diễn bằng surrogate. Đặt .dang-xoa-cu hoặc .git dưới thư mục con có tên như vậy, với tên ứng viên và đường ra biên nhận đều là ASCII. P3 giữ ứng viên, rồi cuối lượt lõi 1118, 1122–1125 xuất JSON ensure_ascii=False và ghi UTF-8 strict khi có --bien-nhan. Surrogate gây UnicodeEncodeError sau khi mở tệp. Biên nhận có thể rỗng dù lượt áp dụng đã gỡ một ứng viên đủ điều kiện đứng sau và tạo gói sao lưu. Câu đúng với T là mã được thêm trong bộ nhớ, còn đường ghi tệp có thể lỗi do tên con. B không đưa chuỗi tên con này vào biên nhận của ứng viên. Với stdout, lõi 54–60 thay ký tự lỗi, nên tên có thể mất thông tin dù JSON vẫn ghi được.

**Vá theo lớp.** Escape đường tương đối ở biên tạo ghi chú của bọc, theo cách biểu diễn được byte tên và vẫn giúp người đọc định vị. Nhánh P2 đã dùng biểu diễn danh sách ở bọc 237 nên escape surrogate trong tên. Đo khô và áp dụng với tên con có byte lạ, dùng --bien-nhan thật, đọc lại JSON và kiểm có đủ mục giữ lẫn mục gỡ. Kiểm thêm tên UTF-8 thường và tên có xuống dòng để cách biểu diễn vẫn rõ.

## BẢNG LỚP

Số lần mang vào lấy từ đặc tả p2a r3, bảng tích luỹ p2a lượt 3 và lịch sử tiền nhiệm. Ba JSON p2a cho bốn lớp xuất hiện ở cả ba lượt, xoa-tac-dong-dich-lien-ket hai lượt, kho-muon-doi-tuong-khong-duoc-giu, pham-vi-tham-quyen-xoa và dem-lop-ke-thua mỗi lớp một lượt thực tế. Các lớp đã tích luỹ từ chuỗi trước giữ số mang vào theo ADR-0069 Q3. Số dưới đây là số mang vào → sau lượt này.

| Lớp | Trạng thái | Số lần | Phạm vi đã xét |
|---|---|---:|---|
| ban-sao-luu-khong-phuc-hoi-du | F01 P1 mở | 2 → 3 | Index thật/tạm, cờ, gitlink, sao lưu, lần dò lại, clone/worktree và xoá qua cha |
| pham-vi-chot-giu-thu-muc | F02 P2 mở | 2 → 3 | Ba loại ứng viên, tiền tố, dấu, gốc và junction con, phạm vi gỡ |
| phan-loai-loi-va-trang-thai-tung-ung-vien | F03 P2 mở | 2 → 3 | Khô/áp dụng, rc Git, lỗi I/O, phạm vi packet và thứ tự |
| chay-kho-khong-co-bien-ghi-ro | F04 P2 mở | 2 → 3 | Ghi chú P1/P2/P3, stdout, tệp JSON, giữ và xoá cùng lượt |
| nghiem-thu-khong-phu-tung-chot | Đã quét | 2 → 2 | b/e/f/h, ảnh, tín hiệu âm/dương và phạm vi đột biến |
| xoa-tac-dong-dich-lien-ket | Đã quét | 2 → 2 | Chốt cũ, symlink, junction, callback rmtree |
| kho-muon-doi-tuong-khong-duoc-giu | Đã quét | 2 → 2 | Alternates/Gitfile, ưu tiên và ca a |
| neo-commit-bi-xoa-cung-clone | Đã quét | 2 → 2 | Blob lõi, chốt ref và ca d |
| pham-vi-tham-quyen-xoa | Đã quét | 2 → 2 | B/T, bảng blob, A1, điều kiện B thay thế, E4/E5 |
| lich-thu-lai-khong-bao-trum-loi-tai | Đã quét phần liên quan | 2 → 2 | Quét nguồn, ba lần thử gương ở ca c, lịch thuộc 2b |
| dem-lop-ke-thua | Đã quét | 0 → 0 | Một lượt trong p2a |
| lich-so-ban-chep-khong-chinh-xac | Ngoài write set | 0 → 0 | Bản chép và lịch thuộc 2b/phần 3 |
| so-dem-thay-doi-bang-ca | Đã quét | 0 → 0 | CA, DOT_BIEN, TU_KIEM và mẫu số P4/A2/A3 |

Bốn lớp tái xuất lần ba cần sổ xet_lai_cach_lam mới neo dac_ta/1 theo ADR-0069 Q4/Q6. Lượt này là lời gọi đặc tả thứ nhất của r1. Chưa tới lần xuất hiện thứ năm, và chưa có chuyển tiếp cùng loại để tính hội tụ của packet mới. Bản ghi JSON Q5 chỉ có các lớp có finding ở lượt này.

## BẢNG SĂN

| Hướng | Bằng chứng đã đối chiếu | Bố trí chưa đo |
|---|---|---|
| 1. Nội dung và nguồn cấp | SHA đặc tả, patch, bảng blob, khac-boc.diff và block nhúng. A1 xanh trên T, đỏ trên B. Lõi B/T khớp blob khai. | **CHỜ ĐIỀU PHỐI ĐO** nếu đổi B, đo first-parent và blob lõi riêng. A1 6–12 tự kiểm hai blob write set và tái dựng tương đối, chưa xác minh blob lõi hoặc tư cách master của đầu vào thay thế. |
| 2. P1 và điều phối ứng viên | Bọc B 186–219, T 215–242. P1 sau may.lien_ket và may.nguon_chung, trước P3/P2. a.hong và hàm chay cũ là của bọc. P2 dùng m.chay của lõi. b/e đạt. Lõi 762–789 vẫn tự chặn xoá sau lỗi đọc đã bắt ở lượt đổi tên. | **CHỜ ĐIỀU PHỐI ĐO** phần sót do gỡ clone dở, còn hoặc mất .git, có hậu tố chờ và xét sau một thư mục hỏng. Lõi có thể trả D8.cho_xoa hoặc D8.doc_loi trước khi đưa cho bọc. Hai chốt liên kết/nguồn chung ưu tiên mã giữ nếu ứng viên đã đến bọc. |
| 3. Xoá trực tiếp clone/worktree | Lõi 774 truyền p_goc, gọi git worktree remove --force hay go_clone ở 693–701, 924–943. Lượt đổi tên 782 không có p_goc. f đo worktree có Gitfile và phần sửa bị che. | **CHỜ ĐIỀU PHỐI ĐO** lần --show-toplevel đầu đỏ và lần sau xanh trên clone có sửa bị che, worktree và cây chứa dấu. Đo cả checkout không đọc được liên tục. |
| 4. Xoá qua cha | Lõi 775–779, 946–986 và bọc 228–233. P3 trước P2, f giữ nhóm chứa worktree đã đăng ký, nhóm có phần sót và clone có clone con. | **CHỜ ĐIỀU PHỐI ĐO** dấu sâu nhiều tầng, .GiT và .DANG-XOA-*, symlink mang tên dấu, junction trong và ngoài cây, junction về tổ tiên và thư mục thật đối chứng. |
| 5. Index và đối chứng xoá | Bọc 198–213. Hai ls-files dùng NUL, bỏ skip vắng, giữ gitlink kể cả sạch nếu không thuộc ngoại lệ. Hai diff cùng --no-renames, index tạm dựng từ HEAD với fsmonitor và sparse checkout tắt. h đạt trên ba bản Python Linux, gồm rename/add và skip vắng thủ công. Tệp không cờ mà diff thật đã kể đi đường sao lưu. | **CHỜ ĐIỀU PHỐI ĐO** sparse-index cone thật, tệp skip được khôi phục, fsmonitor, gitlink đã checkout/chưa checkout, split index, byte/index trước và sau lượt, lỗi stat. Đo GIT_INDEX_FILE tạm cùng cấu hình worktree thật. |
| 6. Lỗi và lọc packet | Bọc 193, 201–213, 228–239. Lõi 774–786, 892–900, 947–957, 1106–1119. Khối bắt lỗi từng ứng viên ở 781–787 chỉ quấn lượt đổi tên. main trả 3 và ghi biên nhận dừng nếu đã có mục. Nếu trước lỗi chưa có mục thì quy tắc cũ chỉ có stderr. | **CHỜ ĐIỀU PHỐI ĐO** lỗi Git rc, không khởi chạy được Git, lỗi index tạm, scandir và lỗi phân loại entry. Đo ứng viên cùng/khác packet, dấu hỏng, chốt giữ khác và ứng viên đứng sau. |
| 7. Biên nhận | Bọc 232, 237 và lõi 54–60, 162–166, 1095–1128. D10 yêu cầu biên nhận đọc lại. f/h kiểm mã biên nhận với tên thường. | **CHỜ ĐIỀU PHỐI ĐO** tên con không giải được UTF-8, ghi ra tệp và stdout, có mục vừa gỡ/đã sao lưu và đường biên nhận cũ. |
| 8. Tín hiệu ca | Test 2930–2947, 3022–3066, 3069–3143. Kết quả T và đối chứng B ở BẢNG ĐO. | **CHỜ ĐIỀU PHỐI ĐO** quyền chạy trước/sau, đăng ký worktree sau lượt, tạo phần sót bằng lỗi giữa chừng rồi đo lượt tiếp theo. |
| 9. Số liệu, kích thước, thẩm quyền | Numstat, classifier, selector CI, lịch sử lớp và ADR. Dòng 225 tách 41 clone đo cờ/kho con khỏi 25 clone đo index mới. 25 + 9 + 7 = 41 và 4 + 37 = 41. | **CHỜ ĐIỀU PHỐI ĐO** log máy thật, chín clone skip vắng và bảy clone còn thiếu so hai index, quét ASUS, cùng lease, xác nhận chủ kho và miễn trên T thật. |

### Đối chiếu từng ca P4

| Ca | Tín hiệu thực tế theo mã |
|---|---|
| r2244b | 2934–2940 đặt phần sót ở gốc thứ hai sau ứng viên hỏng. Kiểm mã dừng 3 trong harness, mục giu/may.phan_sot và byte x còn, mục hỏng D8.doc_loi và ứng viên tới hạn kế tiếp được giữ. Gắn .git giả để phần sót vào nhánh ứng viên clone. Kiểm thêm chốt liên kết và điều kiện nạp bọc ở 2941–2947. |
| r2244e | 3035, 3046–3047 và 3049–3061 đòi giu/may.phan_sot và thư mục con x còn ở hai chế độ. x là toàn bộ nội dung mẫu. Các nhánh sao lưu có tín hiệu từ archive, patch hoặc ảnh cây còn sau lỗi. 3062–3066 kiểm lỗi rename giữ byte và lần gỡ thành công không còn tên tạm. |
| r2244f | 3074–3091 dựng nhóm có worktree, nhóm có phần sót, clone có clone con và nhóm không dấu. 3092–3098 kiểm bốn mã giữ/ảnh ở hai chế độ, D8.dau cho nhóm không dấu, cùng hai đối chứng se_lam/da_lam và tên cũ hoặc tên tạm. Worktree có Gitfile và sửa sau khi đặt cờ. Ảnh ở 2892–2894 gồm gốc, loại, link/đích và byte, bỏ .git/index và mode theo đặc tả. |
| r2244h | 3107–3134 dựng chín mẫu giữ và ba đối chứng, kiểm status/diff trước lượt. Nhánh mốc giờ đòi byte thực sự khác. Hai mẫu đã add gọi chmod và kiểm diff đã kể nội dung nhưng không báo đổi mode. Gitlink là entry index mode 160000 với thư mục trống. 3135–3143 đo đủ mã/ảnh, tên vắng và dấu add/rename trong patch. Ảnh không chứng minh quyền chạy sau lượt hoặc index clone không bị ghi. |

Trong b/e/f/h, từng nhánh bảng có tín hiệu độc lập với rc tổng. f/h chưa tiêm lỗi cho hai chốt mới và chưa chạy theo packet. CA và DOT_BIEN khớp P4. Ngoài hai tuple bị bỏ, các tuple đột biến cũ giữ nguyên nội dung.

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python mặc định 3.13.18. Đặt TMPDIR bằng thư mục tmp dưới gốc sandbox trước các lệnh đo. Hai clone chia sẻ object của A1 nằm dưới /tmp vì A1 xoá môi trường bằng env -i trước mktemp. Hai clone tạm cộng 6.264 KiB, và tmp chỉ có log nhỏ sau các phép chạy. Dữ liệu tạo trong lượt dưới 1 GB. Ba checkout đầu vào được cấp sẵn và đều sạch sau các phép chạy.

| Phép đo | Kết quả |
|---|---|
| Đặc tả và T/B | Cây đặc tả 9a6bc45518630c27e0007c743c3d92d3c8f515a0. SHA-256 đặc tả ở đầu verdict khớp cả worktree lẫn blob HEAD. B 404dc4ee2d8ebdb91f35f0262a2e9011d89b7b90, cây 401b10a807985bd726ac49a2d59934ea2da8c779. T mẫu 4e310fac2c285cb92bbc4a17d9ef3c43b5104fc5, cây 3a91168ea7d5d4cacecee39c410d41bf055cef69, con trực tiếp của B. |
| Patch, blob, diff | SHA-256 patch e23acedaec8e5636b09636f552bb9654b670c4fdd87e33eef581235c9343ea76. Bốn blob của đặc tả 44–47 khớp mode 100644. Lõi ở hai cây là 2583802d1ca5891f94890b302071bc61483c93ee. Diff wrapper Git, tệp khac-boc.diff và block nhúng khớp từng byte, cmp rc 0. |
| A1 gốc và đột biến | Chạy bash cay-kho/ops/specs/wp2244-p2c/a1.sh với cay-T, B, T và patch, dùng đường tuyệt đối cho các đối số đường dẫn. Gốc in A1 DAT 3a91168ea7d5d4cacecee39c410d41bf055cef69, rc 0. Thay T bằng B in A1 DO: T co cay 401b10a807985bd726ac49a2d59934ea2da8c779, dung ra 3a91168ea7d5d4cacecee39c410d41bf055cef69, rc 0 theo thiết kế. |
| A2 T | Từ cay-T, python3 -B ops/don_rac_test.py --mot-ca chạy bảy ca a/b/c/d/e/f/h song song, rc 0 từng ca. |
| A2 đối chứng B | DON_RAC_BOC trỏ đường tuyệt đối tới do-san/boc-B.py, cmp với wrapper B rc 0. b đỏ ở phần sót sau lỗi, e ở phần sót lượt khô, f ở worktree lượt khô, h ở mẫu assume-unchanged lượt khô. Bốn ca đều rc 3 và in đúng DO kèm ID ca, khớp do-san/a2.log. |
| Đột biến tập trung | Từ cay-T chạy python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0. In 34 / 34, rc 0, không có XAU. Test 3661–3701 đòi anchor duy nhất, ca gốc rc 0 và bản đột biến có rc 3 với tín hiệu DO đúng ca. |
| CA, DOT_BIEN, TU_KIEM | Đọc đăng ký trên hai cây. CA 125→127, thêm f/h. DOT_BIEN 362→376, riêng r2244_ 20→34. Mười sáu thêm gồm chín ở phần index, sáu ở phép dò bên trong, một ở phần sót. Bỏ đúng r2244_sot_khong_go và r2244_sot_xoa_sau_khi_hong. Các tuple còn lại giữ nguyên thứ tự và nội dung. TU_KIEM 15→15, giống nhau. |
| Ruff, diff-check, ca bổ sung | python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py rc 0, in All checks passed!. git diff --check B T rc 0. Hai ca f/h đều rc 0 trên Linux Python 3.11.18 và 3.12.3. |
| Kích thước và bộ CI | Numstat bọc +45/−21, test +102/−6, tổng +147/−27 trên hai tệp, đúng write set. Classifier sensitive. Registry chon_bo trả True và lý do diff chạm ops/don_rac_test.py. Đây là kết quả chọn bộ cục bộ. |
| Các phép chưa chạy | A3, kể cả trọn bộ và tl.py --selftest, not_run theo ADR-0072 trước approve. CI Linux trên T thật chưa có. Windows, CI Windows, full_mutant_audit và CI hậu merge not_run, miễn cấp kế hoạch theo hồ sơ/lời giao. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp vì đây là diff mã thuộc làn thường.
2. Bước 2 khớp dòng windows: required ở đặc tả 25. Classifier cục bộ cho **required**. Dừng tại bước 2. _cham_m9 trả true cho diff Python dưới ops/.
3. M3(a) not_run, được miễn ở mốc kế hoạch. Chưa có cặp Windows cùng máy/cùng tập test ID để xét (b) hoặc (c). CI Windows và full audit cũng not_run. Miễn trên ứng viên thật cần neo SHA và đúng mốc theo đặc tả 37. Đặc tả thiếu dòng kích hoạt M10 dieu_kien_merge: ADR-0060@…, nên phép chốt ở đây thực hiện M3 được giao và chưa xác nhận trạng thái cổng merge.
4. dai ở bọc 29–31 thêm tiền tố đường dài cho đường ổ đĩa tuyệt đối và giữ UNC như cũ. Các đường con được tạo từ gốc đã thêm tiền tố, rồi relpath so cùng drive/share theo chuỗi đường đi qua entry. Đối chiếu ntpath.relpath bằng mẫu đường ổ C có tiền tố dài và UNC trên CPython 3.11/3.12/3.13 cho cùng đường tương đối tang/.git với dấu phân tách Windows. I/O Win32, đường UNC dài và tiền tố dài chưa được đo native.
5. Bọc 188–196 dùng os.walk mặc định, khác đường xử lý junction của rmtree ở F02. Thư viện 3.11 dùng reparse tag, 3.12 dùng entry.is_junction(), 3.13 gọi os.walk với chế độ nội bộ coi symlink/junction là tệp. Callback bọc 34–47 nhận bộ ba đối số ở cả hai đời API, chọn onerror trước 3.12 và onexc từ 3.12, đối số lỗi được bỏ qua như B. Đổi cờ hardlink ngoài cây thuộc G3.

## NGOÀI RANH GIỚI

- G2, G3 và G4 thuộc #2133 theo đặc tả 191. Trường hợp không truyền gốc clone, callback đổi cờ read-only của inode dùng chung, và H17 bỏ gói mang tên phần sót đều có sẵn ở B. Đường H17 của lõi 1017–1036 gọi cùng xoa_cay mà không qua bọc ứng viên. Gốc clone đặt trong thư mục sao lưu thuộc ngoại lệ ở 193.
- Kho trần lồng trong thư mục, sai khác bị filter/EOL/filemode bỏ qua, và thay đổi bị che ở tên không có cờ mà diff thật đã liệt kê thuộc giới hạn 167–169. Dữ liệu chỉ có trong index/reflog, mode mà bản đọc lại H16 không so, và tranh chấp khi cây bị thay sau khi đã qua đủ chốt là nợ nền #2133. F01 là trường hợp chưa chạy chốt lần nào do hai kết quả dò khác nhau.
- Quét nguồn dùng chung vẫn nhìn con trực tiếp của các gốc được truyền như B, với cùng giới hạn đối với alternate lồng sâu, worktree ngoài gốc và phép so tên đã resolve. Ca a và d đo đối chứng nền. Việc đưa script lịch vào kho, cài lên máy, chuyển lịch và đăng ký phụ thuộc riêng cho wrapper nằm ngoài write set của gói này.

## GHI NHẬN

- **F02 cũ, worktree ghi giữ rồi mất theo thư mục cha, đã khép ở bố trí cũ.** Bọc 229–233 nhận Gitfile của worktree ở tầng dưới và giữ cha, bọc 234–238 giữ chính nó. Ca f 3083–3095 đạt ở cả lượt khô và lượt áp dụng, kiểm hai mã và hai ảnh. F01 lượt này là đường bỏ qua cả hai chốt sau một lần dò checkout lỗi.
- **F08 cũ, blob trong bảng, đã khép.** Ô wrapper T là bcd8b0068c1cf66d1a2b7de05f8c45ea05b43311 và đồng nhất ở bảng, Git tree, diff nhúng, patch và A1. Đối chứng A1 đỏ như yêu cầu. Điều kiện thay B yêu cầu blob lõi và quan hệ master riêng như đã ghi ở BẢNG SĂN.
- **Ranh giới để sót hậu quả trong thao tác Git bình thường.** Nếu sửa tệp, git add, rồi chép nội dung HEAD trở lại worktree mà giữ nguyên stage, status còn thay đổi nhưng cả hai diff so HEAD có thể rỗng. P2 162–164 không giữ trường hợp chỉ khác trong stage. Bọc 138–164 sao lưu nhanh tệp chưa theo dõi và không giữ staged blob, rồi lõi có thể gỡ clone. Byte đã stage có thể mất ngay cùng index/object store cục bộ. Đây là giới hạn có sẵn ở B, thuộc #2133. Bố trí này chưa có ca sẵn để đo.
- Kích thước nằm dưới cả trần cũ lẫn trần ADR-0053. Dòng neo duy nhất ở đặc tả 2. File ADR có tại OID khai, vắng ở cha thứ nhất, và OID nằm trên first-parent origin/master cục bộ không shallow. Do offline không chứng minh ref vừa fetch, phép xét áp ngưỡng bảo thủ 3 tệp/+300. A3 khớp mẫu số đăng ký. Số đo 41/25 và quét một máy ở dòng 225 được hiểu theo từng phép, chưa có log máy để kiểm độc lập.
- Mục tiêu, hai tệp, B/T mẫu, và phần loại G2–G4 nhất quán với lời giao. E4 phù hợp với hậu quả triển khai mã xoá trên máy của chủ kho. Write set không thay đổi thẩm quyền E5. ADR-0070 D9 miễn xoá ref theo D4/D5, không cấp quyền xoá thư mục trên máy. Duyệt băm, cấp lease và duyệt merge neo SHA thuộc chủ kho theo ADR-0067. Base thay thế, lease, comment miễn và số đo máy thật cần bằng chứng riêng khi dùng để nghiệm thu ứng viên thật.

Bản ghi verdict_lop.v1 hợp lệ theo python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json, rc 0. Hai bản JSON khớp từng byte, cmp rc 0.

KET_LUAN: changes_requested
