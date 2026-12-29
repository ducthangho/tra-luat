# Review đặc tả lượt 1: DON-RAC-CHI-THEM-LY-DO-DUNG r1 (Issue #2167)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 6b1dd9a6819684bfcea110149dc25a3cdc1b74a9.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 13 GB: tạo đúng một bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG-r1.md, sha256 9ceb0129528de083a06b0b3a1a73a9f8849400c33aff03fc8de74f1f927e9b8a.
- Bản thử: ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG/ban-thu-r1.patch. Đọc để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Số đo: cùng thư mục, tệp do-dac.txt (log thật của các phép đo T1, T2, T4, T4a, T4b), do_don_dieu.py OPS MA_NEN [REGEX_CA] (T4, khoảng hai phút), do_don_dieu_thu.py OPS MA_NEN (T4a), do_bien_gio.py OPS MA_NEN (T4b), do_dot_bien.py KHO (phần đột biến của T2, sáu luồng, khoảng sáu phút). Một ca: python3 ops/don_rac_test.py --mot-ca TEN (khoảng một giây). Trọn bộ tuần tự mất trên 15 phút, đừng chạy tuần tự.
- Mã nền: ops/don_rac.py (neo_may_chu dòng 541, dung_guong dòng 135, _tag_commit dòng 192, xu_ly_git và lenh_may, xu_ly_nhanh_cuc_bo); ops/don_rac_test.py (m13c, m13d, dung_may, chay_may, DOT_BIEN, chay_dot_bien).
- Luật: docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md (D4, D5, D8, D9); docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định.
3. Phạm vi đe doạ: người vận hành và lịch dọn chạy đúng quy trình nhưng có thể nhầm. Người cố ý phá kho gương nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày là P3.
5. Mỗi finding P2 trở lên có phản chứng đã chạy (dựng kho git thật nhỏ), dẫn chứng tệp:dòng, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Bối cảnh
Packet kế nhiệm #2162. Hồ sơ: nhánh ops/don-rac-chi-them-ly-do-giu-spec, commit 00c3483a2b8fc1da05e1aa1befe8ed23624ddae0 (review/dt-l1 tới dt-l3 trong ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU, có script phản chứng của bạn). Lượt cuối của #2162 chỉ còn C01: phép kiểm thêm làm chậm nên chốt đọc đồng hồ có thể đã qua ngưỡng. Packet này giữ nguyên mã, dựng lại trên master mới (sau #2161), và thu hẹp lời cam kết P theo giả thiết cùng giá trị đồng hồ và cùng câu trả lời từ bên ngoài, khai hệ quả khi giả thiết không đúng (§2). Các lớp mang sang, giữ nguyên tên nếu gặp lại: neo-nguon-ref-may-chu, oracle-dot-bien-dung-nguyen-nhan, neo-hop-dong-doi-tuong, don-dieu-quyen-don-toan-luot.

## Điểm cần soi
- P, trong đúng phạm vi §2 khai (cùng trạng thái, cùng đồng hồ, cùng câu trả lời bên ngoài), có còn phản chứng nào không. Lời khai về phần P không nói tới có trung thực và đủ không; thu hẹp ấy có trái ADR-0070 hay luật nào của kho không.
- Phần mới của master (#2161: go_clone, xoa_chi_doc) có tương tác gì với phép kiểm thêm không.
- Từng phép kiểm K1 tới K8 có làm đúng điều nó khai không; trong phạm vi khai của nó còn trạng thái nào lọt không.
- Dừng hay giữ quá tay: đường dùng hợp lệ nào (lịch Windows, workflow lịch, worktree liên kết, git-dir tách rời, tên có dấu, clone nông) bị chặn mà Hệ quả chủ ý không khai.
- Lỗi có sẵn mà §4 đã khai và packet không làm nặng thêm thì không phải finding P2; nếu cho rằng lời khai §4 thiếu trung thực thì nêu câu nào.
- §6: kiểm nào chưa có ca hay đột biến; ca nào có thể xanh hay đỏ vì lý do khác; T4 có thể báo đạt khi chưa so được gì không.
- §8, §9 có đúng ADR-0067, ADR-0069 Q3, Q4 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); từng finding với id C01, C02…, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch; mục Không đo được.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema verdict_lop.v1, packet_id DON-RAC-CHI-THEM-LY-DO-DUNG, loai dac_ta, luot 1, doi_tuong 9ceb0129528de083a06b0b3a1a73a9f8849400c33aff03fc8de74f1f927e9b8a, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu []. Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp>, phải rc 0.
Dòng cuối cùng, đứng riêng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
