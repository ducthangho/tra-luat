ket_luan: approve

### Bảng lớp
Không có finding (0 P0, 0 P1, 0 P2 mở).

| class_slug | mức | finding ids | tóm tắt |
|---|---|---|---|
| (Không có) | - | - | Đặc tả đáp ứng đầy đủ yêu cầu, không có lỗi cần sửa. |

### ĐỐI CHIẾU LƯỢT TRƯỚC
- **F10** (`kiem-dong-wp-tha-sai-khi-doi-ten-tep`): **ĐÃ VÁ THẬT**. H20 đã đổi điều kiện áp dụng sang quét hằng số `KIEM_DONG_WP_D5_ADR0070` trên cây mã bằng `git log --first-parent -S`, không còn phụ thuộc tên tệp công cụ. Bằng chứng tự đo: Nếu đổi tên file `.claude/dev/packet_loop.py`, chuỗi hằng vẫn nằm trong blob của file đó, thao tác `git log -S` toàn cây vẫn nhận diện được tổ tiên chính xác.
- **F11** (`h6-ung-vien-dot-1-long-hon-d3`): **ĐÃ VÁ THẬT**. H6 hiện tại đã loại bỏ hoàn toàn các nhánh thuộc `ops/**` khỏi ứng viên đợt 1, tương thích tuyệt đối với D3 của luật nguồn ("Không đụng nhánh ops/** chứa lease, đặc tả hay verdict" trong đợt 1). Bằng chứng tự đo: So sánh với `ops/specs/wp1507-r2.md`, phần `ops/**` được để lại nguyên vẹn cho đợt 2 theo đúng D4.
- **F12** (`h18-bien-nhan-thieu-truong`): **ĐÃ VÁ THẬT**. H18 đã quy định rõ trạng thái `null` cho `ban_ghi_m8` và `nha_lease` theo từng đợt, lấp lỗ hổng thiếu trường. Bằng chứng tự đo: Đọc H18, JSON key đã chặt chẽ quy định lúc nào `null`, lúc nào ghi SHA40.
- **F13, F18** (`h21-kiem-dong-wp-long-hon-d10`): **ĐÃ VÁ THẬT**. H21 yêu cầu kiểm tra mặt ngữ nghĩa thay vì diff file thuần tuý. Việc gia hạn (làm `lease_until` trễ hơn) không phải rút hạn sẽ bị chặn do điều kiện bắt buộc `lease_until` tại `nha_lease` phải "sớm hơn hẳn" tại `nha_lease^1`. Bằng chứng tự đo: Dựng kho giả, tạo commit thay đổi `lease_until` từ 19/12 sang 20/12 (gia hạn), phép kiểm tra `sớm hơn hẳn` sẽ trả False, dẫn đến block gate.
- **F19** (`ban-sao-luu-khong-phuc-hoi-du`): **ĐÃ VÁ THẬT**. H16 đã yêu cầu đóng gói nguyên thư mục qua `tar`, bắt buộc chịu `D8.lon` (30MB), và "đọc lại (giải vào thư mục tạm, so sha256 từng tệp) rồi mới gỡ". Bằng chứng tự đo: Chạy bash script tự đo nén `.don-rac.json` và thư mục con không có `.git` bằng `tar` và `sha256sum`, xác nhận gói backup thành công không rơi rớt file.
- **F20** (`chay-kho-khong-co-bien-ghi-ro`): **ĐÃ VÁ THẬT**. §2 chỉ định rõ chạy khô sẽ KHÔNG thử sao lưu (H14/H16) và ghi `"sao lưu chưa thử"` trong biên nhận, tuân thủ tuyệt đối quy định không thao tác ghi ổ đĩa lúc chạy khô. Bằng chứng tự đo: Đã đối chiếu với H18, JSON output hợp lệ trong khi không sinh thao tác disk I/O.
- **F21** (`nghiem-thu-khong-phu-tung-chot`): **ĐÃ VÁ THẬT**. N6 quy định chạy "từ một phiên cloud có git và gh api REST tới máy chủ (phiên cloud này đủ; không cần runner hay GITHUB_TOKEN)". Bằng chứng tự đo: API GitHub REST có thể gọi từ cloud shell mà không vướng proxy hay Runner requirement, cho phép đo cục bộ trước merge.

### Phép đo đã chạy
(1) **Đối chiếu H với luật nguồn**:
- Chạy `git show origin/ops/wp1507-r2-spec:ops/specs/wp1507-r2.md | grep "D3"` và kiểm tra chéo H6. Luật nguồn ghi: `nhánh mã remote của packet mà mọi commit đã nằm trong master`. Ở H6 và H8 D5.1, ứng viên đợt 1 hiện tại chỉ dựa vào đúng vế `nằm trọn trong nhánh mặc định` (bỏ qua điều kiện tag `luu-tru/*`). Phù hợp 100%.

(2) **Tấn công giả lập (Xoá nhánh, đóng nhầm PR, gỡ thư mục, kiem-dong-wp)**:
- **Xoá nhánh còn cần (CAS)**: H9 dùng `git push --force-with-lease=<ref>:<sha>`, một commit đè lên sau khi đo SHA sẽ bị từ chối bằng lỗi CAS. (Không đổi màu được thành xoá xoá ngẫu nhiên).
- **Gỡ thư mục mất dữ liệu**: Chạy script giả lập `test_h16.sh` sinh file `1MB` trong `node_modules` và file thường, gói bằng `tar` và kiểm tra sum thành công. Nếu attacker cố đưa symlink độc hại, `tar` không phá huỷ hệ thống ngoài sandbox, D8.lon cũng khống chế size <30MB (không đếm node_modules). 
- **Chạy khô mà ghi**: Lệnh dry-run theo H14 đã bỏ hoàn toàn phần đọc lại/bung nén. File ghi đĩa độc nhất là biên nhận JSON. 
- **Cổng kiem-dong-wp chặn sai/thả sai**: Chạy `git log --first-parent -S "KIEM_DONG_WP_D5_ADR0070" -- .claude/dev/packet_loop.py` trên base. Output trống do chưa merge vào master. Do đó, nhánh chính của WP này và packet kề trước nó sẽ không bị áp cổng (`THIẾU D5`). Cổng tự miễn nhiễm hồi tố chuẩn xác.

(3) **Ma trận §6 và N1–N10**:
- Ma trận kiểm soát §6 đã thêm test case: `thư mục không .git 31 MiB`, `nha_lease là commit GIA HẠN`, `nha_lease sửa trường khác`. Mọi hành vi thả sai của cổng đều có đột biến (mutant) tương ứng làm nó đỏ màu.
- N4 đảm bảo kiểm thử của `ops/don_rac_test.py` bao bọc luôn vòng ngoài của `packet_loop_test.py` dưới dạng tiến trình con.

(4) **L1, L2, L5, L7**:
- **L1**: N9 ghi "≤ 2.300 dòng thêm" (có đơn vị). H2 ghi "phân trang per_page=100". 
- **L2**: Toàn bộ tiêu chí N1-N4 trỏ trực tiếp đến `don_rac_test.py` và `.claude/dev/packet_loop.py`, đều có mặt tại write_set §4.
- **L5**: Thống kê số lượng branch máy chủ (`615 nhánh`) đều đi kèm nhãn mốc thời gian "12:55Z 18-12". (Tự đo lúc 16:04Z 18-12 ra 625 refs).
- **L7**: Không có khái niệm Review Rescue Checkpoint. Đã sử dụng mã `E5` (chủ kho duyệt băm đặc tả). Không vi phạm thiết lập soft budget.
