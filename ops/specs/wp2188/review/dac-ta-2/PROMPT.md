Bạn là reviewer độc lập cho ĐẶC TẢ của packet wp2188 r2 (Issue #2188, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit baa450fe38ba9bc1d01afefac60ef05a4e830c59, chưa đẩy lên GitHub. Đối tượng: `ops/specs/wp2188-r2.md`, SHA-256 ea47118b1a4a237e9779768a6f52629b3227defcf99fc767eee9d8d846ed075c, cùng bản vá là một phần của đặc tả `ops/specs/wp2188/noi-dung-r2.patch`, SHA-256 8ec972e657b2af130506501b971ff7c759216f589e5d7db48ecfb0465181de3d. Kiểm hai băm trước. Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Người soạn: Claude.

Thư mục tạm được phép ghi: /dev/shm/w88r/2 (biến TMPDIR đã trỏ vào đó; dựng cây thử ở đây). Mỗi cây khoảng 450 MB; dựng tối đa hai cây. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Chủ kho chốt phạm vi gốc ở #2176: "(1) tên ca trùng thì đỏ và nêu tên, ở cả chay_suite và ca_dang_ky; (2) thiếu ca đích hoặc ca đối chứng trong kết quả đột biến thì đỏ; (3) BoQua không có OSError là tín dụng giả. Ngoài phạm vi: đổi cách chấm của nhánh chung và nhóm cong_c_k4v_; phần đó xét cùng #2065." wp2188 chỉ làm (1); (2) và (3) thuộc #2181. Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Chủ kho đồng ý tách wp2180 thành packet này "theo thiết kế gọn" (giữ phạm vi, bỏ công cụ đo riêng, viết lại ca kiểm), và miễn, nguyên văn: "Miễn cho packet đó: CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge. CI hậu merge vẫn chạy, đỏ vẫn xử lý. Chỉ chạy test tập trung." Nhiệm vụ của bạn là kiểm đặc tả áp đúng phạm vi lời ấy, không phải đòi chạy lại bước đã miễn. Dòng miễn neo SHA chỉ viết được khi có commit ứng viên hay commit merge.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả lượt 2 của wp2188, lượt đầu trên r2. Lượt 1 trên r1 (`cae163d982ba01fc56bb12196400d931352b7a8c`): hồ sơ ở `ops/specs/wp2188/review/dac-ta-1/VERDICT.md`, bản ghi `ops/specs/wp2188/review/verdict_lop/dac_ta-1.json`, bốn finding F01 tới F04. Hãy mở câu trả lời bằng mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: chạy lại phản chứng của từng finding trên bản mới, xếp đúng một trong bốn nhãn, kèm số tự đo. Packet tiền nhiệm wp2180 và wp2176 đã dừng cứng; hồ sơ để nối slug ở `ops/specs/wp2180/review`, `ops/specs/wp2176/review`. Finding cùng lớp với lượt trước hay packet cũ thì dùng lại đúng slug cũ. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

r2 không đổi phần chốt (`doi_ten_rieng` và hai lời gọi), chỉ đổi hai ca kiểm, bảng đột biến và lời khai. Đặc tả có mục *Giới hạn, nói thẳng*; một cách hỏng đã nêu ở đó thì chỉ là finding khi câu nêu sai hoặc khi giới hạn ấy khiến mục tiêu G1 hay G2 không đạt.

Việc cần kiểm, tự đo:
1. Bản vá: áp lên B `60404e6a4815962d81a3a197362996f137bd251d`, đúng hai blob. G1 và G2 đúng như khai. Có đường nào trong phạm vi mà hai ca trùng tên vẫn cho kết quả đạt, hoặc có ca, công cụ có sẵn nào bị bản vá làm hỏng.
2. Hai ca mới có răng không: thử đột biến của bạn trên `doi_ten_rieng` và hai lời gọi. Với mỗi cách hỏng còn sống, nêu nó có thể xảy ra ở đâu và chấm mức theo đó.
3. Nghiệm thu: ba khối lệnh `a2`, `a3`, `a3b` chạy đúng như viết, điều kiện đạt đúng với đầu ra thật, có đường nào ra đạt mà không đo đủ không; nhóm ca và đột biến chọn đúng lý do nêu trong đặc tả không.
4. Lời khai số và lời khai phạm vi: có câu nào sai hay rộng hơn phép đo không.
5. Quy trình: mục Lời miễn không rộng hơn lời chủ kho, đúng neo và đúng cổng (đọc `kiem-merge` K6, K7 và `kiem-dong-wp` D2); H1, dòng khai trần, `mission_issue`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`, `chua_do_duoc`.

Khối `a2` mất khoảng 3 tới 5 phút, chạy trong clone của T đã commit. Muốn chạy riêng một ca, gọi `chay_suite(CANONICAL, <thư mục tạm>, {tên ca})` của `packet_loop_test`. Đừng chạy trọn sổ ca, trọn launcher_test hay selftest: ADR-0072 để các bộ ấy sau approve.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2188", loai "dac_ta", luot 2, doi_tuong "ea47118b1a4a237e9779768a6f52629b3227defcf99fc767eee9d8d846ed075c", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2188 dac_ta luot 2", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu có đủ một mục cho mỗi finding của lượt 1, theo schema. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2188/review/verdict_lop/dac_ta-1.json`, phải ra HỢP LỆ; nếu schema đòi khác thì theo schema.

Trình bày: (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp, kể cả khi approve; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
