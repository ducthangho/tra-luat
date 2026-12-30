Bạn là reviewer độc lập cho ĐẶC TẢ của packet wp2176 r2 (Issue #2176, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Kho hiện tại là checkout sạch ở commit 29f7f584d413b03d52695b712a73e673da4e40c1, chưa đẩy lên GitHub. Đối tượng: `ops/specs/wp2176-r2.md`, SHA-256 980028e336ffa6eccb06462a30ca2fe694aa5bcf48bc5544c60b3a7424e30d7d, cùng bản vá là một phần của đặc tả `ops/specs/wp2176/noi-dung-r2.patch`, SHA-256 f2972161cf179f91982c52c9c286e5c0078eb8560ead172c488102106906d50d, và công cụ đo `ops/specs/wp2176/do.py`, SHA-256 9e8fa4226a43b6356d6beab835a70acf117ded6c3b6ac448d78805e623e373e2. Kiểm ba băm trước. Chỉ đọc: không sửa kho, không gọi mạng ghi, không đẩy gì. Người soạn: Claude.

Thư mục tạm được phép ghi: /dev/shm/w76r/3 (biến TMPDIR đã trỏ vào đó; đĩa thường gần đầy nên đừng ghi chỗ khác). Dựng tối đa hai cây; `git clone --shared` hoặc `git archive` đều được. Python có PyYAML và jsonschema: /tmp/claude-0/s/589887527048/scratchpad/v312/bin/python. Tệp chính dài hơn 23 nghìn dòng: tìm bằng rg, đừng đọc trọn.

Chủ kho chốt phạm vi như sau, nguyên văn: "(1) tên ca trùng thì đỏ và nêu tên, ở cả chay_suite và ca_dang_ky; (2) thiếu ca đích hoặc ca đối chứng trong kết quả đột biến thì đỏ; (3) BoQua không có OSError là tín dụng giả. Ngoài phạm vi: đổi cách chấm của nhánh chung và nhóm cong_c_k4v_; phần đó xét cùng #2065. Đo trước trên master mới nhất: đột biến nào đổi màu khi áp (2) và (3), liệt kê đủ." Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Chủ kho nhắn thêm ngày 30-12-2026, sau lượt review thứ hai bắt đầu, nguyên văn: "Miễn CI Windows, full mutant audit, CI hậu merge, chỉ chạy test tập trung". Đặc tả ghi lời ấy ở mục Lời miễn; nhiệm vụ của bạn là kiểm đặc tả áp đúng phạm vi lời miễn, không phải đòi chạy lại các bước đã miễn. `ADR-0060` mục Quyền miễn của chủ kho cho phép chủ kho miễn mọi bước; dòng miễn neo đúng head chỉ viết được khi có commit ứng viên.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả, lượt 3 của packet và lượt đầu của revision r2. Verdict lượt 2: `ops/specs/wp2176/review/dac-ta-2/VERDICT.md`, bản ghi `ops/specs/wp2176/review/verdict_lop/dac_ta-2.json`; lượt 1 ở `dac-ta-1`. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §10.2.3, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

Đĩa `/` gần đầy: mọi tệp tạm và bản sao của bạn đặt trong thư mục tạm được cấp ở `/dev/shm`. Nhóm A4 đã đo xong trên máy này (124 đột biến: 123 `ok`, 1 bỏ qua là `luong_canonical_chay_that_dao_os_name`); bạn không cần chạy lại cả nhóm. Đừng coi việc chưa có `so-do-r2.md` là finding: đặc tả khai rõ chưa trình đóng băng khi tệp ấy thiếu số.

Việc cần kiểm, tự đo:
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp từng finding của lượt 2 (F06, F07, F08, F09, F10) vào đúng bốn nhãn, chạy lại đúng phản chứng của lượt 2. Phép so hai bộ log đã bị bỏ hẳn; kiểm rằng thứ thay nó (A2 tới A5) không để hở điều F06, F08 nêu. Finding chưa vá thật thì mang sang với cùng id và class_slug. Finding mới đánh số từ F11.
2. Bản vá: chỉ `cham2176_ca_vang`, `_cham_mot2176` và ba đột biến mới là khác lượt 2; hai mươi mốt đột biến `t2176_*`. Thử vài đột biến của bạn trên dòng mới của `_legacy_main` và `chay_suite`.
3. `do.py`: có báo đạt giả ở đường nào không: thiếu ca, tiền tố hụt, bỏ qua, đột biến không có dòng `ok`, ca nền đỏ, bộ chia mảnh trả rc khác 0, `j/m`.
4. Lập luận ở A4 rằng nhóm nhắm tệp kiểm thử đủ thay trọn bảng cho phần vừa đổi: đúng hay sai theo mã; con số 124, 103, 21, 25 đúng không.
5. Quy trình: mục Lời miễn không rộng hơn lời chủ kho và không tự miễn bước chưa nêu; H1, dòng khai trần, `mission_issue`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`, `chua_do_duoc`; lời khai nào rộng hơn phép đo.

Cách chạy riêng ca và đột biến theo tiền tố (đọc tệp trước khi dùng):
`/tmp/claude-0/s/589887527048/scratchpad/v312/bin/python -B ops/specs/wp2176/do.py <gốc cây> cham2176_ t2176_,t822_m6_boqua_rua_sap`
Mỗi lần chạy mất khoảng 20 tới 60 giây. Đừng chạy trọn sổ ca, trọn launcher_test hay selftest: ADR-0072 để các bộ ấy sau approve.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "wp2176", loai "dac_ta", luot 3, doi_tuong "980028e336ffa6eccb06462a30ca2fe694aa5bcf48bc5544c60b3a7424e30d7d", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review wp2176 dac_ta luot 3", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ năm finding lượt 2, nhãn đúng một trong `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`. `bang_lop` phải có dòng cho mọi lớp mở ở lượt 2. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2176/review/verdict_lop/dac_ta-2.json`, phải ra HỢP LỆ.

Trình bày: mục `ĐỐI CHIẾU LƯỢT TRƯỚC` trước, rồi (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
