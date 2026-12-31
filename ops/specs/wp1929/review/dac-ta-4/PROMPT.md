Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 4, của packet wp1929 r4 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = 6969083a31ecb468e2b23edb2a66f3b357fe2ae8.
Đối tượng review: `cay-kho/ops/specs/wp1929-r4.md`, sha256 phải là 16b37522c4ea032a84db0bb4608675831ebb116f6a3779c926d6fb63a5ad9c74 (kiểm trước, lệch thì dừng và báo blocked).
Verdict các lượt trước: `cay-kho/ops/specs/wp1929/review/dac-ta-1/`, `dac-ta-2/`, `dac-ta-3/`, tệp `VERDICT.md`. Lượt 3 trên r3 còn 1 P1 (F10) và 3 P2 (F01, F04, F05).
Bản thử r4: `cay-kho/ops/specs/wp1929/ban-thu-r4.patch` (áp trên origin/master 93ada135), chỉ là căn cứ, không phải ứng viên.
`bang-chung/`: `T.json`, `B.json` là biên nhận chạy khô trên kho thật của bản thử và của mã nền, `.rc` là mã thoát; `luatR.py <biên nhận> <kho git>` là script người soạn dùng cho luật R (clone `cay-kho` có thể thiếu object của vài nhánh; thiếu thì ghi là không đo được).
Lượt này không có mạng; đừng gọi GitHub. Dữ kiện người soạn đọc từ GitHub, bạn ghi là không đo được offline: plan revision 2 của Mission #1506 (plan_hash 4e408ab9…, comment 7130496088) chỉ gồm DON-RAC-A, B, C; hai mục sổ trên Issue #1929 (`xet_lai_cach_lam` neo lượt 3 cho ba lớp lặp, và `khac` cho đường thu hẹp).

Bối cảnh: r4 là revision thu hẹp theo ADR-0069 Q3 mục 1. Nó bỏ G3 của r3 và trả `dung_guong`, `TienDo`, `pr`, `may` về đúng như B. Lỗi đọc lại ref giữa H1 và TienDo là lỗi có sẵn ở B, đặc tả ghi ở ngoai_pham_vi và để cho packet kế nhiệm. Hãy tự kiểm lời khai ấy; nếu nó đúng thì chấm đặc tả này theo phạm vi của nó.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: finding mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp TỪNG finding còn mở ở lượt 3 (F01, F04, F05, F10) vào đúng một nhãn `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, kèm bằng chứng tự đo (lệnh, output).
2. Dựng bản sao rời từ 93ada135f6b702c21e6f30efd1395b044def4b2a, áp ban-thu-r4.patch, chạy từng ca y01–y05 và h4 bằng `python3 -B ops/don_rac_test.py --mot-ca <ca>`, với mã bản thử và với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Chạy các đột biến `tuoi_*` và đối chiếu dấu của chốt với bảng nghiệm thu. Dựng lại các phản chứng còn áp dụng của lượt 3 (S3, S4, N1–N3, N5–N7, N9).
3. Đo lại số trong đặc tả đo được offline: kích thước, số ca và đột biến, 533/485/129/140/393/372/356, blob ADR, số dòng xoá của ops/don_rac.py.
4. Kiểm từng mục tiêu, A1–A5 và luật R: có mục tiêu nào thiếu tiêu chí hay đột biến, tiêu chí xanh giả hay đỏ oan, mâu thuẫn nội tại, trái ADR-0070, 0067, 0069 hay luật L1–L7 của .claude/skills/soan-spec/SKILL.md, chỗ người thi hành phải đoán.
5. Săn ít nhất 5 hướng MỚI, chưa có ở ba lượt trước, nhất là thứ các bản vá r4 có thể sinh ra: mỗi hướng ghi giả thuyết, lệnh, output thật cắt gọn, kết luận LỖI / KHÔNG PHẢI LỖI / KHÔNG ĐO ĐƯỢC.
6. Chốt phân loại Windows theo đúng thứ tự của M3.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, cập nhật dần, cuối cùng đủ: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP (slug, finding IDs, trạng thái, mức còn mở, phương án chung, phép kiểm và giới hạn; có dòng cho mọi lớp còn mở ở lượt 3), FINDING chi tiết (nếu có: câu cần đổi và cách vá cho cả lớp), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS.
Finding mới đánh số tiếp từ F11. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-4.json` ở gốc sandbox, `luot` 4, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1929/review/dac-ta-4/VERDICT.md`, và kiểm bằng `packet_loop.py kiem-verdict dac_ta-4.json --truoc cay-kho/ops/specs/wp1929/review/verdict_lop/dac_ta-3.json`.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
