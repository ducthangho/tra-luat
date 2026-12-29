## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đọc verdict lượt 1, `dac_ta-1.json`, bảng `hinh_dang_ke_thua` và kiểm lại trên cây r2 sau khi áp patch.

| Mã | `class_slug` | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `neo-dot-bien-output-cu` | **ĐÃ VÁ THẬT** | Dựng được 758/758 phép biến đổi, không có neo hỏng. `bong_output_them_khoa_thu_bay` bị `t110` giết, baseline rc 0, mutant rc 3. |
| F02 | `k2-nhan-dispatch-thay-pr` | **VÁ HỜ** | Dispatch trực tiếp chạm launcher đã ra `chay`. Tuy nhiên, dựng lịch sử Git có đổi tên phía master cho thấy PR ra `chay`, dispatch cùng head ra `bo_qua`. Fixture K2 nhận lượt xanh mới hơn, K2b trả `du`. |
| F03 | `mien-cong-thieu-neo-tham-quyen` | **VÁ SINH LỖI MỚI** | Đã tách đúng cú pháp miễn H và M. Tuy nhiên S:37 đòi có cả commit merge M trước khi viết các dòng miễn, tạo phụ thuộc vòng cho K6/K7 trước merge. Kiểm trực tiếp bộ đọc comment xác nhận hai loại neo độc lập. |
| F04 | `a1-cay-ky-vong-chua-cap-nhat-index` | **ĐÃ VÁ THẬT** | `git apply --index` rồi `git write-tree` trả đúng `c9ebe39eb96dcdc3348125693cba624521ad39b0`. Bốn đối chứng thêm tệp, xóa tệp, sửa byte và đổi mode đều sinh tree khác. |
| F05 | `thieu-do-noi-day-launcher` | **ĐÃ VÁ THẬT** | `t2151c` baseline rc 0. Đột biến làm rơi lần lượt từng đường dẫn trong ba phụ thuộc ở điểm gọi `main` đều rc 3, đúng ca và đúng nguyên nhân. |
| F06 | `nghiem-thu-lenh-va-do-phu` | **VÁ HỜ** | Lệnh rút gọn hợp lệ và thay đổi `env` đã bị bắt. Tuy nhiên đổi Python Ubuntu của workflow tham chiếu thành 3.12 hoặc cho bước test tham chiếu chỉ chạy Windows vẫn qua `t2151b`, rc 0. |

**Tỷ lệ đóng lớp 3/6 = 50%.** Còn 1 P1 và 2 P2. Chưa đạt điều kiện approve theo ADR-0060 M1.

## A. Bảng finding

Quy ước S là `ops/specs/wp2151-r2.md`, C là `ops/ci_duong_nhanh.py`, T là `ops/ci_duong_nhanh_test.py`, L là `.claude/dev/packet_loop.py`. Dòng mã tính trên cây đã áp patch.

| Mã | Mức | `class_slug` | Tệp:dòng | Sai gì, phép đo tái hiện | Cách vá theo lớp |
|---|---|---|---|---|---|
| F02 | **P1** | `k2-nhan-dispatch-thay-pr` | S:87–91, C:171–219,277–311,430–441, L:3151–3178,3784 | PR đo cả thay đổi trên cây merge. Dispatch tự động đo từ merge-base của nhánh mặc định tới head. Hai tập đường dẫn có thể khác nhau. Đã dựng phản chứng Git thật và fixture K2 nhận xanh khi launcher bị nghỉ. | Bảo đảm mọi dispatch Ubuntu có thể thay bằng chứng PR đều đo launcher. Phương án đơn giản trong write set hiện tại là bắt chạy launcher trên dispatch Ubuntu, xử lý cả điều kiện `che_do`. Nếu cần giữ tối ưu dispatch thì phải chứng minh đúng ngữ cảnh merge hoặc sửa hợp đồng K2 trong revision thích hợp. |
| F03 | **P2** | `mien-cong-thieu-neo-tham-quyen` | S:34–45,154, L:3550–3570,4065–4087,4469–4494 | S:37 viết rằng các dòng miễn chỉ viết được khi có H **và** M. Trong khi K6/K7 xét trước merge, lúc đó chưa thể có M. Đã kiểm parser nhận miễn Windows/full mutant trên H độc lập với miễn D2 trên M. | Tách thời điểm nhận miễn. Trước merge dùng H cho từng nghĩa vụ Windows và full mutant. Sau merge dùng M cho đúng mã D cần miễn. Giữ readback, phạm vi, hạn, điều kiện thay thế và kết quả thực tế riêng. |
| F06 | **P2** | `nghiem-thu-lenh-va-do-phu` | S:93,111–135, T:5791–5804,5827–5840,6785,6930–6998 | `t2151b` chỉ kiểm hậu tố biểu thức Python và chuỗi `run`. Hai đột biến hợp lệ làm Ubuntu dùng 3.12 hoặc bỏ bước test trên Ubuntu đều qua. `la_khong_do_duoc_thi_bo_qua` bị ca đích giết trước tiên vì `set()` thay vì `None`. A3 cũng có đường rc 0 khi bỏ toàn bộ mutant. | Khóa ánh xạ Python thực tế, điều kiện chạy và môi trường của bước tham chiếu. Tách đột biến diff rỗng và không đo được. A3 yêu cầu marker đếm ca, đếm mutant dương, cấm `BO QUA`. A4 xác định rõ nguồn log, attempt và cách đọc dòng tổng. |

### F02 — Phản chứng còn tồn tại trên r2

Tôi dựng kho Git tạm với lịch sử sau.

1. Tại tổ tiên chung X có `.claude/dev/old_test.py`.
2. Phía master đổi tên tệp này thành `.claude/dev/launcher_test.py`.
3. Nhánh PR sửa nội dung `old_test.py` tại H.
4. Git merge sạch. Diff từ master tới cây merge thay đổi chính `launcher_test.py`, trong khi diff ba chấm tới H chỉ thấy `old_test.py`.

Kết quả gọi `main` thật và đọc `GITHUB_OUTPUT`:

| Sự kiện | `che_do` | `launcher` | Hai bước Ubuntu |
|---|---|---|---|
| `pull_request` | `day_du` | `chay` | Chạy |
| `workflow_dispatch`, `tu_dong` | `day_du` | `bo_qua` | Nghỉ |
| `workflow_dispatch`, `day_du` | `day_du` | `chay` | Chạy |

Đây chính là loại thay đổi do đổi tên phía base mà C:221–239 đã nhận diện cho phép đo PR.

Tiếp theo, tôi dựng fixture hai run trên cùng H, gọi trực tiếp `_kiem_ci` và `_b4_che_do`. Lượt mới có đủ năm check bắt buộc và tám mảnh G5 Ubuntu trong trường hợp hai nền.

| Fixture | K2 | K2b, phép phân loại G5 |
|---|---:|---|
| Chỉ có PR đỏ | rc 12 | `du` |
| Thêm dispatch chỉ Windows | rc 12 | `khac` |
| Thêm dispatch hai nền xanh, hai bước launcher `skipped` | **rc 0** | **`du`** |
| Thêm dispatch hai nền xanh, launcher thành công | rc 0 | `du` |
| Thêm dispatch hai nền đỏ | rc 12 | `du` |
| Thêm run push xanh cùng H giả lập, launcher nghỉ | rc 0 | `du` |

Đối chứng bổ sung với lịch sử có commit X sửa trực tiếp `launcher_test.py`, H thêm một tệp ngoài tập kích hoạt. Sau khi master nhận X, dispatch trên H chuyển từ `chay` sang `bo_qua`. Điều này xác nhận cùng SHA chưa đủ để suy ra cùng tập diff.

`la_dispatch_nghi` có tác dụng thật, bị cả `t2151a` và `t2151c` giết. Tuy nhiên hai ca đều dùng dữ liệu không tái hiện sự khác nhau giữa ngữ cảnh merge PR và ngữ cảnh dispatch.

**Giới hạn kết luận:** đã chứng minh đường nhận xanh của K2 bằng mã thực và fixture. Chưa chứng minh GitHub ruleset thực tế sẽ cho phép merge trong tình huống này. Push của `ci.yml` chỉ kích hoạt trên master, nên fixture push không được tính là một đường PR thông thường đã tái hiện.

### F03 — Thẩm quyền miễn

Đã đọc lại [bàn giao #1967](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8143879438) và [Issue #2151](https://github.com/ducthangho/tra-luat/issues/2151). Bàn giao có chỉ thị miễn chung cho các packet còn lại. Issue F đang ở trạng thái đề xuất, xác nhận Codex review đặc tả và chưa có comment tại thời điểm đọc.

Phép kiểm bằng readback giả lập:

| Nội dung | Kết quả |
|---|---|
| Comment chủ kho chỉ ghi miễn F | Không khớp dòng miễn K6/K7 hoặc D2 |
| `windows: H mien` | Khớp K6 |
| `full_mutant_audit: H mien` | Khớp K7 |
| `mien_cong: M D2 — fixture` | Khớp D2 trên M, không khớp trên H |
| Cùng nội dung nhưng sai tác giả | Bị từ chối |

R2 đã phân biệt đúng chính sách chung và miễn từng cổng. Cần sửa thứ tự thời gian ở S:37. Ngoài ra, cần ghi rõ phạm vi miễn CI Windows và Windows local trong receipt, vì K6 chỉ trực tiếp kiểm bằng chứng Windows theo hợp đồng của nó.

Chưa có căn cứ ghi `owner_waived` cho H hoặc M tương lai. A5 vẫn là nghĩa vụ đọc kết quả.

### F06 — Phép đo còn yếu

Hai đối chứng tự dựng trên bản sao `launcher-windows.yml`:

| Thay đổi | `actionlint` | `loi_launcher_windows()` | `t2151b` |
|---|---:|---:|---:|
| Python Ubuntu thực tế thành 3.12, giữ hậu tố `\|\| '3.11'` | 0 | 4/4 | **0** |
| Thêm `if: runner.os == 'Windows'` vào bước test chung | 0 | 4/4 | **0** |
| Thêm `PYTHONUTF8=1` vào bước test chung | — | 4/4 | 3 |

Cả hai đối chứng đầu đều làm sai lời khai hai workflow không trôi khỏi nhau.

Đột biến `la_khong_do_duoc_thi_bo_qua` thay cả nhánh diff rỗng, không đo được và đường dẫn lạ. `t2151a` báo đỏ tại `dispatch ... diff=set()`. Tôi chạy thêm chính mutant ấy với `t2151c`, nhận rc 3 tại `pr khong do duoc`. Có thể dùng ca đích thứ hai hoặc tách mutant để chứng minh đúng từng tính chất.

## B. Bảng lớp theo ADR-0068

Nguồn lượt 1 là SHA `3cbb58d4a165353fe922c72137df56ca6b4cd877`.

Nguồn lượt 2 là SHA `9d464d8280c11337369d0a5dea93c87a9b649828`.

| `class_slug` | Finding và biểu hiện | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|
| `neo-dot-bien-output-cu` | F01 · neo output | Đóng | 758/758 neo dựng được, mutant khóa thứ bảy bị giết đúng ca. |
| `k2-nhan-dispatch-thay-pr` | F02 · chọn run mới nhất, ngữ cảnh diff khác nhau | P1 | PR đỏ và dispatch cùng head không thể cấp bằng chứng launcher thiếu. Kiểm cả đổi tên phía base và master tiến lên. |
| `mien-cong-thieu-neo-tham-quyen` | F03 · Windows, full mutant, hậu merge và trình tự nhận miễn | P2 | Tách H trước merge, M sau merge. Readback đúng tác giả, neo, phạm vi và mã cổng. |
| `a1-cay-ky-vong-chua-cap-nhat-index` | F04 · dựng tree | Đóng | Tree chuẩn khớp, bốn đối chứng đều khác. |
| `thieu-do-noi-day-launcher` | F05 · mất phụ thuộc khi truyền diff | Đóng | Ba đột biến làm rơi từng đường dẫn đều bị `t2151c` phát hiện. |
| `nghiem-thu-lenh-va-do-phu` | F06 · lệnh, phiên bản, điều kiện chạy, độ phủ và bằng chứng mutant | P2 | Hai đối chứng workflow còn sống phải đỏ. Bắt riêng `None`, kiểm tổng mutant và đối chiếu đúng tổng launcher. |

Tổng cộng **6 lớp kế thừa, 3 lớp đóng, 3 lớp mở**, không tách hoặc đổi slug. Ba lớp còn mở đã xuất hiện ở hai lượt. Chưa chạm checkpoint ba lượt của ADR-0068 Q1.7.

## C. Bằng chứng và phạm vi đã đo

### 1. Danh tính và tính toàn vẹn

| Thuộc tính | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2151-r1-spec` |
| `reviewed_sha` | `9d464d8280c11337369d0a5dea93c87a9b649828` |
| Tree đặc tả | `87d3d4c38bf6536ceaf5c5b747cd86a8e53f66bc` |
| Commit cha | `a62219acf95f7f60efe40d9696d8965aea2927a8` |
| Tree cha | `4f75274b7797aec44c954869a753c1de47bb90d8` |
| SHA-256 đặc tả | `f113c128cacdebd9bec103771297fdadceac0c0e4e669a81a18a5a1731473956` |
| SHA-256 patch | `f5a8089dcd581fe934a98dfd05b2ff361e2d264addcc6b3b312f712bb39e7fab` |
| Tree dựng thử | `c9ebe39eb96dcdc3348125693cba624521ad39b0` |
| Revision / generation | 2 / 1, review đặc tả trước đóng băng |
| Review Class | `sensitive`, xác minh từng đường dẫn bằng `_tinh_lop_tu_write_set` |

Dựng bằng `git clone --no-hardlinks --no-checkout` vào thư mục tạm được cấp, checkout detached commit cha, sau đó áp patch từ checkout chỉ đọc.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git apply --check` | 0 | Áp sạch |
| `git apply --index` | 0 | Đúng write set |
| `git diff HEAD --numstat` | 0 | +133/−16 |
| `git diff HEAD --check` | 0 | Không lỗi |
| `git write-tree` | 0 | Khớp tree S:143 |

| Tệp | Thêm | Xóa |
|---|---:|---:|
| `.claude/dev/chay-cong-windows.ps1` | 1 | 0 |
| `.github/workflows/ci.yml` | 21 | 0 |
| `ops/ci_duong_nhanh.py` | 20 | 1 |
| `ops/ci_duong_nhanh_test.py` | 91 | 15 |
| **Tổng** | **133** | **16** |

### 2. Phân loại và fail-closed

Các dòng có diff chạy bằng Git thật, commit merge hai cha và `main` thật trong scratch. Cột cuối suy từ YAML.

| Tình huống | `che_do` | `launcher` | Hai bước Ubuntu |
|---|---|---|---|
| Sửa `launcher.py` | `day_du` | `chay` | Chạy |
| Sửa `launcher_test.py` | `day_du` | `chay` | Chạy |
| Sửa `ci.yml` | `day_du` | `chay` | Chạy |
| Đổi tên launcher sang `ops/land/` | `day_du` | `chay` | Chạy |
| Xóa launcher | `day_du` | `chay` | Chạy |
| Launcher kèm hồ sơ | `day_du` | `chay` | Chạy |
| Tên chứa xuống dòng | `day_du` | `chay` | Chạy |
| Merge SHA không đọc được | `day_du` | `chay` | Chạy |
| Hồ sơ Unicode hợp lệ | `duong_nhanh` | `bo_qua` | Nghỉ |
| Mã ngoài tập | `day_du` | `bo_qua` | Nghỉ |
| Diff PR rỗng | `duong_nhanh` | `chay` | Nghỉ |
| Push chạm launcher | `day_du` | `bo_qua` | Nghỉ |
| Dispatch trực tiếp chạm launcher | `day_du` | `chay` | Chạy |

- Bước phân loại lỗi hoặc output rỗng dẫn tới `che_do=day_du` mặc định. Điều kiện `launcher != 'bo_qua'` đúng khi output vắng.
- Nếu cả job `chuan-bi` thất bại thì không tạo đủ context thành công cho K2.
- PR từ fork dùng cùng phép đo SHA. Thiếu object dẫn về `day_du/chay`. Chưa chạy fork thật.
- Nhãn `windows` giữ Ubuntu trong ma trận đầy đủ.
- Nếu cưỡng bức tổ hợp `duong_nhanh/chay`, hai bước vẫn nghỉ. Không dựng được tổ hợp này từ diff PR thật chứa một trong ba tệp kích hoạt với classifier nguyên bản.

**Trả lời trực tiếp:** chưa tìm thấy PR trực tiếp chạm launcher mà classifier nguyên bản cho hai bước nghỉ trong chính lượt `pull_request`. Đã tìm thấy đường khác để K2 nhận lượt xanh thiếu phép đo launcher ở F02.

### 3. Hai bước cuối và provenance

- Job `gate` có 38 bước YAML. Hai bước mới ở vị trí 37 và 38, cùng `if`, không có `continue-on-error`.
- Bước 13 dùng Python 3.11 với `update-environment: false` để biên dịch. Bước 37 đưa Python 3.11 vào môi trường cho bước 38.
- Hai lệnh cài gói và chạy launcher khớp nguyên văn workflow tham chiếu hiện tại.
- `gate-evidence` ở bước 25, `tl_boot smoke` ở bước 36. Patch không che các bước này. Các bước Post vẫn đứng sau các bước YAML.
- CPython 3.11.18 với ba biến rỗng và khi bỏ hẳn ba biến đều cho `utf8_mode=0`, stdout `utf-8`, `dont_write_bytecode=False`. `_do_bien_utf8` trả dữ liệu `""` và `None` khác nhau, nhưng nội dung cảnh báo giống nhau.

| Phép kiểm fixture | Kết quả |
|---|---|
| `ci_provenance.ghep_buoc`, 38 bước, hai bước cuối skipped, có Post | `passed`, 36 bước chạy |
| Bỏ hẳn hai bước khỏi dữ liệu REST | `not_measured`, `a_so_buoc_rest_khac_so_buoc_yaml` |
| `gate_output_doi_chieu` V3 nguyên bản | `passed` |
| Thêm hai bước skipped vào job thành công | `passed` |
| Thêm một job skipped, cập nhật tổng | `not_measured`, `co_job_skipped` |

Lập luận loại phương án thêm job có `if` cấp job là đúng. Lập luận loại workflow riêng cũng đúng đối với `CHECK_BAT_BUOC` hiện hành, gồm năm check Ubuntu từ `ci.yml`.

### 4. Test tập trung và đột biến

Môi trường Linux, Git 2.43.0, Python 3.12.3 và 3.11.18, PyYAML 6.0.5, jsonschema 4.26.0, actionlint 1.7.7, ShellCheck 0.12.0, Ruff 0.17.8.

| Trạng thái | Lệnh hoặc phép đo | Bằng chứng |
|---|---|---|
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | 25/25 ca A2, gồm 17 ca `y*`, từng ca rc 0 |
| `passed` | Cùng lệnh cho các ca bổ sung | 20/20 rc 0, gồm `t03,t07,t13,t18,t52,t53,t54,t94b,t94c,t94d,t96,t98,t98b,t98c,t99,t117,t118,t140,t141,t143` |
| `passed` | Dựng mọi phép biến đổi trong `DOT_BIEN` | 758 neo, 758 tên phân biệt, 0 hỏng |
| `passed` | `chay_mot_dot_bien` cho 14 mutant A2 | 14/14 `GIET`, baseline rc 0, mutant rc 3 |
| `passed` | `actionlint .github/workflows/ci.yml` | rc 0, có ShellCheck |
| `passed` | `python3 -B ops/lease_publish_test.py --chi-ca=` với `t161_`, `t162_`, `t33_` | Mỗi lệnh rc 0, 1/1 đạt |
| `passed` | `kiem()`, `loi_ruff_ci()`, `loi_launcher_windows()`, `loi_ci_dispatch_windows()` | 44/44, 3/3, 4/4, 3/3 |
| `passed` | `python3 -B -m unittest ops.tool_manager.test_dong_bo_ghim.A1.test_dong_bo_kho_that` | rc 0 |
| `passed` | `python3 -m ruff check --no-cache --select F` trên hai tệp Python sửa | rc 0 |
| `passed` | `python3.11 .claude/dev/launcher_test.py --lap-ca <tên> --lan 1` | `t01_workspace_khong_phai_repo`, `t152_hook_cai_dat_va_khop_al_ver_ci`, `r1122_khong_assert_tran_trong_ca` đều 1/1, rc 0 |
| `skipped` | Cùng lệnh cho `t62_qua_han_ma_khong_giet_het_cay_phai_tra_125`, `r484_g4_windows_sid_alias_identity` | Mỗi ca rc 0, nhưng 0/1 chạy qua, bỏ qua đúng lý do Windows |
| `failed` | Bare Ruff `--select F scripts/tl.py` | rc 1, 12 lỗi F821 trên tệp không đổi so với cha, nợ nền |
| `failed` | Hai đối chứng độc lập về workflow tham chiếu | `t2151b` không phát hiện, F06 |
| `not_run` | Trọn `ci_dang_ky_test.py`, `ci_duong_nhanh_test.py`, `launcher_test.py`, `tl.py --selftest`, full mutant audit, Windows | Giữ giới hạn review đặc tả, không chạy bộ nặng |
| `not_measured` | Canary A4, A5, thời lượng thật, ruleset và runner GitHub | Chưa có PR mã và commit merge tương ứng |

### 5. Nghiệm thu A1–A5

| Tiêu chí | Đánh giá |
|---|---|
| A1 | Đạt trên cây dựng thử. Bốn đối chứng nội dung và mode đều phân biệt được. |
| A2 | Các phép đo tập trung đạt. Còn giới hạn về mutant không đo được diff và độ phủ workflow tham chiếu tại F06. |
| A3 | Chưa chạy trọn. Fixture harness với `CI_DUONG_NHANH_CHE_DO=duong_nhanh` trả rc 0, in `DOT BIEN: BO QUA 758` và `TONG: DAT`. Cần buộc chế độ đầy đủ và kiểm số mutant thực chạy. |
| A4 | Đã xác nhận registry có 506 ca và hai ca Windows tự bỏ qua. Hàm `dong_ket_qua` còn nối hậu tố `- KHONG DU: 2 ca BO QUA, chua do gi`. Cần cho phép hậu tố thật khi so dòng tổng, đọc log `chuan-bi` và `gate` riêng trong cùng run/attempt, neo checkout và nguồn tổng nền. |
| A5 | Có thể kiểm đỏ bằng kết luận bước và job. Fixture provenance xác nhận cách chọn hai bước cuối phù hợp. Chưa có lượt push M thật. |

Lời khai “PR khác không tốn thêm phút nào” ở S:15 rộng hơn phép đo. R2 chứng minh hai bước launcher nghỉ khi diff sạch ngoài tập. Các ca và mutant mới vẫn làm tăng công việc của bộ tự kiểm trên những lượt chạy đầy đủ. Chưa đo mức tăng phút máy thực tế.

### 6. Quét các khóa cấu trúc khác

Đã dùng `rg` trên `ops/`, `.claude/`, `.github/`, `scripts/` để tìm các consumer của `ci.yml`, `GITHUB_OUTPUT`, `packet_loop=` và các bảng khóa liên quan.

- Không tìm thấy consumer đang hoạt động khác bắt buộc output classifier phải giữ đúng năm khóa.
- Bảng `KHUNG_JOB`, `KHUNG_BUOC`, `IF_BUOC_CHUAN`, `UY_NHIEM` và các ca `y*` đã khớp.
- `.claude/dev/chay-cong-windows_test.ps1:1343–1413` vẫn ghim dấu vân `gate` là `2ac14592d704`. Đo trên cha được `94eb767f58db`, sau patch được `3a220583c132`. `gate-ops` cũng lệch sẵn và không đổi giữa hai cây.
- Tập khóa môi trường của các job `gate*` giữ nguyên 28 khóa. Dòng `KHÔNG CHẠY` mới chứa đúng tên hai bước. Chưa chạy PowerShell để xác nhận trọn `t30/t32`.

### 7. Tính độc lập và giới hạn quan sát

- Provider `openai_codex`, execution surface `codex_cli`, transport `machine`, xác minh từ `run.json`.
- Run ID `f4b66e23645b4f66b46d3477ce7da092`.
- Model phục vụ và effort phục vụ theo receipt cuối run là `KHONG_DO_DUOC` tại thời điểm review.
- Sandbox thực tế `workspace-write`. Checkout được giao chỉ dùng để đọc. Các phép dựng cây, fixture và mutant đều thực hiện trong scratch được cấp.
- HEAD, tree, hash index, hash nội dung tracked, diff và trạng thái ignored đầu/cuối khớp. Không ghi GitHub, không push. Hai snapshot xác nhận không có delta quan sát được ở hai mốc.

## D. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required`. Patch còn chạm `.github/workflows/ci.yml` và `.claude/dev/chay-cong-windows.ps1`.

Dừng tại bước 2. Đã gọi `_phan_loai_windows` trên commit đặc tả và cây mã dựng thử, cả hai trả `required`.

**Windows `required`. Full mutant audit `required` cho diff mã theo M9.** `_cham_m9` trả `False` cho riêng commit đặc tả và `True` cho cây mã dựng thử. Chưa có receipt miễn đúng neo cho F.

Cần revision tiếp theo xử lý F02, F03 và F06 trước khi đóng băng đặc tả. Chưa đủ điều kiện merge.

KET_LUAN: changes_requested