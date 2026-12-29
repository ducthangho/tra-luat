# Review đặc tả lượt 3: DON-RAC-CHI-TIN-MAY-CHU r3 (Issue #2146)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 3cbedd5030032b84db1c73aa0d8b47e8c9d67045.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 13 GB: tạo đúng một bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r3.md, sha256 0d8a983a544a2895d0fad72d5bb6951385104b3445bc5c7e232f814365b59560.
- Bản thử: ops/specs/DON-RAC-CHI-TIN-MAY-CHU/ban-thu-r3.patch. Đọc để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Số đo: cùng thư mục, tệp do-dac.txt (log thật của các phép đo T1, T2, T3, T7, T8), do_neo.py (T3), quet_env.py (T7, khoảng một phút), hop_le.py (T8), do_dot_bien.py KHO (phần đột biến của T2, sáu luồng, khoảng sáu phút). Một ca: python3 ops/don_rac_test.py --mot-ca TEN (khoảng một giây). Trọn bộ tuần tự mất trên 15 phút, đừng chạy tuần tự.
- Mã nền: ops/don_rac.py (neo_may_chu dòng 541, dung_guong dòng 135, _tag_commit dòng 192, xu_ly_git và lenh_may, xu_ly_nhanh_cuc_bo); ops/don_rac_test.py (m13c, m13d, dung_may, chay_may, DOT_BIEN, chay_dot_bien).
- Luật: docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md (D4, D5, D8, D9); docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định.
3. Phạm vi đe doạ: người vận hành và lịch dọn chạy đúng quy trình nhưng có thể nhầm. Người cố ý phá kho gương nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày là P3.
5. Mỗi finding P2 trở lên có phản chứng đã chạy (dựng kho git thật nhỏ), dẫn chứng tệp:dòng, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Bối cảnh
Packet kế nhiệm #2140 và #2145. Hồ sơ cũ: tag luu-tru/ops/don-rac-neo-tag-tree-2-spec, commit dd468a38d4418787054d19b469eb8145b330bffa (git ls-tree -r, git show; có review/dt-l1 tới dt-l3 cùng các script phản chứng của bạn, chạy lại được sau khi sửa đường dẫn). Ba lớp mang sang, giữ nguyên tên nếu gặp lại: neo-nguon-ref-may-chu, oracle-dot-bien-dung-nguyen-nhan, neo-hop-dong-doi-tuong. Bản này đổi cách làm: luật đặt ở hàm git() chung và ở môi trường tiến trình, không vá riêng neo_may_chu.

## Lượt trước
Lượt 2 (ops/specs/DON-RAC-CHI-TIN-MAY-CHU/review/dt-l2) có C02 P2, C04 P2, C05 P3. Trước khi kết luận, viết mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp từng finding vào một trong bốn nhãn: CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng bạn tự đo. Finding mới đánh số từ C06. Mã ops/don_rac.py của bản thử không đổi so với r2.
C04: đặc tả chọn khai ranh giới tin cậy ở §4 thay vì chặn cấu hình đổi URL. Hãy xét lời khai ấy có trung thực và đủ không, và lựa chọn ấy có trái luật nào của kho không; nếu cho rằng phải chặn thì nêu điều luật hay hậu quả cụ thể.

## Điểm cần soi
- do_t5.py và do_t5_thu.py (T5, T5a; chạy: python3 do_t5_thu.py OPS MA_NEN, dưới một phút): thước có chấm đúng mọi kết cục mà may chạy khô có thể ghi không, có đường nào báo đạt khi chưa đo không.
- Quan trọng nhất: sau H1 và H2 còn trạng thái nào của kho, gương, cấu hình hay môi trường làm một lệnh git của công cụ đọc sai kho hay sai lịch sử theo hướng gỡ, xoá, đóng nhầm không. Có lời gọi git nào không đi qua git() mà H2 chưa đủ không (chay trực tiếp, lease_publish).
- So mã nền với §2: có trạng thái nào mã nền giữ đúng mà bản thử gỡ, xoá hay đóng nhầm không (hồi quy).
- H1, H2 có làm hỏng đường dùng hợp lệ không: xác thực theo GIT_CONFIG_*, worktree remove, archive, status, git apply trong thư mục tạm, push, kho có git-dir tách rời.
- H5: ghi khong_do_duoc có gây hệ quả sai cho lượt theo packet hay kiem-dong-wp không.
- §2 có câu nào rộng hơn điều bản thử làm; Hệ quả chủ ý và §4 có khai đủ, trung thực không. Lỗi có sẵn mà packet không làm nặng thêm và đã khai ở §4 thì không phải finding P2.
- §6: vế nào của §2 chưa có ca hay đột biến; định nghĩa "khi nào được tính là giết" có được bản thử làm đúng không.
- §8, §9 có đúng ADR-0067, ADR-0069 Q3, Q4 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); từng finding với id C01, C02…, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch; mục Không đo được.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema verdict_lop.v1, packet_id DON-RAC-CHI-TIN-MAY-CHU, loai dac_ta, luot 3, doi_tuong 0d8a983a544a2895d0fad72d5bb6951385104b3445bc5c7e232f814365b59560, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu theo đúng schema của lệnh kiem-verdict, mỗi finding C02, C04, C05 của lượt 2 một mục. Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/DON-RAC-CHI-TIN-MAY-CHU/review/verdict_lop/dac_ta-2.json, phải rc 0.
Dòng cuối cùng, đứng riêng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
