# Review đặc tả lượt 1: DON-RAC-NEO-TAG-TREE-2 r1 (Issue #2145)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 9799681c1e6c6d4684b6bdd829b794feddbc1e3b.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 3 GB: tạo đúng một bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DON-RAC-NEO-TAG-TREE-2-r1.md, sha256 b740ad2d04c1fb6ed55ad477a9e0b1223a764a30a6d3da95fa59ca96feb48e33.
- Bản thử: ops/specs/DON-RAC-NEO-TAG-TREE-2/ban-thu-r1.patch. Đọc để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Số đo: cùng thư mục, tệp do-dac.txt (log thật của các phép đo T1, T2, T3, T5), do_neo.py (T3), do_dot_bien.py KHO (phần đột biến của T2, sáu luồng, khoảng sáu phút). Một ca: python3 ops/don_rac_test.py --mot-ca TEN (khoảng một giây). Trọn bộ tuần tự mất trên 15 phút, đừng chạy tuần tự.
- Mã nền: ops/don_rac.py (neo_may_chu dòng 541, dung_guong dòng 135, _tag_commit dòng 192, xu_ly_git và lenh_may, xu_ly_nhanh_cuc_bo); ops/don_rac_test.py (m13c, m13d, dung_may, chay_may, DOT_BIEN, chay_dot_bien).
- Luật: docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md (D4, D5, D8, D9); docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định.
3. Phạm vi đe doạ: người vận hành và lịch dọn chạy đúng quy trình nhưng có thể nhầm. Người cố ý phá kho gương nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày là P3.
5. Mỗi finding P2 trở lên có phản chứng đã chạy (dựng kho git thật nhỏ), dẫn chứng tệp:dòng, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Bối cảnh
Packet tách từ #2140, đã qua ba lượt review. Hồ sơ cũ ở commit 9bcf3ea023dc2d4c192a677b1cc63c2237f48a4c (git show 9bcf3ea023dc2d4c192a677b1cc63c2237f48a4c:ops/specs/DON-RAC-NEO-TAG-TREE/review/... ; liệt kê bằng git ls-tree -r). Hai lớp mang sang, giữ nguyên tên nếu gặp lại: oracle-dot-bien-dung-nguyen-nhan, neo-hop-dong-doi-tuong. Lớp neo-nguon-ref-may-chu thuộc #2146: chỉ báo ở đây nếu packet này làm nó NẶNG THÊM so với mã nền, kèm phản chứng so hai bản.

## Điểm cần soi
- Quan trọng nhất: so mã nền với §2, có trạng thái nào mà clone mất dữ liệu vì packet này không; có trạng thái nào mà đối tượng không phải commit chỉ có ở clone vẫn qua chốt không.
- §2 có câu nào rộng hơn điều bản thử làm không (B1, B2, B3, Hệ quả chủ ý, Khác biệt nhỏ, "không dừng lượt").
- §4: hai lỗi để lại cho #2146 có thật là không nặng thêm không.
- §6: vế nào của §2 chưa có ca hay đột biến; định nghĩa "khi nào được tính là giết" có rõ, có thực hiện được và có được bản thử làm đúng không; giới hạn khai có trung thực không. Đừng đòi bộ chấm phân biệt hai lỗi cho ra cùng một biên nhận, trừ khi chỉ ra được cách làm và hậu quả thật.
- T3, T5 có phép đo làm nó đỏ rõ ràng không.
- §8 và §9 có đúng ADR-0067, ADR-0069 Q3, Q4 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); từng finding với id C01, C02…, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch; mục Không đo được.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema verdict_lop.v1, packet_id DON-RAC-NEO-TAG-TREE-2, loai dac_ta, luot 1, doi_tuong b740ad2d04c1fb6ed55ad477a9e0b1223a764a30a6d3da95fa59ca96feb48e33, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu []. Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp>, phải rc 0.
Dòng cuối cùng, đứng riêng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
