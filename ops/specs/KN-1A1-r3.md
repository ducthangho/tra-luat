# KN-1A1 r3 — Đặc tả trình duyệt cho #1687

Bản thay thế trình duyệt từ candidate-03. Giữ nguyên nội dung kỹ thuật của ứng viên đã được rà. Hiệu lực của bản này phụ thuộc vào quyết định duyệt đúng băm của r3.

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

- packet_id: KN-1A1; revision: 3;
- `packet_issue`: #1687.
- `nguon_cap_viec`: [#1687](https://github.com/ducthangho/tra-luat/issues/1687), phần tách KN-1a từ [#1470](https://github.com/ducthangho/tra-luat/issues/1470), nhận hợp đồng ADR-0069 Q5 sau khi [#1677 đã land và đóng](https://github.com/ducthangho/tra-luat/issues/1677#issuecomment-7672545305).
- `review_class`: `sensitive`, theo #1687 và Protocol §8 cho tệp điều phối. Khai lớp review riêng với phạm vi thẩm quyền E4/E5.
- `write_set`: `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`.
- `ngoai_pham_vi`: K4, cổng cấp lease/merge, đường bắt buộc, sổ quyết định, ghi trạng thái và bộ đếm nhiều lượt thuộc các phần việc khác. Lệnh này là bộ kiểm biên nhận cục bộ, độc lập.
- `pham_vi_e`: Không chạm E4 vì chỉ đọc tệp cục bộ do người gọi cung cấp. Không chạm E5 trong phạm vi r3 vì lệnh độc lập, không đổi người có thẩm quyền, cổng cấp lease hay cổng merge. [ADR-0067](https://github.com/ducthangho/tra-luat/blob/4e9c47a1f094215efbc8882d0930ede64fb3ea28/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md#L23)
- `luat_dung`: Protocol §3.2.1 về nguồn và băm đặc tả, §4–5 về lease và write set, §8 về review và assurance. ADR-0052/0055 về lượt review, ADR-0053 về trần kích thước, ADR-0069 về dừng sớm.
- `hinh_dang_ke_thua`: `khong_ap_dung`. Đây là lát triển khai KN-1A1 đã lập kế hoạch, không phải Packet khắc phục mang bộ đếm lớp từ một lượt thi công trước.

## Mục tiêu và phép đo nghiệm thu

1. `muc_tieu` cho `.claude/dev/packet_loop.py`. Đăng ký lệnh cục bộ và kiểm hai đầu vào theo đúng các luật bên dưới. `nghiem_thu`: ca hợp lệ đòi `rc=0`, ca sai đòi `rc=12`. Bỏ đăng ký lệnh hoặc bỏ điều kiện kiểm tương ứng làm ca nghiệm thu đổi màu.
2. `muc_tieu` cho `.claude/dev/packet_loop_test.py`. Giữ các ca hợp lệ, các ranh giới kết luận và các ca âm bên dưới trên các runner hiện có, gồm Windows. `nghiem_thu`: cả hai ca âm tiền nhiệm đòi `rc=12`. Thiếu điều kiện đối chiếu finding mang sang làm ca VÁ HỜ đỏ. Thiếu điều kiện so đúng tập lớp làm ca lớp đóng dư đỏ.

## Số đo nền

- Đối chiếu ngày 14-12-2026, kiểm lại ref lúc 10:40 UTC. Nền đề xuất là [`master` `4e9c47a1f094215efbc8882d0930ede64fb3ea28`](https://github.com/ducthangho/tra-luat/commit/4e9c47a1f094215efbc8882d0930ede64fb3ea28), tổ tiên bằng chính nó tại mốc đo. AST của `build_parser` trên blob đúng OID có `where`, `kiem-merge`, `kiem-dong-wp` và chưa có `kiem-verdict`. Nền xác nhận hành vi mới chưa được triển khai.
- So hai tệp với mốc mở #1687 `69a2caf064e58f57f00b56abf39de030509b5e23`: `packet_loop.py` +2/−1 dòng, `packet_loop_test.py` +31/−0 dòng. Đây là số đo chênh nền, còn ước lượng triển khai khoảng 415 dòng lấy từ Issue #1687 ngày 12-12-2026. Trần đang khai áp mức tối đa 6 tệp, 450 dòng thêm theo ADR-0053, trong phạm vi ghi đúng 2 tệp của #1687. [So sánh hai nền](https://github.com/ducthangho/tra-luat/compare/69a2caf064e58f57f00b56abf39de030509b5e23...4e9c47a1f094215efbc8882d0930ede64fb3ea28)
- Cùng mốc đối chiếu, file ADR-0053 và ADR-0055 hiện diện ở từng OID khai và vắng ở cha thứ nhất. Cả hai OID nằm trên first-parent của nền. ADR-0069 đã land qua #1677. Dự kiến một lượt Codex review mã offline đầu tiên, với mức giữ trước theo ADR-0041, điều kiện cấp lượt sau theo ADR-0052 và trần lời gọi theo ADR-0055.
- Phạm vi đã khai chồng cả hai đường dẫn với [#1695](https://github.com/ducthangho/tra-luat/issues/1695) và chồng `packet_loop_test.py` với [#1693](https://github.com/ducthangho/tra-luat/issues/1693) và [#1657 g13](https://github.com/ducthangho/tra-luat/issues/1657#issuecomment-7668208061). Giữ thứ tự đã quyết #1687 trước #1695. Phiên điều phối đối chiếu lại quyền giữ tệp khi xét lease.
- `chua_do_duoc`: Kết quả thực thi các fixture mới, phép đổi màu và kết quả Windows. Đo trên bản mã exact head sau triển khai. Khi nghiệm thu, đọc đầu ra của bộ kiểm thử và job Windows tương ứng.

## Phạm vi

Giữ `packet_id` là `KN-1A1`, lớp `sensitive`, phụ thuộc KN-1A0 (#1677) đã land. Giữ hai tệp `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py` cùng trần 450 dòng của #1687. [#1470](https://github.com/ducthangho/tra-luat/issues/1470) · [#1687](https://github.com/ducthangho/tra-luat/issues/1687) · [Biên nhận đóng KN-1A0](https://github.com/ducthangho/tra-luat/issues/1677#issuecomment-7672545305)

Thêm đúng một lệnh cục bộ `python .claude/dev/packet_loop.py kiem-verdict TEP [--truoc TEP]`. Lệnh chỉ đọc tệp verdict hiện tại và, từ lượt 2, tệp lượt liền trước do người gọi cung cấp. Lượt 1 dùng một tệp. Kết quả `rc=0` nghĩa là biên nhận hợp lệ theo Q5, kể cả khi verdict là `changes_requested` hoặc `blocked`. Thiếu đầu vào cần thiết, dữ liệu sai hoặc lỗi đọc/đo trả `rc=12` với lý do ngắn. Lệnh độc lập với K4, luồng bắt buộc, sổ quyết định và bộ đếm lớp. Lệnh không truy cập mạng hay ghi state. [ADR-0069 Q5](https://github.com/ducthangho/tra-luat/blob/4e9c47a1f094215efbc8882d0930ede64fb3ea28/docs/adr/0069-dung-som-vong-va.md#L78)

## Luật biên nhận

- Áp đúng tập khóa, kiểu và miền giá trị của Q5 cho từng object. Kiểm JSON UTF-8, khóa duy nhất và số hợp lệ. Kiểm `schema`, `packet_id`, `loai`, số nguyên `luot`, SHA đúng độ dài theo `loai`, thời điểm UTC hợp lệ và `nguon` có nội dung. Object `reviewer` gồm hai chuỗi có nội dung `provider` và `model_family`. Đây là phép kiểm trường vai trò trong biên nhận. Xác minh danh tính và tính độc lập của reviewer thuộc quy trình review.
- Kiểm các finding có ID duy nhất, slug đúng mẫu trong kho và mức từ P0 đến P3. `bang_lop` có đúng tập lớp có finding hiện tại hợp với các lớp còn mở ở lượt trước. Mỗi hàng ghi đúng tập ID của lớp, mở khi có finding và ghi mức nghiêm trọng cao nhất, đóng thì ghi `null`.
- Lượt 1 có `doi_chieu` rỗng. Từ lượt 2, tiền nhiệm khớp `packet_id` và `loai`, có số lượt ngay trước và thời điểm sớm hơn. Áp các luật cấu trúc và kết luận của Q5 lên chính biên nhận tiền nhiệm. ID trong `findings` của tiền nhiệm và `finding_id_truoc` trong `doi_chieu` của nó đều duy nhất trong từng danh sách. Tập `class_slug` trong `bang_lop` của tiền nhiệm phải đúng bằng hợp tập `class_slug` từ `findings` và `doi_chieu` của chính biên nhận tiền nhiệm. Mỗi lớp có đúng tập ID của finding thuộc lớp ấy, mở khi có finding với mức cao nhất tương ứng, đóng khi không có finding và ghi `null`. `doi_chieu` của tiền nhiệm lượt 1 phải rỗng. Với tiền nhiệm từ lượt 2, kiểm trường, nhãn và bằng chứng của từng dòng. Mỗi dòng mang nhãn khác `ĐÃ VÁ THẬT` phải có finding cùng ID và cùng lớp ngay trong `findings` của tiền nhiệm. Lỗi ở bất kỳ điều kiện nội tại nào trả `rc=12`. Không đọc lượt xa hơn. Với dữ liệu không được cung cấp, không xác nhận độ phủ, ID hay lớp đối chiếu so với lượt trước của tiền nhiệm, hoặc xuất xứ các lớp đóng không có finding tại tiền nhiệm. Bảng đối chiếu phủ mỗi finding trước đúng một lần, giữ đúng slug, dùng một trong bốn nhãn Q5 khi so ở dạng NFC và có bằng chứng. Finding mang nhãn khác `ĐÃ VÁ THẬT` phải còn cùng ID và slug ở lượt hiện tại. Không truy ngược chuỗi qua lượt trước đó.
- `approve` chỉ hợp lệ khi mọi lớp mở có mức P3. `changes_requested` cần ít nhất một lớp mở. `blocked` áp các luật cấu trúc và chuyển tiếp trên, với miền mức đúng Q5. [ADR-0069 Q5](https://github.com/ducthangho/tra-luat/blob/4e9c47a1f094215efbc8882d0930ede64fb3ea28/docs/adr/0069-dung-som-vong-va.md#L84)

## Nghiệm thu đề xuất

Dùng fixture cục bộ trong `packet_loop_test.py` để xác nhận lượt 1 hợp lệ, cặp hai lượt hợp lệ và ranh giới của ba kết luận. Đo `rc=12` khi thiếu tiền nhiệm, sai trường reviewer hoặc kết luận, không khớp lượt/định danh, sai tập lớp/đối chiếu hoặc tệp lỗi. Ca âm dữ liệu giả cho finding mang sang. Khi kiểm lượt 3, tiền nhiệm lượt 2 có dòng `VÁ HỜ` cho `F1` nhưng thiếu `F1` trong `findings` của chính nó. Các phần còn lại hợp lệ theo dữ liệu được cung cấp. Kỳ vọng `rc=12`. Ca âm cho lớp đóng dư. Khi kiểm lượt 3, tiền nhiệm lượt 2 có một hàng lớp đóng `lop-du` trong `bang_lop` với `finding_ids` rỗng và mức `null`, nhưng slug đó không có trong `findings` lẫn `doi_chieu` của tiền nhiệm. Các phần còn lại hợp lệ theo dữ liệu được cung cấp. Kỳ vọng `rc=12`. Ca chạy trên các runner hiện có, gồm Windows. Ưu tiên dùng lại bộ đọc JSON nghiêm ngặt, `SLUG_RE` và `RC_GATE` của `packet_loop.py`. [Bộ đọc JSON](https://github.com/ducthangho/tra-luat/blob/4e9c47a1f094215efbc8882d0930ede64fb3ea28/.claude/dev/packet_loop.py#L2968) · [Bộ kiểm thử hiện hành](https://github.com/ducthangho/tra-luat/blob/4e9c47a1f094215efbc8882d0930ede64fb3ea28/.claude/dev/packet_loop_test.py)

## Một khác biệt xác minh được

Mốc đọc cho bản nháp này là `master` `4e9c47a1f094215efbc8882d0930ede64fb3ea28`. So với mốc `69a2caf064e58f57f00b56abf39de030509b5e23` ghi khi mở #1687, `.claude/dev/packet_loop_test.py` đã thêm 31 dòng và xóa 0 dòng. Mốc này dùng để đối chiếu bộ kiểm thử hiện tại. [So sánh hai commit](https://github.com/ducthangho/tra-luat/compare/69a2caf064e58f57f00b56abf39de030509b5e23...4e9c47a1f094215efbc8882d0930ede64fb3ea28)
