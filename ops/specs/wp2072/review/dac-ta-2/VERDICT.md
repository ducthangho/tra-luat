# Review đặc tả WP2072 r1 — lượt 2

**Đề nghị sửa trước khi đóng băng.** Còn 2 finding P1 và 7 finding P2. Không có P0. Một trong 10 lớp của lượt trước đã đóng.

Ba quyết định của chủ kho được giữ nguyên. Những vấn đề còn lại nằm ở điều kiện nghiệm thu, cách xử lý ngoại lệ và sự nhất quán giữa các hướng dẫn thi công.

## 1. Mốc review

| Trường | Giá trị |
|---|---|
| Packet | `wp2072`, revision 1, generation 1 |
| reviewed_sha | `661bf659bb9dee387b9860871441b24d6091a6a5` |
| reviewed_tree | `2ec6fd51d93edd42dbb22aed8cb47fbde5b15b3a` |
| Baseline | `125fca1122cca342f62256484c9a2b18934fd5e0` |
| SHA lượt trước | `e240f2a1f0dee498fa71ebfd6c44b89bdffdfc68` |
| spec_sha256 | `3fee89a1f7f8d2147fe6529c4cac94c3767c97def1805f7d356287ceea7cbd89` |
| Run | `2d36d3d427fc41149a606a2df3602005` |
| Provider | `openai_codex`, họ `openai` |
| Execution surface / transport | `codex_cli` / `machine`, theo `run.json` |
| Model | GPT-6 theo nhận dạng phiên. Model ID phục vụ và effort độc lập `KHONG_DO_DUOC` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, `core.abbrev=7` |
| Review Class | `sensitive` |

Đã đối chiếu cả năm tệp đặc tả với blob của exact SHA bằng `git cat-file blob` và `cmp`. Cả năm khớp, rc 0. Ba băm công bố của patch, `kiem.py` và `ca.py` đều đúng.

Đây là review đặc tả trước đóng băng. Chưa xác minh lease thi công hoặc quyết định duyệt băm thực tế của chủ kho.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Các số dòng trong sáu tệp thi công dưới đây tính trên bản đã áp patch. Hai bản sao thử nghiệm nằm ngoài checkout được giao.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `a1-nguon-doi-chieu` | VÁ HỜ | `kiem.py` đã lấy dữ liệu từ ngoài T. Ba T sai và các biến thể băm sai đều bị từ chối. Dòng 48 vẫn xóa mọi CR trước khi kiểm dòng duyệt. |
| F02 | `t2-dieu-kien-day` | VÁ HỜ | Đọc ADR-0072:27–38, đối chiếu `gate.md:56–77` và `packet_loop_test.py:12762–12776`. Bảng quyết định mới chưa phân biệt hợp đồng kết quả của từng bộ. |
| F03 | `ranh-gioi-bo-nang` | VÁ HỜ | Import `packet_loop_test.CASES` cho 40 `adr_song_*`, 17 `doctrine_scan_*`, 98 `doctrine_inv_*`. Trong nhóm cuối có 96 ca dùng trực tiếp protocol thật mà `ca.py` bỏ qua. |
| F04 | `luat-cu-truoc-review` | VÁ SINH LỖI MỚI | `rg -n 'selftest\|sau approve\|trước review'` cho thấy đã giới hạn bootstrap và phép chạy thử trước đóng băng. Ngoại lệ Q2(ii) mới xung đột với chỉ dẫn chạy đúng một lần sau approve. |
| F05 | `ci-sai-thoi-diem` | VÁ HỜ | Đọc `ci.yml:354–398`, `gate-targeted.md:12–27` và PROTOCOL:1075–1082. Đã tách ba thời điểm nhưng còn thiếu nhánh CI đường nhanh và điều kiện fallback chưa thống nhất. |
| F06 | `doi-chung-ma-nen` | VÁ HỜ | Đọc ADR-0072:52–73 và `scripts/tl.py:1236–1245,1333–1334`. Đã ghim B và điều kiện tương đương, còn thiếu cách thực hiện phép đo ba lượt khi bộ không gọi riêng được ca. |
| F07 | `chuyen-tiep-trang-thai` | VÁ HỜ | `rg -n 'accepted\|approved_pending' .claude/dev/packet_loop.py` xác nhận đường thông thường vào `accepted` không có cạnh quay về. Chỉ dẫn ở một số điểm gọi vẫn yêu cầu thứ tự mới vô điều kiện. |
| F08 | `nghiem-thu-thieu-dau-duong` | VÁ SINH LỖI MỚI | Chạy `kiem.py` cho đúng năm dòng kiểm tra trước dòng kết luận. A1 yêu cầu sáu dòng `ĐẠT`. |
| F09 | `nguon-hieu-luc-va-tham-quyen` | ĐÃ VÁ THẬT | Đối chiếu ADR-0062 N3–N4, ADR-0067:41–55,219–229, `.githooks/pre-push:365–372`, `duyet_truoc_push.py:37–48` và đặc tả:120–122. Đã sửa nguồn hiệu lực, phạm vi Q4, mô tả hook và nghĩa vụ E5. |
| F10 | `can-cu-so-do` | VÁ HỜ | `awk` tái lập được `106 10 1 8`. Dữ liệu vẫn có nhiều nhánh cùng packet, trong khi mẫu xét lại đếm mỗi packet một lần. Phép đo tám vị trí cũng còn một lời khai sai. |

## 3. Kết quả chạy độc lập

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check 125fca1 HEAD` | 0 | Sạch |
| `git apply --check van-ban.patch` | 0 | Áp sạch |
| `git apply --index van-ban.patch` | 0 | Đúng sáu tệp |
| `git diff --cached --check` | 0 | Sạch |
| `git diff --cached --numstat` | 0 | 6 tệp, +143/−24 |
| `packet_loop.py adr-song --root .` | 0 | B 70/70, sau áp 71/71 |
| `packet_loop.py doctrine-scan --root .` | 0 | Cả hai cây 21 tệp, 0 chỗ chép doctrine |
| `scripts/tl.py doc-claims-check --strict --json` | 0 | B 137 tệp, sau áp 138 tệp, cùng `ok=true`, 0 cờ cứng |
| `python3 -B ca.py` | 0 | Cả hai cây `CA: 57/57`, nhóm rỗng `[]` |
| Hai ca `doctrine_inv_*` ngoài danh sách A2 | 0 | 2/2 đạt |
| Ba ca nhắm đích của `idiom_py_test.py` | 0 | 3/3 đạt |
| `loi_ruff_ci()` | 0 | `([], 3)` |
| `python3 -B -m ruff check --no-cache --select F ops/specs/wp2072/{kiem,ca}.py` | 0 | Ruff 0.17.8, `All checks passed!` |

Tree sau áp patch, chưa điền ba trường duyệt, là `77d7a230a224c8624867a718881b70a237a55d94`.

### Kiểm riêng `kiem.py`

Dùng comment mô phỏng trong bộ nhớ để kiểm cơ chế, không dùng làm bằng chứng duyệt thực tế.

| Biến thể | rc | Kết quả |
|---|---:|---|
| T bằng B | 1 | `TRUOT` |
| T bằng commit đặc tả lượt 2 | 1 | `TRUOT` |
| T bằng commit đặc tả lượt 1 | 1 | `TRUOT` |
| Băm ngoài lấy từ lượt 1 | 1 | Trượt băm đặc tả |
| OID đặc tả lượt 1 với băm lượt 2 | 1 | Trượt băm đặc tả |
| Comment mang băm lượt 1 | 1 | Trượt comment |
| Comment có thời điểm cập nhật khác thời điểm tạo | 1 | Trượt comment |
| Thiếu trường comment | 2 | `KHÔNG ĐO ĐƯỢC` |

Dựng cây kỳ vọng độc lập bằng `git read-tree`, `git apply --cached`, `git hash-object`, `git update-index` và `git write-tree`, với cùng comment mô phỏng, thu được `6ebf1060ade2864f091bb430f9696052776a121a`. Khớp cây do `kiem.py` tính.

**Chưa tìm thấy đường trả `DAT` cho cây văn bản khác cây kỳ vọng khi B, OID, băm và comment đầu vào đều đúng nguồn.** Phép kiểm dòng duyệt còn vấn đề riêng ở F01. Chưa chạy A1 dương trên commit thi công thật vì chưa có commit ấy và assignment không cho tạo commit.

## 4. Findings còn mở

### F08 · P1 · `nghiem-thu-thieu-dau-duong`

**`ops/specs/wp2072-r1.md:86,102–107` và `ops/specs/wp2072/kiem.py:43–50,66–70`**

A1 không thể đạt nguyên văn. Đặc tả đòi sáu dòng `ĐẠT`, nhưng chương trình chỉ có năm phép kiểm.

**Bằng chứng.** `nl -ba ops/specs/wp2072/kiem.py` cho ba phần tử khởi tạo và hai lần `dong.append`. Các lượt chạy đo được đều in năm dòng kiểm tra. Dòng `KET QUA` nằm ngoài vòng lặp.

A2 cũng khai sửa §8 hoặc §12 sẽ làm `doctrine-scan` đỏ. Cổng chỉ khóa bảy đơn vị. Tôi đã chạy `doctrine_inv_sua_ngoai_don_vi_van_xanh`, ca sửa phần khác của §12, và nhận kết quả đạt.

**Đề nghị sửa.** Đổi A1 thành năm dòng, hoặc bổ sung phép kiểm thứ sáu có ý nghĩa. Thu hẹp mô tả A2 đến đúng đơn vị khóa. Làm rõ A3 ghi mốc push trong handoff bổ sung sau push, bởi handoff đầu tiên ở PROTOCOL §7 được đăng trước review. Kiểm một lượt dương đủ marker và một lượt thiếu từng marker. Tránh tăng số dòng bằng cách tách thông báo thuần túy.

### F02 · P1 · `t2-dieu-kien-day`

**`ops/specs/wp2072/van-ban.patch:243–256` — ADR-0072:25–38**

Bảng quyết định bước 6 còn cho phép xanh giả hoặc đỏ giả.

- Hai số bằng nhau chưa bảo đảm số ca khác 0, đủ danh sách ca bắt buộc hoặc đủ báo cáo của bộ.
- Ca bị bỏ qua có lý do chưa chứng minh ca bắt buộc được phép miễn.
- Một bộ có kết quả dương dạng JSON hoặc dạng khác không nhất thiết có dòng N/N.
- Một kết quả có thể đồng thời khớp hàng đạt và hàng thiếu ca. Bảng chưa xác định điều kiện nào thắng.

**Bằng chứng.** `sed -n '56,77p' .claude/commands/gate.md` cho hai cổng dùng N/N và sáu cổng dùng `ok=true`. `sed -n '12762,12776p' .claude/dev/packet_loop_test.py` cho thấy mẫu số đã trừ ca bỏ qua. `ci_dang_ky_test.py:43–57` còn có hợp đồng kết quả dạng `Ran 4 tests ... OK`.

**Đề nghị sửa.** Đưa thiếu bằng chứng và thiếu ca bắt buộc lên trước điều kiện đạt. Chỉ công nhận rc 0 cùng marker dương theo hợp đồng riêng của từng bộ, tập ca bắt buộc đầy đủ và disposition hợp lệ cho ca không chạy. Kiểm các trường hợp 0/0, thiếu ca, skip bắt buộc, JSON hợp lệ và thiếu log B tham khảo. Giữ ngoại lệ không chặn khi chỉ thiếu log tham khảo.

### F03 · P2 · `ranh-gioi-bo-nang`

**`ops/specs/wp2072-r1.md:104–110`, `ops/specs/wp2072/ca.py:11–30`, `.claude/dev/packet_loop_test.py:20895–21047`**

A2 chưa bao phủ phần của bộ lớn đọc các văn bản vừa sửa như đặc tả khẳng định.

**Bằng chứng.** Import `packet_loop_test.CASES`, đếm theo tiền tố và vị trí hàm tạo ca cho kết quả sau.

| Nhóm | Số ca | `ca.py` chọn |
|---|---:|---:|
| `adr_song_*` | 40 | 40 |
| `doctrine_scan_*` | 17 | 17 |
| `doctrine_inv_*` | 98 | 0 |

Trong nhóm cuối, 96 ca được tạo bởi `_inv_ca`, đọc `ROOT/docs/PROTOCOL_DA_PHIEN.md` tại dòng 20908. Hai ca `doctrine_inv_xoa_K04` và `doctrine_inv_sua_ngoai_don_vi_van_xanh` đều chạy đạt bên ngoài danh sách A2.

Ngoài ra, `idiom_py_test.py:75–82,164–189` đọc cả protocol lẫn `.claude/skills/soan-spec/SKILL.md`. Ba ca liên quan đã chạy đạt.

`ca.py` kiểm hai nhóm không rỗng và đếm tổng. Nó không đối chiếu định danh từng ca với B. Do vậy `57/57` chỉ chứng minh tập đã chọn chạy xanh.

**Đề nghị sửa.** Lập danh sách các nhóm thực sự đọc sáu tệp, bổ sung nhóm còn thiếu hoặc ghi rõ lý do loại từng nhóm. So tập ID với B, giữ riêng trạng thái skip. Kiểm trường hợp số lượng giữ nguyên nhưng tập ID thay đổi. Tránh lấy tổng số ca làm bằng chứng bao phủ.

### F04 · P2 · `luat-cu-truoc-review`

**`ops/specs/wp2072/van-ban.patch:25–27,50–52,75–76,122–123,242,260–268`**

Ngoại lệ Q2(ii) cần một đường thi công nhất quán.

ADR-0072:45–48 yêu cầu chạy trước review khi ca mới hay ca hồi quy nằm trong bộ không gọi riêng được, rồi dùng luôn lượt ấy nếu SHA không đổi. Nhưng các chỉ dẫn sau vẫn yêu cầu chạy sau approve.

- `CLAUDE.md:33–34`.
- `.claude/commands/gate-targeted.md:12–14`.
- `.claude/skills/soan-spec/SKILL.md:120–122`.
- `docs/THE_VONG_VA_REVIEW.md:44`.
- PROTOCOL:1065,1075–1077, trong đó ngoại lệ chỉ được nhắc ở câu về Reviewer.

**Bằng chứng.** Đối chiếu bằng `rg -n 'selftest|sau approve|trước review|ngoại lệ'` trên sáu tệp. `scripts/tl.py:1236–1245` gọi `ts.run()` cho toàn bộ harness. Đây là tình huống thực tế mà Q2(ii) nêu.

**Đề nghị sửa.** Dẫn Q2 ở mọi điểm đặt thứ tự bắt buộc, nói rõ cách ghi và tái dùng lượt trước approve khi đủ identity. Kiểm đường thường, đường tái hiện finding và đường có ca mới trong selftest. Với fallback `/gate`, xác định cách tránh chạy lại selftest đã đạt mà vẫn đo đủ các cổng khác.

### F05 · P2 · `ci-sai-thoi-diem`

**`ops/specs/wp2072/van-ban.patch:28–29,38,137–143` — PROTOCOL:1075–1082 và `gate-targeted.md:15–27`**

Đã sửa việc đòi CI trước push. Còn hai chỉ dẫn có thể khiến người thi công chạy dư hoặc dùng lại bằng chứng sai phạm vi.

1. PROTOCOL mô tả push master và dispatch sinh artifact. CI đường nhanh có thể không sinh artifact ở cả hai event.
2. PROTOCOL yêu cầu fallback full khi evidence T2 hay CI thiếu hoặc sai identity. `gate-targeted.md:27` cho lấy kết quả T2 còn đúng SHA, chưa yêu cầu đối chiếu lại đầy đủ identity tại điểm quyết định này.

**Bằng chứng.** `sed -n '354,398p' .github/workflows/ci.yml` cho bước sinh evidence và tải artifact đều có điều kiện `che_do != 'duong_nhanh'`. `ops/ci_duong_nhanh.py:121–123,276–288` xác nhận cả push và dispatch được phân loại.

**Đề nghị sửa.** Tách trường hợp artifact không được thiết kế để sinh khỏi trường hợp artifact bắt buộc nhưng thiếu. Đồng nhất điều kiện reuse với §10.1, giữ riêng evidence CI bắt buộc theo §10.2.2–§10.2.3. Kiểm PR, push, dispatch ở cả đường nhanh và đường đầy đủ. Tránh biến thiếu artifact dự kiến thành một lượt `/gate` thừa.

### F06 · P2 · `doi-chung-ma-nen`

**`ops/specs/wp2072/van-ban.patch:260–266,270–291` — ADR-0072:42–48,52–73**

Q3 đã xác định B và điều kiện so sánh tốt hơn. Tuy nhiên Q2 thừa nhận có bộ không gọi riêng được từng ca, còn Q3 vẫn yêu cầu chạy đúng ca đỏ ba lần trên mỗi cây.

Câu xử lý ca phụ thuộc thứ tự hoặc chạy riêng không tái hiện chưa xác định cách xử lý khi **không có khả năng gọi riêng ngay từ đầu**. Nếu chạy lại toàn bộ selftest theo nghĩa đó, lại phát sinh xung đột với yêu cầu một lượt và giới hạn chạy mã nền.

**Bằng chứng.** `sed -n '1236,1245p;1333,1334p' scripts/tl.py` cho đường `--selftest` gọi toàn bộ `ts.run()`. `scripts/tl_selftest.py:32534–32538` chỉ tổng kết sau khi đã chạy các ca.

**Đề nghị sửa.** Đặt thứ tự quyết định trước khi chạy đối chứng, gồm ca chỉ có ở T, ca đã thay nội dung, ca gọi riêng được và ca không thể gọi riêng. Quy định rõ phép chẩn đoán nào được phép chạy cả nhóm, trường hợp nào phải ghi chưa đo được và chặn. Kiểm cả selftest đỏ sau approve. Tránh dùng lượt chẩn đoán thay evidence nghiệm thu hoặc làm mất lịch sử lỗi.

### F07 · P2 · `chuyen-tiep-trang-thai`

**`ops/specs/wp2072/van-ban.patch:25–27,75–76,122–123,150–151,159,166,177,302–305`**

Phần phạm vi hiệu lực đã chọn được đường chuyển tiếp cho packet chạy bằng state. Hướng dẫn thi công vẫn chưa khép kín.

- ADR-0072:85–87 yêu cầu chạy selftest và bộ nặng trước review đối với đường state.
- PROTOCOL:1235 nói tại máy trước review worker gate chỉ là T1.
- PROTOCOL:1199–1200 dẫn mọi lỗi local trước push sang Q1 bước 6, dù packet state chưa áp Q1.
- `gate-targeted.md:12–14` và `CLAUDE.md:33–34` tiếp tục đặt full sau approve vô điều kiện.
- ADR-0072:84 lấy mốc `Accepted`, trong khi §20:1797 lấy mốc packet #2072 land.

**Bằng chứng.** `sed -n '223,237p;1305,1310p' .claude/dev/packet_loop.py` xác nhận trạng thái `accepted` có danh sách cạnh rỗng. PROTOCOL:330 xác nhận đường ADR-0054 cũ không còn kích hoạt thông thường.

**Đề nghị sửa.** Dùng cùng một điều kiện chọn đường tại các điểm trên, ghi rõ packet state xử lý đỏ trước review theo cách cũ và thống nhất mốc hiệu lực. Kiểm hai loại packet khi xanh, đỏ và đổi SHA. Giữ nguyên mã máy trạng thái và các bộ đếm trong phạm vi packet này.

### F01 · P2 · `a1-nguon-doi-chieu`

**`ops/specs/wp2072/kiem.py:45–48`, `ops/specs/wp2072-r1.md:63,86–94`**

Phần đối chiếu cây và nguồn băm đã được sửa đúng hướng. Phần xác minh dòng duyệt vẫn chuẩn hóa rộng hơn hợp đồng “một dòng riêng”.

**Bằng chứng.** `sed -n '45,48p' ops/specs/wp2072/kiem.py` cho phép kiểm xóa toàn bộ ký tự CR trước khi tách LF. Do đó nội dung sau khi xóa có thể khớp dù dòng gốc không nguyên văn. Trong cùng kho, `.claude/dev/packet_loop.py:3477–3485` đã phân biệt chế độ kiểm nguyên dòng, chỉ tách LF hoặc CRLF.

Đây là kết luận từ ngữ nghĩa mã. Chưa đo được khả năng bảo toàn CR nội dòng của REST thật và không tự tạo dữ liệu phá để thử.

**Đề nghị sửa.** Kiểm nguyên dòng theo quy ước LF/CRLF đã dùng trong kho. Giữ phép đếm đúng một dòng và các đối chiếu URL, tài khoản, thời điểm. Kiểm riêng hai kiểu kết thúc dòng hợp lệ và trường hợp ký tự nằm bên trong dòng. Tránh chuẩn hóa làm thay đổi nội dung quyết định.

### F10 · P2 · `can-cu-so-do`

**`ops/specs/wp2072-r1.md:54–58,131–132`, `ops/specs/wp2072/so-lieu.tsv:8,14–15,25,33,36,61`, `ops/specs/wp2072/van-ban.patch:310–317`**

Đã tái lập được số đếm nền và đã có quy tắc khi 60 ngày chưa đủ mẫu. Vẫn còn sai khác về đơn vị dùng để quyết định xét lại.

Mốc `10/106` đếm theo nhánh. Mẫu tương lai đếm mỗi packet một lần. TSV có hai nhánh `wp1633` với một đỏ và một xanh, hai nhánh `wp1521` cùng xanh, cùng các nhánh `mission/*/integration`. Vì vậy tỷ lệ nền và tỷ lệ dùng để kích hoạt xét lại Q1 chưa cùng đơn vị.

**Bằng chứng.** Chạy nguyên lệnh `awk` ở đặc tả thu được `106 10 1 8`. Đếm khóa nhánh và run cho 106 khóa riêng mỗi loại. `rg -n 'wp1633-|wp1521-|mission/' so-lieu.tsv` xác nhận các trường hợp trên.

Đếm dòng chứa `selftest` tại tám vị trí §20 bằng Python với biểu thức không phân biệt hoa thường cho kết quả sau.

| Vị trí | Số dòng |
|---|---:|
| `ops/lease_publish.py` | 0 |
| `.claude/dev/packet_loop.py` | 0 |
| `.claude/dev/launcher.py` | 0 |
| `.claude/dev/gate_lifecycle.py` | 2 |
| `.github/workflows/ci.yml` | 49 |
| `.github/workflows/ops-publish-lease.yml` | 1 |
| `ops/kiem_dong_wp_mo_lai.py` | 0 |
| `.github/workflows/ops-kiem-dong-wp.yml` | 0 |

`gate_lifecycle.py:70–71` có cả đường dẫn ADR-0035 và `scripts/tl_selftest.py`, trái với lời khai chỉ có đường dẫn thứ hai. Đặc tả cũng chưa ghi lệnh đo từng vị trí như L6(e) yêu cầu.

**Đề nghị sửa.** Chọn cùng một đơn vị cho hai mẫu, hoặc tính lại mốc theo packet với quy tắc xử lý nhiều revision, generation và nhánh integration. Bổ sung lệnh cùng kết quả từng vị trí. Kiểm trường hợp hai nhánh cùng packet khác màu. Tránh đổi mẫu khiến quyết định xét lại Q1 thay đổi chỉ vì cách đếm.

## 5. Bảng lớp

Nguồn lượt trước là review `dac_ta` 1 trên `e240f2a1f0dee498fa71ebfd6c44b89bdffdfc68`. Nguồn hiện tại là review `dac_ta` 2 trên `661bf659bb9dee387b9860871441b24d6091a6a5`.

| class_slug | Finding lượt này | Mức cao nhất còn mở | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `a1-nguon-doi-chieu` | F01 | P2 | Mở | Kiểm nguyên dòng duyệt và nguồn độc lập |
| `t2-dieu-kien-day` | F02 | P1 | Mở | Ma trận kết quả từng loại cổng và skip bắt buộc |
| `ranh-gioi-bo-nang` | F03 | P2 | Mở | Đối chiếu tập ID thật sự đọc tài liệu |
| `luat-cu-truoc-review` | F04 | P2 | Mở | Ba đường chạy thường và ngoại lệ Q2 |
| `ci-sai-thoi-diem` | F05 | P2 | Mở | Event × chế độ CI × identity |
| `doi-chung-ma-nen` | F06 | P2 | Mở | Ca đỏ gọi riêng được và không gọi riêng được |
| `chuyen-tiep-trang-thai` | F07 | P2 | Mở | Hai đường điều phối và mốc hiệu lực |
| `nghiem-thu-thieu-dau-duong` | F08 | P1 | Mở | A1 dương thực sự đạt và A2 đỏ đúng phạm vi |
| `nguon-hieu-luc-va-tham-quyen` | — | — | Đóng | Đã đối chiếu Q4, hook và E5 |
| `can-cu-so-do` | F10 | P2 | Mở | Tái lập cùng đơn vị mẫu và tám vị trí cổng |

- 10 lớp kế thừa, 9 finding còn mở, 1 lớp đóng.
- Không tạo lớp mới hoặc đổi slug.
- Tỷ lệ hội tụ `|F|/|U| = 1/10 = 10%`.
- Đây là chuyển tiếp dưới 50% đầu tiên quan sát được trong hai lượt được giao. Chưa đủ hai chuyển tiếp liên tiếp để kết luận dừng theo tỷ lệ.
- ADR-0069 Q2 quy định hai lời gọi Codex review đặc tả trên mỗi revision. Theo hai lượt được cung cấp, r1 đã dùng đủ hai lời gọi. Không gọi lượt thứ ba trên r1. Điều phối cần áp dụng Q3 khi xác định đường tiếp theo.

## 6. Write set, Windows và giới hạn xác minh

Đã gọi trực tiếp `_tinh_lop_tu_write_set`, `_phan_loai_windows`, `_cham_m9` và `phan_loai_packet_loop`, rc 0.

| Phạm vi | Review Class | Windows M3 | M9 | Kích thước |
|---|---|---|---|---|
| Diff thi công | `sensitive` | `not_required`, bước 3 | Không bắt buộc | 6 tệp, +143/−24 |
| Diff đặc tả | `sensitive` | `required`, bước 2 | Bắt buộc nếu đi qua PR thuộc M9 | 5 tệp, +668/−0 |

Classifier CI trả `chay` cho diff thi công và nhận diện bốn tệp phụ thuộc của `packet_loop_test.py`. Sáu tệp thi công khớp write set đã khai. OID ADR-0053 và ADR-0055 có mặt trên first-parent của `origin/master` trong bản sao được cấp, đều thêm đúng tệp ADR tương ứng.

### Trạng thái kiểm chứng

- **Passed** — áp patch, kiểm diff và băm, các scanner tài liệu, Ruff, hai lượt 57/57 và năm ca bổ sung nhắm đích.
- **Failed** — hợp đồng A1 về số dòng kết quả. Các phép thử âm của `kiem.py` trả rc 1 hoặc 2 đúng kỳ vọng, không tính là lỗi thực thi ngoài dự kiến.
- **Skipped** — không có ca nhắm đích đã chọn bị bỏ qua.
- **Not run** — selftest trọn bộ, bộ nặng, Windows, mutant audit, CI và LIVE.
- **Not measured** — A1 dương trên commit thi công thật, comment duyệt thật, lease và closure thực tế, số liệu REST độc lập, remote mới nhất, model ID và effort phục vụ.

Sandbox thực tế `workspace-write`. Checkout được giao được đối xử chỉ đọc. HEAD, tree, băm index đầu–cuối giữ nguyên. `git diff --exit-code` và `git diff --cached --exit-code` đều rc 0. Không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
