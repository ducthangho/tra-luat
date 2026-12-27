tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-SPEC-REF-7
packet_id: kiem-dong-wp-spec-ref-7
revision: 3
packet_issue: 1985
review_class: sensitive
continuation_base: cc8e7827c958a4e3ab8d06010f4fad39caaca9ff
continuation_base_trang_thai: tam_doi_chieu_lai_sau_1992
ma_khoi_diem: 49300f36a886db1bcf9fb63d1fcc3dde2ca51c62
executor: google_antigravity
executor_model_family: gemini
executor_execution_surface: antigravity
executor_transport: machine/local
executor_may: DESKTOP-T9R33P2
reviewer: codex
reviewer_provider: openai_codex
reviewer_model_family: openai
windows: required
trang_thai: nhap
---

# kiem-dong-wp-spec-ref-7 r3 — đóng F01, F02 (Q8) của review mã lượt 1 `-6` trên mã 49300f3

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1985 (packet chủ kho mở ngày 26-12-2026, như r3 của `-6`). Ngày
27-12-2026 chủ kho giao trong phiên `session_015Gtxrcf3umP9p6Gtbm8ooN`: soạn đặc tả `-7` ngay, không chờ #1992; executor
`google_antigravity` trên máy Desktop, reviewer chỉ Codex; chỉ vá hai lỗi P2 còn lại của `-6`; chưa cấp lease, chưa thi công;
khi PR #1992 merge thì đối chiếu lại với master mới rồi trình chủ kho duyệt băm.

**Kế nhiệm lần sáu.** `kiem-dong-wp-spec-ref-6` dừng cứng ở review mã lượt 1 trên `49300f36a886db1bcf9fb63d1fcc3dde2ca51c62`: lớp
`acceptance-observation` tới lần tính thứ năm (kế thừa 2, `dac_ta` 1, `dac_ta` 2, `ma` 1; `ADR-0069` Q4 mục 3). Tách theo Q3 mục 2;
mục sổ tách `uy_quyen_quyet_dinh.v1` loại `khac` do phiên điều phối đăng trên Issue #1985 (lúc soạn: chưa đăng, KHÔNG ĐO ĐƯỢC
comment id). Packet `-6` dừng: không review mới, không merge.

Nguồn đọc, định danh bằng băm; tên nhánh chỉ để tìm (tìm ở `master` trước, chưa thấy thì fetch nhánh ghi trong ngoặc):
- đặc tả `-6` r3: `ops/specs/kiem-dong-wp-spec-ref-6-r3.md`, blob `92f5266a13c68fde3693e494e40431ae773e96e4`, sha256
  `ab4d50460633a1de93dfbc398672d642ff1315089d5c761f281622ca42e4b039`, commit `d3f97ccf1a5602959b527c00240c1f150d7d1fc9`
  (nhánh `ops/kiem-dong-wp-spec-ref-6-spec-r1`, đầu `58ee368`), cùng script `ops/specs/kiem-dong-wp-spec-ref-6/doi_chieu_bang.py`
  sha256 `9311636622b375f7704f29e59d2ed2fd3c9a3323f937f03d930d80cda08ff96d`;
- verdict review mã lượt 1 của `-6`: `ops/reviews/kiem-dong-wp-spec-ref-6-r3-review-1-codex/VERDICT.md`, blob
  `f9a507e1fbf805140ab0e96ea9d9c2edc2ae3e30`, sha256 `1cf10e3efa14a8945b789b34095db5dfc0d1805946554de5b3af41b465a71176`; bản ghi
  `ops/specs/kiem-dong-wp-spec-ref-6/review/verdict_lop/ma-1.json`, blob `b91ac642dc0c1881f1c2ed00f5910db2ccc961db`; cả hai ở commit
  `125de796449cd1f92818929f44ded31365f40062` (nhánh `ops/kiem-dong-wp-spec-ref-6-r3-review`);
- đặc tả `-4` r2 mà Q1–Q4 dẫn ("blob ở trên" trong phần nguyên văn): `ops/specs/kiem-dong-wp-spec-ref-4-r2.md`, commit
  `9d3414bf40fee978ebe259d5bef9970fba774b38`, sha256 `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` (nhánh
  `ops/kiem-dong-wp-spec-ref-4-spec-r1`); verdict, bundle H3 của `-4` như phần nguồn của `-6` r3;
- bundle mã `ops/specs/kiem-dong-wp-spec-ref-6/ma/ung-vien-49300f3.bundle` ở cùng commit, blob
  `195bf99d869b3d4ef07e97473086f4f2b373e725`, sha256 `5e49b04628cce9360d09d4575ab1c320e1f1b4f293ded84ec3b8ffa1204be930`, ref
  `refs/heads/agent/kiem-dong-wp-spec-ref-6-r3-g1-claude` → `49300f3`, tiền đề `00e522e5defaf43051eb945a68da48f20251bb0f`. Bản sao
  cùng byte nằm ở `ops/specs/kiem-dong-wp-spec-ref-7/ma/ung-vien-49300f3.bundle` cùng commit với đặc tả này (chống mất khi nhánh `-6`
  bị xoá); cả hai bản phải cùng sha256 ở trên.

**Thay đổi so với r2** (review đặc tả lượt 2, verdict `ops/reviews/kiem-dong-wp-spec-ref-7-spec-review-2-codex/VERDICT.md`; F01–F03
ĐÃ VÁ THẬT; lớp `acceptance-observation` lần tính 4, mục sổ `xet_lai_cach_lam` issuecomment-8123297445). r3 là revision đặc tả cuối
được phép (`ADR-0069` Q2); lần xuất hiện kế tiếp của lớp này là lần thứ năm, tức dừng cứng. Cách làm theo mục sổ: **không vá thêm
từng đường**; đặt **một chốt chung** cho cả lớp (Q12) và liệt kê trước mọi đường mà lỗi hạ tầng có thể thành `GIET` (bảng ở Q12).
- F04 (P2, `acceptance-observation`): lỗi khởi chạy tiến trình thật (`OSError`) trong `_git_do` bị sản phẩm đổi thành rc −1 (đúng Q1)
  rồi được chấm `GIET` ở N2, I, G và N1. Q12 cấp `GIET` chỉ khi giàn ghi nhận **0** lỗi khởi chạy hay quá hạn tiến trình thật trong
  cùng lượt chạy ca, kể cả trong tiến trình con Python của N1 (qua `sitecustomize` do giàn cài). HT thêm năm hàng `ht_spawn_*`, ba đối
  chứng HT-D12–HT-D14; Q11(c) mở thêm hunk cho Q12; N6 ghi thêm số ID và hiệu tập ID (ghi chú của lượt 2).
- Bản thử r3 đo đúng trần: +450/450 (mục 1).

**Thay đổi so với r1** (review đặc tả lượt 1, verdict `ops/reviews/kiem-dong-wp-spec-ref-7-spec-review-1-codex/VERDICT.md`;
lớp `acceptance-observation` lần tính 3, mục sổ `xet_lai_cach_lam` do phiên điều phối đăng trước lượt 2). Cách làm đổi sau xét lại:
mọi lời khai mới của Q9–Q11 và mục 0 được nối với một phép đo so **bằng nhau** (không so tập con, không so số đếm), và Q7 liệt kê
đúng các quyết định đang hiệu lực của `-7`.
- F01 (P2, `executor-identity-evidence`): mục 0 đòi mỗi lượt agy (P0.1, P0.2, thi công) ghi đủ bốn trường danh tính, họ model thực
  phục vụ là `gemini` với mức bằng chứng `do_may` hay `khai_co_audit` (PROTOCOL §8); thiếu, lệch, `khong_do_duoc`, hay suy từ tên ứng
  dụng hoặc nhóm hạn mức mặc định ⇒ dừng. Đối số agy không được mang `--model` trỏ họ khác. P0.2 so đúng dict, không dùng `get`.
- F02 (P2, `review-scope-invariant`): Q7 mục 3 và câu loại trừ liệt kê Q1–Q5, Q8–Q11 (Q11 thay Q6 cho việc dựng của `-7`).
- F03 (P2, `acceptance-observation`): N6 của `-7` so **bằng nhau** tập ID đỏ và tập ID `BO_QUA` của các ID cũ (ngoài `sr1985_`) giữa hai
  vế, tách riêng tập ID mà `main()` loại theo nền; Q10 nối vào phép so ấy. Kèm (tự tìm khi quét lớp) N4 của `-7` so thêm
  `location.row` của ba F811, vì thông điệp chỉ mang dòng khai trước.
- Quét lớp thêm: nguồn đặc tả `-4` r2 mà Q1–Q4 dẫn ("blob ở trên") được ghi lại ở phần nguồn.

**Cách đọc tệp này.** Từ mục 1 trở đi là nguyên văn r3 của `-6` (mục 1 tới mục 7, cùng thứ tự), chỉ khác ở các chỗ liệt kê ngay
dưới; mỗi chỗ khác mang dấu "(`-7`)" trong thân. Trong phần nguyên văn, "packet này" và "`continuation_base`" của mục 1 là của
`-6`; ở `-7`, nền là dòng `continuation_base` ở đầu tệp (mục 1, gạch "Đo cho `-7`"). Q1–Q8 và mọi bảng giữ nguyên nghĩa; Q9–Q11 là
phần thêm. Chỗ phần thêm và phần nguyên văn cùng nói về một việc thì phần thêm thắng và nói rõ nó thay câu nào.

**Thay đổi so với `-6` r3** (chỉ phạm vi F01, F02 của review mã lượt 1 cùng phần hành chính của packet mới):
- Đầu tệp: dòng khai giữ nguyên; frontmatter mới (`packet_id`, `revision: 1`, nền tạm, mã khởi điểm, executor, reviewer); H1;
  đoạn kế nhiệm và nguồn; mục 0 (tiền đề P0 của executor).
- Mục 1: thêm gạch "Đo cho `-7`".
- Mục 2: thêm Q9 (đóng F01), Q10 (đóng F02), Q11 (dựng tiếp từ bundle `49300f3`, thay Q6 cho việc thi công `-7`).
- Mục 3: thêm phép đo kích thước của bản thử Q9–Q10.
- Mục 5, bảng HT: thêm tám hàng (`ht_bo_thu_os1`–`ht_bo_thu_os4`, `ht_bo_thu_rc128`, `ht_bo_thu_rc1`, `ht_boqua`, `ht_boqua_os`)
  và bảy đối chứng HT-D5–HT-D11; câu "mười một hàng" thành "mười chín hàng"; N3 câu về đối chứng HT; N4, N6 đổi nền sang nền của `-7`.
- Mục 5b viết lại cho `-7` (kế thừa từ `-6`). Mục 6b, 7 thêm dòng.
- Không đổi: Q1–Q8, N1, N2, I, G, DB (155 hàng), N3 luật giết, N5, N7, mục 5c, write set, trần 450, mục 4, mục 6.

## 0. Tiền đề P0 của executor (`-7`) — đo ĐẦU TIÊN, trước dòng mã nào

Executor là `google_antigravity` (`agy`, đường `sub` đăng nhập Google) trên máy Windows `DESKTOP-T9R33P2`, `execution_surface:
antigravity`, `transport: machine/local` (PROTOCOL §3.2, lease Executor khai đủ họ model, surface, transport). Mọi lượt gọi đi qua
`python .claude/dev/launcher.py run … -- python .claude/dev/agy_route.py exec -- <đối số agy>`. `agy_route.py` từ chối
`--dangerously-skip-permissions` và các cờ tăng cường; chỉ nhận `--mode`, `--sandbox` trong nhóm cờ quyền. Khả năng `agy` ghi tệp
trong worktree và chạy `python` qua đúng khuôn này **chưa đo**. Nên bước đầu của lượt thi công là P0, ghi vào handoff:

1. Trên `DESKTOP-T9R33P2`, trong một worktree tạm tách khỏi kho chính, một lượt `launcher.py run … -- python .claude/dev/agy_route.py
   exec -- …` (đúng cờ sẽ dùng khi thi công) giao `agy` ba việc: tạo một tệp mới có nội dung định trước, sửa một dòng của một tệp
   đã có, và chạy `python -B -c "print('P0')"` rồi ghi stdout vào một tệp. Đạt khi `run.json` có `ma_thoat` 0, `provider` và
   `execution_surface` đúng như khai, danh tính đạt vế 4 dưới, và phiên điều phối đọc lại được cả ba tệp với đúng byte (băm sha256,
   không tin lời khai của agy); stdout của lượt được lưu cùng ba băm.
2. Cùng khuôn, `agy` chạy đúng một ca `sr1985_*` có sẵn của mã khởi điểm (`sr1985_n1_dung`) qua `chay_suite` trên đầu cherry-pick
   (Q11) và ghi kết quả; đạt khi dict trả về **bằng đúng** `{"sr1985_n1_dung": None}` (dict rỗng hay thiếu khoá là trượt; không dùng
   `get`), danh tính đạt vế 4, và thời lượng được ghi.
4. **Danh tính mỗi lượt** (P0.1, P0.2 và mọi lượt thi công, cùng luật): handoff ghi `provider: google_antigravity`, `model_family`,
   `execution_surface: antigravity`, `transport: machine/local`, đối chiếu với lease Executor. `model_family` là họ model **thực phục
   vụ** lượt ấy, phải là `gemini`, kèm mức bằng chứng theo PROTOCOL §8: `do_may` (máy đo từng lượt, nêu trường nguồn) hay `khai_co_audit`
   (người khai kèm người audit xác nhận, ghi rõ là yếu hơn `do_may`, nêu hiện vật audit). Không suy họ model từ tên ứng dụng, từ
   `execution_surface`, từ nhóm hạn mức mặc định của `agy_route.py`, hay từ cờ CLI. Đối số agy không mang `--model` trỏ model ngoài họ
   `gemini`; đối số được ghi nguyên văn trong handoff. Thiếu trường, lệch lease, họ khác `gemini` hay mức `khong_do_duoc` ⇒ dừng như vế 3.
3. Fail ở bất kỳ vế nào (agy từ chối ghi, danh tính không đạt vế 4, đòi quyền mà khuôn không cho, `agy_route` trả 2/3/4/127, không đọc lại được byte) ⇒ DỪNG
   packet ở trạng thái chưa thi công, báo phiên điều phối kèm `run.json`. Không đổi sang cờ khác ngoài khuôn, không gọi `agy` trần,
   không đổi executor trong revision này (đổi executor là đổi đặc tả: revision mới).

P0 không phải review, không tính vào trần nào của `ADR-0069` Q2.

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
- **Đo cho `-7`** (27-12-2026, 21:10–21:35 giờ Việt Nam, Linux, git 2.43.0, Python 3.13.18, ruff 0.17.8). `continuation_base` của
  `-7` là `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`, đầu `origin/master` lúc soạn, **tạm**: PR #1992 đang sửa đúng hai tệp write set,
  nên khi #1992 merge, phiên điều phối đo lại mục này và Q11(b) trên master mới trước khi trình duyệt băm (mục 7). Ba tệp
  `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`, `ops/kiem_dong_wp_gate.py` (cùng `packet_loop_test_manh.py`) ở
  `cc8e782` trùng blob với `2278d5f` và `00e522e` (`5ac5cfd`, `9865ca5`, `38e8fe0`, `4f97d3b`); `git rev-list --count 00e522e..cc8e782`
  = 9; `00e522e` là tổ tiên của `cc8e782`. Bundle ở phần nguồn: `git bundle verify` rc 0; cherry-pick `00e522e..49300f3` lên
  `cc8e782` rc 0, numstat +44/−2 và +374/−6 (tổng thêm 418), patch-id gộp như Q11(b). Vì blob bằng nhau, mọi số đo trên nền của mục
  1 (16 thông báo ruff, số ca, ca đỏ sẵn) giữ nguyên cho nền này.
- **Bản thử Q9–Q10 (`-7`, scratch, không đẩy).** Trên bản cherry-pick ở trên: Q9 (gộp hai nhánh `except` của `_sr_n2` thành một,
  xét hàng nhận trước), Q10 (thêm vế `or ten.startswith("sr1985_")` vào điều kiện `_TinDungGia` của nhánh `except BoQua`, cùng dòng),
  tám hàng HT mới. Kết quả: numstat so `cc8e782` +44/−2 và +386/−8 (tổng thêm **430**); đa tập ruff F của hai tệp bằng của `49300f3`
  (ba thông báo F811 giữ nguyên số dòng); 29/29 ca `sr1985_*` đạt (`chay_suite` một tiến trình, 35 giây). Bản thử độc lập của
  reviewer lượt 1 ra +437, cùng 29/29 và cùng bảy đối chứng: dự kiến 430–437, còn dư ít nhất 13 dòng
  (r1–r2). **r3:** thêm Q12, năm hàng `ht_spawn_*`: bản thử ra **+44/−2 và +406/−9, tổng thêm 450/450**, chỉ đạt khi gộp dòng (có
  dòng tới 312 ký tự, các `noqa: E701/E702`); ruff F 16 thông báo, ba F811 giữ `location.row` (13179, 13655, 13802); 29/29 đạt; HT-D5–
  HT-D14 đúng bảng; đối chứng chép F04 đúng như ghi. **Sát trần:** executor vượt 450 thì dừng trước review theo mục 3 (E2); bảy đối chứng HT-D5–HT-D11
  làm `sr1985_cham_ha_tang` đỏ bằng `ChotSr1985` đúng ở các hàng ghi trong bảng đối chứng của HT và không đỏ ở hàng "không được đỏ".
  Executor không bắt buộc dùng đúng mã của bản thử; bản thử chỉ chứng minh đặc tả đo được và nằm trong trần.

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
  3. vi phạm thực chứng: một đầu vào hay phép đo chạy được trên SHA ứng viên cho thấy mã ứng viên trái một quyết định Q1–Q5 hay Q8–Q11 (`-7`: Q11 thay Q6 cho việc dựng; Q6 chỉ còn là lịch sử)
     (gồm hành vi `_spec_merge` mà Q5 đòi giữ), trái một tiêu chí N1–N7, hay trái protocol hoặc ADR đang hiệu lực;
  4. sai lệch bằng chứng: lời khai trong handoff, PR hay biên nhận không khớp phép đo lại;
  5. sai write set hay vượt trần kích thước.
  Thứ duy nhất bị loại là **độ phủ ngoài bảng**: đột biến, ranh giới hay đầu vào không có trong mục 5 mà mã ứng viên vẫn xử lý
  đúng Q1–Q5 và Q8–Q11 (không có phản chứng loại 3). Chúng không phải finding, không có mức, không vào bảng lớp; reviewer ghi chúng ở mục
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

- **Q9 (`-7`, đóng F01). Lỗi bộ thu ở hàng nhận của N2 xét TRƯỚC mọi ánh xạ.** Trong `_sr_n2`, với hàng có mã bước `None` (nhận),
  **mọi** ngoại lệ ra từ lời gọi `doc_dac_ta` của bộ thu, kể cả `Do` và `KhongDoDuoc` (ví dụ `KhongDoDuoc("git_loi", …)` khi `_chay`
  của bộ thu ném `OSError`, hay `Do`/`KhongDoDuoc` khi một lệnh git của bộ thu trả rc lạ), làm ca ném `CliSapDo` nêu tên hàng và loại
  ngoại lệ, giữ ngoại lệ gốc làm `__cause__`. Phép xét hàng nhận đứng trước phép ánh xạ `Do`↔mã, `KhongDoDuoc`↔KĐĐ; ánh xạ ấy chỉ
  áp cho hàng có mã bước khác `None` và khác `0`. Câu "của bộ thu ở hàng dự kiến nhận là `CliSapDo`" ở cuối đoạn đầu mục 5 và ở Q8
  được hiểu đúng theo Q9: "lỗi của bộ thu" gồm cả lỗi mà bộ thu đã tự đổi thành `Do`/`KhongDoDuoc`. Không đổi: hàng nhận mà bộ thu
  trả byte có băm khác `spec_hash` vẫn là hàng lệch (không phải hạ tầng); assertion ghi ngoại lệ của chính `_kiem_spec_ref` (A01,
  A06, H01, P01, R01, Y20) vẫn là `ChotSr1985`; hàng từ chối giữ nguyên ánh xạ của mục 5.
- **Q10 (`-7`, đóng F02). `BoQua` của ca `sr1985_` là `TIN_DUNG_GIA`.** Trong `chay_suite`, nhánh `except BoQua` trả `_TinDungGia`
  cho mọi ca có tiền tố `sr1985_`, bất kể `__cause__` (không cause, `OSError`, `CliSapDo` hay khác). Như vậy mọi kết cục lỗi của ca
  `sr1985_` (cả `BoQua` lẫn `Exception`) đi qua điều kiện của Q8: `GIET` chỉ khi `type(ex) is ChotSr1985`, đúng tên ca, không
  `CliSapDo` trong chuỗi nguyên nhân. Ca có tiền tố khác giữ nguyên hành vi của mã khởi điểm ở cả hai nhánh (đo bằng N6: tập ID đỏ và
  tập `BO_QUA` của mọi ca không `sr1985_` bằng của nền, theo phép so bằng nhau của N6 `-7`). Ràng buộc vị trí: số dòng của `packet_loop_test.py` đứng trước dòng của mỗi
  thông báo F811 (ba thông báo `lock_fd` của mục 1, nêu số dòng trong thông điệp) không đổi so với mã khởi điểm, tức bản vá trong
  `chay_suite` sửa tại chỗ, thêm 0 dòng ròng; N4 là phép kiểm, kèm `location.row` của ba F811 (thông điệp chỉ mang dòng khai trước,
  nên dịch riêng dòng báo lỗi không đổi thông điệp): ba cặp (dòng khai, dòng báo) của ứng viên bằng của mã khởi điểm, đo trên
  `49300f3`: (13169, 13179), (13645, 13655), (13793, 13802).
- **Q12 (`-7` r3, đóng F04 và cả lớp). Chốt chung: không lỗi tiến trình thật trong lượt.** `chay_suite` chạy mỗi ca `sr1985_` dưới một
  **bộ ghi** do giàn cài trước lời gọi ca và gỡ trong `finally`. Bộ ghi bọc `subprocess.run`, `subprocess.Popen.__init__`,
  `Popen.communicate`, `Popen.wait` của tiến trình test, và của mọi tiến trình con Python mà ca sinh ra (giàn đặt một thư mục
  `sitecustomize.py` riêng đầu `PYTHONPATH` cùng biến trỏ tệp ghi; hoàn nguyên `PYTHONPATH` và biến sau ca). Mỗi `OSError` hay
  `subprocess.TimeoutExpired` **nổi lên** từ các hàm ấy được ghi một dòng, kể cả khi người gọi (ví dụ `_git_do`) bắt và đổi thành rc.
  Kết quả ca là `GIET` khi và chỉ khi đủ ba vế của Q8 **và** số dòng ghi được của lượt ấy bằng 0; ngược lại là `_TinDungGia`. Không ghi
  `ValueError` (hàng `b3_nul` của N2 cố ý cho `Popen` ném `ValueError` vì NUL trong argv, đó là hành vi sản phẩm, mã `3:-1`), không ghi
  rc khác 0 của tiến trình đã chạy (đó là kết quả của git, thuộc bảng). Q9, Q10 giữ nguyên: chúng phủ lỗi **không** đi qua
  `subprocess` (lỗi giả ở `_chay` của bộ thu, `BoQua`). Ràng buộc vị trí F811 của Q10 áp cho Q12: trong `chay_suite` chỉ sửa tại chỗ.
  Giàn có thể nhận một biến tiêm (đúng một lần, ở lời gọi `subprocess.run` từ `_git_do` có argv chứa chuỗi chỉ định) để HT dựng lỗi;
  lỗi tiêm phải ném **bên trong** phần bọc ghi, để hàng HT đo chính bộ ghi chứ không đo dấu tiêm.

  Các đường mà lỗi hạ tầng có thể thành `GIET`, và chốt đóng từng đường (liệt kê trước theo mục sổ; đường nào không có ở đây mà
  reviewer tìm ra là finding của lớp này):

  | # | đường | ví dụ | chốt |
  |---|---|---|---|
  | 1 | dựng fixture, kho tạm, ghi YAML | `_g`, `mkdtemp`, `write_text` ném | `CliSapDo` của Q8 (HT `ht_g_*`, `ht_mkdtemp`, `ht_ghi_yaml`); lỗi tiến trình thật còn bị Q12 ghi |
  | 2 | nạp module bộ thu hay `c.script` | `_sr_nap` hỏng | `CliSapDo` (HT `ht_nap`) |
  | 3 | bộ thu ở hàng nhận, lỗi không qua `subprocess` | `_chay` của bộ thu ném hay trả rc lạ | Q9 (HT `ht_bo_thu_*`) |
  | 4 | bộ thu ở hàng từ chối, lỗi tiến trình thật | `Popen` của bộ thu ném `OSError` ⇒ KĐĐ khác mã mong đợi ⇒ lệch | Q12 |
  | 5 | `_git_do` của sản phẩm trong tiến trình test (N2, I, G) | `OSError(24)` khi khởi chạy git ⇒ rc −1 ⇒ lệch | Q12 (HT `ht_spawn_n2`, `ht_spawn_i`, `ht_spawn_g`) |
  | 6 | quá hạn tiến trình | `TimeoutExpired` trong `_git_do` ⇒ rc −1 | Q12 (HT `ht_spawn_het_gio`) |
  | 7 | tiến trình con Python của N1 (CLI và git của nó) | `OSError` trong `_git_do` của CLI ⇒ rc 12 thay 0 | Q12 qua `sitecustomize` (HT `ht_spawn_n1`) |
  | 8 | CLI con không khởi chạy được, rc lạ, ngoại lệ CLI | `run` ném, rc ngoài {0, 12} | `CliSapDo` (HT `ht_run`) và Q12 |
  | 9 | `BoQua` từ bất kỳ đâu | `_g` ném `BoQua` | Q10 (HT `ht_boqua*`) |
  | 10 | assertion thường, `ChotSr1985` tên khác, cause `CliSapDo` | | Q8 (HT `ht_assert_thuong`, `ht_chot_ca_khac`, `ht_chot_tu_sap`) |
  | 11 | kho đổi định dạng băm | `GIT_DEFAULT_HASH=sha256` | `_sr_oid40` ⇒ `CliSapDo` (HT `ht_sha256`) |

  Giữ nguyên, không bị Q12 chạm: các hàng I tiêm rc âm hay stdout lạ (thay **kết quả** của `_git_do`, không sinh tiến trình lỗi nên
  không có dòng ghi), X08 (`GIET`), Y15–Y17 (`TIN_DUNG_GIA`), mọi hàng DB khác (đột biến sản phẩm không sinh lỗi tiến trình). Giới hạn
  đã biết, khai thẳng: tiến trình con Python chạy với `-I`, `-S` hay có `sitecustomize` khác đứng trước thì bộ ghi không vào được
  (N1 hiện chạy CLI bằng `run`, không cờ ấy); lỗi bên trong git đã chạy (git tự trả rc 128) là kết quả của git, không phải lỗi khởi
  chạy, và thuộc bảng; lỗi hạ tầng không đi qua `subprocess` mà sản phẩm nuốt im lặng chưa có trường hợp nào trong `_kiem_spec_ref`
  (nó chỉ gọi `_git_do` và `hashlib`). Reviewer muốn tái hiện lỗi tiến trình thật thì tiêm **dưới** bộ ghi (ví dụ
  `subprocess.Popen._execute_child`): tiêm bằng cách thay `subprocess.run` từ bên ngoài rồi đòi khung gọi là `_git_do` sẽ không trúng,
  vì bộ ghi đứng giữa.
- **Q11 (`-7`). Dựng tiếp từ bundle `49300f3`.** Thay Q6 cho việc thi công `-7` (Q6 giữ làm lịch sử của `-6`). Executor nhập bundle
  ở phần nguồn (sau `git bundle verify` rc 0 và kiểm sha256 tệp bundle), cherry-pick bốn commit `00e522e..49300f3` lên
  `continuation_base`, rồi sửa tiếp theo Q9, Q10 và bảng HT. Nghĩa vụ đối chiếu, ghi trong handoff:
  (a) OID bốn commit nhập được là `3f5f8ecea62a8867d91294d7ee2266fdaac4daf4`, `12b07926a9ed32ea35854ea0520c8aaef49ca0fe`,
  `4a0d62847b816d87452dcb4633cf3a1d6e6ee208`, `49300f36a886db1bcf9fb63d1fcc3dde2ca51c62`;
  (b) `git diff continuation_base <đầu cherry-pick> -- .claude/dev | git patch-id --stable` bằng
  `6671605153a7ef568a726b0937b1965643779461`, đúng patch-id của `git diff 00e522e 49300f3 -- .claude/dev`; patch-id từng commit
  (`--stable`) theo thứ tự là `b9a210db124eacab870b7431d221a9371797c2f8`, `fabd5efded59867d5afa91637ea46e8fa2e84c47`,
  `f190aef43fa3b98819a67312d16d7edca62aa6aa`, `70ff39e602f96e061be484dc3889e61d74ab3218`;
  (c) mọi hunk của `git diff <đầu cherry-pick> H` chiếu được vào Q9, Q10, Q12 hay một hàng mới của bảng HT; không hunk nào khác;
  (d) mọi hàng và ca của `49300f3` (80 hàng N2, 15 hàng I, 25 ca N1, 2 hàng G, 11 hàng HT, 29 ID `sr1985_*`) vẫn có mặt với cùng kết
  quả mong đợi.
  Nếu `continuation_base` đổi (đối chiếu lại sau #1992, mục 7) thì (b) đo lại trên nền mới; patch-id phải giữ nguyên, không thì dừng
  và báo (nền đã đổi write set: cần revision mới).

## 3. `write_set`

1. `.claude/dev/packet_loop.py`
2. `.claude/dev/packet_loop_test.py`

Trần theo `ADR-0053` (dòng khai ở đầu tệp): ≤ 6 tệp và ≤ 450 dòng thêm theo `git diff --numstat continuation_base..H`. Nền
đo được: bản cherry-pick H3 là +351. Bản thử Q5 trên bản dựng thêm +8 (tổng +359). Phần thêm dự kiến còn lại (4 hàng N2, 3 hàng
tiêm, 7 ca CLI, miền rc của ca gọi D4, ca HT mười một hàng, lớp `ChotSr1985` và nhánh `chay_suite` của Q8) ước +55 tới +90, tức
tổng +414 tới +449, sát trần. Executor gom hàng vào bảng tham số hoá có sẵn (`_SR_BANG`, bảng tiêm, `CASES`). Đo trước
review; nếu vượt 450 thì dừng **trước** review và xin khối `nang_tran` của `ADR-0053` (E2, quyền nâng trần thuộc chủ kho). (`-7`) Bản thử Q9–Q10 trên nền `-7`: tổng thêm 430 (mục 1, gạch
"Bản thử"); trần và luật dừng giữ nguyên.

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
| `ht_bo_thu_os1`–`ht_bo_thu_os4` (thêm ở `-7`, bốn hàng, k = 1…4) | lệnh git thứ k của bộ thu (`_chay` của module bộ thu do `_sr_nap` nạp) trong lượt N2 ném `OSError`; bốn lệnh đầu của bộ thu đều thuộc hàng `nhan`, hàng nhận đầu tiên của `_SR_BANG`; ca HT đòi lỗi được tiêm đúng một lần, không thì HT lệch | N2 | `TIN_DUNG_GIA` |
| `ht_bo_thu_rc128` (thêm ở `-7`) | lệnh git thứ nhất của bộ thu trả rc 128, stdout rỗng (bộ thu ném `KhongDoDuoc`); tiêm đúng một lần | N2 | `TIN_DUNG_GIA` |
| `ht_bo_thu_rc1` (thêm ở `-7`) | lệnh git thứ nhất của bộ thu trả rc 1, stdout rỗng (bộ thu ném `Do(spec_ref_sai)`); tiêm đúng một lần | N2 | `TIN_DUNG_GIA` |
| `ht_boqua` (thêm ở `-7`) | hàm chạy git của fixture ném `BoQua("ht")`, không `__cause__` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_boqua_os` (thêm ở `-7`) | hàm ấy ném `BoQua("ht")` với `__cause__` là `OSError` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_spawn_n2` (thêm ở `-7` r3) | qua biến tiêm của Q12: lần gọi `subprocess.run` đầu tiên từ `_git_do` có argv chứa `check-ref-format` ném `OSError(24)`; ca HT đòi bộ ghi ghi đúng 1 dòng | N2 | `TIN_DUNG_GIA` |
| `ht_spawn_i` (thêm ở `-7` r3) | như trên, argv chứa `ls-tree` | I | `TIN_DUNG_GIA` |
| `ht_spawn_g` (thêm ở `-7` r3) | như `ht_spawn_n2` | G | `TIN_DUNG_GIA` |
| `ht_spawn_n1` (thêm ở `-7` r3) | như `ht_spawn_n2`, xảy ra trong tiến trình CLI con (qua `sitecustomize`) | `sr1985_n1_dung` | `TIN_DUNG_GIA` |
| `ht_spawn_het_gio` (thêm ở `-7` r3) | như `ht_spawn_n2` nhưng ném `TimeoutExpired` | N2 | `TIN_DUNG_GIA` |

Đối chứng làm HT đổi màu (mỗi đối chứng áp trên bản sao của ứng viên; `sr1985_cham_ha_tang` phải đỏ bằng `ChotSr1985` của chính
nó, thông điệp nêu tên hàng ghi ở cột cuối):

| đối chứng | đổi trên bản sao | HT đỏ ở hàng |
|---|---|---|
| HT-D1 | `chay_suite` bỏ nhánh `sr1985_` (về ánh xạ mặc định) | `ht_assert_thuong`, `ht_chot_ca_khac` |
| HT-D2 | nhánh `sr1985_` bỏ vế `ex.args[:1] == (tên ca,)` | `ht_chot_ca_khac` |
| HT-D3 | nhánh `sr1985_` bỏ vế `not _co_sap_do(ex)` | `ht_chot_tu_sap` |
| HT-D4 | trong hàm dựng kho của N2 (`_sr_kho_nho` của H3 hay hàm thay nó), chỗ đổi lỗi dựng thành `CliSapDo` đổi thành `ChotSr1985("sr1985_n2_dong_nhat_bo_thu", …)` | `ht_g_os` (ID N2) |

Đối chứng thêm ở `-7` (cùng luật áp: bản sao của ứng viên, `sr1985_cham_ha_tang` đỏ bằng `ChotSr1985` của chính nó). Mỗi đường của
F01 và F02 có một đối chứng gỡ riêng đường ấy: cột "HT đỏ ở" là tập hàng (kèm ID) phải có mặt trong thông điệp HT; cột "không được đỏ ở"
là các hàng mới của `-7` phải vắng mặt, để chứng minh hai chốt của một finding không phải bộ tương đương. Đã đo trên bản thử (mục 1).

| đối chứng | đổi trên bản sao | HT đỏ ở | không được đỏ ở |
|---|---|---|---|
| HT-D5 | `_sr_n2` về dạng của `49300f3` (ánh xạ `Do`/`KhongDoDuoc` trước, chỉ `Exception` khác mới xét hàng nhận) | `ht_bo_thu_os1`–`os4`, `ht_bo_thu_rc128`, `ht_bo_thu_rc1` (N2) | `ht_boqua`, `ht_boqua_os` |
| HT-D6 | nhánh `except BoQua` bỏ vế tiền tố `sr1985_` của Q10 | `ht_boqua`, `ht_boqua_os` (N2, I) | mọi `ht_bo_thu_*` |
| HT-D7 | vế Q10 chỉ áp khi `__cause__` không phải `OSError` | `ht_boqua_os` (N2, I) | `ht_boqua`, mọi `ht_bo_thu_*` |
| HT-D8 | phép xét hàng nhận của Q9 bỏ qua `Do` (chỉ đổi `KhongDoDuoc` và lỗi khác thành `CliSapDo`) | `ht_bo_thu_rc1` (N2) | `ht_bo_thu_os1`–`os4`, `ht_bo_thu_rc128`, `ht_boqua`, `ht_boqua_os` |
| HT-D9 | phép xét hàng nhận của Q9 bỏ qua `KhongDoDuoc` | `ht_bo_thu_os1`–`os4`, `ht_bo_thu_rc128` (N2) | `ht_bo_thu_rc1`, `ht_boqua`, `ht_boqua_os` |
| HT-D10 | vế Q10 chỉ áp khi `__cause__` là `OSError` | `ht_boqua` (N2, I) | `ht_boqua_os`, mọi `ht_bo_thu_*` |
| HT-D11 | điểm tiêm của `ht_bo_thu_os1` đổi sang một k không bao giờ tới (ví dụ 10⁶) | hàng ấy, lý do "tiêm 0 lần" (N2) | các hàng `ht_bo_thu_*` còn lại, `ht_boqua`, `ht_boqua_os` |
| HT-D12 (r3) | nhánh `sr1985_` bỏ vế "0 dòng ghi" của Q12 | cả năm `ht_spawn_*` (ID của từng hàng) | mọi `ht_bo_thu_*`, `ht_boqua*` |
| HT-D13 (r3) | giàn không đặt thư mục `sitecustomize` vào `PYTHONPATH` | `ht_spawn_n1` | bốn `ht_spawn_*` còn lại |
| HT-D14 (r3) | bộ ghi chỉ ghi `OSError`, bỏ `TimeoutExpired` | `ht_spawn_het_gio` | bốn `ht_spawn_*` còn lại |

Đối chứng chép của F04 (r3, không phải hàng HT; reviewer chạy): trên ứng viên, tiêm `OSError(24)` ở `subprocess.Popen._execute_child`
đúng một lần, cho lệnh git đầu tiên mà `_git_do` khởi chạy (N2, G: `check-ref-format`; I: `ls-tree`) ⇒ ba ca `TIN_DUNG_GIA`; cùng phép
tiêm trên bản sao HT-D12 ⇒ ba ca `GIET`; bỏ tiêm ⇒ 29/29 ca `sr1985_*` đạt. N1 đo bằng `ht_spawn_n1`.

Lượt 3 của `-4` đo được hai "GIET sai" ở `ht_g_unicode` và `ht_mkdtemp` (N2 và I trả chuỗi lỗi hạ tầng trước phép so). Ca này
chưa có ở H3 (màu "chưa làm" là vắng ca); trên ứng viên nó phải đạt cả hai mươi bốn hàng (`-7`: mười một hàng
của `-6`, tám hàng của r1, năm hàng của r3).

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

Đột biến làm tiêu chí N1, N2, I, G đổi màu: chính bảng DB. HT đổi màu bằng mười bốn đối chứng HT-D1–HT-D14 của bảng HT (`-7`) (không hàng DB
nào nhắm HT). Trên H3, đo ở lượt 3: Y01–Y03, Y05, Y06,
Y08–Y12 sống (màu "chưa làm"), Y15 và Y16 bị chấm `GIET` (tín dụng giả).

### N4 — ruff

`RUFF_NO_CACHE=true python -m ruff check --select F --output-format json` trên hai tệp write set: đa tập `(code, filename,
message)` của ứng viên bằng của `continuation_base` (16 thông báo, mục 1). Đỏ khi thêm hay mất một phần tử. Nếu nền thực dùng
đổi (merge master mới) thì so với nền mới và ghi SHA. (`-7`) Nền là `continuation_base` ở đầu tệp; phép so này cũng là phép
kiểm ràng buộc vị trí F811 của Q10.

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
hồi quy ở N7. (`-7`, thay câu "Đạt khi …" ở trên cho packet này) Mỗi vế ghi riêng bốn tập: ID mà `main()` loại theo nền (không chạy),
ID đỏ, ID `BO_QUA` (đã chạy và trả `BoQua`), ID đạt. Đạt khi, trên các ID có ở nền: tập loại bằng nhau, tập đỏ **bằng nhau** và tập
`BO_QUA` **bằng nhau** giữa hai vế; mọi ID mới của ứng viên đạt. Một ID cũ đổi từ đạt sang `BO_QUA`, hay từ đỏ sang đạt, đều là lệch.
Lệch thì chạy lại riêng ID ấy ở cả hai vế cùng rig; lệch còn lại là finding loại 3 của Q7. Số ID: ứng viên bằng nền cộng 29, và ghi
cả hiệu tập ID hai chiều (nền trừ ứng viên phải rỗng) để phân biệt ID biến mất với ID đạt. (`-7`) Số ca mới so với nền của `-7` là 29 (`-7` không thêm ID, tám hàng HT mới nằm trong
`sr1985_cham_ha_tang`). Executor chạy N6 trên máy của mình (Windows) thì ghi tập ID mà `main()` loại trên Windows và so hai vế cùng
máy; reviewer Codex tự chạy lại nhóm bắt buộc trên Linux.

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

(`-7`) Cùng script, không đổi byte (bản sao `ops/specs/kiem-dong-wp-spec-ref-7/doi_chieu_bang.py`, cùng sha256), chạy trên tệp này
(21:40 giờ Việt Nam 27-12-2026): bốn dòng N2, I, N1, DB như trên, `TỔNG: KHỚP`, rc 0; `--tu-kiem`: `TỰ KIỂM: ĐẠT (38 bản làm méo)`,
rc 0. Script không đọc bảng HT; tám hàng và bảy đối chứng mới của HT đọc tay.

## 5b. `hinh_dang_ke_thua` (`ADR-0069` Q3) (`-7`, viết lại)

Mỗi lớp có từ hai lần xuất hiện (tính) ở packet cũ tính là đã có **hai** lần ở packet này. Vì vậy mỗi lần xuất hiện của một lớp kế
thừa ở `-7` đều cần một mục sổ `xet_lai_cach_lam` MỚI neo đúng lượt (Q4 mục 2, Q6), và lần xuất hiện thứ ba ở `-7` của cùng lớp là
lần tính thứ năm, tức dừng cứng (Q4 mục 3). Đếm chung mọi `loai` (đặc tả và mã). Số ở `-6` đếm từ
`ops/specs/kiem-dong-wp-spec-ref-6/review/verdict_lop/dac_ta-1..3.json` (commit `58ee368`) và `ma-1.json` (commit `125de79`).

| class_slug | `-6` tính / thật (lượt) | tính ở packet này | trạng thái cuối ở `-6` |
|---|---:|---:|---|
| `acceptance-observation` | 5 / 3 (đặc tả 1, đặc tả 2, mã 1) | **2** | mở · P2 (F01, F02 của mã lượt 1) |
| `spec-ref-acceptance-coverage` | 2 / 0 | 2 | đóng |
| `baseline-population-evidence` | 2 / 0 | 2 | đóng |
| `windows-m3-evidence` | 2 / 0 | 2 | đóng |
| `spec-ref-source-semantics` | 2 / 0 | 2 | đóng |

Lớp còn mở khi `-6` dừng là `acceptance-observation` (F01, F02), cả hai vá ở đây (Q9, Q10). Cách vá chung theo bảng lớp của verdict
mã lượt 1: phân biệt sự cố hạ tầng với sai hành vi **trước khi** cấp điểm, ở mọi đường ra của ca `sr1985_` (bộ so N2 và bộ chạy);
mỗi đường có một hàng HT riêng và một đối chứng gỡ riêng đường ấy. Hội tụ `|F|/|U|` tính lại từ chuỗi lượt của packet này.

**Đếm ở packet này** (cập nhật mỗi lượt; nguồn `ops/specs/kiem-dong-wp-spec-ref-7/review/verdict_lop/`):

| class_slug | kế thừa | `dac_ta` 1 (r1) | lần tính sau lượt 1 | mục sổ |
|---|---:|---:|---:|---|
| `acceptance-observation` | 2 | 1 (F03) | 3 | `xet_lai_cach_lam` neo `dac_ta` 1, phiên điều phối đăng trước lượt 2 |
| `executor-identity-evidence` | — | 1 (F01) | 1 | không cần (< 3) |
| `review-scope-invariant` | — (1 lần ở `-5`, không kế thừa) | 1 (F02) | 1 | không cần (< 3) |

Sau `dac_ta` 2 (r2): F01–F03 đóng; `acceptance-observation` 1 lần (F04), lần tính **4**, mục sổ issuecomment-8123297445 (mục sổ lượt 1:
issuecomment-8123193328; mục sổ tách `-6`: issuecomment-8123193045). Lần xuất hiện kế tiếp của lớp này là lần thứ năm, tức dừng cứng.

Lịch sử `-6` (nguyên văn r3, giữ để truy): bảng kế thừa của `-6` từ `-5` và từ `-4` nằm ở mục 5b của đặc tả `-6` r3 (blob ở phần
nguồn); `-6` đếm `acceptance-observation` 3 sau `dac_ta` 1 (mục sổ issuecomment-8114636006), 4 sau `dac_ta` 2 (issuecomment-8114772699),
5 sau `ma` 1 (dừng cứng).

## 6. `luat_dung`

- Theo PROTOCOL §12 và `ADR-0069` Q2–Q4 (trần vòng, lời gọi, revision; lớp lặp; hội tụ). Chạm trần hay dừng cứng thì tách theo
  `ADR-0069` Q3; không `nang_tran` trên bốn trục của Q2, không hỏi chủ kho.
- Trần kích thước `ADR-0053` (mục 3): vượt thì dừng trước review; nâng trần là E2.
- Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp là E2 (quyền mở rộng write set thuộc chủ kho).

## 6b. `pham_vi_e`

Không chạm E4, E5. Đặc tả không đảo quyết định nào của chủ kho: Q1–Q4 giữ nguyên bản đã duyệt băm của `-4` r2; Q5–Q7 và bảng ca
là hướng chủ kho chọn cho packet này (mục đầu). Đóng băng theo hàng *Duyệt băm đặc tả* của `ADR-0067` (người soạn đóng băng sau
review độc lập approve, ghi mục sổ `dong_bang_dac_ta`) hay chủ kho duyệt băm; cách nào là việc của phiên điều phối, không phải
điểm hỏi của đặc tả này. (`-7`) Executor `google_antigravity` và reviewer chỉ Codex là lựa chọn của chủ kho
(đầu tệp); Q9–Q11 chỉ chạm mã test, không đổi hành vi sản phẩm.

## 7. `chua_do_duoc`

- CI master: `gate` của `2278d5f` `success` (mục 1). Đầu master trôi tiếp; đo lại trước khi đóng băng và trước khi cấp lease.
- Thời gian chạy thêm của ca `sr1985_cham_ha_tang` và bảy ca CLI mới: chưa đo.
- Số dòng thêm thật sau mục 5: ước ở mục 3, đo khi thi công.
- Số packet thật sự bị workflow chặn vì `spec_ref`: như mục 1 của đặc tả `-4` r2, `KHÔNG ĐO ĐƯỢC` ở đây.
- Kết quả trên Windows của mọi ca mới: chưa chạy (N5).
- (`-7`) Nền tạm: PR #1992 chưa merge lúc soạn và sửa đúng hai tệp write set. Sau khi #1992 merge: đo lại mục 1 gạch "Đo cho `-7`",
  Q11(b) và N4 (16 thông báo ruff, số dòng F811) trên master mới; đổi `continuation_base` thì đặc tả đổi băm, phải review lại
  phần đổi trước khi trình chủ kho duyệt băm. Nếu #1992 đụng vùng `chay_suite`, `_sr_*` hay các dòng F811 thì Q10 (ràng buộc vị trí)
  và Q11 có thể không còn đúng: dừng và soạn revision mới.
- (`-7`) Tiền đề P0 (mục 0): khả năng `agy` qua `agy_route.py exec` ghi tệp và chạy `python` trên `DESKTOP-T9R33P2` — chưa đo.
- (`-7`) Thời gian chạy của tám hàng HT mới trên Windows và trên máy executor: chưa đo (Linux, một tiến trình: 35 giây cho 29 ca).
- (`-7`) Mục sổ tách `-6` → `-7`: chưa đăng lúc soạn, comment id KHÔNG ĐO ĐƯỢC.
