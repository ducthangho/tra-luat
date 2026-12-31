# REVIEW ĐẶC TẢ wp2211 r2 — Lượt 2

**Đề nghị `request_changes`.** Còn 2 finding thuộc 2 lớp, gồm **1 P2 và 1 P3**.

M1 cho kết luận đúng trên toàn bộ đồ thị đã đo trong phạm vi bảo đảm. Cả 42/42 quan hệ đột biến–ca đích đều đổi màu. Vấn đề chặn approve nằm ở phép kiểm bằng chứng R3 mới.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu r1 tại `521ab1271a1b153dbf2366c0f0dd5c1778b7f851` với r2 tại `98184b6435f5fc43351676d6cbe48ceb96ad4753`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F45 | **VÁ SINH LỖI MỚI** | Script mới phát hiện A11 bị bỏ qua trên cả hai mốc Git. Tuy nhiên, thay log mảnh 10 bằng bản sao log mảnh 11, giữ đủ 16 tên tệp riêng, script lại trả rc 0. |
| F43 | **ĐÃ VÁ THẬT** | Mẫu neo lấy đúng `loai`, `luot` từ verdict. Kiểm riêng `ma-1`, `dac_ta-1`, sai loại và `revision: true`. Comment 8248949060 đạt đủ năm vế Q6. |
| F39 | **VÁ SINH LỖI MỚI** | Ba lời khai cũ đã khớp. R3 mới có bốn điều kiện nhưng vẫn ghi ba. Script mới khai thiếu tệp trả rc 2 nhưng thiếu tệp `--ke` thực tế trả rc 1. |

### F45 — Chạy lại phản chứng A11

Tôi dùng bộ chạy mảnh và bộ gom hiện hành trên bản sao M1. Các ca ngoài K2 được mô phỏng đạt để tái lập phản chứng lượt trước. Mười lăm hiện vật còn lại dựng theo phân hoạch thật.

| Mốc | Mảnh 10 | Rc mảnh | Rc gom | Rc script R3 |
|---|---|---:|---:|---:|
| `f99f9a6` | 141/141, bỏ qua 0 | 0 | 0 | 0 |
| `f99f9a6` | 140/140, bỏ qua A11 | 0 | 0 | 1 |
| `f2745ad` | 142/142, bỏ qua 0 | 0 | 0 | 0 |
| `f2745ad` | 141/141, bỏ qua A11 | 0 | 0 | 1 |

JSON mảnh trước và sau khi bỏ qua A11 giống hệt nhau trên cả hai mốc.

Script mới cũng từ chối log mất dòng nền, thiếu dòng giải thích bỏ qua và log có tiền tố giờ Actions chứa A11 bị bỏ qua. Ca ngoài K2 bị bỏ qua hợp lệ vẫn đạt.

### F43 — Kiểm mục sổ Q6

Đã đọc trực tiếp [comment 8248949060 trên #2211](https://github.com/ducthangho/tra-luat/issues/2211#issuecomment-8248949060), cắt chữ ký tự nối đúng ADR-0067 và phân tích YAML.

| Vế Q6 | Kết quả |
|---|---|
| 1. Schema, kiểu, vai bằng chứng | Đạt, đủ 12 khóa, hai băm có nháy kép |
| 2. `kiem_e` | Đạt, đủ E1–E5 |
| 3. Neo lớp và lượt | Đạt, hai lớp cùng `dac_ta-1` |
| 4. Thời gian | Đạt |
| 5. Không bị bác | Đạt |

`created_at = updated_at = 2026-12-31T08:33:43Z`, nằm sau verdict lượt 1 lúc `08:29:57Z` và trước verdict lượt 2 lúc `08:49:26Z`.

Đọc lại lần cuối thấy thân comment không đổi và không có dòng bác.

## ĐỐI CHIẾU wp2210 LƯỢT 3

Nguồn là `c14ec5f29ec7e8d4f0400fe020c62becfc3a0c84`, hồ sơ review tại `efd25b2ffd060eb56371d785d0f6aaf882d130a2`.

| Finding | Phân loại trên wp2211 r2 | Bằng chứng tự đo |
|---|---|---|
| F41 | **ĐÃ VÁ THẬT** | (g) chuẩn 31/31 `ok`, diff rc 0. A11 ném `BoQua` dưới đột biến còn 26/31, diff rc 1. Tên trùng cũng bị bắt. |
| F42 | **ĐÃ VÁ THẬT** | Tự đếm `wp2210` được 1/2 rồi 0/3. Cặp 50%–33,33% và 50%–0% không kích hoạt dừng cứng. Cặp 0%–40% kích hoạt. |
| F43 | **ĐÃ VÁ THẬT** | Hai mapping lịch sử đúng 6 và 7 khóa, mỗi mapping khớp 2 tên chuẩn. Lời khai lịch sử đã đúng và mục sổ mới đạt Q6. |
| F39 | **VÁ SINH LỖI MỚI** | Năm dòng kết quả, bốn nhóm lọc biến, độ phủ A9 và giờ theo log đã khớp. Còn hai sai khác mới tại R3. |
| F44 | **ĐÃ VÁ THẬT** | `don_g.sh` giữ rc 0, 1, 12 và còn 0 thư mục. Đối chứng cũ còn 1. Hai lượt (g) thực tế đều còn 0 thư mục `tmp.*`. |

Phản chứng A9 chạy riêng từng lượt con qua `_k2g_chay` cho kết quả sau.

| Đột biến | A9(i) | A9(ii) | A9(iii) |
|---|---|---|---|
| `bo_graft_file` | GIẾT | GIẾT | SỐNG |
| `uu_tien_graft_thua_ke` | SỐNG | SỐNG | GIẾT |
| `bo_sach` | GIẾT | GIẾT | GIẾT |

## FINDINGS

### F45 — P2 — `phan-chung-kiem-tra-chung`

**Phép kiểm R3 nhận 16 log dù thiếu bằng chứng của một mảnh bắt buộc.**

Vị trí `ops/specs/wp2211.md:346–355`, `ops/specs/wp2211/do/kiem_r3_log.py:16–37` và `.claude/dev/packet_loop_test_manh.py:173–176`.

`main_kiem` kiểm `len(logs) == so_manh`. Hàm `kiem_mot` kiểm dòng nền và các dòng bỏ qua. Cả hai chưa đối chiếu chỉ số mảnh mà bộ chạy thực sự in trong dòng `MẢNH: ca i/16`.

Tôi giữ nguyên JSON và kết quả gom của phản chứng A11, rồi thay đổi tập log giao cho script.

| Đầu vào | Rc | Kết quả |
|---|---:|---|
| Đủ 16 log đúng, A11 đạt | 0 | Đạt |
| Đủ 16 log đúng, A11 bị bỏ qua | 1 | Bắt được |
| Thiếu một log, còn 15 | 2 | Bắt được |
| Lặp đường dẫn mảnh 11 thay mảnh 10 | 0 | Lọt |
| 16 tên riêng, nội dung mảnh 10 bị thay bằng mảnh 11 | 0 | Lọt |
| Thay riêng log mảnh 10 bằng `nền: 0/0 đạt · BỎ QUA: 0` | 0 | Lọt |
| Dùng 16 lần `tt_manh_nen_f2745ad.log` | 0 | Lọt |

Các trường hợp lọt đều in đúng chuỗi nghiệm thu mới.

```text
KIEM_R3: rc=0 log=16 truot=0 k2=41
```

Hai mốc Git cho cùng kết quả khi thay log mảnh 10. Dù R3 yêu cầu tải đủ log của từng job, phép kiểm hiện tại chưa phát hiện sai sót ghép hoặc sao chép hiện vật sau khi tải.

**Đề xuất.** Trong `kiem_r3_log.py`, đọc đúng một dòng kết quả `MẢNH: ca i/N` của mỗi log sau khi bỏ tiền tố giờ. Kiểm mẫu số, rc mảnh và tập chỉ số đủ từ 0 tới N−1, mỗi chỉ số đúng một lần. Giữ kiểm tra `run`, `attempt`, `head_sha` và nguồn job riêng ở R3.

Tôi đã thử phép đối chiếu chỉ số trên các log mô phỏng. Nó nhận bộ hợp lệ đảo thứ tự và bác cả log trùng nội dung lẫn log thiếu dòng mảnh.

Ca khóa cần bao gồm hai tệp khác tên cùng chỉ số, thiếu chỉ số, sai mẫu số, log ngoài bộ mảnh và thứ tự đầu vào đảo. Tránh ghim tổng số ca toàn sổ hoặc dựa vào tên tệp để suy chỉ số.

### F39 — P3 — `moc-do-va-bo-dem`

**Lời khai số điều kiện và mã thoát mới chưa khớp hiện vật.**

| Vị trí | Lời khai | Kết quả tự đo |
|---|---|---|
| `wp2211.md:347–350` | R3 đạt khi đủ ba | Có bốn mục `(i)`–`(iv)` |
| `kiem_r3_log.py:5–6,13–14,27–33` | Thiếu tệp trả rc 2 | Thiếu log trả rc 2, thiếu `--ke` trả rc 1 và `FileNotFoundError` |

Tệp kê rỗng trả rc 2 như khai. Tệp kê có dòng `KE_CA ` thiếu ID trả rc 1 với `IndexError`.

Ba biểu hiện của lượt trước đã được xác nhận đóng riêng.

- Thiếu một trong ba ID đăng ký của `doi_chung.py` đều trả rc 2.
- Cả 12 trường hợp thiếu kết quả, `BoQua`, `TIN_DUNG_GIA` tại bốn vị trí kết quả đều trả rc 1.
- Diff thư mục hiện vật đúng năm `A`, một `M`. `dung_ky_vong.py` chỉ đổi dòng docstring đầu, blob `a1224eb` → `1a18e2e`.

**Đề xuất.** Đồng bộ số điều kiện R3 với danh sách thực tế. Kiểm đầu vào `--ke` trước khi đọc và trả rc 2 có thông báo cho lỗi đầu vào đã khai. Thêm tự kiểm thiếu tệp kê, dòng thiếu ID và tệp kê rỗng. Giữ rc 1 dành cho trường hợp log được đọc thành công nhưng không đạt.

## BẢNG LỚP

Đã kiểm 18 JSON của sáu packet tiền nhiệm và JSON lượt 1 wp2211 bằng `_vl_noi_tai`, `_vl_chuyen`. Áp Q3 tại từng lần chuyển packet.

Nguồn lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`, `efd25b2`, `d1cc86c`. Lượt hiện tại neo `98184b6`.

| `class_slug` | 2182 | 2191 | 2196 | 2200 | 2206 | 2210 | Vào 2211 | L1 | L2 | Trạng thái |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | 2 | 3 | **4** | F45 P2 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 5 | 4 | 2 | 3 | **4** | F39 P3 |
| `neo-so-xet-lai-cach-lam` | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | F43 đóng |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 5 | 5 | 2 | 2 | 2 | F41 đóng |
| `don-thu-muc-tam` | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 2 | 2 | F44 đóng |
| `dieu-kien-dung-som` | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | F42 đóng |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 5 | 3 | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 4 | 2 | 2 | 2 | 2 | Giữ #2197 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | 2 | 2 | 2 | Nợ đã khai |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | Không kế thừa |

Hai lớp `mien-sai-moc-va-neo`, `tham-quyen-cong-merge` chỉ xuất hiện một lần ở wp2182.

**Mục 7 khai đúng 10 lớp kế thừa.**

- Hai finding mở thuộc hai lớp, không có lớp mới.
- Hội tụ lượt 1 → 2 đạt **1/3 = 33,33%**.
- Chưa đủ hai chuyển tiếp liên tiếp dưới 50%.
- F45 và F39 đều đạt lần xuất hiện thứ tư. Phiên điều phối phải xét lại cách làm và ghi mục sổ Q6 mới cho lượt 2 trước khi tiếp tục.
- Chưa lớp nào đạt lần thứ năm.
- Đã dùng 2 lời gọi Codex review đặc tả của wp2211, trong đó r2 dùng 1/2. Đã review 2/3 revision thông thường theo Q2.

## TỰ ĐO

### 1. Định danh và preflight

| Trường | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2211-spec-r1` |
| `reviewed_sha` | `98184b6435f5fc43351676d6cbe48ceb96ad4753` |
| Tree | `c695219bccf78b741d040b7a2649f04e67d7e93a` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| `origin/master` được cấp | `f2745ad606ee57d4f5b1373d442837b263d1bc08` |
| Blob đặc tả | `a56f368b31a8bb589fc8de41bf012ae85a7982ce` |
| SHA-256 | `06246c2375bd2bad51d9136c535b47205b14ce27deac61ca6bb2ab9ca0013f7f` |
| Revision | 2, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Executor dự kiến | `google_antigravity` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Run | `0b6f25c073c6458381565e342a1e8b87` |
| Model/effort thực phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm băm trước khi đọc đặc tả. Blob HEAD và tệp tại chỗ khớp. `core.abbrev=7`. Merge-base đúng base được giao.

Write set thi công dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`.

Ba phép đối chiếu đều rc 0.

```bash
git diff refs/remotes/origin/ops/wp2210-spec-r1:ops/specs/wp2210.md HEAD:ops/specs/wp2211.md
git diff refs/remotes/origin/ops/wp2210-spec-r1:ops/specs/wp2210/do HEAD:ops/specs/wp2211/do
git diff 521ab12 HEAD -- ops/specs/wp2211.md ops/specs/wp2211/do
```

Bảy băm revision lịch sử ở mục 10 đều khớp. Hai OID kích hoạt ADR-0053 và ADR-0055 qua các phép kiểm trên ref được cấp, lần lượt rc 0, 128, 0. Không fetch lại remote.

### 2. Mã nền và ba tệp kỳ vọng

Chạy trên clone sạch của base.

```bash
python3 "$DO/tt_manh.py" k2g2156_
```

Rc 1, nền 22/22, bỏ qua 0, 34 đột biến, 34 lượt, tổng hai lỗi.

| Phép đo mục 5 | Rc | Dòng lệch |
|---|---:|---:|
| Diff bản kê | 1 | 87 |
| Diff dòng đỏ | 0 | 0 |
| Diff tên `ok` | 1 | 34 |

Diff tên `ok` đúng hai tên thừa và 32 tên thiếu.

`dung_ky_vong.py` chạy trong thư mục riêng trả rc 0. `cmp` từng tệp đều rc 0.

| Nội dung | Tự đếm |
|---|---:|
| `KE_CA` | 41 |
| `KE_DOT_BIEN` | 64 |
| `KE_DOI_CHUNG` | 64, mỗi dòng đúng ba ID |
| `KE_DOI_CHUNG_VANG` | 0 |
| Tên `ok` | 62 |
| Dòng đỏ | 2 |

### 3. Mô phỏng M1 và A1–A20

Tôi dựng M1 trên mã base trong bản sao tạm, giữ `_c1106`, `_k2g_chay`, `chay_suite` và bộ chấm hiện hành. Đăng ký 19 ca mới và 32 đột biến theo bảng mục 5.

Ký hiệu W là rc 12 với `phai2="tệp workflow đã đổi trên master"`. B là rc 12 với `phai2` báo workflow vắng tại `base.sha`. Đ là rc 0 với chuỗi đạt và không có `K2 CI`.

| Ca | Kết quả từng lượt | Đột biến đích đổi màu |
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

Tổng cộng **28 lượt fixture, 20 ID, 42/42 quan hệ đột biến–ca đích**.

Đo riêng từng lượt A10, A13, A18 và A19 cũng khớp các vế phân biệt đã khai. A19 dưới `chi_giu_mot_chu_so` đạt ở lượt (i), chết đúng tại `ls-remote` ở lượt (ii).

Ở A18, K2 cho qua dưới đột biến đọc nhầm tip. K0 vẫn có thể làm CLI trả rc 12. Việc đòi chuỗi K2 và `phai2` phát hiện được sai khác.

### 4. Tám điều kiện mục 5 và R1

| Điều kiện | M1 mô phỏng |
|---|---|
| (a)–(c) | Ba diff rc 0/0/0, đều rỗng |
| (d) | 41/41, bỏ qua 0 |
| (e) | `TỔNG: 2 lỗi` |
| (f) | `TT_MANH: rc=1 ca=41 dot_bien=64 luot=64` |
| (g) | Rc 0, 19/19, đủ 31 tên `ok`, diff rc 0 |
| (h) | Rc 0, `SONG,SONG → SONG,GIET` |

R1 đạt trong mô phỏng. Đủ 22 ca cũ, 30 đột biến cũ `ok`, gồm bốn đột biến đổi mỏ neo. Hai dòng đỏ cũ khớp nguyên văn.

Lần dựng đầu thiếu metadata Git trong bản sao. Lần chạy tiếp theo tôi đặt sai mỏ neo `bo_kiem_shallow` trong mã mô phỏng. Tôi sửa hai lỗi dựng này ngoài checkout và chạy lại trên bản sao mới. Bảng trên dùng kết quả cuối.

### 5. Môi trường dựng sẵn và hai phản chứng độc lập

`bash "$DO/moi_truong_sach.sh" <thư-mục-tạm>` trả rc 0, với cấu hình Git toàn cục và hệ thống được cô lập.

| Phép đo | Thừa kế | Môi trường M1 |
|---|---|---|
| Graft tại gốc | 1 | 2 |
| Graft tại worktree/sub | 1 | 2 |
| Graft ngoài kho | 1 | 2 |
| Replace cha M | 1 | 2 |
| Replace với `core.useReplaceRefs=true` | — | 2 |
| Replace cây B | Cây thay thế | Cây thật |
| Shallow thừa kế | true, 1 | false, 2 |
| Namespace | B | M |
| `GIT_DIR` | B | M |

**Phản chứng thứ nhất.** Trên fixture A18, dùng cấu hình `insteadOf` chọn bare thứ hai có tip B. M1 đọc B và K2 cho qua, trong khi K0 vẫn chặn. Trường hợp chỉ dùng kênh cấu hình này thuộc #2197 theo quyết định chủ kho.

**Phản chứng thứ hai.** Biến thể chỉ giữ chỉ số cấu hình từ 0 đến 10 và giới hạn COUNT ở 11 vẫn qua cả 28 lượt fixture của bảng A. Khi chuyển cặp quyết định sang chỉ số 11, M1 đạt còn biến thể chết đúng tại `ls-remote`.

Đây là giới hạn độ phủ của tập ca hữu hạn đã đo. Các đột biến cụ thể mà bảng mục 5 cam kết vẫn bị bắt. Tôi không mở finding riêng cho hai phản chứng này.

### 6. Phép đo bổ sung

| Lệnh hoặc phép đo | Kết quả |
|---|---|
| `k2_giao.py` với bốn cấu hình | Rc 0 cả bốn. 2.250 bộ, phép giao lệch 0, lệnh gộp lệch 446 |
| `k2_canh.py` | Rc 0, 30/30, 16 đột biến |
| `k2_lich_su.py` trên base | Rc 0, 150 commit, 50/17/17, lệch 33 |
| `kiem_r3_log.py --tu-kiem` | Rc 0, 13/13 |
| `doi_chung.py --tu-kiem` | Rc 0, 8/8 |
| `don_g.sh` | Rc 0, giữ đủ ba mã thoát |
| `adr-song --root .` | Rc 0, 72/72 |
| `doctrine-scan --root .` | Rc 0, 21 tệp, 0 lỗi |
| Ruff pin/probe contract | Rc 0, ba vị trí, không lỗi |
| Ruff `--no-cache --select F` trên base | Rc 1, F841=3, F401=8, F541=2, F811=3 |
| `git diff --check d1cc86c HEAD` | Rc 0 |
| `git diff --check` riêng wp2211 so base | Rc 0 |
| `git diff --check origin/master HEAD` | Rc 2, khoảng trắng cuối dòng báo cáo wp2206 lượt 1 dòng 273 |

Sai khác khoảng trắng nằm trong hồ sơ kế thừa ngoài phạm vi revision này.

Bản mô phỏng cuối có hai tệp, +200/−13. Phép đo này chỉ xác nhận tính khả thi của R2. Kích thước mã thi công thật chưa đo.

### 7. Windows và giới hạn bằng chứng

**Windows `required` theo ADR-0060 M3.**

1. Diff không thuộc làn lưu trữ M8.
2. Diff có tệp `.sh` và mã Python thuộc diện M3. Riêng r2 thêm `kiem_r3_log.py` chứa `pathlib` và `encoding=`. Write set thi công cũng chạm `.claude/dev/**`. Dừng tại bước 2.

`_phan_loai_windows` trả `required`, `_cham_m9` trả `True` trên cả bốn phạm vi từ `f99f9a6`, `efd25b2`, `521ab12` và `d1cc86c`.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, kế thừa, Q6 lượt 1, phép giao, ba tệp kỳ vọng, M1 mô phỏng, R1, các phản chứng đóng F41–F44 ngoại trừ F39 |
| `failed` | F45, F39, hai đột biến nền đã khai, Ruff nền, `diff --check` toàn nhánh |
| `skipped` | 0 ca trong lượt tập trung chuẩn. Các lượt bỏ qua có chủ đích thuộc phản chứng F41 và F45 |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, R2 và Ruff trên mã thi công thật |
| `not_measured` | Model/effort từ receipt hoàn tất, log CI thật của ứng viên thi công, xác thực GitHub qua chính script môi trường M1 |

Không đăng gì lên GitHub. Không sửa tệp trong checkout. Đã dọn toàn bộ bản sao và fixture tạm do lượt này tạo.

`/tmp/.git` là thư mục chỉ đọc có sẵn trước lượt review và vẫn rỗng.

HEAD, tree, SHA-256 đặc tả, diff tracked và index đầu–cuối khớp nhau. Không có delta untracked hoặc ignored quan sát được.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2211-d2/dac_ta-2.json`, 2.856 byte.

SHA-256 `2e6794868b825eb5b6d1215689d49a5258cc73e3681719f14f4c8f95d83261d4`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2211-d2/dac_ta-2.json --truoc ops/specs/wp2211/review/verdict_lop/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2211 dac_ta-2 ket_luan=changes_requested
```

**Rc 0.** Tổng cộng 0 P0, 0 P1, 1 P2, 1 P3. Hai lớp mở đều ở lần xuất hiện thứ tư.

KET_LUAN: request_changes
