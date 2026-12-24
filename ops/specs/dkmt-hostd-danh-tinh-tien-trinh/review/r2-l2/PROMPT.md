# Review đặc tả lượt 2: dkmt-hostd-danh-tinh-tien-trinh r2 (Issue #1867)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 4fc52a33d7709212f9c194eabe5fdaa9b187c746.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

Áp ADR-0060 và ADR-0068 của repo: mỗi finding một class_slug ổn định (chữ thường không dấu, nối bằng gạch ngang); quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết mà người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md, sha256 d9fba67d849f142eaeb7aad54d814c3ecfdbe442c52c82055a6c435bd949a60b.
- Mã nền, thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, rust/dkmt-hostd/src/main.rs, rust/common/osutil.rs, rust/common/basics.rs, scripts/devtunnel-host.ps1, references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Lượt trước: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md, verdict ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md, bản ghi ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/dac_ta-1.json. Mục 0 của r2 khai cách xử lý từng finding.
- Packet làm trước mà đặc tả này dựa vào: ops/specs/dkmt-hostd-ghi-trang-thai-r1.md (đang review riêng, không phải đối tượng ở đây).
- Chủ kho đã chọn: Q1 tới Q6 của r1 (Q4 thay bằng "không rõ thì không mở tunnel thứ hai") và việc tách #1871. Không phải đối tượng review, trừ khi làm mục tiêu vô nghĩa. Mục 7 nang_tran đang chờ chủ kho duyệt: hãy đánh giá lý do, đừng báo việc chưa duyệt là lỗi.

## Việc
1. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp TỪNG finding S01 tới S14 vào đúng một nhãn: ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng bạn tự đọc trong r2 và mã. Finding chưa ĐÃ VÁ THẬT thì mang sang, giữ id và class_slug. Finding mới dùng id từ S15. Giữ class_slug cũ khi cùng lớp.
2. Mục 2: tìm tình huống mà làm ĐÚNG r2 vẫn (a) tắt nhầm tiến trình của người khác, (b) làm máy mất đường điều khiển từ xa, (c) để lại hai cầu nối hoặc hai tunnel, (d) kẹt không thoát được. Chú ý bảng 9 dòng ở 2.2, năm dòng ở 2.3 (nhất là dòng 3 về node lệch giờ), thứ tự sáu bước của start, refresh-token khi KhongRo.
3. Mục 6: T1 tới T17 có làm được không, có đỏ tất định không, đột biến nào giữ ca xanh, hành vi nào ở mục 2 chưa có ca.
4. write_set, ước lượng và nang_tran, luat_dung, pham_vi_e, chua_do_duoc có đúng luật không; câu nào tự mâu thuẫn.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả như được giao (ghi rõ bạn không tự tính băm); bảng lớp (class_slug, mức, số biểu hiện, trạng thái); từng finding (id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất sửa); mục "Đã kiểm và sạch"; mục "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-danh-tinh-tien-trinh", loai "dac_ta", luot 2, doi_tuong "d9fba67d849f142eaeb7aad54d814c3ecfdbe442c52c82055a6c435bd949a60b", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ 14 finding lượt trước; finding mang sang phải có trong findings của lượt này với cùng id và class_slug; bang_lop có dòng cho mọi lớp mở ở lượt trước, lớp đã hết thì trang_thai dong và muc_cao_nhat_con_mo null.
