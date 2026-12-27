VERDICT: approve

Review đặc tả **DEEPSEEK-REVIEWER-CODEX r1, lượt 1, Issue #1992**: không có P0–P2 mở; có một P3 về nhãn phạm vi số đo.

```text
spec_sha256: cdddda25ab5e6b233445bcc35631fdec694f4337e1f9288c8233a64f5095c55f
reviewed_sha: 05b1a2a3b869c03894452455bf48d614463c7587
tree:        9307e63a201768679e6461e6239c229a2bdeb90f
```

Reviewer: `provider=codex`, `model_family=openai`, `execution_surface=codex_service`, `transport=machine`. Đo trên Linux x86_64, Python 3.13.18; repository gốc ở detached HEAD, không có thay đổi tracked/untracked. Bản thử và các phép đo được thực hiện trong thư mục `nhap/4853b6c1`.

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/4853b6c1/ket-qua.json); `kiem-verdict` trả **rc=0, HỢP LỆ**.

**Bảng lớp**

“Chỗ” là một mục/hàng đặc tả, hàm/hằng/nhánh mã hoặc ca kiểm được liệt kê riêng. Các lớp có thể giao nhau. Danh sách từng vị trí và dẫn chứng nằm trong [phạm vi review](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/4853b6c1/pham-vi-review.md).

| class_slug | Bất biến | Chỗ đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình DeepSeek hợp lệ đi qua các cổng nhất quán; cấu hình sai bị từ chối tại cổng đọc đầu tiên. | 28 | — | Sạch trong phạm vi | — |
| `loi-phep-do-thanh-dat` | Sai kiểu, rỗng hoặc lỗi đo không trở thành kết quả đạt. | 12 | — | Sạch | — |
| `ca-khong-do-dau-ra-hop-dong` | Tiêu chí hành vi có vế dương, vế âm và đột biến làm ca đích đỏ. | 37 | — | Không có finding | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | ADR, protocol và các cổng nói cùng một hợp đồng reviewer. | 6 | — | Sạch | — |
| `duong-audit-nguoi-va-fallback` | Siết reviewer model không chặn đường human audit hợp lệ. | 9 | — | Sạch | — |
| `pham-vi-va-tham-quyen-packet` | Write set, trần, authority và bộ đếm kế thừa được khai đúng. | 17 | — | Sạch ở mức đặc tả | — |
| `so-dem-dot-bien-khong-khop-pham-vi` | Nhãn và số đếm xác định đúng tập đột biến được đo. | 5 | C01 | Mở | P3 |

Lớp kế thừa `lo-vai-va-danh-tinh-hai-cong` không có finding mới. Các biểu hiện cũ—thiếu surface, transport legacy và target kết hợp—đã được kiểm âm cùng cấu hình hợp lệ đối chứng. Số đếm mang sang vẫn là **2**.

**C01 — P3 — `so-dem-dot-bien-khong-khop-pham-vi`**

Vị trí: [đặc tả, T2 dòng 124](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-r1.md:124).

T2 ghi “đột biến `ds*` 47/47”, nhưng registry của bản thử có **46** tên bắt đầu bằng `ds`. Đột biến thứ 47 liên quan là `r812_bo_h_check`, được gắn thêm ca `ds1899_lease_sai` tại [packet_loop_test.py:21585](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/4853b6c1/thu/.claude/dev/packet_loop_test.py:21585).

Bằng chứng: [kết quả đếm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/4853b6c1/count_scope.log), [46 đột biến ds](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/4853b6c1/mutants.log), [đột biến dùng chung](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/4853b6c1/shared_mutant.log). Cả hai tập đều bị ca đích bắt và các ca đối chứng đều qua.

Cơ chế sai là nhãn tập đếm: người tái lập theo tiền tố `ds*` chỉ chọn được 46 phần tử. Đề xuất sửa T2 thành **“46/46 `ds*` + 1/1 `r812_bo_h_check`”**, hoặc khai rõ phép hợp hai tập. Đây là P3 vì không làm mất kiểm tra hành vi hay ngăn thi công đúng hợp đồng.

**Đã kiểm và sạch**

Các lệnh Python dùng `-B`, `PYTHONDONTWRITEBYTECODE=1` và môi trường tối thiểu. `S` dưới đây là thư mục `/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/4853b6c1`; mã ứng viên nằm tại `S/thu`.

| Lệnh/phép đo đã chạy | Mã thoát | Bằng chứng dương |
|---|---:|---|
| `python -B ops/lease_publish_test.py --chi-ca=t312` | 0 | 1/1 ca; 50/50 đột biến bị bắt đúng chốt |
| `python -B ops/lease_publish_test.py --chi-ca=t314` | 0 | 1/1 ca; 13/13 đột biến bị bắt đúng chốt |
| `python -B S/run_selected.py` | 0 | 12/12 ca `ds1899_*`; không bỏ qua |
| `python -B S/run_selected.py r1187_cli_human wp1174_lifecycle_scoped_lifecycle wp1303_target_context` | 0 | 3/3 ca tương thích; không bỏ qua |
| `python -B S/run_mutants.py` | 0 | 46/46 đột biến `ds_`; đối chứng qua |
| Gọi `run_mutants.one('r812_bo_h_check')`, chọn đích `ds1899_lease_sai` | 0 | Đột biến dùng chung bị bắt; đối chứng qua |
| `python -B S/probe_contract.py` | 0 | 315 lease không đổi kết quả cổng danh tính; 392 ô trường, 35 ô được nhận, không có lỗi muộn ở predicate/schema |
| `python -B S/probe_chains.py` | 0 | 6/6 chuỗi CLI: ba họ AG và ba surface Codex khi vắng family |
| `python -B ops/deepseek_ban_va_test.py` | 0 | 17/17 ca; 166/166 đột biến |
| `packet_loop.py doctrine-scan --root .`; `packet_loop.py adr-song` | 0 mỗi lệnh | 20 tệp, không sao chép doctrine; 70 ADR khớp 70 hàng |
| `git diff --check`; `git diff --numstat` | 0 mỗi lệnh | 7 tệp đúng write set, 279 dòng thêm |
| `packet_loop.py kiem-verdict …/ket-qua.json` | 0 | `verdict_lop.v1` hợp lệ |

Các kết quả cần phân biệt rõ:

- **Failed rồi kiểm lại phần lỗi:** `bien_nhan_v2_test.py` lần đầu **rc=1**, đạt 101/104 ca, 168/168 đột biến và 2/2 tự kiểm. Bản sao thiếu ref `origin/master`. Sau khi bổ sung ref từ snapshot gốc, `python -B S/run_receipt_history.py` trả **rc=0, 3/3** cho c14, c40, c76. Không khai rằng đã chạy lại toàn bộ suite với rc=0.
- **Ruff:** nền và bản thử đều **rc=1, 16 diagnostics**; phép so `(path, code, message)` cho **delta=0**. Không gọi kết quả Ruff tuyệt đối là sạch.
- Hai phép thử bổ sung từng lỗi do fixture của reviewer; đã sửa fixture và chạy lại đạt. Log lỗi thiết lập được giữ riêng.

Đối chiếu mã và các ca human/WP1174 không cho thấy việc giới hạn reviewer model vào `cross_approved` chặn đường hợp lệ: reviewer được phép dùng họ khác DeepSeek; hàng human của lease Reviewer và K4 vẫn tồn tại. Ranh giới [§4](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-r1.md:83) hợp lý vì các thiếu sót metadata chung đã có trước và được ghi thành nợ, không được tuyên bố đã sửa.

Khối `nang_tran` khai đúng trạng thái **CHƯA DUYỆT**. Approve đặc tả này không thay việc chủ kho duyệt băm/nâng trần và cấp quyền thi công theo §3, §8.

**Không đo được**

- **not_run:** Windows, CI, toàn bộ `packet_loop_test.py`, toàn bộ `lease_publish_test.py`, `full_mutant_audit`.
- Chưa tái lập nguyên phép T6 gồm 362 chuỗi CLI; phép quét 392 ô predicate/schema và sáu chuỗi bổ sung có phạm vi khác.
- Chưa chạy `mo-lai`/`accept` với `codex_desktop`, `codex_service`; giới hạn này được đặc tả khai rõ.
- Không đo GitHub hiện hành, lease LIVE, độ mới remote refs hoặc danh tính model phục vụ bằng bằng chứng độc lập.
- **skipped:** không có trong các nhóm ca chọn lọc đã báo đạt.

KET_LUAN: approve
