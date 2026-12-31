# REVIEW ĐẶC TẢ wp2232 r2 — Lượt 2

**Đề nghị `request_changes`.** Còn một finding P2 và một finding P3. M1, A1–A20 và tám điều kiện nghiệm thu tập trung đều đạt trên bản mô phỏng tại base được giao.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Mức | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F47 | P2 | **VÁ HỜ** | Đã khắc phục việc đọc nhầm log và tự so kỳ vọng. Tuy nhiên, hai phản chứng mới vẫn qua phép đo trước lease, trong đó một trường hợp khiến R1 thất bại sau M1. |
| F48 | P3 | **VÁ SINH LỖI MỚI** | Ba biểu hiện cũ đã được sửa. Bảng mục 7 lại gán phép đo mới của r2 cho r1. |

### F47 — Kiểm lại hai biểu hiện cũ

Tôi chạy nguyên văn khối lệnh dòng 31–35 trên các bản sao riêng, với `core.abbrev=7`. Mỗi bản thay đổi được cố định thành commit cục bộ trong bản sao để `HEAD` và nội dung đo khớp nhau.

| Nền thử | Ca đạt | Đột biến/lượt | `NEN_LECH` kê/đỏ/ok | `cmp` kê/đỏ/ok |
|---|---:|---:|---:|---:|
| `a1d97f0` sạch | 22/22 | 37/37 | 87/0/34 | 0/0/0 |
| Áp patch đóng băng `wp2195` | 22/22 | 37/37 | 87/0/34 | 0/0/0 |
| Đổi tên ca `a3_kho_nong` | 22/22 | 37/37 | 87/0/34 | **1/0/0** |
| Bỏ `bo_full_history` | 22/22 | 36/36 | 85/0/33 | **0/0/0** |
| Mở rộng mỏ neo `bo_kiem_duong_dan_wf` | 22/22 | 37/37 | 87/0/34 | **0/0/0** |

Cả năm bản đều cho `git diff --quiet` rc 0 trên hai đường dẫn được kiểm, `tt_manh.py` rc 0 và `dung_ky_vong.py` rc 0.

Hai biểu hiện cũ đã được xử lý đúng. Script sinh kỳ vọng đọc log mới cạnh bản sao trong `$T`. Phép so từng byte bắt được phản chứng đổi tên dù số đếm giữ nguyên.

Hai dòng cuối cho thấy lớp nguyên nhân còn mở.

### F48 — Kiểm lại ba biểu hiện cũ

| Biểu hiện | Kết quả tự đo |
|---|---|
| Tác động của `wp2195` | Đúng SHA256 và patch-id. `git apply --check` và `git apply` rc 0, diff +282/−7. Nền 22/22, 37/37, ba `cmp` rc 0. |
| Base của `tt_manh_nen.log` | Log ghi giờ, không ghi SHA base. Bảng mục 9 quy nguồn đúng về `a1d97f0`. SHA ở dòng `gate XANH` thay đổi theo fixture khi chạy lại. |
| Phân loại `don_g.log` | `don_g.sh` dùng lệnh shell giả. Chạy lại bảo toàn rc 0/1/12, không để lại thư mục theo cách mới, cách cũ còn một thư mục. |

Ba biểu hiện này đều đã đóng. Biểu hiện mới nằm ở mục 7, trình bày bên dưới.

### Kiểm mục sổ lượt 1 theo ADR-0069 Q6

Đã đọc trực tiếp [mục sổ 8261532139](https://github.com/ducthangho/tra-luat/issues/2232#issuecomment-8261532139) và [bản chiếu 8261526524](https://github.com/ducthangho/tra-luat/issues/2232#issuecomment-8261526524).

| Vế | Kết quả |
|---|---|
| Q6.1 | Đạt. Cắt đúng chữ ký ADR-0067 một lần, còn một khối YAML. Đủ 12 khoá, đúng kiểu, hai băm có nháy kép, nguồn vai `review` khớp. |
| Q6.2 | Đạt. Đủ E1–E5, từng giá trị `khong`. |
| Q6.3 | Đạt. Hai `ket_qua` mang đúng hai slug, cùng `loai=dac_ta luot=1`. |
| Q6.4 | Đạt. `17:51:33Z ≤ 17:55:03Z < 18:14:36Z`, ngày 31-12-2026. `updated_at` bằng `created_at`. |
| Q6.5 | Đạt. Đọc lại toàn bộ hai comment của Issue, không có dòng bác hợp lệ. |

**Mục sổ đạt 5/5 vế**, neo được cả hai lớp của lượt 1.

## FINDINGS

### F47 — P2 — `doi-chung-va-do-phu-r1`

**Phép đo trước lease vẫn có thể cho qua một base làm mất hiệu lực của thiết kế đột biến.**

**Vị trí** trong `ops/specs/wp2232.md` dòng 28–45, 288–294, 360–370 và 460–463. Mã liên quan ở `ops/specs/wp2232/do/dung_ky_vong.py` dòng 19–26 và `tt_manh.py` dòng 13–23.

Ba tệp kỳ vọng bảo toàn tên ca, tên đột biến, đích, đối chứng và kết quả `ok` được chọn. Chúng không bảo toàn nội dung `tim`, `thay` của đột biến. Hai đột biến dự kiến xoá còn bị loại ngay khi dựng kỳ vọng.

#### Biểu hiện 1 — Mỏ neo thứ năm thay đổi mà cả ba `cmp` vẫn xanh

Trên bản sao của `a1d97f0`, tôi sửa đúng một dòng tại `packet_loop_test.py:23214`, trong bộ đăng ký `k2g2156_bo_kiem_duong_dan_wf`.

Giữ nguyên tên, ca đích và phép biến đổi `if not _duong_dan_wf_hop_le(wf):` thành `if False:`. Nối vào cả `tim` và `thay` cùng phần đuôi nguyên văn của dòng đó và dòng kiểm kho nông ngay sau nó.

```python
'\n    if (0, b"false\\n") != _git_do(root, "rev-parse", "--is-shallow-repository"):'
```

Diff +1/−1. Mỏ neo xuất hiện đúng một lần trên mã nền. Phép biến đổi vẫn giết đúng ca cũ.

| Phép đo | Kết quả |
|---|---|
| `git diff --quiet` theo đầu đặc tả | rc 0 |
| `tt_manh.py k2g2156_` | rc 0, 22/22, 37/37 |
| `dung_ky_vong.py` | rc 0, 87/0/34 |
| Ba `cmp` | 0/0/0 |
| Ba diff trực tiếp mục 5 trên nền | 87/0/34 dòng lệch |
| M1 mô phỏng, riêng ca đích | rc 1, nền 1/1, một đột biến, 0 lượt |
| M1 mô phỏng, toàn nhóm | **rc 1, nền 41/41, 67 đột biến, 66 lượt** |

Kết quả khi chạy toàn nhóm trên M1:

```text
ĐỎ  đột biến k2g2156_bo_kiem_duong_dan_wf: không tìm thấy mỏ neo [...]
TỔNG: 1 lỗi
TT_MANH: rc=1 ca=41 dot_bien=67 luot=66
```

Ba diff của mục 5 lần lượt trả **0/1/1**. Dòng `ok` thiếu đúng `k2g2156_bo_kiem_duong_dan_wf`.

M1 bắt buộc thêm `sach=True` vào lời gọi kiểm kho nông. Mỏ neo vừa đo vì vậy mất hiệu lực. Mục 4 chỉ cho đổi bốn đột biến được nêu tên và yêu cầu giữ nguyên các đột biến khác. Executor sẽ gặp một yêu cầu nghiệm thu không thực hiện được trong phạm vi đã giao.

#### Biểu hiện 2 — Hai đột biến dự kiến xoá bị che khỏi phép đo

Tôi xoá riêng dòng đăng ký `bo_full_history` tại `packet_loop_test.py:23218` trên bản sao mới của base, diff +0/−1.

Kết quả:

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=22 dot_bien=36 luot=36
NEN_LECH ke dong=85 rc=1
NEN_LECH do dong=0 rc=0
NEN_LECH ok dong=33 rc=1
```

Cả ba `cmp` vẫn rc 0 vì `dung_ky_vong.py` loại sẵn `bo_full_history` và `bo_rev_list_wf`. Điều kiện dòng 37–39 không yêu cầu kiểm `37/37`.

Như vậy phép đo cho qua một nền đã hết khớp với lời khai 37 đột biến, 87/0/34 và yêu cầu xoá đúng hai đột biến.

#### Gợi ý vá và phép kiểm đóng lớp

- **Vị trí** — Khối trước lease và các lời dẫn tới nó tại mục 7, mục 8.
- **Cách vá** — Giữ ba `cmp` hiện tại, bổ sung so tập đầy đủ các bộ `(tên, tim, thay, đích)` của `k2g2156_` giữa base đã review và base lúc cấp lease. Kiểm cả hai đột biến dự kiến xoá. Có thể dùng API `MUTANTS` hiện có và lệnh Python tại chỗ.
- **Ca khoá** — Base gốc và patch `wp2195` phải đạt. Đổi tên ca, bỏ một đột biến dự kiến xoá hoặc mở rộng mỏ neo qua dòng M1 sửa đều phải bị phát hiện.
- **Rủi ro** — So nguyên tệp test sẽ chặn cả thay đổi hợp lệ của `wp2195`. Giới hạn phép so vào các bộ đột biến liên quan.

Tôi đã thử phép so bổ sung bằng cách tuần tự hoá `MUTANTS` của nhóm theo tên đã sắp xếp rồi `cmp`.

| Bản thử | Rc so nội dung đột biến |
|---|---:|
| Base gốc | 0 |
| Patch `wp2195` | 0 |
| Đổi tên ca | 1 |
| Bỏ `bo_full_history` | 1 |
| Mở rộng mỏ neo | 1 |

Đây là lỗi của phép đo trước lease mới ở `wp2232`. Không cần thay giàn test thuộc #2201.

### F48 — P3 — `moc-do-va-bo-dem`

**Bảng kế thừa gán cách sửa của r2 cho r1.**

**Vị trí** trong `ops/specs/wp2232.md` dòng 394–398.

Cột cuối mang tiêu đề `r1 xử thế nào`. Ô của lớp `doi-chung-va-do-phu-r1` ghi rằng phép đo trước lease chạy vô điều kiện và `cmp` từng byte.

Tự đối chiếu bằng hai lệnh:

```bash
git show fb2a455:ops/specs/wp2232.md
git diff fb2a455 HEAD -- ops/specs/wp2232.md
```

- r1 dòng 25–27 chỉ yêu cầu đo lại khi mã nền thay đổi, rồi so số ở mục 5.
- r1 không có `cmp` trong đặc tả. Ô tương ứng của bảng mục 7 là dấu gạch ngang.
- r2 mới thêm khối đo vô điều kiện và thay nội dung ô ấy, giữ nguyên tiêu đề cột của r1.

Đây là lời khai sai về revision xuất hiện của phép kiểm. Nó thuộc cùng cơ chế quy nguồn đã ghi ở F48 và lịch sử F39 của `wp2217`.

**Gợi ý vá và phép kiểm đóng lớp**

- Đổi tiêu đề cột thành `Cách xử lý trong revision hiện hành` hoặc ghi riêng revision của từng thay đổi.
- Quét cả mười dòng theo cùng cách quy nguồn.
- Đối chiếu mỗi lời khai lịch sử với blob của revision được nêu. Riêng khối `cmp` phải quy về r2.
- Tránh gắn cứng tiêu đề với một revision nếu bảng tiếp tục được cập nhật ở revision sau.

Không có finding mới cần cấp mã F49.

## BẢNG LỚP

Đã tự đếm từ bảng mục 7 của `wp2217` r3 và ba bản ghi `dac_ta-{1,2,3}.json` tại `545aa182bbfcbad125c62a2ca881fdfc21cfa8cf`.

Lượt 1 của `wp2217` có F46 và F39, lượt 2 có F39, lượt 3 approve không có finding. Cả mười số đếm kế thừa của mục 7 đều khớp ADR-0069 Q3.

| `class_slug` | Sau wp2217 | Vào wp2232 | Sau L1 | Sau L2 | Trạng thái |
|---|---:|---:|---:|---:|---|
| `phan-chung-kiem-tra-chung` | 2 | 2 | 2 | 2 | Không phát sinh |
| `moc-do-va-bo-dem` | 4 | 2 | 3 | **4** | F48 P3 mở, 1 biểu hiện mới |
| `doi-chung-va-do-phu-r1` | 2 | 2 | 3 | **4** | F47 P2 mở, 2 biểu hiện |
| `don-thu-muc-tam` | 2 | 2 | 2 | 2 | Không phát sinh |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | 2 | Không phát sinh |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | Không phát sinh |
| `muc-tieu-va-pham-vi` | 3 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | 2 | Không phát sinh |

**Tổng cộng 2 lớp mở, 2 finding, 3 biểu hiện.** Không có lớp mới hay lớp tái mở. Nguồn lượt trước là `fb2a4551354843ae3634cd4eb58404464fb883e5`, nguồn lượt này là `c18380bd6e0b4a8883047e19c3fedfedf3581d97`.

### Hội tụ và điều kiện dừng

- `|U| = 2`, `|F| = 0`. Tỷ lệ hội tụ **0/2 = 0%**.
- Đây là chuyển tiếp đầu tiên của `wp2232`. Chưa đủ hai chuyển tiếp liên tiếp dưới 50%.
- Cả hai lớp đạt lần xuất hiện thứ tư. Theo ADR-0069 Q4, phiên điều phối phải dừng vá để xét lại cách làm và ghi mục sổ mới cho lượt này.
- Nếu một trong hai lớp xuất hiện lần thứ năm thì chạm dừng cứng theo Q4.
- Giữ nguyên chốt `finding_id` lặp hai lần nếu đi đường state. Tôi chưa xác minh packet đang dùng đường state đó.
- Đã dùng hai lời gọi review đặc tả trên hai revision, trong đó r2 dùng 1/2 lời gọi. Đã review 2/3 revision theo Q2.

Hai dòng cần neo trong mục sổ mới:

```text
lop=doi-chung-va-do-phu-r1 loai=dac_ta luot=2
lop=moc-do-va-bo-dem loai=dac_ta luot=2
```

## TỰ ĐO

### 1. Định danh và phạm vi

| Trường | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2232-spec-r1` |
| `reviewed_sha` | `c18380bd6e0b4a8883047e19c3fedfedf3581d97` |
| Tree | `61524ad9e7a55ea2cac3841e7d6c3f6959913ff0` |
| Base sản phẩm | `a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43` |
| Tree base | `d2c0d2d1b6704c5560d6b778009780ca23e4dfb0` |
| Blob đặc tả | `fbfe3ef013c5d0867fab63c3267d858443724aa5` |
| SHA256 wp2232 r2 | `af9123c9da8170b4d4a2ffe52469d25e4ea32eaca3ad88e83e3a6b162b9b513b` |
| SHA256 wp2217 r3 | `c710ed5c230e1824eeb8e8dcf3e35359437c22d5e9a3c7ab94234adad11ca689` |
| Review Class | `sensitive`, E5, khớp classifier |
| Generation | Chưa cấp lease |
| Reviewer | `openai_codex`, họ `openai` |
| Execution surface | `codex_cli` 0.180.0 |
| Transport | `machine/local` |
| Run | `57ac389e` |
| Session | `01a2cd45-3c60-7c31-b337-251fb9105b03` |
| Model và effort thực sự phục vụ | `KHONG_DO_DUOC` |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |
| Sandbox | `workspace-write`, mạng hạn chế, review chỉ đọc |

Đã kiểm băm trước khi đọc đặc tả. Blob tại HEAD và bản trong checkout khớp. H1, header, YAML và `packet_issue` thống nhất. Đủ 23 ID nghiệm thu.

Write set dự kiến gồm đúng hai tệp dưới `.claude/dev/`, là `packet_loop.py` và `packet_loop_test.py`.

Hai OID land của ADR-0053 và ADR-0055 đều qua ba phép kiểm, với rc tương ứng 0/128/0.

### 2. Đối chiếu lời khai chỉ đổi theo base

| Lệnh | Rc | Kết quả |
|---|---:|---|
| `git diff --no-index <(git show HEAD:ops/specs/wp2217.md) <(git show HEAD:ops/specs/wp2232.md)` | 1 | Có khác biệt như dự kiến |
| `git diff --name-status 545aa18:ops/specs/wp2217/do HEAD:ops/specs/wp2232/do` | 0 | 12 dòng, gồm 3 D, 2 A, 7 M |
| `git diff fb2a455 HEAD` | 0 | Đặc tả, log trước lease và hồ sơ review lượt 1 |
| `git diff --check 545aa18 HEAD` | 0 | Sạch |
| `git diff --check fb2a455 HEAD` | 0 | Sạch |

Giữa `f99f9a6` và `a1d97f0`, `packet_loop.py` và `packet_loop_test_manh.py` không đổi. `packet_loop_test.py` đổi 286 thêm, 37 xoá.

Các số phụ thuộc nền đã cập nhật đúng. Không còn yêu cầu 64 đột biến, 62 tên `ok`, 30 đột biến cũ đạt hoặc hai dòng ĐỎ trong nghiệm thu hiện hành.

M1, bảng A1–A20, ranh giới bảo đảm, R3 thu hẹp và luật hội tụ giữ nguyên về nội dung. Ngoài phần cập nhật nền còn có thay đổi về Mission, kế nhiệm, lịch sử lớp và quy trình trước lease.

[Issue #2232](https://github.com/ducthangho/tra-luat/issues/2232) ghi base lúc mở là `3e6a64e`. Tôi dùng đúng base `a1d97f0` được giao và xác minh hai mốc không khác nhau trên ba tệp mã liên quan.

Đã kiểm khớp cả 13 băm lịch sử của các revision trước trong mục 10.

### 3. Nền và ba tệp kỳ vọng

Chạy `python3 "$DO/tt_manh.py" k2g2156_` trên clone sạch của `a1d97f0`.

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=22 dot_bien=37 luot=37
```

| Phép đo | Rc | Kết quả |
|---|---:|---|
| `tt_manh.py` | 0 | 37 tên `ok`, 0 ĐỎ |
| Diff kê | 1 | 87 dòng lệch, 4 thừa và 83 thiếu |
| Diff ĐỎ | 0 | Rỗng, `ky_vong_do.txt` đúng 0 byte |
| Diff `ok` | 1 | 34 dòng lệch, 2 thừa và 32 thiếu |
| `dung_ky_vong.py` | 0 | 41/67/67/67 |
| Ba `cmp` | 0/0/0 | Khớp từng byte |

Hai diff rc 1 đúng màu dự kiến trên nền chưa áp M1.

### 4. M1 và A1–A20

Tôi dựng M1 trên bản sao tạm của mã base, điều chỉnh `_c1106`, thêm 19 ca, bổ sung `phai2` cho A17, dựng 32 đột biến mới và đổi bốn mỏ neo theo mục 4. Các ca sử dụng `_k2g_chay` và bộ chấm hiện hành.

| Ca | Lượt con | Kết quả |
|---|---:|---|
| A1, A4, A8, A14, A16, A19, A20 | 9 | rc 0, đủ chuỗi đạt, vắng `K2 CI` |
| A2, A3, A5–A7, A9–A11, A13, A15, A17, A18 | 18 | rc 12, đủ `K2 CI` và `tệp workflow đã đổi trên master` |
| A12 | 1 | rc 12, đúng chuỗi `vắng tại base.sha` |

**28/28 lượt con đạt. 42/42 cặp đột biến–ca đích đổi màu**, trên 70 lượt con dưới đột biến.

Các phân biệt đã kiểm riêng:

- A9 phân biệt đúng graft cục bộ, worktree liên kết và biến thừa kế.
- A10 phân biệt thay cây với thay cha, gồm việc bỏ môi trường sạch riêng tại P, Q và `ban(C)`.
- A11 và A13(ii) mất đúng `phai2` khi đột biến gây kết luận khác dù rc vẫn 12.
- A14–A15 đảo kết luận dưới `goc_khong_sach` ở lượt thay B.
- A18 mất dòng K2 dưới đột biến chọn sai kho, dù K0 vẫn có thể chặn.
- A19 chết tại `ls-remote` dưới các đột biến chỉ số cấu hình. A20 sống khi giữ chỉ số 0 và chết khi đặt sai `COUNT=0`.

Mô phỏng đầu tiên của tôi gặp lỗi dựng A5 khi checkout lại nhánh `pr` sau đổi mode bằng `update-index`. Tôi giữ checkout tại `master` cho riêng A5 và dựng lại trên bản sao mới. Kết quả trên lấy từ lượt đã sửa cách dựng fixture.

Đối với PR #2221, ba đột biến mới và bốn đột biến đổi mỏ neo đều giết đúng ca đích. Cả 67 mỏ neo trên bản mô phỏng đều xuất hiện đúng một lần. Không thấy xung đột với mặc định mới của `_k2g_copy_run`.

### 5. Tám điều kiện mục 5 và R1

| Điều kiện | Kết quả trên M1 mô phỏng tại `a1d97f0` |
|---|---|
| (a) | Diff kê rc 0. Đủ 41 ca, 67 đột biến, 67 dòng đối chứng, 0 đối chứng vắng. |
| (b) | Diff ĐỎ rc 0, rỗng. |
| (c) | Diff `ok` rc 0, đủ 67 tên. |
| (d) | `nền: 41/41 đạt · BỎ QUA: 0` |
| (e) | `TỔNG: ĐẠT` |
| (f) | `TT_MANH: rc=0 ca=41 dot_bien=67 luot=67` |
| (g) | rc 0, 19/19 ca, 31/31 đột biến, diff tên rc 0. |
| (h) | `DOI_CHUNG: rc=0 nen=SONG,SONG dot_bien=SONG,GIET` |

R1 đạt trên base hiện tại với đủ 22 ca cũ và 35 tên `ok` cũ.

Phân hoạch của `packet_loop_test_manh.py` trên mô phỏng gồm 16 mảnh và đúng 41 ID K2. Giới hạn quan sát của R3 được khai đúng ở mục 8 điểm 7.

### 6. Đo lại hiện vật và lease

| Phép đo | Rc | Bằng chứng |
|---|---:|---|
| `k2_lich_su.py . 150` | 0 | 150 commit, 49/15/15, 34 lệch, khoảng dài nhất 673 |
| So log lịch sử | 0 | Khớp toàn bộ 34 SHA sau khi loại thời lượng và metadata |
| `doi_chung.py --tu-kiem` | 0 | 8/8 |
| Đối chứng thật và đảo vai | 0/1 | Đúng hai kết luận mong đợi, khớp log sau khi loại giờ và chú thích |
| `k2_giao.py` | 0 cả bốn lượt | 2.250 bộ, phép giao lệch 0, cách cũ lệch 446 |
| `moi_truong_sach.sh` | 0 | Khớp chín cơ chế đã khai |
| `don_g.sh` | 0 | Bảo toàn rc, dọn đúng thư mục |
| `git apply --check` và `git apply` patch `wp2195` | 0/0 | +282/−7, khớp SHA256 và patch-id |

Dịch vụ ký commit của môi trường không khả dụng trong sandbox. Các commit fixture tạm được dựng với cấu hình Git toàn cục cô lập, theo cách của bộ test.

Đã dựng lại tập 211 nhánh từ các ref được cung cấp, loại nhánh đặc tả chưa push và ghim `master` tại base được giao. So ref với remote cục bộ trả rc 0.

- `ai-dang-giu .claude/dev/packet_loop.py` trả rc 0, `NGƯỜI_GIỮ 0`.
- `ai-dang-giu .claude/dev/packet_loop_test.py` trả rc 11, `NGƯỜI_GIỮ 1: wp2195-r3-g1-google_antigravity`.

Lease tại `bd4d08b9e1da7b32b40455c1a8b14a596939de20` khớp revision, generation, write set và thời hạn đã khai. Việc chờ nhả lease là đúng.

### 7. Windows và trạng thái gate

**Windows — `required` theo ADR-0060 M3.**

1. Bước 1 không khớp vì phạm vi `ops/specs/**` không thuộc làn lưu trữ M8.
2. Bước 2 khớp vì diff đầy đủ của đặc tả chứa `*.sh`, đồng thời write set sản phẩm thuộc `.claude/dev/**`. Dừng phân loại tại đây.

`full_mutant_audit` thuộc diện bắt buộc theo M9 khi xét merge mã.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, đếm lớp, Q6, đo nền, M1 mô phỏng, A1–A20, tám điều kiện tập trung, R1 trên base hiện tại, kiểm verdict có tiền nhiệm |
| `failed` | Hai phản chứng F47. Ruff nền rc 1 với đúng 16 lỗi đã khai. Lệnh kiểm verdict thiếu tiền nhiệm rc 12. |
| `skipped` | 0 ca nền trong các lượt tập trung thành công |
| `not_run` | Windows, full mutant audit, selftest đầy đủ, CI thực, R2 và R3 trên head sản phẩm, Ruff delta của mã thi công |
| `not_measured` | Tập ref GitHub lịch sử lúc 17:15Z, SHA tương lai sau land `wp2195`, model/effort phục vụ, rc launcher và băm stdout cuối của launcher |

Ruff nền được đo bằng `python3 -m ruff check --no-cache --select F --output-format concise` trên hai tệp. Kết quả F841 = 3, F401 = 8, F541 = 2, F811 = 3.

Các giới hạn #2197, #2201 và R3 được giữ theo quyết định chủ kho. Không yêu cầu chạy Windows hoặc full mutant audit trong review đặc tả này.

### 8. Tính toàn vẹn checkout

HEAD, tree, băm đặc tả, danh sách index và băm nội dung ignored đầu/cuối khớp. `git diff --quiet` và `git diff --cached --quiet` đều rc 0. Không có tệp untracked mới.

Đã dọn toàn bộ bản sao và script tạm của lượt review. `/tmp/.git` là mount tmpfs chỉ đọc có sẵn, vẫn rỗng. Không đăng GitHub, không cấp lease, không gọi LIVE.

## VERDICT

Đã ghi `/tmp/wp2232-d2/dac_ta-2.json`, schema `verdict_lop.v1`, 2.732 byte.

SHA256 `1722443128f2f3c1cebe491c1e8b9169f80f8e6f86dada974d59aebdb01adfe7`

Lệnh nguyên văn trong yêu cầu:

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2232-d2/dac_ta-2.json
kiem-verdict: lượt hiện tại: luot 2 cần --truoc (tệp lượt liền trước cùng loai)
rc=12
```

Kiểm lại theo hợp đồng của validator cho lượt 2:

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2232-d2/dac_ta-2.json --truoc ops/specs/wp2232/review/verdict_lop/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2232 dac_ta-2 ket_luan=changes_requested
rc=0
```

F47 P2 còn mở, chưa đủ điều kiện approve theo ADR-0060 M1. F48 P3 cần sửa và xác nhận lại cùng lớp quy nguồn.

KET_LUAN: request_changes
