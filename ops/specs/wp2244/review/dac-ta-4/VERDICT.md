verdict: approve
reviewed_sha: 258afd8c6f1b3fe06fa673bfc6e22e5ccf8dd253
spec_sha256: b2ada46a22a1ba4c3d1f5db0fbfcc9af7a0d9ee939c4b1267c9b9a05b9fcc992

packet: wp2244 · dac_ta · lượt 4
reviewer: Codex (GPT-6), OpenAI, API với shell cục bộ
B: b890a24b26be7a3602904ea2f1eb4107c1aed50e
T_mau: 3cafc7794931b89b1b53cff5715960132a3f9027
tree_T_mau: cac001b7fe60dae61378c822b4c975dbfed80b5f

Đã xác minh HEAD, SHA-256 của đặc tả trên đĩa và SHA-256 của blob qua commit. Ba giá trị khớp lời gọi.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Lượt 3 duyệt và không có finding mở. `doi_chieu` là danh sách rỗng. Diff r3 → r4 bỏ G3, bỏ một tệp khỏi write set, cập nhật neo bản vá, A1, các số đo kích thước và khai hệ quả CI. Hai phần diff còn lại của patch r3 bằng từng byte với patch r4. A1 tái tạo đúng hai blob và toàn cây T. Bảng CI và công cụ gốc giữ nguyên blob ở B và T. Bản ghi `so-thu-hep-r4.yaml` ghi phép đo lease, hạn và việc chuyển đăng ký sang phần 2.

Đã đọc blob đặc tả r3 tại `12758a8456e0b411d050fb1365fc30b7dd231c99`; SHA-256 khớp verdict r3. Cây mẫu r3 `3ca992be4aef23d8a78b7714650bba0300042807` có đúng hai mode/blob `100644 73610b709d9c3cac710c7161717761fc59b5ad1b` và `100644 7c3ea1cbf88fd5c3d9c209820cc728046428645b` của T r4. Registry r3 là `c55c7a41712af25e5b99922fbfe395a3808509e0`; ở B và T r4 cùng là `4571135e100e840d6424f5bc32faefcfdea8e910`. Cả ba cây giữ `ops/don_rac.py` ở blob `2583802d1ca5891f94890b302071bc61483c93ee`. Phần 2 ghi nhận việc đăng ký kế nhiệm. Đây là revision thứ tư theo ADR-0069 Q3.1, lượt Codex thứ nhất quan sát được ở r4, không có revision thứ năm.

## FINDING

**0 P0, 0 P1, 0 P2, 2 P3.** Hai điểm P3 thu hẹp câu chữ về CI và một fixture. Các cổng A1/A2 đã đo đạt và bất biến G1 giữ trên luồng CLI đã rà.

### F01 · P3 · pham-vi-chon-bo-ci · Ranh giới (3)

Câu ở đặc tả dòng 145 “một PR chỉ sửa `ops/don_rac_may_boc.py` không kéo bộ `ops/don_rac_test.py` chạy trong CI” cần nêu điều kiện chọn theo diff. Registry 969, 983–1002 không liệt kê wrapper, nhưng vẫn bật bộ khi diff không đọc được hoặc rỗng. Registry 1010–1012 chủ động chọn đường đó cho PR có đích khác `master`. Đã đo trực tiếp: cùng diff chỉ có wrapper, PR vào `master` cho `False`, PR vào nhánh khác cho `True`; truyền `None` hay tập rỗng cũng cho `True`. Vì vậy dùng một PR nhánh phụ làm đối chứng cho việc đã đăng ký sẽ cho kết luận nhầm. Với diff thật của r4, bộ được chọn vì có chính tệp test, đúng câu thứ hai.

Câu đúng: “Với PR vào `master` và diff đọc được chỉ gồm `ops/don_rac_may_boc.py`, registry bỏ qua `ops/don_rac_test.py`. PR vào nhánh khác, hoặc khi không có diff dùng được, registry chọn đủ bộ. PR của packet chọn bộ vì diff có `ops/don_rac_test.py`.” Giữ việc đăng ký trong phần 2. Phép đóng lớp là so cả bốn kết quả chọn bộ với câu công bố.

### F02 · P3 · nghiem-thu-khong-phu-tung-chot · Ranh giới (3), (4)

Đặc tả dòng 130 nói “Gọi thẳng hàm đã bọc với một clone ngoài gốc”. Ca chỉ tạo thư mục rỗng `ngoai/x`, gán loại `"clone"` ở lời gọi và thay handler gốc bằng hàm đếm (test 2936–2940). Ca chứng minh quyết định tại đầu handler, cả mã biên nhận lẫn việc handler gốc không được gọi. Ca không cần Git đọc một clone thật để cho kết quả đó. Đây là chênh lệch mô tả fixture, không làm mất phép kiểm chốt đường dẫn đã nêu.

Câu đúng: “Gọi thẳng handler với một thư mục ngoài gốc, truyền loại `clone`: ghi `giu/may.lien_ket` và không gọi handler gốc.” Nếu cần giữ câu hiện tại, dựng clone tại đường ngoài gốc và giữ hai khẳng định hiện có. Đã rà toàn bảng năm ca bên dưới.

### G1 · Ngoại lệ và tác động trên đĩa

| Tuyến | Kết quả qua đọc mã |
|---|---|
| Lịch, clone/worktree chưa có dấu chờ, `Dung`, `OSError` hoặc `UnicodeError` thoát khỏi handler | T wrapper 186–215 đặt `a.hong` rồi ném, kể cả lỗi tiền kiểm. Core 780–789 ghi `D8.doc_loi` và bật `hong`. Mục có dấu đủ hạn và thư mục thường bị giữ trước handler (771–779). Clone/worktree chưa chờ còn có thể đổi tên, core 693–701 và 928–943. Nhánh gỡ tắt phần sót bị `a.hong` chặn ở wrapper 203–214, sau chốt gốc thật và nguồn chung. `hong` làm lượt dừng trước gỡ gói cũ, xoá nhánh và prune (788–791, 989–1036). |
| Dấu chờ hỏng/chưa đủ hạn và ứng viên thấy symlink ngay khi liệt kê | Core 749–770 ghi giữ/không đo được. Mục chờ đủ hạn với `cay_git_dung` trả sai chỉ ghi `D8.cho_xoa` (886–889). Các nhánh đó không tự phát tín hiệu ngoại lệ từ wrapper. Phần sót mang dấu chờ hoặc thuộc worktree chịu chốt tương ứng trước hoặc trong handler. |
| Mục chờ đủ hạn hoặc thư mục thường, lịch và `--packet` | Nếu tới handler và có lỗi ném lại, lời gọi ở core 774/779 nằm ngoài khối bắt của vòng Git. `main` kết thúc lượt, ghi biên nhận dừng nếu đã có mục (1095–1119). |
| Clone/worktree chưa chờ, `--packet`; hoặc loại ngoại lệ khác | `--packet` ném ngay tại core 783–785. Lỗi ngoài ba loại không được vòng ứng viên giữ lại; `main` dừng với `Exception` và lỗi ngoài `Exception` cũng thoát ngăn xếp. |
| Chạy khô và lỗi đã xử tại chỗ | Chạy khô không gỡ ứng viên. Lỗi đọc dấu/Issue, lỗi sao lưu/đổi tên/gỡ bị bắt ở core 934–985, hoặc `OSError` bị bắt tại nhánh phần sót 207–211, có thể ghi mục rồi trả. G1 bắt đầu tại lỗi **ném lại**; tiền kiểm trước vòng, lỗi đã ghi rồi trả và thao tác trước điểm ném nằm ngoài điều kiện ấy. |

Trước ngoại lệ đầu tiên hai bản đi qua cùng đường gỡ. Nếu M bắt lỗi trong handler gốc rồi đi tiếp, T dừng sớm hoặc gác mọi đường gỡ. Nếu M ném từ tiền kiểm hay mục chờ, core dừng hoặc đi tiếp ở tuyến Git chưa chờ, với T có thêm chốt phần sót. Rà các loại ứng viên và đường gỡ chưa thấy T xoá thư mục hay byte mà M giữ. Có thể khác đường dẫn do đổi tên. Bố trí có tag riêng đã đo không có clone đủ điều kiện đặt **sau** mục chờ gây dừng ở M, xem BẢNG SĂN.

### G2 · Từng phép đo

| Ca và dòng đặc tả | Đối chiếu |
|---|---|
| a · 129 | Test 2907–2922 dựng cả `--shared` và `--separate-git-dir`, đòi hai nguồn còn ở đường cũ và đúng mã giữ. Clone riêng phải mất đường cũ, có đúng một cây đích với bản đồ đường dẫn tệp và byte ban đầu; fixture chứa tệp thật. |
| b · 130 | Test 1609–1625, 2929–2942 ép mã 3; kiểm clone đủ hạn, thư mục thường và phần sót có `.git`, kể cả byte mẫu của phần sót. Handler ngoài gốc đo biên nhận và số gọi gốc bằng bộ ghi riêng, với fixture như F02. Vòng thiếu tên gồm 11 tên cộng `Dung`, trùng 12 tên ở wrapper 52. |
| c · 131 | Test 2954–2964 đo đúng một GET, URL, tên header từ `header_items()` và thân rỗng, POST/PATCH không tăng số gọi, và ngoại lệ mã 3 có cả hai lý do. Test 2965–2975 đếm lượt dựng gương và giá trị trả trên đủ ba bố trí. |
| d · 132 | Test 2983–3014 dựng 11 clone. `k.muc` (311–312) lấy mọi mục của đường dẫn và loại. Hai danh sách cặp `(trang_thai, ma)` bằng nhau tại 3013–3014, và danh sách trạng thái phải có đúng một giá trị kỳ vọng. Hai mã 3 là mã **toàn lượt**, ép tại 3008–3009 qua 307–309. Dòng 3011 kiểm commit còn trong gương và tập ref chứa commit rỗng. |
| e · 133 | Test 3023–3061 kiểm hai đường clone mất, byte tar của cả hai, áp patch thật rồi so byte tệp theo dõi, trạng thái/tệp báo lệch và bản đồ byte kỳ vọng sau can thiệp thay riêng giá trị index, phần sót qua khô/thật, cùng tệp mẫu khi rename ném lỗi. Các ảnh chụp có nội dung tệp và không có đường trả xanh mà bỏ phép so trên Linux. |

## BẢNG LỚP

| class_slug | Finding lượt 4 | Trạng thái | Kế thừa + r1 + r2 + r3 + r4 (Q4) | Phạm vi quét và phép đóng |
|---|---|---|---|---|
| `pham-vi-chot-giu-thu-muc` | — | Đóng từ r2 | 2 + 1 + 0 + 0 + 0 = 3 | Các tuyến G1, tác vụ sau vòng và gỡ tắt. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | — | Đóng từ r3 | 2 + 1 + 1 + 0 + 0 = 4 | Ba bố trí M/T và phân tuyến handler, ngoại lệ, mã thoát. |
| `nghiem-thu-khong-phu-tung-chot` | F02 | Mở P3 | 2 + 1 + 1 + 0 + 0 = 4 | Rà a–e, ma trận bảng, đột biến; khớp lời khai fixture với bố trí thật. |
| `xoa-tac-dong-dich-lien-ket` | — | Đã quét | 2 | Symlink, gốc thật, đường worktree, callback Windows. |
| `kho-muon-doi-tuong-khong-duoc-giu` | — | Đã quét | 2 | Alternates, gitfile, ảnh hưởng của các gốc được truyền. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Đã quét | 2 | Tar và patch, chốt gói lệch, đường phần sót. |
| `chay-kho-khong-co-bien-ghi-ro` | — | Đã quét | 2 | Biên nhận từng mục và biên nhận khi dừng. |
| `neo-commit-bi-xoa-cung-clone` | — | Đã quét | 2 | HEAD, ref, tag, blob, mồ côi, chốt trước gỡ. |
| `pham-vi-tham-quyen-xoa` | — | Đã quét | 2 | E4/E5, lease, duyệt băm, duyệt SHA và chuyển lịch. |
| `pham-vi-chon-bo-ci` | F01 | Mở P3 | 0 | So chọn theo diff, fail-closed và đích PR; mở từ câu mới ở r4. |

Lịch sử r1/r2/r3 và sổ kế thừa cho số đếm nêu trên. ADR-0069 Q4 chỉ đếm một lần xuất hiện khi verdict khác `approve` và có finding của lớp, nên hai P3 trong lượt này không tăng số đếm. Lượt 3 đã đóng toàn bộ hai finding còn lại từ lượt 2. Không có hai chuyển tiếp liên tiếp dưới 50% và không có lớp ở lần thứ năm. Hai P3 vẫn phải đóng có bằng chứng hoặc có miễn đúng thẩm quyền trước merge theo M1.

## BẢNG SĂN

| Hướng | Bằng chứng | Chưa đo |
|---|---|---|
| 1. Phạm vi, băm, mode và cây | Diff r3/r4, băm hai patch, so nguyên byte hai phần patch và hai cặp mode/blob từ các commit mẫu. A1 tái lập cả cây. | — |
| 2. Đường gỡ sau lỗi khác nhau | `clone_hong` cho M 0/T 3 và T giữ d0, t0, phần sót. a0 đã gỡ trước lỗi; c1 đổi tên ở cả hai. `dung_som` cho M 3/T 3 và giữ mục chờ có tag riêng cùng phần sót. | **CHỜ ĐIỀU PHỐI ĐO** · Đặt clone đủ điều kiện sau mục chờ có tag riêng, ghi đường và byte khi M dừng và T có thể đổi tên. Thử phần sót là worktree hoặc mang dấu chờ. |
| 3. Vị trí và loại ngoại lệ | `thuong_hong` cho M 0/T 3; T dừng trước c1 và phần sót, không có mục biên nhận. Rà core 763–791, 946–985 và 1095–1119, wrapper 186–215, và ca nền r1997a qua hai chế độ. | **CHỜ ĐIỀU PHỐI ĐO** · Ném `UnicodeError` ở clone/worktree chưa chờ trong lịch và `--packet`; ném lỗi ở lần quét nguồn đầu và ở mục chờ sau khi đã có biên nhận. |
| 4. Nguồn dùng chung và dữ liệu sau đổi tên | Ca a có đối chứng clone riêng và hai nguồn phải giữ, so bản đồ byte; đột biến bỏ chốt nguồn, alternates hoặc gitfile bị giết. | **CHỜ ĐIỀU PHỐI ĐO** · Kho mượn ngoài tập gốc quét, đọc đối tượng sau lượt (#2133). |
| 5. Gốc thật và tương thích phép nạp | Ca b đo lời gọi thẳng handler ngoài gốc và 12 trường hợp thiếu tên. Khi dùng M, ca đỏ đúng vì lượt dọn trả 0. | **CHỜ ĐIỀU PHỐI ĐO** · Symlink và junction qua bộ liệt kê thật, kèm worktree hợp lệ ở ngoài gốc clone. |
| 6. REST và thử lại gương | Ca c đo yêu cầu giả và hai lý do lỗi, từ chối POST/PATCH, cùng số đếm thử lại; các đột biến liên quan bị giết. | — |
| 7. Biên nhận chạy khô và neo Git | Ca d so 11 cặp, hai rc và đối tượng mồ côi, có đột biến riêng về neo, tag và tuổi. | — |
| 8. Khôi phục, giữ byte và gỡ dở | Ca e đo tar, git apply, dữ liệu giữ, phần sót khô/thật và lỗi rename. Core 848–870 và wrapper 27–55 có hai cơ chế khác nhau cho cờ chỉ đọc. | **CHỜ ĐIỀU PHỐI ĐO** · Hành vi Windows với đường dài, cờ chỉ đọc và phần sót gỡ dở, khi đo lại sau miễn hiện tại. |
| 9. Độ đầy đủ các bảng và chọn CI | Nạp `CA`, `DOT_BIEN`, `TU_KIEM` ở B/T. Registry ngang blob B/T, `loi_phu_thuoc() == []` tại T; so riêng thay wrapper, thay bộ test và các chế độ fallback. | Run CI trên ứng viên thật chờ A3. |

`do-m-t.py` và `do-m-t.log` trong bundle giữ nguyên từ r3; chúng có đúng ba bố trí trong đặc tả. Lời gọi nói các bố trí từng đánh dấu chờ đã được đo tại đó, nhưng log không chứa các biến thể r3 còn yêu cầu như clone sau mục tag riêng, `UnicodeError` trong `--packet`, hay kho mượn ngoài gốc. Bảng trên ghi riêng phần tái lập được từ hiện vật và phần còn chờ theo phân công.

## BẢNG ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0. `TMPDIR="$PWD/tmp"` được đặt cho các phép đo; A1 tự làm sạch môi trường con bằng `env -i` nên `mktemp` của chính script dùng mặc định hệ thống. A1 dùng clone chia sẻ object. Thư mục tạm của ca được quan sát ở 26 MiB khi đang đo và 44 KiB khi xong.

| Kiểm | Lệnh/đầu vào | Kết quả |
|---|---|---|
| A1 | `bash a1.sh <cay-T tuyệt đối> <B> <T> <patch tuyệt đối>` | **passed**, rc 0, `A1 DAT cac001b7fe60dae61378c822b4c975dbfed80b5f`, khớp `do-san/a1.log`. |
| A2 · delta | `diff -u --label M --label T <M> <T>/ops/don_rac_may_boc.py` | Diff có nội dung; cả tệp delta và khối diff nhúng ở dòng 51–109 khớp từng byte. SHA-256 M là `548c62e8365bb517e0205ef739d535c9bd87755338a4cbd7c99553ab1e991f51`. |
| A2 · M với T | `python3 -B cay-kho/ops/specs/wp2244/do-m-t.py <cay-T>/ops <M>` | **passed**, rc 0, stdout khớp log đóng băng cho cả sáu dòng, stderr rỗng. |
| A2 · ca tập trung | `python3 -B ops/don_rac_test.py --mot-ca <ID>` tại T, song song | **passed**, a=0, b=0, c=0, d=0, e=0 và `r1997a_gap_thu_muc_hong_thi_chi_doi_ten`=0. |
| A2 · ca b với M | Cùng lệnh, đặt `DON_RAC_BOC=<M>` | **failed theo kỳ vọng**, rc 3 với `rc=0 mong 3`, khớp log giao. |
| A2 · đột biến mới | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại T | **passed**, rc 0, 20/20 `GIET` theo helper, không in mục xấu. |
| A2 · kiểm rẻ | `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` tại T; `git diff --check B T` | **passed**, rc 0 cả hai; Ruff in `All checks passed!`. |
| Bảng B → T | Nạp và so ID/nội dung mục; với `CA` so AST của từng hàm đăng ký | **passed**, `CA` 120→125, `DOT_BIEN` 342→362, `TU_KIEM` 15→15, không mất hay đổi mục cũ. |
| Registry | Gọi `loi_phu_thuoc`, `chon_bo`, `doc_diff_chon` tại T | rc 0, danh sách lỗi rỗng. Wrapper riêng bỏ qua khi chọn theo diff, cả hai tệp hoặc chỉ test thì chạy. PR nhánh khác, diff rỗng hoặc không đọc được thì chạy. |
| A3 · số liệu có sẵn | `do-san/ca.log` và `do-san/dot-bien.log` | 125 ID duy nhất đúng tập T, tất cả rc 0. Sáu mảnh 61+61+60+60+60+60 = 362/362; tự kiểm 15/15. Số liệu do điều phối giao. |
| A3 · chạy trọn, tự kiểm `tl.py` và CI Linux | Cổng sau approve theo ADR-0072, trên SHA ứng viên thật | **not_run**, A3 còn chờ. |

Kích thước tự đo: wrapper +228/−0, test +221/−4, tổng +449/−4 trên 2 tệp. Patch r3 +450/−5 trên 3 tệp. Classifier `_tinh_lop_tu_write_set` trả `sensitive`; trần ADR-0053 là 6 tệp/450 dòng thêm. Hai neo ADR-0053/0055 có tệp tại commit land, vắng ở cha thứ nhất (rc 0/128), hiện diện trên first-parent của `origin/master` trong bundle và của B. Clone không shallow; độ mới từ xa của ref không được đo trong phiên offline. B muộn hơn phải còn đúng blob công cụ như đặc tả dòng 33; A1 trực tiếp so hai đường thuộc write set và toàn cây.

## CHỐT WINDOWS

1. M3 bước 1 không khớp. Nội dung đóng băng là mã và ca kiểm.
2. M3 bước 2 khớp. Diff Python thêm các dòng chứa `os.name`, `pathlib` và `encoding=`, và đặc tả khai `windows: required`. **Chốt `required` ở bước 2.**
3. M3(a) cặp B/T, M3(b) so tập ID đỏ, M3(c) xử ca đỏ trong write set và CI Windows **not_run · MIỄN** theo kế hoạch đã được chủ kho miễn. M9 phân loại `full_mutant_audit` **required** do diff Python trong `ops/`; lượt audit và CI hậu merge cũng có miễn cấp kế hoạch như đặc tả dòng 35. Miễn của ứng viên thật cần neo đúng SHA, bước và cổng tương ứng theo M3/M9/M11. Hồ sơ này chưa có readback về neo miễn của ứng viên thật.

## NGOÀI RANH GIỚI

- Theo #2133, M và T đều quét nguồn dùng chung trong các gốc truyền vào, một lần. Kho mượn ngoài gốc và quan hệ dùng chung thay đổi trong lượt có thể thoát quét. Quét hoặc phân giải nguồn có thể ném lỗi. Hai bản cũng đều dùng `os.chmod` trong callback gỡ tệp chỉ đọc. Hành vi với hardlink, junction, đường dài và tệp mở thuộc số đo Windows đang được miễn.
- Cả hai dùng tiền tố `.dang-xoa-` làm dấu phần sót khi đến nhánh gỡ tắt. Dấu này tự nó không xác nhận bản sao lưu. Lỗi được ghi rồi trả có thể để lượt xử mục sau, kể cả khi gỡ dở.

## GHI NHẬN

- Một lượt lịch bình thường có thể gỡ ngay thư mục dữ liệu do người dùng đặt tên `.dang-xoa-*` dưới gốc clone. Nếu chứa bản duy nhất, hậu quả là mất dữ liệu vĩnh viễn, kể cả khi các chốt sao lưu thông thường của D8 sẽ giữ. Ranh giới chỉ xét phần thay đổi nên loại hành vi chung này ra khỏi ngưỡng chặn. `PHAN-2.md` ghi chủ kho đã đồng ý đòi bằng chứng sao lưu và đổi tên trước khi gỡ, trước khi chuyển lịch ở phần 3.
- Ở `r2244e`, fixture dòng 3025–3027 ghi bằng `write_text` với xuống dòng mặc định, còn dòng 3051–3053 so byte LF. Trên Windows native, riêng phép so byte của `moi.txt` trong tar có thể đỏ vì fixture ghi CRLF. Đây là đọc mã, thuộc phần Windows chưa chạy. Cố định byte fixture hoặc so với byte chụp lúc dựng sẽ tránh sai khác nền tảng.
- Phạm vi E4 đúng với mã gỡ thật dự kiến dùng ở phần 3; không có sửa thẩm quyền E5. Việc duyệt băm, cấp lease wp2244 và duyệt merge neo SHA vẫn thuộc chủ kho. Mục sổ thu hẹp ghi quyết định điều phối và phép quét lease tại thời điểm đó, với đường dẫn tham chiếu cục bộ. Bundle không có readback của comment, trạng thái lease hiện hành hay approval trên SHA ứng viên thật. Hồ sơ cho soạn đặc tả và miễn cấp kế hoạch được ghi ở dòng 30–35. `ISSUE-2244.md` chỉ dùng làm dữ liệu nguồn.
