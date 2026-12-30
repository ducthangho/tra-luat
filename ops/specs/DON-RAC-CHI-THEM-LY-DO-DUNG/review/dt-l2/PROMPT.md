# Review đặc tả lượt 2: DON-RAC-CHI-THEM-LY-DO-DUNG r2 (Issue #2167)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 27cb69797e28a1b3a9539847156e35a90391acb3.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 7 GB: tạo đúng một bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG-r2.md, sha256 9eef2794ff736b0759a6de0a6992fa35304f059a658c554d1839b04b86c5c05f. So với r1 bằng git diff --no-index giữa hai tệp -r1.md và -r2.md.
- MÃ NỀN: ops/don_rac.py và ops/don_rac_test.py tại commit 9dbca2751c5aef61d3ad2f127313a064a1f289ab (master, sau #2165), lấy bằng git show COMMIT:TỆP. Cây làm việc của bạn là nhánh đặc tả, mang mã CŨ hơn; đừng đo trên mã trong cây ấy.
- Bản thử: ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG/ban-thu-r2.patch, áp sạch lên 9dbca275. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Số đo: cùng thư mục, do-dac.txt (phần r2 ở cuối), do_don_dieu.py OPS MA_NEN [REGEX_CA] (T4, khoảng hai phút), do_don_dieu_thu.py (T4a), do_bien_gio.py (T4b), do_dot_bien.py KHO (khoảng tám phút). MA_NEN là tệp don_rac.py của nền, đặt cạnh lease_publish.py và bien_nhan_v2.py cùng commit. Một ca: python3 ops/don_rac_test.py --mot-ca TEN. gian-windows/ là giàn đo Windows.
- Luật: docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md (D4, D5, D8, D9); docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md (L1 tới L7).

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định.
3. Phạm vi đe doạ: người vận hành và lịch dọn chạy đúng quy trình nhưng có thể nhầm. Người cố ý phá kho gương nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày là P3.
5. Mỗi finding P2 trở lên có phản chứng đã chạy (dựng kho git thật nhỏ), dẫn chứng tệp:dòng, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Bối cảnh
r1 được bạn approve ở lượt 1 (C01, P3: §2 kể nhầm chốt bảy ngày); mã r1 cũng được approve hai lượt nhưng chưa merge. #2165 (PR #2174) vào trước và đổi chỗ này: lượt đầu chỉ đổi tên thư mục, đủ 15 ngày mới xoá thật. r2 đưa K5, K6, K7 về đúng lượt xoá thật, bỏ vế gốc cây của K5 vì cay_git_dung của #2165 đã kiểm, và sửa C01. Các lớp mang sang, giữ nguyên tên nếu gặp lại: neo-nguon-ref-may-chu, oracle-dot-bien-dung-nguyen-nhan, neo-hop-dong-doi-tuong, don-dieu-quyen-don-toan-luot.

## Điểm cần soi
- P, trong đúng phạm vi §2 khai (cùng trạng thái, cùng đồng hồ, cùng câu trả lời bên ngoài), có còn phản chứng nào không. Lời khai về phần P không nói tới có trung thực và đủ không; thu hẹp ấy có trái ADR-0070 hay luật nào của kho không.
- Tương tác với #2165: lượt đổi tên không hỏi K5 tới K7 có mở đường mất dữ liệu nào không (thư mục chờ, worktree đổi chỗ, git worktree prune, nhánh cục bộ, đổi tên tay, sao lưu); vế gốc cây bỏ khỏi K5 có thật là trùng với cay_git_dung không.
- Câu "chốt 15 ngày và bảy ngày so với giờ đầu lượt" có đúng mã không.
- T5: giàn Windows ngoài kho có làm phép đo sai lệch không; tiêu chí có đo được không.
- Từng phép kiểm K1 tới K8 có làm đúng điều nó khai không; trong phạm vi khai của nó còn trạng thái nào lọt không.
- Dừng hay giữ quá tay: đường dùng hợp lệ nào (lịch Windows, workflow lịch, worktree liên kết, git-dir tách rời, tên có dấu, clone nông) bị chặn mà Hệ quả chủ ý không khai.
- Lỗi có sẵn mà §4 đã khai và packet không làm nặng thêm thì không phải finding P2; nếu cho rằng lời khai §4 thiếu trung thực thì nêu câu nào.
- §6: kiểm nào chưa có ca hay đột biến; ca nào có thể xanh hay đỏ vì lý do khác; T4 có thể báo đạt khi chưa so được gì không.
- §8, §9 có đúng ADR-0067, ADR-0069 Q3, Q4 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: ĐỐI CHIẾU LƯỢT TRƯỚC (xếp C01 vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo); bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); từng finding với id C01, C02…, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch; mục Không đo được.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema verdict_lop.v1, packet_id DON-RAC-CHI-THEM-LY-DO-DUNG, loai dac_ta, luot 2, doi_tuong 9eef2794ff736b0759a6de0a6992fa35304f059a658c554d1839b04b86c5c05f, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu xếp C01 đúng lược đồ ADR-0069 Q5. Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG/review/verdict_lop/dac_ta-1.json, phải rc 0.
Dòng cuối cùng, đứng riêng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
