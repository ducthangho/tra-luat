# REVIEW ĐẶC TẢ — wp2045 r3, lượt 3

**Yêu cầu sửa. Còn 3 finding mở, gồm 0 P0, 0 P1, 2 P2 và 1 P3.**

Bản thử M1/M2 đạt N1–N6 trên Linux. Tuy nhiên, khối đo vẫn có thể công nhận lượt gặp lỗi thiết lập, sử dụng hàm của revision cũ và nhận diện sai lỗi Ruff.

Lớp `do-nen-khong-truyen-loi` đã xuất hiện lần thứ năm. **Dừng cứng và tách packet theo ADR-0069 Q4.3 và Q3.2.**

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2045-spec-r1` |
| `reviewed_sha` | `964020a5c7ddcb50f1e5a168b96ffc13283b6555` |
| Tree | `d85830087e0c037928d1cb99427b661c0c1962e8` |
| Base đo | `567f97b39007abead3470b6d8f01b8d7d1872129` |
| Đặc tả | `ops/specs/wp2045.md`, revision 3, `proposed` |
| Blob | `23d355dfcca3ef9deac5188b3b5af85023d3f907` |
| SHA-256 | `6125c9002784c874c3b1b402bef7717d02385bddaa30b3a7a7554749b16432d2` |
| Review Class | `sensitive`, classifier xác nhận |
| Write set mã | `.claude/dev/agy_route_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Run ID | `3dd208d8f25d4c309d663971a078d7e0` |
| Model, effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, giữ checkout review chỉ đọc |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |

Blob Git và bản local khớp băm trước khi đọc và sau review. Đặc tả chưa đóng băng, chưa có lease hoặc generation thi công.

### Kiểm dòng khai

| Dòng | Kết quả |
|---|---|
| 4 — ADR-0055 | Đúng một dòng, không có ADR-0052, ba phép kiểm OID trả `0/128/0` |
| 5 — ADR-0053 | Đúng một dòng, ba phép kiểm OID trả `0/128/0` |
| 6 — ADR-0069 | Đúng nguyên văn, không mang OID |
| ADR-0060 | Áp mặc định theo ADR-0062 |
| `_spec_merge` | Đọc đúng nguồn ghim OID và khớp SHA-256 |

Đã kiểm trên lịch sử không shallow và `origin/master` của snapshot được giao. Chưa xác minh độ mới của remote GitHub.

### Windows theo đúng thứ tự ADR-0060 M3

| Phạm vi diff | Bước đầu khớp | Windows | M9 |
|---|---:|---|---|
| `34c8384` → HEAD | 3 | `not_required` | Không |
| `cefda3e` → HEAD | 3 | `not_required` | Không |
| `a49175e` → HEAD | 3 | `not_required` | Không |
| Base → H thử | 2 | `required` | Có |

Bước 1 không khớp vì `ops/specs/**` nằm ngoài làn lưu trữ M8. Đã gọi `_phan_loai_windows` và `_cham_m9` trên cả bốn phạm vi.

**Chốt cho PR mã là `required`**, do chạm `.claude/dev/**`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `cefda3e947fbbba91704d3d9671a2784131b30fc`, bản ghi `dac_ta-2.json` và stdout tương ứng.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| D1-F3 | **VÁ HỜ** | Các lỗi `grep`, Git, `stat`, `sed -i` đã bị chặn. Tuy nhiên, lỗi mở `/dev/null` vẫn sinh `DAC_CHAN`, và `sed -n` trả 2 vẫn cho output N2 giống hệt lượt chuẩn. |
| D2-F15 | **VÁ SINH LỖI MỚI** | Hai lượt Ruff xen kẽ không trộn JSON. Khi thiếu nguồn đặc tả, Bash mới vẫn sử dụng được hàm r2 kế thừa, chạy Python thật và cho đủ dấu hiệu N1. |
| D1-F14 | **VÁ HỜ** | Đã bắt F541 đổi thành F821 và F541 nhân đôi. Nhưng `splitlines()` vẫn có thể gắn F541 mới ở dòng 714 vào câu nguồn cũ, khiến `diff` trả 0. |
| D2-F16 | **ĐÃ VÁ THẬT** | Clone dưới `umask 0077` có mode ban đầu `0600`, được chuẩn hóa thành `0644`, đạt 23/23 và 95/95. `cmp` với `u077.txt` trả 0. Mục 6a đã phân nhóm đúng. |

Tổng cộng **1 ĐÃ VÁ THẬT, 2 VÁ HỜ, 1 VÁ SINH LỖI MỚI**.

## 3. FINDINGS

### D1-F3 — P2 — `do-nen-khong-truyen-loi`

**Vị trí** `ops/specs/wp2045.md:124–136,140–153,193–204,360`.

Khối đo vẫn có hai đường làm mất lỗi thiết lập. Cả hai đều vượt qua quy tắc tính lượt.

#### Biểu hiện A — `DAC_CHAN` không chứng minh được lỗi DAC

Dòng 143 xử lý mọi thất bại của `( >>tệp ) 2>/dev/null` như một lần bị DAC từ chối.

Tôi dùng vỏ thay thế hợp lệ, hạ giới hạn descriptor xuống 3 riêng trong phép dò, rồi phục hồi trước khi `exec python3`. Chuyển hướng `/dev/null` thất bại trước khi mở helper.

Kết quả với bộ test thật:

```text
mode=444
vo=env BASH_ENV=/tmp/wp2045-d3/fd-control.env bash
bash: line 1: /dev/null: Too many open files
DAC_CHAN
agy_route tests: 23/23 ca QUA · 95/95 dot bien GIET
rc_python=0
rc_bash=0
```

Lượt này thỏa quy tắc dòng 124–130 và N2.

Đối chứng riêng trên cùng tệp ghi được `0644` cho kết quả:

| Điều kiện | Dấu hiệu | rc |
|---|---|---:|
| Bình thường | `VUOT_DAC` | 3 |
| Hết descriptor | `DAC_CHAN` | 0 |

Dấu hiệu dương hiện tại có thể xuất hiện khi chưa thử mở helper.

#### Biểu hiện B — mất mã thoát của tiến trình trích khối

Tôi cho `sed` thật đọc thêm một nguồn không tồn tại sau khi đã xuất đủ 1.810 byte của khối r3. Mã thoát của `sed` là 2.

Kết quả N2 vẫn là:

```text
mode=444
vo=bash
DAC_CHAN
agy_route tests: 23/23 ca QUA · 95/95 dot bien GIET
rc_python=0
rc_bash=0
```

`cmp h444.txt extracterr.txt` trả 0.

Hai output cùng SHA-256:

```text
3e78b058d2fbb51104931855ff0fee98026a0fccaf927490057e128e9486f91b
```

Process substitution `<(sed …)` chạy tiến trình riêng. Mã thoát của lệnh `.` không chuyển tiếp mã thoát của tiến trình ấy. Bẫy `ERR` trong khối được nạp cũng không bảo vệ được bước trích.

#### Quét các đường còn lại

| Phản chứng | Kết quả r3 |
|---|---|
| `grep -cF` in 1 rồi trả 2 | Chặn, `rc_bash=2` |
| Git in numstat rồi trả 128 | Chặn, `rc_bash=128` |
| Git in hunk rồi trả 128 | Chặn, `rc_bash=128` |
| `grep` lọc hunk trả 2 | Chặn, `rc_bash=2` |
| `wc`, `printf` trong thay thế lệnh lỗi | Chặn, `rc_bash=1` |
| `sed -i` thay xong trả 2 | Chặn, `rc_bash=2` |
| `chmod` giả không đổi mode | Chặn, `rc_bash=1` |
| `stat` in kết quả rồi trả 2 | Chặn, `rc_bash=2` |
| `TRONG` readonly | Chặn, `rc_bash=1` |
| Thiếu vỏ hoặc `capsh` không dựng được | Loại đúng vì thiếu dòng dương |
| Ruff lỗi cấu hình | Chặn, `rc_bash=9` |
| JSON có dòng thứ hai hỏng | Chặn, `rc_bash=1` |
| `sed -n` xuất đủ khối rồi trả 2 | **Vẫn được tính** |
| Lỗi descriptor trong phép dò DAC | **Vẫn được tính** |

Các phép thử thiết lập sử dụng dấu gọi Python giả khi chỉ cần xác định có đi qua bước dựng hay không. Hai phản chứng chính chạy bộ test thật.

**Đề xuất sửa cho packet kế nhiệm.** Kiểm mã thoát của tiến trình trích trước khi thực thi khối. Kiểm băm các byte đã trích. Với DAC, dùng phép mở không tạo tệp, phân biệt `EACCES` với các lỗi thiết lập khác.

Đã thử hướng này trong scratch. Khối đủ và hợp lệ được nhận, khối đủ nhưng rc 2 bị bác, khối thiếu và rỗng bị bác. Phép mở phân biệt thành công, `EACCES`, `ENOENT` và `EMFILE`.

Giữ riêng rc của bộ test để N4 có thể trả 1 đúng kỳ vọng.

### D2-F15 — P2 — `doi-chieu-thieu-dinh-danh-luot-do`

**Vị trí** `ops/specs/wp2045.md:193–197,291,361`.

Việc bỏ tệp tạm dùng chung đã giải quyết đường trộn JSON. Tuy nhiên, lệnh nạp mới vẫn có thể sử dụng hàm của revision khác khi trích thất bại.

**Bằng chứng tự đo**

Tôi nạp `dat_mode` và `chay_thang` nguyên văn từ `cefda3e`, export hai hàm ấy trong shell cha, rồi thực hiện lệnh dòng 197 của r3 trong Bash mới với tệp đặc tả thiếu như đối chứng `sedhong`.

| Môi trường | Kết quả |
|---|---|
| Không có hàm kế thừa | `command not found`, `rc_bash=127` |
| Có hàm r2 kế thừa | Python thật chạy, `rc_bash=0` |

Output của trường hợp thứ hai:

```text
sed: can't read /tmp/wp2045-d3/absent-spec: No such file or directory
mode=644
agy_route tests: 23/23 ca QUA · 95/95 dot bien GIET
rc_python=0
rc_bash=0
```

Trace xác nhận `chay_thang` gọi trực tiếp Python theo r2. Hàm `chay_python` của r3 không được gọi.

Đường Ruff có kết quả tốt hơn. Hai lượt thật chạy đồng thời trên H thử và commit `c8943a3e86ff5d188542552790062895b513a916`, dùng chung thư mục tạm chứa hai tệp cũ chỉ đọc, vẫn trả đúng F541 và F541+F821 riêng biệt.

**Đề xuất sửa cho packet kế nhiệm.** Tại bước trích và nạp, xác minh thành công của producer, toàn bộ byte khối và nguồn định nghĩa hàm trước khi gọi. Cô lập các hàm kế thừa và `BASH_ENV` ngoài cấu hình được phép.

Khóa bằng ba ca nguồn thiếu, nguồn bị cắt sau một phần định nghĩa hàm và nguồn xuất đủ nhưng producer trả lỗi. Chạy lại với hàm r2 kế thừa để chứng minh hàm cũ không được gọi. Giữ khả năng cấu hình `VO` đã được đặc tả cho phép.

### D1-F14 — P3 — `ruff-chi-so-tong-so-finding`

**Vị trí** `ops/specs/wp2045.md:184–186,228–230,294–296,362`.

`str.splitlines()` nhận cả ký tự ngắt trang `U+000C` làm ranh giới dòng. Ruff đánh số theo dòng vật lý của Python. Hai cách đếm có thể lệch nhau, làm sai câu nguồn dùng để định danh finding.

**Bằng chứng tự đo**

Đã chạy Ruff 0.17.8 thật trên sáu cây.

| Cây | Ruff thực tế | So N6 với base | Kết quả đúng |
|---|---|---|---|
| Base | F541 dòng 535 | Bằng | Bằng |
| H thử | F541 dòng 538 | Bằng | Bằng |
| `206c843` | F821 | Khác | Khác |
| `31f21d5` | Hai F541 | Khác | Khác |
| `c390668` | F541 cũ dòng 539 | **Khác** | Bằng |
| `8794af6` | F541 mới dòng 714 | **Bằng** | Khác |

Commit phản chứng `8794af6708845854339ca9c8f354684008e8848b` sửa F541 cũ, thêm một chú thích chứa ngắt trang và tạo F541 mới trong thông điệp `RuntimeError` của M2.

Ruff báo dòng 714, cột 32. Câu nguồn thật:

```python
raise RuntimeError(f"gian: khong dung duoc nguon chi doc")
```

N6 lại in câu `BOM + export` cũ lấy từ chú thích. `diff rb.txt rrow.txt` trả 0.

Commit này vẫn đạt N1 với 23/23 ca, 95/95 đột biến, N5 và `git diff --check`.

**Đề xuất sửa cho packet kế nhiệm.** Dùng cách tách dòng tương ứng tọa độ của Ruff, chẳng hạn đọc văn bản với chuẩn hóa newline rồi tách theo `\n`. Kiểm giới hạn `row` trước khi truy cập. Giữ danh sách có số lần xuất hiện và không neo cứng số dòng.

Tôi thử cách tách theo LF trên cả sáu cây, kết quả đúng **6/6**. Khóa đồng thời hai chiều sai lệch bằng `rpage` và `rrow`.

## 4. Kết quả tự đo

### Dựng bản thử

Đã lấy diff bằng đúng `git show` được giao, áp lên base bằng `git apply --check`, `git apply`, rồi commit tạm không ký trong scratch. Các bước thành công, rc 0.

| Thuộc tính | Giá trị |
|---|---|
| H thử | `d45300b78a2403a8731d56a322dd48aeef294c3e` |
| Tree | `f1ac3f367cece017e2c71292a6ce0778ed0beccd` |
| SHA-256 khối trích | `6404886a1574d1a35127445c211b9a1ed23fa47d03c1de0ff823c4a3d6300b37` |
| `git diff --numstat` | Một tệp, +26/−3 |
| N5 | Đúng `.claude/dev/agy_route_test.py` |
| `git diff --check` | rc 0 |

Tree và băm khối trích khớp `dung.txt`.

### N1–N4 trên Linux

Mỗi lượt dùng clone mới và Bash mới. Bốn lượt nghiệm thu H dùng clone đầy đủ. Các đối chứng phụ dùng clone sparse riêng vì dung lượng khả dụng.

UID 0, `CapEff=0`, `CapBnd=0`. `capsh` trả 1 do thiếu `CAP_SETPCAP`. Các lượt chuẩn `0444` dùng `VO=bash` và có `DAC_CHAN`.

| Lượt | Ca QUA | Đột biến GIẾT | rc Python | rc Bash | Chẩn đoán | Khớp |
|---|---|---|---:|---:|---:|---|
| Base `0644` | 22/22 | 95/95 | 0 | 0 | 0 | Có |
| Base `0444` | 21/22 | 93/95 | 1 | 0 | 3 | Có |
| N1 | 23/23 | 95/95 | 0 | 0 | 0 | Có |
| N2 | 23/23 | 95/95 | 0 | 0 | 0 | Có |
| N4(a) | 22/23 | 95/95 | 1 | 0 | 1 | Có |
| N4(b) | 21/23 | 93/95 | 1 | 0 | 4 | Có |

N3 được xác nhận thêm bằng đối chiếu trực tiếp `CA`, `DB`, `CHI_POSIX`. Cả 22 ca cũ giữ nguyên thứ tự, 95 đột biến và hai ID POSIX không đổi.

Đã đối chiếu 16 output với hiện vật tác giả, kết quả khớp sau khi chuẩn hóa tên vỏ và đường dẫn ngẫu nhiên.

### Điểm thay và tín hiệu N4

Đột biến chuẩn có duy nhất hunk `@@ -155 +155 @@ class Ban:`, đúng câu chép trong `tao_ban`.

Đo trực tiếp hai chốt `bang` cho thấy bit `S_IWUSR` là 128 ở H thử và 0 sau đột biến. Mode đích lần lượt là `0644` và `0444`. Nguồn được phục hồi thành `0644` ở cả hai trường hợp.

| Phản chứng N4(a) | Commit tạm | Tổng | `DONG_CHOT` |
|---|---|---|---:|
| Gỡ bước 3 | `2ff7044` | 22/23 · 95/95 | 0 |
| Đổi tên `t` | `2bbe781` | 22/23 · 95/95 | 0 |
| Xóa neo P0/O2 | `8f0d2d8` | 3/23 · 91/95 | 0 |

Cả ba đều bị N4 bác đúng.

Neo giả trong comment có thể qua máy với hunk 938. Neo lặp cùng dòng cũng qua bước đếm. Điều kiện đọc trực tiếp `tao_ban` và xác nhận hunk tại dòng 205–207 vẫn chặn được các trường hợp sai điểm thay đã thử.

### N7, N8 và lời miễn

Đã thực thi các hàm K6/K7 nguyên văn trên fixture.

- `k7_run` hợp lệ trả 0. **21/21** biến thể sai trả 12.
- K6 vẫn nhận báo cáo chỉ có M2 `passed`. N8 đã loại đường nghiệm thu ấy.
- Mô phỏng riêng phần chọn nền Windows cho 93/93 đột biến và đúng hai ID POSIX bị loại.
- Bỏ từng trường trong bốn trường metadata miễn vẫn cho K6/K7 trả 0/0. Yêu cầu kiểm thủ công tại dòng 247–253 cần được giữ.
- Với run `failure`, `k7_run` trả 12. Trong phép thử `_ap_mien`, chỉ `mien_cong` đúng mã K7 gỡ được lỗi K7.

Chưa chạy Windows native hoặc CI thật. N8 vẫn chặn khi thiếu lời miễn hợp lệ.

## 5. BẢNG LỚP

Đã tự kiểm năm bản ghi lịch sử bằng `kiem-verdict`, tất cả rc 0.

Nguồn wp2028 tại `8759eb82924320755272b927770663d730448382` có 23 lần xuất hiện, 15 lớp phân biệt, gồm ba lớp xuất hiện ba lần, hai lớp xuất hiện hai lần và mười lớp xuất hiện một lần. Mục 10 và số đếm lịch sử ở mục 12 đúng.

| `class_slug` | Lượt wp2028 | Kế thừa | Finding wp2045 | Cao nhất mở | Cách kiểm đóng lớp |
|---|---|---:|---|---|---|
| `mau-so-dot-bien-theo-nen` | 1,2,3 | 2 | D1-F1 | Đóng | N8 chặn thiếu miễn, giữ điều kiện mở lại đường ID |
| `do-nen-khong-truyen-loi` | 1,2,3 | 2 | D1-F3 | **P2** | Phân biệt errno, kiểm rc producer và byte khối |
| `dot-bien-khong-khoa-diem-thay` | 1,2,3 | 2 | Không | — | Đối chiếu hunk với câu chép thật |
| `tin-hieu-khong-dung-chot-ca` | 1,2 | 2 | Không | — | So nguyên dòng chốt, ba phản chứng N4 |
| `thieu-ket-qua-tung-job` | 1,2 | 2 | Không | — | K7 kiểm run và jobs, 21 phản chứng |
| `mien-thieu-truong-bat-buoc` | — | 0 | D1-F13 | Đóng | Đủ bốn trường, readback, phân biệt failure |
| `ruff-chi-so-tong-so-finding` | — | 0 | D1-F14 | **P3** | Đúng tọa độ dòng, giữ số lần xuất hiện, sáu cây đối chứng |
| `doi-chieu-thieu-dinh-danh-luot-do` | 3 | 0 | D2-F15 | **P2** | Xác minh nguồn khối, loại hàm kế thừa |
| `doi-chung-duong-bi-xep-khong-do-duoc` | — | 0 | D2-F16 | Đóng | `u077` dương, `neo0` và `VUOT_DAC` âm |

Tổng cộng 9 lớp trong bảng, 3 lớp mở, 3 finding mở và 5 biểu hiện đã xác nhận. Không có slug mới hoặc lớp đã đóng bị tái mở trong lượt này.

### Hội tụ và điều kiện dừng

| Chuyển tiếp | Lớp đóng thật | Tỷ lệ |
|---|---:|---:|
| Lượt 1 → 2 | 2/4 | 50% |
| Lượt 2 → 3 | 1/4 | 25% |

Chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.

Tuy nhiên:

- `do-nen-khong-truyen-loi` có **5 lần xuất hiện**, gồm hai lần kế thừa và ba lượt wp2045.
- `ruff-chi-so-tong-so-finding` có **3 lần xuất hiện**.
- `doi-chieu-thieu-dinh-danh-luot-do` có 2 lần xuất hiện trong wp2045.

Các neo lượt này theo Q6:

```text
lop=do-nen-khong-truyen-loi loai=dac_ta luot=3
lop=ruff-chi-so-tong-so-finding loai=dac_ta luot=3
```

**ADR-0069 Q4.3 buộc tách theo Q3.2.** wp2045 dừng, không review mới, không merge. Mục sổ xét lại cách làm không cấp quyền tiếp tục packet này. Quyết định tách thuộc phiên điều phối, ghi sổ theo ADR-0067 và bảo toàn lịch sử lớp khi lập packet kế nhiệm.

## 6. Giới hạn và bản ghi verdict

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, dòng khai trên snapshot, lịch sử lớp, N1–N6 trên H thử, phản chứng N4, fixture K7, `doctrine-scan` 20 tệp, Ruff pin/probe 3 mục |
| `failed` | Ba finding mở nêu trên. Bare Ruff trả 1 ở base và H thử do F541 nền |
| `skipped` | Không có ca bị bỏ qua trong các lượt Linux chuẩn |
| `not_run` | Windows native, CI PR, full mutant audit thật, selftest toàn kho |
| `not_measured` | `capsh` chạy thành công, root giữ capability, người dùng thường, độ mới remote GitHub, model và effort phục vụ |

Snapshot đầu/cuối khớp từng byte, `cmp` rc 0. HEAD, tree, index, băm tổng nội dung tracked và trạng thái untracked/ignored giữ nguyên. Kết quả này chứng minh không có delta quan sát được tại hai mốc.

**Bản ghi `verdict_lop.v1`**

`/tmp/wp2045-d3/dac_ta-3.json`

SHA-256 `79eadaaf4a7123b9fdab6e3359c02462607fb8cb36f2efcd29e0b3be76416c16`

JSON chứa đúng bốn lớp theo ADR-0069 Q5. Bảng Markdown giữ đủ năm lớp kế thừa.

Bằng chứng tái hiện tại `/tmp/wp2045-d3/phep-do.md`. Các commit thử được lưu trong `/tmp/wp2045-d3/trials.bundle`, `git bundle verify` rc 0.

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2045-d3/dac_ta-3.json --truoc ops/specs/wp2045/review/verdict_lop/dac_ta-2.json
kiem-verdict HỢP LỆ: wp2045 dac_ta-3 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
