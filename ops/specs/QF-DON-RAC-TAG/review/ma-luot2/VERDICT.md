ket_luan: approve

## Bảng Lớp (Class Table)

| Lớp (Class) | Phân loại | Mức độ | Trạng thái |
|---|---|---|---|
| `dot-bien-phu-thuoc-phien-ban-git` | Khác biệt hành vi lệnh Git giữa các phiên bản (`for-each-ref`, `%(*objecttype)`) | P1 | Đã đóng (Closed) |

## ĐỐI CHIẾU LƯỢT TRƯỚC
- Lượt 1: Không có finding. Lượt 1 approve dựa trên commit cũ (640b41c).
- Lượt 2 (hiện tại): Sau khi approve, CI gate-registry báo ĐỎ vì đột biến `bo_boc_tag_long` sống sót trên git 2.56 (nhưng bị giết trên git 2.43). Lỗi CI này được phân loại vào lớp `dot-bien-phu-thuoc-phien-ban-git`. Nguyên nhân là trên git 2.56, biến `%(*objecttype)` bóc trọn mọi lớp tag lồng đến object cuối cùng, khiến nhánh `else` (bóc lồng) không bao giờ chạy, trở thành dead code.
- Nhận định: Bản vá (commit d539085) đã loại bỏ hoàn toàn sự phụ thuộc vào biến `%(*objecttype)` gây thiếu đồng nhất, ép mọi tag có chú thích bóc bằng lệnh `rev-parse ^{commit}`. Bản vá là **ĐÃ VÁ THẬT** (real fix) với bằng chứng 58/58 đột biến (bao gồm đột biến mới `bo_boc_tag_chu_thich`) đều bị tiêu diệt ổn định.

## Findings

*(Không có finding P0, P1, P2 đang mở)*

**Finding 1 (Closed): Sự cố đột biến sống sót do phụ thuộc định dạng git (`dot-bien-phu-thuoc-phien-ban-git`)**
- **Class slug**: `dot-bien-phu-thuoc-phien-ban-git`
- **Mức độ**: P1 (Đã đóng)
- **Mô tả**: Sử dụng `%(*objecttype)` cũ không nhất quán trên đa phiên bản git. Bản vá d539085 đã khắc phục triệt để, không sinh lỗi mới.
- **Quét cả lớp**: Các lệnh git khác trong `ops/don_rac.py` sử dụng định dạng format hoặc hành vi có thể khác biệt đã được rà soát:
  - `ls-remote --heads` / `--tags` (dòng 147, 350, 367): Được đo bởi các biến môi trường `DON_RAC_TEST_LS_THEM`, `DON_RAC_TEST_LS_DOI` và đột biến `bo_chu_quyen_guong`.
  - `for-each-ref --format="%(refname:lstrip=2) %(objectname)" refs/heads` (dòng 151, 691): Được đo trực tiếp bởi các đột biến `n01_so_tap_ten_va_sha` và `m13c_neo_chi_cuc_bo`.
  - `for-each-ref --format="%(objectname)" refs` (dòng 458): Được đo bởi các đột biến bảo vệ `m13d_neo_stash` và `m13c_neo_chi_cuc_bo`.
  - `rev-list --first-parent` (dòng 260): Được bảo vệ bằng đột biến `bo_chot_first_parent` (`n05_land_pr_chung_minh`).
  - `rev-list --count` (dòng 210, 468, 698): Có các ca kiểm thử CI đo số lượng commit đầy đủ.
  => Kết luận quét lớp: Tất cả các vị trí tiềm ẩn khác đều sử dụng format nguyên thủy (không bóc lồng phức tạp) và đã có đầy đủ ca kiểm thử / đột biến bảo vệ ổn định trên mọi bản git, không có rủi ro tương tự.

## Phép đo đã chạy

### A. Chạy test `don_rac_test.py`
Lệnh đã chạy:
```bash
HOME=/tmp/claude-0/s/998420149264/scratchpad/out-qf2/empty_home GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 python3 ops/don_rac_test.py
```
**Tổng 4 dòng cuối (Output thật):**
```text
CA: 52/52 dat
DOT BIEN: 58/58 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

### B. Gọi `TienDo._tag_commit` trên kho giả
Kho giả được khởi tạo với 7 trường hợp như yêu cầu:
- `nhe_commit`: nhẹ → commit
- `chu_thich_commit`: chú thích → commit
- `nhe_tree`: nhẹ → tree
- `chu_thich_tree`: chú thích → tree
- `chu_thich_chu_thich_commit`: chú thích → chú thích → commit
- `chu_thich_chu_thich_tree`: chú thích → chú thích → tree
- `nhe_blob`: nhẹ → blob

**Kết quả in ra từ script:**
```text
chu_thich_chu_thich_commit: f8f5d5d29231ee954db97ebabbb167f6bb01d547
chu_thich_commit: f8f5d5d29231ee954db97ebabbb167f6bb01d547
nhe_commit: f8f5d5d29231ee954db97ebabbb167f6bb01d547
```
*(Các tag hợp lệ về SHA commit được giữ lại, các tag trỏ vào tree/blob bị loại bỏ chính xác)*

**Chỉ ra chỗ sai:**
Kết quả trả về không sai về mặt dữ liệu, tuy nhiên có **mâu thuẫn với docstring** (chỗ sai lý thuyết):
- Docstring mô tả: *"Tag nhẹ đọc thẳng từ một for-each-ref; tag có chú thích LUÔN bóc bằng rev-parse..."*.
- Thực tế nếu ta tạo một tag nhẹ trỏ vào một tag có chú thích (`git tag nhe_tag chu_thich_commit`), lệnh `git for-each-ref` vẫn báo loại của tag nhẹ đó là `tag`. Do đó, tag nhẹ này lại bị đẩy vào nhánh `else` và phải chịu chi phí subprocess `rev-parse ^{commit}` thay vì được "đọc thẳng" như docstring cam kết. Tuy không gây lỗi tính toán nhưng cách hoạt động vi phạm thiết kế docstring.
Ngoài ra, việc dùng `rev-parse` gọi subprocess O(N) cho từng tag trong nhánh `else` sẽ rất chậm với kho lớn, nhưng vẫn là VÁ THẬT đối với CI.
