verdict: approve
reviewed_sha: 1f9b97d1c87dc2db53c1c3f6824d27cb1a6f83ad
base_sha: dca610b493d14eb56a55e90ce6ac8d00e0b03112
spec_sha256: 1efbfb9035ed4a32f9b5cfee3270a3e49c6ab1dba9a5c0fd7b6e2d045cf57017

# Review mã wp2161 r1 g1 · ma/1

Cây T đúng bằng B cộng bản vá đóng băng. Review diff `B..T` theo ranh giới của #2161 cho kết quả 0 P0, 0 P1, 0 P2 và 1 P3 mở.

## FINDING

### F01 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Ném lại `OSError` làm đổi chuỗi nguyên nhân

[ops/don_rac.py:759–760](cay-kho/ops/don_rac.py#L759) giữ đối tượng `OSError` khác `PermissionError`, nhưng `from ex` gán `ex.__cause__` về chính nó và có thể ghi đè nguyên nhân đã có. G2 mô tả nhánh này là ném nguyên lỗi. Cả lần gọi đầu và lần thử lại đều đi qua nhánh đó. Các lối dừng vì chốt, tên lặp hoặc hết lượt dùng `raise` trần. Lỗi đếm hoặc xoá giữ lỗi quyền gốc và đính kèm lỗi phụ. Ngoại lệ khác `OSError` được bọc với nguyên nhân đúng. Điểm nhận ở `xu_ly_git:812–815` chỉ lấy `str(ex)`, nên lỗi metadata này giữ nguyên trạng thái `loi`, quá trình xét ứng viên sau và mã thoát 4. Giữ F01 từ lượt đặc tả với mức P3, chủ kho đã duyệt ghi nợ vào #2133 trong `QUYET-DINH.md`. Cách sửa khi trả nợ là dùng `except OSError: raise` sau nhánh `PermissionError` và bọc riêng các ngoại lệ còn lại.

F02 của **wp2153 lượt 3**, cùng lớp, đã vá mất biên nhận. Ngoại lệ ngoài `OSError` ở lần `rmtree` đầu hoặc lần thử lại đều được bọc tại `don_rac.py:759–760`. `m14f` kiểm clone đầu ghi `loi` với tên `RecursionError`, clone kế thực sự bị gỡ và ghi `da_lam`, lượt trả rc 4 với biên nhận JSON. Đột biến `chi_doc_thu_lai_mat_bien_nhan` bị giết đúng ca này.

## BẢNG LỚP

| `class_slug` | Đếm trước → sau | Kết quả trên diff |
|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | 2 → 2 | Các chốt D8 vẫn đứng trước bước xoá. |
| `nghiem-thu-khong-phu-tung-chot` | 2 → 2 | A1 có phản chứng B. Các nhánh mới có ca đích và đột biến. |
| `xoa-tac-dong-dich-lien-ket` | 2 → 2 | Đối chiếu chốt tên handle, cờ mở và tỉa junction. |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 → 2 | Thứ tự sao lưu và đọc lại trước khi gỡ được giữ. `m14` đạt. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 → 2 | F01 mở P3. F02 của wp2153 lượt 3 đã vá. |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 → 2 | Tác động gỡ trọn trên Windows thuộc phạm vi chủ kho duyệt cho #2142. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | 2 → 2 | Đường gọi trực tiếp dùng tên ứng viên đã resolve và giữ điều kiện tiền tố. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | 2 → 2 | Ba ca mới và số lượng đăng ký khớp G4 và A3. |
| `mo-ta-ngoai-le-bo-boc` | 2 → 2 | Lỗi nêu tên ngoài ứng viên bị ném lại. Bộ bọc ngoài kho thuộc #1997. |
| `phan-giai-lenh-gia` | 2 → 2 | `m14f` đi qua ca dùng Git cục bộ với lỗi được tiêm. `ci1` đạt khi PATH thiếu Git. |
| `nhan-dang-loi-windows-m14` | 2 → 2 | Ca giả lập nhận diện đúng lỗi. Windows native ghi ở phần CHỐT WINDOWS. |
| `chay-kho-khong-co-bien-ghi-ro` | 2 → 2 | Nhánh chạy khô kết thúc tại `799–801` trước `go_clone`. |
| `neo-commit-bi-xoa-cung-clone` | 2 → 2 | D8.neo và phạm vi đã duyệt cho dữ liệu chỉ nằm trong clone theo #2142. |

Theo ADR-0068 Q1 và ADR-0069 Q3–Q5, 13 lớp giữ số đếm kế thừa là 2 vì lượt này approve. Đây là lượt `ma/1`, nên chưa có chuyển tiếp cùng loại để đo hội tụ. JSON có `doi_chieu: []` và một dòng lớp cho F01.

## BẢNG SĂN

| Hướng | Bằng chứng trên T và kết quả |
|---|---|
| Nội dung thực thi và file mode | A1 so toàn cây và hai cặp blob/mode. `B..T` chỉ sửa hai tệp trong lease. |
| Đường vào, D8 và khôi phục | `don_rac.py:649–681,763–815` đi qua nhận diện, D8, chạy khô và đọc lại sao lưu trước chỗ gọi mới. Worktree vẫn đi qua Git. `m14` và `m14f` đạt. Các bố trí stash, ref, nested repo và index hỏng trong san7 có kết quả tương ứng giống nhau trên B/T. |
| Khớp đích Win32 | `don_rac.py:704–719` dùng DELETE, share 7, OPEN_EXISTING, OPEN_REPARSE_POINT và kiểm tên với bộ đệm 32768. `m14e` kiểm tên sai, UNC, độ dài 0 và 32768, đường lỗi mở handle và đặt disposition. |
| Thuộc tính, hardlink và symlink | `don_rac.py:709,716–719` dùng lớp 21 và cờ `0x13` qua handle, thiếu BACKUP_SEMANTICS cho mục kiểu thư mục. `m12b`, `m14d`, `m14e` đạt trên Linux. Nhánh native trong hai ca sau và thử nghiệm tệp giả ghi ở đặc tả cung cấp các mức bằng chứng khác nhau. |
| Điểm dừng và cách duyệt | `don_rac.py:722–758` tỉa junction và lỗi `lstat`, dùng `followlinks=False` mặc định, chỉ đếm một lần và thử mỗi tên tối đa một lần trong trần đếm. `m14d` kiểm tiền tố anh em, kiểu tên, tên lặp, tên thay phiên, cạn trần và lỗi duyệt. |
| Cô lập lỗi và biên nhận | `don_rac.py:745–760,812–815,968–979` giữ lỗi quyền khi bước phụ thất bại và bọc lỗi ngoài `OSError`. `m14d` kiểm đối tượng lỗi và nguyên nhân. `m14f` kiểm cả ứng viên sau và rc 4. F01 ghi sai lệch metadata của `OSError` khác lỗi quyền. |
| Đường Linux và các dạng ứng viên khác | Nhánh Linux ném lại `PermissionError` trước helper. Lời gọi `rmtree(p)` giữ nguyên đối số. Các đường worktree, thư mục thường và sao lưu cũ giữ cách gọi cũ tại `806–809,852–857,895–902`. 49 cặp san7 cho cùng kết quả sau chuẩn hoá. |
| Độ nhạy của ca kiểm | `don_rac_test.py:2366–2375,2472–2503` đòi neo đột biến duy nhất, ca gốc xanh và tín hiệu `DO:<ca>:` từ ca đích. Đã chạy lại đúng 22 ID `chi_doc_*`. Cả 22 bị giết. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Đầu vào đóng băng | `cay-kho` ở T và có đúng một cha B. `cay-B` ở B. Spec tại commit `255a4416b28effdc51ffbc7875de2bcd06f2529c` có blob `0712ffb43db651322974e335b82dd57681e177ba` và cùng SHA-256 với tệp sandbox. SHA-256 bản vá là `d990f95f4fb1c73ce3876159877e3267a35c062f8648d2933cdf09f14eec590e`. |
| A1 · chính và phản chứng | T in `A1 DAT 7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d`. Thế B cho T in `A1 DO` với cây thực `b2d13c5c1bec83156dad64fc68fde6402c19d7a5`. Cả hai rc 0, đúng quy ước đọc marker của A1. Mode hai tệp là `100644` ở B và T, các blob khớp đặc tả. |
| A2 · ca riêng | Chạy song song, cả năm ca rc 0 gồm `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m12b_symlink_ra_ngoai` và `m14_sao_luu_phuc_hoi_du`. Chạy thêm `ci1_mau_dang_ky_duong_va_am` với Python tuyệt đối và `PATH=/khong-co`, rc 0. `do-san/ca.log` ghi 99 lượt rc 0, khớp 98 ID đăng ký cộng một lượt `ci1` thiếu Git. |
| A2 · đột biến | `db7.py` gọi trình đột biến sẵn có trên T. Kết quả `TONG 22/22`, khớp tập ID trong `DOT_BIEN` và `do-san/dot-bien.log`. |
| A2 · Ruff và diff | `python3 -B -m ruff` bản 0.17.8 đúng bản CI ghim. `check --no-cache --select F` sạch và `git diff --check B T` rc 0. |
| Write set | `ops/don_rac.py` +66/−1 và `ops/don_rac_test.py` +143/−0. Hai mục đúng `effective_write_set` của lease và khớp băm write set. |
| San7 | Đối chiếu log điều phối, 49/49 cặp B/T giống nhau sau chuẩn hoá đường tạm và SHA, khớp `do-san/san7-so.log`. `idx-hong` ở cả hai bên rc 3 trước khi gỡ. Kết quả cột `mat` theo chuỗi mốc của từng bố trí. |
| A3 · sau approve | `not_run` theo ADR-0072. Đếm đăng ký thấy 98 ca, 268 đột biến chính và 7 tự kiểm phân hạng. `scripts/tl.py` có trong Git tree của T. Checkout review được dựng dạng sparse và loại tệp này khỏi thư mục làm việc. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1. `B..T` sửa hai tệp Python của bộ dọn và bộ kiểm, nằm ngoài làn lưu trữ.
2. Bước 2 khớp và dừng phân loại ở **`required`**. Đặc tả và lease khai `windows: required`. Diff còn thêm dòng mã chứa `os.name`, `os.sep` và `encoding=`.
3. M3(a) có trạng thái **`not_run`**. Chưa có phép đo B/T cùng máy Windows, cùng lệnh dựng và kết quả từng ID. Thử Win32 trên tệp giả được ghi trong đặc tả là dữ liệu so sánh. Dừng xét điều kiện xanh ở (a), trước (b) và (c).
4. Hồ sơ kế hoạch ghi chủ kho miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge. Mốc chính thức cần quyết định miễn neo đúng SHA H, đúng bước hoặc mã cổng và lý do. K6 thuộc quyết định của chủ kho.
5. Chạy `may --ap-dung` thật trên Windows được hoãn đến khi #2142 merge. Lịch Windows gọi đúng lệnh này tại `ops/don_rac_lich_windows.ps1:29–37,51–54`.

## NGOÀI RANH GIỚI

- Hoàn tất gỡ clone Windows đã qua D8 là hành vi chủ kho đã duyệt, gồm dữ liệu chỉ nằm trong `.git` và kho khác tham chiếu đối tượng. Bảo vệ dữ liệu thuộc #2142. Junction mức đỉnh đã được B giải qua `p.resolve()`, còn các chốt liên quan thuộc #2133.
- Cây bị sửa, dời hoặc thay trong lúc chạy nằm ngoài giả định đã duyệt. Mỗi lần gọi lại `rmtree` dùng đường dẫn. Kiểm tên handle chặn trường hợp tên đích lệch, còn danh tính của cả cây phụ thuộc vào giả định cây đứng yên. Biến thể đồng thời và cây lồng sâu bất thường thuộc #2133.
- Hệ tệp hoặc Windows thiếu API, tên Win32 không khớp, tệp bị khoá và lỗi quyền có thể dừng gỡ. Nếu đã gỡ một phần rồi mới gặp lỗi, phần đó đã mất và lỗi quyền hiện tại đi vào biên nhận. Tình huống hiếm theo #2133. Hạ tầng chạy bộ kiểm trực tiếp trên Windows và các đường bộ bọc còn lại thuộc #2101 và #1997.
- Chi phí quét lại khi có nhiều loose object chỉ đọc chưa được định lượng. Đo số lần `rmtree` và tổng thời gian trên bản sao tạm của clone Windows đại diện. **CHỜ ĐIỀU PHỐI ĐO**.

## GHI NHẬN

- ADR-0067 xét theo hậu quả. T gỡ tiếp ứng viên đã qua D8 trong phạm vi chủ kho duyệt. Diff không đổi thẩm quyền cấp lease, cổng merge hoặc danh sách thẩm quyền. Quyết định ghi nợ F01 có trong hồ sơ offline. Mốc miễn chính thức và duyệt merge do chủ kho chốt.
- Dùng Python 3.13.18 và Git 2.43.0. Các phép chạy đặt TMPDIR trong sandbox. `a1.sh` tự làm sạch môi trường bằng `env -i`, nên `mktemp` trong A1 dùng thư mục tạm mặc định và clone chia sẻ đối tượng. Tổng dữ liệu dưới 1 GB. Hai checkout được giữ ở trạng thái sạch, review tại máy và dùng nguồn offline.
- `packet_loop.py kiem-verdict ma-1.json` trả hợp lệ. `cmp` xác nhận `ma-1.json` và `ket-qua.json` tại đường dẫn được giao trùng từng byte.

KET_LUAN: approve
