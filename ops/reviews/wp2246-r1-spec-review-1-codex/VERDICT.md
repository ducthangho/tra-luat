# Verdict wp2246 r1 — `changes_requested`

**11 finding thuộc 6 lớp, gồm 7 P2 và 4 P3.** Chưa đủ điều kiện approve.

Đã ghi [ket-qua.json](F:/tl-win/session_015Gtxrc8QRTPAKLNxuzaxUG/wp2246/runs/a6157f9b/ket-qua.json), đúng 12 khóa. `kiem-verdict` xác nhận **HỢP LỆ**, rc=0.

## 1. Đối tượng review

| Thuộc tính | Giá trị |
|---|---|
| HEAD | `091c695a5407b73edc2219ad20b236bd4f96c4f1` |
| Tree | `036358af74a1be4d61668336ce4b4b9d98972460` |
| Continuation base | `b890a24b26be7a3602904ea2f1eb4107c1aed50e` |
| SHA-256 đặc tả | `fff97a6aa3bd9972e2efb03c5f8499e3f83f7624d07abf0ea9caf2c7eb076470` |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `a6157f9b704840d8aa9c427f16941b41` |

Đặc tả và năm hiện vật đính kèm khớp băm. HEAD, tree, diff, index, untracked và ignored của workspace giữ nguyên ở hai lần kiểm tra đầu và cuối.

## 2. Đối chiếu M01–M04

Nguồn đối chiếu là review mã wp2195 lượt 1, SHA `e56af527e504456cb6edbcb37838bdeec16efe36`.

| Finding | Phán định | Bằng chứng tự đo |
|---|---|---|
| M01 | **VÁ HỜ** | Đã chặn lỗi `listdir` và `copyfile` ném ngoại lệ. Bản chép rỗng không báo lỗi vẫn được cấp điểm. |
| M02 | **VÁ HỜ** | Tắt điều kiện tiêm đã bị bắt. Giữ dấu nhưng bỏ `OSError` vẫn xanh đủ 14 hàng. |
| M03 | **ĐÃ VÁ THẬT** | Chuỗi cố định, mất lượt đầu, đảo hai thông điệp và mất thông điệp riêng một tên trong nhóm 29 ca đều bị bắt. |
| M04 | **ĐÃ VÁ THẬT** | Ca sạch 205,5 giây không đổi `sys.path` hay môi trường. Nạp lỗi, nạp bộ gốc và B02 đều hoàn nguyên đúng. |

Tỷ lệ đóng hai trong bốn biểu hiện cũ. Theo lớp, chỉ `guard-process-state-leak` đóng trọn trong phạm vi đã đo.

Đây là lượt đầu review đặc tả wp2246 nên `doi_chieu` trong JSON vẫn là `[]` theo ADR-0069 Q5.

## 3. Findings

Các số dòng mã dưới đây thuộc `cay/.claude/dev/packet_loop_test.py` sau khi áp bản vá.

### M01 — P2 — Bản chép sai nội dung vẫn được cấp điểm

**Vị trí** — `_gd_ban_sp`, dòng 9366–9378 và `_gd_kep_canh`, dòng 21968–21974.

Danh sách tên được dùng chung nhưng nội dung tệp kèm chưa được xác minh. Ca canh chỉ so tên.

**Tái hiện** — Cho một lần `shutil.copyfile` trả về bình thường nhưng tạo `launcher.py` rỗng.

| Lượt hỏng | Kích thước tại G | Kích thước tại M₂ | Kết quả |
|---|---:|---:|---|
| G | 0 | 454.465 | `GIET` |
| M₂ | 454.465 | 0 | `GIET` |

Biến thể làm rỗng tệp phụ riêng ở G cũng qua `gd2065_kep_canh`.

**Sửa và kiểm** — Chụp nội dung tệp kèm một lần, xác minh byte đã chép trước khi chạy từng lượt. Cả hai phản chứng phải ra `TIN_DUNG_GIA`, B02 sạch vẫn `GIET`. Tránh phụ thuộc một tên tệp phụ cố định.

Chưa chứng minh đột biến trung tính nhận điểm qua đường này.

### M02 — P2 — Dấu CLI chưa chứng minh đúng sự cố

**Vị trí** — `_GD_CON`, dòng 21800–21807, `_gd_tiem` dòng 21842–21850 và `_gd_kep_mgm` dòng 21888–21891.

Tệp dấu được tạo trước `raise`. Bộ chấm tin sự tồn tại của dấu và tiền tố kết quả chung.

**Tái hiện** — Trong bản nháp, thay riêng `raise OSError(ma, "gd")` bằng:

```python
return b"{}" if ma == 5 else subprocess.CompletedProcess([], 1, b"", b"")
```

| Phép đo | Gốc | Biến thể |
|---|---|---|
| CLI `git_con` | rc 12, lỗi vận chuyển Git | rc 12, `spec_ref_sai` |
| CLI `doc_tep` | rc 12, `OSError` | rc 12, dữ liệu comment khác |
| `gd2065_kep_mgm` | Xanh 14/14 | Xanh 14/14 |
| `gd2065_kep_canh` | Xanh | Xanh |
| `cham2181_khoa` | Xanh | Xanh |

Biến thể chạy 233,7 giây. `_GD_CON` nằm ngoài 15 định nghĩa được khóa băm.

**Sửa và kiểm** — Ghi bằng chứng có cấu trúc tại điểm bắt ngoại lệ, gồm thao tác, loại lỗi và mã lỗi rồi ném lại. Đối chiếu kết quả CLI với đúng đường lỗi. Thêm đột biến giữ dấu nhưng bỏ ngoại lệ cho cả hai đường. Không khóa vào đường dẫn tạm hoặc OID biến động.

### F01 — P3 — Hàng sạch chấp nhận kết quả thiếu khóa

**Vị trí** — `_gd_kep_mgm`, dòng 21885.

`get(ca)` đồng nhất ca vắng với ca trả `None`.

**Tái hiện** — Cô lập hàng `sach`, để bộ chạy hoàn thành rồi bỏ khóa `sr1985_tiem_loi_git` khỏi kết quả. Hàng vẫn `SONG`.

**Sửa và kiểm** — Đòi khóa tồn tại trước khi đọc giá trị. Thêm phản chứng thiếu khóa và giữ đối chứng trả `None` hợp lệ.

### F02 — P2 — A1 không chứng minh đúng byte đã đóng băng

**Vị trí** — Đặc tả dòng 158, 186–189.

`git patch-id --stable` bỏ qua khoảng trắng. `numstat` cũng không phân biệt nội dung cùng số dòng.

**Tái hiện** — Đổi `"gd"` thành `"g d"` ở lệnh ném lỗi. Hai bản đều có patch-id `7aff0f2ada6b7725681a364e5be294a8727813ac`, cùng +352/−12, nhưng tạo hai blob khác nhau.

- Gốc `b7997fbf58e39a3b42b9db2404cf07a57d42d3ff`
- Biến thể `4242443caa916b92583d6f9475993d5185e77efd`

**Sửa và kiểm** — Bổ sung đối chiếu blob ứng viên với blob tạo độc lập từ B và patch đã xác minh băm. Giữ patch-id làm bằng chứng bổ sung. Biến thể trên phải trượt A1.

### F03 — P2 — A2 có hàng đạt khi thiếu M₂

**Vị trí** — `r1/nghiem_thu.py`, dòng 51–63.

Phép chấm so hạng, lượt trúng và tiền tố, không so tổng số lượt thực chạy.

**Tái hiện** — Cô lập hàng `git / sr1985_tiem_loi_git / [1,2]`. Cho phép kẹp trả về sớm khi G đỏ.

| Phiên bản | Số lượt | Lượt trúng | NT |
|---|---:|---|---|
| Gốc | 3 | `[1,2]` | `ok` |
| Bỏ M₂ | 2 | `[1,2]` | `ok` |

**Sửa và kiểm** — Khai số lượt cùng trình tự mong đợi cho mỗi hàng, kiểm riêng các đường kết thúc hợp lệ sau một lượt. Phản chứng bỏ M₂ phải đỏ.

### F04 — P3 — Mỏ neo A3 không duy nhất

**Vị trí** — `r1/nghiem_thu.py`, dòng 66–89.

Phép `assert a in SRC[i:]` chỉ xác minh tồn tại trước `replace(...,1)`.

| Biến thể | Số chỗ khớp trong phạm vi thay |
|---|---:|
| A05 | 9 |
| H03 | 13 |
| H04 | 12 |
| H05 | 7 |

Vị trí đầu tiên hiện phù hợp mục tiêu. Rủi ro xuất hiện khi mã nền đổi thứ tự.

**Sửa và kiểm** — Dùng mỏ neo đủ ngữ cảnh, đòi đúng một chỗ trong phạm vi xác định. Chèn thêm một chỗ khớp trước đích phải khiến NT từ chối chạy.

### F05 — P2 — A4 và A5 chưa xác minh tập ca độc lập

**Vị trí** — `r1/nghiem_thu.py`, dòng 92–119 và `cham_dot_bien` dòng 12878–12901.

**Tái hiện A4** — Giữ nguyên đột biến `gd2065_sp_i`, thay danh sách ca đích bằng `[]` trong bộ nhớ, chạy `NT dot_bien 22 25`.

```text
nền: 2/2 đạt · BỎ QUA: 0
  ok  gd2065_sp_i → giết 0 ca đích · 3 đối chứng khác họ còn sống
TONG: rc=0 · nền xanh trọn: True · 1/1 đột biến ok · thiếu []
```

Lệnh hoàn thành sau 222,7 giây, rc=0.

**Tái hiện A5** — Trong phép thử riêng vị từ nghiệm thu, thay `gd2065_kep_mgm` bằng `sr1985_extra`, cấp kết quả xanh cho tập được chọn. NT chấp nhận 40/40 dù chỉ còn 39 tên gốc.

**Sửa và kiểm** — Ghim danh sách 40 ID và ánh xạ 25 đột biến tới ca đích độc lập với bảng đang đo. Từ chối tập đích rỗng, sai tên, thiếu hoặc thừa. Không chỉ tìm tiền tố dòng `ok`.

### F06 — P2 — A7 và A8 thiếu điều kiện bằng chứng dương

**Vị trí** — Đặc tả dòng 164–167.

A7 dùng điều kiện CI không có check đỏ. Danh sách trống, check bị bỏ qua hoặc kết quả thuộc SHA khác không đủ chứng minh đạt. A8 chưa ghi rõ cách xử lý từng nghĩa vụ thiếu bằng chứng.

**Tái hiện** — Đối chiếu điều kiện văn bản với danh sách check rỗng và check `skipped`. Cả hai đều không có check đỏ, trong khi Protocol §10.2.3 không chấp nhận.

**Sửa và kiểm** — Đòi đủ danh sách check bắt buộc, kết quả thành công trên đúng SHA, run và attempt. Tách Windows local, Windows CI và full mutant audit. Thử thiếu từng check, sai SHA và miễn sai phạm vi. Giữ nguyên nghĩa vụ hiện hành của ADR-0060.

### F07 — P2 — Thiếu hiện vật kiểm đếm lớp kế thừa

**Vị trí** — Đặc tả dòng 207–224.

Kho giao review chỉ có `verdict_lop.json` của `wp2195 ma-1`. Không có ba bản `dac_ta-1` tới `dac_ta-3` hoặc bảng kế thừa nguồn để tự kiểm đủ bảy lớp.

**Tái hiện** — `git ls-files` và `git rev-list --objects` không tìm thấy các bản đặc tả và verdict tương ứng trong lịch sử được cấp.

**Sửa và kiểm** — Đưa các verdict nguồn cùng hồ sơ kế thừa vào bundle review, hoặc cấp ref chứa chúng. Dựng lại bảng đếm theo cặp `(loai, luot)` của ADR-0069 Q3–Q4. Không đếm M02 và M03 thành hai lượt.

Chưa kết luận bảy con số sai. Hiện chưa đủ bằng chứng để xác nhận chúng.

### F08 — P3 — Một số lời khai không khớp phép đo

**Vị trí** — Đặc tả dòng 49, 163, 169 và `r1/ket-qua-linux.txt`.

- Mã sau vá có năm dòng chứa chuỗi `.glob(`, trong đó AST nhận ba lời gọi thực. Không tìm thấy lời gọi trực tiếp trên đường chấm hai nhóm mục tiêu.
- Ruff 0.17.8 trả rc=1 trên cả B và cây đã vá, mỗi bên 13 lỗi. Hiệu đa tập sau chuẩn hóa bằng không.
- Tệp Linux có tổng nghiệm thu và kết quả phá thử, thiếu đầu ra riêng đủ để xác nhận toàn bộ lời khai A1 và mã thoát Ruff.

**Sửa và kiểm** — Ghi rõ phương pháp đếm, phân biệt rc lệnh lint với rc phép so delta và lưu đầu ra từng lệnh. Chạy lại trình trích số trên chính hiện vật đóng băng.

### F09 — P3 — Commit đặc tả không qua kiểm tra khoảng trắng

**Vị trí** — `noi-dung-r1.patch`, dòng 15, 16, 35, 36, 119, 142, 143, 161, 162, 417, 418.

`git diff --check HEAD^ HEAD` trả rc=2 tại 11 dòng ngữ cảnh trống chỉ chứa dấu cách.

**Sửa và kiểm** — Chuẩn hóa riêng các dòng ngữ cảnh trống trong patch và cập nhật băm hiện vật. Đã thử trong scratch, bản chuẩn hóa áp thành công và tạo đúng byte của tệp ứng viên. Kiểm lại `git diff --check` trên revision mới.

## 4. Bảng lớp

Nguồn chung là `wp2246 / dac_ta-1`, HEAD nêu tại mục 1.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `clamp-companion-copy-integrity` | M01 | P2 | Mở | Lỗi chép và sai byte ở cả G, M₂ |
| `guard-clamp-test-coverage` | M02, F01 | P2 | Mở | Giữ dấu nhưng bỏ lỗi, thiếu khóa kết quả |
| `acceptance-observation` | F02–F06 | P2 | Mở | Sai blob, thiếu lượt, neo trùng, đích rỗng, thiếu check |
| `review-history-evidence` | F07 | P2 | Mở | Tự dựng lại bảng kế thừa từ verdict nguồn |
| `spec-evidence-accuracy` | F08 | P3 | Mở | Đếm và đối chiếu lại từng lời khai |
| `patch-context-whitespace` | F09 | P3 | Mở | Diff sạch và blob sau áp không đổi |

Theo bảng kế thừa r1, `guard-clamp-test-coverage` và `acceptance-observation` đều tới lần xuất hiện thứ ba. **Cần checkpoint và mục sổ `xet_lai_cach_lam` mới** theo ADR-0069 Q4, Q6 trước khi tiếp tục vá.

Tỷ lệ hội tụ trong chuỗi review đặc tả wp2246 hiện là `N/A` vì đây là lượt đầu.

## 5. Bằng chứng tự đo

Windows 11, Python 3.12.10, `-B`, `PYTHONUTF8=1`, `TEMP` và `TMP` trỏ `nhap`. Các script phản chứng nằm tại [nhap](F:/tl-win/session_015Gtxrc8QRTPAKLNxuzaxUG/wp2246/nhap).

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse`, snapshot đầu/cuối | 0 | Khớp SHA/tree, workspace sạch |
| `git patch-id --stable`, `git apply --numstat` | 0 | Đúng patch-id, một tệp +352/−12 |
| `evidence.py` | 0 | Áp độc lập lên B, byte trùng `cay`, classifier `sensitive` |
| `check.py` | 0 | 2.495 mỏ neo của 2.446 đột biến đều duy nhất, chín ca lân cận xanh |
| `m1.py`, `copycheck.py` | 0 | Tái hiện và kiểm biến thể M01 |
| `m2.py`, `full.py`, `extra.py` | 0 | Xác nhận M02, M04 và giới hạn khóa băm |
| `m3.py`, `sach.py` | 0 | Xác nhận M03 và F01 |
| `a2.py`, `ntcheck.py`, `empty.py` | 0 | Tái hiện nghiệm thu thiếu quan sát |
| `NT bien 5 25` | 0 | B02 đạt 1/1 |
| `real.py 0 1 2 3 4` | 0 | Năm đột biến đúng đích, ba đối chứng xanh mỗi lần |
| `loi_ruff_ci()` | 0 | Ba phép kiểm hợp đồng, không lỗi |
| Ruff 0.17.8 `check --no-cache --select F` | 1/1 | 13/13 lỗi nền, delta rỗng |
| `git diff --check HEAD^ HEAD` | 2 | 11 dòng khoảng trắng |
| `packet_loop.py kiem-verdict` | 0 | JSON hợp lệ |

Đã kiểm thêm 25 đột biến mới gồm 21 đột biến giàn và bốn đột biến sản phẩm. Bảng phá thử có 67 mục riêng biệt, 66 mục làm đỏ ít nhất một ca canh theo hiện vật Linux. Bốn hàm được khai giữ nguyên thực sự khớp nguồn nền.

Các lần dựng phản chứng ban đầu thiếu fixture hoặc chọn sai hàm đã được sửa trong scratch và chạy lại.

## 6. Trần, phạm vi và phần chưa đo

- **Write set** đúng một tệp `.claude/dev/packet_loop_test.py`. Không phát hiện thay đổi E4 hay E5 trong bản vá.
- **Trần kích thước** đạt 6 tệp/450 dòng theo ADR-0053 nếu mốc hiệu lực được xác nhận đầy đủ. Hai OID ADR-0053 và ADR-0055 có đúng quan hệ giới thiệu tệp và nằm trên first-parent của mốc `260a1aff` có sẵn.
- **Trần review** chịu ADR-0069 Q2 và các trần thấp hơn còn hiệu lực.
- **Windows required** theo ADR-0060 M3. Bước 1 không khớp, bước 2 khớp vì sửa `.claude/dev/**` và đặc tả khai `windows: required`. M9 bắt buộc `full_mutant_audit`. Không kế thừa miễn của #2195.

**KHÔNG ĐO ĐƯỢC** — `origin/master` vừa fetch, lịch sử đầy đủ wp2195, quyền cấp lease và quyết định trực tuyến, model/effort thực phục vụ. Git tại `cay` từ chối vì ownership khác nhau. Tôi đã kiểm byte bằng cách áp độc lập bản vá vào scratch, không thay cấu hình trust.

**`not_run`** — Trọn bộ A2–A5 trên Windows, 67 phép phá thử độc lập, M3 đầy đủ, selftest, full mutant audit và CI. Không có cơ sở ghi các phép này là `passed`.

**`skipped`** — Không dùng kết quả bỏ qua làm bằng chứng đạt.

Không sửa workspace, không commit vào kho, không gọi mạng hoặc agent khác.

KET_LUAN: changes_requested
