Bạn là reviewer độc lập cho ĐẶC TẢ của packet wp2181 r3 (Issue #2181, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit e268dd9e899dec67a2d90d663dbd51371dd1e15c, chưa đẩy lên GitHub. Đối tượng: `ops/specs/wp2181-r3.md`, SHA-256 3685e1973a692b26f2c8d38be6eff15bd7b1e82b66441ea0e2be465a5d9f3e6b, cùng bản vá là một phần của đặc tả `ops/specs/wp2181/noi-dung-r3.patch`, SHA-256 8da9361f6b186cbc883f34ac1a11b82d6df20a3868aeecb5e31dc14e30dfb221. Kiểm hai băm trước. Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Người soạn: Claude.

Thư mục tạm được phép ghi: /dev/shm/w81r/3 (biến TMPDIR đã trỏ vào đó; dựng cây thử ở đây). Dựng tối đa ba cây, bằng `git clone --shared`. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Chủ kho chốt phạm vi gốc ở #2176: "(1) tên ca trùng thì đỏ và nêu tên, ở cả chay_suite và ca_dang_ky; (2) thiếu ca đích hoặc ca đối chứng trong kết quả đột biến thì đỏ; (3) BoQua không có OSError là tín dụng giả. Ngoài phạm vi: đổi cách chấm của nhánh chung và nhóm cong_c_k4v_; phần đó xét cùng #2065." wp2181 làm (2) và (3); (1) đã land ở wp2188. Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Chủ kho giao việc, nguyên văn: "Soạn đặc tả #2181, Codex review tới khi approve trong trần ADR-0069, rồi đẩy một lần và trình tôi duyệt băm. Miễn CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge; CI hậu merge vẫn chạy, đỏ vẫn xử lý. Chỉ chạy test tập trung. Chưa cấp lease, chưa thi công." Nhiệm vụ của bạn là kiểm đặc tả áp đúng phạm vi lời ấy, không phải đòi chạy lại bước đã miễn. Dòng miễn neo SHA chỉ viết được khi có commit ứng viên hay commit merge.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả lượt 3 của wp2181, lượt đầu trên r3. Lượt 2 trên r2 (`3e48295188354f4b02e973fda14b868f36340a63`): hồ sơ ở `ops/specs/wp2181/review/dac-ta-2/VERDICT.md`, bản ghi `ops/specs/wp2181/review/verdict_lop/dac_ta-2.json`, còn một finding F02; lượt 1 ở `dac-ta-1`, `dac_ta-1.json`. Hãy mở câu trả lời bằng mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: chạy lại phản chứng của từng finding trên bản mới, xếp đúng một trong bốn nhãn, kèm số tự đo. Packet tiền nhiệm wp2176 dừng cứng; hồ sơ để nối slug nằm trong commit `27a5c7ac3bf3a6b91d76968452ca9ef0dde08229` của kho này, đường dẫn `ops/specs/wp2176/review/dac-ta-<1..3>/VERDICT.md`. Finding cùng lớp với lượt trước hay packet cũ thì dùng lại đúng slug cũ. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

r3 giữ nguyên phần chốt G1, G2; so với r2 chỉ đổi cách nhận và báo lỗi giàn của `cham2181_boqua`, `cham2181_dau_cuoi`, khối A3 và lời khai về chúng. Đặc tả có mục *Giới hạn, nói thẳng*, gồm cả phần lỗi của chính ca kiểm mà ca không tự tách được; một cách hỏng đã nêu ở đó thì chỉ là finding khi câu nêu sai hoặc khi giới hạn ấy khiến mục tiêu G1 hay G2 không đạt.

Việc cần kiểm, tự đo:
1. Bản vá: áp lên B `6504f7156defc7ff10f3270a222bd521b6aab081`, đúng blob. G1 và G2 đúng như khai. Còn đường nào trong phạm vi mà ca vắng hay `BoQua` không có OSError vẫn được tính là đạt; có ca, đột biến hay công cụ có sẵn nào bị bản vá làm hỏng.
2. Năm ca mới có răng không: thử đột biến của bạn trên bốn hàm được khoá và chỗ gọi chúng. Với mỗi cách hỏng còn sống, nêu nó có thể xảy ra ở đâu, có nằm trong mục Giới hạn không, và chấm mức theo đó.
3. Ba đột biến đổi màu: xử lý có giữ đúng ý định đo ban đầu không, hay chỉ làm chúng xanh lại.
4. Nghiệm thu: hai khối lệnh `a2`, `a3` chạy đúng như viết (a3 trên cả B và T), điều kiện đạt đúng với đầu ra thật, có đường nào ra đạt mà không đo đủ không.
5. Lời khai số và lời khai phạm vi: có câu nào sai hay rộng hơn phép đo không.
6. Quy trình: mục Lời miễn không rộng hơn lời chủ kho, đúng neo và đúng cổng (đọc `kiem-merge` K6, K7 và `kiem-dong-wp` D2); dòng khai trần, `mission_issue`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`, `chua_do_duoc`.

Khối `a2` mất khoảng 5 phút, chạy trong clone của T đã commit. Muốn chạy riêng một ca, gọi `chay_suite(CANONICAL, <thư mục tạm>, {tên ca})` của `packet_loop_test`. Đừng chạy trọn sổ ca, trọn bảng đột biến, trọn launcher_test hay selftest.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2181", loai "dac_ta", luot 3, doi_tuong "3685e1973a692b26f2c8d38be6eff15bd7b1e82b66441ea0e2be465a5d9f3e6b", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2181 dac_ta luot 3", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu có đủ một mục cho mỗi finding của lượt 2, theo schema. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2181/review/verdict_lop/dac_ta-2.json`, phải ra HỢP LỆ; nếu schema đòi khác thì theo schema.

Trình bày: (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp, kể cả khi approve; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
