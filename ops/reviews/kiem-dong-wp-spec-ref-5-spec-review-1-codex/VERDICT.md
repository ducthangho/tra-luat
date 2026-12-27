# VERDICT — Review đặc tả lượt 1 · #1985

**Kết luận đề nghị `request_changes`.** Có 5 finding P2 và 3 finding P3, thuộc 5 lớp nguyên nhân. Không có P0 hoặc P1.

## 1. Đối tượng và phạm vi

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `kiem-dong-wp-spec-ref-5` |
| Revision | 1 |
| Review class | `sensitive` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-5-r1.md` |
| Commit | `b3c7cc1e2eedb9f20cc949209688c3146dd97702` |
| Tree | `5f9612556e30df715be6c3353e75310ca43c7cbd` |
| Blob | `61f1712eb36237dba8a4768529a9df0c804563fe` |
| SHA-256 | `2f8cf15e326abcab8232ce99ce526518953aedbf1367a2f3cbf003087ae6616a` |
| Bản cục bộ | Trùng blob và SHA-256 nguồn authoritative |
| `continuation_base` | `2278d5f22ea790f456366485956441d1ad76b5ce` |

Đã kiểm băm trước khi đọc. Đây là review đặc tả, chưa có mã ứng viên của packet mới. Các phép thử H3, đột biến và thử nghiệm Q5 đều thực hiện trong `scratch/`. Không sửa `clone/`, không push, không gọi API ghi.

Đã đối chiếu đặc tả `-4` r2, hai verdict đặc tả, ba verdict mã, ba bản ghi `verdict_lop`, bundle H3 và các ADR, protocol, skill được giao. SHA-256 của đặc tả tiền nhiệm và verdict mã lượt 3 đều khớp lời khai.

Đọc được [báo cáo dừng](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8110796174), [đính chính hồi quy ca mốc](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8110883985) và [miễn N4 của packet cũ](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8109963753). Nội dung phù hợp với lịch sử dừng và miễn được trích. Ca #1554 cũng có [biên nhận đóng bằng CLI](https://github.com/ducthangho/tra-luat/issues/1554#issuecomment-8095387687) và [thông báo mở lại vì `spec_ref_sai`](https://github.com/ducthangho/tra-luat/issues/1554#issuecomment-8095404924).

## 2. Findings

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| F01 | `spec-ref-acceptance-coverage` | P2 | 116, 129–132, 179–187 | N2 đòi mọi hàng đồng nhất kết luận và argv với bộ thu, kể cả hai hàng vắng `spec_ref`. Chạy thật cả hai hàng cho helper trả `None`, 0 lệnh, 0 băm, còn bộ thu ném `KhongDoDuoc` sau 3 lệnh. H3 dòng 21461 chủ động bỏ phép so bộ thu khi bước `0`. Ghi ngoại lệ rõ cho hai hàng này, giữ phép so độc lập với bộ thu cho các hàng có khóa. |
| F02 | `acceptance-observation` | P2 | 280–285, 449–455 | Hai quy tắc xác định hàng giết trái nhau. Phần DB bắt buộc tên hàng chỉ định xuất hiện trong assertion, N3 lại cho phép hàng khác cùng bảng. Ngoài ra, H3 bắt ngoại lệ helper thành assertion thiếu tên hàng. A01 đo được `AssertionError: _kiem_spec_ref ném KeyError: 'spec_ref'`, không có `vang_khoa`. Chốt một quy tắc duy nhất, bổ sung tên hàng vào assertion bắt ngoại lệ của helper và phân biệt nó với ngoại lệ hạ tầng. |
| F03 | `spec-ref-acceptance-coverage` | P2 | 280–285, 354, 358–363, 377, 380–381 | DB mất thông tin vị trí khiến B09 và B32 có cùng nguyên bản, biến thể và ca giết, dù verdict nguồn sửa hai lệnh khác nhau. B09 sửa `ls-tree` dòng 4387, B32 sửa `cat-file -t` dòng 4384. Bảy hàng regex còn chép thừa một dấu chéo ngược trước dấu phân cách lựa chọn. Khôi phục vị trí hoặc ngữ cảnh duy nhất của từng đột biến và cách escape của bảng nguồn. |
| F04 | `acceptance-observation` | P2 | 69–73, 483–491 | Q5 cho chọn regex hai nhóm và đổi chỉ số OID, nhưng thiếu mốc phụ thuộc `r1187_fallback_metadata`. Thử đúng phương án hai nhóm, neo lại ba `r1187_ref_*`, ca mốc vẫn đỏ vì `spec = blob(m[1])` khớp 0 chỗ. Neo lại cả mốc thứ tư khi đổi chỉ số nhóm, giữ ca đích `r1187_spec_missing_object` và kiểm nó đỏ bằng assertion. |
| F05 | `review-scope-invariant` | P2 | 80–90, 449–455 | Q7 giới hạn tuyệt đối quyền mở finding bằng bốn điều kiện, trong đó phản chứng sản phẩm chỉ bao quát Q1, Q2 và đồng nhất bộ thu. Chẳng hạn thay đổi sai hành vi `_spec_merge` theo Q5 nhưng chưa làm đỏ ca cũ có thể nằm ngoài cả bốn điều kiện. §8.3 và INV-12 vẫn đòi reviewer tự dựng phép kiểm và quét cả lớp. Giữ bảng hữu hạn để chấm độ phủ, bổ sung ngoại lệ cho vi phạm thực chứng mọi quyết định bắt buộc, protocol, ADR và sai lệch bằng chứng. Giữ nguyên nghĩa vụ xử lý P3 của M1. |
| F06 | `baseline-population-evidence` | P3 | 44–46 | `git rev-list --count 9bf300c..2278d5f` trả **22**, đặc tả ghi 23. Diff có 68 tệp thêm dưới `ops/`, không có đường dẫn khác. Sửa số commit và ghi lệnh đếm. |
| F07 | `spec-ref-acceptance-coverage` | P3 | 179–182, 217 | Hàng `b5_hoa_thuong` của H3 dòng 21416 đặt cả `spec_path` lẫn `spec_hash` của byte CRLF. Bảng mới chỉ đổi path nên theo mặc định dùng hash của `# đặc tả\n`. Hai đầu vào hiện cùng dừng `5l:0`, nhưng lời khai giữ nguyên đầu vào H3 sai. Ghi đủ hash CRLF cho hàng này. |
| F08 | `spec-owner-escalation` | P3 | 521–524 | Câu chờ chủ kho duyệt băm thiếu mã E theo L7. Ngay đoạn đó khai không chạm E4, E5 và không đảo quyết định chủ kho. Xác định căn cứ thực tế theo ADR-0067. Nếu thuộc diện được ủy quyền thì bỏ điểm chờ và ghi nghĩa vụ đóng băng sau review độc lập approve. Nếu cần chủ kho thì ghi đúng mã E và căn cứ. |

## 3. Bằng chứng đo nền

Đo trên Linux, Git 2.43.0, Python 3.13.18, `python3 -m ruff` 0.17.8.

| Phép đo | Kết quả |
|---|---|
| `origin/master` trong clone | `2278d5f`, trùng `continuation_base` và cha của SHA review |
| `packet_loop.py` tại hai nền | `5ac5cfdbb0ec13667bde08741a2d8f522d08ad73` |
| `packet_loop_test.py` tại hai nền | `9865ca5eaa9917f6223a9d648bd85ca4de9a9772` |
| `kiem_dong_wp_gate.py` tại hai nền và `208b803` | `38e8fe04735b4d03a7ede7bdee63bb26f1ea89e8` |
| Commit giữa hai nền | 22, sai lời khai 23 |
| `git bundle verify` | rc 0, đúng ref H3 và tiền đề `5ffa0ac` |
| Cherry-pick lên `9bf300c` | Sạch, đủ ba commit |
| Cherry-pick lên `2278d5f` | Sạch, đủ ba commit |
| Numstat trên cả hai nền | `packet_loop.py` +38/−0, `packet_loop_test.py` +313/−0 |
| `sr1985_*` trên bản dựng | 21/21 đạt |
| `moc_dot_bien_phai_khop_DUNG_MOT_CHO` | Nền đạt, bản dựng đỏ đúng hai mốc được khai |
| `moc_kiem_TU_NO_co_rang` | Đạt cả hai vế |
| `grep -cF` N7 | Nền 1, bản dựng 2 |
| Ruff F | Hai vế rc 1, cùng 16 thông báo, đa tập thêm 0, mất 0 |

Ba commit nhập được là `16771de3aa0cc7fce72bf54e229d0a98b8db7f94`, `6b586aa169e96dfdcc5c8af93111ebac1f991da3` và `1c43b0b0223992cee2753667ef19204732d37815`.

Cherry-pick dùng `--no-gpg-sign` trong bản sao tạm vì dịch vụ ký commit của môi trường không hoạt động. Không thay đổi nội dung áp dụng.

Ruff đo được đúng 3 F841 ở mã sản phẩm, 8 F401, 2 F541 và 3 F811 ở tệp test. N4 có nền thực hiện được.

## 4. Quét các bảng nghiệm thu

### N1, N2, I và G

| Bảng | H3 | Đặc tả mới | Kết quả |
|---|---:|---:|---|
| N1 | 18 | 25 | Bảy hàng mới dựng được bằng Git thật |
| N2 | 76 | 80 | Bốn hàng mới phân biệt được đột biến. Còn F01, F07 |
| I | 12 | 15 | Ba hàng mới tiêm được đúng một lần |
| G | 2 hàng trong 1 ID | 2 hàng trong 1 ID | Miền rc mới xử lý đúng cơ chế lỗi F04 cũ |
| HT | 0 | 8 | Cả tám phép tiêm tái hiện được |

Đối chiếu 18 ca CLI cũ với `CASES` của H3 cho kết quả khớp các dòng mong đợi, kể cả thứ tự hai lỗi D4, D1, D2 và miễn đúng hoặc sai neo. `_d5_don_rac` chỉ lấy `packet_issue` từ lease. `_d2b` không nhận lease.

Đã bọc hàm Git của bộ thu và so trực tiếp argv với helper trên 74 hàng H3 có `spec_ref`. Không thấy lệch. Hai hàng còn lại cho phản chứng F01.

### Đo mười đột biến sống của lượt trước

Mỗi hàng dưới đây dùng bản sao H3, thay đúng điều kiện được giao rồi chạy phép đo phân biệt.

| ID | Hàng | H3 | Đột biến |
|---|---|---|---|
| Y01 | `b1_ff10` | KĐĐ, 0 lệnh | `spec_hash_lech`, 4 lệnh |
| Y02 | `b3_oid_ff10` | `spec_ref_sai`, 0 lệnh | KĐĐ, 2 lệnh |
| Y03 | `b3_ns_hoa` | `spec_ref_sai`, 0 lệnh | Nhận, 4 lệnh |
| Y05 | `loai_1_dung` | KĐĐ, 2 lệnh, 0 băm | Nhận, 4 lệnh, 1 băm |
| Y06 | `ls_1_dung` | KĐĐ, 3 lệnh, 0 băm | Nhận, 4 lệnh, 1 băm |
| Y08 | `nhan_rong` | Nhận, 1 băm | KĐĐ, 0 băm |
| Y09 | `path_vang` | rc 12 | rc 0 |
| Y10 | `kep_lease_id` | Hai lỗi D4 | Chỉ còn lỗi lease |
| Y11 | `kep_packet_id` | Hai lỗi D4 | Chỉ còn lỗi lease |
| Y12 | `kep_generation` | Hai lỗi D4 | Chỉ còn lỗi lease |

Cả mười phép đo đều phân biệt được. Bộ thu trả đúng `b''` với blob rỗng có hash đúng. `blob_1_khop` cũng phân biệt được Y07. Ba hàng `chi_*` mới đều đạt trên H3 và trên Y10–Y12 tương ứng, phù hợp vai trò đối chứng.

### HT và tín dụng giả

Kết quả tự đo bằng `chay_suite` và `_phan_loai_giet` của H3, giới hạn đúng các ID của bảng HT.

| Hàng | SONG | TIN_DUNG_GIA | GIET sai |
|---|---:|---:|---:|
| `ht_g_os` | 0 | 4 | 0 |
| `ht_g_cpe` | 0 | 4 | 0 |
| `ht_g_unicode` | 0 | 2 | 2 |
| `ht_mkdtemp` | 0 | 2 | 2 |
| `ht_nap` | 0 | 3 | 0 |
| `ht_ghi_yaml` | 0 | 2 | 0 |
| `ht_run` | 0 | 1 | 0 |
| `ht_sha256` | 2 | 2 | 0 |

Hai ID bị chấm sai trong mỗi hàng `ht_g_unicode` và `ht_mkdtemp` là N2 và I. HT đo đúng lỗ hổng của F04 lượt 3.

Đối chứng G trên H3 cho X08 assertion `d1_hong` với `(12,1)` thay `(12,0)`. Y15 và Y16 bị chấm `GIET` dù lần lượt trả `(2,0)` và `(1,0)` ở `d1_dat`. Y17 được `TIN_DUNG_GIA`. Quy tắc kiểm miền rc trước phép so của G khắc phục đúng hai tín dụng giả này.

N3 vẫn cần sửa F02 để quy định rõ assertion hành vi hợp lệ khi helper ném ngoại lệ và cách ghi tên hàng. Không được tính mọi chuỗi lỗi thường do `chay_suite` trả về thành assertion hợp lệ.

## 5. DB và hai nghĩa vụ N3

So trực tiếp phần N3 của blob `58e4d3289096ff31b55daf91e7bdbcde3350ee91` với bảng DB.

| Nhóm | Nguồn | Đặc tả |
|---|---:|---:|
| A | 6 | 6 |
| H | 8 | 8 |
| P | 14 | 14 |
| R | 22 | 22 |
| Q | 7 | 7 |
| B | 36 | 36 |
| O | 4 | 4 |
| D | 17 | 17 |
| X | 16 | 16 |
| Y | 20 | 20 |
| C | 5 | 5 |
| **Tổng** | **155** | **155** |

Có đúng 155 ID riêng biệt, không thiếu hoặc thừa ID. Phân hoạch 147 hành vi, 3 đối chứng chấm và 5 trung tính đúng. Sau khi chuẩn hóa phần escape thừa của bảy hàng ở F03, các cặp nguyên bản và biến thể khớp nguồn.

Đã quét các cặp mô tả trùng nhau, gồm H03/R10, H06/R19, Q04/B23, B09/B32 và Y05/Y07. B09/B32 mất cả dấu hiệu phân biệt ở cột ca giết. Vì vậy chưa thể xác nhận bảng độc lập bảo đảm đủ 155 nghĩa phân biệt.

Các biến thể A01, A06, H01, P01, R01 và Y20 cần đặc biệt giữ phân biệt giữa assertion bắt ngoại lệ helper và lỗi hạ tầng. B12 còn có đối chứng `ls_hai` độc lập.

Hai nghĩa vụ N3 được tách đúng. Registry hiện xếp `packet_loop_test.py` vào `DA_NOI`. M9/K7 không thay phép đo DB của reviewer mã.

## 6. Q5, N6, N7 và giới hạn kích thước

### Q5 và N7

Thử nghiệm dùng một hằng regex hai nhóm trong bản sao, `_spec_merge` lấy OID nhóm 2.

| Đối chứng | Kết quả |
|---|---|
| Chỉ neo lại ba `r1187_ref_*` | Ca mốc đỏ vì `r1187_fallback_metadata` khớp 0 chỗ |
| Neo lại thêm `r1187_fallback_metadata` | Cả hai ca mốc đạt |
| `r1187_ref_abbreviated` | `r1187_ref_short` đỏ bằng assertion |
| `r1187_ref_uppercase` | `r1187_ref_upper` đỏ bằng assertion |
| `r1187_ref_tags` | `r1187_ref_tag` đỏ bằng assertion |
| `r1187_fallback_metadata` | `r1187_spec_missing_object` đỏ bằng assertion |
| Chép lại literal vào helper | Hai vị trí literal, ca mốc đỏ |

Hướng một hằng regex thực hiện được. F04 yêu cầu đặc tả ghi đủ phụ thuộc đã đo.

### N6

Bộ chia hỗ trợ 16 mảnh, chỉ số 0–15. Hai `CA_DAI` đúng là `wp1303_target_human_chain` và `wp1303_target_supported_pairs`.

Đo qua `ca_dang_ky` và `chia` trên Linux cho 2.049 ID của nền và 2.070 ID của bản H3 dựng lại. Ca mốc nằm trong mảnh 15 ở cả hai vế. Phép so tập đỏ sẽ bắt hồi quy mốc đã lọt ở `-4`.

Cần hiểu số ID theo tập áp dụng sau bộ lọc nền của `main()`. `CASES` thô có 2.050 và 2.071 phần tử, vì Linux loại `wp1174_windows_claim_rejected`. Nên ghi rõ cách đếm này trong N6 và lưu kết quả từng ID cùng tập bỏ qua.

Chưa chạy toàn bộ 16 mảnh và hai ca dài. Đã kiểm phân hoạch và chạy trực tiếp nhóm ca liên quan. Đây chưa phải bằng chứng đạt N6 của ứng viên tương lai.

### Write set và trần

Write set có đúng hai đường dẫn. Mã dựng lại thêm 351 dòng, còn 99 dòng trước trần 450. Khoảng dự kiến thêm 60–100 dòng đưa tổng tới 411–451, có khả năng vượt một dòng.

Kế hoạch dừng trước review và xử lý `nang_tran` của ADR-0053 theo E2 phù hợp. Bốn trục Q2 của ADR-0069 vẫn đi theo Q3 khi chạm trần.

## 7. ADR, protocol và lịch sử lớp

### Dòng khai

Clone không shallow. Mỗi dòng khai xuất hiện đúng một lần.

| ADR | OID land | Có tệp tại OID | Vắng tại cha thứ nhất | Thuộc first-parent `origin/master` |
|---|---|---|---|---|
| 0053 | `8ab1007` | rc 0 | rc 128 | Có |
| 0055 | `d2e3052` | rc 0 | rc 128 | Có |
| 0060 | `36d7c5d` | rc 0 | rc 128 | Có |

Ba phép đo đạt trên ref có sẵn. Dòng `tran_dung_som: ADR-0069` đúng vị trí và chính tả. Dòng `dieu_kien_merge` đạt ADR-0062 N1. Chưa xác nhận độ mới của ref master qua fetch tại thời điểm công bố.

### §5b và ADR-0069

Đếm chung hai lượt đặc tả và ba lượt mã của `-4`, chỉ tính lượt khác approve có finding thực sự thuộc lớp.

| Lớp | Đặc tả 1 | Đặc tả 2 | Mã 1–3 | Số thật tại `-4` | Mang sang `-5` |
|---|---:|---:|---:|---:|---:|
| `spec-ref-acceptance-coverage` | 0 | 0 | 3 | 3 | 2 |
| `acceptance-observation` | 0 | 0 | 3 | 3 | 2 |
| `windows-m3-evidence` | 0 | 0 | 0 | 0 | 2 |
| `spec-ref-source-semantics` | 0 | 0 | 0 | 0 | 2 |
| `baseline-population-evidence` | 0 | 0 | 0 | 0 | 2 |
| `ruff-baseline-drift` | 0 | 0 | 1 | 1 | 0 |
| `adr0069-inheritance-count` | 1 | 0 | 0 | 1 | 0 |

Đối chiếu F03 và F10 trong verdict đặc tả lượt 1 của `-4` là xác nhận đóng finding lịch sử. Không tính chúng thành finding mới. F11 là finding mới của lượt ấy.

§5b đếm đúng hai lớp chính đạt 5 lần tính tại `-4`. Hội tụ hai chuyển tiếp mã là 1/3 và 0/2. Cả Q4 mục 3 và 4 đều dẫn tới dừng cứng.

### Windows theo M3

1. Packet không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`, đồng thời write set dự kiến chạm `.claude/dev/**`. Khớp bước 2 và dừng.

**Phân loại `required`.** Chưa có kết quả Windows của ứng viên mới. N5 giữ nghĩa vụ M3(a)–(c) và M4. Không áp ngoại lệ riêng của #1748.

### Q7 và M1

Việc chọn bảng ca hữu hạn phù hợp với hướng chủ kho đã giao. Đột biến ngoài bảng chưa có phản chứng sai hành vi có thể ghi riêng như quan sát.

F05 nằm ở phạm vi loại trừ rộng hơn quyền quyết định đó. Một vi phạm thực chứng của đặc tả hoặc bất biến review vẫn phải được ghi finding và quét theo lớp. Mọi P3 thực sự mở vẫn cần đóng có bằng chứng hoặc chủ kho miễn neo đúng SHA trước merge.

## 8. Bảng lớp

Nguồn chung của lượt này là đặc tả r1 tại `b3c7cc1e2eedb9f20cc949209688c3146dd97702`. Bằng chứng đối chiếu gồm H3 `1c43b0b`, verdict `39d2de0`, hai verdict đặc tả `-4` và các phép đo độc lập nêu trên.

| class_slug | finding_ids | Trạng thái | Mức cao nhất còn mở | Lần tính | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `spec-ref-acceptance-coverage` | F01, F03, F07 | mo | P2 | **3** | Đồng bộ bảng với đầu vào, phạm vi so và vị trí đột biến nguồn. Đối chiếu lại 80 hàng N2 và toàn bộ 155 ID DB, có phân biệt B09/B32. |
| `acceptance-observation` | F02, F04 | mo | P2 | **3** | Chuẩn hóa luật assertion và mọi mốc phụ thuộc vào thay đổi regex. Chạy lại đối chứng ngoại lệ, HT, G, hai ca mốc và bốn đột biến `r1187` liên quan. |
| `review-scope-invariant` | F05 | mo | P2 | 1 | Giữ bảng hữu hạn, bảo toàn quyền báo vi phạm thực chứng và nghĩa vụ INV-12, M1, M2. Kiểm lại toàn bộ Q7 với Q1–Q6 và N1–N7. |
| `baseline-population-evidence` | F06 | mo | P3 | **3** | Sửa số đếm theo đúng khoảng Git, ghi lệnh và đối chiếu lại toàn bộ lời khai nền. |
| `spec-owner-escalation` | F08 | mo | P3 | 1 | Rà tất cả câu hỏi, báo, chờ chủ kho theo L7 và ADR-0067. Mỗi điểm thực sự cần chủ kho phải có mã E và căn cứ. |

**Tổng cộng 8 finding, 5 lớp mở.** Hai lớp `spec-ref-acceptance-coverage` và `acceptance-observation` đều có hai lần kế thừa cộng một lần xuất hiện tại lượt đặc tả này, thành lần tính thứ 3. `baseline-population-evidence` cũng đạt lần tính thứ 3. Theo ADR-0069 Q4.2, cần mục sổ `xet_lai_cach_lam` mới neo đúng lượt cho các lớp đạt ngưỡng trước khi tiếp tục vá. Chưa chạm lần thứ năm. Chưa có chuyển tiếp cùng loại để tính hội tụ của packet mới.

## 9. Phần chưa đo được

- Trạng thái CI lịch sử tại chính thời điểm 06:20Z của hai nền trong mục 7.
- Kết quả Windows, thời gian chạy HT và bảy CLI mới trên ứng viên thật.
- Numstat cuối cùng, toàn bộ N6 và 150 phép đo bắt buộc N3 trên SHA ứng viên chưa tồn tại.
- Số packet thực tế bị workflow chặn do `spec_ref`.

Không dùng những phần chưa đo này làm bằng chứng đóng lớp. Năm P2 còn mở đủ để chặn approve lượt này.

KET_LUAN: request_changes