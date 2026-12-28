verdict: approve
reviewed_sha: c159dfb6d165f2b72c48e1e0848bcac6b85bc1ac
spec_sha256: 6edcc7016cad6b7c7ab12dc1185a4c0417ac1f7c59e60cef8a32db03779a4d55
reviewed_tree: 9e897cbd9af6ff5d2e811cb166d9b6d62abfb345

# wp2100 r5 · review đặc tả lượt 4

OpenAI Codex, GPT-6, Codex CLI, transport máy. Executor Antigravity, điều phối Claude. Phiên độc lập trên Linux x86_64, Python 3.13.18, Git 2.43.0. HEAD, SHA-256 của blob đặc tả ở HEAD và SHA-256 của tệp làm việc khớp định danh giao. Mẫu trước lease dùng B `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`, và T `da91ff43628bc4581a2a5d54eec4d72a963753f5`, tree ghi ở trên. B là cha trực tiếp của T.

0 P0, P1, P2 mở. Còn một P3 về lời khai mức độ thay đổi của đường qua bộ bọc. Kết luận áp cho đặc tả và nội dung đã đóng băng. Cổng Windows để merge còn ở M3(a).

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 3 | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 · `xoa-tac-dong-dich-lien-ket` | **ĐÃ VÁ THẬT** | Diff r4/r5 bỏ G4 và khoanh toàn bộ mục tiêu, `pham_vi_e` và bản chụp Issue #2100 vào gọi thẳng. So hai bản vá cho thấy blob công cụ vẫn `6c704543…`. `m14d` và `m14e` gọi thẳng đều rc 0 trên Linux. Ca `m14` qua `boc.nap` đạt rc 0 trên cả B và T. Đọc `boc.py:32–55` xác nhận đường cũ đổi cờ rồi thử lại, có thể đổi cờ của hardlink ngoài. R5 khai rõ điều đó và chuyển phần hành vi này sang #1997. Cờ trên NTFS qua bộ bọc thật chỉ đối chiếu bằng mã. |
| F02 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | `m12m` rc 0. Mutation `quet_mat_loi_goc` bỏ đúng đối số `ghi_chu`, bị `GIET` với biên nhận D8.doc có `ghi_chu: ''`. Dòng so thông điệp áp cho cả hai phép lỗi `lstat` và `is_dir`. Dựng lại bộ kiểm A3(ii) cho đúng blob và thân `m12m` trùng nguyên văn T. |

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Lần tính theo Q4 |
|---|---|---|---|
| `xoa-tac-dong-dich-lien-ket` | F01 lượt 3 | Đóng | 3, gồm 2 kế thừa và lượt 3 |
| `nghiem-thu-khong-phu-tung-chot` | F02 lượt 3 | Đóng | 3, gồm 2 kế thừa và lượt 3 |
| `mo-ta-ngoai-le-bo-boc` | F01 lượt 4 | Mở P3 | 1 lần tính, ở lượt 1. Có finding lượt 4, verdict approve nên Q4.1 không cộng lần. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 lượt 1–2 | Đã đóng ở lượt 3 | 4, gồm 2 kế thừa và lượt 1–2 |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | F03 lượt 1–2 | Đã đóng ở lượt 3 | 2 |

Bản ghi Q5 mang ba dòng liên quan đến finding lượt này và lớp mở ngay lượt trước, theo khuôn máy kiểm.

## FINDING

### F01 · P3 · `mo-ta-ngoai-le-bo-boc` · Phạm vi của câu “không gỡ thêm gì so với B”

`ops/specs/wp2100-r5.md:122` nói đường qua bộ bọc “không gỡ thêm gì so với B”. Mã gỡ của bộ bọc đúng là giữ cơ chế cũ. Tổng kết quả của cả lượt có thể khác. Ở B, lỗi quyền ném ra khi nhận ứng viên chấm dứt lượt trước vòng xử lý. T giữ riêng mục lỗi ở `ops/don_rac.py:673–689`. Nếu lần quét riêng `nguon_chung` của bộ bọc sau đó thành công, T tiếp tục và có thể gỡ clone khác đã đủ D8, trong khi B đã dừng trước clone ấy. Đây là chính thay đổi ở bước nhận ứng viên mà mục *Giới hạn đã biết* dòng 73 đã nêu. “Lợi ích … chỉ tới hai máy khi lịch bỏ bộ bọc” ở cùng dòng nên nói rõ đang chỉ lợi ích của **gỡ qua handle**.

Đã đối chiếu cùng lớp ở mục tiêu, dòng 54, giới hạn dòng 73–75, `ngoai_pham_vi`, `pham_vi_e` và bản chụp #2100. Lời khai về tên lỗi đổi tên, tên sau đổi tên, cờ chỉ đọc và chỗ `nguon_chung` có thể làm cả lượt dừng phù hợp với mã. `m14` qua bộ bọc trên cả B/T xác nhận đường gỡ bình thường. Không thấy đường làm yếu chốt đủ điều kiện của bộ bọc. Mức P3 vì sai ở tóm tắt hành vi, các clone đi tiếp vẫn qua nguyên chốt D8 và sao lưu.

**KHÔNG ĐO ĐƯỢC trên Windows.** Phép đo Executor có thể thêm cho #1997 là dùng ca có hai mục như `m12m`, làm lỗi đọc mục đầu xảy ra đúng một lần trong bước nhận ứng viên rồi cho phép quét lại thành công, đối chiếu mã thoát, biên nhận và số phận clone thứ hai qua bộ bọc ở cả B và T. Lượt này dùng phép đo sẵn có và đọc mã. Câu đề xuất cho đặc tả: “Qua bộ bọc, cách gỡ và chốt gỡ giữ nguyên. Thay đổi ở bước nhận ứng viên có thể cho lượt chạy xét tiếp các clone đủ D8 nếu lần quét riêng của bộ bọc thành công.”

## BẢNG SĂN

Mọi lệnh chạy cục bộ, với `TMPDIR="$PWD/tmp"` và Git fixture chỉ dùng giao thức `file`. Các clone tạm dùng `git clone --shared`.

| Hướng | Lệnh đã chạy | Đầu ra thật |
|---|---|---|
| Neo định danh và nội dung | `git -C cay-kho rev-parse HEAD`, `git show HEAD:ops/specs/wp2100-r5.md \| sha256sum` trong kho, `sha256sum` tệp làm việc và bản vá, `git -C cay-T ls-tree HEAD^/HEAD` với từng ref | HEAD `c159dfb6…`, hai băm đặc tả `6edcc701…`, băm bản vá `148c49a4…`. Mode của hai tệp trên hai phía đều `100644`, blob lần lượt `d1afb9df…`, `f41f2553…`, `6c704543…`, `66cf85a0…`. |
| A1 và đối chứng sai cây | Khối A1 dòng 89–101, đưa `TMPDIR` qua `env -i`, gọi với kho T và đối số ứng viên lần lượt T, B | `A1 DAT 9e897cbd9af6ff5d2e811cb166d9b6d62abfb345`; `A1 DO: T co cay 8605b280a2c52697118ec85755b4cef10ad2307a, dung ra 9e897cbd9af6ff5d2e811cb166d9b6d62abfb345`. Cả hai rc 0, đúng hợp đồng đọc dòng in. |
| Nhận liên kết và lỗi đọc | Trong `cay-T`, `python3 -B ops/don_rac_test.py --mot-ca <ID>` cho `m12b_symlink_ra_ngoai` và `m12m_lien_ket_va_muc_khong_doc_duoc` | 2/2 rc 0. |
| Sao lưu, phục hồi, ABI và vòng gỡ | Cùng lệnh cho `m14_sao_luu_phuc_hoi_du`, `m14b_sao_luu_trong_dich`, `m14c_doc_lai_lech_thi_giu`, `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh` | 5/5 rc 0. |
| Đường gỡ qua bộ bọc | `python3 -B <bản sao>/ops/don_rac_test.py --mot-ca m14_sao_luu_phuc_hoi_du`. Dùng đúng fixture, thay lời gọi bằng điểm chèn có sẵn `chen` với `boc.nap(sys.argv[1])` và `--goc-clone` trỏ `work` của fixture. | `boc.nap B m14 rc=0`, `boc.nap T m14 rc=0`. Ca kiểm `da_lam`, `ban_va`, cây mất và dữ liệu phục hồi đầy đủ. |
| Phản chứng từng chốt | `python3 -B manh.py cay-T tmp/ra-r5.jsonl m12m,m14,chi_doc,theo_,quet_` qua 4 luồng có sẵn | rc 0. Mảnh có 6 CA rc 0, 20/20 `GIET`. `chi_doc_dem_qua_junction` báo `junction c7: gọi 6/3`, `chi_doc_dem_nem_loi_lstat` báo `junction c8: gọi 1/3`, `chi_doc_mat_loi_goc` báo mất lỗi gốc, `quet_mat_loi_goc` báo `D8.doc` có `ghi_chu: ''`. |
| Độ đầy đủ A2 | `python3 -B -` đọc `linux-r5.jsonl`, so ID, chỉ số và hạng với `CA`, `DOT_BIEN`, `TU_KIEM` của T. Bỏ ID 205 và đổi hạng ID 206 trong bản đọc. | Gốc 98 CA, 265 DB, 7 TK, thiếu/thừa/trùng/sai đều 0. Mảnh đo lại khớp 6 CA và 20 DB. Âm DB cho `seen 264 expected 265 missing 1 extra 0 duplicate 0 wrong 1`. |
| Cây và ca đo A3 | Trên clone rời, `git read-tree HEAD^`, `git apply --cached --include=ops/don_rac_test.py` bản vá r4 của wp2056, rồi `git apply --cached` `kiem-windows-r5.patch`. Đọc `git ls-files -s`, `git write-tree` hai phía và so thân ca bằng AST. | Blob kiểm `6527ac9d9317cec0c3de0a8690d2f3a83de64a23` thành `571e4ffa82f54f7b22aa9b0db61247267bbdd44a`. Hai tree `fc25a1acd38f057c7513ce4f38681b8f9d0fe151`, `adbe1c3deeabb370fb1b0003c541854ce7685092`. `m12m nguyen van: True`. |
| Đỏ từng vế hồ sơ A3 | `python3 -B -` đọc nhật ký ASUS, kiểm cách ly, tám mã theo từng pha và WinError 5 của `m14` B. Biến đổi từng vế trong bản đọc. | Gốc `(True, True, True)`. Bỏ `ten_may=khop` cho `(False, True, True)`. Bỏ mã m14e hoặc đổi mã m12m B sang 0 cho `(True, False, True)`. Đổi WinError 5 thành 32 cho `(True, True, False)`. |
| Kiểm nhẹ và classifier | Python tuyệt đối với `PATH="$TMPDIR"` chạy `--mot-ca ci1_mau_dang_ky_duong_va_am`, `python3 -B -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py`, `git -C cay-T diff --check HEAD^ HEAD` và gọi hai classifier của kho | `ci1 rc=0`, Ruff `0.17.8`, `All checks passed!`, diff-check rc 0. Review class `sensitive`, Windows `required` kể cả khi bỏ dòng khai, M9 `True`. |

## BẢNG ĐO

| Mục | Đối chiếu |
|---|---|
| G1 | `xoa_chi_doc` dùng `kernel32`, quyền `DELETE=0x10000`, share 7, `OPEN_EXISTING=3`, `OPEN_REPARSE_POINT=0x200000`, lớp 21 và `DWORD(0x13)` dài 4 byte. Mở lỗi ném WinError ngay. Handle hợp lệ đi qua `finally`. Trên ASUS có ca giữ nội dung và cờ hardlink ngoài, giữ đích symlink khi xoá tên liên kết và từ chối thư mục. Junction trong clone giữ tệp đích. Lời hứa chỉ đọc áp khi cờ là trở ngại, có khai giới hạn quyền/share, hệ tệp và khe thay thư mục cha. |
| G2 | `la_lien_ket` gọi một `os.lstat` và nhận đúng mode/tag, để ngoại lệ đi lên. `dem_tep` cắt `ds[:]` trước khi xuống, bỏ thư mục con là liên kết hoặc có lỗi lstat, cộng `len(ts)`. Số tên tệp có thể gồm tên symlink tệp, đích ngoài không được đếm. `go_clone` tính `con` một lần sau chốt nền, kiểu, tiền tố và tên lặp. Trên cây ổn định, tối đa `con` lần gọi helper và `con + 1` lần gọi rmtree. Tên lặp (kể cả luân phiên), tên ngoài, `None`/bytes hoặc chạm ngân sách giữ đúng ngoại lệ của lần vướng. `raise ex from phu` giữ đối tượng gốc và `__cause__`. Nhánh POSIX ném lại trước khi đếm. |
| G3 | Mọi ứng viên đã nhận đi qua các chốt D8 cũ, gồm neo Git, giữ theo app/danh sách, tuổi và dung lượng. Khi áp dụng, thay đổi chưa commit nếu có phải sao lưu và đọc lại trước gỡ. Mục được giữ, mục lỗi lúc nhận, lượt khô và sao lưu hỏng đều không đi tới `go_clone`. Worktree vẫn qua Git, thư mục thường và dọn bản sao cũ dùng lối cũ. `loi` giữ `ban_va` nếu đã tạo và ghi thông điệp lỗi gốc tối đa 300 ký tự. `da_lam` ghi sau lần gỡ thành công, `ban_va` có thể rỗng cho clone sạch. |
| G5 | `m14d` đo đúng các chốt 2/3/5 lần rmtree, hai đối chứng junction/lstat dừng ở 3 lần, chốt chống treo 10, ngoại lệ gốc/cause và lời gọi một đối số. `m14e` đo chữ ký, cờ, độ dài, hành vi đóng handle và các nhánh API lỗi. Có phần Windows gốc ở cả hai ca. Cả 12 đột biến m14d và 3 đột biến m14e bị giết. |
| G6 | `try` bao `la_lien_ket`, `is_dir`, hai `resolve` và `.git.exists()`. Symlink/junction là `giu/D8.symlink`. `OSError` phát sinh ở bước này là `khong_do_duoc/D8.doc` kèm `str(ex)[:300]`, mục đó không vào hàng gỡ. `co_loi` tính trạng thái `loi`, nên D8.doc không tự nâng rc. `m12m` kiểm cả ba phép và clone kế tiếp được dọn. Cả năm mutation theo liên kết/quét bị giết. Linux xử lý ứng viên ổn định như B, chuyển ngoại lệ đọc mục ở bước nhận thành biên nhận và đi tiếp. `g.is_dir()` và `g.iterdir()` đứng ngoài `try` như giới hạn khai. |
| Bộ bọc | `m.shutil` là namespace một hàm. `go_clone` truyền đúng một đối số. Lỗi ngay khi đổi tên mang tên chính clone, có thể dạng `\\?\`. Lỗi sau đổi tên trỏ vào cây mang tên `.dang-xoa-*`. Cả hai dạng nằm ngoài tiền tố của chốt thử lại. Callback cũ có thể bỏ cờ chỉ đọc của hardlink ngoài. `nguon_chung` vẫn đọc metadata qua liên kết và có thể ném lỗi trước khi vào khối bắt lỗi từng mục. Việc đo tuổi của bộ bọc còn có thể đọc qua junction con. Đây là các hành vi đã có ở B, ghi nhận riêng theo #1997. F01 chỉ sửa lời khai về số clone đã dọn trong cả lượt. |
| A1 | Đúng cả cây, bốn blob và mode, có phản chứng B thay T. |
| A2 | Tập đủ 98/265/7 của lần chạy cung cấp, đối chiếu độc lập mảnh hẹp và ba kiểm tra nhẹ. Chưa có kết quả `tl.py --selftest`, CI, connector hoặc `full_mutant_audit` trên T sau lease. M9 khớp vì diff chạm Python dưới `ops/`. |
| A3 | T nguyên chạy `m14d,m14e` đều 0. Hai tree chồng bộ kiểm tương thích trùng nhật ký. Thứ tự `m14,m12b,m12m` cho B `3,0,3` và T `0,0,0`. B m14 ghi `winerror=5` ở `.git/objects`, mục `loi` và có `ban_va`. B m12m r5 chỉ ghi rc 4 của lệnh con, phù hợp với giới hạn về việc không tách riêng nguyên nhân. Nhật ký r2 dùng phép junction riêng và ghi B 3/T 0. |

## CHỐT WINDOWS

ADR-0060 M3 bước 1 không khớp, diff nghiệm thu là hai tệp mã Python. Bước 2 khớp, đặc tả có `windows: required` và diff bổ sung `os.name`, `os.sep`. Classifier trả `required`, dừng phân loại tại bước 2.

Nhật ký A3 từ ASUS-LAPTOP, Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5, cp1258, `PYTHONUTF8=[]`, 10:59–11:05 UTC ngày 28-12-2026. Dòng trước ca đầu là `cach_ly DAT may=ASUS-LAPTOP ten_may=khop gh rc=0 git rc=128 fatal: transport 'https' not allowed`. Đủ tám mã và cả hai đầu ra đỏ của B. OID, cây và blob đo khớp mẫu trước lease. **M3(a) chưa xanh**. Nhật ký A3 chỉ có tập con, với bộ kiểm ghép ở pha đầu cuối, và bộ kiểm nguyên nền có lỗi setup Windows đã ghi. Dừng xét M3 tại (a). Quyết định hay miễn cổng thuộc chủ kho, neo đúng SHA H.

**KHÔNG ĐO ĐƯỢC** từ Linux: API Win32/NTFS thật, ACL thật thay cho hai lỗi đọc mô phỏng, lượt lịch qua bộ bọc thật và cờ hardlink sau callback, cách ly từ chính tiến trình Windows tại chỗ, tài khoản thiếu quyền symlink, ổ khác NTFS hoặc Windows cũ, và T sau lease. Phần Windows trong lượt này dựa trên đọc mã, dựng lại tree/blob và đối chiếu nhật ký, không chạy ca từ xa.

## GHI NHẬN

- Kích thước xác nhận `69 5 ops/don_rac.py` và `239 1 ops/don_rac_test.py`, tổng hai tệp và 308 dòng thêm. Write set `sensitive`, dưới ngưỡng 6 tệp và 450 dòng thêm của ADR-0053. Hai OID khai ADR-0053/0055 có trên first-parent của `origin/master` cục bộ.
- Nguồn giao việc và thẩm quyền. Bản chụp #2100 và sổ tách wp2056 khớp vai Executor/Reviewer, quyền đo ASUS hoặc DESKTOP đang bật và phần bộ kiểm chung đi #2101. Bản vá giữ quyền D8, không sửa cổng hay thẩm quyền E4/E5. Hồ sơ cục bộ của lượt này chưa có căn cứ cho tự đóng băng theo QĐ2 của ADR-0067, cũng chưa có lease hay duyệt merge neo H. Khai của đặc tả về các việc cần chủ kho phù hợp căn cứ được cung cấp. Trạng thái Issue, các biên nhận từ xa và ref mới fetch **KHÔNG ĐO ĐƯỢC** offline.
- Kế thừa. Đối chiếu mười lớp khai với hai lớp nguồn wp1962, tám lớp từ wp2039 qua wp2056, ba bản ghi Q5 của wp2056 và sổ tách. Cả mười đi vào wp2100 với hai lần theo Q3. `phan-loai-loi-va-trang-thai-tung-ung-vien` và `phan-giai-lenh-gia` chạm 5 ở wp2056. Lớp `mo-ta-ngoai-le-bo-boc` chỉ có một lần ở tiền nhiệm nên không mang đếm sang. Các sổ xét lại của wp2100 khớp lịch sử, gồm hai lớp lượt 3 neo ở `so-xet-lai-3.yaml`. Tỷ lệ đóng lớp qua các chuyển tiếp là 1/3, 2/2, 2/2. Không có hai chuyển tiếp liên tiếp dưới 50% hay lớp chạm lần thứ năm trong lượt này.
- Trần. Q2 áp tối đa năm vòng mã, năm lời gọi Codex review mã và hai lời gọi Codex trên mỗi revision đặc tả. R2, r3, r4 là ba revision có verdict trước r5. R5 là revision thu hẹp theo Q3.1, bỏ G4, không thêm mục tiêu, chuyển phần bỏ sang #1997 đã có việc bỏ bộ bọc. Đây là lượt đặc tả thứ tư và kết thúc đường thu hẹp, không có r6. Các lần chạy hỏng có hồ sơ không tạo thêm verdict. Việc kiểm sổ lượt gọi ngoài hồ sơ được giao không đo được offline.
- Ba cây đầu vào sạch sau đo. `kiem-verdict` chấp nhận bản ghi của lượt này với bản ghi lượt 3.
