verdict: changes_requested
reviewed_sha: dbab7cee09cef6c043625f880059118da2a6b2d2
base_sha: ce07bc4bb89c2c0adb5b8fd2faa61aa8ee04cff1
spec_sha256: efc8cf9e6c3c7c73376b30f180e5de4eb9caecca4d503dcd4ec4e21a631b2639

# wp2244-p2i r2 g1 · Review mã ma/2

T có đúng một cha B. Cây T là `8cdf74d65114ba2c1566c8f773b89c783b0d78e6`, đúng bằng B cộng bản vá đã duyệt. Băm bản vá `7a56a86e077936bb6564cb2d203161d612ebf0b07d4d7b1a2d2d39d0191b597f` và băm M `a63fe66358ceb4556d4582aef53909c32e9fa914384c06d5341c0b9a194f4efa` đều khớp. Blob đặc tả ở ref đóng băng và của bản đọc cùng là `2cde97252f6c6b67e04a8024c3a46f252675dd5f`. A1, A2 và L3 đạt. Ba biểu hiện P2 vẫn chặn ở L1 hoặc ở phép tương đương với M.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là verdict ma/1 trên `28195374af5b0cf9af0099653752b9b200298800`. Tự đo `git diff <ma/1> HEAD | cmp - ho-so/r1-sang-r2.diff` trả 0. Ba mục `so-xet-lai-{1,2,3}.yaml` neo ma/1 và đúng ba lớp đã đến lần thứ ba ở lượt đó. Hồ sơ `ho-so/so-tach.yaml` ghi việc chuyển từ `wp2244-p2b` sang packet hiện tại.

| Mã | Nhãn | Bằng chứng |
| --- | --- | --- |
| F01 | **VÁ HỜ** | Tự đối chiếu M:55–60 với T:60–70 và diff r1→r2. Cùng một lần tải dùng cùng lệnh, và reset ghi dở ở lần 2–3 xảy ra cả khi chạy lại M. Ranh giới (1) và mục Hệ quả nay bao gồm đúng ca đó. Log điều phối ghi M1 giữ `a.txt`, M2/M3 và T mất nó, mọi lượt rc 1, cây công cụ ngoài `.git` giống nhau, không gọi Python. Sandbox thiếu capability để lặp phép `chattr +i`. Tự đọc tiếp M:32–41 và T:6–7,36–45 cho thấy mệnh đề tương đương vẫn có phản ví dụ qua nhánh proxy, ghi dưới đây. |
| F02 | **ĐÃ VÁ THẬT** | T:7 đặt preference về false trước cả probe proxy và ba lệnh tải. Ca lịch từ phiên đặt preference true đạt trên Python 3.13 và 3.11, gồm clone/reset hồi phục và fetch hỏng đủ ba lần. Đột biến bỏ dòng đặt lại bị giết. Ma trận báo đúng chốt clone, rc 1 sau đúng một lỗi Git 128 chuyển thành ngoại lệ. Đường Windows chưa chạy native. |
| F03 | **VÁ HỜ** | Hai lượt riêng ca lịch, `10 / 10` và ma trận `XONG 30` xác nhận chốt native mới. Đọc helper và các assert ở T test:3350–3433 vẫn thấy các khoảng hở về đối số, cây, nhật ký, lỗi đọc, khóa và thu hồi tiến trình. Các biểu hiện còn lại được ghi dưới đây ở mức P3. |
| F04 | **ĐÃ VÁ THẬT** | T test:3356–3366 ghi mã nguồn wrapper giả bằng `encoding="utf-8"`; diff r1→r2 khớp. Tự chạy ca lịch trên Linux bằng Python 3.11 với TMPDIR chứa `phiên-tạm-é-中`, rc 0. Cơ chế ghi mã nguồn bằng bảng mã mặc định đã bỏ. Chưa đo Windows dùng bảng mã mặc định khác UTF-8. |

## FINDING

### F05 · P2 · `lich-khong-kiem-loai-tep-boc` · Ranh giới (2), (3)

T:90–96 giao thẳng đường `cong-cu/ops/don_rac_may_boc.py` cho Python. L1.2 nói commit thiếu tệp đó sẽ trả 2 và dừng. Nếu commit lưu một **thư mục** đúng tên đó, ví dụ có một tệp tài liệu được theo dõi bên trong, clone sạch tạo thư mục và Python xử lý nó như điểm vào dạng thư mục. Thiếu `__main__.py` thì lỗi tìm điểm vào, rc 1 thay vì 2. Nếu có `__main__.py`, Python chạy điểm vào đó và lấy mã của nó, rồi lịch áp quy tắc biên nhận và mã lệch. Trường hợp này có cả trên Linux và Windows với Python chuẩn. Cây theo dõi chứa thư mục ngay từ commit, nên giới hạn về tệp sót, sparse checkout và sửa đồng thời không cần thiết để tái hiện.

Đường tệp thường và đường hoàn toàn vắng đã qua A2. T:73 dùng phép kiểm kiểu Leaf cho bản lịch, còn đường wrapper ở T:90 không có chốt tương ứng. Chốt đóng là dùng tệp script có kiểu dự kiến và giữ hợp đồng rc 2, không gọi Python khi đường wrapper vắng hoặc là thư mục. **CHỜ ĐIỀU PHỐI ĐO** — so clone sạch trong ba trạng thái đường wrapper vắng, là tệp và là thư mục, rồi ghi mã thoát và việc gọi Python.

### F06 · P2 · `thu-lai-lam-mat-du-lieu-cuc-bo` · Ranh giới (1), (2), (3)

T:14 chụp mốc theo đồng hồ UTC đầu lượt, T:102 dùng mốc ấy tới cuối. M:84 lấy UTC lúc dọn. Nếu đồng hồ hệ thống lùi 60 giây trong lúc tải và cả hai lần tải đầu đều thành công trong vài giây, một tệp nhật ký có mtime bằng UTC lúc bắt đầu trừ 90 ngày và 10 giây nằm ở hai phía của hai mốc. T xóa tệp, M giữ tệp và phép so dừng sau một lượt M. Cơ chế áp dụng với `-Go` lẫn chạy khô, trên Linux lẫn Windows. Hợp đồng tuyệt đối ở L1.4 và vế (1) vì vậy rộng hơn điều mã bảo đảm. Ca hiện có đo mốc khi thời gian tiến bình thường.

Chốt đóng là xử lý trường hợp mốc UTC lùi hoặc ghi chính xác điều kiện của bất biến để chủ kho duyệt. **CHỜ ĐIỀU PHỐI ĐO** — đối chiếu việc giữ tệp ngay cả khi đồng hồ UTC lùi giữa hai mốc trong môi trường cô lập.

### F01 · P2 · `thu-lai-lam-mat-du-lieu-cuc-bo` · Biểu hiện còn lại ở ranh giới (1), (3)

Câu Hệ quả khẳng định tương đương về dữ liệu trên đĩa. Trên Windows PowerShell 7.4, xét ba lần gọi M độc lập từ phiên bật `PSNativeCommandUseErrorActionPreference`, không có `HTTPS_PROXY` từ môi trường, registry bật một proxy luôn lỗi, còn nguồn Git có đường kết nối trực tiếp. M:4,32–41 dừng ở probe `git ls-remote` khác 0 trong mỗi lượt, trước khi fetch/reset. T:6–7,36–45 đọc mã lỗi probe, bỏ proxy rồi tải trực tiếp. Nếu commit ở nguồn đã xóa một tệp có sửa đổi cục bộ trong `cong-cu`, T:62–63 có thể xóa tệp đó bằng reset, kể cả chạy khô. Nếu đường trực tiếp chỉ hồi phục sau lỗi tải đầu, vòng thử của T vẫn tới reset. Ba lượt M theo comparator vẫn giữ tệp. L1.5 mô tả đúng việc M dừng ở lỗi Git và T xử lý mã thoát, nhưng hệ quả dữ liệu của chính khác biệt đã khai này trái với phép tương đương chung ở vế (1).

Ca gốc reset ghi dở đã được giải thích đúng dưới comparator mới khi cả hai bên thật sự đến cùng các lệnh tải. Hậu quả cùng cơ chế checkout gồm mất tệp bị xóa ở nguồn, mất sửa đổi theo dõi và mất tệp lạ chắn đường. Đã quét cả đường clone, fetch/reset thành công lẫn reset ghi dở, nhánh lỗi từng lần, đường sau tải và dọn tuổi nhật ký. F06 ghi riêng đường mất nhật ký do lựa chọn mốc. **CHỜ ĐIỀU PHỐI ĐO** — trên Windows PowerShell 7.4, so một T với tối đa ba M từ cùng cây sao chép, proxy registry lỗi và tuyến trực tiếp tốt, ghi lần gọi Git, trạng thái tệp cục bộ và mã thoát.

### F03 · P3 · `nghiem-thu-khong-phu-tung-chot` · Các khoảng hở còn lại

- T test:3350–3425 dùng wrapper giả và một gốc cấu hình. Ca kiểm ba đối số đầu, tập gốc, cờ áp dụng, một phần trạng thái khóa và các mã, còn thiếu đối chiếu toàn bộ đối số hoặc dấu vết biên nhận từng nhánh với nhiều gốc và wrapper thật. Ca thiếu wrapper chỉ dựng đường vắng, chưa dựng trường hợp đường là thư mục ở F05.
- T test:3370–3409 mô phỏng nguồn bị giấu và `index.lock`; chỉ đường fetch hỏng có ảnh `.git`. Còn thiếu so toàn cây với M khi reset ghi dở, clone bị ngắt, fetch hỏng trước lúc mở `FETCH_HEAD`, và đường proxy của F01. Phép thử preference true nay có ở cả ba đường lỗi tải. A2 đã khai giới hạn của lập luận về `FETCH_HEAD`.
- T test:3399–3430 đo BOM/CRLF, Unicode, vắng lịch, mốc nhật ký và chờ khóa. Còn thiếu lỗi I/O đọc bản lịch, UTC lùi, hết hạn khóa 75 phút ngay giữa các lần tải và so tập nhật ký của lượt tải hỏng với M.
- T test:3376–3396 phụ thuộc vào cửa sổ ngủ một giây để phục hồi nguồn hay gỡ index lock. `finally` thu hồi trực tiếp pwsh, còn thiếu phép đo hậu duệ giữ pipe và hoàn nguyên khi fixture lỗi. Nhánh cục bộ không có pwsh thực tế so neo `$Nghi = 60` và mười neo khác, tức 11 phép đếm. L2 mô tả mười đoạn. Đối chứng `CI=1` đỏ đúng thông báo thiếu pwsh.
- **CHỜ ĐIỀU PHỐI ĐO** — đo các chốt còn hở trong cùng fixture với bằng chứng trên cây, biên nhận, khóa và tiến trình.

## BẢNG LỚP

| `class_slug` | Finding và mức cao nhất còn mở | Nguồn và số lần đến ma/2 | Chốt đóng |
| --- | --- | --- | --- |
| `thu-lai-lam-mat-du-lieu-cuc-bo` | F01, F06 · P2 | Kế thừa 2, ma/1 và ma/2, tổng 4 | So M/T theo comparator cho đường probe/tải/reset, và đối chiếu mốc dọn khi UTC lùi. Hai biểu hiện cần chốt riêng vì một bên đổi luồng Git trước checkout, một bên đổi tiêu chí chọn nhật ký. |
| `lich-khong-kiem-loai-tep-boc` | F05 · P2 | ma/2, lần 1 | Chỉ gọi wrapper khi đường tải là tệp script phù hợp; đối chứng thiếu và sai kiểu đường. |
| `nghiem-thu-khong-phu-tung-chot` | F03 · P3 | Kế thừa 2, ma/1 và ma/2, tổng 4 | Đối chứng trực tiếp từng đường ghi ở F03 với biên nhận và trạng thái đĩa/tiến trình. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | Đóng F02 | Kế thừa 2, ma/1, tổng 3 | Lỗi từ ba lệnh tải vẫn qua chốt mã thoát khi phiên gọi bật preference. |
| `fixture-khong-tuong-thich-windows` | Đóng F04 | ma/1, tổng 1 | Ghi nguồn wrapper giả bằng UTF-8 tường minh. |

Ba lớp mở, bốn finding mở gồm 0 P0, 0 P1, 3 P2 và 1 P3. Theo ADR-0069 Q4/Q6, hai lớp đến lần thứ tư cần mục sổ mới neo ma/2 trước lượt tiếp. Chưa lớp nào đến lần thứ năm. P3 thuộc nợ #2133 theo đặc tả và cần đóng hoặc được chủ kho miễn neo SHA nếu dùng ở bước merge.

## BẢNG SĂN

| Hướng | Bằng chứng |
| --- | --- |
| Cây, mode và phạm vi | A1 thuận/nghịch, đúng cha, chỉ ba tệp theo lease, mode và blob đúng bảng. Numstat `+1/−1`, `+105/−0`, `+110/−4` theo thứ tự diff. Bộ phân lớp lease tính `sensitive`. Ba tệp, +216 dòng nằm trong cả trần 6/450 và trần dự phòng 3/300 ở ADR-0053. |
| Nguồn Git, chọn kho và retry | M:55–61/T:58–71 giữ ba lệnh và điều kiện có `.git`. T chụp mã từng lệnh, thử lại tối đa ba lần cách 60 giây, bỏ reset khi fetch lỗi và chỉ ghi HEAD sau vòng. Ca chính đo clone/reset hồi phục và fetch hỏng hết lượt. Hồ sơ đối chứng bao phủ reset ghi dở. |
| Môi trường, probe và trạng thái khóa | M:11–54/T:14–58 giữ cấu hình và logic khóa, T thêm mốc tuổi và đặt preference ở T:7. Probe T:42–43 dùng mã thoát, tạo sai khác dữ liệu như F01 trong tình huống nêu. Ma trận kiểm lấy, nhả và giữ khóa của người khác, chờ hạn còn/hỏng và tiếp tục khi hết hạn. |
| So bản chép | T:72–78 dùng đường literal, `ReadAllText`, bỏ CR, so Ordinal. Ca thật đo BOM/LF so với CRLF, lệch Unicode và vắng tệp. Lỗi I/O từ `ReadAllText` rơi vào catch trước Python; chưa đo I/O thật. |
| Gốc clone và tùy chọn xóa | M:62–72/T:79–89 giữ vòng thêm gốc, lọc liên kết và kho con, kho tùy chọn và danh sách giữ. M:74–76/T:91–93 giữ đối số và điều kiện `-Go`. Các biến thể bỏ gốc, bật xóa ở chạy khô và bỏ cờ ở chạy thật đều đỏ. |
| Wrapper, biên nhận và ưu tiên mã | M:73/T:90 chỉ chuyển đường wrapper. M:77–81/T:94–99 giữ gọi Python, mã Python và mã 4 thiếu biên nhận; T thêm mã 5 khi mã còn là 0. Ca qua cả đường biến thể. Chốt kiểu đường wrapper thiếu ở F05. |
| Dọn tuổi và log | M:82–87/T:100–105 có cùng kiểm chủ khóa, nhả khóa, lọc tệp nhật ký, ghi kết thúc và thoát; đổi giờ tham chiếu ở T:14,102. Ca bắt mốc cuối và bỏ dọn. F06 chỉ ra trường hợp UTC lùi. |
| Bảo toàn ca và CI | Đọc B/T và đối chiếu `CA` 130→131, `DOT_BIEN` 385→395, `TU_KIEM` 15→15. Mọi mục cũ giữ giá trị và thứ tự. Ở dòng đăng ký 971, `chon_bo` và `lap_lich` chọn đúng bộ khi chỉ sửa từng script, bỏ qua đối chứng `docs/x.md`. |
| Toàn bộ diff M/T và nền Windows | M:1–10/T:1–13 đổi chú thích, BOM và preference, còn cấu hình đọc như cũ. Các khối tiếp theo và đoạn cuối đã đối chiếu ở các hàng trên. Phần thực thi PowerShell vẫn ASCII, phần ngoài ASCII ở chú thích. Nhánh registry và hệ quả của nó được đọc theo mã. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, pwsh 7.4.6, Python 3.13.18 và 3.11.18. Tự chạy trên T trừ những ngoại lệ được ghi trong bảng.

| Phép | Nguồn và kết quả |
| --- | --- |
| `bash a1-r2.sh <cay-kho tuyệt đối> <B> <T> <patch tuyệt đối>` | `passed`, rc 0, `A1 DAT 8cdf74d65114ba2c1566c8f773b89c783b0d78e6`. |
| A1 thay T bằng B | Đối chứng `passed`, rc 0 theo giao diện script, `A1 DO: T co cay 43c359bc9dbbff1fbbb4cd10e9036f363bfe164c`. |
| `python3 -B ops/don_rac_test.py --mot-ca <ca>` và cùng lệnh với `/usr/bin/python3.11` | 4/4 `passed`, từng lệnh rc 0 cho `r2244k_lich_chay_ban_trong_kho` và `l03_ps1_tinh_va_mac_dinh_in`. |
| `python3 -B ../do-san/db96.py '^r2244_lich' 'a^' 1 0` | `passed`, rc 0, `10 / 10` có hạng `GIET`. |
| `python3 -B ../ma-tran-r2.py "$PWD"` | `passed`, rc 0, 30 dòng OK có tín hiệu đỏ từ chính ca, `XONG 30`, không dòng `***`. |
| `python3 -m ruff check --no-cache --select F ops/don_rac_test.py .claude/dev/ci_dang_ky_test.py` | Ruff 0.17.8, rc 0, `All checks passed!`. |
| `git diff --check HEAD^ HEAD` và `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` | Cả hai rc 0, diff-check đầu ra rỗng, `bien_dich_py311: 113/113`. |
| Write set, classifier lease và L3 | So diff với write set, rc 0, băm `02a602436710b21f0a156a57f00a1c9c44daa203312e4c5021f43dccb1329a0b`. `_kiem_lop_review` đạt. Hai đường dương và đối chứng âm của `chon_bo`/`lap_lich` khớp. |
| Ca lịch với TMPDIR Unicode và với PATH thiếu pwsh | Unicode dưới Python 3.11 rc 0. Thiếu pwsh, CI rỗng rc 0 ở chốt văn bản; CI=1 rc 3, `KHÔNG ĐO ĐƯỢC: CI không có pwsh`. |
| `doi-chung-m-t.sh` | Log điều phối `do-san/doi-chung.log` có `CAY_GIONG`, M1/M2/M3/T cùng rc 1, M.out/T.out đếm 0 lượt Python. SHA-256 log `e4654935c61a0c478df8b9ac7e72a73c7e8e6b4f15c1fbfcf8e9fc8b29cbe6a1`. Chưa tự chạy do thiếu capability `chattr +i`. |
| Trọn `.claude/dev/ci_dang_ky_test.py` | Điều phối chạy trên cây bằng T. `do-san/ci_dang_ky.log` ghi rc 0, `PHẢN CHỨNG: 2381/2381 đỏ đúng`, `TỔNG: ĐẠT`; SHA-256 `c4fa2ab28566e54bd45944e54e673f77c0b833133a54219907d981dfb5f2a4b0`. |
| Trọn bộ dọn rác, `scripts/tl.py --selftest`, CI Linux của PR | `not_run` ở lượt này. A3 thuộc bước sau approve theo ADR-0072. |

## CHỐT WINDOWS

ADR-0060 M3 bước 1 không khớp vì đây là packet mã. Bước 2 khớp do có `*.ps1` và `.claude/dev/**`, đồng thời spec và lease khai `windows: required`. Phân loại **`required`**, dừng ở bước 2. M3(a) chưa có cặp chạy Windows B/T, nên M3(b)/(c) chưa có số liệu. Đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge có miễn cho kế hoạch, ghi `not_run`. Lease yêu cầu neo lại miễn vào SHA của ứng viên được approve. [Nguồn miễn](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511)

## NGOÀI RANH GIỚI

- Gitfile, liên kết `.git`, cấu hình, `GIT_*` và việc Git chọn kho/cây làm việc theo M. Cả việc tin dữ liệu trên đĩa qua sparse checkout, tệp sót, sửa đồng thời và hai lượt chồng nhau đã khai trong L1. Phần giới hạn vốn có thuộc nợ #2133.
- Hỏi rồi ghi khóa là hai thao tác, hạn 75 phút, giữ khóa qua các lần thử và không đọc lại `KHOA.txt`, proxy hay gốc là các giới hạn đã khai. Phản ví dụ F01 dùng chính nhánh lỗi probe của M ngay từ đầu mỗi lượt, không cần khóa hoặc cấu hình đĩa thay đổi giữa các lượt.
- Tác động riêng do thay phiên bản wrapper và việc triển khai lịch lên máy thuộc các phần khác của #2244. Phạm vi ADR-0070 D6b/D8 và thẩm quyền E4 của ADR-0067 đã đối chiếu với đặc tả và lease.

## GHI NHẬN

Reviewer OpenAI Codex, GPT-6, thực thi cục bộ, transport `machine/local`. Executor Google Antigravity theo lease. ADR-0053 đối chiếu được OID land, cha và first-parent của ref sẵn có; ref không được fetch trong lượt offline. Phạm vi thực thi là `workspace-write` với hai checkout dùng chỉ đọc. Snapshot đầu/cuối cho từng checkout khớp HEAD/tree, trạng thái tracked/untracked/ignored, index, diff và băm nội dung hiện vật. So sánh hai mốc chỉ xác nhận không có delta quan sát được tại hai mốc đó. Phép đo dùng TMPDIR dưới sandbox, riêng A1 có sẵn gọi `env -i` nên scratch của A1 nằm dưới `/tmp`. Bằng chứng Windows, đồng hồ lùi và loại đường wrapper ở các finding dựa trên đọc mã cho đến khi có phép đo nêu trên.

Kết luận `changes_requested` neo đúng T. Các finding chặn là F01, F05 và F06.

`python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-2.json --truoc ho-so/p2i-review/verdict_lop/ma-1.json` trả 0 và in `kiem-verdict HỢP LỆ`. Bản `ma-2.json` và `ket-qua.json` khớp từng byte.
