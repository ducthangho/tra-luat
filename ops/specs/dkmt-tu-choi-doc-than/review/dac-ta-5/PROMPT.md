Bạn là reviewer độc lập cho ĐẶC TẢ của packet dkmt-tu-choi-doc-than r3 (Issue #2249, kho ducthangho/tra-luat). Trả lời bằng tiếng Việt.

Thư mục hiện tại là checkout sạch ở commit f74544b94080925c29ea763bf949691c8b24a713, chưa đẩy lên GitHub. Đối tượng: `ops/specs/dkmt-tu-choi-doc-than-r3.md`, SHA-256 4d14667398f058e03a0e52037a807b3d4cdebc025c570ad64e86644cc0340936, kèm bản vá PHẢI DÙNG `ops/specs/dkmt-tu-choi-doc-than/ban-va-r3.patch`, SHA-256 d244416539769eee815b4df5cbebe8ec6cf80af1348e056f2f7bafcb7e44a863. Kiểm hai băm trước. Chỉ đọc: không sửa kho, không đẩy gì. Mạng ngoài bị chặn có chủ ý, loopback 127.0.0.1 dùng được. Người soạn: Claude.

Chủ kho giao việc, nguyên văn: "Soạn đặc tả cho #2249: dkmt-hostd đọc nốt thân yêu cầu có giới hạn trước khi đóng, ở mọi nhánh từ chối sớm. Codex review tới khi approve trong trần ADR-0069, rồi trình tôi duyệt băm. Chưa cấp lease, chưa thi công." Issue #2249 ghi: CI Windows đỏ một lần ở ca `hostd:an_emptied_secret_is_replaced` với WinError 10053; host đóng kết nối khi chưa đọc thân. Finding đòi làm phần ngoài phạm vi là không hợp lệ; phần trong phạm vi mà làm hờ là finding.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đây là review đặc tả lượt 5, lời gọi thứ hai và cuối cùng trên r3 (lời gọi bị dừng vẫn được tính), revision cuối trong trần ADR-0069. Hồ sơ lượt trước: `ops/specs/dkmt-tu-choi-doc-than/review/dac-ta-{1,2,3,4}/VERDICT.md` và `review/verdict_lop/dac_ta-{1,2,3,4}.json`. Trước hết viết mục ĐỐI CHIẾU LƯỢT TRƯỚC cho đủ hai finding mở ở lượt 4 (F10 `bang-chung-nguyen-nhan-dot-bien`, F06 `loi-khai-vuot-phep-do`), giữ nguyên class_slug.

Bối cảnh: đây là việc sửa độ tin cậy của một máy chủ HTTP cục bộ do chính chủ kho viết, để máy gọi luôn đọc được câu trả lời từ chối. Một lần gọi trước cho lượt 5 bị bộ lọc nội dung dừng giữa chừng và không có verdict. Vì vậy chia việc lại: bộ thử sai đã có sẵn trong `dot_bien.py` (49 biến thể và 5 đối chứng, gồm hai trong ba biến thể sống và lỗi mở cổng giả lập của lượt 4; biến thể sống thứ ba, hạn đặt trước khi gửi câu trả lời, được khai là giới hạn đã biết ở mục 4). Bạn ĐỌC đặc tả, bản vá và công cụ, rồi CHẠY các bộ có sẵn để kiểm lời khai. Không cần viết thêm biến thể mã; thấy thiếu trường hợp nào thì mô tả bằng lời trong finding, kèm câu nó trái và ngưỡng nó vượt, phiên soạn sẽ viết và chạy.
Mục sổ `xet_lai_cach_lam` neo dac_ta-4 đã đăng trước lượt này ở https://github.com/ducthangho/tra-luat/issues/2249#issuecomment-8273760299 (mạng bị chặn nên bạn không đọc được; ghi là không đo được).
Cả năm nhánh qua một chỗ gọi, độ dài do một hàm thuần tính, bản vá là bản bắt buộc và A7 kiểm executor không sửa khác. Vì vậy mã trong bản vá chính là mã sẽ vào kho: review nó như review mã (đúng mục 2 và bảng mục 3, không đổi hành vi yêu cầu hợp lệ, thứ tự xét như cũ). `dot_bien.py` nằm trên nhánh đặc tả, không nằm trong write set của packet mã. Ca kiểm canh hồi quy cho đúng bản ấy; trường hợp thiếu mà bạn mô tả thì nêu cả khả năng nó vào được kho khi A7 đang áp dụng, rồi mới chấm mức.
Nguồn luật: docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §12; docs/adr/0053, 0055, 0060, 0067, 0068, 0069, 0072; .claude/skills/soan-spec/SKILL.md mục 2 và 4.

Việc cần kiểm, tự đo:
1. Phạm vi: bảng C1 tới C5 đã đủ mọi nhánh từ chối khi chưa đọc thân trong `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs` chưa. Có nhánh nào bị xếp nhầm ra ngoài phạm vi không.
2. Thiết kế: quy tắc số byte, hạn 1 giây, trần byte. Có mở đường chiếm chỗ kết nối, chặn việc tắt host, làm chậm yêu cầu hợp lệ, hay trái hành vi đang có không.
3. Nghiệm thu: mỗi tiêu chí đo được, đỏ đúng khi hỏng, không đạt oan và không đỏ oan, kể cả trên Windows. Đối chiếu từng câu của mục 2 và bảng mục 3 với ca và biến thể đang canh nó; câu nào không có gì canh thì nêu.
4. Lời khai số, `chua_do_duoc`, `write_set`: có câu nào sai hay rộng hơn phép đo không.
5. Quy trình: dòng khai trần, H1, `luat_dung`, `pham_vi_e`, phân loại Windows.
Bản vá ràng buộc: lỗi của nó là finding.

Bộ đo ở /dev/shm/dk/rv/kit5 (ghi được; đọc trước khi dùng): `cay/` là nguồn Rust có bản vá, `goc.rs` là bản nền của http_server.rs, `t/` là target đã dựng. Đặt `export RUSTUP_HOME=/dev/shm/dk/rv/kit/rustup CARGO_HOME=/dev/shm/dk/rv/kit/cargo CARGO_TARGET_DIR=/dev/shm/dk/rv/kit5/t TMPDIR=/dev/shm/dk/rv/6`.
- Ba ca: trong `cay/dkmt-hostd`, `/root/.cargo/bin/cargo +1.83.0 test --locked --offline --config profile.dev.debug=false refusal` (khoảng 10 giây).
- Đột biến: `python3 /dev/shm/dk/rv/kit5/dot_bien.py /dev/shm/dk/rv/kit5/cay <thư mục trống trong rv/6>` (khoảng 100 giây, 6 luồng; cần `cargo` của /root/.cargo/bin trong PATH). Cần khoảng 2 GB bộ nhớ trống: đừng chạy cùng lúc với việc nặng khác.
- Đếm RST: `cd /dev/shm/dk/rv/kit5 && python3 do_rst.py hostd-nen` và `hostd-ban-va`.
Chỉ ghi vào /dev/shm/dk/rv. Không dựng docker, không chạy trọn `test_dkmt.py`, selftest hay launcher_test: CI của PR đo phần ấy.

Ngoài câu trả lời, ghi bản ghi `verdict_lop.v1` (JSON, UTF-8) vào đúng tệp KET_QUA_FILE nêu ở câu lệnh gọi, với schema "verdict_lop.v1", packet_id "dkmt-tu-choi-doc-than", loai "dac_ta", luot 5, doi_tuong "4d14667398f058e03a0e52037a807b3d4cdebc025c570ad64e86644cc0340936", luc là giờ UTC hiện tại dạng YYYY-MM-DDTHH:MM:SSZ, reviewer {"provider":"openai_codex","model_family":"openai"}, nguon "Codex offline review dkmt-tu-choi-doc-than dac_ta luot 5", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai "mo" hoặc "dong", muc_cao_nhat_con_mo hoặc null}], doi_chieu theo schema, đủ các finding mở ở lượt 4; kiểm với `--truoc` là bản ghi lượt 4. Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>`, phải ra HỢP LỆ; nếu schema đòi khác thì theo schema.

Áp bản vá: `git apply --unidiff-zero`. Mốc và đường dẫn công cụ trong các VERDICT trước có thể cũ.

Trình bày: (a) bảng finding: mã F01.., mức, class_slug, tệp:dòng, sai gì, phép đo tái hiện, cách vá theo lớp; (b) bảng lớp, kể cả khi approve; (c) đã đo và không đo được; (d) chốt phân loại Windows theo M3.
Dòng không rỗng cuối cùng của câu trả lời phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
