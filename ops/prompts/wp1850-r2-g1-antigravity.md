# Giao việc thi công wp1850 r2, thế hệ 1

Bạn là Executor duy nhất (`x-agy`, Antigravity Helium). Bạn sửa mã, tự đo và nộp MỘT commit cục bộ. Bạn không review, không duyệt, không merge.
Trả lời và ghi báo cáo bằng tiếng Việt.

## 0. Kiểm trước khi sửa. Lệch bất kỳ mục nào thì DỪNG, không sửa gì, in `DUNG_PREFLIGHT: <mục, giá trị thấy>`
1. Workspace là clone cách ly; `git rev-parse HEAD` = `f053fdcebb200503b57474f95fd86346199dc855`; tree = `9c8c7fce2179c5b0ce71bb5284a640af5933fafc`; `git status --porcelain` rỗng.
2. Trong thư mục hồ sơ (`--add-dir`), so SHA-256:
   - `r2.md` = `7969714c7a6716c51c11dc814adb1c94ec6781cabdc45ca43da0964a5d609c17` (đặc tả đóng băng, `spec_hash`)
   - `R3.md` = `056451317d14d66467377cc0f799c84e3f09d6f26122701a3f812c036b0ddab7` (hợp đồng nghiệm thu mà r2 dẫn)
   - `lease.yaml`: `lease_id: wp1850-r2-g1-antigravity`, `revision: 2`, `generation: 1`, `spec_hash` như trên, `mission_issue: 1862`, `review_class: sensitive`, chưa quá `lease_expires_at_utc`, và băm của CHÍNH tệp prompt này = `prompt_sha256_required`.
3. Đọc hết r2 §3.4, §4, §6 và R3:1030–1386 trước khi viết dòng đầu tiên. r2 thắng R3 ở các mục r2 §6.2 ghi `THAY` hay `BỎ`.

## 1. Được ghi đúng ba tệp
- W: `.claude/dev/chay-cong-windows.ps1`
- H: `.claude/dev/chay-cong-windows_test.ps1`
- RT: `.claude/dev/packet_loop_parser_runner_test.py`

R (`.claude/dev/packet_loop_parser_runner.py`) và mọi tệp khác giữ nguyên byte và mode. Hồ sơ `--add-dir` chỉ đọc.
Cấm: push, fetch, đổi remote, mở PR, gọi GitHub, tạo lịch hay dịch vụ, sửa cấu hình máy, dùng khóa API, đọc tệp bí mật, chạm thư mục ngoài workspace (trừ thư mục tạm do chính bạn tạo). Chỉ dừng tiến trình do bạn mở.
Không chạy `runner.qualify()` hay phép đo native; chúng thuộc `wp1685-tach-b`. Không tạo `launch.json`.

## 2. Việc phải làm (tóm tắt; nguyên văn ở r2 §4 là chuẩn)
**W**
1. `CongBo-KetQuaCaller`: đường công bố duy nhất cho nhánh caller. `Chay-ChuoiParser` chỉ ghi ý định `$kq.nen.Add('tam-dung')`. In đúng một lần, rồi mới ghi đồng bộ `packet-loop kill-check.log`, khởi tác vụ kiểm dừng nền, và gọi `tam-dung` nhiều nhất một lần. Giữ nguyên bảng RC, ba dòng biên nhận, dòng `parser caller`, một lần thêm `$step`.
2. `Goi-LenhParser`: `try/finally` ngay sau khi Start thành công; tách lỗi đọc luồng khỏi EOF; quá hạn thì giết không chờ.
3. `Doc-TickNguyen` là nguồn tick nguyên duy nhất; `Doc-Gio` dẫn xuất từ nó. Số học nguyên có kiểm tràn ở `Chay-Cong` (nhánh hạn tuyệt đối) và `Goi-LenhParser`; bỏ `Ceiling` và `Max(1, …)`; `ms == 0` thì xả không chặn đúng một lượt rồi thoát vòng. Không sửa nhánh hạn tương đối.

**H và RT**
4. Một hàng đợi JSONL và một tiến trình RT `--p5-queue` mỗi ca cần sổ; giữ `--chon` và `main()`.
5. Nạp AST đủ danh sách ở r2 §4.2 mục 1; xóa `Doc-Gio` giả; ca H chỉ thay `Doc-TickNguyen`.
6. `t47`: named pipe cục bộ, biến chỉ đọc `P5LedgerEndpoint`, hiệu chuẩn listener, đếm `accepted` tới sau việc nền.
7. `t56` qua `Chay-PacketLoop` thật; `t71` thêm probe gọi `Chay-Cong` thật.
8. `tc-cua-runner-C-tru-D` theo `E3-B`: đọc `deadline` truyền vào `supervise`, sạch `95.000000`.

## 3. Năm chỗ bộ ca của G2 chưa phân biệt được
Đo thử trên G2: 136/141 cặp mutant đã đỏ đúng lý do. Các mutant dưới đây còn sống hoặc chưa áp được, nên ca mới của bạn phải làm chúng đỏ. Nêu hành vi mà ca phải quan sát; đừng viết ca chỉ khớp một chuỗi mutant.

| Mutant | Ca | Ca mới phải quan sát được |
|---|---|---|
| `m-C-1` | `RT tc-cua-runner-C-tru-D` | Giá trị `deadline` tới `supervise`: sạch 95.000000; `m-C-1` 100.200000; `m-C-4` 100.000000 |
| `m-ket-3` | `RT tc-ket-sai`, biến thể 1 | R3:1258: đường sạch từ chối ở `hop_le(ket)` và không hề gọi phép thử nối (`checked`); ca G2 chỉ kiểm "có từ chối". r2 §4 không nhắc lại, nhưng r2 §6.2 giữ nguyên yêu cầu này |
| `m-W-1` | `H t47` | `accepted == 0` khi W sạch, `> 0` khi W mở `P5LedgerEndpoint` rồi nuốt lỗi |
| `m-W-8` | `H t71` | `Chay-Cong` chờ xả đúng 300 ms tại 59.700000, không có sàn 1 giây |
| `m-W-11` | `H t56` | Phán quyết in lúc C, trước dòng `kill-check.log`, trước `tam-dung` và trước khi việc nền xong |

Không làm yếu ca nào đang có: 136 cặp còn lại phải vẫn đỏ được. Giữ dòng chẩn đoán của ca nếu không cần đổi.

## 4. Trần
- `git diff --numstat 0587d3c5656ab32fd494bb92cd9d0db3a1475193 HEAD`: đúng 14 tệp, tổng dòng thêm ≤ 9400. G2 đã dùng 8924, nên còn 476. Vượt thì DỪNG và báo; không nén mã, không xóa ca.
- Một run tối đa 90 phút. Sắp hết giờ mà chưa xong: để cây ở trạng thái phân tích được, commit phần đã làm với tiền tố `WIP:` và khai rõ phần thiếu.

## 5. Tự kiểm trước khi nộp, chạy THẬT và lưu lệnh, stdout, stderr, mã thoát của từng lệnh
1. Biên dịch R và RT bằng Python 3.12; phân tích W và H bằng pwsh 7.
2. 149 ID RT (`python -X utf8 -I -B … --chon <ID>`; trên Windows thiếu `-X utf8` thì dòng `FAIL` có dấu làm chính lệnh in bị lỗi bảng mã; với pwsh, đặt code page console 65001 trước khi chạy), digest manifest `a69d5e9f9cdf86211573286894378d6a4bd47e510124b714f3cb6186967bc799`.
3. 28 ID H (`pwsh -NoProfile -File … -ChiCa <ID>`), digest manifest `116bb0a926477c74ce52251eb953ebe11a355f9f23bd12a2fa0979374e48f93d`.
4. Với năm mutant ở mục 3: áp trên bản sao tạm, chứng minh sạch xanh và mutant đỏ tại đúng phép kiểm.
5. `git diff --check 0587d3c5656ab32fd494bb92cd9d0db3a1475193 HEAD`; `git diff --name-status f053fdcebb200503b57474f95fd86346199dc855 HEAD` ra đúng ba tệp; `git status --porcelain` rỗng.

Số đo của bạn là tự kiểm. T3 nghiệm thu 136 ID / 141 cặp do phiên khác chạy trên commit của bạn. Không khai `ĐẠT T3`.

## 6. Nộp
Một commit, cha trực tiếp là G2, thông điệp `wp1850 r2 g1: …`. Ghi `BAO-CAO-X-AGY.md` và thư mục log vào thư mục ra được chỉ ở lời gọi, không ghi vào cây. Báo cáo gồm:
- SHA commit, tree, numstat theo tệp và tổng;
- từng mục ở phần 2 và 3: chỗ sửa (`tệp:dòng`), ca đo, kết quả;
- bảng lệnh, mã thoát, đường dẫn log;
- **mọi vị trí I/O mới hay đổi trong W**, để người review đọc;
- nguồn của từng đoạn mã không tự viết; không có thì ghi "không có";
- điều chưa làm, chưa đo hay đo không được, ghi đúng như vậy.

Gặp chỗ đặc tả mâu thuẫn hoặc phải sửa tệp thứ tư: DỪNG và báo, không tự chọn.
