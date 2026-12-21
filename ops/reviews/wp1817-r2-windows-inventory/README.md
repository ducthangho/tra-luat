# #1817 r2 · Bảng kiểm nền Windows trước thi công

B là master 30866b0807c382ffc6df4141e51f3938b1680bb0. [Nguồn](https://github.com/ducthangho/tra-luat/blob/30866b0807c382ffc6df4141e51f3938b1680bb0/.claude/dev/launcher_test.py) · [Đặc tả](https://github.com/ducthangho/tra-luat/blob/e6adee751c42b0c7fdc2ae435b79d5124c76fe07/ops/specs/wp1817-r2.md).

Danh sách tĩnh đã lập trước khi thay mã. [inventory.json](inventory.json) chứa 483 ID, dòng khai báo cùng điều kiện, dòng trả về và lý do trong mã gốc. Chạy python -B map_cases.py tại đây trong bản sao có B để tái tạo. Không có đầu vào là kết quả chạy. Không thay tập của #1813.

- Gọi mọi ID trên cả hai SHA tương ứng. Mọi ID mới đều bắt buộc qua. Tất cả ca không thuộc danh sách ứng viên nền tảng đều bắt buộc. Không bỏ ca lỗi mạng, pip, venv, tài nguyên, quyền hoặc công cụ. Không nhận kết quả từ SHA khác.
- 109 ID có guards, gồm các nhánh trực tiếp và ba hàm trợ giúp có nhánh Windows. Chỉ xét đúng lý do và dòng đã kê, không suy diễn từ tên. Xác nhận nhánh không đổi, B và T có cùng skip do nền, có bằng chứng qua trên nền thích hợp và có reviewer xác nhận theo A5. Thiếu một vế thì giữ bắt buộc và chặn. Các lý do chung như “bo qua tren Windows” cần đối chiếu cả thân ca.
- Hai ID có partial yêu cầu kiểm riêng. r927_lenh_run_ghi_effort_va_sandbox_vao_run_json thực hiện phần effort trước khi thiếu /proc. r1252_doi_to_tien_thu_muc_luot có thể bị Windows từ chối đổi tên thư mục còn mở và cũng có đường lỗi tạo symlink. Không loại hai ID này theo bảng guards. Nếu báo skip chưa đáp ứng A5 thì chặn K6 và trình chủ kho. Không diễn giải skip thành passed.
- Giới hạn phân tích là AST cấp module, điều kiện đã nêu và các lời gọi trực tiếp được kiểm riêng. Không chứng minh đường động, tính tương đương hay kết quả Windows. Mọi dè dặt còn mở đều giữ ca bắt buộc. Không dùng bảng này thay nhật ký gốc hoặc làm tệp đầu vào K6.
