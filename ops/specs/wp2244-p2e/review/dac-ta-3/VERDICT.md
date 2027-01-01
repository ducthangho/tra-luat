verdict: changes_requested
reviewed_sha: 9b6f1fc89803cc50865655ff87e13d239f052661
spec_sha256: 56a7a5b93c9f97619263cb362f5e12b983a972dfd2e22031723379d7af07641a

Đã khớp HEAD, SHA-256 tệp trên đĩa và SHA-256 nội dung tại commit.

A1 trên T mẫu in `A1 DAT 7f58567bcdd4bb228de0c4baacdc231463ab7f0d`. Thay T bằng B in `A1 DO` với cây nền `e3a7042475d7b72687480f7fbb84d30f308b4bde`. Cả hai rc 0 theo giao diện tín hiệu chữ của A1. Cổng Python 3.11 đạt 112/112, Ruff và diff --check đều rc 0.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Nhãn PROTOCOL §8 | Bằng chứng tự đo trên T mẫu |
|---|---|---|
| F01 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | `r2244g` rc 0 trên cả hai Python. Ca đặt marker dưới `.git` của ứng viên (3191), rồi so bằng `is` chính đối tượng lỗi từ `stat` và `scandir` (3200–3216). Bọc B rc 4 do thiếu hàm; các đột biến P1 của g được giết theo bộ A2. Lỗ đo riêng của j ghi ở F03. |
| F02 · `ban-sao-luu-khong-phuc-hoi-du` | **ĐÃ VÁ THẬT** | `r2244j` rc 0 trên cả hai Python; bọc r2 rc 3, ở clone dùng skip-worktree mà thư mục cha bị symlink thế chỗ, trạng thái thực tế `giu / may.sua_bi_che` thay vì `se_lam`. Bọc B rc 3 ở mẫu đáng giữ vì có bản đã add. Tự chạy lại `soi12.py`: cả ba mẫu index như HEAD được gỡ, tar có `a/note.txt`; mẫu có bản đã add vẫn giữ. Bọc 227 dùng phân loại D của Git, bỏ phép `lstat` tự phân loại. Bọc 230 vẫn xét riêng bản đã add. |

## FINDING

### F03 · P2 · `nghiem-thu-khong-phu-tung-chot` · Điều nghiệm thu (4)

Dòng 234 định nghĩa “Xoá hết” là có `da_lam` và thư mục cha không còn tên chứa tên cũ. Dòng 243 khai bốn đối chứng trong j “xoá hết ở lượt áp dụng”. Ở `ops/don_rac_test.py:3284`, ca chỉ đòi `da_lam` và đường dẫn cũ biến mất. Nếu thao tác gỡ trả về thành công sau khi đổi tên nhưng để lại `.dang-xoa-<tên-cũ>`, cả bốn đối chứng có thể đạt. Việc mở được gói ở 3285–3287 và đọc đích ngoài cây ở 3288 vẫn đạt trong bố trí ấy. Hậu quả là ca mới không bắt được lần dọn bỏ sót cả cây tại đúng bước cần xác nhận đã gỡ nó. Đây là khoảng trống của ca, suy từ điều kiện kiểm, **CHỜ ĐIỀU PHỐI ĐO** với đối chứng chỉ đổi tên.

Cùng lớp đo kết quả cuối: dòng 243 khai “Byte index không đổi”. Dòng 3280 chỉ đo nếu tên cũ còn tồn tại. Các mẫu giữ được đo ở hai lượt, các đối chứng được đo ở lượt khô. Với đối chứng áp dụng, ca không quan sát index ở ranh giới giữa chốt và xoá. Với symlink trong tar, dòng 3287 kiểm loại mục; đích ngoài được kiểm bằng byte của tệp `b` ở 3288. Ca chưa so `linkname` với đích ban đầu.

Câu đúng với mã hiện tại: “Bốn đối chứng báo `da_lam`, tên cũ biến mất và thứ thế chỗ có mục tương ứng trong tar. Byte index được so ở lượt khô và ở các mẫu giữ trong lượt áp dụng.” Vá theo lớp bằng cách xác nhận hậu điều kiện tại đúng biên: dùng phép quét tên thư mục cha như h/f (3129/3183), so đích symlink trong gói, và đo byte index tại chốt nếu đặc tả yêu cầu đo cả đối chứng áp dụng. Dùng đối chứng đổi tên rồi trả thành công để chứng minh ca đỏ vì còn cây.

### F04 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Điều nghiệm thu (3)

Dòng 224 nói P1 “hỏi loại của mọi mục ngoài `.git`” và suy từ đó rằng mọi mục có lỗi hỏi loại hay mở thư mục sẽ dừng lượt ở P1. `ops/don_rac_may_boc.py:64–70` bỏ qua metadata riêng theo đúng điểm gọi và trả ngay khi gặp marker, trước `stat`. Ví dụ một thư mục chứa marker ở gốc và một nhánh khác không mở được khi P1 tới: nếu P1 gặp marker trước, ứng viên được giữ bằng `may.ben_trong`, các mục sau vẫn có thể được xét. Hành vi giữ ứng viên phù hợp mục tiêu. Câu đúng: “P1 duyệt đến marker đầu tiên hoặc đến hết cây. P1 dừng lượt nếu gặp lỗi đọc trong phần đã duyệt trước khi tìm được marker.” Phép xác nhận cùng lớp là phân biệt lỗi đã gặp, marker đã gặp và lỗi ở nhánh chưa cần duyệt.

### F05 · P3 · `mo-ta-duong-sao-luu` · Điều nghiệm thu (3)

Dòng 215 nói “Thứ thế chỗ đi đường tệp chưa theo dõi của công cụ”. Điều này đúng với các đối chứng j. Nếu người dùng đã đưa thứ thế chỗ vào index, chẳng hạn stage việc bỏ `d/b` và stage symlink tại `d`, symlink được lưu bằng đường diff khi gói thành công. Tương tự, các tệp mới đã stage dưới một thư mục thế chỗ đi vào diff. `ops/don_rac.py:574–578,645–657` tách các mục chưa theo dõi bằng `ls-files --others` và ghi phần Git diff riêng. `ops/don_rac_may_boc.py:158–173` chuyển sang đường dựng lại đầy đủ khi diff có nội dung. Câu đúng: “Thứ thế chỗ chưa được theo dõi đi vào tar. Thay đổi đã theo dõi mà Git thấy đi vào diff.” Cùng phép kiểm, đọc cả diff và tar theo trạng thái stage của từng thứ thế chỗ. Đây là sai mô tả đường lưu, chưa có dấu hiệu mất nội dung cùng cơ chế F02. **CHỜ ĐIỀU PHỐI ĐO** lượt áp dụng riêng cho các mẫu thế chỗ đã stage.

## BẢNG LỚP

| Lớp | Nguồn, số lần qua lượt 3 | Finding còn mở | Cách đóng lớp |
|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | p2d kế thừa 2, dac_ta/1 thêm 1, dac_ta/3 thêm 1 → 4 | F03 · P2. F01 đóng. | Xác nhận hậu điều kiện gỡ, index và loại/đích trong gói ở đúng thời điểm; đối chứng để sót tên và ca g về lỗi/no-follow. |
| `ban-sao-luu-khong-phuc-hoi-du` | p2d kế thừa 2, dac_ta/1 và /2 thêm 2 → 4 | Đóng F02. P3 của p2d ghi ở ngoài ranh giới. | Giữ răng đối chứng T/r2/B của j và kiểm hai đường so độc lập; phân tách trạng thái stage khỏi nội dung. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | kế thừa 2, lượt này thêm 1 → 3 | F04 · P3 | Khai đúng thứ tự nhận marker và lỗi; giữ hai ca lỗi riêng của g. |
| `mo-ta-duong-sao-luu` | lượt này là lần 1 | F05 · P3 | Phân mô tả tar và diff theo tracked/untracked, đọc gói của đối chứng cả hai đường. |
| `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `pham-vi-chot-giu-thu-muc`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai` | 2 mỗi lớp, từ p2d | Không có finding mới | Quét đích link/junction, nguồn chung, ưu tiên P0, marker P1, biên nhận, refs/reflog, phạm vi E và lỗi dừng theo bảng dưới. |

Ba lớp p2d xuất hiện ở cả ba bản ghi của nó mang sang đúng hai lượt mỗi lớp; bảy lớp khác có hai lượt đủ điều kiện. Bốn slug còn lại ở dòng 278 mang 0, F08 p2c nằm trong lớp sao lưu và không cộng lượt riêng. Số đặc tả khai tới hết lượt 2 khớp. Mục sổ `so-xet-lai-2.yaml` khớp revision 2, SHA, băm, lớp/lượt và tự đo lại được hướng quyết định. Bản chép cục bộ chưa xác nhận thời điểm và trạng thái comment phía Issue theo Q6. Tỷ lệ đóng giữa lượt 2 và 3 là 1/1. Lớp có F03 lên lần 4, lớp có F04 lên lần 3, nên Q4.2 áp khi xử lý tiếp. Ba revision đã qua review; nếu phải sửa đặc tả thì Q3 áp trên trục revision, với đường thu hẹp đủ điều kiện hoặc tách.

## BẢNG SĂN

| Hướng | Bằng chứng | Bố trí còn thiếu số |
|---|---|---|
| 1. Tên phần sót trực tiếp và ưu tiên | Bọc 257–268 đi qua liên kết, nguồn chung rồi giữ. b kiểm mã, byte và lỗi đọc trước đó; e kiểm ở cả khô và áp dụng. Lõi 763–789 xử lý tên chờ và danh sách lỗi trước khi gọi bọc. | **CHỜ ĐIỀU PHỐI ĐO** phần sót hợp lệ có hậu tố chờ, đã hỏng hậu tố, hay chính nó là nguồn dùng chung; kiểm mã ưu tiên riêng từng đường. |
| 2. Marker bên trong clone, worktree và thư mục thường | Bọc 55–70 và 235–252, f/g đo marker gốc/sâu, hoa/thường, marker link treo và bỏ metadata riêng. f có clone lồng trong clone và worktree lồng trong thư mục thường. Với một cây tĩnh, mọi thư mục thường có thể bị gỡ đều được đưa vào danh sách duyệt; không thấy đường gỡ qua marker trước chốt. | **CHỜ ĐIỀU PHỐI ĐO** worktree là ứng viên cha chứa clone hay phần sót; marker nằm cạnh symlink đích chung và junction thật. |
| 3. Thời điểm P1 và trả callback | Lõi 914–939, 946–986 và bọc 240–252. Clone/worktree chỉ qua chốt bổ sung khi đủ tên chờ; thư mục thường gọi tiếp sau khi hàm tuổi trả false. `finally` trả lại `con_moi` khi thành công, khi `Giu`, OSError hoặc lỗi khác thoát ra. Các đường trả trước tuổi cũng đi qua finally. f có đối chứng packet, dấu và nhiều ứng viên nối tiếp. | **CHỜ ĐIỀU PHỐI ĐO** quan sát identity của callback ngay sau OSError trong luồng đầy đủ; thư mục quá cỡ đồng thời có marker. |
| 4. Hai phép so nội dung và đường thế chỗ | h/i kiểm các cờ, cùng cỡ/mốc giờ, staged chỉ còn trong index, gitlink và worktree. j đo thư mục ở chính tên và symlink ở cha với cả hai cờ, có/không có bản đã add. So lại T/r2/B và `soi12`. | **CHỜ ĐIỀU PHỐI ĐO** junction cha, symlink là chính tệp theo dõi, đích symlink treo, thứ thế chỗ cũng đã stage, rename rồi sửa/xoá đích. |
| 5. Tái dựng index, stage và tên | Bọc 218–230 tách NUL và giữ tab đầu tiên làm dấu tách metadata/tên. `ls-files -s` giữ mode/OID/stage và mặc định xuất các mục tệp của sparse index. `soi11` xác nhận hai mẫu 1/2/3; `soi10` kiểm split index có staged riêng, sparse staged rồi trả lại, và tên bắt đầu bằng gạch kèm byte lạ và LF. | **CHỜ ĐIỀU PHỐI ĐO** sparse-index cone có entry thư mục thật, index thật rỗng nhưng có checkout, stage 1/2, 1/3, 2/3, xung đột file/thư mục và gitlink ngoài stage 0. So cả round-trip số entry của `index-2`, nhất là tên từ nền khác chịu `core.protectNTFS` hoặc `core.protectHFS`. |
| 6. Đối chứng bình thường và ảnh lưu | h có tên HEAD sạch, rename và tệp mới đã stage, tệp mới mang tên cũ, thay mode theo cấu hình, cờ gắn vào tệp y nguyên hoặc tệp vắng. i đọc hunk đối chứng; f có clone và worktree sạch. `soi10` thấy ITA, rm --cached và mẫu không index đều đi tiếp ở lượt khô; đường áp dụng của log đó có giới hạn ghi dưới đây. | **CHỜ ĐIỀU PHỐI ĐO** ITA rỗng, ITA kèm cờ, từng mẫu `rm --cached` áp dụng riêng, và tệp tracked mang tên bắt đầu gạch khi có diff. |
| 7. Biên nhận, giữ nguyên và hậu điều kiện gỡ | f ghi và đọc biên nhận tệp, tên marker có byte lạ/LF; g so lỗi bằng identity; h/i/j so ảnh, byte index và nội dung gói theo từng ca. b có sentinel, e có thư mục con. F03 ghi đúng phần hậu điều kiện j chưa đo. | **CHỜ ĐIỀU PHỐI ĐO** chỉ đổi tên rồi trả thành công, index của clone con dưới cây cha, đích link trong tar và index của đối chứng tại biên trước gỡ. |
| 8. Quan hệ giữa ứng viên và snapshot | Lõi 749–789 chụp danh sách rồi duyệt, 924 lấy status trước chốt. Bọc 218 rồi 224 đọc index ở hai thời điểm. | **CHỜ ĐIỀU PHỐI ĐO** thay index giữa hai lần đọc, và gốc chồng có ứng viên sau giữ commit riêng chỉ ở reflog. |
| 9. Hồ sơ, thẩm quyền và khác biệt máy | Hash/spec/patch, blob, bảng đăng ký, bảng lớp và lý do miễn đã đối chiếu. Dòng 291 ghi DESKTOP 0 phần sót, 10 marker lồng. | **CHỜ ĐIỀU PHỐI ĐO** số ASUS, số staged riêng cả hai máy, bằng chứng ref mới fetch và miễn neo SHA thi công. |

## ĐỐI CHIẾU ĐẶC TẢ VỚI MÃ VÀ CA

| Dòng đặc tả | Đối chiếu |
|---|---|
| 1–48 | Ba dòng khai, revision/generation, write set, hồ sơ kế nhiệm, patch SHA-256 và mode/blob đúng bản được giao. `ops/don_rac.py` giữ blob `2583802d1ca5891f94890b302071bc61483c93ee`. Trạng thái duyệt, giới hạn kích thước và miễn ở mục đo và ghi nhận. |
| 50–205 | Toàn bộ diff bọc trong đặc tả khớp `khac-boc.diff` và diff B→T. Sáu hành vi kế thừa về xoá cây, GET, fetch, neo ref theo lô, tuổi, sao lưu nhanh vẫn đi qua cùng hàm; khác biệt về phần sót và các chốt mới nằm trong P0–P2. |
| 209–212 | P0 bọc 257–268, B dùng `a.hong`, dry-run B báo `se_lam`, T báo giữ sau các ưu tiên. P1 bọc 55–70, 235–252; chỉ miễn `.git` của ứng viên ở đúng tầng gốc. D8 chặn trước khi gọi chốt ở các đường đã nêu. |
| 213–219 | P2 bọc 211–231 thực hiện hợp ba loại, gồm hiệu diff HEAD mới/cũ và giao diff staged/đĩa. h/i/j và hai soi kiểm đối chứng. Đường lưu của thứ thế chỗ có giới hạn mô tả F05. Lõi 925–939 và 970–984 xác nhận điểm gắn; `Giu` chuyển thành biên nhận ở bọc 269–272. |
| 220–231 | Lõi định tuyến theo marker có thật ở gốc, P1 thấy tên link treo ở tầng gốc của thư mục thường. Cây lồng, `.GIT` trên ổ không phân biệt hoa, thứ tự qua ứng viên, giới hạn trạng thái index và reflog nằm trong giới hạn đã khai. F04 chỉnh nghĩa ngắn mạch của P1. Lỗi thật ở chốt tới `main` và dừng, kể cả `Dung` do Git. P1 của thư mục thường đi trước giới hạn kích thước; P1/P2 không vào lượt đổi tên. Các diff mới chỉ nhận các index tạm; áp dụng có thể đi qua backup gốc sau chốt. |
| 232–244 | B→T +5 ID ca (f–j), +24 ID đột biến, −2, đổi neo một ID. b kiểm phần sót sau lỗi của thư mục trước đó; e kiểm giữ phần sót có thư mục con, cả khô và áp dụng. f đo thời điểm trong luồng, biên nhận, ảnh, index worktree và đối chứng. g đo sáu dạng marker/loại đường cùng hai lỗi bằng identity. h đo cờ, cùng mốc giờ, gitlink, mode, worktree và đối chứng đã stage. i có năm mẫu giữ và đọc hunk `+da add` ở đối chứng. j xác nhận tám mẫu qua cả hai lượt, có khoảng trống F03. |
| 245–257 | Áp bốn điều nghiệm thu đã giao. G2/G3/G4, gốc clone nằm trong nơi lưu, đụng tên HEAD trên đường backup và lịch triển khai là phần kế thừa. Hàm `xoa_cay` khớp nguyên văn B. |
| 259–291 | A1/A2 tự đo ở dưới. Các số A3 là số đăng ký, chưa phải kết quả chạy. Kích thước thực và điều kiện OID ở dưới; E4/E5 và số kế thừa ở bảng lớp/ghi nhận. Windows và các số chưa có giữ trạng thái như hồ sơ. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18 và 3.11.18. Các lệnh dùng `TMPDIR=$PWD/tmp` từ gốc sandbox. A1 dùng `env -i` nên hai kho Git tạm kiểu shared do A1 tạo nằm dưới `/tmp`. Dữ liệu tạm quan sát dưới 50 MiB khi chạy đồng thời, dưới 1 GiB. Reviewer `openai_codex`, model family `gpt` (GPT-6), thực thi shell cục bộ, bàn giao bằng tệp.

| Phép đo | Lệnh và kết quả |
|---|---|
| Neo đặc tả và cây | HEAD đặc tả `9b6f1fc89803cc50865655ff87e13d239f052661`, cây `e8a8e94fbcf4db1567d358a4f598eaccc06dcdaf`. B `0ebd9fb76bb022c948828cd01e5e3484403f527d`, cây `e3a7042475d7b72687480f7fbb84d30f308b4bde`. T mẫu `a9f929aef65892b4b48ee176b32c9f3e820cce74`, cây `7f58567bcdd4bb228de0c4baacdc231463ab7f0d`. Hash blob đặc tả và tệp đĩa cùng khớp mục đầu; SHA-256 patch `571de8df78d977d2b3813d07c790b9f9086a941b3e0632b13dec2edb2b6ef0cb`. |
| A1 và đối chứng | `bash cay-kho/ops/specs/wp2244-p2e/a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối. T in `A1 DAT 7f58567bcdd4bb228de0c4baacdc231463ab7f0d`, T=B in `A1 DO` với cây B và cây mong đợi T. Cả hai rc 0, kết quả lấy theo dòng tín hiệu. |
| A2 ca tập trung | `<python> -B ops/don_rac_test.py --mot-ca <tên đầy đủ>` tại T mẫu. a/b/c/d/e/f/g/h/i/j đều rc 0 trên cả Python 3.13 và `/usr/bin/python3.11`, tổng 20/20. |
| A2 đối chứng B | `DON_RAC_BOC` trỏ đường dẫn tuyệt đối tới `do-san/boc-M.py` (hash-object `73610b709d9c3cac710c7161717761fc59b5ad1b`, đúng blob B). b/e/f/h/i/j đều rc 3 với `DO:`; g rc 4 do thiếu `ben_trong`, đúng ngoại lệ A2. `do-san/boc-e2.py` cho j rc 3 vì giữ thừa mẫu symlink thế thư mục cha. |
| A2 đột biến | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại T rc 0, 42/42 `GIET`, 0 sai hạng. Phân hạng đòi rc 3 kèm đúng `DO:<ca>:` sau khi bản gốc của ca đạt, theo 3814–3854. |
| A2 tĩnh | `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` chạy song song với các ca, in `112/112`, rc 0. Ruff `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` và `git diff --check B T` đều rc 0. |
| Bảng đăng ký | Chỉ nạp bảng bằng Python `-B`. B `125 CA / 362 DOT_BIEN / 15 TU_KIEM`, T `130 / 384 / 15`; tiền tố `r2244_` 20 → 42. Hai ID bỏ đúng là `r2244_sot_khong_go`, `r2244_sot_xoa_sau_khi_hong`. ID `r2244_nuot_loi_thu_muc` còn, neo mới ở `except Giu`. |
| Các bố trí có sẵn | Chạy lại `soi10.py`, `soi11.py`, `soi12.py` ở T bằng Python `-B`, rc tiến trình đều 0. `soi10` mong rc 0 nhưng nhánh áp dụng trả rc 4 vì sparse bẩn dựng lại lệch, script bắt rồi gọi lại. Các hàng có dấu `-` ở lần gọi lại không chứng minh hành vi áp dụng từng mục. `soi11` giữ hai xung đột, index byte y nguyên cả hai lượt. `soi12` cho ba đối chứng gỡ và có tar, đối tượng staged giữ cả hai lượt. |
| Kích thước và thẩm quyền trần | `git diff --numstat B T` cho bọc +80/−23, test +256/−7, tổng +336/−30 trên hai tệp. OID ADR-0053 chứa ADR ở commit land (rc 0), ở cha thứ nhất không có (rc 128), clone đặc tả không shallow và `origin/master` cục bộ đi qua OID trên first-parent. +336 dưới trần 6/+450 khi đủ điều kiện. Phiên ngoại tuyến chưa xác nhận ref vừa fetch theo ADR-0053; áp fail-closed tại cổng thẩm quyền thì dùng 3/+300 và vượt 36 dòng. |
| A3 và các cổng khác | **not_run**: chạy đủ 130 ca, 384 đột biến chính và 15 tự kiểm, `tl.py --selftest`, CI Linux và chứng cứ trên T thi công. ADR-0072 đặt A3 sau approve. Đo Windows, CI Windows và full mutant audit có miễn chủ kho; nguồn hồ sơ còn khai miễn CI hậu merge. |

## CHỐT WINDOWS

1. M3 bước 1 dành cho PR làn lưu trữ M8. Diff nghiệm thu sửa hai tệp Python thực thi của lịch dọn.
2. M3 dừng tại bước 2, **required**. Đặc tả có `windows: required`, diff mã còn thêm dòng dùng `os.name`.
3. Đo native và CI Windows đều **owner_waived** cho kế hoạch này theo chỉ thị và nguồn ở dòng 38. M3(a)–(c) chưa có bằng chứng Windows, phần neo miễn đúng SHA thi công còn ở bước hồ sơ ứng viên. Miễn full mutant audit và CI hậu merge xét riêng theo M9.
4. Đọc mã: `dai` thêm tiền tố đường dài cho đường cục bộ và dùng nhánh UNC kế thừa. `ben_trong` dùng stat no-follow, bỏ junction tag `0xA0000003`. P2 tìm index worktree qua `rev-parse --git-path index`, giữ tên Git ở bytes/NUL đến lúc tạo ghi chú. f thay mẫu `.GIT` bằng phần sót khi trên Windows; g giả junction; f/g/j tạo link qua helper có nhánh rc 5 khi thiếu quyền WinError 1314. h xét `core.filemode`. Junction thật, junction thế cha và hành vi Git for Windows với sparse/index tên lạ thuộc Bảng săn.

## NGOÀI RANH GIỚI

- **P3 p2d F01 · `pham-vi-chot-giu-thu-muc`.** Phân loại `.GIT` ở gốc trên ổ không phân biệt hoa, kho trần lồng, thứ nằm trong metadata riêng và ảnh hưởng của thứ tự ứng viên đều được khai. Marker đúng tên đủ để giữ, kể cả marker tình cờ trong thư mục thường.
- **P3 p2d F02 · `ban-sao-luu-khong-phuc-hoi-du`.** Stage xoá, trạng thái của intent-to-add, reflog và đối tượng không ref nằm ngoài bảo vệ nội dung. Sparse bẩn có thể bị backup kế thừa giữ khi bản dựng lại lệch. Đường backup gốc ở lượt áp dụng có thể cập nhật byte index, khác với các lệnh P2.
- G2/G3/G4 và gốc clone nằm trong nơi sao lưu thuộc các đường kế thừa đã khai. Tệp tracked tên `HEAD` ở clone sạch đi tiếp; khi bẩn, backup B thiếu `--` có thể báo lỗi. Tên untracked byte lỗi UTF-8 còn đi qua decode replace trong lõi 574–578. Việc cài wrapper và đổi lịch thuộc các gói sau.
- Windows: lượt hỏi tuổi của B dùng `os.walk` và nhánh xử lý liên kết kế thừa. Bằng chứng g chỉ xác nhận đoạn duyệt P1, chưa đo đường hỏi tuổi hay lệnh gỡ worktree khi gặp junction thật.

## GHI NHẬN

- Ranh giới so từng ứng viên trên cùng trạng thái đĩa có thể che mất dữ liệu khi vận hành bình thường với hai gốc chồng. Nếu B gỡ thư mục cha trước, ứng viên con đã lên danh sách có thể không đọc được và chặn các lần gỡ sau. T giữ cha, nên lượt còn có thể gỡ một clone đứng sau dù clone đó giữ commit riêng chỉ trong reflog. Đây là cơ chế suy từ lõi 749–789, **CHỜ ĐIỀU PHỐI ĐO**. Các dòng 223 và 231 hiện loại hai mắt xích ấy khỏi phạm vi.
- ADR-0070 D8 yêu cầu neo ref máy chủ, tuổi và sao lưu ngoài ứng viên đã đọc lại. D9 miễn E4 cho thao tác ref/tag được liệt kê. Mã thực thi việc gỡ checkout trên máy được khai E4 theo hậu quả, hai tệp không đổi thẩm quyền E5. ADR-0067 QĐ2/QĐ4/QĐ5 đặt duyệt băm, lease E4 và duyệt merge neo SHA ở chủ kho. Commit hồ sơ gọi đây là đặc tả chưa đóng băng. Lời duyệt phạm vi và miễn được đối chiếu từ snapshot và chỉ thị; lượt ngoại tuyến chưa đọc lại comment nguồn.
- Lượt này có 1 P2 và 2 P3 mới. Chốt P2 dành cho thiếu bằng chứng xoá hết ở ca j. Các phép đo đạt trên T mẫu và hồ sơ phân biệt phần chưa có số đo.

- Ba cây sạch, kể cả mục ignored, khi kiểm lại HEAD/tree và trạng thái. `kiem-verdict dac_ta-3.json --truoc …/dac_ta-2.json` rc 0. Hai bản JSON khớp từng byte, SHA-256 `288e45c4c4274392aba669ff130c20683fb76a6ca451f06091e7cd2bbdcec4c3`, giờ UTC `2027-01-01T12:32:55Z`.

KET_LUAN: changes_requested
