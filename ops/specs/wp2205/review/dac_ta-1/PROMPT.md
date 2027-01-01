Bạn là reviewer ĐẶC TẢ độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc trên đúng commit HEAD `ceb4d4c71c6b93209a2d3ccd3d552b3d0f77a923` được giao (không sửa bất kỳ tệp nào trong workspace, không commit, không push, không gọi mạng hay ghi GitHub; chỉ ghi duy nhất một tệp kết quả JSON bên ngoài workspace tại đúng đường dẫn `{KET_QUA_FILE}` do launcher cấp).

Đối tượng review:
- Đặc tả: `ops/specs/wp2205-r1.md` (packet `wp2205`, revision `1`, Issue `#2205`, `loai`: `"dac_ta"`, `luot`: `1`, `doi_tuong` sha256: `"eea4873afae5dcf1bcb1e69979471939202a4f7a16a137b8a736eb6599ff431e"`).
- Tệp nghiệm thu và bằng chứng đi kèm trên cùng commit: `ops/specs/wp2205/r1/nghiem_thu.py` và `ops/specs/wp2205/r1/ket-qua-win.txt`.

Bối cảnh nhiệm vụ (#2205 — nợ P3 `M01` lớp `cach-ly-moi-truong-ca-long` từ `wp2181` PR #2207):
- Nạp lại `.claude/dev/packet_loop_test.py` trong cùng tiến trình kích hoạt `_ep_git_co_lap(os.environ)` ở mức module (dòng 116), làm đổi/xoá biến `GIT_*` của tiến trình đang chạy và không hoàn nguyên.
- Đây là review ĐẶC TẢ lượt 1 (chưa cấp lease, chưa sửa `.claude/dev/packet_loop_test.py` trên nhánh này).

Yêu cầu tự đo và kiểm tra độc lập (không nhận lời khai suông, nhưng KHÔNG chạy trọn bộ test đầy đủ vì quá lâu; chỉ kiểm tĩnh/AST hoặc chạy phép kiểm ngắn dưới vài chục giây trong bộ nhớ/thư mục tạm ngoài workspace nếu cần, rồi dọn sạch thư mục tạm):
1. Kiểm danh tính và hình thức đặc tả:
   - `sha256(ops/specs/wp2205-r1.md)` đúng bằng `"eea4873afae5dcf1bcb1e69979471939202a4f7a16a137b8a736eb6599ff431e"`, kết thúc dòng LF (`0` byte CR), khớp grammar `_spec_merge` trong `.claude/dev/packet_loop.py` (`packet_id: wp2205`, `revision: 1`, H1 `# wp2205 r1 — ...`).
   - Ba dòng khai trần đầu tệp (`ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `ADR-0069`): kiểm 3 phép đo OID land của `ADR-0053` và `ADR-0055` trên `origin/master` trong git history có sẵn.
   - Đọc `.claude/skills/soan-spec/SKILL.md`, `docs/PROTOCOL_DA_PHIEN.md` (§1, §8, §8.3, §12), `docs/adr/0053*`, `0055*`, `0067*`, `0068*`, `0069*`, `0072*`, `0073*`; chạy `python .claude/dev/packet_loop.py doctrine-scan --root .` xác nhận `rc=0`.
2. Kiểm tính đầy đủ của kiểm kê và thiết kế kỹ thuật trên `.claude/dev/packet_loop_test.py` (tại nền `9ed46910aa280bbde8a4d26b41a016c1920d2a6b`):
   - Quét AST toàn bộ `.claude/dev/packet_loop_test.py` xem ngoài 4 biên B1 (`case_dot_bien_test_khai_bao_chay_va_giet_dung_ca`), B2 (`_legacy_main`), B3 (`_carrier1174`) và B4 (`case_cham2181_dau_cuoi`), trong `23` lời gọi AST `spec_from_file_location` của tệp còn điểm nào khác nạp lại `packet_loop_test.py` trong cùng tiến trình làm đổi `os.environ` không.
   - Áp thử `ap_bien_doi_2205` của `ops/specs/wp2205/r1/nghiem_thu.py` trong bộ nhớ trên `.claude/dev/packet_loop_test.py`: kiểm `BAM_NEN`, `8` mỏ neo khớp đúng `1` chỗ, `BAM_MOI`, kích thước diff `+398/-21` dòng trên `1` tệp (dưới trần `ADR-0053`: 6 tệp / 450 dòng thêm), tính duy nhất mỏ neo của toàn bộ `17` đột biến `t2205_*` và các đột biến `t2181_*` sẵn có, và băm `BAM["_legacy_main"]` trong `case_cham2181_khoa`.
3. Kiểm độ chặt của nghiệm thu `A1`–`A5`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`, `chua_do_duoc` và `Lời miễn`:
   - Mỗi mục tiêu chiếu đúng vào `write_set` (L2); mỗi con số có đơn vị và mốc đo (L1, L5); mỗi tiêu chí `A1`–`A5` có điều kiện đỏ thật (L3) và thời điểm chạy đúng `ADR-0072` Q1–Q4; `luat_dung` tuân thủ L7 (không ngân sách mềm, không tự đặt điểm hỏi ngoài mã E); băm `sha256` của `nghiem_thu.py` và `ket-qua-win.txt` ghi trong bảng mục 6 khớp byte thật trên commit.
   - Xét cả bốn chế độ hỏng trên từng biên (bỏ khôi phục, nổ ngoại lệ sau lúc nạp bên trong khối `with`, quên xoá khoá mới thêm, và mất cô lập Git bên trong lượt lồng / rò `sys.modules`) xem 4 ca `cham2205_*` và 17 đột biến `t2205_*` có chỗ nào xanh giả hoặc đỏ oan không.

Luật phân mức và xuất kết quả:
- Mức `P0` tới `P3`; `approve` chỉ khi `0` finding `P0`, `P1`, `P2` còn mở (`P2` trở lên phải là lỗi khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, bỏ sót điểm rò rỉ thật đang hoạt động, vi phạm luật repo/ADR, hoặc lời khai/con số/băm sai sự thật; góp ý hành văn nhỏ là `P3`).
- Mỗi finding (nếu có) mang một `class_slug` ổn định (khớp `^[a-z0-9]+(?:-[a-z0-9]+)*$`), quét trọn cả lớp trước khi báo, nêu rõ `id`, `muc`, `class_slug`, `đường_dẫn:dòng`, bằng chứng tự đo và cách sửa đề nghị. Luôn có bảng lớp ở bản in kể cả khi `approve` (0 finding).
- **BẮT BUỘC ghi tệp JSON `verdict_lop.v1`** (UTF-8, JSON chuẩn) vào đúng đường dẫn `{KET_QUA_FILE}` với đúng 12 khoá theo `ADR-0069` Q5:
  - `"schema"`: `"verdict_lop.v1"`
  - `"packet_id"`: `"wp2205"`
  - `"loai"`: `"dac_ta"`
  - `"luot"`: `1`
  - `"doi_tuong"`: `"eea4873afae5dcf1bcb1e69979471939202a4f7a16a137b8a736eb6599ff431e"`
  - `"luc"`: thời điểm UTC hiện tại dạng `"YYYY-MM-DDTHH:MM:SSZ"`
  - `"reviewer"`: `{"provider": "anthropic_claude", "model_family": "claude"}`
  - `"nguon"`: `"Claude offline spec review wp2205 r1 luot 1"`
  - `"ket_luan"`: `"approve"` hoặc `"changes_requested"`
  - `"findings"`: danh sách `[{"id": ..., "class_slug": ..., "muc": ...}]` (`[]` nếu không có finding)
  - `"bang_lop"`: danh sách `[{"class_slug": ..., "finding_ids": [...], "trang_thai": "mo"|"dong", "muc_cao_nhat_con_mo": "P0"|...|"P3"|null}]` (`[]` nếu lượt 1 có 0 finding)
  - `"doi_chieu"`: `[]` (bắt buộc rỗng ở lượt 1)
- Sau khi ghi `{KET_QUA_FILE}`, tự chạy lệnh kiểm tra:
  `python .claude/dev/packet_loop.py kiem-verdict "{KET_QUA_FILE}"`
  và xác nhận `rc=0`, đồng thời kiểm `git status --porcelain` trong workspace vẫn rỗng (`0` dòng).
- Bản in cuối cùng trên stdout LÀ sản phẩm bàn giao, không có lượt sau. Dòng không rỗng CUỐI CÙNG của stdout phải đúng nguyên văn một trong hai dòng:
  `KET_LUAN: approve`
  hoặc
  `KET_LUAN: changes_requested`
