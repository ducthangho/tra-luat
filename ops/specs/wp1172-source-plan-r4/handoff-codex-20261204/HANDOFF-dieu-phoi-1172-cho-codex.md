# HANDOFF — Điều phối Mission #1172 (tra-luat), giao từ phiên Claude Code `session_015Gtxrb3cuZ7Nm935R8yA5W` lúc 2026-12-04T06:55Z (cập nhật 08:20Z)

Bạn là **phiên ĐIỀU PHỐI** Mission #1172 trong kho `ducthangho/tra-luat`. Bạn KHÔNG phải executor, KHÔNG phải reviewer. Bạn trả lời chủ kho bằng tiếng Việt, hỏi ít nhất có thể, tự làm mọi việc không cần quyết định của chủ kho, và mỗi khi cần chủ kho đăng gì thì đưa **nội dung đăng + link đăng** sẵn để dán.

## 0. Việc đầu tiên khi mở phiên
1. `git fetch origin --prune` rồi đọc `CLAUDE.md`, `docs/PROTOCOL_DA_PHIEN.md` (§3.2 Issue, §4 lease, §10.2.2 bốn mốc land, §12, §20 ADR hiệu lực), `docs/adr/0060-*.md` (M1/M5/M6/M8/M9), `docs/adr/0053-*.md` (nang_tran), `.claude/skills/land-packets/SKILL.md`, `.claude/skills/cross-review/SKILL.md`.
2. Đọc lại các con số dưới đây bằng `gh api` TRƯỚC khi hành động — mọi trạng thái trong tệp này là ảnh chụp lúc 06:55Z và có thể đã trôi. Nguồn sự thật là GitHub và nhánh `ops/**`, không phải tệp này.
3. Máy chủ kho là Windows `cmd` (dấu nhắc `D:\Quốc hội\tra-luat>`). Nếu bạn chạy ở đó: `gh` có GraphQL (khác phiên Claude web vốn bị 403), nhưng viết lệnh cho `cmd` (một dòng, chỉ nháy kép, không nháy đơn, không nháy lồng — xem mục «Lệnh gh api graphql» trong CLAUDE.md).

## 1. Luật cứng (không có ngoại lệ; vi phạm = dừng và báo chủ kho)
- **Chủ kho tự bấm merge.** Bạn chỉ chạy `kiem-merge` và báo «ĐỦ ĐIỀU KIỆN». Không bao giờ tự duyệt, không ký hộ.
- **Audit `human_exact_head_audit.v1` do chủ kho tự đăng** cho ĐÚNG head sắp push, TRƯỚC lần push đầu của head đó. Bạn soạn YAML, chủ kho đăng, bạn ĐỌC LẠI qua REST (`gh api repos/ducthangho/tra-luat/issues/comments/<id> --jq .body`), parse YAML phải ra ĐÚNG 1 tài liệu, đủ 13 khoá, `reviewed_sha`/`reviewed_tree`/`spec_sha256` khớp, `audit_source` là URL trần (editor GitHub tự biến URL thành link Markdown sẽ làm hỏng YAML). Chỉ sau đó mới cho phiên packet push.
- **Executor không push.** Codex lượt thực thi chỉ sửa mã; phiên packet kiểm sha diff rồi commit kèm trailer Codex. Reviewer Claude chạy read-only.
- **Lease chỉ được ghi theo câu duyệt chủ kho GÕ TRỰC TIẾP trong phiên giữ lease**, không theo lời chuyển của điều phối (đã xảy ra: N2 từ chối ghi lease từ tin chuyển; chủ kho phải gõ lại). `nang_tran` ghi nối tại chỗ trong lease (ADR-0053), kèm `m5_push_checkpoints`.
- **ADR-0060:** M1 — P2 KHÔNG được miễn, chỉ P3 (dòng `mien_p3:`). M5 — gate phải đạt TRƯỚC push trên đúng SHA; mỗi push thêm cần checkpoint chủ kho + biên nhận. M6 — PR nháp. M8 — hồ sơ land bốn mốc §10.2.2. M9 — `ci-dot-bien-du.yml` `workflow_dispatch` trên đúng SHA, đọc ngược `head_sha`; kiem-merge K7 nhận `--dot-bien-du-runs/--dot-bien-du-jobs`.
- **kiem-merge `--chu-kho-comment` chỉ nhận MỘT comment của chủ kho**, các dòng: `windows: <H40> mien` · `mien_p3: <H40> F09,…` · `full_mutant_audit: <H40> mien` (CHỈ khi miễn M9; M9 xanh thì bỏ dòng này). Gộp mọi dòng vào một comment, đưa chủ kho dán một lần.
- **Không bao giờ viết dấu bỏ-qua-CI** (hai chữ `skip` + `ci` trong ngoặc vuông) vào commit/PR/comment, kể cả khi trích dẫn. `core.abbrev 7` khi chạy gate. Không đọc/in secret; `TL_MASTER_KEY` không đi qua cloud dạng đọc được.
- **«Không đo được» ≠ đạt.** «Đỏ sẵn» chỉ được nói sau khi so TẬP TÊN ca đỏ với nền đúng (run master hoặc run của base SHA), không so với nhánh khác. Job-level giống nhau chưa đủ.
- Không dùng Drive MCP/Sheets MCP sửa corpus/registry; không `--apply`/`source-delete`/`reg-delete`/`--clear-stale` khi chưa duyệt; subagent không sửa `tl.py`.
- ADR-0058/0059: không chiếm khoá máy Windows đang sống (`C:\tl-win\KHOA.txt` trên `tra-luat-win`).
- Đếm lời gọi Codex TRƯỚC mỗi lần gọi; trần đọc từ lease + dòng khai đặc tả (ADR-0052/0055), không từ ADR mới nhất.

## 2. Các phiên đang chạy và cách liên lạc
Bạn (Codex) KHÔNG gửi được tin cho phiên Claude Code cloud. Liên lạc đi qua chủ kho (dán tin) hoặc qua comment GitHub trên Issue/PR của packet. Hai phiên Claude cloud đang sống:
- **N2 (#1521 / PR #1607)** `session_015GtxrcVQUG6jMhjTW3bXYg` — ĐÃ DỪNG vì hạn mức 7 ngày (đặt lại 2026-12-09T08:00Z, hạn mức dùng CHUNG cho mọi phiên Claude của tài khoản). N2 đã soạn handoff riêng `HANDOFF-dieu-phoi-N2-cho-codex.md` (chủ kho có bản). Nếu Codex cũng nhận vai N2 thì Codex vừa sửa mã vừa commit/push — chốt «executor không push» mất; chủ kho đã được báo điều này lúc 06:50Z và chưa trả lời.
- **B2 (#1561 / PR #1609)** `session_015Gtxrc7FyN7pfoD4bfrbsW` — XONG (xem 3a).
- **Điều phối Claude cũ** `session_015Gtxrb3cuZ7Nm935R8yA5W` — dừng cùng lý do; BẠN là điều phối từ giờ. Bản handoff riêng của N2 (`HANDOFF-dieu-phoi-N2-cho-codex.md`, sha256 `00a4cdff6c020b118bc86c7376b69ee46c2a1cb0323d92bca01852702ed05b31`) nằm cạnh tệp này trên cùng nhánh.
- Đã xong: PR2 `session_015GtxrbKkGkGkWhVcDYsrsA`, wp1466 `session_015GtxrcdabvDuhzgezMEE89`, B1a `session_015Gtxrarp2Zu1TdWDHorvE6`.
- Nhắc giờ cũ (`trig_01GRHzcnnveEsjvg5tuqkEYD`, 07:55Z) bắn vào phiên Claude cũ, không vào bạn — tự đặt lịch kiểm của bạn.

## 3. Trạng thái từng packet (ảnh chụp 06:55Z)

### 3a. #1561 / PR #1609 (B2) — ĐÃ XONG, Issue đã ĐÓNG
- Merge 04:14:14Z, merge commit `764b59dbbc8b311b395c5ff5ef9720783cc4b6f3`. Hồ sơ land `ops/land/pr1609-wp1561-land-evidence.yaml` trên `ops/wp1561-r1` (`6f9fca8`), bốn mốc §10.2.2 measured passed. `kiem-dong-wp` rc=0 «ĐÓNG ĐƯỢC WP wp1561». Sổ hoàn tất: #1561 comment 7405401947 (08:01:40Z). Chủ kho đóng #1561 lúc 08:09:52Z. Lease g1–g3 hết hạn tự nhiên (không viết bia mộ). Nhánh `agent/wp1561-r5-g3-codex` đã xoá qua `ops-don-ref` (run 47295613421).
- GIỮ `ops/wp1561-r1` (@ `c4eb768`): đặc tả, lease, verdict, biên nhận Windows, hồ sơ land — chờ làn lưu trữ đưa `ops/land/**` + `ops/reviews/**` về master (việc còn treo của Mission).
- **Hai việc chủ kho đã giao sang Codex (quyết định trong phiên B2 ~08:1xZ):** gói bàn giao trên `ops/wp1561-r1` @ `c4eb768`:
  - `ops/specs/wp1561-r1/ban-giao-codex-20261204.md` (hiện trạng đo được, write set đề xuất, yêu cầu Windows thật + M9, khuôn prompt lựa chọn A);
  - `ops/prompts/codex-ban-giao-1544.txt` (sha256 `03bcc407…`) — **#1544** `wp1174_admission_*` đỏ trên windows-latest («journal Packet path»), đỏ lại ở run 47265753806 trên master 764b59d. Đặc tả r1 `ops/specs/wp1544.md` @ `ops/wp1544-spec` `b3f132d`; lease r1 (claude) hết hạn từ 26-11; nhánh `agent/wp1544-r1-g1-claude` @ `72d5473` có bản làm chưa review, base cũ `1a7c524`. Ca `wp1315_pending_exhausted_budget` («unsupported native operating system») NGOÀI đặc tả r1 ⇒ cần r2.
  - `ops/prompts/codex-ban-giao-1630.txt` (sha256 `816d7625…`) — **#1630** `NO-CI-DANG-KY-SUBPROCESS-ENCODING`, chưa có đặc tả.
  - Hai prompt bắt Codex bước 1 chỉ soạn đặc tả + đề xuất lease rồi DỪNG chờ chủ kho duyệt hash; bước 2 chỉ sau khi lease đăng. Kiểm sha256 đầy đủ của hai tệp khi `git show` trước khi dùng.
  - **Đụng write set:** #1630 sửa `.claude/dev/ci_dang_ky_test.py` = đúng write set của N2 #1521 đang giữ lease đến 2026-12-05T01:30Z ⇒ chỉ soạn đặc tả, KHÔNG cấp lease/thi công #1630 cho tới khi #1521 land hoặc lease nhả. Trước khi cấp bất kỳ lease nào: `ai-dang-giu` trên toàn ref (CLAUDE.md, mục «SỔ LEASE KHÔNG NẰM MỘT CHỖ»).

### 3b. #1521 / PR #1607 (N2) — H6 đã push, Windows ĐỎ ở ca mới, chờ lượt 9
- Nhánh PR: `agent/wp1521-r5-g2-codex`. Nhánh lease: `ops/wp1521-r1` (lease `ops/leases/wp1521-r5-g2-codex.yaml`, hết hạn 2026-12-05T01:30Z, commit nâng trần `e30cc9c` 7→8 + checkpoint `them_2`).
- Base `f40e2f4885c5f3425504470fcc3355bb1be33ca4`. H5 `f670b3391c151d9aa26ae4f776639f8e941cb561`. **H6 `185850436cc2aef1a88f5ebe4f52066b756f22d1`** (tree `2946868175cf93461dd79b9ff7a23651fcf3d6e9`, spec_sha256 `6a7ff139ad6b2987ab982c9731ea43d291dbd10d6124944c08a9c5125e937efd`), push 06:14:40Z (push thêm 2).
- Audit chủ kho: H5 comment 7395112897 (đã bị H6 thay); **H6 comment 7403156663** (đã đọc lại khớp 13/13). Review hẹp lượt 5 opus APPROVE (VERDICT sha256 `4563660f…395d`). Executor 8/8, Codex 9/10.
- Run trên H6 (đã xong): CI Ubuntu `gate` 47279817267 **success** · M9 `ci-dot-bien-du` 47280295848 **success** (head_sha = H6) · Windows windows-only 47280292775 **failure**. Connector lượt 2/2 **CHƯA gọi** (chỉ gọi khi head cuối đã chốt, tức sau H7).
- Windows H6, job đỏ: `gate (windows-latest)` 144864089274 (tl selftest), `gate-registry (windows-latest)` 144868874963, `gate-packet-loop (windows-latest)` 144871770987, 14 mảnh `gate-packet-loop-manh` 0,2,3,4,5,7–15.
- `gate-registry` H6: `RuntimeError: ca k5/goc-mode-4: 1: ss.CalledProcessError: Command '['git', '-c', 'commit.gpgsign=false', 'add', '-A']' returned non-zero exit status 128.` Nguyên nhân (đọc mã, chưa đo riêng): fixture trong `.claude/dev/ci_dang_ky_test.py` dùng thành phần `con` (dòng ~2350 `ghi(tm + "/con")`, ~2353 danh sách q chỉ số 5, ~2360 `symlink-4` mkdir `con`, ~2363 danh sách symlink) — `CON` là tên thiết bị dành riêng Windows. P2 cũ (`k5/tep-thanh-thu-muc`, EACCES) ĐÃ QUA. Job dừng ở lỗi đầu ⇒ mọi ca sau `goc-mode-4` CHƯA đo trên Windows.
- Windows NỀN f40e2f4 (run 47278124581, nhánh tạm `claude/do-nen-f40e2f4-windows`): `gate` đỏ đúng `r380_llm_khai_niem_bien_dau_vao` (1788/1789), giống H5/H6; master 764b59d (run 47265753806) 1792/1792 ⇒ `r380` = **đỏ sẵn trên nền, đã sửa trên master**, không do packet. 14 mảnh packet-loop + gộp cũng đỏ trên nền, cùng mảnh với H6 và master. `gate-registry` nền đang chạy lúc 08:20Z (job 144858782666) — kết quả này quyết định ca k5 nào là của packet.
- **Còn nợ: so TÊN CA đỏ ba vế** (nền / H / master) cho `gate`, từng mảnh `gate-packet-loop-manh`, và `gate-registry`; dự kiến 15 ca packet_loop (wp1174×2, wp1315×12, wp1350×2) đỏ sẵn (#1544, #1613). Rồi sửa comment 7401502737 trên #1607 (bỏ căn cứ «nhánh khác wp1547»). Log job: `gh api repos/ducthangho/tra-luat/actions/jobs/<id>/logs`.
- **Quyết định chủ kho 06:46Z (trong phiên điều phối): phương án 1** — nâng trần executor 8→9 (Codex lượt 9 = lời gọi 10/10, chạm trần ADR-0055; không sạch thì DỪNG) + ngoại lệ M5 cho push thêm 3. Câu duyệt phải do chủ kho GÕ trong phiên giữ lease:
  `Chủ kho duyệt: nâng trần executor wp1521 8→9 (Codex lượt 9, lời gọi 10/10) để vá tên dành riêng Windows `con`; ngoại lệ M5 push thêm 3 khi gate đạt trên đúng H7.`
- Phạm vi lượt 9: đổi mọi thành phần `con` trong fixture wp1521 sang tên không dành riêng; quét toàn write set tìm tên dành riêng Windows khác (CON PRN AUX NUL COM1–9 LPT1–9 kể cả có đuôi), dấu `:`, đuôi chấm/space; thêm MỘT ca khoá tĩnh chạy được trên Linux + đột biến cho nó. Không nới gì khác.
- Sau lượt 9 (H7): review hẹp lượt 6 (Claude opus read-only) → gate A/B nền↔H7 (hai vế dựng trong MỘT lệnh; delta theo tên = 0) → chủ kho đăng audit H7 (mẫu §5) → đọc lại → push thêm 3 kèm biên nhận → CI Ubuntu, Windows (`workflow_dispatch` `ci.yml` `runner_set=windows-only`), M9 trên đúng H7 → connector lượt 2/2 (`@codex review`, đợi comment «Reviewed commit: <H7>»; 0 finding P1/P2 mới được đi tiếp) → so tên ca đỏ Windows ba vế → comment gộp chủ kho (§5) → `kiem-merge` → chủ kho merge → M8.
- P3 mở, theo dõi #1606: F09, I01, I02, J01 (J01 = chốt `e is da_nem[0]` / `len(da_nem)==1` dòng ~2283/2285 chưa đo).

### 3c. Nhánh tạm cần dọn
`claude/do-nen-f40e2f4-windows` (= f40e2f4, chỉ để chạy Windows nền). Sau khi run 47278124581 xong và đã trích log: dọn bằng `.github/workflows/ops-don-ref.yml` (`workflow_dispatch`, mặc định THỬ KHÔ, phải gõ `XOA`; nhánh vùng làm việc chỉ xoá khi `behind_by = 0` so master). Phiên Claude web không xoá được ref trực tiếp; trên máy chủ kho `git push origin :claude/do-nen-f40e2f4-windows` cũng được nếu chủ kho đồng ý.

## 4. Hàng đợi Mission sau #1521
N1 #1522 (nợ B1a) → B1b → `NO-PR2-DO-CAP-HDH` → `NO-1561-ANH-CHUP-TIEN-DO` → `NO-1521-PIN-PYTHON-RECEIPT`; PR2 NT10 ngày 10-12. Nợ mở: #1606 (H01/H02 + I01/I02/J01), #1616 (4 mục đỏ sẵn container), #1630 (đã có prompt soạn đặc tả, xem 3a), #1544 (cần đặc tả r2, xem 3a). Thứ tự đề xuất sau #1521: soạn đặc tả #1544-r2 và #1630 song song (chỉ soạn), rồi N1 #1522; thi công #1630 chỉ sau #1521. **Đọc được kế hoạch không phải được giao việc**: mỗi packet cần Issue + lease còn hiệu lực trước khi ai làm.

## 5. Sổ điều phối và mẫu văn bản
- Sổ Mission: nhánh `ops/wp1172-plan-r4`, thư mục `ops/specs/wp1172-source-plan-r4/` (bản ghi `mission-rNNN.json`, mới nhất r140 commit `1233d4f`). **Nợ ghi sổ: r141** (N2 H5/H6 + audit, #1561 merged + M8, #1630) **và r142** (quyết định phương án 1, Windows `con`, giao Codex). Ghi «chỉ ghi sổ», không ghi quyết định mà chủ kho chưa nói.
- Đặc tả N2: `ops/specs/wp1521-r1/SPEC.md` (sha256 ở dưới). Mẫu audit chủ kho đăng lên PR #1607 (điền H7; mỗi giá trị đọc từ `git rev-parse <H7>` / `git rev-parse <H7>^{tree}` / `sha256sum ops/specs/wp1521-r1/SPEC.md` đúng tệp đặc tả lease trỏ):
```
schema: human_exact_head_audit.v1
packet: wp1521
revision: 5
generation: 2
pr: 1607
reviewed_sha: <H7 40 hex>
reviewed_tree: <tree 40 hex>
spec_sha256: 6a7ff139ad6b2987ab982c9731ea43d291dbd10d6124944c08a9c5125e937efd
verdict: approve
assurance: human_audited
review_axes: [spec, standards_security]
open_findings: []
audit_source: https://github.com/ducthangho/tra-luat/pull/1607#issuecomment-<id của chính comment này, chủ kho sửa sau khi đăng>
```
- Mẫu comment gộp chủ kho cho kiem-merge (một comment, chỉ sau khi đủ dữ liệu; bỏ dòng `windows:` nếu Windows H7 xanh; bỏ `full_mutant_audit:` nếu M9 xanh):
```
windows: <H7> mien
mien_p3: <H7> F09,I01,I02,J01
```
- kiem-merge (tham số đúng theo `python .claude/dev/packet_loop.py kiem-merge --help` ở master): `--pr 1607 --head <H7> --chu-kho-comment <id> --windows-json <tệp hoặc bỏ nếu mien> --dot-bien-du-runs <run M9> --dot-bien-du-jobs <jobs.json>`; đòi dòng «ĐỦ ĐIỀU KIỆN MERGE trên <H7>» và rc=0, không tin rc một mình.

## 6. Bài học đã trả giá trong hai ngày này (để không lặp)
- Codex P2 trên H5 ban đầu «không tái hiện» vì tiêm lỗi ở tiến trình cha trong khi ca chạy ở tiến trình con; Windows thật xác nhận. Khi reviewer nói «tái hiện được», đo trên nền nó nêu trước khi bác.
- Hai suite A/B timeout 5400 s cả hai vế bị N2 định đọc là đạt; đã bắt chạy lại từng suite với trần 18000 s. «Không đo được» phải ĐỎ.
- Comment 7401502737 khai «đỏ sẵn» dựa trên nhánh khác — bị trả lại; phải so tên ca với master/base.
- B2 chuyển PR nháp bị container cắt, lệnh không hề gửi — mọi lệnh ghi phải đọc ngược (`gh api .../pulls/<n>` kiểm `draft`, `head.sha`).
- Lease không nhận quyết định chuyển lời; đưa chủ kho link phiên + câu gõ sẵn.
- `ops-thu-hoi-admission` `startup_failure` trên mọi PR hôm nay — đỏ sẵn, ngoài check bắt buộc; đừng vá.
- Mục «Bài học đắt giá» của CLAUDE.md là bắt buộc đọc; đặc biệt: «hỏi chỗ kết luận được ghi», «cổng vắng mặt trông giống cổng xanh», «đo thứ ĐÃ ĐẾN».

## 7. Báo cáo cho chủ kho
Ngắn, tiếng Việt, dẫn đầu bằng kết quả; mỗi việc cần chủ kho làm = một khối «Nội dung đăng» + «Link đăng». Không hỏi lại điều đã quyết. Khi đủ điều kiện merge, nói đúng câu «ĐỦ ĐIỀU KIỆN MERGE trên <SHA>» và dừng — chủ kho bấm.
