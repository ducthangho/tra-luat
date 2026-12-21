# #1813 r1/g1 · Bằng chứng Windows và Linux

Bất biến B `deda408bd3a2056063ca2eacb62d7a9d11852971`, tiếp quản T0 `16083133e28994987b0b1c70b96fc0744bfb3700`, T `d3b17797fe53044ea2363dec975d209c6c8a64bf` tree `51d37ee6e1f325dc69f266da47cfaf8495ef275f`. [Đặc tả](https://github.com/ducthangho/tra-luat/blob/d25d31cc4ed8f79c365d5c47da4a0365aef998bd/ops/specs/wp1813-r1.md) SHA-256 `97d50eac966a551c1e98dead7e8f9ed72e76bb674090e166f109529819e8f78b`. [E2](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7905309568) · [lease](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7905502255) · [ma/1](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7906094646) · [ma/2](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7906563201). Hai tệp, +510/−43. Không đổi kết quả #1803 t62 F 18/20, không ma/6.

## A1, A2, A3, A6, A7

Máy DESKTOP-T9R33P2 qua Desktop Commander, thư mục phiên riêng C:\tl-win\wp1813g1ma2, checkout ở F:\tl-win\wp1813g1ma2. Kiểm tra bộ đo r7e theo MANIFEST.sha256. Đo dưới khóa có nhịp tim và ghi sổ. Reviewer chạy tách biệt trước nghiệm thu. Không gọi AI trong phép đo. Đọc [sổ lệnh](out/run.jsonl) và [sổ đo](out/measure.csv). Mỗi lượt chạy riêng qua Python -B -u với --lap-ca ID --lan 1 --nhat-ky. capture.txt giữ run.json trước khi San dọn. H dùng runner.build_env và venv r7e, F dùng Python hệ thống 3.12.10 và PATH đầy đủ.

| Ca | H | F |
|---|---|---|
| r1252 | 20/20 qua | 20/20 qua |
| t62 | 20/20 qua, rc launcher 124 | 20/20 qua, rc launcher 124 |
| r927 | 20/20 skip đúng nhánh sau effort | 20/20 skip đúng nhánh sau effort |

120 nhật ký, 120 run.json. Đã đối chiếu SHA-256 của stdout, stderr, nhật ký và từng run.json với sổ. Không thay lượt đỏ. Kiểm cả job và cờ xử lý trọn cây trên t62. r927 giữ xhigh và kiểm đúng nguyên văn lý do skip. 4 ca đối chứng qua. 16 lượt đột biến đều trả 1 với TinHieuChotCa của đúng ca đích, bao gồm đổi effort H/F, bỏ gán job H/F, gỡ cfg H gây spawn=DO, xóa snapshot, bỏ kiểm cạnh mới, khóa mẹ và khóa trên handle. Timing có 3 between trả 124, 3 held trả 124, 3 masked trả 125, không còn cháu. Đối chứng không thay nghiệm thu. Antigravity ma/2 đã đóng các finding trên phân tích tĩnh, không tự duyệt M3.

## A4, A5 và M3

Phân loại required bước 2. Đủ nhánh B rồi T trong cùng lệnh cho mỗi cặp. Không áp dụng ngoại lệ #1748. Không dùng rc của trình điều phối hay dòng XONG thay số ID. [B từng ID](B-ids.json) · [T từng ID](T-ids.json) · [B nhật ký](retry/full-B.journal) · [T nhật ký](retry/full-T.journal).

| Lệnh và mốc | Thời lượng (s) | Ghi nhận / tổng ID | Qua | Bỏ qua | Đỏ | rc |
|---|---:|---:|---:|---:|---:|---:|
| python -B -u measure.py · B | 1187,90 | 482/482 | 371 | 111 | 0 | 0 |
| Cùng lệnh · T | 774,40 | 259/487 | 234 | 23 | 2 | 1 |
| python -B -u pair.py · B | 1241,33 | 482/482 | 371 | 111 | 0 | 0 |
| Cùng lệnh · T | 1204,28 | 487/487 | 373 | 113 | 1 | 1 |

Cặp đầu thiếu 228 ID trên T. [Nhật ký gốc](out/full-T.journal) ghi WinError 1455 ở r1757_cach_ly và MemoryError ở r1757_neo_va_bo_chan. Ổ C còn khoảng 200 MB sau lượt. Chạy lại trọn cặp với TEMP, TMP, TMPDIR trỏ thư mục riêng ổ F cho cả B và T. Không thay mã, cấu hình máy hoặc harness.

Cặp sau đủ ID theo tập @ca của từng SHA. T có thêm 5 ID, cả 5 qua. Tập đỏ T không nằm trong tập đỏ B. r1122_kenh_loi_phai_thuoc_luot_ngoai qua trên B và đỏ trên T ở tổ hợp 4, runner không có kết quả kênh, rc=1. Không có bằng chứng đủ để quy cho thiếu bộ nhớ. Hai ca r347_dot_bien_bo_duong_lui_310_lam_ca_dich_DO và r348_goi_chi_co_CLI_khong_duoc_bao_dong_gia chuyển từ qua sang bỏ qua do không dựng được venv/pip. Không tính skip là qua. Phân tích tĩnh lời gọi _bin_python_gia trực tiếp hoặc gián tiếp trong cùng module cho B 18 qua và 3 skip, T 19 qua và 3 skip. Giới hạn là không bắt lời gọi động. Không chấp nhận thay chủ kho ca đỏ thuộc write set. Không miễn cổng.

## Linux, tích hợp và giới hạn

Clone độc lập dưới /var/tmp. python -B -u scripts/tl.py --selftest 1792/1792 rc=0 ở T. git diff --check B T rc=0. Cây tích hợp thử với master 30866b0807c382ffc6df4141e51f3938b1680bb0 là a13feb6af96942813c66987f63d620ca59f4feaa, không xung đột văn bản, selftest 1792/1792 rc=0. Không thay T, không miễn kiểm tra drift.

Bộ launcher cục bộ với bản sao trình thông dịch giữ thư viện chuẩn cho B 478 qua, 2 skip, 2 đỏ trên 482 và T 483 qua, 2 skip, 2 đỏ trên 487, rc=1 cả hai. Ca t53 thiếu Claude CLI, r927 đỏ phép kiểm sandbox Linux. Nhóm _bin_python_gia là 20 qua 1 đỏ ở B và 21 qua 1 đỏ ở T. Xem linux/summary.txt. Các phép chạy trước có lỗi môi trường gồm thư mục cha có .git, quyền chmod khi tạo hardlink sang Python và thiếu thư viện chuẩn trong bản sao venv. Lưu bảng tóm tắt các phép đó riêng. Kết quả cục bộ không thay Ubuntu CI, full_mutant_audit hoặc review connector.

Các script lưu để đối chiếu, phụ thuộc đường dẫn phiên và SHA cụ thể. Kiểm toàn vẹn bằng sha256sum -c SHA256SUMS. Lệnh đối chiếu validate.py cần clone có B và T. Ma/2 đã niêm phong riêng trên 963bd3b441f625e437265e4b87f346b999847d6a.

### Các lần đo Linux gặp lỗi môi trường

- Bộ venv với hardlink trên trình thông dịch thuộc người dùng khác gặp EPERM. B và T cùng có 23 ca đỏ và 4 skip, xem linux/venv-hardlink.txt.
- venv --copies có CLI giả không tìm được thư viện chuẩn, ca r20261107 báo rc=1. Bộ này có 19 đỏ B và 20 đỏ T, thêm r927_lay_mau_that_thay_sandbox_sau_exec_va_khong_doc_environ trên T. Xem linux/venv-copies.txt. Ca này qua trên cả hai bên khi dùng bản sao Python với thư viện chuẩn. Chưa suy nguyên nhân riêng của lần lỗi lấy mẫu. Giữ riêng các kết quả.

## Chẩn đoán tách riêng sau M3

Sau khi nhả khóa M3, lấy khóa mới trên cùng máy và kiểm tải trước khi gọi python -B -u diag.py. [Sổ lượt](diag/run.jsonl) ghi ba lần r1122_kenh_loi_phai_thuoc_luot_ngoai, một lần r347_dot_bien_bo_duong_lui_310_lam_ca_dich_DO và một lần r348_goi_chi_co_CLI_khong_duoc_bao_dong_gia trên mỗi SHA. Mỗi lần một ID, --lan 1. B 5/5 và T 5/5 qua, không skip. Đã đọc lại khóa rỗng. So sánh AST hàm cấp module trên B và T không thấy sửa ba hàm này, cham_lap_ca hoặc launcher_test_runner.py. Phép kiểm đó không loại trừ tác động gián tiếp hay lỗi tài nguyên. Không dùng lượt lẻ để thay kết quả của lệnh trọn bộ. Trình chủ kho E2 theo M3(c), không xin miễn.
