verdict: changes_requested
reviewed_sha: b01137dc9453f5aa5c16ba2dced571ac0bd976fe
spec_sha256: 0b02f8b4d9b2343f30f38be9830f2c68b8636a988343e7cf8bcb861749a79f71

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 1 | Nhãn | Bằng chứng tự đo và đối chiếu mã |
|---|---|---|
| F01 · `xoa-tac-dong-dich-lien-ket` | **VÁ HỜ** | `m14e` rc 0. Tự chạy ba đột biến bỏ so tên, bỏ kiểm độ dài và bỏ chuẩn hóa UNC, cả ba `GIET` đúng `m14e`. Tên thật khác rõ ràng đã bị từ chối trước disposition. So tên vẫn không ràng buộc danh tính gốc/cha/lá theo D8 và không ràng buộc lần `rmtree` mới sau lỗi. Xem F01. |
| F02 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ HỜ** | `m14d` và `m14f` rc 0, đột biến `chi_doc_chi_bat_oserror` bị `GIET` đúng `m14d`. Tiêm `ImportError` và `AttributeError` từ helper nay giữ đúng đối tượng `PermissionError` và `__cause__`. Phép đếm vẫn chạy ngoài khối giữ lỗi gốc. `m14f` chỉ tiêm lỗi quyền ở đầu `go_clone` và worktree được xử lý trước clone. Xem F02. |

## FINDING

### F01 · P2 · `xoa-tac-dong-dich-lien-ket` · Thử lại theo tên có thể gỡ cây thay thế chưa qua D8

Tại `ops/don_rac.py:708–719,742–755` của T, so tên trên handle ngăn trường hợp đích khác tên sau chuẩn hóa. Nó không chứng minh handle thuộc cây đã qua D8. Sau khi `rmtree` gặp tệp chỉ đọc, nếu cây tại `p` được dời đi và một thư mục khác có mặt ở cùng đường dẫn, tên của tệp trùng đường dẫn trong cây thay thế vẫn qua phép so. Kể cả nếu helper đã hoàn tất đúng trên cây ban đầu rồi mới xảy ra thay thế, vòng kế tiếp vẫn gọi mới `shutil.rmtree(p)` trên cây vừa xuất hiện, kể cả khi cây ấy không có tệp trùng tên. B đã kết thúc thao tác gỡ khi gặp lỗi quyền và ghi `loi`. T có thể xoá cả cây mới, gồm dữ liệu chưa sao lưu, rồi ghi `da_lam` với HEAD và biên nhận sao lưu của cây cũ. Mức P2 vì phải có thay đổi đồng thời sau lỗi quyền, với hậu quả là mất dữ liệu của một ứng viên chưa qua D8. Miễn cho việc hoàn tất gỡ clone ban đầu không bao trùm cây thay thế.

Cùng lớp có đổi cha con hoặc đổi lá dưới cùng tên trước khi mở, đổi gốc/cha trước lượt `rmtree` kế tiếp, và chuyển hướng thành tên chỉ khác hoa/thường trên không gian tên phân biệt hoa/thường. Với biến thể cuối, phép `normcase` làm mất khác biệt nếu Win32 trả về hai tên như thế, dù đối tượng khác nhau. Việc đếm chỉ tỉa thư mục **con**, nên chính gốc đếm đã đổi thành liên kết vẫn là đường mới mà `os.walk` có thể mở. Với cây ổn định, hardlink ngoài giữ thuộc tính, lá symlink được mở với `OPEN_REPARSE_POINT` và mẫu junction lồng được báo là còn đích. Junction cấp đỉnh đã được B `resolve()` trước D8 là trường hợp chủ kho đã tách. Câu *Giới hạn* mô tả đúng việc mỗi lượt gỡ vẫn dò bằng đường dẫn, nhưng bỏ hậu quả của lần mở lại sau điểm B đã dừng. `pham_vi_e` vì vậy chưa chứng minh được rằng mọi lần gỡ chỉ tác động ứng viên đã qua D8.

**Vá theo lớp.** Gắn phép đếm, mở lá và lần gỡ tiếp vào danh tính gốc/cha đã kiểm, dùng thao tác dựa trên handle hoặc dừng nếu không giữ được ràng buộc đó. Nếu không chứng minh được đối tượng còn thuộc ứng viên đã duyệt, trả lỗi quyền ban đầu. Điều chỉnh G1, *Giới hạn* và `pham_vi_e` theo phạm vi bảo vệ thực tế. `m14d` hiện dùng cây ổn định và `m14e` dùng tên giả khác rõ ràng. Các ca ấy vẫn xanh nếu lần gỡ tiếp nhận một cây thay thế.

**CHỜ ĐIỀU PHỐI ĐO.** Trên fixture cách ly, so B/T về việc giữ thư mục đánh dấu và trạng thái biên nhận khi danh tính cây đổi sau lỗi quyền hoặc giữa helper và lượt gỡ kế tiếp, kèm đối chứng đường dẫn khác hoa/thường trên thư mục phân biệt hoa/thường nếu có.

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Lỗi khi đếm thử lại vẫn có thể làm mất biên nhận cả lượt

`ops/don_rac.py:747–755` tính `dem_tep(p)` tại điều kiện dòng 749, trước `try` bao `xoa_chi_doc`. `dem_tep` chỉ giữ lỗi `OSError` của `lstat` từng thư mục con. Nếu cả phép đếm ném `OSError`, `xu_ly_git:807–809` vẫn ghi `loi` nhưng ghi lỗi đếm thay lỗi quyền gốc. Nếu phép đếm ném ngoại lệ ngoài `OSError`, nó đi qua `xu_ly_git` và `main:963–974` trước khi ghi JSON. Ví dụ, trên Python 3.11 có `os.walk` đệ quy, một nhánh quá sâu xuất hiện sau chốt D8 trong phần cây còn lại ở nơi hỗ trợ đường dài có thể làm đếm ném `RecursionError`. B dừng ở lỗi quyền đầu tiên, trước bước đếm. T có thể để clone dở dang, mất biên nhận của cả mục đã chạy, bỏ qua clone kế tiếp và không trả mã 4. Đây là đường lỗi phụ mới của T từng được nêu ở F02 lượt 1.

Đã rà các đường phụ còn lại. Ngoại lệ từ nạp DLL, tìm export, chuyển tham số, mở, lấy tên, đặt disposition và ngoại lệ Python do gọi đóng handle đều đi qua khối `except Exception` của helper. Giá trị trả về khi đóng handle được G1 loại rõ khỏi cam kết. Bản thân `lstat` ném `OSError` trong vòng đếm có chủ đích tỉa mục và vẫn tiếp tục đếm. Lỗi `OSError` của lần `rmtree` sau vẫn vào nhánh ghi `loi` như G3. G2 mô tả đúng vị trí hiện tại của `try`, còn lời bảo đảm mọi lỗi bước hỗ trợ giữ lỗi quyền gốc và biên nhận riêng chưa đúng cho cả phép đếm.

**Vá theo lớp.** Đặt các bước hỗ trợ sau khi nhận đúng lỗi quyền vào cùng ranh giới lỗi của ứng viên, giữ `raise ex from phu` với lỗi đếm hoặc lỗi xoá. Ca tích hợp cần chạm đúng đường đếm, ghi nguyên lỗi quyền, có JSON và mã 4, và có một clone sau tiếp tục được xét. `m14d` kiểm `lstat` bị tỉa và các lỗi ném từ helper, còn `m14f` chỉ tiêm `PermissionError` tại lời gọi và kiểm một worktree đã đi trước. A2 hiện thiếu phản chứng cho lỗi ném từ cả phép đếm.

**CHỜ ĐIỀU PHỐI ĐO.** Tiêm lỗi `OSError` và `RecursionError` lần lượt tại phép đếm trong fixture hai clone, đối chiếu lỗi gốc, JSON, mã thoát và trạng thái clone sau.

## BẢNG LỚP

| Lớp | Số lần trước → sau lượt này | Finding lượt này |
|---|---:|---|
| `xoa-tac-dong-dich-lien-ket` | 3 → 4 | F01 · P2 · mở |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 3 → 4 | F02 · P2 · mở |
| `pham-vi-chot-giu-thu-muc` | 2 → 2 | — |
| `nghiem-thu-khong-phu-tung-chot` | 2 → 2 | — |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 → 2 | — |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 → 2 | — |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | 2 → 2 | — |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | 2 → 2 | — |
| `mo-ta-ngoai-le-bo-boc` | 2 → 2 | — |
| `phan-giai-lenh-gia` | 2 → 2 | — |
| `nhan-dang-loi-windows-m14` | 2 → 2 | — |
| `chay-kho-khong-co-bien-ghi-ro` | 2 → 2 | — |
| `neo-commit-bi-xoa-cung-clone` | 2 → 2 | — |

0 P0, 0 P1, 2 P2, 0 P3. Có 13 lớp kế thừa ở mức 2 khi tách, đối chiếu mục kế thừa của wp2141 r3, ba bản ghi wp2141 và sổ dừng. F02/F03/F04 còn mở ở wp2141 r3 lần lượt liên quan phần dò kho con, đường phân loại từ vòng quét và phép nghiệm thu bảo vệ của gói trước. Các biểu hiện ấy hết đối tượng ở bản vá này. F02 của wp2153 tái dùng slug phân loại cho điểm phát sinh ở bước gỡ Windows. Cả hai lớp mở của wp2153 đã lên 3 ở lượt trước, có `so-xet-lai-1.yaml`, nay lên 4 và cần mục sổ xét lại mới neo `loai=dac_ta luot=2` theo Q4/Q6 nếu tiếp tục. Chuyển tiếp lượt 1 → 2 đóng 0/2 lớp. Có một chuyển tiếp dưới 50%, chưa có lớp lần thứ năm hay hai chuyển tiếp liên tiếp dưới 50%. Lượt này là lời gọi Codex thứ nhất trên r2 và lượt đặc tả thứ hai tính chung packet. Mức P2 dựa trên hậu quả và ranh giới của ISSUE-2153.

## ĐỐI CHIẾU G1–G4 VÀ GIỚI HẠN

| Điều khoản | Đối chiếu trên T mẫu |
|---|---|
| G1 · mở, so tên, đặt disposition, đóng | `don_rac.py:698–719` khớp DLL và `use_last_error`, tham số mở, giá trị handle lỗi, bộ đệm 32768, điều kiện 1–32767, hai tiền tố, `normcase`, lớp 21/cờ 0x13/4 byte, chuyển lỗi đặt disposition thành `WinError` và đóng trong `finally`. Kết quả trả về của `CloseHandle` nằm ngoài phép kiểm như khai. Không có lời gọi đổi thuộc tính. Mô tả hardlink, symlink tệp và từ chối thư mục dựa trên đường API và bằng chứng Windows được cung cấp. Khẳng định giữ đúng đối tượng khi cây đổi còn F01. |
| G2 · đếm và thử lại | `722–755` dùng `os.walk` mặc định, tỉa tag 0xA0000003 và mục con lỗi `lstat`, rồi cộng `len(ts)`. Kiểu tên, tiền tố kể cả dấu phân cách, chống lặp, đếm một lần theo ngắn mạch và số vòng khớp. Tối đa `con` lần gọi helper và `con+1` lần gọi `rmtree` tính cả lần đầu. Trên Linux lỗi quyền được ném lại trước bước đếm. Trên Windows helper thử theo `PermissionError`, không đọc bit chỉ đọc trước khi mở. Ngoại lệ khỏi toàn phép đếm còn F02. |
| G3 · gọi từ `xu_ly_git` | `649–681,758–810` giữ điều kiện chọn clone, xử lý chạy khô, sao lưu khi Git báo thay đổi, lệnh gỡ worktree và nhánh `OSError` ghi `loi`. Thư mục thường và sao lưu cũ giữ lời gọi riêng ở `849,894`. |
| G4 · ba ca và đột biến | `don_rac_test.py:1417–1524` có bốn tệp, hardlink, junction Windows, kiểm tên ngoài và tên không phải chuỗi, trần, tỉa khi đếm, bốn lỗi phụ/cause, Win32 giả lập cho mở/đặt/đóng, UNC và hai biên độ dài, hardlink/symlink/thư mục ở nhánh Windows, clone `loi` và worktree `da_lam`. Cả 20 ID A2 có đúng ca đích và tự chạy đều `GIET`. Bề mặt phép thử bỏ sót các biến thể F01 và F02. |
| Giới hạn · dữ liệu | Gỡ thêm metadata chỉ nằm trong `.git`, tham chiếu từ kho khác và đích junction cấp đỉnh đã được B chọn qua `resolve()` thuộc ranh giới chủ kho chấp thuận. Giải quyết dữ liệu được giao #2142, các chốt nợ giao #2133. F01 thuộc lần thử lại có thể đụng cây khác. |
| Giới hạn · nền và đồng thời | API thất bại do thiếu hỗ trợ hoặc quyền đi đường `WinError`/lỗi gốc nếu vào helper. Tiêu chí của mã là kết quả mở, truy vấn tên và đặt disposition, không có phép kiểm loại hệ tệp. Lỗi sau lần gỡ được một số tệp có thể để cây bị gỡ thêm. Tên khác sau chuẩn hóa đi đường lỗi gốc. Lượt thử lại có thêm thời điểm dò đường sau lỗi đầu tiên, xem F01. Giả lập Linux và phép thử Windows do điều phối thuật lại có phạm vi như mục CHỐT WINDOWS. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Tương đương trên Linux | `don_rac.py:742–749` gọi cùng `rmtree(p)` rồi ném lại lỗi quyền ngay trên Linux. `m14d` đạt và `chi_doc_ca_linux` bị giết. Tự đối chiếu 49 cặp log san7 sau che đường tạm/SHA, rồi tự chạy thêm ba cặp. |
| Chọn ứng viên và thứ tự xử lý | `649–681,793–810` đưa worktree vào trước clone, chỉ nhánh clone áp dụng helper. `m14f` đạt, đột biến bỏ lời gọi đỏ đúng ca. `849,894` giữ đường thư mục thường/sao lưu cũ. |
| Liên kết ở lá và thuộc tính | `709,716–719` mở reparse point tại lá, đặt disposition và đóng, không đổi cờ chỉ đọc. `m14e` đạt với bộ giả API, `m14d` giữ hardlink ngoài trong fixture. `m12b` tự chạy kiểm symlink cấp đầu đúng chốt B. |
| Tên thật, chuyển hướng, cây thay thế | `708–719,745–755`. `m14e` tự chạy và giết ba đột biến tên/độ dài/UNC. Kết quả thử Windows do điều phối ghi nhận từ chối đích junction khác tên. Thay danh tính sau lỗi và các biến thể còn lại **CHỜ ĐIỀU PHỐI ĐO** theo F01. |
| Tiến triển và tỉa cây đếm | `722–755`. `m14d` có tên lặp, tên luân phiên, tên mới, mục gắn junction, mục lỗi `lstat` và đối chứng gốc ngoài. Các đột biến trần/lịch sử/tỉa đều `GIET`. |
| Bảo toàn lỗi gốc và biên nhận | `749–755,807–809,963–974`. `m14d` và đột biến `chi_doc_chi_bat_oserror` phân biệt lỗi của helper. `m14f` xác nhận rc 4 và biên nhận khi tiêm lỗi quyền. Lỗi từ toàn phép đếm **CHỜ ĐIỀU PHỐI ĐO** theo F02. |
| Sao lưu, D8 và lỗi nền | `759–800` cùng các hàm sao lưu/đọc lại của B. `m14_sao_luu_phuc_hoi_du` đạt. Ba cặp san7 tự chạy `sach`, `lk-ngoai`, `idx-hong` khớp theo rc còn/gỡ và biên nhận. |
| Khả năng làm nghiệm thu đỏ | A1 cho marker đỏ khi thay T bằng B dù rc 0. A2 tự giết 20/20 đúng ca, kiểm cả tên ca và marker qua trình phân hạng có sẵn. Ca đăng ký chạy được với PATH không có Git. A2 thiếu phép thử cho các đường nêu ở F01/F02. A3 có số đếm khớp mã và chưa đến bước chạy. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Nhận dạng | `cay-kho` HEAD và commit cuối chạm đặc tả đều `b01137dc9453f5aa5c16ba2dced571ac0bd976fe`. SHA-256 trên blob tại commit và tệp đều `0b02f8b4d9b2343f30f38be9830f2c68b8636a988343e7cf8bcb861749a79f71`. B `0880408e1f24dc91027d0df2446ce6c5e166eb26`, T mẫu `10aafede0f2d59c444ec02bb91ed7b2be48636c6`, cha của T là B. Bản vá SHA-256 `1c0f555080ba0450997b573ff391cbe8ab7067d24ddb6673b1ae8d9cc868232c`. |
| A1 trên T và B đối chứng | Tự chạy `bash a1.sh` với đường dẫn tuyệt đối. T trả `A1 DAT efec19cc351febb197792a76158c1b9bf677401b`. Đưa B vào vị trí T trả `A1 DO` với cây `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Hai rc đều 0 đúng thiết kế dùng marker. A1 kiểm toàn cây, bốn blob và mode `100644`. |
| A2 ca tập trung trên T | Chạy song song `python3 -B ops/don_rac_test.py --mot-ca` cho `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m12b_symlink_ra_ngoai` và `m14_sao_luu_phuc_hoi_du`, tất cả rc 0. `ci1_mau_dang_ky_duong_va_am` dùng đường Python tuyệt đối với `PATH=/khong-co` cũng rc 0. |
| Đột biến, Ruff, diff | Dùng `chay_dot_bien` có sẵn cho đúng 20 ID `chi_doc_*`. Cả 20 `GIET` đúng ca đích, khớp `do-san/dot-bien.log`. `python3 -B -m ruff check --no-cache --select F` sạch với Ruff 0.17.8 đúng CI. `git diff --check B T` rc 0. |
| Số ca | Đếm tĩnh từ đăng ký T được 98 ca, 266 đột biến chính, 7 tự kiểm phân hạng. `do-san/ca.log` có 99 lượt rc 0, 98 ID, riêng `ci1` lặp một lần. Đây là log giao trước đóng băng; số tự chạy nằm ở dòng A2. |
| San7 | Script giao kèm khớp byte với bản trong cây đặc tả. `do-san/san7.log` có 49 bố trí mỗi cây, nhãn KB và N. Tự so hai khối sau che thư mục tạm và SHA cho diff rỗng, khớp `san7-so.log`. Tự chạy B/T bằng `PYTHONPATH=<cây>/ops python3 -B san7_wp2141.py <cây>/ops/don_rac.py <bố trí>` cho `sach`, `lk-ngoai`, `idx-hong` trên Linux, Python 3.13.18, Git 2.43.0. Kết quả B/T từng cặp giống nhau. `mat` chỉ là chỉ báo chuỗi trong gói, không xác minh khả năng phục hồi. |
| Kích thước và ADR-0053 | `git diff --numstat B T` cho `ops/don_rac.py +61/-1`, `ops/don_rac_test.py +120/-0`. Hai tệp, +181 đúng write set. Dòng neo ADR-0053 duy nhất trỏ `8ab100793df9831505f495543a74044b91c2c9ab`, blob có ở neo, không có ở cha thứ nhất. Neo nằm trên first-parent của `origin/master` offline tại B, clone không shallow. Độ mới lúc cấp lease cần ref mới ở phiên cấp lease. Kích thước đạt cả ngưỡng 6 tệp/+450 của ADR-0053 và ngưỡng cũ 3 tệp/+300. |
| A3 | `not_run` theo ADR-0072. `scripts/tl.py` có trong tree T nhưng sparse checkout bỏ tệp ra khỏi worktree. Lệnh toàn bộ và selftest dùng checkout đủ của đúng H sau approve. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1. Diff nghiệm thu B..T sửa công cụ và ca kiểm, ngoài làn lưu trữ.
2. Bước 2. **`required`** vì đặc tả khai `windows: required` và diff Python thêm dòng có `os.name`, `os.sep`, `encoding=`. Dừng phân loại ở bước 2.
3. M3(a) yêu cầu B/H cùng máy, cùng lệnh dựng và kết quả theo từng ID bắt buộc. Lượt này **`not_run`** trên Windows. Ghi nhận thử API bản địa ngày 29-12-2026 trong đặc tả và sổ lượt 1 gồm tệp chỉ đọc, hardlink, symlink tệp, đường dài, clone có commit, cha là junction ra ngoài và từ chối thư mục. Các ghi nhận đó thiếu cặp B/H và báo cáo bắt buộc, nên (a) chưa xanh và chưa xét (b), (c). Chủ kho đã miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge ở mức kế hoạch. Miễn cổng khi có H cần neo đúng H và ghi trạng thái miễn, phân loại vẫn là `required`.
4. Ràng buộc chưa chạy `may --ap-dung` thật trên Windows tới khi #2142 merge áp cả lần gọi tự động. `ops/don_rac_lich_windows.ps1:29–37,51–54` đăng ký chính lệnh này trỏ vào checkout tại `$KhoDay`. Nếu máy đã đăng ký lịch, lần chạy theo lịch trên checkout chứa bản vá thuộc cùng ràng buộc. Trạng thái đăng ký máy thật chưa được đo.

## NGOÀI RANH GIỚI

- Hoàn tất gỡ clone đã qua D8, gồm dữ liệu chỉ nằm trong `.git`, hậu quả với kho bên ngoài đang tham chiếu và đích junction cấp đỉnh đã được B chọn. ISSUE-2153 chấp nhận phần gỡ trọn, ISSUE-2142 theo dõi bảo vệ clone/worktree.
- Các chốt `_che_giau`, `kho_con`, `la_lien_ket`, `ten_tep`, thay vòng quét và bỏ prune không có trong diff. Những khe đã tồn tại ở chính lượt `rmtree` đầu tiên, lỗi chung của vòng quét, đọc tar và ghi biên nhận, cùng nhãn `MAT` không có mốc của San7 không tính thành hồi quy. `idx-hong` tự chạy cho cùng rc 3 và trạng thái giữ trên B/T.
- Hạ tầng để chạy trực tiếp toàn bộ ca Windows, CI Windows và các bộ bọc gỡ khác nằm ở #2101/#1997 theo đặc tả.

## GHI NHẬN

- Phán quyết áp cho nội dung bản vá đóng băng và đặc tả đã nhận dạng. OID nền tại lúc cấp lease và H lúc merge là các mốc độc lập. Ranh giới nghiệm thu và ràng buộc vận hành khớp bản offline ISSUE-2153. Các tệp ISSUE được dùng làm dữ liệu.
- ADR-0067 và ADR-0070 D8. Diff không đổi thẩm quyền E5. Phần gỡ tiếp trên **cùng** clone đã qua D8 thuộc phạm vi chủ kho duyệt. Với F01, đặc tả chưa chứng minh được kết luận về E4 vì lần gỡ tiếp có thể tác động một cây chưa qua D8. Kết quả review không thay quyết định duyệt băm, cấp lease, duyệt merge hoặc neo miễn cổng của đúng H.
- Thao tác offline trên ba cây sạch. Các ca và san7 dùng `TMPDIR="$PWD/tmp"`. A1 tự xóa môi trường qua `env -i`, nên `mktemp` bên trong tạo clone dùng chung đối tượng ở thư mục tạm mặc định. Dữ liệu phép đo dưới 1 GB. Các bố trí mới chưa chạy đã ghi **CHỜ ĐIỀU PHỐI ĐO**.
