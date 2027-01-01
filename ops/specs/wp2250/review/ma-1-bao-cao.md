# Review mã wp2250 · lượt 1

## ĐỊNH DANH ĐÃ KIỂM

- Kho `ducthangho/tra-luat`, nhánh `m1-k2-base-b`, HEAD và `reviewed_sha` là `30415a143f5019046e2c168bfd986b1952284e87`, tree `69856c84f3f4ddae36f8d884a2e292a2d5eb1d6e`.
- Cha duy nhất và base là `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d`. Patch-id ổn định `8d081bb9be990739690bbbab70805a4a1215800f`. Cả diff tự sinh và bản đóng băng `../m1.patch` có SHA-256 `61c808992e03cfd6aa0e0cf227980c2c33188acda8f1ad65694d9255ad9b5ecc`. Diff chỉ gồm `.claude/dev/packet_loop.py` (+45/−13) và `.claude/dev/packet_loop_test.py` (+162/−6). Trong báo cáo, tên tệp Python được tính từ `.claude/dev/`.
- Lượt đọc độc lập theo chỉ định của chủ kho trong bản chụp và bản đọc lại Issue `../i-m1.rb`. Đây là ứng viên trước lease, đóng băng bằng patch-id. Chưa có revision, spec_hash và generation của lease thi công wp2250. Không suy quyền ghi hay approval từ lượt đọc này. Không đo lại remote GitHub. SHA-256 của `prompt.snapshot` khớp `run.json`, `checkpoint.json` và `../rvm1-1-prompt.md` ở giá trị `5965041c04fcdcd56d677c4a38e165794f4be708b64409171976ac8e235cf724`.
- Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `774c0181fcda45c69cb1c165a1b43bf4` theo launcher. Môi trường Linux, sandbox `workspace-write`, reviewer tự giữ checkout chỉ đọc. Model và effort phục vụ theo receipt chưa đo được. Trailer commit trỏ phiên Claude `session_015Gtxrc81NPbVKkL5rgy99i`, chưa có receipt riêng xác minh runtime Executor hoặc bên đăng GitHub.
- Classifier `ops/lease_publish.py::_tinh_lop_tu_write_set` cho `sensitive`. ADR-0060 M3 bước 1 không khớp làn lưu trữ, bước 2 khớp `.claude/dev/**`, dừng tại `required`. Hàm `_phan_loai_windows` cũng trả `required`. M9 áp dụng. Chỉ thị trong prompt miễn chạy Windows, CI Windows, full mutant audit và full selftest ở lượt này.

## FINDINGS

**Luật K2.** B đi từ đúng run qua bộ lọc tại `packet_loop.py:3324–3335`. Dấu vết Git thật ở `trace.log` xác nhận kiểm kho nông, đọc tip, kiểm commit và tổ tiên, đọc tip rồi B, tính P, Q, sau đó duyệt giao theo OID và so byte. Tất cả qua `g` với `sach=True`. Chưa thấy HEAD cho qua sai. Các ví dụ cho qua sai dưới đây ghi rõ đột biến tạo ra kết quả đó.

### F01 · P2 · `k2-nguon-goc-nhanh-dich` · Chặn oan khi có nhánh cùng hậu tố

`packet_loop.py:3267–3272`. Trên kho của `_c1106`, master = B, P = Q = ∅, lệnh bình thường trả 0. Chỉ thêm `refs/heads/team/refs/heads/master` ở remote. Git trả hai dòng cho `ls-remote --heads origin refs/heads/master`, trong đó duy nhất một dòng có tên đúng. Mã đếm tất cả trước khi so tên, trả 12 “không đọc được tip remote”. Cả HEAD và base đều mắc, xem `graphs.log` mục collision.

Lọc theo trường tên ref đầy đủ trước khi đòi đúng một OID hợp lệ. Giữ kiểm rc, bản ghi lỗi, tên đích vắng và nhiều kết quả cho chính đích. Dùng cặp nhánh trên và trường hợp chỉ có hậu tố trong `suffix.log` để tránh nhận nhầm dòng đầu.

### F02 · P3 · `k2-phan-loai-loi-git` · Báo sai lý do khi thiếu B

`packet_loop.py:3275`. Với B là 40 chữ số 8 vắng ở kho, `merge-base --is-ancestor` trả 128. Với B là commit có thật ngoài lịch sử, Git trả 1. Cả hai nhận rc 12 và cùng lời khẳng định “không là tổ tiên”. Đây là hành vi có sẵn, xem `graphs.log` và `more.log`. Chỉ kết luận không là tổ tiên khi rc 1. Mọi rc khác 0 và 1 phải chặn với `KHÔNG ĐO ĐƯỢC`. Khóa cả hai thông điệp và thêm đối chứng rc 0 để tránh vô tình cho qua lỗi đọc.

### F03 · P2 · `neo-va-ngu-nghia-dot-bien` · Đứt mỏ neo kiểm tra đường Git cũ

`packet_loop_test.py:14571`, `packet_loop.py:2682`. Đột biến `m1174_legacy_env_isolation` còn tìm `scoped = _1174_SCOPED.get() or deadline is not None`. Bộ phân loại gốc trả 0 mỏ neo thiếu trên 2.421 đăng ký nền, 1 trên 2.442 ở HEAD. Chạy riêng chính đột biến bằng `M.chay` trả 1, báo thiếu mỏ neo, 0 lượt đột biến. Bộ tập trung lọc theo ca đích nên bỏ qua nó.

Cập nhật mỏ neo duy nhất trong sổ đột biến, giới hạn thay đổi vào nhánh `sach=False`, giữ ca đích cũ. Kiểm lại mọi mỏ neo, đòi ca đích đổi màu và đối chứng xanh. Xóa đăng ký hoặc đổi cả nhánh sạch sẽ làm mất phép kiểm cũ.

### F04 · P2 · `doi-chung-va-do-phu-r1` · Ca hiện có chưa tách được các đầu mút và vị trí đọc workflow

Từng đột biến sau được áp riêng lên bản sao rồi chạy `chay_suite` với đúng 31 ID. Tất cả đều cho 31/31 xanh. Cột cuối là kết quả khi dùng đồ thị phân biệt riêng, theo thứ tự HEAD → đột biến. Xem `probe.log`, `graphs.log`, `more.log`, `decoy.log`, `suffix.log`.

| Dòng ở packet_loop.py | Đột biến | Phản chứng bổ sung và rc |
|---|---|---|
| 3287 | `ban(base_sha)` → `ban(h)` | H khác B, M ngoài H mang bản H ⇒ 12 → 0. M mang bản B ⇒ 0 → 12 |
| 3297, 3298 | thay riêng `{m_tip}` bằng `{target_branch}` ở P hoặc Q | Có object mới nhưng cả nhánh cục bộ và ref theo dõi còn ở B, remote đổi workflow ⇒ 12 → 0 ở từng phép |
| 3298 | `{h}..` → `{h}^..` | M = H, H sửa workflow, Q rỗng ⇒ 0 → 12 |
| 3278 | bỏ `--full-tree` | Chạy từ docs có tệp cùng tên giữ nguyên, chỉ tệp gốc thay đổi ⇒ 12 → 0. Không có bản trùng và tệp gốc không đổi ⇒ 0 → 12 |
| 3267 | cố định `master` | Nhánh đích release đổi, master giữ nguyên ⇒ 12 → 0 |
| 3268 | bỏ `--heads` | Có tag `team/refs/heads/master` ⇒ 0 → 12 |
| 3271 | bỏ kiểm tra tên ref ở trường thứ hai | Chỉ có hậu tố team/refs/heads/release, không có release ⇒ 12 → 0 |
| 3285 | chỉ nhận mode `100644` | B = M có mode `100755` hợp lệ ⇒ 0 → 12 |

Thêm các cặp đồ thị trên trong `packet_loop_test.py:23247–23364`. Đo độc lập P, Q, bản tệp, ref đích và lý do K2. Giữ kiểm tra đường gọi thực tế để phát hiện sai đối số. Kiểm tra riêng rc 12 có thể nhận nhầm K6, như lần dựng đầu của ca 100755. Bản đo lại ở `more.log` đã cô lập K6.

### F05 · P2 · `doi-chung-va-do-phu-r1` · Thiếu đối chứng cho hành vi cũ và biên tên biến

`packet_loop.py:2673,2682–2685`, `packet_loop_test.py:23336–23356`. Trên 16 tổ hợp gọi ngầm hoặc truyền `sach=False`, scoped bật/tắt và 4 deadline, HEAD khớp base cả argv, env, timeout và kết quả. Bỏ `_1174_SCOPED.get() or`, bỏ `or deadline is not None`, hoặc thay `else None` cuối bằng `else _git_env_sach()` vẫn qua 31/31, lần lượt lệch 2, 4, 2 tổ hợp. Thu ngắn `startswith("GIT_")` thành `startswith("GIT")` cũng xanh nhưng làm rơi `GITHUB_ACTIONS` và `GITLAB_CI`. Bỏ `.upper()` ở riêng `fullmatch` cũng xanh và làm rơi `git_ssh` trên Linux. Xem `legacy.log`.

Bổ sung ma trận vào ca mock subprocess, kiểm tra cả việc không truyền khóa env ở đường mặc định và cờ `--no-replace-objects` ở đường scoped. Dùng dữ liệu mong đợi độc lập, tránh gọi chính hàm đang thử để tính đáp án. Khôi phục ContextVar và môi trường sau mỗi ca.

### F06 · P2 · `neo-va-ngu-nghia-dot-bien` · Đột biến bỏ mode chết trước phép so mode

`packet_loop_test.py:23257–23260,23371`, `packet_loop.py:3280–3286,3300`. Đổi `return lt[1]` thành `return lt[1][7:]` làm hỏng cả header của tip. Trong `fixtures.log`, ngay lượt đổi nội dung đã báo “không phải blob tệp thường”. Đột biến được tính là bị giết dù chưa chạy lượt đổi mode. Khi chỉ đổi phép so thành `ban(c)[7:] != goc[7:]`, ca đổi mode thật sự bắt được, 30/31 còn xanh. Đồ thị chỉ đổi mode rồi khôi phục cho 12 → 0.

Đặt đột biến tại phép so, giữ nguyên kiểm tra header. Ghi kết quả từng biến thể nội dung, mode, xóa để chứng minh chỉ biến thể mode đổi màu. Tránh cắt header trong mã sản phẩm.

### F07 · P2 · `doi-chung-va-do-phu-r1` · Biến Git của tiến trình cha làm sai fixture

`packet_loop_test.py:9383–9405,23244–23255,23302–23334`. Quét cả 9 ca mới trên HEAD. Nền sạch 9/9, đặt riêng `GIT_NAMESPACE=case` còn 1/9 vì fixture đẩy ref trong namespace khác với kho K2 đọc. `GIT_GRAFT_FILE=/dev/null` hoặc `GIT_NO_REPLACE_OBJECTS=1` còn 8/9 do bước xác nhận graft hoặc replace mất tác dụng. Đối chứng `GIT_INDEX_FILE` tạm đạt 9/9. Xem `sweep.log`.

Cô lập biến chọn kho và đồ thị trước khi dựng fixture, giữ cấu hình và danh tính thử của harness. Chỉ đặt biến cần thử quanh lệnh gọi K2 rồi khôi phục ngay. Đòi 9/9 ở mỗi nền và vẫn chứng minh graft, replace có hiệu lực ở đối chứng. Dọn toàn cục có thể vô hiệu hóa chính biến cần thử.

### F08 · P2 · `dieu-kien-va-dau-ra-ca-comment` · Kỳ vọng đường dẫn phụ thuộc POSIX

`packet_loop_test.py:23355–23356`. Ca gọi với `Path("/r")` nhưng buộc argv chứa chuỗi `"/r"`. Chỉ thay lớp Path của fixture bằng `PureWindowsPath` trên Linux, phép so hỏng ngay ở deadline None vì Git nhận `\r` (dấu gạch ngược và chữ r). `PurePosixPath` đạt. Đây là mô phỏng dạng đường dẫn, chưa chạy trên máy Windows.

Tạo root một lần và so phần tử argv với `str(root)`. Giữ toàn bộ so sánh cờ, thứ tự, môi trường và cả hai trạng thái deadline. Kiểm cả hai dạng đường dẫn để tránh bỏ qua một tham số sai.

### F09 · P2 · `dieu-kien-va-dau-ra-ca-comment` · Hàm giả cũ làm K2 dừng vì TypeError

`packet_loop_test.py:9357,9465,9676`, `packet_loop.py:3264,3654`. Với `_c1106(git_loi=True)`, mã cũ tới lỗi rev-list. HEAD trả 12 nhưng K2 dừng ở `unexpected keyword argument 'sach'` ngay lần gọi đầu. Ca xác nhận K1 vẫn xanh vì chỉ cần rc và chuỗi K1. Xem mục mock của `graphs.log`. Đây là lỗi tương thích của hàm giả với chữ ký vừa đổi.

Chuyển tiếp tham số từ khóa tới Git thật, kiểm tra lệnh cần tác động đã được gọi và cấm TypeError. Không nuốt `sach` hoặc đổi cách chấm toàn bộ harness. Không yêu cầu mở thêm bộ lỗi chọn lọc của #2201.

### F10 · P3 · `dieu-kien-va-dau-ra-ca-comment` · Thông điệp có thể chỉ sai commit mà vẫn xanh

`packet_loop.py:3299–3301`, `packet_loop_test.py:22983–22988,23247–23248`. Đổi `{c[:12]}` thành `{m_tip[:12]}` hoặc đảo thứ tự sorted vẫn đạt 31/31. Trên đồ thị hai commit sai rồi khôi phục, cả ba lệnh đều trả 12. Đột biến thứ nhất chỉ đích danh tip đã khôi phục. Đột biến thứ hai chọn OID lớn thay vì nhỏ. Xem mục two của `graphs.log`.

Kiểm các trường C, B, H, tip, nhánh và đường dẫn bằng giá trị tự tính trong fixture. Tách kiểm thứ tự tất định khỏi kiểm đúng commit để tránh ràng buộc câu chữ ngoài hợp đồng.

## BẢNG LỚP

Nguồn chung là wp2250, mã lượt 1 tại `30415a143f5019046e2c168bfd986b1952284e87`. Tất cả 5 lớp mở, 10 finding. Mỗi hàng nêu cách xử lý chung và bằng chứng cần để đóng lớp.

| class_slug | ID | Cao nhất | Cách vá và đo lại |
|---|---|---|---|
| `k2-nguon-goc-nhanh-dich` | F01 | P2 | Lọc đúng ref trước khi đếm. Kiểm có đích, có thêm hậu tố, chỉ có hậu tố và không có đích |
| `k2-phan-loai-loi-git` | F02 | P3 | Phân loại rc 0, 1 và lỗi khác. Kiểm đúng thông điệp của cả ba |
| `neo-va-ngu-nghia-dot-bien` | F03, F06 | P2 | Gắn mỏ neo vào phép quyết định cần kiểm tra, xác minh đích chết đúng nguyên nhân và đối chứng sống |
| `doi-chung-va-do-phu-r1` | F04, F05, F07 | P2 | Dùng fixture độc lập với biến cha, đối chiếu đầu mút khác nhau và các nhánh môi trường. Đòi từng đột biến sai ngữ nghĩa ở F04–F05 đổi màu |
| `dieu-kien-va-dau-ra-ca-comment` | F08, F09, F10 | P2 | Giữ hợp đồng gọi và đầu ra qua mock. Kiểm argv trên hai dạng Path, không TypeError, đúng commit gây chặn |

Lượt mã đầu tiên nên `doi_chieu=[]`, tỷ lệ hội tụ chưa xác định. Hồ sơ kế nhiệm #2243 ghi lớp kế thừa vào ở hai lần xuất hiện. Riêng `doi-chung-va-do-phu-r1` đã tái diễn, cần mục sổ `xet_lai_cach_lam` mới theo ADR-0069 Q3/Q4 trước vòng vá. Phần ghi sổ thuộc phiên điều phối. Chưa đăng bất kỳ nội dung nào lên GitHub.

## TỰ ĐO

Linux, Python 3.13.18, Git 2.43.0, core.abbrev 7, Ruff 0.17.8. `D=/tmp/wp2250-m1`. Tắt bytecode, đưa cache Ruff ra D và đặt `GIT_OPTIONAL_LOCKS=0`. Các lệnh bên dưới chạy ở gốc checkout trừ lượt Ruff nền chạy tại `$D/base`. Các kho Git thử chỉ dùng remote tạm trên đĩa. Mã 0 của script thu kết quả có nghĩa script chạy xong, kết quả từng ca nằm trong log tương ứng.

| Lệnh | rc | Bằng chứng |
|---|---|---|
| `git diff af10b8c HEAD \| git patch-id --stable`, `git diff --check af10b8c HEAD` | 0, 0, 0 | Patch-id khớp và không lỗi khoảng trắng |
| `python3 /tmp/claude-0/s/434947052215/scratchpad/rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null` | 0 | `focus.log` ghi 31/31, bỏ qua 0, 58 dòng ok, mỗi dòng có 3 đối chứng sống, `TT_MANH: rc=0 ca=31 dot_bien=58 luot=58` |
| `python3 -m ruff check --select F --output-format concise .claude/dev/packet_loop{,_test}.py` | 1 ở mỗi bản | Bare lint failed, cùng 16 lỗi, chỉ 2 vị trí F841 dịch 32 dòng. Tiêu chí delta 0 đạt |
| `python3 "$D/reverse.py"` | 0 | Ca `k2g2210_nhanh_phu_truoc_b_cho_qua` trên HEAD xanh, thay riêng mã bằng bản nền đỏ, CLI 12 “tệp workflow đã đổi” |
| `python3 "$D/anchors.py"` và `python3 "$D/oneanchor.py"` | 0 và 1 | Kiểm tĩnh tất cả mỏ neo, thực thi tập trung 1 đăng ký ngoài hai tiền tố nhưng trực tiếp phụ thuộc dòng 2682. Xem F03 |
| `python3 "$D/probe.py" baseH qPrev fullTree caller scope deadline prefix heads fixed oid order blob755 Pdest Qdest noDash noZ strictP strictQ noMode allowCase noMissing noRemote noStrict tipBlob prBase path unsanitized{3266,3268,3273,3275,3278,3291}` | 0 | 26 đột biến chạy riêng từng bản qua 31 ca. 20 bản xanh hết, 6 bản có ca đỏ. Thêm 6 lần bỏ `g` riêng từng vị trí, cả 6 làm đỏ `k2g2210_bien_git_thua_ke_khong_tac_dung` |
| `python3 "$D/graphs.py"`, `more.py`, `decoy.py`, `suffix.py`, `trace.py` dưới cùng D | 0 mỗi script | So trực tiếp bằng Git và chạy K2 trên đồ thị mới. 7/7 lỗi thử riêng cho P, Q và ls-tree tại tip, B, C đều chặn đúng rc 12 với `KHÔNG ĐO ĐƯỢC` |
| `python3 "$D/legacy.py"`, `fixtures.py`, `sweep.py`, `pathcheck.py` dưới cùng D | 0 mỗi script | Ma trận gọi cũ, tái kiểm nguyên nhân đỏ của 23 đột biến mới, 9 ca dưới 4 môi trường và mô phỏng đường dẫn |
| `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m1/ma-1.json` | 0 | `kiem-verdict HỢP LỆ: wp2250 ma-1 ket_luan=changes_requested` |
| `python3 "$D/snapshot.py" "$D/before"`, `python3 "$D/snapshot.py" "$D/after"`, `cmp "$D/before" "$D/after"` | 0 mỗi lệnh | 22.920 tệp gồm Git, SHA-256 của danh sách đường dẫn, mode và băm nội dung `e32a1806a43148fe56588d449439527893920a99e21971162dcaab1154725529` ở cả hai mốc. HEAD, tree, diff và index giữ nguyên, không có tệp untracked hoặc ignored, thư mục ignored .codex/ rỗng. Hai mốc không chứng minh lịch sử giữa chúng |

**Giới hạn.** Kết quả 20/26 chỉ áp dụng cho các đột biến đo thêm. Trong đó 4 thay đổi còn xanh cần phân biệt với lỗi chức năng đã chứng minh. Bỏ `--` ở 3278, bỏ riêng kiểm loại blob hoặc đường dẫn ở 3285 chưa có phản ví dụ với output Git hợp lệ và đường dẫn CI cố định. Ở 3270, đổi `len(dong) == 1` thành kiểm danh sách khác rỗng cũng xanh nhưng lấy dòng đầu có thể chọn sai nhánh. Đề nghị kiểm argv theo dấu vết và kiểm trùng trên đúng ref. Bỏ `-z` làm đỏ 14 ca, dùng H thay B ở P làm đỏ 8 ca, dùng B thay H ở Q làm đỏ 1 ca. Bỏ so mode đúng vị trí hoặc bỏ qua xóa tệp làm đỏ 1 ca mỗi lần. Dùng `a.base` ở 3335 làm đỏ 2 ca, trong đó có ca thiếu thuộc tính trong mock.

**Trạng thái.** Passed cho bộ tập trung, đối chứng ngược, delta Ruff, kiểm verdict và đối chiếu checkout. Failed cho bare Ruff cả hai bản và lượt kiểm riêng mỏ neo F03. Skipped 0 ca trong bộ tập trung. Not run cho CI, Windows thật, full mutant audit, full selftest và Ruff pin/probe. Không ghi nhận miễn như kết quả pass. Kênh cấu hình #2197 và độ phủ lỗi chọn lọc #2201 nằm ngoài kết luận.

## VERDICT

`changes_requested` với 0 P0, 0 P1, 8 P2 và 2 P3. Bản ghi `/tmp/wp2250-m1/ma-1.json` có SHA-256 `5aff93a1ab902e1bfbcdef8b51c0314835c0c9a068e2be2f343074ebbeee587a`.

KET_LUAN: request_changes
