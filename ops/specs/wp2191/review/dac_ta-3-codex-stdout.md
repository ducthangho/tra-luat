# REVIEW ĐẶC TẢ wp2191 r3 — lượt 3

**Đề nghị sửa.** Còn 6 finding thuộc 6 lớp mở, gồm 3 P1, 2 P2 và 1 P3. Không có P0.

**Dừng cứng theo ADR-0069 Q4.** Năm lớp đã xuất hiện lần thứ năm. Hai chuyển tiếp liên tiếp có tỷ lệ hội tụ dưới 50%. Packet phải tách theo Q3 mục 2.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2191-spec-r1` |
| `reviewed_sha` | `93935f60f98eec9834974a1105f831ceb80578fe` |
| Tree | `4a70c71f751cf8d62d1c278bc25ab30d3dfdcad1` |
| Base | `60404e6a4815962d81a3a197362996f137bd251d` |
| Revision | 3 |
| Blob đặc tả | `92e3893ce0138707631a41c1dc77fce644a61fd3` |
| SHA-256 | `a3cccc9404ae2aec69aa9fe6b0b63b9ae23632251b43055b6345c4bc8a27f53d` |
| Review Class | `sensitive`, classifier xác nhận |
| Provider | `openai_codex` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Model family | `openai` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Run ID | `1c438b06e48742bb8fad860e12041a8e` |
| Sandbox | `workspace-write`, tuân thủ chỉ đọc checkout |

Băm blob Git và bản trên đĩa khớp trước khi đọc. Đặc tả ở trạng thái `proposed`, chưa có generation thi công. Effective write set gồm `packet_loop.py` và `packet_loop_test.py` trong `.claude/dev/`. Lease wp2188 r3 g1 tại ref được cấp có giữ tệp test như đặc tả khai.

## FINDINGS

### F03 — P1 — `k2-nguon-goc-nhanh-dich`

**Vị trí** — `ops/specs/wp2191.md:105–114,177–195,368–369`, `do/k2_canh6.py:19–25,109–117`.

M1 r3 đã thống nhất môi trường giữa các lời gọi Git. Tuy nhiên, cấu hình Git được thừa kế vẫn có thể thay đổi nguồn mà `ls-remote` đọc.

**Bằng chứng tự đo**

Dựng hai remote cục bộ cùng H. Remote thật có workflow đã đổi rồi khôi phục sau B. Bản sao còn ở B.

| Môi trường | Tip đọc được | K2 rc |
|---|---|---:|
| Mặc định | `21f1e42ca948` | 12 |
| `GIT_CONFIG_COUNT`, cấu hình `user.name` | `21f1e42ca948` | 12 |
| `GIT_CONFIG_COUNT`, cấu hình `url.insteadOf` chọn bản sao | `779b248c6d72` | **0** |
| Cấu hình tương đương qua `GIT_CONFIG_PARAMETERS` | `779b248c6d72` | **0** |

Hai trường hợp cuối cũng trả 0 qua `_c1106`.

Tôi kiểm thêm được:

- Cả 13 tên bị từ chối đúng thứ tự, kể cả giá trị rỗng, trước bất kỳ lời gọi Git nào của hàm.
- Cả 11 lời gọi Git trong ca đối chứng đều mang `--no-replace-objects` và giữ môi trường thừa kế.
- `CHON` của `k2_canh6.py` thiếu `GIT_CONFIG`, `GIT_PREFIX`, `GIT_IMPLICIT_WORK_TREE`, thừa `GIT_CEILING_DIRECTORIES`, `GIT_DISCOVERY_ACROSS_FILESYSTEM`. Ba biến thiếu đều cho `dat` trong mô phỏng của hiện vật, trong khi M1 từ chối.

Mục 8.6 đã khai giới hạn về cấu hình ảnh hưởng `rev-list` và `ls-tree`. Phản chứng trên thay đổi chính tip remote trước hai phép đo ấy.

**Đề xuất** — Xác minh nguồn remote hiệu lực trước khi tin tip, giữ riêng cấu hình cần thiết cho xác thực và kiểm bằng remote cục bộ có cùng H nhưng khác tip. Đồng bộ tập biến của hiện vật với M1.

### F05 — P1 — `doi-chung-va-do-phu-r1`

**Vị trí** — `do/tap_trung.py:76–93,121–137,178–194`, `packet_loop_test.py:9300–9338`, đặc tả dòng 229–235 và 283–288.

Bộ chạy vẫn có đường xanh giả khi hai ca cùng ID. `chay_suite` ghi kết quả vào dictionary theo tên, nên kết quả sau có thể ghi đè lỗi trước.

**Bằng chứng tự đo trên harness thật**, với cùng tệp kỳ vọng A3 và M2 mô phỏng:

| Biến thể | Kết quả |
|---|---|
| Đối chứng chuẩn | rc 0 |
| `doctrine_scan_sach_xanh` đỏ dưới mutant | `DOI_CHUNG_CHET`, rc 1 |
| Thêm ca cùng ID trả `None` ở cuối `CASES` | **rc 0** |
| Ca nền trùng ID ném `RuntimeError` trước ca đạt | **rc 0** |

Hai lần xanh giả đều in `ca=6 tin_dung=1 giu_mau=0 do_san=0 loi=0 rc=0`.

Trên module giả, tôi còn đo được 22 tên đột biến cùng dùng một phép thay và một ca đích, gán đủ A1–A22, vẫn cho `tin_dung=22`, rc 0. Đổi chéo mã tiêu chí giữa hai đột biến cũng qua. Việc review thủ công `bang_a` vẫn cần thiết để xác nhận quan hệ đích và tiêu chí.

Các phản chứng cũ về `BoQua`, module đột biến và đích trộn nhóm đã được bắt.

**Đề xuất** — Kiểm tính duy nhất của ID trước mỗi lượt chạy, kể cả module sau đột biến. Đối chiếu bảng nghiệm thu với tập đích và phép thay thực tế, bổ sung phản chứng trùng ID cho ca nền, ca đích và đối chứng.

### F07 — P1 — `dieu-kien-va-dau-ra-ca-comment`

**Vị trí** — đặc tả dòng 209–222, `do/k2g_trang_thai.py:31–51`, `packet_loop.py:3614–3624,4312–4319`, `packet_loop_test.py:23063–23076`.

M3 có hai vấn đề độc lập trong cùng lớp đầu ra.

**Thứ nhất, phép đo bắt buộc trước khi viết ca làm Executor phải dừng ngay trên base.**

Tôi chạy nguyên `k2g2156_a3_ls_tree` trên clone sạch `60404e6`, thu bytes thật của `_c1106`.

| Vế | rc | M3 |
|---|---:|---|
| Workflow là symlink | 12 | **`CliSapDo`** |
| Workflow vắng | 12 | `kdd` |

Vế symlink có diff `120000 → 000000`, xóa `.github/workflows/ci.yml` giữa master và H. CLI in đồng thời lỗi K2 và K6 Windows. Dòng cuối là:

```text
CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2 CI; K6 Windows
```

M3 bác đầu ra này đúng hợp đồng. Dòng 216–217 của đặc tả lại bắt dừng nếu bất kỳ đầu ra nào bị bác.

**Thứ hai, lỗi nội bộ vẫn được cấp tín dụng.**

`_dk` chuyển một số ngoại lệ thành dòng K2 có dạng `KHÔNG ĐO ĐƯỢC (TypeError: …)`. M3 chỉ nhận tiền tố `KHÔNG ĐO ĐƯỢC: ` là `kdd`, nên xếp lỗi này vào `chan`.

| Đột biến thử ở A3 | CLI | Bộ chạy |
|---|---|---|
| Bỏ câu chặn | `dat` | rc 0, giết đúng |
| Gây `TypeError` | `chan`, thông điệp lỗi nội bộ | **rc 0, cấp tín dụng** |
| Gây `KeyError` | `chan`, thông điệp lỗi nội bộ | **rc 0, cấp tín dụng** |
| `SystemExit(2)` bên trong `_dk` | `chan`, thông điệp `đỏ` | **rc 0, cấp tín dụng** |
| CLI con thực sự thoát 2 | `CliSapDo` | `KHONG_GIET`, rc 1 |

Với `TypeError`, cả chế độ ghi và đọc kỳ vọng đều báo `tin_dung=1 loi=0 rc=0`.

Helper còn nhận thông điệp K2 rỗng và dòng thành công có miễn trên stderr đi cùng kết quả chặn.

**Đề xuất** — Dùng fixture nền cô lập K2 đã chạy được. Phân loại thông điệp theo tập hợp lệ có kiểm nội dung, bác lỗi nội bộ và tín hiệu mâu thuẫn ở cả hai luồng trước khi cấp tín dụng.

### F06 — P2 — `neo-va-ngu-nghia-dot-bien`

**Vị trí** — đặc tả dòng 257–280, `do/k2g_trang_thai_dot_bien.py:5–17`, `do/k2_canh6.py:374–383`.

A16 và A18 đã sửa được các phản chứng của lượt 2. Các tiêu chí mới vẫn có phép đo không phân biệt được tính chất cần kiểm.

| Phản chứng tự đo | Kết quả |
|---|---|
| A19, bỏ riêng kiểm dòng `  MIỄN` | **19/19**, mutant sống |
| A19, bỏ riêng kiểm cảnh báo | 18/19 |
| A19, mutant `nhan_mien` đã cung cấp | 18/19, chỉ đỏ ở `canh_bao_k0` |
| A19, chỉ kiểm traceback trên stderr | **19/19** |
| A19, bỏ kiểm dòng thiếu trên stdout ở nhánh đạt | **19/19** |

Thêm bốn đầu vào tách riêng các tính chất trên cho 23/23 ở helper gốc. Mutant bỏ kiểm miễn còn 21/23, hai mutant cuối còn 22/23.

A20 cũng ghi tệp shallow chứa **cha của U**, trong khi `e4` thực tế ghi **U**. Đo trên cùng đồ thị cho P có hai commit và mất U khi ghi U, nhưng có ba commit và vẫn chứa U khi ghi cha của U.

Ngoài ra, A22 vẫn `dat` khi thay M1 bằng biến thể lọc cấu hình Git. Đối chứng cục bộ cần cấu hình để đọc đúng remote phân biệt được hai phiên bản.

**Đề xuất** — Tách mutant miễn và cảnh báo, thêm ca cho từng luồng. Ghi chính xác OID bị shallow. Bổ sung đối chứng A22 có kết quả phụ thuộc cấu hình được giữ.

### F09 — P2 — `phan-chung-kiem-tra-chung`

**Vị trí** — `do/n4_kiem.py:28–43,54–85`, đặc tả dòng 292–300.

N4 đã sửa các trường hợp check cũ và sai H của lượt trước. Bộ kiểm vẫn nhận bằng chứng thiếu định danh hoặc thiếu tính liên tục của nguồn.

**Bằng chứng tự đo** — Từ bộ JSON sáu context chuẩn, thay từng yếu tố rồi gọi CLI N4.

| Biến thể | Kết quả |
|---|---|
| Bộ chuẩn | rc 0, 6/6 |
| Check 605 mới hơn 505, cùng suite, đỏ | rc 1, 5/6 |
| Bỏ `check_suite_id` của run và `check_suite` của check | **rc 0, 6/6** |
| Bỏ ID job | **rc 0, 6/6** |
| Run và job đều thiếu attempt | **rc 0, 6/6** |
| Attempt bằng 0 ở cả hai phía | **rc 0, 6/6** |
| `pull_requests[].head.sha` khác H | **rc 0, 6/6** |
| URL job và check cùng trỏ kho khác | **rc 0, 6/6** |
| Có trang 1 và 3, thiếu trang 2 | **rc 0, 6/6** ở cả ba nguồn |

`doc_nguon` dừng tại trang thiếu đầu tiên. Phần dữ liệu còn lại trên đĩa không được xét. Các phép so bằng `.get()` cũng cho phép hai trường thiếu cùng nhận giá trị `None`.

**Đề xuất** — Kiểm kiểu và sự hiện diện của mọi trường định danh trước phép nối. Kiểm toàn bộ tập số trang theo từng nguồn. Ràng buộc kho, PR, H và URL chuẩn, giữ đối chứng suite độc lập.

### F11 — P3 — `moc-do-va-bo-dem`

**Vị trí** — đặc tả dòng 14–17, 374–394, `do/kiem_moc.py:16–23`.

Tôi đối chiếu độc lập cả 10 log. Vị trí giờ, giá trị giờ và dòng kết quả hiện tại đều khớp. Bộ kiểm tự động vẫn chưa bắt được một số sai lệch đúng loại mà mục 9 giao nó kiểm.

| Thay đổi | Kết quả |
|---|---|
| Đổi giờ N4 trong bảng | rc 1, 9/10 |
| Đổi giờ `k2_giao.log` tại mục 2 | rc 1, 9/10 |
| Đổi `dong_gio` của `nen-r3.log` | rc 1, 9/10 |
| Thêm log ngoài danh sách | rc 1, 10/11 |
| Đổi riêng lời khai vị trí `nen-r3.log` từ dòng thứ 7 từ cuối thành dòng cuối | **rc 0, 10/10** |
| Thêm dòng `$DO/k2_giao.log` mang giờ sai, tên không bọc backtick | **rc 0, 10/10** |
| Cùng dòng ấy, bọc tên bằng backtick | rc 1, 9/10 |
| Đổi tổng tự kiểm trong đặc tả thành 24/25 | **rc 0, 10/10** |

**Đề xuất** — Kiểm trực tiếp vị trí và kết quả được khai trong bảng với manifest, hoặc thu hẹp chính xác lời cam kết về phạm vi bộ kiểm. Bổ sung phản chứng thay riêng vị trí và định dạng tham chiếu.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 tại `d9d2b73b3cf57eb0d057405996dc2b23949e4eaa`, SHA-256 `bfb58656f7c1594a0e9c37517388f86d1f0ab53e1ec2bb973f28efbec1e42746`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F03 | **VÁ HỜ** | Đã chặn đủ 13 biến trước Git. Cấu hình chọn remote khác vẫn làm K2 từ 12 thành 0. |
| F05 | **VÁ HỜ** | `BoQua` của `do_san` trả `DO_SAN_LECH`. Trùng ID vẫn che được lỗi nền và đối chứng. |
| F06 | **VÁ SINH LỖI MỚI** | A16 đúng bảy vế, A18 bắt đủ sáu mutant. A19 cấp bằng chứng miễn qua lỗi cảnh báo, A20 mô tả sai OID, A22 không bắt lọc cấu hình. |
| F07 | **VÁ SINH LỖI MỚI** | Đã bắt rc 2 thực và xử lý CRLF. Phép thử bắt buộc trên base ném `CliSapDo`, lỗi nội bộ qua `_dk` vẫn được cấp tín dụng. |
| F09 | **VÁ HỜ** | Bắt check mới hơn và sai H. Thiếu suite, attempt, ID hoặc trang không liên tục vẫn xanh. |
| F11 | **VÁ HỜ** | Cả 10 vị trí hiện tại đúng. Bộ kiểm vẫn xanh khi sửa sai lời khai vị trí trong bảng. |

## BẢNG LỚP

Nguồn kế thừa tại `3f968075255282e67b861eda6d61583ee4398310`. Nguồn wp2191 gồm r1 tại `d46d8f1d7ece1badd24b7521072e35a8b72db71d`, r2 và r3 như trên.

| `class_slug` | ID | Mức mở | Số lần | Phép kiểm đóng lớp |
|---|---|---|---:|---|
| `k2-nguon-goc-nhanh-dich` | F03 | P1 | **5** | Cùng H, phân biệt đúng remote và đồ thị, giữ cấu hình xác thực |
| `doi-chung-va-do-phu-r1` | F05 | P1 | **5** | ID duy nhất, đối chứng không bị ghi đè, đích gắn đúng tiêu chí |
| `neo-va-ngu-nghia-dot-bien` | F06 | P2 | **3** | Mỗi mutant đỏ vì đúng vế, fixture đúng OID |
| `dieu-kien-va-dau-ra-ca-comment` | F07 | P1 | **5** | Đầu ra thật qua được preflight, lỗi nội bộ không nhận tín dụng |
| `phan-chung-kiem-tra-chung` | F09 | P2 | **5** | Đủ định danh, provenance và mọi trang của ba nguồn |
| `moc-do-va-bo-dem` | F11 | P3 | **5** | Đối chiếu được cả vị trí lẫn nội dung khai trong đặc tả |

Tổng cộng 6 finding thuộc 6 lớp mở. Mỗi lớp được tính một lần trong lượt này.

Ba lớp lịch sử không phát sinh finding mới là `k2-lich-su-theo-duong-dan` (2), `tuong-thich-gop-comment` (2) và `ke-thua-lop` (1).

Đã đọc [mục sổ lượt 1](https://github.com/ducthangho/tra-luat/issues/2191#issuecomment-8231254504) và [mục sổ lượt 2](https://github.com/ducthangho/tra-luat/issues/2191#issuecomment-8239092683). Cả hai có đủ năm slug tương ứng, thời điểm tạo và sửa bằng nhau.

## TỶ LỆ HỘI TỤ

Đếm độc lập trên ba verdict wp2182, hai verdict wp2191 đã lưu và verdict lượt này, áp quy tắc kế thừa Q3.

| Chuyển tiếp | \|U\| | \|F\| | Tỷ lệ |
|---|---:|---:|---:|
| `dac_ta-1 → dac_ta-2` | 7 | 1 | 14,29% |
| `dac_ta-2 → dac_ta-3` | 6 | 0 | **0%** |

Lớp mới 0, lớp tái mở 0.

Hai điều kiện dừng cứng độc lập đều đã đạt. Năm lớp xuất hiện lần thứ năm và hai chuyển tiếp liên tiếp dưới 50%.

**Áp ADR-0069 Q3 mục 2, dừng wp2191 và tách sang packet kế nhiệm.** Không review thêm, không merge wp2191. Giữ lịch sử lớp theo quy tắc kế thừa. Việc ghi sổ và tổ chức packet kế nhiệm thuộc phiên điều phối.

## TỰ ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, Codex CLI 0.180.0. Clone nền sạch, detached tại exact base, `core.abbrev=7`. M1 và M2 là mô phỏng độc lập trong scratch. M3 dùng trực tiếp hàm tham chiếu của r3.

### Phép đo hiện vật

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check origin/master..HEAD` | 0 | Sạch |
| `_spec_merge`, `_kiem_spec_ref` với lease giả lập | 0 | 40.664 byte, `None` |
| Ba phép kiểm OID land ADR-0053 và ADR-0055 | 0/128/0 | Đúng điều kiện trên ref được cấp |
| `python3 tap_trung_test.py tap_trung.py` | 0 | 25/25 |
| `python3 tap_trung_dot_bien.py` | 0 | 13/13 |
| `python3 k2g_trang_thai_test.py k2g_trang_thai.py` | 0 | 19/19 |
| `python3 k2g_trang_thai_dot_bien.py` | 0 | 11/11 |
| `python3 n4_kiem_test.py n4_kiem.py` | 0 | 20/20 |
| `python3 n4_dot_bien.py` | 0 | 14/14 |
| `python3 kiem_moc.py ../../wp2191.md .` | 0 | 10/10 |
| `python3 k2_canh6.py <thư mục rỗng>` | 0 | 25/25, 10 mutant đổi màu |
| `python3 k2_giao.py` với bốn cấu hình đã khai | 0 từng lượt | 2.250 bộ, giao lệch 0 |
| `python3 k2_lich_su.py <clone nền> 150` | 0 | 52/18/18, lệch 34, dài nhất 673 |
| Ruff pin/probe contract | 0 | `RUFF_CONTRACT 3 []` |

Phép giao đúng trên cả bốn hạt giống. Lệnh gộp cũ lệch lần lượt 76, 99, 58 và 213 bộ.

### Ma trận nghiệm thu

| Tiêu chí | M1/M2 mô phỏng hoặc helper gốc | Đột biến và kết quả |
|---|---|---|
| A1 | 0 | Chỉ Q → 12 |
| A2 | 12 chặn | Chỉ hai đầu → 0 |
| A3 | 12 chặn | Bỏ chặn → 0 |
| A4 | 12 chặn | Bỏ commit gộp → 0 |
| A5, A6 | 0 | Chỉ Q → 12 |
| A7 | 12 chặn | Chỉ blob → 0 |
| A8 | 12 chặn | Tha vắng → 0 |
| A9 | 12 chặn | Chỉ hai đầu → 0 ở cả hai hình dạng |
| A10 | 12 chặn | Lệnh gộp → 0 |
| A11 | 0 | Lệnh gộp và chỉ Q → 12 |
| A12 | 0 | Chỉ P → 12 |
| A13 | 12 KDD | Bỏ kiểm graft → 0 |
| A14 | 12 chặn | Bỏ cờ chống replace → 0 |
| A15 | 0 | Đòi `.git` là thư mục → 12 |
| A16 | 12 KDD, đủ bảy vế | Bỏ từng kiểm → 12 chặn thường |
| A17 | 12 KDD | Bỏ kiểm vắng → 12 chặn thường |
| A18 | Đủ tám đầu vào | Bắt 6/6 mutant |
| A19 | 19/19 | Bắt 11/11 đã khai, còn mutant sống tại F06 |
| A20 | 12 KDD khi cô lập K1 | Ba mutant cho thông điệp kho nông |
| A21 | 12 KDD | Bỏ kiểm biến hoặc bỏ `GIT_DIR` → 0 |
| A22 | 0 | Từ chối mọi `GIT_` → 12, lọc cấu hình vẫn 0 |
| R1 | Các phản chứng đã khai cho đúng nhãn | Còn xanh giả tại F05, F07 |
| R2 | Ruff nền đúng số khai | F841 tăng từ 3 lên 4 |
| N4 | 20/20 | 14/14 đã khai, còn xanh giả tại F09 |

KDD là `KHÔNG ĐO ĐƯỢC`.

A20 với fixture `_c1106` mặc định sinh thêm lỗi K1 vì kiểm kho nông. Tôi phải dùng đặc tả fixture trung tính như ca kho nông cũ để cô lập K2. Đây là điều kiện dựng phép đo cần ghi rõ.

A16 tiêm đúng một lần mỗi vế, kể cả Q có đúng một đối số `H..M_tip`. A18 và A19 chạy chung qua `tap_trung.py` với bộ phân loại M2 mô phỏng cho kết quả `ca=6 tin_dung=17 giu_mau=0 do_san=0 loi=0 rc=0`.

### Lượt tập trung trên clone sạch của base

```bash
python3 "$DO/tap_trung.py" --ghi-ky-vong "$W/kv.json" \
  .claude/dev/packet_loop_test.py --giu-mau k2g2156_ < /dev/null
```

rc 0, thời gian 147,922 giây.

```text
TAP_TRUNG: ca=25 tin_dung=0 giu_mau=34 do_san=2 loi=0 rc=0
```

Tệp kỳ vọng sinh lại khớp từng byte với `ky_vong_nen.json`. SHA-256 chung là `8bec559e9fc94929c62545535408fe2093d717f0151ad961306d5f97c3980532`.

Khi thêm trực tiếp `khong_thay=True` vào các vị trí gọi cũ, tôi đo được sáu mutant mất neo. Mô phỏng dùng ràng buộc tham số cục bộ giữ được 32 neo còn lại và chỉ mất đúng hai neo dự kiến thay. Vì đã đo được cách giữ neo trong phạm vi thiết kế, tôi không tính đây là finding riêng.

### Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Các bộ tự kiểm và đột biến đã khai, phép giao, lịch sử, đối chiếu kỳ vọng nền, kiểm schema verdict |
| `failed` | Các phản chứng F03, F05, F06, F07, F09, F11. Bare Ruff nền rc 1 với F841=3, F401=8, F541=2, F811=3 đúng số đã khai |
| `skipped` | Không có phép đo được giao nào bị tính đạt bằng skip |
| `not_run` | Windows native, full mutant audit, selftest trọn bộ, CI PR và CI master |
| `not_measured` | Xác thực remote thật có credential, model/effort phục vụ theo receipt hoàn tất, diff và gate của code H chưa tồn tại |

Các lỗi dựng scratch ban đầu do thiếu thư mục, fixture mode, thư mục workflow sau khi xóa và thiếu tài liệu cho đối chứng đã được sửa trong bản sao tạm rồi chạy lại. Không dùng lỗi setup làm bằng chứng giết mutant.

### Windows và M9

Theo ADR-0060 M3, bước 1 không khớp vì nhánh đặc tả chứa `ops/specs/**`. Bước 2 khớp vì diff thêm mã Python chứa `subprocess`, `pathlib` và `encoding=`. Dừng tại bước 2.

**Windows `required`.** `_phan_loai_windows` cũng trả `required`. `full_mutant_audit` thuộc diện bắt buộc theo M9, `_cham_m9` trả `True`. Chưa có miễn. Hai phép chạy này nằm ngoài lượt review đặc tả.

## Verdict và kiểm tra cuối

Đã ghi `/tmp/wp2191-d3/dac_ta-3.json`.

SHA-256 của verdict là `1c69cd9bf439367a60d17d2e04a205a6326eb7eabe7e355968f72fe301f50e58`.

```bash
python3 .claude/dev/packet_loop.py kiem-verdict \
  /tmp/wp2191-d3/dac_ta-3.json \
  --truoc ops/specs/wp2191/review/verdict_lop/dac_ta-2.json
```

```text
kiem-verdict HỢP LỆ: wp2191 dac_ta-3 ket_luan=changes_requested
rc=0
```

Đã dọn toàn bộ bản sao tạm của lượt đo. HEAD, tree, băm đặc tả và index giữ nguyên. Không có thay đổi tracked, untracked hoặc ignored ở checkout. Không đăng gì lên GitHub.

`/tmp/.git` là mount tmpfs rỗng, chỉ đọc, tồn tại từ trước lượt đo. Tôi không tạo hoặc gỡ mount này.

KET_LUAN: request_changes
