# VERDICT — Review đặc tả lượt 3 · Issue #1985

**Đề nghị `approve`.** F02 đã vá thật, F01 không tái phát. Hai finding kế thừa F09 và F13 của `-5` đều đã được xử lý. Không phát hiện finding mới sau khi quét lại theo lớp.

## 1. Đối tượng và phạm vi

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `kiem-dong-wp-spec-ref-6` |
| Revision | 3 |
| Review class | `sensitive` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-6-r3.md` |
| Commit | `d3f97ccf1a5602959b527c00240c1f150d7d1fc9` |
| Tree | `b468eecc49180341f5ecd3c0376689c4b487bf5f` |
| Blob | `92f5266a13c68fde3693e494e40431ae773e96e4` |
| SHA-256 | `ab4d50460633a1de93dfbc398672d642ff1315089d5c761f281622ca42e4b039` |
| SHA-256 script | `9311636622b375f7704f29e59d2ed2fd3c9a3323f937f03d930d80cda08ff96d` |
| `continuation_base` | `2278d5f22ea790f456366485956441d1ad76b5ce` |

Đã kiểm HEAD, blob và SHA-256 trước khi đọc đặc tả. Áp dụng ADR-0060, ADR-0068 và ADR-0069, đối chiếu các ADR liên quan, PROTOCOL và L1–L7.

Đọc được [lời duyệt tách của chủ kho](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114478130), [mục sổ tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114483574), [mục sổ lượt 1](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114636006) và [mục sổ lượt 2](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114772699).

Đây là review đặc tả. Chưa có mã ứng viên `-6`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Lượt liền trước là review đặc tả r2 tại `4516ab3`, verdict tại `0f15761`. Finding duy nhất là F02.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F02 · `-6` lượt 2 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Tái hiện xanh giả của script r2 với dấu chéo ngược trước dấu phân cột. Script r3 bác mọi biến thể đã thử trên N1, N2, I và DB ở cả hai chế độ. |

Kiểm hồi quy và lịch sử kế thừa riêng.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F01 · `-6` lượt 1 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Tám bản méo gồm bốn hàng thiếu dấu mở đầu và bốn biến thể có thêm cột. Script r1 nhận cả tám, script r3 bác cả tám. |
| F09 · `-5` lượt 3 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Bác đủ các phản chứng cũ về tiêu đề, vạch, mã bước, số ô, tên trùng, dấu mới và DB. Kiểm bổ sung ranh giới khối và phân cột không tìm được xanh giả trong phạm vi §5c khai kiểm. |
| F13 · `-5` lượt 3 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Đảo thứ tự hai lần thêm lỗi D4 làm `kep` đỏ trong khi tập dòng bằng nhau. `1554` và `chi_lease` vẫn đạt. Đo riêng D12 xác nhận dòng tổng kết cũng thay đổi. |

**Kết luận theo lớp:** `acceptance-observation` đóng ở lượt này.

## 3. Bảng finding

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| — | — | — | — | Không có finding mở hoặc finding mới. |

## 4. Bằng chứng đo lại §5c

### 4.1. Bản gốc

Đã chạy script r1 nguyên bản trên đặc tả r1 và script r3 trên cả ba revision.

| Phép đo | Script r1 / r1 | Script r3 / r1 | Script r3 / r2 | Script r3 / r3 |
|---|---:|---:|---:|---:|
| N2 | 76 + 4 | 76 + 4 | 76 + 4 | 76 + 4 |
| I | 12 + 3 | 12 + 3 | 12 + 3 | 12 + 3 |
| N1 | 18 + 7 | 18 + 7 | 18 + 7 | 18 + 7 |
| DB, ID riêng | 155 | 155 | 155 | 155 |
| Đối chiếu thường | rc 0 | rc 0 | rc 0 | rc 0 |
| `--tu-kiem` | 25/25 | 38/38 | 38/38 | 38/38 |

Mọi bảng đều có số lệch bằng 0 trên bản gốc. Kết quả `--dung-db` trùng nguyên văn dòng 389–545 của r3.

### 4.2. Phản chứng độc lập

Tạo thêm 52 bản méo trong `scratch/`, ngoài 38 bản tự kiểm có sẵn.

| Nhóm biến thể | Số bản | Script r3 bác ở cả hai chế độ |
|---|---:|---:|
| Hàng thiếu dấu mở đầu, hàng tách bằng dòng trống, thụt lề, thiếu dấu đóng, dấu phân cột đã thoát ngoài khối | 20 | 20 |
| Chèn cột trái nghĩa, dùng từ 0 đến 5 dấu chéo ngược trước dấu phân cột | 24 | 24 |
| Một hoặc hai dấu chéo ngược trước dấu đóng cuối hàng | 8 | 8 |
| **Tổng** | **52** | **52** |

Đo riêng F01 bằng tám bản dựng từ phản chứng của verdict lượt 1. Cả tám chuyển từ `(rc 0, rc 0)` trên script r1 sang `(rc 1, rc 1)` trên script r3.

Đo F02 trên cùng đầu vào với script r2 và r3.

| Số dấu chéo ngược trước dấu phân cột chèn | N1, N2, I trên r2 | N1, N2, I trên r3 | DB trên r3 |
|---:|---|---|---|
| 0 | Bác | Bác | Bác |
| 1 | Nhận | Bác | Bác |
| 2 | Nhận, xanh giả | Bác | Bác |
| 3 | Nhận | Bác | Bác |
| 4 | Nhận, xanh giả | Bác | Bác |
| 5 | Nhận | Bác | Bác |

Pandoc với bộ đọc `gfm` xác nhận ba phản chứng dùng hai dấu chéo ngược thực sự làm đổi nội dung cột nghiệm thu.

- N1 `dung` hiển thị rc `12`.
- N2 `nhan_100755` hiển thị `BAD`.
- I `ref_am` hiển thị `BAD`.

Script r3 bác cả ba.

Cơ chế sửa tại `doi_chieu_bang.py` dòng 81–116 xử lý chung ranh giới khối và dấu phân cột. Các kiểm tra số ô, miền giá trị, tên hàng, dấu mới và đối chiếu nguồn tiếp tục hoạt động sau bước này.

Giới hạn của §5c vẫn được khai rõ. Nội dung tự do của đầu vào và nguyên văn dòng N1 cần đối chiếu thủ công. Không dùng kết quả script để thay thế phần kiểm đó.

## 5. Dựng lại H3 và kiểm F13, Q5

### 5.1. Nền H3

Đã lấy bundle từ `39d2de0`, xác minh bằng `git bundle verify`, nhập ref H3 và cherry-pick ba commit `16771de`, `6b586aa`, `1c43b0b` lên `2278d5f` trong kho riêng dưới `scratch/`.

| Phép đo | Kết quả |
|---|---|
| Bundle | Hợp lệ, đúng H3 và tiền đề `5ffa0ac` |
| `packet_loop.py` | +38/−0 |
| `packet_loop_test.py` | +313/−0 |
| Tổng | +351/−0 |
| `sr1985_*` | 21/21 đạt |
| Nhóm ID Q5 | 245 ID |
| Ca kiểm mốc đột biến | Đỏ đúng hai mốc `r1187_ref_abbreviated`, `r1187_ref_uppercase`, mỗi mốc khớp hai chỗ |

### 5.2. Đối chứng thứ tự N1

Đảo hai khối thêm lỗi lease và `spec_ref`, giữ nguyên phần tổng kết.

| Ca | H3 | Sau đảo |
|---|---|---|
| `sr1985_n1_kep` | Đạt | Đỏ |
| `sr1985_n1_1554` | Đạt | Đạt |
| `sr1985_n1_chi_lease` | Đạt | Đạt |

`kep` đòi `[D4L, D4S(3), C44]`, thực nhận `[D4S(3), D4L, C44]`. Hai tập dòng bằng nhau, hai danh sách khác nhau.

Đối chứng D12 nhân đôi lệnh thêm lỗi `spec_ref` làm `1554` đổi tổng kết từ `thiếu D4` thành `thiếu D4; D4`. Lời đính chính F13 khớp phép đo.

### 5.3. Q5 và N7

Dựng thử phương án hằng hai nhóm trong `scratch/`, cập nhật chỉ số OID và neo lại bốn mốc.

| Mốc | Số chỗ khớp | Ca đích | Kết quả |
|---|---:|---|---|
| `r1187_ref_abbreviated` | 1 | `r1187_ref_short` | `GIET` |
| `r1187_ref_uppercase` | 1 | `r1187_ref_upper` | `GIET` |
| `r1187_ref_tags` | 1 | `r1187_ref_tag` | `GIET` |
| `r1187_fallback_metadata` | 1 | `r1187_spec_missing_object` | `GIET` |

Bảy ca dương được chọn đều đạt, gồm bốn ca đích, hai ca kiểm mốc và N2. Chép lại literal vào `_kiem_spec_ref` làm ca kiểm mốc đỏ, ba mốc regex khớp hai chỗ.

## 6. Phạm vi diff và kế thừa

### 6.1. Phạm vi thay đổi

SHA-256 của `-5` r3 đo được là `027e8532774b790e16249d389683a01bf3f94948b683da11a7e6bc6f13703ecd`.

Đã đối chiếu các chặng thay đổi đặc tả và script.

- `-5` r3 → `-6` r1 gồm nhận diện packet, lịch sử kế nhiệm, đo lại master, F09, F13, chú thích lịch sử HT và §5b.
- `-6` r1 → r2 gồm F01, ranh giới bảng, sáu đối chứng bổ sung và lịch sử lớp.
- `-6` r2 → r3 gồm F02, quy tắc phân cột, bảy đối chứng bổ sung và cập nhật lần tính thứ tư.

Không phát hiện thay đổi phạm vi nghiệm thu khác. Q1–Q8, write set, bảng DB và nghĩa vụ N3–N7 giữ nguyên nội dung thực chất.

### 6.2. Đếm lớp theo ADR-0069

Đối chiếu các bản ghi `ma-1..3` của `-4`, `dac_ta-1..3` của `-5`, `dac_ta-1..2` của `-6` và lịch sử kế thừa tại §5b.

| class_slug | `-4` tính / thật | `-5` tính / thật | Kế thừa `-6` | Sau lượt 2 | Sau lượt 3 |
|---|---:|---:|---:|---:|---:|
| `acceptance-observation` | 5 / 3 | 5 / 3 | 2 | 4 | **4** |
| `spec-ref-acceptance-coverage` | 5 / 3 | 4 / 2 | 2 | 2 | 2 |
| `baseline-population-evidence` | 2 / 0 | 3 / 1 | 2 | 2 | 2 |
| `windows-m3-evidence` | 2 / 0 | 2 / 0 | 2 | 2 | 2 |
| `spec-ref-source-semantics` | 2 / 0 | 2 / 0 | 2 | 2 | 2 |
| `review-scope-invariant` | — | 1 / 1 | 0 | 0 | 0 |
| `spec-owner-escalation` | — | 1 / 1 | 0 | 0 | 0 |

`ruff-baseline-drift` xuất hiện một lượt ở `-4`, không đạt ngưỡng kế thừa.

Hai mục sổ của `-6` khớp revision, SHA, băm đặc tả, slug và lượt tương ứng. Thời điểm tạo lần lượt là `07:15:26Z` và `07:23:36Z`, đều sau bản ghi verdict tương ứng, không có thay đổi `updated_at`.

**§5b đúng về số đếm.** Lượt này không có finding nên `acceptance-observation` giữ lần tính thứ tư theo ADR-0069 Q4. Không phát sinh lần thứ năm.

### 6.3. Hội tụ

| Chuyển tiếp | Lớp đóng / lớp mở trước | Tỷ lệ |
|---|---:|---:|
| Lượt 1 → 2 | 0/1 | 0% |
| Lượt 2 → 3 | 1/1 | **100%** |

Không có hai chuyển tiếp liên tiếp dưới 50%. Không có lớp mới hoặc lớp tái mở.

## 7. Quét lại toàn bộ đặc tả

| Phạm vi | Kết quả |
|---|---|
| Mục 1 | Đếm lại 22 commit từ `9bf300c` đến `2278d5f`, 13 commit từ `2278d5f` đến `e287652`. Ba blob liên quan khớp và không đổi tới `08d1752`. |
| Q1–Q4 | Đối chiếu đặc tả `-4` r2, `doc_dac_ta`, `doc_blob` và H3. Thứ tự kiểm, ngoại lệ vắng khóa, nguồn OID ghim và điều kiện D4 nhất quán. |
| Q5–Q6 | Dựng lại được H3 và phương án hai nhóm. Bốn mốc có đối chứng dương, âm và ca đích phân biệt được. |
| Q7 | Giới hạn độ phủ theo bảng hữu hạn, vẫn cho phép finding có phản chứng hành vi thật, sai bằng chứng, sai write set hoặc vượt trần. |
| Q8 | Đối chiếu `chay_suite`, `_co_sap_do`, `ChotB4`. Tiêu chí đúng kiểu, đúng tên ca và chuỗi nguyên nhân phù hợp với cơ chế chấm dự kiến. |
| N1 | 25 ca, gồm 18 ca H3 và bảy ca mới. Kiểm lại đối chứng thứ tự và D12. |
| N2 | 80 hàng, gồm 76 hàng H3 và bốn hàng mới. Hai hàng vắng khóa có ngoại lệ tường minh. |
| I | 15 hàng, gồm 12 hàng H3 và ba hàng mới. Miền mã bước và số lần tiêm có phép kiểm. |
| G, HT | Hai hàng G, 11 hàng HT và bốn đối chứng HT-D. Không phát hiện mâu thuẫn mới với Q8. |
| DB, N3 | 155 ID riêng, gồm 147 hành vi, ba đối chứng chấm và năm trung tính. Phân biệt nghĩa vụ review đột biến với `full_mutant_audit` theo M9. |
| N4 | Ruff F trên nền và H3 cùng rc 1, cùng 16 thông báo gồm 8 F401, 3 F841, 3 F811, 2 F541. Đa tập thêm 0, mất 0. |
| N5 | Dẫn đúng M3(a)–(c) và M4. |
| N6 | Hai ID `CA_DAI` khớp bộ chia mảnh. Bộ lọc Linux loại `wp1174_windows_claim_rejected`. |
| N7 | Tái hiện màu âm H3, kiểm bốn mốc trên bản dựng hai nhóm và đối chứng chép lại literal. |
| Dòng khai | Các OID ADR-0053, ADR-0055, ADR-0060 nằm trên first-parent `origin/master`, thêm đúng tệp so với cha thứ nhất. Kho không shallow. Có dòng khai ADR-0069. |
| Write set, trần | Hai tệp, H3 thêm 351 dòng, còn 99 dòng tới trần 450. Khoảng dự kiến 414–449 được ghi là ước lượng. |
| L1–L7 | Không phát hiện thêm sai lệch thước đo hoặc điểm hỏi chủ kho tự đặt. Nâng trần kích thước và mở rộng write set đã gắn E2. |

### Windows — chốt theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet có đặc tả trong `ops/specs/**` và mã dự kiến trong `.claude/dev/**`, không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Write set thuộc `.claude/dev/**` và đặc tả khai `windows: required`.

Dừng tại bước 2.

**Phân loại Windows `required`.** Nghĩa vụ chạy Windows trên máy chủ kho theo M3 và M4 còn phải thực hiện khi có ứng viên mã.

## 8. Giới hạn phép đo

- Chưa xác minh độc lập trạng thái CI run `52067976720`.
- Đã đếm nhóm Q5 có 245 ID và chạy tập đối chứng chọn lọc. Chưa chạy lại toàn bộ 245 ID hoặc phương án hằng một nhóm.
- Chưa chạy toàn suite, 150 đột biến phải chấm, HT-D, M9 hoặc Windows trên ứng viên `-6` vì chưa có mã ứng viên.
- Phép đo hiển thị Markdown dùng Pandoc GFM. Chưa đo trực tiếp giao diện GitHub.
- Bản dựng H3 dùng cấu hình Git cục bộ trong `scratch/` để thực hiện cherry-pick không ký. Không thay đổi cấu hình hoặc nội dung `clone/`.
- Kiểm cuối xác nhận `clone/` vẫn ở đúng HEAD, `git status --porcelain --ignored` rỗng. Không push, không gọi API ghi.

Các giới hạn trên không để lại finding mở đối với phạm vi review đặc tả lượt này.

## 9. Bảng lớp

| class_slug | finding_ids | trạng thái | mức cao nhất còn mở | lần tính | Nguồn và phép kiểm đóng |
|---|---|---|---|---:|---|
| `acceptance-observation` | `[]` | `dong` | `null` | 4 | F09, F13 tại `17863977`, F01 tại `8dcbf8a`, F02 tại `4516ab3`. Kiểm cấu trúc trước chuẩn hóa, bác dạng phân cột nhập nhằng, 38 đối chứng có sẵn, 52 bản méo độc lập, tám phản chứng F01 và đối chứng thứ tự H3 đều đạt yêu cầu đóng lớp. |

**Tổng cộng 0 lớp mở, 0 finding.**

P0 = 0, P1 = 0, P2 = 0, P3 = 0.

Đủ điều kiện approve đặc tả r3 tại đúng SHA đã kiểm theo ADR-0060 M1, ADR-0068 và ADR-0069. Verdict này không thay thế review mã hoặc bằng chứng đủ điều kiện merge.

KET_LUAN: approve