Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 1, của packet wp1945 r1 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = ddbd14bf7f412ecf8d737616fa0742c5754d9b47.
Đối tượng review: `cay-kho/ops/specs/wp1945-r1.md`, sha256 phải là 7d1cf0c105594bd06042c8e3600f3a054374c392ea4685d17e7c9960ceb5992c (kiểm trước, lệch thì dừng và báo blocked).
Lịch sử: packet tách từ wp1944. Verdict trọn gần nhất: `cay-kho/ops/specs/wp1944/review/dac-ta-2/VERDICT.md` (trên r2, còn đúng 1 P3 là F17). Bản ghi dở sau đó: `dac-ta-3/VERDICT.md` (F17 P3, F18 P2). `ops/don_rac.py` và ADR giữ đúng blob của wp1944 r2; so với r2 chỉ `ops/don_rac_test.py` và câu chữ A1 đổi. Bằng chứng của lượt 2 về hai blob không đổi thì dùng lại được, không cần đo lại.

Bối cảnh: đặc tả này đổi cách làm. Nó đóng băng nội dung của cả ba tệp ở T bằng blob; `cay-kho/ops/specs/wp1945/noi-dung.patch` (áp trên 93ada135f6b702c21e6f30efd1395b044def4b2a) là MỘT PHẦN của đặc tả, không phải bản thử. T chỉ có một nội dung hợp lệ. Vì thế câu hỏi chính là: nội dung ấy có làm đúng G1 tới G4 không, có đổi hành vi nào ngoài các mục ấy không, có đường nào làm mất nhánh hay commit trái luật không. Hãy đọc và đo thẳng mã trong bản vá như review mã. Một bản cài KHÁC lọt qua bộ kiểm không thể thành T, nên chấm mức của lỗ hổng bộ kiểm theo hậu quả còn lại: người sửa tệp này về sau. Nếu bạn cho rằng cách đóng băng này trái luật nào của repo, hay A1 không thật sự chặn được nội dung khác, thì nêu với bằng chứng.

Lượt này không có mạng; đừng gọi GitHub. Dữ kiện người soạn đọc từ GitHub, bạn ghi là không đo được offline: plan revision 2 của Mission #1506 chỉ gồm DON-RAC-A, B, C; mục sổ `khac` trên Issue #1939 cho đường tách; Issue #1945. Mục sổ `khac` cho đường tách từ wp1944 được đăng cùng lúc đẩy đặc tả lên GitHub.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: finding mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục ĐỐI CHIẾU LƯỢT TRƯỚC trong VERDICT.md: F17 và F18 của wp1944 đã xử thật chưa, kèm bằng chứng tự đo. Bản ghi JSON có `doi_chieu` rỗng vì đây là lượt đầu của wp1945.
2. Dựng bản sao rời từ nền, áp `noi-dung.patch`, đối chiếu ba blob, chạy các ca y01–y07 và h4 bằng `python3 -B ops/don_rac_test.py --mot-ca <ca>`, với mã mới và với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Chạy các tự kiểm phân hạng `TU_KIEM` và các đột biến có ca đích y05. Các đột biến khác không đổi so với r2.
3. Đo lại số trong đặc tả đo được offline.
4. Kiểm từng mục tiêu, A1–A2: có mục tiêu nào thiếu phép đo, tiêu chí xanh giả hay đỏ oan, mâu thuẫn nội tại, trái ADR-0070, 0067, 0069 hay luật L1–L7 của .claude/skills/soan-spec/SKILL.md, chỗ người thi hành phải đoán.
5. Đọc diff của `ops/don_rac_test.py` giữa `wp1944/noi-dung-r2.patch` và `wp1945/noi-dung.patch` như review mã. Hướng thử nào cần dữ liệu hay mã mới thì MÔ TẢ BẰNG LỜI trong BẢNG SĂN (giả thuyết, cách thử, kết quả dự đoán, ghi KHÔNG ĐO ĐƯỢC); phiên điều phối sẽ dựng và đo. Đừng tự soạn mã giả lập dữ liệu hỏng hay lỗi tiêm: các phép thử ấy đã có sẵn trong bộ kiểm.
6. Chốt phân loại Windows theo đúng thứ tự của M3.

Chạy các phép đo dài song song (máy có 4 nhân), đừng chạy lại phép đã có kết quả.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi mỗi finding vào đó ngay khi đã chứng minh, đừng để dồn tới cuối; cuối cùng đủ: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP (slug, finding IDs, trạng thái, mức còn mở, phương án chung, phép kiểm và giới hạn; có dòng cho mọi lớp có finding ở lượt này), FINDING chi tiết (nếu có: câu cần đổi và cách vá cho cả lớp), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS.
Finding mang sang giữ số cũ (F17, F18); finding mới đánh số từ F19. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-1.json` ở gốc sandbox, `packet_id` wp1945, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1945/review/dac-ta-1/VERDICT.md`, và kiểm bằng `packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
