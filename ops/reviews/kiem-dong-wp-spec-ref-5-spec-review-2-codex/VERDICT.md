# VERDICT — Review đặc tả lượt 2 · Issue #1985

**Đề nghị `request_changes`.** Có 1 finding P2 và 3 finding P3, thuộc hai lớp còn mở. Không có P0 hoặc P1. Cả tám finding của lượt trước đã được xử lý về nội dung cụ thể. Phép kiểm bảng mới vẫn cho kết quả xanh giả trên các bản sao có dữ liệu mâu thuẫn.

## 1. Đối tượng và phạm vi

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `kiem-dong-wp-spec-ref-5` |
| Revision | 2 |
| Review class | `sensitive` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-5-r2.md` |
| Commit | `0b74599673f125522a65f7c82fe2e74cbd6a130d` |
| Tree | `43f89b5daf5f332771342bb7228f30c0f6029934` |
| Blob | `8c584958aedf2dfe0bbf505e8797b8e573d2a77c` |
| SHA-256 | `424235b7ece24cc6e72181f87c5f2e31eac1786530b920fc2aea971cf029513f` |
| `continuation_base` | `2278d5f22ea790f456366485956441d1ad76b5ce` |

Đã kiểm HEAD, blob và SHA-256 trước khi đọc. Bản cục bộ khớp nguồn Git được chỉ định. Đã đối chiếu diff r1→r2, verdict và `dac_ta-1.json` của lượt trước, đặc tả và lịch sử review của `-4`, bundle H3, các ADR và protocol liên quan.

Đây là review đặc tả. Các thay đổi thử nghiệm chỉ nằm trong `scratch/`. Không sửa `clone/`, không push, không gọi API ghi. Cuối lượt, HEAD và SHA-256 đặc tả vẫn khớp, `git status --porcelain --ignored` rỗng. Sandbox thực tế là `workspace-write`. Không có snapshot đầy đủ nội dung mọi hiện vật ignored từ đầu lượt để chứng minh mạnh hơn về lịch sử ghi.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `b3c7cc1e2eedb9f20cc949209688c3146dd97702`, SHA-256 đặc tả `2f8cf15e326abcab8232ce99ce526518953aedbf1367a2f3cbf003087ae6616a`.

| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `spec-ref-acceptance-coverage` | **ĐÃ VÁ THẬT** | Dòng 155–159 giới hạn phép so bộ thu cho hàng có khóa. Hai hàng vắng khóa đều cho helper `(None, 0, 0)`, bộ thu `KhongDoDuoc` sau 3 lệnh. So trực tiếp argv trên 74 hàng H3 còn lại không thấy lệch. |
| F02 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Dòng 160–162, 313–315 và 482–488 thống nhất luật tên hàng. Đột biến A01 trên bản dựng tái hiện `AssertionError: _kiem_spec_ref ném KeyError: 'spec_ref'`, thiếu tên hàng như lượt trước. R2 hiện đòi tên hàng và loại ngoại lệ, đồng thời cho phép hàng khác cùng bảng nếu có sai lệch thật. |
| F03 | `spec-ref-acceptance-coverage` | **ĐÃ VÁ THẬT** | Đối chiếu 155 hàng DB với verdict nguồn, năm cột nguồn khớp nguyên văn. `--dung-db` cho bảng trùng toàn bộ bảng r2. B09 ghi 4387, B32 ghi 4384. Các escape đã khớp nguồn. Điểm mù mới của script ghi ở F09. |
| F04 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Dựng H3 trên `2278d5f`, dùng hằng hai nhóm và `blob(m[2])`. Cả bốn mốc mới khớp đúng một vị trí, bốn ca đích đều `GIET` bằng assertion. Hai ca tự kiểm mốc đạt trên bản dựng. |
| F05 | `review-scope-invariant` | **ĐÃ VÁ THẬT** | Dòng 102–116 mở phạm vi phản chứng tới Q1–Q6, N1–N7, protocol, ADR, sai lệch bằng chứng, write set và trần. Kiểm lại trường hợp `_spec_merge` bị đổi hành vi ngoài các ca cũ, nay thuộc Q7.3. Nghĩa vụ xử lý P3 của M1 được giữ. |
| F06 | `baseline-population-evidence` | **ĐÃ VÁ THẬT** | `git rev-list --count 9bf300c..2278d5f` trả 22. Diff có 68 tệp thêm dưới `ops/`. Khoảng `2278d5f..e287652` có 13 commit. Ba blob được nêu trùng trên cả ba mốc. |
| F07 | `spec-ref-acceptance-coverage` | **ĐÃ VÁ THẬT** | Dòng 247 ghi đủ hash CRLF. Đo `b5_hoa_thuong` được hash `2861875579b463c56f6a8beee29e013dbd859227ec5c3640b8574ab9354b0d6e`, bước `5l:0`, 3 lệnh, 0 băm. Khớp H3 dòng 21416. |
| F08 | `spec-owner-escalation` | **ĐÃ VÁ THẬT** | Mục 6b bỏ điểm chờ chủ kho và viện dẫn đúng hàng *Duyệt băm đặc tả* của ADR-0067. Quét các điểm dừng còn lại thấy nâng trần kích thước và mở rộng write set có E2. Bốn trục ADR-0069 đi theo Q3. |

### Mục sổ xét lại cách làm

Đọc được [issuecomment-8113968949](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8113968949). Mục sổ neo đúng revision 1, SHA và băm r1, có ba phép đo mang đúng slug và `loai=dac_ta luot=1`.

`created_at = updated_at = 2026-12-27T06:35:19Z`, sau `luc` của `dac_ta-1.json` là `06:33:38Z`. Có [đính chính thời gian](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8113971773) cho trường `luc` ghi nhầm `06:45:00Z`. Không thấy comment có dòng đầu `bac:`. Theo ADR-0069 Q6, thời điểm dùng để kiểm khoảng neo là `created_at`.

Cách làm khai trong mục sổ đã được thực hiện một phần. Script dựng DB, đối chiếu tên và mã bước của các bảng còn lại. Phản chứng F09 cho thấy mức bảo đảm thực tế thấp hơn lời khai ở §5c.

## 3. Findings lượt 2

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| F09 | `acceptance-observation` | **P2** | Đặc tả 530–538, `doi_chieu_bang.py` 61–88, 97–105 | Script bỏ qua hàng trùng, hàng không khớp parser và dấu `(mới)`. Chèn một hàng `nhan` đòi bước `3` ngay trước hàng `nhan` nhận, script vẫn báo `KHỚP`. Tương tự với hai hàng `ls_hai` trái mã bước. Chèn thêm A01 có một khoảng trắng trước dấu phân cách đầu dòng vẫn báo 155 ID riêng và `KHỚP`. Xóa dấu `(mới)` ở N1, N2 hoặc I cũng xanh. Cần kiểm từng hàng trước khi chuyển thành dict/set, bác dòng không phân tích được, kiểm ID duy nhất và đối chiếu tập đánh dấu mới thực tế. Bổ sung các phản chứng này vào phép tự kiểm. |
| F10 | `spec-ref-acceptance-coverage` | P3 | 211–212, 225–250, 258–276 | Lời khai “76 hàng đầu” của N2 và “12 hàng đầu” của I sai theo thứ tự bảng. `nhan_rong` nằm ở vị trí 10 của N2, `loai_1_dung` ở vị trí 6 của I. Các hàng mới còn lại cũng xen giữa hàng cũ. Tổng và tập tên đúng. Đề nghị ghi “76 hàng không đánh dấu mới” và “12 hàng không đánh dấu mới”, hoặc sắp lại đúng thứ tự đã khai. |
| F11 | `acceptance-observation` | P3 | 106, 314–316, 467–474, 480–488 | Q7.2 dùng điều kiện chung “một đột biến của bảng DB không bị giết”, trong khi N3 yêu cầu Y15–Y17 đạt bằng `TIN_DUNG_GIA` và C01–C05 không chấm. Bản dựng có kiểm miền rc cho Y15–Y17 đúng `TIN_DUNG_GIA`, nên cả ba đều đạt dù không bị giết. Đề nghị Q7.2 dẫn tới “không đạt kết quả bắt buộc theo N3”, nêu rõ phạm vi 147 hành vi và 3 đối chứng chấm. |
| F12 | `acceptance-observation` | P3 | 288–306, 493–494 | Dòng 493 khai chính DB làm HT đổi màu. Quét 155 hàng cho thấy không hàng nào lấy HT làm ca giết hoặc trực tiếp tiêm lỗi fixture của HT. Tự tiêm `UnicodeDecodeError` và lỗi `mkdtemp` tái hiện bốn lần `GIET` sai ở N2/I. Đề nghị ghi riêng đối chứng làm HT đỏ, chẳng hạn bỏ ranh giới chuyển lỗi dựng fixture thành `CliSapDo`, rồi đo `sr1985_cham_ha_tang` đỏ đúng hàng. |

F09 ảnh hưởng trực tiếp tới bằng chứng dùng để đóng các lớp lặp. Các bảng hiện tại đối chiếu được với nguồn, nhưng cùng phép kiểm vẫn chấp nhận bản sao chứa hai nghĩa vụ nghiệm thu trái nhau. Đây là căn cứ xếp P2 theo L3, L6 và §8.3.

## 4. Kiểm script §5c

SHA-256 của script là `d4650e56c1752c35b6a73239a17abc41cf196e15b8a972b955e26d08c2755d0d`, khớp lời khai.

Chạy từ `clone/`:

```text
python3 ops/specs/kiem-dong-wp-spec-ref-5/doi_chieu_bang.py ops/specs/kiem-dong-wp-spec-ref-5-r2.md
```

```text
N2: H3 76 · đặc tả 80 · mới 4 · lệch 0
I: H3 12 · đặc tả 15 · mới 3 · lệch 0
N1: H3 18 · đặc tả 25 · mới 7 · lệch 0
DB: verdict 155 · đặc tả 155 · ID riêng 155 · lệch nguyên văn 0
TỔNG: KHỚP
```

rc 0. So riêng kết quả `--dung-db` với dòng 318–474 của đặc tả, diff rỗng.

### Đối chứng trên bản sao trong `scratch/`

| Phép làm lệch | rc | Kết quả |
|---|---:|---|
| Đổi `b3_lock` từ `3g` thành `3` | 1 | LỆCH |
| Đổi B32 từ 4384 thành 4387 | 1 | LỆCH |
| Xóa `path_vang` | 1 | LỆCH |
| Đổi `ls_hai` từ `5l:0` thành `5l:1` | 1 | LỆCH |
| Xóa `(mới)` của `nhan_rong` | 0 | KHỚP sai |
| Xóa `(mới)` của `loai_1_dung` | 0 | KHỚP sai |
| Xóa `(mới)` của `path_vang` | 0 | KHỚP sai |
| Chèn `nhan` sai bước trước bản đúng | 0 | KHỚP sai |
| Chèn `ls_hai` sai bước trước bản đúng | 0 | KHỚP sai |
| Chèn A01 trùng có khoảng trắng đầu dòng | 0 | KHỚP sai |
| Chèn A01 trùng đúng định dạng parser | 1 | LỆCH |

Bốn phản chứng được tác giả khai đều tái hiện được. Nguyên nhân của các kết quả xanh giả là phép gán đè vào dict, loại trùng bằng set, bỏ qua dòng không khớp regex và so tập tên với hằng `MOI_*` mà không lưu trạng thái đánh dấu thực tế.

Cột đầu vào tự do và cột ca giết DB nằm ngoài phép so tự động đã khai. Không tính riêng việc bỏ qua những cột ấy thành finding.

## 5. Phép đo nền và Q5–Q6

Đo trên Linux, Git 2.43.0, Python 3.13.18, Ruff 0.17.8.

### Nền Git

| Phép đo | Kết quả |
|---|---|
| `origin/master` trong clone | `e287652d1c4f75a5b5bb40cefb6ddf544819c679` |
| `9bf300c..2278d5f` | 22 commit, 68 tệp thêm dưới `ops/` |
| `2278d5f..e287652` | 13 commit |
| `packet_loop.py` trên ba mốc | `5ac5cfdbb0ec13667bde08741a2d8f522d08ad73` |
| `packet_loop_test.py` trên ba mốc | `9865ca5eaa9917f6223a9d648bd85ca4de9a9772` |
| Bộ thu trên ba mốc và `208b803` | `38e8fe04735b4d03a7ede7bdee63bb26f1ea89e8` |
| Băm đặc tả `-4` r2 | `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` |
| Blob verdict mã lượt 3 | `58e4d3289096ff31b55daf91e7bdbcde3350ee91` |
| Băm verdict mã lượt 3 | `c23aeb203e72797666f3fb292bc0c31880f17dcd20bbabba37ec5304f1cf0a7a` |

`git bundle verify` rc 0, đúng tiền đề `5ffa0ac99a422550e68fe8f741a25913b918bb5d`. Đã nhập và cherry-pick sạch ba commit lên `2278d5f` trong kho tạm.

- `16771de3aa0cc7fce72bf54e229d0a98b8db7f94`
- `6b586aa169e96dfdcc5c8af93111ebac1f991da3`
- `1c43b0b0223992cee2753667ef19204732d37815`

Hai khoảng `5ffa0ac..1c43b0b` và `2278d5f..HEAD` của bản dựng trước sửa Q5 cho cùng `git patch-id --stable` là `3932cd8b0fe79d22126d018e5418bfad6869eb4f`.

Cherry-pick dùng `--no-gpg-sign` trong bản sao tạm. Numstat đúng +38/−0 và +313/−0.

### Q5 và N7

Dùng hằng hai nhóm `_RE_SPEC_REF`, thay hai lời gọi regex và đổi `spec = blob(m[2])`. Neo lại đúng bốn mốc đã khai.

| Phép đo | Kết quả |
|---|---|
| `sr1985_*` trên H3 dựng lại | 21/21 đạt |
| Ca kiểm mốc trên H3 | Đỏ, hai mốc abbreviated và uppercase khớp hai chỗ |
| Số dòng literal trên H3 | 2 |
| Số dòng literal sau Q5 | 1 |
| Tham chiếu hằng theo AST | `_spec_merge` 1, `_kiem_spec_ref` 1 |
| Nền, nhóm kiểm liên quan | 223/224 đạt |
| Bản dựng Q5, nhóm kiểm liên quan | 244/245 đạt |
| ID đỏ chung | `r1187_actual_milestone` |
| Chép lại literal vào helper | Ca kiểm mốc đỏ |

Áp từng đột biến bằng `replace(mốc, thay, 1)` vào một bản sao riêng.

| Mốc | Số chỗ khớp | Ca đích | Kết quả |
|---|---:|---|---|
| `r1187_ref_abbreviated` | 1 | `r1187_ref_short` | GIET |
| `r1187_ref_uppercase` | 1 | `r1187_ref_upper` | GIET |
| `r1187_ref_tags` | 1 | `r1187_ref_tag` | GIET |
| `r1187_fallback_metadata` | 1 | `r1187_spec_missing_object` | GIET |

Cả bốn đều cho `AssertionError: malformed evidence accepted`. Ca kiểm toàn bộ mốc đạt sau khi neo lại. **Bốn mốc đủ cho phương án hai nhóm đã đo.** Không thấy hồi quy mới trong nhóm kiểm liên quan.

## 6. Quét nghiệm thu N1–N3

### N1, N2, I và G

| Bảng | H3 | R2 | Kết quả tự kiểm |
|---|---:|---:|---|
| N1 | 18 | 25 | 18 ca cũ đạt, dựng và chạy được cả 7 ca mới |
| N2 | 76 | 80 | Chạy ma trận mở rộng 80 hàng đạt |
| I | 12 | 15 | 12 hàng cũ đạt, 3 hàng mới đúng bộ ba và tiêm đúng một lần |
| G | 2 hàng | 2 hàng | Kiểm miền rc phân biệt đúng X08 với Y15–Y17 |
| HT | 0 | 8 | Tái hiện được cả tám phép tiêm trên bản dựng |

Đã đối chiếu các đầu vào H3, bảng mã bước, đường dẫn, required, trường lease, các trường hợp miễn và kết luận CLI. Không thấy sai lệch hành vi mới ngoài các vấn đề ghi trong bảng finding.

Đối với G, thử thêm bước kiểm miền rc trước phép so trên bản sao.

| Đột biến | H3 | Bản thử theo G của r2 |
|---|---|---|
| X08 | Hành vi gọi thừa | `GIET`, `d1_hong` được `(12,1)` |
| Y15 | `GIET` sai, `(2,0)` | `TIN_DUNG_GIA` |
| Y16 | `GIET` sai, `(1,0)` | `TIN_DUNG_GIA` |
| Y17 | `TIN_DUNG_GIA` | `TIN_DUNG_GIA` |

### HT

Kết quả đo qua `chay_suite` và `_phan_loai_giet` trên bản dựng chưa sửa ranh giới xử lý hạ tầng.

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

Hai ID bị tính `GIET` sai ở cả hai hàng lỗi là N2 và I. Phép tiêm cụ thể của HT có khả năng bắt lỗi lịch sử. F12 nằm ở lời khai về đối chứng DB cho HT.

### DB và luật giết N3

Đối chiếu nguồn cho đúng phân hoạch sau.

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

Có 147 hàng hành vi, 3 đối chứng chấm và 5 trung tính. Dòng nguồn phân biệt được B09/B32 và các cặp mô tả ngắn trùng nghĩa bề mặt.

N3 hiện phân biệt assertion hành vi của helper với ngoại lệ hạ tầng. Phép thử A01 xác nhận cần bắt ngoại lệ kèm tên hàng. `_phan_loai_giet` của H3 có thể trả `GIET` cho chuỗi ngoại lệ thông thường, nên reviewer mã vẫn phải kiểm nguồn assertion theo N3.

Hai nghĩa vụ N3 được tách đúng. `packet_loop_test.py` thuộc `DA_NOI`. M9/K7 vẫn áp dụng vì write set chạm `.claude/dev/**`. Chưa có SHA ứng viên để thực hiện đầy đủ 150 phép đo bắt buộc.

## 7. N4–N7, write set và thẩm quyền

### N4

Chạy `RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json` trên hai tệp write set của nền và bản cherry-pick H3.

| Phép đo | Nền | H3 dựng lại |
|---|---:|---:|
| rc | 1 | 1 |
| F841 | 3 | 3 |
| F401 | 8 | 8 |
| F541 | 2 | 2 |
| F811 | 3 | 3 |
| Tổng | 16 | 16 |

Đa tập `(code, filename, message)` sau chuẩn hóa đường dẫn tương ứng bằng nhau, thêm 0 và mất 0. Bare Ruff vẫn đỏ ở cả hai vế. N4 có phép so nền thực hiện được.

### N5 — Windows theo M3

Áp lần lượt và dừng tại bước đầu tiên khớp.

1. Không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`, đồng thời hai tệp write set đều thuộc `.claude/dev/**`. Khớp bước 2 và dừng.

**Phân loại Windows `required`.** Chưa có kết quả Windows của ứng viên. Giữ M3(a)–(c), M4 và danh sách kết quả từng ID. Không áp ngoại lệ riêng của #1748.

### N6

Dùng `ca_dang_ky` và `chia` của bộ chia mảnh trên Linux.

| Phép đo | Nền | Bản dựng |
|---|---:|---:|
| `len(CASES)` | 2.050 | 2.071 |
| ID áp dụng | 2.049 | 2.070 |
| Hợp 16 mảnh và hai `CA_DAI` | 2.049 | 2.070 |

Cả hai vế loại `wp1174_windows_claim_rejected`. Hai ca dài là `wp1303_target_human_chain` và `wp1303_target_supported_pairs`.

Đã kiểm phân hoạch và chạy nhóm liên quan Q5. Chưa chạy toàn bộ 16 mảnh cùng hai ca dài. Nghĩa vụ này dành cho SHA ứng viên trước từng lượt review mã.

### Write set và trần

- Write set đúng hai tệp.
- H3 dựng lại thêm 351 dòng, còn 99 dòng.
- Bản thử Q5 thêm tổng cộng 359 dòng so với `2278d5f`, còn 91 dòng.
- Khoảng ước lượng của đặc tả là 411–451 dòng, có khả năng vượt trần.

Quy tắc dừng trước review và xử lý `nang_tran` theo ADR-0053/E2 phù hợp. Chưa thể kết luận số dòng cuối cùng của ứng viên.

### Dòng khai và L7

Clone không shallow. Ba OID land của ADR-0053, ADR-0055 và ADR-0060 đều qua phép kiểm có tệp tại OID, vắng tại cha thứ nhất và nằm trên first-parent của `origin/master` hiện có.

Dòng `tran_dung_som: ADR-0069` đúng. Không thấy điểm hỏi chủ kho tự đặt còn sót sau sửa F08.

### Q7 và INV-12

Q7 đã bảo toàn quyền tự dựng phép kiểm và báo vi phạm thực chứng của reviewer, gồm sai hành vi `_spec_merge`, sai protocol, ADR và sai lệch bằng chứng. Giới hạn độ phủ ngoài bảng phù hợp hướng chủ kho đã giao. Quét theo lớp, đối chiếu lượt trước và xử lý P3 vẫn bắt buộc.

F11 cần làm rõ cách áp điều kiện mở finding cho các đối chứng đặc biệt. Không thấy căn cứ mở lại F05 về quyền review.

## 8. Lịch sử lớp và ADR-0069

Đối chiếu hai verdict đặc tả và ba verdict mã của `-4` với các bản ghi `ma-1..3`.

| class_slug | Số lần thật tại `-4` | Kế thừa tại `-5` | Sau đặc tả lượt 1 | Sau lượt này |
|---|---:|---:|---:|---:|
| `spec-ref-acceptance-coverage` | 3 | 2 | 3 | **4** |
| `acceptance-observation` | 3 | 2 | 3 | **4** |
| `windows-m3-evidence` | 0 | 2 | 2 | 2 |
| `spec-ref-source-semantics` | 0 | 2 | 2 | 2 |
| `baseline-population-evidence` | 0 | 2 | 3 | 3 |
| `ruff-baseline-drift` | 1 | 0 | 0 | 0 |
| `adr0069-inheritance-count` | 1 | 0 | 0 | 0 |

F03 và F10 trong verdict đặc tả lượt 1 của `-4` là đối chiếu đóng finding cũ. F11 là finding mới của lượt ấy. Hai lớp chính của `-4` đạt lần tính thứ năm. Hai chuyển tiếp mã có tỷ lệ đóng lớp 1/3 và 0/2.

§5b và bảng đếm sau lượt 1 của packet hiện tại phù hợp nguồn. Lượt này có hai lớp đạt **lần tính thứ tư**. Theo ADR-0069 Q4.2, cần mục sổ `xet_lai_cach_lam` mới neo đúng `dac_ta` lượt 2 trước khi tiếp tục vá. Mục sổ lượt 1 không thay thế được mục sổ đó.

Chưa chạm lần thứ năm.

## 9. Bảng lớp

Nguồn chung là đặc tả r2 tại `0b74599673f125522a65f7c82fe2e74cbd6a130d`, đối chiếu với r1 tại `b3c7cc1`, H3 tại `1c43b0b`, verdict nguồn tại `39d2de0` và phép đo độc lập trong `scratch/`.

| class_slug | finding_ids | Trạng thái | Mức cao nhất còn mở | Lần tính | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `spec-ref-acceptance-coverage` | F10 | mo | P3 | **4** | Đồng bộ lời khai về tập hàng và thứ tự thực tế. Đếm riêng hàng nguồn và hàng mới trên toàn bộ N1, N2, I, DB. |
| `acceptance-observation` | F09, F11, F12 | mo | P2 | **4** | Kiểm đầy đủ dữ liệu trước khi chuẩn hóa, thống nhất chuẩn đạt của từng loại đột biến và đối chứng HT. Chạy lại bản sao có hàng trùng, nhãn sai, dòng bị bỏ qua, Y15–Y17, X08 và lỗi fixture. |
| `review-scope-invariant` | ∅ | dong | — | 1 | F05 đóng bằng đối chiếu Q7 với §8.3, INV-12, M1 và trường hợp `_spec_merge` có phản chứng ngoài bảng. |
| `baseline-population-evidence` | ∅ | dong | — | 3 | F06 đóng bằng đếm Git, diff đường dẫn và đối chiếu blob trên ba mốc nền. |
| `spec-owner-escalation` | ∅ | dong | — | 1 | F08 đóng bằng quét các điểm hỏi, luật dừng, E2 và thẩm quyền đóng băng theo ADR-0067. |

**Tổng cộng 4 finding, 2 lớp mở, 3 lớp đóng.**

Tín hiệu hội tụ đặc tả lượt 1→2 theo §12 có `|U| = 5`, `|F| = 3`, tỷ lệ **60%**. Hai lớp còn biểu hiện mới không được tính đóng dù các finding cụ thể của lượt trước đã xử lý.

## 10. Phần chưa đo được

- Trạng thái CI của run `52067976720` và thời điểm lịch sử được khai trong mục 1.
- Độ mới của `origin/master` ngoài ref cục bộ.
- Phương án Q5 một nhóm.
- Thời gian chạy HT, numstat cuối cùng và kết quả Windows của ứng viên thật.
- Toàn bộ N6, 150 phép đo N3 và `full_mutant_audit` trên SHA ứng viên chưa tồn tại.
- Số packet thực sự bị workflow chặn vì `spec_ref`.

Các phần này không được dùng làm bằng chứng đạt. F09 còn mở ở P2 nên chưa đủ điều kiện approve. Ba P3 còn lại phải được đóng có bằng chứng hoặc xử lý theo thẩm quyền M1 trước merge.

KET_LUAN: request_changes