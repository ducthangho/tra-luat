# MIEN-CONG-K r6 — Quyền miễn bất kỳ bước nào của chủ kho

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

Đặc tả đề xuất, chờ chủ kho duyệt băm. Không cấp lease, generation hay quyền push. Packet chạm điều kiện merge và
đóng WP nên thuộc E5 (ADR-0067): lease và duyệt merge do chủ kho quyết.

## packet_id · packet_issue
`mien-cong-k` · revision `6` · Issue: mở khi chủ kho duyệt băm (chưa có số). r4 thay r3 (SHA-256
`e430a54ad371c9e373f1e8a63e9e9c7ed320516164847fb84aab8d44fcf4b833`) vì chủ kho nới phạm vi; r5 vá review lượt 4; r6 vá lượt 5.

## nguon_cap_viec
- Chủ kho, 19-12-2026 03:52Z (gọi thoại): "anh có quyền miễn tất cả, tất cả các cây nào gì cần miễn là anh có quyền
  miễn hết" và "khi mà anh muốn nhanh hết cỡ thì anh có quyền miễn các bước".
- Chủ kho, 04:25Z: đồng ý cho phiên điều phối soạn đặc tả, qua review rồi trình duyệt băm.
- Chủ kho, 04:26Z: "soạn luật là để anh có quyền anh miễn tất cái gì mà anh muốn". Phiên chuyển lời làm rõ: không chỉ
  K0–K7 của `kiem-merge` mà cả bước hậu merge (M8, CI master…) và các cổng khác. Đây là lý do có r4.
- Bối cảnh: #1772, #1778, #1783 land với K3 đỏ (connector Codex hết hạn mức); `kiem-merge` chỉ nhận miễn cho K5, K6,
  K7; `kiem-dong-wp` không nhận miễn nào; hồ sơ phải ghi lệch bằng văn xuôi.

## review_class
`sensitive`. Reviewer: Google Antigravity, khác họ model với Executor Claude.

## Nguyên tắc
1. Chủ kho miễn được MỌI bước, kể cả bước máy kiểm (cổng) lẫn bước không máy kiểm (thủ tục).
2. Miễn không bao giờ viết lại kết quả thành "đạt". Bước được miễn vẫn được đo (nếu là cổng) và được in/ghi là MIỄN.
3. Mỗi lời miễn neo một thứ định danh (SHA hay số Issue), liệt kê đúng bước, có lý do. Lời miễn hỏng thì không miễn gì.
4. Chỉ chủ kho đăng lời miễn; agent ghi hộ theo ADR-0067 chỉ khi chủ kho nói rõ bước và neo trong phiên.

## D1 — Hai dạng dòng miễn
Đọc từ comment readback của chủ kho qua `_dong_chu_kho` (tác giả phải là `CHU_KHO`, giữ nguyên).

**(a) Miễn cổng máy kiểm:**
```
mien_cong: <NEO40> <DS> — <lý do>
```
- `kiem-merge`: `<NEO40>` = head H (bằng `--head`); `<DS>` ⊆ `K0 K1 K2 K2b K3 K4 K5 K6 K7`.
- `kiem-dong-wp`: `<NEO40>` = `merge_commit` của biên bản M8; `<DS>` ⊆ `D1 D2 D2b D3 D4 D5`.
- `<DS>`: mã cách nhau dấu phẩy, không khoảng trắng, không trùng. `<NEO40>`: 40 hex chữ thường.
- Dòng neo SHA khác SHA của lượt kiểm ⇒ bỏ qua (dòng ấy dành cho lượt khác). Mã của cổng khác (vd `D2` khi chạy
  `kiem-merge`) ⇒ bỏ qua mã đó, không lỗi.

**(b) Miễn bước thủ tục (không cổng nào đo):**
```
mien_buoc: <NEO> <tên bước> — <lý do>
```
- `<NEO>`: SHA 40 hex hoặc `#<số Issue>`. `<tên bước>`: một từ không khoảng trắng; danh sách gợi ý ở ADR-0060 (vd
  `review_offline_M12`, `push_M5`, `windows_M3`, `connector`, `ghi_so_M8`, `don_rac_dot1`, `don_rac_dot2`, `nha_lease`,
  `bien_nhan_D10`); tên ngoài danh sách vẫn hợp lệ. Bước nào đã có cổng đo (vd CI master nằm trong D2 của
  `kiem-dong-wp`) thì phải miễn bằng dạng (a) với mã mốc của cổng ấy; dạng (b) không qua được cổng.
- Không cổng nào đọc dạng (b). Executor gặp dòng (b) neo đúng packet thì bỏ bước ấy và ghi vào M8 ở mục
  `mien_buoc` (neo, bước, lý do, URL comment).

**Fail-closed chung:** mọi dòng bắt đầu (sau khi bỏ khoảng trắng đầu) bằng `mien_cong:` mà không khớp đủ dạng (a), kể
cả dòng neo SHA khác, ⇒ TOÀN BỘ dòng `mien_cong:` trong comment vô hiệu, cổng in `THIẾU  MIỄN: dòng mien_cong sai cú
pháp`. Thiếu `— <lý do>` hoặc lý do rỗng là sai cú pháp. Dấu phân cách là `—` (U+2014); `-` là sai cú pháp.

## D2 — `kiem-merge` dùng dòng miễn
- Đọc và kiểm cú pháp dòng miễn TRƯỚC khi chạy mốc nào, ra tập `MIEN`. Mọi mốc vẫn chạy như hiện nay. Ghi kết quả THÔ
  từng mốc (đạt · đỏ · không đo được · không chạy) vào bảng riêng; áp `MIEN` ở bước cuối. Quyết định "chạy mốc phụ
  thuộc không" đọc bảng THÔ và `MIEN`, không đọc danh sách THIẾU đã lọc.
- Bảng phụ thuộc ĐỦ (đo trên `30eb1e4`), mốc sau không bao giờ đạt ngầm vì mốc trước đỏ; packet phải giữ bảng này
  khớp mã bằng một ca test liệt kê mọi chỗ một mốc đọc kết quả hay biến của mốc khác:
  - K1 → K4 (đường audit người, `--human-audit-comment`): K4 ném "K4 human cần K1 hợp lệ" khi K1 không đạt. K1 thô không
    đạt ⇒ K4 thô `không chạy`, vào THIẾU trừ khi `K4` ∈ `MIEN`.
  - K7 → K2b (lớp `che_do_dich`): K2b gọi lại `k7_run` và mã ghi "dòng miễn không thay được". Miễn K7 không kéo theo K2b;
    K2b đỏ vì lý do ấy thì vào THIẾU trừ khi `K2b` ∈ `MIEN`.
  - K1 → K6: K6 chỉ chạy khi K1 đọc được đặc tả. K1 thô không đạt ⇒ K6 thô `không chạy`, vào THIẾU
    (`K6 Windows: không chạy vì K1 không đạt`), trừ khi `K6` ∈ `MIEN`.
  - K2 → K2b: K2b chỉ chạy khi K2 thô đạt. K2 thô không đạt ⇒ K2b thô `không chạy`, vào THIẾU, trừ khi `K2b` ∈ `MIEN`.
  - K3 → K5: K5 chạy khi K3 thô đạt HOẶC `K3` ∈ `MIEN`. Miễn K3 là chấp nhận không có review connector, nên P3 connector
    là "không có"; K5 đo trên `--p3-offline`; cổng in `  MIỄN-HỆ-QUẢ  K5: P3 connector không có vì K3 miễn`.
- K0 miễn được. Vì K0 gồm phép kiểm PR head hiện hành bằng H, khi `K0` ∈ `MIEN` mà K0 thô không đạt, cổng in thêm
  `  CẢNH BÁO  K0 miễn: chưa xác minh GitHub sẽ merge đúng H` và dòng cuối ghi `(CÓ MIỄN K0)` riêng.
- Mốc đỏ/không đo được có trong `MIEN` ⇒ không vào THIẾU; in `  MIỄN  <mốc>: <lý do đo được> (chủ kho: <lý do miễn>)`.
  Mốc trong `MIEN` mà tự đạt ⇒ `  MIỄN-THỪA  <mốc>`.
- Không còn THIẾU và có MIỄN thực dùng ⇒ rc 0, dòng cuối `ĐỦ ĐIỀU KIỆN MERGE (CÓ MIỄN: <ds>) trên <H>`. Không MIỄN thực
  dùng ⇒ giữ đúng dòng hiện nay.
- Không có dòng `mien_cong:` hợp lệ cho H ⇒ hành vi và đầu ra giống hệt hiện nay (K6, K2b, K5 bỏ qua như cũ).
- Các dòng miễn riêng hiện có (`mien_p3:`, `windows:`, `full_mutant_audit:`) giữ nguyên.

## D3 — `kiem-dong-wp` dùng dòng miễn
- Thêm cờ `--chu-kho-comment` (readback JSON một comment, như `kiem-merge`).
- Cùng cơ chế bảng THÔ + `MIEN` + in `MIỄN`/`MIỄN-THỪA`. Phụ thuộc: D1 thô không đạt (trường M8 thiếu/sai kiểu) ⇒
  D2, D2b, D3, D4, D5 thô `không chạy`, vào THIẾU từng mốc trừ khi mốc ấy ∈ `MIEN`. Miễn D1 không kéo theo mốc khác.
- D2 có thể miễn: miễn D2 nghĩa là chủ kho chấp nhận đóng WP khi `landed`, bốn mốc §10.2.2, nghiệm thu hay CI master
  chưa đạt; cổng in `MIỄN  D2` kèm lý do đo được.
- Không còn THIẾU, có MIỄN ⇒ rc 0, dòng cuối `ĐÓNG ĐƯỢC WP <packet> (CÓ MIỄN: <ds>) — merge <M>`.
- Không có dòng hợp lệ ⇒ hành vi và đầu ra giống hệt hiện nay.

## D4 — Tài liệu
- ADR-0060: mục mới "Quyền miễn của chủ kho" (nguyên tắc 1–4, hai dạng dòng, danh sách tên bước gợi ý); M6, M8, M11 và
  bảng Tham số trỏ về mục ấy. Câu "Bốn mốc §10.2.2 không nới…" ở "Những gì KHÔNG đổi" sửa thành: không nới, trừ lời
  miễn của chủ kho theo mục mới; miễn không viết lại kết quả thành `passed`. M8 thêm trường tuỳ chọn `mien_cong` và
  `mien_buoc` (danh sách: neo, mã/bước, lý do, URL).
- PROTOCOL: `INV-15` thêm vế "trừ lời miễn D2 của chủ kho theo ADR-0060". Ở §10.2.3 sửa ba câu đang cấm miễn check
  `failed` (đo trên `30eb1e4`: dòng 1159 "Không áp cho check `failed`."; dòng 1203 "Protocol này không tạo ngoại lệ cho
  check `failed`."; dòng 1210 "… khi còn check `failed`. Mở đường chấp nhận check `failed` cần ADR sửa ADR-0060 M6 và
  packet đổi cổng") thành: check `failed` vẫn chặn, trừ dòng `mien_cong:` của chủ kho theo mục "Quyền miễn của chủ
  kho" của ADR-0060 — chính là ADR và packet đổi cổng mà dòng 1210 đòi. Không chép luật sang PROTOCOL.
- `.claude/skills/land-packets/SKILL.md`: một dòng cú pháp gọi cho cả hai cổng.

## write_set
- `.claude/dev/packet_loop.py`
- `.claude/dev/packet_loop_test.py`
- `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`
- `docs/PROTOCOL_DA_PHIEN.md`
- `.claude/skills/land-packets/SKILL.md`

## nang_tran
- `ai_nang`: chủ kho (duyệt cùng băm đặc tả này).
- `can_cu`: ADR-0053; phạm vi r4 phủ hai cổng và tài liệu nên vượt trần sensitive.
- `tran_cu`: ≤ 6 tệp, ≤ 450 dòng thêm.
- `tran_moi`: ≤ 6 tệp, ≤ 700 dòng thêm. Ước lượng: mã ~110, test ~420, tài liệu ~70.

## Tiêu chí nghiệm thu (mỗi ca có đột biến giết đúng lý do)
1. Không có dòng miễn ⇒ đầu ra và mã thoát của cả hai cổng giống hệt bản trước trên cùng đầu vào (ba bộ đầu vào mỗi cổng).
2. `kiem-merge`: với mỗi mốc X trong `K0 K1 K2 K2b K3 K4 K5 K6 K7`, X đỏ, mốc khác đạt, dòng miễn liệt kê `bao_dong(X)`
   ⇒ rc 0, dòng cuối có `CÓ MIỄN: …X…`, stderr có `MIỄN  X`. `bao_dong(X)` là X cộng mọi mốc phụ thuộc vào X mà X đỏ
   làm `không chạy` hoặc đỏ theo bảng phụ thuộc ở D2: `bao_dong(K1)` = K1,K4,K6; `bao_dong(K2)` = K2,K2b;
   `bao_dong(K7)` = K7,K2b; còn lại `bao_dong(X)` = X (K3 không cần kèm K5 vì K5 vẫn chạy khi K3 miễn). Mốc trong
   `bao_dong` mà tự đạt thì in `MIỄN-THỪA`, không đổi rc. Riêng K0 thêm `CẢNH BÁO  K0 miễn`.
3. `kiem-dong-wp`: như (2) cho mỗi mốc `D1 D2 D2b D3 D4 D5`, với `bao_dong(D1)` = D1,D2,D2b,D3,D4,D5; còn lại X.
4. Sai SHA, sai tác giả, thiếu lý do, mã lạ, mã trùng, dùng `-` thay `—` ⇒ không miễn gì; lỗi cú pháp in `MIỄN: dòng
   mien_cong sai cú pháp` kể cả khi comment có dòng hợp lệ khác.
5. Miễn A, B đỏ hoặc `không chạy` mà không liệt kê ⇒ THIẾU B (đây là phía ngược của tiêu chí 2–3). Bắt buộc ca cho mọi cặp phụ thuộc: (K1,K6), (K2,K2b), (K3,K5 có P3 offline mở),
   (D1,D2), (D1,D2b), (D1,D3), (D1,D4), (D1,D5); và ca ngược liệt kê cả hai ⇒ rc 0.
6. K3 miễn, không P3 offline ⇒ K5 đạt, có `MIỄN-HỆ-QUẢ  K5`. K3 đỏ không miễn ⇒ K5 không chạy như hiện nay.
7. Mốc miễn mà tự đạt ⇒ `MIỄN-THỪA`, dòng cuối không có `CÓ MIỄN`.
8. Mã `D2` trong dòng khi chạy `kiem-merge` (và `K2` khi chạy `kiem-dong-wp`) ⇒ bỏ qua mã ấy, không lỗi, không miễn.
9. `packet_loop_test.py` xanh N/N; `doctrine-scan`, `adr-song`, `doc-claims-check --strict` sạch; selftest `tl.py` N/N;
   ruff F delta 0.

## Windows (ADR-0060 M3) và M9
Diff chạm `.claude/dev/**` ⇒ M3 `required`, M9 `full_mutant_audit` bắt buộc. Chủ kho có thể miễn cả hai.

## Câu hỏi cho chủ kho (mặc định đã chọn, chốt khi duyệt băm)
1. K0 miễn được, có cảnh báo riêng (r3 cấm; r4 cho theo lời "miễn tất cả"). Giữ?
2. Dạng (b) `mien_buoc:` không cổng nào đọc, chỉ là luật thủ tục ghi vào M8. Đủ chưa, hay muốn một cổng kiểm M8 có ghi
   đủ lời miễn? Mặc định: đủ.
3. Nâng trần lên 700 dòng thay vì tách hai packet. Mặc định: nâng trần (nhanh hơn).

## Lịch sử review
- r1, lượt 1 (run `cd6a8d92`): changes_requested, 4 P1, 3 P2; r2 vá cả bảy.
- r2, lượt 2 (run `088b018d`): 5 ĐÃ VÁ THẬT, 2 VÁ HỜ; r3 bác `lo-hong-mien-k1-k6` (trích câu không có trong r2) và
  `mau-thuan-inv15-k2` về cơ chế, vá phần còn lại.
- r3, lượt 3 (run `0cbc174c`): bốn finding cũ ĐÃ VÁ THẬT; một P2 mới `sai-hanh-vi-k6-khi-thieu-spec` trích câu
  "K6 KHÔNG ĐO ĐƯỢC (do TypeError)" không có trong r3 (`grep -c TypeError` = 0) ⇒ BÁC.
- r4: chủ kho nới phạm vi. Thay đổi so với r3: K0 miễn được (có cảnh báo); thêm `kiem-dong-wp` (D3); thêm dạng (b)
  `mien_buoc:`; sửa `INV-15`; nâng trần. Lớp `lo-hong-mien-k0-sai-sha` của lượt 1 được mở lại có chủ đích theo lời chủ
  kho; giảm thiểu bằng dòng cảnh báo.

- r4, lượt 4 (run `2d049c74`): changes_requested. Finding lượt 3 xác nhận đã bác hợp lý. r5 xử lý:
  - `mau-thuan-ac2-ac3-voi-ac5` (P1): đúng; tiêu chí 2–3 nay dùng `bao_dong(X)`.
  - `mau-thuan-protocol-10-2-3-check-failed` (P1): đúng (đo được ba dòng 1159, 1203, 1210); D4 sửa cả ba.
  - `lo-hong-kiem-dong-wp-thieu-chu-kho-comment` (P2): BÁC; r4 D3 dòng đầu đã ghi "Thêm cờ `--chu-kho-comment`".
  - `lo-hong-mien-ci-master-d2` (P2): đúng; bỏ `ci_master` khỏi gợi ý dạng (b), ghi rõ bước có cổng phải miễn bằng (a).

- r5, lượt 5 (run `4c7df096`): 4 finding lượt 4 ĐÃ VÁ THẬT (kể cả xác nhận việc bác `lo-hong-kiem-dong-wp-thieu-chu-kho-comment`).
  r6 xử lý:
  - `lo-hong-k7-k2b-k7-run` (P1): đúng (dòng 3966 gọi `k7_run`); thêm K7 → K2b và `bao_dong(K7)`.
  - `lo-hong-k1-k4-human-audit` (P2): đúng (dòng 3880); thêm K1 → K4 và K4 vào `bao_dong(K1)`.
  - `sai-hanh-vi-k6-khong-chay` (P2): BÁC. K6 chỉ được gọi trong `if spec is not None:` (dòng 3949), nên K1 hỏng ⇒ K6
    không được gọi, không có `TypeError`; dòng 3447 reviewer dẫn nằm trong `_phan_loai_windows`, không tới được khi
    `spec` là `None`.
  - Lớp chung "phụ thuộc giữa mốc" xuất hiện ở lượt 1, 4, 5: theo ADR-0068 Q1 mục 7 đã xét lại cách làm — đổi từ liệt
    kê cặp sang bảng phụ thuộc đủ kèm ca test buộc bảng khớp mã.

## Ngoài phạm vi
- Sửa connector Codex, hạn mức, cách gọi connector.
- Nợ `wp1174` trên Windows; mâu thuẫn D3↔D5(4) của ADR-0070.
- Branch protection và check bắt buộc trên GitHub.
