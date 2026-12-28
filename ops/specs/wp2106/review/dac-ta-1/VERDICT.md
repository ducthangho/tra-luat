verdict: changes_requested
reviewed_sha: 071f72ed813ae3f77f69a08a73f3a2284c1b6ef8
spec_sha256: c65092608b0d154869fa6688b986377abcd8b64b1486f35234e78e4c4fafbaa1

# wp2106 r1 · Review đặc tả lượt 1

Đã kiểm băm của tệp giao và blob tại `reviewed_sha`. B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, cây `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. T mẫu là `42cd15cf37bed184ded68d0a4c0fb970bf3ab4a4`, cây `ff35bd43eae3a53d60365007b9b1e09b7dab9c68`. A1 và mọi phép kiểm A2 đều xanh trên T. Hai finding P2 vẫn mở.

## FINDING

### F01 · P2 · `kho-muon-doi-tuong-khong-duoc-giu` · Xóa nguồn vẫn làm hỏng kho mượn trong gốc đã khai

G4 và mục kế thừa ghi nhận đã vá trọn F03 của wp2100. Các ca `shared`, `worktree-borrower` và `submodule` xác nhận đường thông thường đã được giữ. Sáu phản chứng khác chạy đầu cuối trên Linux đều có `may=0`, biên nhận `da_lam` cho nguồn, và `git log` của bên mượn từ 0 thành 128. Trong các ca có commit `chi-o-nguon`, nguồn đã đưa ref về máy chủ giả, còn bên mượn vẫn trỏ tới commit cục bộ. Bản sao lưu phần chưa commit của ứng viên không chứa đối tượng riêng đó. Trên máy chủ kho, việc mất đối tượng duy nhất có thể làm mất lịch sử đang dùng, dù biên nhận dọn báo thành công.

| Biến thể đã đo | Bố trí và điểm bỏ sót |
|---|---|
| `separate-objects` | `git clone --shared --separate-git-dir`. Kho mượn nằm trong `work/`, gitdir nằm ngoài các gốc, và `gitdir/objects` là symlink tới nguồn đủ D8. Nhánh tệp `.git` ghi cặp cho gitdir và đọc alternates nhưng bỏ cặp cho chính đích `objects` đã resolve, khác nhánh `HEAD/objects/refs` (660–706). Cùng đường mã áp cho object store đến qua `commondir` và qua `.git` là liên kết. Kho mượn vẫn nằm trong phạm vi G4. |
| `alias` | Alternates của clone mượn đi qua symlink đặt dưới `nguon/.git/` tới object store thật ở ngoài ứng viên. `dich` ghi riêng đường thật (666–669, 684–687). Xóa ứng viên làm mất symlink cần để Git đi tới object store còn nguyên. Cùng phép chuẩn hóa cũng đánh rơi thành phần đường dẫn qua symlink của gitdir, commondir và objects. |
| `part-pack` | Clone mượn có `objects/pack` trỏ vào thư mục pack của nguồn đã repack. Không có alternate, và tên `objects` vẫn là thư mục thật. Quét chỉ thấy đích của gốc objects, rồi loại cả cây con (692–696). Các liên kết ở `objects/info`, tệp `alternates`, fanout đối tượng và metadata Git như refs hay HEAD cần cùng cách phân biệt đường dẫn Git sử dụng với đích cuối của chúng. Ca đã đo là pack. |
| `worktree-admin` | `git worktree add --detach wt_cu` trên kho chính. Kho mượn lồng dưới `work/` dùng tệp `.git` chỉ tới gitdir riêng của `wt_cu`. Scanner ghi đích ở `kho_chinh/.git/worktrees/wt_cu`, còn chốt chỉ so dưới đường dẫn checkout `wt_cu`. `git worktree remove --force` xóa cả checkout lẫn gitdir quản trị, làm kho còn lại mất HEAD và index (710–712, 876–887). |
| `literal-cr` | Trên Linux, đặt tên nguồn là `nguon<CR>clone`, ghi đường dẫn thật vào một dòng alternates. Git đọc đường dẫn có CR giữa tên. `bytes.splitlines()` chia đường dẫn ra hai mảnh, từ đó không ghi cạnh nào tới nguồn thật (684–687). Đây là đường dẫn hợp lệ trên Linux. |
| `explicit-object-root` | Khai cả `--goc-clone work` lẫn `--goc-clone kho_chinh/.git/objects/goi-quet`. Kho mượn nằm ngay dưới gốc thứ hai. Gốc bị bỏ vì lồng dưới kho chính, nhưng khi duyệt kho chính lại tỉa cả `objects` (688–696). Gốc được khai rõ và không nằm sau symlink hay junction. |

**Tái hiện.** Từ sandbox, chạy các ca mang tên trên trong `tmp/san_wp2106.py` theo BẢNG SĂN. Các ca dùng Git thật, fixture remote cục bộ và gọi `may --ap-dung` trên mã T. Hậu quả trên NTFS đối với các bố trí dùng junction, hai gốc chỉ khác hoa/thường khi Windows bật phân biệt hoa/thường, và alias tên ổ/UNC cần fixture Windows. **KHÔNG ĐO ĐƯỢC** các biến thể nền tảng này trong lượt Linux. Bố trí ổ và khả năng phân biệt tên cũng ảnh hưởng cách `_duoi` và bỏ gốc nhận dạng cùng một cây.

**Vá theo lớp.** Tách kiểm kê bên mượn, đường dẫn mà Git cần để truy cập các kho của nó, và tổng các đường mà từng thao tác dọn sẽ xóa. Dùng cùng một logic cho gitdir được phát hiện bằng walk, tệp `.git`, liên kết và `commondir`. Khi resolve, giữ cả thành phần liên kết phải còn và đường thật cuối cùng. Khi xác định gốc dư, chỉ bỏ gốc sau khi chắc rằng lượt đi bộ sẽ thăm nó. So cạnh với cả checkout và gitdir riêng của worktree trước khi xóa. Đọc từng định dạng theo quy tắc của Git, hoặc trả `D8.muon` cho bố trí trong phạm vi mà công cụ chưa xác minh được. Bổ sung ca nguồn qua D8, commit riêng chỉ còn đọc được qua nguồn, rồi kiểm biên nhận và Git của bên mượn sau lượt áp dụng. Các kho thực sự nằm ngoài gốc quét, kho tạo sau kiểm kê và cấu hình chỉ qua biến môi trường đã nêu ở Giới hạn đã biết vẫn thuộc phạm vi loại trừ đã khai.

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Quét metadata làm mất biên nhận hoặc giữ oan ứng viên

- **Dừng cả lượt.** Đường dẫn chứa byte NUL trong `alternates`, tệp `.git` hoặc `commondir` đi tới `realpath` và phát sinh `ValueError`. `lay_pt` và `_chot_muon` chỉ bắt `OSError` (666–706, 715–723, 755–763). Cả ba ca đã đo cho `may=1`, không có biên nhận và không xét `z_dat` đủ D8. Hai ca đặt đầu vào hỏng dưới thư mục con và Git ở kho mượn vẫn trả 0. Một mục lỗi làm mất kết quả kiểm kê của cả lượt, trái G3, G4 và giới hạn đã khai rằng ứng viên sau nhận `khong_do_duoc/D8.muon`.
- **Giữ oan vì nhận dạng hoặc đọc sai.** Thêm một LF cuối vào tệp gitdir hoặc commondir sinh bởi Git, Git vẫn đọc được commit nhưng `doc_1` từ chối và tất cả ứng viên tới chốt đều bị giữ. Một thư mục dữ liệu tình cờ có `HEAD`, `objects`, `refs` và một tệp alternates cũng được coi là repo: Git trả 128 khi xác minh gitdir, còn scanner giữ `nguon` với `D8.muon`. Trường hợp tệp `.git` hỏng theo đúng khuôn loại trừ và alternates mở đầu bằng dấu nháy trả `khong_do_duoc` có biên nhận như đã khai. Đã xác nhận Git 2.43 vẫn đọc được alternate có nháy, nên trường hợp này là giới hạn tương thích đã công bố.
- **Ranh giới lời khai.** Lỗi OSError chỉ giữ những ứng viên tới chốt thư mục. Câu “không gỡ gì” nên nói rõ phạm vi này. `lenh_may` vẫn chạy bước nhánh cục bộ và bản sao lưu cũ sau vòng ứng viên (769–770). `os.walk(onerror=…)` báo lỗi liệt kê thư mục, còn việc phân loại một mục trong `os.walk` và phép `is_dir()` lọc gốc có thể không chuyển mọi lỗi tra cứu đến chốt. Lỗi quyền trên cây thật, mục đặc biệt chặn khi đọc, và đường dẫn Windows không thể phân giải **KHÔNG ĐO ĐƯỢC** trong lượt này.

**Tái hiện.** Chạy `nul-alt nul-gitfile nul-commondir valid-gitfile-suffix valid-commondir-suffix ordinary-signature` như BẢNG SĂN. **Vá theo lớp.** Xác minh Git directory theo định dạng Git, chấp nhận cách Git xử lý phần kết thúc của gitdir/commondir, và phân loại lỗi liệt kê, đọc, parse và phân giải thành một kết quả có đường dẫn. Đưa lỗi đó qua nhánh ghi biên nhận và tiếp tục xét các ứng viên. Giới hạn và kiểm soát việc duyệt chuỗi alternate để tránh lỗi ngoài hợp đồng. Khóa bằng ca dữ liệu hỏng nằm lồng, thư mục dữ liệu trùng tên dấu hiệu và gitfile hợp lệ theo Git.

### F03 · P3 · `nghiem-thu-khong-phu-tung-chot` · A2 không bắt được việc mất nhánh commondir

A1 kiểm tính đồng nhất cây hiệu quả. A2 có 32 đột biến đúng các ID đã liệt kê, nhưng ca `gitdir` chỉ dùng `--separate-git-dir`. Trong bản mã rời, thay riêng `cac_gd.append(doc_1(os.path.join(gd, "commondir")))` bằng `pass` rồi chạy 10 ca A2 và `ci1`: cả 11 rc 0. A2 cũng có thể xanh với các phản chứng F01/F02 trên chính mã đóng băng. `muon_sau_chay_kho` chỉ khóa nhánh Git. Ca thường chỉ áp dụng thật. Thiếu ca khóa việc chỉ kiểm kê một lần và giữ đúng gốc khi đường đi bộ tỉa một gốc lồng.

Thêm ca đỏ theo hành vi G4 ở những đường mới, tối thiểu worktree dùng commondir, xóa gitdir quản trị, lỗi định dạng có biên nhận và chạy khô của thư mục thường. Đặt nguồn và bên mượn sao cho mất nhánh cần kiểm thực sự tạo `da_lam` hoặc mất biên nhận. Khẳng định riêng Git của kho mượn và ứng viên độc lập `z_dat`.

### F04 · P3 · `mo-ta-ngoai-le-bo-boc` · Lời khai về bộ bọc thiếu nhánh dọn phần sót

Hai hàm bọc đều nhận `(a, bn, td, p, *con)` và chuyển đúng `lay_pt` ở đường gọi hàm gốc. Đã chạy xác nhận cho ứng viên Git và ứng viên thường. Trước đường đó, `nguon_chung` có thể giữ sớm hoặc lỗi ngoài `try`, và phép thử gốc thật dùng `a.goc_clone or []`. Nhánh `.dang-xoa-*` (182–205) đi thẳng tới `xoa_cay` trước lời gọi hàm gốc. Giữ nguyên bố trí cho kho mượn lồng sâu, đường thẳng giữ phần sót bằng `D8.muon`, còn đường bọc ghi `da_lam` và Git bên mượn từ 0 thành 128. Phép đo dùng bộ bọc thực tế trên Linux, với gốc clone truyền rõ ràng.

Ghi giới hạn chuyển tiếp `lay_pt` chỉ áp dụng khi bộ bọc đi đến hàm gốc, gồm ngoại lệ quét riêng, giữ sớm và dọn phần sót. Sửa bộ bọc thuộc #1997 như phạm vi đã khai. Soát `pham_vi_e` cùng mục Giới hạn để giới hạn lời khai “chỉ giữ thêm” vào các chốt đường thẳng. Đường gọi thẳng làm được thao tác xóa đủ D8 từng lỗi vì cờ chỉ đọc. Đường lịch qua bộ bọc có thể xét thêm ứng viên sau mục lỗi.

### F05 · P3 · `ke-thua-thieu-lop-review` · Thiếu một lớp từ tiền nhiệm

`wp2100/review/verdict_lop/dac_ta-1.json` và `dac_ta-2.json` đều là `changes_requested` và có `mo-ta-pham-vi-bo-kiem-trong-issue`. Mục kế thừa của wp2106 liệt kê 10 lớp đã mang vào wp2100 và thêm `mo-ta-ngoai-le-bo-boc`, nhưng bỏ lớp có hai bản ghi trên. Bổ sung lớp còn thiếu và tổng 12. Lượt `dac_ta-4` của tiền nhiệm có `approve` nên loại khỏi phép đếm Q4. Các lớp mở từ hai lần được chuyển vào với đúng hai lần theo Q3, kể cả những lớp đã được mang từ wp2056.

## BẢNG LỚP

| class_slug | Finding | Trạng thái và phần đã rà |
|---|---|---|
| `kho-muon-doi-tuong-khong-duoc-giu` | F01 P2 | Mở. Kiểm Git shared trực tiếp, tương đối, chuỗi qua gốc ngoài, lồng sâu, bare, submodule, worktree, gitdir, commondir, đường liên kết và gốc bị tỉa. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 P2 | Mở ở lần quét phụ thuộc mới. Kiểm lstat/is_dir, dữ liệu không phân giải được, metadata hợp lệ, nhận dạng nhầm và biên nhận. |
| `nghiem-thu-khong-phu-tung-chot` | F03 P3 | Mở. A1 dương và âm, ca lẻ, tập đột biến, đăng ký CI, khoảng trống khóa G4. |
| `mo-ta-ngoai-le-bo-boc` | F04 P3 | Mở ở nhánh phần sót. Rà đổi tên, bỏ cờ, quét riêng, chặn sớm và chuyển đối số cả hai hàm. |
| `ke-thua-thieu-lop-review` | F05 P3 | Mở. Rà 5 bản ghi Q5 của wp2100, 10 lớp từ r5 và sổ tách. |
| `xoa-tac-dong-dich-lien-ket` | — | Không mở lại. G1–G3 thừa hưởng nguyên mã, kiểm ca symlink, junction và cờ handle theo nền Linux. |
| `quet-lai-cay-sau-moi-tep-chi-doc` | — | Đã ghi đúng nợ #1997, số liệu 2.002 đối tượng và 19,0 giây đúng khi làm tròn 18,990 giây. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Không mở lại luồng phục hồi dữ liệu chưa commit của chính ứng viên. F01 liên quan metadata và đối tượng Git của kho khác. |

F01–F04 là lần xuất hiện thứ ba cho từng lớp ở chuỗi kế nhiệm, tính hai lần mang vào. ADR-0069 Q4/Q6 yêu cầu phiên điều phối ghi mục `xet_lai_cach_lam` mới neo lượt này trước khi vá tiếp. F05 là lớp mới của review này. Mức finding căn cứ hậu quả và độ chắc của bằng chứng.

## BẢNG SĂN

Chạy từ gốc sandbox với `TMPDIR="$PWD/tmp"` và `GIT_ALLOW_PROTOCOL=file`. Với các dòng ghi tên ca, lệnh là `python3 -B tmp/san_wp2106.py <tên ca>`. Các log đầy đủ ở `tmp/san_wp2106.log`, `tmp/san-goc.log`, `tmp/san-boc.log`. Cột `git` là rc trước/sau dọn. `da_lam` có mã biên nhận null. Những dòng đo lỗi OSError chứa đường dẫn đầy đủ trong log.

| Hướng | Lệnh hoặc ca | Đầu ra thật |
|---|---|---|
| Cây, mode và băm | `git -C cay-kho rev-parse HEAD`; `sha256sum cay-kho/ops/specs/wp2106-r1.md`; `bash a1.sh "$PWD/cay-T" "$B" "$T" "$PWD/cay-kho/ops/specs/wp2106/noi-dung-r1.patch"`, rồi thay T bằng B | HEAD và băm khớp trên đầu verdict. `A1 DAT ff35bd43eae3a53d60365007b9b1e09b7dab9c68` và `A1 DO: T co cay 028e8ad33afc3cb51083195d6018aeb831ffbd6f, dung ra ff35bd43eae3a53d60365007b9b1e09b7dab9c68`. Hai rc 0, A1 chấm theo dòng in. |
| Shared có commit riêng | `shared` | `git=0/0; head='chi-o-nguon'; scan=giu:kho_chinh/work/muon/.git; may=0`, nguồn `giu/D8.muon`, `z_dat da_lam`. |
| Worktree có common object store | `worktree-borrower` | `git=0/0; scan=giu:kho_chinh/work/muon; may=0`, nguồn `giu/D8.muon`, `z_dat da_lam`. |
| Submodule dùng reference | `submodule` | `git=0/0; scan=giu:kho_chinh/work/muon/module; may=0`, nguồn `giu/D8.muon`, `z_dat da_lam`. |
| Metadata bị Git xóa ngoài checkout | `worktree-admin` | `git=0/128; head='goc'; scan=no-edge; may=0`, nguồn và `z_dat` đều `da_lam`. |
| Objects trong gitdir qua tệp gitfile | `separate-objects` | `git=0/128; head='chi-o-nguon'; scan=no-edge; may=0`, nguồn và `z_dat` đều `da_lam`. |
| Alias đường dẫn và thư mục pack | `alias part-pack` | Mỗi ca `git=0/128; scan=no-edge; may=0`, nguồn và `z_dat` đều `da_lam`. |
| Phân dòng alternate và tỉa gốc khai báo | `literal-cr explicit-object-root` | Mỗi ca `git=0/128; scan=no-edge; may=0`, nguồn và `z_dat` đều `da_lam`. |
| Gitfile/commondir hợp lệ và nhận dạng nhầm | `valid-gitfile-suffix valid-commondir-suffix ordinary-signature` | Hai ca đầu `git=0/0; may=0`, nguồn và `z_dat` đều `khong_do_duoc/D8.muon`, lỗi `không hợp lệ`. Ca cuối `git --resolve-git-dir rc=128`, nguồn `giu/D8.muon`, `z_dat da_lam`. |
| Dữ liệu hỏng và giới hạn nháy | `nul-alt nul-gitfile nul-commondir quoted` | Ba ca NUL `may=1; bien_nhan=False`, cuối stderr `ValueError: lstat: embedded null character in path`. Ca nháy `git=0/0; may=0; bien_nhan=True`, nguồn và `z_dat` đều `khong_do_duoc/D8.muon`. |
| Chữ ký bộ bọc | `boc-chuyen-tiep boc-thuong thang-phan-sot boc-phan-sot` | Ba ca đầu `git=0/0; may=0`, nguồn `giu/D8.muon`, `z_dat da_lam`. Ca bọc phần sót `git=0/128; may=0`, nguồn và `z_dat` đều `da_lam`. |
| Cắt riêng commondir | `DON_RAC_MA="$PWD/tmp/db-commondir/don_rac.py"` khi chạy bộ 10 ID A2 và `ci1` | 11 rc 0. Ca biến thể dùng đúng mã T trừ dòng thêm gitdir chung. |

## BẢNG ĐO

| Phép | Kết quả |
|---|---|
| Đồng nhất bản vá | SHA-256 `a811356120a9cbfe077b73e07ed9e9b5624a9eddd1d8fb91ba5028d01984235a`. A1 khớp cả mode 100644, blob và cây đầu cuối. `git diff --check B T` rc 0. |
| Kích thước B..T | `git diff --numstat`: `ops/don_rac.py +157/-10`, `ops/don_rac_test.py +393/-1`. Hai tệp, 550 dòng thêm, 11 dòng xóa. Dựng r5 từ B bằng `git clone --shared` và `git apply`; `git diff --no-index --numstat` từ r5 sang T lần lượt `+88/-5` và `+155/-1` (rc 1 vì có diff). Các hàm gỡ, đếm, nhận liên kết và vòng nhận ứng viên không có hunk đổi. |
| Ca A2 | Ubuntu 24.04.5 x86-64, Python 3.13.18, Git 2.43.0. Tại `cay-T`, `python3 -B ops/don_rac_test.py --mot-ca <ID>` cho 10 ID nêu ở A2, tất cả rc 0. `ci1_mau_dang_ky_duong_va_am` với Python tuyệt đối và PATH không có Git rc 0. |
| Đột biến mới | `python3 -B manh.py cay-T ra.jsonl muon_` rc 0. `12/12 GIET`, đúng ID. `["XONG", 101, 7, 277, 58]` là số đăng ký và thời gian, file có 12 bản ghi DB. |
| Đột biến kế thừa | `python3 -B manh.py cay-T "$TMPDIR/ra-ke-thua.jsonl" chi_doc_,theo_,quet_` rc 0, `20/20 GIET` trong 8 giây. `linux-r1.jsonl` giao kèm có 11/11 ca rc 0 và 32/32 GIET, khớp ID và phân hạng. |
| Ruff | `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` rc 0, `All checks passed!`, bản 0.17.8 đúng ghim CI. |
| A3, bộ đầy đủ, selftest, CI | `not_run`. 101 ca, 277 đột biến chính và 7 tự kiểm là số lượng đăng ký. A3 theo đặc tả chạy sau approve trên H theo ADR-0072. |

Đối chiếu G1–G5 với diff:

- **G1.** `xoa_chi_doc` truyền DELETE `0x10000`, OPEN_REPARSE_POINT `0x200000`, lớp 21, giá trị `0x13` dài 4 byte, đóng handle trong `finally`. `go_clone` chốt Windows, kiểu tên, phạm vi, lần thử rồi gỡ lại. Linux chỉ đo ca hợp đồng Win32 và nhánh POSIX.
- **G2.** `la_lien_ket` gọi đúng một `lstat`, nhận symlink và tag junction. `dem_tep` bỏ con có liên kết hoặc `lstat` lỗi. `go_clone` đếm một lần khi lỗi đầu hợp lệ, giữ lỗi gốc và móc lỗi phụ qua `raise ex from phu`.
- **G3.** Vòng `sorted(g.iterdir())` bọc phần nhận từng ứng viên; symlink/junction và lỗi đọc lần lượt ghi D8.symlink/D8.doc. `m12m` khóa việc đi tiếp với ca `is_dir` lỗi và với ca lstat lỗi có D8.muon. Các lỗi ngoài `OSError` của quét mới có phản chứng F02. Chốt tuổi, neo máy chủ và sao lưu đọc lại vẫn ở trước gỡ.
- **G4.** Các gốc truyền vào đúng danh sách đã khai. Quét lười lưu kết quả/OSError. `lay_pt` là đối số vị trí cuối. Hai chốt đứng sau D8.lon và trước chạy khô. Thực thi đúng điều kiện so sánh bên mượn nằm ngoài cây ứng viên. Cách lập tập cạnh, nhận dạng gốc và xử lý lỗi có lỗ hổng F01/F02. Giới hạn riêng của bộ bọc ở F04.
- **G5.** Đúng ba ca, 13 biến thể (8+3+2), 12 đột biến mới và 20 đột biến cũ. Các ca dùng kho Git thật trong fixture có máy chủ cục bộ. Ca nguồn giữ trên đường áp dụng kiểm Git bên mượn và `z_dat`. Tiêu chí hiện có bỏ lọt các đường F03.

## CHỐT WINDOWS

ADR-0060 M3 áp theo thứ tự trên B..T. Bước 1 không khớp vì hai tệp mã thuộc write set thi công. Bước 2 khớp do `windows: required` và diff mã có `os.name`/`os.sep`. Dừng phân loại ở bước 2, kết quả `required`. Phép gọi cục bộ `packet_loop._phan_loai_windows(Path("cay-T").resolve(), B, T, spec_bytes)` in `required`, rc 0.

M3(a) chưa xanh. Không có hai lượt exact B/H, cùng máy, cùng lệnh, kèm danh sách đầy đủ ID bắt buộc. Dừng tại (a); chưa xét (b), (c). Kết quả Linux, junction giả, phép đo cũ của wp2100 và thông tin hai máy đang dùng bộ bọc không thay chứng cứ cặp Windows. Đặc tả dẫn lời miễn kế hoạch tại #2100 và ghi chờ neo đúng H. Hồ sơ được giao chưa có lời miễn hợp lệ neo H cho M3/K6, CI Windows, full mutant audit hay CI hậu merge. Khi chủ kho neo miễn theo ADR-0060, ghi là MIỄN theo từng bước/cổng. Lượt review đặc tả này không xác nhận một cổng Windows đã đạt.

## GHI NHẬN

- Reviewer OpenAI Codex GPT-6, môi trường sandbox Linux, transport cục bộ ngoại tuyến. Executor Antigravity, điều phối Claude. Đối tượng bản ghi Q5 là SHA-256 đặc tả. T là cây mẫu của nội dung đóng băng.
- Khối `nang_tran` có đủ bốn trường và số đo đúng. Mốc land ADR-0053 tồn tại ở commit khai báo, tệp vắng ở cha đầu và OID nằm trong first-parent của `origin/master` cục bộ không shallow. Theo quyền duyệt 600 dòng mà lời giao xác nhận, 550 dòng trong hai tệp nằm trong trần 2/600. Khối áp cho kích thước, bốn trục vòng/revision/lời gọi vẫn theo ADR-0069 Q2–Q4. Số 308 dòng của r5 khớp 69+239. Không có readback mạng của comment hoặc bản lease trong hồ sơ này. Nếu cấp lease, chép khối đã duyệt vào lease như ADR-0053.
- Bản vá chỉ đụng hai tệp công cụ và kiểm thử, không đổi cổng hoặc danh sách người có thẩm quyền. ADR-0070 D8 là luật dọn đang áp dụng. F01 phát hiện xóa nhầm nguồn trong phạm vi luật giữ mà đặc tả hứa. Quyết định trên máy chủ kho và mọi miễn cổng vẫn thuộc chủ kho theo ADR-0060/0067 và đặc tả.
- `ISSUE-2106.md` được đọc như dữ liệu giao việc. Các repo giao đều sạch sau kiểm tra, không sửa `cay-*`, không gọi GitHub, không đẩy ra remote. Fixture test dùng Git nội bộ và remote cục bộ. Bản dựng và log ở `tmp/`, khoảng 444 MiB. A1 tự dùng /tmp trong môi trường cô lập như lệnh đặc tả.
- `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json` rc 0, in `kiem-verdict HỢP LỆ: wp2106 dac_ta-1 ket_luan=changes_requested`. `cmp` hai bản JSON rc 0.

KET_LUAN: changes_requested
