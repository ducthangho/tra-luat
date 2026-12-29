# Phạm vi review đặc tả #2167 r1

Checkout được giao: /tmp/claude-0/s/017973176297/scratchpad/rvc/kho.
HEAD 6b1dd9a6819684bfcea110149dc25a3cdc1b74a9; tree 1bdf92e2a3245d631dc74ac442cda5cd2de1bc9c.
Spec SHA-256 9ceb0129528de083a06b0b3a1a73a9f8849400c33aff03fc8de74f1f927e9b8a.
Bản thử chỉ áp vào kho-thu, clone --shared duy nhất. Không gọi mạng hoặc gh thật.
Các đường dưới đây là tương đối với checkout được giao; số dòng patch là số dòng của tệp patch, không phải dòng của mã sau áp.
Một “chỗ” trong bảng verdict là một mục kiểm đánh số dưới lớp tương ứng, gồm vị từ và các chỗ tiêu thụ liệt kê cùng mục. Đây không phải số dòng hay số ca test.

## don-dieu-quyen-don-toan-luot — 11 chỗ
Bất biến: với cùng trạng thái và giá trị quan sát, bản mới làm cùng chuỗi việc hoặc một đoạn đầu của chuỗi ấy.
1. Spec:27,68,136: phạm vi một lượt, cùng quan sát; loại trạng thái bị bên khác sửa và nhiều lượt nối tiếp. Đã đọc, không tự nâng lời bảo đảm thành mọi môi trường.
2. Spec:29,70: khai thời gian chạy và hậu quả ngoài giả thiết. P3 C01: danh sách ghi nhầm chốt 7 ngày vào nhóm đọc giờ muộn.
3. Spec:33,104; patch:1-113: toàn bộ mã công cụ chỉ +60/-0; không sửa chốt cũ.
4. Spec:34; patch:9,16,23,33,70,100: các lệnh bổ sung và đọc filesystem không sửa dữ liệu nghiệp vụ trong phạm vi cấu hình/đối tượng khai; cấu hình và kho đối tượng ở spec:71-72 là giới hạn được khai.
5. Spec:35,54-55; ops/don_rac.py:961; patch:47,57,88,96,106: mọi vị trí gọi mới ngoài khối bắt lỗi từng mục; Dung thoát tới main, không tiếp tục mục sau.
6. ops/don_rac.py:738,802: go_clone/xoa_chi_doc của #2161 không bắt lỗi chot_them đặt trước try; thứ tự sao lưu và gỡ giữ nguyên.
7. ops/don_rac.py:525,791: clone 24 giờ, T4b trước/sau.
8. ops/don_rac.py:842: thư mục thường 24 giờ, T4b trước/sau.
9. ops/don_rac.py:883: sao lưu 90 ngày, T4b trước/sau.
10. ops/don_rac.py:228,365,371; ops/lease_publish.py:900: hạn lease, T4b trước/sau.
11. ops/don_rac.py:116,401,968: mốc D6 bảy ngày lấy từ biên nhận trước K1, không đọc lại giờ tại chốt; đo riêng với đột biến đọc giờ muộn.

## neo-nguon-ref-may-chu — 8 chỗ
Bất biến: K1-K5/K8 kiểm đúng nguồn Git trong phạm vi mà đặc tả khai.
1. K1 spec:41; patch:23,106: danh sách Git cấp, namespace, hai ngoại lệ cấu hình; r2162a.
2. K2 spec:42; patch:9,47: gitdir của gương phải đúng gương trước fetch; r2162b.
3. K3 spec:43; patch:33: quét mọi ref, biên dấu /, HEAD symbolic dưới heads, info/grafts; r2162c.
4. K4 spec:44; patch:16,57: --kho phải có .git giải được và khớp thư mục Git thực; r2162h.
5. K5 spec:45; patch:70,88: cả gitdir lẫn toplevel, kiểm sau các chốt cũ; r2162d.
6. K8 spec:48; patch:96; ops/don_rac.py:861: hỏi gương sau origin cục bộ; rc và số commit đều được xét, sai thì dừng; r2162g gồm nhánh origin/master che tracking.
7. ops/don_rac.py:136,187,191,541: fetch/prune, refs heads/tags, bóc tag và --all của neo cũ. K3 đóng namespace ngoài máy chủ trong phạm vi khai; không nhận sửa insteadOf/shallow/object store là đã được đóng.
8. Spec:56,71-74; ops/don_rac_lich_windows.ps1:29,35,51; .github/workflows/ops-don-rac-lich.yml:51,57,61: hai đường lịch và ngoại lệ GIT_CONFIG_COUNT; đọc tĩnh, chưa chạy Windows hay mạng.

## neo-hop-dong-doi-tuong — 7 chỗ
Bất biến: neo dựa vào đối tượng và loại ref đúng hợp đồng, không suy từ tên tag.
1. K6 spec:46; patch:77-82: clone noncommit đòi cùng OID được ref heads/tags gương trỏ thẳng; không tự bóc tag.
2. K7 spec:47; patch:77-82: ba namespace riêng của linked worktree, noncommit theo neo trực tiếp.
3. K7 commit patch:81: OID trực tiếp hoặc nằm trong lịch sử heads/tags gương; không đọc được thì dừng.
4. ops/don_rac.py:541: chốt cũ kiểm HEAD, các ref clone, HEAD/nhánh checkout của worktree trước K6/K7.
5. ops/don_rac.py:191,555: tag lồng, tag trỏ tree/blob và việc chốt cũ có thể giữ/dừng trước chốt mới; r2162i.
6. ops/don_rac_test.py:1320,1333; patch:233-255: m13c/m13d và r2162e/f; đủ đối chứng đối tượng chỉ ở máy và annotation ở máy chủ.
7. do_bo_sung.py: ma trận 3 namespace x 4 loại x 2 trạng thái neo (24 biến thể), áp dụng thật; mọi ca đúng kết cục.

## oracle-dot-bien-dung-nguyen-nhan — 14 chỗ
Bất biến: phép đo có kết quả dương, nhận đúng lỗi chốt và không coi lỗi vô can/không chạy là đạt.
1. Spec:102 T1: chín ca mới, màu nền tám đỏ chốt + một xanh, bản mới xanh.
2. Spec:103 T2: đếm CA/DOT_BIEN/TU_KIEM từ module; full mutant cũ không chạy lại trong lượt này.
3. Spec:104 T3: diff +60/-0 mã; toàn write set +281/-1, hai tệp.
4. do_don_dieu.py:27: trạng thái đường dẫn/ref/PR/Issue, các vùng loại trừ và chuẩn hóa tên sao lưu.
5. do_don_dieu.py:47,52,62: ảnh chụp trước mỗi lời gọi, cùng argv, áp dụng thật, phục hồi trước bản kia.
6. do_don_dieu.py:67: so trạng thái bằng tập và biên nhận chiếu bốn trường; không phải bộ ghi trace có thứ tự. Thứ tự/prefix còn dựa vào T3 và đọc luồng điều khiển. Không suy thước này đo byte nội dung sao lưu.
7. do_don_dieu.py:81,94,101,106: ca hỏng/tiến trình lỗi/không xóa gì => không đạt, regexp không có ca => rc4.
8. do_don_dieu_thu.py: toàn bộ chín đối chứng, đặc biệt ca hỏng trước lời gọi và không gọi lần nào.
9. do_bien_gio.py: bốn chốt x trước/sau, ghi giờ mốc cố định cả module lease; không phủ equality tại đúng ngưỡng, không được khai là có.
10. Spec:108-109 T5/T6: bắt buộc đo native Windows; thiếu dữ liệu giữ not_run, không nhận là passed.
11. Spec:110 T7: diff check, Ruff F, doctrine-scan và adr-song theo phạm vi.
12. Patch:132-151: _cham_2162 phân biệt rc0/chốt hỏng với sai rc/lý do; _dung_2162 đối chứng qua mọi chốt trước khi dựng lỗi.
13. ops/don_rac_test.py:2471,2477,2489,2508,2519 (mã nền): chay_con, phan_hang, chay_dot_bien, chay_ca/main; chứng minh ca gốc xanh và chỉ tín hiệu đúng ca là GIET.
14. Patch:329-367: 21 đột biến mới, 8 tự kiểm lỗi vô can; y04:118 sửa dọn ref thay thế do lượt trước để lại. Log công bố do-dac.txt được đối chiếu với phép chạy lại độc lập, không dùng thay test.

## tuong-thich-kho-hop-le — 9 chỗ
Bất biến: các dạng kho hợp lệ ngoài hệ quả đã khai không bị chặn mới.
1. Clone/tên nhánh và tên đường dẫn tiếng Việt có dấu, dấu cách.
2. Gitfile trỏ gitdir tuyệt đối tách rời.
3. Gitfile trỏ gitdir tương đối.
4. .git là symlink hợp lệ.
5. Worktree liên kết với HEAD rời.
6. Clone nông thật qua file:// và --depth=1.
7. Tag có chú thích được máy chủ trỏ trực tiếp.
8. Lịch Windows/workflow: đọc tĩnh ở neo-nguon-ref-may-chu mục 8; native Windows chưa đo.
9. samefile với UNC/subst: chưa đo, đặc tả đã khai ở dòng 135. Không kết luận sạch native/mạng.
Mục 1-7 đã chạy cặp nền/ứng viên và áp dụng thật, 7/7 cặp cùng gỡ đúng đích.

## kho-khong-doc-duoc-va-bien-nhan — 6 chỗ
Bất biến: chốt mới dừng toàn lượt khi không đo được; không làm mất đường xử lý lỗi từng clone của #2161.
1. kiem_moi_truong không hỏi được danh sách => Dung3; có biến cấm => Dung2.
2. dung_kho/gitdir_cua không giải được kho => false và Dung3 ở caller.
3. kiem_guong không đọc được ref => git_ra ném Dung3; HEAD/grafts lạ => Dung3.
4. samefile/read_bytes lỗi hệ điều hành thoát toàn lượt theo spec:35; đây không được mô tả thành rc3 luôn luôn.
5. chot_them và K8 nằm ngoài try từng mục, không có return/continue nhánh không đạt.
6. ops/don_rac.py:750,759,812 và m14d/e/f: lỗi gỡ clone vẫn được gom về OSError/biên nhận; thêm chốt không đi vào khối đó.

## pham-vi-tham-quyen-ke-thua — 8 chỗ
Bất biến: phạm vi, nghĩa vụ kiểm và lịch sử lớp không được tự mở rộng hoặc reset.
1. HEAD/tree/spec hash/revision đối chiếu đúng prompt; đây là review đặc tả, không cấp lease/generation thi công.
2. Write set hai tệp, patch trong trần ngay cả cặp ngưỡng cũ; không sửa artifact land.
3. _tinh_lop_tu_write_set chạy thật => sensitive.
4. Spec:120 E4 khai chạm, không dùng ngoại lệ D9 để tự cấp quyền duyệt hash/merge.
5. Spec:121 E5 không chạm: không sửa authority/ADR/cổng cấp lease-merge.
6. Spec:114-116 và ADR-0069 Q3: trần không được tự nâng; dẫn E2 không thay quy tắc tách khi chạm trần.
7. Spec:125-130 đối chiếu r3 #2162 và ba verdict JSON tại 00c3483a2b8fc1da05e1aa1befe8ed23624ddae0: hai lớp mang sẵn 2, oracle đạt tổng 4 trước khi đóng, đơn điệu xuất hiện 3; kế nhiệm đều mang 2 theo Q3. Không gọi thu hẹp P là đã vá bảo đảm tuyệt đối cũ.
8. Windows ADR-0060 M3: bước 1 không khớp làn lưu trữ; bước 2 khớp khai windows required (spec:11), dừng ở bước 2; không dùng miễn tài liệu bước 3.
