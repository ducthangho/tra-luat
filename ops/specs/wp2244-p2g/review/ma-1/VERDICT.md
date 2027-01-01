verdict: changes_requested
reviewed_sha: 18465a205c27137f4f114fe109d474bf0d19407f
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: 8a5a13e4f7674fd3cee51a3aeaa4c71bad28875a6b917d737354a307e551a5de
tree_sha: 1d502d841230748d9578bddbc166e268464fa501
packet: wp2244-p2g r1 g1 · ma/1

Xác minh ban đầu hoàn tất. T có đúng một cha B, cả hai SHA-256 khớp bản trong commit cấp đặc tả. A1 dựng đúng cây T `1d502d841230748d9578bddbc166e268464fa501`; đối chứng dùng B in `A1 DO`. Chênh lệch nằm đúng hai tệp trong lease.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là `wp2244-p2f ma/3`, SHA `d64430aa92b72e81186307efae95a29c4369b9f3`. Băm của đặc tả r3 khớp verdict và sổ tách. Git xác nhận blob bọc không đổi và riêng tệp ca đổi +9/−6.

| Finding | Nhãn PROTOCOL §8 | Bằng chứng tự đo |
|---|---|---|
| F06 · sai loại của liên kết trong gói | **ĐÃ VÁ THẬT** | `boc-hard-link.py` và `boc-tep-thay-lk.py` đều làm j trả 3 ở ảnh bung cho `lien-ket skip-worktree`. Ảnh lần lượt thiếu `d` và có `d` là tệp thường. Ca lấy từ blob ma/1 trả 0 với bọc hard link. Bọc T đạt trên cả hai Python. |
| F07 · sai chuỗi đích trong gói | **ĐÃ VÁ THẬT** | `boc-dich-sai.py` làm j trả 3 ở ảnh bung với đích có dấu gạch chéo ngược. Ca lấy từ blob ma/2 trả 0 với cùng bọc sai đích. `cay_du` của T so kết quả nguyên của `os.readlink`. |
| F08 · cây đích bị đụng trong lượt dọn | **ĐÃ VÁ THẬT** | Lấy riêng blob ca kiểm của ma/3 vào scratch, chạy với đúng bọc `dich_them` do `ma-tran.py` có sẵn sinh. Ca cũ trả 0. Ca T trả 3 ở `ap=True: đích của liên kết bị đụng`, ảnh thực có tệp `la` bên cạnh `b`. T kiểm ảnh sau cả lượt khô và lượt áp dụng ở dòng 3282. Ma trận hiện có phản chứng cho lượt áp dụng. |

## FINDING

### F09 · P2 · `nghiem-thu-khong-phu-tung-chot` · điều nghiệm thu (4)

Hai phép kiểm bản đã add trong `diff.patch` chấp nhận nội dung khác mẫu. `ops/don_rac_test.py:3136–3137` của h tìm chuỗi con `+moi add` và `rename to a2` trong cả tệp. Nội dung dài hơn cùng tiền tố, tên đích bắt đầu bằng `a2` hoặc đoạn khớp thuộc phần khác của bản vá đều có thể thoả phép kiểm. `ops/don_rac_test.py:3251–3253` của i dùng cùng kiểu tìm chuỗi con cho `+da add`. Hai ca đều đòi xoá hết clone nên phép kiểm cần xác nhận đúng nội dung có thể phục hồi theo đường dẫn đã hứa. Các bọc `goi_mat_tep_moi_add`, `goi_mat_doi_ten` và `goi_mat_ban_add` chỉ thay tiền tố bằng chuỗi khác, nên vẫn đỏ mặc dù chốt chấp nhận dữ liệu sai giữ nguyên tiền tố.

Bảng sau quét từng dòng bảng ca tại đặc tả 244–249. Cột cuối tách các vế mà ca đã có khẳng định nhưng ma trận chưa cô lập, và đánh dấu nơi chính khẳng định có thể lọt lỗi. Một bọc làm hỏng hai lượt hoặc nhiều mẫu chỉ cho dấu đỏ ở chốt thất bại đầu tiên.

| Dòng | Các chốt đã đối chiếu và phản chứng đang có | Vế chưa có bọc chỉ đích danh |
|---|---|---|
| b/e · phần sót | b kiểm `giu/may.phan_sot` và ảnh trong lượt áp dụng sau thư mục hỏng. e kiểm chúng ở hai lượt và kiểm `da_lam` cùng tên sót cho cả clone có tệp mới và clone có sửa. Ma trận thêm mục, bỏ tệp, bỏ thư mục, đổi mã, ghi thêm chỉ ở lượt khô và bỏ chốt ở lượt khô. Hai bọc không xoá hết của e chạm đường xoá chung. | Bọc còn thiếu cho trạng thái khác `giu` khi mã và cây đúng, hỏng riêng lượt áp dụng của e, và đổi byte hoặc loại của mục còn nguyên tên thay cho thêm/bớt mục. Hai đối chứng xoá hết của e chưa có bọc làm sai riêng từng clone trong khi báo đúng cho clone kia. |
| h · phần sửa bị che | Có mẫu status sạch và mẫu thêm tệp chưa theo dõi cho từng cờ và mốc giờ, hai mẫu đã add rồi sửa tiếp, quyền bật/tắt, gitlink và worktree. Ca kiểm cặp trạng thái/mã, ảnh, byte index và quyền hoặc `show` ở vị trí tương ứng; kiểm xoá hết, index lượt khô và hai mẩu bản vá ở các đối chứng. Ma trận có nhóm `che_*`, chỉ đổi tên và ba bọc cho index/gói liên quan. Đột biến đăng ký `r2244_che_bo_kho_con` đo riêng gitlink. | Ma trận chưa thử riêng gitlink, từng giao điểm cờ/mốc giờ với có hoặc không có tệp chưa theo dõi, hai mẫu add-rồi-che theo từng cờ, hay mỗi kết quả đối chứng `sach`, chỉ có từng cờ, quyền tắt, `mot-phan`, `da-add`, `tep-HEAD`. Các bọc tác động chung đến ảnh, index, trạng thái và quyền chưa cô lập lỗi chỉ xảy ra khi áp dụng. Bọc ghi index đối chứng không giới hạn lượt khô thật sự, vì `m.dang_ap` không được đặt. Chưa đo hỏng bản vá giữ tiền tố, sai đường dẫn hoặc bản vá không áp dụng được (**lọt qua chốt hiện tại**). |
| f · kho hay phần sót bên trong | Ca đọc JSON biên nhận, so ảnh sáu thư mục được P1 giữ, ảnh và byte index của worktree con ở P2, `D8.dau`, tập biên nhận và rc theo packet 7, cùng bốn đối chứng xoá hết. Có bọc riêng bỏ tệp `.git` của worktree con, bỏ liên kết treo, bỏ clone con, bỏ phần sót sâu, bỏ worktree P2 và kiểm P1 quá sớm. | Thiếu bọc tách `.GIT` của thư mục thường và `.GIT` cạnh `.git` của clone; hai mẫu Windows thay bằng phần sót chưa đo. Thiếu bọc chỉ làm sai biên nhận hoặc rc của truy vấn packet 7 trong khi lượt toàn cục đúng. Các bọc thay ảnh/byte index/mã chưa tách lượt áp dụng, và bọc chỉ đổi tên/báo xoá giả chưa tách từng đối chứng clone sạch, worktree sạch, thư mục packet 9 và 7. Đột biến tên thô không có bản tương ứng trong ma trận, nhưng được đo trong nhóm 42. |
| g · xem bên trong | Ca gọi trực tiếp, kiểm bỏ `.git` gốc của chính ứng viên, nhận `.git` gốc khi không miễn, nhận ba đường dẫn, không đi qua symlink/junction và ném lại chính đối tượng lỗi stat/mở. Ma trận có bỏ ngoại lệ gốc, chỉ duyệt tầng gốc, đổi đường dẫn, bỏ phần sót, nuốt từng lỗi và bọc lại cả hai lỗi. | Thiếu bọc ma trận chỉ đi qua symlink, chỉ đi qua junction, trả đối tượng lỗi khác riêng cho lỗi mở, hoặc xử sai riêng kết quả `.git` ở gốc khi không miễn hay một trong hai đường dẫn `.git` lồng. Hai trường hợp theo liên kết/junction và phân biệt hoa thường có đột biến riêng trong bảng đăng ký. |
| i · bản chỉ còn trong index | Năm mẫu staged có thay đổi trên đĩa và một đối chứng còn bản staged; kiểm trạng thái/mã, ảnh, byte index, `show`, xoá hết và mẩu `diff.patch`. Ma trận có bọc bỏ hai loại tệp vắng chung, bỏ cờ S, ghi ảnh/index, chỉ đổi tên và đổi chuỗi bản vá. Đột biến đăng ký có chốt mốc giờ và giao hai tập khác biệt. | Thiếu bọc tách riêng trả về HEAD, sửa tiếp thông thường, sửa tiếp cùng mốc giờ, và phân biệt bỏ riêng tệp mới đã xoá với tệp sparse. Thiếu phản chứng ảnh/index/`show` chỉ hỏng ở apply và bản vá sai nhưng còn tiền tố hoặc nằm ở sai đường dẫn (**lọt qua chốt hiện tại**). |
| j · vật thế chỗ và đích liên kết | Tám mẫu đủ hai cờ và bốn bố trí. Ca kiểm giữ bốn mẫu staged cùng ảnh, byte index khô trên tám và apply trên bốn giữ, xoá hết bốn mẫu không staged, cây bung và cây đích. Ma trận đo `dich_them` ở apply, thiếu liên kết, thêm mục gốc, giữ thừa, ghi ảnh/index và chỉ đổi tên. Năm bọc ngoài ma trận đo thêm sai loại, sai đích, thiếu, sai byte, tệp thay liên kết. | Thiếu bọc chỉ đụng đích ở lượt khô, hoặc sửa/xoá mục có sẵn hay thay loại của mục trong cây đích khi giữ nguyên tên; cũng thiếu bọc chỉ làm sai trạng thái, ảnh hoặc index của nhóm giữ ở apply. Phản chứng gói chưa tách từng cờ và từng bố trí xoá; chưa có phản chứng ma trận cho mục dư bên dưới liên kết. Bộ lọc `tar` cục bộ trên cả hai Python từ chối thành viên có đường đích sau khi phân giải nằm ngoài gốc bung. |

**CHỜ ĐIỀU PHỐI ĐO** — áp bản vá của h/i lên HEAD sạch và so đúng đường dẫn/byte, rồi chạy các phản chứng giữ nguyên tiền tố và các phản chứng theo từng vế còn thiếu trong bảng, nhất là cây đích của j đổi riêng ở lượt khô.

### F10 · P2 · `pham-vi-chot-giu-thu-muc` · điều nghiệm thu (2)

Đặc tả dòng 230 yêu cầu P1 dừng ở lý do giữ đầu tiên và không thấy lỗi trong phần chưa duyệt. `ops/don_rac_may_boc.py:62–67` lấy hết iterator bằng `list(os.scandir(thu))` rồi mới xét tên. Nếu iterator đã trả một mục phải giữ như `.git`, sau đó phát sinh lỗi I/O khi đọc tiếp cùng thư mục, lệnh `list` ném lỗi trước khi chốt xét mục đó. Ứng viên đi qua đường lỗi và lượt dừng. Theo đặc tả, chốt phải ghi `giu/may.ben_trong` và lượt tiếp tục xét ứng viên sau. Kiểm g hiện mô phỏng lỗi ngay khi mở, hoặc khi hỏi loại mục. Hai phép này không chạm lỗi đọc tiếp sau mục đầu tiên. Có thể duyệt trực tiếp trong context manager của `os.scandir` để trả kết quả ngay khi xét thấy tên giữ và vẫn đóng iterator.

**CHỜ ĐIỀU PHỐI ĐO** — cho iterator thư mục trả một tên phải giữ rồi lỗi khi đọc phần tiếp theo, và kiểm P1 trả đường dẫn của tên đó.

## BẢNG LỚP

| `class_slug` | Kết quả và số lần | Hướng sửa chung và phép kiểm đóng |
|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | Mở P2 · F09. F06–F08 đóng ở các phản chứng gốc. Hai lần kế thừa cộng ma/1 thành ba theo ADR-0069 Q4. | Dùng phép so theo đường dẫn và byte sau khi phục hồi; thử độc lập từng vế trong bảng ca, với chốt đỏ đúng mẫu và đúng lượt. |
| `pham-vi-chot-giu-thu-muc` | Mở P2 · F10 ở P1. Hai lần kế thừa cộng ma/1 thành ba. | Duyệt tới chốt giữ đầu tiên; đối chứng lỗi đọc xảy ra trước và sau mục đủ điều kiện giữ. |
| `ban-sao-luu-khong-phuc-hoi-du` | Không phát hiện sai lệch mới trong đường sao lưu chạy thật, giữ số đếm 2. | Soi10–13 và đường tar/diff ở h/i/j. Lỗ hổng phép kiểm gói thuộc F09. |

Bảy lớp kế thừa còn lại giữ số đếm 2: `phan-loai-loi-va-trang-thai-tung-ung-vien`, `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai`. Năm lớp khai kế thừa 0 vẫn là 0. Hai lớp mở, hai finding. ADR-0068 Q1 và ADR-0069 Q4–Q6 yêu cầu điều phối xét lại cách làm và ghi mục sổ mới cho từng lớp mở, neo ma/1 và SHA T. Lượt này chưa chạm ngưỡng dừng cứng của packet kế nhiệm.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng trên B/T |
|---|---|
| Đóng băng và provenance | SHA-256 đặc tả và bản vá trùng blob tại commit cấp đặc tả `144c6cbe6f2412efa600c536fb3ebf6e0f30fd62`. Blob đặc tả `62e8f3a0a355e66f1cea671cf73b921ed2a40231`. `a1.sh` và `ma-tran.py` cũng trùng byte với bản ở commit cấp. |
| P0 và chốt ưu tiên | Bọc 256–273 giữ thứ tự liên kết ngoài gốc, nguồn dùng chung, phần sót. a/b/e đạt ở T. bọc B làm b/e đỏ. Đối chiếu `ops/don_rac.py:749–789` cho thấy ứng viên bị chặn trước khi giao qua bọc vẫn đi đường lõi. |
| P1 và thời điểm gọi | Clone/worktree chạy chốt gốc, P1 rồi P2 trước sao lưu. Thư mục thường chạy sau dấu, packet, Issue, danh sách giữ và tuổi; hàm tuổi được trả lại bằng `finally`. f/g đạt. Kiểm thứ tự đọc iterator phát hiện F10. |
| P2 và index | So byte index thật và bản dựng HEAD/index qua lệnh có NUL. h/i đạt. soi10 thấy staged ở split index, sparse và tên byte lạ. soi11 giữ hai mẫu index có ba stage, byte index không đổi ở cả hai lượt. |
| Vật thế chỗ và phục hồi | soi12 trên T cho ba mẫu không staged đi đường gói `a/note.txt`, và giữ mẫu staged với `may.sua_bi_che`. soi13 trên B và T đưa cả liên kết và thư mục thế chỗ đã được add vào `diff.patch` rồi gỡ. i/j đỏ với bọc chỉ đổi tên. |
| Chốt ca và bọc giả | Đọc từng hàng b/e/h/f/g/i/j, so cả hai pha và từng mẫu với bọc ma trận. F08 tự đo trên ca cũ và ca T. Gói sai và chỉ đổi tên trả 3; các vế bỏ lọt và phần ma trận chưa cô lập ghi trong F09. |
| Đăng ký ca và đột biến | Nạp `CA`, `DOT_BIEN`, `TU_KIEM` ở cả hai checkout, so theo ID, nội dung bộ tuple và thứ tự. `CA` 125→130, thêm f–j. `DOT_BIEN` 362→384, thêm 24, bỏ đúng `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong` theo đặc tả, đổi đúng neo `r2244_nuot_loi_thu_muc`. Nhóm `r2244_` 20→42. `TU_KIEM` 15→15 nguyên từng mục. ID chung giữ thứ tự và cả ba bảng có ID duy nhất. |
| Các câu đặc tả thay đổi | So từng hunk r3→r1. Mốc dừng, hai lần kế thừa và lịch sử khớp verdict/sổ tách. Băm, blob test, +9/−6 và numstat khớp Git. Ba vế mới về ảnh phần sót b/e và xoá hết e có khẳng định ở 2944, 3054, 3059, 3068. Vế ảnh cây đích sau từng lượt có khẳng định ở 3282. A2 thêm 93 phép ghép bọc với ca, từ 51 biến thể bọc. Phạm vi của ma trận xem F09. |

## BẢNG ĐO

| Lệnh / phạm vi | Kết quả |
|---|---|
| `git rev-list --parents -n 1 HEAD`, `git rev-parse HEAD HEAD^{tree}`, `sha256sum wp2244-p2g-r1.md noi-dung-r1.patch` | rc 0, đúng T với một cha B và đúng hai băm. Cây B `e3a7042475d7b72687480f7fbb84d30f308b4bde`. |
| `bash a1.sh <cay-kho tuyệt đối> B T <bản vá tuyệt đối>` và đối chứng dùng B thay T | rc 0 cả hai theo giao diện A1. T in `A1 DAT 1d502d841230748d9578bddbc166e268464fa501`, đối chứng in `A1 DO`. Hai blob mode `100644` và blob lõi `2583802d1ca5891f94890b302071bc61483c93ee` khớp bảng. |
| `{python3,/usr/bin/python3.11} -B ops/don_rac_test.py --mot-ca <ca>` tại T | Chạy song song. Python 3.13.18 đạt 10/10, Python 3.11.18 đạt 10/10, mọi ca rc 0. |
| Bảy ca đặt `DON_RAC_BOC=.../do-san/boc-M.py` | Bọc nền trùng byte với B qua `cmp`. b/e/f/h/i/j rc 3, g rc 4 vì thiếu `ben_trong` như dự kiến. |
| Hai ca với bọc chỉ đổi tên, năm bọc gói sai và phản chứng F08 | Chỉ đổi tên làm i/j rc 3 ở apply. Hard link, sai đích, thiếu tệp, sai byte, tệp thay liên kết đều làm j rc 3 ở phép so ảnh bung. `dich_them` trả 3 ở T và 0 ở ca ma/3. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại T | rc 0, `42 / 42`. Không có dòng `XAU`. |
| `python3 ../ma-tran.py "$PWD"` tại T | rc 0, 93 dòng `OK` đều là ca rc 3, dòng cuối `XONG 93`, 0 dòng mở đầu `***`. Nhật ký `tmp/ma-tran.log`. |
| `PY311=/usr/bin/python3.11 python3 -I -B ops/bien_dich_py311.py` | rc 0, `bien_dich_py311: 112/112`. |
| `python3 -B -m ruff check --no-cache --select F` trên hai tệp và `git diff --check B T` | Cả hai rc 0, Ruff in `All checks passed!`. Hai tệp, +80/−23 và +264/−9. Băm write set `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c` khớp lease. Dòng khai ADR-0053 neo commit land trên first-parent của ref `origin/master` được cấp tại máy. 2 tệp, 344 dòng thêm trong trần 6 tệp/450 dòng. |
| `python3 -B ../do-san/soi10.py` đến `soi13.py` tại T; đối chứng bọc B trên soi10/12/13 | Các lần đo dùng harness T thoát rc 0. soi10 ghi riêng lượt apply rc 4 ở mẫu sparse. soi12 ở đối chứng B giữ `skip-da-add` vì lỗi sao lưu `Not a directory`, ở T giữ bằng chốt P2. soi13 có cả hai bố trí và rc 0 trên cả hai bọc. |
| A3, toàn bộ suite, `scripts/tl.py --selftest`, CI Linux | `not_run`. Đặc tả và ADR-0072 đặt sau approve. |
| CI Windows, đo Windows, full mutant audit và CI hậu merge | `not_run`; áp dụng miễn trừ của kế hoạch. |

## CHỐT WINDOWS

Bước 1 của ADR-0060 M3 xét làn lưu trữ M8. Đây là packet mã. Dừng ở bước 2 với **`required`** vì đặc tả và lease khai `windows: required`, và diff Python có dòng dùng `os.name`. Trạng thái đo là `not_run`. Miễn CI Windows, đo Windows, full mutant audit và CI hậu merge được ghi ở đặc tả dòng 44 và LEASE M-3, Issue #2100 comment `8148417511`. Điều phối neo K6/K7 theo SHA được duyệt ở bước land. Junction của g là giả lập. H chạy với `core.filemode` bật/tắt bằng cấu hình Git trên Linux.

## NGOÀI RANH GIỚI

- G2 (gốc clone mặc định), G3 (quyền của tệp dùng chung inode) và G4 (gói quá hạn mang tên sót) thuộc nợ #2133. Gốc clone lồng trong vùng sao lưu và đường `xoa_cay` thuộc giới hạn đã khai. Kho trần và mục trong `.git` của chính ứng viên thuộc ngoại lệ P1.
- Tên phần sót mang hậu tố chờ hoặc bị lõi chặn trước lúc giao qua bọc đi đường phân loại cũ ở dòng 764–779 của lõi. **CHỜ ĐIỀU PHỐI ĐO** — đo biên nhận phần sót mang hậu tố chờ khi lõi gặp lỗi đọc trước đó.
- Sao lưu cũ dùng `git diff --binary HEAD` thiếu dấu `--` cho clone bẩn có đường dẫn tên `HEAD`. Chốt P2 dùng dấu phân cách và h đo mẫu đối chứng sạch. Mẫu sparse có tệp sửa ở soi10 báo lỗi dựng lại gói ở lượt áp dụng, giữ clone và index. Chạy lại soi10 với harness T và bọc B cho cùng lời lỗi, giữ clone và index ở cả hai.
- Chép script vào lịch và đổi lịch là phạm vi gói sau. ASUS, junction thế chỗ tệp và chạy Windows thật chưa có phép đo.

## GHI NHẬN

- Review chỉ đọc, tại máy, trước push. Linux x86_64, Git 2.43.0. Reviewer Codex, provider `openai_codex`, họ GPT, transport `machine/local`. Lease ghi Antigravity/Gemini là executor. ADR-0067 yêu cầu chủ kho duyệt merge neo SHA cho E4 đã khai.
- Hai checkout sạch khi kiểm lại với `GIT_OPTIONAL_LOCKS=0`; hai HEAD và nội dung staged khớp ban đầu. Lệnh `git status` đầu tiên có thể đã làm mới stat cache của index tại cay-B. Các ca dùng kho tạm và dịch vụ giả tại máy. Python dùng `TMPDIR` trong sandbox. Riêng A1 tự xoá môi trường nên clone chia sẻ tạm của nó dùng thư mục tạm mặc định của hệ thống.
- Phần phản chứng mới nêu dưới F09/F10 là kết luận từ đọc mã. Các phép đã chạy lại được ghi ở Bảng đo. Việc đo dùng fixture và phép thử do điều phối chuẩn bị. Lệnh thử soi10 ngay trong cay-B báo rc 1 vì harness B thiếu `index_cua`; đối chứng phục hồi bằng chính harness T và bọc B đã xác minh qua `cmp`.
- Bản ghi `verdict_lop.v1` UTC `2027-01-01T17:51:12Z` qua `kiem-verdict` với rc 0. Hai tệp `ma-1.json` và `ket-qua.json` giống hệt qua `cmp`.

KET_LUAN: changes_requested
