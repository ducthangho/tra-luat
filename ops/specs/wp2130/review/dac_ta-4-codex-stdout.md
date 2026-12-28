# REVIEW ĐẶC TẢ wp2130 — lượt 4

**Approve đặc tả r3.** Không còn P0, P1 hoặc P2 mở. Có một finding P3 mới về thứ tự đẩy nhánh đặc tả. Tỷ lệ hội tụ lượt 3 → 4 đạt **1/1 = 100%**.

## Định danh lượt review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Nhánh | `ops/wp2130-spec-r1`, detached HEAD cùng OID |
| `reviewed_sha` | `67014e021a22837b414b3d1a6410eadc757416a0` |
| Tree | `7d90538941d8e2b7912ceb2b37536bcd147179cc` |
| Base được giao | `848aa3963602780333c813b3fe54d7efd031a24c` |
| Spec blob | `bc61045ff99ce0d0f9b688757e25252bc0d3b7a7` |
| SHA-256 r3 | `679018bbccc077f0c10fbe3fa118621f7836018f636172b7ee92539cdd347efb` |
| Trạng thái | `proposed`, chưa đóng băng, chưa có lease/generation |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `ff5210fdf7b347df81b565e67c1f0849` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |
| Trục review | `spec`, `standards_security` |

Đã kiểm băm trước khi đọc đặc tả. Blob tại HEAD, bản checkout và blob tại `b4c0abe` khớp. Đặc tả cùng toàn bộ thư mục `do/` không đổi từ lượt 3.

Provider, execution surface và transport lấy từ `run.json`. Model và effort thực phục vụ theo biên nhận launcher hiện chưa đo được. Executor Antigravity là phương án được giao trong đặc tả, chưa có lượt thực thi sản phẩm để xác minh cặp assurance.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 3 là `b4c0abe317f87ab01dbe5a6663aa79057d6769b4`, cùng băm đặc tả r3. SHA-256 bản ghi verdict lượt 3 là `8ff38a09a931e4c079c7f884eaadfa93c7b921c1352a83f53c73eee14c6c3fe4`.

| Finding lượt 3 | Mức | Phân loại |
|---|---|---|
| W2130-D2-F1 — `muc-so-khong-dung-khuon` | P2 | **ĐÃ VÁ THẬT** |

### Căn cứ đóng W2130-D2-F1

Đã đọc lại toàn bộ comment trên [#2130](https://github.com/ducthangho/tra-luat/issues/2130) và [#2124](https://github.com/ducthangho/tra-luat/issues/2124) hai lần. Hai lần đọc cho kết quả giống nhau.

[Quyết định ghi hộ 8168045626](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8168045626) có đủ căn cứ để giải quyết khoảng trống chuyển tiếp đã nêu ở lượt 3.

- Comment chứa nhãn ghi hộ, ngữ cảnh, câu hỏi, nguyên văn lựa chọn của chủ kho, băm r3 và SHA được review ở lượt 3.
- GitHub trả quyền `admin` của `ducthangho`. Tài khoản đăng vẫn chỉ là một phần bằng chứng vận chuyển quyết định.
- Tập URL trong quyết định khớp chính xác sáu mục sổ cần xử lý. Trong đó có năm mục `xet_lai_cach_lam` và một mục `khac` ghi việc tách wp2124.
- Quyết định giới hạn thời gian trước khi M1 land, giữ nguyên thời điểm, nội dung và trạng thái bác, không mở quyền khác.
- Comment được tạo và cập nhật cùng lúc `2026-12-28T23:40:34Z`. SHA-256 thân UTF-8 là `1e54e251868963abf73b86bfd1cc490baf03fa0df2ea68b9b34cb335b3f9375b`, khớp bản lưu.

Theo protocol §2 về quyền override và ADR-0067 mục *Comment ghi hộ*, tôi công nhận quyết định cá biệt này đối với nghĩa vụ ghi sổ Q4 đã thực hiện đúng hạn.

Quyết định không chứa dòng `mien_buoc:`. Tôi không dùng nó để miễn một bước thủ tục, miễn cổng máy hay sửa kết quả kiểm hình dạng Q6. Căn cứ đóng finding là chủ kho đã trực tiếp công nhận giá trị của sáu hồ sơ cụ thể trong khoảng chuyển tiếp.

### Kiểm độc lập hai neo của wp2130

Các thời điểm dưới đây đều thuộc ngày 28-12-2026 UTC.

| Phép kiểm | [Lượt 1](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161325285) | [Lượt 2](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161749479) |
|---|---|---|
| `luc` verdict | 19:05:53Z | 19:22:02Z |
| `created_at` | 19:11:12Z | 19:27:23Z |
| Biên trên loại trừ | 19:22:02Z | 19:40:31Z |
| `updated_at == created_at` | Đạt | Đạt |
| Mapping 12 khóa, kiểu, SHA và băm | Đạt | Đạt |
| Slug và lượt trong `phep_do` | Đạt | Đạt |
| Phần sau rào đóng | 59 byte | 1 LF |
| Thân nguyên trạng theo GFM | `CodeBlock`, `HorizontalRule`, `Para` | `CodeBlock` |
| Dòng đầu `bac:` | Không thấy | Không thấy |
| Căn cứ thực hiện nghĩa vụ Q4 | Quyết định chuyển tiếp | Luật hiện hành |

Đã chạy lại các đối chứng. Sửa thời điểm cập nhật, đăng trước cửa sổ, đăng đúng hoặc sau biên trên, dùng neo khác lượt và thêm dòng bác đều làm phép kiểm neo thất bại.

Hình dạng nguyên trạng của mục sổ lượt 1 vẫn chưa đạt luật cũ. Không áp sớm M1 và không sửa lịch sử comment.

### Lịch sử kế thừa và hội tụ

Đã kiểm sáu bản ghi `verdict_lop` của wp2124 và wp2130 từ lượt 1 tới lượt 3, đối chiếu SHA, băm và stdout tương ứng. Cả sáu lượt qua validator.

| Lớp kế thừa | wp2124 L1 | L2 | L3 | Số lần |
|---|---|---|---|---:|
| `mien-ci-hau-merge-thieu-neo` | Có | Có | Có | 3 |
| `thieu-chot-tham-quyen-e5` | Có | Có | Có | 3 |
| `kiem-than-sai-bien-rao` | Có | Có | Có | 3 |
| `delta-doc-claims-sai-truong` | Có | Có | Có | 3 |
| `hoi-e2-khong-thieu-nguon-luc` | — | Có | Có | 2 |
| `hop-dong-packet-thieu-truong` | Có | Có | Đóng | 2 |

Mục 7 r3 khớp **6/6 lớp**, phù hợp [đính chính 8161339194](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161339194).

| Packet | Chuyển tiếp | Hội tụ |
|---|---|---:|
| wp2124 | 1 → 2 | 3/8 = 37,5% |
| wp2124 | 2 → 3 | 1/6 = 16,67% |
| wp2130 | 1 → 2 | 1/3 = 33,33% |
| wp2130 | 2 → 3 | 3/4 = 75% |
| wp2130 | 3 → 4 | **1/1 = 100%** |

Lượt này có một lớp mới, không có lớp cũ tái mở. Lớp mới không tham gia tử số hội tụ.

## FINDINGS

### W2130-D4-F1 — P3 — `day-dac-ta-truoc-approve`

**Vị trí:** nhánh `ops/wp2130-spec-r1`, hồ sơ tại `ops/specs/wp2130.md:72,129,176–182`, ADR-0072 Q4 dòng 48–49 và phạm vi hiệu lực dòng 56–58.

**Mô tả**

ADR-0072 Q4 quy định review đặc tả tại máy, approve rồi mới đẩy, một lần cho mỗi revision.

Đã xác minh ADR này land tại `6a066a7de7af8754d709e8e668bbcb7c624bf589` và nằm trong lịch sử first-parent của base được giao.

Nhánh đặc tả wp2130 đã được đẩy nhiều lần trước khi có verdict approve.

**Bằng chứng tự đo**

Truy vấn phân trang GitHub Actions theo đúng nhánh và sự kiện `push` trả tổng cộng bốn run. Đọc riêng từng run xác nhận cùng kết quả.

| Run | HEAD | UTC tạo run | Revision | Trạng thái |
|---|---|---|---|---|
| [52365478477](https://github.com/ducthangho/tra-luat/actions/runs/52365478477) | `93999a7` | 19:09:40 | r2 | `skipped` |
| [52368423183](https://github.com/ducthangho/tra-luat/actions/runs/52368423183) | `c7950ed` | 19:26:21 | r2 | `skipped` |
| [52369414796](https://github.com/ducthangho/tra-luat/actions/runs/52369414796) | `b4c0abe` | 19:32:08 | r3 | `skipped` |
| [52410366431](https://github.com/ducthangho/tra-luat/actions/runs/52410366431) | `67014e0` | 23:41:07 | r3 | `skipped` |

Cả bốn diff từ base chỉ chứa `ops/specs/**`. Băm đặc tả tại hai HEAD đầu trùng nhau, hai HEAD sau cũng trùng nhau. Ba verdict trước đều là `changes_requested`.

Workflow `ops — mở PR bằng git` nhận sự kiện push rồi bỏ qua job theo điều kiện của nó. Các run này chứng minh thời điểm push, không chứng minh CI sản phẩm đạt.

Không tìm thấy quyết định miễn Q4 của ADR-0072 cho nhánh này. Quyết định công nhận sáu mục sổ chỉ xử lý nghĩa vụ ADR-0069.

**Mức P3** vì sai thứ tự công bố hồ sơ đã xảy ra, trong khi nội dung r3 vẫn nguyên băm, chưa có lease hay thay đổi sản phẩm và chưa thấy bằng chứng dùng việc push sớm làm quyền thi công.

**Gợi ý vá**

- **Nơi xử lý:** hồ sơ điều phối #2130 và quy trình công bố nhánh đặc tả.
- **Cách xử lý:** ghi nhận bốn sự kiện đã xảy ra, giữ nguyên lịch sử và lập bằng chứng xử lý theo M1. Những revision tiếp theo giữ tại máy đến khi approve, gom hồ sơ trước lần đẩy.
- **Phép kiểm:** đối chiếu `event`, `head_branch`, `head_sha`, băm đặc tả và thời điểm verdict. Đã thử đối chứng cho lần đẩy duy nhất sau approve, đẩy trước approve và đẩy lặp cùng revision.
- **Rủi ro:** xóa hoặc viết lại lịch sử để làm sạch số lần push sẽ làm mất bằng chứng kiểm toán.

Finding này còn mở. Reviewer không tự miễn P3.

## BẢNG LỚP

Nguồn wp2130 L1–L4 lần lượt là `d9375ed`, `93999a7`, `b4c0abe`, `67014e0`. Nguồn wp2124 L1–L3 lần lượt là `992cc73`, `13619f5`, `fd86993`, lưu tại `d185db2`.

| `class_slug` | Finding | Mức mở | Nguồn | Kết quả và phép kiểm đóng lớp |
|---|---|---|---|---|
| `lich-su-lop` | W2130-D1-F1 | Đóng | L1–L4 | Đếm lại sáu lớp kế thừa |
| `kiem-than-sai-bien-rao` | W2130-D1-F2 | Đóng | wp2124, L1–L4 | Ca mơ hồ sau cắt chưa được công nhận |
| `nghiem-thu-thieu-phan-chung` | W2130-D1-F3 | Đóng | L1–L4 | N1–N3 có đối chứng đúng đích |
| `muc-so-khong-dung-khuon` | W2130-D2-F1 | Đóng | L2–L4 | Đủ căn cứ chuyển tiếp cho sáu URL |
| `kich-hoat-mission-thieu-quyet-dinh-start` | W2130-D2-F2 | Đóng | wp2124 L3, L2–L4 | Tách ý chí start, E4 và đọc lại state |
| `hop-dong-packet-thieu-truong` | — | — | wp2124 L1–L2, L4 | YAML hợp đồng và kiểm nguồn ghim |
| `thieu-chot-tham-quyen-e5` | — | — | wp2124 L1–L3, L4 | Audit chủ kho và duyệt merge riêng |
| `mien-ci-hau-merge-thieu-neo` | — | — | wp2124 L1–L3, L4 | M8, ADR-0073 §6 và D10 |
| `hoi-e2-khong-thieu-nguon-luc` | — | — | wp2124 L2–L3, L4 | Không tự thêm điểm hỏi E2 |
| `mien-thieu-dieu-kien-ghi-ho` | — | — | wp2124 L1, L4 | Không sử dụng miễn CI hay cổng |
| `delta-doc-claims-sai-truong` | — | — | wp2124 L1–L3, L4 | Dùng strict chuẩn |
| `doi-base-bo-sot-dau-vao` | — | — | wp2124 L1, L4 | So hai ADR ngoài phạm vi hunk |
| `hoi-to-thieu-moc-hieu-luc` | — | — | wp2124 L1, L4 | First-parent, giữ hạn và thu hồi |
| `n4-gom-nham-readback-mission` | — | — | wp2124 L3, L4 | Đúng 14 mẫu trong `rb/` |
| `chu-ky-dung-mot-chuoi` | — | — | L1–L4 | Kiểm chuỗi chính xác và biên LF |
| `neo-thoi-gian-va-bac` | — | — | L1–L4 | Hai biên, sửa, sai lượt và bác |
| `pham-vi-cau-luat` | — | — | L1–L4 | Quét 118 tệp mỗi cây |
| `cay-va-pham-vi-diff` | — | — | L1–L4 | Đúng hai tệp, +21/−3 |
| `review-class-va-tran` | — | — | L1–L4 | Classifier và hai OID hợp lệ |
| `windows-m3-va-m9` | — | — | L1–L4 | M3 bước 3, M9 không bắt buộc |
| `lich-do-adr-0072` | — | — | L1–L4 | Đúng phạm vi test tập trung |
| `day-dac-ta-truoc-approve` | W2130-D4-F1 | **P3** | L4, bốn run GitHub | Ghi nhận sai thứ tự và xử lý trước merge |

**Tổng cộng 22 lớp đã xét, một lớp mở, một finding mới với bốn biểu hiện.**

### Điều kiện dừng và budget

- `U = {muc-so-khong-dung-khuon}`, `F = U`.
- Không có hai chuyển tiếp liên tiếp dưới 50% tại wp2130.
- `kiem-than-sai-bien-rao` giữ lịch sử bốn lần xuất hiện, gồm hai lần kế thừa.
- `muc-so-khong-dung-khuon` giữ lịch sử hai lần xuất hiện tại wp2130.
- Theo hồ sơ được giao, r3 đã dùng 2/2 lời gọi Codex và wp2130 đã dùng 3/3 revision đặc tả thông thường.
- Theo ADR-0069 Q4 mục 1, finding P3 ở lượt `approve` này không tạo lần xuất hiện để tính ngưỡng lặp.

Không cần thêm lượt review đặc tả cho nội dung r3 theo kết luận này. Nếu phát sinh nhu cầu đổi hợp đồng hoặc review thêm, phải xét đường ra Q3. State điều phối và bộ đếm launcher toàn cục chưa đo được.

## TỰ ĐO

### 1. Môi trường và N1

Linux x86_64, Python 3.13.18, Git 2.43.0, Pandoc 3.1.3, PyYAML 6.0.3 và 6.0.1 khi chạy `python3 -I`.

Clone thử mới dưới `/tmp`, `core.abbrev=7`, lịch sử không shallow.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp assignment |
| `sha256sum ops/specs/wp2130.md` | 0 | Khớp băm r3 |
| `git cat-file blob HEAD:ops/specs/wp2130.md \| sha256sum` | 0 | Khớp bản checkout |
| `git clone --shared --no-checkout` | 0 | Clone riêng |
| `git checkout --detach <base>` | 0 | Đúng base |
| `git apply "$DO/ban-thu.diff"` | 0 | Áp sạch |
| `git add -A` và `git write-tree` | 0 | Đúng T(H) |
| `git diff --cached --check` | 0 | Sạch |
| `git diff --cached -U1 \| cmp - "$DO/ban-thu.diff"` | 0 | Khớp byte |
| `git diff --check <base> <reviewed_sha>` tại checkout được giao | 0 | Sạch |

Cây thử N1 được dựng lại chính xác.

```text
856ffe23560ba9518e7e1892ab2eb09a0085bb1f

19  2  docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
2   1  docs/adr/0069-dung-som-vong-va.md
```

Lệnh tạo commit thử gặp rc 128 vì dịch vụ ký commit của môi trường không truy cập được trong sandbox. N1 được đo bằng `git write-tree` theo đúng công thức đặc tả. Không nhận commit thử gốc `9aee3f9…` là đã xác minh vì GitHub trả HTTP 422 khi truy vấn OID đó.

Đã tái dựng ba revision và thay `_Generated` thành `_Xenerated`.

| Revision | Tree gốc | Tree đột biến |
|---|---|---|
| r1 | `bd6f175e…` | `0220b9ee…` |
| r2 | `bea11f3c…` | `92ff7c2f…` |
| r3 | `856ffe23…` | `246969a3…` |

Cả ba đột biến đều bị N1 phân biệt.

Master đọc trực tiếp đã tiến tới `dbc536787ff2b379b513cbe2e358e7d3b5f20bd3`. Hai ADR của write set không đổi. Dựng lại theo mục 7 cho tree `5b91f85f31ce1b88938d3e964608241a2575c167`, cả hai cổng N2 đạt.

Đối chứng sửa bất đẳng thức thời gian Q6 ngoài hunk cho `git apply --check` rc 0 và phép so hai ADR với base rc 1. Điều kiện dừng của mục 7 bắt được thay đổi này.

### 2. N2 và N3

| Phép đo | rc | Bằng chứng |
|---|---:|---|
| `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | Sạch, 72 ADR và 72 dòng §20 |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | Sạch, 21 tệp, 0 chỗ chép doctrine |
| `cmp` hai output với hiện vật | 0 | Khớp byte |
| `python3 scripts/tl.py doc-claims-check --strict --json` | 0 | `ok=true`, 139 tệp, 0 hard flag, 394 advisory |
| Đổi ký tự CK | 0/0/0 | N2 và strict vẫn xanh, N1 lệch |
| Xóa trạng thái ADR-0069 | 9 | Thiếu đúng dòng trạng thái |
| Đổi khoảng trắng INV-01 | 9 | Lệch đơn vị khóa K01 |
| Thêm `wp2130_d4_khong_ton_tai` | 2 | L12 `TEST_ID_UNKNOWN` |
| Fixture K2 hợp lệ | 0 | Chấp nhận |
| Fixture K2 với job `failure` hoặc `skipped` | 12/12 | Thiếu K2 CI |
| Fixture K4 thiếu stdout, sai head, sai băm stdout | 12/12/12 | Thiếu K4 review offline |

Strict ban đầu rc 2 do clone được giao thiếu object lịch sử `f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd`. Fetch trong sandbox rc 128. Đã tải đúng tag `luu-tru/wp1748-t-g2` vào clone tạm với quyền được cấp, rc 0, xác nhận object là commit rồi chạy lại đạt.

SHA-256 output strict đạt là `0a93193419c3218f13b1c38fc2f1e27d0d752a2eb17fbf4b54437067cafff23e`.

N3 có đường đo thực tại `.github/workflows/ci.yml:407–408`. **CI PR sản phẩm toàn bộ vẫn `not_run`.**

### 3. M1 và các phản chứng biên thân

`python3 -I "$DO/do_mau.py" "$DO"/rb/*.json` rc 0. Output khớp `do-mau.txt` từng byte.

Đã đối chiếu 14 comment mẫu trên [#1995](https://github.com/ducthangho/tra-luat/issues/1995), [#2051](https://github.com/ducthangho/tra-luat/issues/2051), [#2046](https://github.com/ducthangho/tra-luat/issues/2046), [#2124](https://github.com/ducthangho/tra-luat/issues/2124) cùng ba bản lưu của #2130.

**17/17 bản lưu** khớp ID, URL, thân và thời điểm GitHub.

Trong 14 mẫu của `do/` có tám mẫu không có LF cuối trước CK và sáu mẫu có một LF. Sau cắt, cả 14 có một mapping YAML 12 khóa. Mười mục `xet_lai_cach_lam` trong bộ mẫu đã được đối chiếu với verdict nguồn.

CK dài 58 ký tự. Chuỗi trong đặc tả, diff, ADR sau áp patch và script đo trùng nhau.

| Ca thử | Kết quả tự đo | Kết luận M1 |
|---|---|---|
| Rào đủ + CK | GFM có một CodeBlock, mapping đạt | Công nhận hình dạng |
| Thiếu rào đóng | GFM nhận mapping, script bác | Chưa công nhận |
| Định nghĩa liên kết ngoài rào | GFM nhận mapping, script bác | Chưa công nhận |
| Văn bản thường sau rào | GFM thêm Para, script bác | Bác |
| Thân trần + CK | Mapping đạt sau cắt | Công nhận hình dạng |
| Mapping trần có `...` và chú thích | PyYAML vẫn nhận mapping | Chưa công nhận khi luật cũ chưa quyết rõ |
| Hai tài liệu YAML | Không còn một mapping | Bác |
| Chữ ký đổi một ký tự | Không cắt | Bác mẫu thử |
| Chữ ký lặp | Còn một chữ ký dư | Bác |
| Văn bản sau khối rồi CK | Còn văn bản dư | Bác |
| CK dùng CRLF hoặc thêm LF cuối | Không cắt | Bác mẫu thử |
| Thân không có CK | Giữ nguyên | Áp luật cũ |

Đã chạy 295 ca trong bộ thử đầu, rồi tách riêng hai tập đột biến theo trạng thái LF cuối thân.

| Dạng thân trước CK | Số phép thay/xóa từng ký tự | Số lần cắt |
|---|---:|---:|
| Thân trần và thân rào không kết bằng LF | 232 | 0 |
| Thân trần và thân rào kết bằng một LF | 232 | 4 |

Bốn trường hợp ở hàng thứ hai đều là xóa một trong hai LF đầu CK. LF cuối thân bù vào vị trí đó, khiến toàn bộ dữ liệu vẫn kết bằng đúng CK. Chuỗi nhận được trùng byte với thân không có LF cuối cộng CK hợp lệ.

Đây là giới hạn phân biệt nguồn gốc LF của phép đo. Không phát hiện ký tự nội dung tùy ý nào được phép cắt thêm.

### 4. Phạm vi quy phạm và áp dụng cho comment cũ

Đã quét bằng `git grep` kết hợp nối dòng và đọc theo đoạn trên **118 tệp mỗi cây**, gồm base, cây thử và master mới, trong `docs/`, `.claude/skills/`, `CLAUDE.md`, `CONTEXT.md`.

Ba câu cần trỏ được xác nhận tại ADR-0067 mục sổ, mục ủy quyền thường trực và ADR-0069 Q6. Chưa phát hiện câu quy phạm thứ tư cần sửa trong phạm vi được giao.

Tám vị trí cổng của §20 không có kết quả cho hai schema hoặc `doc-so`.

M1 khớp `ban-thu.diff`. Luật cũ vẫn để ngỏ một số ca biên, nhưng r3 đã quy định chưa công nhận đối với phần còn lại chưa được quyết rõ sau cắt. Với phạm vi thay đổi tài liệu này, cơ chế đó đủ để tránh dùng sự mơ hồ làm căn cứ công nhận thêm.

**Hệ quả cần lưu ý khi audit E5:** một comment cũ còn hạn, trước đây chỉ sai hình dạng vì chữ ký, có thể lần đầu đạt điều kiện hình dạng sau khi M1 land.

Đã thử mapping thường trực có thời hạn đúng 30 ngày. Phép đối chiếu thời gian loại ca đúng mốc hết hạn và ca đã thu hồi. Tìm kiếm GitHub chưa xác định được comment cấp quyền thường trực thật chịu tác động này. Không suy ra toàn kho không có.

### 5. Hợp đồng Packet, Mission và E5

Khối YAML mục 1 parse thành công. `mission_issue` là số nguyên 2128, hai đường dẫn `exact` khớp diff, `depends_on` rỗng và acceptance gồm N1–N3.

`_spec_merge` nhận nguồn ghim OID và bác ba đối chứng gồm ref trần, sai revision, sai băm.

`spec_hash` đóng băng, closure và các trường phái sinh của Dispatcher chưa được cấp ở trạng thái `proposed`. Chưa có căn cứ dùng bản đặc tả này để thi công.

Đọc [Mission #2128](https://github.com/ducthangho/tra-luat/issues/2128) và chạy `parse_mission_issue` thành công. Mission thực tế vẫn là **R1 `proposed`**, với `plan_hash`:

```text
901a752d75d11d01d14851d44895bcdf77d369489c304d4c2d8dc03d70ec28cc
```

[Comment 8160811330](https://github.com/ducthangho/tra-luat/issues/2128#issuecomment-8160811330) xác nhận R1 không còn duyệt được. R2 là mốc dự kiến sau review đặc tả.

Đã kiểm schema E4 của [tiền lệ #2009](https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8113469181) và chạy `MissionStartTest` với kênh GitHub giả lập trong RAM.

| Đối chứng | Kết quả |
|---|---|
| Đủ quyết định và E4 | rc 0, event và projection `running` |
| Duyệt băm có Mission R2 nhưng thiếu ý chí start | Máy vẫn có thể tạo `running` |
| Thiếu revision trong quyết định | `mismatch` |
| Thiếu khối E4 | `ConfigError` |
| Thiếu URL E4 | rc 2, không event |
| E4 sai `command_id` | rc 11, không event |
| E4 hết hạn, bị thu hồi, sai commit hoặc tree | rc 2, không event |
| Quyết định bị bác | `revoked` |
| Thiếu `expected_state_revision` | `invalid_schema` |
| R2 thiếu cửa sổ đóng | `HOLD` |

Ba ca `unittest` tập trung về quyết định, readback event và điều kiện cấp lease đều đạt, rc 0.

Mục 6 r3 đã tách đủ năm mốc thẩm quyền. Yêu cầu kiểm ý chí bắt đầu Mission riêng vẫn cần thiết vì máy chưa phân biệt đầy đủ.

Dẫn nguồn hậu merge qua ADR-0060 M8 và ADR-0073 mục 6 đủ để lần theo D10, lease cuối và `kiem-dong-wp`.

### 6. Review Class, lease và Windows

`_tinh_lop_tu_write_set` trả `sensitive` cho từng tệp và cả hai tệp.

Hai OID khai báo ADR-0053 và ADR-0055 đều đạt phép kiểm nguồn. Mỗi OID cho rc 0 tại commit khai báo, rc 128 tại cha đầu, có mặt trong first-parent của base và master đã fetch.

Đối chiếu **285/285** cặp tên ref và SHA với máy chủ, chênh lệch hai chiều bằng 0 tại thời điểm đo. Hai lệnh `python3 ops/lease_publish.py ai-dang-giu <tệp>` đều rc 0, `NGƯỜI_GIỮ 0`.

**Windows theo đúng thứ tự ADR-0060 M3**

| Bước | Kết quả trên diff sản phẩm |
|---|---|
| 1. PR lưu trữ M8 | Không khớp |
| 2. Đường dẫn bắt buộc, dòng mã nhạy nền hoặc khai `windows: required` | Không khớp |
| 3. Toàn bộ tệp Markdown trong `docs/**` | Khớp, dừng |

**Windows = `not_required`. M9 = không bắt buộc.**

`_phan_loai_windows` và `_cham_m9` xác nhận kết luận. Thêm khai báo `windows: required` làm classifier chuyển sang `required`.

Nếu đưa cả nhánh hồ sơ vào diff sản phẩm, classifier trả Windows `required`, M9 `True` vì có script Python. Phải giữ tách hồ sơ theo mục 3.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, N1, N2, strict cục bộ sau bổ sung object, lịch sử lớp, 17 readback, đối chứng M1, classifier, fixture Mission, validator |
| `failed` | Thứ tự push đặc tả theo ADR-0072 Q4, hình dạng nguyên trạng neo lượt 1 theo luật cũ, strict ban đầu thiếu object, tạo commit thử gặp lỗi dịch vụ ký |
| `skipped` | Bốn run workflow mở PR tự động đã quan sát |
| `not_run` | Selftest toàn bộ, Ruff, Windows, full mutant audit, CI PR sản phẩm, CI master sản phẩm, kích hoạt Mission thật |
| `not_measured` | Commit thử gốc `9aee3f9…`, Mission R2 thật, closure và generation tương lai, model/effort thực phục vụ, state điều phối và gate H/M tương lai |

Đã dọn clone và toàn bộ fixture thử.

Snapshot đầu/cuối giữ nguyên HEAD, tree, index, diff, untracked và ignored. Băm tổng nội dung 20.731 tệp tracked tại hai mốc đều là `2c4b1c07fc5efe24782215803ff5fab4dcc5967e55f0971273d60499c6a55456`. Snapshot chỉ chứng minh không có delta quan sát được tại hai mốc.

`/tmp/.git` là mount `tmpfs` chỉ đọc, rỗng, có sẵn trước lượt. Không tạo hoặc sửa mount này.

Không sửa checkout được giao, không đăng GitHub, không gọi LIVE và không sử dụng lời miễn Windows, mutant hay CI hậu merge.

## Bản ghi verdict_lop.v1

**Đường dẫn** `/tmp/wp2130-d4/dac_ta-4.json`

**SHA-256** `4360b6aa6949674a6154c3a03e82c65c537ebce83dacab0bb9bd9c485c9725e1`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2130-d4/dac_ta-4.json --truoc ops/specs/wp2130/review/verdict_lop/dac_ta-3.json

kiem-verdict HỢP LỆ: wp2130 dac_ta-4 ket_luan=approve
rc=0
```

JSON có một finding P3, hai dòng `bang_lop` đúng tập bắt buộc Q5 và một dòng `doi_chieu`. Đã kiểm lại sau khi dọn scratch, rc 0.

Approval này chỉ áp dụng cho review đặc tả r3 trên SHA đã nêu. P3 còn mở phải được xử lý theo ADR-0060 M1. Chưa có quyền đóng băng E5, kích hoạt Mission, cấp lease, merge hay land.

KET_LUAN: approve
