verdict: changes_requested
reviewed_sha: f5c41a3769f79af56e625eb3d4f09daa2adb2745
spec_sha256: 6425b50e1a762e4cb42772081c63d501d2ffa2c93d8f6fc6b434fbf349b1ed16

reviewer: openai_codex / GPT-6
execution_surface: Codex API, shell Linux cục bộ
transport: trực tiếp qua sandbox

## XÁC MINH ĐỐI TƯỢNG

HEAD của `cay-kho` và SHA-256 byte của đặc tả r3 khớp hai neo ở đầu tệp. B `0ebd9fb76bb022c948828cd01e5e3484403f527d`, cây `e3a7042475d7b72687480f7fbb84d30f308b4bde`. T mẫu `35139ab75b122c512f824a1510bd449ee08d6c62`, cây `49151aaa734b67c09ffa40d9422b4dce93f3512a`. A1 trên T in `A1 DAT`, thay T bằng B in `A1 DO`, cả hai rc 0 theo hợp đồng stdout. Ruff và `git diff --check` rc 0.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Nhãn PROTOCOL §8 | Bằng chứng reviewer tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | `r2244f/g` rc 0. f giữ kho lồng, phần sót, symlink `.git` treo và tên `.GIT` ở gốc trên Linux. Bọc 62–70, 245–257 giống từng byte r2. Phân loại trên ổ không phân biệt hoa thường và quan hệ ứng viên trong cùng lượt vẫn do lõi 749–789 chi phối. Dòng 225–226 của r3 khai hai giới hạn này. P3 ngoài ranh giới. |
| F02 | **VÁ HỜ** | `r2244i` rc 0. Chạy lại `soi10.py`: ba mẫu xoá khỏi index đi tiếp ở lượt khô, byte index giữ nguyên. Bọc 223–235 vẫn chỉ dựng từ mục hiện diện; dòng 230 loại trạng thái stage xoá khỏi hợp đồng. P3 ngoài ranh giới. |
| F03 | **ĐÃ VÁ THẬT** | `r2244f/g/h/i` đều rc 0. f thay cả hai mẫu `.GIT` trên Windows, f/h/i đo byte index, kể cả index worktree ngoài cây, i đọc blob và patch đối chứng, g xác minh marker theo tầng và thông báo riêng của hai lỗi. F05 thuộc cùng lớp nghiệm thu nhưng khác biểu hiện. |
| F04 | **ĐÃ VÁ THẬT** | `r2244h` rc 0. Hai mẫu sửa nội dung sau add ở 3097–3099 đi qua nhánh giữ và phép đọc `git show :a` sau từng lượt ở 3131–3133. Hai mẫu quyền ở 3100–3108 và 3128–3132 phân nhánh theo `core.filemode` của chính clone, gồm mẫu ép false và đo xoá đối chứng. Mẫu quyền Linux bật còn kiểm quyền 0755 sau từng lượt. Đối chứng Linux tắt toàn bộ được ghi trong `do-san/a2.log`; lượt này tự đo mẫu tắt ngay trong ca. |

- **F06 của p2c, đặc tả lượt 3.** Bọc 64–67, 245–257 miễn đúng tên metadata ở gốc clone/worktree và không miễn gì ở thư mục thường. f/g rc 0 cho `.GIT` ở gốc thư mục thường, `.GIT` cạnh `.git` của clone, symlink `.git` treo, marker ở tầng sâu và đối chứng metadata riêng. Ngoại lệ NTFS ở dòng 225 được mang qua như F01.
- **F08 của p2c, mã lượt 1.** Chạy lại `soi9.py` rc 0. Clone và worktree sparse có `S d/b`, bản ngoài vùng vắng hoặc chép lại y hệt HEAD, đều `se_lam` rồi `da_lam`, byte index còn nguyên ở lượt khô. Khi nội dung sửa được Git thấy thì tới đường sao lưu cũ; lượt áp dụng báo `loi` khi dựng lại lệch. r3 bảo vệ nội dung theo dòng 219–221 và bỏ giữ theo cờ đơn lẻ. Đây là cách xử lý F08 theo hợp đồng mới. Sổ tách ghi dừng p2c và gộp công việc, không cộng F08 thành một lượt p2d.

## FINDING

### F05 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ranh giới (4), ảnh hưởng A3

**Ca mới làm cả mô-đun kiểm thử ngừng ở bước phân tích cú pháp trên Python 3.11.** Dòng 243 của đặc tả nói `r2244g` đo đường marker, junction và lỗi đọc; dòng 266 yêu cầu CI Linux xanh. Ở `ops/don_rac_test.py:3196`, f-string dùng dấu nháy kép cho cả chuỗi ngoài lẫn đối số `".git"` trong trường nội suy. `.github/workflows/ci.yml:253–266` đưa mọi tệp Python chạy được dưới `ops/` qua đúng Python 3.11 ở luồng Linux chuẩn. Chạy ngay cổng có sẵn `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py`: B rc 0, 112/112; T rc 1, 111/112, lỗi duy nhất ở 3196. Hậu quả là cả chín ca mục tiêu và các ca còn lại đều không được nạp dưới 3.11, cổng CI Linux không thể xanh trên T. Cú pháp này đã có trong bản vá r2 và còn trong r3.

Cùng lớp nghiệm thu, hai lời gọi `os.symlink` trực tiếp ở 3160 và 3192 sẽ kết thúc f/g ở setup nếu Windows trả 1314 vì tài khoản thiếu quyền. Helper sẵn có ở 1107–1113 phân loại đúng là `KHONG DO DUOC`, còn cách gọi trực tiếp đi theo nhánh `HONG` ở 3828–3831. Chưa đo Windows; quyền đó và junction thật được ghi trong Bảng săn. Trên Linux có quyền symlink, f/g đo được và rc 0.

**Câu đúng cho hiện vật:** Trên Linux với Python 3.13, `r2244g` đo các mục trong bảng; ở Python 3.11 cả tệp test lỗi cú pháp trước khi chạy ca. Trên Windows, hai ca f/g cần quyền tạo symlink để đi hết các bước đã khai.

**Vá theo lớp:** Dùng cú pháp f-string tương thích Python 3.11 ở 3196, giữ nguyên phép so đường marker. Chạy cổng biên dịch sẵn có trên đúng mẫu trước khi tin vào kết quả A2, rồi chạy lại sáu ca nhắm đích và nhóm đột biến `r2244_`. Dùng `tao_symlink` cho bản thử symlink thật và tách tín hiệu thiếu năng lực khỏi kết luận của chốt. Khi điều phối được đo Windows, ghi kết quả từng ca f/g, trong đó có bố trí có quyền symlink. Thiếu quyền vẫn không cấu thành kết quả đạt theo M3.

## ĐỐI CHIẾU CÁC CÂU TRONG ĐẶC TẢ

| Dòng r3 | Đối chiếu mã, ca và phạm vi |
|---|---|
| 1–38 | R3/g1, `sensitive`, hai tệp thực thi, base B và T mẫu. Hồ sơ gộp `wp2244-p2c/so-tach.yaml` cùng commit rút lease `2d772ec` có tại chỗ. Các mốc ngày và miễn trừ là thông tin điều phối được giao; neo quyền theo SHA thi công ở Ghi nhận. |
| 39–207 | SHA-256 bản vá và bốn blob đúng. Diff script bọc nhúng, `khac-boc.diff` và phần tương ứng của bản vá khớp từng byte; phần script bọc r2 và r3 cũng khớp. R2→r3 đổi h, các neo/bộ đếm và diễn giải liên quan. |
| 212–214 | Bọc 262–273 xét liên kết, dùng chung, rồi phần sót; giữ sau cả khi lỗi đọc trước đó đã được lõi ghi nhận. B 186–216 đặt `a.hong` với lỗi thoát qua wrapper, thử gỡ phần sót nếu được áp dụng và chưa bật cờ. Trong T, lỗi đọc của lõi vẫn xử lý ở 762–789. b/e T rc 0, B rc 3. |
| 215, 222–229 | Bọc 55–70 và 240–257: marker so thường ở tất cả tầng; miễn đúng `.git` gốc theo hai loại clone/worktree đã qua chốt gốc. Không theo symlink hoặc junction con. Tuổi đứng trước P1 ở thư mục thường: chỉ gọi P1 nếu `con_moi` trả false. Lõi 946–986 kiểm dấu, packet, Issue, danh sách giữ và tuổi trước, kiểm kích thước sau. `finally` trả lại `con_moi` cho mọi đường qua lời gọi lõi, kể cả ngoại lệ. Lõi 920–939 xét P1/P2 ở nhánh chờ đã tới hạn, trước sao lưu; lỗi P1/P2 nổi lên và dừng. f/g đo các đường chính. |
| 216–221, 230–233 | Bọc 211–236 lấy tên bằng NUL. Tập giữ là hợp của gitlink, hiệu hai diff so với HEAD sau khi bỏ đường vắng, và giao giữa diff cached HEAD trên bản chép với diff đĩa qua index-2. Lõi 924–939 quyết định có gọi sao lưu theo status. Dữ liệu sao lưu gồm patch và tệp chưa theo dõi; byte tệp đã theo dõi trên đĩa đi vào patch qua phép diff. h/i kiểm phần dữ liệu bị che và bản đã add, `soi9/10/11` mở rộng đối chứng. Trường hợp stage xoá và cấu hình chuẩn hoá là giới hạn đã khai. |
| 234–244 | CA, DOT_BIEN và TU_KIEM khớp số đăng ký. b/e đo phần sót; f đo biên nhận thật, phân luồng theo packet và xoá đối chứng; g đo trực tiếp; h đo phần nội dung, mode, gitlink, worktree, đối chứng và patch; i đọc lại blob sau từng lượt. F05 làm hỏng tải mô-đun trên Python 3.11. Các giới hạn của fixture được ghi ở Bảng săn. |
| 246–290 | Áp cả bốn điều nghiệm thu theo lời giao. G2/G3/G4, H17 và lịch thuộc các giới hạn được khai. A1/A2, A3, kích thước, authority và lớp được đối chiếu ở các mục dưới. |

## BẢNG LỚP

| `class_slug` | Finding, trạng thái | Đếm Q3/Q4 và phép quét |
|---|---|---|
| `pham-vi-chot-giu-thu-muc` | F01 P3 mở, ngoài ranh giới | 2 kế thừa → 3 ở lượt 1 → 4 ở lượt 2 → 5. Đã quét chốt phần sót, phân loại gốc, miễn metadata, hai điểm gọi P1, ưu tiên và thứ tự ứng viên. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 P3 mở, ngoài ranh giới | 2 → 3 → 4 → 5. Đã quét gitlink, hiệu hai diff HEAD, giao stage/đĩa, tên lạ, stage xoá, index rỗng/thiếu, split index và sparse. |
| `nghiem-thu-khong-phu-tung-chot` | F03, F04 đã vá theo từng biểu hiện; F05 P2 mở | 2 → 3 → 4 → 5. Đã quét ca b/e/f/g/h/i, ca đối chứng, tín hiệu dương của ca, đột biến, nền tảng/phiên bản Python, quyền symlink và giới hạn phép đo. |

Bảy lớp còn lại vẫn có hai lần kế thừa mỗi lớp: `phan-loai-loi-va-trang-thai-tung-ung-vien`, `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai`. `doi-so-git-mo-ho-giua-ref-va-duong-dan` chỉ xuất hiện một lượt ở p2c nên không mang đếm; ba lớp `dem-lop-ke-thua`, `lich-so-ban-chep-khong-chinh-xac`, `so-dem-thay-doi-bang-ca` cũng không mang đếm. Số ở dòng 279–283 khớp lịch sử tới hết lượt 2. F03/F04 cùng lớp, nhiều biểu hiện cùng lượt chỉ tính một lần.

`so-xet-lai-2.yaml` neo đúng commit, hash và cặp `dac_ta/2` ở hồ sơ cục bộ. Điều kiện comment/readback của Q6 chưa có số đo ngoại tuyến. Sau lượt này, cả ba lớp vẫn mở trong bản ghi Q5, lần xuất hiện thứ năm. Tỷ lệ đóng hoàn toàn lớp lượt 1→2 và 2→3 đều 0/3 theo §8.3, vì lớp F04 vẫn có F05 và hai lớp P3 chỉ được giới hạn phạm vi. Q4 mục 3 và 4 đều dẫn đến dừng cứng và tách theo Q3 mục 2. Việc cần sửa cũng đã dùng ba revision đặc tả qua review; không coi còn một revision thường, hoặc sổ lượt 2, là đường đi tiếp của packet cũ. Áp dụng riêng chốt ID lặp trên state khi điều phối ghi nhận; không có thao tác state trong lượt này.

## BẢNG SĂN

| Hướng độc lập | Dấu vết trên B/T | Phần cần đo bổ sung |
|---|---|---|
| 1. P0, phần sót và quyền ưu tiên | b 2940–2945 có sentinel byte và lỗi đọc sớm; e 3040, 3051–3066 kiểm phần sót có con ở khô và áp dụng. T đạt, B đỏ đúng mã. Bọc 265–273 giữ trước khi chạm `xoa_cay`. | **CHỜ ĐIỀU PHỐI ĐO** phần sót thật có hậu tố `.don-rac-cho-…` do lần gỡ clone lỗi, với ứng viên lỗi đứng trước và khi phần sót là nguồn dùng chung. Lõi 764–774 có thể chặn trước wrapper; khi đó thư mục vẫn còn, mã do lõi quyết định. |
| 2. P1, metadata gốc và marker lồng | `ben_trong` 62–70 kiểm tên trước stat ở mọi tầng, ngoại lệ so đúng byte tên gốc. f 3154–3177, g 3190–3197 đo marker thật, tên lạ, thư mục thường, cha có clone và cha có worktree. Đối chứng clone, worktree sạch và thư mục chỉ có tệp được dọn. | **CHỜ ĐIỀU PHỐI ĐO** worktree tới hạn bản thân chứa kho khác, junction mang tên `.git` hoặc phần sót, và metadata chính `.GIT` trên NTFS. Thư mục thật có tên marker nhưng không phải kho vẫn thuộc quy tắc giữ đã khai. |
| 3. P1, liên kết và junction | g kiểm symlink thực tới đích có `.git`, junction giả và hai lỗi riêng. Bọc 68–70 bỏ đi qua junction/symlink; `xoa_cay` 40–48 dùng `rmtree`; lõi 693–697 dùng Git riêng cho worktree. | **CHỜ ĐIỀU PHỐI ĐO** junction Windows hướng ra ngoài, về tổ tiên và trỏ vào một gốc clone khác, cả trong clone/thư mục thường và trong worktree gỡ bằng Git. Đọc cả đích sau áp dụng để xác nhận phạm vi xoá thực của hai đường. |
| 4. P1, trả hàm tuổi và điều kiện trước chốt | Lõi 946–974 kiểm dấu, packet, Issue, danh sách giữ, tuổi, kích thước; bọc 252–257 dùng `or` và `finally`. f 3178–3183 kiểm thư mục thiếu dấu, packet 7 và mục đứng cuối. g cho thấy lỗi đọc nổi lên ở hàm duyệt. | **CHỜ ĐIỀU PHỐI ĐO** spy trên cùng module: giá trị `m.con_moi` sau thành công, giữ tuổi, khác packet, lớn quá ngưỡng, `Giu`, và lỗi đọc thật. Mã tĩnh trả lại hàm trong mọi nhánh đồng bộ. |
| 5. P2, staged blob khác đĩa và bố trí có cả thay đổi thấy được | i 3224–3253 đo đủ năm biến thể và patch đối chứng; h 3097–3108 đo hai cờ sau add, sửa tiếp và mode; `soi10` giữ split index có bản đã stage và tên lạ. Hợp hai tập giữ bổ sung đúng khi diff cũ đã biết tên nhưng che lần sửa tiếp. | **CHỜ ĐIỀU PHỐI ĐO** gitlink ở stage khác 0, đổi tên rồi sửa/xoá đích đã stage, và cùng bố trí trong linked worktree; kiểm blob của stage và gói sau cả hai chế độ. |
| 6. P2, tên, trạng thái có thể dọn và ITA | h kiểm clone sạch có tệp `HEAD`, hai cờ không đổi, sparse mô phỏng vắng, cùng tệp mới/rename/tạo lại tên cũ và nội dung patch. `soi10` dùng tên `-la` kèm byte không UTF-8 và LF; `ls-files -s -z` giữ byte, tách tab đầu, `--` phân revision với path; tên ấy được giữ do còn bản stage. | **CHỜ ĐIỀU PHỐI ĐO** `add -N` có byte riêng kết hợp `assume-unchanged` hoặc `skip-worktree`, và đối chứng ITA rỗng. Kiểm status, diff HEAD, diff cached và `ls-files --others`, sau đó khôi phục từ gói. Index HEAD không có tên mới và `--index-info` không giữ bit ITA, nên không suy từ standalone ITA rằng mọi bố trí đều đã sao lưu. |
| 7. P2, định dạng và stage của index | `soi10`: không checkout là **thiếu tệp index**, split index thường đi tiếp, split đã add thì giữ, sparse **non-cone** đã add rồi trả lại thì giữ. `soi11`: hai index xung đột có cả stage 1/2/3 đều giữ ở khô và áp dụng, byte index nguyên. Git sắp xếp entry khi nạp `--index-info`; không dựa vào thứ tự của set Python. | **CHỜ ĐIỀU PHỐI ĐO** index rỗng có tệp, sparse-index cone thật có entry thư mục, và các tổ hợp stage 1/2 hoặc 1/3 của modify/delete, stage 2/3 của add/add. Đo cả snapshot split index phụ, index worktree và khả năng khôi phục. `soi10` hàng `xung-dot-sach` chỉ là đối chứng sạch, không khởi tạo xung đột. |
| 8. Chốt với thay đổi đồng thời và gốc chồng | Bọc 223 và 229 đọc hai lần; lõi 924–939 lấy status trước chốt và gỡ sau chốt. Lõi 749–789 xếp hết worktree rồi clone/thường và dùng lỗi trước để bảo vệ mục sau. | **CHỜ ĐIỀU PHỐI ĐO** thay index giữa hai lần đọc, đặt marker trong cây đã quét, và ba gốc chồng với clone cuối chỉ còn commit trong reflog. Tách thay đổi trong chốt khỏi thay đổi sau chốt. |
| 9. Hợp đồng ca và năng lực chạy | Sáu ca b/e/f/g/h/i ở Linux 3.13 có tín hiệu dương cụ thể và đối chứng âm B/đột biến. Trên Python 3.11 cổng biên dịch đỏ ngay ở g. Hai stub lỗi của g so loại bao `OSError` và thông báo, không so identity hoặc errno của đối tượng lỗi. | **CHỜ ĐIỀU PHỐI ĐO** f/g trên Windows có quyền symlink, chạy đối chứng tài khoản thiếu quyền, và quyền chạy của h dưới Git for Windows; cặp mode Linux đã đo trong ca h. |
| 10. Phân lớp thẩm quyền và số máy | Write set 2 tệp, +305/−29; B/T/A1 và mốc ADR-0053 đã đối chiếu. Hiện vật nói DESKTOP không có phần sót, có mười marker, ASUS chưa có số dùng được. | **CHỜ ĐIỀU PHỐI ĐO** các số máy kể trên, số checkout có blob chỉ trong index, ứng viên thi công và neo miễn. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18, Ruff 0.17.8. Cổng tương thích dùng thêm Python 3.11.18. `TMPDIR` trỏ tới `$PWD/tmp` tuyệt đối từ gốc sandbox. A1 dùng `env -i` làm hai clone shared nhỏ vào `/tmp` theo mặc định. Dữ liệu tạm trong sandbox quan sát dưới 60 MiB lúc chạy đồng thời, ngoài hai clone shared của A1.

| Phép đo | Lệnh và kết quả |
|---|---|
| Neo đặc tả và nội dung | `git -C cay-kho rev-parse HEAD`, `git show HEAD:ops/specs/wp2244-p2d-r3.md`, `sha256sum`, `cmp`: rc 0. Tree hồ sơ `b2ffcb02d2cdc99b61c3e515bc2b8322dec1fc5e`. SHA-256 bản vá `65b472b6e33784d45806fffcf862027958255555520da1387a7638ce030432cf`. B và T có blob lõi `2583802d1ca5891f94890b302071bc61483c93ee`. T có cha duy nhất B. |
| A1 | `bash cay-kho/ops/specs/wp2244-p2d/a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối cho kho và bản vá. **passed**, rc 0, `A1 DAT 49151aaa734b67c09ffa40d9422b4dce93f3512a`. Đột biến thay T bằng B in `A1 DO: T co cay e3a7042475d7b72687480f7fbb84d30f308b4bde, dung ra 49151aaa734b67c09ffa40d9422b4dce93f3512a`, rc 0. |
| A2, T | `python3 -B ops/don_rac_test.py --mot-ca <ID>` trong T, chín tiến trình song song. **passed**, a/b/c/d/e/f/g/h/i đều rc 0. |
| A2, bọc B | Mã bọc B và `do-san/boc-M.py` cùng SHA-256 `f1d7caa7371a8c98526a61518dd4f649dc0f3ed25c8d0299f5a73a5e468dd5e5`. Với `DON_RAC_BOC` trỏ bản đó và ca của T, b/e/f/h/i rc 3, g rc 4. b thấy `D8.doc_loi`, e `se_lam` phần sót; f thấy `se_lam` ở worktree có sửa bị che và cha; h thấy `se_lam` khi assume-unchanged, i thấy `se_lam` khi trả tệp về đầu; g lỗi thiếu hàm. |
| A2, đột biến và kiểm rẻ | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` trong T, rc 0, **42 / 42**, không dòng `XAU`. `python3 -B -m ruff check --no-cache --select F <hai tệp>` và `git -C cay-T diff --check B T` rc 0. |
| Cổng Linux Python 3.11 | `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` trên B và T. **B passed**, 112/112, rc 0. **T failed**, 111/112, rc 1, `SyntaxError: f-string: unmatched '('` tại `ops/don_rac_test.py:3196`. Chỉ biên dịch trong bộ nhớ, không chạy cả suite. |
| CA và DOT_BIEN | Nạp bảng không chạy ca: `CA` 125→129, thêm f/g/h/i. `DOT_BIEN` 362→384, thêm 24, bỏ đúng hai ID đã khai và đổi đúng neo `r2244_nuot_loi_thu_muc`; nhóm `r2244_` 20→42. `TU_KIEM` 15→15. Diff r2→r3 chỉ sửa một hàm kiểm h trong mã test, giữ số đo và mã đột biến. |
| Bố trí có sẵn | `python3 -B ../do-san/soi9.py`, `soi10.py`, `soi11.py` trong T, cả ba rc 0. `soi10.py` có lần áp dụng rc 4 do `sparse-sua`, script chạy lần hai để lấy biên nhận. Hàng `-` ở lượt hai không xác nhận gói sao lưu của lượt đầu. `soi11.py` giữ cả hai mẫu xung đột ở khô/áp dụng và so byte index. |
| Kích thước | `git -C cay-T diff --numstat B T`: 84/22 bọc, 221/7 ca, tổng 305/29 trên 2 tệp. Dòng khai ADR-0053 duy nhất; `cat-file` tại OID land rc 0, cha thứ nhất rc 128 vì chưa có tệp, lịch sử first-parent của `origin/master` cục bộ qua OID land, ref bằng B và kho không shallow. T nằm dưới 6 tệp/+450; vượt mức cũ +300 nếu không xác nhận được mốc ADR theo luật fail-closed. Đã xác minh theo snapshot B được giao, chưa có fetch/readback mới. |
| Sau approve và máy thật | **not_run** cho bộ 129 ca/384 đột biến/15 tự kiểm đầy đủ, `tl.py --selftest`, CI Linux, CI Windows, CI hậu merge và full mutant audit. T là commit mẫu, chưa có commit ứng viên thi công. Không có số đo DESKTOP/ASUS mới. |

## CHỐT WINDOWS

1. M3 bước 1 không áp vì đối tượng là bản vá hai tệp Python thực thi trong `ops/`, không phải bản ghi lưu trữ M8.
2. M3 bước 2 khớp. Đặc tả khai `windows: required`; diff có các dòng `os.name` ở ca f, và mã chạy qua `os.lstat`, Python `pathlib` cùng Git for Windows. Chốt **`required`** tại bước này.
3. Miễn đo Windows và CI Windows theo chủ kho trong lời giao và nguồn được dẫn ở đặc tả. Trạng thái bằng chứng native **MIỄN cho lượt đặc tả**, **not_run**, chưa có cặp B/T và danh sách kết quả M3(a)–(c). Cần neo lại miễn đúng SHA thi công theo dòng 37. Full mutant audit xét riêng theo M9, cũng được miễn trong lời giao.
4. Đọc mã: `dai` thêm tiền tố đường dài cho đường cục bộ, đường UNC giữ nguyên như B. P1 đọc tên marker trước khi xét kiểu, bỏ link/junction khi duyệt. `rmtree` và `git worktree remove --force` là hai đường cần phân biệt. P2 giữ phân cách NUL, giải tên theo hệ tệp, so `--`, lấy index worktree qua `rev-parse --git-path`. f thay hai mẫu `.GIT` bằng phần sót trên Windows; g mới đo junction giả; f/g có điều kiện quyền symlink ở F05. h tách kỳ vọng theo `core.filemode`; Linux đo cả hai nhánh, Windows chưa đo.

## NGOÀI RANH GIỚI

- **F01 · P3 · `pham-vi-chot-giu-thu-muc`.** `.GIT` trên ổ không phân biệt hoa thường đi qua định tuyến của lõi trước, theo dòng 225. `.GIT` là metadata hợp lệ nhưng không mang đúng chính tả có thể khiến clone bị giữ tới khi chủ máy xử lý. Khác biệt giữa các ứng viên trong một lượt do thứ tự và trạng thái đĩa thuộc dòng 226. Bọc còn giữ theo tên marker cả khi đó là thư mục hay symlink bình thường; hành vi này đúng tiêu chí tên ở dòng 215.
- **F02 · P3 · `ban-sao-luu-khong-phuc-hoi-du`.** `rm --cached`, bỏ tệp khỏi index rồi tạo lại cùng tên, và tên cũ của rename không còn stage entry. Tương đương B ở trạng thái index. Tệp có trên đĩa chen vào luồng untracked của công cụ như đã khai; `soi10` đo khô, chưa kiểm chứng được biên nhận lần áp dụng đầu của từng đối chứng. Sparse bẩn có thể đã giữ vì gói dựng lại lệch như B. Đường sao lưu có thể đổi byte index worktree như ở B; ghi nhận đó nằm ngoài chốt P1/P2.
- G2, G3, G4 là nợ #2133 theo dòng 254. H17 ở lõi 1017–1036 không hỏi P0/P1 và không xét gốc clone đặt trong thư mục sao lưu. Phần 2b và phần 3 ngoài write set.
- Bọc 161 và lõi 649 thiếu `--` ở diff sao lưu bẩn có tệp tên `HEAD`; h đo tệp `HEAD` sạch. Tên untracked chứa byte không UTF-8 còn gặp `decode(..., "replace")` ở lõi 574–582. Hai chỗ đã có ở B. Kho trần, thứ nằm dưới `.git` của chính ứng viên, object/reflog không ref và chuẩn hoá EOL/filter nằm trong giới hạn đã khai.

## GHI NHẬN

- Ranh giới so từng ứng viên trên cùng trạng thái đĩa có thể che mất dữ liệu trong một lượt áp dụng bình thường khi người dùng khai các gốc chồng. Ví dụ, B gỡ cha, kho con đã xếp lượt mất đường đọc và kích hoạt giữ các mục sau; T giữ cha, kho con còn đọc được và clone cuối có thể bị gỡ dù còn commit chỉ trong reflog. Cùng trạng thái ngay trước ứng viên cuối thì P2 không có căn cứ mới để giữ. Đây là suy luận từ thứ tự và chốt lỗi, còn chờ điều phối đo. Riêng trường hợp sửa nội dung đúng lúc giữa hai lần đọc index cần phép đo riêng.
- ADR-0070 D8 yêu cầu neo server, tuổi, bản sao ngoài cây và đọc lại trước gỡ. Miễn E4 ở D9 dành cho thao tác ref/tag được ghi, còn việc gỡ checkout trên máy là E4 theo hậu quả. Hai tệp này không thay quyền E5. Lời giao và sổ cục bộ xác nhận gộp p2c; hồ sơ r3 ghi chưa đóng băng, chưa đẩy. Duyệt băm, lease và duyệt merge neo SHA vẫn thuộc chủ kho theo ADR-0067. Chưa có readback các comment và miễn neo ứng viên thật.
- Bộ phân loại `_tinh_lop_tu_write_set` trả `sensitive` cho đúng hai đường dẫn. Kiểm tra cuối lượt cho ba cây thấy HEAD/tree đúng neo và trạng thái tracked, untracked, ignored sạch. Ca kiểm và bố trí có sẵn chạy trong kho mẫu với GitHub giả.
- `kiem-verdict dac_ta-3.json --truoc .../dac_ta-2.json` rc 0. Hai bản `dac_ta-3.json` và `ket-qua.json` khớp byte. SHA-256 `a956a700ca17c425fa3eec82b24653e4c0e758195768dec9e119588d07323f26`, giờ bản ghi `2027-01-01T11:50:28Z`.

KET_LUAN: changes_requested
