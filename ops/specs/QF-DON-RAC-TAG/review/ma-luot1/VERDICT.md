ket_luan: approve

## Bảng lớp
| Class Slug | Mức độ |
| :--- | :--- |
| sensitive | 0 finding mở |

## Findings
*(Không có finding nào. 0 P0, P1, P2 mở)*

## Phép đo đã chạy

**A. Đo kiểm bằng ops/don_rac_test.py**
Lệnh:
```bash
HOME=/tmp/claude-0/s/998420149264/scratchpad/out-qf1/testhome GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 python3 ops/don_rac_test.py
```
Output (bốn dòng tổng):
```text
CA: 52/52 dat
DOT BIEN: 58/58 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

**B. Dựng kho giả và gọi trực tiếp `TienDo._tag_commit()`**
Lệnh chạy mô phỏng kho git: Đã tạo đủ loại tag (nhẹ→commit, chú thích→commit, nhẹ→tree, chú thích→tree, nhẹ→blob, chú thích→blob, chú thích→chú thích→commit, chú thích→chú thích→tree, và các tên chứa dấu gạch, chấm, unicode).
Output từ script:
```text
anno-anno-commit: 36158667b27cfad5b1cbbb6a15d40c0205d9e5f3
anno-commit: 36158667b27cfad5b1cbbb6a15d40c0205d9e5f3
lw-commit: 36158667b27cfad5b1cbbb6a15d40c0205d9e5f3
tag-with-dash: 36158667b27cfad5b1cbbb6a15d40c0205d9e5f3
tag.with.dot: 36158667b27cfad5b1cbbb6a15d40c0205d9e5f3
tag_chữ_việt_utf8: 36158667b27cfad5b1cbbb6a15d40c0205d9e5f3
```
*Kết quả:* Không có chỗ nào kết quả sai. Thuật toán đã nhận đúng mọi tag (nhẹ, chú thích, lồng chú thích) trỏ tới commit, bất kể tên có ký tự đặc biệt. Bỏ qua hoàn toàn và chính xác các tag trỏ vào tree và blob (cả nhẹ, chú thích và lồng chú thích). Không hề tính tag lẽ ra phải bỏ, không bỏ qua tag lẽ ra phải tính, không dừng sai.

**C. Xét đường lỗi**
- **`for-each-ref` lỗi:** `git_ra` bọc bên ngoài vòng gọi sẽ kiểm tra mã trả về của git. Nếu khác 0, `git_ra` sẽ ném thẳng ngoại lệ `Dung(3)` kèm thông báo. Lỗi hoàn toàn được báo, không bị nuốt.
- **Tag lồng mà `rev-parse` lỗi vì lý do khác:** Khi `rev-parse` lỗi (rc != 0), code rẽ vào đánh giá `elif git_ra(..., "cat-file", "-t", f"{ref}^{{}}")`. Do hỏng object chứ không phải trỏ tới tree/blob hợp lệ, `cat-file` cũng sẽ trả exit code != 0. Ngay tại đây `git_ra` bắt được lỗi và ném ra `Dung(3)`. Lỗi không bị nuốt, xử lý đúng đắn.

**D. Đối chiếu đặc tả §3 và §4**
- **Diff:** Khớp chính xác với write set ở mục §3 (`ops/don_rac.py` và `ops/don_rac_test.py`).
- **Đột biến:** Hai đột biến mới `tag_cu_rev_parse` và `bo_boc_tag_long` đều bị phát hiện và tiêu diệt đúng bởi ca `n07c` (kết quả dòng `DOT BIEN: 58/58 bi giet dung ly do`). Yêu cầu mục §4 được tuân thủ trọn vẹn.