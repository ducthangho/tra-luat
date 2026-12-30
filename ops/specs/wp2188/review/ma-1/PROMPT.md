Bạn là reviewer độc lập cho MÃ của packet wp2188 r3 (Issue #2188, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit 02b3c8420d8dc42430f0d985f1e1a8f39be65c0b (nhánh agent/wp2188-r3-g1-claude), chưa đẩy lên GitHub. Diff cần review: `60404e6a4815962d81a3a197362996f137bd251d..02b3c8420d8dc42430f0d985f1e1a8f39be65c0b`, đúng hai tệp `.claude/dev/packet_loop_test.py` (+165) và `.claude/dev/packet_loop_test_manh.py` (+1). Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Executor: Claude, theo lease wp2188-r3-g1-claude; đặc tả ghi google_antigravity, chủ kho giao thẳng cho phiên Claude.

Đặc tả đã đóng băng, chủ kho duyệt băm: `/tmp/claude-0/s/589887527048/scratchpad/rv88/dt/wp2188-r3.md`, SHA-256 5b3b1f693e6ae233400f963fc5761272cce99481751b1f6a4ce10c32af3198ac. Bản vá trong đặc tả: `/tmp/claude-0/s/589887527048/scratchpad/rv88/dt/noi-dung-r3.patch`, SHA-256 fd858081bdc17eb9c6518eaee46fc1956793af3ca940990b0808521dc065ba38. Cùng nội dung ở `git show 27a5c7ac3bf3a6b91d76968452ca9ef0dde08229:ops/specs/...`; hồ sơ ba lượt review đặc tả cũng ở commit ấy, `ops/specs/wp2188/review`. Kiểm hai băm trước.

Thư mục tạm được phép ghi: /dev/shm/w88r/M1 (biến TMPDIR đã trỏ vào đó; dựng cây thử ở đây). Mỗi cây khoảng 450 MB; dựng tối đa hai cây. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Phạm vi: chỉ làm hai ca đăng ký cùng tên thì đỏ và nêu tên, ở cả chay_suite và ca_dang_ky. Phần ca đích vắng và BoQua là #2181; cách chấm nhánh chung và nhóm cong_c_k4v_ là #2065. Finding đòi phần ngoài phạm vi là không hợp lệ.

Chủ kho miễn, nguyên văn: "Miễn cho packet đó: CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge. CI hậu merge vẫn chạy, đỏ vẫn xử lý. Chỉ chạy test tập trung." Bước đã miễn ghi owner_waived khi có dòng neo SHA, không phải finding.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review mã lượt 1. Finding cùng lớp với hồ sơ đặc tả thì dùng lại đúng slug cũ. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §8, §8.3, §10.2, §12; docs/adr/0053, 0060, 0067, 0068, 0069, 0072.

Việc cần kiểm, tự đo:
1. Diff có đúng bằng bản vá đóng băng không: hai blob, hai tệp, không thêm gì.
2. Mã đúng G1 và G2 chưa; có đường nào trong phạm vi mà hai ca trùng tên vẫn cho kết quả đạt; bản vá có làm hỏng ca, công cụ hay job CI có sẵn nào không, gồm lượt mảnh, lượt gom và lượt đêm `--dot-bien`.
3. Hai ca mới và chín đột biến `t2188_*`: có răng thật không, có tín dụng giả không, có phụ thuộc nền hay thứ tự chạy không, có để lại trạng thái bẩn (CASES, os.environ, sys.path, sys.argv, thư mục tạm) không.
4. Chạy lại nghiệm thu A2, A3, A3b, A4 của đặc tả, hoặc nêu phần nào bạn không chạy.

Số đo của Executor, để đối chiếu chứ không thay phép đo của bạn:
- Linux, Python 3.13.18, 18:36Z tới 18:41Z ngày 30-12-2026, trên đúng commit ứng viên. A1: hai blob khớp bảng, `git diff --check` rc 0. A2: rc 0, `nền: 80/80 đạt · BỎ QUA: 0`, 53 dòng `ok … → giết`. A3: tám dòng `rc=1` đúng tên, ba dòng `False` đúng thông báo; trên B: `gộp: 1`, `nền: 1/1 đạt`, rc 0. A4: t100 tới t103 rc 0, idiom_py_test ĐẠT, doctrine-scan 21 tệp sạch; ruff F trên hai tệp B 13, T 13.
- Chưa chạy: selftest trọn bộ (sau approve, bất biến (a) §12), trọn sổ ca, trọn bảng đột biến, Windows.

Khối `a2` mất khoảng 3 tới 5 phút, chạy trong clone của ứng viên. Đừng chạy trọn sổ ca, trọn launcher_test hay selftest: ADR-0072 để các bộ ấy sau approve.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2188", loai "ma", luot 1, doi_tuong "02b3c8420d8dc42430f0d985f1e1a8f39be65c0b", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2188 ma luot 1", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu []. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>`, phải ra HỢP LỆ; nếu schema đòi khác thì theo schema.

Trình bày: (a) bảng finding: mã, mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp, kể cả khi approve; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
