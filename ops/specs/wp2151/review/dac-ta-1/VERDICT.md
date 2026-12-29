# Review đặc tả wp2151 r1 — Lượt 1

**Đề nghị sửa đặc tả trước khi đóng băng.** Có 2 P1 và 4 P2 đang mở. Đáng chú ý nhất là một đột biến cũ chắc chắn làm A3 đỏ và đường `workflow_dispatch` có thể khiến K2 nhận kết quả xanh dù lượt PR cùng SHA đã đỏ.

| Thuộc tính | Đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2151-r1-spec` |
| `reviewed_sha` | `3cbb58d4a165353fe922c72137df56ca6b4cd877` |
| Tree đặc tả | `6880fa6914b72c8cb170d63e5166a80dd6cb7d0d` |
| Commit cha | `82cec991191d436ff5d2133abd31df8851af2cf5` |
| SHA-256 đặc tả | `8ce6cd22518540b0b2f8cbabb19ed40477d75c483c653d444c8f969334d967c4` |
| SHA-256 patch | `0966fd6b7fb801b582e9b0f86e066226a3312872d468283436ba741866b5a32c` |
| Tree dựng thử sau patch | `268897e1cbcea31c27229706417152e5fbd69044` |
| Revision / generation | 1 / 1, đang ở giai đoạn review đặc tả |
| Review Class | `sensitive`, kiểm bằng classifier của `lease_publish.py` |
| Reviewer | `openai_codex / codex_cli / machine`, họ model OpenAI, GPT-6 theo khai báo phiên, chưa có receipt đo model phục vụ |

## A. Bảng finding

Quy ước `S` là `ops/specs/wp2151-r1.md`, `P` là `ops/specs/wp2151/ban-ma.patch`. Dòng mã Python dưới đây tính trên cây đã áp patch.

| Mã | Mức | `class_slug` | Tệp:dòng | Sai gì và phép đo tái hiện | Cách vá theo lớp |
|---|---|---|---|---|---|
| F01 | **P1** | `neo-dot-bien-output-cu` | P:113–114, `ops/ci_duong_nhanh_test.py:6692`, S:115 | `bong_output_them_khoa_thu_sau` vẫn tìm đoạn kết thúc ngay sau `packet_loop={pl}`. Đo trên cha, baseline rc 0, mutant rc 3 đúng `t110`. Sau patch, baseline rc 0 nhưng phép biến đổi báo `HONG RuntimeError` vì tìm thấy 0 neo. Quét 755 phép biến đổi, đây là neo hỏng duy nhất. A3 chế độ đầy đủ sẽ đỏ. | Cập nhật cả đột biến thêm khóa ngoài hợp đồng sáu khóa, đổi tên cho đúng nghĩa, giữ ca đích `t110`. Đưa phép kiểm tất cả neo và đột biến hồi quy này vào A2. |
| F02 | **P1** | `k2-nhan-dispatch-thay-pr` | S:15,66–78,86,116, P:79–80, `.claude/dev/packet_loop.py:3151–3178,3784,4120` | K2 chọn run mới nhất theo workflow, head và repository, không lọc event. Dựng fixture PR đỏ trên H, K2 trả rc 12. Thêm dispatch xanh cùng H, đủ năm check, tám mảnh G5 và hai bước launcher `skipped`, K2 trả xanh, K2b trả `du`. `launcher-windows.yml` cũng không tự chạy theo dispatch của `ci.yml`. | Bảo đảm mọi run Ubuntu có thể thay thế bằng chứng PR đều chạy launcher khi thuộc diện cần chạy, hoặc yêu cầu cổng đọc đúng bằng chứng PR. Bổ sung phản chứng hai run cùng SHA. Nếu phải đổi K2 thì sửa phạm vi ở revision mới. |
| F03 | **P2** | `mien-cong-thieu-neo-tham-quyen` | S:32,117,128, `.claude/dev/packet_loop.py:4065–4087,4469–4494` | Đã đọc [bàn giao #1967](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8143879438) và [Issue #2151](https://github.com/ducthangho/tra-luat/issues/2151). Bàn giao có chỉ thị miễn chung, Issue F đang proposed và chưa có comment. Câu xác nhận khi duyệt băm đặc tả chưa đủ làm bằng chứng miễn K6/K7 cho head mã tương lai. CI hậu merge cũng có cổng và neo riêng. | Phân biệt xác nhận F thuộc phạm vi chính sách với receipt miễn từng cổng. Ghi rõ neo H, merge commit, mã cổng và điều kiện thay thế theo §10.2.3. Chưa đủ receipt thì giữ nghĩa vụ bắt buộc. |
| F04 | **P2** | `a1-cay-ky-vong-chua-cap-nhat-index` | S:38,72,92 | Sau `git apply`, chạy `git write-tree` trả `62dda6104c853eecd4a55beb8a2c2882bc11ca23`, chính là cây cha. Sau cập nhật index mới trả `268897e1…`. Quy trình A1 chưa chỉ rõ bước bắt buộc này, nên làm theo nguyên văn có thể đỏ ngay cả khi mã đúng. | Quy định dựng index sạch từ B, áp patch bằng `git apply --index` hoặc tương đương, kiểm tree và diff đầy đủ. Thử đối chứng thêm, bớt, sửa byte và đổi mode. |
| F05 | **P2** | `thieu-do-noi-day-launcher` | P:96,114,198–235,255–267, S:74–77,97 | `t2151a` gọi hàm trực tiếp. `t110` thiếu PR chạm `launcher_test.py` với `packet_loop=bo_qua` nhưng `launcher=chay`. Tôi thử bỏ riêng đường dẫn này khi `main` truyền diff hỗn hợp. Output thật đổi từ `launcher=chay` sang `launcher=bo_qua`, trong khi `t16,t17,t110,t140,t2151a,t2151b` đều rc 0. | Thêm bảng kiểm xuyên suốt `main → GITHUB_OUTPUT → if` cho từng đường dẫn kích hoạt, diff hỗn hợp, đối chứng ngoài tập và output thiếu. Khai kỳ vọng launcher độc lập với packet loop. |
| F06 | **P2** | `nghiem-thu-lenh-va-do-phu` | S:78–79,97,111–116, P:272–282,298, `.claude/dev/launcher_test.py:22051–22076,22106–22127` | A4 chỉ đòi N/N. Bộ đếm thật có thể in `1/1 ca DA CHAY QUA (tong 2, bo qua 1, hong 0)` và rc 0, đã tái hiện. Mutant rút lệnh dùng `--mot-ca t1`, launcher trả rc 2 vì cờ không tồn tại. Ngoài ra, thêm `PYTHONUTF8=1` ở job launcher tham chiếu vẫn làm `t2151b` rc 0. | A4 ghi đủ tổng, đã chạy, bỏ qua, hỏng và đối chiếu danh sách bỏ qua hợp lệ trên Ubuntu. Dùng lệnh rút gọn hợp lệ để thử. Khóa cả môi trường workflow tham chiếu nếu tiếp tục tuyên bố hai bên không trôi. |

## B. Bảng lớp — ADR-0068 Q1

Nguồn chung của sáu lớp là lượt 1, SHA `3cbb58d4a165353fe922c72137df56ca6b4cd877`.

| `class_slug` | Finding / biểu hiện | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|
| `neo-dot-bien-output-cu` | F01 · neo cũ không còn khớp | P1 | Tất cả phép biến đổi dựng được, mutant thêm khóa thứ bảy bị `t110` giết đúng lý do. |
| `k2-nhan-dispatch-thay-pr` | F02 · dispatch xanh thay PR đỏ, workflow launcher riêng không tự chạy | P1 | Fixture PR đỏ và dispatch mới hơn không được cấp đủ bằng chứng launcher. Kiểm cả dispatch hai nền và chỉ Windows. |
| `mien-cong-thieu-neo-tham-quyen` | F03 · Windows, full mutant, CI hậu merge | P2 | Readback đúng chủ kho, đúng neo, đúng phạm vi từng cổng. Comment duyệt băm đơn thuần không cấp miễn. |
| `a1-cay-ky-vong-chua-cap-nhat-index` | F04 · tree sau áp patch | P2 | Cây nguyên bản đạt, các đối chứng thay đổi nội dung và mode đều đỏ. |
| `thieu-do-noi-day-launcher` | F05 · mất đường dẫn ở điểm gọi, thiếu cặp output độc lập | P2 | Đột biến làm mất từng phụ thuộc giữa classifier và output đều bị phát hiện. |
| `nghiem-thu-lenh-va-do-phu` | F06 · mẫu số N/N, lệnh rút gọn, môi trường tham chiếu | P2 | Phát hiện bỏ ca ngoài danh sách, lệnh chạy một phần hợp lệ và môi trường tham chiếu bị đổi. |

**Tổng cộng 6 lớp, 12 biểu hiện, 0 P0, 2 P1, 4 P2, 0 P3.** Đây là lượt đầu nên chưa có bảng đối chiếu lượt trước.

## C. Bằng chứng tự đo

### 1. Tính toàn vẹn và write set

Dựng cây bằng `git archive` của commit cha trong thư mục tạm được phép, dùng index Git riêng.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git apply --check` với patch đặc tả | 0 | Áp sạch |
| `git apply` | 0 | Đúng bốn tệp |
| `git diff --numstat` | 0 | +107/-16 |
| `git diff --check` trên mã đã áp | 0 | Không lỗi |
| `git write-tree` sau cập nhật index | 0 | Khớp tree dựng thử đã ghi trên |

| Tệp | Thêm | Xóa |
|---|---:|---:|
| `.claude/dev/chay-cong-windows.ps1` | 1 | 0 |
| `.github/workflows/ci.yml` | 21 | 0 |
| `ops/ci_duong_nhanh.py` | 19 | 1 |
| `ops/ci_duong_nhanh_test.py` | 66 | 15 |
| **Tổng** | **107** | **16** |

Cả bốn đường dẫn đều được `_tinh_lop_tu_write_set` xếp `sensitive`, nằm trong trần ADR-0053.

Riêng `git diff --check HEAD^ HEAD` của commit đặc tả trả rc 2 vì khoảng trắng ngữ cảnh trong tệp patch. Chạy đúng cấu hình `core.whitespace` của `kiem_diff_check` trả rc 0. Không nâng thành finding.

### 2. Đường fail-closed

Đã dựng lịch sử Git thật trong scratch, gồm commit merge hai cha, gọi `main` và đọc `GITHUB_OUTPUT` thật.

| Tình huống | `che_do` | `launcher` | Hai bước Ubuntu |
|---|---|---|---|
| Sửa `launcher.py` | `day_du` | `chay` | Chạy |
| Sửa `launcher_test.py` | `day_du` | `chay` | Chạy |
| Sửa `ci.yml` | `day_du` | `chay` | Chạy |
| Đổi tên launcher sang `ops/land/` | `day_du` | `chay` | Chạy |
| Xóa launcher | `day_du` | `chay` | Chạy |
| Tên chứa xuống dòng | `day_du` | `chay` | Chạy |
| Merge SHA không đọc được | `day_du` | `chay` | Chạy |
| Hồ sơ Unicode hợp lệ | `duong_nhanh` | `bo_qua` | Nghỉ |
| Mã ngoài tập kích hoạt | `day_du` | `bo_qua` | Nghỉ |
| Diff PR rỗng | `duong_nhanh` | `chay` | **Nghỉ** |
| Push bình thường | `day_du` | `bo_qua` | Nghỉ |
| Dispatch `day_du` | `day_du` | `bo_qua` | **Nghỉ** |

Các kết quả chạy/nghỉ được suy từ điều kiện YAML đã đọc, chưa chạy trên GitHub runner.

- Khi bước phân loại hỏng và output rỗng, `che_do` mặc định `day_du`, điều kiện `launcher != 'bo_qua'` đúng.
- Nếu cả job `chuan-bi` hỏng, job phụ thuộc không tạo đủ context Ubuntu thành công.
- PR từ fork dùng cùng phép đo SHA. Thiếu object dẫn về `day_du/chay`. Chưa đo fork trên GitHub thật.
- Nhãn `windows` vẫn giữ Ubuntu trong ma trận PR đầy đủ.
- Diff rỗng cho thấy `launcher=chay` chưa đủ bảo đảm bước chạy. `che_do` có quyền phủ quyết. Tuy nhiên không tìm được diff thật chạm một trong ba tệp mà classifier nguyên bản xuất `duong_nhanh`.

**Trả lời trực tiếp:** Trong chính run `pull_request` với classifier nguyên bản và diff đo được, chưa tìm thấy trường hợp chạm launcher mà cả hai bước nghỉ và gate xanh. Ở cấp lựa chọn bằng chứng trước merge, đã tái hiện trường hợp K2 nhận dispatch xanh thay PR đỏ ở F02. Chưa đo việc GitHub ruleset thực tế có cho merge trong tình huống ấy hay không.

### 3. Hai bước cuối, môi trường và provenance

- Job `gate` có 38 bước YAML. Hai bước mới đúng vị trí 37 và 38, cùng `if`, không có `continue-on-error`.
- Bước 13 cài Python 3.11 phục vụ biên dịch với `update-environment: false`. Bước 37 cài lại 3.11 để dùng làm Python mặc định cho bước 38.
- Hai lệnh pip và launcher khớp nguyên văn với `launcher-windows.yml`.
- Bước tải `gate-evidence` ở vị trí 25. Hai bước mới đứng sau bước này và `tl_boot smoke`. Không thấy thay đổi làm mất evidence đã tạo. Các bước Post của Actions vẫn nằm sau hai bước khai báo cuối.
- Trên CPython 3.11.18, đặt rỗng và không đặt ba biến đều cho `utf8_mode=0`, stdout `utf-8`, `dont_write_bytecode=False`. Hàm `_do_bien_utf8` vẫn phân biệt `None` và `""` trong dữ liệu trả về, nhưng cảnh báo giống nhau.

Đối chứng provenance bằng fixture cho kết quả sau.

| Phép đo | Kết quả |
|---|---|
| `ci_provenance.ghep_buoc` với 38 bước, hai bước cuối skipped và có Post | `passed`, 36 bước chạy trong fixture |
| `gate_output_doi_chieu` fixture V3 nguyên bản | `passed` |
| Thêm hai bước skipped vào job thành công | `passed` |
| Thêm một **job** skipped với tổng số tương ứng | `not_measured`, `co_job_skipped` |

Lập luận loại phương án job riêng là đúng. Lập luận loại workflow riêng cũng đúng về tập `CHECK_BAT_BUOC` hiện tại, gồm năm check Ubuntu của `ci.yml`. F02 là giới hạn còn lại của chính cơ chế chọn run.

### 4. Test và đột biến

Môi trường Linux, Git 2.43.0, Python 3.12.3, PyYAML 6.0.5, jsonschema 4.26.0, actionlint 1.7.7, ShellCheck 0.12.0.

| Trạng thái | Lệnh / phép đo | Bằng chứng |
|---|---|---|
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | 24/24 ca A2, gồm 17 ca `y*`, từng ca rc 0 |
| `passed` | Cùng lệnh cho 12 ca bổ sung `t54,t117,t118,t140,t141,t143,t94d,t96,t98,t98b,t98c,t99` | 12/12 rc 0 |
| `passed` | `actionlint .github/workflows/ci.yml` | rc 0, có ShellCheck |
| `passed` | `python3 -B ops/lease_publish_test.py --chi-ca=` với `t161_`, `t162_`, `t33_` | Từng lệnh rc 0, 1/1 đạt |
| `passed` | `loi_ruff_ci()` và `test_dong_bo_ghim.A1.test_dong_bo_kho_that` | 3/3 hợp đồng Ruff, đồng bộ ghim rc 0 |
| `passed` | `chay_mot_dot_bien` cho đúng 10 đột biến mới | 10/10 `GIET`, baseline rc 0 và mutant rc 3 |
| `failed` | `chay_tap_dot_bien` cho `bong_output_them_khoa_thu_sau` | 0/1, `HONG`, F01 |
| `failed` | `python3.11 -B .claude/dev/launcher_test.py --lap-ca r1122_khong_assert_tran_trong_ca --lan 1` | rc 1, thừa `r2118_run_bam`, xác nhận lý do phụ thuộc #2138 |
| `not_measured` | `python3 -B .claude/dev/ci_dang_ky_test.py` | Đã in 44/44, Launcher Windows 4/4 và Ruff CI 3/3. Dừng phần phản chứng nặng, rc 130. Không tính cả lệnh đạt. |
| `not_measured` | Bốn mutant cũ về loại tệp đặc biệt được chọn thêm do trùng tiền tố `la_` | Sandbox chặn `socket.bind`, baseline rc 4. Không tính vào 10 mutant mới. |
| `not_run` | Full `ci_duong_nhanh_test`, full `launcher_test`, `tl.py --selftest`, bare Ruff lint, Windows và full mutant audit | Theo phạm vi review đặc tả và giới hạn chạy bộ nặng |
| `skipped` | Hai bước trên push | Chỉ mô phỏng và kiểm cấu trúc, chưa có run thật |

**Về lý do giết đột biến:** cả 10 mutant mới đều bị đúng ca đích phát hiện. Riêng `la_yml_rut_lenh_test`, `t2151b` giết vì chuỗi lệnh lệch, đúng tính chất so sánh tĩnh. Tuy nhiên lệnh mutant không thực sự chạy một phần suite. Tôi đã thử đối chứng bằng `--lap-ca t01_workspace_khong_phai_repo --lan 1`, lệnh hợp lệ rc 0, ca `t2151b` vẫn bắt được với rc 3.

### 5. Quét các khóa cấu trúc khác

Đã dùng `rg` trên `ops/`, `.claude/`, `.github/`, `scripts/` và kiểm các consumer liên quan.

- Điểm bỏ sót xác định được là neo mutant cũ ở F01.
- `chay-cong-windows_test.ps1:1342–1413` còn khóa dấu vân job. Dấu vân `gate` ghim `2ac14592d704`, trên cha là `94eb767f58db`, sau patch là `3a220583c132`. Cả hai cây đều lệch cùng một mục job. Dòng `KHÔNG CHẠY` mới ghi đúng hai tên bước. Chưa chạy PowerShell để xác nhận toàn bộ `t30/t32`.
- Không tìm thấy consumer đang hoạt động khác bắt buộc `GITHUB_OUTPUT` của classifier phải có đúng năm khóa.
- A4 và A5 chưa đo được trên runner thật. A4 cần đọc riêng log `chuan-bi` và `gate`, đối chiếu cùng run/attempt, phân biệt bước YAML cuối với Post.

Checkout được giao vẫn sạch. HEAD, tree, hash index và băm nội dung tệp tracked đầu/cuối khớp. Tất cả cây thử nằm ngoài repository được review. Sandbox thực tế là `workspace-write`, tôi chỉ dùng checkout được giao để đọc, không push hay ghi GitHub.

## D. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required`. Patch còn chạm `.github/workflows/ci.yml` và `.claude/dev/chay-cong-windows.ps1`.

Dừng tại bước 2. Đã gọi trực tiếp `_phan_loai_windows` trên cả commit đặc tả và cây mã dựng thử, cả hai trả `required`.

**Windows `required`. Full mutant audit `required` cho diff mã theo M9.** `_cham_m9` trả `False` cho riêng commit tài liệu và `True` cho patch mã. Chưa có đủ bằng chứng miễn đúng neo cho F.

Cần revision sửa các lớp trên trước khi đóng băng và cấp lease. Chưa đủ điều kiện merge.

KET_LUAN: changes_requested