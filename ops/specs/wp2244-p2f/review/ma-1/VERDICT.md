verdict: changes_requested
reviewed_sha: b7dc313af92636ba382a640cd8be0c12319b3f6d
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: b731415b4f9ec85f66d31e2c2b8c0fc493e9fdc2ec01d6bfacb6dd5c82cae854

# Review mã wp2244-p2f r1 g1 · ma/1

Reviewer `openai_codex`, họ `gpt` (GPT-6), Codex API với shell cục bộ Linux. Executor Google Antigravity, điều phối Claude. Review độc lập, chỉ đọc hai checkout. A1 xác nhận toàn bộ cây T đúng bằng B cộng bản vá đóng băng.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu `wp2244-p2e` tới `dac_ta/3`. Đọc blob r3 ở commit `9b6f1fc89803cc50865655ff87e13d239f052661`, tự tính lại SHA-256 `56a7a5b93c9f97619263cb362f5e12b983a972dfd2e22031723379d7af07641a`, khớp hồ sơ. So T với cây mẫu r3 `a9f929aef65892b4b48ee176b32c9f3e820cce74` cho thấy bọc trùng byte, test chỉ thay hai biểu thức trong j (+2/−2).

| ID và lớp | Nhãn PROTOCOL §8 | Bằng chứng tự kiểm |
|---|---|---|
| F01 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | g đạt trên hai Python. Marker `.git/modules/.git` ở dòng 3191 làm lộ việc đi vào metadata riêng. Hai ngoại lệ tách biệt được so bằng identity ở 3200–3216. B thiếu hàm và g trả rc 4; răng của hai nhánh lấy từ mã và đột biến P1. |
| F02 · `ban-sao-luu-khong-phuc-hoi-du` | **ĐÃ VÁ THẬT** | j đạt trên T. Dùng blob bọc r2 `e55944d80b899a77f3f7393608bcbd9941708ba6`, j trả rc 3 ở đối chứng cha bị symlink thay, do giữ thừa với `may.sua_bi_che`. Trên T, `soi12` gỡ ba đối chứng, tar có `a/note.txt`; mẫu có bản đã add giữ cả hai lượt. Bọc 227 dùng phân loại D của Git; dòng 230 xét riêng bản trong index. |
| F03 · `nghiem-thu-khong-phu-tung-chot` | **VÁ SINH LỖI MỚI** | Dòng 3284 quét tên ở thư mục cha; bọc giả chỉ đổi tên làm j trả rc 3 ngay ở mẫu `thu-muc skip-worktree` áp dụng dù biên nhận là `da_lam`. Câu về byte index ở đặc tả 245 khớp nhánh đo tại dòng 3280. Dòng 3287 so đích nhưng bỏ `issym()` vốn có ở r3, phát sinh F06. |
| F04 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **ĐÃ VÁ THẬT** | Câu đặc tả 226 nay giới hạn lỗi ở phần đã duyệt. Bọc 60–69 thoát ở marker trước `stat` và lan truyền lỗi thao tác đã gặp. Tự chạy g ở cả hai Python, xác nhận chốt marker và hai lỗi ném nguyên đối tượng. |
| F05 · `mo-ta-duong-sao-luu` | **ĐÃ VÁ THẬT** | Câu đặc tả 217 phân luồng theo trạng thái theo dõi. Tự chạy `soi12` thấy tar có nội dung mới chưa theo dõi. `soi13` cho cả mẫu symlink cha và thư mục thế chỗ đã stage báo `da_lam`; `diff.patch` lần lượt chứa đích symlink và `+rieng`, cùng phần xoá `d/b`. |

Các thay đổi còn lại của đặc tả cập nhật định danh gói, băm, hồ sơ chuyển tiếp, đường dẫn và số lượt kế thừa. Đã so ba bản ghi verdict tiền nhiệm và sổ tách với khai báo ở dòng 280. Lớp nghiệm thu và lớp sao lưu ở p2e có bốn lần mỗi lớp, lớp phân loại có ba, bảy lớp còn lại mỗi lớp hai. Mỗi lớp trong nhóm này vào p2f với đúng hai lần theo ADR-0069 Q3. `mo-ta-duong-sao-luu` có một lần ở p2e nên vào p2f với 0.

## FINDING

### F06 · P2 · `nghiem-thu-khong-phu-tung-chot` · Điều nghiệm thu (4)

`ops/don_rac_test.py:3287` chỉ so `goi.getmember("d").linkname == str(ngoai)` ở hai đối chứng symlink cha. Đặc tả dòng 245 đòi **chính liên kết** cùng đúng đích. Trong tar, loại mục và trường đích độc lập. Một mục kiểu hard link (`LNKTYPE`) mang cùng `linkname` thoả biểu thức của j, trong khi không khôi phục được symlink thư mục ban đầu. Đọc `TarInfo.issym()` và `TarInfo.islnk()` trong thư viện cục bộ của cả hai Python xác nhận chúng xét hai mã loại khác nhau. So trực tiếp r3 với T xác nhận đây là phần xác nhận loại bị bỏ trong lượt sửa F03. Mã tạo gói ở bọc 181–182 có kiểm cả hai thuộc tính; F06 nằm ở ca nghiệm thu.

Giữ phép kiểm `issym()` và so với đích đọc từ symlink của mẫu trước khi gỡ. Quét cùng lớp đã kiểm nhánh byte của tệp trong thư mục thay thế, hai cờ index, tuổi và hai lượt, so ảnh và index khi giữ, phần dư trong thư mục cha và byte của tệp ngoài cây. Khoảng trống nằm ở hai đối chứng symlink của cùng biểu thức. Đối chứng chỉ đổi tên kiểm được hậu điều kiện khác của F03. **CHỜ ĐIỀU PHỐI ĐO** j với một mục tar cố ý dùng kiểu hard link và giữ nguyên `linkname`; ghi riêng mã thoát và chốt báo đỏ.

## BẢNG LỚP

| Lớp | Số kế thừa → sau ma/1 | Trạng thái và bằng chứng |
|---|---:|---|
| `nghiem-thu-khong-phu-tung-chot` | 2 → 3 | Mở F06 · P2. F01 đóng; F03 sửa chốt gỡ và giới hạn đo byte, phát sinh lỗ đo loại tar. ADR-0069 Q4.2 và ADR-0068 yêu cầu điều phối ghi mục sổ xét lại neo ma/1 trước vòng vá tiếp. |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 → 2 | Đóng F02; j, soi11–13 và các đối chứng có bản chỉ còn trong index. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 → 2 | Đóng F04; g và chốt ngắn mạch bọc. |
| `mo-ta-duong-sao-luu` | 0 → 0 | Đóng F05; kiểm tar và diff theo hai trạng thái thực. |
| `pham-vi-chot-giu-thu-muc` | 2 → 2 | Quét P0/P1 theo bảng săn; không finding mới. |
| `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa`, `lich-thu-lai-khong-bao-trum-loi-tai` | 2 → 2 mỗi lớp | Quét no-follow, nguồn chung, biên nhận, đường neo cũ trước chốt, write set và luồng dừng. Không finding mới. |

Đây là ma/1. Chưa có cặp verdict cùng loại để tính tỷ lệ đóng lớp theo ADR-0069 Q4.4. Bản ghi Q5 chỉ chứa lớp mở của lượt mã này và `doi_chieu: []`; đối chiếu tiền nhiệm khác loại nằm ở bảng trên.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| 1. Phần sót và mã ưu tiên | Bọc 258–268 kiểm liên kết ra ngoài rồi nguồn chung, sau đó giữ phần sót. b/e đo sentinel và biên nhận trong hai chế độ, gồm lượt đã có lỗi thư mục trước. B cho `D8.doc_loi` ở b và `se_lam` ở e. Lõi vẫn lọc ứng viên trước khi gọi bọc. |
| 2. Marker lồng và phạm vi gỡ | Bọc 55–70 so tên không phân biệt hoa thường, miễn đúng `.git` gốc của ứng viên Git; dùng `stat(follow_symlinks=False)` và bỏ qua junction. f/g kiểm clone lồng, worktree lồng, tên byte lạ, marker ở gốc/sâu, link treo và junction giả. Giới hạn kho trần và metadata riêng đã khai. |
| 3. Trình tự chốt và dừng | Lõi 920–939 gọi chốt khi tới hạn, trước sao lưu. Lõi 946–982 chỉ gọi P1 thư mục thường sau dấu, packet, Issue và danh sách giữ, trước giới hạn dung lượng. Bọc 248–252 trả callback qua `finally`; chỉ `Giu` được đổi thành mục giữ tại 269–272. f kiểm lọc packet và chạy tiếp tới thư mục cuối. |
| 4. Diff bị cờ hoặc mốc giờ che | Bọc 218–231 dùng tên tách NUL, giữ gitlink riêng, dựng index từ HEAD và lấy hiệu với bản chép index thật. h kiểm assume-unchanged, skip-worktree, trùng mốc giờ, có/không có tệp chưa theo dõi, core.filemode và worktree. Đối chứng sạch, cờ trống tác dụng và tên `HEAD` đi tiếp. |
| 5. Blob chỉ còn trong index | Dòng 230 lấy giao thay đổi HEAD→index và index→đĩa trên index dựng lại từ mode/OID/stage. i, j và soi10/11 kiểm bản đã add rồi sửa/xoá, sparse, split index, xung đột ba stage và tên chứa LF/byte lạ. soi11 giữ hai mẫu xung đột với byte index nguyên vẹn. **CHỜ ĐIỀU PHỐI ĐO** sparse index dạng cone có entry thư mục thật và split index bật qua cấu hình, so cả các tệp metadata phụ của Git. |
| 6. Nội dung vật thay thế trong gói | soi12 có tar chứa `a/note.txt`; soi13 xác nhận symlink và tệp thay thế đã stage đi vào diff. j kiểm byte ngoài cây và kết quả tar. So dòng 3287 với r3 phát hiện mất kiểm tra loại mục, F06. |
| 7. Hậu điều kiện gỡ và ảnh cây | f/h/j quét tên chứa tên cũ ở thư mục cha; đối chứng chỉ đổi tên bị j bắt. f/h/i/j kiểm ảnh hoặc byte index theo đối tượng và lượt đã khai. Lõi sao lưu trước khi gọi hàm gỡ, hàm `xoa_cay` của B và T trùng nguyên văn. |
| 8. Hồi quy hành vi kế thừa | a–e đi qua alternates/gitfile, liên kết ra ngoài, lỗi, GET giả, retry gương, neo ref, tuổi và sao lưu. Đọc diff xác nhận thay đổi điểm gắn ở P0–P2; lõi `ops/don_rac.py` cùng blob `2583802d1ca5891f94890b302071bc61483c93ee`. |
| 9. Hợp đồng bàn giao | So OID/băm, A1 hai chiều, write set, số đếm/ID ba bảng, lease và hồ sơ chuyển tiếp. T chỉ có hai tệp của lease thay đổi. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python 3.13.18 và 3.11.18. Đặt `TMPDIR=$PWD/tmp` từ gốc sandbox. Mốc dung lượng quan sát lớn nhất là 83 MiB trong `tmp`. A1 tự dùng `env -i` và tạo hai kho shared nhỏ ở `/tmp`.

| Kiểm | Lệnh và kết quả |
|---|---|
| OID, cha và băm | `git rev-list --parents -1 HEAD` ở cay-kho cho T và đúng một cha B; cay-B ở B. T tree `3e68ac9c020892e91521ded88511b0129fcae4c4`; B tree `e3a7042475d7b72687480f7fbb84d30f308b4bde`. `sha256sum` đặc tả và patch khớp hồ sơ đóng băng; patch `198f9576e32b1451531d91a64fc464636502a8c81fa22379f04ec4d6dd64ae3e`. Đã đối chiếu cả hai byte stream tại ref đặc tả của lease `f353cedd5f15da14b4973eac59bce3326291b26c`; blob đặc tả `5aa51ebf1293a5ddee58e2a35d05627c1ff9a71a`. |
| A1 · dương và phản chứng | `bash a1.sh <cay-kho tuyệt đối> <B> <T> <patch tuyệt đối>` in `A1 DAT 3e68ac9c020892e91521ded88511b0129fcae4c4`. Thay T bằng B in `A1 DO`, cây nhận `e3a7042475d7b72687480f7fbb84d30f308b4bde`, cây mong đợi là cây T. Hai lời gọi dùng tín hiệu chữ, rc 0. A1 đối chiếu cả mode `100644` và hai blob trước/sau. |
| A2 · 20 lượt | Tại cay-kho, `<python> -B ops/don_rac_test.py --mot-ca <ca>` chạy đồng thời. a, b, c, d, e, f, g, h, i, j đều rc 0 trên `python3` và `/usr/bin/python3.11`. |
| A2 · đối chứng B | Cùng ca của T với `DON_RAC_BOC` trỏ đường dẫn tuyệt đối `do-san/boc-M.py`, byte khớp bọc B. b, e, f, h, i, j đều rc 3 với `DO:<ca>:`; g rc 4, `AttributeError` do thiếu `ben_trong`, đúng ngoại lệ A2. |
| Đối chứng vá F03 | Cùng ca j của T với `DON_RAC_BOC` trỏ `do-san/boc-chi-doi-ten.py`: rc 3, `DO:r2244j_tep_theo_doi_bi_the_cho:ap=True thu-muc skip-worktree`; biên nhận là `da_lam`, chốt tên dư báo đỏ. |
| A2 · đột biến tập trung | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại cay-kho, rc 0, `42 / 42`, không dòng `XAU`. Bộ phân hạng đòi ca gốc rc 0 và đột biến rc 3 kèm đúng `DO:<ca>:`. |
| A2 · tĩnh | `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` in `112/112`, rc 0. `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` rc 0, `All checks passed!`. `git diff --check B T` rc 0. |
| Đăng ký | Đọc ba bảng B/T. `CA 125→130`: thêm f/g/h/i/j, không mất ID. `DOT_BIEN 362→384`, tiền tố `r2244_` 20→42: +24, chỉ bỏ `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong` như đặc tả, chỉ đổi neo `r2244_nuot_loi_thu_muc`. `TU_KIEM 15→15`, từng mục y hệt. |
| Bố trí có sẵn | Chạy `python3 -B ../do-san/soi<N>.py` ở cay-kho, N=10, 11, 12, 13. Cả bốn tiến trình rc 0. soi10 bắt và báo lần áp dụng rc 4 vì sparse bẩn dựng lại lệch; dấu `-` khi thử lại không chứng minh kết quả trên từng mẫu của lần chạy đầu. soi11 giữ cả hai xung đột stage 1/2/3 với cây và index nguyên. soi12 và soi13 có kết quả chi tiết ở F02/F05. |
| Bố trí B bổ sung | Chạy soi12/13 từ cay-kho, đối số bọc B tuyệt đối. Hai tiến trình rc 0. soi13 gỡ cả hai mẫu staged và lưu đúng trong diff như T. soi12 gỡ ba đối chứng nhưng lượt đọc lại không còn đủ biên nhận để chứng minh tar của từng mẫu; mẫu staged báo lỗi dựng lại `Not a directory` và còn thư mục. Chạy soi10 trực tiếp ở cay-B rc 1 tại khâu dựng mẫu do test B thiếu helper `index_cua`. Các lần soi đặt bọc qua biến môi trường ngoài `--mot-ca` bị bộ test lọc biến ở 38–41 nên chỉ đo T. |
| Write set và kích thước | `git diff --name-status B T` chỉ gồm `ops/don_rac_may_boc.py` và `ops/don_rac_test.py`, đúng effective write set. Băm danh sách chuẩn hoá `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c`. `git diff --numstat`: +80/−23 và +256/−7, tổng +336/−30. |
| ADR-0053 | Đặc tả có một dòng khai OID land `8ab100793df9831505f495543a74044b91c2c9ab`. Tệp ADR có ở OID, vắng ở cha thứ nhất, OID có trên first-parent của `origin/master` cục bộ tại B; clone không shallow. Không có bằng chứng ref vừa fetch trong sandbox. Fail-closed theo ADR-0053, trần áp khi thiếu bằng chứng là 3 tệp/+300, số đo vượt 36 dòng; trần 6 tệp/+450 sẽ đủ khi xác nhận được nguồn ref. **CHỜ ĐIỀU PHỐI ĐO** xác nhận receipt của lần fetch dùng để dựng sandbox hoặc đo trên ref vừa fetch trước lần review kế tiếp. |
| A3, CI và audit | **not_run**: trọn bộ 130 ca, 384 đột biến chính, 15 tự kiểm, `scripts/tl.py --selftest`, CI Linux. ADR-0072 đặt A3 sau approve. Audit đột biến đầy đủ có miễn riêng; 42 đột biến tập trung đã đo. |

## CHỐT WINDOWS

1. M3 bước 1 xét làn lưu trữ M8. Hai tệp sửa là mã vận hành của lệnh dọn máy, nên tiếp tục bước 2.
2. Bước 2 khớp **`required`**. Đặc tả khai `windows: required` và diff thêm các dòng phân nhánh `os.name` trong test. Dừng phân loại tại đây.
3. Đo Windows A/B và Windows CI **not_run**, có miễn của chủ kho cho kế hoạch này theo lease M-3 và Issue #2100, comment `8148417511`. Cơ chế junction được kiểm bằng đồ giả trên Linux. Ca j dùng đích symlink thật trên Linux. Ghi nhận nguồn miễn trong hồ sơ, chốt K6 neo exact SHA vẫn thuộc chủ kho theo lease M-2.

## NGOÀI RANH GIỚI

- Nợ #2133 theo đặc tả gồm G2 về gốc clone mặc định, G3 về inode dùng chung khi gỡ cờ chỉ đọc, G4 về gói sao lưu quá hạn xoá dở. Lõi H17 của ADR-0070 cũng không xét gốc clone đặt trong nơi sao lưu.
- Bỏ qua kho trần, nội dung trong metadata riêng của ứng viên và bản chỉ còn ở reflog là các giới hạn đã khai. Đường sao lưu kế thừa `git diff --binary HEAD` thiếu `--` khi có tệp tên `HEAD`. soi10 thấy đường dựng lại của công cụ từ chối cây sparse bẩn; lõi sao lưu chung cho B/T. **CHỜ ĐIỀU PHỐI ĐO** mẫu sparse bẩn riêng trên bọc B và T, lấy biên nhận đầy đủ từng lần áp dụng.
- Phát hành `chay-may.ps1` thuộc 2b. Cài bọc lên hai máy và chuyển lịch thuộc phần 3.

## GHI NHẬN

- Lượt review E4 theo khai báo của gói, có lease và đặc tả đóng băng do chủ kho duyệt băm. Không chạm E5. Hồ sơ chủ kho được đối chiếu cục bộ; phiên ngoại tuyến.
- Một P2 mở trong phạm vi điều (4). Đối chiếu P0/P1/P2 của script bọc chưa phát hiện mất dữ liệu mới trong các bố trí đã đọc và đo. Kết luận chỉ áp cho T. Hai checkout sạch sau kiểm, theo `git --no-optional-locks status --porcelain`; không push.
- ADR-0060 M1 và lease yêu cầu approve đúng SHA trước các bước tiếp theo. Mục sổ xét lại lớp theo ADR-0069 Q4.2 thuộc điều phối. Chưa dùng miễn CI Windows, đo Windows, full mutant audit hoặc CI hậu merge làm bằng chứng pass.
- `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json` trả rc 0, bản ghi Q5 hợp lệ.

KET_LUAN: changes_requested
