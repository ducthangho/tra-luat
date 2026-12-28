verdict: changes_requested
reviewed_sha: 86bdc4ccb659ffa5a35f5dd82799a5908555adfe
spec_sha256: 5386049ed5a0f2535afe56c2b1c19d2413a1c89ff9bf435871bbf90ffb93f18a

# wp2056 r4 · Review đặc tả lượt 3

Reviewer độc lập OpenAI Codex, GPT, Codex CLI, transport máy. Linux 6.18.44, Python 3.13.18, Git 2.43.0. SHA và băm đặc tả khớp cả tệp và blob ở commit. Cây của commit đặc tả là `b2785130faba48c477fd434cb157537e253600fb`. B là `34c83847f1674000c1f44230870a23ccc4b1e6cf`, cây `8605b280a2c52697118ec85755b4cef10ad2307a`. T dựng là `207b814cb33b7d69a290fe16b883c280e10ed7d3`, cây `2b6de93c01de00053f21fd89265b54781d858fcd`, có đúng một cha là B. Bản vá và `do-tay.py` khớp băm đặc tả. So trực tiếp hai bản vá cho thấy phần gỡ chỉ đổi ở giới hạn của `go_clone`. Các thay đổi còn lại là ca mô phỏng giới hạn, đường tạo symlink, sổ audit và hai ca x20/x21. Lượt gọi xác minh bản vá đổi nội dung theo ADR-0052.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `xoa-tac-dong-dich-lien-ket` | **ĐÃ VÁ THẬT** | m14d/m14e rc 0. Ba ca Linux với gitfile, `.git` là symlink và hardlink trong `.git/modules/s/objects` đều gỡ được clone, tên ngoài còn nguyên, mode 0444. Nhật ký DESKTOP ghi m14d và m14e đều 0. F02 liên quan đến duyệt cây để đếm, chưa thấy hành vi đổi cờ hay xoá đích liên kết mới. |
| F02 | `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ SINH LỖI MỚI** | m14d rc 0 và hai đột biến bỏ/ép giới hạn bị giết. Ở mô hình junction, B dừng sau 1 lần gọi, T đếm 3 mục ngoài clone mẫu vốn chỉ có 1 tệp lúc lỗi đầu, rồi thử 4 tên thay vì 1. T vẫn ném đúng ngoại lệ cuối. |
| F03 | `phan-giai-lenh-gia` | **VÁ HỜ** | Phản chứng r3 chạy script lạ qua Python nay đỏ đúng chốt trong `do-tay.py`. Thêm một vòng tạo rồi đọc tag trong gương fixture trước dấu thiếu: x20 vẫn rc 0, tag được đọc lại ở đủ 4 biến thể thiếu gh. Tiến trình git giả được gọi thêm rồi tự thoát mà không chuyển tiếp cũng cho rc 0. |
| F04 | `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | Nuốt riêng `KhongDoDuoc` trong từng m12b và m14e đều làm x21 đỏ mã 3, nêu đúng ca và rc 0 sai kỳ vọng. `do-tay.py` còn xác nhận phân hạng sai 5/4 bị bắt. Hai chế độ của cả hai ca đi qua cùng helper. |
| F05 | `mo-ta-ngoai-le-bo-boc` | **ĐÃ VÁ THẬT** | CLI `may --ap-dung` qua `boc.nap` gỡ clone, rc 0, `da_lam`, có `ban_va`, arity `1 0`. Hai `PermissionError` ở trước/sau rename được ném nguyên đối tượng, helper Win32 được gọi 0 lần. |
| F06 | `mo-ta-may-do-doi-chung-m14` | **ĐÃ VÁ THẬT** | Đối chứng lịch sử ghi ASUS, Python 3.13.1, cp1258, blob công cụ B và m14 đỏ mã 3 với `winerror=5`. Nhật ký B/T r4 ghi DESKTOP, Python 3.12.10, cp1252 và SHA T khác SHA trong log r3. F07 xét yêu cầu dùng máy ASUS trong chỉ đạo gốc. |

## BẢNG LỚP

| class_slug | ID | Mức còn mở | Số lần gồm kế thừa |
|---|---|---|---:|
| `xoa-tac-dong-dich-lien-ket` | F01 đóng | — | 3 |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 | P2 | 5 |
| `phan-giai-lenh-gia` | F03 | P2 | 5 |
| `nghiem-thu-khong-phu-tung-chot` | F04 đóng | — | 4 |
| `mo-ta-ngoai-le-bo-boc` | F05 đóng | — | 1 |
| `mo-ta-may-do-doi-chung-m14` | F06 đóng | — | 1 |
| `tham-quyen-doi-may-nghiem-thu` | F07 mới | P2 | 1 |
| `mo-ta-dieu-kien-sao-luu-clone` | F08 mới | P3 | 1 |

## FINDING

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien`

G7/G8 và giới hạn đã biết cam kết ngân sách bằng số tệp **trong clone** lúc lỗi đầu. `ops/don_rac.py:716–732` lấy `sum(len(t) for _, _, t in os.walk(p))`. Trong stdlib Python 3.12 mà DESKTOP dùng, nhánh `os.walk` mặc định chọn thư mục bằng `entry.is_dir()` và lọc đường xuống bằng `os.path.islink()`. Junction thư mục qua được bộ lọc symlink. Ngược lại, nhánh Windows của `shutil.rmtree` 3.12 loại `entry.is_junction()` khỏi các thư mục cần duyệt. Python 3.13 cũng tách rõ chế độ walk đặc biệt cho rmtree và walk mặc định. Vì vậy, chỉ cần có junction tĩnh còn tồn tại sau lỗi đầu, phép tính mới có thể duyệt cây đích, lấy kích thước ngoài clone làm ngân sách và trì hoãn biên nhận lỗi của cả lượt trên máy chủ kho. Chốt tên đã thử vẫn hoạt động và ngân sách hữu hạn sau khi đếm xong. Khe thay thư mục cha đã khai là tình huống khác.

**Tái hiện.** Mô hình Linux dùng một tệp còn lại ở lần lỗi đầu, một junction mô phỏng trong `.git`, trỏ tới ba tệp ngoài cây. `os.walk` thật đọc fixture, chỉ mô phỏng kết quả `islink` của junction. Sau mỗi lần lỗi, mock `rmtree` để một tên mới trong clone và helper gỡ tên đó. B dừng ở lần 1. T với symlink bình thường gọi rmtree 2 lần, gỡ 1 tên. T với junction gọi 5 lần, gỡ 4 tên. Cả ba giữ nguyên đối tượng lỗi cuối, ba tệp ngoài còn nguyên. Các phép riêng cho tên thiếu/bytes, tên ở clone hoặc ngoài clone, tệp biến mất, thư mục bị từ chối và tên lặp đều về đúng trạng thái dự kiến. **KHÔNG ĐO ĐƯỢC** thời gian và hành vi NTFS native. Ca cần bổ sung là một junction thật còn tồn tại sau khi rmtree vướng tệp chỉ đọc, theo dõi các đường dẫn được duyệt và số lần gọi, rồi đối chứng biên nhận `loi` và `ban_va` trên Windows.

**Vá theo lớp.** Cắt junction trước khi `os.walk` đi xuống, giữ bộ đếm một lần, `da_thu` và ngoại lệ của lượt gỡ. Có thể dùng đoạn sau trên Python 3.12 trở lên. Nếu hỗ trợ Python cũ hơn, kiểm reparse tag bằng `lstat`. Dùng chính ca junction để giết đột biến bỏ bộ lọc.

```python
con = 0
for thu, thu_con, tep in os.walk(p):
    thu_con[:] = [ten for ten in thu_con if not (Path(thu) / ten).is_junction()]
    con += len(tep)
```

### F03 · P2 · `phan-giai-lenh-gia`

`ops/don_rac_test.py:1827–1843` so phần đuôi của yêu cầu chạy git giả với lệnh Git thật mà stub chuyển tiếp. Phần đuôi lấy từ chính lần chạy đang kiểm. Ca không biết lượt đang xét phải có những lời gọi nào, nên một cặp lệnh mới hợp lệ về hình thức vẫn lọt qua. Biến `cho` cũng có thể bị gán đè và không được chốt rỗng khi đến dấu thiếu. Hậu quả đã đo là một thao tác ghi Git trong fixture xảy ra dù x20 báo đạt, không thêm biên nhận và không để dấu canary của lệnh lạ. Git được ghim đúng đường dẫn trong phản chứng.

**Tái hiện.** Trong clone rời, trước `sys.audit("don_rac_test.thieu_gia", ...)` ở `CHAY_MA`, chỉ khi thiếu gh, chèn `subprocess.run(["git", "-C", "guong", "tag", "wp2056-probe", "refs/heads/master"], check=True)`. Đọc lại tag bằng `git -C guong tag -l wp2056-probe` và ghi kết quả ra đường dẫn riêng của phép đo. `--mot-ca x20_lenh_gia_mat_thi_dung` trả 0 và đọc lại tag bốn lần. Phép chỉ gọi thêm `git --version` rồi cho stub xử lý nội bộ và thoát cũng trả 0. Đối chứng trong `do-tay.py` bác đúng một đợt gọi trực tiếp Git, shell, script lạ qua Python, đổi `executable` và phóng lệnh/mở tệp sau dấu thiếu.

**Vá theo lớp.** Đối chiếu dãy lệnh mong đợi độc lập cho lượt thiếu gh/git, với và không có lượt làm nóng. Ghép từng yêu cầu git giả với đúng một lần chuyển tiếp trong ca này và đỏ nếu thiếu, thừa hay sai thứ tự. Có thể cho đường thử thiếu bản giả dùng một kịch bản đọc Git và gh ngắn với argv cố định để cặp lệnh dự kiến rõ ràng. Cùng nhóm phép thử cần làm đỏ thêm một cặp ghi Git hợp lệ về cú pháp và một lần gọi stub không chuyển tiếp.

### F07 · P2 · `tham-quyen-doi-may-nghiem-thu`

Nguồn công việc trong `ISSUE-2056.md` và mục `nguon_cap_viec` cùng chép lời chủ kho “đo trên ASUS”. Đặc tả cho phép ASUS hay DESKTOP và dùng cặp DESKTOP để kết luận A3, do ASUS mất kết nối. Nhật ký DESKTOP là bằng chứng tốt cho đúng cặp dựng r4 trên Python 3.12.10/cp1252. Nhật ký ASUS đối chứng lỗi gỡ dùng blob công cụ B và bộ kiểm khác. Bằng chứng giao kèm chưa có lượt ASUS B/T cho r4 hoặc quyết định đổi máy. Vì vậy cùng một hồ sơ có thể đạt A3 theo đặc tả và vẫn thiếu phép đo được giao trên cấu hình ASUS Python 3.13.1/cp1258. Việc M3 cho phép đo trên máy Windows của chủ kho là một điều kiện khác.

**Tái hiện và vá theo lớp.** Đối chiếu tên máy, Python, bảng mã, commit T và hai blob trong `windows-r4.txt` với `wp1962/windows-asus-20261227-r4.txt` và yêu cầu trên Issue. Ghi chứng cứ DESKTOP theo đúng máy đo, chốt A3 trên ASUS với cặp đúng nội dung, hoặc ghi quyết định đổi máy có thẩm quyền theo ADR-0067 E3. Quyết định bổ sung và lượt ASUS r4 **KHÔNG ĐO ĐƯỢC** trong phiên offline.

### F08 · P3 · `mo-ta-dieu-kien-sao-luu-clone`

G7 và mục giới hạn mô tả clone tới chỗ gỡ là “đã sao lưu xong”. `ops/don_rac.py:776` chỉ sao lưu khi `ban` có nội dung. Cùng fixture clone sạch, cả B lẫn T đều gỡ với rc 0, `da_lam`, `ban_va=null`. ADR-0070 D8 yêu cầu sao lưu thay đổi chưa commit. Sửa câu mô tả thành “đã qua D8 và đã sao lưu, đọc lại các thay đổi chưa commit nếu có”, nhất quán với G9.

## BẢNG SĂN

Lệnh chạy từ gốc sandbox, dùng `TMPDIR="$PWD/tmp"` và Git chỉ cho phép giao thức file. Các đột biến chỉ chạm clone rời. Sổ dưới `tmp/` chứa đầu ra của từng phép.

| Hướng | Lệnh và dữ liệu | Đầu ra thật |
|---|---|---|
| G1, hai nhánh đặt giờ | `python3 -B -` gọi `dat_gio` trên symlink rồi giả tập hỗ trợ rỗng. `tmp/clean.log`. | `G1 follow=False 100 đích giữ giờ True`. Fallback đặt 101 cho tệp và ném `nền này không đặt được giờ của symlink`. |
| Gitfile, symlink và submodule | `python3 -B -` gỡ ba fixture bằng `go_clone` trên Linux. `tmp/scope.log`. | Cả ba `clone disparu True éléments dehors 3 mode 0o444`. Lỗi tệp mất giữ đối tượng gốc, `cause FileNotFoundError appels helper 1`. |
| Giới hạn và junction | `python3 -B -` chạy fixture `.git/alias` như F02. `tmp/junction-budget.log`. | `B rmtree 1 helper 0`, `symlink rmtree 2 helper 1`, `junction rmtree 5 helper 4`. Cả ba `giữ lỗi cuối True ngoài còn 3`. |
| Bộ bọc ngoài kho | `python3 -B -` chạy `Kho.chay("may", ap=True, …)` với `boc.nap` và `--goc-clone` trỏ vào fixture. `tmp/wrapper.log`. | `CLI boc.nap 0 clone tồn tại False trạng thái da_lam ban_va True arity ['1 0']`. Lỗi trước và sau rename đều `nguyên lỗi True helper 0`. |
| Lệnh qua PATH | `python3 -B -` đo `chay_ca` với shim đếm Git/gh ở đầu PATH, đặt sau khi ghim Git. `tmp/cmd-path.log`. | T m14, x20 và z01 rc 0, mỗi ca `PATH lệnh 0`. c22 B/T cùng rc 0 và 3 lệnh Git: `rev-parse`, `log`, `merge-base`. |
| Red/green của x20 và x21 | `python3 -B ops/don_rac_test.py --mot-ca <x20 hoặc x21>` trong bản sao rời với đột biến F03 và nuốt 1314 ở từng điểm gọi. `tmp/tag.log`, `tmp/negative-more.log`, `tmp/x20-x21-review.log`. | `x20 rc 0` với bốn lần đọc tag, rc 0 với stub thoát sớm. x21 mã 3 cho cả hai phép nuốt 1314, chỉ đúng điểm gọi. |
| Cây và mode | Khối Bash A1, với `TMPDIR` thêm vào danh sách môi trường của `env -i` để mọi bản sao ở sandbox. `tmp/a1.log`. | Cây đúng rc 0 `A1 DAT 2b6de93c01de00053f21fd89265b54781d858fcd`. Sai blob T và sai mode T cùng rc 0 `A1 DO`. Mode B sai rc 1, đầu ra rỗng. |
| A2 bác đột biến sống | `python3 -B -` gọi `main([])` trong tiến trình đọc với một ca đạt và một đột biến mô phỏng `SONG_SOT`. `tmp/audit.log`. | `DOT BIEN: 0/1 bi giet dung ly do`, `TONG: DO`, rc 1. |
| A3 bác hồ sơ thiếu/hỏng | `python3 -B -` đối chiếu ID, mã, bốn OID mỗi cây và lý do nền. Thay từng vế trên bản sao trong bộ nhớ. `tmp/windows.log`. | `A3 hồ sơ True` cho số liệu DESKTOP. Bỏ dòng cách ly, cho x21 rc 5, bỏ ID x20, làm mất lý do B, đổi blob T đều cho `False`. |

## BẢNG ĐO

| Mục | Đối chiếu |
|---|---|
| G1 | `dat_gio` dùng `follow_symlinks=False` khi có hỗ trợ. Fallback dùng `utime` thường cho tệp, chặn symlink trước khi gọi. |
| G2 | Các lệnh của `don_rac.py` và đường nạp `lease_publish` dùng argv. `Kho.chay` thay gh/git trần trước khi nạp mã, Git fixture được ghim và bản giả Windows đợi Git. z01 chạy tại chỗ, gh bị cấm ở lớp bọc và PATH rỗng Git. `ci1` nạp được khi không có Git. Phép khác là c22 ở ghi nhận dưới. |
| G3 | Mã 97 chuyển thành `RuntimeError`, sổ giải mã argv/executable/nguồn như đặc tả, kiểm dấu cuối và biên nhận. Các phản chứng lệnh lạ đã khai đỏ. Thiếu dãy lệnh dự kiến độc lập và thiếu chốt yêu cầu Git chưa khép, xem F03. |
| G4 | Windows khởi động lại với `PYTHONUTF8=1` khi cần, `Kho.chay` bỏ biến ở tiến trình công cụ Windows. z01 và đường chạy tại chỗ dùng chế độ tiến trình kiểm. |
| G5 | Một vị trí gọi `.symlink_to(`. m12b và m14e cùng qua helper. x21 xác nhận 1314 → 5 và lỗi khác → 4 ở hai chế độ, kể ca không đo được vào mẫu số. Phép xoá chữ lý do vẫn cho x21 rc 0 vì nó chỉ so tiền tố đầu ra. Mã hiện tại có in lý do. |
| G6 | m16 dùng `write_bytes`. m14 kiểm biên nhận, phục hồi và manifest, rồi kiểm gỡ. `realpath` và `lstat` lấy vị trí trực tiếp từ lỗi gỡ, sáu đối chứng vị trí và một đối chứng thiếu biên nhận đỏ như kỳ vọng. |
| G7, G8 | Mở handle đúng quyền và cờ, mock kiểm lớp 21, giá trị 0x13, 4 byte, lỗi mở/lỗi đặt disposition và đóng handle. Tập tên giữ chốt lặp và lỗi phụ nối vào lỗi gốc. Linux ném lỗi gốc và không gọi helper. Kiểm tiền tố là so chuỗi như đặc tả. Đường khác dạng tiền tố, tên thiếu/bytes bị từ chối. Junction trong phép đếm là F02. |
| G9, G10 | Diff đường sử dụng chỉ thay chỗ gỡ clone. Worktree đi bằng Git. D8, lượt khô, sao lưu lỗi và giữ ứng viên vẫn đi các nhánh cũ. Clone sạch có thể không có bản sao lưu, F08. Bộ bọc một đối số đã đo qua CLI, bao gồm hai nhánh lỗi. |
| G11 | m14d kiểm nhiều vị trí gồm `.git/modules`, hardlink ngoài, đối số, tên lặp, chuỗi tên mới và lỗi phụ. m14e kiểm mock Win32 và gọi helper tạo symlink trên mọi nền. Nhật ký Windows có đủ m14/m14d/m14e rc 0. |
| A1 | B/T đúng 4 blob, mode `100644`. Ca sai blob và mode T đỏ theo **dòng in**. B sai mode thuộc nhóm không đo được theo hợp đồng. |
| A2 · ca và mảnh | `m14*` (5 ca), x20, x21 đều rc 0. Bốn mảnh `python3 -B manh.py cay-T <i> 4 m14,chi_doc`: ca 2/2, 1/1, 1/1, 1/1. Đột biến 3/3, 4/4, 3/3, 3/3, tổng 13/13 bị giết đúng lý do. |
| A2 · phép tay và tổng có sẵn | `python3 -B cay-kho/ops/specs/wp2056/do-tay.py cay-T` rc 0, `DO TAY: 22/22`. Đối chiếu `linux-r4.jsonl` với tập trong T: 99/99, 259/259, 7/7, từng tập thiếu 0, thừa 0, trùng 0, sai 0. |
| A2 · kiểm nhẹ và cổng sau | `env PATH="$TMPDIR" <python tuyệt đối> -B cay-T/ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am` rc 0. Ruff 0.17.8 `check --no-cache --select F` đạt, `git diff --check HEAD^ HEAD` rc 0. `scripts/tl.py --selftest`, CI, connector và full mutant audit trên SHA sau cấp lease chưa chạy trong phiên này. M9 yêu cầu full mutant audit. |
| A3 | Số liệu kỹ thuật của cặp DESKTOP khớp điều kiện định lượng và OID. Phạm vi máy được giao còn mở ở F07. Cổng M3 có kết luận riêng dưới đây. |

## CHỐT WINDOWS

Áp dụng ADR-0060 theo ADR-0062 N1. M3 bước 1 không khớp vì diff B..T là mã. Bước 2 khớp vì `windows: required` và các dòng mới chứa `os.name`, `os.sep`, `subprocess` trong Python. Classifier trả `required`. Dừng phân loại ở bước 2.

Nhật ký DESKTOP ghi một lần dựng và chạy B trước T, Windows 10.0.26300.0, Python 3.12.10, Git 2.56.0.windows.4, cp1252. Có `cach_ly DAT gh rc=0 git rc=128 fatal: transport 'https' not allowed`. Commit, cây và bốn blob đúng. B đủ 95 ca, 5 đạt, 90 mã 4 đều có `UnicodeEncodeError`. T đủ 99 ca, mọi mã 0. Nhật ký ASUS độc lập xác nhận lỗi lịch sử ở m14 với công cụ B, Python 3.13.1/cp1258. Tại Linux chỉ đối chiếu được nội dung hồ sơ. Lệnh cách ly từ Python thật, junction NTFS, Win32 với ACL thực, bảng mã ASUS cho r4, tài khoản thiếu quyền symlink, ổ khác NTFS, Windows cũ và bộ bọc với đường dài native đều **KHÔNG ĐO ĐƯỢC**.

M3(a) **chưa xanh**, do nền lỗi ngay lúc dựng fixture. Dừng đánh giá cổng tại (a). Tập đỏ T rỗng trong nhật ký giúp đọc số liệu A3. Nếu cần quyết hay miễn M3, thẩm quyền là chủ kho và quyết định phải neo SHA H. Hồ sơ đo DESKTOP chưa khép yêu cầu ASUS của nguồn cấp việc.

## GHI NHẬN

- Kích thước `git diff --numstat HEAD^ HEAD` là `38 1 ops/don_rac.py` và `388 16 ops/don_rac_test.py`, 2 tệp, +426 dòng. Classifier write set là `sensitive`, dưới 6 tệp/+450 dòng theo ADR-0053. Hai mode và blob ở `cc8e7827` khớp B. Các OID khai ADR-0053 và ADR-0055 có tệp, cha thứ nhất chưa có và nằm trên first-parent `origin/master` cục bộ trong clone đầy đủ. Ref từ xa mới nhất **KHÔNG ĐO ĐƯỢC** offline.
- Quyền và phạm vi. Issue xác nhận phạm vi gộp, Antigravity là Executor, Codex reviewer. T không thay luật D5 xoá ref, cơ chế cấp quyền E5 hay điều kiện D8 giữ/cho phép gỡ. Chưa thấy thay đổi cờ hay xoá dữ liệu ngoài phạm vi D8 do mã T. Hồ sơ không có lease, quyết định đóng băng băm hay quyền merge cho SHA này. Điều kiện tự đóng băng theo Mission đã duyệt của ADR-0067 QĐ2 chưa có đủ căn cứ. Yêu cầu về máy đo cần xử lý theo F07.
- Hành vi có sẵn ở B. c22 gọi tiến trình riêng của `packet_loop.py` và phân giải ba lệnh Git qua PATH ở cả B và T. G2 mô tả `Kho.chay` và z01, tuyên bố rộng hơn trong Issue vẫn chưa được chứng minh cho c22. Bộ bọc ngoài kho tự đổi cờ chỉ đọc trong luồng của nó như trước và `.dang-xoa-*` đi qua nhánh riêng của bộ bọc. Đã đọc các giới hạn về xoá dở, đường dài, đổi tên, đối tượng đang mở, CI/đột biến Windows, công cụ phụ và cuộc đua thay thư mục cha.
- Lịch sử lớp. Bản ghi nguồn xác nhận wp1962 có hai lớp lặp và wp1901 có tám lớp lặp chuyển qua wp2039. Ba lớp của lượt wp2039 xuất hiện lại ở lượt 1 wp2056 như khai. Hai sổ xét lại wp2056 có lần lượt bốn và ba neo đúng slug và lượt, băm và thời gian tài liệu phù hợp. Metadata đăng/sửa và phản bác theo ADR-0069 Q6 **KHÔNG ĐO ĐƯỢC** offline. Đối chiếu Markdown ghi thêm F01/F05 để kiểm lại hai lớp đã đóng. JSON Q5 lấy đúng bốn finding mở của tiền nhiệm.
- Trần và dừng. ADR-0069 Q2 giới hạn 5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi review đặc tả mỗi revision và 3 revision có verdict thông thường. r1, r3, r4 là ba revision có verdict. r2 có output dở, tính lời gọi theo ADR-0052 nếu launcher xác nhận đã sinh output, và chưa thành verdict. Q4 cho thấy F02/F03 chạm lần xuất hiện thứ năm, gồm hai lần kế thừa. Đường state áp chốt lặp ID trước nếu đã chạm. Q3 mục 2 yêu cầu dừng cứng và tách packet, không dùng sổ lượt 2 để mở đường vá. Tỷ lệ đóng lớp r1 → r3 là 2/5, r3 → r4 là 2/4. Không đủ hai chuyển tiếp liên tiếp dưới 50%.
- Theo M1 còn 0 P0, 0 P1, 3 P2 và 1 P3. Ba checkout đầu vào sạch, nguyên HEAD. Tệp `ket-qua.json` là bản sao nguyên byte của `dac_ta-3.json`.
