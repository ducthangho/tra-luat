# Review mã wp2121 — Issue #2121 — Lượt 2

**Không phát hiện finding P0, P1, P2 hoặc P3.** Bản vá xử lý đúng lỗi quyền ghi của cả hai bản sao trong `_r886_kiem`. Ca hồi quy kiểm tra đúng cơ chế lỗi và hai đột biến nhắm đúng ca đích.

## 1. Xác minh commit ứng viên

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `fe01dca6b1a7ce95b7e8d9e6888fbaf68035aacf` |
| Tree ứng viên | `842d2288915fba9a5eba99a188370e3ea594b9d9` |
| Base SHA | `1f1e0bd3cabbe247175c34df6d3db0a2403c0cfd` |
| Base tree | `99bea19618445b87f1e31b7b0d561eac728ac911` |
| Write set thực tế | `.claude/dev/launcher_test.py` |
| Worktree | Detached HEAD, sạch |
| Executor | Google Antigravity, theo chỉ thị điều phối |
| Reviewer | OpenAI Codex, GPT-6 |
| Execution surface | Codex trên Windows, PowerShell, sandbox chỉ đọc |
| Transport | Snapshot cục bộ, Git objects, offline |

### Đối chiếu SHA-256 bản vá

Tôi tự tính lại SHA-256 trực tiếp từ luồng byte do Git trả về.

| Lệnh | SHA-256 |
|---|---|
| `git diff --binary HEAD~1 HEAD` | `5465162fa8285714bb70e4a74c6043da81f99f98ae7ca512c9076312273f443f` |
| `git diff --binary --abbrev=7 HEAD~1 HEAD` | `e50ce6386b162cfb6801ac470168868003786180b3c75542d7370c25c9082d34` |

Giá trị thứ hai khớp chính xác chỉ thị lượt 2. Giá trị thứ nhất khớp bản vá lượt 1.

Tôi đã kiểm tra bằng Python rằng hai luồng byte giống hoàn toàn sau khi đồng nhất dòng `index`. Git tại worktree này mặc định rút gọn OID thành tám ký tự, trong khi bản diff của điều phối dùng bảy ký tự.

Tree ứng viên cũng khớp chính xác tree đã review lượt 1. Không có sai khác nội dung mã giữa hai lượt.

Snapshot không cung cấp revision, spec hash, generation và lease để xác minh độc lập các trường điều phối đó. Verdict này giới hạn ở review mã trên commit ứng viên nêu trên.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Lượt 1 báo cáo 0 finding ở mọi mức. Không có finding cũ cần phân loại.

| Phân loại | Số finding |
|---|---:|
| CHƯA VÁ | 0 |
| VÁ HỜ | 0 |
| VÁ SINH LỖI MỚI | 0 |
| ĐÃ VÁ THẬT | 0 |

Bằng chứng tôi tự đo tại lượt 2:

- Tree hiện tại trùng tree ứng viên lượt 1.
- SHA-256 diff mặc định trùng SHA-256 lượt 1.
- So sánh trực tiếp mã nguồn `_r886_kiem` giữa hai commit bằng AST xác nhận khi đổi hai `shutil.copyfile` trở lại `shutil.copy2`, toàn bộ hàm khớp mã nền.
- Phân tích AST xác nhận tám lời gọi `_r886_kiem`, một ca hồi quy `r2121_*` và hai đột biến tương ứng.
- Cả hai đột biến đều biên dịch được trong bộ nhớ và có neo duy nhất.

Đã rà soát lại bốn lớp khảo sát của lượt 1. Không phát hiện biểu hiện lỗi mới.

## 3. Bảng lời gọi và điều kiện bị thay

Áp dụng mục C của #2250.

| Vị trí | Bản cũ | Bản mới | Thuộc tính bị bỏ | Tình huống kiểm tra |
|---|---|---|---|---|
| `launcher_test.py:14440` | `shutil.copy2(CONG_CU_DANG_DUNG, ops / "cong_cu.py")` | `shutil.copyfile(CONG_CU_DANG_DUNG, ops / "cong_cu.py")` | Sao chép mode, thời gian và metadata khác do `copy2` hỗ trợ | Nguồn `0444`, `0555`, `0400`, gọi hai lần cùng thư mục bằng `nobody` |
| `launcher_test.py:14441` | `shutil.copy2(LAUNCHER.parents[2] / "ops" / "bash_nen.py", ops / "bash_nen.py")` | `shutil.copyfile(LAUNCHER.parents[2] / "ops" / "bash_nen.py", ops / "bash_nen.py")` | Sao chép mode, thời gian và metadata khác do `copy2` hỗ trợ | Chỉ `bash_nen.py` có mode `0444`, gọi hai lần cùng thư mục bằng `nobody` |

Không có đối số đường dẫn nào bị bỏ. Không có điều kiện kiểm tra hiện hữu nào bị thay hoặc xóa. Hai API đều mặc định theo symlink nguồn.

Các thao tác tạo thư mục, dựng môi trường, thiết lập `PATH`, gọi subprocess, truyền `--ban-ke`, timeout và đọc JSON giữ nguyên.

Việc bỏ truyền bit thực thi không ảnh hưởng luồng sử dụng hiện tại. `cong_cu.py` được chạy qua `PY`, còn `bash_nen.py` được sử dụng như module Python. Không thấy phụ thuộc vào việc giữ nguyên mtime hoặc metadata nguồn.

### Đầu vào bất thường trên hàm thật

Đối chiếu kết quả `python3 la_a.py` do phiên điều phối chạy trên Linux bằng `nobody` với mã `_r886_kiem` thực tế.

| Đầu vào | Mã cũ, lần gọi thứ hai | Mã mới, hai lần gọi | Quyền hai bản sao sau vá |
|---|---|---|---|
| Cả hai nguồn `0444` | `PermissionError` | `DAT`, `DAT` | `0644`, `0644` |
| Chỉ `bash_nen.py` có mode `0444` | `PermissionError` | `DAT`, `DAT` | `0644`, `0644` |
| Nguồn `0555` | `PermissionError` | `DAT`, `DAT` | `0644`, `0644` |
| Nguồn `0400` | `PermissionError` | `DAT`, `DAT` | `0644`, `0644` |

Kết quả phù hợp với cơ chế của hai API. `copyfile` tạo bản sao mới theo quyền tạo tệp của tiến trình và không truyền mode chỉ đọc từ nguồn.

Tôi cũng xét trường hợp đích đã tồn tại với mode `0444`. `copyfile` không tự cấp lại quyền cho đích như vậy. Trong tám lời gọi hiện hành, các ca dùng thư mục tạm do `San()` tạo và tái sử dụng chính bản sao do helper tạo. Không tìm thấy đường gọi thuộc phạm vi gói yêu cầu sửa quyền cho một đích chỉ đọc có sẵn từ bên ngoài.

## 4. Kiểm tra ca hồi quy và đột biến

### Ca hồi quy mới

`r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc`, dòng 14582–14627.

Đã kiểm tra các điểm sau:

- Tạo hai nguồn độc lập trong thư mục tạm và đặt cả hai về `0444`.
- Điều hướng đúng `CONG_CU_DANG_DUNG` và `LAUNCHER` sang nguồn giả.
- Gọi `_r886_kiem` hai lần trên cùng thư mục đích.
- Kiểm tra cả hai lần có `rc == 0`, trạng thái `DAT` và phiên bản `0.0.1`.
- Kiểm tra riêng `S_IWUSR` trên từng bản sao.
- Khôi phục biến toàn cục và quyền ghi của bốn tệp trong `finally`.

### Ca mới có đỏ trên mã cũ và đúng lý do không?

**Có.** Bằng chứng Linux của điều phối phù hợp với luồng mã tôi đã kiểm tra độc lập.

| Môi trường | Khi trả hai lời gọi về `copy2` | Chốt phát hiện |
|---|---|---|
| Linux, `nobody` | Lần sao chép thứ hai bị từ chối do bản sao chỉ đọc | `TinHieuChotCa` tại thông báo `ghi de ban sao ... bi tu choi` |
| Linux, `root` | Ghi đè được nhưng bản sao vẫn thiếu quyền ghi của chủ sở hữu | `TinHieuChotCa` tại kiểm tra `S_IWUSR` |

Nhánh bắt `PermissionError` kiểm tra sự tồn tại của bản sao thiếu quyền ghi trước khi chuyển thành tín hiệu chốt. Nếu không tìm thấy bản sao như vậy, ngoại lệ được ném lại.

Điều này giúp phân biệt lỗi quyền ghi cần kiểm tra với lỗi môi trường không liên quan.

### Đột biến có đúng ca đích không?

**Có.** Tôi tự tách vùng `DOT_BIEN_HARNESS` theo cách runner sử dụng, đếm neo ngoài bảng, kiểm tra ca đích và biên dịch từng bản đột biến trong bộ nhớ.

| Đột biến | Số neo tự đo | Ca đích | Kết quả Linux do điều phối cung cấp |
|---|---:|---|---|
| `r2121_cong_cu_ve_copy2` | 1 | `r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` | Giết 1/1 |
| `r2121_bash_nen_ve_copy2` | 1 | `r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` | Giết 1/1 |

Mỗi đột biến chỉ đảo đúng một lời gọi từ `copyfile` về `copy2`. Đột biến thứ hai kiểm tra độc lập trường hợp bản sao `cong_cu.py` đã ghi đè được nhưng `bash_nen.py` vẫn kế thừa quyền chỉ đọc.

Không phát hiện ca xanh giả hoặc đột biến bị giết bởi sai ca đích.

## 5. BẢNG LỚP — ADR-0068

Đã quét toàn bộ tám lời gọi `_r886_kiem` tại các dòng 14464, 14475, 14492, 14494, 14496, 14505, 14603 và 14605.

Giữ nguyên `class_slug` khảo sát của lượt 1.

| `class_slug` | Biểu hiện đã xét | Mức mở cao nhất | Bằng chứng kiểm tra lớp | Kết quả |
|---|---|---|---|---|
| `readonly-copy-metadata` | Hai bản sao Python kế thừa mode chỉ đọc | Không | So sánh helper với nền, tám lời gọi, bốn cấu hình mode nguồn | Đạt |
| `readonly-regression-oracle` | Root che lỗi ghi đè, người dùng thường gặp ngoại lệ, ca xanh giả | Không | Kiểm tra hai lần probe, `S_IWUSR` từng tệp, đối chiếu hai kiểu thất bại trên mã cũ | Đạt |
| `harness-mutant-target` | Neo trùng, sai ca đích, chỉ phát hiện một bản sao | Không | Tự đếm neo, kiểm tra AST và biên dịch hai mutant, đối chiếu runner | Đạt |
| `fixture-state-cleanup` | Rò biến toàn cục, tệp chỉ đọc cản dọn thư mục tạm | Không | Kiểm tra `finally`, khôi phục hai biến và quyền ghi bốn tệp | Đạt qua đọc mã |

**Tổng cộng 4 lớp khảo sát, 0 lớp finding mở, 0 biểu hiện finding mở.**

Không có lớp finding lặp lại cần kích hoạt điều kiện dừng theo ADR-0068.

## 6. Bằng chứng và giới hạn

### Reviewer tự thực hiện

| Trạng thái | Lệnh | Exit code | Bằng chứng dương |
|---|---|---:|---|
| `passed` | `git status --short --branch` | 0 | Detached HEAD, worktree sạch |
| `passed` | `git log -2 --format='%H %T %s'` | 0 | Xác nhận đúng commit ứng viên, cha và hai tree |
| `passed` | `git diff HEAD~1` | 0 | Chỉ có hai thay đổi helper, một ca mới và hai đột biến |
| `passed` | `git diff --name-only HEAD~1 HEAD` | 0 | Chỉ `.claude/dev/launcher_test.py` |
| `passed` | `git diff --check HEAD~1 HEAD` | 0 | Không có lỗi whitespace |
| `passed` | `python -B -` | 0 | Xác minh hai SHA-256, so sánh helper với nền, phân tích AST, kiểm tra neo, ca đích và biên dịch hai mutant |
| `passed` | `git rev-parse HEAD HEAD^{tree}` qua Python | 0 | SHA và tree cuối lượt vẫn khớp |
| `passed` | `git status --porcelain` qua Python | 0 | Kết quả rỗng |

Một lệnh tra cứu tài liệu ban đầu trả exit 1 do `rg` trên Windows không nhận wildcard đường dẫn theo cách đã truyền. Đã tra cứu lại thành công bằng `rg` với bộ lọc `-g`. Lỗi này không thuộc phép kiểm mã ứng viên.

### Bằng chứng do phiên điều phối cung cấp

| Trạng thái | Phép kiểm | Kết quả |
|---|---|---|
| `passed` | `--lap-ca r886_n3_chi_python3_DAT_va_do_dung_interpreter` sau vá | 1/1 trên cả hai cây |
| `passed` | `--lap-ca r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` sau vá | 1/1 trên cả hai cây |
| `passed` | Đối chứng ca mới trên mã cũ | Đỏ đúng chốt trên cả `root` và `nobody` |
| `passed` | Hai đột biến qua `chay_dot_bien` | Giết 1/1 mỗi đột biến |
| `passed` | `python3 la_a.py` | Bốn cấu hình nguồn đều gọi thành công hai lần sau vá |
| `failed` | Phép đo nhắm đích trên ứng viên đã có kết quả | Không ghi nhận |
| `skipped` | CI Windows, đo runtime Windows, full mutant audit, CI hậu merge | Được chủ kho miễn theo chỉ thị |
| `not_run` | Reviewer tự chạy runtime Linux | Sandbox Windows chỉ đọc |
| Chờ kết quả | Toàn bộ `launcher_test` trên hai cây Linux | Điều phối đang chạy và đối chiếu với nền |

Snapshot không cung cấp đầy đủ exit code tiến trình cho các phép đo Linux. Tôi giữ nguyên kết quả từng ca được cung cấp, không suy diễn exit code của toàn suite.

Các ca đỏ `t53`, `r2186_a2_decorator_ngoai_cung` và hiện tượng SIGINT đã được điều phối mô tả. Chưa có bằng chứng cho thấy chúng phát sinh từ bản vá này. Chưa ghi nhận toàn suite là `passed`.

Qua đọc mã, không phát hiện lỗi Windows trong phần thay đổi. Việc khôi phục quyền ghi trước khi thoát `San()` phù hợp với yêu cầu dọn tệp chỉ đọc trên Windows.

## 7. Kết luận

Bản vá đáp ứng yêu cầu #2121 trên đúng phạm vi được giao. Hai vị trí cùng cơ chế lỗi đều được xử lý. Ca hồi quy phát hiện được lỗi trên mã cũ bằng đúng chốt, kể cả khi chạy bằng root. Hai đột biến kiểm tra độc lập từng vị trí.

Không yêu cầu thay đổi `r1187` trong `packet_loop_test.py`.

| Mức | Finding mở |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 0 |
| P3 | 0 |

**Approve về mã trên `reviewed_sha` `fe01dca6b1a7ce95b7e8d9e6888fbaf68035aacf`**, theo ADR-0060 M12 và ADR-0068. Phiên điều phối vẫn cần hoàn tất đối chiếu toàn suite với nền cùng các điều kiện điều phối và gate còn áp dụng trước khi sử dụng verdict để push.

KET_LUAN: approve
