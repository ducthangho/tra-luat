verdict: changes_requested
reviewed_sha: 2494cb2568330b835cd786b61df628bb6ba013a3
spec_sha256: c23bbe04114fbbf648d21a5eb9fcff0ba3071e9f6a6bf6d300fdb1ef2b44619b

Tại Linux x86_64, Git 2.43.0 và Python 3.13.18. Đã đối chiếu HEAD, object commit, SHA-256 của blob và của tệp đặc tả trên đĩa. Ba cây nguồn được dùng ở chế độ chỉ đọc. B là `5e15b3dfee25639cad6f24bd95244453ed10f644`, T mẫu là `4aff9a0ea268b99f972a83f4d603c4e6f4d0c848`. Bản vá giữ nguyên từ r1.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là verdict `dac_ta:1` tại `d6a72d776cfb167fc294f7db69ead2f21dcdbfe3`, đặc tả r1 có SHA-256 `fc9d51b40e67769bcdc9def22c0d3f67337af5bf9f4dd91e4b4a1a093ad2a472`. A1 và đối chiếu bản vá giữa hai mốc xác nhận r2 đổi câu chữ trên cùng mã.

| Finding cũ | Nhãn | Bằng chứng đối chiếu trên r2 |
|---|---|---|
| F01 · `pham-vi-chot-giu-thu-muc` | **VÁ HỜ** | Dòng 58–60 đã giới hạn lời hứa theo ứng viên và nói rõ ảnh hưởng đến lượt. Câu mới quy lỗi đọc mà B tự gây ra về hai đường bật `hong` hoặc dừng, trong khi có cả đường trả sớm ở đúng ứng viên. Tự chạy `r1997a` (0) và phép đo sẵn `wp1997/do-chot-g1.py` trên T: HEAD hỏng cho rc 3 và giữ mục sau, nhánh thiếu đối tượng cho `giu/D8.neo` rồi vẫn xoá mục sau, rc 0. Đối chiếu T:903–905,930–932 với câu mới. Lần chạy này đo hai cơ chế điều khiển, chưa đo chuỗi nguồn vừa bị B xoá. Xem F01. |
| F02 · `buoc-kiem-ghi-vao-kho` | **ĐÃ VÁ THẬT** | Dòng 65 nay giới hạn phép băm ở tệp trong Git dir riêng. Dòng 67 bỏ lời hứa giữ nguyên trạng, dòng 78 nêu ghi vào kho thật, cả chạy khô. Tự chạy lại `do-bo-tri.py`: 12/12 kết quả và 12/12 phép băm byte đúng theo phạm vi script. Tự đối chiếu ba lệnh ở T:629–639: chỉ vế mới đặt `GIT_INDEX_FILE`; cả hai vế dùng kho thật. Đóng câu mô tả của r1. Các loại ghi mới khai ở dòng 78 vẫn chưa được phép đo ấy quan sát. |
| F03 · `dau-kho-con-khong-khop-dac-ta` | **ĐÃ VÁ THẬT** | Dòng 62 dùng chính vị từ `Path.exists()`, kể cả kết quả của link gãy, trùng với T:88–92,944–947. Tự chạy `r2238a` và `m18b` (đều 0): giữ clone đã deinit và linked worktree có marker, cùng đối chứng clone không có marker vẫn đi G2. Trường hợp link gãy xác minh bằng đúng biểu thức đã gọi trong mã. |
| F04 · `ban-sao-luu-khong-phuc-hoi-du` | **ĐÃ VÁ THẬT** | Dòng 71 thêm điều kiện đường dẫn khác, dòng 76 nói rõ loại cả đường dẫn đã hiện dù có sửa ẩn trên đó. Tự chạy `r2238a` (0) và `do-bo-tri.py`: staged và staged rename riêng đều False, rename kèm sửa ẩn trên tên khác True, `rm --cached` cùng tên False. Đối chiếu phép trừ tập tên tại T:639. Việc khôi phục toàn bộ trạng thái staged vẫn theo B. |

Hai tệp sổ đã giao nhận diện đúng hai lớp F01/F04 và ghi lựa chọn đổi câu chữ ở lượt 1. Bản YAML cục bộ dùng `can_cu.url` tương đối. Chưa có bằng chứng comment Issue, thời điểm tạo hay nội dung đọc lại. Vì vậy ghi nhận được việc xét lại, chưa xác minh đủ neo Q6 để đi tiếp theo cổng sổ.

## FINDING

### F01 · P2 · `pham-vi-chot-giu-thu-muc` · Mục sau có thể bị xoá dù B chỉ giữ hoặc bỏ qua đúng mục đó

**Câu sai, điều kiện (3).** Dòng 60 nói rằng khi B xoá một kho nguồn, lỗi đọc ở kho phụ thuộc “khiến B thôi xoá các mục sau […] hay dừng lượt”. Còn hai đường xử lý tại chỗ. Nếu kho phụ thuộc đã mang tên chờ và Git dir mất, T:741–746,903–905 (B:725–730,887–889) ghi `khong_do_duoc/D8.cho_xoa` và trả về. Nếu Git dir còn nhưng commit không đọc được, T:595–598,930–932 (B:595–598,914–916) có thể ghi `giu/D8.neo` và trả về. Vòng ở T:779–807 vẫn tiếp tục cả hai trường hợp. Phép đo có sẵn `wp1997/do-chot-g1.py` cho cả hai trả về mã 0 và xoá mục kế tiếp. Với ngoại lệ ở mục chưa mang tên chờ thì `hong` hoạt động như đoạn đặc tả mô tả, trừ `--packet` ném lại để dừng ngay. Ngoại lệ chưa được bắt ở mục đủ hạn cũng có thể dừng lượt. Chính kết quả của chốt sau khi mất nguồn quyết định đường đi.

**Hậu quả và bố trí.** **CHỜ ĐIỀU PHỐI ĐO** hai clone đã đủ hạn `a` và `m` theo thứ tự, trong đó `m` được tạo bằng `git clone --shared a m`. `a` có kho con đã deinit hoặc sửa ẩn riêng để T giữ. B có thể xoá `a`, khiến `cat-file -t` tại `m` thiếu commit đã neo, rồi giữ `m` bằng `D8.neo`. Cho `m` từng tạo commit riêng thêm một tệp mới trên HEAD rời rồi checkout lại nhánh đã neo. Blob riêng và commit riêng chỉ còn trong object store cục bộ của `m` và reflog. T giữ `a`, nên các ref và HEAD đang xét tại `m` đọc được, còn commit riêng không thuộc tập ref chốt kiểm. Nếu cây làm việc sạch, T có thể xoá `m` cùng object riêng, không sao lưu. Thêm clone sạch độc lập `z` sau `m` làm đối chứng rằng B có thể vẫn xoá mục sau. So riêng object riêng bằng OID, đường dẫn, biên nhận và bản sao lưu. Biến thể Git dir riêng nằm trong `a` và `m` đủ hạn xác nhận nhánh `D8.cho_xoa`. Cùng bố trí với `m` chưa mang tên chờ kiểm nhánh `hong` hoặc dừng, có thể mở đường xoá clone hoặc worktree đủ hạn, ref cục bộ, prune và bản sao lưu cũ ở cuối lượt. Bố trí đủ hạn dùng tên chờ mà alternates/Git file hiện trỏ vào, tránh trộn với phép đổi tên thử của #2239.

**Sửa theo lớp.** Viết lại dòng 60 theo đúng ba kết quả: B có thể chỉ giữ/bỏ qua kho phụ thuộc và tiếp tục, bật `hong`, hoặc dừng lượt. T giữ nguồn có thể làm chính kho phụ thuộc đủ điều kiện xoá, hoặc thay đổi tập mục và tác vụ cuối lượt thực hiện được. Dòng 86 loại hậu quả của bố trí mượn trên khỏi điều kiện (1), theo cách đọc rộng của ngoại lệ “mục mà B chỉ giữ lại vì […]”. Mức P2 ở đây dựa trên câu mô tả sai và hậu quả mất dữ liệu cụ thể mà câu đó bỏ qua. Ghi rõ cách xử lý mất dữ liệu riêng của kho mượn và mục sau khi xin duyệt băm r2. Nếu muốn bảo toàn dữ liệu đó, đặt chốt giữ các đích bị đổi kết quả khi nguồn được giữ, hoặc yêu cầu bảo toàn dữ liệu riêng ở các đích ấy trước xoá. Đo từng ứng viên và tác vụ cuối lượt bằng đối chứng kho độc lập, không chỉ so mã thoát cả lượt.

## BẢNG LỚP

| `class_slug` | Finding và trạng thái | Số xuất hiện trước → sau | Phạm vi đã quét |
|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | F01 P2 mở, mang từ lượt 1 | 3 → 4 | Chốt cục bộ, `hong`, dừng, nguồn G1/G2, clone/worktree và tác vụ cuối lượt. Vá và kiểm đóng theo F01. |
| `buoc-kiem-ghi-vao-kho` | F02 lượt 1 đã đóng | 1 → 1 | Chỉ mục thật/tạm, split index, Git dir riêng/chung, object Git/LFS, fsmonitor, chạy khô. R2 mô tả rõ đường tác động, phần đo bổ sung ở bảng săn. |
| `dau-kho-con-khong-khop-dac-ta` | F03 lượt 1 đã đóng | 1 → 1 | Git dir phân giải/dự phòng, marker thư mục/file/link, clone và worktree. Phép kiểm trong câu chữ trùng biểu thức Python. |
| `ban-sao-luu-khong-phuc-hoi-du` | F04 lượt 1 đã đóng | 3 → 3 | Cùng đường dẫn, rename, staged, sparse, tệp vắng, quyền chạy, EOL/clean và giới hạn bản sao của B. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Không có finding riêng | 2 → 2 | Không có phép thử đổi tên hoặc truy tìm nguồn trong patch. Phụ thuộc dẫn đến đổi quyết định thuộc F01. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Không tái xuất riêng | 2 → 2 | Ba lệnh Git của G2, lỗi Python/G1, phạm vi bắt, biên nhận trước chẩn đoán. |
| `xoa-tac-dong-dich-lien-ket` | Không tái xuất | 2 → 2 | Marker theo link và nhánh xoá hiện hữu. |
| `nghiem-thu-khong-phu-tung-chot` | Không tái xuất | 2 → 2 | A1, A2, ba bảng đăng ký, log giao và cổng sau approve. |
| `chay-kho-khong-co-bien-ghi-ro` | Không tái xuất | 2 → 2 | Chạy khô qua hai chốt, giữ hoặc trả mã dừng. Ghi nội bộ Git thuộc lớp F02. |
| `neo-commit-bi-xoa-cung-clone` | Không tái xuất riêng | 2 → 2 | Chốt HEAD/ref trước khi áp G1/G2. Commit chỉ trong reflog của mục được mở đường xoá thuộc F01. |

0 P0, 0 P1, 1 P2, 0 P3. Một lớp mở, ba lớp đóng theo đối chiếu, 0 lớp mới. Hội tụ từ lượt 1 là 3/4. F01 lặp ID từ lượt 1 và lớp đến lần thứ tư. Áp chốt ID lặp và dừng vá để xét lại cách làm, với mục sổ mới neo `dac_ta:2` nếu hồ sơ tiếp tục theo ADR-0069 Q4/Q6. Hai mục sổ lượt 1 không thay được neo lượt 2. Đã review hai revision, mỗi revision một lời gọi Codex theo hồ sơ giao. Chưa tới lần thứ năm của lớp.

## BẢNG SĂN

| Hướng | Bằng chứng tự kiểm và bố trí tiếp |
|---|---|
| 1. Thứ tự và giữ riêng từng mục | T:749–807,903–905,930–947,1010–1057. `r1997a`, `r2162i` đạt. Phép đo wp1997 xác nhận trả về tại chỗ, bật `hong`, dừng và biên nhận. **CHỜ ĐIỀU PHỐI ĐO** chuỗi G1/G2 ở F01, hai kiểu phụ thuộc, hai tuổi chờ của mục phụ thuộc, `--packet`, tác vụ cuối lượt. |
| 2. Marker kho con và liên kết | `r2238a`, `m18b`, `m12d` đạt. T:88–92,924–926,944 dùng Git dir riêng trong worktree, nhánh dự phòng `.git`, theo link ở marker. **CHỜ ĐIỀU PHỐI ĐO** marker rỗng, file, link lành/gãy, lỗi quyền, submodule kiểu cũ, kho con dùng Git dir khác hoặc chỉ thấy marker trong common dir. |
| 3. Chỉ mục thật, tạm và tác động ngoài chỉ mục | 12 bố trí ở `do-bo-tri.py` đạt so byte Git dir riêng, split index được bật chỉ bằng `update-index --split-index`. T:631–639 không cô lập object store. **CHỜ ĐIỀU PHỐI ĐO** `core.splitIndex=true`, mtime/dọn shared index, partial clone dùng promisor cục bộ, LFS thiếu object, fsmonitor. Đo cả Git dir chung, hai chỉ mục và các kho object trên bản sao, với B/T và khô/thật. |
| 4. Sparse checkout và vật thể vắng | Sparse sạch và có tệp ngoài vùng thay đổi đã hiện đều False. `r2238a` đạt nhánh tệp vắng mang cờ. **CHỜ ĐIỀU PHỐI ĐO** cone+sparse-index, non-cone, `sparse-checkout reapply`, hydrate rồi sửa tệp, đường dẫn bị đổi thành thư mục hoặc link. Ghi hai status NUL và trạng thái khôi phục. |
| 5. Staging và rename | Staged, staged rename, `add -N`, `rm --cached` riêng đều False; đổi tên đã staged với sửa ẩn ở tên khác True. T:635–639 dùng byte tên và không dò rename. **CHỜ ĐIỀU PHỐI ĐO** trạng thái staged và sửa ẩn cùng tên, rename rồi sửa ẩn ở đích, merge conflict và staged blob độc nhất. Kiểm blob trong index và nội dung đĩa khi khôi phục. |
| 6. Phép so của Git | `autocrlf` cho False khi dòng trên đĩa CRLF tương đương. Ca mới đạt nhánh mode khi Git nhận quyền. **CHỜ ĐIỀU PHỐI ĐO** `core.fileMode=false`, `-text`, clean filter và HEAD cũ khác quy tắc normal hóa hiện tại, cấu hình ignore submodule làm status quyết định sao lưu khác phép hỏi G2. |
| 7. Lỗi và biên nhận | T:64–78,88–92,629–639,779–805,940–962,1124–1149. `r1997c` mã 0. B/T cho cùng hành vi biên nhận ở các ca lỗi luồng của wp1997. **CHỜ ĐIỀU PHỐI ĐO** lỗi riêng từng lệnh của G2, Git không khởi chạy, lỗi tạo/dọn scratch, dấu G1 không đọc được, ngắt tiến trình và phép thử sau khi đã đổi tên/xoá. |
| 8. Thời điểm chốt và đường sao lưu | `m18a`, `m18d`, `m18e`, `m14`, `m14c` đạt. T:902–964: chốt mới trước tạo bản sao và trước nhánh khô. **CHỜ ĐIỀU PHỐI ĐO** chạy khô tại sát mốc tuổi với G1/G2, linked worktree khoá có/không marker, lỗi quyền gỡ sau bước hỏi. |

## BẢNG ĐO

| Phép đo | Mã thoát và bằng chứng |
|---|---|
| Danh tính đặc tả | `git -C cay-kho rev-parse HEAD` khớp `reviewed_sha`. `git show <SHA>:ops/specs/wp2238-r2.md \| sha256sum` và `sha256sum` tệp trên đĩa đều khớp `spec_sha256`. Tree đặc tả `015f272f27556fdd2f52f2f7a7ed0e2d119fde3b`. Tree B `cf73fa79d644769f271981d1cf9db4f81bc8f0b8`. |
| A1 | `bash <sandbox>/a1.sh <sandbox>/cay-T 5e15b3dfee25639cad6f24bd95244453ed10f644 4aff9a0ea268b99f972a83f4d603c4e6f4d0c848 <sandbox>/cay-kho/ops/specs/wp2238/noi-dung-r1.patch`, với các đường dẫn tuyệt đối. Rc 0 và `A1 DAT 1f34a868ca26a85ea074b605d276934e526b9140`, trùng log giao. Khớp SHA-256 bản vá `3b5e4d3ad1dfaefa2116dab87078a574bb58310f0f5f583fc54e3f2d10bfa0bc`, mode và cả bốn blob. |
| A2 trên T | Chín lệnh `python3 -B ops/don_rac_test.py --mot-ca <ID>` chạy song song từ T. Từng ID đều rc 0: `r2238a_thay_doi_git_khong_bao`, `m12d_clone_con_worktree_lien_ket`, `m14_sao_luu_phuc_hoi_du`, `m14c_doc_lai_lech_thi_giu`, `m18a_doi_ten_cho_va_chay_kho`, `m18b_loi_doi_ten_va_khoi_phuc`, `m18d_sua_luc_cho_do_lai_d8`, `m18e_xoa_sau_cho_va_sao_luu_90_ngay`, `r1997a_gap_thu_muc_hong_thi_chi_doi_ten`. Cùng lệnh với `r1997c_dung_giua_chung_van_co_bien_nhan` và `r2162i_ma_cu_dung_thi_van_dung` cũng đều rc 0. |
| A2 trên mã nền | Ca mới của T với `DON_RAC_MA=<sandbox>/cay-B/ops/don_rac.py` trả rc 3 của harness, `DO:r2238a_thay_doi_git_khong_bao:rc=4 mong 0:`, trùng log giao. Số 4 là của chương trình con. Chỉ đo ca nền do A2 yêu cầu. |
| A2 đột biến và lint | Từ T, `python3 -B <sandbox>/do-san/db96.py '^r2238_' '^$a' 1 0` rc 0, báo 6/6 `GIET`, không dòng `XAU`. `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` rc 0. `git diff --check B T` rc 0. |
| Đăng ký B/T | Tự đọc bảng qua `runpy.run_path` ở hai cây, kiểm từng mục và thứ tự tương đối. CA 120 → 121, thêm đúng `r2238a`. Thân ca `m18b` đổi kỳ vọng từ xoá sang giữ worktree có marker. DOT_BIEN 342 → 348, thêm đúng sáu ID tiền tố `r2238_`, nguyên tuple cũ. TU_KIEM 15 → 15, nguyên tuple. Không mục mất hay ID trùng. |
| Log giao | `ca.log` có 121 ID riêng, đúng tập ID của T và mọi mã là 0. Thứ tự log khác bảng đăng ký. `dot-bien.log` có 6 mảnh × 58/58 và 15/15 tự kiểm. Log cộng mảnh không ghi kết quả từng mutant. |
| G2 riêng | `python3 -B cay-kho/ops/specs/wp2238/do-bo-tri.py <sandbox>/cay-T/ops <sandbox>/tmp` rc 0, 12/12 `DUNG` và 12/12 `git khong doi`. Script băm tệp thường trong Git dir riêng, không đo mtime hoặc common dir của worktree. Số 3,4 giây cho 20.705 tệp là số giao trong đặc tả. |
| Ca bổ sung về lượt | `python3 -B cay-kho/ops/specs/wp1997/do-chot-g1.py <sandbox>/cay-T/ops/don_rac.py` rc 0, các mã con nêu ở F01. `python3 -B cay-kho/ops/specs/wp1997/do-bo-tri.py <cay>/ops/don_rac.py` chạy trên B và T, mỗi script rc 0 với `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1`. Lần đầu script cũ vướng ở bước dựng commit và trả 1. Lượt thành công cho cùng kết quả B/T ở bố trí lỗi cũ. Hai ca `thu-tu*` cùng dừng tại tag cục bộ trước khi đến G1/G2. Không dùng chúng để khẳng định đã đo bố trí F01. |
| Kích thước | `git diff --numstat B T`: `ops/don_rac.py +21/−0`, `ops/don_rac_test.py +48/−1`, đúng hai tệp write set, tổng +69/−1. Classifier của `ops/lease_publish.py` cho `sensitive`. ADR-0053 có đúng dòng khai, OID đã khai có blob, cha thứ nhất chưa có và OID nằm trên first-parent của `origin/master` sẵn có, clone không shallow. Offline nên dùng ref đã giao, kích thước đạt cả trần 6 tệp/+450 dòng và dự phòng 3/+300. |
| Sau approve | A3, `scripts/tl.py --selftest`, CI Linux PR và đo trên ứng viên thật có lease đều `not_run` trong lượt này. Log trọn bộ giao là dữ liệu về T mẫu. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp vì đây là nội dung vá Python của packet, ngoài làn lưu trữ.
2. Bước 2 khớp `windows: required` và dòng `os.name` thêm vào ca mới. Dừng phân loại ở bước 2, **required**.
3. M3(a) `not_run`, chủ kho miễn đo theo kế hoạch đã giao. Thiếu hai lượt cùng máy và kết quả theo ID, nên trạng thái chưa xanh. M3(b) về tập ID đỏ và M3(c) về ca thuộc write set chưa đánh giá được.
4. Windows CI, `full_mutant_audit` theo M9 và CI hậu merge đều `not_run` theo miễn cấp kế hoạch được đặc tả dẫn. Đọc lại miễn trừ và neo đúng SHA ở mốc áp dụng cho ứng viên thật.

## NGOÀI RANH GIỚI

- #2239 xử lý việc tìm kho cho mượn object và phép thử đổi tên. Việc xoá nguồn bỏ qua kho mượn, hoặc mất object chỉ còn trong reflog khi ứng viên được xét độc lập và B cũng xoá, là hành vi chung của B/T. Trong F01, phạm vi nghiệm thu loại được chênh lệch mất thêm do B vừa tự phá phụ thuộc, còn câu mô tả sai vẫn thuộc điều kiện (3).
- Chuyển #2133 các bỏ sót chung: tệp mà Git chuẩn hoá về cùng nội dung, sửa ẩn trên đường dẫn đã có tên trong status thật, mode bị cấu hình bỏ qua, sparse checkout và tệp vắng, bản staged riêng không được khôi phục bởi phép so cây, kho con kiểu cũ hoặc Git dir ngoài marker. Nếu cấu hình ignore làm status quyết định sao lưu của B sạch, việc gitlink hiện trong cả hai vế G2 vẫn loại nó khỏi phép trừ tập.
- Chuyển #2133 tên worktree gây lệch khi tách dòng/giải mã, thay đổi đồng thời, bản sao lưu dở và lỗi đích biên nhận. Hỏng đầu ra hoặc ngắt có thể làm mất biên nhận ở cả hai cây. Chưa thấy nhánh mới làm mất biên nhận khi đích còn ghi được và đã có mục đổi tên/xoá.

## GHI NHẬN

| Câu hoặc mục đặc tả | Đối chiếu mã |
|---|---|
| Hợp đồng dòng 58 | T:725–738,779–790,902–950. G1/G2 chạy với tên chờ hợp lệ đủ 15 ngày + 1 giây, sau chốt phạm vi, giữ, neo, tuổi tệp, kích thước, status cũ, `chot_them`. Nhánh thư mục thường và lần đổi tên đầu không gọi hai bước. Tại đúng điểm gọi, các nhánh mới trả giữ, ném lỗi hoặc đi tiếp. |
| Hợp đồng dòng 60, ranh giới dòng 86 | Xem F01. Cách dùng chuẩn `git clone --shared` và commit riêng còn trong reflog đủ tạo hậu quả nặng: mất object riêng của kho mượn ở T trong khi B còn thư mục ấy. Ngoại lệ dòng 86 có thể che hậu quả này và cả mất bản sao độc nhất ở mục độc lập sau kho phụ thuộc. Không đánh đồng việc loại tình huống khỏi cổng với việc bảo toàn dữ liệu. |
| G1, dòng 62 và giới hạn dòng 79–80 | T:88–92,944–947. `rev-parse --resolve-git-dir` cho thư mục Git riêng, kiểm `is_dir()`, rơi về `.git` khi không phân giải thành thư mục. Marker dùng `Path.exists()`, theo đích link. File, thư mục rỗng hoặc link tới đích còn tồn tại đều đủ. Git dir chung của worktree không được hỏi riêng. G1 thắng G2 nếu cùng đạt. |
| G2, dòng 63 | T:626–639 dựng bằng `read-tree HEAD` và không dùng `-u`. Cả hai vế hỏi `status --porcelain -z --no-renames --untracked-files=no --ignore-submodules=none`. Phép thử chỉ lấy tên mà vế tạm có với mã khác ` D` và vế thật vắng. Lệnh đầu tiên `read-tree` cũng bị kiểm rc, stdout của nó không dùng làm kết quả. Dùng byte để so, không tách tại tab hoặc LF. |
| Phép đo dòng 65 và tác động ghi dòng 78 | Vế thứ nhất ghi index tạm. Vế thật không yêu cầu ghi làm mới index thật do `--no-optional-locks`. Điều này không cô lập object store, Git dir riêng/chung hoặc helper. Partial clone có thể tải object vào kho Git, LFS có thể ghi vào kho object LFS, split index có thể tạo backing file và động đến mtime hay vòng đời shared index. Bộ lọc/giám sát còn chạy theo cấu hình. Mười hai bố trí chỉ cho bằng chứng byte trong phạm vi script và không xác lập tính chỉ đọc tuyệt đối. |
| Giữ, tên chờ, sao lưu và xét lại, dòng 67 | T:944–962 trả sớm trước bước tạo bản sao hay gọi đổi tên/xoá. Lượt sau áp lại chốt vào trạng thái khi đó. Tác động ghi từ bước hỏi vẫn có thể xảy ra. |
| Lỗi của G1/G2 và phần còn lại dòng 67 | G1 gặp Git trả khác 0 hoặc Git dir không là thư mục thì đi dự phòng. Lỗi khởi chạy Git, lỗi hệ thống mà `is_dir/exists` không chuyển thành False, và lỗi ghi mục giữ đều nổi lên. G2 bắt mã khác 0 ở cả `read-tree`, status tạm và status thật, ném `Dung(3)` và ghi tên lệnh. Lỗi tiến trình/môi trường/thu kết quả, tạo/dọn thư mục tạm, hoặc ngoại lệ Python đi theo `main`; lỗi dọn scratch có thể thay lỗi đang nổi. T:789–803 không có catch cục bộ cho ứng viên đủ hạn. T:1124–1149 bắt `Exception` cho `may`, ghi biên nhận trước stderr nếu đã có mục. Đầu ra hỏng có thể ném tiếp. `KeyboardInterrupt` của Python và tín hiệu kết thúc tiến trình nằm ngoài nhánh bắt. Trường hợp đã có hành động và đầu ra ghi được chưa thấy lệch điều kiện (2). |
| Chạy khô dòng 69 | T:944–952 chạy hai chốt trước `a.ap_dung`. Dấu có thể đổi `se_lam` thành `giu`. Probe lỗi có thể dừng cả chạy khô. |
| Hai đường dẫn dòng 71, giới hạn dòng 76 | T:639 và 944–959. Khác tên và hiện chỉ ở status tạm ngoài ` D` thì giữ. Cùng tên đã nêu ở status thật thì G2 bỏ cả tên và điều kiện sao lưu cũ quyết định. Nếu B thực sự vào sao lưu và bản dựng lại lệch, B:661–675,934–943 ghi `loi`. Bản sao so cây đĩa, không xác minh khôi phục index staged. |
| Chuẩn hoá và giữ oan dòng 75,77 | T:631–639 để Git áp EOL, clean, mode. Có thể giữ oan khi dữ liệu HEAD khác kết quả chuẩn hoá dù không có chỉnh sửa người dùng. Bố trí CRLF tương đương đã kiểm, còn cấu hình đổi sau commit ghi ở bảng săn. |
| Lỗi ở B, dòng 51–52 | B:924–943 quyết định chỉ sao lưu nếu status ban đầu có đầu ra và ứng viên đã đủ hạn. Khi status sạch, cờ ẩn có thể làm mất tệp không bản sao. B không kiểm marker modules; xoá thành công có thể làm mất commit chỉ nằm trong Git dir submodule đã deinit thuộc phần bị gỡ. Ca mới đỏ trên mã B, xanh trên T. |

ADR-0070 D8 chi phối dọn trên máy. Thay đường quyết định xoá chạm E4 theo ADR-0067, không chạm quyền E5. Ngoại lệ D9 cho thao tác ref theo D5 không cấp quyền cho việc này. Cần băm do chủ kho duyệt, lease và duyệt merge neo SHA tại mốc tương ứng. Ở lượt offline này chưa có readback của các mốc ấy. Reviewer là Codex (OpenAI, họ GPT), phiên độc lập, shell tại sandbox, giao và trả verdict qua tệp.

Các lệnh đã đặt `TMPDIR="$PWD/tmp"`. A1 dùng `env -i` như script giao nên bản clone chia sẻ của riêng A1 dùng vùng tạm hệ thống. Scratch trong sandbox khoảng 2,8 MiB. Cả ba cây sạch qua `git --no-optional-locks status --porcelain`. Không dùng mạng, không push và không chỉnh sửa cây nguồn.

Bản ghi `verdict_lop.v1` qua `kiem-verdict` với bản lượt 1, rc 0. `dac_ta-2.json` và `ket-qua.json` giống từng byte theo `cmp`.

KET_LUAN: changes_requested
