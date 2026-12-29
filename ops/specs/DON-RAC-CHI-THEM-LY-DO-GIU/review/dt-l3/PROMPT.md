# Review đặc tả lượt 3: DON-RAC-CHI-THEM-LY-DO-GIU r3 (Issue #2162)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 355ad9af759bc0a6d122da1393f33f06e11e202e.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 13 GB: tạo đúng một bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r3.md, sha256 1c1f8ae613e1c28b6a43a6cb4d1af86b7bfdc859c1beb7396c8adf1cdfc20116.
- Bản thử: ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/ban-thu-r3.patch. Đọc để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Số đo: cùng thư mục, tệp do-dac.txt (log thật của các phép đo T1, T2, T4), do_don_dieu.py OPS MA_NEN [REGEX_CA] (T4, khoảng hai phút khi chạy hết), do_don_dieu_thu.py OPS MA_NEN (T4a, dưới hai phút), do_dot_bien.py KHO (phần đột biến của T2, sáu luồng, khoảng sáu phút). Một ca: python3 ops/don_rac_test.py --mot-ca TEN (khoảng một giây). Trọn bộ tuần tự mất trên 15 phút, đừng chạy tuần tự.
- Mã nền: ops/don_rac.py (neo_may_chu dòng 541, dung_guong dòng 135, _tag_commit dòng 192, xu_ly_git và lenh_may, xu_ly_nhanh_cuc_bo); ops/don_rac_test.py (m13c, m13d, dung_may, chay_may, DOT_BIEN, chay_dot_bien).
- Luật: docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md (D4, D5, D8, D9); docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định.
3. Phạm vi đe doạ: người vận hành và lịch dọn chạy đúng quy trình nhưng có thể nhầm. Người cố ý phá kho gương nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày là P3.
5. Mỗi finding P2 trở lên có phản chứng đã chạy (dựng kho git thật nhỏ), dẫn chứng tệp:dòng, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Bối cảnh
Packet kế nhiệm #2140, #2145, #2146, cả ba dừng vì mỗi bản vá đổi cách công cụ gọi git rồi sinh đường gỡ nhầm mới. Hồ sơ gần nhất: tag luu-tru/ops/don-rac-chi-tin-may-chu-spec, commit 4d3a588c2905f9212690aac2698235aec6c303bd (review/dt-l1 tới dt-l3, có script phản chứng của bạn). Packet này đổi hướng: bất biến P, chỉ thêm phép kiểm để dừng, phạm vi là danh sách ĐÓNG K1 tới K8, và nói thẳng rằng không đóng mọi đường gỡ nhầm. Ba lớp mang sang, giữ nguyên tên nếu gặp lại: neo-nguon-ref-may-chu, oracle-dot-bien-dung-nguyen-nhan, neo-hop-dong-doi-tuong.

## Lượt trước
Lượt 1 và lượt 2 (ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/review/dt-l1, dt-l2) mỗi lượt có C01 P2 và C02 P2; đối chiếu với lượt 2. Trước khi kết luận, viết mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp từng finding vào một trong bốn nhãn: CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng bạn tự đo. Finding mới đánh số từ C03.

## Điểm cần soi
- r3 bỏ hẳn kết cục giữ: phép kiểm mới chỉ ném Dung. Ba điều ở §2 có đủ để P đúng không, và bản thử có theo đúng cả ba không.
- Quan trọng nhất: bất biến P có đúng không. Tìm một trạng thái mà bản thử gỡ, xoá hay đóng một thứ mà các chốt của mã nền không cho qua, kể cả khi mã nền dừng cả lượt vì một thư mục khác.
- Từng phép kiểm K1 tới K8 có làm đúng điều nó khai không; trong phạm vi khai của nó còn trạng thái nào lọt không.
- Dừng hay giữ quá tay: đường dùng hợp lệ nào (lịch Windows, workflow lịch, worktree liên kết, git-dir tách rời, tên có dấu, clone nông) bị chặn mà Hệ quả chủ ý không khai.
- Lỗi có sẵn mà §4 đã khai và packet không làm nặng thêm thì không phải finding P2; nếu cho rằng lời khai §4 thiếu trung thực thì nêu câu nào.
- §6: kiểm nào chưa có ca hay đột biến; ca nào có thể xanh hay đỏ vì lý do khác; T4 có thể báo đạt khi chưa so được gì không.
- §8, §9 có đúng ADR-0067, ADR-0069 Q3, Q4 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); từng finding với id C01, C02…, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch; mục Không đo được.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema verdict_lop.v1, packet_id DON-RAC-CHI-THEM-LY-DO-GIU, loai dac_ta, luot 3, doi_tuong 1c1f8ae613e1c28b6a43a6cb4d1af86b7bfdc859c1beb7396c8adf1cdfc20116, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu theo đúng schema của lệnh kiem-verdict, mỗi finding C01, C02 của lượt 2 một mục. Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/review/verdict_lop/dac_ta-2.json, phải rc 0.
Dòng cuối cùng, đứng riêng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
