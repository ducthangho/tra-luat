# Rework 2 — kiểm kê trước khi sửa

Nguồn: HEAD `9277180ad04c98657c7a945e0f599ebb8e21d87f`, tree
`311b1aa8e9f7b981fb84836cb1ae0764e0d9db4c`, test SHA-256
`7f19881f36256207258c32d8bb4111d9ebfae1f22a2912af987e93338801a162`.
Đọc toàn thân `_hang_doi_so_doc_lap`, `kiem_bo_sinh`, a136–a138 và
`_mien_doi_so`; tái dùng giàn đo `rework1-do-phan-chung.py`, không sửa tệp thật để đo.
Đây là kiểm kê và nghiệm thu của Executor, không phải verdict Reviewer.

## Lớp `nghiem-thu-khong-co-lap-chot-dich`

Mọi đường dưới đây phải có phép đo trong log rework2, kể cả mệnh đề dư thừa.
Gỡ các mệnh đề suy ra nhau phải đo cả riêng lẫn nhóm; không lấy số đếm thô
của hằng để suy nó có năm bộ phân biệt (sai ở A10 lượt trước).

| ID | Đường vào/chốt | Phép gỡ và phản chứng dự kiến |
|---|---|---|
| A1 | So tập AST `set(mien)` | Gỡ riêng, rồi gỡ kèm độ dài AST; a137/Q5 phải đỏ |
| A2 | Neo `== dac_ta` | Gỡ neo; a137/Q1 phải đỏ |
| A3 | Gọi `_hang_doi_so_doc_lap` | Gỡ lời gọi; a137/Q3 phải đỏ |
| A4 | Literal bằng giá trị runtime | Gỡ so runtime; a137/Q3-gan-lai phải đỏ |
| A5 | Đúng một phép gán | Gỡ `len(gan)==1`; a137/Q3-hai-gan phải đỏ |
| A6 | Từ chối biểu thức động | Gỡ từ chối, đánh giá biểu thức động; a137/Q3 phải đỏ |
| A7 | Số phần tử thô hằng đặc tả | Gỡ `len(BO_DOI_SO_DAC_TA)`; a137/Q6 phải đỏ |
| A8 | Tập `goi`/`mong` | Gỡ riêng từng vế và cả cặp; cả cặp phải làm a136 đỏ |
| A9 | Độ dài `goi`/`mong` | Gỡ riêng từng vế và cả cặp; cả cặp phải làm a136 đỏ |
| A10 (F1.4) | Đúng năm bộ phân biệt: `len(dac_ta)`/`len(mien)` | Gỡ riêng từng vế và cả cặp; thêm Q7: năm phần tử thô, bốn bộ phân biệt, ba nguồn cùng theo; gỡ cả cặp phải làm a137 đỏ |
| A11a–f | Sáu mệnh đề Unicode trong vòng lặp | Gỡ từng vị từ: số lượng, category vắng, lặp category, thuộc cam, biên 0080, cuối ngoài BMP; a136 phải đỏ |
| A12 | a137/thay: neo duy nhất | Tiêm neo vắng/lặp; đo thêm gỡ bang neo với cùng kích thích, ghi cả hai kết quả |
| A13 | a137/doi_ca: có lời gọi được sửa | Vô hiệu khớp, có và không gỡ neo A2; đo thêm gỡ bang đếm với cùng kích thích |
| A14 | a137/doi_ca: bộ lọc caller | Đổi tên caller hợp lệ không có số; gỡ nhánh xử lý tên ấy bằng bộ lọc cũ phải đỏ |
| A15 | a137: rc, tiền tố đúng ca/mệnh đề, đối chứng xanh | Tiêm rc0/rc4/DO sai ca/DO sai mệnh đề/đối chứng có output; đo từng thành phần bị gỡ với chính kích thích đó |
| A16 | a138: v4 hợp lệ và bản cũ | Tiêm kết quả sai mỗi nhánh; gỡ chốt nhãn để đo sức phân biệt |
| A17 | a138: KeyError khi đánh giá hợp lệ | Mutant g:kiem_v4:385:42 phải DO:a138/3; gỡ handler phải HONG/4 |
| A18 | a138: phụ thuộc đúng/lạ/prefix/suffix, cả nhãn và lý do | Mutant h2/k3; tiêm sai từng thành phần kết quả ở cả bốn đầu vào; gỡ từng chốt trong ky trên bản sao để đo sức phân biệt |
| A19 (F1.5) | Bộ đọc: tên hàm phải là chr | Gỡ kiểm tên; thêm Q3-ham-la: hàm khác đọc BO_SINH_MONG, nhận một hằng số nguyên, trả đúng giá trị; a137 phải đỏ |
| A20 | Bộ đọc: Constant/Tuple/Add/Call/Name/số đối số/keywords/kiểu int | Đo gỡ riêng từng vị từ hình dạng; ghi kết quả cả khi tương đương trên đầu vào nguồn hợp lệ; gỡ toàn bộ bộ đọc là A6 |
| A21 | Vòng lặp kiểm đủ năm bộ | Cắt vòng lặp, có và không giữ vế goi; a136 phải đỏ nhờ bộ sinh giả chỉ sai tại bộ bị bỏ |

Các cặp A8/A9: trên mọi đầu vào BO_SINH_MONG mà vòng lặp không bị sửa,
`goi` và `mong` có cùng chuỗi giá trị, nên là một chốt. A21 đo riêng trường hợp
sửa chính vòng lặp. A10: khi tập AST bằng tập đặc tả, hai độ dài tập bằng nhau,
nên là một chốt; không đồng nhất với A7 (độ dài tuple thô).

Các chốt của chính giàn a137/a138 (A12–A18) được đo hai chiều bằng cùng kích
thích: có chốt phải DO, bỏ chốt cho thấy kết quả xanh/HONG sai hợp đồng.
Không gọi kết quả xanh sau gỡ chốt là phản chứng đã bị suite tự bắt; đây là
phép thử sức phân biệt của từng assertion, khác phép kiểm a137 bắt chốt a135.

## Lớp `vo-can-doi-thanh-tin-hieu-chot`

| ID | Đường vào | Phép đo dự kiến |
|---|---|---|
| B1 | Nạp G ngoài try của a138 | KeyError lúc import phải HONG:a138/4; đối chứng A17 phải DO/3 |
| B2 | Đọc nguồn ngoài try của bộ đọc | OSError, ValueError, TypeError, UnicodeDecodeError phải HONG:a135/4 |
| B3 | Parse/duyệt AST ngoài try | SyntaxError, TypeError, ValueError, AttributeError phải HONG:a135/4 |
| B4 | try chỉ bao đánh giá literal | ValueError/TypeError từ literal bị cấm là DO/3; OSError/SyntaxError/KeyError/IndexError vô can phải HONG/4; gỡ handler cho literal sai phải HONG/4 |
| B5 | a137 đọc/compile/exec/đồ giả đọc | Tiêm lỗi setup ở mỗi đường, phải HONG:a137/4; không có except riêng |
| B6 | a138 dựng/ghi fixture, provenance, kiem_tep, ky | Tiêm lỗi trực tiếp mỗi đường, phải HONG:a138/4; không có except riêng |

Chỉ có hai vùng try/except trong bốn hàm được giao. Không xếp KeyError trong
kiem_v4 trên fixture hợp lệ là lỗi import. Không coi rc3 của ca kiểm chứng khi
ca con trả HONG là chính ca con chết đúng lý do; log giữ cả tín hiệu con.

Giới hạn: kiểm kê bằng đọc toàn thân các hàm kể trên và AST của các assertion,
không chứng minh mọi đột biến Python có thể nghĩ ra. Mục bị bỏ sót do reviewer
tìm thấy vẫn là finding. Chưa có kết quả nào trong bảng này được ghi là pass.

## Kết quả sau vá — số đo Executor

115/115 kết quả khớp hợp đồng của phép đo cuối; phân bố rc: {0: 32, 3: 57, 4: 26}. Bản tổng hợp giữ 115 ID riêng; raw attempt1 và bốn lần chạy sửa kỳ vọng vẫn được giữ.

F1.4: A10-F1.4 → DO:a137:Q7-trung-bo: rc=0. F1.5: A19 → DO:a137:Q3-ham-la: rc=0. Đây là gỡ đúng chốt, không lỗi setup. Q1–Q7: 21/21, Q4 xanh, 20 biến thể âm DO:a135/3.

A20 không gọi 0 là chốt đã bị giết. Với nguồn hằng hợp lệ, điều kiện tên chr và truy cập `.func.id` đã giới hạn Call/Name; args phải có đúng một Constant int trước chr; phần kiểm còn lại từ chối nguồn động. Các điều kiện cú pháp dư thừa được đo riêng bên dưới; gỡ toàn bộ bộ đọc A6 bị Q3 bắt. Gỡ nhánh chấp nhận Constant/Tuple làm Q4 sai, nên là chiều đỏ giả, không phải chốt độc lập bị bỏ. Gỡ bảo vệ BinOp phát AttributeError ở ca con (HONG/4), được ca kiểm chứng từ chối, không tính là chết đúng tính chất bộ đọc.

A12–A18 là phép thử assertion hai chiều: kích thích sai có chốt thì đỏ; gỡ assertion cho thấy nó mất sức phân biệt. Không tuyên bố chính a137/a138 có thêm một tầng meta-test tự bắt việc gỡ assertion cuối của nó. B5 doc-gia: HONG/4 nằm ở ca con a135; a137 DO/3 vì đối chứng Q4 không xanh. Đây là ranh giới chay_ca đã ghi ở verdict2 §6, không nuốt lỗi ở bộ đọc.

Các cặp A8, A9, A10 đã đo gỡ riêng và gỡ nhóm, không còn mục chỉ khai không đo. A21 cắt vòng lặp, kể cả bỏ vế goi, vẫn DO:a136.

Hint provenance: dùng hướng Q7/Q3-ham-la của reviewer2, tự dẫn xuất trên cây thật, thêm sửa chú thích và tự đo toàn bộ; chưa có verdict độc lập cho bytes rework2.

| ID phép đo | rc | Tín hiệu thực (rút gọn) |
|---|---:|---|
| `control/a135_bo_sinh_dung_mien_dac_ta` | 0 | (xanh, stdout rỗng) |
| `control/a136_a135_do_khi_bo_sinh_lech_mien` | 0 | (xanh, stdout rỗng) |
| `control/a137_danh_tinh_doi_so_neo_dac_ta` | 0 | (xanh, stdout rỗng) |
| `control/a138_v4_khoa_bo_sinh_va_phu_thuoc` | 0 | (xanh, stdout rỗng) |
| `A1-bo-AST` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0 |
| `A1-bo-AST-va-len` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0 |
| `A2-bo-neo` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=0 |
| `A3-bo-kiem-hang` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q3-gan-lai: rc=0 |
| `A7-bo-len-hang` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q6-lap-dac-ta: rc=0 |
| `A8-bo-cap-tap-goi-mong` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:BO_SINH_MONG bo 5 thanh ban sao bo 2: rc=0 |
| `A9-bo-cap-len-goi-mong` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:BO_SINH_MONG thua ban sao bo 1: rc=0 |
| `A4-bo-so-runtime` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q3-gan-lai: rc=0 |
| `A5-bo-so-phep-gan` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q3-hai-gan: rc=0 |
| `A6-cho-doc-dong` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q3-ham-la: rc=0 |
| `A11-so_phan_tu` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh chi sai o bo 0: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:bộ sinh('', ()) lệch đặc tả: ['cuoi_ngoai_bmp'] |
| `A11-category_vang` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh bo Mn: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:bộ sinh('—', ()) lệch đặc tả: ['so_phan_tu'] |
| `A11-lap_category` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh Mn thanh ban sao Mc: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:bộ sinh('—', ()) lệch đặc tả: ['category_vang'] |
| `A11-thuoc_cam` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh bo loc cam: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:bộ sinh('\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029 \t', ()) lệch đặc tả: ['so_phan_tu', 'category_vang'] |
| `A11-tu_0080` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh Lu thanh ASCII: rc=0 |
| `A11-cuoi_ngoai_bmp` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh chi sai o bo 0: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:bộ sinh('', ()) lệch đặc tả: ['so_phan_tu'] |
| `A12-neo-vang` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q: neo phải duy nhất |
| `A12-neo-lap` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q: neo phải duy nhất |
| `A13-doi-ca-khong-sua` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q: không lời gọi nào của bộ ('—', ()) được sửa |
| `A14-caller-khong-so` | 0 | (xanh, stdout rỗng) |
| `A14-lui-bo-loc-cu` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q: không lời gọi nào của bộ ('—', ()) được sửa |
| `A15-am-rc0` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=0 |
| `A15-am-rc4` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=4 HONG:vo_can |
| `A15-sai-ca` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=3 DO:ca_khac:miền đối số lệch đặc tả: |
| `A15-sai-menh-de` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:loi_khac |
| `A15-duong-rc3` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:x |
| `A15-duong-co-output` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=0 thua |
| `A16-v4-True` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:L8v4 v4=True: ['sai'] |
| `A16-v4-False` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:L8v4 v4=False: ['sai'] |
| `A17-A18/g:kiem_v4:385:42` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:L8v4 không được lỗi khoá trên đánh giá hợp lệ: ('bo_sinh~',) |
| `A17-A18/h2:BO_SINH_V4_PHU` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc '~them~': mong ('not_measured', ['v4_phu_thuoc_la']), được ('passed', []) |
| `A17-A18/k3:_kiem_tep:203:75` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc 'prefixc1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd': mong ('not_measured', ['v4_phu_thuoc_la']), được ('passed', []) |
| `A18-C_PHU-trang-thai` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc 'c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd': mong ('passed', []), được ('sai', []) |
| `A18-C_PHU-ly-do` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc 'c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd': mong ('passed', []), được ('passed', ['sai']) |
| `A18-"~them~"-trang-thai` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc '~them~': mong ('not_measured', ['v4_phu_thuoc_la']), được ('sai', ['v4_phu_thuoc_la']) |
| `A18-"~them~"-ly-do` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc '~them~': mong ('not_measured', ['v4_phu_thuoc_la']), được ('not_measured', ['sai']) |
| `A18-"prefix" + C_PHU-trang-thai` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc 'prefixc1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd': mong ('not_measured', ['v4_phu_thuoc_la']), được ('sai', ['v4_phu_thuoc_la']) |
| `A18-"prefix" + C_PHU-ly-do` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc 'prefixc1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd': mong ('not_measured', ['v4_phu_thuoc_la']), được ('not_measured', ['sai']) |
| `A18-C_PHU + "suffix"-trang-thai` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc 'c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfdsuffix': mong ('not_measured', ['v4_phu_thuoc_la']), được ('sai', ['v4_phu_thuoc_la']) |
| `A18-C_PHU + "suffix"-ly-do` | 3 | DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:phụ thuộc 'c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfdsuffix': mong ('not_measured', ['v4_phu_thuoc_la']), được ('not_measured', ['sai']) |
| `B1-import-KeyError` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'nap module' |
| `B2-doc-OSError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:OSError: doc loi |
| `B2-doc-ValueError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:ValueError: doc loi |
| `B2-doc-TypeError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:TypeError: doc loi |
| `B2-doc-UnicodeDecodeError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:UnicodeDecodeError: 'utf-8' codec can't decode byte 0x78 in position 0: doc loi |
| `B3-parse-SyntaxError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:SyntaxError: parse loi |
| `B3-parse-TypeError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:TypeError: parse loi |
| `B3-parse-ValueError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:ValueError: parse loi |
| `B4-literal-OSError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:OSError: literal vo can |
| `B4-literal-SyntaxError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:SyntaxError: literal vo can |
| `B4-literal-tu-choi-ValueError` | 3 | DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: đã kiểm [('', ()), ('', ('Cs',)), ('\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029 \t', ()), ('\r\n', ('Cs',)), ('—', ())], các ca dùng [('', ()), ('', ('Cs',)), ('\n\r\x0b\x0c\x |
| `B4-literal-tu-choi-TypeError` | 3 | DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: đã kiểm [('', ()), ('', ('Cs',)), ('\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029 \t', ()), ('\r\n', ('Cs',)), ('—', ())], các ca dùng [('', ()), ('', ('Cs',)), ('\n\r\x0b\x0c\x |
| `B5-doc` | 4 | HONG:a137_danh_tinh_doi_so_neo_dac_ta:OSError: setup loi |
| `B5-compile` | 4 | HONG:a137_danh_tinh_doi_so_neo_dac_ta:OSError: setup loi |
| `B6-fixture` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'fixture loi' |
| `B6-ghi-tep` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:OSError: ghi loi |
| `B6-ghi-prov` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:OSError: ghi prov loi |
| `B6-kiem-tep` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'kiem tep loi' |
| `A8-rieng-goi` | 0 | (xanh, stdout rỗng) |
| `A8-rieng-mong` | 0 | (xanh, stdout rỗng) |
| `A9-rieng-goi` | 0 | (xanh, stdout rỗng) |
| `A9-rieng-mong` | 0 | (xanh, stdout rỗng) |
| `A10-rieng-dac-ta` | 0 | (xanh, stdout rỗng) |
| `A10-rieng-mien` | 0 | (xanh, stdout rỗng) |
| `A10-F1.4-go-cap-dem-phan-biet` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q7-trung-bo: rc=0 |
| `A19-F1.5-go-ten-chr` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q3-ham-la: rc=0 |
| `A13-khong-sua-va-go-neo` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q: không lời gọi nào của bộ ('—', ()) được sửa |
| `A12-go-chot-neo-vang` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=0 |
| `A12-go-chot-neo-lap` | 4 | HONG:a137_danh_tinh_doi_so_neo_dac_ta:MemoryError: |
| `A13-go-chot-dem-khong-sua` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0 |
| `A13-go-chot-dem-va-neo-khong-sua` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0 |
| `A15-co-chot-duong-rc` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=3 |
| `A15-go-chot-duong-rc` | 0 | (xanh, stdout rỗng) |
| `A15-co-chot-duong-output` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=0 thua |
| `A15-go-chot-duong-output` | 0 | (xanh, stdout rỗng) |
| `A15-co-chot-am-rc` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=4 DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: |
| `A15-go-chot-am-rc` | 0 | (xanh, stdout rỗng) |
| `A15-co-chot-am-dau` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=3 DO:ca_khac:loi_khac |
| `A15-go-chot-am-dau` | 0 | (xanh, stdout rỗng) |
| `A16-go-chot-nhan-True` | 0 | (xanh, stdout rỗng) |
| `A16-go-chot-nhan-False` | 0 | (xanh, stdout rỗng) |
| `A17-go-handler-KeyError` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'bo_sinh~' |
| `A18-go-chot-C_PHU-trang-thai` | 0 | (xanh, stdout rỗng) |
| `A18-go-chot-C_PHU-ly-do` | 0 | (xanh, stdout rỗng) |
| `A18-go-chot-"~them~"-trang-thai` | 0 | (xanh, stdout rỗng) |
| `A18-go-chot-"~them~"-ly-do` | 0 | (xanh, stdout rỗng) |
| `A18-go-chot-"prefix" + C_PHU-trang-thai` | 0 | (xanh, stdout rỗng) |
| `A18-go-chot-"prefix" + C_PHU-ly-do` | 0 | (xanh, stdout rỗng) |
| `A18-go-chot-C_PHU + "suffix"-trang-thai` | 0 | (xanh, stdout rỗng) |
| `A18-go-chot-C_PHU + "suffix"-ly-do` | 0 | (xanh, stdout rỗng) |
| `A20-go-Constant` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: đã kiểm [('', ()), ('', ('Cs',)), ('\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029 \t', ()), ('\r\n', ('Cs',)), ('—', ())], các ca dù |
| `A20-go-Tuple` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: đã kiểm [('', ()), ('', ('Cs',)), ('\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029 \t', ()), ('\r\n', ('Cs',)), ('—', ())], các ca dù |
| `A20-go-BinOp` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=4 HONG:a135_bo_sinh_dung_mien_dac_ta:AttributeError: 'Call' object has no attribute 'op' |
| `A20-go-Add` | 0 | (xanh, stdout rỗng) |
| `A20-go-Call` | 0 | (xanh, stdout rỗng) |
| `A20-go-Name` | 0 | (xanh, stdout rỗng) |
| `A20-go-mot-doi-so` | 0 | (xanh, stdout rỗng) |
| `A20-go-keywords` | 0 | (xanh, stdout rỗng) |
| `A20-go-Constant-doi-so` | 0 | (xanh, stdout rỗng) |
| `A20-go-int` | 0 | (xanh, stdout rỗng) |
| `A21-cat-vong` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh chi sai o bo 0: rc=3 DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: đã kiểm [('', ('Cs',)), ('\n\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029 \t', ()), ('—', ())], các ca dùng [('' |
| `A21-cat-vong-va-go-ve-goi` | 3 | DO:a136_a135_do_khi_bo_sinh_lech_mien:bộ sinh chi sai o bo 0: rc=0 |
| `B3-duyet-AttributeError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:AttributeError: duyet loi |
| `B4-literal-KeyError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:KeyError: 'literal vo can' |
| `B4-literal-IndexError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:IndexError: literal vo can |
| `B4-go-handler-ValueError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:ValueError: literal khong hop le |
| `B4-go-handler-TypeError` | 4 | HONG:a135_bo_sinh_dung_mien_dac_ta:TypeError: literal khong hop le |
| `B5-exec` | 4 | HONG:a137_danh_tinh_doi_so_neo_dac_ta:OSError: exec loi |
| `B5-doc-gia` | 3 | DO:a137_danh_tinh_doi_so_neo_dac_ta:Q4: rc=4 HONG:a135_bo_sinh_dung_mien_dac_ta:OSError: doc gia loi |
| `B6-fixture-v4` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'fixture v4 loi' |
| `B6-ky` | 4 | HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'ky loi' |

## Phép gỡ assertion của giàn — ca đối nghịch bên ngoài

`python3 -B ../ra/rework2-meta-phan-chung.py`: 38/38 đạt. Mỗi ca gọi hàm thực trên bản sao qua `chay_ca`, dùng `bang` thật kiểm hợp đồng của tín hiệu con. Cùng kích thích sai: có assertion thì ca đo xanh, gỡ assertion thì ca đo DO/3. Không dựng DO từ log hoặc đổi mã thoát; stderr giữ nguyên rc/tín hiệu ca con. Các ca đo nằm ngoài kho để không tự sửa giàn đang bị đo.

| Đường | Ca đo ngoài | Có chốt | Gỡ chốt |
|---|---|---:|---|
| `A12-vang` | `rw2_0_A12` | 0 | `DO:rw2_0_A12:chốt đích mất sức phân biệt: rc=3 DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=0` |
| `A12-lap` | `rw2_1_A12` | 0 | `DO:rw2_1_A12:chốt đích mất sức phân biệt: rc=4 HONG:a137_danh_tinh_doi_so_neo_dac_ta:MemoryError:` |
| `A13` | `rw2_2_A13` | 0 | `DO:rw2_2_A13:chốt đích mất sức phân biệt: rc=3 DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0` |
| `A13-va-neo` | `rw2_3_A13` | 0 | `DO:rw2_3_A13:chốt đích mất sức phân biệt: rc=3 DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0` |
| `A15-duong-rc` | `rw2_4_A15` | 0 | `DO:rw2_4_A15:chốt đích mất sức phân biệt: rc=0` |
| `A15-duong-output` | `rw2_5_A15` | 0 | `DO:rw2_5_A15:chốt đích mất sức phân biệt: rc=0` |
| `A15-am-rc` | `rw2_6_A15` | 0 | `DO:rw2_6_A15:chốt đích mất sức phân biệt: rc=0` |
| `A15-am-dau` | `rw2_7_A15` | 0 | `DO:rw2_7_A15:chốt đích mất sức phân biệt: rc=0` |
| `A16-True` | `rw2_8_A16` | 0 | `DO:rw2_8_A16:chốt đích mất sức phân biệt: rc=0` |
| `A16-False` | `rw2_9_A16` | 0 | `DO:rw2_9_A16:chốt đích mất sức phân biệt: rc=0` |
| `A17` | `rw2_10_A17` | 0 | `DO:rw2_10_A17:chốt đích mất sức phân biệt: rc=4 HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'bo_sinh~'` |
| `A18-C_PHU-trang-thai` | `rw2_11_A18` | 0 | `DO:rw2_11_A18:chốt đích mất sức phân biệt: rc=0` |
| `A18-C_PHU-ly-do` | `rw2_12_A18` | 0 | `DO:rw2_12_A18:chốt đích mất sức phân biệt: rc=0` |
| `A18-"~them~"-trang-thai` | `rw2_13_A18` | 0 | `DO:rw2_13_A18:chốt đích mất sức phân biệt: rc=0` |
| `A18-"~them~"-ly-do` | `rw2_14_A18` | 0 | `DO:rw2_14_A18:chốt đích mất sức phân biệt: rc=0` |
| `A18-"prefix" + C_PHU-trang-thai` | `rw2_15_A18` | 0 | `DO:rw2_15_A18:chốt đích mất sức phân biệt: rc=0` |
| `A18-"prefix" + C_PHU-ly-do` | `rw2_16_A18` | 0 | `DO:rw2_16_A18:chốt đích mất sức phân biệt: rc=0` |
| `A18-C_PHU + "suffix"-trang-thai` | `rw2_17_A18` | 0 | `DO:rw2_17_A18:chốt đích mất sức phân biệt: rc=0` |
| `A18-C_PHU + "suffix"-ly-do` | `rw2_18_A18` | 0 | `DO:rw2_18_A18:chốt đích mất sức phân biệt: rc=0` |

Kết hợp với 115 phép đo trước: 153 lượt thực thi đối nghịch/đối chứng, cộng 21 biến thể Q riêng. Các đường A12/A13/A15–A18 nay có ca gỡ-chốt đỏ riêng bên ngoài; A14 và các chốt đích a135 bị a137/a136 bắt trực tiếp. Không thay bằng chứng của cặp suy ra nhau bằng tuyên bố miễn đo.
