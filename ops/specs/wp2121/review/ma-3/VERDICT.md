# Review mã wp2121 — Issue #2121 — Lượt 3

**Không phát hiện finding P0, P1, P2 hoặc P3.** Bản vá vẫn cần thiết trên nền mới và xử lý đúng quyền ghi của cả hai bản sao trong `_r886_kiem`.

## 1. Xác minh ứng viên

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `2870a30ed558d02902fff7a574d8991993d89c07` |
| Tree ứng viên | `83527275609e230df3b8d69e64c1b9570bf7463b` |
| Base SHA | `00e216565654515ce00e8fbd8f8046323ea84d82` |
| Base tree | `a96175204c2f4076f59239343001ed9bc98fcb8a` |
| Write set thực tế | `.claude/dev/launcher_test.py` |
| Worktree | Detached HEAD, sạch |
| Executor | Google Antigravity, theo snapshot |
| Reviewer | OpenAI Codex, GPT-6 |
| Execution surface | Codex trên Windows, PowerShell, sandbox chỉ đọc |
| Transport | Snapshot và Git cục bộ |

### SHA-256 bản vá

| Lệnh | SHA-256 tự đo |
|---|---|
| `git diff --binary HEAD~1 HEAD` | `47e8e02af207000cef7591798f74fe1defe8740e66366bc48d6f7f72767dc645` |
| `git diff --binary --abbrev=7 HEAD~1 HEAD` | `1a75484bfdb9ba5a074338fd3f29e486e1c900f537eebb358fb5c15f76328851` |

SHA-256 thứ hai **khớp chính xác snapshot**. Git tại máy reviewer mặc định dùng chín ký tự cho OID trên dòng `index`. Tôi đã so sánh nội dung diff sau dòng này bằng Python và xác nhận hai kết quả giống nhau.

## 2. Review hẹp sau khi thay nền

### 2.1. Đối chiếu hai nền

Tôi dùng `git ls-tree`, `git log` và đọc trực tiếp mã ứng viên.

| Thành phần | Nền cũ `1f1e0bd3` | Nền mới `00e21656` | Kết quả |
|---|---|---|---|
| `ops/cong_cu.py` | `14ecb3d3a71324c357d47093a9ef143332c308b1` | Cùng OID | Không đổi |
| `ops/bash_nen.py` | `2073274733dd3551b7f4e79bc61a1b9d55d1f674` | Cùng OID | Không đổi |
| `.claude/dev/launcher_test.py` | `d7c9d8d3d040270438726d3a49a4550a726bf955` | `23ff9123d3213b8a7d4ec4d19398cc09111109d9` | Có thay đổi |

Lệnh `git log --oneline 1f1e0bd3..HEAD~1 -- .claude/dev/launcher_test.py` trả về đúng một commit thay đổi tệp này, `68680a65f`, thuộc PR #2267.

Đọc mã hiện hành xác nhận hai điều kiện đầu ca `r2175_launcher_song_va_status` và `r2175_stop_mo_coi` đều giới hạn chạy trên Linux. Chúng nằm ngoài helper, ca hồi quy và bảng đột biến của #2121.

**Giới hạn xác minh độc lập:** checkout cục bộ thiếu commit ứng viên lượt 2 và blob cũ của `launcher_test.py`. Khi tra commit cũ, Git tự thử tải đối tượng từ remote nhưng thất bại. Tôi đã vô hiệu hóa lazy fetch cho các lệnh tiếp theo. Không tải được dữ liệu từ remote.

Vì vậy, tôi xác nhận được lịch sử thay đổi, hai OID của mã công cụ và nội dung bản vá hiện tại. Tôi chưa tự tái lập được phép so từng dòng thêm/bớt giữa hai ứng viên. Phần này dựa trên bằng chứng của phiên điều phối.

### 2.2. Bản vá có còn cần thiết không?

**Có.** Trên nền mới, hai lời gọi trong `_r886_kiem` vẫn dùng `shutil.copy2`. Với nguồn `0444`, thao tác này truyền quyền chỉ đọc sang bản sao. Lần gọi tiếp theo trong cùng thư mục có thể thất bại đối với người dùng thường.

Bản vá chuyển cả hai vị trí sang `shutil.copyfile`, giữ nguyên nguồn, đích và trình tự thao tác. Không thấy thay đổi trên nền mới làm mất nhu cầu sửa lỗi hoặc gây xung đột với cách sửa.

## 3. BẢNG LỜI GỌI VÀ ĐIỀU KIỆN BỊ THAY

| Vị trí | Cũ | Mới | Thuộc tính bị bỏ và kết quả kiểm tra |
|---|---|---|---|
| `launcher_test.py:14440` | `shutil.copy2(CONG_CU_DANG_DUNG, ops / "cong_cu.py")` | `shutil.copyfile(CONG_CU_DANG_DUNG, ops / "cong_cu.py")` | Bỏ sao chép mode, thời gian và metadata bổ sung. Nguồn `0444` cho phép ghi đè bản sao sau vá theo phép đo Linux. |
| `launcher_test.py:14441` | `shutil.copy2(LAUNCHER.parents[2] / "ops" / "bash_nen.py", ops / "bash_nen.py")` | `shutil.copyfile(LAUNCHER.parents[2] / "ops" / "bash_nen.py", ops / "bash_nen.py")` | Bỏ cùng nhóm metadata. Đột biến riêng cho vị trí này xác nhận ca đích phát hiện được việc giữ lại `copy2`. |

Không bỏ đối số, không thay điều kiện có sẵn, không thay `PATH`, môi trường, timeout, câu lệnh subprocess hoặc cách đọc JSON.

### Đầu vào bất thường

Đối chiếu phép đo Linux của điều phối với mã thật và bằng chứng lượt trước.

| Đầu vào | Kết quả | Đánh giá |
|---|---|---|
| Hai nguồn `0444`, chạy bằng `nobody`, gọi hai lần cùng thư mục | Nền mới đỏ, ứng viên đạt | Đúng lỗi cần sửa |
| Hai nguồn `0444`, chạy bằng `root` | Ca mới đạt sau vá, đỏ tại `S_IWUSR` khi phục hồi `copy2` | Phát hiện được lỗi bị quyền root che khuất |
| Nguồn `0555` | Bằng chứng lượt trước ghi nhận hai lần `DAT` | Không cần giữ bit thực thi vì `cong_cu.py` chạy qua `PY`, `bash_nen.py` được import |
| Nguồn `0400` | Bằng chứng lượt trước ghi nhận hai lần `DAT` | Không phụ thuộc quyền đọc của nhóm hoặc người dùng khác |

Hai cấu hình cuối thuộc bằng chứng lịch sử `python3 la_a.py`. Tôi không ghi nhận chúng là phép đo lại trên SHA hiện tại.

## 4. Ca hồi quy và đột biến

### 4.1. Ca mới có đỏ trên mã cũ và đúng lý do không?

**Có, theo phép đo Linux của điều phối trên lượt này và đối chiếu mã.**

Ca `r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` tạo hai nguồn `0444`, gọi `_r886_kiem` hai lần trên cùng thư mục và kiểm tra quyền ghi của từng bản sao.

| Môi trường | Khi trả hai lời gọi về `copy2` | Chốt phát hiện |
|---|---|---|
| Linux, `nobody` | Lần ghi đè bị từ chối | `TinHieuChotCa` tại `ghi de ban sao ... bi tu choi` |
| Linux, `root` | Ghi đè được nhưng bản sao thiếu quyền ghi chủ sở hữu | `TinHieuChotCa` tại `S_IWUSR` |

Nhánh `except PermissionError` kiểm tra sự tồn tại của bản sao thiếu quyền ghi trước khi chuyển thành tín hiệu chốt. Nếu không có bản sao như vậy, ngoại lệ được ném lại.

Cả hai lần probe đều phải trả `rc == 0`, trạng thái `DAT` và phiên bản `{"mac_dinh": "0.0.1"}`. Ca kiểm không thể đạt chỉ nhờ tránh được ngoại lệ ghi tệp.

### 4.2. Đột biến có đúng ca đích không?

**Có.** Tôi tự tách vùng `DOT_BIEN_HARNESS` theo cách runner thực hiện, đếm neo ngoài bảng, kiểm tra AST, đối chiếu phép thay và biên dịch từng mutant trong bộ nhớ.

| Đột biến | Số neo tự đo | Ca đích | Kết quả Linux do điều phối cung cấp |
|---|---:|---|---|
| `r2121_cong_cu_ve_copy2` | 1 | `r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` | Giết 1/1 |
| `r2121_bash_nen_ve_copy2` | 1 | Cùng ca trên | Giết 1/1 |

Mỗi mutant chỉ đảo một lời gọi từ `copyfile` về `copy2`. Mutant thứ hai kiểm tra độc lập trường hợp `cong_cu.py` đã ghi đè được nhưng `bash_nen.py` vẫn thừa hưởng quyền chỉ đọc.

Không phát hiện ca xanh giả hoặc mutant sai ca đích.

## 5. ĐỐI CHIẾU LƯỢT TRƯỚC

Lượt 2 approve trên `fe01dca6b1a7ce95b7e8d9e6888fbaf68035aacf`, có 0 finding P0–P3.

| Phân loại | Số finding |
|---|---:|
| CHƯA VÁ | 0 |
| VÁ HỜ | 0 |
| VÁ SINH LỖI MỚI | 0 |
| ĐÃ VÁ THẬT | 0 |

Không có finding cũ cần phân loại lại. Verdict lượt này được lập riêng cho SHA hiện tại theo ADR-0060 M12.

## 6. BẢNG LỚP — ADR-0068

Tôi đã dùng AST quét toàn bộ tám lời gọi `_r886_kiem` tại các dòng 14464, 14475, 14492, 14494, 14496, 14505, 14603 và 14605.

Giữ nguyên bốn `class_slug` khảo sát của hai lượt trước.

| `class_slug` | Biểu hiện đã xét | Mức mở cao nhất | Bằng chứng | Kết quả |
|---|---|---|---|---|
| `readonly-copy-metadata` | Hai bản sao thừa hưởng mode chỉ đọc | Không | Diff hai lời gọi, tám call site, OID hai nguồn, phép đo `0444` | Đạt |
| `readonly-regression-oracle` | Root che lỗi, ngoại lệ ngoài mục tiêu, probe xanh giả | Không | Hai lần probe, kiểm tra `S_IWUSR`, đối chứng mã cũ bằng hai tài khoản | Đạt |
| `harness-mutant-target` | Neo trùng, sai ca đích, chỉ phát hiện một bản sao | Không | Tự đếm neo, kiểm tra AST, biên dịch hai mutant và đối chiếu runner | Đạt |
| `fixture-state-cleanup` | Rò biến toàn cục hoặc tệp chỉ đọc cản dọn fixture | Không | Đọc `finally`, khôi phục hai biến và quyền ghi bốn tệp | Đạt qua đọc mã |

**Tổng cộng 4 lớp khảo sát, 0 lớp finding mở, 0 biểu hiện finding mở.**

Không có lớp finding lặp lại đến điều kiện dừng của ADR-0068.

## 7. Bằng chứng và giới hạn

### Reviewer tự thực hiện

| Trạng thái | Lệnh | Exit code | Bằng chứng |
|---|---|---:|---|
| `passed` | `git --no-optional-locks status --short --branch` | 0 | Detached HEAD, sạch |
| `passed` | `git log -2 --format='%H %T %s'` | 0 | Đúng ứng viên, cha và hai tree |
| `passed` | `git diff HEAD~1` | 0 | Hai lời gọi, một ca mới, hai đột biến |
| `passed` | `git diff --check HEAD~1 HEAD` | 0 | Không lỗi whitespace |
| `passed` | `git ls-tree` trên hai nền và ứng viên | 0 | Hai nguồn `ops` giữ nguyên OID |
| `passed` | `git log --oneline 1f1e0bd3..HEAD~1 -- .claude/dev/launcher_test.py` | 0 | Đúng một commit liên quan #2267 |
| `passed` | `python -B -` | 0 | SHA-256, AST, tám call site, neo và biên dịch hai mutant |
| `passed` | `git rev-parse HEAD HEAD^{tree}` và `git status --porcelain` qua Python | 0 | SHA, tree cuối lượt khớp, worktree sạch |
| `failed` | `git rev-parse --verify 'fe01dca6…^{commit}'` | 1 | Thiếu commit cục bộ, Git tự thử fetch và thất bại |
| `failed` | `git diff 1f1e0bd3 HEAD~1 -- ...` qua Python | Git 128, Python 1 | Thiếu blob cũ, đã tắt lazy fetch |
| `failed` | Thử phục dựng blob cũ trong bộ nhớ | 1 | Không khớp OID, không dùng làm bằng chứng |

Các phép tra cứu thất bại giới hạn khả năng xác minh lịch sử cherry-pick. Không có phép kiểm mã ứng viên nào đã chạy cho kết quả sai.

### Bằng chứng Linux do phiên điều phối cung cấp

| Trạng thái | Phép kiểm | Kết quả |
|---|---|---|
| `passed` | `--lap-ca r886_n3_chi_python3_DAT_va_do_dung_interpreter` trên cây `0444`, `nobody` | Nền mới đỏ tại `cong_cu.py`, ứng viên đạt |
| `passed` | `--lap-ca r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` | Đạt bằng `root` và `nobody` |
| `passed` | Đối chứng trả hai lời gọi về `copy2` | Đỏ đúng chốt trên cả hai tài khoản |
| `passed` | Hai mutant qua `chay_dot_bien` | Giết 1/1 từng mutant |
| `skipped` | CI Windows, đo runtime Windows, full mutant audit, CI hậu merge | Được chủ kho miễn theo snapshot |
| `not_run` | Reviewer tự chạy runtime Linux | Sandbox Windows chỉ đọc |
| Chờ kết quả | Toàn bộ `launcher_test` trên cây thường và cây chỉ đọc | Điều phối đang chạy và đối chiếu với nền |

Snapshot không cung cấp đầy đủ exit code của các tiến trình Linux. Tôi không suy diễn exit code hoặc ghi nhận toàn suite là `passed`.

Qua đọc mã, không phát hiện lỗi Windows trong phần thay đổi. Việc đặt lại quyền ghi trước khi thoát `San()` phù hợp với yêu cầu dọn các tệp chỉ đọc.

## 8. Kết luận

Bản vá vẫn giải quyết đúng lỗi #2121 trên nền mới. Hai vị trí cùng cơ chế lỗi đều được xử lý. Ca hồi quy phát hiện đúng lỗi trên mã cũ, kể cả khi chạy bằng root. Hai đột biến kiểm tra độc lập từng vị trí.

Không yêu cầu thay đổi `r1187` trong `packet_loop_test.py`.

| Mức | Finding mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 0 |
| P3 | 0 |

**Approve về mã trên `reviewed_sha` `2870a30ed558d02902fff7a574d8991993d89c07`.**

Phiên điều phối vẫn cần hoàn tất đối chiếu toàn suite với nền và các gate còn áp dụng trước khi sử dụng verdict để push. Snapshot không cung cấp đủ revision, spec hash và generation để tôi xác minh độc lập các trường điều phối đó.

KET_LUAN: approve
