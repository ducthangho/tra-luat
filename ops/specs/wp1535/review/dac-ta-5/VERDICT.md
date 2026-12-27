## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu lượt `dac_ta` 4 tại `f5d76219c433208546312033b69930d5ac5e3076` với lượt 5 tại `24c4f55b2801873a5afc7f347b67053366c45c10`.

| ID | `class_slug` | Kết quả | Bằng chứng tự đo |
|---|---|---|---|
| F03 | `base-hop-le-thieu-bat-bien-phu-thuoc` | **ĐÃ VÁ THẬT** | Chạy nguyên đoạn Python điều B4 trên clone sạch của `9446129`, rc 0, kết quả khớp từng phần tử. Hai log CI nền xác nhận registry thực chạy bộ L-6 và vòng 627 đột biến đường nhanh. A3 bổ sung bằng chứng chạy trên T. |

**Kết quả review đặc tả r3 — 0 P0, 0 P1, 0 P2, 1 P3. Đủ điều kiện approve đặc tả theo ngưỡng được giao.**

### Bằng chứng đóng F03

Tôi dựng clone cục bộ riêng ngoài checkout bằng `git clone --local --no-hardlinks --no-checkout`, checkout detached đúng `9446129966eefc534a5d2bf8ffb9f84b328a0524`. Cây sạch trước và sau phép đo.

| Điều kiện | Kết quả |
|---|---|
| B1 | `git diff --name-only` trên năm đường dẫn quy định rỗng, rc 0 |
| B2 | CLI rc 1, đúng hai hồ sơ trượt, 0 miễn trừ |
| B3 | Log `160961065108.log:1956-2027` có `CI_DUONG_NHANH_CHE_DO: day_du`, `143/143`, `627/627`, `TONG: DAT` |
| B3 | Log `160961772026.log:4745-4746` có `11/11` ngay trước `CI_DANG_KY ops/kiem_ho_so_land_test.py: ĐẠT rc=0` |
| B4 | Đoạn Python tại `ops/specs/wp1535-r3.md:43-50` trả đúng kết quả yêu cầu |

Đầu ra B4 tự đo:

```text
[[], [], [True, False, False, False], ['DO1', 'DO2', 'DO3', 'DO4', 'DO5', 'DO6'], ['t142', 't55', 't56', 't58']]
```

Đo thêm bằng `python3 -B` với `runpy.run_path`, rc 0:

- `bam_gate_registry(wf)` khớp `BAM_GATE_REGISTRY`.
- Đột biến có sẵn `yml_nuot_loi_job_gate_registry` khiến `loi_vung_thiet_lap` trả một lỗi.
- Bản thử cho hai danh sách lỗi registry rỗng, có thêm `DO7` và `t1535`.
- JSON thời gian trong log registry ghi bộ L-6 chạy `day_du`, rc 0, 4,261 giây.

R3 đã tách đúng trách nhiệm của B và T. B kiểm tiền đề. A1–A3 và A6 yêu cầu chứng minh hành vi trên ứng viên. Hai biểu hiện của F03 lượt 4 đều đã được xử lý.

## Finding

### F08 · P3 · `mo-ta-pham-vi-sua-ca-lech-a6`

**Vị trí** `ops/specs/wp1535-r3.md:50-53,83-84,101-102,128`.

Dòng 53 gọi `t142`, `t55`, `t56`, `t58` là “bốn ca sẽ sửa”. A6 chỉ cho phép thay đổi nội dung ba ca đường nhanh `t56`, `t58`, `t142`, cùng `ca_b2_mien_tru_hang` của bộ L-6. Không có `t55` trong danh sách ấy.

**Bằng chứng tự đo**

Chạy `python3 -B` với `ast.parse` và so `ast.dump` từng hàm giữa nền và bản thử `8f17c1c`, rc 0.

- Bộ đường nhanh thay thân `chay_that_bo_ca_du_lieu`, `t56`, `t58`.
- `t55` giữ nguyên.
- `t142` giữ nguyên thân hàm, nhận danh sách `_KIEM_RE_GOI` mới.
- Bộ L-6 thay `ca_b2_mien_tru_hang` cùng hai hàm hỗ trợ `_chay`, `main`.

Đây là sai lệch diễn đạt. Phạm vi thi công vẫn xác định được từ mục tiêu và A6.

**Đề nghị sửa** Đổi cụm “bốn ca sẽ sửa còn đăng ký” thành “bốn ca nền cần kế thừa còn đăng ký”. Giữ nguyên phép kiểm B4 và giới hạn A6.

## Bảng lớp

Đã đối chiếu SHA-256 blob đặc tả của cả bốn lượt trước với `verdict_lop/dac_ta-{1,2,3,4}.json`. Cả bốn khớp.

| `class_slug` | ID | Nguồn | Mức mở | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|---|
| `base-hop-le-thieu-bat-bien-phu-thuoc` | F03 kế thừa | L1–L4, kiểm đóng L5 | Đóng | Kiểm trực tiếp registry, đăng ký ca, dấu dò, log B và yêu cầu evidence trên T |
| `mo-ta-pham-vi-sua-ca-lech-a6` | F08 | L5 | P3 | Đồng nhất diễn giải B4 với A6, đối chiếu danh sách ca và AST |

Các lớp F01, F02, F04, F05, F06, F07 đã đóng ở các lượt trước. Không phát hiện biểu hiện tái mở.

- Hội tụ L4 → L5 đạt **1/1 = 100%**.
- Lớp mới mở là một lớp P3, một biểu hiện.
- F03 không xuất hiện lần thứ năm theo ADR-0069 Q4.
- Đây là lượt review đặc tả đầu tiên của revision 3. Không có căn cứ kích hoạt dừng cứng do lớp lặp hoặc tỷ lệ hội tụ.

## Các hướng kiểm còn lại

### 1. Số đo và lịch sử

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 -B ops/kiem_ho_so_land.py --root .` | 1 | 108 `DAT`, 76 `BO_QUA`, 2 `TRUOT`, 0 miễn trừ, 1,641 giây |
| `python3 -B ops/land_evidence_nguon.py --root .` | 0 | 161 đạt, 25 miễn trừ, tổng 186, 0 vi phạm |
| `git log --first-parent 6927936..9446129 -- 'ops/land/*-land-evidence.yaml'` | 0 | Rỗng |
| `git rev-list --first-parent --count 6927936..9446129 -- 'ops/land/*-land-evidence.yaml'` | 0 | `0` |
| `git rev-list --first-parent --count 6927936..9446129 -- ops/land/` | 0 | `8` |

Đo thêm từ đầu ngày 04-12-2026 bằng `git log --first-parent --diff-filter=AM --since=2026-12-04T00:00:00Z`. Có ba hồ sơ được thêm trong ngày ấy, lần lượt tại `146a3c1`, `eb2a3f9`, `6927936`.

Commit cuối ghi lúc 10:54:57 UTC+7. Lời khai dòng 72 đúng với khoảng commit và mẫu tên đã ghi.

### 2. Độ phủ hai đường CI

| Trường hợp | Kết quả kiểm |
|---|---|
| PR chỉ sửa hồ sơ | `phan_loai_tu_diff` trả `duong_nhanh`. `gate-ops` gọi `kiem-re` tại `ci.yml:761-773`. |
| PR sửa mã và hồ sơ | Trả `day_du`. `gate-registry` chạy registry tại `ci.yml:1132-1141`. |
| Đổi tên vẫn khớp glob | Công cụ quét cây kết quả nên vẫn xét. Đổi tên hồ sơ miễn trừ còn khiến đường dẫn ghim cũ bị thiếu. |
| Đổi đuôi hoặc chuyển xuống thư mục con | Ngoài phạm vi L-6 của #752. `ca_b2b_pham_vi` đạt trên nền và bản thử. |
| Hồ sơ kiểu b | `ca_wp981_kieu_b` đạt trên cả hai cây. Quy tắc lấy thẩm quyền từ khối landed được giữ nguyên. |

Chưa tìm thấy đường để hồ sơ thực sự trượt L-6, đúng glob và ngoài miễn trừ, lọt qua cả hai cổng theo thiết kế r3.

Giới hạn kế thừa gồm việc chỉ nhận `landed is True`, glob không đệ quy và kiểm hình thức SHA/URL. L-6 không xác minh nội dung comment hay danh tính người duyệt trên GitHub.

### 3. Nghiệm thu A1–A6

Bản thử tham khảo có SHA `8f17c1c423f6a85f2e69a4674b81bb424e45bdc1`, tree `7a30675bfa989fe8f8941e49c5882d8fd4c1a02d`.

| Tiêu chí | Kết quả |
|---|---|
| A1 | Hợp đồng gọi một lần, mã thoát và ngoại lệ khả thi trong write set. |
| A2 | Dùng nguyên mẫu DO7 có sẵn trên bản sao tạm. Hàm đường nhanh trả đúng một lỗi L-6 rc 3 nêu `pr1614`. Validator nguồn `kiem_ho_so` trả `([], [])`. |
| A3 | `ca_wp1535_cay_that` đạt trên bản thử nguyên vẹn, đỏ đúng hồ sơ và lý do sau DO7. CLI tiêm `{}` cho rc 1 và đúng hai `TRUOT`. |
| A3b | `ca_b2_mien_tru_hang` và `ca_wp1535_dot_bien` đạt. `_b2_lo()` cho bản nguyên rc 0, cả bốn thay đổi rc 3. |
| A4 | Áp được 627/627 neo đột biến nền và 633/633 neo bản thử trong bộ nhớ, mọi ca đích có đăng ký. Chưa đo trọn vòng giết đột biến. |
| A5 | CLI bản thử rc 0, `108/110`, đúng hai dòng `MIEN_TRU`. |
| A6 | Đăng ký đường nhanh 143→144 ca, 627→633 đột biến. L-6 11→13 ca, thêm hai đột biến. Không mất ID cũ. |

**Lưu ý khi thi công A2.** `ops/ci_duong_nhanh_test.py:2578-2579` đọc `_lenh_validator` rồi thay bằng lệnh ghi cứng. Bản thử vẫn làm vậy ở dòng 2611–2612. R3 đã yêu cầu lấy lệnh từ chính `ci.yml`, nên Executor phải thực hiện thêm yêu cầu ấy trong `t56`. Bản thử chưa chứng minh phần này. Việc sửa nằm trong write set và danh sách ca được A6 cho phép.

Đã chạy riêng `t58`, `t95`, `t96`, `t98b`, `y08`–`y14`, `k01`–`k03` trên cả hai cây, đều đạt.

Quét tham chiếu bằng `rg --hidden` trên mã và workflow không phát hiện nơi khác chạy trọn bộ L-6 trên cây thiếu hồ sơ. `dung_cay_tam()` tại `ops/ci_duong_nhanh_test.py:5126-5145` tạo tệp giữ chỗ. Đột biến wp981 gọi hàm riêng. `ops/gate_output_doi_chieu_test.py:684-695` nhập công cụ để đối chiếu cách nhận diện landed.

### 4. Miễn trừ và thẩm quyền

`sha256sum` xác nhận cả hai băm đúng nguyên văn dòng 81–82.

- `pr1510` và `pr1614` cùng chỉ trượt `authorization_url`. Readback trong kho xác nhận tài khoản `ducthangho` thực hiện merge tại hai thời điểm đã giao.
- Ba comment chủ kho trên #1510 đều sau merge. #1614 chỉ có comment connector. Comment `7396359983` ghi nhận `d4dca55`, không duyệt merge head `47929a7`.
- `pr672` hiện `BO_QUA`. `git show d42713c` xác nhận hạ `landed` xuống `false`. `_menh_de_truot` trả cả hai khóa thiếu ở mức gốc.

Lý do miễn trừ phù hợp dữ kiện được cung cấp. Trường `merged_by` chỉ chứng minh danh tính tài khoản thực hiện thao tác.

Dòng 35 đã tuyên bố thay quyết định về `MIEN_TRU` của #752 và wp981. Ghim nội dung và kiểm mục thừa trong công cụ chung giải quyết hai lớp lỗi cũ.

Riêng `pr1510` còn miễn L8v4 tại `ops/land_evidence_nguon.py:457`. Gọi `kiem_v4` trực tiếp cho lỗi `bo_sinh_cu_sau_cutover`, còn `pr1614` trả `[]`. Nếu đính chính `pr1510` về sau, cần xử lý cả nghĩa vụ L8v4.

### 5. Write set, E5 và cổng

- **Review Class `sensitive`** khớp `_tinh_lop_tu_write_set` trên bốn đường dẫn.
- **Kích thước** `git -C <b35> diff --numstat 9446129 HEAD` xác nhận 4 tệp, +135/−25, đúng dòng 132.
- **ADR-0053 và ADR-0055** có blob tại OID land, vắng ở cha thứ nhất, OID nằm trong first-parent `origin/master` cục bộ. Chưa xác nhận được ref vừa fetch vì cấm mạng.
- **E5** khai đúng. Cả hai job thuộc `CHECK_BAT_BUOC` tại `.claude/dev/packet_loop.py:2591`. Cần chủ kho duyệt băm, cấp lease, audit và duyệt merge theo thẩm quyền.
- **Windows `required`** theo M3. Bước 1 không khớp làn lưu trữ. Bước 2 khớp khai báo đặc tả, dừng tại đây.
- **`full_mutant_audit` `required`** theo M9 vì sửa mã Python trong `ops/`.

## Neo review và giới hạn đo

| Thuộc tính | Giá trị |
|---|---|
| `reviewed_sha` | `24c4f55b2801873a5afc7f347b67053366c45c10` |
| Tree | `bf785f5d84b9808fb908fa45f63fdb4c1aaf6385` |
| SHA-256 đặc tả | `851a52e92f9380481a733376d7b166061a11d991440770fd79dab3e8af92863e` |
| Revision / generation | 3 / 1, chưa cấp lease |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `799cd64f84a44aaeb90c07b7de074fdd` |
| Môi trường | Linux, Python 3.13.18, PyYAML 6.0.3, Git 2.43.0, Ruff 0.17.8 |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, áp dụng chỉ đọc checkout |

| Trạng thái | Bằng chứng |
|---|---|
| `passed` | Các phép đo nhắm đích trên. `git diff --check 9446129 HEAD` rc 0 trên checkout review và bản thử. `python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` rc 0, 20 tệp sạch. |
| `passed` | Ruff pin/probe `loi_ruff_ci()` trả `([], 3)`. Bare lint `python3 -B -m ruff check --no-cache --select F` trên bốn tệp nền và bản thử đều rc 0. |
| `failed` | L-6 nền rc 1 với hai lỗi đã biết. Đối chứng âm DO7 trả rc 3 đúng kỳ vọng. |
| `skipped` | Không có ca nhắm đích đã gọi nào báo bỏ qua. |
| `not_run` | Hai suite đầy đủ, toàn bộ vòng đột biến, selftest, CI mới, Windows, connector và nghiệm thu trên T. Không gọi `ai-dang-giu`. |
| `not_measured` | Trạng thái REST và provenance đầy đủ của run CI, độ mới của remote, thẩm quyền lease tương lai. |

SHA-256 blob đặc tả và bản checkout khớp nhau. Snapshot đầu và cuối không có delta quan sát được trên checkout review và bản thử, kể cả hiện vật ignored đã kiểm. Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

**Approve đặc tả r3.** F08 là P3 cần xử lý theo M1 và ADR-0067. Verdict này không cấp lease hoặc quyền merge.

KET_LUAN: approve
