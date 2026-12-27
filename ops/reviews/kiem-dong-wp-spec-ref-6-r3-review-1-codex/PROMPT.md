# Review mã offline — packet `kiem-dong-wp-spec-ref-6` revision 3, lượt mã 1

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

## Đối tượng
- Kho ducthangho/tra-luat. Bản làm việc `./clone` (thư mục hiện tại là thư mục cha của nó), detached tại
  **H = `49300f36a886db1bcf9fb63d1fcc3dde2ca51c62`**. Kiểm `git -C clone rev-parse HEAD` bằng H trước khi làm gì; lệch thì dừng.
- Nền thực dùng: `origin/master` = `00e522e5defaf43051eb945a68da48f20251bb0f`. `continuation_base` của đặc tả là
  `2278d5f22ea790f456366485956441d1ad76b5ce`; hai tệp write set và `ops/kiem_dong_wp_gate.py` trùng blob ở hai commit ấy
  (`git -C clone diff --stat 2278d5f 00e522e -- .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py ops/kiem_dong_wp_gate.py` rỗng).
  Diff cần review: `git -C clone diff 00e522e..H` (hai tệp `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`).
  Lịch sử: ba commit đầu là cherry-pick của bundle H3 (`1c43b0b`, có trong clone ở `refs/h3/agent`), commit cuối (H) là phần sửa
  theo đặc tả này. Đối chiếu Q6(b): patch-id `git -C clone diff 5ffa0ac 1c43b0b -- .claude/dev | git patch-id --stable` bằng
  patch-id của `git -C clone diff 00e522e H~1 -- .claude/dev`.
- Đặc tả đóng băng `./spec.md` (bản sao của `ops/specs/kiem-dong-wp-spec-ref-6-r3.md` tại commit `d3f97cc`), sha256
  `ab4d50460633a1de93dfbc398672d642ff1315089d5c761f281622ca42e4b039`. Kiểm `sha256sum spec.md` trước. Đặc tả là nguồn sự thật
  cho Q1–Q8, N1–N7 và các bảng N1, N2, I, G, HT, DB của mục 5.
- Verdict lượt mã 3 của packet `-4` (nguồn ID và ô của bảng DB): `./luot3-cua-4/VERDICT.md`.
- Review Class `sensitive`. Write set chỉ hai tệp trên. Bộ thu tham chiếu `clone/ops/kiem_dong_wp_gate.py` không đổi.

## Quy tắc chấm (Q7 của đặc tả, đọc nguyên văn ở `spec.md`)
Bảng ca hữu hạn N1, N2, I, G, HT và DB của mục 5 là tiêu chí nghiệm thu duy nhất về độ phủ. Bạn chấm theo đúng bảng ấy, cộng lỗi
hành vi sai thật có phản chứng. Mở finding (P0–P3) chỉ khi có một trong năm loại của Q7: (1) hàng của bảng N1/N2/I/G/HT không có ca
khoá hay ca khoá không đòi đúng kết quả mong đợi; (2) hàng DB không đạt kết quả bắt buộc của N3 theo loại (147 hàng hành vi `GIET`;
Y15–Y17 `TIN_DUNG_GIA` và X08 `GIET`; C01–C05 không chấm), hay một đối chứng HT-D không làm `sr1985_cham_ha_tang` đỏ như ghi;
(3) vi phạm thực chứng: đầu vào hay phép đo chạy được trên H cho thấy mã trái Q1–Q6, Q8, N1–N7, hay protocol/ADR đang hiệu lực
(lỗi hành vi sai thật, có phản chứng); (4) lời khai trong handoff dưới đây không khớp phép đo lại; (5) sai write set hay vượt trần
kích thước. **Độ phủ ngoài bảng không phải finding**: ghi ở mục riêng "Quan sát ngoài phạm vi chấm", không mức, không vào bảng lớp,
không chặn approve.

## Handoff của executor (lời khai, bạn đo lại)
- Dựng lại từ bundle H3 (Q6): `git bundle verify` rc 0, ba commit 5ffa0ac..1c43b0b cherry-pick sạch lên 00e522e
  (3f5f8ec, 12b0792, 4a0d628); patch-id `3932cd8b0fe79d22126d018e5418bfad6869eb4f` ở cả hai phía. Mọi thay đổi sau cherry-pick
  nằm trong commit H và chiếu vào Q5 (hằng `_RE_SPEC_REF` hai nhóm, `blob(m[2])`, neo lại bốn mốc `r1187_*`), Q8 (`ChotSr1985`,
  `_sr_nem`, nhánh `sr1985_` gộp vào dòng `cong_b4_` của `chay_suite`, mọi assertion `sr1985_*` thành `ChotSr1985` mang tên ca,
  `_sr_pl_do` ghi ngoại lệ của `_kiem_spec_ref` thành `ChotSr1985(ca, "<hàng>: _kiem_spec_ref ném <Loại>")`), bảng N2 (+4 hàng,
  fixture thêm `ops/specs/rong.md` 0 byte), I (+3), N1 (+7; `_sr_n1` nhận hậu tố, trả `(tên, hàm)`), G (rc ngoài {0,12} hay không
  phải int ⇒ `CliSapDo` trước phép so), HT (ca `sr1985_cham_ha_tang`, mười một hàng). 76 hàng N2, 12 hàng tiêm, 18 ca CLI, 1 ca G
  của H3 còn đủ, cùng kết quả mong đợi.
- Kích thước: `git diff --numstat 00e522e..H` = +44/−2 `packet_loop.py`, +374/−6 `packet_loop_test.py`, tổng +418 (trần 450).
- N7: `grep -cF` = 1; AST: `_spec_merge` và `_kiem_spec_ref` mỗi hàm một tham chiếu `_RE_SPEC_REF`; literal `refs/heads/` duy nhất
  còn trong lời gọi `re.*` là `refs/heads/[A-Za-z0-9._/-]+@[0-9a-f]{40}` (luật khác, của wp1174). Đột biến chép lại literal vào
  `_kiem_spec_ref` ⇒ `moc_dot_bien_phai_khop_DUNG_MOT_CHO` đỏ. Bốn mốc Q5 ⇒ `r1187_spec_missing_object`, `r1187_ref_short`,
  `r1187_ref_upper`, `r1187_ref_tag` đều `GIET`.
- N4: đa tập ruff F của H bằng của 00e522e (16 thông báo), delta 0.
- HT-D1…HT-D4 (executor đo): HT đỏ bằng `ChotSr1985` của chính nó, hàng nêu: D1 ⇒ ht_assert_thuong, ht_chot_ca_khac (kèm
  ht_g_unicode, ht_mkdtemp); D2 ⇒ ht_chot_ca_khac; D3 ⇒ ht_chot_tu_sap; D4 ⇒ ht_g_os, ht_g_cpe (ID N2).
- Thử nhanh một phần DB (executor, không thay nghĩa vụ của bạn): Y01, Y02, Y03, Y08 ⇒ N2 GIET; Y05, Y06 ⇒ I GIET; Y09–Y12 ⇒ CLI
  hàng mới GIET; X08 ⇒ G GIET; A01, Y20 ⇒ N2 GIET qua đường ngoại lệ có tên hàng; Y15, Y16, Y17 ⇒ G `TIN_DUNG_GIA`.
- N6 (đủ suite, 16 mảnh `packet_loop_test_manh.py --manh i/16` + hai ca CA_DAI, hai vế một lệnh, mỗi mảnh một clone, 11:20–12:09Z):
  nền 00e522e 2047 ID, đỏ {legacy_state_khong_co_lease_bi_chan, r1187_actual_milestone, wp1174_durability_legacy_tombstone,
  wp1342_additive_byte_preserved}; H 2076 ID (= nền + 29 ca `sr1985_*`), đỏ {wp1174_durability_legacy_tombstone,
  wp1342_additive_byte_preserved}; CA_DAI 2/2 đạt ở cả hai vế. Các ca đỏ phụ thuộc rig (clone thiếu ref/lịch sử). Trên Linux
  `main()` loại `wp1174_windows_claim_rejected`. Tóm tắt có ở nhánh `ops/kiem-dong-wp-spec-ref-6-r3-review` (77b64b8).

## Việc phải làm
1. Đối chiếu mã với Q1–Q6 và Q8: `_RE_SPEC_REF` (Q5, hằng hai nhóm; `_spec_merge` chỉ đổi dòng regex và `blob(m[2])`); lớp
   `ChotSr1985` và nhánh `sr1985_` trong `chay_suite` (Q8, gộp vào dòng nhánh `cong_b4_` có sẵn để không dịch số dòng của ruff);
   vị trí và độc lập của lời gọi D4 (Q2). N7: `grep -cF 'refs/heads/[^\s@:\\]+' clone/.claude/dev/packet_loop.py` và phép AST.
2. Mỗi hàng của các bảng N1 (25), N2 (80), I (15), G (2), HT (11) có ca khoá và ca đòi đúng kết quả mong đợi. Chạy các ca:
   ```
   cd clone && PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
   import sys, tempfile; from pathlib import Path
   sys.path.insert(0, ".claude/dev"); import packet_loop_test as T
   k = T.chay_suite(T.CANONICAL, Path(tempfile.mkdtemp()), {n for n, _ in T.CASES if n.startswith("sr1985")})
   [print(n, T._phan_loai_giet(v), "" if v is None else v) for n, v in k.items()]
   PY
   ```
   Tự chạy lại thêm (N6) nhóm `sr1985_*`, `moc_dot_bien_phai_khop_DUNG_MOT_CHO`, `moc_kiem_TU_NO_co_rang`, mọi ca `r1187_*`
   trên H và trên `00e522e` (dựng hai vế trong cùng một lệnh, cùng rig). `r1187_actual_milestone` phụ thuộc ref của kho; chỉ coi là
   đỏ sẵn khi đỏ ở cả hai vế cùng rig.
3. **N3 nghĩa vụ 1 (bắt buộc, phần chính):** chạy đủ 150 hàng (147 hành vi + Y15–Y17) của bảng DB trên H, mỗi biến thể trên một bản
   sao riêng, tắt ghi bytecode, áp vào chỗ cùng nghĩa trên H (đột biến sửa regex `spec_ref` thì áp lên hằng `_RE_SPEC_REF`). Cách
   dựng bản sao để bộ thu nạp được: tạo thư mục tạm `R2`, symlink mọi mục cấp đỉnh của `clone` trừ `.claude` vào `R2`, chép
   `clone/.claude/dev` thành `R2/.claude/dev`, sửa bản sao, rồi nạp module từ `R2/.claude/dev` và gọi `chay_suite` với script
   `R2/.claude/dev/packet_loop.py` (vì `ROOT = HERE.parents[1]` và N2 nạp `ROOT/ops/kiem_dong_wp_gate.py`). Phân loại bằng
   `T._phan_loai_giet`. Luật giết chỉ ở N3: ca ở cột cuối ra `GIET` theo Q8, và với N2/I chi tiết của `ChotSr1985` nêu tên ít nhất
   một hàng của bảng ấy có kết quả lệch. Ghi bảng: ID · kết quả · ca và hàng giết. Kèm bốn đối chứng HT-D1…HT-D4 và bốn mốc Q5
   (`replace(mốc, thay, 1)` từ chính `MUTANTS` của H). Bạn được chạy thêm đột biến ngoài bảng; kết quả của chúng theo Q7.
   Lưu ý an toàn nội dung: mọi đầu vào đường dẫn bất thường đã có sẵn trong `_SR_BANG`; đừng tự soạn chuỗi dựng đường dẫn thoát
   cây thư mục. Hướng nào cần đầu vào kiểu ấy thì mô tả bằng lời trong VERDICT.
4. N4: `RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json` trên hai tệp, đa tập `(code, filename, message)`
   của H so với `00e522e`. Dùng `python3 -m ruff`, không dùng `ruff` trần.
5. Trần kích thước: `git -C clone diff --numstat 00e522e..H` ≤ 450 dòng thêm (ADR-0053, mục 3 đặc tả).
6. M3/N5: chỉ phân loại theo đúng thứ tự M3 của `clone/docs/adr/0060-*.md`; lượt Windows chạy riêng sau review.

## Đầu ra
- `./out/VERDICT.md` ghi TĂNG DẦN (ghi từng mục ngay khi xong): kết luận, findings (id, class_slug, mức, loại Q7, mô tả, bằng chứng
  tự đo, cách vá đề xuất), bảng lớp, bảng N3 đủ 150 hàng + HT-D + Q5, kết quả N1/N2/I/G/HT/N4/N6/N7, phân loại M3, mục
  "Quan sát ngoài phạm vi chấm".
- Bản ghi `verdict_lop.v1` (JSON) vào đường dẫn tệp kết quả nêu trong lệnh gọi, với `schema`="verdict_lop.v1",
  `packet_id`="kiem-dong-wp-spec-ref-6", `loai`="ma", `luot`=1, `doi_tuong`=H (40 hex), `luc`=UTC `YYYY-MM-DDTHH:MM:SSZ`,
  `reviewer`={"provider":"openai_codex","model_family":"openai"}, `nguon`="out/VERDICT.md", `ket_luan` ∈
  approve/changes_requested/blocked, `findings`=[{id, class_slug, muc}], `bang_lop`=[{class_slug, finding_ids, trang_thai "mo"/"dong",
  muc_cao_nhat_con_mo}], `doi_chieu`=[] (lượt 1). Tự kiểm `python3 clone/.claude/dev/packet_loop.py kiem-verdict <tệp kết quả>`
  trước khi kết thúc (rc phải 0).
- Không sửa tệp nào trong `clone`, không push, không gọi mạng ngoài những gì test tự làm.
