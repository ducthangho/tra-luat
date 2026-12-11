# WP1663 r20 — Giữ định danh stage đến lúc sử dụng

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

Kế thừa r19 commit `6cad7b725e0fd38b05ce3db3e8f4dcef91585af0`, SHA-256 `b528c31387f9f829ac438f6c9dce1430e6d0b53eeb32aceea78b183b93110a43`. Đầu vào g19 `5974ec82dea6ee4dbaeaee18683078db0cb1f21a`, tree `4e6fa6e0b475a002373b265811b9466fa9d3ed00`. Ứng viên mới có duy nhất cha `0587d3c5656ab32fd494bb92cd9d0db3a1475193`. [R19](https://github.com/ducthangho/tra-luat/blob/6cad7b725e0fd38b05ce3db3e8f4dcef91585af0/ops/specs/wp1663-thi-cong-r19.md) · [Kết quả thi công g20](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7624915237)

## Phần sửa bổ sung từ g19

- `.claude/dev/chay-cong-windows.ps1`
- `.claude/dev/chay-cong-windows_test.ps1`
- `.claude/dev/packet_loop_markdown_stage.py`
- `.claude/dev/packet_loop_markdown.py`

Giữ trần cộng dồn 12 đường dẫn, 4.500 dòng thêm từ nền. So tám blob kế thừa còn lại với g19. Không ghi vào `.claude/dev/packet_loop_test.py` hoặc `.github/workflows/ci.yml` trong vòng này. Giữ phân vai Claude Code Opus 5.5 High thi công trên Desktop, Astra XHigh khác họ và một lượt Claude độc lập khi có đủ điều kiện.

## Bổ sung cho `parser-directory-object-identity`

Hai mô-đun Python tham gia cùng hợp đồng giữ định danh từ lúc cấp, tạo stage, kiểm inventory đến khi thực thi parser. Caller hiện hữu tiếp tục dùng giao diện đường dẫn canonical. Luồng riêng từ wrapper dùng tham chiếu đối tượng đã mở có vòng đời và định danh nhận dạng xác minh được. Stager chỉ tạo dữ liệu trong đối tượng do lượt sở hữu. Consumer dùng chính phiên giữ định danh cho cả xác minh inventory và việc mở công cụ parser. Việc kiểm tên trước hoặc sau thao tác không thay thế việc ràng buộc trong thời gian sử dụng. Giữ nguyên kiểm hash, giới hạn dữ liệu và quy tắc file/directory hiện hữu. Không diễn giải một chuỗi đường dẫn do bên gọi cung cấp thành quyền dùng đối tượng bất kỳ.

Windows giữ quyền sở hữu qua lúc stager hoặc child mở stage, lúc thu dọn và lúc công bố biên nhận. POSIX phải chứng minh quan hệ này tới cả các subprocess parser. Khi thiếu bằng chứng, báo lỗi và giữ nguyên dữ liệu ngoài quyền sở hữu. Không dùng thao tác dọn theo tên nếu khả năng bảo toàn đối tượng chưa được chứng minh, và không coi trạng thái giữ lại là kết quả đạt của ca yêu cầu dọn sạch. Giữ nguyên hậu điều `receipt.json` và các ca thời hạn đã duyệt ở r19. Dùng dữ liệu tổng hợp kiểm thành công trên đối tượng thuộc lượt, từ chối khi không chứng minh được định danh/quyền sở hữu, và bảo toàn hiện vật đối chứng.

## Handoff và nghiệm thu

Claude được dùng terminal trong phạm vi đã cấp. Nếu phiên hiện tại vẫn yêu cầu xác nhận tệp nhạy cảm, dùng lời nhắc phê duyệt của Claude Code cho đúng tệp hoặc giao thống nhất diff trong kết quả phiên cho dispatcher. Dispatcher xác minh stdout digest, model, exact head, phạm vi diff và áp khớp nguyên bản trong checkout cô lập. Giữ bằng chứng quyền ghi tách với Trust. Thực hiện đúng các ca giữ thao tác của r19. M4 xác minh bundle mới trước M3. Giữ mức E2 26 verdict mã hợp lệ và 21 lời gọi Codex theo phê duyệt 7623812618. Audit và duyệt merge tiếp tục neo exact SHA.
