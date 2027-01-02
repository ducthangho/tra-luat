verdict: changes_requested
reviewed_sha: 73ccc2c9f110d92e3464a523c31b15660c735659
base_sha: ce07bc4bb89c2c0adb5b8fd2faa61aa8ee04cff1
spec_sha256: eb1951cd6257e635afd5036b673f7b45215f84039b5aee4265c4459622f9f732

# wp2244-p2b r3 g1 · Review mã ma/3

T có đúng một cha B. Cây `5db317af55d5477f9726df6b3c4ec8609bcdb2f1` đúng bằng B cộng bản vá đã duyệt. A1, các phép đo A2 trên Linux và L3 đạt. Còn hai P2 và hai P3.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu với ma/2 tại `2aa17021a4d5892a34d75c4552e9300971965054`. Diff trực tiếp r2–r3 khớp từng byte với `ho-so/r2-sang-r3.diff`. Hai bản sổ cục bộ số 5 và 6 ghi đúng lớp và neo ma/2.

| ID | Nhãn PROTOCOL §8 | Bằng chứng tự kiểm |
| --- | --- | --- |
| F03 | **VÁ HỜ** | `r2244k` với script r2 trả 3 ở ca U+00AD, với T trả 0 trên cả hai Python. Hai đối chứng văn hoá và lấy dòng đầu đều đỏ. Phép đo riêng với stdout vô hại trên pwsh 7.4.6 cho thấy CR cuối dữ liệu nhập bị gộp vào CRLF, còn nối mảng với `$OFS` rỗng làm mất phần tử dòng rỗng. T:61–63 vẫn nhận chuỗi sau hai bước biến đổi này. |
| F04 | **ĐÃ VÁ THẬT** | T:75–78 kiểm rc, lấy kiểu mục và tên rồi kiểm đúng tên bằng `List[string].Contains`. Cả ba tên được đo với thư mục và gitlink ở `r2244k` trên hai Python. Các đối chứng nhận tiền tố, bỏ kiểm từng tên Python hoặc nhận gitlink đều đỏ. Mode liên kết `120000` cũng bị loại theo mã. |
| F05 | **VÁ HỜ** | `r2244k` trên hai Python và ma trận độc lập xác nhận hai phản chứng đầu ra Git cùng ba mẫu gitlink mới. Đọc fixture vẫn thấy những khoảng hở ở F05. |
| F07 | **VÁ HỜ** | `r2244k` tự đo reset hỏng hai lần rồi được. Đối chiếu M:54–60,82–85 với T:57–71,105–108 và đặc tả dòng 72,87. So với M tải được ngay giải quyết các biểu hiện ghi đè và đi tiếp khi T tải được nhờ thử lại. Cả ba lần tải đều hỏng vẫn đi tới dọn nhật ký muộn hơn M, nằm ngoài ngoại lệ ở vế (1). |

F01 và F02 vẫn đóng. `cmp` vòng chọn gốc và dòng đặt `$Kho` ở M:62–71 và T:84–93 trả 0, băm đoạn là `bc9e5d2882096cf090de677fee952cce14527b7a147b5ec69fe15d4f74dc61ae`. Ca lịch đo đối số chứa gốc cha, gốc thường và gốc phần sót. Đối chứng bỏ từng gốc đỏ. Các ca wrapper thật `r2244a/b/e/g` chạy riêng đều rc 0.

F06 vẫn đóng. Hạn monotonic và `finally` thu hồi tiến trình trực tiếp tại T test:3383–3395 còn nguyên. Đối chứng `khoa_het_han_van_doi` trả 3 từ timeout bên trong ca. Hành vi của hậu duệ và lỗi khôi phục fixture thuộc phần đo còn thiếu ở F05.

## FINDING

### F03 mang sang · P2 · `pham-vi-tham-quyen-xoa` · Ranh giới (2), (3)

T:61–63 dùng Ordinal trên chuỗi sau khi PowerShell đã tách dòng đầu ra native và nội suy `"$Kg"`. Điều đó xử lý U+00AD và LF cuối tên trong ca hiện có, với dấu nối mảng mặc định.

- Trên Linux, tên Git directory có CR cuối là tên hợp lệ. CR của tên và LF kết thúc dòng có thể được PowerShell đọc thành một dấu xuống dòng CRLF. Sau khi tách dòng, kết quả có thể chỉ còn đúng một chuỗi `.git`, làm T đi tiếp tới fetch/reset dù tên Git đã trả khác tên được phép.
- Phép nội suy cũng nối mảng theo `$OFS` của phiên gọi. Nếu dấu nối rỗng, một dòng `.git` kèm dòng rỗng trở thành `.git`. Ca dùng `-NoProfile` và dấu nối mặc định.

Phép đo định dạng trên pwsh 7.4.6 dùng stdout mẫu `abc`. Bản có CR trước LF cho một phần tử và bằng `abc` theo Ordinal. Bản có thêm LF cho hai phần tử, so khác ở mặc định và so bằng với `$OFS` rỗng. Tên chứa CR/LF bị Windows từ chối ở đường dẫn Win32 thông thường. Phép đọc và nối stdout của script có cùng cấu trúc trên Windows. M đi theo đích Git chọn, nên finding này là sai điều kiện đã khai trước khi ghi.

Điều kiện đóng là xác nhận toàn bộ câu trả lời của Git, với dấu kết dòng do Git tạo được xử lý tường minh và độc lập với dấu nối mảng của phiên. **CHỜ ĐIỀU PHỐI ĐO** — kiểm độc lập câu trả lời của Git thật và quyết định từ chối trước khi ghi ở các trường hợp CR cuối và dấu nối mảng rỗng.

### F07 mang sang · P2 · `thu-lai-lam-mat-du-lieu-cuc-bo` · Ranh giới (1)

Cả ba lần tải hỏng vẫn có thể làm lịch xoá tệp mà M giữ. Cùng một trạng thái đĩa, đặt một biên nhận trong `nhat-ky` còn 30 giây mới đủ 90 ngày, và để nguồn clone hoặc fetch tiếp tục hỏng nhanh cả lượt. M:54–60,82–85 đi vào dọn ngay sau lỗi đầu, khi biên nhận còn trong hạn. T:59–71 ngủ hai lần 60 giây rồi mới vào `finally`. T:107 xét giờ UTC lúc dọn, nên biên nhận đã quá hạn và bị xoá. Nhánh này cũng áp dụng với lỗi hỏi đích Git hoặc reset nếu M gặp lỗi ngay lượt đầu, ở cả chạy khô và `-Go`. Lập luận theo mã trên Linux và Windows.

Vế (1) chỉ đổi lượt đối chiếu khi T **tải được** nhờ thử lại. Với lượt hồi phục, M tải được ngay cũng có thể ghi đè dữ liệu đang theo dõi và tệp lạ chắn đường khi reset, rồi tiếp tục tới lượt dọn khi có `-Go`. Đoạn “Hệ quả của việc thử lại” mô tả đúng việc dời mốc 90 ngày theo giờ dọn. Vế (1) vẫn áp cho lượt tải hỏng. Với lượt hồi phục, ngay cả M tải được ngay cũng có thể hoàn tất trước khi tệp đủ tuổi. Khi đó việc đổi lượt đối chiếu giải quyết phần reset và việc đi tiếp tới dọn, còn tệp nhật ký sát ngưỡng vẫn có thể bị xoá thêm. Đoạn này còn nói mỗi lượt tải được chạy `reset --hard`, trong khi nhánh clone thành công của cả M lẫn T dùng riêng `git clone`. Cần ghi rõ điều kiện của reset khi mô tả hệ quả lên dữ liệu cục bộ.

Điều kiện đóng là M và T giữ cùng tệp sát ngưỡng tuổi ở lượt tải hỏng, theo mốc đối chiếu đã duyệt. **CHỜ ĐIỀU PHỐI ĐO** — đặt tệp nhật ký và biên nhận sát ngưỡng trong hai fixture cô lập, giữ nguồn hỏng suốt cả lượt và so tệp còn lại sau M và T.

### F05 mang sang · P3 · `nghiem-thu-khong-phu-tung-chot` · Nợ #2133

- Fixture đo đối số bằng wrapper giả, một gốc cấu hình và tên phần sót ASCII. Chốt giữ của wrapper thật đã đo bằng ca riêng. Còn thiếu phép đo ghép và đường cấu hình có nhiều gốc.
- Ảnh kho cha kiểm `.git` và sự vắng mặt của `ops`. Ảnh công cụ kiểm `.git`. Còn thiếu ảnh cả cây làm việc và ảnh riêng của đích ở ngoài trước khi fixture khôi phục. Đếm lỗi Git thật cho clone, reset và fetch dùng thông báo lỗi đã chọn. Ca từ chối kho chủ yếu đếm log lịch.
- Còn thiếu phép đo các dạng CR và nối dòng ở F03, mode liên kết ở cả ba tên, lõi vắng trong index nhưng còn tệp trên đĩa, lỗi đọc HEAD/index hay lỗi đọc bản lịch, và dữ liệu cục bộ hoặc biên nhận qua retry ở F07. Ca lịch dạng gitlink kiểm mã thoát và gọi Python. Thông báo cụ thể chưa được xác nhận riêng.
- Chốt timeout của fixture có phép đo cho tiến trình trực tiếp. Khôi phục fixture ném lỗi hoặc hậu duệ giữ pipe chưa được đo. Nhánh không có pwsh đếm 11 chuỗi ở cuối và kiểm riêng giá trị `$Nghi`. CI thiếu pwsh đỏ, và các phép A2 đã có pwsh.
- Lời giải thích về đột biến fetch trong A2 chỉ nên áp cho đường lỗi có mở `FETCH_HEAD` để ghi. Fetch có thể dừng sớm, chẳng hạn khi đọc refspec cấu hình lỗi, trước bước mở đó. T vẫn kiểm mã fetch ở T:63–64. Phần hở thuộc lý do bỏ biến thể ngoài ma trận 39 đã chốt.

**CHỜ ĐIỀU PHỐI ĐO** — nối từng oracle còn thiếu với fixture tương ứng khi xử lý #2133 và phân biệt lỗi fetch trước và sau lúc ghi `FETCH_HEAD`.

### F08 · P3 · `fixture-khong-tuong-thich-windows` · Nợ #2133

Fixture tại `ops/don_rac_test.py:3403–3406` dựng một thư mục có LF trong tên bằng `shutil.copytree`. Thành phần tên này bị Windows từ chối qua API đường dẫn Win32 thông thường. Khi có pwsh, ca đi vào fixture và thao tác chuẩn bị có thể ném `OSError` trước khi chạy đến chốt cần kiểm. Đây là kết luận đọc mã về khả năng chạy fixture. A2 dành cho Linux đã đạt và lượt này có phép miễn đo Windows. Chưa có kết quả đỏ trên Windows để áp vế (4).

Điều kiện đóng là giữ phép đo tên có LF ở hệ thống tệp hỗ trợ nó và có phép đo tương ứng cho việc xử lý stdout nhiều dòng mà Windows chạy được. **CHỜ ĐIỀU PHỐI ĐO** — xác nhận lỗi chuẩn bị fixture và khả năng chạy tới từng chốt còn lại trên Windows khi có lượt đo phù hợp.

## BẢNG LỚP

| `class_slug` | Finding, mức mở | Nguồn và số lần xuất hiện đến ma/3 | Phép đóng |
| --- | --- | --- | --- |
| `kho-muon-doi-tuong-khong-duoc-giu` | F01 đóng | Kế thừa 2, ma/1 là lần 3 | So byte vòng chọn gốc với M và kiểm chốt giữ bằng các ca wrapper thật. |
| `pham-vi-chot-giu-thu-muc` | F02 đóng | Kế thừa 2, ma/1 là lần 3 | So cả hai đường thêm gốc với M. |
| `pham-vi-tham-quyen-xoa` | F03 · P2, F04 đóng | Kế thừa 2, ma/1, ma/2, ma/3 thành 5 | Xác thực stdout và đích trước ghi. Xác thực tên và mode index sau reset đã đạt các ca đối chứng. |
| `nghiem-thu-khong-phu-tung-chot` | F05 · P3 | Kế thừa 2, ma/1, ma/2, ma/3 thành 5 | Đo trực tiếp từng chốt có khoảng hở. |
| `ca-lich-cho-vo-han` | F06 đóng | ma/1 là lần 1 | Đo deadline và thu hồi tiến trình trực tiếp. |
| `thu-lai-lam-mat-du-lieu-cuc-bo` | F07 · P2 | ma/2, ma/3 thành 2 | So tập tệp nhật ký còn lại ở lượt tải hỏng và sửa mô tả nhánh clone/reset. |
| `fixture-khong-tuong-thich-windows` | F08 · P3 | ma/3 là lần 1 | Chạy fixture tương thích với hệ thống tệp Windows. |

Ma/2 có ba lớp mở. Ma/3 đóng F04 nhưng chưa đóng trọn lớp nào trong ba lớp ấy, nên tỷ lệ Q4 là 0/3. Theo ADR-0069 Q4, hai lớp lần thứ năm ở lượt `changes_requested` kích hoạt dừng cứng của packet và quy tắc tách ở Q3. Hai mục sổ ma/2 là căn cứ đối chiếu lượt này.

## BẢNG SĂN

| Hướng | Bằng chứng |
| --- | --- |
| Toàn vẹn và quyền ghi | OID/cha, băm spec và patch, A1 thuận/nghịch, blob B và T. Write set đúng lease, hash `02a602436710b21f0a156a57f00a1c9c44daa203312e4c5021f43dccb1329a0b`. Numstat 3 tệp, 239 dòng thêm, 5 dòng bỏ, trong trần ADR-0053. OID ADR có trên first-parent của `origin/master` cục bộ. |
| Chọn đích trước thao tác ghi | T:60–65 vẫn gọi `git -C` như M. Đối chiếu Gitfile, HEAD hỏng, stdout Unicode và nhiều dòng. Kiểm bước nhận stdout trước Ordinal cho F03, kể cả dấu nối mảng. |
| Chuyển trạng thái retry | So M:54–60 với T:57–71. Ca đo clone và reset hồi phục, fetch hỏng cả ba. Đọc đường rơi vào `finally` cho các lỗi tải và ngưỡng UTC, ghi F07. |
| Cổng HEAD/index | T:72–78 kiểm rc và tên theo mode. Ca kiểm mục thiếu trên đĩa/index và sáu tình huống thư mục hoặc gitlink. Rà mode `120000`, tên đúng và tiền tố. |
| Phạm vi gốc và giữ kho | `cmp` byte của vòng chọn gốc. `r2244a/b/e/g` và ma trận bỏ từng gốc. `r2244h` đạt riêng trên wrapper thật. |
| So bản chép và ưu tiên mã thoát | T:78–83,99–104. Ca đo BOM, CRLF/LF, Unicode, thiếu bản lịch, lỗi wrapper, thiếu biên nhận. Đường lỗi đọc đi qua `catch` trước khi gọi Python. |
| Khoá và hai chế độ chạy | M:16–53,82–85 với T:19–56,105–108. Ca và đối chứng đi qua khoá còn hạn, khoá hỏng, hết hạn, bị thay, không lấy khoá hay thêm `--ap-dung` sai chế độ. |
| Tập ca và phản chứng | AST của từng ca cũ cùng các tuple thực tế từ sổ kiểm. CA 130→131, DOT_BIEN 385→397, TU_KIEM 15→15. 0 mục mất và 0 mục cũ thay đổi. Rà cả nhánh không có pwsh và giới hạn fixture Windows. |
| Đăng ký CI | Tệp CI chỉ thêm hai phụ thuộc ở dòng 971. Gọi `chon_bo` và `lap_lich` trên từng diff đơn tệp trả chạy cho hai script. `docs/x.md` cho đối chứng bỏ qua. |

### Đối chiếu toàn bộ script M và T

| Khối | Kết quả |
| --- | --- |
| M:1–17 → T:1–20 | Thay lời chú thích đầu tệp và bỏ BOM. Thêm tắt `PSNativeCommandUseErrorActionPreference` như L1. Tham số, đọc cấu hình, giờ, tên nhật ký và biên nhận giữ hành vi. |
| M:18–53 → T:21–56 | Cùng cách đọc khoá, proxy Windows, biến môi trường, lọc gốc cấu hình, hạn chờ và ghi khoá trong `-Go`. |
| M:54–61 → T:57–73 | Giữ dạng ba lệnh tải. Thêm hỏi Git directory trước fetch, vòng ba lần, hai lần chờ 60 giây, log từng lần và kiểm rc của HEAD. Sai lệch ở F03 và F07. |
| T:74–83 | Cổng tệp thường trong index và so nội dung bản chép Ordinal sau bỏ CR theo L1. |
| M:62–76 → T:84–98 | Vòng chọn gốc và giá trị `$Kho` cùng byte. Đường wrapper chuyển vào `cong-cu/ops` theo L1. Lõi và các đối số còn lại giữ nguyên, gồm duy nhất nhánh `-Go` thêm `--ap-dung`. |
| M:77–87 → T:99–110 | Giữ pipeline Python, lỗi thiếu biên nhận, catch, trả khoá và biểu thức tuổi tệp. T đổi 0 thành 5 khi lệch, sau khi xử lý mã lỗi và thiếu biên nhận. Vị trí không đổi của đoạn dọn trong `finally` là nguyên nhân khiến lần thử lại đổi mốc tuổi ở F07. |

## BẢNG ĐO

Môi trường Linux x86_64, Git 2.43.0, pwsh 7.4.6, Python 3.13.18 và 3.11.18. `TMPDIR` ở `tmp/` ngoài hai cây review.

| Phép | Nguồn | Kết quả |
| --- | --- | --- |
| `bash a1-r3.sh <cay-kho> <B> <T> <patch>` | Tự chạy, tuyệt đối | rc 0, `A1 DAT 5db317af55d5477f9726df6b3c4ec8609bcdb2f1`. |
| A1 thay T bằng B | Tự chạy | rc 0 theo giao diện script, in `A1 DO` với cây B `43c359bc9dbbff1fbbb4cd10e9036f363bfe164c`. |
| `--mot-ca r2244k_lich_chay_ban_trong_kho` và `--mot-ca l03_ps1_tinh_va_mac_dinh_in` | Tự chạy trên từng Python | 4/4, từng lệnh rc 0. |
| `DON_RAC_CHAY=<script r2> python3 -B ops/don_rac_test.py --mot-ca r2244k_lich_chay_ban_trong_kho` | Tự chạy với test T | rc 3, ca U+00AD thấy lịch r2 rc 0 và đi tiếp. |
| `python3 -B ../do-san/db96.py '^r2244_lich' 'a^' 1 0` | Tự chạy tại T | rc 0, `12 / 12`. |
| `python3 ../ma-tran-r3.py "$PWD"` | Tự chạy tại T | rc 0, 39 dòng OK, `XONG 39`, 0 dòng bắt đầu bằng `***`. |
| Ruff 0.16.9, `python3 -m ruff check --no-cache --select F` | Tự chạy trên hai tệp Python trong write set | rc 0, `All checks passed!`. |
| `git diff --check B T` | Tự chạy | rc 0, không đầu ra. |
| `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` | Tự chạy tại T | rc 0, `113/113`. |
| Các ca `r2244a/b/e/g/h` | Tự chạy tại T | 5/5 rc 0. |
| `chon_bo`, `lap_lich` | Tự gọi hàm hiện có | Hai diff đơn tệp đều chọn bộ, đối chứng tài liệu bỏ qua. |
| Trọn `.claude/dev/ci_dang_ky_test.py` | Điều phối, `do-san/ci_dang_ky.log`, cây bằng T theo bàn giao | rc 0, `2381/2381`, `TỔNG: ĐẠT`. SHA-256 log `c4fa2ab28566e54bd45944e54e673f77c0b833133a54219907d981dfb5f2a4b0`. |
| A3 còn lại và selftest | ADR-0072 | `not_run` ở verdict này. |

## CHỐT WINDOWS

ADR-0060 M3 bước 1 không khớp vì đây là packet mã. Bước 2 khớp vì có `*.ps1`, `.claude/dev/**` và đặc tả cùng lease khai `windows: required`. Phân loại **`required`**, dừng tại bước 2. M3(a) chưa có cặp chạy Windows. M3(b) và M3(c) vì vậy chưa có số liệu để xét. CI Windows, đo máy Windows và full mutant audit có miễn theo kế hoạch ở comment #2100 `8148417511`, dẫn trong spec và lease. Trạng thái của các phép chạy này là `not_run` có miễn. Còn cần neo đúng SHA ở K6 và hồ sơ land theo lease khi có ứng viên được duyệt.

## NGOÀI RANH GIỚI

- Theo M và giới hạn L1, Git có thể đi qua liên kết thư mục, `core.worktree`, `commondir` hoặc các biến tách cây làm việc, index và object khi câu trả lời vẫn đúng `.git`. Phép hỏi chỉ dành cho đường fetch. Script tin byte và loại tệp trên đĩa sau reset. Sparse checkout, thay đổi giữa lượt, hai lượt chồng nhau và khoá hết hạn trong khi tải thuộc giới hạn đã khai.
- Hai thực hành có sẵn ở M đưa vào nợ #2133 là đọc khoá và ghi khoá ở hai bước, cùng quyền dọn mọi tệp trong nhật ký theo mtime ở cả hai chế độ. Sai khác về tệp thực tế bị dọn sớm hơn ở lượt tải hỏng thuộc F07.
- Triển khai bản lịch trên hai máy, thay wrapper cũ và task Windows cũ thuộc phần khác của #2244. Ca gom fixture giữa M và T với cùng wrapper thật, clone bị dừng đột ngột, lỗi I/O khi đọc bản lịch và trường hợp tải chậm quá hạn khoá chưa được đo.

## GHI NHẬN

Executor theo lease là Google Antigravity. Reviewer là OpenAI Codex, họ OpenAI, qua phiên công cụ cục bộ `f79ff4e5`, model GPT-6 theo cấu hình phiên, effort `KHONG_DO_DUOC`. Sandbox `workspace-write`; áp read-only với hai cây review. Kiểm sạch tracked, untracked và ignored trước và sau chỉ cho thấy không có delta quan sát được tại các mốc. Phân quyền theo ADR-0067 và phạm vi lịch theo ADR-0070 D6b/D8. Tác vụ không truy cập mạng, push hay chạy lịch trên máy thật.

Lượt review kết luận `changes_requested` do F03 và F07. F05 và F08 ghi nợ #2133.

Bản ghi `verdict_lop.v1` tại `ma-3.json` và đường dẫn `ket-qua.json` được giao khớp từng byte. `packet_loop.py kiem-verdict ma-3.json --truoc ho-so/p2b-review/verdict_lop/ma-2.json` trả 0. A1 khởi tạo môi trường trống trong script có sẵn, nên scratch của riêng A1 dùng `/tmp` mặc định.
