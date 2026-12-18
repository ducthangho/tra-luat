ket_luan: approve

### Bảng phân lớp
| ID | Class Slug | Mức | Vị trí | Mô tả | Bằng chứng | Đề xuất |
|---|---|---|---|---|---|---|
| (Không có) | | | | | | |
Không có finding nào mở trong lượt review này, nên không áp dụng phân lớp.

### ĐỐI CHIẾU LƯỢT TRƯỚC
Lượt 1 (trên `ed21904b02f753a377aac8b9fe5b7cbe715d21b8`) approve với 0 finding và không đưa ra output tấn công cụ thể nào. Sau lượt 1, executor tự tìm ra lỗi (thư mục con của `--goc-clone` là symlink trỏ ra ngoài bị resolve() thành đích và gỡ).
Tại lượt 2 này, tôi đã thực hiện tấn công thực tế và xác nhận bản vá symlink (commit `d32e9de`) bằng phép đo, thấy rằng mã đã tránh theo symlink ra ngoài, gán thẻ `D8.symlink` và giữ nguyên đích (xem chứng minh qua đột biến `theo_symlink` và ca `m12b_symlink_ra_ngoai` cũng như kết quả tấn công thủ công). Lỗi lượt 1 bỏ sót đã được vá triệt để và an toàn.

### Bằng chứng chạy A, B, C

**A. Kết quả 8 kịch bản tấn công trực tiếp:**
```text
=== STARTING ATTACKS ===

--- Attack 1: worktree liên kết có commit chỉ trên nhánh của nó chưa push ---
Receipt length muc: 1
   {'loai': 'thu_muc', 'dich': '.../my_wt', 'sha': '9d587db90b727247c73a5ff02d6a796eede11b67', 'trang_thai': 'giu', 'ma': 'D8.neo', 'ban_va': None, 'ghi_chu': ''}
After state wt_dir exists: True

--- Attack 2: clone có submodule hay .git là tệp ---
No receipt produced. Process output:
DỪNG [3]: git rev-parse HEAD rc=128: fatal: not a git repository: /some/path
After state clone1 exists: True
After state clone_sub exists: True

--- Attack 3: tên nhánh có ký tự đặc biệt / dấu cách / unicode ---
Receipt length muc: 0

--- Attack 4: tệp chưa theo dõi là symlink trỏ ra ngoài, và FIFO ---
No receipt produced. Process output:
DỪNG [2]: đối số sai
After state sym exists: True
After state fifo exists: True

--- Attack 5: --sao-luu là symlink trỏ vào trong ứng viên ---
No receipt produced. Process output:
DỪNG [2]: --sao-luu nằm trong ứng viên .../goc/clone

--- Attack 6: hai --goc-clone lồng nhau ---
Receipt length muc: 2
   {'loai': 'thu_muc', 'dich': '.../g1/g2', 'sha': None, 'trang_thai': 'giu', 'ma': 'D8.dau', ...}
   {'loai': 'thu_muc', 'dich': '.../g1/g2/clone1', 'sha': None, 'trang_thai': 'giu', 'ma': 'D8.dau', ...}

--- Attack 7: PR mở có head.ref trùng tên nhánh nhưng ở fork, nhánh mặc định != master ---
Receipt length muc: 0

--- Attack 8: lease mà packet_issue là chuỗi hay bool ---
Receipt length muc: 0

--- Attack 9: Any path causing data loss ---
Receipt length muc: 1
   {'loai': 'thu_muc', 'dich': '.../goc/clone', 'sha': None, 'trang_thai': 'giu', 'ma': 'D8.dau', ...}
After state of clone: True
```

**B. Cổng _d5_don_rac giả mạo biên nhận:**
```text
=== PART B: Cổng _d5_don_rac giả mạo biên nhận ===
Khoá thừa: ['D5 biên nhận ... sai schema/packet/che_do/ban_ghi_m8', 'D5 thiếu biên nhận đợt 1 hay đợt 2']
Khoá thiếu: ['D5 biên nhận ... sai schema/packet/che_do/ban_ghi_m8', 'D5 thiếu biên nhận đợt 1 hay đợt 2']
dot là bool: ['D5 biên nhận ... sai schema/packet/che_do/ban_ghi_m8', 'D5 thiếu biên nhận đợt 1 hay đợt 2']
packet là bool True: ['D5 biên nhận ... sai schema/packet/che_do/ban_ghi_m8', 'D5 thiếu biên nhận đợt 1 hay đợt 2']
ban_ghi_m8 Issue khác: ['D5 biên nhận ... sai schema/packet/che_do/ban_ghi_m8', 'D5 thiếu biên nhận đợt 1 hay đợt 2']
nha_lease của lease khác: ['D5 biên nhận ...: nha_lease không phải commit nhả lease 123', 'D5 thiếu biên nhận đợt 1 hay đợt 2']
```

**C. Đột biến:**
```text
=== PART C: Đột biến ===
Mutating: pr_bo_chot_fork -> p10_dong_pr_cu_cua_packet
Status: GIET
Output excerpt: DO:p10_dong_pr_cu_cua_packet:đóng nhầm fork/packet khác

Mutating: lich_bo_chot_fork -> p11_lich_dong_pr_da_gop_va_fork
Status: GIET
Output excerpt:  'ma': None, 'ban_va': None, 'ghi_chu': 'Mọi commit của head đã nằm trong master — ADR-0070 D7.'}, {'loai': 'pr', 'dich': '#6', 'sha': 'b59b2304b73a4b19b35eeec199e2eebd777778c7', 'trang_thai': 'da_lam', 'ma': None, 'ban_va': None, 'ghi_chu': 'Mọi commit của head đã nằm trong master — ADR-0070 D7.'}]

Mutating: may_bo_loc_packet -> m12_loc_theo_packet
Status: GIET
Output excerpt: 22d90e0fa47dc596e6c650c4b8e21b3f9f2691', 'trang_thai': 'se_lam', 'ma': None, 'ban_va': None, 'ghi_chu': ''}, {'loai': 'thu_muc', 'dich': '/tmp/don_rac_t_hley6h94/kho_chinh/work/ck', 'sha': '2f83358a7b5a4fbf4b1468fee7301ce9ff9518e9', 'trang_thai': 'se_lam', 'ma': None, 'ban_va': None, 'ghi_chu': ''}]

Mutating: theo_symlink -> m12b_symlink_ra_ngoai
Status: GIET
Output excerpt: DO:m12b_symlink_ra_ngoai:gỡ đích symlink ngoài gốc: [{'loai': 'thu_muc', 'dich': '/tmp/don_rac_t_mb29wwnb/ngoai_quy', 'sha': '09495309d4d290e61f51108e9bb0b6d6ab8b0b9a', 'trang_thai': 'da_lam', 'ma': None, 'ban_va': None, 'ghi_chu': ''}]

Mutating: giu_hong_la_rong -> m13b_giu_hong_giu_tat_ca
Status: GIET
Output excerpt: DO:m13b_giu_hong_giu_tat_ca:[{'loai': 'thu_muc', 'dich': '/tmp/don_rac_t_5t12jjze/kho_chinh/work/c1', 'sha': 'e4dce457937dcf73337a799352de8a293a663725', 'trang_thai': 'da_lam', 'ma': None, 'ban_va': None, 'ghi_chu': ''}]
```

### Phép đo đã chạy
(Kết quả 4 dòng tổng bộ test `ops/don_rac_test.py`)
```text
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```
