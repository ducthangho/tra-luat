Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 1, của packet wp1939 r2 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = ca771d00397544fb1d07d251de82e77ecf7649a8.
Đối tượng review: `cay-kho/ops/specs/wp1939-r2.md`, sha256 phải là 4ac1771815152016e2382836c414d5d04968c3e578dfb3b8612cfdff141dc0c8 (kiểm trước, lệch thì dừng và báo blocked).
Packet này tách từ wp1929 theo ADR-0069 Q3 mục 2. Lịch sử: `cay-kho/ops/specs/wp1929-r4.md` và `cay-kho/ops/specs/wp1929/review/dac-ta-1/` tới `dac-ta-4/`, tệp `VERDICT.md`. Lượt 4 trên wp1929 r4 còn 3 P2: F04, F05, F11.
Bản thử r2: `cay-kho/ops/specs/wp1939/ban-thu-r2.patch` (áp trên origin/master 93ada135), chỉ là căn cứ, không phải ứng viên.
`bang-chung/`: `T.json`, `B.json` là biên nhận chạy khô trên kho thật của bản thử và của mã nền; `.log` là stderr, `.rc` là mã thoát. Script luật R: `cay-kho/ops/specs/wp1939/luat_r.py.txt <biên nhận> <kho git> <log>` (clone `cay-kho` có thể thiếu object của vài nhánh; thiếu thì ghi là không đo được).
Lượt này không có mạng; đừng gọi GitHub. Dữ kiện người soạn đọc từ GitHub, bạn ghi là không đo được offline: plan revision 2 của Mission #1506 chỉ gồm DON-RAC-A, B, C; Issue #1939; hai mục sổ trên Issue #1929 neo lượt 4 (`xet_lai_cach_lam` và `khac` cho đường tách).

r1 chưa có verdict nào: lượt trên r1 chết giữa chừng do container khởi động lại. Đây là lượt 1 của packet.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định, giữ slug cũ của wp1929 nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: finding mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục ĐỐI CHIẾU PACKET CŨ: xếp TỪNG finding còn mở ở lượt 4 của wp1929 (F04, F05, F11) vào đúng một nhãn `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, kèm bằng chứng tự đo (lệnh, output). Kiểm bảng `hinh_dang_ke_thua` với bốn bản ghi `verdict_lop` của wp1929 và ADR-0069 Q3.
2. Dựng bản sao rời từ 93ada135f6b702c21e6f30efd1395b044def4b2a, áp ban-thu-r2.patch, chạy từng ca y01–y05 và h4 bằng `python3 -B ops/don_rac_test.py --mot-ca <ca>`, với mã bản thử và với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Chạy các đột biến `tuoi_*` và `toi_da_theo_ten`, đối chiếu dấu của chốt với bảng nghiệm thu. Dựng lại các phản chứng của lượt 4: N7, S6, M1, M3, M4, M5, M6, M8, M9.
3. Đo lại số trong đặc tả đo được offline: kích thước, số ca và đột biến, 531/484/128/138/393/372/356, blob ADR, vế `ast` của A4.
4. Kiểm từng mục tiêu, A1–A5 và luật R: có mục tiêu nào thiếu tiêu chí hay đột biến, tiêu chí xanh giả hay đỏ oan, mâu thuẫn nội tại, trái ADR-0070, 0067, 0069 hay luật L1–L7 của .claude/skills/soan-spec/SKILL.md, chỗ người thi hành phải đoán.
5. Săn ít nhất 5 hướng MỚI, chưa có ở bốn lượt của wp1929, nhất là thứ các bản vá mới có thể sinh ra (dòng `dau_vao`, đoạn xếp thứ tự dùng chung bảng ngày, luật R mới): mỗi hướng ghi giả thuyết, lệnh, output thật cắt gọn, kết luận LỖI / KHÔNG PHẢI LỖI / KHÔNG ĐO ĐƯỢC.
6. Chốt phân loại Windows theo đúng thứ tự của M3.

Chạy các phép đo dài song song (máy có 4 nhân), đừng chạy lại phép đã có kết quả.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, và ghi mỗi finding vào đó ngay khi đã chứng minh, đừng để dồn tới cuối; cuối cùng đủ: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, ĐỐI CHIẾU PACKET CŨ, BẢNG LỚP (slug, finding IDs, trạng thái, mức còn mở, phương án chung, phép kiểm và giới hạn; có dòng cho mọi lớp ở `hinh_dang_ke_thua`), FINDING chi tiết (nếu có: câu cần đổi và cách vá cho cả lớp), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS.
Finding còn lại từ wp1929 giữ số cũ; finding mới đánh số tiếp từ F12. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-1.json` ở gốc sandbox, `packet_id` wp1939, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1939/review/dac-ta-1/VERDICT.md`, `bang_lop` và `doi_chieu` rỗng vì là lượt 1 của packet, và kiểm bằng `packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
