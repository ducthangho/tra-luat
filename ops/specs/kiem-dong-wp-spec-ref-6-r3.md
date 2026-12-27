tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-SPEC-REF-6
packet_id: kiem-dong-wp-spec-ref-6
revision: 3
packet_issue: 1985
review_class: sensitive
continuation_base: 2278d5f22ea790f456366485956441d1ad76b5ce
windows: required
trang_thai: nhap
---

# kiem-dong-wp-spec-ref-6 r3 — `kiem-dong-wp` kiểm `spec_ref` như bộ thu, nghiệm thu bằng bảng ca hữu hạn

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1985. Chủ kho mở packet ngày 26-12-2026 trong phiên
`session_015Gtxrcf3umP9p6Gtbm8ooN` ("Đồng ý, mở packet theo đề xuất"). Chủ kho chọn hướng của packet này ngày 27-12-2026:
chốt N1/N2 thành bảng ca hữu hạn, dùng chung một hằng regex, cho dựng lại từ bundle H3.

**Kế nhiệm lần năm.** `kiem-dong-wp-spec-ref-5` dừng cứng ở review đặc tả lượt 3 trên r3 (`2236ee16e3ec6a00b3275263550131f1d7cc08d8`,
sha256 `027e8532774b790e16249d389683a01bf3f94948b683da11a7e6bc6f13703ecd`): lớp `acceptance-observation` tới lần tính thứ năm
(`ADR-0069` Q4 mục 3). Verdict `ops/reviews/kiem-dong-wp-spec-ref-5-spec-review-3-codex/VERDICT.md` ở commit `17863977` (nhánh
`ops/kiem-dong-wp-spec-ref-5-spec-r1`). Chủ kho duyệt tách (issuecomment-8114478130, *"Đồng ý, tách sang spec-ref-6 và review tới
approve"*); mục sổ tách issuecomment-8114483574. Packet này chép nguyên r3 của `-5` và chỉ vá F09, F13 của lượt 3 cùng mục 5b.

**Thay đổi so với r2** (review đặc tả lượt 2, verdict `ops/reviews/kiem-dong-wp-spec-ref-6-spec-review-2-codex/VERDICT.md` ở
commit `0f15761`; mục sổ `xet_lai_cach_lam` issuecomment-8114772699). r3 là revision đặc tả cuối được phép (`ADR-0069` Q2).
- F02 (P2): script thôi mô phỏng luật thoát của Markdown. Trong khối bảng N1, N2, I, một dấu chéo ngược đứng ngay trước `|` là
  LỆCH, nên mọi `|` là dấu phân cột và cách tách ở mọi `|` là duy nhất (đặc tả không có ô nào cần `|` đã thoát ở ba bảng ấy).
  Ngoài khối bảng của cả bốn mục, mọi `|` (thoát hay không) là LỆCH. `--tu-kiem` có 38 bản làm méo (thêm bảy bản của lượt 2:
  một, hai, bốn dấu chéo ngược trước `|` ở N1, N2, I, và `|` đã thoát ở dòng ngoài khối N2, DB).

**Thay đổi so với r1** (review đặc tả lượt 1, verdict `ops/reviews/kiem-dong-wp-spec-ref-6-spec-review-1-codex/VERDICT.md` ở
commit `ff248c4`; mục sổ `xet_lai_cach_lam` issuecomment-8114636006).
- F01 (P2): script xác định **ranh giới khối bảng** trước khi xét dạng (khối từ dòng bảng đầu tiên của mục tới dòng trống đầu
  tiên); mọi dòng trong khối phải mở và đóng bằng `|` ở cột 0; mọi dòng khác của mục không được có dấu `|` chưa thoát. Hàng trùng
  không có dấu `|` mở đầu ở cuối cả bốn bảng N1, N2, I, DB nay LỆCH. `--tu-kiem` có 31 bản làm méo (thêm sáu bản của lượt 1).

**Thay đổi so với `-5` r3.**
- F09 (P2): script `ops/specs/kiem-dong-wp-spec-ref-6/doi_chieu_bang.py` tách bảng N1, N2, I **theo ô**: dòng tiêu đề phải bằng
  đúng danh sách ô khai, dòng vạch đúng số ô, mọi hàng đúng số ô (từ chối cột thừa), từng ô đúng dạng của cột, mã bước của mọi
  hàng (H3 hay mới) thuộc tập mã của mục 5, dòng bảng thụt lề hay bảng tách đôi là LỆCH. `--tu-kiem` có 25 bản làm méo, gồm 11 bản
  của lượt 3 (mã `BAD` ở ba hàng mới của I đỏ). Mục 5c.
- F13 (P3): bỏ câu khai sai rằng đột biến D12 sống dưới phép so theo tập (D12 còn đổi dòng tổng kết nên tập cũng khác). Thay bằng
  một đối chứng đã đo chỉ phân biệt được bằng thứ tự (mục N1).
- Mục 5b: kế thừa theo `ADR-0069` Q3 từ `-5`; bảng đếm của packet này bắt đầu lại.

**Lịch sử ở `-5`.**

**Kế nhiệm lần bốn.** `kiem-dong-wp-spec-ref-4` r2 dừng cứng sau review mã lượt 3 (báo cáo
https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8110796174 và đính chính ngay sau nó,
issuecomment-8110883985). Hai lớp kế thừa tới lần tính thứ năm, và hai chuyển tiếp liền dưới 50% (`ADR-0069` Q4 mục 3
và 4). Mã sản phẩm (`_kiem_spec_ref` và lời gọi trong D4) chưa lượt nào thấy sai hành vi so với Q1–Q4; mọi finding nằm ở
độ phủ và cách chấm của test. Gốc của vòng không hội tụ qua bốn packet: N1/N2 viết mở ("phủ mỗi bước", "mọi tập giá trị
nhận"), nên lượt review nào cũng tìm thêm được một phía ranh giới. Packet này đóng phạm vi chấm bằng bảng ca liệt kê trước
(mục 5) và quy tắc chấm (Q7).

**`-5` r3, thay đổi so với r2** (review đặc tả lượt 2, verdict `ops/reviews/kiem-dong-wp-spec-ref-5-spec-review-2-codex/VERDICT.md`
ở commit `9add08b`; mục sổ `xet_lai_cach_lam` issuecomment-8114238683).
- F09: script đối chiếu kiểm từng dòng bảng trước khi chuẩn hoá (dòng không phân tích được, tên hay ID trùng, dấu "(mới)" thực
  tế khác tập khai, hàng H3 mang dấu mới đều là LỆCH) và so DB cả dòng; 14 bản làm méo, gồm bảy bản xanh giả của lượt 2, nằm
  trong script (`--tu-kiem`), mục 5c.
- F10: "76 hàng không ghi (mới)", "12 hàng không ghi (mới)" thay cho "hàng đầu".
- F11: Q7.2 dẫn tới kết quả bắt buộc của N3 theo loại hàng (hành vi, đối chứng chấm, trung tính).
- F12: luật giết thành cơ chế máy (Q8, lớp `ChotSr1985`); HT có ba hàng mới đo cơ chế ấy và bốn đối chứng riêng làm HT đỏ.
- Quét lớp thêm (tự tìm): N1 so **danh sách** dòng theo thứ tự, đủ số lần, như H3; `-5` r2 ghi "tập dòng" (sửa lời khai ở `-6`, xem
  trên).

**`-5` r2, thay đổi so với r1** (review đặc tả lượt 1, verdict `ops/reviews/kiem-dong-wp-spec-ref-5-spec-review-1-codex/VERDICT.md`
ở commit `1d7ac61`; mục sổ `xet_lai_cach_lam` issuecomment-8113968949). Cách làm đổi: mọi bảng dựng và đối chiếu bằng script
đọc thẳng nguồn (mục 5c), luật giết chỉ viết ở N3, Q5 đo trên bản dựng thật, số đếm nền kèm lệnh.
- F01: hai hàng vắng khoá của N2 không so với bộ thu (ngoại lệ của Q1); chỉ so bộ ba của helper.
- F02: luật giết chỉ ở N3; cột cuối của DB là ca giết kèm hàng tái hiện, không phải điều kiện riêng. Ngoại lệ của chính
  `_kiem_spec_ref` được ghi thành assertion nêu tên hàng và loại ngoại lệ, tách khỏi lỗi hạ tầng.
- F03: bảng DB dựng lại bằng script, giữ cột dòng H3 và nguyên văn ô của verdict (kể cả escape).
- F04: Q5 liệt kê đủ bốn mốc `MUTANTS` phải neo lại khi dùng hằng hai nhóm, đã đo trên bản dựng.
- F05: Q7 viết lại; bảng hữu hạn chỉ giới hạn finding về độ phủ, mọi vi phạm thực chứng khác vẫn là finding.
- F06: 22 commit, kèm lệnh.
- F07: hàng `b5_hoa_thuong` ghi đủ hash của byte CRLF.
- F08: bỏ câu chờ chủ kho; đóng băng theo hàng *Duyệt băm đặc tả* của `ADR-0067` (mục 6b).

Nguồn đọc của packet trước, định danh bằng băm, tên nhánh chỉ để tìm:
- đặc tả `-4` r2: `ops/specs/kiem-dong-wp-spec-ref-4-r2.md`, commit `9d3414bf40fee978ebe259d5bef9970fba774b38`, sha256
  `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` (nhánh `ops/kiem-dong-wp-spec-ref-4-spec-r1`);
- verdict review mã lượt 3: `ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-3-codex/VERDICT.md`, blob
  `58e4d3289096ff31b55daf91e7bdbcde3350ee91`, sha256 `c23aeb203e72797666f3fb292bc0c31880f17dcd20bbabba37ec5304f1cf0a7a`, ở
  commit `39d2de0787deb2b6abe687671c589acd6750f1fc` (nhánh `ops/kiem-dong-wp-spec-ref-4-r2-review`). Mọi ID đột biến A·H·P·R·Q·B·O·D
  (lượt 1), X (lượt 2), Y và C (lượt 3) trong đặc tả này là ID của bảng N3 ở tệp ấy;
- bundle mã `ops/specs/kiem-dong-wp-spec-ref-4/ma-dung-cung-H3.bundle` ở cùng commit, chứa ref
  `refs/heads/agent/kiem-dong-wp-spec-ref-4-r2-g1-claude` → H3 `1c43b0b0223992cee2753667ef19204732d37815`, đòi tiền đề
  `5ffa0ac99a422550e68fe8f741a25913b918bb5d`.

## 1. Phép đo nền (đo 27-12-2026, 06:10–06:25Z, Linux, git 2.43.0, Python 3.13.18, ruff 0.17.8)

- `continuation_base` `2278d5f` là đầu `origin/master` lúc soạn. Nó có ba tệp `.claude/dev/packet_loop.py`
  (`5ac5cfd`), `.claude/dev/packet_loop_test.py` (`9865ca5`) và `ops/kiem_dong_wp_gate.py` (`38e8fe0`) trùng blob với
  `9bf300c` (merge PR #2021 của #1991); các commit `9bf300c..2278d5f` chỉ thêm tệp dưới `ops/`. `git rev-list --count 9bf300c..2278d5f`
  = 22. CI `gate` (push) của `2278d5f`: run 52067976720, `success` (đo 06:33Z). Đo lại 06:50Z: `origin/master` là
  `e287652`, 13 commit sau `2278d5f`, `git diff --stat 2278d5f e287652` trên ba tệp ấy rỗng; `continuation_base` giữ `2278d5f`.
  Đo lại lúc soạn `-6` (07:10Z): `origin/master` là `08d1752`, `git diff --stat 2278d5f 08d1752` trên ba tệp ấy vẫn rỗng.
- Bộ thu `ops/kiem_dong_wp_gate.py` `doc_dac_ta`/`doc_blob`: như mục 1 của đặc tả `-4` r2, không đổi từ `208b803` (blob
  `38e8fe0`).
- `cmd_kiem_dong_wp` của `continuation_base` **không** đọc `spec_ref`. Ca thật #1554 như đặc tả `-4` r2 mục 1.
- Regex `spec_ref` đã có một bản trong `packet_loop.py`, ở `_spec_merge` (dòng 3575 của `continuation_base`):
  `re.fullmatch(r"refs/heads/[^\s@:\\]+@([0-9a-f]{40})", ref)`. Ba đột biến `r1187_ref_abbreviated`, `r1187_ref_uppercase`,
  `r1187_ref_tags` của `packet_loop_test.py` neo vào chuỗi ấy.
- Bundle H3 cherry-pick sạch lên `9bf300c` (cùng blob write set với `2278d5f`): `git cherry-pick 5ffa0ac..H3` rc 0, ba commit,
  `git diff --numstat` +38/−0 `packet_loop.py`, +313/−0 `packet_loop_test.py`, tổng +351.
- Trên bản cherry-pick ấy: 21/21 ca `sr1985_*` đạt; ca có sẵn `moc_dot_bien_phai_khop_DUNG_MOT_CHO` **đỏ**
  (`r1187_ref_abbreviated` và `r1187_ref_uppercase`: mốc `@([0-9a-f]{40})", ref)` khớp 2 chỗ, đòi 1) vì `_kiem_spec_ref` chép
  lại regex. Trên `continuation_base` ca ấy đạt. Đây là màu "chưa làm" của N7.
- Ruff F (`RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json` trên hai tệp write set) ở
  `continuation_base`: rc 1, 16 thông báo (`packet_loop.py` 3 F841; `packet_loop_test.py` 8 F401, 2 F541, 3 F811). Bản
  cherry-pick H3: đa tập `(code, filename, message)` thêm 0, mất 0.

## 2. Quyết định

- **Q1–Q4** giữ nguyên văn mục 2 của đặc tả `-4` r2 (blob ở trên), các mục đã hội tụ qua hai lượt review đặc tả và ba lượt
  review mã: Q1 hàm `_kiem_spec_ref(root, ls) -> str | None` và năm bước theo đúng thứ tự của bộ thu; Q2 gọi trong khối
  `if not sai:` của D4, độc lập với phép kiểm lease D4 cũ, thêm dòng `THIẾU` mở đầu `D4 spec_ref:`; Q3 bộ thu không đổi; Q4
  không chuyển tiếp, không hồi tố. Mọi chỗ đặc tả này nói "Q1.n" là bước n của Q1 ấy.
- **Q5. Một hằng regex `spec_ref`.** `packet_loop.py` có đúng **một** literal regex chứa `refs/heads/[^\s@:\\]+`, ở một hằng
  mức module; hằng bắt hai nhóm (ref, OID) hay một nhóm (OID), do executor chọn. `_spec_merge` và `_kiem_spec_ref` cùng dùng
  hằng ấy; không hàm nào viết lại mẫu. Trong `_spec_merge` chỉ đổi dòng gọi regex và, khi chỉ số nhóm OID đổi, dòng
  `spec = blob(m[1])`; phần còn lại giữ nguyên văn và hành vi (mọi ca có sẵn giữ kết quả của `continuation_base`). Mốc
  `MUTANTS` phải neo lại, mỗi mốc khớp đúng một chỗ và giữ nguyên danh sách ca đích:
  - hằng hai nhóm: `r1187_ref_abbreviated` (→ `r1187_ref_short`), `r1187_ref_uppercase` (→ `r1187_ref_upper`),
    `r1187_ref_tags` (→ `r1187_ref_tag`), `r1187_fallback_metadata` (→ `r1187_spec_missing_object`);
  - hằng một nhóm: ba mốc `r1187_ref_*` ở trên; `r1187_fallback_metadata` giữ nguyên.
  Phép đo trên bản dựng hai nhóm (H3 cherry-pick lên `9bf300c`, thêm hằng `_RE_SPEC_REF`, `blob(m[2])`, neo lại bốn mốc;
  scratch, 06:40Z): `grep -cF` của N7 = 1; trong 245 ca (`sr1985_*`, `r1187_*`, `moc_dot_bien_phai_khop_DUNG_MOT_CHO`,
  `moc_kiem_TU_NO_co_rang`) 244 đạt, ca còn lại `r1187_actual_milestone` đỏ cả trên `9bf300c` trong cùng clone (tạo tác của
  rig, xanh ở kho đủ ref; delta 0); bốn đột biến, áp bằng `replace(mốc, thay, 1)`, làm ca đích của chúng `GIET`. Phương án một
  nhóm chưa đo; executor chọn nó thì đo lại đúng các vế trên.
- **Q6. Dựng lại từ bundle H3.** Executor được phép nhập bundle H3 (sau `git bundle verify`), cherry-pick ba commit
  `5ffa0ac..1c43b0b` lên `continuation_base`, rồi sửa tiếp theo đặc tả này. Nghĩa vụ đối chiếu, ghi trong handoff:
  (a) OID ba commit nhập được và `git bundle verify` rc 0; (b) `git diff` giữa bản cherry-pick và H3 giới hạn ở write set chỉ
  khác do nền (không có hunk nào ngoài phần master đã đổi); (c) mọi thay đổi sau cherry-pick chiếu được vào một hàng của mục 5
  hay một quyết định Q5–Q8; (d) mục 5 liệt kê tên hàng thật trong mã ứng viên, và mọi hàng của H3 (76 hàng N2, 12 hàng tiêm,
  18 ca CLI, 1 ca gọi D4) vẫn có mặt với cùng kết quả mong đợi, trừ khi mục 5 ghi đổi.
- **Q7. Phạm vi chấm của review mã.** Bảng ở mục 5 là phạm vi **đầy đủ** của nghiệm thu độ phủ test. Reviewer mở finding
  (P0–P3) khi có ít nhất một trong:
  1. một hàng của bảng N1, N2, I, G hay HT không có ca khoá, hoặc ca khoá không đòi đúng kết quả mong đợi của hàng (đo bằng chạy
     ca, hay bằng một đột biến của bảng DB sống hoặc chỉ có tín dụng giả);
  2. một hàng của bảng DB không đạt kết quả bắt buộc của N3 cho loại của nó (147 hàng hành vi: `GIET`; ba đối chứng chấm
     Y15–Y17: `TIN_DUNG_GIA`, kèm X08 vẫn `GIET`; năm hàng trung tính C01–C05: không chấm), hay một đối chứng HT-D của bảng HT
     không làm `sr1985_cham_ha_tang` đỏ như ghi;
  3. vi phạm thực chứng: một đầu vào hay phép đo chạy được trên SHA ứng viên cho thấy mã ứng viên trái một quyết định Q1–Q6 hay Q8
     (gồm hành vi `_spec_merge` mà Q5 đòi giữ), trái một tiêu chí N1–N7, hay trái protocol hoặc ADR đang hiệu lực;
  4. sai lệch bằng chứng: lời khai trong handoff, PR hay biên nhận không khớp phép đo lại;
  5. sai write set hay vượt trần kích thước.
  Thứ duy nhất bị loại là **độ phủ ngoài bảng**: đột biến, ranh giới hay đầu vào không có trong mục 5 mà mã ứng viên vẫn xử lý
  đúng Q1–Q6 và Q8 (không có phản chứng loại 3). Chúng không phải finding, không có mức, không vào bảng lớp; reviewer ghi chúng ở mục
  riêng "Quan sát ngoài phạm vi chấm" của verdict làm đầu vào cho packet sau, và chúng không chặn approve. Với mọi finding
  thuộc 1–5, luật chung giữ nguyên: quét lớp và bảng lớp (PROTOCOL §8.3, `ADR-0068`), mục đối chiếu lượt trước, và `ADR-0060`
  M1 (mỗi P3 mở phải đóng có bằng chứng hay được chủ kho miễn neo SHA trước merge). Giới hạn này là hướng chủ kho chọn cho
  packet này, không nới luật review chung.

- **Q8. Cơ chế chấm của ca `sr1985_*`.** `packet_loop_test.py` định nghĩa lớp `ChotSr1985(AssertionError)` (chỉ ở tệp test, mã
  sản phẩm không ném được), `args = (tên ca, chi tiết)`. Mọi assertion hành vi của một ca `sr1985_*` ném `ChotSr1985` mang đúng
  tên ca ấy. `chay_suite` có nhánh cho tiền tố `sr1985_`, cùng khuôn nhánh `cong_b4_` có sẵn (`ChotB4`): kết quả là chuỗi lỗi
  (`GIET`) khi và chỉ khi `type(ex) is ChotSr1985`, `ex.args[:1] == (tên ca,)` và `not _co_sap_do(ex)`; mọi kết cục lỗi khác của
  ca ấy là `_TinDungGia` (`TIN_DUNG_GIA`). Assertion ghi ngoại lệ của chính `_kiem_spec_ref` (mục 5) cũng là `ChotSr1985`. Không
  ca `sr1985_*` nào bọc lỗi của fixture, bộ nạp module hay bộ thu ở hàng dự kiến nhận vào `ChotSr1985`.

## 3. `write_set`

1. `.claude/dev/packet_loop.py`
2. `.claude/dev/packet_loop_test.py`

Trần theo `ADR-0053` (dòng khai ở đầu tệp): ≤ 6 tệp và ≤ 450 dòng thêm theo `git diff --numstat continuation_base..H`. Nền
đo được: bản cherry-pick H3 là +351. Bản thử Q5 trên bản dựng thêm +8 (tổng +359). Phần thêm dự kiến còn lại (4 hàng N2, 3 hàng
tiêm, 7 ca CLI, miền rc của ca gọi D4, ca HT mười một hàng, lớp `ChotSr1985` và nhánh `chay_suite` của Q8) ước +55 tới +90, tức
tổng +414 tới +449, sát trần. Executor gom hàng vào bảng tham số hoá có sẵn (`_SR_BANG`, bảng tiêm, `CASES`). Đo trước
review; nếu vượt 450 thì dừng **trước** review và xin khối `nang_tran` của `ADR-0053` (E2, quyền nâng trần thuộc chủ kho).

## 4. `ngoai_pham_vi`

`ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_mo_lai.py`, `.github/workflows/*`, mọi tệp lease, mọi ADR và `docs/`,
`kiem-merge` ngoài phần Q5 chạm vào `_spec_merge`. Không thêm các đột biến của bảng DB vào `MUTANTS` (bảng DB do reviewer chạy
theo N3; thêm vào `MUTANTS` sẽ vượt trần kích thước). Không sửa selftest `scripts/tl.py`.

## 5. `nghiem_thu`

Ký hiệu chung. KĐĐ là `KHÔNG ĐO ĐƯỢC`. Mỗi hàng ghi đầu vào, kết quả mong đợi và ca khoá. Kho tạm dựng bằng git thật như H3
(`_sr_kho_nho`, `_sr_n1_kho`). **Mã bước** (như `_SR_BANG` của H3) quy ra bộ ba (kết luận của `_kiem_spec_ref`, số lệnh
`_git_do`, số lần gọi `hashlib.sha256`):

| mã bước | kết luận | lệnh git | băm |
|---|---|---:|---:|
| `0` | `None` (vắng khoá `spec_ref`) | 0 | 0 |
| `1` | KĐĐ, lý do bước 1 | 0 | 0 |
| `2` | KĐĐ, lý do bước 2 | 0 | 0 |
| `3` | `spec_ref_sai` trước git | 0 | 0 |
| `3g` | `spec_ref_sai`, `check-ref-format` rc 1 | 1 | 0 |
| `3:<rc>` | KĐĐ, `check-ref-format` trả mã `<rc>` | 1 | 0 |
| `4` | `spec_hash_lech` ở required | 1 | 0 |
| `5t:<rc>` | KĐĐ, `cat-file -t` không ra commit (rc `<rc>`) | 2 | 0 |
| `5l:<rc>` | KĐĐ, `ls-tree` không ra đúng một tệp thường (rc `<rc>`) | 3 | 0 |
| `5b:<rc>` | KĐĐ, `cat-file blob` trả mã `<rc>` | 4 | 0 |
| `5h` | `spec_hash_lech` ở byte blob | 4 | 1 |
| `None` (nhận) | `None` | 4 | 1 |

Với hàng N2 **có khoá `spec_ref`**, kết luận của bộ thu `doc_dac_ta(root, ls, lease_oid, "", master)` trên cùng kho phải ánh xạ về cùng kết luận
như N2 của đặc tả `-4` r2: `Do(spec_ref_sai)`↔`spec_ref_sai`, `Do(spec_hash_lech)`↔`spec_hash_lech`, `KhongDoDuoc`↔KĐĐ,
byte↔`None`, ngoại lệ khác mà bộ thu không tự bắt ↔ KĐĐ; và chuỗi argv git của `_kiem_spec_ref` phải bằng chuỗi argv của bộ
thu (cách so như H3). Hai hàng vắng khoá (`vang_khoa`, `vang_khoa_co_req`) **không** so với bộ thu: đó là ngoại lệ cố ý của
Q1 (bộ thu dò nguồn khác và ở kho thử ném `KhongDoDuoc` sau 3 lệnh, như H3 đã bỏ qua); chúng chỉ đòi bộ ba của mã bước `0`.
Ngoại lệ do chính `_kiem_spec_ref` ném ra trên một hàng là vi phạm hợp đồng không ném của N2 (`-4` r2), nên ca ghi nó thành
assertion `ChotSr1985` (Q8) có tên hàng và loại ngoại lệ (chi tiết dạng `<hàng>: _kiem_spec_ref ném <Loại>`). Ngoại lệ của fixture, của bộ nạp module, hay
của bộ thu ở hàng dự kiến nhận là `CliSapDo` (hạ tầng), không phải assertion.

### N1 — bảng CLI (`cmd_kiem_dong_wp` trên kho tạm thật)

Mỗi hàng là một ca `sr1985_n1_<hậu tố>`. Ca đòi rc; `ĐÓNG ĐƯỢC WP` trên stdout khi và chỉ khi rc 0; `CHƯA ĐÓNG ĐƯỢC WP: thiếu …`
trên stderr khi rc 12; và **đúng danh sách** các dòng chứa `THIẾU`, `MIỄN`, `ĐÓNG ĐƯỢC` hay `D4` (mọi dòng của stderr rồi mọi dòng
của stdout, theo thứ tự xuất hiện, đủ số lần), gộp khoảng trắng, thay OID merge bằng `M`; cột "dòng mong đợi" là danh sách ấy
theo đúng thứ tự. Đối chứng đã đo (bản H3 cherry-pick, scratch, 07:12Z): đảo thứ tự hai lần thêm dòng D4 trong
`cmd_kiem_dong_wp` (dòng `spec_ref` trước dòng lease), dòng tổng kết giữ nguyên `CHƯA ĐÓNG ĐƯỢC WP: thiếu D4; D4` ⇒
`sr1985_n1_kep` đỏ (danh sách lệch thứ tự) trong khi tập dòng bằng nhau; `sr1985_n1_1554`, `sr1985_n1_chi_lease` vẫn đạt. rc
ngoài {0, 12}, ngoại lệ khi chạy CLI, hay lỗi dựng kho là `CliSapDo`. Ký hiệu dòng: `D4L` =
`THIẾU D4 lease: không khớp lease_cuoi/packet/generation hoặc lease_until chưa qua`; `D4S(x)` = `THIẾU D4 spec_ref: <lý do bước
x>`; `C4` = `CHƯA ĐÓNG ĐƯỢC WP: thiếu D4`; `C44` = `CHƯA ĐÓNG ĐƯỢC WP: thiếu D4; D4`; `OK` = `ĐÓNG ĐƯỢC WP P — merge M`.
"Lease đúng" là lease có `spec_hash`, `spec_path`, `spec_ref` hợp lệ trỏ OID ghim chứa đúng byte đặc tả, `lease_until` đã qua,
`lease_id`/`packet_id`/`generation` khớp biên bản. "1554" là chuỗi `spec_ref` thật của lease `wp1554-r5-g1-claude`.

| hậu tố | đầu vào (so với lease đúng) | rc | dòng mong đợi |
|---|---|---:|---|
| `khong_khoa` | bỏ cả ba khoá `spec_*` | 0 | `OK` |
| `dung` | lease đúng | 0 | `OK` |
| `head_khac` | lease đúng; HEAD kho tạm chứa byte khác ở `spec_path` | 0 | `OK` |
| `1554` | `spec_ref` = 1554 | 12 | `D4S(3)`, `C4` |
| `null` | `spec_ref: null` | 12 | `D4S(3)`, `C4` |
| `hash_vang` | bỏ `spec_hash` | 12 | `D4S(1)`, `C4` |
| `path_sai` | `spec_path: ../s.md` | 12 | `D4S(2)`, `C4` |
| `path_vang` (mới) | bỏ `spec_path` | 12 | `D4S(2)`, `C4` |
| `req_null` | `spec_sha256_required: null` | 12 | `D4S(4)`, `C4` |
| `req_khac` | `spec_sha256_required` = 64 chữ `b` | 12 | `D4S(4)`, `C4` |
| `kdd` | `spec_ref` trỏ OID `0`×40 | 12 | `D4S(5t:128)` với OID ấy, `C4` |
| `bam_lech` | `spec_path` trỏ tệp có byte khác | 12 | `D4S(5h)`, `C4` |
| `kep` | `spec_ref` = 1554; `lease_until` chưa qua | 12 | `D4L`, `D4S(3)`, `C44` |
| `chi_lease` | lease đúng; `lease_until` chưa qua | 12 | `D4L`, `C4` |
| `kep_lease_id` (mới) | `spec_ref` = 1554; `lease_id` khác `lease_cuoi` | 12 | `D4L`, `D4S(3)`, `C44` |
| `kep_packet_id` (mới) | `spec_ref` = 1554; `packet_id` khác biên bản | 12 | `D4L`, `D4S(3)`, `C44` |
| `kep_generation` (mới) | `spec_ref` = 1554; `generation: 2` khác biên bản | 12 | `D4L`, `D4S(3)`, `C44` |
| `chi_lease_id` (mới) | lease đúng; `lease_id` khác `lease_cuoi` | 12 | `D4L`, `C4` |
| `chi_packet_id` (mới) | lease đúng; `packet_id` khác biên bản | 12 | `D4L`, `C4` |
| `chi_generation` (mới) | lease đúng; `generation: 2` khác biên bản | 12 | `D4L`, `C4` |
| `d1_sai` | `spec_ref` = 1554; biên bản thiếu `revision` | 12 | `THIẾU D1 trường M8: thiếu hoặc sai kiểu ['revision']`, `CHƯA ĐÓNG ĐƯỢC WP: thiếu D1` |
| `d2_sai` | `spec_ref` = 1554; biên bản `landed: false` | 12 | dòng `THIẾU D2 …` của H3, `D4S(3)`, `CHƯA ĐÓNG ĐƯỢC WP: thiếu D2; D4` |
| `mien_kep` | như `kep`, comment `mien_cong: M D4 — chu kho mien` của `ducthangho` | 0 | hai dòng `MIỄN D4 …` (lease, spec_ref), `ĐÓNG ĐƯỢC WP P (CÓ MIỄN: D4) — merge M` |
| `mien_sai_neo` | như `mien_kep`, comment neo OID `0`×40 | 12 | `D4L`, `D4S(3)`, `C44` |
| `mien_sai_tac_gia` | như `mien_kep`, comment của tác giả khác | 12 | `D4L`, `D4S(3)`, `C44` |

Nguyên văn dòng của 18 hàng không ghi "(mới)" là nguyên văn của H3 (`CASES` cuối `packet_loop_test.py` ở `1c43b0b`); bảy hàng
mới theo cùng khuôn. Ở mọi hàng, không có dòng `THIẾU` của mốc nào khác D4 (trừ `d1_sai`, `d2_sai` như ghi). Đã đo trên
`continuation_base`: `_d5_don_rac` chỉ đọc `packet_issue` của lease, D2b không đọc lease, nên đổi `lease_id`, `packet_id`,
`generation` chỉ chạm D4.

### N2 — bảng ma trận `sr1985_n2_dong_nhat_bo_thu` (gọi trực tiếp `_kiem_spec_ref` và bộ thu)

Lease mặc định của hàng: `spec_hash` = sha256 của `# đặc tả\n`, `spec_path: ops/specs/s.md`, `spec_ref:
refs/heads/ops/spec@<C>` (C là commit fixture). Cột "đầu vào" ghi phần đổi; `vắng` là bỏ khoá; `<C>`, `<T>`, `<B>`, `<TAG>` là
OID commit, tree, blob, tag của fixture; `C[:39]` là 39 ký tự đầu. Mỗi hàng đòi bộ ba của mã bước và kết luận bộ thu theo ánh
xạ ở đầu mục 5. 76 hàng không ghi "(mới)" là `_SR_BANG` của H3, giữ nguyên tên, đầu vào và mã bước; thứ tự hàng trong bảng
không có nghĩa.

| hàng | đầu vào | mã bước |
|---|---|---|
| `vang_khoa` | `spec_ref` vắng | `0` |
| `vang_khoa_co_req` | `spec_ref` vắng, `spec_sha256_required` = 64 chữ `b` | `0` |
| `nhan` | — | nhận |
| `nhan_req_bang` | `spec_sha256_required` = bản sao (khác đối tượng) của `spec_hash` | nhận |
| `nhan_100755` | `spec_path: x/exec.md` (mode 100755) | nhận |
| `nhan_ref_dai` | nhánh `refs/heads/a/b-c_d.e` | nhận |
| `nhan_ref_dau` | nhánh `refs/heads/đúng` | nhận |
| `nhan_ref_hoa` | nhánh `refs/heads/Test.LOCK` | nhận |
| `nhan_hoa_crlf` | `spec_path: ops/specs/Case.md` (byte `# A\r\nb\r\n`), hash của byte ấy | nhận |
| `nhan_rong` (mới) | `spec_path` trỏ một tệp 0 byte mode 100644 trong fixture, `spec_hash` = sha256 của byte rỗng | nhận |
| `b1_hoa` · `b1_xuong_dong` · `b1_63` · `b1_65` · `b1_g` · `b1_khoang_dau` · `b1_khoang_cuoi` · `b1_so` · `b1_vang` | `spec_hash`: chữ hoa · thêm `\n` · 63 ký tự · thêm `0` · ký tự cuối `g` · thêm cách đầu · thêm cách cuối · số `1` · vắng | `1` |
| `b1_ff10` (mới) | `spec_hash` = 63 ký tự đầu của hash đúng + `\uff10` (chữ số 0 toàn chiều rộng), dài 64 | `1` |
| `o12` | `spec_hash: 1`, `spec_path: ../s.md` | `1` |
| `b2_cham_cham` · `b2_cham` · `b2_rong` · `b2_khoang` · `b2_khoang_dau` · `b2_cheo` | `spec_path`: `../s.md` · `ops/./s.md` · `ops//s.md` · thêm cách cuối · thêm cách đầu · `ops\specs\s.md` | `2` |
| `b2_00` · `b2_c0` · `b2_1f` · `b2_7f` · `b2_c1` · `b2_9f` · `b2_so` · `b2_vang` | `spec_path` chứa `\x00` · `\x01` · `\x1f` · `\x7f` · `\x85` · `\x9f` · số `5` · vắng | `2` |
| `o23` | `spec_path: ../s.md`, `spec_ref: null` | `2` |
| `b5_cach` · `b5_a0` · `b5_ba_cham` · `b5_cham_dau` | `spec_path`: `ops/specs/a b.md` · chứa `\xa0` · `ops/.../s.md` · `ops/.s.md` (qua bước 2, vắng ở commit) | `5l:0` |
| `b3_null` · `b3_so` · `b3_1554` | `spec_ref`: `null` · `1` · chuỗi 1554 | `3` |
| `b3_khong_heads` · `b3_nhanh_rong` | nhánh `refs/tags/x` · `refs/heads/` | `3` |
| `b3_oid_ngan` · `b3_oid_g` · `b3_oid_hoa` | `refs/heads/a@` + `C[:39]` · `C[:39]+"g"` · `C` chữ hoa | `3` |
| `b3_oid_ff10` (mới) | `refs/heads/a@` + `C[:39]` + `\uff10` (dài 40) | `3` |
| `b3_ns_hoa` (mới) | `refs/Heads/ops/spec@<C>` (chỉ đổi hoa namespace, giữ OID đúng) | `3` |
| `b3_hau_to` · `b3_tien_to` | `refs/heads/a@<C>0` · `xrefs/heads/a@<C>` | `3` |
| `b3_cach` · `b3_tab` · `b3_nbsp` · `b3_a_cong` · `b3_hai_cham` · `b3_cheo` | nhánh `refs/heads/a<c>b` với `<c>` = cách · `\t` · `\u00a0` · `@` · `:` · `\` | `3` |
| `o34` | `spec_ref: null`, `spec_sha256_required: null` | `3` |
| `b3_lock` · `b3_format` · `b3_x01` | nhánh `refs/heads/test.lock` · `refs/heads/a..b` · `refs/heads/a\x01b` | `3g` |
| `b3_nul` | nhánh `refs/heads/a\x00b` (cùng OID và trường trước với `b3_x01`, chỉ khác một ký tự) | `3:-1` |
| `b4_null` · `b4_khac` · `b4_hoa` · `b4_khoang` | `spec_sha256_required`: `null` · 64 chữ `b` · hash chữ hoa · hash thêm cách cuối | `4` |
| `o45` | `spec_sha256_required: null`, `spec_ref` trỏ OID `0`×40 | `4` |
| `b5_vang` · `b5_req_vang` | `spec_ref` trỏ OID `0`×40 · cùng, kèm required bằng hash | `5t:128` |
| `b5_tree` · `b5_blob` · `b5_tag` | `spec_ref` trỏ `<T>` · `<B>` · `<TAG>` | `5t:0` |
| `b5_hoa_thuong` | `spec_path: ops/specs/case.md` (commit chỉ có `Case.md`), `spec_hash` = sha256 của `# A\r\nb\r\n` | `5l:0` |
| `b5_tep_vang` · `b5_thu_muc` · `b5_symlink` · `b5_gitlink` | `spec_path`: `ops/specs/khong.md` · `ops/specs` · `x/lnk` (120000) · `x/sub` (160000) | `5l:0` |
| `b5_crlf_lf` | `spec_path: ops/specs/Case.md`, hash của byte đã đổi CRLF thành LF | `5h` |
| `b5_bam_lech` | `spec_path: ops/specs/khac.md` | `5h` |

Tổng: 76 hàng của H3 và 4 hàng mới, 80 hàng. Hàng `nhan_rong` thêm một tệp vào fixture; OID fixture đổi theo, không hàng nào ghi
cứng OID.

### I — bảng tiêm lỗi git `sr1985_tiem_loi_git`

Tiêm vào **đúng một** lời gọi `_git_do` có argv bắt đầu bằng tiền tố ghi ở cột, **đúng một lần**, trên lease `nhan`. Ca đòi bộ ba
của mã bước và số lần tiêm bằng 1. "stdout thật" là stdout của lệnh git thật cùng lời gọi. 12 hàng không ghi "(mới)" là của H3;
thứ tự hàng không có nghĩa.

| hàng | lệnh bị tiêm | thay (rc, stdout) | mã bước |
|---|---|---|---|
| `ref_128` | `check-ref-format` | (128, stdout thật) | `3:128` |
| `ref_am` | `check-ref-format` | (−1, rỗng) | `3:-1` |
| `loai_am` | `cat-file -t` | (−1, `commit\n`) | `5t:-1` |
| `loai_khong_xd` | `cat-file -t` | (0, `commit`) | nhận |
| `loai_128` | `cat-file -t` | (128, `commit\n`) | `5t:128` |
| `loai_1_dung` (mới) | `cat-file -t` | (1, `commit\n`) | `5t:1` |
| `ls_am` | `--literal-pathspecs ls-tree` | (−1, stdout thật) | `5l:-1` |
| `ls_128` | `--literal-pathspecs ls-tree` | (128, stdout thật) | `5l:128` |
| `ls_1_dung` (mới) | `--literal-pathspecs ls-tree` | (1, stdout thật) | `5l:1` |
| `ls_hai` | `--literal-pathspecs ls-tree` | (0, stdout thật lặp hai lần) | `5l:0` |
| `ls_kieu` | `--literal-pathspecs ls-tree` | (0, stdout thật, ` blob ` thay bằng ` tree `) | `5l:0` |
| `blob_am_khop` | `cat-file blob` | (−1, byte đúng) | `5b:-1` |
| `blob_1_lech` | `cat-file blob` | (1, `x`) | `5b:1` |
| `blob_1_khop` (mới) | `cat-file blob` | (1, byte đúng) | `5b:1` |
| `blob_128_rong` | `cat-file blob` | (128, rỗng) | `5b:128` |

### G — bảng điều kiện gọi `sr1985_goi_d4`

Ca chạy `cmd_kiem_dong_wp` trong tiến trình, đếm lời gọi `_kiem_spec_ref` bằng hàm bọc chuyển tiếp hàm thật (hoàn nguyên trong
`finally`). **Trước khi so**, rc ngoài {0, 12} (kể cả `SystemExit` mang mã khác 0 và 12) và mọi ngoại lệ khác là `CliSapDo`.

| hàng | đầu vào | (rc, số lời gọi) |
|---|---|---|
| `d1_hong` | lease đúng, biên bản thiếu `revision` | (12, 0) |
| `d1_dat` | lease đúng, biên bản đủ | (0, 1) |

### HT — bảng chấm hạ tầng `sr1985_cham_ha_tang` (ca mới)

Ca tự kiểm cách chấm. Mỗi hàng tiêm một lỗi hạ tầng trong tiến trình (hoàn nguyên trong `finally`), chạy các ID ở cột "ID" qua
`chay_suite` của chính `packet_loop_test.py`, và đòi `_phan_loai_giet` của từng kết quả ở cột cuối. N2 = `sr1985_n2_dong_nhat_bo_thu`,
I = `sr1985_tiem_loi_git`, G = `sr1985_goi_d4`. Cơ chế tiêm do executor chọn; lỗi phải xảy ra ở đúng điểm ghi ở cột hai.

| hàng | lỗi tiêm | ID | phân loại mong đợi |
|---|---|---|---|
| `ht_g_os` | hàm chạy git của fixture (`_g` của H3) ném `OSError` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_g_cpe` | hàm ấy ném `CalledProcessError(128)` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_g_unicode` | hàm ấy ném `UnicodeDecodeError` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_mkdtemp` | `tempfile.mkdtemp` ném `OSError(28)` khi dựng fixture | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_nap` | nạp module bộ thu hay `c.script` hỏng | N2, I, G | `TIN_DUNG_GIA` mỗi ID |
| `ht_ghi_yaml` | ghi tệp YAML hay comment của fixture ném `OSError` | G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_run` | `run` của `packet_loop_test.py` ném `OSError` | `sr1985_n1_1554` | `TIN_DUNG_GIA` |
| `ht_sha256` | biến môi trường `GIT_DEFAULT_HASH=sha256` trong lúc chạy | N2, I, G, `sr1985_n1_dung` | không ID nào `GIET` (mỗi ID `SONG` hay `TIN_DUNG_GIA`) |
| `ht_assert_thuong` (thêm ở `-5` r3) | hàm chạy git của fixture ném `AssertionError` thường | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_chot_ca_khac` (thêm ở `-5` r3) | hàm ấy ném `ChotSr1985("sr1985_ca_khac", …)` (tên ca khác) | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_chot_tu_sap` (thêm ở `-5` r3) | hàm ấy ném `ChotSr1985(<ID đang chạy>, …)` với `__cause__` là `CliSapDo` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |

Đối chứng làm HT đổi màu (mỗi đối chứng áp trên bản sao của ứng viên; `sr1985_cham_ha_tang` phải đỏ bằng `ChotSr1985` của chính
nó, thông điệp nêu tên hàng ghi ở cột cuối):

| đối chứng | đổi trên bản sao | HT đỏ ở hàng |
|---|---|---|
| HT-D1 | `chay_suite` bỏ nhánh `sr1985_` (về ánh xạ mặc định) | `ht_assert_thuong`, `ht_chot_ca_khac` |
| HT-D2 | nhánh `sr1985_` bỏ vế `ex.args[:1] == (tên ca,)` | `ht_chot_ca_khac` |
| HT-D3 | nhánh `sr1985_` bỏ vế `not _co_sap_do(ex)` | `ht_chot_tu_sap` |
| HT-D4 | trong hàm dựng kho của N2 (`_sr_kho_nho` của H3 hay hàm thay nó), chỗ đổi lỗi dựng thành `CliSapDo` đổi thành `ChotSr1985("sr1985_n2_dong_nhat_bo_thu", …)` | `ht_g_os` (ID N2) |

Lượt 3 của `-4` đo được hai "GIET sai" ở `ht_g_unicode` và `ht_mkdtemp` (N2 và I trả chuỗi lỗi hạ tầng trước phép so). Ca này
chưa có ở H3 (màu "chưa làm" là vắng ca); trên ứng viên nó phải đạt cả mười một hàng.

### DB — bảng đột biến (luật giết ở N3)

155 đột biến của verdict lượt 3, giữ ID và nghĩa. Bảng dựng bằng `doi_chieu_bang.py --dung-db` (mục 5c): bốn cột đầu và
cột "ca phân biệt" là **nguyên văn ô** của verdict (blob `58e4d32`), kể cả escape và cột dòng `packet_loop.py` ở H3; trên ứng
viên, đột biến áp vào chỗ cùng nghĩa (kể cả hằng Q5 khi đột biến sửa regex `spec_ref`). Hai đột biến có cùng mô tả ngắn phân
biệt bằng dòng H3 (ví dụ B09 ở 4387 là `ls-tree`, B32 ở 4384 là `cat-file -t`). Cột cuối chỉ ghi ca giết và một hàng tái hiện;
**luật giết duy nhất ở N3**. CLI ghi hậu tố của `sr1985_n1_`; G là `sr1985_goi_d4`. Mười hàng "(hàng mới)" là các đột biến sống
ở lượt 3 (F01–F03), giết bằng hàng mới của bảng N1, N2, I. Y15–Y17 là đối chứng chấm (F04). C01–C05 là đối chứng trung tính,
không chấm.

| ID | dòng H3 | nguyên bản (verdict) | biến thể (verdict) | ca phân biệt ở lượt 3 (verdict) | ca giết · hàng tái hiện |
|---|---:|---|---|---|---|
| A01 | 4368 | `vắng spec_ref → None` | bỏ | N2 · vang_khoa · bắt KeyError | N2 `vang_khoa` |
| A02 | 4368 | `"spec_ref" not in ls` | `not ls.get("spec_ref")` | N2 · b3_null | N2 `b3_null` |
| A03 | 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_hash" not in ls` | N2 · b1_vang | N2 `b1_vang` |
| A04 | 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_path" not in ls` | N2 · b2_vang | N2 `b2_vang` |
| A05 | 4369 | `return None` | `return "KHÔNG ĐO ĐƯỢC"` | khong_khoa · rc 12 | CLI `khong_khoa` |
| A06 | 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls and "spec_sha256_required" not in ls` | N2 · vang_khoa_co_req · bắt KeyError | N2 `vang_khoa_co_req` |
| H01 | 4371 | `type(bam) is str and` | bỏ vế | N2 · b1_so · bắt TypeError | N2 `b1_so` |
| H02 | 4371 | `and re.fullmatch(r"[0-9a-f]{64}", bam)` | bỏ vế | N2 · b1_hoa | N2 `b1_hoa` |
| H03 | 4371 | `re.fullmatch` | `re.match` | N2 · b1_xuong_dong | N2 `b1_xuong_dong` |
| H04 | 4371 | `0-9a-f` | `0-9A-Fa-f` | N2 · b1_hoa | N2 `b1_hoa` |
| H05 | 4371 | `{64}` | `{63,65}` | N2 · b1_63 | N2 `b1_63` |
| H06 | 4371 | `[0-9a-f]` | `[a-z0-9]` | N2 · b1_g | N2 `b1_g` |
| H07 | 4372 | `KĐĐ · hash` | `return None` | N2 · b1_hoa | N2 `b1_hoa` |
| H08 | 4371 | `kiểu bam sai → bác` | `kiểu sai → None` | N2 · b1_so | N2 `b1_so` |
| P01 | 4373 | `type(duong) is str and` | bỏ vế | N2 · b2_so · bắt AttributeError | N2 `b2_so` |
| P02 | 4373 | `duong == duong.strip() and` | bỏ vế | N2 · b2_khoang | N2 `b2_khoang` |
| P03 | 4373 | `"\\" not in duong and` | bỏ vế | N2 · b2_cheo | N2 `b2_cheo` |
| P04 | 4373 | `and not re.search(r"[\x00-\x1f\x7f-\x9f]", duong)` | bỏ vế | N2 · b2_00 | N2 `b2_00` |
| P05 | 4373 | `\x00-\x1f` | bỏ vế | N2 · b2_00 | N2 `b2_00` |
| P06 | 4373 | `\x7f-\x9f` | bỏ vế | N2 · b2_7f | N2 `b2_7f` |
| P07 | 4373 | `\x7f-\x9f` | `\x80-\x9f` | N2 · b2_7f | N2 `b2_7f` |
| P08 | 4373 | `\x7f-\x9f` | `\x7f` | N2 · b2_c1 | N2 `b2_c1` |
| P09 | 4374 | `tập thành phần cấm` | `bỏ ""` | N2 · b2_rong | N2 `b2_rong` |
| P10 | 4374 | `tập thành phần cấm` | `bỏ "."` | N2 · b2_cham | N2 `b2_cham` |
| P11 | 4374 | `tập thành phần cấm` | `bỏ ".."` | N2 · b2_cham_cham | N2 `b2_cham_cham` |
| P12 | 4374 | `kiểm đủ tập thành phần cấm` | bỏ | N2 · b2_cham_cham | N2 `b2_cham_cham` |
| P13 | 4375 | `KĐĐ · path` | `return None` | N2 · b2_cham_cham | N2 `b2_cham_cham` |
| P14 | 4373 | `kiểu duong sai → bác` | `kiểu sai → None` | N2 · b2_so | N2 `b2_so` |
| R01 | 4376 | `if type(ref) is str else None` | bỏ vế | N2 · b3_null · bắt TypeError | N2 `b3_null` |
| R02 | 4376 | `regex Q1.3` | `re.fullmatch(r"(.+)@(.+)", ref)` | N2 · b3_1554 | N2 `b3_1554` |
| R03 | 4376 | `refs/heads/` | `refs/[^/]+/` | N2 · b3_khong_heads | N2 `b3_khong_heads` |
| R04 | 4376 | `cấm \s trong regex` | bỏ vế | N2 · b3_cach | N2 `b3_cach` |
| R05 | 4376 | `cấm @ trong phần nhánh` | bỏ vế | N2 · b3_a_cong | N2 `b3_a_cong` |
| R06 | 4376 | `cấm dấu hai chấm trong regex` | bỏ vế | N2 · b3_hai_cham | N2 `b3_hai_cham` |
| R07 | 4376 | `cấm dấu chéo ngược trong regex` | bỏ vế | N2 · b3_cheo | N2 `b3_cheo` |
| R08 | 4376 | `{40}` | `{39,40}` | N2 · b3_oid_ngan | N2 `b3_oid_ngan` |
| R09 | 4376 | `[0-9a-f]` | `[0-9a-fA-F]` | N2 · b3_oid_hoa | N2 `b3_oid_hoa` |
| R10 | 4376 | `re.fullmatch` | `re.match` | N2 · b3_hau_to | N2 `b3_hau_to` |
| R11 | 4377 | `_git_do(root, "check-ref-format", m[1])[0]` | `0` | N2 · nhan | N2 `nhan` |
| R12 | 4378 | `(0, 1)` | `(0,)` | N2 · b3_lock | N2 `b3_lock` |
| R13 | 4378 | `(0, 1)` | `(0, 1, 128)` | I · ref_128 | I `ref_128` |
| R14 | 4378 | `(0, 1)` | `(0, 1, -1)` | N2 · b3_nul | N2 `b3_nul` |
| R15 | 4378 | `rc ngoài (0,1) → KĐĐ` | bỏ | N2 · b3_nul | N2 `b3_nul` |
| R16 | 4379 | `KĐĐ · rc ref` | `return None` | N2 · b3_nul | N2 `b3_nul` |
| R17 | 4381 | `spec_ref_sai` | `spec_hash_lech` | N2 · b3_lock | N2 `b3_lock` |
| R18 | 4376 | `[^\s@:\\]+` | `[a-zA-Z0-9_./-]+` | N2 · nhan_ref_dau | N2 `nhan_ref_dau` |
| R19 | 4376 | `[0-9a-f]` | `[a-z0-9]` | N2 · b3_oid_g | N2 `b3_oid_g` |
| R20 | 4376 | `re.fullmatch` | `re.search` | N2 · b3_hau_to | N2 `b3_hau_to` |
| R21 | 4380 | `if rc:` | `if not m:` | N2 · b3_lock | N2 `b3_lock` |
| R22 | 4376 | `kiểu ref sai → bác` | `kiểu sai → None` | N2 · b3_null | N2 `b3_null` |
| Q01 | 4382 | `ls.get("spec_sha256_required", bam)` | `ls.get("spec_sha256_required")` | N2 · nhan | N2 `nhan` |
| Q02 | 4382 | `ls.get("spec_sha256_required", bam)` | `(ls.get("spec_sha256_required") or bam)` | N2 · b4_null | N2 `b4_null` |
| Q03 | 4382 | `kiểm required` | bỏ | N2 · b4_null | N2 `b4_null` |
| Q04 | 4383 | `spec_hash_lech` | `spec_ref_sai` | N2 · b4_null | N2 `b4_null` |
| Q05 | 4382 | `!=` | `is not` | N2 · nhan_req_bang | N2 `nhan_req_bang` |
| Q06 | 4383 | `spec_hash_lech` | `spec_hash_lech_khac` | N2 · b4_null | N2 `b4_null` |
| Q07 | 4383 | `required bằng → Q1.5` | `required bằng → None` | N2 · b5_req_vang | N2 `b5_req_vang` |
| B01 | 4384 | `cat-file -t và kiểm kết quả` | bỏ | N2 · nhan | N2 `nhan` |
| B02 | 4385 | `rc != 0 or` | bỏ vế | I · loai_am | I `loai_am` |
| B03 | 4385 | `or loai.strip() != b"commit"` | bỏ vế | N2 · b5_tree | N2 `b5_tree` |
| B04 | 4385 | `!= b"commit"` | `not in (b"commit", b"tag")` | N2 · b5_tag | N2 `b5_tag` |
| B05 | 4385 | `!= b"commit"` | `not in (b"commit", b"tree")` | N2 · b5_tree | N2 `b5_tree` |
| B06 | 4385 | `!= b"commit"` | `not in (b"commit", b"blob")` | N2 · b5_blob | N2 `b5_blob` |
| B07 | 4387 | `"--literal-pathspecs",` | bỏ vế | N2 · nhan | N2 `nhan` |
| B08 | 4387 | `"-z",` | bỏ vế | N2 · nhan | N2 `nhan` |
| B09 | 4387 | `m[2]` | `"HEAD"` | N2 · nhan | N2 `nhan` |
| B10 | 4389 | `rc == 0 and` | bỏ vế | I · ls_am | I `ls_am` |
| B11 | 4389 | `len(muc) == 1` | `len(muc) >= 1` | I · ls_hai | I `ls_hai` |
| B12 | 4389 | `and len(muc) == 1` | bỏ vế | I · ls_hai | I `ls_hai` |
| B13 | 4389 | `100644\|100755` | `100644` | N2 · nhan_100755 | N2 `nhan_100755` |
| B14 | 4389 | `100644\|100755` | `100755` | N2 · nhan | N2 `nhan` |
| B15 | 4389 | `100644\|100755` | `[0-9]{6}` | N2 · b5_symlink | N2 `b5_symlink` |
| B16 | 4389 | `100644\|100755` | `100644\|100755\|120000` | N2 · b5_symlink | N2 `b5_symlink` |
| B17 | 4389 | `blob` | `[a-z]+` | I · ls_kieu | I `ls_kieu` |
| B18 | 4389 | `(?:100644\|100755) blob` | `[0-9]{6} [a-z]+` | N2 · b5_thu_muc | N2 `b5_thu_muc` |
| B19 | 4393 | `kiểm rc cat-file blob` | bỏ | I · blob_am_khop | I `blob_am_khop` |
| B20 | 4393 | `!= 0` | `< 0` | I · blob_1_lech | I `blob_1_lech` |
| B21 | 4393 | `!= 0` | `> 0` | I · blob_am_khop | I `blob_am_khop` |
| B22 | 4395 | `so sha256 blob` | bỏ | N2 · b5_bam_lech | N2 `b5_bam_lech` |
| B23 | 4396 | `spec_hash_lech` | `spec_ref_sai` | N2 · b5_crlf_lf | N2 `b5_crlf_lf` |
| B24 | 4386 | `KĐĐ · commit` | `return None` | N2 · b5_vang | N2 `b5_vang` |
| B25 | 4391 | `KĐĐ · ls-tree` | `return None` | N2 · b5_hoa_thuong | N2 `b5_hoa_thuong` |
| B26 | 4394 | `KĐĐ · rc blob` | `return None` | I · blob_am_khop | I `blob_am_khop` |
| B27 | 4385 | `rc != 0` | `rc < 0` | I · loai_128 | I `loai_128` |
| B28 | 4389 | `rc == 0` | `rc <= 0` | I · ls_am | I `ls_am` |
| B29 | 4387 | `m[2]` | `"refs/heads/master"` | N2 · nhan | N2 `nhan` |
| B30 | 4387 | `ls-tree OID ghim` | `thử thêm HEAD khi stdout rỗng` | N2 · b5_tep_vang | N2 `b5_tep_vang` |
| B31 | 4393 | `rc blob rồi so băm` | `so băm rồi rc` | I · blob_1_lech | I `blob_1_lech` |
| B32 | 4384 | `m[2]` | `"HEAD"` | N2 · nhan | N2 `nhan` |
| B33 | 4395 | `hashlib.sha256(b)` | `hashlib.sha256(b.rstrip())` | N2 · nhan | N2 `nhan` |
| B34 | 4387 | `"--",` | bỏ vế | N2 · nhan | N2 `nhan` |
| B35 | 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|040000) (?:blob\|tree)` | N2 · b5_thu_muc | N2 `b5_thu_muc` |
| B36 | 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|160000) (?:blob\|commit)` | N2 · b5_gitlink | N2 `b5_gitlink` |
| O01 | 4371 | `Q1.1 → Q1.2` | `Q1.2 → Q1.1` | N2 · o12 | N2 `o12` |
| O02 | 4373 | `Q1.2 → Q1.3` | `Q1.3 → Q1.2` | N2 · o23 | N2 `o23` |
| O03 | 4376 | `Q1.3 → Q1.4` | `Q1.4 → Q1.3` | N2 · o34 | N2 `o34` |
| O04 | 4382 | `Q1.4 → Q1.5` | `Q1.5 → Q1.4` | N2 · o45 | N2 `o45` |
| D01 | 4435 | `gọi và ghi D4 spec_ref` | bỏ | 1554 · rc 0 | CLI `1554` |
| D02 | 4435 | `gọi trong if not sai` | `đưa cả 2 dòng ra sau khối` | d1_sai · lệch dòng | CLI `d1_sai` |
| D03 | 4435 | `if (ly_do` | `elif (ly_do` | kep · lệch dòng | CLI `kep` |
| D04 | 4436 | `D4 spec_ref:` | `D3 spec_ref:` | 1554 · lệch dòng | CLI `1554` |
| D05 | 4436 | `D4 spec_ref:` | `D4 ref:` | 1554 · lệch dòng | CLI `1554` |
| D06 | 4435 | `is not None:` | `is not None and not ly_do.startswith("KHÔNG ĐO ĐƯỢC"):` | kdd · rc 0 | CLI `kdd` |
| D07 | 4435 | `is not None:` | `is not None and "spec_sha256_required" not in ls:` | req_null · rc 0 | CLI `req_null` |
| D08 | 4435 | `if (ly_do` | `if not thieu and (ly_do` | kep · lệch dòng | CLI `kep` |
| D09 | 4436 | `{ly_do}` | `luôn in spec_ref_sai` | 1554 · lệch dòng | CLI `1554` |
| D10 | 4436 | `{ly_do}` | `{ly_do}\nD4 thêm` | mien_kep · lệch dòng | CLI `mien_kep` |
| D11 | 4435 | `is not None:` | `is not None and ls.get("spec_ref") is not None:` | null · rc 0 | CLI `null` |
| D12 | 4436 | `1 dòng D4 spec_ref` | `lặp 2 lần` | 1554 · lệch dòng | CLI `1554` |
| D13 | 4435 | `if (ly_do` | `if bb["landed"] and (ly_do` | d2_sai · lệch dòng | CLI `d2_sai` |
| D14 | 4436 | `spec_ref_sai` | `spec_ref_sai_v2` | 1554 · lệch dòng | CLI `1554` |
| D15 | 4436 | `giữ KĐĐ tại D4` | `D4 KĐĐ → spec_ref_sai` | kdd · lệch dòng | CLI `kdd` |
| D16 | 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stderr` | 1554 · lệch dòng | CLI `1554` |
| D17 | 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stdout` | 1554 · lệch dòng | CLI `1554` |
| X01 | 4371 | `{64}` | `{64,65}` | N2 · b1_65 | N2 `b1_65` |
| X02 | 4373 | `strip()` | `rstrip()` | N2 · b2_khoang_dau | N2 `b2_khoang_dau` |
| X03 | 4376 | `str và regex` | `thêm ref.isascii()` | N2 · nhan_ref_dau | N2 `nhan_ref_dau` |
| X04 | 4382 | `so required trực tiếp` | so sau str(value).lower() | N2 · b4_hoa | N2 `b4_hoa` |
| X05 | 4393 | `tính băm sau rc` | `tính digest trước rc, so sau` | I · blob_am_khop | I `blob_am_khop` |
| X06 | 4435 | `gọi không phụ thuộc required` | `chỉ gọi nếu get(required) is None` | req_khac · rc 0 | CLI `req_khac` |
| X07 | 4435 | `gọi khi D1 đạt` | `thêm điều kiện ls.get("spec_hash")` | hash_vang · rc 0 | CLI `hash_vang` |
| X08 | 4422 | `gọi trong if not sai` | `gọi trước if, ghi lỗi vẫn bên trong` | Gọi · d1_hong · đòi rc 12/0 lời gọi, được 12/1 | G `d1_hong` |
| X09 | 4393 | `rc != 0` | `rc != 0 and b` | I · blob_128_rong | I `blob_128_rong` |
| X10 | 4387 | `duong` | `duong.lower()` | N2 · nhan_hoa_crlf | N2 `nhan_hoa_crlf` |
| X11 | 4395 | `băm byte gốc` | `đổi CRLF thành LF trước băm` | N2 · nhan_hoa_crlf | N2 `nhan_hoa_crlf` |
| X12 | 4384 | `m[2]` | `m[2][:12]` | N2 · nhan | N2 `nhan` |
| X13 | 4377 | `m[1]` | `m[1].lower()` | N2 · nhan_ref_hoa | N2 `nhan_ref_hoa` |
| X14 | 4387 | `duong` | `luôn ops/specs/s.md` | N2 · nhan_100755 | N2 `nhan_100755` |
| X15 | 4392 | `OID blob đủ` | `OID blob rút còn 12 ký tự` | N2 · nhan | N2 `nhan` |
| X16 | 4382 | `!= bam` | `== bam` | N2 · nhan | N2 `nhan` |
| Y01 | 4371 | `hash [0-9a-f]` | `hash [\da-f]` | † hash kết thúc U+FF10 → spec_hash_lech/4 | N2 `b1_ff10` (hàng mới) |
| Y02 | 4376 | `OID [0-9a-f]` | `OID [\da-f]` | † OID kết thúc U+FF10 → KĐĐ/2 | N2 `b3_oid_ff10` (hàng mới) |
| Y03 | 4376 | `refs/heads/` | `(?i:refs/heads/)` | † refs/Heads/ → nhận/4 | N2 `b3_ns_hoa` (hàng mới) |
| Y04 | 4376 | `nhánh dùng +` | `nhánh dùng *` | N2 · b3_nhanh_rong | N2 `b3_nhanh_rong` |
| Y05 | 4385 | `rc != 0` | `rc not in (0, 1)` | † loại rc 1, stdout commit → nhận/4 | I `loai_1_dung` (hàng mới) |
| Y06 | 4389 | `rc == 0` | `rc in (0, 1)` | † ls-tree rc 1, stdout đúng → nhận/4 | I `ls_1_dung` (hàng mới) |
| Y07 | 4393 | `rc != 0` | `rc not in (0, 1)` | I · blob_1_lech | I `blob_1_lech` |
| Y08 | 4393 | `rc != 0` | `rc != 0 or not b` | † blob 0 byte, hash đúng → KĐĐ, băm 0 | N2 `nhan_rong` (hàng mới) |
| Y09 | 4435 | `if (ly_do` | `if ls.get("spec_path") and (ly_do` | † CLI b2_vang → rc 0 | CLI `path_vang` (hàng mới) |
| Y10 | 4435 | `if (ly_do` | `if ls.get("lease_id") == bb["lease_cuoi"] and (ly_do` | † #1554 + sai lease_id → chỉ lease | CLI `kep_lease_id` (hàng mới) |
| Y11 | 4435 | `if (ly_do` | `if ls.get("packet_id") == bb["packet"] and (ly_do` | † #1554 + sai packet_id → chỉ lease | CLI `kep_packet_id` (hàng mới) |
| Y12 | 4435 | `if (ly_do` | `if ls.get("generation") == bb["generation"] and (ly_do` | † #1554 + sai generation → chỉ lease | CLI `kep_generation` (hàng mới) |
| Y13 | 4435 | `if (ly_do` | `if ls.get("spec_ref") and (ly_do` | null · rc 0 | CLI `null` |
| Y14 | 4435 | `if (ly_do` | `if het and (ly_do` | kep · lệch dòng | CLI `kep` |
| Y18 | 4387 | `ls-tree m[2]` | `ls-tree m[1]` | N2 · nhan | N2 `nhan` |
| Y19 | 4385 | `loai.strip() != b"commit"` | `loai != b"commit\n"` | I · loai_khong_xd | I `loai_khong_xd` |
| Y20 | 4377 | `if m else 1` | `if m else 0` | N2 · b3_null · bắt TypeError | N2 `b3_null` |
| Y15 | 4435 | `Gọi helper` | `Chèn raise SystemExit(2) trước gọi` | Gọi · d1_dat · đòi rc 0/1 lời gọi, được 2/0 | đối chứng chấm: G phải ra `TIN_DUNG_GIA` |
| Y16 | 4435 | `Gọi helper` | `Chèn return 1 trước gọi` | Gọi · d1_dat · đòi rc 0/1 lời gọi, được 1/0 | đối chứng chấm: G phải ra `TIN_DUNG_GIA` |
| Y17 | 4435 | `Gọi helper` | `Chèn raise RuntimeError trước gọi` | Gọi · CliSapDo và 17 CLI sập | đối chứng chấm: G phải ra `TIN_DUNG_GIA` |
| C01 | 4372 | của lease | trong lease ở lý do hash | N2 · b1_hoa | trung tính, không chấm |
| C02 | 4381 | của lease | trong lease ở lý do ref | N2 · b3_lock | trung tính, không chấm |
| C03 | 4436 | khoảng trắng đơn | tăng khoảng trắng giữa các từ | Không có ID đỏ | trung tính, không chấm |
| C04 | 4385 | rc != 0 | rc với rc nguyên | Không có ID đỏ | trung tính, không chấm |
| C05 | 4386 | in đủ OID | chỉ in 12 ký tự đầu trong lý do KĐĐ | N2 · b5_vang | trung tính, không chấm |

Tổng: 155 hàng (A 6, H 8, P 14, R 22, Q 7, B 36, O 4, D 17, X 16, Y 20, C 5); 147 hàng hành vi, 3 đối chứng chấm, 5 trung tính.

### N3 — đột biến: hai nghĩa vụ độc lập, phạm vi là bảng DB

1. **Reviewer mã** chạy đủ 150 hàng hành vi và đối chứng chấm của bảng DB trên đúng SHA ứng viên, mỗi biến thể trên một bản sao
   riêng của `.claude/dev` (không sửa clone), tắt ghi bytecode. Verdict ghi cho mỗi hàng: kết quả (`GIET`, `SONG`,
   `TIN_DUNG_GIA`), ca và hàng giết. **Luật giết (chỉ viết ở đây):** một đột biến bị giết khi ca ghi ở
   cột cuối của DB ra `GIET` theo cơ chế Q8 (tức ca ném `ChotSr1985` mang đúng tên ca, không có `CliSapDo` trong chuỗi nguyên
   nhân); với ca ma trận (N2, I) chi tiết của `ChotSr1985` còn phải nêu tên ít nhất một hàng của bảng ấy mà kết quả dưới đột
   biến khác kết quả mong đợi. Hàng tái hiện ở cột cuối là một hàng như thế đã đo ở lượt 3; hàng khác của cùng bảng cũng đủ.
   `ChotSr1985` ghi ngoại lệ của chính `_kiem_spec_ref` (dạng ở đầu mục 5, có tên hàng) là assertion hành vi, tính là giết (A01,
   A06, H01, P01, R01, Y20 dùng đường này). Ngoại lệ chưa bắt, rc ngoài {0, 12}, CLI sập, lỗi hạ tầng và chết trước D4 không tính. Y15–Y17 đạt khi `sr1985_goi_d4`
   ra `TIN_DUNG_GIA`; X08 phải ra `GIET`. Reviewer được chạy thêm đột biến ngoài bảng; kết quả của chúng theo Q7.
2. **`full_mutant_audit`** theo đúng phạm vi và cơ chế bằng chứng hiện hành của `ADR-0060` M9 và cổng K7, trước merge, trừ khi
   chủ kho miễn. Nghĩa vụ này không thay nghĩa vụ 1: M9 không chạy bảng đột biến của `packet_loop_test.py`
   (`.claude/dev/ci_dang_ky_test.py` xếp tệp ấy vào `DA_NOI`).

Đột biến làm tiêu chí N1, N2, I, G đổi màu: chính bảng DB. HT đổi màu bằng bốn đối chứng HT-D1–HT-D4 của bảng HT (không hàng DB
nào nhắm HT). Trên H3, đo ở lượt 3: Y01–Y03, Y05, Y06,
Y08–Y12 sống (màu "chưa làm"), Y15 và Y16 bị chấm `GIET` (tín dụng giả).

### N4 — ruff

`RUFF_NO_CACHE=true python -m ruff check --select F --output-format json` trên hai tệp write set: đa tập `(code, filename,
message)` của ứng viên bằng của `continuation_base` (16 thông báo, mục 1). Đỏ khi thêm hay mất một phần tử. Nếu nền thực dùng
đổi (merge master mới) thì so với nền mới và ghi SHA.

### N5 — Windows

Theo nguyên văn `ADR-0060` M3(a)–(c) và M4; mọi ca mới (`sr1985_*`) là ca bắt buộc. Phân loại M3 dừng ở bước đầu tiên khớp.

### N6 — chạy đủ suite trước mọi lượt review mã

Trước **mỗi** lượt review mã, executor chạy mọi ca của `CASES` trong `packet_loop_test.py` (16 mảnh `python
.claude/dev/packet_loop_test_manh.py --manh i/16`, i = 0…15, cộng hai ca `CA_DAI` chạy riêng) trên ứng viên và trên
`continuation_base`, cùng máy, hai vế dựng trong **một** lệnh. Đạt khi tập ID đỏ của ứng viên nằm trong tập ID đỏ của nền và số
ID của ứng viên bằng số ID của nền cộng số ca mới. Handoff ghi lệnh, rc, số ID và tập ID đỏ mỗi vế. Reviewer đối chiếu SHA và số
đếm của bằng chứng, và tự chạy lại ít nhất nhóm `sr1985_*`, `moc_dot_bien_phai_khop_DUNG_MOT_CHO`, `moc_kiem_TU_NO_co_rang` và mọi
ca `r1187_*`. Đỏ khi một ca có sẵn đổi từ đạt sang đỏ. Số ID tính trên tập ca mà `main()` áp dụng cho nền đang chạy (trên
Linux `main()` loại `wp1174_windows_claim_rejected`, nên số ID là `len(CASES) − 1`); handoff ghi cả tập bị loại. Ca phụ thuộc
rig (ví dụ `r1187_actual_milestone` đỏ trong clone thiếu ref, mục Q5) chỉ được coi là đỏ sẵn khi đỏ ở cả hai vế cùng rig. Ba lượt review của `-4` chỉ chạy nhóm `sr1985_*` nên không thấy
hồi quy ở N7.

### N7 — một hằng regex (Q5)

- **Vế dương:** `grep -cF 'refs/heads/[^\s@:\\]+' .claude/dev/packet_loop.py` = 1; và theo AST, thân `_spec_merge` lẫn thân
  `_kiem_spec_ref` đều có một tham chiếu tới hằng ấy, không hàm nào gọi `re.*` với literal chứa `refs/heads/`.
- **Vế âm trên nền cũ:** bản cherry-pick H3 cho `grep -cF` = 2 (mục 1).
- `moc_dot_bien_phai_khop_DUNG_MOT_CHO` đạt trên ứng viên (bản cherry-pick H3: đỏ).
- Mọi mốc Q5 đòi neo lại (bốn với hằng hai nhóm, ba với hằng một nhóm), áp bằng `replace(mốc, thay, 1)` của chính bảng
  `MUTANTS` ứng viên lên bản sao, làm ca đích của chúng `GIET` (đo trên bản dựng ở Q5: bốn/bốn).
- Đột biến kiểm: chép lại literal vào `_kiem_spec_ref` ⇒ `grep -cF` = 2 và ca mốc đỏ.

## 5c. Đối chiếu bảng với nguồn

Script `ops/specs/kiem-dong-wp-spec-ref-6/doi_chieu_bang.py` (cùng commit với đặc tả; băm ghi ở dưới) đọc bằng `git show` hai
nguồn: `_SR_BANG`, bảng tiêm và `CASES` của `packet_loop_test.py` ở H3 `1c43b0b`, và bảng N3 của verdict lượt 3 của `-4` ở
`39d2de0`.

Ranh giới khối bảng được xác định **trước** mọi phép kiểm dạng, cho cả bốn bảng N1, N2, I, DB: khối bắt đầu ở dòng đầu tiên của
mục có `|` sau khoảng trắng và kết thúc ở dòng trống đầu tiên sau đó. Script LỆCH khi mục không có khối, một dòng trong khối
không mở và đóng bằng `|` ở cột 0 (gồm hàng thiếu dấu `|` mở đầu hay đóng cuối, hàng thụt lề), hay một dòng của mục nằm ngoài khối
có dấu `|` nào, đã thoát hay chưa (hàng tách khỏi bảng bằng dòng trống, bảng thứ hai).

Trong khối của N1, N2, I, một dấu chéo ngược đứng ngay trước `|` là LỆCH. Script không mô phỏng luật thoát của Markdown (đếm
chẵn lẻ dấu chéo ngược): nó loại hẳn chỗ nhập nhằng, nên mọi `|` còn lại là dấu phân cột và bảng được tách **theo ô** ở mọi `|`.
Script LỆCH khi:
- dòng đầu của khối không bằng đúng danh sách ô tiêu đề khai trong script (N2: `hàng | đầu vào | mã bước`; I: `hàng | lệnh bị
  tiêm | thay (rc, stdout) | mã bước`; N1: `hậu tố | đầu vào (so với lease đúng) | rc | dòng mong đợi`);
- dòng thứ hai không phải vạch có đúng số ô của tiêu đề;
- một hàng có số ô khác số ô của tiêu đề (cột thừa hay thiếu), ô tên sai dạng, ô `rc` của N1 ngoài {`0`, `12`}, hay ô mã bước của
  N2 hoặc I (mọi hàng, kể cả hàng mới) không phải `nhận` hay một mã thuộc tập mã của mục 5;
- tên hàng trùng; hàng H3 vắng hay khác mã bước; tập tên thêm khác tập khai; tập tên mang dấu "(mới)" thực tế khác tập khai.
Khối DB được so **cả dòng** (kể cả tiêu đề, vạch và cột cuối) với bảng dựng bằng `--dung-db` từ verdict, nên hàng thừa, trùng,
thiếu hay lệch ở bất kỳ ô nào đều LỆCH. Script không kiểm bằng máy nội dung cột "đầu vào" của N1, N2, I (chữ tự do) và nguyên
văn dòng của N1; các cột ấy được đọc tay với `_SR_BANG` và `CASES` của H3.

`--tu-kiem` chạy 38 bản làm méo của chính đặc tả, mỗi bản một chỗ; mốc làm méo phải khớp đúng một chỗ (xoá dòng: đúng một dòng),
không thì tự kiểm HỎNG. Gồm: bốn bản của `-5` r2; bảy bản xanh giả của review lượt 2 của `-5`; ba bản thêm của `-5` r3; và mười
một bản của review lượt 3 của `-5` (mã `BAD` ở `loai_1_dung`, `ls_1_dung`, `blob_1_khop`; ô thừa trước ô mã bước của `nhan` và
`loai_khong_xd`; ô `rc` thừa ở `khong_khoa`; thay tiêu đề N2 và I; mã lạ ở `loai_128`; mã `BAD` ở `nhan`; đổi ID A02 thành A01);
và sáu bản của review lượt 1 của `-6` (hàng trùng không dấu `|` mở đầu liền sau hàng cuối của N1, N2, I, DB; hàng không dấu mở
đầu có cột thừa ở N2; hàng tách khỏi bảng N2 bằng một dòng trống); và bảy bản của review lượt 2 của `-6` (hai dấu chéo ngược
trước `|` ở N1, N2, I tách thêm một ô; một dấu chéo ngược trước `|` trong ô đầu vào của N2; bốn dấu chéo ngược ở I; `|` đã thoát ở
dòng ngoài khối N2 và DB). Bản gốc phải KHỚP, cả 38 bản phải LỆCH.

Kết quả lúc soạn:

```
$ python3 ops/specs/kiem-dong-wp-spec-ref-6/doi_chieu_bang.py ops/specs/kiem-dong-wp-spec-ref-6-r3.md   # rc 0
N2: H3 76 · đặc tả 80 · mới 4 · lệch 0
I: H3 12 · đặc tả 15 · mới 3 · lệch 0
N1: H3 18 · đặc tả 25 · mới 7 · lệch 0
DB: verdict 155 · đặc tả 155 · ID riêng 155 · lệch 0
TỔNG: KHỚP

$ python3 ops/specs/kiem-dong-wp-spec-ref-6/doi_chieu_bang.py --tu-kiem ops/specs/kiem-dong-wp-spec-ref-6-r3.md   # rc 0
gốc: KHỚP
đổi mã b3_lock thành 3: LỆCH — N2: b3_lock đặc tả '3' ≠ H3 '3g'
đổi dòng H3 của B32: LỆCH — DB: dòng 90 lệch '| B32 | 4387 | `m[2]` | `"HEAD"` | N2 · nhan | N2 `nhan` |'; số dòng 157 so 157
xoá hàng path_vang: LỆCH — N1: tên thêm ['chi_generation', 'chi_lease_id', 'chi_packet_id', 'kep_generation', 'kep_lease_id', 'kep_packet_id'] ≠ khai ['chi_generation', 'chi_lease_id', 'chi_packet_id', 'kep_generation', 'kep_lease_id', 'kep_packet_id', 'path_vang']
đổi mã ls_hai: LỆCH — I: ls_hai đặc tả '5l:1' ≠ H3 '5l:0'
bỏ (mới) của nhan_rong: LỆCH — N2: dấu (mới) thực tế ['b1_ff10', 'b3_ns_hoa', 'b3_oid_ff10'] ≠ khai ['b1_ff10', 'b3_ns_hoa', 'b3_oid_ff10', 'nhan_rong']
bỏ (mới) của loai_1_dung: LỆCH — I: dấu (mới) thực tế ['blob_1_khop', 'ls_1_dung'] ≠ khai ['blob_1_khop', 'loai_1_dung', 'ls_1_dung']
bỏ (mới) của path_vang: LỆCH — N1: dấu (mới) thực tế ['chi_generation', 'chi_lease_id', 'chi_packet_id', 'kep_generation', 'kep_lease_id', 'kep_packet_id'] ≠ khai ['chi_generation', 'chi_lease_id', 'chi_packet_id', 'kep_generation', 'kep_lease_id', 'kep_packet_id', 'path_vang']
chèn nhan sai bước trước bản đúng: LỆCH — N2: tên trùng nhan
chèn ls_hai sai bước trước bản đúng: LỆCH — I: tên trùng ls_hai
chèn A01 trùng có khoảng trắng đầu: LỆCH — ### DB: dòng trong khối bảng sai dạng ' | A01 | 4368 | `vắng spec_ref → None` | bỏ | N2 · vang_khoa'
chèn A01 trùng đúng định dạng: LỆCH — DB: dòng 3 lệch '| A01 | 4368 | `vắng spec_ref → None` | bỏ | N2 · vang_khoa; số dòng 158 so 157
đổi ô ca giết của A02: LỆCH — DB: dòng 3 lệch '| A02 | 4368 | `"spec_ref" not in ls` | `not ls.get("spec_r; số dòng 157 so 157
chèn dòng rác vào N2: LỆCH — N2: số ô 1 ≠ 3: '| rác |'
thêm (mới) cho hàng H3 nhan: LỆCH — N2: dấu (mới) thực tế ['b1_ff10', 'b3_ns_hoa', 'b3_oid_ff10', 'nhan', 'nhan_rong'] ≠ khai ['b1_ff10', 'b3_ns_hoa', 'b3_oid_ff10', 'nhan_rong']
mã BAD ở loai_1_dung: LỆCH — I: mã bước lạ '`BAD`' ở `loai_1_dung` (mới)
mã BAD ở ls_1_dung: LỆCH — I: mã bước lạ '`BAD`' ở `ls_1_dung` (mới)
mã BAD ở blob_1_khop: LỆCH — I: mã bước lạ '`BAD`' ở `blob_1_khop` (mới)
thêm ô 3 trước nhận của nhan: LỆCH — N2: số ô 4 ≠ 3: '| `nhan` | — | `3` | nhận |'
thêm ô 3 trước nhận của loai_khong_xd: LỆCH — I: số ô 5 ≠ 4: '| `loai_khong_xd` | `cat-file -t` | (0, `commit`) | `3` | nh'
thêm ô rc 12 trước rc 0 ở khong_khoa: LỆCH — N1: số ô 5 ≠ 4: '| `khong_khoa` | bỏ cả ba khoá `spec_*` | 12 | 0 | `OK` |'
thay tiêu đề N2 bằng hàng nhan bước 3: LỆCH — N2: dòng tiêu đề '| `nhan` | — | `3` |' ≠ ['hàng', 'đầu vào', 'mã bước']
thay tiêu đề I bằng dòng rác: LỆCH — I: dòng tiêu đề '| rác | rác | rác | rác |' ≠ ['hàng', 'lệnh bị tiêm', 'thay (rc, stdout)', 'mã bước']
mã lạ ở loai_128: LỆCH — I: mã bước lạ '`5x:128`' ở `loai_128`
mã BAD ở nhan: LỆCH — N2: mã bước lạ '`BAD`' ở `nhan`
đổi ID A02 thành A01: LỆCH — DB: dòng 3 lệch '| A01 | 4368 | `"spec_ref" not in ls` | `not ls.get("spec_r; số dòng 157 so 157
N1: hàng trùng không dấu mở đầu cuối bảng: LỆCH — ### N1: dòng trong khối bảng sai dạng ' `mien_sai_tac_gia` | như `mien_kep`, comment của tác giả kh'
N2: hàng trùng không dấu mở đầu cuối bảng: LỆCH — ### N2: dòng trong khối bảng sai dạng ' `b5_bam_lech` | `spec_path: ops/specs/khac.md` | `5h` |'
I: hàng trùng không dấu mở đầu cuối bảng: LỆCH — ### I : dòng trong khối bảng sai dạng ' `blob_128_rong` | `cat-file blob` | (128, rỗng) | `5b:128` '
DB: hàng trùng không dấu mở đầu cuối bảng: LỆCH — ### DB: dòng trong khối bảng sai dạng ' C05 | 4386 | in đủ OID | chỉ in 12 ký tự đầu trong lý do KĐ'
N2: hàng không dấu mở đầu có cột thừa: LỆCH — ### N2: dòng trong khối bảng sai dạng '`nhan` | — | `3` | nhận |'
N2: hàng tách khỏi bảng bằng dòng trống: LỆCH — ### N2: dòng ngoài khối bảng có dấu | '| `nhan` | — | `3` |'
N2: hai dấu chéo ngược trước |, thêm ô mã bước: LỆCH — ### N2: dòng trong khối bảng có dấu chéo ngược trước | '| `nhan` | — \\\\| `3` | nhận |'
N2: một dấu chéo ngược trước | trong ô đầu vào: LỆCH — ### N2: dòng trong khối bảng có dấu chéo ngược trước | '| `nhan` | a\\|b | nhận |'
I: hai dấu chéo ngược trước |, thêm ô mã bước: LỆCH — ### I : dòng trong khối bảng có dấu chéo ngược trước | '| `loai_khong_xd` | `cat-file -t` | (0, `commit`) \\\\| `3` | '
I: bốn dấu chéo ngược trước |, thêm ô mã bước: LỆCH — ### I : dòng trong khối bảng có dấu chéo ngược trước | '| `loai_khong_xd` | `cat-file -t` | (0, `commit`) \\\\\\\\| `3` '
N1: hai dấu chéo ngược trước |, thêm ô rc: LỆCH — ### N1: dòng trong khối bảng có dấu chéo ngược trước | '| `khong_khoa` | bỏ cả ba khoá `spec_*` \\\\| 12 | 0 | `OK` |'
N2: | đã thoát ở dòng ngoài khối: LỆCH — ### N2: dòng ngoài khối bảng có dấu | '`nhan` \\| — \\| `3`'
DB: | đã thoát ở dòng ngoài khối: LỆCH — ### DB: dòng ngoài khối bảng có dấu | 'A01 \\| 4368'
TỰ KIỂM: ĐẠT (38 bản làm méo)

(đo 07:25Z 27-12-2026; script sha256 9311636622b375f7704f29e59d2ed2fd3c9a3323f937f03d930d80cda08ff96d)
```

## 5b. `hinh_dang_ke_thua` (`ADR-0069` Q3)

Mỗi lớp có từ hai lần xuất hiện ở packet cũ tính là đã có **hai** lần ở packet này. Lần kế tiếp (lần tính thứ ba) cần mục sổ
`xet_lai_cach_lam` mới neo đúng lượt; lần tính thứ năm là dừng cứng. Đếm chung mọi `loai`. Số ở `-5` đếm từ
`ops/specs/kiem-dong-wp-spec-ref-5/review/verdict_lop/dac_ta-1..3.json` (nhánh `ops/kiem-dong-wp-spec-ref-5-spec-r1` @ `17863977`).

| class_slug | `-4` tính / thật | `-5` tính / thật (lượt) | tính ở packet này | trạng thái cuối ở `-5` |
|---|---:|---:|---:|---|
| `acceptance-observation` | 5 / 3 | 5 / 3 (đặc tả 1, 2, 3) | **2** | mở · P2 (F09, F13 lượt 3) |
| `spec-ref-acceptance-coverage` | 5 / 3 | 4 / 2 (đặc tả 1, 2) | **2** | đóng ở lượt 3 (F10) |
| `baseline-population-evidence` | 2 / 0 | 3 / 1 (đặc tả 1) | **2** | đóng ở lượt 2 (F06) |
| `windows-m3-evidence` | 2 / 0 | 2 / 0 | 2 | đóng |
| `spec-ref-source-semantics` | 2 / 0 | 2 / 0 | 2 | đóng |
| `review-scope-invariant` | — | 1 / 1 (đặc tả 1) | không kế thừa (< 2) | đóng ở lượt 2 (F05) |
| `spec-owner-escalation` | — | 1 / 1 (đặc tả 1) | không kế thừa (< 2) | đóng ở lượt 2 (F08) |

Lớp còn mở khi `-5` dừng là `acceptance-observation` (F09 P2, F13 P3); cả hai được vá ở đây (mục đầu). Cách vá chung của lớp
theo bảng lớp lượt 3: kiểm cấu trúc và miền giá trị trước khi chuẩn hoá, mỗi lời khai về khả năng phân biệt có đối chứng chạy
được. Hội tụ `|F|/|U|` tính lại từ chuỗi lượt của packet này.

**Đếm ở packet này** (cập nhật mỗi lượt; nguồn `ops/specs/kiem-dong-wp-spec-ref-6/review/verdict_lop/`):

| class_slug | kế thừa | `dac_ta` 1 (r1) | lần tính sau lượt 1 | mục sổ |
|---|---:|---:|---:|---|
| `acceptance-observation` | 2 | 1 (F01) | 3 | issuecomment-8114636006 |

Sau `dac_ta` 2 (r2): `acceptance-observation` 1 lần (F02), lần tính **4**, mục sổ issuecomment-8114772699. Lần xuất hiện kế tiếp
của lớp này là lần thứ năm, tức dừng cứng.

## 6. `luat_dung`

- Theo PROTOCOL §12 và `ADR-0069` Q2–Q4 (trần vòng, lời gọi, revision; lớp lặp; hội tụ). Chạm trần hay dừng cứng thì tách theo
  `ADR-0069` Q3; không `nang_tran` trên bốn trục của Q2, không hỏi chủ kho.
- Trần kích thước `ADR-0053` (mục 3): vượt thì dừng trước review; nâng trần là E2.
- Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp là E2 (quyền mở rộng write set thuộc chủ kho).

## 6b. `pham_vi_e`

Không chạm E4, E5. Đặc tả không đảo quyết định nào của chủ kho: Q1–Q4 giữ nguyên bản đã duyệt băm của `-4` r2; Q5–Q7 và bảng ca
là hướng chủ kho chọn cho packet này (mục đầu). Đóng băng theo hàng *Duyệt băm đặc tả* của `ADR-0067` (người soạn đóng băng sau
review độc lập approve, ghi mục sổ `dong_bang_dac_ta`) hay chủ kho duyệt băm; cách nào là việc của phiên điều phối, không phải
điểm hỏi của đặc tả này.

## 7. `chua_do_duoc`

- CI master: `gate` của `2278d5f` `success` (mục 1). Đầu master trôi tiếp; đo lại trước khi đóng băng và trước khi cấp lease.
- Thời gian chạy thêm của ca `sr1985_cham_ha_tang` và bảy ca CLI mới: chưa đo.
- Số dòng thêm thật sau mục 5: ước ở mục 3, đo khi thi công.
- Số packet thật sự bị workflow chặn vì `spec_ref`: như mục 1 của đặc tả `-4` r2, `KHÔNG ĐO ĐƯỢC` ở đây.
- Kết quả trên Windows của mọi ca mới: chưa chạy (N5).
