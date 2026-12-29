verdict: changes_requested
reviewed_sha: eb3c9412fe0e32f86dc2f19a44c9856322cd888f
spec_sha256: e7f99969ba8365079e3c63bce2b0f77e1750a29cec83063cebc8f07cfc0c3c69

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 2 | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 · `xoa-tac-dong-dich-lien-ket` | **ĐÃ VÁ THẬT** đối với lời khai trong phạm vi chủ kho duyệt | Tự chạy `m14e` và `m12b` đều rc 0. Ba đột biến về tên thật, độ dài và tiền tố UNC đều `GIET` đúng `m14e`. `don_rac.py:714–719,742–758` vẫn so tên theo handle rồi tra lại đường dẫn ở mỗi lần `rmtree`. *Giới hạn* nay nêu đúng rằng thay cây cùng đường dẫn có thể làm lần thử lại gỡ cây mới, còn B dừng sau lỗi quyền. `QUYET-DINH.md` xác nhận trường hợp thay cây đồng thời nằm ngoài ranh giới. Nhãn Q5 dùng để đóng đối chiếu lời khai, không phải bằng chứng đã vá cơ chế hay đã đo Windows. |
| F02 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ HỜ** | Tự chạy `m14d` và `m14f` đều rc 0. `chi_doc_dem_ngoai_try` và `chi_doc_chi_bat_oserror` đều `GIET` đúng `m14d`. Cả hai lỗi đếm nay giữ đúng đối tượng `PermissionError` và `__cause__`; lời gọi `rmtree` thử lại ở dòng 745 vẫn có thể làm ngoại lệ ngoài `OSError` thoát khỏi ứng viên. Tự đọc cả đường gọi sản phẩm và mã thư viện CPython 3.12.3 cài cục bộ. |

## FINDING

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Lỗi ở lần gỡ thử lại có thể làm mất biên nhận cả lượt

`go_clone` bắt mọi `Exception` từ đếm và xoá trong `don_rac.py:750–757`, nhưng `continue` đưa lần thử lại về dòng 745, nơi chỉ bắt `PermissionError`. `xu_ly_git:810–812` chỉ bắt `OSError`, còn `main:967–977` chỉ bắt `Dung` trước khi xuất JSON và trả rc 4. Vì vậy một ngoại lệ ngoài `OSError` từ lần gỡ tiếp theo có thể ngắt cả lượt, mất biên nhận của các mục đã xử lý và bỏ qua ứng viên sau.

Bố trí tĩnh trên Windows với CPython 3.12.3 và đường dẫn dài được bật. Xét clone sạch, cũ, HEAD và các ref đã neo, với một object chỉ đọc được `scandir` đưa ra trước một nhánh thư mục rất sâu trong `.git` (ví dụ `.git/zz-deep/a/a/…`, sâu hơn giới hạn đệ quy, dùng thành phần ngắn để vẫn nằm trong giới hạn đường dẫn). Nhánh đó nằm ngoài vùng Git dò ref và trạng thái worktree. `tep_trong:517–522` dùng `rglob` rồi bỏ mục trong `.git` khỏi kiểm tuổi. `pathlib` 3.12.3 duyệt bằng ngăn xếp trong `Path.walk`, và `os.walk` của `dem_tep` cũng duyệt bằng ngăn xếp. Ngược lại, nhánh Windows không dùng fd của `shutil.rmtree` gọi đệ quy `_rmtree_unsafe` vào từng thư mục con (`shutil.py:619–652,721–724,818–829` của CPython 3.12.3). B dừng tại object chỉ đọc và ghi `loi` với rc 4 khi lượt còn lại hợp lệ. T gỡ object, rồi lần thử lại có thể chạm độ sâu đệ quy, dừng bằng `RecursionError` và không có JSON mới. Hậu quả chặn là mất báo cáo và ngắt phần còn lại của lượt trên cây đứng yên. Mức P2 dựa trên hậu quả đó và điều kiện tái hiện.

Quét cùng lớp cho thấy `OSError` hoặc `RecursionError` từ toàn phép đếm và các lỗi nạp DLL, gọi API hay đóng handle dưới dạng ngoại lệ Python đều nằm trong khối giữ lỗi quyền. `OSError` ở lượt `rmtree` sau vẫn thành `loi` theo G3, kể cả lỗi quyền ở đích kế tiếp hoặc lỗi gỡ thư mục. Ngoại lệ ngoài `OSError` từ lần gọi đầu có đường thoát đã có ở B. Đường riêng của T là ngoại lệ ấy phát sinh sau khi đã xử lý lỗi quyền và thử thêm. `m14d` tiêm `RecursionError` ở bước đếm, và `m14f` tiêm `PermissionError` ở đầu `go_clone`. Hai ca đều có thể xanh khi đường mất biên nhận ở lần thử lại còn tồn tại.

Vá theo lớp bằng cách đặt toàn bộ phần khôi phục sau lỗi quyền, gồm lần `rmtree` kế tiếp, dưới ranh giới lỗi của ứng viên. Giữ đường gọi đầu như B và bảo đảm ngoại lệ phát sinh riêng do thử lại vẫn cho một mục `loi` có ngữ cảnh nguyên nhân. Bổ sung phản chứng nghiệm thu theo chuỗi lỗi quyền, xoá helper thành công rồi `rmtree` ném `RecursionError`. Kiểm JSON, rc 4 và ứng viên sau vẫn được xử lý.

**CHỜ ĐIỀU PHỐI ĐO.** Dùng fixture cách ly trên CPython 3.12 Windows với đường dẫn dài hoặc tiêm đúng chuỗi lỗi trên ở Linux, xác nhận B ghi biên nhận và T hiện mất biên nhận. Lượt này xác minh luồng bằng mã, chưa chạy bố trí mới.

## BẢNG LỚP

| Lớp | Số lần trước → sau | Finding và trạng thái |
|---|---:|---|
| `xoa-tac-dong-dich-lien-ket` | 4 → 4 | F01 lượt 2 đóng theo ranh giới chủ kho. Mã, quyết định và ca đối chứng ở bảng trên. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 4 → 5 | F02 · P2 · mở. Cùng lớp với F02 lượt 2. Ranh giới lỗi và phản chứng đóng lớp ở mục FINDING. |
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

0 P0, 0 P1, 1 P2, 0 P3. Bảng dùng 13 lớp kế thừa, mỗi lớp khởi điểm 2 theo ADR-0069 Q3 và hồ sơ dừng wp2141. Hai lớp có finding ở cả hai bản ghi wp2153 trước nên vào lượt 3 ở mức 4. Những biểu hiện F02/F03/F04 còn mở của wp2141 r3 liên quan dò kho con, phân loại vòng quét và nghiệm thu các chốt đã bỏ. Các sổ xét lại của wp2153 lượt 1 và 2 có neo lượt tương ứng trong hồ sơ offline.

Theo §8.3 của protocol, đóng theo ranh giới không tính là vá cơ chế trong tỷ lệ hội tụ. Lượt 1 → 2 là 0/2, lượt 2 → 3 cũng là 0/2 kỹ thuật. Lớp F02 xuất hiện lần thứ năm, đủ điều kiện dừng cứng ADR-0069 Q4 độc lập với tỷ lệ và trần ba revision. Đây là lượt đặc tả thứ ba của packet, lời gọi Codex đầu tiên trên r3 theo hồ sơ được giao. Điều phối áp đường tách Q3. Mức P2 được xác định theo hậu quả trước khi đếm lớp.

## ĐỐI CHIẾU G1–G4 VÀ GIỚI HẠN

| Điều khoản | Đối chiếu mã và ca |
|---|---|
| G1 · mở handle | `don_rac.py:698–711` nạp `kernel32` với `use_last_error=True`, mở bằng DELETE, chia sẻ 7, OPEN_EXISTING và OPEN_REPARSE_POINT, không bật BACKUP_SEMANTICS. Handle lỗi thành `WinError`. |
| G1 · tra tên, xoá, đóng | `712–719` tra tên với cờ 0, dung lượng 32768, nhận độ dài 1–32767, bỏ hai tiền tố như đặc tả rồi `normcase`. Tên lệch bị chặn trước disposition. Lớp 21, DWORD 0x13, 4 byte. Kết quả đặt disposition bằng 0 thành `WinError`, đóng handle trong `finally` và bỏ qua giá trị trả về của `CloseHandle`. Không gọi API đổi thuộc tính. Symlink tệp mở tại lá, còn mục thư mục dựa vào Windows từ chối mở vì thiếu BACKUP_SEMANTICS. Nhánh thật do điều phối thuật lại và còn `not_run` trong lượt này. |
| G2 · đếm | `722–735` duyệt mặc định `followlinks=False`, sửa `ds` tại chỗ, tỉa tag mount point/junction 0xA0000003 và mục con `lstat` ném `OSError`, cộng `len(ts)`. |
| G2 · lỗi quyền và trần | `738–758` dùng đúng tiền tố có dấu phân cách và chốt hệ điều hành, kiểu tên, tiền tố, tên đã thử. Đếm một lần, tối đa `con` lần gọi helper và `con` lần thử lại ngoài lần gỡ đầu. Hết lượt ném lại lỗi quyền của chính lần gỡ đó. Ngoại lệ của khối đếm/xoá giữ lỗi quyền và `__cause__`. Phạm vi khối này kết thúc trước lần `rmtree` kế tiếp, xem F02. |
| G3 · chọn nhánh và báo lỗi | `649–681,790–813` giữ nguyên chốt chọn, đường chạy khô và việc sao lưu trước khi gỡ. Worktree qua `git worktree remove --force`, chỉ clone qua `go_clone`. `OSError` tiếp tục ghi `loi`. Lời gọi gỡ thường và sao lưu cũ không nằm trong hunk. |
| G4 · ca kiểm và đột biến | `don_rac_test.py:1417–1530` chứa bốn tệp, hardlink ngoài, junction trong nhánh Windows, kiểu và tiền tố tên, trần, tỉa khi đếm, bốn lỗi phụ khi xoá, hai lỗi đếm và nguyên nhân. `m14e` kiểm Win32 giả, UNC và hai biên độ dài, có nhánh hardlink/symlink/thư mục thật. `m14f` kiểm JSON trạng thái và rc khi tiêm lỗi clone, worktree vẫn gỡ. Đủ 21 ID nhắm đích trong `DOT_BIEN`. |
| Giới hạn · phạm vi dữ liệu và cây đứng yên | Phần gỡ trọn cùng clone, các đích junction cấp đỉnh đã được B giải qua `resolve()`, dữ liệu chỉ trong `.git` và ảnh hưởng tới kho tham chiếu khớp phân định ISSUE-2153/ISSUE-2142. Lần thử lại tra đường dẫn mới. Câu giới hạn về thay cây cùng tên và phép so tên chỉ giảm nguy cơ cha trỏ ra ngoài khớp mã. |
| Giới hạn · hệ tệp, quyền và kết quả | Mã phụ thuộc vào việc Win32 mở lá, trả tên phù hợp và chấp nhận disposition. Nếu các bước ấy thất bại, lỗi phụ quy về lỗi quyền, có thể sau khi đã gỡ thêm một số tệp. Không có nhánh riêng kiểm loại hệ tệp. Trường hợp Win32 trả tên khác và giới hạn của giả lập Linux khớp phần khai. Trường hợp walker thử lại gặp lỗi ngoài `OSError` được ghi ở F02. |

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Hành vi Linux và chọn nhánh | `don_rac.py:745–749,803–812` gọi cùng `rmtree(p)` và ném lại lỗi quyền ngay trên Linux. 49 cặp san7 giống nhau và ba cặp tự chạy lại giống nhau. `m14f` kiểm clone/worktree, `chi_doc_ca_linux` và `chi_doc_khong_goi_go_clone` đều `GIET`. |
| Liên kết ở lá, đích ngoài và thuộc tính hardlink | `709,716–719`, `m14d` và `m14e` chạy xanh trên Linux ở phần giả lập. `m12b` xác nhận chốt symlink cấp đầu của B. Mở reparse point ở lá và dùng disposition, không đổi cờ thuộc tính. Đo native do điều phối ghi trong đặc tả. |
| Tên thật và thay cây cùng đường dẫn | `708–719,742–758`. Ba đột biến tên, độ dài và UNC `GIET`. *Giới hạn* nêu đúng hậu quả vẫn có thể xảy ra khi cây đổi. Quyết định của chủ kho loại tình huống ấy khỏi ranh giới. |
| Tiến triển, tên lặp và đếm qua reparse point | `722–758`. `m14d` đi qua tên lặp liền/luân phiên, hết lượt, tỉa junction và lỗi `lstat`. Các đột biến tương ứng đều `GIET`. |
| Lỗi ở khối khôi phục và quan sát trên biên nhận | `750–758,810–812,966–977`. `m14d` xác nhận lỗi đếm/xoá giữ gốc, `m14f` xác nhận luồng `loi` với lỗi quyền được tiêm. F02 bao đường gọi thử lại sau khi đã gỡ tệp. **CHỜ ĐIỀU PHỐI ĐO** bố trí F02. |
| D8, sao lưu, kho lỗi sẵn | `649–681,762–803` giữ chốt và nhánh sao lưu. `m14_sao_luu_phuc_hoi_du` rc 0. `lk-ngoai` và `idx-hong` tự chạy cho cùng trạng thái trên B/T. |
| Phản chứng nghiệm thu A1/A2/A3 | A1 đỏ khi dùng B làm T, cả hai trường hợp rc 0 vì tiêu chí đọc marker. A2 đủ sáu ca, 21 đột biến `GIET` theo ca đích, Ruff và diff sạch. Các ca hiện có không chạm lỗi lặp F02. A3 có số đếm tĩnh khớp và để `not_run` đúng thời điểm ADR-0072. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Nhận dạng | HEAD cay-kho `eb3c9412fe0e32f86dc2f19a44c9856322cd888f`. SHA-256 của tệp và blob đặc tả tại commit đều `e7f99969ba8365079e3c63bce2b0f77e1750a29cec83063cebc8f07cfc0c3c69`. B `0880408e1f24dc91027d0df2446ce6c5e166eb26`. T mẫu `1d0ba3bf2b7d02cbc9af7b01161178c1a5a965b6`, cha là B. |
| A1 | Tự chạy `bash a1.sh` trên hai cây với đường dẫn tuyệt đối. T in `A1 DAT 2940b6889763dd3fe901521854a3eed2cda8507c`. B dùng làm T in `A1 DO`, tree thực tế `028e8ad33afc3cb51083195d6018aeb831ffbd6f`. Cả hai rc 0. Script kiểm SHA-256 bản vá `544bbfd0f8a6261941cf996625d8e97837462537d0f77d9c27b05fffe9365e6d`, toàn bộ tree, các blob và mode 100644, khớp `do-san/a1.log`. |
| A2 · ca | Tự gọi song song `python3 -B ops/don_rac_test.py --mot-ca` cho `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m12b_symlink_ra_ngoai` và `m14_sao_luu_phuc_hoi_du`, đều rc 0. `ci1_mau_dang_ky_duong_va_am` rc 0 với Python tuyệt đối và `PATH=/khong-co`. `do-san/ca.log` có 99 rc 0, 98 ID, riêng `ci1` có thêm lần PATH không có Git. |
| A2 · đột biến và kiểm tĩnh | Tự dùng trình chạy `chay_dot_bien` có sẵn trên đúng 21 ID `chi_doc_*`, đều `GIET` ở ca đích, khớp `dot-bien.log`. Trình phân hạng kiểm dấu `DO:<ca>:` trước khi cắt ngắn chi tiết in. Ruff 0.17.8 đúng phiên bản CI, sạch với `--select F`; `git diff --check B T` rc 0. |
| San7 | Tự so 49 cặp KB/N trong `san7.log` sau che tên thư mục tạm và SHA, 0 khác biệt, khớp `san7-so.log`. Tự chạy lại ba cặp trên Linux Python 3.13.18/Git 2.43.0. `sach` rc 0/gỡ/`da_lam`, `lk-ngoai` rc 0/gỡ/`da_lam`, `idx-hong` rc 3/còn/không biên nhận ở cả hai cây. Cột `mat` chỉ báo chuỗi mốc trong gói, không chứng minh khôi phục. |
| Kích thước | `ops/don_rac.py` +64/−1, `ops/don_rac_test.py` +126/−0. +190 dòng, 2 tệp, đúng write set. Neo ADR-0053 `8ab100793df9831505f495543a74044b91c2c9ab` chứa blob ADR mà cha thứ nhất chưa có, nằm trên first-parent `origin/master` offline tại B và clone không shallow. Độ mới của ref lúc cấp lease chưa xác minh offline. Diff đạt cả 6/+450 và trần dự phòng 3/+300. |
| A3 | Số đăng ký của T là 98 ca, 267 đột biến chính và 7 tự kiểm phân hạng. Trọn bộ và `scripts/tl.py --selftest` là `not_run` theo ADR-0072. `scripts/tl.py` có trong Git tree T và không nằm trong worktree sparse giao cho review. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1. Diff nghiệm thu B..T ngoài làn lưu trữ vì sửa hai tệp Python thực thi và kiểm thử.
2. Bước 2 khớp. **`required`** theo trường trong đặc tả và dòng Python thêm `os.name`, `os.sep`, `encoding=`. Dừng phân loại tại đây.
3. M3(a) cần cặp B/H cùng máy, cùng lệnh dựng, có kết quả từng ID. Trạng thái quan sát lượt này là **`not_run`**. Các phép thử native trong đặc tả là ghi nhận so sánh, thiếu cặp và báo cáo M3(a). Do (a) chưa xanh nên chưa xét (b), (c). Chủ kho đã miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge ở mức kế hoạch. Mốc H chính thức cần sổ miễn đúng neo/bước/lý do theo ADR-0060, ghi miễn riêng với kết quả đo. Phân loại vẫn là `required`.
4. Ràng buộc vận hành của chủ kho là chưa chạy `may --ap-dung` thật trên Windows trước khi #2142 merge. `ops/don_rac_lich_windows.ps1:29–37,51–54` có đường đăng ký đúng lệnh đó trên checkout được chọn. Ràng buộc áp cả lần gọi theo lịch. Trạng thái lịch trên máy thật chưa đo.

## NGOÀI RANH GIỚI

- Hoàn tất gỡ clone đã qua D8, gồm dữ liệu chỉ ở trong `.git`, hệ quả đối với kho đang trỏ vào clone và đích junction cấp đỉnh do B đã `resolve()`. Bảo vệ dữ liệu giao #2142, các chốt nợ của gói cũ giao #2133.
- Sửa, dời hay thay cây đồng thời, kể cả cùng tên, thuộc giả định được duyệt ở `QUYET-DINH.md`. *Giới hạn* ghi rõ hậu quả và phạm vi so tên.
- Lỗi gốc ở vòng quét, Git và sao lưu, ví dụ index hỏng làm B/T cùng rc 3, cùng các khe đã có trong lượt gỡ đầu của B. Bộ bọc gỡ khác và hạ tầng Windows của cả suite theo #1997/#2101.
- Bản vá không có các chốt `_che_giau`, `kho_con`, `la_lien_ket`, `ten_tep`, sửa vòng quét hay bỏ prune của wp2141.

## GHI NHẬN

- ADR-0067 và ADR-0070 D8. Phạm vi hành vi là gỡ trên cùng clone đã qua D8 dưới giả định cây đứng yên, phù hợp quyết định chủ kho về việc hoàn tất gỡ. F02 ảnh hưởng biên nhận, không mở rộng đích gỡ hay thay thẩm quyền E5. Chủ kho giữ quyền duyệt băm, cấp lease, duyệt merge và neo miễn trên đúng H theo đặc tả. Phán quyết này chỉ áp vào bản vá và đặc tả đã nhận dạng.
- Dùng ISSUE và QUYET-DINH làm dữ liệu offline. Không sửa các cây nguồn. Các ca và san7 dùng TMPDIR ở sandbox. A1 giao sẵn làm sạch môi trường bằng `env -i`, nên `mktemp` ở bên trong A1 dùng thư mục tạm mặc định và clone dùng chung đối tượng. Dữ liệu phép đo dưới 1 GB.

- Biên nhận `verdict_lop.v1` qua `packet_loop.py kiem-verdict` với bản ghi lượt 2. Hai bản JSON giống hệt theo `cmp`.
