# Bảng nghĩa vụ — bàn giao dừng

Mọi kết quả dưới đây chỉ trên working tree có băm trong handoff; không phải candidate commit hoặc review. Bảng lấy nghĩa vụ từ đặc tả r2 §2–§5 và prompt.snapshot; không giới hạn quyền tìm finding ngoài bảng của reviewer.

| Nghĩa vụ | Mệnh đề / ca | Phản chứng | Kết quả |
|---|---|---|---|
| Xác nhận từng ký tự base | BO_SINH_MONG tại base | repr và codepoints | Đã lưu doi-so-base-repr.txt |
| Ba nguồn bằng hằng độc lập, đúng năm bộ | kiem_bo_sinh, _hang_doi_so_doc_lap, a135 | a137 Q1 từng bộ 1–5 | a137 rc 0; nội bộ đòi rc 3 và DO:a135 đúng chốt |
| Không thiếu/thừa danh tính | a135 | a137 Q2 bỏ bộ 4 ở mọi caller; thêm bộ 6 ở cả hai nơi | a137 rc 0 |
| Hằng không dựng từ nguồn đang kiểm | _hang_doi_so_doc_lap | a137 Q3 từ MONG, AST, lời gọi | a137 rc 0 |
| Bản nguyên vẹn cùng đường xanh | a135 | a137 Q4 | a137 rc 0 |
| Giữ phản chứng miền bộ sinh hiện có | a136 | Bộ sinh giả, bỏ/lặp/thay BO_SINH_MONG | a136 rc 0 |
| VO_CAN phải chết đúng chốt | a138 | g:kiem_v4:385:42 | Control rc 0; mutant rc 3 + DO đúng ca; chưa đo scanner trên candidate |
| Phụ thuộc v4 đúng toàn bộ băm | a138 | h2:BO_SINH_V4_PHU; k3:_kiem_tep:203:75 | Control rc 0; hai mutant rc 3 + DO đúng ca |
| Phân hạng đủ 30 ID và không tụt 1032 GIET | Luật 9 đầy đủ | So toàn bộ ID base/head | not_run: chưa có commit candidate |
| Bộ test A, B, cổng nguồn, selftest | Nghiệm thu 1–4 | Marker hợp đồng | not_run |
| Ruff delta base = 0 | Nghiệm thu 5 | So base/head | Lint working tree rc 0, All checks passed; delta not_run |
| Một tệp, ≤300 dòng thêm, diff sạch | git diff | Numstat/check | Working tree +122 −3, diff --check rc 0; chưa commit |
| Ba cặp thời gian xen kẽ | Nghiệm thu 8 của prompt | Base/head cùng môi trường | not_run |
| Commit và bundle | Git metadata | git add, git commit | failed rc 128: Read-only file system; bundle not_run |
