# WP1655 r5 — Sửa và review theo lớp đến khi đóng toàn bộ finding

packet_id: wp1655
revision: 5
windows: required
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

Định danh lâu dài là issue #1655. Bí danh lịch sử WP1634-A của các manifest cũ được nối 1:1 vào issue này; mọi call, lớp, source SHA và biên nhận được kế thừa.
Hồ sơ tổ tiên của Packet #1655: đặc tả revision 4 ở `d78b36b571391e303461172e0da241970b542cb0:ops/specs/wp1655-readiness-r4.md`, SHA-256 `91dc0b241601f2308175846ed5f73471b83f929806686a4512c54dfffb2a98fb`. Kế thừa mọi tiêu chí sản phẩm áp dụng, lịch sử, nguồn review, số lượt đã dùng. Mục tiêu bổ sung là 0 P0/P1/P2/P3 mở; chủ kho không chọn miễn P3.

Mốc nguồn `12b315d2b0737e9bd7bf13226096f56e007d11c2`, tree `00a94c91fdfbba8cf7a1ca03f6123ecffeadfdf1`, nền sản phẩm tại lúc lập hồ sơ `a9524655fe6e5a6953172e038bde37b7926bffe9`. Bắt đầu từ generation 3; lease sinh sau khi kiểm lại holder/base. SHA kế nhiệm được ghi tại các handoff hữu danh, kèm cả cây, cha, nhánh và source bundle. Lịch sử gốc vẫn đọc được. [Verdict đầu vào](https://github.com/ducthangho/tra-luat/issues/1655#issuecomment-7523145512)

## Phạm vi sửa

- `.github/actions/registry-journal/action.yml`
- `.github/actions/registry-journal/index.cjs`

## Bảng nguồn cho từng finding

| Slug nguồn trong sổ M1/M2 | Mức | Nhóm thao tác |
|---|---|---|
| `end-allowlist-drops-authentic-failure` | P3 | `ket-qua-va-nguon` |
| `inspect-omits-carry-manifest` | P3 | `ket-qua-va-nguon` |
| `broker-begin-failure-keeps-unit-active` | P3 | `trang-thai-sau-ack` |
| `session-capability-job-wide-env` | P3 | `pham-vi-capability` |

Slug nguồn không đổi. Nhóm thao tác là cách phối hợp bản vá, không tự gộp các lớp để đổi mẫu số. Nếu reviewer chứng minh cùng một lớp gốc, bắt buộc bảng nối hai chiều, lý do và đối chiếu trên nguyên tập finding theo §8.3.

## Nghiệm thu

Đối với writer của B phải có A integrated, đối với writer của C phải có B integrated (§5). Trước mốc đó chỉ đối chứng, khảo sát và kiểm thiết kế trong scratch ngoài repository; hiện vật diễn tập không được ký như candidate. Sau khi ref nền thay, dựng lại đúng parent, giữ kế thừa evidence theo đúng input và đo lại hiệu ứng không thể tái dùng.

- **ket-qua-va-nguon**. Ranh giới giữa chứng cứ lưu được và quyết định cấp lại lượt đã đạt. Đo END lỗi đích có thể lưu với trạng thái thất bại, bản ghi không hợp lệ không nhận tín dụng; inspect báo đúng carry chưa thăm, nguồn attempt, điều chỉnh và trạng thái. Trên C, thêm hàng hoặc đổi status làm đối chứng đỏ.
- **trang-thai-sau-ack**. Trạng thái chạy thay đổi đúng lúc ACK bền. Cho lần ghi START và inherited END thất bại có kiểm soát; lời gọi end sau thất bại bị từ chối, gửi lại đúng ID chỉ trả một receipt. Giữ đường thành công, collision và plan lỗi có cùng nguyên tắc.
- **pham-vi-capability**. Chỉ đúng bước điều phối trong job nhận địa chỉ và quyền session. Thử bằng chuỗi dummy; kiểm đường xuất/nhập ở action và consumer, biến vắng trong bước khác và child; không đưa giá trị vào logs/đối chứng công khai. Không dùng token thật.

Mỗi ca nêu source SHA, argv, rc, stdout băm, trước/sau cùng đầu vào, đối chứng dương và âm, OS và phần chưa đo. Test riêng có thể đặt trong gói fixture bất biến ngoài checkout. Ưu tiên regression lâu dài trong các tệp đã được cấp. Giữ trần 6 tệp và +450 mỗi packet trên đúng diff sản phẩm; không chia lịch sử, chọn nền giả hay nén mã để qua cổng. Nếu không đạt mà không có thiết kế đo được trong trần, dừng để báo số thực và phần E2 cần quyết.

Theo ADR-0060 M1/M2, ADR-0068 Q1 và protocol §8.3: mỗi finding có đúng một class_slug, kiểm các chỗ tương tự trên toàn cây; bảng lớp bắt buộc cả khi approve. Từ lượt 2, phân từng finding nguồn bằng đúng ĐÃ VÁ THẬT / VÁ HỜ / VÁ SINH LỖI MỚI / CHƯA VÁ; ghi cả finding mới, cấp độ, nguyên nhân, kết quả test và |F|/|U| xuyên revision. Với lớp xuất hiện ở ba lượt, trước khi vá tiếp phải lập checkpoint xet_lai_cach_lam theo ADR-0067. Không gọi reviewer trên SHA cũ nếu đang chuẩn bị SHA mới. Approval phải neo đúng SHA cuối và bảng xác nhận mọi lớp đã đóng.

Áp quy trình M3, M5, M6, E5 và nghiêm ngặt K0–K7/K2b theo loại thay đổi; giữ GitHub Code Review riêng ở SHA cuối trong quota sau reset. Rà cả thực tế nền PR và nhánh tích hợp. Chưa đủ cổng thì giữ draft. Không merge, land hoặc bật cờ; phép đo trước rollout là cổng độc lập.
