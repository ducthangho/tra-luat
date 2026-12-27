verdict: changes_requested
reviewed_sha: fc6175b5df4a8134f5e0a1b4c03e3f920f96ed57
spec_sha256: 621cfcc45cb1a3298edc6025f86bde42a88fde8afd55f14539c0aaea29857030

## Kết luận tạm trước bộ đầy đủ

F01 · P2 · `xoa-tac-dong-dich-lien-ket`. `go_clone` nhầm `.git/modules/sub/hooks/objects/notes` với kho đối tượng submodule. Mô phỏng Windows trên Linux bằng `python3 -B tmp/co-quyen.py`: B giữ clone và cờ chỉ đọc của tên bên ngoài. T gỡ clone và bỏ cờ của tên bên ngoài dùng chung hardlink với tệp dữ liệu ấy. Đây là một đường nằm ngoài giới hạn đã khai cho đối tượng Git.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn: wp1962 đặc tả lượt 4, `a89975777896380102e7030f8228d9d03a3d2566`, và wp2039 đặc tả lượt 1, `0aa6e207e8931595ce90c9e95fae8a8c1ea668f6`. Đây là lượt đầu của wp2056, nên `doi_chieu` trong bản ghi Q5 để trống theo schema.

| Nguồn | class_slug | Nhãn | Bằng chứng độc lập |
|---|---|---|---|
| wp1962 F01 | `phan-giai-lenh-gia` | **VÁ HỜ** | Ba đường sau dấu thiếu đều đỏ đúng chốt trong `do-tay.py`. Đường `os.system` trước dấu vẫn chạy tên trần và cho `x20` xanh. Xem F03 và đối chứng `tmp/dot-bien-them.py`. |
| wp1962 F11 | `neo-so-xet-lai-cach-lam` | **ĐÃ VÁ THẬT** | Phần việc của packet kế nhiệm đã làm đúng. `tmp/dau-vao.py` xác nhận khai báo lỗi lịch sử: lượt 3 có `[True, False]` ở hai phép đo, vẫn thiếu neo của phép thứ hai. Bản YAML lượt 4 qua phép đối chiếu kiểu/khóa, SHA, băm, vai review và có `[True]` cho đúng `lop=phan-giai-lenh-gia loai=dac_ta luot=4`. Lượt 4 có `luc` 14:04:29Z, sau verdict 14:01:41Z. Đây là đủ neo trong nội dung theo Q6(1–3). Metadata comment ở Q6(4) và tình trạng bị bác ở Q6(5) **KHÔNG ĐO ĐƯỢC** offline. Mục lượt 3 vẫn sai và mục lượt 4 không sửa hồi tố. |
| wp1962 F12 | `phu-thuoc-co-chi-ca` | **ĐÃ VÁ THẬT** | `ISSUE-2056.md` và A3 dùng `--mot-ca`; `--chi-ca` trả 2. Phép so ID trên ASUS khớp cả 95 ca B và 98 ca T chạy từng ca. Yêu cầu của hai packet cũ đã được thay bằng một lệnh có thật. |
| wp2039 F01 | `xoa-tac-dong-dich-lien-ket` | **VÁ HỜ** | Từ bỏ quét mọi tệp trong `.git`; tệp chỉ đọc ngoài vùng thường và liên kết cuối bị từ chối. Mẫu hardlink từ `.git/modules/lib/hooks/objects/notes` đến dữ liệu ngoài clone vẫn bị sửa quyền, và lần này clone bị gỡ. F01. |
| wp2039 F02 | `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ SINH LỖI MỚI** | Hết lượt quét trước gỡ. Mô phỏng tệp biến mất sau ngoại lệ gỡ đầu tiên làm biên nhận mất nguyên nhân ban đầu. Hai tên luân phiên bị đặt lại cờ giữ vòng thử chạy cho tới bộ chặn ngoài. F02. |
| wp2039 F03 | `chuyen-doi-duong-dan-xoa-dai` | **ĐÃ VÁ THẬT** | Đường gỡ đi thẳng vào `rmtree(p)` của bộ bọc trước mọi đọc tên con. `tmp/boc-kiem.py` gỡ clone với `arity ['1 0']`; `tmp/go-tinh-huong.py` xác nhận lỗi sau rename được ném nguyên và tên đã đổi còn đó. Chuyển tiền tố đường dài và hiệu lực Win32 thực **KHÔNG ĐO ĐƯỢC** ở đây. Nhánh đọc trước normalize từng gây lỗi đã được bỏ. F05 chỉ sửa câu mô tả. |
| wp2039 F04 | `nghiem-thu-khong-phu-tung-chot` | **VÁ HỜ** | A1 nay bác mode T sai và chặn cả hai mode sai. A3 đã buộc ghi commit và tree. `m14d` vẫn xanh khi bỏ guard loại tệp hoặc khi nới sang tệp ghi được. F04. |
| wp2039 F05 | `khai-sai-lich-su-lop-ke-thua` | **ĐÃ VÁ THẬT** | Đếm trên JSON nguồn, slug thừa cũ có 0 lần, danh sách r1 khớp đủ 10 lớp kế thừa (8 qua wp1901/wp2039, 2 từ wp1962), thiếu 0, thừa 0. |

## BẢNG LỚP

| class_slug | Finding | Mức còn mở | Nguồn | Cách vá và phép kiểm |
|---|---|---|---|---|
| `xoa-tac-dong-dich-lien-ket` | F01 | P2 | wp2039 F01, wp2056 r1 | Chỉ đổi thuộc tính đối tượng đã xác minh và đúng danh tính. Kiểm tệp dữ liệu dùng chung hardlink, gitfile, junction, submodule lồng và tên bị đổi giữa hai lần thử. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 | P2 | wp2039 F02, wp2056 r1 | Giới hạn thử lại và giữ lỗi có nguyên nhân. Kiểm phép đo tệp biến mất, lỗi thứ cấp, luân phiên hai tên, biên nhận và bản sao lưu. |
| `phan-giai-lenh-gia` | F03 | P2 | wp1962 F01, wp2056 r1 | Kiểm dòng lệnh shell và tác dụng phụ của lệnh trần cả trước lẫn sau dấu. Xét lại biên giả lập cho ca con gọi trực tiếp cổng D5. |
| `nghiem-thu-khong-phu-tung-chot` | F04 | P2 | wp2039 F04, wp2056 r1 | Ca âm riêng cho từng guard gỡ; đột biến phải đỏ đúng chốt. |
| `mo-ta-ngoai-le-bo-boc` | F05 | P3 | wp2056 r1 | Sửa câu G10 cho cả lỗi rename trước khi có tên mới. |

Mở 5 lớp, 5 finding, gồm 4 P2 và 1 P3. Bốn lớp P2 có hai lần tính sẵn theo Q3. Đây là lần xuất hiện thứ ba theo Q4 của mỗi lớp ấy, cần một mục sổ lượt wp2056 mới neo đủ bốn slug trước vòng vá tiếp. Mục sổ của wp1962 lượt 4 không dùng cho lượt này.

## FINDING

### F01 · P2 · `xoa-tac-dong-dich-lien-ket`

`ops/don_rac.py:710–718` nhận bất kỳ tên `objects` nào bên dưới `.git/modules`, kể cả `.git/modules/lib/hooks/objects/notes`. Cả vế `.git/objects` cũng chỉ kiểm tiền tố. Phép `lstat` tại lá kiểm loại tệp và bit ghi, chưa chứng minh đó là dữ liệu đối tượng của repo hay xác minh danh tính lúc ghi. Hardlink của tệp dữ liệu thường có thể thỏa các điều kiện này. Quyền của tên ngoài clone vì thế thay đổi, và T có thể tiếp tục gỡ một clone mà B dừng. Ngoại lệ cờ dùng chung đã khai dành cho đối tượng Git, không bao trùm ví dụ này. Đây cũng là tác động ngoài kho cần xử lý khi xét lời khai E4.

**Tái hiện.** `python3 -B tmp/bien-nhan.py` chạy qua `may --ap-dung`, Git cục bộ, bản sao lưu thật trong fixture và mô phỏng từ chối gỡ tệp chỉ đọc của Windows. B trả 4, ghi `loi` có `ban_va`, giữ clone và bit chỉ đọc của tên ngoài. T trả 0, ghi `da_lam` có `ban_va`, gỡ clone và làm tên ngoài ghi được. `tmp/co-quyen.py` tái hiện riêng helper.

**Quét lớp.** Gitfile và symlink ngay ở `.git`, junction mô phỏng ở gốc `objects`, thư mục con chỉ đọc, tên không có, tên bytes và tên kèm dấu ngoặc kép đều bị từ chối hoặc truyền lỗi nguyên trong phép thử. Submodule lồng hợp lệ được gỡ. Junction Windows ổn định không bị `shutil.rmtree` duyệt xuyên trên dòng Python của log. Tag reparse đặc thù, ACL và thay nút đồng thời trên Windows thật **KHÔNG ĐO ĐƯỢC**. Mã rollback ở dòng 708 gọi `chmod` theo tên trước khi nhìn lại loại/danh tính. Nếu tên đã đổi sang một liên kết kể từ lần thử đầu, đó lại là một điểm có thể đổi quyền sai đích. Khe đổi thư mục cha lúc bỏ cờ đã được khai; danh tính lúc trả cờ cũng cần cùng phép bảo vệ.

**Vá theo lớp.** Xác nhận vùng đối tượng của clone hoặc của gitdir submodule thực tế, kiểm loại đường dẫn đối tượng, từ chối thành phần `..` và reparse point. Chỉ sửa thuộc tính sau khi xác minh đích trong chuỗi thư mục đã kiểm. Lưu và khôi phục theo cùng danh tính tệp, ưu tiên thao tác trên handle Windows cho cả hai bước. Nếu dùng chung thuộc tính qua hardlink, giữ nguyên cờ khi chưa xác minh được ngoại lệ mà đặc tả cho phép. Thêm đối chứng với một đối tượng Git hợp lệ, đường `hooks/objects` và cùng tệp có tên thứ hai bên ngoài.

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien`

`ops/don_rac.py:702–720` đặt `lstat` và hai lần `chmod` trong nhánh xử lý lỗi mà không bảo toàn lỗi ban đầu nếu các bước phụ thất bại. `da_bo` chỉ nhớ tên gần nhất và vòng `while True` không có giới hạn. Khi cây ổn định, mỗi lần thành công mở quyền cho một tệp trước khi gỡ, và lặp đúng một tên dừng ở lần thứ hai. Nếu hai tệp luân phiên bị tiến trình khác đặt lại cờ, thuật toán không có chốt kết thúc hoặc chốt báo không tiến triển. Lượt dọn có thể giữ phiên mở mà chưa ghi biên nhận. Khe thay thư mục cha trong mục giới hạn không mô tả tình huống này.

**Tái hiện.** `python3 -B tmp/bien-nhan.py` mô phỏng điểm sau khi đã sao lưu. Khi một đối tượng biến mất ngay sau lỗi gỡ, B trả 4 và biên nhận ghi `[Errno 13] quyen go ban dau`; T cũng trả 4, nhưng ghi `[Errno 2] No such file or directory`, mất nguyên nhân gỡ. Với hai tên luân phiên được đặt lại chỉ đọc, T tiếp tục qua tám lần; rc 4 và biên nhận chỉ xuất hiện khi mô phỏng chủ động ném lỗi ngoài vòng lặp. `tmp/go-tinh-huong.py` cho đối chứng một tên lặp: đúng hai lần gọi, ngoại lệ nguyên, cờ được trả.

**Vá theo lớp.** Ghi nhận các danh tính hoặc đường dẫn đã thử đủ lâu để phát hiện tên lặp không liền nhau và chặn số lần thử khi cây tiếp tục thay đổi. Tệp con đã mất có thể cho một lần gỡ tiếp trong cùng ngân sách, nếu gốc vẫn xác minh được. Nếu lỗi phụ xảy ra, chuyển tiếp lỗi gỡ gốc và thêm ngữ cảnh phụ vào chẩn đoán. Cho kiểm thử khẳng định `rc`, `trang_thai`, `ban_va`, lỗi chính và số vòng.

```python
if tep in da_thu or len(da_thu) >= gioi_han:
    raise
da_thu.add(tep)
try:
    st = os.lstat(tep)
except OSError as loi_kiem:
    raise ex from loi_kiem
```

### F03 · P2 · `phan-giai-lenh-gia`

G3 đòi sổ không có `gh`/ `git` trần trước dấu thiếu. Trong `ops/don_rac_test.py:1713–1730`, sự kiện `os.system` cung cấp bytes. `str(x).split(" ")[0]` biến `b'gh > ...'` thành tên bắt đầu bằng `b'gh`, không nằm trong bộ lọc ở chốt cuối. Mã điều hướng `Popen` hiện tại không dùng `os.system`. Đây là lỗ của phép nghiệm thu bảo vệ chốt dừng, cùng lớp đã bao phủ đường shell sau dấu ở wp1962. Nó cho ca xanh khi lệnh trần đã thực thi từ PATH, trước khi stop được ghi.

**Tái hiện.** `python3 -B tmp/dot-bien-them.py` chèn `os.system("gh > canary-x20")` ngay trước `sys.audit`, rồi kiểm canary chứa đúng `la`. `x20` vẫn trả 0. Ba kiểu chạy tiếp sau dấu của script gốc đều đỏ đúng câu ở A2. Lệnh sai đi qua Python và có audit event, nên nằm trong giới hạn quan sát đã khai.

**Quét lớp.** `Kho.chay` cài guard trước cả `runpy` và `chen`. `z01` cấm gh qua `PopenGhim` và dùng Git đã ghim trên kho mẫu. Stub Git thực sự chạy Git đã ghim để xử lý dữ liệu mẫu. Probe PATH của `tmp/lenh-tran.py` thấy `m14`, `x20`, `z01` không gọi shim máy. `c22` qua `packet_loop.py` gọi ba lệnh Git trần phụ thuộc PATH trên fixture. Đường đó có từ B, nằm ngoài `Kho.chay`, và không thấy gọi gh. G2 mô tả đúng biên hẹp của nó. Yêu cầu rộng trong dữ liệu Issue cần được đọc cùng ngoại lệ c22 và Git được ghim. Kiểm lệnh con toàn hệ thống và phân giải executable trên Windows **KHÔNG ĐO ĐƯỢC** ở đây.

**Vá theo lớp.** Chuẩn hóa `bytes` bằng `os.fsdecode`, giữ kiểu sự kiện và argv, đồng thời chốt trực tiếp tác dụng phụ của canary khi kiểm tên trần. Với đường shell như `os.system`, có thể cấm mọi lần gọi trong tiến trình công cụ dưới harness nếu không có ca cần nó. Đo đường trước dấu và sau dấu, trên cả `gh` lẫn `git`; giữ kiểm tự hiệu chuẩn tên trần.

```python
if isinstance(x, bytes):
    x = os.fsdecode(x)
# Đường shell trong tiến trình công cụ được kiểm trực tiếp theo tên sự kiện.
```

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

A1 đã đóng hở mode cũ. G11 vẫn khai `m14d` và chín đột biến kiểm từng điều kiện của `go_clone`, nhưng `tmp/dot-bien-them.py` đo hai sửa đổi sống sót: bỏ `S_ISREG` và bỏ guard chỉ đọc `st_mode & S_IWRITE`. Bản đầu cho nhánh retry sửa thuộc tính của thư mục hay loại tệp khác; bản sau sửa thuộc tính của tệp đã ghi được dù lỗi do nguyên nhân khác. `m14d` cũng thiếu đường tệp không phải đối tượng có một thành phần tên `objects` dưới gitdir submodule, đường đã làm đổi quyền và gỡ clone ở F01. Các ca và đột biến hiện tại có thể xanh ngay cả khi T mở rộng quyền gỡ.

**Vá theo lớp.** Bổ sung từng ca âm: `rmtree` bị chặn ở thư mục chỉ đọc dưới vùng đối tượng, tệp thường đã ghi được, và tệp ngoài kho đối tượng trong gitdir submodule. Chốt từng ca theo số lần gọi `rmtree`, danh tính ngoại lệ và cờ tệp. Với đường chạy thật, thêm đối chứng biên nhận/sao lưu như `tmp/bien-nhan.py`. Buộc các đột biến bỏ guard tương ứng chết qua chính chốt của ca âm. G6 `m14` trên Linux canh biên nhận, trạng thái và phục hồi; phép phân biệt bỏ lời gọi `go_clone` với `rmtree` trần vẫn cần Windows như G11 đã khai.

### F05 · P3 · `mo-ta-ngoai-le-bo-boc`

G10 nói lỗi bộ bọc nêu tên thư mục đã đổi. `boc.xoa_cay` có thể lỗi ngay ở `os.rename`, trước khi có tên mới. `tmp/go-tinh-huong.py` trả `boc loi rename nguyen True ten ban dau True ten da doi False`; nhánh lỗi sau rename thì tên đã đổi còn lại và ngoại lệ cũng được truyền nguyên. Sửa G10 để mô tả cả hai nhánh.

## BẢNG SĂN

Lệnh chạy từ gốc sandbox sau `source tmp/env-test`. Probe dùng fixture cục bộ. Những ca dựa trên Windows qua Linux ghi rõ là mô phỏng.

| Hướng | Lệnh | Đầu ra quan sát |
|---|---|---|
| Scope đổi thuộc tính, hardlink | `python3 -B tmp/co-quyen.py`; `python3 -B tmp/bien-nhan.py` | B `clone True ngoai ghi duoc False`; T `clone False ngoai ghi duoc True`. Qua CLI B `rc 4 state loi ban_va True`, T `rc 0 state da_lam ban_va True`. |
| Gitfile/symlink/junction, tư cách tệp | `python3 -B tmp/go-tinh-huong.py` | Gitfile, symlink, junction mô phỏng và thư mục chỉ đọc: mỗi nhánh `goi 1 … nguyen True`. Submodule lồng `da mo co True`, `goi 2 clone False`. |
| Tên lạ, lỗi quyền, vòng thử | `python3 -B tmp/go-tinh-huong.py`; `python3 -B tmp/bien-nhan.py` | Không có tên, bytes, tên trong ngoặc kép, Linux thật dưới lỗi giả: `goi 1 … nguyen True`. Lặp một tên `goi 2 … sau False`; đổi hai tên chạy tới `gioi han phep mo phong sau 8 lan thu`. B mất tệp ghi Errno 13, T ghi Errno 2; cả hai `loi` và có `ban_va`. |
| Bộ bọc trên đường CLI và lỗi trước/sau rename | `python3 -B tmp/boc-kiem.py`; `python3 -B tmp/go-tinh-huong.py` | `boc rc 0 clone False state da_lam ban_va True arity ['1 0']`; cả hai lỗi giữ ngoại lệ gốc; tên đổi chỉ có sau rename. |
| PATH, Git ghim và cổng D5 | `python3 -B tmp/lenh-tran.py` | Các ca trả 0. `c22`: 3 Git qua PATH, gồm `rev-parse`, `log`, `merge-base`; `z01`, `m14`, `x20`: 0 lệnh qua shim máy. |
| Đột biến bổ sung trên clone shared | `python3 -B tmp/dot-bien-them.py` | `bo_dieu_kien_tep_thuong rc 0`; `ghi_duoc_cung_chmod rc 0`; `x20_os_system_truoc_dau rc 0`; `x21_doi_mau_so rc 3`, đúng chốt mẫu số. |
| Cây và mode | `python3 -B tmp/a1.py` | `A1 DAT ea9e4a96da3168c293be80cd4a238e1ff5944b36`; T sai nội dung và T sai mode đều `A1 DO`; B sai mode hoặc cả hai sai: rc 1, không dòng `A1`. |
| Phản chứng A2/A3 | `python3 -B tmp/a2-do.py`; `python3 -B tmp/dau-vao.py` | Ca đỏ `1/2` và đột biến sống `0/1` đều `TONG: DO`, rc 1. Mini đạt `1/1` rc 0 nhưng sai số bắt buộc của A2. Số liệu A3 đổi thiếu cách ly, T skip, thiếu ID hoặc sai lý do B đều `False`. |
| Lịch sử, mốc, sổ xét lại | `python3 -B tmp/dau-vao.py` | `ke thua 10 thieu [] thua []`; slug cũ thừa 0; neo phép đo lượt 3 `[True, False]`, lượt 4 `[True]`; classifier Windows `required required` và review class `sensitive`. |

## ĐỐI CHIẾU G1–G11

| Mục | Đối chiếu |
|---|---|
| G1 | `dat_gio` theo `supports_follow_symlinks`: giữ `follow_symlinks=False` khi hỗ trợ, nhánh còn lại từ chối symlink rồi mới đặt giờ tệp thường. Race thay tệp giữa hai thao tác **KHÔNG ĐO ĐƯỢC** trên Windows. |
| G2 | Tên trần trong argv list/tuple của `Kho.chay` đổi sang stub qua Python tuyệt đối trước nạp, có cả nhánh `chen`. Stub Git Windows đợi Git ghim. `z01` và ca không có Git đạt. `c22` chạy cổng riêng có Git qua PATH như B. |
| G3 | Kiểm tồn tại stub trước lời gọi, phát audit event rồi `os._exit(97)`, được cha đổi thành `RuntimeError`; ba đột biến sau dấu đỏ. Trước dấu có lỗ bắt tên shell ở F03. Ca xác nhận thiếu từng stub, hai thời điểm và hai chế độ nạp. |
| G4 | Windows chạy lại chính bộ kiểm với `PYTHONUTF8=1` nếu UTF-8 chưa bật; child `Kho.chay` bỏ biến đó. `z01` và mã trong cha giữ bảng mã của tiến trình kiểm. Log ASUS phù hợp trên Python 3.13.1/cp1258. |
| G5 | `m12b` và nhánh symlink trong `m14d` ánh xạ 1314 thành ca không đo được. `x21` tiêm 1314 và 5 qua `m12b`, phân biệt 5/4, và canh tổng vẫn đỏ với mẫu số nguyên vẹn. Thiếu quyền trên Windows thật **KHÔNG ĐO ĐƯỢC**. |
| G6 | `m16` ghi byte. `m14` kiểm biên nhận, mục và `ban_va`, phục hồi dữ liệu và manifest rồi mới kiểm gỡ. `GHI_LOI_GO` ghi từ lỗi `rmtree` ngay khi ném, qua `realpath`, `lstat` và mode, không suy từ chữ biên nhận. Sáu lỗi gỡ và một lần dừng trước biên nhận đều đỏ đúng phép đo tay. |
| G7 | Đúng điểm vào `rmtree(p)` và nhánh hệ điều hành. Vị từ xét vị trí bị rộng ở `.git/modules` và chưa chứng minh danh tính tệp khi chmod, F01. |
| G8 | Linux và các đích âm ổn định truyền lỗi; một tên lặp trả cờ trong mô phỏng. Phân loại/đổi cờ và khôi phục sai định danh, lỗi thứ cấp và vòng luân phiên ở F01/F02. |
| G9 | Diff production chỉ thay lời gọi gỡ clone và thêm helper/import. D8, đường worktree, chạy khô, sao lưu và mẫu biên nhận cũ còn đúng bố trí. B/T đều thực sự có `ban_va` khi fixture có dữ liệu phải sao lưu. F01/F02 là hệ quả ở bước sau sao lưu. |
| G10 | Qua `boc.nap` gỡ clone đúng một đối số; lỗi trước hoặc sau rename được ném nguyên. F05 sửa câu mô tả tên trong lỗi. |
| G11 | Đăng ký đủ chín đột biến `chi_doc_*`; Linux giết đủ. Đối chứng bổ sung chỉ ra guard thiếu coverage ở F04. `m14` có bằng chứng đầu cuối trên Windows từ nhật ký nội dung. |

## BẢNG ĐO

| Phép đo | Lệnh hoặc nguồn | Kết quả |
|---|---|---|
| Danh tính review | `git -C cay-kho rev-parse HEAD HEAD^{tree}`; `git -C cay-kho show HEAD:ops/specs/wp2056-r1.md \| sha256sum`; `sha256sum cay-kho/ops/specs/wp2056-r1.md` | SHA và SHA-256 khớp đầu tệp. Tree đặc tả `a0509c721e39bca99ec6f327bc883df50e022d10`. Băm patch checkout và byte ở HEAD cùng `f7ba3f5202b9c734ed8f33addb6dad89ac1ce536bdd648632b4089b15057e757`. |
| Cây B/T, write set và kích thước | `python3 -B tmp/dau-vao.py`; `git -C cay-T diff --numstat 34c83847 HEAD` | B `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`; T `24e9d5019d8072110a3c54e68a3b04aad57dc0ad`, tree `ea9e4a96da3168c293be80cd4a238e1ff5944b36`. Cả bốn mode và blob đúng bảng r1. `git ls-tree cc8e7827` cũng cho hai blob B cùng mode 100644. `don_rac.py +25/-1`, `don_rac_test.py +269/-16`, 2 tệp và 294 dòng thêm. |
| A1 | `python3 -B tmp/a1.py` | Khối Bash nguyên văn ngoài thay bốn chỗ giữ đối số, trong clone shared. Đúng cây in `A1 DAT`, T sai nội dung/mode in `A1 DO`, B sai mode và cả hai sai dừng không có dòng A1. Cách đọc dòng đạt/đỏ/không đo được đúng lời đặc tả, không dùng rc một mình. |
| Nhắm đích | `python3 -B manh.py cay-T <i> 4 m14,chi_doc`, bốn mảnh song song; `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ca>` | Mỗi mảnh 1/1 ca. Đột biến 3/3, 2/2, 2/2, 2/2 theo thứ tự mảnh. `x20` và `x21` nguyên gốc rc 0. Tổng nhắm đích 4/4 `m14*`, 9/9 đột biến. |
| Đo tay A2 | `python3 -B cay-kho/ops/specs/wp2056/do-tay.py cay-T` | Băm `aefe82451db2f9fc67380d748f022df175ce495795a4dd4399b001bdb416c7c2`. Rc 0, `DO TAY: 15/15`. Cả ba đường sau dấu `Popen`, `os.system`, `open` đều rc 3 ở `vẫn chạy tiếp sau khi thiếu`; `z01` bỏ ghim rc 4. |
| A2 không có Git, Ruff và whitespace | `env PATH="$PWD/tmp/a1-bin" /usr/local/bin/python3 -B cay-T/ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am`; `python3 -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py`; `git -C cay-T diff --check 34c83847 HEAD` | `ci1` rc 0 với PATH không có Git. Ruff 0.17.8 đúng ghim của CI, rc 0, `All checks passed!`. Diff check rc 0, stdout rỗng. |
| A2 bộ đầy đủ Linux | `python3 -B manh.py cay-T <i> 4`, i = 0–3, song song | Cả bốn mảnh rc 0, không dòng `HONG`. Tổng **98/98 ca, 255/255 đột biến chính bị giết đúng lý do, 7/7 tự kiểm phân hạng**. Mảnh 0 đạt 25/25, 64/64, 1/1. Mảnh 1 đạt 25/25, 63/63, 2/2. Mảnh 2 và mảnh 3 mỗi mảnh đạt 24/24, 64/64, 2/2. Đây là phép đo đầy đủ lần đầu trên nội dung r1 được giao, sau khi đã ghi kết luận tạm. |
| A2 ngoài phép đo tại chỗ | Selftest, CI, `full_mutant_audit`, connector | `scripts/tl.py --selftest` không chạy theo chỉ thị review. CI, audit cổng PR và connector trên exact H **KHÔNG ĐO ĐƯỢC** tại đây. |
| A3 | `python3 -B tmp/dau-vao.py` đọc log ASUS và danh sách ca từ hai cây | Phần số liệu A3 có đủ ID và lý do lỗi; thiếu OID T trong nhật ký nên A3 trên cặp commit **CHƯA ĐẠT**. Xem chốt Windows. |

## CHỐT WINDOWS

1. **M3 bước 1.** Diff có mã thực thi trong `ops/`. Làn lưu trữ không áp dụng.
2. **M3 bước 2.** **required.** Đặc tả khai Windows bắt buộc, và diff thêm các dòng `os.name`, `os.sep`, `subprocess`, `encoding=`. `_phan_loai_windows` trả `required` cả khi bỏ dòng khai đặc tả khỏi đầu vào. Dừng phân loại ở bước này.
3. **M3(a), chưa xanh.** Nhật ký ASUS, 14:11:41Z–14:36:57Z, ghi B trước T, Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5 và cp1258. Có dòng `cach_ly DAT gh rc=0 git rc=128 fatal: transport 'https' not allowed`. So đủ hai tập ID với mã nguồn. B đạt 5/95; 90/95 rc 4, đều có `UnicodeEncodeError` ở setup. T đạt 98/98 rc 0, kể cả `m14`, `m14d`, `m12b`, `x20`, `x21`. Hai tree và bốn blob trong nhật ký khớp cây đã kiểm. Nhật ký ghi OID HEAD của nền và tree của nội dung T sau khi thêm hai tệp, thiếu OID commit T. Log ghi tóm tắt cách ly và tên máy ASUS; UNIX phiên này không xác minh được môi trường hay stdout hostname của phép cách ly trên ASUS. Chỉ phần kết quả A3 theo nội dung được xác nhận. Chính lỗi setup ở B đã đủ để M3(a) chưa xanh, kể cả khi A3 được đo lại có đủ OID. M3(a.1) là suất riêng cho packet #1748, không áp dụng ở đây.
4. **M3(b) và (c).** Đọc từ số liệu đã lưu, tập đỏ T rỗng, nằm trong tập đỏ B, và không có ca T đỏ trong write set. Hai vế này không khép phần (a). Phép đo r4 riêng ở `ops/specs/wp1962/windows-asus-20261227-r4.txt` với blob production B ghi `m14` rc 3 ở chốt sau sao lưu, dòng `winerror=5, vướng tệp chỉ đọc trong .git/objects`, receipt `loi`. Nó phân biệt lỗi gỡ clone với lỗi setup ở lượt B của wp2056. Trạng thái cổng là **chưa xanh**, quyết định hay miễn cổng trước merge thuộc chủ kho, neo đúng H.
5. Phiên Linux dùng mô phỏng và log đã có. Chạy bộ bọc thật trên Windows, ACL thật, đường dẫn dài, reparse point/junction đặc thù và tài khoản không có quyền tạo symlink **KHÔNG ĐO ĐƯỢC**. Các giả thiết đồng thời nguy hiểm đã được mô phỏng có giới hạn hoặc mô tả, không được tính là ca Windows đã chạy.

## GHI NHẬN

- Reviewer OpenAI Codex, `codex_cli`, transport `machine`, Linux x86_64, Python 3.13.18 và Git 2.43.0. OID T cục bộ có cha `b210469468df5f14e01822f39fad734e1d26658d`. A1 xác minh đúng toàn bộ tree dựng từ B và bản vá, nên kết quả trong review gắn với nội dung đó. OID B/T để thử và tree khớp log chưa phải neo triển khai có lease.
- `ISSUE-2056.md` ghi authority mở packet kế nhiệm và giao Antigravity, mã do Claude viết trước khi chuyển. Hồ sơ ở trạng thái proposed. Chưa có bằng chứng duyệt băm, lease hay duyệt merge. R1 khai phải mang lại băm/approval, lease và H. D8 vẫn quyết tập ứng viên, và diff không đổi cơ chế cấp quyền E5. Tác động ngoài clone của F01 làm lời khai “không chạm E4” chưa đứng vững. Kiểm quyền theo hậu quả ADR-0067, trước khi đóng băng hay triển khai.
- Diff đúng hai tệp trong write set. Classifier ra `sensitive`, và `_cham_m9` trả `True`. Hai OID khai ADR-0053 và ADR-0055 có ADR, cha chưa có ADR và nằm trên first-parent của `origin/master` cục bộ không shallow. Mốc ref cục bộ `34c83847f1674000c1f44230870a23ccc4b1e6cf`. Độ mới ref từ xa **KHÔNG ĐO ĐƯỢC** offline. 2 tệp/294 dòng thêm đạt cả 6/450 đã khai lẫn ngưỡng dự phòng 3/300. Q2 áp trần trên 5 vòng review mã, 5 lần gọi Codex review mã, 2 lần gọi Codex review đặc tả mỗi revision, 3 revision đã review trước đường thu hẹp có điều kiện của Q3. Đây là lượt 1 đặc tả wp2056 r1 mới trong hồ sơ đã cấp. ADR-0055 không nâng các trần Q2.
- Các giới hạn #1997 về đường dài, xoá dở, thư mục đang mở, số phận sao lưu và chuyển lịch khỏi bộ bọc đúng phạm vi đã khai. Linux chạy nhánh `rmtree` cũ và ném lại lỗi mô phỏng. Worktree vẫn dùng `git worktree remove`; thư mục thường và bản sao lưu cũ có đường riêng. Không tái báo rủi ro sẵn có về kho cho mượn, xóa dở hoặc phụ thuộc Bash/actionlint như lỗi mới. Tuyến `c22` qua Git trần là hành vi sẵn có, đã nêu ở F03 để không hiểu rộng bằng chứng G2.
- Bản sao dùng `git clone --shared`, thư mục tạm trong `$PWD/tmp`; A1 dùng shim `mktemp` vì `env -i` xóa `TMPDIR`. Git phép đo giới hạn protocol `file`; các lệnh đẩy do fixture tự gọi chỉ đến remote bare dùng một lần trong sandbox. Không thay đổi ba cây được giao và không gọi GitHub.
