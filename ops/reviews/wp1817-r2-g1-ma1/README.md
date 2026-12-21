# #1817 r2/g1 · ma/1 · blocked

B 30866b0807c382ffc6df4141e51f3938b1680bb0. T b310f7c452816b72ee08f36454f4f0dc2da3ccd6, tree 934b150fa639bbc58c01479f9895f10c365c96c6. Từ B chỉ đổi .claude/dev/launcher_test.py +208/−7. SHA-256 của bundle cục bộ 0aafa573b70fba304364038f763ba60d9475d684195ee25a1ad2b995e4cfef31. Không đưa mã lên GitHub.

[Đặc tả](https://github.com/ducthangho/tra-luat/blob/e6adee751c42b0c7fdc2ae435b79d5124c76fe07/ops/specs/wp1817-r2.md) · [Lease](https://github.com/ducthangho/tra-luat/issues/1817#issuecomment-7914877182) · [Bàn giao](https://github.com/ducthangho/tra-luat/issues/1817#issuecomment-7915434297) · [Verdict](reviewruns/2a9cfd8e/stdout.log) · [run.json](reviewruns/2a9cfd8e/run.json) · [Bảng lớp](../../specs/wp1817/review/verdict_lop/ma-1.json).

Antigravity phiên mới trên DESKTOP-T9R33P2, độc lập, chỉ đọc, yêu cầu gemini-4-neon-high, model thực phục vụ và chi phí không đo được. Launcher rc=0, snapshot sạch, đối chiếu hash stdout, Git và đầu vào đầu/cuối. Review tĩnh kết luận blocked, không phải approve. Không chạy M3 trên T chưa được duyệt.

Selftest Linux trên T 1792/1792 rc=0. fast.py qua 8 ca nhắm đích và 87 neo harness. compare.py có 87 dòng B/T không lệch kết quả chấm, dữ liệu giả. focused.py 9/9 đột biến bị giết đúng ca, gồm 5 mới. Không suy các kết quả đó thành đạt A5 hay M9. Không chạy script trực tiếp trong checkout được review.

## Kiểm tra độc lập sau verdict

Đối chiếu [14 ID trong F-01](blocked-cases.md) trên B và T. Tất cả đều có nhánh LA_WINDOWS trả chuỗi và đều nằm ngoài phần mã mới. Ví dụ t55 kiểm hợp đồng cần trên Windows nhưng tự bỏ qua do thiếu shim phù hợp. Không thể biến skip đó thành passed, loại khỏi tập để qua K6 hay thay bằng lượt riêng. A5 chặn khi hợp đồng thực hiện được trên Windows nhưng thiếu fixture. Sửa chính sách bỏ qua không thuộc r2.

Với F-02, inventory.py liệt kê vị trí return có giá trị trong các hàm @ca và đi theo lời gọi trả về hàm cục bộ. Cách tái tạo trong thư mục tạm với mã nguồn của từng SHA là python inventory.py <đường-dẫn-launcher_test.py> base-returns.json và tương tự với T-returns.json. Chạy classify.py và audit.py để kiểm lại. Kết quả [B](base-classified.json) có 483 ID, [T](T-classified.json) có 486 ID. Cả hai có 170 mục return trên 145 ID, tính cả lời gọi trung gian. Có 36 mục phụ thuộc môi trường, 4 mục thực thi một phần, 14 mục thiếu fixture, 66 mục cần rà riêng hợp đồng shell và 27 mục cần kiểm nền. 12 mục là lời gọi và 11 mục có nhánh không chạy trên Windows. Các số đếm theo vị trí và đường gọi, không phải số ca được miễn. Không có mục nào tự động được loại khỏi K6. Phân tích tĩnh không chứng minh diễn tiến động, alias hoặc điều kiện đầu vào thực tế. Không thay bảng trước đo r2.

## Đề nghị E3

Giữ nguyên tiêu chí. Tách công việc tiền đề bổ sung fixture thật trên Windows. Trước hết tách nhóm CLI giả và PATH (t03, t55, t60, t108), nhóm quản lý vòng đời tiến trình (t28, t33, t50, t72, t76, r925), nhóm bridge và thao tác tệp (t125, t126, hai ca r484). Rà nhóm shell và ca chạy một phần theo hợp đồng từng ID. Không mở rộng phạm vi thi công của lease r2. Không tạo đường miễn, không dùng dữ liệu thật trong fixture và không thay chốt đo kết quả. Nếu nhóm tiền đề cũng vướng cùng điều kiện nghiệm thu, phải chốt phạm vi và phép đo riêng trước khi cấp quyền. Sau khi giải quyết mâu thuẫn, trình revision mới kèm bảng đối chiếu nguồn, lease mới và xét lại F-03, F-04, giữ ID và lớp của ma/1.

F-03 cần thêm phản chứng lỗi đọc tệp, phản chứng stderr hỏng, trường hợp False, chuỗi đánh dấu giữa dữ liệu và kiểm đầy đủ tuple. F-04 cần đồng nhất phép kiểm rc khác 0 ở hai điểm gọi và thêm ca rc=None. Không sửa ứng viên sau verdict blocked, chờ xử lý theo §3.2.
