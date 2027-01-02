# Review mã wp2121 — Issue #2121 — Lượt 1

**Kết quả: Không phát hiện finding P0, P1, P2 hoặc P3.** Bản vá giải quyết đúng lỗi quyền ghi của cả hai bản sao trong `_r886_kiem`, có ca hồi quy và hai đột biến đúng mục tiêu.

## 1. Xác minh bản vá

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Base HEAD | `1f1e0bd3cabbe247175c34df6d3db0a2403c0cfd` |
| Base tree | `99bea19618445b87f1e31b7b0d561eac728ac911` |
| Tree sau vá, tự tính lại | `842d2288915fba9a5eba99a188370e3ea594b9d9` |
| SHA-256 bản vá, tự tính lại | `5465162fa8285714bb70e4a74c6043da81f99f98ae7ca512c9076312273f443f` |
| Write set thực tế | `.claude/dev/launcher_test.py` |
| Executor | Google Antigravity, theo chỉ thị điều phối |
| Reviewer | OpenAI Codex, GPT-6 |
| Execution surface | Codex trên Windows, PowerShell, sandbox chỉ đọc |
| Transport | Snapshot cục bộ, Git index, offline |

Tree và SHA-256 đều khớp chỉ thị. Không có thay đổi ngoài phạm vi.

Bản vá đang nằm trong index, chưa có commit ứng viên riêng. Verdict này neo vào bộ ba base SHA, tree sau vá và SHA-256 bản vá. Không dùng base HEAD làm `reviewed_sha` của mã sau vá. Khi sử dụng verdict cho quy trình M12, cần đối chiếu với commit ứng viên thực tế. Snapshot không cung cấp revision, spec hash và generation để xác minh độc lập các trường đó.

## 2. BẢNG LỜI GỌI BỊ THAY

| Vị trí | Cũ | Mới | Thuộc tính bị bỏ | Tình huống từng được bảo vệ và kết quả xét |
|---|---|---|---|---|
| Dòng 14440 | `shutil.copy2(CONG_CU_DANG_DUNG, ops / "cong_cu.py")` | `shutil.copyfile(CONG_CU_DANG_DUNG, ops / "cong_cu.py")` | Sao chép mode, thời gian và metadata khác mà `copy2` hỗ trợ | Nguồn `0444`, gọi lại cùng thư mục bằng người dùng thường. Bỏ truyền mode chỉ đọc giải quyết lỗi. Với nguồn `0555`, mất bit thực thi không ảnh hưởng vì mã được chạy qua `PY`. |
| Dòng 14441 | `shutil.copy2(LAUNCHER.parents[2] / "ops" / "bash_nen.py", ops / "bash_nen.py")` | `shutil.copyfile(LAUNCHER.parents[2] / "ops" / "bash_nen.py", ops / "bash_nen.py")` | Sao chép mode, thời gian và metadata khác mà `copy2` hỗ trợ | Chỉ riêng `bash_nen.py` có mode `0444`, còn `cong_cu.py` ghi được. Bản vá vẫn cho phép ghi đè tệp thứ hai. Việc import module không đòi bit thực thi hay mtime giống nguồn. |

Không bỏ đối số đường dẫn hoặc thay đổi điều kiện kiểm tra hiện hữu. Cả hai API mặc định theo symlink nguồn.

Đã xét thêm trường hợp đích tồn tại sẵn với mode `0444`. `copyfile` không tự cấp lại quyền cho đích đó. Tuy nhiên, các ca hiện hành tạo đích trong `San()` mới và sử dụng lại chính các bản sao do helper tạo. Không thấy đường gọi hợp lệ trong phạm vi gói tạo trước đích chỉ đọc rồi yêu cầu helper sửa quyền cho nó.

## 3. Kiểm tra ca hồi quy

Ca `r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` tại dòng 14582–14627 kiểm tra đúng cơ chế lỗi.

- Tạo hai nguồn độc lập trong thư mục tạm và đặt cả hai về `0444`.
- Điều hướng cả `CONG_CU_DANG_DUNG` và `LAUNCHER` sang nguồn giả.
- Gọi `_r886_kiem` hai lần trên cùng một thư mục đích.
- Kiểm tra cả hai lần trả `rc == 0`, trạng thái `DAT` và phiên bản `0.0.1`.
- Kiểm tra riêng `S_IWUSR` của cả hai bản sao.
- Khôi phục biến toàn cục và quyền ghi trong `finally`, kể cả khi chốt thất bại.

### Ca mới có đỏ trên mã cũ vì đúng lý do không?

**Có**, theo bằng chứng Linux của phiên điều phối và đối chiếu độc lập với luồng mã.

| Môi trường | Khi trả hai lời gọi về `copy2` | Chốt phát hiện |
|---|---|---|
| Linux, `nobody` | Lần sao chép thứ hai bị từ chối vì bản sao chỉ đọc | `TinHieuChotCa` tại thông báo `ghi de ban sao ... bi tu choi` |
| Linux, `root` | Có thể ghi đè nhưng bản sao vẫn mang mode chỉ đọc | `TinHieuChotCa` tại kiểm tra `S_IWUSR` |

Nhánh bắt `PermissionError` chỉ chuyển sang tín hiệu chốt khi tìm thấy bản sao thiếu quyền ghi. Nếu không tìm thấy, ngoại lệ được ném lại. Điều này hạn chế việc nhận nhầm lỗi môi trường thành bằng chứng hồi quy.

### Đột biến có đúng ca đích không?

**Có.** Tôi tự tách `DOT_BIEN_HARNESS` khỏi vùng đếm neo theo cách runner sử dụng, kiểm tra số lần xuất hiện và biên dịch mã sau từng phép thay trong bộ nhớ.

| Đột biến | Số neo tự đo | Ca đích | Kết quả Linux do điều phối cung cấp |
|---|---:|---|---|
| `r2121_cong_cu_ve_copy2` | 1 | `r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` | Giết 1/1 |
| `r2121_bash_nen_ve_copy2` | 1 | `r2121_ban_sao_cong_cu_ghi_de_duoc_khi_kho_chi_doc` | Giết 1/1 |

Mỗi đột biến chỉ đảo một lời gọi. Đặc biệt, đột biến thứ hai kiểm tra được trường hợp bản sao `cong_cu.py` đã đúng nhưng `bash_nen.py` vẫn bị truyền quyền chỉ đọc.

## 4. BẢNG LỚP — ADR-0068

Đã quét tám lời gọi `_r886_kiem` trong candidate, gồm sáu lời gọi hiện hữu và hai lời gọi mới.

Nguồn đối chiếu chung là lượt 1, base `1f1e0bd3cabbe247175c34df6d3db0a2403c0cfd`, tree `842d2288915fba9a5eba99a188370e3ea594b9d9`.

| `class_slug` khảo sát | Biểu hiện đã xét | Mức mở cao nhất | Cách xử lý và phép kiểm đóng lớp | Kết quả |
|---|---|---|---|---|
| `readonly-copy-metadata` | Hai bản sao Python kế thừa quyền chỉ đọc | Không | Dùng `copyfile` cho cả hai, kiểm tra gọi lặp và `S_IWUSR` | Đạt |
| `readonly-regression-oracle` | Root che lỗi quyền ghi, người dùng thường gặp ngoại lệ | Không | Kiểm tra quyền riêng từng tệp và chuyển lỗi đúng cơ chế thành `TinHieuChotCa` | Đạt |
| `harness-mutant-target` | Neo trùng, sai ca đích, chỉ phát hiện một trong hai bản sao | Không | Đếm neo ngoài bảng, đối chiếu ca đích và kết quả runner | Đạt |
| `fixture-state-cleanup` | Rò biến toàn cục, tệp chỉ đọc cản dọn thư mục tạm | Không | Kiểm tra `finally` và khôi phục quyền của bốn tệp | Đạt qua đọc mã |

Tổng cộng bốn lớp khảo sát, **0 lớp finding mở, 0 biểu hiện finding mở**. Đây là lượt đầu, chưa có finding lượt trước cần phân loại.

## 5. Bằng chứng và giới hạn

| Trạng thái | Phép kiểm | Kết quả |
|---|---|---|
| `passed` | `git diff --cached --check` | Exit 0 |
| `passed` | `python -B -` kiểm tra SHA-256, dựng lại tree từ Git objects, phân tích AST và neo đột biến | Exit 0, đúng hai neo duy nhất và đúng ca đích |
| `passed` | Linux `0444`, `nobody`, ca `r886_n3_*` và `r2121_*` sau vá | 1/1 mỗi ca, theo điều phối |
| `passed` | Linux cây thường, `root`, hai ca trên | 1/1 mỗi ca, theo điều phối |
| `passed` | Hai đột biến qua `chay_dot_bien` | Giết 1/1 mỗi đột biến, theo điều phối |
| `failed` | Candidate trong các phép kiểm đã có kết quả | Không ghi nhận |
| `skipped` | CI Windows, đo runtime Windows, full mutant audit, CI hậu merge | Được miễn theo chỉ thị |
| `not_run` | Tự chạy lại runtime Linux trong phiên reviewer | Sandbox Windows chỉ đọc |
| Chờ kết quả | Toàn bộ `launcher_test` trên Linux `0444`, `nobody` | Phiên điều phối đang chạy và sẽ đối chiếu với nền trước khi sử dụng approve |

Không phát hiện lỗi Windows qua đọc mã. Không tuyên bố đã tự chạy các phép đo Linux hoặc toàn bộ suite.

## 6. Kết luận

Bản vá đúng phạm vi #2121, xử lý đồng thời hai vị trí cùng cơ chế lỗi, có bằng chứng hồi quy phù hợp và không làm mất điều kiện cần thiết của các lời gọi hiện hữu. Không yêu cầu thay đổi `r1187` trong `packet_loop_test.py`.

**P0: 0 · P1: 0 · P2: 0 · P3: 0.**

Approve về mã trên đúng tree và bản vá đã xác minh. Phiên điều phối vẫn cần đối chiếu kết quả toàn suite với nền và hoàn tất việc neo commit ứng viên trước khi sử dụng verdict cho gate tiếp theo.

KET_LUAN: approve
