# REVIEW ĐẶC TẢ — wp2028 r2, lượt 2

**Chưa đủ điều kiện đóng băng đặc tả.** Còn 8 finding mở, gồm 0 P0, 0 P1, 5 P2 và 3 P3. Bản thử M1/M2 khắc phục được lỗi gốc trên Linux. Các vấn đề còn lại tập trung ở độ tin cậy của phép đo, nghiệm thu Windows, bằng chứng CI và hiện vật đặc tả.

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `cb9770108e4c63967da7694466956118cda8afc0` |
| Tree | `b1f0a123f94cb3646985bcbf1d77784f645add92` |
| Cha r1 | `1153c6ef7e11c2a8043088ce9961df4f3fef732c` |
| Base | `08d1752de73dc5a79dec79973301fcf99d40b936` |
| Đặc tả | `ops/specs/wp2028.md`, revision 2, `proposed` |
| Blob | `d3b2a963b3a2619baae268ea0ea67cd50dc23e64` |
| SHA-256 | `9276b6fff3854d94135a9a4804fd5d73d90cecc07e0a4845eb62d29c0a516c59` |
| Review Class | `sensitive`, classifier `_tinh_lop_tu_write_set` rc 0 |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `f7d2208d42dc4376a719e115972a2351` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |

HEAD detached cùng OID với `ops/wp2028-spec-r1`. Băm blob Git và bản local khớp trước khi đọc và sau review. [Master trên GitHub](https://github.com/ducthangho/tra-luat/commit/08d1752de73dc5a79dec79973301fcf99d40b936) khớp base được giao.

Chưa có lease hoặc generation vì đây là review đặc tả đề xuất. Write set mã dự kiến chỉ gồm `.claude/dev/agy_route_test.py`.

### Kiểm dòng khai

| Dòng | Kết quả tự đo |
|---|---|
| 4 — ADR-0055 | Đúng một dòng, không có ADR-0052. Ba phép kiểm OID land trả `0/128/0` |
| 5 — ADR-0053 | Đúng một dòng. Ba phép kiểm OID land trả `0/128/0` |
| 6 — ADR-0069 | Đúng một dòng nguyên văn, không mang OID |
| ADR-0060 | Không khai `dieu_kien_merge`, áp mặc định theo ADR-0062 N1 |

Clone không shallow. Đã kiểm bằng `git cat-file -e` tại L và L^1, cùng `git rev-list --first-parent origin/master`.

ADR-0069 Q2 áp các trần thấp hơn trên những trục tương ứng. Lịch sử quan sát được có hai revision đã qua review đặc tả. Chưa có bằng chứng độc lập để xác nhận toàn bộ số lời gọi đã tiêu thụ.

**Windows `required`**, dừng tại bước 2 của M3.

- Bước 1 không khớp vì hồ sơ nằm trong `ops/specs/**`, ngoài làn lưu trữ M8.
- Bước 2 khớp `do_nen.sh` trên diff đặc tả và `.claude/dev/agy_route_test.py` trên diff mã thử.
- Gọi `_phan_loai_windows` cho cả hai diff đều trả `required`, rc 0.

`_cham_m9` trả `False` cho diff đặc tả và `True` cho diff mã thử.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt trước là `dac_ta-1`, SHA `1153c6ef7e11c2a8043088ce9961df4f3fef732c`. Đã kiểm lại băm r1 và chạy `kiem-verdict` cho bản ghi lượt 1, rc 0.

| Finding | Phân loại | Bằng chứng tự đo trên r2 |
|---|---|---|
| D1-F1 | **VÁ HỜ** | Đã sửa đúng mẫu số 95/93 và hai ID POSIX. N8 vẫn thiếu kết quả từng ID theo M3(a). Mô phỏng mất ca M2, thay bằng ca cũ trùng ID, vẫn in đúng `23/23 · 93/93`. K6 bác hồ sơ chỉ có tổng và chẩn đoán, rc 12. |
| D1-F2 | **VÁ SINH LỖI MỚI** | N4(a) đã nhận đúng `DONG_CHOT`. Hai phản chứng thiếu chốt và đổi tên đều bị phân biệt. Tuy nhiên M2 mới khẳng định ca chỉ có một chốt `bang`. Theo dõi thực tế ghi nhận hai lần gọi, gồm chốt neo P0/O2 trong `tao_ban`. |
| D1-F3 | **VÁ HỜ** | Script truyền đúng rc 0, 1, 124 và từ chối 20 phép thử với rc 3. Khi `git status` lỗi hoặc chạy ngoài Git, script vẫn có thể chạy test và trả 0. Lỗi dựng `capsh` thực tế trả 1 dù Python chưa chạy. |
| D1-F4 | **VÁ HỜ** | Neo vắng, trùng, comment và clone đã đột biến đều bị bác. Neo literal duy nhất trong chuỗi ba nháy hoặc phương thức khác vẫn qua kiểm tra. Trên bản thử biến thể, script sửa dòng 939 thay vì lời gọi thật. |
| D1-F5 | **ĐÃ VÁ THẬT** | Mục 4 đã tách đúng ba vai. Script lấy được từ blob ngoài clone mã. `git diff --name-only base...trial` chỉ có `.claude/dev/agy_route_test.py`, `+26/−3`. |
| D1-F6 | **VÁ SINH LỖI MỚI** | N7 đã thêm điều kiện từng job và phân trang, nhưng bỏ điều kiện `success` của chính run từng có ở r1 dòng 130. Chạy `k7_run()` nguyên văn với jobs xanh và run `failure` hay `in_progress` đều trả 12. |
| D1-F7 | **ĐÃ VÁ THẬT** | AST xác nhận 8/22 ca không gọi `tao_ban` hoặc `chay_o2`, tương ứng 19 đột biến. W2/W3 trỏ đúng ca mở ghi dòng 671. Giữ nguyên `copy2` vòng đột biến vẫn đạt 95/95 trên bản thử 0444. |
| D1-F8 | **ĐÃ VÁ THẬT** | Đọc lại [Issue #2028](https://github.com/ducthangho/tra-luat/issues/2028) và [comment miễn của #2022](https://github.com/ducthangho/tra-luat/issues/2022#issuecomment-8113240391). Một finding P3 trong lượt `approve` cho 0 lần xuất hiện theo Q4 và 0 lần kế thừa theo Q3. |

Tổng cộng **3 ĐÃ VÁ THẬT, 3 VÁ HỜ, 2 VÁ SINH LỖI MỚI, 0 CHƯA VÁ**.

## 3. FINDINGS

Các mã D2 dưới đây dùng để tra cứu trong báo cáo. Bản ghi JSON giữ ID gốc đối với finding mang sang, theo ADR-0069 Q5.

### D2-F1 — P2 — `mau-so-dot-bien-theo-nen`

**ID kế thừa** `D1-F1`
**Vị trí** `ops/specs/wp2028.md:154–164,183–186`.

N8 yêu cầu lưu dòng tổng và tập chẩn đoán. Hai dữ liệu này chưa chứng minh tập ID thực sự chạy và kết quả từng ID theo M3(a).

**Bằng chứng tự đo**

Mô phỏng nhánh Windows của `main()` trên bản thử, giữ nguyên bộ tổng hợp.

| Biến thể | Tổng ca | Tổng đột biến | rc |
|---|---:|---:|---:|
| Bình thường | 23/23 | 93/93 | 0 |
| Thay M2 bằng một ca cũ trùng ID | 23/23 | 93/93 | 0 |
| Thay một ID đột biến bằng ID trùng | 23/23 | 93/93 | 0 |

Ba trường hợp có cùng hai dòng `BO QUA`.

Chạy riêng `kiem_windows_json()` của K6 cho kết quả `12` khi chỉ có tổng và chẩn đoán, `0` khi đủ 116 ID, `12` khi có ID trùng. K6 cũng trả `0` khi thiếu ID ca mới nhưng 115 ID còn lại đều xanh.

**Đề xuất sửa** Bổ sung vào N8 danh sách ID và kết quả từng ca, từng đột biến của cả base và H. Đối chiếu tập ID bắt buộc, tính duy nhất, hai ID POSIX và điều kiện M3(a)–(c). Giữ bằng chứng ngoài write set mã.

Khóa bằng các biến thể mất ID, trùng ID và đổi ID bỏ qua. Tránh suy kết quả từng ID từ tổng hoặc tự nâng `skipped` thành `passed`.

### D2-F2 — P3 — `tin-hieu-khong-dung-chot-ca`

**ID kế thừa** `D1-F2`
**Vị trí** `ops/specs/wp2028.md:123–125`, `.claude/dev/agy_route_test.py:148`.

M2 khẳng định phép kiểm bit là chốt duy nhất của ca qua `bang`, nên `TinHieuChotCa` chỉ mang thông điệp mode. Khẳng định này sai trên chính bản thử.

Theo dõi lời gọi ghi nhận cả hai thông điệp:

```text
mat neo hang P0/O2: 1
ban sao helper B1 mat quyen ghi cua chu (S_IWUSR)
```

Khi bỏ neo P0/O2 trong module thử, ca phát:

```text
CA HONG ragy_tao_ban_nguon_chi_doc: TinHieuChotCa: ragy_tao_ban_nguon_chi_doc: mat neo hang P0/O2: 0
```

N4 mới đã bác đúng dòng này, vì vậy mức còn mở là P3.

**Đề xuất sửa** Sửa M2 để phân biệt chốt mode trực tiếp với chốt giàn kế thừa từ `tao_ban`. Giữ phép so nguyên `DONG_CHOT`. Thêm phản chứng mất neo và xác nhận nó không được tính là bắt đúng đột biến. Tránh sửa chốt hiện hữu ngoài phạm vi M1.

### D2-F3 — P2 — `do-nen-khong-truyen-loi`

**ID kế thừa** `D1-F3`
**Vị trí** `do-nen/do_nen.sh:7–9,18,33–35,40–49`, đặc tả dòng 47–57.

Dòng 18 chỉ kiểm stdout của `git status`. Lỗi Git với stdout rỗng bị hiểu thành clone sạch. Dòng 40 cũng không kiểm rc của `git rev-parse` và `id`.

| Phản chứng | rc Bash | Quan sát |
|---|---:|---|
| Thư mục có đủ hai tệp nhưng không có Git | 0 | Hai lỗi `fatal`, `head=` rỗng, test vẫn chạy |
| Cây bẩn, giả lập `git status` trả 128 | 0 | Test vẫn chạy |
| Giả lập `git rev-parse` trả 128 | 0 | `head=` rỗng |
| Giả lập `id` thất bại | 0 | `uid=` rỗng |
| `capsh` thật bị từ chối quyền | 1 | Không chạy Python, không có dòng tổng |
| Test con trả 1 | 1 | Truyền đúng |
| `timeout` thật, rút hạn trên fixture | 124 | Truyền đúng |

**Đề xuất sửa** Tách từng phép đọc Git và UID thành bước kiểm rc độc lập. Xác nhận HEAD hợp lệ và đúng H trước khi đổi mode. Kiểm riêng khả năng dựng môi trường `capsh` và phân biệt lỗi dựng với rc của test. Giữ nguyên việc truyền rc test và timeout.

Khóa bằng các phản chứng trên, bổ sung lỗi từng lệnh trong pipeline kiểm diff. Tránh để thông báo lỗi Git đi kèm một kết quả xanh.

### D2-F4 — P2 — `dot-bien-khong-khoa-diem-thay`

**ID kế thừa** `D1-F4`
**Vị trí** `do-nen/do_nen.sh:19–35`, đặc tả dòng 53–55, 110–115, 165–175.

Đếm literal và kiểm dòng thêm chỉ chứng minh hình dạng văn bản. Chúng chưa xác minh lời gọi nằm trong `Ban.tao_ban`.

**Bằng chứng tự đo**

- Đặt literal duy nhất trong một phương thức khác. Script qua cả kiểm tra `numstat` lẫn dòng thêm và gọi test.
- Đặt literal trong chuỗi nhiều dòng. Kết quả tương tự.
- Trên biến thể của bản thử, thêm khoảng trắng vào lời gọi thật rồi đặt literal trong chuỗi cuối tệp. Script thay đúng một dòng nhưng là dòng **939**. Bộ ghi nhận lệnh thử xác nhận script đã đi tới bước chạy test.

Đối chứng trên bản thử hợp lệ cho đúng `+1/−1`, dòng 155. Dòng 919 của vòng đột biến giữ nguyên.

**Đề xuất sửa** Kiểm AST trước và sau đột biến, xác nhận đúng một lời gọi `shutil.copyfile` trong `Ban.tao_ban`, đúng đối số và đúng vị trí thay. Giữ kiểm literal và diff như điều kiện bổ sung.

Khóa bằng neo trong comment, chuỗi, phương thức khác, neo trùng, neo vắng và clone đã dùng. Tránh tìm đúng tên hàm nhưng thay nhầm lời gọi khác trong cùng hàm.

### D2-F5 — P3 — `goi-script-sau-khi-trich-blob`

**Vị trí** `ops/specs/wp2028.md:98–101,160–169`.

Lệnh lấy script bằng `git show … > <scratch>/do_nen.sh` không bảo toàn bit thực thi của blob Git. Các lệnh nghiệm thu sau đó lại viết theo dạng gọi trực tiếp.

**Bằng chứng tự đo**

| Phép đo | Kết quả |
|---|---|
| Script trong checkout | mode `0755` |
| Script trích bằng `git show`, umask `0022` | mode `0644` |
| Hai tệp so SHA-256 | Khớp |
| Gọi trực tiếp bản trích | rc 126, `Permission denied` |
| Gọi qua `bash` với mode sai | rc 3 đúng dự kiến |

**Đề xuất sửa** Viết thống nhất `bash <scratch>/do_nen.sh …` cho N2 và N4. Khóa bằng phép thử từ blob mới trích, chưa đổi mode. Tránh phụ thuộc quyền thực thi ngầm định của thư mục scratch.

### D2-F6 — P2 — `thieu-ket-qua-tung-job`

**ID kế thừa** `D1-F6`
**Vị trí** `ops/specs/wp2028.md:180–182`, `.claude/dev/packet_loop.py:4027–4045`.

N7 mới đòi mọi job `completed/success` nhưng bỏ yêu cầu chính run `completed/success`. K7 kiểm đồng thời cả hai.

Chạy `k7_run()` nguyên văn trên fixture:

| Trạng thái | rc |
|---|---:|
| Run và jobs đều xanh | 0 |
| Run `failure`, jobs xanh | 12 |
| Run `in_progress`, jobs xanh | 12 |
| Job `skipped`, `failure` hoặc `cancelled` | 12 |
| Thiếu trang run hoặc jobs | 12 |
| Sai attempt, run ID, SHA hoặc workflow | 12 |
| Không có job | 12 |

**Đề xuất sửa** Khôi phục điều kiện run đúng workflow, đúng H, `status=completed`, `conclusion=success`. Giữ điều kiện jobs và kiểm đầy đủ các trang, mã định danh, attempt.

Khóa bằng cặp phản chứng run đỏ/jobs xanh và run xanh/job đỏ. Tránh dùng kết luận tổng của bất kỳ phía nào để thay phía còn lại.

### D2-F7 — P2 — `hien-vat-diff-khong-qua-diff-check`

**Vị trí** `ops/specs/wp2028/do-nen/thu-m1m2/ban-thu-eea6a75.diff:16,31,35,36`.

Bốn dòng ngữ cảnh trống trong hiện vật diff mang dấu cách cuối dòng.

| Lệnh | rc |
|---|---:|
| `git diff --check HEAD^^ HEAD^` | 0 |
| `git diff --check HEAD^ HEAD` | 2 |
| `git diff --check HEAD^^...HEAD` | 2 |
| Kiểm toàn diff trừ hiện vật bị nêu | 0 |

Đây là lỗi của phép kiểm chuẩn trước push. Phép kiểm riêng `kiem_diff_check()` của đường CI nhanh trả danh sách lỗi rỗng vì dùng cấu hình whitespace khác.

**Đề xuất sửa** Tái sinh hiện vật bằng `git -c diff.suppressBlankEmpty=true diff <base> <trial>`. Tôi đã thử trong scratch. `git apply --check`, áp xuôi, áp ngược và `git diff --cached --check` đều rc 0. Cây sau áp khớp chính xác tree của bản thử.

Khóa bằng đối chiếu tree và phép kiểm whitespace trên toàn phạm vi. Tránh cắt dấu cách thủ công làm hỏng patch.

### D2-F8 — P3 — `suy-quyen-ghi-tu-uid`

**Vị trí** `ops/specs/wp2028.md:127–129,207,247–249`.

Mệnh đề “root mở được mọi tệp” không đúng trong môi trường Linux đã bỏ capability.

**Bằng chứng tự đo** UID 0, `CapEff=0`, `CapBnd=0`. Bản sao `0444` do `copy2` tạo vẫn ném `PermissionError` khi mở append. Phản chứng bỏ chốt bit chạy đủ cho `22/23 · 95/95`, rc 1. Hiện vật tác giả ghi `23/23 · 95/95`, rc 0.

Cả hai kết quả đều làm N4(a) không đạt vì thiếu `DONG_CHOT`.

**Đề xuất sửa** Ghi rõ quyền vượt DAC phụ thuộc capability và môi trường. Mô tả hai kết quả có thể có của phản chứng bỏ chốt bit. Khóa bằng trường hợp UID 0 có và không có quyền vượt DAC. Tránh biến rc 0 của phản chứng thành yêu cầu phổ quát.

## 4. BẢNG LỚP

Nguồn D1 là SHA `1153c6ef7e11c2a8043088ce9961df4f3fef732c`. Nguồn D2 là SHA `cb9770108e4c63967da7694466956118cda8afc0`.

| `class_slug` | ID Q5 | Nguồn | Cao nhất còn mở | Cách vá và phép đóng lớp |
|---|---|---|---|---|
| `mau-so-dot-bien-theo-nen` | D1-F1 | D1→D2 | P2 | Giữ mẫu số theo nền, bổ sung đối chiếu từng ID và K6 |
| `tin-hieu-khong-dung-chot-ca` | D1-F2 | D1→D2 | P3 | Sửa mô tả chốt, thử mất neo và sai thông điệp |
| `do-nen-khong-truyen-loi` | D1-F3 | D1→D2 | P2 | Kiểm rc từng bước dựng, phân biệt lỗi dựng và lỗi test |
| `dot-bien-khong-khoa-diem-thay` | D1-F4 | D1→D2 | P2 | Khóa AST và diff, thử neo sai ngữ cảnh |
| `bang-chung-ngoai-write-set` | D1-F5 | D1→D2 | Đóng | Ba vai và nguồn script đã tách, N5 đúng một tệp |
| `thieu-ket-qua-tung-job` | D1-F6 | D1→D2 | P2 | Kiểm cùng lúc run, jobs và đầy đủ trang theo K7 |
| `duong-di-cua-ca-dich` | D1-F7 | D1→D2 | Đóng | AST và đối chứng W2/W3 xác nhận đường ghi |
| `dem-lop-ke-thua` | D1-F8 | D1→D2 | Đóng | Đối chiếu GitHub và Q3–Q4 |
| `goi-script-sau-khi-trich-blob` | D2-F5 | D2 | P3 | Gọi qua Bash từ blob vừa trích |
| `hien-vat-diff-khong-qua-diff-check` | D2-F7 | D2 | P2 | Tái sinh diff, kiểm whitespace và tree |
| `suy-quyen-ghi-tu-uid` | D2-F8 | D2 | P3 | Đối chứng quyền DAC độc lập với UID |

**11 lớp trong bảng, 8 lớp mở, 8 finding mở.** Có 5 lớp mang sang và 3 lớp mới.

Tỷ lệ hội tụ theo protocol §12 là **3/8 = 37,5%**. Đây là chuyển tiếp đầu tiên dưới 50% trong chuỗi `dac_ta`. Chưa đủ hai chuyển tiếp liên tiếp để kích hoạt dừng cứng vì tỷ lệ. Chưa có lớp nào xuất hiện ở ba lượt theo hồ sơ đã kiểm.

## 5. Bằng chứng đo độc lập

### Bản thử và các khẳng định định lượng

Đã áp diff được giao lên clone tạm của base và tạo commit thử cục bộ không ký dưới `/tmp/wp2028-d2/`. Không đẩy commit này.

| Thuộc tính | Kết quả |
|---|---|
| Commit thử | `d238aebfac6d42d540eba2d5c76ab2ff8f4deaee` |
| Tree thử | `efa102f20ea6d2e1ee3146ea5fd07b555a9411f2` |
| Blob tệp test | `9b21c17af5c75ffc9d5c687d6351b665d4c0aba4` |
| `git apply --check` và `git apply` | rc 0 |
| So diff tái sinh với diff được giao | Khớp từng byte, rc 0 |
| N5 | Một tệp, +26/−3 |
| Số dòng | Base 913, bản thử 936 |
| Ca riêng biệt | 22 → 23 |
| Đột biến riêng biệt | 95 → 95 |
| Neo đột biến | 95/95 xuất hiện đúng một lần |
| `CHI_POSIX` | Đúng R2 và R8, không đổi |
| `Ban.tao_ban` | Base 142–153, bản thử 143–156 |
| Lệnh chép helper | Base 152 và 896, bản thử 155 và 919 |

Bản thử giữ nguyên `DB`, `CHI_POSIX` và đủ 22 ca cũ. Regex CI chấp nhận cả `1/1 · 1/1`, `23/23 · 93/93` và `23/23 · 95/95`.

Diff hồ sơ từ base tới SHA review có **16 tệp, +832 dòng**, khác phạm vi một tệp của PR mã dự kiến. Khi chuẩn bị PR đặc tả riêng cần đối chiếu trần kích thước trên đúng phạm vi của PR đó. Không dùng số đo bản thử để suy rằng toàn bộ hồ sơ nằm trong trần.

### Chạy Linux

Mỗi lượt dùng một clone mới. Lệnh thực thi có dạng sau, với `SCRIPT` là đường dẫn tuyệt đối tới script r2 được giao.

```bash
bash "$SCRIPT" "$CLONE" 0444 capsh
bash "$SCRIPT" "$CLONE" 0644 capsh
DOT_BIEN_COPY2=1 bash "$SCRIPT" "$CLONE" 0644 thuong
DOT_BIEN_COPY2=1 bash "$SCRIPT" "$CLONE" 0444 capsh
```

| Phép đo | Ca qua | Đột biến giết | rc Bash | Kết quả |
|---|---:|---:|---:|---|
| Base 0444 `thuong` | 21/22 | 93/95 | 1 | Tái hiện lỗi |
| Base 0644 `thuong` | 22/22 | 95/95 | 0 | Đối chứng xanh |
| Bản thử 0644 `thuong` | 23/23 | 95/95 | 0 | N1 Linux đạt |
| Bản thử 0444 `thuong` | 23/23 | 95/95 | 0 | Đối chứng xanh |
| Bản thử 0444 `capsh` | — | — | 1 | KHÔNG ĐO ĐƯỢC |
| Bản thử 0644 `capsh` | — | — | 1 | KHÔNG ĐO ĐƯỢC |
| Đột biến 0644 `thuong` | 22/23 | 95/95 | 1 | N4(a) đạt |
| Đột biến 0444 `capsh` | — | — | 1 | KHÔNG ĐO ĐƯỢC |
| Đột biến 0444 `thuong` | 21/23 | 93/95 | 1 | Đúng bốn dòng chẩn đoán |
| Bỏ chốt bit, đột biến 0644 | 22/23 | 95/95 | 1 | N4(a) bị bác đúng |
| Đổi tên trong ngoại lệ, đột biến 0644 | 22/23 | 95/95 | 1 | N4(a) bị bác đúng |

Cả ba lượt `capsh` đều dừng trước khi chạy Python:

```text
unable to raise CAP_SETPCAP for BSET changes: Operation not permitted
rc=1
```

**N2 và N4(b) theo đúng chế độ `capsh` là KHÔNG ĐO ĐƯỢC.** Các lượt `thuong` với `CapEff=0` là đối chứng bổ sung.

Dòng chốt tự đo khớp nguyên văn:

```text
CA HONG ragy_tao_ban_nguon_chi_doc: TinHieuChotCa: ragy_tao_ban_nguon_chi_doc: ban sao helper B1 mat quyen ghi cua chu (S_IWUSR)
```

Lượt đột biến 0444 `thuong` có thêm đúng `DONG_PERM` và hai dòng:

```text
DOT BIEN SONG W2_khong_tra_lai_co: PermissionError
DOT BIEN SONG W3_tra_lai_ngoai_finally: PermissionError
```

### Trạng thái kiểm tra

| Trạng thái | Bằng chứng |
|---|---|
| `passed` | `bash -n` và ShellCheck 0.12.0 rc 0. Ruff pin/probe `loi_ruff_ci()` trả `([], 3)`. N1 Linux, N3 Linux, N4(a), N5 và phép so delta N6 trên bản thử đạt |
| `failed` | `git diff --check HEAD^^...HEAD` rc 2. Bare Ruff 0.17.8 rc 1 trên cả hai phía, cùng một F541 tại dòng 535 và 538, delta 0 |
| `skipped` | Không có ca Linux bị bỏ qua trong các lượt chạy đủ |
| `not_run` | CI PR, `full_mutant_audit`, Windows native, selftest toàn kho |
| `KHÔNG ĐO ĐƯỢC` | N2 và N4(b) qua `capsh`, hành vi thuộc tính chỉ đọc trên Windows thật, model/effort phục vụ và receipt terminal của run đang chạy |

## 6. Bản ghi verdict

**Đường dẫn:** `/tmp/wp2028-d2/dac_ta-2.json`

SHA-256 của bản ghi là `0bd391d74d8ddbf026afe60a49838d1518cebc434a855d8dba64590e05940934`.

Đã chạy đúng lệnh:

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2028-d2/dac_ta-2.json --truoc ops/specs/wp2028/review/verdict_lop/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2028 dac_ta-2 ket_luan=changes_requested
rc=0
```

Các log đo độc lập nằm trong `/tmp/wp2028-d2/`, gồm `probe.log`, `cases.log`, `rules.log`, `win.log`, `compare.log` và log từng lượt chạy.

Snapshot đầu và cuối giữ nguyên SHA, tree và băm cả 16 hiện vật. Working tree và index không có diff, không có untracked mới, thư mục ignored `.codex/` vẫn rỗng. Hai snapshot chỉ chứng minh không có delta quan sát được tại hai mốc.

**Cần sửa các finding P2 trước khi đóng băng.** Các P3 còn mở phải được xử lý theo M1 và thẩm quyền hiện hành.

KET_LUAN: request_changes
