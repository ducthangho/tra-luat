Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 3, của packet wp1944 r3 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = e81fb399627ce3b226b8c2cbc0eda9c584643f76.
Đối tượng review: `cay-kho/ops/specs/wp1944-r3.md`, sha256 phải là b286c5fee674fbbfcae8a903ec5e19ab91c9507ac075e83f0382e673b235b0e1 (kiểm trước, lệch thì dừng và báo blocked).
Lịch sử: verdict liền trước là `cay-kho/ops/specs/wp1944/review/dac-ta-2/VERDICT.md` (trên r2, còn đúng 1 P3 là F17). So r2 với r3: chỉ `ops/don_rac_test.py` đổi; `ops/don_rac.py` và ADR giữ blob cũ. Lượt 1 ở `dac-ta-1/`. Packet tách từ wp1939, trước đó wp1929.

Bối cảnh: đặc tả này đổi cách làm. Nó đóng băng nội dung của cả ba tệp ở T bằng blob; `cay-kho/ops/specs/wp1944/noi-dung-r3.patch` (áp trên 93ada135f6b702c21e6f30efd1395b044def4b2a) là MỘT PHẦN của đặc tả, không phải bản thử. T chỉ có một nội dung hợp lệ. Vì thế câu hỏi chính là: nội dung ấy có làm đúng G1 tới G4 không, có đổi hành vi nào ngoài các mục ấy không, có đường nào làm mất nhánh hay commit trái luật không. Hãy đọc và đo thẳng mã trong bản vá như review mã. Một bản cài KHÁC lọt qua bộ kiểm không thể thành T, nên chấm mức của lỗ hổng bộ kiểm theo hậu quả còn lại: người sửa tệp này về sau. Nếu bạn cho rằng cách đóng băng này trái luật nào của repo, hay A1 không thật sự chặn được nội dung khác, thì nêu với bằng chứng.

Lượt này không có mạng; đừng gọi GitHub. Dữ kiện người soạn đọc từ GitHub, bạn ghi là không đo được offline: plan revision 2 của Mission #1506 chỉ gồm DON-RAC-A, B, C; mục sổ `khac` trên Issue #1939 cho đường tách; Issue #1944 và mục sổ `xet_lai_cach_lam` ở đó neo lượt 2 cho lớp của F17.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: finding mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp finding của lượt 2 (F17) vào đúng một nhãn `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, kèm bằng chứng tự đo; ngắn gọn thêm F14, F15, F16 có hồi quy không.
2. Dựng bản sao rời từ nền, áp `noi-dung-r3.patch`, đối chiếu ba blob, chạy các ca y01–y07 và h4 bằng `python3 -B ops/don_rac_test.py --mot-ca <ca>`, với mã mới và với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Chạy các đột biến `tuoi_*`, `tran_co_dinh_mot`. Dựng lại các phản chứng M1–M4, M6, M8 của wp1939 lượt 3 khi còn áp dụng.
3. Đo lại số trong đặc tả đo được offline.
4. Kiểm từng mục tiêu, A1–A2: có mục tiêu nào thiếu phép đo, tiêu chí xanh giả hay đỏ oan, mâu thuẫn nội tại, trái ADR-0070, 0067, 0069 hay luật L1–L7 của .claude/skills/soan-spec/SKILL.md, chỗ người thi hành phải đoán.
5. Săn ít nhất 5 hướng MỚI, nhất là thứ cách làm mới có thể sinh ra (áp bản vá, nền đổi giữa chừng, đường chạy thật của workflow, commit bất thường, số nhánh lớn, gương cũ): mỗi hướng ghi giả thuyết, lệnh, output thật cắt gọn, kết luận LỖI / KHÔNG PHẢI LỖI / KHÔNG ĐO ĐƯỢC.
6. Chốt phân loại Windows theo đúng thứ tự của M3.

Chạy các phép đo dài song song (máy có 4 nhân), đừng chạy lại phép đã có kết quả.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi mỗi finding vào đó ngay khi đã chứng minh, đừng để dồn tới cuối; cuối cùng đủ: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP (slug, finding IDs, trạng thái, mức còn mở, phương án chung, phép kiểm và giới hạn; có dòng cho mọi lớp còn mở ở lượt 2 và có finding ở lượt này), FINDING chi tiết (nếu có: câu cần đổi và cách vá cho cả lớp), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS.
Finding mang sang giữ số cũ (F17); finding mới đánh số từ F18. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-3.json` ở gốc sandbox, `packet_id` wp1944, `luot` 3, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1944/review/dac-ta-3/VERDICT.md`, và kiểm bằng `packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp1944/review/verdict_lop/dac_ta-2.json`.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
