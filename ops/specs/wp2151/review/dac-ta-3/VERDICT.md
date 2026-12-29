## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đọc verdict lượt 2, hai bản ghi `verdict_lop`, bảng `hinh_dang_ke_thua` và tự kiểm trên cây dựng từ patch r3.

| Mã | `class_slug` | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F02 | `k2-nhan-dispatch-thay-pr` | **VÁ HỜ** | Phản chứng đổi tên phía master của r2 đã đóng. Tuy nhiên, hai PR cùng head nhưng khác nhánh đích vẫn cho phép K2 nhận run xanh có hai bước launcher `skipped`. K2 trả rc 0, K2b trả `du`. |
| F03 | `mien-cong-thieu-neo-tham-quyen` | **ĐÃ VÁ THẬT** | R3 tách H trước merge và M sau merge. Đã kiểm bộ đọc comment với đúng neo, sai neo, sai tác giả và lời miễn chung. Không còn phụ thuộc vòng. |
| F06 | `nghiem-thu-lenh-va-do-phu` | **VÁ HỜ** | Hai mutant workflow tham chiếu của r2 đã bị giết. Tuy nhiên, chuyển `setup-python` xuống sau bước test hoặc cài thêm Python 3.12 trước test vẫn qua `t2151b`, rc 0. |
| F01 | `neo-dot-bien-output-cu` | Không hồi quy | 764/764 phép biến đổi dựng được, 764 tên phân biệt. Mutant khóa thứ bảy bị `t110` giết đúng lý do. |
| F04 | `a1-cay-ky-vong-chua-cap-nhat-index` | Không hồi quy | `git apply --index` và `git write-tree` cho tree chuẩn. Bốn đối chứng thêm, xóa, sửa nội dung và đổi mode đều sinh tree khác. |
| F05 | `thieu-do-noi-day-launcher` | Không hồi quy | `t2151c` baseline rc 0. Tự làm rơi lần lượt từng đường dẫn trong ba phụ thuộc tại `main`, cả ba đều rc 3 đúng ca đích. |

**Tỷ lệ đóng lớp lượt 2 → 3 là 1/3, tương đương 33,3%.** Còn một P1 và một P2. Chưa đủ điều kiện approve theo ADR-0060 M1.

## A. Bảng finding

Quy ước S là `ops/specs/wp2151-r3.md`, C là `ops/ci_duong_nhanh.py`, T là `ops/ci_duong_nhanh_test.py`, L là `.claude/dev/packet_loop.py`. Dòng mã tính trên cây đã áp patch.

| Mã | Mức | `class_slug` | Tệp:dòng | Sai gì và phép đo | Cách vá theo lớp |
|---|---|---|---|---|---|
| F02 | **P1** | `k2-nhan-dispatch-thay-pr` | S:15,88–92,101 · C:430–441 · L:3168–3178,3784–3789,4133–4144 | K2 và K2b chọn run mới nhất cùng workflow, kho và head. Hai PR cùng head nhưng khác base có thể cho kết quả phân loại launcher khác nhau. Fixture PR đích đỏ, PR khác xanh và nghỉ launcher vẫn được K2 nhận. | Ràng buộc bằng chứng với đúng PR và ngữ cảnh merge cần kiểm. Bổ sung ca hai PR cùng H khác base, cùng các ca dispatch và master tiến lên. Nếu sửa K2 thì cần phạm vi được cấp riêng. |
| F06 | **P2** | `nghiem-thu-lenh-va-do-phu` | S:93–94,112–139 · T:5829–5845 | `t2151b` kiểm các bước qua dictionary theo tên, không kiểm thứ tự và tính duy nhất của bước chọn Python bên tham chiếu. Nhiều workflow hợp lệ làm sai môi trường thực thi vẫn qua ca này. | Kiểm danh sách bước theo thứ tự, duy nhất, kiểm trực tiếp mọi bước có `env`, và kiểm quan hệ setup → pip → test. Thêm đối chứng đổi thứ tự, setup thứ hai, trùng tên và điều kiện cấp job. |

### F02 — K2 còn nhận bằng chứng từ PR khác

Đã dựng lịch sử Git trong scratch, dùng chính tree r3 và giữ điều kiện tổ tiên EOL.

1. Từ master M, tạo commit Y sửa `.claude/dev/launcher.py`.
2. Tạo H từ Y, thêm `docs/shared.md`.
3. Tạo nhánh đích khác từ Y, thêm `docs/next.md`.
4. Đo hai PR cùng H, lần lượt vào M và nhánh đích khác.

| Ngữ cảnh | Diff đo được | `che_do` | `launcher` |
|---|---|---|---|
| PR vào master | `launcher.py`, `docs/shared.md` | `day_du` | `chay` |
| PR vào nhánh khác | `docs/shared.md` | `day_du` | `bo_qua` |

Head fixture là `29dd2bd0286f7e4fbd5fcb8ed2776b8d237361e7`.

Gọi trực tiếp `_kiem_ci` và `_b4_che_do` với hai run có số PR và base khác nhau, cùng H, đủ năm check Ubuntu và tám mảnh G5.

| Fixture | K2 | K2b |
|---|---:|---|
| Chỉ có run 100 của PR đích đỏ | 12 | `du` |
| Thêm run 101 của PR khác xanh, hai bước launcher nghỉ | **0** | **`du`** |

`ci.yml:10–13` nhận `pull_request` không giới hạn nhánh đích. K2b gặp `du` thì trả về ngay, không tính lại diff của PR đích.

**Phản chứng dispatch của r2 đã đóng.** Dựng lại trường hợp master đổi `old_test.py` thành `launcher_test.py`, PR sửa tên cũ, cả PR và dispatch `tu_dong` đều cho `day_du/chay`. Dispatch ép `day_du` cũng chạy.

| Đối chứng bổ sung | Kết quả |
|---|---|
| Dispatch chỉ Windows | K2 rc 12 do thiếu check Ubuntu |
| Dispatch đầy đủ xanh | K2 rc 0, K2b `du`, launcher chạy |
| Dispatch đầy đủ đỏ | K2 rc 12 |
| Dispatch nhanh, master đổi tên từ đường dẫn hồ sơ sang launcher | K2 rc 0, K2b `khac`, `_b4_tinh_lai` trả `khong_giam`, bị chặn |
| Master đã nhận commit sửa launcher, H còn thay đổi ngoài tập | Dispatch đầy đủ vẫn `chay` |

Rủi ro khi vá là loại nhầm một dispatch hợp lệ hoặc làm mất khả năng kiểm PR từ fork. Cần đối chứng dương cho đúng PR, đúng head và đúng attempt.

Đây là bằng chứng về hành vi cổng máy trong kho. Chưa chứng minh ruleset GitHub thực tế cho merge trong tình huống hai PR.

### F03 — Thẩm quyền miễn

Đã đọc lại [bàn giao #1967](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8143879438) và [Issue #2151](https://github.com/ducthangho/tra-luat/issues/2151). Bàn giao có lời miễn chung. Issue F vẫn là đề xuất và tại thời điểm đọc chưa có comment.

| Readback giả lập | Kết quả |
|---|---|
| Chủ kho chỉ ghi miễn F | Không khớp K6, K7 hay D2 |
| `windows: H mien` và `full_mutant_audit: H mien` | Khớp hai dòng trước merge |
| `mien_cong: M D2 — lý do` | Khớp D2 trên M, không khớp trên H |
| Sai tác giả | Bị từ chối |

S:34–45 đã tách đúng phạm vi chính sách, thời điểm và neo từng cổng. Nghĩa vụ A5 vẫn còn. Chưa có căn cứ ghi `owner_waived` cho H hoặc M tương lai.

### F06 — Ca kiểm workflow tham chiếu vẫn bỏ lọt thay đổi

Đã dựng từng biến thể riêng của `launcher-windows.yml` trong scratch.

| Biến thể | actionlint | `loi_launcher_windows()` | `t2151b` |
|---|---:|---:|---:|
| Nguyên bản | 0 | 4/4 | 0 |
| Chuyển `setup-python` xuống sau test chung | 0 | 4/4 | **0** |
| Thêm bước có tên riêng, cài Python 3.12 sau setup chuẩn | 0 | 4/4 | **0** |
| Đổi điều kiện cấp job làm mất lượt chạy thông thường trên push | 0 | 4/4 | **0** |
| Bước mang `env` có tên trùng bước phía sau | 0 | 4/4 | **0** |
| Cùng `env`, tên bước không trùng | 0 | 4/4 | 3 |

Hai đối chứng đầu làm mất bảo đảm Python 3.11 khi lệnh test thực sự chạy. Đối chứng trùng tên bác trực tiếp lời khai S:94 rằng không bước nào có `env`. T:5832 đã ghi đè bước trước khi T:5842 duyệt `lw.values()`.

Các mutant `la_lw_python_khac` và `la_lw_test_chi_windows` của r3 đều bị giết đúng lý do. Phần còn thiếu là kiểm thứ tự và toàn bộ danh sách bước.

Khi vá, tránh khóa toàn bộ thân các bước công cụ không liên quan. Giữ phạm vi kiểm ở những khai báo có thể thay đổi interpreter, lệnh, môi trường và điều kiện chạy tham chiếu.

## B. Bảng lớp theo ADR-0068

Nguồn các lượt review đặc tả:

- Lượt 1 — `3cbb58d4a165353fe922c72137df56ca6b4cd877`.
- Lượt 2 — `9d464d8280c11337369d0a5dea93c87a9b649828`.
- Lượt 3 — `3502f1f12b426c74ffd8d11a4572106ddf4e9e80`.

| `class_slug` | Finding và biểu hiện | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|
| `neo-dot-bien-output-cu` | F01 · neo output | Đóng | 764 neo hợp lệ, mutant khóa thứ bảy bị giết |
| `k2-nhan-dispatch-thay-pr` | F02 · run thay thế khác ngữ cảnh PR | **P1** | PR đỏ không được thay bởi run cùng H thiếu phép đo launcher của PR đích |
| `mien-cong-thieu-neo-tham-quyen` | F03 · miễn Windows, mutant, hậu merge | Đóng | Parser đúng tác giả, đúng H/M và đúng trình tự |
| `a1-cay-ky-vong-chua-cap-nhat-index` | F04 · tree nghiệm thu | Đóng | Tree chuẩn khớp, bốn đối chứng đều khác |
| `thieu-do-noi-day-launcher` | F05 · diff qua `main`, output và điều kiện | Đóng | Làm rơi từng đường dẫn đều bị `t2151c` bắt |
| `nghiem-thu-lenh-va-do-phu` | F06 · interpreter, thứ tự, điều kiện và môi trường tham chiếu | **P2** | Mọi đối chứng sai môi trường thực thi phải đỏ đúng chốt |

Tổng cộng sáu lớp lịch sử, bốn lớp đóng, hai lớp mở với hai finding mang sang. Không phát sinh lớp mới hoặc tái mở lớp đã đóng.

**Điểm dừng bắt buộc.** F02 và F06 cùng xuất hiện ở ba lượt. Theo ADR-0068 Q1.7 và ADR-0069 Q4, phiên giữ việc phải dừng vá, xét lại cách làm và ghi `xet_lai_cach_lam` neo lượt 3 cho cả hai lớp.

R3 đã chạm trần ba revision đặc tả của ADR-0069 Q2. Nếu tiếp tục, áp Q3 bằng cách thu hẹp revision thứ tư đúng điều kiện hoặc tách packet kế nhiệm. Hai tỷ lệ chuyển tiếp là 50% và 33,3%, chưa thỏa điều kiện hai lượt liên tiếp dưới 50%.

## C. Những gì đã đo và chưa đo được

### 1. Identity và phạm vi

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2151-r1-spec` |
| `reviewed_sha` | `3502f1f12b426c74ffd8d11a4572106ddf4e9e80` |
| Tree đặc tả | `6ce9024b7db1740b67e94956cd8dec211abef4cd` |
| Base | `a62219acf95f7f60efe40d9696d8965aea2927a8` |
| Revision/generation | 3/1 |
| SHA-256 đặc tả | `bcf99fb2010a63f90c099930330236c2f2c3873e3a2f03144cb33aff9df9e6f1` |
| SHA-256 patch | `7277802125236f2c678abc34802fa023357e59b84f22a19201098808637587c8` |
| Tree sau patch | `c04a96e05d4d1819a732ce8e8f682eefbb8ed94e` |
| Review Class | `sensitive`, classifier xác nhận cả bốn tệp |

`git apply --check`, `git apply --index`, `git write-tree`, `git diff --check` đều rc 0 trên bản sao tạm.

| Tệp | Thêm | Xóa |
|---|---:|---:|
| `.claude/dev/chay-cong-windows.ps1` | 1 | 0 |
| `.github/workflows/ci.yml` | 21 | 0 |
| `ops/ci_duong_nhanh.py` | 20 | 1 |
| `ops/ci_duong_nhanh_test.py` | 105 | 14 |
| **Tổng** | **147** | **15** |

Khớp S:167 và write set. Dựng lại r2 được tree `c9ebe39eb96dcdc3348125693cba624521ad39b0`. R2 và r3 chỉ khác hai tệp Python như S:161 khai.

### 2. Đường fail-closed

| Trường hợp | Kết quả |
|---|---|
| PR sửa, đổi tên hoặc xóa `launcher.py` | `day_du/chay` |
| PR sửa `launcher_test.py` hoặc `ci.yml` | `day_du/chay` |
| SHA thiếu, diff không đo được, lỗi nội bộ | `day_du/chay` |
| Đường dẫn chứa xuống dòng hoặc `\` | `day_du/chay` |
| Đường dẫn Unicode thông thường ngoài tập | `day_du/bo_qua` |
| Diff PR rỗng | `duong_nhanh/chay`, hai bước nghỉ do điều kiện `che_do` |
| PR toàn hồ sơ | `duong_nhanh/bo_qua` |
| Push master chạm launcher | `day_du/bo_qua` |
| Dispatch nhanh | Output `chay`, hai bước nghỉ do `che_do` |

Một đường dẫn chứa byte UTF-8 không hợp lệ được giải mã bằng `surrogateescape` và có thể được `_duong_dan_sach` chấp nhận. Đã đo riêng `docs/\xff` cho `bo_qua`. Không thấy cơ chế này làm mất đường dẫn launcher hợp lệ trong cùng tập diff.

Khi bước phân loại hỏng và output rỗng, fallback `day_du` cùng điều kiện `launcher != 'bo_qua'` giữ hai bước chạy trên Linux. Nếu toàn job `chuan-bi` hỏng, job phụ thuộc không tạo đủ context bắt buộc.

PR nhãn `windows` vẫn có Ubuntu. Không có nhánh riêng bỏ launcher theo nguồn fork trong classifier hoặc điều kiện hai bước. Chưa chạy PR fork thật.

**Trong chính run PR có diff chạm launcher, chưa tìm thấy đường đồng thời nghỉ hai bước và xanh với classifier nguyên bản.** Còn đường nhận nhầm bằng chứng giữa các run tại F02.

### 3. Cấu trúc job và provenance

- Job `gate` có 38 bước. Hai bước mới ở vị trí 37 và 38, cùng `if`, không có `continue-on-error`.
- Bước 13 cài Python 3.11 với `update-environment: false`. Bước 37 chọn Python 3.11 cho bước 38.
- Hai lệnh pip và launcher khớp nguyên văn workflow tham chiếu.
- `gate-evidence` ở bước 25, `tl_boot smoke` ở bước 36. Hai bước mới không thay thứ tự hay điều kiện các bước trước.
- CPython 3.11.18 với ba biến rỗng và khi bỏ hẳn ba biến đều cho `utf8_mode=0`, stdout `utf-8`, `dont_write_bytecode=False`. `_do_bien_utf8` phân biệt `""` với `None` trong dữ liệu trả về, nội dung cảnh báo giống nhau.

| Fixture | Kết quả |
|---|---|
| `ci_provenance.ghep_buoc`, 38 bước, hai bước cuối nghỉ, có Post | `passed`, 36 bước chạy |
| Bỏ hẳn hai bước khỏi dữ liệu REST | `not_measured`, `a_so_buoc_rest_khac_so_buoc_yaml` |
| `gate_output_doi_chieu` V3 nguyên bản | `passed` |
| Thêm hai bước `skipped` vào `buoc` của job thành công | `passed` |
| Thêm job `skipped`, cập nhật tổng | `not_measured`, `co_job_skipped` |

Lập luận loại job mới có `if` cấp job đúng. Workflow riêng cũng không thuộc năm check của `CHECK_BAT_BUOC` hiện hành. Chưa xác minh ruleset trực tiếp bằng GitHub.

### 4. Test tập trung

Môi trường Linux, Git 2.43.0, Python 3.12.3 và 3.11.18, PyYAML 6.0.5, jsonschema 4.26.0, actionlint 1.7.7, ShellCheck 0.12.0, Ruff 0.17.8.

| Trạng thái | Lệnh hoặc phép đo | Bằng chứng |
|---|---|---|
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | 25/25 ca A2, gồm 17 ca `y*`, từng ca rc 0 |
| `passed` | Cùng lệnh, ca bổ sung | 20/20 rc 0 |
| `passed` | Dựng toàn bộ `DOT_BIEN` | 764 neo, 0 hỏng, 764 tên phân biệt |
| `passed` | `chay_mot_dot_bien` cho A2 | 20/20 `GIET`, baseline rc 0, mutant rc 3 |
| `passed` | `actionlint .github/workflows/ci.yml` | rc 0, có ShellCheck |
| `passed` | `python3 -B ops/lease_publish_test.py --chi-ca=` với `t161_`, `t162_`, `t33_` | Mỗi lệnh rc 0, 1/1 đạt |
| `passed` | `kiem()`, `loi_ruff_ci()`, `loi_launcher_windows()`, `loi_ci_dispatch_windows()` | 44/44, 3/3, 4/4, 3/3 |
| `passed` | `python3 -B -m unittest ops.tool_manager.test_dong_bo_ghim.A1.test_dong_bo_kho_that` | rc 0 |
| `passed` | Ruff `--no-cache --select F` trên hai tệp Python sửa | rc 0 |
| `passed` | Python 3.11, `launcher_test.py --lap-ca <tên> --lan 1` | `t01`, `t152`, `r1122` đều 1/1, rc 0 |
| `skipped` | Cùng lệnh cho `t62`, `r484` | Mỗi ca rc 0, 0/1 chạy qua, đúng lý do Windows |
| `failed` | Bare Ruff `--select F scripts/tl.py` | rc 1, 12 F821 trên tệp không đổi |
| `failed` | Đối chứng độc lập F02, F06 | K2 nhận nhầm run và `t2151b` bỏ lọt |
| `not_run` | Trọn `ci_dang_ky_test.py`, `ci_duong_nhanh_test.py`, `launcher_test.py`, `tl.py --selftest`, full mutant audit, Windows | Giữ giới hạn review đặc tả |
| `not_measured` | Canary A4, A5, thời lượng, Post thật và ruleset | Chưa có PR mã và commit merge tương ứng |

Bốn mutant bổ sung ngoài A2 dùng `t20zo` ban đầu gặp `PermissionError` khi tạo socket Unix trong sandbox. Đã chạy lại riêng bốn mutant trong scratch với quyền thực thi được duyệt, cả bốn trả `GIET`.

### 5. Nghiệm thu A1–A5

| Tiêu chí | Đánh giá |
|---|---|
| A1 | Đạt trên cây dựng thử, phân biệt được cả bốn đối chứng. |
| A2 | Các ca và 20 mutant được chỉ định đều có hiệu lực. Còn thiếu độ phủ F06. Chưa chạy trọn bộ đăng ký. |
| A3 | R3 đã yêu cầu đúng marker và cấm bỏ mutant. Xác nhận 154 ca, 764 mutant. `t94b` kiểm được đường bỏ mutant vẫn trả rc 0. Chưa chạy trọn. |
| A4 | Registry launcher có 506 ca. Hàm thật sinh đúng dòng `504/504 ca DA CHAY QUA (tong 506, bo qua 2, hong 0) - KHONG DU: 2 ca BO QUA, chua do gi`. Hai ca Windows được xác minh riêng. Chưa có run PR thật. |
| A5 | Có thể kiểm bằng log, kết luận từng bước và từng job. Fixture provenance ủng hộ lựa chọn hai bước cuối. Chưa có push M thật. |

`la_khong_do_duoc_thi_bo_qua` bị `t2151a` bắt tại dispatch với `None` và `t2151c` bắt tại PR không đo được diff. `la_main_rot_mot_duong` bị bắt tại PR có `ops/land/x.yaml` cùng `launcher_test.py`. Không thấy mutant A2 nào chỉ chết vì lỗi setup.

### 6. Quét các khóa cấu trúc khác

Đã dùng `rg` trên `ops/`, `.claude/`, `.github/`, `scripts/` để tìm consumer của `ci.yml`, `GITHUB_OUTPUT`, `packet_loop=` và các bảng khóa liên quan.

- Chưa tìm thấy consumer đang hoạt động khác bắt buộc classifier giữ đúng năm khóa.
- Các bảng `KHUNG_JOB`, `KHUNG_BUOC`, `IF_BUOC_CHUAN`, `UY_NHIEM` và các ca `y*` khớp.
- `.claude/dev/chay-cong-windows_test.ps1:1343–1413` vẫn ghim `gate` là `2ac14592d704`. Đo trên B được `94eb767f58db`, sau patch được `3a220583c132`. `gate-ops` cùng là `9c12fe3b3308` ở hai cây, cũng lệch ghim sẵn.
- Tập khóa môi trường của các job `gate*` giữ nguyên 28 khóa. Dòng `KHÔNG CHẠY` mới có đủ tên hai bước. Chưa chạy PowerShell để xác nhận trọn `t30/t32`.

### 7. Tính độc lập

- Provider `openai_codex`, execution surface `codex_cli`, transport `machine`, xác minh từ `run.json`.
- Run ID `e2c255e23dc34d909846035e62e0cf98`.
- Model và effort phục vụ theo receipt cuối run là `KHONG_DO_DUOC` tại thời điểm review.
- Sandbox `workspace-write`. Checkout được giao chỉ dùng để đọc. Các fixture, cây patch và mutant nằm trong scratch được cấp.
- HEAD, tree, hash index, diff, trạng thái tracked/untracked/ignored đầu và cuối khớp. `.codex/` là thư mục ignored đã có từ đầu. Không ghi GitHub, không push.

## D. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required`. Patch còn chạm `.github/workflows/ci.yml` và `.claude/dev/chay-cong-windows.ps1`.

Dừng tại bước 2. `_phan_loai_windows` trả `required` trên cả commit đặc tả và cây mã dựng thử.

**Windows `required`. Full mutant audit `required` cho diff mã theo M9.** `_cham_m9` trả `False` cho riêng diff đặc tả, `True` cho cây mã. Chưa có receipt miễn neo H hoặc M cho F.

Chưa đủ điều kiện đóng băng đặc tả. F02 và F06 cần được xử lý theo checkpoint và trần revision nêu trên.

KET_LUAN: changes_requested