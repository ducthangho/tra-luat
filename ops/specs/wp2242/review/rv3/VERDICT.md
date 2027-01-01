# Review đặc tả wp2242 r3 — lượt 3

**Đề nghị approve đặc tả.** Nguyên nhân của cả ba lỗi được xác nhận độc lập. M1–M5 khả thi. Finding P2 của lượt đầu đã đóng. Còn một P3 về thời điểm chuyển năm trong M3 và một lưu ý thi công về Ruff.

| Mức | Finding mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 0 |
| P3 | 1 |

## 1. Neo review

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `ab2c6a0eec16dd9e5f827d2e7ee6914a8ac474cb` |
| Tree | `7bc5005c510abb4617fcdb882e0707698dccbe64` |
| Mốc soạn | `5e15b3dfee25639cad6f24bd95244453ed10f644` |
| Đặc tả | `ops/specs/wp2242-r3.md` |
| SHA-256 | `f55ec56eb5c0dcb601e994d7b7882c66718f78366c50d693ca3d5076d48661da` |
| Revision | 3 |
| Review Class | `sensitive`, khớp classifier |
| Provider | `openai_codex` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Model family | `openai` |
| Model/effort thực phục vụ | `KHONG_DO_DUOC` độc lập |
| Môi trường | Linux, Python 3.13.18, UTC 2027-01-01 |

Băm blob Git và bản làm việc khớp chỉ thị. Năm tệp write set giống mốc soạn, `git diff --exit-code` trả 0. Đã đối chiếu diff r2 → r3 và lịch sử verdict.

Mọi phép thử thay đổi tệp được thực hiện trong bản sao ngoài checkout tại `/tmp/tmp.wmkbZhebMR/`, với `core.abbrev=7` và `PYTHONDONTWRITEBYTECODE=1`.

Checkout review giữ nguyên HEAD, tree và trạng thái sạch. Không commit, push hoặc gọi GitHub.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

### f1 — `a3-thieu-doi-chung-ban-kinh` — P2 — ĐÃ VÁ THẬT

Nguồn là lượt 1, SHA `389c3e1db2be6fe85c7696e8aaadd147e77441b5`.

R3 giữ nguyên M1, M2 và A1–A4 của r2. A3 vẫn yêu cầu bốn biến thể, cùng một đột biến bỏ bước thay ngày, tập ca chết và bỏ qua xác định trước.

Tôi dựng bốn bản sao độc lập, chạy `_chay_1_ca` trên cả bốn ca trực tiếp liên quan.

| Hạn kho | Thay ngày | Qua trong 4 ca | `giet_that` | `bo_qua` |
|---|---|---:|---|---|
| 2026-12-31 | Có | 4 | ∅ | ∅ |
| 2027-03-31 | Có | 4 | ∅ | ∅ |
| 2027-03-31 | Bỏ | 2 | `t49` | `t63` |
| 2026-12-31 | Bỏ | 0 | `t26`, `t36`, `t49` | `t63` |

Bốn trình đo đều rc 0. `t49` chết đúng chốt kiểm ngày giả. `t63` bỏ qua vì đối chứng `t49` đỏ. Không có tín dụng giả trong phạm vi đo.

Đã xác nhận độc lập sự thay đổi bán kính từng thiếu đối chứng. Lượt này không chạy lại toàn bộ 61 ca trên từng biến thể.

## 3. Bảng lớp

| `class_slug` | Finding | Mức mở cao nhất | Nguồn | Cách vá chung | Phép kiểm đóng lớp | Trạng thái |
|---|---|---|---|---|---|---|
| `a3-thieu-doi-chung-ban-kinh` | f1 | — | Lượt 1, `389c3e1` | Đối chứng cùng đột biến ở hai phía hạn | Bốn biến thể A3 | Đóng |
| `m3-doc-nam-khac-thoi-diem` | f2 | P3 | Lượt 3, `ab2c6a0` | Đồng nhất năm giữa fixture và phép đánh giá | Mô phỏng chuyển năm trong từng ca | Mở |

- Lớp cũ đóng được **1/1**.
- Biểu hiện cũ đóng được **1/1**.
- Tổng cộng hai lớp, hai finding, một lớp còn mở.
- Không có lớp tái xuất hiện thành finding ở ba lượt review.

## 4. Finding mới

### f2 — P3 — M3 còn một cửa sổ đỏ giả khi chuyển năm

**`class_slug`:** `m3-doc-nam-khac-thoi-diem`

**Vị trí:** `ops/specs/wp2242-r3.md:106–112`, đối chiếu `scripts/tl_core/resolve.py:330` và `scripts/tl_selftest.py:1215–1225,1526–1535`.

M3 đọc năm khi dựng dữ liệu giả. `_source_map_one` tiếp tục đọc đồng hồ riêng để tính ngưỡng. Nếu tiến trình đi qua giao thừa giữa hai lần đọc, luật giả Y−1 vừa trở thành luật đủ cũ theo ngưỡng mới.

**Bằng chứng tự đo**

Tôi chạy trực tiếp mã dựng fixture và biểu thức khẳng định của hai ca trong bản thử, điều khiển hai lần đọc năm riêng biệt.

| Năm dựng fixture | Năm tính ngưỡng | r11 | r16 — web/clean |
|---|---|---|---|
| 2027 | 2027 | `OK`, đạt | 1/1, đạt |
| 2027 | 2028 | `REVIEW`, đỏ | 2/0, đỏ |
| 2028 | 2028 | `OK`, đạt | 1/1, đạt |
| 2030 | 2030 | `OK`, đạt | 1/1, đạt |

Trình đo rc 0. Ở đối chứng chuyển năm, r11 sinh thêm `NO_VERIFIED_VBHN_IN_CORPUS` và `QT5_WEB_REQUIRED`.

Tôi cũng thử ghim năm trong phạm vi lời gọi bằng `unittest.mock.patch`, sau đó kiểm đồng hồ được khôi phục. Cả hai ca đạt lại ở đối chứng 2027 → 2028, trình đo rc 0.

Đã quét các điểm đọc năm và ngày trong `resolve.py`, `lookup_ops.py` cùng các fixture động r17, r18, r27, r28, r273. Cùng kiểu đọc đồng hồ nhiều lần đã tồn tại ở một số ca cũ.

**Phân mức:** P3 vì cửa sổ xảy ra rất nhỏ, chỉ ảnh hưởng tính ổn định của test, không làm sai mã nghiệp vụ và không khiến cả năm 2028 đỏ.

**Đề xuất:** Khi xử lý lớp này, dùng chung một mốc năm cho dữ liệu và phép đánh giá trong phạm vi từng ca, giữ nguyên các khẳng định. Nếu giữ nguyên giới hạn M3 chỉ đổi dữ liệu giả, ghi nhận và xử lý P3 theo cơ chế miễn hiện hành. Tôi không tự miễn finding.

## 5. Đã kiểm mà không thấy lỗi

### 5.1. Nguyên nhân chung của ba ca đỏ

Đúng. `_vbhn_gate_cutoff = time.localtime().tm_year - 2` khiến năm 2025 đi vào ngưỡng từ năm 2027.

Kết quả gọi trực tiếp `_source_map_one` và `_review_queue_report` với các fixture gốc và fixture M3:

| Cây | Năm | r11 | r16 — web/clean |
|---|---:|---|---|
| Nền | 2026 | `OK` | 1/1 |
| Nền | 2027 | `REVIEW` | 2/0 |
| Nền | 2028 | `REVIEW` | 2/0 |
| Nền | 2030 | `REVIEW` | 2/0 |
| M3 | 2026 | `OK` | 1/1 |
| M3 | 2027 | `OK` | 1/1 |
| M3 | 2028 | `OK` | 1/1 |
| M3 | 2030 | `OK` | 1/1 |

Ở r11, cờ `OMNIBUS_AMENDS_OTHER` vẫn xuất hiện cả trước và sau thay đổi. M3 giữ nguyên các kiểm tra loại trừ cảnh báo sai.

Ở r16, BLHS vẫn thuộc nhóm ưu tiên web lượt hai, luật mới vẫn thuộc nhóm sạch, kiểm tra dòng thiếu số hiệu và loại VBHN vẫn giữ nguyên.

**M3 không làm yếu ý định hai ca.**

### 5.2. M4 và tính ổn định của golden

Tự chạy `python scripts/tl.py golden-test --json` và các biến thể dịch thời gian.

| Cây | Đồng hồ | rc | Kết quả |
|---|---|---:|---|
| Nền | 2027 thực | 2 | 19/20 |
| Bản thử | 2027 thực | 0 | 20/20 |
| Bản thử | `faketime -f +365d` | 0 | 20/20 |
| Bản thử | `faketime -f +1100d` | 0 | 20/20 |

Ca đỏ duy nhất trên nền là `hygiene_ops_plan_fixture_config`.

Tôi đọc fixture do `_golden_ensure_fixtures` sinh và gọi trực tiếp `_review_queue_report` trên manifest fixture.

| Năm | `web_round2` | `review_other` |
|---|---|---|
| 2026 | `45-2019-QH14` | `114-2025-QH15` |
| 2027 | `45-2019-QH14`, `114-2025-QH15` | ∅ |
| 2028 | Như 2027 | ∅ |
| 2030 | Như 2027 | ∅ |

Dòng gây thay đổi là `gd_no_sohieu`. Trường `so_hieu` trống nhưng tên `114_2025_QH15_658530` cho phép suy ra số hiệu.

Hai luật thực sự được quét đều đã nằm trong ngưỡng. Các dòng mang năm 2026 trong fixture không tạo thêm luật thuộc hàng đợi này.

`golden-test --write --json` trả rc 0 và không tạo thêm diff so với ảnh của bản thử. Diff đúng ba thay đổi M4 quy định. `determinism-audit --strict --json` trả rc 0, `ok=true`.

**Lập luận M4 đứng vững đối với cơ chế đang xét.** Không phát hiện ca golden nào đỏ khi sang 2028.

### 5.3. M5 và ngoại lệ protocol §9

Tôi kiểm tra hai trạng thái manifest.

| Trạng thái | `release-verify --strict` | Bằng chứng |
|---|---:|---|
| Đã đổi selftest và golden, giữ manifest cũ | 2 | Sai đúng hai tệp |
| Đã áp M5 | 0 | `ok=true`, 190/190 |
| Manifest tạm sinh ngoài kho | 0 | Trùng byte với manifest M5 |

Manifest tái sinh độc lập bằng `release-manifest` trùng byte với bản thử, `cmp` trả 0.

**Cần tái sinh manifest trước khi thay đổi vào `master`.** Có thể giữ đúng phân vai §9 bằng cách triển khai theo đường sau:

1. Worker thực hiện M1–M4 và kiểm manifest tạm.
2. Phiên land tích hợp thay đổi và sinh manifest trên ứng viên tích hợp.
3. Review và kiểm gate trên exact SHA cuối cùng có manifest mới.
4. Merge ứng viên đó theo quyền đã cấp.

Đường này tránh khoảng thời gian `master` chứa manifest cũ.

Nếu chọn đường một PR của r3, ngoại lệ đã giới hạn tương đối rõ theo packet, tệp, lệnh sinh và phạm vi thay đổi. A7 còn kiểm riêng hai mục và các tổng dẫn xuất. Chủ kho cần thực sự chấp thuận ngoại lệ khi duyệt băm. Verdict này không cấp quyền đó.

Nếu `master` đổi manifest hoặc thành phần gói trước merge, phải đo lại trên nền mới. Trường hợp số tệp không còn 190 sẽ cần xử lý lại điều kiện A7 theo protocol.

### 5.4. M1, M2 và các bước CI

Đo `quet` trên bản sao có đủ thay đổi thử nghiệm, đã đưa năm tệp vào index của bản sao.

| `hom_nay` | rc | `ratchet_qua_han` |
|---|---:|---|
| 2027-03-31 | 0 | Rỗng |
| 2027-04-01 | 2 | Đúng bốn mục |

Bốn mục khớp:

- `.claude/dev/launcher_test.py`
- `.claude/hooks/session_start.py`
- `.claude/hooks/subagent_ghi_detect_test.py`
- `scripts/tl_selftest.py`

Việc G5 đỏ lại từ 2027-04-01 là chủ ý của M1.

Sau khi đối chiếu job `gate`, không phát hiện thêm bước có nguyên nhân đỏ theo lịch trong khoảng gia hạn trên phạm vi đã kiểm. Chưa đủ bằng chứng để khẳng định toàn bộ CI xanh hoặc mọi selftest đều an toàn khi sang 2028.

### 5.5. Kích thước và lịch sử revision

- Bản dựng thử tối thiểu có năm tệp, 35 dòng thêm, 17 dòng xoá.
- OID ADR-0053 có tệp ADR, parent thứ nhất chưa có tệp, OID thuộc first-parent của `origin/master` cục bộ.
- Kho không shallow. Không fetch mới vì chỉ thị offline.
- R3 là revision thứ ba đã review. Theo ADR-0069 Q3, nếu cần revision tiếp theo thì chỉ còn đường thu hẹp theo điều kiện của ADR hoặc tách packet.

## 6. Ghi nhận thi công

### Ruff của bản thử chưa đạt delta 0

Đây là vấn đề của bản thử `thu3.patch`. Đặc tả vẫn có cách thi công đạt yêu cầu.

`ruff check --no-cache --select F scripts/tl_selftest.py --statistics`, Ruff 0.16.9:

| Cây | F821 | F401 | Tổng | rc |
|---|---:|---:|---:|---:|
| Nền | 4391 | 1 | 4392 | 1 |
| Bản thử M3 | 4393 | 1 | 4394 | 1 |
| Dùng import cục bộ có alias | 4391 | 1 | 4392 | 1 |

Hai lỗi tăng thêm là tên `time` tại dòng 1216 và 1528 của bản thử. Runtime nhận tên qua `bind`, còn Ruff không suy ra được.

Dùng `import time as _t2242` cục bộ rồi gọi `_t2242.localtime()` theo khuôn r17 giải quyết được chênh lệch. Tôi đã đo delta trở về 0. Không cần đổi biểu thức khẳng định hay mở rộng write set.

Executor cần tái sinh manifest sau khi điều chỉnh này.

## 7. Bằng chứng và phần không chạy được

| Lệnh hoặc phép đo | rc | Trạng thái |
|---|---:|---|
| `git diff --check 5e15b3d HEAD` | 0 | `passed` |
| `git diff --cached --check` trên bản thử | 0 | `passed` |
| `_tinh_lop_tu_write_set` | 0 | `passed`, sensitive |
| Bốn trình đo A3 nhắm đích | 0 mỗi lượt | `passed` |
| Trình đo trực tiếp r11, r16 | 0 | `passed`, tái hiện cả đối chứng âm |
| Golden nền | 2 | `failed`, đúng một ca |
| Golden bản thử, ba mốc thời gian | 0 mỗi lượt | `passed` |
| Golden ghi lại | 0 | `passed` |
| Determinism audit strict | 0 | `passed` |
| Release verify manifest cũ | 2 | `failed`, đúng hai mục |
| Release verify M5 | 0 | `passed`, 190/190 |
| Sinh và đối chiếu manifest tạm | 0 | `passed` |
| Ruff bản thử nguyên trạng | 1 | `failed`, delta +2 F821 |
| Ruff phương án alias | 1 | `failed` tuyệt đối, delta 0 |

**`skipped`**

- `t63` ở hai đối chứng âm A3, đúng nguyên nhân dự kiến.

**`not_run`**

- A2 trọn lệnh và A3 đủ 61 ca trên từng biến thể.
- A4 toàn bộ phép đo đột biến.
- Selftest trọn bộ ở đồng hồ thật và dịch ba năm, do giới hạn hai phút mỗi phép kiểm.
- Toàn bộ job CI, tám mảnh và job gom, full mutant audit.
- Windows thực, kiểm parity gói và toàn bộ gate hậu merge.

**`not_measured`**

- GitHub facts hiện hành, authority trực tuyến, lease/generation thi công.
- Ref `origin/master` sau fetch mới.
- Ruff đúng phiên bản CI 0.17.8.
- Khả năng mọi ca selftest ngoài phạm vi đo đều xanh năm 2028.

## 8. Phân loại Windows theo ADR-0060 M3

### Diff đặc tả tại SHA được giao

1. Không thuộc làn lưu trữ M8.
2. Không chạm đường dẫn bắt buộc, không có dòng mã kích hoạt, không khai `windows: required`.
3. Diff chỉ thêm `ops/specs/wp2242-r3.md`.

Dừng tại bước 3. **`windows: not_required`**.

### Bản dựng thử M1–M5

1. Không thuộc M8.
2. Không khớp đường dẫn hoặc dòng mã kích hoạt bắt buộc.
3. Có tệp Python ngoài phạm vi miễn tài liệu.
4. Reviewer chốt **`not_required`** cho bản dựng thử đã đo. Thay đổi gồm hằng ngày, xử lý chuỗi, năm fixture và dữ liệu dẫn xuất độc lập nền tảng.

Phải phân loại lại trên exact SHA thi công thực tế.

## 9. Kết luận

R3 giải quyết đúng nguyên nhân của ba lỗi bị khuất sau G5, giữ nguyên ý định kiểm thử và có tiêu chí nghiệm thu khả thi. P2 cũ đã được xác nhận đóng.

Còn **0 P0, 0 P1, 0 P2 và 1 P3**. Đủ ngưỡng approve đặc tả theo yêu cầu lượt review này. P3 cần được đóng hoặc miễn hợp lệ trước merge. Ngoại lệ M5 vẫn cần chủ kho chấp thuận.

KET_LUAN: approve
