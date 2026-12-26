# VERDICT — `kiem-dong-wp-spec-ref-2` r3 · lượt 3 · Issue #1985

**Đề nghị sửa đặc tả.** Còn 1 P2 và 1 P3 thuộc hai lớp. F03 đã thu hẹp đáng kể nhưng chưa đóng được bằng chứng giết đột biến đúng nguyên nhân. Lớp này chạm lần xuất hiện thứ năm tính cả kế thừa, kích hoạt dừng cứng theo ADR-0069 Q4.3.

## 1. Định danh và phạm vi

| Trường | Kết quả tự đo |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `7cbb6102aa320b82c33f5dab68e55d9f871295fe` |
| Tree | `9884a627147db5b74995132521a958fc10572041` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-2-r3.md` |
| Blob Git | `3b1a82aaf9a10c74b894d6d7b8130eae5fb8a50c` |
| SHA-256 đặc tả | `b64029eefd3323d21a79a4fa7105bf759d8b611235d4e485da3450f953838358` |
| Revision | 3, `nhap` |
| Review Class | `sensitive`, khớp classifier |
| Windows | `required` |
| Reviewer | `openai_codex / codex_service / machine` |
| Họ model | `openai` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, sandbox read-only |

Checkout detached HEAD đúng SHA được giao. Ba tệp mã liên quan không đổi so với `continuation_base`. Đã đọc [Issue #1985](https://github.com/ducthangho/tra-luat/issues/1985) và các mục sổ hiện có.

Đây là review đặc tả trước thi công. Chưa có generation, lease thi công hoặc diff triển khai để nghiệm thu. Model và effort phục vụ theo receipt launcher là `KHONG_DO_DUOC`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `3005dd565c2ff471d9a729ca4f6e7ad6c9e99e47`. Tôi đã đọc verdict lưu tại SHA đang review, so trực tiếp r2 với r3 và chạy lại các phản chứng mục 3 của verdict ấy.

| ID | class_slug | Mức cũ | Phân loại | Bằng chứng tự đo |
|---|---|---|---|---|
| F03 | `spec-ref-acceptance-coverage` | P2 | **VÁ HỜ** | N1–N3b đã bao phủ sáu phản chứng chính, bổ sung quan sát trung gian và nghĩa vụ đối chứng. Tuy nhiên tôi dựng được đối chứng ngoài đích vẫn xanh khi cả hai mode hợp lệ đều bị bác. Ngoài ra, ba đột biến regex độc lập vẫn sống qua 23 ca dựng theo các nhóm giá trị được nêu tường minh. Chi tiết mục 4. |

F04 và F09 của lượt 1 đã đóng ở lượt 2. Phát hiện F10 dưới đây là biểu hiện mới của lớp `acceptance-observation`.

## 3. Bảng finding

| ID | class_slug | Mức | Chỗ | Bằng chứng tự đo | Đề xuất |
|---|---|---|---|---|---|
| F03 | `spec-ref-acceptance-coverage` | **P2** | Dòng 102–125, N1–N2 | Đột biến siết mode làm mất cả `100644` lẫn `100755` vẫn có đối chứng ngoài đích xanh ngay tại bước kiểm mode. N2 chưa quy định đối chứng phải bảo toàn chiều đang đo. Ba đột biến khác về miền hex và tên nhánh rỗng sống qua 23/23 ca đại diện. | Quy định đối chứng cùng chiều, tới đúng chốt và bảo toàn một giá trị ngoài tập bị đột biến. Tách rõ miền hex khỏi chữ thường và độ dài, tách lượng từ `+` khỏi tập ký tự cấm. Kiểm đóng bằng phản chứng tại mục 4 trên hai nền. Tránh buộc đối chứng không tồn tại đối với chốt chỉ có một giá trị nhận. |
| F10 | `acceptance-observation` | **P3** | Dòng 133–139, N3b, đối chiếu `ops/kiem_dong_wp_gate.py:134–148,370–395,811–821` | Hai bộ đọc YAML đều nhận chuỗi ref có NUL được escape. Gọi trực tiếp `doc_dac_ta` ném `ValueError`, còn `_git_do` trả `-1`. Bộ thu ở tầng `quyet_dinh` kết luận `KHONG_DO_DUOC/loi_bat_ngo`. Bốn ánh xạ của N3b chưa biểu diễn kết quả này. | Định nghĩa cách đối chiếu lỗi vận chuyển đối số Git mà bộ thu chỉ chuẩn hóa ở tầng ngoài. Khóa bằng ca NUL và đối chứng `\x01`. Không bắt mọi `Exception` thành kết quả đạt, vì sẽ che lỗi lập trình. Giữ nguyên bộ thu và write set. |

## 4. Phản chứng F03

Tôi chạy các biến thể trong bộ nhớ của chính `_khop`, `_duong_sach`, `doc_blob` và `doc_dac_ta` tại SHA được giao. Git đọc object thật. Phần vận chuyển qua tệp tạm được thay bằng pipe hoặc `subprocess` thu byte trong bộ nhớ.

Các bảng dưới đây ghi kết quả của bộ thu. `K` là `KhongDoDuoc`.

### 4.1. Chạy lại sáu phản chứng mục 3.1 của lượt 2

| Đột biến độc lập | Đầu vào phân biệt | Nguyên bản | Đột biến | r3 đã đòi |
|---|---|---|---|---|
| Nhận `refs/tags/` | `refs/tags/review@<HEAD>` | `spec_ref_sai` | Nhận byte | Có |
| Nhận hex hoa | OID HEAD viết hoa | `spec_ref_sai` | Nhận byte | Có |
| Nhận OID 39 ký tự | HEAD bỏ ký tự cuối | `spec_ref_sai` | Nhận byte | Có |
| `fullmatch` thành `match` | Ref hợp lệ thêm `\n` | `spec_ref_sai` | Nhận byte | Có |
| Bỏ so SHA-256 cuối | Băm 64 số 0, blob thật | `spec_hash_lech` | Nhận byte | Có |
| Fallback về master | OID vắng, master chứa blob đúng | K | Nhận byte | Có |

Cả sáu đột biến giữ nguyên kết quả trên năm ca đối chứng của lượt 2, gồm ref hợp lệ, ref chứa `@`, `null`, `a..b` và chuỗi thật của #1554.

Tôi cũng dựng lại ma trận sáu hàng đủ bốn kết luận. Bỏ phép so băm blob vẫn cho kết quả giống nguyên bản **6/6 hàng**. N3b r3 đã buộc bổ sung hàng blob thật sai băm, đóng đúng biểu hiện này.

### 4.2. Chạy lại phản chứng chốt regex bị Git che

| Ký tự được cho qua sau đột biến | `check-ref-format` rc | Nguyên bản | Đột biến | Số lần gọi Git trước → sau |
|---|---:|---|---|---:|
| `@` | 0 | `spec_ref_sai` | Nhận byte | 0 → 4 |
| `:` | 1 | `spec_ref_sai` | `spec_ref_sai` | 0 → 1 |
| `\` | 1 | `spec_ref_sai` | `spec_ref_sai` | 0 → 1 |
| Khoảng trắng ASCII | 1 | `spec_ref_sai` | `spec_ref_sai` | 0 → 1 |
| U+00A0 | 0 | `spec_ref_sai` | Nhận byte | 0 → 4 |

N2 r3 cho phép spy chuyển tiếp nguyên trạng. Đây là cách phân biệt khả thi cho cả ba trường hợp có mã công khai giữ nguyên. N3b vẫn giữ các ca spy trong ma trận.

### 4.3. Đối chứng ngoài đích chưa đủ phân biệt

Tôi dùng hai blob thật tại HEAD.

- `100644` là chính đặc tả r3.
- `100755` là `ops/cai_actionlint.sh`.

Kiểm thêm thư mục `ops` làm đối chứng mode bác, chuỗi #1554 và lease không có khóa `spec_ref`.

| Điều kiện mode sau đột biến | `100644` | `100755` | Thư mục `040000` | #1554 | Vắng khóa |
|---|---|---|---|---|---|
| Nguyên bản | Nhận | Nhận | K | `spec_ref_sai` | Đạt |
| Chỉ `100644` | Nhận | K | K | `spec_ref_sai` | Đạt |
| Chỉ `100755` | K | Nhận | K | `spec_ref_sai` | Đạt |
| Chỉ `100600` | K | K | K | `spec_ref_sai` | Đạt |
| Tập nhận rỗng `(?!)` | K | K | K | `spec_ref_sai` | Đạt |

Đã xác nhận lại qua D4 mô phỏng. Hai hàng cuối đều làm hai ca hợp lệ chuyển từ rc 0 sang rc 12. Ca thư mục vẫn rc 12 với đúng một lỗi D4.

Một hồ sơ yếu có thể ghi đủ năm trường của N2 như sau.

| Trường | Giá trị |
|---|---|
| Ca đích | Tệp `100755` |
| Trước/sau | Nhận → K |
| Assertion | rc 0 chuyển thành rc 12, xuất hiện lỗi D4 |
| Đối chứng ngoài đích | Thư mục `040000`, vẫn bị bác đúng lý do |
| Kết quả từng nền | Ghi kết quả thực đo trên mỗi nền |

Đối chứng này thậm chí đi tới đúng bước kiểm mode. Nó vẫn không phân biệt được siết riêng `100755` với làm mất toàn bộ đường nhận.

Cụm “để thấy đột biến không làm hỏng cả đường nhận hay đường bác” ở dòng 120–121 nêu đúng mục đích. Điều kiện lựa chọn đối chứng hiện tại chưa đủ để chứng minh mục đích đó.

**Phép kiểm đóng:** Khi đích là mất `100755`, đối chứng phải giữ `100644` được nhận và ngược lại. Đột biến làm mất cả hai phải bị loại khỏi tín dụng giết đột biến riêng một mode. Áp dụng nguyên tắc tương ứng cho các chốt khác có nhiều giá trị cùng chiều.

### 4.4. Quét tiếp toàn lớp regex

Tôi dựng 23 ca gồm các nhóm ref và hash được N1 nêu tường minh, có cả OID 39/41 ký tự, hex hoa, ký tự cấm, neo đầu/cuối, `null`, sai tiền tố và chuỗi #1554.

| Đột biến | Số ca giữ nguyên kết quả và số lần gọi Git | Ca phân biệt bổ sung | Nguyên bản → đột biến |
|---|---:|---|---|
| Phần tên nhánh `+` thành `*` | 23/23 | `refs/heads/@<HEAD>` | `spec_ref_sai` 0 lần Git → cùng mã 1 lần Git |
| OID `[0-9a-f]{40}` thành `[0-9a-z]{40}` | 23/23 | Thay ký tự đầu OID bằng `g` | `spec_ref_sai` → K |
| Hash `[0-9a-f]{64}` thành `[0-9a-z]{64}` | 23/23 | Thay ký tự đầu hash bằng `g` | K → `spec_hash_lech` |

Danh mục N1 là tối thiểu và đã có nguyên tắc mỗi điều kiện độc lập một hàng. Tuy nhiên, ba điều kiện trên chưa có hàng tường minh. Độ dài đúng và chữ thường vẫn cho phép chuỗi chứa `g`.

Phép đo 23 ca kiểm tra lỗ hổng của danh mục đại diện. Nó không phải tuyên bố đã chạy toàn bộ nghiệm thu N1–N5.

### 4.5. Các chốt còn lại

| Phép đo | Kết quả |
|---|---|
| OID 41 ký tự | `spec_ref_sai` → K khi nới độ dài |
| Bỏ `--literal-pathspecs`, đầu vào `:(literal)…` | K → nhận byte |
| Tiêm rc 128, giữ stdout hợp lệ tại từng lệnh Git | Cả 4 lệnh cho K, bỏ hiệu lực rc lỗi thì cả 4 nhận byte |
| Bỏ kiểm kiểu của hash, path hoặc ref | Cả 3 trường hợp có thể ném `TypeError` |
| Gỡ từng chốt path với ref sai | 8/8 chuyển K → `spec_ref_sai` trước khi tra blob |

N2 đã loại `TypeError` chưa bắt khỏi tín dụng giết. Hàng không dựng được trên một nền cũng không được tính đạt. Hai ràng buộc này đủ rõ ở cấp đặc tả.

## 5. Đối chiếu các finding mở của tiền nhiệm

Nguồn là đặc tả `729a833f5a5ddc1f376b31df73af34a77c6ca402`, ba verdict lưu tại `7937c91ee390819824282222c645c9739e6f0c38`.

| ID cũ | Kết quả tại r3 | Bằng chứng |
|---|---|---|
| F03 | **VÁ HỜ** | Đã đóng lỗi stdout khi Git trả rc lỗi và phạm vi đảo bước. Còn thiếu điều kiện chứng minh đột biến bị giết đúng nguyên nhân như mục 4. |
| F04 | **ĐÃ VÁ THẬT** đối với biểu hiện cũ | N3b chỉ loại lần tiêm lỗi Git không dựng được bằng Git thật, giữ wrapper chuyển tiếp và buộc ma trận không rỗng. F10 là biểu hiện khác mới phát hiện trong cùng lớp. |
| F05 | **ĐÃ VÁ THẬT** | N5 dẫn nguyên văn M3(a)–(c), M4. Không còn điều kiện lọc theo Linux hay trạng thái skip của nền. |
| F07 | **ĐÃ VÁ THẬT** | Đã bỏ yêu cầu dựng entry literal cố định. Tám phản chứng path phân biệt được trước khi Git tra đường dẫn. |

Tám phản chứng F07 tự đo gồm `\`, thành phần rỗng, `.`, `..`, khoảng trắng đầu, `\x01`, `\x7f` và `\x85`.

### Phản chứng mới F10

Đã chạy cùng dữ liệu YAML qua `doc_yaml` và `_yaml_cay`. Hai bộ đọc dựng cùng giá trị.

| Đầu vào | `doc_dac_ta` trực tiếp | `_git_do` khi gọi Git | `quyet_dinh` của bộ thu |
|---|---|---|---|
| Ref chứa `\x00` | `ValueError: embedded null byte` | `-1` | `KHONG_DO_DUOC/loi_bat_ngo` |
| Ref chứa `\x01` | `Do(spec_ref_sai)` | `1` | `DO/spec_ref_sai` |
| Path chứa `\x00` | `KhongDoDuoc` | Không tới Git | `KHONG_DO_DUOC/khong_doc_duoc_dac_ta` |
| Hash chứa `\x00` | `KhongDoDuoc` | Không tới Git | `KHONG_DO_DUOC/khong_doc_duoc_dac_ta` |

Ngoài ra, surrogate đơn `U+D800` trong ref hoặc path làm `doc_dac_ta` ném `UnicodeEncodeError` trên Linux.

Phép đo tầng `quyet_dinh` mô phỏng nguồn readback và lease, giữ nguyên đường đọc đặc tả và xử lý ngoại lệ của bộ thu. Không gọi mạng từ bộ thu.

N3b hiện gọi trực tiếp `doc_dac_ta` và chỉ định bốn kết luận. Trường hợp NUL là dữ liệu YAML đọc được, không thuộc nhóm tiêm lỗi Git được miễn. Đây là lý do mở F10 ở mức P3.

## 6. Kiểm độc lập Q1–Q4

### 6.1. Q1 so với bộ thu

Đã đối chiếu `ops/kiem_dong_wp_gate.py:68–73,134–148,338–347,370–395`.

Mục 1–4 của đặc tả tiền nhiệm và cả ba revision kế nhiệm giống nhau từng byte, SHA-256 cùng bằng `b5fcfa74f01cd429f61c785f1b750ddded3c91040e8da032956bd723c12eeced`.

| Chốt | Kết quả |
|---|---|
| Vắng khóa `spec_ref` | Ngoại lệ có chủ ý được ghi rõ |
| Q1.1 | Khớp kiểu chính xác, `fullmatch` 64 hex thường |
| Q1.2 | Đủ kiểu, `strip`, dấu `\`, hai dải điều khiển và ba thành phần cấm |
| Q1.3 | Khớp regex, kiểm kiểu, `check-ref-format` và phân loại rc |
| Q1.4 | Khớp khóa vắng, `null`, bằng, khác |
| Q1.5 | Khớp nguồn OID duy nhất, commit, literal path, số mục, kiểu blob, mode, rc Git và băm byte blob |

Q1.2 trình bày `strip` trước `_duong_sach`, trong khi mã gọi `_duong_sach` trước `strip`. Hai phép thuần và cùng kết luận lỗi. Không mở finding cho khác biệt này.

Thứ tự các bước có kết luận phân biệt được đã tự đo.

| Hai bước đồng thời hỏng | Kết luận |
|---|---|
| 2 và 3 | `KhongDoDuoc` |
| 3 và 4 | `spec_ref_sai` |
| 4 và 5, OID vắng | `spec_hash_lech` |

**Kết luận Q1:** Đạt về thứ tự quyết định và các vế nghiệp vụ của nhánh có khóa. Giới hạn đối chiếu ngoại lệ trực tiếp đã ghi riêng tại F10.

### 6.2. Q2 và hồi quy D4

Quét AST cùng các vùng fixture `_d1106_kho`, `_d1106_chay`, nhóm D2b, `_mdw_ca` không thấy trường `spec_ref` trong đường dựng lease hiện hữu của `kiem-dong-wp`.

Tôi chạy `cmd_kiem_dong_wp` trong bộ nhớ, mô phỏng I/O, các mốc ngoài D4 và việc bổ sung kết quả kiểm spec. Giữ nguyên kiểm lease, xử lý miễn, định dạng đầu ra và mã thoát.

| Tình huống | rc | THIẾU D4 | MIỄN D4 | `CÓ MIỄN: D4` |
|---|---:|---:|---:|---:|
| Vắng khóa ref | 0 | 0 | 0 | 0 |
| Ref hợp lệ | 0 | 0 | 0 | 0 |
| Chỉ lỗi lease | 12 | 1 | 0 | 0 |
| Chỉ lỗi spec #1554 | 12 | 1 | 0 | 0 |
| Lỗi kép | 12 | 2 | 0 | 0 |
| Lỗi kép, miễn đúng | 0 | 0 | 2 | 1 |
| Lỗi kép, sai neo | 12 | 2 | 0 | 0 |
| Lỗi kép, sai tác giả | 12 | 2 | 0 | 0 |
| Chỉ lỗi spec, miễn đúng | 0 | 0 | 1 | 1 |

**Đạt về cấu trúc.** `_ap_mien` xử lý được nhiều dòng cùng mã D4. Không cần mở rộng `MIEN_MA_D`. Chưa thể xác nhận hồi quy của mã triển khai tương lai.

Q3 và Q4 giữ nguyên hành vi bộ thu, workflow và đường miễn đã khai.

### 6.3. Trần 450 dòng và write set

**Khả thi có điều kiện.**

- `_tinh_lop_tu_write_set` trả `sensitive` cho từng tệp và cả tập hai tệp.
- Ba OID khai ADR-0053, ADR-0055, ADR-0060 đều có tệp tại commit, vắng ở cha thứ nhất và thuộc first-parent `origin/master` cục bộ. Clone không shallow.
- `packet_loop_test.py:9466–9509` có fixture Git hỗ trợ `100644`, `100755`, `120000`.
- Dòng 5575 và 12790–12837 có cơ chế phân loại đột biến và loại tín dụng giả.
- Dòng 21195–21214 có fixture miễn D4.

Có thể tham số hóa ca và nhập bộ thu để đọc độc lập. Không thấy yêu cầu kỹ thuật bắt buộc sửa tệp thứ ba.

Cần lưu ý `_doi_chung_khac_ho` tại dòng 4436 chọn đối chứng khác họ. Cơ chế có sẵn này không tự bảo đảm đối chứng cùng chiều cần thiết để đóng F03.

Trần dòng thêm thực tế và thời gian chạy vẫn `chua_do_duoc`.

### 6.4. H1

**Đạt.** Dòng 17 đúng mẫu yêu cầu.

```markdown
# kiem-dong-wp-spec-ref-2 r3 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP
```

`_spec_merge` đọc lại đúng 15.189 byte, LF thuần, khớp `packet_id`, revision và SHA-256.

## 7. Kế thừa và điều kiện dừng ADR-0069

### 7.1. Mục 5b và việc tách

**Đạt Q3 về cấu trúc.** Đã đọc và đếm lại ba verdict tiền nhiệm.

| class_slug | Lượt 1 | Lượt 2 | Lượt 3 | Số lần cũ | Kế thừa |
|---|---|---|---|---:|---:|
| `spec-ref-acceptance-coverage` | Mở | Mở | Mở | 3 | 2 |
| `acceptance-observation` | Mở | Mở | Mở | 3 | 2 |
| `windows-m3-evidence` | Mở | Mở | Mở | 3 | 2 |
| `spec-ref-source-semantics` | Mở | Mở | Đóng | 2 | 2 |
| `baseline-population-evidence` | Mở | Mở | Đóng | 2 | 2 |

Hai chuyển tiếp cũ là `0/5` và `2/5`, đủ điều kiện dừng cứng Q4.4.

Packet kế nhiệm có `packet_id` mới, đặc tả mới, revision khởi đầu mới và dòng khai ADR-0069. Việc tiếp tục dùng Issue #1985 phù hợp Q3.2.

Đã đọc lại [mục sổ tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103797952), [đính chính căn cứ](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103818759), [mục xét lại lượt 1](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8103922624) và [mục xét lại lượt 2](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8104058852). Mục cuối có đúng SHA, băm r2 và slug F03. Chưa xác nhận toàn bộ điều kiện thời gian Q6 bằng chuỗi JSON Q5.

Đo lại thống kê lịch sử trên 1.112 ref cục bộ thu được 1.205 blob lease phân biệt, 598 có `spec_ref`, 361 sai regex, 80 Issue và 46 blob lỗi đọc. Kết quả phù hợp giới hạn của bảng mục 1.

### 7.2. Điều kiện dừng hiện tại

| Chuyển tiếp kế nhiệm | U | F | Tỷ lệ |
|---|---:|---:|---:|
| Lượt 1 → 2 | 2 | 1 | 50% |
| Lượt 2 → 3 | 1 | 0 | 0% |

Chưa kích hoạt Q4.4 trong packet kế nhiệm vì chuyển tiếp đầu đúng 50%.

**Đã kích hoạt Q4.3.** `spec-ref-acceptance-coverage` có hai lần kế thừa và xuất hiện ở cả ba lượt kế nhiệm, tổng cộng năm lần.

Theo ADR-0069 Q3.2 và Q4.3, phải dừng packet này và tách phần còn lại sang `packet_id` mới. Không tiếp tục bằng r4 hoặc ghi sổ để mở thêm lượt trên cùng packet.

## 8. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Diff `208b803..7cbb610` có `ops/specs/**`, nằm ngoài làn lưu trữ M8.
2. **Bước 2 khớp, dừng.** Dòng 13 khai `windows: required`. Write set thi công cũng chạm `.claude/dev/**`.

`_phan_loai_windows` chạy trên diff thật trả `required`. Không xét bước miễn tài liệu hoặc `unknown`.

**Windows = `required`.**

N5 đủ ràng buộc quy phạm M3(a)–(c) và M4. Khi thi công phải đo hai SHA cùng máy trong một lệnh, đủ kết quả từng ID bắt buộc, kiểm tập đỏ, xử lý ca đỏ thuộc write set và có bằng chứng Windows thật cho N2. Không được tính `skipped` hoặc `not_run` thành đạt.

`full_mutant_audit` bắt buộc theo M9 đối với diff triển khai dự kiến, trừ miễn hợp lệ.

## 9. Bảng lớp lượt 3

Nguồn lượt trước là `3005dd565c2ff471d9a729ca4f6e7ad6c9e99e47`. Nguồn lượt này là `7cbb6102aa320b82c33f5dab68e55d9f871295fe`.

| class_slug | Finding IDs | Trạng thái | Mức cao nhất mở | Số lần cả kế thừa | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `spec-ref-acceptance-coverage` | F03 | Mở | P2 | **5** | Chuẩn hóa điều kiện độc lập và đối chứng cùng chiều. Kiểm ba đột biến regex còn sống, đột biến mất toàn bộ mode nhận, chốt bị che, rc, nguồn và băm trên hai nền. |
| `acceptance-observation` | F10 | Tái mở | P3 | **4** | Chuẩn hóa biên đối chiếu giữa lời gọi trực tiếp và tầng xử lý ngoại lệ của bộ thu. Kiểm NUL, lỗi mã hóa, đối chứng âm và đủ bốn kết luận thông thường. |

**Tổng cộng 2 lớp mở, 2 finding mở, 0 P0, 0 P1, 1 P2, 1 P3.**

Ba lớp kế thừa còn lại không phát sinh finding tại lượt này. F10 là biểu hiện mới của lớp tái mở, không đưa vào tử số hội tụ lượt 2 → 3.

## 10. Biên bản phép đo

| Trạng thái | Lệnh hoặc phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git rev-parse HEAD HEAD^{tree}` | 0, đúng SHA và tree đầu/cuối |
| `passed` | `git show`, `git diff`, `git cat-file`, `sha256sum` | 0, đủ đặc tả, năm verdict lịch sử và blob lease #1554 |
| `passed` | `git diff --check 208b803 HEAD` | 0 |
| `passed` | `git diff --exit-code 208b803 HEAD --` trên ba tệp mã liên quan | 0, mã nền không đổi |
| `passed` | `python -B` kiểm classifier, `_spec_merge`, `_phan_loai_windows`, AST và băm | 0 |
| `passed` | `python -B` chạy lại các phản chứng mục 3 lượt 2 và mở rộng quét lớp | 0, kết quả tại mục 4 |
| `passed` | `python -B` chạy chín tình huống D4 trong bộ nhớ | 0, đủ chín kết quả và assertion |
| `passed` | `python -B` đối chiếu YAML, ngoại lệ Git và `quyet_dinh` | 0, tái hiện F10 |
| `passed` | `git for-each-ref`, `_quet`, `doc_yaml` | 0, 1.205 blob phân biệt |
| `failed` | Probe regex ban đầu | 1, neo thay không duy nhất. Đã thu hẹp neo và chạy lại thành công |
| `failed` | Hai lần dựng probe D4 ban đầu | 1, fixture JSON comment chưa nối đúng vào bộ đọc. Đã sửa mô phỏng trong bộ nhớ và chạy lại thành công |
| `skipped` | Không có | — |
| `not_run` | Hồi quy mã triển khai, N4 Ruff, Windows thật, `full_mutant_audit`, CI và numstat triển khai | Chưa có bản triển khai |

Snapshot đầu/cuối của `status`, diff tracked, index, untracked và ignored đều rc 0, đầu ra rỗng. Các object lịch sử đã có sẵn, ref tiền nhiệm trỏ đúng `7937c91ee390819824282222c645c9739e6f0c38`, nên không cần fetch.

Không sửa tệp, cập nhật ref, ghi Issue hoặc gọi LIVE. Các phép đo đột biến và D4 đều thực hiện trong bộ nhớ trên Linux. Chưa có bằng chứng Windows thực thi.

KET_LUAN: request_changes
