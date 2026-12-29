# Review đặc tả lượt 2: DS1899-TINH-GIET-CHO-PHEP-2 r2 (Issue #2135)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 7af940320b8539a13ae61304c8e5fc99c7dfa458.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 8 GB: tạo tối đa ba bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DS1899-TINH-GIET-CHO-PHEP-2-r2.md, sha256 759b2d1866a2ada9bb8bf5afe3e6aa41a41df0230fb136bd59728e380e867ce7.
- Bản thử: ops/specs/DS1899-TINH-GIET-CHO-PHEP-2/ban-thu-r2.patch, áp lên commit hiện tại (mã nền là dbc536787ff2b379b513cbe2e358e7d3b5f20bd3). Đọc và chạy để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Công cụ đo, cùng thư mục: do_bang.py <kho> i/N <ra.json> (T1, T2, T5; bốn mảnh, mỗi mảnh khoảng hai tới bốn phút), do_hang.py <kho> <ra.json...>, cai_loi.py <kho> i/N <kiểu> <tệp chứa tên hàm> (T4, khoảng nửa phút mỗi hàm mỗi kiểu), do_nhieu.py <kho> <ra.json...> (T9, vài giây), do_duong.py <kho> (T12, 40 giây), do_moi_truong.py <kho> <kho nền> i/N (T10, khoảng hai phút mỗi cấu hình), probe_sequences.py (T11, đặt cạnh thư mục candidate và tmp).
- Mã nền: .claude/dev/packet_loop_test.py (run, chay_suite, _co_sap_do, _phan_loai_giet, vùng "#1899 (ADR-0071): executor"), .claude/dev/packet_loop.py (_die, _load, các chỗ except rộng).
- Luật: docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069, 0071; .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Nguồn gốc: M01 của #1992, hồ sơ git show 98fe525438e64461ada69299c61186461b67e6a0:ops/specs/DEEPSEEK-REVIEWER-CODEX/review/ma-l4/VERDICT.md (và ma-l1, ma-l2, ma-l3). Ba bản vá trước đều là danh sách cấm. Kiểm bản này có đóng cả lớp không, trong ranh giới §4.
- Packet này kế nhiệm #2114 (dừng cứng ở lượt đặc tả 3).
- Lượt 1 (r1, băm 7d472e88) là changes_requested: chỉ còn C04 P2 vá hờ (bang-cho-phep-tu-choi-duong-hop-le); C01 đã vá thật. Toàn văn: ops/specs/DS1899-TINH-GIET-CHO-PHEP-2/review/dt-l1/VERDICT.md, kèm script phản chứng của bạn. Thêm mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp C04 vào đúng một nhãn, kèm bằng chứng bạn tự đo trên bản thử r2. Diff: git diff --no-index ops/specs/DS1899-TINH-GIET-CHO-PHEP-2-r1.md ops/specs/DS1899-TINH-GIET-CHO-PHEP-2-r2.md.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định. Trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Phạm vi đe doạ: người viết test và đột biến làm đúng quy trình nhưng có thể nhầm. Người cố ý giả kết quả nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày là P3.
5. Mỗi finding P2 trở lên có phản chứng đã chạy, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Điểm cần soi
- Có đường nào trong họ ds1899_* mà sản phẩm sập, hay phần dựng kho thử hỏng, nhưng vẫn ra GIET không: gọi CLI không qua run, ChotDs ném sai chỗ, dấu mở bị gỡ sớm hay gỡ nhầm, ngoại lệ bị bắt trong ca, BoQua, SystemExit, tiến trình con quá hạn.
- Hàng nào của hai bảng rộng quá, để một thông báo lỗi thật khớp được; phần thay đổi trong câu có giới hạn đủ không.
- Ngược lại: đột biến ngữ nghĩa thật nào bị xếp nhầm thành tín dụng giả; bảng có làm ca đỏ oan trên Windows (CRLF, đường dẫn, mã hoá) hay khi chạy dưới tải không.
- Thay ds_nc_bam_ho bằng ds_nc_nhan_list có làm mất phép đo nào không.
- Cờ toàn cục của run có rò sang ca họ khác hay giữ sai khi chay_suite lồng nhau không.
- §4 loại trừ và §10 có khai đúng không; §6 vế nào của §2 chưa có ca hay đột biến; số đo có tái lập được không; §8 mã E, §9 lớp mang sang có đúng ADR-0067, ADR-0069 không.

## Đầu ra
Câu trả lời cuối là toàn bộ verdict. Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả bạn tự tính; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3; từng finding (finding cũ còn mở giữ nguyên id, finding mới từ D01), mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch (kèm lệnh đã chạy và kết quả); mục Không đo được. Dòng cuối cùng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema, packet_id DS1899-TINH-GIET-CHO-PHEP-2, loai dac_ta, luot 2, doi_tuong 759b2d1866a2ada9bb8bf5afe3e6aa41a41df0230fb136bd59728e380e867ce7, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng hợp của các lớp có finding ở lượt này và lớp còn mở ở lượt trước (bang-cho-phep-tu-choi-duong-hop-le); lớp không còn finding nào thì finding_ids [], trang_thai dong, muc_cao_nhat_con_mo null; doi_chieu đúng một phần tử cho C04, đúng bốn khoá finding_id_truoc, class_slug, nhan (CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT), bang_chung (chuỗi khác rỗng). Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/DS1899-TINH-GIET-CHO-PHEP-2/review/verdict_lop/dac_ta-1.json, phải rc 0.
