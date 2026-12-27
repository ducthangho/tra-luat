# Review đặc tả WP2072 r2 — lượt 3

**Đề nghị sửa trước khi đóng băng.** Còn 5 finding P2, gồm 4 lớp kế thừa và 1 lớp mới. Không có P0 hoặc P1.

Revision 2 đã khắc phục hai lỗi P1 của lượt trước. Ba quyết định của chủ kho được giữ nguyên. Các vấn đề còn lại liên quan đến phạm vi kiểm thử, đường thi công của worker, xử lý lỗi trước push và độ chính xác của số liệu.

## 1. Mốc review

| Trường | Giá trị |
|---|---|
| Packet | `wp2072`, revision 2, generation 1, Issue #2072 |
| reviewed_sha | `115225a7967f7270d9e321cc0e83c1fe08d96fc7` |
| reviewed_tree | `f08bcde55f5eebd4f7bf2f3a63c8e61da50377fa` |
| Baseline | `125fca1122cca342f62256484c9a2b18934fd5e0` |
| SHA lượt trước | `661bf659bb9dee387b9860871441b24d6091a6a5` |
| spec_sha256 | `479baa030c6da5b51aeeb52353b5b7198119b83dfb184df22df599b2612a5c35` |
| Run | `073c795d0bb54c4ab697e77a6d5e784d` |
| Provider | `openai_codex`, họ `openai` |
| Execution surface / transport | `codex_cli` / `machine` |
| Model | GPT-6 theo nhận dạng phiên. Model ID phục vụ và effort độc lập `KHONG_DO_DUOC` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, `core.abbrev=7` |
| Review Class | `sensitive` |

Đã đối chiếu cả chín tệp của diff đặc tả với blob ở exact SHA bằng `git cat-file blob` và `cmp`, rc 0. Ba băm công bố của patch, `kiem.py` và `ca.py` đều khớp.

Đây là review đặc tả trước đóng băng. Chưa có bằng chứng để xác nhận lease thi công, B lúc cấp lease, T thực tế hay comment duyệt băm.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Số dòng của sáu tệp thi công dưới đây tính trên bản đã áp patch.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `a1-nguon-doi-chieu` | **ĐÃ VÁ THẬT** | `sed -n '37,70p' ops/specs/wp2072/kiem.py` xác nhận kiểm nguyên dòng bằng `re.split(r"\r?\n", ...)`, đếm đúng một lần. Khớp quy ước tại `packet_loop.py:3485`. |
| F02 | `t2-dieu-kien-day` | **ĐÃ VÁ THẬT** | ADR-0072:15–16,22–26 đã bỏ bảng quyết định chung. Đối chiếu `gate.md:56–77` và PROTOCOL:1146–1164 cho thấy giữ hợp đồng kết quả riêng, yêu cầu bằng chứng dương và disposition cho mục thiếu. |
| F03 | `ranh-gioi-bo-nang` | **VÁ HỜ** | Import `packet_loop_test.CASES` trên B và cây sau áp cho cùng 155 ID. `ca.py` đạt 155/155. Tuy nhiên phép chia 16 mảnh của PR chỉ nhận 2.047/2.049 ca đăng ký, trái lời khai trọn bộ. |
| F04 | `luat-cu-truoc-review` | **VÁ HỜ** | `rg -n 'selftest\|T2\|fallback\|CHANGELOG'` trên các điểm gọi cho thấy ngoại lệ Q2 đã được dẫn. Đường fallback `/gate` vẫn bắt chạy lại selftest đã có evidence hợp lệ. |
| F05 | `ci-sai-thoi-diem` | **ĐÃ VÁ THẬT** | `sed -n '354,398p' .github/workflows/ci.yml` khớp PROTOCOL:1077–1083 và `gate-targeted.md:15–16,27`. Đã xử lý PR, đường nhanh và điều kiện identity. |
| F06 | `doi-chung-ma-nen` | **ĐÃ VÁ THẬT** | ADR-0072:36–45 đã cho chạy nhóm nhỏ nhất chứa ca không gọi riêng được. Đối chiếu `scripts/tl.py:1236–1245,1333–1334` xác nhận harness nguyên khối được xử lý. |
| F07 | `chuyen-tiep-trang-thai` | **VÁ HỜ** | `packet_loop.py:232,1305` xác nhận `accepted` không có cạnh quay về. Ngoại lệ state và mốc hiệu lực đã thống nhất, nhưng PROTOCOL:1200–1201 vẫn dẫn lỗi selftest local sang §12(b). |
| F08 | `nghiem-thu-thieu-dau-duong` | **ĐÃ VÁ THẬT** | Kiểm AST của `kiem.py` cho ba phép kiểm khởi tạo và hai lần `append`. A1 đòi đúng năm dòng. A2 giới hạn đúng bảy đơn vị khóa. A3 đã đặt comment ghi ba mốc sau push. |
| F10 | `can-cu-so-do` | **VÁ HỜ** | `awk` tái lập `106 10 1 8`. Tám vị trí cổng khớp bảng mới. Đối chiếu lịch sử Git phát hiện ít nhất hai nhánh chỉ sửa hồ sơ vẫn nằm trong mẫu nền. |

**F09 — `nguon-hieu-luc-va-tham-quyen` — giữ đóng.** Đã đối chiếu ADR-0062 N3–N4, ADR-0067:41–55, `.githooks/pre-push:365–372`, `duyet_truoc_push.py:37–48` và đặc tả:128–132. Q4 giới hạn đúng nhánh sổ sách, mô tả hook đúng khả năng thực tế và các nghĩa vụ E5 vẫn được giữ.

## 3. Findings còn mở

### F04 · P2 · `luat-cu-truoc-review`

**`ops/specs/wp2072/van-ban.patch:25–38,119–140,233–236`**, `.claude/commands/gate-targeted.md:12–14,22,27`, `.claude/commands/gate.md:27,44–66`.

Ngoại lệ Q2 cho phép dùng lại lượt selftest chạy trước approve khi đủ identity. `gate-targeted.md` cũng yêu cầu chỉ chạy các cổng còn thiếu. Tuy nhiên, cùng tài liệu này bắt chạy `/gate` khi cần fallback hoặc cần chứng cho các cổng khác.

**Bằng chứng tự đo**

- `sed -n '12,27p' .claude/commands/gate-targeted.md` cho cả hai chỉ dẫn trên.
- `sed -n '27,82p' .claude/commands/gate.md` cho script bắt buộc chạy nguyên văn, gọi vô điều kiện tám cổng, trong đó dòng 56 chạy selftest.
- `sed -n '1066,1083p;1161,1164p' docs/PROTOCOL_DA_PHIEN.md` xác nhận thay đổi gate policy thuộc diện fallback full và bằng chứng đã đạt trên đúng identity được giữ.

Khi một worker đã chạy selftest theo ngoại lệ Q2 và chỉ còn thiếu cổng khác, làm đúng script `/gate` sẽ lặp lại selftest. Đây là tình huống áp dụng trực tiếp cho thay đổi gate policy.

**Đề nghị sửa.** Trong `gate-targeted.md`, quy định đường fallback khi đã có một phần evidence hợp lệ. Chỉ rõ cách chạy riêng những cổng còn thiếu, giữ kiểm rc và marker của từng cổng. Giữ ngoại lệ khi tiêu chí thực sự đòi cùng invocation.

**Kiểm đóng lớp.** Đối chiếu ba trường hợp chưa có evidence, có selftest hợp lệ nhưng thiếu cổng khác, và selftest sai identity. Tránh biến tái sử dụng một phần thành miễn các cổng chưa đo.

### F11 · P2 · `phan-vai-worker-va-phat-hanh`

**`ops/specs/wp2072/van-ban.patch:25–27,76–81,147–150`**, `CLAUDE.md:33–37`, `.claude/commands/gate-targeted.md:13–14`, `docs/PROTOCOL_DA_PHIEN.md:1035–1041,1234–1246`.

Hai điểm gọi đang đưa thao tác phát hành vào đường thi công worker.

1. `CLAUDE.md` bước 6 yêu cầu cập nhật `CHANGELOG.md` rồi commit trước review. §9 cấm worker sửa `CHANGELOG.md`. Riêng WP2072, làm theo bước này còn khiến A1 đỏ vì xuất hiện tệp thứ bảy.
2. Fallback `/gate` chạy `release-verify RELEASE_MANIFEST.json --strict`. Worker thay đổi tệp thuộc gói phải giữ nguyên manifest committed. Việc đối chiếu này có thể làm đỏ một thay đổi worker hợp lệ.

**Bằng chứng tự đo**

`git diff --name-only e11e5e6^ e11e5e6` cho một thay đổi worker thực tế gồm sáu tệp, có `scripts/tl.py` và `changelog.d/wp-1223.md`.

`git rev-parse e11e5e6:RELEASE_MANIFEST.json e11e5e6^:RELEASE_MANIFEST.json` cho cùng blob ở cả hai đầu.

```text
25205e133441d47eda2044eeda6e99e8a79b9fa5
25205e133441d47eda2044eeda6e99e8a79b9fa5
```

Đối chiếu `git show e11e5e6:scripts/tl.py | sha256sum` với mục tương ứng trong manifest cho hai băm khác nhau.

| Nguồn | SHA-256 |
|---|---|
| `scripts/tl.py` thực tế | `88ac0b1418b87be67cb742d46adb08ac79ad44b9691f10d0bb7c54543e6c29b9` |
| Manifest committed | `d2468e94a9b7380227f7d93d801fae176f61fe030b2418d58798defcf733e836` |

`.github/workflows/ci.yml:502–547` đã ghi nhận chính cơ chế đỏ giả này và phân đường manifest tạm cho worker.

**Đề nghị sửa.** Giới hạn bước cập nhật changelog canonical trong `CLAUDE.md` theo vai phát hành. Worker tuân thủ §9 và effective write set. Trong `gate-targeted.md`, xác định biến thể fallback worker dùng manifest tạm, kiểm các tệp được Git theo dõi và giữ kiểm canonical cho lane land.

Có thể thực hiện cả hai sửa đổi trong write set hiện tại.

**Kiểm đóng lớp.** Đối chiếu packet chỉ sửa tài liệu, worker sửa tệp thuộc gói, và phiên land. Đường worker phải giữ nguyên manifest canonical mà vẫn phát hiện thiếu required file và tệp ngoài Git.

### F07 · P2 · `chuyen-tiep-trang-thai`

**`docs/PROTOCOL_DA_PHIEN.md:1200–1201,1351–1353`**, `ops/specs/wp2072/van-ban.patch:226–228,257–259`.

§10.2.3 vẫn yêu cầu lỗi đỏ ở CI, selftest hay gate do packet gây ra được vá trên nhánh ấy theo §12(b).

§12(b) quy định **push thêm vì CI đỏ**, yêu cầu ghi check đỏ vào biên nhận và giới hạn nội dung sửa. Tại thời điểm selftest local đỏ trước push đầu tiên, chưa có check CI để đáp ứng đường này.

**Bằng chứng tự đo**

`sed -n '1197,1206p;1351,1355p' docs/PROTOCOL_DA_PHIEN.md` xác nhận phạm vi hai câu khác nhau. ADR-0072:26 yêu cầu về bước 1 khi phải sửa mã. ADR-0072:55–57 giữ đường state chạy full trước review.

Như vậy có hai tình huống đều xảy ra trước push đầu tiên và đều chưa thể thực hiện biên nhận §12(b).

**Đề nghị sửa.** Tại §10.2.3, giới hạn dẫn chiếu §12(b) cho lỗi CI sau push. Lỗi local trước push đi theo thứ tự và ngoại lệ state của ADR-0072. Giữ nguyên bất biến §12 và mọi bộ đếm.

**Kiểm đóng lớp.** Xét lỗi trước review của packet state, lỗi sau approve của packet thường và lỗi CI sau push. Hai trường hợp đầu không tiêu thụ lượt push thêm. SHA mới vẫn phải nhận review và gate tương ứng.

### F03 · P2 · `ranh-gioi-bo-nang`

**`ops/specs/wp2072-r2.md:113–120`**, `.github/workflows/ci.yml:1150–1158,1200–1205,1244–1249`, `.claude/dev/packet_loop_test_manh.py:11–13,27,51–60,143–148`.

Dòng 120 khẳng định trọn bộ `packet_loop_test.py` vẫn chạy ở job `gate-packet-loop` của PR. Kết quả classifier `chay` chỉ chứng minh workflow chọn chạy các mảnh bắt buộc.

**Bằng chứng tự đo**

Dùng `python3 -B` import `packet_loop_test_manh`, gọi `nap()`, `ca_dang_ky(T)` và `chia(ids,16)`, rồi so tập hợp các mảnh với tập đăng ký. Lệnh rc 0 trên Linux.

| Phạm vi | Số lượng |
|---|---:|
| Ca đăng ký | 2.049 |
| Ca thuộc 16 mảnh PR | 2.047 |
| Ca dài ngoài các mảnh | 2 |
| Phần tử `MUTANTS` | 2.221 |

Hai ca ngoài phân hoạch là `wp1303_target_human_chain` và `wp1303_target_supported_pairs`.

`.github/workflows/packet-loop-dot-bien.yml:3–9` xác nhận hai ca này cùng bảng đột biến chạy theo lịch hoặc dispatch, không chặn merge.

Ngoài ba nhóm A2, tôi chạy riêng `r1187_docs_positive` và `r1187_doc_anchors`, đều đạt. Hai ca này cũng đọc văn bản thật tại `.claude/dev/packet_loop_test.py:10515–10523,11207–11209`.

**Đề nghị sửa.** Sửa dòng 120 thành phạm vi chính xác của 16 mảnh bắt buộc và job gom. Nêu riêng phần chuyển sang workflow đêm. Ghi rõ căn cứ lựa chọn các ca đọc tài liệu ở A2, gồm cách xử lý nhóm `r1187_*` liên quan.

**Kiểm đóng lớp.** So tập ID của các mảnh với `CASES − CA_DAI`, đối chiếu tập A2 với B và kiểm riêng phạm vi mutant. Không cần tự nâng workflow đêm thành required check.

### F10 · P2 · `can-cu-so-do`

**`ops/specs/wp2072-r2.md:55–58`**, `ops/specs/wp2072/so-lieu.tsv:42,49`, `ops/specs/wp2072/van-ban.patch:209–211,269–270`.

Revision 2 đã thống nhất đơn vị đếm theo nhánh. Tuy nhiên, bộ lọc nhánh hồ sơ theo tên vẫn đưa nhánh chỉ sửa sổ sách vào mốc nền, trong khi mẫu tương lai chỉ nhận nhánh đẩy theo Q1.

**Bằng chứng tự đo**

Chạy nguyên lệnh `awk` tại dòng 58, rc 0, thu được `106 10 1 8`. Có 106 khóa nhánh và 106 run riêng biệt.

Đối chiếu lịch sử Git tại mốc B tìm được hai trường hợp sau.

| PR | Kết quả TSV | Lệnh kiểm | Diff thực tế |
|---|---|---|---|
| #1787 | `failure` | `git diff --name-status 1d6cf71^1 1d6cf71` | Ba tệp `ops/leases/`, một tệp `ops/specs/` |
| #1799 | `success` | `git diff --name-status a47f405c^1 a47f405c` | 15 tệp hồ sơ `ops/land/` |

Cả hai lệnh rc 0. Hai nhánh này thuộc phạm vi sổ sách mô tả tại §12(c). Chỉ loại hai trường hợp đã xác định thì số liệu thành 9/104. Đây chưa phải kết quả phân loại lại toàn bộ mẫu.

Đã khớp được 94/106 PR với lịch sử first-parent qua tiêu đề merge. Chưa xác minh độc lập REST cho 12 PR còn lại.

Phép đếm tám vị trí bằng `grep -ci selftest` cho lần lượt `0, 0, 0, 2, 49, 1, 0, 0`. `grep -ciE 'truoc.push|ADR-0072'` cho toàn bộ bằng 0. Phần này của lượt trước đã được sửa.

**Đề nghị sửa.** Phân loại mẫu nền theo diff và phạm vi sổ sách thực tế, áp cùng quy tắc cho 20 nhánh tương lai. Nếu giữ 10/106 làm mốc lịch sử thì công bố rõ quần thể hỗn hợp và quy tắc sử dụng mốc ấy.

**Kiểm đóng lớp.** Đối chiếu nhánh tên thông thường nhưng chỉ sửa hồ sơ, nhánh có cả mã và hồ sơ, và nhiều nhánh cùng packet. Chưa có bằng chứng rằng riêng hai trường hợp trên làm đổi ngưỡng kích hoạt ở mẫu 20 nhánh.

## 4. Kiểm tra `kiem.py` và `ca.py`

### A1 — `kiem.py`

Đã đọc toàn bộ script và kiểm cấu trúc các phép đối chiếu.

| Thành phần | Kết quả |
|---|---|
| Nguồn đặc tả và patch | Đọc từ OID ngoài T |
| Băm đặc tả | So với băm truyền từ lease |
| Comment | Kiểm tài khoản, Issue, URL, thời điểm tạo/cập nhật và nguyên dòng duyệt |
| Write set | So đúng tập sáu đường dẫn |
| Cây kỳ vọng | Dựng từ B bằng chỉ mục tạm, áp patch và thay ba trường |
| Marker | Năm dòng kiểm tra và kết luận tổng hợp |

Có một giới hạn tại `kiem.py:44`. Phép kiểm băm patch tìm chuỗi băm trên toàn văn đặc tả mà chưa gắn với tên `van-ban.patch`. Đếm các chuỗi cùng định dạng trong r2 cho hai băm, của patch và `ca.py`. Băm thứ hai thuộc nội dung Python không áp được như patch. Chưa chứng minh được đường `DAT` sai trên đặc tả đóng băng này từ giới hạn đó.

**Chưa tìm thấy đường xanh giả của A1 với B, OID, băm và comment lấy đúng nguồn theo hợp đồng.** Chưa chạy A1 dương trên T thật. Không tạo comment hoặc dữ liệu phá mô phỏng.

### A2 — `ca.py`

Đã đo độc lập tập ID trên B và cây sau áp.

| Nhóm | B | Sau áp |
|---|---:|---:|
| `adr_song_*` | 40 | 40 |
| `doctrine_scan_*` | 17 | 17 |
| `doctrine_inv_*` | 98 | 98 |
| Tổng ID riêng biệt | **155** | **155** |

SHA-256 của danh sách ID đã sắp xếp, ghép bằng LF, giống nhau trên hai cây.

```text
9f2ade535b77f653778437ced5323cb5bc8abf74ffe9d48aa49f74dc59b9b77c
```

Chạy `python3 -B ca.py` từ cây sau áp, rc 0.

```text
nhóm rỗng: []
CA: 155/155
```

`ca.py:18–30` tính ngoại lệ, kể cả `BoQua`, vào số ca không đạt. Đã đối chiếu cơ chế bỏ qua tại `packet_loop_test.py:130,20920–20923`.

Script tự thân chỉ xác nhận ba nhóm không rỗng và mọi ca đã chọn đều đạt. Điều kiện tập ID bằng B dựa vào A1 và yêu cầu chạy từ checkout đúng T. Với các điều kiện ấy và tập ID tự đo trên nền được giao, **chưa tìm thấy đường xanh giả trong `ca.py`**.

## 5. Kết quả chạy độc lập

Đã áp patch và đọc trọn sáu tệp trong bản sao tạm ngoài checkout review. Do dung lượng đĩa không đủ cho hai bản sao đồng thời, tôi đo tuần tự B và cây sau áp trong cùng bản sao, kiểm lại tree sau khi áp lần cuối.

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `git apply --check van-ban.patch` | 0 | Áp sạch |
| `git apply --index van-ban.patch` | 0 | Đúng sáu tệp |
| `git diff --cached --check` | 0 | Sạch |
| `git diff --cached --numstat` | 0 | 6 tệp, +105/−22 |
| `packet_loop.py adr-song --root .` | 0 | B 70/70, sau áp 71/71 |
| `packet_loop.py doctrine-scan --root .` | 0 | Cả hai cây 21 tệp, 0 chỗ chép doctrine |
| `scripts/tl.py doc-claims-check --strict --json` | 0 | 137 → 138 tệp, `ok=true`, 0 cờ cứng, 393 cảnh báo tư vấn mỗi cây |
| `python3 -B ca.py` | 0 | 155/155 |
| Hai ca tài liệu `r1187_*` | 0 | 2/2 |
| `python3 -B .claude/dev/idiom_py_test.py` | 0 | 7/7, 0 skip, 9 mutant, `TỔNG: ĐẠT` |
| `loi_ruff_ci()` | 0 | `([], 3)` |
| `python3 -B -m ruff check --no-cache --select F ops/specs/wp2072/{kiem,ca}.py` | 0 | Ruff 0.17.8, `All checks passed!` |

Tree sau áp patch, còn nguyên ba trường chờ duyệt, là `623e8ac21156d3a0cdecd40047864475e1c3b50d`.

### Write set và phân loại

Đã gọi `_tinh_lop_tu_write_set`, `_phan_loai_windows`, `_cham_m9` và `phan_loai_packet_loop`, rc 0.

| Phạm vi | Review Class | Windows M3 | M9 | Kích thước |
|---|---|---|---|---|
| Diff thi công | `sensitive` | `not_required`, bước 3 | Không bắt buộc | 6 tệp, +105/−22 |
| Diff đặc tả | `sensitive` | `required`, bước 2 | Bắt buộc nếu đi qua PR thuộc M9 | 9 tệp, +1515/−0 |

Classifier trả `chay` cho diff thi công, nhận diện bốn tệp phụ thuộc. Sáu tệp khớp write set khai báo. Hai OID ADR-0053 và ADR-0055 có trong lịch sử first-parent của nền được giao.

## 6. Bảng lớp

Đếm lịch sử qua cả hai revision theo ADR-0068 và ADR-0069 Q4–Q5.

| Lớp (`class_slug`) | Số lượt đã xuất hiện | Finding lượt này | Mức cao nhất còn mở | Trạng thái |
|---|---:|---|---|---|
| `a1-nguon-doi-chieu` | 2 | — | — | Đóng |
| `t2-dieu-kien-day` | 2 | — | — | Đóng |
| `ranh-gioi-bo-nang` | 3 | F03 | P2 | Mở |
| `luat-cu-truoc-review` | 3 | F04 | P2 | Mở |
| `ci-sai-thoi-diem` | 2 | — | — | Đóng |
| `doi-chung-ma-nen` | 2 | — | — | Đóng |
| `chuyen-tiep-trang-thai` | 3 | F07 | P2 | Mở |
| `nghiem-thu-thieu-dau-duong` | 2 | — | — | Đóng |
| `can-cu-so-do` | 3 | F10 | P2 | Mở |
| `phan-vai-worker-va-phat-hanh` | 1 | F11 | P2 | Mở |

F09 đã đóng từ lượt trước, có một lần xuất hiện, không tái mở. Theo ADR-0069 Q5, lớp này không đưa lại vào bảng lớp của lượt hiện tại.

### Hội tụ và điều kiện dừng

- Chín lớp mở đầu lượt, năm lớp được xác minh đã vá thật.
- Tỷ lệ hội tụ `|F|/|U| = 5/9 = 55,56%`.
- Chuyển tiếp trước là `1/10 = 10%`. Chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.
- Một lớp mới F11, không có lớp tái mở.
- F03, F04, F07 và F10 đã xuất hiện ở ba lượt.

**Điều phối phải dừng vá tại checkpoint và xét lại cách làm cho bốn lớp xuất hiện lần ba.** Cần mục sổ `xet_lai_cach_lam` mới neo đúng lượt này theo ADR-0069 Q4 và Q6. Một mục có thể neo cả bốn lớp. Chưa chạm ngưỡng năm lần hoặc điều kiện tách bắt buộc theo tỷ lệ hội tụ.

Reviewer không tự ghi sổ thay điều phối và không cấp thêm lượt review.

## 7. Giới hạn xác minh

- **Passed** — băm, exact SHA, áp patch, write set, diff, scanner tài liệu, 155 ca A2, hai ca bổ sung, idiom và Ruff.
- **Failed** — năm finding P2 về tính nhất quán và độ chính xác của đặc tả. Không có lệnh kiểm thử nhắm đích nào thất bại.
- **Skipped** — không có ca nhắm đích đã chọn bị bỏ qua.
- **Not run** — selftest trọn bộ, bộ nặng, Windows, full mutant audit, A1 dương trên T thật, A3, A4 và LIVE.
- **Not measured** — lease và closure thi công thực tế, comment duyệt thật, dữ liệu REST độc lập, CI trên T, remote mới nhất, model ID và effort phục vụ.

Sandbox thực tế `workspace-write`. Checkout được giao được giữ chỉ đọc. HEAD, tree và SHA-256 của index đầu–cuối không đổi. `git diff --exit-code` và `git diff --cached --exit-code` đều rc 0. Không có tệp untracked mới. Đã dọn bản sao tạm ngoài checkout.

Không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
