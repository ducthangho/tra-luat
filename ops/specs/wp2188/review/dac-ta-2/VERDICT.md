## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `cae163d982ba01fc56bb12196400d931352b7a8c`. Tôi đã chạy lại các phản chứng trên bản vá r2.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | **ĐÃ VÁ THẬT** | Gộp sổ trong `nap()` khi có `PACKET_LOOP_MANH` làm `trung2188_hai_cua` đỏ. Mảnh 2/16 trên bản hỏng vẫn trả 1/1, rc 0, xác nhận phản chứng có tác dụng. |
| F02 | **ĐÃ VÁ THẬT** | Đếm theo cặp tên đăng ký và `__name__` làm cả 2/2 ca mới đỏ. Đếm được 4.964 lời gọi hàm, gồm 2.115 lượt thêm cùng hàm và 2.115 lượt thêm hàm khác tên Python. |
| F03 | **ĐÃ VÁ THẬT** | Cả ba biến thể sắp lại ở hàm chung, G1 và G2 đều bị bắt. Số ca đỏ lần lượt là 2, 1 và 1. |
| F04 | **ĐÃ VÁ THẬT** | AST bắt đủ 3/3 dạng định nghĩa `async` thứ hai, import alias và gán trần. Wrapper qua `globals()` của phản chứng cũ bị phép kiểm hành vi bắt. Đặc tả dòng 96 đã khai giới hạn AST. |

**Yêu cầu sửa.** Bốn biểu hiện cũ đã được xử lý, nhưng còn một finding P2 mới thuộc lớp `acceptance-observation`.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv88/runs/7172f5b0/ket-qua.json). Validator trả **HỢP LỆ**, rc 0.

## A. Bảng finding

Quy ước Spec là `ops/specs/wp2188-r2.md`, Test là `.claude/dev/packet_loop_test.py`, Mảnh là `.claude/dev/packet_loop_test_manh.py`. Số dòng mã tính trên T.

| ID | Mức | class_slug | Tệp và dòng | Sai gì |
|---|---|---|---|---|
| F05 | P2 | `acceptance-observation` | Spec:60–61,90–97,120–135 · Test:23316–23348 · Mảnh:165–172 | Phép kiểm đường vào G2 chỉ dùng tên giả và mảnh 0/16. Hai biến thể làm mất tên trùng trước G2 vẫn qua cả hai ca mới. Một biến thể còn qua A3 với đầu ra giống từng byte và khiến cả mảnh lẫn lệnh gom chấp nhận sổ trùng. |

### F05 — Phản chứng thứ nhất

Trong `main()` của bộ chia mảnh, ngay sau `T = nap()`, chuyển việc loại hai ca dài lên trước G2.

```python
if "--manh" in co or "--gom" in co:
    T.CASES = [
        (t, fn) for t, fn in T.CASES
        if t not in CA_DAI
    ]
```

Đây là khả năng hồi quy khi người sửa chuyển bước loại `CA_DAI` từ `chia()` lên trước bước đọc sổ đăng ký.

Tôi dùng sổ thu nhỏ giữ nhóm `wp1174_*`, hai ca dài, một ca thường và thêm bản hỏng trùng tên `wp1303_target_human_chain`.

| Phép đo | T nguyên trạng | T có đột biến |
|---|---|---|
| Hai ca mới | 2/2 đạt | **2/2 đạt** |
| `PACKET_LOOP_MANH=2/16`, có `PACKET_LOOP_RA` | Báo trùng, rc 1 | **1/1 đạt, rc 0** |
| `--manh 2/16` | Báo trùng, rc 1 | **1/1 đạt, rc 0** |
| `--gom`, 16 bản ghi fixture khớp phân hoạch | Báo trùng, rc 1 | **GOM ĐẠT, rc 0** |
| A3 nguyên văn | Đạt | **Đạt** |

Hai đầu ra A3 có cùng SHA-256 `1c1ba60ac0c4057dad4e2f792a4f29ad13cad632b441e2bb00a6d6f39a2850ad`.

Giới hạn tại Spec:97 nói về `main()` của `packet_loop_test.py`. Phản chứng này xảy ra ở `main()` của **bộ chia mảnh**, trước khi G2 nhận sổ. Nó làm mất tính chất xét sổ gốc mà G2 cam kết cho hai job CI.

### F05 — Phản chứng thứ hai

Cũng tại vị trí trên, gộp sổ riêng ở mảnh khác 0.

```python
if "--manh" in co and _phan_so(co["--manh"], N_TOI_DA)[0]:
    T.CASES = list(dict(T.CASES).items())
```

Hai ca mới vẫn xanh 2/2. Với bản hỏng đứng trước ca thật `bien_nhan_sha256_root_xuong_dong_dem_MOT`, cả cách gọi bằng biến môi trường và bằng cờ ở mảnh 2/16 đều trả **1/1 đạt, rc 0**. JSON mảnh ghi đúng một tên và `rc=0`.

T nguyên trạng báo trùng và trả rc 1 ở cả hai cách gọi.

Biến thể này có thể xuất hiện khi tối ưu riêng các mảnh ngoài mảnh carrier. Tôi chưa chứng minh toàn bộ CI sẽ xanh với biến thể thứ hai vì job gom còn kiểm riêng.

### Cách vá theo lớp

Trong `case_trung2188_hai_cua`, mở rộng các phép gọi bộ chia mảnh để kiểm sổ gốc ở nhiều nhóm tên và nhiều chỉ số mảnh.

- Dùng cả hai tên `CA_DAI`, tên bị lọc theo nền và một tên thường có thật.
- Giữ mảnh 0, bổ sung ít nhất một mảnh ngoài nhóm cố định, thử cả biến môi trường, cờ và lệnh gom.
- Đòi thoát đúng thông báo trước khi chạy ca, giữ đối chứng sổ sạch.
- Hoàn nguyên `sys.path` cùng môi trường khi kết thúc fixture. Tôi đo được ca hiện hành làm `sys.path` tăng 30 phần tử sau một lần gọi.

Đã thử ma trận 28 phép gọi với bốn tên thật và các mảnh 0, 2, 15. T nguyên trạng sai **0/28**. Biến thể lọc sớm sai **14/28**, biến thể gộp riêng mảnh khác 0 sai **16/28**.

Rủi ro khi vá là fixture phụ thuộc quá chặt vào danh sách ca hiện tại hoặc để lại trạng thái toàn cục. Nên lấy tên dài từ `CA_DAI` và cô lập từng phép gọi.

A1 vẫn phát hiện mọi thay đổi blob. F05 đánh giá khả năng phát hiện hồi quy của ca thường trực và A3. Tôi không phát hiện lỗi G1/G2 trên chính hai blob r2 đã ghim.

## B. Bảng lớp

Nguồn lượt này là `wp2188/dac_ta-2`, SHA `baa450fe38ba9bc1d01afefac60ef05a4e830c59`.

| class_slug | Finding lượt này | Cao nhất còn mở | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F05 | P2 | Mở | Hai biến thể lọc sớm và gộp theo mảnh phải làm ca thường trực đỏ. T nguyên trạng phải xanh. |
| `nghiem-thu-ket-qua-chay` | Không | — | Đóng | Đã đối chiếu F04 với AST, hành vi thực và giới hạn khai tại Spec:96–97. |

**Tổng cộng 2 lớp, 1 lớp mở, 1 finding mở.**

- Tỷ lệ hội tụ theo §12 là **1/2 = 50%**.
- Không có lớp mới hoặc lớp tái mở.
- Đối chiếu sáu bản ghi tiền nhiệm wp2176 và wp2180 xác nhận cách kế thừa hai lần xuất hiện.
- `acceptance-observation` hiện xuất hiện lần thứ **tư** theo ADR-0069 Q3–Q4. Phiên điều phối cần ghi mục `xet_lai_cach_lam` mới neo lượt `dac_ta-2` trước khi tiếp tục vá. Chưa chạm lần thứ năm.

## C. Đã đo và giới hạn

### Định danh

| Hạng mục | Giá trị |
|---|---|
| Reviewed SHA | `baa450fe38ba9bc1d01afefac60ef05a4e830c59` |
| Reviewed tree | `cb2142ebd9351f41d84f1b40fdd5b85c8bb7b63e` |
| B | `60404e6a4815962d81a3a197362996f137bd251d` |
| Commit thử T | `999312457c6c9874b6f72ea177ace67236f54709` |
| Tree T | `d68ab187707b38305aa67a1d65e207aefbfdde0b` |
| SHA-256 đặc tả | `ea47118b1a4a237e9779768a6f52629b3227defcf99fc767eee9d8d846ed075c` |
| SHA-256 bản vá | `8ec972e657b2af130506501b971ff7c759216f589e5d7db48ecfb0465181de3d` |
| SHA-256 verdict JSON | `940ac634e2f761a3e93723e0e48acd6e2807e724310a608de012beee33ba991c` |

Hai băm đầu vào khớp checkout và Git blob. B khớp `origin/master` trong mirror được giao.

### A1 và hành vi

`git apply --index` và `git diff --check B T` đều rc 0.

| Tệp | Thêm/xóa | Blob T |
|---|---:|---|
| `packet_loop_test.py` | +149/−0 | `cffac2e76abc4b0121070951bcd1d0c9450c1fcf` |
| `packet_loop_test_manh.py` | +1/−0 | `4342a5a56b977966c40432a5663c7c2d37ea8aa2` |

Đúng hai tệp, 150 dòng thêm, trong trần ADR-0053.

| Chỉ số | B | T |
|---|---:|---:|
| Ca đăng ký | 2.113 | 2.115 |
| Tên riêng | 2.113 | 2.115 |
| Sau lọc Linux | 2.112 | 2.114 |
| Thuộc 16 mảnh bắt buộc | 2.110 | 2.112 |
| Tổng đột biến | 2.392 | 2.401 |
| Đột biến nhắm kiểm thử | 103 | 112 |

Tôi đo thêm 72 phép G1 và 9 phép G2 với tên thường, tên Unicode, tên thuộc các nhóm lọc và nhiều tên trùng đồng thời. Tất cả thoát đúng thông báo, không chạy ca hoặc gọi `main()` trước khi phát hiện lỗi.

### A2, A3 và A4

- A2 có đúng 80 ca. Theo dõi động xác nhận 71 ca cũ gọi `chay_suite` lồng, sáu ca đọc bảng đăng ký hoặc đột biến, một ca `r1187_docs_positive` và hai ca mới.
- Đủ 53 ID đột biến riêng biệt, hiệu đối xứng với tập được chọn bằng rỗng. Phân rã đúng `9 + 42 + 1 + 1`.
- Chín mỏ neo mới đều khớp đúng một vị trí. Cả 53 đột biến dùng bộ lọc bốn tên.
- Thử riêng đột biến nhắm kiểm thử cho rc 1 tại bộ chia mảnh. Thêm đột biến sản phẩm cho rc 0. Lý do chọn đột biến đi kèm là đúng.
- A3 trên T đủ sáu đường rc 1 và đúng tên. Biến thể đặt G2 dưới điều kiện cho `1 file changed`, thông báo `câu đầu của ca_dang_ky` và kết thúc bằng `False`.
- A3b trên B cho `gộp: 1`, `nền: 1/1 đạt`, `rc 0`.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Kết quả |
|---|---|---|
| `passed` | `bash a2` trích nguyên văn | rc 0, 80/80, 0 bỏ qua, 53/53 đột biến |
| `passed` | `bash a3` và `bash a3b` | Hai khối rc 0, đủ dấu hiệu theo đặc tả |
| `passed` | `python3 ops/ci_duong_nhanh_test.py --mot-ca` với ID đầy đủ t100–t103 | Bốn lần rc 0 |
| `passed` | `python3 .claude/dev/idiom_py_test.py` | rc 0, 7 ca, 9 đột biến |
| `passed` | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm |
| `passed` | `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2188/review/verdict_lop/dac_ta-1.json` | rc 0, HỢP LỆ |
| `failed` | Phản chứng F05 | Hai biến thể còn sống |
| `failed` | `k2g2156_bo_loc_event`, `k2g2156_bo_schema_prs` | Ba lượt mỗi bên B và T, cùng rc 1 và chữ ký `VẪN XANH`. Xác nhận lỗi nền #2177 |
| `failed` | `ruff check --no-cache --select F` trên hai tệp | Ruff 0.17.8, B và T cùng rc 1, 13 lỗi, không tăng |
| `skipped` | A2 | 0 ca |
| `not_run` | Trọn sổ ca, trọn bảng đột biến, launcher_test, selftest, Windows, full mutant audit, CI, Ruff pin/probe | Theo phạm vi lượt review |
| `not_measured` | GitHub trực tuyến, PR hiện hành, miễn neo SHA thật | Review offline, chưa có ứng viên mã hoặc merge chính thức |

Kiểm whitespace mặc định trên diff ba chấm của hồ sơ wp2188 trả rc 2 vì sáu dòng ngữ cảnh trống trong tệp patch. Cấu hình whitespace của `ci_duong_nhanh.py` trả rc 0. Diff mã B–T sạch.

### Quy trình và lời miễn

- H1 qua `_spec_merge`. YAML khai `mission_issue: 2188`, revision 2, generation 1. Đặc tả và lease g2 của wp2159 cùng khai 2159, băm khớp.
- Classifier trả `sensitive` cho từng đường dẫn và cả cặp. Hai OID ADR-0053, ADR-0055 qua kiểm blob, parent và first-parent trong mirror không shallow. Dòng ADR-0069 đúng mẫu.
- `luat_dung`, khai E5, lịch sử kế thừa và các mục chưa đo phù hợp với phạm vi được giao.
- `ai-dang-giu` trên mirror dựng từ 212 nhánh remote được cấp trả rc 0, không có người giữ ở cả hai đường dẫn. Chưa xác minh được số 198 nhánh tại thời điểm soạn hoặc PR #1726.
- Fixture K6/K7 trả rc 12 khi thiếu một trong hai dòng miễn, rc 0 khi đủ hai dòng đúng H.
- Fixture D2 với CI master `failure` trả rc 12 khi không miễn hoặc sai neo, rc 0 khi miễn đúng M. Đổi thêm `landed=False` vẫn trả rc 0, xác nhận cần giữ điều kiện kiểm riêng tại Spec:47.
- Lời miễn không rộng hơn chỉ thị chủ kho. Khi ghi hộ cần giữ nguyên điều kiện ADR-0067, đúng neo và đọc lại comment. CI hậu merge vẫn chạy, kết quả đỏ vẫn phải xử lý.

Không yêu cầu mở rộng sang #2181, #2065 hoặc chạy lại các bước đã miễn.

Môi trường Linux, Git 2.43.0, Python 3.12.3. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `7172f5b00e474dfaac33d7026b122759`. Model và effort phục vụ thực tế `KHONG_DO_DUOC` từ receipt hiện có. Sandbox `workspace-write`.

Hai cây thử nằm ngoài checkout review. Snapshot đầu/cuối khớp HEAD, tree, index và băm nội dung tệp kể cả ignored. Không quan sát thấy delta giữa hai mốc. Không ghi mạng hoặc đẩy ref lên GitHub.

## D. Windows theo ADR-0060 M3

1. Diff mã không thuộc làn lưu trữ M8.
2. Khớp `required` vì chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier B–T trả `required`, M9 trả `True`. Chủ kho đã miễn CI Windows, phép đo tại máy Windows và full mutant audit. Ghi `owner_waived` khi có đúng neo SHA.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE** vì còn F05 mức P2.

KET_LUAN: changes_requested
