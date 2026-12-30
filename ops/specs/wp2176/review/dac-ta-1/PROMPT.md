Bạn là reviewer độc lập cho ĐẶC TẢ của packet wp2176 r1 (Issue #2176, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit 4244950d685ef8267fbc0c54c00da9d6c1d90ce0, chưa đẩy lên GitHub. Đối tượng: `ops/specs/wp2176-r1.md`, SHA-256 d1cdc9611b971a93e81a3c304a717947c9070cf255f766751db6b37549f40fd1, cùng bản vá là một phần của đặc tả `ops/specs/wp2176/noi-dung-r1.patch`, SHA-256 b8572ac310548d8e13c685e5bfa85ac933dbefce10c9ee492b2a7eed2a28a18e. Kiểm hai băm trước. Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Người soạn: Claude.

Thư mục tạm được phép ghi: /dev/shm/w76r/1 (biến TMPDIR đã trỏ vào đó; đĩa thường gần đầy nên đừng ghi chỗ khác). Dựng tối đa hai cây; `git clone --shared` hoặc `git archive` đều được. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Chủ kho chốt phạm vi như sau, nguyên văn: "(1) tên ca trùng thì đỏ và nêu tên, ở cả chay_suite và ca_dang_ky; (2) thiếu ca đích hoặc ca đối chứng trong kết quả đột biến thì đỏ; (3) BoQua không có OSError là tín dụng giả. Ngoài phạm vi: đổi cách chấm của nhánh chung và nhóm cong_c_k4v_; phần đó xét cùng #2065. Đo trước trên master mới nhất: đột biến nào đổi màu khi áp (2) và (3), liệt kê đủ." Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả, lượt 1. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

Việc cần kiểm, tự đo:
1. Đủ phạm vi: ba điểm của chủ kho đều có mục tiêu, tiêu chí và mã trong bản vá; không lấn ngoài phạm vi. Tìm đường mà một trong ba lỗi vẫn báo đạt được sau khi áp bản vá: lượt nền, mảnh CI, `--gom`, pha đột biến, đột biến nhắm chính tệp kiểm thử, lời gọi `chay_suite` lồng.
2. Đúng mã: áp bản vá lên cây tạm, kiểm hai blob ở bảng, đọc từng hunk. Chốt mới có đỏ oan trường hợp nào đang hợp lệ không, nhất là `BoQua` có nguyên nhân `OSError` và ca native Windows.
3. Răng của ca và đột biến: năm ca `cham2176_*`, mười đột biến `t2176_*`, ba đột biến đổi màu. Có ca nào đạt vì giàn chứ không vì chốt, có tín dụng giả không. Tự nghĩ vài đột biến khác trên các dòng mới và báo đột biến nào sống sót.
4. Danh sách đổi màu: lời khai "đủ ba" có được phép đo chống đỡ không. Bạn có thể chạy lại các đột biến nêu tên trên B và trên B cộng riêng phần sửa. Đừng chạy trọn bảng 2400 đột biến; nếu nghi một nhóm thì chạy nhóm ấy.
5. Nghiệm thu: mỗi tiêu chí A1 tới A5 có phép đo làm nó đỏ, chạy được bằng công cụ có thật, và không tự mâu thuẫn với `full_mutant_audit`, M3, M9, ADR-0072. Số nào sai hay thiếu đơn vị.
6. Quy trình: dòng khai trần, H1, `write_set`, `pham_vi_e`, `luat_dung`, `chua_do_duoc`; lời khai nào rộng hơn phép đo.

Cách chạy riêng ca và đột biến theo tiền tố (tệp này ngoài kho, đọc trước khi dùng):
`/tmp/claude-0/s/589887527048/scratchpad/v312/bin/python -B -W ignore /tmp/claude-0/s/589887527048/scratchpad/w76/chay.py <gốc cây> cham2176_ t2176_,t822_m6_boqua_rua_sap`
Mỗi lần chạy mất khoảng 20 tới 60 giây. Đừng chạy trọn sổ ca, trọn launcher_test hay selftest: ADR-0072 để các bộ ấy sau approve.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2176", loai "dac_ta", luot 1, doi_tuong "d1cdc9611b971a93e81a3c304a717947c9070cf255f766751db6b37549f40fd1", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2176 dac_ta luot 1", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu []. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>`, phải ra HỢP LỆ.

Trình bày: (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
