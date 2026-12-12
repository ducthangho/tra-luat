# Bảng nghĩa vụ — bàn giao chưa hoàn tất

| Nghĩa vụ | Mệnh đề/ca | Phản chứng | Kết quả |
|---|---|---|---|
| Năm bộ chép từ đặc tả | BO_DOI_SO_DAC_TA; kiem_bo_sinh/a135 đòi cả ba nguồn bằng hằng độc lập | Q1: đổi đồng thời từng bộ 1..5 | 5/5 rc 3, DO:a135; phan-chung.json; repr/codepoints gốc: doi-so-base-repr.txt |
| Không thừa/thiếu | Các độ dài bằng 5 và tập danh tính bằng nhau | Q2 bỏ một bộ ở mọi caller; thêm bộ thứ sáu | 2/2 rc 3, DO:a135 |
| Không dựng hằng từ nguồn đang kiểm | _hang_doi_so_doc_lap chỉ nhận literal/tuple/cộng/chr(int) | Q3 từ MONG, AST, vòng gọi | 3/3 rc 3, DO:a135 |
| Đối chứng xanh | a137 cùng đường nạp/chạy a135 | Q4 nguyên vẹn | rc 0 |
| Giữ ca cũ/a136 và hợp đồng đầu ra | Full suite A | 247 mutant trong suite và 2 tự kiểm phân hạng | CA 84/84; DOT BIEN 247/247; TONG: DAT |
| ID VO_CAN phải GIET | a138 kiểm L8v4 hợp lệ, KeyError chuyển thành tín hiệu chốt riêng | g:kiem_v4:385:42 | Targeted control rc 0, mutant rc 3 DO:a138; luật 9 head not_run |
| Phụ thuộc v4 chính xác | a138 so nhãn và lý do v4_phu_thuoc_la | h2:BO_SINH_V4_PHU, k3:_kiem_tep:203:75 | Targeted control rc 0, mutant rc 3 DO:a138; luật 9 head not_run |
| 30 ID có kết luận cuối | Bảng 30 ID | Lập luận miền kiểu/caller; script biểu thức; probe sentinel/kiểu | Chưa hoàn tất: 27 lập luận dự thảo, 3 phản chứng riêng; không coi là nghiệm thu §2.2 |
| Không tụt hạng | So 1062 ID base/head | Mọi GIET nền còn GIET | not_run vì dừng tại gate selftest; chưa có bảng chuyển hạng head |
| Tương thích consumer B | Full suite B, cổng nguồn | 145 mutant và tự kiểm | 44/44, 145/145; TỔNG: ĐẠT, 0 vi phạm/0 không đo được |
| Selftest bắt buộc | scripts/tl.py --selftest trên working tree và base sạch | Đối chiếu danh sách ca đỏ | failed; xem selftest-delta.json, không coi delta 0 là pass |
| Lint và phạm vi | Ruff base/head; diff --check/numstat | Đối chiếu với base | Ruff rc 0 cả hai, delta 0; diff check rc 0; +122/-3 đúng một tệp |
| Ba cặp thời gian | Chạy base/head xen kẽ cùng máy | Sáu mẫu full suite | not_run; chỉ có mẫu A head 423.625s, không dùng thay ba cặp |
