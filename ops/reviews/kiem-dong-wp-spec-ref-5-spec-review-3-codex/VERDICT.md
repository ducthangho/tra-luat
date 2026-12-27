# VERDICT — Review đặc tả lượt 3 · Issue #1985

**Đề nghị `request_changes`.** Còn 1 finding P2 và 1 finding P3, thuộc cùng một lớp. Không có P0 hoặc P1. Lớp `acceptance-observation` đạt lần tính thứ năm, kích hoạt dừng cứng theo ADR-0069 Q4.3.

## 1. Đối tượng và phạm vi

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `kiem-dong-wp-spec-ref-5` |
| Revision | 3 |
| Review class | `sensitive` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-5-r3.md` |
| Commit | `2236ee16e3ec6a00b3275263550131f1d7cc08d8` |
| Tree | `642be4e9da7b407885e111383fc57566a4e1d0c5` |
| Blob | `3a1e7c8db38236e69a770acc3e943d15ba1045fd` |
| SHA-256 | `027e8532774b790e16249d389683a01bf3f94948b683da11a7e6bc6f13703ecd` |
| `continuation_base` | `2278d5f22ea790f456366485956441d1ad76b5ce` |

Đã kiểm HEAD, blob và SHA-256 trước khi đọc. Đã đối chiếu hai diff r2→r3, verdict và bản ghi lớp các lượt trước, nguồn `-4`, bundle H3, các ADR và protocol liên quan.

Đây là review đặc tả. Các bản dựng và phép làm méo nằm trong `scratch/`. Không sửa `clone/`, không push, không gọi API ghi.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `0b74599673f125522a65f7c82fe2e74cbd6a130d`, SHA-256 đặc tả `424235b7ece24cc6e72181f87c5f2e31eac1786530b920fc2aea971cf029513f`.

| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F09 | `acceptance-observation` | **VÁ HỜ** | Cả 14 bản làm méo có sẵn đều bị bác. Tuy nhiên, đổi riêng mã bước thành `BAD` ở từng hàng mới của I vẫn cho rc 0, `KHỚP`. Chèn cột thừa chứa mã bước trái nghĩa vào `nhan` cũng xanh. Thay tiêu đề N2 bằng hàng `nhan` sai bước vẫn xanh. |
| F10 | `spec-ref-acceptance-coverage` | **ĐÃ VÁ THẬT** | Dòng 234 và 281 xác định hàng H3 bằng dấu `(mới)`. Đối chiếu nguồn được N2 có 76 cũ + 4 mới, I có 12 cũ + 3 mới, N1 có 18 cũ + 7 mới. Dựng thử các hàng bổ sung đều đạt. |
| F11 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Q7.2 dòng 117–119 phân biệt đúng 147 hàng hành vi, ba đối chứng chấm và năm hàng trung tính. Bản thử Q8 cho X08 `GIET`, Y15–Y17 đều `TIN_DUNG_GIA`. Khớp N3. |
| F12 | `acceptance-observation` | **ĐÃ VÁ THẬT** | HT có bốn đối chứng riêng tại dòng 333–340. Trên bản thử, cả bốn đều làm `sr1985_cham_ha_tang` đỏ bằng `ChotSr1985` của chính nó, nêu đúng hàng yêu cầu. Dòng 530–531 đã tách HT khỏi DB. |

### Mục sổ xét lại cách làm

Đọc được [issuecomment-8114238683](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114238683).

- Revision, SHA và băm đặc tả r2 khớp.
- Hai phép đo mang đúng slug, `loai=dac_ta luot=2`.
- `created_at = updated_at = 2026-12-27T06:51:39Z`, sau `luc` của `dac_ta-2.json` là `06:49:30Z`.
- Không thấy comment có dòng đầu `bac:` trong kết quả truy xuất.

Mục sổ đã nhận diện đúng nguyên nhân kiểm dữ liệu sau chuẩn hóa. Phản chứng F09 cho thấy cách làm mới vẫn chưa kiểm đầy đủ cấu trúc và miền giá trị trước khi kết luận.

## 3. Findings lượt 3

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| F09 | `acceptance-observation` | **P2** | Đặc tả 568–580, script 81–98, 115–129 | §5c khai bác mã bước ngoài tập, dòng không phân tích được và thiếu tiêu đề. Script chỉ áp `TAP_MA` cho N2. Ba hàng mới của I nhận mã `BAD` mà vẫn xanh. Parser còn nuốt cột thừa bằng `(.+)`, bỏ qua nội dung `dong[0]` và không kiểm số cột của vạch. Phép kiểm có thể chấp nhận bảng mang nghĩa nghiệm thu trái nhau. Cần kiểm cấu trúc từng bảng, tiêu đề, số cột và miền mã bước chung trước khi chuẩn hóa. Thêm các phản chứng bên dưới vào tự kiểm. |
| F13 | `acceptance-observation` | **P3** | Đặc tả 39–40, 187–192, 465 | Lời khai D12 sống dưới phép so tập không đúng với đột biến tại dòng H3 4436. Lặp `thieu.append` làm dòng kết luận đổi từ `thiếu D4` thành `thiếu D4; D4`. Hai tập dòng vẫn khác nhau. Giữ tiêu chí so danh sách, sửa lời khai và dùng đối chứng chỉ lặp dòng khi in hoặc đảo thứ tự hai dòng mà giữ nguyên dòng tổng kết để chứng minh phần phân biệt của phép so mới. |

F09 vẫn ở P2 vì ảnh hưởng trực tiếp đến bằng chứng được dùng để đóng lớp lặp. F13 ở P3 vì tiêu chí N1 hiện tại đúng, sai lệch nằm trong giải thích về khả năng phân biệt của phép đo.

## 4. Kiểm script đối chiếu §5c

SHA-256 script đo được là `35b208751c5fa028f9b02cff11b3b69ed73fc1c8bf1d627ecd2ffd5778d1e348`, khớp dòng 610.

### Bản gốc

Chạy từ `clone/`:

```text
python3 ops/specs/kiem-dong-wp-spec-ref-5/doi_chieu_bang.py ops/specs/kiem-dong-wp-spec-ref-5-r3.md
```

```text
N2: H3 76 · đặc tả 80 · mới 4 · lệch 0
I: H3 12 · đặc tả 15 · mới 3 · lệch 0
N1: H3 18 · đặc tả 25 · mới 7 · lệch 0
DB: verdict 155 · đặc tả 155 · ID riêng 155 · lệch 0
TỔNG: KHỚP
```

| Chế độ | rc | Kết quả |
|---|---:|---|
| Đối chiếu thông thường | 0 | KHỚP |
| `--tu-kiem` | 0 | Gốc khớp, 14/14 bản làm méo lệch |
| `--dung-db` | 0 | Diff rỗng với dòng 355–511 |

### Đối chứng bổ sung độc lập

Mỗi phép sửa trên một bản sao trong `scratch/`.

| Phép làm méo | rc | Kết quả |
|---|---:|---|
| Dòng 291, `loai_1_dung`, đổi `5t:1` thành `BAD` | 0 | KHỚP sai |
| Dòng 294, `ls_1_dung`, đổi `5l:1` thành `BAD` | 0 | KHỚP sai |
| Dòng 299, `blob_1_khop`, đổi `5b:1` thành `BAD` | 0 | KHỚP sai |
| Dòng 241, thêm ô `3` trước ô `nhận` của `nhan` | 0 | KHỚP sai |
| Dòng 289, thêm ô `3` trước ô `nhận` của `loai_khong_xd` | 0 | KHỚP sai |
| Dòng 198, thêm ô rc `12` trước rc `0` | 0 | KHỚP sai |
| Dòng 237, thay tiêu đề N2 bằng hàng `nhan` bước `3` | 0 | KHỚP sai |
| Dòng 284, thay tiêu đề I bằng dòng rác | 0 | KHỚP sai |
| Đổi mã bước của `loai_128` thành mã lạ | 1 | LỆCH đúng |
| Đổi mã bước của `nhan` thành `BAD` | 1 | LỆCH đúng |
| Đổi ID A02 thành A01 | 1 | LỆCH đúng |

Chạy tiếp `--tu-kiem` trên bản sao có `loai_1_dung` mang mã `BAD` vẫn được `TỰ KIỂM: ĐẠT`, rc 0.

### Nguyên nhân chung

- Dòng 83 chỉ xét vạch ở `dong[1]`. Dòng đầu được bỏ qua mà không xác nhận đó là tiêu đề.
- Dòng 120, 125 và 128 dùng nhóm khớp có thể chứa dấu phân cách cột. Một ô thừa có thể bị nhập vào ô trước.
- Dòng 122–123 kiểm miền mã bước riêng cho N2. Dòng 125–127 chuyển thẳng I sang so với nguồn H3. Hàng mới của I không có mã bước nguồn để đối chiếu.
- Dòng 161 xóa mọi hàng bắt đầu bằng `path_vang` theo tiền tố, trong khi §5c khai mỗi mốc làm méo phải khớp đúng một chỗ.

Không tính nội dung văn bản tự do của cột đầu vào thành finding. Các phản chứng trên thuộc chính những thuộc tính §5c khai đã kiểm.

## 5. Phép đo nền, Q5 và Q6

Môi trường Linux, Git 2.43.0, Python 3.13.18, Ruff 0.17.8.

### Nền Git

| Phép đo | Kết quả |
|---|---|
| `origin/master` cục bộ | `e287652d1c4f75a5b5bb40cefb6ddf544819c679` |
| `9bf300c..2278d5f` | 22 commit, 68 tệp thêm dưới `ops/` |
| `2278d5f..e287652` | 13 commit |
| `packet_loop.py` trên ba mốc | `5ac5cfdbb0ec13667bde08741a2d8f522d08ad73` |
| `packet_loop_test.py` trên ba mốc | `9865ca5eaa9917f6223a9d648bd85ca4de9a9772` |
| Bộ thu trên ba mốc và `208b803` | `38e8fe04735b4d03a7ede7bdee63bb26f1ea89e8` |
| SHA-256 đặc tả `-4` r2 | `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` |
| Blob verdict mã lượt 3 | `58e4d3289096ff31b55daf91e7bdbcde3350ee91` |
| SHA-256 verdict mã lượt 3 | `c23aeb203e72797666f3fb292bc0c31880f17dcd20bbabba37ec5304f1cf0a7a` |

### Dựng lại H3

`git bundle verify` rc 0, đúng tiền đề `5ffa0ac99a422550e68fe8f741a25913b918bb5d`.

Ba commit nhập được:

```text
16771de3aa0cc7fce72bf54e229d0a98b8db7f94
6b586aa169e96dfdcc5c8af93111ebac1f991da3
1c43b0b0223992cee2753667ef19204732d37815
```

Cherry-pick lên `2278d5f` trong kho tạm hoàn tất, không xung đột nội dung. Đã tắt ký commit trong kho tạm vì dịch vụ ký không truy cập được trong sandbox.

Hai khoảng thay đổi H3 và bản dựng cho cùng `git patch-id --stable`:

```text
3932cd8b0fe79d22126d018e5418bfad6869eb4f
```

Numstat đúng `+38/−0` và `+313/−0`. Tổng +351.

### Q5 và N7

Trên bản cherry-pick chưa sửa, 21/21 ca `sr1985_*` đạt. Ca kiểm mốc đỏ do hai mốc regex khớp hai vị trí.

Đã dựng thử cả hai phương án hằng regex, neo lại các mốc thích hợp và áp từng đột biến trên bản sao.

| Mốc | Hai nhóm | Một nhóm |
|---|---|---|
| `r1187_ref_abbreviated` | 1 vị trí, GIET | 1 vị trí, GIET |
| `r1187_ref_uppercase` | 1 vị trí, GIET | 1 vị trí, GIET |
| `r1187_ref_tags` | 1 vị trí, GIET | 1 vị trí, GIET |
| `r1187_fallback_metadata` | 1 vị trí, GIET | Giữ mốc cũ, GIET |
| `moc_dot_bien_phai_khop_DUNG_MOT_CHO` | Đạt | Đạt |
| `moc_kiem_TU_NO_co_rang` | Đạt | Đạt |

Bản hai nhóm có đúng một tham chiếu hằng trong mỗi thân hàm theo AST. Chép lại literal vào helper làm ca kiểm mốc đỏ.

Các phép đo này xác nhận tính khả thi của Q5 và N7. Chưa chạy lại toàn bộ 245 ca trên cả hai phương án.

## 6. Q8, HT và luật giết N3

Đã dựng nhánh thử `ChotSr1985` theo khuôn `ChotB4`, kiểm đúng kiểu, đúng tên ca và `_co_sap_do`. Dùng `chay_suite` và `_phan_loai_giet` của bản dựng, thêm kiểm miền rc của G và chuyển ngoại lệ helper thành assertion có tên hàng.

### Ba hàng HT mới

| Hàng | N2 | I | G | `sr1985_n1_dung` |
|---|---|---|---|---|
| `ht_assert_thuong` | TIN_DUNG_GIA | TIN_DUNG_GIA | TIN_DUNG_GIA | TIN_DUNG_GIA |
| `ht_chot_ca_khac` | TIN_DUNG_GIA | TIN_DUNG_GIA | TIN_DUNG_GIA | TIN_DUNG_GIA |
| `ht_chot_tu_sap` | TIN_DUNG_GIA | TIN_DUNG_GIA | TIN_DUNG_GIA | TIN_DUNG_GIA |

Kết quả đúng 12/12 phép phân loại.

### Bốn đối chứng HT

| Đối chứng | Hàng làm HT đỏ thực tế | ID có tín dụng sai | Kết quả HT |
|---|---|---|---|
| HT-D1 | `ht_assert_thuong`, `ht_chot_ca_khac` | N2, I | GIET |
| HT-D2 | `ht_chot_ca_khac` | N2, I | GIET |
| HT-D3 | `ht_chot_tu_sap` | N2, I | GIET |
| HT-D4 | `ht_g_os` | N2 | GIET |

Mỗi đối chứng đều tạo `ChotSr1985` mang tên `sr1985_cham_ha_tang`, có chi tiết nhận diện hàng sai. Bản thử không áp đối chứng đạt HT.

G và N1 đã chuyển các lỗi dựng fixture thành `CliSapDo` trước khi tới nhánh phân loại. Vì vậy ba đối chứng đầu đổi màu nhờ N2 và I. Đây là điều cần bảo toàn khi thi công để HT thực sự đo được nhánh Q8.

### Tín hiệu DB

| ID | Kết quả đo | Chi tiết |
|---|---|---|
| A01 | GIET | `vang_khoa`, `KeyError` |
| A06 | GIET | `vang_khoa_co_req`, `KeyError` |
| H01 | GIET | `b1_so`, `TypeError` |
| P01 | GIET | `b2_so`, `AttributeError` |
| R01 | GIET | `b3_null`, `TypeError` |
| Y20 | GIET | `b3_null`, `TypeError` |
| X08 | GIET | `d1_hong`, đòi `(12,0)`, được `(12,1)` |
| Y15 | TIN_DUNG_GIA | `SystemExit(2)` |
| Y16 | TIN_DUNG_GIA | `return 1` |
| Y17 | TIN_DUNG_GIA | `RuntimeError` chuyển thành `CliSapDo` |

Không thấy Q8 làm mất tín hiệu của mười đột biến được yêu cầu kiểm. Sáu ngoại lệ helper có tên hàng và loại ngoại lệ. X08 phân biệt được hành vi gọi thừa với ba kết cục CLI không hợp lệ.

## 7. Quét toàn bộ tiêu chí nghiệm thu

### N1, N2, I và G

| Bảng | H3 | R3 | Kết quả |
|---|---:|---:|---|
| N1 | 18 | 25 | 18 ca cũ đạt, 7 ca bổ sung chạy đạt |
| N2 | 76 | 80 | Ma trận mở rộng 80 hàng đạt |
| I | 12 | 15 | Ma trận mở rộng 15 hàng đạt |
| G | 2 | 2 | Phân biệt đúng X08 với Y15–Y17 |
| HT | 0 | 11 | Đã đo riêng ba hàng mới và bốn đối chứng |

Đã quét các hàng ghép tên, mã bước, trường lease, đường dẫn và OID, required, thứ tự bước, các trường hợp miễn, lỗi kép D4 và hai hàng vắng khóa. Không thấy sai lệch mới của dữ liệu bảng hiện tại so với nguồn.

**Đối chứng D12.** Trên bản dựng, nhân đôi đúng lệnh thêm lỗi D4 của helper cho ca `1554`. Danh sách mong đợi có hai dòng, danh sách thực tế có ba dòng. Dòng cuối đổi từ `CHƯA ĐÓNG ĐƯỢC WP: thiếu D4` thành `CHƯA ĐÓNG ĐƯỢC WP: thiếu D4; D4`.

Vì vậy phép so tập cũng phát hiện biến thể này. Tiêu chí danh sách của r3 vẫn cần thiết để kiểm thứ tự và số lần nói chung. Sai lệch về bằng chứng được ghi ở F13.

### N3 và DB

Đối chiếu nguồn xác nhận phân hoạch sau.

| Nhóm | Số hàng |
|---|---:|
| A | 6 |
| H | 8 |
| P | 14 |
| R | 22 |
| Q | 7 |
| B | 36 |
| O | 4 |
| D | 17 |
| X | 16 |
| Y | 20 |
| C | 5 |
| **Tổng** | **155** |

Có 147 hàng hành vi, ba đối chứng chấm, năm hàng trung tính. Mười hàng mới gắn đúng Y01–Y03, Y05–Y06, Y08–Y12.

Hai nghĩa vụ N3 được tách rõ. `full_mutant_audit` theo M9/K7 vẫn bắt buộc với write set này. Việc `packet_loop_test.py` thuộc `DA_NOI` không thay nghĩa vụ reviewer chạy bảng DB.

Chưa chạy toàn bộ 150 biến thể trên mã ứng viên vì lượt này chưa có SHA mã ứng viên.

### N4 — Ruff

Chạy `python3 -m ruff check --no-cache --select F --output-format json` trên hai tệp write set, Ruff 0.17.8.

| Phép đo | `2278d5f` | Cherry-pick H3 |
|---|---:|---:|
| rc | 1 | 1 |
| F841 | 3 | 3 |
| F401 | 8 | 8 |
| F541 | 2 | 2 |
| F811 | 3 | 3 |
| Tổng | 16 | 16 |

Đa tập `(code, filename, message)` thêm 0, mất 0 sau khi quy đường dẫn về tên tệp tương ứng.

Bare Ruff lint vẫn đỏ với nợ nền. Không phát hiện delta theo N4. Chưa đo contract cài đặt và probe Ruff của workflow.

### N5 — Windows

**Chốt `required` theo ADR-0060 M3, đúng thứ tự.**

1. Không thuộc làn lưu trữ M8. Đối tượng có đặc tả và script Python.
2. Khớp `required` do dòng 13 khai `windows: required`. Write set thi công cũng chạm `.claude/dev/**`.
3. Dừng tại bước 2, không áp bước miễn theo đường dẫn hoặc hậu tố Markdown.

N5 giữ M3(a)–(c) và M4. Chưa chạy Windows trên máy chủ kho. Không xác nhận Windows xanh trong lượt review đặc tả này.

### N6 — Suite

Đo trực tiếp sổ ca H3 sau cherry-pick được 2.071 ID riêng. Qua bộ lọc `main()` trên Linux còn 2.070 ID, loại đúng `wp1174_windows_claim_rejected`.

`packet_loop_test_manh.py` có hai ca `CA_DAI`:

- `wp1303_target_human_chain`
- `wp1303_target_supported_pairs`

Cách tách 16 mảnh cộng hai ca dài phù hợp với bộ chạy hiện hành. Chưa chạy toàn suite hai vế. Đây là nghĩa vụ trước review mã.

## 8. Lịch sử lớp, dòng khai, write set và thẩm quyền

### Lịch sử §5b

Đã đối chiếu `verdict_lop` mã 1–3 tại `39d2de0`, hai verdict đặc tả của `-4`, lịch sử `-5` và các trường `findings` của `dac_ta-1.json`, `dac_ta-2.json`.

| class_slug | Kế thừa tại `-5` | Sau lượt 1 | Sau lượt 2 | Sau lượt 3 |
|---|---:|---:|---:|---:|
| `spec-ref-acceptance-coverage` | 2 | 3 | 4 | 4 |
| `acceptance-observation` | 2 | 3 | 4 | **5** |
| `baseline-population-evidence` | 2 | 3 | 3 | 3 |
| `review-scope-invariant` | 0 | 1 | 1 | 1 |
| `spec-owner-escalation` | 0 | 1 | 1 | 1 |

Ở `-4`, hai lớp đầu có finding ở cả ba lượt mã. `ruff-baseline-drift` chỉ có finding ở mã lượt 1. `adr0069-inheritance-count` chỉ có finding ở đặc tả lượt 1. Không tính lại các dòng đối chiếu finding đã đóng thành lần xuất hiện mới.

Số đếm §5b của r3 đúng tại thời điểm trước verdict này.

### Dòng khai

Đối với ADR-0053, ADR-0055 và ADR-0060, đã kiểm các OID khai đầu tệp:

- Đường dẫn ADR tồn tại tại commit khai.
- Đường dẫn chưa tồn tại tại cha thứ nhất.
- OID thuộc lịch sử first-parent của `origin/master` cục bộ.
- Clone không shallow.

Dòng `tran_dung_som: ADR-0069` có mặt. Không fetch lại `origin/master` vì phạm vi chỉ đọc trên clone được giao. Kết quả kiểm lịch sử là trên ref cục bộ hiện có.

### Write set và ước lượng

Hai đường dẫn thi công phù hợp với các quyết định Q1–Q8.

| Thành phần | Dòng thêm |
|---|---:|
| Cherry-pick H3 | 351 |
| Phần Q5 theo ước lượng đặc tả | 8 |
| Phần còn lại dự kiến | 55–90 |
| Tổng dự kiến | 414–449 |
| Khoảng dư tới trần 450 | 1–36 |

Phép cộng đúng. Biên trên chỉ còn một dòng dự phòng. Chưa có bản thi công hoàn chỉnh để xác nhận số dòng thực tế. Không suy từ các bản thử rời rằng ứng viên chắc chắn nằm trong trần.

Quét L1–L7 cho thấy các vấn đề về thước đo tập trung ở F09 và F13. Mục 6b dẫn đúng hàng duyệt băm đặc tả của ADR-0067. Nâng trần kích thước và mở rộng write set đã gắn E2. Các điểm dừng của ADR-0069 không tự sinh câu hỏi chủ kho.

## 9. Bảng lớp

Nguồn lượt trước là `0b74599`, nguồn lượt này là `2236ee1`.

| class_slug | finding_ids | trang_thai | muc_cao_nhat_con_mo | Lần tính | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `acceptance-observation` | F09, F13 | `mo` | P2 | **5** | Kiểm cấu trúc và miền giá trị trước chuẩn hóa. Mỗi lời khai về khả năng phân biệt phải có đối chứng chạy được, đo cả kết quả trước và sau. Chạy lại các bản méo của §4, kiểm D12 và đối chứng thực sự phân biệt danh sách với tập, giữ tín hiệu Q8/HT/N3. |
| `spec-ref-acceptance-coverage` | `[]` | `dong` | `null` | 4 | Đã xác minh F10 bằng tập tên, dấu mới, mã bước và chạy các hàng bổ sung trên bản dựng. Không còn biểu hiện cùng gốc trong phạm vi bảng đã kiểm. |

**Tổng cộng 2 finding mở, 1 lớp mở, 1 lớp đóng.** Không có lớp mới hoặc lớp tái mở.

### Hội tụ và điều kiện dừng

| Chuyển tiếp | Lớp mở trước | Lớp đóng thật | Tỷ lệ |
|---|---:|---:|---:|
| Đặc tả 1 → 2 | 5 | 3 | 60% |
| Đặc tả 2 → 3 | 2 | 1 | 50% |

Chưa kích hoạt điều kiện hai chuyển tiếp liên tiếp dưới 50%.

Tuy nhiên, `acceptance-observation` đã có hai lần kế thừa cộng ba lần xuất hiện thực tại packet này. **Lần tính thứ năm kích hoạt dừng cứng độc lập theo ADR-0069 Q4.3.**

Theo Q3.2, packet hiện tại phải dừng, không review mới, không merge. Phần việc còn lại chuyển sang packet kế nhiệm có ID và đặc tả mới. Không ghi thêm mục sổ xét lại cách làm để tiếp tục vá packet hiện tại.

## 10. Giới hạn bằng chứng

- Chưa có mã ứng viên hoàn chỉnh để kiểm toàn bộ 150 biến thể, suite hai vế, Windows và numstat cuối cùng.
- Chưa xác minh độc lập run CI master `52067976720`.
- Các phép đo Q5, Q8 và HT là bản dựng thử trong `scratch/`, dùng để kiểm tính khả thi của đặc tả.
- Sandbox thực tế là `workspace-write`. Đầu và cuối lượt, `git status --porcelain --ignored` rỗng. Cuối lượt HEAD, blob và SHA-256 đặc tả vẫn khớp, diff và index sạch. Không có snapshot nội dung đầy đủ của mọi hiện vật ignored ở cả hai mốc để chứng minh lịch sử chưa từng ghi rồi hoàn nguyên.

F09 còn mở ở P2, đủ chặn approve theo ADR-0060 M1. F13 cần xử lý theo cùng lịch sử lớp.

KET_LUAN: request_changes