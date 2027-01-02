verdict: changes_requested
reviewed_sha: 28195374af5b0cf9af0099653752b9b200298800
base_sha: ce07bc4bb89c2c0adb5b8fd2faa61aa8ee04cff1
spec_sha256: 5e1aa83ae1d3499b0112ac6d8b2ceec56a1fe113dd249abff7f1b5889b0aa84b

# wp2244-p2i r1 g1 · Review mã ma/1

Cây của T là `275df1cc6fc3c260b6b132e8632ea0df48be269d`. T có đúng một cha B. Tự chạy A1 thuận và nghịch đã xác nhận cây của T bằng B cộng bản vá đóng băng và cây B cho kết quả `A1 DO`. Băm bản vá `3aaf224140747d9509add496bd99b4d09a5e33f79487b1ca88e60f0ab6101bbd`, băm M `a63fe66358ceb4556d4582aef53909c32e9fa914384c06d5341c0b9a194f4efa`, các blob và mode B/T đều khớp. Cả bốn lệnh chạy riêng từng ca A2 trên Python 3.13 và 3.11 trả 0. Bộ đột biến lịch in `9 / 9`.

## ĐỐI CHIẾU GÓI TRƯỚC

Đã đọc verdict ma/3 của `wp2244-p2b` ở `73ccc2c9f110d92e3464a523c31b15660c735659` và sổ tách. `git diff --no-ext-diff <ma/3> HEAD | cmp - ho-so/p2b-r3-sang-p2i-r1.diff` trả 0.

| Finding ma/3 | Biểu hiện tại T và bằng chứng tự kiểm |
| --- | --- |
| F03 · `pham-vi-tham-quyen-xoa` | Cơ chế cũ đã bỏ: diff bỏ hỏi `--git-dir`, nhận stdout rồi so chuỗi, và đọc index. T:60–63 và M:55–59 gọi cùng ba lệnh Git. Các đường Gitfile, tên có CR/LF, tên Unicode và dấu nối stdout cũ hết chỗ chi phối quyết định của lịch. Việc Git chọn đích vẫn có tác dụng theo giới hạn L1. Không còn biểu hiện của lớp này trong ranh giới hiện tại. |
| F05 · `nghiem-thu-khong-phu-tung-chot` | Các chốt hỏi đích Git và xác thực index đã ra khỏi L1. Ca lịch đạt trên hai Python, bảng lỗi giả đạt 29/29 và đột biến theo chốt đạt 9/9. Ca wrapper thật `r2244a/b/e/g/h` đạt riêng 5/5. Ca lịch vẫn dùng wrapper giả, một gốc cấu hình và chỉ lấy ảnh `.git` của công cụ trong đường fetch hỏng. Có thêm đối chứng mốc nhật ký khi tải hồi phục. Các lỗ hổng phép đo còn lại ở F03 của lượt này, mức P3. |
| F07 · `thu-lai-lam-mat-du-lieu-cuc-bo` | Biểu hiện dọn nhật ký sớm đã đóng theo chốt thời gian: T:13,101 cố định ngưỡng trước vòng tải, cả cửa hồi phục và hết lượt đều qua cùng `finally`. Đối chứng `moc_cuoi_luot` đỏ đúng chốt tuổi. Còn biểu hiện trong ranh giới (1) khi có fetch thành công nhưng cả lượt tải vẫn thất bại do reset. Xem F01. |
| F08 · `fixture-khong-tuong-thich-windows` | Diff xác nhận đã bỏ dựng thư mục có LF trong tên. T:3351–3354 chỉ tạo tên cố định ASCII trong khối thay thế. Đọc tiếp T:3356–3364 thấy một phụ thuộc khác vào nền tảng ở mã hóa đường dẫn trong wrapper giả. Xem F04, mức P3. |

## FINDING

### F01 · P2 · `thu-lai-lam-mat-du-lieu-cuc-bo` · Ranh giới (1)

**Lượt báo tải hỏng vẫn có thể xóa dữ liệu chỉ vì đã thử lại.** M:58–59 dừng ngay nếu fetch đầu tiên hỏng. T:59–68 sẽ fetch tiếp và chạy `reset --hard` sau mỗi fetch thành công. Checkout của reset có thể xóa hoặc ghi đè các đường dẫn trước khi lỗi ở một đường dẫn khác. Khi reset trả khác 0, T thử lại trên chính cây đó. Đường hết ba lần ở T:66,98–102 chỉ ghi lỗi, trả khóa và dọn nhật ký.

Một trạng thái cụ thể là `cong-cu` đang theo dõi `a.txt` có thay đổi cục bộ và `z/blocked.txt`. Commit mới ở nguồn xóa `a.txt` và đổi `z/blocked.txt`. Nguồn tạm mất trong lần fetch đầu, sau đó có lại. Trên Linux với tài khoản thường, thư mục `z` không cho ghi. Trên Windows, một tiến trình giữ `z/blocked.txt` với chế độ mở cấm xóa. M dừng ở fetch đầu và giữ `a.txt`. T fetch được ở lượt sau, reset có thể gỡ `a.txt` rồi lỗi khi cập nhật tệp bị chặn. Nếu chốt I/O kéo dài qua lần thứ ba, T trả 1, Python chưa được gọi và thay đổi cục bộ của `a.txt` đã mất. Đường này có cả ở chạy khô và `-Go`. Cùng cơ chế có thể ghi đè nội dung theo dõi hoặc xóa tệp lạ chắn đường trong checkout dở. Fetch thành công cũng có thể cập nhật ref của bản sao ngay cả khi reset kế tiếp hỏng.

Ngoại lệ ở vế (1) áp khi cả lần tải hoàn tất, tức fetch **và** reset đều thành công ở nhánh này. L1 dòng 65 có khai hậu quả của reset và của lượt tải hồi phục. Ca Linux hiện đo `index.lock` chặn reset sớm rồi cho lần ba thành công và một lượt fetch hỏng cả ba. Hai phép đó chưa đi qua checkout đã ghi dở rồi hết số lần thử.

**Hướng sửa.** Tách việc dựng bản tải thử khỏi cây công cụ hiện hành và chỉ nhận cây mới sau khi tải xong, hoặc giữ đủ dữ liệu để phục hồi các thay đổi của lượt thất bại. Chốt đóng là đối chiếu M/T trên cùng trạng thái ban đầu và cùng lịch khôi phục nguồn, với điều kiện cả hai cùng báo lỗi.

**CHỜ ĐIỀU PHỐI ĐO** — dùng hai bản sao riêng, phục hồi nguồn sau lỗi fetch đầu và giữ lỗi ghi đúng một đường dẫn checkout qua hai lần reset còn lại, rồi đối chiếu mã thoát, đường dẫn đã xóa, byte cục bộ và việc gọi wrapper.

### F02 · P2 · `lich-thu-lai-khong-bao-trum-loi-tai` · Ranh giới (2)

**PowerShell 7 có thể chuyển mã lỗi Git thành ngoại lệ trước khi vòng thử lại xử lý nó.** T:6 đặt `$ErrorActionPreference = 'Stop'`. Trong PowerShell 7.4 với `$PSNativeCommandUseErrorActionPreference = $true` từ phiên gọi, lệnh native trả khác 0 tạo lỗi PowerShell và `Stop` làm luồng nhảy tới `catch` ở T:98. Cả fetch, reset và clone ở T:61–63 đều chịu cơ chế này. Lịch trả 1 ngay và bỏ qua ghi lỗi theo lần, nghỉ 60 giây và các lần thử tiếp, dù nguồn có thể hồi phục. L1 dòng 60 yêu cầu bắt mã lỗi trên cả ba lệnh. Diff gói trước cũng xác nhận T đã bỏ dòng đặt preference về `$false`.

Kết luận theo mã áp cho PowerShell 7.4 trên Linux và Windows. Windows PowerShell 5.1 không có preference này. Probe proxy và đọc HEAD giữ cách gọi của M. Python tại T:93–95 đã chuyển sang `Continue` và nằm sau vòng tải. Các ca A2 đạt với `-NoProfile` ở môi trường Linux mặc định. Hồ sơ gói trước có phép đo ngoại lệ native khi bật preference, còn lượt này tự đối chiếu mã và chạy ca mặc định.

**Hướng sửa.** Giữ mã thoát của cả ba lệnh trong cơ chế retry cho dù phiên gọi bật xử lý lỗi native. Chốt đóng là cùng số lần và cùng kết quả hồi phục với preference bật và tắt.

**CHỜ ĐIỀU PHỐI ĐO** — đặt preference bằng `$true` trong phiên PowerShell 7.4, lần lượt gây lỗi clone, fetch, reset và xác nhận số lần, khoảng nghỉ cùng kết quả khi Git hồi phục.

### F03 · P3 · `nghiem-thu-khong-phu-tung-chot` · Nợ #2133

- T test:3356–3364 dùng wrapper giả và một gốc cấu hình. Ca kiểm thứ tự ba đối số đầu, danh sách gốc và chế độ chạy, rồi kiểm mã thiếu wrapper. Nó chưa đối chiếu toàn bộ đối số, xác nhận vắng biên nhận trong từng nhánh lỗi hay kết hợp đường lịch với wrapper thật và nhiều gốc. Các ca wrapper thật đã chạy riêng.
- T test:3368–3369,3395–3405 chỉ mô phỏng nguồn bị giấu và `index.lock`, lấy ảnh `.git` trong một đường fetch hỏng. Còn thiếu đối chiếu toàn cây với M khi reset ghi dở, ca clone bị ngắt, lỗi fetch trước lúc mở `FETCH_HEAD`, và lỗi của ba lệnh dưới preference khác mặc định. Giải thích ở A2 về `FETCH_HEAD` có giới hạn sau khi mở tệp. Ma trận đã chốt 29 phần tử đều đỏ.
- T test:3406–3420 đi qua BOM/CRLF, lệch Unicode và vắng bản lịch. Còn thiếu chốt khi tệp lịch tồn tại mà đọc báo lỗi và khi khóa quá hạn giữa các lần tải. Mốc nhật ký đã đo ở hai đường tải hồi phục. Ca hết lượt có kiểm mã và trạng thái khóa, chưa so tập nhật ký trước/sau với M.
- T test:3376–3394 dùng log và cửa sổ ngủ một giây để phục hồi nguồn hoặc bỏ `index.lock`. Phép đo nhạy với tiến trình cha bị trễ qua lần thử kế tiếp. Hạn `communicate` và `finally` thu hồi pwsh trực tiếp, còn tiến trình con giữ pipe và lỗi hoàn nguyên fixture chưa được đo. Nhánh không có pwsh qua chín neo văn bản cùng neo `$Nghi = 60`, và đối chứng có `CI=1` đỏ đúng chốt thiếu pwsh.

**Hướng sửa.** Thêm phép đo trực tiếp cho từng ranh giới chưa có đối chứng và đồng bộ khôi phục fixture với lần thử của Git.

**CHỜ ĐIỀU PHỐI ĐO** — đối chiếu từng chốt chưa đo với trạng thái của cây, biên nhận, khóa và tiến trình, dùng cùng điều kiện ban đầu và chứng cứ cho cả đường đạt lẫn đường lỗi.

### F04 · P3 · `fixture-khong-tuong-thich-windows` · Nợ #2133

T test:3356–3364 ghi mã nguồn Python cho wrapper giả bằng `write_text()` với mã hóa mặc định. Mã sinh nội suy `repr` của hai đường dưới thư mục tạm, giữ nguyên ký tự Unicode in được. Trên Windows với locale cp1252 và đường tạm có ký tự ngoài cp1252, fixture có thể lỗi ngay khi ghi. Với tên chứa `é`, việc ghi có thể thành công nhưng cho byte cp1252 và Python đọc mã nguồn theo UTF-8, nên wrapper có thể lỗi cú pháp trước khi ghi đối số. T test:3407–3408 đã dùng UTF-8 tường minh ở hai chỗ ghi bản lịch. Phép A2 trên Linux đạt. Phân loại P3 dựa trên giới hạn nghiệm thu đối với ca và điều kiện Windows này mới được đọc từ mã.

**Hướng sửa.** Ghi mã nguồn wrapper giả bằng UTF-8 và đo lại với đường tạm Unicode trên Windows.

**CHỜ ĐIỀU PHỐI ĐO** — chạy riêng ca lịch với bộ mã mặc định Windows không phải UTF-8 và đường tạm có tên biểu diễn được cùng tên ngoài bộ mã ấy.

## BẢNG LỚP

| `class_slug` | Finding và mức mở | Nguồn và số lần tính đến ma/1 | Chốt đóng |
| --- | --- | --- | --- |
| `thu-lai-lam-mat-du-lieu-cuc-bo` | F01 · P2 | Kế thừa 2, ma/1 là lần 3. Gói trước F07, biểu hiện mất nhật ký đã xử lý. | M/T cùng tải hỏng, bảo toàn dữ liệu cục bộ qua một reset đã bắt đầu ghi. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | F02 · P2 | Kế thừa 2, ma/1 là lần 3. Cơ chế native đã từng được ghi trong hồ sơ gói 2. | Clone, fetch và reset cùng tuân L1 dưới cả hai giá trị preference. |
| `nghiem-thu-khong-phu-tung-chot` | F03 · P3 | Kế thừa 2, ma/1 là lần 3. Gói trước F05. | Đối chứng cho phạm vi đối số, dữ liệu trước/sau, lỗi đọc, thời gian và thu hồi fixture. |
| `fixture-khong-tuong-thich-windows` | F04 · P3 | Kế thừa 0, ma/1 là lần 1. Gói trước F08 về tên LF đã bỏ. | Kiểm fixture và wrapper giả trên Windows với đường tạm Unicode. |
| `pham-vi-tham-quyen-xoa` | Gói trước F03, không có finding tại T | Kế thừa 2. Lượt này không tăng. | So byte và đối chiếu ý nghĩa ba lệnh Git với M trong giới hạn đã duyệt. |

Lượt đầu của packet có 4 lớp mở, 0 P0, 0 P1, 2 P2, 2 P3. Theo ADR-0069 Q4/Q6, ba lớp lên lần thứ ba cần mục sổ `xet_lai_cach_lam` mới neo đúng ma/1 trước lượt tiếp theo. Lượt này chưa chạm dừng cứng. P3 thuộc nợ #2133 theo đặc tả. Hồ sơ land xử lý từng P3 theo lease và ADR-0060/0067.

## BẢNG SĂN

| Hướng | Bằng chứng |
| --- | --- |
| Danh tính, thẩm quyền ghi, kích thước | A1 thuận/nghịch, một cha, băm spec/patch/M, blob và mode khớp. Tệp spec ở ref đóng băng cho blob `0a8be1cedbc01b845a5a906ba798763ed96ff816`. Write set ba tệp, băm `02a602436710b21f0a156a57f00a1c9c44daa203312e4c5021f43dccb1329a0b`. Classifier tính `sensitive`. Numstat +214/−5, trong trần 6 tệp và 450 dòng thêm của ADR-0053. |
| Đích Git và chọn chế độ tải | So ba lệnh ở M:55–59 với T:60–63 và diff gói trước. Điều kiện có `.git` như M. Chuyển clone sang fetch/reset giữa hai lần có thể xảy ra nếu còn `.git` sau clone dở. |
| Retry và ghi dở | Đọc đường báo lỗi native tới `catch` và các điểm có thể ghi trước khi Git trả lỗi. Đo ca thật cho lỗi clone, index lock và fetch. Hai đường khác ở F01–F02. |
| So bản chép và mã thoát | T:71–77,93–98. Ca và đối chứng đo BOM, CRLF/LF, Unicode, vắng lịch, mã Python và thiếu biên nhận. `ReadAllText` đọc theo .NET và lỗi I/O được xử lý trong `try`. Điều kiện lỗi đọc chưa chạy. |
| Gốc clone và chế độ xóa | M:62–72 và T:78–88 khớp byte trực tiếp, SHA-256 đoạn `1c882bb82c7f2cda4cc7989f0661b2b50066d8b4ae21bb1d28ed12156f08fcf1`. Ba đối chứng bỏ gốc đỏ. Năm ca wrapper thật đạt riêng. Điều kiện `-Go` và `--ap-dung` được đo cả hai chế độ. |
| Khóa và tuổi nhật ký | M:11–54/T:14–57 và M:81–83/T:98–100 khớp byte. Ca giữ khóa người khác, xử lý hạn hỏng và hạn cũ. Đối chứng dọn theo mốc cuối và bỏ dọn đều đỏ. |
| Bảo toàn sổ kiểm | So chính các mục `CA`, `DOT_BIEN`, `TU_KIEM` giữa hai module B/T. `CA` 130 → 131, `DOT_BIEN` 385 → 394, `TU_KIEM` 15 → 15. Không mục nào mất hay đổi. Chỉ thêm ca `r2244k_lich_chay_ban_trong_kho` và chín đột biến `r2244_lich_*`. |
| Tuyến điều phối CI | Diff chỉ thêm hai phụ thuộc tại `.claude/dev/ci_dang_ky_test.py:971`. Tự gọi `chon_bo` và `lap_lich` với từng diff đơn tệp của hai script, cả hai chọn `ops/don_rac_test.py`. Đối chứng `docs/x.md` bỏ qua. L3 đạt. |
| Tương thích PowerShell và fixture | M có BOM, T không có BOM. Toàn bộ ký tự ngoài ASCII của T nằm trong chú thích. Đối chiếu biến preference ở PowerShell 7.4, nhánh Windows đọc registry như M, và cách mã hóa wrapper giả ở F04. |

### Đối chiếu toàn bộ M và T

| Khối | Kết quả |
| --- | --- |
| M:1–10 → T:1–12 | Chú thích đầu và BOM đổi theo L1. M:3–10 và T:5–12 khớp byte. |
| M:11–54 → T:13–57 | T:13 thêm mốc UTC đầu lượt. Các dòng sau mốc giữ nguyên tham số đường dẫn, tên nhật ký, môi trường, proxy, chọn khóa và thời hạn. |
| M:55–61 → T:58–70 | Ba lệnh Git giữ nguyên đối số. T đưa chúng vào vòng thử lại, chuyển nhật ký lỗi sang mã và số lần. Dòng ghi HEAD giữ nguyên. Xem F01–F02. |
| T:71–77 | Khối mới kiểm tệp lịch, giải mã hai tệp, bỏ CR rồi so Ordinal. Ghi cảnh báo trước khi chọn gốc. |
| M:62–76 → T:78–92 | Chọn gốc, kho và danh sách giữ khớp byte. Trong mảng gọi Python chỉ đổi đường wrapper tại T:89. Đường lõi và các đối số khác giữ nguyên. |
| M:77–87 → T:93–104 | Pipeline Python và mã thiếu biên nhận giữ nguyên. T:97 thêm ưu tiên mã 5 sau mã Python/biên nhận. Cách trả khóa giữ nguyên. T:101 dùng mốc đã chụp thay giờ UTC lúc dọn. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, pwsh 7.4.6, Python 3.13.18 và 3.11.18. Kết quả dưới đây neo T trừ đối chứng A1 dùng B.

| Phép | Nguồn | Kết quả |
| --- | --- | --- |
| `bash a1-r1.sh <cay-kho tuyệt đối> <B> <T> <patch tuyệt đối>` | Tự chạy | `passed`, rc 0, `A1 DAT 275df1cc6fc3c260b6b132e8632ea0df48be269d`. |
| A1 thay T bằng B | Tự chạy | Đối chứng đạt, rc 0 theo giao diện script, `A1 DO: T co cay 43c359bc9dbbff1fbbb4cd10e9036f363bfe164c`. |
| `python3 -B ops/don_rac_test.py --mot-ca <ca>` và cùng lệnh với `/usr/bin/python3.11` | Tự chạy hai ca A2 | `passed`, 4/4 lệnh rc 0 cho `r2244k_lich_chay_ban_trong_kho` và `l03_ps1_tinh_va_mac_dinh_in`. |
| `python3 -B ../do-san/db96.py '^r2244_lich' 'a^' 1 0` | Tự chạy | `passed`, rc 0, `9 / 9` theo bộ phân hạng `GIET` của ca đích. |
| `python3 ../ma-tran-r1.py "$PWD"` tại T | Tự chạy | `passed`, rc 0, 29 dòng OK, `XONG 29`, 0 dòng mở đầu bằng `***`. |
| `python3 -m ruff check --no-cache --select F ops/don_rac_test.py .claude/dev/ci_dang_ky_test.py` | Tự chạy Ruff 0.17.8 | `passed`, rc 0, `All checks passed!`. |
| `git diff --check HEAD^ HEAD` tại T | Tự chạy | `passed`, rc 0, không có đầu ra. |
| `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` | Tự chạy | `passed`, rc 0, `bien_dich_py311: 113/113`. |
| `--mot-ca r2244a/b/e/g/h` | Tự chạy từng ID đầy đủ với Python 3.13 | `passed`, 5/5 lệnh rc 0. |
| `--mot-ca r2244k_lich_chay_ban_trong_kho` với PATH không có pwsh | Tự chạy Python 3.11 | Không đặt CI, rc 0 cho chốt văn bản. Đặt `CI=1`, rc 3, `KHÔNG ĐO ĐƯỢC: CI không có pwsh`. |
| Cổng đăng ký CI trọn bộ | Bằng chứng điều phối trên cây bằng T, `do-san/ci_dang_ky.log` | rc 0, `2381/2381` phản chứng, `TỔNG: ĐẠT`. SHA-256 log `c4fa2ab28566e54bd45944e54e673f77c0b833133a54219907d981dfb5f2a4b0`. |
| Trọn bộ dọn rác, `scripts/tl.py --selftest` và CI Linux của PR | ADR-0072, A3 sau approve | `not_run` ở lượt này. |

## CHỐT WINDOWS

ADR-0060 M3 bước 1 không khớp vì packet có thay đổi mã. Bước 2 khớp vì diff có `*.ps1` và `.claude/dev/**`, spec cùng lease khai `windows: required`. Phân loại **`required`**, dừng ở bước 2. M3(a) chưa có cặp chạy native Windows. M3(b)/(c) chưa có số liệu để xét. CI Windows, đo Windows và `full_mutant_audit` là `not_run` có miễn cho kế hoạch tại #2100, comment `8148417511`. Lease yêu cầu neo miễn đúng SHA ở K6 khi có ứng viên được duyệt. [Nguồn miễn trong đặc tả và lease](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511)

## NGOÀI RANH GIỚI

- Lựa chọn kho/cây làm việc của Git qua Gitfile, symlink, cấu hình và `GIT_*` giống M. Giới hạn L1 cũng khai lịch tin bản trên đĩa, có thể chịu ảnh hưởng của bản sót, sparse checkout, sửa đồng thời hoặc lượt chạy chồng. Nợ theo #2133.
- Hai bước hỏi rồi ghi khóa, cửa sổ khóa 75 phút và việc tải có thể chậm qua hạn nằm trong giới hạn đã khai. Chuyển task, chép lên hai máy và hành vi do khác bản wrapper là việc của các phần khác của #2244. Phạm vi D6b/D8 của ADR-0070 và E4 theo ADR-0067 được giữ trong hồ sơ này.
- Phép đo riêng cho clone bị gián đoạn, bản lịch không đọc được và lượt tải vượt hạn khóa vẫn còn thiếu. **CHỜ ĐIỀU PHỐI ĐO** — quan sát cây sau clone dở, mã thoát khi đọc tệp bị từ chối và dữ liệu khóa trong một lượt tải vượt 75 phút trên nền được giao.

## GHI NHẬN

Reviewer OpenAI Codex, GPT-6, phiên cục bộ `cf620499`, effort chưa đo. Executor theo lease là Google Antigravity, model family `gemini`. Head và cây B/T được đối chiếu trước và sau phép đo. Hai checkout sạch tracked, untracked và ignored ở các mốc quan sát. Phạm vi thực thi là sandbox `workspace-write` với hai checkout dùng chỉ đọc, không có thao tác mạng, push hay chạy lịch triển khai. Đặt `TMPDIR` trong sandbox. A1 có sẵn dùng `env -i`, nên clone chia sẻ và index tạm của riêng A1 dùng `/tmp`.

Kết luận `changes_requested` do F01 và F02. A1 và A2 đạt trong phạm vi phép đo đã chốt. Các tình huống F01, F02 và F04 bổ sung dựa trên đường chạy đọc từ mã, có ghi riêng phép đo còn chờ.

Biên nhận `verdict_lop.v1` ở `ma-1.json` và đường dẫn `ket-qua.json` được giao khớp từng byte. Lệnh `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json` trả 0.
