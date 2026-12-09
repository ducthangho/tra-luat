# WP1657 r7 — Sửa và review theo lớp đến khi đóng toàn bộ finding

packet_id: wp1657
revision: 7
windows: required
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

Định danh lâu dài là issue #1657. Bí danh lịch sử WP1634-C của các manifest cũ được nối 1:1 vào issue này; mọi call, lớp, source SHA và biên nhận được kế thừa.
Hồ sơ lịch sử của Packet #1657: đặc tả revision 5 ở `d78b36b571391e303461172e0da241970b542cb0:ops/specs/wp1657-readiness-r5.md`, SHA-256 `7d932fb00b775f40684123e81cb27be6e17b2cc1c5e2de50034e3b7bba10731d`. Kế thừa mọi tiêu chí sản phẩm áp dụng, lịch sử, nguồn review, số lượt đã dùng. Mục tiêu bổ sung là 0 P0/P1/P2/P3 mở; chủ kho không chọn miễn P3.

Mốc nguồn `c5919a5419ccf25e56250d6413797589571bfd1f`, tree `cea2a24de019b4690451b93b2afe79b948a44fe0`, nền sản phẩm tại lúc lập hồ sơ `db545b3aabf472bb7ae007cba7119c2a9b0f05ff`. Pha riêng bắt đầu từ generation 10; lease sinh sau khi kiểm lại holder/base. SHA kế nhiệm được ghi tại các handoff hữu danh, kèm cả cây, cha, nhánh và source bundle. Lịch sử gốc vẫn đọc được. [Verdict đầu vào](https://github.com/ducthangho/tra-luat/issues/1657#issuecomment-7523145511)

Revision 7 kế thừa bytes đặc tả kỹ thuật revision 6 tại `8f9a4604da008eff5672907ac1560d761fb7bf67:ops/specs/wp1657-close-classes-r6.md`, SHA-256 `0a3f4b99002501c4e091bfdcaad4d6bc4ca00f420549d2c830c98f79883ca1bb`. Thay đổi có chủ đích là điều kiện mở phiên vá kỹ thuật riêng. Đồ thị tích hợp công khai giữ thứ tự A → B → C.

## Phạm vi sửa

- `.claude/dev/chay-cong-windows_test.ps1`
- `.claude/dev/ci_dang_ky_test.py`
- `.github/actions/registry-journal/test.cjs`
- `.github/workflows/ci.yml`
- `ops/ci_duong_nhanh_test.py`

## Bảng nguồn cho từng finding

| Slug nguồn trong sổ M1/M2 | Mức | Nhóm thao tác |
|---|---|---|
| `selftest-sigkill-child-stderr-unread-no-diagnostic` | P3 | `chan-doan-tien-trinh` |
| `selftest-windows-skip-receipt-row-count-status-unasserted` | P3 | `ket-qua-va-nguon` |
| `selftest-runscript-execfile-default-maxbuffer` | P3 | `chan-doan-tien-trinh` |
| `registry-suite-stdout-dropped-on-journal-finish-failure` | P3 | `chan-doan-tien-trinh` |

Slug nguồn không đổi. Nhóm thao tác là cách phối hợp bản vá, không tự gộp các lớp để đổi mẫu số. Nếu reviewer chứng minh cùng một lớp gốc, bắt buộc bảng nối hai chiều, lý do và đối chiếu trên nguyên tập finding theo §8.3.

## Nghiệm thu

C đợi một verdict AGY approve đúng SHA B của pha riêng này, cùng bảng sáu lớp không còn P0–P3 mở. Ghim đúng B đó cùng C cũ `c5919a5419ccf25e56250d6413797589571bfd1f`. Hai nhánh phải có đúng merge-base B lịch sử `db545b3aabf472bb7ae007cba7119c2a9b0f05ff`; phép ghép phải sạch. Ghi tree và hai cha B rồi C cũ trước khi cấp lease. Xác minh không có chênh ngoài write set từ tiền nhiệm đã ghim đến candidate, kể cả mã B/C lịch sử. Chạy trên worktree/nhánh riêng, cấp một lease writer rồi một lease reviewer chỉ đọc trên SHA kết quả. Chỉ tiếp tục khi có quyền rõ ràng cả hai đầu. Source chỉ ra khỏi worktree riêng qua bàn giao đã cấp phép. Cổng tích hợp công khai theo §5 tiếp tục đòi tiền nhiệm thực sự integrated. Mọi tích hợp, đổi base, push product hoặc merge nằm ngoài pha này.


- **ket-qua-va-nguon**. Ranh giới giữa chứng cứ lưu được và quyết định cấp lại lượt đã đạt. Đo END lỗi đích có thể lưu với trạng thái thất bại, bản ghi không hợp lệ không nhận tín dụng; inspect báo đúng carry chưa thăm, nguồn attempt, điều chỉnh và trạng thái. Trên C, thêm hàng hoặc đổi status làm đối chứng đỏ.
- **pham-vi-capability**. Chỉ đúng bước điều phối trong job nhận địa chỉ và quyền session. Thử bằng chuỗi dummy; kiểm đường xuất/nhập ở action và consumer, biến vắng trong bước khác và child; không đưa giá trị vào logs/đối chứng công khai. Không dùng token thật.
- **chan-doan-tien-trinh**. Giữ stdout/stderr và rc đích ở ranh giới subprocess và backend. Thử child kết thúc trước tín hiệu với stderr có chỉ dấu, stderr đủ lớn, stdout lớn hơn mặc định, và lỗi finish sau khi suite đã sinh stdout+rc. Kiểm cắt/chẩn đoán có giới hạn rõ và lỗi infra vẫn đỏ, không cấp END giả.

Mỗi ca nêu source SHA, argv, rc, stdout băm, trước/sau cùng đầu vào, đối chứng dương và âm, OS và phần chưa đo. Test riêng có thể đặt trong gói fixture bất biến ngoài checkout. Ưu tiên regression lâu dài trong các tệp đã được cấp. Giữ trần 6 tệp và +450 mỗi packet trên đúng diff sản phẩm; không chia lịch sử, chọn nền giả hay nén mã để qua cổng. Nếu không đạt mà không có thiết kế đo được trong trần, dừng để báo số thực và phần E2 cần quyết.

Theo ADR-0060 M1/M2, ADR-0068 Q1 và protocol §8.3: mỗi finding có đúng một class_slug, kiểm các chỗ tương tự trên toàn cây; bảng lớp bắt buộc cả khi approve. Từ lượt 2, phân từng finding nguồn bằng đúng ĐÃ VÁ THẬT / VÁ HỜ / VÁ SINH LỖI MỚI / CHƯA VÁ; ghi cả finding mới, cấp độ, nguyên nhân, kết quả test và |F|/|U| xuyên revision. Với lớp xuất hiện ở ba lượt, trước khi vá tiếp phải lập checkpoint xet_lai_cach_lam theo ADR-0067. Không gọi reviewer trên SHA cũ nếu đang chuẩn bị SHA mới. Approval phải neo đúng SHA cuối và bảng xác nhận mọi lớp đã đóng.

Áp quy trình M3, M5, M6, E5 và nghiêm ngặt K0–K7/K2b theo loại thay đổi; chỉ phát AGY Claude sau khi Codex có SHA bản vá. Pha hiện tại dừng tra Usage và giữ các vị trí GitHub Code Review chưa dùng. K3 công khai vẫn là điều kiện riêng. Rà cả thực tế nền PR và nhánh tích hợp. Chưa đủ cổng thì giữ draft. Không merge, land hoặc bật cờ; phép đo trước rollout là cổng độc lập.
