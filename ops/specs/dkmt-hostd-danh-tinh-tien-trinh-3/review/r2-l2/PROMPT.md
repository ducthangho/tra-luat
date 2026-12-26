# Review đặc tả lượt 2: dkmt-hostd-danh-tinh-tien-trinh-3 r2 (Issue #1935, kế nhiệm #1875)

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập. Đây là review ĐẶC TẢ; mã trong kho chưa đổi. Thư mục làm việc là clone kho tại de20f6d850ac402c5e281207eef424d471bccb4b (= master 93ada13 cộng hồ sơ đặc tả). KHÔNG sửa tệp nào trong thư mục làm việc, không commit, không gọi GitHub. Được ghi và chạy lệnh trong /tmp/claude-0/s/862171019894/scratchpad/w75/nhap5 (chép bản sao vào đó, đặt CARGO_TARGET_DIR ở đó; dùng cargo +1.83.0 với --offline).

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-3-r2.md, sha256 82b87dfbdab11bec26958264015b62307f5564f94fc8b4941b18d6ec2305c2d2 (tự kiểm).
- Bản thử: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-3/ban-thu-r2/: ban-thu.patch (git apply được lên nền), dot-bien.py (cách gọi ở đầu tệp), dot-bien-windows.py, windows-desktop.txt (số đo trên máy Windows thật).
- Lượt trước: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-3/review/r1-l1/VERDICT.md (kèm phan-chung/) và review/verdict_lop/dac_ta-1.json; đặc tả r1 và ban-thu-r1/ nằm cạnh. Đối chiếu TỪNG finding S11, S16, S20, S21, S22, S23 vào bốn nhãn.
- Ba mục sổ xet_lai_cach_lam của lượt 1 đã ghi ở Issue #1935 (bạn không gọi GitHub nên xếp vào "Không đo được").
- Mã nền: .agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/, scripts/, references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md; docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069); .claude/skills/soan-spec/SKILL.md (L1 tới L7).

## Cách làm
1. Với mỗi lớp: nêu một câu bất biến; liệt kê mọi chỗ nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding.
2. Áp bản thử vào một bản sao, chạy ca, chạy dot-bien.py, và tự viết thêm đột biến cho các câu của §2 mà bạn nghi chưa có ca. Kết quả tự đo thắng lời khai.
3. Xếp P2 trở lên chỉ khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được, hoặc trái luật; phải có kịch bản cụ thể (trạng thái đầu, thứ tự việc, kết quả sai) và dòng mã chứng minh. Chi tiết người thi công tự quyết được và gợi ý trình bày là P3.
4. Trong container này không có Windows; số đo Windows nằm ở windows-desktop.txt, bạn đọc mã phần Windows của bản thử.
5. Đường S17 (hai lệnh dừng xen kẽ) chủ kho đã đồng ý tách sang việc riêng; chỉ báo lại nếu bản thử làm nó xấu hơn nền, hoặc lời khai ở §4 sai.

## Lớp phải quét
- tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang: mỗi câu của §2 có ca làm nó đỏ chưa, hoặc đã khai ở §10.
- dong-bo-tep-trang-thai-va-thu-tu-tat: PID và giờ đi cùng nhau ở mọi nơi ghi, xoá; thứ tự tắt, chờ, ghi.
- mac-ket-khong-ro-va-tu-dong-hoi-phuc: có trạng thái nào làm máy không khởi động lại được, hoặc coi host của mình là không phải (rồi mở hai host, hai tunnel).
- tat-nham-tien-trinh: còn đường nào tắt tiến trình không phải của mình mà đặc tả chưa khai ở §4.
- tuan-thu-luat-dac-ta-va-quan-tri: dòng khai, trần, write set, các con số, mã E, lớp kế thừa.
Mở lớp khác khi cơ chế thật sự khác, ghi vì sao.

## Đầu ra (tiếng Việt)
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Rồi: băm đặc tả tự tính; mục "ĐỐI CHIẾU LƯỢT TRƯỚC" cho sáu finding của lượt 1; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; từng finding (id, mức, class_slug, chỗ, cơ chế, bằng chứng, đề xuất vá cả lớp, đột biến khoá lớp); lệnh đã chạy kèm kết quả; "Đã kiểm và sạch"; "Không đo được".
Ghi vào {KET_QUA_FILE} bản ghi JSON verdict_lop.v1 đúng ADR-0069 Q5 (không thêm khoá): schema, packet_id "dkmt-hostd-danh-tinh-tien-trinh-3", loai "dac_ta", luot 2, doi_tuong là sha256 đặc tả, luc (UTC, YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "openai_codex", model_family "gpt"}, nguon "stdout", ket_luan, findings, bang_lop, doi_chieu (sáu finding của lượt 1). Lặp lại đúng JSON ấy trong khối rào json cuối câu trả lời. Dòng CUỐI CÙNG: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
