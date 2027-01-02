verdict: changes_requested
reviewed_sha: 2aa17021a4d5892a34d75c4552e9300971965054
base_sha: ce07bc4bb89c2c0adb5b8fd2faa61aa8ee04cff1
spec_sha256: f3196a1cee5327fb025afebd86c68d37249b2f5865e5241e1499e795cb842970

# wp2244-p2b r2 g1 · Review mã ma/2

T đúng bằng B cộng bản vá đã duyệt. A1, A2 và phép kiểm chọn bộ CI đều đạt. Còn một P1 và hai P2 trong mã lịch, cùng một P3 về độ phủ ca kiểm.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `ho-so/p2b-review/ma-1/VERDICT.md` và biên nhận `ma-1.json`, tại `285350d6f0489436307793986e024f686fdeb84c`. Đã đọc `ho-so/r1-sang-r2.diff` và cả bốn mục sổ xét lại neo `ma/1`, lần xuất hiện thứ ba của bốn lớp kế thừa.

| ID | Nhãn PROTOCOL §8 | Bằng chứng tự kiểm trên r2 |
| --- | --- | --- |
| F01 | **ĐÃ VÁ THẬT** | `cmp` cho vòng chọn gốc M:62–70 và T:83–91 rc 0. Sha256 của mỗi đoạn, gồm cả dòng gán `$Kho` liền sau, là `bc9e5d2882096cf090de677fee952cce14527b7a147b5ec69fe15d4f74dc61ae`. Ca lịch xanh trên hai Python, truyền gốc cha, gốc thường và gốc phần sót. `bo_goc_phan_sot` đỏ ở tập gốc. Các ca wrapper thật `r2244a/b/e/g` đạt riêng ở chốt giữ nguồn chung, báo kho hỏng và giữ phần sót. Cùng wrapper và cùng gốc thì r2 loại được cơ chế mất thông tin ở bước gọi. Lượt xoá thật ghép M/T với wrapper thật chưa dựng lại. **CHỜ ĐIỀU PHỐI ĐO** — nếu cần biên nhận ghép, so alternate, Gitfile và chốt kho hỏng qua cùng lượt `-Go`. |
| F02 | **ĐÃ VÁ THẬT** | Cùng phép `cmp` bao gồm cả đường thêm trực tiếp gốc cấu hình lẫn đường tìm con. Vòng lịch hết phép so tiền tố phần sót. Ca `r2244k` và đối chứng `bo_goc_phan_sot` kiểm phần sót ASCII trên hệ thống tệp thật. Tên Unicode và cấu hình khai cả cha lẫn con theo đúng vòng M đã được đối chiếu tại mã. |
| F03 | **VÁ SINH LỖI MỚI** | T:61–64 gọi Git bằng `-C` như M. Probe chỉ đọc với `GIT_WORK_TREE` cho dạng M/T trả cây B, dạng r1 ép `--work-tree .` trả cây T. Ca lịch xanh với `.git` hỏng và Gitfile thông thường, đối chứng bỏ phép hỏi đỏ. Chốt mới dùng `-cne`, chấp nhận tên khác ký tự trong probe PowerShell và có đường nhận đầu ra nhiều dòng. |
| F04 | **VÁ HỜ** | Ca lịch xanh trên hai Python với ba thư mục thường mang tên tệp. Các đối chứng tiền tố ở cả ba tên và bỏ kiểm từng tên Python đều đỏ. T:75 chặn mã lỗi đọc index. Danh sách chỉ chứa tên nên vẫn nhận mục gitlink mode `160000`. |
| F05 | **VÁ HỜ** | Ca lịch xanh trên hai Python. T:3402–3408 so ảnh `.git` ở cả ba lỗi, chỉ cho `FETCH_HEAD` đổi khi fetch hỏng. Ma trận tự đo bắt ba biến thể ghi kho cha, làm bẩn kho cha khi lỗi và ghi metadata kho ngoài. Các khoảng hở khác của fixture còn ở F05. |
| F06 | **ĐÃ VÁ THẬT** | T:3380–3393 đặt deadline monotonic cho vòng chờ, đưa khôi phục fixture và `communicate(timeout=40)` vào `try/finally` có `kill/wait`. Biến thể `khoa_het_han_van_doi` tự đo trả rc 3 từ thông báo hết thời gian bên trong ca, trước timeout của harness. Đã đo đường chờ và thu hồi pwsh trực tiếp. Lỗi khôi phục và tiến trình hậu duệ chưa có phép đo. |

## FINDING

### F07 · P1 · `thu-lai-lam-mat-du-lieu-cuc-bo` · Ranh giới (1)

**Lần thử lại có thể ghi đè dữ liệu cục bộ ngay trong lượt chạy khô.** Giả sử `cong-cu` là clone bình thường, một tệp đang được theo dõi có thay đổi chưa commit, và lần fetch đầu hỏng do mất kết nối tạm thời. M:56–60 thoát ngay, giữ nguyên byte của tệp. Khi kết nối hồi phục trước lần hai, T:59–70 fetch thành công rồi chạy `git reset --hard FETCH_HEAD` trước kiểm index, trước Python và độc lập với `-Go`. Thay đổi cục bộ bị ghi đè. Một tệp chưa theo dõi cũng mất nếu nó chắn đường cần ghi của commit tải về. Cùng đường mất dữ liệu xuất hiện khi fetch đầu thành công nhưng reset đầu thất bại trước khi ghi vì `index.lock`, rồi khoá được nhả trong lúc chờ. Ca A2 tự đo reset hỏng hai lần rồi thành công trên cây công cụ sạch.

Nếu chạy `-Go`, clone/fetch/reset hồi phục còn cho lịch đi tiếp tới lượt dọn mà M đã bỏ qua. Thời điểm dọn nhật ký ở T:106 có thể qua ngưỡng 90 ngày của một tệp so với lượt M bắt đầu cùng lúc, kể cả khi cả ba lần tải của T hỏng. L1 đã khai retry. Ranh giới (1) vẫn áp cho dữ liệu thực sự bị mất thêm. Hệ quả được suy từ lệnh và thứ tự gọi. Đường `reset --hard` và `Remove-Item` áp dụng cho cả Linux và Windows.

Cần giữ điều kiện bảo toàn dữ liệu ở bước chuyển từ lỗi tải sang lần ghi tiếp theo. **CHỜ ĐIỀU PHỐI ĐO** — so byte tệp đã sửa và tệp chưa theo dõi chắn đường trên hai clone cô lập khi lần đầu hỏng rồi nguồn hoặc khoá hồi phục, và so tệp nhật ký sát ngưỡng tuổi.

### F03 mang sang · P2 · `pham-vi-tham-quyen-xoa` · Ranh giới (2), (3)

**Phép hỏi kho dùng so sánh PowerShell theo văn hoá cho điều kiện đúng từng ký tự.** T:61–64 cho phép fetch/reset khi `$Kg -cne '.git'` sai. Trên pwsh 7.4.6, chuỗi `.gi<U+00AD>t` so bằng `.git` với `-ceq`, còn Ordinal trả `False`. Git directory riêng mang tên chứa ký tự bị bỏ qua khi so văn hoá có thể qua phép hỏi dù Git báo đường khác `.git`.

Chốt cũng không buộc stdout có đúng một dòng. Probe native in dòng `.git` rồi dòng rỗng cho mảng hai phần tử. `-cne` lọc còn chuỗi rỗng và biểu thức đổi sang bool thành `False`. Tên chứa LF là trường hợp phải xét trên Linux. Mã chạy trên Windows dùng cùng toán tử phi Ordinal. Kết quả với runtime Windows chưa đo.

M vốn đi theo kho do Git chọn. Sai khác ở đây là điều kiện trước khi ghi của L1. Cần xác nhận đúng một giá trị và khớp Ordinal. **CHỜ ĐIỀU PHỐI ĐO** — đo rc và ảnh kho trước/sau khi Git thật trả đường có ký tự Unicode bị so bỏ qua, rồi lặp với tên có LF trên Linux.

### F04 mang sang · P2 · `pham-vi-tham-quyen-xoa` · Ranh giới (2), (3)

**Tên chính xác trong index vẫn có thể là thư mục submodule.** T:75–81 dùng `git ls-files` không lấy mode. Một gitlink mode `160000` xuất hiện với đúng tên đang hỏi. Gitlink ở `ops/don_rac_may_boc.py` hoặc `ops/don_rac.py` qua cổng và T gọi Python, trái yêu cầu rc 1 trước Python. Gitlink ở `ops/don_rac_chay_may.ps1` đi vào `ReadAllText` và lỗi rc 1, trong khi thư mục trùng tên phải được coi như thiếu bản lịch, cảnh báo và tiếp tục. Cùng lỗi ở cả ba tên. Ca `r2244k` tạo thư mục thường có `__main__.py` bên dưới nên đã đo loại thư mục thứ nhất. Wrapper tại `ops/don_rac_may_boc.py:217–220` và ca `r2244h` cũng phân biệt gitlink bằng mode `160000`. Ca `r2244h` tự chạy rc 0.

Cần xét mode gitlink ngay trong cổng đọc index. Điều này nằm trước giới hạn đã khai về tin byte và kiểu tệp trên đĩa. Hệ quả được suy từ lệnh Git và nhánh xử lý mã thoát trên cả hai nền tảng. **CHỜ ĐIỀU PHỐI ĐO** — thay lần lượt cả ba tên bằng gitlink đã commit rồi đo số lần gọi Python, cảnh báo và mã thoát.

### F05 mang sang · P3 · `nghiem-thu-khong-phu-tung-chot` · Nợ #2133

Ảnh metadata công cụ đã được so ở cả ba đường tải hỏng và đã có ca cho ba thư mục thường. Phần còn lại ở T:3340–3441 gồm các điểm sau.

- Fixture kiểm tập gốc qua wrapper giả, với một gốc cấu hình và tên phần sót ASCII. Các ca wrapper thật chạy riêng. Tình huống ghép được ghi ở F01.
- Ảnh cha chỉ gồm `.git` và phép thử `ops` có xuất hiện. Ảnh công cụ chụp `.git` nên có thể bỏ sót thay đổi ở cây làm việc. Chỉ lỗi fetch đếm lỗi Git thật, hai lỗi còn lại đếm lần thử qua log lịch.
- Fixture còn thiếu cây làm việc và metadata tách biệt, phản chứng Ordinal và gitlink, lõi thiếu trong index nhưng còn bản trên đĩa, lỗi truy vấn index, lỗi đọc bản lịch và byte cục bộ sau retry. Chưa kiểm lỗi khôi phục fixture và hậu duệ của pwsh.
- Nhánh thiếu pwsh kiểm mười đoạn cuối và chốt riêng `$Nghi = 60` ở đầu. Khi `CI` có giá trị thì thiếu pwsh làm ca đỏ. A2 đã chạy có pwsh.

Các phép A1/A2 yêu cầu đều xanh. Các khoảng hở của ca giữ mức P3 theo ranh giới (4). **CHỜ ĐIỀU PHỐI ĐO** — nối đối chứng tới từng thuộc tính còn thiếu khi xử lý #2133.

## BẢNG LỚP

| Lớp | Finding, mức mở | Nguồn và số lần xuất hiện tới ma/2 | Cách đóng lớp |
| --- | --- | --- | --- |
| `kho-muon-doi-tuong-khong-duoc-giu` | F01 đóng | Kế thừa 2, ma/1 thành 3 | Giữ vòng chọn gốc của M. Ca wrapper thật đạt ở các chốt tương ứng. |
| `pham-vi-chot-giu-thu-muc` | F02 đóng | Kế thừa 2, ma/1 thành 3 | Đối chiếu từng byte cả hai đường thêm gốc. |
| `pham-vi-tham-quyen-xoa` | F03, F04 · P2 | Kế thừa 2, ma/1 và ma/2 thành 4 | Xác thực kết quả Git bằng điều kiện chính xác. Kiểm vị trí trước ghi và kiểm tên/mode index sau reset. Phân biệt kho bị từ chối và đo cả ba mode gitlink. |
| `nghiem-thu-khong-phu-tung-chot` | F05 · P3 | Kế thừa 2, ma/1 và ma/2 thành 4 | Bổ sung oracle trực tiếp cho các hành vi còn thiếu ở F05. |
| `ca-lich-cho-vo-han` | F06 đóng | ma/1 là 1 | Hạn và khối dọn bảo vệ hai đường chờ, có đối chứng ma trận. |
| `thu-lai-lam-mat-du-lieu-cuc-bo` | F07 · P1 | ma/2 là 1 | Đối chiếu M/T qua lỗi tải hồi phục, kiểm byte cục bộ trước/sau reset cùng các đường dọn phát sinh. |

Ba trong năm lớp từ ma/1 đã đóng. Ma/2 có ba lớp và bốn finding mở. Theo ADR-0069 Q4/Q6, hai lớp xuất hiện lần thứ tư cần mục sổ mới neo `ma/2` trước lượt kế tiếp. Bốn mục sổ `ho-so/so-xet-lai-1.yaml` đến `-4.yaml` chỉ neo lượt trước.

## BẢNG SĂN

| Hướng | Bằng chứng |
| --- | --- |
| Toàn vẹn cây và quyền ghi | OID T có đúng một cha B. Băm đặc tả, bản vá, M, ba blob T và write set khớp. A1 dựng cây T từ patch và phân biệt B. |
| Đích Git trước ghi | So M:56–60 với T:59–65. Probe cây làm việc riêng, đối chứng kho cha và Gitfile, probe PowerShell về phép so văn hoá và đầu ra nhiều dòng. F03. |
| Hồi phục và phạm vi thay đổi | A2 cho clone/reset hỏng hai lần rồi chạy được. Rà thao tác ghi của lần sau, gồm `reset --hard` trước `-Go` và dọn log theo giờ kết thúc. F07. |
| Tên và kiểu mục index | T:75 kiểm rc và yêu cầu đúng tên. A2 đi qua ba thư mục thường. Đối chiếu mode gitlink với fixture và wrapper thật. F04. |
| Đối số quét và các chốt giữ | `cmp` vòng chọn gốc, truy `--goc-clone` đến `nguon_chung` và `may.phan_sot`. Ma trận bắt bỏ gốc phần sót và gốc thường. |
| Bản chép và thứ tự mã thoát | T:77–82,100–102. Ca thật đo BOM/LF/CRLF, Unicode tổ hợp, bản vắng trong index, lỗi wrapper và thiếu biên nhận. Đường lỗi đọc ở `catch` được rà tại mã. |
| Khoá, biên nhận và tuổi nhật ký | So M:18–53,77–86 với T:19–56,98–109. Ca đo khoá còn hạn, hạn hỏng, đã hết hạn, khoá bị ghi đè, `-Go` và biên nhận. Tác động thời gian của retry ở F07. |
| Tập kiểm và chọn bộ CI | So CA, DOT_BIEN, TU_KIEM. Ma trận 35 và 11 đột biến xác nhận các chốt đã chọn. Probe hai hàm chọn/lập lịch trên diff từng script cùng một đối chứng. F05 ghi phần hở. |

### Đối chiếu từng khối của M với T

- Đầu tệp bỏ BOM của M, đổi chú thích và thêm `$PSNativeCommandUseErrorActionPreference = $false`. Ký tự ngoài ASCII nằm ở chú thích. Các khối cấu hình, proxy, biến môi trường và khoá giữ nguyên logic.
- Khối tải giữ dạng lệnh clone, fetch, reset. T thêm phép hỏi Git directory, tối đa ba lần thử, 60 giây giữa hai lần, log theo lần và kiểm mã HEAD/index. Các điểm sai khác L1 ở F03, F04 và hệ quả thử lại ở F07.
- Khối so bản lịch dùng `ReadAllText`, bỏ CR và so Ordinal theo L1. Vòng chọn gốc cùng byte với M. Wrapper đổi từ tệp cạnh lịch sang tệp dưới `cong-cu/ops`. Lõi, đường dẫn giữ/biên nhận và các đối số khác giữ nguyên.
- Luồng sau Python giữ ưu tiên thiếu biên nhận và mã lỗi wrapper, rồi đổi 0 thành 5 nếu bản lịch lệch. `catch/finally` giữ công thức nhả khoá và dọn log. Thời điểm kết thúc có thể đổi do retry.

## BẢNG ĐO

Linux, Git 2.43.0, PowerShell 7.4.6, Python 3.13.18 và 3.11.18. A2 chạy tại `cay-kho` với `pwsh/bin` trên PATH. Tệp tạm thuộc `tmp/` ngoài hai checkout đối với các ca A2.

| Phép kiểm | Kết quả | Trạng thái |
| --- | --- | --- |
| OID và băm | `git rev-list --parents -n1 HEAD` cho đúng T và một cha B. HEAD ở `cay-B` đúng B. Băm tại đầu verdict khớp lease và blob `1c98fb51e9e9e4d6ddc0f74159d86fe95ce17168` tại commit đặc tả `53c3d66ea8bd067c28043f549f0c6a067ebfa88c`. Băm vá `2ae555937c7b272a0aeddc2ae64a8b685ae6c2814acbc5b36fd90d446f3d0a20`, M `a63fe66358ceb4556d4582aef53909c32e9fa914384c06d5341c0b9a194f4efa`. | passed |
| A1 dương | `bash a1-r2.sh <cay-kho tuyệt đối> B T <noi-dung-r2.patch tuyệt đối>` rc 0, `A1 DAT 09ec01c1559f794f59658d066136072760d02ea7`. | passed |
| A1 âm | Thay T bằng B. Rc 0 theo hợp đồng đầu ra, `A1 DO` với cây B `43c359bc9dbbff1fbbb4cd10e9036f363bfe164c`. Cả hai đầu ra khớp log giao. | passed |
| A2 ca đích | `python3 -B ops/don_rac_test.py --mot-ca <ca>` và lệnh tương ứng trên `/usr/bin/python3.11`. Hai ca `r2244k_lich_chay_ban_trong_kho` và `l03_ps1_tinh_va_mac_dinh_in` đều rc 0 trên mỗi Python. | passed |
| A2 đột biến | `python3 -B ../do-san/db96.py '^r2244_lich' 'a^' 1 0` rc 0, `11 / 11` theo hạng `GIET`, không có `XAU`. | passed |
| A2 ma trận | `python3 ../ma-tran-r2.py "$PWD"` rc 0, 35 dòng `OK` rc 3, `XONG 35`, 0 dòng bắt đầu `***`. | passed |
| Ruff F | `python3 -m ruff check --no-cache --select F ops/don_rac_test.py`, Ruff 0.17.8, rc 0, `All checks passed!`. | passed |
| Diff và biên dịch | `git diff --check HEAD^ HEAD` rc 0. `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py` rc 0, `bien_dich_py311: 113/113`. | passed |
| Write set và trần | `git diff --numstat HEAD^ HEAD` chỉ có `.claude/dev/ci_dang_ky_test.py` +1/−1, `ops/don_rac_chay_may.ps1` +109/−0, `ops/don_rac_test.py` +121/−4. Băm tập chuẩn hoá `02a602436710b21f0a156a57f00a1c9c44daa203312e4c5021f43dccb1329a0b` khớp lease. Blob và mode khớp đặc tả. ADR-0053 có neo first-parent của master cục bộ. Kết quả 3/6 tệp và 231/450 dòng thêm. | passed |
| Bảng CA, DOT_BIEN, TU_KIEM | Nạp module B/T riêng bằng Python `-B` và so từng phần tử theo thứ tự. CA 130 → 131, thêm đúng `r2244k`. DOT_BIEN 385 → 396, thêm đúng 11 tuple `r2244_lich_*`. TU_KIEM 15 → 15 y nguyên. | passed |
| L3 đăng ký CI | `loi_phu_thuoc()` trả `[]`. `chon_bo` và `lap_lich` đều chọn bộ `ops/don_rac_test.py` khi diff chỉ sửa script bọc hoặc script lịch. Đối chứng chỉ sửa `ops/doc_snapshot.py` bỏ qua bộ. | passed |
| Chốt wrapper | Chạy riêng `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244e_sao_luu_va_go`, `r2244g_xem_ben_trong_dung_pham_vi_go`, `r2244h_khong_mat_phan_sua_bi_che`, cả năm rc 0. | passed |
| CI registry trọn bộ | `do-san/ci_dang_ky.log` do điều phối giao trên cây xác nhận bằng T, rc 0, `PHẢN CHỨNG: 2381/2381 đỏ đúng`, `TỔNG: ĐẠT`. | passed theo log giao |
| A3 còn lại | Trọn `ops/don_rac_test.py`, `scripts/tl.py --selftest` và CI PR Linux hoãn tới sau approve theo ADR-0072. | not_run |
| Windows và full mutant audit | Theo chốt miễn bên dưới. | owner_waived, not_run |

## CHỐT WINDOWS

M3 bước 1 không khớp vì đây là packet mã. Dừng ở bước 2 với **`required`**. Diff thêm `.ps1`, sửa `.claude/dev/**`, và đặc tả cùng lease khai `windows: required`. Chưa có kết quả cặp nền/ứng viên trên Windows hoặc CI Windows để xét M3(a)–(c). Rà mã bao gồm đường dẫn Windows, Git, PowerShell và I/O. Probe chạy trên Linux.

Chủ kho miễn đo Windows tại máy, CI Windows, `full_mutant_audit` và CI hậu merge cho kế hoạch theo Issue #2100, comment 8148417511 được đặc tả và lease dẫn chiếu. Các phép đó có trạng thái `owner_waived`, `not_run`. Neo K6 thuộc mốc ứng viên đã được approve.

## NGOÀI RANH GIỚI

- L1 khai vị trí Git dẫn tới khi chuỗi trả về đúng `.git`, gồm liên kết của `cong-cu`/`.git`, `core.worktree`, `commondir` và các biến Git được liệt kê. L1 cũng khai tin nội dung cây làm việc, gồm sparse checkout và sửa đồng thời. F03 xét trường hợp chuỗi khác đúng `.git`. F04 xét thông tin trong index ổn định.
- Hạn chế sẵn ở M gồm khoảng cách hỏi–ghi khoá, danh tính khoá cố định, hạn 75 phút, kiểm biên nhận theo tên, đọc cấu hình trước `try`, xử lý HKCU khi không có proxy môi trường và công thức dọn tệp nhật ký quá 90 ngày. F07 xét phần thời gian tăng do retry. Nợ nền thuộc #2133.
- Khác biệt do phiên bản wrapper trên máy khác bản trong kho thuộc các packet trước. Công cụ lõi, wrapper, launcher Windows cũ và việc đổi Scheduled Task thuộc phần việc khác của kế hoạch.
- Chưa chạy mô hình clone bị dừng đột ngột, lỗi I/O khi đọc bản lịch đang có đúng tên trong index, hoặc khoá quá 75 phút do tải chậm. **CHỜ ĐIỀU PHỐI ĐO** — đo ba trạng thái đó nếu cần bằng chứng cho phần chuyển lịch.
- ADR-0070 D6b/D8 xác định phạm vi lịch dọn dự phòng. Đặc tả khai E4 theo ADR-0067. Việc thay lịch và phê duyệt merge neo SHA thuộc thẩm quyền chủ kho.

## GHI NHẬN

Reviewer Codex, họ OpenAI, chạy tại máy trong sandbox workspace-write với nhiệm vụ chỉ đọc hai checkout. Ảnh đầu và cuối gồm HEAD/tree, trạng thái tracked/untracked/ignored, diff/index và băm tệp. Các phép PowerShell và Git chỉ đọc dùng để kiểm ngữ nghĩa hoặc chạy trên fixture cô lập có sẵn. Không gọi mạng hoặc GitHub, không push. Phần A1 tự xoá biến môi trường bằng `env -i` rồi dùng `mktemp` hệ thống. Cả hai bản sao dùng chung object store và đặt ngoài hai checkout.

Hai snapshot khớp trên cả `cay-kho` và `cay-B` với `cmp` rc 0, gồm băm index và các tệp trong cây. Quan sát này giới hạn ở hai thời điểm chụp. Thư mục `tmp/` chiếm khoảng 316 KiB ở cuối lượt.

`kiem-verdict ma-2.json` trả rc 12 vì công cụ yêu cầu tiền nhiệm ở lượt 2. Thêm `--truoc ho-so/p2b-review/verdict_lop/ma-1.json` cho rc 0 và `kiem-verdict HỢP LỆ: wp2244-p2b ma-2 ket_luan=changes_requested`. `cmp` xác nhận hai bản JSON giống từng byte.

KET_LUAN: changes_requested
