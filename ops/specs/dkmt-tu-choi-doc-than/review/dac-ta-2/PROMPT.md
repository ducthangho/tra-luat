Bạn là reviewer độc lập cho ĐẶC TẢ của packet dkmt-tu-choi-doc-than r1 (Issue #2249, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Thư mục hiện tại là checkout sạch ở commit 580a9a87a387ec75f21c1273a9b0c60fecc35668, chưa đẩy lên GitHub. Đối tượng: `ops/specs/dkmt-tu-choi-doc-than-r1.md`, SHA-256 c9b350e0a0ca601b0cfdf272e1e62b02daa20e8c7092099d27643bcb8f08c66f, kèm bản thử tham khảo `ops/specs/dkmt-tu-choi-doc-than/ban-thu-r1.patch`, SHA-256 c95fc920e62327df11a668a04aed2f21519751d4c2fa5df290f2b7a2e5742a28. Kiểm hai băm trước. Chỉ đọc: không sửa kho, không đẩy gì. Mạng ngoài bị chặn có chủ ý, loopback 127.0.0.1 dùng được. Người soạn: Claude.

Chủ kho giao việc, nguyên văn: "Soạn đặc tả cho #2249: dkmt-hostd đọc nốt thân yêu cầu có giới hạn trước khi đóng, ở mọi nhánh từ chối sớm. Codex review tới khi approve trong trần ADR-0069, rồi trình tôi duyệt băm. Chưa cấp lease, chưa thi công." Issue #2249 ghi: CI Windows đỏ một lần ở ca `hostd:an_emptied_secret_is_replaced` với WinError 10053; host đóng kết nối khi chưa đọc thân. Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả lượt 2 của cùng r1 (chưa đóng băng, đã sửa). Lượt 1 ở commit ddb369561b2c2d6d9999721049ab6f50038c6e5e; verdict: `ops/specs/dkmt-tu-choi-doc-than/review/dac-ta-1/VERDICT.md` và `review/verdict_lop/dac_ta-1.json`. Trước hết viết mục ĐỐI CHIẾU LƯỢT TRƯỚC cho đủ F01 tới F08, giữ nguyên class_slug, chạy lại 11 đột biến sống sót của bạn trên hai ca mới. Hai ca được viết lại; mỗi dòng kiểm chạy ở cả năm chỗ, thử tối đa ba lần. Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

Việc cần kiểm, tự đo:
1. Phạm vi: bảng C1 tới C5 đã đủ mọi nhánh từ chối khi chưa đọc thân trong `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs` chưa. Có nhánh nào bị xếp nhầm ra ngoài phạm vi không.
2. Thiết kế: quy tắc số byte, hạn 1 giây, trần byte. Có mở đường chiếm chỗ kết nối, chặn việc tắt host, làm chậm yêu cầu hợp lệ, hay trái hành vi đang có không.
3. Nghiệm thu: mỗi tiêu chí đo được, đỏ đúng khi hỏng, không đạt oan và không đỏ oan, kể cả trên Windows. Tự nghĩ thêm đột biến vi phạm mục 2 hoặc bảng mục 3 mà hai ca vẫn xanh.
4. Lời khai số, `chua_do_duoc`, `write_set`: có câu nào sai hay rộng hơn phép đo không.
5. Quy trình: dòng khai trần, H1, `luat_dung`, `pham_vi_e`, phân loại Windows.
Bản thử không ràng buộc; lỗi chỉ của bản thử mà đặc tả không đòi thì nêu ở phần ghi chú, trừ khi nó cho thấy đặc tả sai.

Bộ đo ở /dev/shm/dk/rv/kit (ghi được; đọc trước khi dùng): `cay/` là nguồn Rust có bản thử, `goc.rs` là bản nền của http_server.rs, `t/` là target đã dựng. Đặt `export RUSTUP_HOME=/dev/shm/dk/rv/kit/rustup CARGO_HOME=/dev/shm/dk/rv/kit/cargo CARGO_TARGET_DIR=/dev/shm/dk/rv/kit/t TMPDIR=/dev/shm/dk/rv/2`.
- Hai ca: trong `cay/dkmt-hostd`, `/root/.cargo/bin/cargo +1.83.0 test --locked --offline --config profile.dev.debug=false refusal` (khoảng 10 giây).
- Hai mươi tám đột biến: `python3 /dev/shm/dk/rv/kit/dot_bien.py` (khoảng 95 giây, chạy song song, mỗi luồng một bản sao). Thêm đột biến của bạn vào `M` trên một bản sao của script.
- Đếm RST: `cd /dev/shm/dk/rv/kit && python3 do_rst.py hostd-nen` và `hostd-ban-thu`.
Chỉ ghi vào /dev/shm/dk/rv. Không dựng docker, không chạy trọn `test_dkmt.py`, selftest hay launcher_test: CI của PR đo phần ấy.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "dkmt-tu-choi-doc-than", loai "dac_ta", luot 2, doi_tuong "c9b350e0a0ca601b0cfdf272e1e62b02daa20e8c7092099d27643bcb8f08c66f", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review dkmt-tu-choi-doc-than dac_ta luot 2", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu theo schema, đủ F01 tới F08. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>`, phải ra HỢP LỆ; nếu schema đòi khác thì theo schema.

Áp bản thử: `git apply --unidiff-zero`. Mốc và đường dẫn công cụ trong VERDICT lượt 1 có thể cũ.

Trình bày: (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp, kể cả khi approve; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
