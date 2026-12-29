# Phạm vi review đặc tả r2, run 0f79cfc5

Đơn vị “chỗ” là một điều khoản, hàm, bảng ca hoặc nhóm biểu hiện được liệt kê dưới đây, không phải số dòng. Nguồn ở checkout 5ed42096b72e1193cc0629f3b7f7e248f628f2b6; mã ứng viên là bản thử r2 áp trong thu/.

## don-dieu-quyen-don-toan-luot — 18 chỗ
1. Đặc tả §2, P và hai luật đặt chỗ (27–30).
2. Đặc tả §4, bảo đảm không làm lỗi nền nặng hơn (63–68).
3. Đặc tả §10, ngoại lệ áp dụng/sao lưu (129).
4. Bản thử: main/K1.
5. Bản thử: dung_guong/K2–K3.
6. Bản thử: lenh_may/K4.
7. Bản thử: chot_them/K5–K7.
8. Bản thử: xu_ly_git, nơi giữ rồi return.
9. Bản thử: xu_ly_nhanh_cuc_bo/K8, nơi giữ rồi continue.
10. Mã nền: lenh_nhanh, cập nhật tag và xoá ref.
11. Mã nền: lenh_pr/dong_pr, đóng PR.
12. Mã nền: lenh_may, dựng ứng viên và thứ tự các pha.
13. Mã nền: xu_ly_git, các chốt và điểm sao lưu/gỡ.
14. Mã nền: xu_ly_thuong, sao lưu/gỡ thư mục thường.
15. Mã nền: xu_ly_nhanh_cuc_bo, đọc và xoá từng ref.
16. Mã nền: xu_ly_sao_luu_cu.
17. Bản thử: r2162i và đột biến hoi_som.
18. T4: lam, chay và trạng thái chạy khô.

Cùng cơ chế: giữ một đối tượng làm thay đổi trạng thái mà các bước sau quan sát. Đã đo duplicate root, alias root, gitdir của clone sau nằm trong clone trước, và tên nhánh origin/master che remote-tracking. Chưa chứng minh mọi phụ thuộc filesystem/config có thể tồn tại.

## neo-nguon-ref-may-chu — 12 chỗ
Đặc tả bảng K1–K8; kiem_moi_truong; dung_kho; gitdir_cua; kiem_guong; dung_guong; TienDo._tag_commit; neo_may_chu; chot_them; lenh_may; xu_ly_nhanh_cuc_bo; main.

Đọc cấu hình chuyển hướng nguồn, shallow, replace/grafts, object storage theo giới hạn §4; không nâng phạm vi lên bảo đảm nguồn tuyệt đối. K8 riêng từng mục thực hiện đúng truy vấn được khai; tương tác giữa các mục thuộc C01.

## neo-hop-dong-doi-tuong — 9 chỗ
K6; K7; K8; neo_may_chu; TienDo._tag_commit; chot_them; r2162e; r2162f; m13c/m13d (một nhóm hồi quy refs/stash).

Đã đo thêm 3 namespace ref riêng × 3 kiểu tag/tree/blob trên worktree liên kết. Đối tượng ở gương, tag lồng và kiểu commit được các ca mới/hiện có kiểm. Tên ref và SHA không bị đánh đồng.

## oracle-dot-bien-dung-nguyen-nhan — 22 chỗ
Đặc tả §6; _cham_2162; _dung_2162; từng ca r2162a,b,c,d,e,f,g,h,i (9 chỗ); DOT_BIEN; TU_KIEM; T4.lam; T4.chay; T4.ca; T4 tổng kết; T4a.THU; chay_dot_bien; chay_ca; phan_hang.

Đã chạy 104 ca, 19 đột biến mới, 8 đối chứng mới; tự đo T4a và ca mở rộng K8. Không coi tổng xanh là bằng chứng P. Không chạy lại 246 đột biến cũ và 7 tự kiểm cũ.

## kho-khong-doc-duoc-va-bien-nhan — 7 chỗ
K2; K4; K5; dung_kho/gitdir_cua (một đơn vị nhận diện); git_ra/Dung (một đường lỗi); main/BienNhan (một đường kết xuất); r2162b/d/h (một nhóm ca).

Các chốt thêm có kết cục dừng/giữ đúng vị trí trên các ca đã đo; không phát hiện lỗi riêng ngoài C01/C02.

## tuong-thich-kho-hop-le — 9 chỗ
Kho thường; tên có dấu; gitdir tách rời; worktree liên kết; .git symlink; clone nông; lịch PowerShell; workflow lịch; hệ quả chủ ý và chưa đo được của đặc tả (một hợp đồng).

Sáu dạng kho được đo Linux. Lịch PowerShell/workflow chỉ đọc nguồn. Chưa chạy Windows, mạng/subst hoặc xác thực thật.

## pham-vi-tham-quyen-ke-thua — 8 chỗ
Đặc tả §1; §3; §5; §7; §8; §9; classifier _tinh_lop_tu_write_set; hồ sơ tiền nhiệm 4d3a588c2905f9212690aac2698235aec6c303bd và verdict dac_ta-1 (một chuỗi kế thừa).

Đối chiếu ADR-0053, 0060, 0067, 0068, 0069, 0070, 0072, protocol và L1–L7 của soan-spec. Không fetch/xác minh authority GitHub trong lượt offline này; chỉ thị review do người dùng giao. Không sử dụng lease thi công hay cấp quyền ghi sản phẩm.
