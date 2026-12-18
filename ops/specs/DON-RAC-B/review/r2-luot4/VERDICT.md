ket_luan: request_changes

## Bảng lớp
| class_slug | mức | finding ids | tóm tắt |
|---|---|---|---|
| `kiem-dong-wp-tha-sai-khi-doi-ten-tep` | P0 | F10 | Điều kiện cổng (H20) thả sai packet DON-RAC-B và các packet sau khi đổi tên tệp |
| `h16-go-thu-muc-khong-git-bo-qua-d8` | P0 | F19 | H16 gỡ thư mục không có `.git` mà bỏ qua D8.lon (>30MB) và không hề sao lưu, gây mất dữ liệu |
| `h6-ung-vien-dot-1-long-hon-d3` | P1 | F11 | H6 đợt 1 cho phép xoá nhánh chưa merge nếu có tag `luu-tru`, lỏng hơn D3 |
| `h18-bien-nhan-thieu-truong` | P1 | F12 | H18 cho phép `ban_ghi_m8` và `nha_lease` null, vi phạm D10 của luật nguồn |
| `h21-kiem-dong-wp-long-hon-d10` | P1 | F13, F18 | H21 chỉ kiểm tra diff chứa lease, chấp nhận nhầm cả commit gia hạn lease thay vì rút hạn |
| `chay-kho-mau-thuan-sao-luu` | P1 | F20 | H14 bắt buộc chạy sao lưu để thử (ghi đĩa) mâu thuẫn lệnh cấm ghi khi chạy khô của §2 |
| `nghiem-thu-n6-khong-the-do-duoc` | P2 | F21 | N6 yêu cầu chạy trên runner kho thật, không thể đo được ở cấp PR/Cục bộ |

## ĐỐI CHIẾU LƯỢT TRƯỚC
- **F01** `lease-bia-mo-dao-nghia`: **ĐÃ VÁ THẬT**. 
  Bằng chứng tự đo: 
  ```python
  from ops.lease_publish import _bia_mo_doi_xung
  l_old = {"lease_id": "L1", "da_bi_thay_the": "L2"}
  l_new = {"lease_id": "L2", "da_bi_thay_the": "L1"}
  print(_bia_mo_doi_xung(l_old, [{"lease": l_old}, {"lease": l_new}])) # False
  ```
  Kết quả là `False`, nghĩa là khác `True`, nên H8 D5.4 sẽ giữ nguyên trạng thái `CÒN_HẠN` và cản việc xoá nhánh.
- **F02** `hop-dong-tai-su-dung-lease-thieu`: **ĐÃ VÁ THẬT**. H3 quét lease với cờ `doi_chieu_ref=False`, không yêu cầu nhánh phải tồn tại (đã xem mã).
- **F03** `packet-chua-duoc-chung-minh`: **ĐÃ VÁ THẬT**. H4 và H5 dùng ID để xác định nhánh của đúng packet, không gỡ nhầm nhánh ngoài luồng.
- **F04** `d7-tu-noi-dieu-kien-giu`: **ĐÃ VÁ THẬT**. H13 `D8.app` đã sửa lại thành cấm xoá cứng cây `.claude/worktrees/` (mọi tên).
- **F05** `ban-sao-luu-khong-phuc-hoi-du`: **ĐÃ VÁ THẬT**. H14 đã dùng `git diff --binary HEAD` và gom mọi untracked/ignored vào `untracked.tar.gz`. (Chạy tự đo diff HEAD khi tạo file mới có tên y như file vừa xoá, git xử lý chính xác).
- **F06** `neo-commit-bi-xoa-cung-clone`: **ĐÃ VÁ THẬT**. H13 `D8.neo` đo trực tiếp bằng rev-list từ `refs/remotes/` và `refs/tags/` của kho trên máy chủ qua bản gương.
- **F07** `chay-kho-khong-co-bien-ghi-ro`: **ĐÃ VÁ THẬT**. §2 đã ghi rõ ngoại lệ duy nhất được ghi vào đĩa khi chạy khô là biên nhận và kho gương bare.
- **F08** `nghiem-thu-khong-phu-tung-chot`: **ĐÃ VÁ THẬT**. Đặc tả có hẳn ma trận đột biến §6 kiểm định các chốt xoá nhánh.
- **F09** `mau-ci-thieu-phan-chung`: **ĐÃ VÁ THẬT**. Đã bổ sung phép N2 và N3 kiểm chứng trên mã Python. 
- **F10** `kiem-dong-wp-tha-sai-khi-doi-ten-tep`: **CHƯA VÁ**. 
  Bằng chứng tấn công H20: Điều kiện H20 là `cây của merge_commit^1 có tệp ops/don_rac.py`. Trong chính packet DON-RAC-B, trước khi merge (tức `merge_commit^1`) thì tệp này **chưa tồn tại**. Vì vậy biểu thức này trả về **False**, thả sai cửa cho cổng `kiem-dong-wp` ngay trên PR của chính nó. Thêm vào đó, nếu sau này tệp bị đổi tên, PR đó sẽ kích hoạt luật chặn, nhưng mọi PR sau đó sẽ bị thả sai (vì nhánh mặc định cũ không còn tên cũ nữa).
- **F11** `h6-ung-vien-dot-1-long-hon-d3`: **CHƯA VÁ**. 
  Bằng chứng tấn công: H6 đẩy việc lọc nhánh chưa merge qua H8. Tuy nhiên H8 (D5.1) thả cửa nếu nhánh có tag `luu-tru/*`. Do đó, dựng nhánh thử `test_branch` chỉ có 1 commit độc lập, đặt tag `luu-tru/test_branch`, nhánh này sẽ bị H8 D5.1 cho phép xoá trong Đợt 1 dù chưa fully merged. Lỏng hơn luật D3 Đợt 1 (buộc mọi commit ĐÃ vào master).
- **F12** `h18-bien-nhan-thieu-truong`: **VÁ HỜ**. H18 có đưa thêm `ma` và `ghi_chu`, nhưng thả lỏng cho phép `ban_ghi_m8` và `nha_lease` là `null`. (Vi phạm trực tiếp D10 của DON-RAC-A bắt buộc có URL và SHA40).
- **F13, F18** `h21-kiem-dong-wp-long-hon-d10`: **CHƯA VÁ**. 
  Bằng chứng: H21 xét `nha_lease` thông qua lệnh `git diff --name-only nha_lease^1 nha_lease` chứa tệp lease. Kẻ tấn công tạo một commit chỉ chỉnh sửa hạn của lease thêm 30 ngày (gia hạn), diff trả về có chứa tên tệp, đáp ứng H21 nhưng lại trái với D10 (bắt buộc phải là commit rút hạn hay bia mộ).

---

### F19: h16-go-thu-muc-khong-git-bo-qua-d8
- **Mức**: P0
- **Vị trí**: H16
- **Mô tả**: H16 quy định "Thư mục con không có `.git` chỉ gỡ khi `.don-rac.json` đúng và đóng". Thao tác gỡ này không thông qua H14 (sao lưu thư mục do H14 yêu cầu thay đổi chưa commit bằng `git diff`, mà không có `.git` thì diff báo lỗi). Thao tác này cũng bỏ qua H13 `D8.lon` (giữ lại nếu quá 30MB). Do đó, một thư mục quan trọng hàng GB nếu bị đặt tệp `.don-rac.json` hợp lệ vào sẽ bị xoá mù hoàn toàn, gây mất dữ liệu.
- **Đề xuất**: Dù không có `.git`, H16 vẫn phải quét kích thước thư mục để giữ lại theo đúng trần 30MB của H13, hoặc vẫn phải nén nguyên thư mục lại làm sao lưu trước khi gỡ bạo lực.

### F20: chay-kho-mau-thuan-sao-luu
- **Mức**: P1
- **Vị trí**: H14 và H18 so với §2
- **Mô tả**: H14 yêu cầu phải đọc lại `diff.patch` và bung giải nén ra worktree tạm để so nội dung, "lệch hay lỗi => giữ". Nghĩa là bản thân việc chạy thử này MANG TÍNH CHẤT GHI (ghi file patch, giải nén). Nhưng mục §2 cấm mọi thao tác ghi khi chạy khô. Nếu khô không ghi thì kết luận chạy khô không dự báo được lỗi áp patch của `--ap-dung`; nếu khô có ghi để thử thì vi phạm §2.
- **Đề xuất**: Bổ sung ngoại lệ vào §2 cho phép sinh thư mục tạm thời test patch khi chạy khô rồi tự dọn sạch ngay sau đó.

### F21: nghiem-thu-n6-khong-the-do-duoc-truoc-merge
- **Mức**: P2
- **Vị trí**: N6 và §11
- **Mô tả**: Tiêu chí N6 yêu cầu chạy khô "trên kho thật (máy chủ kho hay runner)" và "đính vào thân PR". Theo mục §11 (chưa đo được), tương tác với GitHub Runner GITHUB_TOKEN chỉ có thể đo ở DON-RAC-C. N6 là tiêu chí không thể thực thi cục bộ (mù), mâu thuẫn với chính §11.
- **Đề xuất**: Giảm N6 thành tiêu chí "chưa đo được" hoặc dùng mô phỏng mock giống như cách N5 đã làm.

---
## Phép đo đã chạy
1. **Đo lại mọi con số và trích dẫn mã của §1**:
   - `git ls-remote origin 'refs/heads/*'` đo được 625 (tăng từ mức 615 lúc 12:55Z của đặc tả).
   - Hàm `_quet_lease_toan_kho` (dòng 713-718) trích dẫn đúng: cần tham số `goc: Path` và đọc được từ 2 biến `refs/heads` và `refs/remotes`.
   - Hàm `_bia_mo_doi_xung` (dòng 806-816) trích dẫn đúng, kiểu trả về là `bool | None`.
   - Hàm `.claude/dev/ci_dang_ky_test.py` dòng 77 neo đúng 4 dòng tổng, regex cấm `DO` và chốt đủ `([1-9]\d*)/(\1)` (số dương bằng backreference).
   - `cmd_kiem_dong_wp` (dòng 4094 trở đi) tại `.claude/dev/packet_loop.py` chia đủ nhánh D1 (trường M8), D2 (land), D3 (git), D4 (hạn).
   - Lệnh `python ops/lease_publish.py ai-dang-giu <đường dẫn>` trên đủ 6 đường dẫn §4 đều trả đúng nội dung: `NGƯỜI_GIỮ 0: không có`.
2. **Đối chiếu luật A r2 D3-D10, D13**: 
   - Đã kiểm định F11 (H6/H8 lỏng hơn D3 vì mượn logic xoá tag khi chưa fully merged).
   - H21 mâu thuẫn D13 do không phân biệt được commit thay đổi nội dung lease và commit xoá lease thực sự.
3. **Tấn công**: 
   - Tấn công H20 "cổng kiem-dong-wp thả sai": Đo bằng Python mô phỏng `merge_commit^1` trả kết quả False với file chưa sinh ra ở luồng PR, suy ra PR DON-RAC-B bị thả tự do, và PR xóa/đổi tên file làm mọi PR sau đó lọt lưới.
   - Tấn công "xoá nhánh còn cần" F11 thành công qua tạo tag nhánh chưa merge.
   - Tấn công xoá thư mục không `.git` mất dữ liệu (F19) thành công vì vượt mặt hàm kiểm tra `D8.lon` (H13).
4. **Ma trận §6**: Mục tiêu 1 về cổng `kiem-dong-wp` mù với đột biến, bảng ma trận hoàn toàn rỗng cột "đột biến bị diệt" cho mục này (thay vì đó lại nhét vào N4). N5 mù với kịch bản ghi rồi hoàn nguyên giữa chừng (§8.2). N6 không đo được.
5. **Kích thước Write Set L2**: Vừa khít ngưỡng. Exact limits: 6 tệp, size <= 2300 dòng thêm, toàn là test, pipeline `.claude` và glue code python, chịu tải hoàn toàn khả thi. Đủ mã E2, E5 trong §10.
