# Review mã wp2250 · lượt 2

**Đề nghị sửa bộ ca.** Với mã nguyên trạng, chưa tìm thấy K2 cho qua sai hoặc chặn oan. Trong 72 lần đối chiếu độc lập, cả quyết định lẫn commit được nêu đều đúng. Tuy vậy, 34 ca hiện có vẫn xanh khi thay từng đầu mút bằng một ref khác có thể khiến K2 bỏ qua commit đã đổi workflow.

## ĐỊNH DANH ĐÃ KIỂM

- Kho `https://github.com/ducthangho/tra-luat.git`, worktree `/tmp/claude-0/s/434947052215/scratchpad/rvm1`, nhánh `m1-k2-base-b`.
- `reviewed_sha` và HEAD là `a69a2bf2896da99c1a724376e5a7baca6b86f3b5`. Tree `ba142ba9e5300218857cc5c87a97c945a2363789`. Cha r1 `30415a143f5019046e2c168bfd986b1952284e87`. Cha của r1 là base `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d`. Clone không có ref `origin/master` (truy vấn ref trả 128). Đã xác minh object, quan hệ cha và diff cục bộ. Chưa đo tip GitHub vào 04:46Z.
- Patch-id ổn định `d27634ac41ef35bbb4749251ef004f1f1c37e63d`. Bản tự trích và `../m1-r2.patch` cùng SHA-256 `ea97a6225fd94b678a2d645c4017494ff058f7668878c295814de9acb39b6088`. Chênh lệch base → r2 đúng hai tệp trong phạm vi Issue #2250, gồm `.claude/dev/packet_loop.py` +51/−16 và `.claude/dev/packet_loop_test.py` +281/−9. Riêng r1 → r2 lần lượt +7/−4 và +131/−15. Tên tệp Python dưới đây tính từ `.claude/dev/`.
- Theo chỉ thị trực tiếp, `../i-m1.rb` và bản chụp launcher, đây là review chỉ đọc ứng viên trước lease. r2 là lượt bản vá. Chưa có bộ revision/spec_hash/generation của lease thi công để xác minh. SHA-256 của chỉ thị `862fc49b7dad452b888361ef4bdd46ada95fd08083ff4a13b0359d721b723e82` khớp `run.json`, `checkpoint.json` và `../rvm1-2.sha`. Reviewer chỉ ghi ra `/tmp/wp2250-m2` và các kho thử tạm.
- Run `815361586d2643fa821fd52656dc7b48`, `openai_codex / codex_cli / machine`, họ `openai` theo launcher. Sandbox thực tế `workspace-write`, reviewer giữ checkout chỉ đọc. Model và effort phục vụ theo receipt ở trạng thái `KHONG_DO_DUOC`. Trailer của hai commit trỏ Claude `session_015Gtxrc81NPbVKkL5rgy99i`. Chưa có receipt runtime độc lập cho Executor. Không đăng GitHub.
- Classifier `ops/lease_publish.py::_tinh_lop_tu_write_set` trả `sensitive`. Windows theo ADR-0060 M3 bước 1 không thuộc làn lưu trữ, bước 2 chạm `.claude/dev/**` nên dừng ở `required`. Hàm `_phan_loai_windows` trả cùng kết quả. M9 áp dụng. Theo miễn trong chỉ thị, không chạy Windows thật, CI Windows, full mutant audit hoặc full selftest.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn r1 là `/tmp/wp2250-m1/bao-cao.md` và `ma-1.json`, SHA-256 JSON `5aff93a1ab902e1bfbcdef8b51c0314835c0c9a068e2be2f343074ebbeee587a`. Các nhãn dưới đây đánh giá từng biểu hiện. Bảng lớp xét thêm mọi biểu hiện phát hiện ở r2.

| ID | Nhãn | Bằng chứng đo trên r2 |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | `graphs.log`, `suffix.log` ghi đích thật và hậu tố cùng tồn tại cho 0, bản base cho 12. Chỉ còn hậu tố cho 12, bỏ so tên ref cho 0. Hai thứ tự ref có OID khác nhau đều chọn đúng trên HEAD trong `diagnose.log`. |
| F02 | ĐÃ VÁ THẬT | `graphs.log`, `more.log`, `mb.log` ghi Git 0 cho qua, 1 chặn vì không là tổ tiên, 128 chặn với KHÔNG ĐO ĐƯỢC. Hai đột biến gộp và bỏ nhánh lỗi đều bị bắt đúng thông điệp. |
| F03 | ĐÃ VÁ THẬT | `anchors.log` ghi 0 mỏ neo thiếu trên 2.459 đăng ký r2 và 2.421 nền. Dòng 14571 có đúng một neo trong mã, `m1174_legacy_env_isolation` làm đỏ 1 ca đích, 5 đối chứng xanh, rc 0 trong `oneanchor.log`. |
| F04 | VÁ HỜ | `probe.log` cho thấy 8/9 đột biến cũ bị bắt. Bỏ `--heads` còn xanh nhưng hậu tố tag nay đã được lọc đúng. Quan trọng hơn, `fetch` tại dòng 23377 cập nhật ref theo dõi nên chưa tái tạo đồ thị r1 có cả hai ref cũ. Thay tip bằng ref theo dõi ở riêng P hoặc Q đều qua 34/34 và cho 0 thay vì 12 trên đúng đồ thị đó. |
| F05 | ĐÃ VÁ THẬT | `legacy.log` ghi HEAD trùng base 16/16 tổ hợp. Ba đột biến cũ gây lệch 2, 2, 4 tổ hợp. Cả ba và hai đột biến liên quan `GIT_`, `git_ssh` đều làm đỏ đúng ca môi trường ở r2. |
| F06 | ĐÃ VÁ THẬT | `boundary.log` kiểm riêng nội dung, mode, xóa. HEAD cho 12/12/12, sửa phép so ở 3303 thành `ban(c)[7:] != goc[7:]` cho 12/0/12. Đột biến ở 23470 nay chỉ chết vì mode. |
| F07 | ĐÃ VÁ THẬT | `sweep.log` ghi 12/12 ca `k2g2210_` xanh ở từng nền GIT_NAMESPACE, GIT_INDEX_FILE, GIT_GRAFT_FILE, GIT_NO_REPLACE_OBJECTS. Môi trường được hoàn nguyên. `fixtures.log` xác nhận đối chứng graft và replace còn tác dụng. |
| F08 | ĐÃ VÁ THẬT | `pathcheck.log` ghi cả PurePosixPath và PureWindowsPath đều qua đối chiếu argv với `str(root)` ở 23439–23452. Mô phỏng đường dẫn trên Linux. |
| F09 | ĐÃ VÁ THẬT | `graphs.log` và `boundary.log` ghi rc 12 và K2 tập P lỗi. Khôi phục chữ ký r1 ở 9357 gây TypeError, ca `cong_c_k1_git_loi` tại 9676 đỏ. |
| F10 | ĐÃ VÁ THẬT | `graphs.log` ghi OID nhỏ nhất 1371f59ae165 trong hai commit sai, tip đã khôi phục a0aee4a4ace9. Thay C bằng tip hoặc đảo thứ tự làm đỏ đúng ca mới, mỗi đột biến đỏ cả 10/10 seed trong `order.log`. |

## FINDINGS

### Luật K2 trên HEAD

`packet_loop.py:3246–3258,3325–3338` lọc run theo PR, lấy run có id lớn nhất trong số khớp và đọc B từ `run["pull_requests"][0]["base"]["sha"]`. Dòng 2667–2688 giữ các khóa cho phép, lọc tên theo chữ hoa nhưng giữ nguyên khóa và giá trị gốc, đặt `GIT_NO_REPLACE_OBJECTS=1` và `GIT_GRAFT_FILE=os.devnull`. Đường mặc định và `sach=False` giữ quy tắc scoped, argv, env và timeout cũ trong các phép đo.

Dòng 3264–3304 đi qua `g` với `sach=True` ở cả sáu vị trí gọi Git. Sau kiểm đường dẫn và kho nông, K2 đọc đúng ref remote, kiểm object, kiểm tổ tiên, kiểm blob thường ở tip rồi kiểm sự có mặt tại B. P dùng `rev-list --ancestry-path B..M_tip`, Q dùng `rev-list H..M_tip`. Mỗi C trong giao được đọc theo OID tăng dần bằng `ls-tree -z --full-tree C -- wf` và so toàn bộ bytes với B. Chặn ở C khác đầu tiên. `trace.log` xác nhận thứ tự và 7/7 lỗi thử riêng đều cho 12 kèm KHÔNG ĐO ĐƯỢC. `dag.log` dựa trên tập tổ tiên tính độc lập từ danh sách cha của 37 commit, 18 tip, 72 cặp, đúng cả 36 lượt cho qua và 36 lượt chặn.

**Các finding dưới đây đều về độ phủ.** Các kết quả cho qua sai hoặc chặn oan nêu trong phản chứng chỉ xảy ra khi thay dòng trên bản sao. Mỗi đột biến được áp riêng.

### F04 · P2 · `doi-chung-va-do-phu-r1` · Chưa tách tip remote, ref theo dõi và HEAD đang checkout

`packet_loop.py:3300–3301`, `packet_loop_test.py:23352–23355,23375–23380,23493–23495`. Ca `nhanh_cu` làm cũ nhánh master cục bộ nhưng gọi fetch, nên `origin/master` đã trỏ đúng M. Các ca cũng để HEAD làm việc trùng H khi cần phân biệt Q.

Trong `more_probes.log`, thay riêng `{m_tip}` bằng `refs/remotes/origin/{target_branch}` ở P hoặc Q, hoặc thay `{h}..` bằng `HEAD..` ở Q, cả ba bản đều xanh 34/34. Trong `diagnose.log`, B = c340116a06dd, H = c62656732fbe, M = df842b288686. Giao chỉ có M và workflow M khác B. Giữ object M, đưa ref theo dõi về B hoặc checkout M trong khi PR vẫn ở H. HEAD trả 12, mỗi bản sai tương ứng trả 0.

Sau fetch trong kho thử, đặt lại riêng ref theo dõi về B. Kiểm bằng `cat-file` rằng M vẫn có cục bộ, rồi đòi 12 đúng thông điệp và đúng C. Thêm lượt HEAD làm việc khác H. Giữ một lượt hợp lệ để tránh chấm nhầm lỗi thiếu object là đã bắt được sai đầu mút.

### F11 · P2 · `k2-nguon-goc-nhanh-dich` · Hai ref trong ca va chạm trỏ cùng một commit

`packet_loop.py:3271–3273`, `packet_loop_test.py:23390–23393,23400–23401`. Ca `hau_to_va_that` đặt cả hai ref ở B. Thay `dung[0].decode` bằng `dong[0][0].decode` hoặc `dong[-1][0].decode` đều qua 34/34. Khi master thật ở M đổi workflow và nhánh cùng hậu tố ở B, Git đặt `a/refs/heads/master` trước master, `team/refs/heads/master` sau master. HEAD chặn đúng 12 cả hai lần. Bản lấy dòng đầu và bản lấy dòng cuối lần lượt cho 0 ở thứ tự tương ứng.

Đặt OID khác nhau, thử cả hai thứ tự, kiểm OID có tên đích và thêm đối chứng đổi vai B/M để phát hiện cả chặn oan. Đừng buộc thứ tự liệt kê của Git. Với dữ liệu giả, thử thêm hai dòng đúng tên và một dòng cụt bên cạnh dòng hợp lệ. Đổi `len(dung) == 1` thành `dung` hoặc bỏ `all(len(t) == 2 for t in dong)` đều qua 34/34 và cho 0 thay vì 12 trên dữ liệu tương ứng. Xem `probe.log`, `more_probes.log`, `diagnose.log`.

### F12 · P2 · `k2-phan-loai-loi-git` · Chưa bắt được trường hợp Git bị ngắt

`packet_loop.py:3269,3278`, `packet_loop_test.py:23404–23407`. Bỏ điều kiện `if xa[0] == 0 else [[]]` hoặc thay `if mb != 0` bằng `if mb > 1` đều qua 34/34. Trong `diagnose.log`, giữ stdout hợp lệ của ls-remote nhưng cho rc −15. Trong `mb.log`, cho merge-base trả −1 hoặc −15 sau khi có object hợp lệ. HEAD trả 12 với KHÔNG ĐO ĐƯỢC, mỗi bản sai trả 0. Chính `_git_do` trả −1 khi không thực thi được lệnh.

Bọc riêng hai lời gọi trên kho có B = M, kiểm 0, 1 ở merge-base, 128 và rc âm. Giữ nguyên stdout khi thay rc và xác nhận vị trí dừng. Tránh sửa các lệnh khác khiến ca đỏ trước khi tới chốt. Không yêu cầu bổ sung ca lỗi chọn lọc cho rev-list hoặc ls-tree của #2201.

### F13 · P2 · `doi-chung-va-do-phu-r1` · Nhánh cũ chưa phân biệt môi trường rỗng và kế thừa

`packet_loop.py:2680–2686`, `packet_loop_test.py:23432–23452`. Đổi `if env is not None` thành `if env` qua 34/34. Khi môi trường cha chỉ chứa GIT_DIR trỏ thư mục ngoài kho, bộ lọc scoped trả `{}`. Base và HEAD truyền tường minh môi trường rỗng, Git thật đọc đúng HEAD với rc 0. Bản sai bỏ khóa env, Git thừa kế GIT_DIR và trả 128. Ở đường không scoped cả ba đều trả 128 như mong đợi. Xem `empty.log` và `paired.log`.

Bổ sung môi trường chỉ chứa khóa bị loại và kiểm cả sự hiện diện lẫn giá trị env. Trong cùng ma trận, đóng băng đồng hồ và đếm lần gọi. Bỏ chốt `remaining<=0` vẫn qua 34/34 nhưng tạo lời gọi timeout −1 khi đã hết hạn. Bỏ trần `min(300,…)` cũng qua 34/34 nhưng truyền 801 thay vì 300. Hai thay đổi khác là timeout cố định 300 và bỏ kiểm sau hạn cũng sống trong bộ 34, song ca riêng `wp1174_lifecycle_first_publication` đã bắt hai thay đổi này. Giữ ca hết hạn riêng với ca gọi thành công và tránh dùng thời gian thực cho khẳng định sát biên.

### F14 · P2 · `doi-chung-va-do-phu-r1` · Chưa phân biệt B của run được chọn và B của run đầu danh sách

`packet_loop.py:3325–3338`, `packet_loop_test.py:22972–23007,23162–23169`. Đổi riêng `run["pull_requests"]` ở 3338 thành `runs[0]["pull_requests"]` qua 34/34. Có hai phản chứng trên cùng fixture CLI.

- Trong `diagnose.log`, phần tử đầu là một run push có base bằng M. Run PR được chọn có base B. M thay workflow, HEAD chặn 12 nhưng bản sai cho 0.
- Trong `paired.log`, run PR số 100 có base B, run PR số 101 có base M. HEAD cho 0 theo run mới nhất ở cả hai thứ tự. Bản sai trả 12 khi 100 đứng trước, 0 khi 101 đứng trước.

Dùng `_k2g_copy_run` tạo hai run với B khác nhau, giữ hợp lệ jobs, suite, thời gian và head. Đảo thứ tự danh sách, kiểm cả quyết định lẫn B trong thông báo. Giữ K0, K1, K6 xanh để không nhận nhầm rc 12 ở cổng khác.

### F15 · P3 · `dieu-kien-va-dau-ra-ca-comment` · Thông báo có thể gắn nhầm B, H, tip hoặc nhánh

`packet_loop.py:3302–3304`, `packet_loop_test.py:23409–23416`. Ca mới khóa C và đột biến đảo thứ tự. Thay riêng B bằng M, H bằng M, M bằng C, tên nhánh bằng master hoặc bỏ tên workflow đều qua 34/34. Trên nhánh rel, C = df842b288686, tip đã khôi phục aa5376053d99, B = c340116a06dd, H = c62656732fbe. HEAD báo đúng cả năm trường và C. Cả năm bản sai trả 12 nhưng lệch trường tương ứng trong `diagnose.log`.

Bỏ `sorted` ở 3302 còn qua 34/34 với seed 3. Khi cố định ngày commit và chạy riêng ca kiểm C, đột biến này sống ở seed 3, 4, 5, 6 và chết ở 6 seed còn lại. HEAD xanh 10/10. Đây là độ nhạy của phép thử. Mã r2 chọn C tất định.

Cho các OID và nhánh khác nhau như trên, kiểm từng trường theo vai trò trong thông báo. Đừng khóa nguyên văn phần hướng dẫn. Có thể dùng một đối chứng mức hàm trả kết quả giao theo thứ tự ngược OID để ca bỏ sắp xếp luôn đỏ, tránh phụ thuộc hash seed.

### F16 · P3 · `doi-chung-va-do-phu-r1` · Đối số đường dẫn và một số cờ Git chưa được kiểm trực tiếp

`packet_loop.py:3268,3274,3281,3288`, `packet_loop_test.py:23235,23358`. Cố định đối số cuối của ls-tree thành `.github/workflows/ci.yml` qua 34/34. Trong `argv.log`, dùng workflow hợp lệ `.github/workflows/a b.yml` không đổi từ B đến M. HEAD cho 0, bản cố định đường dẫn chặn 12 vì đọc nhầm tệp. Tác động hiện giới hạn ở hợp đồng hàm, vì `CHECK_BAT_BUOC` ở 2643 đang dùng ci.yml.

Bỏ riêng `--heads`, `^{commit}` hoặc `--` cũng qua 34/34. Dấu vết argv phân biệt được cả ba. Chưa chứng minh khác quyết định trên kho hợp lệ ở ba biến thể này. Bỏ riêng kiểm loại blob hoặc đường dẫn trong header cũng qua 34/34, chỉ phân biệt được bằng output giả lập sai loại hoặc sai đường dẫn trong `argv.log`. Khi đó HEAD cho 12, bản bỏ kiểm cho 0.

Thêm lượt mức hàm với đường dẫn thứ hai và bọc `_git_do` để ghi argv, cwd, `sach` rồi chuyển tiếp tới Git thật. Kiểm theo giá trị của từng tham số. Giữ test tích hợp để tránh tình trạng hàm giả tự tạo đáp án.

## BẢNG LỚP

Nguồn chung là wp2250 mã lượt 1 ở `30415a143f5019046e2c168bfd986b1952284e87` và lượt 2 ở `a69a2bf2896da99c1a724376e5a7baca6b86f3b5`. Có 7 finding mở trong 4 lớp. Số đột biến đo riêng ghi trong `ma-tran.md`.

| class_slug | r1 | r2 còn mở | Cao nhất | Cách vá chung và phép kiểm đóng |
|---|---|---|---|---|
| `k2-nguon-goc-nhanh-dich` | F01 | F11 | P2 | Tách OID của ref thật và ref cùng hậu tố. Cả hai thứ tự, chỉ hậu tố, dòng trùng và dòng cụt phải phân biệt được. |
| `k2-phan-loai-loi-git` | F02 | F12 | P2 | Bọc theo tên lệnh và giữ stdout. Chỉ rc 0 được đi tiếp, rc 1 của merge-base phải được phân biệt với rc âm và 128. |
| `neo-va-ngu-nghia-dot-bien` | F03, F06 | Đóng | — | Neo đúng một lần, đích đỏ vì đúng tính chất và đối chứng xanh. Đã đo riêng m1174 và ba lượt so workflow. |
| `doi-chung-va-do-phu-r1` | F04, F05, F07 | F04, F13, F14, F16 | P2 | Dùng đầu vào có giá trị khác nhau và ghi tham số thực. CLI tách run, ref và H. Mức hàm tách env, deadline và đường dẫn vì CLI cố định wf và không truyền deadline cho K2. |
| `dieu-kien-va-dau-ra-ca-comment` | F08, F09, F10 | F15 | P3 | Đòi đúng trường C, M, B, H, nhánh và đường dẫn. Dùng thứ tự duyệt bất lợi để phát hiện bỏ sorted. |

Tập U có 5 lớp. Chỉ lớp neo đột biến đóng trọn, nên |F|/|U| = 1/5 = 20%. Không có slug mới hoặc lớp từng đóng rồi mở lại. Đây là chuyển tiếp đầu tiên của chuỗi mã wp2250. Theo số đếm được giao, ba lớp `k2-nguon-goc-nhanh-dich`, `doi-chung-va-do-phu-r1`, `dieu-kien-va-dau-ra-ca-comment` ở lần 4, `neo-va-ngu-nghia-dot-bien` dừng ở lần 3 và `k2-phan-loai-loi-git` ở lần 2. Chưa chạm lần 5 hoặc hai chuyển tiếp thấp liên tiếp. Mỗi lớp ở lần 4 cần mục xét lại mới của điều phối. F04 xuất hiện hai lượt, cần áp chốt cùng ID nếu ghi qua đường state theo ADR-0069 Q4. Không suy ra quyền tiếp tục vá.

**Ghi chú về bằng chứng.** Bản đọc lại `../c2250-x1.rb` của comment 8273790327 ghi `spec_sha256` dài 40 ký tự và ghép bốn slug trong một giá trị `lop=`. Theo Q6, trường đó cần 64 hex hoặc null và từng lớp cần dòng đo riêng. Tôi giữ số đếm do chỉ thị giao, chưa xác nhận mục sổ này đủ điều kiện neo. Đây là giới hạn về điều phối, ngoài các finding mã.

## TỰ ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, core.abbrev 7, Ruff 0.17.8. Chạy ở gốc checkout. Đặt `D=/tmp/wp2250-m2`, `O=/tmp/wp2250-m1`, `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `RUFF_CACHE_DIR=$D/ruff-cache`. Các kho thử dùng remote trên đĩa tạm. rc của script thu số liệu cho biết script có chạy xong, kết quả của từng đối tượng đo nằm trong log.

| Lệnh hoặc nhóm lệnh | rc | Bằng chứng |
|---|---|---|
| `git diff af10b8c HEAD \| git patch-id --stable`, `git diff --check af10b8c HEAD`, `git diff --check 30415a1 HEAD` | 0 và 0 trong pipeline, 0, 0 | Patch-id khớp, không lỗi khoảng trắng. Lưu `diff.patch`, `diff2.patch`, `numstat.txt`. |
| `git archive af10b8c .claude/dev` và `git archive HEAD .claude/dev` qua tar vào `$D/base` và `$D/head` | 0 | Đối chiếu SHA-256 hai tệp của bản sao r2 khớp checkout. `$D/ab` chỉ thay packet_loop.py bằng nền. |
| `python3 /tmp/claude-0/s/434947052215/scratchpad/rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null` | 0 | `focus.log` ghi 34/34, bỏ qua 0, 75 dòng đích đỏ có 3 đối chứng sống mỗi dòng, `TT_MANH: rc=0 ca=34 dot_bien=75 luot=75`. |
| `python3 -m ruff check --select F --output-format concise .claude/dev/packet_loop{,_test}.py` tại checkout và `$D/base` | 1, 1 | Bare lint failed. Mỗi bên 16 lỗi. Chỉ hai F841 dịch 35 dòng, đối chiếu sau chuẩn hóa rc 0, delta 0. |
| `python3 -B -c 'import runpy,sys; e,n=runpy.run_path(".claude/dev/ci_dang_ky_test.py")["loi_ruff_ci"]();print("RUFF_CONTRACT",n,e);sys.exit(bool(e) or not n)'` | 0 | `contract.log` ghi `RUFF_CONTRACT 3 []` cho kiểm pin/probe YAML. |
| `python3 "$D/reverse.py"` | 0 | `k2g2210_nhanh_phu_truoc_b_cho_qua` xanh trên r2, đỏ trên bản ghép, CLI 12 “tệp workflow đã đổi”. |
| `python3 "$D/adjust.py"`, rồi `python3 "$D/<tên>.py"` với anchors, oneanchor, pathcheck, trace, graphs, more, decoy, suffix, legacy, sweep, fixtures | 0 mỗi lệnh | `replay.log` và log cùng tên. Chép script r1, đổi số ca, neo dòng, tên biến của bộ lọc ref, cấp c.tmp, đổi kỳ vọng đường dẫn Windows sang xanh. Quét tĩnh toàn bộ neo, thực thi riêng m1174 và ca liên quan. |
| `python3 "$D/probe.py" heads noDash noStrict tipBlob path baseH qPrev fullTree caller scope deadline prefix fixed oid order blob755 Pdest Qdest allowCase noRemote noMode noMissing noZ strictP strictQ prBase unsanitized{3266,3268,3274,3276,3281,3294}` | 0 | 26 đột biến r1 chạy lại từng bản qua 34 ca. Trong 20 bản từng sống, 15 bị bắt, 5 còn sống. Bỏ riêng g tại sáu vị trí đều làm đỏ ca biến Git thừa kế. |
| `python3 "$D/more_probes.py" stalePP staleQQ Qhead firstLine lastLine mislabel noRc noAll noSha fixedTimeout afterDeadline beforeDeadline fixedWf noPeel noPrB noMsgH noMsgTip fixedBranchMsg noMsgWf` | 0 | `more_probes.log` và `probes/<tên>/result.json`. |
| `python3 "$D/<tên>.py"` với diagnose, boundary, order, dag, empty, mb, argv, paired | 0 mỗi lệnh | Phản chứng, đối chứng và phép đo bổ sung trong log riêng, gồm cả ba đột biến ifEnv, noCap, posMb qua đủ 34 ca. |
| `PYTHONHASHSEED=3 GIT_AUTHOR_DATE=2025-07-07T02:03:04Z GIT_COMMITTER_DATE=2025-07-07T02:03:04Z python3 "$D/probe.py" noSort` | 0 | `seed3.log` ghi 34/34 trên bản bỏ sorted. |
| `python3 "$D/matrix.py"` | 0 | `ma-tran.md` ghi dòng, neo, thay thế và ca đổi màu. Trong 49 bản chạy qua đủ 34 ca có 21 bản bị bắt và 28 bản còn xanh. Sáu bản bỏ g chạy riêng trên ca nhắm đích, cả sáu bị bắt. |
| `python3 "$D/make.py"`, `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m2/ma-2.json --truoc /tmp/wp2250-m1/ma-1.json` | 0, 0 | `kiem-verdict HỢP LỆ: wp2250 ma-2 ket_luan=changes_requested` |
| `python3 "$O/snapshot.py" "$D/before"`, `python3 "$D/snapshot.py" "$D/after"`, `cmp "$D/before" "$D/after"` | 0 mỗi lệnh | 22.926 tệp kể cả Git. Hai danh sách mode, đường dẫn và băm nội dung có cùng SHA-256 `79a8ce156ea3f72b90588a93254eb5e519b8867b843b45eb40ac3722eecd0dd3`. HEAD/tree, index, diff giữ nguyên. Không có tệp untracked hoặc ignored, chỉ có thư mục .codex/ rỗng. |

**Trạng thái và giới hạn**

- `passed` cho tập trung, đối chứng ngược, phân loại, kiểm mỏ neo, hợp đồng Ruff, delta Ruff, đối chiếu đồ thị, validator và so snapshot. Hai mốc chỉ chứng minh không có delta quan sát được ở checkout được giao. Không quan sát kho nguồn riêng của Executor.
- `failed` cho bare Ruff trên cả hai bản. Độ phủ còn thiếu như các finding trên. Ca đỏ trên bản ghép và trên đột biến là kết quả chủ đích của đối chứng.
- `skipped` bằng 0 trong bộ 34 ca. `not_run` cho CI, Windows thật, full mutant audit, full selftest. Khi mô phỏng riêng nhánh chọn dữ liệu nt trên Linux, ca môi trường không đưa khóa chữ thường vào thử nên hai đột biến bỏ upper không bị bắt. Đó là giới hạn mô phỏng. Bộ đột biến CI riêng chạy trên Ubuntu.
- Không suy số lỗi chức năng từ số đột biến còn sống. Đã tách các thay đổi chỉ làm lệch argv, kiểm trên đầu ra giả lập và các trường hợp đã có ca ngoài bộ 34. `noSha` dùng dòng giả không phải OID nên chỉ ghi số đo. Mô phỏng hàm giả nhận nhưng không chuyển tiếp kwargs vẫn qua ca K1. Ca đó chỉ khóa lỗi chữ ký cũ. Không tính độ phủ lỗi chọn lọc #2201 hay kênh cấu hình #2197 thành finding. Không tuyên bố đã thử mọi đột biến có thể có.

## VERDICT

`changes_requested` trên `a69a2bf2896da99c1a724376e5a7baca6b86f3b5`. Còn 0 P0, 0 P1, 5 P2 và 2 P3. Chín finding cũ đã vá thật, F04 còn mở, sáu finding mới F11–F16. JSON `/tmp/wp2250-m2/ma-2.json` có SHA-256 `e2ff7cd2155208e8e5f52585bd2257ac93cd16c32ca9ba1c7fa0e09b73c2711d`.

KET_LUAN: request_changes
