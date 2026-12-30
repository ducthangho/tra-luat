## ĐỐI CHIẾU LƯỢT TRƯỚC

**Yêu cầu sửa.** Xác nhận 6/7 finding của lượt 2 đã vá thật. Lượt này còn 4 finding mở thuộc 2 lớp, gồm 2 P2 và 2 P3. Cả hai lớp đều chạm điều kiện dừng cứng của ADR-0069.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv80/runs/a642c178/ket-qua.json). Lệnh `kiem-verdict` đối chiếu với bản ghi lượt 2 trả **HỢP LỆ**, rc 0.

Nguồn đối chiếu là lượt 2 tại `94d51f617870fde0548dc7ff45e7912caaf32437`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F03 | ĐÃ VÁ THẬT | Cắt `sorted(trung)` còn ba tên làm G2 đỏ bằng `Chot2180` ngay khi nối đôi sổ thật. |
| F06 | ĐÃ VÁ THẬT | Tạo cache cũ cùng kích thước và thời điểm sửa, khôi phục nguồn đúng blob. Nạp trực tiếp tái hiện cả hai dấu bỏ qua ca. Hai lượt A2 đều không có dấu ấy, đạt 80/80 và 25/25, rc 0. |
| F07 | **VÁ HỜ** | Gộp bằng `dict.fromkeys(cases)` vô điều kiện đã bị bắt. Chỉ gộp ở pha đột biến vẫn qua cả hai ca mới và cho tín dụng giết sai. |
| F08 | ĐÃ VÁ THẬT | Loại `WINDOWS_ONLY` khỏi phép đếm hoặc bỏ họ `wp1174_` khỏi kết quả đều làm G2 đỏ. Đã đếm đủ 2115 tên được thử riêng. |
| F09 | ĐÃ VÁ THẬT | Điều kiện bỏ lọt tập rỗng và thay `_TinDungGia` bằng `CliSapDo` đều bị bắt bằng `Chot2180`. |
| F10 | ĐÃ VÁ THẬT | Đếm được 1206 lần thử G1 và 2118 lần G2 trên mã gốc. Tái hiện giới hạn lọc nền và đường `--dot-bien 11/16` không gọi G2. R3 đã khai đúng các giới hạn này. |
| F11 | ĐÃ VÁ THẬT | Chuyển nhánh thoát lỗi xuống sau `T.main()` làm G2 đỏ bằng `Chot2180`. |

## A. Bảng finding

Quy ước `Spec` là `ops/specs/wp2180-r3.md`, `Đo` là `ops/specs/wp2180/do.py`, `Test` và `Mảnh` là hai tệp kiểm thử trên cây T.

| ID | Mức | class_slug | Tệp:dòng | Sai gì, phản chứng và cách vá |
|---|---|---|---|---|
| F07 | P2 | `acceptance-observation` | Test:9308,23261–23275 | Ca G1 ghép cố định hai yếu tố. Cùng hàm chỉ thử ở lượt nền, khác hàm chỉ thử ở pha đột biến. Gộp cặp giống nhau riêng ở pha đột biến vẫn xanh 2/2. Thử tích đầy đủ hai yếu tố, giữ đối chứng không trùng. |
| F12 | P2 | `acceptance-observation` | Mảnh:38 · Test:23308–23314 | Đổi `sys.exit(...)` thành `return (...)` vẫn qua G2 vì ca đồng nhất giá trị trả về với chuỗi của `SystemExit`. Mảnh 0 và 1 trả rc 0 với 0/0 ca khi có tên trùng. Kiểm riêng cách kết thúc, mã lỗi, thông báo và số lần gọi `main()`. |
| F13 | P3 | `acceptance-observation` | Test:9312–9314,23266–23275 | Hai ca vẫn xanh khi chặn số lần hiển thị ở 4, hoặc bỏ chốt với một nhóm trùng và bộ lọc trên hai tên. Trường hợp sau cho `bo_gap_mui_ten` tín dụng giết sai. Bổ sung sổ một nhóm trùng với bộ lọc thực tế của pha đột biến và trường hợp năm bản. |
| F14 | P3 | `nghiem-thu-ket-qua-chay` | Spec:92,100–103 · Đo:105–113 · Test:23236–23244 | Đặc tả khai lỗi giàn trả rc 2. Tiêm `OSError` khi G2 đọc tệp chia mảnh, chạy `do()` thu nhỏ còn G2 và đột biến sản phẩm, thu được `CliSapDo`, nền 0/1 và rc 1. Phân biệt lỗi giàn bên trong ca với lỗi công cụ đo, hoặc truyền trạng thái riêng để thực hiện đúng hợp đồng rc. |

### Phản chứng F07

Thay đối số của `ten_trung` tại G1 bằng biểu thức sau trong cây thử.

```python
CASES if script == CANONICAL else dict.fromkeys(CASES)
```

Đăng ký hai lần chính cùng cặp `ac18_mui_ten_dai`, rồi chạy riêng đột biến sản phẩm `bo_gap_mui_ten`.

| Phép đo | T nguyên bản | T có đột biến trên |
|---|---|---|
| Hai ca mới | 2/2 | 2/2 |
| G1 lượt nền | Báo trùng 2 lần | Báo trùng 2 lần |
| G2 | Thoát lỗi | Thoát lỗi |
| Pha đột biến | rc 1, `TÍN DỤNG GIẢ` | **rc 0, `ok`, giết 1 ca đích** |
| Đối chứng không trùng | rc 0 | rc 0 |

Đây là đường thực tế của bộ chấm đột biến. Cách vá nên kiểm đủ bốn tổ hợp hàm và script, tránh phụ thuộc vào một cặp tổ hợp cố định.

### Phản chứng F12

Bản thử trả nguyên chuỗi `ĐỎ: tên ca đăng ký trùng: [...]` thay cho thoát lỗi.

| Đầu vào | Ca G2 | `--manh 0/16` | `--manh 1/16` | `--manh 2/16` |
|---|---|---|---|---|
| Trùng `wp1174_windows_claim_rejected` | Xanh | rc 0 | rc 0 | rc 1 |
| Trùng `bien_nhan_sha256_root_xuong_dong_dem_MOT` | Xanh | rc 0 | rc 0 | rc 1 |

Hai mảnh đầu nhận chuỗi thay cho danh sách đăng ký và báo 0/0 ca. Chưa có bằng chứng toàn bộ CI xanh trong tình huống này.

### Giới hạn và mức của F13

Đã đo ba biến thể phụ.

- Giới hạn `min(4, trung[ten])` khiến năm bản chỉ báo bốn. Bộ chấm vẫn đỏ.
- Bỏ chốt riêng với bộ lọc ba tên làm ca G1 vẫn xanh. Không thấy bộ lọc kích thước này trong 2404 đột biến hiện hành.
- Bỏ chốt khi bộ lọc có trên hai tên và chỉ có một nhóm trùng làm sai kết quả đột biến thật. Trong 25 đột biến A2, 24 cái dùng bộ lọc bốn tên và một cái dùng sáu tên.

Xếp P3 vì đây là những điều kiện biên tự dựng. Nên thêm đối chứng đại diện cho kích thước thật, tránh biến ca kiểm thành danh sách các ngưỡng tùy ý.

**Trên T nguyên bản**, chưa tìm thấy đường cho tên trùng thuộc đầu vào thực nhận của G1 thành đạt, hoặc cho G2 trả bình thường khi sổ gốc có tên trùng.

## B. Bảng lớp

Nguồn lượt này là `wp2180/dac_ta-3`, SHA `6182a79f2f9f6e71a6e1d918933e474afd5b2081`.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F07, F12, F13 | P2 | Mở | Kiểm độc lập tổ hợp đầu vào G1, cách thoát của G2, bộ lọc thực tế và số lần trùng. Chạy lại cả phản chứng lẫn đối chứng. |
| `nghiem-thu-ket-qua-chay` | F14 | P3 | Mở | Đối chiếu hợp đồng rc với lỗi bên trong ca và lỗi bên ngoài công cụ đo. Giữ kiểm nguồn commit, tập ID và bằng chứng dương. |

**Tỷ lệ hội tụ theo lớp là 0/2 = 0%.** Không có lớp mới hoặc lớp tái mở.

Đối chiếu ba bản ghi wp2176 và hai bản ghi wp2180 xác nhận cả hai lớp đều được kế thừa với hai lần xuất hiện.

Lượt này là **lần xuất hiện thứ năm** của cả hai lớp. Đồng thời, hai chuyển tiếp liên tiếp đều có tỷ lệ đóng lớp dưới 50%.

Theo ADR-0069 Q3 và Q4, **wp2180 phải dừng cứng và tách packet kế nhiệm**. Không review tiếp hoặc merge wp2180. Mục sổ xét lại cách làm của lượt 2 không thay điều kiện dừng này.

## C. Đã đo và giới hạn

### Định danh và toàn vẹn

| Hạng mục | Giá trị |
|---|---|
| Reviewed SHA | `6182a79f2f9f6e71a6e1d918933e474afd5b2081` |
| Reviewed tree | `52e721b4f227cfb750a7496a1869ea8bbab238e6` |
| B | `60404e6a4815962d81a3a197362996f137bd251d` |
| Commit thử T | `aff02010f682cb165c72a2362cee0cf94546d045` |
| Tree T | `3857bb9b8001ddcbc5ab3b3266211e2361576e34` |
| SHA-256 đặc tả | `c7e4ec658a77bfa3a119c7ae7a73fb5b7c04b96372e5f8385b682c8b14a7a419` |
| SHA-256 bản vá | `01c018b588618202ab6c3d5728b5917ab277b126aecbb920c8b0297d8098a9cc` |
| SHA-256 công cụ đo | `a5892ba0277b3c51b04f51d36b888f7398d2bdb6aa5e681f331aa88467fa4cc4` |
| SHA-256 bản ghi verdict | `4e32b919189f785c7a35130a30e39c3145db52ec6be057e16df675af0e19d059` |

Ba băm đầu vào khớp cả checkout và Git blob. Snapshot đầu/cuối khớp HEAD, tree, index, diff và băm tệp ignored có sẵn. Không quan sát thấy delta trong checkout được review.

Commit T chỉ dùng trong scratch, không ký vì dịch vụ ký của môi trường không truy cập được. Không đẩy ref.

### A1 và số đếm

`git apply --index`, kiểm hai blob và `git diff --check B T` đều rc 0.

| Tệp | Thêm/xóa | Blob T |
|---|---:|---|
| `packet_loop_test.py` | +123/−1 | `f352b1dc75f1f6c9234a81a9c9256b6dd8f60650` |
| `packet_loop_test_manh.py` | +3/−0 | `07103ca81c1d6ad09e8393197af92ca0cf5063c3` |

Đúng hai tệp, **126 dòng thêm**, trong trần ADR-0053.

| Chỉ số | B | T |
|---|---:|---:|
| Ca đăng ký | 2113 | 2115 |
| Tên riêng | 2113 | 2115 |
| Sau lọc Linux | 2112 | 2114 |
| Thuộc 16 mảnh bắt buộc | 2110 | 2112 |
| Tổng đột biến | 2392 | 2404 |
| Đột biến nhắm kiểm thử | 103 | 115 |

### A2 và phạm vi lựa chọn

- Đủ **80 = 2 + 7 + 71** ca riêng biệt.
- Đo động xác nhận 70 ca gọi trực tiếp và một ca gọi qua module `packet_loop_test_khoa_neo`.
- Duyệt tĩnh xác nhận bảy ca bổ sung đọc sổ ca hoặc bảng đột biến. Ngoại lệ `wp1174_gate_required_skip` và các họ để CI chạy phù hợp phạm vi khai báo.
- Đủ **25 = 12 + 12 + 1** đột biến. Trong 115 đột biến nhắm kiểm thử, 22 sửa `chay_suite`, gồm 12 cũ và 10 mới. Hai đột biến mới còn lại sửa `ten_trung`.
- Thử bộ đọc kết quả với dòng `ok` mất hoặc lặp, số ca sai, có bỏ qua và rc bộ chia mảnh khác 0 đều trả rc 1. Thiếu dòng tổng, thiếu ID hoặc lặp ID trả rc 2.

Chưa tái hiện được đường A2 rc 0 mà thiếu phép đo trên hai blob đã ghim. F14 liên quan đến phân loại lỗi khi kết quả đã đỏ.

### Bảng “Lỗi ở B”

Tiêm bản hỏng đứng trước bản lành, cô lập lượt nền, giữ AC 18 và AC 19.

| Cửa | B | T |
|---|---|---|
| `_legacy_main` | rc 0, 1/1 | rc 1, 0/1, nêu tên và `TRÙNG 2 lần` |
| `ca_dang_ky`, tên thường | Trả tên một lần | Thoát lỗi, nêu tên |
| `ca_dang_ky`, tên bị lọc trên Linux | Giữ nguyên 2112 tên | Thoát lỗi, nêu tên |

Bảng trong đặc tả đúng.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Kết quả |
|---|---|---|
| `passed` | `TMPDIR=…/tmpdia …/v312/bin/python -B ops/specs/wp2180/do.py /dev/shm/w80r/3/T` | Hai lượt, mỗi lượt rc 0, 80/80 ca, 25/25 đột biến. |
| `passed` | B chỉ thêm hai ca mới | Cả hai đỏ bằng `Chot2180` đúng dự kiến. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100–t103 | Bốn lần rc 0. |
| `passed` | `.claude/dev/idiom_py_test.py` | rc 0, 7 ca, 9 đột biến, `TỔNG: ĐẠT`. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | `python3 .claude/dev/packet_loop.py kiem-verdict … --truoc …/dac_ta-2.json` | rc 0, `HỢP LỆ`. |
| `failed` | Các phản chứng độ phủ và hợp đồng rc | F07, F12, F13, F14. |
| `failed` | `k2g2156_bo_loc_event`, `k2g2156_bo_schema_prs` | Ba lượt mỗi bên B và T, cùng rc 1 và chữ ký `VẪN XANH`. Xác nhận lỗi nền #2177 ngoài A2. |
| `skipped` | A2 | 0 ca ở cả hai lượt. |
| `not_run` | Trọn sổ ca, trọn bảng đột biến, launcher_test, selftest, Ruff, Windows, full mutant audit, CI | Theo phạm vi review. |
| `not_measured` | GitHub trực tuyến, PR và lease hiện hành, miễn neo SHA thật | Review offline. Chưa có ứng viên mã hay merge chính thức. |

`git diff --check 94d51f6 HEAD` trả rc 2 vì sáu dòng ngữ cảnh trống trong tệp patch. Cấu hình whitespace của `ci_duong_nhanh.py` trả rc 0. Diff mã B–T sạch.

### Quy trình và lời miễn

- H1 qua `_spec_merge`. YAML có `mission_issue` nguyên 2180, revision 3, generation 1. Mirror hiện có chưa đủ đối chiếu lại tiền lệ wp2159.
- Classifier trả `sensitive`. Hai OID ADR-0053 và ADR-0055 đúng commit đưa ADR vào lịch sử first-parent, kiểm được parent và blob. Dòng ADR-0069 đúng mẫu.
- `luat_dung`, khai E5 và lịch sử kế thừa phù hợp. Đây là lời gọi review đặc tả đầu tiên của r3.
- K6 và K7 nhận đúng hai dòng miễn neo H qua bộ đọc comment.
- Fixture D2 với CI master `failure` trả rc 12 khi không miễn hoặc miễn neo H. Miễn neo M trả rc 0. Đổi thêm `landed=False` vẫn trả rc 0 khi miễn D2. Phải giữ điều kiện kiểm riêng ba thành phần còn lại tại Spec:48.
- Phạm vi miễn phù hợp lời chủ kho được giao. CI hậu merge vẫn chạy, kết quả đỏ vẫn phải xử lý. Khi ghi hộ phải tuân thủ ADR-0067 và đọc lại comment.

Không yêu cầu mở rộng sang #2181, #2065 hoặc chạy lại các bước đã miễn.

Môi trường Linux, Git 2.43.0, Python đo ca 3.12.3, Python validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `a642c1784ab64b978741facb5f99844d`. Model và effort phục vụ thực tế `KHONG_DO_DUOC` từ receipt hiện có. Sandbox `workspace-write`, mọi phản chứng thực hiện ngoài checkout được review.

## D. Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` vì diff mã chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier thực trả `required` và M9 trả `True` cho cả commit đặc tả và cây T. Chủ kho đã miễn CI Windows, đo trên máy Windows và full mutant audit theo chỉ thị. Ghi `owner_waived` khi có đúng neo SHA.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE** vì còn hai P2 mở, hai P3 mở và đã chạm dừng cứng ADR-0069.

KET_LUAN: changes_requested
