verdict: changes_requested
reviewed_sha: c34cb49314cba104a2bd90212171c2e261cb4c21
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: 4166ae9547c895504e9b28c3f5bfbee4c24b89acf6ebd69039f848ab737516c1
patch_sha256: 97b555337a4d49292f515c574c71a9a8e5ae4d0738497cdcbe322cb771618f57
tree_sha: cee0b9253e56afe5766a4cbfee81ec5a2c208884
packet: wp2244-p2h r1 g1 · ma/1

T có đúng một cha B. Băm SHA-256 của đặc tả và bản vá khớp chỉ thị đóng băng. Đặc tả có blob `9b156cf3b30ca93de565e1eb8a9aad33a67882c1` đúng lease. Đặc tả, bản vá, A1 và script ma trận trùng từng byte với hiện vật tại commit cấp đặc tả `576f41ae1ceb2f8af48789c2893b2cc572785834`. A1 dựng lại đúng cây T và xác nhận mode cùng blob của hai tệp.

A1 và các phép A2 được giao đều đạt. F12 đã vá thật. Còn một P2 ở ca kiểm, F13, với hai biểu hiện ở chốt giữ P0/P1.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn PROTOCOL §8 | Bằng chứng tự đo |
|---|---|---|
| F12, `nghiem-thu-khong-phu-tung-chot`, ca g ở thư mục gốc | **ĐÃ VÁ THẬT** | Cùng `boc-doc-het-o-goc.py`, ca g của `67ede2c01f5a840f11cf4d6f0a1963bec555c7ae` rc 0, ca g của T rc 3 ở `sau`. Bọc giả vẫn trả `d/noi/.git` ở mẫu thư mục con, nhưng ném lỗi đọc tiếp khi `.git` phải giữ nằm ngay ở gốc. Mẫu mới ở `ops/don_rac_test.py:3243` chạy dưới mock ở cả hai cách gọi. |
| F12, cùng lớp, ca f ở index clone con | **ĐÃ VÁ THẬT** | Cùng `boc-doi-index-clone-con.py`, ca f cũ rc 0, ca f của T rc 3 tại `ap=True` ở `co-kho` mặc dù biên nhận còn `giu/may.ben_trong`. Bọc giả chỉ bật `assume-unchanged` cho `a` trong `trong/.git/index`. Bộ lọc ở `ops/don_rac_test.py:2899` giữ đường dẫn này trong ảnh. |

Cả hai phép dùng blob ca cũ `b1f1e08d9e9aba5cb993040ce6504d6b7442f965` lấy từ commit cũ vào scratch. Lõi và bọc ở hai commit trùng từng byte. Ca f/g với bọc thật đạt trên hai Python. Hai bọc F11 vẫn đỏ ở đúng chốt `mo` và `sau` trên T.

Đối chiếu từng hunk của đặc tả với `ho-so/wp2244-p2g-r3.md`. Lịch sử F11/F12 và lần xuất hiện thứ năm khớp verdict ma/3 và `ho-so/so-tach.yaml`. So với T của ma/3, bọc nguyên blob `bb2d0f9a587ab03230291b8aed9bd5155a59eebf` và ca đổi đúng +5/−3 tại hai chốt F12. Các thay đổi mô tả ảnh cây, giai đoạn lỗi, mốc A1/A2, kích thước và số lần kế thừa khớp mã và hồ sơ. Áp vế (4) hẹp đã duyệt cho mọi nhận xét về ca. Đây là đối chiếu xuyên packet, còn `doi_chieu` của bản ghi ma/1 để rỗng theo Q5.

## FINDING

### F13 · P2 · `nghiem-thu-khong-phu-tung-chot` · điều nghiệm thu (4)

**Các ca giữ theo P0/P1 bỏ ngoài ảnh chính index của kho được giữ.** Một bọc sai có thể gọi `m.git(p, "read-tree", "HEAD")` ngay trước khi ghi biên nhận `giu`, khi `a.ap_dung` bật và `(p / ".git/index").is_file()` đúng. Xét hai vị trí của cùng thao tác, ngay trong nhánh `may.phan_sot` và trong nhánh bắt `Giu` với mã `may.ben_trong` ở `ops/don_rac_may_boc.py:267–273`. `read-tree HEAD` ghi vào index thật mà để nguyên tệp làm việc. Với người dùng đã `git add a` rồi trả `a` trên đĩa về bản HEAD, thao tác này làm mất mục index duy nhất trỏ tới bản sửa đã add. `git show :a` sau đó chỉ còn đọc được bản HEAD. Vật thể của bản sửa mất điểm tham chiếu và có thể bị Git dọn. Biên nhận vẫn báo giữ.

- **Ca f, P1.** Hai clone `co-kho` và `c-hoa` tới hạn nhận `may.ben_trong`. Bọc sai chạy trên hai clone đó ở lượt áp dụng. Ảnh tại dòng 3190 loại đúng `.git/index` của từng ứng viên theo dòng 2899. Kiểm byte riêng tại dòng 3188 chỉ đọc index của worktree `wt` được giữ vì P2. Index của `trong` được đưa vào ảnh theo bản vá F12, còn phép ghi của bọc sai chỉ đụng index clone cha. Nếu bổ sung bản staged chỉ còn trong index của clone cha mà giữ nguyên các phép so hiện có, ca vẫn có thể đạt. Index đổi nằm ngoài ảnh, vật thể trong `.git/objects` vẫn còn và mã `may.ben_trong` giữ nguyên.
- **Ca b/e, P0.** Ca b tạo `.git` rỗng trong phần sót ở dòng 2952. Ca e tạo phần sót chỉ với `x/y` và thư mục rỗng ở dòng 3052. Cả hai cho bọc sai đi qua vì mẫu thiếu index thật, đồng thời cả hai dùng phép ảnh loại index gốc. Một phần sót có HEAD đọc được và index trỏ tới bản staged duy nhất sẽ mất bản đó khi gặp bọc sai.

Bằng chứng ở đây là đường chạy và tập đường dẫn được so. Các bọc ma trận `che_index_ve_HEAD*` kiểm cùng thao tác ở nhánh P2 và bị h/i/j/f bắt qua index riêng. Các bọc `index_kho_con_*` kiểm index lồng trong nhánh P1. `sot_index_kho_con_chi_ap` ghi `.git/la`, một đường dẫn nằm trong ảnh, nên phép đó cũng đỏ. Với h/i/j, các ứng viên P2 được giữ đều có phép so index riêng.

**CHỜ ĐIỀU PHỐI ĐO** — Đo hai vị trí của biến thể `read-tree HEAD` trên f và b/e hiện tại, rồi thêm đối chứng giữ nguyên byte index và `git show :a` khi clone P1 hoặc phần sót P0 có bản staged chỉ còn trong index.

## BẢNG LỚP

| Lớp | Số lần kế thừa | Trạng thái ở ma/1 |
|---|---:|---|
| `nghiem-thu-khong-phu-tung-chot` | 2 | F12 đóng cả hai biểu hiện. F11 còn hai đối chứng đỏ. F13 mở P2, hai nhánh cùng thiếu phép bảo toàn index gốc. Tính cả lượt này là lần thứ ba. |
| `pham-vi-chot-giu-thu-muc` | 2 | Đã rà P0/P1, thứ tự chốt, lỗi đọc và phạm vi mục phải giữ. |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 | Đã rà P2, index tạm, ảnh dựng lại và năm dạng gói sai. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 | Đã rà truyền lỗi P1/P2, mã giữ và lỗi từ lõi. |
| `xoa-tac-dong-dich-lien-ket` | 2 | Đã rà cách duyệt P1 và bất biến ảnh cây đích trong ca j. |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 | Đã rà chốt nguồn chung và thứ tự trước P0. |
| `chay-kho-khong-co-bien-ghi-ro` | 2 | Đã rà biên nhận lượt khô và kiểm tra byte index. |
| `neo-commit-bi-xoa-cung-clone` | 2 | Đã rà đường qua chốt neo và chốt lõi trước P1/P2. |
| `pham-vi-tham-quyen-xoa` | 2 | Đã rà ca phân phạm vi packet, dấu, danh sách giữ và thời điểm tới hạn. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | 2 | Đã rà phần sót giữ lại và cách truyền lỗi của chốt mới. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan` | 0 | Đã rà dấu `--` ở P2 và ca clone có tệp `HEAD`. |
| `dem-lop-ke-thua` | 0 | Đã đối chiếu số hai lần ban đầu cho cả mười lớp theo ADR-0069 Q3. |
| `lich-so-ban-chep-khong-chinh-xac` | 0 | Đã đối chiếu lịch sử và biên bản tách theo ma/3. |
| `so-dem-thay-doi-bang-ca` | 0 | Đã đối chiếu đăng ký và các ngoại lệ xoá mục đã duyệt. |
| `mo-ta-duong-sao-luu` | 0 | Đã đối chiếu gói cho tệp thế chỗ, gói dựng lại và trường hợp giữ bản chỉ còn trong index. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Cây commit và biên ghi | A1 dựng cây T, đối chứng B đỏ. `diff --name-status` chỉ có hai mục M theo lease. Lõi `ops/don_rac.py` giống B, blob `2583802d1ca5891f94890b302071bc61483c93ee`. |
| P0 và độ ưu tiên | `ops/don_rac_may_boc.py:257–276` giữ thứ tự liên kết ngoài gốc, nguồn đối tượng dùng chung rồi phần sót. B theo dõi lỗi bằng `a.hong` ở bọc. Lõi vẫn duy trì danh sách `hong` ở `ops/don_rac.py:762–789`. Ca b/e đỏ với bọc B, đạt với bọc T. |
| Thời điểm P1/P2 và biên packet | Chốt gốc chạy trước P1/P2 và chỉ khi clone/worktree tới hạn qua `xu_ly_git`. Đường thư mục thường thay `con_moi` trong `try/finally` sau dấu, packet, Issue, danh sách giữ và chốt tuổi. Ca f có đối chứng kho sạch, thư mục thường và biên nhận packet 7. |
| Cây lồng và lỗi đọc P1 | So đường giữ với `ben_trong` dòng 55–71. Tên được xét trước stat, miễn đúng `.git` của chính clone/worktree ở gốc, symlink/junction dừng ở tên. Ca g phân biệt từng giai đoạn lỗi và các mức sâu. Bọc giả đọc hết ở gốc và hai bọc F11 đều đỏ tại chốt tương ứng. |
| P2 và index | Đọc gitlink bằng mode `160000`, tách đường dẫn NUL, so diff theo hai index dựng trong thư mục tạm và bản chép. Ca h/i đo phần bị cờ hay stat cache che, bản chỉ còn staged và byte index. Soi10/11 đo split index, sparse, tên byte lạ và index ba stage. |
| Gói và tác động lên đích liên kết | Đường sao lưu từ lõi khi diff có nội dung, và hậu kiểm tar khi đi đường ngắn của bọc. Ca h/i áp patch rồi đối ảnh. Ca j kiểm loại, byte, đích và ảnh cây đích. Soi12/13 dùng bố trí thế chỗ chưa add và đã add. |
| Từng biểu hiện F12 và bảo toàn bộ ca | So hunk `cay_du` và mock của g, kiểm riêng `trong/.git/index`, index worktree ngoài cây và mục ở gốc trước lỗi đọc tiếp. Hai bọc F12 được chạy ở blob ca cũ và T. |
| Index gốc khi kết thúc sớm ở P0/P1 | So mọi nơi dùng `cay_du` với kiểm riêng `index_cua`. Ca h/i/j đo index gốc ở P2. Ca f đo index lồng và index của worktree, ca b/e đo phần sót chưa có index. Phản chứng cùng thao tác với `che_index_ve_HEAD` ở nhánh P0/P1 được mô tả ở F13. |
| Đăng ký và đặc tả | So tập ID, thứ tự ID giữ lại, giá trị tuple của hai bảng đột biến/tự kiểm, số đếm, bản ghi tách và từng câu đặc tả đổi từ p2g r3. Hai mục bỏ thuộc nhánh phần sót đã bỏ, đúng tên đã duyệt. |

## BẢNG ĐO

| Lệnh hoặc phạm vi | Kết quả |
|---|---|
| `git rev-list --parents -n 1 HEAD`, `git rev-parse HEAD` ở cay-B, `sha256sum wp2244-p2h-r1.md noi-dung-r1.patch` | rc 0. T, cha B duy nhất và hai băm đúng. So blob đặc tả theo lease và so byte bốn hiện vật theo ref cấp đặc tả đều rc 0. |
| `bash a1-r1.sh <cay-kho tuyệt đối> B T <bản vá tuyệt đối>`, rồi T=B | rc 0 cả hai theo giao diện script. T in `A1 DAT cee0b9253e56afe5766a4cbfee81ec5a2c208884`. B in `A1 DO`, cây B `e3a7042475d7b72687480f7fbb84d30f308b4bde`. |
| So CA, DOT_BIEN, TU_KIEM qua bảng đăng ký nạp từ B và T | CA 125→130, giữ đủ 125 ID và thứ tự chung. DOT_BIEN 362→385, thêm 25, bỏ `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong`, chỉ đổi tuple `r2244_nuot_loi_thu_muc`. TU_KIEM giữ nguyên cả 15 mục, giá trị và thứ tự. |
| `git diff --check B..T`, `git diff --numstat B T`, so write set | rc 0. Bọc +81/−23, ca +293/−9. Tổng 2 tệp và +374 dòng, dưới trần 6 tệp/+450 của ADR-0053. Băm write set chuẩn hóa `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c` khớp lease. |
| `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` | rc 0, `All checks passed!`, Ruff 0.17.8 theo `python3 -m ruff --version`. |
| `PY311=/usr/bin/python3.11 python3 -I -B ops/bien_dich_py311.py` | rc 0, `bien_dich_py311: 112/112`. |
| `DON_RAC_BOC=<do-san/boc-M.py tuyệt đối>` với b/e/f/g/h/i/j ở T | Bọc M trùng B, cmp rc 0. b/e/f/h/i/j rc 3. g rc 4 vì B thiếu `ben_trong`, đúng ngoại lệ A2. |
| Hai bọc F12 và hai bọc F11 bằng `DON_RAC_BOC` | F12 rc 0 trên ca cũ và rc 3 trên T ở cả hai biểu hiện. F11 rc 3 trên T ở `mo` và `sau`. |
| `{python3,/usr/bin/python3.11} -B ops/don_rac_test.py --mot-ca <ca>` trong `cay-kho` | Chạy song song các ca a–j. Python 3.13.18 đạt 10/10 và Python 3.11.18 đạt 10/10, mọi ca rc 0. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` trong `cay-kho` | rc 0, `43 / 43`, không có dòng `XAU`. |
| `python3 ../ma-tran-r1.py "$PWD"` trong `cay-kho` | rc 0. Đủ 223 dòng `OK` với bọc giả rc 3, không có dòng `***`, kết thúc `XONG 223`. Log tại `tmp/ma-1-logs/ma-tran.log`. |
| Bọc chỉ đổi tên ở i/j, bọc hard link, sai đích, thiếu tệp, sai byte và tệp thay liên kết ở j | Cả bảy phép rc 3. Hai phép đầu đỏ ở chốt xoá hết. Năm phép còn lại đỏ ở ảnh bung gói. |
| `python3 -B ../do-san/soi{10,11,12,13}.py` tại T và soi12/13 truyền đường dẫn bọc B làm đối số | Sáu lần chạy rc 0. Soi10 giữ split index có staged, sparse có staged và tên byte lạ, cùng byte index. Phép áp dụng trong nhóm này ghi rc 4 do đối chứng `sparse-sua` vướng hậu kiểm dựng cây của đường sao lưu. Soi11 giữ cả hai mẫu ba stage và byte index. Soi12/T giữ mẫu staged, ba mẫu còn lại xoá và có `a/note.txt` trong tar. Soi12/B báo lỗi sao lưu ở mẫu staged và mẫu ấy còn trên đĩa. Soi13/B và T đều xoá và lấy vật thế chỗ đã add qua `diff.patch`. |
| A3, trọn bộ, `scripts/tl.py --selftest` và CI Linux | `not_run`, thuộc giai đoạn sau approve theo ADR-0072 và đặc tả. |
| Đo Windows, CI Windows, full mutant audit và CI hậu merge | `not_run`, có miễn theo kế hoạch. |

## CHỐT WINDOWS

Bước 1 của ADR-0060 M3 xét làn lưu trữ M8. Hai mục của diff là mã trong write set thi công, nên sang bước 2. Bước 2 khớp `windows: required` trong đặc tả và lease. Diff cũng thêm dòng mã chứa `os.name` và `encoding=`. Chốt **required** tại bước 2. Việc đo Windows, Windows CI, full mutant audit và CI hậu merge có miễn theo kế hoạch ở comment 8148417511, với ứng viên được xét là T ghi ở đầu verdict. Trạng thái đo vẫn là `not_run`. Linux chỉ đo junction bằng mô phỏng, xử lý `core.filemode=false` và các bố trí thay thế được khai. [Biên nhận miễn theo kế hoạch](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511)

## NGOÀI RANH GIỚI

- Giữ nợ G2 gốc clone mặc định, G3 cờ chỉ đọc trên inode dùng chung, G4 gói sao lưu quá hạn xoá dở, cùng cách dọn gói cũ nếu gốc clone nằm trong thư mục sao lưu. [Sổ nợ #2133](https://github.com/ducthangho/tra-luat/issues/2133#issuecomment-8276920553)
- Những hạn chế khai ở đặc tả vẫn áp dụng, gồm kho trần lồng nhau, phần trong `.git` của ứng viên, sửa đến sau chốt, các tuỳ chọn Git bỏ qua một số thay đổi, reflog/đối tượng không tên và nhánh sao lưu thiếu `--` khi clone bẩn có tệp tên `HEAD`. Hậu kiểm của đường sao lưu cũ có thể giữ một cây sparse có bản sửa Git nhìn thấy, như soi10 ghi nhận.
- Việc chép bọc vào máy, chuyển lịch và land nằm ngoài lượt review này. ADR-0067 và ADR-0070 áp dụng thẩm quyền E4, chủ kho duyệt merge neo SHA.

## GHI NHẬN

- Bọc `show_mat_chi_ap` trong ma trận làm ca i đỏ vì ảnh cây thấy mất vật thể trước khi tới `git show`. Cùng ca có chốt đọc staged sau ảnh. Ma trận hiện đo được mất dữ liệu trong bố trí ấy. Ca j có các bọc riêng về loại/byte/đích khi bung. Lỗi mở tar ở h/i/j có thể cho rc 4 qua harness, vẫn là ca đỏ.
- Hai bố trí Windows dùng phần sót thay `.GIT` ở ca f có chốt ở ca và thiếu phép thử bọc giả riêng trên Windows. Junction thế chỗ tệp theo dõi chưa đo.
- Reviewer Codex, provider `openai_codex`, họ GPT, execution surface `codex_cli`, transport `machine`, run ID `be0f2d897398419685e9c7eceeea660d` theo `run.json`. Executor Antigravity/Gemini theo lease. Môi trường Linux x86_64, Git 2.43.0, sandbox workspace-write. Tệp tạm và log ca nằm ngoài checkout, dưới `tmp/ma-1-logs` hoặc thư mục tạm phục vụ từng phép. Script A1 đóng băng tự dùng `env -i` và `mktemp`, nên thư mục clone tạm của riêng A1 dùng mặc định hệ thống dưới `/tmp`.
- Lượt `git status` mặc định ban đầu đã cập nhật metadata stat trong `cay-B/.git/index` theo mtime quan sát được. Kiểm staged tree vẫn khớp B. Các kiểm tra trạng thái cuối dùng `git --no-optional-locks`.
- F13 là lần xuất hiện thứ ba của lớp trong cách đếm có kế thừa. ADR-0069 Q4 yêu cầu mục sổ `xet_lai_cach_lam` neo ma/1 trước lượt sau. Đối chiếu xuyên packet xác nhận 2/2 biểu hiện F12 đã đóng, nhưng lớp còn mở vì F13.

Hai checkout sạch ở mốc cuối, gồm tracked, staged, untracked và ignored. HEAD và cây khớp tại cả hai mốc. Bản ghi `verdict_lop.v1` lúc `2027-01-02T04:39:50Z` qua `kiem-verdict ma-1.json` với rc 0. Hai bản JSON trùng byte.

KET_LUAN: changes_requested
