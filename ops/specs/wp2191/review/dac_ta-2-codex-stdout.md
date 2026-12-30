# REVIEW ĐẶC TẢ wp2191 r2 — lượt 2

**Đề nghị sửa.** Còn 6 finding thuộc 6 lớp mở, gồm 3 P1, 2 P2 và 1 P3. Không có P0.

Phép giao hai tập commit và fixture ba mốc đã hoạt động đúng trong các ca được đo. Tuy nhiên, tôi tái hiện được K2 cho qua thay đổi workflow cần chặn, bộ chạy cấp tín dụng cho ca bị bỏ qua và tiêu chí N4 nhận bằng chứng CI không nhất quán.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2191-spec-r1` |
| `reviewed_sha` | `d9d2b73b3cf57eb0d057405996dc2b23949e4eaa` |
| Tree | `57efe20e7d67f265de670e9d22ef47d12001d9e5` |
| Base | `60404e6a4815962d81a3a197362996f137bd251d` |
| Revision | 2 |
| Blob đặc tả | `280ca94861f960e270b3a480f9e7cd7b3ac2ff9a` |
| SHA-256 | `bfb58656f7c1594a0e9c37517388f86d1f0ab53e1ec2bb973f28efbec1e42746` |
| Review Class | `sensitive`, classifier xác nhận |
| Provider | `openai_codex` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Model family | `openai` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Run ID | `87fa5333740546b88aee2e603fb679c3` |
| Sandbox | `workspace-write`, tuân thủ chỉ đọc checkout |

Băm blob Git và bản trên đĩa khớp trước khi đọc. Đây là review đặc tả `proposed`, chưa có generation thi công. Các phép đo M1–M3 sử dụng bản mô phỏng độc lập trong scratch.

## FINDINGS

### F03 — P1 — `k2-nguon-goc-nhanh-dich`

**Vị trí** — `ops/specs/wp2191.md:154–169`, `packet_loop.py:2666–2676,3248–3269,5399–5408`.

Bước 0 bắt đầu quá muộn. Kiểm kho nông, lấy tip remote và kiểm commit diễn ra trong môi trường Git khác với phép duyệt lịch sử.

**Bằng chứng tự đo**

Dựng đồ thị A2 với U là commit trên nhánh phụ sau B, đổi workflow. Commit gộp M giữ workflow của B.

| Phép thử qua `_c1106` | rc |
|---|---:|
| Kho đầy đủ, M1 r2 | 12 |
| Kho nông, không có biến môi trường ghi đè | 12 |
| Kho nông, kiểm ban đầu thấy `false`, bước 0 đổi môi trường | **0** |
| Cùng fixture, đọc nhất quán ngoài phạm vi bước 0 | 12 |
| Phục hồi kho đầy đủ | 12 |

Trong lần lỗi, `GIT_SHALLOW_FILE` rỗng khiến kiểm ban đầu thấy kho đầy đủ. Sau khi `_1174_git_env()` lọc biến này, P mất U. Tôi đo trực tiếp tập P trước và sau, từ ba commit xuống hai.

Phản chứng độc lập thứ hai dùng hai clone tạm có cùng H nhưng tip `origin` khác nhau. Kế thừa `GIT_DIR` của clone còn ở B làm CLI trả 0. Chạy trên đúng root trả 12.

Các ca graft và replace của r1 đã được khắc phục. Lỗi mới xuất hiện tại biên chuyển môi trường.

**Đề xuất**

Xác lập một nguồn Git nhất quán ngay từ phép kiểm kho nông. Tách nhu cầu xác thực mạng khỏi các biến chọn repository, object và lịch sử. Thêm hai phản chứng trên cùng đối chứng worktree hợp lệ. Kiểm riêng nguy cơ làm hỏng xác thực remote khi cô lập môi trường.

### F05 — P1 — `doi-chung-va-do-phu-r1`

**Vị trí** — `tap_trung.py:80–85,108–125,146–160,164–176`, đặc tả dòng 202–207 và 245–248.

Bộ chạy vẫn báo xanh giả khi một đột biến đỏ sẵn có ca đích bị bỏ qua.

**Bằng chứng tự đo trên module thật**

Tôi mô phỏng M1, M2 và hai ca thay thế A2, A3. Giữ đủ 32 đột biến cũ còn lại, khớp từng trường với kỳ vọng nền. Sau đó cho riêng đích của `k2g2156_bo_loc_event` ném `BoQua` từ `OSError` dưới đột biến ấy.

```text
PROBE do_san BoQua from OSError
HET_DO_SAN k2g2156_bo_loc_event
TAP_TRUNG: ca=27 tin_dung=2 giu_mau=32 do_san=2 loi=0 rc=0
```

Nhánh `do_san` coi mọi kết quả khác `None` là hết đỏ sẵn. `BoQua` vì thế được ghi nhận như cải thiện.

Các phản chứng bổ sung trên module giả cho kết quả sau.

| Biến thể | Kết quả |
|---|---|
| `BoQua` thuộc module gốc ở mutant thường | `CU_SONG`, rc 1 |
| `BoQua` thuộc module harness đột biến | **rc 0** |
| `BoQua` ở mutant `do_san` | **`HET_DO_SAN`, rc 0** |
| Mutant mới có đích trộn T và G, ghi lại kỳ vọng | **`tin_dung=0`, rc 0** |
| Bỏ kiểm `BoQua` trong runner rồi chạy bộ tự kiểm | **17/17, rc 0** |

Ở mutant sửa harness, `suite.BoQua` và `m.BoQua` là hai lớp khác nhau. Dòng 159 kiểm lớp của module gốc.

Trường hợp đích trộn nhóm cho thấy giới hạn của danh sách kỳ vọng tự sinh, cần kiểm độc lập với bảng nghiệm thu.

**Đề xuất**

Phân loại kết quả bằng chính module đã chạy từng mutant. Tách `SONG`, `GIET`, `BO_QUA` và `TIN_DUNG_GIA` trước khi xử lý `do_san`. Chỉ ghi `HET_DO_SAN` khi có bằng chứng chết hợp lệ. Khóa danh sách mutant bắt buộc từ bảng A, bổ sung các phản chứng trên vào bộ tự kiểm. Giữ phạm vi ca cũ theo mục 8.

### F07 — P1 — `dieu-kien-va-dau-ra-ca-comment`

**Vị trí** — đặc tả dòng 176–190, `packet_loop.py:338–350,3614–3624,4312–4320`.

M3 đã giữ được luồng và khoảng trắng đầu dòng. Tuy nhiên, quy tắc mọi kiểm thất bại đều ném `ChotWp2191` vẫn cấp tín dụng cho lỗi CLI ngoài tính chất cần đo.

Tôi chạy A3 qua `_c1106`, dùng helper mô phỏng đúng M3. Một biến thể làm CLI con thoát 2 với hai luồng rỗng dưới mutant.

```text
child 2 ''
TAP_TRUNG: ca=4 tin_dung=1 giu_mau=0 do_san=0 loi=0 rc=0
```

Cả chế độ ghi và đọc kỳ vọng đều trả 0.

| Phản chứng helper | Kết quả |
|---|---|
| Chuyển dòng K2 sang stdout | Bắt được |
| UTF-8 hỏng hoặc banner traceback | `TIN_DUNG_GIA` |
| rc âm, hai luồng rỗng | **`GIET`** |
| Thêm lỗi K0 ngoài K2 | **`GIET`** |
| `dat` có dòng thành công kèm miễn K2 | **Đạt** |
| Dòng chặn hợp lệ với CRLF | **Bị coi là sai** |

Tôi mô phỏng CRLF bằng `TextIOWrapper(newline="\r\n")` và `_cung_hoa_stdout()`. Tách bằng `"\n"` giữ lại `\r` ở cuối dòng. Đây là phép đo mô phỏng trên Linux, chưa chạy Windows native.

**Đề xuất**

Phân loại lỗi thực thi trước khi xét kết quả nghiệp vụ. Chỉ cấp tín dụng khi kết quả thay đổi đúng tính chất K2 của mutant. Khóa dòng thành công theo H, bác miễn ngoài dự kiến và kiểm dấu hiệu mâu thuẫn trên cả hai luồng. Xử lý LF/CRLF có chủ đích, giữ nguyên khoảng trắng nội dung.

### F06 — P2 — `neo-va-ngu-nghia-dot-bien`

**Vị trí** — đặc tả dòng 222–243, `packet_loop_test.py:5577–5594,9300–9346`.

A12 đã bắt được lỗi bỏ Q. A16 và A18 còn hai điểm chưa khép kín.

**A16.** Dòng 235 ghi Q có hai đối số sau `rev-list`. Lời gọi thực tế đo được là:

```python
("rev-list", "<H>..<M_tip>")
```

Có một đối số sau tên lệnh. Nếu làm đúng lời mô tả số lượng, helper sẽ không tiêm vào Q.

Khi dùng đúng tuple, tôi tiêm riêng từng vế a–g, mỗi vế đúng một lần. Cả bảy đều cho thông điệp `KHÔNG ĐO ĐƯỢC` tương ứng. Bỏ phép kiểm chuyển thành thông điệp chặn thường, vẫn rc 12. Do đó phải so nguyên dòng.

**A18.** Bốn mutant quy định đều bị bắt. Tuy nhiên, thay kiểm đúng kiểu bằng `isinstance(ex, ChotWp2191)` vẫn qua sáu vế.

| Phép đo A18 bằng runner thật | Kết quả |
|---|---|
| Bốn mutant quy định | rc 0, cả bốn bị giết |
| Thêm mutant nhận lớp con | rc 1, `KHONG_GIET` |
| Thêm ca ném lớp con | rc 0, cả năm bị giết |

Ngoài ra, `ChotWp2191(ten)` được `_phan_loai_giet` xếp `GIET` nhưng chuỗi của nó không khớp tiền tố runner yêu cầu. Dạng hai đối số khớp.

**Đề xuất**

Sửa mô tả tuple Q, giữ kiểm đúng số lần tiêm. Thêm phản chứng lớp con, quy định rõ tín hiệu ngoài của A18 và kiểm tính tương thích giữa classifier với runner. Tránh để mutant sửa classifier đồng thời làm sai thước đo của chính nó.

### F09 — P2 — `phan-chung-kiem-tra-chung`

**Vị trí** — đặc tả dòng 249–266, `packet_loop.py:2586–2634,3272–3328`.

N4 đã nối job với attempt. Điều kiện hiện tại vẫn chưa đủ để nhận diện check-run có quyền quyết định.

Tôi dựng sáu context, hai workflow và chạy bộ đối chiếu theo đúng các điều kiện N4, sau đó so với `_kiem_ci` trên cùng dữ liệu thử nghiệm.

| Dữ liệu | N4 r2 | `_kiem_ci` |
|---|---|---|
| Đầy đủ, đúng | Đạt | Đạt |
| Job attempt cũ hoặc run khác | Đỏ | Đỏ |
| Job trỏ check khác tên | Đỏ | Đỏ |
| Check sai `head_sha` | **Đạt** | rc 12 |
| Run có conclusion `failure` | **Đạt** | rc 12 |
| Check cùng tên, cùng suite mới hơn bị đỏ | **Đạt** | rc 12 |
| Job trỏ check cũ 405 thay 505 cùng tên và suite | **Đạt** | rc 12 |
| ID check lệch URL | **Đạt** | rc 12 |

Phép so `_kiem_ci` sử dụng danh sách sáu context thử nghiệm, không áp bộ lọc PR trong bảng trên. Tôi kiểm riêng đối chứng hai PR cùng H, sai PR, ID trùng và thiếu trang. Các trường hợp ấy cho đúng màu.

**Đề xuất**

Bổ sung kiểm H, định danh URL/ID, kết luận run, check mới nhất cùng suite và tên. Thêm phản chứng đổi liên kết giữa hai check cùng tên. Giữ đối chứng PR khác cùng H và dẫn riêng nghĩa vụ bốn mốc CI PR của §10.2.2. Tránh loại nhầm check của suite độc lập.

### F11 — P3 — `moc-do-va-bo-dem`

**Vị trí** — đặc tả dòng 14–16, 127–131, 299–318 và 354–356.

Các giá trị giờ đã khớp nhưng lời khai vị trí giờ còn sai.

| Log | Vị trí giờ UTC |
|---|---|
| `k2_giao.log` | Dòng cuối |
| `k2_canh5.log` | Dòng cuối |
| `k2_lich_su.log` | Dòng cuối |
| `tap_trung_dot_bien.log` | Dòng cuối |
| `tap_trung_test.log` | Dòng thứ ba từ cuối |
| `nen-r2.log` | Dòng thứ ba từ cuối |

Hai log cuối ghi giờ trước dòng tổng và `rc=0`.

Nguồn `d1`, `d2` đã khớp verdict wp2182 lượt 3. Giờ kết thúc và băm hai hiện vật lượt 1 khớp [comment 8231247579](https://github.com/ducthangho/tra-luat/issues/2191#issuecomment-8231247579).

**Đề xuất**

Sửa mô tả cách lấy giờ theo từng loại log và kiểm tự động trên toàn bộ danh sách hiện vật. Giữ định dạng dòng kết quả mà runner đã cam kết.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `d46d8f1d7ece1badd24b7521072e35a8b72db71d`, SHA-256 `84bd7b3d96e9289da3ba3b6440701ccca0b9d2c84d8595c0e0a2080125fc24d6`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F03 | **VÁ SINH LỖI MỚI** | Graft và replace đã bị bắt. Chuyển môi trường giữa hai bước làm trường hợp kho nông từ rc 12 thành 0. |
| F05 | **VÁ HỜ** | RuntimeError, BoQua của ca mới và thiếu ID đã bị bắt. BoQua thuộc `do_san` và harness đột biến vẫn xanh giả. |
| F06 | **VÁ HỜ** | A12 phân biệt bỏ Q. A16 sai số đối số Q. A18 còn lọt lớp con. |
| F07 | **VÁ SINH LỖI MỚI** | Giữ được luồng và khoảng trắng nhưng cấp tín dụng cho CLI thoát 2, xử lý sai CRLF mô phỏng. |
| F09 | **VÁ HỜ** | Đã bắt sai attempt và sửa numstat. Vẫn nhận check cũ cùng tên, suite và check sai H. |
| F11 | **VÁ HỜ** | Nguồn và giờ đã khớp. Chỉ 4/6 log có giờ ở dòng cuối. |
| F12 | **ĐÃ VÁ THẬT** | A11 tách ba mốc trả 0. Hai mutant trả 12 chỉ thiếu K2. Đổi riêng `--base=B` tái hiện lỗi K0 và K6. |
| F13 | **ĐÃ VÁ THẬT** | Đếm lại ba verdict tiền nhiệm và lượt 1. Hiệu hai chiều của chín cặp slug/số lần là tập rỗng. |

## BẢNG LỚP

Nguồn kế thừa là `3f968075255282e67b861eda6d61583ee4398310`. Nguồn lượt 1 và lượt 2 là hai SHA đã ghi ở trên.

| `class_slug` | Finding lượt 2 | Mức mở | Số lần sau lượt 2 | Phép kiểm đóng lớp |
|---|---|---|---:|---|
| `k2-nguon-goc-nhanh-dich` | F03 | P1 | 4 | Nhất quán nguồn Git, kho nông, remote, graft, replace và worktree |
| `doi-chung-va-do-phu-r1` | F05 | P1 | 4 | Đúng phân loại của module thực thi, `do_san`, ID và tập mutant |
| `neo-va-ngu-nghia-dot-bien` | F06 | P2 | 2 | Tiêm đúng tuple, bắt lớp con và tín hiệu đúng dạng |
| `dieu-kien-va-dau-ra-ca-comment` | F07 | P1 | 4 | Lỗi CLI không nhận tín dụng, đúng hai luồng và EOL |
| `phan-chung-kiem-tra-chung` | F09 | P2 | 4 | Đúng H, run, attempt, job và check quyết định |
| `moc-do-va-bo-dem` | F11 | P3 | 4 | Vị trí giờ, nguồn và bộ đếm khớp từng hiện vật |
| `ke-thua-lop` | — | Đóng | 1 | Đối chiếu đủ lịch sử ba verdict |

F12 đóng ở mức finding. Lớp của nó vẫn mở vì F03. Hai biểu hiện cần cách sửa riêng do một bên thuộc fixture và bên kia thuộc nguồn Git của mã sản phẩm.

Hai lớp kế thừa `k2-lich-su-theo-duong-dan` và `tuong-thich-gop-comment` giữ số lần 2, không phát sinh finding lượt này.

Tôi đã đọc [mục sổ lượt 1](https://github.com/ducthangho/tra-luat/issues/2191#issuecomment-8231254504), thấy đủ năm slug, thời điểm tạo và sửa cùng `2026-12-30T18:52:01Z`.

**Năm lớp đạt lần xuất hiện thứ tư cần mục sổ `xet_lai_cach_lam` mới**, neo `loai=dac_ta luot=2`. Nghĩa vụ này thuộc phiên điều phối. Tôi không đăng sổ lên GitHub.

## TỶ LỆ HỘI TỤ

Theo ADR-0069 Q4 và protocol §12, chuyển tiếp `dac_ta-1 → dac_ta-2` có:

- `|U| = 7` lớp mở ở lượt trước.
- `|F| = 1` lớp được xác minh đóng hoàn toàn, `ke-thua-lop`.
- **Tỷ lệ 1/7 = 14,29%.**
- Lớp mới 0, lớp tái mở 0.

Đây là chuyển tiếp đầu tiên dưới 50% của chuỗi review đặc tả wp2191. Chưa đủ hai chuyển tiếp liên tiếp để kích hoạt dừng cứng theo tỷ lệ.

Chưa có lớp đạt lần thứ năm. Giữ nguyên các điều kiện dừng độc lập khác.

## TỰ ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, quyền root. Clone nền detached trên exact base, `core.abbrev=7`.

### Phép đo nền và hiện vật

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} origin/master` | 0 | Khớp định danh |
| `sha256sum ops/specs/wp2191.md` và băm blob Git | 0 | Khớp băm được giao |
| `git diff --check origin/master..HEAD` | 0 | Sạch |
| `_spec_merge`, `_kiem_spec_ref` với lease giả lập | 0 | 30.533 byte, `None` |
| Ba phép kiểm OID land của từng ADR-0053, ADR-0055 | 0/128/0 | Đúng điều kiện hiệu lực trên ref được cấp |
| `python3 "$DO/tap_trung_test.py" "$DO/tap_trung.py"` | 0 | 17/17 |
| `python3 "$DO/k2_canh5.py" "$R/cases"` | 0 | 23/23, chín mutant đổi màu |
| `python3 "$DO/k2_giao.py" "$R/graph" 874533 72 1050` | 0 | 1.050 bộ, lệnh gộp lệch 270, giao lệch 0 |
| `python3 "$DO/k2_lich_su.py" "$SRC" 150` | 0 | 52/18/18, lệch 34, dài nhất 673 |
| `python3 "$R/runnerprobe.py"` | 0 | Tái hiện các đường xanh giả F05 |
| `python3 "$R/extra.py"` | 0 | Năm phản chứng và đối chứng Git bổ sung |
| `python3 "$R/inject.py"` | 0 | Bảy vế A16, đúng một lần tiêm mỗi vế |
| `python3 "$R/m2m3.py"` | 0 | Phân loại ngoại lệ và đầu ra CLI |
| `python3 "$R/n4.py"` | 0 | Sáu context, hai workflow và phản chứng JSON |
| Ruff pin/probe contract | 0 | `RUFF_CONTRACT 3 []` |

Các script đo trả rc 0 khi hoàn thành phép đo. Kết quả sai của đối tượng được đo được giữ riêng trong FINDINGS.

### Ma trận A1–A18

| Ca | Nền | M1 r2 | Mutant tiêu chí |
|---|---:|---:|---|
| A1 | 12 | 0 | 12 |
| A2 | 12 | 12 | 0 |
| A3 | 12 | 12 | 0 |
| A4 | 12 | 12 | 0 |
| A5 | 12 | 0 | 12 |
| A6 | 12 | 0 | 12 |
| A7 | 12 | 12 | 0 |
| A8 | 12 | 12 | 0 |
| A9, cả hai hình dạng | 12 | 12 | 0 |
| A10 | 12 | 12 | 0 |
| A11 | 12 | 0 | 12, 12 |
| A12 | 0 | 0 | 12 |
| A13 | 0 | 12 KDD | 0 |
| A14 | 0 | 12 | 0 |
| A15 | 12 | 0 | 12 |
| A16 | — | 12 KDD, bảy vế | 12 chặn thường |
| A17 | 12 | 12 KDD | 12 chặn thường |
| A18 | — | Đạt sáu vế M2 | Bắt bốn mutant quy định, lọt mutant lớp con |

KDD là thông điệp `KHÔNG ĐO ĐƯỢC`. A16 và A17 phân biệt bằng thông điệp nguyên dòng.

Tôi đã xác minh trực tiếp định dạng stderr trên nền cho cả ca chặn và hai vế `k2g2156_a3_ls_tree`.

Trong quá trình dựng phép đo, fixture A4 ban đầu thiếu workflow cũ và A17 còn tệp ngoài index. Đã sửa công cụ đo trong scratch rồi chạy lại ma trận. Không dùng kết quả lỗi setup để kết luận.

### Bộ chạy tập trung trên clone sạch của base

```bash
python3 "$DO/tap_trung.py" --ghi-ky-vong "$R/kv.json" \
  .claude/dev/packet_loop_test.py --giu-mau k2g2156_ < /dev/null
```

rc 0.

```text
TAP_TRUNG: ca=25 tin_dung=0 giu_mau=34 do_san=2 loi=0 rc=0
```

`cmp` với `ky_vong_nen.json` trả 0. Log khớp `nen-r2.log` sau khi chuẩn hóa đường dẫn, SHA động, giờ và dòng rc do trình bọc ghi.

```bash
python3 "$DO/tap_trung.py" --ky-vong "$DO/ky_vong_nen.json" \
  .claude/dev/packet_loop_test.py \
  --tin-dung khong_co_wp2191_ --giu-mau k2g2156_ < /dev/null
```

rc 1 đúng kỳ vọng.

```text
LOI_TIEN_TO khong_co_wp2191_
LOI_TIEN_TO tin_dung_rong
TAP_TRUNG: ca=25 tin_dung=0 giu_mau=34 do_san=2 loi=2 rc=1
```

### R2 và Ruff

```bash
python3 -m ruff check --no-cache --select F --output-format concise \
  .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py
```

rc 1, đúng 16 lỗi nền.

| Tệp | F841 | F401 | F541 | F811 |
|---|---:|---:|---:|---:|
| `packet_loop.py` | 3 | 0 | 0 | 0 |
| `packet_loop_test.py` | 0 | 8 | 2 | 3 |

Thêm biến cục bộ không dùng trong bản sao làm F841 tăng từ 3 lên 4. R2 phân biệt được.

Trên nền có 34 neo K2 duy nhất. Mô phỏng M1 làm mất đúng hai neo được chỉ định thay thế.

### Windows và M9

Áp ADR-0060 M3 theo đúng thứ tự.

1. Không thuộc làn lưu trữ M8.
2. Khớp **`required`** vì write set dự kiến chạm `.claude/dev/**`. Diff hồ sơ cũng thêm Python sử dụng `subprocess` và `pathlib`.
3. Dừng tại bước 2.

`_phan_loai_windows` trả `required`. `_cham_m9` trả `True`.

Windows và `full_mutant_audit` chưa chạy trong review đặc tả. Không có miễn áp dụng.

### Trạng thái và giới hạn

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, classifier, 23 ca Git, đồ thị ngẫu nhiên, lịch sử thật, tái lập kỳ vọng nền và validator |
| `failed` | Ruff nền, hai mutant sống của nền và các phản chứng nghiệm thu trong FINDINGS |
| `skipped` | Không có ca bị bỏ qua trong lượt nền thực tế |
| `not_run` | Windows native, full mutant audit, selftest trọn bộ, CI PR/master và gate trên H thi công |
| `not_measured` | Model/effort phục vụ, ruleset trực tiếp, provenance của run CI thật, bộ nhớ và kích thước diff bản thi công |

Lease wp2188 đã được đọc tại `7c88c79dc87e92f1d12ae2e2dc868b03c582efdb`. Nó giữ `packet_loop_test.py` tới `2026-12-31T18:22:34Z`. Giữ điều kiện đo lại và ra revision mới khi write set thay đổi.

HEAD, tree, băm index và băm tổng nội dung tracked khớp tại hai mốc quan sát. Không phát sinh tệp untracked hoặc ignored mới. `.codex/` là mount có sẵn. Đã dọn bản sao tạm. `/tmp/.git` là mount trống chỉ đọc có sẵn trước lượt review và vẫn trống. Không đăng gì lên GitHub.

## Bản ghi verdict_lop

Đã ghi `/tmp/wp2191-d2/dac_ta-2.json`.

SHA-256 `145780afab09426b79a7f42759cca6aba2e9c6109c4f5878a1f5cacb7d90717a`.

```bash
python3 .claude/dev/packet_loop.py kiem-verdict \
  /tmp/wp2191-d2/dac_ta-2.json \
  --truoc ops/specs/wp2191/review/verdict_lop/dac_ta-1.json
```

**rc 0**, xác minh lại sau khi dọn scratch.

```text
kiem-verdict HỢP LỆ: wp2191 dac_ta-2 ket_luan=changes_requested
```

KET_LUAN: request_changes
