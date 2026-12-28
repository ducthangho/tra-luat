verdict: changes_requested
reviewed_sha: 4307dfa1a12ef3a722dfec074f6f5443e9dd0d8b
spec_sha256: 3a658f61bb07a5e0c217dd55568067587b7fef08456a62df79b1d5a32882dd9b

# wp2100 r2 · Review đặc tả lượt 1

Còn **1 P2 và 2 P3**. Một lỗi đọc metadata trong vòng quét có thể dừng cả lượt `may` trước khi ghi biên nhận. Ca `m12m` đang che chỗ ném lỗi đầu tiên.

Reviewer độc lập OpenAI Codex, GPT, Codex CLI, transport máy. Linux 6.18.44, Python 3.13.18, Git 2.43.0. SHA đầu vào khớp, SHA-256 của đặc tả khớp cả tệp làm việc và blob ở commit. Cây commit đặc tả là `9ad0f41fe37744a83febe547d8679ebb0f898af1`. SHA-256 bản vá là `f44d769a3a85c4f664f0549f98e3c0db8938353ff2d0873556f12feb6ee51d97`. Cặp dựng trước lease là B `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`, và T `4b9b216cea47a770b4955590897e8a8064f1dff6`, tree `63bcba313761aea12656c2d670923b6a6ac93d10`. T có đúng một cha là B.

## BẢNG LỚP

| class_slug | Finding | Trạng thái, mức cao nhất | Số lần tính trong wp2100 |
|---|---|---|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 | Mở, P2 | 3 (2 kế thừa + lượt này) |
| `mo-ta-ngoai-le-bo-boc` | F02 | Mở, P3 | 1 |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | F03 | Mở, P3 | 1 |

## FINDING

### F01 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien`

G6 hứa ghi `giu / D8.symlink` khi đọc metadata của ứng viên gặp `OSError`. Nhưng `ops/don_rac.py:674` gọi `p.is_symlink()` trước `la_junction(p)`. Trên CPython 3.13, `Path.is_symlink()` đọc metadata qua `Path.lstat()` rồi `os.stat(..., follow_symlinks=False)`. Lỗi quyền như `PermissionError(13, ...)` thoát qua lời gọi này trước khi vào `except OSError` ở `la_junction`. Hai đường bọc ứng viên của `boc.py` được gọi sau vòng quét nên cũng không bắt được lỗi này. Trên máy chạy lịch, chỉ một mục không đọc được metadata là đủ làm các clone đủ điều kiện khác không được xử lý. Lượt kết thúc thiếu cả biên nhận tổng lẫn mục `giu` cho ứng viên lỗi. B đã có đường thoát này và r2 khai G6 đã chữa nó.

**Tái hiện.** Giữ fixture `m12m`, ở phép `nem=True` để `Path.is_symlink` thật chạy và đưa cùng lỗi quyền vào hai lối đọc metadata của ứng viên, `os.lstat` và `os.stat(..., follow_symlinks=False)`. `m12m` gốc ép `Path.is_symlink` thành `False` ở cả hai phép mô phỏng. T nguyên mã trả `DO:m12m_junction_ra_ngoai:rc=1 mong 0` và `PermissionError: [Errno 13] gia`, mã ca 3. Đổi thứ tự hai vế trên bản sao cho `m12m` sửa và `m12b` cùng mã 0. Mô phỏng trên Linux. **KHÔNG ĐO ĐƯỢC** ACL và mã lỗi Win32 cụ thể trên ASUS. Phép Windows cần làm là cho cùng tiến trình đọc được danh sách gốc nhưng không đọc được metadata của một ứng viên, có thêm một clone đủ điều kiện, rồi kiểm biên nhận `giu` của mục lỗi và việc xử lý clone còn lại.

**Vá theo lớp.** Phân loại ứng viên từ một kết quả `lstat` dùng chung cho loại tệp và reparse tag. Xử lý lỗi ngay tại phép đọc đó. Giữ nhánh lỗi của `dem_tep` và nhánh nối lỗi trong `go_clone`. Đối chứng tối thiểu trước khi gom về một phép đọc là `if la_junction(p) or p.is_symlink():`. Giữ `Path.is_symlink` thật ở phép `nem=True` và kiểm cả hai đường đọc metadata tương ứng với phiên bản Python. Cập nhật các đột biến theo neo mới. Đã quét phần còn lại của lớp: `dem_tep` chặn xuống junction và thư mục con lỗi bằng cùng `la_junction`. Các nhánh thoát của `go_clone` và `xu_ly_git` giữ lỗi quyền của lần gỡ bị chặn và giữ `ban_va` nếu đã có.

### F02 · P3 · `mo-ta-ngoai-le-bo-boc`

G4 gọi chính xác tên trong lỗi đổi tên là `str(p)`. `boc.py:27` và `boc.py:43` gọi `os.rename(dai(p), dai(moi))`. Với đường ổ đĩa cục bộ trên Windows, tên nguồn truyền vào có thể mang tiền tố `\\?\`, như đối chứng mô phỏng r1 ghi `rename \\?\C:\goc\clone same error True`. Đây là sai cách diễn đạt. Cả tên gốc dạng thường lẫn dạng mở rộng đều bị chốt dưới clone từ chối, cũng như tên `.dang-xoa-*`. Mô tả G4 theo hai giai đoạn của bộ bọc, cho phép dạng đường dẫn mà `dai` trả về.

### F03 · P3 · `mo-ta-pham-vi-bo-kiem-trong-issue`

Nguồn `ISSUE-2100.md` vẫn ghi trong tệp kiểm «chỉ hai ca `m14d`, `m14e` và các đột biến `chi_doc_*`». G6 và bản vá còn thêm `m12m`, thêm `theo_junction` và đổi `theo_symlink`. Hai đường dẫn trong write set khớp, và phần kiểm bổ sung phục vụ chốt junction của packet. Đồng bộ giới hạn mô tả bộ kiểm trong nguồn giao việc với G6.

## BẢNG SĂN

Lệnh từ gốc sandbox, với `TMPDIR="$PWD/tmp"`, Git chỉ dùng giao thức file. Các phản chứng sửa tệp dùng `git clone --shared`. Nhật ký mới nằm trong `tmp/wp2100-*.log` và `tmp/wp2100-ra.jsonl`.

| Hướng | Lệnh hoặc phép đối chiếu | Đầu ra thật |
|---|---|---|
| Cây đúng và cây sai | Khối Bash A1 trong `tmp/wp2100-a1.sh`, truyền thêm `TMPDIR` vào `env -i`; chạy với T rồi B ở đối số ứng viên. | `A1 DAT 63bcba313761aea12656c2d670923b6a6ac93d10`; `A1 DO: T co cay 8605b280a2c52697118ec85755b4cef10ad2307a, dung ra 63bcba313761aea12656c2d670923b6a6ac93d10`. Cả hai rc 0. |
| Quét gốc và đường liên kết | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ID>` với `m12b_symlink_ra_ngoai` và `m12m_junction_ra_ngoai`. | Cả hai rc 0. |
| Lỗi metadata ở bước đầu | `python3 -B tmp/wp2100-lstat/ops/don_rac_test.py --mot-ca m12m_junction_ra_ngoai` trên ca chỉnh như F01, chạy với mã T và với hai vế đổi thứ tự. | Mã T: `rc=1 mong 0`, `PermissionError: [Errno 13] gia`, ca rc 3. Đổi thứ tự: `m12m` rc 0, `m12b` rc 0. |
| Sao lưu, đọc lại và biên nhận | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ID>` cho `m14_sao_luu_phuc_hoi_du`, `m14b_sao_luu_trong_dich`, `m14c_doc_lai_lech_thi_giu`. | 3/3 rc 0. |
| ABI và số lần thử | Cùng lệnh cho `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`. | 2/2 rc 0. |
| Phản chứng từng chốt | `python3 -B manh.py cay-T tmp/wp2100-ra.jsonl m12m,m14,chi_doc,theo_` (4 luồng). | 6 ca lọc đều rc 0, 17/17 đột biến `GIET`. `chi_doc_dem_qua_junction`: `junction c7: gọi 6/3`; `chi_doc_dem_nem_loi_lstat`: `junction c8: gọi 1/3`, lỗi `lstat giả`; `theo_junction`: `nem=False gỡ đích junction ngoài gốc`. |
| Bộ bọc thật qua fixture | `python3 -B tmp/wp2100-wrapper/ops/don_rac_test.py --mot-ca m14_sao_luu_phuc_hoi_du`, ca cũ dùng `chen` gọi `boc.nap` với `--goc-clone` cho fixture. | `m14 boc.nap rc=0`, gồm kiểm `da_lam`, có `ban_va`, clone biến mất và phục hồi đúng nội dung. |
| A2 thiếu mục hoặc sót đột biến | `python3 -B -` so ID, chỉ số, hạng của `linux-r2.jsonl` với đăng ký trong T. Thay một hạng hoặc bỏ một dòng trong dữ liệu đọc. | Thiếu/thừa/trùng/sai đều 0 cho 98 ca, 262 đột biến, 7 tự kiểm. Thay bằng `SONG_SOT`: một hạng sai. Bỏ một dòng DB: thiếu 1. |
| A3 dựng và bác chứng cứ sai | `git apply --cached` phần bộ kiểm của r4 rồi áp `kiem-windows-r2.patch`; `git write-tree` trước và sau thay blob công cụ B bằng T. `python3 -B -` kiểm tám mã và dấu cách ly trên bản đọc nhật ký. | Blob kiểm `6527ac9d…` → `2b5ec247…`; hai tree `284217d9…`, `a4735e40…`; diff thân `m12m` rc 0. Nhật ký gốc đạt cả ba đối chiếu. Bỏ `ten_may=khop`, thay `winerror=5` hoặc đổi `m12m` B thành 0 thì từng vế tương ứng đỏ. |
| Kiểm nhẹ Linux | Python tuyệt đối với `PATH="$TMPDIR"` cho `--mot-ca ci1_mau_dang_ky_duong_va_am`; `python3 -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py`; `git -C cay-T diff --check HEAD^ HEAD`. | `ci1` rc 0; Ruff 0.17.8, `All checks passed!`; diff rc 0. |

## BẢNG ĐO

| Mục | Đối chiếu |
|---|---|
| G1 | `xoa_chi_doc` giữ cách mở `kernel32` của r4, chỉ xin `DELETE`, cờ `0x200000`, lớp 21, DWORD `0x13` dài 4 byte, đóng handle trong `finally`. Gỡ lại bắt đúng `PermissionError` và giới hạn theo tên của `rmtree`. Không thêm `chmod` vào công cụ. Ca Windows kiểm hardlink ngoài giữ cờ, symlink tệp giữ đích, lỗi khi thử mở thư mục, và junction con giữ tệp ngoài. |
| G2 | `dem_tep` cắt `ds` trước khi xuống, mặc định `os.walk` không đi vào symlink thư mục. `la_junction` trả True khi lỗi hoặc đúng tag `0xA0000003`. Sau lần đếm, vòng thử gọi tối đa `con+1` lượt `rmtree`, có thể dừng trước vì tên lặp hay ngoài phạm vi. Ngoài Windows, tên sai kiểu hoặc sai tiền tố đều ném lại trước phép đếm. Lỗi phụ nối bằng `raise ex from phu`. `os.walk` có thể bỏ qua thư mục không quét được và làm ngân sách nhỏ hơn. |
| G3 | Chỗ gọi gỡ clone và chốt ứng viên là hai điểm đổi trên đường dùng thường. Worktree vẫn qua Git, thư mục thường dùng lối cũ. Trước gỡ clone có D8, lượt khô thoát sớm, `sao_luu_git` chỉ chạy khi có thay đổi và phải đọc lại thành công. `loi` mang thông điệp gỡ gốc tối đa 300 ký tự và `ban_va` nếu có, `da_lam` sau khi gỡ thành công. Clone sạch có `ban_va=null`. Chốt ứng viên áp cả Linux và có lỗi F01. |
| G4 | Lời gọi một đối số đạt với bộ bọc. Bộ bọc đổi sang `.dang-xoa-*` rồi dùng callback xử lý chỉ đọc và dạng đường dẫn dài. Nếu đổi tên lỗi, tên nguồn nằm ngay ở gốc clone đang gỡ, dưới dạng thường hoặc dài. Nếu gỡ lỗi sau đổi tên, tên mới nằm cạnh clone. Cả hai đều thoát nguyên lỗi ở `go_clone`. Sai mô tả tên nguồn là F02. |
| G5 | Nhánh hạn 3 tệp và chốt 10, lặp tên, ngoài clone, POSIX, `None`/bytes, danh tính lỗi và `__cause__` đều có mặt. `m14d` dùng junction thật ở c1/c7/c8 trên Windows, Linux thay c7/c8 bằng thư mục cùng lstat giả. `m14e` kiểm chữ ký, lỗi mở/lỗi đặt disposition, đóng handle và symlink như khai. So với r4, `m14e` gọi `symlink_to` trực tiếp, phù hợp với việc chuyển helper `tao_symlink` sang #2101. 15 đột biến `chi_doc_*` đúng phân nhóm 12/3. |
| G6 | Junction tĩnh nhận đúng mã giữ. `m12b` và phép junction của `m12m` làm đỏ riêng vế tương ứng. Phép lỗi `lstat` của `m12m` gốc cưỡng bức `is_symlink` trả False, nên lọt F01. Bộ kiểm A3(ii) chép cùng thân ca, có cùng giới hạn. |
| A1 | Hai cặp blob/mode đều đúng. Đọc kết quả theo dòng `A1 DAT` / `A1 DO` như đặc tả. T sai cây đỏ dù mã 0. Khối nguyên văn dùng `env -i`, nên phép đo đưa `TMPDIR` qua riêng để các clone tạm nằm trong sandbox. |
| A2 | Số ca và đột biến đúng tập đăng ký, mẫu chạy lại khớp sổ đầy đủ. Từng mục thiếu, sai hạng hoặc không đạt làm đỏ. `ci1`, Ruff ghim và diff đạt. `scripts/tl.py --selftest`, CI, connector và full mutant audit trên SHA sau cấp lease **CHƯA CHẠY** trong lượt này. |
| A3 | Nhật ký khớp số đo và định danh của cặp dựng. Có đủ tám mã thoát và đầu ra hai lượt khác 0. Phản chứng sửa chữ điều kiện cách ly, nguyên nhân của `m14` và mã `m12m` bị bác. Thiếu phép đo đường lỗi metadata thật như F01. |

## CHỐT WINDOWS

M3 bước 1 không khớp vì đây là diff mã. Bước 2 khớp vì đặc tả khai `windows: required` và diff mã Python thêm `os.name`, `os.sep` và `encoding=`. Classifier trả `required`, dừng phân loại ở bước 2.

A3 ghi một lượt trên ASUS-LAPTOP, Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5, cp1258, `PYTHONUTF8=[]` trước phép đo. Trước các ca có `cach_ly DAT may=ASUS-LAPTOP ten_may=khop gh rc=0 git rc=128 fatal: transport 'https' not allowed`. Trên T nguyên, `m14d` và `m14e` cùng 0. Cặp dùng bộ kiểm r4 cộng m12m ghi B `3, 0, 3`, T `0, 0, 0` theo thứ tự `m14, m12b, m12m`. `m14` B ghi đầy đủ WinError 5 tại `.git/objects`, có `ban_va` và mục `loi`. Hai tree chồng bộ kiểm dựng lại trùng nhật ký.

**M3(a) chưa xanh.** Bộ kiểm bắt buộc trên cây B nguyên còn lỗi dựng fixture Windows, và hồ sơ kèm theo chỉ có tập ca A3 với bộ kiểm ghép ở lượt đầu cuối. Dừng đánh giá M3 ở (a). Thẩm quyền quyết hoặc miễn M3 thuộc chủ kho và phải neo SHA H. A3 có bằng chứng trên chính máy ASUS. Chỉ đọc nhật ký ở Linux. **KHÔNG ĐO ĐƯỢC** cách ly thực tế của phiên Windows, junction/ACL/Win32 native, tài khoản thiếu quyền symlink, Windows cũ hay ổ khác NTFS, và bộ bọc trên Windows với đường dẫn dài.

## GHI NHẬN

- Hai điểm từ r1. Chốt junction tĩnh ở gốc đã có và có phép đo bản địa lẫn đột biến; xử lý lỗi metadata của cùng chốt còn F01. Nhật ký r2 đã có `ten_may=khop` cùng tên máy và mã thoát như A3 yêu cầu.
- Tiền nhiệm. Phần đếm qua junction của F02 wp2056 đã sửa; cùng lớp còn hở ở bước quét F01 lượt này. F08 đã sửa trong docstring và G1/G3/giới hạn. F03 và bộ kiểm Windows chung sang #2101. Sổ tách ghi chủ kho cho dùng ASUS hoặc DESKTOP khi ASUS tắt, và phép này dùng ASUS. Tài liệu cục bộ xác nhận phân bổ; metadata remote **KHÔNG ĐO ĐƯỢC**.
- Phạm vi và giới hạn. Thay đổi không nới đối tượng dọn, thêm giữ ở vòng quét trước cả phân biệt clone/thư mục thường. Những giới hạn #1997, #2101 và quyền symlink đúng phạm vi. Bộ bọc tự đổi cờ bằng callback như ở B và có thể đọc metadata nguồn dùng chung khi quét gốc, gồm đường qua junction trước khi xử từng ứng viên. Các bước D8 sẵn có, như kiểm tuổi và sao lưu, nằm ngoài phép đếm của `go_clone`; tuyên bố cắt junction ở đây áp cho vòng nhận ứng viên và phép đếm. Khe thay thư mục cha đã được đặc tả ghi rõ. Phép thử mới cho các hướng này cần do Executor thực hiện nếu mở rộng phạm vi.
- Kích thước và thẩm quyền. Classifier write set trả `sensitive`. Diff là `56 2 ops/don_rac.py` và `222 1 ops/don_rac_test.py`, hai tệp, +278 dòng, dưới ngưỡng ADR-0053 là 6/+450. Hai OID ADR-0053/0055 có trên first-parent `origin/master` cục bộ. Hai mode B và T đều `100644`. Chưa có căn cứ bất biến cho việc tự đóng băng theo QĐ2, cấp lease hay merge cho H. Write set không đổi luật D5, quyền E5 hay cơ chế lease/merge.
- Trần. Tập 10 lớp đủ điều kiện từ wp2056 kể cả lịch sử mang vào khớp 10 lớp khai; mỗi lớp bắt đầu với 2 lần. F01 nay là lần 3, cần dừng vá để xét lại cách làm và ghi sổ mới neo `lop=phan-loai-loi-va-trang-thai-tung-ung-vien loai=dac_ta luot=1` theo Q4/Q6. Chưa tới lần 5. Đây là verdict đặc tả đầy đủ thứ nhất của wp2100, chưa có chuyển tiếp để tính hội tụ. Lời gọi r1 bị cắt được xét theo ADR-0052 cho ngân sách lời gọi trên r1. Q2 cho tối đa hai lời gọi đặc tả mỗi revision, ba revision có review thông thường, năm vòng và năm lời gọi Codex cho review mã. Chưa có bằng chứng chạm trần của wp2100.
- Ba cây đầu vào sạch và giữ nguyên HEAD. `dac_ta-1.json` chứa bản ghi Q5, và `ket-qua.json` là bản sao nguyên byte.
