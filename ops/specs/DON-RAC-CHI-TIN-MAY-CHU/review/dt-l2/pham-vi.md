# Phạm vi review 253be2c1 — DON-RAC-CHI-TIN-MAY-CHU r2

Nguồn read-only: HEAD 151401a4db754afe833ecc6937aed7dbc2ed6dda; tree 77ff068c50ea281c17bfb177e20fbed02cbe4543.
Đặc tả: sha256 3516545b958a65fa6288ef49cab2a3118f96ea9e96a50e0a881e71e663864e59.
Chỉ review đặc tả, không thi công. Generation/lease writer không được giao trong phiên này. Bản thử được áp vào đúng một git clone --shared dưới nhap/review-253be2c1.
Reviewer: codex / openai / codex_service / machine; run 253be2c1; Linux, Python 3.13.18, Git 2.43.0. Model phục vụ và effort: KHONG_DO_DUOC độc lập.
Sandbox workspace-write; checkout nguồn được đối xử read-only, không phải tuyên bố sandbox chặn mọi write. Không gh thật/API mạng. Các thử nghiệm dùng Git thật và gh giả của harness. Các tiến trình đo được cấp môi trường trống rồi thêm biến thử, PYTHONDONTWRITEBYTECODE=1, TMPDIR ở nhap. Không đọc môi trường/secret của phiên chủ.

Đơn vị đếm: một mục hợp đồng, một hàm, hoặc một nhóm ca được liệt kê dưới đây. Đây là phạm vi kiểm tĩnh và phép đo cụ thể, không phải tuyên bố phủ mọi trạng thái Git. Các lớp giao nhau. git-call-inventory.json ghi từng vị trí AST gọi git/git_ra/chay (45 nền, 47 thử, gồm cả chay trong gh); các adapter lease đọc riêng.

## neo-nguon-ref-may-chu — 27 đơn vị

1. Spec H1 và bảng lối gọi
2. Spec H2
3. Spec H4
4. git()
5. moi_truong_git()
6. dung_guong()
7. TienDo.__init__()
8. lease_publish.GOI_GIT()
9. lease_publish._git()
10. lease_publish._for_each_ref_cuc_bo()
11. lease_publish._cac_ref_cuc_bo()
12. lease_publish._quet_lease_toan_kho()
13. TienDo.nam_tron()
14. ngay_theo_sha()
15. chung_minh_land()
16. xet_xoa()
17. lenh_nhanh(): tag, push CAS, ls-remote readback
18. lenh_pr()
19. xu_ly_nhanh_cuc_bo()
20. sao_luu_git(): apply trực tiếp
21. m13n4
22. m13n5
23. m13n7
24. m13n8
25. m13n9
26. m13n10
27. T7 và phản chứng transport_matrix

C01 đóng riêng biểu hiện lease: lease-check.jsonl (4 bố trí + Chan + exception) và mutant lease_tu_tim_kho.
C04 mới trong cùng lớp: nguồn/đích transport khác do url.*.insteadOf/pushInsteadOf qua includeIf. Phản chứng transport-matrix.jsonl gồm 12 tổ hợp nền/r2/probe/bỏ probe, có clone sạch đối chứng. Đây là nợ nền chưa khai §4, không tự nhận là hồi quy mới. Probe từ chối mọi rewrite chỉ là đối chứng chặn side effect, không phải bản vá production hay chứng minh tương thích xác thực.

## neo-hop-dong-doi-tuong — 10 đơn vị

1. Spec H3
2. neo_may_chu()
3. TienDo._tag_commit()
4. m13c
5. m13d
6. m13n1
7. m13n2
8. m13n3
9. m13n6
10. T8 object thiếu

Sạch trong phạm vi thử, với điều kiện nguồn đúng (C04).

## oracle-dot-bien-dung-nguyen-nhan — 17 đơn vị

1. Spec §6 bảng ca
2. Spec §6 định nghĩa giết
3. T1
4. T2
5. T3
6. T4
7. T5
8. T7
9. T8
10. _qua_neo()
11. _tag_neo()
12. _hai_clone()
13. _c1_phai_giu()
14. DOT_BIEN
15. TU_KIEM
16. chay_dot_bien()/phan_hang()
17. m13n10: lỗi dựng symlink

C02: tiền-chốt cũ đã đúng, nhưng dòng oracle HEAD mới đọc nhầm cha khi .git/HEAD hỏng. t5-r2.jsonl và mutant bỏ neo ở h5-packet.jsonl.
C03 đóng: hong_ghi_giu bị GIET đúng tại m13n5 (focused.jsonl).
C05: mô phỏng OSError khi tạo symlink làm m13n10 vẫn rc=0; thay handler bằng RuntimeError cho rc=4/TIN_DUNG_GIA; bỏ handler ấy lại xanh. Đây là lỗi bản thử P3 vì spec đã đòi ca ấy.

## kho-khong-doc-duoc-va-bien-nhan — 8 đơn vị

1. Spec H5
2. xu_ly_git()
3. lenh_may()
4. BienNhan.them()
5. BienNhan.co_loi()
6. main()
7. packet_loop._d5_don_rac()
8. ADR-0070 D2/D10

h5-packet.jsonl: kho không xác định chủ ghi khong_do_duoc/D8.neo và còn nguyên; clone thuộc packet vẫn dọn; consumer D5 chấp nhận mục ấy khi hai biên nhận/nhả lease hợp lệ. Không tự biến một biên nhận may thành biên nhận hoàn tất hai đợt: thử consumer dùng fixture Cong của bộ test.

## tuong-thich-kho-hop-le — 10 đơn vị

1. Spec H1 và Không đổi
2. git(): gitfile/separate gitdir
3. lenh_may(): worktree list
4. xu_ly_git(): worktree remove
5. xu_ly_nhanh_cuc_bo(): prune
6. xu_ly_git(): status
7. sao_luu_git(): diff/archive
8. sao_luu_git(): apply/readback
9. hop_le.py
10. GIT_CONFIG_* và includeIf probe

T8 13/13 và m14 backup đầy đủ trong 105 ca. Cấu hình xác thực thật chưa đo. includeif-probe.jsonl là probe sentinel, không đo đăng nhập: bare gitdir với pattern tận cùng / có thể được Git 2.43 chọn khác giữa discovery và --git-dir. Không dùng probe này để tuyên bố xác thực thật đã đạt.

## pham-vi-tham-quyen-ke-thua — 9 đơn vị

1. Các dòng khai trần
2. review_class và classifier
3. Windows theo ADR-0060 M3
4. write_set và numstat (2 tệp, +302/-15)
5. nguon_cap_viec
6. Spec §7
7. Spec §8 E4/E5
8. Spec §9 với tiền nhiệm và verdict lượt 1
9. Spec §10 giới hạn đo

Windows: bước 1 không phải lưu trữ; bước 2 khớp windows required ở đặc tả; dừng tại bước 2. Không miễn theo docs ở bước 3.
Hai lớp mở ở lượt 1 đều mang số đếm 3; lượt này cả hai xuất hiện lần 4. C01 đóng không đóng lớp vì C04 mới cùng slug. F/U=0/2; chưa có hai chuyển tiếp trong packet hiện tại để kết luận dừng cứng do hội tụ. Cần sổ xet_lai_cach_lam mới cho lượt này theo ADR-0069 Q4; reviewer không tự đăng sổ.

## Bằng chứng và giới hạn

- run_checks.py cases: rc=0, 105/105; từng ca lưu rc/stdout/stderr ở cases.jsonl.
- run_checks.py focused: rc=0, 21/21 đột biến mới bị GIET và 25/25 tự kiểm đúng hạng (18 mới, 7 cũ); focused.jsonl.
- quet_env_2.py: rc=0, giữ 48/48; chỉ đổi số worker 5 -> 2 so script nguồn. t7.log.
- hop_le.py: rc=0, 13/13; t8.log.
- lease_check.py: rc=0, 6/6 kỳ vọng; scan_exception của sản phẩm rc=1 là lỗi tiêm chủ ý và GIT_DIR đã bỏ.
- t5_r2.py: rc=0, 6 bố trí, hai phản chứng oracle; h5_packet.py rc=0 thêm một đối chứng bỏ neo và H5/consumer.
- transport_matrix.py: rc=0, 12/12 tái hiện/đối chứng; rc của script không có nghĩa sản phẩm đạt.
- symlink_oracle.py: rc=0 nghĩa là tái hiện được test xanh giả và đo lại handler lỗi setup.
- gates.py: rc=0; diff-check, bare Ruff F no-cache, doctrine-scan, adr-song đều rc=0; classifier sensitive. Ruff pin/probe chưa chạy.

Hai lượt dựng transport_matrix ban đầu rc=1: một lỗi harness trùng keyword GIT_CONFIG_GLOBAL; một giả định includeIf có dấu / cuối chọn giống nhau khi Git tự tìm và ghim gitdir. Sửa harness và mẫu synthetic thành gitdir:<path>** rồi đo lại; các log lần chưa hoàn tất được giữ, không tính là pass. includeif_probe.py ghi riêng sai khác mẫu dấu /.

Không chạy trọn 267 đột biến (đã chạy 21), không đo lại T3 kho thật, Windows T4/T5, CI, xác thực/proxy thật, byte commit-graph hỏng, hay race máy chủ. Không có skipped trong tập ca native Linux đã chạy; C05 là phép mô phỏng một biến thể bị bỏ qua âm thầm.
Ảnh chụp đầu/cuối chỉ so HEAD/tree, diff/index-diff, trạng thái tracked/untracked/ignored; không hash nội dung ignored hay chứng minh mọi thao tác giữa hai mốc. Kho nguồn không có delta quan sát được ở các trường ấy.
