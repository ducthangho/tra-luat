# Review đặc tả wp2242 r1 — lượt 1

**Đề nghị sửa đặc tả trước khi đóng băng.** Chẩn đoán đúng, phương án M1 và M2 hoạt động trên bản sao thử nghiệm. Còn một finding P2 về phạm vi chứng minh của A3.

| Mức | Số finding mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 1 |
| P3 | 0 |

## 1. Neo review

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `389c3e1db2be6fe85c7696e8aaadd147e77441b5` |
| Tree | `d73fd13d8eb38b9fc1ea2bdb18da2671b0cdf6d1` |
| Mốc soạn | `5e15b3dfee25639cad6f24bd95244453ed10f644` |
| Đặc tả | `ops/specs/wp2242-r1.md` |
| SHA-256 | `0e43f600e2eada73d6ff1a7e246f3787e35a42b53d8a908ca0c0105767e13781` |
| Review Class | `sensitive`, khớp classifier |
| Provider | `openai_codex` |
| Surface / transport | `codex_cli` / `machine` |
| Run | `59ff3f08` |
| Model/effort phục vụ | `KHONG_DO_DUOC` |
| Sandbox | `workspace-write`, reviewer giữ checkout chỉ đọc |
| Môi trường | Linux, Python 3.12.3, Git 2.43.0, UTC 2027-01-01 |

Băm blob Git và bản làm việc khớp chỉ thị. HEAD, tree, index, diff và snapshot tệp ignored không đổi giữa hai lần kiểm. Diff được giao chỉ thêm 100 dòng đặc tả.

Mọi thử nghiệm sửa mã nằm trong bản sao ngoài kho tại `/tmp/tmp.pGgjTb7dbA`. Không ghi checkout review, không push, không gọi GitHub.

## 2. Bảng lớp

| `class_slug` | Finding | Mức mở | Nguồn | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `a3-thieu-doi-chung-ban-kinh` | `f1` | P2 | `dac_ta` lượt 1, `389c3e1` | Bổ sung đối chứng hai phía của hạn và tập kết quả mong đợi | Đo cùng đột biến bỏ thay ngày trên cả hai hạn, kiểm đầy đủ tập ca chết và bỏ qua |

**Một lớp, một biểu hiện.** Lượt đầu, chưa có finding cũ cần đối chiếu.

## 3. Finding

### f1 — P2 — A3 chưa chứng minh sự thay đổi bán kính mà đặc tả khai

- **class_slug:** `a3-thieu-doi-chung-ban-kinh`
- **Vị trí:** `ops/specs/wp2242-r1.md:76–83`.
- **Phạm vi đã quét:** A1–A4, lý do loại đột biến khỏi bảng, các đường gọi helper, `t26`, `t36`, `t49`, `t63`, bộ phân hạng và bộ đo bán kính.

A3 hiện yêu cầu hai phép đo khác nhau:

1. Hạn cũ, giữ nguyên M2, đạt 61/61.
2. Hạn mới, bỏ bước thay ngày, `t49` đỏ ở chốt mới.

Dòng 83 lại khai A3 đo được việc bán kính của **cùng một đột biến** thay đổi theo lịch. Hai phép đo trên chưa xác lập điều đó. Đặc biệt, thiếu trường hợp hạn cũ kết hợp với việc bỏ bước thay ngày.

**Bằng chứng tự đo**

Tôi dựng các biến thể trên bản sao, chạy toàn bộ 61 ca qua `_chay_1_ca`, giữ nguyên cơ chế phân loại của kho.

| Hạn của kho | Bước thay ngày | Qua | `giet_that` | `bo_qua` |
|---|---|---:|---|---|
| 2026-12-31 | Có | 61 | Không | Không |
| 2027-03-31 | Có | 61 | Không | Không |
| 2027-03-31 | Bỏ | 59 | `t49` | `t63` |
| 2026-12-31 | Bỏ | 57 | `t26`, `t36`, `t49` | `t63` |

Các lượt đo riêng hoàn thành rc 0 của trình đo. Trạng thái từng ca được ghi riêng trong bảng.

`t49` chết đúng chốt mới. `t63` nhận `BoQuaMoiTruong` do đối chứng `t49` đỏ, đúng cơ chế tại `ops/cong_cu_test.py:6529–6534`. Không tính `t63` vào tập ca giết đột biến.

Như vậy, **lý do không thêm đột biến vào bảng đứng vững về hành vi**, nhưng nghiệm thu hiện tại chưa buộc người thi công chứng minh đủ lý do ấy.

Còn một điểm cần phân biệt khi đo. Tôi thử thêm đột biến tạm qua `TEP_TEST` để bỏ bước thay ngày. Cả bốn ca `t26`, `t36`, `t49`, `t63` vẫn qua vì helper đã được nạp trong tiến trình hiện tại. Phép đo phải chạy lại mã đã sửa trong tiến trình mới.

**Đề xuất sửa A3**

Giữ phép đo 61/61 với hạn cũ. Bổ sung hai phép đo trên bản sao độc lập, mỗi bản chạy bằng tiến trình mới, cùng bỏ bước thay ngày nhưng giữ chốt mới của `t49`.

- Hạn chưa qua, tập `giet_that` đúng `{t49}`.
- Hạn đã qua, tập `giet_that` đúng `{t26, t36, t49}`.
- Cả hai trường hợp đều yêu cầu `t49` chết đúng chốt mới, `t63` thuộc `bo_qua`, không có `tin_dung_gia`.

Nếu chỉ muốn giữ hai phép đo A3 hiện tại thì thu hẹp lời khai ở dòng 83 cho đúng phạm vi thực sự được đo.

## 4. Đã kiểm mà không thấy lỗi

### Chẩn đoán nguyên nhân

Quét các tham chiếu `_NGAY_GO`, `ratchet_qua_han`, `bash_nen`, `quet` trong `ops/` và `.claude/dev/`, kết hợp chạy nền 61 ca.

Kết quả nền **59/61**, đúng hai ca đỏ `t26` và `t36`. Không phát hiện thêm ca đỏ trực tiếp vì hạn này.

| Cây | `hom_nay` | rc của `quet` | Kết quả |
|---|---|---:|---|
| Nền | 2026-12-31 | 0 | `DAT` |
| Nền | 2027-01-01 | 2 | `DO`, bốn mục quá hạn |
| M1 + M2 | 2027-03-31 | 0 | `DAT` |
| M1 + M2 | 2027-04-01 | 2 | `DO`, bốn mục quá hạn |

Cả bốn phép đo đều có `lech_so_loi_goi={}` và `muc_ratchet_da_sach=[]`.

Bốn mục quá hạn khớp chính xác:

- `.claude/dev/launcher_test.py`
- `.claude/hooks/session_start.py`
- `.claude/hooks/subagent_ghi_detect_test.py`
- `scripts/tl_selftest.py`

### M2 và độ mạnh của cổng

Không thấy M2 làm yếu cổng thật hoặc các ca đang đo.

- `main()` vẫn gọi `_cong_tren_cay_that(GOC)` với bộ quét thật.
- M2 chỉ đổi ngày trong bản sao phục vụ fixture.
- `9999-12-30` cộng một ngày vẫn biểu diễn được.
- Hai chốt biên ngày cũ của `t49` tiếp tục hoạt động.
- Không cần thêm đường tiêm ngày qua CLI hay biến môi trường.

Tôi thử triển khai bằng `re.subn` neo trọn dòng và yêu cầu số lần thay bằng một.

| Phản chứng | Kết quả |
|---|---|
| Mất dòng gán | `ValueError(0)` |
| Hai dòng gán giống mẫu | `ValueError(2)` |
| Thêm dòng chú thích chứa phép gán | Thay đúng dòng thật |
| Đưa mẫu vào docstring và đổi định dạng phép gán thật | Regex khớp nhầm, giá trị thực vẫn là ngày kho |

Trường hợp cuối cho thấy neo văn bản có giới hạn. Chốt mới của `t49` phát hiện giá trị thực sai. Tôi không mở finding riêng vì nguồn tại SHA được giao có đúng một phép gán phù hợp và đặc tả đã yêu cầu kiểm giá trị sau khi nạp bản sao.

Ghi nhận cho thi công là nên kiểm tính duy nhất của mỏ neo và bảo đảm đó là phép gán thật.

### A4 và các đột biến đích `t49`

| Đột biến | Kết quả tự đo |
|---|---|
| `bn_ngay_go_chi_la_chu` | Đo đủ 61 ca, chỉ `t49` giết, `t63` bỏ qua |
| `bn_hien_thi_khong_don_anh` | `t49` giết ở (2d), `t63` bỏ qua |
| `bn_loi_ra_duong_tho` | `t49` giết ở (2b), `t63` bỏ qua |
| `bn_json_khong_ascii` | `t49` giết ở (2), `t63` bỏ qua |

Ba dòng cuối chỉ đo cặp `t49`/`t63`. Không suy rộng thành bán kính toàn bộ 61 ca.

### Đánh giá nghiệm thu

| Tiêu chí | Đánh giá |
|---|---|
| A1 | Đủ rõ, chạy được, đã xác nhận hai biên |
| A2 | Đo được, đã xác nhận phần 61/61 và cổng thật, chưa xác nhận rc cuối |
| A3 | Chạy được nhưng thiếu đối chứng theo `f1` |
| A4 | Đã xác nhận đột biến chính, phần còn lại giao CI phù hợp phạm vi |

## 5. Lệnh và bằng chứng kiểm tra

| Lệnh/phép đo | rc | Trạng thái |
|---|---:|---|
| `git diff --check HEAD^ HEAD` | 0 | `passed` |
| `git diff --cached --check` trên bản sao M1 + M2 | 0 | `passed` |
| `python3.12 .claude/dev/packet_loop.py doctrine-scan` | 0 | `passed`, 21 tệp, 0 vi phạm |
| `loi_ruff_ci()` | 0 | `passed`, 3 kiểm tra, không lỗi |
| `python -m ruff check --no-cache --select F ops/bash_nen.py ops/cong_cu_test.py --statistics` | 1 | `failed` tuyệt đối, nền và bản thử cùng 1 F401, 1 F841, delta 0 |
| `python3.12 ../check.py all` trên các biến thể | 0 | `passed` theo các tập kết quả đã nêu |
| `_do_ban_kinh("bn_ngay_go_chi_la_chu")` | 0 | `passed`, đúng một ca giết thật |
| `CONG_CU_TEST_BAN_KINH=manh timeout 115 python3.12 -u ops/cong_cu_test.py` | 124 | `not_run` phần cuối |
| `packet_loop.py kiem-verdict` trên JSON ngoài kho | 0 | `passed` |

Ruff phiên bản 0.17.8. Bản thử tối thiểu thêm 10 dòng, xoá 1 dòng trên hai tệp, nằm trong cả trần cũ lẫn trần mới. OID ADR-0053 khớp lịch sử first-parent của `origin/master` cục bộ. Không fetch mới theo phạm vi offline.

Bản ghi `verdict_lop.v1` hợp lệ nằm tại `/tmp/tmp.pGgjTb7dbA/ops/specs/wp2242/review/verdict_lop/dac_ta-1.json`.

## 6. Không chạy được và giới hạn

- **`skipped`** — Lượt đầu `t47` bị bỏ qua do cấu hình ký commit của môi trường làm Git fixture thất bại rc 128. Chạy lại với cấu hình Git cô lập trong scratch thì `t47` đạt và đủ 61 ca.
- **`not_run`** — A2 trọn lệnh vượt giới hạn 115 giây. Đã nhận bằng chứng dương `61/61`, bỏ qua 0, tiền kiểm bỏ qua 0 và cổng cây thật `ĐẠT`, nguồn Git `blob-index`. Chưa có rc 0 cuối lệnh.
- **`not_run`** — Tám mảnh CI, full mutant audit, selftest trọn bộ và Windows thực.
- **`not_measured`** — GitHub run `53074988313`, authority trực tuyến, generation/lease thi công và model/effort thực phục vụ. Đây là review đặc tả trước cấp lease.

## 7. Phân loại Windows theo ADR-0060 M3

**Diff đặc tả đang review**

1. Không thuộc làn lưu trữ M8.
2. Không chạm đường dẫn bắt buộc, dòng mã kích hoạt hay khai `windows: required`.
3. Toàn bộ diff là `ops/specs/wp2242-r1.md`.

Dừng tại bước 3. **`windows: not_required`**.

Đối với bản thử M1 + M2, hai tệp Python không thuộc đường dẫn bắt buộc và các dòng thêm không chứa từ khoá M3 bước 2. Bước 3 không khớp. Tại bước 4, tôi chốt `not_required` cho đúng bản thử này vì thay đổi chỉ gồm hằng ngày, xử lý chuỗi nguồn và phép so sánh ngày độc lập nền tảng. Diff thi công thực tế phải được phân loại lại trên SHA của nó.

## Kết luận

M1 và M2 giải quyết đúng nguyên nhân. Không cần mở rộng write set hoặc thêm đột biến thường trực. Cần sửa phạm vi chứng minh của A3 trước khi đóng băng đặc tả.

Còn **1 P2 mở**, chưa đạt ngưỡng approve theo ADR-0060 M1.

KET_LUAN: changes_requested
