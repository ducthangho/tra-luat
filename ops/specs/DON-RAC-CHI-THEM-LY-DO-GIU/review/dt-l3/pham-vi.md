# Phạm vi review 84fc538a

HEAD 355ad9af759bc0a6d122da1393f33f06e11e202e; đặc tả r3; đo 2026-12-29T18:13:22Z.
Đơn vị đếm: mỗi dòng đánh số là một vị trí hợp đồng, hàm/đường quyết định hoặc nhóm ca cùng cơ chế; không phải số dòng mã.

## don-dieu-quyen-don-toan-luot — 16 chỗ

1. Đặc tả §2 P và ba điều (27–33), phạm vi §4 (66–72), giới hạn §10 (131–133).
2. Bản thử: main/K1; mã nền main:896 và phan_tich:842.
3. Bản thử: dung_guong/K2–K3; nền dung_guong:136, TienDo.__init__:163.
4. Bản thử: lenh_may/K4; nền lenh_may:649, dựng ung:663 và vòng xử lý:675.
5. Bản thử: chot_them/K5–K7, lời gọi ở xu_ly_git; nền xu_ly_git:698, chốt cuối:733, try:738.
6. Bản thử: xu_ly_nhanh_cuc_bo/K8; nền:796, origin:806, CAS:812, prune:815.
7. Nền xu_ly_thuong:753, đường bắt Dung:767, sao lưu/xoá:786.
8. Nền neo_may_chu:541; tag^{commit} gây dừng:556.
9. Nền con_moi:525, cả hai cửa gọi:726 và 777; đồng hồ tiến trong cùng lượt.
10. Nền xu_ly_sao_luu_cu:818, now:822, biên 90 ngày:828.
11. Nền TienDo.con_giu:228 và xet_xoa:348, hai điểm phân loại lease:231 và 371; lease_publish._phan_loai_lease:900.
12. Nền BienNhan:113, timestamp:116; lenh_nhanh:387 và D6.tuoi:401 dùng mốc biên nhận đã chụp.
13. Nền thu_muc_sao_luu:587; tên có giờ/ngẫu nhiên, ảnh hưởng biên nhận, không dùng làm phản chứng riêng.
14. Test r2162i/r2162g/r2162e và đột biến hoi_som/giu_roi_di_tiep; đối chiếu dt-l1/dt-l2.
15. Phản chứng gốc lặp, alias, gitdir phụ thuộc, nhánh origin/master che tracking; dựng kho thật, áp dụng, phục hồi ảnh chụp.
16. Phản chứng 24 giờ clone/thuong, 90 ngày sao lưu, hạn lease; đối chứng xa biên và ghim giờ; đồng hồ tiến theo thời gian chạy thật.

## neo-nguon-ref-may-chu — 12 chỗ

1. Đặc tả K1; kiem_moi_truong; local-env-vars + namespace và ngoại lệ cấu hình.
2. Đặc tả K2; dung_kho; rev-parse absolute-git-dir và samefile trước fetch.
3. Đặc tả K3; kiem_guong; namespace heads/tags có dấu / cuối.
4. K3: HEAD symbolic và info/grafts; từ chối replace, ref dư, HEAD rời.
5. K4: gitdir_cua, lenh_may; .git hỏng trong kho cha.
6. K5: gitdir_cua + dung_kho + show-toplevel; cả gitdir và gốc cây.
7. K8: nguồn origin cục bộ và refs/heads/<mặc định> của gương; lỗi rev-list dừng.
8. Nền dung_guong fetch/ls-remote/so ref; không sửa lời gọi cũ.
9. Nền _tag_commit và neo_may_chu --all; giới hạn cấu hình/shallow khai §4.
10. Ca r2162a/b/c/d/g/h và các mutant chốt nguồn.
11. Workflow lịch: ngoại lệ GIT_CONFIG_COUNT; wrapper Windows truyền gốc kho (đọc mã, chưa chạy Windows).
12. Hợp đồng ADR-0070 D4/D5/D8/D9; phạm vi đóng K1–K8 không được đọc thành đóng mọi đường sai nguồn.

## neo-hop-dong-doi-tuong — 9 chỗ

1. Đặc tả K6: đối tượng noncommit phải có ref máy chủ trỏ thẳng.
2. Đặc tả K7: ref riêng worktree, commit có thể nằm trong lịch sử.
3. chot_them: may_chu lấy objectname, không bóc tag.
4. chot_them: objecttype/objectname; điều kiện direct/commit và rev-list --branches --tags.
5. chot_them: ba namespace riêng; không lấy nhầm toàn bộ ref dùng chung.
6. neo_may_chu: clone/linked worktree khác nhau; commit và tag/tree/blob.
7. _tag_commit: tag nhẹ, tag có chú thích, tag lồng, tree/blob.
8. r2162e: local annotated/nested tags và tag máy chủ đối chứng; mutant khong_xet_kieu.
9. r2162f và ma trận 3 namespace × commit/tree/blob; mutants bo_ref_rieng/bo_hoi_lich_su.

## oracle-dot-bien-dung-nguyen-nhan — 21 chỗ

1. Đặc tả §6 T1/T2 số ca và đột biến, hợp đồng TinHieuChotCa.
2. Đặc tả §6 T3 diff +60/-0 và control flow.
3. Đặc tả §6 T4/T4a; ảnh chụp, lời gọi áp dụng, lỗi không đo được.
4. Đặc tả §6 T5/T6/T7; Windows chưa đo không phải pass.
5. _cham_2162: rc/chữ đúng, lỗi vô can RuntimeError; _dung_2162 đối chứng.
6. r2162a: biến cấm/biến cấu hình hợp lệ và 3 mutant.
7. r2162b: 3 dạng gương sai và ref kho kia; mutant.
8. r2162c: 5 dạng gương lạ và 5 mutant.
9. r2162d: 4 dạng nhầm kho, khô/áp dụng, c2 còn và 4 mutant.
10. r2162e: annotated/nested và c2 còn; 2 mutant.
11. r2162f: ba private namespace và c2 còn; 2 mutant.
12. r2162g: nhánh origin sai/che và đối chứng; 2 mutant.
13. r2162h: kho chính hỏng và nhánh kho cha còn; mutant.
14. r2162i: tag tree/gitfile/bare và đối chứng dọn hết; mutant hoi_som.
15. TU_KIEM 8 lỗi vô can mới; chay_dot_bien/phan_hang và baseline phải xanh.
16. T4 trang_thai: đường dẫn, ref, PR/Issue; các trường chủ ý không đo.
17. T4 dung_lai/lam: khôi phục fixture trước mỗi bản; giữ ap và lời gọi.
18. T4 chay: so bằng nhau/dừng sớm/vi phạm; T4 ca: bắt lỗi setup.
19. T4 tổng: không gọi/không có xoá => rc4; coverage per-case.
20. T4a: 9 tình huống của chính thước; đo rc từng tình huống.
21. Đối chiếu C02: 104 ca đầy đủ, T4a; thêm ca clock_boundary => rc3, khong_do_duoc=[].

## kho-khong-doc-duoc-va-bien-nhan — 7 chỗ

1. Đặc tả K2/K3 rc3 và K1 rc2; lỗi truy vấn git.
2. Đặc tả K4/K5 rc3; lối main bắt Dung.
3. Đặc tả §2 hệ quả: dừng giữa lượt không có biên nhận.
4. dung_kho/gitdir_cua: None, path lỗi và samefile lỗi.
5. chot_them đặt sau status ngoài try OSError; không bị giữ rồi đi tiếp.
6. Bản thử K8 nằm ngoài catch cục bộ; lỗi rev-list dừng.
7. Ca r2162b/d/h/i; lỗi tag tree/gitfile/bare; T4 ghi state dù không có biên nhận.

## tuong-thich-kho-hop-le — 9 chỗ

1. Clone thường: so áp dụng nền/r3.
2. Tên có dấu/khoảng trắng: so áp dụng nền/r3.
3. Gitdir tách rời: so áp dụng nền/r3.
4. Worktree liên kết: so áp dụng nền/r3.
5. .git symlink: so áp dụng nền/r3.
6. Clone nông: so áp dụng nền/r3.
7. Tag máy chủ có chú thích và cấu hình môi trường hợp lệ trong r2162a/e.
8. Workflow lịch và Task Windows: đọc mã; T5/T6, mạng/subst chưa đo.
9. Hệ quả chủ ý §2 và ngoài phạm vi §4/§10; không gọi giới hạn đã khai là finding mới.

## pham-vi-tham-quyen-ke-thua — 8 chỗ

1. HEAD/tree/revision3/hash khớp prompt; checkout detached sạch.
2. Blob nền ops/don_rac.py và test khớp dca610b4 đã khai.
3. Write set đúng 2 tệp; classifier sensitive; +281/-1, sản phẩm +60/-0.
4. ADR-0053 và L1/L2/L5; kích thước trong cả ngưỡng cũ.
5. ADR-0060 M3: bước1 không khớp, bước2 đặc tả required; không xét miễn docs.
6. §8 E4 có/E5 không phù hợp ADR-0067, D9 không miễn mọi thao tác.
7. §9 số đếm kế thừa đúng Q3/Q4; giữ slug cũ, đối chiếu dt-l2.
8. Q5 schema và kiem-verdict --truoc; C01 lần3 cần sổ mới, C02 đóng; nếu cần revision4 phải theo Q3.
