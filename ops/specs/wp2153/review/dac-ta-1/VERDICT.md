verdict: changes_requested
reviewed_sha: dc1fd8176e1b621e37ffb62ed3a6505a2f2ba66a
spec_sha256: 920e98bc9a237c0818846e9d250c3b8fc03200d71191d94a6eeb95cf78a4afb0

Đặc tả tại HEAD và blob tại commit trên đều khớp băm. Nền B là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T mẫu là `23c52f3200f0e92d452113f3869e951e0862752e`. Số dòng mã dưới đây theo T. Linux đi qua cùng thao tác gỡ như B. Hai chỗ cần vá nằm ở đường thử lại trên Windows.

## ĐỐI CHIẾU LỚP KẾ THỪA

| Finding wp2141 lượt 3 | Phần còn trong wp2153 |
|---|---|
| F02 · `ban-sao-luu-khong-phuc-hoi-du` | Bản vá bỏ dò kho con và phần miễn gốc gitdir. Không sửa `tep_trong`, hàm sao lưu hay đọc lại. Kho con ở chính `<gitdir-worktree>/.git` vẫn thuộc hành vi B và phần bảo vệ tách sang #2142/#2133. |
| F03 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | Không sửa vòng quét, diễn giải `--giu`, lỗi đọc tar hay prune. Finding cũ hết đối tượng. F02 của lượt này dùng lại slug vì cùng hậu quả mất trạng thái riêng của ứng viên, với điểm phát sinh mới ở nhánh gỡ Windows. |
| F04 · `nghiem-thu-khong-phu-tung-chot` | Không đưa phép dò chuỗi gói vào tiêu chí mới và không đưa các chốt `m12m/m14g/m14h` của gói cũ vào bản vá. San7 chỉ là số liệu so cặp, cột `mat` có giới hạn như trong docstring của script. |

## FINDING

### F01 · P2 · `xoa-tac-dong-dich-lien-ket` · T có lần mở mới có thể xoá tệp nằm ngoài clone đã được duyệt

`go_clone` dùng tiền tố chuỗi tại `ops/don_rac.py:741–747`. `dem_tep` chỉ trả về số lượng, không xác nhận hay giữ các thư mục cha của tên lỗi. Sau khi `rmtree` đã trả `PermissionError`, T mở lại tên đó tại dòng 706. Cờ `OPEN_REPARSE_POINT` bảo vệ thành phần cuối. Nếu một thư mục cha, kể cả chính gốc clone đã phân giải lúc quét, đổi sang junction hoặc symlink thư mục trong khoảng đó, Win32 vẫn phân giải thành phần cha khi mở. Tệp thường cùng tên ở đích bên ngoài có thể bị xoá qua handle và cờ `0x13` cho phép cả trường hợp tệp đó chỉ đọc. Ngay cả khi lần `rmtree` kế tiếp từ chối hoặc gỡ chính liên kết, lần xoá qua handle đã xảy ra. B đã dừng ở lỗi quyền tại đúng thời điểm đó và ghi `loi`, nên bước xoá thêm này là khác biệt của T. Chốt tuổi và việc `resolve()` trước khi gỡ không ràng buộc các lookup sau lỗi. Mức P2 vì mất dữ liệu ngoài ứng viên là hậu quả trực tiếp nhưng cần đổi đường đồng thời trong một cửa sổ cụ thể. Mục `chua_do_duoc` nêu chưa đo thay đổi đồng thời. Phạm vi cho phép gỡ trọn clone tại #2153 không bao gồm đích vừa xuất hiện sau khi gỡ đã bắt đầu.

**Quét theo lớp.** Junction tĩnh cấp đầu có thể đã được B phân giải thành chính ứng viên, trường hợp này được *Giới hạn* và #2153 chấp nhận. Với cây ổn định, junction/symlink thư mục lồng được `rmtree` Windows hiện đại xử lý tại liên kết, và `dem_tep` né những mục ấy khi đếm. Lá symlink được mở với `OPEN_REPARSE_POINT`; hardlink đã mở giữ cờ chỉ đọc ở tên ngoài, chỉ giảm số tên tham chiếu khi xoá tên trong clone. Không có lệnh `chmod` trong đường mới. Khe mới là đổi đường giữa báo lỗi và mở lại, áp dụng cho mọi thành phần cha và cả việc một tệp khác thay lá dưới cùng tên. Kiểm tra chuỗi, số tệp hoặc kiểm tra riêng lá đều không gắn thao tác xoá với đối tượng đã kiểm. Bộ bọc ngoài kho và công việc sao lưu/đọc lại là đường có sẵn của B.

**CHỜ ĐIỀU PHỐI ĐO.** Bố trí NTFS cách ly gồm clone từ kho thử cục bộ bằng `git clone --no-hardlinks`, tệp chỉ đọc trong clone và một tệp mốc ngoài có dữ liệu giả. Dùng fixture mô phỏng đổi thư mục cha của tên lỗi sau khi `rmtree` trả lỗi, với đối chứng junction tĩnh và symlink ở lá như `m14d/m14e`. Đo xem tên ngoài và cờ còn nguyên, biên nhận có đúng lỗi gốc, và clone thứ hai có được xét. Tin cậy cao về việc lookup chuỗi của T có thể đến đích khác. Kết quả bản địa phụ thuộc quyền xoá và khả năng hỗ trợ API như ở G1.

**Vá theo lớp.** Ràng buộc thao tác thử lại vào đúng gốc clone và cha thật bằng handle ổn định, từ chối thành phần cha là reparse point hoặc đã đổi và chỉ đặt disposition trên handle lá đã mở từ cha ấy. Nếu không chứng minh được rằng tên thao tác còn thuộc cây đã xác minh, giữ lỗi gỡ gốc. Thêm đối chứng thay cha sau lỗi, dùng fixture chỉ ghi nhận handle hoặc tệp mốc dùng một lần. Một lần `resolve()` hay `lstat()` riêng trước khi vẫn mở đường đầy đủ còn để hở khoảng kiểm tra–sử dụng.

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Khởi tạo đường gỡ Win32 có thể làm mất lỗi từng ứng viên và biên nhận cả lượt

G1 và docstring nói thất bại trả `OSError`, còn *Giới hạn* dự kiến lỗi gỡ gốc và rc 4 khi đường Win32 không dùng được. T chỉ bảo toàn lỗi gốc khi helper ném `OSError` (`ops/don_rac.py:746–749`). `xoa_chi_doc` nạp `ctypes` và `wintypes` ngay lần thử đầu, rồi tra các hàm DLL (701–705). Ví dụ trên Python Windows chạy được mã B nhưng `_ctypes.pyd` không nạp được do thiếu hoặc lỗi phụ thuộc, `import ctypes` ném `ImportError`. Nếu binding không có export cần thiết, tra thuộc tính DLL ném `AttributeError`. Cả hai đi xuyên qua `except OSError` tại 801 và `except Dung` ở 960. Sau khi clone đã bị gỡ dở, T dừng cả lượt với traceback trước khi xuất JSON (963–968), làm mất thông tin của các mục đã xử lý và bỏ qua mục sau. B ghi lỗi quyền cho clone này, xét mục sau và trả 4 nếu không có lỗi chung khác. Mức P2 do mất biên nhận và do gián đoạn các ứng viên khác, trong cấu hình lỗi đường phụ mới.

**Quét theo lớp.** Với DLL nạp được, `CreateFileW` trả handle lỗi và disposition trả 0 đều thành `WinError`. `OSError` khi nạp DLL cũng được giữ làm `__cause__`. `lstat` lỗi quyền trong phép đếm được bỏ qua và `os.walk` dùng chính sách mặc định cho lỗi quét. Ngoại lệ từ toàn bộ phép đếm ngoài vòng `lstat` không được bọc bảo toàn lỗi gốc. Lỗi ABI/binding ngoài `OSError` ở phần helper cũng vậy. `CloseHandle` được gọi trong `finally` nhưng mã bỏ qua kết quả trả về, nên G1 cần chỉ rõ phạm vi câu “thất bại ném WinError” hoặc xử lý lỗi đóng, với lỗi disposition vẫn được giữ nếu cả hai thao tác lỗi. `m14d` chỉ tiêm hai kiểu lỗi phụ họ `OSError`; `m14e` giả đầy đủ export và trả 1 từ `CloseHandle`; `m14f` tiêm `PermissionError` ngay tại `go_clone`. Các ca đó không thể đỏ vì mất biên nhận do binding chưa sẵn sàng.

**CHỜ ĐIỀU PHỐI ĐO.** Từ một kho local đã neo ref, dựng hai clone bằng `git clone --no-hardlinks` như fixture D8. Tiêm lỗi nạp `_ctypes` hoặc export thiếu ở clone chỉ đọc đầu tiên, đặt clone đối chứng đủ điều kiện sau nó. Dự đoán chắc cao theo luồng ngoại lệ rằng B ghi `loi` và xét tiếp, T thoát trước JSON. Có thể dùng mock Windows để xác nhận nhánh, không cần làm hỏng bản Python đã cài.

**Vá theo lớp.** Khoanh vùng khởi tạo/chuyển kiểu/tra hàm, chuyển lỗi môi trường dự kiến sang lỗi phụ có nguyên nhân rõ, giữ `PermissionError` gốc và tiếp tục mục sau. Phân định rõ lỗi phép đếm, lỗi mở/đặt/đóng handle và lỗi lập trình khi khai giới hạn. Thêm ca ở đường `xu_ly_git` đòi đủ biên nhận, nguyên nhân gốc, rc 4 và mục tiếp theo được xét khi đường hỗ trợ Win32 không khởi tạo được.

## BẢNG LỚP

| Lớp | Finding lượt này | Số lần kế thừa → sau lượt |
|---|---|---:|
| `xoa-tac-dong-dich-lien-ket` | F01 · P2 · mở | 2 → 3 |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 · P2 · mở | 2 → 3 |
| `pham-vi-chot-giu-thu-muc`, `nghiem-thu-khong-phu-tung-chot`, `ban-sao-luu-khong-phuc-hoi-du`, `kho-muon-doi-tuong-khong-duoc-giu`, `khoi-phuc-ten-tam-khi-do-kho-muon`, `mo-ta-pham-vi-bo-kiem-trong-issue`, `mo-ta-ngoai-le-bo-boc`, `phan-giai-lenh-gia`, `nhan-dang-loi-windows-m14`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone` | 11 lớp, không phát sinh lượt này | 2 → 2 |

Đủ 13 lớp theo ba bản ghi wp2141 và phần kế thừa của packet đó. Lượt này 0 P0, 0 P1, 2 P2, 0 P3. Hai lớp lần thứ ba cần phiên điều phối ghi sổ xét lại mới neo `loai=dac_ta luot=1` theo Q4/Q6 trước vòng vá. Chưa có chuyển tiếp trong wp2153 để tính hội tụ, chưa chạm dừng cứng lần năm. Số lần lặp không dùng để xếp mức.

## ĐỐI CHIẾU G1–G4 VÀ GIỚI HẠN

| Điều khoản | Đối chiếu |
|---|---|
| G1 | Dòng 701–713 đúng tên DLL, `use_last_error`, `DELETE`, share 7, `OPEN_EXISTING`, cờ tại lá, handle lỗi, lớp 21, `0x13`, 4 byte và gọi `CloseHandle` trong `finally`. T không đổi cờ qua `chmod` hay API đổi cờ. Giữ đích symlink ở lá, giữ cờ tại hardlink ngoài và từ chối mở thư mục theo ràng buộc Win32 nêu trong đặc tả. Việc xác định đúng cha và lỗi ngoài `WinError` còn F01/F02. |
| G2 | 716–749 đúng phép đếm và thứ tự kiểm. `os.walk` mặc định không theo symlink thư mục, cắt tag junction/mount point và mục con lỗi `lstat`, cộng `len(ts)`. `con` được tính sau bốn vế ngắn mạch và giữ một lần. Mỗi lần trợ giúp thêm một tên; tối đa `con` lần gọi helper và thử lại, tối đa `con+1` lần gọi `rmtree` kể cả lần đầu. Trần số vòng không phải thời hạn I/O. Khi helper ném `OSError` thì giữ đúng đối tượng lỗi quyền của lần đó và gắn `__cause__`. Helper thử theo lỗi quyền, không kiểm bit chỉ đọc trước khi mở. Vì vậy lời “chỉ gỡ tệp chỉ đọc” ở `pham_vi_e` cần nói đúng điều kiện mã và giới hạn ở F01. |
| G3 | 787–804 giữ chạy khô, sao lưu có điều kiện, lệnh Git gỡ worktree và xử lý `OSError`. Chỉ clone đổi lời gọi. Thư mục thường và prune bản sao lưu giữ `rmtree`. Mã 4 phụ thuộc việc đi tới phần ghi biên nhận và có ít nhất một mục `loi`. |
| G4 | `m14d` ghép bốn tệp, hardlink ngoài, junction thật ở nhánh Windows, hai tên ngoài, POSIX, `None`/bytes, danh sách tên lặp, trần, junction/lỗi `lstat` và `__cause__`; giả lập Linux dùng `os.unlink`. `m14e` kiểm tham số và luồng Win32 qua mock, thêm hardlink/symlink/thư mục ở nhánh Windows. `m14f` khẳng định clone `loi`/rc 4 và worktree được Git gỡ. Đủ 16 đột biến. Các nhánh không được bảo vệ bởi ca hiện tại ghi ở F01/F02. |
| Giới hạn · dữ liệu | Gỡ thêm trong clone qua đủ chốt, kể cả metadata chỉ có trong `.git`, hậu quả lên kho tham chiếu, và junction cấp đầu do B resolve đã được khai. Tác động tới một đường ngoài mới bị phân giải trong lần thử lại thuộc F01. Sao lưu chỉ chạy khi có thay đổi Git báo tại dòng 787–794. |
| Giới hạn · vận hành | API trả lỗi do không hỗ trợ chế độ disposition, quyền hay chia sẻ sẽ đi đường `WinError` và giữ lỗi gốc. Hệ tệp/bản Windows là ví dụ, tiêu chí thực là hỗ trợ API/cờ và quyền thực tế. Lỗi có thể đến sau khi đã gỡ thêm một phần. Linux giả lập không cho kết luận Win32 bản địa. Áp ràng buộc chưa chạy thật trên Windows cho tới khi #2142 merge. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Tương đương Linux | 738–744 gọi `rmtree(p)` rồi ném lại `PermissionError` ngay nếu POSIX; các ngoại lệ khác đi qua như B. `m14d` và `chi_doc_ca_linux` xác nhận. Đối chiếu lại đủ 49 cặp san7. |
| Đường chọn clone, worktree, thư mục thường | Dòng 664–670 và 787–804. `m14f` tự chạy xanh, đột biến bỏ `go_clone` đỏ đúng ca. `xu_ly_thuong` và `xu_ly_sao_luu_cu` vẫn gọi `rmtree` riêng. |
| Symlink, junction và cha đổi sau lỗi | `m12b` và `m14d`, dòng 706, 723, 742. `m12b` kiểm liên kết cấp đầu đang được B giữ. Trường hợp đổi cha ở F01 **CHỜ ĐIỀU PHỐI ĐO**. |
| Hardlink và thuộc tính | Dòng 704–713 dùng disposition, không đặt thuộc tính; `m14e` kiểm cờ và `m14d` kiểm tệp mốc/hardlink trong fixture. Gỡ một tên hardlink thay đổi số liên kết theo cơ chế hệ tệp. |
| Trần thử lại và tiến triển | 736–749; `m14d` bắt lặp một tên, luân phiên hai tên và tên mới với ngân sách 4, thêm hai ca đếm junction/lỗi `lstat`. Bốn đột biến về lịch sử/trần đều `GIET`. |
| Lỗi gốc và ngoại lệ ngoài `OSError` | `m14d` so danh tính và cause trên hai lỗi phụ; `m14e` so lỗi mở/đặt; `m14f` so `ghi_chu`, rc 4. Đường khởi tạo/đóng Win32 và biên nhận ở F02 **CHỜ ĐIỀU PHỐI ĐO**. |
| Sao lưu và D8 | `m14_sao_luu_phuc_hoi_du` tự chạy rc 0. San7 có `ignored`, `sua`, `lk-trong`, `long`, `idx-hong`, `doi-cho-wt` với hành vi B/T giống nhau. Diff không mang chốt từ wp2141 vào. |
| Khả năng làm nghiệm thu đỏ | A1 đỏ trên B. A2 giết 16 đột biến trên đúng ca. A2 xanh với mock hiện tại khi chỉ xét cây ổn định và bề mặt lỗi được tiêm, nên không phân biệt được F01/F02. A3 có số đếm tĩnh đúng, hoãn chạy theo ADR-0072. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Nhận dạng | HEAD và commit cuối chạm đặc tả đều `dc1fd8176e1b621e37ffb62ed3a6505a2f2ba66a`. SHA-256 của blob và tệp đặc tả cùng `920e98bc9a237c0818846e9d250c3b8fc03200d71191d94a6eeb95cf78a4afb0`. SHA-256 bản vá `4b7d20b535eb0b44f9b76ae1f97eaf2835b3e9362d893371cec346eaeb5ee994` qua A1. |
| A1 tự chạy | `bash a1.sh` dùng toàn đường dẫn tuyệt đối. T: `A1 DAT ef710fc9bc48d3bd823f34c7ee402f3fbce10276`. B ở vị trí ứng viên: `A1 DO`, cây B `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Cả hai lệnh trả 0 do script dùng marker làm tiêu chí. Bốn blob/mode và toàn tree T đã được so. Shell ngoài đặt `TMPDIR`; `env -i` trong A1 dùng thư mục tạm mặc định. |
| A2 ca tập trung tự chạy | Bốn ca yêu cầu chạy song song, mỗi ca rc 0: `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m12b_symlink_ra_ngoai`. `m14_sao_luu_phuc_hoi_du` và `ci1_mau_dang_ky_duong_va_am` với Python tuyệt đối và `PATH=/khong-co` cũng rc 0. |
| Đột biến và số đếm | T đăng ký 98 ca, 262 đột biến chính, 7 tự kiểm. `ca.log` có 99 mã 0, thêm một lượt `ci1` thiếu git. 16 ID đặc tả/đăng ký/log khớp, tự chạy đúng 16 qua hàm hiện có, đủ `GIET` với mã 3 và marker đúng ca (12 m14d, 3 m14e, 1 m14f). |
| Linux san7 | `san7.log` có 49 ID duy nhất mỗi bên KB và N. Tự đối chiếu lại theo ID sau che đường tạm/SHA, 49/49 giống nhau như `san7-so.log`. `mat` là chỉ báo dò mốc, không phải chứng minh phục hồi. |
| Kích thước và kiểm tĩnh | Tự chạy `git diff --numstat B T`: `ops/don_rac.py +55/-1`, `ops/don_rac_test.py +111/-0`. Hai tệp, +166; `git diff --check B T` rc 0. Ruff ghim CI 0.17.8 sạch theo `do-san/a1.log`. Lượt tự kiểm độc lập 0.16.9 cũng sạch. |
| ADR-0053 | Khai một dòng với neo `8ab100793df9831505f495543a74044b91c2c9ab`. Có blob ADR tại neo, vắng ở cha thứ nhất, neo nằm trên first-parent của `origin/master` giao kèm, kho không shallow. Dưới trần 6 tệp/+450 trên ref offline và dưới cả trần cũ 3 tệp/+300. Phiên cấp lease kiểm lại độ mới của ref. |
| A3 | `not_run` theo ADR-0072. Bộ trọn Linux và `scripts/tl.py --selftest` thuộc sau approve trên đúng H. T là mẫu, chưa phải H đã duyệt. |

## CHỐT WINDOWS

1. M3 bước 1. Diff B..T thuộc packet mã công cụ. Không thuộc làn lưu trữ M8.
2. M3 bước 2. **`required`**. Đặc tả khai rõ và diff Python thêm các dòng có `os.name`, `os.sep`, `encoding=`. Dừng phân loại ở bước 2.
3. M3(a) `not_run` trên Windows. Không có cặp B/H trên cùng máy, cùng lệnh dựng và đủ ID. M3(b)/(c) chưa tới. Mock Linux và log gói trước không biến phép đo này thành xanh. Chủ kho đã miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge cho kế hoạch, theo hồ sơ giao và mục miễn trừ đặc tả. Khi có H phải ghi miễn đúng bước và neo H. Phân loại vẫn là `required`.

## NGOÀI RANH GIỚI

- Windows hoàn tất gỡ clone qua chốt B như Linux, kể cả dữ liệu chỉ có trong `.git`, reflog, ref riêng hay kho ngoài tham chiếu ứng viên. Junction cấp đầu mà B resolve thành clone đích thuộc giới hạn đã khai. #2142 giữ phần bảo vệ dữ liệu.
- Các lỗi sẵn có ở B gồm gitdir/kho con bị mất, worktree dời đường có thể dừng quét, lỗi đọc tar thoát cả lượt, prune, và bản sao lưu lệch ở vài bố trí. Đối chiếu `doi-cho-wt`, `head-hong` và `long*` trong log hai cây. #2133 ghi nợ các chốt bị bỏ. F02 của lượt này chỉ nói về nhánh mới khi đã tới bước gỡ.
- Lịch/bộ bọc ngoài kho, đổi cờ qua callback của bộ bọc, hạ tầng chạy trọn bộ kiểm Windows và quyền tạo symlink cho fixture thuộc #1997/#2101. Không suy diễn kết quả Linux thành kết quả cho các đường này.

## GHI NHẬN

- Write set khớp ISSUE-2153 và hai blob. Không sửa mã cổng hay thẩm quyền E5. Việc hoàn tất gỡ phạm vi đã qua D8 được chủ kho chấp nhận. Riêng F01 cho thấy chưa thể xác nhận lời khai E4 cho đường thử lại dưới đổi thư mục cha, vì hậu quả có thể nằm ngoài clone đã qua D8. Chủ kho giữ quyết định duyệt băm, lease, merge và miễn đúng H theo đặc tả. Verdict độc lập không thay thế các quyết định đó.
- Review chạy offline. Git status của ba cây sạch. Các phép đo tạm ở dưới 1 GB. Các bố trí mới ghi chờ đo, không có kết quả Windows bản địa cho T mẫu.
