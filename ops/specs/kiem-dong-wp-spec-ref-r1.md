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
- Quét mọi ref `refs/remotes/origin/*` và `refs/tags/luu-tru/*` (1627 ref, 1557 blob lease phân biệt): 853 blob có khoá
  `spec_ref`, **425** sai dạng, thuộc 100 số `packet_issue` khác nhau (cao nhất #1720). Workflow đã chặn đúng các packet ấy
  từ khi bật ghi thật; packet này không thêm chỗ chặn nào cho workflow, chỉ làm cổng chạy tay nói cùng một câu.

## 2. Quyết định

- **Q1. Một hàm dùng chung.** Thêm vào `packet_loop.py` một hàm thuần `_kiem_spec_ref(root, ls) -> str | None` trả `None`
  khi đạt hoặc khi lease không có khoá `spec_ref`, trả một dòng lý do khi không đạt. Luật đúng như `doc_dac_ta` ở mục 1:
  định dạng, `check-ref-format`, `spec_sha256_required` bằng `spec_hash`, rồi blob `<OID>:<spec_path>` có sha256 bằng
  `spec_hash`. `spec_path` phải là đường dẫn tương đối sạch. `git` lỗi khi đọc blob ⇒ lý do bắt đầu `KHÔNG ĐO ĐƯỢC`.
- **Q2. Vào D4.** `cmd_kiem_dong_wp` gọi `_kiem_spec_ref` trong nhánh D4; lý do khác `None` ⇒ thêm một dòng `THIẾU` mở đầu
  `D4 spec_ref:`. Không thêm mã mốc mới, nên `MIEN_MA_D`, ADR-0060 và PROTOCOL §20 không đổi; `mien_cong: <merge> D4 — …` miễn
  được như mọi dòng D4 khác.
- **Q3. Bộ thu không đổi hành vi.** `ops/kiem_dong_wp_gate.py` giữ `doc_dac_ta` như cũ (nó chạy trước cổng và cần byte đặc tả
  cho bước sau). Không sửa workflow.
- **Q4. Không chuyển tiếp, không hồi tố.** 425 blob cũ không được sửa. Packet cũ đóng khi `spec_ref` sai dạng thì dùng
  đường đã có: `mien_cong … D4` cho cổng, `mien_buoc: #N mo_lai_wp` cho workflow.

## 3. `write_set`

1. `.claude/dev/packet_loop.py`
2. `.claude/dev/packet_loop_test.py`

Trần: tổng dòng thêm của hai tệp ≤ 250 so với `continuation_base`.

## 4. `ngoai_pham_vi`

`ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_mo_lai.py`, `.github/workflows/*`, mọi tệp lease, mọi ADR và `docs/`,
`kiem-merge` (đã có `_spec_merge` riêng).

## 5. `nghiem_thu`

| Mã | Điều kiện | Lệnh, người chạy | Phản chứng |
|---|---|---|---|
| N1 | Lease không có `spec_ref` ⇒ D4 không thêm dòng `spec_ref` (ca hiện có của `kiem-dong-wp` giữ nguyên kết quả) | `python .claude/dev/packet_loop_test.py` N/N, executor | — |
| N2 | `spec_ref` dạng văn bản tự do như #1554 ⇒ `THIẾU D4 spec_ref:`, rc 12 | ca mới trong `packet_loop_test.py` | đột biến bỏ lời gọi `_kiem_spec_ref` ⇒ ca N2 ĐỎ |
| N3 | `spec_ref` đúng dạng, blob có sha256 khớp ⇒ không có dòng `spec_ref` | ca mới | đột biến đảo phép so băm ⇒ N3 hoặc N4 ĐỎ |
| N4 | `spec_ref` đúng dạng nhưng blob lệch băm, hoặc `spec_sha256_required` khác `spec_hash` ⇒ `THIẾU D4 spec_ref:` | hai ca mới | đột biến bỏ từng phép so ⇒ ca tương ứng ĐỎ |
| N5 | OID không có trong kho ⇒ dòng `D4 spec_ref: KHÔNG ĐO ĐƯỢC …`, rc khác 0 | ca mới | đột biến coi lỗi git là đạt ⇒ N5 ĐỎ |
| N6 | `mien_cong: <merge> D4 — …` của chủ kho áp được cho dòng mới (`MIỄN D4 spec_ref:`) | ca mới | — |
| N7 | Bộ thu và cổng cùng kết luận trên ca N2: `kiem_dong_wp_gate.py` ra `spec_ref_sai`, cổng ra `THIẾU D4 spec_ref:` | ca mới dùng kho tạm | — |
| N8 | `python -m ruff check --select F .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py`: delta so `continuation_base` = 0 | executor | — |
| N9 | Windows: `packet_loop_test.py` trên máy Windows thật, các ca mới đạt, không ca nào đỏ mới so với nền | phiên điều phối, Desktop hoặc ASUS | — |

## 6. `luat_dung`

Theo PROTOCOL §12 và `ADR-0069`. Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp thì dừng và hỏi.

## 7. `chua_do_duoc`

- Thời gian chạy thêm của `packet_loop_test.py`: chưa đo.
- Có ca `kiem-dong-wp` hiện có nào dùng lease mang `spec_ref` sai dạng không: chưa đo; nếu có, ca ấy sẽ đổi kết quả và executor
  phải báo trước khi sửa fixture.
