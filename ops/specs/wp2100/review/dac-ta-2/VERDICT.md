verdict: changes_requested
reviewed_sha: ca9e3adde9c3f5e1933c320cc6829adfb750a055
spec_sha256: 17e17dc93c5bb9c535e62d266ef97a80e1e2e53e9e964c04da2ddc1d91fa002e

# wp2100 r3 · Review đặc tả lượt 2

Đã kiểm hai giá trị trên trước khi đo. Bản vá đóng băng khớp SHA-256 `466605f3c6242600e0d1b3a5a2ef041c121a2c5540a38e04d2c6339df10d72b9`. B đo là `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`. T đo là `a7ff128962c9bdc32b8705c6c3475d28693fcc58`, tree `d45db5d5c7190e3f5f1a35f2ad67a6640ccecd93`, có đúng một cha là B. Còn một P2 và một P3.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Lượt 1 | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ HỜ** | `m12m` trực tiếp rc 0. Hai phép lỗi ghi `D8.doc`, giữ `[Errno 13] gia` và dọn `z_dat`. Riêng phép `is_dir`, chạy trực tiếp với mã B thì ca rc 3. Qua `boc.nap` với T, phép thứ ba vẫn dừng ở cùng loại lỗi, lệnh con rc 1, thiếu biên nhận, `z_dat` còn, ca rc 3. |
| F02 · `mo-ta-ngoai-le-bo-boc` | **ĐÃ VÁ THẬT** | G4 nêu cả dạng thường, dạng có tiền tố mở rộng và tên sau đổi. `m14` qua `boc.nap` rc 0. Dùng mock sẵn của `m14d` truyền ba dạng tên vào `PermissionError`: cả ba `loi_goc=True goi_xoa=0`, ca rc 0. Phép tên lỗi là mô phỏng Linux. |
| F03 · `mo-ta-pham-vi-bo-kiem-trong-issue` | **VÁ HỜ** | Bản chụp Issue đã thêm `m12m` và `theo_*`. Dòng chỉ định bộ kiểm còn thiếu cả hai `quet_*` có trong diff. Chạy lại cả hai đều `GIET`. |

## BẢNG LỚP

| class_slug | Finding lượt 2 | Trạng thái và mức cao nhất | Số lần trong wp2100 |
|---|---|---|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 | Mở, P2 | 4 (2 kế thừa + 2 lượt) |
| `mo-ta-ngoai-le-bo-boc` | F02 đóng từ lượt 1 | Đóng | 1 |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | F03 | Mở, P3 | 2 |

Đóng 1/3 lớp của lượt trước. Chưa có lớp mới, lớp tái mở hay hai chuyển tiếp liên tiếp dưới 50%.

## FINDING

### F01 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien`

G3/G6 khép bước nhận ứng viên trong mã kho, nhưng cùng lỗi đọc một mục ở gốc clone còn làm hỏng lượt dọn trên đường chạy lịch qua bộ bọc. `lenh_may` bắt `PermissionError` và thêm `khong_do_duoc / D8.doc` vào biên nhận trong bộ nhớ. Khi chuyển sang ứng viên tốt đầu tiên, `boc.py:185` gọi `nguon_chung(a)` trước khối bắt lỗi ở dòng 203. Hàm này liệt kê lại gốc và gọi `q.is_dir()` ở dòng 170 trên chính mục lỗi. Ngoại lệ đi ra khỏi `main` trước khi ghi JSON, nên mục `D8.doc` không xuất hiện trong biên nhận và clone đủ điều kiện chưa được dọn. Hai đường bọc `xu_ly_git` và `xu_ly_thuong` dùng chung lượt quét này. Các phép đọc từng mục khác trong cùng lượt quét (`.git`, gitfile và `objects/info/alternates`) cũng nằm trước khối bắt lỗi. Phép đọc chính gốc và lỗi xử lý Git sau khi nhận ứng viên đã được loại khỏi phạm vi. Ở đây lỗi xuất phát từ đọc lại một mục đã được G6 cách ly.

**Tái hiện.** Dùng ca `m12m` có sẵn, giữ nguyên ba phép và lỗi giả `Path.is_dir`, nạp `m = boc.nap(sys.argv[1])` ở đầu `chen` và chỉ rõ `--goc-clone` cho gốc fixture. Chạy `python3 -B tmp/wp2100-boc/ops/don_rac_test.py --mot-ca m12m_lien_ket_va_muc_khong_doc_duoc`. Với T, hai phép đầu qua bộ bọc đều rc 0, có biên nhận, `z_dat` đã mất. Phép `is_dir` cho `rc 1 co_bien_nhan False z_dat_con True`, traceback ở `boc.py:170`, ca rc 3. Lỗi quét từng mục có từ B. T sửa đường chạy trực tiếp. G3/G6 và mục tiêu của đặc tả nhận đã sửa hành vi cả lượt cho lỗi đọc mục, trong khi đây là đường lịch trên hai máy chủ kho. A2/A3 hiện có thể xanh dù đường này còn lỗi. **KHÔNG ĐO ĐƯỢC** ACL thật hay lượt lịch ASUS/DESKTOP từ sandbox Linux. Phép Executor cần đo là chạy đúng ba bước nạp bộ bọc, gặp một mục không đọc được khi liệt kê gốc vẫn thành công, rồi kiểm đồng thời biên nhận `D8.doc` với lỗi gốc và ứng viên đủ D8 được xử lý.

**Vá theo lớp.** Nếu mục tiêu bao cả đường chạy lịch, cho một bước duy nhất chịu trách nhiệm phân loại từng mục và thu metadata nguồn chung. Dùng kết quả và lỗi đã thu được cho cả hai đường xử lý. Giữ chốt nguồn chung bảo thủ khi thiếu dữ liệu về kho dùng chung đối tượng, vì bỏ qua lỗi rồi coi như không có phụ thuộc có thể làm mất nguồn Git. Thêm đối chứng `m12m` qua bộ bọc, kiểm riêng mã thoát, biên nhận và số phận ứng viên. Với write set hiện tại, một hướng là giới hạn lời bảo đảm G3/G6 vào đường gọi trực tiếp, ghi rõ hạn chế của lượt quét lại trong G4 và đưa phần sửa bộ bọc sang nơi có write set phù hợp.

### F03 · P3 · `mo-ta-pham-vi-bo-kiem-trong-issue`

`ISSUE-2100.md:7` giới hạn thay đổi trong tệp kiểm vào ba ca và các đột biến `chi_doc_*`, `theo_*`. Bản vá còn thêm `quet_dung_ca_luot` và `quet_chi_boc_lstat` cho `m12m`. Hai tệp theo write set đều đúng. Đây là lệch lời khai đã đồng bộ ở mục `hinh_dang_ke_thua` so với bản chụp nguồn giao việc. Cần ghi đủ hai tên, hoặc nhóm `quet_*`, trong phần mô tả bộ kiểm. Trạng thái Issue từ xa **KHÔNG ĐO ĐƯỢC** trong lượt offline.

## BẢNG SĂN

Thực hiện từ gốc sandbox với `TMPDIR="$PWD/tmp"`. Các bản sửa thử nằm trong bản sao `git clone --shared`. Khối A1 chỉ thêm `TMPDIR` vào môi trường sau `env -i` để tệp tạm ở trong sandbox.

| Hướng | Lệnh hoặc đối chứng | Đầu ra thật |
|---|---|---|
| Cố định toàn cây | `bash tmp/wp2100-a1.sh "$PWD/cay-T" "$B" "$T" "$va"`, rồi truyền `"$B"` ở vị trí T | `A1 DAT d45db5d5c7190e3f5f1a35f2ad67a6640ccecd93`; `A1 DO: T co cay 8605b280a2c52697118ec85755b4cef10ad2307a, dung ra d45db5d5c7190e3f5f1a35f2ad67a6640ccecd93`. Cả hai rc 0. |
| Phân loại liên kết và mục lỗi trực tiếp | Trong `cay-T`: `python3 -B ops/don_rac_test.py --mot-ca <ID>` với `m12b_symlink_ra_ngoai` và `m12m_lien_ket_va_muc_khong_doc_duoc` | Cả hai rc 0. Kiểm thêm trường `ghi_chu` trong fixture rời cho cả hai phép lỗi: `[Errno 13] gia`, `z_dat ('da_lam', None)`. Riêng phép `is_dir` trên B rc 3, trên T rc 0. |
| Sao lưu và biên nhận | Cùng lệnh cho `m14_sao_luu_phuc_hoi_du`, `m14b_sao_luu_trong_dich`, `m14c_doc_lai_lech_thi_giu` | Cả ba rc 0. |
| Handle, giới hạn, danh tính lỗi | Cùng lệnh cho `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`; chạy thêm `python3 -B tmp/wp2100-doc/ops/don_rac_test.py --mot-ca m14d_go_clone_xoa_dung_ten_dang_chan` với mock tên của G4 | Hai ca gốc rc 0. Ba tên lỗi dạng gốc, mở rộng và `.dang-xoa-*` đều `loi_goc=True goi_xoa=0`, ca rc 0. |
| Chạy có bộ bọc | `python3 -B tmp/wp2100-boc/ops/don_rac_test.py --mot-ca <ID>` với `m14_sao_luu_phuc_hoi_du` và `m12m_lien_ket_va_muc_khong_doc_duoc` | `m14` rc 0, gỡ và phục hồi đạt. `m12m` qua hai phép đầu; `is_dir rc 1 co_bien_nhan False z_dat_con True`, ca rc 3. |
| Chốt có phản chứng | `python3 -B manh.py cay-T tmp/ra.jsonl m12m,m14,chi_doc,theo_,quet_` (4 luồng sẵn có) | 6 ca lọc đạt, 19/19 đột biến `GIET`. Bỏ lọc junction: `junction c7: gọi 6/3`. Bỏ bắt lỗi `lstat` trong phép đếm: `junction c8: gọi 1/3`. Hai đột biến `quet_*` đỏ lần lượt tại `_l` và `_dg` với `PermissionError`. |
| A2 đủ mục và đúng hạng | `python3 -B -` đối bảng đăng ký trong T với `linux-r3.jsonl`, sau đó bỏ một mục hoặc đổi hạng trên bản đọc trong bộ nhớ | CA 98, DB 264, TK 7, mỗi tập thiếu/thừa/trùng/sai đều 0. Mẫu chạy lại lệch 0. Bỏ một DB báo thiếu 1; đổi thành `SONG_SOT` báo sai 1. |
| A3 cây và dữ liệu đỏ | `git apply --cached --include=ops/don_rac_test.py` từ r4, rồi áp `kiem-windows-r3.patch`, `git write-tree` với mã B/T; `diff -u` phần thân `m12m`; `python3 -B -` kiểm tám mã thoát trên bản đọc log | Blob nền ghép `6527ac9d…` thành `f59b330d…`; tree `d877360a…` và `6cfbb64e…`; diff thân rc 0. Bỏ `ten_may=khop`, đổi `winerror=5`, đảo mã B của `m12m`, hoặc bỏ dòng `m14e` đều làm đỏ vế tương ứng. |
| Kiểm nhẹ và kích thước | `python3 -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py`; `git -C cay-T diff --check HEAD^ HEAD`; Python tuyệt đối với `PATH="$TMPDIR"` chạy `--mot-ca ci1_mau_dang_ky_duong_va_am`; `git -C cay-T diff --numstat HEAD^ HEAD` | Ruff 0.17.8 đúng ghim, `All checks passed!`; diff và ci1 rc 0; hai dòng `69 5` và `237 1`. |

## BẢNG ĐO

| Mục | Đối chiếu |
|---|---|
| G1 | `xoa_chi_doc` mở tên được báo với quyền `0x10000`, cờ `0x200000` và không mang `BACKUP_SEMANTICS`. Disposition lớp 21, DWORD `0x13` dài 4 byte. Mở hỏng ném WinError ngay; handle hợp lệ luôn được đóng trong `finally` kể cả đặt disposition hỏng. Mã trong kho không thêm `chmod`. Log T trên ASUS ghi ca hardlink ngoài giữ nội dung/cờ, symlink tệp giữ đích và mở thư mục bị từ chối đều đạt trong `m14d/e`. |
| G2 | `la_lien_ket` đọc đúng một `os.lstat`, trả theo mode symlink hoặc tag `0xA0000003`, để nguyên `OSError`. `dem_tep` lọc `ds[:]` trước khi xuống, bỏ cả thư mục có lỗi `lstat`; số đếm là tổng `len(ts)`. `os.walk` có thể bỏ cây con không liệt kê được và làm ngân sách nhỏ hơn. `go_clone` tính `con` một lần sau các chốt hệ nền, kiểu tên, tiền tố và tên đã thử. Hàm gọi tối đa `con+1` lần `rmtree` khi có ngân sách. Tên lặp, tên ngoài, tên sai kiểu hoặc hết ngân sách ném nguyên lỗi của lượt hiện tại. Nếu helper ném `OSError`, lỗi gốc giữ danh tính với `__cause__` là lỗi phụ. Linux không đếm hay gọi helper. |
| G3 | Hai điểm đổi ở đường nhận và gỡ clone. Sau khi nhận, các chốt D8, lượt khô và việc đọc lại bản sao lưu trước gỡ vẫn chạy theo thứ tự B. Clone sạch có thể không có `ban_va`. Khi gỡ hỏng, biên nhận giữ `ban_va` đã tạo và thông điệp lỗi gốc tối đa 300 ký tự; chuỗi nguyên nhân phụ nằm trên ngoại lệ Python. Worktree vẫn đi qua Git. Thư mục thường và bản sao cũ giữ lối gỡ cũ. Đường lịch qua bộ bọc còn F01. |
| G4 | Một đối số cho `shutil.rmtree(p)`. `boc.xoa_cay` tự đổi sang `.dang-xoa-*`, chỉnh cờ khi cần và gọi `rmtree` của thư viện với callback riêng. Tên gốc dạng thường, dạng mở rộng và tên cạnh clone sau đổi đều rớt chốt tiền tố; `go_clone` giữ lỗi. `m14` có bộ bọc đạt trên Linux. |
| G5 | `m14d` có phép nhiều vị trí, hardlink ngoài, junction c1 trên Windows, một đối số, POSIX, ngoài clone, `None`/bytes, hai kiểu lặp, 5 lần gọi với ngân sách 3 và chặn treo 10. c7/c8 đều đòi 3 lần gọi cùng kiểm 3 tệp nguyên vẹn và ngoại lệ cuối. Phép lỗi phụ kiểm danh tính và `__cause__`. `m14e` kiểm ABI, lỗi mở và đóng handle khi gỡ hỏng, tạo symlink và đo thêm trên Windows như G1. 15 đột biến `chi_doc_*` có đủ 12/3 theo hai ca. |
| G6 | Mã trực tiếp giữ symlink/junction và phạm vi `try` bao cả `is_dir`, hai lần `resolve` và `.git.exists()`. Bất kỳ `OSError` thoát từ các phép gọi ấy đều vào cùng `D8.doc`; `rc` không tăng vì `BienNhan.co_loi` chỉ đếm `loi`. Linux chủ ý có thêm `D8.doc` thay vì sập trong bước này; với mục đọc được, đường gỡ giữ nguyên theo hệ nền. Hai ca và bốn đột biến khớp mô tả. F01 chỉ ra đường đọc lại của bộ bọc còn nằm ngoài ca chuẩn. |
| A1 | B/T khớp đủ bốn blob và mode `100644`. Cây T thay bằng B đỏ theo dòng in. B sai blob/mode được hợp đồng xếp không đo được. |
| A2 | Sổ đầy đủ khớp 98/264/7; mẫu và đối chứng đỏ ở bảng trên. `ci1`, Ruff ghim và diff đạt. Hồ sơ trước lease. `scripts/tl.py --selftest`, CI, connector và full mutant audit trên ứng viên có lease chưa đo trong lượt này. |
| A3 | Nhật ký và ba tree khớp. Điều kiện cách ly, mã và lý do lỗi có phản chứng đỏ. `m12m` B trong log r3 chỉ in rc 4; dùng cùng dòng này để chứng minh riêng B theo junction là không đủ, như đặc tả ghi. Hồ sơ r2 dùng fixture chỉ có mục junction, nên không lẫn lỗi từ `z_dat`. A3 đo đường trực tiếp. |

## CHỐT WINDOWS

ADR-0060 M3 bước 1 không khớp vì diff là mã. Bước 2 khớp vì có `windows: required` và diff mã Python có `os.name`, `os.sep`, `encoding=`. `packet_loop._phan_loai_windows` trả `required`; dừng phân loại ở bước 2.

A3 ghi trên ASUS-LAPTOP, Windows `10.0.26300.0`, Python `3.13.1`, Git `2.55.0.windows.5`, cp1258, `PYTHONUTF8=[]`. Dòng trước phép đầu ghi `cach_ly DAT may=ASUS-LAPTOP ten_may=khop gh rc=0 git rc=128 fatal: transport 'https' not allowed`. T nguyên có `m14d/m14e = 0/0`. Hai cây ghép với blob kiểm `f59b330d4d90dce5d659b95ce99babada84502f9` cho B `3/0/3` và T `0/0/0` theo thứ tự `m14/m12b/m12m`. Hai lượt khác 0 có đầu ra. `m14` B ghi WinError 5 ở `.git/objects`, có `ban_va` và `loi`. Đây là hồ sơ A3 trước lease.

**M3(a) chưa xanh.** Bộ kiểm bắt buộc trên B nguyên còn lỗi thiết lập Windows, và hồ sơ A3 chỉ chạy tập con với bộ kiểm ghép ở phép đầu cuối. Dừng chốt M3 ở (a), chưa xét (b) và (c). Trước merge, quyết định hay miễn M3 thuộc chủ kho trên đúng SHA H theo E2. **KHÔNG ĐO ĐƯỢC** trong lượt Linux này: cách ly thật của tiến trình Windows, hành vi ACL/Win32 bản địa/lịch chạy, tài khoản thiếu quyền symlink, NTFS cũ hoặc ổ khác NTFS, đường dài, và bộ bọc trên máy Windows. Các kết quả native nêu trên lấy từ log, không phải lượt chạy lại của reviewer.

## GHI NHẬN

- Phạm vi. Giới hạn #1997 và #2101 được giữ. Lượt quét worktree từ Git, đọc chính gốc, xử lý sau khi nhận ứng viên, khe thay thư mục cha, đường dài và gỡ dở theo mô tả giới hạn. Ở đường bộ bọc có sẵn, phép `nguon_chung` đọc metadata qua liên kết, phép dò tuổi có thể đọc vào junction con, và callback `chmod` có thể đổi cờ của inode có hardlink ngoài. Đây là hành vi đã có với B dưới bộ bọc, riêng lời bảo đảm chạy tiếp sau lỗi đọc mục còn F01. Kết quả không đổi cờ qua handle áp cho đường gỡ trực tiếp. Không có yêu cầu bỏ bộ bọc hay xử lý các rủi ro cũ của nó trong write set này.
- Thẩm quyền và kích thước. Bộ phân loại write set trả `sensitive`. Hai tệp, +306/-6, dưới 6 tệp/+450 của ADR-0053. Hai OID ghim ADR-0053 và ADR-0055 nằm trên first-parent `origin/master` cục bộ. Diff kiểm đúng hai tệp và giữ D8 ngoài các điểm đã nêu, không đổi D5, thẩm quyền hay cổng merge. Sổ tách ghi việc chủ kho đồng ý với #2100/#2101 và máy đo thay thế. Hồ sơ offline chưa đủ để xác nhận điều kiện tự đóng băng theo QĐ2 cho packet này hoặc điều kiện cấp lease, audit và merge theo ADR-0067 trên H. Phép ASUS phù hợp phạm vi máy đã ghi.
- Lịch sử. Cộng sổ kế thừa của wp2056 với ba bản ghi Q5 của tiền nhiệm cho đúng 10 lớp từ hai lần trở lên, khớp r3. Lớp F01 của wp2056 là lần 5 và chuyển vào wp2100 với hai lần. `so-xet-lai-1.yaml` neo đúng lớp, loại và lượt 1; lượt 2 là lần 4 nên Q4/Q6 cần mục sổ mới neo `lop=phan-loai-loi-va-trang-thai-tung-ung-vien loai=dac_ta luot=2` trước khi vá tiếp. Nếu lớp xuất hiện lần nữa thì lần 5 dừng cứng và tách. Đây là revision thứ hai có verdict đặc tả, chưa chạm trần Q2. Một lần r1 bị cắt được xét riêng theo bộ đếm lời gọi của revision đó; không có verdict đủ mục để tính như một lượt. Bản ghi lớp được kiểm cục bộ bằng `kiem-verdict dac_ta-2.json --truoc dac_ta-1.json`.
