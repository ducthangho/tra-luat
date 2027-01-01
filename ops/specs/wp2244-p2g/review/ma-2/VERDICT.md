verdict: changes_requested
reviewed_sha: 9d8c856b35606edc326f7b2ee8475ac6147489cd
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: 18ba646c271c44135c3d107531e12317ab402250d6a78af25827f8ca08b06b87
tree_sha: f86af1aa3bc8065f7ca3a57df90d73af31b0f34d
packet: wp2244-p2g r2 g1 · ma/2

T có đúng một cha B. Hai SHA-256 khớp lời giao và hai tệp khớp từng byte với blob ở commit cấp đặc tả `64a96f3742228ad1052539b7b8cd283ee685ff20`. A1 dựng đúng cây T. Thay T bằng B cho `A1 DO`. Write set khớp lease.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `ho-so/p2g-review/ma-1/VERDICT.md` và bản ghi cùng lượt, neo `18465a205c27137f4f114fe109d474bf0d19407f`. Băm đặc tả r1 khớp verdict cũ. Hai mục sổ `so-xet-lai-{1,2}.yaml` neo đúng ma/1, đúng SHA r1 và hai lớp tương ứng. Đã đối chiếu bản ghi ma/1 với blob của commit cấp đặc tả.

| Finding | Nhãn PROTOCOL §8 | Bằng chứng tự đo |
|---|---|---|
| F09 · gói sai mà vẫn khớp chuỗi con | **ĐÃ VÁ THẬT** | `kiem_goi` ở `ops/don_rac_test.py:2902–2910` áp bản vá lên HEAD sạch, bung tar và so tập đường dẫn, loại, byte/đích liên kết ngoài `.git`. Ba bọc giữ nguyên tiền tố qua được ca ma/1 (rc 0) nhưng bị ca T bắt tại phép so cây phục hồi (rc 3). Hai bọc đổi đường dẫn cũng đỏ ở phép so cây. Bọc làm bản vá không áp được đỏ ở chốt `git apply` trên cả h và i. |
| F10 · đọc hết thư mục trước khi xét mục phải giữ | **ĐÃ VÁ THẬT** | Ca g ở T chạy với blob bọc ma/1 trả 3 tại chốt mới: cả hai lời gọi ném `PermissionError`, không trả đường dẫn nào. Với bọc T, ca g trả 0 trên cả Python 3.13 và 3.11. `ben_trong` dòng 62–71 xét từng mục và đóng iterator khi trả về. |

### Rà lại từng vế trong bảng F09 ma/1

Tự chạy ca từ blob ma/1 với ba bọc có sẵn do ma trận r2 sinh: `goi_dai_hon_moi_add`, `goi_dai_hon_doi_ten` và `goi_dai_hon_ban_add`. Cả ba trả 0 ở ca cũ. Trên r2, phép so của `kiem_goi` kiểm phần mới, tên đích của lần đổi tên, nội dung đã add và tệp chưa theo dõi chung trong cây phục hồi. Bảng ghi phép phản chứng đích danh và nơi còn thiếu phép thử riêng.

| Dòng ma/1 | Đã có phép thử tương ứng trong `ma-tran-r2.py` | Phần còn thiếu phép thử riêng |
|---|---|---|
| b/e · phần sót | `sot_trang_thai_khac` đổi trạng thái nhưng giữ mã. `sot_ghi_them_chi_ap` chỉ phá lượt áp dụng. `sot_doi_byte` và `sot_doi_loai` đổi mục ngay tại tên cũ. `sot_ghi_them_chi_kho`, `sot_chi_ap`, `sot_ma_khac`, `sot_mat_noi_dung`, `sot_mat_thu_muc` giữ phản chứng cũ. | Hai clone `them` và `sua` của e chia sẻ bọc `chi_doi_ten` và `khong_xoa_ma_bao_da_lam`. Từng clone có chốt xoá hết riêng ở dòng 3068–3070. |
| h · phần sửa bị che | `mau_bo_giu_h_*` tách từng giao điểm cờ/mốc giờ và tệp chưa theo dõi, hai mẫu add rồi che, gitlink, quyền bật và worktree. `mau_giu_thua_h_*` và `mau_chi_doi_ten_h_*` tách cả bảy đối chứng Linux. `che_ghi_cay_chi_ap`, `che_ghi_index_chi_ap`, `che_index_ve_HEAD_chi_ap`, `che_ma_khac_chi_ap`, `che_mat_quyen_chi_ap` giới hạn phá ở apply. `goi_dai_hon_moi_add`, `goi_dai_hon_doi_ten`, `goi_sai_duong_moi_add`, `goi_mat_dong_them`, `goi_thieu_tep_moi` tách sai byte, tên và bản vá hỏng/gói thiếu. | `kho_ghi_index_thu_sap_xoa` vẫn dựa vào `m.dang_ap` chưa được thiết lập. Lượt khô có chốt byte riêng ở dòng 3140. Chưa có bọc chỉ làm sai riêng gói của mẫu tắt `core.filemode`. Cùng hàm dựng lại được gọi cho cả mẫu ấy và mẫu `da-add`. |
| f · kho hay phần sót bên trong | `trong_bo_HOA_goc_thuong` và `trong_bo_HOA_goc_clone` tách hai bố trí `.GIT` Linux. `trong_bo_tep_git`, `trong_bo_git_treo`, `trong_bo_clone_con`, `trong_bo_sot_sau` và `che_bo_worktree` đo các mẫu giữ còn lại. `trong_ghi_cay_chi_ap`, `trong_ma_khac_chi_ap` và nhóm `che_*_chi_ap` đo hỏng riêng ở apply. | Hai bố trí Windows thay bằng phần sót chưa đo. Chưa có bọc chỉ làm sai rc/biên nhận packet 7, chỉ xoá giả từng đối chứng f, hay phản chứng tên byte thô riêng trong ma trận. Ca f so rc và cả danh sách biên nhận packet 7, so ảnh và chốt xoá riêng từng mẫu. Tên thô có đột biến `r2244_trong_ten_tran`. |
| g · phạm vi và lỗi đọc | `trong_qua_lien_ket`, `trong_qua_junction`, `trong_khong_thay_goc`, `trong_bo_git_long`, `trong_bo_HOA_long` tách từng vế của lượt trước. `trong_doc_het_truoc` đo đọc tiếp sau mục phải giữ. `trong_nuot_loi_stat` và `trong_boc_loi` đo lỗi stat và đối tượng lỗi. | `trong_boc_loi_mo` và `trong_nuot_loi_mo` chỉ chứng minh chốt với mock lỗi lúc đọc mục đầu tiên. Ca chưa đo lỗi ngay ở lời gọi mở và lỗi đọc tiếp sau một mục thường trong cây không có mục phải giữ, xem F11. |
| i · bản chỉ còn trong index | `mau_bo_giu_i_*` tách cả năm mẫu, gồm trả HEAD, sửa thường, sửa giữ mốc giờ, xoá tệp mới và sparse. `mau_giu_thua_i_con-tren-dia`, `mau_chi_doi_ten_i_con-tren-dia` tách đối chứng. Nhóm `che_*_chi_ap` đo ảnh/index/mã ở apply, gồm `che_index_ve_HEAD_chi_ap` làm mất bản đã add. `goi_dai_hon_ban_add`, `goi_sai_duong_ban_add` và `goi_mat_dong_them` đo giữ tiền tố, sai đường và bản vá không áp được. | Chưa có bọc riêng chỉ làm lần đọc `git show` ở apply sai trong khi byte index vẫn khớp. Ca i đòi cả hai phép kiểm ở từng lượt. |
| j · vật thế chỗ và đích liên kết | `dich_chi_o_luot_kho`, `dich_doi_byte`, `dich_xoa`, `dich_doi_loai` tách lượt và loại thay đổi đích. `mau_bo_giu_j_*`, `mau_giu_thua_j_*`, `mau_chi_doi_ten_j_*` tách theo cờ và bố trí. `che_ghi_cay_chi_ap`, `che_ghi_index_chi_ap`, `che_ma_khac_chi_ap` đo nhóm giữ. Bọc gói thiếu hoặc dư mục và năm bọc ngoài ma trận đo loại, đích và byte. | Chưa tách lỗi gói theo từng cờ/bố trí xoá, và chưa thêm thành viên tar ở bên dưới symlink. Hai bọc `dich_xoa` và `dich_doi_loai` đỏ ở chốt rc toàn lượt, trước phép so ảnh đích. Các bọc đổi byte và thêm mục ở lượt khô/áp dụng đỏ đúng tại phép so ảnh đích. Ca kiểm so ảnh bung riêng theo từng cặp cờ/bố trí, với bộ lọc tar khi bung. |

## FINDING

### F11 · P2 · `nghiem-thu-khong-phu-tung-chot` · điều nghiệm thu (4)

Ca `r2244g` để lọt việc nuốt lỗi phát sinh ngay khi mở thư mục. Bảng ca ở đặc tả dòng 251 yêu cầu ném lại chính đối tượng lỗi mở. Hàm giả `doc` ở `ops/don_rac_test.py:3215–3225` có `yield`. Lời gọi `os.scandir(thu)` dưới mock luôn trả generator. Nhánh `loi == "mo"` chỉ chạy khi gọi `next()` lần đầu. Một bản bọc bắt `PermissionError` chỉ quanh lời gọi mở `os.scandir(thu)` rồi bỏ qua thư mục vẫn vượt qua phép kiểm này, vì lỗi giả đi qua iterator bên ngoài khối bắt lỗi. Bản bọc T hiện để lỗi mở truyền ra ở `ops/don_rac_may_boc.py:62`. Đây là thiếu sót của ca kiểm, cùng lớp nghiệm thu với F09. Chốt của F10 về lỗi đọc tiếp đã có phản chứng riêng.

`trong_nuot_loi_mo` trong ma trận dòng 67 gọi thêm `__next__()` ngay trong khối bắt lỗi, vì vậy nó đỏ cả khi mock chỉ báo lỗi lúc đọc. `trong_boc_loi_mo` dòng 116 bọc lại mọi `PermissionError` từ phép duyệt, nên cũng đỏ với lỗi lúc đọc. Hai phản chứng ấy không tách được lỗi đồng bộ ở lời gọi mở khỏi lỗi đọc trên iterator.

Ca g cũng để lọt việc nuốt lỗi đọc tiếp **sau một mục thường** trong cây không có mục phải giữ. Phép đối chứng ở dòng 3236 gọi với `cay / "d/noi/e"` rỗng, được tạo ở dòng 3204. `yield from that(thu)` chưa trả mục nào khi `doc_do` ném lỗi tại dòng 3233. Một bản bọc chỉ nuốt lỗi từ lần lấy mục kế tiếp sau khi đã xét ít nhất một mục thường vẫn vượt được ca. Mẫu có `.git` trả về trước lần đọc lỗi, còn mẫu rỗng ném ở lần đọc đầu. `trong_doc_het_truoc` đỏ ở mẫu có `.git`, nên chưa khoá vế đối chứng này.

**Gợi ý vá.** Đổi mock ở `r2244g` thành hàm mở bình thường, có thể ném trước khi trả iterator. Trả iterator hiện có ở nhánh mở thành công. Đặt một tệp thường trong `e` trước khi chạy mẫu không có mục phải giữ. Giữ lỗi stat, lỗi mở, lỗi đọc tiếp và junction độc lập để mỗi lỗi phát sinh đúng giai đoạn. Hai bọc đối chứng cần tách lỗi mở và lỗi đọc tiếp sau ít nhất một mục thường.

**CHỜ ĐIỀU PHỐI ĐO** — Cho hàm giả `os.scandir` thường ném đúng đối tượng lỗi ngay lúc gọi với thư mục đích, rồi chạy ca g với bọc giả chỉ nuốt lỗi mở. **CHỜ ĐIỀU PHỐI ĐO** — Cho iterator của cây không có mục phải giữ trả một tệp thường trước khi ném lỗi, rồi chạy ca g với bọc giả chỉ nuốt lỗi đọc tiếp sau mục thường.

## BẢNG LỚP

| `class_slug` | Nguồn, biểu hiện và mức cao nhất còn mở | Hướng xử lý và phép kiểm đóng |
|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F09 ma/1 đã đóng ở phép phục hồi. F11 ma/2 mở **P2** với hai biểu hiện ở chốt lỗi mở và lỗi đọc tiếp của g. Hai lần kế thừa + ma/1 + ma/2 = **4**. | Đưa lỗi vào đúng thao tác được đặc tả, so đối tượng lỗi, giữ đối chứng lỗi stat và lỗi đọc tiếp, rồi đo hai bọc nuốt lỗi ở hai giai đoạn tương ứng. ADR-0069 Q4/Q6 cần mục sổ mới `lop=nghiem-thu-khong-phu-tung-chot loai=ma luot=2` cho lượt này. |
| `pham-vi-chot-giu-thu-muc` | F10 ma/1 đã đóng. Hai lần kế thừa + ma/1 = **3**. | Phép duyệt chỉ đọc đến khi xét thấy lý do giữ. Ca g với bọc ma/1 và bọc T xác nhận hai kết quả khác nhau đúng ở lỗi đọc tiếp. Đã so ưu tiên P0, ngoại lệ `.git` gốc, thứ tự chốt, đường lỗi và symlink/junction. |

Một lớp mở, một finding mở với hai biểu hiện. Tỷ lệ đóng theo lớp của PROTOCOL §12 là 1/2, dù riêng F09 và F10 đều đã vá. Tám lớp kế thừa còn lại giữ số đếm 2, gồm `phan-loai-loi-va-trang-thai-tung-ung-vien`, `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `ban-sao-luu-khong-phuc-hoi-du`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa` và `lich-thu-lai-khong-bao-trum-loi-tai`. Năm lớp khai mang vào với số đếm 0 giữ nguyên số đếm. Chưa chạm dừng cứng ADR-0069 Q4.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Đóng băng và cây Git | Hai SHA-256 đúng, `cmp` của đặc tả, bản vá, A1 và ma trận với blob tại commit cấp đặc tả đều trả 0. A1 đối chiếu cả cây và mode/blob hai tệp. Lõi `ops/don_rac.py` là blob `2583802d1ca5891f94890b302071bc61483c93ee` ở cả B lẫn T. |
| P0 và ưu tiên | Bọc dòng 257–269 giữ thứ tự `may.lien_ket`, `may.nguon_chung`, `may.phan_sot`. `a.hong` ở B chỉ ảnh hưởng nhánh phần sót. Lõi dòng 753–789 vẫn giữ danh sách lỗi riêng và quyết định ứng viên nào giao cho bọc. Ca a/b/e đạt ở T, b/e đỏ với bọc B. |
| P1 và thời điểm | Bọc dòng 234–255 gọi chốt lõi, P1 rồi P2 trong lượt xoá thật. Với thư mục thường, lõi dòng 946–975 xét dấu, packet, Issue, danh sách giữ và tuổi rồi mới chạy P1, trước chốt kích thước. `finally` trả lại `con_moi`. Ca f đo biên nhận packet 7 và đối chứng xoá. |
| Phạm vi và lỗi đọc P1 | Bọc dòng 55–71 so tên ở mọi tầng, chỉ miễn đúng `.git` gốc của chính clone/worktree. `stat(follow_symlinks=False)` và thẻ reparse junction chặn đi xuống đích. Đã đối chiếu lỗi ở stat, mở, đọc tiếp và thứ tự trả về. F10 đóng, ca kiểm lỗi mở và lỗi đọc tiếp sau mục thường có F11. |
| P2 và index thật | Bọc dòng 212–232 dùng tên NUL, tìm gitlink, so index dựng từ HEAD với bản chép, rồi giao phần staged khác HEAD với phần đĩa khác index dựng lại. Hai lượt soi10/11 kiểm thêm split index, sparse, tên thô và hai mẫu ba stage. |
| Tệp thế chỗ và phục hồi | Soi12 T xoá ba mẫu không staged và có `a/note.txt` trong tar, giữ mẫu staged. Soi13 cho cả B và T đưa liên kết và thư mục thế chỗ đã add vào `diff.patch` rồi xoá. Bảng ca h/i/j kiểm riêng mẫu cần giữ và mẫu cần phục hồi. |
| Bảng đăng ký | Nạp `CA`, `DOT_BIEN`, `TU_KIEM` trên B và T, so theo ID, tuple và thứ tự ID chung. CA 125→130, thêm f–j. DOT_BIEN 362→385, thêm 25, bỏ đúng `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong` theo đặc tả, đổi đúng `r2244_nuot_loi_thu_muc`. Nhóm `r2244_` 20→43. TU_KIEM 15→15 nguyên từng mục. Không có ID trùng hay mục mất ngoài hai đột biến đã nêu. |
| Đổi đặc tả r1→r2 | Đã so từng hunk cùng ranh giới nghiệm thu giữ nguyên. Hai blob và delta so với T cũ đúng +10/−9 bọc, +24/−3 ca. Định nghĩa dựng lại, các dòng h/i và lỗi đọc tiếp dòng g đều có chốt tương ứng. Dòng g về lỗi mở và vế lỗi đọc tiếp trong cây không có mục phải giữ có F11. Số đăng ký A3 và số dòng thêm đúng theo phép đo tĩnh. |

## BẢNG ĐO

| Lệnh / phạm vi | Kết quả |
|---|---|
| `git rev-parse HEAD 'HEAD^@'`, `sha256sum wp2244-p2g-r2.md noi-dung-r2.patch`, `git hash-object wp2244-p2g-r2.md` | rc 0, đúng T và một cha B, đúng hai SHA-256; blob đặc tả `5b42f9e6c333b63b90a5e98efdd42a9ffb94b8df` khớp lease. |
| `bash a1-r2.sh <kho tuyệt đối> B T <bản vá tuyệt đối>` và đối chứng T=B | rc 0 cả hai theo giao diện script. Lượt T in `A1 DAT f86af1aa3bc8065f7ca3a57df90d73af31b0f34d`. Đối chứng in `A1 DO` với cây B `e3a7042475d7b72687480f7fbb84d30f308b4bde`. |
| `{python3,/usr/bin/python3.11} -B ops/don_rac_test.py --mot-ca <ca>` | Chạy song song, Python 3.13.18 đạt 10/10, Python 3.11.18 đạt 10/10, mỗi ca rc 0. |
| `python3 ../ma-tran-r2.py "$PWD"` tại `cay-kho` | Lượt chạy đầy đủ rc 0, 186 dòng `OK`, 0 dòng `***`, dòng cuối `XONG 186`. Mỗi ca đích trong lượt này trả 3. Log `tmp/ma-tran.log`. Lượt lọc riêng ban đầu chạm giới hạn 170 giây ở bốn phép h khi chạy cùng các phép khác. Cả bốn phép ấy đỏ đúng chốt trong lượt đầy đủ. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` | rc 0, `43 / 43`, không dòng `XAU`. Bộ phân hạng đòi đúng tín hiệu chốt của ca đích. |
| `PY311=/usr/bin/python3.11 python3 -I -B ops/bien_dich_py311.py` | rc 0, `bien_dich_py311: 112/112`. |
| Bảy ca với `DON_RAC_BOC=<tuyệt đối>/do-san/boc-M.py` | `cmp` xác nhận bọc M trùng blob B. b/e/f/h/i/j rc 3 ở chốt, g rc 4 vì B chưa có `ben_trong`, đúng ngoại lệ A2. |
| Bọc chỉ đổi tên và năm bọc gói sai ở `do-san` | i và j với `boc-chi-doi-ten.py` rc 3 tại chốt xoá hết ở lượt áp dụng. Với bọc hard link, sai đích, thiếu tệp, sai byte hoặc tệp thế chỗ liên kết, j rc 3 ở chốt so ảnh bung. Lần đầu dùng đường tương đối lỗi nạp bọc rc 4. Phép đo được chạy lại bằng đường tuyệt đối, có dòng `DO:<ca>:` trong cả bảy log. |
| `python3 ../ma-tran-r2.py "$PWD" trong_nuot_loi_mo trong_boc_loi_mo trong_doc_het_truoc` | rc 0, `XONG 3`, ba ca g rc 3. Hai bọc đầu làm hỏng phép đo lỗi lúc iterator bắt đầu đọc, bọc cuối làm hỏng chốt lỗi đọc tiếp sau mục phải giữ. |
| `python3 -B ../do-san/soi{10,11,12,13}.py` tại T và soi12/13 với bọc B | rc 0 ở sáu lần gọi. Soi10 giữ `split-da-add`, `sparse-add-roi-tra` và tên byte lạ với index nguyên. Soi11 giữ cả hai cây xung đột và index ba stage. Soi12 xác nhận tar của vật thế chỗ và khác biệt ở mẫu staged. Soi13 xác nhận hai vật thế chỗ đã add vào gói. |
| `python3 -m ruff check --no-cache --select F` trên hai tệp và `git diff --check B T` | rc 0, Ruff in `All checks passed!`. Write set là `ops/don_rac_may_boc.py` và `ops/don_rac_test.py`, +81/−23 và +285/−9. Băm danh sách chuẩn hoá `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c` khớp lease. OID ADR-0053 có tệp, cha chưa có, OID nằm trên first-parent `origin/master` của kho cục bộ đầy đủ. 2 tệp và +366 dòng trong trần sensitive 6 tệp/+450 dòng. |
| A3, trọn bộ, `scripts/tl.py --selftest`, CI Linux | `not_run`. Đặc tả và ADR-0072 đặt sau approve. |
| CI Windows, chạy Windows, full mutant audit, CI hậu merge | `not_run`, có miễn trừ của kế hoạch. |

## CHỐT WINDOWS

Theo ADR-0060 M3, bước 1 xét làn lưu trữ M8. T sửa hai tệp Python nên đi tiếp. Bước 2 khớp `windows: required` trong đặc tả và lease, đồng thời diff chạm dòng dùng `os.name`. Chốt **`required`** tại bước 2. Trạng thái đo là **`not_run`**. Junction trong ca g là mô phỏng. Nhánh `core.filemode=false` được đo bằng Git trên Linux. Miễn CI Windows, đo Windows, full mutant audit và CI hậu merge lấy từ đặc tả và LEASE M-3, Issue #2100 comment `8148417511`. Miễn theo kế hoạch cần neo lại đúng SHA tại K6/K7 nếu có ứng viên được approve.

## NGOÀI RANH GIỚI

- Nợ #2133 đã khai gồm G2 về gốc clone mặc định, G3 về quyền tệp dùng chung inode và G4 về dọn gói sao lưu mang tên sót. Gốc clone nằm trong vùng sao lưu và các đường `xoa_cay` có sẵn cũng nằm ở phần ngoài phạm vi của đặc tả.
- Kho trần, nội dung trong `.git` của chính ứng viên, mục sinh sau chốt và lượt đổi tên thuộc các giới hạn P1/P2. Phần sót mang hậu tố chờ hoặc gặp nhánh giữ trước khi giao cho bọc vẫn theo phân loại lõi dòng 764–779. **CHỜ ĐIỀU PHỐI ĐO** — đo biên nhận phần sót có hậu tố chờ khi lõi đã gặp lỗi đọc.
- Sao lưu ở B dùng `git diff --binary HEAD` thiếu `--` cho clone bẩn có tệp tên `HEAD`. Lỗi dựng lại gói của mẫu `sparse-sua` trong soi10 là ở đường sao lưu cũ, sau khi P2 đã xong. Soi10 tại T ghi biên nhận lỗi, clone còn lại và byte index thay đổi trong lượt áp dụng. Ở lượt khô mẫu ấy có byte index nguyên. Đặc tả loại đường sao lưu của lượt áp dụng khỏi cam kết byte index của P1/P2.
- Chép script lên máy và đổi lịch thuộc phần 3. ASUS, junction thật thế chỗ tệp theo dõi và hai lượt Windows thật chưa có số đo trong lượt này.

## GHI NHẬN

Reviewer Codex, provider `openai_codex`, họ GPT, execution surface `codex_cli`, transport `machine/local`. Môi trường đo Linux x86_64, Git 2.43.0. Executor trong lease là Antigravity/Gemini. ADR-0067 và ADR-0070 giữ thẩm quyền chủ kho đối với merge chạm E4. Phép đo dùng fixture cục bộ do điều phối chuẩn bị, ngoài hai checkout.

Hai checkout sạch khi kiểm lại với `GIT_OPTIONAL_LOCKS=0`, hai HEAD vẫn đúng. Bản ghi `verdict_lop.v1` UTC `2027-01-01T19:53:33Z` qua `kiem-verdict ma-2.json --truoc ho-so/p2g-review/verdict_lop/ma-1.json` với rc 0. `cmp ma-2.json <KET_QUA>` trả 0.

KET_LUAN: changes_requested
