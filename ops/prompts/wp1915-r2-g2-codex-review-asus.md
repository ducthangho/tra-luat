M12 WP1915 r2/g2, Mission r18, sensitive. Review độc lập bằng Codex CLI native, phiên mới. Áp ADR-0060/0062/0068 và protocol §8.3. Chỉ đọc checkout, không ghi, không dùng mạng, không truy cập thông tin xác thực, hồ sơ người dùng, LIVE, push, merge hay land. Chỉ đánh giá tính đúng đắn chức năng của diff và chất lượng fixture tổng hợp offline. Ghi rõ bằng chứng tự đo, bằng chứng của Dispatcher, giới hạn và phần chưa đo. Không tự chạy full Windows CI. Trả verdict tiếng Việt.

reviewed_sha 73e495a3efae3a28890c5c9970e06f044f9588c4, reviewed_tree a904127202ff6b8076ebfb8e884cee464104806e, base 0ebd9fb76bb022c948828cd01e5e3484403f527d (ứng viên tiền nhiệm H 1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4 trên B 276ce99c2cb3778e6008c390f592aed75018a147). Xác minh SHA-256 candidate.bundle 6939dd2ddf9b28d0fd4ff7e278cb9ef9fae5a105852134f9debd079defcd85c2 (refs wp1915-r1-g1-agy = H' và wp1595-g18-H = H) và history.bundle b3bc84b77db84f1594f48c27b7a11410d92714877238f6c1c34202ba2d14a810 với refs wp1595-review-* đủ B/g7/g9/g10/g11/g12/g13/g15/g16/H với tree và cha. Tệp gate-summary.md, candidate.bundle, linux-evidence.json, windows-verified.json, control.py, mismatch.py ở thư mục cha. Review toàn bộ B'..H'. Tự xác minh HEAD H', tree(H'), cha duy nhất B', 9 blob tại H' theo ops/specs/wp1915.md mục 4 và sha256 hai bundle trước khi đọc. Đo diff và đối chiếu phạm vi, phân loại Windows M3 theo thứ tự, dữ liệu Linux/Windows cho 8,43,47 và 53+5. Xác minh hành vi bảy nhãn ABA, hai dạng lỗi restored và đối chứng dương. G13 và g15 vẫn đỏ lịch sử, không suy nguyên nhân từ đối chứng tổng hợp.

Đọc verdict g16 và g11. Đối chiếu từng P2 g16 gồm F4a, F4b, G4 và ABA/#47. Đối chứng ghép cặp g15/g16/H là các tệp g*-control-*.log và g*-mismatch-*.log, kiểm cùng gate-summary.md. Xác minh đầy đủ ID và mã thoát, phân biệt ca 53 và 57 trên 58, thời hạn 0,3 và 2 giây. G17 dừng trước khi sửa. Lý do gọi lại là đối chiếu G3/G4, P5, F3/F4 g11 và hồi quy g12–g18. Mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp từng biểu hiện cũ vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hoặc ĐÃ VÁ THẬT với bằng chứng tự đo file:dòng. Quét đủ chín lớp lịch sử của ops/specs/wp1915.md mục 11, bảng class_slug ổn định kể cả approve. Báo P0–P3 theo lớp và biểu hiện, nêu giới hạn. Chỉ approve khi không còn P0–P2 và mọi P3 có bằng chứng đóng hay miễn của chủ kho trên đúng SHA, theo ops/specs/wp1915.md. Xuất thêm bản ghi verdict_lop.v1 theo ADR-0069 Q5 (lượt 1 của packet, doi_chieu rỗng). Ghi exact reviewed_sha/tree. Chốt dòng cuối KET_LUAN=approve hoặc KET_LUAN=changes_requested hoặc KET_LUAN=blocked.

EXACT SPEC WP1915 R2
# WP1915 r2 — dời ứng viên env_setup của wp1595 lên master (hợp đồng dời nền) · Mission #1594 r18 · sensitive

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

packet_id: wp1915
revision: 2

Ba OID trên đo 2026-12-25 trên first-parent `5dd65cfa94d408c0cee009ff0f5de0e26fd385e0` (master lúc soạn): mỗi OID chứa
tệp ADR (`docs/adr/0055-tran-loi-goi-codex-len-muoi.md`, `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`,
`docs/adr/0060-dieu-kien-merge-va-moc-ready.md`), cha thứ nhất không chứa, và OID nằm trên first-parent. Trước đó đã đo
đạt trên `57c9873c` (23-12), `6ed46e2c` (phép thứ ba, 23-12) và `022f86a6` (25-12). Dòng `dieu_kien_merge` là khai báo
tường minh; ADR-0060 (M1–M12 và *Quyền miễn của chủ kho*) áp mặc định theo ADR-0062 N1 dù không khai; K1 kiểm ba phép đo
OID. Đo lại cả ba phép trước khi đóng băng. r2 đo lại 2027-01-01 trên first-parent B'
`0ebd9fb76bb022c948828cd01e5e3484403f527d` và trên master lúc soạn r2 `baa4055aed0608cb75962eb6bda69140e8029e0d`
(14:04Z): cả ba phép đạt ở cả hai.

## 1. Định danh và nguồn
- `packet_issue`: #1915 · Mission #1594 r18 · `risk: sensitive`.
- `nguon_cap_viec`: MCR-1594-18 bản r12 https://github.com/ducthangho/tra-luat/issues/1594#issuecomment-8059853848
  (sha256 `24d139855ee9db7221fc9154b888231408b7a0e474835eae2297706734fc4880`), chủ kho duyệt băm 2026-12-25T07:32:54Z
  https://github.com/ducthangho/tra-luat/issues/1594#issuecomment-8059861384. Bản r9 cùng `change_request_id` đã bị thay,
  không còn hiệu lực. Mục sổ dừng wp1595 (`uy_quyen_quyet_dinh.v1`, đăng 2026-12-31 trước lease dời nền):
  https://github.com/ducthangho/tra-luat/issues/1595#issuecomment-8261202627; biên nhận dọn D10 của wp1595:
  https://github.com/ducthangho/tra-luat/issues/1595#issuecomment-8271184213.
- Khung đặc tả và khung lease đã duyệt cùng MCR: https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8059875617
  (`a0d5a164…c7b`) và https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8059875963 (`f3a1bd6b…e2a3`).
  Tệp này là bản thật của khung đặc tả; chỗ nào hai bên khác nhau thì MCR r12 thắng, rồi đến tệp này, rồi khung.
- Phả hệ (PROTOCOL §3.2.1): tiền nhiệm wp1595 r25/g18 (đặc tả
  https://github.com/ducthangho/tra-luat/blob/5cf6f632d8b98b30a20f001ea1a3a79a58c16056/ops/specs/wp1595-r25.md), base B,
  ứng viên H → packet này, base B', ứng viên H'. Ba mốc: immutable acceptance baseline = B'; continuation base = B' ở
  attempt 1 (dời nền), H' ở attempt 2 (vá); reviewed candidate = H', hay head sau vá.
- Hai revision cùng tệp `ops/specs/wp1915.md`, mỗi revision có `spec_hash` riêng (PROTOCOL §3.2); lease khai `revision`
  bằng revision của đặc tả nó neo (`_spec_merge`). r1 là hợp đồng cho lượt dời nền: mục 2, mục 7 việc 0, N0, N6. r1 qua
  review, chủ kho duyệt băm, đóng băng trước lease dời nền (sha256
  `c99ac5b5fd7b3c1b9d4bcec2b3fd71d4ea5a31153c17969a132f2a9c3fbbc7f8`, nhánh `ops/wp1915-spec` tại
  `3aaa9905691d378805205b0d7abdaf70bd97e9fa`; bản ghi duyệt
  https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8062799787). r2 (tệp này) thêm H', tree(H'), B', T, ba
  nhóm tệp, 9 blob tại H', hai bundle và `git diff --numstat B'..H'` đo thật (mục 2 "Số đo dời nền", mục 4, mục 5); r2 qua
  review, chủ kho duyệt băm, đóng băng trước lease M12. Ngoài phần số đo ấy và URL mục sổ dừng, r2 chỉ làm hai việc mà
  bản ghi duyệt r1 đã hẹn, không đổi hợp đồng của r1: ghi đủ ba vế của MCR r12 ở N5, mục 9, mục 12 (S1-5, chép MCR r12
  `stop_conditions` và mục 3), và ghi ngưỡng N6 đo thật, gồm `doc-claims-check` (S1-6).
- Hiện vật wp1595 dẫn bằng permalink SHA (`/blob/<sha40>/…`), không bằng tên nhánh (ADR-0070 D5 mục 8), vì 22 nhánh
  `ops/wp1595-*` sẽ được tag `luu-tru/*` rồi xoá khi dọn wp1595.

## 2. Ứng viên và base
- Tiền nhiệm: H `1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4`, tree `da5b0829c45abaca9106d83bae9f04ea18b77e8d`, cha B
  `276ce99c2cb3778e6008c390f592aed75018a147`, `git diff --numstat B..H` 9 tệp +2403/−10. Bundle của H: candidate
  `e26ca1f3a52d35dc0248a86893b2050808622f97074e0b311f32f79c17872eb0`, review
  `b3bc84b77db84f1594f48c27b7a11410d92714877238f6c1c34202ba2d14a810`. H không là đối tượng M12 (review và duyệt neo đúng
  SHA: PROTOCOL §1(9), INV-07, ADR-0060), vì master đã đổi bốn trong 9 tệp kể từ B.
- B' là master lúc dời nền: Executor ghi OID40 của `origin/master` ngay trước khi dựng, Dispatcher đọc lại. Số đo lúc soạn
  (2026-12-25, master `5dd65cfa94d408c0cee009ff0f5de0e26fd385e0`, PR #1916): B..B' trong 9 tệp đổi đúng bốn tệp
  `references/golden/parser_surface.json`, `references/golden/workflow_audit.json`, `scripts/tl.py`,
  `scripts/tl_core/cli.py`; `022f86a6..5dd65cfa` không đổi tệp nào trong 9 tệp.
- Ba nhóm, xác định trên B' thật bằng `git diff --name-only B B' -- <9 tệp>`:
  - nhóm (a), tệp B..B' không đổi: lúc soạn là `ops/environment/README.md`,
    `references/golden/tool_inventory_inventory_decision.json`, `scripts/tl_core/command_registry.py`,
    `scripts/tl_core/env_setup.py`, `scripts/tl_core/env_setup_test.py`;
  - nhóm (b), tệp B..B' đã đổi, trừ `references/golden/workflow_audit.json`: lúc soạn là ba tệp của PR #1876
    (`references/golden/parser_surface.json`, `scripts/tl.py`, `scripts/tl_core/cli.py`);
  - nhóm (c): `references/golden/workflow_audit.json`.
  Danh sách nhóm trên B' thật khác danh sách lúc soạn thì dừng, không dựng; Dispatcher báo chủ kho và lập revision mới.
- Quy trình dời nền (không chạy `git merge`, nên không có `MERGE_HEAD`; mọi OID viết đủ 40 ký tự hex):
  1. `git merge-tree --write-tree --name-only --no-messages <B'> 1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4`. T là dòng đầu
     (OID cây). Nhận mã thoát 0 khi không có dòng nào sau dòng đầu, hay mã thoát 1 khi các dòng sau dòng đầu chỉ gồm đúng
     `references/golden/workflow_audit.json`. Mã thoát khác, mã 0 mà có dòng sau dòng đầu, mã 1 mà không có dòng sau dòng
     đầu, hay có tệp khác trong danh sách: dừng, không tự giải. Ghi nguyên văn đầu ra và mã thoát. OID của T phụ thuộc cách
     viết đối số (dòng đánh dấu xung đột trong `workflow_audit.json` mang tên đối số), nên luôn viết OID40.
  2. Worktree sạch tại B' (`git status --porcelain` rỗng).
  3. `git checkout 1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4 -- <nhóm a>`.
  4. `git checkout <T> -- <nhóm b>`.
  5. `git checkout 1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4 -- references/golden/workflow_audit.json`, rồi
     `python3 scripts/tl.py golden-test --write --json` (trên Windows dùng `py -3` nếu không có `python3`).
  6. `git checkout -- references/golden/doc_claims_check_fixture.json` (golden-test còn đổi tệp này; nó ngoài write set).
  7. `git status --porcelain` chỉ được liệt kê tệp trong 9 tệp; có tệp khác (kể cả golden khác do golden-test ghi trên
     Windows) thì dừng, không commit. `git add -- <9 tệp>` (không `git add -A`). Trước khi commit, Executor tự so: blob
     nhóm (a) trong index trùng H, blob nhóm (b) trùng T, `git diff <H>:references/golden/workflow_audit.json
     :references/golden/workflow_audit.json` chỉ đúng dòng `files_scanned`; lệch thì dừng, không commit.
  8. `git commit` thường, một cha B' (không `--amend`, không merge commit). Không sửa tay tệp nào ở bước nào. EOL do
     `.gitattributes` của kho quyết (`references/golden/** -text`, tệp văn bản `eol=lf`); không đổi cấu hình git của kho.
- Kỳ vọng nếu B' = `5dd65cfa94d408c0cee009ff0f5de0e26fd385e0` (Dispatcher dựng thử trên Linux 25-12):
  T `32c59543ec5002d68e84a39a51bdb91c7da0b75e`, mã thoát 1, dòng sau dòng đầu chỉ `references/golden/workflow_audit.json`;
  nhóm (b) trong T, mode 100644: `references/golden/parser_surface.json` `f66d164c38c94d51b51af81a0aceaab75b56432b`,
  `scripts/tl.py` `009ddf6be34d222125ea2d8ef77496530a726d4e`, `scripts/tl_core/cli.py`
  `c029130e02fdd55df31dbdba860d201bbf8f65ec` (cùng ba blob đo trên `022f86a6`); `references/golden/workflow_audit.json`
  sau golden-test `e66d53560c53ff81301fd9fdca392fc72a5b39a2`, mode 100644, khác blob H
  `226629814d3331a876dd9d79ba5b5aeabe2ddf19` đúng một dòng (`"files_scanned": 78` → `79`); tree(H')
  `c841ad8a7964a766e9c1f9b97ebd980a3745f87f`; `git diff --numstat B'..H'` 9 tệp +2403/−10. B' khác `5dd65cfa` thì T và
  tree(H') đổi theo; blob nhóm (a) phải trùng H, blob nhóm (b) phải trùng T của B' thật.
- Số đo dời nền (r2; lượt Executor attempt 1, nhận bởi chủ kho):
  - Lượt: launcher run `24db0abfb7ce4b67b5b6704efe517938` trên ASUS-LAPTOP, `google_antigravity` / `antigravity`,
    `--model gemini-helium-high --mode auto`, bắt đầu 2027-01-01T10:17:58Z, 424,3 giây, `ma_thoat=0`. Lease
    `wp1915-r1-g1-agy`: nhánh `ops/wp1915-r1-g1-agy-lease` tại `7fbf150ae9bfb9865b60aee9380e5787241cf5f4`, bot đăng
    https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8278761260; rút 2027-01-01T10:26:43Z tại
    `303e5c2a37298e00ef8371e3961fd9360a4e7241` (lượt "ops — đăng lease bằng git" 53125514159 success). Kết quả:
    https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8278893528.
  - Prompt và script: `ops/prompts/wp1915-r1-g1-agy.md` (sha256
    `aac3621a88e4f57e83d4e1d39f08182fa3823f50a51c5b69eb09f5eff26b3593`) và `ops/prompts/wp1915-r1-g1-doi-nen.ps1` (sha256
    `e1c853b99dc0221719ee7015c8aaf258e5b626c1d28f563ab312bdd664746638`), nhánh `ops/wp1915-spec` tại
    `dd775bd12067fb84a74b4be059ed2ecee1f2bfdf`. Dispatcher (Claude cloud) soạn cả hai, khác mục 12 ("Dispatcher … không viết mã"); lời cấp lease của
    chủ kho nêu rõ tệp lệnh "do Dispatcher viết; không thuộc write set" (issuecomment-8278482343). Script chỉ chạy đúng các lệnh git và
    `golden-test` của quy trình trên, thêm bước kiểm môi trường, tự so blob và mode, dừng khi lệch; không chứa nội dung tệp
    nào trong 9 tệp và không sửa tay tệp nào. Executor chạy script. Script và prompt qua bốn lượt review Claude chỉ đọc (cùng họ với
    Dispatcher; lượt cuối approve) trước lease; đây là review thủ tục, không phải review mã M12; chạy khô trên DESKTOP (không gọi model) ra cùng cây với bản dựng Linux của Dispatcher.
  - B' `0ebd9fb76bb022c948828cd01e5e3484403f527d` (master lúc Executor chạy `git fetch` ở bước 0 của script; merge PR
    #2258 lúc 10:19:00Z, sau lúc launcher bắt đầu 10:17:58Z, nên nhiều khả năng B' này đến từ lần `git fetch` chạy lại ở sai
    lệch quy trình dưới đây). Lease khai `base_sha` và `reviewed_sha_required` `70d674892e7655cf16a3f21e1f19e4d301c8dd8e`,
    `base_tree` `d96574a5d726e6e6253349e0970d59c5107c8d00`, `spec_hash` r1 (master lúc đăng lease, 10:05:59Z). `70d67489` là
    cha thứ nhất của B'; `git diff --name-only 70d67489 0ebd9fb7` chỉ gồm `.claude/dev/packet_loop.py` và
    `.claude/dev/packet_loop_test.py`, không chạm 9 tệp. Lệch này không cần lời miễn vì: đặc tả r1 mục 2 và bullet Ứng viên
    của MCR r12 định B' là master lúc dời nền, do Executor ghi, nên lúc cấp lease chưa biết được; lời cấp lease của chủ kho
    nhận đúng điều ấy ("nếu master đổi trước lúc chạy, B' thật do Executor ghi và ghi vào đặc tả r2",
    https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8278482343); PROTOCOL_DA_PHIEN.md (dòng 400 tại B') gọi
    `reviewed_sha_required` là mỏ neo xuất phát, được phép bằng `base_sha`, và `kiem()` của `ops/lease_publish.py`
    (dòng 1331–1336 tại B') chỉ đòi trường ấy đúng dạng 40 hex; script dời nền lấy B' từ `FETCH_HEAD`, không so với lease.
    Báo cáo kết quả nêu lệch này, và lời nhận của chủ kho nêu đúng cha `0ebd9fb7`.
  - `git merge-tree --write-tree --name-only --no-messages 0ebd9fb76bb022c948828cd01e5e3484403f527d
    1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4`: mã thoát 1, nguyên văn hai dòng `03d42da62e28640609aa66659a8edb489b414608`
    và `references/golden/workflow_audit.json`. T `03d42da62e28640609aa66659a8edb489b414608`.
  - Ba nhóm trên B' thật (`git diff --name-only B B' -- <9 tệp>` ra `references/golden/parser_surface.json`,
    `references/golden/workflow_audit.json`, `scripts/tl.py`, `scripts/tl_core/cli.py`): trùng danh sách lúc soạn.
  - H' `73e495a3efae3a28890c5c9970e06f044f9588c4`, tree `a904127202ff6b8076ebfb8e884cee464104806e`, một cha B', tác giả và
    người commit `Antigravity Executor <antigravity-executor@users.noreply.github.com>`, 2027-01-01T17:24:08+07:00.
    Dispatcher tự dựng lại trên Linux từ cùng B' ra cùng T và cùng tree (do-kiem, khối "dựng lại").
  - `golden-test --write --json` ở bước 5 của quy trình trên (bước 6 của script): rc 0, stdout sha256
    `224920b660f6c9462e534b3c06324a92538bcc59b80a0f338ea27b6c7229f250`, stderr rỗng.
  - Bundle candidate sha256 `61a8dd87e910d05b8d5c69559df707c3d1839da5a6183f330a564cb766bb647e` (ref
    `refs/heads/wp1915-r1-g1-agy` → H', cần B'); bundle review sha256
    `6939dd2ddf9b28d0fd4ff7e278cb9ef9fae5a105852134f9debd079defcd85c2` (ref `refs/heads/wp1915-r1-g1-agy` → H' và
    `refs/heads/wp1595-g18-H` → H, cần B và B'). Gói bàn giao trên #1915 (ba khúc từ issuecomment-8278950441, tar.gz sha256
    `d8100025665911a05f31645507b19bef0392f552686b67368ffdfc4f74e0cf42`). H' chưa có trên GitHub; M5 đẩy nó.
  - `git diff --numstat B'..H'`: đúng 9 tệp, +2403/−10, từng tệp như cột numstat B..H ở mục 4.
  - Sai lệch quy trình: prompt ghi gặp `STOP` hay mã thoát khác 0 thì dừng, không thử lại. Bước 0 của script (`git fetch`,
    trước bước 1 của quy trình) và bước 2 của script (`git merge-tree`, bước 1 của quy trình) lần đầu dừng vì sandbox của agy chặn ghi `.git`; Executor tự chạy lại đúng hai bước ấy ngoài sandbox
    (`BypassSandbox: true`) rồi đi tiếp, và tự khai trong báo cáo. Đây không phải lượt dời nền thứ hai (mục 9): cùng một
    launcher run, cùng lease. Chủ kho nhận kết quả kèm sai lệch này lúc 2027-01-01T10:27:32Z ("Đồng ý, nhận kết quả dời nền
    #1915", ghi hộ https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8278920093); lời ấy không gồm duyệt băm
    r2, lease M12, miễn phép đo, PR hay merge. N0 đo độc lập từ hai bundle (mục 8) vẫn là phép kiểm H'.
- Sau dời nền, mọi mốc M5–M12, K0–K7, M7 và D3 neo H'. Trước mỗi lease sau đó, đo lại `git diff --name-only B' origin/master
  -- <9 tệp>`; khác rỗng thì dừng, lập revision mới (PROTOCOL §3.2). Đo lúc soạn r2 (2027-01-01T14:04Z, origin/master `baa4055aed0608cb75962eb6bda69140e8029e0d`, hậu duệ first-parent của
  B'): rỗng.

## 3. `review_class`
`sensitive` (chạm authority env_setup). Reviewer khác họ model với mọi Executor; `assurance_target: cross_approved`.

## 4. `write_set`
Đúng 9 tệp. Blob tại H và `numstat B..H`; tại H' nhóm (a) trùng blob và mode tại H, nhóm (b) trùng blob và mode của entry
cùng đường dẫn trong T (cây của `git merge-tree --write-tree --name-only --no-messages <B'> <H>`), nhóm (c) là tệp sinh
lại khi dời nền.

| tệp | nhóm trên B' | blob tại H | blob tại H' (mode 100644) | numstat B..H | numstat B'..H' |
|---|---|---|---|---|---|
| ops/environment/README.md | a | 5895992ca361c9a4fcb414de4730a76d3d7f2c9a | 5895992ca361c9a4fcb414de4730a76d3d7f2c9a | +24/−0 | +24/−0 |
| references/golden/parser_surface.json | b | ab52ddeb754e5d6293c63cd8a5b936f8599a9623 | f66d164c38c94d51b51af81a0aceaab75b56432b | +2/−0 | +2/−0 |
| references/golden/tool_inventory_inventory_decision.json | a | e65c422d4120f665341220b045de6619bba03f11 | e65c422d4120f665341220b045de6619bba03f11 | +14/−3 | +14/−3 |
| references/golden/workflow_audit.json | c | 226629814d3331a876dd9d79ba5b5aeabe2ddf19 | e66d53560c53ff81301fd9fdca392fc72a5b39a2 | +7/−7 | +7/−7 |
| scripts/tl.py | b | 55e27180f0767f059a560edcf7adb6a1c4c9e729 | 009ddf6be34d222125ea2d8ef77496530a726d4e | +6/−0 | +6/−0 |
| scripts/tl_core/cli.py | b | e8070efdf1c28358e906d9af04f14e52acdcf19d | c029130e02fdd55df31dbdba860d201bbf8f65ec | +9/−0 | +9/−0 |
| scripts/tl_core/command_registry.py | a | 790264f3206f066a4d95d73dc3a348ed4475de81 | 790264f3206f066a4d95d73dc3a348ed4475de81 | +2/−0 | +2/−0 |
| scripts/tl_core/env_setup.py | a | 5bba780a6a84a4cb8b9455165ff7368bedc40a2c | 5bba780a6a84a4cb8b9455165ff7368bedc40a2c | +846/−0 | +846/−0 |
| scripts/tl_core/env_setup_test.py | a | 84e6edbd90cbb9a54a7c3efc0b6637078021edfb | 84e6edbd90cbb9a54a7c3efc0b6637078021edfb | +1493/−0 | +1493/−0 |

Blob nhóm (b) tại H' trùng blob cùng đường dẫn trong T; `workflow_audit.json` tại H' khác H đúng một dòng
(`"files_scanned": 78` → `79`). Ba blob nhóm (b) và blob `workflow_audit.json` trùng kỳ vọng dựng thử ở mục 2.

Lượt vá có điều kiện (attempt 2, mục 7) chỉ được sửa `scripts/tl_core/env_setup_test.py`. Write set hiệu lực mà PR sau này
đối chiếu: đúng 9 tệp trên.

## 5. `nang_tran` (ADR-0053; chép nguyên vào lease)
```yaml
nang_tran:
  ai_nang: ducthangho
  can_cu: "ứng viên kế thừa 9 tệp +2403/−10 (git diff --numstat 276ce99c..1ab3da2a, đo 13-12-2026) đã qua nhiều thế hệ review chung, tách tệp là bỏ ứng viên đã đo; mức MCR-1594-17 (2405/2450) chỉ còn +2 dòng thêm cho lượt vá có điều kiện, trong khi can_cu lease g18 ước tính một lượt vá 68–96 dòng; chủ kho nâng lên 2505/2550 (14-12-2026 00:07:36Z)"
  tran_cu: {tep: 6, dong_them: 450}
  tran_moi: {tep: 9, dong_them: 2505, tong_thay_doi: 2550}
```
Chuỗi `can_cu` chép nguyên byte từ bullet `nang_tran` của MCR r12. Phần dư so ứng viên tính theo `git diff --numstat B'..H'`
đo ở r2: 9 tệp, 2403 dòng thêm, 2413 tổng thay đổi; còn 0 tệp, +102 dòng thêm, +137 tổng cho lượt vá có điều kiện.

## 6. `ngoai_pham_vi`
Không sửa bằng tay tệp nào trong 9 tệp (nhóm (b) chỉ nhận cây git tự gộp, `references/golden/workflow_audit.json` chỉ sinh
lại khi dời nền); không sửa `references/golden/doc_claims_check_fixture.json`; không LIVE, không push mã ngoài M5, không merge,
land, hosted CI, full Windows CI, audit thực thi; không gọi Codex ngoài M12 và M12 lại; không đo lại
`crash_offline.agent_principal` (not_run, mục 10).

## 7. `muc_tieu`
0. Dời nền: một lượt Executor dựng H' trên B' theo mục 2 và bàn giao; Dispatcher đo N0 và N6.
1. M12: một review mã độc lập, chỉ đọc, trên đúng H' (toàn write set, đọc). Chỉ sau khi r2 đóng băng.
2. Chỉ khi M12 cho phép theo mục 9: một Executor sửa `scripts/tl_core/env_setup_test.py` theo hint của reviewer, rồi M12 lại.

## 8. `nghiem_thu` (mỗi tiêu chí có phép đo làm nó đỏ)
- N0 (sau dời nền, Dispatcher đo, ngoài workspace Executor):
  `git rev-list --parents -n 1 <H'>` ra đúng hai OID (H', B'); B' trùng OID Executor ghi và là commit trên first-parent
  `origin/master`; Dispatcher tự chạy lại `git merge-tree --write-tree --name-only --no-messages <B'> <H>` (OID40), cùng
  luật mã thoát ở mục 2, ra cùng T; mỗi tệp nhóm (a) tại H' trùng blob và mode tại H (`git ls-tree`); mỗi tệp nhóm (b) tại
  H' trùng blob và mode của entry cùng đường dẫn trong T (`git ls-tree`); `references/golden/workflow_audit.json` tại H'
  mode 100644 như tại H, và `git diff <H>:references/golden/workflow_audit.json <H'>:references/golden/workflow_audit.json`
  chỉ đúng dòng `files_scanned`; `git diff --name-only B'..H'` đúng 9 tệp; commit trùng byte bundle Executor bàn giao.
  So dãy dòng thêm/bớt `git diff -U0` B'..H' với B..H chỉ là kiểm phụ, không thay phép so blob. Đỏ: lệch bất kỳ.
  Kết quả (2027-01-01, Dispatcher, clone cloud, từ hai bundle ở mục 2): đạt mọi vế. Kiểm phụ `-U0` chỉ lệch giá trị dòng
  `files_scanned`, đúng như nhóm (c).
- N1: reviewer M12 tự xác minh HEAD H', tree(H'), cha B', 9 blob và sha256 hai bundle trước khi đọc. Đỏ: lệch bất kỳ.
- N2: trong thân verdict (không phải trường `doi_chieu`), reviewer đối chiếu từng biểu hiện G4, F4a, F4b, ABA/#47 của g16
  bằng đúng bốn nhãn ADR-0068 kèm file:dòng tự đo. Đỏ: thiếu nhãn hay nhãn không kèm bằng chứng.
- N3: quét đủ chín lớp ở mục 11 và lớp mới; xuất `verdict_lop.v1` đúng lược đồ ADR-0069 Q5; đây là lượt 1 của packet nên
  `doi_chieu` rỗng. Kết quả quét chín lớp kế thừa nằm trong thân verdict; `bang_lop` chỉ có dòng cho lớp có finding ở lượt
  này (Q5 ràng buộc 3). Đỏ: bản ghi sai khoá, thân verdict thiếu lớp kế thừa nào, hay `doi_chieu` lượt 1 khác rỗng.
- N4: mỗi finding đủ bốn phần hint (PROTOCOL_DA_PHIEN.md §7, dòng 681–691 tại `6ed46e2c`, không đổi tới `5dd65cfa`; tại B'
  `0ebd9fb7` là dòng 732–742, cùng nội dung).
  Đỏ: thiếu phần nào.
- N5: launcher ghi được model và effort phục vụ của Codex, và model phục vụ khớp ghi nhận; Dispatcher đưa vào biên nhận.
  Đỏ: không đo được hay không khớp; khi ấy lượt không tính verdict, dừng, hỏi chủ kho E2, không tự sửa allow-list (E5)
  (MCR r12 `stop_conditions`).
- N6 (sau dời nền, trước M12; lại sau mỗi lượt vá): Dispatcher đo Linux và Windows native tập trung trên (B', H') cùng
  harness r25 §4: `scripts/tl_core/env_setup_test.py`, `golden-test`, `doc-claims-check`; đối chiếu phụ thuộc import và lời
  gọi giữa 9 tệp với các tệp PR #1849 đổi (`scripts/tl_gws.py`, `scripts/tl_selftest.py`,
  `scripts/tl_core/agent_creds_id.py`, `.claude/dev/launcher.py`, `.claude/dev/agy_route.py`), các tệp PR #1876 đổi trong
  write set (`references/golden/parser_surface.json`, `scripts/tl.py`, `scripts/tl_core/cli.py`: thêm `--tier r5` và bốn
  cờ mới) và mọi merge khác trong B..B' chạm 9 tệp (đo bằng `git log --first-parent B..B' -- <9 tệp>`). Số đo lúc soạn
  (Linux, cây dựng thử tree `c841ad8a`): `env_setup_test.py` rc 0, pass 25, fail 0, absent 0, not_run 2 (Windows),
  mutants killed 50/53 (extra 5/5), survived/invalid 0; `golden-test --json` 20 ca, chỉ `doc_claims_check_fixture` lệch
  (actual `b46b74f4…`, expected `13759d63…`), cùng lệch trên master sạch. Đỏ: một ca bắt buộc FAIL hay ABSENT, golden lệch
  (lệch `doc_claims_check_fixture.json` chỉ được bỏ qua khi chính máy đo N6 chạy đối chứng trên B' sạch ra cùng lệch), blob
  đổi, hay byte lệch. M12 không dispatch khi N6 chưa đạt trên cả Linux và Windows native.
  Ngưỡng `doc-claims-check --json` (S1-6): trên mỗi máy, H' và B' sạch đều rc 0, `ok: true`, `flags: 0`, `strict: false`;
  `advisories` là gợi ý, không tính đỏ. Đỏ: trên H' hay trên B' sạch cùng máy, rc khác 0, `ok` khác `true`, `flags` khác 0, hay `strict` khác `false`.
  Kết quả N6 lần 1 (sau dời nền, 2027-01-01):
  - Linux (Dispatcher, cloud 4 CPU, worktree tách tại H' và B'): `env_setup_test.py` tại H' rc 0, pass 25, fail 0, absent
    0, not_run 2 (`windows_sharing`, `crash_offline.agent_principal`), mutants killed 50/53 (extra 5/5), survived/invalid 0,
    3 phút 9 giây; `golden-test --json` 20 ca, chỉ `doc_claims_check_fixture` lệch (actual `b46b74f4…`, expected
    `13759d63…`), B' sạch cùng máy ra cùng lệch, nên được bỏ qua; `doc-claims-check --json` H' rc 0, `ok: true`, `flags: 0`,
    139 tệp, 395 advisory; B' rc 0, `ok: true`, `flags: 0`, 139 tệp, 394 advisory. Lượt `golden-test` đầu trên H' có ca
    `doc_claims_check_fixture` hết giờ (rc 124, lúc git chạy gc nền): lượt ấy vô hiệu (lỗi hạ tầng), không tính đạt hay
    được bỏ qua. Để không chọn lượt tốt nhất, đo lại một lượt H' và một lượt B' liền nhau (gc tắt, 14:02:08Z–14:02:33Z):
    cả hai rc 2, 20 ca, chỉ `doc_claims_check_fixture` GOLDEN_MISMATCH cùng actual `b46b74f4…`, expected `13759d63…`;
    đây là số dùng cho N6 Linux. Trên Windows ca này không lệch (xem dưới).
  - Đối chiếu phụ thuộc: `git log --first-parent B..B' -- <9 tệp>` chỉ ra `6ed46e2c` (PR #1849, chạm
    `references/golden/workflow_audit.json`) và `8e47abca` (PR #1876, chạm `references/golden/parser_surface.json`,
    `scripts/tl.py`, `scripts/tl_core/cli.py`). Dòng H thêm trong 9 tệp không nhắc tệp nào PR #1849 đổi; năm tệp ấy tại H'
    không nhắc `env_setup`. `env_setup.py` chỉ import thư viện chuẩn và `gws_cred_store` (không đổi B..B');
    `env_setup_test.py` nạp `env_setup` và `command_registry` theo đường dẫn. Phần H thêm vào `scripts/tl.py`,
    `scripts/tl_core/cli.py` (lệnh `env setup`) và phần PR #1876 thêm (`--tier r5`, bốn cờ) nằm ở hunk riêng, `merge-tree`
    gộp không xung đột; ca parser-surface của `golden-test` đạt trên H'.
  - Windows native (phiên chạy hộ, ASUS-LAPTOP, clone của lượt dời nền, Python 3.13.1, `core.autocrlf=true`, đầu ra
    chuyển vào tệp; https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8281813203): `golden-test --json` trên
    H' và B' rc 0, `ok: true`, 20 ca, 0 lệch; `doc-claims-check --json` trên H' và B' rc 0, `ok: true`, `flags: 0`, 139
    tệp, 394 advisory. `env_setup_test.py` tại H' bằng lệnh gốc (không đặt `PYTHONUTF8`): **rc 1**, 26 PASS, 0 FAIL, rồi
    `UnicodeEncodeError` (cp1258 không mã hoá U+1EDF) ở `print("NOT_RUN %s: %s" …)` trong `main()`, nên bộ đột biến và dòng
    tổng kết không chạy. Theo ngưỡng N6, lệnh gốc trên Windows là **đỏ**.
  - Lượt chẩn đoán Windows, cùng máy, clone và lệnh, khác đúng `PYTHONUTF8=1` (chủ kho cho chạy trong phiên chạy hộ:
    "Đồng ý, chạy thêm lượt UTF-8 cho #1915";
    https://github.com/ducthangho/tra-luat/issues/1915#issuecomment-8282485889): rc 0, pass 26, fail 0, absent 0, not_run 1
    (`crash_offline.agent_principal`), mutants killed 53/53 (extra 5/5), survived/invalid 0, stderr rỗng. Ba đột biến
    `windows_sharing` chỉ chạy trên Windows nằm trong 53.
  - Lỗi đã biết `cp1258-print-khong-ep-utf8` (trái CLAUDE.md "Bài học lớp chạy được ở đây": mọi CLI phải ép stdout và
    stderr sang UTF-8 trước khi in; mức do M12 định): nằm ở `scripts/tl_core/env_setup_test.py`, tệp nhóm (a), cùng blob tại H, nên có từ
    trước dời nền; không do dời nền. Sửa nó là đổi H', chỉ được ở lượt vá (attempt 2, mục 7 và 12, đúng tệp lượt vá được
    sửa). Sau lượt vá, N6 Windows đo lại bằng lệnh gốc, không đặt `PYTHONUTF8` hay `PYTHONIOENCODING`.
  - Vì lệnh gốc đỏ, N6 Windows **chưa đạt** theo ngưỡng r1, và r2 không nới ngưỡng ấy. Lượt `PYTHONUTF8=1` chỉ là chẩn
    đoán, không thay lệnh gốc. Đường duy nhất để M12 dispatch trên H' khi ấy: chủ kho viết một dòng
    `mien_buoc: 73e495a3efae3a28890c5c9970e06f044f9588c4 N6_windows_env_setup_test — <lý do>` (ADR-0060 *Quyền miễn của chủ
    kho*); phần ấy ghi là MIỄN ở M8, không bao giờ ghi "đạt". Không có dòng ấy thì không dispatch M12, dừng, hỏi chủ kho.
    Bế tắc cần biết: lỗi chỉ sửa được ở lượt vá, mà lượt vá chỉ có sau M12 `changes_requested`; nên không miễn thì phải lập
    MCR hay revision mới. Có miễn mà M12 approve thì lỗi cp1258 vào master chưa sửa, trừ khi chủ kho quyết khác.

## 9. `luat_dung`
- ADR-0069 Q2 cho packet này: 5 vòng review mã, 5 lời gọi Codex review mã (dùng 0), 2 lời gọi Codex review đặc tả mỗi
  revision, 3 revision đặc tả đã review. Chạm trần: tách theo Q3, không `nang_tran`, không hỏi.
- `hinh_dang_ke_thua` (mục 11): mọi lớp kế thừa đang ở lần 2; xuất hiện thêm là lần 3, cần mục sổ `xet_lai_cach_lam` neo
  lượt trước khi vá (Q4.2, Q6); lần 5 dừng cứng, tách theo Q3, không vá.
- Dời nền: mọi điều kiện dừng ở mục 2 và N0 dừng lượt, không có lượt dời nền thứ hai trong MCR này; Dispatcher báo chủ kho.
- Ba vế của MCR r12 `stop_conditions` cho M12 (S1-5), chép nguyên ý:
  - Codex gắn cờ lần nữa trên M12 kế nhiệm, hay trên một bài thử chẩn đoán: dừng, không gọi lại, không đổi provider, không
    sửa prompt; hỏi chủ kho E1 với các đường ở MCR r12 mục 3.
  - Chưa có biên nhận (b) hay chủ kho chưa cho chạy (c): không dispatch M12; không đổi tuyến.
  - Model phục vụ không khớp ghi nhận hay launcher không đo được: lượt không tính verdict, dừng; hỏi chủ kho E2. Không tự
    sửa allow-list (E5).
- E2: hết suất MCR-1594-18 (review đặc tả r1 và r2 mỗi revision một lượt, không có suất dự phòng), ổ đĩa không đủ,
  launcher không đo được model. E1: Codex gắn cờ lần nữa, hay bế tắc sau xét lại (MCR mục 3). E3: bằng chứng ngược quyết
  định chủ kho.

## 10. `pham_vi_e` và `chua_do_duoc`
- E4: không chạm (không đẩy ra ngoài kho, không secrets). E5: không chạm. Không rõ thì coi là chạm.
- Chưa đo: `crash_offline.agent_principal` trên cả hai nền (not_run, lý do ghi trong bằng chứng g18); full Windows CI,
  hosted CI, LIVE; các lượt g1–g3 (không có trong gói); bộ đột biến Windows bằng lệnh gốc trên H' (lệnh gốc sập trước bộ đột biến; lượt `PYTHONUTF8=1` chỉ là chẩn đoán, mục 8).
  `governance-metadata`: 0 theo Q4 mục 1, ≥7 theo ADR-0068, không mở như lớp.

## 11. `hinh_dang_ke_thua` (quyết định B của chủ kho 2026-12-13T16:56:02Z: mỗi lớp tính 2 lần, theo tương tự ADR-0069 Q3)
```yaml
hinh_dang_ke_thua:
  can_cu: "MCR-1594-18 mục 2; quyết định B của chủ kho, riêng packet này"
  lop:
    - {class_slug: fixture-attribution-and-windows-proof, so_lan: 2, do_duoc: 5, luot: [g4, g6, g11, dac-ta-r18, g16]}
    - {class_slug: grant-freshness-not-bound-to-authority, so_lan: 2, do_duoc: 5, luot: [g4, g6, g11, dac-ta-r18, g16]}
    - {class_slug: state-write-paths-not-contained, so_lan: 2, do_duoc: 5, luot: [g4, g6, g8, g11, dac-ta-r18]}
    - {class_slug: revocation-latch-reopens-on-old-alias, so_lan: 2, do_duoc: 3, luot: [g4, g6, g8]}
    - {class_slug: record-and-payload-validation-gaps, so_lan: 2, do_duoc: 3, luot: [g4, g6, g8]}
    - {class_slug: durability-success-without-proof, so_lan: 2, do_duoc: 2, luot: [g4, g6]}
    - {class_slug: setup-receipt-time-unchecked-at-open, so_lan: 2, do_duoc: 2, luot: [g4, g6]}
    - {class_slug: online-check-without-writer-serialization, so_lan: 2, do_duoc: 1, luot: [g6]}
    - {class_slug: fixture-sentinel-artifact-exempt, so_lan: 2, do_duoc: 1, luot: [g4]}
```
Cách đếm theo MCR mục 2 (lượt có kết luận khác `approve` và có ít nhất một finding của lớp; g4 suy từ cột "Đối chiếu g4" của
verdict g6; g11 có hai tệp cùng thân, tính một). Lớp mới bắt đầu từ 0.

## 12. Reviewer, Executor
- Review đặc tả này: Antigravity (agy CLI), phiên mới, họ gemini, chỉ đọc văn bản; một lượt cho r1, một lượt cho r2.
  MCR ghi máy DESKTOP; lượt r1 chạy trên ASUS theo lựa chọn của chủ kho 2026-12-25T08:40:08Z ("Chạy trên ASUS"), vì
  DESKTOP đang bị phiên khác giữ khoá; việc đổi máy ghi vào biên nhận review, không đổi họ, provider hay suất.
  Hỏng, hay `changes_requested` mà cần thêm lượt: dừng, hỏi chủ kho E2.
- Executor dời nền (attempt 1, bắt buộc): Antigravity native ASUS, `executor_model_family: gemini`, phiên mới, tối đa 90
  phút; chỉ làm đúng quy trình mục 2; không chạy `git merge`, không sửa tay; gặp điều kiện dừng thì dừng, không tự giải.
  Bàn giao: OID40 của B', đầu ra nguyên văn và mã thoát của `git merge-tree`, T, `git status --porcelain` trước bước 7,
  đầu ra `golden-test --write --json`, H', tree(H'), bundle candidate và bundle review của H' kèm sha256.
- M12: Codex CLI native ASUS, `openai_codex` / `codex_cli` / `machine`, chỉ đọc, checkout tách khỏi mọi workspace Executor,
  phiên Codex mới (không dùng lại phiên bài thử chẩn đoán). Chỉ dispatch khi r2 đã đóng băng, N6 đạt trên (B', H') cả
  Linux và Windows native, đủ ba điều kiện xử lý cờ ở MCR-1594-18 mục 3 ((a) OpenAI Support đã trả lời: đã có; (b) biên
  nhận tóm tắt của Dispatcher trên #1915, liên kết trên #1595; (c) chủ kho nói rõ cho chạy M12 sau khi đọc), và hai bài thử
  chẩn đoán ở MCR mục 3 đạt (chạy sau (b), trước (c), trên ASUS, phiên Codex mới, cùng model và effort dự kiến, `--sandbox
  read-only`, trong thư mục tạm ngoài mọi checkout, không chứa nội dung kho; không tính sổ Mission, Codex hay ADR-0069 nhưng
  tiêu quota tài khoản Codex thật: đo cửa sổ quota trước mỗi bài thử, cảnh báo 80%, không chạy khi hết hay không đo được;
  ghi rc, model, effort, run id, mức quota vào biên nhận (b) để chủ kho đọc trước khi quyết (c)). Bài thử nào hỏng hay bị gắn cờ: không
  dispatch M12, báo chủ kho E1. Prompt giữ nguyên nội dung kỹ thuật g18
  (https://github.com/ducthangho/tra-luat/blob/f550955ddbca314c7d3da34c9d98f306bb2ee7ee/ops/prompts/wp1595-r25-g18-codex-review-asus.md);
  chỉ đổi (a) định danh packet, lease, đặc tả và (b) những chỗ đặc tả này buộc đổi: 8 → 9 lớp, tiêu chí approve theo
  `ops/specs/wp1915.md`, đầu ra lớp `verdict_lop.v1` (Q5); cấm mọi thay đổi khác, nhất là để tránh bộ lọc; diff prompt g18 →
  kế nhiệm ghi vào biên nhận. Họ OpenAI độc lập với mọi Executor đã viết H và H' (Claude g1–g4, g6, g7; gemini g9–g16, g18
  và lượt dời nền). Reviewer không sửa mã. Approve chỉ khi không còn P0–P2 và mọi P3 có bằng chứng đóng hay miễn của chủ kho
  trên đúng SHA (ADR-0060 M1).
- Executor vá (attempt 2, có điều kiện): Antigravity native ASUS, `executor_model_family: gemini`, phiên mới, chỉ sửa
  `scripts/tl_core/env_setup_test.py`, handoff khai `hint_provenance` (PROTOCOL §8). Prompt nhắc phần dư `tran_moi` (mục 5);
  vượt thì dừng (MCR-1594-18 `stop_conditions`). Dispatcher chạy test và Git, đưa bằng chứng commit trùng byte output
  Executor. M12 lại cùng tuyến Codex, cùng điều kiện.
- Ba vai tách phiên: Dispatcher (Claude cloud, không review mã, không viết mã), Executor (Antigravity, gemini), Reviewer
  (Codex CLI, OpenAI). Executor chỉ thấy verdict đã đăng, không thấy phiên reviewer.

## 13. Lease và hậu merge
- Lease dời nền `wp1915-r1-g1-agy` theo khung lease r12 bước 1b (hợp đồng r1: `revision: 1`, `spec_hash` của r1,
  `reviewed_sha_required` B'; giá trị thật và lệch base ở mục 2 "Số đo dời nền";
  write set đúng 9 tệp, `attempt_number: 1`, `max_attempts_this_packet: 2`, khối `nang_tran` mục 5). Lease M12 và lease vá theo khung lease r12 bước 2–5, `revision: 2`, `spec_hash` của r2, `reviewed_sha_required` H'.
- Mỗi lease rút ngay khi xong việc của nó, không để tự hết hạn (chỉ thị chủ kho 2026-12-19, MCR-1594-18).
- Hậu merge theo ADR-0060 M7 (một lần duyệt neo H' hay head đã qua M12 lại) và ADR-0070 D1: `bang_chung_hau_merge` →
  `ghi_so` (M8) → `don_rac_dot_1` → `nha_lease` → `don_rac_dot_2` → biên nhận `don_rac.v1` → `kiem-dong-wp` → `dong_wp`.
- Miễn bước nào thì chỉ bằng lời chủ kho đúng dạng `mien_cong:`/`mien_buoc:` neo SHA (ADR-0060 *Quyền miễn của chủ kho*).

PRIOR G11 VERDICT (EVIDENCE)
KET_LUAN=changes_requested

**WP1595 r17/g11 · Mission #1594 r10 · M12 `sensitive`.** Bản g11 bắt đúng mutation `_prove` ở đường `check` theo biên nhận Windows native và giữ phép so cây trên đĩa độc lập. Review toàn bộ `B..H` còn **3 lớp P2 với 5 biểu hiện P2**. Hai biểu hiện thuộc hạn dispatch, một thuộc xác minh đường dẫn trước khi mở broker và hai thuộc oracle fixture. ADR-0060 M1 yêu cầu đóng các biểu hiện này trước approval.

### Exact candidate và phạm vi

| Mốc | Commit | Tree | Cha trực tiếp |
|---|---|---|---|
| Acceptance B | `276ce99c2cb3778e6008c390f592aed75018a147` | `e97ff14081d852df26bd03592eacda0a3039efa6` | `764b59dbbc8b311b395c5ff5ef9720783cc4b6f3`, `bc625b4e72df6385e513b650657c9711dfda8583` |
| g7 | `62e8a69ec98165f0158e12694a683e59cfd096e4` | `c0de6713797f95cd747d9a189d0a8a4ccfccbe5e` | B |
| g9 | `45cfb071c54882cc9ee883430aed58f156038529` | `9d5c1958bb8351fd874a03e7be7754cdf5419325` | B |
| g10 | `a55522d43c0a60789f40742bc4f0220780ada800` | `4060da5ee496f6f0e87bd10d4a628e1a18bd3a57` | B |
| **H g11** | **`0ea5c6a31d1c5fd1c76caddec269002997c1d058`** | **`d42dbccd272ffda0cae752c9c66a83d61b47e514`** | B |

- `git log --no-walk`, `git ls-tree`, `git diff --numstat` và `git diff --check B H` đều trả `0`. `B..H` có đúng chín tệp, **+2199/−10**, tổng 2209 dòng, còn một dòng thêm dưới trần. `g10..H` chỉ đổi `env_setup_test.py`, +4/−2. Blob consumer là `138abc84fa0eb69aaf85593f91f624335d28ce54`. Bảy blob còn lại giống nhau tại g7, g9, g10 và H. Tôi đã đọc các delta route CLI, parser, registry, ba golden và README cùng hai tệp fixture/consumer.
- `git bundle verify` trả `0`, nhận đủ bốn ref ứng viên và B là prerequisite. SHA-256 bundle là `2b7c14bfeff5dad928320f33c2be1af5def1eba5e7cbf049e282c15ebedad85b`. Tôi xác minh object tại checkout đã nhập và so byte bundle với bản trong archive bàn giao. Việc nhập lại từ đầu là phép đo của Dispatcher.
- SHA-256 của brief và Spec r17 tách từ snapshot khớp lease. SHA-256 của Spec r16 khớp mỏ neo trong r17. Snapshot đầu/cuối có cùng H/tree và trạng thái tracked, untracked, ignored sạch. Một lệnh `status` dùng `NUL` khi chưa đặt cấu hình Git cô lập trả `128`. Lệnh chạy lại với cấu hình cô lập trả `0`; đây là lỗi setup của phép kiểm reviewer.

### Oracle r17

- **Ca dương.** `t_registry` dựng trạng thái đã cài rồi gọi trực tiếp `M.setup(ctx, "check")`. Test yêu cầu `(rc, reason, switches, lookup, forward) = (0, VERIFIED, 0, 1, 0)`. Trên đường chuẩn, `setup` ghim thư mục state ở chế độ đọc, lấy khóa OS đã có, xác minh receipt và proof rồi mở broker. `writer.lock` mở `O_RDWR` để giữ khóa hiện có. [Fixture](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1115) · [Consumer](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:704)
- **Ca âm đúng nguyên nhân.** Mutation giữ marker `chỉ đọc` và gọi `_prove` từ nhánh `check`. `_flush_dir` phát `sync-dir` ngay trước `os.fsync`. Trên Windows, callback ghi nhận điểm đó trước khi OS từ chối flush handle chỉ đọc. Snapshot trước/sau vẫn được xét riêng và giữ nguyên assertion `check phải chỉ đọc: có tác dụng phụ trên đĩa`. Trên Linux, nếu `_prove` xuất bản lại proof, snapshot bắt thay đổi trước assertion về đường flush. Danh mục 53 mutation và 26 ID giống g10. Phép đọc AST và blob trả `0`, xác minh 53/53 neo duy nhất và đúng ba mục dành riêng cho Windows native. [Oracle](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1125) · [Mutation](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1206) · [Điểm flush](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:461)

### Đối chiếu lượt trước

Nguồn đối chiếu là verdict g8 trên g7 `62e8a69ec98165f0158e12694a683e59cfd096e4`. Các nhãn dưới đây dựa trên đọc mã và oracle tại H g11. g9 `blocked` và g10 chưa mở M12 chỉ là mốc truy vết.

| Lớp | Nhãn tại H | Đối chiếu từng biểu hiện |
|---|---|---|
| `revocation-latch-reopens-on-old-alias` | **ĐÃ VÁ THẬT** | **R1** vẫn đóng. Binding, bundle với alias khác và probe được xác minh trước `observe`. **R2** đóng. `observe` so với sàn hiệu lực từ record và RAM. Fixture restart kiểm alias v2 sàn bằng, sàn lùi, và sàn thật sự tăng qua `check`, `apply` và `grant`. [Mã](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:648) · [Ca restart](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:517) |
| `grant-freshness-not-bound-to-authority` | **VÁ SINH LỖI MỚI** | **G1** vẫn kiểm authority, thu hồi, TTL và đồng hồ lùi tại biên effect. **G2** vẫn chạy `effect()` ngoài mutex và khóa gate, với đối chứng treo trong effect cho cả hai op. Kiểm đường dẫn bổ sung bên trong khóa tạo **G3/G4 P2** về hạn dispatch và nhả khóa, trình bày dưới đây. [Gate](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:186) · [Ca TTL và timeout](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:660) |
| `state-write-paths-not-contained` | **VÁ HỜ** | **P1–P3** giữ neo root, khóa `O_EXCL`, so danh tính stage/đích và giữ tệp lạ khi dọn. **P4 ĐÃ VÁ THẬT** tại cửa sổ lịch sử trước `mkdir`, có đối chứng root bị đổi. **P5 VÁ HỜ**. Kiểm sau lookup/probe và sau freshness đã có. Ca thay file lúc readback có so danh tính handle. Nhánh mở broker vẫn thiếu kiểm tra đường dẫn và quyền ở cuối readback. **P6 ĐÃ VÁ THẬT** cho hai ghi chú g8. Stage Windows giữ handle qua replace, `_Dir` chỉ mở quyền ghi khi cần và projection có kiểm lại sau ghi. [Neo đường dẫn](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:345) · [Publish](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:488) · [Ca race](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:929) · [Ca handle native](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:541) |
| `durability-success-without-proof` | **ĐÃ VÁ THẬT** | **D1** giữ flush root và đích ở mỗi `apply`, flush stage, barrier thư mục và proof gắn digest cùng danh tính authority. Fixture kiểm primitive thật, lỗi barrier và restart vắng proof. [Proof](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:452) · [Ca durability](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:870) |
| `record-and-payload-validation-gaps` | **ĐÃ VÁ THẬT** | **V1** giữ kiểm schema và kiểu receipt. **V2** đóng với exact key set, version nguyên ≥1, digest hex, sàn ≥0 và target đúng trước `observe`. Các ca malformed có đối chứng cấp quyền sau phục hồi. **V3** đóng nhờ số học UTC theo epoch và kiểm giới hạn trước 1970. Ca receipt có proof hợp lệ yêu cầu `RECORD_UNVERIFIABLE`. [Validation](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:420) · [Freshness](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:795) · [Ca receipt](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:727) |
| `fixture-attribution-and-windows-proof` | **VÁ HỜ** | **F1** giữ entrypoint `grant`, spy, holder native và phục hồi v2. **F2** giữ audit side effect ở CLI, snapshot độc lập và quy đúng nguyên nhân cho mutant `_prove` trên cả hai nền theo tóm tắt Dispatcher. **F3/F4 P2** còn mở về độ phủ phép đo thao tác và việc chấp nhận `not_run`. Hồi quy `fixture-sentinel-artifact-exempt` vẫn được kiểm bằng stdin, spy mới và đối chứng sentinel trong scanner. [Holder và spy](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:448) · [Sentinel](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1149) |
| `setup-receipt-time-unchecked-at-open` | **ĐÃ VÁ THẬT** | **T1** lấy mẫu đồng hồ tại `Broker.open` sau readback/proof. **T2** xóa receipt vừa ghi và chiếu `verified_version=None` khi quyết định cuối thất bại. Ca hết hạn và lùi giờ giữ cả `check` lẫn `apply`. [Mã](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:693) · [Ca thời điểm mở](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:756) |
| `online-check-without-writer-serialization` | **ĐÃ VÁ THẬT** | **C1** giữ `anchor(create=False)` và khóa OS chung. Host mới dừng trước lookup. `check` cạnh tranh với cả `apply` và `grant` trả `LOCK_BUSY`, lookup bằng 0. [Khóa OS](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:381) · [Ca cạnh tranh](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1065) |

### Finding còn mở

1. **G3/G4 · P2 · `grant-freshness-not-bound-to-authority` · VÁ SINH LỖI MỚI.** `_Gate.__call__` lấy mẫu hạn đơn điệu trước `_recheck_reason`, trong khi `paths.recheck` thực hiện `lstat`, `fstat` và probe ACL. Nếu lần kiểm hợp lệ này kết thúc sau hạn và receipt vẫn còn hiệu lực, gate vẫn có thể chuyển sang `started` (**G3**). Khi `_bounded` đã hết hạn, `gate.settle()` cũng có thể phải đợi chính khóa đang bị lần kiểm giữ, kéo dài thời gian giữ khóa OS (**G4**). Ca hiện tại chờ trước gate hoặc trong effect, nên bỏ qua khoảng này. **Gợi ý vá.** Giữ I/O kiểm đường dẫn ngoài khóa quyết định. Khi chốt `started`, lấy lại mẫu hạn đơn điệu, xác minh authority/receipt và tôn trọng trạng thái đã đóng bởi `settle`. Dùng fixture đồng bộ hóa lần kiểm đường dẫn tại gate cho cả `webapp` và `provider`. Yêu cầu deny đúng hạn, spy 0, writer tiếp tục và đối chứng nhanh gửi đúng một lần. Khi đổi vị trí kiểm, đo lại các ca state đổi để tránh dùng kết quả xác minh cũ hoặc giải phóng handle khi luồng kiểm còn dùng. [Gate](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:193) · [Dispatch](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:775)
2. **P5 · P2 · `state-write-paths-not-contained` · VÁ HỜ.** Sau `paths.recheck` ở dòng 663, `setup` đi qua `readback`, đọc authority/proof rồi gọi `broker.open`. Các lần mở file so danh tính, nên phép đổi quyền giữ nguyên inode ở biên readback có thể vẫn cho `check` trả `VERIFIED`. `grant` tái kiểm riêng và vẫn có thể từ chối. **Gợi ý vá.** Đặt phép kiểm quyền và danh tính sau readback/proof, trước quyết định mở broker, đồng thời giữ kiểm thời gian cuối của T1. Thêm fixture thay đổi kết quả kiểm quyền tại readback, yêu cầu rc 5, broker đóng, spy 0 và ca dương trở lại `VERIFIED` sau phục hồi. Đo lại phân loại sharing trên Windows và nhánh `apply` đã báo switch. [Lần recheck hiện tại](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:663) · [Biên mở broker](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup.py:693)
3. **F3 · P2 · `fixture-attribution-and-windows-proof` · VÁ HỜ.** `hits` quan sát các nhãn `ctx.fault`. Snapshot so trạng thái ở hai mốc. Hai phép này bắt mutant `_prove` hiện tại, nhưng một thao tác flush gọi trực tiếp primitive, giữ nguyên cây và không phát nhãn vẫn nằm ngoài phép đo. Vì vậy ca dương chưa chứng minh trọn điều kiện r17 về không thử flush/ghi. **Gợi ý vá.** Quan sát tại primitive trong phạm vi ca, ghi lần thử trước khi chuyển tiếp tới OS và giữ snapshot độc lập. Thêm đối chứng flush trên dữ liệu giả giữ nguyên cây, với ca dương vẫn lấy khóa hiện có. Bảo đảm observer phân biệt mở khóa bắt buộc với thao tác sửa state, và không thay kết quả lỗi OS. [Oracle](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1125)
4. **F4 · P2 · `fixture-attribution-and-windows-proof` · CHƯA VÁ.** `run_mutants` quy mọi rc 3 thành `not_run` và tổng hợp cuối chấp nhận `not_run` cho mọi mutation. Đường `--only` có thể trả rc 3 khi không ca nào chạy. Vì vậy harness có thể trả 0 khi một mutation bắt buộc mất coverage. Receipt g11 báo đủ mutation native, nên đây là lỗi của điều kiện pass trong harness. **Gợi ý vá.** Ràng buộc ngoại lệ vào đúng ba mục `windows_sharing` trên nền khác Windows và yêu cầu dòng `NOT_RUN` đúng ID/kết quả dự kiến. Đối chứng một ID thiếu hoặc một ca bắt buộc trả 3 phải làm suite đỏ. Giữ Windows 53/53 và Linux 50/53 với ba ngoại lệ có định danh. [Phân loại rc](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1253) · [Tổng hợp](/D:/tl-win/wp1595-r17-g11-code-review/worktree/scripts/tl_core/env_setup_test.py:1298)

| Severity | Lớp mở | Biểu hiện mở |
|---|---:|---:|
| P0 | 0 | 0 |
| P1 | 0 | 0 |
| P2 | 3 | 5 |
| P3 | 0 | 0 |

### Gate và giới hạn bằng chứng

| Trạng thái | Kết quả |
|---|---|
| **Passed · reviewer đo** | Xác minh Git, SHA-256, bundle, phạm vi diff, manifest 26 ID và 53 neo mutation. `git diff --check B H` và các phép xác minh cuối trả `0`. |
| **Passed · Dispatcher báo trên exact H** | Linux `python -Bu scripts/tl_core/env_setup_test.py` rc 0, 25 pass, 50/53 mutation. Golden B/H 20/20 cùng ID, selftest B/H 1792/1792 cùng ID, workflow và determinism strict, fragments và worker 189/189 đều được báo rc 0. Snapshot có hai lượt tái sinh rc 0 và các đối chứng dự kiến rc 1/2/2/2. |
| **Windows required · PASS theo tóm tắt Dispatcher** | M3/M4 native ASUS-LAPTOP, `python -I -Bu windows-pair-g11.py <H> <tree> <bundle-sha>` rc 0. Cặp B/H dùng cùng harness và 26 ID theo tóm tắt. B rc 1 do thiếu chức năng. H rc 0, 26/26 và 53/53. Marker target ghi `chỉ đọc: chạm đường ghi/flush ['sync-dir']`. Capsule có hash receipt/log và dòng kết quả target. Raw log từng ID, bằng chứng khóa thiết bị và các bước nhập bundle Windows chưa được reviewer đọc lại. |
| **Failed** | g10 Windows `registry_metadata` 52/53 là lỗi quy nguyên nhân của fixture trong lượt trước. Các finding g11 ở trên là kết luận từ đọc mã. Thiết lập phép `status` lỗi rc 128 đã được đo lại thành công. |
| **Skipped / not_run** | Linux có ba mutation Windows-only và hai mục `not_run` theo tóm tắt. ACL với principal Windows tách biệt thật ngoài lát là `not_run`. Reviewer không chạy fixture, mutation, Ruff, golden, selftest, strict audits hay worker. Mất điện cứng, hosted CI, adapter thật, IAM/WIF và LIVE/E4 chưa được đo trong phiên này. |

Nguồn gate và biên nhận handoff. [Gate summary](/D:/tl-win/wp1595-r17-g11-code-review/gate-summary.md) · [Biên nhận Executor] (https://github.com/ducthangho/tra-luat/issues/1595#issuecomment-7640861606)

Reviewer độc lập `openai_codex / codex_cli / machine`, run `4d277a813773440eb53b56298d9b25b5`, Windows sandbox `read-only`. Executor theo handoff là `google_antigravity / antigravity / machine/local`. Model và effort phục vụ `KHONG_DO_DUOC` từ metadata hiện có. Verdict M12 được trả trong phiên, chưa đăng GitHub và chưa cấp audit hay quyền land.
G16 VERDICT
**WP1595 r22/g16 · Mission #1594 r15 · M12 `sensitive` — yêu cầu sửa.** Còn **2 lớp P2 với 4 biểu hiện**. Hai biên nhận Linux và Windows native ghi đủ 58 mục theo thứ tự. Tuy vậy, bộ phân loại có thể tính mã thoát bất thường là `killed`, bộ tổng hợp có thể chấp nhận thiếu mục, ca G4 có điều kiện thời gian phụ thuộc lịch chạy, và hồ sơ ABA chưa chứng minh đủ điều kiện chẩn đoán trước sửa của r22.

- `reviewed_sha` `1139faea5ff85129379e502fb38ad5063cce66fe`
- `reviewed_tree` `9ac6834a92807f9effe632bf5103a71aaa8aff0f`
- Cha trực tiếp B `276ce99c2cb3778e6008c390f592aed75018a147`, tree `e97ff14081d852df26bd03592eacda0a3039efa6`

### Findings còn mở

| Mức | `class_slug` | Biểu hiện và điều kiện đóng |
|---|---|---|
| P2 | `grant-freshness-not-bound-to-authority` | **G4 — đối chứng thời hạn phụ thuộc lịch chạy.** `_bounded` chờ `IO_DEADLINE = 2.0` giây bằng `Thread.join`. Fixture giữ worker tại barrier, rồi đòi thời gian của **toàn bộ** `grant`, gồm cả đoạn trước và sau `join`, phải `< 2` giây. Đồng hồ fixture ở G3 không điều khiển lần chờ này. Vì vậy một lượt nhả khóa và hoàn tất đúng luồng vẫn có thể đỏ do chính assertion thời gian. Dùng điểm đồng bộ để kiểm thứ tự hết hạn → terminal → writer tiến được → worker nhả handle, đồng thời giữ phép đo thời gian thực riêng. [Consumer](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:159) · [Fixture](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:722) |
| P2 | `fixture-attribution-and-windows-proof` | **F4a — mã thoát bất thường được tính là bắt đúng mutation.** Tôi chạy riêng hàm phân loại từ AST với cùng dòng `FAIL` tổng hợp. `rc 1`, `2`, `124` và `−9` đều cho `killed`. Chỉ ghi `killed` khi mã thoát đúng hợp đồng và dòng lỗi đúng ca, đúng marker. Giữ `rc 3` dành riêng cho ba ngoại lệ Linux đã định danh. [Bộ phân loại](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:1304) |
| P2 | `fixture-attribution-and-windows-proof` | **F4b — thiếu kết quả bắt buộc có thể vẫn xanh.** Phép đo trực tiếp trên hàm tổng hợp Windows cho danh sách 53, 57 và 58 `killed` cùng kết quả `[]`. Nhánh cuối của `main` chỉ in số mục thiếu và không đưa thiếu mục vào điều kiện trả `1`. Khi chạy chế độ mutation đầy đủ, gate cần đối chiếu từng mục với danh sách bắt buộc và từ chối mục thiếu hoặc trùng. [Tổng hợp](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:1314) · [Mã thoát suite](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:1388) |
| P2 | `fixture-attribution-and-windows-proof` | **ABA/#47 — thiếu bằng chứng chẩn đoán trước sửa theo r22.** Tôi xác minh được thay đổi của oracle và sự phân biệt hai nhãn lỗi. Biên nhận mô tả các đối chứng tổng hợp chạy trên H và giữ nguyên kết quả đỏ lịch sử. Trong gói bàn giao, tôi chưa thấy cặp đối chứng g15/H xác định trước và chứng minh lỗi fixture giải thích sự quy nhầm #47. Bổ sung biên nhận cặp đối chứng đó hoặc xử lý điều kiện dừng của r22. Giữ g13/#43 và g15/#47 đỏ lịch sử. [Oracle ABA](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:962) · [Biên nhận Dispatcher](C:/Users/admin/tl-work/wp1595-r22-g16-review/gate-summary.md) |

| Mức | Lớp mở | Biểu hiện mở |
|---|---:|---:|
| P0 | 0 | 0 |
| P1 | 0 | 0 |
| P2 | 2 | 4 |
| P3 | 0 | 0 |

### ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lịch sử là verdict g11 `0ea5c6a31d1c5fd1c76caddec269002997c1d058`, gồm các biểu hiện kế thừa từ g8 trên g7. Các nhãn dưới đây dựa trên mã H, các phép đo oracle trong bộ nhớ và biên nhận được chỉ rõ.

| `class_slug` | Đối chiếu từng biểu hiện trên H |
|---|---|
| `revocation-latch-reopens-on-old-alias` | **R1, R2 ĐÃ VÁ THẬT** trong lát fixture. Xác minh binding, gói và probe trước `observe`, dùng sàn hiệu lực từ record và RAM. Ca restart giữ các trường hợp sàn bằng, lùi và tăng. [Consumer](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:658) · [Fixture](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:517) |
| `grant-freshness-not-bound-to-authority` | **G1, G2, G3 ĐÃ VÁ THẬT** trong lát fixture. Admission giữ đường dẫn, xác minh chạy ngoài khóa quyết định, rồi lấy mẫu hạn và kiểm authority/receipt trước `started`. Effect chạy ngoài hai mutex. Fixture dùng đồng hồ điều khiển trên cả `webapp` và `provider` cho ca trễ, receipt hết hạn và ca dương đúng một effect. **G4 VÁ HỜ.** `settle` có thể đóng trạng thái đang xác minh, `grant` nhả khóa OS, worker giữ pin đến lúc dùng xong. Fixture có kiểm writer và handle, nhưng assertion thời gian còn lỗi nêu trên. [Gate](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:186) · [Fixture](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:708) |
| `state-write-paths-not-contained` | **P1–P4, P6 ĐÃ VÁ THẬT** trong lát fixture. Giữ neo root trước `mkdir`, `O_EXCL`, kiểm danh tính và dọn đúng stage, vòng đời handle Windows và readback projection. **P5 ĐÃ VÁ THẬT** đối với biểu hiện bỏ kiểm sau readback. Phép kiểm quyền/danh tính nằm sau readback và proof, ngay trước `broker.open`, trong đoạn giữ khóa OS. Ca `check` và `apply` đổi quyền cùng inode yêu cầu broker đóng, 0 effect và phục hồi `VERIFIED`. Windows native dùng ACL probe tổng hợp cho ca này. [Neo root](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:352) · [Biên mở broker](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:708) · [Fixture P5](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:1085) |
| `durability-success-without-proof` | **D1 ĐÃ VÁ THẬT** trong lát fixture. Giữ flush stage, barrier thư mục và proof ràng buộc digest cùng danh tính authority. Các ca lỗi barrier và restart thiếu proof còn nguyên. [Proof](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:467) · [Fixture](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:895) |
| `record-and-payload-validation-gaps` | **V1, V2, V3 ĐÃ VÁ THẬT** trong lát fixture. Giữ tập khóa và kiểu receipt, validation freshness trước `observe`, kiểm mốc UTC từ epoch và ca malformed có phục hồi. [Receipt](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:435) · [Freshness](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:811) |
| `fixture-attribution-and-windows-proof` | **F1, F2, F3 và `fixture-sentinel-artifact-exempt` ĐÃ VÁ THẬT** trong lát fixture. Giữ entrypoint, spy, holder native, marker `registry_metadata` và snapshot độc lập. Observer ghi lần thử primitive trước khi chuyển tiếp đến OS. Ca dương lấy đúng một khóa hiện có. Hai biên nhận bắt direct flush ở marker primitive. **F4 VÁ HỜ.** `rc 3` bắt buộc và ID thiếu đã bị từ chối, ngoại lệ đúng ba neo. Hai điều kiện tổng hợp nêu trên còn mở. **ABA/#47 VÁ HỜ** về bằng chứng chẩn đoán. [Holder](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:448) · [Observer](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:1149) · [Sentinel](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:1210) |
| `setup-receipt-time-unchecked-at-open` | **T1, T2 ĐÃ VÁ THẬT** trong lát fixture. Lấy mẫu đồng hồ sau readback/proof dưới mutex. Khi quyết định cuối thất bại, `apply` thu hồi receipt vừa ghi. Ca hết hạn và lùi giờ bao phủ `check` và `apply`. [Quyết định cuối](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:84) · [Fixture](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:753) |
| `online-check-without-writer-serialization` | **C1 ĐÃ VÁ THẬT** trong lát fixture. `check` lấy khóa hiện có dùng chung với `apply` và `grant`, host mới dừng trước lookup, ca cạnh tranh kiểm `LOCK_BUSY` và 0 lookup. [Khóa OS](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup.py:396) · [Fixture](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:1101) |

### Bằng chứng exact H

- **Reviewer tự đo.** `git bundle verify`, `git log --no-walk`, `git ls-tree`, `git diff --numstat` và `git diff --check` trả `0`. Bundle SHA-256 `fe9e5e10039e26cf2e8ae294c05223b98fde9a02a9d86e863db86efb664150f3`. Đủ chín ref B/g7/g9/g10/g11/g12/g13/g15/H, tree và cha khớp bảng bàn giao. Brief và Spec trong snapshot khớp hash lease. `B..H` đúng chín tệp, **+2305/−10**, tổng 2315 dòng. `g15..H` **+3/−3** trong `env_setup_test.py`, tám blob còn lại trùng OID. Checkout sạch ở lần kiểm cuối.
- **Reviewer tự đo oracle.** AST xác nhận 53 mục cũ giống g11 và toàn bộ 53+5 neo xuất hiện đúng một lần trên H. Trích riêng bảy assertion ABA và chạy trong bộ nhớ bằng dữ liệu giả cho cả `authority.json` và `durable.json`. Cả 14 phép đặt sai dừng ở đúng assertion đầu tiên và hai ca dương đi hết thứ tự `one_change → distinct → reason → restored → cleanup → recheck → grant`. Với `replace` không hoàn tất, H phát `restored (fixture replace failed)`. Với lời gọi trả về nhưng sai danh tính, H phát `restored`. Các phép đo này kiểm oracle và thứ tự gọi, còn `suite rc 1` và lời gọi `os.replace` thật là bằng chứng Dispatcher. [Oracle](C:/Users/admin/tl-work/wp1595-r22-g16-review/worktree/scripts/tl_core/env_setup_test.py:962) · [Hai đối chứng](C:/Users/admin/tl-work/wp1595-r22-g16-review/control.py) · [Đối chứng sai danh tính](C:/Users/admin/tl-work/wp1595-r22-g16-review/mismatch.py)
- **Dispatcher báo đạt trên H.** Linux fixture `rc 0`, 25 ca, **50/53 + 5/5**. ASUS Windows native M3/M4, cặp cùng harness, B `rc 1` theo dự kiến, H `rc 0`, 26 ca, **53/53 + 5/5**. Tôi xác minh hash hai JSON khớp handoff và đối chiếu thứ tự từng mục với danh sách trên H. Trên cả hai nền, **#8** bắt đúng `WRITE_PATH_CHANGED` tại oracle grant, **#43** đúng marker tráo root trước `mkdir`, **#47** đúng `AGENT_WRITABLE_STATE`. Ba ngoại lệ F4 Linux là **#10, #48, #49**, đều `NOT_RUN` với đúng ID và lý do. Bốn đối chứng âm Windows có `suite rc 1` theo handoff, tách khỏi số mutation đạt. [Linux](C:/Users/admin/tl-work/wp1595-r22-g16-review/linux-evidence.json) · [Windows](C:/Users/admin/tl-work/wp1595-r22-g16-review/windows-verified.json)
- **Các gate khác do Dispatcher báo.** Golden B/H 20/20 cùng ID, selftest 1792/1792 cùng thứ tự, worker 189/189, workflow và determinism strict, fragments và snapshot tái sinh đều đạt. Snapshot cũ trả các mã lỗi dự kiến. **Failed lịch sử** gồm g13/#43 và g15/#47. Hai lỗi lịch sử chưa xác định nguyên nhân. **Skipped bắt buộc** không xuất hiện trong hai biên nhận. **`not_run`** gồm `crash_offline.agent_principal` trên cả hai nền do thiếu principal OS riêng, cùng ba mục F4 Windows-only trên Linux. [Tổng hợp gate](C:/Users/admin/tl-work/wp1595-r22-g16-review/gate-summary.md)
- **Giới hạn.** Phiên này dùng `openai_codex / codex_cli / machine` trên ASUS Windows, run `7a1894601dab40df8c0510004d0a3eea`, sandbox read-only. Model/effort phục vụ `KHONG_DO_DUOC` từ metadata hiện có. Tôi không chạy lại suite, full Windows CI, hosted CI hay LIVE. ACL hiệu lực với principal tách biệt, log Windows thô và quota từ xa chưa được đo độc lập trong phiên offline này.

KET_LUAN=changes_requested