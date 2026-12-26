tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-SPEC-REF-2
packet_id: kiem-dong-wp-spec-ref-2
revision: 3
packet_issue: 1985
review_class: sensitive
continuation_base: 208b803df8d413d38f8573ee4e435879140b2f1f
windows: required
trang_thai: nhap
---

# kiem-dong-wp-spec-ref-2 r3 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1985. Chủ kho mở packet ngày 26-12-2026 trong phiên
`session_015Gtxrcf3umP9p6Gtbm8ooN` ("Đồng ý, mở packet theo đề xuất").

**Kế nhiệm.** Packet `kiem-dong-wp-spec-ref` dừng sau ba lượt review đặc tả (Codex `77f762c`, Antigravity `e8ce1a7` và
`729a833`, verdict ở nhánh `ops/kiem-dong-wp-spec-ref-spec-r1` commit `7937c91`): tín hiệu hội tụ |F|/|U| là 0/5 rồi 2/5,
hai chuyển tiếp liên tiếp dưới 50%, nên dừng cứng theo `ADR-0069` Q4 mục 4 và tách theo Q3 mục 2. Packet này giữ nguyên
mục tiêu, Q1–Q4 và write set; nó đổi **cách viết `nghiem_thu`** (mục 5), là chỗ ba lớp còn mở cùng sinh ra.

## 1. Phép đo nền (master `208b803`, đo 26-12-2026)

- `ops/kiem_dong_wp_gate.py`, hàm `doc_dac_ta`: lease có khoá `spec_ref` thì giá trị phải khớp
  `(refs/heads/[^\s@:\\]+)@([0-9a-f]{40})` và `git check-ref-format` nhận phần ref; sai ⇒ `Do("spec_ref_sai")`. Có
  `spec_sha256_required` khác `spec_hash` ⇒ `Do("spec_hash_lech")`. Sau đó đọc blob `<OID>:<spec_path>` và đòi sha256 bằng
  `spec_hash`.
- `.claude/dev/packet_loop.py`, `cmd_kiem_dong_wp`: **không** đọc `spec_ref`, `spec_sha256_required` hay byte đặc tả. Cùng một
  packet, cổng chạy tay trả `ĐÓNG ĐƯỢC WP` còn workflow `ops-kiem-dong-wp` mở lại Issue.
- Ca thật: #1554, lease cuối `wp1554-r5-g1-claude` ghi `spec_ref: 'ops/wp1554-spec @ 3c6b4b7…, blob 841b7a7…'`.
  `kiem-dong-wp` của `724e8ec` ⇒ rc 0; workflow run 51961466743 ⇒ `spec_ref_sai`, mở lại. Chủ kho miễn
  (issuecomment-8100318540), lần đóng sau ra `mien` (run 51990655734).
- Quy mô — **thống kê blob lịch sử, không phải gate**. Tập ref: `refs/remotes/origin/*` và `refs/tags/luu-tru/*` sau
  `git fetch --prune origin '+refs/heads/*:refs/remotes/origin/*' '+refs/tags/luu-tru/*:refs/tags/luu-tru/*'`; blob: mọi tệp
  `ops/leases/*.y*ml` ở đầu mỗi ref, khử trùng theo OID blob. Ba lần đo, ba snapshot:

  | Ai, khi nào | Ref / blob | Bộ đọc | Có `spec_ref` / sai dạng / số Issue | Blob không đọc được |
  |---|---|---|---|---|
  | phiên soạn, 26-12 ~18:40Z | 1627 / 1557 | regex dòng `^spec_ref:` rồi `fullmatch` regex Q1.3 | 853 / 425 / 100 | không đếm |
  | reviewer lượt 1 (Codex) | 1110 / 1205 | `doc_yaml` của bộ thu | 598 / 361 / 80 | 46 |
  | reviewer lượt 2 (Antigravity) | 1639 / 1558 | regex · `doc_yaml` | 853 / 425 / 100 · 878 / 429 / 102 | `doc_yaml`: 90 |

  Mọi con số trong đặc tả này về blob cũ đều chỉ mang nghĩa của bảng trên. Các số đó không phải số packet bị chặn:
  workflow chỉ đọc lease cuối do `tim_lease` chọn, nên số packet thật sự bị chặn là `KHÔNG ĐO ĐƯỢC` ở đặc tả này. Điều chắc chắn
  là có ít nhất một ca thật (#1554). Packet này không đổi hành vi workflow.

## 2. Quyết định

- **Q1. Một hàm, luật chép đúng bộ thu.** Thêm vào `packet_loop.py` hàm `_kiem_spec_ref(root, ls) -> str | None`. Trả `None`
  khi lease **không có khoá** `spec_ref` (khác bộ thu, vốn vẫn đọc đặc tả theo head/lease/master: ngoại lệ này cố ý, vì cổng tay
  không có head để dò; ghi rõ ở đây để không ai đọc thành "tương đương hoàn toàn"). Có khoá thì kiểm **theo đúng thứ tự** của
  `doc_dac_ta` và `doc_blob` trong `ops/kiem_dong_wp_gate.py` tại `continuation_base`, dừng ở vế đầu tiên hỏng:
  1. `spec_hash`: `type(v) is str` và `re.fullmatch(r"[0-9a-f]{64}", v)` (như `_khop` của bộ thu; chữ hoa, `\n` cuối là sai);
     không ⇒ `KHÔNG ĐO ĐƯỢC`.
  2. `spec_path` là chuỗi, bằng chính nó sau `strip()`, và qua `_duong_sach` (không `\`, không ký tự `\x00–\x1f`, `\x7f–\x9f`,
     không thành phần `""`, `.`, `..`); không ⇒ `KHÔNG ĐO ĐƯỢC`.
  3. `spec_ref` là chuỗi (khoá có mà giá trị `null` hay không phải chuỗi là sai), `fullmatch`
     `(refs/heads/[^\s@:\\]+)@([0-9a-f]{40})`, và `git check-ref-format <phần ref>` trả 0; rc 1 ⇒ sai; rc khác ⇒ `KHÔNG ĐO ĐƯỢC`.
     Sai ⇒ lý do `spec_ref_sai`.
  4. Khoá `spec_sha256_required` vắng thì đạt; có thì phải `== spec_hash` (giá trị `null` là khác) ⇒ không thì `spec_hash_lech`.
  5. Đọc nguồn **duy nhất** là OID ghim, không rơi về HEAD, commit lease hay master: `git cat-file -t <OID>` phải là `commit`
     (tree, blob, tag, vắng ⇒ `KHÔNG ĐO ĐƯỢC`); `git --literal-pathspecs ls-tree -z <OID> -- <spec_path>` phải ra đúng một mục mode
     `100644` hoặc `100755` kiểu `blob` (symlink `120000`, thư mục `040000`, gitlink `160000`, vắng, hơn một mục ⇒ `KHÔNG ĐO
     ĐƯỢC`); `git cat-file blob <oid blob>` đọc byte. **Mọi lệnh git ở bước 3 và 5 trả rc ngoài tập đã nêu (kể cả rc âm do
     timeout của `_git_do`) ⇒ `KHÔNG ĐO ĐƯỢC`**; cấm băm `stdout` của một lệnh hỏng. sha256 của byte blob phải bằng
     `spec_hash`, lệch ⇒ `spec_hash_lech`.
  Ref không cần còn tồn tại trên máy chủ (bộ thu cũng không đòi). Dòng lý do trả về chứa đúng mã của bộ thu (`spec_ref_sai`,
  `spec_hash_lech`) hoặc mở đầu `KHÔNG ĐO ĐƯỢC`, để người đọc đối chiếu được với kết luận của workflow.
- **Q2. Vào D4.** `cmd_kiem_dong_wp` gọi `_kiem_spec_ref` trong khối `if not sai:` của D4, **độc lập** với phép kiểm lease D4 cũ (cả hai lỗi cùng in được); lý do khác `None` ⇒ thêm một dòng `THIẾU` mở đầu
  `D4 spec_ref:`. Không thêm mã mốc mới, nên `MIEN_MA_D`, ADR-0060 và PROTOCOL §20 không đổi; `mien_cong: <merge> D4 — …` miễn
  được như mọi dòng D4 khác.
- **Q3. Bộ thu không đổi hành vi.** `ops/kiem_dong_wp_gate.py` giữ `doc_dac_ta` như cũ (nó chạy trước cổng và cần byte đặc tả
  cho bước sau). Không sửa workflow.
- **Q4. Không chuyển tiếp, không hồi tố.** Các blob cũ sai dạng (bảng mục 1) không được sửa. Packet cũ đóng khi `spec_ref` sai dạng thì dùng
  đường đã có: `mien_cong … D4` cho cổng, `mien_buoc: #N mo_lai_wp` cho workflow.

## 3. `write_set`

1. `.claude/dev/packet_loop.py`
2. `.claude/dev/packet_loop_test.py`

Trần: tổng dòng thêm của hai tệp ≤ 450 so với `continuation_base`. Đây là trần `sensitive` của ADR-0053, không nâng. Executor
thấy sắp vượt (bảng nghiệm thu dài) thì gom ca vào bảng tham số hoá; vẫn vượt thì dừng **trước** review và xin khối `nang_tran`.

## 4. `ngoai_pham_vi`

`ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_mo_lai.py`, `.github/workflows/*`, mọi tệp lease, mọi ADR và `docs/`,
`kiem-merge` (đã có `_spec_merge` riêng).

## 5. `nghiem_thu`

**Xét lại cách làm.** Bản trước liệt kê từng ca test kèm cách dựng fixture; mỗi lượt review tìm ra một cách dựng không
giết được đột biến trên một nền (ví dụ `ls-tree` của Git cho Windows không thấy mục literal chứa `\`). Spec không đo được
những điều ấy, chỉ mã chạy mới đo được. Bản này đặt **tiêu chí đo**, để executor dựng ca và **nộp bằng chứng đo**; reviewer
mã kiểm bằng chứng ấy.

- **N1 — danh mục chốt, lập TRƯỚC khi đo, mỗi điều kiện con độc lập một hàng.** Executor nộp bảng chốt trước khi viết
  đột biến. Không gộp hai điều kiện độc lập vào một hàng chỉ vì chúng chung một bước Q1. Mỗi hàng có **chiều bác** (giá
  trị phải bị bác) và, khi điều kiện có tập giá trị nhận, **chiều nhận**. Danh mục tối thiểu, từng dòng là một hàng:
  - `spec_hash`: kiểu chuỗi · neo đầu và cuối (`fullmatch`, đầu vào thêm `\n`) · chữ thường · đúng 64 ký tự.
  - `spec_path`: kiểu chuỗi · `strip` · từng vế `_duong_sach` (`\`, ký tự điều khiển C0, `\x7f`, C1, thành phần `""`,
    `.`, `..`) · nghĩa literal của `--literal-pathspecs` (đường dẫn `:(literal)…`, có ký tự glob).
  - `spec_ref`: kiểu chuỗi · neo đầu và cuối · tiền tố `refs/heads/` (bác `refs/tags/…`) · **từng** phần tử của lớp cấm
    `[^\s@:\\]`: `@`, `:`, `\`, khoảng trắng ASCII, khoảng trắng Unicode (vd U+00A0) · dấu tách `@` · OID chữ thường ·
    OID đúng 40 ký tự (bác 39, 41) · `check-ref-format` rc 0 / rc 1 / rc khác.
  - `spec_sha256_required`: vắng · `null` · khác · bằng.
  - nguồn: kiểu `commit` (bác tree, blob, tag, vắng) · không rơi về HEAD, commit lease hay master · từng mode nhận
    (`100644`, `100755`) · mode bác (`120000`, `040000`, `160000`) · đúng một mục · rc của `cat-file -t`, `ls-tree`,
    `cat-file blob` khác 0 với stdout **hợp lệ** đi kèm · **phép so sha256 cuối** (blob thật, băm khác).
  - Q2: vắng khoá ⇒ `None` · gọi trong D4 độc lập lỗi lease.
  - thứ tự giữa hai bước liền kề khi hai bước cho kết luận khác nhau.
- **N2 — mỗi đột biến một hồ sơ đủ năm phần, trên hai nền.** Mỗi hàng của N1 có ít nhất một đột biến **nới** (gỡ đúng
  điều kiện ấy, giữ nguyên mọi điều kiện khác) và, với hàng chiều nhận, một đột biến **siết** (vd chỉ nhận `100644`). Hồ sơ
  mỗi đột biến ghi: (1) ca đích có tên; (2) kết quả dự kiến của ca đích trên bản gốc và trên đột biến; (3) assertion phân
  biệt; (4) **một ca đối chứng ngoài đích** vẫn xanh dưới đột biến, để thấy đột biến không làm hỏng cả đường nhận hay đường
  bác; (5) kết quả đo trên Linux và trên Windows, kèm lệnh tái lập. Khi kết luận D4 của điều kiện bị một chốt sau che
  (vd bỏ `:` khỏi lớp cấm thì `check-ref-format` vẫn bác), assertion phân biệt được phép là **quan sát trung gian tái lập
  được**, như spy chuyển tiếp nguyên trạng trên `_git_do` khẳng định git **không** được gọi với đầu vào phải bị regex bác.
  Không tính là giết: ngoại lệ chưa bắt trong D4 (`TypeError`, `AttributeError`…), rc khác 0 và 12, chết trước D4. Nền
  nào không dựng được ca giết thì ghi `KHÔNG ĐO ĐƯỢC` kèm lý do đo được; hàng ấy không tính đạt và trình chủ kho quyết.
- **N3 — hành vi quan sát.** Mỗi ca đòi: rc của `cmd_kiem_dong_wp`; stdout có `ĐÓNG ĐƯỢC WP` khi và chỉ khi rc 0; stderr
  có `CHƯA ĐÓNG ĐƯỢC WP: thiếu …` khi rc 12; **toàn bộ** các dòng `D4 …` (so dạng đã gộp khoảng trắng, đúng số dòng, đúng
  mã); mọi mốc khác D4 đạt. Phải có các ca: lease không khoá `spec_ref` (rc 0); chuỗi `spec_ref` thật của #1554
  (`spec_ref_sai`); lease hợp lệ với HEAD kho tạm chứa bản khác (rc 0); **lỗi kép** (lease chưa hết hạn và `spec_ref`
  sai) đòi đúng hai dòng `THIẾU D4 lease:` và `THIẾU D4 spec_ref:`, kèm hai đối chứng chỉ một lỗi; miễn `mien_cong … D4`
  đúng trên lỗi kép đòi rc 0, đúng hai dòng `MIỄN D4 …`, `CÓ MIỄN: D4`; miễn sai neo và miễn sai tác giả, mỗi ca riêng,
  đòi rc 12, hai dòng `THIẾU D4 …`, không dòng `MIỄN`.
- **N3b — đồng nhất với bộ thu.** Ma trận gọi độc lập `doc_dac_ta(root, ls, lease_oid, "", master)` của
  `ops/kiem_dong_wp_gate.py` và `_kiem_spec_ref(root, ls)` trên cùng kho tạm, mọi hàng có khoá `spec_ref` phải cùng kết
  luận (`Do(spec_ref_sai)`↔`spec_ref_sai`, `Do(spec_hash_lech)`↔`spec_hash_lech`, `KhongDoDuoc`↔`KHÔNG ĐO ĐƯỢC`,
  byte↔`None`). Chỉ loại khỏi ma trận lần chạy **tiêm lỗi git không dựng được bằng git thật** (rc lạ, timeout); ca bọc hay
  theo dõi `_git_do` mà chuyển tiếp nguyên kết quả vẫn phải đối chiếu. Ma trận **không rỗng** và có ít nhất một hàng cho
  mỗi kết luận trong bốn kết luận trên, dựng bằng git thật, và mỗi hàng N1 dựng được bằng git thật có ít nhất
  một hàng ma trận (riêng phép so sha256 cuối phải có hàng blob thật sai băm). Đột biến làm lệch một hàng phải làm ca ĐỎ.
- **N4 — ruff.** `python -m ruff check --select F --output-format json` trên hai tệp: đa tập `(code, filename, message)`
  của ứng viên bằng của `continuation_base`.
- **N5 — Windows.** Theo nguyên văn `ADR-0060` M3(a)–(c) và M4; spec này không diễn giải lại. Riêng: bảng N2 phải có cột
  Windows đo trên máy Windows thật, và mọi ca mới của packet đều là ca bắt buộc.

`full_mutant_audit` (ADR-0060 M9) bắt buộc trước merge vì diff chạm `.claude/dev/**`, trừ khi chủ kho miễn.

## 5b. `hinh_dang_ke_thua` (`ADR-0069` Q3)

Mỗi lớp dưới đây tính là đã có **hai** lần xuất hiện ở packet này; lần xuất hiện kế tiếp cần mục sổ `xet_lai_cach_lam`
mới, lần thứ ba ở đây là lần thứ năm và là dừng cứng.

| class_slug | lần ở packet cũ | trạng thái cuối ở packet cũ |
|---|---|---|
| `spec-ref-acceptance-coverage` | 3 | mở, P2 (F03, F07) |
| `acceptance-observation` | 3 | mở, P3 (F04) |
| `windows-m3-evidence` | 3 | mở, P2 (F05) |
| `spec-ref-source-semantics` | 2 | đóng ở lượt 3 |
| `baseline-population-evidence` | 2 | đóng ở lượt 3 |

## 6. `luat_dung`

Theo PROTOCOL §12 và `ADR-0069`. Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp thì dừng và hỏi.

## 7. `chua_do_duoc`

- Thời gian chạy thêm của `packet_loop_test.py`: chưa đo.
- Reviewer lượt 1 đã quét: không fixture `kiem-dong-wp` hiện có nào mang `spec_ref` (`_d1106_kho`, các ca D2b, `_mdw_ca`). Executor
  đo lại trên `continuation_base`; thấy ca nào đổi kết quả thì dừng và báo trước khi sửa fixture.
- Số packet thật sự bị workflow chặn vì `spec_ref` (mục 1).
