verdict: changes_requested
reviewed_sha: d017baebfbd28b6968725153498fbf3c401ac786
spec_sha256: 6c289aeb5de55931ddd09b6ff39b86af96045e361cbb74dc109996e0314dc496

## ĐỐI CHIẾU LƯỢT TRƯỚC

- F01 lượt 2 · **VÁ SINH LỖI MỚI**. Câu quy lỗi đọc về dừng hoặc bật `hong` đã bỏ. Tự chạy `do-muc-khac.py` trên B/T (0/0), cả ba dòng khớp biên nhận và sự tồn tại của A/M/Z. Dòng giải thích mới ở r3:68 nhầm giữa xoá cây làm việc và xoá kho đối tượng trong hàng Git dir tách riêng. Xem F01.
- F02 lượt 1 vẫn đóng theo phạm vi finding gốc của đặc tả. `do-bo-tri.py` cho 12/12 kỳ vọng và 12/12 lần băm byte trong Git dir riêng trùng. r3:73,86 giới hạn đúng phạm vi phép đo và nêu đường Git có thể ghi vào kho thật.
- F03 lượt 1 vẫn đóng. r3:70 khớp `Path.exists()` ở T:944 và dự phòng ở T:88–92. Tự chạy `r2238a`, `m18b`, đều 0.
- F04 lượt 1 vẫn đóng. r3:79,84 mô tả theo đường dẫn. Tự chạy `r2238a` (0) và `do-bo-tri.py` (0): staged, rename riêng và rm --cached riêng trả False, rename cộng sửa ẩn khác tên trả True. T:639 xác nhận phép trừ theo tên.

## FINDING

### F01 · P2 · `pham-vi-chot-giu-thu-muc`

r3:68 nói “Ở hai hàng đầu, T làm mất commit chỉ còn trong reflog của M”. Ở hàng Git dir tách riêng, T xoá cây làm việc M và giữ A. Script tạo Git dir của M tại `A/.git/cua-m` bằng `--separate-git-dir`, rồi tạo commit tại M. T:960,715–717,864–871 gọi `rmtree(M)` cho clone, nên chỉ mục, reflog và object của M trong A vẫn còn. B xoá A, tức xoá chính Git dir ấy. Log chỉ đo trạng thái mục và sự tồn tại của A/M/Z, không kiểm object theo OID.

Câu đúng cần phân biệt ba hàng: với `--shared`, T xoá kho riêng của M cùng commit chỉ còn trong reflog, B giữ M với nguồn mượn đã mất. Với Git dir dưới A, B xoá dữ liệu Git của M cùng A và để lại cây M không mở được như kho. T xoá cây M nhưng còn dữ liệu Git của M dưới A. Với clone độc lập, cả hai xoá M cùng commit. Duyệt băm với thông tin hiện tại khiến chủ kho đánh giá sai bên nào làm mất bản commit riêng trong một bố trí Git chuẩn. Sửa theo lớp bằng cách tách trạng thái cây làm việc, Git dir, object, reflog và khả năng khôi phục theo từng hàng, kể cả các mục độc lập sau mục phụ thuộc. **CHỜ ĐIỀU PHỐI ĐO** dùng OID của commit để kiểm kho tách riêng, reflog và blob riêng trước/sau cả hai lượt.

## BẢNG LỚP

Nguồn số đếm là mục `hinh_dang_ke_thua` r3:135–149, hồ sơ tách wp1996 và verdict wp2238 lượt 1–2. Phạm vi là r3 ghi ở đầu và cây mẫu T trong Bảng đo.

| Class slug | Trạng thái, mức cao nhất mở | Lần xuất hiện trước → sau | Phạm vi đã quét và phép kiểm đóng |
| --- | --- | ---: | --- |
| `pham-vi-chot-giu-thu-muc` | F01 mở, P2 | 4 → 5 | G1/G2 giữ nguồn, alternates, Git dir tách, clone độc lập, trả tại mục, `hong`, `--packet`, dọn cuối lượt. Sửa lời khai và đo riêng cây làm việc, reflog và object như F01. |
| `buoc-kiem-ghi-vao-kho` | F02 lượt 1 đóng | 1 → 1 | So chỉ mục mới/thật, Git dir riêng/chung, backing split index, LFS, promisor, fsmonitor, khô/thật. Lời khai r3:73,86 khớp phạm vi. |
| `dau-kho-con-khong-khop-dac-ta` | F03 lượt 1 đóng | 1 → 1 | Dấu thư mục/file/link, Git dir phân giải/dự phòng, clone/worktree. Ca deinit và worktree đạt. |
| `ban-sao-luu-khong-phuc-hoi-du` | F04 lượt 1 đóng | 3 → 3 | So theo tên đường dẫn, staged/rename, vắng, sparse, quyền chạy, EOL/clean, kiểm đọc lại sao lưu và giới hạn staged của B. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Không có finding riêng | 2 → 2 | Bố trí nguồn–đích ở F01. Phép thử đổi tên và giữ kho mượn thuộc #2239. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Không tái xuất | 2 → 2 | Mã Git khác 0, lỗi Python và dọn tạm, trạng thái giữa lượt, biên nhận trước chẩn đoán. |
| `xoa-tac-dong-dich-lien-ket` | Không tái xuất | 2 → 2 | Theo đích khi đọc marker G1. Đường xoá clone, gỡ worktree và lọc symlink ứng viên giữ cơ chế B. |
| `nghiem-thu-khong-phu-tung-chot` | Không tái xuất | 2 → 2 | Cây đầy đủ A1, chín ca A2, sáu đột biến và ba bảng đăng ký, tách bằng chứng A3. |
| `chay-kho-khong-co-bien-ghi-ro` | Không tái xuất | 2 → 2 | Chạy khô ghi `giu` khi có chốt, `se_lam` khi đi tiếp, hoặc dừng theo luật biên nhận. Tác động ghi của Git xét trong lớp F02 lượt 1. |
| `neo-commit-bi-xoa-cung-clone` | Không có finding riêng | 2 → 2 | So chốt HEAD/ref và nơi dữ liệu thực sự nằm. Tác động liên mục xét ở F01. |

0 P0, 0 P1, 1 P2, 0 P3. Một lớp mở, một biểu hiện báo ở lượt này, 0 lớp mới. Hội tụ từ lượt 2 là 0/1 (0%). Chuyển tiếp lượt 1 → 2 là 3/4 nên chưa có hai chuyển tiếp liên tiếp dưới 50%. ID F01 tiếp tục lặp và lớp đến lần thứ năm. ADR-0069 Q4 và Q3 mục 2 yêu cầu dừng cứng và tách packet. Đã dùng ba revision, mỗi revision một lượt gọi Codex theo hồ sơ giao. Sổ xét lại lượt trước không gia hạn điều kiện dừng cứng.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và phần cần đo |
| --- | --- |
| 1. Thứ tự ứng viên và nơi giữ dữ liệu | `do-muc-khac.py` B/T đều 0. Đối chiếu cả ba loại với T:779–807,903–905,930–947,960 và `rmtree` ở T:871. **CHỜ ĐIỀU PHỐI ĐO** Git dir và OID của M sau lượt, thêm nguồn được G2 giữ, rồi cho M chưa mang tên chờ để đi nhánh `hong` hoặc dừng theo `--packet`. Đo Z chứa reflog riêng, ref, prune và sao lưu cũ. |
| 2. Dấu kho con theo Git dir | `r2238a` giữ clone đã deinit, `m18b` giữ worktree có kho con. T:88–92,944 dùng Git dir riêng, không gọi `--git-common-dir` để tìm `modules`. **CHỜ ĐIỀU PHỐI ĐO** chỉ có marker trong Git dir chung, link lành/gãy, file thường, marker cũ và lỗi quyền. |
| 3. G2 và nơi Git ghi | 12 bố trí băm byte Git dir riêng trùng. T:631–639 đổi `GIT_INDEX_FILE` cho đúng hai lệnh đầu, giữ object store và cấu hình. **CHỜ ĐIỀU PHỐI ĐO** `core.splitIndex=true`, mtime và dọn shared index, clean Git LFS, partial clone qua promisor tệp cục bộ, fsmonitor. So thêm Git dir chung, chỉ mục thật và kho đối tượng trong cả chạy khô và thật. |
| 4. Sparse và worktree | Phép đo G2 cho sparse sạch False, file ngoài vùng đã bị status thật nêu False, worktree sạch False, sửa ẩn trong worktree True. **CHỜ ĐIỀU PHỐI ĐO** sparse index kiểu cone, cấu hình riêng per-worktree và sửa ẩn khi thay đổi sparse pattern. Đối chiếu bản sao của B cho mọi đường bị bỏ qua. |
| 5. Tên, staged và bản sao | Đo staged, rename, rename cộng sửa ẩn ở đường khác, add -N và rm --cached. A2 đo sửa ẩn cộng untracked và đọc lại bản sao. So T:631–639 với T:661–689,940,948–962. **CHỜ ĐIỀU PHỐI ĐO** sửa ẩn cùng tên bản staged, tên đích rename, xung đột và bản staged khác cả HEAD lẫn đĩa. |
| 6. Nội dung, quyền, vắng trên đĩa | `r2238a` kiểm hai cờ index, quyền chạy, tệp vắng và sửa thường. `do-bo-tri.py` đo CRLF tương đương. G2 loại mã ` D` ở phía index mới. **CHỜ ĐIỀU PHỐI ĐO** symlink, tệp bị thay bằng thư mục, bộ lọc clean hoặc thuộc tính khác giữa HEAD và index, và gitlink mà cấu hình status cũ bỏ qua. |
| 7. Lỗi, biên nhận và chạy khô | T:64–67,88–92,629–639,779–805,940–962,1127–1149. `r1997a` và `r1997c` đều 0, xác nhận cơ chế B của `hong` và biên nhận khi dừng sau mục trước. **CHỜ ĐIỀU PHỐI ĐO** lỗi từng lệnh G2, lỗi tạo/dọn tạm, lỗi stat G1, ở mục đầu và sau mục đã đổi tên/xoá. |
| 8. Đăng ký kiểm thử, phạm vi vá và cổng | A1 DAT, A2 9/9, sáu đột biến mới GIET. So nguyên phần tử ba bảng B/T, thứ tự cũ giữ nguyên. Điểm thay kỳ vọng duy nhất ở ca cũ là `m18b`. A3 dành cho sau approve. |

## BẢNG ĐO

Môi trường Linux x86_64, Git 2.43.0, Python 3.13.18. Reviewer độc lập `openai_codex`, họ GPT, phiên Codex với shell cục bộ, bàn giao tệp trong sandbox. `TMPDIR=$PWD/tmp` được xuất tại gốc sandbox trước các lệnh đo. A1 dùng `env -i` theo nguyên bản, nên `mktemp` của A1 dùng thư mục tạm hệ thống. Dữ liệu tạm ở sandbox dưới 3 MiB. Ba cây sạch khi kiểm bằng `git --no-optional-locks status --porcelain`.

| Phép đo | Kết quả |
| --- | --- |
| Định danh đặc tả | `git rev-parse HEAD` của cay-kho đúng `reviewed_sha`, cây `3261494f5eb2456966dc7e4dc80715d1f799ff34`. SHA-256 tệp và blob tại commit đều trùng `spec_sha256`. |
| B và T | B `5e15b3dfee25639cad6f24bd95244453ed10f644`, cây `cf73fa79d644769f271981d1cf9db4f81bc8f0b8`. T `4aff9a0ea268b99f972a83f4d603c4e6f4d0c848`, cây `1f34a868ca26a85ea074b605d276934e526b9140`. `ls-tree` xác nhận cả bốn blob và mode 100644 đúng bảng r3. |
| A1, tự chạy | `bash a1.sh <cay-T> <B> <T> <bản vá>` với đường dẫn tuyệt đối. Mã 0, `A1 DAT 1f34a868ca26a85ea074b605d276934e526b9140`. SHA-256 vá `3b5e4d3ad1dfaefa2116dab87078a574bb58310f0f5f583fc54e3f2d10bfa0bc`. |
| A2, tự chạy song song trong cay-T | `python3 -B ops/don_rac_test.py --mot-ca <ca>`. Mỗi ca mã 0 gồm `r2238a_thay_doi_git_khong_bao`, `m12d_clone_con_worktree_lien_ket`, `m14_sao_luu_phuc_hoi_du`, `m14c_doc_lai_lech_thi_giu`, `m18a_doi_ten_cho_va_chay_kho`, `m18b_loi_doi_ten_va_khoi_phuc`, `m18d_sua_luc_cho_do_lai_d8`, `m18e_xoa_sau_cho_va_sao_luu_90_ngay`, `r1997a_gap_thu_muc_hong_thi_chi_doi_ten`. |
| Ca hồi quy trên B, tự chạy | Cùng ca mới với `DON_RAC_MA` trỏ tuyệt đối đến `cay-B/ops/don_rac.py`. Harness mã 3, in `DO:r2238a_thay_doi_git_khong_bao:rc=4 mong 0:`. Mã 4 là của tiến trình dọn, khớp log giao. |
| Đột biến A2, tự chạy | Từ cay-T, `python3 -B <sandbox>/do-san/db96.py '^r2238_' '^$' 1 0`, mã 0, `6 / 6`. Sáu mục được phân `GIET` bởi harness, yêu cầu ca gốc xanh và ca đột biến đỏ đúng dấu chốt. |
| So bảng B/T | Nhập module bằng `python3 -B`, so tên và thứ tự `CA`, nguyên tuple đã mở rộng của `DOT_BIEN` và `TU_KIEM`. CA 120 → 121, DOT_BIEN 342 → 348, TU_KIEM 15 → 15. Giữ trọn mục và thứ tự cũ. |
| Ruff, whitespace và kích thước | `python3 -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py` mã 0, `All checks passed!`. `git diff --check B T` mã 0. `git diff --numstat B T` cho +21/−0 và +48/−1, đúng hai tệp. |
| Tác động sang mục khác | `python3 -B cay-kho/ops/specs/wp2238/do-muc-khac.py <T>/ops <B hoặc T>/ops/don_rac.py`, mã 0/0, tự chạy bằng đường dẫn tuyệt đối. Xem bảng đối chiếu và giới hạn dưới đây. |
| Các bố trí G2 | `python3 -B cay-kho/ops/specs/wp2238/do-bo-tri.py <T>/ops <sandbox>/tmp`, mã 0, 12/12 `DUNG` và 12/12 `git khong doi`. Lời gọi thử `--help` với script không có bộ phân tích đối số trả 1 khi import. Lần chạy đúng đối số mới là phép đo. Số 3,4 giây/20.705 tệp lấy từ đặc tả. |
| Biên nhận | Tự chạy thêm ca sẵn có `r1997c_dung_giua_chung_van_co_bien_nhan` tại T, mã 0. Ca đi qua cơ chế dừng chung đã có từ B. |
| Log giao và A3 | `ca.log` chứa đúng 121 ID của bảng T, cả 121 mã 0. `dot-bien.log` có sáu mảnh 58/58, tổng 348/348 và 15/15 tự kiểm. Đây là log giao. A3 tự chạy, `scripts/tl.py --selftest`, và CI Linux exact SHA là `not_run` ở lượt này theo ADR-0072 và mốc A3. |

Kích thước dưới cả trần mới và trần dự phòng của ADR-0053. OID khai có tệp ADR (mã 0), parent chưa có (128), có trong first-parent của `origin/master` cục bộ (0), clone không shallow. Phép đo độ mới của ref thuộc bước fetch, ngoài phiên offline này.

## CHỐT WINDOWS

1. M3 bước 1 không khớp. Lane được xét là bản vá Python có hiệu lực dọn xoá, ngoài làn lưu trữ M8.
2. M3 bước 2 khớp `windows: required` trong đặc tả và dòng mới chứa `os.name` ở ca kiểm. Dừng ở bước 2 với **required**. ADR-0062 N1 áp mặc định ADR-0060.
3. M3(a) **MIỄN cấp kế hoạch, not_run**. Thiếu hai lượt B/T cùng máy Windows và danh sách ID. Do đó (b) tập ID đỏ T có nằm trong B và (c) chủ kho quyết ca đỏ trong write set đều chưa đánh giá được. Windows chưa có kết quả xanh.
4. CI Windows, full mutant audit theo M9 (Python trong `ops/`) và CI hậu merge cũng **MIỄN cấp kế hoạch, not_run** theo hồ sơ. Lời miễn exact SHA của ứng viên thực thuộc cổng sau. Sáu đột biến ở A2 và log giao 348/348 có phạm vi riêng.

## NGOÀI RANH GIỚI

- Giữ nguồn và kho mượn khi giữ nguồn, cùng phép thử đổi tên, thuộc #2239. Việc mất commit chỉ trong reflog của clone độc lập đủ hạn có ở B và T. Phần r3 khai sai về Git dir tách riêng thuộc F01.
- Chuyển #2133 cho các đường bỏ sót chung của B/T khi không có lời khai ngược. Gồm nội dung bị Git quy về cùng giá trị, đường sparse không được Git nêu, nội dung ẩn cùng tên đã hiện, bản staged riêng không nằm trong cây khôi phục, gitlink mà G2 thấy ở cả hai vế còn status cũ có thể bỏ qua theo cấu hình, và Git dir kho con nằm ngoài dấu `modules` đang hỏi.
- Tên worktree có ký tự tách dòng, phần dự phòng bản sao lưu dở và lỗi đầu ra biên nhận có từ đường B. Cả hai dùng `splitlines()` khi đọc danh sách worktree và có thể không ghi được nếu đích biên nhận lỗi. Các trường hợp chung thực hiện theo ranh giới đã giao.

## GHI NHẬN

| Câu/mục | Đối chiếu |
| --- | --- |
| Hợp đồng r3:58 | T:37,725–738,779–790,902–947. Điều kiện thực tế là tên chờ hợp lệ, mốc 15 ngày cộng 1 giây, vượt chốt ở B gồm `chot_them`. G1/G2 ở trước đổi tên/xoá và trước tạo bản sao. Ở cùng trạng thái đi vào chốt, nhánh điều khiển mới là giữ hoặc dừng, nếu qua thì tiếp đường cũ. |
| Hợp đồng r3:60–68, bảng quyết định | `--shared` cho B xoá A, giữ M `D8.neo`, xoá Z. Với Git dir dưới A, B xoá A, báo M `khong_do_duoc/D8.cho_xoa`, xoá Z. Với clone đứng riêng, B xoá cả ba. T giữ A `D8.kho_long` và xoá M/Z trong cả ba. Tồn tại thư mục khớp bảng. Script không trực tiếp đo object/ref hay nội dung sao lưu. Mất dữ liệu ở hàng Git dir là F01. |
| G1 r3:70, giới hạn r3:87–88 | T:88–92,944–947 ưu tiên Git dir riêng do Git phân giải, rồi `p/.git`. `Path.exists()` chấp nhận cả file thường, thư mục rỗng và link đích còn. Link gãy không giữ. Kho con đặt Git dir ngoài `modules` không được chốt này phát hiện, marker cũ còn có thể giữ. |
| G2 r3:71 và giới hạn r3:83–85 | T:626–639 đọc HEAD vào chỉ mục tạm rồi chạy hai status cùng cờ `--porcelain -z --no-renames --untracked-files=no --ignore-submodules=none`. So tên byte, không so mã chi tiết của cùng tên. Loại đúng ` D` ở phía mới. Hai vế dùng quy tắc Git về file mode, clean/EOL và sparse. Gitlink có thể bị B bỏ qua trong status thường dù hai vế G2 đã nêu. Cấu hình/thuộc tính làm nội dung ở đĩa chuẩn hoá khác blob HEAD có thể giữ oan. |
| Phép đo và đường ghi r3:73,86 | Băm tên và byte file dưới Git dir trả về, không đo mtime, Git dir chung của worktree hay nơi khác. G2 tự ghi và dọn chỉ mục tạm. Cờ `--no-optional-locks` tắt lần ghi refresh tuỳ chọn lên chỉ mục thật của status, không cô lập subprocess, kho đối tượng Git hoặc LFS. Đọc index split có thể cập nhật mtime, `core.splitIndex=true` có thể ghi/dọn backing index, partial clone có thể ghi object khi lấy theo nhu cầu, clean LFS có thể ghi cache. T:4–5 còn câu tổng quát về chạy khô chỉ ghi biên nhận/gương. Phạm vi đúng cho người vận hành `may` là không đổi tên, không sao lưu hay xoá qua đường chính, đồng thời vẫn có tác động Git đã khai ở r3:86. |
| Sau G2 r3:75,77 | T:944–952 giữ với mã riêng, trước cả nhánh khô lẫn nhánh làm thật. Không tạo bản sao cho mục giữ. Tên chờ còn và các chốt được xét lại lượt sau. G1 giữ thì G2 không chạy. |
| Lỗi G1 và G2, r3:75 | G1 `rev-parse` trả mã khác 0 hoặc kết quả không là thư mục thì hàm chọn dự phòng. Lỗi gọi tiến trình hoặc stat có thể ném ngoại lệ, còn một số lỗi path được `exists()` coi là vắng theo Python. Ở G2 cả `read-tree`, status mới và status thật trả mã khác 0 đều ném `Dung(3)`. Lỗi khởi chạy Git, dựng/dọn thư mục tạm, chuẩn bị môi trường hoặc lỗi Python đi ra ngoài nhánh bắt tại mục chưa chờ và ngoài try bắt lỗi sao lưu/xoá. Dọn tạm có thể thay lỗi Git đang truyền lên. Parser dùng byte theo NUL và giải mã lỗi bằng `replace`. |
| Biên nhận khi dừng | T:1127–1139 bắt `Exception` ở `may` và trả 3 cho lỗi mới. Có ít nhất một mục thì ghi `dung` và biên nhận trước chẩn đoán, miễn đích ghi được. Mục đã đổi tên/xoá trước đó đã ghi trạng thái ở T:964 hoặc T:1007. Nếu chưa có mục nào thì nhánh này không ghi. `KeyboardInterrupt` và kết thúc cưỡng bức không qua catch, lỗi chính bước ghi biên nhận có thể thoát ra như B. Không thấy đường mới làm mất biên nhận mà B ghi được. |
| Hai đường dẫn r3:79,84 và L1 | G2 chỉ giữ theo đường dẫn mới thấy và vắng trong status chỉ mục thật. T:661–689,940,948–964 giải thích vì sao B dùng status để vào nhánh sao lưu, ghi `loi` nếu dựng lại lệch, hoặc có thể xoá không sao lưu nếu status rỗng. Trường hợp cờ che sạch phải là ứng viên đã đủ các điều kiện xoá. |
| L2 và ca mới | B:924–944 có status và `chot_them`, thiếu phép kiểm `modules`. Commit riêng dưới Git dir bên trong clone có thể mất dù đã deinit. G1 và các ca `r2238a`, `m18b` đo đúng giữ clone/worktree. Với worktree hoặc Git dir bên ngoài, dữ liệu nào bị xoá còn phụ thuộc vị trí thực của kho. |

**Hậu quả ngoài ứng viên còn thiếu trong lời khai.** Ranh giới r3:94 loại ảnh hưởng sang mục khác, kể cả mất dữ liệu ở cách dùng Git chuẩn. Bảng r3 mới đo M đã mang tên chờ nên B có thể trả tại mục rồi tiếp tục tới Z. Nếu M dùng Git dir tách riêng dưới A và **chưa** mang tên chờ, B xoá A có thể làm `rev-parse HEAD` của M lỗi rồi bật `hong` hoặc dừng với `--packet`. T giữ A, M đọc được và T có thể tiến tới xoá Z độc lập đủ hạn, cùng commit duy nhất trong reflog của Z, hoặc xoá bản sao cũ duy nhất sau đó. Cơ chế nằm ở T:779–807,903–906,930–947,1010–1057. **CHỜ ĐIỀU PHỐI ĐO** biến thể này với Z có commit riêng đã rời HEAD và bản sao duy nhất quá 90 ngày. Đây là hậu quả nặng cần đưa ra khi duyệt băm kể cả khi ranh giới loại nó khỏi cổng chặn (1). Finding F01 dựa vào câu sai được chứng minh tại điều (3).

**Thẩm quyền.** Thay đổi quyết định dọn xoá ở D8 của ADR-0070 thuộc E4 theo hồ sơ, không đổi quyền E5. Chủ kho duyệt băm, cấp lease và duyệt merge neo SHA theo ADR-0067. Kết luận này áp cho đặc tả r3 và T mẫu, với miễn cấp kế hoạch do hồ sơ giao. `so-xet-lai-3.yaml` neo đúng lớp, lượt và SHA/băm r2, ghi quyết định thay giải thích bằng phép đo. `can_cu.url` trong tệp là đường dẫn tương đối, chưa đáp ứng URL tuyệt đối của Q6. Hồ sơ offline cũng chưa có readback comment Issue và mốc tạo/sửa/bác, nên chưa xác nhận neo Q6 hợp lệ.

Bản ghi `verdict_lop.v1` được kiểm cùng tiền nhiệm lượt 2 và hai bản xuất được so byte tại sandbox.

KET_LUAN: changes_requested
