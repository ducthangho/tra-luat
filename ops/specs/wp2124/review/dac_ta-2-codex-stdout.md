# REVIEW ĐẶC TẢ wp2124 — lượt 2

**Đề nghị sửa.** Còn 6 finding thuộc 6 lớp, gồm 1 P1 và 5 P2. Ba trong tám lớp của lượt trước đã đóng. Bản thử tái lập đúng cây công bố, nhưng còn lỗi biên rào CRLF, thứ tự audit E5 và điều kiện nghiệm thu hậu merge.

## Định danh lượt review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2124-spec-r1`, detached HEAD cùng OID |
| `reviewed_sha` | `13619f59cf244b0be4d07295f5b8d620e7a0a4d0` |
| Tree | `43363b3c012bc55cc223cdfd135a5bc5a13113b1` |
| Base | `70b62c38b9b7f78fd896bdbb399b8a793f141885` |
| Spec blob | `541bc702540757d485eecf5598cce1340fb2547b` |
| SHA-256 r2 | `a2ac8433d6d9f17106d296aaea7d1876889b5b618830c44b3788122b7e394dcc` |
| Trạng thái | `proposed`, chưa đóng băng, chưa có generation/lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `f78c7ee6b1ff411cbe82a1ed1c4c62a3` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |

Đã kiểm băm blob và bản checkout trước khi đọc đặc tả. Hai băm khớp. Đã đối chiếu [Issue #2124](https://github.com/ducthangho/tra-luat/issues/2124).

Provider, execution surface và transport lấy từ `run.json`. Model và effort thực sự phục vụ theo bằng chứng launcher hiện có là `KHONG_DO_DUOC`. Executor dự kiến là Antigravity, chưa có lượt thi công để xác minh identity thực tế.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `992cc73c4ed6d63e209e889dcd7c54819efd935a`, đặc tả có SHA-256 `c699d5f8cc62e38423bec9ad6126c9f88335d40b6fef86b04750cd7e4b8835d1`. Đã đọc cả JSON verdict và stdout.

| Finding | Phân loại | Bằng chứng tự đo trên r2 |
|---|---|---|
| D1-F1 | **VÁ SINH LỖI MỚI** | Bỏ miễn D2, khóa đủ N1–N7. Nhưng N7 yêu cầu khai `passed` trước khi có thể đo chính điều kiện đóng WP. Fixture trước D10 trả rc 12. |
| D1-F2 | **VÁ SINH LỖI MỚI** | Đã tách bốn mốc E5. Audit K4 đăng trên PR bằng hoặc sau thời điểm run đầu tiên trả rc 12. |
| D1-F3 | **VÁ HỜ** | Thụt 1–3 với LF bị bác đúng. Chỉ đổi LF sau dấu đóng bên trong thành CRLF thì cả ba lại được nhận. |
| D1-F4 | **VÁ SINH LỖI MỚI** | `cmp` bắt được thay `reason` và số lần. Hai JSON bị cắt ở 4.096 byte vẫn cho `cmp` rc 0. |
| D1-F5 | **ĐÃ VÁ THẬT** | Thay bất đẳng thức Q6 ngoài hunk, patch và N2/N3 vẫn đạt. Phép so hai ADR trả rc 1, kích hoạt đúng điểm dừng mới của §7. |
| D1-F6 | **ĐÃ VÁ THẬT** | Đã bỏ sử dụng lời miễn dựng sẵn. Diff sản phẩm cho Windows `not_required`, M9 `False`. |
| D1-F7 | **VÁ HỜ** | Có đủ tên năm trường từng thiếu. `mission_issue: null` chưa đáp ứng kiểu số của §3.2. Đường `init --mission null` trả rc 2. |
| D1-F8 | **ĐÃ VÁ THẬT** | ADR có mốc first-parent và giới hạn hồi tố. Sáu readback khớp GitHub. Đo lại 26 mục lịch sử được 23 đạt, ba mục #1995 bị bác đúng. |

**Tỷ lệ hội tụ theo lớp là 3/8 = 37,5%.** Đây là chuyển tiếp đầu tiên dưới 50%. Chưa đủ hai chuyển tiếp liên tiếp để kích hoạt dừng cứng theo ADR-0069 Q4 mục 4.

## FINDINGS

### D1-F1 — P1 — `mien-ci-hau-merge-thieu-neo`

**Vị trí** `ops/specs/wp2124.md:147–158`, ADR-0070 D1, D2, D10, ADR-0073 §6, `.claude/dev/packet_loop.py:4394–4445`.

N7 yêu cầu M8 có đúng bảy khóa nghiệm thu đều `passed`, trong đó có N7. Đồng thời chính N7 đòi `kiem-dong-wp` rc 0 và `D2b ĐẠT`.

ADR-0070 và ADR-0073 quy định thứ tự bắt buộc sau merge.

```text
Bằng chứng hậu merge
→ M8 đăng và đọc lại
→ Dọn đợt 1
→ Nhả lease
→ Dọn đợt 2
→ D10 trỏ URL M8
→ kiem-dong-wp
→ Đóng WP
```

Vì vậy tại thời điểm đăng M8 chưa có kết quả cuối cùng để ghi `N7: passed`.

**Tự đo** trên kho fixture riêng có D5 hoạt động, dùng cổng thật, không miễn, nguồn D2b hợp lệ.

| Thời điểm | Giá trị N7 | rc | Mốc thiếu |
|---|---|---:|---|
| Ghi M8, chưa nhả lease | `not_run` | 12 | D2, D4, D5 |
| Ghi M8, chưa nhả lease | `passed` | 12 | D4, D5 |
| Sau nhả, mới có biên nhận đợt 1 | `passed` | 12 | D5 |
| Đủ D10 | `not_run` | 12 | D2 |
| Đủ D10 | `passed` | 0 | Không |

Cả năm trường hợp đều in `D2b ĐẠT`.

**Gợi ý vá** tách N7 thành phần nghiệm thu hậu merge có thể đo trước M8 và thủ tục đóng WP kiểm sau D10. Chỉ ghi `passed` cho phần đã đo. Giữ `kiem-dong-wp` rc 0 thành điều kiện bắt buộc trước khi đóng. Khóa sửa đổi bằng bảng năm ca trên, tránh chuyển D4/D5 thành điều kiện của `landed`.

### D1-F2 — P2 — `thieu-chot-tham-quyen-e5`

**Vị trí** `ops/specs/wp2124.md:160–172`, ADR-0063 dòng 10–18, `.claude/dev/packet_loop.py:3649–3700`.

R2 yêu cầu chủ kho tự đăng `human_exact_head_audit.v1` trên PR, dẫn ADR-0063 K4.

Candidate mới chịu điều kiện `updated_at` của audit phải sớm hơn run GitHub đầu tiên trên H. Theo trình tự M5/M12 và ADR-0072 Q1, PR nháp được mở sau push. Đặc tả chưa đưa ra đường thực hiện bảo đảm điều kiện thời gian của K4.

**Tự đo** bằng `_c1106`, fixture có hai đường dẫn ADR và run sự kiện `pull_request`.

| Hồ sơ | rc |
|---|---:|
| Chỉ model hợp lệ | 0 |
| Thiếu cả model và human | 12 |
| Model và human, audit trước run đầu 1 giây | 0 |
| Audit đúng thời điểm run đầu | 12 |
| Audit sau run đầu 1 giây | 12 |
| Tạo trước nhưng sửa sau run đầu | 12 |
| Chọn run muộn hơn để đối chiếu | 12 |
| Human audit sai H | 12 |
| Human audit do agent đăng | 12 |
| Đổi URL audit sang Issue | 12 |

Thông báo của ba ca sai thời điểm là `candidate mới cần human review trước push M5/M12`.

**Gợi ý vá** xác định rõ đường sử dụng K4 và đường chứng minh chủ kho audit theo QĐ3. Nếu K4 sử dụng biên nhận Codex, phải quy định riêng bằng chứng audit E5 có thẩm quyền, đúng thời điểm và được đọc lại. Nếu sử dụng human K4, phải chứng minh được trình tự đáp ứng ADR-0063 trước khi đóng băng. Giữ bộ ca biên thời gian và tránh đồng nhất K4 model xanh với audit E5.

### D1-F3 — P2 — `kiem-than-sai-bien-rao`

**Vị trí** `ops/specs/wp2124/do/kiem_than.py:17–28,37–56,67–92`, đặc tả dòng 93–95, 141–143, `ban-thu.diff:23–25`.

Bộ kiểm chia dòng bằng `split("\n")` và chỉ bỏ dấu cách, tab khi nhận diện dấu đóng. CR còn lại cuối dòng làm mất dấu đóng Markdown.

**Tự đo** thay riêng `hoan_tac` của readback `8158395939`, giữ các khóa còn lại và chữ ký. Dữ liệu phản chứng dưới đây dùng dạng escape để thể hiện chính xác xuống dòng.

```python
"hoan_tac: |\n  ```\r\n  text outside\n  ```yaml\n"
```

| Thụt | LF | CRLF tại dấu đóng bên trong | Pandoc GFM với CRLF |
|---:|---:|---:|---|
| 0 | 1 | 1 | Hai khối mã |
| 1 | 1 | **0** | Hai `CodeBlock`, một `Para` ở giữa |
| 2 | 1 | **0** | Hai `CodeBlock`, một `Para` ở giữa |
| 3 | 1 | **0** | Hai `CodeBlock`, một `Para` ở giữa |
| 4 | 0 | 0 | Một `CodeBlock` |

Ba ca lọt đều dựng được mapping 12 khóa. Mapping trước và sau thay LF bằng CRLF bằng nhau. Bỏ chữ ký ngoài cùng vẫn lọt.

Ma trận tự thử còn thiếu khả năng phát hiện một số lỗi đã tuyên bố đo.

| Đột biến thử độc lập | `--tu-thu` | Ca độc lập |
|---|---|---|
| Bỏ nhận diện riêng thụt 2 | 24/24 | Lọt |
| Bỏ nhận diện riêng thụt 3 | 24/24 | Lọt |
| Bỏ kiểm dòng rào của thân trần | 24/24 | Lọt |
| Bỏ nhận diện dấu ngã của thân trần | 24/24 | Lọt |

Có 24 tên ca nhưng chỉ 23 thân khác nhau. `chu_ky_hai_dong_trong` và `chu_ky_hai_lf` dùng cùng dữ liệu. Ca thụt 3 hiện có chứa YAML vốn không parse được khi bỏ chốt đang thử.

Chiều ngược lại cũng còn lỗi. Một scalar nhiều dòng trong YAML trần chứa dòng ```` ```text``` ```` bị bác, trong khi Pandoc GFM không dựng `CodeBlock` cho dòng ấy.

**Gợi ý vá** xác định biên dòng Markdown cho LF, CRLF và CR, hoặc quy định rõ và bác đầu vào có xuống dòng ngoài miền hỗ trợ. Giữ nguyên byte đuôi chữ ký khi so. Dùng mapping hợp lệ cho từng ca thụt 1–4 và từng đột biến trên để chứng minh ca chết vì đúng tính chất. Làm rõ phạm vi cú pháp rào đối với comment cũ không có chữ ký, tránh vô tình thu hẹp những dạng trước đây hợp lệ.

### D1-F4 — P2 — `delta-doc-claims-sai-truong`

**Vị trí** `ops/specs/wp2124.md:137–140`, `scripts/tl_core/workflow.py:1482–1553`.

R2 sửa được lỗi chọn trường bằng cách so nguyên tệp. Tuy nhiên, điều kiện đạt hiện chỉ là `cmp` rc 0. Hai đầu ra cùng hỏng vẫn bằng nhau.

**Tự đo**

| Phản chứng | rc lệnh gốc | rc `cmp` |
|---|---|---:|
| Hai JSON thật, không đổi | 1 / 1 | 0 |
| Thay một ký tự `reason` | — | 1 |
| Thay số lần xuất hiện advisory | — | 1 |
| Thay `layers_skipped` một phía | — | 1 |
| Giới hạn kích thước tệp bằng `ulimit -f 4` | 1 / 1 | **0** |
| Base thử thiếu dữ liệu L8 ở cả hai phía | 1 / 1 | **0** |

Ca giới hạn kích thước cho hai tệp cùng 4.096 byte, cả hai tiến trình đều báo `OSError: [Errno 27] File too large`. `python3 -m json.tool` trả rc 1 vì chuỗi JSON bị cắt.

Base thử `54e2766b9764ded5a7d40873885916035f978bba` có dữ liệu parser surface rỗng. Cả hai báo cáo đều ghi `layers_skipped.L8`, `cmp` vẫn rc 0.

**Gợi ý vá** yêu cầu hai báo cáo đọc được, đúng schema, đủ lớp bắt buộc, số tệp quét dương, mã thoát phù hợp với kết quả JSON và có bằng chứng hoàn tất. Sau đó so nguyên byte. Giữ các ca thay `reason`, thay số lần, cắt tệp và bỏ lớp. Tránh biến rc 1 do lỗi ghi tệp thành bằng chứng delta hợp lệ.

### D1-F7 — P2 — `hop-dong-packet-thieu-truong`

**Vị trí** `ops/specs/wp2124.md:24–43`, protocol §3.1–§3.2.

Đã bổ sung `schema_version`, `depends_on`, `environment`, `risk` và tên trường `mission_issue`. Giá trị `mission_issue` vẫn là `null`, trong khi schema tối thiểu §3.2 quy định `<number>`.

Đặc tả giải thích đây là packet độc lập do chủ kho giao trực tiếp. Chưa tìm thấy điều khoản hiện hành cho phép dùng `null` trong hợp đồng này. Ngoại lệ khởi tạo hạ tầng tại §3.1 áp dụng cho hai packet thủ công có điều kiện riêng.

**Tự đo**

- Parse YAML r2 trả `mission_issue = None`.
- Issue #2124 có 0 comment bổ sung tại thời điểm đọc.
- `_spec_merge` nhận nguồn ghim OID/hash của r2.
- `packet_loop.py init --packet 2124 --mission null --executor google_antigravity --reviewer codex` trả rc 2.
- Bỏ đối số `--mission` cũng trả rc 2.

Đường state là tùy chọn. Kết quả trên chỉ chứng minh đường ấy không tiếp nhận khai báo hiện tại, đồng thời K1 không kiểm đầy đủ hợp đồng §3.2.

**Gợi ý vá** xác định Mission có thẩm quyền và ghi số Issue tương ứng, hoặc dẫn ngoại lệ bền được protocol thừa nhận cho packet độc lập. Kiểm đồng thời nguồn giao việc, kiểu trường, đường điều phối dự kiến và lease trước freeze. Không tự chọn số Issue để làm xanh parser.

### D2-F1 — P2 — `hoi-e2-khong-thieu-nguon-luc`

**Vị trí** `ops/specs/wp2124.md:144–155,190–191`, ADR-0067 dòng 21–36, protocol §10.2.3 và §12.

N7 yêu cầu dừng và hỏi chủ kho theo E2 cho mọi kết luận CI khác `success` hoặc khi một mốc chưa đo được.

E2 đòi có thiếu hụt tài nguyên hoặc quyền cụ thể. Protocol §10.2.3 đã cho Dispatcher đường A để xử lý một số lượt đỏ hoặc gián đoạn trong allowance, đồng thời yêu cầu đọc lại log và artifact trước khi xin phép đo bổ sung.

**Tự đo** `kiem-dong-wp` trả rc 12 cho `failure`, `cancelled`, `skipped`, `neutral`, `timed_out` và `action_required` khi không miễn. Các kết quả ấy chứng minh phải giữ chặn đóng WP. Chúng chưa xác định đã hết allowance, thiếu máy hay thiếu quyền.

**Gợi ý vá** tách điều kiện dừng đóng WP khỏi điều kiện hỏi E2. Quy định đọc lại evidence, xử lý theo các đường được cấp của §10.2.3, chỉ hỏi khi thiếu nguồn lực hoặc quyền thật sự và mang theo mức đã dùng, phần còn thiếu, mục đích. Kiểm riêng ca còn allowance, hết allowance, lỗi cần vá và mốc thiếu quyền. Giữ nguyên yêu cầu xử lý CI đỏ.

## BẢNG LỚP

Nguồn `L1` là SHA `992cc73c4ed6d63e209e889dcd7c54819efd935a`. Nguồn `L2` là SHA `13619f59cf244b0be4d07295f5b8d620e7a0a4d0`.

| `class_slug` | Finding | Mức mở | Nguồn | Phép kiểm đóng lớp hoặc kết quả |
|---|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | D1-F1 | P1 | L1→L2 | Tách nghiệm thu M8 và kiểm đóng sau D10 |
| `thieu-chot-tham-quyen-e5` | D1-F2 | P2 | L1→L2 | Bốn mốc E5 và biên thời gian K4 |
| `kiem-than-sai-bien-rao` | D1-F3 | P2 | L1→L2 | LF/CRLF, thụt 0–4, scalar, đột biến |
| `delta-doc-claims-sai-truong` | D1-F4 | P2 | L1→L2 | Xác nhận báo cáo đầy đủ trước `cmp` |
| `doi-base-bo-sot-dau-vao` | D1-F5 | Đóng | L1→L2 | Đổi Q6 ngoài hunk kích hoạt dừng |
| `mien-thieu-dieu-kien-ghi-ho` | D1-F6 | Đóng | L1→L2 | Không sử dụng miễn dựng sẵn |
| `hop-dong-packet-thieu-truong` | D1-F7 | P2 | L1→L2 | Kiểm kiểu và căn cứ Mission |
| `hoi-to-thieu-moc-hieu-luc` | D1-F8 | Đóng | L1→L2 | Mốc first-parent, 26 mục lịch sử |
| `hoi-e2-khong-thieu-nguon-luc` | D2-F1 | P2 | L2 | Phân biệt chặn và thiếu quyền |
| `chu-ky-dung-mot-chuoi` | — | — | L2 | 59/59 thay và 59/59 xóa ký tự bị bác |
| `muc-so-khong-dung-khuon` | — | — | L2 | Sáu mẫu nguồn được nhận, bảo toàn lịch sử wp2046 |
| `neo-thoi-gian-va-bac` | — | — | L2 | Biên dưới, biên trên, sửa comment, dòng đầu |
| `pham-vi-cau-luat` | — | — | L2 | Quét 118 tệp, ba câu luật liên quan |
| `cay-va-pham-vi-diff` | — | — | L2 | Đúng tree, hai tệp, +21/−3 |
| `review-class-va-tran` | — | — | L2 | Classifier và OID land của hai ADR |
| `windows-m3-va-m9` | — | — | L2 | Phân loại riêng sản phẩm và hồ sơ |
| `lich-do-adr-0072` | — | — | L2 | Lịch tập trung phù hợp đường không dùng state |
| `lich-su-lop` | — | — | L2 | Đọc lại bốn verdict wp2046, kiểm kế thừa |

Tổng cộng **18 lớp đã xét, 6 lớp mở, 6 finding**. Có 5 lớp mang sang, 1 lớp mới, 3 lớp đóng. Không đổi slug hay ID để xóa lịch sử.

Theo hồ sơ được giao, đây là revision thứ hai qua review, lời gọi review đặc tả đầu tiên trên r2. Các finding mang sang giữ nguyên ID. Chốt `finding_id` lặp hai lần của đường state vẫn phải được điều phối đối chiếu riêng theo ADR-0069 Q4.

## TỰ ĐO

### 1. Môi trường và N1

Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.1, Pandoc 3.1.3. Hai clone độc lập dưới `/tmp`, không shallow, ghim `core.abbrev=7`.

`$DO` là đường dẫn tuyệt đối đến `ops/specs/wp2124/do` của checkout được giao.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD^ HEAD^^` | 0 | Khớp chuỗi được giao |
| `sha256sum ops/specs/wp2124.md` | 0 | Khớp SHA-256 r2 |
| `git show HEAD:ops/specs/wp2124.md \| sha256sum` | 0 | Khớp SHA-256 r2 |
| `git clone --no-checkout --no-hardlinks …` | 0 | Hai clone mới |
| `git checkout --detach <base>` | 0 | Đúng base |
| `git apply "$DO/ban-thu.diff"` | 0 | Áp sạch |
| `git add -A` và `git write-tree` | 0 | `4bbf19fc32af634ded9105492bb78b1f52bf0b79` |
| `git diff --check <base> <H_thử>` | 0 | Không lỗi |
| `git diff -U1 <base> <H_thử> \| cmp - "$DO/ban-thu.diff"` | 0 | Khớp từng byte |

Commit thử độc lập là `30af83e31735caf027bcdcf2f50ffe7b5c2c7203`, có đúng một cha là base.

```text
19  2  docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
2   1  docs/adr/0069-dung-som-vong-va.md
```

Đổi riêng một ký tự trong chữ ký của ADR tạo tree `ed4133912bfaebe6b30268f610cdc9115e21f8cf`. Hai cổng N2 vẫn rc 0 nhưng N1 phát hiện lệch tree.

### 2. N2 và N3

| Lệnh | Base | Bản thử | Kết quả |
|---|---:|---:|---|
| `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | 0 | 72 ADR, 72 dòng §20 |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | 0 | 21 tệp, 0 chỗ chép doctrine |
| `python3 scripts/tl.py doc-claims-check --json` | 1 | 1 | 139 tệp, 394 phát hiện |
| `python3 scripts/tl.py doc-claims-check --strict --json` | 2 | 2 | Cùng lỗi L2 |
| `cmp` hai JSON thường | 0 | | Khớp từng byte |
| `cmp` hai JSON strict | 0 | | Khớp từng byte |

Hai JSON thường dài 76.283 byte, cùng SHA-256 `bca7e951f668c62095156e1845cdd500ea84f5ce708adf5df23da7695d02c120`. Khớp cả hai hiện vật đã giao.

Có 1 cờ cứng và 393 advisory, `layers_skipped` rỗng. Cờ cứng là `SHA_NOT_A_COMMIT` tại ADR-0060 dòng 79.

Phản chứng bỏ dòng trạng thái ADR-0069 làm `adr-song` trả rc 9. Thay khoảng trắng trong đơn vị khóa INV-01 làm `doctrine-scan` trả rc 9.

**Delta N3 thực đo bằng 0.** Lệnh gốc vẫn `failed`. CI thực tế chưa đo, và bước strict của workflow vẫn cần được đối chiếu trên môi trường CI.

### 3. N4 và phạm vi M1

| Lệnh hoặc trường hợp | rc | Kết quả |
|---|---:|---|
| `python3 -I "$DO/kiem_than.py" --tu-thu` | 0 | 24/24 |
| `python3 -I "$DO/kiem_than.py" "$DO"/rb-*.json` | 0 | 6/6 |
| Chữ ký lệch một ký tự | 1 | Bác |
| Văn bản thừa hoặc chữ ký lặp | 1 | Bác |
| Thêm một LF cuối chữ ký | 0 | Nhận |
| Thêm hai LF cuối chữ ký | 1 | Bác |
| Thân trần kèm chữ ký | 1 | `ComposerError` |
| Hai khối rào thông thường | 1 | Bác |
| Rào lồng LF thụt 1–3 | 1 | Bác |
| Rào lồng CRLF thụt 1–3 | 0 | Lọt, D1-F3 |
| Mapping ủy quyền thường trực có rào và chữ ký | 0 | Nhận hình dạng |
| Thêm dòng nhãn ghi hộ trước rào | 1 | Bác |

Output tự thử và readback khớp từng byte với hiện vật khi dùng cùng cách hiển thị tên tệp.

`ban-thu.diff` sửa đủ ba câu trỏ, giữ chuỗi chữ ký cố định, không thêm khóa quyết định và giữ mốc first-parent. Phạm vi hai loại comment phù hợp Issue #2124.

Mâu thuẫn cũ giữa nhãn ghi hộ và thân đúng một khối YAML vẫn còn theo §9. Một comment được nhận về hình dạng cũng chưa chứng minh danh tính người quyết hoặc hiệu lực ủy quyền.

### 4. GitHub, hồi tố và Q6

Đã đọc GitHub qua connector, không đăng hoặc sửa comment.

| Comment | Loại | Kết quả |
|---|---|---|
| [8120469704](https://github.com/ducthangho/tra-luat/issues/2051#issuecomment-8120469704) | `xet_lai_cach_lam` | Đúng khoảng lượt 1 |
| [8158395939](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158395939) | `xet_lai_cach_lam` | Đúng khoảng lượt 3 |
| [8158396479](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396479) | `xet_lai_cach_lam` | Đúng khoảng lượt 3 |
| [8158396979](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396979) | `khac` | Không dùng làm neo Q6 |
| [8158901876](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158901876) | `xet_lai_cach_lam` | Đúng khoảng lượt 4 |
| [8158902559](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158902559) | `khac` | Không dùng làm neo Q6 |

Sáu mẫu khớp nội dung, ID, URL, tài khoản, `created_at` và `updated_at`. Mỗi mapping có 12 khóa. Đối chứng nhận đúng biên dưới, bác đúng biên trên và bác trường hợp bị chỉnh sửa. Chữ ký được nối sau dòng `bac:` không thay đổi dòng đầu.

Đã chạy lại bộ kiểm trên 26 comment lịch sử thuộc #1769, #1929, #1939, #1944, #1971, #1995 và #2059.

- 20 mục có chữ ký đạt.
- 3 mục không có chữ ký đạt.
- 3 mục #1995 có hai LF bị bác, gồm `8102492564`, `8102790262`, `8103114489`. Thêm một LF vào dữ liệu thử thì cả ba đạt.
- [Mục đóng băng đặc tả #1769](https://github.com/ducthangho/tra-luat/issues/1769#issuecomment-7838206271) được nhận về hình dạng.

Lượt 1 không lưu đủ danh sách 26 ID, nên chưa xác minh được tập lấy lại trùng hoàn toàn tập cũ.

Đã đọc lại bốn verdict wp2046 tại `d8a3501fd4bd3afed8364c05b25bda53fa34a262`. Lớp `muc-so-khong-dung-khuon` chỉ xuất hiện ở lượt 4. Không có căn cứ mở lại wp2046 hoặc xóa quyết định tách.

### 5. Ma trận N7

Đã chạy 36 tổ hợp fixture của `kiem-dong-wp`, mỗi tổ hợp chạy cả có và không có miễn D2 giả lập cục bộ. D5 lấy đúng cơ chế hiện hành và có hai biên nhận dọn, trừ ca cố ý thiếu.

| Trường hợp | Không miễn | Miễn D2 | D2b ĐẠT |
|---|---:|---:|---|
| Đối chứng đủ điều kiện | 0 | 0 | Có |
| `landed=false` | 12 | 0 | Có |
| CI `cancelled`, `skipped`, `failure` | 12 | 0 | Có |
| CI `pending`, `neutral`, `timed_out`, `action_required` | 12 | 0 | Có |
| `gate_output=failed` | 12 | 0 | Không |
| `checkout=failed` | 12 | 0 | Có |
| `workflow_definition=skipped` | 12 | 0 | Có |
| `run`, `checkout` hoặc `workflow_definition=owner_waived` | 0 | 0 | Có |
| Thiếu N3 | 0 | 0 | Có |
| Thiếu N3, workflow `not_measured` | 12 | 0 | Có |
| Chỉ N1, workflow `not_measured` | 12 | 0 | Có |
| N1 miễn thiếu căn cứ, workflow `not_measured` | 12 | 0 | Có |
| `landed=false`, workflow và gate output chưa đo | 12 | 0 | Không |
| Sai tree D3 | 12 | 12 | Có |
| Thiếu nguồn gate output | 12 | 12 | Không |
| Thiếu D5 | 12 | 12 | Có |
| Thêm N8 `passed` hoặc thiếu N7 | 0 | 0 | Có |
| N7 `failed` | 12 | 0 | Có |
| N7 `owner_waived` | 0 | 0 | Có |
| Sai `ci_master.head_sha` hoặc `event` khai trong M8 | 0 | 0 | Có |
| Sai `run_id` hoặc `run_attempt` | 12 | 12 | Không |

R2 đã chặn bằng câu chữ phần lớn trường hợp cổng máy còn nhận. Người lập M8 vẫn phải kiểm đúng tập khóa, từng trạng thái và nguồn REST. Không được suy đủ N7 từ riêng rc 0.

### 6. Base, phạm vi và Review Class

- Thay riêng Q6 vế 4 từ `sớm hơn hẳn` sang `không muộn hơn` trên base thử `1357399ab06025ad2a75a0902c4dbcdb7a3b7cc6`. Patch áp được, tree thử `ac3b76005d47a762b369f057515e156b6147860d`. N2 rc 0, N3 cùng rc 1 và `cmp` rc 0. So hai ADR với base gốc trả rc 1, đúng điều kiện dừng mới.
- Quét 118 tệp trên mỗi cây thuộc `docs/`, `.claude/skills/`, `CLAUDE.md`, `CONTEXT.md`, kết hợp `git grep` và nối dòng theo đoạn. Không phát hiện câu luật thứ tư bắt buộc toàn thân mục sổ ngoài ba vị trí đã sửa.
- Quét tám vị trí cổng §20 cho `uy_quyen_quyet_dinh`, `uy_quyen_thuong_truc`, `doc-so` đều 0 dòng. Bảy tệp Python khớp trên base đều thuộc hồ sơ đo lịch sử wp1466.
- `_tinh_lop_tu_write_set` trả `sensitive` cho từng ADR và cả hai.
- ADR-0053 và ADR-0055 có đúng một dòng khai tương ứng. `git cat-file -e` tại hai OID land trả 0, tại cha đầu trả 128. Cả hai thuộc first-parent `origin/master` trong bản sao. Không có dòng khai ADR-0052.
- Diff sản phẩm nằm trong trần kích thước. ADR-0069 Q2 áp trần thấp hơn trên các trục tương ứng.

Độ tươi toàn bộ ref lease máy chủ chưa đo được. Không suy rằng write set đang trống trên toàn máy chủ từ bốn ref `origin/ops/*` có trong bản sao.

### 7. Chốt Windows M3 và M9

Đối tượng thi công là diff hai ADR từ base đến cây thử.

| Bước M3 | Kết quả |
|---|---|
| 1. Làn lưu trữ M8 | Không khớp |
| 2. Đường dẫn nhạy nền, dòng mã nhạy nền hoặc `windows: required` | Không khớp |
| 3. Toàn bộ là Markdown trong `docs/**` | Khớp, dừng |

**Windows = `not_required`. M9 = không bắt buộc.**

`_phan_loai_windows` và `_cham_m9` trả đúng kết quả trên. Thêm dòng khai `windows: required` vào đầu vào đối chứng làm classifier trả `required`.

Đo riêng diff nhánh hồ sơ tới `reviewed_sha` cho Windows `required`, M9 `True`, do có `ops/specs/wp2124/do/kiem_than.py`. Phải giữ việc tách hồ sơ khỏi PR sản phẩm như đặc tả đã định.

Fixture kích hoạt đồng thời K6/K7 cho rc lần lượt `12 / 0 / 12 / 12` khi thiếu miễn, có hai dòng miễn đúng H, sai H và CI bắt buộc đỏ.

R2 đã chọn không sử dụng lời miễn dựng sẵn. Không yêu cầu chạy Windows hoặc full mutant audit trong lượt review này. Lời miễn chung của kế hoạch chưa được coi là biên nhận miễn exact SHA.

### 8. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, N1, N2, delta JSON thực đo, 24 ca có sẵn, sáu readback, classifier, đối chiếu OID, validator verdict |
| `failed` | `doc-claims-check` thường và strict trên cả hai cây, các phản chứng D1-F1–F4 và D1-F7 |
| `skipped` | Không có ca tự đo bị bỏ qua |
| `not_run` | Selftest toàn bộ, Ruff, Windows, full mutant audit, CI PR và CI master thật |
| `not_measured` | Toàn bộ ref lease máy chủ, commit thử tạm `c1475b99…` của tác giả, danh sách chính xác 26 ID lượt 1, model/effort thực phục vụ, kết quả gate của H/M tương lai |

Đã dọn toàn bộ clone và fixture do lượt này tạo. Snapshot đầu/cuối giữ nguyên HEAD, tree, diff, index, untracked và ignored. Băm tập đặc tả cùng hiện vật ở hai mốc đều là `b51df50b1976dce2387c14cc1c26d26ffe8f3d804d1954af2210f081cb179e48`.

`/tmp/.git` là mount `tmpfs` rỗng, chỉ đọc, có sẵn trước lượt. Không tạo thêm hoặc sửa mount ấy. Không đăng gì lên GitHub.

## Bản ghi verdict_lop.v1

**Đường dẫn** `/tmp/wp2124-d2/dac_ta-2.json`

**SHA-256** `4ada35df9d841ab7502c3b6d230d329276a40c4f421a36ff010e28bb9c19c822`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2124-d2/dac_ta-2.json --truoc ops/specs/wp2124/review/verdict_lop/dac_ta-1.json

kiem-verdict HỢP LỆ: wp2124 dac_ta-2 ket_luan=changes_requested
rc=0
```

JSON có 6 finding, 9 dòng `bang_lop` theo đúng tập lớp ADR-0069 Q5 và 8 dòng `doi_chieu`. Đã kiểm lại sau khi dọn scratch, rc 0.

KET_LUAN: request_changes
