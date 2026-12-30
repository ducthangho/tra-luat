Bạn là reviewer độc lập cho ĐẶC TẢ của packet wp2180 r2 (Issue #2180, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit 94d51f617870fde0548dc7ff45e7912caaf32437, chưa đẩy lên GitHub. Đối tượng: `ops/specs/wp2180-r2.md`, SHA-256 255e8948c4435cc41839fab78acabae4dc1fb4433fdb2f864bd9c9c6d9a34506, cùng bản vá là một phần của đặc tả `ops/specs/wp2180/noi-dung-r2.patch`, SHA-256 cef5613d103810b41a075762eca33d985c96f5d8f12217f959fec1f3c7781484, và công cụ đo `ops/specs/wp2180/do.py`, SHA-256 b55b03ffd3ec1b9bc6d49b1889db1cae8a77ef8bb141f7115b740ab7b74a7439. Kiểm ba băm trước. Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Người soạn: Claude.

Thư mục tạm được phép ghi: /dev/shm/w80r/2 (biến TMPDIR đã trỏ vào đó; dựng cây thử ở đây) và /tmp/claude-0/s/589887527048/scratchpad/rv80/tmpdia (trên đĩa thật, chỉ dùng làm TMPDIR khi chạy `do.py`, vì đĩa chỉ còn khoảng 700 MB, và mỗi lượt A2 dùng khoảng 200 MB: chạy A2 tối đa hai lượt). Dựng tối đa hai cây. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Chủ kho chốt phạm vi gốc ở #2176: "(1) tên ca trùng thì đỏ và nêu tên, ở cả chay_suite và ca_dang_ky; (2) thiếu ca đích hoặc ca đối chứng trong kết quả đột biến thì đỏ; (3) BoQua không có OSError là tín dụng giả. Ngoài phạm vi: đổi cách chấm của nhánh chung và nhóm cong_c_k4v_; phần đó xét cùng #2065." wp2176 dừng cứng nên tách hai packet; wp2180 chỉ làm (1), còn (2) và (3) thuộc #2181. Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Lời miễn của chủ kho cho packet này, nguyên văn: "Miễn cho hai packet kế nhiệm của #2176: CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge. CI hậu merge vẫn chạy, đỏ vẫn xử lý. Chỉ chạy test tập trung." Nhiệm vụ của bạn là kiểm đặc tả áp đúng phạm vi lời ấy, không phải đòi chạy lại bước đã miễn. Dòng miễn neo SHA chỉ viết được khi có commit ứng viên hay commit merge.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả lượt 2 của wp2180, lời gọi đầu tiên cho r2. Lượt 1 (r1): `ops/specs/wp2180/review/dac-ta-1/VERDICT.md` và bản ghi `ops/specs/wp2180/review/verdict_lop/dac_ta-1.json`; năm finding F01 tới F05. Đối chiếu TỪNG finding ấy, chạy lại chính phản chứng của lượt 1 trên bản vá mới, rồi mới kết luận. Mục sổ `xet_lai_cach_lam` đã đăng trước lượt này: https://github.com/ducthangho/tra-luat/issues/2180#issuecomment-8223692295. Hồ sơ packet cũ để đối chiếu và nối slug: `ops/specs/wp2176/review` (lượt cuối: `dac-ta-3/VERDICT.md`). Finding cùng lớp với packet cũ thì dùng lại đúng slug cũ. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

Việc cần kiểm, tự đo:
1. Bản vá: áp lên B `60404e6a4815962d81a3a197362996f137bd251d`, đúng hai blob. G1 và G2 đúng như khai; thử đột biến của bạn trên dòng mới của `chay_suite` và `ca_dang_ky`, và tìm đường nào hai ca trùng tên vẫn cho kết quả đạt.
2. Hai ca mới có răng không: ca nào vẫn xanh khi chốt bị làm hỏng theo cách làm đổi hành vi của G1 hay G2. Với mỗi cách hỏng tìm được, nêu nó có thể xảy ra ở đâu và chấm mức theo đó.
3. `do.py`: có đường nào báo rc 0 mà không đo đủ không. 71 ca có sẵn và 12 đột biến có sẵn chọn đúng lý do đặc tả nêu không, có sót ca nào không.
4. Các lời khai số: 2113/2113, 73, 71, 22, 12, 132 dòng thêm, bảng "Lỗi ở B".
5. Quy trình: mục Lời miễn không rộng hơn lời chủ kho, đúng neo và đúng cổng (đọc `kiem-merge` K6, K7 và `kiem-dong-wp` D2); H1, dòng khai trần, `mission_issue`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`, `chua_do_duoc`; lời khai nào rộng hơn phép đo.

Chạy A2: `TMPDIR=/tmp/claude-0/s/589887527048/scratchpad/rv80/tmpdia /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python -B ops/specs/wp2180/do.py <gốc cây T>`, mất khoảng 2 tới 3 phút. Muốn chạy riêng một ca, gọi `chay_suite(CANONICAL, <thư mục tạm>, {tên ca})` của `packet_loop_test`. Đừng chạy trọn sổ ca, trọn launcher_test hay selftest: ADR-0072 để các bộ ấy sau approve.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2180", loai "dac_ta", luot 2, doi_tuong "255e8948c4435cc41839fab78acabae4dc1fb4433fdb2f864bd9c9c6d9a34506", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2180 dac_ta luot 2", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu có đúng một phần tử cho mỗi finding lượt trước theo schema. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2180/review/verdict_lop/dac_ta-1.json`, phải ra HỢP LỆ; nếu schema đòi khác thì theo schema.

Trình bày: mục `ĐỐI CHIẾU LƯỢT TRƯỚC` trước tiên; (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp, kể cả khi approve; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
