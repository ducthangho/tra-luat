## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu lượt `dac_ta` 3 tại `4dada7b268a3249be2091e6c46fbeb759370b84f` với lượt 4 tại `f5d76219c433208546312033b69930d5ac5e3076`.

| ID | `class_slug` | Kết quả | Bằng chứng tự đo |
|---|---|---|---|
| F03 | `base-hop-le-thieu-bat-bien-phu-thuoc` | **VÁ HỜ** | Chạy entrypoint với `CI_DUONG_NHANH_CAY` trỏ sang bản thử, nhận rc 2 đúng dự kiến. Bốn đột biến workflow của lượt trước đều bị giết. Tuy nhiên, hai bộ test được chọn ở điều kiện B chưa khóa đầy đủ hợp đồng chạy registry như đặc tả khai. |
| F06 | `nghiem-thu-chua-chung-minh-dung-duong-chay` | **ĐÃ VÁ THẬT** | Dùng nguyên phép DO7 của bản thử trên bản sao tạm. Hàm đường nhanh báo rc 3 đúng tên `pr1614`, validator nguồn trả danh sách vi phạm rỗng, ca cây thật đỏ đúng lý do. Phép chọn mẫu phụ thuộc kiểu a/b đã được bỏ. |
| F07 | `kiem-b-nham-loi-moi-truong-voi-base-sai` | **ĐÃ VÁ THẬT** | `LC_ALL=C PYTHONUTF8=0 python3 -B ops/kiem_ho_so_land.py --root .` trả rc 1 với kết quả tiếng Việt đầy đủ. `python3 -SB ops/kiem_ho_so_land.py --root .` trả rc 3 và `LOI thiếu PyYAML`. Script phân loại sai ở lượt trước đã được bỏ. |

**Còn một P2 mở. Chưa đủ điều kiện approve đặc tả.**

## Finding

### F03 · P2 · `base-hop-le-thieu-bat-bien-phu-thuoc`

**Vị trí** `ops/specs/wp1535-r2.md:36-42,70,75,90,113` · `ops/ci_duong_nhanh_test.py:2554,3062-3077,3109-3116,3191-3212,3440-3469` · `.claude/dev/ci_dang_ky_test.py:703-739,970-990,5281-5283`.

Điều kiện B3 khẳng định hai bộ test được chạy đã khóa sẵn hợp đồng `ci.yml`, danh sách ca và bảng dấu dò. Phép đo hiện có chưa chứng minh được toàn bộ lời khai này, đặc biệt là đường chạy đầy đủ mà A3 phụ thuộc.

**Biểu hiện 1 — Hợp đồng chạy registry.**

- `y13` loại thân `run` khỏi phép so cấu trúc.
- `y14` kiểm thân lệnh trong `RUN_BUOC_PACKET`. Với `gate-registry`, bảng này chỉ chứa bước liệt kê các bước bỏ qua.
- `k01` và `k03` gọi `kiem()` của registry. Hàm ấy tìm lệnh đăng ký trong tập hợp lệnh của **tất cả workflow**.
- Hai workflow hiện hành đều chứa lệnh `python .claude/dev/ci_dang_ky_test.py --chay`, tại `.github/workflows/ci.yml:1141` và `.github/workflows/ci-dot-bien-du.yml:91`.

Phép kiểm chặt thân job bằng `BAM_GATE_REGISTRY` nằm trong `loi_vung_thiet_lap()`. Phép kiểm môi trường nằm trong `loi_env_registry()`. Cả hai được gọi ở entrypoint riêng của registry.

**Bằng chứng tự đo**

Dùng `python3 -B` với `runpy.run_path`, `sys.setprofile` và các ca có sẵn, rc 0.

| Phép đo | Kết quả |
|---|---|
| `y08`, `y10`, `y11`, `y12`, `y13`, `y14`, `k01`, `k02`, `k03`, `t58`, `t96` | 11 ca đạt |
| Lời gọi vào registry trong các ca trên | `tim` 3 lần, `kiem` 2 lần |
| `loi_vung_thiet_lap`, `loi_env_registry`, `bam_gate_registry` | 0 lần |
| Gọi riêng `loi_vung_thiet_lap(wf)` và `loi_env_registry(wf)` trên workflow hiện hành | Cả hai trả `[]` |
| `kiem()` trên kho hiện hành | `([], 44, 44)` |

Đối chiếu thêm bằng `kiem(workflows=...)` với chính các lệnh trong `ci-dot-bien-du.yml` cho thấy điều kiện hiện diện lệnh chạy nhóm đăng ký đã được thỏa mãn bởi workflow này, dù nó thiếu 14 mục gọi trực tiếp khác.

Lượt 3 đã có đối chứng `reg_nuot_ma` trong tập kiểm B. Việc bỏ script lần này cũng bỏ phép đối chiếu riêng thân lệnh registry mà script ấy thực hiện.

**Biểu hiện 2 — Danh sách ca và dấu dò.**

`DAU_DO` có đúng một nơi đọc trong AST của bộ test nền, tại `ops/ci_duong_nhanh_test.py:2554`, nơi `t56` duyệt các mục đang có. `t96` đối chiếu phân hoạch với chính `CA` đang đăng ký.

Đo bằng `python3 -B` với `ast.parse` và `runpy.run_path`, rc 0.

| Phép đo | Kết quả |
|---|---|
| `DAU_DO` hiện hành | `DO1` đến `DO6` |
| Nơi đọc `DAU_DO` | Một, dòng 2554 |
| Ca không là đích của đột biến nào trong `DOT_BIEN` | 6 |
| Đột biến dùng `t56` làm đích | 5 |

Bộ test có nhiều chốt hữu ích, trong đó các đột biến hiện hành bảo vệ việc đăng ký `t56`. Tuy nhiên, việc duyệt một bảng không tự xác minh bảng ấy còn đủ thành phần cần kế thừa.

**Tác động**

B có thể đạt các phép kiểm được viết trong đặc tả mà thiếu tiền đề của đường registry. A3 đo trực tiếp bộ L-6, còn A6 đối chiếu danh sách giữa B và T. Hai phép ấy chưa đủ chứng minh việc gọi bộ L-6 qua đúng bước CI khi chính tiền đề ở B đã trôi. Workflow và registry đều ngoài write set.

Tôi xác nhận workflow ở mốc soạn đang đúng. Finding này nằm ở lời khai về độ phủ của phép kiểm B và điều kiện chấp nhận B sau khi `master` dịch chuyển. Chưa đo được một lần CI thật xanh giả trên mốc soạn.

**Đề nghị sửa**

Giữ quyết định bỏ `kiem_b.py`. Bổ sung trực tiếp vào điều kiện B các phép kiểm có sẵn sau.

1. Xác nhận bộ L-6 thuộc `MOI`, ngoài `CACH_LY`, `NHE`, `MOI_WINDOWS`.
2. Gọi `loi_vung_thiet_lap()` và `loi_env_registry()` trên chính `ci.yml` của B, yêu cầu cả hai trả danh sách rỗng. Đối chiếu bước `test registry` của `gate-registry` và điều kiện chạy của nó.
3. Xác nhận các ca cần kế thừa còn đăng ký, `DO1` đến `DO6` còn đủ, tên `DO7` và `t1535` chưa được sử dụng.
4. Giữ yêu cầu chạy trọn hai bộ test, có bằng chứng vòng đột biến thực sự chạy. `CI_DUONG_NHANH_CHE_DO=duong_nhanh` có thể làm bộ đường nhanh bỏ vòng đột biến và vẫn trả mã 0 theo hợp đồng hiện hành.

Các phép này thực hiện được ở giai đoạn kiểm B, không cần mở rộng write set thi công.

## Bảng lớp

Nguồn lịch sử đã đối chiếu SHA-256 blob đặc tả với ba bản ghi `verdict_lop`, cả ba đều khớp.

| Lượt | SHA |
|---|---|
| L1 | `a4587802d58a8c11ff8d195fe8213d0ef047cd3f` |
| L2 | `ebc969dd3ddcd77167c7c1369387ceb835c12c81` |
| L3 | `4dada7b268a3249be2091e6c46fbeb759370b84f` |
| L4 | `f5d76219c433208546312033b69930d5ac5e3076` |

| `class_slug` | ID lịch sử | Lượt có finding | Mức mở | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|---|
| `base-hop-le-thieu-bat-bien-phu-thuoc` | F03 | L1–L4 | **P2** | Kiểm trực tiếp hợp đồng registry, đăng ký và tập dấu dò trên B. Giữ chốt cây đo cùng đối chứng workflow. |
| `nghiem-thu-chua-chung-minh-dung-duong-chay` | F06 | L1–L3 | Đóng | Mẫu ghim băm, lý do đỏ riêng, đối chứng validator nguồn, kiểm đăng ký `CA`. |
| `kiem-b-nham-loi-moi-truong-voi-base-sai` | F07 | L2–L3 | Đóng | Bỏ script trung gian, phân biệt kết quả nghiệp vụ với lỗi môi trường bằng mã thoát và bằng chứng dương. |

Bốn lớp F01, F02, F04, F05 đã đóng từ lượt 2. Không phát hiện biểu hiện tái mở trong phạm vi đo lần này.

- Lớp mở hiện tại: **1**, gồm hai biểu hiện.
- Lớp mới: **0**.
- Hội tụ L3 → L4: **2/3 = 66,67%**. Chuyển tiếp L2 → L3 là 0/3, nên chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.

F03 xuất hiện lần thứ tư. Theo ADR-0069 Q4, cần mục sổ `xet_lai_cach_lam` mới neo lượt `dac_ta` 4. Comment `8113077736` neo lượt 3 không thay cho mục này.

Đây cũng là lời gọi review đặc tả thứ hai của revision 2. Không gọi thêm trên revision này. Nếu tiếp tục sửa hợp đồng, phải áp dụng giới hạn revision và đường ra của ADR-0069 Q2–Q4.

## Các hướng kiểm còn lại

### 1. Số đo và lịch sử

Mốc soạn `9446129966eefc534a5d2bf8ffb9f84b328a0524` và SHA review có cùng nội dung mã nền, workflow, registry và hồ sơ land.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 -B ops/kiem_ho_so_land.py --root .` | 1 | 108 `DAT`, 76 `BO_QUA`, 2 `TRUOT`, 0 miễn trừ |
| `python3 -B ops/land_evidence_nguon.py --root .` | 0 | 161 đạt, 25 miễn trừ, tổng 186 |
| `git log --first-parent 6927936..9446129 -- 'ops/land/*-land-evidence.yaml'` | 0 | Rỗng |
| `git rev-list --count --first-parent 6927936..9446129 -- 'ops/land/*-land-evidence.yaml'` | 0 | `0` |
| `git diff --name-only 9446129 HEAD` với năm đường dẫn B1 | 0 | Rỗng |

`6927936` ghi lúc `2026-12-04T10:54:57+07:00`, thêm hồ sơ `pr1618`. Có tám commit first-parent sau đó chạm `ops/land/`, nhưng không commit nào chạm mẫu hồ sơ đang xét. Lời khai dòng 59 đúng với phạm vi đã ghi.

### 2. Đường chạy CI

| Trường hợp | Kết quả kiểm |
|---|---|
| PR chỉ sửa hồ sơ | `phan_loai_tu_diff` trả `duong_nhanh`. `gate-ops` gọi `kiem-re` tại `ci.yml:760-773`. |
| PR chạm mã và hồ sơ | Trả `day_du`. `gate-registry` chạy registry tại `ci.yml:1132-1141`. |
| Đổi tên vẫn khớp mẫu | Được quét trên cây kết quả. Đổi tên hồ sơ được miễn còn làm mất hiệu lực mục ghim cũ. |
| Đổi đuôi hoặc chuyển vào thư mục con | Ngoài glob L-6 theo #752. `ca_b2b_pham_vi` đạt trên nền và bản thử. |
| Đổi `landed` hoặc dùng kiểu b | Giữ cách nhận diện `is True` và luật khối `landed_<ngày>` của wp981. |

Với workflow hiện hành và cơ chế đề xuất, chưa tìm thấy đường lọt hồ sơ trượt L-6 đúng glob khiến cả hai cổng cùng im.

L-6 vẫn chỉ kiểm hình thức SHA, URL và cấu trúc khai landed. Nó không xác minh nội dung comment hay danh tính người duyệt trên GitHub. Đây là giới hạn kế thừa.

### 3. Nghiệm thu A1–A6 và bản thử

Bản thử tham khảo `8f17c1c423f6a85f2e69a4674b81bb424e45bdc1`, tree `7a30675bfa989fe8f8941e49c5882d8fd4c1a02d`.

| Tiêu chí | Kết quả |
|---|---|
| A1 | Hợp đồng mã 0, 1, 2, 3, `None`, ngoại lệ và vị trí gọi khả thi. Đã đọc ca `t1535`, `_KIEM_RE_GOI` và hàm bọc của bản thử. |
| A2 | Dùng nguyên DO7 có sẵn trên bản sao tạm. Hàm bọc báo `kiem_ho_so_land rc=3: LOI ops/land/pr1614-wp1604-land-evidence.yaml`. `kiem_ho_so` của validator nguồn trả `([], [])`. `t58` đạt. Chưa chạy trọn `t56`. |
| A3 | `ca_wp1535_cay_that` đạt trên bản thử nguyên vẹn, đỏ đúng hồ sơ và lý do sau DO7. CLI tiêm `{}` trả rc 1. |
| A3b | `ca_b2_mien_tru_hang`, `ca_wp1535_dot_bien` đều đạt. `_b2_lo()` cho nguyên bản rc 0 và cả bốn thay đổi rc 3. |
| A4 | Kiểm nguyên các hàm áp đột biến có sẵn trong bộ nhớ. 627/627 neo nền và 633/633 neo bản thử áp được, có ca đích đăng ký. Đây là phép kiểm neo, chưa phải kết quả giết toàn bộ đột biến. |
| A5 | CLI bản thử rc 0, `108/110`, đúng hai `MIEN_TRU`. |
| A6 | Đăng ký đường nhanh 143→144 ca, 627→633 đột biến. L-6 11→13 ca, thêm hai đột biến. Không mất ID cũ. `t96`, `t98b` đạt trên cả hai cây. Chưa xác nhận toàn bộ ID thực chạy. |

`git grep` không tìm thấy nơi khác chạy trọn `kiem_ho_so_land_test.py` trên cây tối thiểu. `dung_cay_tam()` tại `ops/ci_duong_nhanh_test.py:5126-5145` tạo tệp giữ chỗ. `ops/gate_output_doi_chieu_test.py:684` chỉ nhập công cụ để đối chiếu `_xet_mot_tep`. Chưa thấy `ca_wp1535_cay_that` làm hỏng đường dùng hiện có.

### 4. Miễn trừ và thẩm quyền

`sha256sum` xác nhận cả hai băm đúng với đặc tả.

| Hồ sơ | L-6 nền | Kết luận |
|---|---|---|
| `pr1510` | `TRUOT authorization_url` | Băm khớp. Ba comment tài khoản chủ kho đều sau merge. |
| `pr1614` | `TRUOT authorization_url` | Băm khớp. Chỉ có comment connector trên PR. |
| `pr672` | `BO_QUA` | `d42713c` hạ `landed` xuống `false`. Vẫn thiếu cả hai khóa. Gỡ miễn trừ phù hợp. |

Readback lưu trong kho xác nhận các mốc merge được giao. Comment `7396359983` ghi nhận `d4dca55`, không duyệt merge head `47929a7`. `merged_by` chứng minh tài khoản thực hiện thao tác. Danh tính người trực tiếp thao tác không đo được riêng từ trường này.

Dòng 35 đã tuyên bố thay quyết định về hằng miễn trừ của #752 và wp981. Tôi đọc lại wp981 r2 tại `cba4675`, SHA-256 `3d026415193d3f3b1ceef005cdc99fcc73871b0c7539697f82b4b0198f578079`. Không thấy mâu thuẫn chưa xử lý về luật kiểu a/b.

Có một phụ thuộc cần lưu ý khi sửa hồ sơ về sau. `pr1510` còn được miễn L8v4 theo băm tại `ops/land_evidence_nguon.py:457`. Gọi trực tiếp `kiem_v4` cho lỗi `bo_sinh_cu_sau_cutover`, trong khi `pr1614` trả `[]`. Hai ca có sẵn `wc12_mien_khop`, `wc13_mien_lech` đều đạt. Việc sửa `pr1510` sau này cần xử lý cả L8v4.

### 5. Phạm vi, E5 và phân loại cổng

- **Review Class `sensitive`** khớp kết quả `_tinh_lop_tu_write_set` trên bốn đường dẫn.
- **Write set** đủ cho cơ chế đề xuất tại mốc soạn. `git -C <b35> diff --numstat 9446129 HEAD` xác nhận bốn tệp, tổng `+135/-25`, đúng số liệu dòng 117.
- **ADR-0053 và ADR-0055** có OID khớp phép kiểm blob tại commit land, vắng ở cha thứ nhất và có trong chuỗi first-parent của ref cục bộ. Chưa xác minh được điều kiện ref vừa fetch vì lượt này cấm mạng.
- **E5** khai đúng. Hai job thuộc `CHECK_BAT_BUOC` tại `.claude/dev/packet_loop.py:2591`. Vẫn cần chủ kho duyệt băm, cấp lease, audit và duyệt merge neo SHA.
- **Windows `required`** theo ADR-0060 M3. Bước 1 không khớp làn lưu trữ. Bước 2 khớp khai báo đặc tả, dừng tại đây.
- **`full_mutant_audit` `required`** theo M9 vì sửa mã Python trong `ops/`.

## Neo review và giới hạn đo

| Thuộc tính | Giá trị |
|---|---|
| `reviewed_sha` | `f5d76219c433208546312033b69930d5ac5e3076` |
| Tree | `3a90b883c311bab4c5428014718637206f2178d5` |
| SHA-256 đặc tả | `fcfa249c4d6c20176ee78321e9184adadf8ecc88417b1298ad153ca0021f92da` |
| Revision / generation | 2 / 1, chưa cấp lease |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `e443ce81339546b8a3d8013d89092fd4` |
| Môi trường | Linux, Python 3.13.18, PyYAML 6.0.3, Git 2.43.0, Ruff 0.17.8 |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, reviewer áp dụng chỉ đọc checkout |

| Trạng thái | Bằng chứng |
|---|---|
| `passed` | Các phép đo nhắm đích nêu trên. `git diff --check HEAD^ HEAD` và `git diff --check 9446129 HEAD` rc 0. `python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` rc 0, 20 tệp sạch. |
| `passed` | Ruff pin/probe `loi_ruff_ci()` trả `([], 3)`. Bare lint `python3 -B -m ruff check --no-cache --select F` trên bốn tệp nền và bản thử đều rc 0. |
| `failed` | L-6 nền rc 1 với đúng hai lỗi đã biết. Các đối chứng âm trả kết quả đỏ đúng kỳ vọng. |
| `skipped` | Không có ca nhắm đích đã gọi nào báo bỏ qua. |
| `not_run` | Hai suite đầy đủ, toàn bộ vòng đột biến, selftest, CI, Windows, connector và nghiệm thu trên T. Không gọi `ai-dang-giu`. |

Snapshot đầu và cuối của checkout review cùng bản thử đều khớp HEAD, tree, diff, index và băm nội dung tệp quan sát được, kể cả hiện vật ignored. Không có delta quan sát được giữa hai mốc. Phép đo này không chứng minh toàn bộ lịch sử ghi của tiến trình.

Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
