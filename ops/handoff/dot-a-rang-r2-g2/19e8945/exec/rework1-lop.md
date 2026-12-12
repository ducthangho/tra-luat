# Rework 1 — kiểm kê TRƯỚC khi sửa

Nguồn: HEAD `3db701f19296928b4ba28bc0291e6fe5d6acfeae`, test sha256 `76bc46298b9e452f0bb487fa515070fb6b2f57d962028c5d9748622c960c7304`.
Đã đọc toàn thân `_hang_doi_so_doc_lap`, `_mien_doi_so`, `kiem_bo_sinh`, a136–a138;
đối chiếu verdict `53edc7f9…`, không chỉ lấy năm biểu hiện làm danh sách đóng.
Đây là kiểm kê Executor phục vụ vá và nghiệm thu, không phải verdict review.

## `nghiem-thu-khong-co-lap-chot-dich`

| ID đường vào | Chốt / đường cần đo | Cách đóng và phản chứng dự kiến |
|---|---|---|
| A1 | AST `set(mien)` trong chuỗi so | Q5: chỉ đổi lời gọi, từng bộ 1..5; gỡ so AST phải làm a137 đỏ |
| A2 | neo `== dac_ta` | giữ Q1 đổi hai nguồn từng bộ; gỡ neo làm a137 đỏ |
| A3 | lời gọi `_hang_doi_so_doc_lap()` | Q3 MONG/AST/goi; bỏ lời gọi làm a137 đỏ |
| A4 | `gia_tri(...) == BO_DOI_SO_DAC_TA` | giữ literal nhưng ghi đè runtime qua globals, kèm lệch đồng thời Q1; bỏ so runtime làm a137 đỏ |
| A5 | `len(gan) == 1` | gán hai literal cùng giá trị; bỏ chốt duy nhất làm a137 đỏ; thiếu phép gán vẫn bị từ chối |
| A6 | bộ đọc literal không nhận Name/nguồn động | Q3; thay nhánh từ chối bằng đánh giá động làm a137 đỏ |
| A7 | số phần tử thô của hằng đặc tả | thêm bản sao bộ 1 vào literal, giữ tập năm bộ; gỡ `len(BO_DOI_SO_DAC_TA)` làm a137 đỏ |
| A8 | tập `goi` / `mong` | hai cách dựng cùng một chuỗi đầu vào, không phân biệt bằng đầu vào BO_SINH_MONG; gỡ cả hai là một chốt, a136 phải đỏ |
| A9 | độ dài `goi` / `mong` | cùng lý do A8; gỡ cả hai, a136 phải đỏ với bản sao bộ 1 |
| A10 | `len(mien)` và `len(dac_ta)` | là tập đã chuẩn hoá; khi tập bằng hằng năm phần tử thì độ dài bắt buộc là năm. Không tuyên bố là chốt độc lập; đo gỡ cùng so tập A1/A2 |
| A11 | sáu mệnh đề miền Unicode trong vòng `kiem_bo_sinh` | giữ nguyên a136; gỡ từng mệnh đề phải làm a136 đỏ ở đúng thông báo được kiểm |
| A12 | a137 `thay`: neo duy nhất | đo neo vắng/lặp trên bản sao qua chính helper; phải DO:a137, không chấp nhận thay 0 hoặc nhiều lần |
| A13 | a137 `doi_ca`: thực sự sửa lời gọi | đếm lời gọi đã thay; vô hiệu điều kiện khớp phải DO:a137; không dùng lệch BO_SINH_MONG che thất bại |
| A14 | a137 `doi_ca`: cùng bộ lọc với `_mien_doi_so` | dùng cùng điều kiện tên; đổi tên caller aNNN thành a_ten trên bản sao vẫn phải sửa được; đo bộ lọc cũ không đi đủ đường |
| A15 | a137 kết quả xanh/đỏ, rc và đúng tiền tố ca/mệnh đề | đo từng biến thể Q1–Q6; tiêm rc sai/DO sai ca/HONG phải DO:a137 |
| A16 | a138 nhãn v4 hợp lệ / bản cũ | thay kết quả từng nhánh kiem_v4; mỗi nhánh phải DO:a138 |
| A17 | a138 hợp đồng không ném KeyError khi kiem_v4 xử lý đánh giá hợp lệ | mutant g:kiem_v4:385:42 phải DO:a138; bỏ handler phải HONG, không nhận giết |
| A18 | a138 băm phụ thuộc đúng, phần tử lạ, chứa tiền tố/hậu tố | mỗi đầu vào một phản chứng; h2/k3 phải DO:a138, cả trạng thái lẫn danh sách lý do được kiểm |

## `vo-can-doi-thanh-tin-hieu-chot`

| ID đường vào | Vùng bắt ngoại lệ | Cách đóng và phản chứng dự kiến |
|---|---|---|
| B1 | a138 bắt KeyError bao cả G() | đưa nạp module ra ngoài try; KeyError ở import => rc4; lỗi tại kiem_v4 hợp lệ => rc3 theo hợp đồng đã được reviewer chấp nhận |
| B2 | đọc tệp trong `_hang_doi_so_doc_lap` | đưa đọc ra ngoài try: OSError, ValueError (kể cả lỗi giải mã) và TypeError vô can => rc4 |
| B3 | parse AST / tìm phép gán | đưa ra ngoài try; SyntaxError, TypeError/ValueError vô can => rc4 |
| B4 | đánh giá literal | chỉ bắt ValueError/TypeError từ bộ đọc literal bị cấm/không hợp kiểu; giữ từ chối Q3. OSError/SyntaxError trong vùng này vẫn phải rc4 |
| B5 | a137 compile/exec/read nguồn và đồ giả Path.read_text | không có except đổi lỗi; lỗi setup giữ rc4. `chay_ca` là ranh giới chủ ý: ngoại lệ thường => HONG/4, TinHieuChotCa => DO/3 |
| B6 | a138 dựng fixture, ghi tệp, ghi provenance, kiem_tep và ky | đều ngoài try; KeyError/OSError tại các đường ấy => rc4 |

Không có try/except khác trong bốn hàm thuộc phạm vi mã mới. Các lỗi KeyError phát từ chuỗi gọi bên trong kiem_v4 trên fixture hợp lệ thuộc chốt A17, không gọi chúng là lỗi import.

Giới hạn: kiểm kê theo các hàm được prompt giao, đối chiếu toàn thân và các lời gọi trực tiếp; không chứng minh mọi đột biến Python có thể nghĩ ra. Mục bỏ sót mà reviewer tìm thấy vẫn là finding. Kết quả đo sẽ ghi riêng trong `rework1-phan-chung.txt`; bảng này chưa nhận bất kỳ phép đo dự kiến nào là pass.

## Kết quả đo sau vá

`rework1-phan-chung.json/.txt`: 62/62 đạt (41 DO/rc3, 16 HONG/rc4, 5 đối chứng xanh). `rework1-Q.json`: 19/19 biến thể, Q4 xanh; 18 biến thể còn lại DO:a135/rc3.

F1.1: A1 → Q5-1; F1.2: A4 → Q3-gan-lai, A5 → Q3-hai-gan; bổ sung A7 → Q6-lap-dac-ta. F1.3: A13 → chốt không sửa lời gọi, A14 xác nhận cùng miền tên. F2.1: B1 nạp KeyError → HONG:a138/4, mutant g:kiem_v4:385:42 → DO:a138/3. F2.2: B2/B3 đọc/parse lỗi → HONG:a135/4; B4 chỉ lỗi literal ValueError/TypeError → DO:a135/3.

Hint provenance: đã dùng hướng Q5, globals ghi đè, đếm và bộ lọc doi_ca, đưa G ra ngoài try từ review1/goi-y-r1.patch; tự tái dẫn xuất và đo. Bổ sung hai phép gán, phần tử lặp, đưa cả đọc/parse ra ngoài vùng bắt ValueError/TypeError. Không áp patch mù. Đây là kết quả nghiệm thu Executor; chờ Reviewer độc lập xác nhận đóng lớp.
