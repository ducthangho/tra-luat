# Phạm vi review đặc tả r1 — run 1c89ae1b

Đếm “chỗ” theo từng mục hợp đồng, hàm hoặc nhóm ca ghi dưới đây; cùng một chỗ có thể thuộc nhiều lớp. Mã bản thử nằm trong cây riêng `cay/`; các con trỏ mã nền chỉ repository nguồn. Chỉ hai lớp có finding được đưa vào JSON theo ADR-0069 Q5.

## don-dieu-quyen-don-toan-luot — 15 chỗ
Bất biến: trên cùng đầu vào, tập thao tác phá huỷ của ứng viên phải là tập con của nền, kể cả khi nền dừng cả lượt.
1. Spec:21, lời khai chỉ thêm.
2. Spec:25, P.
3. Spec:35, K5.
4. Spec:36, K6.
5. Spec:37, K7.
6. Spec:40, thứ tự/chốt không đổi.
7. Spec:48, chuyển dừng cả lượt thành tiếp tục.
8. Spec:59, không làm nguy hơn.
9. Spec:93, T3.
10. Mã nền lenh_may:649 (vòng thư mục và các bước theo sau).
11. Mã nền xu_ly_git:698 (nhánh return và các lệnh có thể Dung).
12. Mã nền neo_may_chu:541 (cat-file, bóc tag và rev-list).
13. Mã nền xu_ly_nhanh_cuc_bo:796.
14. Mã nền xu_ly_sao_luu_cu:818.
15. Mã nền main:896 (dừng không xuất biên nhận).
C01 mở P2. Đã chạy bốn fixture; ba nguyên nhân dừng: tag trỏ tree, gitfile hỏng, core.bare; thêm dữ liệu chỉ có ở index của clone sau. K1–K4 dừng toàn cục; K8 chỉ thêm continue trong vòng nhánh. K5–K7 cần xét cả tác dụng bỏ qua các lỗi/chốt nền ở phần còn lại của lượt.

## neo-nguon-ref-may-chu — 12 chỗ
Bất biến: các kiểm nguồn trong danh sách đóng K1–K8 phải đọc đúng kho/nguồn mà chúng khai.
1–6. Từng hàng K1, K2, K3, K4, K5, K8 của spec:31–38.
7. Nhóm helper dung_kho/gitdir_cua (patch:9–20).
8. kiem_moi_truong (patch:23–30).
9. kiem_guong (patch:33–41).
10. dung_guong (nền:136; patch:47–56).
11. TienDo.__init__ và lời gọi quét lease (nền:163–180).
12. xu_ly_nhanh_cuc_bo (nền:796; patch:94–103).
Không finding mới về đổi nguồn trong phạm vi khai; không khẳng định đóng các ngoại lệ §4. Giữ nguyên slug kế thừa.

## neo-hop-dong-doi-tuong — 9 chỗ
Bất biến: đối tượng ngoài commit và ref riêng worktree được xét theo kiểu/định danh đối tượng, không nhầm tên namespace.
1–2. K6, K7.
3. _tag_commit (nền:191).
4. neo_may_chu nền:541.
5. neo_may_chu bản thử (patch:57–72).
6–7. m13c_neo_chi_cuc_bo, m13d_neo_stash.
8–9. r2162e_doi_tuong_khong_phai_commit, r2162f_ref_rieng_cua_worktree.
Không finding mới về đối tượng; lỗi đổi phạm vi dừng được ghi riêng ở C01. Giữ nguyên slug kế thừa.

## oracle-dot-bien-dung-nguyen-nhan — 18 chỗ
Bất biến: nghiệm thu không được tính bỏ đo/lỗi vô can thành chứng cứ đúng tính chất cần đo.
1. Spec:87 (định nghĩa giết).
2–8. Từng hàng T1 tới T7 (spec:91–97).
9. _cham_2162 (patch:130).
10. _dung_2162 (patch:141).
11. Nhóm tám ca r2162a–h.
12. Nhóm 18 đột biến r2162.
13. Nhóm tám TU_KIEM mới.
14. phan_hang (nền test:2334).
15. chay_dot_bien (nền test:2346).
16. do_ca.py.
17. do_dot_bien.py.
18. do_don_dieu.py (toàn bộ 54 dòng).
C02 mở P2: bỏ cặp nền dừng; nuốt lỗi dựng ca trước khi gọi; chỉ cần một cặp và một mục khác để rc=0. Đối chứng không gọi gì trả rc=4 đúng. Probe chặn hành động khi nền dừng trả rc=3; bỏ chốt trả rc=0.

## kho-khong-doc-duoc-va-bien-nhan — 7 chỗ
Bất biến: tình trạng không đo được phải được ghi đúng theo K4/K5 và không nhận nhầm chủ packet.
1–2. K4, K5.
3. Spec:47, ngoại lệ ghi thư mục chưa biết chủ packet.
4. Nhóm dung_kho/gitdir_cua.
5. lenh_may.
6. xu_ly_git.
7. Nhóm r2162d/r2162h.
Không finding riêng ngoài C01 về việc tiếp tục lượt.

## tuong-thich-kho-hop-le — 9 chỗ
Bất biến: trường hợp hợp lệ không thuộc hệ quả chủ ý vẫn chạy như nền.
1. Spec:44–48, hệ quả chủ ý.
2. ops/don_rac_lich_windows.ps1, đối số và môi trường (chỉ đọc).
3. .github/workflows/ops-don-rac-lich.yml, GIT_CONFIG_COUNT và đối số (chỉ đọc).
4–9. Sáu fixture Linux trong hop_le.py: thường; tên có dấu; git-dir tách rời; worktree liên kết; .git symlink; clone nông.
6/6 Linux khớp nền. Windows và samefile trên network/subst chưa đo; không gọi đó là pass.

## pham-vi-tham-quyen-ke-thua — 8 chỗ
Bất biến: phạm vi, thẩm quyền và bộ đếm lớp giữ đúng luật nguồn.
1. Spec §3 write_set và kích thước.
2. Spec §5 muc_tieu.
3. Spec §7 luat_dung, ADR-0069 Q3 thắng câu E2 cũ.
4. Spec §8 E4/E5, đối chiếu ADR-0067 và ADR-0070 D9.
5–7. Ba hàng kế thừa §9, đối chiếu hồ sơ #2146 tại 4d3a588c2905f9212690aac2698235aec6c303bd và chỉ dẫn đã giao.
8. Windows theo ADR-0060 M3: bước 1 không khớp; bước 2 khớp lời khai required; dừng, không áp bước 3.
Khai E4/E5 phù hợp. oracle-dot-bien-dung-nguyen-nhan: 2 mang sang + lượt này = 3; cần sổ xet_lai_cach_lam mới cho lượt này trước review kế tiếp. C01 là lớp luồng điều khiển mới, không đổi tên ba lớp kế thừa. Không công bố approval/lease/merge.
