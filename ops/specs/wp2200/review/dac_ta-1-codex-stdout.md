# REVIEW ĐẶC TẢ wp2200 r1 — lượt 1

**Đề nghị chưa đóng băng đặc tả.** Có 7 finding thuộc 6 lớp mở, gồm 2 P1, 3 P2 và 2 P3.

M1 đúng trên các đồ thị đã thử. Ba tệp kỳ vọng khớp R1 và số đếm mục 5. Tuy nhiên, A11 không truyền được biến môi trường theo cách đặc tả chỉ định. Một biến thể bỏ kiểm 12 trong 13 biến môi trường vẫn qua đủ sáu điều kiện nghiệm thu.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2200-spec-r1` |
| `reviewed_sha` | `32d90dbedb97ac6c873beda353c0fd20dab3f9e0` |
| Tree | `79bc5d9747eb379af66712d45f624c72c7828ea4` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| Đặc tả | `ops/specs/wp2200.md` |
| Blob | `55563402219b1f716cdde63bc019ace8ebcf6074` |
| SHA-256 | `f914458afeb7fa96d3cbe816f319cbe420c1f1af18b1f16e9d34c276f7afe386` |
| Revision | 1, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Session ID | `01a2c9eb-fe09-7a93-8ee4-d8a788a138b8` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm băm trước khi đọc đặc tả. Blob tại HEAD và bản trong checkout khớp nhau. Hai tệp thuộc write set dự kiến và `packet_loop_test_manh.py` không có diff so với base.

## FINDINGS

### F15 — P1 — `doi-chung-va-do-phu-r1`

**A11 yêu cầu tham số `env` mà `_k2g_chay` không nhận.**

**Vị trí** — `ops/specs/wp2200.md:126–141,165`, `packet_loop_test.py:9381,22977–22982`.

Hàm hiện có mang chữ ký:

```python
def _k2g_chay(c, doi, rc_doi, phai="", phai2="", cam=None, them=None):
    rc, o, e = _c1106(c, them=them, doi=doi)
```

Tham số `env` nằm ở `_c1106`. `_k2g_chay` không chuyển tiếp tham số này.

**Bằng chứng tự đo**

| Phép gọi | Kết quả |
|---|---|
| `_k2g_chay(..., env={"GIT_PREFIX": ""})` | `TypeError: unexpected keyword argument 'env'` |
| `_k2g_chay(...)` không đặt biến | rc 0, trái kỳ vọng A11 |
| `_c1106(..., env={"GIT_PREFIX": ""})` | rc 12, đúng thông điệp |
| `_k2g_chay` với biến đặt tạm bằng `patch.dict` | rc 12 |
| Cùng ca dưới `bo_kiem_bien` | rc 0 |

**Đề xuất** — Sửa mục 4 và A11, quy định đặt biến trong phạm vi `patch.dict(os.environ)` khi gọi `_k2g_chay`. Đặt biến sau khi dựng đồ thị trong `doi`. Kiểm việc hoàn nguyên môi trường để tránh ảnh hưởng ca kế tiếp. Cách này giữ nguyên helper và bộ chấm hiện hành.

### F16 — P1 — `neo-va-ngu-nghia-dot-bien`

**A11 và `bo_kiem_bien` không phát hiện việc bỏ kiểm 12 biến môi trường còn lại.**

**Vị trí** — `ops/specs/wp2200.md:103–109,165,182–193,214,223–230`.

M1 quy định kiểm 13 tên. A11 chỉ thử `GIT_PREFIX=""`. Tôi dựng một biến thể chỉ giữ `GIT_PREFIX` trong danh sách kiểm, cập nhật mỏ neo tương ứng của `bo_kiem_bien` để vẫn gỡ đúng bước 0.

| Phép đo | M1 đúng | Chỉ giữ `GIT_PREFIX` |
|---|---:|---:|
| Ca nền đạt | 38/38 | 38/38 |
| Đột biến chạy | 47/47 | 47/47 |
| Ba diff rc | 0/0/0 | 0/0/0 |
| Bỏ qua | 0 | 0 |
| Tổng lỗi | 2 | 2 |
| Sáu điều kiện nghiệm thu | Đạt | **Đạt sai** |

Hai lượt có cùng SHA-256 trên 182 dòng bằng chứng liên quan:

`ba3a70cc0e7687f681c04047967cca56f1669ecbfef517c4aa231ccd7aa4b35c`

Trên CLI thật của hai bản mô phỏng, đặt riêng từng biến rỗng cho kết quả sau.

| Biến | M1 | Biến thể |
|---|---:|---:|
| `GIT_PREFIX` | 12 | 12 |
| `GIT_GRAFT_FILE` | 12 | **0** |
| `GIT_SHALLOW_FILE` | 12 | **0** |

Tôi còn thử một A11 lặp đủ 13 tên, giữ nguyên `_k2g_chay`, kiểm đúng thông điệp của từng tên.

| Phiên bản | Số tên bị từ chối đúng thông điệp |
|---|---:|
| M1 | 13/13 |
| Chỉ giữ `GIT_PREFIX` | 1/13 |
| Bỏ bước 0 | 0/13 |

**Đề xuất** — Giữ một ID A11, lặp 13 trường hợp trong chính hàm ca. Danh sách kỳ vọng lấy độc lập từ mục 4. Đặt từng biến sau khi dựng fixture, hoàn nguyên sau mỗi lần gọi. Cách này giữ nguyên số ca, bảng đột biến và các tệp kỳ vọng. Tránh lấy danh sách từ mã sản phẩm vì danh sách bị cắt sẽ làm phép thử bị cắt theo.

### F17 — P2 — `doi-chung-va-do-phu-r1`

**A10 phụ thuộc `GIT_NO_REPLACE_OBJECTS` của tiến trình cha.**

**Vị trí** — `ops/specs/wp2200.md:105–109,135–138,164`, `packet_loop_test.py:69–76,106–116,177–191`.

M1 chủ ý cho phép biến này. Bộ cô lập Git hiện hành giữ biến thừa kế ấy. Khi biến đã được đặt, đột biến bỏ `--no-replace-objects` không còn tạo khác biệt như bảng A10 yêu cầu.

**Bằng chứng tự đo**

| Môi trường chạy A10 | M1 | `bo_khong_thay` |
|---|---|---|
| Không đặt biến | 12, đúng | 0, bị bắt |
| `GIT_NO_REPLACE_OBJECTS=1` | 12, đúng | 12, vẫn xanh |
| Tạm bỏ biến trong A10 | 12, đúng | 0, bị bắt |

Cả ba trường hợp đều dựng được replace ref và qua điều kiện dựng của A10.

**Đề xuất** — Trong riêng A10, tạm bỏ `GIT_NO_REPLACE_OBJECTS` bằng phạm vi hoàn nguyên môi trường. Tôi đã thử cách này, đột biến bị bắt và giá trị `1` được khôi phục sau ca. Không thay danh sách biến M1 từ chối, tránh thay đổi hành vi sản phẩm.

### F18 — P2 — `dieu-kien-va-dau-ra-ca-comment`

**A17 không kiểm thông điệp chặn riêng như mục 4 khai.**

**Vị trí** — `ops/specs/wp2200.md:129–133,171,215`, `packet_loop_test.py:23049–23055`.

A17 dùng ca có sẵn `_k2g_a3_wf_doi`. Ca này gọi:

```python
_k2g_chay(c, doi, 12, "K2 CI")
```

`phai2` thực tế là chuỗi rỗng.

Tôi thay riêng thông điệp `tệp workflow đã đổi trên master` thành `lý do khác trên master`, giữ rc 12 và nhãn K2 CI.

| Ca | Kết quả |
|---|---|
| A2 | Bắt được thông điệp sai |
| A17 hiện có | **Vẫn xanh** |
| A17 thêm `phai2` theo mục 4 | Bắt được thông điệp sai |
| A17 thêm `phai2` dưới `bo_cau_chan` | Bắt được rc 0 |

**Đề xuất** — Cho phép thêm đúng đối số `phai2` vào lời gọi của `_k2g_a3_wf_doi`. Giữ ID và đồ thị hiện hành. Khóa bằng cả hai phản chứng trên để tránh siết chuỗi làm mất khả năng phát hiện việc gỡ câu chặn.

Finding này liên quan đến đối số chưa truyền của ca A17, độc lập với nợ tách stdout/stderr và dòng tóm tắt ở #2201.

### F19 — P2 — `ke-thua-lop`

**Mục 7 thiếu một lớp đủ điều kiện kế thừa theo ADR-0069 Q3.**

**Vị trí** — `ops/specs/wp2200.md:207–221`.

Tự đếm chín JSON `verdict_lop` của ba packet tiền nhiệm, mỗi slug tối đa một lần trên mỗi lượt không approve, rồi áp Q3 tại từng lần chuyển packet.

`tuong-thich-gop-comment` xuất hiện ở cả ba lượt wp2182. Lớp này vào wp2191 với 2 lần, giữ 2 lần qua wp2196 và đủ điều kiện vào wp2200 với 2 lần.

Hồ sơ `wp2196.md:319` và bảng lớp review lượt 3 của wp2196 đều ghi nhận lớp ấy, với phần thi công thuộc wp2192.

Phép so tập hai chiều cho kết quả:

```text
Đủ điều kiện kế thừa: 8 lớp
Mục 7 liệt kê:        7 lớp
Thiếu:                tuong-thich-gop-comment
Thừa:                 không
```

**Đề xuất** — Bổ sung dòng `tuong-thich-gop-comment | 2 | 2 | thuộc wp2192` vào mục 7. Kiểm lại bằng phép so tập hai chiều trên toàn bộ lịch sử. Giữ nguyên phạm vi thi công K2 để tránh đưa việc sửa comment trở lại packet này.

### F20 — P3 — `moc-do-va-bo-dem`

**Kết luận dùng lại mọi log cho base mới rộng hơn bằng chứng.**

**Vị trí** — `ops/specs/wp2200.md:10–13,69–71`, `do/k2_lich_su.py:14–27`.

Ba tệp mã đúng là không đổi giữa hai mốc. Tuy nhiên, `k2_lich_su.py` phụ thuộc chuỗi first-parent của `origin/master`.

Tôi chạy `python3 "$DO/k2_lich_su.py" . 150` trên hai clone riêng.

| `origin/master` | Nền chặn | Luật B chặn | Tip khác B | Lệch | rc |
|---|---:|---:|---:|---:|---:|
| `6504f71` | 51 | 17 | 17 | 34 | 0 |
| `f99f9a6` | 50 | 17 | 17 | 33 | 0 |

Commit `5b3aabe` đã ra khỏi cửa sổ 150 merge. PR #2179 vẫn thuộc tập lệch.

**Đề xuất** — Giới hạn lời khai dùng lại log theo từng loại phép đo. Giữ nguyên số lịch sử tại `6504f71` với đúng nhãn mốc, hoặc cập nhật log cho base mới. Kiểm cả ba số hạng và tập SHA lệch để tránh kết luận từ riêng diff mã nguồn.

### F21 — P3 — `phan-chung-kiem-tra-chung`

**Tên R3 và mục 8 khai phạm vi rộng hơn job CI được viện dẫn.**

**Vị trí** — `ops/specs/wp2200.md:199,230`, `.github/workflows/ci.yml:1171–1175,1222–1237`, `packet_loop_test_manh.py:52–63,165–173`.

`gate-packet-loop (ubuntu-latest)` là job gom 16 mảnh. Trên bản mô phỏng Linux, tôi đo được:

- Sổ đăng ký có 2.130 ca.
- Phân hoạch bắt buộc có 2.128 ca, gồm đủ 38 ca K2.
- Hai ca `CA_DAI` được chuyển sang workflow khác.
- Chế độ `--manh` không chạy bảng đột biến.
- `lenh_gom` trả 1 khi thiếu hiện vật ở chế độ `chay`, nhưng trả 0 kèm `KHÔNG ĐO` khi `packet_loop=bo_qua` và job mảnh bị bỏ qua.

Classifier hiện trả `chay` cho cả hai tệp dự kiến thi công.

**Đề xuất** — Đổi mô tả R3 thành bộ ca bắt buộc của `gate-packet-loop`, yêu cầu bằng chứng dương từ 16 mảnh trên đúng H. Ghi rõ phần do workflow khác phụ trách. Kiểm bằng hiện vật thiếu và đường `bo_qua` để tránh đọc trạng thái xanh thành bằng chứng chạy đủ ca.

## BẢNG LỚP

Nguồn lịch sử đã đọc và tự đếm:

| Packet | OID hồ sơ |
|---|---|
| wp2182 | `3f968075255282e67b861eda6d61583ee4398310` |
| wp2191 | `f180b70b3ecd1dcf1e46c58fafd1316655fb5c9f` |
| wp2196 | `7c6b1b3268dedca8e756aaf947fc155ec93d74a6` |

Các cột tiền nhiệm dưới đây gồm số đã kế thừa. Cột cuối tính lượt review đặc tả này trên `32d90dbedb97ac6c873beda353c0fd20dab3f9e0`.

| `class_slug` | wp2182 | wp2191 | wp2196 | Vào wp2200 | Sau L1 | Finding mở | Phép kiểm đóng lớp |
|---|---:|---:|---:|---:|---:|---|---|
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 2 | **3** | F15, F17 · P1 | A10, A11 kiểm soát môi trường và hoàn nguyên |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 2 | **3** | F16 · P1 | 13/13 tên, bắt biến thể chỉ giữ một tên |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 2 | **3** | F18 · P2 | A17 bắt cả sai lý do và gỡ chặn |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 2 | **3** | F20 · P3 | Đối chiếu đúng mốc và tập SHA |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 2 | — | M1, A9, A10, A13, A16 |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 2 | **3** | F21 · P3 | Phạm vi mảnh và bằng chứng chạy dương |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | — | Phép giao và các đồ thị A1–A8 |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | — | Giữ lịch sử, thi công thuộc wp2192 |
| `ke-thua-lop` | 0 | 1 | 0 | 0 | **1** | F19 · P2 | So tập slug hai chiều |

**Tổng cộng 7 finding, 6 lớp mở.** Có 5 lớp đạt lần xuất hiện thứ ba sau kế thừa. ADR-0069 Q4, Q6 yêu cầu phiên điều phối xét lại cách làm và ghi mục sổ mới neo `loai=dac_ta luot=1` cho các lớp này trước khi tiếp tục.

Chưa chạm dừng cứng lần thứ năm của wp2200. Tỷ lệ hội tụ nội bộ wp2200 là `N/A` vì đây là lượt đầu. Không phát sinh mục đối chiếu lượt trước.

## TỰ ĐO

### 1. M1 và phép giao lịch sử

Khối M1 của wp2200 và wp2196 r3 khớp nguyên byte trong phạm vi đã đối chiếu.

| Phép kiểm | Kết quả | rc |
|---|---|---:|
| `git diff --exit-code 6504f71 origin/master --` ba tệp mã | Rỗng | 0 |
| `k2_giao.py`, hạt 2191 | 450 bộ, giao lệch 0, lệnh gộp lệch 76 | 0 |
| `k2_giao.py`, hạt 2182 | 450 bộ, giao lệch 0, lệnh gộp lệch 99 | 0 |
| `k2_giao.py`, hạt 7 | 450 bộ, giao lệch 0, lệnh gộp lệch 58 | 0 |
| `k2_giao.py`, hạt 31 | 900 bộ, giao lệch 0, lệnh gộp lệch 213 | 0 |
| `k2_canh.py` | 30/30 đúng, 16/16 đột biến đổi màu | 0 |
| 13 biến môi trường rỗng | 13/13 bị từ chối đúng tên trước Git | 0 |

Tổng 2.250 bộ, phép giao lệch 0, lệnh gộp lệch 446. Không phát hiện lỗi trong luật M1 trên phạm vi đã đo.

### 2. Lượt nền sạch

Đã chạy trong clone mới tại base được giao:

```bash
python3 "$DO/tt_manh.py" k2g2156_ < /dev/null > tt.log 2>&1
```

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=22 dot_bien=34 luot=34
```

Hai đột biến đỏ đúng nguyên văn là `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

Đã chạy nguyên ba pipeline `grep`, `awk`, `sort`, `diff` tại mục 5.

| Tệp kỳ vọng | Thừa | Thiếu | Tổng dòng dữ liệu lệch | rc diff |
|---|---:|---:|---:|---:|
| `ky_vong_ke.txt` | 4 | 46 | **50** | 1 |
| `ky_vong_do.txt` | 0 | 0 | **0** | 0 |
| `ky_vong_ok.txt` | 2 | 15 | **17** | 1 |

Cả ba số đếm khai tại dòng 192 đều đúng. Số dòng tính theo dữ liệu có tiền tố `< ` hoặc `> `, loại dòng điều khiển của `diff`.

### 3. Ma trận A1–A17

Tự mô phỏng M1 trên mã base trong clone tạm, dựng các ca qua `_k2g_chay`, dùng CLI và bộ chấm có sẵn. A11 dùng cách đặt biến tạm đã nêu tại F15.

| Ca | M1 rc | Kết quả M1 | Sau đột biến rc | Đột biến |
|---|---:|---|---:|---|
| A1 | 0 | Đạt | 12 | `bo_ancestry` |
| A2 | 12 | Chặn | 0 | `chi_hai_dau` |
| A3 | 12 | Chặn | 0 | `bo_commit_gop` |
| A4 | 0 | Đạt | 12 | `bo_ancestry` |
| A5 | 12 | Chặn đổi mode | 0 | `chi_blob` |
| A6 | 12 | Chặn xóa rồi thêm lại | 0 | `tha_vang` |
| A7 | 12 | Chặn | 0 | `quay_lai_lenh_gop` |
| A8 | 0 | Đạt | 12 | `chi_P` |
| A9 | 12 | Từ chối graft | 0 | `bo_kiem_graft` |
| A10 | 12 | Chặn | 0 | `bo_khong_thay` |
| A11 | 12 | Từ chối `GIT_PREFIX` | 0 | `bo_kiem_bien` |
| A12 | 12 | Workflow vắng tại B | 12, workflow đổi | `bo_kiem_goc` |
| A13 | 12 | Chặn | 0 | `bo_full_tree` |
| A14 | 0 | Đạt | 12 | `so_voi_h` |
| A15 | 12 | Chặn | 0 | `so_voi_h` |
| A16 | 0 | Đạt | 12 | `bo_full_tree_tip` |
| A17 | 12 | Chặn | 0 | `bo_cau_chan` |

Cả 17 quan hệ ca–đột biến đều đổi màu trong môi trường đối chứng. A12 được phân biệt đúng bằng `phai2` dù rc giữ nguyên.

Lần dựng A5 đầu tiên của tôi thêm thao tác checkout trở về `pr` sau khi đổi mode, gây lỗi fixture và kết quả 37/38. Tôi đã dựng lại trên clone mới theo `c7`, giữ checkout tại master sau commit đổi mode. Kết quả A5 và đột biến của nó đúng như bảng. Không tính lỗi dựng ban đầu thành finding.

### 4. Ba tệp kỳ vọng và sáu điều kiện

Đã chạy:

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2200_ < /dev/null > tt.log 2>&1
```

| Điều kiện | Mô phỏng M1 | Đánh giá |
|---|---|---|
| (a) Bản kê | diff rc 0, rỗng | Đạt |
| (b) Hai dòng đỏ | diff rc 0, rỗng | Đạt |
| (c) Danh sách `ok` | diff rc 0, rỗng | Đạt |
| (d) Nền | 38/38, bỏ qua 0 | Đạt |
| (e) Tổng lỗi | 2 | Đạt |
| (f) `TT_MANH` | `rc=1 ca=38 dot_bien=47 luot=47` | Đạt |

Đếm độc lập trên bảng đăng ký và hiện vật:

| Đại lượng | `k2g2156_` | `k2g2200_` | Tổng |
|---|---:|---:|---:|
| Ca | 22 | 16 | 38 |
| Đột biến | 32 | 15 | 47 |
| Dòng `ok` | 30 | 15 | 45 |
| Dòng `ĐỎ` | 2 | 0 | 2 |
| Dòng đối chứng | 32 | 15 | 47 |

Mỗi đột biến có đúng ba đối chứng `DOI_CHUNG_DOCTRINE`. Không có `KE_DOI_CHUNG_VANG`. Bốn đột biến đổi mỏ neo đều có dòng `ok`. Hai đột biến bị xóa đều có `ok` trên nền.

R1 và các số đếm hiện đã nhất quán. F16 vẫn cho thấy sáu điều kiện chưa đủ phát hiện một thay đổi sai của M1.

### 5. R2, R3 và Ruff

- **R2** — Mô phỏng chạm hai tệp, thêm 246 dòng, xóa 17 dòng. `git diff --check` rc 0. Nằm trong trần ADR-0053. Chưa có H thi công thật.
- **R3** — Classifier trả `chay` cho cả hai tệp. Đã đo phân hoạch và bộ gom như F21. CI PR thật `not_run`.
- **Ruff pin/probe** — `loi_ruff_ci()` không có lỗi, 3 chốt, rc 0.
- **Bare Ruff** — `python3 -B -m ruff check --no-cache --select F --output-format concise .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py` trả rc 1 trên cả nền và mô phỏng. F841 = 3, F401 = 8, F541 = 2, F811 = 3. Delta bằng 0.

Các OID khai ADR-0053 và ADR-0055 đều qua ba phép kiểm trên lịch sử local được cấp, với rc lần lượt `0/128/0`. Freshness của remote ngoài snapshot chưa đo.

### 6. Windows và M9

Áp ADR-0060 M3 theo đúng thứ tự:

1. Không thuộc làn lưu trữ M8 vì diff chứa `ops/specs/**`.
2. Khớp các dòng Python mới chứa `subprocess` và `pathlib`. Dừng tại bước này.

**Windows `required`.** `_phan_loai_windows` trả `required`. `_cham_m9` trả `True` vì diff chứa `ops/**/*.py`. Hai tệp dự kiến thi công cũng thuộc `.claude/dev/**`.

Windows và `full_mutant_audit` đều `not_run` đúng phạm vi review đặc tả. Không coi việc chưa chạy là finding.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Identity, băm, phép giao, mô phỏng 30 ca, ma trận 17 quan hệ sau điều chỉnh A11, đối chiếu ba tệp kỳ vọng, Ruff delta, validator verdict |
| `failed` | F15–F21, bare Ruff rc 1, hai đột biến nền đỏ đã khai |
| `skipped` | 0 ca trong lượt tập trung |
| `not_run` | Selftest đầy đủ, Windows, CI PR, full mutant audit |
| `not_measured` | H thi công, freshness GitHub ngoài refs được cấp, receipt runtime hoàn tất, ruleset hiện hành trên GitHub |

## VERDICT

Đã ghi `/tmp/wp2200-d1/dac_ta-1.json` theo `verdict_lop.v1`, với `ket_luan=changes_requested`, 7 finding, 6 lớp mở và `doi_chieu=[]`.

SHA-256 bản ghi:

`c021010daff588a1f8884e0332eb1ef72e5cace3e20b7a4dd23abb93ede2a819`

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2200-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2200 dac_ta-1 ket_luan=changes_requested
rc=0
```

HEAD và tree cuối lượt khớp đầu lượt. `git diff`, `git diff --cached` và `git status` gồm cả untracked, ignored đều sạch tại hai mốc quan sát. Đã dọn các bản sao tạm, xác nhận `/tmp/.git` không tồn tại bên ngoài điểm gắn ảo của sandbox. Không sửa checkout được giao và không đăng gì lên GitHub.

KET_LUAN: request_changes
