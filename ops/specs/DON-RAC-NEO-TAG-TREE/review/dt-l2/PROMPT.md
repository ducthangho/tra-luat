# Review đặc tả lượt 2: DON-RAC-NEO-TAG-TREE r2 (Issue #2140)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 9fd475377a0531658b2300c799115d08db5f32aa.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 3 GB: tạo tối đa hai bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DON-RAC-NEO-TAG-TREE-r2.md, sha256 f139a407fd33b0a8efbf17588c2cf0c39af81377f072f32154b1cbebde3c7399.
- Bản thử: ops/specs/DON-RAC-NEO-TAG-TREE/ban-thu-r2.patch. Đọc để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Số đo: cùng thư mục, tệp do-dac.txt (log thật của các phép đo T1, T2, T3, T5), do_neo.py (T3), do_ca.py KHO (mọi ca, 50 giây), do_dot_bien.py KHO (phần đột biến của T2, sáu luồng, khoảng sáu phút). Một ca: python3 ops/don_rac_test.py --mot-ca TEN (khoảng một giây). Trọn bộ tuần tự mất trên 15 phút, đừng chạy tuần tự.
- Mã nền: ops/don_rac.py (neo_may_chu dòng 541, dung_guong dòng 135, _tag_commit dòng 192, xu_ly_git và lenh_may, xu_ly_nhanh_cuc_bo); ops/don_rac_test.py (m13c, m13d, dung_may, chay_may, DOT_BIEN, chay_dot_bien).
- Luật: docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md (D4, D5, D8, D9); docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Lượt 1 (r1, băm e8cf6d1a) là changes_requested: C01 P2 (neo-hop-dong-doi-tuong), C02 P3 (neo-nguon-ref-may-chu), C03 P3 (oracle-dot-bien-dung-nguyen-nhan). Toàn văn: ops/specs/DON-RAC-NEO-TAG-TREE/review/dt-l1/VERDICT.md, kèm script phản chứng của bạn. r2 chọn bảo toàn mọi đối tượng, kể cả đối tượng tag. Thêm mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp từng finding vào đúng một nhãn, kèm bằng chứng bạn tự đo trên bản thử r2. Diff: git diff --no-index ops/specs/DON-RAC-NEO-TAG-TREE-r1.md ops/specs/DON-RAC-NEO-TAG-TREE-r2.md. Phần xu_ly_nhanh_cuc_bo nay thuộc phạm vi (B4).

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định.
3. Phạm vi đe doạ: người vận hành và lịch dọn chạy đúng quy trình nhưng có thể nhầm. Người cố ý phá kho gương nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày là P3.
5. Mỗi finding P2 trở lên có phản chứng đã chạy (dựng kho git thật nhỏ), dẫn chứng tệp:dòng, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Điểm cần soi
- Quan trọng nhất: có trạng thái nào mà clone còn dữ liệu CHƯA có trên máy chủ nhưng theo §2 vẫn qua chốt D8.neo không (HEAD rời, stash, tag cục bộ, tag lồng nhau, ref theo dõi của nhánh đã xoá, worktree liên kết, refs/replace, refs/notes, clone nông).
- B1 bỏ bước đọc kiểu đối tượng cục bộ: hệ quả ở §2 "Khác biệt nhỏ" có khai đúng và đủ không.
- B1 chỉ tin refs/heads và refs/tags của gương: gương có thể cũ hay lẫn ref khác không (dung_guong).
- B2, B3: đối tượng không phải commit làm giữ clone, không dừng lượt; có chỗ nào khác trong lệnh may vẫn dừng vì loại tag này không.
- Còn chỗ nào khác trong ops/don_rac.py mắc cùng gốc lỗi mà §9 bỏ sót không.
- §6: vế nào của §2 chưa có ca hay đột biến; đột biến nào có thể chết vì lý do khác; T5 có phép đo làm nó đỏ rõ ràng không.
- §8: khai E4, E5 có đúng ADR-0067 không. §9 "không áp dụng" có đúng ADR-0069 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); từng finding (finding cũ còn mở giữ nguyên id, finding mới từ C04), mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch; mục Không đo được.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema verdict_lop.v1, packet_id DON-RAC-NEO-TAG-TREE, loai dac_ta, luot 2, doi_tuong f139a407fd33b0a8efbf17588c2cf0c39af81377f072f32154b1cbebde3c7399, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng hợp của các lớp có finding ở lượt này và ba lớp mở ở lượt trước; lớp không còn finding nào thì finding_ids [], trang_thai dong, muc_cao_nhat_con_mo null; doi_chieu đúng ba phần tử cho C01, C02, C03, mỗi phần tử đúng bốn khoá finding_id_truoc, class_slug, nhan (CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT), bang_chung (chuỗi khác rỗng). Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/DON-RAC-NEO-TAG-TREE/review/verdict_lop/dac_ta-1.json, phải rc 0.
Dòng cuối cùng, đứng riêng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
