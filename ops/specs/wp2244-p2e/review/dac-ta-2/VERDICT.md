verdict: changes_requested
reviewed_sha: 3becab39c75ba8d186929591f910f17647c96355
spec_sha256: 714fcf96438ec76bcead7aa35a439c7dd843cef21be788b2e607c45aeef305db

# Review đặc tả wp2244-p2e r2

Reviewer `openai_codex`, họ `gpt`, phiên Codex API với shell cục bộ Linux. HEAD hồ sơ và SHA-256 của cả blob lẫn tệp đặc tả khớp. B `0ebd9fb76bb022c948828cd01e5e3484403f527d`, T mẫu `ece76826f91545aaf250a73bd64d2a868e57f3d4`, tree T `aa1de965c00a47d72b1e9365c567a76588e5d176`. Cha duy nhất của T là B. A1 đã in `A1 DAT` với T và `A1 DO` với đối chứng B.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn PROTOCOL §8 | Bằng chứng và phạm vi còn lại |
|---|---|---|
| F01 | **ĐÃ VÁ THẬT** | Tự chạy `r2244g_xem_ben_trong_dung_pham_vi_go` với Python 3.13 và 3.11, cả hai rc 0. `ops/don_rac_test.py:3195–3197` có marker dưới `.git` của chính nó, 3204–3220 tạo hai lỗi riêng và so bằng `is`. Với bọc B, g rc 4 vì chưa có hàm, đúng điều A2 khai. |
| F02 | **VÁ HỜ** | Tự chạy h trên hai Python, cả hai rc 0. `soi12.py` trên T cho ba mẫu index bằng HEAD (skip, assume, không cờ) đi tiếp ở lượt khô, rồi `da_lam` với `a/note.txt` trong tar. Mẫu đã add rồi thay tệp bằng thư mục vẫn `giu / may.sua_bi_che`. Hai mẫu mang cờ cùng script với bọc r1 đã được đo lại và đều bị giữ ở cả hai chế độ. Dòng 220 sửa đúng trường hợp thư mục ở chính tên tệp. Biến thể đường dẫn có liên kết ở tầng cha còn gặp cùng lỗi phân loại, trình bày ở F02. |

## ĐỐI CHIẾU CÁC CÂU TRONG ĐẶC TẢ

| Dòng | Đối chiếu |
|---|---|
| 1–28 | Dòng khai OID, revision 2/generation 1, danh tính các vai và hai tệp write set khớp hồ sơ. Môi trường Linux cho phép đo tập trung. Hai khai báo `required` đi kèm miễn trừ riêng như dòng 38. |
| 30–39 | Sổ tách p2d và sổ xét lại 1 có trong snapshot. Đối chiếu với T r1: script bọc +1/−1 ở `vang`, test +12/−7. B là mốc đã giao và blob lõi đúng mốc. Các trích dẫn chủ kho, thời hạn lịch và phân công là dữ kiện hồ sơ. |
| 41–209 | Dùng A1 dựng lại cây từ B cộng bản vá đã băm. Diff bọc nhúng, tệp `khac-boc.diff` và phần bọc trong patch trùng nhau. Các mô tả luồng kế thừa về đổi tên, lỗi đọc, REST GET, gương, hỏi ref theo lô, tuổi và đường sao lưu ngắn khớp các hàm tương ứng. |
| 213–215 | Lõi 764–779 quyết định có chuyển ứng viên cho bọc. Bọc 265–273 ưu tiên liên kết và nguồn dùng chung, sau đó giữ phần sót ở cả hai chế độ. B từng dùng `a.hong` và đi đến `xoa_cay` khi áp dụng mà cờ chưa bật. Công cụ vẫn dùng danh sách `hong` của nó. |
| 216, 223, 225–230 | Bọc 55–70 xét tên trước stat và miễn đúng `.git` của clone/worktree ở gốc. Lõi 917–939 gọi chốt Git ở lượt đủ hạn trước sao lưu. Lõi 946–974 hỏi tuổi rồi bọc hỏi P1 khi tuổi đạt, trước xét kích thước. `finally` 252–257 trả lại hàm tuổi của bọc trên nhánh thường, giữ và ném lỗi. Lỗi từ chốt ở nhánh thực sự xoá đi ra ngoài trước lưu/gỡ. Các giới hạn về định tuyến gốc, tuần tự và thời điểm phù hợp đoạn gọi. |
| 217–222, 231–234 | Bọc 211–236 thực hiện ba nhóm, giữ gitlink trước khi xét nội dung và dùng hai index dựng mới cùng bản chép để so. Cơ chế xử lý thư mục thế chỗ tại chính đường tệp đã được đo. Câu về tệp thật còn trên đĩa có khe hở ở F02. `soi11` xác nhận hai mẫu xung đột ba stage được giữ. Giới hạn về nội dung, stage xoá, cấu hình và reflog được đối chiếu với đường Git và bản sao lưu. |
| 235, 237–245 | Số lượng, neo và ID so với B khớp. b/e xác nhận giữ và sentinel/thư mục con. f/h/i dùng ảnh cây và index, g kiểm trực tiếp marker, junction giả và đồng nhất đối tượng lỗi. Đối chiếu chi tiết từng ca ở Bảng săn. |
| 247–259 | Áp bốn vế thực chất. Giữ nguyên phạm vi G2/G3/G4, gốc nằm dưới thư mục sao lưu, lệnh backup thiếu dấu `--` và triển khai lịch phần 3 theo hồ sơ. |
| 261–293 | A1, A2, áp dụng ADR kích thước, thẩm quyền và số lần kế thừa được đối chiếu ở các bảng dưới. Số máy lấy từ hồ sơ. Các ca native Windows, junction thế chỗ và A3 dành cho điều kiện nêu trong đặc tả. |

## FINDING

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Điều nghiệm thu (2), (3)

Dòng 219 hứa chỉ giữ ở nhóm thứ hai khi **tệp theo dõi còn trên đĩa**. `ops/don_rac_may_boc.py:218–222, 231–232` kiểm kết quả `lstat` của tên đầy đủ, sau khi so hai diff. `lstat` không đi theo liên kết ở thành phần cuối, nhưng đi theo liên kết ở các thành phần cha. Một tệp ở đích ngoài có thể làm `vang` trả sai dù mục theo dõi bên trong ứng viên đã vắng.

Bố trí tĩnh trên Linux: clone tới hạn có `d/a` theo dõi, index bằng HEAD và đánh dấu `skip-worktree` hoặc `assume-unchanged` trên `d/a`, không bật sparse checkout. Đưa `d` ra ngoài ứng viên và tạo symlink `d` tới thư mục ngoài vẫn có tệp thường `a`. Cho các mục qua ngưỡng tuổi. Đối với Git, symlink ở thành phần cha làm đường tracked `d/a` trở thành đường đã mất, còn symlink `d` được xét ở tên riêng. Khi cờ cũ che tên `d/a`, index mới thấy tên bị xoá, index cũ không kể tên, và `lstat(d/a)` lại thấy tệp thường ở đích. Chốt có thể ghi `may.sua_bi_che` ở mọi lượt tiếp theo. Bản tracked còn ở HEAD, symlink có đường tar tệp chưa theo dõi của B, và gỡ symlink con để nguyên thư mục ngoài. Cùng cơ chế áp dụng khi đích của symlink nằm trong ứng viên và tệp đó đã có đường gói riêng. Khi đích không có `a`, `lstat` trả đường vắng như yêu cầu. Một symlink ở chính tên tệp theo dõi vẫn có thể là nội dung Git cần giữ. **CHỜ ĐIỀU PHỐI ĐO** cặp B/T, tên trong từng diff, biên nhận, tar và cây đích. Kết luận về biến thể tầng cha là đối chiếu ngữ nghĩa đường dẫn với mã, chưa có biên nhận thực nghiệm.

Câu mô tả đúng mã hiện tại: nhóm thứ hai nhận tên trong hiệu hai diff nếu `lstat` không trả kiểu thư mục hoặc lỗi kiểu vắng, kể cả lúc việc phân giải thành phần cha dẫn sang một tệp ở đích liên kết. Vá theo lớp bằng cách phân loại sự vắng theo đường tracked như Git xét, kể cả khi một thành phần cha đã trở thành liên kết hay mục không phải thư mục. Có thể dùng trạng thái thay đổi từ diff sạch để phân loại xoá, giữ chính sách an toàn với lỗi đọc và tiếp tục xét bản staged bằng chốt riêng ở dòng 235. Thêm đối chứng tệp tracked còn thật, symlink ngay tại tên tracked, liên kết thay cha với bản index bằng HEAD và cùng bố trí có blob staged riêng. Kiểm tag junction trên Windows riêng vì Git và Python phải đồng ý về kiểu đường dẫn.

## BẢNG LỚP

| `class_slug` | Kết quả lượt 2 và số lần |
|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 đóng. Đã quét b/e/f/g/h/i, khẳng định đối chứng và phép đột biến, khả năng phân hạng lỗi và cách đo chế độ Windows. Kế thừa 2, r1 thêm 1, tổng 3. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 P2 mở. Quét gitlink, hai cách so HEAD, bản staged, xung đột, split/sparse, tên lạ, thư mục thế chỗ và liên kết ở tên tệp hoặc tầng cha. Kế thừa 2, r1 và r2 mỗi lượt thêm 1, tổng 4. Các biểu hiện nợ P3 từ p2d ghi bên dưới. |
| `pham-vi-chot-giu-thu-muc` | Kế thừa 2. Quét cả P0, P1, hai điểm gọi, định tuyến gốc, ưu tiên và chốt tuổi. Các ngoại lệ p2d nằm ngoài ranh giới. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien`, `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai` | Mỗi lớp kế thừa 2, lượt này không cộng. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan`, `dem-lop-ke-thua`, `lich-so-ban-chep-khong-chinh-xac`, `so-dem-thay-doi-bang-ca` | Mỗi lớp kế thừa 0, lượt này không cộng. |

Ba bản Q5 của p2d đều chứa ba lớp `nghiem-thu-khong-phu-tung-chot`, `ban-sao-luu-khong-phuc-hoi-du`, `pham-vi-chot-giu-thu-muc`. Chúng có 2 lần kế thừa từ p2c và 3 lần ở p2d. Bảy lớp khác mang 2 lần nhưng không xuất hiện thêm trong ba bản ghi p2d. Q3 chuyển mỗi lớp trong mười lớp ấy sang p2e với 2 lần, không cộng thêm F08 khi gộp. Sổ `so-xet-lai-1.yaml` neo hai lớp xuất hiện ở r1. Lượt này đóng 1/2 lớp mở của lượt trước, đúng 50%. Q4.2/Q6 cần mục sổ mới neo lượt 2 nếu đi tiếp. F02 là cùng ID qua hai lượt, vì vậy phải xét ngay chốt ID lặp của Q4/ADR-0043 trước khi lập vòng vá mới.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng | Bố trí còn chờ |
|---|---|---|
| 1. P0 sau lỗi và hai ưu tiên | b có lỗi đọc từ ứng viên trước, xác nhận mục sau bị chặn và đọc sentinel của phần sót. e kiểm cùng thư mục con ở lượt khô và áp dụng, đồng thời đòi dấu `may.phan_sot`. Bọc B đỏ b/e. T bọc 265–273 giữ phần sót sau liên kết/nguồn chung, lõi 764–779 có thể trả sớm. | **CHỜ ĐIỀU PHỐI ĐO** phần sót thật chứa hậu tố chờ và metadata bị gỡ dở, phần sót là nguồn chung, và gốc chồng xuất hiện qua hai đường. |
| 2. P1 ở gốc và lồng | f giữ clone chứa clone, thư mục thường chứa worktree đã đăng ký, marker tên lạ, `.GIT` và link treo ở gốc. Clone, worktree sạch và thư mục thường là đối chứng xoá. g có marker lồng cả bên trong metadata được miễn. Bọc 62–70 duyệt theo tên, so tên gốc trước khi đi sâu. | **CHỜ ĐIỀU PHỐI ĐO** worktree tới hạn chứa repo con, cửa sổ tạo marker khi đang quét, và thư mục già có marker nhưng vượt giới hạn kích thước. |
| 3. Links, junction và lỗi đọc | g dùng symlink thật tới cây có marker, junction giả, và xác nhận đúng hai đối tượng lỗi stat/mở. Chốt xét chính tên liên kết trước stat. Bọc 69 bỏ tag junction, dòng 48 gỡ clone và lõi 695 giao worktree cho Git. | **CHỜ ĐIỀU PHỐI ĐO** junction Windows ra ngoài, về tổ tiên, chính nó mang tên marker, cả nhánh clone/thư mục thường lẫn worktree. Kiểm cây đích sau gỡ và mã lỗi thực của scandir. |
| 4. Thứ tự và trả hàm tuổi | Lõi 946–974, bọc 252–257. f kiểm thiếu dấu `D8.dau`, lọc packet 7, mục cuối `zz-packet-7` và biên nhận ra tệp. Cả trả sớm, giữ vì tuổi, `Giu`, lỗi I/O đều chạy `finally` và trả hàm `con_moi` đã bọc dùng bình thường. | **CHỜ ĐIỀU PHỐI ĐO** định danh `m.con_moi` trên cùng instance sau từng đường, với lỗi thật và sau đó một clone sạch. |
| 5. Bản staged, stage xung đột và dạng index | `ls-files -s -z` xuất mode/OID/stage/tên với NUL, cả tên lạ. `update-index -z --index-info` nhận đúng định dạng stage; thứ tự các stage của một đường unmerged có thể đổi nhưng không có entry stage 0 đồng thời trên cùng đường. `ls-files` mặc định mở rộng sparse directory khi không dùng `--sparse`. h/i đo gitlink và năm mẫu staged; `soi10` giữ split-index plus staged, sparse đã add rồi trả, tên bắt đầu gạch có byte lạ và LF, đồng thời không thấy đổi byte index ở lượt khô. `soi11` giữ hai mẫu stage 1/2/3. | **CHỜ ĐIỀU PHỐI ĐO** sparse-index cone có entry thư mục thật, split-index do `core.splitIndex` với cả shared index, index rỗng có checkout, cặp stage 1/2, 1/3, 2/3, xung đột file/thư mục, và gitlink ở stage khác 0. |
| 6. Phân biệt tệp vắng, thư mục thế chỗ và liên kết | h đọc tar của mẫu theo dõi bị thay bằng thư mục. `soi12` so B/r1/T, T giữ đúng mẫu có blob khác HEAD, ba mẫu còn lại được dọn và đọc được tên trong tar. F02 quét trường hợp đường tracked vắng nhưng `lstat` đi theo liên kết của cha. | **CHỜ ĐIỀU PHỐI ĐO** riêng F02 trên B/T với cuối đường là tệp, đích không tồn tại, symlink tracked ở chính tên, index khác HEAD, junction thế cha và quyền truy cập lỗi. |
| 7. Tên trùng ref, rename, ITA, tên mới | h có clone sạch chứa `HEAD`, rename đã stage, staged file mới và file mới mang tên cũ. Dòng 3138–3139 đọc patch, i đọc hunk staged đối chứng và blob trong năm bố trí giữ. `soi10` cho `add -N`, `rm --cached` và không index đi tiếp ở lượt khô. A2 bọc B đỏ ở h/i. | **CHỜ ĐIỀU PHỐI ĐO** ITA rỗng và ITA kèm cờ, rename rồi xoá/sửa đích, tệp tracked bẩn tên `HEAD` hoặc bắt đầu gạch, chạy áp dụng từng mẫu độc lập rồi đọc patch/tar. |
| 8. Ảnh cây và tín hiệu kiểm | f/h/i so ảnh, mã lý do và byte index, gồm index worktree ngoài cây. f/h kiểm đối chứng biến mất cả tên đổi và tên cũ, i kiểm `da_lam`, mất tên ứng viên và hunk trong patch như bảng. g kiểm `is` cho lỗi và marker trong `.git` gốc. Hai phiên bản Python và đối chứng B xác nhận có đường chạy thật. | **CHỜ ĐIỀU PHỐI ĐO** byte index của clone con nằm dưới thư mục/clone cha, vì helper `cay_du` loại mọi đường có hậu tố `.git/index`. Mẫu e có thư mục con, b mới có sentinel byte. |
| 9. Trạng thái đĩa theo lượt | Lõi 749–789 xử lý theo thứ tự danh sách; 924 lấy status trước chốt, 934–939 mới lưu/gỡ. Bọc 223/229 đọc index ở hai thời điểm. | **CHỜ ĐIỀU PHỐI ĐO** concurrent stage hoặc thay cây giữa các điểm đọc và chuỗi gốc chồng có ứng viên sau mang reflog riêng. |
| 10. Mốc tài liệu và máy | Đã đối chiếu băm, blob, đăng ký, numstat, hồ sơ tách và miễn. DESKTOP ghi 0 phần sót, 10 marker lồng. | **CHỜ ĐIỀU PHỐI ĐO** số ASUS, số bản staged riêng hai máy, nguồn xác nhận ref vừa fetch, và neo kiểm/miễn trên SHA thi công. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18 và 3.11.18, Ruff 0.17.8. Các lệnh dùng `TMPDIR=$PWD/tmp` từ gốc sandbox. Riêng A1 dọn biến môi trường bằng `env -i`; hai kho shared tạm của A1 nằm dưới `/tmp`. Dữ liệu tạm trong sandbox quan sát khoảng 68 MiB khi các phép chạy đồng thời, 2,1 MiB sau các lần chạy. Công việc trong ba cây là chỉ đọc.

| Cổng hoặc phép đối chiếu | Lệnh và kết quả |
|---|---|
| Neo đầu vào | `git -C cay-kho rev-parse HEAD`, `git show <SHA>:ops/specs/wp2244-p2e-r2.md` và `sha256sum` trên blob lẫn tệp cho đúng neo ở đầu verdict. Tree hồ sơ `95e9601f037e9f89b65e66407bf2220b11404700`. Patch SHA-256 `0016f1aa90eee7bcdb54fc3df191df6365732cd5fc1f4130007982ad2b76b63e`. Blob lõi tại cả B/T là `2583802d1ca5891f94890b302071bc61483c93ee`. |
| A1 và đột biến | `bash cay-kho/ops/specs/wp2244-p2e/a1.sh <cay-T tuyệt đối> <B> <T> <bản vá tuyệt đối>` **passed**, rc 0, `A1 DAT aa1de965c00a47d72b1e9365c567a76588e5d176`. Thay T bằng B, rc 0 theo hợp đồng stdout, in `A1 DO: T co cay e3a7042475d7b72687480f7fbb84d30f308b4bde, dung ra aa1de965c00a47d72b1e9365c567a76588e5d176`. |
| A2 · chín ca từng ID | `python3 -B ops/don_rac_test.py --mot-ca <ID đầy đủ>` và `/usr/bin/python3.11 -B ops/don_rac_test.py --mot-ca <ID đầy đủ>`. a, b, c, d, e, f, g, h, i đều rc 0 ở hai Python, **passed 9/9 + 9/9**. Lần gọi ban đầu dùng tiền tố ID bị CLI từ chối với rc 2, đã thay bằng ID đăng ký đầy đủ và đo lại tất cả. |
| A2 · đối chứng bọc B | `cmp do-san/boc-M.py cay-B/ops/don_rac_may_boc.py` rc 0. Chạy runner T với `DON_RAC_BOC` đúng tệp đã so, b/e/f/h/i rc 3 với `DO:<ID>:`, g rc 4 thiếu `ben_trong`. b thấy `D8.doc_loi` ở phần sót, e thấy `se_lam`, f/h/i thất bại ở mẫu giữ. **passed** theo tiêu chí đối chứng A2. |
| A2 · compile và đột biến | `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py`, chạy song song, **passed** rc 0, `112/112`. `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` từ T, **passed** rc 0, `43 / 43`, không có dòng `XAU`. Runner yêu cầu bản gốc xanh trước và đúng `DO:<ID>:` với mutant. |
| A2 · kiểm rẻ | `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py`, **passed** rc 0, `All checks passed!`. `git -C cay-T diff --check <B> HEAD` **passed**, rc 0, stdout rỗng. |
| Đăng ký | Import hai mô-đun bảng với `-B`. CA 125→129, thêm đúng f/g/h/i. DOT_BIEN 362→385, thêm 25, bỏ `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong`, chỉ đổi mục có sẵn `r2244_nuot_loi_thu_muc`. Nhóm `r2244_` 20→43, TU_KIEM 15→15 với các mục trùng. |
| Bố trí có sẵn | `python3 -B ../do-san/soi9.py`, `soi10.py`, `soi11.py`, `soi12.py` từ T đều rc script 0. `soi10` có lượt áp dụng nội bộ rc 4 ở sparse bẩn rồi chạy lại, nên hàng trống không xác nhận gói ở lượt đầu. `soi11` giữ stage và byte index. Với `soi12`, T gỡ ba mẫu có blob index bằng HEAD và thấy `a/note.txt` trong tar, giữ mẫu khác HEAD. Chạy đúng script với bọc r1 lấy từ commit mẫu `41621c12b54d84a8b49cbaa4aa8bffe8ed0d9182` cho hai mẫu mang cờ bị giữ quá mức ở khô và áp dụng. Với bọc B, ba mẫu index bằng HEAD đã mất thư mục sau áp dụng, biên nhận không còn ở lần gọi lại, mẫu staged còn và báo lỗi dựng gói. |
| Kích thước ADR-0053 | `git diff --numstat B T` cho bọc +84/−22, test +227/−7, tổng **2 tệp, +311/−29**. Classifier `_tinh_lop_tu_write_set` trả `sensitive`. Có đúng một dòng khai. OID land `8ab100793df9831505f495543a74044b91c2c9ab` chứa ADR (rc 0), cha thứ nhất chưa có (rc 128), ref `origin/master` trong snapshot không shallow bằng B và đi qua OID trên first-parent. Đạt trị số 6 tệp/+450. Độ mới của fetch **chưa xác nhận** trong lượt ngoại tuyến. Theo điều khoản fail-closed, khi thiếu xác nhận ref vừa fetch thì áp 3 tệp/+300, vượt 11 dòng. Giữ mục này cho xác nhận thẩm quyền, không tính thành finding hành vi. |
| A3 và kiểm sau review | **not_run** với `129/129` ca, `385/385` đột biến chính, `15/15` tự kiểm đầy đủ, `tl.py --selftest`, CI Linux. ADR-0072 xếp các phép đó sau approve. Windows native, CI Windows, full mutant audit và CI hậu merge **not_run** theo miễn chủ kho. Bằng chứng hiện neo T mẫu. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 dành cho PR làn lưu trữ M8. Patch nghiệm thu sửa hai tệp Python thực thi của lịch.
2. Dừng tại bước 2 với **`required`**. Có cả `windows: required` trong đặc tả và dòng mới chứa `os.name` trong ca f.
3. Bằng chứng native và CI Windows ở lượt này là **owner_waived** theo lời giao và nguồn miễn dòng 38. Chưa có cặp chạy B/T hoặc danh sách kết quả native cho M3(a)–(c). Việc neo miễn trên SHA thi công thuộc hồ sơ khi có ứng viên. Miễn full mutant audit và CI hậu merge được xét riêng theo M9.
4. Đọc mã Windows: `dai` thêm tiền tố đường dài với đường cục bộ và giữ nhánh UNC kế thừa. Dòng 68–70 dùng no-follow và loại tag junction. Dòng 220 dựa vào kiểu thư mục của mục junction ở vị trí cuối. P2 lấy index worktree qua `rev-parse --git-path index`, và tách tên bằng NUL. Ca f dùng marker phần sót thay `.GIT` ở hai mẫu Windows, g dùng junction giả, f/g dùng helper phân hạng WinError 1314, h đọc `core.filemode`. Junction thực, đường đi qua junction cha và Git for Windows nằm trong Bảng săn.

## NGOÀI RANH GIỚI

- **P3 p2d F01 · `pham-vi-chot-giu-thu-muc`.** Phân loại `.GIT` trên ổ không phân biệt hoa thường, kho trần lồng, metadata riêng và thứ tự mục sau là giới hạn đã công bố. Cây con có một mục đúng tên `.git` có thể bị giữ theo hợp đồng marker ngay cả khi marker chỉ là tệp hay link.
- **P3 p2d F02 · `ban-sao-luu-khong-phuc-hoi-du`.** Stage xoá, `rm --cached` và trạng thái riêng của intent-to-add thuộc giới hạn nội dung. Trường hợp sparse bẩn có thể bị đường backup B giữ vì dựng lại lệch. Lượt `soi9` cũng thấy byte index của worktree đổi ở đường backup khi các entry vẫn giống. Reflog và object không ref là giới hạn đã công bố.
- G2/G3/G4 và gốc clone nằm trong thư mục sao lưu thuộc #2133 hoặc đường dọn gói cũ. Dấu `--` thiếu ở lệnh backup B giữ với lỗi khi clone bẩn có tệp `HEAD`. Tên **untracked** có byte lỗi UTF-8 còn gặp `decode("utf-8", "replace")` ở lõi 574–578.
- Mã `may.phan_sot` thuộc ứng viên đã tới bọc và qua hai ưu tiên. Một tên phần sót có hậu tố chờ xoá có thể dừng ở lõi theo quy tắc chờ hoặc lỗi đọc trước đó. Triển khai lịch và `chay-may.ps1` thuộc các gói đã nêu.

## GHI NHẬN

- Ranh giới chấm từng ứng viên trên cùng trạng thái đĩa có thể che hậu quả mất dữ liệu trong một lượt bình thường có gốc chồng. B có thể gỡ cha trước, làm kho lồng đã lên danh sách lỗi đọc rồi chặn ứng viên sau. T giữ cha nên kho lồng còn đọc được; một ứng viên sau có thể bị gỡ dù chỉ reflog còn giữ commit riêng. Dòng 227 chấp nhận tác dụng lên thứ tự xét, dòng 234 loại reflog. Đây là đường suy từ lõi 749–789, **CHỜ ĐIỀU PHỐI ĐO**.
- ADR-0070 D8 yêu cầu neo máy chủ, tuổi, sao lưu ngoài ứng viên và đọc lại khi có sửa. D9 miễn E4 cho các thao tác ref/tag cụ thể. Packet khai E4 cho mã gỡ checkout thật theo lịch, E5 không bị đổi. ADR-0067 QĐ2/QĐ4/QĐ5 đặt việc duyệt băm, cấp lease và duyệt merge neo SHA ở chủ kho trong phạm vi này. HEAD hồ sơ ghi đặc tả chưa đóng băng/chưa đẩy. Thẩm quyền và miễn được đọc từ snapshot và lời giao, chưa đọc lại Issue. Lượt review chỉ ghi kết quả.
- Các phép đo xác nhận A1 và A2 của cây mẫu. F02 còn mở theo ngữ nghĩa đường dẫn và cần phép đo riêng đã nêu. Các HEAD và cây được kiểm lại, trạng thái tracked, untracked và ignored đều sạch.

- `kiem-verdict dac_ta-2.json --truoc …/dac_ta-1.json` rc 0. Hai bản JSON khớp từng byte, SHA-256 `af151363f26cd0f995ad81498e503e51a544903fe2652c77cee77580c168b142`, giờ UTC `2027-01-01T12:19:26Z`.

KET_LUAN: changes_requested
