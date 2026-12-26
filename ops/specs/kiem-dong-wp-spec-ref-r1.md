tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-SPEC-REF
packet_id: kiem-dong-wp-spec-ref
revision: 1
packet_issue: 1985
review_class: sensitive
continuation_base: 208b803df8d413d38f8573ee4e435879140b2f1f
windows: required
trang_thai: nhap
---

# kiem-dong-wp-spec-ref r1 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1985. Chủ kho mở packet ngày 26-12-2026 trong phiên
`session_015Gtxrcf3umP9p6Gtbm8ooN` ("Đồng ý, mở packet theo đề xuất").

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
- Quy mô (đo 26-12-2026 bởi phiên soạn, bộ đọc regex dòng `spec_ref:` qua `git cat-file --batch`, tập ref cục bộ sau
  `git fetch --prune origin '+refs/heads/*:refs/remotes/origin/*' '+refs/tags/luu-tru/*:refs/tags/luu-tru/*'`): 1627 ref, 1557 blob
  lease phân biệt, 853 blob có khoá `spec_ref`, 425 blob không khớp dạng, 100 số `packet_issue`. Reviewer lượt 1 đo trên snapshot
  khác (1110 ref, bộ đọc `doc_yaml`) ra 598 / 361 / 80. Hai số chỉ là **thống kê blob lịch sử**, không phải số packet bị chặn:
  workflow chỉ đọc lease cuối do `tim_lease` chọn, nên số packet thật sự bị chặn là `KHÔNG ĐO ĐƯỢC` ở đặc tả này. Điều chắc chắn
  là có ít nhất một ca thật (#1554). Packet này không đổi hành vi workflow.

## 2. Quyết định

- **Q1. Một hàm, luật chép đúng bộ thu.** Thêm vào `packet_loop.py` hàm `_kiem_spec_ref(root, ls) -> str | None`. Trả `None`
  khi lease **không có khoá** `spec_ref` (khác bộ thu, vốn vẫn đọc đặc tả theo head/lease/master: ngoại lệ này cố ý, vì cổng tay
  không có head để dò; ghi rõ ở đây để không ai đọc thành "tương đương hoàn toàn"). Có khoá thì kiểm **theo đúng thứ tự** của
  `doc_dac_ta` và `doc_blob` trong `ops/kiem_dong_wp_gate.py` tại `continuation_base`, dừng ở vế đầu tiên hỏng:
  1. `spec_hash` là chuỗi khớp `[0-9a-f]{64}`; không ⇒ `KHÔNG ĐO ĐƯỢC`.
  2. `spec_path` là chuỗi, bằng chính nó sau `strip()`, và qua `_duong_sach` (không `\`, không ký tự `\x00–\x1f`, `\x7f–\x9f`,
     không thành phần `""`, `.`, `..`); không ⇒ `KHÔNG ĐO ĐƯỢC`.
  3. `spec_ref` là chuỗi (khoá có mà giá trị `null` hay không phải chuỗi là sai), `fullmatch`
     `(refs/heads/[^\s@:\\]+)@([0-9a-f]{40})`, và `git check-ref-format <phần ref>` trả 0; rc 1 ⇒ sai; rc khác ⇒ `KHÔNG ĐO ĐƯỢC`.
     Sai ⇒ lý do `spec_ref_sai`.
  4. Khoá `spec_sha256_required` vắng thì đạt; có thì phải `== spec_hash` (giá trị `null` là khác) ⇒ không thì `spec_hash_lech`.
  5. Đọc nguồn **duy nhất** là OID ghim, không rơi về HEAD, commit lease hay master: `git cat-file -t <OID>` phải là `commit`
     (tree, blob, tag, vắng ⇒ `KHÔNG ĐO ĐƯỢC`); `git --literal-pathspecs ls-tree -z <OID> -- <spec_path>` phải ra đúng một mục mode
     `100644` hoặc `100755` kiểu `blob` (symlink `120000`, thư mục, vắng ⇒ `KHÔNG ĐO ĐƯỢC`); sha256 của byte blob phải bằng
     `spec_hash`, lệch ⇒ `spec_hash_lech`.
  Ref không cần còn tồn tại trên máy chủ (bộ thu cũng không đòi). Dòng lý do trả về chứa đúng mã của bộ thu (`spec_ref_sai`,
  `spec_hash_lech`) hoặc mở đầu `KHÔNG ĐO ĐƯỢC`, để người đọc đối chiếu được với kết luận của workflow.
- **Q2. Vào D4.** `cmd_kiem_dong_wp` gọi `_kiem_spec_ref` trong khối `if not sai:` của D4, **độc lập** với phép kiểm lease D4 cũ (cả hai lỗi cùng in được); lý do khác `None` ⇒ thêm một dòng `THIẾU` mở đầu
  `D4 spec_ref:`. Không thêm mã mốc mới, nên `MIEN_MA_D`, ADR-0060 và PROTOCOL §20 không đổi; `mien_cong: <merge> D4 — …` miễn
  được như mọi dòng D4 khác.
- **Q3. Bộ thu không đổi hành vi.** `ops/kiem_dong_wp_gate.py` giữ `doc_dac_ta` như cũ (nó chạy trước cổng và cần byte đặc tả
  cho bước sau). Không sửa workflow.
- **Q4. Không chuyển tiếp, không hồi tố.** 425 blob cũ không được sửa. Packet cũ đóng khi `spec_ref` sai dạng thì dùng
  đường đã có: `mien_cong … D4` cho cổng, `mien_buoc: #N mo_lai_wp` cho workflow.

## 3. `write_set`

1. `.claude/dev/packet_loop.py`
2. `.claude/dev/packet_loop_test.py`

Trần: tổng dòng thêm của hai tệp ≤ 450 so với `continuation_base`.

## 4. `ngoai_pham_vi`

`ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_mo_lai.py`, `.github/workflows/*`, mọi tệp lease, mọi ADR và `docs/`,
`kiem-merge` (đã có `_spec_merge` riêng).

## 5. `nghiem_thu`

**Quy ước quan sát cho mọi ca.** Fixture nền là kho tạm của `_d1106_kho` cộng một lease **đầy đủ hợp lệ** (có `spec_hash`,
`spec_path`, `spec_ref` ghim một commit chứa đúng đặc tả), M8 hợp lệ, D2b và D5 đạt; mỗi ca chỉ làm hỏng **một** vế. Mỗi ca đòi
cùng lúc: rc (0 hoặc 12), dòng kết luận cuối (`ĐÓNG ĐƯỢC WP …` / `CHƯA ĐÓNG ĐƯỢC WP: thiếu …`), và với ca hỏng thì đúng một dòng
`D4 spec_ref:` chứa đúng mã lý do; so dòng sau khi gộp khoảng trắng liên tiếp (cổng in `THIẾU  D4` hai khoảng trắng). Ca nào chết
vì lỗi fixture hay trước D4 thì không tính đạt.

| Mã | Ca (một vế hỏng) | Mong đợi | Phản chứng |
|---|---|---|---|
| N1 | lease không có khoá `spec_ref`, thiếu cả `spec_hash`/`spec_path` như fixture cũ | rc 0, không dòng `spec_ref` | đột biến gọi kiểm cả khi vắng khoá ⇒ N1 ĐỎ |
| N2a | `spec_ref` văn bản tự do (chuỗi của #1554) | rc 12, `spec_ref_sai` | bỏ lời gọi `_kiem_spec_ref` ⇒ ĐỎ |
| N2b | `spec_ref: refs/heads/a..b@<OID đúng>` (qua regex, `check-ref-format` bác) | rc 12, `spec_ref_sai` | bỏ `check-ref-format` ⇒ ĐỎ |
| N2c | `spec_ref: null` | rc 12, `spec_ref_sai` | bỏ kiểm kiểu chuỗi ⇒ ĐỎ |
| N3 | lease hợp lệ; OID ghim chứa bản đúng, HEAD của kho tạm chứa bản **khác** | rc 0, `ĐÓNG ĐƯỢC WP` | đột biến đọc HEAD thay OID ⇒ ĐỎ |
| N4a | blob tại OID lệch băm | rc 12, `spec_hash_lech` | bỏ so băm blob ⇒ ĐỎ |
| N4b | `spec_sha256_required` khác `spec_hash` | rc 12, `spec_hash_lech` | bỏ so `spec_sha256_required` ⇒ ĐỎ |
| N4c | `spec_sha256_required: null` | rc 12, `spec_hash_lech` | đột biến coi `null` là vắng ⇒ ĐỎ |
| N5a | OID không có trong kho; HEAD có bản đúng | rc 12, `KHÔNG ĐO ĐƯỢC` | coi lỗi git là đạt, hoặc rơi về HEAD ⇒ ĐỎ |
| N5b | OID là **tree** chứa đúng đặc tả | rc 12, `KHÔNG ĐO ĐƯỢC` | bỏ kiểm kiểu `commit` ⇒ ĐỎ |
| N5c | tại OID, `spec_path` là symlink `120000` | rc 12, `KHÔNG ĐO ĐƯỢC` | bỏ kiểm mode ⇒ ĐỎ |
| N5d | `spec_path` bẩn (`ops/../x.md`, có `\`), và `spec_hash` không phải 64 hex | rc 12, `KHÔNG ĐO ĐƯỢC` (hai ca) | bỏ từng kiểm ⇒ ca tương ứng ĐỎ |
| N6 | lease N2a + `mien_cong: <merge_commit> D4 — …` của chủ kho | rc 0, `CÓ MIỄN: D4`, có `MIỄN D4 spec_ref:`, không còn `THIẾU D4` | cùng ca với miễn sai neo hay tác giả khác ⇒ rc 12 |
| N7 | **ma trận đối chiếu**: với từng lease của N1–N5, gọi độc lập `doc_dac_ta` của `ops/kiem_dong_wp_gate.py` (cùng `root`, `h` rỗng) và `_kiem_spec_ref` | mọi hàng có `spec_ref`: `Do(spec_ref_sai)` ↔ `spec_ref_sai`, `Do(spec_hash_lech)` ↔ `spec_hash_lech`, `KhongDoDuoc` ↔ `KHÔNG ĐO ĐƯỢC`, trả byte ↔ `None`; hàng N1 ghi là ngoại lệ đã khai ở Q1 | đột biến làm lệch một hàng bất kỳ ⇒ N7 ĐỎ |
| N8 | `python -m ruff check --select F` trên hai tệp: **danh sách** diagnostic (mã, tên) trên ứng viên bằng trên `continuation_base` | executor | — |
| N9 | Windows theo đúng ADR-0060 M3(a)–(c): một lệnh trên **một** máy Windows thật chạy `packet_loop_test.py` ở cả `continuation_base` lẫn ứng viên; giữ kết quả từng ID cả hai SHA; ca `BỎ QUA`/`not_run` liệt kê riêng, không tính đạt, và các ca N1–N7 không được ở trạng thái ấy; tập đỏ của ứng viên ⊆ tập đỏ của nền; ca đỏ thuộc write set ⇒ dừng, chủ kho quyết | phiên điều phối, Desktop hoặc ASUS | — |

`full_mutant_audit` (ADR-0060 M9) bắt buộc trước merge vì diff chạm `.claude/dev/**`, trừ khi chủ kho miễn.

## 6. `luat_dung`

Theo PROTOCOL §12 và `ADR-0069`. Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp thì dừng và hỏi.

## 7. `chua_do_duoc`

- Thời gian chạy thêm của `packet_loop_test.py`: chưa đo.
- Reviewer lượt 1 đã quét: không fixture `kiem-dong-wp` hiện có nào mang `spec_ref` (`_d1106_kho`, các ca D2b, `_mdw_ca`). Executor
  đo lại trên `continuation_base`; thấy ca nào đổi kết quả thì dừng và báo trước khi sửa fixture.
- Số packet thật sự bị workflow chặn vì `spec_ref` (mục 1).
