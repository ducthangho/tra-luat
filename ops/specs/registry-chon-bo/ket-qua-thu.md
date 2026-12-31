# Kết quả thử bản nháp của registry-chon-bo r3

Đặc tả: sha256 e65014fc49880ef48a4f34215bb8154c97784400b9bb025d95e22befde4a08b5. Bản thử: `ban-thu.patch` trên `master` d5ed5b2e5dc880415ba2ba3fc8f3b46cfb74574e. Máy cloud Linux, chưa đẩy lên kho.

- A1: 19 trên 19 ca đạt.
- A2: nền sạch và 12 đột biến đều đỏ đúng tập ca.
- A3: rc 0, `chay=0 bo_qua=29 so=29`, dòng cuối `TỔNG: ĐẠT`; reviewer chạy lại trên bản r3 cũng đạt.
- A4: chọn đúng một bộ (`chay=1 bo_qua=28`). CHƯA có dòng `TỔNG: ĐẠT`: lần đầu bị cắt ở 1.500 giây vì máy cloud quá tải, lần hai còn chạy. 17 ca nền của bộ DeepSeek đạt trên cây cô lập.
- A5: đạt bằng ba ca đã khai.
- A6: 29 trên 29 bộ đạt mọi ca nền trên cây cô lập. Chưa chạy vòng đột biến trên cây cô lập ở: don_rac (117 ca nền), ci_provenance (120), gate_output_doi_chieu (101), cloud_agent_creds (69), land_evidence_nguon (56), deepseek_ban_va (17) và ba bộ NHE còn lại.
- A8: canh_do_lien_tiep và danh_gia_gate trọn bộ đạt trên sổ đã vá; don_rac, ci_provenance, gate_output_doi_chieu, land_evidence_nguon đạt ca nền trên sổ đã vá. doc_receipt_thu_hoi, kiem_dong_wp_gate, kiem_dong_wp_mo_lai mới đạt trên sổ nền.
- A7, A11: chưa chạy (sau approve). A9, A10: sau land.
