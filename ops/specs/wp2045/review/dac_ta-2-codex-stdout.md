# REVIEW ĐẶC TẢ — wp2045 r2, lượt 2

**Chưa đủ điều kiện đóng băng đặc tả.** Còn 4 finding mở, gồm 0 P0, 0 P1, 2 P2 và 2 P3.

Bản thử M1/M2 đạt các phép đo Linux N1–N5. Hai vấn đề chính còn lại là khối đo có thể tiếp tục sau lỗi thiết lập và N6 có thể đọc kết quả Ruff của lượt khác.

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2045-spec-r1` |
| `reviewed_sha` | `cefda3e947fbbba91704d3d9671a2784131b30fc` |
| Tree | `bd73ad570d96efde657cff119e2cdc9f15bf8165` |
| Base đo r2 | `567f97b39007abead3470b6d8f01b8d7d1872129` |
| Đặc tả | `ops/specs/wp2045.md`, revision 2, `proposed` |
| Blob | `7d4abc8405f0db4681d5d403bdaeb1672d102c59` |
| SHA-256 | `6fe15fd8df621aa4b1aa2e84c639b8d10744c397a3fdec9592eaf51b52224115` |
| Review Class | `sensitive`, classifier xác nhận, rc 0 |
| Write set mã | `.claude/dev/agy_route_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Run ID | `03f46cbd48a8428c8bc2365f0a1f7087` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, giữ checkout review chỉ đọc |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |

Blob Git và bản local khớp băm trước khi đọc và sau review. Đây là review đặc tả đề xuất, chưa có lease hoặc generation thi công.

### Kiểm dòng khai

| Dòng | Kết quả |
|---|---|
| 4 — ADR-0055 | Đúng một dòng, không có ADR-0052, kiểm OID `0/128/0` |
| 5 — ADR-0053 | Đúng một dòng, kiểm OID `0/128/0` |
| 6 — ADR-0069 | Đúng nguyên văn, không mang OID |
| ADR-0060 | Áp mặc định theo ADR-0062 N1 |
| `_spec_merge` | Đọc đúng nguồn ghim OID, trả đúng SHA-256 |

Đã kiểm `git cat-file -e` tại L và L^1, `git rev-list --first-parent origin/master` trên clone không shallow và đối chiếu lại với ref vừa fetch trong bản sao riêng.

**Master đã dịch chuyển** tới `00e522e5defaf43051eb945a68da48f20251bb0f`. Ba tệp liên quan và `packet_loop.py` không đổi. Giữ nguyên base được giao cho lượt review này. Mục 7 yêu cầu đo lại trước khi thi công.

`ai-dang-giu` trên clone đủ ref trả rc 0, `NGƯỜI_GIỮ 0: không có`.

### Phân loại Windows theo ADR-0060 M3

| Phạm vi diff | Bước đầu khớp | Windows | M9 |
|---|---|---|---|
| Hồ sơ từ `34c8384` tới HEAD | Bước 3 | `not_required` | Không |
| Riêng thay đổi r1 → r2, có xóa hai `.sh` | Bước 2 | `required` | Không |
| Base đo → H thử | Bước 2 | `required` | Có |

Bước 1 không khớp vì hồ sơ `ops/specs/**` nằm ngoài làn lưu trữ M8.

**Chốt cho PR mã của wp2045 là `required`**, vì chạm `.claude/dev/**`. Đã tự gọi `_phan_loai_windows` và `_cham_m9` trên các phạm vi trên.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `5f9172e2f141517e5c6d895c903f7734f0812d08`, bản ghi `dac_ta-1.json` và stdout tương ứng.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| D1-F1 | **ĐÃ VÁ THẬT** | N8 chặn khi thiếu miễn đúng H. Đã đo CA base/H thử có 22/23 ca, DB cùng 95 đột biến, đúng hai ID POSIX. K6 vẫn nhận báo cáo chỉ có M2 với rc 0, nhưng r2 đã loại đường nghiệm thu ấy và quy định điều kiện mở lại. |
| D1-F3 | **VÁ SINH LỖI MỚI** | Các lượt chuẩn đạt. Khi ép `test -w` trả 2, Python thật vẫn chạy, đạt 23/23 và 95/95, đủ dấu hiệu được tính theo dòng 121–123. Các lỗi sau khi `grep` hoặc Git đã in kết quả cũng bị mất. |
| D1-F13 | **ĐÃ VÁ THẬT** | Bỏ riêng từng trường miễn trong fixture, K6/K7 vẫn trả 0/0. R2 đã yêu cầu kiểm tay đủ bốn trường và readback. Run `failure` cho `k7_run` rc 12. Chỉ `mien_cong` đúng mã K7 mới gỡ được lỗi K7 trong phép thử `_ap_mien`. |
| D1-F14 | **VÁ SINH LỖI MỚI** | N6 mới bác đúng F541 đổi thành F821. Tuy nhiên, nhân đôi dòng gây F541 làm số lỗi tăng từ một lên hai mà phép so tập vẫn đạt. |

Tổng cộng **2 ĐÃ VÁ THẬT, 2 VÁ SINH LỖI MỚI**.

## 3. FINDINGS

### D1-F3 — P2 — `do-nen-khong-truyen-loi`

**Vị trí** `ops/specs/wp2045.md:121–153,160–172,196–197,313`.

Khối đo vẫn có những nhánh tiếp tục sau lỗi thiết lập. Quy tắc xét output chưa loại được tất cả các trường hợp ấy.

**Bằng chứng tự đo**

Tôi trích nguyên khối bằng `sed`, dùng clone mới của H thử, giữ Python thật và giả lập riêng lỗi của phép kiểm DAC.

```bash
test() { printf 'test %s -> rc 2\n' "$*" >&2; return 2; }
export -f test
VO=bash bash -c '. /tmp/khoi.sh; chay_chi_doc'
```

Kết quả thực:

```text
mode=444
vo=bash
test -w ops/cloud_agent_creds.py -> rc 2
agy_route tests: 23/23 ca QUA · 95/95 dot bien GIET
rc_python=0
rc_khoi_phuc=0
rc_bash=0
```

Dòng 131 xử lý mọi rc khác 0 của `test -w` như trường hợp phép kiểm đã xác nhận không ghi được. Lượt trên thỏa toàn bộ điều kiện đếm của dòng 121–123.

Tôi quét thêm 25 trường hợp bằng fixture shell riêng.

| Phản chứng | Kết quả |
|---|---|
| `chmod` thiết lập lỗi | rc 9, bị loại đúng |
| `stat` lỗi hoặc mode sai | rc 9, bị loại đúng |
| Thiếu vỏ hoặc `capsh` không dựng được | Không dòng tổng, bị loại đúng |
| Neo vắng hoặc lặp ở hai dòng | rc 9, bị loại đúng |
| `sed -i` lỗi | rc 9, bị loại đúng |
| `grep -cF` in `1` rồi trả 2 | Vẫn đến bước chạy test |
| Git in diff hợp lệ rồi trả 128 | Vẫn có `numstat=1 1`, hunk 155 và rc Bash 0 |
| `TRONG` đã readonly | Lỗi gán biến nhưng vẫn có thể gọi giá trị cũ |
| `chmod` khôi phục trả 0 mà mode vẫn `0444` | In `rc_khoi_phuc=0` |
| Bộ đọc JSON N6 gặp lỗi sau dòng đầu | `PIPESTATUS=1 0`, vẫn in F541 |

Các thử nghiệm shell dùng Python giả để xác định có đi tới bước chạy hay không. Phản chứng DAC phía trên chạy toàn bộ bộ test thật.

Dòng 313 khẳng định mọi lỗi dựng đều in `KHONG_DO_DUOC`. Kết quả thực nghiệm bác khẳng định này.

**Đề xuất sửa.** Sửa ngay tại các biên thiết lập và thu kết quả của mục 6. Phân biệt rc 0, 1 và lỗi của `test -w`. Kiểm trạng thái từng lệnh trích, nạp, đếm neo và đọc diff. Xác nhận lại mode sau khôi phục. Chỉ nhận kết quả N6 khi cả bộ đọc JSON và `sort` thành công.

Khóa bằng các phản chứng trong bảng. Tránh áp `set -e` tràn lan vì N4 cần giữ rc Python bằng 1 và vẫn phải khôi phục mode.

### D2-F15 — P2 — `doi-chieu-thieu-dinh-danh-luot-do`

**Vị trí** `ops/specs/wp2045.md:125–126,157–161,193–201`.

Hai đường dẫn cố định `/tmp/khoi.sh` và `/tmp/ruff.json` không ràng buộc hiện vật với lượt đang đo. Một lượt có thể tiêu thụ kết quả cũ hoặc kết quả của clone khác, kể cả khi hai tiến trình đều thực hiện lệnh thành công.

Đây là cùng nguyên nhân với D3-F10 của wp2028. Lớp ấy chỉ xuất hiện một lần ở packet cũ nên không nhận hai lần kế thừa theo Q3.

**Bằng chứng tự đo**

Tôi dùng đường dẫn JSON riêng trong scratch để bảo toàn `/tmp/ruff.json` đã tồn tại trước review. Các lệnh Ruff và bộ đọc giữ nguyên.

Commit phản chứng `2a0084b795f68ed6cfaa3f21c829be1cc666cca6` có một F541 nền và một F821 mới.

| Cách chạy | Kết quả N6 |
|---|---|
| Đo trực tiếp commit phản chứng | F541 và F821 |
| JSON cũ chỉ đọc, chuyển hướng ghi thất bại | `rc_ruff=1`, chỉ F541, rc Bash 0 |
| Chạy Ruff của phản chứng, chạy Ruff của H thử vào cùng đường dẫn, rồi đọc JSON của phản chứng | Chỉ F541, `cmp` với base rc 0 |

Ở phản chứng cuối, cả hai lệnh Ruff đều chạy thật. Kết quả F821 biến mất mà không cần giả lập lỗi Ruff.

Với đường trích khối, tôi dựng tệp đích cũ chỉ đọc trong scratch. Chuyển hướng của `sed` trả 1, lệnh Bash tiếp theo vẫn nạp được hàm cũ và trả 0.

**Đề xuất sửa.** Dùng thư mục tạm riêng cho từng lượt, kiểm rc trích và nạp trước khi gọi hàm. Với N6, giữ JSON riêng của từng cây hoặc thu trực tiếp stdout của tiến trình Ruff, kiểm rc và parse trong cùng một lượt.

Khóa bằng hai lượt xen kẽ và tệp đích cũ chỉ đọc. Chỉ đổi tên theo PID mà tái sử dụng đường dẫn giữa các lần đo vẫn có nguy cơ đọc nhầm hiện vật.

### D1-F14 — P3 — `ruff-chi-so-tong-so-finding`

**Vị trí** `ops/specs/wp2045.md:193–201,315`.

N6 yêu cầu so **tập** bộ ba. Phép so này làm mất số lần xuất hiện của cùng một lỗi.

**Bằng chứng tự đo**

| Cây | Kết quả Ruff | rc | So tập với base |
|---|---|---:|---|
| Base | 1 F541 | 1 | Bằng |
| H thử | 1 F541 | 1 | Bằng |
| `e444307` — thay lỗi nền | 1 F821 | 1 | Khác |
| `357d4a9` — nhân đôi dòng 538 | 2 F541 | 1 | **Bằng** |

Commit `357d4a9da166c99ed9ebe4d5501e1f9a7dd26957` vẫn đạt N5 và `git diff --check`. So danh sách đã sắp xếp, giữ nguyên dòng trùng, phát hiện được hồi quy này.

**Đề xuất sửa.** Tại N6, so hai danh sách đã sắp xếp hoặc hai đa tập của bộ ba. Giữ việc bỏ số dòng để chấp nhận dịch chuyển hợp lệ. Khóa bằng cả trường hợp đổi F541 thành F821 và nhân đôi F541.

### D2-F16 — P3 — `doi-chung-duong-bi-xep-khong-do-duoc`

**Vị trí** `ops/specs/wp2045.md:164–165,242–248`.

Dòng 242 khẳng định cả ba phản chứng đều phải bị loại và thực tế đã bị loại. Chính `u077.txt` lại là đối chứng dương hợp lệ.

**Bằng chứng tự đo**

Tôi dựng clone mới dưới `umask 0077`. Helper ban đầu là `0600`. Khối đo trả:

```text
mode=644
agy_route tests: 23/23 ca QUA · 95/95 dot bien GIET
rc_python=0
rc_bash=0
```

Output khớp từng byte với `u077.txt`, đủ điều kiện tính của mục 6 và đạt N1.

**Đề xuất sửa.** Tách `u077` thành đối chứng dương kiểm khả năng chuẩn hóa mode. Giữ `vbash` và `neo0` là hai đối chứng âm. Kiểm lại bằng ba trạng thái kỳ vọng riêng, tránh biến lỗi chuẩn hóa mode thành kết quả được chấp nhận.

## 4. Kết quả tự đo

### Dựng bản thử

Lấy diff từ `8759eb82924320755272b927770663d730448382` bằng đúng `git show` được giao. `git apply --check`, `git apply` và commit tạm đều rc 0.

| Thuộc tính | Giá trị |
|---|---|
| H thử | `ce172615e1b94156a62301a9a202cc2754d6b260` |
| Tree | `f1ac3f367cece017e2c71292a6ce0778ed0beccd` |
| SHA-256 khối trích | `c8d88cd165f56cf83f8591391c7952eea9fdc9a0688c054276eec8f97578f469` |
| `git diff --numstat` | Một tệp, +26/−3 |
| N5 | Đúng `.claude/dev/agy_route_test.py`, rc 0 |
| `git diff --check` | rc 0 |

Tree và băm khối đo khớp hiện vật của tác giả.

### N1–N4 trên Linux

Mỗi lượt dùng clone mới, trích lại khối bằng đúng lệnh `sed` dòng 160. UID 0, `CapEff=0`, `CapBnd=0`. `capsh` trả rc 1 do thiếu `CAP_SETPCAP`. Các lượt `0444` hợp lệ dùng `VO=bash`, xác nhận `test -w` trả 1.

| Lượt | Ca QUA | Đột biến GIẾT | rc Python | Chẩn đoán | Khớp |
|---|---|---|---:|---:|---|
| Base `0644` | 22/22 | 95/95 | 0 | 0 | Có |
| Base `0444` | 21/22 | 93/95 | 1 | 3 | Có |
| N1 | 23/23 | 95/95 | 0 | 0 | Có |
| N2 | 23/23 | 95/95 | 0 | 0 | Có |
| N4(a) | 22/23 | 95/95 | 1 | 1 | Có |
| N4(b) | 21/23 | 93/95 | 1 | 4 | Có |

Cả sáu lượt khớp hiện vật sau khi chuẩn hóa tên thư mục tạm và tên vỏ.

N3 được xác nhận thêm bằng đối chiếu `CA`, `DB`, `CHI_POSIX`. Toàn bộ 22 ca cũ giữ nguyên thứ tự, 95 đột biến giữ nguyên, chỉ thêm M2.

### Điểm thay và tín hiệu N4

Đột biến chuẩn thay đúng dòng 155 trong `Ban.tao_ban`, `numstat=1 1`, duy nhất `@@ -155 +155 @@ class Ban:`.

`grep -cF` vẫn đếm dòng. Neo giả trong comment hoặc lặp trên cùng dòng có thể qua bước dựng. Điều kiện đọc trực tiếp phương thức và M1 hiện chặn được các biến thể sai điểm đã thử. Chưa tìm thấy phản chứng vượt toàn bộ các điều kiện ấy.

Đã đo trực tiếp hai chốt `bang` của M2. Mode đích là `0644` trên bản thử và `0444` sau đột biến. Nguồn được phục hồi về `0644` ở cả hai trường hợp.

| Phản chứng N4(a) | Commit tạm | rc | Tổng | `DONG_CHOT` |
|---|---|---:|---|---:|
| Gỡ bước 3 | `b02efa6` | 1 | 22/23 · 95/95 | 0 |
| Đổi tên `t` | `0cb3628` | 1 | 22/23 · 95/95 | 0 |
| Xóa neo P0/O2 | `8ed33ec` | 1 | 3/23 · 91/95 | 0 |

Cả ba đều bị N4 bác đúng. Tín hiệu lần lượt là `PermissionError`, `ten_khac` và `mat neo hang P0/O2: 0`.

### N7, N8 và lời miễn

Đã thực thi các hàm K6/K7 nguyên văn từ `packet_loop.py` trên fixture.

- `k7_run` hợp lệ trả 0. **19/19** biến thể sai trả 12, bao gồm run đỏ, job đỏ, skipped, sai SHA, workflow, attempt, thiếu trang và dữ liệu mâu thuẫn.
- K6 nhận một ID M2 `passed` với rc 0. R2 đã loại đường nghiệm thu này.
- Mô phỏng nhánh chọn nền Windows trả 93/93 đột biến và đúng hai ID POSIX bị loại.
- Thiếu từng trường metadata miễn vẫn cho K6/K7 rc 0/0. Phần kiểm thủ công ở r2 vì vậy cần được giữ.
- K6 thực tế có `strip()` khi đọc dòng miễn, còn K7 so dòng thô. Yêu cầu viết nguyên dòng của r2 vẫn phù hợp.
- Miễn thông thường có thể khiến K7 bỏ qua run đỏ ở mức máy. R2 đã quy định riêng `mien_cong:` cho trường hợp `failure`.

Chưa chạy Windows native hoặc CI thật.

## 5. BẢNG LỚP

Nguồn lịch sử wp2028 là `8759eb82924320755272b927770663d730448382`. Ba bản ghi `dac_ta-{1,2,3}` đều qua `kiem-verdict`, rc 0.

Tự đếm theo Q4 được **23 lần xuất hiện, 15 lớp phân biệt**. Ba lớp xuất hiện ba lần, hai lớp xuất hiện hai lần, mười lớp xuất hiện một lần. Mục 10 và bảng đếm sau lượt 1 tại mục 12 đúng.

| `class_slug` | Lượt wp2028 | Kế thừa | Finding wp2045 | Cao nhất mở | Cách đóng lớp |
|---|---|---:|---|---|---|
| `mau-so-dot-bien-theo-nen` | 1,2,3 | 2 | D1-F1 | Đóng | N8 chặn thiếu miễn, giữ điều kiện mở lại đường ID |
| `do-nen-khong-truyen-loi` | 1,2,3 | 2 | D1-F3 | P2 | Kiểm từng rc thiết lập, DAC, Git, parse và khôi phục |
| `dot-bien-khong-khoa-diem-thay` | 1,2,3 | 2 | Không | — | Hunk đúng câu chạy thật, xác nhận M1 trực tiếp |
| `tin-hieu-khong-dung-chot-ca` | 1,2 | 2 | Không | — | Đúng nguyên dòng chốt, đủ ba phản chứng |
| `thieu-ket-qua-tung-job` | 1,2 | 2 | Không | — | K7 kiểm run và jobs, 19 phản chứng bị bác |
| `mien-thieu-truong-bat-buoc` | — | 0 | D1-F13 | Đóng | Đủ bốn trường, readback và phân biệt failure |
| `ruff-chi-so-tong-so-finding` | — | 0 | D1-F14 | P3 | So danh tính có giữ số lần xuất hiện |
| `doi-chieu-thieu-dinh-danh-luot-do` | 3 | 0 | D2-F15 | P2 | Cách ly hiện vật, kiểm hai lượt xen kẽ |
| `doi-chung-duong-bi-xep-khong-do-duoc` | — | 0 | D2-F16 | P3 | Phân biệt đúng đối chứng dương và âm |

**Tổng hợp hội tụ**

- Bốn lớp mở ở lượt trước, hai lớp được xác nhận đóng.
- Tỷ lệ `|F|/|U| = 2/4 = 50%`.
- Hai lớp có finding mới so với lượt trước.
- `do-nen-khong-truyen-loi` đạt lần xuất hiện thứ tư, gồm hai lần kế thừa và hai lượt wp2045.

Theo ADR-0069 Q4 và Q6, phiên điều phối phải dừng vá để xét lại cách làm và ghi mục sổ mới neo lượt này:

```text
lop=do-nen-khong-truyen-loi loai=dac_ta luot=2
```

Mục sổ lượt 1 không thay được mục sổ này. Nếu lớp ấy xuất hiện thêm một lượt không approve, sẽ chạm lần thứ năm và phải tách theo Q3.

## 6. Giới hạn và bản ghi verdict

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, dòng khai, lịch sử lớp, N1–N5 trên bản thử, `git diff --check`, phản chứng N4, fixture K7, `doctrine-scan` 20 tệp, Ruff pin/probe 3 mục |
| `failed` | Bốn finding nêu trên. Bare Ruff trả 1 ở cả base và H thử do F541 nền |
| `skipped` | Không có ca bị bỏ qua trong các lượt Linux thực đo |
| `not_run` | Windows native, CI PR, full mutant audit thật, selftest toàn kho |
| `not_measured` | Nhánh `capsh`, người dùng thường, model và effort phục vụ, toàn bộ bộ đếm launcher |

Checkout review giữ nguyên HEAD, tree, index và băm tổng nội dung tracked ở hai mốc. Không phát sinh tệp untracked hoặc ignored. Snapshot chỉ chứng minh trạng thái quan sát được ở hai mốc.

**Bản ghi verdict_lop.v1**

`/tmp/wp2045-d2/dac_ta-2.json`

SHA-256 `359cf78752676d5a332b1fdaba9994165b06b9b590cec2cc476b8f3266a3ef52`

Bằng chứng và hướng dẫn tái hiện ở `/tmp/wp2045-d2/phep-do.md`. Các commit thử được giữ trong `trials.bundle`. Đã dọn các clone tạm sau khi xác minh bundle.

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2045-d2/dac_ta-2.json --truoc ops/specs/wp2045/review/verdict_lop/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2045 dac_ta-2 ket_luan=changes_requested
rc=0
```

JSON chứa đúng sáu lớp theo Q5. Bảng Markdown giữ đủ năm lớp kế thừa.

KET_LUAN: request_changes
