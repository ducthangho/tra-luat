# Phạm vi quét theo lớp — review đặc tả r2, run 94433a84

Mỗi “chỗ” là một mục kiểm dưới đây (đơn vị nghĩa/điểm điều khiển), không phải số dòng, số assertion hay số lượt chạy. Một mục có thể nối nhiều biểu hiện cùng cơ chế. “Nền” là các tệp trong nen/ lấy bằng git show tại 9dbca2751c5aef61d3ad2f127313a064a1f289ab. “Bản thử” là thu/ áp ban-thu-r2.patch lên đúng nền; nguồn kho được giữ chỉ đọc.

## don-dieu-quyen-don-toan-luot — 14 chỗ

1. P và giả thiết quan sát: đặc tả:29,31,142; T4/T4b.
2. Thêm thuần tuý: đặc tả:35; diff ops/don_rac.py +59/-0.
3. Không ghi qua phép đọc: đặc tả:36; bản thử don_rac.py:78,85,92,102,856; probe_refs_paths.py.
4. Không giữ rồi đi tiếp: đặc tả:37; bản thử don_rac.py:908,985,1087.
5. Đồng hồ bảy ngày: nền don_rac.py:116,401; probe_clock.py.
6. Đồng hồ mười lăm ngày: nền don_rac.py:668,723; probe_clock.py.
7. Các đồng hồ đọc muộn: nền don_rac.py:528,590,955; do_bien_gio.py.
8. Vị trí K5–K7 sau chốt cũ: đặc tả:47,84; bản thử don_rac.py:869,907.
9. Đổi tên và ref/stash/reflog: đặc tả:52; bản thử don_rac_test.py:1851 (m18a).
10. Tên chờ, đổi tên tay và giữ theo tên cũ: nền don_rac.py:668,718,751; m18b,m18c,m18f.
11. Worktree và prune, nhánh được checkout: nền don_rac.py:694,914,942; m18g.
12. Sao lưu lúc xoá thật, hạn 90 ngày: nền don_rac.py:604,858,952; m18e.
13. Giữ chốt gốc cây, mất gitfile: nền don_rac.py:684,817; m18d.
14. Giới hạn một lượt và bộ bọc Desktop: đặc tả:62,73,142; chỉ đối chiếu lời khai, không đo máy Desktop.

## neo-nguon-ref-may-chu — 9 chỗ

1. K1 danh sách Git và namespace: đặc tả:43; bản thử don_rac.py:92; r2162a.
2. K1 ngoại lệ cấu hình và lịch: đặc tả:60; workflow ops-don-rac-lich.yml:51; don_rac_lich_windows.ps1:36.
3. K2 danh tính gương trước fetch: đặc tả:44; bản thử don_rac.py:183; r2162b; probe_k2_oracle.py.
4. K3 namespace ref có dấu /: đặc tả:45; bản thử don_rac.py:104; r2162c.
5. K3 HEAD: bản thử don_rac.py:105; r2162c.
6. K3 grafts: bản thử don_rac.py:107; r2162c.
7. K4 --kho: đặc tả:46; bản thử don_rac.py:733; r2162h.
8. K5 gitdir từ gitfile: đặc tả:47; bản thử don_rac.py:859; r2162d.
9. K8 ref gương đầy đủ và phạm vi cấu hình/shallow: đặc tả:50,76–78; bản thử don_rac.py:985; r2162g.

## neo-hop-dong-doi-tuong — 8 chỗ

1. K6 tag có chú thích: đặc tả:48; bản thử don_rac.py:862–866; r2162e.
2. K6 tag lồng: đặc tả:100; r2162e.
3. K6 cùng OID khác tên: đặc tả:48,136; probe_refs_paths.py.
4. K6 tree/blob và chốt commit cũ: nền don_rac.py:544–564; probe_refs_paths.py.
5. K7 refs/worktree/: đặc tả:49; probe_refs_paths.py (commit/tree/blob/tag).
6. K7 refs/bisect/: đặc tả:49; probe_refs_paths.py (commit/tree/blob/tag).
7. K7 refs/rewritten/: đặc tả:49; probe_refs_paths.py (commit/tree/blob/tag).
8. K7 neo trực tiếp và commit tổ tiên: bản thử don_rac.py:865; probe_refs_paths.py.

## oracle-dot-bien-dung-nguyen-nhan — 14 chỗ

1. r2162a: đặc tả:95; bản thử don_rac_test.py:1372; ba đột biến.
2. r2162b: đặc tả:96,104; bản thử don_rac_test.py:1384–1402; finding C02.
3. r2162c: đặc tả:97; bản thử don_rac_test.py:1406; năm đột biến.
4. r2162d: đặc tả:99; bản thử don_rac_test.py:1426; hai đột biến.
5. r2162e: đặc tả:100; bản thử don_rac_test.py:1437; đột biến kiểu và giữ/tiếp.
6. r2162f: đặc tả:101; bản thử don_rac_test.py:1449; đột biến namespace/lịch sử.
7. r2162g: đặc tả:102; bản thử don_rac_test.py:1463; đối chứng và hai đột biến.
8. r2162h: đặc tả:98; bản thử don_rac_test.py:1519; đột biến bỏ K4.
9. r2162i và m18a: đặc tả:93–94; đột biến hỏi sớm/hỏi ở lượt đổi tên/bỏ lượt xoá.
10. Bộ chấm và tám TU_KIEM: đặc tả:104; bản thử don_rac_test.py:1345,3018,3057; focused-results.json.
11. T4: đặc tả:111; do_don_dieu.py:26–114; đối chiếu coverage và 0 ca không đo được.
12. T4a: đặc tả:112; do_don_dieu_thu.py; 9/9.
13. T4b: đặc tả:113; do_bien_gio.py; 12/12.
14. T5/T6: đặc tả:114–115; gian-windows/sitecustomize.py, Shim.cs, w68.py; chỉ đọc, chưa chạy Windows.

## tuong-thich-kho-hop-le — 8 chỗ

1. Unicode/khoảng trắng: dung_kho/gitdir_cua; probe_refs_paths.py.
2. Symlink cùng đối tượng: dung_kho; probe_refs_paths.py.
3. --kho là thư mục con: gitdir_cua; probe_refs_paths.py; hệ quả đặc tả:60.
4. Worktree liên kết: gitdir_cua/chot_them; probe_refs_paths.py; m18a.
5. Git-dir tách rời: cay_git_dung và gitdir_cua; m18d; probe_refs_paths.py.
6. Clone nông: gitdir_cua/chot_them; probe_refs_paths.py; shallow của gương được loại trừ tại đặc tả:77.
7. Lịch Windows: don_rac_lich_windows.ps1:36; đặc tả:60,62; chỉ đọc cấu hình trong kho.
8. Workflow lịch: ops-don-rac-lich.yml:48–61; ngoại lệ GIT_CONFIG_COUNT tại K1.

## kho-khong-doc-duoc-va-bien-nhan — 7 chỗ

1. Dung tới main trước ghi biên nhận: bản thử don_rac.py:1085–1097.
2. Lỗi đọc Git của chốt mới: bản thử don_rac.py:69,80,87,94,104,863.
3. Lỗi stat/samefile/read_bytes: bản thử don_rac.py:82,105; luồng ngoại lệ đọc tĩnh.
4. Gitfile hỏng ở lượt đổi tên: r2162i; nền don_rac.py:817.
5. Gitfile hỏng hoặc mất ở lượt xoá: r2162d,m18d; nền don_rac.py:684.
6. Chốt mới nằm ngoài catch OSError của thao tác gỡ: bản thử don_rac.py:908,917–924.
7. Lỗi đổi tên, backup, quyền gỡ và biên nhận: m18b,m18e và các ca cũ trong T4.

## pham-vi-tham-quyen-ke-thua — 9 chỗ

1. HEAD/tree và source spec hash: nguồn 27cb69797e28a1b3a9539847156e35a90391acb3; revision 2.
2. Nền immutable 9dbca2751c5aef61d3ad2f127313a064a1f289ab; bản thử áp sạch; không cấp generation/lease code cho reviewer.
3. Write set: đặc tả:64–69; đúng hai tệp.
4. Kích thước: đặc tả:69; +271/-1, mã +59/-0; dưới cả cặp trần cũ và mới.
5. Review class: đặc tả:10; lease_publish.py:438 trả sensitive.
6. Windows: đặc tả:11; ADR-0060 M3 bước 1 không khớp, bước 2 khớp.
7. E4: đặc tả:126; ADR-0067 và ADR-0070 D9; phạm vi rộng hơn xoá nhánh D5.
8. E5: đặc tả:127; không sửa thẩm quyền cấp lease/merge hay allowlist.
9. Kế thừa và dừng: đặc tả:120–136; ADR-0069 Q3/Q4; verdicts #2162 trên 00c3483a2b8fc1da05e1aa1befe8ed23624ddae0.
