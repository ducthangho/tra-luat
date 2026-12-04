# wp1553 r3 g1 — GÓI BÀN GIAO EXECUTOR giữa lượt 5, ứng viên `9e1e3cb` (SYMLINK-VA-TEN-THEO-NEN, gộp #1552)

Nhánh này là SỔ SÁCH: chỉ có thư mục `ops/handoff/wp1553-r3-g1/9e1e3cb/`. Không chứa tệp nào của write set. Nhánh mã `claude/wp1553-r3-g1`
CHƯA push, CHƯA có PR (ADR-0060 M5/M12); ứng viên nằm trong bundle.

**Đây CHƯA phải handoff cho reviewer.** Executor Claude (`session_015GtxrYYtiiFiyR9Hfmo4QE`) dừng giữa lượt 5 theo yêu cầu của chủ kho để chuyển
phần còn lại cho executor khác. Bước 7 (lượt quét đủ + đối chiếu bốn mốc) và bước 4 CHƯA xong trên ứng viên.

| | |
|---|---|
| Ứng viên | `9e1e3cba6550caf0f14eb783b553a36cca4ab2c0`, tree `f6fc132b38ff17756d0d02f51c79f0cc7bf49db9`; hai commit trên `432b8cb` (lượt 4, đã review), cả hai chỉ sửa `ops/gate_output_doi_chieu_test.py` |
| Base | `f40e2f4885c5f3425504470fcc3355bb1be33ca4`; diff: 4 tệp, +809 −104 (trần 1000) |
| Bundle | `wp1553-r3-9e1e3cb.bundle`, 46921 byte, sha256 `0a94ef6d068d8406ae37b10da54178d98bf2cab2ba5d2aca17e48262dd4718f7` (13 commit) |
| Lease | `wp1553-r3-g1-claude-20261203` (cấp cho Claude; executor mới cần lease/generation của riêng mình) |

## Tệp

- `PROMPT-EXECUTOR-KE.md` — prompt khởi động cho executor tiếp nhận: lấy ứng viên, việc đã xong, việc còn lại theo thứ tự, ràng buộc.
- `handoff.yaml` — handoff lượt 5 DỞ: mọi số đã đo được điền; các ô ghi `CHƯA` là việc còn lại. `next_role: executor`.
- `gate/` — log bước 1, 2, 3 (+R3), 5, 6, tập D2b riêng, các probe, trên đúng `9e1e3cb`.
- `quet/<sha>/` — bộ quét ghim: `kq.jsonl` (lượt quét đủ đã xong: `f40e2f4`, `4ff8491`, `b866b42`, `432b8cb`), `diem-dung.jsonl` (đang dở: `9e1e3cb`, `7991e83`),
  `tat_ca.jsonl.xz` (manifest đột biến, nén). `quet/so-432b8cb/` — đối chiếu của `432b8cb` với các mốc. `quet/ma/` — bản module của từng mốc.
- `luot-4/` — VERDICT.json lượt 4 (sha256 `d9529b68…0528`), comment verdict, handoff lượt 4 (có nguyên văn L8).
- `cong_cu/` — driver đo ngoài kho; biến `S` trong các script shell là đường dẫn scratchpad của phiên cũ, phải đổi.
