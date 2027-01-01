# Review đặc tả `wp2205` r1, lượt 1 (HEAD `ceb4d4c7`)

**Kết luận: `approve`.** Không có finding P0, P1 hay P2 nào; còn 2 finding P3. Bản ghi `verdict_lop.v1` đã ghi vào `runs/bbdcc7a9/ket-qua.json`, và `kiem-verdict` trả `HỢP LỆ`, `rc=0`. Workspace còn sạch (`git status --porcelain` ra 0 dòng). Tệp tạm đặt ngoài workspace đã xoá hết.

## Tôi đã tự đo những gì

**1. Danh tính và hình thức đặc tả**
- sha256 của `ops/specs/wp2205-r1.md` là `eea4873a…`, có 0 byte CR, 178 dòng.
- Gọi thật `_spec_merge` với lease giả (`packet_id` `wp2205`, `revision` 1) thì ĐẠT. Hai phản chứng `revision=2` và `packet_id=wp2206` đều bị từ chối.
- ADR-0055 `@d2e3052d` và ADR-0053 `@8ab10079`: đo cả ba phép mỗi OID. `cat-file -e <L>:adr` ra `rc=0`, `<L>^1:adr` ra `rc=128`, OID nằm trên first-parent của `origin/master`, clone không shallow.
- `doctrine-scan` trả `rc=0` (quét 21 tệp).
- Băm hai tệp kèm khớp bảng mục 6: `7ebb044c…` và `2db4dd62…`.

**2. Kiểm kê và phép biến đổi**
- Tệp `packet_loop_test.py` giống hệt nhau (blob `8bb12561`) ở `4a92bff9`, `9ed46910`, `404dc4ee`, HEAD và cả `origin/master` hiện tại (`70d67489`). sha `38f01a2b…`, 23.901 dòng, 1.758.339 byte.
- Quét AST ra đúng 23 lời gọi `spec_from_file_location`, 23 `exec_module` và 1 `exec(compile)`. Chỉ 4 điểm nạp lại `packet_loop_test.py` là B1–B4, khớp đúng số dòng đặc tả ghi.
  - 16 điểm còn lại nạp `packet_loop.py` hoặc module cổng. Tôi đo nạp thật `packet_loop.py`, `kiem_dong_wp_gate.py`, `bien_nhan_v2.py`: `env_diff` rỗng cả ba.
  - `trung2188` gọi `manh.main` trong `patch.dict(os.environ, clear=True)`.
  - Có đúng 7 hằng chuỗi script con chứa `exec_module`.
  - Không có `import packet_loop_test` nào.
- Áp `ap_bien_doi_2205` trong bộ nhớ:
  - 8 mỏ neo, mỗi cái khớp đúng 1 chỗ; `BAM_NEN` và `BAM_MOI` đạt.
  - Ra sha `64afc7ba…`, khớp nhật ký.
  - `git diff --numstat` cho `398/21`, không có lỗi khoảng trắng.
  - Thử thêm trên nền nhánh `wp2250`: áp vẫn sạch, vẫn `398/21`.
- Mỏ neo đột biến:
  - 17 đột biến `t2205_*` và 17 đột biến `t2181_*` đều khớp đúng 1 chỗ trong bản mới.
  - So toàn bộ 2.429 đột biến cũ giữa nền và bản mới: không mỏ neo nào gãy. Chỉ một đột biến sản phẩm (`bo_kiem_chep_protocol`) đổi số lần khớp trong tệp test, mà với đột biến sản phẩm thì số đó không được đọc.
- `BAM["_legacy_main"]` trong `case_cham2181_khoa` bằng `d338be3a…`, đúng giá trị `BAM_MOI`.

**3. Độ chặt của nghiệm thu và bốn chế độ hỏng**
- Tôi soát logic từng ca `cham2205_*` với từng đột biến: bỏ khôi phục, chỉ khôi phục trên đường thành công, khôi phục bằng `update` nên quên xoá khoá mới thêm, chỉ bọc `exec_module`, bỏ cô lập bên trong lượt lồng, rò `sys.modules`. Chế độ nào cũng có một khẳng định `Chot2205` riêng bắt được.
- Lỗi giàn được nâng thành `CliSapDo`, tức bị xếp là tín dụng giả theo `_phan_loai_giet`. Tôi không thấy chỗ nào xanh giả hay đỏ oan.
- Thời điểm chạy A1–A5 khớp `ADR-0072` Q1–Q3. Việc chạy `--cot B` trên nền được miễn theo đoạn cuối Q3 (phép đo delta môi trường).
- Cú pháp các dòng miễn khớp `packet_loop.py`: `windows: <H> mien`, `full_mutant_audit: <H> mien`, và `mien_cong: … D2 — …`.

## Các finding

| id | mức | class_slug | vị trí | bằng chứng tự đo | đề nghị sửa |
|---|---|---|---|---|---|
| F01 | P3 | `bang-chung-do-thieu-neo-bam` | `ops/specs/wp2205/r1/ket-qua-win.txt:8`, `:38–51` | Nhật ký chạy một bản sao `C:\tl-win\…\nghiem_thu.py` nhưng không ghi sha256 của bản sao ấy. Phần A2 chỉ còn đoạn cuối: thiếu dòng `nền: 21/21 đạt` và 26 dòng `ok … → giết`. Chỉ sha đầu ra của `AP` tái lập được bằng tệp đã commit. | Ghi sha256 của NT vào dòng `BAT_DAU`, hoặc chạy từ đường dẫn `ops/specs/...`. Giữ trọn output A2. |
| F02 | P3 | `khoi-phuc-sys-modules-pham-vi` | `nghiem_thu.py:476` (B3) | Đo thật: sau một khối `with mock.patch.dict(sys.modules, {...})`, mọi module import lần đầu bên trong khối (ví dụ `tarfile`) đều bị gỡ khỏi `sys.modules`, không chỉ khoá `wp1174_native_exact_h`. Rủi ro thấp vì `_carrier1174` chạy ở cuối `main`. | Khai hệ quả này trong đặc tả, hoặc chỉ `pop` đúng khoá ấy trong `finally`. |

## Bảng lớp

| class_slug | finding_ids | trạng thái | mức cao nhất còn mở |
|---|---|---|---|
| `bang-chung-do-thieu-neo-bam` | F01 | mo | P3 |
| `khoi-phuc-sys-modules-pham-vi` | F02 | mo | P3 |

KET_LUAN: approve
