# Review đặc tả lượt 3: dkmt-hostd-gio-khoi-dong r3 (Issue #1940, kế nhiệm #1935)

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập. Đây là review ĐẶC TẢ; mã trong kho chưa đổi. Thư mục làm việc là clone kho tại 68480df4a3d79abaadddde758b076b58ec693423 (= master 93ada13 cộng hồ sơ đặc tả; thư mục skill giống hệt master 6ec7a66). KHÔNG sửa tệp nào trong thư mục làm việc, không commit, không gọi GitHub. Được ghi và chạy lệnh trong /tmp/claude-0/s/862171019894/scratchpad/w75/nhap11 (chép bản sao vào đó, đặt CARGO_TARGET_DIR ở đó; dùng cargo +1.83.0 với --offline).

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-gio-khoi-dong-r3.md, sha256 f1f758d20fa0123909a7b6f244873429e44ef8e2104eae2b75a92e4db5e00121 (tự kiểm).
- Bản thử: ops/specs/dkmt-hostd-gio-khoi-dong/ban-thu-r3/: ban-thu.patch (git apply được lên nền), thay.py (20 chỗ đổi trong mã có sẵn), dot-bien.py, tu-dong.py, dot-bien-windows.py, kiem-giu-nguyen.py, kiem-tai-lieu.py, phan-chung.py, phan-chung-luot-2.rs, phan-chung-luot-3.rs (cách gọi ở đầu tệp phan-chung.py), tu-dong.txt, phan-chung-r1.txt, phan-chung-r2.txt, phan-chung-r3.txt, phan-chung-r3-nen.txt, windows-desktop.txt, windows-asus.txt. Hai bộ đột biến tự đặt trần bộ nhớ 4 GB; đừng chạy chúng cùng lúc với nhau.
- Lượt 2: review/r2-l2/VERDICT.md và phan-chung/ trong ops/specs/dkmt-hostd-gio-khoi-dong/; lượt 1 ở review/r1-l1/. Bảy finding G01 tới G07 của lượt 2 phải đối chiếu (G03, G05, G06 lượt 2 đã ghi ĐÃ VÁ THẬT; chỉ kiểm lại không bị mở lại).
- Lời gọi trước của lượt 3 bị bộ lọc nội dung của nhà cung cấp ngắt, không có verdict; §1 của đặc tả kể lại và nói đã sửa gì sau đó. Các ca nó để lại đã nằm trong phan-chung-luot-3.rs.
- Ref origin/master trong clone vừa được fetch, dùng cho các phép kiểm của ADR-0053 và ADR-0055.
- Mã nền: .agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/, scripts/, references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md; docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069); .claude/skills/soan-spec/SKILL.md (L1 tới L7).

## Phạm vi chủ kho đã chốt
Chỉ thêm giờ khởi động và không tắt khi lệch giờ; trình tự start/stop giữ như master; khi thiếu một trong hai giờ thì xử lý như master (chủ kho đã bỏ quyết định 24-12 cho gói này). Vấn đề có sẵn trên master mà bản thử không làm xấu hơn thuộc §4 và Issue #1941: chỉ báo khi §4 khai sai hoặc khi bản thử làm xấu hơn nền, kèm đối chứng chạy trên nền.

## Cách làm
0. Mục ĐỐI CHIẾU LƯỢT TRƯỚC đứng trước kết luận: xếp từng finding G01 tới G07 vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo.
1. Với mỗi lớp: nêu một câu bất biến; liệt kê mọi chỗ nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding.
2. Áp bản thử vào một bản sao, chạy ca, chạy dot-bien.py và kiem-giu-nguyen.py, chạy lại các tệp phan-chung-luot-*.rs bằng phan-chung.py. Câu nào của §2 bạn nghi chưa có ca thì đổi một dòng của bản thử rồi xem ca có đỏ không. Kết quả tự đo thắng lời khai.
   Đây là phép kiểm độ tin cậy của một công cụ khởi động và dừng dịch vụ của chính chủ kho, chạy trên đồ giả trong bộ nhớ. Ưu tiên chạy các ca có sẵn; ý nào cần dựng lịch mới phức tạp thì mô tả bằng lời (trạng thái đầu, thứ tự việc, kết quả mong đợi) trong verdict để phiên điều phối viết và chạy.
3. Kiểm kỹ lập luận ở §2.3: có lịch hay trạng thái nào mà lệnh cư xử khác với nền khi tiến trình đã ghi đã hết, hoặc coi host hay tunnel còn sống của mình là đã hết không; 20 chỗ đổi có sót chỗ nào hỏi hay tắt theo PID trong tệp không.
4. Xếp P2 trở lên chỉ khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được, hoặc trái luật; phải có kịch bản cụ thể (trạng thái đầu, thứ tự việc, kết quả sai) và dòng mã chứng minh. Chi tiết người thi công tự quyết được và gợi ý trình bày là P3.
5. Trong container này không có Windows; bạn đọc mã phần Windows của bản thử và số đo.

6. Sau mỗi lớp quét xong, ghi ngay kết quả của lớp ấy vào GHI-CHEP.md trong thư mục nháp, để lượt bị ngắt không mất kết quả.

## Lớp phải quét
- tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang: mỗi câu của §2 có ca làm nó đỏ chưa, hoặc đã khai ở §10.
- dong-bo-tep-trang-thai-va-thu-tu-tat: PID và giờ đi cùng nhau ở mọi nơi ghi, xoá; thứ tự tắt, chờ, ghi.
- mac-ket-khong-ro-va-tu-dong-hoi-phuc: có trạng thái nào làm máy không khởi động lại được, hoặc coi host của mình là không phải (rồi mở hai host, hai tunnel).
- tat-nham-tien-trinh: còn đường nào tắt tiến trình không phải của mình mà đặc tả chưa khai ở §4.
- tuan-thu-luat-dac-ta-va-quan-tri: dòng khai, trần, write set, các con số, mã E, lớp kế thừa.
Mở lớp khác khi cơ chế thật sự khác, ghi vì sao.

## Đầu ra (tiếng Việt)
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Rồi: băm đặc tả tự tính; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; từng finding (id, mức, class_slug, chỗ, cơ chế, bằng chứng, đề xuất vá cả lớp, đột biến khoá lớp); lệnh đã chạy kèm kết quả; "Đã kiểm và sạch"; "Không đo được".
Ghi vào {KET_QUA_FILE} bản ghi JSON verdict_lop.v1 đúng ADR-0069 Q5 (không thêm khoá): schema, packet_id "dkmt-hostd-gio-khoi-dong", loai "dac_ta", luot 3, doi_tuong là sha256 đặc tả, luc (UTC, YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "openai_codex", model_family "gpt"}, nguon "stdout", ket_luan, findings, bang_lop, doi_chieu (các finding còn mở ở lượt 2, đúng dạng Q5). Lặp lại đúng JSON ấy trong khối rào json cuối câu trả lời. Dòng CUỐI CÙNG: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
