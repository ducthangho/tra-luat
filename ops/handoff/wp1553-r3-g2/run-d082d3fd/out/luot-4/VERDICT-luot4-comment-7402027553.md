## Verdict review Codex offline lượt 4 — wp1553 r3 g1, ứng viên `432b8cb` (ADR-0060 M12, §8.3)

**KET_LUAN: changes_requested** — 1 finding P2 (W06), lớp `seam-khong-co-rang` (tái mở; lần đầu có finding trong packet). Lớp `module-a-ket-luan-phu-thuoc-nen`: **DA_VA_THAT**. L8 bản 2 (đã sửa): **`khop_va_fail_closed`**.

| | |
|---|---|
| reviewed_sha | `432b8cbb46b19c4b754f4888263a57b62854a90d`, tree `b364e9b7c76ce775dc497272b9e20cbe374c94ab`; cha a097d5a → d3f6c85 → 160a604 → b866b42 |
| spec | `ops/specs/wp1553-r3.md` sha256 `2e83c11b…c3852` (khớp) |
| handoff đã đọc | nhánh `claude/handoff-wp1553-r3-432b8cb` @ `6228e36`, handoff.yaml sha256 `39bebdb4…285a`, bundle `c778340b…048f` |
| reviewer | Codex CLI 0.173.0 qua `.claude/dev/launcher.py run`, run `5fe8202d`, `trang_thai: xong`, `ma_thoat 0`, 3825,4 s; model phục vụ đo được `gpt-6-astra` (`DO_DUOC`), effort `high` |
| prompt | sha256 `37ef802bc1c8bd202bf5e9dfce03dc7404f6c97c934b6117c5878d286949c505` |
| stdout | sha256 `fa618f89…3e05`, dòng cuối `KET_LUAN: changes_requested` |
| VERDICT.json | sha256 `d9529b68ce1a43379a62c677844ce041b1d9c460e62a8a1cdfb02a97a8550528` (chia phần ở các comment kế tiếp); `kiem_verdict_lop.py --vong 4`: `HOP_LE (§8.3): 1 finding, 6 lop` |
| VERDICT.md | sha256 `d6fdf286cf367909dcbcfa1c0fee73750a30395d2a06ece77e1647bacb5232e0` (chép nguyên văn dưới) |
| Trần Codex | lời gọi 4/10 (ADR-0055) |

Bản này là bản chiếu; nguồn là tệp có băm trong workspace điều phối.

<details><summary>VERDICT.md nguyên văn</summary>

Review MÃ wp1553 r3 g1, lượt 4: **changes_requested**, một finding **W06 P2** còn mở. Phạm vi là review offline; Windows/M3, M9 và duyệt nguyên văn E5 vẫn do điều phối/chủ kho hoàn tất trước merge.

**W06 — khôi phục khả năng bắt lỗi listdir sau guard gốc** (`seam-khong-co-rang`). Hai mutant `c2:_ten:138:8` và `f:_ten:138:8` bị w09 giết ở `b866b42`, nhưng đúng thay đổi `return {}` thành `pass`/`None` ở dòng139 của H lại sống qua 94 ca. Guard gốc mới khiến ca tên sai rẽ ra trước nhánh lỗi `listdir`; chưa có ca thay thế cho thư mục thật có `lstat` thành công nhưng `listdir` lỗi. Điều này vi phạm yêu cầu không GIET→hạng khác. [Đối chiếu](scan_comparison.json) và [chạy lại cùng ca H trên hai nguồn](scan_regression_replay.json) xác nhận hồi quy.

Các mutant ấy **không tương đương**: [probe độc lập](scan_survivor_probe.log) bơm PermissionError/FileNotFoundError/ValueError cho thấy H trả `{}` và `kiem_mien` trả `[readback]`, còn mutant ném UnboundLocalError hoặc trả None làm consumer ném AttributeError. Mutant mới `b:chon_provenance:153:37:ve1` cũng sống dù gán thêm lý do `symlink` sai khi root là tệp thường. Cần bổ sung ca/đột biến khóa các nhánh này rồi quét lại. Đây là thiếu sót kiểm thử; chưa phát hiện mã H hiện tại cho qua sai luật B. Các vị trí chính: test dòng1719 và1973; module dòng139 và153. Không sửa repo trong phiên review.

Đã xác minh HEAD `432b8cbb46b19c4b754f4888263a57b62854a90d`, tree `b364e9b7c76ce775dc497272b9e20cbe374c94ab`, chuỗi cha và SPEC SHA-256 `2e83c11bfabe33880f750d3efa80cacda949868ce226000198a13461c09c3852`. Diff đúng bốn tệp write set, +689/−102, tổng 791 trong trần 1000. Không mạng; repo giữ nguyên; mọi bản sao, đột biến và log nằm trong `work/`.

| Lớp | Đối chiếu lượt trước |
| --- | --- |
| `module-a-ket-luan-phu-thuoc-nen` | `DA_VA_THAT` |
| `ca-mo-hinh-thay-do-ban-dia` | `DA_VA_THAT` |
| `ca-duong-vao-khong-doc-lap` | `DA_VA_THAT` |
| `archive-loc-mat-du-lieu-kiem` | `KHONG_DO_DUOC` |
| `seam-khong-co-rang` | `VA_MOT_PHAN` |
| `ca-windows-bo-qua-im-lang` | `KHONG_DO_DUOC` |

Phép đo từng lớp nằm trong `prior_class_status` và `class_table` của [VERDICT.json](VERDICT.json). U = F = {`module-a-ket-luan-phu-thuoc-nen`}, tỷ lệ 1/1 (100%). Không có slug mới; trạng thái lớp `seam-khong-co-rang` tái mở, lần đầu có finding của lớp này trong packet là lượt4, đếm1. Lớp module vẫn mang ba lần có finding ở lượt1,2,3, không reset hay tăng lên4 khi chưa chứng minh lỗi sản phẩm cùng cơ chế. Hai lớp W02/W03 mỗi lớp một lần; archive và Windows-skip chưa có finding trong packet, archive giữ bốn lần kế thừa ngoài packet. W06 P2 vẫn chặn approve dù F/U đạt100%.

L8 được chấm **`khop_va_fail_closed`** về hành vi mã, không đề nghị sửa chữ; W06 vẫn mở về độ đủ của test. [Oracle độc lập](oracle.json) gồm 125 bảng định danh: không lệch luật B, không tên mới được nhận so lượt 3. [Lưới riêng](matrix.json) có 499 ô, bao phủ ngoại lệ, inode 0, định danh trùng, hardlink thật, các vai tên và đường vào. Unknown thuộc danh mục đều chặn; root inode 0 vẫn nhận khi loại đã biết đúng ngoại lệ ghi trong L8. Tổ tiên trước root có số lần bơm tác động bằng 0: đó là giới hạn không hỏi, không phải lỗi bị nuốt.

Phép bác W05: H cho qua 0/21 ô so với 18/21 ở lượt 3; mở rộng FileNotFoundError/RuntimeError là 0/35 so với 24/35. [Vi sai gốc](root_diff.log): 385 ô, 79 đổi, 0 ô mới nhận, 16 ô cũ nhận nay từ chối. Các ô không lỗi và inode 0 giữ nguyên cả kết quả lẫn lý do; lý do ở ô lỗi gốc thay theo quyết định của chủ kho. [Mô hình NTFS](native_model.log) có 0 khóa fail-open ở H so với 15 ở mã cũ; đây không phải phép đo Windows bản địa.

Đã rà đủ 11 chỗ gọi đọc tên/stat/nội dung trên đĩa trong module, ghi từng đường chốt trong `consumer_scan`. Tên suy từ danh mục đi qua `_ten`, ba gốc qua `_lstat`. Đường dẫn đầu vào tường minh do caller đưa, tổ tiên trước gốc, và TOCTOU giữ giới hạn có trước. Consumer L8 ngoài module biến ngoại lệ thành không đo được, không thành đạt. Không suy kết luận thành chứng nhận mọi loại alias/reparse hoặc cây đang thay đổi.

[84/84 đột biến w_*](mutant_detail.log) bị giết bằng đúng ca đích; 28 `w_an_so_*` và 4 `w_goc_*` không chết giả do AttributeError/TypeError. Hai đột biến w13 bị bắt vì đổi lý do từ chối, không khai là cho qua. Lưới một ẩn số có hai hành vi quan sát như lời khai; đủ khóa việc một ẩn số phải chặn. [Ô bổ sung hai ẩn số](distinguish.json) phân biệt được “chỉ loại chính nó” với “dung thứ một mục”, không cần sửa suite chỉ để tăng số hành vi.

| Phép kiểm | Kết quả tự chạy |
| --- | --- |
| Module, ba lượt dưới churn | mỗi lượt rc0, 80/80 ca, 242/242 đột biến, tự kiểm phân hạng đạt; Wave C 14/14 ca, 15/15 đột biến |
| Consumer L8 | rc0, 40/40 ca, 145/145 đột biến |
| land_evidence_nguon --root . | rc0, 0 vi phạm, 0 không đo được, TỔNG ĐẠT |
| cong_d2b_* | rc0, 20/20 ca; bổ sung 79/79 đột biến GIET đúng đích |
| git diff --check | rc0 |
| R3 base/H | 182 hồ sơ, 111 DAT/71 DO, rc1 ở cả hai; output giống từng byte |
| Ruff F, bốn tệp | base/H đều [0,0,3,13], delta 0 |

Churn là tiến trình khác tạo/xóa trong `work/tmp`, nằm dưới `/tmp` và là TMPDIR chung thực tế; suite tự tạo thư mục riêng bên trong. Ba lượt đều xanh. Hai tiến trình churn đã tạo/xóa 1.711.780 và 249.710 mục; không ghi trực tiếp ngoài `work/`.

Bộ quét ghim chạy trên các hàm đổi và các helper liên quan, dùng nguồn/test của từng mốc, chỉ chỉnh ROOT tìm fixture. Đây là TAP_CON, không thay M9:

| Mốc | Đột biến | GIET | SONG |
| --- | ---: | ---: | ---: |
| `f40e2f4` | 148 | 147 | 1 |
| `7991e83` | 193 | 190 | 3 |
| `b866b42` | 187 | 184 | 3 |
| `432b8cb` | 190 | 184 | 6 |

Không có VO_CAN/LOI_CHAY trong kết quả cuối. [Đối chiếu](scan_comparison.json) ghép theo toán tử, hàm và thay đổi nguồn, không theo số dòng: **hai GIET→SONG từ b866b42**, không có chuyển hạng đó từ base/7991e83 ở các điểm còn tương ứng. Sáu SONG ở H gồm ba tương đương có trước và ba không tương đương nêu trong W06. [Sổ đối chiếu](scan_ledger.json) ghi từng điểm mất neo do đổi thiết kế (39/65/32 theo ba mốc), nhóm kiểm thay thế và mọi mutant sống; không tính mất neo là GIET. Lỗi dựng giàn thiếu PYTHONPATH ban đầu được lưu riêng và đã chạy lại thành công. rc0 của scanner chỉ xác nhận chạy xong, không làm xanh điều kiện không hồi quy.

M3 Windows **required / not_run**: còn thiếu đo Windows bản địa đúng H/base (Python 3.12.10 và 3.13.17), đủ ca/đột biến không skip âm thầm, NTFS thật và vai gốc, receipt/khóa/định danh, Windows CI. M9 **required / not_run**: còn thiếu `full_mutant_audit` CI thành công đúng H cùng provenance/readback. Không dùng Linux hay mô hình để đóng hai gate này. Bước 4/7 toàn phần chưa được chứng nhận bởi các phép đo subset ở đây.

Kết quả kiểm định cấu trúc: [kiem_verdict.txt](kiem_verdict.txt). Chi tiết lệnh, rc, lý do chết, từng ô lưới, U/F và các giới hạn ở [VERDICT.json](VERDICT.json).

KET_LUAN: changes_requested

</details>


---
_Generated by [Claude Code](https://claude.ai/code)_