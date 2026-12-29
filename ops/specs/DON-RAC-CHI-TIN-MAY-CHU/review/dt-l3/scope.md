# Phạm vi review r3 — run 2ffac31b

Nguồn chỉ đọc: 3cbedd5030032b84db1c73aa0d8b47e8c9d67045; tree 5864eeb3bbfc50b425bd082bd7f80aa21214145f.
Spec sha256 0d8a983a544a2895d0fad72d5bb6951385104b3445bc5c7e232f814365b59560.
Provider codex; model_family openai; execution_surface codex_service; transport machine. Runtime serving model/effort: KHONG_DO_DUOC độc lập. Sandbox workspace-write; repo nguồn được đối xử read-only. Review đặc tả, không có generation/lease ghi mã; authority là prompt.snapshot do người dùng giao. Một git clone --shared ở candidate. Không gh thật/API ngoài mạng; gh trong phép đo là fixture.

Một đơn vị = một mục hợp đồng, hàm hoặc nhóm ca liệt kê dưới đây; các lớp được phép giao nhau. Danh sách bao gồm đọc tĩnh và đo có giới hạn, không phải khẳng định đã chạy mọi cấu hình Git.

## neo-nguon-ref-may-chu: 30 đơn vị

1. Spec H1 + bảng năm lối gọi
2. Spec H2
3. Spec H4
4. Spec §4 cấu hình được tin
5. git()
6. moi_truong_git()
7. main()
8. dung_guong()
9. TienDo.__init__
10. TienDo._ref
11. lease_publish.GOI_GIT
12. lease_publish._git
13. lease_publish._for_each_ref_cuc_bo
14. lease_publish._cac_ref_cuc_bo
15. lease_publish._quet_lease_toan_kho
16. TienDo.nam_tron
17. ngay_theo_sha
18. chung_minh_land
19. xet_xoa
20. lenh_nhanh: tag/CAS/readback
21. lenh_pr
22. xu_ly_nhanh_cuc_bo
23. sao_luu_git: git apply trực tiếp
24. m13n4
25. m13n5
26. m13n7
27. m13n8
28. m13n9
29. m13n10
30. transport_matrix + includeIf + namespace probes

## neo-hop-dong-doi-tuong: 12 đơn vị

1. Spec H3
2. neo_may_chu: clone refs/HEAD
3. neo_may_chu: private worktree refs
4. neo_may_chu: direct object set
5. neo_may_chu: type/ancestry
6. TienDo._tag_commit
7. m13c + m13d
8. m13n1
9. m13n2
10. m13n3
11. m13n6
12. T8 missing object

## oracle-dot-bien-dung-nguyen-nhan: 23 đơn vị

1. Spec §6 bảng ca
2. Spec §6 định nghĩa giết
3. T1
4. T2
5. T3
6. T4
7. T5
8. T5a
9. T7
10. T8
11. _qua_neo
12. _tag_neo
13. _hai_clone
14. _c1_phai_giu
15. DOT_BIEN
16. TU_KIEM
17. chay_dot_bien/phan_hang
18. m13n9 return status
19. m13n10 removed variant
20. do_t5.thu_muc_git/do_rieng
21. do_t5.cham
22. do_t5.main counts
23. do_t5_thu assertions

## kho-khong-doc-duoc-va-bien-nhan: 8 đơn vị

1. Spec H5
2. xu_ly_git HEAD failure
3. lenh_may candidates
4. BienNhan.them
5. BienNhan.co_loi
6. main serialization
7. packet_loop._d5_don_rac
8. ADR-0070 D2/D10

## tuong-thich-kho-hop-le: 11 đơn vị

1. Spec Không đổi + Hệ quả chủ ý
2. gitfile/separate gitdir
3. worktree list
4. worktree remove
5. worktree prune
6. status/index
7. diff/archive
8. apply/readback
9. T8 13 layouts
10. GIT_CONFIG_* preservation
11. includeIf config selection

## pham-vi-tham-quyen-ke-thua: 10 đơn vị

1. Nguồn cấp việc/r3/băm
2. Review Class + classifier
3. Windows M3 thứ tự
4. Write set + numstat
5. Các dòng khai trần
6. Spec §7
7. Spec §8 E4/E5
8. Spec §9 + verdict r1/r2
9. ADR-0069 Q3/Q4
10. Spec §10 giới hạn

## Bằng chứng

Các script repro_*.py là phản chứng/đối chứng trong scratch, chưa chạy trên cây thi công; không phải patch sản phẩm được phê duyệt.
cases.jsonl: 105 ca nguyên bản; focused.jsonl: 21 đột biến m13n +25 tự kiểm; t5a.log: 7 ca thước công bố; t5-extended.jsonl: worktree mất .git; includeif.jsonl: 12 tổ hợp và cả lỗi đọc cấu hình lẫn xoá nhầm; transport.jsonl: 6 tổ hợp cũ; namespace.jsonl: 12 tổ hợp namespace; harness.jsonl: bỏ biến thể symlink và rc bị bỏ; h5-packet.jsonl: producer + consumer D5; t7.log/t8.log: ma trận tương thích.

## Giới hạn

Windows T4/T5, CI và xác thực thật không chạy; các phép đo Git đều Linux Git 2.43.0, Python 3.13.18. Không đọc secrets hay nội dung .codex. Snapshot đầu/cuối băm bytecode ignored đã biết, không băm nội dung .codex bị cấm và không chứng minh chưa từng có ghi rồi hoàn nguyên giữa hai mốc. Các phép dò stdout trước khi thành script có hai lỗi setup (trùng keyword GIT_CONFIG_GLOBAL, dấu cách thừa trong config); đã sửa ở scratch và chỉ kết quả tái lập trong repro_includeif.py mới được dùng.
