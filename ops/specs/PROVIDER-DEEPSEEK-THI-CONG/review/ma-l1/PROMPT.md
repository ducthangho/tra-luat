# Review mã lượt 1: PROVIDER-DEEPSEEK-THI-CONG r3 (Issue #1899)

Áp ADR-0060 và ADR-0068 của repo này. Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC; executor là Claude. Thư mục làm việc là clone kho tại ĐÚNG ứng viên a0a6ab42d3c4e547b7b9d81d21cec228dd455eb5 (chưa đẩy lên GitHub). Nền: c423f998134f896196a5a0606337c65df45194d0.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này và thư mục hồ sơ. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp nào ngoài thư mục này và thư mục hồ sơ nêu dưới. KHÔNG đọc gì trong .git. Chỉ một lần đọc ngoài hai thư mục ấy (kể cả thư mục tạm, thư mục nhà, hay tệp do công cụ tự lưu) cũng làm hỏng cả lượt; tệp dài thì đọc từng khoảng dòng, tìm kiếm thì dùng mẫu hẹp. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Hồ sơ (thư mục C:\tl-win\session_015GtxraFkPSaDHtQF83oYdM\rvma1899-1b\ho-so, đã được thêm vào phạm vi đọc)
- C:\tl-win\session_015GtxraFkPSaDHtQF83oYdM\rvma1899-1b\ho-so\diff.patch: nền..ứng viên, 6 tệp, +433/-27.
- C:\tl-win\session_015GtxraFkPSaDHtQF83oYdM\rvma1899-1b\ho-so\SPEC.md: đặc tả đóng băng, sha256 b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186, chủ kho đã duyệt băm.
- C:\tl-win\session_015GtxraFkPSaDHtQF83oYdM\rvma1899-1b\ho-so\LEASE.yaml: lease executor (sensitive, windows required).
- C:\tl-win\session_015GtxraFkPSaDHtQF83oYdM\rvma1899-1b\ho-so\VERDICT-DAC-TA-3.md: verdict đặc tả lượt cuối (approve, còn P3 S08).
- C:\tl-win\session_015GtxraFkPSaDHtQF83oYdM\rvma1899-1b\ho-so\SO_DO.md: số đo của bên thi công. Đó là lời khai; bạn không chạy lệnh nên thứ không tự đọc được thì xếp vào "Không đo được", đừng báo là lỗi.

## Cách làm: REVIEW THEO PHÂN LỚP
1. Làm theo TỪNG LỚP. Với mỗi lớp: nêu một câu bất biến; liệt kê MỌI chỗ trong mã, test và tài liệu mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Gộp mọi biểu hiện cùng cơ chế vào một finding. Báo hết trong lượt này.
2. Dùng lại slug của các lượt đặc tả khi cùng cơ chế: lo-vai-va-danh-tinh-hai-cong, cong-bien-nhan-luong-ngu-va-ho-canon, thieu-dong-bo-protocol-va-luat-quan-tri, loi-phep-do-thanh-dat, bang-chung-kiem-trong, ca-khong-do-dau-ra-hop-dong. Chỉ mở slug mới khi cơ chế thật sự khác, ghi vì sao.
3. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp. Ứng viên còn 17 dòng tới trần 450 dòng thêm, nên nêu cách vá ngắn nhất.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. P2 trở lên phải có đầu vào cụ thể dẫn tới hành vi sai, tiêu chí không được đo, hoặc trái đặc tả hay luật.
5. Các quyết định Q1 tới Q8 của chủ kho và nội dung đặc tả đã đóng băng không phải đối tượng review.

## Điểm cần soi (không giới hạn ở đây)
- Từng mục §2, §3, §6 của đặc tả so với mã: thiếu, thừa, khác.
- `_kiem_deepseek` (ops/lease_publish.py): thứ tự với các chốt cũ, mọi trường khai, biến thể hoa thường, khoảng trắng, kiểu YAML không phải chuỗi, bool ở `du_kien_dong_them`; mọi đường gọi `kiem` có qua hàm này không. Lease không nhắc deepseek có đổi hành vi hay mã thoát không.
- `_ho_sai` ở cả hai tệp: hành vi cho claude, codex, google_antigravity, human có y như trước không.
- `_ds_hop_le` (packet_loop.py): state hợp lệ bị khoá oan; state sửa tay lọt; state hỏng kiểu gây ngoại lệ không được đổi thành mã thoát có thông báo.
- `_doi_ho_canon` và mọi nơi đọc HO_CANON; hai cửa accept.
- Ca `t312`, `ds1899_*` và bảng đột biến: ca có kiểm đúng mã thoát VÀ lý do không, có ca nào thoát sớm mà vẫn tính đạt, đột biến có chết đúng ca đích không.
- docs/adr/0071 với đủ mười điểm a tới k của §2.5, S08, và bảng A6; PROTOCOL §3.2, §4, §7, §20; câu "0 cổng" ở điều k có đúng với mã không.
- Phân loại Windows theo đúng thứ tự các bước của M3 ADR-0060; lượt Windows chưa chạy.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: SHA đã review; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; từng finding (id M01 trở đi, mức, class_slug, tệp:dòng, đầu vào cụ thể và hành vi sai, đề xuất vá cả lớp); bảng A6; phân loại M3; "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "PROVIDER-DEEPSEEK-THI-CONG", loai "ma", luot 1, doi_tuong "a0a6ab42d3c4e547b7b9d81d21cec228dd455eb5", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu [] (lượt mã đầu tiên). Không thêm khoá nào khác. Chỉ một khối json, đặt cuối cùng.
