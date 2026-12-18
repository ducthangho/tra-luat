ket_luan: request_changes

### BẢNG LỚP FINDING

| class_slug | mức | số finding | tóm tắt |
|---|---|---|---|
| `dong-bo-lease-truoc-khi-xoa` | P1 | 1 | Lệnh CAS không bảo vệ được thay đổi lease trên master nếu chỉ so tập tên nhánh. |
| `url-hieu-ung-phu-khi-xoa-nhanh` | P1 | 1 | Chỉ kiểm tra URL trong Issue/PR của packet hiện tại, bỏ lọt liên kết từ packet khác. |
| `mau-thuan-thoi-gian-m8` | P1 | 1 | `ghi_so` (đăng M8) diễn ra trước `nha_lease` nên M8 không thể chứa trường nhả lease. |

### ĐỐI CHIẾU LƯỢT TRƯỚC
Từng finding của L2 đã được đối chiếu:
- **F01** (`mat-dau-lease-truoc-nha`, P1): **ĐÃ VÁ THẬT**. D5 thêm điều kiện (7) bảo vệ các tệp lease chưa nhả khác blob với master.
- **F02** (`url-hieu-ung-phu-khi-xoa-nhanh`, P1): **ĐÃ VÁ THẬT**. D5 thêm điều kiện (8) bảo vệ URL tĩnh.
- **F03** (`mau-thuan-thoi-gian-m8`, P1): **ĐÃ VÁ THẬT**. Việc đòi hỏi URL biên nhận D10 trong M8 đã được gỡ bỏ trong đặc tả mục tiêu 2.
- **F04** (`tieu-chi-n3-mu`, P2): **ĐÃ VÁ THẬT**. Tiêu chí N3 đã được cập nhật đếm chính xác đúng 13 mục, chống dư thừa D14+. (Đã tự đo, vế đỏ hoạt động đúng).
- **F05** (`muc-tieu-chieu-da-duong-danh`, P3): **ĐÃ VÁ THẬT**. Mục 7 đã tách thành 7 và 8, trỏ đúng mỗi mục một đường dẫn.

### CHI TIẾT FINDING

**F06 — dong-bo-lease-truoc-khi-xoa (P1)**
- Vị trí: Đặc tả, D5 điều kiện (4).
- Mô tả: D5(4) chỉ yêu cầu "so TẬP tên nhánh máy chủ với bộ đệm cục bộ" để quyết định có tải về bản mới (fetch) hay không. Nếu packet B vừa được cấp lease trên `master` (khai `branch: ops/shared`), việc so "tập tên nhánh" sẽ thấy giống hệt bộ đệm vì `master` không thay tên nhánh. Do đó, máy của Land Operator chạy `don_rac_dot_2` không fetch `master` mới nhất. Nó không nhìn thấy lease của B và vượt qua điều kiện 4. CAS (`--force-with-lease`) ở D5(5) neo SHA của nhánh `ops/shared`, nhánh này không thay đổi nên CAS thành công, dẫn tới xoá mất nhánh `ops/shared` đang được packet B giữ quyền thi công.
- Bằng chứng: Phép thử kịch bản cho thấy `git push --force-with-lease` chỉ bảo vệ biến đổi trên chính nhánh đích, không bảo vệ được trạng thái "tham chiếu chéo" (cross-reference) từ tệp lease nằm trên nhánh khác nếu máy khách chưa `git fetch`.
- Đề xuất sửa: Bỏ cụm "quét sau khi so TẬP tên nhánh máy chủ với bộ đệm cục bộ", thay bằng yêu cầu bắt buộc "chạy lệnh quét `ai-dang-giu` sau khi đã `git fetch` (hoặc update) toàn bộ các nhánh từ remote".

**F07 — url-hieu-ung-phu-khi-xoa-nhanh (P1)**
- Vị trí: Đặc tả, D5 điều kiện (8).
- Mô tả: D5(8) yêu cầu "không comment nào trên Issue và PR **của packet** dẫn hiện vật bằng URL theo TÊN nhánh". Giới hạn "của packet" (this packet) tạo lỗ hổng: nếu packet B (packet khác) có nhắc tới nhánh `ops/A` của packet A trong Issue hoặc PR của mình bằng đường dẫn tên nhánh, thì `don_rac_dot_2` của packet A sẽ không nhìn thấy và vẫn xoá nhánh `ops/A`, làm gãy liên kết của packet B.
- Bằng chứng: Hành vi tiêu chuẩn của GitHub. Việc thu hẹp phạm vi quét vào duy nhất 1 packet làm mất dấu các phụ thuộc tài nguyên chéo kho.
- Đề xuất sửa: Yêu cầu tìm kiếm URL theo tên nhánh trên phạm vi toàn kho (các Issue/PR khác), hoặc sửa quy định cấm xoá nhánh dùng chung nếu có tham chiếu chéo.

**F08 — mau-thuan-thoi-gian-m8 (P1)**
- Vị trí: Đặc tả, D1 và Mục tiêu 2.
- Mô tả: D1 quy định thứ tự hậu merge là `ghi_so` (bản ghi M8) → `don_rac_dot_1` → `nha_lease`. Mục tiêu 2 nêu rõ "M8: trường tối thiểu KHÔNG thêm mục dọn (M8 đăng trước đợt 1)". Tuy nhiên, quy định M8 trong `ADR-0060` gốc bắt buộc phải có trường "nhả lease" cuối cùng. Vì `ghi_so` giờ đã diễn ra TRƯỚC `nha_lease`, bản ghi M8 khi được đăng sẽ không thể cung cấp được thông tin "nhả lease" (chưa xảy ra). Đặc tả quên xoá bỏ yêu cầu trường này khỏi định dạng M8.
- Bằng chứng: Đọc tệp `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` (base 177f70d) dòng mô tả M8 xác nhận có yêu cầu trường "nhả lease". Lịch trình D1 trực tiếp vi phạm yêu cầu của văn bản gốc này nếu không sửa nó.
- Đề xuất sửa: Mục tiêu 2 cần sửa `ADR-0060` M8 để xoá bỏ trường "nhả lease" khỏi danh sách bắt buộc, hoặc đưa `nha_lease` lên trước `ghi_so`.

### Phép đo đã chạy
- Phép đo văn bản §1 (bằng gương remote): Xác nhận đúng 615 nhánh tổng. Trừ 11 nhánh merged, còn đúng 604 nhánh chưa merge. Phân rã khớp: 530 (`ops/`), 42 (`claude/`), 25 (`agent/`), 5 (`do-ci/`), 2 (`luu-tru/`). Đo qua `git show-ref --tags` khớp đúng 5 tag trỏ tới 5/604 nhánh. Mọi con số §1 chính xác tuyệt đối.
- `adr-song` và `doctrine-scan` chạy trên nền base `177f70d`: sạch (rc 0).
- `ai-dang-giu`: Chạy cho 6 đường dẫn `write_set`, trả về `NGƯỜI_GIỮ 0` cho toàn bộ. Không có lease chặn tay.
- Đã viết script tự động nối dòng và đo N3-N7. Dựng mô hình giả lập "đã làm" (fake_done) và "chưa làm/làm sai" (fake_red). Mọi tiêu chí đều đổi màu sang ĐỎ (False) khi bị đột biến đúng như đặc tả quy định. Khẳng định N3 đã hết mù với lỗi dư thừa D14+.
- Kiểm tra mã `ops-don-ref.yml`: workflow hoàn toàn chấp nhận chuỗi tên khi TẠO TAG `luu-tru/ops/...` (không bị kẹt trong luật chặn `ops/*`), đây là hành vi thiết kế chủ ý, không phải bug. Tuy nhiên, đòn tấn công vào cơ chế CAS và tính đồng bộ cache của lệnh `ai-dang-giu` ở L2 đã phơi bày lỗ hổng lớn về đồng bộ lease trên `master`.
