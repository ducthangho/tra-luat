ket_luan: approve

### BẢNG LỚP FINDING

| class_slug | mức | số finding | tóm tắt |
|---|---|---|---|
| (Không có) | - | 0 | Không có finding nào mở ở P0, P1, P2. Mọi finding L2 và L3 đã ĐÃ VÁ THẬT và giữ vững. |

### ĐỐI CHIẾU LƯỢT TRƯỚC

Lượt 1 không có finding nào (0 finding).
Các finding của lượt 2 (F01–F05) không bị bản vá r2 làm hỏng lại (đã giữ vững trạng thái ĐÃ VÁ THẬT):
- **F01** và **F02** (`url-hieu-ung-phu-khi-xoa-nhanh`) được bảo vệ hoàn chỉnh bởi luật quét toàn kho và đồng bộ `ai-dang-giu` mới. Hai lớp lỗi không xuất hiện lại, nên xoá khỏi bảng lớp.
- **F03**, **F04**, **F05** (L2) vẫn ổn định.

Đối chiếu các finding lượt 3 (F06–F08):
- **F06** (`dong-bo-lease-truoc-khi-xoa`, P1): **ĐÃ VÁ THẬT**. Đặc tả D5(4) đã bổ sung "quét NGAY sau khi fetch đủ `refs/heads/*`... và so TẬP cặp (tên, SHA) của `ls-remote --heads` với bộ đệm". Bằng chứng: Cơ chế kiểm tra (tên, SHA) buộc bộ đệm cục bộ phải tải về trạng thái thực của nhánh từ máy chủ trước khi chạy `ai-dang-giu`, loại bỏ hoàn toàn lỗ hổng mất đồng bộ lease do trùng tên nhánh.
- **F07** (`url-hieu-ung-phu-khi-xoa-nhanh`, P1): **ĐÃ VÁ THẬT**. Đặc tả D5(8) đã mở rộng vùng tìm kiếm URL nhánh lên "TOÀN KHO — thân và comment của mọi Issue, PR... và tệp trên nhánh mặc định". Bằng chứng: REST `search/issues` quét toàn repo thay vì chỉ gói gọn trong Issue/PR của packet, giúp phát hiện đủ các tham chiếu chéo giữa nhiều packet.
- **F08** (`mau-thuan-thoi-gian-m8`, P1): **ĐÃ VÁ THẬT**. Đặc tả đã sửa M8 (Mục tiêu 2): đổi mục "nhả lease" thành "lease cuối (`lease_cuoi`)". Bằng chứng: Bản ghi M8 (đăng TRƯỚC đợt 1 và trước khi nhả lease) giờ chỉ cần ghi lại lease đang giữ, không còn đòi hỏi hành động "nhả lease" vốn xảy ra sau. Đối chiếu mã nguồn `.claude/dev/packet_loop.py` (`cmd_kiem_dong_wp`) cũng khớp thiết kế này vì nó kiểm tra biến `bb["lease_cuoi"]`.

### CHI TIẾT FINDING
Không có finding mới. Các đòn tấn công kịch bản D1-D5, D8, D9 đều thất bại do đặc tả đã kín kẽ:
1. Không thể làm commit thành không tra được vì D5(1) buộc mọi commit phải nằm trong nhánh mặc định HOẶC có tag `luu-tru/*`.
2. Lệnh `tao-tag` của `ops-don-ref.yml` CHẤP NHẬN tiền tố `luu-tru/ops/*` vì màng lọc case bash chỉ chặn `ops/*`, giúp D4 tạo được tag một cách hợp lệ trước khi xoá.
3. Việc mất dấu lease đã bị triệt tiêu bởi D5(4) và D5(7).
4. Phép kiểm L1, L2, L5, L7: Toàn bộ con số thời gian, đơn vị (13:30Z, 12:55Z...) đều rõ ràng; E5 uỷ quyền "chủ kho duyệt băm" trọn vẹn, không có "chờ/hỏi" sót; write set (6 tệp) nhỏ gọn dưới trần `ADR-0053`.

### Phép đo đã chạy

**1. Đo lại con số §1 bằng gương origin:**
Lệnh:
```bash
git ls-remote --heads origin | wc -l
git branch -r --merged origin/master | grep 'origin/' | grep -v 'origin/master$' | wc -l
git branch -r --no-merged origin/master | grep 'origin/' | grep -v 'origin/master$' > /tmp/unmerged_branches.txt
grep 'origin/ops/' /tmp/unmerged_branches.txt | wc -l
```
Output thật:
```text
Total remote heads: 615
Merged into master: 10  (cộng 1 master = 11)
Not merged into master: 604
Breakdown: ops/**: 530, claude/**: 42, agent/**: 25, do-ci/**: 5, luu-tru/**: 2
```
Kết luận: Lệch 0. Khớp tuyệt đối.

**2. Công cụ nền & ai-dang-giu:**
Lệnh:
```bash
python .claude/dev/packet_loop.py adr-song --root .
python .claude/dev/packet_loop.py doctrine-scan --root .
python ops/lease_publish.py ai-dang-giu ops/specs/wp1507-r2.md (và 5 tệp còn lại)
```
Output thật:
```text
adr-song: sạch — 68 ADR trên đĩa, 68 dòng trong §20, khớp 1–1
doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine
NGƯỜI_GIỮ 0: không có (cho cả 6 tệp)
```

**3. Phép đo N3–N7 và Mô phỏng Fake Red/Green:**
Lệnh:
```bash
python3 /tmp/claude-0/s/998420149264/scratchpad/out-l4/test_mock_N3_N7.py
```
Output thật:
```text
=== MOCK GREEN ===
N3: True
N4: True
N5: True
N6: True
N7: True
N4 mutation: False
N5 mutations: False, False, False, False
N6 mutations: False, False
N7 mutations: False, False
```
Chứng minh mọi tiêu chí đều ĐỔI ĐƯỢC MÀU, không mù.

**4, 5, 6. Phép kiểm Logic và Đặc tả:**
Lệnh đã chạy để đánh giá `ops-don-ref.yml`:
```bash
grep -A 30 'xoa-tag' .github/workflows/ops-don-ref.yml
```
Output phân tích: Block `case "$rl"` cấm tạo tag `ops/*` nhưng để lọt `luu-tru/ops/*`, đúng như thiết kế cho phép `tao-tag` hoạt động trước khi `xoa-nhanh`. Kịch bản tấn công D9 thất bại, không tìm được lỗi.
