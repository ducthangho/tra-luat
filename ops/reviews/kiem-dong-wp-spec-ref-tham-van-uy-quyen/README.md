# Tham vấn thiết kế: hướng "uỷ quyền cho bộ thu" cho Issue #1985 — TƯ LIỆU, không phải đặc tả

Ghi ngày 27-12-2026, phiên `session_015GtxraH13nkXQVTQ5HbqjQ` (executor của `kiem-dong-wp-spec-ref-4` r2).

**Trạng thái:** chủ kho chọn để `kiem-dong-wp-spec-ref-7` (hướng chép luật, chỉ vá F01/F02 của `-6`) đi tiếp. Thư mục này chỉ là
tư liệu cho trường hợp `-7` lại dừng cứng. Nó không cấp việc, không phải đặc tả, không phải review của packet nào.

**Câu hỏi được tham vấn:** thay vì để `packet_loop.py` chép luật `spec_ref` của `ops/kiem_dong_wp_gate.py` rồi chứng minh tương
đương (hướng của `-spec-ref` … `-7`), cho `_kiem_spec_ref` nạp blob `origin/master:ops/kiem_dong_wp_gate.py` và gọi thẳng
`doc_dac_ta`. Mười quyết định sơ bộ Q1–Q10 nằm ở `BRIEF.md` §3. Chủ kho đã đồng ý theo khuyến nghị trước khi biết `-6`, `-7` tồn tại.

| Tệp | Nội dung |
|---|---|
| `BRIEF.md` | bản tóm tắt chung giao cho cả hai AI (sha256 trong `codex/run/run.json`, khoá `prompt_sha256`) |
| `codex/POSITION.md` | lập trường Codex vòng 1 (974 s, rc 0, `codex/run/run.json`), có nhật ký phép đo §6 |
| `codex/scratch/*.py` | nguyên mẫu và script đo của Codex (dựng trên `cc8e782`, chạy ngoài cây) |
| `agy/POSITION.md` | lập trường Antigravity (`gemini-helium-xhigh`, đường `sub`, máy ASUS; 1 736 s, rc 0; `agy/run/`). Lấy từ trường `response` của `agy/run/stdout.log`. Script đo của agy nằm trên ASUS ở `D:\tl-win\session_015GtxraH13nkXQVTQ5HbqjQ\tv1\scratch`, chưa chép về |
| `agy/BRIEF-agy.md` | bản tóm tắt agy nhận (cùng `BRIEF.md`, đổi đường dẫn Windows, thêm bối cảnh `-6`/`-7`, trả kết quả trong câu trả lời vì headless không được ghi tệp) |

**Tóm tắt lập trường Codex:** đồng ý hướng uỷ quyền (Q1, Q4, Q7, Q8). Sửa Q2: nạp blob của master cục bộ bằng
`git --no-replace-objects`, ghi OID đã dùng, chỉ áp cho kho tin cậy. Sửa Q3: chốt N3 thành bảng 10 phép biến đổi M1–M10, mỗi phép
một ca đích. Sửa Q5: không tái dùng định danh `-6`. Sửa Q6: không tự thêm điểm chờ. Sửa Q9: vắng khoá chỉ không đọc blob bộ thu.
Sửa Q10: thêm `null`, thứ tự lỗi, D2/D3 đỏ, lỗi bất ngờ, dấu vết đối số. Nguyên mẫu khoảng +30 dòng sản phẩm; M1–M10 đều phân
biệt được bằng ca có tên. Rủi ro chính: chạy mã nạp từ ref đòi tin kho và máy chạy cổng (§4 của POSITION).

**Tóm tắt lập trường agy:** đồng ý hướng uỷ quyền, cấp ID mới (vd `-8`), neo nền theo master lúc soạn (sau PR #1992), không mang
script đối chiếu bảng của `-5`/`-6`/`-7` sang. Nguyên mẫu +31/−0 dòng sản phẩm (so bản `-7` +430 dòng, sát trần 450); 15/15 ca CLI
Q10 đạt; 12/12 đột biến M01–M12 bị giết; ca mốc `r1187_*` xanh. Siết Q8: chặn blob rỗng, bắt `SystemExit` khi `exec`, kiểm
`callable` và `issubclass(…, Exception)`. Q7: chỉ in tên kiểu (chuỗi thoát `\0` lọt qua cả hai bộ đọc YAML và làm bộ thu ném
`ValueError`). Ghi nhận ngoài phạm vi: `_yaml_cay` ném thẳng `RecursionError` trên YAML lồng sâu, không nằm trong `except` của
`cmd_kiem_dong_wp`. Câu hỏi mở cho chủ kho: nạp trong tiến trình hay bọc tiến trình con để cô lập token (chậm hơn ~1–1,5 s).

**Hai bên cùng kết luận, đo độc lập:** hướng uỷ quyền; ID mới; N3 là danh sách đột biến hữu hạn trên các dòng mới; chỉ in tên kiểu
ngoại lệ; không `_die` khi nạp hỏng; `doc_dac_ta(root, ls, None, None, None)` an toàn khi có khoá; hai bộ đọc YAML cho cùng mapping
trên 1 495 blob lease thật, cùng bác 99 blob. **Chưa làm:** vòng 2 (hai AI đối chiếu chéo phép đo của nhau) không chạy, vì chủ kho chọn để `-7` đi tiếp.
