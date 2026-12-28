verdict: changes_requested
reviewed_sha: 5d6e3428a27337fb94e3dc2d4f8123f43f183312
spec_sha256: 3b33d325182159d6bf415e80409a615e4b19c41c5de83de3fd944102aa1c97ad

# wp2056 r3 · Review đặc tả lượt 2

Reviewer độc lập, OpenAI Codex, GPT, Codex CLI, transport máy. Môi trường Linux 6.18, Python 3.13.18, Git 2.43.0. Mốc review là cây đặc tả `86deb12b6f13aaf7b8fe30319a2cf69159f79644`. SHA-256 khớp cả tệp làm việc lẫn blob ở commit đã giao. Bản vá và `do-tay.py` đều khớp băm khai trong đặc tả. B và T dưới đây là hai checkout dựng để đo, lần lượt `34c83847f1674000c1f44230870a23ccc4b1e6cf` và `ea3d13c6eaf308aa5fbf79ec14d6de169cf41a29`. T có đúng một cha là B. Lượt này phát sinh vì revision đổi nội dung theo ADR-0052.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | class_slug | Nhãn | Phép kiểm độc lập |
|---|---|---|---|
| F01 | `xoa-tac-dong-dich-lien-ket` | **ĐÃ VÁ THẬT** | `m14d` và `m14e` rc 0. Trên Linux tôi gỡ fixture có gitfile, symlink ở `.git` và hardlink dưới `.git/modules/s/objects`. Dữ liệu ngoài còn nguyên, hardlink giữ mode 0444. Log DESKTOP có cả `m14d`, `m14e` rc 0 trên cùng blob. Khe thay thư mục cha đã được khai riêng. |
| F02 | `phan-loai-loi-va-trang-thai-tung-ung-vien` | **VÁ HỜ** | `m14d` rc 0 cho một tên lặp và hai tên luân phiên, lỗi phụ giữ nguyên lỗi gốc. Qua `may --ap-dung` mô phỏng tệp đã mất, T rc 4, `loi`, có `ban_va`, ghi lỗi quyền ban đầu. Với tên mới liên tiếp, B ghi lỗi sau 1 lần còn T chỉ có biên nhận khi phép thử chặn ở lần 25. |
| F03 | `phan-giai-lenh-gia` | **VÁ HỜ** | Cùng đột biến `executable=` trỏ tới lệnh lạ: r2 rc 0, r3 rc 3 đúng `gọi lệnh ngoài danh sách`. Phản chứng khác trên r3: nhờ Python đã ghim chạy script `gh` lạ ngay trước dấu thiếu; ca vẫn rc 0 và canary ghi 40 lần thay vì 32. |
| F04 | `nghiem-thu-khong-phu-tung-chot` | **VÁ HỜ** | A1 bác sai nội dung/mode và 11 đột biến `chi_doc_*` bị giết đúng lý do. `x21` đỏ khi bỏ rc 5 khỏi mẫu số. Đổi riêng nhánh 1314 của `m14e` thành `return` thì `x21` vẫn rc 0, dù nhánh đó sẽ kết thúc ca với rc 0. |
| F05 | `mo-ta-ngoai-le-bo-boc` | **ĐÃ VÁ THẬT** | Qua CLI của T nạp bởi `boc.nap`, clone fixture được gỡ, rc 0, `da_lam`, có `ban_va`, số đối số vị trí/từ khoá là `1 0`. Lỗi trước và sau rename đều được ném lại nguyên đối tượng; helper Windows được gọi 0 lần. |

## BẢNG LỚP

| class_slug | ID đối chiếu / hiện tại | Mức còn mở | Số lần gồm kế thừa |
|---|---|---|---:|
| `xoa-tac-dong-dich-lien-ket` | F01 đã đóng | — | 3 |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 | P2 | 4 |
| `phan-giai-lenh-gia` | F03 | P2 | 4 |
| `nghiem-thu-khong-phu-tung-chot` | F04 | P2 | 4 |
| `mo-ta-ngoai-le-bo-boc` | F05 đã đóng | — | 1 |
| `mo-ta-may-do-doi-chung-m14` | F06 mới | P3 | 1 |

## FINDING

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien`

`ops/don_rac.py:716–731` chỉ dừng thử lại khi gặp tên đã thấy hoặc một thao tác lỗi. D8 đo tuổi trước khi gỡ, nên một tiến trình bắt đầu ghi sau lần đo có thể tiếp tục tạo các tên chỉ đọc mới. Khi từng lần xoá qua handle thành công và lần quét kế tiếp gặp một tên mới, lượt `may --ap-dung` có thể tiếp tục gỡ dở clone, chưa ghi kết quả cho clone và chưa xử lý ứng viên tiếp theo. Trường hợp tên cũ bị tạo lại đã có chốt. Giới hạn về đổi thư mục cha và xoá dở đã khai, còn lượt thử khi tên liên tục thay đổi chưa có điểm dừng.

**Tái hiện.** Trong fixture của `chay_may`, nạp từng mã B/T và giả `rmtree` sau bước sao lưu. Mỗi lần trên clone mẫu, tạo `fresh-N` rồi ném `PermissionError` với chính tên ấy. Helper giả gỡ đúng tệp mẫu. B trả rc 4 sau 1 lần và ghi lỗi quyền gỡ gốc. T tiếp tục tới lần 25, khi chốt ngoài ném Errno 5, mới trả rc 4 và ghi `loi` kèm `ban_va`. Phép đo riêng helper tiếp tục qua 256 tên. Với tên biến mất, T giữ lỗi chính và đặt `FileNotFoundError` làm `__cause__`. Lỗi chia sẻ, lỗi từ chối thư mục và các tên lặp cũng thuộc cùng đường xử lý. Hiệu lực khi tiến trình Windows thật tạo tệp đồng thời **KHÔNG ĐO ĐƯỢC** ở đây.

**Vá theo lớp.** Giữ giới hạn theo tên, thêm ngân sách hữu hạn cho mỗi clone. Chọn và đo ngân sách với clone thật nhiều đối tượng chỉ đọc để giới hạn vẫn cho phép ca hợp lệ. Khi hết ngân sách, giữ lỗi quyền của lần gỡ và ghi lý do dừng vào biên nhận. Thêm đối chứng tên mới liên tục, một tên lặp, hai tên luân phiên, tệp mất và kiểm cả số lần thử lẫn `loi/ban_va`.

```python
if tep in da_thu or len(da_thu) >= gioi_han:
    raise
```

### F03 · P2 · `phan-giai-lenh-gia`

`ops/don_rac_test.py:1795–1861` ghi đủ `executable` để bác đường lộ ở r2. Danh sách cho phép vẫn đồng nhất mọi lần chạy qua đúng Python với một lần chạy stub được phép. Nó bỏ các đối số sau argv[0] trên Linux, và trên Windows chỉ chốt phần tiền tố của chuỗi đã tuần tự hoá. Một hồi quy khởi động script khác qua Python trước khi báo thiếu sẽ vượt phép kiểm. Hậu quả đã đo là script lạ chạy dù x20 xác nhận xanh và báo đã dừng đúng.

**Tái hiện.** Trong bản sao rời, thêm canary cho script `la/gh` có sẵn của fixture. Chạy `python3 -B ops/don_rac_test.py --mot-ca x20_lenh_gia_mat_thi_dung`. Đối chứng chỉ thêm canary: rc 0, 32 lần ghi từ các lệnh tự hiệu chuẩn. Thêm lời gọi dưới đây ngay trước `sys.audit("don_rac_test.thieu_gia", …)`: rc vẫn 0, canary ghi 40 lần. Đây là hoạt động Python trong biên quan sát đã khai. Không cần dựa vào tiến trình ngoài Python hoặc mã C.

```python
subprocess.run(
    [sys.executable, "-B", os.path.join(os.path.dirname(BIN), "la", "gh")],
    check=True,
)
```

**Vá theo lớp.** Giữ và xác minh argv, executable và đích script. Đối chiếu các dạng khởi chạy hợp lệ của hai stub và thao tác Git đã ghim với đường dẫn fixture đã biết. Thêm chốt đếm canary trước/sau phép thử để phát hiện một lần chạy sai dù tên chương trình cha nằm trong danh sách. Quét cùng lớp cho argv list/tuple, chuỗi Windows, override executable, shell, exec/spawn và chạy tiếp sau dấu. Các phản chứng shell, executable lạ và ba đường chạy tiếp hiện có đều đỏ đúng chốt. Lệnh ứng dụng hiện dùng argv list và không truyền `executable=`; lỗi này nằm ở khả năng bắt hồi quy của nghiệm thu.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

G5 khai `x21` canh phân hạng thiếu quyền tạo symlink. `ops/don_rac_test.py:1865–1877` chỉ đưa `m12b` vào cả hai chế độ. Nhánh xử lý riêng ở `m14e` dòng 1620–1623 chạy trước bước kiểm xoá symlink và từ chối thư mục. Nếu nhánh 1314 thoát sớm như thành công, một máy thiếu quyền có thể báo `m14e` đạt dù hai bước chưa chạy. Phép x21 vẫn xanh và log A3 có thể ghi sai kết quả của riêng `m14e`. Nếu `m12b` cũng gặp 1314, kết quả rc 5 của ca đó vẫn chặn toàn bộ A3.

**Tái hiện.** Thay riêng `raise KhongDoDuoc(...)` ở nhánh 1314 của `m14e` bằng `return`, chạy `python3 -B ops/don_rac_test.py --mot-ca x21_khong_do_duoc_khong_phai_dat` trong bản sao. Kết quả rc 0. Trích cùng handler để truyền `OSError.winerror=1314` cho thấy bản gốc ném `KhongDoDuoc` và bản đổi thoát sớm, tương ứng rc 5/0 theo `chay_ca`. Đột biến bỏ rc 5 khỏi mẫu số cho `x21` rc 3 với `CA: 1/1 dat`. Tôi kiểm thêm A1 với mode sai, chốt phục hồi của m14, 11 đột biến gỡ và OID hai checkout trong log A3. Các chốt ấy có bằng chứng riêng.

**Vá theo lớp.** Dùng cùng một hàm phân hạng lỗi tạo symlink cho hai điểm gọi, rồi kiểm cả từng điểm gọi lẫn hợp đồng rc và mẫu số. Hoặc đưa cả hai ca độc lập vào x21 với mô phỏng riêng cho phần Win32 ở `m14e`. Thêm phản chứng nuốt lỗi 1314 cho từng ca và một phản chứng phân loại nhầm lỗi khác. Chạy ca trên tài khoản Windows thật thiếu quyền để kiểm cặp rc 5/4 và đường cleanup. Phần đo Windows đó **KHÔNG ĐO ĐƯỢC** trong phiên này.

### F06 · P3 · `mo-ta-may-do-doi-chung-m14`

A3 dùng chữ “trên cùng máy” cho nhật ký đối chứng riêng `wp1962/windows-asus-20261227-r4.txt`. Nhật ký này chạy trên ASUS, Python 3.13.1, cp1258. Cặp B/T r3 chạy trên DESKTOP, Python 3.12.10, cp1252. Đối chứng cũ có giá trị cho blob B của công cụ và lỗi gỡ trên ASUS. Ghi rõ tên hai máy để hồ sơ phân biệt đối chứng lịch sử với cặp A3 r3 trên DESKTOP.

## BẢNG SĂN

Lệnh chạy từ gốc sandbox với `TMPDIR="$PWD/tmp"`. Các phép đổi mã dùng clone `--shared` và fixture cục bộ. Tệp trong `tmp/` giữ đầu ra các phép dò bổ sung.

| Hướng | Lệnh / đầu vào | Đầu ra thật |
|---|---|---|
| Giờ tệp và link | `python3 -B -` gọi `dat_gio` trên tệp/link, rồi giả tập hỗ trợ rỗng; `cat tmp/preflight-more.log` | `follow=False True target unchanged True`; `fallback True reject symlink True`. |
| Gỡ và liên kết | `python3 -B cay-T/ops/don_rac_test.py --mot-ca m14d_go_clone_xoa_dung_ten_dang_chan`; `python3 -B -` gọi `go_clone` với gitfile, link và submodule; `cat tmp/scope.log` | Ca rc 0. Ba clone đều mất, tệp ngoài còn nội dung; hardlink vẫn 0444. |
| Lỗi và số vòng qua CLI | `python3 -B -` chạy `chay_may(..., ap=True)` với mock đã mô tả ở F02; `cat tmp/retry-cli.log` | B tên mới: `calls 1 rc 4 loi ban_va True`; T: `calls 25 rc 4 loi ban_va True`, chốt ngoài; T tệp mất: `calls 1 rc 4`, ghi Errno 13. |
| Bộ bọc đang dùng | `python3 -B -` chạy `Kho.chay("may", ap=True, chen=…)` sau `boc.nap(MA)`; `cat tmp/boc-cli.log tmp/boc.log` | `boc cli 0 clone False state da_lam sao luu True arity ['1 0']`; hai lỗi giả đều `nguyen True goi helper 0`. |
| Lệnh qua PATH | `python3 -B -` đặt hai shim vô hại đầu PATH, ghim Git thật trong bộ kiểm, gọi `chay_ca`; `cat tmp/path.log` | `m14`, `x20`, `z01` ở T rc 0, mỗi ca 0 lệnh qua shim. `c22` ở cả B và T rc 0, 3 Git qua PATH: `rev-parse`, `log`, `merge-base`. |
| Đột biến lệnh và phân hạng bổ sung | `python3 -B ops/don_rac_test.py --mot-ca <x20/x21>` sau các thay đổi F03/F04 trong bản sao; `cat tmp/x20-x21.log` | Override executable r2 rc 0/r3 rc 3. Script lạ qua Python r3 rc 0, canary 40 thay 32. Nuốt 1314 riêng ở m14e: x21 rc 0. Bỏ rc 5 khỏi mẫu số: x21 rc 3. |
| Cây B/T và mode | Khối Bash A1 trong clone `--shared`, truyền `TMPDIR` qua `env -i` để mọi bản sao ở sandbox; `cat tmp/a1.log` | `A1 DAT 3d52ae3e9338a560a00fb786a9ce14c88ffcd225`. T sai nội dung và T sai mode đều `A1 DO` với rc 0 theo hợp đồng. B sai mode rc 1, không có dòng A1. |
| Khả năng đỏ của A3 | `python3 -B -` đối chiếu tập ID, rc, lý do B và dòng cách ly, rồi sửa từng vế trên bản sao trong bộ nhớ; `cat tmp/log-check.log` | Log gốc `True`. Bỏ dòng cách ly, đổi m14e ở T sang 5, bỏ x20 và đổi lý do một lỗi B: từng phép `False`. Đây là kiểm chứng hồ sơ, không phải chạy Windows. |

## BẢNG ĐO

| Mục | Bằng chứng và kết quả |
|---|---|
| Ca đích Linux | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ID>`: m14, m14b, m14c, m14d, m14e đạt (kiểm đủ 5 qua bốn mảnh); x20, x21 và z01 rc 0 khi chạy riêng. |
| Đột biến Linux mới | `python3 -B manh.py cay-T <i> 4 m14,chi_doc`, i=0..3 chạy song song. Ca 2/2, 1/1, 1/1, 1/1; đột biến 2/2, 3/3, 3/3, 3/3. Tổng 5/5 ca, 11/11 đột biến bị giết đúng lý do. |
| A2 · đo tay | `python3 -B cay-kho/ops/specs/wp2056/do-tay.py cay-T` rc 0, `DO TAY: 18/18`. Sáu chẩn đoán m14 và phép dừng trước biên nhận đỏ đúng mã 3. Phản chứng độc lập F03/F04 vượt các chốt đã có. |
| A2 · số liệu sẵn | Đọc `linux-r3.jsonl` và so set ID với định nghĩa ở T. Đủ 99/99 ca, 257/257 đột biến, 7/7 tự kiểm đúng phân hạng; thiếu/thừa/trùng đều 0. Chạy lại mẫu đích như hai dòng trên. |
| A2 · cổng nhẹ | `env PATH="$TMPDIR" /usr/local/bin/python3 -B cay-T/ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am` rc 0. Ruff 0.17.8 `--no-cache --select F`: `All checks passed!`. `git -C cay-T diff --check HEAD^ HEAD` rc 0. |
| Kích thước | `git -C cay-T diff --numstat HEAD^ HEAD`: +37/-1 và +358/-16, đúng hai tệp, tổng 395 dòng thêm. Classifier write set `sensitive`, dưới 6 tệp/450 dòng theo ADR-0053. Blob và `100644` ở B và T khớp bảng. Hai blob và mode ở `cc8e7827` khớp B. Hunk `ops/don_rac.py` r2/r3 trùng byte. |
| A2 · cổng sau | `scripts/tl.py --selftest`, CI PR, `full_mutant_audit` trên SHA ứng viên sau cấp lease và connector ở trạng thái **chưa chạy trong lượt này**. Classifier M9 xác nhận `full_mutant_audit` bắt buộc. |

### G1–G11

| Mục | Đối chiếu |
|---|---|
| G1 | Nhánh nền hỗ trợ đặt giờ link không chạm đích. Nhánh thiếu hỗ trợ đặt giờ tệp thường và ném `RuntimeError` trước `utime` đối với symlink. |
| G2 | `Kho.chay` đổi argv bắt đầu bằng Git/gh trần sang Python tuyệt đối và stub tuyệt đối trước khi nạp mã, ở cả `runpy` và `chen`. Stub gọi Git thật đã ghim với fixture; bản Windows dùng `subprocess.run`. `z01` ghim Git nhận từ argv và cấm gh; ca không cần Git vẫn chạy. `c22` nằm ngoài biên `Kho.chay`, gọi Git thật qua PATH từ `packet_loop` giống B. |
| G3 | Mất stub gọi audit/ghi stderr rồi `_exit(97)`, cha đổi thành `RuntimeError`, không sinh biên nhận mới. Dấu duy nhất phải ở cuối sổ và mọi sự kiện đã thấy sau dấu làm đỏ. Sổ giải mã bytes/PathLike, giữ toàn chuỗi hoặc phần tử đầu của list, có thêm executable cho Popen. Phép hiệu chuẩn kiểm hai trường đầu. Chốt trước dấu còn hở ở F03. |
| G4 | `main` chạy lại trên Windows khi UTF-8 chưa bật. `Kho.chay` bỏ `PYTHONUTF8` ở child; `z01` và mã trong cha dùng mode cha. Đọc mã và log cp1252/cp1258; chạy lại native **KHÔNG ĐO ĐƯỢC**. |
| G5 | Cả hai nhánh xử lý 1314 đều dựng `KhongDoDuoc` trong mã gốc; `chay_ca` trả 5, lỗi khác trả 4, tổng giữ mẫu số. `x21` chỉ thực thi nhánh symlink của `m12b` (F04). |
| G6 | `m16` ghi byte. m14 vẫn kiểm rc/receipt/trạng thái/clone, đọc lại manifest và khôi phục nội dung trước chốt gỡ. Lỗi mẫu lấy trực tiếp từ ngoại lệ, dùng `realpath` và `lstat` cho chẩn đoán, sáu đối chứng cùng phép thiếu biên nhận đều đỏ. |
| G7 | Quyền và flags đúng như khai, giữ cờ của hardlink và chỉ mở reparse point ở lá. Clone có gitfile hoặc `.git` symlink trên fixture Linux giữ dữ liệu ngoài. Submodule thật theo cấu trúc `.git/modules` thuộc phạm vi gỡ. Thư mục thường bị helper từ chối trong ca native đã lưu. Junction ổn định đọc theo đường rmtree Windows và phép thử tay kèm packet, chưa tự chạy Win32. |
| G8 | Linux truyền lỗi nguyên và không gọi helper. `None`, bytes, PathLike, tên trong dấu ngoặc kép và tên ngoài prefix bị từ chối. `p/../ngoai` đi qua kiểm tiền tố trong mô phỏng, helper bị chặn trong fixture; chưa có đường rmtree/bộ bọc được đo nào sinh tên như vậy. Khe thay cha đã khai. Tên lặp, lỗi phụ và lỗi tệp mất phù hợp; ngân sách với tên mới còn F02. |
| G9 | Diff đường chạy chỉ thay gỡ clone. D8, lượt khô, sao lưu và nhánh worktree đi trước hoặc đi đường riêng như B. Lỗi OSError vẫn thành `loi` và giữ `ban_va`; phép CLI xác nhận cho tệp mất. Phần phạm vi đã loại của #1997 giữ nguyên. |
| G10 | Đã đo đường CLI nạp thực dưới `boc.py` với một đối số, cùng hai nhánh lỗi. Phần Windows đường dài và chia sẻ file handle **KHÔNG ĐO ĐƯỢC** tại đây. |
| G11 | Đúng 8 đột biến m14d và 3 đột biến m14e. Cả 11 bị giết. Những kiểm tra cụ thể lệnh Win32, không đóng sau mở thất bại và đóng ngay cả khi đặt disposition hỏng đều có trong mock. Log DESKTOP xác nhận ca native m14, m14d và m14e đạt. |

## CHỐT WINDOWS

ADR-0060 áp mặc định theo ADR-0062 N1. Theo thứ tự M3, diff B..T không ở làn lưu trữ. Bước 2 khớp vì hai tệp Python có dòng mới chứa `os.name`, `os.sep`, `subprocess` và đặc tả khai `windows: required`. Classifier trả `required`. Dừng phân loại tại bước 2.

Nhật ký DESKTOP ghi một lệnh, B trước T, cùng Windows 10.0.26300.0, Python 3.12.10, Git 2.56.0.windows.4 và cp1252. Log có `cach_ly DAT gh rc=0 git rc=128 fatal: transport 'https' not allowed`, commit B/T đủ 40 ký tự, tree và cả bốn blob khớp. So ID với hai tập CA: B đủ 95 ID, 5 đạt, cả 90 lỗi rc 4 có `UnicodeEncodeError`; T đủ 99 ID, toàn bộ rc 0. Đối chứng lịch sử ASUS giữ blob công cụ của B, m14 đỏ rc 3, công cụ rc 4, `winerror=5`; đây là máy khác với cặp r3 (F06).

M3(a) **chưa xanh** vì lỗi setup ở B. Dừng đánh giá cổng ở (a). Tập đỏ T rỗng trong log, dữ kiện ấy không bù được (a). A3 có số đo đúng kỳ vọng cho cặp dựng r3. Log cục bộ hỗ trợ kiểm bằng chứng, không xác minh lại phiên Windows hoặc phép cách ly từ chính Python trên máy thật. Trước merge trên H, M3 cần cặp hợp lệ hoặc quyết định miễn đúng thẩm quyền, neo H. Chưa đo Windows thiếu quyền symlink, junction và đường dài native qua bộ bọc, ổ khác NTFS, Windows cũ hay thời điểm thay cây đồng thời.

## GHI NHẬN

- Đếm lịch sử từ JSON nguồn: wp1962 có `phan-giai-lenh-gia` 4 lượt và `nhan-dang-loi-windows-m14` 2 lượt. Tám lớp có từ hai lần ở wp1901 khớp hai lần chuyển tiếp qua wp2039. Ba lớp của lượt wp2039 lặp ở wp2056 r1 khớp sổ nguồn. Sổ xét lại của wp2056 lượt 1 có đúng bốn neo slug, revision 1, thời điểm sau verdict và băm đúng r1. Metadata đăng/sửa và việc mục sổ có bị bác theo Q6 **KHÔNG ĐO ĐƯỢC** offline.
- Theo Q2, các trục mã có trần 5 vòng và 5 lời gọi Codex. Mỗi revision đặc tả có 2 lời gọi; trần thường là 3 revision có verdict. Hồ sơ được giao cho thấy r1 có verdict, r2 có output dở nên tính một lời gọi nếu có chứng cứ launcher theo ADR-0052, r3 là lượt verdict thứ hai và lời gọi đã biết đầu tiên trên r3. Q4 có ba lớp lên lần 4, cần mục sổ mới neo lượt 2 trước vòng vá tiếp nếu còn đường đi. Cổng lặp cùng finding ID trên đường state có ưu tiên, và lần 5 theo lớp buộc dừng cứng. Hội tụ 2/5 = 40% trên một chuyển tiếp, chưa đủ hai chuyển tiếp liên tiếp để kích chốt. Không dùng mục sổ lượt 1 để thay cho lượt này.
- Dữ liệu Issue xác nhận chủ kho giao phạm vi gộp, ghi ASUS là máy dự kiến và chỉ định Antigravity. Chưa có bằng chứng offline đủ cho đường tự đóng băng theo ADR-0067 QĐ2, lease hay quyền merge/miễn M3. Spec giữ yêu cầu duyệt băm và cấp lease. Write set chỉ có mã dọn cục bộ và bộ kiểm; không thay cơ chế uỷ quyền hay đường ref D5. Phần mở F02 và F03/F04 cần được xử lý trước khi coi phạm vi thực thi và bằng chứng nghiệm thu đạt.
- Hành vi có sẵn ở B: `c22` phân giải Git qua PATH trong fixture. Dữ liệu Issue nêu mục tiêu rộng hơn, G2 mô tả cụ thể `Kho.chay` và `z01`, và phép đo hai cây cho cùng ba lệnh. T không làm xấu nhánh đó. Phần còn lại của #1997, CI Windows và đột biến Windows nằm trong giới hạn đã khai.
- Kết luận M1: 0 P0, 0 P1, 3 P2 và 1 P3 mở. Ba checkout đầu vào giữ HEAD và trạng thái sạch. Biên nhận Q5 tại `dac_ta-2.json`; `ket-qua.json` tại đường dẫn được giao là bản sao nguyên byte.
