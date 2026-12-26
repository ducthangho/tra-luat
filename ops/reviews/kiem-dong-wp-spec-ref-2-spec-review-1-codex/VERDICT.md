# VERDICT — `kiem-dong-wp-spec-ref-2` r1 · lượt 1

**Đề nghị sửa đặc tả trước khi đóng băng.** Còn 3 finding mở thuộc 2 lớp, gồm 2 P2 và 1 P3. Q1–Q4 giữ đúng hợp đồng hành vi. Điểm chặn nằm ở khả năng nghiệm thu bằng chứng đột biến và đối chiếu độc lập.

## 1. Neo review

| Thuộc tính | Kết quả |
|---|---|
| Packet | `kiem-dong-wp-spec-ref-2` · [Issue #1985](https://github.com/ducthangho/tra-luat/issues/1985) |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-2-r1.md` |
| `reviewed_sha` | `5ab37b1656613fca4f0ad8b7f3d08168761edb0f` |
| Tree | `145435d6f7941b093f1693fb4d8c0741b0343b39` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Blob đặc tả | `cff0e63455dc31a9a400685e89e197546b052627` |
| SHA-256 đặc tả | `8fb5f357f8958c75b4909df2884e8afd90aa68a0976fbf0da22bbf552238c1c3` |
| Review Class | `sensitive`, khớp classifier |
| Windows | **`required`** |
| Reviewer | `openai_codex / codex_service / machine` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, sandbox read-only |

SHA-256 của blob Git, tệp checkout và [mục sổ quyết định tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103797952) khớp nhau. Đây là review đặc tả nháp trước thi công. Không suy generation hoặc lease thi công từ bản nháp. Model và effort phục vụ theo receipt launcher là `KHONG_DO_DUOC` trong phiên này.

## 2. Bảng finding

| ID | class_slug | Mức | Chỗ | Bằng chứng tự đo | Đề xuất |
|---|---|---|---|---|---|
| F03 | `spec-ref-acceptance-coverage` | **P2** | N1, dòng 102–109 | Một đột biến gỡ mỗi chốt chưa bảo đảm đo đủ hai chiều của tập giá trị hợp lệ. Tôi thay regex mode của `doc_blob` trong bộ nhớ. Đột biến nhận mọi mode bị ca `120000` giết, nhưng đột biến chỉ nhận `100644` vẫn sống nếu thiếu ca `100755`. Tương tự, bỏ riêng ký tự `@` khỏi tập cấm của regex ref vẫn qua các ca văn bản tự do, `null` và `a..b`. Git thực sự nhận `refs/heads/a@b`, rc 0. | Buộc lập danh mục chốt từ Q1–Q2 trước khi đo, phân biệt các nhánh nhận và bác, gồm cả đột biến siết quá tay. Mỗi hàng ghi kết quả nguyên bản, kết quả đột biến, assertion phân biệt và đối chứng không bị ảnh hưởng trên từng nền. Cấm tính lỗi thực thi trong D4 là giết thành công. |
| F04 | `acceptance-observation` | **P2** | N3, dòng 115–119 | Phạm vi đối chiếu phụ thuộc hoàn toàn vào cách executor dựng fixture. Tôi thử bọc `_git_do` bằng `patch.object(..., wraps=...)`. Probe với lease hợp lệ, ref sai, băm lệch và đường dẫn bẩn giữ nguyên kết quả, số lần gọi lần lượt là 4, 0, 4, 0. Theo câu “ca thay `_git_do` không vào ma trận”, cả bốn đều có thể bị loại, kể cả ca chưa hề gọi Git. N3 không có tập hàng tối thiểu hoặc điều kiện chống ma trận rỗng. | Chỉ loại lần chạy thực sự tiêm lỗi Git không thể tái hiện bằng Git thật. Buộc ma trận không rỗng, có đối chứng cho cả bốn kết luận Q1 và các nhánh có thể dựng bằng Git thật. Ca dùng spy hoặc wrapper chuyển tiếp nguyên trạng vẫn phải đối chiếu. |
| F09 | `acceptance-observation` | **P3** | Q2 dòng 74–76, N1–N2 dòng 105–114 | N2 chỉ đếm dòng `D4 spec_ref:`. Tôi đưa hai danh sách vào `_ap_mien`, một danh sách có cả `D4 lease:` và `D4 spec_ref:`, danh sách kia chỉ có `D4 spec_ref:`. Không miễn thì cả hai dẫn tới rc 12 và cùng một dòng lỗi spec. Miễn đúng thì cùng rc 0, cùng `['D4']`, cùng một dòng miễn spec. Số dòng lỗi lease cũ khác nhau 1 và 0. Các phép quan sát bắt buộc hiện tại không phân biệt được việc làm mất lỗi lease khi hai lỗi đồng thời. | Buộc ca lỗi kép kiểm chính xác cả hai dòng D4, trước và sau miễn. Bổ sung đối chứng bỏ riêng từng lỗi. Khôi phục kiểm tra không in thông báo thành công khi rc 12 và kiểm riêng hai trường hợp miễn sai neo, sai tác giả. |

### Phản chứng bổ sung cho F03

Tôi chạy các biến thể trong bộ nhớ trên hàm của bộ thu ở đúng SHA được giao. Phần gọi Git dùng adapter đọc qua subprocess để không tạo tệp tạm trong sandbox. Đây là phép đo đặc tả, chưa phải test mã triển khai.

| Phép đo | Nguyên bản | Sau đột biến | Ý nghĩa |
|---|---|---|---|
| Mode `100644` | Nhận | Nhận khi bỏ `100755` | Ca thường không phát hiện mất quyền nhận `100755` |
| Mode `100755` | Nhận | Bác khi bỏ `100755` | Cần ca dương riêng |
| Mode `120000` | Bác | Nhận khi bỏ kiểm mode | Đo chiều bác |
| Ref chứa `a@b` trước dấu phân cách OID | `spec_ref_sai` | Nhận khi bỏ riêng điều kiện cấm `@` | Ca sai regex chung không đủ |
| `spec_path` bằng `:(literal)ops/specs/kiem-dong-wp-spec-ref-2-r1.md` | Không tìm thấy | Đọc đúng blob khi bỏ `--literal-pathspecs` | Cần đo riêng ngữ nghĩa đường dẫn literal |
| `ls-tree` rc 128, stdout rỗng | `KhongDoDuoc` | Vẫn `KhongDoDuoc` khi bỏ kiểm rc | Không giết được bằng kết luận công khai |
| `ls-tree` rc 128, stdout chứa entry hợp lệ | `KhongDoDuoc` | Nhận khi bỏ kiểm rc | Phản chứng phân biệt được kết luận |
| `spec_ref: null`, bỏ kiểm kiểu | `spec_ref_sai` | `TypeError` | Assertion rc có thể đỏ vì sập trong D4 |
| `spec_path: null`, bỏ kiểm kiểu | `KhongDoDuoc` | `TypeError` | Cùng cơ chế tín dụng giả |

Điểm cuối đáng lưu ý vì N1 chỉ loại lỗi fixture và chết **trước** D4. Harness hiện có cơ chế `_phan_loai_giet`, `CliSapDo` và `_TinDungGia` tại `packet_loop_test.py:9281–9308,12805–12837`. Có thể tận dụng cơ chế này trong hai tệp đã giao.

## 3. Đối chiếu bốn finding mở của tiền nhiệm

Nguồn là verdict lượt 3 trên `729a833f5a5ddc1f376b31df73af34a77c6ca402`, lưu tại `7937c91ee390819824282222c645c9739e6f0c38`.

Đây là đối chiếu lịch sử kế thừa. Lượt hiện tại vẫn là lượt 1 của `packet_id` mới.

| ID cũ | Nhãn | Bằng chứng |
|---|---|---|
| F03 | **VÁ HỜ** | N1 đã sửa đúng phạm vi đảo bước có kết luận khác nhau. Yêu cầu giết đột biến cũng loại được ca `ls-tree` vô hiệu nếu đo đúng. Tuy nhiên tiêu chí vẫn cho phép thiếu chiều nhận, thiếu nhánh con hoặc nhận lỗi thực thi trong D4 làm bằng chứng. |
| F04 | **VÁ SINH LỖI MỚI** | Loại ca tiêm lỗi `_git_do` khỏi so sánh trực tiếp với `KD.git()` là hợp lý. Điều kiện loại hiện tại rộng đến mức có thể làm rỗng ma trận độc lập. |
| F05 | **ĐÃ VÁ THẬT** | Ở cấp đặc tả, N5 bỏ điều kiện lọc theo kết quả Linux, dẫn trực tiếp M3(a)–(c), M4 và buộc mọi ca mới là bắt buộc. Không còn câu diễn giải làm yếu M3. |
| F07 | **ĐÃ VÁ THẬT** | N1 bỏ cách dựng cố định phụ thuộc hành vi Git Windows, yêu cầu giết trên từng nền và không tính `KHÔNG ĐO ĐƯỢC` là đạt. Tôi xác nhận có cách phân biệt đủ các vế đường dẫn trước khi Git tra cây. |

Riêng F07, tôi dùng đường dẫn bẩn cùng `spec_ref` sai và gỡ riêng từng vế trong bộ nhớ. Cả bảy trường hợp `\`, thành phần rỗng, `.`, `..`, ký tự `\x01`, ký tự `\x85` và khoảng trắng đầu đều chuyển từ `KhongDoDuoc` sang `spec_ref_sai`. Phép đo này không phụ thuộc việc Git Windows có tra ra entry literal hay không. Chưa chạy trên Windows thật.

## 4. Các điểm kiểm còn lại

### Q1 đối chiếu bộ thu

**Đạt về thứ tự các bước và kết luận quan sát được.** Tôi so trực tiếp `ops/kiem_dong_wp_gate.py:68–73,134–148,338–347,370–395`.

| Chốt | Kết quả |
|---|---|
| Vắng khóa `spec_ref` | Ngoại lệ chủ ý đã ghi rõ |
| Q1.1 | Khớp `_khop`, kiểu chính xác và `fullmatch` 64 hex thường |
| Q1.2 | Đủ kiểu, `_duong_sach`, `strip`, hai dải ký tự điều khiển và ba thành phần cấm |
| Q1.3 | Khớp regex, kiểu chuỗi và phân biệt rc 0, 1, khác |
| Q1.4 | Khớp trường vắng, `null`, bằng và khác `spec_hash` |
| Q1.5 | Khớp OID duy nhất, commit, đường dẫn literal, số mục, loại blob, mode, lỗi Git và SHA-256 |

Có khác biệt nhỏ về cách trình bày trong Q1.2. Bộ thu gọi `_duong_sach` trước `strip`, còn đặc tả liệt kê `strip` trước. Hai vế cùng trả một kết luận và không có tác dụng phụ. Không mở finding.

Tôi cũng đọc blob lease thật `2378c1ae…` của `wp1554-r5-g1-claude`. `doc_dac_ta` trả `spec_ref_sai`.

### Q3 của ADR-0069 và mục 5b

**Đạt.** Đã đọc đủ ba verdict cũ và tính lại theo lớp.

| Lớp | Lượt 1 | Lượt 2 | Lượt 3 | Số lần thực | Kế thừa |
|---|---|---|---|---:|---:|
| `spec-ref-acceptance-coverage` | Mở | Mở | Mở | 3 | 2 |
| `acceptance-observation` | Mở | Mở | Mở | 3 | 2 |
| `windows-m3-evidence` | Mở | Mở | Mở | 3 | 2 |
| `spec-ref-source-semantics` | Mở | Mở | Đóng | 2 | 2 |
| `baseline-population-evidence` | Mở | Mở | Đóng | 2 | 2 |

Hai chuyển tiếp cũ là `0/5` và `2/5`, tương ứng 0% và 40%. Đủ điều kiện dừng cứng Q4.4.

- `packet_id` mới, tệp đặc tả mới, revision 1 và dòng khai ADR-0069 đầy đủ.
- Mục 1–4 của hai đặc tả giống nhau từng byte.
- Việc tiếp tục dùng Issue #1985 phù hợp Q3.2, vốn yêu cầu `packet_id` mới và đặc tả mới.
- Đã đọc lại [mục sổ tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103797952) và [đính chính đường dẫn ADR](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103818759).

### Q2, hồi quy và miễn D4

**Không phát hiện xung đột cấu trúc.**

- Quét AST và các vùng fixture `_d1106_kho`, `_d1106_chay`, nhóm D2b, `_mdw_ca` cho kết quả 0 trường `spec_ref` trong các đường dựng lease hiện hữu của `kiem-dong-wp`.
- `packet_loop.py:4375–4389` cho phép đặt lời gọi mới độc lập với phép kiểm lease.
- `_doc_mien_cong` và `_ap_mien` tại dòng 3506–3544 xử lý đúng hai lỗi có chung mã D4.

| Probe | Kết quả tự đo |
|---|---|
| Hai lỗi D4, không miễn | Giữ đủ hai dòng |
| Miễn đúng neo và tác giả | Miễn cả hai dòng, `dung=['D4']` |
| Miễn sai neo | Giữ đủ hai dòng |
| Miễn sai tác giả | Giữ đủ hai dòng |
| D1 hỏng, chỉ miễn D1 | D4 vẫn nằm trong danh sách mốc không chạy |

Hồi quy thực thi của mã mới chưa thể đo.

### Trần 450 dòng và write set

**Khả thi có điều kiện.** `_tinh_lop_tu_write_set` trả `sensitive` cho từng tệp và cả tập hai tệp. Ba dòng khai ADR-0053, ADR-0055, ADR-0060 đều qua kiểm tra OID, cha và first-parent.

Có thể tái sử dụng fixture kho tạm, bảng tham số, harness đột biến và bộ thu nhập chỉ đọc. Không thấy nhu cầu bắt buộc sửa tệp thứ ba. Chưa có mã để chứng minh số dòng thực tế.

`full_mutant_audit` bắt buộc theo M9 khi triển khai. Đường `nang_tran` kích thước theo ADR-0053 vẫn tồn tại vì ADR-0069 Q3 chỉ thay đường nâng trần trên bốn trục Q2.

### H1

**Đạt.** Dòng 17 đúng mẫu `# <packet_id> r<N> — <tên>`, khớp `packet_id` và revision. `_spec_merge` đọc lại đúng 12.459 byte, LF thuần.

## 5. Chốt Windows theo ADR-0060 M3

1. **Bước 1 — không khớp.** Diff không thuộc làn lưu trữ M8.
2. **Bước 2 — khớp, dừng.** Đặc tả dòng 13 khai `windows: required`. Write set triển khai cũng chạm `.claude/dev/**`.

Không xét bước miễn tài liệu và bước `unknown`. `_phan_loai_windows` trên diff thật `208b803..5ab37b1` trả `required`.

**Windows = `required`.** N5 đủ ràng buộc quy phạm M3(a)–(c) và M4. Khi thi công vẫn cần đo hai SHA cùng máy trong một lệnh, đủ kết quả từng ID bắt buộc, kiểm tập đỏ và xử lý ca đỏ thuộc write set. Bảng N1 phải có phép đo Windows thật. Báo cáo tổng của harness không tự chứng minh các điều kiện ấy.

## 6. Bảng lớp lượt 1

Nguồn mọi dòng là `5ab37b1656613fca4f0ad8b7f3d08168761edb0f`.

| class_slug | Finding IDs | Trạng thái | Mức cao nhất mở | Lần xuất hiện tính cả kế thừa | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `spec-ref-acceptance-coverage` | F03 | Mở | P2 | 3 | Chuẩn hóa danh mục chốt, chiều nhận và bác, cùng bằng chứng phân biệt từng đột biến. Kiểm bằng các phản chứng mode, regex, literal path, rc lỗi và loại tín dụng giả trên hai nền. |
| `acceptance-observation` | F04, F09 | Mở | P2 | 3 | Xác định tập đối chiếu độc lập tối thiểu và quan sát toàn bộ đầu ra D4. Kiểm rằng wrapper chuyển tiếp không làm mất ma trận, bỏ một trong hai dòng D4 phải làm ca đỏ. |

**Tổng cộng 2 lớp mở, 3 finding, 0 P0, 0 P1, 2 P2, 1 P3.**

Ba lớp kế thừa còn lại không phát sinh finding tại lượt này. Chúng giữ số đếm kế thừa 2.

**Checkpoint bắt buộc.** Hai lớp mở đều chạm lần xuất hiện thứ ba sau khi cộng kế thừa. Theo ADR-0068 Q1.7 và ADR-0069 Q4.2, phiên giữ việc phải xét lại cách làm và ghi mục `xet_lai_cach_lam` mới neo lượt này trước khi tiếp tục vá. Chưa chạm dừng cứng lần năm. Chưa có chuyển tiếp nội bộ packet mới để tính tỷ lệ hội tụ.

## 7. Biên bản phép đo

| Trạng thái | Lệnh hoặc phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git rev-parse HEAD HEAD^{tree}` | 0, đúng SHA và tree đầu/cuối |
| `passed` | `git diff --numstat HEAD^ HEAD`, `git diff --check HEAD^ HEAD` | 0, một tệp đặc tả `+149/-0`, không lỗi whitespace |
| `passed` | `git show`, `git cat-file`, `sha256sum` | 0, đọc đủ ba verdict, đặc tả cũ, blob mới và lease #1554 |
| `passed` | `python -B` với probe classifier, `_spec_merge`, `_ap_mien`, AST | 0, kết quả ghi ở mục 4–5 |
| `passed` | `python -B` với biến thể trong bộ nhớ, Git đọc thật và mô phỏng stdout/rc có kiểm soát | 0, tái hiện các phản chứng mục 2–3 |
| `failed` | Probe thử ban đầu của biến thể `doc_blob` | Python rc 0 nhưng kết quả con `FileNotFoundError` do adapter gọi tệp tạm. Đã loại kết quả này và chạy lại bằng adapter trong bộ nhớ |
| `skipped` | Không có phép đo được tính đạt từ skip | — |
| `not_run` | Hồi quy mã mới, N4 Ruff, Windows M3 thật, `full_mutant_audit`, CI và numstat triển khai | Chưa có mã triển khai |
| `passed` | `git --no-optional-locks status --porcelain=v1 --untracked-files=all --ignored=matching` | 0, đầu ra rỗng đầu và cuối |

Không sửa tệp, không cập nhật ref, không ghi Issue hay chạy LIVE. Các object lịch sử cần thiết đã có sẵn tại checkout.

KET_LUAN: request_changes
