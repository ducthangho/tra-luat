verdict: approve
reviewed_sha: e874e56bd9333da2a2813a755c7cddacd69a41f2
spec_sha256: cc7495f4b1014714ae4968312318f5e65f681c4447d370c5e398b7df02eacbc4

# Review đặc tả wp2244-p2c r4, lượt 4

Reviewer OpenAI Codex, họ GPT, shell cục bộ qua API, offline. Phạm vi là đặc tả và hai blob bản vá trên B. Commit mẫu T là con trực tiếp của B. Đã kiểm HEAD của kho đặc tả và SHA-256 byte tệp trước khi xét nội dung.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng |
|---|---|---|
| F06 | **ĐÃ VÁ THẬT** | So mục `muc_tieu` của r3 tại `daf2369f5e04c78956bde1f2dd5491c24d02be56` với r4. Bỏ mục giữ thư mục vì có đối tượng bên trong, bỏ hook duyệt trong bọc và ca f/g cùng đột biến dành cho chúng. Giữ một biến thể worktree trực tiếp của f trong h theo P2 vốn đã có. R4 dòng 188 và 208 khai việc gỡ qua thư mục cha và chuyển mục bị bỏ sang `wp2244-p2d`. Hai sổ neo lượt 3. |
| F07 | **ĐÃ VÁ THẬT** | Bọc 206–210 dùng chung tuple kết thúc bằng `HEAD --` cho cả index thật và tạm. Test 3075–3078, 3105, 3114–3115 dựng clone sạch có tệp theo dõi `HEAD` và buộc qua/chạy gỡ. h trên T rc 0. Đường tạo gói ở bọc 142 và lõi 649 vẫn thiếu dấu phân cách, đã khai ở r4 dòng 209 như B. |

## GHI NHẬN TRONG KHI XÉT

- P1 ở bọc 224–240, sau liên kết và nguồn chung. Bỏ `a.hong` và hàm `chay` cũ của bọc, lõi 762–789 vẫn theo dõi lỗi đọc. b và e rc 0 trên T, cùng rc 3 ở bọc B vì mã phần sót.
- Lõi 886–889, 924–939 gọi chốt đúng một lần khi có `p_goc`, trước cả thoát của lượt khô và sao lưu/gỡ của lượt áp dụng. Bọc 215–239 gọi chốt gốc trước P2, bắt `Giu` qua thân lõi. Lỗi Git hay thư mục tạm đi qua main 1106–1117.
- A1 trên T in `A1 DAT bcfc79224aab83794553d4337965c7af4ae1303a`; thay T bằng B in `A1 DO`. Sáu ca T đều rc 0, ba đối chứng bọc B đều rc 3. Ruff F và diff --check đều rc 0.

## FINDING

Không có finding mở P0–P3 trong bốn điều ở `ranh_gioi_nghiem_thu`.

F01 giữ trạng thái đóng. Lõi 886–889 xác thực checkout một lần, chốt nằm ở lần gọi 926 cho cả hai loại, ngoài khối xử lý lỗi sao lưu/gỡ. F02 vẫn đóng vì phép duyệt lồng từng đi qua junction đã được bỏ. F03 vẫn đóng vì đường hỏi tuổi và lỗi đọc có từ B, còn lỗi mới của chính P2 dừng ở ứng viên hiện tại đúng dòng 189. F04 vẫn đóng vì không còn ghi chú P3 chứa đường lồng, còn P2 đưa danh sách tên vào ghi chú bằng biểu diễn `repr` của danh sách ở bọc 219, rồi cắt 300 ký tự ở 239. F05 vẫn đóng. Ca theo packet của f thuộc phần bị bỏ, còn h kiểm mode thật sự đổi ở 3094–3097 và đo mode sau mỗi lượt ở 3118. Harness h yêu cầu rc 0 cho cả hai lượt và kiểm từng mục, kể cả đối chứng cuối theo thứ tự dựng.

**So mục tiêu để áp ADR-0069 Q3.** R3 có mục giữ đối tượng bên trong, hook tuổi riêng cho thư mục thường, ngoại lệ theo kích thước/tuổi của hook ấy và hai ca f/g. R4 bỏ chúng, giữ P1, P2 và mục ca kiểm (đổi số P4 thành P3 ở dòng 191). Dấu `HEAD` là đối chứng cho P2 cũ. Worktree mang cờ đã thuộc P2 ở r3 và được chuyển từ f sang h. Hai thay đổi ca kiểm đó không thêm mục tiêu. Bản vá r4 không có `ben_trong`, `may.ben_trong`, `r2244f` hay `r2244g`, và đường xử lý thư mục thường ngoài P1 cùng các chốt bọc cũ quay về nhánh lõi. Q3 thỏa điều kiện bỏ ít nhất một mục và không thêm mục.

## BẢNG LỚP

| Lớp | Số lần tới lượt 3 → tới lượt 4 (gồm kế thừa) | Phạm vi đã quét |
|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | 4 → 4 | F06 đóng. Ưu tiên phần sót, liên kết và nguồn chung, tầng gốc và các kiểu marker lồng đã rút. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan` | 1 → 1 | F07 đóng. Hai diff của P2, đường sao lưu vốn có, tên ref và tên dẫn bằng dấu gạch. |
| `ban-sao-luu-khong-phuc-hoi-du` | 3 → 3 | F01 đóng. Cả hai đường xoá thật, check index thật/tạm, cờ, gitlink, sparse, rename, add và nhánh không sao lưu. |
| `nghiem-thu-khong-phu-tung-chot` | 3 → 3 | F05 đóng. Bằng chứng biên nhận, mode, ảnh cây, xoá hết, đối chứng B và đột biến A2. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 4 → 4 | F03 đóng. Lỗi Git, lỗi I/O tạm và lỗi hỏi tuổi. Lượt khô/áp dụng, theo packet và cả máy. |
| `chay-kho-khong-co-bien-ghi-ro` | 3 → 3 | F04 đóng. Ghi chú P2, lỗi giữa lượt, tệp biên nhận và stdout. |
| `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `neo-commit-bi-xoa-cung-clone` | 2 → 2 mỗi lớp | Biên gỡ, đối tượng chung và ref máy chủ. |
| `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai` | 2 → 2 mỗi lớp | E4/E5, lọc theo packet, đường gương và REST. |
| `dem-lop-ke-thua`, `lich-so-ban-chep-khong-chinh-xac`, `so-dem-thay-doi-bang-ca` | 0 → 0 mỗi lớp | So verdict và sổ tại chỗ, số máy và số đăng ký ca/đột biến. |

## BẢNG SĂN

| Hướng | Đối chiếu đặc tả, mã và ca | Bố trí còn thiếu |
|---|---|---|
| 1. Danh tính và đóng băng | Dòng 44, 51–58, 220, 226. A1 đối chiếu toàn bộ cây và blob, cả đối chứng T=B. Khối diff nhúng dòng 61–169 khớp từng byte với `khac-boc.diff`; tệp đó là phần bọc ở đầu bản vá. Blob lõi giống giữa B và T. | **CHỜ ĐIỀU PHỐI ĐO** ba blob trên base thay thế nếu chọn một master mới, và A1 trên T của lease thật. |
| 2. Thứ tự P1 và điều phối ứng viên | Dòng 176, 209–212. Bọc T 224–240 xét link, nguồn chung rồi tên phần sót trước khi gọi lõi. B 186–216 chỉ dùng `a.hong` để chọn cách xử lý phần sót; T bỏ hàm `chay` của bọc nhưng vẫn dùng `m.chay` của lõi 64–67. Lõi 749–789 phân loại symlink và trạng thái tên chờ trước khi giao sang bọc. b/e đo mã và phần còn lại. | **CHỜ ĐIỀU PHỐI ĐO** phần sót thật khi mất `.git` hoặc còn metadata, đồng thời là nguồn chung, đứng trước và sau lỗi đọc, và tên có hậu tố chờ không hợp lệ. |
| 3. Chốt trước từng lần xoá trực tiếp | Dòng 174, 177, 190. Lõi 37, 704–722 cộng một giây bù phần lẻ bị cắt vào đủ 15 ngày. Lõi 774 truyền `p_goc`, 782 không truyền khi chỉ đổi tên. 901–926 thực hiện các chốt của lõi rồi gọi chốt gốc và P2, trước 929–939 và trước hai kiểu gỡ ở 693–701. `Giu` vượt hàm lõi vì chốt nằm ngoài khối `except OSError`; bọc ghi chính mã giữ. h gồm clone và worktree liên kết. | **CHỜ ĐIỀU PHỐI ĐO** đối chứng worktree sạch được Git gỡ cả đăng ký, lượt chỉ đổi tên của cả hai loại khi có cờ, và lỗi tạm ở phép nhận đúng checkout. |
| 4. Cờ, gitlink, index cũ/tạm và sparse | Dòng 178–187, 190. Bọc 194–211 đọc byte NUL không gộp theo khoảng trắng. `ls-files -v` cho chữ thường ở assume-unchanged, `S/s` ở skip-worktree; `ls-files -s` nhận mode 160000. `lstat` phân ENOENT/ENOTDIR là đường không tồn tại, các lỗi I/O khác giữ mục. Index tạm dựng từ HEAD với fsmonitor/sparse checkout tắt cho riêng index tạm. Diff thật dùng cấu hình clone, và cặp diff vẫn áp EOL, bộ lọc, filemode. Không cấp đường index thật cho `read-tree`; các phép đọc dùng `--no-optional-locks`. h đo cờ, gitlink và mốc giờ. | **CHỜ ĐIỀU PHỐI ĐO** cone sparse thật có sparse-index và tệp bỏ qua xuất hiện lại, cờ kép, lỗi lstat khác ENOENT/ENOTDIR, split index với shared-index đang dùng, Git fsmonitor và byte của index clone/worktree trước/sau. h chỉ dựng skip-worktree thủ công. |
| 5. Đổi tên, tệp đã add và cú pháp Git | Dòng 185–187, 198, 209. Cả hai diff dùng `--name-only -z --no-ext-diff --no-renames HEAD --`, nên rename không chênh tập tên chỉ vì một phía nhận diện rename. h đo không giữ nhầm clone có add/mv và đọc `diff.patch`, giữ clone có cờ dù diff đã kể tệp stage, rồi xoá đối chứng sạch có tệp `HEAD`. Tên đường đi từ đầu ra NUL sang Python, không được ghép lại thành option. `--` chặn nhập nhằng revision/pathspec. | **CHỜ ĐIỀU PHỐI ĐO** tên bắt đầu bằng gạch, tên ref khác, tab/LF/byte lỗi UTF-8, worktree sạch có tệp `HEAD` và clone bẩn `HEAD` ở đường sao lưu cũ. |
| 6. Lỗi chốt mới theo packet | Dòng 177, 189–190. Lọc nhánh của packet ở lõi 892–900 trước chốt, dù bước nhận cây Git và đọc HEAD có thể thất bại trước đó như B. Bọc 195–197 đổi mọi rc khác 0 thành `Dung(3)`. Lỗi khởi chạy, tạo/dọn temp và lỗi của chốt gốc đều lên main 1106–1117 ở cả hai lượt. Ứng viên hiện tại chưa được sao lưu/gỡ, ứng viên sau chờ. Lệnh theo packet và cả máy dùng cùng đường này vì `p_goc` tới hạn đi qua 774, bên ngoài `try` ở 781. | **CHỜ ĐIỀU PHỐI ĐO** tiêm lỗi từng lệnh Git và tạo/dọn temp khi có ứng viên hợp lệ đứng sau, khô/áp dụng, cùng packet và khác packet. Thử thêm checkout có cấu hình filter không gọi được và partial clone thiếu tree khi offline. |
| 7. Kiểm từng ca và tín hiệu | Dòng 191–198, 221–222. b 2934–2940 đòi rc 3 đúng bố trí, cả mục lỗi và mục sau lỗi, và đọc nội dung tệp `x` phần sót. e 3035, 3046–3061 kiểm thư mục con `x` và biên nhận mỗi lượt, buộc sao lưu và phục hồi ở đối chứng bẩn, buộc giữ khi gói lệch. e 3062–3066 còn kiểm lỗi đổi tên trước khi mất byte và không còn tên tạm sau gỡ. h 3074–3120 dựng đúng chín clone và một worktree giữ, bốn clone đối chứng, kiểm status/diff đầu vào và bắt buộc từng mã/ảnh ở cả hai lượt. Kiểm mode chỉ miễn ở Windows. Ca không thể xanh nhờ mục bị bỏ qua hoặc biên nhận dở dang. | **CHỜ ĐIỀU PHỐI ĐO** nếu cần mở rộng bằng chứng ngoài bảng, so byte index riêng của worktree trong Gitdir và thêm mẫu có junction với Windows. Các mục đó không thuộc định nghĩa ảnh ở dòng 193. |
| 8. Thư mục cha sau thu hẹp | Dòng 188, 208, lõi 749–756, 775–779, 946–986. P2 chỉ hỏi chính checkout, thư mục cha thường vẫn H16. `xoa_cay` 39–47 giữ nguyên và có đường H17 riêng ở lõi 1017–1036. F06 theo mục rút ra, không còn lời hứa giữ bất kỳ marker lồng nào. | **CHỜ ĐIỀU PHỐI ĐO** ba biến thể F06 cũ và thư mục thường chứa worktree được xử lý trước cha, trong `wp2244-p2d`. |
| 9. Biên nhận, số liệu, thẩm quyền | Bọc 197 dùng `e!r`; 219 dùng biểu diễn danh sách tên; lõi 1106–1128 ghi trạng thái dừng nếu có mục trước đó, rồi trả mã. Dòng 41–47, 228–246 được đối chiếu với sổ r3, ADR và số đếm. 4+37=41, 4+21=25, 25+9+7=41. | **CHỜ ĐIỀU PHỐI ĐO** log máy thật, nhóm chín sparse và bảy clone chưa so, ASUS có phần sót hay không, biên nhận tên lạ thực địa và bằng chứng neo miễn ở SHA ứng viên thật. |

Ở h, `cay_du` 2892–2894 có mục gốc, loại entry, đích link, byte tệp và bỏ `.git/index`, đúng phạm vi ảnh của dòng 193. Hai mẫu add rồi che kiểm mode trước và sau `chmod`, diff không có dòng mode, và mode 0755 sau mỗi lượt (3092–3097, 3118). Bốn mẫu xoá kiểm `da_lam` và không có tên nào ở cha chứa tên cũ (3114–3115). Mẫu add/mv còn đòi hai dấu của thay đổi trong bản vá (3119–3120). Mẫu `mot-phan` xác nhận tệp skip vắng; nó không giả làm ca cone sparse-index thực.

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18, Ruff 0.17.8. Dùng `TMPDIR=$PWD/tmp` với PWD tại gốc sandbox, Python `-B` cho ca và đột biến. Scratch quan sát khi chạy song song khoảng 47 MiB trong `tmp`; A1 dùng `env -i`, tạo hai clone shared tầm 3,1 MiB mỗi cây trực tiếp trong `/tmp`. Tổng phần phát sinh dưới 1 GB.

| Phép đo | Kết quả |
|---|---|
| Neo đặc tả và nội dung | HEAD kho `e874e56bd9333da2a2813a755c7cddacd69a41f2`, cây `0851b20332412f42e9ed153669f7b385099f6846`. SHA-256 đặc tả như đầu verdict. SHA-256 vá `059ba98dbca62ba7e0cb42801b5148f6d8e474d36ed883a7efb48c8c7a8159aa`. |
| B và T | B `404dc4ee2d8ebdb91f35f0262a2e9011d89b7b90`, cây `401b10a807985bd726ac49a2d59934ea2da8c779`; T mẫu `0423a558711c47d1da6fecd2b108538f763b20c0`, cây `bcfc79224aab83794553d4337965c7af4ae1303a`, con trực tiếp của B. Hai cặp blob mode 100644 và blob lõi `2583802d1ca5891f94890b302071bc61483c93ee` khớp. |
| A1 và đột biến | `bash cay-kho/ops/specs/wp2244-p2c/a1.sh <cay-T> <B> <T> <vá>` dùng đường dẫn tuyệt đối cho checkout và vá. rc 0, `A1 DAT bcfc79224aab83794553d4337965c7af4ae1303a`. Thay T bằng B: rc 0 theo thiết kế, `A1 DO: T co cay 401b10a807985bd726ac49a2d59934ea2da8c779, dung ra bcfc79224aab83794553d4337965c7af4ae1303a`. |
| A2, sáu ca trên T | Trong `cay-T`, sáu tiến trình song song `python3 -B ops/don_rac_test.py --mot-ca <ID đầy đủ>`. a, b, c, d, e, h đều rc 0. |
| A2, đối chứng âm | `cmp` bọc B cung cấp với blob B rc 0. Cùng lệnh ca, đặt `DON_RAC_BOC` tới `do-san/boc-B.py` bằng đường tuyệt đối: b rc 3 vì `D8.doc_loi` ở phần sót, e rc 3 vì `se_lam` ở lượt khô, h rc 3 vì mẫu assume-unchanged ghi `se_lam` ở lượt khô. Cả ba có tín hiệu `DO:<ID ca>:`. |
| A2, đột biến | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` trong `cay-T`: rc 0, `29 / 29`, không có dòng `XAU`. Harness dòng 3627–3673 đòi ca gốc đạt, neo duy nhất và rc 3 với đúng ID đích. |
| Bảng CA, DOT_BIEN, TU_KIEM | Đọc dữ liệu đăng ký trong B và T. CA 125→126, thêm đúng h. DOT_BIEN 362→371, nhóm `r2244_` 20→29: mười đột biến mới của P2 và một của P1; bỏ đúng `r2244_sot_khong_go`, `r2244_sot_xoa_sau_khi_hong`. Tuple duy nhất thay là `r2244_nuot_loi_thu_muc`, đổi neo qua nhánh `Giu` và giữ nguyên câu hỏi thử. TU_KIEM 15→15, cùng tuple. Mẫu số A3 đúng. |
| Kiểm rẻ, kích thước và lớp | `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` rc 0, `All checks passed!`. `git diff --check B T` rc 0. Numstat +45/−21 và +75/−7, cộng +120/−28 đúng write set. Classifier `_tinh_lop_tu_write_set` trả `sensitive`. |
| A3 và phép đo theo mốc sau | A3, selftest, Windows local, Windows CI, audit đột biến đầy đủ, CI Linux ứng viên thật và CI hậu merge đều `not_run` ở lượt này. A3 theo ADR-0072; các miễn theo dòng 46 và chỉ thị lượt review. Con số đăng ký ca/đột biến ở hàng trên là kiểm tĩnh. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp vì diff mẫu sửa mã `ops/`; bước 2 khớp vì dòng 25 khai `windows: required` và diff ca kiểm thêm `os.name`. Chốt **required** ở bước 2. `packet_loop._phan_loai_windows` trả `required`. M9 áp audit đột biến đầy đủ vì có `ops/*.py`.
2. M3(a) `not_run` theo miễn đo được giao. Chưa có cặp Windows cùng máy có ID và kết quả từng ca nên không gọi là xanh. Dừng trước (b) và (c). CI Windows cũng `not_run`. Dòng 46 yêu cầu gắn lại miễn với SHA sau khi có ứng viên được approve.
3. Bọc 29–31 và 199–203 dùng `os.path.abspath` rồi thêm `\\?\` cho đường ổ đĩa tuyệt đối khi `lstat` tên skip-worktree. Đường đã có hai gạch chéo ngược giữ nguyên, gồm UNC thường và extended UNC. Đo xử lý chuỗi bằng `ntpath` trên Linux cho 3.11.18, 3.12.3, 3.13.18 cho cùng dạng đường gốc/đường con. Git nhận `-C` với checkout tuyệt đối theo cách lõi đã dùng, và index tạm truyền bằng biến môi trường. Đường UNC dài, thao tác Win32 thực tế và Git for Windows `not_run`.
4. Bọc 34–47 dùng callback ba đối số với `onerror` ở 3.11, `onexc` từ 3.12. Đọc `shutil` cho thấy cách bỏ qua đích junction tương ứng là tag mount-point ở 3.11, `is_junction()` ở 3.12 và chế độ nội bộ của `os.walk` ở 3.13. Lõi 695 gọi Git để gỡ worktree. Duyệt tuổi ở bọc 123–135 có thể đi qua junction; phần này có từ B.

## NGOÀI RANH GIỚI

- G2 gốc clone mặc định thiếu `--goc-clone`, G3 đổi thuộc tính chỉ đọc của inode dùng chung, G4 phần sót dọn gói quá hạn là nợ #2133. H17 ở lõi 1017–1036 không hỏi gốc clone đặt trong thư mục sao lưu. Không thuộc thay đổi P1/P2.
- Xoá qua thư mục cha có clone, worktree hoặc phần sót lồng là việc của `wp2244-p2d`. R4 dòng 188 và 208 chỉ rõ phạm vi. Đường clone bẩn có tệp `HEAD` lỗi tạo bản vá và giữ với `loi` như B khi tới bước sao lưu, đúng dòng 209.
- Thay đổi bị EOL/filter/filemode loại, thay đổi không cờ ở tên đã có trong diff thật, bản chỉ còn ở index hoặc reflog và thao tác đồng thời sau chốt là giới hạn đã khai hay có từ B. Phần 2b, chuyển lịch phần 3 và khai phụ thuộc riêng cho bọc thuộc phạm vi khác. PR chạm chính ca kiểm nên bộ đăng ký được chọn.

## GHI NHẬN

- Ranh giới để lại khả năng mất dữ liệu trong thao tác Git bình thường. Sửa tệp, `git add`, rồi chép bản HEAD trở lại tệp làm bản sửa chỉ còn trong index. Status có thể bẩn trong khi hai diff tới HEAD rỗng. Lõi 924–939 gọi sao lưu, nhưng bọc 142–168 có thể chỉ lưu gói tệp chưa theo dõi, rồi gỡ luôn index/object chứa bản stage duy nhất. Có từ B và được khai ở dòng 186. **CHỜ ĐIỀU PHỐI ĐO** với cùng bản stage trên B, T và đối chứng giữ byte sửa trên đĩa, kiểm khôi phục từ gói thực.
- Trường hợp khác có thể làm mất phần sửa là một worktree trực tiếp đã nhận `giu` nhưng bị gỡ theo một thư mục cha tới lượt H16. Lõi xét các worktree đăng ký trước ứng viên gốc clone (749–756), rồi xử lý thư mục cha độc lập (946–986). Biên nhận giữ ở worktree không đủ để bảo vệ nó ở bước sau. Đây là khe hở có sẵn của đường gỡ qua cha, phần rút ra phải xong trước khi chuyển lịch theo dòng 208. **CHỜ ĐIỀU PHỐI ĐO** worktree có index che phần sửa, nằm sâu trong thư mục cha có dấu Issue đóng, cả khô và áp dụng, kiểm sau toàn lượt.
- ADR-0067 E4 áp theo hậu quả xoá thật trên máy; E5 không đổi. ADR-0070 D8 đặt điều kiện xoá và đọc lại gói, miễn E4 theo D9 chỉ dành cho luồng ref đã khai. Dòng 231 giữ duyệt băm, cấp lease và duyệt merge neo SHA của chủ kho. Lượt này dùng hồ sơ tại chỗ và chỉ thị về việc đã đăng hai mục sổ và miễn đo. Trạng thái comment, số đo gốc hai máy và lần neo miễn vào T thật chưa được đối chiếu từ mạng.
- Dòng neo ADR-0053 duy nhất. OID land có tệp ADR, cha đầu chưa có tệp và OID nằm trên first-parent `origin/master` cục bộ. Không xác nhận được độ mới của ref offline; +120 trên hai tệp đạt cả trần 6 tệp/+450 và trần cũ 3 tệp/+300.
- Mười lớp kế thừa ở dòng 235 đủ hai lần theo Q3, kể cả lịch sử đã mang vào tiền nhiệm. Ba lớp khai mang vào 0 không đạt ngưỡng hai lần ở tiền nhiệm. Các lần xuất hiện đến lượt 3 khớp dòng 239. Lượt này đóng 2/2 finding trước và không có lần xuất hiện thứ năm hay hai chuyển tiếp liên tiếp dưới 50%. JSON chỉ có hai dòng lớp phải đóng vì Q5 ràng buộc bảng máy đọc theo tập lớp mở ở lượt liền trước và tập finding của lượt này.
- Bộ chọn CI `chon_bo` trả `True` cho `ops/don_rac_test.py` vì diff chạm chính ca kiểm. Kiểm lại cả ba HEAD và trạng thái porcelain gồm tệp bỏ qua, tất cả sạch. Cả hai bản JSON qua `kiem-verdict` với lượt 3, rc 0, và khớp từng byte theo `cmp`.

KET_LUAN: approve
