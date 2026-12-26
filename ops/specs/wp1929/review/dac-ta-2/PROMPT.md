Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 2, của packet wp1929 r2 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = 6ab85079f5661fbaf307f08853791fc6ce03e147.
Đối tượng review: `cay-kho/ops/specs/wp1929-r2.md`, sha256 phải là 522e075e4a5a76a673e8b3010bc39573c839ffe6fb4aa5fb46ecd32cc2eeec4f (kiểm trước, lệch thì dừng và báo blocked).
Verdict lượt 1 (trên r1, 1 P1 + 7 P2): `cay-kho/ops/specs/wp1929/review/dac-ta-1/VERDICT.md`. Bản thử r2: `cay-kho/ops/specs/wp1929/ban-thu-r2.patch` (áp trên origin/master 93ada135), chỉ là căn cứ, không phải ứng viên.
`bang-chung/`: T/B `.json` là biên nhận hai lượt chạy khô trên kho thật, `.rc` là mã thoát, `.ref` là danh sách "ngày SHA tên" đọc từ gương ngay sau mỗi lượt; `a3.py <thư mục>` và `a4adr.py` là script người soạn dùng để đo A3 và vế ADR của A4 (a4adr.py có đường dẫn của máy người soạn; tự đọc lại mã rồi viết bản của bạn). Lượt này không có mạng; đừng gọi GitHub. Dữ kiện người soạn đọc từ GitHub, bạn ghi là không đo được offline: plan revision 2 của Mission #1506 (plan_hash 4e408ab9…, comment 7130496088) chỉ gồm DON-RAC-A, B, C.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1; approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp TỪNG finding F01–F08 vào đúng một nhãn `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, kèm bằng chứng tự đo (lệnh, output).
2. Dựng bản sao rời từ 93ada135f6b702c21e6f30efd1395b044def4b2a, áp ban-thu-r2.patch, chạy từng ca y01–y05 và h4 bằng `python3 -B ops/don_rac_test.py --mot-ca <ca>`, với mã bản thử và với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Chạy các đột biến `tuoi_*` và đối chiếu dấu của chốt với bảng nghiệm thu. Dựng lại phản chứng cho F01–F03 trên bản thử r2.
3. Đo lại số trong đặc tả đo được offline (530/484/128/137/393/356, kích thước, số ca và đột biến).
4. Kiểm G1–G6, A1–A5: có mục tiêu nào thiếu tiêu chí hay đột biến, tiêu chí xanh giả hay đỏ oan, mâu thuẫn nội tại, trái ADR-0070, 0067, 0069 hay luật L1–L7 của .claude/skills/soan-spec/SKILL.md, chỗ người thi hành phải đoán.
5. Săn ít nhất 5 hướng MỚI, chưa có ở lượt 1, nhất là thứ các bản vá r2 có thể sinh ra: mỗi hướng ghi giả thuyết, lệnh, output thật cắt gọn, kết luận LỖI / KHÔNG PHẢI LỖI / KHÔNG ĐO ĐƯỢC.
6. Chốt phân loại Windows theo đúng thứ tự của M3.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, cập nhật dần, cuối cùng đủ: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP (slug, finding IDs, trạng thái, mức còn mở, phương án chung, phép kiểm và giới hạn; có dòng cho cả tám lớp của lượt 1), FINDING chi tiết (nếu có: câu cần đổi và cách vá cho cả lớp), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS.
Finding mới đánh số tiếp từ F09.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
