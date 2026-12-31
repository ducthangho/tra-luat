# REVIEW ĐẶC TẢ wp2196 r2 — lượt 2

**Đề nghị sửa trước khi đóng băng.** Còn 3 finding P1 thuộc 3 lớp mở. Hai lớp đã đóng bằng bằng chứng tự đo.

M1 cho kết quả đúng trên các đồ thị đã thử. Tuy nhiên, sáu điều kiện nghiệm thu vẫn cho qua các biến thể làm mất độ phủ, bỏ kiểm tra lỗi Git hoặc đọc thiếu đầu ra CLI.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2196-spec-r1` |
| `reviewed_sha` | `d4501ffacccd4ae5052bef24809897b7ac45cdb9` |
| Tree | `78c845cbc4bc141a858bf335231e291eca963cb7` |
| Base | `6504f7156defc7ff10f3270a222bd521b6aab081` |
| Blob đặc tả | `72b8b7e03ece5758648f9cdb51ba7863aaba6133` |
| SHA-256 đặc tả | `b7ba9ae4c004a3c2e63738d2c8d44b57289681cb924db2b27d50497099d7cf2c` |
| Revision | 2, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Model, effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Run ID | `1db44cbe4c72446abe6136eac5f16bc4` |
| Sandbox | `workspace-write`, tuân thủ chỉ đọc checkout |

Đã kiểm băm trước khi đọc. Blob Git và bản trên đĩa khớp. Effective write set dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`. Executor dự kiến là Antigravity.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `a94ae9d639777906fd87ef09b1a57ff3bc2259d7`. Đã đọc verdict tiền nhiệm và đối chiếu bằng `git diff a94ae9d HEAD -- ops/specs/wp2196.md ops/specs/wp2196/do`.

| Finding | Phân loại | Bằng chứng tự đo trên r2 |
|---|---|---|
| F03 | **ĐÃ VÁ THẬT** | Cùng đồ thị B → U → M có workflow trùng tên, cả 7 cách gọi từ gốc, thư mục con và linked worktree đều chặn rc 12. Đối chứng sạch đạt 7/7 với rc 0. Bỏ `--full-tree` của `ban(X)` làm A15 trả 0. |
| F05 | **VÁ HỜ** | R2 bắt được việc bỏ ca, sai đích và sai neo của phản chứng cũ. Nhưng thay fixture A5 bằng A1, A17 bằng A16 vẫn đạt sáu điều kiện. Bỏ cả ba ca đối chứng khác họ cũng vẫn đạt. |
| F06 | **VÁ SINH LỖI MỚI** | A16 và A17 bắt được việc so với H. A14 bắt được điều kiện `.git` phải là thư mục. Tuy nhiên, A18 mới không phân lập lỗi Q. Đột biến `bo_no_replace` của mô phỏng còn đồng thời thay cách đọc đường dẫn. |
| F07 | **VÁ HỜ** | Sai luồng ở A1/A3 đã bị bắt. `TypeError`, rc 2, traceback và lỗi fixture đã thành tín dụng giả. A18 vẫn mất stdout do `_rev_list_loi`, và ca chặn vẫn nhận được dòng thành công trái kết luận. |
| F11 | **ĐÃ VÁ THẬT** | Đo lại lịch sử tại `6504f71` được 51/17/17, tại `60404e6` được 52/18/18. Hai lượt cùng 34 OID lệch, đúng thứ tự. Các log đồ thị và số liệu nền đều tái hiện được. |

## FINDINGS

### F05 — P1 — `doi-chung-va-do-phu-r1`

**Vị trí** — `ops/specs/wp2196.md:151–155,164–177,204–205`, `do/tt_manh.py:10–21`, `packet_loop_test.py:4404–4405,4452–4459,12886–12919`.

Ba tệp kỳ vọng ghim đúng tên và quan hệ đích. Tuy nhiên, bản kê chưa chứng minh ca mang tên ấy thực sự dựng đúng đồ thị, hoặc những ca đối chứng mà bộ chấm công bố đã thực sự chạy.

Tôi chạy mỗi biến thể trên một clone riêng, qua chính `tt_manh.py` và `_legacy_main`.

| Biến thể | Nền | Đột biến chọn/chạy | Ba diff rc | Sáu điều kiện |
|---|---:|---:|---|---|
| Đối chứng M1 r2 | 40/40 | 48/48 | 0/0/0 | Đạt |
| Bỏ A14, một ca cũ và làm rơi một đột biến cũ | 38/38 | 46/46 | 1/0/1 | Bị bắt |
| Sai neo `bo_schema_prs`, bỏ đích A5 | 40/40 | 48/47 | 1/1/0 | Bị bắt |
| Giữ ID, chạy A1 thay A5 và A16 thay A17 | 40/40 | 48/48 | 0/0/0 | **Đạt sai** |
| Bỏ cả ba ca `DOI_CHUNG_DOCTRINE` | 40/40 | 48/48 | 0/0/0 | **Đạt sai** |

Mọi lượt trên trả rc 1 và in `TỔNG: 2 lỗi`.

Ở phản chứng cuối, số ca toàn sổ sau lọc Linux giảm từ 2.132 xuống 2.129. Bộ chấm vẫn in:

```text
  ok  k2g2196_bo_ancestry → giết 2 ca đích · 3 đối chứng khác họ còn sống
```

Nguyên nhân là `_legacy_main` dùng `ket_mut.get(t)` để xét đối chứng. Một ID vắng và một ca đạt đều cho `None`. Số đối chứng được in lấy từ `len(doi_chung)`.

**Đề xuất** — Bổ sung tại mục 5 yêu cầu kiểm độc lập các đặc trưng phân biệt fixture, đặc biệt quan hệ tổ tiên B/H và phiên bản workflow tại B/H/M. Với đối chứng, dùng sổ ca thực tế của kho và xác nhận đủ ID trước khi nhận kết quả. Khóa bằng hai biến thể đạt sai ở trên. Tránh chỉ ghim thêm tổng số ca vì mất một ca rồi bù bằng ca khác vẫn giữ nguyên tổng.

### F06 — P1 — `neo-va-ngu-nghia-dot-bien`

**Vị trí** — `ops/specs/wp2196.md:109–129,195–202`, `do/k2_canh.py:70–71,123–126`, `packet_loop_test.py:9349–9355`.

Có ba biểu hiện trong lớp này.

**1. Chốt rc của Q chưa có phản chứng độc lập.**

`_rev_list_loi` làm lỗi mọi lời gọi `rev-list`. A18 dừng ở P. Khi bỏ kiểm tra rc của P, ca chuyển sang báo lỗi Q và được tính là giết đột biến.

Tôi bỏ riêng kiểm tra rc của Q trên M1 mô phỏng. Kết quả lượt tập trung vẫn đạt đủ sáu điều kiện.

Sau đó, tôi dựng đồ thị B → U đổi workflow → M khôi phục, H rẽ tại B. Chỉ lời gọi tính Q được giả lập trả `(-15, b"")`.

| Biến thể | rc CLI | Kết quả |
|---|---:|---|
| M1 đúng, Git bình thường | 12 | Chặn workflow đổi |
| M1 đúng, riêng Q lỗi | 12 | `KHÔNG ĐO ĐƯỢC: K2 tập Q lỗi` |
| Bỏ kiểm tra rc Q, riêng Q lỗi | **0** | **In đủ điều kiện merge** |

H của phản chứng cuối là `52df9cb685ff793140221fef480f90a89fcf9d3c`. Blob workflow tại B, U, M lần lượt bắt đầu bằng `c87443c43f`, `0835e4f971`, `c87443c43f`.

Tôi cũng thử dòng OID sai ở P và Q. M1 đúng trả 12 ở cả hai. Bỏ kiểm tra cú pháp OID làm cả hai trường hợp trả 0 trên đồ thị tương ứng.

**2. A15 chưa phân biệt việc bỏ `--full-tree` riêng tại tip.**

Bỏ riêng cờ này ở phép kiểm `M_tip` vẫn đạt sáu điều kiện. Trên đồ thị sạch, chạy từ `docs/sub` không có workflow trùng tên trả 12, trong khi M1 đúng trả 0. Hiện tượng lặp lại ở linked worktree.

A15 hiện có tệp trùng tên nên phép kiểm tip vẫn nhìn thấy một blob thường. A14 chạy tại gốc worktree.

**3. `bo_no_replace` thay đồng thời nhiều tính chất.**

Khi `bien == "bo_no_replace"`, `luat_b` quay về `blob` cũ, mất cả `-z` và `--full-tree`.

| Cách mô phỏng | Những ca đổi màu |
|---|---|
| Hiện vật r2 | `e2_replace`, `f1_thu_muc_con`, `f4_worktree_thu_muc_con` |
| Giữ nguyên cách đọc cây, chỉ bỏ `--no-replace-objects` | `e2_replace` |

Hai lượt đều rc 0. Vì vậy, lời đối chiếu đột biến mô phỏng với đột biến nghiệm thu tại dòng 200–201 chưa chính xác.

**Đề xuất** — Tại bảng A, tách lỗi P và Q theo đúng đối số Git, thử cả output lỗi và OID sai. Thêm đối chứng chạy từ thư mục con sạch theo `f4`. Trong `k2_canh.py`, giữ nguyên cách đọc cây khi thay lựa chọn replace. Khóa bằng các phản chứng trên. Tránh trình giả lập bắt rộng làm nhiều lời gọi cùng lỗi và che mất chốt cần đo.

### F07 — P1 — `dieu-kien-va-dau-ra-ca-comment`

**Vị trí** — `ops/specs/wp2196.md:136–155,198`, `packet_loop_test.py:9349–9378,9308–9342`.

Trình bọc mới sửa được nhiều lỗi của lượt trước, nhưng chưa bảo đảm quan sát đủ hai luồng trên mọi đường gọi.

`_rev_list_loi` chuyển stdout vào `StringIO` rồi trả `b""` ở cả hai đường thoát. Thay chữ ký trình giả lập theo r2 vẫn giữ hành vi này.

Tôi cho CLI in thêm dòng lỗi K2 của A18 lên stdout, đồng thời giữ nguyên stderr đúng.

| Phép đo | Kết quả |
|---|---|
| `_rev_list_loi` theo r2 | A18 đạt |
| Lượt tập trung đủ hai nhóm | 40/40, 48/48, ba diff rc 0, tổng 2 lỗi |
| Thu lại stdout thực trong scratch | Có `K2 CI: KHÔNG ĐO ĐƯỢC: K2 tập P lỗi` |
| Trình bọc nhận stdout thực | `AssertionError` |

Một phản chứng khác ở A3 giữ rc 12 và stderr đúng, nhưng in thêm `ĐỦ ĐIỀU KIỆN MERGE trên <H>` ở stdout. Trình bọc vẫn coi ca đạt vì dòng này không chứa `K2 CI`.

Kết quả đối chiếu các đường lỗi khác:

| Biến thể | Bộ chấm r2 mô phỏng |
|---|---|
| A3 chuyển lỗi K2 sang stdout | `GIET` |
| A1 chuyển dòng thành công sang stderr | `GIET` |
| `TypeError` nội bộ K2 | `TIN_DUNG_GIA` |
| rc 2, hai luồng rỗng | `TIN_DUNG_GIA` |
| `OSError` dựng fixture | `TIN_DUNG_GIA` |
| `CliSapDo` lồng trong ngoại lệ | `TIN_DUNG_GIA` |
| Traceback có banner | `TIN_DUNG_GIA` |
| Ca chặn có thêm dòng thành công | **`SONG`** |

**Đề xuất** — Quy định `_rev_list_loi` trả lại stdout thực cho A18, giữ đúng cách xử lý `SystemExit`. Ca chặn phải loại dòng thành công trái kết luận trên cả hai luồng. Khóa bằng phản chứng A18 và A3 ở trên. Cần giữ nguyên khả năng nhận diện lỗi K1 độc lập của A18 và tránh biến lỗi giải mã hoặc lỗi giàn thử thành tín dụng giết đột biến.

## BẢNG LỚP

Đã tự đếm sáu JSON của hai packet tiền nhiệm tại:

- `wp2182` — `3f968075255282e67b861eda6d61583ee4398310`.
- `wp2191` — `f180b70b3ecd1dcf1e46c58fafd1316655fb5c9f`.

Mỗi slug được tính một lần trong một lượt không approve. Áp kế thừa ADR-0069 Q3 khi đổi packet.

| `class_slug` | wp2182 | wp2191 gồm kế thừa | Vào wp2196 | Sau L1 | Sau L2 | Trạng thái và phép kiểm đóng |
|---|---:|---:|---:|---:|---:|---|
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 2 | 3 | 3 | F03 đóng. Đọc đúng workflow từ gốc và thư mục con |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 2 | 3 | **4** | F05 P1. Phân biệt fixture và xác nhận đối chứng thực chạy |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 2 | 3 | **4** | F06 P1. Phân lập Q, kiểm tip và đột biến replace |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 2 | 3 | **4** | F07 P1. Quan sát đủ hai luồng và loại kết luận mâu thuẫn |
| `moc-do-va-bo-dem` | 3 | 5 | 2 | 3 | 3 | F11 đóng. Số hạng, OID và log khớp |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 2 | 2 | Không phát sinh. N4 riêng ngoài phạm vi |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | Không phát sinh. Phép giao khớp bộ đối chiếu |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | Thuộc wp2192 |
| `ke-thua-lop` | 0 | 1 | 0 | 0 | 0 | Không đạt ngưỡng kế thừa |

**Tổng cộng 3 finding thuộc 3 lớp mở**, gồm 0 P0, 3 P1, 0 P2, 0 P3. Nguồn đối chiếu của năm lớp lượt trước là r1 tại `a94ae9d639777906fd87ef09b1a57ff3bc2259d7`, lượt này tại `d4501ffacccd4ae5052bef24809897b7ac45cdb9`.

## TỶ LỆ HỘI TỤ

Theo ADR-0069 Q4 và protocol §12:

- `U` gồm 5 lớp mở cuối lượt 1.
- `F` gồm 2 lớp được xác minh ĐÃ VÁ THẬT, F03 và F11.
- **Tỷ lệ hội tụ bằng 2/5 = 40%.**
- Không có lớp mới hoặc lớp tái mở.

Đây là chuyển tiếp đầu tiên dưới 50% trong chuỗi review đặc tả của wp2196. Chưa đủ hai chuyển tiếp liên tiếp để dừng cứng theo tỷ lệ.

Ba lớp F05, F06, F07 đã lên lần thứ tư sau kế thừa. Phiên điều phối cần dừng vá, xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` mới neo `loai=dac_ta luot=2` theo Q6. Mục sổ lượt 1 không thay cho lượt này. Chưa chạm lần thứ năm.

## TỰ ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, root, `core.abbrev=7`. Các phép mô phỏng chạy trên bản sao tạm dưới `/tmp`, lấy mã từ đúng base được giao.

### Mã nền và hiện vật

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check origin/master..HEAD` | 0 | Sạch |
| `_spec_merge`, `_kiem_spec_ref` với lease mô phỏng | 0 | 24.725 byte, `None` |
| Ba phép kiểm OID ADR-0053 và ADR-0055 | 0/128/0 | Đúng điều kiện tại ref được cấp |
| `python3 "$DO/tt_manh.py" k2g2156_` | 1 | 22/22, 34 lượt, 32 `ok`, đúng hai dòng đỏ đã biết |
| `python3 "$DO/k2_canh.py" <thư_mục_rỗng>` | 0 | 30/30, đủ 15 đột biến đổi màu |
| `python3 "$DO/k2_giao.py"` bốn cấu hình | 0 từng lượt | 2.250 bộ, giao lệch 0 |
| `python3 "$DO/k2_lich_su.py" <clone> 150` | 0 từng lượt | Khớp cả hai mốc lịch sử |
| Ruff pin/probe contract | 0 | 3 vị trí, danh sách lỗi rỗng |
| Bare Ruff `--no-cache --select F` | 1 | Đúng 16 lỗi nền đã khai |

Phần kết quả chấm nền từ bản kê tới dòng tổng khớp `tt_manh_nen.log` sau khi chuẩn hóa SHA fixture.

### Ba tệp kỳ vọng

Tôi dựng lại tập kỳ vọng từ bảng A và log nền, rồi so từng byte với hiện vật r2.

| Tệp | Số dòng | Khớp byte | Diff trên nền |
|---|---:|---|---:|
| `ky_vong_r2_ke.txt` | 88 | Có | 36 dòng, rc 1 |
| `ky_vong_r2_do.txt` | 2 | Có | 0 dòng, rc 0 |
| `ky_vong_r2_ok.txt` | 46 | Có | 18 dòng, rc 1 |

Diff bản kê gồm 2 dòng thừa và 34 dòng thiếu. Diff tên `ok` gồm 2 dòng thừa và 16 dòng thiếu. Đúng số khai tại mục 5.

### Ma trận A1–A18 trên M1 mô phỏng

| Ca | M1 | Sau đột biến | Đột biến |
|---|---:|---:|---|
| A1 | 0 | 12 | `bo_ancestry` |
| A2 | 12 | 0 | `chi_hai_dau` |
| A3 | 12 | 0 | `bo_cau_chan` |
| A4 | 12 | 0 | `bo_commit_gop` |
| A5 | 0 | 12 | `bo_ancestry` |
| A6 | 12 | 0 | `chi_blob` |
| A7 | 12 | 0 | `tha_vang` |
| A8 | 12 | 0 | `quay_lai_lenh_gop` |
| A9 | 0 | 12 | `chi_P` |
| A10 | 12 KDD | 0 | `bo_kiem_graft` |
| A11 | 12 | 0 | `bo_khong_thay` |
| A12 | 12 KDD | 12, lỗi kho nông | `bo_kiem_bien` |
| A13 | 12 KDD | 12, workflow đổi | `bo_kiem_goc` |
| A14 | 0 | 12 | `git_la_thu_muc` |
| A15 | 12 | 0 | `bo_full_tree` |
| A16 | 0 | 12 | `so_voi_h` |
| A17 | 12 | 0 | `so_voi_h` |
| A18 | 12 KDD P | 12 KDD Q | `bo_kiem_rc_p` |

KDD là `KHÔNG ĐO ĐƯỢC`.

Riêng nhóm mới chạy qua `tt_manh.py k2g2196_` đạt 18/18, 16/16 lượt đột biến, rc 0. Lượt đối chứng đầy đủ chạy qua `tt_manh.py k2g2156_ k2g2196_` đạt sáu điều kiện, rc 1 như dự kiến.

Cả 48 mỏ neo của nhóm mô phỏng đều xuất hiện đúng một lần. Khi quét số lần khớp neo còn lại trên toàn bảng, chỉ bốn mỏ neo khai trong đặc tả cần điều chỉnh sau khi loại hai đột biến được thay.

### Phản chứng M1 bổ sung

| Đồ thị hoặc điều kiện | Kết quả |
|---|---|
| Merge ba cha, một nhánh đổi workflow rồi khôi phục trước khi gộp | rc 12, chặn đúng |
| Workflow chuyển thành symlink ở commit trung gian rồi khôi phục | rc 12, chặn đúng |
| Linked worktree có graft ở thư mục Git chung | rc 12, từ chối đúng |
| Thư mục con sạch không có workflow trùng tên | rc 0 |
| Thư mục con có workflow trùng tên, workflow gốc đổi rồi khôi phục | rc 12 |
| 13 biến môi trường, kể cả giá trị rỗng | Từ chối đúng thứ tự trước khi gọi Git |

### R1–R3

- **R1** — Đối chứng đủ 22 ca cũ, 32 đột biến cũ có `ok`, hai lỗi cũ giữ nguyên chữ ký. Còn các đường xanh giả ở F05–F07.
- **R2** — Mô phỏng thay hai tệp với tổng 126 dòng thêm, Ruff giữ nguyên số lỗi từng mã. Thêm biến thừa làm F841 tăng 3→4. Thêm khoảng trắng cuối dòng làm `git diff --check` trả 2. Thử thêm tệp thứ ba và tăng lên 460 dòng thêm đều phát hiện được.
- **R3** — Classifier trả `chay` cho hai đường dẫn dự kiến. Trên fixture `kiem-merge`, job hợp lệ trả 0, job `skipped`, `failure`, thiếu job hoặc sai SHA đều trả 12. Bộ gom với `chay` và thiếu hiện vật trả 1. Chưa có CI PR thật của H thi công.

### Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, số liệu lịch sử, phép giao, 30 ca mô phỏng, 18 ca CLI, 16 đột biến chỉ định, ba tệp kỳ vọng, kiểm verdict với tiền nhiệm |
| `failed` | Phản chứng F05, F06, F07. Bare Ruff nền rc 1. Lượt tập trung nền và đối chứng đầy đủ rc 1 với hai lỗi cũ |
| `skipped` | Không có ca bị bỏ qua trong các lượt tập trung đối chứng |
| `not_run` | Windows native, full mutant audit, selftest trọn bộ, CI PR và CI master |
| `not_measured` | Freshness GitHub ngoài refs được cấp, OID `f99f9a6` không có trong clone, model/effort từ receipt hoàn tất, gate trên H thi công chưa tồn tại |

### Windows và M9

Theo ADR-0060 M3, bước 1 không khớp vì nhánh đặc tả chứa `ops/specs/**`. Bước 2 khớp vì diff thêm mã Python chứa `subprocess` và `pathlib`. Dừng tại bước 2.

**Windows `required`.** `_phan_loai_windows` trả `required`. `_cham_m9` trả `True` vì diff chạm `ops/**/*.py`. Hai tệp thi công dự kiến cũng thuộc `.claude/dev/**`.

Không có lời miễn. Hai phép chạy này nằm ngoài lượt review đặc tả hiện tại.

## Verdict và kiểm tra cuối

Đã ghi `/tmp/wp2196-d2/dac_ta-2.json` theo `verdict_lop.v1`, kích thước 4.540 byte.

SHA-256 của verdict là `ff07264f9ac65be808a1929e703eeb140cc0b9b4e12d3a5054fa2f1f7c5678cc`.

Lệnh nguyên văn được giao:

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2196-d2/dac_ta-2.json
```

```text
kiem-verdict: lượt hiện tại: luot 2 cần --truoc (tệp lượt liền trước cùng loai)
rc=12
```

Đã chạy tiếp đúng hợp đồng chuyển tiếp của validator:

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2196-d2/dac_ta-2.json \
  --truoc ops/specs/wp2196/review/verdict_lop/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2196 dac_ta-2 ket_luan=changes_requested
rc=0
```

Đã dọn toàn bộ bản sao và script thử nghiệm. HEAD, tree và băm đặc tả giữ nguyên. Checkout sạch tracked, untracked và ignored tại hai mốc quan sát. Không đăng gì lên GitHub.

`/tmp/.git` là điểm gắn tmpfs rỗng, chỉ đọc, đã tồn tại trước khi đo. Không tạo hoặc gỡ điểm gắn này.

KET_LUAN: request_changes
