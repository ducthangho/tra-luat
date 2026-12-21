# #1813 · Kiểm tra bổ sung ba ID trên Windows

Chạy trên DESKTOP-T9R33P2 trong môi trường F, Python hệ thống 3.12.10. SHA d3b17797fe53044ea2363dec975d209c6c8a64bf, tree 51d37ee6e1f325dc69f266da47cfaf8495ef275f. Kiểm tra checkout sạch trước và sau, kiểm manifest r7e, khóa máy và ghi tài nguyên. Đọc lại khóa 0 byte.

Chọn theo [cặp đủ ID](../wp1813-g1-d3b1779/retry/) của B deda408b và T d3b1779. Không có ID mất. 373 ID của T đã qua và 111 ID cùng skip trên cả hai SHA được giữ nguyên. Chạy riêng trên T một lần cho mỗi ID đỏ hoặc thiếu số đo so với B. R1757 đã qua ở cả hai SHA trong cặp đủ ID. R926 cũng đã qua ở cả hai SHA trong cặp đó. [Lượt E2 bị gián đoạn](../wp1813-g1-m3-e2/) được giữ riêng.

| Ca | B đầy đủ | T đầy đủ | T chạy riêng | Giây |
|---|---|---|---|---:|
| r1122_kenh_loi_phai_thuoc_luot_ngoai | qua | đỏ | qua | 54,27 |
| r348_goi_chi_co_CLI_khong_duoc_bao_dong_gia | qua | skip venv/pip | qua | 26,01 |
| r347_dot_bien_bo_duong_lui_310_lam_ca_dich_DO | qua | skip venv/pip | qua | 17,13 |

Ba lượt --lap-ca ID --lan 1 đều rc=0, không skip. Đối chiếu lệnh, băm stdout, stderr, nhật ký và SHA bằng python -B verify.py từ thư mục này. Kết quả chỉ dùng chẩn đoán theo yêu cầu chạy chọn lọc. Không ghép thành nghiệm thu A5, không đổi kết quả M3, không tự miễn hay xác định nguyên nhân.
