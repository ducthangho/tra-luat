verdict: changes_requested
reviewed_sha: f8912f1c665bf22d295608ff6f636e1e1a4f28a0
spec_sha256: 3eedde13ae6f93441b8ecc8aa4528fc6a2bf31d8a3efbf7884e186ce0cf722d5

Review độc lập đặc tả wp2244 r1. Reviewer OpenAI Codex, GPT-6, phiên Codex qua API và shell Linux. Commit đặc tả có tree 716a5fd119808076530b5342922b753c23905a0f. B là b890a24b26be7a3602904ea2f1eb4107c1aed50e, tree 505e3e6bc915ff01df7fd21033c590ad5ad44200. T là commit mẫu 2799e177eea08dc885637044eb168be808678135, cha trực tiếp là B, tree 34dcd2e7fec21607256b1baedb3c13cd49c0c98b.

# ĐỐI CHIẾU LƯỢT TRƯỚC

Lượt 1. doi_chieu rỗng.

# FINDING

## F01 · P1 · pham-vi-chot-giu-thu-muc · Ranh giới (1), (3)

**T có thể xoá clone mà M chưa đụng tới sau một lần chạm chốt.** Câu ở dòng 50 “từ thư mục không đọc được trở đi, lượt ấy không xoá gì” và câu ở dòng 66 “sẽ chặn việc xoá của cả lượt” bỏ qua đường gỡ .dang-xoa- trong nhánh dành cho mục chưa mang dấu chờ. Mô tả đầu script T dòng 6 lặp lời hứa này.

Bố trí phản chứng bằng đọc mã, chưa chạy. Gọi lịch may --ap-dung với hai --goc-clone có thật. Gốc đầu có (1) clone có .git nhưng chưa có commit, rồi (2) clone chờ đủ hạn với tag chú thích chỉ có ở máy trỏ tới commit đã có trên máy chủ. Gốc thứ hai có (3) .dang-xoa-cu chứa .git và dữ liệu duy nhất, tên không chứa dấu .don-rac-cho-, không bị chốt nguồn chung hay liên kết giữ. Cú pháp lặp gốc có ở ops/don_rac.py:1062, launcher Windows cũng lặp ở dòng 38.

- M bỏ lỗi đọc HEAD ở (1) và không bật hong (may-20270101.py:207–216). Ở (2), kiểm neo qua vì tag bóc được về commit đã có. chot_them sau đó thấy chính đối tượng tag không có trên máy chủ và ném Dung(3) (don_rac.py:873–883,914–926). Lượt xoá thật được gọi ngoài try và M ném tiếp vì có p_goc (don_rac.py:763–787, M dòng 211–212). M dừng trước (3).
- T ghi lỗi (1) và bật hong, rồi giữ (2) mà không gọi chot_them (don_rac.py:771–787). (3) được phân loại là clone chưa mang dấu chờ và vẫn được gọi sau hong. Bộ bọc thấy tiền tố rồi gọi thẳng xoa_cay (don_rac_may_boc.py:186–206), bỏ qua kiểm neo, danh sách giữ, tuổi và sao lưu. T xoá (3), rồi có thể vẫn trả 3 vì (1). Bản sao duy nhất có thể mất; rc 3 không phân biệt hai kết quả vật lý.

Quét cả lớp. Cùng đường gỡ tồn tại với worktree có tên tiền tố này, nếu đứng sau hai mục theo thứ tự worktree trước clone, và với clone có .git còn lại từ một lượt gỡ. Mục sót đã mất .git và được phân loại thư mục thường, hoặc vẫn mang dấu chờ hợp lệ, có chốt hong trước khi vào bộ bọc. r2244e chỉ tạo phần sót không có .git và chạy khi chưa chạm chốt. r2244b không tạo phần sót hay chốt gỡ muộn sẽ dừng M. Mọi đường T bỏ qua một mục chờ hay thư mục thường vốn sẽ làm M dừng sớm cần so với đường tiếp tục có thể gỡ này.

Câu đúng với bản hiện tại: “Sau lỗi ở mục Git chưa mang dấu chờ, công cụ ở chế độ lịch gác mục chờ đủ hạn, thư mục thường và các việc sau vòng xét. Nó vẫn gọi bộ bọc cho mục Git chưa mang dấu chờ, kể cả mục có tiền tố .dang-xoa- mà bộ bọc có thể xoá trực tiếp. Các mục xử lý trước chốt có thể đã bị xoá.” Vá theo lớp bằng cách cho trạng thái cấm xoá chi phối mọi đường có thể gỡ, kể cả phần sót có hoặc không có .git, và chỉ cho phép đường đổi tên sau chốt. Đo cặp M/T, kiểm byte còn lại, biên nhận theo mục và mã thoát.

## F02 · P2 · phan-loai-loi-va-trang-thai-tung-ung-vien · Ranh giới (3)

**Đặc tả gom các tuyến lỗi có cơ chế dừng và biên nhận khác nhau.** Dòng 50 nói M bắt ba loại lỗi “của từng thư mục ở lượt đổi tên” và ghi may.doc_loi, rồi mô tả chốt #1997 như áp dụng cho toàn bộ “thư mục không đọc được”. Dòng 61 của bảng và dòng 6 mô tả đầu script T cũng thiếu điều kiện của chốt. Ví dụ thư mục thường có Issue đã đóng nhưng quét tuổi ném PermissionError: M nuốt lỗi của mục rồi đi tiếp, T dừng ngay ở main. Nếu đó là mục đầu tiên, T có thể không tạo biên nhận. Một Issue không đọc được qua cả hai giao vận lại có đường tự ghi D8.dau rồi tiếp tục.

| Nơi phát lỗi | M | T và đích trong công cụ |
|---|---|---|
| Hàm gốc của clone/worktree chưa mang dấu chờ, lịch không --packet, ném Dung, OSError hoặc UnicodeError | Nuốt; chỉ thêm may.doc_loi nếu hàm chưa thêm mục nào | lenh_may:781–789 ghi mục D8.doc_loi, bật hong, tiếp tục vòng; bình thường cuối vòng ném Dung(3) |
| Cùng lỗi ở Git chưa mang dấu chờ nhưng có --packet | Wrapper nuốt nếu lỗi thoát từ hàm gốc | lenh_may:784–785 ném lại ngay, không ghi mục D8.doc_loi tại đó |
| Thư mục thường, lỗi còn thoát từ hàm gốc như quét tuổi/kích thước | Bắt và có thể ghi may.doc_loi, dù tuyến này có thể xoá thật | lenh_may:775–779 gọi ngoài try; tới main, dừng ngay |
| Mục chờ đủ hạn, lỗi còn thoát từ hàm gốc | Ném lại khi có p_goc | lenh_may:771–774: nếu chưa hong thì tới main như M; nếu đã hong thì lời gọi bị gác |
| Tiền đo, quét nguồn chung, lập danh sách, hoặc lỗi ngoài ba lớp | Tiền đo gương ở trước vòng. Quét nguồn ngoài try của M. Lỗi loại khác không bị M nuốt | Quét nguồn ở lời gọi Git chưa mang dấu chờ có thể chạm chốt ngoài ở công cụ; thư mục thường hoặc mục chờ thì không. Lỗi khác thoát tới main |
| Lỗi được xử lý tại chỗ | Hai bản giữ kết quả từ hàm | Dấu thư mục sai/lỗi đọc Issue ghi D8.dau (946–964); mục chờ không phải cây Git ghi D8.cho_xoa (886–889); OSError ở sao lưu/rename/gỡ ghi loi (934–942,979–985 và wrapper 196–205); Git từ chối neo có thể chỉ ghi D8.neo (914–916). Các đường này không bật hong |
| Lỗi tới main | Cùng công cụ | Dung giữ mã của nó. Ngoại lệ khác ở may trả 3 và in traceback. Biên nhận dừng chỉ được ghi nếu đã có mục. Nếu lượt hoàn tất thì loi cho rc 4, khong_do_duoc riêng lẻ không đủ để trả khác 0 (154–172,1095–1119), giả định ghi đầu ra thành công |

Câu đúng cho dòng 50: “M nuốt ba loại lỗi thoát khỏi hàm gốc trong lời gọi không có p_goc, gồm Git chưa chờ và thư mục thường, và chỉ thêm may.doc_loi khi hàm chưa ghi mục. T chuyển lỗi cho công cụ. Chỉ lỗi thuộc ba loại trên thoát từ lời gọi xử lý Git chưa mang dấu chờ trong lượt không có packet mới kích hoạt nhánh D8.doc_loi. Các đường khác có quy tắc riêng.” Dòng 61 nên giới hạn vế đầu vào clone chưa có commit trong lượt lịch áp dụng, trước các mục kiểm ở r2244b. Vá cả họ câu ở dòng 50, 61, 66 và mô tả đầu script trong cùng revision, dùng điều kiện của #1997 G1/G3, ghi riêng các trường hợp tự xử và dừng ngay, rồi minh hoạ bằng cặp biên nhận ở BẢNG SĂN. F01 xử lý riêng quyền xoá sau khi chốt đã bật.

## F03 · P2 · nghiem-thu-khong-phu-tung-chot · Ranh giới (4)

**Một số ca có thể xanh khi hiệu ứng mà bảng G2 hứa đo đã sai.** Kho riêng ở r2244a có thể mất cả cây mà ca vẫn xanh nếu biên nhận nói đã đổi tên. r2244b có thể xanh dù một đường nạp thiếu tên khác vẫn được phép chạy dọn. r2244c có thể xanh với yêu cầu HTTP sai phương thức hoặc có xác thực. r2244e có thể xanh với lỗi không phải lệch gói, hoặc với tệp còn tên nhưng nội dung đã bị ghi hỏng khi đổi tên thất bại. Đây là lỗ hổng của phép đo mới, dù 18 đột biến chọn sẵn đều bị giết.

| Ca, câu tại đặc tả | Chốt có đo, trong ops/don_rac_test.py | Khoảng trống và câu đúng cho phép đo hiện tại |
|---|---|---|
| a, dòng 60 “clone không ai dùng thì vẫn đổi tên” | 2903–2916 tạo clone --shared và clone --separate-git-dir thật. Hai nguồn phải tồn tại và ghi giu/may.nguon_chung. Clone riêng phải có da_lam/D8.doi_ten và mất đường cũ. | Không tìm đích đổi tên, không so dữ liệu. Một triển khai gỡ clone rồi ghi cùng trạng thái/mã đạt hai khẳng định. Câu đúng: “Hai nguồn còn và có lý do giữ. Ở clone riêng kiểm biên nhận đổi tên và đường cũ không còn.” |
| b, dòng 61 “thư mục nằm ngoài gốc clone thì giữ… công cụ thiếu một tên thì script bọc không nạp” | 2923–2926 đo clone không có commit trong lịch áp dụng, công cụ rc 3, biên nhận D8.doc_loi, trạng thái của một số mục sau đó, và một mục đủ hạn bị xoá trước lỗi. 2927–2934 gọi thẳng handler giả với đường ngoài gốc và thử bỏ chot_them. | Không dựng liên kết/junction qua tuyến liệt kê ứng viên, cũng không đo worktree. Mười một tên khác trong danh sách bảo vệ chưa có đối chứng. Bỏ kiểm một trong các tên đó vẫn xanh. Câu đúng: “Đo handler cho ứng viên clone giả đã có đường ngoài gốc và thử nạp công cụ giả thiếu chot_them.” Nhánh xoá sót có .git sau chốt cũng vắng mặt, xem F01. |
| c, dòng 62 “GET lỗi thì hỏi REST ẩn danh… REST cũng lỗi thì dừng mã 3” | 2940–2967 dùng mock URL, trả/nhận JSON, POST và PATCH không chạm REST, lỗi OSError/ValueError gây Dung(3) trong helper. Gương lệch hai lần rồi thành công, lệch liên tục tới lần ba và lỗi khác chỉ gọi một lần. | Stub chỉ giữ URL, nên không bắt Request đổi phương thức, thêm Authorization hoặc đưa thông tin xác thực khác vào yêu cầu. Không chạy main, nên không quan sát rc tiến trình hay phân biệt tiền đo gương dừng với lỗi đọc Issue tự thành D8.dau. Không kiểm giá trị gương trả về sau thành công, chỉ đếm lần gọi và có/không ném lỗi. Câu đúng: “Dùng mock để đo URL, POST/PATCH, mã ngoại lệ 3 ở helper và số lần gọi gương theo loại lỗi.” |
| d, dòng 63 “mười một bố trí clone: trạng thái và mã giống hệt khi không có script bọc” | 2974–3005 chạy khô hai vế trên 11 clone. Mỗi vế bị buộc rc 3 tại 3000–3001 qua Kho.chay:307–309. tt:324–326 trả cặp (trang_thai, ma) của mục đầu phù hợp. Khẳng định cặp bằng nhau cho từng clone, thêm trạng thái kỳ vọng tại 3002–3005. | Câu đúng khi “mã” là ma của mục hoặc rc chung của **hai lượt chạy khô**. Không có 11 rc riêng và không so toàn bộ biên nhận/ghi chú; nên ghi rõ hai mức so. Không có nhánh xanh do thiếu mục: cả hai tt cùng None sẽ lỗi khi lấy phần tử đầu ở vế trạng thái. |
| e, dòng 64 “phần sửa nằm trong bản sao lưu; gói lệch thì giữ… không đổi tên được thì chưa mất tệp nào” | 3012–3050 kiểm hai clone bị gỡ, nội dung moi.txt trong cả hai tar, một diff.patch chứa +sua, ca lệch làm tiến trình rc 4 và cây còn, phần sót không .git còn khi chạy khô và mất khi áp dụng. Mock lỗi rename đòi PermissionError và một đường tệp còn. | Ca lệch chỉ cần trạng thái loi và tồn tại thư mục, không kiểm lý do lệch hay nội dung còn sau lượt. Bản vá sửa chỉ được tìm bằng chuỗi con, không chứng minh phục hồi đúng byte. Tệp duy nhất ở ca rename lỗi được kiểm bằng exists, một bản ghi đè vẫn xanh. Câu đúng: “Kiểm byte của moi.txt trong tar, chuỗi +sua trong bản vá, tồn tại thư mục lỗi và tồn tại tệp sau lỗi rename.” |

Vá theo lớp bằng cách đo kết quả tại chỗ chịu hậu quả. Đọc cây đích và so byte ở đường đổi tên. Kiểm nạp thiếu từng tên đã khai, kiểm cả điểm gọi thật nếu tiếp tục mô tả liên kết đầu cuối. Quan sát Request và thêm luồng dừng có rc ở r2244c nếu giữ lời hứa đó. Kiểm đúng nguyên nhân lệch, cây còn đủ byte, bản vá phục hồi được, và tệp nguyên vẹn khi rename bị chặn. Thêm đối chứng âm tương ứng. Ghi rõ bên nào đo helper, bên nào đo tiến trình và bên nào đo hiệu ứng hệ tệp.

# BẢNG LỚP

| class_slug | Finding | Trạng thái | Đếm kế thừa + lượt này | Phạm vi đã quét |
|---|---|---|---|---|
| pham-vi-chot-giu-thu-muc | F01 | Mở P1 | 2 + 1 = 3 | Git thường, mục chờ, worktree, thư mục thường, phần sót, nhánh, prune và bản sao cũ |
| phan-loai-loi-va-trang-thai-tung-ung-vien | F02 | Mở P2 | 2 + 1 = 3 | Bắt lỗi theo kiểu ứng viên, chỗ phát sinh, lịch/packet và kết quả biên nhận |
| nghiem-thu-khong-phu-tung-chot | F03 | Mở P2 | 2 + 1 = 3 | A1–A3, ca a–e, nền #1997, đích đột biến, chọn bộ, chứng cứ sẵn |
| xoa-tac-dong-dich-lien-ket | — | Đã quét | 2 + 0 = 2 | Biên lập ứng viên, gốc clone và callback gỡ dùng chung M/T |
| kho-muon-doi-tuong-khong-duoc-giu | — | Đã quét | 2 + 0 = 2 | alternates, gitfile, gốc quét, tra cha và nguy cơ đổi tên nguồn |
| ban-sao-luu-khong-phuc-hoi-du | — | Đã quét | 2 + 0 = 2 | Fast path không diff, đường dựng lại có diff, lệch tar, đường gỡ sót |
| chay-kho-khong-co-bien-ghi-ro | — | Đã quét | 2 + 0 = 2 | Chạy khô phần sót, trạng thái/mã ở d, biên nhận dừng trước/sau mục đầu |
| neo-commit-bi-xoa-cung-clone | — | Đã quét | 2 + 0 = 2 | HEAD, nhánh, stash, tag, blob, commit mất ref và chốt bổ sung trước gỡ |
| pham-vi-tham-quyen-xoa | — | Đã quét | 2 + 0 = 2 | D8/D9, E4/E5, thẩm quyền duyệt băm, lease, merge và chuyển lịch |

0 P0, 1 P1, 2 P2, 0 P3. Ba lớp mở, cả ba tái xuất theo lịch sử kế thừa. Lượt đầu không có lớp mở của lượt trước để tính tỷ lệ đóng. Q5 chỉ đưa ba lớp có finding vào JSON. Các hồ sơ wp1901/wp1995/wp1996/wp1997 và dòng 116 là căn cứ nối lớp. Theo ADR-0068 Q1.7 và ADR-0069 Q3–Q6, cả ba lần xuất hiện thứ ba đòi điều phối dừng vòng vá để xét lại cách làm, với mục sổ mới neo loai=dac_ta luot=1 cho từng slug (một mục có thể chứa cả ba phép đo neo cùng lượt). Chưa chạm ngưỡng lớp lần thứ năm. Đây là lượt Codex đặc tả 1/2 của r1, revision đã review 1/3, chưa có review mã của packet.

# BẢNG SĂN

| Hướng độc lập | Bằng chứng / bố trí | Kết quả hoặc phép đo giao điều phối |
|---|---|---|
| 1. Toàn vẹn nội dung | HEAD và git show của đặc tả, băm hai file vật liệu, A1, mode và ba blob, cha và tree của T | Khớp; diff M–T đúng hai hunk G1. |
| 2. Tập quyền xoá sau lỗi | M 207–216, T wrapper 186–206, core 763–789 và 873–883. Clone hỏng rồi clone chờ có tag riêng rồi phần sót còn .git | **CHỜ ĐIỀU PHỐI ĐO**. So M/T cả đường dẫn, byte, biên nhận và rc. Đảo thứ tự, thử sót mất .git, còn/mất dấu chờ, phần sót worktree. F01. |
| 3. Tuyến ngoại lệ | Đo hiện có: HEAD không đọc được ở r2244b và r1997a. Phân loại F02 theo 775–789, 946–985 và 1095–1119 | **CHỜ ĐIỀU PHỐI ĐO**. So lỗi đọc cây ở clone/worktree, mục chờ, thư mục thường; lỗi trước/sau một mục biên nhận; Dung với packet, OSError/UnicodeError và lỗi đã tự xử. |
| 4. Nguồn chung và đổi tên | r2244a xanh, 3 đột biến nguồn chung/alternates/gitfile bị giết. 2915–2916 chỉ so nguồn còn và tên cũ mất | **CHỜ ĐIỀU PHỐI ĐO**. So byte ở đích clone được đổi tên, và đối chứng gỡ clone với biên nhận giả. Với #2133, đo riêng borrower ngoài danh sách gốc và borrower thực sự đọc được object sau lượt. |
| 5. Đích ngoài gốc và nạp thiếu tên | r2244b xanh trên T, đỏ với M; 2927–2934 chỉ gọi đích ngoài giả và bỏ chot_them | **CHỜ ĐIỀU PHỐI ĐO**. Thử toàn bộ tên khai tại wrapper:52, đường clone thật bị gác trước gọi handler, và phân biệt symlink với junction. |
| 6. Giao vận và số lần thử | r2244c xanh, đột biến REST cho lệnh ghi, gương mọi lỗi và gương hai lần bị giết | **CHỜ ĐIỀU PHỐI ĐO**. Bắt sai verb hoặc header cấp quyền trong Request. Dùng giao vận giả để so rc/biên nhận lúc khởi tạo và lúc đọc Issue của thư mục thường. |
| 7. Tương đương khi chạy khô | r2244d xanh. 11 cặp (trang_thai, ma) theo đường dẫn và hai mã tiến trình đều 3. So cả nhánh neo theo lô và tuổi ngoài .git | Đạt lời khai trong phạm vi hai lượt chạy khô. Bằng chứng là tt:324–326, Kho.chay:307–309 và ca 2974–3005. |
| 8. Bảo toàn dữ liệu khi gỡ | r2244e xanh, hai đường sao lưu chạy thật; ca lệch kiểm rc 4, trạng thái loi, tồn tại đường dẫn; rename lỗi kiểm exists | **CHỜ ĐIỀU PHỐI ĐO**. Kiểm gói lệch đúng lý do và cây vẫn đủ byte, phục hồi hai clone; giữ nguyên byte khi chặn rename. |
| 9. Chọn bộ và không mất ca | So bảng B/T, chạy chon_bo trên đúng đường thêm, tệp .save và file công cụ gốc, gọi loi_phu_thuoc | Chỉ đường mới đổi từ bỏ qua sang chạy; tệp sát tên vẫn bỏ qua và don_rac.py vẫn kích hoạt. Hai bảng phụ thuộc hợp lệ; cả ba bảng kiểm giữ đủ mục và thứ tự cũ. |

# BẢNG ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8. Cây và đối tượng kiểm nêu ở đầu. Đường dẫn trong lệnh dưới đây tính từ gốc sandbox, trừ nơi ghi chạy tại T. Đã đặt TMPDIR vào tmp/ của sandbox cho các lệnh chạy ca. Riêng a1.sh gọi env -i và không truyền lại TMPDIR, nên mktemp bên trong dùng /tmp. Bản clone scratch do A1 tạo chiếm 3,3 MB. Scratch quan sát trong sandbox khi các ca chạy khoảng 25 MB, dưới 1 GB.

| Cổng / nguồn | Lệnh hoặc phép kiểm | Kết quả |
|---|---|---|
| Danh tính đặc tả, tự kiểm | git rev-parse HEAD / git show f8912f1c…:ops/specs/wp2244-r1.md / sha256sum | HEAD đúng. Băm blob và tệp cùng là 3eedde13ae6f93441b8ecc8aa4528fc6a2bf31d8a3efbf7884e186ce0cf722d5. Patch 5e058a03db89e27a158918d246b988d9ae529e78093e35b3d7dd2037c19c5809, M 548c62e8365bb517e0205ef739d535c9bd87755338a4cbd7c99553ab1e991f51 |
| A1, tự chạy | bash a1.sh <cay-T tuyệt đối> b890a24b26be7a3602904ea2f1eb4107c1aed50e 2799e177eea08dc885637044eb168be808678135 <patch tuyệt đối> | passed, rc 0, A1 DAT 34dcd2e7fec21607256b1baedb3c13cd49c0c98b. Khớp do-san/a1.log. Ba mode 100644, blob trên B và T đúng bảng dòng 42–46 |
| A2, ca tập trung, tự chạy song song tại T | python3 -B ops/don_rac_test.py --mot-ca <ID> | passed, rc 0 từng ca: r2244a_giu_kho_dang_cho_dung_chung, r2244b_thu_muc_hong_va_lien_ket_ra_ngoai, r2244c_doc_github_va_guong, r2244d_cung_quyet_dinh_voi_cong_cu, r2244e_sao_luu_va_go, r1997a_gap_thu_muc_hong_thi_chi_doi_ten |
| A2, đối chứng M, tự chạy tại T | Cùng lệnh r2244b, DON_RAC_BOC trỏ tuyệt đối tới may-20270101.py | Đỏ đúng đối chứng, ca rc 3. DO:r2244b_thu_muc_hong_va_lien_ket_ra_ngoai:rc=0 mong 3. Khớp ca-moi-voi-M.log |
| A2, đột biến mới, tự chạy tại T | python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0 | passed, rc 0, 18/18 hạng GIET. Xác nhận bằng số tổng dương, và chay_dot_bien có lần chạy bản gốc trước từng đột biến |
| A2, G1, tự chạy | diff -u <M> cay-T/ops/don_rac_may_boc.py | rc 1 do có sai khác, đúng hai hunk: mô tả đầu tệp và bỏ đúng khối bắt lỗi M 207–214. Các dòng mã còn lại giống nhau. Không có sai khác không khai theo điều (2) |
| A2, lint và khoảng trắng, tự chạy tại T | python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py; git diff --check <B> <T> | passed, rc 0 từng lệnh. Ruff in All checks passed!, diff --check không in |
| Đăng ký và độ đầy đủ B/T, tự kiểm | Nạp bảng trong ops/don_rac_test.py và .claude/dev/ci_dang_ky_test.py hai cây, so mục và thứ tự; gọi chon_bo và loi_phu_thuoc | CA 120 → 125, thêm đúng a–e. DOT_BIEN 342 → 360, thêm đúng 18 tên r2244_. TU_KIEM 15 → 15. Không mất/đổi thứ tự mục. Chọn riêng don_rac_may_boc.py chuyển False → True, đối chứng .save False/False, don_rac.py True/True; loi_phu_thuoc trả [] hai cây |
| Số toàn bộ do-san, bằng chứng giao sẵn | ca.log và dot-bien.log | ca.log có đúng 125 ID của T, tất cả rc 0; sáu mảnh đột biến 60/60 mỗi mảnh, tổng 360/360; tự kiểm 15/15. Số ở dòng 103/122 khớp sổ giao. Log giao không mang lần chạy A3 có TONG: DAT, selftest hay CI trên SHA thật |
| A3, ADR-0072 | python3 ops/don_rac_test.py, python3 scripts/tl.py --selftest, CI PR Linux trên ứng viên thật sau approve | not_run trong lượt review. T là commit mẫu |
| Nguồn phụ thuộc kho | git log --first-parent, merge-base --is-ancestor 3e6a64ec… B | wp1997 đã land và nằm trong B, rc 0. Cây công cụ ops/don_rac.py ngoài write set |
| Kích thước, tự đo | git diff --numstat B T; bộ phân loại ops/lease_publish.py với đúng ba đường dẫn | sensitive. Wrapper +219/−0, test +208/−4, registry +1/−1; tổng +428/−5, 3 tệp, đúng dòng 107 |

**Hiệu lực trần.** Dòng khai ADR-0053 khớp một lần. OID 8ab100793df9831505f495543a74044b91c2c9ab có tệp ADR (rc 0), cha chưa có (rc 128), nằm trên first-parent của B và origin/master **trong snapshot không shallow**. So với trần chọn 6 tệp/450 dòng thêm thì còn 3 tệp và 22 dòng. Dòng ADR-0055 cũng khớp OID có tệp, cha chưa có và first-parent snapshot. Độ mới của origin/master theo yêu cầu vừa fetch chưa được tái xác minh trong lượt offline. Nếu không có xác nhận độ mới từ phía điều phối, áp fail-closed của ADR-0053 tại mốc cần chứng minh hiệu lực, khi đó +428 vượt trần cũ 300 thêm. ADR-0069 Q2 vẫn giới hạn trục đặc tả như BẢNG LỚP, và trục review mã có trần năm vòng/năm lời gọi.

# CHỐT WINDOWS

1. M3 bước 1 không khớp. Packet đưa Python và bảng đăng ký CI vào kho, thuộc làn thường.
2. M3 bước 2 khớp ngay tại .claude/dev/ci_dang_ky_test.py, các dòng mã mới có os.name, subprocess, encoding=, pathlib, và khai báo windows: required ở dòng 26. Kết luận **required**. Dừng phân loại ở bước 2.
3. Đo Windows native B/T, Windows CI, full mutant audit và CI hậu merge đều **not_run** trong lượt này, theo miễn cấp kế hoạch do chủ kho được nêu ở dòng 36, #2100 comment 8148417511. M9 cũng phân loại full_mutant_audit **required** vì đổi .claude/dev/** và Python dưới ops/. Miễn theo đúng bước/cổng, giữ nguyên kết quả chưa chạy. Khi có ứng viên thật được approve, hồ sơ cần neo miễn đến đúng SHA hoặc mốc hậu merge tương ứng và đúng cổng/bước, gồm K6/K7 khi áp. Hồ sơ offline chưa có readback của các neo đó. Các bước M3(a)–(c) chưa có bằng chứng xanh.

# NGOÀI RANH GIỚI

Chuyển nợ #2133 theo đề bài.

- M/T cùng dùng tên .dang-xoa- như dấu đã sao lưu và gỡ trước khi hỏi tuổi, danh sách giữ, neo hay gói sao lưu. Gốc clone có một thư mục bình thường mang tiền tố này có thể bị gỡ dù chưa từng qua sao lưu. Đây là giới hạn có sẵn. F01 chỉ tính phần thay đổi có thể đưa T tới đường gỡ trong khi M dừng trước nó.
- M/T cùng quét nguồn chung thiếu bắt lỗi và dựa vào gốc được khai; công cụ gốc có mặc định kho/work, còn wrapper dùng danh sách trống khi không truyền gốc. Mục dùng chung nằm ngoài gốc khai hoặc topology không đọc ra từ gitfile/alternates hiện có thể sót. Đổi tên một nguồn chưa nhận ra có thể làm hỏng đường truy cập đối tượng của kho mượn.
- M/T cùng dùng chmod trong callback gỡ, có thể tác động metadata đối với tệp chỉ đọc có liên kết chung, và cùng có giới hạn đường dẫn/reparse/hạ ưu tiên trên Windows. Chưa đo Windows theo miễn cấp kế hoạch.
- Nhánh sao lưu không diff đo nội dung tệp chưa theo dõi/link nhưng không suy ra phục hồi toàn bộ metadata. Kiểm neo theo lô, tuổi qua os.walk và fallback REST cũng là mã giữ nguyên. Những ca mới có thể kiểm đúng lời hứa hẹp của chúng mà không giải quyết toàn bộ hành vi cũ. Việc chuyển launcher, tải công cụ và đổi lịch thuộc phần 2–3.

# GHI NHẬN

- Ở cách dùng lịch thông thường, tên .dang-xoa- vừa là marker phục hồi vừa có thể là tên dữ liệu thật. Nhận diện chỉ bằng tiền tố có thể xoá dữ liệu duy nhất không có bản sao. Ranh giới loại cơ chế cũ này khỏi việc chặn riêng, nhưng hậu quả đáng ghi rõ khi xem quyết định chuyển hai máy. Phần làm thay đổi tập đối tượng có thể bị xoá đã ghi thành F01. Dòng 66 là quyết định hoãn đổi lịch đến phần 3 và lời khai về 2/3 thư mục lỗi từ biên nhận máy, chưa có biên nhận gốc trong bundle để tự kiểm con số.
- Dòng 31–40 nêu nguồn #2244, Mission #1506, hai máy và nguồn miễn. Issue đính kèm xác nhận mô tả việc được giao, còn duyệt đóng băng đúng băm, cấp lease và duyệt merge đúng SHA cần biên nhận theo từng mốc. Theo ADR-0067 và D8 của ADR-0070, giữ phân loại sensitive, xử lý E4 theo hậu quả vì mã sẽ được đưa vào đường xoá thật trên máy. ADR-0070 D9 là ngoại lệ cho xoá ref theo D5 và tạo tag lưu trữ, không phải quyền xoá thư mục. Thay đổi bảng phụ thuộc chỉ thêm điều kiện chạy test, không đổi người được cấp quyền hoặc mã cổng cấp lease/merge. Kết luận E5 không chạm. Review chỉ đọc không phải cấp quyền chạy lịch. Nhà cung cấp Antigravity và vai trò áp patch là lời khai của đặc tả; T mẫu chưa chứng minh phiên executor/assurance của ứng viên thật.
- Các mục objective, G1–G3 và định lượng khớp phạm vi ba tệp, năm ca và 18 đột biến. Bảng mục tiêu dòng 63 khớp phép so đã mô tả ở F03; các câu rộng khác được sửa theo F01–F03. Nếu dùng B muộn hơn, A1 sẽ dựng đúng patch trên B ấy, nhưng cần rà lại hành vi công cụ phụ thuộc và đo A2 trên T mới vì đóng băng ba blob không ghim ops/don_rac.py.
- Không có lần chạy mới cho bố trí CHỜ ĐIỀU PHỐI ĐO. Không suy kết quả A3 từ sổ có sẵn. Kiểm cuối ba checkout không hiện tracked, untracked hoặc ignored thay đổi và HEAD/tree vẫn đúng.
