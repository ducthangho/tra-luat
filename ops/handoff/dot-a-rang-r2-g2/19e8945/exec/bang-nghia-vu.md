# Bảng nghĩa vụ — dot-a-rang r2 g2, rework 2

Test sha256 `5eea54e393e6574447ed203f8aeffb5e5935f20b98b43ed89dfbd1793b7e80b8`; đo working tree chưa commit, HEAD nền `9277180ad04c98657c7a945e0f599ebb8e21d87f`.

| Nghĩa vụ | Mệnh đề/ca | Phản chứng | Kết quả / hiện vật |
|---|---|---|---|
| R4-01: năm bộ độc lập | BO_DOI_SO_DAC_TA, kiem_bo_sinh/a135 | Q1 từng bộ 1..5 đổi đồng thời | 5/5 rc3 DO:a135; rework2-Q.json |
| Không thừa/thiếu | tập và số phần tử | Q2 bỏ/thêm | 2/2 rc3 DO:a135 |
| Hằng độc lập | _hang_doi_so_doc_lap | Q3 MONG/AST/goi, globals ghi đè, hai literal, hàm lạ | 6/6 rc3 DO:a135 |
| Nguồn AST | a137 Q5 | chỉ lời gọi lệch từng bộ; A1 gỡ mắt xích AST | 5/5 rc3 DO:a135; gỡ chốt => DO:a137 |
| Độ dài hằng thô | a137 Q6 | lặp phần tử, tập không đổi; A7 gỡ độ dài | rc3 DO:a135; gỡ chốt => DO:a137 |
| F1.4: năm bộ phân biệt | a137 Q7 | A10 gỡ cả len(dac_ta)/len(mien), năm thô bốn phân biệt | DO:a137:Q7-trung-bo: rc=0; gỡ riêng từng vế rc0 vì suy ra nhau |
| F1.5: chỉ chr | a137 Q3-ham-la | A19 gỡ n.func.id == chr | DO:a137:Q3-ham-la: rc=0 |
| Q4 đối chứng xanh | a137 | cùng đường nạp/chạy | rc0; cả 21/21 biến thể đúng kỳ vọng |
| Chốt và giàn thử | rework2-lop.md lập trước sửa | A1–A21; mỗi đường có phép gỡ/kích thích, cặp dư thừa đo riêng và nhóm | rework2-phan-chung.txt, bảng ánh xạ kết quả trong rework2-lop.md; 19 cặp ca đo ngoài: có chốt xanh, gỡ chốt DO/3; không lẫn với 115 phép đo trực tiếp |
| Lỗi vô can | hai vùng except và các đường ngoài try | B1–B6, A17 | giữ rc4/HONG; KeyError đúng hợp đồng kiem_v4 là rc3/DO:a138 |
| Năm phép đóng lượt 1 | A1, A4, A5, A13, B1, B2/B3 | gỡ chốt và tiêm lỗi riêng | giữ đúng tín hiệu; log rework2 |
| Ba ID GIET | a138 | g:kiem_v4:385:42, h2:BO_SINH_V4_PHU, k3:_kiem_tep:203:75 | cả ba GIET đúng lý do, có DO:a138 |
| 30 ID có kết luận | bang-30-id.md | luật 9 mới; lập luận caller r2 không đổi | 3 GIET + 27 TUONG_DUONG + 0 chờ = 30 |
| Luật 9 | bộ quét ghim, cùng kho/base | toàn bộ 1062 ID | 1035 GIET + 27 SONG; 0 GIET tụt hạng; rework2-chuyen-hang.json |
| Bộ A/B và nguồn | các lệnh §nghiệm thu | bộ đầy đủ trên bytes cuối | rework2-nghiem-thu.txt; rc0, các marker dương |
| Selftest | điều phối ngoài sandbox | không chạy theo prompt.snapshot | not_run trên bytes mới; không lấy số đo cũ làm pass |
| Lint và phạm vi | ruff F, diff check/numstat | so 5fbf6db | rc0, +138/-4 đúng một tệp, dưới 300 |
| Thời gian | một cặp base/head cùng máy | clone dựng cùng lệnh; base rồi head | 456.120s / 449.139s; delta -6.981s |
