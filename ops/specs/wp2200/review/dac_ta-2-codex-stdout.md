# REVIEW ĐẶC TẢ wp2200 r2 — lượt 2

**Đề nghị chưa đóng băng đặc tả.** Còn 4 finding thuộc 3 lớp mở, gồm 2 P1, 1 P2 và 1 P3.

M1 đúng trên các đồ thị đã thử. Cả 17 ca và 18 quan hệ ca–đột biến đều hoạt động theo bảng. Tuy nhiên, hai biến thể vi phạm M1 vẫn qua đủ sáu điều kiện nghiệm thu.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2200-spec-r1` |
| `reviewed_sha` | `91b2a29ff7d37e4ae4409b0485aaa9d575ef1141` |
| Tree | `008d44ba9432614fbaaf9cc1a3bd73cd3377a771` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| Đặc tả | `ops/specs/wp2200.md` |
| Blob | `92522fba8d5af7cb1b0b1f7707721c4d8913225a` |
| SHA-256 | `747a81d3786b2bc84f7296f4b8c27dd44a9ad13b4370df66a133fb640633a77a` |
| Revision | 2, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Session ID | `01a2c9fa-876c-7291-afa3-33d3a6db9307` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm băm trước khi đọc đặc tả. Blob tại HEAD và bản trong checkout khớp nhau. Write set dự kiến gồm đúng `packet_loop.py` và `packet_loop_test.py` trong `.claude/dev/`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `32d90dbedb97ac6c873beda353c0fd20dab3f9e0`, SHA-256 đặc tả `f914458afeb7fa96d3cbe816f319cbe420c1f1af18b1f16e9d34c276f7afe386`. Hồ sơ verdict tại `19aa8e9d06a8e2ccc3b7937be87bf202f5d2cd66`.

Đã đọc và đối chiếu bằng `git diff 32d90db HEAD -- ops/specs/wp2200.md ops/specs/wp2200/do`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F15 | **ĐÃ VÁ THẬT** | Gọi `_k2g_chay(..., env=...)` vẫn ném `TypeError`. Cách r2 đặt `GIT_PREFIX=""` cuối `doi` cho rc 12 đúng tên, bỏ bước 0 cho rc 0. Môi trường được hoàn nguyên. |
| F16 | **ĐÃ VÁ THẬT** | M1 từ chối đúng 13/13 tên rỗng. Chỉ giữ `GIT_PREFIX` còn 1/13, bỏ bước 0 còn 0/13. Biến thể cũ chỉ đạt 37/38, ba diff rc 0/1/0, tổng 3 lỗi. F22 là biểu hiện khác cùng lớp. |
| F17 | **ĐÃ VÁ THẬT** | Khi thừa kế `GIT_NO_REPLACE_OBJECTS=1`, A10 r1 cho M1/đột biến rc 12/12. R2 cho 12/0 rồi khôi phục `1`. Khi biến vắng, r2 cũng cho 12/0 và giữ trạng thái vắng. |
| F18 | **ĐÃ VÁ THẬT** | Thay thông điệp chặn bằng `lý do khác trên master`, giữ rc 12. A17 cũ vẫn xanh, A17 r2 và A2 đều đỏ. Gỡ câu chặn cho rc 0, A17 r2 bắt được. |
| F19 | **ĐÃ VÁ THẬT** | Tự đếm chín verdict tiền nhiệm, áp Q3 ở từng lần chuyển packet. Đủ tám lớp kế thừa, không thiếu hoặc thừa. `tuong-thich-gop-comment` có lịch sử 3/2/2 và vào wp2200 với 2. |
| F20 | **ĐÃ VÁ THẬT** | Đo lại hai cửa sổ 150 merge cho 51/17/17 và 50/17/17. Tập lệch khớp cả hai log, chỉ `5b3aabe` ra khỏi cửa sổ. F24 là sai mốc khác. |
| F21 | **VÁ SINH LỖI MỚI** | R2 mô tả đúng phân hoạch 16 mảnh và loại trừ `bo_qua`. Tuy nhiên, bỏ yêu cầu job gom xanh khiến dòng `GOM: 1 lỗi` vẫn thỏa điều kiện chữ mới của R3. |

## FINDINGS

### F22 — P1 — `neo-va-ngu-nghia-dot-bien`

**A11 chưa phân biệt việc chỉ từ chối biến rỗng với việc từ chối mọi giá trị.**

**Vị trí** — `ops/specs/wp2200.md:104–110,136–143,175,192–203`.

Tôi dựng biến thể chỉ từ chối khi `os.environ.get(ten) == ""`, giữ danh sách 13 tên và điều chỉnh các mỏ neo liên quan theo mã mô phỏng. A11 r2 vẫn kiểm đúng mọi tên mà nó gọi.

| Phép đo | M1 | Biến thể chỉ từ chối rỗng |
|---|---:|---:|
| A11 với 13 tên rỗng | 13/13 | 13/13 |
| `GIT_PREFIX="sub/"` | 12 | **0** |
| `GIT_GRAFT_FILE` trỏ tệp graft ngoài kho | 12 | **0** |
| Nền | 38/38 | 38/38 |
| Ba diff rc | 0/0/0 | 0/0/0 |
| Đột biến chạy | 48/48 | 48/48 |
| Sáu điều kiện | Đạt | **Đạt sai** |

Phản chứng `GIT_GRAFT_FILE` dùng đồ thị B–U–M, U đổi workflow, M khôi phục và tệp graft khai cha của M là B.

Cùng lớp này còn một biểu hiện. Đảo thứ tự kiểm 13 tên vẫn qua A11. Khi đồng thời đặt `GIT_GRAFT_FILE` và `GIT_PREFIX`, M1 báo tên thứ nhất, biến thể báo tên thứ hai.

**Đề xuất** — Giữ A11 hiện có, bổ sung trong cùng hàm 13 lượt với tên thứ i mang giá trị khác rỗng và tên kế tiếp mang giá trị rỗng nếu có. Đòi thông điệp của tên thứ i. Tôi đã thử cách này.

| Phiên bản | Số lượt đúng |
|---|---:|
| M1 | 13/13 |
| Chỉ từ chối rỗng | 0/13 |
| Đảo thứ tự | 1/13 |

Giữ cách đặt biến sau khi dựng đồ thị và hoàn nguyên cả hai tên trong `finally`. Cách này tránh rò môi trường sang ca tiếp theo, giữ nguyên helper và số ID ca.

### F23 — P1 — `neo-va-ngu-nghia-dot-bien`

**A10 và `bo_khong_thay` chưa phát hiện việc bỏ `khong_thay=True` riêng ở hai phép `rev-list`.**

**Vị trí** — `ops/specs/wp2200.md:108–119,142–148,174`, `do/k2_canh.py`, hàm `e2_replace`.

Fixture e2 thay nội dung U bằng cây của B nhưng vẫn giữ cha B. Vì vậy, việc đọc sai quan hệ tổ tiên có thể không làm thay đổi tập commit của fixture này.

Tôi dựng biến thể bỏ `khong_thay=True` riêng ở lời gọi `rev-list` dùng chung cho P và Q, giữ cờ ở `ls-tree` và các lời gọi khác.

| Phép đo | M1 | Biến thể |
|---|---:|---:|
| A10 hiện tại | 12 | 12 |
| Nền | 38/38 | 38/38 |
| Ba diff rc | 0/0/0 | 0/0/0 |
| Đột biến chạy | 48/48 | 48/48 |
| Sáu điều kiện | Đạt | **Đạt sai** |

Phản chứng bổ sung dùng cùng đồ thị B–U–M. Thay M bằng commit có cùng cây với M nhưng có cha B. Khi đọc đồ thị nguyên bản, P và Q đều có hai commit và chứa U. Khi đọc theo replace ref, mỗi tập chỉ còn một commit và mất U.

| Phiên bản | e2 hiện tại | Fixture thay cha M |
|---|---:|---:|
| M1 | 12 | 12 |
| Bỏ cờ riêng ở P | 12 | **0** |
| Bỏ cờ riêng ở Q | 12 | **0** |
| Bỏ cờ ở cả P và Q | 12 | **0** |
| `bo_khong_thay` | 0 | 0 |

**Đề xuất** — Bổ sung lượt gọi `_k2g_chay` thứ hai trong A10 dùng fixture thay cha M. Giữ lượt e2 hiện có để tiếp tục đo thay đổi nội dung. Khóa bằng các biến thể bỏ cờ riêng ở P và Q. Dựng từng fixture trong kho riêng và giữ việc hoàn nguyên `GIT_NO_REPLACE_OBJECTS` để tránh hai replace ref tác động lẫn nhau.

Cả F22 và F23 đều tái hiện bằng Git thật, CLI thật và khuôn ca hiện hành. Không cần trình bọc mới, trình giả lỗi Git hay phép đo đặc trưng fixture trong sản phẩm.

### F21 — P2 — `phan-chung-kiem-tra-chung`

**R3 có thể nhận dòng tổng báo lỗi của job gom.**

**Vị trí** — `ops/specs/wp2200.md:209–212`, `.claude/dev/packet_loop_test_manh.py:131–150`, `.github/workflows/ci.yml:1234–1271`.

R2 yêu cầu đủ 16 mảnh `conclusion: success` và dòng tổng không chứa `KHÔNG ĐO`. R1 từng yêu cầu chính job gom xanh. R2 đã bỏ điều kiện này.

Tôi gọi `lenh_gom` trên phân hoạch thật của bản mô phỏng, với bản ghi 16 mảnh tự dựng có rc 0 và `KQ_MANH=success`.

| Dữ liệu giao cho bộ gom | rc | Dòng tổng | Thỏa phép kiểm chữ r2 |
|---|---:|---|---|
| Đủ 16 mảnh | 0 | `GOM: ĐẠT` | Có |
| Thiếu A11 trong mảnh 10 | 1 | `GOM: 1 lỗi` | **Có** |
| Thiếu hiện vật mảnh 10 | 1 | `GOM: 1 lỗi` | **Có** |
| Không có hiện vật | 1 | `GOM: 17 lỗi` | **Có** |
| `bo_qua`, `skipped` | 0 | `GOM: KHÔNG ĐO` | Không |

Bộ gom hiện hành phát hiện được các lỗi trên. Điểm thiếu nằm ở lời khai nghiệm thu của R3.

**Đề xuất** — Khôi phục yêu cầu chính job gom `conclusion: success`, đòi marker dương `GOM: ĐẠT` và đủ 16 mảnh thành công trên cùng run/attempt của H. Giữ hai phản chứng thiếu ca và `bo_qua`. Tránh ghim cứng tổng 2.128 vào mọi revision vì sổ đăng ký có thể thay đổi.

### F24 — P3 — `moc-do-va-bo-dem`

**Hai tệp kỳ vọng đã đổi ở r2 vẫn mang mốc dựng của r1.**

**Vị trí** — `ops/specs/wp2200.md:193–194,263`.

Đặc tả ghi cả ba tệp được dựng lúc `02:26Z` từ bảng hiện hành. Đối chiếu blob qua ba commit cho kết quả sau.

| Tệp | `32d90db` | `19aa8e9` | `91b2a29` |
|---|---:|---:|---:|
| `ky_vong_ke.txt` | 132 dòng | 132 | **134** |
| `ky_vong_do.txt` | 2 dòng | 2 | 2 |
| `ky_vong_ok.txt` | 45 dòng | 45 | **46** |

Hai dòng kê và một dòng `ok` của `k2g2200_bot_bien` chỉ xuất hiện tại r2. Commit r1 ghi `02:26:12Z`, verdict lượt 1 ghi `02:37:51Z`, commit r2 ghi `02:42:38Z`.

**Đề xuất** — Sửa đồng thời mục 5 và mục 9, phân biệt thời điểm dựng r1 với thời điểm cập nhật r2. Nếu không còn giờ dựng chính xác, ghi mốc commit xác minh được và khai giới hạn ấy. Khóa bằng phép so blob và số dòng từng tệp. Tránh dùng giờ commit làm giờ chạy phép đo.

## BẢNG LỚP

Nguồn lịch sử đã tự đếm theo ADR-0069 Q3–Q4.

| Packet | OID hồ sơ |
|---|---|
| wp2182 | `3f968075255282e67b861eda6d61583ee4398310` |
| wp2191 | `f180b70b3ecd1dcf1e46c58fafd1316655fb5c9f` |
| wp2196 | `7c6b1b3268dedca8e756aaf947fc155ec93d74a6` |
| wp2200 lượt 1 | `32d90dbedb97ac6c873beda353c0fd20dab3f9e0` |
| wp2200 lượt 2 | `91b2a29ff7d37e4ae4409b0485aaa9d575ef1141` |

Các cột tiền nhiệm gồm số lần đã kế thừa. Mỗi slug chỉ được tính một lần trong một lượt.

| `class_slug` | 2182 | 2191 | 2196 | Vào 2200 | L1 | L2 | Finding mở | Phép kiểm đóng lớp |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 2 | 3 | 3 | Đóng | F15, F17, hoàn nguyên môi trường |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 2 | 3 | **4** | F22, F23 · P1 | Giá trị biến, thứ tự và thay cha commit |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 2 | 3 | 3 | Đóng | F18, sai thông điệp và bỏ câu chặn |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 2 | 3 | **4** | F24 · P3 | So từng blob với mốc dựng |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 2 | 2 | — | M1 và các đồ thị đã đo |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 2 | 3 | **4** | F21 · P2 | Job gom đạt, thiếu ca và `bo_qua` |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | — | Đối chiếu 2.250 bộ |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | — | Kế thừa đúng, thi công thuộc wp2192 |
| `ke-thua-lop` | 0 | 1 | 0 | 0 | 1 | 1 | Đóng | F19, so tập hai chiều |

**Tỷ lệ hội tụ lượt 1 → 2 là 3/6 = 50%.** Sáu finding cũ đã đóng riêng từng biểu hiện. Hai lớp của F16 và F20 vẫn còn biểu hiện khác, nên chưa được tính vào tử số đóng lớp.

Không có lớp mới ngoài tập U. Chưa chạm dừng cứng lần thứ năm.

Ba lớp đạt lần xuất hiện thứ tư cần mục sổ `xet_lai_cach_lam` mới neo đúng lượt 2 theo Q4–Q6.

```text
lop=neo-va-ngu-nghia-dot-bien loai=dac_ta luot=2
lop=moc-do-va-bo-dem loai=dac_ta luot=2
lop=phan-chung-kiem-tra-chung loai=dac_ta luot=2
```

Không đăng mục sổ lên GitHub theo phạm vi được giao.

## TỰ ĐO

### 1. M1 và các đồ thị lịch sử

Khối M1 của wp2200 r2 khớp nguyên byte với khối tương ứng của wp2196 r3.

| Phép đo | Kết quả | rc |
|---|---|---:|
| `git diff --exit-code 6504f71 f99f9a6 --` ba tệp mã | Rỗng | 0 |
| `k2_giao.py`, hạt 2191 | 450 bộ, giao lệch 0, lệnh gộp lệch 76 | 0 |
| `k2_giao.py`, hạt 2182 | 450 bộ, giao lệch 0, lệnh gộp lệch 99 | 0 |
| `k2_giao.py`, hạt 7 | 450 bộ, giao lệch 0, lệnh gộp lệch 58 | 0 |
| `k2_giao.py`, hạt 31 | 900 bộ, giao lệch 0, lệnh gộp lệch 213 | 0 |
| `k2_canh.py` | 30/30 ca, 16/16 đột biến mô phỏng đổi màu | 0 |

Tổng 2.250 bộ, giao hai lệnh lệch 0, lệnh gộp lệch 446.

Chạy `python3 "$DO/k2_lich_su.py" .` với hai mốc `origin/master`.

| Mốc | Merge | Nền chặn | Luật B chặn | Tip khác B | Lệch | rc |
|---|---:|---:|---:|---:|---:|---:|
| `6504f71` | 150 | 51 | 17 | 17 | 34 | 0 |
| `f99f9a6` | 150 | 50 | 17 | 17 | 33 | 0 |

Trên base được giao, cả sáu trường số liệu và tập SHA lệch khớp `k2_lich_su_f99f9a6.log`. PR #2179 vẫn thuộc tập lệch. Khoảng dài nhất là 673 commit.

### 2. Lượt nền sạch

```bash
python3 "$DO/tt_manh.py" k2g2156_ < /dev/null > tt.log 2>&1
```

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=22 dot_bien=34 luot=34
```

Đã chạy nguyên ba pipeline tại mục 5.

| Tệp kỳ vọng | Thừa | Thiếu | Dòng dữ liệu lệch | rc diff |
|---|---:|---:|---:|---:|
| `ky_vong_ke.txt` | 4 | 48 | **52** | 1 |
| `ky_vong_do.txt` | 0 | 0 | **0** | 0 |
| `ky_vong_ok.txt` | 2 | 16 | **18** | 1 |

Số đếm r2 đúng. Hai đột biến đỏ sẵn là `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

### 3. Ma trận A1–A17

Mô phỏng M1 trên clone tạm của base, gọi `_k2g_chay` và CLI thật. Đã kiểm các điều kiện dựng A9, A10, A13, A16 và các chuỗi `phai2` tương ứng.

| Ca | M1 rc | Đột biến | rc sau đột biến | Đổi màu |
|---|---:|---|---:|---|
| A1 | 0 | `bo_ancestry` | 12 | Có |
| A2 | 12 | `chi_hai_dau` | 0 | Có |
| A3 | 12 | `bo_commit_gop` | 0 | Có |
| A4 | 0 | `bo_ancestry` | 12 | Có |
| A5 | 12 | `chi_blob` | 0 | Có |
| A6 | 12 | `tha_vang` | 0 | Có |
| A7 | 12 | `quay_lai_lenh_gop` | 0 | Có |
| A8 | 0 | `chi_P` | 12 | Có |
| A9 | 12 | `bo_kiem_graft` | 0 | Có |
| A10 | 12 | `bo_khong_thay` | 0 | Có |
| A11 | 12 × 13 | `bo_kiem_bien` | 12, sai lý do ở tên đầu | Có |
| A11 | 12 × 13 | `bot_bien` | 12, sai lý do ở tên đầu | Có |
| A12 | 12 | `bo_kiem_goc` | 12, workflow đổi | Có |
| A13 | 12 | `bo_full_tree` | 0 | Có |
| A14 | 0 | `so_voi_h` | 12 | Có |
| A15 | 12 | `so_voi_h` | 0 | Có |
| A16 | 0 | `bo_full_tree_tip` | 12 | Có |
| A17 | 12 | `bo_cau_chan` | 0 | Có |

A11 và A12 chứng minh vai trò của `phai2` khi rc giữ nguyên. Với A11, tôi chạy riêng từng tên dưới cả hai đột biến để kiểm đủ 13 kết quả sau điểm dừng đầu tiên của hàm ca.

### 4. Ba tệp kỳ vọng, sáu điều kiện và R1

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2200_ < /dev/null > tt.log 2>&1
```

| Bản mô phỏng | Nền | Ba diff rc | Lượt đột biến | Tổng lỗi | Sáu điều kiện |
|---|---:|---|---:|---:|---|
| M1 đúng | 38/38 | 0/0/0 | 48 | 2 | Đạt |
| Chỉ giữ `GIT_PREFIX` | 37/38 | 0/1/0 | 48 | 3 | Không đạt |
| Chỉ từ chối biến rỗng | 38/38 | 0/0/0 | 48 | 2 | **Đạt sai** |
| Bỏ cờ ở `rev-list` | 38/38 | 0/0/0 | 48 | 2 | **Đạt sai** |

Cả bốn lượt trả rc 1. Ba lượt đạt sáu điều kiện có cùng SHA-256 trên 185 dòng bằng chứng gồm bản kê, `ok`, `ĐỎ`, tổng nền, tổng lỗi và `TT_MANH`.

`10da2744b2cb017116bdfb83e07a2bcdb3636b38699fbaf237640838eba5ceb8`

Đếm độc lập trên đăng ký và hiện vật.

| Đại lượng | `k2g2156_` | `k2g2200_` | Tổng |
|---|---:|---:|---:|
| Ca | 22 | 16 | 38 |
| Đột biến | 32 | 16 | 48 |
| Dòng `ok` | 30 | 16 | 46 |
| Dòng `ĐỎ` | 2 | 0 | 2 |
| Dòng đối chứng | 32 | 16 | 48 |

Mỗi đột biến có đúng ba đối chứng `DOI_CHUNG_DOCTRINE`. Không có `KE_DOI_CHUNG_VANG`. Cả 48 mỏ neo trong bản mô phỏng đều duy nhất. Bốn đột biến đổi mỏ neo có dòng `ok`. Hai tên bị loại đúng là `bo_rev_list_wf` và `bo_full_history`.

R1 và số đếm mục 5 nhất quán.

### 5. R2, R3 và Ruff

- **R2** — `git diff --numstat` trên bản mô phỏng cho hai tệp, +271/−18. `git diff --check` rc 0. Nằm trong trần ADR-0053. Chưa có H thi công thật.
- **R3** — Classifier trả `chay` cho từng tệp trong write set. Sổ Linux có 2.130 ca, phân hoạch bắt buộc có 2.128 ca, đủ 38 ca K2. Hai ca `CA_DAI` nằm ngoài phân hoạch. Phản chứng bộ gom ở F21.
- **Ruff pin/probe** — `loi_ruff_ci()` trả `([], 3)`, rc 0.
- **Bare Ruff** — `python3 -B -m ruff check --no-cache --select F --output-format concise .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py` trả rc 1 trên cả nền và mô phỏng. F841 = 3, F401 = 8, F541 = 2, F811 = 3. Delta bằng 0.

Các OID khai ADR-0053 và ADR-0055 đều qua ba phép kiểm trên lịch sử local được cấp, với rc lần lượt `0/128/0`.

### 6. Windows và M9

Áp ADR-0060 M3 theo đúng thứ tự.

1. Diff chứa `ops/specs/**`, không thuộc làn lưu trữ M8.
2. Các tệp Python mới chứa `subprocess` và `pathlib`. Dừng ở bước này.

**Windows `required`.** `_phan_loai_windows` trả `required`. `_cham_m9` trả `True` vì diff chứa `ops/**/*.py`. Hai tệp dự kiến thi công cũng thuộc `.claude/dev/**`.

Windows và `full_mutant_audit` đều `not_run` theo phạm vi review đặc tả.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Identity, băm, lịch sử kế thừa, phép giao, 30 ca mô phỏng, 18 quan hệ ca–đột biến, ba tệp kỳ vọng, R1, Ruff delta, validator verdict |
| `failed` | F21–F24, bare Ruff rc 1, hai đột biến nền đỏ đã khai |
| `skipped` | 0 ca trong các lượt tập trung |
| `not_run` | Selftest đầy đủ, Windows, CI PR, full mutant audit |
| `not_measured` | H thi công, freshness GitHub ngoài snapshot, ruleset hiện hành, receipt runtime hoàn tất, readback comment sổ trên GitHub |

## VERDICT

Đã ghi `/tmp/wp2200-d2/dac_ta-2.json` theo `verdict_lop.v1`, với `ket_luan=changes_requested`, 4 finding, 3 lớp mở và 7 dòng đối chiếu.

SHA-256 bản ghi:

`889d44a5ba41a7082f2e5d7efb6e93438b609e87780040c03805749beb13bc63`

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2200-d2/dac_ta-2.json --truoc ops/specs/wp2200/review/verdict_lop/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2200 dac_ta-2 ket_luan=changes_requested
rc=0
```

HEAD và tree cuối lượt khớp đầu lượt. `git diff`, `git diff --cached` và `git status` gồm cả untracked, ignored đều sạch tại hai mốc quan sát.

Đã dọn các bản sao tạm. `/tmp/.git` là điểm gắn `tmpfs` chỉ đọc, rỗng, có sẵn từ đầu và vẫn rỗng khi kết thúc. Không sửa checkout được giao, không đăng gì lên GitHub.

KET_LUAN: request_changes
