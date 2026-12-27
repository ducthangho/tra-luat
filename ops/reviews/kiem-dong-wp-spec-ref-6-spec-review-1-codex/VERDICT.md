# VERDICT — Review đặc tả lượt 1 · Issue #1985

**Đề nghị `request_changes`.** Còn một finding P2 thuộc lớp `acceptance-observation`. F13 đã vá thật. F09 vẫn có phản chứng cho thấy script đối chiếu bỏ sót hàng làm thay đổi nghĩa nghiệm thu.

## 1. Đối tượng và phạm vi

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `kiem-dong-wp-spec-ref-6` |
| Revision | 1 |
| Review class | `sensitive` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-6-r1.md` |
| Commit | `8dcbf8ab1072be7dbd4446a04757b01d3a8b19ef` |
| Tree | `995fe3921c31534a328974803675339a7bc207da` |
| Blob | `f609cf35a69483084a630f659302f6d734a64ac9` |
| SHA-256 | `f95012a75ad77e631a40c7c0bc456f1da2900f5138b102382eb3ed9d4cd64bf8` |
| `continuation_base` | `2278d5f22ea790f456366485956441d1ad76b5ce` |

Đã kiểm HEAD, blob và SHA-256 trước khi đọc đặc tả. Đã đối chiếu hai diff với `-5` r3, hồ sơ review của `-5` và `-4`, bundle H3, nguồn bộ thu, các ADR liên quan, PROTOCOL và L1–L7.

Đọc được [lời duyệt tách của chủ kho](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114478130), [mục sổ tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114483574) và các comment trước trên Issue #1985. Phạm vi được duyệt khớp lời khai của đặc tả.

Đây là review đặc tả, chưa có mã ứng viên `-6`.

## 2. Đối chiếu lượt trước

Nguồn là verdict lượt 3 của `-5` tại `17863977fd9e975653debabf652a67cbab2b2334`, trên đặc tả r3 `2236ee16e3ec6a00b3275263550131f1d7cc08d8`.

| ID trước | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F09 | `acceptance-observation` | **VÁ HỜ** | Bác đủ 25 bản làm méo có sẵn, kể cả 11 bản của lượt 3. Tuy nhiên, cả bốn bảng N1, N2, I, DB đều nhận thêm hàng trùng ở cuối bảng mà script vẫn báo `KHỚP` nếu hàng thêm không có dấu `\|` mở đầu. |
| F13 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Đảo hai lần thêm lỗi D4 trên bản H3 cherry-pick. `kep` đỏ vì đảo thứ tự, tập dòng giữ nguyên. `1554` và `chi_lease` vẫn đạt. Đo riêng D12 xác nhận dòng tổng kết cũng đổi. |

F13 đóng ở cấp biểu hiện. Lớp chưa đóng vì F09 còn phản chứng.

## 3. Bảng finding

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| F01 | `acceptance-observation` | **P2** | Đặc tả dòng 30–33, 593–603, 669–671. `doi_chieu_bang.py` dòng 87–101, đặc biệt dòng 96 | `khoi()` chỉ thu dòng có `ln.lstrip().startswith("\|")`. Một hàng Markdown hợp lệ không có dấu mở đầu, đặt liền sau hàng cuối, bị loại khỏi tập dòng trước mọi phép kiểm. Do đó tên trùng, mã bước trái nghĩa và hàng DB thừa đều có thể xanh giả. Cần xác định đầy đủ ranh giới khối bảng trước khi kiểm từng dòng, bác dòng thuộc khối nhưng sai dạng chuẩn và bổ sung đối chứng cho cả bốn bảng. |

Mức P2 vì lỗi làm sai trực tiếp bằng chứng dùng để đóng lớp lặp, đúng cơ chế của F09 ở packet tiền nhiệm.

## 4. Bằng chứng F01 và quét lớp

### 4.1. Bản gốc

SHA-256 của script đo được là `86e6b3d036c64d31aa8f5a149156ed363a3c7cd2f68208c6bf3ea191cf2fdfe8`, khớp đặc tả.

Cả hai lệnh chạy từ `clone/`, tắt ghi bytecode.

```bash
python3 ops/specs/kiem-dong-wp-spec-ref-6/doi_chieu_bang.py \
  ops/specs/kiem-dong-wp-spec-ref-6-r1.md

python3 ops/specs/kiem-dong-wp-spec-ref-6/doi_chieu_bang.py \
  --tu-kiem ops/specs/kiem-dong-wp-spec-ref-6-r1.md
```

| Phép đo | Kết quả |
|---|---|
| N2 | H3 76, đặc tả 80, mới 4, lệch 0 |
| I | H3 12, đặc tả 15, mới 3, lệch 0 |
| N1 | H3 18, đặc tả 25, mới 7, lệch 0 |
| DB | Nguồn 155, đặc tả 155, ID riêng 155, lệch 0 |
| Đối chiếu thường | rc 0, `TỔNG: KHỚP` |
| `--tu-kiem` | rc 0, đủ 25 bản làm méo bị bác |
| `--dung-db` | Trùng nguyên văn dòng 376–532 của đặc tả |

### 4.2. Phản chứng mới

Tạo bốn bản sao riêng trong `scratch/`. Mỗi bản thêm đúng một dòng sau hàng cuối của một bảng, trước dòng trống. Dòng thêm không có dấu `|` mở đầu.

**N1**, sau dòng 243:

```text
`khong_khoa` | bỏ cả ba khoá `spec_*` | 12 | `OK` |
```

**N2**, sau dòng 294:

```text
`nhan` | — | `3` |
```

**I**, sau dòng 321:

```text
`ls_hai` | `--literal-pathspecs ls-tree` | (0, stdout thật lặp hai lần) | `5l:1` |
```

**DB**, sau dòng 532:

```text
A01 | 4368 | `vắng spec_ref → None` | bỏ | N2 · vang_khoa · bắt KeyError | N2 `vang_khoa` |
```

Dùng `pandoc -f gfm -t html` làm phép đo độc lập về số hàng Markdown thực sự được đọc. Số dưới đây tính cả hàng tiêu đề.

| Bảng | Số hàng gốc → méo | Đối chiếu thường | `--tu-kiem` | Đối chứng thêm lại dấu mở đầu |
|---|---:|---|---|---|
| N1 | 26 → 27 | rc 0, KHỚP | rc 0, ĐẠT | rc 1, tên trùng |
| N2 | 36 → 37 | rc 0, KHỚP | rc 0, ĐẠT | rc 1, sai mã bước |
| I | 16 → 17 | rc 0, KHỚP | rc 0, ĐẠT | rc 1, sai mã bước |
| DB | 156 → 157 | rc 0, KHỚP | rc 0, ĐẠT | rc 1, thừa dòng |

Các đối chứng chỉ thêm lại `| ` ở đầu chính dòng đã chèn. Bốn bản đều chuyển từ xanh sang đỏ.

Quét thêm bốn bản có cột thừa trên hàng chèn không có dấu mở đầu, cả bốn vẫn xanh. Hàng trùng có dấu mở đầu và hàng trùng thụt lề có dấu mở đầu đều bị bác ở cả bốn bảng.

### 4.3. Nguyên nhân và phép kiểm đóng lớp

Dòng 96 xác định tập dòng cần kiểm bằng điều kiện sau.

```python
chi_so = [k for k, ln in enumerate(dong) if ln.lstrip().startswith("|")]
```

Dòng bị bỏ qua ở cuối bảng không tạo khoảng trống giữa các chỉ số đã chọn. Vì thế phép kiểm dải liền cũng không phát hiện được. `doc_bang()` và phép so DB nhận đầu vào đã mất hàng.

Đề xuất sửa chung cho cả bốn bảng.

1. Xác định khối bảng đầy đủ, gồm mọi dòng Markdown có thể tiếp nối bảng.
2. Kiểm dạng chuẩn trên từng dòng của khối trước khi lọc hoặc chuẩn hóa.
3. Bổ sung bốn phản chứng trên và các biến thể thừa cột vào tự kiểm.
4. Chạy lại bản gốc, 25 bản cũ và các bản mới. Bản gốc phải khớp, mọi bản méo phải lệch.

Các bản sao tái hiện chính nằm ở `scratch/m00.md`, `scratch/m10.md`, `scratch/m20.md`, `scratch/m30.md`. Các đối chứng tương ứng ở `scratch/c0` đến `scratch/c3`.

## 5. Đo lại F13 và nền H3

Đã lấy bundle từ commit `39d2de0`, chạy `git bundle verify` thành công và nhập đúng H3 `1c43b0b0223992cee2753667ef19204732d37815` vào kho tạm.

Ba commit nguồn được áp theo thứ tự `16771de`, `6b586aa`, `1c43b0b` lên `2278d5f`. Không có xung đột nội dung. Cơ chế ký commit mặc định của môi trường không hoạt động, nên các commit dựng thử trong `scratch/` được hoàn tất không ký.

| Phép đo | Kết quả |
|---|---|
| `packet_loop.py` | +38/−0 |
| `packet_loop_test.py` | +313/−0 |
| Tổng | +351/−0 |
| `sr1985_*` | 21/21 đạt |
| `moc_dot_bien_phai_khop_DUNG_MOT_CHO` | Đỏ đúng hai mốc `r1187_ref_abbreviated`, `r1187_ref_uppercase`, mỗi mốc khớp hai chỗ |
| Nhóm ID Q5 | 245 ID |
| Ruff F, Python 3.13.18, Ruff 0.17.8 | Nền và H3 cùng rc 1, cùng 16 thông báo, đa tập thêm 0, mất 0 |

### Đối chứng thứ tự

Trên bản dựng, đảo hai khối thêm lỗi lease và `spec_ref` trong `cmd_kiem_dong_wp`, giữ nguyên phần tổng kết.

| Ca | H3 | Sau đảo |
|---|---|---|
| `sr1985_n1_kep` | Đạt | Đỏ |
| `sr1985_n1_1554` | Đạt | Đạt |
| `sr1985_n1_chi_lease` | Đạt | Đạt |

`kep` đòi `[D4L, D4S(3), C44]`, thực nhận `[D4S(3), D4L, C44]`. Tập dòng bằng nhau, danh sách khác nhau.

Đo thêm D12 bằng cách nhân đôi lệnh thêm dòng lỗi `spec_ref`. Ca `1554` đổi dòng tổng kết từ `thiếu D4` sang `thiếu D4; D4`. Điều này xác nhận lời đính chính F13 tại dòng 34–35.

## 6. Diff và kế thừa ADR-0069

### 6.1. Phạm vi thay đổi

SHA-256 của `-5` r3 đo được là `027e8532774b790e16249d389683a01bf3f94948b683da11a7e6bc6f13703ecd`.

Hai diff đã kiểm cho thấy các thay đổi thuộc đầu tệp, lịch sử kế nhiệm, đo lại master, sửa F09, sửa F13, làm rõ mốc lịch sử của ba hàng HT và cập nhật §5b.

Không phát hiện thay đổi phạm vi nghiệm thu khác. Q1–Q8, write set, bảng DB và các nghĩa vụ N3–N7 giữ nguyên nội dung thực chất.

### 6.2. Đếm lớp

Đối chiếu sáu bản ghi `verdict_lop` của `-4` và `-5`, cùng §5b của `-4` r2.

| class_slug | `-4` tính / thật | `-5` tính / thật | Kế thừa vào `-6` | Sau lượt này |
|---|---:|---:|---:|---:|
| `acceptance-observation` | 5 / 3 | 5 / 3 | 2 | **3** |
| `spec-ref-acceptance-coverage` | 5 / 3 | 4 / 2 | 2 | 2 |
| `baseline-population-evidence` | 2 / 0 | 3 / 1 | 2 | 2 |
| `windows-m3-evidence` | 2 / 0 | 2 / 0 | 2 | 2 |
| `spec-ref-source-semantics` | 2 / 0 | 2 / 0 | 2 | 2 |
| `review-scope-invariant` | — | 1 / 1 | 0 | 0 |
| `spec-owner-escalation` | — | 1 / 1 | 0 | 0 |

`ruff-baseline-drift` xuất hiện một lần ở review mã của `-4`, đóng ở lượt kế tiếp, không đạt ngưỡng kế thừa.

**Mục 5b đúng về số đếm.** F01 của lượt này làm `acceptance-observation` đạt lần tính thứ ba theo Q3 và Q4. Cần một mục sổ `xet_lai_cach_lam` mới neo đúng `loai=dac_ta`, `luot=1` trước khi tiếp tục vá. Chưa tới dừng cứng. Chưa có chuyển tiếp để tính tỷ lệ hội tụ của `-6`.

## 7. Quét phần còn lại của đặc tả

| Phạm vi | Kết quả |
|---|---|
| Mục 1 | Đếm lại 22 commit từ `9bf300c` đến `2278d5f`, 13 commit từ `2278d5f` đến `e287652`. Ba tệp liên quan không đổi giữa `2278d5f` và `08d1752`. |
| Q1–Q4 | Đối chiếu đặc tả `-4` r2 và H3. Ngoại lệ vắng khóa, thứ tự kiểm, điều kiện gọi D4 và phạm vi bộ thu nhất quán. |
| Q5, N7 | Bốn mốc của phương án hai nhóm và ba mốc của phương án một nhóm phù hợp nguồn. Tái hiện lỗi mốc trên H3. |
| Q6 | Bundle hợp lệ, dựng được trên continuation_base, đúng hai tệp và số dòng nền. |
| Q7 | Giữ quyền mở finding khi có phản chứng thật, sai bằng chứng, sai write set hoặc vượt trần. |
| Q8, G, HT | Đối chiếu `chay_suite`, `_co_sap_do`, `ChotB4` và cơ chế chấm hiện hành. Không phát hiện thêm mâu thuẫn giữa quy tắc phân loại và các đối chứng HT-D1–D4. |
| N1, N2, I | Bản gốc khớp số hàng và nguồn H3. Lỗi thước kiểm xuyên bảng ghi ở F01. |
| DB, N3 | 155 ID riêng, gồm 147 hành vi, 3 đối chứng chấm và 5 trung tính. Hai nghĩa vụ review đột biến và M9 được tách rõ. |
| N4 | Đa tập Ruff F của H3 và nền bằng nhau. Bare lint vẫn đỏ sẵn 16 thông báo. |
| N6 | Hai ID `CA_DAI` khớp bộ chia mảnh. `main()` loại `wp1174_windows_claim_rejected` trên Linux như đặc tả ghi. |
| Dòng khai | Các OID ADR-0053, ADR-0055, ADR-0060 có tệp tại commit khai, không có ở cha thứ nhất và nằm trên first-parent của `origin/master` trong clone không shallow. Có dòng ADR-0069. |
| Write set và trần | Hai tệp. H3 +351, còn 99 dòng tới trần 450. Ước lượng +414 đến +449 chưa phải số đo ứng viên. |
| L1–L7 | Lỗi về độ tin cậy của phép đo thuộc F01. Không thấy điểm hỏi chủ kho tự đặt mới. Nâng trần kích thước và mở rộng write set đã gắn E2. |

### Windows — chốt theo ADR-0060 M3

1. M8 không khớp vì packet có đặc tả và thay đổi mã dự kiến trong `.claude/dev/**`.
2. Khớp bước 2 vì write set thuộc `.claude/dev/**` và đặc tả khai `windows: required`. Script Python đi kèm cũng chứa `subprocess`.

Dừng ở bước 2. **Phân loại `required`.**

N5 dẫn đúng M3(a)–(c) và M4. Nghĩa vụ chạy Windows trên máy chủ kho vẫn còn khi có ứng viên mã. Chưa có kết quả Windows cho `-6`.

## 8. Giới hạn phép đo

- Chưa đo lại trạng thái CI của run `52067976720` qua API.
- Chưa chạy toàn bộ suite, toàn bộ 150 đột biến phải chấm, M9 hoặc Windows trên ứng viên `-6` vì chưa có mã ứng viên.
- Chưa dựng lại cả hai phương án Q5 trong lượt này. Đã kiểm mốc nguồn, màu âm trên H3 và bằng chứng của verdict tiền nhiệm.
- Đã đo bare Ruff bằng `RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json` trên hai tệp. Chưa đo riêng contract pin/probe của workflow.
- Sandbox thực tế là `workspace-write`. Mọi bản dựng, bản làm méo và đầu ra tạm được đặt trong `scratch/`. Kiểm cuối cho thấy HEAD đúng SHA, diff và index sạch, không có tệp untracked hoặc ignored được báo trong `clone/`. Không có snapshot đầy đủ nội dung ignored ở đầu lượt để chứng minh đối chiếu từng byte qua hai mốc. Không push, không gọi API ghi.

## 9. Bảng lớp

| class_slug | finding_ids | trạng thái | mức cao nhất còn mở | lần tính | Cách vá chung và phép kiểm đóng |
|---|---|---|---|---:|---|
| `acceptance-observation` | F01 | `mo` | P2 | **3** | Xác định toàn bộ khối bảng trước khi kiểm dạng từng dòng. Bản gốc phải khớp, 25 đối chứng cũ và các phản chứng mới ở cả bốn bảng phải lệch. Giữ đối chứng thứ tự F13. Nguồn lượt này `8dcbf8a`, nối F09 và F13 của `-5` lượt 3 tại `17863977`. |

Tổng cộng **1 lớp mở, 1 finding, 4 biểu hiện theo bảng**. P0 = 0, P1 = 0, P2 = 1, P3 = 0.

Theo ADR-0060 M1, F01 còn mở ở P2 nên chưa đủ điều kiện approve.

KET_LUAN: request_changes