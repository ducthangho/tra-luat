## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đọc verdict lượt 3, ba bản ghi `verdict_lop`, đặc tả r3 tại `3502f1f12b426c74ffd8d11a4572106ddf4e9e80`, bảng `hinh_dang_ke_thua` và toàn bộ patch r4. Các kết quả dưới đây do reviewer tự đo.

| Mã | `class_slug` | Phân loại | Bằng chứng trên r4 |
|---|---|---|---|
| F02 | `k2-nhan-dispatch-thay-pr` | **VÁ HỜ** | Đóng được phản chứng đổi tên phía master và hai PR cùng H khác đích khi cùng dùng r4. Tuy nhiên, dispatch trên H tách từ trước r4 vẫn dùng workflow 36 bước. Khi thêm run xanh giả lập ấy sau PR đỏ, K2 chuyển từ rc 12 sang 0, K2b trả `du`. |
| F06 | `nghiem-thu-lenh-va-do-phu` | **VÁ HỜ** | Bốn biến thể đặt vào cặp bước cuối đều bị bắt. Tuy nhiên, thay đồng thời hai `if:` vẫn qua `t2151b`. Phần chống trôi giữa hai workflow được chuyển khỏi phạm vi. Đã xác nhận thêm một ca đọc `ci.yml` trái lời khai S:176. |
| F01 | `neo-dot-bien-output-cu` | Không hồi quy | 765/765 phép biến đổi dựng được, 765 tên phân biệt. Mutant khóa thứ bảy bị `t110` giết đúng lý do. |
| F03 | `mien-cong-thieu-neo-tham-quyen` | Không hồi quy | Bộ đọc nhận đúng dòng miễn H/M, từ chối lời miễn chung, sai neo và sai tác giả. |
| F04 | `a1-cay-ky-vong-chua-cap-nhat-index` | Không hồi quy | `git apply --index` và `git write-tree` thành công. Bốn đối chứng thêm, xóa, sửa nội dung và đổi mode đều cho tree khác. |
| F05 | `thieu-do-noi-day-launcher` | Không hồi quy | Làm rơi riêng từng đường dẫn trong ba phụ thuộc ở `main` đều bị `t2151c` giết. |

**Tỷ lệ đóng lớp lượt 3 → 4 là 0/2 = 0%.** Theo PROTOCOL §8.3, cắt nghiệm thu hoặc chuyển một biểu hiện sang packet kế nhiệm không đủ để ghi `ĐÃ VÁ THẬT`.

## A. Bảng finding

Quy ước S là `ops/specs/wp2151-r4.md`, C là `ops/ci_duong_nhanh.py`, T là `ops/ci_duong_nhanh_test.py`, W là `.github/workflows/ci.yml`, L là `.claude/dev/packet_loop.py`. Dòng mã tính trên cây đã áp patch.

| Mã | Mức | `class_slug` | Tệp:dòng | Sai gì, phép đo tái hiện | Cách vá theo lớp |
|---|---|---|---|---|---|
| F02 | **P1** | `k2-nhan-dispatch-thay-pr` | S:90–103,113–114 · C:431–445 · L:3168–3178,3784–3789,4133–4144 | Bất biến giả định mọi run trên H đều sử dụng workflow đã vá. Dispatch trên head cũ có thể thiếu hẳn hai bước nhưng vẫn đủ năm check và G5. Fixture thực tế về Git và giả lập REST cho K2 rc 0, K2b `du`. | Ràng buộc bằng chứng được chấp nhận với ngữ cảnh PR, checkout và phiên bản workflow thực thi. Kiểm cả head có trước khi thay đổi CI được land. |
| F06 | **P2** | `nghiem-thu-lenh-va-do-phu` | S:105,126,176,201 · T:3574–3610,5833–5843 · `.claude/dev/launcher_test.py:11468–11488` | `t2151b` chỉ so hai `if:` bằng nhau. Đổi cả hai cùng lúc vẫn rc 0. `r1474_cau_truc_hook_ban_ke_ci_that` cũng đọc `ci.yml` thật. Phạm vi chống trôi cũ được chuyển đi. | Ghi đúng trách nhiệm từng ca, kiểm trực tiếp giá trị điều kiện nếu tiếp tục hứa khóa nguyên văn, liệt kê đủ consumer thực tế và giữ lịch sử phần chuyển sang kế nhiệm. |
| F07 | **P2** | `so-xet-lai-khong-dung-khuon-q6` | S:203 · ADR-0069:110–133 | Hai comment quyết định có chữ ký ngoài khối YAML. Đọc lại GitHub và kiểm toàn thân đều không khớp khuôn Q6. Riêng sổ xét lại lượt 3 vì thế chưa có neo hợp lệ. | Ghi sổ đúng toàn bộ hợp đồng, kiểm readback và thứ tự thời gian. Xử lý việc thiếu neo lịch sử trong checkpoint, không sửa ngày hoặc coi khối YAML trích riêng là đủ. |

### F02 — K2 có thể nhận workflow phiên bản cũ

Đây là phản chứng quan trọng nhất của lượt 4.

Theo [tài liệu GitHub về các sự kiện workflow](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_dispatch), dispatch có thể chạy trên branch hoặc tag được chọn. Trong khi đó, PR sử dụng merge ref của PR.

Tôi dựng fixture sau bằng Git trong scratch, giữ nguyên lịch sử tổ tiên của mốc được giao.

1. B là `a62219acf95f7f60efe40d9696d8965aea2927a8`.
2. Master giả lập M nhận nguyên patch r4 trên B.
3. H tách từ B, đưa `launcher_test.py` trở về nội dung trước #2148, tái tạo lỗi đã biết.
4. Tạo cây merge của M với H.
5. Gọi classifier thật và các hàm `_kiem_ci`, `_b4_che_do` với dữ liệu REST giả lập đúng cấu trúc.

| Đối tượng | OID |
|---|---|
| M giả lập | `455f1391b1dc0d5f7ca0af59bf7b48347dfeea3e` |
| H giả lập | `b1058c6deee939f759e09b7fe74288531541459e` |
| Merge ref giả lập | `79a564b61ca15528cbfaac7ce9639d55715af119` |

| Phép đo | Kết quả |
|---|---|
| Classifier trên PR vào M | `day_du/chay`, chạm `launcher_test.py` |
| `gate` trên cây merge | 38 bước |
| `gate` trên H khi dispatch | 36 bước, chưa có hai bước launcher |
| `r1122_khong_assert_tran_trong_ca` trên bản lỗi | rc 1, `assert tran trong ca: thua ['r2118_run_bam']` |
| Cùng ca trên r4 bình thường | rc 0, 1/1 |
| Chỉ có run PR 100 đỏ | K2 rc 12 |
| Thêm dispatch 101 xanh, đủ check Ubuntu và tám mảnh G5 | **K2 rc 0, K2b `du`** |

Điểm quyết định là L:3168–3178 lọc theo workflow path, repository và head. L:4133–4136 trả về ngay khi G5 đủ. Hai chốt không xác nhận sự hiện diện hoặc kết quả của bước launcher trên workflow được chọn.

Trong phản chứng này, hai bước **vắng hẳn** ở dispatch. K2 vẫn chấp nhận.

Chưa chạy dispatch thật và chưa chứng minh ruleset GitHub sẽ cho phép merge tình huống đó. Phản chứng xác nhận lỗ hổng trong lập luận về K2/K2b của đặc tả.

#### Quét các nguồn run còn lại

| Nguồn | Kết quả tự đo hoặc đối chiếu |
|---|---|
| PR vào master, chạm tập kích hoạt | `day_du/chay` |
| PR vào master, diff sạch ngoài tập | `bo_qua` |
| PR vào Mission, diff mã ngoài tập | `day_du/chay` |
| PR thiếu nhánh đích hoặc thiếu cả hai tên nhánh | `chay` |
| Dispatch r4 `day_du` hoặc tự động với diff mã | `day_du/chay` |
| Dispatch hoặc PR Mission toàn hồ sơ | `duong_nhanh/chay`, hai bước nghỉ nhờ `che_do` |
| Dispatch thực sự chỉ có Windows | K2 rc 12 do thiếu `gate (ubuntu-latest)` |
| Push master | `bo_qua` |
| Dispatch trên H trước r4 | Không có output `launcher`, không có hai bước, vẫn có thể đạt K2/K2b |

**Phản chứng lượt 2.** Master đổi `old_test.py` thành `launcher_test.py`, H sửa tên cũ. PR và dispatch đầy đủ trên r4 đều `day_du/chay`. Khi tên cũ là `ops/land/old.md`, dispatch tự động đi nhanh, K2 nhận được nhưng K2b nhận `khac` và phép tính lại cho `khong_giam`.

**Phản chứng lượt 3.** H chung `4be1ee65b464a40fb046b14de55889f2a9cbf201`. PR vào master chạm launcher, PR vào Mission chỉ đổi `docs/shared.md`. Cả hai đều `day_du/chay`. Với `ops/land/shared.md`, PR Mission đi nhanh nhưng phép tính lại trên master trả `khong_giam`.

**Đổi nhánh đích sau run.** `pull_request` không khai `types`. GitHub mặc định chạy `opened`, `synchronize`, `reopened`; không thể dựa vào việc đổi đích để bảo đảm có run mới. [Nguồn GitHub](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request). Run đầy đủ vào Mission dùng r4 đã chạy launcher. Run nhanh phải qua phép tính lại. Hạn chế về phiên bản workflow và ngữ cảnh cũ vẫn còn.

**Hai câu ở S:101**

- Đúng khi run thực sự chỉ có Windows. Tuy nhiên, chọn `runner_set=windows-only` chưa bảo đảm run chỉ có Windows. Khi `che_do=duong_nhanh`, biểu thức W:79–85 ưu tiên Ubuntu.
- Đúng về hai lớp giảm `bo_moi`, `che_do_dich`. `_b4_doc_lop` nhận được hai khóa tương ứng, nhưng classifier tại mốc và r4 không xuất chúng. Phép đo trực tiếp xác nhận `day_du` không có hai khóa cho `khong_giam`.

S:103 và S:113 còn nói rộng hơn hành vi thật. Dispatch có Ubuntu hoặc PR Mission đi nhanh không tốn thêm 8–12 phút chạy launcher.

### F06 — Phạm vi mới và độ phủ thật

Đã áp từng biến thể vào `ci.yml` trong scratch.

| Biến thể | `actionlint` | `t2151b` | `y12` | `y13` |
|---|---:|---:|---:|---:|
| Nguyên bản | 0 | 0 | 0 | 0 |
| Đảo setup xuống sau test | 0 | 3 | 0 | 3 |
| Chèn setup Python 3.12 giữa hai bước | 0 | 3 | 0 | 3 |
| Thêm điều kiện cấp job | 0 | 3 | 0 | 3 |
| Chèn bước trùng tên mang `env` giữa hai bước | 0 | 3 | 0 | 3 |
| Chèn bước trùng tên mang `env` trước cả cặp | 0 | 0 | 0 | 3 |
| Đổi đồng thời hai `if:` thành `launcher == 'chay'` | 0 | **0** | 3 | 3 |
| Đổi `shell: bash` thành `shell: sh` | 0 | **0** | 0 | 3 |

Bốn phản chứng chính đều đã bị bắt khi áp vào cặp bước của packet. Bộ nghiệm thu A2 kết hợp cũng bắt các biến thể bổ sung qua `y12` hoặc `y13`.

Tuy nhiên, S:105 gán cho riêng `t2151b` khả năng khóa nguyên văn `if:`. T:5842 chỉ kiểm `cai["if"] == b["if"]`.

Ngoài ra, S:176 khai `t152` là ca duy nhất đọc `ci.yml`. Đã tìm và chạy thêm `r1474_cau_truc_hook_ban_ke_ci_that`, đọc workflow thật tại dòng 11486 và kiểm ghim Ruff. Cả hai ca đều 1/1, rc 0.

#### Thu hẹp theo ADR-0069 Q3

Đối chiếu trực tiếp r3 và r4 cho thấy:

- Bỏ toàn bộ mục tiêu 4 và loại `.claude/dev/chay-cong-windows.ps1` khỏi write set.
- Bỏ phần đối chiếu hai workflow trong mục tiêu 3.
- Không thêm mục tiêu độc lập mới. Biến nhánh đích và các mutant bổ sung phục vụ mục tiêu phân loại đã có.
- S:115–117 công khai cả hai phần chuyển sang kế nhiệm.

**Đạt điều kiện thu hẹp về nội dung.** Tuy nhiên, S:50 vẫn ghi patch không áp sạch thì ra revision mới, mâu thuẫn S:84 và giới hạn không có r5.

### F07 — Hồ sơ xét lại chưa đạt Q6

Đã đọc lại trực tiếp:

- [Sổ xét lại cách làm lượt 3](https://github.com/ducthangho/tra-luat/issues/2151#issuecomment-8182688720).
- [Sổ chọn thu hẹp](https://github.com/ducthangho/tra-luat/issues/2151#issuecomment-8182689200).

Cả hai có 12 khóa khi trích riêng YAML. Sổ xét lại có đủ hai slug lượt 3. Tuy nhiên, toàn thân cả hai comment đều có chữ ký tự động sau hàng rào đóng.

Phép kiểm toàn thân với dạng một khối `yaml` duy nhất trả `False` cho cả hai. S:203 cũng thừa nhận sai khuôn.

Q6 còn quy định thời điểm đăng và `updated_at == created_at`. Không thể coi việc sửa comment cũ sau lượt này là đã phục hồi đầy đủ neo lịch sử.

## B. Bảng lớp theo ADR-0068

Nguồn lượt 1–4 lần lượt là:

- `3cbb58d4a165353fe922c72137df56ca6b4cd877`
- `9d464d8280c11337369d0a5dea93c87a9b649828`
- `3502f1f12b426c74ffd8d11a4572106ddf4e9e80`
- `15126a59260358a07f76429dceac35541b200077`

| `class_slug` | Finding | Lượt xuất hiện | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `neo-dot-bien-output-cu` | F01 | 1 | Đóng | Mọi neo dựng được, khóa dư bị bắt |
| `k2-nhan-dispatch-thay-pr` | F02 | 1–4 | **P1** | Không nhận run thiếu phép đo cần thiết, kể cả H có trước phiên bản workflow mới |
| `mien-cong-thieu-neo-tham-quyen` | F03 | 1–2 | Đóng | Đúng tác giả, đúng H/M, đúng thời điểm và phạm vi |
| `a1-cay-ky-vong-chua-cap-nhat-index` | F04 | 1 | Đóng | Tree chuẩn và bốn đối chứng khác tree |
| `thieu-do-noi-day-launcher` | F05 | 1 | Đóng | Rơi từng phụ thuộc đều đỏ tại `t2151c` |
| `nghiem-thu-lenh-va-do-phu` | F06 | 1–4 | **P2** | Lời khai khớp chính xác phép đo, bảo toàn lịch sử phạm vi chuyển đi |
| `so-xet-lai-khong-dung-khuon-q6` | F07 | 4 | **P2** | Readback toàn thân hợp lệ, đủ neo và thứ tự thời gian |

Tổng cộng **7 lớp lịch sử, 4 lớp đóng, 3 lớp mở**. Hai finding mang sang và một finding mới. Không tái mở lớp đã đóng.

### Điểm dừng

Hai chuyển tiếp liên tiếp có tỷ lệ đóng lớp dưới 50%:

| Chuyển tiếp | Tỷ lệ |
|---|---:|
| Lượt 2 → 3 | 1/3 = 33,3% |
| Lượt 3 → 4 | 0/2 = 0% |

**Chạm dừng cứng ADR-0069 Q4.4.** Áp Q3 mục 2, dừng packet cũ và tách phần còn lại sang packet kế nhiệm. Không mở r5. Các lớp đã xuất hiện từ hai lần trở lên phải được kế thừa theo Q3.

## C. Những gì đã đo và chưa đo được

### 1. Identity và patch

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2151-r1-spec` |
| `reviewed_sha` | `15126a59260358a07f76429dceac35541b200077` |
| Tree đặc tả | `c8c550f99226ef7383a706f5cf42ecf1a4dde26e` |
| Base | `a62219acf95f7f60efe40d9696d8965aea2927a8` |
| Revision/generation | 4/1 |
| SHA-256 đặc tả | `a28a3be617e035412566794c1b897310c279a1333bad3f706ed530ec4ad28d67` |
| SHA-256 patch | `476072358678cd05a0a3c9f9b98001fdcc8ff7c3eb869888045ad456373fded8` |
| Tree dự kiến sau patch | `c69623aa70d83d776d5e973b3bcab7604470673b` |
| Review Class | `sensitive`, classifier xác nhận cả ba tệp |

Dựng một cây bằng `git archive` trong thư mục tạm, dùng index riêng và Git objects gốc chỉ đọc.

`git apply --check`, `git apply --index`, `git write-tree`, `git diff --cached --check` đều rc 0.

| Tệp | Thêm | Xóa |
|---|---:|---:|
| `.github/workflows/ci.yml` | 22 | 0 |
| `ops/ci_duong_nhanh.py` | 24 | 1 |
| `ops/ci_duong_nhanh_test.py` | 112 | 16 |
| **Tổng** | **158** | **17** |

Khớp S:182, đúng write set và dưới trần ADR-0053.

### 2. Đường fail-closed

| Trường hợp | Kết quả |
|---|---|
| Sửa, xóa, đổi tên khỏi `launcher.py` | `day_du/chay` |
| Chạm `launcher_test.py` hoặc `ci.yml` | `day_du/chay` |
| Diff không đo được, lỗi nội bộ | `day_du/chay` |
| Đường dẫn xuống dòng hoặc `\` | `day_du/chay` |
| Unicode thông thường ngoài tập | `day_du/bo_qua` |
| Byte UTF-8 không hợp lệ ngoài tập | `day_du/bo_qua` |
| Byte UTF-8 không hợp lệ kèm `launcher_test.py` | `day_du/chay` |
| Diff PR rỗng | `duong_nhanh/chay`, bước nghỉ do `che_do` |
| Output phân loại rỗng | Ubuntu, fallback `day_du`, hai điều kiện cho chạy |
| PR nhãn `windows` ở đường đầy đủ | Ubuntu và Windows |
| PR từ fork | Không có nhánh phân loại riêng theo fork. Thiếu ngữ cảnh dẫn về chạy đầy đủ. Chưa đo fork thật |

`_duong_dan_sach` không từ chối mọi byte UTF-8 lỗi sau `surrogateescape`. Chưa thấy hiện tượng làm mất đường dẫn launcher hợp lệ trong cùng diff.

Nếu toàn job `chuan-bi` thất bại, các job phụ thuộc không tạo đủ check bắt buộc.

**Trong chính run PR dùng r4 và có diff thực sự chạm tập kích hoạt, chưa tìm thấy đường khiến cả hai bước nghỉ mà gate vẫn xanh.** F02 nằm ở việc lựa chọn bằng chứng giữa các run.

### 3. Hai bước cuối và provenance

- `gate` có 38 bước. Setup Python 3.11 đứng thứ 37, test đứng thứ 38.
- Hai bước cùng `if:`, không có `continue-on-error`.
- Trong 36 bước trước, chỉ bước 10 đổi nội dung liệt kê lý do nghỉ.
- Upload `gate-evidence` vẫn ở bước 25. `tl_boot smoke` vẫn ở bước 36.
- Hai lệnh pip/test khớp phiên bản hiện hành của `launcher-windows.yml`.

CPython 3.11.18 với ba biến rỗng và khi bỏ hẳn ba biến đều cho `utf8_mode=0`, stdout `utf-8`, `dont_write_bytecode=False`. `_do_bien_utf8` trả dữ liệu `""` hoặc `None` khác nhau, nhưng nội dung cảnh báo giống nhau.

| Phép đo | Kết quả |
|---|---|
| `ci_provenance.ghep_buoc`, 38 bước, hai bước cuối nghỉ và có Post | `passed`, 36 bước chạy |
| Bỏ hẳn hai bước khỏi fixture REST | `not_measured`, `a_so_buoc_rest_khac_so_buoc_yaml` |
| `gate_output_doi_chieu`, fixture V3 nguyên bản | `passed` |
| Thêm hai bước `skipped` vào job thành công | `passed` |
| Thêm job `skipped`, cập nhật tổng | `not_measured`, `co_job_skipped` |

Lập luận loại job riêng có `if:` cấp job là đúng. Workflow riêng cũng nằm ngoài năm check của `CHECK_BAT_BUOC` hiện hành.

### 4. Test tập trung

Môi trường Linux, Git 2.43.0, Python 3.12.3 và 3.11.18, PyYAML 6.0.5, jsonschema 4.26.0, actionlint 1.7.7, ShellCheck 0.12.0, Ruff 0.17.8.

| Trạng thái | Lệnh hoặc phép đo | Bằng chứng |
|---|---|---|
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | 25/25 ca A2, gồm 17 ca `y*`, từng ca rc 0 |
| `passed` | Ca bổ sung `t93`, `t94b` | 2/2, rc 0 |
| `passed` | Dựng mọi phép biến đổi `DOT_BIEN` | 765 neo, 0 hỏng, 765 tên phân biệt |
| `passed` | `chay_mot_dot_bien` cho A2 | 21/21 `GIET`, baseline rc 0, mutant rc 3 |
| `passed` | `actionlint .github/workflows/ci.yml` | rc 0, có ShellCheck |
| `passed` | `ops/lease_publish_test.py --chi-ca=` với `t161_`, `t162_`, `t33_` | Mỗi lệnh rc 0, 1/1 đạt |
| `passed` | `kiem()`, `loi_ruff_ci()`, `loi_launcher_windows()`, `loi_ci_dispatch_windows()` | 44/44, 3/3, 4/4, 3/3 |
| `passed` | `python3 -B -m unittest ops.tool_manager.test_dong_bo_ghim.A1.test_dong_bo_kho_that` | rc 0 |
| `passed` | `ruff check --no-cache --select F` hai tệp Python sửa | rc 0 |
| `passed` | `launcher_test.py --lap-ca <tên> --lan 1` | `t01`, `t152`, `r1122`, `r1474` đều 1/1, rc 0 |
| `passed` | `packet_loop.py kiem-verdict` | Bốn bản ghi lượt 1–4 hợp lệ, rc 0 |
| `skipped` | Launcher `t62`, `r484` | Đúng hai ca Windows, từng ca rc 0 nhưng 0/1 chạy |
| `failed` | Ruff trên `scripts/tl.py` | rc 1, 12 F821, tệp không đổi |
| `failed` | Phản chứng F02, F06, F07 | Kết quả nêu ở bảng finding |
| `not_run` | Các bộ nặng đầy đủ, `tl.py --selftest`, full mutant audit, Windows | Theo giới hạn review |
| `not_measured` | CI A4/A5 thật, Post thật, thời lượng và ruleset GitHub | Chưa có run mã và commit merge tương ứng |

Cây archive giới hạn theo chỉ thị thiếu `.githooks`, nên `kiem()` ban đầu chỉ thấy 42/44. Đã đối chiếu ba tệp sửa trên cây dựng sẵn `tG` bằng `cmp`, khớp từng byte, rồi đo lại đăng ký trên cây đó được 44/44.

Bốn mutant bổ sung ngoài A2 phụ thuộc `t20zo` ban đầu lỗi quyền tạo socket Unix. Chạy lại riêng với quyền thực thi được duyệt, cả bốn `GIET`.

Phép `_b4_tinh_lai` với snapshot toàn kho trả `la` trong môi trường đĩa hạn chế. Đã đo lại bằng snapshot mã tối thiểu chứa đúng blob classifier r4 với các cặp Git M/H thực của fixture. Kết quả phân loại lại ở F02 lấy từ phép đo tối thiểu này.

### 5. Đánh giá A1–A5

| Tiêu chí | Đánh giá |
|---|---|
| A1 | Tree dự kiến đúng và phân biệt được bốn đối chứng. Chưa có T thật. |
| A2 | 21 mutant chỉ định đều bị giết đúng ca đích. Chưa thấy mutant nào chỉ chết vì lỗi setup. Còn lời khai quá rộng ở F06. |
| A3 | Xác nhận 154 ca, 765 mutant, marker và đường bỏ mutant. Chưa chạy trọn. |
| A4 | Classifier trên diff packet sinh đúng dòng yêu cầu. Registry 506 ca, hàm thật sinh đúng `504/504 ca DA CHAY QUA (tong 506, bo qua 2, hong 0)` cùng hậu tố. Chưa có canary thật. |
| A5 | Push giả lập trên diff packet sinh `LAUNCHER: bo_qua vi push`. Fixture provenance xác nhận bước nghỉ không kéo tụt mốc. Chưa có M thật. |

A4 có thể đạt trên chính PR wp2151 dù phản chứng F02 vẫn tồn tại. Canary này không chứng minh bất biến cho mọi head tương lai.

### 6. Các khóa cấu trúc khác

Đã quét bằng `rg` trong `ops/`, `.claude/`, `.github/`, `scripts/`.

- Chưa tìm thấy consumer hoạt động khác bắt buộc giữ đúng năm khóa `GITHUB_OUTPUT`.
- Các bảng `KHUNG_JOB`, `KHUNG_BUOC`, `IF_BUOC_CHUAN`, `UY_NHIEM` và các ca `y*` khớp.
- Tìm thấy consumer `r1474` đã nêu ở F06.
- `.claude/dev/chay-cong-windows_test.ps1:1343` ghim `gate` là `2ac14592d704`. Tự đo B được `94eb767f58db`, sau patch được `3a220583c132`. `gate-ops` cùng là `9c12fe3b3308`, cũng lệch ghim sẵn.
- Chưa chạy PowerShell để đo trọn `t30/t32`.

### 7. Thẩm quyền và tính độc lập

Đã đọc lại [bàn giao #1967](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8143879438) và [Issue #2151](https://github.com/ducthangho/tra-luat/issues/2151). Bàn giao có lời miễn chung. Issue F vẫn ở trạng thái đề xuất. Ba comment hiện có thuộc hồ sơ review và quyết định thu hẹp.

Chưa có căn cứ ghi `owner_waived` cho H hoặc M tương lai. S:35–44 giữ đúng việc tách phạm vi miễn với dòng miễn từng cổng.

Danh tính lượt review từ `run.json`:

- Provider `openai_codex`, execution surface `codex_cli`, transport `machine`.
- Run ID `6dec7a26b079411fb1aa85477b5aa1a9`.
- Model và effort phục vụ chưa đo được qua receipt cuối run.
- Sandbox `workspace-write`, checkout được giao chỉ dùng để đọc.

HEAD, tree, hash index, diff và trạng thái tracked/untracked/ignored đầu cuối khớp. Không ghi GitHub, không push, không sửa checkout được review.

Bản ghi `verdict_lop.v1` lượt 4 đã được kiểm bằng `kiem-verdict`, lưu riêng tại `$TMPDIR/dac_ta-4.json`.

## D. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required` và patch chạm `.github/workflows/ci.yml`.

Dừng tại bước 2. `_phan_loai_windows` trả `required` trên cả commit đặc tả và cây mã dựng thử.

**Windows `required`. Full mutant audit `required` cho diff mã theo M9.** `_cham_m9` trả `False` cho riêng diff đặc tả, `True` cho cây mã.

Chưa đủ điều kiện đóng băng đặc tả. Còn một P1, hai P2 và đã chạm điều kiện dừng cứng về hội tụ của ADR-0069.

KET_LUAN: changes_requested