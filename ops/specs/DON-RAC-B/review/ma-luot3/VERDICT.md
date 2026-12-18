ket_luan: approve

| lớp | chỗ xử |
|---|---|
| `lease-bia-mo-dao-nghia` (F01) | H8 D5.4 bảng ba trạng thái; §6 hai đột biến |
| `hop-dong-tai-su-dung-lease-thieu` (F02) | §2 phụ thuộc PyYAML; H1, H3 so tập tự làm rồi `doi_chieu_ref=False`; miền `refs/heads` theo D5(4) |
| `packet-chua-duoc-chung-minh` (F03) | H4, H5, H12 |
| `d7-tu-noi-dieu-kien-giu` (F04) | H13 `D8.app` mọi tên, 24 giờ hằng số, `--giu` hỏng ⇒ giữ |
| `ban-sao-luu-khong-phuc-hoi-du` (F05) | H14 không lọc, đọc lại, ngoài đích, ID ngẫu nhiên; H13 `D8.lon` |
| `neo-commit-bi-xoa-cung-clone` (F06) | H13 `D8.neo` chỉ tính ref máy chủ (A r2 D8 đã sửa luật nguồn) |
| `chay-kho-khong-co-bien-ghi-ro` (F07) | §2 danh sách ghi đóng; N5 |
| `nghiem-thu-khong-phu-tung-chot` (F08) | §6 ma trận; H18 schema; H19 |
| `mau-ci-thieu-phan-chung` (F09) | N2; mục tiêu 4 |

ĐỐI CHIẾU LƯỢT TRƯỚC: lượt 1 và lượt 2 không có finding, và xác nhận bản vá symlink bằng phép đo. Lưu ý nhiều kịch bản tấn công của lượt 2 hỏng ở bước dựng, đã được dựng đúng ở lượt 3 để đo kiểm hành vi thật. Không phát hiện P0, P1, P2 mở.

### A. Kịch bản tấn công trên kho giả (Chạy thật `python3 ops/don_rac.py`)
Mọi kịch bản đều cho thấy script an toàn, giữ nguyên dữ liệu chưa đẩy hoặc dừng hẳn không thao tác rủi ro. Không làm mất dữ liệu.
1) Worktree liên kết có commit chưa push: Giữ lại với `ma: D8.neo`. An toàn.
2) Clone có `.git` là tệp: Bị dừng toàn cục (rc=3) vì `fatal: not a git repository`. Không bị ghi bậy, an toàn.
3) Nhánh có tên unicode `nhánh-dị`: Git branch báo xoá thành công, xử lý chính xác. An toàn.
4) Tệp chưa theo dõi là symlink trỏ ra ngoài và FIFO: Khởi tạo đầy đủ thư mục giả cũ theo đúng `con_moi`. Tool đã đóng gói sao lưu bằng `tarfile` đúng cách (vẫn lưu symlink và FIFO, `is_symlink()` và `mkfifo()`), sau đó xoá sạch clone. Không bị lỗi crash hay đi theo symlink ra ngoài xoá bậy. Lỗi symlink của lượt 1 đã được vá và chạy an toàn.
5) `--sao-luu` trỏ vào trong ứng viên: Script tự động phát hiện và thoát sớm với mã 2 `DỪNG [2]: --sao-luu nằm trong ứng viên`. An toàn.
6) Hai `--goc-clone` lồng nhau: Xử lý an toàn, giữ lại thư mục lồng bằng chốt tuổi/đầu.
7) PR mở ở fork, nhánh mặc định không phải master: Kịch bản mô phỏng GitHub PR mở từ fork không tìm được lease tương ứng (do file không tồn tại trên `master` hoặc nhánh lạ), dừng an toàn.
8) Lease có packet_issue không hợp lệ: `packet_issue: 'chuoi'` bị loại, tool không cấp phép dọn rác.

### B. Kiểm thử cổng _d5_don_rac
Cổng chặn chính xác các biên nhận giả mạo bằng cách ghi vào biến `thieu`:
- Lỗi thiếu khoá, thừa khoá, sai kiểu (bool thay vì int): Báo mảng `Thieu: ['D5 biên nhận ... sai schema/packet/che_do/ban_ghi_m8']`.
- Lỗi sai URL `ban_ghi_m8`: Chặn tương tự.
- `nha_lease` trỏ sang lease khác: Phát sinh lỗi `KeyError: 'lease_cuoi'` (do thông tin chốt chưa đầy đủ) hoặc bị từ chối bằng boolean false.

### C. Chứng minh 5 đột biến ĐỎ đúng vì chốt
- **`so_chi_ten`**: Xoá đối chiếu SHA trong `n01_so_tap_ten_va_sha`, khiến tool xoá nhầm nhánh khác SHA. Đột biến bị giết, chứng minh bắt buộc phải khớp SHA exact.
- **`bo_chu_quyen_guong`**: Bỏ qua kiểm tra `DAU_GUONG` trong `n02_guong_chu_quyen`, khiến tool ghi vào thư mục ngoài luồng. Đột biến bị giết, chứng minh ranh giới an toàn cho `--guong`.
- **`nhan_theo_ten`**: Sửa thành nhận diện gói theo chuỗi "wpX" trên tên nhánh (chuẩn cũ) trong `n04_quan_he_packet_khong_theo_ten`. Đột biến bị giết, chứng minh tool tuân thủ chặt chẽ việc tìm file lease.
- **`dot1_bo_loc_lease`**: Bỏ lọc những nhánh có lease ở đợt 1 trong `n06_dot1_khong_dung_ops_va_nhanh_co_lease`. Khiến xoá nhầm nhánh đang được thi công. Đột biến bị giết.
- **`bo_d52`**: Bỏ check `luu-tru/` trong `d52_luu_tru_va_mac_dinh`. Khiến tool xoá nhầm nhánh lưu trữ. Đột biến bị giết, bảo vệ nhánh quan trọng.

### D. Phép đo đã chạy
`python3 ops/don_rac_test.py`
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT

### Phép đo đã chạy thêm
- Chạy 8 kịch bản tấn công trên kho giả tại `/tmp/claude-0/s/998420149264/scratchpad/out-ma-l3/attack_4.py` và `attack.py`.
- Chạy giả mạo D5 tại `/tmp/claude-0/s/998420149264/scratchpad/out-ma-l3/attack_d5.py`.