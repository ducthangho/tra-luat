## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `baa450fe38ba9bc1d01afefac60ef05a4e830c59`.

| Finding | Phân loại | Bằng chứng tự đo trên r3 |
|---|---|---|
| F05 | **ĐÃ VÁ THẬT** | Cả hai phản chứng đều làm `trung2188_hai_cua` đỏ vì băm khung thay đổi. Khi cập nhật riêng băm trong bản thử, phần hành vi vẫn bắt được cả hai. |
| F01 | ĐÃ VÁ THẬT | Gộp sổ trong `nap()` khi có `PACKET_LOOP_MANH` bị bắt. |
| F02 | ĐÃ VÁ THẬT | Đếm theo tên đăng ký và `__name__` làm cả 2/2 ca đỏ. |
| F03 | ĐÃ VÁ THẬT | Cả ba biến thể sắp lại sổ đều bị bắt, lần lượt 2, 1 và 1 ca đỏ. |
| F04 | ĐÃ VÁ THẬT | AST bắt đủ 3/3 dạng định nghĩa hoặc gán lại. Wrapper qua `globals()` bị băm khung bắt. |

### Đo riêng F05

| Phép đo | T nguyên trạng | Lọc `CA_DAI` sớm | Gộp mảnh khác 0 |
|---|---:|---:|---:|
| Sổ sạch đúng kết quả | 28/28 | 28/28 | 28/28 |
| Sổ trùng bị bỏ lọt | 0/28 | 14/28 | 16/28 |
| Hai ca mới đạt | 2/2 | 1/2 | 1/2 |
| Mảnh 2/16 bằng biến môi trường | Báo trùng | rc 0 | rc 0 |
| Mảnh 2/16 bằng cờ | Báo trùng | rc 0 | rc 0 |
| Gom 16 bản ghi fixture | Báo trùng | rc 0 | Báo trùng |

Hai phản chứng vẫn tạo được lỗi thực tế trên bản hỏng. R3 phát hiện được cả hai bằng từng lớp kiểm độc lập. Đo sau khi chạy ca cũng xác nhận `sys.path`, môi trường và `CASES` được hoàn nguyên.

**Duyệt đặc tả wp2188 r3.** Không còn finding mở.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv88/runs/3402c50c/ket-qua.json). Validator trả **HỢP LỆ**, rc 0.

## A. Bảng finding

| ID | Mức | class_slug | Tệp và dòng | Sai gì, tái hiện, cách vá |
|---|---|---|---|---|
| — | — | — | — | Không phát hiện finding mới hoặc tái mở. |

Tôi thử thêm chín đột biến độc lập trên hàm chung và hai lời gọi. Cả chín đều bị bắt, gồm bỏ qua nhóm tên, đếm theo chẵn lẻ, cắt sổ, xét điều kiện theo script, kích thước bộ lọc và môi trường CI.

Trên bản đóng băng, 132 phép G1 và 11 phép G2 đều thoát đúng thông báo, không chạy ca hay gọi `main()` trước khi phát hiện tên trùng.

## B. Bảng lớp

Nguồn lượt này là `wp2188/dac_ta-3`, SHA `c19d3bda04e39a1afbe06de90a3d7bfcc8c36516`.

| class_slug | Finding lượt này | Cao nhất còn mở | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | Không | — | Đóng | F01–F03 và F05, ma trận hành vi, kiểm cấu trúc và đột biến độc lập đều đạt yêu cầu. |

Lớp `nghiem-thu-ket-qua-chay` đã đóng ở lượt 2 và không tái mở. Theo ADR-0069 Q5, lớp này không xuất hiện lại trong `bang_lop` JSON.

- Tỷ lệ hội tụ lượt 2 sang lượt 3 là **1/1 = 100%**.
- Không có lớp mới hoặc tái mở.
- Đã đối chiếu sáu bản ghi tiền nhiệm wp2176 và wp2180. Lượt approve này không tăng số lần xuất hiện lớp theo Q4.

## C. Đã đo và giới hạn

### Định danh và toàn vẹn

| Hạng mục | Giá trị |
|---|---|
| Reviewed SHA | `c19d3bda04e39a1afbe06de90a3d7bfcc8c36516` |
| Reviewed tree | `8aad1cd036c811321eda81d72457506b7d44d904` |
| B | `60404e6a4815962d81a3a197362996f137bd251d` |
| Commit thử T chạy A2 | `e18b32b5cf4590d82f034c70c30de519f4124693` |
| Tree T | `e340df420e7da9cd2f659ff24672c1a430271015` |
| SHA-256 đặc tả | `5b3b1f693e6ae233400f963fc5761272cce99481751b1f6a4ce10c32af3198ac` |
| SHA-256 bản vá | `fd858081bdc17eb9c6518eaee46fc1956793af3ca940990b0808521dc065ba38` |
| SHA-256 verdict JSON | `b7cd1cef9cdb3ab80be36d8543ce114f11a10db1a09d3b8fa0d8f22cc2924e94` |

Hai băm đầu vào khớp cả checkout và Git blob. B khớp `origin/master` trong mirror được giao.

`git apply --index` và `git diff --check B T` đều rc 0.

| Tệp | Thêm/xóa | Blob T |
|---|---:|---|
| `packet_loop_test.py` | +165/−0 | `ba54545388589a7665eac8d19b59bfffec3cd701` |
| `packet_loop_test_manh.py` | +1/−0 | `4342a5a56b977966c40432a5663c7c2d37ea8aa2` |

Đúng hai tệp trong write set, tổng 166 dòng thêm.

### Số liệu và nghiệm thu

| Chỉ số | B | T |
|---|---:|---:|
| Ca đăng ký | 2.113 | 2.115 |
| Tên riêng | 2.113 | 2.115 |
| Tổng đột biến | 2.392 | 2.401 |
| Đột biến nhắm kiểm thử | 103 | 112 |

T có 2.114 ca sau lọc Linux và 2.112 ca trong 16 mảnh bắt buộc. Không có thay đổi nội dung hoặc số lần khớp mỏ neo của các đột biến cũ.

- **A2** — Theo dõi động xác nhận 71 ca cũ gọi `chay_suite` lồng, tổng 148 lời gọi. Sáu ca đọc bảng đăng ký hoặc đột biến, một ca `r1187_docs_positive` và hai ca mới hoàn thành tập 80 ca.
- **Đột biến** — Đủ 53 ID riêng biệt, hiệu đối xứng với tập dự kiến rỗng. Phân rã đúng `9 + 42 + 1 + 1`. Cả 53 có một ca đích và ba đối chứng. Chín mỏ neo mới đều khớp đúng một lần.
- **Đối chứng lựa chọn** — Chỉ chọn đột biến nhắm kiểm thử cho rc 1 ở bộ chia mảnh. Thêm đột biến sản phẩm cho rc 0.
- **A3** — Tám đường đều rc 1 và đúng tên. Ba bản hỏng cho đúng ba thông báo yêu cầu.
- **A3b** — B trả `gộp: 1`, `nền: 1/1 đạt`, `rc 0`.

Không tìm thấy đường đạt thiếu phép đo trên hai blob đã ghim trong phạm vi kiểm tra.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Kết quả |
|---|---|---|
| `passed` | `bash a2` nguyên văn trên T đã commit | rc 0, 80/80, 53/53, 327 giây |
| `passed` | `bash a3`, `bash a3b` | Cả hai rc 0, đủ bằng chứng dương và âm |
| `passed` | `python3 ops/ci_duong_nhanh_test.py --mot-ca` với t100–t103 | Bốn lần rc 0 |
| `passed` | `python3 .claude/dev/idiom_py_test.py` | rc 0, 7 ca, 9 đột biến |
| `passed` | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm |
| `passed` | `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2188/review/verdict_lop/dac_ta-2.json` | rc 0, HỢP LỆ |
| `failed` | `k2g2156_bo_loc_event`, `k2g2156_bo_schema_prs` | Ba lượt mỗi bên B và T cùng rc 1, cùng chữ ký `VẪN XANH`. Xác nhận lỗi nền #2177 |
| `failed` | Ruff 0.17.8, `check --no-cache --select F` | B và T cùng rc 1, cùng 13 lỗi, không tăng |
| `skipped` | A2 | 0 ca |
| `not_run` | Trọn sổ ca, trọn bảng đột biến, launcher_test, selftest, Windows, full mutant audit, CI, Ruff pin/probe | Theo phạm vi review |
| `not_measured` | GitHub trực tuyến, PR hiện hành, miễn neo SHA thật | Review offline |

Diff ba chấm của hồ sơ wp2188 trả rc 2 với whitespace mặc định vì sáu dòng ngữ cảnh trống trong tệp patch. Cấu hình whitespace của `ci_duong_nhanh.py` trả rc 0. Diff mã B–T sạch.

### Quy trình và lời miễn

- H1 qua `_spec_merge`. YAML khai `mission_issue: 2188`, revision 3, generation 1. Tiền lệ wp2159 có đặc tả và lease g2 cùng khai 2159, băm khớp.
- Classifier trả `sensitive` cho từng đường dẫn và cả cặp. Hai OID ADR-0053, ADR-0055 qua kiểm blob, parent và first-parent trên mirror không shallow.
- Dòng ADR-0069, `luat_dung`, khai E5, lịch sử kế thừa và `chua_do_duoc` phù hợp.
- `ai-dang-giu` trên bản dựng từ 212 nhánh remote được cấp trả rc 0 và 0 người giữ ở cả hai đường dẫn. Chưa xác minh được số 198 nhánh tại thời điểm soạn hoặc PR #1726.
- Fixture K6/K7 trả rc 12 khi thiếu một trong hai dòng miễn hoặc sai neo, rc 0 khi đủ hai dòng đúng H.
- Fixture D2 với CI master `failure` trả rc 12 khi thiếu miễn hoặc sai neo, rc 0 khi miễn đúng M. Đổi thêm `landed=False` vẫn trả rc 0, xác nhận cần giữ điều kiện kiểm riêng tại Spec:47.

Lời miễn đúng phạm vi chỉ thị chủ kho. CI hậu merge vẫn chạy và kết quả đỏ vẫn phải xử lý. Khi ghi hộ cần giữ quy định ADR-0067 và đọc lại comment.

### Môi trường và tính độc lập

Linux, Python 3.12.3, Git 2.43.0. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `3402c50c504445b3887c87a055c461ff`. Model và effort phục vụ theo receipt hiện có là `KHONG_DO_DUOC`. Sandbox `workspace-write`.

Hai cây thử nằm ngoài checkout review. Commit thử dùng `--no-gpg-sign` sau khi dịch vụ ký cục bộ không khả dụng. A2 và A3 chạy trên hai commit thử có cùng tree T.

Snapshot đầu/cuối khớp HEAD, tree, trạng thái tracked, untracked, ignored và diff/index. Không quan sát thấy thay đổi trong checkout review giữa hai mốc. Không đẩy ref hoặc ghi lên GitHub.

## D. Windows theo ADR-0060 M3

1. Diff mã không thuộc làn lưu trữ M8.
2. Khớp `required` vì chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier B–T trả `required`, M9 trả `True`. Chủ kho đã miễn CI Windows, phép đo tại máy Windows và full mutant audit. Ghi `owner_waived` khi có đúng neo SHA.

Verdict này duyệt đặc tả r3. Việc đóng băng, cấp lease và merge vẫn cần thẩm quyền riêng theo E5.

KET_LUAN: approve
