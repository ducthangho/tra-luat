## #1757 · R4 · Claude Code approve, còn một P3 đóng bằng sổ

Revision 4 theo [quyết định nâng trần](https://github.com/ducthangho/tra-luat/issues/1757#issuecomment-7827974161), chỉ cho đúng một R4. Kế tiếp [biên nhận R3](https://github.com/ducthangho/tra-luat/issues/1757#issuecomment-7827952819). Mission [#1759](https://github.com/ducthangho/tra-luat/issues/1759). Không chuyển quyền hoặc phê duyệt từ #1754.

**Đo nguồn trước nháp**, chốt 2026-12-18T02:22:13Z, mỗi phép đo một biên nhận JSON (argv, cwd, rc, UTC, băm) qua `bienhan.py` `7a8ed4e34b756bc858b03a7bc2dd3dbdbdd7a52fb56202867b9630d881cb65cc`; manifest `bienhan.sha256` `9cd4d635e06a8cc78ff6449fa38376b6a99626ee94191f9b4c75790f1981e280`:
- policy và schema change-impact vắng tại B0 `72800e38` và master `0f784131` (`git ls-tree` rỗng, rc 0; cả hai OID là `commit`);
- classifier `ops/lease_publish.py` (blob `56a115ded154186ac33e3bd21ce37d3eb33c84bf`, giống nhau ở B0 và R4) trả `sensitive`;
- ruleset `20856202` active, required checks `gate`, `gate-packet-loop`, `gate-ops`, `kiem-lease-pr`, `gate-registry`, `gate-cong-cu-gop`.

**Đặc tả.** `ops/specs/wp1757-r4.md`, commit cục bộ `6b9102bf4bf84a255e9e8f4e0168b2961a2c3c18`, tree `161aac98fd415bcb37f4a46e514a4ddb90302b11`, cha R3 `5203df58`, blob `3b2ad7f4c8c3a47fd73055aa83a36040e1daf853`, SHA-256 `e2efca4ab14c894a49960aea8275d7e6f1d480764099d7d930291e46727f3f7d`. Chưa push. Codex `gpt-6.3-astra` high soạn qua Common Launch `e86f532245834b77aa35a39daf8c447e`, chỉ thêm đúng tệp đặc tả. Bảy trường §1.3.2 có giá trị kèm biên nhận: `change_policy_sha: null · vang_tren_canonical`, `effective_write_set` hai đường launcher, `effective_review_class: sensitive`, `required_checks` sáu check ruleset cộng Windows native §8.3, `land_obligations` theo §8.4–§8.5 cộng human audit đúng H và M7, `spec_hash` ngoài tệp.

**Trước review, có biên nhận** (manifest `bienhan-r4.sha256` `b0f057fe78208de1ca75c0ff22dca4eb8357b895aaefc6206634229e2f7eece7`): `sha256sum -c` năm công cụ 5/5; K1 v3 2 dương, 5 âm; N1 15/15 trên blob R4.

**Review.** Claude Code `claude-opus-5-5`, Common Launch `e8e2608011ff4127a6125622dd60d46f`, dac_ta/4, 2026-12-18T02:27:14Z → 02:34:12Z, rc 0, phiên mới chỉ đọc, hook tắt, snapshot không đổi. Verdict `approve`, SHA-256 `e1ca64dc1f35eb23db7ad3a5958dbb5d9ff618bfb2b070c3d4fc05f7638e8fce`. Sổ lớp SHA-256 `f43fa87be72c1a4f6c136fa1db8f905a693bbed1dd6ef2706b307352d54296f1` qua kiem-verdict `--truoc` dac_ta-3. Không P0–P2. Trust Claude cho clone tạm do chủ kho cho phép riêng lượt này, đã gỡ.

- F50 P3 · `tran-adr-0069-chua-khai-trang-thai` (lớp này lần 3): R4 chưa nói rõ ngoại lệ nâng trần với ADR-0069 Q2/Q3 và các câu "không nâng trần" ở §8.1, §9. Đóng bằng sổ `khac` ngay sau biên nhận này, không cần R5.

**Bổ sung sau review** theo dữ kiện reviewer nêu, ghi rõ là đo sau review (manifest `bienhan-sau-r4.sha256` `1322c39b0a182153a945936acea3ef1bef3a4adeedae5010ec56e89306d435e7`): biên nhận riêng `n1check`; ghim K1a commit/tree/cha/blob; Q2 đếm lại 12 run.json, phiên soạn R4 `e86f5322` là `openai_codex`, khác phiên review; OID blob classifier.

Q2: 4/4 revision đã qua review; 0/2 Codex review đặc tả; 0/5 vòng review mã; 0/5 Codex review mã. Chưa gọi Antigravity: `agy` chưa đăng nhập. Không đóng băng, lease, thi công, push hoặc merge.
