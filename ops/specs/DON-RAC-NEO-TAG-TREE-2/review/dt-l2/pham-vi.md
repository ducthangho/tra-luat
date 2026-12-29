# Phạm vi review đặc tả r2 — run 2ede0fc0

Nguồn read-only: /tmp/claude-0/s/017973176297/scratchpad/rvc/kho, HEAD 0967ba7f4bf69c3d24e67b671295bd9b68dbadfa, tree b89a7554a2f5357884b50270cf7af56c6dc8dedd. Đặc tả SHA-256 612aec83c2c10370456936136fe34d598b0f04c5e63c90bed9a29c869db1245a. Đây là review đặc tả revision 2 theo prompt.snapshot; không phải lease thi công/generation Executor. Write set dự kiến: ops/don_rac.py, ops/don_rac_test.py. Reviewer không ghi vào kho nguồn.

Một “chỗ” dưới đây là một đoạn hợp đồng, hàm hoặc nhóm ca có chung vai trò. Khoảng dòng chỉ định phạm vi đọc, không tính mỗi dòng là một chỗ. Đường dẫn mã ứng viên dưới candidate/ là bản sao --shared áp ban-thu-r2.patch, chưa commit. Cả phép đo giữ và gỡ chỉ dùng kho giả nhỏ, Git thật và gh giả; không gọi API mạng.

## neo-hop-dong-doi-tuong — 9 chỗ
Bất biến: B1 xét OID trỏ thẳng, B2 giữ đối tượng không phải commit chưa neo, B3 xét commit tổ tiên; tên tag không thay đối tượng.
1. Spec:37 B1.
2. Spec:39 B2.
3. Spec:43 tên ref.
4. Spec:47 hệ quả chủ ý.
5. Spec:49 khác biệt B1.
6. Patch:25-40 vòng phân loại đối tượng.
7. candidate/ops/don_rac_test.py:1374 m13n1.
8. candidate/ops/don_rac_test.py:1382 m13n2.
9. candidate/ops/don_rac_test.py:1394 m13n3.
Kết quả: sạch khi Git đọc đúng kho; 4 namespace blob, tag chú thích xoá/dời, tag lồng đều giữ. Hồi quy chọn nhầm kho quy về C01, không tách finding trùng.

## neo-nguon-ref-may-chu — 12 chỗ
Bất biến: B1/B3 chỉ nhận bằng chứng đúng kho máy chủ, không mở thêm đường gỡ clone có dữ liệu riêng so với nền.
1. Spec:35 giữ cách gom như nền.
2. Spec:37 B1.
3. Spec:41 B3.
4. Spec:47 mở đường gỡ clone trước bị tag cây giữ.
5. Spec:60-66 ranh giới #2146.
6. Spec:82 ca nguồn bằng chứng.
7. Spec:120-127 lời khai lớp và giới hạn gương.
8. ops/don_rac.py:58-72 chay/git/git_ra.
9. ops/don_rac.py:136 dung_guong.
10. ops/don_rac.py:191 _tag_commit.
11. candidate/ops/don_rac.py:541 neo_may_chu; patch:19-38.
12. candidate/ops/don_rac_test.py:1406 m13n4 và đột biến nguồn gương.
Kết quả: C01 P2, VÁ HỜ. mirror_matrix.py: 10/10 cặp sạch; môi trường GIT_DIR và GIT_DIR+GIT_WORK_TREE còn tạo hồi quy mất dữ liệu. GIT_COMMON_DIR+GIT_WORK_TREE không tái hiện trong fixture đã đo. commit-graph hợp lệ, alternates, external graft file, namespace replace khác và core.useReplaceRefs được kiểm. Shallow giữ thừa ở cả hai bản, không phải hồi quy mới; không khẳng định B3 iff đúng trên mọi kho shallow. Không thử phá byte commit-graph/object store.

## oracle-dot-bien-dung-nguyen-nhan — 13 chỗ
Bất biến: chỉ kết cục gỡ/giữ D8.neo sai được chấm là giết; lỗi lượt chạy hoặc chốt khác không được chấm giết.
1-6. Spec:85,87,88,89,91,93.
7. _qua_neo.
8. _tag_neo.
9. Đối chứng trước xoá tag của m13n3.
10. Đối chứng trước gây bẩn và clone thứ hai của m13n4.
11. DOT_BIEN.
12. TU_KIEM.
13. phan_hang/chay_dot_bien/chay_ca (chuỗi chấm).
Kết quả: sạch; 12/12 đột biến neo GIET, 16/16 đối chứng TIN_DUNG_GIA; nền m13n2 rc4 không được tính là giết. Không yêu cầu phân biệt hai nguyên nhân có cùng biên nhận.

## neo-thu-thap-head-ref — 8 chỗ
Bất biến: phần thu thập và các đường ngoài neo không thay đổi; khai đúng giới hạn worktree và nhánh chính.
1-4. Spec:35,45,62,63.
5. Phần clone/worktree của neo_may_chu.
6. lenh_may.
7. xu_ly_git.
8. xu_ly_nhanh_cuc_bo.
Kết quả: sạch về delta ngoài C01; D8.worktree đứng trước neo; nhánh chính được xử lý riêng sau vòng clone. Ref riêng worktree và origin/master cục bộ sai là nợ nền theo phạm vi giao; không suy đã sửa chúng.

## tag-khong-commit-khong-dung — 7 chỗ
Bất biến: tag tree/blob hợp lệ không làm dừng; lỗi lịch sử Git vẫn dừng như nền.
1-3. Spec:26,39,41.
4. _tag_commit.
5. Nhánh kiểu không phải commit trong neo_may_chu.
6. cat-file/rev-list và mã lỗi trong neo_may_chu.
7. Nhóm m13n1/m13n2/m13n4.
Kết quả: sạch; cat-file rc128 => False ở hai bản; rev-list rc128 => Dung(3) ở hai bản. Không đo Windows.

## b1-guong-va-kho-hong — 5 chỗ
Bất biến: bỏ đọc kiểu đối tượng đã trỏ thẳng không làm mất đối tượng riêng; lỗi đọc HEAD ở chốt sau vẫn giữ clone bằng dừng lượt.
1-2. Spec:49,129.
3. B1 bỏ cat-file cục bộ.
4. xu_ly_git/status.
5. sao_luu_git.
Kết quả: thiếu object tag đã có máy chủ => ứng viên gỡ; thiếu object HEAD => ứng viên rc3, clone còn. Kết quả phù hợp §49 trong phạm vi hai ca đã đo; không bao quát mọi dạng hỏng kho.

## tham-quyen-ke-thua-va-nen — 10 chỗ
Bất biến: write set, phép đo, giới hạn, số đếm và authority không vượt luật được dẫn.
1-10. Spec:1-3,8,10,11,51-56,73-102,104-108,110-113,115-121,123-129.
Kết quả: classifier sensitive; patch +134/-7 trên hai tệp; E4 có/E5 không phù hợp ADR-0067 và ADR-0070 D9. Lịch sử JSON của #2140: ba lần oracle => kế thừa 2; hai lần nguồn => kế thừa 2, cộng lượt 1 thành 3; hai lần đối tượng => kế thừa 2. Lượt này C01 xuất hiện lần 4 theo Q4; cần mục sổ mới đúng lượt, chưa tự chạm ngưỡng lần 5. Windows M3 bước 1 không khớp; bước 2 khớp khai required; dừng ở bước 2. T3 có boolean mong đợi, T5 có đối chiếu từng clone để làm đỏ; chưa chạy đầy đủ kho thật hay Windows.

## Bằng chứng, lệnh và giới hạn
- PYTHONDONTWRITEBYTECODE=1, python3 -B. TMPDIR đặt trong thư mục nhap của run. Các ma trận môi trường chốt lại bằng env -i PATH=/usr/local/bin:/usr/bin:/bin, chỉ chèn giá trị Git tự tạo cho fixture; không đọc/in giá trị biến môi trường của người dùng.
- python3 -B mirror_matrix.py: rc0, 10/10 giữ clone riêng và gỡ đối chứng.
- python3 -B focused_checks.py: rc0, 47/47: 15 ca + 12 đột biến + 16 đối chứng + 4 đối chiếu nền. Bốn ca mới trên nền có rc 3,4,0,3 đúng thứ tự n1..n4.
- python3 -B environment_probe.py: rc0, 8 cấu hình commit/blob, chứng minh mất đối tượng khi chọn nhầm kho.
- env -i ... python3 -B environment_matrix.py: rc0, 32 cấu hình + một đối chứng sạch; guard giữ 8/8 clone riêng; bỏ guard làm gỡ sai 4/8; log là environment-matrix.log. Lượt đầu chạy kế thừa môi trường trả rc1 ở đối chứng guard, giữ log environment-matrix-initial.log; không dùng làm bằng chứng pass.
- python3 -B edge_checks.py: rc0, 14 cấu hình; riêng namespace replace trong log ấy chưa kích hoạt biến đổi namespace, nên đo thêm custom-replace.json với GIT_REPLACE_REF_BASE tự tạo: nền False, ứng viên True, rc0.
- env -i ... python3 -B error_and_object_checks.py: rc0, 8/8. Lượt đầu lỗi setup ref master~1 không tồn tại trong clone checkout x, rc1; sửa fixture dùng origin/master~1, giữ log errors-and-objects-setup-failed.log.
- python3 -B run_gates.py: rc0; từng mã thoát, command và output nằm trong gates.jsonl. Ruff 0.17.8, Python 3.13.18, Git 2.43.0, Linux.
- NOT_RUN: T2 toàn bộ 99 ca/256 đột biến/23 tự kiểm; T3 đủ ref kho thật; T4/T5 Windows; CI; Ruff pin/probe contract. Các log do người soạn cung cấp chỉ được đọc, không chuyển thành phép đo reviewer.
- SKIPPED: không có trong tập nhắm đích đã chạy.
- FAILED nội dung: C01 còn mở. Hai lỗi harness ở trên đã tách khỏi kết quả nội dung và có lượt sửa được đo lại.
- Chưa đo byte toàn bộ tệp ignored ở đầu/cuối; không tuyên bố snapshot đầy đủ. Chưa đo độc lập model/effort phục vụ. Reviewer: provider codex (provider family openai_codex), model_family openai, execution_surface codex_service, transport machine; sandbox workspace-write, hành vi review read-only với kho nguồn.
