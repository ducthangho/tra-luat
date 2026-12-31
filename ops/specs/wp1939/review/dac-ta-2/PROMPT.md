Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 2, của packet wp1939 r3 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = 1ab56eb213806304a49c02e7b7631d6a1f733a6d.
Đối tượng review: `cay-kho/ops/specs/wp1939-r3.md`, sha256 phải là 58878b11408fa07b958e8ab2d99f5138a4c00bbf51eefd7b0cd0086cf9956af9 (kiểm trước, lệch thì dừng và báo blocked).
Verdict lượt 1 (trên r2): `cay-kho/ops/specs/wp1939/review/dac-ta-1/VERDICT.md`, còn 2 P2 (F04, F05) và 1 P3 (F12). Lịch sử packet cũ: `cay-kho/ops/specs/wp1929/review/`.
Bản thử r3: `cay-kho/ops/specs/wp1939/ban-thu-r3.patch` (áp trên 93ada135f6b702c21e6f30efd1395b044def4b2a), chỉ là căn cứ, không phải ứng viên.
Luật R: `cay-kho/ops/specs/wp1939/luat_r.py.txt`, bộ phản chứng `luat_r_kiem.py.txt` cạnh nó.
`bang-chung/`: `T.json`, `B.json` là biên nhận chạy khô trên kho thật của bản thử và của mã nền; `.log` là stderr, `.rc` là mã thoát (clone `cay-kho` có thể thiếu object của vài nhánh; thiếu thì ghi là không đo được).
Lượt này không có mạng; đừng gọi GitHub. Dữ kiện người soạn đọc từ GitHub, bạn ghi là không đo được offline: plan revision 2 của Mission #1506 chỉ gồm DON-RAC-A, B, C; mục sổ `xet_lai_cach_lam` trên Issue #1939 neo lượt 1 cho hai lớp của F04, F05.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: finding mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp TỪNG finding của lượt 1 (F04, F05, F12) vào đúng một nhãn `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, kèm bằng chứng tự đo (lệnh, output).
2. Dựng bản sao rời từ nền, áp ban-thu-r3.patch, chạy các ca y01–y05 và h4 bằng `python3 -B ops/don_rac_test.py --mot-ca <ca>`, với mã bản thử và với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Chạy các đột biến `tuoi_*`, đối chiếu dấu với bảng nghiệm thu. Dựng lại các phản chứng của lượt 1 (H1–H6). Chạy `luat_r_kiem.py.txt` và luật R trên hai biên nhận.
3. Đo lại số trong đặc tả đo được offline.
4. Kiểm từng mục tiêu, A1–A5 và luật R: có mục tiêu nào thiếu tiêu chí hay đột biến, tiêu chí xanh giả hay đỏ oan, mâu thuẫn nội tại, trái ADR-0070, 0067, 0069 hay luật L1–L7 của .claude/skills/soan-spec/SKILL.md, chỗ người thi hành phải đoán.
5. Săn ít nhất 5 hướng MỚI, nhất là thứ cách làm mới có thể sinh ra (hàm so trọn, script luật R và bộ phản chứng của nó): mỗi hướng ghi giả thuyết, lệnh, output thật cắt gọn, kết luận LỖI / KHÔNG PHẢI LỖI / KHÔNG ĐO ĐƯỢC.
6. Chốt phân loại Windows theo đúng thứ tự của M3.

Chạy các phép đo dài song song (máy có 4 nhân), đừng chạy lại phép đã có kết quả.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi mỗi finding vào đó ngay khi đã chứng minh, đừng để dồn tới cuối; cuối cùng đủ: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP (slug, finding IDs, trạng thái, mức còn mở, phương án chung, phép kiểm và giới hạn; có dòng cho mọi lớp còn mở ở lượt 1), FINDING chi tiết (nếu có: câu cần đổi và cách vá cho cả lớp), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS.
Finding mới đánh số tiếp từ F13. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-2.json` ở gốc sandbox, `packet_id` wp1939, `luot` 2, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1939/review/dac-ta-2/VERDICT.md`, và kiểm bằng `packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp1939/review/verdict_lop/dac_ta-1.json`.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
