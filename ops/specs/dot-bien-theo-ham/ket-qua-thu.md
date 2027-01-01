# Kết quả thử bản vá r3 (máy cloud Linux, Python 3.13; nền d1e2a19)

| Tiêu chí | Kết quả |
|---|---|
| Áp vào nền | bản vá là `git diff d1e2a19 HEAD` của cây thử; `git diff --check` sạch; numstat khớp mục 3 của đặc tả |
| A1 | `CA: 11/11`, `DOT BIEN: 58/58`, `TONG: DAT` |
| A2 | mọi ca `ca_chon_bo` đạt; nền sạch và 29 trên 29 đột biến `dot_bien_chon_bo` đỏ đúng tập ca; `loi_phu_thuoc()` rỗng |
| A3 | r3, qua `--chay`, PR thêm một câu vào `_kiem_doi_so_exec` và một chú thích cạnh neo tự kiểm: Antigravity 23/23 ca, 1/1 đột biến, bỏ qua 94; `gate_output_doi_chieu_test` 85/85, 0/0, bỏ qua 247; `land_evidence_nguon_test` 0/0, bỏ qua 145, đỏ đúng ý vì mục tự kiểm hỏng neo |
| A4 | r3: Antigravity 23/23 ca, 95/95 đột biến; `land_evidence_nguon_test` 44/44, 145/145, tự kiểm 2/2; `gate_output_doi_chieu_test` 85/85, 247/247, tự kiểm 2/2; `don_rac_test` 120/120 ca, 342/342 đột biến, tự kiểm 15/15 (chia ba mảnh, mỗi mảnh một bản sao) |
| A5 | r3: `PHẢN CHỨNG: 2380/2381 đỏ đúng`, chỉ `p651-M4-yaml-tho-goc` lọt vì máy không có `actionlint`, như trên nền |
| A6 | `doctrine-scan` sạch; `doc-claims-check` 394, bằng nền |

Lịch sử và mô phỏng: mục 6 của đặc tả. Sửa thật từng chỗ rồi xem `loc()` chọn gì trên r3: không sửa gì thì cả bốn bộ chọn 0; sửa `Ban`, `usage_json` hay `main` của bộ Antigravity thì 95 trên 95; `ragy_env_khoa` 8 trên 95; `_kiem_doi_so_exec` 1 trên 95; `main` của `don_rac.py` 6 trên 342 và 4 mục tự kiểm; thêm chú thích cạnh neo tự kiểm của `land_evidence_nguon.py`: 0 trên 145 và 1 trên 2 mục tự kiểm.

Đính chính theo review lượt 3 (F15): bảng lịch sử ở mục 6 thiếu merge d1e2a19. Tính cả nó: `gate_output_doi_chieu_test` 62 merge, 14.157 còn 3.893; `land_evidence_nguon_test` 46 merge, 6.670 còn 2.176; hai bộ kia không đổi. Mô phỏng bắt đầu khoảng 18:25 giờ UTC ngày 01-12, tính từ 0 giờ là 182 merge, 106 merge có bộ chạy, 40,8 còn 6,9 phút. Kết luận không đổi.
