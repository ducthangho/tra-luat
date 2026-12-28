# REVIEW ĐẶC TẢ wp2130 — lượt 3

**Đề nghị sửa. Còn 1 finding P2. Tỷ lệ hội tụ lượt 2 → 3 đạt 3/4 = 75%.**

R3 đã xử lý ba finding về biên thân sau khi cắt chữ ký, phạm vi bằng chứng nghiệm thu và quyền kích hoạt Mission. Nghĩa vụ ghi sổ lượt 1 vẫn chưa được đáp ứng theo quy định đang có hiệu lực.

## Định danh lượt review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Nhánh | `ops/wp2130-spec-r1`, detached HEAD cùng OID |
| `reviewed_sha` | `b4c0abe317f87ab01dbe5a6663aa79057d6769b4` |
| Tree | `862dab7ba3f61a4c3e1ae5a331bdc28a63e0c46b` |
| Base được giao | `848aa3963602780333c813b3fe54d7efd031a24c` |
| Spec blob | `bc61045ff99ce0d0f9b688757e25252bc0d3b7a7` |
| SHA-256 r3 | `679018bbccc077f0c10fbe3fa118621f7836018f636172b7ee92539cdd347efb` |
| Trạng thái | `proposed`, chưa đóng băng, chưa có lease/generation |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `55eab42df3ca49f4b352ab873d96b9cb` |
| Session | `01a2be23-a0f7-7623-a225-8bff0edf0bcc` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |
| Trục review | `spec`, `standards_security` |

Đã kiểm băm trước khi đọc đặc tả. Blob Git và bản checkout khớp. Provider, execution surface và transport lấy từ `run.json`. Model và effort thực phục vụ theo biên nhận launcher hiện tại là `KHONG_DO_DUOC`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `93999a7bedb53e37a3e46fb75ee432174b696155`, SHA-256 đặc tả `9d9c90d2b49364aa2f92616b6a208b54a38fe23602f38e42254fc77bf2d7df77`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| W2130-D1-F2 — `kiem-than-sai-bien-rao` | **ĐÃ VÁ THẬT** | R3 dòng 76–101 và `ban-thu.diff:28–29` quy định chưa công nhận khi luật cũ chưa quyết rõ. Tái hiện được bất đồng ở ca thiếu rào đóng và định nghĩa liên kết ngoài rào. R3 đã quy định cách xử lý cả hai. |
| W2130-D1-F3 — `nghiem-thu-thieu-phan-chung` | **ĐÃ VÁ THẬT** | R3 dòng 116–130 giới hạn lời khai đúng phạm vi đo. Đột biến chữ ký làm lệch N1, N2 và strict cục bộ vẫn rc 0. Ba phản chứng còn lại lần lượt rc 9, 9, 2 đúng đích. |
| W2130-D2-F1 — `muc-so-khong-dung-khuon` | **VÁ HỜ** | R3 ghi đúng tình trạng lịch sử và đổi đường đăng từ lượt 2. Đọc lại GitHub cho thấy chỉ 1/2 neo bắt buộc hiện đạt. Neo lượt 1 vẫn phụ thuộc M1 chưa có hiệu lực. |
| W2130-D2-F2 — `kich-hoat-mission-thieu-quyet-dinh-start` | **ĐÃ VÁ THẬT** | R3 dòng 138–150 bổ sung E4. Fixture `MissionStartTest` xác nhận đường đúng rc 0, sai `command_id` rc 11, thiếu URL E4, hết hạn, thu hồi, sai commit hoặc tree đều rc 2 và không tạo event. |

### Lịch sử kế thừa

Đã chạy validator trên ba verdict wp2124 tại `d185db24f62f89398b3a354da353a3457730b497` và hai verdict wp2130. Cả năm lượt rc 0, khớp băm đặc tả và SHA ghi trong stdout tương ứng.

| Lớp kế thừa | wp2124 L1 | L2 | L3 | Số lần |
|---|---|---|---|---:|
| `mien-ci-hau-merge-thieu-neo` | Có | Có | Có | 3 |
| `thieu-chot-tham-quyen-e5` | Có | Có | Có | 3 |
| `kiem-than-sai-bien-rao` | Có | Có | Có | 3 |
| `delta-doc-claims-sai-truong` | Có | Có | Có | 3 |
| `hoi-e2-khong-thieu-nguon-luc` | — | Có | Có | 2 |
| `hop-dong-packet-thieu-truong` | Có | Có | Đóng | 2 |

Danh sách r3 dòng 158–161 khớp **6/6** lớp. [Đính chính trên #2130](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161339194) cũng khớp.

Các tỷ lệ đã tính lại là 3/8 và 1/6 của wp2124, sau đó 1/3 và 3/4 của wp2130.

## FINDINGS

### W2130-D2-F1 — P2 — `muc-so-khong-dung-khuon`

**Vị trí** `ops/specs/wp2130.md:162–173`, ADR-0067 dòng 62–64, ADR-0069 dòng 72–73, 110–135 và 139–144.

R3 đã thừa nhận mục sổ lượt 1 chưa đúng khuôn. Tuy nhiên, ADR-0069 Q4 mục 2 đòi một mục sổ mới neo đúng từng lượt từ lần xuất hiện thứ ba của lớp. Nghĩa vụ này đang có hiệu lực theo bảng chuyển tiếp của ADR-0069.

Mục 7 của r3 dự kiến công nhận neo lượt 1 sau khi chính M1 land. Hồ sơ hiện có chưa giải quyết nghĩa vụ ấy trong khoảng thời gian trước land.

**Bằng chứng tự đo**

Đã đọc lại toàn bộ bốn comment của [Issue #2130](https://github.com/ducthangho/tra-luat/issues/2130) hai lần. Hai bản lưu trong `review/rb-so2130-*.json` khớp nguyên thân, ID, URL và thời điểm.

| Thuộc tính | [Lượt 1](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161325285) | [Lượt 2](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161749479) |
|---|---|---|
| `luc` verdict | 19:05:53Z | 19:22:02Z |
| `created_at` | 19:11:12Z | 19:27:23Z |
| `updated_at == created_at` | Đạt | Đạt |
| Mapping và kiểu dữ liệu | Đạt | Đạt |
| SHA, băm, slug, lượt | Đạt | Đạt |
| Phần sau rào đóng | 59 byte | 1 LF |
| Toàn thân theo GFM | `CodeBlock`, `HorizontalRule`, `Para` | `CodeBlock` |
| Dòng đầu `bac:` | Không thấy | Không thấy |
| Đúng khuôn hiện hành | **Chưa đạt** | Đạt |

Các thời điểm đều thuộc ngày 28-12-2026 UTC. `luc` lượt 3 là `19:40:31Z`.

Đã thử đối chứng trên bản sao riêng.

| Trường hợp | Neo lượt 1 |
|---|---|
| Comment nguyên trạng theo luật hiện hành | Không đạt |
| Giả định M1 đã có hiệu lực | Đạt |
| Thân sạch ngay từ thời điểm đăng ban đầu | Đạt |
| Sửa comment cũ để bỏ chữ ký | Không đạt do `updated_at` |
| Đăng lại đúng `luc` lượt 2 | Không đạt do biên thời gian |
| Đăng lại sau `luc` lượt 2 | Không đạt |
| Dùng mục sổ lượt 2 thay lượt 1 | Không đạt |

Năm comment của [#2124](https://github.com/ducthangho/tra-luat/issues/2124) cũng có chữ ký bên ngoài rào. Trong đó bốn comment thuộc loại `xet_lai_cach_lam`, một comment thuộc loại `khac`.

R3 đã sửa lời khai và cách đăng mới. Theo protocol §8.3, chưa thể ghi đóng lớp khi biểu hiện bắt buộc vẫn tồn tại. Không thấy căn cứ chuyển tiếp hay quyết định miễn riêng cho nghĩa vụ này trong hồ sơ đã kiểm.

**Đề xuất sửa**

- **Nơi xử lý:** mục 7 và hồ sơ điều phối của #2130, vì đây là nghĩa vụ lịch sử Q4/Q6.
- **Hướng xử lý:** giữ nguyên comment cũ, ghi rõ tình trạng chưa đạt và xử lý bằng căn cứ có thẩm quyền độc lập với hiệu lực tương lai của M1. Nếu giữ chủ trương không dùng lời miễn và cần revision tiếp, áp đường ra Q3.
- **Phép kiểm đóng lớp:** đối chiếu toàn thân, từng cửa sổ thời gian, `updated_at`, `bac:` và căn cứ chuyển tiếp. Phản chứng phải bác sửa comment, đăng muộn và dùng neo khác lượt.
- **Rủi ro:** công nhận quá rộng có thể hợp thức hóa các mục sổ khác đang thiếu điều kiện hoặc làm sai lịch sử quyết định. Không sửa timestamp, không dùng M1 trước mốc hiệu lực.

## BẢNG LỚP

Nguồn L1, L2, L3 của wp2130 lần lượt là `d9375ed`, `93999a7`, `b4c0abe`. Nguồn wp2124 lần lượt là `992cc73`, `13619f5`, `fd86993`, lưu tại `d185db2`.

| `class_slug` | Finding | Mức mở | Nguồn | Phép kiểm và hướng đóng lớp |
|---|---|---|---|---|
| `lich-su-lop` | W2130-D1-F1 | Đóng | wp2124, L1–L3 | Đếm theo lượt, khớp sáu slug |
| `kiem-than-sai-bien-rao` | W2130-D1-F2 | Đóng | wp2124, L1–L3 | Chưa công nhận ca mơ hồ sau cắt |
| `nghiem-thu-thieu-phan-chung` | W2130-D1-F3 | Đóng | L1–L3 | N1–N3 có phản chứng đúng phạm vi |
| `muc-so-khong-dung-khuon` | W2130-D2-F1 | **P2** | wp2046 L4, L2–L3 | Giải quyết neo lượt 1 theo luật hiệu lực |
| `kich-hoat-mission-thieu-quyet-dinh-start` | W2130-D2-F2 | Đóng | wp2124 L3, L2–L3 | Tách ý chí start, E4 và readback |
| `hop-dong-packet-thieu-truong` | — | — | wp2124 L1–L2, L3 | YAML hợp đồng và K1 nguồn ghim |
| `thieu-chot-tham-quyen-e5` | — | — | wp2124 L1–L3, L3 | Audit chủ kho riêng trên H |
| `mien-ci-hau-merge-thieu-neo` | — | — | wp2124 L1–L3, L3 | M8, ADR-0073 §6 và D10 |
| `hoi-e2-khong-thieu-nguon-luc` | — | — | wp2124 L2–L3, L3 | Không đặt E2 mặc định |
| `mien-thieu-dieu-kien-ghi-ho` | — | — | wp2124 L1, L3 | Không sử dụng lời miễn |
| `delta-doc-claims-sai-truong` | — | — | wp2124 L1–L3, L3 | Dùng strict chuẩn |
| `doi-base-bo-sot-dau-vao` | — | — | wp2124 L1, L3 | Phát hiện thay đổi ngoài hunk |
| `hoi-to-thieu-moc-hieu-luc` | — | — | wp2124 L1, L3 | First-parent, giữ hạn và thu hồi |
| `n4-gom-nham-readback-mission` | — | — | wp2124 L3, L3 | `rb/` đúng 14 mẫu |
| `chu-ky-dung-mot-chuoi` | — | — | L1–L3 | 232 biến thể thay/xóa bị loại |
| `neo-thoi-gian-va-bac` | — | — | L1–L3 | Kiểm hai biên, sửa và bác |
| `pham-vi-cau-luat` | — | — | L1–L3 | Quét 118 tệp mỗi cây |
| `cay-va-pham-vi-diff` | — | — | L1–L3 | Đúng tree, hai tệp, +21/−3 |
| `review-class-va-tran` | — | — | L1–L3 | Classifier và hai OID hợp lệ |
| `windows-m3-va-m9` | — | — | L1–L3 | M3 bước 3, M9 không bắt buộc |
| `lich-do-adr-0072` | — | — | L1–L3 | Kiểm tập trung trước approve |

**Tổng cộng 21 lớp đã xét, 1 lớp mở, 1 finding.** Không có lớp mới hoặc tái mở trong lượt 3.

### Hội tụ và điều kiện dừng

- `U = 4`, `F = 3`, tỷ lệ **75%**.
- Chuyển tiếp trước đạt 33,33%. Chưa chạm dừng cứng do hai chuyển tiếp liên tiếp dưới 50%.
- `kiem-than-sai-bien-rao` giữ lịch sử bốn lần xuất hiện. Lượt này đã đóng, chưa phát sinh lần thứ năm.
- `muc-so-khong-dung-khuon` xuất hiện hai lần trong wp2130.
- R3 đã dùng hết trục ba revision đặc tả thông thường của ADR-0069 Q2. Nếu cần sửa tiếp, áp Q3 mục 1 đúng điều kiện thu hẹp hoặc Q3 mục 2 để tách. Không tự mở r4 cùng phạm vi, không `nang_tran`.

Chốt lặp `finding_id` trên đường state vẫn phải được xét độc lập. Chưa đo được state điều phối thực tế.

## TỰ ĐO

### 1. Môi trường và N1

Linux x86_64, Python 3.13.18, Git 2.43.0, Pandoc 3.1.3, PyYAML 6.0.3 và 6.0.1 khi chạy `python3 -I`. Clone tạm mới dưới `/tmp`, `core.abbrev=7`, lịch sử không shallow.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp assignment |
| `sha256sum ops/specs/wp2130.md` | 0 | Khớp r3 |
| `git cat-file blob HEAD:ops/specs/wp2130.md \| sha256sum` | 0 | Khớp checkout |
| `git clone --no-checkout --shared` | 0 | Clone riêng |
| `git checkout --detach <base>` | 0 | Đúng base |
| `git apply "$DO/ban-thu.diff"` | 0 | Áp sạch |
| `git add -A`, `git write-tree` | 0 | Khớp T(H) |
| `git diff --cached --check` | 0 | Sạch |
| `git diff --cached -U1 \| cmp - "$DO/ban-thu.diff"` | 0 | Khớp byte |
| `git diff --check <base> <H_thử>` | 0 | Sạch |

Commit thử độc lập `46b59024ba945d87e4ecdfde49be647e72218c9e`, có đúng một cha là base.

```text
T(H) = 856ffe23560ba9518e7e1892ab2eb09a0085bb1f

19  2  docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
2   1  docs/adr/0069-dung-som-vong-va.md
```

Tái dựng ba revision và thay `_Generated` thành `_Xenerated`.

| Revision | Tree gốc | Tree đột biến |
|---|---|---|
| r1 | `bd6f175e…` | `0220b9ee…` |
| r2 | `bea11f3c…` | `92ff7c2f…` |
| r3 | `856ffe23…` | `246969a3…` |

Cả ba đều phát hiện bằng N1. Hai số liệu lịch sử trong đặc tả khớp.

Master đọc lại trực tiếp đã tiến tới `fc4df4d0112536a27952c2dfaa27cf32cccb8610`. Hai ADR và bộ xử lý Mission không đổi. Dựng lại theo mục 7 cho tree `ae4678622c0c506cb727174b41c22e9651dc7ec0`, N2 đạt cả hai lệnh.

Đối chứng thay bất đẳng thức thời gian Q6 ngoài hunk cho `git apply --check` rc 0 và so hai ADR với base rc 1. Điều kiện dừng của mục 7 bắt được trường hợp này.

### 2. N2 và bước strict của N3

| Phép đo | rc | Dấu dương hoặc lỗi đúng đích |
|---|---:|---|
| `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | Sạch, 72 ADR và 72 dòng §20 |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | Sạch, 21 tệp, 0 chỗ chép |
| `cmp` hai output với hiện vật | 0 | Khớp byte |
| `python3 scripts/tl.py doc-claims-check --strict --json` | 0 | `ok=true`, 139 tệp, 0 hard flag, 394 advisory |
| Thay ký tự CK | 0/0/0 | Hai cổng N2 và strict vẫn xanh, N1 lệch |
| Xóa trạng thái ADR-0069 | 9 | Thiếu đúng dòng trạng thái |
| Đổi khoảng trắng INV-01 | 9 | Lệch đơn vị khóa K01 |
| Thêm `wp2130_d3_khong_ton_tai` | 2 | L12 `TEST_ID_UNKNOWN` |
| Fixture K2 với job `failure` hoặc `skipped` | 12/12 | Thiếu K2 CI |

Strict lần đầu rc 2 do clone thiếu object lịch sử `f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd`. Lần fetch trong sandbox rc 128. Đã lấy đúng tag `luu-tru/wp1748-t-g2` vào clone tạm, rc 0, và xác minh object là commit.

SHA-256 output strict đạt là `0a93193419c3218f13b1c38fc2f1e27d0d752a2eb17fbf4b54437067cafff23e`.

Workflow `.github/workflows/ci.yml:407–408` thực thi trực tiếp bước strict. **N3 toàn bộ trên PR vẫn `not_run`.**

### 3. M1, biên rào và readback

`python3 -I "$DO/do_mau.py" "$DO"/rb/*.json` rc 0. Output khớp `do-mau.txt` từng byte.

Đã đọc trực tiếp [#1995](https://github.com/ducthangho/tra-luat/issues/1995), [#2051](https://github.com/ducthangho/tra-luat/issues/2051), [#2046](https://github.com/ducthangho/tra-luat/issues/2046), [#2124](https://github.com/ducthangho/tra-luat/issues/2124) và [#2130](https://github.com/ducthangho/tra-luat/issues/2130).

- 14/14 mẫu và 2/2 mục sổ #2130 khớp readback.
- Tám mẫu có 0 LF trước CK, sáu mẫu có 1 LF.
- Cả 14 mẫu không có CR. Sau cắt, mỗi mẫu có một khối rào YAML chứa mapping 12 khóa.
- Mười mục `xet_lai_cach_lam` thuộc tập 14 mẫu khớp kiểu, slug, băm và cửa sổ thời gian sau phép cắt đề xuất.
- Bốn mục `khac` được tách riêng.

CK dài 58 ký tự. Chuỗi trong đặc tả, bản thử, ADR sau áp patch và script đo trùng nhau.

Đã chạy 280 ca thông tin và phản chứng, gồm 232 biến thể thay hoặc xóa từng ký tự CK trên thân trần và thân rào.

| Ca | Kết quả tự đo | Cách xử lý theo M1 r3 |
|---|---|---|
| Rào đủ + CK | Một CodeBlock, đúng mapping | Công nhận hình dạng |
| Thiếu rào đóng | GFM nhận mapping, script bác | Chưa công nhận |
| Định nghĩa liên kết ngoài rào | GFM nhận mapping, script bác | Chưa công nhận |
| Văn bản thường sau rào | GFM thêm Para, script bác | Bác |
| Thân trần + CK | Mapping đúng | Công nhận hình dạng |
| Thân trần có `...` và chú thích | PyYAML vẫn nhận mapping | Chưa công nhận khi luật cũ chưa quyết rõ |
| Chữ ký lệch một ký tự | Không cắt | Bác mẫu thử |
| Chữ ký lặp | Cắt một lần, còn chữ ký dư | Bác |
| Văn bản sau khối rồi CK | Còn văn bản dư | Bác |
| CK dùng CRLF hoặc có LF sau CK | Không cắt | Bác mẫu thử |
| Hai tài liệu YAML | Không còn một mapping | Bác |
| Thân không có CK | Giữ nguyên | Áp luật cũ |

Đã lặp lại các ca biên trên mapping thật của `8160796940`, `8161325285` và mapping thường trực bốn khóa.

`do_mau.py` còn giới hạn nhận diện scalar chứa ba backtick. Đặc tả đã giới hạn script ở phép đo thông tin. Kết luận quy phạm căn cứ vào M1 và luật cũ.

### 4. Phạm vi quy phạm và áp dụng cho comment cũ

Quét `git grep` và nối dòng để kiểm tra ngữ nghĩa trên **118 tệp mỗi cây** trong `docs/`, `.claude/skills/`, `CLAUDE.md`, `CONTEXT.md`. Xác nhận ba câu trỏ. Chưa phát hiện câu quy phạm thứ tư cần sửa.

Tám vị trí cổng của §20 không có kết quả cho hai schema hoặc `doc-so`.

Thử mapping `uy_quyen_thuong_truc.v1` có thời hạn đúng 30 ngày. Trước cắt CK, PyYAML báo `ComposerError`. Sau cắt, mapping đạt hình dạng. Ca hết hạn và ca đã thu hồi vẫn bị loại khi đối chiếu thời gian độc lập.

Một comment cũ còn hạn có thể lần đầu đạt điều kiện hình dạng sau khi M1 có hiệu lực. Đây là hệ quả cần giữ trong phạm vi audit E5. Tìm kiếm GitHub chưa xác định được comment cấp quyền thật chịu tác động này. Không suy từ kết quả tìm kiếm sang kết luận toàn kho không có.

### 5. Hợp đồng Packet, Mission và E5

Khối YAML mục 1 parse thành công. `mission_issue` là số nguyên 2128. Hai đường dẫn `exact` khớp diff, `depends_on` rỗng, acceptance gồm N1–N3.

`_spec_merge` nhận nguồn ghim OID r3 và bác ref trần. Các trường phái sinh của Dispatcher cùng lease tương lai chưa có để đo.

Đọc [Mission #2128](https://github.com/ducthangho/tra-luat/issues/2128) và chạy `parse_mission_issue`, rc 0. Trạng thái thực tế vẫn là R1 `proposed`, `plan_hash` bằng `901a752d75d11d01d14851d44895bcdf77d369489c304d4c2d8dc03d70ec28cc`.

[Comment 8160811330](https://github.com/ducthangho/tra-luat/issues/2128#issuecomment-8160811330) xác nhận R1 không còn duyệt được. R2 là mốc dự kiến sau review đặc tả.

Đã kiểm schema E4 của [tiền lệ #2009](https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8113469181) và chạy fixture `MissionStartReconciler` hoàn toàn giả lập.

| Đối chứng | Kết quả |
|---|---|
| Chỉ duyệt băm | `mismatch` |
| Duyệt Mission R2 và băm, thiếu ý chí start | Máy vẫn tạo `running` |
| Nêu sai Mission trong câu quyết định | Máy vẫn tạo `running` |
| Đủ quyết định và E4 | rc 0, event và projection `running` |
| Thiếu khối E4 | `ConfigError` |
| Thiếu URL E4 | rc 2, không event |
| E4 sai `command_id` | rc 11, không event |
| E4 hết hạn, thu hồi, sai commit hoặc tree | rc 2, không event |
| Quyết định bị bác | `revoked` |
| Thiếu `expected_state_revision` | `invalid_schema` |
| R2 thiếu cửa sổ đóng | `HOLD` |

Mục 6 đã giữ nghĩa vụ kiểm ý chí start bằng lời, cần thiết vì máy chưa phân biệt đầy đủ.

Fixture `_c1106` xác nhận K4 nhận review model hợp lệ với rc 0. Thiếu review, sai head hoặc sai băm stdout đều rc 12. Audit E5 của chủ kho vẫn là nghĩa vụ riêng.

Dẫn nguồn hậu merge qua ADR-0060 M8 và ADR-0073 mục 6 đủ để lần theo D10, lease cuối và `kiem-dong-wp`.

### 6. Review Class, lease và Windows

`_tinh_lop_tu_write_set` trả `sensitive` cho từng tệp và cả hai tệp.

Hai OID khai báo ADR-0053 và ADR-0055 đều đạt phép kiểm nguồn, rc 0 tại commit khai báo, rc 128 tại cha đầu, có mặt trong first-parent của base và master đã fetch.

Đối chiếu **282/282** cặp tên ref và SHA với máy chủ, chênh lệch hai chiều bằng 0. Hai lệnh `python3 ops/lease_publish.py ai-dang-giu <tệp>` đều rc 0, `NGƯỜI_GIỮ 0`.

**Windows theo thứ tự ADR-0060 M3**

| Bước | Kết quả trên diff sản phẩm |
|---|---|
| 1. PR lưu trữ M8 | Không khớp |
| 2. Đường dẫn bắt buộc, dòng mã nhạy nền hoặc khai `windows: required` | Không khớp |
| 3. Toàn bộ tệp Markdown trong `docs/**` | Khớp, dừng |

**Windows = `not_required`. M9 = không bắt buộc.**

`_phan_loai_windows` và `_cham_m9` xác nhận kết luận. Thêm khai báo `windows: required` làm classifier chuyển sang `required`.

Nếu nhập cả nhánh hồ sơ vào diff sản phẩm, classifier trả Windows `required`, M9 `True`. Cần giữ tách hồ sơ theo mục 3.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, N1, N2, strict cục bộ sau bổ sung object, lịch sử kế thừa, 16 readback, classifier, phép thử Mission và validator |
| `failed` | Neo Q6 lượt 1 theo luật hiện hành. Strict ban đầu thiếu object lịch sử đã được khắc phục trong clone tạm |
| `skipped` | Không có phép đo bắt buộc của lượt này bị bỏ qua |
| `not_run` | Selftest toàn bộ, Ruff, Windows, full mutant audit, CI PR, CI master, kích hoạt Mission thật |
| `not_measured` | Mission R2 thật, closure và generation tương lai, commit thử gốc `9aee3f9…`, model/effort thực phục vụ và gate H/M tương lai |

Đã dọn clone và toàn bộ fixture thử. Snapshot đầu/cuối giữ nguyên HEAD, tree, diff, index, untracked và ignored. SHA-256 tổng nội dung tracked tại hai mốc đều là `6cbe9e376f2f3e945ed200fc898fd8da773a81effd0d1144d0c03b7b1a3577ec`.

`/tmp/.git` là mount `tmpfs` chỉ đọc, rỗng, có sẵn trước lượt. Không tạo hoặc sửa mount ấy.

Không sửa checkout được giao, không đăng GitHub, không gọi LIVE và không sử dụng lời miễn.

## Bản ghi verdict_lop.v1

**Đường dẫn** `/tmp/wp2130-d3/dac_ta-3.json`

**SHA-256** `8ff38a09a931e4c079c7f884eaadfa93c7b921c1352a83f53c73eee14c6c3fe4`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2130-d3/dac_ta-3.json --truoc ops/specs/wp2130/review/verdict_lop/dac_ta-2.json

kiem-verdict HỢP LỆ: wp2130 dac_ta-3 ket_luan=changes_requested
rc=0
```

JSON có 1 finding, 4 dòng `bang_lop` theo tập bắt buộc Q5 và đủ 4 dòng `doi_chieu`. Đã kiểm lại sau khi dọn scratch, rc 0.

KET_LUAN: request_changes
