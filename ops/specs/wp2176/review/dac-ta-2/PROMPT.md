Bạn là reviewer độc lập cho ĐẶC TẢ của packet wp2176 r1 (Issue #2176, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit d29c08165956af8790dd0cc4b8ace6866d68599a, chưa đẩy lên GitHub. Đối tượng: `ops/specs/wp2176-r1.md`, SHA-256 44911ec56cb16a0c04644c6164f7977592f7bec82b871c25416293faa493ea49, cùng bản vá là một phần của đặc tả `ops/specs/wp2176/noi-dung-r1.patch`, SHA-256 189ec5660bf7833b377ba7199d8bdc5f5cf60e5a3be90ccfcba769a6f1826ee9, và công cụ đo `ops/specs/wp2176/do.py`, SHA-256 8a348190ab5c943eddedff711d5bfff4de55c50c0cd553675e3554f582e07830. Kiểm ba băm trước. Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Người soạn: Claude.

Thư mục tạm được phép ghi: /dev/shm/w76r/2 (biến TMPDIR đã trỏ vào đó; đĩa thường gần đầy nên đừng ghi chỗ khác). Dựng tối đa hai cây; `git clone --shared` hoặc `git archive` đều được. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Chủ kho chốt phạm vi như sau, nguyên văn: "(1) tên ca trùng thì đỏ và nêu tên, ở cả chay_suite và ca_dang_ky; (2) thiếu ca đích hoặc ca đối chứng trong kết quả đột biến thì đỏ; (3) BoQua không có OSError là tín dụng giả. Ngoài phạm vi: đổi cách chấm của nhánh chung và nhóm cong_c_k4v_; phần đó xét cùng #2065. Đo trước trên master mới nhất: đột biến nào đổi màu khi áp (2) và (3), liệt kê đủ." Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả, lượt 2, trên cùng revision r1 đã vá (chưa đóng băng nên sửa tại chỗ). Verdict lượt 1: `ops/specs/wp2176/review/dac-ta-1/VERDICT.md`, bản ghi `ops/specs/wp2176/review/verdict_lop/dac_ta-1.json`. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2.3, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

Phép đo nặng đang chạy song song với bạn trên cùng máy (4 nhân), chủ kho cho phép reviewer đọc ngay tệp nào đã ghi xong. Log ở `/dev/shm/w76b/`: `T/*.txt` và `B/*.txt` là trọn bảng đột biến trên bản vá và trên nền cũ (chưa đủ tệp cho tới khi lượt chạy xong; tệp nào có dòng `TỔNG:` là đã ghi xong), `nen/*.txt` là 16 mảnh ca nền, `dai/*.txt` là hai ca `CA_DAI`. Chỉ đọc các tệp ấy. Mỗi lúc chạy nhiều nhất MỘT phép đo để không làm nhiễu lượt kia. Đừng coi tệp chưa xong hay phần chưa có là finding: đặc tả khai rõ là chưa đóng băng khi `so-do-r1.md` thiếu số hay có chỗ lệch.

Việc cần kiểm, tự đo:
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp từng finding F01 tới F07 vào đúng bốn nhãn, chạy lại đúng phản chứng của lượt 1 trên bản vá mới. Finding chưa vá thật thì mang sang với cùng id và class_slug. Finding mới đánh số từ F08.
2. Bản vá mới: đọc các hunk vừa đổi ở `_legacy_main` (đối chứng và phân hạng lấy từ harness gốc), sáu ca `cham2176_*`, mười tám đột biến `t2176_*`. Có đỏ oan trường hợp hợp lệ nào không, có tín dụng giả nào còn lọt trong phạm vi không. Thử vài đột biến của bạn trên dòng mới.
3. `do.py`: `ca` có cho rc 0 đúng lúc không; `so` có bắt được mất dòng, đổi chữ ký, tên mới đỏ, đĩa đầy, mảnh thiếu, ca nền đỏ không, có báo đạt giả không. Dựng log giả nhỏ để thử.
4. Nghiệm thu và quy trình: A1 tới A5 đỏ được khi sai, chạy được thật, hai điều kiện A4a, A4b và đường ra #2177 đúng ADR-0072 Q3 và §10.2.3; H1, dòng khai trần, `mission_issue`, `luat_dung`, `pham_vi_e`, `chua_do_duoc`; lời khai nào rộng hơn phép đo.

Cách chạy riêng ca và đột biến theo tiền tố (đọc tệp trước khi dùng):
`/tmp/claude-0/s/589887527048/scratchpad/v312/bin/python -B ops/specs/wp2176/do.py ca <gốc cây> cham2176_ t2176_,t822_m6_boqua_rua_sap`
Mỗi lần chạy mất khoảng 20 tới 60 giây. Đừng chạy trọn sổ ca, trọn launcher_test hay selftest: ADR-0072 để các bộ ấy sau approve.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2176", loai "dac_ta", luot 2, doi_tuong "44911ec56cb16a0c04644c6164f7977592f7bec82b871c25416293faa493ea49", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2176 dac_ta luot 2", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ bảy finding lượt 1, nhãn đúng một trong `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`. `bang_lop` phải có dòng cho mọi lớp mở ở lượt 1. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>`, phải ra HỢP LỆ.

Trình bày: mục `ĐỐI CHIẾU LƯỢT TRƯỚC` trước, rồi (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
