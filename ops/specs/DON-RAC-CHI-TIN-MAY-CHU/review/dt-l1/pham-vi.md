# Phạm vi review 0340943d

Đơn vị đếm là một mục hợp đồng, hàm hoặc nhóm ca được liệt kê dưới đây; các lớp có thể giao nhau. Đây là kiểm tĩnh kết hợp phép đo, không phải tuyên bố phủ mọi trạng thái Git.

Nguồn: kho tại 3105d29adecffe5e6e7c6125830b5acc7319f1cd; bản thử áp trong một clone shared riêng. git-call-inventory.json liệt kê đủ 44 vị trí gọi Git/chay ở mã nền và 45 ở bản thử (không tính lời gọi gh). Các đường lease_publish đọc ngoài hàm git được rà riêng.

## neo-nguon-ref-may-chu — 23 đơn vị

1. Spec H1
2. Spec H2
3. Spec H4
4. git
5. moi_truong_git
6. dung_guong
7. TienDo.__init__
8. lease_publish.GOI_GIT
9. lease_publish._quet_lease_toan_kho
10. TienDo.nam_tron
11. ngay_theo_sha
12. chung_minh_land
13. xet_xoa
14. lenh_nhanh
15. lenh_pr
16. xu_ly_nhanh_cuc_bo
17. sao_luu_git: git apply trực tiếp
18. m13n4
19. m13n5
20. m13n7
21. m13n8
22. m13n9
23. T7

## neo-hop-dong-doi-tuong — 10 đơn vị

1. Spec H3
2. neo_may_chu
3. TienDo._tag_commit
4. m13c
5. m13d
6. m13n1
7. m13n2
8. m13n3
9. m13n6
10. T8: object bị thiếu

## oracle-dot-bien-dung-nguyen-nhan — 16 đơn vị

1. Spec §6 bảng ca
2. Spec §6 định nghĩa giết
3. T1
4. T2
5. T3
6. T4
7. T5
8. T7
9. T8
10. _qua_neo
11. _tag_neo
12. _hai_clone
13. _c1_phai_giu
14. DOT_BIEN
15. TU_KIEM
16. chay_dot_bien

## kho-khong-doc-duoc-va-bien-nhan — 8 đơn vị

1. Spec H5
2. xu_ly_git
3. lenh_may
4. BienNhan.them
5. BienNhan.co_loi
6. main
7. packet_loop._d5_don_rac
8. ADR-0070 D2/D10

## tuong-thich-kho-hop-le — 9 đơn vị

1. Spec H1 và Không đổi
2. git: gitfile/separate-dir
3. lenh_may: worktree list
4. xu_ly_git: worktree remove
5. xu_ly_nhanh_cuc_bo: worktree prune
6. xu_ly_git: status
7. sao_luu_git: diff/archive
8. sao_luu_git: apply/readback
9. hop_le.py

## pham-vi-tham-quyen-ke-thua — 9 đơn vị

1. Dòng khai trần
2. review_class
3. windows
4. write_set và numstat
5. nguon_cap_viec
6. Spec §7
7. Spec §8
8. Spec §9 và hồ sơ tiền nhiệm
9. Spec §10

## Bằng chứng và giới hạn

C01: lease_identity.py (4 tổ hợp A/B), lease_matrix.py (12 tổ hợp, gồm probe từ chối sai identity). C02: t5_oracle.py (5 tổ hợp, gồm đột biến bỏ neo); h5_probe.py (đột biến trạng thái H5 sống sót). Probe là phép đo trong scratch, chưa chạy trên cây thật; không phải bản vá thi công.

Các ca tạo Git server bare cục bộ và gh giả của bộ test; không gọi gh thật hay API mạng. Môi trường tiến trình được cấp bằng env -i, PYTHONDONTWRITEBYTECODE=1, TMPDIR trong nhap. Tối đa ba worker đo cùng lúc. Một lần assertion của harness H5 dùng nhầm tên SONG thay vì SONG_SOT trả rc 1; đã sửa tên kỳ vọng và đo lại bằng h5_probe.py rc 0. Không tính lần đó là sản phẩm đạt.

Không chạy trọn 265 đột biến hoặc bảy TU_KIEM cũ, T3 kho thật, Windows T4/T5, CI, Ruff pin/probe, xác thực thật hoặc dữ liệu commit-graph hỏng. Phép kiểm T5 ở đây đo logic tiêu chí trên kho nhỏ Linux, không thay phép đo Windows. Snapshot đầu chưa ghi ignored; chỉ khẳng định tracked/untracked sạch và HEAD/tree/spec không đổi ở cuối.
