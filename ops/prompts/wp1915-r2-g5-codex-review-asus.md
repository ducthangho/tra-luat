M12 lại WP1915 r2/g5, Mission r18, sensitive. Review độc lập bằng Codex CLI native, phiên mới. Áp ADR-0060/0062/0068 và protocol §8.3. Chỉ đọc checkout, không ghi, không dùng mạng, không truy cập thông tin xác thực, hồ sơ người dùng, LIVE, push, merge hay land. Chỉ đánh giá tính đúng đắn chức năng của diff và chất lượng fixture tổng hợp offline. Ghi rõ bằng chứng tự đo, bằng chứng của Dispatcher, giới hạn và phần chưa đo. Không tự chạy full Windows CI. Trả verdict tiếng Việt.

reviewed_sha 5122fad9510ebfb83fb7fa8b935e7f1d4f912090, reviewed_tree 510e089870e452549ab096370b678afcb5a59df1, base 0ebd9fb76bb022c948828cd01e5e3484403f527d (B'). Chuỗi commit: 5122fad9510ebfb83fb7fa8b935e7f1d4f912090 (H'', lượt vá attempt 2) có cha duy nhất 73e495a3efae3a28890c5c9970e06f044f9588c4 (H', lượt M12 trước), H' có cha duy nhất B'. Ứng viên tiền nhiệm H 1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4 trên B 276ce99c2cb3778e6008c390f592aed75018a147. Xác minh SHA-256 candidate-g4.bundle b715985ad8a34204c21f9a6b1ecc6a1df4b84f404af27e0e1aa06d3ff656c3dd (refs/heads/wp1915-r2-g4-agy-va = H''), candidate.bundle 6939dd2ddf9b28d0fd4ff7e278cb9ef9fae5a105852134f9debd079defcd85c2 (H' và H) và history.bundle b3bc84b77db84f1594f48c27b7a11410d92714877238f6c1c34202ba2d14a810 (refs wp1595-review-*). Mọi tệp bằng chứng nằm ở thư mục cha; đọc README-GOI.md rồi README-GOI-G5.md. Review toàn bộ B'..H''. Tự xác minh HEAD, tree, chuỗi cha, sha256 ba bundle; tám blob ngoài scripts/tl_core/env_setup_test.py phải trùng ops/specs/wp1915.md mục 4, và H'..H'' chỉ đổi scripts/tl_core/env_setup_test.py (blob mới 14e381c9b1611a72c958a5c2dbe2d1d971205193). Đo diff và đối chiếu phạm vi, trần mục 5, phân loại Windows M3 theo thứ tự, dữ liệu Linux/Windows cho 8,43,47 và 53+5 tại H''. Xác minh hành vi bảy nhãn ABA, hai dạng lỗi restored và đối chứng dương. G13 và g15 vẫn đỏ lịch sử, không suy nguyên nhân từ đối chứng tổng hợp.

Đọc verdict lượt trước, run d8a9da8bef7443c4abf09904c2e8559c, chép nguyên văn ở cuối prompt này. Lý do gọi lại: lượt ấy changes_requested với F4b, F5 và ABA/#47, và Executor đã vá F4b, F5 tại H''. Mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp đủ ba finding ấy vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hoặc ĐÃ VÁ THẬT, kèm bằng chứng tự đo file:dòng; mọi lời khai của Executor và Dispatcher trong gói là lời khai cần kiểm. Kiểm riêng 58 digest có độc lập với danh sách đang chạy, các phản chứng lượt trước nêu (đảo #43/#47, #54/#55, thay neo cùng tên ca), và lệnh gốc Windows không đặt PYTHONUTF8 hay PYTHONIOENCODING. Với ABA/#47, chủ kho đã nhận là thiếu bằng chứng lịch sử, không sửa mã, không dựng lại log (bản chép lời ở README-GOI-G5.md); lời ấy không đổi nhãn hay mức, reviewer tự định. Quét hồi quy do lượt vá sinh ra và chỗ cùng hình dạng. Quét đủ chín lớp lịch sử của ops/specs/wp1915.md mục 11, bảng class_slug ổn định kể cả approve. Báo P0–P3 theo lớp và biểu hiện, mỗi finding đủ hint bốn phần, nêu giới hạn. Chỉ approve khi không còn P0–P2 và mọi P3 có bằng chứng đóng hay miễn của chủ kho trên đúng SHA, theo ops/specs/wp1915.md. Xuất thêm bản ghi verdict_lop.v1 theo ADR-0069 Q5 với luot 2: doi_chieu có đúng một phần tử cho mỗi finding F4b, F5, ABA/#47, khoá finding_id_truoc, class_slug, nhan, bang_chung; finding có nhãn khác ĐÃ VÁ THẬT được mang sang findings với cùng id và class_slug; lớp fixture-attribution-and-windows-proof luôn có dòng trong bang_lop, trạng thái mo khi và chỉ khi còn finding ở lượt này, dong thì finding_ids rỗng và muc_cao_nhat_con_mo null. nguon là run id của lượt này (run_id trong run.json của launcher, đọc được thì ghi). Ghi exact reviewed_sha/tree. Chốt dòng cuối KET_LUAN=approve hoặc KET_LUAN=changes_requested hoặc KET_LUAN=blocked.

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


VERDICT LƯỢT TRƯỚC (run d8a9da8bef7443c4abf09904c2e8559c, sha256 66cb969e4f1044e1e8c25721a4c3f6844d3cb4b1d33fb77dcd3a182774fac332, tại 73e495a3)
# M12 · WP1915 r2/g2 · Mission #1594 r18

**`changes_requested` — còn 1 lớp P2 với 3 biểu hiện.** Hai biểu hiện cần sửa fixture. Biểu hiện còn lại cần bổ sung bằng chứng lịch sử ABA/#47.

| Định danh | Giá trị |
|---|---|
| `reviewed_sha` | `73e495a3efae3a28890c5c9970e06f044f9588c4` |
| `reviewed_tree` | `a904127202ff6b8076ebfb8e884cee464104806e` |
| Base B′ | `0ebd9fb76bb022c948828cd01e5e3484403f527d` |
| Review class | `sensitive` |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` |
| Máy | ASUS-LAPTOP, Windows native, checkout tách, read-only |
| Run ID | `d8a9da8bef7443c4abf09904c2e8559c` |

## 1. Findings còn mở

| Mức | Số lớp | Số biểu hiện |
|---|---:|---:|
| P0 | 0 | 0 |
| P1 | 0 | 0 |
| P2 | 1 | 3 |
| P3 | 0 | 0 |

Cả ba thuộc `fixture-attribution-and-windows-proof`.

### F4b · P2 · VÁ HỜ — danh mục ID chưa độc lập

**Phản chứng tự đo.** `EXPECTED_MUTANTS` được sinh trực tiếp từ chính `MUTANTS` và `EXTRA_MUTANTS`. Danh sách độc lập chỉ giữ tên ca. Nhiều mutation dùng chung tên ca, nên phép kiểm này không khóa được thứ tự đầy đủ.

Tôi hoán đổi hai cặp trong bộ nhớ rồi tính lại danh mục như khi module được nạp. Giữ nguyên các neo, marker và tổng số mục. Các lời gọi subprocess trong `_check_mutant_policy` được thay bằng kết quả tổng hợp đúng hợp đồng.

| Phép thử | Kết quả H′ | Kỳ vọng |
|---|---|---|
| Đảo riêng kết quả, giữ danh mục | rc 1 | rc 1 |
| Đổi vị trí khai báo #43 và #47 cùng `write_path_race` | Policy PASS, tổng hợp rc 0 | Phải đỏ |
| Đổi vị trí khai báo #54 và #55 cùng `fresh_allow` | Policy PASS | Phải đỏ |

Đây là hai trường hợp danh mục và kết quả cùng trôi. Trên **H′ hiện tại**, tôi xác minh 53 mục cũ vẫn trùng AST g11 và 58 neo đều xuất hiện đúng một lần. Finding nằm ở khả năng phát hiện hồi quy của fixture.

Căn cứ tại [env_setup_test.py:1364–1370](scripts/tl_core/env_setup_test.py#L1364), [1386–1404](scripts/tl_core/env_setup_test.py#L1386), [1437–1448](scripts/tl_core/env_setup_test.py#L1437) và `../lich-su/prompt-g18-27b398da.txt:33`.

**Hint bốn phần**

- **Vá ở đâu.** Danh mục kỳ vọng và `_check_mutant_policy` trong `env_setup_test.py`. `_mutants_bad` đã kiểm đúng khi nhận danh mục độc lập.
- **Vá thế nào.** Ghim riêng danh tính có thứ tự của 58 mutation theo tuple đầy đủ hoặc digest chuẩn hóa từng tuple. Không sinh giá trị kỳ vọng từ danh sách đang chạy trong cùng lượt.
- **Ca khóa.** Đảo #43/#47, #54/#55, thay một neo bằng neo khác cùng tên ca, giữ đủ 58 mục. Tất cả phải đỏ. Giữ ca dương nguyên bản và ba ngoại lệ Linux.
- **Rủi ro phát sinh.** Ghim digest thiếu quy ước mã hóa hoặc xuống dòng có thể gây đỏ giả giữa Linux và Windows. Không phụ thuộc đường dẫn tuyệt đối hoặc cách hiển thị chuỗi của nền tảng.

### F5 · P2 · CHƯA VÁ — `cp1258-print-khong-ep-utf8`

Tại [env_setup_test.py:431](scripts/tl_core/env_setup_test.py#L431), fixture thêm ghi chú `crash_offline.agent_principal`. [Dòng 1483](scripts/tl_core/env_setup_test.py#L1483) in ghi chú trước `run_mutants()` và trước tổng hợp suite.

Tôi trích chính chuỗi bằng AST rồi mã hóa trong bộ nhớ. `cp1258` phát `UnicodeEncodeError` tại vị trí **52, U+1EDF**. UTF-8 round-trip thành công. Kết quả khớp traceback trong `../bang-chung-H2/windows-n6-ced4d246.tar.xz`, thành viên `uv-env_setup_test.err`.

Log lệnh gốc có đủ 26 PASS đúng thứ tự, sau đó **rc 1**, chưa chạy mutation. Đây là lỗi làm mất toàn bộ phép đo mutation bắt buộc trên đường chạy Windows mặc định.

Theo `../README-GOI.md:21`, chủ kho miễn bước N6 này tại issuecomment-8283185570. Tôi ghi nhận **MIỄN theo bàn giao**, chưa xác minh trực tuyến. Miễn bước dispatch không chứng minh lỗi chức năng đã đóng.

**Hint bốn phần**

- **Vá ở đâu.** Điểm vào fixture trong `env_setup_test.py`, trước mọi đầu ra của tiến trình chính và tiến trình con.
- **Vá thế nào.** Chuẩn hóa stdout và stderr sang UTF-8 theo quy ước repository, tương thích stream được thay bằng đối tượng trong test. Giữ nguyên nội dung tiếng Việt và mã thoát.
- **Ca khóa.** Chạy lại lệnh gốc Windows, chuyển hướng đầu ra, không đặt `PYTHONUTF8` hoặc `PYTHONIOENCODING`. Đòi đủ 26 PASS, ghi chú NOT_RUN, 53+5 mutation và tổng kết rc 0. Đột biến bỏ chuẩn hóa phải tái hiện lỗi với stream cp1258.
- **Rủi ro phát sinh.** Chỉ sửa `print` của ghi chú sẽ bỏ sót marker mutation và stderr. Dùng thay thế ký tự có thể phá phép đối chiếu marker.

### ABA/#47 · P2 · VÁ HỜ — thiếu bằng chứng ghép cặp trước sửa

Oracle hiện tại phân biệt được hai dạng lỗi restored. Phần chứng minh lịch sử chưa đủ.

Tôi xác minh bốn log g18 thực có trên đĩa khớp SHA-256 và nhãn trong `../gate-summary.md:40–51`. Bảng bàn giao cho thấy một khác biệt quan trọng với mô tả trong `../README-GOI.md:14`.

| Đối chứng | g15 theo bảng băm | g16 theo bảng băm | g18 tự kiểm file |
|---|---|---|---|
| control authority | `cf051d9b…` | `a656dc5c…` | `a656dc5c…` |
| control durable | `fe9a9fe2…` | `ed866748…` | `ed866748…` |
| mismatch authority | `cf051d9b…` | `cf051d9b…` | `cf051d9b…` |
| mismatch durable | `fe9a9fe2…` | `fe9a9fe2…` | `fe9a9fe2…` |

Hai log **control g15 khác control g18**. Băm của chúng trùng mismatch g18. Điều này phù hợp với mã g15 chỉ có nhãn `restored`, nhưng không đủ chứng minh từng lần chạy control g15 thực sự đã diễn ra đúng lệnh và trước khi sửa.

Gói thiếu tám file riêng của g15/g16. `gate-summary.md` là bản dựng lại từ bàn giao. Hai script đối chứng có nguồn g16, chưa có băm chứng minh g18 dùng đúng bản ấy. Yêu cầu lịch sử tại `../lich-su/prompt-g18-27b398da.txt:35` vì vậy chưa được đóng bằng chứng nguyên cấp.

**Hint bốn phần**

- **Vá ở đâu.** Hồ sơ bằng chứng Dispatcher, đối chiếu [env_setup_test.py:1023–1036](scripts/tl_core/env_setup_test.py#L1023). Tôi không đề nghị đổi oracle ABA hiện tại.
- **Vá thế nào.** Bổ sung log gốc hoặc biên nhận xác thực ánh xạ từng generation, SHA/tree, script, lệnh, victim, thời điểm, fault count và suite rc. Nếu không phục hồi được, trình chủ kho xử lý điều kiện bằng chứng theo protocol.
- **Ca khóa.** Kiểm đủ 12 tổ hợp ba generation × hai victim × hai loại lỗi. G15 có cùng nhãn cho hai dạng lỗi. G16/H phân biệt hai nhãn. Đối chứng dương không tiêm lỗi phải đi hết bảy bước.
- **Rủi ro phát sinh.** Tạo lại log lịch sử từ file trùng băm sẽ làm mất thông tin xuất xứ. Chạy lại hiện nay cũng không chứng minh thời điểm trước sửa.

**G13/#43 và g15/#47 vẫn đỏ lịch sử.** Không có căn cứ để quy nguyên nhân hai lần đỏ này từ đối chứng tổng hợp.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là verdict g11 `0ea5c6a31d1c5fd1c76caddec269002997c1d058` và g16 `1139faea5ff85129379e502fb38ad5063cce66fe` trong snapshot. G17 dừng trước sửa. G18 là H `1ab3da2afbd08a3ace7df2dbaaa55acd819e23c4`.

Quy ước liên kết dưới đây dùng `E` cho [env_setup.py](scripts/tl_core/env_setup.py), `T` cho [env_setup_test.py](scripts/tl_core/env_setup_test.py).

| Biểu hiện | Nhãn tại H′ | Bằng chứng tự đo |
|---|---|---|
| G3 g11 | **ĐÃ VÁ THẬT** | E:193–211 lấy mẫu hạn sau xác minh, quyết định dưới mutex. T:780–796 điều khiển đồng hồ cho hết hạn dispatch, hết hạn receipt và ca dương đúng một effect trên hai kênh. |
| G4 g11/g16 | **ĐÃ VÁ THẬT** | E:159–174, 193–217, 799–808. T:674–710, 712–778. Đã tách barrier và đo thời gian thực, bảo toàn handle đến khi worker kết thúc. |
| P5 g11 | **ĐÃ VÁ THẬT** | E:708–716 kiểm quyền và danh tính sau readback/proof, trước `broker.open`. T:1122–1161 kiểm đổi quyền cùng inode và phục hồi. |
| F3 g11 | **ĐÃ VÁ THẬT** | T:1210–1254 quan sát primitive trước lời gọi OS, snapshot riêng, đối chứng `os.fsync` không đổi cây vẫn bị phát hiện. |
| F4 g11 | **VÁ HỜ** | T:1372–1406 từ chối rc 3 bắt buộc và thiếu ID. F4b còn khe hở danh mục cùng trôi. |
| F4a g16 | **ĐÃ VÁ THẬT** | T:1372–1384. Cùng marker, g16 nhận cả rc 1, 2, 124, −9. H′ chỉ nhận rc 1. Sai ca và sai marker đều `MISATTRIBUTED`. |
| F4b g16 | **VÁ HỜ** | T:1364–1370, 1386–1422. Thiếu 53/57 đã đỏ. Hai phản chứng đảo khai báo cùng tên ca vẫn qua. |
| ABA/#47 g16 | **VÁ HỜ** | T:1023–1036 và `../gate-summary.md:40–51`. Oracle phân biệt đúng hai lỗi restored. Hồ sơ ghép cặp lịch sử còn thiếu. |

### Các phép phản chứng trọng tâm

**F4a và F4b.** Tôi thực thi riêng hàm phân loại, tổng hợp từ mã ứng viên trong bộ nhớ, không chạy fixture ghi đĩa.

| Đầu vào tổng hợp | Windows | Linux |
|---|---|---|
| 53/58 | rc 1 | rc 1 |
| 57/58 | rc 1 | rc 1 |
| 58/58 đúng ID, thứ tự và ngoại lệ | rc 0 | rc 0 |
| Bỏ riêng từng mục | 58/58 phép bị từ chối | 58/58 phép bị từ chối |
| Đảo thứ tự kết quả | rc 1 | rc 1 |
| Thêm mục trùng | rc 1 | rc 1 |

Trên g16, `_mutants_bad` nhận cả 53, 57, 58 chuỗi `killed` với danh sách lỗi rỗng.

H′ phân loại rc 0 là `SURVIVED`, rc 1 đúng marker là `killed`, rc 2/124/−9 là `ABNORMAL_EXIT`, rc 3 ngoài ngoại lệ là `UNMEASURED_MANDATORY`. Ba vị trí ngoại lệ Linux là #10, #48, #49.

**G4.** T:674–710 đặt `0.3`, kiểm giá trị gốc `2.0`, phục hồi trong `finally` rồi chạy lại hai kênh. T:752–772 dùng khoảng `[0.2,2.0)` và `[1.8,4.0)` tương ứng. Ca barrier kiểm thứ tự `worker_enter → terminal → writer_done → worker_unblocked → worker_done`. Ca mặc định còn kiểm transport trễ 0,45 giây vẫn được phép đúng một lần.

Biên nhận H ghi mutant giữ khóa trong xác minh bị bắt ở `cắt hạn chót`, Linux 6,001 giây và Windows 6,014 giây với `joins=[0.3,0.3]`. Đây là số Dispatcher đo. Phiên review này không đo lại thời gian thực.

**ABA.** Tôi chạy riêng bảy assertion T:1030–1036 bằng dữ liệu tổng hợp, trên cả `authority.json` và `durable.json`.

- 14/14 phép làm sai từng điều kiện dừng đúng assertion đầu tiên.
- 2/2 ca dương đi hết `one_change → distinct → reason → restored → cleanup → recheck → grant`.
- Hai ca bổ sung với `rep` rỗng cho `restored (fixture replace failed)`. Khi replace đã trả về nhưng sai danh tính, nhãn là `restored`.
- Bốn log g18 có `fault_count 1`, `suite_rc 1` đúng đối chứng âm. Không cộng vào mutation killed.

## 3. Bảng quét chín lớp kế thừa

| `class_slug` | Trạng thái | Đối chiếu và phạm vi đóng |
|---|---|---|
| `fixture-attribution-and-windows-proof` | **Mở P2** | F1/F2 **ĐÃ VÁ THẬT** trong phạm vi entrypoint, spy, audit, registry và holder native, T:235–261, 287–297, 434–584, 1210–1254. F3/F4a đóng. F4b, F5, ABA/#47 mở theo mục 1. |
| `grant-freshness-not-bound-to-authority` | Đóng | G1–G4 **ĐÃ VÁ THẬT** trong lát fixture. E:92–101, 186–217, 756–835. T:624–813. Kiểm freshness, receipt, quyền tại effect và terminal khi worker chậm. |
| `state-write-paths-not-contained` | Đóng | P1–P6 **ĐÃ VÁ THẬT** trong phạm vi lịch sử. E:254–418, 503–555, 708–714. T:1016–1161. Neo root, stage, lock, readback, projection và cleanup theo danh tính. |
| `revocation-latch-reopens-on-old-alias` | Đóng | R1/R2 **ĐÃ VÁ THẬT**. E:66–78, 667–687, 822–834. T:448–540. Xác minh trước observe và dùng sàn từ record cùng RAM, có ca restart. |
| `record-and-payload-validation-gaps` | Đóng | V1–V3 **ĐÃ VÁ THẬT**. E:427–465, 588–627, 642–654, 811–821. T:624–660, 814–858. Giữ kiểm kiểu, miền giá trị và thời gian receipt. |
| `durability-success-without-proof` | Đóng | D1 **ĐÃ VÁ THẬT** trong hợp đồng fixture. E:467–495, 503–563, 734–739. T:401–433, 956–1004. Kiểm flush, barrier, proof và phục hồi. |
| `setup-receipt-time-unchecked-at-open` | Đóng | T1/T2 **ĐÃ VÁ THẬT**. E:84–101, 708–717. T:814–858. Kiểm giờ tại quyết định mở và thu hồi receipt vừa ghi khi quyết định cuối lỗi. |
| `online-check-without-writer-serialization` | Đóng | C1 **ĐÃ VÁ THẬT**. E:396–425, 727–739, 765–768. T:1162–1194. Khóa OS dùng chung và ca cạnh tranh trước lookup. |
| `fixture-sentinel-artifact-exempt` | Đóng | **ĐÃ VÁ THẬT** trong phạm vi scanner fixture. T:1272–1293. Có đối chứng đầu vào mang sentinel và kiểm artifact của phiên. |

Các kết luận đóng trên đây giới hạn ở chức năng và fixture offline được giao. Không suy rộng sang adapter thật, ACL hiệu lực hay principal tách biệt.

## 4. Định danh và phạm vi Git

### Reviewer tự đo

Các lệnh đọc Git và kiểm tra Python dưới đây trả rc 0.

| Lệnh/phép đo | Kết quả |
|---|---|
| `git log -1 --format="%H %T %P"` | H′, tree và duy nhất một cha B′ khớp |
| `git --no-optional-locks status --porcelain` | Rỗng đầu và cuối lượt |
| `git diff --raw --no-abbrev HEAD^ HEAD` | Đúng 9 blob, mode `100644` theo §4 |
| `git diff --numstat HEAD^ HEAD` | 9 tệp, +2403/−10, tổng 2413 |
| `git diff --check HEAD^ HEAD` | Không có lỗi |
| `git bundle verify` trên hai bundle | Cả hai rc 0 |
| `git bundle list-heads` và `git log` từng ref | Đủ 2 ref candidate và 10 ref lịch sử, OID/tree/cha khớp |
| Python `-B`, SHA-256, AST, oracle tổng hợp | Các phép đo trình bày tại mục 1–2 |

Git có cảnh báo không đọc được global ignore trong profile. Tôi không truy cập bổ sung đường dẫn đó.

| Hiện vật | SHA-256 tự đo |
|---|---|
| `candidate.bundle` | `6939dd2ddf9b28d0fd4ff7e278cb9ef9fae5a105852134f9debd079defcd85c2` |
| `history.bundle` | `b3bc84b77db84f1594f48c27b7a11410d92714877238f6c1c34202ba2d14a810` |
| `prompt.snapshot` | `090fa2b7405f1d91f65ec77d0686de5cfcd6c68b5352ea8b7f3e5b52ede4b682` |
| `wp1915-r2.md` | `6cc6416554e7bde617bd5165f233d514a168462ccf76fe37fd7710d2efce8919` |

Đặc tả đóng băng khớp nội dung trong snapshot. Không có thay đổi checkout.

### Phạm vi diff

| Tệp | Thêm | Bớt |
|---|---:|---:|
| `ops/environment/README.md` | 24 | 0 |
| `references/golden/parser_surface.json` | 2 | 0 |
| `references/golden/tool_inventory_inventory_decision.json` | 14 | 3 |
| `references/golden/workflow_audit.json` | 7 | 7 |
| `scripts/tl.py` | 6 | 0 |
| `scripts/tl_core/cli.py` | 9 | 0 |
| `scripts/tl_core/command_registry.py` | 2 | 0 |
| `scripts/tl_core/env_setup.py` | 846 | 0 |
| `scripts/tl_core/env_setup_test.py` | 1493 | 0 |

Đã đối chiếu route lazy, parser, metadata local-write, ví dụ README và các thay đổi golden. `workflow_audit.json` giữa H và H′ chỉ đổi `files_scanned` từ 78 lên 79. Lịch sử first-parent B..B′ chạm chín tệp có hai merge #1849 và #1876.

So H với g12/g13/g15/g16, chỉ `env_setup_test.py` khác. G16..H là +142/−44. Không có commit g17 trong chuỗi bàn giao.

Phần dư trần theo §5 còn **0 tệp, 102 dòng thêm, 137 tổng thay đổi**.

## 5. Windows M3 và biên nhận

**M3 = `required`** theo ADR-0060, thứ tự xét như sau.

1. Không thuộc làn lưu trữ.
2. Diff Python có `os.name`, `subprocess`, `encoding=`. Khớp bước 2 và dừng.

### Bằng chứng H của Dispatcher đã đối chiếu

Hash `linux-evidence.json` và `windows-verified.json` khớp bàn giao. Tôi so thứ tự ID với khai báo fixture, prefix mutation, marker, số lượng và ngoại lệ.

| Phép đo | Linux H | Windows native H |
|---|---|---|
| Fixture | rc 0, 25 PASS | rc 0, 26 PASS |
| Mutation cũ | 50/53 | 53/53 |
| Mutation bổ sung | 5/5 | 5/5 |
| #8 | `WRITE_PATH_CHANGED` tại grant | Cùng marker |
| #43 | Tráo root trước `mkdir` | Cùng marker |
| #47 | `AGENT_WRITABLE_STATE` tại grant | Cùng marker |
| Ngoại lệ F4 | #10, #48, #49 | Không |

Cặp Windows B/H có B rc 1, 20 ABSENT và 6 FAIL. Sáu ID đỏ là `lazy_route`, `flag_conflict`, `registry_metadata`, `docs_examples`, `log_sentinel`, `fake_adapter_scope`. H có đủ 26 ID bắt buộc PASS cùng thứ tự.

### Bằng chứng H′ của Dispatcher đã đối chiếu

| Trạng thái | Kết quả |
|---|---|
| `passed` | Linux fixture rc 0, 25 PASS, 50+5 killed. Windows golden và doc-claims B′/H′ rc 0. Linux doc-claims hai cây `ok=true`, `flags=[]`. |
| `failed` | Windows fixture lệnh gốc H′ rc 1 sau 26 PASS do cp1258. Linux golden B′/H′ cùng lệch duy nhất `doc_claims_check_fixture` trong 20 ca, thuộc ngoại lệ so nền N6. |
| `skipped` | Không thấy ID bắt buộc ghi `skipped` trong các biên nhận đã kiểm. |
| `not_run` | `crash_offline.agent_principal` trên hai nền, ba mutation Windows-only trên Linux. Mutation Windows lệnh gốc H′ chưa thực thi do lỗi in. |
| `MIỄN` | N6 Windows `env_setup_test` theo biên nhận Dispatcher trong gói. |
| Vô hiệu | Linux golden lượt đầu rc 124, không dùng làm bằng chứng đạt. |

Lượt Windows H′ đặt `PYTHONUTF8=1` được Dispatcher báo rc 0, 26 PASS, 53+5 killed. Đây là bằng chứng chẩn đoán. **Chưa xác lập M3 xanh trên B′/H′ bằng cặp fixture đầy đủ cùng harness.**

Các kết quả selftest 1792/1792, worker, workflow, determinism và snapshot được bàn giao cho H. Không chuyển trạng thái đạt của chúng sang H′.

## 6. Giới hạn và điều kiện xử lý

- Review độc lập chỉ đọc, các phản chứng chạy trong bộ nhớ. Không chạy lại toàn suite, full Windows CI, hosted CI, LIVE hoặc thao tác Git ghi.
- Chưa đo độc lập model/effort phục vụ từ biên nhận launcher kết thúc. N5 thuộc phần Dispatcher phải xác nhận. Nếu launcher không đo được hoặc không khớp, áp dụng E2 và không tính lượt theo §9.
- Chưa xác minh trực tuyến lease, quota, quyết định miễn và xuất xứ các log lịch sử bị thiếu.
- Lớp `fixture-attribution-and-windows-proof` có hai lần kế thừa theo §11. Lượt này là **lần thứ ba**. Cần mục sổ `xet_lai_cach_lam` neo lượt trước khi vá theo ADR-0069 Q4.2/Q6.
- Nếu đủ điều kiện mở attempt 2, phạm vi sửa mã vẫn giới hạn ở `scripts/tl_core/env_setup_test.py`. Finding bằng chứng ABA cần Dispatcher xử lý riêng.

## 7. `verdict_lop.v1`

Theo ADR-0069 Q5 và N3, `bang_lop` chỉ chứa lớp có finding lượt này. Lượt 1 của WP1915 giữ `doi_chieu` rỗng.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1915",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "73e495a3efae3a28890c5c9970e06f044f9588c4",
  "luc": "2027-01-01T19:38:11Z",
  "reviewer": {
    "provider": "openai_codex",
    "model_family": "gpt-6"
  },
  "nguon": "d8a9da8bef7443c4abf09904c2e8559c",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F4b",
      "class_slug": "fixture-attribution-and-windows-proof",
      "muc": "P2"
    },
    {
      "id": "F5",
      "class_slug": "fixture-attribution-and-windows-proof",
      "muc": "P2"
    },
    {
      "id": "ABA/#47",
      "class_slug": "fixture-attribution-and-windows-proof",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "fixture-attribution-and-windows-proof",
      "finding_ids": ["F4b", "F5", "ABA/#47"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN=changes_requested
