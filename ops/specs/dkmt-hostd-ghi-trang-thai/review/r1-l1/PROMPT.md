# Review đặc tả lượt 1: dkmt-hostd-ghi-trang-thai r1 (Issue #1871)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 4fc52a33d7709212f9c194eabe5fdaa9b187c746.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

Áp ADR-0060 và ADR-0068 của repo: mỗi finding một class_slug ổn định (chữ thường không dấu, nối bằng gạch ngang); quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết mà người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-ghi-trang-thai-r1.md, sha256 aa56721e194a0009b074c46dce25d4924cf73353e85d64256e388c4165432d7b.
- Mã nền, thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, rust/dkmt-hostd/src/main.rs, rust/common/osutil.rs, rust/common/basics.rs, scripts/devtunnel-host.ps1, references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Nguồn của packet: finding S01 trong ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md. Packet kế tiếp dùng lại hàm này: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md (không phải đối tượng review ở đây).
- Việc tách packet và thứ tự làm do chủ kho chọn, không phải đối tượng review.

## Việc
1. Kiểm mọi điều đặc tả nói về mã nền; liệt kê mọi nơi ghi tệp trạng thái và nói nơi nào đặc tả bỏ sót.
2. Mục 2: tìm tình huống mà làm ĐÚNG đặc tả vẫn mất token mới, mất PID, mất localSecret hay tunnelId, ghi giá trị cũ, treo, hoặc làm máy mất đường điều khiển từ xa. Xét start, stop, refresh-token, rotate_token, supervise_tunnel chạy xen nhau; khoá bỏ quên; tệp hỏng; đổi tunnelId; đổi chế độ; so hạn token với refresh-token --force.
3. Bảng trường và điều kiện ở mục 2.3 có đủ và không tự mâu thuẫn không.
4. Mục 6: từng tiêu chí G1 tới G12 có làm được trong mod tests không, có đỏ tất định được không, đột biến nào giữ ca xanh mà vẫn bỏ được chốt không, hành vi nào ở mục 2 chưa có ca.
5. write_set, review_class, Windows, trần, luat_dung, pham_vi_e, chua_do_duoc có đúng luật không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả như được giao (ghi rõ bạn không tự tính băm); bảng lớp (class_slug, mức, số biểu hiện, trạng thái); từng finding (id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất sửa); mục "Đã kiểm và sạch"; mục "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-ghi-trang-thai", loai "dac_ta", luot 1, doi_tuong "aa56721e194a0009b074c46dce25d4924cf73353e85d64256e388c4165432d7b", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [].
