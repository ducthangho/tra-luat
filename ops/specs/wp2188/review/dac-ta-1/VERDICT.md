# Review đặc tả wp2188 r1 — lượt 1

**Yêu cầu sửa.** Còn 4 finding mở thuộc 2 lớp, gồm 2 P2 và 2 P3.

Bản vá nguyên trạng thực hiện đúng G1 và G2 trong các đường đã đo. Các finding tập trung vào khả năng phát hiện hồi quy của hai ca mới và độ chính xác của lời khai nghiệm thu.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv88/runs/a2df1ac4/ket-qua.json). Lệnh `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>` trả **HỢP LỆ**, rc 0.

## A. Bảng finding

Quy ước `Spec` là `ops/specs/wp2188-r1.md`, `Test` là `.claude/dev/packet_loop_test.py`, `Mảnh` là `.claude/dev/packet_loop_test_manh.py`. Số dòng mã tính trên cây T.

| ID | Mức | class_slug | Tệp và dòng | Sai gì, phép đo tái hiện và cách vá |
|---|---|---|---|---|
| F01 | P2 | `acceptance-observation` | Spec:89,93,129 · Test:23315–23321 · `.github/workflows/ci.yml`:1225–1227 | Ca khai thử đúng hai lệnh CI nhưng chủ động xóa `PACKET_LOOP_MANH` và `PACKET_LOOP_RA`. CI thực dùng hai biến ấy. Đột biến gộp sổ trong `nap()` riêng khi có `PACKET_LOOP_MANH` vẫn qua 2/2 ca mới. Mảnh thử thật trả rc 0 dù sổ gốc trùng tên. Thử thêm đúng hình thức gọi bằng biến môi trường, giữ đối chứng bằng cờ. |
| F02 | P2 | `acceptance-observation` | Spec:88–89 · Test:23260–23265,23297–23298 | Ca hàm dùng `None` và `object()` thay cho hàm. Ca hai cửa dùng các lambda cùng `__name__`. Đếm theo cặp tên đăng ký và tên hàm Python vẫn qua 2/2 ca. Hai hàm có tên Python khác nhau đăng ký cùng tên lại cho G1 đạt 1/1, G2 trả tên một lần. Bổ sung cặp hàm thật có tên khác nhau, giữ cả đối chứng chung hàm. |
| F03 | P3 | `acceptance-observation` | Spec:89 · Test:23294–23314 | Sổ sạch chỉ gồm `""` và `"ab"`. Sau lọc giả, G2 cũng chỉ nhận kết quả đã sắp. Ba biến thể sắp lại sổ trong hàm chung, G1 hoặc G2 đều qua 2/2 ca. Thêm sổ sạch không theo thứ tự chữ cái, kiểm thứ tự gọi, thứ tự khóa trả về và sổ đầu vào sau gọi. |
| F04 | P3 | `nghiem-thu-ket-qua-chay` | Spec:89–91 · Test:23268–23277 | Lời khai mọi cách gán lại tên cửa đều làm ca đỏ rộng hơn phép duyệt AST. Gán qua `globals()["ca_dang_ky"]`, import alias và định nghĩa `async def` thứ hai đều lọt phép kiểm cấu trúc. Wrapper qua `globals()` có hành vi sai cũng qua 2/2 ca. Thu hẹp lời khai theo những dạng AST thực kiểm hoặc bổ sung kiểm định danh hàm thực thi. |

### Phản chứng F01

Trong cây thử, thêm vào `nap()` trước câu trả về.

```python
if os.environ.get("PACKET_LOOP_MANH"):
    packet_loop_test.CASES = list(dict(packet_loop_test.CASES).items())
```

Dùng sổ thu nhỏ giữ nhóm `wp1174_*`, thêm bản trùng `wp1174_windows_claim_rejected` và một ca thường thuộc mảnh 2/16.

| Phép đo | T nguyên trạng | T có đột biến |
|---|---|---|
| Hai ca mới | 2/2 | 2/2 |
| `--manh 2/16` | Báo trùng | Báo trùng |
| `PACKET_LOOP_MANH=2/16`, có `PACKET_LOOP_RA` | Báo trùng | **1/1 đạt, rc 0** |

Đã đọc lại JSON mảnh có `rc=0` và đúng một tên ca. Đây là đường vào thực tế của job mảnh CI. Chưa có bằng chứng toàn bộ CI sẽ xanh trong tình huống này vì job gom còn kiểm riêng.

Khi vá, cần cô lập và hoàn nguyên biến môi trường, tránh để fixture ghi đè hiện vật mảnh thật.

### Phản chứng F02

Thay biểu thức tính `trung` bằng biến thể sau.

```python
trung = sorted(
    t for (t, name), n in
    Counter((t, getattr(fn, "__name__", None))
            for t, fn in cases).items()
    if n > 1
)
```

| Phép đo | Kết quả |
|---|---|
| `trung2188_ham` | Xanh |
| `trung2188_hai_cua` | Xanh |
| G1 với `_hong` đứng trước hàm thật cùng tên đăng ký | **1/1 đạt, rc 0** |
| G2 với tên thường trùng | Trả đúng một bản |
| G2 với tên trùng bị lọc trên Linux | Trả không bản nào |

A3 có thể phát hiện biến thể này vì dùng `_hong` khác tên hàm thật. Tuy nhiên A3 không chạy ở CI theo chính Spec:93. Hai ca hồi quy thường trực vẫn bỏ lọt cơ chế đếm sai khóa.

Đo riêng `trung2188_ham` còn xác nhận 2.115 lượt thêm một bản cuối sổ được chia thành 1.057 lượt dùng `None` và 1.058 lượt dùng `object()`. Mỗi tên chỉ nhận một trong hai cách dựng ấy.

### Phản chứng F03 và F04

- Thêm `cases.sort(key=lambda x: x[0])` vào `doi_ten_rieng`, hoặc sắp thứ tự vòng lặp G1, hoặc thay đầu ra G2 bằng `sorted(ten)`. Cả ba biến thể đều xanh 2/2. Sổ đối chứng `z,a,b` thực trả `a,b,z`. Trên sổ Linux, sắp lại trước phân mảnh làm **1.829 ca đổi mảnh**.
- Gán `globals()["ca_dang_ky"] = _wrapper` với wrapper gộp sổ theo điều kiện của F01. Phép kiểm AST và cả hai ca mới đều xanh. Đối chứng gán trực tiếp `ca_dang_ky = len` bị phát hiện đúng.

Không cần biến phép kiểm AST thành bộ phân tích mọi cách Python có thể thay đổi namespace. Cần ghi đúng giới hạn và kiểm hành vi ở những đường thực thi đã cam kết.

## B. Bảng lớp

Nguồn lượt này là `wp2188/dac_ta-1`, SHA `cae163d982ba01fc56bb12196400d931352b7a8c`.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F01, F02, F03 | P2 | Mở | Thử giao diện CI thật, cặp hàm khác tên, sổ sạch không theo thứ tự chữ cái. Các đột biến tương ứng phải đỏ và đối chứng phải xanh. |
| `nghiem-thu-ket-qua-chay` | F04 | P3 | Mở | Đối chiếu từng lời khai cấu trúc với AST và hàm thực thi. Ghi rõ những dạng thay tên chưa đo được. |

**Tổng cộng 2 lớp, 4 finding.** `doi_chieu` rỗng vì đây là lượt đầu của wp2188.

Đối chiếu sáu bản ghi của wp2176 và wp2180 xác nhận hai lớp trên đều được kế thừa với hai lần xuất hiện. Lượt này là lần thứ ba theo ADR-0069 Q3–Q4. Phiên điều phối cần ghi mục sổ `xet_lai_cach_lam` mới neo lượt này cho cả hai lớp trước khi tiếp tục vá. Chưa chạm lần thứ năm. Tỷ lệ hội tụ nội bộ wp2188 hiện là N/A.

### Chạy lại các phản chứng của wp2180 lượt 3

Nguồn tiền nhiệm `6182a79f2f9f6e71a6e1d918933e474afd5b2081`.

| Finding cũ | Kết quả trên bản mới | Bằng chứng tự đo |
|---|---|---|
| F07 | Hết | Gộp cặp giống nhau riêng ở pha đột biến làm ca hai cửa đỏ do sai câu đầu. Với `bo_gap_mui_ten`, bản đột biến vẫn tái hiện tín dụng giết sai khi gọi riêng pha đột biến, còn T nguyên trạng thoát và nêu tên. |
| F12 | Hết | Trả chuỗi thay cho `SystemExit` làm ca mới đỏ. Biến thể G2 trả chuỗi vẫn tái hiện mảnh 0 và 1 đạt 0/0 với tên bị lọc, nhưng đã bị ca mới bắt. |
| F13 | Hết trong hợp đồng mới | Bỏ chốt khi bộ lọc trên hai tên và chỉ một nhóm trùng làm ca cấu trúc đỏ. Giới hạn số lần ở bốn không còn đổi kết quả vì hợp đồng mới chỉ in danh sách tên trùng. |
| F14 | Hết | Tiêm `OSError` khi đọc tệp chia mảnh thu được `_TinDungGia`, `CliSapDo`, nền 0/1 và rc 1. Đặc tả mới đã bỏ cam kết rc 2 của công cụ đo riêng. |

Các phản chứng cũ đã được xử lý. Những biểu hiện mới trong bảng A vẫn thuộc hai lớp nguyên nhân kế thừa.

## C. Đã đo và giới hạn

### Định danh và toàn vẹn

| Hạng mục | Giá trị |
|---|---|
| Reviewed SHA | `cae163d982ba01fc56bb12196400d931352b7a8c` |
| Reviewed tree | `a99a8c006fbcc7b05c5a8631bb5d322eecdcb363` |
| B | `60404e6a4815962d81a3a197362996f137bd251d` |
| Commit thử T | `078fab8339855046bd15e9fe040cf03ebdb19db1` |
| Tree T | `e105c4282992955778a45bd7223bd9d12ab75432` |
| SHA-256 đặc tả | `39098c61473d2a35f8af35daf5a00c971ce34e6997e8e36d0461a31f06496915` |
| SHA-256 bản vá | `7aeb6e33cf00cc717c845090a004225e8c0adf3997b260d55d48a3c99c44dead` |
| SHA-256 bản ghi verdict | `95bddce81b95fd9a85b2d7d301bd02535df6d7f1afe944c73de3f240b26d7315` |

Hai băm đầu vào khớp cả checkout và Git blob. B đúng `origin/master` trong mirror được giao. Nhánh đặc tả và B có lịch sử phân kỳ nên cây thử được dựng trực tiếp từ B.

Snapshot đầu/cuối khớp HEAD, tree, index, diff và băm nội dung tệp kể cả ignored. Không quan sát thấy delta trong checkout review. Phép đo hai mốc không chứng minh lịch sử chưa từng ghi rồi hoàn nguyên.

### A1 và số đếm

`git apply --index` và `git diff --check B T` đều rc 0.

| Tệp | Thêm/xóa | Blob T |
|---|---:|---|
| `packet_loop_test.py` | +120/−0 | `fb618b2635bf4f44ff20d9b29a8902212eea709d` |
| `packet_loop_test_manh.py` | +1/−0 | `4342a5a56b977966c40432a5663c7c2d37ea8aa2` |

Đúng hai tệp, 121 dòng thêm, trong trần ADR-0053.

| Chỉ số | B | T |
|---|---:|---:|
| Ca đăng ký | 2.113 | 2.115 |
| Tên riêng | 2.113 | 2.115 |
| Sau lọc Linux | 2.112 | 2.114 |
| Thuộc 16 mảnh bắt buộc | 2.110 | 2.112 |
| Tổng đột biến | 2.392 | 2.399 |
| Đột biến nhắm kiểm thử | 103 | 110 |

### A2 và A3

- Theo dõi lời gọi động xác nhận 71 ca cũ gọi `chay_suite` lồng. Sáu ca đọc bảng đăng ký hoặc đột biến và `r1187_docs_positive` không gọi lồng. Cộng hai ca mới thành 80.
- Đủ 51 ID đột biến riêng biệt, hiệu đối xứng với tập được chọn rỗng. Phân rã đúng 7 + 42 + 1 + 1. Cả 51 dùng bộ lọc bốn tên.
- Bảy mỏ neo mới đều khớp đúng một vị trí. Đột biến duy nhất sửa thân `chay_suite` nằm ngoài A2 là `m1174_credit_wrapped_crash`, đúng phần khai ngoại lệ.
- Thử chỉ chọn đột biến nhắm kiểm thử cho rc 1 ở bộ chia mảnh dù các dòng giết đột biến đều đạt. Lý do giữ một đột biến sản phẩm trong A2 là đúng.
- A3 trên T đủ sáu đường rc 1 và đúng tên. Đột biến G2 cho `1 file changed`, thông báo `câu đầu của ca_dang_ky` và kết thúc bằng `False`.
- A3b trên B cho `gộp: 1`, `nền: 1/1 đạt`, `rc 0`.

Chưa tìm thấy đường cho hai ca trùng tên thuộc sổ thực nhận của G1 hoặc G2 đạt trên **T nguyên trạng**. Chưa tái hiện được A2 đạt mà thiếu ID trên hai blob đã ghim.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Kết quả |
|---|---|---|
| `passed` | `bash a2` trích nguyên văn, clone mới của T | rc 0, 80/80, 0 bỏ qua, 51/51 đột biến |
| `passed` | `bash a3` và `bash a3b` | Cả hai khối rc 0, đủ bằng chứng dương và âm |
| `passed` | `python3 ops/ci_duong_nhanh_test.py --mot-ca` với ID đầy đủ t100–t103 | Bốn lần rc 0 |
| `passed` | `python3 .claude/dev/idiom_py_test.py` | rc 0, 7 ca, 9 đột biến |
| `passed` | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm |
| `passed` | `python3 .claude/dev/packet_loop.py kiem-verdict …` | rc 0, HỢP LỆ |
| `failed` | Phản chứng F01–F04 | Tái hiện các khoảng trống trong bảng A |
| `failed` | `k2g2156_bo_loc_event`, `k2g2156_bo_schema_prs` | Ba lượt mỗi bên B và T, cùng rc 1 và chữ ký `VẪN XANH`. Xác nhận lỗi nền #2177 |
| `failed` | `ruff check --no-cache --select F` trên hai tệp | Ruff 0.17.8, B và T cùng rc 1, 13 lỗi, không tăng |
| `failed` | Chạy riêng nhóm `wp1174_gate_required_skip` và đột biến liên quan | Nền 1/1, giết đúng `m1174_credit_wrapped_crash`, năm đối chứng sống. Tổng rc 1 do carrier phát hiện nhóm bị xẻ 1/109 |
| `skipped` | A2 | 0 ca |
| `not_run` | Trọn sổ ca, trọn bảng đột biến, launcher_test, selftest, Windows, full mutant audit, CI, Ruff pin/probe | Theo phạm vi lượt review |
| `not_measured` | GitHub trực tuyến, PR và lease hiện hành, miễn neo SHA thật | Review offline, chưa có ứng viên mã hoặc merge chính thức |

`git diff --check HEAD~2 HEAD` trên nhánh đặc tả trả rc 2 vì sáu dòng ngữ cảnh trống trong tệp patch. Cấu hình whitespace của `ci_duong_nhanh.py` trả rc 0. Diff mã B–T sạch.

### Quy trình và lời miễn

- H1 qua `_spec_merge`. YAML có `mission_issue` nguyên 2188, revision 1, generation 1. Đặc tả và lease g2 của wp2159 cùng khai 2159, băm khớp.
- Classifier trả `sensitive` cho từng đường dẫn và cả cặp. Hai OID ADR-0053, ADR-0055 qua kiểm blob, parent và first-parent trên mirror không shallow. Dòng ADR-0069 đúng mẫu.
- `luat_dung`, khai E5 và lịch sử kế thừa phù hợp. Đây là lượt review đặc tả thứ nhất của r1.
- `ai-dang-giu` trên bản dựng từ 212 nhánh remote được cấp trả rc 0 và 0 người giữ cho cả hai đường dẫn. Không xác minh được trực tuyến số 198 nhánh tại thời điểm soạn hoặc PR #1726.
- Fixture K6/K7 trả rc 12 khi thiếu một trong hai dòng miễn, rc 0 khi đủ hai dòng đúng H.
- Fixture D2 với CI master `failure` trả rc 12 khi không miễn hoặc miễn neo H. Miễn đúng M trả rc 0. Đổi thêm `landed=False` vẫn trả rc 0, xác nhận cần giữ điều kiện kiểm riêng tại Spec:46.
- Phạm vi miễn phù hợp nguyên văn chủ kho. Khi ghi hộ cần tuân thủ ADR-0067 và đọc lại comment. CI hậu merge vẫn chạy và kết quả đỏ vẫn phải xử lý.

Không yêu cầu mở rộng sang #2181, #2065 hoặc chạy lại các bước đã miễn.

Môi trường Linux, Git 2.43.0, Python 3.12.3. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `a2df1ac43a6f4121a5d4fe34cea2233f`. Model và effort phục vụ thực tế `KHONG_DO_DUOC` từ receipt hiện có. Sandbox `workspace-write`. Ba cây thử nằm ngoài checkout review. Không đẩy ref hoặc ghi mạng.

## D. Windows theo ADR-0060 M3

1. Diff mã không thuộc làn lưu trữ M8.
2. Khớp `required` vì chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier trên B–T trả `required`, M9 trả `True`. Chủ kho đã miễn CI Windows, phép đo tại máy Windows và full mutant audit theo chỉ thị. Ghi `owner_waived` khi có đúng neo SHA.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE** vì còn hai P2 và hai P3 mở.

KET_LUAN: changes_requested
