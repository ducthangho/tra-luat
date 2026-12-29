verdict: approve
reviewed_sha: 255a4416b28effdc51ffbc7875de2bcd06f2529c
spec_sha256: 1efbfb9035ed4a32f9b5cfee3270a3e49c6ab1dba9a5c0fd7b6e2d045cf57017

# wp2161 r1 · Review đặc tả lượt 1

## ĐỐI CHIẾU LỚP KẾ THỪA

**wp2153 lượt 3, F02 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · ĐÃ VÁ THẬT đối với lỗi mất biên nhận.** Đối chiếu hai bản vá xác nhận phần mã sản phẩm mới là nhánh ở `don_rac.py:759–760`. Nhánh bao cả lần gọi `rmtree` đầu và lần thử lại. `RecursionError` được bọc thành `OSError`, rồi `xu_ly_git:810–815` ghi `loi` và trả quyền điều khiển về vòng ứng viên. `main:968–979` xuất biên nhận và trả 4 khi có mục `loi`. Tự chạy `m14f_chi_clone_di_qua_go_clone` trên T, rc 0. Ca tiêm lỗi quyền rồi `RecursionError`, kiểm JSON có `loi` kèm tên lỗi cho clone đầu, `da_lam` cho clone sau, cây clone sau thực sự bị gỡ và rc 4. Tự chạy trình đột biến của bộ kiểm. `chi_doc_thu_lai_mat_bien_nhan` bị `GIET` đúng `m14f`, với `RecursionError: qua sau` thoát ra từ lần `rmtree` thử lại trên bản đột biến. `m14d` cũng đạt, giữ lỗi quyền và nguyên nhân khi bước đếm hoặc xoá thất bại. Sai lệch về metadata khi ném lại một `OSError` khác lỗi quyền được ghi ở F01 của packet này.

## FINDING

### F01 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Ném lại `OSError` làm đổi chuỗi nguyên nhân

G2 ghi `OSError` khác lỗi quyền được ném nguyên. Ở `don_rac.py:759–760`, `from ex` áp cho cả biểu thức điều kiện, nên nhánh `OSError` giữ đối tượng nhưng đặt `ex.__cause__` trỏ đến chính nó. Điều này có thể đè nguyên nhân đã có nếu `rmtree` nhận lỗi có chuỗi nguyên nhân từ bên dưới. Áp dụng ở cả lần đầu lẫn lần thử lại trên mọi hệ điều hành. `PermissionError` bị chặn bởi chốt hoặc hết lượt dùng `raise` trần, còn lỗi phụ giữ nguyên nhân riêng theo G2. Nhánh bọc ngoại lệ ngoài `OSError` có nguyên nhân đúng.

Hậu quả giới hạn ở metadata chẩn đoán. Đường CLI chỉ ghi `str(ex)` và vẫn trả 4 khi có lỗi, nên sai lệch này không làm mất báo cáo hay thay đổi việc xử lý ứng viên. Cách vá theo lớp là bắt `OSError` còn lại bằng một nhánh `except OSError: raise` sau nhánh `PermissionError`, rồi dùng `raise OSError(...) from ex` riêng cho các ngoại lệ cần bọc.

## BẢNG LỚP

| Lớp | Số đếm trước → sau | Finding và trạng thái |
|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | 2 → 2 | — |
| `nghiem-thu-khong-phu-tung-chot` | 2 → 2 | — |
| `xoa-tac-dong-dich-lien-ket` | 2 → 2 | — |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 → 2 | — |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 → 2 | F02 của wp2153 đã chữa. F01 của wp2161 mở ở P3. |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 → 2 | — |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | 2 → 2 | — |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | 2 → 2 | — |
| `mo-ta-ngoai-le-bo-boc` | 2 → 2 | — |
| `phan-giai-lenh-gia` | 2 → 2 | — |
| `nhan-dang-loi-windows-m14` | 2 → 2 | — |
| `chay-kho-khong-co-bien-ghi-ro` | 2 → 2 | — |
| `neo-commit-bi-xoa-cung-clone` | 2 → 2 | — |

0 P0, 0 P1, 0 P2, 1 P3. Mười ba lớp khớp mục kế thừa của wp2153. Ba bản ghi wp2153 cho thấy lớp liên kết đã lên 4 và lớp phân loại lỗi đã lên 5, tính từ mức kế thừa 2. ADR-0069 Q3 đưa cả 13 lớp về đúng mức 2 khi tách. Q4 chỉ cộng lượt có finding nếu kết luận khác `approve`, nên F01 không tăng số đếm. Đây là lời gọi review đầu tiên trên revision 1 của wp2161, chưa có chuyển tiếp để tính hội tụ. Theo Q5, JSON lượt 1 có `doi_chieu: []` và bảng máy chỉ gồm lớp của F01.

## ĐỐI CHIẾU G1–G4 VÀ GIỚI HẠN

| Điều khoản | Đối chiếu |
|---|---|
| G1 · Mở handle | `don_rac.py:702–711` nạp `kernel32` với `use_last_error=True`. Quyền DELETE `0x10000`, chia sẻ 7, OPEN_EXISTING 3, OPEN_REPARSE_POINT `0x200000` và hai đối số `None` đúng khai báo. `HANDLE(-1).value` thành `WinError` từ mã lỗi cuối. |
| G1 · Tên thật và disposition | `708,712–719` dùng buffer 32768 và cờ 0, chấp nhận 1–32767, so `normcase` sau chuẩn hoá hai tiền tố. Tên lệch bị chặn trước khi đặt lớp 21 với `DWORD(0x13)`, 4 byte. Kết quả 0 thành `WinError`. `finally` đóng handle và bỏ giá trị trả về của hàm đóng. |
| G1 · Thuộc tính và liên kết | Lệnh dùng disposition bỏ qua cờ chỉ đọc, mở chính reparse point ở lá và thiếu BACKUP_SEMANTICS cho mục thư mục. Không có lệnh đổi thuộc tính. `m14e` có nhánh native kiểm tệp symlink, hardlink ngoài và thư mục. `m14d` có nhánh native kiểm đích junction bên ngoài. Số đo Windows viết trong đặc tả là bằng chứng đối chiếu do điều phối ghi. |
| G2 · Đếm | `722–735` gọi `os.walk` với `followlinks=False` mặc định, cắt danh sách thư mục con tại chỗ khi tag là `0xA0000003` hoặc `lstat` lỗi `OSError`. Mỗi lượt cộng `len(ts)`. |
| G2 · Trần và đường lỗi | `742–758` giữ tiền tố có dấu phân cách, chốt hệ điều hành, tên kiểu `str`, tên đã thử và số tệp còn lúc lỗi đầu. Mỗi lần gọi helper ghi tên vào tập trước, tối đa `con` lần gọi helper và `con` lần thử lại. Hết lượt ném lỗi quyền hiện tại. Lỗi trong đếm và helper thành `raise ex from phu`. `759–760` bọc ngoại lệ ngoài `OSError` ở mọi lần gọi và trên cả hai hệ điều hành. Ngoại lệ `OSError` khác lỗi quyền có sai lệch ở F01. |
| G3 · Điểm gọi | `649–681,763–815` giữ vòng quét, chốt D8, chạy khô và sao lưu nếu có thay đổi. Worktree vẫn dùng `git worktree remove --force`, clone mới gọi `go_clone`. `except OSError` của từng ứng viên giữ dạng ghi `loi` và biên nhận. `818–857,883–902` giữ cách gỡ thư mục thường và sao lưu cũ. |
| G4 · Ca kiểm | `don_rac_test.py:1416–1545` có đủ ba ca. `m14d` kiểm 4 tệp, hardlink, junction native, giới hạn, tên lặp, tên sai kiểu hoặc ngoài cây, chặn Linux, 4 lỗi xoá và 2 lỗi đếm. `m14e` kiểm mock nạp DLL, mở/đóng/disposition, tên lệch, UNC, hai biên độ dài, cùng nhánh native. `m14f` kiểm cả worktree đi qua Git và chuỗi lỗi ở lần thử lại. 22 ID trong bản vá khớp A2. |
| Giới hạn · Đích và tác động | B giải junction cấp đỉnh qua `p.resolve()` trước bước chọn clone. T tiếp tục gỡ clone đã qua D8, nên dữ liệu chỉ nằm trong `.git` hoặc được kho khác tham chiếu có thể mất khi gỡ trọn. Chủ kho đã chốt phạm vi này, giao bảo vệ dữ liệu cho #2142. Nhánh gỡ worktree, thư mục thường và sao lưu cũ dùng đường cũ. |
| Giới hạn · Khả năng Win32 và lỗi | Điều kiện thực tế là mở được handle, nhận đúng tên và đặt được disposition. Khi bước phụ thất bại, mã ném lỗi quyền của chính lần `rmtree` đó và ghi `loi`, rc 4 khi các bước còn lại hoàn tất. Tệp đã xoá trong các lần trước vẫn mất. Loại ổ chỉ là dấu hiệu về khả năng hỗ trợ API. Tên thật khác bị chặn trước disposition. Các ca Linux chỉ đo phần giả lập và luồng xử lý. |
| Giới hạn · Cây đứng yên | Mỗi lần thử lại tra theo đường dẫn. Nếu cây bị thay, lần thử lại có thể gỡ cây mới. So tên handle có thể chặn một số trường hợp cha đổi thành liên kết, nhưng không xác nhận danh tính cây. Tình huống thay cây đã được chủ kho đưa ra ngoài ranh giới. |
| Phạm vi Linux | Với từng lời gọi gỡ, T dùng cùng `rmtree(p)` như B, ném lại lỗi quyền ngay trên Linux và không gọi helper. Khi `rmtree` ném ngoại lệ ngoài `OSError`, T đi tiếp như G2/G3, vì vậy phần lượt sau có thể dọn thêm các clone vốn chưa được xét ở B. Cụm “thứ bị xoá như B” ở `pham_vi_e` áp cho lời gọi gỡ đang xét. |

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Nhánh Linux và dạng biên nhận | `don_rac.py:745–749,810–815`. 49 cặp san7 giống nhau sau chuẩn hoá. Tự chạy lại `sach`, `lk-ngoai` và `idx-hong` trên cả hai cây, giống kết quả. |
| Biên lỗi theo ứng viên | `don_rac.py:750–760,812–815,968–979`. `m14d` kiểm lỗi đếm/xoá, `m14f` kiểm rc, JSON và ứng viên kế tiếp. Đột biến mất biên nhận bị giết đúng ca. Nhánh truyền nguyên nhân của lỗi khác quyền có F01. |
| Phạm vi đích theo handle | `don_rac.py:708–719`, `m12b` và `m14e`. Tên lệch, chiều dài và UNC có đột biến bị giết. Kết quả thử Windows của điều phối ghi cha là junction ra ngoài bị từ chối và tệp ngoài còn. |
| Hardlink, symlink và thuộc tính | `don_rac.py:709,716–719`, `m14d/m14e` và ghi nhận native trong đặc tả. Cờ mở và disposition có đột biến bị giết. `m14d` giữ nội dung và cờ hardlink ngoài, còn Windows thực thi mã gỡ liên kết ở nhánh native. |
| Giới hạn retry và reparse point | `don_rac.py:722–758`. `m14d` kiểm lặp liền, luân phiên, hết lượt, tỉa junction và `lstat` lỗi. Các đột biến tương ứng đều bị giết. Cây nhiều loose object có thể phải quét lại nhiều lần. Nếu cần định lượng thời gian, dùng clone Windows đại diện và đếm tệp cùng số lần thử trên bản sao tạm. **CHỜ ĐIỀU PHỐI ĐO**. |
| Chốt D8 và sao lưu | `649–681,763–805`, `m14_sao_luu_phuc_hoi_du` rc 0. san7 có clone sạch, ref/stash giữ, thay đổi chưa commit, nested repo, worktree và index hỏng. B và T cùng hành vi trong log. |
| Đỏ đúng điều kiện nghiệm thu | A1 báo `DO` khi thế B cho T và `DAT` với T. A2 có 22 đột biến bị `GIET` đúng ca. Mỗi đột biến đòi neo duy nhất, ca gốc xanh và dấu `DO:<ca>:` từ đúng chốt của ca đích. A3 có số đếm đăng ký khớp. |
| Trở ngại Windows sau lần gỡ đầu | `go_clone` và `except OSError` cho thấy nếu gặp tệp đang khoá hoặc thiếu quyền sau khi đã gỡ một số mục, cây có thể mất thêm phần đã gỡ và vẫn ghi `loi`. Đây là giới hạn đã khai. Nếu cần xác nhận hậu quả trên một clone thường, đo hai bản sao giống nhau với handle đọc cố định từ trước và không chia sẻ quyền xoá, rồi so các tệp còn lại và biên nhận. **CHỜ ĐIỀU PHỐI ĐO**. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Nhận dạng | `git rev-parse HEAD` của cay-kho khớp reviewed_sha. SHA-256 của tệp và của blob trích tại commit đều khớp spec_sha256. B `0880408e1f24dc91027d0df2446ce6c5e166eb26`. T mẫu `91e6b334ce1c69db80abfec6f23297b107ebe23e`, cha là B. |
| A1 · nội dung | Tự chạy `bash a1.sh <cay-T> <B> <T> <patch>` và thay đối số T bằng B để phản chứng. T in `A1 DAT 8cc40ca611b4fbf00393ccfd37e1cb2ec94c8a93`. B in `A1 DO` với tree thực tế `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Cả hai rc 0, dùng marker theo đặc tả. Phép đo kiểm toàn tree, mode, blob và SHA-256 bản vá `d990f95f4fb1c73ce3876159877e3267a35c062f8648d2933cdf09f14eec590e`. |
| A2 · ca tập trung | Tự chạy song song qua `--mot-ca` trên T, rc 0 cho `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m12b_symlink_ra_ngoai` và `m14_sao_luu_phuc_hoi_du`. `ci1_mau_dang_ky_duong_va_am` rc 0 với Python tuyệt đối và `PATH=/khong-co`. `do-san/ca.log` có 99 lượt rc 0, 98 ID, trong đó `ci1` có thêm lượt PATH thiếu Git. |
| A2 · đột biến và kiểm tĩnh | Tự gọi `chay_dot_bien` cho đúng 22 ID `chi_doc_*`. Tất cả `GIET` đúng ca, khớp `do-san/dot-bien.log`. Ruff 0.17.8 đúng phiên bản CI, `--no-cache --select F` sạch. `git diff --check B T` rc 0. |
| San7 | Đối chiếu lại `do-san/san7.log` sau che đường tạm và SHA, 49/49 cặp KB/N4 giống nhau, khớp `san7-so.log`. Tự chạy ba cặp bằng Python 3.13.18 và Git 2.43.0. `sach` và `lk-ngoai` đều rc 0, `da_lam`, cây đã gỡ. `idx-hong` rc 3, cây còn, không có biên nhận ở cả hai cây. Cột `mat` báo chuỗi mốc trong gói. |
| Kích thước | `git diff --numstat B T` cho `ops/don_rac.py` +66/−1 và `ops/don_rac_test.py` +143/−0. Hai tệp đúng write set, tổng +209. Neo ADR-0053 `8ab100793df9831505f495543a74044b91c2c9ab` là commit thêm ADR, nằm trên first-parent `origin/master` offline, clone không shallow. Chưa xác minh độ mới của ref khi cấp lease. Số đo đạt cả trần 6/+450 và trần dự phòng 3/+300. |
| A3 · sau approve | Đếm đăng ký trên T được 98 ca, 268 đột biến chính, 7 tự kiểm phân hạng. Trọn bộ và `scripts/tl.py --selftest` ở trạng thái `not_run` của lượt đặc tả. `scripts/tl.py` có trong Git tree. T mẫu là hiện vật để kiểm bản vá, cổng A3 cần neo SHA H đã được approve. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1. Diff nghiệm thu B..T có hai tệp Python thực thi/kiểm thử nên nằm ngoài làn lưu trữ.
2. Bước 2 khớp. **`required`** theo trường đặc tả và dòng mã thêm chứa `os.name`, `os.sep`, `encoding=`. Dừng phân loại ở bước 2.
3. M3(a) kiểm cặp B/H cùng máy, cùng lệnh dựng, có báo cáo từng ID. Trạng thái phép đo của lượt này là **`not_run`**. Thử Win32 trên tệp giả do điều phối ghi trong đặc tả là dữ liệu so sánh. Vì (a) chưa xanh, (b) và (c) chưa tới bước xét.
4. Chủ kho đã miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge ở mức kế hoạch. Sổ miễn tại mốc chính thức cần đúng neo, tên bước hoặc mã cổng và lý do theo ADR-0060. Ghi riêng miễn và kết quả đo. Phân loại giữ `required`.
5. Ràng buộc vận hành là chỉ chạy `may --ap-dung` thật trên Windows sau khi #2142 merge. `ops/don_rac_lich_windows.ps1:29–37,51–54` đăng ký đúng lệnh đó trên checkout được chọn, nên ràng buộc cũng áp cho lượt theo lịch.

## NGOÀI RANH GIỚI

- Chủ kho đã duyệt việc hoàn tất gỡ clone đủ D8 trên Windows, gồm trường hợp có dữ liệu chỉ trong `.git` hoặc kho khác tham chiếu đến clone. Bảo vệ dữ liệu giao #2142. Các biến thể hiếm như junction cấp đỉnh đã được B giải đường dẫn đi theo nợ #2133.
- Chủ kho đã loại trường hợp thư mục bị sửa, dời hoặc thay, kể cả thay tại cùng một đường dẫn trong lúc lệnh chạy. Hai lượt chạy cùng lúc và các biến thể liên kết phát sinh khi đổi cây thuộc #2133.
- Cây lồng sâu bất thường, các ổ/đường dẫn hiếm không cho Win32 thực hiện đúng disposition, và lỗi đã có ở B trong vòng quét, Git hay sao lưu thuộc #2133. Ví dụ index hỏng phát sinh trước khi vào nhánh gỡ và cho cùng rc 3 trong cặp san7.
- Hạ tầng chạy bộ kiểm trực tiếp trên Windows và các đường gỡ/bộ bọc Windows còn lại thuộc #2101 và #1997.

## GHI NHẬN

- ADR-0067 xét quyền theo hậu quả. Bản vá tiếp tục xoá trên cùng clone qua D8, trong giả định cây đứng yên và trong phạm vi chủ kho đã duyệt. Phần thêm không mở rộng quyền xoá ngoài phạm vi đã duyệt, không sửa cấp lease, cổng merge hay danh sách thẩm quyền. Chủ kho giữ quyết định duyệt băm, cấp lease, duyệt merge và neo miễn đúng H theo packet. Review chỉ xác nhận đặc tả và nội dung đóng băng đã nhận dạng.
- `ISSUE-2161.md`, `QUYET-DINH.md`, verdict cũ và sổ dừng được dùng làm dữ liệu offline. Không sửa các cây nguồn và không dùng mạng. Các phép chạy dùng TMPDIR dưới sandbox, riêng A1 giao sẵn dùng `env -i` nên `mktemp` bên trong dùng mặc định hệ thống với clone chia sẻ đối tượng. Tổng dữ liệu tạm của lượt dưới 1 GB.
- `packet_loop.py kiem-verdict dac_ta-1.json` đạt. Bản ghi tại đường dẫn KET_QUA trùng từng byte với `dac_ta-1.json` theo `cmp`.
