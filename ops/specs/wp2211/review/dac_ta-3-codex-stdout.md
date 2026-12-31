# REVIEW ĐẶC TẢ wp2211 r3 — Lượt 3

**Đề nghị `request_changes` và dừng cứng wp2211 theo ADR-0069 Q4.**

Còn **2 finding thuộc 2 lớp**, gồm 0 P0, 0 P1, 1 P2 và 1 P3. Cả hai lớp đều đạt lần xuất hiện thứ năm.

M1 cho kết luận đúng trên các đồ thị đã đo trong phạm vi bảo đảm. Điểm chặn nằm ở bằng chứng nghiệm thu R3.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `98184b6435f5fc43351676d6cbe48ceb96ad4753`, verdict lượt 2 tại `d931704`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F45 | **VÁ HỜ** | Đã bắt các trường hợp lặp và thiếu chỉ số mảnh. Tuy nhiên, khi sổ ca CI thiếu hoặc đổi tên A11, cả 16 mảnh, bộ gom và script R3 vẫn đạt dù chỉ có 40/41 ID mong đợi. |
| F39 | **VÁ SINH LỖI MỚI** | Đã xác nhận R3 có bốn điều kiện và các lỗi đầu vào cũ trả rc 2. Lời khai mới rằng mỗi lỗi đầu vào có một ca tự kiểm chưa đúng. Hai đột biến độc lập làm sai xử lý đầu vào vẫn qua 27/27. |

### F45 — Chạy lại các phản chứng lượt 2

Tôi dùng 16 log thật của [PR #2207, run 52893349362, attempt 2](https://github.com/ducthangho/tra-luat/actions/runs/52893349362/attempts/2) và các bộ log mô phỏng trên cả `f99f9a6` và `f2745ad`.

| Đầu vào | Rc r3 | Kết quả |
|---|---:|---|
| Đủ 16 mảnh đúng | 0 | Đạt |
| Đảo thứ tự 16 log | 0 | Đạt |
| A11 bị `BoQua` | 1 | Bắt được |
| A11 bị bỏ qua, có tiền tố giờ Actions | 1 | Bắt được |
| Lặp đường dẫn mảnh 11 thay mảnh 10 | 1 | Bắt được |
| 16 tên riêng, nội dung mảnh 10 lấy từ mảnh 11 | 1 | Bắt được |
| Log giả chỉ có `nền: 0/0 đạt · BỎ QUA: 0` | 1 | Bắt được |
| 16 bản của `tt_manh_nen_f2745ad.log` | 1 | Bắt được |
| 16 bản của `manh15_f2745ad.log` | 1 | Bắt được |
| Thiếu một log | 2 | Bắt được |
| **Sổ CI thiếu A11** | **0** | **Lọt** |
| **Sổ CI đổi tên A11** | **0** | **Lọt** |
| **Log giả 0/0 có thêm dòng MẢNH đúng chỉ số và 0/0** | **0** | **Lọt** |

### F39 — Chạy lại lỗi đầu vào

Thiếu `--ke`, thiếu tệp kê, thiếu log, tệp kê rỗng, dòng `KE_CA` thiếu hoặc thừa ID, mẫu số không hợp lệ đều trả rc 2 trên script gốc.

`--tu-kiem` trả rc 0, 27/27. Đếm được đúng bảy ca mong đợi rc 2.

## ĐỐI CHIẾU wp2210 LƯỢT 3

Nguồn là `efd25b2ffd060eb56371d785d0f6aaf882d130a2`, đặc tả r3 tại `c14ec5f`.

| Finding | Phân loại trên wp2211 r3 | Bằng chứng tự đo |
|---|---|---|
| F41 | **ĐÃ VÁ THẬT** | (g) chuẩn có 31/31 `ok`, diff rc 0. Cho A11 ném `BoQua` riêng dưới đột biến còn 26/31, diff rc 1 dù ba dòng tổng vẫn đạt. |
| F42 | **ĐÃ VÁ THẬT** | Đếm lại wp2210 được 1/2 rồi 0/3. Chuyển tiếp đầu đúng 50%, không kích hoạt điều kiện hai lần liên tiếp dưới 50%. |
| F43 | **ĐÃ VÁ THẬT** | Hai mapping cũ có 6 và 7 khóa, mỗi mapping khớp hai khóa chuẩn. Hai mục sổ mới của wp2211 đạt Q6. |
| F39 | **VÁ SINH LỖI MỚI** | Năm dòng tổng, bốn nhóm biến, giờ theo log và độ phủ từng lượt A9 đã khớp. Lời khai độ phủ tự kiểm R3 mới còn sai. |
| F44 | **ĐÃ VÁ THẬT** | `don_g.sh` giữ rc 0, 1, 12 và không còn thư mục tạm. Đối chứng cũ còn một thư mục. Hai lượt (g) thực tế đều còn 0 thư mục `tmp.*`. |

Phản chứng F39 trên A9 qua `_k2g_chay` cho đúng kết quả sau.

| Đột biến | A9(i) | A9(ii) | A9(iii) |
|---|---|---|---|
| `bo_graft_file` | GIẾT | GIẾT | SỐNG |
| `uu_tien_graft_thua_ke` | SỐNG | SỐNG | GIẾT |
| `bo_sach` | GIẾT | GIẾT | GIẾT |

## FINDINGS

### F45 — P2 — `phan-chung-kiem-tra-chung`

**R3 vẫn có thể đạt khi CI thiếu ca K2 bắt buộc.**

Vị trí `ops/specs/wp2211.md:347–363`, `do/kiem_r3_log.py:21–55,57–82`, `.claude/dev/packet_loop_test_manh.py:114–148,173–176`.

`kiem_r3_log.py` lấy `k2=41` từ tệp kỳ vọng. Script kiểm các ID bị bỏ qua nhưng không đối chiếu tập ID thực sự được đăng ký và chạy với tập kỳ vọng ấy. Bộ gom dựng lại phân hoạch từ chính sổ ca trên bản CI.

**Bằng chứng thứ nhất — CI thật.**

Đã đọc đủ 16 job mảnh và job gom của PR #2207, cùng run `52893349362`, attempt 2, head `93db604e87aa8392ebc9040f594a8249d417687a`. Cả 17 job đều `success`. Log gom ghi `GOM: ĐẠT`.

Tree commit này trùng tree `f2745ad`. Đọc sổ bằng `ca_dang_ky` cho 2.119 ID, trong đó chỉ có 22/41 ID K2 của tệp kỳ vọng wp2211. Toàn bộ 19 ID mới đều vắng.

Chạy chính lệnh R3 trên 16 log ấy vẫn cho rc 0.

```text
KIEM_R3: rc=0 log=16 k2=41
```

Đây là đối chứng lịch sử cho khả năng phân biệt của phép đo, không phải bằng chứng CI của wp2211.

**Bằng chứng thứ hai — Mô phỏng trên hai mốc Git.**

Tôi dùng bộ chạy mảnh, `_legacy_main` và bộ gom hiện hành. Các ca không liên quan được mô phỏng đạt. Thay đổi sổ ca dùng cho phép chạy CI, giữ nguyên tệp kỳ vọng.

| Mốc | Biến thể | Số ca bắt buộc | ID K2 khớp | Rc gom | Rc R3 |
|---|---|---:|---:|---:|---:|
| `f99f9a6` | Chuẩn | 2.131 | 41 | 0 | 0 |
| `f99f9a6` | Bỏ A11 | 2.130 | 40 | 0 | **0** |
| `f99f9a6` | Đổi tên A11 | 2.131 | 40 | 0 | **0** |
| `f2745ad` | Chuẩn | 2.136 | 41 | 0 | 0 |
| `f2745ad` | Bỏ A11 | 2.135 | 40 | 0 | **0** |
| `f2745ad` | Đổi tên A11 | 2.136 | 40 | 0 | **0** |

Đổi tên giữ nguyên tổng số ca nên ghim tổng cũng không đóng được lớp này.

Tôi còn thay một byte trong ID A11 trên dòng bỏ qua bằng byte UTF-8 hỏng. `errors="replace"` khiến ID không còn khớp tập K2, script trả rc 0. Thay một ký tự để thành ID không tồn tại cũng trả rc 0.

Phép `diff` tại máy sẽ bắt sổ ca sai nếu sai khác ấy có mặt trong chính lượt tập trung. Nó chưa xác nhận tập ID của lượt CI mà R3 đòi.

**Gợi ý vá cho packet kế nhiệm**

- **Vị trí** — R3 và hiện vật kiểm R3 trong thư mục đặc tả.
- **Cách vá** — Đọc thêm 16 JSON mảnh đã được workflow xuất sẵn, neo cùng run, attempt và job. Đối chiếu từng chỉ số, số ca, tập ID và số lần xuất hiện của mỗi ID K2 với `KE_CA`. Kiểm ID bỏ qua thuộc đúng mảnh. Đọc nghiêm ngặt những trường định danh.
- **Ca khóa** — Bỏ A11, đổi tên A11 nhưng giữ tổng, trùng ID, sai chỉ số, mảnh 0/0, ID bỏ qua hỏng, A11 bị bỏ qua và đối chứng bỏ qua ngoài K2 hợp lệ.
- **Rủi ro** — JSON hiện tại giữ cả ID bị bỏ qua. Phải giữ phép đọc log. Tôi đã thử phối hợp hai nguồn, bắt được các trường hợp thiếu, đổi tên, 0/0 và ID hỏng. Ghép phần đầu log khác cùng số ca với phần cuối mảnh đúng vẫn có thể lọt, nên việc lưu nguồn và kiểm toàn vẹn log tải về vẫn cần thiết.

Phát hiện này thuộc bằng chứng nghiệm thu CI. Nó tách biệt với nợ gắn ID vào hàm dựng fixture đã khai tại [#2201](https://github.com/ducthangho/tra-luat/issues/2201).

### F39 — P3 — `moc-do-va-bo-dem`

**Lời khai về độ phủ tự kiểm lỗi đầu vào rộng hơn phép đo thực tế.**

Vị trí `wp2211.md:428`, `do/kiem_r3_log.py:94–141`.

Mục 7 ghi mọi lỗi đầu vào có một ca tự kiểm. Bảy ca lỗi đầu vào hiện có gọi `kiem_bo` hoặc `main_kiem`. Chúng không đi qua nhánh kiểm cú pháp đối số tại `__main__`.

Tôi áp hai đột biến riêng trên bản sao.

| Đột biến | `--tu-kiem` | Phản chứng ngoài |
|---|---|---|
| `sys.exit(2)` tại dòng 140 thành `sys.exit(1)` | 27/27, rc 0 | Thiếu `--ke` trả rc 1 |
| `len(t) != 2` thành `len(t) < 2` | 27/27, rc 0 | Thêm ID thứ hai vào một dòng `KE_CA` vẫn trả rc 0, `k2=41` |

Script gốc trả rc 2 cho cả hai phản chứng.

**Gợi ý vá cho packet kế nhiệm**

- **Vị trí** — Lời khai mục 7 và tự kiểm của `kiem_r3_log.py`.
- **Cách vá** — Lập bảng lỗi từ các nhánh kiểm đầu vào, gọi CLI bằng tiến trình con cho lỗi cú pháp, đối chiếu mã thoát thật.
- **Ca khóa** — Hai đột biến trên phải làm tự kiểm đỏ. Giữ đối chứng đầu vào hợp lệ.
- **Rủi ro** — Tránh tự kiểm gọi đệ quy `--tu-kiem`. Không lấy chuỗi in `rc=2` thay mã thoát tiến trình.

## BẢNG LỚP

Đã kiểm 20 JSON của sáu packet tiền nhiệm và hai lượt wp2211 bằng `_vl_noi_tai`, `_vl_chuyen`. Áp quy tắc kế thừa Q3 ở từng lần chuyển packet.

Nguồn lịch sử lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`, `efd25b2`, `d1cc86c`, `d931704`. Lượt này neo `264304a`.

| `class_slug` | 2210 | Vào 2211 | L1 | L2 | L3 | Trạng thái |
|---|---:|---:|---:|---:|---:|---|
| `phan-chung-kiem-tra-chung` | 2 | 2 | 3 | 4 | **5** | F45 P2 mở |
| `moc-do-va-bo-dem` | 4 | 2 | 3 | 4 | **5** | F39 P3 mở |
| `neo-so-xet-lai-cach-lam` | 1 | 0 | 1 | 1 | 1 | F43 đóng |
| `doi-chung-va-do-phu-r1` | 5 | 2 | 2 | 2 | 2 | F41 đóng |
| `don-thu-muc-tam` | 2 | 2 | 2 | 2 | 2 | F44 đóng |
| `dieu-kien-dung-som` | 1 | 0 | 0 | 0 | 0 | F42 đóng |
| `neo-va-ngu-nghia-dot-bien` | 3 | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | 2 | 2 | Giữ #2197 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | 2 | 2 | Nợ đã khai |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `muc-tieu-va-pham-vi` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |

Mục 7 khai đúng **10 lớp kế thừa**. Hai finding mở thuộc hai lớp cũ. Không có lớp mới.

Phép kiểm đóng lớp F45 cần chứng minh đủ 41 ID thực tế cùng kết quả không bỏ qua. F39 cần đối chiếu từng lời khai độ phủ với phản chứng làm sai hành vi tương ứng.

### Hội tụ và điều kiện dừng

| Chuyển tiếp | Lớp đóng thật | Tỷ lệ |
|---|---:|---:|
| Lượt 1 → 2 | 1/3 | 33,33% |
| Lượt 2 → 3 | 0/2 | 0% |

**Dừng cứng theo cả Q4 mục 3 và mục 4.** Hai lớp đạt lần thứ năm và hai chuyển tiếp liên tiếp đều dưới 50%.

Đã dùng ba revision đặc tả được review. Theo bản giao việc, đây là lời gọi Codex thứ tư của wp2211, lời gọi đầu tiên trên r3.

Đường ra là tách theo ADR-0069 Q3 mục 2. Không review mới hoặc merge wp2211. Packet kế nhiệm giữ lịch sử lớp theo Q3.

### Kiểm sổ Q6

Đã đọc trực tiếp các comment của #2211 và kiểm YAML sau khi cắt đúng chữ ký ADR-0067.

| Mục sổ | `created_at = updated_at` | Kết quả |
|---|---|---|
| [8248949060](https://github.com/ducthangho/tra-luat/issues/2211#issuecomment-8248949060) | `2026-12-31T08:33:43Z` | Đạt 5/5 vế |
| [8249341059](https://github.com/ducthangho/tra-luat/issues/2211#issuecomment-8249341059) | `2026-12-31T08:52:41Z` | Đạt 5/5 vế |

Mục sổ lượt 2 có đúng 12 khóa, đúng kiểu và dấu nháy của hai băm, đủ vai `review`, năm khóa E và hai phép đo neo đúng lớp, loại, lượt. Thời điểm nằm sau verdict lượt 2 và trước verdict lượt 3. Không thấy dòng bác hợp lệ.

## TỰ ĐO

### 1. Định danh và preflight

| Thuộc tính | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2211-spec-r1` |
| Reviewed SHA | `264304a0d9448fadc3bbd3667995af79cac6137e` |
| Reviewed tree | `420ad083f83e8e2e2ce1c555d3707ad599a932f0` |
| Immutable base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| `origin/master` cục bộ | `f2745ad606ee57d4f5b1373d442837b263d1bc08` |
| Spec blob | `69fd172e0f2f33d4266b28a37ad4c9436042c76c` |
| Spec SHA-256 | `9846d3810a66a0cac9373d09cf21776f4075e76c0eb07b9820ff44b9523c2afd` |
| Revision | 3, `proposed`, chưa đóng băng |
| Review Class | `sensitive`, classifier xác nhận |
| Write set dự kiến | `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py` |
| Provider | `openai_codex` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Run ID | `d234cee76e6445c0954d02395c1d007e` |
| Model family | `openai` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ metadata run hiện có |
| Sandbox | `workspace-write`, checkout được giữ chỉ đọc trong lượt review |

Executor mã dự kiến là `google_antigravity`. Đây là review đặc tả trước lease, chưa có generation thi công để xác minh.

SHA-256 giữa blob authoritative và bản tại checkout khớp. HEAD, tree, trạng thái tracked, untracked và ignored không có delta quan sát được giữa hai mốc.

Ba phép kiểm OID land của ADR-0053 và ADR-0055 đều có kết quả lần lượt `0 / 128 / 0` trên snapshot Git được cấp.

### 2. Mã nền và tệp kỳ vọng

Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7`.

Trên clone mới của base, chạy `python3 "$DO/tt_manh.py" k2g2156_` có rc 1.

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=22 dot_bien=34 luot=34
```

Hai đột biến đỏ đúng `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

| Diff nguyên văn mục 5 | Rc | Dòng dữ liệu khác | Khớp khai báo |
|---|---:|---:|---|
| `ky_vong_ke.txt` | 1 | 87 | Có |
| `ky_vong_do.txt` | 0 | 0 | Có |
| `ky_vong_ok.txt` | 1 | 34 | Có |

Dựng lại bằng `dung_ky_vong.py` trên log tự đo, rc 0. So byte bằng `cmp` cả ba tệp đều rc 0.

Đếm độc lập được 41 `KE_CA`, 64 `KE_DOT_BIEN`, 64 `KE_DOI_CHUNG`, 0 đối chứng vắng và 62 tên `ok`.

### 3. Mô phỏng M1 qua `_k2g_chay`

Dựng M1 và các fixture trong bản sao tạm của mã base. Đăng ký 19 ca mới, 32 đột biến mới, giữ A17 có sẵn và bổ sung `phai2`.

Ký hiệu Đ là rc 0, có chuỗi đạt và không có `K2 CI`. W là rc 12, có `K2 CI` và `tệp workflow đã đổi trên master`. B là rc 12 với chuỗi workflow vắng tại `base.sha`.

| Ca | Từng lượt | Đột biến đích đổi màu |
|---|---|---:|
| A1 | Đ | 1/1 |
| A2 | W | 1/1 |
| A3 | W | 1/1 |
| A4 | Đ | 1/1 |
| A5 | W | 1/1 |
| A6 | W | 1/1 |
| A7 | W | 1/1 |
| A8 | Đ | 1/1 |
| A9 | W, W, W | 3/3 |
| A10 | W, W | 5/5 |
| A11 | W | 5/5 |
| A12 | B | 1/1 |
| A13 | W, W | 5/5 |
| A14 | Đ, Đ | 2/2 |
| A15 | W, W | 2/2 |
| A16 | Đ | 1/1 |
| A17 | W | 1/1 |
| A18 | W, W | 5/5 |
| A19 | Đ, Đ | 3/3 |
| A20 | Đ | 1/1 |

Tổng cộng **28/28 lượt fixture và 42/42 quan hệ đột biến–ca đích**.

Đã kiểm riêng điều kiện dựng graft, replace, worktree liên kết, tệp trùng tên, namespace, bare thứ hai, `insteadOf` và `GIT_ICASE_PATHSPECS`.

Các lỗi dựng A5, thiếu `launcher.py` và mỏ neo shallow sai trong bản mô phỏng đầu đã được sửa trên scratch rồi chạy lại. Không tính những lỗi dựng ấy là giết đột biến.

### 4. Tám điều kiện mục 5 và R1

| Điều kiện | Kết quả trên M1 mô phỏng |
|---|---|
| (a)–(c) | Ba diff rc 0, rỗng |
| (d) | `nền: 41/41 đạt · BỎ QUA: 0` |
| (e) | `TỔNG: 2 lỗi` |
| (f) | `TT_MANH: rc=1 ca=41 dot_bien=64 luot=64` |
| (g) | Rc 0, 19/19, 31/31 `ok`, diff rc 0, dọn sạch thư mục |
| (h) | Rc 0, `nen=SONG,SONG dot_bien=SONG,GIET` |

R1 khớp 22 ca cũ, 30 đột biến cũ có `ok`, gồm bốn mỏ neo sửa, và giữ nguyên hai dòng đỏ.

`doi_chung.py --tu-kiem` đạt 8/8. Ba trường hợp ID không đăng ký trả rc 2. Cả 12 trường hợp thiếu kết quả, `BoQua` hoặc tín dụng giả tại bốn vị trí đều trả rc 1.

R2 chưa đo trên sản phẩm vì chưa có diff thi công. R3 chưa có CI sản phẩm.

### 5. Môi trường dựng sẵn và phản chứng độc lập

`moi_truong_sach.sh` lần đầu rc 128 do dịch vụ ký commit mặc định không truy cập được. Chạy lại với cấu hình thử nghiệm cô lập, rc 0.

| Cơ chế | Thừa kế | Dựng sẵn |
|---|---|---|
| Graft tại gốc | 1 | 2 |
| Graft tại worktree/sub | 1 | 2 |
| Graft ngoài kho | 1 | 2 |
| Replace cha M | 1 | 2 |
| Replace và `core.useReplaceRefs=true` | — | 2 |
| Replace B | Cây thay thế | Cây thật |
| `GIT_SHALLOW_FILE` | `true`, 1 | `false`, 2 |
| `GIT_NAMESPACE` | B | M |
| `GIT_DIR` | B | M |

**Phản chứng độc lập thứ nhất.** Dùng `GIT_CONFIG_PARAMETERS` với `url.*.insteadOf` trên kho B → U → M. M1 đọc tip B, rc 0. Khi bỏ cấu hình, đọc tip M và chặn rc 12. Trường hợp này thuộc [#2197](https://github.com/ducthangho/tra-luat/issues/2197), không mở finding.

Thử đồng thời `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY`, `GIT_GLOB_PATHSPECS`, `GIT_IMPLICIT_WORK_TREE` ngoài danh sách cho phép. M1 vẫn đọc M và chặn đúng rc 12.

**Phản chứng độc lập thứ hai.** Bỏ riêng `GIT_CONFIG_PARAMETERS` khỏi danh sách cho phép. Biến thể vẫn đạt 28/28 lượt fixture. Khi dùng chính biến đó để chuyển URL không tồn tại về bare thật, M1 đọc được tip còn biến thể báo không đọc được tip.

Đây là giới hạn độ phủ từng tên biến đã khai ở mục 8. Các đột biến cụ thể trong bảng vẫn bị bắt.

### 6. Phép đo bổ sung và trạng thái gate

| Phép đo | Trạng thái | Bằng chứng |
|---|---|---|
| `k2_giao.py`, bốn cấu hình | `passed` | Rc 0 cả bốn, 2.250 bộ, giao lệch 0, lệnh gộp lệch 446 |
| `k2_lich_su.py`, base | `passed` | Rc 0, 150 commit gộp, 50/17/17, 33 lệch |
| `k2_canh.py` | `passed` | Rc 0, 30/30, 16 đột biến đổi màu |
| `kiem_r3_log.py --tu-kiem` | `passed` | Rc 0, 27/27, giới hạn theo F39 |
| Ruff pin/probe | `passed` | `loi_ruff_ci()` 3 hợp đồng, 0 lỗi |
| Ruff bare `--no-cache --select F` | `failed` | Rc 1, đúng 16 lỗi nền đã khai, gồm F841 ×3, F401 ×8, F541 ×2, F811 ×3 |
| `git diff --check 98184b6 HEAD` | `passed` | Rc 0 |
| `git diff --check efd25b2 HEAD` | `passed` | Rc 0 |
| `git diff --check f99f9a6 HEAD` | `failed` | Rc 2, khoảng trắng cuối dòng 273 của báo cáo wp2206 lượt 1, nằm ngoài thay đổi wp2211 |
| CI sản phẩm, selftest đầy đủ, Windows, full mutant audit | `not_run` | Chưa tới giai đoạn thi công và nghiệm thu |
| Ca bị bỏ qua trong lượt tập trung | `skipped` | 0 |

Không dùng kết quả mô phỏng để cấp assurance thi công hoặc xác nhận gate sản phẩm.

### 7. Windows

**`required` theo ADR-0060 M3.**

1. Không thuộc làn lưu trữ M8.
2. Diff đặc tả có `don_g.sh`, `moi_truong_sach.sh`. Write set sản phẩm dự kiến cũng chạm `.claude/dev/**`. Khớp bước 2, dừng phân loại tại đây.

`full_mutant_audit` thuộc phạm vi M9 khi nghiệm thu mã. Không yêu cầu chạy hai phép này trong review đặc tả.

### 8. Tính toàn vẹn và dọn dẹp

Đã dọn bản sao và hiện vật thử nghiệm dưới `/tmp/rev2211.sknOwc5N`. Không sửa checkout hoặc đăng lên GitHub.

`/tmp/.git` tồn tại trước lượt review, là mount `tmpfs` rỗng chỉ đọc của sandbox. Không tạo hoặc thay đổi thư mục ấy.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2211-d3/dac_ta-3.json`.

- Schema `verdict_lop.v1`
- SHA-256 `1fddabfa89a8608cd3e49fc52cfbf046812e9473654bd0f2a1dda36cfbf65c35`
- Kích thước 2.793 byte

Đã chạy lại sau khi dọn scratch.

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2211-d3/dac_ta-3.json --truoc ops/specs/wp2211/review/verdict_lop/dac_ta-2.json
```

```text
kiem-verdict HỢP LỆ: wp2211 dac_ta-3 ket_luan=changes_requested
```

**Rc 0.** Hai lớp mở đạt lần thứ năm. Dừng cứng theo ADR-0069 Q4 mục 3 và 4.

KET_LUAN: request_changes
