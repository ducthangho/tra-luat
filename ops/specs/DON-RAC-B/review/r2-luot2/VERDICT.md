ket_luan: request_changes

## BẢNG LỚP

| class_slug | mức | finding ids | tóm tắt |
|---|---|---|---|
| lease-bia-mo-dao-nghia | P0 | F01, F15 | Vá sinh lỗi mới: deduplicate blob làm nhánh thứ hai mất dấu lease và bị xoá |
| hop-dong-tai-su-dung-lease-thieu | P2 | F02 | Đã vá thật: sử dụng `--remote` và `doi_chieu_ref=False` |
| packet-chua-duoc-chung-minh | P1 | F03 | Đã vá thật: xác minh đủ PR base, head và merge_commit^2 |
| d7-tu-noi-dieu-kien-giu | P1 | F04 | Đã vá thật: ngoại lệ tường minh, tuổi hằng số 24h, cấm lỗi `--giu` |
| ban-sao-luu-khong-phuc-hoi-du | P1 | F05, F14 | Vá hờ: diff/untracked bỏ sót tệp ignored gây mất vĩnh viễn dữ liệu |
| neo-commit-bi-xoa-cung-clone | P1 | F06 | Đã vá thật: đòi neo trực tiếp vào ref máy chủ |
| chay-kho-khong-co-bien-ghi-ro | P1 | F07, F16 | Vá sinh lỗi mới: H7 tạo tag máy chủ xung đột với chế độ chạy khô |
| nghiem-thu-khong-phu-tung-chot | P1 | F08, F17 | Vá hờ: full_mutant_audit trên packet_loop.py bị mù vì test đặt ở don_rac_test.py |
| mau-ci-thieu-phan-chung | P2 | F09 | Đã vá thật: ca N2 tự kiểm phân hạng của regex CI với output sai |
| kiem-dong-wp-tha-sai-khi-doi-ten-tep | P1 | F10 | Điều kiện H20 bị vô hiệu hoá (bypass) nếu PR xoá/đổi tên ops/don_rac.py |
| h6-ung-vien-dot-1-long-hon-d3 | P2 | F11 | H6 lỏng hơn D3 vì vẫn chọn nhánh ops/ chứa đặc tả/verdict mà không có lease |
| h18-bien-nhan-thieu-truong | P2 | F12 | Lỏng hơn D10 vì biên nhận thiếu trường lưu đường dẫn bản vá khi gỡ thư mục |
| h21-kiem-dong-wp-long-hon-d10 | P2 | F13 | Lỏng hơn D10 vì nha_lease chỉ đòi là tổ tiên ref máy chủ thay vì commit nhả lease |

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F01 (lease-bia-mo-dao-nghia): VÁ SINH LỖI MỚI (xem F15).** H8 D5.4 đã sửa lại logic False/None/True của `_bia_mo_doi_xung`, nhưng lại gọi API `_quet_lease_toan_kho` vốn gộp nhóm theo nội dung (blob) và chỉ trả về ref đầu tiên nó thấy. Nhánh thứ hai chứa chung lease sẽ bị mù, dẫn tới việc xoá nhầm nhánh còn cần!
- **F02 (hop-dong-tai-su-dung-lease-thieu): ĐÃ VÁ THẬT.** Bằng chứng: H3 gọi `_quet_lease_toan_kho` với `doi_chieu_ref=False` để bỏ qua origin cố định, và H1 đồng bộ rõ ràng từ `--remote`.
- **F03 (packet-chua-duoc-chung-minh): ĐÃ VÁ THẬT.** H4 và H5 đã neo chặt `merge_commit^2` vào nhánh mặc định, và đòi hỏi danh sách branch lấy từ lease.
- **F04 (d7-tu-noi-dieu-kien-giu): ĐÃ VÁ THẬT.** H13 phân tách ngoại lệ `D8.app`, chốt cứng 24 giờ và bắt lỗi tệp `--giu`.
- **F05 (ban-sao-luu-khong-phuc-hoi-du): VÁ HỜ (xem F14).** Lỗi >30MB đã giữ lại, nhưng kịch bản sao lưu thay đổi (H14) chỉ dựa vào `git diff` và `untracked.lst` mặc định, làm mất sạch tệp ignored.
- **F06 (neo-commit-bi-xoa-cung-clone): ĐÃ VÁ THẬT.** D8.neo bắt buộc kiểm tra `refs/heads/*` hay `refs/tags/*` trong kho gương máy chủ.
- **F07 (chay-kho-khong-co-bien-ghi-ro): VÁ SINH LỖI MỚI (xem F16).** Đã khoanh vùng được danh sách ghi ở §2 và kiểm toán ở N5. Tuy nhiên, hành động đẩy tag máy chủ ở H7 lại không phân biệt chạy khô hay áp dụng, tạo ra nghịch lý chạy khô mà vẫn ghi.
- **F08 (nghiem-thu-khong-phu-tung-chot): VÁ HỜ (xem F17).** Ma trận chốt đã chi tiết, nhưng khai báo đo kiểm N4 trên `full_mutant_audit` của `.claude/dev/packet_loop.py` sẽ bị ĐỎ vì các test coverage thực tế lại nằm ở `ops/don_rac_test.py`.
- **F09 (mau-ci-thieu-phan-chung): ĐÃ VÁ THẬT.** Regex đã được đăng ký và N2 đã thêm đột biến nới mẫu để kiểm chứng mẫu bị bác. 

## CHI TIẾT LỚP

### F10 kiem-dong-wp-tha-sai-khi-doi-ten-tep [P1]
- **Vị trí**: H20.
- **Mô tả**: Tấn công: kịch bản làm cổng kiem-dong-wp thả sai (packet cũ/packet ác ý). H20 dùng điều kiện "cây của `merge_commit` có tệp `ops/don_rac.py`" để quyết định áp luật biên nhận. Nếu một PR ác ý cố tình xoá, đổi tên hoặc chuyển thư mục tệp này (vd: đổi thành `ops/cleanup.py`), `merge_commit` sẽ không chứa `ops/don_rac.py`. Cổng sẽ lầm tưởng đây là packet cũ và thả qua hoàn toàn mà không cần `biên nhận dọn`, qua mặt toàn bộ rào chắn an ninh D13.
- **Bằng chứng**: Bằng chứng tự đo (script mock): Khi packet giả xoá tệp `ops/don_rac.py`, lệnh `git ls-tree HEAD ops/don_rac.py` trả về rỗng. Cổng sẽ bỏ qua bước đòi biên nhận.
- **Đề xuất sửa**: Không dùng sự tồn tại của tệp script để áp cổng. Sử dụng một marker tĩnh khó bị đổi tên (ví dụ sự có mặt của `ADR-0070`), kiểm tra lịch sử quan hệ commit (is-ancestor với commit của packet B), hoặc xét mốc thời gian / số issue của packet lớn hơn 1509.

### F11 h6-ung-vien-dot-1-long-hon-d3 [P2]
- **Vị trí**: H6.
- **Mô tả**: Đối chiếu với luật nguồn A r2 D3. D3 cấm đụng MỌI nhánh `ops/**` chứa lease, đặc tả hay verdict. Tuy nhiên H6 chỉ loại trừ các nhánh "chứa tệp lease nào", nghĩa là nếu một nhánh `ops/specs/` chứa đặc tả hoặc verdict nhưng KHÔNG có tệp lease, nó vẫn lọt vào danh sách ứng viên đợt 1 để gỡ bỏ.
- **Bằng chứng**: Văn bản H6 lỏng hơn rõ rệt so với D3 của bản gốc A r2.
- **Đề xuất sửa**: Cập nhật H6 để loại trừ toàn bộ các nhánh `ops/**` có chứa `lease`, `đặc tả` (.md) hoặc `verdict`.

### F12 h18-bien-nhan-thieu-truong [P2]
- **Vị trí**: H18.
- **Mô tả**: Đối chiếu luật nguồn A r2 D10. D10 yêu cầu biên nhận phải có "từng thư mục đã gỡ kèm đường dẫn bản vá". H18 khai báo schema nhưng thiếu vắng trường `ghi_chu` cụ thể hoặc trường lưu đường dẫn tới bản vá (chỉ có `loai`, `dich`, `sha`).
- **Bằng chứng**: Văn bản H18 không có thông tin yêu cầu lưu trữ vị trí bản vá trong file JSON `don_rac.v1`.
- **Đề xuất sửa**: Bổ sung một trường (ví dụ `ban_va`) trong sơ đồ biên nhận H18 đối với loại `thu_muc` và `sao_luu_cu`.

### F13 h21-kiem-dong-wp-long-hon-d10 [P2]
- **Vị trí**: H21.
- **Mô tả**: Đối chiếu luật nguồn A r2 D10. D10 yêu cầu `nha_lease` là "commit rút hạn hay bia mộ của lease cuối". Trong khi đó, H21 chỉ xét lỏng lẻo "nha_lease SHA40 là tổ tiên của một ref máy chủ". Kẻ tấn công có thể giả mạo bằng cách ghi `nha_lease` là SHA của nhánh `master` hiện tại (luôn là tổ tiên ref máy chủ) để bypass cổng mà không thực sự nhả lease.
- **Bằng chứng**: Lỗ hổng logic ở H21 thả lỏng định nghĩa `nha_lease`.
- **Đề xuất sửa**: Cổng cần xác nhận SHA `nha_lease` khớp với commit nhả lease thật sự trong biên bản M8, hoặc yêu cầu kiểm tra sự hiện diện thay đổi trên `ops/leases/` tại commit đó.

### F14 mat-du-lieu-tep-ignored-khi-go [P1]
- **Vị trí**: H14 (từ F05).
- **Mô tả**: Tấn công gỡ thư mục mất dữ liệu. Chốt bảo vệ H14 sao lưu tệp chưa theo dõi bằng `untracked.lst` và `untracked.tar.gz`. Tuy nhiên, mặc định `git ls-files --others` (hoặc lệnh tương tự khi không có cờ `--ignored`) sẽ bỏ qua hoàn toàn các tệp nằm trong `.gitignore` (như `.env`, `node_modules/`, `config.local`). Khi xoá thư mục (worktree hoặc clone), người dùng sẽ vĩnh viễn mất các tệp ignored này.
- **Bằng chứng**: Script tự đo `attack_h14.sh` chạy `git ls-files --others --exclude-standard` hoàn toàn bỏ qua tệp `.env`.
- **Đề xuất sửa**: Yêu cầu công cụ phải dùng cờ `--ignored` hoặc sao chép thẳng cây thư mục qua `cp -a`/`tar` (không phụ thuộc vào context index của git) trước khi xoá.

### F15 xoa-nhanh-chua-lease-do-gop-blob [P0]
- **Vị trí**: H8 D5.4 (từ F01).
- **Mô tả**: Tấn công làm công cụ xoá nhánh còn cần. H8 D5.4 phụ thuộc vào thuộc tính `ref` trả về từ `_quet_lease_toan_kho`. Nhưng hàm này có thiết kế gộp (deduplicate) theo `blob`: nếu một nội dung lease y hệt nằm trên hai nhánh `ops/branch1` và `ops/branch2`, nó chỉ trả về ref đầu tiên (`branch1`). H8 sẽ không thấy CÒN_HẠN ở `branch2`, dẫn tới việc xoá sạch `branch2` dù nó đang giữ một lease hợp lệ!
- **Bằng chứng**: Script tự đo `attack_f15.py` sinh hai nhánh có cùng lease. `_quet_lease_toan_kho` chỉ trả về một mảng chứa đúng một ref.
- **Đề xuất sửa**: Yêu cầu `don_rac.py` tự rà quét trực tiếp `ls-tree` của các nhánh ứng viên để tìm lease CÒN_HẠN thay vì sử dụng API `_quet_lease_toan_kho` vốn không thiết kế cho bài toán mapping từ blob ngược lại mọi refs.

### F16 mau-thuan-chay-kho-va-tao-tag [P1]
- **Vị trí**: H7 (từ F07).
- **Mô tả**: Tấn công chạy khô mà vẫn ghi. H7 yêu cầu lệnh tạo tag `luu-tru/*` (qua `git push <remote>`) trước khi xét H8. Tuy nhiên, §2 quy định chạy khô không được ghi `git push`. Nếu H7 ngoan ngoãn tuân thủ chạy khô (không push tag), thì điều kiện H8 D5.1 (`HOẶC có tag luu-tru/*`) sẽ trượt, báo `giữ`. Nhưng khi chạy `--ap-dung`, nó tạo tag và báo `xoá`. Kết quả chạy khô bị sai lệch so với áp dụng thực tế.
- **Bằng chứng**: Logic mâu thuẫn giữa lệnh H7 và quy tắc cấm ghi của §2.
- **Đề xuất sửa**: Định rõ rằng trong chế độ chạy khô, H7 chỉ ghi log tạo tag giả lập, và H8 D5.1 phải tra cứu tag giả lập đó (bên cạnh tag thật) để ra phán quyết giống với chạy thật.

### F17 n4-mutant-audit-do-sai-cho [P1]
- **Vị trí**: N4 (từ F08).
- **Mô tả**: Tiêu chí không đo được như viết. N4 hứa hẹn chạy `full_mutant_audit` theo ADR-0060 M9 trên tệp `.claude/dev/packet_loop.py` và khẳng định 0 mutant sống. Nhưng §5.2 lại khai báo rằng ca test của H20-H21 chạy như tiến trình con trong `don_rac_test.py`. Do `packet_loop_test.py` không chứa coverage cho H20-H21, bộ audit sẽ báo ĐỎ (các mutant sinh ra từ H20-H21 sống sót do không bị chạm tới).
- **Bằng chứng**: Cấu trúc test M9 chỉ kích hoạt suite test tương ứng với file bị sửa đổi (`packet_loop_test.py`), bỏ qua bài kiểm tra end-to-end đặt ở file khác.
- **Đề xuất sửa**: Cần di dời ca test của cổng `kiem-dong-wp` sang `packet_loop_test.py` hoặc sửa cách khai báo N4 để `full_mutant_audit` chạy toàn bộ module cần thiết.

## Phép đo đã chạy
- Đo lại con số §1: `def _quet_lease_toan_kho` (dòng 713), `_phan_loai_lease` (dòng 783), `_bia_mo_doi_xung` (dòng 806). `cmd_kiem_dong_wp` (dòng 4094), trích nhánh D1-D4 chính xác với luật. Regex dòng 77 ở `ci_dang_ky_test.py` dùng `\A...\Z` với 3 nhóm bắt giữ khớp với ghi chú.
- Đối chiếu H với luật nguồn A r2 D3-D10, D13: Thực hiện khớp mã từng thành phần.
- Tấn công H14 (mock repo, `git ls-files --others`, ignored bị bỏ).
- Tấn công H15 (mock repo, clone 2 nhánh chứa chung `lease1.yaml`, hàm `_quet_lease_toan_kho` giấu nhánh thứ hai).
- Tấn công H20 (mock repo, `packet-c` xoá `don_rac.py`, qua mặt cổng xét duyệt cũ).
