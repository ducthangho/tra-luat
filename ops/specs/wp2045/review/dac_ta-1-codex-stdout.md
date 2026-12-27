# REVIEW ĐẶC TẢ — wp2045 r1, lượt 1

**Chưa đủ điều kiện đóng băng đặc tả.** Còn 4 finding mở, gồm 0 P0, 0 P1, 3 P2 và 1 P3. Bản thử M1/M2 khắc phục được lỗi gốc trên Linux. Hai lớp lỗi kế thừa tái xuất, chạm ngưỡng phải xét lại cách làm theo ADR-0069 Q4.

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2045-spec-r1` |
| `reviewed_sha` | `5f9172e2f141517e5c6d895c903f7734f0812d08` |
| Tree | `2317c495c4a90344e55a2e417ff00dcaacb08119` |
| Base được giao | `34c83847f1674000c1f44230870a23ccc4b1e6cf` |
| Đặc tả | `ops/specs/wp2045.md`, revision 1, `proposed` |
| Blob | `e0426e118fc6056ba8ca5390a541299cd4749e25` |
| SHA-256 | `e3e2e62b17509b4c9a8e3df6503df69072be6d1d5fe64953a73b5e019962f233` |
| Review Class | `sensitive`, xác nhận bằng classifier, rc 0 |
| Write set mã | `.claude/dev/agy_route_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Run ID | `59239c989cb54e3585d4474753d0f292` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, giữ checkout review chỉ đọc |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |

Băm blob Git và bản local khớp trước khi đọc và sau review. Chưa có lease hoặc generation vì đây là review đặc tả đề xuất.

### Kiểm dòng khai

| Dòng | Kết quả tự đo |
|---|---|
| 4 — ADR-0055 | Đúng một dòng hợp lệ, không có ADR-0052. Ba phép kiểm OID trả `0/128/0` |
| 5 — ADR-0053 | Đúng một dòng hợp lệ. Ba phép kiểm OID trả `0/128/0` |
| 6 — ADR-0069 | Đúng một dòng nguyên văn, không mang OID |
| ADR-0060 | Áp mặc định theo ADR-0062 N1 |
| Identity đặc tả | `_spec_merge` đọc đúng nguồn ghim OID và trả đúng SHA-256 |

Đã kiểm `git cat-file -e` tại L và L^1, cùng `git rev-list --first-parent origin/master` trên clone không shallow. Kiểm lại first-parent sau khi fetch vào bản sao riêng cũng đạt.

ADR-0069 Q2 giới hạn 5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi review đặc tả mỗi revision và 3 revision đã qua review. Chưa có đủ receipt để xác nhận toàn bộ bộ đếm lời gọi thực tế.

**Master đã dịch chuyển** tới `567f97b39007abead3470b6d8f01b8d7d1872129`. Ba tệp `agy_route_test.py`, `agy_route.py`, `cloud_agent_creds.py` không đổi, nhưng workflow CI có thay đổi. Giữ nguyên base được giao cho lượt này. Mục 7 yêu cầu đo lại trước khi thi công.

`python3 -B ops/lease_publish.py ai-dang-giu --root /tmp/wp2045-d1/refs .claude/dev/agy_route_test.py` trên bản sao đã fetch đủ nhánh trả rc 0, `NGƯỜI_GIỮ 0: không có`. Checkout ban đầu thiếu ref nên phép đo tại đó trả 12.

### Phân loại Windows theo ADR-0060 M3

**`required`, dừng ở bước 2.**

1. Bước 1 không khớp. Hồ sơ `ops/specs/**` nằm ngoài làn lưu trữ M8.
2. Bước 2 khớp. Diff đặc tả chứa `n2.sh`, `n4.sh`. Diff mã thử chạm `.claude/dev/**`.

Tự gọi `_phan_loai_windows` trên cả hai diff đều trả `required`, rc 0. `_cham_m9` trả `False` cho diff đặc tả và `True` cho diff mã thử.

## 2. FINDINGS

### D1-F1 — P2 — `mau-so-dot-bien-theo-nen`

**Vị trí** `ops/specs/wp2045.md:165–174,196–200`.

N8 đường B chưa xác định đủ điều kiện nghiệm thu trên đúng cặp base/H. Việc cho `main()` in kết quả từng ID được chuyển sang packet riêng, nhưng đặc tả chưa quy định packet ấy phải land trước mốc nào, cách xác lập lại base, cũng như tập ID bắt buộc để kiểm báo cáo sau đó.

Nếu chỉ chọn B rồi tiếp tục với base hiện tại, bộ chạy trên base vẫn không cung cấp kết quả từng ID.

**Bằng chứng tự đo**

- Base có 22 ca, H thử có 23 ca. Cả hai có 95 đột biến, đúng hai ID thuộc `CHI_POSIX`.
- Mô phỏng riêng nhánh chọn nền Windows của `main()` với kết quả ca được kiểm soát cho `22/22 · 93/93` và `23/23 · 93/93`.
- Thực thi `k6` và `kiem_windows_json` nguyên văn từ `packet_loop.py` trên fixture cho kết quả sau.

| Báo cáo ứng viên Windows | rc K6 |
|---|---:|
| Không có ID | 12 |
| Chỉ có M2 `passed` | **0** |
| ID trùng | 12 |
| Một ID `skipped` | 12 |

K6 tự nó chưa chứng minh đủ tập test của M3(a). Đường A có miễn hợp lệ không cần suy kết quả từng ID.

**Đề xuất sửa.** Tại N8, ghi rõ B là dependency phải hoàn thành trước nghiệm thu bằng kết quả từng ID. Đóng băng lại mốc khi dependency làm thay đổi base. Yêu cầu cùng máy, cùng lệnh dựng hai lượt, đối chiếu tập ID độc lập với base đã neo và H bằng base cộng đúng M2, rồi áp M3(b), M3(c).

Khóa bằng trường hợp cả hai báo cáo cùng mất W3, cùng đổi tên một ID, hoặc H chỉ còn M2. Giữ hai ID POSIX tách khỏi tập bắt buộc Windows để tránh biến bỏ qua hợp lệ thành lỗi.

### D1-F3 — P2 — `do-nen-khong-truyen-loi`

**Vị trí** `ops/specs/wp2045.md:48–53,117–129,143–146,191–192`, `ops/specs/wp2045/do/n2.sh:2–8`.

Hiện vật `n2.sh` chưa tương đương lệnh N2 khi dùng vỏ thay thế. Mọi giá trị đối số thứ ba khác `capsh` đều đi thẳng vào Python, bỏ phép thử `test -w` bắt buộc. Mã thoát cuối của script cũng là mã của `chmod` khôi phục mode.

Ngoài ra, lệnh N2 nguyên văn với `0644` có thể tự chặn đối chứng vì chủ tệp ghi được. N1 chạy trực tiếp lại không tự đảm bảo mode `0644`.

**Bằng chứng tự đo**

| Phản chứng | Kết quả |
|---|---|
| N2 nguyên văn, `0444`, `capsh` | Không dựng được `CAP_SETPCAP`, in `rc=1`, không có dòng tổng, script rc 0 |
| N2 với Bash, `0644` | `VUOT_DAC`, in `rc=3`, script rc 0 |
| `bash -x n2.sh <clone> 0444 bash` | `23/23 · 95/95`, rc 0, trace không có `test -w` |
| Clone sạch H thử với `umask 0077` | Helper ban đầu là `0600` |

Quy tắc dòng tổng ở dòng 117 đã loại đúng trường hợp `capsh` không khởi động được. Trường hợp vỏ thay thế vẫn có thể tạo bản ghi trông đạt dù chưa thực hiện phép kiểm DAC.

**Đề xuất sửa.** Đồng bộ lệnh và hiện vật. Với `0444`, luôn kiểm thành công của `chmod`, đọc lại chính xác mode và thực hiện `test -w` bên trong vỏ chạy Python. Với `0644`, đặt và đọc lại mode trước N1, N4(a). Giữ riêng rc Python, rc dựng và rc khôi phục.

Khóa bằng bốn phản chứng trên, thêm trường hợp thiếu đối số vỏ. Tránh dùng `set -e` khiến N4 có rc 1 đúng kỳ vọng nhưng không khôi phục mode.

### D1-F13 — P2 — `mien-thieu-truong-bat-buoc`

**Vị trí** `ops/specs/wp2045.md:162–174,202–209`.

N7 và N8(A) mô tả dòng miễn neo H nhưng thiếu điều kiện của protocol §10.2.3, dòng 1150–1154 và 1169–1176. Cả hai lời miễn cần lý do, phạm vi, hạn và điều kiện thay thế ở dòng riêng trong cùng comment của chủ kho. Check đã `failed` phải xử lý theo quy định `mien_cong:` tương ứng.

**Bằng chứng tự đo**

Thực thi K6 và K7 nguyên văn trên fixture, không có báo cáo Windows hay run mutant thật.

| Comment giả lập của chủ kho | K6 | K7 |
|---|---:|---:|
| Không có comment | 12 | 12 |
| Dòng miễn sai SHA | 12 | 12 |
| Chỉ có hai dòng miễn đúng H | **0** | **0** |
| Có thêm metadata miễn | 0 | 0 |

Cổng máy chấp nhận cả trường hợp thiếu metadata. Vì vậy chỉ dẫn nghiệm thu cần nêu phần phải kiểm bằng tay.

**Đề xuất sửa.** Dẫn trực tiếp §10.2.3 tại N7 và N8(A), yêu cầu đọc lại comment đủ trường, ghi `owner_waived`, giữ kết quả gốc và phân biệt trường hợp đã thất bại. Khóa bằng cách lần lượt bỏ từng trường bắt buộc khỏi một comment hợp lệ. Tránh đặt metadata nối đuôi dòng miễn K7 vì cổng so nguyên dòng.

### D1-F14 — P3 — `ruff-chi-so-tong-so-finding`

**Vị trí** `ops/specs/wp2045.md:160–161,193–194`.

N6 chỉ so số lượng finding Ruff. Một lỗi mới có thể thay thế lỗi nền mà tổng vẫn bằng nhau.

**Bằng chứng tự đo**

Trên commit phản chứng riêng `fa18eb666e1dab104111a5735d7ac503035998d1`, tôi bỏ tiền tố `f` thừa của F541 rồi tạo tham chiếu chưa định nghĩa trong thông điệp lỗi dựng nguồn của M2.

| Cây | Ruff `--select F` | rc |
|---|---|---:|
| Base | 1 F541 | 1 |
| H thử | 1 F541 | 1 |
| Phản chứng | 1 F821 | 1 |

N5 và `git diff --check` của phản chứng đều đạt. M2 chạy bình thường vẫn qua. Khi mô phỏng không dựng được nguồn chỉ đọc, bản thử ném `RuntimeError`, còn phản chứng ném `NameError`.

**Đề xuất sửa.** Tại N6, so danh tính lỗi nền theo mã, tệp và câu nguồn, cho phép dịch số dòng. Yêu cầu không phát sinh lỗi mới và tách lỗi chạy Ruff khỏi kết quả lint. Khóa bằng phản chứng F541 đổi thành F821. Tránh neo cứng số dòng vì chính M1 thêm dòng trước vị trí F541.

## 3. Kết quả tự đo

### Dựng bản thử

Lấy diff bằng `git show ops/wp2028-spec-r1:ops/specs/wp2028/do-nen/thu-m1m2/ban-thu-eea6a75.diff`.

`git apply --check`, `git apply` và commit tạm cục bộ đều thành công trên bản sao riêng. Commit tạm không ký, không push.

| Thuộc tính | Giá trị |
|---|---|
| H thử của reviewer | `cfc7f5ca06ddcb1a4701ba9f3ea4d112b0f3faa4` |
| Tree | `6987644511e36d74d826aa52c9d50a23fef9114d` |
| `git diff --numstat` | `26 3 .claude/dev/agy_route_test.py` |
| N5 `git diff --name-only` | Đúng một tệp, rc 0 |
| N6 `git diff --check` | rc 0 |

H thử của tác giả `bac2faa…` không có trong object store được giao. Tôi sử dụng commit tạm do mình dựng để kiểm độc lập.

### N1–N4 trên Linux

Mỗi lượt một clone mới. UID 0, `CapEff=0`, `CapBnd=0`. `capsh` bị từ chối `CAP_SETPCAP`. Các lượt `0444` dùng Bash thay thế theo mục 6, giữ nguyên phép kiểm `test -w`.

Lệnh chính là `python3 .claude/dev/agy_route_test.py`. N4 dùng nguyên khối lệnh dòng 134–137 trước khi chạy.

| Lượt | Ca QUA | Đột biến GIẾT | rc thực | Dòng chẩn đoán | Khớp |
|---|---:|---:|---:|---:|---|
| Base `0644` | 22/22 | 95/95 | 0 | 0 | Có |
| Base `0444` | 21/22 | 93/95 | 1 | 3 | Có |
| N1, H `0644` | 23/23 | 95/95 | 0 | 0 | Có |
| N2, H `0444` | 23/23 | 95/95 | 0 | 0 | Có |
| N4(a) | 22/23 | 95/95 | 1 | 1 | Có |
| N4(b) | 21/23 | 93/95 | 1 | 4 | Có |

Cả sáu lượt khớp hiện vật của r1 sau khi chuẩn hóa tên thư mục tạm. N3 được kiểm thêm bằng cách đối chiếu danh sách `CA`, toàn bộ `DB` và `CHI_POSIX`. Các phần cũ giữ nguyên, chỉ thêm M2.

### M1/M2 và chốt N4

M1/M2 đủ cụ thể để tái hiện trên Linux. Đo trực tiếp M2 ghi nhận hai lời gọi `bang` cùng tên ca, đúng hai thông điệp đã nêu trong đặc tả.

| Phép kiểm | Kết quả |
|---|---|
| N4 trên bản thử chuẩn | `grep=1`, `numstat=1/1`, `@@ -155 +155 @@ class Ban:` |
| Điểm thay | Đúng `copyfile` trong `Ban.tao_ban` |
| `copy2` vòng đột biến | Giữ nguyên tại dòng 919 của bản thử |
| Mode đích M1 | `0644`, nội dung bằng nguồn |
| Mode đích sau đột biến | `0444`, nội dung bằng nguồn |
| `finally` của M2 | Nguồn trở lại `0644` ở cả hai trường hợp |
| `DONG_CHOT` | Khớp nguyên dòng đúng một lần trong mỗi lượt N4 |

Đã thử thêm neo vắng, neo lặp, chuỗi khớp regex nhưng khác literal, neo giả trong comment và literal lặp trên cùng dòng. `sed` có dấu chấm chưa escape và `grep -cF` đếm dòng. Tuy nhiên các trường hợp thay sai điểm đã thử đều bị loại bởi tổ hợp kiểm `numstat`, vị trí hunk và đọc trực tiếp phương thức. Chưa tìm được phản chứng vượt toàn bộ điều kiện N4.

### Ba phản chứng bắt buộc của N4

| Phản chứng | Commit tạm | rc | Tổng | `DONG_CHOT` |
|---|---|---:|---|---:|
| Gỡ bước 3 | `2157df2` | 1 | 22/23 · 95/95 | 0 |
| Đổi tên `t` | `0177acf` | 1 | 22/23 · 95/95 | 0 |
| Xóa neo P0/O2 | `63331b3` | 1 | 3/23 · 91/95 | 0 |

Phản chứng thứ nhất gặp `PermissionError`, thứ hai mang `ten_khac`, thứ ba mang `mat neo hang P0/O2: 0`. Cả ba đều bị N4 bác đúng.

### N7 và N8

- `k7_run` trên fixture hợp lệ trả 0. **16/16** biến thể sai trả 12, gồm run đỏ, chưa hoàn thành, job bị bỏ qua, sai workflow/SHA/run/attempt, thiếu trang, thiếu jobs và sai kiểu ID.
- Mẫu số Windows 93 và hai ID bỏ qua khớp nhánh chọn nền trong mã.
- N8(A) chỉ cung cấp kết quả tham khảo khi có miễn hợp lệ.
- Mục 11 đã mô tả đúng giới hạn của phép đo `copy2` trên Windows. Không tái xuất finding `thieu-doi-chung-copy2-chi-doc-tren-windows` của wp2028.

## 4. Quét lớp tại mục 3

Trong `agy_route_test.py`, kết luận về dòng 152 và 896 đúng. Ca ghi vào helper đi qua `tao_ban`. Tám ca cũ không gọi trực tiếp `tao_ban` hoặc `chay_o2`, tương ứng 19 đột biến. Không tìm thấy đường ghi vào bản helper của vòng đột biến.

**Đã phát hiện cùng lớp ngoài write set**, cần chuyển cho điều phối theo dòng 64 của đặc tả.

| Vị trí trên base | Đối chứng `0644` | Đối chứng `0444` |
|---|---|---|
| `.claude/dev/packet_loop_test.py:10515,10522` — `r1187_doc_anchors` | rc 0 | rc 1, `PermissionError` khi ghi bản sao ADR-0063, bọc thành `CliSapDo` |
| `.claude/dev/idiom_py_test.py:340,420` — bốn đột biến tài liệu | 4/4 phép ghi thành công | 4/4 phép ghi gặp `PermissionError` |

Hai biểu hiện này thuộc `ca-test-phu-thuoc-mode-tep-cua-checkout`. Đây là lỗi nền ngoài phạm vi. Tôi báo riêng để điều phối xử lý điều kiện dừng của mục 3, không đưa chúng thành yêu cầu sửa mã trong wp2045.

## 5. BẢNG LỚP

Nguồn lịch sử là ba bản ghi `dac_ta-{1,2,3}.json` tại `8759eb82924320755272b927770663d730448382`. Cả ba qua `kiem-verdict`, rc 0, với `--truoc` đúng lượt.

Đếm theo ADR-0069 Q4 mục 1 cho **23 lần xuất hiện, 15 lớp phân biệt**. Ba lớp xuất hiện ba lần, hai lớp xuất hiện hai lần, mười lớp xuất hiện một lần. Mục 10 của r1 đếm đúng.

Nguồn lượt hiện tại là `5f9172e2f141517e5c6d895c903f7734f0812d08`.

| `class_slug` | Lượt wp2028 | Kế thừa | Finding hiện tại | Cao nhất mở | Cách đóng lớp |
|---|---|---:|---|---|---|
| `mau-so-dot-bien-theo-nen` | 1, 2, 3 | 2 | D1-F1 | P2 | Khóa dependency B, cặp SHA và tập ID bắt buộc |
| `do-nen-khong-truyen-loi` | 1, 2, 3 | 2 | D1-F3 | P2 | Đồng bộ lệnh và hiện vật, kiểm mode, DAC và rc |
| `dot-bien-khong-khoa-diem-thay` | 1, 2, 3 | 2 | Không | — | Hunk đúng câu chạy thật, kiểm thêm neo giả |
| `tin-hieu-khong-dung-chot-ca` | 1, 2 | 2 | Không | — | Hai tín hiệu phân biệt được, đủ ba phản chứng |
| `thieu-ket-qua-tung-job` | 1, 2 | 2 | Không | — | K7 kiểm đồng thời run và jobs, 16 phản chứng bị bác |
| `mien-thieu-truong-bat-buoc` | — | 0 | D1-F13 | P2 | Kiểm đủ metadata và loại kết quả được miễn |
| `ruff-chi-so-tong-so-finding` | — | 0 | D1-F14 | P3 | So lỗi theo danh tính, bác F541 đổi thành F821 |

**Tổng cộng 4 finding mở thuộc 4 lớp.** Hai lớp kế thừa tái xuất đạt lần thứ ba theo Q4. Chưa chạm lần thứ năm. Tỷ lệ hội tụ `N/A` vì đây là lượt đầu của wp2045.

Phiên điều phối cần xét lại cách làm và ghi sổ theo Q4, Q6 với hai dòng neo sau trước lượt kế tiếp.

```text
lop=mau-so-dot-bien-theo-nen loai=dac_ta luot=1
lop=do-nen-khong-truyen-loi loai=dac_ta luot=1
```

## 6. Giới hạn và bản ghi verdict

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, dòng khai, kiểm lịch sử, N1–N5 trên bản thử Linux, tiêu chí N6 hiện hành, phản chứng N4, fixture K7 |
| `failed` | Ba P2 và một P3 đã nêu. Ruff thực trả 1 ở cả base và H do F541 nền |
| `skipped` | Không có ca bị bỏ qua trong các lượt Linux thực đo |
| `not_run` | Windows native, CI PR, full mutant audit thật, selftest toàn kho, Ruff pin/probe contract |
| `not_measured` | Nhánh `capsh`, tiến trình người dùng thường, hành vi Windows thật, model/effort phục vụ |

Checkout được giao giữ nguyên HEAD, tree, index và băm nội dung tracked ở hai mốc. Không có tệp untracked hoặc ignored phát sinh. Snapshot chỉ chứng minh trạng thái quan sát được tại hai mốc.

**Bản ghi** `/tmp/wp2045-d1/dac_ta-1.json`

SHA-256 `d14ab8b345e502c91fb1a1a67d72d4de8ebfeaf375fd378e8cd3b8d13a3c018c`

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2045-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2045 dac_ta-1 ket_luan=changes_requested
rc=0
```

JSON chỉ chứa bốn lớp có finding hiện tại theo ADR-0069 Q5. Bảng Markdown phía trên giữ đủ năm lớp kế thừa.

KET_LUAN: request_changes
