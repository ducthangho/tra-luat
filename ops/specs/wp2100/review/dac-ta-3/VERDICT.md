verdict: changes_requested
reviewed_sha: 6a95ac33ffe2f85aa69b5a62b32ba727497d9191
spec_sha256: 8b622192e7a38e08697668b8f4f53b06a44ed2f440b6248e75eb17254820eca9
reviewed_tree: 40d16bbdac9a26ec734c83b6746150f077213380

# wp2100 r4 · review đặc tả lượt 3

OpenAI Codex, họ GPT, Codex CLI, transport máy. Antigravity là Executor, Claude điều phối. Phiên này chạy trên Linux 6.18.44 x86_64, Python 3.13.18 và Git 2.43.0. Rà soát độc lập, chỉ đọc ba cây đầu vào. HEAD của kho, SHA-256 của blob đặc tả tại HEAD và SHA-256 của tệp làm việc trùng giá trị giao. Bản vá r3 có SHA-256 `466605f3c6242600e0d1b3a5a2ef041c121a2c5540a38e04d2c6339df10d72b9`. Cặp dựng trước lease là B `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`, và T `a7ff128962c9bdc32b8705c6c3475d28693fcc58`, tree `d45db5d5c7190e3f5f1a35f2ad67a6640ccecd93`. B là cha trực tiếp của T.

Còn 1 P2 và 1 P3. R4 đã khép lời hứa xét tiếp sau lỗi đọc mục trên đường gọi thẳng. Lời bảo đảm về thuộc tính tệp ngoài clone vẫn bao cả đường đang dùng bộ bọc trên máy chủ kho. Bộ bọc có thể bỏ cờ chỉ đọc của tên hardlink ngoài clone.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 2 | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **ĐÃ VÁ THẬT** | `m12m` gọi thẳng đạt rc 0. Cùng fixture qua `boc.nap` với `--goc-clone` cho hai phép đầu rc 0, có biên nhận và đã dọn `z_dat`. Phép `is_dir` trả rc 1 ở tiến trình con, thiếu biên nhận, `z_dat` còn, rc 3 ở bộ kiểm. Traceback đi qua `boc.py:185` rồi `:170`. Mục tiêu, G3, G4, G6, `pham_vi_e` và Issue #2100 đều giới hạn việc xét tiếp vào đường gọi thẳng. G4 và mục giới hạn ghi đúng điểm dừng khi quét lại. Issue #1997 có phạm vi xử lý lỗi dọn từng thư mục và bỏ bộ bọc. |
| F03 · `mo-ta-pham-vi-bo-kiem-trong-issue` | **ĐÃ VÁ THẬT** | `ISSUE-2100.md:7` dẫn danh sách chính xác về đặc tả và bản vá. `git diff --numstat B T` cho đúng hai tệp. Hai đột biến `quet_dung_ca_luot` và `quet_chi_boc_lstat` có trong bản vá và lần chạy này đều trả `GIET`. Kết luận áp cho bản chụp Issue. |

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Số lần tính theo Q4 |
|---|---|---|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 lượt 2 | Đóng | 4, gồm 2 kế thừa và 2 lượt trước |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | F03 lượt 2 | Đóng | 2 |
| `xoa-tac-dong-dich-lien-ket` | F01 lượt 3 | Mở P2 | 3, gồm 2 kế thừa và lượt này |
| `nghiem-thu-khong-phu-tung-chot` | F02 lượt 3 | Mở P3 | 3, gồm 2 kế thừa và lượt này |

Lớp `mo-ta-ngoai-le-bo-boc` đã đóng ở lượt 2. Kiểm lại đường gỡ một đối số và dạng tên lỗi ở G4 cho kết quả phù hợp, chưa có lần xuất hiện mới.

## FINDING

### F01 · P2 · `xoa-tac-dong-dich-lien-ket` · Phạm vi bảo đảm của đường gỡ

`ops/specs/wp2100-r4.md:15` bảo đảm giữ thuộc tính ngoài clone. Cụm giới hạn đường gọi thẳng nằm trong mệnh đề xử lý lỗi đọc mục. `ISSUE-2100.md:5` cũng chỉ giới hạn mệnh đề lỗi đọc mục, rồi bảo đảm gỡ qua handle và giữ thuộc tính. Trong đặc tả, G1 mô tả đúng đường gọi thẳng, G4 nói bộ bọc tự xử tệp chỉ đọc và dòng 119 quy bảo đảm cho `go_clone`. Dưới bộ bọc, `go_clone` gọi hàm thay thế được gắn tại `boc.py:55`. Hàm đổi tên clone rồi truyền `_go_chi_doc` cho `shutil.rmtree` (`:37–45`). Nếu callback nhận tệp chỉ đọc, nó chạy `os.chmod` trước khi thử gỡ lại (`:32–34`). Cờ chỉ đọc của đối tượng dùng chung qua hardlink vì thế có thể bị bỏ ở tên còn lại bên ngoài clone. Biên nhận vẫn có thể ghi `da_lam` nếu lần xoá lại thành công. Trường hợp lần xoá lại hỏng cũng có thể để lại cờ đã đổi. Đây là hành vi có sẵn ở B dưới bộ bọc. P2 vì đặc tả nhận bảo đảm đã đạt cho lệnh đang chạy theo lịch, còn sai khác là thuộc tính thật của tệp nằm ngoài bản được dọn.

Đã quét cùng lớp qua việc nhận symlink/junction ở gốc, phép đếm, lá reparse khi mở handle, thư mục con, hardlink Git và ngoài Git, đường đổi tên và lối dọn phần sót của bộ bọc. Đường trực tiếp giữ liên kết cấp đầu, lọc junction khi đếm và giữ cờ hardlink trong ca `m14d`. `OPEN_REPARSE_POINT` chốt tại lá, còn khe thay thư mục cha đã được khai là giới hạn ở dòng 72. Lời hứa “không theo junction” cũng cần nói rõ phạm vi nhận ứng viên và đếm. `nguon_chung` vẫn đọc metadata qua junction ở gốc, còn phép dò tuổi của bộ bọc có thể đọc vào junction bên trong cây. Hai đường đọc ấy có sẵn ở B. Worktree đi qua Git. Thư mục thường, bản sao lưu cũ và đường dọn `.dang-xoa-*` của bộ bọc giữ cơ chế cũ.

**Tái hiện cần Executor đo trên Windows.** Dùng cặp tên hardlink của tệp chỉ đọc trong fixture `c1` có sẵn ở `m14d`. Đo đường gọi thẳng và đường qua `boc.nap` trên NTFS với clone đủ D8. So nội dung, cờ chỉ đọc của tên ngoài, biên nhận và số phận clone. Dự kiến tên ngoài vẫn có dữ liệu, nhưng cờ chỉ đọc đổi khi callback của bộ bọc phải gỡ cờ để xoá tên trong clone. **KHÔNG ĐO ĐƯỢC** callback Win32 và sự thay đổi cờ ngoài trên lịch thật từ Linux. `m14` qua bộ bọc ở lượt này xác nhận gỡ và phục hồi. `m14d`/A3 xác nhận đường handle riêng.

**Vá theo lớp.** Giới hạn nhất quán mục tiêu, G1/G4, `pham_vi_e` và Issue #2100 vào đúng bước sử dụng handle, ghi trong giới hạn rằng bộ bọc hiện hành có thể đổi cờ hardlink ngoài và đọc qua liên kết khi quét. Câu chữ có thể dùng: “Khi gọi thẳng công cụ, bước gỡ clone qua handle giữ cờ chỉ đọc của tên hardlink bên ngoài. Lịch qua bộ bọc còn dùng callback đổi cờ khi thử lại.” Phạm vi bỏ bộ bọc thuộc #1997. Nếu một packet có thẩm quyền sửa bộ bọc và giữ bảo đảm này ngay trên lịch, đường thử lại phải dùng primitive xoá theo handle giữ nguyên thuộc tính thay cho callback đổi cờ. Khoá cả hai đường bằng phép đo trên.

### F02 · P3 · `nghiem-thu-khong-phu-tung-chot` · Biên nhận lỗi đọc mục

G6 nói `m12m` khoá kết quả `D8.doc` kèm thông điệp gốc qua `ghi_chu=str(ex)[:300]`. Mã hiện tại ghi đúng. Bộ kiểm chỉ so cặp trạng thái/mã qua `tt`, trạng thái của clone kế tiếp và sự tồn tại của các mục. Bỏ riêng đối số `ghi_chu` ở nhánh `D8.doc` trên bản sao rời cho `m12m` rc 0. Hai đột biến quét hiện có kiểm luồng bắt lỗi. A3(ii) chép đúng thân ca ấy nên cũng thiếu đối chứng cho trường này. Cùng lớp, `m14d` đã khoá đối tượng lỗi gỡ và `__cause__`, `m14` khoá kết quả và bản sao phục hồi, còn nhật ký A3 nền B cho thấy `loi`, `ban_va` và thông điệp gỡ WinError 5. Bổ sung so `ghi_chu` trên hai phép lỗi của `m12m` và dùng việc bỏ trường làm phản chứng. Mức P3 cho độ phủ nghiệm thu. Mã đóng băng hiện giữ đúng thông điệp.

## BẢNG SĂN

Mọi phép chạy đặt `TMPDIR` trong sandbox. Ba cây nguồn giữ nguyên. Các chỉnh sửa dùng bản sao `git clone --shared` trong `tmp/`, đã dọn sau khi chạy. Fixture dùng Git local với `GIT_ALLOW_PROTOCOL=file` và gh giả.

| Hướng | Lệnh hoặc đối chứng | Đầu ra thật |
|---|---|---|
| Nội dung và mode | Khối A1 dòng 86–98, thêm `TMPDIR` vào `env -i`, gọi với `cay-T B T noi-dung-r3.patch`, đối chứng thay T bằng B. | `A1 DAT d45db5d5c7190e3f5f1a35f2ad67a6640ccecd93`; `A1 DO: T co cay 8605b280a2c52697118ec85755b4cef10ad2307a, dung ra d45db5d5c7190e3f5f1a35f2ad67a6640ccecd93`. Cả hai rc 0. |
| Nhận symlink, junction và lỗi đọc mục | Trong `cay-T`, `python3 -B ops/don_rac_test.py --mot-ca <ID>` với `m12b_symlink_ra_ngoai` và `m12m_lien_ket_va_muc_khong_doc_duoc`. | Cả hai rc 0. Ca `m12m` kiểm hai đường lỗi và cho `z_dat` đi tiếp qua chốt D8. |
| Sao lưu, phục hồi, giới hạn gỡ và handle | Cùng lệnh cho `m14_sao_luu_phuc_hoi_du`, `m14b_sao_luu_trong_dich`, `m14c_doc_lai_lech_thi_giu`, `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`. | 5/5 rc 0. Phục hồi nội dung và manifest đạt, cùng các chốt gỡ hỏng và mock Win32. |
| Gỡ thật qua bộ bọc | `python3 -B <bản sao>/ops/don_rac_test.py --mot-ca m14_sao_luu_phuc_hoi_du`. Giữ fixture, dùng `chen` nạp `boc.nap(sys.argv[1])` và truyền `--goc-clone` trỏ gốc fixture. | `m14 boc.nap rc=0`, gồm `da_lam`, có `ban_va`, clone biến mất, phục hồi đúng nội dung. |
| Quét lại qua bộ bọc | Cùng cách nạp với `--mot-ca m12m_lien_ket_va_muc_khong_doc_duoc`, giữ ba phép sẵn có. | `jc rc=0 biên nhận=True z_dat còn=False`; `lstat rc=0 biên nhận=True z_dat còn=False`; `is_dir rc=1 biên nhận=False z_dat còn=True`; `PermissionError: [Errno 13] gia`, `boc.py:170`, rc ca 3. |
| Phản chứng thông điệp D8.doc | Chạy lại `m12m` trực tiếp trên bản sao chỉ bỏ `ghi_chu=str(ex)[:300]` tại nhánh `D8.doc`. | `git diff --numstat` cho `1 1 ops/don_rac.py`. `m12m bỏ ghi_chu rc=0`. |
| Đột biến theo chốt | `python3 -B manh.py cay-T tmp/wp2100-l3-ra.jsonl m12m,m14,chi_doc,theo_,quet_` với bốn luồng có sẵn. | rc 0, 6 ca rc 0, 19/19 `GIET`. Bỏ lọc junction: `junction c7: gọi 6/3`. Bỏ bắt lỗi lstat: `junction c8: gọi 1/3`. Hai `quet_*` báo `PermissionError` ở `_l` và `_dg` tương ứng. |
| Danh sách Linux bắt buộc | `python3 -B -` so ID và hạng trong `linux-r3.jsonl` với registry T, đối chiếu mảnh vừa chạy. Bỏ một DB và đổi một DB khác thành `SONG_SOT` trong dữ liệu đọc. | `CA 98 đạt 98`, `DB 264 đạt 264`, `TK 7 đạt 7`, thiếu/thừa/trùng/sai đều 0. Mảnh đo lại khớp 6 CA và 19 DB. Âm A2 báo `DB 263 đạt 262 thiếu 1 thừa 0 trùng 0 sai 1`. |
| Định danh và phản chứng A3 | `git apply --cached --include=ops/don_rac_test.py` bản vá wp2056 r4 rồi áp `kiem-windows-r3.patch`; kiểm `git write-tree`, thân ca bằng AST, và đọc tám mã trong log qua `python3 -B -`. | Blob `6527ac9d…` thành `f59b330d…`, tree `d877360a…`/ `6cfbb64e…`, thân ca giống nguyên văn. Ba vế log gốc `(True, True, True)` cho cách ly, mã và WinError. Bỏ `ten_may=khop` đỏ cách ly. Đổi mã B của m12m hoặc bỏ m14e đỏ danh sách. Đổi WinError 5 thành 32 đỏ nhận dạng lỗi. |
| Kiểm nhẹ | `PATH="$TMPDIR" <Python tuyệt đối> -B cay-T/ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am`; `python3 -B -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py`; `git -C cay-T diff --check B T`. | `ci1 rc=0`, Ruff 0.17.8 đúng bản CI, `All checks passed!`, diff-check rc 0. |

## BẢNG ĐO

| Mục | Đối chiếu |
|---|---|
| G1 | `xoa_chi_doc` mở `DELETE=0x10000`, share 7, `OPEN_EXISTING=3`, `OPEN_REPARSE_POINT=0x200000`, dùng lớp 21, `DWORD(0x13)` dài 4 và đóng handle hợp lệ trong `finally`. Nếu mở hỏng thì ném WinError ngay. Đường trực tiếp có fixture hardlink, symlink, thư mục và junction trong nhật ký Windows. Cụm “mọi tệp chỉ đọc” ở giới hạn chỉ nên dùng cho trường hợp cờ chỉ đọc là trở ngại; API và quyền xoá vẫn phải cho phép, như nhánh lỗi phụ đã khai. Phạm vi bộ bọc ở F01. |
| G2 | `la_lien_ket` gọi đúng một `lstat`, trả cờ symlink hoặc tag junction `0xA0000003`, và để nguyên `OSError`. `dem_tep` cắt `ds[:]` trước xuống tầng, bỏ thư mục con ném lỗi và cộng `len(ts)`. Tên liên kết tệp có thể tính là một tên trong cây, đích ở ngoài không được đếm. `go_clone` chỉ tính `con` một lần sau các điều kiện nền, kiểu, tiền tố và tên đã thử. Mỗi lần gọi helper tăng tập thêm đúng một tên, nên tối đa `con` lần gọi helper và `con+1` lần gọi rmtree. Tên lặp, hết ngân sách hoặc điều kiện sai ném lỗi của lần đó. `raise ex from phu` giữ đúng đối tượng gốc và lỗi phụ trong `__cause__`. Mã Linux ném nguyên lỗi quyền mà không đếm hoặc gọi helper. |
| G3 | Chỉ thay đường nhận ứng viên và đường gỡ clone. `g.is_dir()` và `g.iterdir()` ở ngoài khối bắt lỗi, đúng giới hạn. Các chốt giữ theo D8, lượt khô, ngưỡng dung lượng và sao lưu/đọc lại trước gỡ giữ thứ tự ở B. Clone sạch có thể không tạo `ban_va`. Worktree đi `git worktree remove`, thư mục thường và dọn backup cũ giữ lối cũ. Lỗi gỡ ghi `loi`, giữ `ban_va` nếu đã tạo và thông điệp lỗi gốc tối đa 300 ký tự. `__cause__` thuộc ngoại lệ Python. |
| G4 | `rmtree(p)` gọi đúng một đối số. Lỗi đổi tên dùng đường clone gốc hoặc dạng có tiền tố `\\?\`, lỗi sau khi đổi tên dùng `.dang-xoa-*`. Các tên đó không khớp tiền tố `str(p)+os.sep`. `m14` qua bộ bọc đạt. `nguon_chung` quét trước khi xử lý ứng viên đầu, kể cả đường worktree, ngoài khối bắt lỗi ở dòng 203. `q.is_dir()`, kiểm và đọc `.git`/alternates ở trước khối đó. Giới hạn không có biên nhận khi lỗi thoát tại đây khớp ca. Ảnh hưởng thuộc tính ngoài clone ở F01. |
| G5 | Ca `m14d` chốt đúng 2/3/5 lần gọi, hai phép junction hoặc lỗi lstat dừng đúng 3 lần và so đối tượng lỗi. Ca `m14e` chốt chữ ký, cờ mở, disposition, chuỗi thành công/lỗi và đóng handle. Phần hardlink/junction Windows trong `m14d`, cùng symlink/thư mục thật trong `m14e`, có nhật ký A3. Trên Linux các phần Win32 tương ứng được mô phỏng. 12 + 3 đột biến `chi_doc_*` đều `GIET`. |
| G6 | Khối `try` bao `la_lien_ket`, `is_dir`, cả hai `resolve` và `.git.exists()`. Khi một trong các lời gọi đó ném `OSError`, `D8.doc` có thông điệp gốc, ứng viên không vào hàng gỡ, ứng viên còn lại vẫn theo D8. `BienNhan.co_loi` chỉ tính `loi`. Trên Linux ổn định, ứng viên đọc được đi cùng đường gỡ như B. Linux chủ ý đổi lỗi thoát ra thành `D8.doc` tại bước nhận. Bốn đột biến liên kết/quét đều đỏ. Độ phủ trường thông điệp ở F02. |
| A1 | T đúng đạt, B ở vị trí T báo đỏ qua dòng in, đều rc 0 theo hợp đồng. Cả bốn blob và mode `100644` khớp bảng. |
| A2 | Hồ sơ r3 đủ `98/98`, `264/264`, `7/7`. Phép bỏ mục/đổi hạng đỏ. Đã chạy lại các ca yêu cầu, mảnh đột biến nhắm đích, ci1 với PATH không Git, ruff và diff-check. `tl.py --selftest`, CI, connector và `full_mutant_audit` sau lease chưa chạy trong phiên này. M9 đòi full mutant audit cho packet này. |
| A3 | T đúng blob gốc trong phép (i), cả hai mã 0. Phép (ii) dùng đúng test `f59b330d4d90dce5d659b95ce99babada84502f9`, dựng bằng hai bản vá và giữ nguyên thân m12m. B lần lượt `3,0,3`, T `0,0,0`. B `m14` ghi trực tiếp `winerror=5`, biên nhận `loi` cùng `ban_va`. Mã B `m12m` của r3 có thể đỏ vì `z_dat`, đúng giới hạn đặc tả. Ca junction r2 chỉ có một ứng viên qua junction và đã báo `rc=4 mong 0` với B, T rc 0. Phép đỏ hồ sơ A3 đã kiểm riêng từng vế ở Bảng săn. |

## CHỐT WINDOWS

ADR-0060 áp theo ADR-0062 N1. M3 bước 1 không khớp vì nội dung duyệt B..T sửa hai tệp Python. Bước 2 khớp vì `windows: required` và dòng mới chứa `os.name`, `os.sep`. `_phan_loai_windows` trả `required` cả có và không có dòng khai. Dừng phân loại ở bước 2.

Nhật ký A3 ghi một lần dựng trên ASUS-LAPTOP, Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5, cp1258, `PYTHONUTF8=[]`. Trước các ca có `cach_ly DAT may=ASUS-LAPTOP ten_may=khop gh rc=0 git rc=128 fatal: transport 'https' not allowed`. Cây, blob và tám mã khớp. Hồ sơ trước lease đủ dữ liệu A3 trên máy đã được giao. M3(a) **chưa xanh** vì bộ kiểm gốc B có lỗi setup và nhật ký A3 chỉ chạy tập con, một phần với bộ kiểm tương thích từ wp2056. Dừng xét cổng ở (a), chưa xét (b)/(c). Chốt hay miễn M3 trước merge thuộc chủ kho, neo SHA H theo đặc tả.

**KHÔNG ĐO ĐƯỢC** tại Linux: lượt lịch qua bộ bọc thật trên Windows và biến đổi cờ hardlink ở F01, ACL thật của mục không đọc được, cách ly từ tiến trình Windows tại chỗ, tài khoản thiếu quyền symlink, ổ ngoài NTFS, Windows cũ và ứng viên sau lease. Bằng chứng Windows trong lượt này là đối chiếu mã, cây dựng lại và đọc nhật ký ASUS.

## GHI NHẬN

- Kích thước đúng `69 5 ops/don_rac.py`, `237 1 ops/don_rac_test.py`: hai tệp, +306 dòng. Classifier `_tinh_lop_tu_write_set` cho `sensitive`, khớp lời khai. Cặp ngưỡng ADR-0053 là 6 tệp/+450 dòng. Không cần nâng trần.
- Nguồn và quyền. Bản chụp #2100, sổ tách wp2056 và verdict tiền nhiệm khớp việc tách, Executor/Reviewer và quyền đo ASUS hoặc DESKTOP đang bật. Phần bộ kiểm Windows chung đi #2101. Mã trong kho giữ các chốt D8 và không thay thẩm quyền E4/E5. Hồ sơ phiên này chưa có lease, phê chuẩn băm hay thẩm quyền merge. Với thông tin của packet, chưa có căn cứ tự đóng băng theo QĐ2 của ADR-0067; quyền cấp lease và quyết/miễn M3 cần đúng căn cứ được đặc tả nêu. Trạng thái Issue từ xa, metadata sổ Q6 và ref vừa fetch **KHÔNG ĐO ĐƯỢC** offline.
- Kế thừa. Mười lớp r4 khai khớp hai lớp nguồn wp1962 và tám lớp mang từ wp2039 qua wp2056, cộng các bản ghi Q5 của wp2056 và áp đúng hai lần theo Q3. `phan-loai-loi-va-trang-thai-tung-ung-vien` có 5 lần tại wp2056 và vào đây với 2. Hai sổ xét lại của wp2100 khớp slug và lượt 1/2. Lớp này đóng ở lượt 3 nên dừng ở 4 lần tại wp2100. Hai lớp đang mở lần này đều ở lần xuất hiện thứ ba theo Q4. Tỷ lệ đóng theo lớp là 1/3 rồi 2/2, chưa có hai chuyển tiếp liền dưới 50%.
- Trần và dừng. Hai OID khai ADR-0053/0055 nằm trên first-parent `origin/master` cục bộ. Theo ADR-0069 Q2, trần là 5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi Codex mỗi revision đặc tả và 3 revision có verdict thông thường. R1 bị cắt, có thể tính là lời gọi theo ADR-0052 và chưa thành verdict. R2/R3/R4 là ba revision có verdict. Lượt này dừng theo giới hạn giao việc. Quyết định cho phần còn lại theo ADR-0069 Q3, không tiếp tục review trong lần giao này.
- Đã xác nhận các checkout đầu vào sạch và HEAD giữ nguyên. JSON Q5 được kiểm bằng `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc dac_ta-2.json`. Tệp `ket-qua.json` là bản sao nguyên byte của `dac_ta-3.json`.
