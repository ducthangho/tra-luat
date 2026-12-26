# VERDICT — `kiem-dong-wp-spec-ref-2` r2 · lượt 2 · Issue #1985

**Đề nghị sửa đặc tả trước khi đóng băng.** Còn 1 finding P2 thuộc 1 lớp. F04 và F09 đã vá thật. F03 vẫn còn thiếu ràng buộc để chứng minh từng đột biến bị giết đúng nguyên nhân.

## 1. Neo review

| Thuộc tính | Kết quả |
|---|---|
| `packet_id` | `kiem-dong-wp-spec-ref-2` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-2-r2.md` |
| `reviewed_sha` | `3005dd565c2ff471d9a729ca4f6e7ad6c9e99e47` |
| Tree | `fa08132c84d1292889aad9bb5867853202366e82` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Blob đặc tả | `7e1d99ccb95d633a67b3976af26a734320869499` |
| SHA-256 đặc tả | `f0445a5c9e0f2055cdeb386493046d457ce344cd2918f65e9d67f13146b60795` |
| Revision | 2, `nhap` |
| Review Class | `sensitive`, khớp classifier |
| Windows | **`required`** |
| Reviewer | `openai_codex / codex_service / machine` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, sandbox read-only |

Checkout ở detached HEAD đúng SHA được giao. Blob đặc tả và byte checkout trùng nhau. Ba tệp mã liên quan không đổi so với `continuation_base`. Đây là review đặc tả trước thi công, chưa xác lập generation hay lease thi công. Model và effort phục vụ theo receipt launcher là `KHONG_DO_DUOC`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `5ab37b1656613fca4f0ad8b7f3d08168761edb0f`, verdict lưu tại SHA đang review. Đã so trực tiếp diff hai đặc tả và đo lại từng finding.

| ID | class_slug | Mức cũ | Phân loại | Bằng chứng tự đo |
|---|---|---|---|---|
| F03 | `spec-ref-acceptance-coverage` | P2 | **VÁ HỜ** | N1–N2 đã thêm hai chiều, từng mode, ký tự cấm, stdout hợp lệ khi Git lỗi và loại ngoại lệ trong D4. Tuy nhiên bốn đột biến riêng của regex ref vẫn có thể sống qua cùng tập ca đại diện. Hai đột biến bỏ `:` và `\` còn bị Git che mất kết luận. Chi tiết tại mục 3. |
| F04 | `acceptance-observation` | P2 | **ĐÃ VÁ THẬT** | N3b chỉ loại lần chạy thực sự tiêm lỗi Git không dựng được bằng Git thật. Tôi bọc adapter Git chuyển tiếp nguyên kết quả bằng spy. Bốn kết luận `bytes`, `spec_ref_sai`, `spec_hash_lech`, `KhongDoDuoc` lần lượt gọi Git 4, 0, 4, 0 lần. Cả bốn vẫn thuộc diện đối chiếu theo câu mới. Ma trận rỗng và ma trận thiếu một kết luận đều bị bác. |
| F09 | `acceptance-observation` | P3 | **ĐÃ VÁ THẬT** | Chạy tám tình huống qua `cmd_kiem_dong_wp` hiện hữu với lỗi spec mô phỏng trong bộ nhớ. Lỗi kép cho hai dòng D4. Bỏ riêng một lỗi làm mất đúng một dòng. Miễn đúng và hai trường hợp miễn sai cho kết quả phân biệt được. N3 đã buộc quan sát đủ các khác biệt này. |

## 3. Bảng finding còn mở

| ID | class_slug | Mức | Chỗ | Bằng chứng tự đo | Đề xuất |
|---|---|---|---|---|---|
| F03 | `spec-ref-acceptance-coverage` | **P2** | N1–N2, dòng 102–116, đối chiếu Q1.3 và Q1.5 | Danh mục tối thiểu chưa buộc tách đầy đủ cấu trúc regex ref, phép so SHA-256 cuối và các điều kiện con có thể bị chốt sau che mất. N2 đòi một assertion đỏ nhưng chưa buộc chứng minh assertion phân biệt đúng chốt đang xét và đối chứng ngoài đích vẫn xanh. Đã đo các phản chứng bên dưới. | Mỗi điều kiện con độc lập của Q1–Q2 phải có hàng riêng hoặc bằng chứng tương đương được giải thích. Mỗi mutant phải có ca đích, kết quả dự kiến trước/sau, assertion phân biệt và đối chứng ngoài đích. Khi kết luận D4 bị chốt sau che, cho phép kiểm thêm dấu vết gọi Git hoặc quan sát trung gian xác định được chốt. Giữ nghĩa vụ hai nền và không tính hàng chưa đo là đạt. |

### 3.1. Quét cấu trúc regex và nguồn blob

Tôi chạy biến thể trong bộ nhớ của chính `doc_dac_ta` và `doc_blob` tại SHA được giao. Các lệnh Git đọc object thật. Tôi thay phần vận chuyển qua tệp tạm bằng `subprocess` thu byte trong bộ nhớ để tuân thủ sandbox chỉ đọc.

| Đột biến độc lập | Đầu vào phân biệt | Nguyên bản | Đột biến |
|---|---|---|---|
| Cho phép `refs/tags/` | `refs/tags/review@<HEAD>` | `spec_ref_sai` | Nhận byte |
| Cho phép hex hoa | OID của HEAD viết hoa | `spec_ref_sai` | Nhận byte |
| Nhận OID 39 ký tự | 39 ký tự đầu của HEAD | `spec_ref_sai` | Nhận byte |
| `re.fullmatch` thành `re.match` | Ref hợp lệ thêm `\n` cuối | `spec_ref_sai` | Nhận byte |
| Bỏ so băm blob | `spec_hash` gồm 64 số 0, blob thật khác băm | `spec_hash_lech` | Nhận byte |
| Cho fallback về master | OID vắng, master chứa blob đúng | `KhongDoDuoc` | Nhận byte |

Cả bốn đột biến regex đều giữ nguyên kết quả trên tập đối chứng gồm ref hợp lệ, ref chứa `@`, `null`, `a..b` và chuỗi thật của #1554.

Đặc biệt, tôi dựng một ma trận sáu hàng có đủ bốn kết luận N3b, gồm cả `spec_sha256_required` vắng, `null`, khác và bằng băm. Đột biến bỏ so băm blob vẫn cho kết quả giống nguyên bản trên **6/6 hàng**. Chỉ khi thêm hàng sai băm blob riêng thì kết quả mới đổi.

N1 gọi danh mục là tối thiểu, nhưng câu “mỗi vế được đánh số” vẫn cho phép gộp nhiều điều kiện độc lập trong cùng bước. N3b bảo đảm tính đồng nhất trên các hàng đã chọn, chưa tự bảo đảm độ phủ các hàng.

### 3.2. Chốt bị che và tín dụng giết đột biến

| Ký tự bỏ khỏi tập cấm | `git check-ref-format` | Nguyên bản | Đột biến | Số lần gọi Git trước → sau |
|---|---:|---|---|---:|
| `@` | 0 | `spec_ref_sai` | Nhận byte | 0 → 4 |
| `:` | 1 | `spec_ref_sai` | `spec_ref_sai` | 0 → 1 |
| `\` | 1 | `spec_ref_sai` | `spec_ref_sai` | 0 → 1 |
| Khoảng trắng ASCII | 1 | `spec_ref_sai` | `spec_ref_sai` | 0 → 1 |
| Khoảng trắng U+00A0 | 0 | `spec_ref_sai` | Nhận byte | 0 → 4 |

Với `:` và `\`, gỡ đúng chốt regex vẫn bị `check-ref-format` bác. Chỉ kiểm rc và mã D4 sẽ không phát hiện được việc regex đã lỏng.

Một phép kiểm khả thi là spy chuyển tiếp nguyên trạng, khẳng định Git chưa được gọi ở đầu vào phải bị regex bác. N3b đã cho phép giữ những ca như vậy trong ma trận.

Tôi cũng đo chiều siết mode trên hai blob thật.

| Tập mode sau đột biến | `100644` | `100755` |
|---|---|---|
| Nguyên bản | Nhận | Nhận |
| Chỉ `100644` | Nhận | Bác |
| Chỉ `100755` | Bác | Nhận |
| Chỉ `100600` | Bác | Bác |

Hàng cuối minh họa vì sao một assertion đỏ chưa đủ chứng minh phép đo cô lập đúng nhánh. Đối chứng ngoài đích phân biệt được mutant siết riêng một mode với mutant làm hỏng toàn bộ đường nhận.

**Phép kiểm đóng F03** gồm danh mục tách đủ điều kiện độc lập, mutant thay đúng điều kiện, ca đích phân biệt được, đối chứng ngoài đích phù hợp và bằng chứng từng nền. Nhánh có cùng kết luận công khai cần một quan sát bổ sung có thể tái lập.

## 4. Đối chiếu bốn finding mở của lượt 3 tiền nhiệm

Nguồn là `729a833f5a5ddc1f376b31df73af34a77c6ca402`, verdict lưu tại `7937c91ee390819824282222c645c9739e6f0c38`.

| ID | Kết quả ở r2 | Bằng chứng |
|---|---|---|
| F03 | **VÁ HỜ** | Đã xử lý riêng lỗi stdout khi rc Git hỏng và phạm vi đảo bước. Vẫn còn vấn đề độ phủ cùng lớp tại mục 3. |
| F04 | **ĐÃ VÁ THẬT** | N3b phân biệt tiêm lỗi không tái hiện được bằng Git thật với wrapper chuyển tiếp, đồng thời bắt buộc đủ bốn kết luận. |
| F05 | **ĐÃ VÁ THẬT** | N5 dẫn nguyên văn M3(a)–(c), M4 và buộc mọi ca mới. Không còn bộ lọc phụ thuộc kết quả Linux hoặc việc nền cũng skip. |
| F07 | **ĐÃ VÁ THẬT** | Đã bỏ yêu cầu dựng fixture literal cố định. Tôi gỡ riêng từng vế đường dẫn với ref sai làm đối chứng. Cả bảy trường hợp đều đổi từ `KhongDoDuoc` sang `spec_ref_sai` trước khi cần tra blob. |

Bảy trường hợp F07 đã tự đo là dấu `\`, thành phần rỗng, `.`, `..`, `\x01`, `\x85` và khoảng trắng đầu.

Với bốn lệnh Git thuộc Q1, mô phỏng rc 128 kèm stdout hợp lệ đều cho `KhongDoDuoc`. Khi bỏ hiệu lực rc lỗi, cả bốn chuyển sang nhận byte. Điều này xác nhận phần sửa về stdout trong N1 có giá trị phân biệt.

Các kết luận trên đánh giá cấu trúc đặc tả. Chưa chạy Windows thật.

## 5. Các điểm kiểm độc lập

### 5.1. Q1 so với bộ thu

**Đạt về thứ tự quyết định và kết luận quan sát được.**

Đã đối chiếu `ops/kiem_dong_wp_gate.py:68–73,134–148,338–347,370–395`. Mục 1–4 của đặc tả tiền nhiệm, r1 kế nhiệm và r2 hiện tại giống nhau từng byte.

| Chốt | Kết quả |
|---|---|
| Vắng khóa `spec_ref` | Ngoại lệ chủ ý ghi rõ tại Q1 |
| Q1.1 | Khớp `type(v) is str`, `fullmatch` 64 hex thường |
| Q1.2 | Đủ kiểm kiểu, `strip`, hai dải điều khiển, dấu `\`, thành phần rỗng, `.` và `..` |
| Q1.3 | Khớp regex, điều kiện chuỗi, `check-ref-format` và phân loại rc |
| Q1.4 | Khớp khóa vắng, bằng, khác và `null` |
| Q1.5 | Khớp OID duy nhất, commit, đường dẫn literal, số mục, kiểu blob, mode, rc Git và so SHA-256 |

Q1.2 liệt kê `strip` trước `_duong_sach`, trong khi mã thực hiện `_duong_sach` trước `strip`. Hai vế thuần, cùng kết luận lỗi. Không mở finding cho khác biệt trình bày này.

Đo lỗi kép theo thứ tự các bước cho kết quả sau.

| Hai bước đồng thời hỏng | Kết luận |
|---|---|
| 2 và 3 | `KhongDoDuoc` |
| 3 và 4 | `spec_ref_sai` |
| 4 và 5, OID vắng | `spec_hash_lech` |

Blob lease thật `2378c1aedc14d83732b4f0bf93712fe7b63152b5` của #1554 trả `spec_ref_sai`.

### 5.2. Mục 5b và việc tách theo ADR-0069 Q3

**Đạt.** Tôi đọc cả ba verdict và đếm lại theo trạng thái mở của từng lượt.

| `class_slug` | Lượt 1 | Lượt 2 | Lượt 3 | Số lần | Kế thừa |
|---|---|---|---|---:|---:|
| `spec-ref-acceptance-coverage` | Mở | Mở | Mở | 3 | 2 |
| `acceptance-observation` | Mở | Mở | Mở | 3 | 2 |
| `windows-m3-evidence` | Mở | Mở | Mở | 3 | 2 |
| `spec-ref-source-semantics` | Mở | Mở | Đóng | 2 | 2 |
| `baseline-population-evidence` | Mở | Mở | Đóng | 2 | 2 |

Hai chuyển tiếp tiền nhiệm lần lượt là `0/5` và `2/5`, tương ứng 0% và 40%. Đủ điều kiện dừng cứng Q4.4.

- Q3.2 đạt với `packet_id` mới, tệp đặc tả mới, revision khởi đầu mới và dòng khai ADR-0069.
- Việc tiếp tục dùng Issue #1985 phù hợp yêu cầu Q3.2.
- Đã đọc [mục sổ tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103797952), [đính chính căn cứ ADR](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103818759) và [mục xét lại cách làm sau lượt 1](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103922624). Mục sau ghi cả hai slug xuất hiện ở lượt 1 kế nhiệm.

Đo lại thống kê lịch sử trên 1.112 ref cục bộ thu được 1.205 blob lease phân biệt, 598 có `spec_ref`, 361 sai regex, 80 Issue và 46 blob lỗi đọc. Số liệu phù hợp giới hạn giải thích tại mục 1. Không suy ra số packet thực sự bị chặn.

### 5.3. Q2, hồi quy và miễn D4

**Không phát hiện xung đột cấu trúc.** Quét AST và các vùng fixture `_d1106_kho`, `_d1106_chay`, D2b, `_mdw_ca` không thấy trường `spec_ref` trong đường dựng lease hiện tại của `kiem-dong-wp`.

`packet_loop.py:4375–4397` cho phép đặt lời gọi mới độc lập với kiểm lease hiện hữu. `_doc_mien_cong` và `_ap_mien` tại dòng 3506–3544 xử lý nhiều dòng cùng mã D4.

Tôi chạy `cmd_kiem_dong_wp` trong bộ nhớ, mô phỏng I/O, các mốc ngoài D4 và việc thêm dòng lỗi spec. Giữ nguyên phép kiểm lease, đọc quyền miễn, áp miễn và in kết quả.

| Tình huống | rc | THIẾU D4 | MIỄN D4 |
|---|---:|---:|---:|
| Không lỗi | 0 | 0 | 0 |
| Chỉ lỗi lease | 12 | 1 | 0 |
| Chỉ lỗi spec | 12 | 1 | 0 |
| Lỗi kép | 12 | 2 | 0 |
| Lỗi kép, miễn đúng | 0 | 0 | 2 |
| Lỗi kép, sai neo | 12 | 2 | 0 |
| Lỗi kép, sai tác giả | 12 | 2 | 0 |
| Chỉ lỗi spec, miễn đúng | 0 | 0 | 1 |

Các ca miễn đúng đều in `CÓ MIỄN: D4` một lần. Các ca rc 12 không có thông báo thành công trên stdout.

Hồi quy thực thi của hàm mới chưa đo được.

### 5.4. Trần 450 dòng và write set hai tệp

**Khả thi có điều kiện.** `_tinh_lop_tu_write_set` trả `sensitive` cho từng tệp và cả tập hai tệp. Các OID khai ADR-0053, ADR-0055, ADR-0060 đều qua kiểm tra first-parent, tệp ở commit và vắng ở cha thứ nhất.

Đã xác nhận có thể tái sử dụng cấu trúc hiện hữu trong `packet_loop_test.py`.

- Dòng 9466–9509 có fixture Git, hỗ trợ trực tiếp mode `100644`, `100755` và `120000`.
- Dòng 9281–9308 có phân loại kết quả ca và cơ chế loại tín dụng giả.
- Dòng 21195–21255 đã có hỗ trợ kiểm miễn D4.

Có thể dùng bảng tham số và nhập bộ thu chỉ đọc. Không thấy yêu cầu kỹ thuật bắt buộc sửa tệp thứ ba. Số dòng thêm thực tế vẫn là `chua_do_duoc` cho tới khi có mã.

### 5.5. H1

**Đạt.** Dòng 17 khớp `# <packet_id> r<N> — <tên>`. `_spec_merge` đọc lại đúng 13.909 byte, LF thuần, `packet_id` và revision khớp khai báo.

## 6. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Diff có `ops/specs/**`, không thuộc làn lưu trữ M8.
2. **Bước 2 khớp, dừng.** Đặc tả dòng 13 khai `windows: required`. Write set thi công cũng chạm `.claude/dev/**`.

Không xét bước miễn tài liệu hoặc `unknown`. `_phan_loai_windows` chạy trên diff thật `208b803..3005dd5` trả `required`.

**Windows = `required`.** N5 không còn khe hở của F05 tiền nhiệm. Khi thi công phải giữ đầy đủ M3(a)–(c), M4, bằng chứng từng ID bắt buộc, hai SHA cùng máy trong một lệnh, kiểm tập đỏ và xử lý ca đỏ trong write set. Bảng N2 phải có phép đo Windows thật.

`full_mutant_audit` thuộc diện bắt buộc theo M9 khi triển khai.

## 7. Bảng lớp lượt 2

Nguồn lượt trước là `5ab37b1656613fca4f0ad8b7f3d08168761edb0f`. Nguồn lượt này là `3005dd565c2ff471d9a729ca4f6e7ad6c9e99e47`.

| `class_slug` | Finding mở lượt này | Trạng thái | Mức cao nhất mở | Lần xuất hiện tính cả kế thừa | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `spec-ref-acceptance-coverage` | F03 | Mở | P2 | 4 | Tách điều kiện độc lập, bắt buộc ca đích và đối chứng, bổ sung quan sát trung gian khi kết luận bị che. Kiểm lại regex, mode, băm blob, nguồn OID, đường dẫn, rc và thứ tự trên cả hai nền. |
| `acceptance-observation` | ∅ | Đóng | — | 3 | F04 và F09 đã vá thật. Ma trận giữ wrapper chuyển tiếp, đủ bốn kết luận. Ca lỗi kép và các đối chứng phân biệt đủ dòng, rc và hiệu lực miễn. |

**Tổng cộng 1 lớp mở, 1 finding mở, 0 P0, 0 P1, 1 P2, 0 P3.**

Tỷ lệ hội tụ của chuyển tiếp lượt 1 → 2 là **1/2 = 50%**. Không kích hoạt dừng cứng Q4.4. Không có lớp mới hoặc tái mở.

**Checkpoint bắt buộc theo ADR-0069 Q4.2.** `spec-ref-acceptance-coverage` đã xuất hiện lần thứ tư tính cả kế thừa. Phiên giữ việc phải xét lại cách làm và ghi mục `xet_lai_cach_lam` mới neo `lop=spec-ref-acceptance-coverage loai=dac_ta luot=2` trước khi tiếp tục vá. Nếu lớp này xuất hiện thêm một lượt, áp dụng dừng cứng Q4.3 và tách theo Q3.2.

## 8. Biên bản phép đo

| Trạng thái | Lệnh hoặc phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git rev-parse HEAD HEAD^{tree}` | 0, đúng SHA và tree đầu/cuối |
| `passed` | `git show`, `git diff`, `git cat-file`, `sha256sum` | 0, đọc đủ đặc tả, verdict lịch sử và blob #1554 |
| `passed` | `git diff --check 208b803 HEAD` | 0 |
| `passed` | `git diff --exit-code 208b803 HEAD --` trên ba tệp mã liên quan | 0, mã nền không đổi |
| `passed` | `python -B` kiểm classifier, `_spec_merge`, `_phan_loai_windows`, AST | 0, kết quả tại mục 5–6 |
| `passed` | `python -B` đo đột biến trong bộ nhớ, Git đọc thật và rc mô phỏng | 0, tái hiện các phản chứng F03 |
| `passed` | `python -B` chạy tám probe D4 và miễn | 0, đủ tám kết quả và assertion |
| `passed` | `git for-each-ref`, `git ls-tree`, `git cat-file --batch`, `doc_yaml` | 0, 1.205 blob phân biệt |
| `failed` | Probe đột biến đầu tiên | 1, neo thay `refs/heads/` không duy nhất trong source. Đã thu hẹp neo và chạy lại thành công, không dùng kết quả lỗi làm evidence |
| `skipped` | Không có | — |
| `not_run` | Hồi quy mã mới, N4 Ruff, Windows thật, `full_mutant_audit`, CI, numstat thi công | Chưa có mã triển khai |

Snapshot đầu và cuối không thấy delta tracked, untracked, ignored hoặc index. Băm tổng nội dung checkout ở hai mốc cùng bằng `ec1a6029745dd952789efbf969b62ea8aa97fe09baaa538e2886936a01b895ea`. Phép đo này chỉ xác nhận hai mốc quan sát.

Không sửa tệp, cập nhật ref, ghi Issue hoặc gọi LIVE. Các object lịch sử cần thiết đã có sẵn trong checkout.

KET_LUAN: request_changes
