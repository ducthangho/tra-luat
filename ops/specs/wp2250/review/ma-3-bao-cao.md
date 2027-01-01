# Review mã wp2250 · lượt 3

**Đề nghị sửa F17 trước khi duyệt.** K2 chặn oan trên checkout sạch khi tên thư mục trùng khoảng commit cần duyệt. Tái hiện ngắn nhất bằng `python3 -B /tmp/wp2250-m3/f17.py` từ gốc checkout. Các vấn đề về độ phủ có mức P3 theo tiêu chí chủ kho giao cho lượt này.

## ĐỊNH DANH ĐÃ KIỂM

| Mốc | Giá trị |
|---|---|
| Kho và nhánh | `https://github.com/ducthangho/tra-luat.git` · `m1-k2-base-b` · `/tmp/claude-0/s/434947052215/scratchpad/rvm1` |
| Base nghiệm thu | `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` |
| r1 và r2 | `30415a143f5019046e2c168bfd986b1952284e87` → `a69a2bf2896da99c1a724376e5a7baca6b86f3b5` |
| HEAD r3 và reviewed_sha | `4648541b219d23489a32a2cb1d2ee0adbf58b51a` |
| Tree | `9c66e687f9d9e846869bfc5144692750e8271eb9` |
| Patch-id ổn định | `adb0d81cd5593a54c3df231627b5d0793ae3bf65` |
| SHA-256 diff | `b9e5351a0fba43f3926191df6951ee6dd72cd36b3db1234c8d8713751659fdbc`, khớp `../m1-r3.patch` |
| SHA-256 chỉ thị | `09ed2e32a289d2f266b907374c1e2071e81f90fb385f85f7768f20a5cb8f5ee0`, khớp `../runs-rv/cd44bee2/prompt.snapshot`, `run.json`, `checkpoint.json` và `../rvm1-3.sha` |
| Reviewer | `openai_codex / codex_cli / machine`, họ `openai`, run `cd44bee2a06145f9b153da37f4a58da3`. Sandbox `workspace-write`. Làm việc chỉ đọc với checkout được giao. |

Chỉ thị được giao trực tiếp và bản đọc lại Issue #2250 ở `../i-m1.rb` xác định đây là review mã đóng băng trước lease. r3 là lần sửa ứng viên. Không có revision, spec_hash hay generation của lease thi công để chứng thực. Hai tệp trong phạm vi là `.claude/dev/packet_loop.py` (+51/−16) và `.claude/dev/packet_loop_test.py` (+379/−9). Từ r2 đến r3 chỉ tệp test đổi (+105/−7). Tên tệp trong findings tính từ `.claude/dev/`. Không thay đổi repository, không đăng GitHub.

Đã kiểm chuỗi cha, object và bản vá cục bộ. `git rev-parse --verify origin/master` trả 128 vì clone thiếu ref đó. Chưa xác minh tip GitHub lúc 04:46Z. Trailer của ba commit ghi Claude, phiên `session_015Gtxrc81NPbVKkL5rgy99i`. Chưa có receipt runtime độc lập của Executor. Tại thời điểm lập báo cáo, model và effort phục vụ theo launcher là `KHONG_DO_DUOC`. Trạng thái cuối của launcher và băm stdout do phiên thu kết quả xác minh sau run. Verdict này chỉ đánh giá nội dung trên SHA đã giao.

**Review Class và Windows.** Classifier `ops/lease_publish.py::_tinh_lop_tu_write_set` trả `sensitive`. ADR-0060 M3 bước 1 không khớp làn lưu trữ. Bước 2 khớp cả hai tệp trong `.claude/dev/**`, dừng ở `required`. `_phan_loai_windows` cho cùng kết quả. M9 áp dụng. Chỉ thị lượt này miễn chạy CI Windows, máy Windows, full mutant audit và full selftest. Không suy kết quả Windows từ Linux.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `/tmp/wp2250-m2/{bao-cao.md,ma-tran.md,ma-2.json}` trên r2. SHA-256 của JSON là `e2ff7cd2155208e8e5f52585bd2257ac93cd16c32ca9ba1c7fa0e09b73c2711d`. Bảng dưới xét từng biểu hiện. Bảng lớp còn xét các biểu hiện mới cùng cơ chế.

| ID | Nhãn | Bằng chứng tự đo trên r3 |
|---|---|---|
| F04 | ĐÃ VÁ THẬT | `diagnose.log` cho thấy khi ref theo dõi ở B hoặc checkout ở M khác H, HEAD trả 12, còn stalePP, staleQQ và Qhead đều trả 0. Trong `fixtures.log`, các ca ref_theo_doi_cu và head_khac_h bắt đúng cả ba. |
| F11 | ĐÃ VÁ THẬT | `diagnose.log` ghi hai thứ tự của ref thật và ref cùng hậu tố khác OID. HEAD trả 12, bản lấy dòng đầu hoặc cuối tương ứng trả 0. `fixtures.log` cho thấy cả hai đột biến đó lẫn bỏ kiểm đếm và bỏ kiểm dòng cụt đều bị bắt. Đối chứng đổi vai B/M xanh trên HEAD. |
| F12 | ĐÃ VÁ THẬT | `diagnose.log` và `mb.log` ghi ls-remote −15 giữ stdout, merge-base −1, −15 và 128 đều trả 12 kèm KHÔNG ĐO ĐƯỢC. Với merge-base 0 thì qua, 1 thì chặn vì không là tổ tiên. Các bản noRc và posMb bị bắt ở ca loi_git_va_argv. |
| F13 | ĐÃ VÁ THẬT | `paired.log` và `empty.log` ghi scoped với môi trường sau lọc rỗng, base và HEAD đọc đúng HEAD với rc 0, ifEnv trả 128. `fixtures.log` bắt cả bỏ env rỗng, gọi Git sau hạn và bỏ trần 300. `legacy.log` khớp 16/16 với base. Biên bằng hạn và trần thấp hơn được đo riêng ở F19. |
| F14 | VÁ HỜ | `paired.log` và `fixtures.log` xác nhận ca mới bắt runs[0]. Trong `extra.log`, lastRun và lastSelected vẫn xanh 36/36 mỗi bản. `confirm.log` đảo thành [101,100], HEAD theo 101 cho 0 rồi 12 khi đổi B của hai run, hai bản lấy phần tử cuối cho 12 rồi 0. |
| F15 | ĐÃ VÁ THẬT | `diagnose.log` xác nhận đúng workflow, nhánh rel, C=df842b288686, M=aa5376053d99, B=c340116a06dd và H=c62656732fbe. Năm thay đổi trường đều làm đỏ commit_gay_chan_dung. `order.log` ghi HEAD xanh 10/10 seed, bỏ sorted, đảo thứ tự hoặc báo tip thay C đều đỏ 10/10. |
| F16 | ĐÃ VÁ THẬT | `argv.log` ghi 9 lời gọi đúng trên nhánh rel với a b.yml. Cố định ci.yml dẫn đến 12 thay vì 0. Bỏ --heads, phần bóc commit hoặc dấu -- của ls-tree bị phát hiện qua argv. Bỏ kiểm loại và đường dẫn khiến hai đầu ra giả được nhận, nay cả hai bị ca loi_git_va_argv bắt. F17 liên quan hai lệnh rev-list. |

## FINDINGS

### F17 · P2 · `k2-phan-cach-revision-duong-dan` · Git hiểu khoảng commit là tên đường dẫn

**Vị trí.** `packet_loop.py:3294,3300–3301` và `packet_loop_test.py:23447–23453`. Hàm `tap` truyền khoảng commit cho Git mà không chấm dứt phần revision. Git tra cả đường dẫn tương đối với thư mục hiện hành. Tên thư mục trùng khoảng làm Git từ chối lệnh trước khi trả tập commit.

**Phản chứng trên HEAD nguyên trạng.** Trong `f17.py`, B = M = `c340116a06ddb0fb27a9a90b90fe79519fcb9cbc`. H = `86e386155bc6c9c82e0fa0f0e3ce39ca11a4c936` theo dõi `<B>..<B>/report.md`, với hai OID đầy đủ. Checkout sạch ở đúng H, run PR có base B và remote thật trên đĩa có tip B. Không commit nào ở sau B, nên P và giao đều rỗng. CLI `kiem-merge` trả **12**, chỉ thiếu K2, báo `KHÔNG ĐO ĐƯỢC: K2 tập P lỗi`. Git thật trả 128, `both revision and filename`. Đổi tên thư mục bằng cách thêm `.txt` thì CLI trả 0. Cùng dữ liệu, cùng mã HEAD, gọi hàm từ `docs/` cũng trả 0. CLI của base trả 0 từ gốc.

Đây là lỗi dựng đối số trên đầu vào hợp lệ. Không giả rc hay stdout. Xử lý rc 128 bằng cách dừng là đúng. Việc K2 tạo ra sự nhập nhằng khiến phép đo phụ thuộc tên thư mục, dù lịch sử và workflow không thay đổi. Phản chứng này tách biệt với nợ ca giả lỗi Git #2201.

| Kho thử sạch | Kết quả mong đợi | HEAD khi trùng P hoặc Q | Bản đối chứng có dấu phân cách |
|---|---|---|---|
| M = B | 0, giao rỗng | 12, lỗi tập tương ứng | 0 |
| M là con B, giữ workflow | 0, giao chỉ có M | 12, lỗi tập tương ứng | 0 |
| M là con B, đổi workflow | 12, nêu M khác B | 12, báo không đo được | 12, nêu đúng M khác B |

`ranges/results.jsonl` lưu 18 lượt CLI gồm cả đối chứng không trùng. Với P, thư mục ở ngay H. Với Q, dùng một checkout sạch khác H chứa `<H>..<M>/report.md` trong khi đầu PR vẫn là H, như trường hợp cần tách checkout khỏi H của F04. Ca P tự nó đủ tái hiện lỗi trên checkout PR. `range_check.log` so cùng OID với base và kiểm cả hai vị trí gọi hàm.

**Đề xuất.** Trong `tap`, kết thúc phần revision của cả hai lệnh bằng `--` sau khoảng. Giữ nguyên `--ancestry-path` riêng cho P và không thêm đường dẫn lọc lịch sử. Sửa kỳ vọng hai argv ở dòng 23452, bổ sung hai ca thư mục trùng tên và một đối chứng thay đổi workflow. `range_check.log` ghi bản có dấu phân cách qua 35/36, chỉ đỏ kỳ vọng argv cũ. `controls.log` xác nhận kỳ vọng mới bắt đúng bản cũ và việc chỉ sửa P hoặc chỉ sửa Q vẫn để lệnh kia đỏ. Đặt dấu phân cách trước khoảng hoặc thêm đường dẫn phía sau có thể làm thay đổi tập commit cần so.

### F14 · P3 · `doi-chung-va-do-phu-r1` · Run có id lớn nhất luôn đứng cuối trong ca mới

`packet_loop.py:3328,3338`, `packet_loop_test.py:22972–22981,23472–23482`. Thay `max(ung, key=lambda r: r["id"])` bằng `ung[-1]` hoặc thay nguồn B `run["pull_requests"]` bằng `runs[-1]["pull_requests"]`. Cả hai lần đều qua 36/36. Với [101,100] và hai base lần lượt là M rồi B, HEAD trả 0, mỗi bản thử trả 12. Đổi hai base cho nhau, HEAD chặn 12 đúng C còn cả hai bản thử trả 0. Xem `confirm.log`. Sai quyết định chỉ xảy ra trên bản đột biến.

Trong `_k2b_b_cua_run_chon`, đảo danh sách sau khi đã gắn hai base, giữ nguyên ánh xạ id–suite–job. Kiểm đủ hai thứ tự và hai chiều quyết định. Nếu đảo trước khi gán theo chỉ số, fixture có thể vô tình đổi luôn base của run được chọn.

### F18 · P3 · `k2-phan-loai-loi-git` · Chưa kiểm đủ dấu của rc ở ba lệnh Git

`packet_loop.py:3266,3269,3274`, `packet_loop_test.py:23433–23437`. Ba bản riêng đều qua 36/36. Trong `confirm.log`, kho B = M có stdout hợp lệ. Chỉ thay rc của một lệnh trong mỗi lần thử.

| Dòng | Thay đổi | Đầu vào phân biệt | HEAD | Bản thử |
|---|---|---|---|---|
| 3266 | shallowRc chỉ so stdout `false\n` | rev-parse −15 | 12, dừng ở rev-parse | 0 |
| 3269 | remotePos đổi `== 0` thành `>= 0` | ls-remote 128 | 12, dừng ở ls-remote | 0 |
| 3274 | catNeg đổi `!= 0` thành `> 0` | cat-file −15 | 12, dừng ở cat-file | 0 |

Mở rộng bảng `gia` trong `_k2b_loi_va_argv` theo từng lệnh, giữ stdout và xác nhận lời gọi cuối. Nếu làm rỗng stdout cùng lúc, ca có thể đỏ qua nhánh khác dù chốt rc đã mất.

### F19 · P3 · `doi-chung-va-do-phu-r1` · Chưa khóa hai biên bằng hạn và giá trị timeout

`packet_loop.py:2680–2686`, `packet_loop_test.py:23507–23531`. `confirm.log` dùng đồng hồ cố định. Base và HEAD khớp nhau. Các bản thử dưới đây phân biệt được bằng đối số hoặc kết quả, dù bộ tập trung cho qua.

| Dòng | Đột biến | Đầu vào | HEAD và base | Bản thử |
|---|---|---|---|---|
| 2680 | capUnder đổi `min(300,…)` thành `min(30,…)` | giờ 100, hạn 901 | timeout 300 | 30 |
| 2680 | withoutLimit đổi 300 mặc định thành 30 | không truyền hạn | timeout 300 | 30 |
| 2681 | timeStart đổi `<=` thành `<` | bắt đầu đúng hạn 100 | không gọi Git | gọi với timeout 0 |
| 2685 | fixedTimeout truyền 300 cố định | giờ 100, hạn 101 | timeout 1 | 300 |
| 2686 | timeEnd đổi `>=` thành `>` | kết thúc đúng hạn 101 | rc −1 | rc 0 |
| 2686 | afterDeadline bỏ kiểm sau lệnh | hết giờ khi vừa nhận kết quả | rc −1 | rc 0 |

`boundary.log` cho thấy ca riêng `wp1174_lifecycle_first_publication` đã bắt fixedTimeout và afterDeadline ngoài bộ 36. Trong ca môi trường, dùng đồng hồ cố định, kiểm chính xác timeout, số lần gọi và kết quả. Tránh khẳng định sát biên bằng giờ thực vì độ trễ của máy có thể làm ca đổi màu.

### F20 · P3 · `doi-chung-va-do-phu-r1` · Đường trả lỗi của `_git_do`

`packet_loop.py:2688–2689`, `packet_loop_test.py:23507–23531`. Bỏ riêng từng lớp `subprocess.SubprocessError`, `OSError`, `ValueError` khỏi `except` trong noSubErr, noOSError, noValueError. Khi cho `subprocess.run` lần lượt ném `TimeoutExpired`, `OSError`, `ValueError`, base và HEAD trả `(-1, b"")`. Mỗi bản thử để lọt ngoại lệ tương ứng. Bằng chứng ở `confirm.log` và `ma-tran.md`.

Bổ sung bảng ngoại lệ tại mức `_git_do`, kiểm cả mặc định và `sach=True`. Chỉ đặt ngoại lệ ở hàm gọi tiến trình con. Nếu bắt mọi ngoại lệ trong chính test, ca sẽ che cả lỗi lập trình của fixture.

### F21 · P3 · `doi-chung-va-do-phu-r1` · Số bản ghi và số trường tại tip

`packet_loop.py:3285–3288`, `packet_loop_test.py:23443–23446`. Thay `len(muc) == 1` bằng `muc` hoặc `len(toks) == 3` bằng `len(toks) >= 2` đều qua 36/36. `headers.log` đưa vào hai bản ghi NUL với bản đầu đúng đường dẫn hoặc một header có thêm kích thước, vẫn có OID hợp lệ và rc 0. HEAD chặn 12, treeCount và hdrCount lần lượt cho 0. Đây là đầu ra dựng để đo chốt, chưa quan sát thấy Git trả như vậy với argv của HEAD.

Mở rộng hai ca header ở `_k2b_loi_va_argv`, giữ bản ghi đầu đúng và chỉ thêm phần dư. Nếu đổi cả tên hoặc loại blob, một chốt khác có thể làm đỏ trước.

### F22 · P3 · `dieu-kien-va-dau-ra-ca-comment` · Thông báo ở các nhánh chặn

`packet_loop.py:3265–3304`, `packet_loop_test.py:23116–23119,23370–23373,23428–23470`. `messages.log` ghi 36/36 trên **một bản phối hợp** tám thay đổi thuộc tám nhánh thoát khác nhau. Từng thay đổi đã được thử thêm trên đầu vào riêng, HEAD và bản thử đều cho 12 nhưng thông điệp khác. Không tính thành tám lượt chạy đủ bộ.

| Dòng | Đột biến | Đầu vào phân biệt |
|---|---|---|
| 3265 | pathMsg ghi `?` thay đường dẫn | `../wf` |
| 3273 | remoteMsg ghi `refs/heads/master` | nhánh absent không tồn tại |
| 3275 | branchMessage chỉ dẫn fetch master | nhánh rel với cat-file lỗi |
| 3277 | mbMsg nêu H thay B | B nằm trên rel, không là tổ tiên của master |
| 3278 | mbRcMsg nêu rc ls-remote thay rc merge-base | B không tồn tại, hai rc là 0 và 128 |
| 3289 | tipBadMsg nêu H thay tip | workflow vắng trên rel, H khác tip |
| 3291 | absentMsg nêu tip thay B | workflow chưa có tại B |
| 3304 | advice bỏ hướng dẫn cập nhật và chạy lại CI | có C đổi workflow ngoài H |

Ưu tiên kiểm các trường quyết định hành động như ref, OID và rc ngay tại ca tạo lỗi. Đối với lời hướng dẫn, chỉ khóa ý cần truyền đạt để tránh buộc giữ nguyên câu chữ. F15 đã khóa đủ sáu trường của thông báo commit vi phạm.

### F23 · P3 · `doi-chung-va-do-phu-r1` · Biên danh sách biến được giữ

`packet_loop.py:2667–2674`, `packet_loop_test.py:23488–23504`. Bản extraGit cho giữ thêm `GIT_PREFIX` ở điều kiện lọc. Bản envSuffix thay `[0-9]+` bằng `[0-9]*` trong tên khóa. `env_check.log` đưa vào 92 tên khóa, HEAD cho đúng 44 tên và giá trị mong đợi, giữ nguyên môi trường cha. Bản thứ nhất để lọt GIT_PREFIX, bản thứ hai để lọt hai tên GIT_CONFIG_KEY_ và GIT_CONFIG_VALUE_ thiếu chỉ số cùng hai dạng chữ thường. Đây là phép so từ điển Python. Không dùng cấu hình để đổi hành vi Git và không xét nội dung kênh cấu hình #2197.

Thêm các tên đó vào tập phải loại và giữ đối chứng chỉ số 0, nhiều chữ số. Khi thêm GIT_PREFIX, cũng cập nhật đáp án độc lập của nhánh cũ theo `_1174_git_env` ở dòng 5434. Nếu chỉ cập nhật dữ liệu đầu vào thì đáp án cũ sẽ sai.

### Những phần đã kiểm đúng và giới hạn

- `packet_loop.py:3246–3258,3325–3338` lọc run theo PR, chọn id lớn nhất rồi lấy B trong run đó. `2667–2689` lọc tên biến không phân biệt hoa thường, giữ nguyên tên và giá trị gốc ở các khóa được giữ, đặt `GIT_NO_REPLACE_OBJECTS=1` và `GIT_GRAFT_FILE=os.devnull`. Thử bỏ riêng từng nhánh trong 11 nhánh danh sách giữ đều làm đỏ ca môi trường.
- `3264–3304` gọi Git qua `g` với `sach=True` ở cả sáu chỗ. Thứ tự là đường dẫn, kho nông, đúng một ref remote khớp tên đầy đủ, object commit, quan hệ tổ tiên B–M, blob thường ở tip, sự có mặt tại B, P, Q rồi các C trong giao theo OID tăng dần. P dùng `--ancestry-path B..M`, Q dùng `H..M`. F17 nằm ở bước phân tách đối số. So sánh dùng toàn bộ bytes của `ls-tree -z --full-tree C -- wf` với bản B. Chốt vi phạm đầu tiên báo đúng C.
- Trong 72 lượt đối chiếu từ danh sách cha và 196 lượt trên hai nhánh song song đều không có sai khác. Phép thứ hai dùng bảy trạng thái gồm không đổi, đổi nội dung, đổi mode, symlink, thư mục, gitlink và xóa. Đã kiểm thứ tự các lần đọc đến C đầu tiên. Không suy độ đúng cho mọi đồ thị từ hai mẫu này.
- Trong ma trận, prBase còn làm ca đường dẫn lạ ném AttributeError do fixture thiếu a.base. Chỉ tính hai ca đỏ do AssertionError của bản đó làm bằng chứng phân biệt. Không tính noSha ở 3273 vào findings theo loại trừ dòng không phải OID. Trên dữ liệu giả có tên master thay OID, HEAD trả 12, bản chỉ xét chuỗi khác rỗng trả 0. Các lỗi chọn lọc của rev-list và ls-tree đã thử riêng trong `trace.log`, cả bảy đều dừng đúng và báo không đo được. Biến thể modeKind ở 3303 bỏ ba byte đầu vẫn xanh nhưng chưa tìm được cặp mục cây Git hợp lệ làm phép so khác kết quả. Không tính là một thiếu sót có phản chứng. Chưa có bằng chứng ca tự báo xanh khi chính mã HEAD sai trên đầu vào của ca.

## BẢNG LỚP

Các cột r1–r3 dùng đúng SHA trong bảng định danh. Giữ nguyên slug cũ. Danh sách máy đọc chỉ chứa lớp mở ở r2 hoặc có finding trên r3 theo hợp đồng `verdict_lop.v1`.

| class_slug | r1 | r2 | r3 còn mở | Cao nhất | Cách sửa chung và điều kiện đóng |
|---|---|---|---|---|---|
| `k2-phan-cach-revision-duong-dan` | — | — | F17 | P2 | Phân tách revision khỏi đường dẫn ở cả hai lệnh. P và Q trùng tên thư mục vẫn ra đúng kết quả khi workflow giữ nguyên và khi thay đổi. |
| `k2-nguon-goc-nhanh-dich` | F01 | F11 | Đóng | — | Phân biệt tên ref, OID và thứ tự. Hai thứ tự, đổi vai, chỉ hậu tố, trùng và cụt đều đã kiểm. |
| `k2-phan-loai-loi-git` | F02 | F12 | F18 | P3 | Bảng rc theo từng lời gọi, giữ stdout, kiểm điểm dừng. Bắt đủ ba bản ở F18. |
| `doi-chung-va-do-phu-r1` | F04, F05, F07 | F04, F13, F14, F16 | F14, F19, F20, F21, F23 | P3 | Mỗi lần tách một biến đầu vào và kiểm cả hai chiều. Đảo run ở CLI. Ở mức hàm, chốt timeout, ngoại lệ, byte trả về và môi trường vì CLI không điều khiển được chính xác đồng hồ và các đầu ra này. |
| `dieu-kien-va-dau-ra-ca-comment` | F08, F09, F10 | F15 | F22 | P3 | Kiểm từng trường của nhánh chặn được kích hoạt. Cần phát hiện thông báo gắn sai ref, OID, rc hay chỉ dẫn. |
| `neo-va-ngu-nghia-dot-bien` | F03, F06 | Đóng | Đóng | — | Không thiếu neo. Đã kiểm riêng m1174 và ba dạng thay đổi workflow. Không đưa lại lớp đã đóng từ r2 vào JSON. |

**Hội tụ.** Có 8 finding trong 4 lớp mở. Sáu biểu hiện cũ đã vá thật, một vá hờ và bảy finding mới. Trong bốn lớp mở r2, chỉ lớp nguồn gốc nhánh đích đóng trọn. Tỷ lệ r2 → r3 là 1/4 = 25%, sau 1/5 = 20% ở r1 → r2. Lớp phân cách revision và đường dẫn là lớp mới, không tham gia tử số. Không có lớp đã đóng rồi tái mở.

**Điểm dừng.** Hai chuyển tiếp dưới 50% liên tiếp đòi dừng vòng vá và đưa bằng chứng tới Review Rescue Checkpoint theo protocol §12 và ADR-0068. Theo lịch sử kế thừa trong `../i-m1.rb`, `../c2250-m2.rb` và `../c2250-x2.rb`, hai lớp độ phủ và thông báo từ lần 4 lên lần 5, lớp phân loại lỗi Git lên lần 3. Nếu áp dòng khai ADR-0069 Q4, chạm lần 5 là dừng cứng, tách phần còn lại. Không có spec lease trong gói này để chứng thực dòng khai đó. Không tự ghi sổ, mở lượt vá, chuyển nợ hay cấp quyền đi tiếp.

## TỰ ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, core.abbrev 7, Ruff 0.17.8. Đứng ở gốc checkout, đặt `D=/tmp/wp2250-m3`, `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `RUFF_CACHE_DIR=$D/ruff-cache`. Kho thử dùng remote trên đĩa. rc của script đo là trạng thái thực hiện phép đo. rc của Git và CLI trong đối chứng được ghi riêng.

| Lệnh hoặc nhóm lệnh | rc | Kết quả và hiện vật |
|---|---|---|
| `git diff af10b8c HEAD` qua `git patch-id --stable`, `git diff --check af10b8c HEAD`, `git diff --check a69a2bf HEAD` | 0/0, 0, 0 | Patch-id khớp. Lưu `diff.patch`, `diff3.patch`, `numstat.txt`. |
| `git archive af10b8c .claude/dev` và `git archive HEAD .claude/dev` giải bằng tar vào `$D/base` và `$D/head` | 0 mỗi lệnh | Bản sao đúng byte. `$D/ab` dùng test r3 và chỉ thay packet_loop.py bằng base. |
| `python3 /tmp/claude-0/s/434947052215/scratchpad/rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null` | 0 | `focus.log` ghi 36/36, bỏ qua 0. Mỗi đột biến trong số 95 đột biến có 1 ca đích đỏ và 3 đối chứng khác họ sống. `TT_MANH: rc=0 ca=36 dot_bien=95 luot=95`. |
| `python3 -m ruff check --select F --output-format concise .claude/dev/packet_loop{,_test}.py` trong checkout và ở `$D/base` | 1, 1 | Bare lint failed cả hai. Mỗi bên 16 lỗi. Hai F841 dịch 35 dòng. So đa tập đường dẫn, cột, mã và nội dung sau bỏ số dòng cho delta 0. `ruff-head.log`, `ruff-base.log`. |
| `python3 -B -c 'import runpy,sys; e,n=runpy.run_path(".claude/dev/ci_dang_ky_test.py")["loi_ruff_ci"]();print("RUFF_CONTRACT",n,e);sys.exit(bool(e) or not n)'` | 0 | `contract.log` ghi `RUFF_CONTRACT 3 []` cho pin và probe. |
| `python3 -B "$D/preflight.py"` | 0 | `preflight.log` kiểm SHA/tree, phạm vi, băm hai tệp, bản sao, delta Ruff, tập đích và đối chứng, class, M3. |
| `python3 -B "$D/reverse.py"` | 0 | `reverse.log` ghi k2g2210_nhanh_phu_truoc_b_cho_qua xanh trên HEAD, đỏ trên bản ghép với CLI 12 “tệp workflow đã đổi”. |
| `python3 -B "$D/f17.py"` tại checkout, `python3 -B ranges.py`, `python3 range_check.py`, `python3 -B controls.py` trong D | 0 mỗi lệnh | Bằng chứng F17 trong log cùng tên, `ranges/results.jsonl` và `ranges/suite.json`. Tách từng lệnh P, Q để xác định cả hai đều cần sửa. |
| `python3 -B "$D/<tên>.py"` trong D cho diagnose, argv, paired, trace, dag, legacy, order, mb, empty, boundary, graphs, sweep, anchors, pathcheck, more, decoy, suffix, fixtures | 0 mỗi lệnh | Riêng oneanchor chạy từ gốc bằng `python3 "$D/oneanchor.py"`. Chép script r2 vào D, chỉnh điều kiện số ca của probe từ 34 sang 36. `replay.log` và log riêng. 72/72 phép thử đồ thị. Không thiếu neo trên 2.479 đăng ký HEAD và 2.421 base. m1174 đỏ đúng đích, 5 đối chứng xanh. 60 đột biến k2g2210 làm đỏ đúng ca đích bằng AssertionError. |
| `PYTHONHASHSEED=3 GIT_AUTHOR_DATE=2025-07-07T02:03:04Z GIT_COMMITTER_DATE=2025-07-07T02:03:04Z python3 -B redo.py` trong D | 0 | `redo.log` chạy lại các đột biến r2, kèm hai bản posMb và ifEnv đo bởi mb.py và empty.py. Đối chiếu byte từng bản trong ma trận. |
| `python3 -B extra.py lastRun lastSelected modeKind shallowRc catNeg remotePos treeCount hdrCount timeStart timeEnd capUnder withoutLimit noSubErr noOSError noValueError envSuffix extraGit` | 0 | 17 bản đơn mới. Từng kết quả ở `probes/<tên>/result.json`. |
| `python3 -B <tên>.py` trong D cho confirm và messages. Dùng `python3 <tên>.py` cho names, kinds, headers và env_check | 0 mỗi lệnh | Log cùng tên. 196/196 cặp đồ thị và H đúng. Bản phối hợp thông báo 36/36. So từ điển môi trường, deadline, thứ tự run và lỗi giả lập với HEAD. |
| `python3 -B "$D/matrix.py"` | 0 | `ma-tran.md` đối chiếu đúng 55 bản r2. Trong 28 bản từng qua đủ 34 ca, 25 bản nay bị bắt. Còn fixedTimeout, afterDeadline và noSha. 17 bản đơn mới qua 36/36, gồm modeKind chưa có đầu vào phân biệt. Sáu bản bỏ g đều đỏ trên ca đo riêng. |
| `python3 -B "$D/snapshot.py" "$D/before"`, tương tự với after, rồi `cmp "$D/before" "$D/after"` | 0, 0, 0 | 22.931 tệp kể cả Git. HEAD/tree, index, diff, mode và băm nội dung khớp. Không có tệp untracked hoặc ignored, status chỉ liệt kê thư mục .codex/. SHA-256 của cả hai danh sách là `010cffdf6c0f162f461455edfe6aac934946478328bcb9e70872925191c1044e`. |
| `python3 -B "$D/make.py"` rồi `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m3/ma-3.json --truoc /tmp/wp2250-m2/ma-2.json` | 0, 0 | `kiem-verdict HỢP LỆ: wp2250 ma-3 ket_luan=changes_requested` |

**Trạng thái và giới hạn**

- `passed` cho bộ tập trung, đối chứng ngược, bộ phân loại, hợp đồng Ruff, delta Ruff, các phép kiểm đồ thị thông thường và kiểm neo. Xem kết quả máy kiểm verdict và snapshot ở bảng trên.
- `failed` cho K2 trên trường hợp F17 và bare Ruff ở cả base lẫn HEAD. Các lần đo thử ban đầu gặp K6 trên tệp không đuôi, một neo thông báo xuất hiện hai lần và chênh lệch số dòng do splitlines. Đã dùng thư mục có report.md để loại ảnh hưởng K6, neo riêng phần chỉ dẫn và đếm dòng theo LF. Các lần chạy lại đều có log. SyntaxWarning ở packet_loop_test.py dòng 3865 có trên cả hai bản.
- `skipped` bằng 0 trong 36 ca. `not_run` cho CI, máy Windows, full mutant audit và full selftest. Kiểm PureWindowsPath trên Linux chỉ mô phỏng dạng đường dẫn. Không tính bộ carrier wp1174 trong lượt tập trung.
- `not_measured` cho ref lịch sử trên máy chủ, checkout riêng của Executor, runtime của Executor và trạng thái cuối launcher. Hai snapshot chỉ so chênh lệch quan sát được ở hai mốc trên bản được giao. Không tuyên bố đã kiểm hết mọi đồ thị hay mọi đột biến có thể viết.

## VERDICT

**changes_requested** trên `4648541b219d23489a32a2cb1d2ee0adbf58b51a`. Còn **0 P0, 0 P1, 1 P2, 7 P3**. F17 chặn duyệt. Các P3 là bằng chứng độ phủ để phiên điều phối xử lý theo #2201. Không suy ra miễn trừ merge từ việc xếp P3. JSON `/tmp/wp2250-m3/ma-3.json` có SHA-256 `263dd8eb8dd3078d99735dc77b0596bd8b5807f3a371436b374d940f7ea5ac28`.

KET_LUAN: request_changes
