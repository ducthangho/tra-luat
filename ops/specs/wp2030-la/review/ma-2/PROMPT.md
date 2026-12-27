Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review MÃ, lượt mã 2 của packet. Từ lượt hai: mục `ĐỐI CHIẾU LƯỢT TRƯỚC`; lượt 1 approve, 0 finding thì ghi rõ như vậy.
P2 trở lên phải là thứ khiến hành vi sai, nghiệm thu xanh giả/đỏ giả, vi phạm đặc tả hay luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ: một lượt trọn bộ đang chạy riêng trên bản sao khác, kết quả do phiên thi công báo. Chạy từng ca nhắm đích bằng `--mot-ca` và đột biến nhắm đích trên bản sao tạm. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
Base B: 00bc351473072cbc6087374c7e3cd7db77aed15a. Ứng viên T: a05604200caf59b39ffbd4ae020c2054d2cbc069, commit merge có cha thứ nhất fd712c558e55f52d3e918bf9100a0b52be661801 (đã review ở lượt 1) và cha thứ hai B. Diff nghiệm thu: `git diff 00bc351473072cbc6087374c7e3cd7db77aed15a a05604200caf59b39ffbd4ae020c2054d2cbc069`.
Đặc tả đã đóng băng: `git show origin/ops/wp2030-la-r4-spec:ops/specs/wp2030-la-r4.md`, SHA-256 92c441c6c60b75f8ef10c57647b05d2da99907112d61777f6defa66af3fb61ff, revision 4. Khác r3 ở đâu: `git diff --no-index` giữa `ops/specs/wp2030-la-r3.md` và `-r4.md` của nhánh ấy.
Lease: `git show origin/ops/wp2030-la-r4-g1-lease:ops/leases/wp2030-la-r4-g1-claude.yaml`, generation 1.
Verdict mã lượt 1: `git show origin/ops/wp2030-la-r4-spec:ops/specs/wp2030-la/review/ma-1/stdout.log` (không thấy thì liệt kê `ops/specs/wp2030-la/review/`).
Dữ kiện được cấp, bạn không gọi mạng nên ghi là dữ kiện được cấp: chủ kho duyệt băm r4 trực tiếp và cho phép không review đặc tả r4 (#2030, comment 8133635575).
Lưu ý môi trường: ca `t20zo` cần tạo socket Unix cục bộ; sandbox chặn thì là lỗi thiết lập, không phải kết quả.

Làm theo thứ tự:
1. Kiểm băm đặc tả, revision, generation, write set và base so với lease; diff `B..T` chỉ chạm đúng hai tệp.
2. T là merge thuần: dựng lại merge từ hai cha, so tree; phần sửa của `B..T` so với phần sửa đã review ở lượt 1 (`00e522e5defaf43051eb945a68da48f20251bb0f..fd712c558e55f52d3e918bf9100a0b52be661801`).
3. Tương tác ngữ nghĩa giữa phần của wp2054 (`han_ca`, `HAN_MOI_CANH_T56`, `t146`, 12 đột biến) và phần của packet này (`t145`, 23 đột biến, sáu mẫu neo): bảng ca, bảng đột biến, tên trùng, mẫu neo vẫn khớp đúng một lần, docstring hay số đếm nào nay sai.
4. A4: blob `ops/ci_duong_nhanh.py` đúng OID ghim. A1: `t145` rc 0; vế đỏ khi đặt cạnh mã của B. A2: 23 đột biến bị giết đúng lý do. A3: đếm 147 ca, 680 đột biến; không ca hay đột biến nào của B bị xoá, đổi tên, đổi kỳ vọng, đổi đích hay thêm nhánh bỏ qua, trừ sáu mẫu neo đặc tả nêu.
5. Chốt Windows `required` hay `not_required` và `full_mutant_audit` theo M3, M9, kèm lý do. Kèm bảng lớp, xuất `verdict_lop.v1` (packet_id wp2030-la, loai ma, luot 2) ra thư mục tạm và ghi đường dẫn, rồi kết luận.
