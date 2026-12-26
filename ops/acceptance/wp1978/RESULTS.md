# wp1978 r3 g1 — kết quả đo trước push

- Đặc tả `ops/specs/wp1978.md` r3, sha256 `af7a4c1183e7e908579edc3211350ab938f33b9cfbebe46475a42fb389565cfa`; lease
  `ops/leases/wp1978-r3-g1-claude.yaml`. Baseline nghiệm thu = continuation base = `1c9686e1a66d1d3f5263d722f302bc9e63a614ef`.
- Mốc đo: commit cha của commit chứa tệp này, `d29e8d67ff808d742803615d6c6185cdde93b03b`, tree
  `67cf62d813357824028a2bf58c94297646d1b80b`. Commit chứa tệp này chỉ đổi `RESULTS.md`; tệp không ghi SHA của chính nó.
- Bản này thay bản trước (đo trên `0feb36c`) sau review mã lượt 1 (`changes_requested`: F1 bộ đánh giá gộp khoảng trắng trong
  literal; F2 hồ sơ thiếu lệnh đầy đủ và `rc`).
- Môi trường: container Linux x86_64 của phiên Claude Code trên web; Python 3.13.18, PyYAML 6.0.3, actionlint 1.7.7,
  ShellCheck 0.12.0, bash 5.2.21, git 2.43.0. Mỗi phép đo chạy ở gốc một clone riêng của mốc đo
  (`git clone --no-hardlinks`, `git checkout --detach <mốc>`, `git config core.abbrev 7`). `rc` là mã thoát của chính lệnh,
  đọc bằng `$?` ngay sau lệnh.

## Gate

| # | gate | lệnh (chạy ở gốc clone) | rc | dấu dương | trạng thái |
|---|---|---|---:|---|---|
| 1 | suite chốt | `bash ops/don_ref_chot_test.sh` | 0 | `don_ref: 180/180 đạt (chốt + bước làm)`; nền `1c9686e` 164/164; thêm đúng 16 | passed |
| 2 | actionlint đầy đủ | `actionlint .github/workflows/ops-don-ref.yml` | 1 | SC2337:warning ×6, SC1003:info ×1; nền `1c9686e` cùng lệnh rc 1, cùng 7 chữ ký; delta 0 | failed (nợ nền, không mới) |
| 3 | actionlint cú pháp mọi workflow | `actionlint -shellcheck= -pyflakes= .github/workflows/*.yml` | 0 | 0 chẩn đoán | passed |
| 4 | shellcheck tệp test | `shellcheck ops/don_ref_chot_test.sh` | 0 | 0 chẩn đoán (nền cũng rc 0) | passed |
| 5 | doctrine-scan | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | `doctrine-scan: sạch — đã quét 20 tệp, 0 chỗ chép doctrine` | passed |
| 6 | lease (cục bộ) | `env GITHUB_REPOSITORY=ducthangho/tra-luat python3 ops/lease_publish.py check ops/leases/wp1978-r3-g1-claude.yaml` | 0 | `lease wp1978-r3-g1-claude ĐĂNG ĐƯỢC — issue #1978, neo 1c9686e1a66d, hết hạn 2026-12-27T06:36:32Z` | passed |
| 7a | lease (GitHub), trước khi đăng | `env GITHUB_REPOSITORY=ducthangho/tra-luat python3 ops/lease_publish.py kiem-github ops/leases/wp1978-r3-g1-claude.yaml`, chạy ở nhánh sổ `ops/wp1978-lease` `7157ea6cd5c45bb3593bd6996e448950578dd7bf` lúc 2026-12-26T18:36Z (cùng bytes lease) | 0 | `hai lớp GitHub ĐÃ QUA cho lease wp1978-r3-g1-claude trên issue #1978` | passed |
| 7b | lease (GitHub), sau khi đăng | cùng lệnh 7a, chạy ở mốc đo | 9 | `CHAN [9]: lease 'wp1978-r3-g1-claude' đã có comment 8100595290 trên issue #1978 — bỏ qua`: chốt chống đăng trùng, đúng hành vi khi lease đã đăng | passed (rc 9 là trạng thái "đã đăng") |
| 8 | lease_publish_test | `python3 ops/lease_publish_test.py` | 1 | `lease_publish: 347/352 đạt; đã chạy=352, bỏ qua=0`; đỏ: t136, t139, t222, t231, t235. Nền `1c9686e`, từng ca bằng `python3 ops/lease_publish_test.py --chi-ca=<tiền tố>` (t136_, t139_, t222_, t231_, t235_): mỗi ca rc 1, `0/1 đạt`; ứng viên cùng lệnh cùng kết quả; lý do chung in ra `Chan: KHÔNG_XÁC_ĐỊNH: Git không báo tên và phiên bản TLS` | failed (nợ nền môi trường, delta 0) |
| 9 | diff workflow chỉ thêm `run-name` | `git diff --numstat 1c9686e1a66d1d3f5263d722f302bc9e63a614ef d29e8d67ff808d742803615d6c6185cdde93b03b -- .github/workflows/ops-don-ref.yml` | 0 | `7	0`: 6 dòng chú thích + 1 dòng `run-name`, 0 dòng xoá | passed |
| 10 | băm đặc tả | `sha256sum ops/specs/wp1978.md` | 0 | `af7a4c11…9565cfa` = `spec_hash` của lease = băm review đặc tả lượt 3 approve | passed |
| 11 | đột biến | xem bảng dưới | — (một rc mỗi đột biến) | 12/12 đột biến đích ĐỎ đúng lý do; 1 đối chứng sống đúng dự kiến | passed |

## Đột biến

Mỗi đột biến: chép `.github/workflows/ops-don-ref.yml` và `ops/don_ref_chot_test.sh` của mốc đo vào thư mục riêng, thay
ĐÚNG lần xuất hiện đầu tiên của chuỗi neo bằng chuỗi thay, rồi chạy `bash ops/don_ref_chot_test.sh` ở thư mục ấy. `Y` là
tệp workflow, `T` là tệp test. Cả 13 chạy song song, mỗi cái một thư mục.

| đột biến | tệp: neo → thay | rc | dòng tổng | dòng ĐỎ đầu tiên (lý do) |
|---|---|---:|---|---|
| bo_ref | Y: `` · ${{ inputs.ref }}`` → rỗng | 1 | 168/180 | `(ra 'dọn ref · xoa-nhanh · thử khô', mong '… · ops/wp1958-lease · thử khô')` |
| dao_nhan | Y: `'thử khô' \|\| 'làm thật'` → `'làm thật' \|\| 'thử khô'` | 1 | 168/180 | `ValueError: bieu thuc khong biet: inputs.chi_thu && 'làm thật' \|\| 'thử khô'` |
| xoa_run_name | Y: cả dòng `run-name: …` → rỗng | 1 | 168/180 | `ValueError: thieu run-name co bieu thuc` |
| bieu_thuc_la | Y: `${{ inputs.ref }}` (lần đầu, trong `run-name`) → `${{ github.event.inputs.ref }}` | 1 | 168/180 | `ValueError: bieu thuc khong biet: github.event.inputs.ref` |
| literal_thu_kho_2_cach | Y: `'thử khô' \|\| 'làm thật'` → `'thử  khô' \|\| 'làm thật'` | 1 | 168/180 | `ValueError: bieu thuc khong biet: inputs.chi_thu && 'thử  khô' \|\| 'làm thật'` |
| literal_lam_that_2_cach | Y: `'thử khô' \|\| 'làm thật'` → `'thử khô' \|\| 'làm  thật'` | 1 | 168/180 | `ValueError: bieu thuc khong biet: inputs.chi_thu && 'thử khô' \|\| 'làm  thật'` |
| de_dai_bt_la | T: `raise ValueError("bieu thuc khong biet: " + bt)` → `return ""` | 1 | 177/180 | `bộ đánh giá từ chối biểu thức lạ  (không ném lỗi)` |
| bo_kiem_bool | T: hai dòng kiểm `isinstance(vao["chi_thu"], bool)` → rỗng | 1 | 179/180 | `bộ đánh giá từ chối chi_thu dạng chuỗi  (không ném lỗi)` |
| gop_khoang_trang_lai | T: `bt = bt.strip()` → `bt = " ".join(bt.split())` (khôi phục lỗi F1) | 1 | 178/180 | `bộ đánh giá từ chối literal nhãn thử khô bị đổi khoảng trắng  (không ném lỗi)` |
| loi_python | T: chèn `raise SystemExit(3)` trước `MAU = d.get("run-name")` | 1 | 164/165 | `run-name: phép kiểm thoát rc=3 mà không có dòng ĐỎ` |
| loi_python_giua_vong | T: chèn `if hd == "xoa-tag": raise SystemExit(4)` đầu vòng ca | 1 | 168/169 | `run-name: phép kiểm thoát rc=4 mà không có dòng ĐỎ` |
| cat_bo_ca | T: xoá ca `("xoa-tag", "tmp-tag", True, …)` | 1 | 179/180 | `run-name: mong 16 phép kiểm, thấy 15` |
| đối chứng loi_python_bo_chot | T: như `loi_python`, cộng điều kiện `if [ "$RN_RC" != 0 ] && [ "$RN_DO" = 0 ]` → `if false` | 0 | 164/164 | không có dòng ĐỎ — sống đúng dự kiến: chứng tỏ chính chốt `rc` là thứ bắt lỗi Python |

## Chưa chạy trước push

Ghi ở Issue #1978 và PR, không chép ngược vào ứng viên.

| gate | trạng thái | chỗ ghi |
|---|---|---|
| review mã offline Codex trên exact head | not_run lúc viết tệp (lượt 1 trên `d229369` là `changes_requested`) | Issue #1978 trước push (M12) |
| Windows M3 trên ASUS (`ASUS-LAPTOP`), nền và ứng viên cùng lệnh, Git Bash | not_run trên head này (đã đo trên `d229369`; head đổi nên phải đo lại) | Issue #1978 trước push |
| canary `display_title` (dispatch thử khô trên nhánh ứng viên) | not_run: cần ứng viên trên GitHub | Issue #1978 và PR |
| CI exact head | not_run: cần push | PR |
| `full_mutant_audit` (M9) | not_run | PR |
