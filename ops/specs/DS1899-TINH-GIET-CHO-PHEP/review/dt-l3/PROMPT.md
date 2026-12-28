# Review đặc tả lượt 3: DS1899-TINH-GIET-CHO-PHEP r3 (Issue #2114)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 95ed5364358b1fc94abed9d12e42abe2bcd789dd.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Đặt PYTHONDONTWRITEBYTECODE=1.
Ổ đĩa còn khoảng 11 GB: tạo tối đa ba bản sao kho, dùng git clone --shared, đừng chép cả .git. Máy 4 nhân: chạy tối đa 3 tiến trình song song.

## Đối tượng
- Đặc tả: ops/specs/DS1899-TINH-GIET-CHO-PHEP-r3.md, sha256 ecea86f26a6002a90cb80d153af5f14db10d9f392e9e69983b9f66be4adade43.
- Bản thử: ops/specs/DS1899-TINH-GIET-CHO-PHEP/ban-thu-r3.patch, áp lên commit hiện tại (mã nền là 848aa3963602780333c813b3fe54d7efd031a24c). Đọc và chạy để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Công cụ đo, cùng thư mục: do_bang.py <kho> i/N <ra.json> (T1, T2, T5; bốn mảnh, mỗi mảnh khoảng hai tới bốn phút), do_hang.py <kho> <ra.json...>, cai_loi.py <kho> i/N <kiểu> <tệp chứa tên hàm> (T4, khoảng nửa phút mỗi hàm mỗi kiểu), do_nhieu.py <kho> <ra.json...> (T9, vài giây).
- Mã nền: .claude/dev/packet_loop_test.py (run, chay_suite, _co_sap_do, _phan_loai_giet, vùng "#1899 (ADR-0071): executor"), .claude/dev/packet_loop.py (_die, _load, các chỗ except rộng).
- Luật: docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069, 0071; .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Nguồn gốc: M01 của #1992, hồ sơ git show 98fe525438e64461ada69299c61186461b67e6a0:ops/specs/DEEPSEEK-REVIEWER-CODEX/review/ma-l4/VERDICT.md (và ma-l1, ma-l2, ma-l3). Ba bản vá trước đều là danh sách cấm. Kiểm bản này có đóng cả lớp không, trong ranh giới §4.
- Lượt 2 (r2, băm 261d5a42) là changes_requested: C01 P2 và C02 P3 vá hờ (loi-phep-do-thanh-dat), C03 đã vá thật. Toàn văn: ops/specs/DS1899-TINH-GIET-CHO-PHEP/review/dt-l2/VERDICT.md, kèm ba script phản chứng của bạn; lượt 1 ở review/dt-l1/. r3 đổi cách giữ bằng chứng: dấu "chưa hoàn tất" ghi TRƯỚC mỗi lời gọi, chỉ gỡ sau khi kết quả so bảng xong (B2); luật cú pháp cấm bắt lỗi trong hàm phụ (B2b); T9 chèn nhiễu vào từng vị trí. Thêm mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp C01 và C02 vào đúng một nhãn, kèm bằng chứng bạn tự đo trên bản thử r3. Diff hai bản: git diff --no-index ops/specs/DS1899-TINH-GIET-CHO-PHEP-r2.md ops/specs/DS1899-TINH-GIET-CHO-PHEP-r3.md.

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
Câu trả lời cuối là toàn bộ verdict. Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả bạn tự tính; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; phân loại Windows theo ADR-0060 M3; từng finding (finding cũ còn mở giữ nguyên id, finding mới từ C04), mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch (kèm lệnh đã chạy và kết quả); mục Không đo được. Dòng cuối cùng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema, packet_id DS1899-TINH-GIET-CHO-PHEP, loai dac_ta, luot 3, doi_tuong ecea86f26a6002a90cb80d153af5f14db10d9f392e9e69983b9f66be4adade43, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng hợp của các lớp có finding ở lượt này và các lớp còn mở ở lượt trước (chỉ loi-phep-do-thanh-dat); lớp không còn finding nào thì finding_ids [], trang_thai dong, muc_cao_nhat_con_mo null; doi_chieu đúng hai phần tử cho C01, C02, mỗi phần tử đúng bốn khoá finding_id_truoc, class_slug, nhan (CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT), bang_chung (chuỗi khác rỗng). Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/DS1899-TINH-GIET-CHO-PHEP/review/verdict_lop/dac_ta-2.json, phải rc 0.
