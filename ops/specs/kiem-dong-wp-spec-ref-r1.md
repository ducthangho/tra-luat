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

**Quy ước quan sát cho mọi ca.** Fixture nền là kho tạm của `_d1106_kho` cộng một lease **đầy đủ hợp lệ** (`spec_hash`,
`spec_path`, `spec_ref` ghim một commit chứa đúng đặc tả), M8 hợp lệ, D2b và D5 đạt. Mỗi ca đòi cùng lúc:
- rc của `cmd_kiem_dong_wp` (0 hoặc 12);
- **stdout**: có dòng `ĐÓNG ĐƯỢC WP …` khi rc 0, không có khi rc 12;
- **stderr**: dòng `CHƯA ĐÓNG ĐƯỢC WP: thiếu …` khi rc 12; số dòng `D4 spec_ref:` đúng như cột Mong đợi, mỗi dòng chứa đúng mã
  lý do; dòng `THIẾU`/`MIỄN` so sau khi gộp khoảng trắng liên tiếp (cổng in `THIẾU  D4`);
- mọi mốc khác D4 vẫn đạt (không dòng `THIẾU` nào khác), để ca không đỏ vì fixture hay vì chết trước D4.
Ca nào dựng đường dẫn đặc biệt thì dựng **cây thật** bằng `git mktree -z` (tên literal, kể cả `\`, khoảng trắng, ký tự điều
khiển) rồi `commit-tree`, để blob **có thật** tại đường dẫn ấy: đột biến bỏ một chốt phải dẫn tới **đọc được** blob đúng băm và
rc 0, nghĩa là ca ĐỎ, không phải rơi về "vắng". Ca lỗi git dựng bằng thay `_git_do` (tiền lệ trong tệp test) cho đúng một lệnh.

| Mã | Ca | Mong đợi | Đột biến phải làm ca ĐỎ |
|---|---|---|---|
| N1 | lease không có khoá `spec_ref`, thiếu cả `spec_hash`/`spec_path` như fixture cũ | rc 0, 0 dòng `spec_ref` | gọi kiểm cả khi vắng khoá |
| N2a | `spec_ref` văn bản tự do (chuỗi của #1554) | rc 12, 1 dòng `spec_ref_sai` | bỏ lời gọi `_kiem_spec_ref` |
| N2b | `spec_ref: refs/heads/a..b@<OID đúng>` (qua regex, `check-ref-format` rc 1) | rc 12, `spec_ref_sai` | bỏ `check-ref-format` |
| N2c | `spec_ref: null`; và `spec_ref: 123` | rc 12, `spec_ref_sai` (hai ca) | bỏ kiểm kiểu chuỗi |
| N2d | `check-ref-format` trả rc 128 (thay `_git_do`) | rc 12, `KHÔNG ĐO ĐƯỢC` | coi rc khác 1 là sai dạng, hay là đạt |
| N2e | `spec_ref: refs/heads/khong-ton-tai@<OID đúng>` (nhánh không có ở kho) | rc 0 | thêm đòi nhánh tồn tại |
| N3 | lease hợp lệ; OID ghim chứa bản đúng, HEAD của kho tạm chứa bản **khác** | rc 0 | đọc HEAD thay OID |
| N3b | như N3 nhưng tệp mode `100755` | rc 0 | bỏ `100755` khỏi tập mode nhận |
| N4a | blob tại OID lệch băm | rc 12, `spec_hash_lech` | bỏ so băm blob |
| N4b | `spec_sha256_required` khác `spec_hash` | rc 12, `spec_hash_lech` | bỏ so `spec_sha256_required` |
| N4c | `spec_sha256_required: null` | rc 12, `spec_hash_lech` | coi `null` là vắng |
| N5a | OID không có trong kho; HEAD có bản đúng | rc 12, `KHÔNG ĐO ĐƯỢC` | coi lỗi git là đạt, hay rơi về HEAD |
| N5b | OID là **tree** chứa đúng đặc tả | rc 12, `KHÔNG ĐO ĐƯỢC` | bỏ kiểm kiểu `commit` |
| N5c | tại OID, `spec_path` là symlink `120000` trỏ tới tệp đúng | rc 12, `KHÔNG ĐO ĐƯỢC` | bỏ kiểm mode |
| N5e | tại OID, `spec_path` là thư mục `040000`; và gitlink `160000` | rc 12, `KHÔNG ĐO ĐƯỢC` (hai ca) | nhận mọi mục `ls-tree` |
| N5f | `ls-tree` trả rc 128; và `cat-file blob` trả rc âm (thay `_git_do`) | rc 12, `KHÔNG ĐO ĐƯỢC` (hai ca) | băm `stdout` của lệnh hỏng |
| N5g | đường dẫn đặc biệt, mỗi ca **có blob thật đúng băm** dựng bằng `mktree -z`: `ops/../ops/specs/s.md`, `ops/specs/./s.md`, `ops/specs//s.md`, tên chứa `\`, `' s.md'` (vi phạm `strip`), tên chứa `\x01`, tên chứa `\x85` | rc 12, `KHÔNG ĐO ĐƯỢC` (bảy ca) | bỏ từng vế của `_duong_sach` hay `strip` ⇒ ca tương ứng ĐỎ |
| N5h | `spec_hash` chữ hoa; và `spec_hash` 64 hex + `\n` | rc 12, `KHÔNG ĐO ĐƯỢC` (hai ca) | `re.match` thay `fullmatch`, hay bỏ phân biệt hoa thường |
| N5i | **thứ tự**: (`spec_hash` sai + `spec_ref` sai) ⇒ `KHÔNG ĐO ĐƯỢC`; (`spec_path` sai + `spec_ref` sai) ⇒ `KHÔNG ĐO ĐƯỢC`; (`spec_ref` sai + `spec_sha256_required` lệch) ⇒ `spec_ref_sai`; (`spec_sha256_required` lệch + OID vắng) ⇒ `spec_hash_lech` | rc 12, đúng mã từng ca (bốn ca) | đảo bất kỳ hai bước liền kề |
| N5j | lease vừa chưa hết hạn (lỗi D4 cũ) vừa `spec_ref` sai | rc 12, có cả `D4 lease:` lẫn `D4 spec_ref:` | đặt kiểm `spec_ref` sau `elif`/trong nhánh lease đạt |
| N6 | lease N2a + `mien_cong: <merge_commit> D4 — …` của chủ kho | rc 0, stdout `CÓ MIỄN: D4`, stderr có `MIỄN D4 spec_ref:`, không `THIẾU D4` | — |
| N6b | như N6 với miễn sai neo SHA; và với tác giả không phải chủ kho | rc 12, stderr có `THIẾU D4 spec_ref:` chứa `spec_ref_sai`, không `MIỄN D4` (hai ca) | nhận miễn không kiểm neo hay tác giả |
| N7 | **ma trận đối chiếu**: với **mọi** lease của N1–N5j, gọi độc lập `doc_dac_ta(root, ls, lease_oid, h, master)` của `ops/kiem_dong_wp_gate.py` với `lease_oid` = commit chứa tệp lease trong kho tạm, `h = ""`, `master` = HEAD kho tạm; và `_kiem_spec_ref(root, ls)` | mọi hàng có khoá `spec_ref`: `Do(spec_ref_sai)` ↔ `spec_ref_sai`, `Do(spec_hash_lech)` ↔ `spec_hash_lech`, `KhongDoDuoc` ↔ `KHÔNG ĐO ĐƯỢC`, trả byte ↔ `None`; hàng N1 là ngoại lệ đã khai ở Q1, ghi lại kết quả nhưng không so | làm lệch một hàng bất kỳ |
| N8 | `python -m ruff check --select F --output-format json` trên hai tệp: **đa tập** `(code, filename, message)` trên ứng viên bằng trên `continuation_base` (bỏ `location` vì số dòng dời) | executor | — |
| N9 | Windows theo **toàn văn** ADR-0060 M3(a)–(c) và M4, xem dưới | phiên điều phối, Desktop hoặc ASUS | — |

**N9 chi tiết.** Một lệnh, trên **một** máy Windows thật, chạy toàn bộ `packet_loop_test.py` ở `continuation_base` rồi ở ứng
viên, mỗi SHA trong một clone riêng dựng cùng một lệnh. Kết quả là **bảng từng ID ca** cho cả hai SHA (đạt · đỏ · `BỎ QUA` ·
`not_run`), lấy từ đầu ra từng ca chứ không từ dòng tổng `N/N` (harness trừ `BỎ QUA` khỏi mẫu số). Không xanh khi: thiếu một
trong hai lượt, thiếu bảng, lỗi dựng môi trường, ứng viên chạy 0 ca, hay bất kỳ ca nào **được chạy trên Linux** mà trên Windows
ở trạng thái `BỎ QUA`/`not_run` ở ứng viên nhưng không ở nền. Tập đỏ của ứng viên phải ⊆ tập đỏ của nền; ca đỏ mới, hay ca đỏ
thuộc write set, ⇒ dừng, chủ kho quyết. Lượt này **cộng thêm** vào lượt Windows của CI nếu có, không thay nó. Hồ sơ giao theo M4.

`full_mutant_audit` (ADR-0060 M9) bắt buộc trước merge vì diff chạm `.claude/dev/**`, trừ khi chủ kho miễn.

## 6. `luat_dung`

Theo PROTOCOL §12 và `ADR-0069`. Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp thì dừng và hỏi.

## 7. `chua_do_duoc`

- Thời gian chạy thêm của `packet_loop_test.py`: chưa đo.
- Reviewer lượt 1 đã quét: không fixture `kiem-dong-wp` hiện có nào mang `spec_ref` (`_d1106_kho`, các ca D2b, `_mdw_ca`). Executor
  đo lại trên `continuation_base`; thấy ca nào đổi kết quả thì dừng và báo trước khi sửa fixture.
- Số packet thật sự bị workflow chặn vì `spec_ref` (mục 1).
