verdict: approve
reviewed_sha: 83dfd7687851b6ca960d7d58f0b9e09d9f0ab13a
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: d04db1663db8defca57165bb55a3406caccdcf09175540b16349f42b98dc48ac
patch_sha256: fb562da71440e5f48e0e3f8cd2cb6b97cf58c46fe55c9dc82d7717811653cb26
tree_sha: 15b251adb3f32fe783ed7d885bd986a326bdc35e
packet: wp2244-p2h r2 g1 · ma/2

T có đúng một cha B. A1 dựng lại đúng cây của T và khớp mode cùng blob của hai tệp. Băm đặc tả, bản vá và blob đặc tả khớp chỉ thị đóng băng và lease. Đặc tả, bản vá, A1 và ma trận trùng byte với các hiện vật tại commit cấp đặc tả `2ccff7f7e5a3d21572d09b183b5b75b1e51499c8`.

A1 và A2 đạt trên T. Có 0 P0/P1/P2 mở. F13 đã vá thật. F14 còn mở ở mức P3 theo ranh giới r2. Trước merge, lease M-3 yêu cầu đóng F14 hoặc có miễn của chủ kho neo đúng SHA.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding và biểu hiện | Nhãn PROTOCOL §8 | Bằng chứng tự đo |
|---|---|---|
| F13, `nghiem-thu-khong-phu-tung-chot`, phần sót P0 | **ĐÃ VÁ THẬT** | Cùng `boc-index-phan-sot-ve-HEAD.py`, ca b và e của T lượt 1 đều rc 0. Trên T lượt 2, cả hai rc 3 ở chốt ảnh phần sót sau áp dụng. Biên nhận vẫn `giu/may.phan_sot`. Hai phần sót nay có HEAD thật và bản staged khác bản trên đĩa, nên `read-tree HEAD` làm ảnh index lệch. |
| F13, cùng lớp, index gốc clone P1 | **ĐÃ VÁ THẬT** | Cùng `boc-index-ben-trong-ve-HEAD.py`, ca f lượt 1 rc 0 và lượt 2 rc 3 tại `ap=True` khi so `co-kho`. Bọc giả chạy trên cả `co-kho` và `c-hoa` trước khi trả biên nhận. Chốt dừng ở clone lệch đầu tiên. Cả hai mẫu nay có bản staged riêng và ảnh gồm index của clone cha. |

Mã ca cũ lấy bằng `git show` từ T lượt 1 `c34cb49314cba104a2bd90212171c2e261cb4c21`, blob `3dbfd5fbbf8f0d214000b03c8726abea26f79124`, trong scratch. Lõi và bọc cùng blob ở hai lượt. Đối chứng với bọc thật ở T đạt b/e/f trên cả hai Python. Bốn bọc F11/F12 vẫn đỏ. Hồ sơ `so-xet-lai-1.yaml` neo đúng T lượt 1 và băm r1 `4166ae9547c895504e9b28c3f5bfbee4c24b89acf6ebd69039f848ab737516c1`.

Đã so từng hunk đặc tả r1→r2. Lịch sử F13 và số lần kế thừa khớp hồ sơ. Bọc giữ nguyên blob `bb2d0f9a587ab03230291b8aed9bd5155a59eebf`, ca thay đúng +17/−4, có index gốc trong ảnh và bốn mẫu mới mang bản chỉ còn trong index. Biên đóng băng, blob, phạm vi hai tệp, kích thước và tên lệnh A1/A2 khớp. Áp vế (4) mới cho toàn lượt. Chi tiết về phạm vi cờ index xem F14.

## FINDING

### F14 · P3 · `nghiem-thu-khong-phu-tung-chot`

**Ảnh index gốc so được mục staged và các cờ đã thử, còn thiếu thông tin so với mô tả “mọi mục và cờ”.** `ops/don_rac_test.py:2900–2904` ghi đè giá trị của `.git/index` bằng kết quả `ls-files -s -v` qua `g()`. Lệnh in mode, OID, stage, đường dẫn và phân biệt `skip-worktree` với `assume-unchanged`. Cờ `fsmonitor-valid` cần `-f` để hiển thị, và trạng thái `intent-to-add` cũng thiếu trong dạng xuất này. Chẳng hạn, `git add -N` trên tệp mới rỗng rồi `git add` sẽ cho cùng mode, OID blob rỗng, stage và tag của `-v`. Ngoài ra, `g()` gọi `.strip()`, có thể bỏ khoảng trắng cuối đường dẫn của mục cuối khi Git in tên đó nguyên dạng. Giá trị ghi đè cũng bỏ loại và đích liên kết của chính tệp index. Nếu index thật được đổi sang một liên kết trỏ tới bản sao hợp lệ đặt ngoài cây, danh sách staged và hai cờ có thể giống hoàn toàn.

- Ca b/e và hai clone cha trong f dựa vào ảnh này, nên đây là các biểu hiện cùng lớp. Index của clone lồng trong f còn giá trị byte; f đo byte index riêng của worktree. Các ca h/i/j đo byte index riêng của ứng viên, nên những biểu hiện trên không áp vào index được so byte. Ma trận index gốc đo về HEAD, mất mục, thêm `assume-unchanged` và mất vật thể staged theo từng lượt.
- Mức P3 theo vế (4) của r2. Đối chứng F13 hiện đỏ ở đúng chốt trên T. F14 là khe hở của phép so, chưa thấy hành vi tương ứng ở script bọc thật. Mục nợ thuộc #2133. Cách đóng lớp là giữ loại/đích của index và dùng xuất phân cách NUL với các cờ cần giữ được khai rõ, hoặc so byte ở nhánh giữ nếu chứng minh không có phép làm mới hợp lệ. Các lần `status` ở đường clone và sao lưu trong mã hiện có dùng `--no-optional-locks`; áp dụng ở nhánh giữ P0/P1 không đi tới `git diff` của bước sao lưu.
- **CHỜ ĐIỀU PHỐI ĐO** — Với cùng cây mẫu b/e/f, đổi riêng cờ ngoài `-v`, thêm khoảng trắng cuối tên mục index cuối, hoặc đổi index sang liên kết có cùng mục và cờ, rồi đối chiếu ảnh trước/sau và byte index.

## BẢNG LỚP

| Lớp | Số lần trước ma/2 | Trạng thái ở ma/2 |
|---|---:|---|
| `nghiem-thu-khong-phu-tung-chot` | 3 | F13 đóng cả hai biểu hiện theo đối chứng cũ/mới. F14 mở P3 ở phép so index gốc, cách đóng và phép đo ghi tại finding. Nguồn lượt này là T nêu trên. |
| `pham-vi-chot-giu-thu-muc` | 2 | Đã rà P0/P1, thứ tự chốt, phạm vi mục, lỗi đọc và F10. |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 | Đã rà ba điều kiện P2, đường sao lưu và phục hồi bố trí thế chỗ. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 | Đã rà lan truyền lỗi, mã giữ và mã lõi khi dừng. |
| `xoa-tac-dong-dich-lien-ket` | 2 | Đã rà chốt duyệt P1, đích liên kết ở ca j và đường xoá dùng chung. |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 | Đã rà chốt nguồn chung đến trước P0. |
| `chay-kho-khong-co-bien-ghi-ro` | 2 | Đã rà index tạm, byte index thật và biên nhận. |
| `neo-commit-bi-xoa-cung-clone` | 2 | Đã rà chốt neo và chốt lõi chạy trước P1/P2. |
| `pham-vi-tham-quyen-xoa` | 2 | Đã rà dấu, packet, Issue, danh sách giữ và hạn. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | 2 | Đã rà phần sót và đường lỗi của chốt mới. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan` | 0 | Đã rà dấu `--` trong P2, đối chứng có tệp `HEAD` và giới hạn của đường sao lưu B. |
| `dem-lop-ke-thua` | 0 | Đã đối chiếu Q3/Q4, sổ tách và sổ xét lại lượt 1. |
| `lich-so-ban-chep-khong-chinh-xac` | 0 | Đã đối chiếu lịch sử thay đổi r1→r2 với verdict và sổ. |
| `so-dem-thay-doi-bang-ca` | 0 | Đã đối chiếu ba bảng; hai mục bỏ có tên trong đặc tả đóng băng. |
| `mo-ta-duong-sao-luu` | 0 | Đã rà hai đường sao lưu và đối chứng soi12/13 trên B/T. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Biên ghi và cây commit | A1 chứng minh toàn cây. Cả B/T có lõi `ops/don_rac.py` blob `2583802d1ca5891f94890b302071bc61483c93ee`. Write set khớp lease, không có sửa phần lập lịch. |
| P0 và thứ tự xử lý | `ops/don_rac_may_boc.py:257–276` giữ thứ tự liên kết ngoài gốc, nguồn chung, phần sót. `ops/don_rac.py:762–789` vẫn giữ chốt `hong` của lõi trước khi giao ứng viên. Bọc B cho b/e đỏ ở mã phần sót; T cho b/e đạt. |
| Cây lồng và lỗi đọc P1 | `ops/don_rac_may_boc.py:55–71` xét tên trước stat, miễn đúng `.git` ở gốc clone/worktree và dừng ở tên liên kết/junction. Ca g phân bốn giai đoạn lỗi, hai cách gọi và hai mức sâu. Hai bọc F11 và bọc đọc hết gốc vẫn đỏ ở lỗi tương ứng. |
| Phạm vi và thời điểm của P1/P2 | `ops/don_rac.py:886–981` chạy chốt lõi ở lượt tới hạn. Bọc gọi chốt gốc trước P1 rồi P2. Đường thư mục thường khôi phục `con_moi` bằng `finally`. Ca f đo dấu, phạm vi packet, ứng viên sạch, worktree và thư mục thường. |
| P2 và nội dung index | `ops/don_rac_may_boc.py:212–232` xét mode gitlink và tập tên phân cách NUL, rồi so index chép, index dựng từ HEAD và index dựng lại từ mục thật. Ca h/i đo cờ, stat cache, tệp `HEAD`, mode và dữ liệu chỉ còn staged. Soi10/11 đo split index, sparse, tên byte lạ và xung đột ba stage. |
| Thứ thế chỗ và gói | Ca h/i dựng lại cây từ patch và tar. Ca j đo ảnh thứ thế chỗ, số mục cấp gốc của gói và ảnh đích liên kết. Soi12 đo bản chưa add và trường hợp staged cần giữ. Soi13 đo đối chứng có thứ thế chỗ đã add trên B/T, cả hai sao lưu qua `diff.patch` rồi xoá. |
| Cây giữ và byte index | Đối chiếu từng chỗ gọi `cay_du` với `index_cua`, gồm index ngoài cây của worktree, index clone con và index gốc. Phản chứng F13 khác kết quả giữa hai lượt. F14 mô tả phần phép so còn thiếu. |
| Tương đương B theo ứng viên | So toàn diff bọc và đường `xu_ly_git`/`xu_ly_thuong` của lõi. Các nhánh mới giữ hoặc truyền lỗi trước sao lưu; đoạn gỡ, gói và hậu kiểm giữ nguyên. T có thể xét tiếp trên cây còn ứng viên mà B đã gỡ, như đặc tả đã khai. Không thấy trạng thái làm T mất dữ liệu thêm trong các đường đã rà. |
| Bảng đăng ký và lịch sử | So tập ID, thứ tự chung, tuple đột biến/tự kiểm của B/T. So spec r1→r2 với kết quả đo, hai blob và mục sổ Q4. |

## BẢNG ĐO

| Lệnh hoặc phạm vi | Kết quả |
|---|---|
| HEAD, cha duy nhất, HEAD của `cay-B`, SHA-256 đặc tả và bản vá | Khớp đủ. Blob đặc tả `31d5c93bb4b7349138b3fdc12f4bbcbabdf0a1bb` khớp lease. |
| A1 với đường tuyệt đối, T và đối chứng T=B | Cả hai rc 0 theo hợp đồng script. T in `A1 DAT 15b251adb3f32fe783ed7d885bd986a326bdc35e`. Đối chứng in `A1 DO`, cây B `e3a7042475d7b72687480f7fbb84d30f308b4bde`. |
| CA, DOT_BIEN, TU_KIEM nạp từ B/T | CA 125→130, giữ đủ ID và thứ tự chung. DOT_BIEN 362→385, thêm 25, bỏ đúng `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong`, đổi đúng tuple `r2244_nuot_loi_thu_muc`. TU_KIEM giữ đủ 15 mục cùng giá trị và thứ tự. |
| Ruff F `--no-cache`, `git diff --check B T`, write set và numstat | rc 0. Bọc +81/−23, ca +307/−10, tổng 2 tệp và +388 dòng dưới trần nhạy cảm 6 tệp/+450. Băm write set `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c` khớp. OID ADR-0053 đúng ở lịch sử first-parent cục bộ và có tệp ADR được thêm tại mốc đó. |
| `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` | rc 0, `bien_dich_py311: 112/112`. |
| 10 ca a–j trên hai Python, mỗi lần `-B … --mot-ca`, chạy song song | 20/20 rc 0. Python 3.13.18 và 3.11.18, log riêng trong `tmp/`. |
| Ca b/e/f/g/h/i/j với `DON_RAC_BOC` trỏ bọc B | `cmp` xác nhận bọc B. b/e/f/h/i/j rc 3. g rc 4 vì B thiếu `ben_trong`, đúng ngoại lệ A2. |
| Các bọc đối chứng đơn lẻ | F13 ba phép cũ rc 0 và ba phép mới rc 3. Hai bọc F11, hai bọc F12, bọc chỉ đổi tên ở i/j và năm bọc hỏng tar ở j đều rc 3 trên T. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` | rc 0, `43 / 43`, không có dòng `XAU`. `GIET` của harness đòi rc 3 cùng đúng chữ ký ca. |
| `python3 ../ma-tran-r2.py "$PWD"` | rc 0, kết thúc `XONG 243`, đủ 243 dòng `OK`, tất cả bọc giả rc 3, không có dòng `***`. Bộ ba tên bọc/ca/rc khớp log điều phối. Log độc lập ở `tmp/review-ma-tran.log`. |
| `soi10` tới `soi13` với T, thêm `soi12/13` với B | Sáu lệnh rc 0. Soi10 có một rc 4 nội bộ ở mẫu `sparse-sua` do hậu kiểm dựng lại cây, dữ liệu được giữ. Soi11 giữ hai mẫu xung đột ba stage và byte index. Soi12/T gói đúng `a/note.txt` và giữ bản staged, soi12/B báo lỗi sao lưu ở mẫu staged và giữ cây. Soi13/B và T cho cùng kết quả. |
| A3, trọn bộ, `scripts/tl.py --selftest` và CI Linux | `not_run` ở lượt này theo ADR-0072. |
| Đo Windows, CI Windows, full mutant audit, CI hậu merge | `not_run`, có miễn theo kế hoạch. |

## CHỐT WINDOWS

ADR-0060 M3 bước 1 xét làn lưu trữ M8. Diff là mã thi công, nên xét bước 2. Đặc tả và lease ghi `windows: required`, và diff có các dòng mã thêm hoặc sửa chứa `os.name` và `encoding=`. Dừng tại bước 2 với **required** cho T `83dfd7687851b6ca960d7d58f0b9e09d9f0ab13a`. Việc đo Windows, CI Windows, full mutant audit và CI hậu merge là `not_run`. Miễn trừ thuộc kế hoạch, với neo ứng viên nêu trên cho đối chiếu khi ghi mốc. [Biên nhận chủ kho](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511)

## NGOÀI RANH GIỚI

- Nợ B đã khai gồm G2 gốc clone mặc định, G3 thuộc tính chỉ đọc trên inode dùng chung, G4 phần sót của gói sao lưu quá hạn, và đường dọn gói khi đặt gốc clone trong thư mục sao lưu. [Sổ nợ #2133](https://github.com/ducthangho/tra-luat/issues/2133#issuecomment-8276920553)
- Các giới hạn đã khai gồm kho trần lồng nhau, cây dưới `.git` của chính ứng viên, sửa đến sau chốt, nội dung Git xem là tương đương theo cấu hình, reflog và đối tượng không tên. Đường sao lưu của B thiếu `--` khi clone bẩn có tệp `HEAD`. Sparse có sửa nhìn thấy vướng hậu kiểm cũ trong soi10.
- ADR-0067 và ADR-0070 giữ thẩm quyền E4 ở hành động xoá thật trên máy. Triển khai lịch, chạy trên dữ liệu chủ kho và duyệt merge ở ngoài lượt này.

## GHI NHẬN

- Kết quả hội tụ với ma/1 là 1/1 finding cũ đã đóng. Q4 đếm lần xuất hiện theo lớp trên lượt có kết luận khác `approve`.
- Hai mẫu dự phòng Windows thay `.GIT` bằng phần sót ở f có phép so ở ca. Ma trận Linux chưa có phản chứng riêng trên Windows cho hai mẫu ấy. Junction ở g được mô phỏng. **CHỜ ĐIỀU PHỐI ĐO** — Nếu cần đánh giá thêm P2 trên Windows, đo riêng junction thế chỗ thư mục cha và đối chiếu giỏ sao lưu/ảnh đích trên B/T.
- Reviewer `openai_codex`, họ GPT, `codex_cli`, transport máy cục bộ, run `e3bc7f7a24c4407f9b52693bc9f1564e`. Executor Antigravity/Gemini theo lease. Linux, Git 2.43.0. Phép kiểm dùng hiện vật cục bộ. `TMPDIR` là `tmp/` trong sandbox. A1 đóng băng dùng `env -i`, nên `mktemp` riêng của A1 dùng thư mục hệ thống `/tmp`.
