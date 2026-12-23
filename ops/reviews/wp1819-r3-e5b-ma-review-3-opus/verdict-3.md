**Kết luận: `approve`.** F10 (`do-tac-dung-phu-thieu-lop`) đã vá thật trên HEAD `bc760a6318d2f0d31f7f1f188ffe99ca7bcf202f`. Không còn finding mở, cũng không phát sinh lỗi mới. Tôi không sửa tệp nào trong workspace.

Bản ghi đã ghi vào [ket-qua.json](file:///C:/tl-win/tl-runs-1819-e5b/2488f884/ket-qua.json): 5.679 byte, UTF-8 LF, sha256 `01234785ae38f9dc2ee194906aa7a54b4308bff4153fa98f160e171f86e62488`, `luc` = `2026-12-23T05:50:03Z`. Lệnh `packet_loop.py kiem-verdict --truoc ma-2-ket-qua.json ket-qua.json` trả `kiem-verdict HỢP LỆ: wp1819 ma-3 ket_luan=approve`, rc=0.

**Danh tính lượt review:** `ma-3` · provider `google_antigravity` · execution_surface `antigravity` · transport `machine/local` · model_family `claude` (claude-opus-5-5-high qua `agy sub`, run `2488f884df7e4c06b2fc7c1a7460cc72`).

## Kiểm tra trước khi review (đều khớp)
- **Commit:** `HEAD` = `bc760a6…`, tree = `c87032e3…`, `HEAD^1` = base `da746b72…`.
- **Workspace sạch:** `git status --porcelain` rỗng trước và sau. Tôi đã xác minh hai thư mục bị ignore `.claude/.packet_state` và `.claude/dev/__pycache__` có từ trước phiên này, không phải do tôi tạo.
- **Phạm vi diff:**
  - Numstat 151 + 297 = 448/0, đúng 2 tệp trong write_set.
  - `diff --check` rc=0, không có CR.
- **Tệp đầu vào:** sha256 của spec (`da4733e8…`) và của bản ghi ma-2 (`ceb961e5…`) tính lại đều khớp.

## Gate đã chạy
| Lệnh | Mã thoát | Kết quả |
|---|---|---|
| `python -B -m unittest discover -s ops/mission_shadow -p test_start.py` (Py 3.12.10, DESKTOP-T9R33P2) | 0 | Ran 8, OK, 0 skip; đúng 60 dòng `MUTANT … result=KILLED`, đúng thứ tự bảng; sha256 stdout LF `bcfe2b74…`, khớp bản S5 của điều phối |
| `packet_loop.py kiem-verdict --truoc …` | 0 | HỢP LỆ |

**Passed:** 2 lệnh trên. **Failed / skipped:** không có.

**Not_run:**
- Python 3.13 cục bộ: đường dẫn managed 3.13.17 không tồn tại.
- Linux: không chạy được tại máy này. Các lần chạy ASUS (Py 3.13) và WSL (Py 3.14) trong `s5_cross_platform_v3.json` chỉ để tham khảo; tôi không tự xác minh nên không tính là passed.

## Đối chiếu F10
**Thay đổi so với `c48780f` (bản ma-2 review):**
- `start.py`: chỉ đổi cách dựng `ev` sang gán khóa trực tiếp. Hành vi không đổi.
- `test_start.py`: siết `check_ast_policy` theo ba điểm trong prompt, và thêm 5 mẫu vào `s4b_negative_samples`.

**Quét tĩnh `start.py`:**
- 34 lời gọi `type()`, tất cả đều nằm trong phép so `is` / `is not`.
- Không có `isinstance`.
- Lời gọi duy nhất có đối số khóa là `json.dumps`.

**Phản chứng chạy ngoài repo (scratch, `python -B`):**
- **81 mẫu xấu đều bị từ chối:** 76 mẫu chèn vào trong hàm và 5 mẫu ở cấp module/hàm mới. Gồm 3 mẫu của ma-2; các cách đưa `type(x)` ra ngoài phép so `is`; `type` nhiều đối số hoặc có keyword; `default=` / `cls=` / `**` trong `json.dumps`; keyword ở mọi lời gọi khác; `isinstance` sai dạng; hằng float/bytes; gán lại hoặc che tên `type`; walrus; f-string; `getattr`; `lambda`.
- **10 mẫu hợp lệ đều được nhận.**
- **26 bản M4B đều bị từ chối.**

**7 đột biến trong RAM trên `check_ast_policy`:**
- Bỏ ràng buộc ngữ cảnh của `type()`, hoặc nới luật keyword về như cũ: đều bị `s4b_negative_samples` phát hiện.
- 5 đột biến còn sống: bỏ giới hạn kiểu hằng (`Constant`), giới hạn `isinstance`, số đối số của `type()`, tập khóa của `json.dumps`, hoặc yêu cầu giá trị hằng.

Tôi không xếp 5 đột biến này thành finding. Chúng chỉ là lớp phòng thủ chồng lên nhau hoặc tương đương, không mở lại đường truyền callable, gọi gián tiếp hay I/O. Bản thân HEAD vẫn từ chối đúng các mẫu đó; spec chỉ bắt buộc đối chứng cho danh sách M4B, không bắt mỗi điều kiện của policy phải có test riêng. Tôi đã ghi điểm này vào `bang_chung`. Nếu muốn khóa chặt hơn, có thể thêm mẫu âm như `type("C", (), {}) is dict` hoặc `isinstance(x, open)`, nhưng việc này không chặn approve.

## Nội dung bản ghi
- `findings`: `[]`.
- `bang_lop`: đúng 1 phần tử — `do-tac-dung-phu-thieu-lop`, trạng thái `dong`, mức cao nhất `null`.
- `doi_chieu`: đúng 1 phần tử — `wp1819-r3-ma1-F10`, nhãn `ĐÃ VÁ THẬT`.

Script phản chứng và script ghi bản ghi nằm trong thư mục scratch của phiên này, ngoài repo.
