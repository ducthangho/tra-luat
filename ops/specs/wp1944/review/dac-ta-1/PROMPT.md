Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 1, của packet wp1944 r1 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = b08e6f651a01bfafc5b03287a913ec0cd96c5554.
Đối tượng review: `cay-kho/ops/specs/wp1944-r1.md`, sha256 phải là 84661e2d98c9728a925166aa70b16351f4536af68823219118ef8fc80b221cf8 (kiểm trước, lệch thì dừng và báo blocked).
Lịch sử: packet wp1944 tách từ wp1939 (dừng cứng theo ADR-0069), trước đó từ wp1929. Verdict liền trước là `cay-kho/ops/specs/wp1939/review/dac-ta-3/VERDICT.md` (trên wp1939 r4, còn 3 P2: F04, F14, F15); các lượt cũ ở `cay-kho/ops/specs/wp1939/review/` và `wp1929/review/`.

Bối cảnh: đặc tả này đổi cách làm. Nó đóng băng nội dung của cả ba tệp ở T bằng blob; `cay-kho/ops/specs/wp1944/noi-dung.patch` (áp trên 93ada135f6b702c21e6f30efd1395b044def4b2a) là MỘT PHẦN của đặc tả, không phải bản thử. T chỉ có một nội dung hợp lệ. Vì thế câu hỏi chính là: nội dung ấy có làm đúng G1 tới G4 không, có đổi hành vi nào ngoài các mục ấy không, có đường nào làm mất nhánh hay commit trái luật không. Hãy đọc và đo thẳng mã trong bản vá như review mã. Một bản cài KHÁC lọt qua bộ kiểm không thể thành T, nên chấm mức của lỗ hổng bộ kiểm theo hậu quả còn lại: người sửa tệp này về sau. Nếu bạn cho rằng cách đóng băng này trái luật nào của repo, hay A1 không thật sự chặn được nội dung khác, thì nêu với bằng chứng.

Lượt này không có mạng; đừng gọi GitHub. Dữ kiện người soạn đọc từ GitHub, bạn ghi là không đo được offline: plan revision 2 của Mission #1506 chỉ gồm DON-RAC-A, B, C; mục sổ `khac` trên Issue #1939 cho đường tách; Issue #1944.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: finding mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Đây là lượt đầu của wp1944, nên bản ghi JSON có `doi_chieu` rỗng. Trong VERDICT.md vẫn có mục ĐỐI CHIẾU LƯỢT TRƯỚC: với từng finding còn mở của wp1939 lượt 3 (F04, F14, F15), ghi còn áp dụng hay không, kèm bằng chứng tự đo.
2. Dựng bản sao rời từ nền, áp `noi-dung.patch`, đối chiếu ba blob, chạy các ca y01–y07 và h4 bằng `python3 -B ops/don_rac_test.py --mot-ca <ca>`, với mã mới và với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Chạy các đột biến `tuoi_*`, `tran_co_dinh_mot`. Dựng lại các phản chứng M1–M4, M6, M8 của wp1939 lượt 3 khi còn áp dụng.
3. Đo lại số trong đặc tả đo được offline.
4. Kiểm từng mục tiêu, A1–A2: có mục tiêu nào thiếu phép đo, tiêu chí xanh giả hay đỏ oan, mâu thuẫn nội tại, trái ADR-0070, 0067, 0069 hay luật L1–L7 của .claude/skills/soan-spec/SKILL.md, chỗ người thi hành phải đoán.
5. Săn ít nhất 5 hướng MỚI, nhất là thứ cách làm mới có thể sinh ra (áp bản vá, nền đổi giữa chừng, đường chạy thật của workflow, commit bất thường, số nhánh lớn, gương cũ): mỗi hướng ghi giả thuyết, lệnh, output thật cắt gọn, kết luận LỖI / KHÔNG PHẢI LỖI / KHÔNG ĐO ĐƯỢC.
6. Chốt phân loại Windows theo đúng thứ tự của M3.

Chạy các phép đo dài song song (máy có 4 nhân), đừng chạy lại phép đã có kết quả.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi mỗi finding vào đó ngay khi đã chứng minh, đừng để dồn tới cuối; cuối cùng đủ: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP (slug, finding IDs, trạng thái, mức còn mở, phương án chung, phép kiểm và giới hạn; có dòng cho mọi lớp có finding ở lượt này), FINDING chi tiết (nếu có: câu cần đổi và cách vá cho cả lớp), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS.
Finding đánh số từ F01, trừ finding mang sang từ wp1939 thì giữ số cũ (F04, F14, F15) và finding mới khi ấy từ F16. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-1.json` ở gốc sandbox, `packet_id` wp1944, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1944/review/dac-ta-1/VERDICT.md`, và kiểm bằng `packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
