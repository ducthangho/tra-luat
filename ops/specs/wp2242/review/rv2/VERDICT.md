# Review đặc tả wp2242 r2 — lượt 2

**Đề nghị approve đặc tả.** Finding P2 của lượt trước đã được vá thật. Tôi tự dựng M1 và M2 trên bản sao ngoài kho, xác nhận cả bốn dòng A3, tính duy nhất của mỏ neo và hai biên ngày của cổng thật. Không phát hiện finding mới.

| Mức | Finding còn mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 0 |
| P3 | 0 |

## 1. Neo review

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `7dc1af4ca644d30deb4bc10c8997f0d81e509d87` |
| Tree | `d35c3fff7c45386599bac0e698d455c9fe2bee9c` |
| Mốc soạn | `5e15b3dfee25639cad6f24bd95244453ed10f644` |
| Đặc tả | `ops/specs/wp2242-r2.md` |
| SHA-256 | `a5a7470af0a890a3f4175c7de106b29aba1f1775fa7600aecfe1ab9f4948f2b4` |
| Review Class | `sensitive`, khớp classifier |
| Provider | `openai_codex` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Run | `143d8eb8` |
| Model/effort thực phục vụ | `KHONG_DO_DUOC` |
| Môi trường | Linux, Python 3.12.3, sandbox `workspace-write` |

SHA-256 của blob tại HEAD và bản đọc trong checkout đều khớp giá trị được giao. HEAD và tree đầu/cuối giữ nguyên. Không có thay đổi tracked, staged hoặc tệp untracked. Cuối lượt có thư mục ignored `.codex/` rỗng.

Write set thi công gồm đúng `ops/bash_nen.py` và `ops/cong_cu_test.py`. Đây là review đặc tả trước cấp lease. Tôi không xác nhận generation hay authority thi công.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là commit `389c3e1db2be6fe85c7696e8aaadd147e77441b5`, run `59ff3f08`. SHA-256 r1 khớp bản ghi verdict.

### f1 — ĐÃ VÁ THẬT

| Trường | Nội dung |
|---|---|
| ID | `f1` |
| `class_slug` | `a3-thieu-doi-chung-ban-kinh` |
| Mức lượt trước | P2 |
| Vị trí | `ops/specs/wp2242-r2.md:83–99` |
| Trạng thái | Đóng |

**Bằng chứng tự đo**

Tôi đọc trọn diff r1 → r2. Bản r2 bổ sung đối chứng hai phía của hạn, quy định mỗi bản sao chạy trong tiến trình mới, giữ chốt mới của `t49` và khai trước các tập kết quả mong đợi.

Tôi dựng bốn bản sao riêng ngoài kho, dùng `_chay_1_ca` của chính từng bản để phân loại đủ 61 ca. Ngày chạy là 2027-01-01 UTC.

| Hạn kho | Thay ngày M2 | Qua | `giet_that` | `bo_qua` | `tin_dung_gia` |
|---|---|---:|---|---|---|
| 2026-12-31 | Có | 61 | ∅ | ∅ | ∅ |
| 2027-03-31 | Có | 61 | ∅ | ∅ | ∅ |
| 2027-03-31 | Bỏ | 59 | `t49` | `t63` | ∅ |
| 2026-12-31 | Bỏ | 57 | `t26`, `t36`, `t49` | `t63` | ∅ |

**Cả bốn dòng khớp chính xác A3.** Bốn trình đo đều kết thúc rc 0.

Ở hai dòng bỏ bước thay ngày:

- `t49` chết đúng chốt mới `(3) sai ngay gia`.
- `t63` nhận `BoQuaMoiTruong` vì đối chứng `t49` đã đỏ, đúng cơ chế tại `ops/cong_cu_test.py:6529–6534`.
- Với hạn cũ, `t26` thất bại ở nền sạch với rc 2. `t36` báo đúng nguyên nhân quá hạn 2026-12-31.

Phép đo chứng minh bán kính đột biến bỏ bước thay ngày thay đổi theo lịch. Lý do không đưa đột biến ấy vào bảng thường trực đã có đủ đối chứng.

**Đề xuất:** Giữ nguyên A3 của r2. Không cần sửa thêm để đóng `f1`.

## 3. Bảng lớp

| `class_slug` | Biểu hiện nguồn | Mức còn mở cao nhất | Cách vá chung | Phép kiểm đóng lớp | Trạng thái |
|---|---|---|---|---|---|
| `a3-thieu-doi-chung-ban-kinh` | `f1`, lượt 1, SHA `389c3e1db2be6fe85c7696e8aaadd147e77441b5` | Không | Đo cùng đột biến ở cả hai phía của hạn | Bốn tiến trình, mỗi tiến trình 61 ca, đúng tập giết và bỏ qua, không tín dụng giả | Đóng |

- Lớp đã đóng: **1/1**.
- Biểu hiện đã đóng: **1/1**.
- Tỷ lệ đóng lớp: **100%**.
- Finding mới: **0**.

Không phát hiện biểu hiện khác cùng cơ chế khi đối chiếu mục tiêu, M1, M2, A1–A4 và phần giải thích giới hạn phép đo. Không chạm điều kiện dừng do lớp lặp của ADR-0069.

## 4. Đã kiểm mà không thấy lỗi

### 4.1. M2 mục 2 thi công được

Tại `ops/bash_nen.py:2815`, nguồn có đúng một dòng gán phù hợp. Tôi dựng thử bằng `re.subn` với mẫu neo trọn dòng ở cột 0 và kiểm số lần thay trước khi thay hai bảng.

Mẫu thử:

```python
r'(?m)^_NGAY_GO = "[0-9]{4}-[0-9]{2}-[0-9]{2}"$'
```

| Phản chứng | Kết quả tự đo |
|---|---|
| Nguồn M1 bình thường | Nạp được `_NGAY_GO = "9999-12-30"` |
| Xoá dòng gán | `ValueError(0)` |
| Hai dòng gán phù hợp | `ValueError(2)` |
| Ba dòng gán phù hợp | `ValueError(3)` |
| Thêm dòng chú thích và phép gán thụt đầu dòng | Chỉ thay dòng thật ở cột 0 |

Trình đo kết thúc rc 0. Tôi cũng xác nhận `CHUA_CHUYEN` và `ANH_CHUP_DONG_CUNG` của bản sao vẫn nhận đúng dữ liệu giả.

Không có mâu thuẫn với `_thay_bang_trong_nguon`, `_cay_quet`, `_quet` hoặc các chốt hiện hữu của `t49`.

Ngày giả `9999-12-30` cho phép cộng thêm một ngày. Hai khẳng định biên cũ của `t49` tiếp tục chạy được.

### 4.2. M1 và A1

Tôi chạy `quet` trên bản sao kho đã dựng M1 và M2, với hai tệp thay đổi được đưa vào Git index của bản sao.

| `hom_nay` | rc của `quet` | `ratchet_qua_han` | `lech_so_loi_goi` | `muc_ratchet_da_sach` |
|---|---:|---|---|---|
| 2027-03-31 | 0 | `[]` | `{}` | `[]` |
| 2027-04-01 | 2 | Đúng bốn mục | `{}` | `[]` |

Bốn mục quá hạn khớp chính xác:

- `.claude/dev/launcher_test.py`
- `.claude/hooks/session_start.py`
- `.claude/hooks/subagent_ghi_detect_test.py`
- `scripts/tl_selftest.py`

Luật so sánh `hom_nay > _dt.date.fromisoformat(_NGAY_GO)` vẫn nguyên vẹn. Cổng thật tiếp tục đỏ sau hạn mới.

### 4.3. A4 và các đột biến đích `t49`

| Đột biến | Kết quả tự đo |
|---|---|
| `bn_ngay_go_chi_la_chu` | Đủ 61 ca, 59 qua, chỉ `t49` giết ở chốt quá hạn một ngày, `t63` bỏ qua |
| `bn_hien_thi_khong_don_anh` | `t49` giết ở (2d), `t63` bỏ qua |
| `bn_loi_ra_duong_tho` | `t49` giết ở (2b), `t63` bỏ qua |
| `bn_json_khong_ascii` | `t49` giết ở (2), `t63` bỏ qua |

Ba dòng cuối chỉ đo cặp `t49` và `t63`. Chưa đo bán kính toàn bộ 61 ca của ba đột biến này.

### 4.4. Tính nhất quán của r2

Không phát hiện mâu thuẫn hoặc thiếu sót cần mở finding.

- A3 xác định rõ khoảng thời gian áp dụng bảng mong đợi, từ 2027-01-01 tới hết 2027-03-31.
- A1 kiểm biên của cổng thật độc lập với ngày giả.
- A2 vẫn đòi chạy trọn lệnh và rc 0.
- A4 giữ nghĩa vụ kiểm đột biến hiện hữu.
- M2 không mở thêm CLI hoặc biến môi trường để vô hiệu hoá hạn thật.
- `main()` vẫn gọi `_cong_tren_cay_that(GOC)` tại `ops/cong_cu_test.py:9503`.

Bản thử tối thiểu thêm 9 dòng, xoá 1 dòng trên hai tệp. Quy mô nằm trong cả trần cũ và trần mới của `sensitive`.

OID ADR-0053 khớp lịch sử first-parent của `origin/master` cục bộ. Tôi không fetch mới theo chỉ thị offline.

## 5. Lệnh và bằng chứng kiểm tra

Các phép dựng và chạy mã thử được thực hiện trong `/tmp/tmp.N6GMTkQ0ud/`, ngoài checkout review.

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check HEAD^ HEAD` | 0 | `passed` |
| `git diff --check 5e15b3d HEAD` | 0 | `passed` |
| `git diff --cached --check` trên bản thử | 0 | `passed` |
| `python3.12 ../anchor.py` | 0 | `passed`, đủ năm phản chứng |
| `timeout 110 python3.12 ../check.py` trên bốn biến thể | 0 mỗi lượt | `passed`, khớp A3 |
| `timeout 110 python3.12 ../check.py mutant` | 0 | `passed`, đúng một ca giết thật |
| `quet(..., hom_nay=...)` tại hai biên A1 | 0 trình đo | `passed`, rc nghiệp vụ 0 và 2 |
| `python3.12 .claude/dev/packet_loop.py doctrine-scan` | 0 | `passed`, 21 tệp, 0 vi phạm |
| `loi_ruff_ci()` | 0 | `passed`, 3 kiểm tra, không lỗi |
| `python -m ruff check --no-cache --select F ops/bash_nen.py ops/cong_cu_test.py --statistics` | 1 mỗi cây | `failed` tuyệt đối, nền và bản thử cùng 1 F401, 1 F841, delta 0 |
| `packet_loop.py kiem-verdict --truoc …/dac_ta-1.json …/dac_ta-2.json` | 0 | `passed`, verdict hợp lệ |

Ruff phiên bản `0.17.8`.

Bản ghi `verdict_lop.v1` đã kiểm hợp lệ trong scratch:

`/tmp/tmp.N6GMTkQ0ud/base/ops/specs/wp2242/review/verdict_lop/dac_ta-2.json`

SHA-256: `0ba716fc6a5ea3f97e58abac165ca8e4e3743e1826cadd9b3a11363a1f1efe23`

## 6. Không chạy được và giới hạn

- **`failed`** — Bare Ruff còn hai lỗi nền, delta bằng 0.
- **`skipped`** — Không có ca bị bỏ qua trên hai bản A3 giữ M2. `t63` bỏ qua có chủ đích ở các đối chứng âm đã ghi.
- **`not_run`** — A2 trọn lệnh. Đã tự đo 61/61 và hai biên cổng thật riêng biệt, chưa xác nhận rc cuối của toàn chương trình.
- **`not_run`** — Tám mảnh CI, full mutant audit, selftest trọn bộ và Windows thực.
- **`not_measured`** — Trạng thái GitHub hiện hành, authority trực tuyến, lease/generation thi công, model và effort thực phục vụ.

Các giới hạn trên chưa cho phép kết luận nghiệm thu bản thi công hoặc đủ điều kiện merge. Chúng không để lại phần chưa đo nào của lớp `f1` trong lượt review đặc tả này.

## 7. Phân loại Windows theo ADR-0060 M3

**Diff đặc tả tại SHA đang review**

1. Không thuộc làn lưu trữ M8.
2. Không chạm đường dẫn bắt buộc, không thêm dòng mã kích hoạt và không khai `windows: required`.
3. Toàn bộ diff nằm trong `ops/specs/**`, gồm Markdown và bản ghi review thụ động, không có phần mở rộng mã bị loại trừ.

Dừng tại bước 3. **`windows: not_required`**.

Đối với bản thử M1 + M2, bước 1–3 không khớp. Tại bước 4, tôi chốt `not_required` cho đúng bản thử đã đo vì delta chỉ gồm hằng ngày, xử lý chuỗi nguồn và so sánh giá trị độc lập nền tảng. Bản thi công thực tế phải được phân loại lại trên exact SHA của nó.

## Kết luận

Đặc tả r2 đã khắc phục đầy đủ P2 của lượt trước. Bảng A3 đúng với hành vi mã. Yêu cầu duy nhất của mỏ neo M2 thi công được và tương thích với các ca hiện hữu.

**0 P0, 0 P1, 0 P2, 0 P3 mở.** Đủ ngưỡng approve đặc tả theo ADR-0060 M1.

KET_LUAN: approve
