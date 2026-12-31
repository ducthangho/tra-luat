Bạn là reviewer độc lập cho MÃ của packet wp2181 r3 (Issue #2181, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit 93db604e87aa8392ebc9040f594a8249d417687a (nhánh agent/wp2181-r3-g1-claude), chưa đẩy lên GitHub. Diff cần review: `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57..93db604e87aa8392ebc9040f594a8249d417687a`, đúng một tệp `.claude/dev/packet_loop_test.py` (+277/−32). Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Executor: Claude, theo lease wp2181-r3-g1-claude; đặc tả ghi google_antigravity, chủ kho giao thẳng cho phiên Claude.

Đặc tả đã đóng băng, chủ kho duyệt băm: `/tmp/claude-0/s/589887527048/scratchpad/rv81/dt/wp2181-r3.md`, SHA-256 3685e1973a692b26f2c8d38be6eff15bd7b1e82b66441ea0e2be465a5d9f3e6b. Bản vá trong đặc tả: `/tmp/claude-0/s/589887527048/scratchpad/rv81/dt/noi-dung-r3.patch`, SHA-256 8da9361f6b186cbc883f34ac1a11b82d6df20a3868aeecb5e31dc14e30dfb221. Cùng nội dung ở `git show 3dbfdb3c0da1442993660f1863889e2a20762eea:ops/specs/...`; hồ sơ ba lượt review đặc tả cũng ở commit ấy, `ops/specs/wp2181/review`. Kiểm hai băm trước.

Thư mục tạm được phép ghi: /dev/shm/w81r/M1 (biến TMPDIR đã trỏ vào đó; dựng cây thử ở đây). Mỗi cây khoảng 450 MB; dựng tối đa hai cây. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Phạm vi: (G1) ca đích hay đối chứng vắng trong kết quả đột biến thì đỏ và nêu tên; (G2) BoQua không có OSError là tín dụng giả. Tên ca trùng đã xong ở #2188; cách chấm nhánh chung và nhóm cong_c_k4v_ là #2065. Finding đòi phần ngoài phạm vi là không hợp lệ.

Chủ kho miễn, nguyên văn: "Miễn CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge; CI hậu merge vẫn chạy, đỏ vẫn xử lý. Chỉ chạy test tập trung." Bước đã miễn ghi owner_waived khi có dòng neo SHA, không phải finding.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review mã lượt 1. Finding cùng lớp với hồ sơ đặc tả thì dùng lại đúng slug cũ. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §8, §8.3, §10.2, §12; docs/adr/0053, 0060, 0067, 0068, 0069, 0072.

Việc cần kiểm, tự đo:
1. Diff có đúng bằng bản vá đóng băng không: đúng blob, một tệp, không thêm gì.
2. Mã đúng G1 và G2 chưa; có đường nào trong phạm vi mà ca vắng hay BoQua không có OSError vẫn được tính là đạt; bản vá có làm hỏng ca, công cụ hay job CI có sẵn nào không, gồm lượt mảnh, lượt gom và lượt đêm `--dot-bien`.
3. Năm ca mới `cham2181_*`, 17 đột biến `t2181_*` và ba đột biến có sẵn đổi màu: có răng thật không, có tín dụng giả không, có phụ thuộc nền hay thứ tự chạy không, có để lại trạng thái bẩn (CASES, os.environ, sys.path, sys.argv, thư mục tạm) không.
4. Chạy lại nghiệm thu A2, A3 (trên cả B và T), A4 của đặc tả, hoặc nêu phần nào bạn không chạy.

Số đo của Executor, để đối chiếu chứ không thay phép đo của bạn:
- Linux, Python 3.13.18, 03:01Z tới 03:08Z ngày 31-12-2026, trên đúng commit ứng viên. A1: blob khớp bảng, `git diff --check` rc 0. A2: rc 0, `A2: ĐẠT`, 87/87 ca, 56 đột biến. A3: trên T `ĐẠT, đúng cột T · 11 dòng · rc 1`; trên `6504f715` (cùng blob với B) `lỗi có thật, đúng cột B · 4 dòng · rc 1`. A4: t100 tới t103 rc 0, idiom_py_test ĐẠT, doctrine-scan 21 tệp sạch.
- Chưa chạy: selftest trọn bộ (sau approve, bất biến (a) §12), trọn sổ ca, trọn bảng đột biến, Windows.

Khối `a2` mất khoảng 5 phút, chạy trong clone của ứng viên. Máy chung bộ nhớ 15 GB, tính cả /dev/shm: chạy A2 và A3 lần lượt, đừng song song. Đặc tả có mục Giới hạn; cách hỏng đã nêu ở đó chỉ là finding khi câu nêu sai hay khi nó làm G1, G2 không đạt. Đừng chạy trọn sổ ca, trọn launcher_test hay selftest: ADR-0072 để các bộ ấy sau approve.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2181", loai "ma", luot 1, doi_tuong "93db604e87aa8392ebc9040f594a8249d417687a", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2181 ma luot 1", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu []. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>`, phải ra HỢP LỆ; nếu schema đòi khác thì theo schema.

Trình bày: (a) bảng finding: mã, mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp, kể cả khi approve; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
