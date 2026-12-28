# Review đặc tả WP2072 r3 — lượt 4

**Đề nghị sửa trước khi đóng băng.** Cả năm finding lượt trước đã được vá thật. Phát hiện thêm một P2 về định danh Executor và một P3 về việc chép ngưỡng dừng.

| Mức | Còn mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 1 |
| P3 | 1 |

## 1. Mốc review

| Trường | Giá trị |
|---|---|
| Packet | `wp2072`, revision 3, generation 1 |
| reviewed_sha | `28744acde1d4c349d3517f4121a175ccd1e97334` |
| reviewed_tree | `a2139fe1323bd0188c0ecd9e73e853599f8180a3` |
| Baseline | `125fca1122cca342f62256484c9a2b18934fd5e0` |
| SHA lượt trước | `115225a7967f7270d9e321cc0e83c1fe08d96fc7` |
| spec_sha256 | `6e848f80bb181080c68e82ee41bab1c32505ca523b7081bdf16ea78c3e531ba2` |
| Run | `481bfa0f3554470c8926ae54a0cea5a3` |
| Provider | `openai_codex`, họ `openai` |
| Execution surface / transport | `codex_cli` / `machine` |
| Model | GPT-6 theo nhận dạng phiên. Model ID phục vụ và effort độc lập `KHONG_DO_DUOC` |
| Môi trường | Windows, Python 3.12.10, Git 2.56.0.windows.4, Ruff 0.17.8 |
| Sandbox | `workspace-write` |
| Review Class | `sensitive` |

Đã đối chiếu 11/11 tệp của diff đặc tả với blob tại exact SHA. Ba băm công bố của patch, `kiem.py` và `ca.py` đều khớp.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `ops/specs/wp2072/review/dac-ta-3/VERDICT.md` và `verdict_lop/dac_ta-3.json`. Số dòng của sáu tệp thi công dưới đây tính trên bản đã áp patch.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F03 | `ranh-gioi-bo-nang` | **ĐÃ VÁ THẬT** | Import `packet_loop_test_manh`, đối chiếu bộ lọc Linux và gọi `chia(ids,16)`, rc 0. Thu được 2.047/2.049 ID, đúng hai ca dài bị loại. `ca.py` đạt 157/157, gồm hai ca `r1187_*`. |
| F04 | `luat-cu-truoc-review` | **ĐÃ VÁ THẬT** | Đọc `gate-targeted.md:12–16,24,29` và `gate.md:44–82`. Đã tách đường chạy đủ, chạy riêng cổng thiếu và chạy lại evidence sai identity. |
| F07 | `chuyen-tiep-trang-thai` | **ĐÃ VÁ THẬT** | `git diff --cached -U0 -- docs/PROTOCOL_DA_PHIEN.md`, rc 0. §10.2.3:1200–1203 đã tách lỗi local trước push đầu khỏi CI sau push. `_inv_kiem_protocol()` trả `[]` trên đủ bảy đơn vị khóa. |
| F10 | `can-cu-so-do` | **ĐÃ VÁ THẬT** | Đọc TSV bằng Python và đối chiếu `git log --first-parent --diff-merges=first-parent --name-only`, rc 0. Có 104 nhánh riêng, 9 đỏ, loại đúng hai PR đã xác định. Quy tắc đếm mẫu tương lai đã đồng nhất. Phần REST chưa đo độc lập được ghi riêng bên dưới. |
| F11 | `phan-vai-worker-va-phat-hanh` | **ĐÃ VÁ THẬT** | `CLAUDE.md:37–39` khớp §9. Chạy `release-manifest`, `release-verify --strict` và đối chiếu `git ls-files -z`, cả ba rc 0. Đủ 190 đường dẫn, không có tệp ngoài Git. Hai tệp canonical không đổi. |

### Kiểm tra sáu lớp đã đóng

| ID | class_slug | Kết quả |
|---|---|---|
| F01 | `a1-nguon-doi-chieu` | Giữ đóng. `kiem.py:43–49` gắn băm đúng tên patch và kiểm nguyên dòng duyệt r3. |
| F02 | `t2-dieu-kien-day` | Giữ đóng. ADR-0072:16–17,23–27 giữ hợp đồng kết quả từng cổng và chặn khi thiếu evidence. |
| F05 | `ci-sai-thoi-diem` | Giữ đóng. `ci.yml:357–398` khớp phạm vi sinh evidence selftest tại `gate-targeted.md:17–29`. |
| F06 | `doi-chung-ma-nen` | Giữ đóng. ADR-0072:37–46 giữ nhóm nhỏ nhất gọi được và các ngoại lệ đo cặp bắt buộc. |
| F08 | `nghiem-thu-thieu-dau-duong` | Giữ đóng. `kiem.py` có năm phép kiểm. A2 có marker, A3 có ba mốc, A4 khớp năm check và bốn mốc provenance. |
| F09 | `nguon-hieu-luc-va-tham-quyen` | Giữ đóng. Đối chiếu ADR-0062 N3–N4, ADR-0067, hook và đặc tả:134–136. E5 và giới hạn E2 được giữ đúng. |

F12 dưới đây thuộc lớp định danh provider riêng. Các biểu hiện cũ của F09 không tái diễn.

## 3. Findings còn mở

### F12 · P2 · `dinh-danh-provider-executor`

**`ops/specs/wp2072-r3.md:24`**, `docs/PROTOCOL_DA_PHIEN.md:237,244–246,343–347`, `ops/lease_publish.py:120–129,175–185,213–215`, `.claude/dev/packet_loop.py:92–101,112–121,820`.

Đặc tả khai:

```yaml
executor: antigravity
reviewer: codex
environment: cloud
```

Theo schema §3.2, `executor` nhận định danh provider. `antigravity` là giá trị của trường `execution_surface`. Provider tương ứng là `google_antigravity`.

**Bằng chứng tự đo**

Dùng `python -B` đọc nguyên khối YAML của đặc tả bằng `yaml.safe_load`, rồi đối chiếu các hằng và gọi hai hàm kiểm hiện hành.

| Phép kiểm | rc | Kết quả |
|---|---:|---|
| Đối chiếu `lease_publish.PROVIDERS` và `packet_loop.PROVIDERS` | 0 | Cả hai đều có `claude`, `codex`, `google_antigravity`, `deepseek` |
| `lease_publish._kiem_provider_identity(spec)` | 8 | `provider không hợp lệ: 'antigravity'` |
| `packet_loop._identity(spec["executor"])` | 2 | `provider phải thuộc ('claude', 'codex', 'google_antigravity', 'deepseek')` |
| `packet_loop._identity(spec["reviewer"])` | 0 khi kiểm riêng | `codex`, họ `openai` |

Đã kiểm cả bảng alias tại `lease_publish.py:179`. Bảng không ánh xạ `antigravity` sang `google_antigravity`.

Đây là phép kiểm trực tiếp các hàm định danh, chưa phải thao tác cấp lease. Nếu người điều phối chép nguyên trường Executor sang lease hoặc state, bộ kiểm sẽ từ chối. Nếu tự thay giá trị lúc cấp lease thì phát sinh sai khác với đặc tả đã đóng băng.

**Đề nghị sửa**

```yaml
executor: google_antigravity
reviewer: codex
environment: cloud
```

Giữ nguyên quyết định giao Antigravity thi công. Lease và evidence khai `execution_surface: antigravity`, `transport: machine/local` và họ model thực tế theo §3.2.

**Kiểm đóng lớp.** Đọc lại YAML từ exact SHA mới, đối chiếu cả hai bảng provider, kiểm tương thích bộ ba provider/surface/transport và khai báo họ model thực chạy. Không cần sửa mã validator hoặc mở rộng write set thi công.

### F13 · P3 · `sao-chep-nguong-lop-lap`

**`ops/specs/wp2072-r3.md:147`**, `docs/adr/0069-dung-som-vong-va.md:39–40,64–75`.

Dòng 147 chép lại hai ngưỡng điều hành của Q4. ADR-0069 quy định các con số trần và ngưỡng lớp lặp chỉ nằm tại nguồn Q2, Q4.

**Bằng chứng tự đo**

`rg -n 'ADR-0069|xet_lai_cach_lam|thứ (ba|năm)' ops/specs/wp2072-r3.md` và `Get-Content docs/adr/0069*.md` cho thấy:

- Dòng 143–145 ghi số lần xuất hiện thực tế của các lớp. Đây là dữ liệu lịch sử cần giữ.
- Dòng 147 quy định lại ngưỡng cho những lượt tiếp theo.

Hai ngưỡng hiện chép đúng, nên chưa làm thay đổi quyết định dừng. Xếp P3.

**Đề nghị sửa.** Giữ số liệu lịch sử, thay dòng 147 bằng con trỏ tới ADR-0069 Q3–Q4 và Q6.

**Kiểm đóng lớp.** Quét các đoạn quy định trần và ngưỡng trong đặc tả, phân biệt chúng với số liệu lịch sử đo được.

## 4. Kiểm tra văn bản sau áp patch

Đã đọc sáu tệp sau khi áp patch trong bản sao tạm ngoài checkout review.

### 4.1. Ba tình huống T2 và lane worker

| Tình huống | Đường xử lý mới | Đánh giá |
|---|---|---|
| Chưa có evidence hợp lệ | Chạy đủ `/gate` | Đạt |
| Selftest hợp lệ, thiếu cổng khác | Chạy riêng từng cổng thiếu, giữ rc và marker | Đạt |
| Selftest sai identity | Bỏ evidence của cổng ấy, chạy lại theo bước 3 | Đạt |
| Đặc tả bắt buộc cùng invocation | Chạy lại trọn invocation | Đạt |
| Worker sửa nội dung thuộc gói | Sinh manifest tạm ngoài kho và kiểm tracked paths | Đạt |
| Phát hành/land | Giữ kiểm manifest committed | Đạt |

Các kết luận về trình tự dựa trên đối chiếu văn bản và hợp đồng lệnh. Không chạy full `/gate`.

### 4.2. Worker, phát hành và chuyển trạng thái

- `CLAUDE.md:33–39` đã tách trách nhiệm cập nhật changelog và manifest cho phiên phát hành/land.
- `PROTOCOL:1057–1064,1238,1431` thống nhất T1, T2 với ngoại lệ của ADR-0072.
- `PROTOCOL:1200–1203` không còn tiêu thụ lượt push thêm cho lỗi local trước push đầu.
- ADR-0072:56–59 giữ ngoại lệ packet chạy state, phù hợp `packet_loop.py:232`, nơi `accepted` không có cạnh đi ra.
- Bảy đơn vị K01–K07 còn nguyên. `doctrine-scan` và `_inv_kiem_protocol()` đều xác nhận.

## 5. Số liệu và phạm vi CI

### 5.1. Mẫu nền

Đếm trực tiếp từ `ops/specs/wp2072/so-lieu.tsv` bằng `csv.DictReader`, rc 0.

| Chỉ số | Kết quả |
|---|---:|
| Dòng dữ liệu | 104 |
| Nhánh riêng biệt | 104 |
| Run riêng biệt | 104 |
| Thành công | 95 |
| Thất bại | 9 |
| Đỏ ở bộ test | 8 |
| Đỏ selftest | 1 |
| Tỷ lệ đỏ | 8,65% |

Đối chiếu lịch sử first-parent của B tìm được 94 PR trong quần thể 106 nhánh ban đầu.

- 92 PR còn trong TSV đều có tệp ngoài bốn tiền tố sổ sách.
- `git diff --name-status 1d6cf71^1 1d6cf71`, rc 0, xác nhận #1787 chỉ có ba tệp lease và một tệp đặc tả.
- `git diff --shortstat a47f405c^1 a47f405c`, rc 0, kết hợp danh sách đường dẫn xác nhận #1799 chỉ có 15 tệp `ops/land/`.
- Năm PR trộn mã và hồ sơ trong phần đo được vẫn nằm trong mẫu.

Không xác minh độc lập được diff qua REST của 12 nhánh còn lại.

Mốc `9/104` khớp đặc tả:59–61 và ADR-0072:8–10,68–70. Mẫu 20 nhánh tương lai dùng cùng tiêu chí diff và đếm từng nhánh. Một nhánh đỏ tương ứng 5%, hai nhánh đỏ tương ứng 10%. Điều kiện xét lại bắt đầu từ hai nhánh đỏ.

### 5.2. `ca.py` và phân hoạch PR

| Nhóm | B | Sau áp |
|---|---:|---:|
| `adr_song_*` | 40 | 40 |
| `doctrine_scan_*` | 17 | 17 |
| `doctrine_inv_*` | 98 | 98 |
| Hai ca tài liệu `r1187_*` | 2 | 2 |
| Tổng ID riêng biệt | **157** | **157** |

SHA-256 của danh sách ID sắp xếp, ghép bằng LF, giống nhau ở hai cây.

```text
7213cbec3e53c04319d4df36d67331d3d2255ce6058183d355ffa388f95fa002
```

`python -B ca.py`, rc 0:

```text
nhóm rỗng: []
ca bổ sung thiếu: []
CA: 157/157
```

Đối chiếu bộ lọc nền tảng tại `packet_loop_test.py:16276–16295` và gọi hàm phân hoạch thực tế:

| Phạm vi | Số ca |
|---|---:|
| Đăng ký thô trước lọc nền tảng | 2.050 |
| Theo điều kiện Linux | 2.049 |
| Hợp 16 mảnh PR Ubuntu | 2.047 |
| Hai ca dài ngoài PR | 2 |
| Bảng `MUTANTS` | 2.221 |
| Đăng ký khả dụng trên Windows hiện tại | 1.930 |

Hai ca ngoài PR đúng là `wp1303_target_human_chain` và `wp1303_target_supported_pairs`.

Phép đếm Linux được tái lập từ điều kiện chọn ca trong mã trên máy Windows. Chưa chạy workflow Linux. Workflow đêm:3–9,16–18,42–45 khớp phạm vi đặc tả.

## 6. Kết quả chạy độc lập

Tree sau áp patch, còn nguyên ba trường chờ duyệt:

```text
2a2699efb96b46e05554be6578850327714e5386
```

| Lệnh / phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `git apply --check van-ban.patch` | 0 | Áp sạch |
| `git apply --index van-ban.patch` | 0 | Đúng sáu tệp |
| `git diff --cached --check` | 0 | Sạch |
| `git diff --cached --numstat` | 0 | +116/−25 |
| `git read-tree B`, `git apply --cached`, `git write-tree` với index riêng | 0 | Cùng tree sau áp |
| `packet_loop.py adr-song --root .` | 0 | 70/70 → 71/71 |
| `packet_loop.py doctrine-scan --root .` | 0 | 21 tệp mỗi cây, 0 vi phạm |
| `scripts/tl.py doc-claims-check --strict --json` | 0 | 137 → 138 tệp, `ok=true`, 0 cờ cứng, 393 cảnh báo mỗi cây |
| `python -B ca.py` | 0 | 157/157 |
| `python -B .claude/dev/idiom_py_test.py` | 0 | 5/5 khả dụng, 2 skipped, 9 mutant, `TỔNG: ĐẠT` |
| `loi_ruff_ci()` | 0 | `([], 3)` |
| `ruff check --no-cache --select F` trên `kiem.py`, `ca.py` | 0 | `All checks passed!` |
| `ruff check --no-cache --select F scripts/tl.py` | 1 | 12 F821 có sẵn, delta 0 |
| `release-manifest --root . --out <tam> --json` | 0 | `ok=true` |
| `release-verify <tam> --root . --strict --json` | 0 | `ok=true` |
| Đối chiếu manifest với `git ls-files -z` | 0 | 190 tệp, 0 thiếu |

Hai ca idiom bị bỏ qua là `ba_nen_path` và `doi_chung_dong`, do cần POSIX và `/bin/bash`. Không tính hai ca này là passed.

Ruff trên `scripts/tl.py` trả rc 1 ở cả hai phép đo. Hai báo cáo có cùng SHA-256, blob `scripts/tl.py` cũng không đổi. Đạt tiêu chí delta của `CLAUDE.md:20–25`, nhưng bare lint tuyệt đối vẫn failed.

### A1, A4 và phân loại

- `kiem.py:43–67` duy trì năm phép kiểm, ba trường thay thế xuất hiện đúng một lần mỗi trường. Băm patch gắn với đúng đường dẫn.
- `CHECK_BAT_BUOC` có đủ năm check được A4 nêu. Bốn mốc provenance khớp §10.2.2.
- Hai OID khai báo ADR-0053 và ADR-0055 có trong lịch sử first-parent của B.

Đã gọi classifier thực tế, rc 0.

| Phạm vi | Review Class | Windows M3 | M9 |
|---|---|---|---|
| Diff thi công sáu tệp | `sensitive` | `not_required`, bước 3 | Không bắt buộc |
| Diff đặc tả 11 tệp | `sensitive` | `required`, bước 2 | Chạm M9 nếu đi qua PR |

`phan_loai_packet_loop` trả `chay` cho diff thi công và nhận diện bốn tệp phụ thuộc. Sáu đường dẫn khớp hoàn toàn write set.

## 7. Bảng lớp

Đếm theo ba bản ghi `verdict_lop.v1` đã kiểm và lượt hiện tại, giữ nguyên lịch sử qua các revision.

| Lớp (`class_slug`) | Số lượt đã xuất hiện | Finding lượt này | Mức cao nhất còn mở | Trạng thái |
|---|---:|---|---|---|
| `ranh-gioi-bo-nang` | 3 | — | — | Đóng |
| `luat-cu-truoc-review` | 3 | — | — | Đóng |
| `chuyen-tiep-trang-thai` | 3 | — | — | Đóng |
| `can-cu-so-do` | 3 | — | — | Đóng |
| `phan-vai-worker-va-phat-hanh` | 1 | — | — | Đóng |
| `dinh-danh-provider-executor` | 1 | F12 | P2 | Mở |
| `sao-chep-nguong-lop-lap` | 1 | F13 | P3 | Mở |

Sáu lớp đã đóng trước lượt 4 không tái mở, nên không thêm vào bảng theo ADR-0069 Q5.

### Hội tụ và điều kiện dừng

- Năm lớp mở đầu lượt, năm lớp được xác minh đã vá thật.
- Tỷ lệ hội tụ `|F|/|U| = 5/5 = 100%`.
- Hai lớp mới, hai finding. Không có lớp tái mở.
- Không phát sinh lần xuất hiện thứ tư của bốn lớp từng lặp ba lần.
- Chưa chạm điều kiện dừng cứng do tỷ lệ hội tụ.

Revision 3 là revision thứ ba đã qua review. Nếu cần revision thứ tư, điều phối phải áp ADR-0069 Q3 về thu hẹp hoặc tách. Reviewer không tự cấp thêm revision, lời gọi hoặc ngoại lệ.

## 8. Giới hạn xác minh

- **Passed** — kiểm băm, áp patch, write set, scanner tài liệu, 157 ca A2, Ruff contract, lint hai script và manifest tạm.
- **Failed** — F12, F13 theo mức đã ghi. Bare Ruff trên `tl.py` còn 12 lỗi nền, delta 0.
- **Skipped** — hai ca idiom phụ thuộc POSIX.
- **Not run** — selftest trọn bộ, bộ nặng, Windows gate chính thức, full mutant audit, A1 dương với comment thật, A3, A4 và LIVE.
- **Not measured** — nội dung thực tế của `#issuecomment-8127276680`, lease và closure thi công, REST độc lập, CI trên T, model ID và effort phục vụ.

Checkout review giữ nguyên HEAD, tree và SHA-256 của index đầu–cuối. `git diff --exit-code` và `git diff --cached --exit-code` đều rc 0. Không có thay đổi tracked, untracked hoặc ignored quan sát được.

Không commit, không ghi GitHub, không gọi mạng. Bản sao tạm ngoài kho còn tại `C:\Users\ThangHD\AppData\Local\Temp\wp2072-481bfa0f-r4` vì hệ thống phê duyệt từ chối yêu cầu dọn thư mục.

**Kết luận:** Năm lớp cũ đã đóng. Cần sửa định danh Executor trước khi đóng băng đặc tả.

KET_LUAN: changes_requested
