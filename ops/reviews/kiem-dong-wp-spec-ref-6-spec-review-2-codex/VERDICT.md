# VERDICT — Review đặc tả lượt 2 · Issue #1985

**Đề nghị `request_changes`.** F01 đã vá thật ở cấp biểu hiện. Tuy nhiên, phép đối chiếu bảng vẫn có thể báo `KHỚP` khi nội dung nghiệm thu hiển thị sai. Finding mới F02, mức P2, thuộc lớp `acceptance-observation`.

## 1. Đối tượng và phạm vi

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `kiem-dong-wp-spec-ref-6` |
| Revision | 2 |
| Review class | `sensitive` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-6-r2.md` |
| Commit | `4516ab3ccd51c12ae0a9017d03cb08f36d0417a1` |
| Tree | `ce1d75721b0f5dd165ec8b4a1e58c835c5d158ac` |
| Blob | `49e5020e06b9526cb7af1193a1323e8edc865296` |
| SHA-256 | `d7263b359b1ac259dba718f4e6740e5e10ff6118414a29b132d0cc7705162b06` |
| SHA-256 script | `ca85dab190e2fa02addb774f279f0affb9a2e34a9a0c455ac8b5d246936f03d3` |
| `continuation_base` | `2278d5f22ea790f456366485956441d1ad76b5ce` |

Đã kiểm băm trước khi đọc đặc tả. Đã đối chiếu lịch sử `-4`, `-5`, lượt 1 của `-6`, nguồn bộ thu, H3, các ADR liên quan, PROTOCOL và L1–L7.

Đọc được [lời duyệt tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114478130), [mục sổ tách](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114483574), [mục sổ xét lại cách làm lượt 1](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8114636006) và các comment tiền nhiệm. Mục sổ lượt 1 neo đúng packet, revision, SHA, băm đặc tả và lớp lỗi.

Đây là review đặc tả. Chưa có mã ứng viên `-6`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

### 2.1. Packet `-6`, lượt 1

Nguồn `8dcbf8a`, đặc tả r1 có SHA-256 `f95012a75ad77e631a40c7c0bc456f1da2900f5138b102382eb3ed9d4cd64bf8`.

| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Tái hiện tám bản méo trên N1, N2, I, DB, gồm hàng trùng cuối bảng thiếu dấu mở đầu và biến thể có cột thừa. Script r1 nhận cả tám bản ở cả hai chế độ. Script r2 bác cả tám bản ở cả hai chế độ. |

F01 đóng ở cấp biểu hiện. Lớp vẫn mở vì F02 có phản chứng độc lập về cách tách ô.

### 2.2. Packet `-5`, lượt 3

Nguồn đặc tả `2236ee1`, verdict `17863977`.

| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F09 | `acceptance-observation` | **VÁ HỜ** | Các phản chứng cũ đều bị bác. Tuy nhiên, dấu phân cột đứng sau số chẵn dấu gạch chéo ngược vẫn bị script nuốt vào ô trước. N1, N2, I có thể hiển thị rc hoặc mã bước sai trong khi script báo `KHỚP`. |
| F13 | `acceptance-observation` | **ĐÃ VÁ THẬT** | Dựng lại H3, đảo thứ tự hai khối thêm lỗi D4. `kep` đỏ do thứ tự, tập dòng giữ nguyên. `1554` và `chi_lease` vẫn đạt. Đột biến D12 riêng làm thay đổi cả dòng tổng kết. |

## 3. Bảng finding

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| F02 | `acceptance-observation` | **P2** | Đặc tả dòng 36–39, 599–613. `doi_chieu_bang.py` dòng 80–84, 103–106 | `o()` chỉ xét một ký tự ngay trước dấu phân cột. Khi có số chẵn dấu `\` liền trước, Markdown vẫn phân cột nhưng script gộp ô, làm lọt cột thừa và giá trị nghiệm thu trái nghĩa. Cần thống nhất quy tắc nhận diện dấu phân cách trong toàn bộ phép kiểm, phân biệt số chẵn/lẻ dấu `\`, hoặc bác dạng nhập mơ hồ trước khi chuẩn hóa. Thêm đối chứng cho N1, N2, I và DB. |

Mức P2 vì lỗi làm sai bằng chứng dùng để đóng lớp lặp, cùng cơ chế với F09 của `-5`.

## 4. Bằng chứng F02 và quét lớp

### 4.1. Bản gốc

Chạy script r2 trên cả đặc tả r1 và r2, tắt ghi bytecode.

| Phép đo | r1 | r2 |
|---|---:|---:|
| N2 | 76 + 4, lệch 0 | 76 + 4, lệch 0 |
| I | 12 + 3, lệch 0 | 12 + 3, lệch 0 |
| N1 | 18 + 7, lệch 0 | 18 + 7, lệch 0 |
| DB | 155 ID riêng, lệch 0 | 155 ID riêng, lệch 0 |
| Đối chiếu thường | rc 0 | rc 0 |
| `--tu-kiem` | rc 0, 31 bản | rc 0, 31 bản |

`--dung-db` trùng nguyên văn dòng 382–538 của r2.

### 4.2. Phản chứng mới

Tạo từng bản sao riêng trong `scratch/`, mỗi bản chỉ sửa một hàng của r2.

**N1**, dòng 226.

```text
| `dung` | lease đúng \\| 12 | 0 | `OK` |
```

**N2**, dòng 270.

```text
| `nhan_100755` | `spec_path: x/exec.md` (mode 100755) \\| `BAD` | nhận |
```

**I**, dòng 314.

```text
| `ref_am` | `check-ref-format` | (−1, rỗng) \\| `BAD` | `3:-1` |
```

Mỗi ví dụ có đúng hai ký tự `\` ngay trước dấu phân cột được chèn.

Đo độc lập bằng Pandoc 3.1.3, chạy `pandoc -f gfm -t html` trên toàn văn từng bản sao.

| Bảng | Giá trị script đọc | Giá trị Markdown hiển thị | Đối chiếu | `--tu-kiem` |
|---|---|---|---|---|
| N1 `dung` | rc `0` | rc `12` | rc 0, KHỚP | rc 0, ĐẠT |
| N2 `nhan_100755` | `nhận` | `BAD` | rc 0, KHỚP | rc 0, ĐẠT |
| I `ref_am` | `3:-1` | `BAD` | rc 0, KHỚP | rc 0, ĐẠT |
| DB A03, biến thể tương ứng | Lệch nguyên dòng | `BAD` | rc 1 | rc 1 |

Ví dụ HTML thực đo của N1.

```html
<td><code>dung</code></td>
<td>lease đúng \</td>
<td style="text-align: right;">12</td>
<td>0</td>
```

Cột rc hiển thị `12`, còn cột dòng mong đợi hiển thị `0`. Script vẫn đọc rc `0` và giữ `OK` ở cột cuối.

### 4.3. Quét các biến thể cùng cơ chế

Đo 20 bản, gồm bốn bảng nhân với năm số lượng dấu `\` liền trước dấu phân cột.

| Số dấu `\` | Markdown phân cột | N1, N2, I | DB |
|---:|---|---|---|
| 0 | Có | Bác đúng | Bác |
| 1 | Không | Nhận đúng theo cấu trúc | Bác |
| 2 | Có | **Xanh giả cả ba bảng** | Bác |
| 3 | Không | Nhận đúng theo cấu trúc | Bác |
| 4 | Có | **Xanh giả cả ba bảng** | Bác |

Cả hai chế độ của script cho cùng kết quả trên từng bản.

Đo thêm trường hợp dấu đóng cuối hàng N1 bị escape. Script vẫn nhận vì chỉ xét `endswith("|")`. Cần xử lý cùng quy tắc phân cách khi sửa F02.

### 4.4. Nguyên nhân và phép kiểm đóng lớp

Dòng 84 dùng phép tách sau.

```python
re.split(r"(?<!\\)\|", ln[1:-1])
```

Phép phủ định nhìn một ký tự không phân biệt một dấu `\` với hai dấu `\`. Dòng 106 dùng cùng giả định khi xét dấu phân cách ngoài khối.

Quy tắc được mô tả ở §5c khớp với cách viết regex hiện tại, nhưng quy tắc ấy không đủ để bảo đảm lời khai rằng bảng Markdown có đúng số ô và mã bước hợp lệ. Phản chứng tác động trực tiếp đến các cột được khai kiểm bằng máy.

Đề xuất đóng lớp bằng một thay đổi chung.

1. Dùng cùng một quy tắc nhận diện dấu phân cột cho biên hàng, nội dung hàng và dòng ngoài khối.
2. Phân biệt chuỗi dấu `\` chẵn và lẻ, hoặc từ chối các dạng mơ hồ trong biểu diễn chuẩn của bảng.
3. Giữ 31 đối chứng hiện có và tám đối chứng F01.
4. Bổ sung các bản méo chẵn/lẻ trên toàn bộ bốn bảng. Các bản làm đổi cột nghiệm thu phải bị bác.
5. Đối chiếu lại với kết quả đọc Markdown độc lập.

Các bản phản chứng chính nằm tại `scratch/N12.md`, `scratch/N22.md`, `scratch/I2.md`, `scratch/DB2.md`. Script tái hiện tại `scratch/evidence.py`.

## 5. Đo lại H3 và F13

Đã lấy bundle từ `39d2de0`, `git bundle verify` thành công, nhập đúng H3 `1c43b0b0223992cee2753667ef19204732d37815`.

Cherry-pick lần lượt `16771de`, `6b586aa`, `1c43b0b` lên `2278d5f` trong kho tạm, không xung đột.

| Phép đo | Kết quả |
|---|---|
| `packet_loop.py` | +38/−0 |
| `packet_loop_test.py` | +313/−0 |
| Tổng | +351/−0 |
| `sr1985_*` | 21/21 đạt |
| `moc_dot_bien_phai_khop_DUNG_MOT_CHO` | Đỏ đúng `r1187_ref_abbreviated` và `r1187_ref_uppercase`, mỗi mốc khớp hai chỗ |
| Nhóm ID Q5 | 245 ID |
| Ruff F | Nền và H3 cùng rc 1, 16 thông báo, đa tập thêm 0, mất 0 |

### Đối chứng thứ tự N1

Đảo hai khối thêm lỗi lease và `spec_ref` trong `cmd_kiem_dong_wp`, giữ nguyên phần tổng kết.

| Ca | H3 | Sau đảo |
|---|---|---|
| `sr1985_n1_kep` | Đạt | Đỏ |
| `sr1985_n1_1554` | Đạt | Đạt |
| `sr1985_n1_chi_lease` | Đạt | Đạt |

`kep` đòi `[D4L, D4S(3), C44]`, thực nhận `[D4S(3), D4L, C44]`. Tập dòng bằng nhau, danh sách khác nhau.

Đo riêng D12 bằng cách nhân đôi lệnh thêm lỗi `spec_ref`. Ca `1554` đổi dòng tổng kết từ `thiếu D4` thành `thiếu D4; D4`.

Lời đính chính F13 và đối chứng mới của N1 đúng với phép đo.

## 6. Phạm vi diff và kế thừa ADR-0069

### 6.1. Phạm vi thay đổi

SHA-256 của `-5` r3 đo được là `027e8532774b790e16249d389683a01bf3f94948b683da11a7e6bc6f13703ecd`.

Đã đối chiếu cả hai chặng diff đặc tả và script.

- `-5` r3 → `-6` r1 gồm đầu tệp, lịch sử kế nhiệm, đo lại master, F09, F13, chú thích lịch sử HT và §5b.
- `-6` r1 → r2 gồm revision, lịch sử F01, cách xác định khối bảng, sáu đối chứng thêm, kết quả chạy và cập nhật §5b.

Không phát hiện thay đổi phạm vi nghiệm thu khác. Q1–Q8, write set, DB và các nghĩa vụ N3–N7 giữ nguyên nội dung thực chất.

### 6.2. Đếm lớp

Đối chiếu sáu bản ghi `verdict_lop` của `-4`, `-5`, §5b của `-4` r2 và bản ghi lượt 1 của `-6`.

| class_slug | `-4` tính / thật | `-5` tính / thật | Kế thừa `-6` | Sau lượt 1 | Sau lượt 2 |
|---|---:|---:|---:|---:|---:|
| `acceptance-observation` | 5 / 3 | 5 / 3 | 2 | 3 | **4** |
| `spec-ref-acceptance-coverage` | 5 / 3 | 4 / 2 | 2 | 2 | 2 |
| `baseline-population-evidence` | 2 / 0 | 3 / 1 | 2 | 2 | 2 |
| `windows-m3-evidence` | 2 / 0 | 2 / 0 | 2 | 2 | 2 |
| `spec-ref-source-semantics` | 2 / 0 | 2 / 0 | 2 | 2 | 2 |
| `review-scope-invariant` | — | 1 / 1 | 0 | 0 | 0 |
| `spec-owner-escalation` | — | 1 / 1 | 0 | 0 | 0 |

`ruff-baseline-drift` xuất hiện một lần ở review mã của `-4`, đóng ở lượt kế tiếp, không đạt ngưỡng kế thừa.

**Mục 5b đúng về số đếm.**

F02 làm `acceptance-observation` đạt lần tính thứ tư. Theo ADR-0069 Q4, cần mục sổ `xet_lai_cach_lam` mới neo `loai=dac_ta`, `luot=2` trước khi tiếp tục vá. Mục sổ lượt 1 không thay cho lượt này.

Tỷ lệ đóng lớp từ lượt 1 sang lượt 2 là **0/1 = 0%**. F01 đã đóng nhưng lớp vẫn còn F02. Đây là chuyển tiếp đầu tiên dưới 50%, chưa đạt điều kiện hai chuyển tiếp liên tiếp. Lớp này xuất hiện thêm một lượt có finding và verdict khác approve sẽ chạm lần tính thứ năm.

## 7. Quét phần còn lại của đặc tả

| Phạm vi | Kết quả |
|---|---|
| Mục 1 | Đếm lại 22 commit từ `9bf300c` đến `2278d5f`, 13 commit từ `2278d5f` đến `e287652`. Ba tệp liên quan không đổi tới `08d1752`. |
| Q1–Q4 | Đối chiếu `-4` r2, `doc_dac_ta`, `doc_blob` và H3. Ngoại lệ vắng khóa, thứ tự kiểm và điều kiện gọi D4 nhất quán. |
| Q5, N7 | Xác nhận các mốc regex và `r1187_fallback_metadata` trong nguồn. Tái hiện hai mốc trùng trên H3. |
| Q6 | Bundle hợp lệ, cherry-pick được lên continuation_base, đúng hai tệp và số dòng nền. |
| Q7 | Giữ phạm vi bảng hữu hạn, đồng thời vẫn cho phép finding có phản chứng hành vi thật, sai bằng chứng, sai write set hoặc vượt trần. |
| Q8, G, HT | Đối chiếu `chay_suite`, `_co_sap_do`, `ChotB4`, hai hàng G, 11 hàng HT và bốn đối chứng HT-D. Không phát hiện thêm mâu thuẫn. |
| N1, N2, I | Bản gốc khớp số lượng và nguồn H3. Lỗi phép đối chiếu xuyên bảng ghi ở F02. |
| DB, N3 | 155 ID riêng, gồm 147 hành vi, 3 đối chứng chấm và 5 trung tính. Bảng dựng trùng nguyên văn. Nghĩa vụ review đột biến và M9 được tách rõ. |
| N4 | Ruff 0.17.8, Python 3.13.18. Cả hai nền có 8 F401, 3 F841, 3 F811, 2 F541. Không có delta. |
| N6 | Hai ID `CA_DAI` khớp bộ chia mảnh. Bộ lọc Linux của `main()` loại `wp1174_windows_claim_rejected`. |
| Dòng khai | Ba OID ADR-0053, ADR-0055, ADR-0060 đều thêm đúng tệp so với cha thứ nhất và nằm trên first-parent `origin/master`. Kho không shallow. Có dòng ADR-0069. |
| Write set, trần | Hai tệp. H3 +351, còn 99 dòng tới trần 450. Ước lượng +414 đến +449 chưa phải số đo ứng viên. |
| L1–L7 | F02 thuộc độ tin cậy của thước đo. Không phát hiện điểm hỏi chủ kho tự đặt mới. Nâng trần kích thước và mở rộng write set đã gắn E2. |

### Windows — chốt theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet có đặc tả trong `ops/specs/**` và thay đổi mã dự kiến trong `.claude/dev/**`, không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Write set thuộc `.claude/dev/**` và đặc tả khai `windows: required`.

Dừng ở bước 2. **Phân loại `required`.**

N5 dẫn đúng M3(a)–(c) và M4. Nghĩa vụ chạy Windows trên máy chủ kho còn phải thực hiện khi có ứng viên mã.

## 8. Giới hạn phép đo

- Chưa xác minh độc lập trạng thái CI run `52067976720`.
- Chưa chạy trọn suite, 150 đột biến phải chấm, M9 hoặc Windows trên ứng viên `-6` vì chưa có mã ứng viên.
- Chưa dựng lại cả hai phương án Q5 trong lượt này. Đã kiểm mốc nguồn và tái hiện màu âm trên H3.
- Phép đo Markdown độc lập dùng Pandoc 3.1.3 với bộ đọc `gfm`. Chưa đo giao diện render trực tiếp của GitHub.
- Bare Ruff đã đo bằng `RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json` trên hai tệp write set. Contract pin/probe của workflow chưa đo riêng.
- Sandbox thực tế là `workspace-write`. Mọi bản dựng, bản méo và đầu ra tạm nằm trong `scratch/`. Kiểm cuối xác nhận HEAD và tree đúng, diff/index sạch, không có untracked hoặc ignored được báo trong `clone/`. Không có snapshot đầy đủ nội dung ignored ở đầu lượt để chứng minh đối chiếu từng byte qua hai mốc. Không push, không gọi API ghi.

## 9. Bảng lớp

| class_slug | finding_ids | trạng thái | mức cao nhất còn mở | lần tính | Nguồn, cách vá chung và phép kiểm đóng |
|---|---|---|---|---:|---|
| `acceptance-observation` | F02 | `mo` | P2 | **4** | Nối F09, F13 tại `17863977` và F01 tại `8dcbf8a`. Lượt này `4516ab3`. Thống nhất quy tắc phân cột và escape, giữ các đối chứng cũ, bác mọi biến thể làm đổi nghĩa nghiệm thu trên N1, N2, I, DB. Đối chiếu độc lập với Markdown và giữ đối chứng thứ tự F13. |

Tổng cộng **1 lớp mở, 1 finding, 3 biểu hiện chính theo bảng**.

P0 = 0, P1 = 0, **P2 = 1**, P3 = 0.

Theo ADR-0060 M1 và ADR-0068, F02 còn mở ở P2 nên chưa đủ điều kiện approve.

KET_LUAN: request_changes