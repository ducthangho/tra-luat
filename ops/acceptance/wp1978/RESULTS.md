# wp1978 r3 g1 — kết quả đo trước push

- Đặc tả `ops/specs/wp1978.md` r3, sha256 `af7a4c1183e7e908579edc3211350ab938f33b9cfbebe46475a42fb389565cfa`; lease
  `ops/leases/wp1978-r3-g1-claude.yaml`. Baseline nghiệm thu = continuation base = `1c9686e1a66d1d3f5263d722f302bc9e63a614ef`.
- Mốc đo: commit cha của commit chứa tệp này, `0feb36c340113a5c24ed67200e009c78521ad577`, tree
  `e58ac49a17884f96e4d2cb06b459b35b1b6134d2`. Commit chứa tệp này chỉ thêm `RESULTS.md`; tệp không ghi SHA của chính nó.
- Môi trường: container Linux x86_64 của phiên Claude Code trên web; Python 3.13.18, PyYAML 6.0.3, actionlint 1.7.7,
  ShellCheck 0.12.0, bash 5.2.21. Mỗi phép đo chạy trong clone riêng (`git clone --no-hardlinks`, `core.abbrev=7`).

| # | gate | lệnh | rc | dấu dương | trạng thái |
|---|---|---|---:|---|---|
| 1 | suite chốt | `bash ops/don_ref_chot_test.sh` | 0 | `don_ref: 178/178 đạt` (nền 164/164; thêm đúng 14) | passed |
| 2 | actionlint đầy đủ | `actionlint .github/workflows/ops-don-ref.yml` | 1 | SC2337:warning ×6, SC1003:info ×1 — bằng nền, delta 0 | failed (nợ nền, không mới) |
| 3 | actionlint cú pháp mọi workflow | `actionlint -shellcheck= -pyflakes= .github/workflows/*.yml` | 0 | 0 chẩn đoán | passed |
| 4 | shellcheck tệp test | `shellcheck ops/don_ref_chot_test.sh` | 0 | 0 chẩn đoán (nền cũng 0) | passed |
| 5 | doctrine-scan | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | `sạch — đã quét 20 tệp, 0 chỗ chép doctrine` | passed |
| 6 | lease | `python3 ops/lease_publish.py check ops/leases/wp1978-r3-g1-claude.yaml` | 0 | `ĐĂNG ĐƯỢC — issue #1978, neo 1c9686e1a66d` | passed |
| 7 | lease (GitHub) | `python3 ops/lease_publish.py kiem-github …` (trên nhánh sổ `ops/wp1978-lease` `7157ea6`, cùng bytes) | 0 | `hai lớp GitHub ĐÃ QUA` | passed |
| 8 | lease_publish_test | `python3 ops/lease_publish_test.py` | 1 | `347/352 đạt; đã chạy=352, bỏ qua=0`; đỏ: t136, t139, t222, t231, t235 | failed (nợ nền: cả 5 cũng đỏ trên nền khi chạy riêng từng ca `--chi-ca=`, lý do chung `Git không báo tên và phiên bản TLS`; delta 0) |
| 9 | đột biến | 9 đột biến trên bản sao, chạy `bash ops/don_ref_chot_test.sh` | — | 8/8 đột biến đích ĐỎ (bỏ `inputs.ref` 166/178 · đảo nhãn 166/178 · xoá `run-name` 166/178 · biểu thức lạ 166/178 · bộ đánh giá dễ dãi 177/178 · bỏ kiểm bool 177/178 · lỗi Python 164/165 · cắt một ca 177/178); đối chứng: lỗi Python + gỡ chốt rc ⇒ 164/164 xanh, chứng tỏ chốt ấy là thứ bắt | passed |
| 10 | diff chỉ thêm `run-name` | `git diff --numstat 1c9686e 0feb36c -- .github/workflows/ops-don-ref.yml` | 0 | `7 0`: 6 dòng chú thích + 1 dòng `run-name`, không dòng nào bị đổi | passed |
| 11 | băm đặc tả | `sha256sum ops/specs/wp1978.md` | 0 | `af7a4c11…` = `spec_hash` của lease = băm review lượt 3 approve | passed |

Chưa chạy trước push (ghi ở Issue #1978 và PR, không chép ngược vào ứng viên):

| gate | trạng thái | chỗ ghi |
|---|---|---|
| review mã offline Codex trên exact head | not_run lúc viết tệp | Issue #1978 trước push (M12) |
| canary `display_title` (dispatch thử khô trên nhánh ứng viên) | not_run: cần ứng viên trên GitHub | Issue #1978 và PR |
| CI exact head | not_run: cần push | PR |
| Windows M3 trên ASUS (`ASUS-LAPTOP`), nền và ứng viên cùng lệnh, Git Bash | not_run: máy cần fetch ứng viên từ GitHub | Issue #1978 và PR |
| `full_mutant_audit` (M9) | not_run | PR |
