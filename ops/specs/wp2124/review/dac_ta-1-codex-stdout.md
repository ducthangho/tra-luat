# REVIEW ĐẶC TẢ wp2124 — lượt 1

**Đề nghị sửa.** Còn 8 finding thuộc 8 lớp, gồm 1 P1, 5 P2 và 2 P3. Bản thử tái lập đúng cây đã công bố. Hai vấn đề quan trọng nhất là phạm vi miễn D2 và việc bộ kiểm chấp nhận thân comment chứa nhiều khối rào.

## Định danh lượt review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2124-spec-r1`, checkout detached HEAD cùng OID |
| `reviewed_sha` | `992cc73c4ed6d63e209e889dcd7c54819efd935a` |
| Tree | `4acf830c91f6de6a6fd72a9f65b8ebfff721dfcd` |
| Base | `70b62c38b9b7f78fd896bdbb399b8a793f141885` |
| Spec blob | `4fb0dcec83e88fcc0670ad0006030eda2f19813f` |
| SHA-256 r1 | `c699d5f8cc62e38423bec9ad6126c9f88335d40b6fef86b04750cd7e4b8835d1` |
| Trạng thái | `proposed`, chưa đóng băng, chưa có generation/lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `8e95b8ce40db475092395854a8585fdd` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |

Đã kiểm băm blob và bản checkout trước khi đọc đặc tả. Hai băm khớp. Model và effort thực sự phục vụ theo biên nhận hiện có là `KHONG_DO_DUOC`. Executor dự kiến là `google_antigravity`, chưa có lượt thi công để xác minh họ model thực tế.

## FINDINGS

### D1-F1 — P1 — `mien-ci-hau-merge-thieu-neo`

**Vị trí** `ops/specs/wp2124.md:116–129`, `.claude/dev/packet_loop.py:4153–4158,4394–4445`, ADR-0073 §6.

N7 cho phép xin miễn D2 khi mọi mục nghiệm thu được ghi đều đạt hoặc được miễn, run đúng M và các mốc `not_measured` có lý do GraphQL bị chặn. Điều kiện này bỏ lọt `landed=false`, thiếu mục nghiệm thu và trạng thái khác `not_measured` của bốn mốc.

ADR-0073 §6 còn yêu cầu kiểm tay `landed=true`, đủ bốn mốc và nghiệm thu M8 khi chỉ miễn CI hậu merge qua D2. Đã xác minh ADR này land tại `fdc876c4e25f2018ad2d054db950a2f674f50a1e`, thuộc first-parent của base.

**Tự đo** bằng `kiem-dong-wp` thật trên kho fixture riêng, có D5 hoạt động và hai biên nhận dọn. Dòng miễn trong bảng là dữ liệu giả lập cục bộ, neo đúng M.

| Trường hợp | Không miễn | Miễn D2 | D2b ĐẠT |
|---|---:|---:|---|
| Đối chứng đủ điều kiện | 0 | 0 | Có |
| `landed=false`, CI success | 12 | 0 | Có |
| CI `cancelled` | 12 | 0 | Có |
| CI `skipped` | 12 | 0 | Có |
| CI `failure` | 12 | 0 | Có |
| `gate_output=failed` | 12 | 0 | Không |
| `checkout=failed` | 12 | 0 | Có |
| `workflow_definition=skipped` | 12 | 0 | Có |
| Thiếu N3 | 0 | 0 | Có |
| Thiếu N3, workflow `not_measured` | 12 | 0 | Có |
| Chỉ còn N1, workflow `not_measured` | 12 | 0 | Có |
| N1 `owner_waived` thiếu căn cứ, workflow `not_measured` | 12 | 0 | Có |
| `landed=false`, workflow và gate output `not_measured` | 12 | 0 | Không |
| Sai tree D3 | 12 | 12 | Có |
| Thiếu nguồn gate output `passed` | 12 | 12 | Không |
| Thiếu D5, workflow `not_measured` | 12 | 12 | Có |

R1 đã cấm dùng miễn che kết quả đỏ. Tuy nhiên, các trường hợp `landed=false`, thiếu N3 hoặc `skipped` vẫn qua được ba điều kiện đã viết. GraphQL bị chặn cũng không tự chứng minh mọi mốc provenance đều không đo được.

**Gợi ý vá** tại N7 và §6. Chốt tập khóa nghiệm thu bắt buộc, trạng thái hợp lệ từng khóa, căn cứ từng miễn, `landed=true`, bốn mốc và kết quả D2b. Phân biệt CI chưa hoàn thành, bị hủy, bị bỏ qua và thất bại. Nếu chỉ được miễn CI hậu merge, giữ nguyên các vế khác theo ADR-0073 §6. Dùng ma trận trên làm phản chứng. Tránh biến miễn D2 thành miễn toàn bộ điều kiện đóng WP.

### D1-F2 — P2 — `thieu-chot-tham-quyen-e5`

**Vị trí** `ops/specs/wp2124.md:20–22,131–145`, ADR-0067 dòng 41–55, 219–229, 266–267.

R1 xác định đúng E5 và yêu cầu chủ kho duyệt băm, duyệt merge. Còn thiếu hai nghĩa vụ độc lập trong trình tự thực hiện.

- Cấp lease cho write set chạm E5 phải có quyết định của chủ kho, không dùng ủy quyền thường trực.
- Packet chạm E5 cần chủ kho audit. Review Codex và quyết định M7 không tự thay audit này.

**Tự đo** bằng fixture `_c1106` với đường dẫn ADR-0067 và `kiem-merge` thật. Chỉ có biên nhận model hợp lệ, không có human audit, cổng trả rc 0. Bỏ cả model và human thì rc 12 tại K4. Vì vậy K4 xanh một mình không chứng minh đã thực hiện đủ QĐ3 của ADR-0067.

**Gợi ý vá** bổ sung `pham_vi_e`, dẫn QĐ2–QĐ5 và tách bốn mốc duyệt băm, cấp lease, audit exact H, duyệt merge M7. Kiểm phản chứng thiếu từng mốc. Giữ phân biệt audit với approval để tránh dùng một comment cho nhiều quyền ngoài nội dung chủ kho đã quyết.

### D1-F3 — P2 — `kiem-than-sai-bien-rao`

**Vị trí** `ops/specs/wp2124/do/kiem_than.py:22–40`, đặc tả dòng 67–76, 111–112.

Bộ kiểm tìm dấu đóng bằng `trong.find("\n" + DONG)`. Cách tìm này bỏ qua dấu đóng Markdown thụt 1–3 khoảng trắng. Một giá trị YAML nhiều dòng có thể khiến phần văn bản nằm ngoài khối rào thực tế vẫn được bộ kiểm nhận.

**Tự đo** bằng cách thay riêng `hoan_tac` của readback `8158395939` bằng đoạn sau, giữ nguyên các khóa còn lại và chữ ký.

````text
hoan_tac: |
  ```
  text outside
  ```yaml
````

| Biến thể | `kiem_than.py` | `pandoc -f gfm -t json` |
|---|---:|---|
| Thụt 1 khoảng trắng | 0 | Hai `CodeBlock`, một `Para` ở giữa |
| Thụt 2 khoảng trắng | 0 | Hai `CodeBlock`, một `Para` ở giữa |
| Thụt 3 khoảng trắng | 0 | Hai `CodeBlock`, một `Para` ở giữa |
| Thụt 4 khoảng trắng | 0 | Một `CodeBlock` |
| Khối lồng bắt đầu ở cột 0 | 1 | Bị bộ kiểm bác |

Ba ca đầu vẫn dựng được mapping 12 khóa. Bộ kiểm báo `rào+chữ ký` dù có văn bản ngoài rào.

Chiều ngược lại cũng lệch. YAML trần có giá trị chuỗi chứa ba backtick bị bác rc 1. Viết cùng giá trị bằng ba escape `\x60` thì rc 0. Hai mapping sau `safe_load` bằng nhau.

**Gợi ý vá** xác định rõ cú pháp rào được hỗ trợ và nhận diện dấu đóng theo dòng. Có thể tham khảo `_RAO_DONG` trong `packet_loop.py`. Thêm đối chứng thụt 0–4, rào dài hơn, dấu ngã, backtick trong scalar và hai khối thật. Tránh chữa bằng cách cấm mọi backtick trong YAML.

### D1-F4 — P2 — `delta-doc-claims-sai-truong`

**Vị trí** `ops/specs/wp2124.md:108–110,171`, `scripts/tl_core/workflow.py:1203–1217,1482–1538`.

N3 yêu cầu so tập `layer, file, claim, kind, text`. Cả 394 phần tử đầu ra thực tế đều thiếu `kind` và `text`. Trường giải thích lỗi là `reason`, đôi khi có thêm `detail`.

**Tự đo**

- Truy cập `flags[0]["kind"]` phát sinh `KeyError`.
- Dùng `.get()` rồi thay riêng `reason` của cờ cứng, phép so theo năm trường vẫn cho bằng nhau.
- Thay một lần xuất hiện của advisory lặp bằng advisory khác đã có sẵn, giữ nguyên tổng số, phép so tập vẫn cho bằng nhau.
- JSON gốc của base và bản thử thực tế bằng nhau từng byte.

**Gợi ý vá** dùng phép so riêng `flags` và `advisories`, giữ số lần xuất hiện, `reason`, `detail` và trạng thái `layers_skipped`. Với base hiện tại có thể dùng `cmp` toàn bộ JSON. Nếu bỏ `line` để chịu dịch dòng, ghi rõ giới hạn. Khóa bằng hai phản chứng trên để tránh bỏ lọt lỗi mới cùng `claim`.

### D1-F5 — P2 — `doi-base-bo-sot-dau-vao`

**Vị trí** `ops/specs/wp2124.md:101–110,131–137`.

§7 yêu cầu dừng nếu thay đổi trong hai ADR làm `git apply` hỏng. Chỉ trường hợp thay đổi ở tệp khác mới có yêu cầu tường minh dựng lại cây và đo lại trước lease. Còn thiếu đường xử lý khi chính ADR đổi nghĩa ở ngoài hunk mà patch vẫn áp được.

**Tự đo** trên base giả lập `3bb3cb9a992f963487e3e7cc7afb6ea5c54b2a8f`, chỉ sửa một dòng ADR-0069 Q6 vế 4, đổi `sớm hơn hẳn` thành `không muộn hơn`.

| Phép đo | Kết quả |
|---|---|
| `git apply --check` | rc 0 |
| Áp patch và dựng cây | `a4fd4e37bf22255933bc1d61fd53ed531bd90206` |
| `git diff --check` | rc 0 |
| N2 | Cả hai cổng rc 0 |
| N3 | Cả hai rc 1, JSON bằng nhau |
| Biên thời gian Q6 | Đã đổi từ `<` thành `≤` |

**Gợi ý vá** phân loại mọi thay đổi base, kể cả chính hai ADR khi áp patch thành công. Đọc lại quan hệ với M1, Q6 và quyền hạn, dựng lại cây và đo lại. Thay đổi làm đổi hợp đồng phải đi qua revision mới theo §5. Giữ ca đổi dấu bất đẳng thức làm đối chứng để tránh đồng nhất áp patch thành công với tương thích ngữ nghĩa.

### D1-F6 — P3 — `mien-thieu-dieu-kien-ghi-ho`

**Vị trí** `ops/specs/wp2124.md:113–129`, protocol §10.2.3.

R1 đã yêu cầu xác nhận exact SHA, ghi hộ theo ADR-0067, đăng ngoài rào và lưu JSON. Còn thiếu yêu cầu ghi riêng lý do, phạm vi, hạn và điều kiện thay thế trong cùng comment miễn K6/K7. Câu xin miễn và báo chủ kho cũng cần mã E phù hợp.

**Tự đo** bằng fixture kích hoạt đồng thời K6/K7.

| Dữ liệu | rc |
|---|---:|
| Thiếu cả hai dòng miễn | 12 |
| Chỉ hai dòng miễn đúng H, thiếu thông tin bổ sung | 0 |
| Hai dòng miễn sai H | 12 |
| Hai dòng đúng H nhưng CI bắt buộc đỏ | 12 |

**Gợi ý vá** hoàn thiện §6 theo đường E của §10.2.3, nêu rõ bước và neo được chủ kho xác nhận, cách đối chiếu readback, ghi `owner_waived` và giữ kết quả gốc. Kiểm thiếu từng trường bằng tay. Không mở rộng hai dòng này sang K2.

Mức P3 vì diff sản phẩm hiện tại không kích hoạt K6 `required` hay M9.

### D1-F7 — P2 — `hop-dong-packet-thieu-truong`

**Vị trí** `ops/specs/wp2124.md:1–23,52–63,139–145`, protocol §3.2.

Đặc tả và [Issue #2124](https://github.com/ducthangho/tra-luat/issues/2124) chưa xác định `schema_version`, `mission_issue`, `depends_on`, `environment` và `risk`. Việc ghi Claude Code cloud trong mô tả nguồn lỗi không xác định môi trường thi công của Antigravity.

**Tự đo** quét cả tệp cho kết quả 0 lần xuất hiện của năm trường trên. Issue hiện không có comment bổ sung. Phép gọi `_spec_merge` với nguồn ghim OID và hash đúng vẫn đọc được identity, nên K1 cũng không phát hiện thiếu những trường này.

**Gợi ý vá** bổ sung các trường hợp đồng còn thiếu trước khi đóng băng, làm rõ quan hệ Mission hoặc căn cứ cho packet độc lập. Đối chiếu từng trường với nguồn điều phối và lease khi cấp. Không tự khai các trường phái sinh thuộc Dispatcher hoặc tự tạo generation cho bản `proposed`.

### D1-F8 — P3 — `hoi-to-thieu-moc-hieu-luc`

**Vị trí** `ban-thu.diff:18–30,35–40`, ADR-0067 mục *Hiệu lực và chuyển tiếp*, ADR-0069 Q1 và mục *Hiệu lực và chuyển tiếp*.

M1 đã nói rõ áp cho comment cũ. Tuy nhiên, câu được đưa vào ADR chưa xác định mốc bắt đầu áp ngoại lệ của wp2124. Hai ADR vẫn giữ nguyên các câu không hồi tố. Cách đọc ngoại lệ riêng về hình dạng có căn cứ, nhưng thời điểm áp và hệ quả đối với hồ sơ đã xử lý còn dễ bị hiểu rộng.

**Tự đo** thêm 26 comment dạng mục sổ ngoài sáu mẫu, thuộc bảy Issue. Bộ kiểm nhận 23 comment, trong đó có cả [mục đóng băng đặc tả #1769](https://github.com/ducthangho/tra-luat/issues/1769#issuecomment-7838206271). Việc nhận hình dạng có tác động ngoài lớp `xet_lai_cach_lam`.

Ba comment của [#1995](https://github.com/ducthangho/tra-luat/issues/1995#issuecomment-8102492564) chỉ có hai LF trước `---`. Cả ba bị bác đúng theo danh sách cho phép hiện tại. Thêm một LF vào dữ liệu thử thì được nhận.

**Gợi ý vá** ghi mốc land wp2124 trên first-parent master và giới hạn ngoại lệ vào hình dạng thân khi đọc lại. Giữ nguyên thời điểm, bác quyết định, thu hồi, hết hạn, lịch sử verdict và quyết định tách. Giữ ca hai LF là âm nếu chủ kho vẫn chọn đúng một chuỗi. Tránh để việc công nhận hình dạng tự phục hồi quyền đã mất hiệu lực.

## BẢNG LỚP

Nguồn chung của mọi dòng là lượt `dac_ta-1`, SHA `992cc73c4ed6d63e209e889dcd7c54819efd935a`.

| `class_slug` | Finding | Mức mở | Phạm vi và phép kiểm đóng lớp |
|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | D1-F1 | P1 | Khóa đủ vế D2, D2b, D3–D5 và ma trận trạng thái M8 |
| `thieu-chot-tham-quyen-e5` | D1-F2 | P2 | Bốn quyết định độc lập, thử thiếu từng mốc |
| `kiem-than-sai-bien-rao` | D1-F3 | P2 | Đối chiếu YAML với biên rào Markdown, thụt 0–4 và scalar |
| `delta-doc-claims-sai-truong` | D1-F4 | P2 | So đúng schema, thay `reason` và số lần xuất hiện |
| `doi-base-bo-sot-dau-vao` | D1-F5 | P2 | Thay nội dung ADR ngoài hunk, giữ patch áp được |
| `mien-thieu-dieu-kien-ghi-ho` | D1-F6 | P3 | Kiểm đủ trường miễn và readback ngoài rào |
| `hop-dong-packet-thieu-truong` | D1-F7 | P2 | Đối chiếu trường tối thiểu §3.2 trước freeze |
| `hoi-to-thieu-moc-hieu-luc` | D1-F8 | P3 | Chốt mốc ngoại lệ và thử hồ sơ lịch sử |
| `chu-ky-dung-mot-chuoi` | — | — | 59/59 thay ký tự và 59/59 xóa ký tự bị bác |
| `muc-so-khong-dung-khuon` | — | — | Sáu mẫu nguồn được nhận theo M1, giữ lịch sử D4-F1 của wp2046 |
| `neo-thoi-gian-va-bac` | — | — | Kiểm thời điểm, chỉnh sửa và dòng đầu `bac:` |
| `pham-vi-cau-luat` | — | — | Quét 118 tệp, xác nhận ba vị trí luật cần sửa |
| `cay-va-pham-vi-diff` | — | — | Tái dựng đúng tree, hai tệp, +17/−3 |
| `review-class-va-tran` | — | — | Classifier và OID land của ADR-0053/0055 |
| `windows-m3-va-m9` | — | — | Phân loại riêng diff sản phẩm và nhánh hồ sơ |
| `lich-do-adr-0072` | — | — | Test tập trung trước approve, selftest nhánh mã sau approve |
| `lich-su-lop` | — | — | Đếm lại bốn verdict wp2046, kiểm điều kiện kế thừa |

Tổng cộng 17 lớp đã xét, 8 lớp mở, 8 finding. Các biến thể phản chứng cùng cơ chế đã được gom trong từng finding. Lượt đầu chưa có đối chiếu tiền nhiệm, tỷ lệ hội tụ `N/A`.

## TỰ ĐO

### 1. Môi trường và cây thử

Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.1, Pandoc 3.1.3, `core.abbrev=7`.

`$DO` là đường dẫn tuyệt đối tới `ops/specs/wp2124/do` trong checkout được giao. Các phép thử sử dụng clone mới dưới `/tmp`, không chép hiện vật vào cây sản phẩm.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD^` | 0 | Khớp định danh đầu báo cáo |
| `sha256sum ops/specs/wp2124.md` | 0 | Khớp băm r1 |
| `git show HEAD:ops/specs/wp2124.md \| sha256sum` | 0 | Khớp băm r1 |
| `git clone --no-checkout --no-hardlinks …` | 0 | Clone không shallow |
| `git checkout --detach <base>` | 0 | Base đúng OID |
| `git apply "$DO/ban-thu.diff"` | 0 | Áp sạch |
| `git add -A` và `git write-tree` | 0 | `5a8b000b0b33934df5ea7a7766c8bfc718072ac7` |
| `git diff --check <base> <H_thử>` | 0 | Không lỗi |
| `git diff -U1 <base> <H_thử> \| cmp - "$DO/ban-thu.diff"` | 0 | Khớp từng byte |

Commit thử độc lập `04abcf8f3e9eb29f103ee28e42018f8ebb88156c`, đúng một cha là base. Không có object commit thử `e3c72b08…` của tác giả trong clone được giao, nên không xác nhận được chính commit tạm ấy. Tree đã được tái lập độc lập.

`git diff --numstat` trả rc 0.

```text
15  2  docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
2   1  docs/adr/0069-dung-som-vong-va.md
```

### 2. N2 và N3

| Lệnh | Base | Bản thử | Kết quả |
|---|---:|---:|---|
| `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | 0 | 72 ADR, 72 dòng, khớp 1–1 |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | 0 | 21 tệp, 0 chỗ chép doctrine |
| `python3 scripts/tl.py doc-claims-check --json` | 1 | 1 | 139 tệp, 394 phát hiện |
| `python3 scripts/tl.py doc-claims-check --strict --json` | 2 | 2 | Cùng lỗi L2 |
| `cmp` hai JSON thường | 0 | | Bằng nhau từng byte |
| `cmp` hai JSON strict | 0 | | Bằng nhau từng byte |

Băm JSON thường của cả hai cây là `bca7e951f668c62095156e1845cdd500ea84f5ce708adf5df23da7695d02c120`.

Có 1 cờ cứng và 393 advisory, không lớp quét nào bị bỏ qua. Cờ cứng là `SHA_NOT_A_COMMIT` tại ADR-0060 dòng 79, OID `f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd`.

**N3 đạt delta thực đo bằng 0.** Kết quả gốc của lệnh vẫn là `failed`. Chưa có căn cứ công nhận CI bắt buộc đã xanh.

### 3. N4 và phản chứng độc lập

| Lệnh hoặc ca | rc | Kết quả |
|---|---:|---|
| `python3 -I "$DO/kiem_than.py" --tu-thu` | 0 | `TONG: 15/15` |
| `python3 -I "$DO/kiem_than.py" "$DO"/rb-*.json` | 0 | 6/6 `rào+chữ ký` |
| Chữ ký lệch | 1 | Bị bác |
| Văn bản thừa | 1 | Bị bác |
| Chữ ký lặp | 1 | Bị bác |
| Chữ ký thêm một LF | 0 | Được nhận |
| Chữ ký thêm hai LF | 1 | Bị bác |
| Thân trần kèm chữ ký | 1 | `ComposerError` |
| Hai khối rào thông thường | 1 | Bị bác |
| Rào lồng thụt 1–3 khoảng trắng | 0 | Lọt, D1-F3 |
| Mapping `uy_quyen_thuong_truc.v1` có rào và chữ ký | 0 | Được nhận về hình dạng |
| Thêm nhãn ghi hộ trước khối rào | 1 | Bị bác |

Kết quả tự thử và readback tái lập đúng nội dung hiện vật đã giao sau khi chuẩn hóa đường dẫn hiển thị.

### 4. Đối chiếu GitHub, Q6 và hồi tố

Đã đọc [Issue #2124](https://github.com/ducthangho/tra-luat/issues/2124), toàn bộ comment trả về của [#2046](https://github.com/ducthangho/tra-luat/issues/2046) và [#2051](https://github.com/ducthangho/tra-luat/issues/2051) qua GitHub connector. Không đăng hoặc sửa comment.

| Comment | Loại | Kiểm tra |
|---|---|---|
| [8120469704](https://github.com/ducthangho/tra-luat/issues/2051#issuecomment-8120469704) | `xet_lai_cach_lam` | Đúng khoảng lượt 1 |
| [8158395939](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158395939) | `xet_lai_cach_lam` | Đúng khoảng lượt 3 |
| [8158396479](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396479) | `xet_lai_cach_lam` | Đúng khoảng lượt 3 |
| [8158396979](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396979) | `khac` | Không dùng neo Q6 |
| [8158901876](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158901876) | `xet_lai_cach_lam` | Đúng khoảng lượt 4 |
| [8158902559](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158902559) | `khac` | Không dùng neo Q6 |

Sáu comment đều khớp `.body`, URL, tài khoản, `created_at` và `updated_at` với JSON trong hồ sơ. Cả sáu có 12 khóa, `updated_at == created_at`. Không tìm thấy dòng đầu `bac:` trong hai tập comment đã đọc.

Phép đối chiếu YAML và lịch sử verdict độc lập trả rc 0 sau khi sửa lỗi đọc thuộc tính `style` của node không phải scalar trong script đo tạm. Đối chứng tại đúng biên dưới được nhận, đúng biên trên bị bác, comment đã chỉnh sửa bị bác. Chữ ký sau một dòng `bac:` đúng mẫu không thay dòng đầu.

Mâu thuẫn giữa nhãn ghi hộ bắt buộc và thân đúng một khối YAML của ủy quyền thường trực vẫn tồn tại như §9 đã khai. M1 chưa giải quyết nghĩa vụ này và chữ ký không chứng minh danh tính.

Đã đọc bốn verdict wp2046 tại `d8a3501fd4bd3afed8364c05b25bda53fa34a262`. Lớp `muc-so-khong-dung-khuon` chỉ xuất hiện ở lượt 4, cùng năm lớp finding khác. Việc công nhận hình dạng sáu mẫu không tự mở lại wp2046 hoặc xóa lịch sử ấy.

### 5. Phạm vi luật, Review Class và trần

- `git grep` trên base và phép quét nối dòng theo đoạn trên 118 tệp thuộc `docs/`, `.claude/skills/`, `CLAUDE.md`, `CONTEXT.md` đều hoàn tất. Không phát hiện câu luật thứ tư quy định toàn thân mục sổ ngoài ba vị trí đã sửa.
- `git grep -l` trên toàn bộ Python tracked của base tìm thấy bảy script đo lịch sử thuộc wp1466. Chưa thấy cổng runtime đọc lược đồ mục sổ.
- `_tinh_lop_tu_write_set` trả `sensitive` cho từng ADR và cho cả write set.
- ADR-0053 và ADR-0055 đều có đúng một dòng khai. Với cả hai OID, `git cat-file -e` tại commit land trả 0, tại cha đầu trả 128, kiểm first-parent của `origin/master` trong bản sao đạt. Không có dòng khai ADR-0052.
- Diff sản phẩm nằm trong trần kích thước. ADR-0069 Q2 áp mức thấp hơn trên các trục tương ứng. Đây là lời gọi review đặc tả đầu tiên theo hồ sơ được giao.

Độ tươi đầy đủ của tất cả ref lease trên máy chủ là `not_measured`. Bản sao được giao chỉ có bốn ref `origin/ops/*`. Không suy từ đó rằng write set đang trống trên toàn máy chủ.

### 6. Chốt Windows M3 và M9

**Đối tượng thi công là diff hai ADR từ base đến cây thử.**

| Bước M3 | Kết quả |
|---|---|
| 1 — Làn lưu trữ M8 | Không khớp |
| 2 — Đường dẫn, dòng mã nhạy nền hoặc khai `windows: required` | Không khớp |
| 3 — Toàn bộ là Markdown trong `docs/**` | Khớp, dừng |

**Windows = `not_required`.** `_phan_loai_windows` trả cùng kết quả. Đối chứng thêm dòng khai `windows: required` trả `required`, xác nhận thứ tự ưu tiên.

**M9 = không bắt buộc.** `_cham_m9` trả `False`.

Đo riêng diff nhánh hồ sơ từ base đến `reviewed_sha` cho kết quả `required` và M9 `True`, do có `ops/specs/wp2124/do/kiem_than.py` chứa `encoding=`. R1 đã tách hồ sơ khỏi PR sản phẩm. Phải giữ sự phân tách đó khi thi công.

Không yêu cầu chạy Windows hoặc full mutant audit.

### 7. Tổng hợp trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, N1, N2, đối chiếu JSON N3, 15 ca có sẵn, sáu readback, classifier, đối chiếu OID và validator verdict |
| `failed` | Lệnh doc-claims ở cả hai cây, phản chứng biên rào N4, các điều kiện còn thiếu của N7 |
| `skipped` | Không có ca tự đo bị bỏ qua |
| `not_run` | Selftest toàn bộ, Ruff, Windows, full mutant audit, CI PR và CI master thật |
| `not_measured` | Độ tươi toàn bộ ref lease, commit thử tạm của tác giả, model/effort thực sự phục vụ, quyền và kết quả gate của H/M tương lai |

Đã dọn clone, worktree và fixture do lượt này tạo. Checkout cuối lượt giữ nguyên HEAD, tree, index, diff và băm tập hiện vật. Không có tệp untracked mới. `.codex/` đã được Git bỏ qua từ đầu lượt. `/tmp/.git` là thư mục rỗng chỉ đọc có sẵn trước lượt, được giữ nguyên.

## Bản ghi verdict_lop.v1

Đường dẫn ` /tmp/wp2124-d1/dac_ta-1.json` (không tính khoảng trắng trình bày trước dấu `/`).

SHA-256 `03ed0ce4a26707580a9b79481ea10207d47ab0a07ffa06c1f8e147a1b4bffb91`.

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2124-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2124 dac_ta-1 ket_luan=changes_requested
rc=0
```

Bản ghi JSON chứa đúng tám lớp có finding theo ADR-0069 Q5. Bảng lớp đầy đủ của lượt nằm trong báo cáo này.

KET_LUAN: request_changes
