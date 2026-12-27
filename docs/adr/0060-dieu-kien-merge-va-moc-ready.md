# ADR-0060 — Điều kiện merge, mốc bỏ draft và làn sổ sách

- **Trạng thái:** Accepted (2026-10-31, chủ kho `ducthangho` duyệt `spec_hash` `614f9eec…afbe5` của đặc tả packet
  ở Issue #1085 issuecomment-6543878208 — tệp định danh bằng băm, tìm theo Issue ấy; thi hành bằng packet
  `DIEU-KIEN-MERGE-VA-SO-SACH` revision 1 · generation 1 — không phải một phiên tự đặt quy ước)

ADR này là luật **độc lập**. Nó không kích hoạt, không sửa và không mượn hiệu lực của `ADR-0054`; chỗ nào hai ADR
nói cùng một việc thì packet áp ADR này đọc ADR này. Mục tiêu của chủ kho: quá trình vá → push → merge → land → ghi
sổ → đóng WP phải nhanh, không bước thừa, vẫn an toàn.

## Vì sao — số đo 31-10-2026

| # | sự kiện | số đo | hệ quả |
|---|---|---|---|
| S1 | luật merge cũ | bảng ngưỡng §8 cho P3 (và P2 ở `routine` chưa áp `ADR-0054`) thành nợ do agent tự ghi | lỏng hơn chỉ thị chủ kho |
| S2 | Windows local | `ADR-0057` §2: chỉ áp khi đã chạy; máy offline thì không áp | lỏng hơn chỉ thị chủ kho |
| S3 | `ADR-0054` | "CHƯA KÍCH HOẠT", chờ #812–#816 (Issue #814, #816 còn `open`) | luật đã viết mà không áp |
| S4 | mốc bỏ draft | không luật nào; "draft" chỉ xuất hiện ở draft land PR của mission | — |
| S5 | PR mở tự động | `ops-open-pr.yml` chạy `gh pr create` không `--draft` | PR ra đời ở trạng thái ready |
| S6 | PR sổ sách | 79 PR tiêu đề `land(`/`ghi-so(`/"ghi sổ" từ 24-10 đến 31-10 | đơn vị: PR |
| S7 | ghi sổ đệ quy | #1050→#1056→#1060, #1058→#1071→#1075; #1056 và #1060 thêm 14.778 dòng | ghi sổ sinh ghi sổ |
| S8 | PR sổ sách chạy Windows đủ | #1071 chỉ chạm `ops/reviews/**`: 35 check run; `gate-packet-loop (windows-latest)` 84 phút | `workflow_dispatch` luôn `day_du` |
| S9 | PR "duyệt landed" | #949, #951, #953, #956; mốc Workflow definition cần GraphQL, 403 trong phiên web | chờ người làm cầu nối dữ liệu |
| S10 | connector tự bắn khi bỏ draft | `ops/reviews/wp461-review-1-codex-verdict.receipt.yaml`: `auto (Draft marked ready…)` | xung đột với "xong connector rồi mới bỏ draft" |
| B1 | git bundle sang Windows | `tra-luat-win`: bundle 882 byte, H/tree/cha khớp, `adr-song` rc=0, 28 s | đường đưa ứng viên chưa push sang máy Windows |
| C1 | connector trên PR draft | PR #1084: `@codex review` lúc ~13:04Z, review 5722826710 neo đúng head lúc 13:07:45Z | connector chạy được khi còn draft |

Số đo B1 và C1 ở phụ lục §8 và §9 của đặc tả.

## Quyết định

**M1 — Severity.** Điều kiện merge: 0 finding P0, P1, P2 mở. Mỗi P3 hoặc **đóng có bằng chứng** (reviewer xác nhận
theo bảng lớp §8.3), hoặc **chủ kho miễn** bằng một comment nêu slug finding, SHA, lý do và hướng xử lý. Trước push,
comment miễn đăng trên Packet Issue, neo SHA ứng viên cục bộ (M12); sau push, đăng hoặc dẫn lại trên PR. Quyết định
miễn neo SHA nào chỉ có hiệu lực cho đúng SHA ấy. Agent không tự ghi nợ P3. Cấm giảm số lớp bằng gộp slug hoặc đổi
hạng. Điều kiện dừng theo P3 chỉ xét khi đã hết P0–P2 và vòng đang xét là vòng vá thêm vì P3: vòng ấy không giảm số
lớp P3 thì dừng, checkpoint chủ kho. Vòng vá P0–P2 không bị điều kiện này chặn, kể cả khi số lớp P3 là 0 → 0. Mọi
điều kiện dừng và trần khác giữ nguyên. Với packet áp ADR này, M1 thay bảng ngưỡng §8; P0 vẫn chặn như cũ.

**M2 — Review theo lớp.** Reviewer khái quát mỗi biểu hiện thành một lớp nguyên nhân và quét mọi biểu hiện cùng
lớp trên candidate trước khi báo. Cách ghi (slug, bảng lớp, tỷ lệ đóng lớp) giữ nguyên §8.3.

**M3 — Windows.** Phân loại theo thứ tự, dừng ở bước đầu tiên khớp:

1. PR thuộc làn lưu trữ (M8) ⇒ `not_required`.
2. `required` khi diff chạm `*.ps1`, `*.cmd`, `*.bat`, `*.sh`, `scripts/deploy-*`, `.claude/dev/**`,
   `.github/workflows/**`; hoặc thêm/sửa dòng chứa `os.name`, `sys.platform`, `platform.system`, `subprocess`,
   `encoding=`, `os.sep`, `pathlib` trong tệp mã (`*.py`, `*.ps1`, `*.sh`, `*.yml`; không xét `*.md` và bản ghi
   thụ động); hoặc đặc tả khai `windows: required`.
3. `not_required` khi mọi tệp của diff là `*.md`, hoặc nằm trong `docs/**`, `ops/land/**`, `ops/reviews/**`,
   `ops/specs/**` mà không phải `*.py`, `*.ps1`, `*.sh`, `*.cmd`, `*.bat`.
4. Còn lại `unknown`: reviewer phải chốt `required` hoặc `not_required` kèm lý do trong verdict. `unknown` chưa chốt
   thì chặn.

Reviewer được nâng mức; agent không được hạ. `required` ⇒ chạy trên máy Windows của chủ kho qua Desktop Commander
theo `ADR-0057`/`0058`/`0059` (khoá, kiểm tải, cô lập, sổ đo). Lượt này cộng thêm vào Windows CI, không thay.

"Xanh" đòi đủ ba điều, theo thứ tự:

- (a) hai lượt (SHA nền và ứng viên), cùng máy, dựng trong cùng một lệnh; mỗi lượt chạy trọn tập test bắt buộc và
  có danh sách test ID kèm kết quả. Thiếu lượt, thiếu báo cáo, lỗi setup, hoặc test bắt buộc bị `skipped`/`not_run`
  ⇒ không xanh. Ứng viên chạy 0 test ⇒ không xanh.
- (b) tập test ID đỏ trên ứng viên nằm trong tập đỏ trên nền.
- (c) ca đỏ thuộc tệp trong write set ⇒ chủ kho quyết.

**M3(a.1) — Nghĩa vụ kiểm chứng trên hai nền tảng cho #1748.**

Điều khoản này bổ sung duy nhất cách xác định hoàn thành phần (a) cho ba ID ở bảng dưới.
Không đổi tập ID phải gọi, M3(b), M3(c), M4, M9, K0–K7, các kiểm tra CI hay thẩm quyền duyệt.
Không thay trạng thái gốc của bất kỳ lần chạy nào.

**Phạm vi và hiệu lực.** Chỉ áp dụng sau khi bản sửa đã được duyệt theo E3/E5, land vào master
qua quy trình đang có hiệu lực và được đọc lại trên lịch sử first-parent. Packet đưa bản sửa
vào kho không được sử dụng điều khoản này. Bắt buộc có MCR triển khai và đặc tả #1748 r3/g3
được duyệt riêng, xác định SHA-256 đặc tả, hash nội dung ADR đã land, mốc land thực và biên nhận
chuyển tiếp suất chưa sử dụng. Thiếu một điều kiện thì áp dụng nguyên M3(a).

- Mission #1642, Packet #1748. Nền B là 93a53ff220234bb0d1636807483ebdb171c763f9.
  Ứng viên T là f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd, có đúng một cha B. Tree của B và T
  là tree do chính hai commit ấy ghi; không neo riêng OID tree.
- Một suất gh-1642-wp1748-r2-g2-paired-M3. Không đổi ID khi chuyển generation.
  Không áp dụng cho bất kỳ SHA, generation hoặc lượt nào khác. Thu hồi hay đổi mốc trước khi
  cấp thì dừng. Cấp một lần tiêu quyền chạy, chỉ còn quyền kiểm tra chứng cứ của chính lượt đó.

**Cách đo.** Một lệnh duy nhất trên máy Windows của chủ kho. Chạy B rồi T, mỗi bên chạy Windows
native đầy đủ và kiểm tra POSIX bổ sung trên cùng máy, cùng nguồn, trên hệ tệp Linux cách ly.
Mỗi cặp (SHA, ID) phải có lần gọi gốc trên cả hai nền, đối chứng dương và âm, log và hash riêng.
Lưu nguyên kết quả Windows kể cả khi skipped. Riêng một nhánh giới hạn nền tảng trong bảng
có thể hoàn thành nghĩa vụ bằng tổ hợp chứng cứ nếu đạt mọi điều kiện cùng dòng và mọi điều
kiện chung. Khi Windows hỗ trợ thao tác thì phải chạy hết ca trên Windows. Không ép skip.

| ID | Bằng chứng native bắt buộc | Bằng chứng POSIX bắt buộc |
|---|---|---|
| r812_nguoi_giu_dau_cheo_nguoc | Lease trả 7 đúng chốt trước khi báo tương đương dấu chéo. Kiểm hai cách viết trỏ cùng đích và một đích khác. | Ca gốc đạt. Bắt được đột biến bỏ chuẩn hóa dấu chéo vì sai kết quả lease. |
| r812_r6_receipt_native | Review nền trả 0, khôi phục state, vào đúng nhánh native chỉ có trên POSIX. Đối chứng NUL trả 11, state không đổi. | Tên chứa byte 0x80 thực, record-review trả 8 và state giữ nguyên từng byte. Bắt đột biến ghi trước mã hóa do phá state. |
| bien_nhan_sha256_root_xuong_dong_dem_MOT | Nếu không tạo được tên chứa LF, phải tái hiện WinError 123 tại mkdir, tạo được thư mục hợp lệ cùng cha và kiểm đếm một biên nhận SHA-256 trên đường dẫn hợp lệ. Nếu tạo được thì ca gốc phải đạt. | Thư mục có LF thật, hai độ dài 64/40, rc 0 và đếm một. Bắt đột biến tách dòng sai và bác bỏ qua vô điều kiện. |

**Kết luận.** Ghi kết quả hoàn thành nghĩa vụ tách khỏi kết quả gốc. Cấm nâng skipped thành
passed. Không trừ lỗi khỏi tập đỏ. Thiếu hoặc lặp cặp, not_run, sai mốc, nguồn cũ, skip khác
lý do, thiếu đối chứng, lỗi setup, timeout, crash, mất log, không chứng minh được cách ly hoặc
không dừng được hậu duệ đều làm M3 không xanh. Cấm dùng rc tổng thay kết quả từng ID.
Reviewer độc lập phải xác nhận từng cặp và điều kiện chung trên đúng biên nhận. Dispatcher
không có quyền tự xác nhận hoặc mở rộng danh sách. Nếu cổng hiện hành bác chứng cứ thì dừng,
không sửa cổng hay bỏ qua kết quả trong phạm vi điều khoản này.

Máy không `Online` trong `list_devices`: hết hạn báo thì báo chủ kho; hết hạn chờ thì packet sang `blocked` (hai hạn
ở mục *Tham số*). Không tự miễn. Với packet áp ADR này, điều này thay câu "máy offline thì vế này không áp" của
`ADR-0057` §2.

**M4 — Đưa ứng viên sang Windows.** Clone nền từ GitHub trong thư mục riêng của phiên, nhập git bundle của ứng viên,
kiểm commit, tree và cha khớp từng hash, rồi mới test. Căn cứ: B1. Bundle lớn chia nhiều lần ghi; trần kích thước
chưa đo.

**M5 — Push.** Nhánh code đẩy một lần chính, sau khi review offline approve và gate trước push đạt trên đúng SHA.
Mỗi lần push thêm cần checkpoint chủ kho và một dòng biên nhận (SHA trước/sau, lý do); số lần tối đa ở mục *Tham
số*. Quá số ấy ⇒ đóng PR, mở generation mới. Không không gian tên nào được miễn đếm.

**M6 — Draft và đề xuất merge.** PR mở ở draft. Khi chưa đủ mọi điều kiện, cấm cả bốn: bỏ draft; nói "sẵn sàng
merge" hay "có thể merge" ở bất kỳ đâu; gọi merge; bật auto-merge. Báo theo mẫu
`CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu …`, liệt kê từng điều kiện còn thiếu.

Điều kiện bỏ draft:

- bằng chứng CI đáp ứng §10.2.2–§10.2.3 trên đúng head; mốc bắt buộc chưa đo được phải ghi thiếu và tiếp tục chặn,
  trừ waiver hợp lệ theo protocol;
- connector đã review đúng commit (dòng `Reviewed commit:` cho đúng SHA) và các finding của nó đã được đọc;
- M1 đạt; M3 đạt nếu `required`;
- PR head bằng SHA đã approve.

Commit mới ⇒ PR về draft. Điều kiện nào ở trên cũng miễn được theo mục *Quyền miễn của chủ kho*.

Cách gọi connector có hai trạng thái theo C1. **C1 ĐẠT (hiện hành):** gọi bằng comment `@codex review` khi PR còn
draft; lượt connector tự động khi bỏ draft trên cùng SHA không mở vòng mới, kết quả của nó chỉ để đối chiếu.
**C1 chưa đạt** (connector đổi cấu hình và phép đo lại cho kết quả khác): connector thành điều kiện merge thay vì
điều kiện bỏ draft; được bỏ draft khi mọi điều kiện khác đủ, kèm dòng `CHƯA ĐỦ ĐIỀU KIỆN MERGE: chờ connector trên
<SHA>`; lượt tự động sau khi bỏ draft là lượt connector duy nhất cho SHA ấy. Trong trạng thái này, bỏ draft không
phải đề xuất merge; câu "sẵn sàng merge" vẫn cấm.

**M7 — Một lần duyệt.** Chủ kho duyệt một lần, neo SHA H. Lần duyệt ấy bao gồm: merge, thu bằng chứng hậu merge,
ghi sổ, dọn hai đợt quanh việc nhả lease theo `ADR-0070` (đợt 1, nhả lease, đợt 2), rồi đóng WP. Đóng WP cần biên nhận
dọn `ADR-0070` D10 (comment riêng, đăng SAU bản ghi M8 và trỏ nó); dọn không chặn `landed`. Hậu kiểm thất bại ⇒ không
`landed`, không đóng WP. Agent không tự duyệt.

**M8 — Sổ sách.** Ghi sổ hoàn tất là một bản ghi có cấu trúc đăng lên Issue của WP và đọc lại khớp. Trường tối thiểu:

- packet, revision, generation, `spec_hash`;
- H và tree(H);
- biên nhận review và cách xử lý từng finding;
- Windows local và CI PR;
- lần duyệt của chủ kho;
- merge M, các cha, tree(M), CI master;
- nghiệm thu từng mục;
- lease cuối (`lease_cuoi`); việc nhả ghi ở biên nhận `ADR-0070` D10, vì bản ghi này đăng trước đợt 1 và trước nhả lease.

Lời miễn của chủ kho ghi theo mục *Quyền miễn của chủ kho*.

Bản ghi ấy là **điểm cuối**: không review bằng model, không mở PR, không chạy Windows cho nó. Sửa thì đăng bản ghi
mới trỏ bản cũ. Bản ghi dẫn hiện vật bằng permalink SHA, không bằng tên nhánh (`ADR-0070` D5 mục 8).

**Làn lưu trữ.** Phần lưu Git đi qua một PR lưu trữ mỗi tuần. PR ấy chỉ chứa bản ghi thụ động trong `ops/reviews/**`
và `ops/land/**`; không chứa `ops/leases/**` hay `ops/specs/**`. Nó không cross-review bằng model, không chạy Windows,
và không chặn việc đóng WP. Lease và đặc tả đi làn thường.

**M9 — CI.** Giữ CI trên PR và CI trên master sau merge; gate local không thay CI. `full_mutant_audit` bắt buộc khi
diff chạm `.claude/dev/**`, `ops/**/*.py` hoặc `.github/workflows/**`; còn lại không bắt buộc.

**M10 — Hiệu lực.** Luật này áp cho một packet khi và chỉ khi blob đặc tả mà `spec_hash` của lease trỏ tới có
**đúng một** dòng khớp `^dieu_kien_merge: ADR-0060@([0-9a-f]{40})$`, và OID bắt được qua ba phép đo của `ADR-0053`
mục *Hiệu lực*, thay đường dẫn bằng `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`. Thiếu dòng, hai dòng, phép đo
sai hoặc không đo được ⇒ luật cũ, fail-closed. Không hồi tố.

**M12 — Review offline trước push.** Vì M5 đòi approve trước push, ADR này tự ghi cách đọc các điểm §7 và §13 của
protocol trước push:

- mỏ neo là SHA ứng viên cục bộ và bundle của nó;
- handoff, verdict và biên nhận ghi lên Packet Issue;
- sau push, đối chiếu PR head bằng SHA đã approve, rồi dẫn lại evidence vào PR.

Mọi phép so của §7 giữ nguyên, chỉ đổi mỏ neo.

## Tham số

| tham số | giá trị |
|---|---|
| báo chủ kho khi máy Windows không Online | 15 phút |
| packet sang blocked khi máy Windows không Online | 24 giờ |
| số lần push thêm tối đa mỗi PR | 2 |
| hạng chặn merge | P0, P1, P2 |
| P3 còn mở | đóng có bằng chứng hoặc chủ kho miễn |
| dòng khai hiệu lực | dieu_kien_merge: ADR-0060@<oid40> |
| miễn mốc cổng | `mien_cong: <NEO40> <mã,…> — <lý do>` của chủ kho (mục *Quyền miễn của chủ kho*) |

## Quyền miễn của chủ kho

Theo #1788 (đặc tả `mien-cong-k` r6). Chủ kho miễn được MỌI bước, cổng lẫn thủ tục. Miễn không viết lại kết quả thành
"đạt": bước được miễn vẫn được đo (nếu có cổng) và được in hoặc ghi là MIỄN. Mỗi lời miễn neo một định danh, liệt kê
đúng bước, có lý do; lời miễn hỏng không miễn gì. Chỉ chủ kho đăng; agent ghi hộ theo ADR-0067 khi chủ kho nói rõ bước
và neo trong phiên.

- **Cổng máy kiểm:** dòng `mien_cong: <NEO40> <mã,…> — <lý do>` trong comment readback của chủ kho (`--chu-kho-comment`).
  `kiem-merge` neo head H, mã ⊆ `K0 K1 K2 K2b K3 K4 K5 K6 K7`; `kiem-dong-wp` neo `merge_commit` của M8, mã ⊆
  `D1 D2 D2b D3 D4 D5`. Mọi dòng mở đầu `mien_cong:` sai dạng (mã lạ, trùng, thiếu lý do, `-` thay `—`) làm vô hiệu
  toàn bộ lời miễn của comment ấy. Cổng in `MIỄN`, `MIỄN-THỪA`, `MIỄN-HỆ-QUẢ`; dòng cuối ghi `CÓ MIỄN: …`. Miễn K0 in
  thêm cảnh báo vì khi ấy chưa xác minh GitHub sẽ merge đúng H. Mốc phụ thuộc không đạt ngầm khi mốc cha được miễn:
  K1 → K4 (audit người), K6; K2 → K2b; K3 → K5 (K5 vẫn chạy trên P3 offline); K7 → K2b; D1 → D2, D2b, D3, D4, D5.
- **Bước thủ tục:** dòng `mien_buoc: <SHA|#Issue> <tên bước> — <lý do>`, không cổng nào đọc, trừ `mo_lai_wp` mà
  workflow của M11 đọc; Executor bỏ bước ấy và ghi vào M8 mục `mien_buoc`. Tên gợi ý: `review_offline_M12`, `push_M5`, `windows_M3`, `connector`, `ghi_so_M8`,
  `don_rac_dot1`, `don_rac_dot2`, `nha_lease`, `bien_nhan_D10`, `mo_lai_wp`. Bước có cổng đo phải miễn bằng `mien_cong:`.
- M8 ghi mốc tiền merge được miễn ở `nghiem_thu` (`owner_waived`) và có thể thêm trường `mien_cong`, `mien_buoc`
  (neo, mã hoặc bước, lý do, URL).

## Những gì KHÔNG đổi

- Check bắt buộc của CI và branch protection giữ nguyên.
- `ADR-0057`/`0058`/`0059` giữ nguyên, trừ câu "máy offline thì không áp" của `ADR-0057` §2 với packet áp ADR này.
- Bốn mốc §10.2.2 không nới. Mốc chưa đo được xử lý đúng như §10.2.2–§10.2.3: ghi thiếu và tiếp tục chặn, trừ
  waiver hợp lệ đúng scope theo protocol hoặc lời miễn của chủ kho theo mục *Quyền miễn của chủ kho*; miễn không viết
  lại kết quả thành `passed`.
- Executor vẫn chỉ ghi trong effective write set; agent không tự approve hay merge.

## Cưỡng chế — M11

Cả hai cổng dưới đây đọc dòng `mien_cong:` theo mục *Quyền miễn của chủ kho* (#1788).

**1 cổng dòng lệnh và 1 workflow.** Cổng dòng lệnh (packet C, #1106): `.claude/dev/packet_loop.py kiem-merge` (điều kiện
bỏ draft/merge K0–K7 và K2b) và `kiem-dong-wp` (đóng WP D1–D5 và D2b), không đọc state. K2b (#1462) là làn G5, chỉ chạy khi K2 không đỏ; D2b (#1236 đợt C) đối chiếu lời
khai `gate_output` dương của biên bản M8 với hiện vật tại `oid` trên remote (tệp đánh giá khi `passed`, readback miễn
khi `owner_waived`), chỉ chạy khi D1 đạt và `gate_output` là `passed` hoặc `owner_waived`.
K7 (packet `KIEM-MERGE-M9`, #1120) cưỡng chế M9: diff chạm vùng M9 thì phải có một run
`ci-dot-bien-du.yml` `success` đúng head với mọi job `success` (`--dot-bien-du-runs`, `--dot-bien-du-jobs`), hoặc dòng
`full_mutant_audit: <head> mien` của chủ kho. Đo trên đủ tám vị trí cổng mà §20 của protocol liệt kê bằng
`rg -c 'ADR-0060|dieu_kien_merge' <tệp>`:

| vị trí cổng | kết quả |
|---|---|
| `ops/lease_publish.py` | 0 dòng |
| `.claude/dev/packet_loop.py` | 10 dòng (đo khi thi công #1911; #1120: 9; packet C: 6; lúc soạn ADR: 0) |
| `.claude/dev/launcher.py` | 0 dòng |
| `.claude/dev/gate_lifecycle.py` | 0 dòng |
| `.github/workflows/ci.yml` | 0 dòng |
| `.github/workflows/ops-publish-lease.yml` | 0 dòng |
| `.github/workflows/ops-kiem-dong-wp.yml` | 1 dòng |
| `ops/kiem_dong_wp_mo_lai.py` | 7 dòng |

**Workflow đóng WP** (packet `kiem-dong-wp-gate-b`, #1911): `.github/workflows/ops-kiem-dong-wp.yml` chạy khi một
Issue của kho bị đóng, hoặc khi gọi tay. Nó dùng bộ thu `ops/kiem_dong_wp_gate.py` và `ops/kiem_dong_wp_mo_lai.py`.
Issue của packet áp ADR này mà không ra `DAT` thì workflow mở lại Issue và đăng một comment nêu mốc thiếu, tối đa 3
lần mỗi Issue trong 24 giờ; quá số ấy thì lượt chạy đỏ, không ghi gì, và Issue vẫn đóng. Issue không có lease
`executor` hay `operator`, và packet mà mọi lease đã hết hạn trước khi `ADR-0062` land, thì workflow không đụng tới.
Packet bị hủy hay tách, chưa có bản ghi M8: chủ kho đóng Issue với lý do *not planned* hoặc *duplicate*. Miễn: chủ kho
đăng dòng `mien_buoc: #<Issue> mo_lai_wp — <lý do>` trên chính Issue. Workflow chỉ ghi ở hai đường: Issue bị đóng khi
biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`, hoặc gọi tay `workflow_dispatch` với `ap_dung: true`, kể cả khi biến chưa
đặt; ngoài hai đường ấy nó chỉ đo và in kết quả. Nó không đóng Issue, không cấp quyền, và không thay lần chạy
`kiem-dong-wp` trước khi đóng WP.

Ngoài hai lệnh và workflow ấy, ADR là kỷ luật executor và reviewer. Ba packet kế nhiệm biến nó thành cổng máy:

- **B** — collector bốn mốc: phần còn lại của #899, đo mốc Workflow definition bằng workflow Actions chỉ đọc.
- **C** — cổng điều kiện merge và đóng WP trong `packet_loop.py`, tách khỏi `ADR-0054` (cửa `accept` hiện đòi
  packet áp `ADR-0054`). Đã làm: `kiem-merge`, `kiem-dong-wp` (#1106).
- **D** — gọn hiện vật review, validator cho làn lưu trữ.

## Nợ

- Chú thích ở `.github/workflows/ci.yml` (job `gate-nhanh-manh`) ghi `full_mutant_audit` "BẮT BUỘC trước
  merge/land/release", rộng hơn M9, trong khi `ci-dot-bien-du.yml` chỉ chạy theo lịch hoặc gọi tay. Chưa sửa, vì
  `ci.yml` nằm ngoài write set của packet này.
- Branch protection của `master` chưa đo được từ phiên web (HTTP 403).

## Phương án bị loại

- **Đẩy ứng viên vào một không gian tên riêng và không tính là lần push:** vẫn là đưa code chưa đủ điều kiện lên
  remote, và mở đường lách bằng đổi tên ref.
- **Dùng Windows local thay Windows CI:** `ADR-0057` đã bác; local là một máy, không có run hay attempt GitHub.
- **Đưa biên nhận review vào chính lần push duy nhất:** biên nhận approve của SHA H không thể nằm trong commit H;
  thêm vào thì sinh SHA mới và phá exact-SHA.
- **Một PR sổ sách cho mỗi packet:** vẫn nhân đôi số PR và số lần merge master; bản ghi trên Issue đạt cùng mục tiêu
  mà không có PR.
- **Bot commit thẳng vào master:** thêm một writer vào canonical, cần quyền và ruleset riêng.
