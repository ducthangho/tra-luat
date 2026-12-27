tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-SPEC-REF-4
packet_id: kiem-dong-wp-spec-ref-4
revision: 2
packet_issue: 1985
review_class: sensitive
continuation_base: 208b803df8d413d38f8573ee4e435879140b2f1f
windows: required
trang_thai: nhap
---

# kiem-dong-wp-spec-ref-4 r2 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1985. Chủ kho mở packet ngày 26-12-2026 trong phiên
`session_015Gtxrcf3umP9p6Gtbm8ooN` ("Đồng ý, mở packet theo đề xuất").

**Kế nhiệm lần ba.** Phiên điều phối dừng `kiem-dong-wp-spec-ref-3` sau lượt 1 (verdict ở nhánh
`ops/kiem-dong-wp-spec-ref-3-spec-r1` commit `0ab79cd`) vì **đếm sai**: lượt ấy là lần tính thứ **ba** của hai lớp kế thừa
(hai kế thừa cộng một), chỉ cần mục sổ `xet_lai_cach_lam` theo `ADR-0069` Q4 mục 2, chưa phải dừng cứng (lần thứ năm,
Q4 mục 3). Cross-review lượt 1 của packet này bắt lỗi ấy (F11). Packet `-3` đã dừng thì không mở lại; packet này kế thừa
nó và chỉ vá đúng hai finding của lượt ấy (N2, N3). Vì `-3` có một lần xuất hiện thật của mỗi lớp, số tính ở đây theo Q3
vẫn là hai (lớp có từ hai lần trở lên ở packet cũ).
**Kế nhiệm lần hai.** `kiem-dong-wp-spec-ref` dừng cứng sau ba lượt (hội tụ, `ADR-0069` Q4 mục 4). `kiem-dong-wp-spec-ref-2`
dừng cứng ở r3: lớp `spec-ref-acceptance-coverage` xuất hiện lần thứ năm (Q4 mục 3). Verdict ở nhánh
`ops/kiem-dong-wp-spec-ref-2-spec-r1` commit `131f790`. Chủ kho chọn hướng (27-12-2026, "Theo khuyến nghị"): **dời việc đo
độ đủ của đột biến sang review mã**. Đặc tả không còn liệt kê chốt hay đột biến; reviewer mã đo trên test thật.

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

- **N1 — hành vi quan sát.** Test gọi `cmd_kiem_dong_wp` trên kho tạm thật. Mỗi ca đòi rc; `ĐÓNG ĐƯỢC WP` trên stdout khi và
  chỉ khi rc 0; `CHƯA ĐÓNG ĐƯỢC WP: thiếu …` trên stderr khi rc 12; toàn bộ dòng `D4 …` (gộp khoảng trắng, đúng số dòng, đúng
  mã); mọi mốc khác D4 đạt. Tối thiểu có: lease không khoá `spec_ref` (rc 0); chuỗi `spec_ref` thật của #1554 (`spec_ref_sai`);
  lease hợp lệ với HEAD kho tạm chứa bản khác (rc 0); lỗi kép lease chưa hết hạn cộng `spec_ref` sai (hai dòng `THIẾU D4`),
  kèm hai đối chứng một lỗi; miễn `mien_cong … D4` đúng trên lỗi kép (rc 0, hai dòng `MIỄN D4`); miễn sai neo và sai tác giả
  (rc 12, không `MIỄN`).
- **N2 — đồng nhất với bộ thu.** Một ma trận gọi độc lập `doc_dac_ta(root, ls, lease_oid, "", master)` của
  `ops/kiem_dong_wp_gate.py` và `_kiem_spec_ref(root, ls)` trên cùng kho tạm, phủ mỗi bước 1–5 của Q1 bằng ít nhất một hàng bác
  và mọi tập giá trị nhận của Q1 bằng ít nhất một hàng nhận, dựng bằng git thật. Mọi hàng có khoá `spec_ref` cùng kết luận:
  `Do(spec_ref_sai)`↔`spec_ref_sai`, `Do(spec_hash_lech)`↔`spec_hash_lech`, `KhongDoDuoc`↔`KHÔNG ĐO ĐƯỢC`, byte↔`None`, và
  **ngoại lệ khác** mà bộ thu không tự bắt (vd `ValueError` khi đối số git chứa NUL) ↔ `KHÔNG ĐO ĐƯỢC`, vì tầng
  `quyet_dinh` của bộ thu kết luận `KHONG_DO_DUOC/loi_bat_ngo`. `_kiem_spec_ref` không được ném ngoại lệ ra D4 với bất kỳ
  mapping đã qua bộ đọc của `cmd_kiem_dong_wp`; nó chỉ bắt lỗi vận chuyển git (`ValueError`, `OSError` từ `_git_do`), không bắt
  mọi `Exception`. Có cặp hàng NUL: `spec_ref: refs/heads/a<c>b@<OID hợp lệ>`, mọi trường trước Q1.3 đạt, hai hàng chỉ khác
  ký tự `<c>`: `c = \x00` ⇒ `KHÔNG ĐO ĐƯỢC`, `c = \x01` ⇒ `spec_ref_sai`. Ngoại lệ bất ngờ ở fixture hay ở hàng dự kiến nhận
  được báo riêng, không được ánh xạ thành `KHÔNG ĐO ĐƯỢC`. Chỉ loại khỏi ma trận lần chạy tiêm lỗi git không dựng được bằng git thật.
- **N3 — độ đủ của đột biến: đo ở review mã, hai nghĩa vụ độc lập.** Executor không nộp danh mục chốt trong đặc tả.
  1. **Reviewer mã** tự xác định phạm vi đột biến trên Q1–Q2, chạy trên test thật ở exact SHA, và ghi trong verdict mỗi đột
     biến: nguyên bản, biến thể, ca phân biệt, kết quả, đối chứng. Mọi đột biến sống, tín dụng giả hay chưa đo được phải có
     kết luận xử lý trong verdict (vá, hay trình chủ kho miễn). Đột biến chỉ tính là bị giết khi assertion của một ca có tên
     đỏ; ngoại lệ chưa bắt, rc khác 0 và 12, chết trước D4 không tính. Finding về đột biến sống thuộc vòng review mã (trần ở
     `ADR-0069` Q2).
  2. **`full_mutant_audit`** theo đúng phạm vi và cơ chế bằng chứng hiện hành của `ADR-0060` M9 và cổng K7, trước merge, trừ
     khi chủ kho miễn. Nghĩa vụ này không thay nghĩa vụ 1: reviewer đo lại M9 không chạy bảng đột biến của
     `packet_loop_test.py` (`.claude/dev/ci_dang_ky_test.py` xếp tệp ấy vào `DA_NOI`), nên biên nhận M9 xanh không chứng minh
     đột biến mới đã chạy.
- **N4 — ruff.** `python -m ruff check --select F --output-format json` trên hai tệp: đa tập `(code, filename, message)` của
  ứng viên bằng của `continuation_base`.
- **N5 — Windows.** Theo nguyên văn `ADR-0060` M3(a)–(c) và M4; mọi ca mới là ca bắt buộc.

## 5b. `hinh_dang_ke_thua` (`ADR-0069` Q3)

Mỗi lớp có từ hai lần xuất hiện ở packet cũ tính là đã có **hai** lần ở packet này. Lần kế tiếp (lần tính thứ ba) cần mục
sổ `xet_lai_cach_lam` mới neo đúng lượt; lần tính thứ năm là dừng cứng. Số lần thật theo từng packet:

| class_slug | `-spec-ref` | `-2` (tính / thật) | `-3` (tính / thật) | tính ở packet này | trạng thái cuối |
|---|---|---|---|---|---|
| `spec-ref-acceptance-coverage` | 3 | 5 / 3 | 3 / 1 | 2 | đóng ở lượt 1 của `-4` (F03) |
| `acceptance-observation` | 3 | 4 / 2 | 3 / 1 | 2 | đóng ở lượt 1 của `-4` (F10) |
| `windows-m3-evidence` | 3 | đóng | — | 2 | đóng |
| `spec-ref-source-semantics` | 2 | — | — | 2 | đóng |
| `baseline-population-evidence` | 2 | — | — | 2 | đóng |

## 6. `luat_dung`

Theo PROTOCOL §12 và `ADR-0069`. Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp thì dừng và hỏi.

## 7. `chua_do_duoc`

- Thời gian chạy thêm của `packet_loop_test.py`: chưa đo.
- Reviewer lượt 1 đã quét: không fixture `kiem-dong-wp` hiện có nào mang `spec_ref` (`_d1106_kho`, các ca D2b, `_mdw_ca`). Executor
  đo lại trên `continuation_base`; thấy ca nào đổi kết quả thì dừng và báo trước khi sửa fixture.
- Số packet thật sự bị workflow chặn vì `spec_ref` (mục 1).
