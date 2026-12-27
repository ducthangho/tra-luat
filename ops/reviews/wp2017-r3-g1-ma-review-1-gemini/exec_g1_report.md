# Báo cáo executor wp2017 r3 g1 (Issue #2017)

- Executor: `claude-opus-5-6`, `claude_code`, `machine/local` (Desktop Windows). Lease `wp2017-r3-g1-claude`.
- Nhánh `agent/wp2017-r3-g1-claude`, 1 commit, **chưa push**.
- `HEAD`: `cc72d7de75ff8012328c220827b64adc5213c318`
- `HEAD^{tree}`: `879cbb77cc1e5503f8ae3916af720c0dc2050b2b`
- `HEAD^` = base: `783301a63ec75118dccb5dd2b19c37eb9e4cf173`
- Đặc tả: sha256 tự đo khớp `15158507c2eb5825b40c8c82daf9f3f955ab996130e0b959fc4afa28e8b107b4`.
- `git status --porcelain --ignored` ngay sau commit: rỗng.

## A1: ĐẠT (đo trên HEAD)
- `numstat`: 27 tệp, +49/-49; tập tệp trùng khít `write_set` của lease; `git diff --check` rc=0.
- 27/27 tệp UTF-8 LF không BOM.
- Quét `6\\?\.0\\?\.3`: đúng 6 dòng ngoại lệ đóng.
- `.github/workflows/`: đúng 19 cặp dòng, mỗi cặp chỉ khác chuỗi phiên bản.
- `khoa_cong_cu.json`: chỉ đổi L11, thứ tự khóa giữ nguyên.

## Test bắt buộc trên Windows (Python 3.12.10, chạy trên cây làm việc trước commit, cùng nội dung)
| Phép | Kết quả |
|---|---|
| `python -B -m unittest discover -s ops/tool_manager -v` | rc=0, `Ran 53 tests`, `OK`, 0 skipped |
| AST 3 tệp `.ps1` | 0 lỗi cả 3 |
| `ops/vm/cap-nhat-cong-cu_test.ps1` | rc=0, `81/81 ca QUA` |

Máy đang cài PyYAML **6.0.3**, không phải 6.0.5. Tôi không cài lại. Các test trên kiểm chuỗi ghim, không chứng minh mã chạy được với PyYAML 6.0.5; phần đó thuộc CI.

## Test thêm (ngoài yêu cầu tối thiểu)
| Phép | Kết quả |
|---|---|
| `bash -n` hai script | rc=0 |
| `canh_tuoi_audit_test` | rc=0, `TONG: DAT` |
| `kiem_dong_wp_mo_lai_test` | rc=0, `TONG: DAT` |
| `lease_publish_test`: riêng `t137`, `t159` | ĐẠT cả hai |
| `BAM_GATE_REGISTRY` | tự tính ra `78ba5698…`, khớp; base ra `04baa0e3…` |
| `$DauVanCi` (tính lại bằng Python) | 4 khóa mới + 4 khóa cũ khớp; `gate`, `gate-ops` lệch sẵn trên base (nợ nền) |
| `ci_provenance`: kiểm hai workflow | ứng viên đạt; đưa tệp base 6.0.3 vào thì đỏ (`pip`, `B.c10`, `B.c51`) |
| `kiem_lease_pr_test` | rc=1, 22/24. Base cũng rc=1 với đúng hai ca ấy (`UnicodeEncodeError` do bảng mã console). Đặt `PYTHONUTF8=1`: rc=0, 24/24 + 21/21 |
| `cong_cu_test` (`BAN_KINH=manh`) | rc=1. 59/59 ca đạt (2 bỏ qua), cổng cây thật ĐẠT; đỏ ở phép tự kiểm song song vì `WinError 1455` (hết paging file, máy đang chạy nhiều test). Chạy riêng phép ấy trên HEAD: `ĐẠT`, `LOI = 0` |
| `actionlint` 1.7.7, 12 workflow | không shellcheck: rc=0. Có shellcheck: 11 tệp rc=0; `ops-thu-hoi-admission.yml` treo quá 40 giây trên cả ứng viên lẫn base |

## Chưa đo được
- `ci_provenance_test` trọn bộ: bị cắt ở trần 1500 giây tôi đặt.
- `ci_dang_ky_test` trọn bộ: bị cắt ở 1500 giây. Phần đã chạy: `ĐĂNG KÝ 44/44`, `LAUNCHER WINDOWS 4/4`, `RUFF CI 3/3`; 25 dòng đỏ, đều thuộc họ `wp1460` (độ sâu đệ quy). Base chạy dở tới cùng mốc cũng có đúng 25 dòng đỏ, đều họ `wp1460`.
- `lease_publish_test` trọn bộ, `t32` bằng chính bộ PowerShell, A2 trên Linux, CI của PR, K7.

## Ghi chú cho bộ điều phối
- `origin/master` đã tiến lên `9bf300c6` (PR #2016, #2021), không giao với 27 tệp. Lease `wp2000-r3-g1-claude` rút hạn 06:06:30Z, trước khi cấp lease này (06:10:13Z).
- Máy không có danh tính git; commit dùng `Claude <noreply@anthropic.com>` qua biến môi trường, như các commit executor trước. Không sửa git config.
- Một lệnh kiểm `t32` bằng cách nạp hàm PowerShell động bị từ chối quyền; đã thay bằng phép tính Python chỉ đọc.
- Trong lúc làm đã `git fetch` (nhánh và tag). Hiện vật để lại, xóa được: `lam-viec/` (script, log) và `nen-base/` (clone của base).
