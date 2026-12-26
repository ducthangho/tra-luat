# WP1547 r2 — kết quả đo

## M3 — A/B Windows (máy chủ kho, cùng một lệnh `python .claude/dev/launcher_test.py --nhat-ky …`)

| Vế | Commit | Kết quả | Nhật ký |
|---|---|---|---|
| Nền | 24d624a | 345/346 qua, tổng 457, bỏ qua 111, hỏng 1, rc=1 | `# XONG TRON VEN` |
| Ứng viên | 64dfb82 | 350/351 qua, tổng 462, bỏ qua 111, hỏng 1, rc=1 | `# XONG TRON VEN` |

Ca hỏng duy nhất ở CẢ HAI vế: `r1335_F6_windows_chon_tep_theo_which` (không thuộc #1547) ⇒ tập đỏ ứng viên ⊆ tập đỏ
nền. +5 ca = 5 ca `r1547_*`, cả năm CHẠY trên Windows (không bỏ qua). 111 ca bỏ qua kế thừa từ nền (ca chỉ-POSIX),
delta = 0.

## Đột biến (Windows cục bộ)

5 đột biến `wp1547_*` (bỏ thử lại choco · bỏ in stdout · in stdout sai lượt · choco gọi apt giữ thông báo · choco
chạy `apt-get update`) đều làm ca đích đỏ đúng lý do. Gỡ cô lập PATH (tay, ngoài bảng): W1 đỏ. Theo §3 sửa đổi, chốt
ấy là đối chứng dương trong W1. 84/84 → 85 neo `cai_sh` khớp đúng một chỗ (Codex lượt 3, 4 đếm bằng AST).

## Ruff

`ruff check --select F`: delta so nền = 0.

## Còn thiếu (điền sau khi có PR)

- CI Ubuntu trên head PR; `workflow_dispatch runner_set=windows-only` (bước cài shellcheck của `gate-registry`);
  `full_mutant_audit` (M9).
