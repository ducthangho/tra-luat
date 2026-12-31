# REVIEW ĐẶC TẢ wp2196 r3 — lượt 3

**Đề nghị không đóng băng đặc tả.** Còn 4 finding thuộc 4 lớp mở, gồm 3 P1 và 1 P2. Đã chạm hai điều kiện dừng cứng độc lập của ADR-0069 Q4.

M1 cho kết quả đúng trên các đồ thị đã thử. Cả 22 đột biến mới đều làm đổi kết quả của ca đích. Tuy nhiên, sáu điều kiện nghiệm thu vẫn chấp nhận bốn biến thể sai mà tôi đã chạy trên các bản sao riêng.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2196-spec-r1` |
| `reviewed_sha` | `79d79444c253851016bc3029f1711536cdd2cd73` |
| Tree | `02dab33c6320875578a709dbe27de4de72d85175` |
| Base | `6504f7156defc7ff10f3270a222bd521b6aab081` |
| Base tree | `e340df420e7da9cd2f659ff24672c1a430271015` |
| Đặc tả | `ops/specs/wp2196.md` |
| Blob | `f7b19a80370db8dc0efc7b9872f9ed21ccec0853` |
| SHA-256 | `46ed1e1ed6bc93a153079bedd6d0dde366c70afa280ace2fabc2ed7b1aa52486` |
| Revision | 3, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `e9a5474e67c9456aabad140e593ed32d` |
| Model, effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Sandbox | Linux `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm băm trước khi đọc đặc tả. Blob tại HEAD và tệp trong checkout khớp nhau. Hai tệp thuộc write set thi công và `packet_loop_test_manh.py` không có diff so với base.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `d4501ffacccd4ae5052bef24809897b7ac45cdb9`, SHA-256 đặc tả `b7ba9ae4c004a3c2e63738d2c8d44b57289681cb924db2b27d50497099d7cf2c`. Đã đối chiếu bằng `git diff d4501ff HEAD -- ops/specs/wp2196.md ops/specs/wp2196/do` và đọc verdict tiền nhiệm tại `3075df39c8281a85f6f84436015ef729ce22e12c`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F05 | **VÁ HỜ** | Đổi riêng đồ thị A5 sang A1 và A17 sang A16 đã bị bước 5 bắt. Bỏ ba đối chứng sinh ba dòng `KE_DOI_CHUNG_VANG` cho đột biến của A3. Nhưng gán cả hàm A1 cho A5 và A16 cho A17 vẫn qua sáu điều kiện. Ghi B thay U ở A12 và bỏ tệp trùng ở A15 cũng qua. |
| F06 | **VÁ HỜ** | A19 phân lập được lỗi Q, A24 bắt được việc bỏ `--full-tree` tại tip. `bo_no_replace` chỉ đổi `e2_replace`. Tuy nhiên, bỏ kiểm giá trị biến môi trường rỗng và bỏ kiểm số dòng thư mục chung vẫn qua sáu điều kiện. Các phép kiểm OID và `ls-tree` cũng còn thiếu đối chứng. |
| F07 | **VÁ SINH LỖI MỚI** | Đã bắt được stdout thừa ở A18 và dòng thành công trái kết luận ở A3. Bước 5 mới lại để lỗi đo fixture thành `GIET`. Tôi tái hiện được đột biến tương đương có dòng `ok` và rc 0 chỉ vì phép đo fixture ném `OSError`. |

## FINDINGS

### F05 — P1 — `doi-chung-va-do-phu-r1`

**Vị trí** — `ops/specs/wp2196.md:156–170,203–208,217–236,251–254,333–334`, `do/tt_manh.py:12–27`, `do/k2_canh.py:456–474`.

Đặc trưng fixture chưa gắn độc lập với ID đang được bộ chạy chấm. Một hàm ca có thể mang theo cả đồ thị, kỳ vọng và đặc trưng của chính nó khi bị đăng ký nhầm dưới ID khác.

Tôi chạy từng biến thể qua `tt_manh.py k2g2156_ k2g2196_`.

| Biến thể | Nền | Đột biến chạy | Ba diff rc | Sáu điều kiện |
|---|---:|---:|---|---|
| Đối chứng M1 r3 | 46/46 | 54/54 | 0/0/0 | Đạt |
| Giữ ID A5, A17 nhưng gọi cả hàm A1, A16 tương ứng | 46/46 | 54/54 | 0/0/0 | **Đạt sai** |
| A12 ghi B thay U, A15 bỏ tệp trùng | 46/46 | 54/54 | 0/0/0 | **Đạt sai** |

Mọi lượt đều rc 1, `BỎ QUA: 0`, `TỔNG: 2 lỗi`.

Ở A5 và A17, việc đổi toàn bộ hàm giữ được đích đột biến vì hai cặp ca dùng chung đột biến. Đổi riêng đồ thị trong khi giữ nguyên đặc trưng mới bị bắt.

Hai biểu hiện khác được xác minh trực tiếp:

- **A12** — Tệp `GIT_SHALLOW_FILE` thực sự chứa B thay U. Bỏ kiểm biến vẫn trả 12 với lỗi kho nông, nên ca vẫn được tính là giết đột biến.
- **A15** — `ls-tree` tại B xác nhận không có `docs/twin/<wf>`. Bỏ `--full-tree` trả 12 vì workflow vắng tại B. Với fixture đúng, đột biến này trả 0. Cả hai đều được tính `GIET`.

Như vậy, mất chính tình huống hồi quy mà ca phải bảo vệ vẫn có thể giữ nguyên toàn bộ kết quả nghiệm thu.

**Đề xuất** — Tại phần fixture và bảng A, gắn đặc trưng kỳ vọng với ID đăng ký độc lập với hàm dựng ca. Dùng dữ liệu đã có để kiểm nội dung shallow file bằng U và kiểm sự tồn tại của bản workflow trùng tại B/H/M cho A15. Khóa bằng bốn phép thay trên. Tránh để hàm dựng fixture tự cung cấp luôn toàn bộ bằng chứng xác nhận nó.

### F06 — P1 — `neo-va-ngu-nghia-dot-bien`

**Vị trí** — `ops/specs/wp2196.md:117–153,182–201,251,257–262`.

Bảng chốt M1 vẫn gộp các điều kiện có thể bị bỏ độc lập. Một đột biến gỡ cả điều kiện không chứng minh từng vế đã có ca phân biệt.

**1. Biến môi trường rỗng và số dòng thư mục chung**

Trên một clone, tôi thay hai phép kiểm của M1 mô phỏng như sau.

| Kiểm tra | M1 đúng | Biến thể |
|---|---|---|
| Biến môi trường | `selector in os.environ` | `os.environ.get(selector)` |
| Thư mục chung | `rc != 0` hoặc số dòng khác 1 | Chỉ xét `rc != 0` |

Kết quả lượt tập trung:

```text
nền: 46/46 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=46 dot_bien=54 luot=54
```

Ba diff đều rc 0.

Hai phản chứng độc lập trên đồ thị sạch cho kết quả sau.

| Đầu vào | M1 đúng | Biến thể |
|---|---:|---:|
| `GIT_PREFIX=""` | 12, chưa gọi Git | **0** |
| `--git-common-dir` trả rc 0 và hai dòng | 12 | **0** |

Tôi cũng thử đủ 13 tên biến với giá trị rỗng trên M1 đúng. Cả 13 đều trả 12 trước lời gọi Git đầu tiên.

A12 chỉ đặt một biến có giá trị khác rỗng. A22 giả lỗi rc với stdout hợp lệ nên không quyết định được vế số dòng.

**2. OID của P và Q**

A20 và A21 dùng `b"zz\n"`. Giá trị ấy sai cả độ dài lẫn bảng chữ cái.

Tôi thay kiểm tra OID bằng kiểm tra độ dài 40. Lượt riêng gồm A12 và A18–A23 vẫn đạt 7/7 ca, 7/7 đột biến, rc 0.

Trên chính đồ thị `a3`, thay dữ liệu lỗi bằng chuỗi dài 40 cho kết quả khác.

| Đầu ra Git giả lập | M1 đúng | Chỉ kiểm độ dài |
|---|---:|---:|
| P chứa 40 chữ `Z` | 12, OID lỗi | **0** |
| Q chứa 40 chữ `A` | 12, OID lỗi | **0** |

Cả hai biến thể đều in đủ điều kiện merge dù đồ thị có commit đổi workflow rồi khôi phục.

**3. Lỗi `ls-tree` tại commit đang xét**

A23 chỉ đặt lỗi tại B. Khi giữ kiểm rc tại B và bỏ kiểm rc tại các C khác, nhóm bảy ca nói trên vẫn đạt.

Tôi đặt riêng `(-15, stdout_thật)` tại U. M1 đúng trả 12 với lỗi `ls-tree` tại U. Bản nới trả 12 vì workflow đổi. Trên đồ thị sạch, M1 đúng cũng từ chối lỗi đọc cây tại commit trung gian.

**Đề xuất** — Phân biệt các vế độc lập ngay trong bảng chốt và trình giả lập hiện có. Bổ sung giá trị biến rỗng, thư mục chung có rc 0 nhưng sai số dòng, OID sai chữ với độ dài đúng, và lỗi `ls-tree` tại C. Đột biến tương ứng phải chỉ gỡ đúng vế đang đo. Tránh dùng một đầu vào sai đồng thời nhiều thuộc tính, vì phép kiểm yếu hơn vẫn có thể giết đột biến gỡ toàn bộ kiểm tra.

### F07 — P1 — `dieu-kien-va-dau-ra-ca-comment`

**Vị trí** — `ops/specs/wp2196.md:156–188`, `.claude/dev/packet_loop_test.py:5578–5595,9308–9342,12886–12919`.

**1. Lỗi đo fixture có thể tạo tín dụng giết đột biến giả**

Bước 1 chỉ bao ngoại lệ phát sinh trong `_c1106`. Bước 5 đo đồ thị sau khi `_c1106` đã trả kết quả.

`chay_suite` của base đưa ngoại lệ thông thường của nhóm `k2g2196_` thành chuỗi lỗi nếu không tìm thấy `CliSapDo` trong chuỗi nguyên nhân. `_phan_loai_giet` chấm chuỗi đó là `GIET`.

Tôi thử một đột biến tương đương của A3, thay `if ban(C) != goc:` bằng `if True and ban(C) != goc:`. Sau đó chạy hai bản sao riêng qua `tt_manh.py k2g2196_wf_doi_tren_master`.

| Phép đo | Kết quả chấm | rc |
|---|---|---:|
| Đột biến tương đương, phép đo fixture bình thường | `VẪN XANH` | 1 |
| Cùng đột biến, phép đo fixture của lượt đột biến ném `OSError` | `ok`, giết 1 ca đích | **0** |

Lượt thứ hai in:

```text
nền: 1/1 đạt · BỎ QUA: 0
  ok  k2g2196_bo_cau_chan → giết 1 ca đích · 3 đối chứng khác họ còn sống
TỔNG: ĐẠT
TT_MANH: rc=0 ca=1 dot_bien=1 luot=1
```

Tôi đo riêng các đường lỗi khác để xác định ranh giới.

| Biến thể | Bộ chấm r3 mô phỏng |
|---|---|
| A18 in thêm lỗi K2 lên stdout | `GIET` |
| A3 in thêm dòng thành công trên stdout hoặc stderr | `GIET` |
| A3 chuyển dòng thiếu K2 sang stdout | `GIET` |
| A1 chuyển dòng thành công sang stderr | `GIET` |
| `TypeError` nội bộ K2 | `TIN_DUNG_GIA` |
| rc 2 hoặc traceback | `TIN_DUNG_GIA` |
| `OSError` trong `_c1106` | `TIN_DUNG_GIA` |
| `OSError` trong phép đo bước 5 | **`GIET`** |
| Không có lời gọi khớp ở bước 5b | `GIET` |

**2. Dòng kết luận có thể mâu thuẫn với chi tiết**

Bước 6 chỉ yêu cầu tiền tố của dòng `CHƯA ĐỦ ĐIỀU KIỆN MERGE`.

Tôi đổi riêng dòng tóm tắt thành:

```text
CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K7 full_mutant_audit
```

Trong khi đó, dòng chi tiết vẫn chỉ báo thiếu K2. Cả lượt tập trung vẫn đạt 46/46, 54/54 lượt đột biến, ba diff rc 0, tổng hai lỗi cũ.

Thử riêng A3 còn cho thấy thêm dòng `K2 CI: đạt` lên stderr vẫn được nhận. A1 có thêm dòng thiếu K4 trên stdout cũng được nhận.

**Đề xuất** — Trong `_k2g96_chay`, tách lỗi thực thi phép đo bước 5 khỏi kết quả so sánh đặc trưng. Lỗi Git, lỗi đọc hoặc lỗi giải mã khi đo phải thành `CliSapDo`. Chỉ đánh giá khác biệt sau khi đã có dữ liệu đo hợp lệ. Giữ phép đếm 5b ngoài `_c1106`. Đồng thời đối chiếu danh sách điều kiện trong dòng kết luận với các dòng thiếu thực tế. Khóa bằng đột biến tương đương và phản chứng sai K7 ở trên. Tránh bắt rộng `AssertionError` khiến khác biệt hành vi thật bị đổi thành tín dụng giả.

### F14 — P2 — `moc-do-va-bo-dem`

**Vị trí** — `ops/specs/wp2196.md:210–213,226–232,271–272`, `do/ky_vong_r3_ke.txt`, `do/ky_vong_r3_ok.txt`.

R1 đòi 32 đột biến `k2g2156_` còn lại có dòng `ok`. Điều này mâu thuẫn với chính ba tệp kỳ vọng và hai lỗi đỏ phải giữ nguyên.

| Đại lượng | Nền | Mô phỏng r3 |
|---|---:|---:|
| Tổng đột biến `k2g2156_` | 34 | 32 |
| `k2g2156_` có `ok` | 32 | **30** |
| `k2g2156_` đỏ | 2 | 2 |
| `k2g2196_` có `ok` | 0 | 22 |
| Tổng `ok` | 32 | 52 |

Hai đột biến bị thay, `bo_full_history` và `bo_rev_list_wf`, đều có `ok` trên nền. Vì vậy số `ok` cũ giảm hai.

Phép đo trực tiếp:

```text
grep -c '^KE_DOT_BIEN k2g2156_' ky_vong_r3_ke.txt  → 32
grep -c '^k2g2156_' ky_vong_r3_ok.txt              → 30
grep -c '^k2g2196_' ky_vong_r3_ok.txt              → 22
```

Bản đối chứng qua đủ sáu điều kiện nhưng không thể đồng thời đáp ứng nguyên văn R1. Dòng 271 còn dẫn `(b)` để chứng minh 22 ca nền đạt, trong khi `(b)` ở r3 là diff các dòng đỏ. Điều kiện nền hiện là `(d)`.

Đây là biểu hiện khác của lớp F11 đã đóng ở lượt 2. Tôi giữ slug cũ và dùng ID F14 để phân biệt với sai lệch mốc lịch sử trước đây.

**Đề xuất** — Viết R1 theo tập gồm 32 đột biến cũ, trong đó đúng 30 `ok` và hai chữ ký đỏ đã ghim. Dẫn đúng điều kiện nền và đối chiếu riêng bốn mỏ neo thay đổi. Phản chứng khóa là thêm lại một trong hai tên đã loại hoặc bỏ một tên có `ok`. Tránh dùng tổng 52 để thay phép đếm riêng từng nhóm.

## BẢNG LỚP

Đã tự đếm các JSON `verdict_lop` trên hai nhánh tiền nhiệm và hai lượt trước của wp2196. Mỗi slug xuất hiện tối đa một lần trong mỗi lượt không approve. Áp kế thừa theo ADR-0069 Q3.

Nguồn lịch sử:

- wp2182 — `3f968075255282e67b861eda6d61583ee4398310`.
- wp2191 — `f180b70b3ecd1dcf1e46c58fafd1316655fb5c9f`.
- wp2196 lượt 1 — `a94ae9d639777906fd87ef09b1a57ff3bc2259d7`.
- wp2196 lượt 2 — `d4501ffacccd4ae5052bef24809897b7ac45cdb9`.
- wp2196 lượt 3 — `79d79444c253851016bc3029f1711536cdd2cd73`.

| `class_slug` | wp2182 | wp2191 gồm kế thừa | Vào wp2196 | L1 | L2 | L3 | Kết quả và phép kiểm đóng lớp |
|---|---:|---:|---:|---:|---:|---:|---|
| `doi-chung-va-do-phu-r1` | 3 | 5 | 2 | 3 | 4 | **5** | F05 · P1. Gắn ID với fixture, kiểm U và bản trùng |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 2 | 3 | 4 | **5** | F06 · P1. Phân lập từng vế kiểm Git |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 2 | 3 | 4 | **5** | F07 · P1. Phân biệt lỗi đo và giết thật, kiểm kết luận |
| `moc-do-va-bo-dem` | 3 | 5 | 2 | 3 | 3 | **4** | F14 · P2. Tái mở, đối chiếu 30/32 và tham chiếu điều kiện |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 2 | 3 | 3 | 3 | Đóng ở lượt 2, chưa thấy hồi quy M1 đúng |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | Phép giao khớp đối chiếu |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | Thuộc wp2192 |
| `ke-thua-lop` | 0 | 1 | 0 | 0 | 0 | 0 | Không đạt ngưỡng kế thừa |

**Tổng cộng 4 finding, 4 lớp mở, 0 P0, 3 P1, 1 P2, 0 P3.** Các biểu hiện cùng cơ chế đã được gom trong từng finding.

## TỶ LỆ HỘI TỤ

| Chuyển tiếp | Lớp mở trước đó U | Lớp ĐÃ VÁ THẬT F | Tỷ lệ |
|---|---:|---:|---:|
| Lượt 1 → 2 | 5 | 2 | 40% |
| Lượt 2 → 3 | 3 | 0 | **0%** |

Lớp `moc-do-va-bo-dem` tái mở không thuộc U của lượt 2 nên không thay mẫu số 3.

**Dừng cứng theo cả hai điều kiện của ADR-0069 Q4.**

- Q4 mục 3 — Ba lớp F05, F06, F07 đã xuất hiện lần thứ năm.
- Q4 mục 4 — Hai chuyển tiếp liên tiếp dưới 50%.

Theo Q3 mục 2, wp2196 phải dừng và tách phần công việc còn lại sang packet kế nhiệm. Không soạn r4, không cấp thêm lượt review để tiếp tục vòng vá này. Các đề xuất phía trên dành cho việc thiết kế phạm vi kế nhiệm.

## TỰ ĐO

Môi trường Linux x86_64, root, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7`. Mọi thay đổi phục vụ mô phỏng đều nằm trong bản sao riêng dưới `/tmp`.

### Mã nền và hiện vật

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check origin/master HEAD` | 0 | Sạch |
| `_spec_merge`, `_kiem_spec_ref` với lease mô phỏng | 0 | 32.502 byte, `None` |
| Ba phép kiểm OID ADR-0053 | 0/128/0 | Khớp điều kiện land trên ref được cấp |
| Ba phép kiểm OID ADR-0055 | 0/128/0 | Khớp điều kiện land trên ref được cấp |
| `python3 "$DO/tt_manh.py" k2g2156_` | 1 | 22/22, 34 lượt, 32 `ok`, hai lỗi cũ |
| `python3 "$DO/k2_canh.py" <thư-mục-rỗng>` | 0 | 30/30, 16/16 đột biến đổi màu |
| `python3 "$DO/k2_giao.py" …` | 0 cả bốn lượt | 0/2.250 lệch phép giao, 446 lệch lệnh gộp |
| `python3 "$DO/k2_lich_su.py" .` | 0 | 150 merge, 51/17/17, 34 OID lệch khớp log |
| Bare Ruff `--no-cache --select F` | 1 | 16 lỗi nền, đúng từng tệp và mã |

Log nền tập trung khác hiện vật ở đường dẫn cảnh báo Python, SHA fixture, giờ UTC và phần `time` do shell ghi thêm. Các kết quả chấm khớp.

Đã chạy lại `k2_canh.py` từ r2. `bo_no_replace` đổi ba ca ở r2 và chỉ đổi `e2_replace` ở r3.

### Ba tệp kỳ vọng

Tôi dựng lại danh sách từ log nền tự chạy, bảng A và ba nguồn đối chứng của kho. Cả ba tệp khớp từng byte.

| Tệp | Số dòng | Diff nền rc | Dòng khác trên nền | Diff mô phỏng r3 rc |
|---|---:|---:|---:|---:|
| `ky_vong_r3_ke.txt` | 154 | 1 | 72 | 0 |
| `ky_vong_r3_do.txt` | 2 | 0 | 0 | 0 |
| `ky_vong_r3_ok.txt` | 52 | 1 | 24 | 0 |

Diff thứ ba trên nền có hai tên thừa và 22 tên thiếu. Cả 54 mỏ neo của mô phỏng đều khớp đúng một lần. Bốn đột biến đổi mỏ neo đều có dòng `ok`.

### Ma trận A1–A24 trên M1 mô phỏng

`KĐĐ` là `KHÔNG ĐO ĐƯỢC`. Cột sau đột biến ghi kết quả CLI thực tế.

| Ca | M1 | Sau đột biến | Đột biến |
|---|---|---|---|
| A1 | 0 | 12 | `bo_ancestry` |
| A2 | 12 | 0 | `chi_hai_dau` |
| A3 | 12 | 0 | `bo_cau_chan` |
| A4 | 12 | 0 | `bo_commit_gop` |
| A5 | 0 | 12 | `bo_ancestry` |
| A6 | 12 | 0 | `chi_blob` |
| A7 | 12 | 0 | `tha_vang` |
| A8 | 12 | 0 | `quay_lai_lenh_gop` |
| A9 | 0 | 12 | `chi_P` |
| A10 | 12 KĐĐ graft | 0 | `bo_kiem_graft` |
| A11 | 12 | 0 | `bo_khong_thay` |
| A12 | 12 KĐĐ biến | 12 KĐĐ kho nông | `bo_kiem_bien` |
| A13 | 12 KĐĐ vắng B | 12 workflow đổi | `bo_kiem_goc` |
| A14 | 0 | 12 | `git_la_thu_muc` |
| A15 | 12 | 0 | `bo_full_tree` |
| A16 | 0 | 12 | `so_voi_h` |
| A17 | 12 | 0 | `so_voi_h` |
| A18 | 12 KĐĐ P | 12 workflow đổi | `bo_kiem_rc_p` |
| A19 | 12 KĐĐ Q | 0 | `bo_kiem_rc_q` |
| A20 | 12 KĐĐ OID P | 0 | `bo_kiem_oid_p` |
| A21 | 12 KĐĐ OID Q | 0 | `bo_kiem_oid_q` |
| A22 | 12 KĐĐ thư mục chung | 12 workflow đổi | `bo_kiem_thu_muc_chung` |
| A23 | 12 KĐĐ `ls-tree` B | 12 workflow đổi | `bo_kiem_rc_ls_tree` |
| A24 | 0 | 12 KĐĐ blob tại tip | `bo_full_tree_tip` |

A18–A23 đều ghi đúng một lời gọi Git khớp ở bước 5b, cả trước và sau đột biến chỉ định.

### Phản chứng M1 bổ sung

| Đồ thị | Kết quả |
|---|---|
| Workflow từ tệp thành thư mục ở U rồi khôi phục tại M | 12, chặn đúng |
| Cùng đồ thị nhưng U đã là tổ tiên H | 0, đạt đúng |
| Hai nhánh gộp chéo, commit gộp phụ thay workflow | 12, chặn đúng |
| Đặt H bao gồm commit gộp phụ đã thay workflow | 0, đạt đúng |
| Đồ thị sạch | 0 |
| 13 biến môi trường rỗng | 13/13 bị từ chối trước Git |

### Sáu điều kiện và khả năng phân biệt

| Biến thể độc lập | Ba diff | Nền | Lượt | Tổng lỗi |
|---|---|---:|---:|---:|
| M1 đối chứng | 0/0/0 | 46/46 | 54 | 2 |
| F05 — gán nhầm cả hàm ca | 0/0/0 | 46/46 | 54 | 2 |
| F05 — sai shallow file và mất tệp trùng | 0/0/0 | 46/46 | 54 | 2 |
| F06 — bỏ kiểm biến rỗng và số dòng | 0/0/0 | 46/46 | 54 | 2 |
| F07 — tóm tắt thiếu K7 sai | 0/0/0 | 46/46 | 54 | 2 |

Cả năm lượt đều trả rc 1. Phần log gồm bản kê, các dòng `ok` và `ĐỎ` liên quan, tổng nền, tổng lỗi và `TT_MANH` có cùng SHA-256:

`d4231587b022658a1f8e586630e19f6855999cd81a6bcb647bd12d1192d42f6a`

### R1–R3

- **R1 — failed.** Có đủ 22 ca cũ, 30 đột biến cũ `ok`, hai lỗi cũ nguyên văn. Mâu thuẫn số đếm tại F14 và các đường xanh giả F05–F07 còn mở.
- **R2 — đo được trên mô phỏng.** Hai tệp, 212 dòng thêm, 12 dòng xóa, `git diff --check` rc 0. Ruff giữ nguyên F841 = 3 ở mã sản phẩm và F401 = 8, F541 = 2, F811 = 3 ở mã test. Thêm biến thừa làm F841 tăng lên 4. Thêm khoảng trắng cuối dòng làm `git diff --check` trả 2. Thử vượt lên 462 dòng thêm và thêm tệp thứ ba đều phát hiện được. Kích thước H thi công thật chưa đo được.
- **R3 — đo được đường kiểm.** Classifier trả `chay` cho hai tệp dự kiến. Fixture job `gate-packet-loop (ubuntu-latest)` hợp lệ trả 0, job `skipped`, `failure`, vắng hoặc sai SHA đều trả 12. Bộ gom thiếu hiện vật trả 1. CI PR thật chưa chạy.

### Windows và M9

Theo thứ tự ADR-0060 M3:

1. Không thuộc làn lưu trữ M8 vì diff chứa `ops/specs/**`.
2. Khớp điều kiện mã Python thêm dòng chứa `subprocess` và `pathlib`. Dừng tại bước này.

**Windows `required`.** Hàm `_phan_loai_windows` trả `required`. Hàm `_cham_m9` trả `True` vì diff chạm `ops/**/*.py`. Hai tệp dự kiến thi công cũng thuộc `.claude/dev/**`.

Không có lời miễn. Windows native và full mutant audit nằm ngoài lượt review đặc tả này.

### Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh và băm, phép giao, lịch sử, 30 ca mô phỏng Git, 24 ca M1 đối chứng, 22 đột biến mới, tái dựng ba tệp kỳ vọng, kiểm schema verdict |
| `failed` | F05, F06, F07, F14. Bare Ruff nền rc 1. Lượt tập trung nền và đối chứng rc 1 với hai lỗi cũ |
| `skipped` | Không có ca bị bỏ qua trong các lượt tập trung đối chứng |
| `not_run` | Windows native, full mutant audit, selftest trọn bộ, CI PR, CI master |
| `not_measured` | Freshness GitHub ngoài refs được cấp, OID `f99f9a6` vắng trong clone, model/effort từ receipt hoàn tất, gate trên H thi công chưa tồn tại |

## Verdict và kiểm tra cuối

Đã ghi `/tmp/wp2196-d3/dac_ta-3.json`.

SHA-256 của verdict là `f6b796134feb2b593b6e374acb0d83f3ee059505d10d22f4b450802d023e17bb`.

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2196-d3/dac_ta-3.json --truoc ops/specs/wp2196/review/verdict_lop/dac_ta-2.json
```

```text
kiem-verdict HỢP LỆ: wp2196 dac_ta-3 ket_luan=changes_requested
rc=0
```

HEAD, tree và băm đặc tả giữ nguyên ở lần kiểm cuối. Tracked, untracked, ignored, index và working diff không có thay đổi quan sát được. Đã dọn các bản sao và script mô phỏng. `/tmp/.git` là điểm gắn `tmpfs` chỉ đọc có sẵn từ đầu, vẫn rỗng. Không tạo repository tại `/tmp`, không đăng lên GitHub.

KET_LUAN: request_changes
